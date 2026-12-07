"""Second-pass St. Thomas Aquinas Center (The Catholic Center at Purdue / 'St. Tom's') builder.
Exterior + Complete Walkable Multi-Level Interior (100% Portable Procedural PBR, 100% Native Illumination).

Run from repository root:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python modular/buildings/build_massing_st_thomas_aquinas_5535390_second_pass.py < /dev/null

Writes:
  modular/buildings/massing_st_thomas_aquinas_5535390.blend
  (scene Building_massing_st_thomas_aquinas_5535390, collection Asset_massing_st_thomas_aquinas_5535390)

Grounded in:
  - Purdue GIS BuildingShapes FID 852 exact 43-vertex polygon (2,173.60 m2, 42.76 x 65.01 m) + OSM way 117396617
  - Indiana 2023 GIO orthophoto (indiana_2023_ortho_st_thomas_overlay.jpg)
  - Home of Purdue (2020), WBAA (2017), Pinola Photo (2025-01-03) real exterior photographs (ST-S1..ST-S3)
  - Indiana Architect (Sept. 1964, p. 13) official plan, interior photo & liturgical architecture text (ST-S5)
  - St. Thomas Aquinas Project Renewal 2025-2026 records (boilercatholics.org, ST-S6)
"""

import json
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

ROOT = Path(__file__).resolve().parents[2]
OUT_BLEND = ROOT / "modular" / "buildings" / "massing_st_thomas_aquinas_5535390.blend"
FOOTPRINT_JSON = ROOT / "audit" / "massing_st_thomas_aquinas_5535390" / "second_pass" / "sources" / "projected_footprint_evidence_r4.json"

PLACEMENT_ORIGIN_XY = (21.32823749544109, -412.2141452954931)

# Key Architectural Elevation Constants (meters, X=east, Y=north, Z=up)
Z_GROUND = 0.00
Z_PLINTH = 0.65
Z_L1_FL = 0.06
Z_L1_CEIL = 3.65
Z_L2_SLAB_BOT = 3.90
Z_L2_FL = 4.08
Z_L2_CEIL = 7.55
Z_SWING_ROOF = 7.72
Z_SWING_PARAPET = 8.05
Z_SWING_COPING = 8.15

Z_CONN_ROOF = 4.45
Z_CONN_COPING = 4.75

Z_AISLE_EAVE = 4.15
Z_NAVE_CLER_BOT = 8.35
Z_NAVE_CLER_TOP = 9.55
Z_NAVE_ROOF = 9.58
Z_NAVE_FASCIA = 9.95

Z_GABLE_EAVE = 8.95
Z_GABLE_RIDGE = 13.55
Z_APSE_RIDGE = 12.15

Z_TOWER_TOP = 17.85
Z_TOWER_ROOF_PEAK = 18.45
Z_CROSS_TOP = 20.10


# ---------------------------------------------------------------------------
# Scene Initialization
# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Building_massing_st_thomas_aquinas_5535390"
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

asset = bpy.data.collections.new("Asset_massing_st_thomas_aquinas_5535390")
scene.collection.children.link(asset)
asset.instance_offset = (0.0, 0.0, 0.0)

asset_root = bpy.data.objects.new("AssetRoot_massing_st_thomas_aquinas_5535390", None)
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

    # 1. Warm Purdue Mid-Century Red-Brown Brick (matched directly to wbaa_exterior_2017.jpg & homeofpurdue_exterior_2020.jpg!)
    m, nt, bs = _new_mat("ST_Purdue_Brick")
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
    bt1.inputs["Brick Width"].default_value = 0.22
    bt1.inputs["Row Height"].default_value = 0.068
    bt1.inputs["Mortar Size"].default_value = 0.008
    bt1.inputs["Mortar Smooth"].default_value = 0.15
    bt1.inputs["Bias"].default_value = -0.10
    bt1.inputs["Color1"].default_value = (0.105, 0.022, 0.010, 1.0)
    bt1.inputs["Color2"].default_value = (0.044, 0.011, 0.006, 1.0)
    bt1.inputs["Mortar"].default_value = (0.115, 0.100, 0.088, 1.0)
    nt.links.new(comb.outputs[0], bt1.inputs["Vector"])

    bt2 = nt.nodes.new("ShaderNodeTexBrick")
    bt2.offset = 0.5
    bt2.inputs["Scale"].default_value = 1.0
    bt2.inputs["Brick Width"].default_value = 0.22
    bt2.inputs["Row Height"].default_value = 0.068
    bt2.inputs["Mortar Size"].default_value = 0.008
    bt2.inputs["Mortar Smooth"].default_value = 0.15
    bt2.inputs["Color1"].default_value = (0.022, 0.009, 0.006, 1.0)
    bt2.inputs["Color2"].default_value = (0.082, 0.017, 0.008, 1.0)
    bt2.inputs["Mortar"].default_value = (0.115, 0.100, 0.088, 1.0)
    nt.links.new(comb.outputs[0], bt2.inputs["Vector"])

    nv = nt.nodes.new("ShaderNodeTexNoise")
    nv.inputs["Scale"].default_value = 6.5
    nv.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], nv.inputs["Vector"])
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.48
    rmp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rmp.color_ramp.elements[1].position = 0.66
    rmp.color_ramp.elements[1].color = (0.68, 0.68, 0.68, 1.0)
    nt.links.new(nv.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(_mix_rgba(nt, rmp.outputs["Color"], bt1.outputs["Color"], bt2.outputs["Color"]), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.16
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.45
    bmp.inputs["Distance"].default_value = 0.010
    nt.links.new(bt1.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    mats["brick"] = m

    # 2. Pale Warm Indiana Limestone (Slotted North panel, Bell Tower geometric grilles, window surrounds, Mary statue corbel, sills)
    m, nt, bs = _new_mat("ST_Indiana_Limestone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 2.8
    n1.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n1.outputs["Fac"], (0.54, 0.50, 0.42, 1.0), (0.68, 0.64, 0.55, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.72
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.16
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(n1.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    mats["limestone"] = m

    # 3. Architectural Gray Concrete Foundation Plinth, Steps & Planter Curb (wbaa_exterior_2017.jpg)
    m, nt, bs = _new_mat("ST_Concrete_Plinth")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 3.5
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n1.outputs["Fac"], (0.38, 0.37, 0.34, 1.0), (0.48, 0.47, 0.44, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.84
    mats["concrete"] = m

    # 4. Warm Cedar-Brown Architectural Asphalt Shingles (1950 West Gable Roof & East Apse Roof — indiana_2023_ortho_st_thomas_overlay.jpg!)
    m, nt, bs = _new_mat("ST_Brown_Roof_Shingles")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.34
    bt.inputs["Row Height"].default_value = 0.14
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Color1"].default_value = (0.085, 0.044, 0.026, 1.0)
    bt.inputs["Color2"].default_value = (0.050, 0.026, 0.016, 1.0)
    bt.inputs["Mortar"].default_value = (0.020, 0.012, 0.008, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.15
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    mats["roof_shingle"] = m

    # 5. Weathered Dark Charcoal / Slate EPDM Flat Membrane Roof (1964 Nave & South Wing — matched to indiana_2023_ortho_st_thomas_overlay.jpg!)
    m, nt, bs = _new_mat("ST_Dark_Flat_Roof")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 3.20
    bt.inputs["Row Height"].default_value = 1.60
    bt.inputs["Mortar Size"].default_value = 0.014
    bt.inputs["Mortar Smooth"].default_value = 0.25
    bt.inputs["Color1"].default_value = (0.022, 0.024, 0.027, 1.0)
    bt.inputs["Color2"].default_value = (0.032, 0.034, 0.038, 1.0)
    bt.inputs["Mortar"].default_value = (0.012, 0.013, 0.015, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.45
    n1.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n1.outputs["Fac"], bt.outputs["Color"], (0.042, 0.044, 0.049, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.12
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(n1.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    mats["roof_flat"] = m

    # 6. Dark-Bronze / Charcoal Architectural Metal (Fascia, Entrance Canopy, Clerestory & 2025 Window Frames, Handrails)
    m, nt, bs = _new_mat("ST_Dark_Bronze_Metal")
    bs.inputs["Base Color"].default_value = (0.055, 0.052, 0.048, 1.0)
    bs.inputs["Metallic"].default_value = 0.72
    bs.inputs["Roughness"].default_value = 0.36
    mats["dark_metal"] = m

    # 7. Brushed Stainless / Aluminum (Steve Visser Tower Cross, Hardware, Organ Pipes, Faucets) & Liturgical Brass/Gold
    m, nt, bs = _new_mat("ST_Brushed_Stainless")
    bs.inputs["Base Color"].default_value = (0.72, 0.74, 0.76, 1.0)
    bs.inputs["Metallic"].default_value = 0.90
    bs.inputs["Roughness"].default_value = 0.24
    mats["stainless"] = m

    m, nt, bs = _new_mat("ST_Liturgical_Brass_Gold")
    bs.inputs["Base Color"].default_value = (0.76, 0.56, 0.18, 1.0)
    bs.inputs["Metallic"].default_value = 0.92
    bs.inputs["Roughness"].default_value = 0.22
    mats["gold"] = m

    m, nt, bs = _new_mat("ST_Dark_Bronze_Bells")
    bs.inputs["Base Color"].default_value = (0.18, 0.13, 0.065, 1.0)
    bs.inputs["Metallic"].default_value = 0.86
    bs.inputs["Roughness"].default_value = 0.34
    mats["bronze"] = m

    # 8. Clear Architectural Glazing (Shadow-ray transparent so real daylight streams into sanctuary & rooms!)
    m, nt, bs = _new_mat("ST_Clear_Glass")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.22
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.86, 0.91, 0.94, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.28, 0.38, 0.44, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    m1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], m1.inputs["Fac"])
    nt.links.new(tr.outputs[0], m1.inputs[1])
    nt.links.new(gl.outputs[0], m1.inputs[2])
    m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], m2.inputs["Fac"])
    nt.links.new(m1.outputs[0], m2.inputs[1])
    nt.links.new(tr.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], out.inputs["Surface"])
    mats["glass_clear"] = m

    # 9. Non-Emissive Modernist Rectangular Lead-Camed Liturgical Stained Glass (deep cobalt, ruby, amber, emerald + crisp dark lead cames!)
    m, nt, bs = _new_mat("ST_Liturgical_Stained_Glass")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs[0], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    # Rectangular modernist lead-came glass grid
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Brick Width"].default_value = 0.28
    brk.inputs["Row Height"].default_value = 0.42
    brk.inputs["Mortar Size"].default_value = 0.016
    brk.inputs["Mortar Smooth"].default_value = 0.05
    brk.inputs["Color1"].default_value = (0.08, 0.08, 0.08, 1.0)
    brk.inputs["Color2"].default_value = (0.92, 0.92, 0.92, 1.0)
    brk.inputs["Mortar"].default_value = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(comb.outputs[0], brk.inputs["Vector"])
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.interpolation = "CONSTANT"
    e0 = rmp.color_ramp.elements[0]
    e0.position, e0.color = 0.0, (0.03, 0.12, 0.42, 1.0)     # deep liturgical sapphire
    e1 = rmp.color_ramp.elements[1]
    e1.position, e1.color = 0.30, (0.64, 0.36, 0.04, 1.0)    # warm liturgical amber-gold
    e2 = rmp.color_ramp.elements.new(0.56)
    e2.color = (0.48, 0.045, 0.065, 1.0)                     # deep ruby crimson
    e3 = rmp.color_ramp.elements.new(0.78)
    e3.color = (0.05, 0.28, 0.18, 1.0)                       # cathedral emerald
    nt.links.new(brk.outputs["Color"], rmp.inputs["Fac"])
    # Dark lead-came borders where brk.Fac == 1 (mortar)
    glass_col = _mix_rgba(nt, brk.outputs["Fac"], rmp.outputs["Color"], (0.025, 0.025, 0.025, 1.0))
    # Colored translucent/transparent glass + Fresnel sky reflection (ZERO self-emission -> realistic exterior + jewel-lit interior!)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(glass_col, tr.inputs["Color"])
    tlu = nt.nodes.new("ShaderNodeBsdfTranslucent")
    nt.links.new(glass_col, tlu.inputs["Color"])
    m_gt = nt.nodes.new("ShaderNodeMixShader")
    m_gt.inputs["Fac"].default_value = 0.38
    nt.links.new(tr.outputs[0], m_gt.inputs[1])
    nt.links.new(tlu.outputs[0], m_gt.inputs[2])
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.55, 0.62, 0.70, 1.0)
    gl.inputs["Roughness"].default_value = 0.09
    m_fres = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], m_fres.inputs["Fac"])
    nt.links.new(m_gt.outputs[0], m_fres.inputs[1])
    nt.links.new(gl.outputs[0], m_fres.inputs[2])
    m_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], m_sh.inputs["Fac"])
    nt.links.new(m_fres.outputs[0], m_sh.inputs[1])
    nt.links.new(tr.outputs[0], m_sh.inputs[2])
    nt.links.new(m_sh.outputs[0], out.inputs["Surface"])
    mats["stained_glass"] = m

    # 10. Sculpted White Marble (Exterior Statue of Virgin Mary, Altar Linen, Baptismal Rim) & Honed Pale Sanctuary Granite
    m, nt, bs = _new_mat("ST_White_Marble")
    bs.inputs["Base Color"].default_value = (0.88, 0.87, 0.84, 1.0)
    bs.inputs["Roughness"].default_value = 0.32
    mats["marble_white"] = m

    m, nt, bs = _new_mat("ST_Sanctuary_Granite")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 28.0
    n1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n1.outputs["Fac"], (0.58, 0.56, 0.52, 1.0), (0.74, 0.72, 0.68, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.24
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.35
    mats["granite"] = m

    m, nt, bs = _new_mat("ST_Dark_Granite")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 24.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n1.outputs["Fac"], (0.14, 0.13, 0.12, 1.0), (0.24, 0.23, 0.21, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.22
    mats["granite_dark"] = m

    # 11. Sanctuary Floor (Exposed Honed Terrazzo/Concrete — indiana_architect_p-13.png!) & Warm Wood Plank Floor (Newman Hall / Library)
    m, nt, bs = _new_mat("ST_Nave_Terrazzo")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Brick Width"].default_value = 1.20
    bt.inputs["Row Height"].default_value = 1.20
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Color1"].default_value = (0.52, 0.48, 0.42, 1.0)
    bt.inputs["Color2"].default_value = (0.48, 0.44, 0.38, 1.0)
    bt.inputs["Mortar"].default_value = (0.34, 0.31, 0.27, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.28
    mats["terrazzo"] = m

    m, nt, bs = _new_mat("ST_Wood_Plank_Floor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Brick Width"].default_value = 1.40
    bt.inputs["Row Height"].default_value = 0.16
    bt.inputs["Mortar Size"].default_value = 0.005
    bt.inputs["Color1"].default_value = (0.36, 0.22, 0.11, 1.0)
    bt.inputs["Color2"].default_value = (0.28, 0.16, 0.075, 1.0)
    bt.inputs["Mortar"].default_value = (0.14, 0.08, 0.04, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.36
    mats["wood_floor"] = m

    # 12. Liturgical Oak Pews, Heavy Timber Trusses, Cedar Acoustic Ceiling & Dark Walnut Accents
    m, nt, bs = _new_mat("ST_Church_Oak")
    bs.inputs["Base Color"].default_value = (0.34, 0.18, 0.075, 1.0)
    bs.inputs["Roughness"].default_value = 0.38
    mats["oak"] = m

    m, nt, bs = _new_mat("ST_Heavy_Timber_Dark")
    bs.inputs["Base Color"].default_value = (0.11, 0.052, 0.025, 1.0)
    bs.inputs["Roughness"].default_value = 0.44
    mats["timber_dark"] = m

    m, nt, bs = _new_mat("ST_Cedar_Ceiling_Deck")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Brick Width"].default_value = 2.40
    bt.inputs["Row Height"].default_value = 0.18
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Color1"].default_value = (0.42, 0.24, 0.11, 1.0)
    bt.inputs["Color2"].default_value = (0.35, 0.19, 0.085, 1.0)
    bt.inputs["Mortar"].default_value = (0.18, 0.09, 0.04, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.52
    mats["cedar_ceil"] = m

    # 13. Smooth Interior Painted Plaster, Acoustic Ceiling Grid & Office Carpet
    m, nt, bs = _new_mat("ST_Interior_Plaster")
    bs.inputs["Base Color"].default_value = (0.83, 0.80, 0.74, 1.0)
    bs.inputs["Roughness"].default_value = 0.76
    mats["plaster"] = m

    m, nt, bs = _new_mat("ST_Acoustic_Ceiling")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Brick Width"].default_value = 1.22
    bt.inputs["Row Height"].default_value = 0.61
    bt.inputs["Mortar Size"].default_value = 0.012
    bt.inputs["Color1"].default_value = (0.84, 0.82, 0.78, 1.0)
    bt.inputs["Color2"].default_value = (0.81, 0.79, 0.75, 1.0)
    bt.inputs["Mortar"].default_value = (0.58, 0.56, 0.53, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.86
    mats["ceil_grid"] = m

    m, nt, bs = _new_mat("ST_Office_Carpet")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.60
    bt.inputs["Row Height"].default_value = 0.60
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Color1"].default_value = (0.13, 0.15, 0.185, 1.0)
    bt.inputs["Color2"].default_value = (0.165, 0.185, 0.22, 1.0)
    bt.inputs["Mortar"].default_value = (0.085, 0.095, 0.115, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 18.0
    wv.inputs["Distortion"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, wv.outputs["Fac"], bt.outputs["Color"], (0.20, 0.22, 0.26, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.94
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.18
    bmp.inputs["Distance"].default_value = 0.003
    nt.links.new(wv.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    mats["carpet_office"] = m

    # 14. Liturgical Crimson Cushions, Muted Slate Fabric, Evergreen Foliage, Archival Books, Restroom Tile, Water
    m, nt, bs = _new_mat("ST_Liturgical_Crimson")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_c = nt.nodes.new("ShaderNodeTexNoise")
    n_c.inputs["Scale"].default_value = 42.0
    nt.links.new(tc.outputs["Object"], n_c.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n_c.outputs["Fac"], (0.21, 0.032, 0.038, 1.0), (0.28, 0.048, 0.052, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.86
    mats["crimson"] = m

    m, nt, bs = _new_mat("ST_Fabric_Slate")
    bs.inputs["Base Color"].default_value = (0.12, 0.15, 0.20, 1.0)
    bs.inputs["Roughness"].default_value = 0.86
    mats["fabric_slate"] = m

    m, nt, bs = _new_mat("ST_Book_Forest")
    bs.inputs["Base Color"].default_value = (0.042, 0.125, 0.075, 1.0)
    bs.inputs["Roughness"].default_value = 0.72
    mats["book_forest"] = m

    m, nt, bs = _new_mat("ST_Book_Tan")
    bs.inputs["Base Color"].default_value = (0.38, 0.29, 0.19, 1.0)
    bs.inputs["Roughness"].default_value = 0.72
    mats["book_tan"] = m

    m, nt, bs = _new_mat("ST_Book_Parchment")
    bs.inputs["Base Color"].default_value = (0.58, 0.53, 0.44, 1.0)
    bs.inputs["Roughness"].default_value = 0.74
    mats["book_parch"] = m

    m, nt, bs = _new_mat("ST_Screen_Dark")
    bs.inputs["Base Color"].default_value = (0.018, 0.022, 0.028, 1.0)
    bs.inputs["Roughness"].default_value = 0.12
    mats["screen_dark"] = m

    m, nt, bs = _new_mat("ST_Evergreen_Foliage")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 26.0
    n1.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n1.outputs["Fac"], (0.008, 0.026, 0.007, 1.0), (0.022, 0.056, 0.015, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.12
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.85
    bmp.inputs["Distance"].default_value = 0.035
    nt.links.new(n1.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    mats["foliage"] = m

    m, nt, bs = _new_mat("ST_Book_Navy")
    bs.inputs["Base Color"].default_value = (0.045, 0.085, 0.22, 1.0)
    bs.inputs["Roughness"].default_value = 0.65
    mats["book_navy"] = m

    m, nt, bs = _new_mat("ST_Restroom_Tile")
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

    m, nt, bs = _new_mat("ST_Porcelain")
    bs.inputs["Base Color"].default_value = (0.91, 0.91, 0.90, 1.0)
    bs.inputs["Roughness"].default_value = 0.14
    mats["porcelain"] = m

    m, nt, bs = _new_mat("ST_Mirror")
    bs.inputs["Base Color"].default_value = (0.88, 0.90, 0.92, 1.0)
    bs.inputs["Metallic"].default_value = 0.98
    bs.inputs["Roughness"].default_value = 0.03
    mats["mirror"] = m

    m, nt, bs = _new_mat("ST_Chalkboard_Green")
    bs.inputs["Base Color"].default_value = (0.045, 0.145, 0.085, 1.0)
    bs.inputs["Roughness"].default_value = 0.62
    mats["chalkboard"] = m

    m, nt, bs = _new_mat("ST_Baptismal_Water")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 14.0
    n1.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(_mix_rgba(nt, n1.outputs["Fac"], (0.09, 0.38, 0.50, 1.0), (0.18, 0.56, 0.68, 1.0)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.08
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.9
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.08
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(n1.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    mats["water"] = m

    m, nt, bs = _new_mat("ST_Piano_Black")
    bs.inputs["Base Color"].default_value = (0.015, 0.015, 0.018, 1.0)
    bs.inputs["Roughness"].default_value = 0.08
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.9
    mats["piano_black"] = m

    # 15. Native High-Output Architectural Emissive Lighting (ZERO Blender LIGHT objects inside asset!)
    m, nt, bs = _new_mat("ST_LED_Pendant_Warm")
    bs.inputs["Base Color"].default_value = (1.0, 0.94, 0.80, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (1.0, 0.90, 0.70, 1.0)
        bs.inputs["Emission Strength"].default_value = 46.0
    mats["led_warm"] = m

    m, nt, bs = _new_mat("ST_LED_Troffer_Neutral")
    bs.inputs["Base Color"].default_value = (1.0, 0.97, 0.90, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (1.0, 0.95, 0.86, 1.0)
        bs.inputs["Emission Strength"].default_value = 36.0
    mats["led_troffer"] = m

    m, nt, bs = _new_mat("ST_Sanctuary_Candle_Flame")
    bs.inputs["Base Color"].default_value = (1.0, 0.85, 0.45, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (1.0, 0.72, 0.25, 1.0)
        bs.inputs["Emission Strength"].default_value = 24.0
    mats["candle_glow"] = m

    m, nt, bs = _new_mat("ST_Sanctuary_Lamp_Red")
    bs.inputs["Base Color"].default_value = (0.95, 0.08, 0.06, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (1.0, 0.12, 0.08, 1.0)
        bs.inputs["Emission Strength"].default_value = 18.0
    mats["lamp_red"] = m

    m, nt, bs = _new_mat("ST_Exit_Green")
    bs.inputs["Base Color"].default_value = (0.04, 0.55, 0.14, 1.0)
    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (0.08, 0.92, 0.25, 1.0)
        bs.inputs["Emission Strength"].default_value = 6.5
    mats["exit_green"] = m

    return mats


# ---------------------------------------------------------------------------
# Clean BMesh Batch Builder (strictly butt-jointed, zero coplanar z-fighting)
# ---------------------------------------------------------------------------
class MeshBatch:
    def __init__(self, name, mat, smooth=False):
        self.name = name
        self.mat = mat
        self.smooth = smooth
        self.bm = bmesh.new()

    def box(self, center, size, rot_z=0.0, rot_euler=None):
        res = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = res["verts"]
        bmesh.ops.scale(self.bm, vec=size, verts=vs)
        if rot_euler is not None:
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=Euler(rot_euler, "XYZ").to_matrix(), verts=vs)
        elif rot_z:
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, "Z"), verts=vs)
        bmesh.ops.translate(self.bm, vec=center, verts=vs)

    def box_bounds(self, x0, x1, y0, y1, z0, z1):
        if abs(x1 - x0) < 1e-4 or abs(y1 - y0) < 1e-4 or abs(z1 - z0) < 1e-4:
            return
        self.box(((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)))

    def cyl(self, center, r1, r2, depth, segs=24, rot_euler=None):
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

    def prism_xz(self, pts_xz, y0, y1):
        """Extrude a 2D (x, z) profile along Y from y0 to y1 (great for clean triangular gables!)."""
        n = len(pts_xz)
        if n < 3:
            return
        va = [self.bm.verts.new((x, y0, z)) for x, z in pts_xz]
        vb = [self.bm.verts.new((x, y1, z)) for x, z in pts_xz]
        try:
            self.bm.faces.new(va)
            self.bm.faces.new(list(reversed(vb)))
            for i in range(n):
                j = (i + 1) % n
                self.bm.faces.new((va[i], vb[i], vb[j], va[j]))
        except ValueError:
            pass

    def sloped_slab(self, x0, y0, z0, x1, y1, z1, x2, y2, z2, x3, y3, z3, dz):
        """Build a clean thick sloped quad slab (roof slopes & monolithic stair soffits)."""
        t = [self.bm.verts.new(p) for p in ((x0, y0, z0), (x1, y1, z1), (x2, y2, z2), (x3, y3, z3))]
        b = [self.bm.verts.new((p[0], p[1], max(0.005, p[2] - dz))) for p in ((x0, y0, z0), (x1, y1, z1), (x2, y2, z2), (x3, y3, z3))]
        for fvs in ((t[0], t[1], t[2], t[3]), (b[3], b[2], b[1], b[0]),
                    (t[0], b[0], b[1], t[1]), (t[1], b[1], b[2], t[2]),
                    (t[2], b[2], b[3], t[3]), (t[3], b[3], b[0], t[0])):
            try:
                self.bm.faces.new(fvs)
            except ValueError:
                pass

    def wall_x_with_openings(self, x_start, x_end, y0, y1, z0, z1, openings):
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

    def wall_y_with_openings(self, x0, x1, y_start, y_end, z0, z1, openings):
        ops = sorted(openings, key=lambda o: o[0] - o[1] * 0.5)
        cur_y = y_start
        for yc_o, w, oz0, oz1 in ops:
            ya = max(y_start, yc_o - w * 0.5)
            yb = min(y_end, yc_o + w * 0.5)
            if ya > cur_y + 1e-4:
                self.box_bounds(x0, x1, cur_y, ya, z0, z1)
            if oz0 > z0 + 1e-4:
                self.box_bounds(x0, x1, ya, yb, z0, min(z1, oz0))
            if oz1 < z1 - 1e-4:
                self.box_bounds(x0, x1, ya, yb, max(z0, oz1), z1)
            cur_y = max(cur_y, yb)
        if y_end > cur_y + 1e-4:
            self.box_bounds(x0, x1, cur_y, y_end, z0, z1)

    def seg_wall_with_openings(self, p0, p1, thick, z0, z1, openings_u):
        """Extrude an angled wall segment from p0 to p1 (thick inward to the right of p0->p1) cut around openings=[(u_center, w, oz0, oz1)]."""
        v0, v1 = Vector((p0[0], p0[1], 0.0)), Vector((p1[0], p1[1], 0.0))
        dv = v1 - v0
        L = dv.length
        if L < 1e-4:
            return
        u_hat = dv / L
        # Inward right-hand normal (assuming CW polygon p0->p1)
        n_in = Vector((u_hat.y, -u_hat.x, 0.0))

        def emit_sub(ua, ub, za, zb):
            if ub - ua < 1e-4 or zb - za < 1e-4:
                return
            a = v0 + u_hat * ua
            b = v0 + u_hat * ub
            c = b + n_in * thick
            d = a + n_in * thick
            self.poly_extrude([(a.x, a.y), (b.x, b.y), (c.x, c.y), (d.x, d.y)], za, zb)

        ops = sorted(openings_u, key=lambda o: o[0] - o[1] * 0.5)
        cur_u = 0.0
        for uc, w, oz0, oz1 in ops:
            ua = max(0.0, uc - w * 0.5)
            ub = min(L, uc + w * 0.5)
            emit_sub(cur_u, ua, z0, z1)
            emit_sub(ua, ub, z0, min(z1, oz0))
            emit_sub(ua, ub, max(z0, oz1), z1)
            cur_u = max(cur_u, ub)
        emit_sub(cur_u, L, z0, z1)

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


def add_font(name, text, loc, size, mat, rot_euler=(0, 0, 0), extrude=0.005):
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
# 1. EXTERIOR SHELL: Exact GIS FID 852 Plinth, NW Bell Tower, 1950 Gable,
#    1964 Nave & Clerestory, East Sanctuary Apse, Connector & South 2-Story Wing
# ---------------------------------------------------------------------------
def build_exterior_shell(mats):
    b_brick = MeshBatch("ST_Ext_Brick", mats["brick"])
    b_stone = MeshBatch("ST_Ext_Limestone", mats["limestone"])
    b_conc = MeshBatch("ST_Ext_Concrete_Plinth_Steps", mats["concrete"])
    b_metal = MeshBatch("ST_Ext_DarkBronze_Metal", mats["dark_metal"])
    b_shingle = MeshBatch("ST_Ext_Brown_Shingle_Roofs", mats["roof_shingle"])
    b_flat = MeshBatch("ST_Ext_Dark_Flat_Roofs", mats["roof_flat"])
    b_glass = MeshBatch("ST_Ext_Clear_Glass", mats["glass_clear"])
    b_stained = MeshBatch("ST_Ext_Stained_Glass", mats["stained_glass"])
    b_steel = MeshBatch("ST_Ext_Cross_Hardware", mats["stainless"])
    b_marble = MeshBatch("ST_Ext_Mary_Statue_Marble", mats["marble_white"], smooth=True)
    b_bell = MeshBatch("ST_Ext_Tower_Bells", mats["bronze"], smooth=True)
    b_fol = MeshBatch("ST_Ext_Planter_Shrubs", mats["foliage"], smooth=True)
    b_led_w = MeshBatch("ST_Ext_Canopy_Tower_LEDs", mats["led_warm"])
    b_win_pl = MeshBatch("ST_Int_Window_Reveal_Plaster", mats["plaster"])

    # --- A. Authoritative GIS FID 852 Exact Foundation Plinth (Z = 0.00..0.055 m base pad, cleanly mitered flush at East Apse apex!) ---
    fp_data = json.loads(FOOTPRINT_JSON.read_text())
    ring = [(min(x, 22.88), y) if x > 22.88 else (x, y) for x, y in fp_data["local_outline_xy_m"][:-1]]
    b_conc.poly_extrude(ring, 0.00, 0.055)

    # --- B. ZONE 1: NW CORNER SQUARE BRICK BELL TOWER (X=-19.70..-16.30, Y=24.10..27.50, Z=0..20.10 m! ST-S1..ST-S3) ---
    tx0, tx1, ty0, ty1 = -19.70, -16.30, 24.10, 27.50
    tcx, tcy = (tx0 + tx1) * 0.5, (ty0 + ty1) * 0.5
    tw = 0.42
    # Concrete base plinth (0.055..0.65) + solid lower brick shaft (0.65..12.80) + hollow upper belfry walls (12.80..17.85)!
    b_conc.box_bounds(tx0 - 0.03, tx1 + 0.03, ty0 - 0.03, ty1 + 0.03, 0.055, Z_PLINTH)
    b_brick.box_bounds(tx0, tx1, ty0, ty1, Z_PLINTH, 12.80)
    # Hollow belfry chamber walls cleanly punched on ALL 4 faces for iconic Mondrian pale-limestone geometric screen grilles (Z=13.10..17.15, w=1.70 m)!
    belfry_op = [(tcx, 1.70, 13.10, 17.15)]
    belfry_op_y = [(tcy, 1.70, 13.10, 17.15)]
    b_brick.wall_x_with_openings(tx0, tx1, ty1 - tw, ty1, 12.80, Z_TOWER_TOP, belfry_op)             # North face
    b_brick.wall_x_with_openings(tx0, tx1, ty0, ty0 + tw, 12.80, Z_TOWER_TOP, belfry_op)             # South face
    b_brick.wall_y_with_openings(tx0, tx0 + tw, ty0 + tw, ty1 - tw, 12.80, Z_TOWER_TOP, belfry_op_y) # West face
    b_brick.wall_y_with_openings(tx1 - tw, tx1, ty0 + tw, ty1 - tw, 12.80, Z_TOWER_TOP, belfry_op_y) # East face

    # Iconic Pale-Limestone Geometric Pierced Belfry Screen Grilles (matched directly to homeofpurdue_exterior_2020.jpg & wbaa_exterior_2017.jpg!)
    def add_belfry_grille(center_xy, rot_z):
        cx, cy = center_xy
        # Outer pale limestone surround frame (1.76 x 4.10 m)
        b_stone.box((cx, cy, 13.12), (1.76, 0.20, 0.14), rot_z=rot_z)  # sill
        b_stone.box((cx, cy, 17.13), (1.76, 0.20, 0.14), rot_z=rot_z)  # head
        du = Vector((math.cos(rot_z), math.sin(rot_z), 0.0))
        for su in (-0.82, 0.82):
            p = Vector((cx, cy, 15.12)) + du * su
            b_stone.box(p, (0.12, 0.20, 4.05), rot_z=rot_z)
        # Interlocking vertical & horizontal asymmetric modernist limestone bars (exact visual rhythm of ST-S1/S2!)
        bars = [
            # (u_center, z_center, width, height)
            (-0.26, 15.12, 0.11, 3.92),  # main vertical left-center mullion
            ( 0.28, 15.65, 0.11, 2.86),  # upper-right vertical mullion
            ( 0.00, 16.25, 1.54, 0.11),  # upper cross bar
            (-0.54, 15.40, 0.56, 0.11),  # left mid horizontal bar
            ( 0.54, 14.90, 0.56, 0.11),  # right mid horizontal bar
            ( 0.02, 14.35, 1.54, 0.11),  # lower cross bar
            ( 0.02, 13.75, 0.11, 1.18),  # lower center vertical bar
            (-0.48, 13.75, 0.58, 0.11),  # lower-left bar
            ( 0.48, 15.75, 0.56, 0.11),  # upper-right bar
        ]
        for bu, bz, bw, bh in bars:
            p = Vector((cx, cy, bz)) + du * bu
            b_stone.box(p, (bw, 0.14, bh), rot_z=rot_z)

    add_belfry_grille((tcx, ty1 - 0.08), 0.0)
    add_belfry_grille((tcx, ty0 + 0.08), math.pi)
    add_belfry_grille((tx0 + 0.08, tcy), math.pi * 0.5)
    add_belfry_grille((tx1 - 0.08, tcy), -math.pi * 0.5)

    # Inside Hollow Bell Tower: 2 Bronze Church Bells on Steel Yokes + 2026 Interior LED Illumination!
    b_metal.box((tcx, tcy, 15.45), (2.40, 0.14, 0.14))
    for bx_off, r_b in ((-0.52, 0.42), (0.52, 0.34)):
        b_bell.cyl((tcx + bx_off, tcy, 14.85), r_b, r_b * 0.46, 0.72, segs=22)
        b_bell.sphere((tcx + bx_off, tcy, 15.20), r_b * 0.46)
        b_metal.cyl((tcx + bx_off, tcy, 14.48), 0.06, 0.06, 0.18, segs=12)
    b_led_w.box((tcx, tcy, 13.10), (1.40, 1.40, 0.06))  # warm interior tower LED uplight (summer 2026!)

    # Shallow Pyramidal Dark-Bronze Metal Tower Cap + Prof. Steve Visser Illuminated Stainless Cross (Z = 17.85..20.10 m!)
    b_metal.box_bounds(tx0 - 0.14, tx1 + 0.14, ty0 - 0.14, ty1 + 0.14, Z_TOWER_TOP, Z_TOWER_TOP + 0.18)
    # 4-sided pyramidal hipped cap
    bm_m = b_metal.bm
    vc0 = bm_m.verts.new((tx0 - 0.12, ty0 - 0.12, Z_TOWER_TOP + 0.18))
    vc1 = bm_m.verts.new((tx1 + 0.12, ty0 - 0.12, Z_TOWER_TOP + 0.18))
    vc2 = bm_m.verts.new((tx1 + 0.12, ty1 + 0.12, Z_TOWER_TOP + 0.18))
    vc3 = bm_m.verts.new((tx0 - 0.12, ty1 + 0.12, Z_TOWER_TOP + 0.18))
    vpk = bm_m.verts.new((tcx, tcy, Z_TOWER_ROOF_PEAK))
    for tri in ((vc0, vc1, vpk), (vc1, vc2, vpk), (vc2, vc3, vpk), (vc3, vc0, vpk)):
        bm_m.faces.new(tri)
    # Iconic Crowning Stainless Cross (Z = 18.40..20.10 m!)
    b_steel.box((tcx, tcy, 19.25), (0.14, 0.14, 1.70))
    b_steel.box((tcx, tcy, 19.62), (1.06, 0.14, 0.14))
    b_led_w.box((tcx, tcy, 19.25), (0.04, 0.16, 1.56))
    b_led_w.box((tcx, tcy, 19.62), (0.94, 0.16, 0.04))

    # White Marble Statue of the Virgin Mary on Brick/Limestone Corbel at NW Church Corner (ST-S1, ST-S3!)
    mx_s, my_s = -16.05, 29.48
    b_brick.box((mx_s, my_s + 0.22, 2.25), (0.72, 0.44, 0.90))
    b_stone.box((mx_s, my_s + 0.24, 2.75), (0.78, 0.48, 0.12))
    # Sculpted robed Virgin Mary figure (flowing gown, cloak, folded hands, veiled head!)
    b_marble.cyl((mx_s, my_s + 0.24, 3.25), 0.22, 0.14, 0.90, segs=18)
    b_marble.cyl((mx_s, my_s + 0.24, 3.92), 0.15, 0.12, 0.46, segs=18)
    b_marble.sphere((mx_s, my_s + 0.24, 4.18), 0.13, scale_vec=(1.1, 0.85, 0.72))
    b_marble.sphere((mx_s, my_s + 0.24, 4.38), 0.10, scale_vec=(0.95, 0.95, 1.15))

    # --- C. ZONE 2: 1950 ORIGINAL CHURCH PITCHED GABLE VOLUME (X=-19.65..-2.80, Y=-5.90..+29.40) ---
    # 1. Broad Windowless North Brick Gable Wall (X=-17.30..-2.80, Y=29.00..29.42, Z=0.65..13.55 m! ST-S1, ST-S2)
    # Closed cleanly all the way to X=-17.30 & tied to Bell Tower via West return wall (ZERO NW corner gap!), with interior doorway into North Coat Vestibule at X=-8.6!
    b_conc.box_bounds(-17.32, -14.43, 28.98, 29.45, 0.055, Z_PLINTH)
    b_conc.box_bounds(-17.32, -16.86, 27.50, 29.00, 0.055, Z_PLINTH)
    b_brick.wall_x_with_openings(-17.30, -2.80, 29.00, 29.42, Z_PLINTH, Z_GABLE_EAVE, [(-8.60, 1.80, Z_PLINTH, 2.55)])
    b_brick.box_bounds(-17.30, -16.88, 27.50, 29.00, Z_PLINTH, Z_AISLE_EAVE - 0.05)  # solid NW return wall behind Mary statue & Bell Tower (zero overlap w/ upper West wall)!
    # Exact triangular brick gable pediment (ridge at X = -9.90 m, Z = 13.55 m)
    x_ridge = -9.90
    b_brick.prism_xz([(-17.30, Z_GABLE_EAVE), (-2.80, Z_GABLE_EAVE), (x_ridge, Z_GABLE_RIDGE)], 29.00, 29.42)
    # South Gable Wall (Y = -5.90..-5.48, X = -17.30..-2.80, Z = 4.45..13.55 m above 1-story connector!)
    b_brick.box_bounds(-17.30, -2.80, -5.90, -5.48, Z_CONN_ROOF - 0.10, Z_GABLE_EAVE)
    b_brick.prism_xz([(-17.30, Z_GABLE_EAVE), (-2.80, Z_GABLE_EAVE), (x_ridge, Z_GABLE_RIDGE)], -5.90, -5.48)
    # Lower South Wall west of connector (X = -19.50..-13.38, Y = -5.90..-5.48, Z = 0.055..4.45 m)
    b_conc.box_bounds(-19.50, -13.38, -5.93, -5.48, 0.055, Z_PLINTH)
    b_brick.box_bounds(-19.50, -13.38, -5.90, -5.48, Z_PLINTH, Z_CONN_ROOF)

    # 2. Low Projecting Flat-Roofed North Brick Vestibule/Chapel Box under Gable (X=-14.43..-2.80, Y=29.42..31.48, Z=0..4.05 m! ST-S1)
    b_conc.box_bounds(-14.46, -2.80, 29.42, 31.51, 0.055, Z_PLINTH)
    b_brick.box_bounds(-14.43, -2.80, 31.06, 31.48, Z_PLINTH, 3.92)       # North windowless brick face
    b_brick.box_bounds(-14.43, -14.01, 29.42, 31.06, Z_PLINTH, 3.92)     # West cheek
    b_brick.box_bounds(-3.22, -2.80, 29.42, 31.06, Z_PLINTH, 3.92)       # East return beside main steps
    b_flat.box_bounds(-14.30, -2.85, 29.42, 31.35, 3.72, 3.90)
    b_metal.box_bounds(-14.48, -2.76, 29.42, 31.53, 3.92, 4.08)          # crisp dark-bronze fascia coping

    # 3. West Marsteller St Lower Side Aisle (X=-19.65..-17.30, Y=-5.90..+24.10, Z=0..4.15 m) & Upper West Nave Wall w/ 3 Large Stained-Glass Windows!
    b_conc.box_bounds(-19.68, -19.22, -5.90, 24.10, 0.055, Z_PLINTH)
    # Lower West aisle wall punched with 4 neat low vertical aisle windows
    w_low_ops = [(18.0, 1.35, 1.45, 3.35), (10.5, 1.35, 1.45, 3.35), (3.0, 1.35, 1.45, 3.35), (-2.4, 1.35, 1.45, 3.35)]
    b_brick.wall_y_with_openings(-19.65, -19.23, -5.48, 24.10, Z_PLINTH, Z_AISLE_EAVE, w_low_ops)
    for wy, ww, wz0, wz1 in w_low_ops:
        b_stone.box((-19.56, wy, wz0 - 0.05), (0.30, ww + 0.16, 0.10))
        b_metal.box((-19.44, wy, wz0 + 0.04), (0.14, ww, 0.08))
        b_metal.box((-19.44, wy, wz1 - 0.04), (0.14, ww, 0.08))
        b_metal.box((-19.44, wy - ww * 0.5 + 0.04, (wz0 + wz1) * 0.5), (0.14, 0.08, wz1 - wz0))
        b_metal.box((-19.44, wy + ww * 0.5 - 0.04, (wz0 + wz1) * 0.5), (0.14, 0.08, wz1 - wz0))
        b_stained.box((-19.44, wy, (wz0 + wz1) * 0.5), (0.03, ww - 0.14, wz1 - wz0 - 0.14))
    b_flat.box_bounds(-19.23, -17.30, -5.48, 24.10, Z_AISLE_EAVE - 0.18, Z_AISLE_EAVE - 0.02)
    b_metal.box_bounds(-19.70, -19.18, -5.92, 24.10, Z_AISLE_EAVE, Z_AISLE_EAVE + 0.14)

    # Upper West Nave Wall (X=-17.30..-16.88, Y=-5.48..+29.00, Z=4.15..8.95 m) punched with EXACTLY 3 LARGE PALE-LIMESTONE-FRAMED STAINED-GLASS WINDOWS (ST-S3, ST-S6!)
    w_big_ops = [(18.0, 2.35, 4.65, 8.35), (10.5, 2.35, 4.65, 8.35), (3.0, 2.35, 4.65, 8.35)]
    b_brick.wall_y_with_openings(-17.30, -16.88, -5.48, 29.00, Z_AISLE_EAVE - 0.05, Z_GABLE_EAVE, w_big_ops)
    for wy, ww, wz0, wz1 in w_big_ops:
        # Pale Indiana limestone 4-sided exterior window surround (matching pinola_photo_2025-01-03.jpg!)
        b_stone.box((-17.24, wy, wz0 - 0.08), (0.28, ww + 0.34, 0.16))
        b_stone.box((-17.24, wy, wz1 + 0.08), (0.28, ww + 0.34, 0.16))
        b_stone.box((-17.24, wy - ww * 0.5 - 0.08, (wz0 + wz1) * 0.5), (0.28, 0.16, wz1 - wz0))
        b_stone.box((-17.24, wy + ww * 0.5 + 0.08, (wz0 + wz1) * 0.5), (0.28, 0.16, wz1 - wz0))
        # Dark-bronze mullions + luminous liturgical stained glass
        for ym in (-0.75, 0.0, 0.75):
            b_metal.box((-17.09, wy + ym, (wz0 + wz1) * 0.5), (0.14, 0.06, wz1 - wz0))
        for zm in (wz0 + 1.20, wz0 + 2.45):
            b_metal.box((-17.09, wy, zm), (0.14, ww, 0.06))
        b_stained.box((-17.09, wy, (wz0 + wz1) * 0.5), (0.03, ww - 0.08, wz1 - wz0 - 0.08))

    # 4. 1950 Pitched Brown Architectural Asphalt-Shingle Gable Roof (X=-17.65..-2.72, Y=-6.10..+29.65! ST-S4)
    # West slope: (-17.65, eave 8.75) -> (x_ridge=-9.90, 13.55); East slope: (-9.90, 13.55) -> (-2.72, 9.08)
    b_shingle.sloped_slab(-17.65, -6.10, 8.72,  x_ridge, -6.10, Z_GABLE_RIDGE,  x_ridge, 29.65, Z_GABLE_RIDGE,  -17.65, 29.65, 8.72, 0.24)
    b_shingle.sloped_slab(x_ridge, -6.10, Z_GABLE_RIDGE,  -2.72, -6.10, 9.08,  -2.72, 29.65, 9.08,  x_ridge, 29.65, Z_GABLE_RIDGE, 0.24)
    b_metal.box((x_ridge, 11.77, Z_GABLE_RIDGE + 0.06), (0.28, 35.80, 0.12))  # ridge cap
    b_metal.box((-17.68, 11.77, 8.64), (0.12, 35.80, 0.24))                 # West eave gutter fascia
    b_metal.box_bounds(-2.88, -2.74, -5.90, 29.10, 8.95, Z_NAVE_FASCIA)     # watertight valley flashing at 1950/1964 roof junction

    # --- D. ZONE 3: 1964 MAIN CHURCH ADDITION (North Main Entry, Slotted Limestone Panel, Clerestory Ribbon & East Sanctuary Apse!) ---
    # 1. Iconic Pale Indiana Limestone Vertical Slotted Panel (X=-2.80..+0.80, Y=29.00..29.42, Z=3.96..8.35 m! ST-S1, ST-S2!)
    # Cleanly PUNCHED with 2 staggered vertical columns of narrow dark horizontal slot windows (7 left, 8 right!)
    lx0, lx1 = -2.80, 0.80
    # Build 3 vertical strips: solid left border (-2.80..-1.65), left slotted column (-1.65..-1.05), center divider (-1.05..-0.85), right slotted column (-0.85..-0.25), solid right border (-0.25..+0.80)
    b_stone.box_bounds(lx0, -1.65, 29.00, 29.42, 3.96, Z_NAVE_CLER_BOT)
    b_stone.box_bounds(-1.05, -0.85, 29.00, 29.42, 3.96, Z_NAVE_CLER_BOT)
    b_stone.box_bounds(-0.25, lx1, 29.00, 29.42, 3.96, Z_NAVE_CLER_BOT)
    for col_x0, col_x1, z_slots in (
        (-1.65, -1.05, [4.55, 5.02, 5.49, 5.96, 6.43, 6.90, 7.37]),
        (-0.85, -0.25, [4.78, 5.25, 5.72, 6.19, 6.66, 7.13, 7.60, 7.98]),
    ):
        cur_z = 3.96
        for zs in z_slots:
            za, zb = zs - 0.11, zs + 0.11
            b_stone.box_bounds(col_x0, col_x1, 29.00, 29.42, cur_z, za)
            # Dark-bronze recessed slot window glass
            b_metal.box(((col_x0 + col_x1) * 0.5, 29.20, za + 0.015), (col_x1 - col_x0, 0.14, 0.03))
            b_metal.box(((col_x0 + col_x1) * 0.5, 29.20, zb - 0.015), (col_x1 - col_x0, 0.14, 0.03))
            b_glass.box(((col_x0 + col_x1) * 0.5, 29.20, zs), (col_x1 - col_x0 - 0.04, 0.03, zb - za - 0.06))
            cur_z = zb
        b_stone.box_bounds(col_x0, col_x1, 29.00, 29.42, cur_z, Z_NAVE_CLER_BOT)

    # 2. North Main Entrance: 4 Concrete Steps + Handrails + Tight Dark Flat Entrance Canopy + Recessed Glazed Bronze Triple Doors (ST-S1, ST-S2!)
    for si in range(4):
        sy_front = 31.50 - si * 0.34
        sz_top = 0.14 * (si + 1)
        b_conc.box_bounds(-2.75, 1.55, 28.45, sy_front, max(0.055, sz_top - 0.14), sz_top)
    # Dark-bronze entrance step handrails
    for rx_h in (-2.55, -0.60, 1.35):
        b_metal.rod((rx_h, 31.42, 0.14), (rx_h, 31.42, 1.04), 0.020)
        b_metal.rod((rx_h, 30.28, 0.56), (rx_h, 30.28, 1.46), 0.020)
        b_metal.rod((rx_h, 31.42, 1.04), (rx_h, 30.28, 1.46), 0.022)
    # Projecting Flat Dark-Bronze Entrance Canopy (X=-2.80..+1.85, Y=28.45..31.25, Z=3.66..3.96 m — exact proportion of wbaa_exterior_2017.jpg!)
    b_metal.box_bounds(-2.80, 1.85, 28.45, 31.25, 3.66, 3.96)
    for lx_c in (-1.75, -0.55, 0.65):
        b_led_w.cyl((lx_c, 30.00, 3.65), 0.11, 0.11, 0.02, segs=16)
    # Warm brick porch cheek walls framing the deeply recessed bronze entrance doors (Y = 28.50!)
    b_brick.box_bounds(1.35, 1.78, 28.50, 29.22, Z_PLINTH, 3.96)
    b_brick.box_bounds(-3.22, -2.75, 28.50, 29.42, Z_PLINTH, 3.96)
    # Recessed Glazed Bronze North Entrance Storefront (X=-2.75..+1.35, Y=28.58, Z=0.56..3.66 m!)
    b_metal.box((-0.70, 28.58, 3.58), (4.10, 0.16, 0.14))
    b_metal.box((-0.70, 28.58, 2.72), (4.10, 0.14, 0.09))
    for mx_d in (-2.70, -1.70, -0.70, 0.30, 1.30):
        b_metal.box((mx_d, 28.58, 2.11), (0.08, 0.16, 3.10))
    b_glass.box((-0.70, 28.58, 1.66), (4.00, 0.03, 2.08))
    b_glass.box((-0.70, 28.58, 3.14), (4.00, 0.03, 0.74))
    b_metal.box((-0.70, 28.58, 0.68), (4.00, 0.06, 0.22))
    for px_d in (-1.20, -0.20, 0.80):
        b_steel.box((px_d, 28.68, 1.56), (0.62, 0.04, 0.04))

    # 3. North-East Brick Nave Wall (X=+0.80..+14.80, Y=28.80..29.22) + Iconic 3D Cream Emblem (LEFT/East!) & Lettering + Organic Boxwood Hedge Planter (ST-S1, ST-S2!)
    b_conc.box_bounds(1.35, 14.80, 28.78, 29.25, 0.055, Z_PLINTH)
    b_brick.box_bounds(1.35, 14.80, 28.80, 29.22, Z_PLINTH, 3.96)
    b_brick.box_bounds(0.80, 14.80, 28.80, 29.22, 3.96, Z_NAVE_CLER_BOT)
    # Iconic Concrete Planter Curb + Smoothly Sculpted Multi-Lobe Organic Boxwood Shrubs & Softly Tapered Conifer (EXT-1, wbaa_exterior_2017.jpg!)
    b_conc.box_bounds(2.60, 14.60, 29.22, 30.48, 0.055, 0.64)
    b_metal.box_bounds(2.72, 14.48, 29.24, 30.36, 0.60, 0.65)  # dark soil/mulch bed
    # 9 organic multi-lobe rounded evergreen boxwood shrubs (smoothly subdivided overlapping organic domes — ZERO sharp cubes!)
    for idx_h in range(9):
        hx = 4.25 + idx_h * 1.18
        h_var = 0.08 * math.sin(idx_h * 1.9)
        # Main lower organic shrub cushion + 5 overlapping rounded botanical foliage lobes
        b_fol.sphere((hx, 29.82, 0.96 + h_var), 0.56, u_segs=14, v_segs=10, scale_vec=(1.22, 0.88, 0.82))
        for dlx, dly, dlz, r_l in (
            (-0.32, 0.14, 0.18, 0.36),
            ( 0.30, 0.12, 0.22, 0.38),
            ( 0.02,-0.16, 0.30, 0.40),
            (-0.18, 0.22, 0.08, 0.32),
            ( 0.22,-0.10, 0.14, 0.34),
        ):
            b_fol.sphere((hx + dlx, 29.82 + dly, 0.96 + h_var + dlz), r_l, u_segs=12, v_segs=8, scale_vec=(1.10, 0.92, 0.88))
    # Softly tapered sculpted weeping evergreen conifer at West end of planter (smooth overlapping rounded conical bough tiers — wbaa_exterior_2017.jpg!)
    b_metal.cyl((3.25, 29.80, 1.55), 0.055, 0.02, 1.95, segs=10)
    for kz_t in range(11):
        frac = kz_t / 10.0
        z_t = 0.82 + kz_t * 0.26
        r_tier = max(0.08, 0.54 * (1.0 - 0.82 * frac))
        b_fol.sphere((3.25, 29.80, z_t), r_tier, u_segs=14, v_segs=10, scale_vec=(1.02, 0.95, 0.88))
        if kz_t < 9:
            for kb in range(5):
                ab = kb * (2.0 * math.pi / 5.0) + kz_t * 0.65
                b_fol.sphere(
                    (3.25 + r_tier * 0.62 * math.cos(ab), 29.80 + r_tier * 0.62 * math.sin(ab), z_t - 0.05),
                    r_tier * 0.52, u_segs=10, v_segs=8, scale_vec=(1.0, 1.0, 0.78),
                )
    # Iconic 3D Cream/Limestone Arch Emblem (LEFT/East at X=12.15!) + 'ST. THOMAS AQUINAS / THE CATHOLIC CENTER AT PURDUE' (centered at X=7.25 — exact order of wbaa_exterior_2017.jpg!)
    ex_l, ey_l, ez_l = 12.15, 29.25, 5.42
    for dx_e in (-0.28, 0.0, 0.28):
        b_stone.cyl((ex_l + dx_e, ey_l, ez_l + 0.34), 0.085, 0.085, 0.04, segs=14, rot_euler=(math.pi * 0.5, 0.0, 0.0))
        b_stone.box((ex_l + dx_e, ey_l, ez_l - 0.10), (0.14, 0.04, 0.56))
    b_stone.box((ex_l, ey_l, ez_l + 0.14), (0.72, 0.04, 0.12))
    add_font("ST_North_Sign_Main", "ST. THOMAS AQUINAS", (7.35, 29.25, 5.62), 0.52, mats["limestone"], rot_euler=(math.pi * 0.5, 0.0, math.pi), extrude=0.014)
    add_font("ST_North_Sign_Sub", "THE CATHOLIC CENTER AT PURDUE", (7.35, 29.25, 5.10), 0.26, mats["limestone"], rot_euler=(math.pi * 0.5, 0.0, math.pi), extrude=0.010)

    # 4. Continuous Dark-Bronze Horizontal Upper Clerestory Glazing Ribbon (X=-2.80..+14.80, Z=8.35..9.55 m, dense mullions matching wbaa_exterior_2017.jpg!)
    b_metal.box_bounds(-2.80, 14.80, 28.80, 29.22, Z_NAVE_CLER_BOT, Z_NAVE_CLER_BOT + 0.10)
    b_metal.box_bounds(-2.80, 14.80, 28.80, 29.22, Z_NAVE_CLER_TOP - 0.10, Z_NAVE_CLER_TOP)
    b_glass.box((6.00, 29.02, (Z_NAVE_CLER_BOT + Z_NAVE_CLER_TOP) * 0.5), (17.45, 0.03, Z_NAVE_CLER_TOP - Z_NAVE_CLER_BOT - 0.18))
    for k_m in range(21):
        xm = -2.76 + k_m * (17.52 / 20.0)
        b_metal.box((xm, 29.02, (Z_NAVE_CLER_BOT + Z_NAVE_CLER_TOP) * 0.5), (0.075, 0.22, Z_NAVE_CLER_TOP - Z_NAVE_CLER_BOT))
    # Continuous Dark-Bronze Upper Fascia Coping along North Nave
    b_metal.box_bounds(-2.82, 14.84, 28.76, 29.28, Z_NAVE_CLER_TOP, Z_NAVE_FASCIA)

    # 5. East Projecting Trapezoidal Sanctuary Apse + Altar-Side Stained-Glass Windows + Brown Pitched Apse Roof (ST-S4, ST-S5, ST-S6!)
    # Follow simplified clean CW segments matching FID 852 East perimeter:
    # NE corner (14.80, 29.00) -> (16.90, 21.25) -> (19.00, 21.20) -> (21.38, 12.12) -> East Apex (22.90, 11.35) -> (21.38, 10.58) -> (18.51, 1.53) -> (17.60, -6.06)
    east_pts = [
        (14.80, 29.00),
        (16.90, 21.25),
        (19.00, 21.20),
        (21.40, 12.12),
        (22.90, 11.35),
        (21.40, 10.58),
        (18.51,  1.53),
        (17.60, -6.06),
    ]
    for i in range(len(east_pts) - 1):
        p0, p1 = east_pts[i], east_pts[i + 1]
        dv = Vector((p1[0] - p0[0], p1[1] - p0[1], 0.0))
        L = dv.length
        ang = math.atan2(dv.y, dv.x)
        n_in = Vector((dv.y, -dv.x, 0.0)).normalized()
        # Concrete plinth
        b_conc.seg_wall_with_openings(p0, p1, 0.44, 0.055, Z_PLINTH, [])
        # Tall floor-to-ceiling North-East & South-East altar-side stained-glass lancets on segments 0, 2, 5, 6!
        ops = []
        if i in (0, 2, 5, 6) and L > 5.5:
            ops = [(L * 0.30, 1.45, 1.45, 8.20), (L * 0.68, 1.45, 1.45, 8.20)]
        b_brick.seg_wall_with_openings(p0, p1, 0.42, Z_PLINTH, Z_NAVE_CLER_BOT, ops)
        for uc, ww, oz0, oz1 in ops:
            pm = Vector((p0[0], p0[1], 0.0)) + (dv / L) * uc + n_in * 0.20
            b_stone.box((pm.x, pm.y, oz0 - 0.06), (ww + 0.22, 0.46, 0.12), rot_z=ang)
            b_stone.box((pm.x, pm.y, oz1 + 0.06), (ww + 0.22, 0.46, 0.12), rot_z=ang)
            b_metal.box((pm.x, pm.y, (oz0 + oz1) * 0.5), (0.07, 0.16, oz1 - oz0), rot_z=ang)
            b_stained.box((pm.x, pm.y, (oz0 + oz1) * 0.5), (ww - 0.08, 0.03, oz1 - oz0 - 0.08), rot_z=ang)
            for zm in (oz0 + 2.2, oz0 + 4.5):
                b_metal.box((pm.x, pm.y, zm), (ww, 0.16, 0.07), rot_z=ang)
        # Continuous upper East clerestory glazing ribbon (full 0.42 m wall-thickness sill/head + crisp vertical mullions, ZERO sky gaps!)
        if i in (0, 1, 6):
            b_metal.seg_wall_with_openings(p0, p1, 0.42, Z_NAVE_CLER_BOT, Z_NAVE_CLER_BOT + 0.10, [])
            b_metal.seg_wall_with_openings(p0, p1, 0.42, Z_NAVE_CLER_TOP - 0.10, Z_NAVE_CLER_TOP, [])
            pm_c = (Vector((p0[0], p0[1], 0.0)) + Vector((p1[0], p1[1], 0.0))) * 0.5 + n_in * 0.21
            b_glass.box((pm_c.x, pm_c.y, (Z_NAVE_CLER_BOT + Z_NAVE_CLER_TOP) * 0.5), (L - 0.06, 0.03, Z_NAVE_CLER_TOP - Z_NAVE_CLER_BOT - 0.18), rot_z=ang)
            n_em = max(2, int(L / 1.05))
            for km in range(n_em + 1):
                pm_m = Vector((p0[0], p0[1], 0.0)) + (dv / L) * (L * km / n_em) + n_in * 0.21
                b_metal.box((pm_m.x, pm_m.y, (Z_NAVE_CLER_BOT + Z_NAVE_CLER_TOP) * 0.5), (0.075, 0.22, Z_NAVE_CLER_TOP - Z_NAVE_CLER_BOT), rot_z=ang)
        else:
            b_brick.seg_wall_with_openings(p0, p1, 0.42, Z_NAVE_CLER_BOT, Z_NAVE_CLER_TOP, [])
        # Dark-bronze roof fascia coping
        b_metal.seg_wall_with_openings(p0, p1, 0.48, Z_NAVE_CLER_TOP, Z_NAVE_FASCIA, [])

    # 6. South Nave Wall (X=+3.55..+17.60, Y=-6.06) w/ Continuous South Upper Clerestory Glazing Ribbon!
    b_conc.box_bounds(3.55, 17.60, -6.09, -5.62, 0.055, Z_PLINTH)
    b_brick.box_bounds(3.55, 17.60, -6.06, -5.64, Z_PLINTH, Z_NAVE_CLER_BOT)
    b_metal.box_bounds(3.55, 17.60, -6.00, -5.74, Z_NAVE_CLER_BOT, Z_NAVE_CLER_BOT + 0.08)
    b_metal.box_bounds(3.55, 17.60, -6.00, -5.74, Z_NAVE_CLER_TOP - 0.08, Z_NAVE_CLER_TOP)
    b_glass.box((10.575, -5.88, (Z_NAVE_CLER_BOT + Z_NAVE_CLER_TOP) * 0.5), (13.90, 0.03, Z_NAVE_CLER_TOP - Z_NAVE_CLER_BOT - 0.18))
    for k_m in range(11):
        xm = 3.60 + k_m * (13.95 / 10.0)
        b_metal.box((xm, -5.88, (Z_NAVE_CLER_BOT + Z_NAVE_CLER_TOP) * 0.5), (0.075, 0.16, Z_NAVE_CLER_TOP - Z_NAVE_CLER_BOT))
    b_metal.box_bounds(3.52, 17.64, -6.10, -5.60, Z_NAVE_CLER_TOP, Z_NAVE_FASCIA)
    # South Nave Wall above 1-story connector (X=-2.80..+3.55, Y=-6.06, Z=4.45..9.95 m!)
    b_brick.box_bounds(-2.80, 3.55, -6.06, -5.64, Z_CONN_ROOF - 0.10, Z_NAVE_CLER_BOT)
    b_brick.box_bounds(-2.80, 3.55, -6.06, -5.64, Z_NAVE_CLER_BOT, Z_NAVE_CLER_TOP)
    b_metal.box_bounds(-2.80, 3.52, -6.10, -5.60, Z_NAVE_CLER_TOP, Z_NAVE_FASCIA)

    # 7. Broad Dark-Gray Flat Nave Roof (Z=9.58 m) + Projecting Brown Pitched Shingle East Sanctuary Apse Roof (ST-S4!)
    nave_roof_poly = [(-2.80, -5.68), (17.20, -5.68), (18.15, 1.60), (21.00, 10.60), (21.00, 12.10), (18.60, 20.85), (16.55, 20.90), (14.45, 28.85), (-2.80, 28.85)]
    b_flat.poly_extrude(nave_roof_poly, Z_NAVE_ROOF - 0.20, Z_NAVE_ROOF)
    # Distinct Projecting Brown Shingle Pitched East Sanctuary Apse Roof (exact match to indiana_2023_ortho_st_thomas_overlay.jpg!)
    y_ap = 11.35
    # Clean watertight hipped/pitched East Apse roof volume
    bm_s = b_shingle.bm
    va_nw = bm_s.verts.new((16.20, 20.80, Z_NAVE_FASCIA))
    va_ne = bm_s.verts.new((18.90, 20.75, Z_NAVE_FASCIA))
    va_ee = bm_s.verts.new((22.75, y_ap,  Z_NAVE_FASCIA))
    va_se = bm_s.verts.new((18.45,  1.80, Z_NAVE_FASCIA))
    va_sw = bm_s.verts.new((16.20,  1.80, Z_NAVE_FASCIA))
    va_rw = bm_s.verts.new((16.20, y_ap,  Z_APSE_RIDGE))
    va_re = bm_s.verts.new((20.80, y_ap,  Z_APSE_RIDGE))
    for fvs in (
        (va_sw, va_se, va_re, va_rw),  # South slope
        (va_rw, va_re, va_ne, va_nw),  # North slope
        (va_se, va_ee, va_re),         # SE hip
        (va_ee, va_ne, va_re),         # NE hip
        (va_nw, va_sw, va_rw),         # West gable closing back into flat roof
        (va_nw, va_ne, va_ee, va_se, va_sw),  # watertight underside base
    ):
        try:
            bm_s.faces.new(fvs)
        except ValueError:
            pass
    b_metal.box((18.50, y_ap, Z_APSE_RIDGE + 0.05), (4.65, 0.22, 0.10))

    # --- E. ZONE 4: 1-STORY CONNECTOR COURTYARD LINK (X=-13.38..+3.55, Y=-15.25..-5.90, Z=0..4.75 m) & Courtyard Screen Wall ---
    b_conc.box_bounds(-13.41, -12.96, -15.25, -5.90, 0.055, Z_PLINTH)
    b_conc.box_bounds(3.13, 3.58, -15.25, -5.90, 0.055, Z_PLINTH)
    # West & East connector walls with courtyard windows
    conn_w_ops = [(-10.5, 3.60, 1.15, 3.25)]
    conn_e_ops = [(-10.5, 3.60, 1.15, 3.25)]
    b_brick.wall_y_with_openings(-13.38, -12.96, -15.25, -5.90, Z_PLINTH, Z_CONN_ROOF, conn_w_ops)
    b_brick.wall_y_with_openings(3.13, 3.55, -15.25, -5.90, Z_PLINTH, Z_CONN_ROOF, conn_e_ops)
    for cx_w, in_sign in ((-13.17, 1), (3.34, -1)):
        b_glass.box((cx_w, -10.5, 2.20), (0.03, 3.48, 1.98))
        b_metal.box((cx_w, -10.5, 1.18), (0.16, 3.60, 0.08))
        b_metal.box((cx_w, -10.5, 3.22), (0.16, 3.60, 0.08))
        for my_c in (-12.26, -11.08, -9.92, -8.74):
            b_metal.box((cx_w, my_c, 2.20), (0.16, 0.07, 2.10))
        # Painted-plaster interior window reveal liners & stone interior sill (ZERO raw brick in reveals!)
        rx_in = cx_w + in_sign * 0.16
        b_stone.box((rx_in, -10.5, 1.16), (0.24, 3.64, 0.04))
        b_win_pl.box((rx_in, -10.5, 3.24), (0.22, 3.62, 0.03))
        b_win_pl.box((rx_in, -12.31, 2.20), (0.22, 0.03, 2.10))
        b_win_pl.box((rx_in, -8.69, 2.20), (0.22, 0.03, 2.10))
    b_flat.box_bounds(-13.00, 3.16, -15.25, -5.90, Z_CONN_ROOF - 0.16, Z_CONN_ROOF)
    b_metal.box_bounds(-13.44, -12.92, -15.25, -5.90, Z_CONN_ROOF, Z_CONN_COPING)
    b_metal.box_bounds(3.09, 3.61, -15.25, -5.90, Z_CONN_ROOF, Z_CONN_COPING)
    # Exact GIS FID 852 East Courtyard Brick Screen Wall (X=3.55..14.08, Y=-12.30..-10.42, Z=0..2.45 m) + 2 Mechanical Chiller Units (ST-S4!)
    b_conc.box_bounds(3.55, 14.08, -12.32, -10.40, 0.055, 0.45)
    b_brick.box_bounds(3.55, 14.08, -12.30, -10.42, 0.45, 2.35)
    b_stone.box_bounds(3.55, 14.12, -12.34, -10.38, 2.35, 2.48)
    for hx_m in (5.6, 7.6):
        b_metal.box((hx_m, -8.2, 1.10), (1.45, 2.20, 2.05))
        for fy_m in (-8.8, -8.2, -7.6):
            b_steel.cyl((hx_m, fy_m, 2.16), 0.24, 0.24, 0.06, segs=16)

    # --- F. ZONE 5: SOUTH 2-STORY OFFICE, CLASSROOM & NEWMAN HALL WING (X=-14.95..+17.48, Y=-33.50..-15.25, Z=0..8.15 m!) ---
    sx0, sx1, sy0, sy1 = -14.95, 17.48, -33.50, -15.25
    # Concrete base plinth (cut cleanly at South parking entrance X=-2.0..+2.0 AND North Connector opening X=-12.96..+3.13 -> 100% FLUSH WALKABLE FLOOR!)
    b_conc.box_bounds(sx0 - 0.03, -2.00, sy0 - 0.03, sy0 + 0.42, 0.055, Z_PLINTH)
    b_conc.box_bounds(2.00, sx1 + 0.03, sy0 - 0.03, sy0 + 0.42, 0.055, Z_PLINTH)
    b_conc.box_bounds(sx0 - 0.03, sx0 + 0.42, sy0 + 0.42, sy1 + 0.03, 0.055, Z_PLINTH)
    b_conc.box_bounds(sx1 - 0.42, sx1 + 0.03, sy0 + 0.42, sy1 + 0.03, 0.055, Z_PLINTH)
    b_conc.box_bounds(sx0 + 0.42, -12.96, sy1 - 0.42, sy1 + 0.03, 0.055, Z_PLINTH)
    b_conc.box_bounds(3.13, sx1 - 0.42, sy1 - 0.42, sy1 + 0.03, 0.055, Z_PLINTH)

    # Helper to frame punched 2025 modern dark-bronze rectangular windows + 4-sided interior plaster reveal liners & stone sills (ZERO raw brick indoors!)
    def frame_rect_win(center, width, height, axis="Y", out_sign=-1):
        cx, cy, cz = center
        in_sign = -out_sign
        if axis == "Y":
            b_stone.box((cx, cy + out_sign * 0.04, cz - height * 0.5 - 0.05), (width + 0.16, 0.46, 0.10))
            b_metal.box((cx, cy, cz - height * 0.5 + 0.04), (width, 0.16, 0.08))
            b_metal.box((cx, cy, cz + height * 0.5 - 0.04), (width, 0.16, 0.08))
            for dx in (-width * 0.5 + 0.04, 0.0, width * 0.5 - 0.04):
                b_metal.box((cx + dx, cy, cz), (0.07, 0.16, height))
            b_glass.box((cx, cy, cz), (width - 0.10, 0.03, height - 0.14))
            # 4-sided interior painted-plaster reveal casing + pale interior sill (covers brick jamb thickness cleanly!)
            ry_in = cy + in_sign * 0.16
            b_stone.box((cx, ry_in + in_sign * 0.02, cz - height * 0.5 + 0.015), (width + 0.08, 0.24, 0.035))
            b_win_pl.box((cx, ry_in, cz + height * 0.5 - 0.01), (width + 0.04, 0.22, 0.025))
            b_win_pl.box((cx - width * 0.5 + 0.01, ry_in, cz), (0.025, 0.22, height))
            b_win_pl.box((cx + width * 0.5 - 0.01, ry_in, cz), (0.025, 0.22, height))
        else:
            b_stone.box((cx + out_sign * 0.04, cy, cz - height * 0.5 - 0.05), (0.46, width + 0.16, 0.10))
            b_metal.box((cx, cy, cz - height * 0.5 + 0.04), (0.16, width, 0.08))
            b_metal.box((cx, cy, cz + height * 0.5 - 0.04), (0.16, width, 0.08))
            for dy in (-width * 0.5 + 0.04, 0.0, width * 0.5 - 0.04):
                b_metal.box((cx, cy + dy, cz), (0.16, 0.07, height))
            b_glass.box((cx, cy, cz), (0.03, width - 0.10, height - 0.14))
            # 4-sided interior painted-plaster reveal casing + pale interior sill
            rx_in = cx + in_sign * 0.16
            b_stone.box((rx_in + in_sign * 0.02, cy, cz - height * 0.5 + 0.015), (0.24, width + 0.08, 0.035))
            b_win_pl.box((rx_in, cy, cz + height * 0.5 - 0.01), (0.22, width + 0.04, 0.025))
            b_win_pl.box((rx_in, cy - width * 0.5 + 0.01, cz), (0.22, 0.025, height))
            b_win_pl.box((rx_in, cy + width * 0.5 - 0.01, cz), (0.22, 0.025, height))

    # South Wall (Y = -33.50): 2-story 2025 dark-bronze windows + South Glazed Entrance (X=-2.0..+2.0)
    s_l1_x = [-12.2, -8.8, -5.4, 5.4, 8.8, 12.2, 15.0]
    s_l2_x = [-12.2, -8.8, -5.4, -1.6, 1.6, 5.4, 8.8, 12.2, 15.0]
    s_ops_l1 = [(x, 1.75, 1.15, 2.85) for x in s_l1_x] + [(0.0, 4.00, 0.06, 2.85)]
    s_ops_l2 = [(x, 1.75, 4.75, 6.45) for x in s_l2_x]
    b_brick.wall_x_with_openings(sx0, sx1, sy0, sy0 + 0.42, Z_PLINTH, 3.85, s_ops_l1)
    b_brick.wall_x_with_openings(sx0, sx1, sy0, sy0 + 0.42, 3.85, Z_SWING_PARAPET, s_ops_l2)
    for x in s_l1_x:
        frame_rect_win((x, sy0 + 0.20, 2.00), 1.75, 1.70, "Y", -1)
    for x in s_l2_x:
        frame_rect_win((x, sy0 + 0.20, 5.60), 1.75, 1.70, "Y", -1)
    # South Parking Glazed Entrance Storefront + Canopy
    b_metal.box((0.0, sy0 - 0.65, 3.05), (4.50, 1.35, 0.18))
    b_glass.box((0.0, sy0 + 0.18, 1.48), (3.85, 0.03, 2.66))
    for dx_s in (-1.96, -0.98, 0.0, 0.98, 1.96):
        b_metal.box((dx_s, sy0 + 0.18, 1.46), (0.08, 0.16, 2.80))
    b_metal.box((0.0, sy0 + 0.18, 2.82), (4.00, 0.16, 0.10))
    b_steel.box((0.0, sy0 + 0.10, 1.10), (1.60, 0.04, 0.04))

    # West Wall (X = -14.95, Y = -33.08..-15.67) — 4 crisp 2-story windows
    w_wy = [-30.6, -26.8, -22.2, -18.2]
    b_brick.wall_y_with_openings(sx0, sx0 + 0.42, sy0 + 0.42, sy1 - 0.42, Z_PLINTH, 3.85, [(y, 1.75, 1.15, 2.85) for y in w_wy])
    b_brick.wall_y_with_openings(sx0, sx0 + 0.42, sy0 + 0.42, sy1 - 0.42, 3.85, Z_SWING_PARAPET, [(y, 1.75, 4.75, 6.45) for y in w_wy])
    for y in w_wy:
        frame_rect_win((sx0 + 0.20, y, 2.00), 1.75, 1.70, "X", -1)
        frame_rect_win((sx0 + 0.20, y, 5.60), 1.75, 1.70, "X", -1)

    # East Wall (X = +17.48) + Projecting East Bay (X = 17.48..19.26, Y = -24.30..-17.30, FID 852 exact!)
    e_wy = [-30.6, -26.8, -20.8]
    b_brick.wall_y_with_openings(sx1 - 0.42, sx1, sy0 + 0.42, -24.30, Z_PLINTH, 3.85, [(y, 1.75, 1.15, 2.85) for y in (-30.6, -26.8)])
    b_brick.wall_y_with_openings(sx1 - 0.42, sx1, sy0 + 0.42, -24.30, 3.85, Z_SWING_PARAPET, [(y, 1.75, 4.75, 6.45) for y in (-30.6, -26.8)])
    b_brick.box_bounds(sx1 - 0.42, sx1, -17.30, sy1 - 0.42, Z_PLINTH, Z_SWING_PARAPET)
    # East projecting bay walls
    b_conc.box_bounds(sx1, 19.28, -24.32, -17.28, 0.055, Z_PLINTH)
    b_brick.box_bounds(sx1, 19.26, -24.30, -23.88, Z_PLINTH, Z_SWING_PARAPET)
    b_brick.box_bounds(sx1, 19.26, -17.72, -17.30, Z_PLINTH, Z_SWING_PARAPET)
    b_brick.wall_y_with_openings(18.84, 19.26, -23.88, -17.72, Z_PLINTH, 3.85, [(-20.8, 2.10, 1.15, 2.85)])
    b_brick.wall_y_with_openings(18.84, 19.26, -23.88, -17.72, 3.85, Z_SWING_PARAPET, [(-20.8, 2.10, 4.75, 6.45)])
    for y in (-30.6, -26.8):
        frame_rect_win((sx1 - 0.20, y, 2.00), 1.75, 1.70, "X", 1)
        frame_rect_win((sx1 - 0.20, y, 5.60), 1.75, 1.70, "X", 1)
    frame_rect_win((19.05, -20.8, 2.00), 2.10, 1.70, "X", 1)
    frame_rect_win((19.05, -20.8, 5.60), 2.10, 1.70, "X", 1)

    # North Wall of South Wing (Y = -15.25): Level 1 opens into Connector (X=-12.96..+3.13); Level 2 runs full width w/ 2025 office windows!
    n_l2_x = [-11.5, -7.5, -3.5, 0.5, 5.5, 9.5, 13.8]
    b_brick.box_bounds(sx0, -12.96, sy1 - 0.42, sy1, Z_PLINTH, 3.85)
    b_brick.wall_x_with_openings(3.13, sx1, sy1 - 0.42, sy1, Z_PLINTH, 3.85, [(7.5, 1.75, 1.15, 2.85), (13.2, 1.75, 1.15, 2.85)])
    b_brick.wall_x_with_openings(sx0, sx1, sy1 - 0.42, sy1, 3.85, Z_SWING_PARAPET, [(x, 1.75, 4.75, 6.45) for x in n_l2_x])
    for x in (7.5, 13.2):
        frame_rect_win((x, sy1 - 0.20, 2.00), 1.75, 1.70, "Y", 1)
    for x in n_l2_x:
        frame_rect_win((x, sy1 - 0.20, 5.60), 1.75, 1.70, "Y", 1)

    # South Wing Dark Flat Roof + Butt-Jointed Dark-Bronze Coping + Rooftop Mechanical Units (ST-S4!)
    b_flat.box_bounds(sx0 + 0.40, sx1 - 0.40, sy0 + 0.40, sy1 - 0.40, Z_SWING_ROOF - 0.16, Z_SWING_ROOF)
    b_flat.box_bounds(sx1 - 0.40, 18.88, -23.90, -17.70, Z_SWING_ROOF - 0.16, Z_SWING_ROOF)
    # Strictly butt-jointed dark-bronze copings (ZERO corner black squares!)
    b_metal.box_bounds(sx0 - 0.05, sx1 + 0.05, sy0 - 0.05, sy0 + 0.46, Z_SWING_PARAPET, Z_SWING_COPING)
    b_metal.box_bounds(sx0 - 0.05, sx1 + 0.05, sy1 - 0.46, sy1 + 0.05, Z_SWING_PARAPET, Z_SWING_COPING)
    b_metal.box_bounds(sx0 - 0.05, sx0 + 0.46, sy0 + 0.46, sy1 - 0.46, Z_SWING_PARAPET, Z_SWING_COPING)
    b_metal.box_bounds(sx1 - 0.46, sx1 + 0.05, sy0 + 0.46, -24.30, Z_SWING_PARAPET, Z_SWING_COPING)
    b_metal.box_bounds(sx1 - 0.46, sx1 + 0.05, -17.30, sy1 - 0.46, Z_SWING_PARAPET, Z_SWING_COPING)
    b_metal.box_bounds(sx1 + 0.05, 19.31, -24.35, -23.85, Z_SWING_PARAPET, Z_SWING_COPING)
    b_metal.box_bounds(sx1 + 0.05, 19.31, -17.75, -17.25, Z_SWING_PARAPET, Z_SWING_COPING)
    b_metal.box_bounds(18.80, 19.31, -23.85, -17.75, Z_SWING_PARAPET, Z_SWING_COPING)
    # Rooftop HVAC units & cylindrical vents matching indiana_2023_ortho_st_thomas_overlay.jpg!
    for rx, ry, rw, rd, rh in ((-5.5, -24.5, 2.4, 1.8, 0.95), (2.2, -23.2, 2.6, 1.9, 1.05), (8.8, -26.8, 1.8, 1.6, 0.85)):
        b_steel.box((rx, ry, Z_SWING_ROOF + rh * 0.5), (rw, rd, rh))
        b_metal.box((rx, ry, Z_SWING_ROOF + rh + 0.03), (rw + 0.06, rd + 0.06, 0.06))
    for vx, vy in ((-8.2, -21.0), (-1.5, -27.5), (5.0, -20.5), (11.2, -21.5)):
        b_steel.cyl((vx, vy, Z_SWING_ROOF + 0.25), 0.28, 0.34, 0.50, segs=16)

    for b in (b_brick, b_stone, b_conc, b_metal, b_shingle, b_flat, b_glass,
              b_stained, b_steel, b_marble, b_bell, b_fol, b_led_w, b_win_pl):
        b.finish()


# ---------------------------------------------------------------------------
# 2. WALKABLE INTERIOR: SANCTUARY, FAN-SHAPED MAIN NAVE, 1950 TRUSS NAVE,
#    PIPE ORGAN LOFT, 2026 CONFESSIONALS & RAMP, BAPTISTRY, ADORATION CHAPEL & GATHER SPACE
# ---------------------------------------------------------------------------
def build_church_interior(mats):
    b_terr = MeshBatch("ST_Int_Church_Terrazzo_Floor", mats["terrazzo"])
    b_gran = MeshBatch("ST_Int_Sanctuary_Granite", mats["granite"])
    b_gdark = MeshBatch("ST_Int_Altar_DarkGranite", mats["granite_dark"])
    b_marble = MeshBatch("ST_Int_Altar_Linen_Marble", mats["marble_white"])
    b_oak = MeshBatch("ST_Int_Pews_Organ_Oak", mats["oak"])
    b_timb = MeshBatch("ST_Int_Heavy_Timber_Trusses", mats["timber_dark"])
    b_cedar = MeshBatch("ST_Int_Cedar_Acoustic_Ceiling", mats["cedar_ceil"])
    b_brick = MeshBatch("ST_Int_Sanctuary_BrickWalls", mats["brick"])
    b_plaster = MeshBatch("ST_Int_Church_Plaster", mats["plaster"])
    b_crim = MeshBatch("ST_Int_Kneelers_Cushions", mats["crimson"])
    b_metal = MeshBatch("ST_Int_Chandeliers_Beams", mats["dark_metal"])
    b_gold = MeshBatch("ST_Int_Liturgical_Gold", mats["gold"])
    b_steel = MeshBatch("ST_Int_Organ_Pipes_Steel", mats["stainless"], smooth=True)
    b_bronze = MeshBatch("ST_Int_Crucifix_Bronze", mats["bronze"], smooth=True)
    b_water = MeshBatch("ST_Int_Baptismal_Water", mats["water"])
    b_piano = MeshBatch("ST_Int_Baby_Grand_Piano", mats["piano_black"])
    b_glass = MeshBatch("ST_Int_Church_Interior_Glass", mats["glass_clear"])
    b_led_w = MeshBatch("ST_Int_Sanctuary_Pendant_LEDs", mats["led_warm"])
    b_cand = MeshBatch("ST_Int_Altar_Candle_Flames", mats["candle_glow"])
    b_red = MeshBatch("ST_Int_Sanctuary_Lamp_Red", mats["lamp_red"])
    b_exit = MeshBatch("ST_Int_Church_Exit_Signs", mats["exit_green"])

    # --- A. Continuous Honed Terrazzo Church Floor Slab (1950 Nave + 1964 Addition + East Apse) ---
    b_terr.box_bounds(-19.20, -2.80, -5.45, 29.00, 0.055, Z_L1_FL + 0.04)
    nave_fl = [(-2.80, -5.60), (17.15, -5.60), (18.08, 1.55), (20.92, 10.60), (22.40, 11.35),
               (20.92, 12.10), (18.55, 20.80), (16.45, 20.85), (14.40, 28.78), (-2.80, 28.78)]
    b_terr.poly_extrude(nave_fl, 0.055, Z_L1_FL + 0.04)
    z_fl = Z_L1_FL + 0.04  # 0.10 m

    # --- B. EAST SANCTUARY APSE (1964 Indiana Architect Plan: Raised 3-Step Granite Platform, Monolithic High Altar w/ Relic Sepulchre, Bible-Shrine Ambo, Crucifix, Tabernacle!) ---
    ys = 11.35  # exact East-West liturgical axis
    # Raised 3-step pale honed granite sanctuary platform (X = 12.6..21.8, Y = 4.6..18.1, Z = 0.10 -> 0.58 m!)
    for step_i in range(3):
        dx = step_i * 0.42
        dy = step_i * 0.42
        za = z_fl + step_i * 0.16
        zb = za + 0.16
        pts_s = [(12.60 + dx, 4.60 + dy), (18.40, 3.40 + dy), (21.60 - dx * 0.5, ys), (18.40, 19.30 - dy), (12.60 + dx, 18.10 - dy)]
        b_gran.poly_extrude(pts_s, za, zb)
    z_sanct = z_fl + 0.48  # 0.58 m

    # Monumental Honed Granite High Altar (X = 16.0, Y = 11.35) + Free-Standing Dark-Granite Relic Sepulchre Block Underneath (ST-S5!)
    b_gdark.box((16.00, ys, z_sanct + 0.34), (0.86, 1.95, 0.68))  # dark granite relic burial sepulchre block underneath
    b_gran.box((16.00, ys, z_sanct + 0.96), (1.32, 3.10, 0.18))   # massive overhanging pale granite mensa slab
    for ay in (-1.22, 1.22):
        b_gran.box((16.00, ys + ay, z_sanct + 0.44), (0.98, 0.24, 0.88))  # granite mensa support piers
    # Embroidered White Linen Altar Cloth + 6 Liturgical Brass Candlesticks & Glowing Flames
    b_marble.box((16.00, ys, z_sanct + 1.065), (1.36, 3.14, 0.03))
    b_marble.box((16.00, ys - 1.58, z_sanct + 0.86), (1.28, 0.02, 0.42))
    b_marble.box((16.00, ys + 1.58, z_sanct + 0.86), (1.28, 0.02, 0.42))
    for cy_c in (-1.25, -0.92, -0.58, 0.58, 0.92, 1.25):
        b_gold.cyl((16.42, ys + cy_c, z_sanct + 1.22), 0.06, 0.025, 0.28, segs=12)
        b_marble.cyl((16.42, ys + cy_c, z_sanct + 1.46), 0.022, 0.022, 0.22, segs=10)
        b_cand.sphere((16.42, ys + cy_c, z_sanct + 1.60), 0.026, scale_vec=(0.8, 0.8, 1.7))

    # Flanking Tall Granite Sanctuary Candle Piers (matching 1964 interior photo on indiana_architect_p-13.png!)
    for py_p in (ys - 2.65, ys + 2.65):
        b_gran.box((17.35, py_p, z_sanct + 1.15), (0.48, 0.48, 2.30))
        b_gold.cyl((17.35, py_p, z_sanct + 2.42), 0.14, 0.08, 0.22, segs=16)
        b_marble.cyl((17.35, py_p, z_sanct + 2.75), 0.055, 0.055, 0.46, segs=12)
        b_cand.sphere((17.35, py_p, z_sanct + 3.04), 0.045, scale_vec=(0.8, 0.8, 1.8))

    # Granite Bible-Shrine Ambo / Lectern (North/Left of Sanctuary — ST-S5!) + Wooden Offertory Table in Front!
    b_gran.box((14.65, ys + 3.25, z_sanct + 0.60), (0.72, 0.95, 1.20))
    b_oak.box((14.62, ys + 3.25, z_sanct + 1.24), (0.68, 0.86, 0.06), rot_euler=(0.0, -0.22, 0.0))
    b_gold.box((14.62, ys + 3.25, z_sanct + 1.29), (0.36, 0.50, 0.04), rot_euler=(0.0, -0.22, 0.0))  # gilded Lectionary
    b_oak.box((11.60, ys, z_fl + 0.44), (0.68, 1.25, 0.05))  # simple wooden offertory table (ST-S5!)
    for ox in (-0.26, 0.26):
        for oy in (-0.52, 0.52):
            b_oak.box((11.60 + ox, ys + oy, z_fl + 0.22), (0.05, 0.05, 0.42))

    # Presider's Carved Oak Chair + Concelebrant Chairs & Golden Tabernacle on East Granite Pillar + Glowing Red Sanctuary Lamp!
    b_oak.box((18.10, ys, z_sanct + 0.46), (0.64, 0.72, 0.08))
    b_oak.box((18.38, ys, z_sanct + 0.98), (0.08, 0.70, 1.12))
    b_crim.box((18.08, ys, z_sanct + 0.52), (0.56, 0.62, 0.06))
    for cy_s in (-1.15, 1.15):
        b_oak.box((18.30, ys + cy_s, z_sanct + 0.45), (0.54, 0.54, 0.06))
        b_oak.box((18.54, ys + cy_s, z_sanct + 0.82), (0.06, 0.52, 0.76))
        b_crim.box((18.28, ys + cy_s, z_sanct + 0.50), (0.48, 0.48, 0.05))
    # Golden Tabernacle + Glowing Red Sanctuary Lamp (South-East of Sanctuary)
    b_gran.box((19.50, ys - 2.40, z_sanct + 0.60), (0.62, 0.62, 1.20))
    b_gold.box((19.50, ys - 2.40, z_sanct + 1.50), (0.52, 0.56, 0.58))
    b_gold.box((19.50, ys - 2.40, z_sanct + 1.94), (0.04, 0.04, 0.28))
    b_gold.box((19.50, ys - 2.40, z_sanct + 2.00), (0.04, 0.16, 0.04))
    b_gold.cyl((19.20, ys - 3.35, z_sanct + 1.45), 0.025, 0.025, 2.90, segs=10)
    b_red.cyl((19.20, ys - 3.35, z_sanct + 2.75), 0.10, 0.08, 0.24, segs=16)

    # Monumental Suspended Carved Dark-Timber & Bronze Sanctuary Crucifix above High Altar!
    cx_cr, cz_cr = 19.65, 5.15
    b_timb.box((cx_cr, ys, cz_cr), (0.16, 0.26, 3.60))        # vertical cross beam
    b_timb.box((cx_cr, ys, cz_cr + 0.78), (0.16, 2.35, 0.26)) # horizontal cross arm
    # Sculpted Bronze Corpus mounted cleanly on West-facing side of cross
    b_bronze.cyl((cx_cr - 0.12, ys, cz_cr + 0.32), 0.14, 0.18, 0.88, segs=16)
    b_bronze.sphere((cx_cr - 0.12, ys, cz_cr + 0.92), 0.14, scale_vec=(0.9, 0.9, 1.15))
    b_bronze.rod((cx_cr - 0.12, ys, cz_cr + 0.74), (cx_cr - 0.12, ys - 0.92, cz_cr + 0.80), 0.055, segs=10)
    b_bronze.rod((cx_cr - 0.12, ys, cz_cr + 0.74), (cx_cr - 0.12, ys + 0.92, cz_cr + 0.80), 0.055, segs=10)
    b_bronze.rod((cx_cr - 0.12, ys - 0.07, cz_cr - 0.08), (cx_cr - 0.12, ys - 0.03, cz_cr - 0.92), 0.06, segs=10)
    b_bronze.rod((cx_cr - 0.12, ys + 0.07, cz_cr - 0.08), (cx_cr - 0.12, ys + 0.03, cz_cr - 0.92), 0.06, segs=10)
    # 5 Sleek Architectural Dark-Bronze Sanctuary Ceiling Spotlight Canisters washing High Altar + 2 Apse Accent Spots illuminating the Bronze Crucifix!
    for sy_sp in (ys - 3.6, ys - 1.8, ys, ys + 1.8, ys + 3.6):
        b_metal.cyl((16.80, sy_sp, 9.04), 0.10, 0.10, 0.24, segs=16)
        b_led_w.cyl((16.80, sy_sp, 8.91), 0.085, 0.085, 0.03, segs=16)
    for sy_cr in (ys - 0.85, ys + 0.85):
        b_metal.cyl((18.55, sy_cr, 9.04), 0.11, 0.11, 0.24, segs=16)
        b_led_w.cyl((18.55, sy_cr, 8.91), 0.095, 0.095, 0.03, segs=16)

    # --- C. SEMI-CIRCULAR / FAN-SHAPED MAIN NAVE PEWS (~800 capacity, 3 Strictly Non-Overlapping Banks facing East Altar! ST-S5!) ---
    def add_pew(center_xy, length, rot_z):
        cx, cy = center_xy
        # Sculpted oak seat, angled backrest, end cheek panels & crimson padded kneeler
        b_oak.box((cx, cy, z_fl + 0.46), (0.44, length, 0.045), rot_z=rot_z)
        b_oak.box((cx - 0.20 * math.cos(rot_z), cy - 0.20 * math.sin(rot_z), z_fl + 0.78), (0.045, length, 0.44), rot_z=rot_z)
        b_oak.box((cx - 0.20 * math.cos(rot_z), cy - 0.20 * math.sin(rot_z), z_fl + 0.99), (0.08, length + 0.04, 0.05), rot_z=rot_z)
        du = Vector((-math.sin(rot_z), math.cos(rot_z), 0.0))
        for su in (-length * 0.5, 0.0, length * 0.5):
            pe = Vector((cx, cy, z_fl + 0.46)) + du * su
            b_oak.box(pe, (0.50, 0.065, 0.90), rot_z=rot_z)
        # Crimson kneeler bar
        b_crim.box((cx - 0.34 * math.cos(rot_z), cy - 0.34 * math.sin(rot_z), z_fl + 0.14), (0.14, length - 0.16, 0.06), rot_z=rot_z)

    # 1. Center Pew Bank (2 flanking columns separated by ceremonial center aisle Y = 10.25..12.45, 11 rows each, Y in [5.55..17.15]!)
    for row_i in range(11):
        px = 10.20 - row_i * 1.10
        add_pew((px, ys + 3.40), 3.85, 0.0)
        add_pew((px, ys - 3.40), 3.85, 0.0)
    # 2. North Fan Bank — exact radial polar coordinates around High Altar (16.0, 11.35) along theta = -46 deg (strictly Y > 17.6, ZERO overlap with Center Bank or Gather Space!)
    # Local forward = (cos(rot_z), sin(rot_z)) pointing toward Altar (16.0, 11.35) => rot_z = -46 deg
    rot_n = math.radians(-46.0)
    for row_i in range(6):
        r_dist = 10.40 + row_i * 1.12
        cx = 16.00 - r_dist * math.cos(rot_n)
        cy = ys - r_dist * math.sin(rot_n)
        # Pew length grows smoothly outward like an amphitheater fan, staying clear of Y=23.5 partition and Y=17.4 aisle!
        p_len = 3.20 + row_i * 0.24
        if cy + p_len * 0.36 < 23.20 and cy - p_len * 0.36 > 17.40:
            add_pew((cx, cy), p_len, rot_n)
    # 3. South Fan Bank — exact radial mirror along rot_z = +46 deg (strictly Y < 5.2, ZERO overlap with Center Bank or South Wall!)
    rot_s = math.radians(46.0)
    for row_i in range(6):
        r_dist = 10.40 + row_i * 1.12
        cx = 16.00 - r_dist * math.cos(rot_s)
        cy = ys - r_dist * math.sin(rot_s)
        p_len = 3.20 + row_i * 0.24
        if cy - p_len * 0.36 > -5.10 and cy + p_len * 0.36 < 5.30:
            add_pew((cx, cy), p_len, rot_s)

    # 1964 Main Nave Cedar Acoustic Ceiling Deck + Exposed Dark-Steel Beams + 20 Suspended Warm Liturgical Pendant Chandeliers!
    b_cedar.poly_extrude(nave_roof_poly_inner := [(-2.80, -5.55), (17.10, -5.55), (18.00, 1.60), (20.85, 10.60), (20.85, 12.10), (18.45, 20.75), (16.40, 20.80), (14.35, 28.70), (-2.80, 28.70)], 9.18, 9.34)
    # Exposed Dark-Steel Beams clipped strictly INSIDE the East angled sanctuary polygon (ZERO protruding beams!)
    for bx_tr, y_b0, y_b1 in ((0.5, -5.50, 28.60), (4.5, -5.50, 28.60), (8.5, -5.50, 28.60), (12.5, -5.50, 28.50), (16.0, -5.50, 20.60)):
        b_metal.box((bx_tr, (y_b0 + y_b1) * 0.5, 8.92), (0.28, y_b1 - y_b0, 0.52))
    # Suspended architectural warm cylinder pendant chandeliers across the entire Main Nave & Sanctuary!
    for lx in (-0.8, 3.0, 6.8, 10.6, 14.2):
        for ly in (0.0, 5.6, 11.35, 17.1, 22.5):
            if lx > 13.5 and (ly < 4.0 or ly > 18.5):
                continue
            b_metal.rod((lx, ly, 6.25), (lx, ly, 9.20), 0.016, segs=8)
            b_metal.cyl((lx, ly, 6.05), 0.16, 0.16, 0.46, segs=18)
            b_led_w.cyl((lx, ly, 5.79), 0.145, 0.145, 0.06, segs=18)
            b_led_w.cyl((lx, ly, 6.30), 0.13, 0.13, 0.04, segs=18)

    # --- D. 1950 WEST NAVE: EXPOSED HEAVY TIMBER A-FRAME TRUSSES, GRAND PIPE ORGAN & CHOIR LOFT, 2026 CONFESSIONALS & RAMP, BAPTISTRY & ADORATION CHAPEL! ---
    # 1. Warm Cedar Pitched Ceiling Lining + West Side Aisle Arcade Piers & Ceiling + 7 Exposed Heavy Dark-Timber A-Frame Trusses!
    x_ridge = -9.90
    b_cedar.sloped_slab(-16.85, -5.45, 8.85,  x_ridge, -5.45, 13.20,  x_ridge, 28.95, 13.20,  -16.85, 28.95, 8.85, 0.12)
    b_cedar.sloped_slab(x_ridge, -5.45, 13.20,  -2.80, -5.45, 8.85,  -2.80, 28.95, 8.85,  x_ridge, 28.95, 13.20, 0.12)
    # West Lower Side Aisle ceiling & structural brick arcade piers supporting upper West Nave wall
    b_cedar.box_bounds(-19.22, -16.88, -5.45, 24.08, Z_AISLE_EAVE - 0.30, Z_AISLE_EAVE - 0.18)
    for py_arc in (-4.8, 0.2, 5.8, 11.4, 17.0, 22.8):
        b_brick.box((-17.09, py_arc, (z_fl + Z_AISLE_EAVE) * 0.5), (0.44, 0.52, Z_AISLE_EAVE - z_fl))
    # Framed interior portal connecting South Church Nave into 1-story Connector Breezeway (Y = -5.75)!
    b_plaster.wall_x_with_openings(-12.96, 3.13, -5.85, -5.65, z_fl, Z_CONN_ROOF - 0.10, [(-4.90, 2.80, z_fl, 2.65)])
    b_oak.box((-4.90, -5.75, 2.61), (2.92, 0.26, 0.08))
    b_oak.box((-6.30, -5.75, 1.38), (0.08, 0.26, 2.55))
    b_oak.box((-3.50, -5.75, 1.38), (0.08, 0.26, 2.55))
    b_exit.box((-4.90, -5.58, 2.84), (0.44, 0.06, 0.18))
    for ty in (-3.2, 1.4, 6.0, 10.6, 15.2, 19.8, 24.4):
        b_timb.rod((-16.80, ty, 8.65), (x_ridge, ty, 13.00), 0.18, segs=8)
        b_timb.rod((x_ridge, ty, 13.00), (-2.85, ty, 8.65), 0.18, segs=8)
        b_timb.box((x_ridge, ty, 9.65), (11.2, 0.24, 0.30))  # horizontal tie collar beam
        b_timb.box((x_ridge, ty, 11.30), (0.24, 0.24, 3.20)) # king post
        # Hanging wrought-bronze ring chandelier under each truss
        b_metal.rod((x_ridge, ty, 6.40), (x_ridge, ty, 9.65), 0.018, segs=8)
        for ka in range(6):
            a_c = ka * math.pi / 3.0
            px_l = x_ridge + 0.72 * math.cos(a_c)
            py_l = ty + 0.72 * math.sin(a_c)
            b_metal.rod((x_ridge, ty, 6.45), (px_l, py_l, 6.25), 0.014, segs=6)
            b_led_w.cyl((px_l, py_l, 6.22), 0.075, 0.075, 0.22, segs=12)

    # 2. Grand Choir & Pipe Organ Music Area (West-North quadrant of 1950 Nave: X=-16.4..-10.5, Y=13.5..22.5!)
    b_oak.box_bounds(-16.50, -11.40, 14.00, 22.20, z_fl, z_fl + 0.24)  # raised hardwood choir riser platform
    # Towering 3-Case Carved Oak Pipe Organ Facade + 36 Gleaming Brushed-Tin & Gold-Brass Organ Pipes!
    b_oak.box((-15.85, 18.10, z_fl + 1.40), (1.10, 5.40, 2.50))  # lower windchest case
    for oy_c, ow_c, oh_c in ((16.10, 1.35, 3.60), (18.10, 1.85, 4.60), (20.10, 1.35, 3.60)):
        b_oak.box((-15.95, oy_c, z_fl + 2.65 + oh_c * 0.5), (0.85, ow_c, oh_c))
        b_gold.box((-15.48, oy_c, z_fl + 2.68 + oh_c), (0.10, ow_c + 0.08, 0.14))  # crown cornice
        n_p = 10 if ow_c < 1.5 else 14
        for pi in range(n_p):
            py_p = oy_c - (ow_c * 0.42) + (ow_c * 0.84) * pi / (n_p - 1)
            ph_p = oh_c * (0.92 - 0.28 * abs(2.0 * pi / (n_p - 1) - 1.0))
            b_steel.cyl((-15.46, py_p, z_fl + 2.68 + ph_p * 0.5), 0.042, 0.042, ph_p, segs=10)
    # 3-Manual Oak Organ Console & Bench
    b_oak.box((-13.90, 18.10, z_fl + 0.82), (0.95, 1.55, 1.18))
    b_marble.box((-13.42, 18.10, z_fl + 0.96), (0.28, 1.25, 0.04))
    b_oak.box((-13.00, 18.10, z_fl + 0.56), (0.38, 1.35, 0.06))
    # Glossy Black Baby Grand Piano (for liturgical music ministry!)
    b_piano.box((-13.20, 15.20, z_fl + 0.96), (1.55, 1.45, 0.24))
    b_marble.box((-12.48, 15.20, z_fl + 0.86), (0.24, 1.25, 0.04))
    for plx, ply in ((-13.80, 14.65), (-13.80, 15.75), (-12.55, 15.20)):
        b_piano.cyl((plx, ply, z_fl + 0.56), 0.04, 0.03, 0.68, segs=10)
    # Additional West Nave Overflow Pews (X=-10.2..-4.2, Y=6.0..18.5)
    for row_w in range(5):
        add_pew((-4.50 - row_w * 1.12, 14.60), 4.20, 0.0)
        add_pew((-4.50 - row_w * 1.12, 8.10), 4.20, 0.0)

    # 3. Two New Spring-2026 Bespoke Oak Confessionals (molded frames, recessed panel doors, brass handles & plaques! ST-S6!) & 2026 ADA Ramp!
    for cy_cf in (7.40, 10.00):
        b_oak.box_bounds(-16.80, -14.70, cy_cf - 1.15, cy_cf - 1.05, z_fl, z_fl + 2.58)
        b_oak.box_bounds(-16.80, -14.70, cy_cf + 1.05, cy_cf + 1.15, z_fl, z_fl + 2.58)
        b_oak.box_bounds(-14.78, -14.68, cy_cf - 1.15, cy_cf + 1.15, z_fl, z_fl + 2.58)
        b_oak.box_bounds(-16.80, -14.64, cy_cf - 1.18, cy_cf + 1.18, z_fl + 2.52, z_fl + 2.64)  # molded oak cornice cap
        # Molded walnut door casing + recessed panel door + brass lever handle + occupancy indicator + brass plaque!
        b_timb.box((-14.67, cy_cf, z_fl + 2.18), (0.04, 1.02, 0.08))
        b_timb.box((-14.67, cy_cf - 0.48, z_fl + 1.08), (0.04, 0.08, 2.16))
        b_timb.box((-14.67, cy_cf + 0.48, z_fl + 1.08), (0.04, 0.08, 2.16))
        b_glass.box((-14.66, cy_cf, z_fl + 1.50), (0.03, 0.48, 0.96))  # frosted door vision lite
        b_gold.box((-14.64, cy_cf - 0.34, z_fl + 1.02), (0.05, 0.14, 0.035))  # brass lever handle
        b_gold.box((-14.65, cy_cf + 0.72, z_fl + 1.58), (0.02, 0.32, 0.14))   # brass reconciliation plaque
        b_red.cyl((-14.64, cy_cf, z_fl + 2.36), 0.055, 0.055, 0.06, segs=12, rot_euler=(0.0, math.pi * 0.5, 0.0))  # occupancy light
    # 2026 Wheelchair Accessibility Ramp along back of nave (X=-3.4..-2.1, Y=18.2..23.2 — cleanly clear of Gather Space wall!)
    b_gran.sloped_slab(-3.40, 18.20, z_fl, -2.10, 18.20, z_fl, -2.10, 23.20, z_fl + 0.38, -3.40, 23.20, z_fl + 0.38, 0.16)
    b_bronze.rod((-3.34, 18.20, z_fl + 0.92), (-3.34, 23.20, z_fl + 1.30), 0.022)
    b_bronze.rod((-2.16, 18.20, z_fl + 0.92), (-2.16, 23.20, z_fl + 1.30), 0.022)
    for ry_p, rz_p in ((18.20, 0.0), (20.70, 0.19), (23.20, 0.38)):
        b_bronze.rod((-3.34, ry_p, z_fl + rz_p), (-3.34, ry_p, z_fl + rz_p + 0.92), 0.018)
        b_bronze.rod((-2.16, ry_p, z_fl + rz_p), (-2.16, ry_p, z_fl + rz_p + 0.92), 0.018)

    # 4. Sunken Granite Baptistry & Blessed Sacrament Adoration Chapel (South end of 1950 Nave, X=-16.5..-4.5, Y=-5.2..+3.8! ST-S5!)
    # Sculpted Octagonal Granite Baptismal Font with recessed basin rim & luminous aqua-blue water (ZERO coplanar z-fighting!)
    bx_f, by_f = -7.80, 0.80
    b_gran.cyl((bx_f, by_f, z_fl + 0.12), 1.95, 1.85, 0.24, segs=8)   # octagonal granite curb
    b_gran.cyl((bx_f, by_f, z_fl + 0.52), 0.82, 0.96, 0.82, segs=8)   # sculpted granite baptismal pedestal (top at z_fl + 0.93)
    # 8-segment raised granite basin coping rim around luminous aqua water (z_fl + 0.93..1.04)
    for ki_r in range(8):
        a0 = (ki_r + 0.5) * math.pi / 4.0
        b_gran.box((bx_f + 0.85 * math.cos(a0), by_f + 0.85 * math.sin(a0), z_fl + 0.985), (0.16, 0.72, 0.11), rot_z=a0)
    b_water.cyl((bx_f, by_f, z_fl + 0.965), 0.78, 0.78, 0.04, segs=24)  # luminous shimmering aqua water cleanly ABOVE pedestal!
    # Tall Brass Paschal Candle Stand beside Baptismal Font
    b_gold.cyl((bx_f - 1.35, by_f + 1.15, z_fl + 0.05), 0.24, 0.18, 0.10, segs=16)
    b_gold.cyl((bx_f - 1.35, by_f + 1.15, z_fl + 0.72), 0.04, 0.03, 1.28, segs=12)
    b_marble.cyl((bx_f - 1.35, by_f + 1.15, z_fl + 1.68), 0.055, 0.055, 0.68, segs=14)
    b_cand.sphere((bx_f - 1.35, by_f + 1.15, z_fl + 2.08), 0.042, scale_vec=(0.8, 0.8, 1.8))
    # Intimate Timber-Screened Blessed Sacrament Adoration Chapel (X=-16.4..-10.6, Y=-5.0..+2.8!)
    for sy_sc in (-4.4, -3.2, -2.0, -0.8, 0.4, 1.6):
        b_oak.box((-10.60, sy_sc, z_fl + 1.50), (0.08, 0.14, 3.00))  # vertical oak chapel screen slats
    b_oak.box((-10.60, -1.40, z_fl + 2.98), (0.14, 6.40, 0.12))
    # Adoration Chapel Marble Altar dressed w/ Overhanging White Cloth, Liturgical Crimson-Gold Frontal, Twin Candlesticks, Wall Tabernacle & Monstrance!
    b_marble.box((-15.40, -1.40, z_fl + 0.50), (0.82, 1.82, 0.96))
    b_marble.box((-15.40, -1.40, z_fl + 1.01), (0.90, 1.92, 0.06))  # overhanging linen mensa cloth
    b_crim.box((-14.98, -1.40, z_fl + 0.56), (0.03, 1.48, 0.72))    # embroidered crimson liturgical frontal
    b_gold.box((-14.96, -1.40, z_fl + 0.56), (0.02, 0.06, 0.42))    # gold frontal cross vertical
    b_gold.box((-14.96, -1.40, z_fl + 0.64), (0.02, 0.28, 0.06))    # gold frontal cross arm
    for cy_ac in (-2.05, -0.75):
        b_gold.cyl((-15.32, cy_ac, z_fl + 1.16), 0.055, 0.025, 0.24, segs=12)
        b_marble.cyl((-15.32, cy_ac, z_fl + 1.38), 0.020, 0.020, 0.22, segs=10)
        b_cand.sphere((-15.32, cy_ac, z_fl + 1.52), 0.024, scale_vec=(0.8, 0.8, 1.7))
    b_gold.cyl((-15.40, -1.40, z_fl + 1.22), 0.08, 0.04, 0.34, segs=14)
    b_gold.cyl((-15.40, -1.40, z_fl + 1.54), 0.22, 0.22, 0.05, segs=20, rot_euler=(0.0, math.pi * 0.5, 0.0))  # sunburst monstrance
    b_marble.cyl((-15.40, -1.40, z_fl + 1.54), 0.08, 0.08, 0.06, segs=18, rot_euler=(0.0, math.pi * 0.5, 0.0))
    # Adoration Chapel Wall-Mounted Gilded Tabernacle & Red Sanctuary Lamp (on South wall at Y=-4.85)
    b_oak.box((-15.40, -4.75, z_fl + 1.15), (0.58, 0.42, 0.10))
    b_gold.box((-15.40, -4.75, z_fl + 1.44), (0.44, 0.36, 0.48))
    b_red.cyl((-14.80, -4.60, z_fl + 1.95), 0.08, 0.06, 0.20, segs=14)
    b_gold.rod((-14.80, -4.60, z_fl + 2.05), (-14.80, -4.60, z_fl + 3.60), 0.014, segs=8)
    # Framed Oak & Bronze Stations of the Cross Art Panels along South Nave & Adoration Walls (INT-4!)
    for sx_st in (-11.8, -9.2, -6.6, -2.0, 1.2, 5.2, 9.2, 13.2):
        b_oak.box((sx_st, -5.58, z_fl + 2.05), (0.62, 0.06, 0.78))
        b_gran.box((sx_st, -5.55, z_fl + 2.05), (0.50, 0.03, 0.66))
        b_bronze.box((sx_st, -5.53, z_fl + 2.08), (0.28, 0.03, 0.36))
        b_gold.box((sx_st, -5.53, z_fl + 2.48), (0.04, 0.03, 0.14))
        b_gold.box((sx_st, -5.53, z_fl + 2.51), (0.10, 0.03, 0.035))
    # Votive candle rack in Adoration Chapel
    b_metal.box((-15.20, 1.20, z_fl + 0.55), (0.45, 1.10, 0.92))
    for vy_c in (0.85, 1.02, 1.20, 1.38, 1.55):
        b_cand.cyl((-15.16, vy_c, z_fl + 1.06), 0.032, 0.032, 0.09, segs=10)
    for ky_a in (-2.4, -0.4):
        b_oak.box((-12.60, ky_a, z_fl + 0.45), (0.40, 1.65, 0.05))
        b_oak.box((-12.60, ky_a - 0.78, z_fl + 0.22), (0.38, 0.05, 0.44))
        b_oak.box((-12.60, ky_a + 0.78, z_fl + 0.22), (0.38, 0.05, 0.44))
        b_crim.box((-13.05, ky_a, z_fl + 0.14), (0.18, 1.55, 0.06))

    # --- E. NORTH GATHER SPACE / NARTHEX (X=-16.88..+15.60, Y=23.6..28.8) & WALKABLE NORTH COAT VESTIBULE! ---
    # Partition wall separating North Gather Space from Main Nave (Y=23.60) extending wall-to-wall w/ oak cap rail, dark baseboard & wide oak portals!
    gath_ops = [(-7.5, 2.40, z_fl, 2.65), (-0.70, 3.20, z_fl, 2.65), (7.5, 2.40, z_fl, 2.65)]
    b_plaster.wall_x_with_openings(-16.88, 15.80, 23.50, 23.72, z_fl, 3.85, gath_ops)
    b_oak.box((-0.54, 23.61, 3.89), (32.68, 0.28, 0.08))  # continuous oak cap rail along partition top
    # Crisp dark-walnut cove baseboard along Gather Space partition segments
    for bx0, bx1 in ((-16.88, -8.70), (-6.30, -2.30), (0.90, 6.30), (8.70, 15.80)):
        b_timb.box_bounds(bx0, bx1, 23.72, 23.75, z_fl, z_fl + 0.12)
        b_timb.box_bounds(bx0, bx1, 23.47, 23.50, z_fl, z_fl + 0.12)
    for gx, gw, gz0, gz1 in gath_ops:
        b_oak.box((gx, 23.61, gz1 - 0.04), (gw + 0.12, 0.26, 0.08))
        b_oak.box((gx - gw * 0.5, 23.61, (gz0 + gz1) * 0.5), (0.08, 0.26, gz1 - gz0))
        b_oak.box((gx + gw * 0.5, 23.61, (gz0 + gz1) * 0.5), (0.08, 0.26, gz1 - gz0))
        b_exit.box((gx, 23.46, gz1 + 0.20), (0.44, 0.06, 0.18))
    # Walkable North-West Coat Room / Cry Vestibule (X=-14.01..-3.22, Y=29.42..31.06) accessed via framed doorway at X=-8.60!
    b_terr.box_bounds(-14.01, -3.22, 29.42, 31.06, 0.055, z_fl)
    b_plaster.box_bounds(-14.01, -3.22, 30.98, 31.06, z_fl, 3.72)
    b_oak.box((-8.60, 29.21, 2.51), (1.92, 0.46, 0.08))
    b_oak.box((-9.50, 29.21, 1.32), (0.08, 0.46, 2.45))
    b_oak.box((-7.70, 29.21, 1.32), (0.08, 0.46, 2.45))
    b_oak.box((-11.60, 30.65, z_fl + 0.45), (2.40, 0.45, 0.06))  # coat bench
    b_oak.box((-12.70, 30.65, z_fl + 0.22), (0.08, 0.42, 0.44))
    b_oak.box((-10.50, 30.65, z_fl + 0.22), (0.08, 0.42, 0.44))
    b_metal.rod((-13.4, 30.72, z_fl + 1.65), (-4.0, 30.72, z_fl + 1.65), 0.018)  # coat rail
    b_led_w.box((-8.60, 30.25, 3.64), (1.40, 0.45, 0.04))
    # Enriched Hospitality Welcome Desk (with brochure stands & parish plaque), Carved Recessed-Bowl Granite Holy Water Fonts, Parish Bulletin Board & Waiting Bench!
    b_oak.box((5.40, 27.00, z_fl + 0.52), (2.90, 0.76, 1.00))
    b_timb.box((5.40, 26.61, z_fl + 0.52), (2.68, 0.03, 0.76))  # recessed front panel reveal
    b_gran.box((5.40, 27.00, z_fl + 1.05), (3.00, 0.84, 0.055))
    b_gold.box((5.40, 26.59, z_fl + 0.68), (1.10, 0.02, 0.16))  # brass welcome plaque
    for bx_br in (4.35, 4.75, 6.20):
        b_marble.box((bx_br, 27.05, z_fl + 1.18), (0.22, 0.14, 0.22), rot_euler=(0.25, 0.0, 0.0))  # parish brochures!
    # Parish Ministry Bulletin & Photo Display Board on Gather Space partition wall (X=3.6, Y=23.76) + Oak Waiting Bench (X=11.0, Y=27.8)
    b_oak.box((3.60, 23.76, z_fl + 1.68), (2.80, 0.08, 1.30))
    b_crim.box((3.60, 23.79, z_fl + 1.68), (2.62, 0.04, 1.12))  # tackboard backing
    for px_f in (2.65, 3.30, 3.95, 4.55):
        b_marble.box((px_f, 23.81, z_fl + 1.72 + 0.12 * math.sin(px_f * 2.0)), (0.36, 0.015, 0.46))  # pinned parish flyers
    b_oak.box((10.80, 27.80, z_fl + 0.46), (2.30, 0.56, 0.06))   # Gather Space oak bench
    b_crim.box((10.80, 27.80, z_fl + 0.51), (2.22, 0.48, 0.05))  # cushioned pad
    for bx_l in (9.85, 11.75):
        b_oak.box((bx_l, 27.80, z_fl + 0.23), (0.10, 0.48, 0.44))
    # Two Granite Holy Water Fonts with Carved Raised Stone Rim Bowls (water cleanly RECESSED inside the stone rim! INT-4!)
    for hx_f in (-2.2, 0.8):
        b_gran.cyl((hx_f, 25.00, z_fl + 0.47), 0.17, 0.27, 0.90, segs=18)  # stone pedestal (top at z_fl + 0.92)
        for ki_h in range(12):
            ah = ki_h * (2.0 * math.pi / 12.0)
            b_gran.box((hx_f + 0.245 * math.cos(ah), 25.00 + 0.245 * math.sin(ah), z_fl + 0.96), (0.065, 0.145, 0.09), rot_z=ah)
        b_water.cyl((hx_f, 25.00, z_fl + 0.94), 0.215, 0.215, 0.02, segs=18)  # recessed inside carved stone bowl!
    # 5 Rod-Suspended Architectural Gather Space Pendant Chandeliers anchored CLEANLY into the exact roof deck above each X (ZERO floating fixtures! INT-1!)
    for lx_g in (-10.0, -5.0, -0.7, 4.5, 9.8):
        z_ceil_g = (13.18 - abs(lx_g - (-9.90)) * 0.61) if lx_g < -2.80 else 9.20
        b_metal.rod((lx_g, 26.30, 5.75), (lx_g, 26.30, z_ceil_g), 0.018, segs=8)
        b_metal.cyl((lx_g, 26.30, z_ceil_g - 0.04), 0.09, 0.09, 0.08, segs=14)  # ceiling anchor canopy!
        b_metal.cyl((lx_g, 26.30, 5.55), 0.17, 0.17, 0.48, segs=18)
        b_led_w.cyl((lx_g, 26.30, 5.29), 0.15, 0.15, 0.06, segs=18)
        b_led_w.cyl((lx_g, 26.30, 5.81), 0.135, 0.135, 0.04, segs=18)

    for b in (b_terr, b_gran, b_gdark, b_marble, b_oak, b_timb, b_cedar, b_brick, b_plaster,
              b_crim, b_metal, b_gold, b_steel, b_bronze, b_water, b_piano, b_glass,
              b_led_w, b_cand, b_red, b_exit):
        b.finish()


# ---------------------------------------------------------------------------
# 3. WALKABLE INTERIOR: CONNECTOR LINK + SOUTH 2-STORY OFFICE, CLASSROOM & NEWMAN HALL WING
#    (100% Finished Drywall Linings, Zero Raw Brick Indoors, Smooth Plaster Stair Soffit!)
# ---------------------------------------------------------------------------
def build_south_wing_interior(mats):
    b_wood = MeshBatch("ST_SW_Wood_Plank_Floors", mats["wood_floor"])
    b_carp = MeshBatch("ST_SW_Office_Carpet", mats["carpet_office"])
    b_rtile = MeshBatch("ST_SW_Restroom_FloorTile", mats["restroom_tile"])
    b_plaster = MeshBatch("ST_SW_Walls_Plaster", mats["plaster"])
    b_ceil = MeshBatch("ST_SW_Ceiling_Grid", mats["ceil_grid"])
    b_oak = MeshBatch("ST_SW_Doors_Tables_Shelves_Oak", mats["oak"])
    b_timb = MeshBatch("ST_SW_Frames_Stalls_Walnut", mats["timber_dark"])
    b_crim = MeshBatch("ST_SW_Chairs_Sofas_Crimson", mats["crimson"])
    b_slate = MeshBatch("ST_SW_Chairs_Exec_Slate", mats["fabric_slate"])
    b_steel = MeshBatch("ST_SW_Legs_Rails_Faucets", mats["stainless"])
    b_gran = MeshBatch("ST_SW_Counters_Vanities", mats["granite"])
    b_porc = MeshBatch("ST_SW_Restroom_Porcelain", mats["porcelain"])
    b_mir = MeshBatch("ST_SW_Restroom_Mirrors", mats["mirror"])
    b_chalk = MeshBatch("ST_SW_Classroom_Chalkboards", mats["chalkboard"])
    b_metal = MeshBatch("ST_SW_Dark_Trim", mats["dark_metal"])
    b_gold = MeshBatch("ST_SW_Book_Gold_Plaques", mats["gold"])
    b_navy = MeshBatch("ST_SW_Books_Navy", mats["book_navy"])
    b_forest = MeshBatch("ST_SW_Books_Forest", mats["book_forest"])
    b_tan = MeshBatch("ST_SW_Books_Tan", mats["book_tan"])
    b_parch = MeshBatch("ST_SW_Books_Parchment", mats["book_parch"])
    b_scr = MeshBatch("ST_SW_Monitors_Screens", mats["screen_dark"])
    b_fol_in = MeshBatch("ST_SW_Indoor_Plants", mats["foliage"], smooth=True)
    b_led_tr = MeshBatch("ST_SW_LED_Troffers", mats["led_troffer"])
    b_led_w = MeshBatch("ST_SW_Newman_Pendants", mats["led_warm"])
    b_exit = MeshBatch("ST_SW_Exit_Signs", mats["exit_green"])

    def add_chair(cx, cy, z_base, rot_z=0.0, fabric_batch=None):
        """Contoured, beveled ergonomic institutional chair (curved waterfall seat, 12-deg reclined contoured backrest, 4 splayed chrome legs + stretchers! INT-3!)."""
        fb = fabric_batch if fabric_batch is not None else b_crim
        ca, sa = math.cos(rot_z), math.sin(rot_z)

        def to_w(lx, ly, lz):
            return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z_base + lz)

        # Cushioned contoured seat pan + rounded front waterfall roll + dark under-seat shell
        fb.box(to_w(-0.01, 0.0, 0.455), (0.42, 0.43, 0.048), rot_z=rot_z)
        fb.cyl(to_w(-0.215, 0.0, 0.452), 0.025, 0.025, 0.425, segs=12, rot_euler=(math.pi * 0.5, 0.0, rot_z))
        b_metal.box(to_w(0.0, 0.0, 0.425), (0.38, 0.39, 0.018), rot_z=rot_z)
        # Smoothly reclined 12-degree contoured ergonomic backrest (upper & lower curved lumbar panels — ZERO awkward gap!)
        tilt = math.radians(12.0)
        fb.box(to_w(0.20, 0.0, 0.65), (0.042, 0.41, 0.24), rot_euler=(0.0, tilt, rot_z))
        fb.box(to_w(0.23, 0.0, 0.79), (0.040, 0.42, 0.16), rot_euler=(0.0, tilt * 0.8, rot_z))
        fb.cyl(to_w(0.245, 0.0, 0.87), 0.020, 0.020, 0.415, segs=10, rot_euler=(math.pi * 0.5, 0.0, rot_z))
        # Curved tubular chrome lumbar uprights connecting seat frame seamlessly into backrest
        for ly_u in (-0.14, 0.14):
            b_steel.rod(to_w(0.14, ly_u, 0.425), to_w(0.21, ly_u, 0.76), 0.013, segs=8)
        # 4 gently splayed tubular chrome legs + horizontal H-stretchers + black floor glides
        fl = to_w(-0.18, -0.18, 0.425); fl_g = to_w(-0.205, -0.195, 0.0)
        fr = to_w(-0.18,  0.18, 0.425); fr_g = to_w(-0.205,  0.195, 0.0)
        bl = to_w( 0.16, -0.18, 0.425); bl_g = to_w( 0.205, -0.195, 0.0)
        br = to_w( 0.16,  0.18, 0.425); br_g = to_w( 0.205,  0.195, 0.0)
        for p_top, p_bot in ((fl, fl_g), (fr, fr_g), (bl, bl_g), (br, br_g)):
            b_steel.rod(p_top, p_bot, 0.013, segs=8)
            b_metal.cyl((p_bot[0], p_bot[1], z_base + 0.01), 0.017, 0.017, 0.02, segs=8)
        # Side & cross structural stretchers
        b_steel.rod(to_w(-0.195, -0.19, 0.16), to_w(0.185, -0.19, 0.16), 0.010, segs=6)
        b_steel.rod(to_w(-0.195,  0.19, 0.16), to_w(0.185,  0.19, 0.16), 0.010, segs=6)
        b_steel.rod(to_w( 0.00,  -0.19, 0.16), to_w(0.00,   0.19, 0.16), 0.010, segs=6)

    def add_swivel_chair(cx, cy, z_base, rot_z=0.0):
        """High-back 5-star caster executive swivel chair w/ curved armrests (for L2 Pastoral Offices & Parish Conference Room!)."""
        ca, sa = math.cos(rot_z), math.sin(rot_z)

        def to_w(lx, ly, lz):
            return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z_base + lz)

        # 5-star brushed steel caster base + pneumatic center cylinder
        b_steel.cyl(to_w(0.0, 0.0, 0.25), 0.028, 0.028, 0.36, segs=12)
        for k5 in range(5):
            a5 = rot_z + k5 * (2.0 * math.pi / 5.0)
            px5 = cx + 0.27 * math.cos(a5)
            py5 = cy + 0.27 * math.sin(a5)
            b_steel.rod((cx, cy, z_base + 0.09), (px5, py5, z_base + 0.055), 0.015, segs=8)
            b_metal.cyl((px5, py5, z_base + 0.025), 0.024, 0.024, 0.045, segs=10)
        # Plush cushioned seat + waterfall front + high reclined contoured backrest + curved loop armrests
        b_slate.box(to_w(-0.01, 0.0, 0.47), (0.46, 0.48, 0.065), rot_z=rot_z)
        b_slate.cyl(to_w(-0.23, 0.0, 0.468), 0.032, 0.032, 0.47, segs=12, rot_euler=(math.pi * 0.5, 0.0, rot_z))
        tilt = math.radians(11.0)
        b_slate.box(to_w(0.22, 0.0, 0.74), (0.055, 0.46, 0.52), rot_euler=(0.0, tilt, rot_z))
        b_slate.cyl(to_w(0.265, 0.0, 0.99), 0.028, 0.028, 0.45, segs=12, rot_euler=(math.pi * 0.5, 0.0, rot_z))
        for ly_a in (-0.25, 0.25):
            b_metal.rod(to_w(-0.14, ly_a, 0.46), to_w(-0.14, ly_a, 0.65), 0.014, segs=8)
            b_metal.rod(to_w(-0.14, ly_a, 0.65), to_w(0.18, ly_a, 0.65), 0.016, segs=8)
            b_metal.rod(to_w(0.18, ly_a, 0.65), to_w(0.18, ly_a, 0.46), 0.014, segs=8)

    def add_troffer(cx, cy, z_ceil, w=1.22, d=0.61):
        """Framed architectural 2x4 recessed LED troffer."""
        b_metal.box((cx, cy, z_ceil - 0.055), (w + 0.05, d + 0.05, 0.022))
        b_led_tr.box((cx, cy, z_ceil - 0.068), (w - 0.04, d - 0.04, 0.016))

    def add_diffuser(cx, cy, z_ceil):
        """Brushed-aluminum concentric 4-way HVAC ceiling diffuser."""
        b_steel.box((cx, cy, z_ceil - 0.058), (0.58, 0.58, 0.018))
        b_metal.box((cx, cy, z_ceil - 0.068), (0.44, 0.44, 0.012))
        b_steel.box((cx, cy, z_ceil - 0.074), (0.28, 0.28, 0.012))

    def add_realistic_bookcase(cx, cy, z_base, rot_z=0.0, width=2.40, seed=0):
        """Open oak bookcase populated with realistic slim varied-height/varied-thickness muted archival volumes, natural gaps & leaning books (INT-3!)."""
        ca, sa = math.cos(rot_z), math.sin(rot_z)

        def to_w(lx, ly, lz):
            return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z_base + lz)

        b_oak.box(to_w(0.0, 0.14, 1.12), (width, 0.06, 2.24), rot_z=rot_z)
        b_oak.box(to_w(-width * 0.5 + 0.03, 0.0, 1.12), (0.06, 0.36, 2.24), rot_z=rot_z)
        b_oak.box(to_w( width * 0.5 - 0.03, 0.0, 1.12), (0.06, 0.36, 2.24), rot_z=rot_z)
        for sz_b in (0.08, 0.58, 1.08, 1.58, 2.20):
            b_oak.box(to_w(0.0, 0.0, sz_b), (width - 0.04, 0.36, 0.04), rot_z=rot_z)
        palettes = (b_navy, b_forest, b_tan, b_parch, b_crim, b_timb, b_slate)
        for shelf_i, sz_b in enumerate((0.10, 0.60, 1.10, 1.60)):
            x_cur = -width * 0.5 + 0.10
            x_lim = width * 0.5 - 0.12
            idx_b = 0
            while x_cur < x_lim - 0.06:
                h_hash = (idx_b * 17 + shelf_i * 31 + seed * 13) % 100
                # Occasional natural shelf break / empty space
                if h_hash in (11, 47, 83):
                    x_cur += 0.14
                    idx_b += 1
                    continue
                # Occasional horizontal stack of 2 reference books
                if h_hash in (23, 69) and x_cur < x_lim - 0.28:
                    palettes[(idx_b + shelf_i) % len(palettes)].box(to_w(x_cur + 0.11, -0.02, sz_b + 0.025), (0.20, 0.24, 0.038), rot_z=rot_z)
                    palettes[(idx_b + shelf_i + 2) % len(palettes)].box(to_w(x_cur + 0.11, -0.02, sz_b + 0.062), (0.18, 0.22, 0.032), rot_z=rot_z)
                    x_cur += 0.25
                    idx_b += 1
                    continue
                bk_w = 0.026 + 0.008 * (h_hash % 5)   # realistic slim 2.6..5.8 cm spine thickness!
                bk_h = 0.20 + 0.022 * ((h_hash // 5) % 7)  # varied 20..33 cm book heights!
                bk_d = 0.20 + 0.012 * (h_hash % 4)
                lean = 0.16 if (h_hash % 29 == 0 and x_cur < x_lim - 0.12) else 0.0
                target_b = palettes[(h_hash // 3 + shelf_i) % len(palettes)]
                target_b.box(to_w(x_cur + bk_w * 0.5 + lean * 0.12, -0.02, sz_b + bk_h * 0.5), (bk_w, bk_d, bk_h), rot_euler=(0.0, lean, rot_z))
                x_cur += bk_w + (0.045 if lean > 0 else 0.004)
                idx_b += 1

    sx0, sx1, sy0, sy1 = -14.52, 17.05, -33.07, -15.68

    # --- A. Level 1 Floor Slabs (100% FLUSH Connector + Newman Hall + Library + Restrooms — ZERO concrete ledge!) ---
    b_wood.box_bounds(-12.95, 3.12, -15.68, -5.90, 0.055, Z_L1_FL + 0.03)  # Connector breezeway
    b_wood.box_bounds(sx0, sx1, sy0, sy1, 0.055, Z_L1_FL + 0.03)
    b_wood.box_bounds(sx1, 18.83, -23.87, -17.73, 0.055, Z_L1_FL + 0.03)
    z1 = Z_L1_FL + 0.03  # 0.09 m

    # Level 1 & Level 2 Perimeter Painted Plaster Interior Linings (CUT CLEANLY around ALL 2025 exterior windows -> ZERO raw brick indoors!)
    s_l1_x = [-12.2, -8.8, -5.4, 5.4, 8.8, 12.2, 15.0]
    s_l2_x = [-12.2, -8.8, -5.4, -1.6, 1.6, 5.4, 8.8, 12.2, 15.0]
    w_wy = [-30.6, -26.8, -22.2, -18.2]
    n_l2_x = [-11.5, -7.5, -3.5, 0.5, 5.5, 9.5, 13.8]

    # South lining (L1 & L2)
    b_plaster.wall_x_with_openings(sx0, sx1, sy0, sy0 + 0.06, z1, Z_L1_CEIL, [(x, 1.75, 1.15, 2.85) for x in s_l1_x] + [(0.0, 4.00, z1, 2.85)])
    b_plaster.wall_x_with_openings(sx0, sx1, sy0, sy0 + 0.06, Z_L2_FL, Z_L2_CEIL, [(x, 1.75, 4.75, 6.45) for x in s_l2_x])
    # West lining (L1 & L2) + continuous full-height Stairwell plaster lining (ZERO raw red brick band at slab line!)
    b_plaster.wall_y_with_openings(sx0, sx0 + 0.06, sy0 + 0.06, sy1 - 0.06, z1, Z_L1_CEIL, [(y, 1.75, 1.15, 2.85) for y in w_wy])
    b_plaster.wall_y_with_openings(sx0, sx0 + 0.06, sy0 + 0.06, sy1 - 0.06, Z_L2_FL, Z_L2_CEIL, [(y, 1.75, 4.75, 6.45) for y in w_wy])
    b_plaster.box_bounds(sx0, sx0 + 0.06, -20.85, sy1 - 0.06, Z_L1_CEIL, Z_L2_FL)  # stairwell west slab-band lining!
    b_plaster.box_bounds(sx0, -10.55, sy1 - 0.06, sy1, Z_L1_CEIL, Z_L2_FL)         # stairwell north slab-band lining!
    b_plaster.box_bounds(sx0, -12.96, sy1 - 0.06, sy1, z1, Z_L1_CEIL)              # stairwell NW L1 plaster lining!
    # Slab-edge finished plaster fascia wrapping Level 2 stairwell cutout (Y = -20.80, X = -14.52..-10.60)
    b_plaster.box_bounds(-14.52, -10.60, -20.86, -20.80, Z_L1_CEIL, Z_L2_FL)
    b_plaster.box_bounds(-10.60, -10.54, -20.86, sy1, Z_L1_CEIL, Z_L2_FL)
    # East lining (L1 & L2 + East Bay)
    b_plaster.wall_y_with_openings(sx1 - 0.06, sx1, sy0 + 0.06, -23.88, z1, Z_L1_CEIL, [(y, 1.75, 1.15, 2.85) for y in (-30.6, -26.8)])
    b_plaster.wall_y_with_openings(sx1 - 0.06, sx1, sy0 + 0.06, -23.88, Z_L2_FL, Z_L2_CEIL, [(y, 1.75, 4.75, 6.45) for y in (-30.6, -26.8)])
    b_plaster.box_bounds(sx1 - 0.06, sx1, -17.72, sy1 - 0.06, z1, Z_L1_CEIL)
    b_plaster.box_bounds(sx1 - 0.06, sx1, -17.72, sy1 - 0.06, Z_L2_FL, Z_L2_CEIL)
    b_plaster.wall_y_with_openings(18.77, 18.83, -23.87, -17.73, z1, Z_L1_CEIL, [(-20.8, 2.10, 1.15, 2.85)])
    b_plaster.wall_y_with_openings(18.77, 18.83, -23.87, -17.73, Z_L2_FL, Z_L2_CEIL, [(-20.8, 2.10, 4.75, 6.45)])
    # North lining (L1 east of connector, L2 full width!)
    b_plaster.wall_x_with_openings(3.13, sx1, sy1 - 0.06, sy1, z1, Z_L1_CEIL, [(7.5, 1.75, 1.15, 2.85), (13.2, 1.75, 1.15, 2.85)])
    b_plaster.wall_x_with_openings(sx0, sx1, sy1 - 0.06, sy1, Z_L2_FL, Z_L2_CEIL, [(x, 1.75, 4.75, 6.45) for x in n_l2_x])
    # Connector West & East interior linings (cut cleanly around courtyard windows!)
    b_plaster.wall_y_with_openings(-12.95, -12.89, -15.68, -5.90, z1, Z_L1_CEIL, [(-10.5, 3.60, 1.15, 3.25)])
    b_plaster.wall_y_with_openings(3.06, 3.12, -15.68, -5.90, z1, Z_L1_CEIL, [(-10.5, 3.60, 1.15, 3.25)])

    # Dark-Walnut Architectural Cove Baseboards around ALL L1 & L2 Perimeter & Corridor Walls (INT-4!)
    for zb_f in (z1, Z_L2_FL):
        b_timb.box_bounds(sx0 + 0.06, -2.02, sy0 + 0.06, sy0 + 0.085, zb_f, zb_f + 0.11)
        b_timb.box_bounds(2.02, sx1 - 0.06, sy0 + 0.06, sy0 + 0.085, zb_f, zb_f + 0.11)
        if zb_f > 2.0:
            b_timb.box_bounds(-2.02, 2.02, sy0 + 0.06, sy0 + 0.085, zb_f, zb_f + 0.11)
        b_timb.box_bounds(sx0 + 0.06, sx0 + 0.085, sy0 + 0.06, sy1 - 0.06, zb_f, zb_f + 0.11)
        b_timb.box_bounds(sx1 - 0.085, sx1 - 0.06, sy0 + 0.06, -23.88, zb_f, zb_f + 0.11)
        b_timb.box_bounds(sx1 - 0.085, sx1 - 0.06, -17.72, sy1 - 0.06, zb_f, zb_f + 0.11)
    b_timb.box_bounds(-12.89, -12.865, -15.68, -5.90, z1, z1 + 0.11)
    b_timb.box_bounds(3.035, 3.06, -15.68, -5.90, z1, z1 + 0.11)
    b_timb.box_bounds(sx0 + 0.06, sx1 - 0.06, sy1 - 0.085, sy1 - 0.06, Z_L2_FL, Z_L2_FL + 0.11)
    b_timb.box_bounds(3.13, sx1 - 0.06, sy1 - 0.085, sy1 - 0.06, z1, z1 + 0.11)

    # --- B. Level 1 Ceiling & Level 2 Floor Slab (SPACIOUS 5.12 m Stairwell Cutout X=-14.52..-10.60, Y=-20.80..-15.68 -> FULL HEADROOM!) ---
    b_ceil.box_bounds(-12.92, 3.10, -15.68, -5.90, Z_L1_CEIL - 0.06, Z_L1_CEIL)
    b_ceil.box_bounds(sx0, sx1, sy0, -20.80, Z_L1_CEIL - 0.06, Z_L1_CEIL)
    b_ceil.box_bounds(-10.60, sx1, -20.80, sy1, Z_L1_CEIL - 0.06, Z_L1_CEIL)
    b_ceil.box_bounds(sx1, 18.80, -23.85, -17.75, Z_L1_CEIL - 0.06, Z_L1_CEIL)

    b_carp.box_bounds(sx0, sx1, sy0, -20.80, Z_L2_SLAB_BOT, Z_L2_FL)
    b_carp.box_bounds(-10.60, sx1, -20.80, sy1, Z_L2_SLAB_BOT, Z_L2_FL)
    b_carp.box_bounds(sx1, 18.80, -23.85, -17.75, Z_L2_SLAB_BOT, Z_L2_FL)

    # --- C. Code-Compliant Switchback Stairwell (X=-14.46..-10.62, Y=-20.80..-15.72) w/ Full Headroom, Dense-Baluster L2 Guardrail & Clean U-Turn Handrails (INT-2!) ---
    z_mid = (z1 + Z_L2_FL) * 0.5  # 2.085 m
    y_f1_bot, y_land, y_top = -20.50, -17.30, -15.74
    y_f2_top = -20.80  # arrives 100% FLUSH with Level 2 Lobby slab edge!
    # Mid-landing: smooth monolithic painted plaster underside + hardwood top
    b_plaster.box_bounds(-14.42, -10.66, y_land - 0.01, y_top, z_mid - 0.22, z_mid - 0.04)
    b_wood.box_bounds(-14.40, -10.68, y_land, y_top, z_mid - 0.04, z_mid)
    # Flight 1 (East side, fx1=-11.54, width=1.42 m) rises North (-20.50 -> -17.30, Z=0.09 -> 2.085) — 100% inside open well -> FULL 7.3 m headroom!
    # Flight 2 (West side, fx2=-13.56, width=1.42 m) rises South (-17.30 -> -20.80, Z=2.085 -> 4.08) — arrives FLUSH with L2 Lobby!
    n_st = 12
    sd1 = (y_land - y_f1_bot) / n_st
    sd2 = (y_land - y_f2_top) / n_st
    sh = (z_mid - z1) / n_st
    fx1, fx2 = -11.54, -13.56
    b_plaster.sloped_slab(fx1 - 0.72, y_f1_bot, z1 + 0.01,  fx1 + 0.72, y_f1_bot, z1 + 0.01,  fx1 + 0.72, y_land - 0.01, z_mid - 0.04,  fx1 - 0.72, y_land - 0.01, z_mid - 0.04, 0.22)
    b_plaster.sloped_slab(fx2 - 0.72, y_land - 0.01, z_mid - 0.02,  fx2 + 0.72, y_land - 0.01, z_mid - 0.02,  fx2 + 0.72, y_f2_top, Z_L2_FL - 0.03,  fx2 - 0.72, y_f2_top, Z_L2_FL - 0.03, 0.22)
    for k in range(n_st):
        ya = y_f1_bot + k * sd1
        za = z1 + (k + 1) * sh
        b_wood.box_bounds(fx1 - 0.70, fx1 + 0.70, ya, ya + sd1, max(z1, za - sh), za)
        yb = y_land - (k + 1) * sd2
        zb = z_mid + (k + 1) * sh
        b_wood.box_bounds(fx2 - 0.70, fx2 + 0.70, yb, yb + sd2, zb - sh, zb)
    # Cleanly Separated Inner Well Handrails across 0.56 m center eye + Sleek Horizontal 180-deg Mid-Landing U-Turn Bar (ZERO plunging diagonal bars!)
    x_r1, x_r2 = -12.28, -12.82
    b_steel.rod((x_r1, y_f1_bot, z1 + 0.92), (x_r1, y_land, z_mid + 0.92), 0.022)
    b_steel.rod((x_r1, y_f1_bot, z1 + 0.46), (x_r1, y_land, z_mid + 0.46), 0.014)
    b_steel.rod((x_r2, y_land, z_mid + 0.92), (x_r2, y_f2_top, Z_L2_FL + 0.92), 0.022)
    b_steel.rod((x_r2, y_land, z_mid + 0.46), (x_r2, y_f2_top, Z_L2_FL + 0.46), 0.014)
    b_steel.rod((x_r1, y_land, z_mid + 0.92), (x_r2, y_land, z_mid + 0.92), 0.022)  # crisp 180-deg mid-landing return!
    b_steel.rod((x_r1, y_land, z_mid + 0.46), (x_r2, y_land, z_mid + 0.46), 0.014)
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        b_steel.rod((x_r1, y_f1_bot + frac * (y_land - y_f1_bot), z1 + frac * (z_mid - z1)),
                    (x_r1, y_f1_bot + frac * (y_land - y_f1_bot), z1 + frac * (z_mid - z1) + 0.92), 0.016)
        b_steel.rod((x_r2, y_land - frac * (y_land - y_f2_top), z_mid + frac * (Z_L2_FL - z_mid)),
                    (x_r2, y_land - frac * (y_land - y_f2_top), z_mid + frac * (Z_L2_FL - z_mid) + 0.92), 0.016)
    # Outer wall-mounted stainless handrails along West & East edges
    b_steel.rod((-14.36, y_land, z_mid + 0.92), (-14.36, y_f2_top, Z_L2_FL + 0.92), 0.020)
    b_steel.rod((-10.72, y_f1_bot, z1 + 0.92), (-10.72, y_land, z_mid + 0.92), 0.020)
    # CONTINUOUS 1.07 m Level 2 Safety Guardrail w/ Dense Vertical Balusters (0.14 m spacing) closing the ENTIRE South opening over Flight 1 (X=-12.82..-10.58) + return post!
    y_gr = -20.82
    b_steel.rod((-12.82, y_gr, Z_L2_FL + 1.07), (-10.58, y_gr, Z_L2_FL + 1.07), 0.024)
    b_steel.rod((-12.82, y_gr, Z_L2_FL + 0.08), (-10.58, y_gr, Z_L2_FL + 0.08), 0.016)
    b_steel.rod((-12.82, y_gr, Z_L2_FL), (-12.82, y_gr, Z_L2_FL + 1.07), 0.024)  # sturdy corner newel post joining Flight 2 rail!
    b_steel.rod((-10.58, y_gr, Z_L2_FL), (-10.58, y_gr, Z_L2_FL + 1.07), 0.024)
    n_bal = 15
    for kb in range(1, n_bal):
        xb_g = -12.82 + kb * (2.24 / n_bal)
        b_steel.rod((xb_g, y_gr, Z_L2_FL + 0.08), (xb_g, y_gr, Z_L2_FL + 1.07), 0.011, segs=6)
    # Full-height East stairwell partition enclosure on L1 (below L2 Office #1 wall at X=-10.55) so East side is cleanly framed & safe!
    b_plaster.box_bounds(-10.62, -10.48, -20.80, sy1 - 0.06, z1, Z_L1_CEIL)
    b_timb.box_bounds(-10.48, -10.455, -20.80, sy1 - 0.06, z1, z1 + 0.11)
    add_troffer(-12.55, -18.20, Z_L2_CEIL)

    # --- D. LEVEL 1 ROOMS: CONNECTOR GALLERY, NEWMAN HALL, DETAILED KITCHENETTE, LIBRARY & TILED RESTROOMS ---
    # 0. Connector Gallery & Student Study Alcoves (X=-12.9..+3.1, Y=-15.6..-5.9 — 100% flush walkthrough into Newman Hall!)
    for cx_st in (-10.4, 0.6):
        b_oak.box((cx_st, -10.50, z1 + 0.74), (1.50, 2.20, 0.05))
        for dx_s in (-0.65, 0.65):
            for dy_s in (-0.95, 0.95):
                b_steel.cyl((cx_st + dx_s, -10.50 + dy_s, z1 + 0.37), 0.022, 0.022, 0.72, segs=8)
        for dy_c in (-0.55, 0.55):
            add_chair(cx_st - 1.02, -10.50 + dy_c, z1, math.pi, b_slate)
            add_chair(cx_st + 1.02, -10.50 + dy_c, z1, 0.0, b_slate)
        add_troffer(cx_st, -10.50, Z_L1_CEIL)
    # Partition dividing Newman Hall (X=-14.5..+5.6) from Library & Restrooms (X=+5.8..+17.0) with complete framed walnut jambs, doors & baseboards!
    b_plaster.wall_y_with_openings(5.60, 5.78, sy0 + 0.06, sy1 - 0.06, z1, Z_L1_CEIL, [(-28.5, 1.90, z1, 2.30), (-21.8, 1.15, z1, 2.28), (-18.2, 1.15, z1, 2.28)])
    for by0, by1 in ((sy0 + 0.06, -29.45), (-27.55, -22.38), (-21.22, -18.78), (-17.62, sy1 - 0.06)):
        b_timb.box_bounds(5.575, 5.60, by0, by1, z1, z1 + 0.11)
        b_timb.box_bounds(5.78, 5.805, by0, by1, z1, z1 + 0.11)
    for dy_d, dw_d in ((-28.5, 1.90), (-21.8, 1.15), (-18.2, 1.15)):
        b_timb.box((5.69, dy_d, 2.28), (0.24, dw_d + 0.14, 0.08))
        b_timb.box((5.69, dy_d - dw_d * 0.5, 1.18), (0.24, 0.08, 2.22))
        b_timb.box((5.69, dy_d + dw_d * 0.5, 1.18), (0.24, 0.08, 2.22))
        if dw_d < 1.5:
            b_oak.box((5.69, dy_d, 1.16), (0.05, dw_d - 0.06, 2.18))
            b_steel.box((5.63, dy_d - 0.35, 1.05), (0.05, 0.14, 0.04))
            b_steel.box((5.75, dy_d - 0.35, 1.05), (0.05, 0.14, 0.04))
    # Partition separating Library (Y=-33.0..-24.2) from Restrooms (Y=-24.2..-15.7) + Men's/Women's divider at Y=-19.95
    b_plaster.box_bounds(5.78, sx1 - 0.06, -24.28, -24.12, z1, Z_L1_CEIL)
    b_timb.box_bounds(5.78, sx1 - 0.06, -24.305, -24.28, z1, z1 + 0.11)
    b_plaster.box_bounds(5.78, 18.77, -20.03, -19.87, z1, Z_L1_CEIL)

    # 1. NEWMAN HALL (X=-14.4..+5.5, Y=-33.0..-20.8): Round Fellowship Tables + Contoured Ergonomic Chairs, Detailed Kitchenette, Grounded Lounge!
    for tx_n in (-11.0, -5.8, -0.6, 3.2):
        for ty_n in (-29.8, -25.4):
            if tx_n == -0.6 and ty_n == -29.8:
                continue  # keep clear walk-in path from South parking doors!
            b_oak.cyl((tx_n, ty_n, z1 + 0.74), 0.82, 0.82, 0.045, segs=24)
            b_steel.cyl((tx_n, ty_n, z1 + 0.37), 0.07, 0.07, 0.72, segs=12)
            b_steel.cyl((tx_n, ty_n, z1 + 0.02), 0.36, 0.36, 0.03, segs=18)
            for ka in range(4):
                ac = ka * math.pi * 0.5 + math.pi * 0.25
                cx_c, cy_c = tx_n + 1.12 * math.cos(ac), ty_n + 1.12 * math.sin(ac)
                add_chair(cx_c, cy_c, z1, ac, b_crim if (ka % 2 == 0) else b_slate)
            b_led_w.cyl((tx_n, ty_n, Z_L1_CEIL - 0.32), 0.22, 0.22, 0.14, segs=18)
            b_metal.rod((tx_n, ty_n, Z_L1_CEIL - 0.25), (tx_n, ty_n, Z_L1_CEIL), 0.014, segs=8)
    # Detailed Coffee-and-Donuts Hospitality Kitchenette Bar along East Partition Wall (recessed panel doors, pulls, backsplash, sink, urns, microwave! INT-4!)
    b_oak.box((5.14, -24.60, z1 + 0.45), (0.84, 4.00, 0.88))
    b_timb.box((5.10, -24.60, z1 + 0.05), (0.76, 3.98, 0.10))  # recessed walnut toe-kick
    b_gran.box((5.08, -24.60, z1 + 0.92), (0.94, 4.10, 0.06))  # granite counter
    b_rtile.box((5.57, -24.60, z1 + 1.32), (0.04, 4.04, 0.74)) # ceramic tile backsplash
    # Recessed lower & upper oak cabinet doors with dark seam reveals & stainless bar pulls (6 bays!)
    for ki_c in range(6):
        yc_d = -26.26 + ki_c * 0.665
        b_oak.box((4.70, yc_d, z1 + 0.48), (0.03, 0.62, 0.70))
        b_timb.box((4.715, yc_d, z1 + 0.48), (0.015, 0.52, 0.58))
        b_steel.box((4.675, yc_d + (0.20 if ki_c % 2 == 0 else -0.20), z1 + 0.68), (0.025, 0.018, 0.14))  # stainless pull
        b_oak.box((5.36, yc_d, z1 + 2.15), (0.40, 0.63, 0.82))
        b_oak.box((5.14, yc_d, z1 + 2.15), (0.03, 0.60, 0.76))
        b_timb.box((5.155, yc_d, z1 + 2.15), (0.015, 0.48, 0.64))
        b_steel.box((5.115, yc_d + (0.18 if ki_c % 2 == 0 else -0.18), z1 + 1.92), (0.025, 0.018, 0.14))
    # Stainless sink + arched gooseneck faucet + 3 stainless coffee urns + countertop microwave + serving platters!
    b_steel.box((5.08, -26.05, z1 + 0.955), (0.46, 0.62, 0.015))
    b_metal.box((5.08, -26.05, z1 + 0.962), (0.38, 0.52, 0.010))
    b_steel.cyl((5.36, -26.05, z1 + 1.08), 0.016, 0.014, 0.24, segs=10)
    b_steel.rod((5.36, -26.05, z1 + 1.20), (5.16, -26.05, z1 + 1.15), 0.012, segs=8)
    for uy in (-25.25, -24.75, -24.25):
        b_steel.cyl((5.12, uy, z1 + 1.22), 0.13, 0.13, 0.48, segs=16)  # stainless coffee urns
        b_metal.cyl((5.12, uy, z1 + 1.48), 0.135, 0.06, 0.06, segs=16)
    b_metal.box((5.18, -23.35, z1 + 1.16), (0.44, 0.64, 0.38))         # stainless microwave
    b_scr.box((4.95, -23.42, z1 + 1.16), (0.02, 0.42, 0.28))
    b_porc.cyl((4.92, -23.90, z1 + 0.97), 0.18, 0.18, 0.02, segs=16)   # donut platter
    # Framed Wall Art & Crucifix + Potted Indoor Ficus Plants in Newman Hall!
    b_oak.box((5.57, -31.20, z1 + 1.75), (0.04, 1.35, 0.95))
    b_parch.box((5.55, -31.20, z1 + 1.75), (0.02, 1.20, 0.80))
    b_timb.box((-14.44, -28.60, z1 + 1.85), (0.04, 0.06, 0.65))  # wall crucifix
    b_timb.box((-14.44, -28.60, z1 + 2.00), (0.04, 0.42, 0.06))
    for px_p, py_p in ((4.90, -32.20), (-13.70, -32.20)):
        b_porc.cyl((px_p, py_p, z1 + 0.24), 0.20, 0.24, 0.48, segs=14)
        b_fol_in.sphere((px_p, py_p, z1 + 0.82), 0.36, u_segs=10, v_segs=8, scale_vec=(1.0, 1.0, 1.25))
    # Grounded Student Lounge Seating Corner (North-Center Newman Hall, X=-8.8..-6.2, Y=-22.2..-20.2 — clear of Stairwell & Connector!)
    b_timb.box((-7.60, -21.80, z1 + 0.10), (2.16, 0.82, 0.20))
    b_crim.box((-7.60, -21.80, z1 + 0.38), (2.20, 0.86, 0.36))
    b_crim.box((-7.60, -22.15, z1 + 0.72), (2.20, 0.18, 0.48))
    b_crim.box((-8.62, -21.80, z1 + 0.54), (0.16, 0.86, 0.36))
    b_crim.box((-6.58, -21.80, z1 + 0.54), (0.16, 0.86, 0.36))
    b_oak.box((-7.60, -20.55, z1 + 0.42), (1.35, 0.68, 0.05))
    for dx_ct in (-0.58, 0.58):
        for dy_ct in (-0.26, 0.26):
            b_steel.cyl((-7.60 + dx_ct, -20.55 + dy_ct, z1 + 0.21), 0.018, 0.018, 0.40, segs=8)
    for cy_c in (-14.2, -10.5, -7.2):
        add_troffer(-4.90, cy_c, Z_L1_CEIL)
    add_troffer(-0.6, -29.8, Z_L1_CEIL)
    add_troffer(-2.0, -18.2, Z_L1_CEIL)
    add_troffer(3.2, -21.2, Z_L1_CEIL)
    add_diffuser(-4.5, -27.5, Z_L1_CEIL)
    add_diffuser(1.5, -27.5, Z_L1_CEIL)
    b_exit.box((0.0, sy0 + 0.25, 3.05), (0.46, 0.06, 0.18))

    # 2. ST. THOMAS AQUINAS LIBRARY & QUIET STUDY LOUNGE (X=+5.8..+17.0, Y=-33.0..-24.3) — realistic slim archival books & ergonomic chairs!
    for idx_bc, bx_s in enumerate((7.8, 11.4, 15.0)):
        add_realistic_bookcase(bx_s, -24.52, z1, rot_z=0.0, width=2.50, seed=idx_bc + 1)
    for lx_t in (8.6, 13.8):
        b_oak.box((lx_t, -29.00, z1 + 0.74), (2.40, 1.10, 0.05))
        for dx_l in (-1.05, 1.05):
            for dy_l in (-0.42, 0.42):
                b_steel.box((lx_t + dx_l, -29.00 + dy_l, z1 + 0.37), (0.045, 0.045, 0.70))
        # Brass library banker lamps on study tables
        b_gold.cyl((lx_t, -29.00, z1 + 0.78), 0.09, 0.07, 0.04, segs=12)
        b_gold.cyl((lx_t, -29.00, z1 + 0.94), 0.015, 0.015, 0.30, segs=8)
        b_chalk.box((lx_t, -29.00, z1 + 1.08), (0.26, 0.14, 0.09))
        for cx_l in (-0.65, 0.65):
            add_chair(lx_t + cx_l, -29.00 + 0.76, z1, math.pi * 0.5, b_slate)
            add_chair(lx_t + cx_l, -29.00 - 0.76, z1, -math.pi * 0.5, b_slate)
        add_troffer(lx_t, -27.20, Z_L1_CEIL)
        add_troffer(lx_t, -30.60, Z_L1_CEIL)
    add_diffuser(11.2, -28.80, Z_L1_CEIL)
    # Wall crucifix & framed Catholic university art print in Library
    b_timb.box((16.95, -28.60, z1 + 1.85), (0.04, 0.06, 0.62))
    b_timb.box((16.95, -28.60, z1 + 2.00), (0.04, 0.40, 0.06))
    b_oak.box((5.84, -26.00, z1 + 1.72), (0.05, 1.15, 0.85))
    b_parch.box((5.87, -26.00, z1 + 1.72), (0.02, 1.00, 0.70))

    # 3. MEN'S & WOMEN'S TILED RESTROOMS (X=+5.8..+18.7, Y=-24.1..-15.7) — 4 stalls incl. ADA, sinks, soap, towel dispenser & trash!
    b_rtile.box_bounds(5.78, sx1 - 0.06, -24.12, sy1 - 0.06, z1 + 0.005, z1 + 0.025)
    b_rtile.box_bounds(sx1 - 0.06, 18.77, -23.87, -17.73, z1 + 0.005, z1 + 0.025)
    for ry_b in (-24.02, -19.82):
        for sx_i in range(4):
            sx = 7.4 + sx_i * 1.45 if sx_i < 3 else 11.75
            w_st = 1.45 if sx_i < 3 else 2.25
            b_timb.box((sx, ry_b + 2.85, 1.18), (0.035, 1.42, 1.72))
            b_timb.box((sx + 0.08, ry_b + 2.14, 1.08), (0.14, 0.04, 2.00))
            b_steel.box((sx + 0.08, ry_b + 2.14, 0.14), (0.15, 0.05, 0.12))
            b_timb.box((sx + w_st * 0.52, ry_b + 2.14, 1.18), (w_st - 0.42, 0.03, 1.70))
            b_steel.box((sx + w_st - 0.25, ry_b + 2.11, 1.14), (0.08, 0.03, 0.04))
            b_porc.cyl((sx + w_st * 0.5, ry_b + 3.22, 0.26), 0.18, 0.20, 0.40, segs=14)
            b_porc.box((sx + w_st * 0.5, ry_b + 3.45, 0.58), (0.38, 0.18, 0.40))
            b_steel.cyl((sx + w_st * 0.5, ry_b + 3.45, 0.86), 0.02, 0.02, 0.22, segs=10)
        b_timb.box((14.00, ry_b + 2.85, 1.18), (0.035, 1.42, 1.72))
        b_gran.box((9.8, ry_b + 0.42, 0.88), (3.8, 0.58, 0.08))
        b_steel.box((9.8, ry_b + 0.12, 1.58), (3.68, 0.025, 1.02))
        b_mir.box((9.8, ry_b + 0.138, 1.58), (3.60, 0.015, 0.94))
        for sk_x in (8.5, 9.8, 11.1):
            b_porc.cyl((sk_x, ry_b + 0.44, 0.915), 0.23, 0.23, 0.02, segs=18)
            b_metal.cyl((sk_x, ry_b + 0.44, 0.924), 0.18, 0.18, 0.008, segs=18)
            b_steel.cyl((sk_x, ry_b + 0.22, 1.00), 0.018, 0.014, 0.18, segs=10)
            b_steel.rod((sk_x, ry_b + 0.22, 1.08), (sk_x, ry_b + 0.36, 1.04), 0.012, segs=8)
            b_steel.box((sk_x + 0.34, ry_b + 0.14, 1.18), (0.09, 0.07, 0.16))
        b_steel.box((12.35, ry_b + 0.16, 1.38), (0.34, 0.12, 0.46))
        b_steel.box((12.35, ry_b + 0.34, 0.42), (0.38, 0.28, 0.68))
        add_troffer(9.8, ry_b + 1.85, Z_L1_CEIL)
        add_troffer(14.2, ry_b + 1.85, Z_L1_CEIL)

    # --- E. LEVEL 2: CENTRAL CORRIDOR, 5 DIFFERENTIATED PASTORAL OFFICES, 2 FAITH FORMATION CLASSROOMS & PARISH CONFERENCE ROOM ---
    b_ceil.box_bounds(sx0, sx1, sy0, sy1, Z_L2_CEIL - 0.06, Z_L2_CEIL)
    b_ceil.box_bounds(sx1, 18.80, -23.85, -17.75, Z_L2_CEIL - 0.06, Z_L2_CEIL)
    # Central E-W corridor walls at Y = -25.4 and Y = -23.0 with punched framed oak doors & baseboards!
    n_doors_l2 = [(-7.8, 1.05, Z_L2_FL, Z_L2_FL + 2.22), (-2.2, 1.05, Z_L2_FL, Z_L2_FL + 2.22), (3.4, 1.05, Z_L2_FL, Z_L2_FL + 2.22), (9.8, 1.05, Z_L2_FL, Z_L2_FL + 2.22), (14.4, 1.05, Z_L2_FL, Z_L2_FL + 2.22)]
    s_doors_l2 = [(-5.4, 1.15, Z_L2_FL, Z_L2_FL + 2.22), (4.6, 1.15, Z_L2_FL, Z_L2_FL + 2.22), (10.5, 1.15, Z_L2_FL, Z_L2_FL + 2.22)]
    b_plaster.wall_x_with_openings(-10.55, sx1 - 0.06, -23.08, -22.92, Z_L2_FL, Z_L2_CEIL, n_doors_l2)
    b_plaster.wall_x_with_openings(sx0 + 0.06, sx1 - 0.06, -25.48, -25.32, Z_L2_FL, Z_L2_CEIL, s_doors_l2)
    # Corridor & room partition baseboards
    b_timb.box_bounds(-10.55, sx1 - 0.06, -23.105, -23.08, Z_L2_FL, Z_L2_FL + 0.11)
    b_timb.box_bounds(sx0 + 0.06, sx1 - 0.06, -25.32, -25.295, Z_L2_FL, Z_L2_FL + 0.11)
    for y_w, d_list in ((-23.00, n_doors_l2), (-25.40, s_doors_l2)):
        for dx_o, dw_o, dz0, dz1 in d_list:
            b_timb.box((dx_o, y_w, dz1 - 0.04), (dw_o + 0.14, 0.24, 0.08))
            b_timb.box((dx_o - dw_o * 0.5, y_w, (dz0 + dz1) * 0.5), (0.08, 0.24, dz1 - dz0))
            b_timb.box((dx_o + dw_o * 0.5, y_w, (dz0 + dz1) * 0.5), (0.08, 0.24, dz1 - dz0))
            b_oak.box((dx_o, y_w, (dz0 + dz1 - 0.06) * 0.5), (dw_o - 0.08, 0.05, dz1 - dz0 - 0.08))
            b_steel.box((dx_o - dw_o * 0.34, y_w - 0.05, Z_L2_FL + 1.02), (0.13, 0.04, 0.035))
            b_steel.box((dx_o - dw_o * 0.34, y_w + 0.05, Z_L2_FL + 1.02), (0.13, 0.04, 0.035))
            b_gold.box((dx_o + dw_o * 0.5 + 0.22, y_w + (-0.10 if y_w > -24.0 else 0.10), Z_L2_FL + 1.52), (0.20, 0.02, 0.14))
    # Cross dividers between ALL 5 North Offices & South Classrooms/Conference Room + baseboards!
    for px_n in (-10.55, -5.0, 0.6, 6.4, 12.2):
        b_plaster.box_bounds(px_n - 0.08, px_n + 0.08, -22.92, sy1 - 0.06, Z_L2_FL, Z_L2_CEIL)
        b_timb.box_bounds(px_n - 0.10, px_n - 0.08, -22.92, sy1 - 0.06, Z_L2_FL, Z_L2_FL + 0.11)
        b_timb.box_bounds(px_n + 0.08, px_n + 0.10, -22.92, sy1 - 0.06, Z_L2_FL, Z_L2_FL + 0.11)
    for px_s in (-4.4, 5.8):
        b_plaster.box_bounds(px_s - 0.08, px_s + 0.08, sy0 + 0.06, -25.48, Z_L2_FL, Z_L2_CEIL)
        b_timb.box_bounds(px_s - 0.10, px_s - 0.08, sy0 + 0.06, -25.48, Z_L2_FL, Z_L2_FL + 0.11)
        b_timb.box_bounds(px_s + 0.08, px_s + 0.10, sy0 + 0.06, -25.48, Z_L2_FL, Z_L2_FL + 0.11)
    # Corridor LED troffers & EXIT sign
    for lx_c in (-11.5, -6.5, -1.5, 3.5, 8.5, 13.5):
        add_troffer(lx_c, -24.20, Z_L2_CEIL)
    b_exit.box((-11.8, -22.95, Z_L2_FL + 2.65), (0.44, 0.06, 0.18))

    # Furnish North Row: 5 RICHLY DIFFERENTIATED Dominican Friars & Campus Ministry Pastoral Offices (bookcases, monitors, filing cabinets, swivel chairs, counseling table! INT-4!)
    office_specs = [
        (-7.8, -10.35, -5.20, False),  # Office 1: Pastor's Study
        (-2.2,  -4.80,  0.40, False),  # Office 2: Campus Ministry Director
        ( 3.4,   0.80,  6.20, False),  # Office 3: Dominican Friar Office
        ( 9.3,   6.60, 12.00, False),  # Office 4: Faith Formation Director
        (14.6,  12.40, 16.85, True),   # Office 5: Spiritual Direction & Counseling Suite (w/ round table!)
    ]
    for idx_o, (ox_c, ox_w, ox_e, is_counsel) in enumerate(office_specs):
        # Executive oak desk + monitor + keyboard + brass desk lamp + 2-drawer walnut filing cabinet
        b_oak.box((ox_c, -18.40, Z_L2_FL + 0.74), (1.78, 0.86, 0.05))
        b_oak.box((ox_c - 0.72, -18.40, Z_L2_FL + 0.37), (0.34, 0.78, 0.70))
        b_oak.box((ox_c + 0.72, -18.40, Z_L2_FL + 0.37), (0.34, 0.78, 0.70))
        b_scr.box((ox_c - 0.15, -18.62, Z_L2_FL + 1.00), (0.58, 0.03, 0.34))      # slim-bezel monitor
        b_metal.box((ox_c - 0.15, -18.62, Z_L2_FL + 0.80), (0.12, 0.12, 0.12))    # monitor stand
        b_metal.box((ox_c - 0.15, -18.30, Z_L2_FL + 0.78), (0.42, 0.14, 0.015))   # keyboard
        b_gold.cyl((ox_c + 0.58, -18.55, Z_L2_FL + 0.92), 0.015, 0.015, 0.32, segs=8)
        b_gold.cyl((ox_c + 0.58, -18.55, Z_L2_FL + 1.08), 0.11, 0.07, 0.09, segs=12)
        # 2-drawer walnut filing cabinet on east wall
        b_timb.box((ox_e - 0.28, -17.60, Z_L2_FL + 0.38), (0.48, 0.62, 0.76))
        b_steel.box((ox_e - 0.53, -17.60, Z_L2_FL + 0.54), (0.02, 0.14, 0.02))
        b_steel.box((ox_e - 0.53, -17.60, Z_L2_FL + 0.22), (0.02, 0.14, 0.02))
        # Stocked realistic pastoral bookcase against west wall of each office!
        add_realistic_bookcase(ox_w + 0.22, -20.30, Z_L2_FL, rot_z=math.pi * 0.5, width=1.80, seed=idx_o + 10)
        # Swivel executive chair behind desk + 2 contoured guest chairs (or round counseling table in Office #5!)
        add_swivel_chair(ox_c, -17.55, Z_L2_FL, math.pi * 0.5)
        if is_counsel:
            b_oak.cyl((ox_c, -20.80, Z_L2_FL + 0.72), 0.68, 0.68, 0.045, segs=20)
            b_steel.cyl((ox_c, -20.80, Z_L2_FL + 0.36), 0.055, 0.055, 0.70, segs=10)
            add_chair(ox_c - 0.95, -20.80, Z_L2_FL, math.pi, b_crim)
            add_chair(ox_c + 0.95, -20.80, Z_L2_FL, 0.0, b_crim)
        else:
            add_chair(ox_c - 0.48, -19.55, Z_L2_FL, -math.pi * 0.5, b_crim if (idx_o % 2 == 0) else b_slate)
            add_chair(ox_c + 0.48, -19.55, Z_L2_FL, -math.pi * 0.5, b_crim if (idx_o % 2 == 0) else b_slate)
        # Balanced dual troffers per office + wall crucifix!
        add_troffer(ox_c, -17.60, Z_L2_CEIL)
        add_troffer(ox_c, -21.00, Z_L2_CEIL)
        b_timb.box((ox_e - 0.02, -20.20, Z_L2_FL + 1.85), (0.04, 0.05, 0.50))
        b_timb.box((ox_e - 0.02, -20.20, Z_L2_FL + 1.97), (0.04, 0.32, 0.05))

    # Furnish South Row: 2 Faith Formation / RCIA Classrooms (2x2 balanced troffers, HVAC diffusers, wall crucifix, clock, bulletin board, contoured ergonomic chairs! INT-3 & INT-4!)
    for idx_cl, (rx_cl, x_chalk) in enumerate(((-9.5, -10.3), (0.7, -0.3))):
        # Framed chalkboard + chalk rail + pull-down projection screen housing + wall clock + wall crucifix + sloped walnut AV lectern!
        b_oak.box((x_chalk, -25.52, Z_L2_FL + 1.60), (4.30, 0.04, 1.34))
        b_chalk.box((x_chalk, -25.55, Z_L2_FL + 1.60), (4.18, 0.03, 1.22))
        b_steel.box((x_chalk, -25.59, Z_L2_FL + 0.96), (4.26, 0.09, 0.04))
        b_metal.box((x_chalk, -25.60, Z_L2_FL + 2.48), (2.60, 0.12, 0.12))  # pull-down projection screen housing
        b_timb.box((x_chalk + 2.75, -25.52, Z_L2_FL + 2.05), (0.05, 0.04, 0.48))  # wall crucifix
        b_timb.box((x_chalk + 2.75, -25.52, Z_L2_FL + 2.17), (0.30, 0.04, 0.05))
        b_metal.cyl((x_chalk - 2.65, -25.52, Z_L2_FL + 2.25), 0.18, 0.18, 0.05, segs=20, rot_euler=(math.pi * 0.5, 0.0, 0.0))  # wall clock
        b_porc.cyl((x_chalk - 2.65, -25.55, Z_L2_FL + 2.25), 0.15, 0.15, 0.02, segs=20, rot_euler=(math.pi * 0.5, 0.0, 0.0))
        # Framed parish bulletin tackboard on East side wall of each classroom
        x_side_w = -4.52 if idx_cl == 0 else 5.68
        b_oak.box((x_side_w, -29.20, Z_L2_FL + 1.60), (0.06, 2.10, 1.15))
        b_tan.box((x_side_w - 0.03, -29.20, Z_L2_FL + 1.60), (0.03, 1.96, 1.00))
        for py_fl in (-29.8, -29.2, -28.6):
            b_parch.box((x_side_w - 0.05, py_fl, Z_L2_FL + 1.64 + 0.08 * math.sin(py_fl * 3.0)), (0.015, 0.34, 0.44))
        # Sloped-top oak AV instructor lectern
        b_oak.box((x_chalk - 2.45, -26.40, Z_L2_FL + 0.55), (0.76, 0.52, 1.08))
        b_oak.box((x_chalk - 2.45, -26.40, Z_L2_FL + 1.12), (0.82, 0.58, 0.04), rot_euler=(-0.18, 0.0, 0.0))
        b_scr.box((x_chalk - 2.45, -26.40, Z_L2_FL + 1.24), (0.38, 0.03, 0.24), rot_euler=(-0.18, 0.0, 0.0))
        # 6 classroom tables + 12 contoured ergonomic chairs (cleanly grounded, muted fabric!)
        for ry_cl in (-28.2, -30.5):
            for dx_cl in (-2.1, 0.0, 2.1):
                b_oak.box((rx_cl + dx_cl, ry_cl, Z_L2_FL + 0.74), (1.62, 0.64, 0.04))
                for sx_l in (-0.68, 0.68):
                    for sy_l in (-0.22, 0.22):
                        b_steel.cyl((rx_cl + dx_cl + sx_l, ry_cl + sy_l, Z_L2_FL + 0.37), 0.018, 0.018, 0.70, segs=8)
                for cx_cl in (-0.42, 0.42):
                    add_chair(rx_cl + dx_cl + cx_cl, ry_cl - 0.50, Z_L2_FL, -math.pi * 0.5, b_slate if (idx_cl == 1) else b_crim)
        # Balanced 2x2 grid of 4 framed LED troffers + 2 HVAC diffusers per classroom (INT-4!)
        for lx_r in (-2.3, 2.3):
            for ly_r in (-27.4, -30.8):
                add_troffer(rx_cl + lx_r, ly_r, Z_L2_CEIL)
        add_diffuser(rx_cl, -27.4, Z_L2_CEIL)
        add_diffuser(rx_cl, -30.8, Z_L2_CEIL)

    # Parish Conference Room (X=+5.9..+17.0, Y=-33.0..-25.5) — credenza, 75" wall display, whiteboard, grommets, Polycom phone, 10 wheeled executive swivel chairs, 4 troffers! (INT-4!)
    b_timb.box((11.4, -29.20, Z_L2_FL + 0.75), (5.40, 1.60, 0.06))
    for lx_b in (9.4, 11.4, 13.4):
        b_timb.box((lx_b, -29.20, Z_L2_FL + 0.37), (0.28, 0.85, 0.70))
        b_steel.box((lx_b, -29.20, Z_L2_FL + 0.785), (0.24, 0.14, 0.01))  # tabletop power grommets
    b_metal.cyl((11.4, -29.20, Z_L2_FL + 0.81), 0.18, 0.14, 0.05, segs=3)  # triangular Polycom conference phone!
    for cx_b in (9.2, 10.3, 11.4, 12.5, 13.6):
        add_swivel_chair(cx_b, -29.20 + 1.12, Z_L2_FL, math.pi * 0.5)
        add_swivel_chair(cx_b, -29.20 - 1.12, Z_L2_FL, -math.pi * 0.5)
    # Walnut sideboard credenza along East wall + 75" wall TV display + framed whiteboard on North wall!
    b_timb.box((16.58, -29.20, Z_L2_FL + 0.42), (0.58, 3.40, 0.84))
    b_gran.box((16.56, -29.20, Z_L2_FL + 0.86), (0.64, 3.46, 0.04))
    b_metal.box((14.20, -25.54, Z_L2_FL + 1.65), (1.72, 0.06, 1.02))  # 75" display bezel
    b_scr.box((14.20, -25.57, Z_L2_FL + 1.65), (1.62, 0.03, 0.92))    # glossy display panel
    b_oak.box((8.00, -25.54, Z_L2_FL + 1.60), (2.40, 0.05, 1.25))     # framed whiteboard
    b_porc.box((8.00, -25.57, Z_L2_FL + 1.60), (2.28, 0.02, 1.13))
    for lx_r in (9.2, 13.6):
        for ly_r in (-27.4, -30.8):
            add_troffer(lx_r, ly_r, Z_L2_CEIL)
    add_diffuser(11.4, -29.2, Z_L2_CEIL)

    for b in (b_wood, b_carp, b_rtile, b_plaster, b_ceil, b_oak, b_timb, b_crim, b_slate, b_steel,
              b_gran, b_porc, b_mir, b_chalk, b_metal, b_gold, b_navy, b_forest, b_tan, b_parch,
              b_scr, b_fol_in, b_led_tr, b_led_w, b_exit):
        b.finish()


# ---------------------------------------------------------------------------
# Assemble, Parent to AssetRoot, Preserve Metadata & Save
# ---------------------------------------------------------------------------
def main():
    mats = make_materials()
    build_exterior_shell(mats)
    build_church_interior(mats)
    build_south_wing_interior(mats)

    bpy.context.view_layer.update()

    for ob in list(asset.all_objects):
        if ob is asset_root:
            continue
        ob.parent = asset_root
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob["asset_id"] = "massing_st_thomas_aquinas_5535390"

    asset["source_status"] = (
        "Second-pass exterior and complete walkable multi-level interior reconstruction of St. Thomas Aquinas Center "
        "(The Catholic Center at Purdue, 535 Mitch Daniels Blvd); grounded in Purdue GIS FID 852, OSM way 117396617, "
        "2023 Indiana GIO orthophoto, Home of Purdue (2020), WBAA (2017), Pinola Photo (2025), 1964 Indiana Architect p. 13, "
        "and 2025-2026 Parish Project Renewal records."
    )
    asset["official_feature"] = "St. Thomas Aquinas Center / FID 852"
    asset["placement_origin_xy_m"] = list(PLACEMENT_ORIGIN_XY)
    asset["coordinate_frame"] = "local; master placement marker supplies XY origin"
    asset["height_m"] = Z_CROSS_TOP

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
