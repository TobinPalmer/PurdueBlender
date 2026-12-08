"""
Purdue Veterinary Medicine Isolation Facility (VMIF — Rank 170) — Second-Pass Builder
Asset ID: massing_veterinary_medicine_isolation_facility_66d1305
Campus World Coordinates restored directly onto Purdue GIS BuildingShapesZip4 VMIF polygon
(X in [-138.36, -101.04], Y in [-1054.04, -1033.48], Z = 0.0 grade).
100% Portable Procedural PBR + Packed Procedural Signage/Monitors, 0 SAT Overlaps,
100% Native Invisible Cycles AREA Lights, Complete Bio-Containment Interior & Exterior.
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector, Matrix

# ==============================================================================
# 1. EXACT GEOSPATIAL COORDINATE SYSTEM & ARCHITECTURAL DATUMS (CAMPUS WORLD)
# ==============================================================================
ASSET_ID = "massing_veterinary_medicine_isolation_facility_66d1305"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Exact SW corner of West wing & orientation from Purdue GIS VMIF 12-vertex ring
OX = -138.357527
OY = -1046.114271
THETA = math.radians(-1.1735)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

# Exact cruciform plan extents in orthogonal (u, v) meters
U0, U1, U2, U3 = 0.000, 11.870, 22.308, 37.113
VS, V0, V1_W, V1_E, VN = -7.468, 0.000, 10.446, 10.457, 12.884
V1 = 10.450  # interior reference line

GIS_UV = [
    (U0, V0), (U1, V0), (U1, VS), (U2, VS), (U2, V0), (U3, V0),
    (U3, V1_E), (U2, V1_E), (U2, VN), (U1, VN), (U1, V1_W), (U0, V1_W),
]

# Vertical Datums (meters, campus world Z)
Z_BASE    = -0.25   # Foundation skirt below grade
Z_GRADE   =  0.00   # Exterior campus grade & concrete aprons
Z_FLR     =  0.15   # Interior sealed epoxy/concrete floor datum
Z_CLG     =  3.55   # Interior clear ceiling plane (3.40 m clear equine height)
Z_EAVE    =  3.65   # Exterior masonry top & mansard soffit (12.0 ft = GIS Extrution=12)
Z_ROOF    =  4.25   # Recessed white TPO membrane roof deck
Z_PAR_NS  =  4.55   # North & South flat projection parapet top
Z_PAR_EW  =  4.65   # East & West sloped standing-seam metal mansard ridge

WALL_T = 0.34       # Exterior masonry cavity wall thickness
INT_T  = 0.14       # Interior sanitary CMU partition thickness

# Corridor & Stall Ward Geometry
V_COR_S = 3.98      # South corridor wall inner face (South bank: v = 0.34..3.84 -> 3.50 m clear)
V_COR_N = 6.47      # North corridor wall inner face (North bank: v = 6.61..10.11 -> 3.50 m clear)
# Corridor clear width = 2.49 m (8.17 ft wide equine alley)
# 4 East Stall bays: center-to-center ~3.61 m (~12 ft nominal), clear width ~3.47 m
STALL_US = [22.31, 25.92, 29.53, 33.14, 36.77]

MATS: dict[str, bpy.types.Material] = {}
LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []

# ==============================================================================
# 2. 100% PORTABLE PROCEDURAL PBR MATERIAL LIBRARY
# ==============================================================================
def _new_mat(name: str, base=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, spec=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    m.diffuse_color = (*base, 1.0)
    MATS[name] = m
    return m, nt, bsdf

def _uv_map(nt, scale=(1.0, 1.0, 1.0)):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    return tc, mp

def build_materials():
    MATS.clear()

    # 1. Exterior Split-Face Buff-Tan Architectural CMU (calibrated for neutral daylight AgX)
    m, nt, bsdf = _new_mat("VM_ExtCMU", (0.42, 0.37, 0.30), rough=0.86, spec=0.25)
    _, mp = _uv_map(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 2.4
    br.inputs["Mortar Size"].default_value = 0.016
    br.inputs["Mortar Smooth"].default_value = 0.15
    br.inputs["Brick Width"].default_value = 0.96
    br.inputs["Row Height"].default_value = 0.48
    br.inputs["Color1"].default_value = (0.37, 0.33, 0.26, 1.0)
    br.inputs["Color2"].default_value = (0.46, 0.41, 0.33, 1.0)
    br.inputs["Mortar"].default_value = (0.26, 0.24, 0.21, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 28.0
    ns.inputs["Detail"].default_value = 7.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 0.18
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    nt.links.new(ns.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.18; bp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Exterior Purdue Warm Brick Base Wainscot & Corner Pilaster Accent
    m, nt, bsdf = _new_mat("VM_ExtBrick", (0.14, 0.048, 0.030), rough=0.86, spec=0.25)
    _, mp = _uv_map(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 3.2
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Brick Width"].default_value = 0.68
    br.inputs["Row Height"].default_value = 0.22
    br.inputs["Color1"].default_value = (0.105, 0.036, 0.022, 1.0)
    br.inputs["Color2"].default_value = (0.185, 0.068, 0.040, 1.0)
    br.inputs["Mortar"].default_value = (0.24, 0.22, 0.19, 1.0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.14; bp.inputs["Distance"].default_value = 0.006
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Precast Indiana Limestone (water-table belt course, sills, lintels, plinth cap)
    m, nt, bsdf = _new_mat("VM_Limestone", (0.50, 0.46, 0.39), rough=0.78, spec=0.30)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 5.0; ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.43, 0.39, 0.33, 1.0)
    cr.color_ramp.elements[1].color = (0.56, 0.52, 0.44, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 4. Exterior Sloped Standing-Seam Silver-Grey Metal Mansard Roof (matches Esri aerial!)
    m, nt, bsdf = _new_mat("VM_StandingSeam", (0.48, 0.51, 0.54), rough=0.38, metal=0.72, spec=0.55)
    _, mp = _uv_map(nt)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = 2.6; wv.inputs["Distortion"].default_value = 0.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.34, 0.37, 0.40, 1.0)
    cr.color_ramp.elements[1].position = 0.14; cr.color_ramp.elements[1].color = (0.54, 0.57, 0.60, 1.0)
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.14; bp.inputs["Distance"].default_value = 0.012
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 5. White Low-Slope TPO Membrane Roof Well (matches Esri aerial!)
    m, nt, bsdf = _new_mat("VM_WhiteRoof", (0.64, 0.65, 0.63), rough=0.84, spec=0.25)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.6; ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.56, 0.57, 0.55, 1.0)
    cr.color_ramp.elements[1].color = (0.71, 0.72, 0.70, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 6. Exterior Metals, Concrete, Coping, Bollards
    _new_mat("VM_DarkBronze",  (0.055, 0.050, 0.048), rough=0.36, metal=0.80)
    _new_mat("VM_GalvSteel",   (0.46, 0.49, 0.51),    rough=0.38, metal=0.85)
    _new_mat("VM_HVACBody",    (0.34, 0.37, 0.39),    rough=0.45, metal=0.65)
    _new_mat("VM_HVACDark",    (0.11, 0.12, 0.13),    rough=0.55, metal=0.60)
    _new_mat("VM_Concrete",    (0.36, 0.35, 0.33),    rough=0.88, spec=0.22)
    _new_mat("VM_SafetyYellow",(0.78, 0.56, 0.03),    rough=0.36, spec=0.40)
    _new_mat("VM_RubberBlack", (0.045, 0.047, 0.050), rough=0.78, spec=0.25)
    _new_mat("VM_GoldMetal",   (0.72, 0.56, 0.22),    rough=0.24, metal=0.92)

    # 7. Clear Architectural Glazing (subtle reflection + 100% shadow ray transmission!)
    m, nt, bsdf = _new_mat("VM_Glass", (0.86, 0.93, 0.96), rough=0.04, spec=0.65)
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.94, 0.97, 0.99, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.85, 0.92, 0.98, 1.0); gl.inputs["Roughness"].default_value = 0.03
    fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.48
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.30
    mg = nt.nodes.new("ShaderNodeMixShader"); ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fac"], mm.inputs[0]); nt.links.new(mm.outputs["Value"], mg.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mg.inputs[1]); nt.links.new(gl.outputs["BSDF"], mg.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], ms.inputs["Fac"])
    nt.links.new(mg.outputs["Shader"], ms.inputs[1]); nt.links.new(tr.outputs["BSDF"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # 8. Interior Sanitary Cream-Painted Running-Bond CMU (matches 2005 Purdue News photo!)
    m, nt, bsdf = _new_mat("VM_IntCMU", (0.76, 0.74, 0.67), rough=0.46, spec=0.42)
    _, mp = _uv_map(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 2.5
    br.inputs["Mortar Size"].default_value = 0.015
    br.inputs["Mortar Smooth"].default_value = 0.15
    br.inputs["Brick Width"].default_value = 0.98
    br.inputs["Row Height"].default_value = 0.49
    br.inputs["Color1"].default_value = (0.78, 0.76, 0.69, 1.0)
    br.inputs["Color2"].default_value = (0.74, 0.72, 0.65, 1.0)
    br.inputs["Mortar"].default_value = (0.62, 0.60, 0.54, 1.0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.10; bp.inputs["Distance"].default_value = 0.005
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 9. Interior Sanitary Epoxy Non-Slip Floor (speckled cool sage-grey)
    m, nt, bsdf = _new_mat("VM_EpoxyFloor", (0.34, 0.39, 0.38), rough=0.38, spec=0.48)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 45.0; ns.inputs["Detail"].default_value = 8.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (0.28, 0.33, 0.32, 1.0)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (0.44, 0.49, 0.47, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 10. Interior Mechanical Sealed Concrete, Restroom Ceramic Tile, Office Floor, Ceiling Grid
    _new_mat("VM_MechFloor", (0.26, 0.27, 0.27), rough=0.62, spec=0.35)
    m, nt, bsdf = _new_mat("VM_SubwayTile", (0.82, 0.84, 0.83), rough=0.18, spec=0.58)
    _, mp = _uv_map(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 6.0; br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Brick Width"].default_value = 0.50; br.inputs["Row Height"].default_value = 0.25
    br.inputs["Color1"].default_value = (0.84, 0.86, 0.85, 1.0); br.inputs["Color2"].default_value = (0.79, 0.81, 0.80, 1.0)
    br.inputs["Mortar"].default_value = (0.58, 0.60, 0.59, 1.0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.10; bp.inputs["Distance"].default_value = 0.003
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    m, nt, bsdf = _new_mat("VM_BathTileFloor", (0.58, 0.62, 0.63), rough=0.30, spec=0.45)
    _, mp = _uv_map(nt)
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 7.0
    ck.inputs["Color1"].default_value = (0.64, 0.68, 0.69, 1.0); ck.inputs["Color2"].default_value = (0.48, 0.52, 0.54, 1.0)
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])

    m, nt, bsdf = _new_mat("VM_CeilingGrid", (0.84, 0.85, 0.84), rough=0.76, spec=0.25)
    _, mp = _uv_map(nt)
    cg = nt.nodes.new("ShaderNodeTexBrick")
    cg.offset = 0.0; cg.inputs["Scale"].default_value = 1.6; cg.inputs["Mortar Size"].default_value = 0.014
    cg.inputs["Brick Width"].default_value = 1.20; cg.inputs["Row Height"].default_value = 0.60
    cg.inputs["Color1"].default_value = (0.85, 0.86, 0.85, 1.0); cg.inputs["Color2"].default_value = (0.83, 0.84, 0.83, 1.0)
    cg.inputs["Mortar"].default_value = (0.64, 0.65, 0.65, 1.0)
    nt.links.new(mp.outputs["Vector"], cg.inputs["Vector"]); nt.links.new(cg.outputs["Color"], bsdf.inputs["Base Color"])

    # 11. Interior Fixtures, Metals, Woods, Stall Mats, Equipment Colors
    _new_mat("VM_CreamSteel",  (0.78, 0.76, 0.70), rough=0.32, metal=0.18)  # 2005 photo exam stock / stall rails!
    _new_mat("VM_Stainless",   (0.70, 0.72, 0.74), rough=0.24, metal=0.92)
    _new_mat("VM_Chrome",      (0.84, 0.86, 0.88), rough=0.12, metal=0.96)
    _new_mat("VM_Aluminum",    (0.64, 0.66, 0.68), rough=0.30, metal=0.86)
    _new_mat("VM_StallMat",    (0.065, 0.068, 0.072), rough=0.82, spec=0.22)
    _new_mat("VM_Footbath",    (0.08, 0.24, 0.20), rough=0.50, spec=0.45)
    _new_mat("VM_MedCartRed",  (0.54, 0.06, 0.05), rough=0.32, metal=0.25)  # 2005 photo red endoscopy cart!
    _new_mat("VM_CabGrey",     (0.60, 0.62, 0.61), rough=0.40, spec=0.38)   # 2005 photo grey tambour cabinets!
    _new_mat("VM_MedicalBlue", (0.14, 0.34, 0.48), rough=0.55)
    _new_mat("VM_ScrubGreen",  (0.24, 0.50, 0.44), rough=0.68)              # Isolation gowns!
    _new_mat("VM_Porcelain",   (0.90, 0.90, 0.89), rough=0.10, spec=0.65)
    _new_mat("VM_Mirror",      (0.92, 0.94, 0.95), rough=0.02, metal=0.98)
    _new_mat("VM_WoodOak",     (0.32, 0.20, 0.10), rough=0.36)
    _new_mat("VM_OfficeWall",  (0.75, 0.77, 0.75), rough=0.70)
    _new_mat("VM_ChairFabric", (0.10, 0.14, 0.20), rough=0.82)
    _new_mat("VM_Whiteboard",  (0.88, 0.89, 0.90), rough=0.14)
    # Procedural fibrous golden hay texture (for equine/cattle hay racks & storage bales!)
    m, nt, bsdf = _new_mat("VM_HayGold", (0.56, 0.44, 0.16), rough=0.92, spec=0.18)
    _, mp = _uv_map(nt, scale=(14.0, 4.0, 14.0))
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 6.5; ns.inputs["Detail"].default_value = 10.0; ns.inputs["Roughness"].default_value = 0.72
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (0.34, 0.25, 0.08, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.68, 0.56, 0.22, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"]); nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.015
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    _new_mat("VM_ShavingsBag", (0.74, 0.68, 0.54), rough=0.65)
    _new_mat("VM_PipeRed",     (0.52, 0.08, 0.06), rough=0.34, metal=0.30)
    _new_mat("VM_PipeBlue",    (0.08, 0.22, 0.46), rough=0.34, metal=0.30)
    _new_mat("VM_BioRed",      (0.62, 0.05, 0.04), rough=0.38)
    _new_mat("VM_BookNavy",    (0.08, 0.14, 0.26), rough=0.75)
    _new_mat("VM_BookGreen",   (0.10, 0.24, 0.15), rough=0.75)
    _new_mat("VM_BookGold",    (0.58, 0.44, 0.14), rough=0.72)

    # 12. Packed Procedural Displays (24/7 Split-Screen 8-Stall Monitor, Endoscopy Display, Biosecurity Protocol Placard!)
    def _make_packed_tex(mat_name, img_name, kind, emissive=0.0):
        W, H = 512, 384
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u = xx / W; v = yy / H
        img = np.zeros((H, W, 4), dtype=np.float32)
        img[:, :, 3] = 1.0
        if kind == "stall_cctv":
            # 24/7 8-stall split-screen video monitoring grid (4x2 feeds + green status header)
            img[:, :, 0] = 0.04; img[:, :, 1] = 0.06; img[:, :, 2] = 0.08
            # Top telemetry bar
            bar = v > 0.88
            img[bar, 0] = 0.06; img[bar, 1] = 0.22; img[bar, 2] = 0.16
            # 8 camera panes (4 cols x 2 rows)
            for r in range(2):
                for c in range(4):
                    u0, u1 = 0.03 + c * 0.24, 0.24 + c * 0.24
                    v0, v1 = 0.05 + r * 0.41, 0.42 + r * 0.41
                    m_p = (u > u0) & (u < u1) & (v > v0) & (v < v1)
                    # Grayscale IR stall feed tint
                    grad = 0.20 + 0.18 * ((v - v0) / (v1 - v0))
                    img[m_p, 0] = grad[m_p] * 0.85
                    img[m_p, 1] = grad[m_p] * 0.96
                    img[m_p, 2] = grad[m_p] * 0.90
                    # Dark silhouette in stall center
                    cx, cy = 0.5*(u0+u1), v0 + 0.42*(v1-v0)
                    sil = ((u - cx)/0.045)**2 + ((v - cy)/0.085)**2 < 1.0
                    img[m_p & sil, :3] *= 0.42
                    # Green live dot
                    dot = ((u - (u0 + 0.025))**2 + (v - (v1 - 0.035))**2) < 0.00018
                    img[dot, 0] = 0.1; img[dot, 1] = 0.95; img[dot, 2] = 0.35
        elif kind == "endoscopy":
            # Cyan-blue diagnostic endoscopic scope monitor (matches 2005 photo!)
            img[:, :, 0] = 0.03; img[:, :, 1] = 0.06; img[:, :, 2] = 0.08
            r2 = ((u - 0.52)*1.25)**2 + (v - 0.50)**2
            m_c = r2 < 0.16
            val = np.clip(1.0 - r2 / 0.16, 0.0, 1.0)
            img[m_c, 0] = 0.18 + 0.45 * val[m_c]
            img[m_c, 1] = 0.52 + 0.42 * val[m_c]
            img[m_c, 2] = 0.58 + 0.36 * val[m_c]
        elif kind == "protocol":
            # Biosecurity protocol placard (white card, red/yellow warning header, checklist bars)
            img[:, :, :3] = 0.92
            hdr = v > 0.74
            img[hdr, 0] = 0.74; img[hdr, 1] = 0.09; img[hdr, 2] = 0.07
            sub = (v > 0.64) & (v <= 0.74)
            img[sub, 0] = 0.88; img[sub, 1] = 0.68; img[sub, 2] = 0.10
            for lv in (0.52, 0.42, 0.32, 0.22, 0.12):
                ln = (v > lv) & (v < lv + 0.045) & (u > 0.12) & (u < 0.86)
                img[ln, :3] = 0.18
        elif kind == "bms_panel":
            # Negative-pressure differential HVAC status screen
            img[:, :, 0] = 0.05; img[:, :, 1] = 0.08; img[:, :, 2] = 0.10
            for i in range(8):
                u0, u1 = 0.06 + i * 0.112, 0.15 + i * 0.112
                m_b = (u > u0) & (u < u1) & (v > 0.22) & (v < 0.76)
                img[m_b, 0] = 0.08; img[m_b, 1] = 0.68; img[m_b, 2] = 0.34
        b_img = bpy.data.images.new(img_name, width=W, height=H, alpha=True)
        b_img.pixels.foreach_set(img.ravel())
        b_img.pack()
        m, nt, bsdf = _new_mat(mat_name, (0.5, 0.5, 0.5), rough=0.22)
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = b_img; tex.extension = "EXTEND"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if emissive > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emissive

    _make_packed_tex("VM_MonitorCCTV", "VM_Tex_CCTV", "stall_cctv", emissive=1.8)
    _make_packed_tex("VM_MonitorScope", "VM_Tex_Scope", "endoscopy", emissive=2.0)
    _make_packed_tex("VM_ProtocolCard", "VM_Tex_Protocol", "protocol", emissive=0.0)
    _make_packed_tex("VM_BMSDisplay", "VM_Tex_BMS", "bms_panel", emissive=1.6)

    # 13. Vapor-Tight LED Troffer Diffuser Lenses (paired with invisible Cycles AREA lights)
    m, nt, bsdf = _new_mat("VM_LampLED", (0.98, 0.99, 1.0), rough=0.20)
    bsdf.inputs["Emission Color"].default_value = (0.96, 0.98, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.0

    m, nt, bsdf = _new_mat("VM_LampWarm", (1.0, 0.95, 0.85), rough=0.22)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.93, 0.80, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.5

# ==============================================================================
# 3. FAST BMesh ACCUMULATOR WITH TRIPLANAR WALL-ALIGNED UVs
# ==============================================================================
class MeshGroup:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list: list[str] = []
        self.mat_idx: dict[str, int] = {}

    def _mid(self, mat_name: str) -> int:
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(mat_name)
        return self.mat_idx[mat_name]

    def _box_uv(self, faces):
        uv_l = self.uv_layer
        for f in faces:
            f.normal_update()
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for lp in f.loops:
                co = lp.vert.co
                rx, ry = co.x - OX, co.y - OY
                u = rx * COS_T + ry * SIN_T
                v = -rx * SIN_T + ry * COS_T
                z = co.z
                if az >= ax and az >= ay:
                    lp[uv_l].uv = (u, v)
                elif ax >= ay:
                    lp[uv_l].uv = (v, z)
                else:
                    lp[uv_l].uv = (u, z)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat: str, face_mats: dict[str, str] | None = None):
        if u1 <= u0 + 1e-6 or v1 <= v0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        pts = [
            uv_to_world(u0, v0, z0), uv_to_world(u1, v0, z0),
            uv_to_world(u1, v1, z0), uv_to_world(u0, v1, z0),
            uv_to_world(u0, v0, z1), uv_to_world(u1, v0, z1),
            uv_to_world(u1, v1, z1), uv_to_world(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        spec = [
            ("D", (0, 3, 2, 1)), ("U", (4, 5, 6, 7)),
            ("S", (0, 1, 5, 4)), ("N", (2, 3, 7, 6)),
            ("W", (3, 0, 4, 7)), ("E", (1, 2, 6, 5)),
        ]
        new_f = []
        for tag, idx in spec:
            mname = face_mats.get(tag, mat) if face_mats else mat
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = self._mid(mname)
            new_f.append(f)
        self._box_uv(new_f)

    def add_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat: str,
                  top_mat: str | None = None, bot_mat: str | None = None):
        if z1 <= z0 + 1e-6 or len(poly_uv) < 3:
            return
        n = len(poly_uv)
        vb = [self.bm.verts.new(uv_to_world(u, v, z0)) for u, v in poly_uv]
        vt = [self.bm.verts.new(uv_to_world(u, v, z1)) for u, v in poly_uv]
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = self._mid(bot_mat or mat); new_f.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = self._mid(top_mat or mat); new_f.append(ft)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = self._mid(mat)
            new_f.append(fs)
        self._box_uv(new_f)

    def add_frustum_shell(self, outer_uv: list[tuple[float, float]], inner_uv: list[tuple[float, float]],
                          z_bot: float, z_top: float, mat_slope: str, mat_soffit: str,
                          skip_edges: set[int] | None = None):
        """Sloped standing-seam mansard prism with clean outer/inner polygons (skips open hub edge!)."""
        n = len(outer_uv)
        vb_o = [self.bm.verts.new(uv_to_world(u, v, z_bot)) for u, v in outer_uv]
        vt_i = [self.bm.verts.new(uv_to_world(u, v, z_top)) for u, v in inner_uv]
        vb_i = [self.bm.verts.new(uv_to_world(u, v, z_bot)) for u, v in inner_uv]
        new_f = []
        skip = skip_edges or set()
        for i in range(n):
            if i in skip:
                continue
            j = (i + 1) % n
            f_sl = self.bm.faces.new([vb_o[i], vb_o[j], vt_i[j], vt_i[i]])
            f_sl.material_index = self._mid(mat_slope)
            f_sf = self.bm.faces.new([vb_i[i], vb_o[i], vb_o[j], vb_i[j]])
            f_sf.material_index = self._mid(mat_soffit)
            f_bk = self.bm.faces.new([vb_i[j], vb_i[i], vt_i[i], vt_i[j]])
            f_bk.material_index = self._mid(mat_soffit)
            new_f.extend([f_sl, f_sf, f_bk])
        self._box_uv(new_f)

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat: str, segs=16, r_top: float | None = None):
        if z1 <= z0 + 1e-6 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb = [self.bm.verts.new(uv_to_world(u + r*math.cos(2*math.pi*i/segs), v + r*math.sin(2*math.pi*i/segs), z0)) for i in range(segs)]
        vt = [self.bm.verts.new(uv_to_world(u + rt*math.cos(2*math.pi*i/segs), v + rt*math.sin(2*math.pi*i/segs), z1)) for i in range(segs)]
        mid = self._mid(mat)
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; new_f.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; new_f.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid; fs.smooth = True; new_f.append(fs)
        self._box_uv(new_f)

    def add_cyl_u(self, u0: float, u1: float, v: float, z: float, r: float, mat: str, segs=14):
        """Horizontal cylinder running along U."""
        if u1 <= u0 + 1e-6 or r <= 1e-5:
            return
        v0s = [self.bm.verts.new(uv_to_world(u0, v + r*math.cos(2*math.pi*i/segs), z + r*math.sin(2*math.pi*i/segs))) for i in range(segs)]
        v1s = [self.bm.verts.new(uv_to_world(u1, v + r*math.cos(2*math.pi*i/segs), z + r*math.sin(2*math.pi*i/segs))) for i in range(segs)]
        mid = self._mid(mat)
        new_f = []
        f0 = self.bm.faces.new(list(reversed(v0s))); f0.material_index = mid; new_f.append(f0)
        f1 = self.bm.faces.new(v1s); f1.material_index = mid; new_f.append(f1)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]])
            fs.material_index = mid; fs.smooth = True; new_f.append(fs)
        self._box_uv(new_f)

    def add_cyl_v(self, u: float, v0: float, v1: float, z: float, r: float, mat: str, segs=14):
        """Horizontal cylinder running along V."""
        if v1 <= v0 + 1e-6 or r <= 1e-5:
            return
        v0s = [self.bm.verts.new(uv_to_world(u + r*math.cos(2*math.pi*i/segs), v0, z + r*math.sin(2*math.pi*i/segs))) for i in range(segs)]
        v1s = [self.bm.verts.new(uv_to_world(u + r*math.cos(2*math.pi*i/segs), v1, z + r*math.sin(2*math.pi*i/segs))) for i in range(segs)]
        mid = self._mid(mat)
        new_f = []
        f0 = self.bm.faces.new(v0s); f0.material_index = mid; new_f.append(f0)
        f1 = self.bm.faces.new(list(reversed(v1s))); f1.material_index = mid; new_f.append(f1)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([v1s[i], v1s[j], v0s[j], v0s[i]])
            fs.material_index = mid; fs.smooth = True; new_f.append(fs)
        self._box_uv(new_f)

    def add_quad_uv(self, axis: str, c_plane: float, out_dir: int, s0: float, s1: float, z0: float, z1: float, mat: str):
        """Exact [0..1]x[0..1] UV textured quad (for screens, protocol cards, signage backings)."""
        if axis == "U":
            pts = ([uv_to_world(s0, c_plane, z0), uv_to_world(s1, c_plane, z0), uv_to_world(s1, c_plane, z1), uv_to_world(s0, c_plane, z1)]
                   if out_dir > 0 else
                   [uv_to_world(s1, c_plane, z0), uv_to_world(s0, c_plane, z0), uv_to_world(s0, c_plane, z1), uv_to_world(s1, c_plane, z1)])
        else:
            pts = ([uv_to_world(c_plane, s1, z0), uv_to_world(c_plane, s0, z0), uv_to_world(c_plane, s0, z1), uv_to_world(c_plane, s1, z1)]
                   if out_dir > 0 else
                   [uv_to_world(c_plane, s0, z0), uv_to_world(c_plane, s1, z0), uv_to_world(c_plane, s1, z1), uv_to_world(c_plane, s0, z1)])
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self._mid(mat)
        f.normal_update()
        for lp, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[self.uv_layer].uv = uv

    def add_bar_uv(self, u0: float, v0: float, u1: float, v1: float, z0: float, z1: float, half_w: float, mat: str):
        """Solid continuous horizontal bar from (u0,v0) to (u1,v1) of width 2*half_w."""
        du, dv = u1 - u0, v1 - v0
        L = math.hypot(du, dv)
        if L < 1e-6:
            return
        px, py = -dv / L * half_w, du / L * half_w
        poly = [(u0 + px, v0 + py), (u1 + px, v1 + py), (u1 - px, v1 - py), (u0 - px, v0 - py)]
        self.add_prism(poly, z0, z1, mat)

    def add_extrude_u(self, poly_vz: list[tuple[float, float]], u0: float, u1: float, mat: str):
        """Extrude a polygon in the (v, z) plane from u0 to u1."""
        if u1 <= u0 + 1e-6 or len(poly_vz) < 3:
            return
        n = len(poly_vz)
        a2 = sum(poly_vz[i][0]*poly_vz[(i+1)%n][1] - poly_vz[(i+1)%n][0]*poly_vz[i][1] for i in range(n))
        if a2 < 0:
            poly_vz = list(reversed(poly_vz))
        vw = [self.bm.verts.new(uv_to_world(u0, v, z)) for v, z in poly_vz]
        ve = [self.bm.verts.new(uv_to_world(u1, v, z)) for v, z in poly_vz]
        mid = self._mid(mat)
        new_f = []
        fe = self.bm.faces.new(ve); fe.material_index = mid; new_f.append(fe)
        fw = self.bm.faces.new(list(reversed(vw))); fw.material_index = mid; new_f.append(fw)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vw[i], vw[j], ve[j], ve[i]]); fs.material_index = mid; new_f.append(fs)
        self._box_uv(new_f)

    def add_extrude_v(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat: str):
        """Extrude a polygon in the (u, z) plane from v0 to v1."""
        if v1 <= v0 + 1e-6 or len(poly_uz) < 3:
            return
        n = len(poly_uz)
        a2 = sum(poly_uz[i][0]*poly_uz[(i+1)%n][1] - poly_uz[(i+1)%n][0]*poly_uz[i][1] for i in range(n))
        if a2 < 0:
            poly_uz = list(reversed(poly_uz))
        vs = [self.bm.verts.new(uv_to_world(u, v0, z)) for u, z in poly_uz]
        vn = [self.bm.verts.new(uv_to_world(u, v1, z)) for u, z in poly_uz]
        mid = self._mid(mat)
        new_f = []
        fs = self.bm.faces.new(vs); fs.material_index = mid; new_f.append(fs)
        fn = self.bm.faces.new(list(reversed(vn))); fn.material_index = mid; new_f.append(fn)
        for i in range(n):
            j = (i + 1) % n
            fside = self.bm.faces.new([vn[i], vn[j], vs[j], vs[i]]); fside.material_index = mid; new_f.append(fside)
        self._box_uv(new_f)

    def add_wall_openings(self, axis: str, fixed: float, t: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str = "VM_IntCMU",
                          reveal_mat: str | None = None, inner_max_z: float | None = None,
                          wainscot_z: float | None = None, wainscot_mat: str | None = None,
                          extra_inner_faces: tuple[str, ...] = ()):
        """Subdivide wall cleanly around openings; supports exterior brick wainscot + painted inner face."""
        z_extra = []
        if inner_max_z and z0 < inner_max_z < z1:
            z_extra.append(inner_max_z)
        if wainscot_z and z0 < wainscot_z < z1:
            z_extra.append(wainscot_z)
        us_cuts = sorted(set([s0, s1] + [c for o in openings for c in (o[0], o[1]) if s0 < c < s1]))
        zs_cuts = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1] + z_extra))

        def is_open(sa, sb, za, zb):
            sm, zm = 0.5*(sa+sb), 0.5*(za+zb)
            for os0, os1, oz0, oz1 in openings:
                if os0 < sm < os1 and oz0 < zm < oz1:
                    return True
            return False

        for i in range(len(us_cuts) - 1):
            sa, sb = us_cuts[i], us_cuts[i+1]
            if sb - sa < 1e-4: continue
            for j in range(len(zs_cuts) - 1):
                za, zb = zs_cuts[j], zs_cuts[j+1]
                if zb - za < 1e-4 or is_open(sa, sb, za, zb):
                    continue
                base_m = wainscot_mat if (wainscot_z and wainscot_mat and zb <= wainscot_z + 1e-4) else ext_mat
                fm = {}
                if inner_face and (inner_max_z is None or zb <= inner_max_z + 1e-4):
                    fm[inner_face] = inner_mat
                for ef in extra_inner_faces:
                    if inner_max_z is None or zb <= inner_max_z + 1e-4:
                        fm[ef] = inner_mat
                if reveal_mat and (inner_max_z is None or zb <= inner_max_z + 1e-4):
                    if axis == "U":
                        if i > 0 and is_open(us_cuts[i-1], sa, za, zb): fm["W"] = reveal_mat
                        if i+2 < len(us_cuts) and is_open(sb, us_cuts[i+2], za, zb): fm["E"] = reveal_mat
                    else:
                        if i > 0 and is_open(us_cuts[i-1], sa, za, zb): fm["S"] = reveal_mat
                        if i+2 < len(us_cuts) and is_open(sb, us_cuts[i+2], za, zb): fm["N"] = reveal_mat
                    if j > 0 and is_open(sa, sb, zs_cuts[j-1], za): fm["D"] = reveal_mat
                    if j+2 < len(zs_cuts) and is_open(sa, sb, zb, zs_cuts[j+2]): fm["U"] = reveal_mat
                if axis == "U":
                    self.add_box(sa, sb, fixed, fixed + t, za, zb, base_m, fm or None)
                else:
                    self.add_box(fixed, fixed + t, sa, sb, za, zb, base_m, fm or None)

    def finalize(self, coll, parent):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.normal_update()
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mn in self.mat_list:
            mesh.materials.append(MATS[mn])
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = parent
        return obj

# ==============================================================================
# 4. ARCHITECTURAL DETAIL HELPERS (WINDOWS, DOORS, LOUVERS, LIGHTING, SIGNAGE)
# ==============================================================================
def add_inst_window(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float,
                    wall_t: float, s_c: float, w: float, z0: float, z1: float,
                    out_dir: int, mullions: int = 1, has_lintel: bool = True):
    """Recessed dark-bronze institutional biosecurity window with limestone sill/lintel & 0 coplanar overlap."""
    hs = w * 0.5
    s0, s1 = s_c - hs, s_c + hs
    def bx(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        c0, c1 = (wall_ext + d0, wall_ext + d1) if out_dir < 0 else (wall_ext - d1, wall_ext - d0)
        if axis == "V": grp.add_box(c0, c1, sa, sb, za, zb, mat)
        else:           grp.add_box(sa, sb, c0, c1, za, zb, mat)

    # Limestone sill & precast lintel cleanly proud of exterior wall (8mm vertical clearance from opening!)
    bx(-0.070, 0.040, s0 - 0.08, s1 + 0.08, z0 - 0.11, z0 - 0.008, "VM_Limestone")
    if has_lintel:
        bx(-0.045, 0.010, s0 - 0.10, s1 + 0.10, z1 + 0.008, z1 + 0.19, "VM_Limestone")

    # Dark-bronze hollow metal frame inset 8mm inside masonry opening
    gap = 0.008; fr = 0.055; fd0, fd1 = 0.08, 0.24
    bx(fd0, fd1, s0 + gap, s0 + gap + fr, z0 + gap, z1 - gap, "VM_DarkBronze")
    bx(fd0, fd1, s1 - gap - fr, s1 - gap, z0 + gap, z1 - gap, "VM_DarkBronze")
    bx(fd0, fd1, s0 + gap + fr + 0.002, s1 - gap - fr - 0.002, z0 + gap, z0 + gap + fr, "VM_DarkBronze")
    bx(fd0, fd1, s0 + gap + fr + 0.002, s1 - gap - fr - 0.002, z1 - gap - fr, z1 - gap, "VM_DarkBronze")

    # Vertical mullions & separate glass panes (8mm separation from mullions -> 0 SAT overlaps!)
    in_s0, in_s1 = s0 + gap + fr + 0.006, s1 - gap - fr - 0.006
    in_z0, in_z1 = z0 + gap + fr + 0.006, z1 - gap - fr - 0.006
    n_panes = mullions + 1
    step = (in_s1 - in_s0) / n_panes
    for k in range(n_panes):
        pa = in_s0 + k * step + (0.024 if k > 0 else 0.0)
        pb = in_s0 + (k + 1) * step - (0.024 if k < n_panes - 1 else 0.0)
        bx(0.150, 0.170, pa, pb, in_z0, in_z1, "VM_Glass", grp=g_glass)
        if k > 0:
            mc = in_s0 + k * step
            bx(0.095, 0.225, mc - 0.018, mc + 0.018, in_z0, in_z1, "VM_DarkBronze")

def add_wall_louver(g_trim: MeshGroup, axis: str, wall_ext: float, s_c: float, w: float, z0: float, z1: float, out_dir: int):
    """Architectural aluminum HVAC intake/exhaust louver with exterior & interior damper blades."""
    hs = w * 0.5; s0, s1 = s_c - hs, s_c + hs
    def bx(d0, d1, sa, sb, za, zb, mat):
        c0, c1 = (wall_ext + d0, wall_ext + d1) if out_dir < 0 else (wall_ext - d1, wall_ext - d0)
        if axis == "V": g_trim.add_box(c0, c1, sa, sb, za, zb, mat)
        else:           g_trim.add_box(sa, sb, c0, c1, za, zb, mat)
    gap = 0.008; fr = 0.055
    bx(-0.035, 0.02, s0 - 0.08, s1 + 0.08, z1 + 0.008, z1 + 0.17, "VM_Limestone")
    # Continuous perimeter frame spanning wall thickness (both exterior & interior mechanical face!)
    bx(0.05, 0.32, s0 + gap, s0 + gap + fr, z0 + gap, z1 - gap, "VM_DarkBronze")
    bx(0.05, 0.32, s1 - gap - fr, s1 - gap, z0 + gap, z1 - gap, "VM_DarkBronze")
    bx(0.05, 0.32, s0 + gap + fr + 0.002, s1 - gap - fr - 0.002, z0 + gap, z0 + gap + fr, "VM_DarkBronze")
    bx(0.05, 0.32, s0 + gap + fr + 0.002, s1 - gap - fr - 0.002, z1 - gap - fr, z1 - gap, "VM_DarkBronze")
    # Central dark acoustic baffle strictly inside plenum
    bx(0.185, 0.215, s0 + gap + fr + 0.006, s1 - gap - fr - 0.006, z0 + gap + fr + 0.006, z1 - gap - fr - 0.006, "VM_HVACDark")
    # Horizontal aluminum louver blades on BOTH exterior face AND interior mechanical damper face!
    n_blades = max(5, int((z1 - z0 - 0.16) / 0.11))
    dz = (z1 - z0 - 0.16) / n_blades
    for i in range(n_blades):
        zb = z0 + 0.085 + i * dz
        bx(0.075, 0.170, s0 + gap + fr + 0.006, s1 - gap - fr - 0.006, zb, zb + 0.036, "VM_Aluminum")
        bx(0.230, 0.305, s0 + gap + fr + 0.006, s1 - gap - fr - 0.006, zb, zb + 0.036, "VM_Aluminum")

def add_ceiling_troffer(g_furn: MeshGroup, name: str, u: float, v: float, z_clg: float,
                        power: float = 180.0, size=(0.56, 1.16), color=(0.97, 0.99, 1.0), warm=False):
    """Physical recessed vapor-tight LED ceiling troffer + paired invisible native Cycles AREA light."""
    hx, hy = size[0] * 0.5, size[1] * 0.5
    # Aluminum gasketed housing sitting 6mm below ceiling plane
    g_furn.add_box(u - hx - 0.03, u + hx + 0.03, v - hy - 0.03, v + hy + 0.03, z_clg - 0.048, z_clg - 0.008, "VM_Aluminum")
    # Glowing vapor-tight diffuser lens cleanly proud below housing
    g_furn.add_box(u - hx, u + hx, v - hy, v + hy, z_clg - 0.066, z_clg - 0.052, "VM_LampWarm" if warm else "VM_LampLED")
    LIGHTS_SPEC.append((name, (u, v, z_clg - 0.10), size, power, color))

def add_wall_pack(g_trim: MeshGroup, axis: str, wall_ext: float, s_c: float, z_c: float, out_dir: int):
    """Exterior architectural dark-bronze LED biosecurity wall pack sconce."""
    d0, d1 = (-0.16, -0.010) if out_dir < 0 else (0.010, 0.16)
    c0, c1 = wall_ext + d0, wall_ext + d1
    if axis == "V":
        g_trim.add_box(c0, c1, s_c - 0.14, s_c + 0.14, z_c - 0.09, z_c + 0.09, "VM_DarkBronze")
        g_trim.add_box(c0 + 0.02, c1 - 0.02, s_c - 0.10, s_c + 0.10, z_c - 0.105, z_c - 0.094, "VM_LampWarm")
    else:
        g_trim.add_box(s_c - 0.14, s_c + 0.14, c0, c1, z_c - 0.09, z_c + 0.09, "VM_DarkBronze")
        g_trim.add_box(s_c - 0.10, s_c + 0.10, c0 + 0.02, c1 - 0.02, z_c - 0.105, z_c - 0.094, "VM_LampWarm")

def add_3d_sign_mesh(coll, root, text: str, u_c: float, v_plane: float, z_c: float,
                     size: float, extrude: float, facing: str, mat_name: str, obj_name: str):
    """Create crisp extruded 3D text converted to pure MESH; delete curve/font datablocks cleanly."""
    bpy.ops.object.text_add(location=(0.0, 0.0, 0.0))
    tob = bpy.context.active_object
    tob.name = obj_name
    td = tob.data
    td.body = text
    td.size = size
    td.extrude = extrude * 0.5
    td.bevel_depth = 0.002
    td.bevel_resolution = 1
    td.resolution_u = 4
    td.align_x = "CENTER"
    td.align_y = "CENTER"
    td.space_character = 1.06

    # Orient in local campus world space
    # Default text lies in XY facing +Z; rotate X +90 deg -> lies in XZ facing -Y (South)
    if facing == "N":
        rot_z = THETA + math.pi
    elif facing == "S":
        rot_z = THETA
    elif facing == "W":
        rot_z = THETA - math.pi * 0.5
    else:
        rot_z = THETA + math.pi * 0.5
    tob.rotation_euler = (math.pi * 0.5, 0.0, rot_z)
    tob.location = uv_to_world(u_c, v_plane, z_c)
    bpy.context.view_layer.update()

    # Convert FONT -> MESH cleanly
    bpy.ops.object.select_all(action="DESELECT")
    tob.select_set(True)
    bpy.context.view_layer.objects.active = tob
    bpy.ops.object.convert(target="MESH")
    mob = bpy.context.active_object
    mob.data.materials.clear()
    mob.data.materials.append(MATS[mat_name])

    # Apply world transform into vertices so location=(0,0,0), rotation=(0,0,0), scale=(1,1,1)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for c in list(mob.users_collection):
        c.objects.unlink(mob)
    coll.objects.link(mob)
    mob.parent = root
    return mob

# ==============================================================================
# 5. EXTERIOR ARCHITECTURE (EXACT GIS CRUCIFORM, MANSARD ROOF & HEPA PLANT)
# ==============================================================================
def build_exterior(g_shell: MeshGroup, g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup):
    # 1. Foundation Plinth (Z_BASE..Z_GRADE) + Continuous Concrete Slab Base (Z_GRADE..Z_FLR)
    g_shell.add_prism(GIS_UV, Z_BASE, Z_GRADE, "VM_Concrete")
    # Interior structural floor slab strictly inside exterior walls (uniform VM_MechFloor across ENTIRE mechanical room!)
    g_shell.add_box(U0 + WALL_T, U1 + 0.146, V0 + WALL_T, V1_W - WALL_T, Z_GRADE, Z_FLR, "VM_EpoxyFloor",
                    {"D": "VM_Concrete"})
    g_shell.add_box(U1 + WALL_T, U2 - WALL_T, VS + WALL_T, V0 + WALL_T, Z_GRADE, Z_FLR, "VM_MechFloor",
                    {"D": "VM_Concrete"})
    g_shell.add_box(U1 + 0.146, U2 - 0.14, V0 + WALL_T, V_COR_S - INT_T, Z_GRADE, Z_FLR, "VM_MechFloor",
                    {"D": "VM_Concrete"})
    g_shell.add_box(U1 + 0.146, U2 - 0.14, V_COR_S - INT_T, V1_W - WALL_T, Z_GRADE, Z_FLR, "VM_EpoxyFloor",
                    {"D": "VM_Concrete"})
    g_shell.add_box(U1 + WALL_T, U2 - WALL_T, V1_W - WALL_T, VN - WALL_T, Z_GRADE, Z_FLR, "VM_EpoxyFloor",
                    {"D": "VM_Concrete"})
    g_shell.add_box(U2 - 0.14, U3 - WALL_T, V0 + WALL_T, V1_E - WALL_T, Z_GRADE, Z_FLR, "VM_EpoxyFloor",
                    {"D": "VM_Concrete"})

    # 2. Exterior Perimeter Masonry Walls (Brick Wainscot Z=0..0.95 + Split-Face Buff CMU Z=0.95..Z_EAVE)
    #    Interior faces painted directly in VM_IntCMU -> ZERO raw exterior brick/CMU inside!
    W_WAIN = 0.95

    # (a) West Wall (u = U0..U0+WALL_T, v = V0..V1_W) — Receiving Bay + Treatment + Storage windows
    w_ops = [
        (3.74, 6.70, Z_FLR, 3.05),   # Large-Animal Sectional Receiving Door (2.96 x 2.90 m)
        (7.70, 9.30, 1.35, 2.85),    # Treatment Room West window
        (1.30, 2.70, 2.15, 2.95),    # Feed Storage high clerestory
    ]
    g_shell.add_wall_openings("V", U0, WALL_T, V0, V1_W, Z_GRADE, Z_EAVE, w_ops,
                              "VM_ExtCMU", inner_face="E", inner_mat="VM_IntCMU",
                              reveal_mat="VM_Limestone", inner_max_z=Z_CLG,
                              wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick")
    add_inst_window(g_trim, g_glass, "V", U0, WALL_T, 8.50, 1.60, 1.35, 2.85, out_dir=-1, mullions=1)
    add_inst_window(g_trim, g_glass, "V", U0, WALL_T, 2.00, 1.40, 2.15, 2.95, out_dir=-1, mullions=1)

    # (b) West Wing North Wall (v = V1_W-WALL_T..V1_W, u = U0+WALL_T..U1 -> clean re-entrant corner!)
    wn_ops = [
        (2.70, 4.90, 1.35, 2.85),    # Treatment Room North picture window
        (8.70, 10.50, 1.45, 2.85),   # Sterilization/Autoclave North window
    ]
    g_shell.add_wall_openings("U", V1_W - WALL_T, WALL_T, U0 + WALL_T, U1, Z_GRADE, Z_EAVE, wn_ops,
                              "VM_ExtCMU", inner_face="S", inner_mat="VM_IntCMU",
                              reveal_mat="VM_Limestone", inner_max_z=Z_CLG,
                              wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick")
    add_inst_window(g_trim, g_glass, "U", V1_W, WALL_T, 3.80, 2.20, 1.35, 2.85, out_dir=+1, mullions=2)
    add_inst_window(g_trim, g_glass, "U", V1_W, WALL_T, 9.60, 1.80, 1.45, 2.85, out_dir=+1, mullions=1)

    # (c) North Projection West, North, East Walls (extends down to V1_W-WALL_T / V1_E-WALL_T -> ZERO brick leak inside!)
    g_shell.add_wall_openings("V", U1, WALL_T, V1_W - WALL_T, VN, Z_GRADE, Z_PAR_NS, [],
                              "VM_ExtCMU", inner_face="E", inner_mat="VM_IntCMU",
                              inner_max_z=Z_CLG, wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick",
                              extra_inner_faces=("S",))
    nn_ops = [
        (13.30, 15.20, Z_FLR, 2.80), # Staff Biosecurity Glazed Entry + Sidelight
        (17.00, 18.20, 2.30, 2.95),  # Staff Restroom/Shower high privacy clerestory
        (19.55, 21.45, 1.15, 2.85),  # Clinician 24/7 Monitoring Office window
    ]
    g_shell.add_wall_openings("U", VN - WALL_T, WALL_T, U1 + WALL_T, U2 - WALL_T, Z_GRADE, Z_PAR_NS, nn_ops,
                              "VM_ExtCMU", inner_face="S", inner_mat="VM_IntCMU",
                              reveal_mat="VM_Limestone", inner_max_z=Z_CLG,
                              wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick")
    add_inst_window(g_trim, g_glass, "U", VN, WALL_T, 17.60, 1.20, 2.30, 2.95, out_dir=+1, mullions=1)
    add_inst_window(g_trim, g_glass, "U", VN, WALL_T, 20.50, 1.90, 1.15, 2.85, out_dir=+1, mullions=1)
    g_shell.add_wall_openings("V", U2 - WALL_T, WALL_T, V1_E - WALL_T, VN, Z_GRADE, Z_PAR_NS, [],
                              "VM_ExtCMU", inner_face="W", inner_mat="VM_IntCMU",
                              inner_max_z=Z_CLG, wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick",
                              extra_inner_faces=("S",))

    # (d) East Wing North Wall (v = V1_E-WALL_T..V1_E, u = U2..U3-WALL_T -> ZERO brick leak into Clinician Office!)
    en_centers = [0.5 * (STALL_US[i] + STALL_US[i + 1]) for i in range(4)]
    en_ops = [(uc - 0.75, uc + 0.75, 2.15, 2.95) for uc in en_centers]
    g_shell.add_wall_openings("U", V1_E - WALL_T, WALL_T, U2, U3 - WALL_T, Z_GRADE, Z_EAVE, en_ops,
                              "VM_ExtCMU", inner_face="S", inner_mat="VM_IntCMU",
                              reveal_mat="VM_Limestone", inner_max_z=Z_CLG,
                              wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick")
    for uc in en_centers:
        add_inst_window(g_trim, g_glass, "U", V1_E, WALL_T, uc, 1.50, 2.15, 2.95, out_dir=+1, mullions=1)

    # (e) East Wall (u = U3-WALL_T..U3, v = V0..V1_E) — East Corridor Bio-Exit Glazed Door
    e_ops = [(4.55, 5.90, Z_FLR, 2.85)]
    g_shell.add_wall_openings("V", U3 - WALL_T, WALL_T, V0, V1_E, Z_GRADE, Z_EAVE, e_ops,
                              "VM_ExtCMU", inner_face="W", inner_mat="VM_IntCMU",
                              reveal_mat="VM_Limestone", inner_max_z=Z_CLG,
                              wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick")

    # (f) East Wing South Wall (v = V0..V0+WALL_T, u = U2..U3-WALL_T -> ZERO brick leak into Mechanical Room!)
    g_shell.add_wall_openings("U", V0, WALL_T, U2, U3 - WALL_T, Z_GRADE, Z_EAVE, en_ops,
                              "VM_ExtCMU", inner_face="N", inner_mat="VM_IntCMU",
                              reveal_mat="VM_Limestone", inner_max_z=Z_CLG,
                              wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick")
    for uc in en_centers:
        add_inst_window(g_trim, g_glass, "U", V0, WALL_T, uc, 1.50, 2.15, 2.95, out_dir=-1, mullions=1)

    # (g) South Mechanical Projection (East, South, West walls -> flat parapet Z_PAR_NS = 4.55, extends to V0+WALL_T!)
    sm_side_ops = [(-5.90, -4.30, 1.35, 2.85), (-3.10, -1.50, 1.35, 2.85)]
    g_shell.add_wall_openings("V", U2 - WALL_T, WALL_T, VS, V0 + WALL_T, Z_GRADE, Z_PAR_NS, sm_side_ops,
                              "VM_ExtCMU", inner_face="W", inner_mat="VM_IntCMU",
                              reveal_mat="VM_Limestone", inner_max_z=Z_CLG,
                              wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick",
                              extra_inner_faces=("N",))
    for vc in (-5.10, -2.30):
        add_wall_louver(g_trim, "V", U2, vc, 1.60, 1.35, 2.85, out_dir=+1)

    sm_s_ops = [
        (12.85, 14.65, 1.35, 2.85),  # SW HVAC louver
        (15.80, 18.40, Z_FLR, 2.65), # Double galvanized steel mechanical room doors
        (19.55, 21.35, 1.35, 2.85),  # SE HVAC louver
    ]
    g_shell.add_wall_openings("U", VS, WALL_T, U1 + WALL_T, U2 - WALL_T, Z_GRADE, Z_PAR_NS, sm_s_ops,
                              "VM_ExtCMU", inner_face="N", inner_mat="VM_IntCMU",
                              reveal_mat="VM_Limestone", inner_max_z=Z_CLG,
                              wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick")
    add_wall_louver(g_trim, "U", VS, 13.75, 1.80, 1.35, 2.85, out_dir=-1)
    add_wall_louver(g_trim, "U", VS, 20.45, 1.80, 1.35, 2.85, out_dir=-1)

    g_shell.add_wall_openings("V", U1, WALL_T, VS, V0 + WALL_T, Z_GRADE, Z_PAR_NS, sm_side_ops,
                              "VM_ExtCMU", inner_face="E", inner_mat="VM_IntCMU",
                              reveal_mat="VM_Limestone", inner_max_z=Z_CLG,
                              wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick",
                              extra_inner_faces=("N",))
    for vc in (-5.10, -2.30):
        add_wall_louver(g_trim, "V", U1, vc, 1.60, 1.35, 2.85, out_dir=-1)

    # (h) West Wing South Wall (v = V0..V0+WALL_T, u = U0+WALL_T..U1 -> ZERO brick leak into Mechanical Room!)
    ws_ops = [
        (2.80, 4.40, 2.15, 2.95),    # Feed Storage clerestory
        (8.60, 10.20, 1.45, 2.85),   # Biosecurity Laundry window
    ]
    g_shell.add_wall_openings("U", V0, WALL_T, U0 + WALL_T, U1, Z_GRADE, Z_EAVE, ws_ops,
                              "VM_ExtCMU", inner_face="N", inner_mat="VM_IntCMU",
                              reveal_mat="VM_Limestone", inner_max_z=Z_CLG,
                              wainscot_z=W_WAIN, wainscot_mat="VM_ExtBrick")
    add_inst_window(g_trim, g_glass, "U", V0, WALL_T, 3.60, 1.60, 2.15, 2.95, out_dir=-1, mullions=1)
    add_inst_window(g_trim, g_glass, "U", V0, WALL_T, 9.40, 1.60, 1.45, 2.85, out_dir=-1, mullions=1)

    # 3. Continuous Precast Limestone Water-Table Belt Course (Z = 0.95..1.07, proud 38mm outside wall!)
    #    Cleanly interrupted at door openings!
    def belt_u(v_ext, out_dir, u_segs):
        c0, c1 = (v_ext - 0.042, v_ext - 0.008) if out_dir < 0 else (v_ext + 0.008, v_ext + 0.042)
        for ua, ub in u_segs:
            g_trim.add_box(ua, ub, c0, c1, 0.945, 1.075, "VM_Limestone")
    def belt_v(u_ext, out_dir, v_segs):
        c0, c1 = (u_ext - 0.042, u_ext - 0.008) if out_dir < 0 else (u_ext + 0.008, u_ext + 0.042)
        for va, vb in v_segs:
            g_trim.add_box(c0, c1, va, vb, 0.945, 1.075, "VM_Limestone")

    belt_v(U0, -1, [(V0 - 0.04, 3.38), (7.06, V1_W + 0.04)])
    belt_u(V1_W, +1, [(U0 + 0.01, U1 - 0.04)])
    belt_v(U1, -1, [(V1_W + 0.01, VN + 0.04)])
    belt_u(VN, +1, [(U1 + 0.01, 13.22), (15.28, U2 - 0.01)])
    belt_v(U2, +1, [(V1_E + 0.01, VN + 0.04)])
    belt_u(V1_E, +1, [(U2 + 0.04, U3 + 0.04)])
    belt_v(U3, +1, [(V0 - 0.04, 4.47), (5.98, V1_E + 0.04)])
    belt_u(V0, -1, [(U2 + 0.04, U3 - 0.01)])
    belt_v(U2, +1, [(VS - 0.04, V0 - 0.01)])
    belt_u(VS, -1, [(U1 + 0.01, 15.72), (18.48, U2 - 0.01)])
    belt_v(U1, -1, [(VS - 0.04, V0 - 0.01)])
    belt_u(V0, -1, [(U0 + 0.01, U1 - 0.04)])

    # Upper Precast Limestone Cornice Band on North & South flat-roofed projections (Z = 3.55..3.72, clear of mansard eaves!)
    for (u_a, u_b, v_a, v_b) in [
        (U1 - 0.045, U1 - 0.008, V1_W + 0.39, VN + 0.045),
        (U1 + 0.005, U2 - 0.005, VN + 0.008, VN + 0.045),
        (U2 + 0.008, U2 + 0.045, V1_E + 0.39, VN + 0.045),
        (U1 - 0.045, U1 - 0.008, VS - 0.045, V0 - 0.39),
        (U1 + 0.005, U2 - 0.005, VS - 0.045, VS - 0.008),
        (U2 + 0.008, U2 + 0.045, VS - 0.045, V0 - 0.39),
    ]:
        g_trim.add_box(u_a, u_b, v_a, v_b, 3.55, 3.72, "VM_Limestone")

    # 4. WEST LARGE-ANIMAL RECEIVING BAY (Recessed Sectional Door, Vision Lites, Canopy, Apron, Bumpers, Bollards!)
    # Recessed door surround frame (u = 0.04..0.28, v = 3.748..6.692, z = 0.158..3.042)
    g_trim.add_box(0.05, 0.28, 3.748, 3.83, Z_FLR + 0.008, 3.042, "VM_DarkBronze")
    g_trim.add_box(0.05, 0.28, 6.61, 6.692, Z_FLR + 0.008, 3.042, "VM_DarkBronze")
    g_trim.add_box(0.05, 0.28, 3.835, 6.605, 2.95, 3.042, "VM_DarkBronze")
    # Limestone header lintel above receiving door
    g_trim.add_box(-0.055, 0.02, 3.60, 6.84, 3.058, 3.28, "VM_Limestone")
    # 5 Insulated Galvanized Sectional Overhead Door Panels (recessed at u = 0.13..0.21)
    # Continuous dark rubberized weatherstrip backing behind solid panel joints -> ZERO light leaks!
    g_trim.add_box(0.218, 0.236, 3.842, 6.598, Z_FLR + 0.012, 2.020, "VM_RubberBlack")
    g_trim.add_box(0.218, 0.236, 3.842, 6.598, 2.330, 2.942, "VM_RubberBlack")
    panel_zs = [(Z_FLR + 0.012, 0.72), (0.732, 1.31), (1.322, 1.90), (2.442, 2.942)]
    for za, zb in panel_zs:
        g_trim.add_box(0.13, 0.21, 3.842, 6.598, za, zb, "VM_GalvSteel")
        g_trim.add_box(0.116, 0.126, 3.92, 6.52, za + 0.08, zb - 0.08, "VM_Aluminum")
    # Row 4 Vision-Lite Section (z = 1.912..2.430) with 4 glazed lites
    g_trim.add_box(0.13, 0.21, 3.842, 6.598, 1.912, 2.02, "VM_GalvSteel")
    g_trim.add_box(0.13, 0.21, 3.842, 6.598, 2.33, 2.430, "VM_GalvSteel")
    lite_vs = [3.842, 4.53, 5.22, 5.91, 6.598]
    for i in range(4):
        va, vb = lite_vs[i], lite_vs[i + 1]
        g_trim.add_box(0.13, 0.21, va, va + 0.08, 2.024, 2.326, "VM_GalvSteel")
        g_trim.add_box(0.13, 0.21, vb - 0.08, vb, 2.024, 2.326, "VM_GalvSteel")
        g_trim.add_box(0.145, 0.195, va + 0.084, va + 0.115, 2.028, 2.322, "VM_DarkBronze")
        g_trim.add_box(0.145, 0.195, vb - 0.115, vb - 0.084, 2.028, 2.322, "VM_DarkBronze")
        g_glass.add_box(0.162, 0.178, va + 0.122, vb - 0.122, 2.040, 2.310, "VM_Glass")
    # Rubber Dock Bumpers flanking receiving bay
    for bv in (3.54, 6.90):
        g_trim.add_box(-0.14, -0.010, bv - 0.11, bv + 0.11, 0.45, 1.35, "VM_RubberBlack")
    # Level Concrete Loading Pad + Smooth Sloped Large-Animal Unloading Ramp grading cleanly to Z = 0.00 (inside manifest X!)
    g_trim.add_box(-1.60, -0.010, 3.10, 7.34, Z_GRADE, Z_FLR - 0.008, "VM_Concrete")
    g_trim.add_extrude_v([(-2.45, Z_GRADE), (-1.608, Z_GRADE), (-1.608, Z_FLR - 0.008)], 3.10, 7.34, "VM_Concrete")
    # 4 Safety-Yellow Steel Protective Bollards (with rounded domes, cleanly mounted on level apron!)
    for bu, bv in ((-0.42, 3.30), (-0.42, 7.14), (-1.40, 3.30), (-1.40, 7.14)):
        g_trim.add_cyl(bu, bv, Z_FLR, Z_FLR + 1.05, 0.082, "VM_SafetyYellow", segs=14)
        g_trim.add_cyl(bu, bv, Z_FLR + 1.055, Z_FLR + 1.09, 0.082, "VM_SafetyYellow", segs=14, r_top=0.04)
    # Protective Metal Receiving Canopy over West Door (u = -1.45..-0.01, v = 3.35..7.09, z = 3.24..3.40)
    g_trim.add_box(-1.45, -0.010, 3.35, 7.09, 3.24, 3.40, "VM_DarkBronze")
    g_trim.add_box(-1.40, -0.010, 3.40, 7.04, 3.405, 3.44, "VM_GalvSteel")
    for tv in (3.65, 6.79):
        g_trim.add_cyl_u(-1.25, -0.010, tv, 3.55, 0.024, "VM_DarkBronze", segs=10)
    add_wall_pack(g_trim, "V", U0, 3.35, 2.75, out_dir=-1)
    add_wall_pack(g_trim, "V", U0, 7.09, 2.75, out_dir=-1)

    # 5. NORTH BIO-SECURITY STAFF ENTRY VESTIBULE DOOR, SIDELIGHT, CANOPY & STOOP (u = 13.30..15.20, v = VN)
    # Dark-bronze commercial storefront frame
    g_trim.add_box(13.308, 13.37, VN - 0.24, VN - 0.06, Z_FLR + 0.008, 2.792, "VM_DarkBronze")
    g_trim.add_box(15.13, 15.192, VN - 0.24, VN - 0.06, Z_FLR + 0.008, 2.792, "VM_DarkBronze")
    g_trim.add_box(14.34, 14.40, VN - 0.24, VN - 0.06, Z_FLR + 0.008, 2.792, "VM_DarkBronze")  # Mullion between door & sidelight
    g_trim.add_box(13.374, 15.126, VN - 0.24, VN - 0.06, 2.26, 2.32, "VM_DarkBronze")          # Transom bar
    g_trim.add_box(13.374, 15.126, VN - 0.24, VN - 0.06, 2.73, 2.792, "VM_DarkBronze")         # Head frame
    # Glazed Commercial Door Leaf (u = 13.38..14.33, z = 0.16..2.25)
    g_trim.add_box(13.38, 14.33, VN - 0.19, VN - 0.12, Z_FLR + 0.012, 0.56, "VM_DarkBronze")   # Kick plate
    g_trim.add_box(13.38, 13.48, VN - 0.19, VN - 0.12, 0.565, 2.252, "VM_DarkBronze")
    g_trim.add_box(14.23, 14.33, VN - 0.19, VN - 0.12, 0.565, 2.252, "VM_DarkBronze")
    g_trim.add_box(13.485, 14.225, VN - 0.19, VN - 0.12, 2.13, 2.252, "VM_DarkBronze")
    g_glass.add_box(13.492, 14.218, VN - 0.165, VN - 0.145, 0.572, 2.122, "VM_Glass")
    # Stainless Door Pull Handle (outside & inside)
    g_trim.add_cyl(14.16, VN - 0.05, 0.96, 1.32, 0.016, "VM_Stainless", segs=10)
    g_trim.add_cyl(14.16, VN - 0.25, 0.96, 1.32, 0.016, "VM_Stainless", segs=10)
    # Full-height Sidelight Glazing (u = 14.41..15.12) & Transom Glazing (z = 2.33..2.72)
    g_trim.add_box(14.408, 15.122, VN - 0.22, VN - 0.08, Z_FLR + 0.008, 0.24, "VM_DarkBronze")
    g_glass.add_box(14.414, 15.116, VN - 0.165, VN - 0.145, 0.248, 2.252, "VM_Glass")
    g_glass.add_box(13.382, 14.332, VN - 0.165, VN - 0.145, 2.328, 2.722, "VM_Glass")
    g_glass.add_box(14.408, 15.122, VN - 0.165, VN - 0.145, 2.328, 2.722, "VM_Glass")
    # Cantilevered Metal Entry Canopy + Symmetrically Centered Concrete Stoop w/ Chamfered ADA Ramp Nose (center u=14.25!)
    g_trim.add_box(12.90, 15.60, VN + 0.010, VN + 1.50, 2.94, 3.10, "VM_DarkBronze")
    g_trim.add_box(12.96, 15.54, VN + 0.010, VN + 1.44, 3.105, 3.14, "VM_GalvSteel")
    g_trim.add_box(12.88, 15.62, VN + 0.010, VN + 1.45, Z_GRADE, Z_FLR - 0.008, "VM_Concrete")
    g_trim.add_extrude_u([(VN + 1.458, Z_GRADE), (VN + 1.98, Z_GRADE), (VN + 1.458, Z_FLR - 0.008)], 12.88, 15.62, "VM_Concrete")
    # Dark-bronze door threshold strip cleanly inset inside jambs & above sill!
    g_trim.add_box(13.375, 15.125, VN - 0.11, VN - 0.008, Z_FLR + 0.008, Z_FLR + 0.020, "VM_DarkBronze")
    # Keycard biosecurity access pedestal next to door (cleanly above limestone belt Z=1.075!)
    g_trim.add_box(15.32, 15.44, VN + 0.010, VN + 0.09, 1.12, 1.32, "VM_DarkBronze")
    g_trim.add_box(15.35, 15.41, VN + 0.094, VN + 0.104, 1.22, 1.27, "VM_LampLED")
    add_wall_pack(g_trim, "U", VN, 12.88, 2.55, out_dir=+1)
    add_wall_pack(g_trim, "U", VN, 15.62, 2.55, out_dir=+1)

    # Exterior Signage Mounting Backing Bar on North Facade Parapet (u = 12.60..21.60, v = VN+0.01..VN+0.055, z = 3.78..4.34)
    g_trim.add_box(12.60, 21.60, VN + 0.012, VN + 0.056, 3.78, 4.34, "VM_DarkBronze")

    # 6. EAST BIO-EXIT DOOR (u = U3, v = 4.55..5.90, z = Z_FLR..2.85) & CONCRETE LANDING
    g_trim.add_box(U3 - 0.24, U3 - 0.06, 4.558, 4.62, Z_FLR + 0.008, 2.842, "VM_DarkBronze")
    g_trim.add_box(U3 - 0.24, U3 - 0.06, 5.83, 5.892, Z_FLR + 0.008, 2.842, "VM_DarkBronze")
    g_trim.add_box(U3 - 0.24, U3 - 0.06, 4.624, 5.826, 2.26, 2.32, "VM_DarkBronze")
    g_trim.add_box(U3 - 0.24, U3 - 0.06, 4.624, 5.826, 2.78, 2.842, "VM_DarkBronze")
    g_trim.add_box(U3 - 0.19, U3 - 0.12, 4.63, 5.82, Z_FLR + 0.012, 1.12, "VM_GalvSteel")
    g_trim.add_box(U3 - 0.19, U3 - 0.12, 4.63, 4.76, 1.125, 2.252, "VM_GalvSteel")
    g_trim.add_box(U3 - 0.19, U3 - 0.12, 5.69, 5.82, 1.125, 2.252, "VM_GalvSteel")
    g_trim.add_box(U3 - 0.19, U3 - 0.12, 4.765, 5.685, 2.13, 2.252, "VM_GalvSteel")
    g_glass.add_box(U3 - 0.165, U3 - 0.145, 4.772, 5.678, 1.132, 2.122, "VM_Glass")
    g_glass.add_box(U3 - 0.165, U3 - 0.145, 4.632, 5.818, 2.328, 2.772, "VM_Glass")
    g_trim.add_box(U3 + 0.010, U3 + 1.45, 4.15, 6.30, Z_GRADE, Z_FLR - 0.008, "VM_Concrete")
    g_trim.add_box(U3 + 0.010, U3 + 1.10, 4.25, 6.20, 2.94, 3.08, "VM_DarkBronze")
    add_wall_pack(g_trim, "V", U3, 4.20, 2.60, out_dir=+1)

    # 7. SOUTH MECHANICAL DOUBLE STEEL SERVICE DOORS (u = 15.80..18.40, v = VS, z = Z_FLR..2.65)
    g_trim.add_box(15.808, 15.87, VS + 0.06, VS + 0.24, Z_FLR + 0.008, 2.642, "VM_DarkBronze")
    g_trim.add_box(18.33, 18.392, VS + 0.06, VS + 0.24, Z_FLR + 0.008, 2.642, "VM_DarkBronze")
    g_trim.add_box(15.874, 18.326, VS + 0.06, VS + 0.24, 2.58, 2.642, "VM_DarkBronze")
    g_trim.add_box(15.88, 17.09, VS + 0.11, VS + 0.18, Z_FLR + 0.012, 2.572, "VM_GalvSteel")
    g_trim.add_box(17.11, 18.32, VS + 0.11, VS + 0.18, Z_FLR + 0.012, 2.572, "VM_GalvSteel")
    for hu in (16.96, 17.24):
        g_trim.add_cyl(hu, VS + 0.075, 0.98, 1.24, 0.015, "VM_Stainless", segs=10)
    g_trim.add_box(15.40, 18.80, VS - 1.60, VS - 0.010, Z_GRADE, Z_FLR - 0.008, "VM_Concrete")
    g_trim.add_box(15.60, 18.60, VS - 0.04, VS + 0.02, 2.658, 2.84, "VM_Limestone")
    add_wall_pack(g_trim, "U", VS, 15.45, 2.55, out_dir=-1)
    add_wall_pack(g_trim, "U", VS, 18.75, 2.55, out_dir=-1)

    # 8. ROOFS — EXACT AERIAL-MATCHED STANDING-SEAM METAL MANSARD SKIRTS + WHITE TPO ROOF WELL!
    # Interior ceiling slab strictly inside exterior walls (Z_CLG..Z_EAVE-0.01, zero coplanar overlap with walls!)
    g_roof.add_box(U0 + WALL_T + 0.008, U3 - WALL_T - 0.008, V0 + WALL_T + 0.008, V1_W - WALL_T - 0.008,
                   Z_CLG, Z_EAVE - 0.010, "VM_WhiteRoof", {"D": "VM_CeilingGrid"})
    g_roof.add_box(U1 + WALL_T + 0.008, U2 - WALL_T - 0.008, VS + WALL_T + 0.008, V0 + WALL_T + 0.004,
                   Z_CLG, Z_EAVE - 0.010, "VM_WhiteRoof", {"D": "VM_CeilingGrid"})
    g_roof.add_box(U1 + WALL_T + 0.008, U2 - WALL_T - 0.008, V1_W - WALL_T - 0.004, VN - WALL_T - 0.008,
                   Z_CLG, Z_EAVE - 0.010, "VM_WhiteRoof", {"D": "VM_CeilingGrid"})
    # Upper white TPO roof deck cleanly ABOVE exterior wall tops (Z_EAVE+0.012..Z_ROOF), tucked inside mansards & parapets!
    g_roof.add_box(U0 + 0.42, U3 - 0.42, V0 + 0.42, V1_W - 0.42, Z_EAVE + 0.012, Z_ROOF, "VM_WhiteRoof")
    g_roof.add_box(U1 + WALL_T + 0.010, U2 - WALL_T - 0.010, VS + WALL_T + 0.010, V0 + 0.415, Z_EAVE + 0.012, Z_ROOF, "VM_WhiteRoof")
    g_roof.add_box(U1 + WALL_T + 0.010, U2 - WALL_T - 0.010, V1_W - 0.415, VN - WALL_T - 0.010, Z_EAVE + 0.012, Z_ROOF, "VM_WhiteRoof")

    # Sloped Standing-Seam Silver-Grey Metal Hipped Mansard Skirt on WEST WING (skip inner hub edge i=1!)
    w_outer = [(U0 - 0.36, V0 - 0.36), (U1 - 0.01, V0 - 0.36), (U1 - 0.01, V1_W + 0.36), (U0 - 0.36, V1_W + 0.36)]
    w_inner = [(U0 + 0.90, V0 + 0.90), (U1 - 0.01, V0 + 0.90), (U1 - 0.01, V1_W - 0.90), (U0 + 0.90, V1_W - 0.90)]
    g_roof.add_frustum_shell(w_outer, w_inner, Z_EAVE + 0.006, Z_PAR_EW, "VM_StandingSeam", "VM_DarkBronze", skip_edges={1})
    # Mansard top ridge cap flashing (West Wing: W, S, N edges)
    g_roof.add_box(U0 + 0.86, U0 + 0.98, V0 + 0.86, V1_W - 0.86, Z_PAR_EW + 0.004, Z_PAR_EW + 0.065, "VM_DarkBronze")
    g_roof.add_box(U0 + 0.985, U1 - 0.01, V0 + 0.86, V0 + 0.98, Z_PAR_EW + 0.004, Z_PAR_EW + 0.065, "VM_DarkBronze")
    g_roof.add_box(U0 + 0.985, U1 - 0.01, V1_W - 0.98, V1_W - 0.86, Z_PAR_EW + 0.004, Z_PAR_EW + 0.065, "VM_DarkBronze")

    # Sloped Standing-Seam Silver-Grey Metal Hipped Mansard Skirt on EAST WING (skip inner hub edge i=3!)
    e_outer = [(U2 + 0.01, V0 - 0.36), (U3 + 0.36, V0 - 0.36), (U3 + 0.36, V1_E + 0.36), (U2 + 0.01, V1_E + 0.36)]
    e_inner = [(U2 + 0.01, V0 + 0.90), (U3 - 0.90, V0 + 0.90), (U3 - 0.90, V1_E - 0.90), (U2 + 0.01, V1_E - 0.90)]
    g_roof.add_frustum_shell(e_outer, e_inner, Z_EAVE + 0.006, Z_PAR_EW, "VM_StandingSeam", "VM_DarkBronze", skip_edges={3})
    # Mansard top ridge cap flashing (East Wing: E, S, N edges)
    g_roof.add_box(U3 - 0.98, U3 - 0.86, V0 + 0.86, V1_E - 0.86, Z_PAR_EW + 0.004, Z_PAR_EW + 0.065, "VM_DarkBronze")
    g_roof.add_box(U2 + 0.01, U3 - 0.985, V0 + 0.86, V0 + 0.98, Z_PAR_EW + 0.004, Z_PAR_EW + 0.065, "VM_DarkBronze")
    g_roof.add_box(U2 + 0.01, U3 - 0.985, V1_E - 0.98, V1_E - 0.86, Z_PAR_EW + 0.004, Z_PAR_EW + 0.065, "VM_DarkBronze")

    # Watertight Dark-Bronze Triangular Mansard End-Cap Counter-Flashing at ALL 4 Re-Entrant Junctions (25-32mm tucked beneath VM_StandingSeam -> 0 SAT!)
    g_roof.add_extrude_u([(V1_W - 0.888, Z_EAVE + 0.025), (V1_W + 0.295, Z_EAVE + 0.025), (V1_W - 0.888, Z_PAR_EW - 0.050)],
                         U1 - 0.032, U1 - 0.012, "VM_DarkBronze")
    g_roof.add_extrude_u([(V0 - 0.295, Z_EAVE + 0.025), (V0 + 0.888, Z_EAVE + 0.025), (V0 + 0.888, Z_PAR_EW - 0.050)],
                         U1 - 0.032, U1 - 0.012, "VM_DarkBronze")
    g_roof.add_extrude_u([(V1_E - 0.888, Z_EAVE + 0.025), (V1_E + 0.295, Z_EAVE + 0.025), (V1_E - 0.888, Z_PAR_EW - 0.050)],
                         U2 + 0.012, U2 + 0.032, "VM_DarkBronze")
    g_roof.add_extrude_u([(V0 - 0.295, Z_EAVE + 0.025), (V0 + 0.888, Z_EAVE + 0.025), (V0 + 0.888, Z_PAR_EW - 0.050)],
                         U2 + 0.012, U2 + 0.032, "VM_DarkBronze")

    # Continuous Dark-Bronze Metal Parapet Coping Caps on North & South Flat Projections (flashing ALL the way to mansard!)
    g_roof.add_box(U1 - 0.04, U2 + 0.04, VN - 0.38, VN + 0.04, Z_PAR_NS + 0.006, Z_PAR_NS + 0.068, "VM_DarkBronze")
    g_roof.add_box(U1 - 0.004, U1 + 0.38, V1_W - WALL_T - 0.02, VN - 0.385, Z_PAR_NS + 0.006, Z_PAR_NS + 0.068, "VM_DarkBronze")
    g_roof.add_box(U2 - 0.38, U2 + 0.004, V1_E - WALL_T - 0.02, VN - 0.385, Z_PAR_NS + 0.006, Z_PAR_NS + 0.068, "VM_DarkBronze")

    g_roof.add_box(U1 - 0.04, U2 + 0.04, VS - 0.04, VS + 0.38, Z_PAR_NS + 0.006, Z_PAR_NS + 0.068, "VM_DarkBronze")
    g_roof.add_box(U1 - 0.004, U1 + 0.38, VS + 0.385, V0 + WALL_T + 0.02, Z_PAR_NS + 0.006, Z_PAR_NS + 0.068, "VM_DarkBronze")
    g_roof.add_box(U2 - 0.38, U2 + 0.004, VS + 0.385, V0 + WALL_T + 0.02, Z_PAR_NS + 0.006, Z_PAR_NS + 0.068, "VM_DarkBronze")

    # Galvanized Downspouts at re-entrant corners (clear of limestone water-table belt!)
    for du, dv in ((U1 - 0.13, V1_W + 0.13), (U2 + 0.13, V1_E + 0.13), (U1 - 0.13, V0 - 0.13), (U2 + 0.13, V0 - 0.13)):
        g_trim.add_box(du - 0.042, du + 0.042, dv - 0.042, dv + 0.042, Z_GRADE + 0.02, Z_EAVE - 0.01, "VM_DarkBronze")

    # 9. ROOFTOP NEGATIVE-PRESSURE HEPA / HVAC EQUIPMENT CLUSTERS & LONGITUDINAL DUCT CHASE (Matches Aerial!)
    # (a) Primary Central HEPA / AHU Equipment Cluster above South-Center Mechanical Junction (u = 14.5..19.2, v = 0.2..5.4)
    # Main insulated steel roof curb + AHU-1 Cabinet
    g_roof.add_box(15.20, 18.40, 2.80, 5.20, Z_ROOF + 0.008, Z_ROOF + 0.24, "VM_Concrete")
    g_roof.add_box(15.32, 18.28, 2.92, 5.08, Z_ROOF + 0.248, Z_ROOF + 1.48, "VM_HVACBody")
    g_roof.add_box(15.26, 18.34, 2.86, 5.14, Z_ROOF + 1.485, Z_ROOF + 1.56, "VM_GalvSteel")
    # Intake louver grille on AHU-1 North face (clear of West duct transition flange!)
    g_roof.add_box(15.80, 17.80, 5.09, 5.14, Z_ROOF + 0.42, Z_ROOF + 1.24, "VM_HVACDark")
    # Twin High-Plume Laboratory Bio-Containment Exhaust Stacks on AHU-1 (rising to Z = 5.95 m!)
    for su in (16.15, 17.45):
        g_roof.add_cyl(su, 4.00, Z_ROOF + 1.565, Z_ROOF + 2.38, 0.34, "VM_GalvSteel", segs=18)
        g_roof.add_cyl(su, 4.00, Z_ROOF + 2.385, Z_ROOF + 2.52, 0.38, "VM_DarkBronze", segs=18, r_top=0.28)
    # Companion HEPA Bag-In/Bag-Out Filtration Unit on South Mechanical Roof (u = 15.4..18.6, v = -4.2..-1.4)
    g_roof.add_box(15.50, 18.50, -4.10, -1.50, Z_ROOF + 0.008, Z_ROOF + 0.22, "VM_Concrete")
    g_roof.add_box(15.62, 18.38, -3.98, -1.62, Z_ROOF + 0.228, Z_ROOF + 1.28, "VM_HVACBody")
    g_roof.add_box(15.56, 18.44, -4.04, -1.56, Z_ROOF + 1.285, Z_ROOF + 1.35, "VM_GalvSteel")
    for fu in (16.40, 17.60):
        g_roof.add_cyl(fu, -2.80, Z_ROOF + 1.355, Z_ROOF + 1.62, 0.44, "VM_HVACDark", segs=16)
    # Insulated Duct Trunk Bridge linking South HEPA Unit to Central AHU-1 w/ bolted sheet-metal transition collars!
    g_roof.add_box(16.45, 17.55, -1.52, 2.82, Z_ROOF + 0.48, Z_ROOF + 1.12, "VM_GalvSteel")
    g_roof.add_box(16.38, 17.62, -1.612, -1.528, Z_ROOF + 0.42, Z_ROOF + 1.18, "VM_DarkBronze")
    g_roof.add_box(16.38, 17.62,  2.828,  2.912, Z_ROOF + 0.42, Z_ROOF + 1.18, "VM_DarkBronze")
    for pv in (-0.60, 0.80, 2.00):
        g_roof.add_box(16.40, 17.60, pv - 0.12, pv + 0.12, Z_ROOF + 0.008, Z_ROOF + 0.472, "VM_Concrete")

    # (b) Secondary East Stall-Ward Exhaust & Energy-Recovery Unit (aligned on v = 3.00..5.00 centerline!)
    g_roof.add_box(29.80, 32.60, 3.00, 5.00, Z_ROOF + 0.008, Z_ROOF + 0.22, "VM_Concrete")
    g_roof.add_box(29.92, 32.48, 3.12, 4.88, Z_ROOF + 0.228, Z_ROOF + 1.24, "VM_HVACBody")
    g_roof.add_box(29.86, 32.54, 3.06, 4.94, Z_ROOF + 1.245, Z_ROOF + 1.31, "VM_GalvSteel")
    g_roof.add_cyl(31.20, 4.00, Z_ROOF + 1.315, Z_ROOF + 1.98, 0.30, "VM_GalvSteel", segs=16)
    g_roof.add_cyl(31.20, 4.00, Z_ROOF + 1.985, Z_ROOF + 2.10, 0.34, "VM_DarkBronze", segs=16, r_top=0.25)

    # (c) Longitudinal Galvanized Rooftop Supply/Exhaust Duct Chase (aligned on v = 3.65..4.35 -> connects DIRECTLY into AHU-1 & East ERV!)
    g_roof.add_box(3.60, 15.22, 3.65, 4.35, Z_ROOF + 0.36, Z_ROOF + 0.90, "VM_GalvSteel")
    g_roof.add_box(15.228, 15.312, 3.57, 4.43, Z_ROOF + 0.30, Z_ROOF + 0.96, "VM_DarkBronze")   # Bolted transition flange into AHU-1 West!
    g_roof.add_box(18.38, 29.82, 3.65, 4.35, Z_ROOF + 0.36, Z_ROOF + 0.90, "VM_GalvSteel")
    g_roof.add_box(18.288, 18.372, 3.57, 4.43, Z_ROOF + 0.30, Z_ROOF + 0.96, "VM_DarkBronze")   # Bolted transition flange into AHU-1 East!
    g_roof.add_box(29.828, 29.912, 3.57, 4.43, Z_ROOF + 0.30, Z_ROOF + 0.96, "VM_DarkBronze")   # Bolted transition flange into East ERV!
    for du in (4.80, 8.20, 11.60, 21.40, 24.80, 27.80):
        g_roof.add_box(du - 0.14, du + 0.14, 3.59, 4.41, Z_ROOF + 0.008, Z_ROOF + 0.352, "VM_Concrete")
    # Individual Stall Exhaust Branch Curbs (8 stalls -> 4 pairs along East wing roof!)
    for uc in en_centers:
        for bv in (2.25, 7.65):
            g_roof.add_box(uc - 0.28, uc + 0.28, bv - 0.28, bv + 0.28, Z_ROOF + 0.008, Z_ROOF + 0.36, "VM_GalvSteel")
            g_roof.add_cyl(uc, bv, Z_ROOF + 0.368, Z_ROOF + 0.62, 0.22, "VM_HVACDark", segs=12)

    # (d) Roof Access Hatch (above Mechanical Room, u = 13.0..14.1, v = -5.8..-4.7) + Roof Drains
    g_roof.add_box(13.00, 14.10, -5.80, -4.70, Z_ROOF + 0.008, Z_ROOF + 0.34, "VM_GalvSteel")
    g_roof.add_box(12.94, 14.16, -5.86, -4.64, Z_ROOF + 0.346, Z_ROOF + 0.42, "VM_DarkBronze")
    for ru, rv in ((6.00, 2.20), (6.00, 8.20), (26.00, 2.20), (26.00, 8.20), (17.00, 9.80)):
        g_roof.add_cyl(ru, rv, Z_ROOF + 0.006, Z_ROOF + 0.055, 0.14, "VM_HVACDark", segs=12)

# ==============================================================================
# 6. COMPLETE BIO-CONTAINMENT INTERIOR (8 STALLS, TREATMENT, AUTOCLAVE, AIRLOCK,
#    ADA RESTROOM, 24/7 MONITORING OFFICE & NEGATIVE-PRESSURE HEPA PLANT)
# ==============================================================================
def add_door_frame_and_leaf(g_int: MeshGroup, g_glass: MeshGroup, axis: str, fixed: float, t: float,
                            s0: float, s1: float, z0: float, z1: float, leaf_mat: str = "VM_Aluminum",
                            has_vision: bool = True, open_angle: bool = False):
    """Interior hollow-metal biosecurity door frame + flush leaf (optionally glazed vision lite)."""
    gap = 0.008; fr = 0.055
    def bx(sa, sb, d0, d1, za, zb, mat, grp=g_int):
        if axis == "U": grp.add_box(sa, sb, fixed + d0, fixed + d1, za, zb, mat)
        else:           grp.add_box(fixed + d0, fixed + d1, sa, sb, za, zb, mat)
    # Hollow-metal perimeter frame
    bx(s0 + gap, s0 + gap + fr, 0.01, t - 0.01, z0 + gap, z1 - gap, "VM_DarkBronze")
    bx(s1 - gap - fr, s1 - gap, 0.01, t - 0.01, z0 + gap, z1 - gap, "VM_DarkBronze")
    bx(s0 + gap + fr + 0.004, s1 - gap - fr - 0.004, 0.01, t - 0.01, z1 - gap - fr, z1 - gap, "VM_DarkBronze")
    # Closed flush door leaf (or slightly ajar if open_angle)
    la, lb = s0 + gap + fr + 0.008, s1 - gap - fr - 0.008
    lz0, lz1 = z0 + 0.015, z1 - gap - fr - 0.008
    if open_angle:
        # Hinged ajar 90 degrees into room (clean rectangular leaf perpendicular to wall, clear of tile floor!)
        lw = lb - la
        if axis == "U":
            g_int.add_box(la, la + 0.052, fixed + t + 0.015, fixed + t + 0.015 + lw, z0 + 0.034, lz1, leaf_mat)
            g_int.add_cyl(la + 0.068, fixed + t + lw - 0.14, 1.02, 1.18, 0.014, "VM_Chrome", segs=10)
        else:
            g_int.add_box(fixed + t + 0.015, fixed + t + 0.015 + lw, la, la + 0.052, z0 + 0.034, lz1, leaf_mat)
        return
    if has_vision:
        # Door leaf with upper observation vision lite
        bx(la, lb, 0.045, 0.095, lz0, 1.48, leaf_mat)
        bx(la, la + 0.16, 0.045, 0.095, 1.485, lz1, leaf_mat)
        bx(lb - 0.16, lb, 0.045, 0.095, 1.485, lz1, leaf_mat)
        bx(la + 0.165, lb - 0.165, 0.045, 0.095, lz1 - 0.16, lz1, leaf_mat)
        bx(la + 0.172, lb - 0.172, 0.062, 0.078, 1.492, lz1 - 0.168, "VM_Glass", grp=g_glass)
    else:
        bx(la, lb, 0.045, 0.095, lz0, lz1, leaf_mat)
    # Lever handle both sides
    if axis == "U":
        g_int.add_box(lb - 0.16, lb - 0.06, fixed - 0.025, fixed + 0.04, 1.04, 1.07, "VM_Chrome")
        g_int.add_box(lb - 0.16, lb - 0.06, fixed + 0.10, fixed + 0.165, 1.04, 1.07, "VM_Chrome")
    else:
        g_int.add_box(fixed - 0.025, fixed + 0.04, lb - 0.16, lb - 0.06, 1.04, 1.07, "VM_Chrome")
        g_int.add_box(fixed + 0.10, fixed + 0.165, lb - 0.16, lb - 0.06, 1.04, 1.07, "VM_Chrome")

def add_stall_corridor_assembly(g_int: MeshGroup, g_furn: MeshGroup, g_glass: MeshGroup,
                                ua: float, ub: float, v_wall: float, is_north_bank: bool):
    """Build 12x12 ft isolation stall corridor observation window + sliding protocol door + footbath mat."""
    # Observation viewing window (ua+0.42..ua+1.42, z=1.35..2.25) in brushed stainless frame
    w0, w1 = ua + 0.42, ua + 1.42
    d0, d1 = (v_wall, v_wall + INT_T)
    gap = 0.008; fr = 0.045
    g_int.add_box(w0 + gap, w0 + gap + fr, d0 + 0.01, d1 - 0.01, 1.35 + gap, 2.25 - gap, "VM_Aluminum")
    g_int.add_box(w1 - gap - fr, w1 - gap, d0 + 0.01, d1 - 0.01, 1.35 + gap, 2.25 - gap, "VM_Aluminum")
    g_int.add_box(w0 + gap + fr + 0.004, w1 - gap - fr - 0.004, d0 + 0.01, d1 - 0.01, 1.35 + gap, 1.35 + gap + fr, "VM_Aluminum")
    g_int.add_box(w0 + gap + fr + 0.004, w1 - gap - fr - 0.004, d0 + 0.01, d1 - 0.01, 2.25 - gap - fr, 2.25 - gap, "VM_Aluminum")
    g_glass.add_box(w0 + gap + fr + 0.008, w1 - gap - fr - 0.008, d0 + 0.060, d0 + 0.080, 1.35 + gap + fr + 0.008, 2.25 - gap - fr - 0.008, "VM_Glass")

    # Heavy Framed Sliding Bio-Containment Stall Door (ua+1.82..ua+3.14, z=Z_FLR..2.45)
    # Matching 2005 photo aesthetic: cream steel frame + charcoal rubber/HDPE lower kickboard + upper glazed lite!
    ds0, ds1 = ua + 1.82, ua + 3.14
    # Door jamb frame inside CMU opening
    g_int.add_box(ds0 + gap, ds0 + gap + fr, d0 + 0.01, d1 - 0.01, Z_FLR + gap, 2.45 - gap, "VM_Aluminum")
    g_int.add_box(ds1 - gap - fr, ds1 - gap, d0 + 0.01, d1 - 0.01, Z_FLR + gap, 2.45 - gap, "VM_Aluminum")
    g_int.add_box(ds0 + gap + fr + 0.004, ds1 - gap - fr - 0.004, d0 + 0.01, d1 - 0.01, 2.45 - gap - fr, 2.45 - gap, "VM_Aluminum")
    # Overhead galvanized sliding door track on corridor face
    cor_out = -1 if is_north_bank else +1
    tr_v0, tr_v1 = (d0 - 0.085, d0 - 0.012) if is_north_bank else (d1 + 0.012, d1 + 0.085)
    g_furn.add_box(ds0 - 0.15, ds1 + 0.45, tr_v0, tr_v1, 2.46, 2.54, "VM_GalvSteel")
    # Sliding door leaf: lower dark charcoal kickboard + cream-steel mid/upper rails + upper vision lite
    la, lb = ds0 + 0.065, ds1 - 0.065
    g_furn.add_box(la, lb, d0 + 0.042, d0 + 0.098, Z_FLR + 0.02, 1.34, "VM_StallMat")
    g_furn.add_box(la, lb, d0 + 0.036, d0 + 0.104, 1.345, 1.44, "VM_CreamSteel")
    g_furn.add_box(la, la + 0.12, d0 + 0.042, d0 + 0.098, 1.445, 2.38, "VM_CreamSteel")
    g_furn.add_box(lb - 0.12, lb, d0 + 0.042, d0 + 0.098, 1.445, 2.38, "VM_CreamSteel")
    g_furn.add_box(la + 0.125, lb - 0.125, d0 + 0.042, d0 + 0.098, 2.26, 2.38, "VM_CreamSteel")
    g_glass.add_box(la + 0.132, lb - 0.132, d0 + 0.062, d0 + 0.078, 1.452, 2.252, "VM_Glass")
    # Vertical steel pull handle
    hv = d0 - 0.035 if is_north_bank else d1 + 0.035
    g_furn.add_cyl(la + 0.12, hv, 1.05, 1.38, 0.015, "VM_Stainless", segs=10)
    # Biosecurity Protocol Notice Clipboard / Placard mounted on corridor masonry pier between window & door!
    pu = 0.5 * (w1 + ds0)
    pv_b0, pv_b1 = (d0 - 0.032, d0 - 0.010) if is_north_bank else (d1 + 0.010, d1 + 0.032)
    pv_q = (d0 - 0.042) if is_north_bank else (d1 + 0.042)
    g_furn.add_box(pu - 0.14, pu + 0.14, pv_b0, pv_b1, 1.32, 1.72, "VM_DarkBronze")
    g_furn.add_quad_uv("U", pv_q, cor_out, pu - 0.125, pu + 0.125, 1.34, 1.70, "VM_ProtocolCard")

    # Yellow-bordered Disinfectant Biosecurity Footbath Mat right outside stall door in corridor!
    fb_u0, fb_u1 = ds0 + 0.14, ds1 - 0.14
    fb_v0, fb_v1 = (d0 - 0.72, d0 - 0.06) if is_north_bank else (d1 + 0.06, d1 + 0.72)
    g_furn.add_box(fb_u0, fb_u1, fb_v0, fb_v1, Z_FLR + 0.008, Z_FLR + 0.032, "VM_SafetyYellow")
    g_furn.add_box(fb_u0 + 0.05, fb_u1 - 0.05, fb_v0 + 0.05, fb_v1 - 0.05, Z_FLR + 0.034, Z_FLR + 0.046, "VM_Footbath")

def build_interior(g_int: MeshGroup, g_furn: MeshGroup, g_glass: MeshGroup):
    # ==================================================================
    # 1. INTERIOR SANITARY CMU PARTITIONS (ZERO EXPOSED EXTERIOR BRICK!)
    # ==================================================================
    # East Stall Ward Corridor Walls (u = U2..U3-WALL_T) with 4 viewing windows + 4 stall doors each side!
    n_ops, s_ops = [], []
    for i in range(4):
        ua = STALL_US[i]
        for lst in (n_ops, s_ops):
            lst.append((ua + 0.42, ua + 1.42, 1.35, 2.25))      # Observation viewing window
            lst.append((ua + 1.82, ua + 3.14, Z_FLR, 2.45))     # Sliding bio-containment stall door

    # North Corridor Wall: Central Hub (u = U1..U2) + East Stall Ward (u = U2..U3-WALL_T)
    n_hub_ops = [
        (13.60, 14.80, Z_FLR, 2.30),  # Staff Airlock -> Corridor door
        (16.95, 18.00, Z_FLR, 2.30),  # ADA Restroom / Shower hinged door
        (19.95, 20.95, Z_FLR, 2.30),  # Clinician 24/7 Monitoring Office door
    ]
    g_int.add_wall_openings("U", V_COR_N, INT_T, U1 + 0.15, U3 - WALL_T - 0.01, Z_FLR, Z_CLG - 0.006,
                            n_hub_ops + n_ops, "VM_IntCMU")
    # South Corridor Wall: Central Hub (u = U1..U2) + East Stall Ward (u = U2..U3-WALL_T)
    s_hub_ops = [
        (16.50, 17.70, Z_FLR, 2.35),  # Mechanical HEPA Plant service door
    ]
    g_int.add_wall_openings("U", V_COR_S - INT_T, INT_T, U1 + 0.15, U3 - WALL_T - 0.01, Z_FLR, Z_CLG - 0.006,
                            s_hub_ops + s_ops, "VM_IntCMU")

    # West Wing Corridor Walls (wider receiving alley v = 3.65..6.80!)
    g_int.add_wall_openings("U", 6.80, INT_T, U0 + WALL_T + 0.01, U1, Z_FLR, Z_CLG - 0.006,
                            [(2.60, 4.45, Z_FLR, 2.55), (8.90, 10.10, Z_FLR, 2.35)], "VM_IntCMU")
    g_int.add_wall_openings("U", 3.51, INT_T, U0 + WALL_T + 0.01, U1, Z_FLR, Z_CLG - 0.006,
                            [(4.80, 6.40, Z_FLR, 2.45), (8.60, 9.70, Z_FLR, 2.35)], "VM_IntCMU")
    # Return jambs bridging West Receiving Alley width (v=3.51..3.98 & 6.47..6.94) at u = U1..U1+0.14
    g_int.add_box(U1 + 0.006, U1 + 0.146, 3.51, V_COR_S, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")
    g_int.add_box(U1 + 0.006, U1 + 0.146, V_COR_N, 6.94, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")

    # Cross Partitions — East Wing Stall Dividers (3 internal dividers each bank + boundary at U2)
    for idx, su in enumerate(STALL_US[:-1]):
        if idx == 0:
            # West boundary of Stalls 1 & 5 separating from North Office & South Mechanical!
            g_int.add_box(su - INT_T, su - 0.006, V0 + WALL_T + 0.006, V_COR_S - INT_T - 0.006, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")
            g_int.add_box(su - INT_T, su - 0.006, V_COR_N + INT_T + 0.006, V1_E - WALL_T - 0.006, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")
        else:
            g_int.add_box(su - 0.07, su + 0.07, V0 + WALL_T + 0.006, V_COR_S - INT_T - 0.006, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")
            g_int.add_box(su - 0.07, su + 0.07, V_COR_N + INT_T + 0.006, V1_E - WALL_T - 0.006, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")

    # Cross Partitions — West Wing Rooms
    # Treatment (u=0.34..7.36) / Sterilization (u=7.50..11.87)
    g_int.add_wall_openings("V", 7.36, INT_T, 6.946, V1_W - WALL_T - 0.006, Z_FLR, Z_CLG - 0.006,
                            [(7.60, 8.60, Z_FLR, 2.30)], "VM_IntCMU")
    # West wall of North Staff Airlock (closes u = U1..U1+0.14, v = 6.946..V1_W-WALL_T)
    g_int.add_box(U1 + 0.006, U1 + 0.146, 6.946, V1_W - WALL_T - 0.006, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")
    # Feed Storage (u=0.34..6.80) / Biosecurity Laundry (u=6.94..11.87)
    g_int.add_box(6.80, 6.94, V0 + WALL_T + 0.006, 3.504, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")
    # West wall of South Mechanical Room (closes u = U1..U1+0.14, v = V0+WALL_T..3.504)
    g_int.add_box(U1 + 0.006, U1 + 0.146, V0 + WALL_T + 0.006, 3.504, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")

    # Cross Partitions — North Wing (Airlock | Shower & ADA Restroom | Clinician 24/7 Office)
    g_int.add_box(16.16, 16.30, V_COR_N + INT_T + 0.006, VN - WALL_T - 0.006, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")
    g_int.add_box(18.90, 19.04, V_COR_N + INT_T + 0.006, VN - WALL_T - 0.006, Z_FLR, Z_CLG - 0.006, "VM_IntCMU")

    # Interior Doors for Support Rooms + Hollow-Metal Cased Frames on ALL West-Wing Openings!
    add_door_frame_and_leaf(g_int, g_glass, "U", V_COR_N, INT_T, 13.60, 14.80, Z_FLR, 2.30, "VM_Aluminum", has_vision=True)
    add_door_frame_and_leaf(g_int, g_glass, "U", V_COR_N, INT_T, 16.95, 18.00, Z_FLR, 2.30, "VM_WoodOak", has_vision=False, open_angle=True)
    add_door_frame_and_leaf(g_int, g_glass, "U", V_COR_N, INT_T, 19.95, 20.95, Z_FLR, 2.30, "VM_WoodOak", has_vision=True)
    add_door_frame_and_leaf(g_int, g_glass, "U", V_COR_S - INT_T, INT_T, 16.50, 17.70, Z_FLR, 2.35, "VM_GalvSteel", has_vision=True)
    add_door_frame_and_leaf(g_int, g_glass, "U", 6.80, INT_T, 8.90, 10.10, Z_FLR, 2.35, "VM_Aluminum", has_vision=True)
    add_door_frame_and_leaf(g_int, g_glass, "U", 3.51, INT_T, 8.60, 9.70, Z_FLR, 2.35, "VM_Aluminum", has_vision=True)

    def add_cased_frame(axis: str, fixed: float, t: float, s0: float, s1: float, z0: float, z1: float):
        gap = 0.008; fr = 0.055
        if axis == "U":
            g_int.add_box(s0 + gap, s0 + gap + fr, fixed - 0.010, fixed + t + 0.010, z0 + gap, z1 - gap, "VM_DarkBronze")
            g_int.add_box(s1 - gap - fr, s1 - gap, fixed - 0.010, fixed + t + 0.010, z0 + gap, z1 - gap, "VM_DarkBronze")
            g_int.add_box(s0 + gap + fr + 0.004, s1 - gap - fr - 0.004, fixed - 0.010, fixed + t + 0.010, z1 - gap - fr, z1 - gap, "VM_DarkBronze")
        else:
            g_int.add_box(fixed - 0.010, fixed + t + 0.010, s0 + gap, s0 + gap + fr, z0 + gap, z1 - gap, "VM_DarkBronze")
            g_int.add_box(fixed - 0.010, fixed + t + 0.010, s1 - gap - fr, s1 - gap, z0 + gap, z1 - gap, "VM_DarkBronze")
            g_int.add_box(fixed - 0.010, fixed + t + 0.010, s0 + gap + fr + 0.004, s1 - gap - fr - 0.004, z1 - gap - fr, z1 - gap, "VM_DarkBronze")

    # Frame ALL 3 previously uncased West-wing doorways (Treatment corridor, Treatment->Sterilization, Feed Storage corridor!)
    add_cased_frame("U", 6.80, INT_T, 2.60, 4.45, Z_FLR, 2.55)
    add_cased_frame("V", 7.36, INT_T, 7.60, 8.60, Z_FLR, 2.30)
    add_cased_frame("U", 3.51, INT_T, 4.80, 6.40, Z_FLR, 2.45)

    def add_hollow_basin(u0, u1, v0, v1, z0, z1, wt, outer_mat, fill_mat=None, fill_z=None):
        """True hollowed stainless waterer bowl or grain feed trough with recessed cavity!"""
        bot_h = max(0.05, (z1 - z0) * 0.35)
        g_furn.add_box(u0, u1, v0, v1, z0, z0 + bot_h, outer_mat)
        g_furn.add_box(u0, u0 + wt, v0, v1, z0 + bot_h + 0.004, z1, outer_mat)
        g_furn.add_box(u1 - wt, u1, v0, v1, z0 + bot_h + 0.004, z1, outer_mat)
        g_furn.add_box(u0 + wt + 0.003, u1 - wt - 0.003, v0, v0 + wt, z0 + bot_h + 0.004, z1, outer_mat)
        g_furn.add_box(u0 + wt + 0.003, u1 - wt - 0.003, v1 - wt, v1, z0 + bot_h + 0.004, z1, outer_mat)
        if fill_mat and fill_z is not None:
            g_furn.add_box(u0 + wt + 0.008, u1 - wt - 0.008, v0 + wt + 0.008, v1 - wt - 0.008,
                           z0 + bot_h + 0.008, fill_z, fill_mat)

    # ==================================================================
    # 2. EIGHT 12x12 FT NEGATIVE-PRESSURE ISOLATION STALLS (EAST WING)
    # ==================================================================
    for i in range(4):
        ua, ub = STALL_US[i], STALL_US[i + 1]
        in_ua = ua + (0.01 if i == 0 else 0.08)
        in_ub = ub - (0.01 if i == 3 else 0.08)
        uc = 0.5 * (in_ua + in_ub)

        # Corridor doors, viewing windows, protocol placards & footbaths for North & South stalls
        add_stall_corridor_assembly(g_int, g_furn, g_glass, ua, ub, V_COR_N, is_north_bank=True)
        add_stall_corridor_assembly(g_int, g_furn, g_glass, ua, ub, V_COR_S - INT_T, is_north_bank=False)

        # --- NORTH BANK: EQUINE ISOLATION STALLS 1..4 (v = 6.61..10.11) ---
        va, vb = V_COR_N + INT_T + 0.02, V1_E - WALL_T - 0.02
        vc = 0.5 * (va + vb)
        # Cushioned black rubber stall floor mat + central stainless floor drain
        g_furn.add_box(in_ua + 0.04, in_ub - 0.04, va + 0.04, vb - 0.04, Z_FLR + 0.008, Z_FLR + 0.032, "VM_StallMat")
        g_furn.add_cyl(uc, vc, Z_FLR + 0.034, Z_FLR + 0.042, 0.12, "VM_Stainless", segs=12)
        # Heavy rubber wall kickboards (Z = 0.19..1.28) on 3 sides (below clerestory window Z=2.15!)
        g_furn.add_box(in_ua + 0.02, in_ub - 0.02, vb - 0.032, vb - 0.008, Z_FLR + 0.04, 1.28, "VM_StallMat")
        g_furn.add_box(in_ua + 0.008, in_ua + 0.032, va + 0.04, vb - 0.04, Z_FLR + 0.04, 1.28, "VM_StallMat")
        g_furn.add_box(in_ub - 0.032, in_ub - 0.008, va + 0.04, vb - 0.04, Z_FLR + 0.04, 1.28, "VM_StallMat")
        # Hollowed stainless automatic corner waterer (with recessed basin, water fill & valve nozzle) + supply pipe
        add_hollow_basin(in_ua + 0.06, in_ua + 0.44, vb - 0.44, vb - 0.06, 0.92, 1.18, 0.036, "VM_Stainless",
                         fill_mat="VM_MedicalBlue", fill_z=1.10)
        g_furn.add_cyl(in_ua + 0.25, vb - 0.12, 1.19, 2.20, 0.018, "VM_Chrome", segs=10)
        g_furn.add_cyl(in_ua + 0.25, vb - 0.18, 1.12, 1.19, 0.012, "VM_Chrome", segs=8)
        # Wall-mounted 2-sided slatted corner hay feeder rack stocked with fibrous golden hay + HOLLOW stainless feed trough!
        g_furn.add_box(in_ub - 0.62, in_ub - 0.08, vb - 0.54, vb - 0.06, 1.30, 1.84, "VM_HayGold")
        for hu in np.linspace(in_ub - 0.62, in_ub - 0.10, 6):
            g_furn.add_cyl(float(hu), vb - 0.57, 1.27, 1.88, 0.012, "VM_CreamSteel", segs=8)
        for hv in np.linspace(vb - 0.55, vb - 0.09, 5):
            g_furn.add_cyl(in_ub - 0.65, float(hv), 1.27, 1.88, 0.012, "VM_CreamSteel", segs=8)
        g_furn.add_cyl_u(in_ub - 0.65, in_ub - 0.06, vb - 0.57, 1.88, 0.016, "VM_CreamSteel", segs=8)
        g_furn.add_cyl_v(in_ub - 0.65, vb - 0.57, vb - 0.06, 1.88, 0.016, "VM_CreamSteel", segs=8)
        g_furn.add_cyl_u(in_ub - 0.65, in_ub - 0.06, vb - 0.57, 1.27, 0.016, "VM_CreamSteel", segs=8)
        g_furn.add_cyl_v(in_ub - 0.65, vb - 0.57, vb - 0.06, 1.27, 0.016, "VM_CreamSteel", segs=8)
        add_hollow_basin(in_ub - 0.66, in_ub - 0.08, vb - 0.54, vb - 0.06, 0.88, 1.18, 0.036, "VM_Stainless",
                         fill_mat="VM_HayGold", fill_z=1.08)
        # Equine stainless cross-tie ring plate + ring on north wall
        g_furn.add_box(uc - 0.06, uc + 0.06, vb - 0.036, vb - 0.012, 1.48, 1.60, "VM_Stainless")
        g_furn.add_cyl(uc, vb - 0.052, 1.50, 1.56, 0.022, "VM_Chrome", segs=10)
        # High negative-pressure HEPA exhaust duct hood on side wall + ceiling/upper-wall slatted HEPA exhaust grille!
        g_furn.add_box(in_ua + 0.02, in_ua + 0.28, vc - 0.35, vc + 0.35, 2.85, 3.35, "VM_GalvSteel")
        g_furn.add_box(in_ua + 0.285, in_ua + 0.305, vc - 0.28, vc + 0.28, 2.92, 3.28, "VM_HVACDark")
        # Visible upper-wall stainless HEPA exhaust grille (clear of clerestory u=uc±0.75!) + ceiling HEPA grille
        g_furn.add_box(in_ub - 0.66, in_ub - 0.14, vb - 0.045, vb - 0.012, 2.65, 3.05, "VM_Aluminum")
        for gz in (2.71, 2.79, 2.87, 2.95):
            g_furn.add_box(in_ub - 0.60, in_ub - 0.20, vb - 0.056, vb - 0.048, gz, gz + 0.024, "VM_HVACDark")
        g_furn.add_box(uc + 0.85, uc + 1.35, vc - 0.25, vc + 0.25, Z_CLG - 0.035, Z_CLG - 0.008, "VM_Aluminum")
        add_ceiling_troffer(g_furn, f"LT_Stall_N{i+1}", uc, vc, Z_CLG, power=200.0, size=(0.56, 1.16))

        # --- SOUTH BANK: EQUINE STALLS 5..7 + CATTLE RESTRAINT STALL 8 (v = 0.34..3.84) ---
        sva, svb = V0 + WALL_T + 0.02, V_COR_S - INT_T - 0.02
        svc = 0.5 * (sva + svb)
        g_furn.add_box(in_ua + 0.04, in_ub - 0.04, sva + 0.04, svb - 0.04, Z_FLR + 0.008, Z_FLR + 0.032, "VM_StallMat")
        g_furn.add_cyl(uc, svc, Z_FLR + 0.034, Z_FLR + 0.042, 0.12, "VM_Stainless", segs=12)
        g_furn.add_box(in_ua + 0.02, in_ub - 0.02, sva + 0.008, sva + 0.032, Z_FLR + 0.04, 1.28, "VM_StallMat")
        g_furn.add_box(in_ua + 0.008, in_ua + 0.032, sva + 0.04, svb - 0.04, Z_FLR + 0.04, 1.28, "VM_StallMat")
        g_furn.add_box(in_ub - 0.032, in_ub - 0.008, sva + 0.04, svb - 0.04, Z_FLR + 0.04, 1.28, "VM_StallMat")
        # Exhaust duct hood + high-wall slatted HEPA exhaust grille + ceiling grille
        g_furn.add_box(in_ua + 0.02, in_ua + 0.28, svc - 0.35, svc + 0.35, 2.85, 3.35, "VM_GalvSteel")
        g_furn.add_box(in_ua + 0.285, in_ua + 0.305, svc - 0.28, svc + 0.28, 2.92, 3.28, "VM_HVACDark")
        g_furn.add_box(in_ub - 0.66, in_ub - 0.14, sva + 0.012, sva + 0.045, 2.65, 3.05, "VM_Aluminum")
        for gz in (2.71, 2.79, 2.87, 2.95):
            g_furn.add_box(in_ub - 0.60, in_ub - 0.20, sva + 0.048, sva + 0.056, gz, gz + 0.024, "VM_HVACDark")
        g_furn.add_box(uc + 0.85, uc + 1.35, svc - 0.25, svc + 0.25, Z_CLG - 0.035, Z_CLG - 0.008, "VM_Aluminum")

        if i < 3:
            # Equine Stalls 5, 6, 7: hollowed waterer + 2-sided corner hay rack + hollowed feed trough
            add_hollow_basin(in_ua + 0.06, in_ua + 0.44, sva + 0.06, sva + 0.44, 0.92, 1.18, 0.036, "VM_Stainless",
                             fill_mat="VM_MedicalBlue", fill_z=1.10)
            g_furn.add_cyl(in_ua + 0.25, sva + 0.12, 1.19, 2.20, 0.018, "VM_Chrome", segs=10)
            g_furn.add_box(in_ub - 0.62, in_ub - 0.08, sva + 0.06, sva + 0.54, 1.30, 1.84, "VM_HayGold")
            for hu in np.linspace(in_ub - 0.62, in_ub - 0.10, 6):
                g_furn.add_cyl(float(hu), sva + 0.57, 1.27, 1.88, 0.012, "VM_CreamSteel", segs=8)
            for hv in np.linspace(sva + 0.09, sva + 0.55, 5):
                g_furn.add_cyl(in_ub - 0.65, float(hv), 1.27, 1.88, 0.012, "VM_CreamSteel", segs=8)
            g_furn.add_cyl_u(in_ub - 0.65, in_ub - 0.06, sva + 0.57, 1.88, 0.016, "VM_CreamSteel", segs=8)
            g_furn.add_cyl_v(in_ub - 0.65, sva + 0.06, sva + 0.57, 1.88, 0.016, "VM_CreamSteel", segs=8)
            add_hollow_basin(in_ub - 0.66, in_ub - 0.08, sva + 0.06, sva + 0.54, 0.88, 1.18, 0.036, "VM_Stainless",
                             fill_mat="VM_HayGold", fill_z=1.08)
        else:
            # STALL 8 (SE Corner): DOCUMENTED CATTLE ISOLATION STALL WITH STEEL RESTRAINT CHUTE / SQUEEZE STOCK!
            cu0, cu1 = in_ua + 0.55, in_ub - 0.55  # 2.30 m long cattle squeeze chute
            cv0, cv1 = svc - 0.44, svc + 0.44      # 0.88 m wide chute
            # Heavy steel corner & mid posts + overhead arch hoops
            for pu in (cu0, 0.5*(cu0+cu1), cu1):
                for pv in (cv0, cv1):
                    g_furn.add_cyl(pu, pv, Z_FLR + 0.036, Z_FLR + 2.02, 0.034, "VM_CreamSteel", segs=12)
                g_furn.add_cyl_v(pu, cv0, cv1, Z_FLR + 2.00, 0.030, "VM_CreamSteel", segs=12)
            # Horizontal squeeze bars along both sides + lower charcoal rubber kick panels
            for hz in (0.95, 1.32, 1.68):
                g_furn.add_cyl_u(cu0, cu1, cv0, Z_FLR + hz, 0.022, "VM_CreamSteel", segs=10)
                g_furn.add_cyl_u(cu0, cu1, cv1, Z_FLR + hz, 0.022, "VM_CreamSteel", segs=10)
            g_furn.add_box(cu0 + 0.05, cu1 - 0.05, cv0 - 0.02, cv0 + 0.02, Z_FLR + 0.12, Z_FLR + 0.86, "VM_StallMat")
            g_furn.add_box(cu0 + 0.05, cu1 - 0.05, cv1 - 0.02, cv1 + 0.02, Z_FLR + 0.12, Z_FLR + 0.86, "VM_StallMat")
            # Heavy Cattle Headgate Stanchion at East end (cu1) + Squeeze Lever Handle
            for hv in (svc - 0.14, svc + 0.14):
                g_furn.add_cyl(cu1, hv, Z_FLR + 0.12, Z_FLR + 1.96, 0.028, "VM_MedCartRed", segs=10)
            g_furn.add_cyl_v(cu1 + 0.04, cv0 + 0.06, cv1 - 0.06, Z_FLR + 1.48, 0.020, "VM_MedCartRed", segs=10)
            # Stainless cattle water & feed bunk along South wall
            g_furn.add_box(in_ua + 0.40, in_ua + 1.65, sva + 0.08, sva + 0.56, 0.56, 0.96, "VM_Stainless")
            g_furn.add_box(in_ua + 0.46, in_ua + 1.59, sva + 0.14, sva + 0.50, 0.88, 0.98, "VM_HayGold")

        add_ceiling_troffer(g_furn, f"LT_Stall_S{i+1}", uc, svc, Z_CLG, power=210.0, size=(0.56, 1.16))

    # ==================================================================
    # 3. CENTRAL BIO-SECURITY VIEWING CORRIDOR & WEST RECEIVING ALLEY
    # ==================================================================
    # Recessed stainless floor drains along corridor centerline (v = 5.22, clear of weigh-scale u=1.4..3.8!)
    for du in (4.35, 7.60, 12.60, 18.20, 24.10, 27.70, 31.30, 34.90):
        g_furn.add_box(du - 0.16, du + 0.16, 5.08, 5.36, Z_FLR + 0.006, Z_FLR + 0.014, "VM_Stainless")
    # Recessed stainless large-animal floor weigh-scale platform inside West Receiving Vestibule
    g_furn.add_box(1.40, 3.80, 4.35, 6.10, Z_FLR + 0.008, Z_FLR + 0.026, "VM_Aluminum")
    g_furn.add_box(1.50, 3.70, 4.45, 6.00, Z_FLR + 0.028, Z_FLR + 0.036, "VM_StallMat")
    # Biosecurity Washdown Hose Reel & Red Biohazard Bin at East Corridor End (u = 36.2..36.7, v = 6.0..6.4)
    g_furn.add_cyl(36.50, 6.18, 1.15, 1.55, 0.22, "VM_MedCartRed", segs=16)
    g_furn.add_box(36.25, 36.68, 4.06, 4.46, Z_FLR + 0.01, Z_FLR + 0.78, "VM_BioRed")
    # Biosecurity Airlock Disinfectant Footbath outside Staff Airlock door (u = 13.7..14.7, v = 5.8..6.4)
    g_furn.add_box(13.70, 14.70, 5.82, 6.40, Z_FLR + 0.008, Z_FLR + 0.032, "VM_SafetyYellow")
    g_furn.add_box(13.75, 14.65, 5.87, 6.35, Z_FLR + 0.034, Z_FLR + 0.046, "VM_Footbath")
    # Bright Vapor-Tight Corridor LED Troffers
    for idx, lu in enumerate((2.20, 6.40, 10.60, 15.00, 19.40, 24.10, 27.70, 31.30, 34.90)):
        add_ceiling_troffer(g_furn, f"LT_Corridor_{idx+1}", lu, 5.22, Z_CLG, power=190.0, size=(1.16, 0.56))

    # ==================================================================
    # 4. LARGE-ANIMAL TREATMENT & EXAM SUITE (NW WEST WING: u=0.34..7.36, v=6.94..10.10)
    #    Modeled directly after the official 2005 Purdue News interior photograph!
    # ==================================================================
    # (a) Cream Tubular-Steel Equine Examination Stocks with Charcoal Kickboards, Dome Post Caps & Overhead Tie-Arches!
    ex_u0, ex_u1, ex_v0, ex_v1 = 1.55, 3.95, 7.62, 8.68
    g_furn.add_box(ex_u0 - 0.15, ex_u1 + 0.15, ex_v0 - 0.10, ex_v1 + 0.10, Z_FLR + 0.008, Z_FLR + 0.032, "VM_StallMat")
    for pu in (ex_u0, ex_u1):
        for pv in (ex_v0, ex_v1):
            g_furn.add_cyl(pu, pv, Z_FLR + 0.034, Z_FLR + 2.06, 0.038, "VM_CreamSteel", segs=14)
            g_furn.add_cyl(pu, pv, Z_FLR + 2.066, Z_FLR + 2.10, 0.042, "VM_Stainless", segs=14, r_top=0.022)
        # Overhead tubular tie-arch connecting both front & rear post pairs cleanly!
        g_furn.add_cyl_v(pu, ex_v0 + 0.03, ex_v1 - 0.03, Z_FLR + 2.04, 0.030, "VM_CreamSteel", segs=12)
    # Cream tubular horizontal rails + black rubber kick panels (identical to 2005 photo!)
    for pv in (ex_v0, ex_v1):
        g_furn.add_cyl_u(ex_u0, ex_u1, pv, Z_FLR + 1.18, 0.032, "VM_CreamSteel", segs=12)
        g_furn.add_cyl_u(ex_u0, ex_u1, pv, Z_FLR + 0.36, 0.026, "VM_CreamSteel", segs=10)
        g_furn.add_box(ex_u0 + 0.06, ex_u1 - 0.06, pv - 0.022, pv + 0.022, Z_FLR + 0.39, Z_FLR + 1.14, "VM_StallMat")
    # Front chest bar & rear kick gate
    g_furn.add_cyl_v(ex_u1, ex_v0 + 0.04, ex_v1 - 0.04, Z_FLR + 1.12, 0.030, "VM_CreamSteel", segs=10)
    g_furn.add_box(ex_u0 - 0.02, ex_u0 + 0.02, ex_v0 + 0.06, ex_v1 - 0.06, Z_FLR + 0.38, Z_FLR + 1.06, "VM_StallMat")

    # (b) Rolling Red Steel Veterinary Endoscopy & Monitor Cart (from 2005 photo! u=4.55..5.35, v=9.05..9.65)
    g_furn.add_box(4.58, 5.34, 9.08, 9.64, Z_FLR + 0.14, Z_FLR + 0.18, "VM_MedCartRed")
    g_furn.add_box(4.58, 5.34, 9.08, 9.64, Z_FLR + 0.58, Z_FLR + 0.62, "VM_MedCartRed")
    g_furn.add_box(4.58, 5.34, 9.08, 9.64, Z_FLR + 1.02, Z_FLR + 1.06, "VM_MedCartRed")
    for cu in (4.62, 5.30):
        for cv in (9.12, 9.60):
            g_furn.add_cyl(cu, cv, Z_FLR + 0.01, Z_FLR + 0.135, 0.042, "VM_RubberBlack", segs=10)
            g_furn.add_cyl(cu, cv, Z_FLR + 0.185, Z_FLR + 1.015, 0.018, "VM_MedCartRed", segs=8)
    # Diagnostic Endoscopy CRT/LCD Monitor on top shelf (facing South into room) + processor box on middle shelf
    g_furn.add_box(4.70, 5.22, 9.16, 9.56, Z_FLR + 1.07, Z_FLR + 1.48, "VM_CabGrey")
    g_furn.add_quad_uv("U", 9.148, -1, 4.74, 5.18, Z_FLR + 1.11, Z_FLR + 1.44, "VM_MonitorScope")
    g_furn.add_box(4.68, 5.24, 9.14, 9.54, Z_FLR + 0.63, Z_FLR + 0.86, "VM_Stainless")

    # (c) Wall-Mounted Light-Grey Tambour Medical Supply Cabinets + Stainless Scrub Counter (clear of N window u=2.7..4.9!)
    g_furn.add_box(5.48, 7.26, 9.68, 10.08, 1.56, 2.28, "VM_CabGrey")
    g_furn.add_box(5.54, 6.32, 9.655, 9.675, 1.62, 2.22, "VM_Aluminum")  # Left tambour roll-top door
    g_furn.add_box(6.42, 7.20, 9.655, 9.675, 1.62, 2.22, "VM_Aluminum")  # Right tambour roll-top door
    # Stainless scrub sink counter below cabinets (u=5.45..7.28, v=9.40..10.08)
    g_furn.add_box(5.45, 7.28, 9.40, 10.08, Z_FLR + 0.01, Z_FLR + 0.86, "VM_CabGrey")
    g_furn.add_box(5.42, 7.28, 9.38, 10.08, Z_FLR + 0.865, Z_FLR + 0.91, "VM_Stainless")
    g_furn.add_cyl(6.36, 9.92, Z_FLR + 0.915, Z_FLR + 1.24, 0.015, "VM_Chrome", segs=10)
    g_furn.add_box(6.34, 6.38, 9.66, 9.92, Z_FLR + 1.22, Z_FLR + 1.25, "VM_Chrome")
    # Rolling Stainless Surgical / Exam Instrument Table (u=5.35..6.85, v=7.55..8.40)
    g_furn.add_box(5.38, 6.82, 7.58, 8.38, Z_FLR + 0.86, Z_FLR + 0.91, "VM_Stainless")
    g_furn.add_box(5.44, 6.76, 7.64, 8.32, Z_FLR + 0.24, Z_FLR + 0.28, "VM_Stainless")
    for cu in (5.44, 6.76):
        for cv in (7.64, 8.32):
            g_furn.add_cyl(cu, cv, Z_FLR + 0.01, Z_FLR + 0.855, 0.022, "VM_Stainless", segs=10)
    # Medical trays & disinfectant bottles on exam table + wall intercom phone box
    g_furn.add_box(5.58, 6.18, 7.76, 8.20, Z_FLR + 0.916, Z_FLR + 0.95, "VM_Aluminum")
    g_furn.add_cyl(6.48, 7.98, Z_FLR + 0.916, Z_FLR + 1.14, 0.055, "VM_MedicalBlue", segs=12)
    g_furn.add_box(7.24, 7.34, 8.85, 9.15, 1.32, 1.62, "VM_CabGrey")  # Intercom phone box
    add_ceiling_troffer(g_furn, "LT_Treatment_1", 2.70, 8.45, Z_CLG, power=260.0, size=(0.60, 1.24))
    add_ceiling_troffer(g_furn, "LT_Treatment_2", 5.65, 8.45, Z_CLG, power=260.0, size=(0.60, 1.24))

    # ==================================================================
    # 5. CENTRAL STERILIZATION, AUTOCLAVE & WASHROOM (u=7.50..11.87, v=6.94..10.10)
    # ==================================================================
    # Commercial Horizontal Stainless Steam Autoclave Sterilizer on Heavy Tubular Stainless Leg Stand!
    # 4 heavy steel legs + lower supply shelf + rubber leveling feet (u=7.60..8.58, v=8.52..9.90)
    for au in (7.66, 8.52):
        for av in (8.58, 9.84):
            g_furn.add_cyl(au, av, Z_FLR + 0.01, Z_FLR + 0.05, 0.038, "VM_RubberBlack", segs=10)
            g_furn.add_cyl(au, av, Z_FLR + 0.055, Z_FLR + 0.855, 0.030, "VM_Stainless", segs=10)
    g_furn.add_box(7.66, 8.52, 8.58, 9.84, Z_FLR + 0.24, Z_FLR + 0.28, "VM_Stainless")
    g_furn.add_box(7.60, 8.58, 8.52, 9.90, Z_FLR + 0.865, Z_FLR + 1.98, "VM_Stainless")
    # Recessed dark-bronze chamber bezel + circular pressure door + 4-spoke radial chrome handwheel + analog gauges + exhaust vent!
    g_furn.add_cyl_v(8.09, 8.47, 8.512, Z_FLR + 1.40, 0.38, "VM_DarkBronze", segs=22)
    g_furn.add_cyl_v(8.09, 8.39, 8.464, Z_FLR + 1.40, 0.33, "VM_Aluminum", segs=22)
    g_furn.add_cyl_v(8.09, 8.30, 8.384, Z_FLR + 1.40, 0.085, "VM_Chrome", segs=14)
    # 4 radial locking handwheel spokes (horizontal & vertical chrome bars crossing hub!)
    g_furn.add_box(7.80, 8.38, 8.325, 8.355, Z_FLR + 1.382, Z_FLR + 1.418, "VM_Chrome")
    g_furn.add_box(8.072, 8.108, 8.325, 8.355, Z_FLR + 1.11, Z_FLR + 1.69, "VM_Chrome")
    # Digital cycle status display + twin analog dial pressure/temperature gauges
    g_furn.add_box(7.70, 8.20, 8.504, 8.516, Z_FLR + 1.80, Z_FLR + 1.94, "VM_DarkBronze")
    g_furn.add_quad_uv("U", 8.496, -1, 7.72, 8.18, Z_FLR + 1.82, Z_FLR + 1.92, "VM_BMSDisplay")
    for gu in (8.32, 8.48):
        g_furn.add_cyl_v(gu, 8.49, 8.515, Z_FLR + 1.87, 0.055, "VM_DarkBronze", segs=14)
        g_furn.add_cyl_v(gu, 8.482, 8.488, Z_FLR + 1.87, 0.044, "VM_Porcelain", segs=14)
    # Overhead stainless steam exhaust duct rising cleanly to ceiling
    g_furn.add_cyl(8.09, 9.20, Z_FLR + 1.988, Z_CLG - 0.012, 0.085, "VM_GalvSteel", segs=14)
    # Stainless Double Washdown Sink & Prep Counter along East wall (u=10.95..11.84, v=7.25..9.95)
    g_furn.add_box(10.98, 11.84, 7.28, 9.94, Z_FLR + 0.01, Z_FLR + 0.86, "VM_CabGrey")
    g_furn.add_box(10.95, 11.84, 7.26, 9.96, Z_FLR + 0.865, Z_FLR + 0.91, "VM_Stainless")
    g_furn.add_cyl(11.68, 8.60, Z_FLR + 0.915, Z_FLR + 1.28, 0.016, "VM_Chrome", segs=10)
    g_furn.add_box(11.40, 11.68, 8.58, 8.62, Z_FLR + 1.26, Z_FLR + 1.29, "VM_Chrome")
    # Wall-mounted stainless instrument shelving above counter
    for sz in (1.52, 1.92):
        g_furn.add_box(11.42, 11.84, 7.45, 9.75, sz, sz + 0.036, "VM_Stainless")
    # Yellow flammable/chemical disinfectant cabinet w/ double doors, handles & INDIVIDUAL per-door hazard labels (clear of center seam!)
    g_furn.add_box(9.22, 10.33, 9.54, 10.04, Z_FLR + 0.01, Z_FLR + 0.09, "VM_DarkBronze")
    g_furn.add_box(9.20, 10.35, 9.48, 10.06, Z_FLR + 0.095, 1.26, "VM_SafetyYellow")
    g_furn.add_box(9.26, 9.75, 9.462, 9.474, Z_FLR + 0.13, 1.19, "VM_SafetyYellow")
    g_furn.add_box(9.80, 10.29, 9.462, 9.474, Z_FLR + 0.13, 1.19, "VM_SafetyYellow")
    g_furn.add_box(9.69, 9.73, 9.436, 9.454, 0.62, 0.84, "VM_DarkBronze")
    g_furn.add_box(9.82, 9.86, 9.436, 9.454, 0.62, 0.84, "VM_DarkBronze")
    # Separate flush warning placards per door leaf (never bridging center seam!)
    g_furn.add_box(9.35, 9.65, 9.448, 9.454, 0.96, 1.10, "VM_BioRed")
    g_furn.add_box(9.90, 10.20, 9.448, 9.454, 0.96, 1.10, "VM_BioRed")
    add_ceiling_troffer(g_furn, "LT_Sterilization", 9.68, 8.52, Z_CLG, power=240.0, size=(0.60, 1.24))

    # ==================================================================
    # 6. FEED, BEDDING & EQUIPMENT STORAGE (SW WEST WING: u=0.34..6.80, v=0.34..3.51)
    # ==================================================================
    # 3-Tier Heavy Galvanized Storage Rack along South Wall (u=0.95..4.60, v=0.40..1.18, Z<=1.92 clear of clerestory Z=2.15!)
    for ru in (0.98, 2.78, 4.58):
        for rv in (0.44, 1.14):
            g_furn.add_cyl(ru, rv, Z_FLR + 0.01, 1.92, 0.024, "VM_GalvSteel", segs=8)
    for sz in (0.28, 0.98, 1.64):
        g_furn.add_box(0.95, 4.60, 0.42, 1.16, sz, sz + 0.04, "VM_GalvSteel")
    # Staggered wood-shavings bedding bags w/ blue printed label bands + twine-strapped golden hay bales!
    for idx_b, bu in enumerate((1.28, 1.88, 2.48, 3.12, 3.72, 4.28)):
        dh = 0.03 * (idx_b % 2)
        # Shavings bag on lower shelf + blue printed product band
        g_furn.add_box(bu - 0.23, bu + 0.23, 0.49, 1.06, 0.33, 0.80 + dh, "VM_ShavingsBag")
        g_furn.add_box(bu - 0.16, bu + 0.16, 1.068, 1.078, 0.48, 0.68, "VM_MedicalBlue")
        # Golden hay bale on middle shelf + twin dark sisal twine straps
        g_furn.add_box(bu - 0.24, bu + 0.24, 0.48, 1.08, 1.03, 1.48 - dh, "VM_HayGold")
        for tw in (-0.12, 0.12):
            g_furn.add_box(bu + tw - 0.012, bu + tw + 0.012, 1.088, 1.098, 1.035, 1.475 - dh, "VM_DarkBronze")
            g_furn.add_box(bu + tw - 0.012, bu + tw + 0.012, 0.485, 1.085, 1.488 - dh, 1.498 - dh, "VM_DarkBronze")
    # Twin Lidded Stainless Grain / Feed Bins along West Wall w/ Hinged Bevel Lids & Front Latches
    for fv in (2.00, 2.85):
        g_furn.add_box(0.42, 1.14, fv - 0.34, fv + 0.34, Z_FLR + 0.01, Z_FLR + 0.90, "VM_Stainless")
        g_furn.add_box(0.40, 1.16, fv - 0.36, fv + 0.36, Z_FLR + 0.908, Z_FLR + 0.96, "VM_Aluminum")
        g_furn.add_box(1.148, 1.175, fv - 0.06, fv + 0.06, Z_FLR + 0.78, Z_FLR + 0.90, "VM_DarkBronze")
    # Recognizable Wheeled Equine Muck Cart / Wheelbarrow (hollow sloped blue poly tub, twin spoked wheels, axle, handles & legs!)
    mc_u0, mc_u1, mc_v0, mc_v1 = 2.68, 3.68, 2.12, 2.82
    # Hollowed sloped poly tub (recessed floor + 4 thick walls + top lip + golden straw inside!)
    add_hollow_basin(mc_u0, mc_u1, mc_v0, mc_v1, Z_FLR + 0.38, Z_FLR + 0.84, 0.042, "VM_MedicalBlue",
                     fill_mat="VM_HayGold", fill_z=Z_FLR + 0.68)
    # Flared top rim collar around tub
    g_furn.add_box(mc_u0 - 0.03, mc_u1 + 0.03, mc_v0 - 0.03, mc_v0 + 0.04, Z_FLR + 0.845, Z_FLR + 0.88, "VM_MedicalBlue")
    g_furn.add_box(mc_u0 - 0.03, mc_u1 + 0.03, mc_v1 - 0.04, mc_v1 + 0.03, Z_FLR + 0.845, Z_FLR + 0.88, "VM_MedicalBlue")
    g_furn.add_box(mc_u0 - 0.03, mc_u0 + 0.04, mc_v0 + 0.045, mc_v1 - 0.045, Z_FLR + 0.845, Z_FLR + 0.88, "VM_MedicalBlue")
    g_furn.add_box(mc_u1 - 0.04, mc_u1 + 0.03, mc_v0 + 0.045, mc_v1 - 0.045, Z_FLR + 0.845, Z_FLR + 0.88, "VM_MedicalBlue")
    # Twin pneumatic rubber wheels + aluminum rims + steel axle at front (u = 3.44)
    g_furn.add_cyl_v(3.44, mc_v0 - 0.14, mc_v1 + 0.14, Z_FLR + 0.21, 0.018, "VM_GalvSteel", segs=10)
    for wv0, wv1 in ((mc_v0 - 0.12, mc_v0 - 0.03), (mc_v1 + 0.03, mc_v1 + 0.12)):
        g_furn.add_cyl_v(3.44, wv0, wv1, Z_FLR + 0.21, 0.20, "VM_RubberBlack", segs=18)
        g_furn.add_cyl_v(3.44, wv0 - 0.008, wv1 + 0.008, Z_FLR + 0.21, 0.11, "VM_Aluminum", segs=16)
    # Tubular steel undercarriage frame rails, rear support stand legs & twin push handles w/ rubber grips!
    for hv in (mc_v0 + 0.12, mc_v1 - 0.12):
        g_furn.add_cyl_u(mc_u0 - 0.45, mc_u1 - 0.08, hv, Z_FLR + 0.34, 0.018, "VM_GalvSteel", segs=10)
        g_furn.add_cyl(mc_u0 + 0.10, hv, Z_FLR + 0.01, Z_FLR + 0.33, 0.018, "VM_GalvSteel", segs=10)
        g_furn.add_cyl(mc_u0 - 0.44, hv, Z_FLR + 0.34, Z_FLR + 0.86, 0.018, "VM_GalvSteel", segs=10)
        g_furn.add_cyl_u(mc_u0 - 0.62, mc_u0 - 0.44, hv, Z_FLR + 0.86, 0.022, "VM_RubberBlack", segs=10)
    g_furn.add_cyl_v(mc_u0 + 0.10, mc_v0 + 0.12, mc_v1 - 0.12, Z_FLR + 0.04, 0.016, "VM_GalvSteel", segs=8)
    # PPE & Equine Supply Shelving along East partition
    g_furn.add_box(6.18, 6.76, 0.55, 2.85, Z_FLR + 0.01, 1.85, "VM_CabGrey")
    add_ceiling_troffer(g_furn, "LT_Storage", 3.55, 1.92, Z_CLG, power=200.0, size=(1.16, 0.56))

    # ==================================================================
    # 7. BIO-SECURITY LAUNDRY & DECON UTILITY (u=6.94..11.87, v=0.34..3.51)
    # ==================================================================
    # Commercial Stainless Washer-Extractor & Pass-Through Dryer along West partition (facing squarely East into room!)
    for lv in (1.35, 2.35):
        g_furn.add_box(7.02, 7.94, lv - 0.42, lv + 0.42, Z_FLR + 0.01, Z_FLR + 1.24, "VM_Stainless")
        # Upper sloped dark-bronze control console + glowing cycle readout + selector knobs
        g_furn.add_box(7.86, 7.96, lv - 0.40, lv + 0.40, Z_FLR + 1.04, Z_FLR + 1.22, "VM_DarkBronze")
        g_furn.add_quad_uv("V", 7.968, +1, lv - 0.18, lv + 0.18, Z_FLR + 1.08, Z_FLR + 1.18, "VM_BMSDisplay")
        for kv in (lv - 0.28, lv + 0.28):
            g_furn.add_cyl_u(7.964, 7.995, kv, Z_FLR + 1.13, 0.028, "VM_Chrome", segs=12)
        # Recessed Circular Front-Loading Porthole Door w/ Glass Window & Inner Drum
        g_furn.add_cyl_u(7.946, 8.00, lv, Z_FLR + 0.62, 0.27, "VM_DarkBronze", segs=18)
        g_furn.add_cyl_u(8.004, 8.018, lv, Z_FLR + 0.62, 0.21, "VM_Glass", segs=18)
        g_furn.add_box(8.008, 8.036, lv + 0.22, lv + 0.28, Z_FLR + 0.56, Z_FLR + 0.68, "VM_Chrome")
    # Stainless Folding Counter along East wall w/ Recessed Toe-Kick, 4 Framed Cabinet Doors, Pulls & Folded Linens!
    g_furn.add_box(11.06, 11.84, 0.70, 3.06, Z_FLR + 0.01, Z_FLR + 0.09, "VM_DarkBronze")
    g_furn.add_box(10.98, 11.84, 0.68, 3.08, Z_FLR + 0.095, Z_FLR + 0.86, "VM_CabGrey")
    for dk in range(4):
        dv0 = 0.74 + dk * 0.57
        g_furn.add_box(10.958, 10.972, dv0, dv0 + 0.52, Z_FLR + 0.14, Z_FLR + 0.82, "VM_CabGrey")
        g_furn.add_box(10.935, 10.952, dv0 + 0.42, dv0 + 0.46, Z_FLR + 0.58, Z_FLR + 0.74, "VM_Chrome")
    g_furn.add_box(10.94, 11.84, 0.65, 3.10, Z_FLR + 0.865, Z_FLR + 0.91, "VM_Stainless")
    # Folded green isolation gowns + clean white/blue towel stacks + detergent jugs on folding counter!
    for fz, fm in ((0.918, "VM_ScrubGreen"), (0.985, "VM_ScrubGreen"), (1.052, "VM_ScrubGreen")):
        g_furn.add_box(11.12, 11.62, 1.00, 1.48, Z_FLR + fz, Z_FLR + fz + 0.058, fm)
    for fz, fm in ((0.918, "VM_Porcelain"), (0.985, "VM_MedicalBlue"), (1.052, "VM_Porcelain")):
        g_furn.add_box(11.12, 11.62, 1.66, 2.14, Z_FLR + fz, Z_FLR + fz + 0.058, fm)
    g_furn.add_cyl(11.38, 2.65, Z_FLR + 0.918, Z_FLR + 1.22, 0.095, "VM_SafetyYellow", segs=12)
    g_furn.add_cyl(11.38, 2.90, Z_FLR + 0.918, Z_FLR + 1.18, 0.085, "VM_MedicalBlue", segs=12)
    # Wall-mounted stainless upper supply shelf over folding counter
    g_furn.add_box(11.42, 11.84, 0.85, 2.90, 1.65, 1.69, "VM_Stainless")
    # Two Wheeled Tubular-Stainless Biohazard Linen Hampers (recessed red liner bags, hinged lids, swivel casters & foot pedals!)
    for hu in (9.05, 9.95):
        # 4 rubber casters + 4 corner chrome frame posts + upper/lower perimeter rings
        for du_p in (-0.25, 0.25):
            for dv_p in (-0.23, 0.23):
                g_furn.add_cyl(hu + du_p, 0.78 + dv_p, Z_FLR + 0.01, Z_FLR + 0.065, 0.025, "VM_RubberBlack", segs=8)
                g_furn.add_cyl(hu + du_p, 0.78 + dv_p, Z_FLR + 0.070, Z_FLR + 0.86, 0.014, "VM_Chrome", segs=8)
        for rz in (0.14, 0.82):
            g_furn.add_cyl_u(hu - 0.25, hu + 0.25, 0.55, Z_FLR + rz, 0.013, "VM_Chrome", segs=8)
            g_furn.add_cyl_u(hu - 0.25, hu + 0.25, 1.01, Z_FLR + rz, 0.013, "VM_Chrome", segs=8)
            g_furn.add_cyl_v(hu - 0.25, 0.55, 1.01, Z_FLR + rz, 0.013, "VM_Chrome", segs=8)
            g_furn.add_cyl_v(hu + 0.25, 0.55, 1.01, Z_FLR + rz, 0.013, "VM_Chrome", segs=8)
        # Hollowed recessed red biohazard liner bag hanging inside chrome frame!
        add_hollow_basin(hu - 0.22, hu + 0.22, 0.58, 0.98, Z_FLR + 0.16, Z_FLR + 0.81, 0.032, "VM_BioRed")
        # Hinged stainless top lid + front foot pedal bar
        g_furn.add_box(hu - 0.26, hu + 0.26, 0.54, 1.02, Z_FLR + 0.868, Z_FLR + 0.90, "VM_Stainless")
        g_furn.add_box(hu - 0.12, hu + 0.12, 1.02, 1.12, Z_FLR + 0.06, Z_FLR + 0.085, "VM_DarkBronze")
    add_ceiling_troffer(g_furn, "LT_Laundry", 9.42, 1.92, Z_CLG, power=200.0, size=(0.60, 1.16))

    # ==================================================================
    # 8. STAFF BIO-SECURITY AIRLOCK & GOWNING ROOM (u=12.21..16.16, v=6.61..12.54)
    # ==================================================================
    # Bank of 5 Stainless Steel Staff Lockers along West wall (u=12.25..12.78, v=7.30..11.30)
    for k in range(5):
        lv0, lv1 = 7.35 + k * 0.78, 7.35 + (k + 1) * 0.78 - 0.02
        g_furn.add_box(12.26, 12.78, lv0, lv1, Z_FLR + 0.01, Z_FLR + 1.98, "VM_Stainless")
        g_furn.add_box(12.785, 12.815, lv0 + 0.08, lv0 + 0.14, Z_FLR + 1.05, Z_FLR + 1.24, "VM_DarkBronze")
    # Clean/Dirty Airlock Changing Bench (u=13.35..15.05, v=9.25..9.75)
    g_furn.add_box(13.35, 15.05, 9.25, 9.75, Z_FLR + 0.44, Z_FLR + 0.50, "VM_WoodOak")
    for bu in (13.48, 14.92):
        for bv in (9.32, 9.68):
            g_furn.add_cyl(bu, bv, Z_FLR + 0.01, Z_FLR + 0.435, 0.024, "VM_DarkBronze", segs=10)
    # PPE Isolation Gown / Glove / Boot-Cover Open Cubby Shelving Rack along East partition (u=15.62..16.12, v=9.65..11.65)
    # Back panel + side/center uprights + 4 horizontal shelves with stacked green isolation gowns & blue PPE boxes inside!
    g_furn.add_box(16.06, 16.12, 9.68, 11.62, Z_FLR + 0.01, Z_FLR + 1.96, "VM_CabGrey")
    for uv_s in (9.68, 10.63, 11.58):
        g_furn.add_box(15.64, 16.055, uv_s, uv_s + 0.04, Z_FLR + 0.01, Z_FLR + 1.96, "VM_CabGrey")
    for sz in (0.04, 0.54, 1.04, 1.54, 1.92):
        g_furn.add_box(15.64, 16.055, 9.725, 10.625, Z_FLR + sz, Z_FLR + sz + 0.036, "VM_CabGrey")
        g_furn.add_box(15.64, 16.055, 10.675, 11.575, Z_FLR + sz, Z_FLR + sz + 0.036, "VM_CabGrey")
    for gz in (0.585, 1.085, 1.585):
        g_furn.add_box(15.70, 16.02, 9.80, 10.54, Z_FLR + gz, Z_FLR + gz + 0.28, "VM_ScrubGreen")
        g_furn.add_box(15.70, 16.02, 10.76, 11.48, Z_FLR + gz, Z_FLR + gz + 0.26, "VM_MedicalBlue")
    # Hands-Free Stainless Scrub Handwash Sink + Wall Mirror (u=15.52..16.12, v=7.55..8.85)
    g_furn.add_box(15.54, 16.12, 7.60, 8.80, Z_FLR + 0.68, Z_FLR + 0.88, "VM_Stainless")
    g_furn.add_cyl(16.02, 8.20, Z_FLR + 0.885, Z_FLR + 1.18, 0.015, "VM_Chrome", segs=10)
    g_furn.add_box(15.80, 16.02, 8.18, 8.22, Z_FLR + 1.16, Z_FLR + 1.19, "VM_Chrome")
    g_furn.add_box(16.11, 16.14, 7.72, 8.68, Z_FLR + 1.24, Z_FLR + 1.98, "VM_Aluminum")
    g_furn.add_box(16.088, 16.100, 7.76, 8.64, Z_FLR + 1.28, Z_FLR + 1.94, "VM_Mirror")
    add_ceiling_troffer(g_furn, "LT_Airlock_N", 14.20, 11.00, Z_CLG, power=200.0, size=(0.56, 1.16), warm=True)
    add_ceiling_troffer(g_furn, "LT_Airlock_S", 14.20, 8.00, Z_CLG, power=200.0, size=(0.56, 1.16), warm=True)

    # ==================================================================
    # 9. STAFF SHOWER & COMPLETE ADA RESTROOM (u=16.30..18.90, v=6.61..12.54)
    # ==================================================================
    # Ceramic Tiled Wet Floor + Subway Tile Wall Wainscot (Z = 0.17..2.12, 8mm proud of CMU!)
    g_int.add_box(16.31, 18.89, 6.62, VN - WALL_T - 0.01, Z_FLR + 0.008, Z_FLR + 0.022, "VM_BathTileFloor")
    g_int.add_box(16.308, 16.328, 6.64, VN - WALL_T - 0.02, Z_FLR + 0.026, 2.12, "VM_SubwayTile")
    g_int.add_box(18.872, 18.892, 6.64, VN - WALL_T - 0.02, Z_FLR + 0.026, 2.12, "VM_SubwayTile")
    g_int.add_box(16.332, 18.868, VN - WALL_T - 0.032, VN - WALL_T - 0.012, Z_FLR + 0.026, 2.12, "VM_SubwayTile")

    # (a) Walk-in Decontamination Shower Stall (North end: u=16.34..18.86, v=11.05..12.50)
    g_furn.add_box(16.34, 18.86, 11.00, 11.12, Z_FLR + 0.026, Z_FLR + 0.14, "VM_Porcelain")  # Shower curb
    g_furn.add_cyl(17.60, 11.80, Z_FLR + 0.024, Z_FLR + 0.032, 0.08, "VM_Chrome", segs=12)    # Shower drain
    g_furn.add_cyl_u(16.34, 18.86, 11.06, Z_FLR + 2.02, 0.016, "VM_Chrome", segs=10)          # Curtain rod
    g_furn.add_cyl_v(17.60, 12.22, 12.48, Z_FLR + 2.04, 0.014, "VM_Chrome", segs=10)          # Shower arm
    g_furn.add_cyl(17.60, 12.20, Z_FLR + 1.94, Z_FLR + 2.03, 0.065, "VM_Chrome", segs=14, r_top=0.022)  # Showerhead
    g_furn.add_cyl_v(17.60, 12.42, 12.48, Z_FLR + 1.15, 0.065, "VM_Chrome", segs=14)          # Mixing valve

    # (b) ADA Vanity with TRUE RECESSED PORCELAIN SINK BASIN & ARCHED CHROME FAUCET (West wall: u=16.34..16.98, v=8.25..10.15)
    g_furn.add_box(16.34, 16.94, 8.28, 10.12, Z_FLR + 0.026, Z_FLR + 0.78, "VM_CabGrey")
    # Countertop split cleanly around recessed oval/rect basin (u=16.46..16.84, v=8.90..9.50)
    g_furn.add_box(16.34, 16.98, 8.26, 8.90, Z_FLR + 0.785, Z_FLR + 0.84, "VM_Limestone")
    g_furn.add_box(16.34, 16.98, 9.50, 10.14, Z_FLR + 0.785, Z_FLR + 0.84, "VM_Limestone")
    g_furn.add_box(16.34, 16.46, 8.90, 9.50, Z_FLR + 0.785, Z_FLR + 0.84, "VM_Limestone")
    g_furn.add_box(16.84, 16.98, 8.90, 9.50, Z_FLR + 0.785, Z_FLR + 0.84, "VM_Limestone")
    # Recessed Porcelain Sink Basin walls + recessed floor + chrome drain
    g_furn.add_box(16.465, 16.835, 8.905, 9.495, Z_FLR + 0.64, Z_FLR + 0.67, "VM_Porcelain")
    g_furn.add_box(16.465, 16.495, 8.905, 9.495, Z_FLR + 0.672, Z_FLR + 0.836, "VM_Porcelain")
    g_furn.add_box(16.805, 16.835, 8.905, 9.495, Z_FLR + 0.672, Z_FLR + 0.836, "VM_Porcelain")
    g_furn.add_box(16.498, 16.802, 8.905, 8.935, Z_FLR + 0.672, Z_FLR + 0.836, "VM_Porcelain")
    g_furn.add_box(16.498, 16.802, 9.465, 9.495, Z_FLR + 0.672, Z_FLR + 0.836, "VM_Porcelain")
    g_furn.add_cyl(16.65, 9.20, Z_FLR + 0.672, Z_FLR + 0.680, 0.032, "VM_Chrome", segs=12)
    # Arched Chrome Gooseneck Faucet + Twin Lever Handles
    g_furn.add_cyl(16.40, 9.20, Z_FLR + 0.845, Z_FLR + 1.06, 0.015, "VM_Chrome", segs=10)
    g_furn.add_cyl_u(16.40, 16.60, 9.20, Z_FLR + 1.06, 0.014, "VM_Chrome", segs=10)
    g_furn.add_cyl(16.60, 9.20, Z_FLR + 0.98, Z_FLR + 1.06, 0.014, "VM_Chrome", segs=10)
    for fv in (9.08, 9.32):
        g_furn.add_cyl(16.40, fv, Z_FLR + 0.845, Z_FLR + 0.90, 0.016, "VM_Chrome", segs=10)
    # Framed Mirror + Paper Towel & Soap Dispensers
    g_furn.add_box(16.334, 16.364, 8.45, 9.95, Z_FLR + 1.14, Z_FLR + 1.98, "VM_Aluminum")
    g_furn.add_box(16.374, 16.386, 8.49, 9.91, Z_FLR + 1.18, Z_FLR + 1.94, "VM_Mirror")
    g_furn.add_box(16.334, 16.46, 10.26, 10.58, Z_FLR + 1.18, Z_FLR + 1.56, "VM_Stainless")

    # (c) Properly Joined 2-Piece Sculpted Porcelain ADA Toilet (ZERO floating tank!) + Stainless Grab Bars
    # Sculpted pedestal foot + solid rear trapway shroud connecting floor to rear bowl deck
    g_furn.add_cyl(18.42, 9.10, Z_FLR + 0.026, Z_FLR + 0.09, 0.165, "VM_Porcelain", segs=18)
    g_furn.add_box(18.42, 18.82, 8.99, 9.21, Z_FLR + 0.026, Z_FLR + 0.34, "VM_Porcelain")
    # Tapered sculpted bowl + integral rear porcelain bowl deck extending directly underneath the tank (ZERO air gap!)
    g_furn.add_cyl(18.39, 9.10, Z_FLR + 0.09, Z_FLR + 0.40, 0.145, "VM_Porcelain", segs=18, r_top=0.215)
    g_furn.add_box(18.39, 18.85, 8.90, 9.30, Z_FLR + 0.31, Z_FLR + 0.41, "VM_Porcelain")
    # Sculpted seat ring + contoured closed porcelain lid + chrome hinge bar
    g_furn.add_cyl(18.38, 9.10, Z_FLR + 0.405, Z_FLR + 0.435, 0.218, "VM_Porcelain", segs=18)
    g_furn.add_cyl(18.38, 9.10, Z_FLR + 0.438, Z_FLR + 0.460, 0.206, "VM_Porcelain", segs=18)
    g_furn.add_cyl_v(18.56, 9.00, 9.20, Z_FLR + 0.43, 0.012, "VM_Chrome", segs=8)
    # Tank seated DIRECTLY on integral rear bowl deck (Z = Z_FLR + 0.415..0.82 -> ZERO gap!) + beveled lid + chrome flush handle
    g_furn.add_box(18.61, 18.85, 8.86, 9.34, Z_FLR + 0.415, Z_FLR + 0.82, "VM_Porcelain")
    g_furn.add_box(18.59, 18.86, 8.84, 9.36, Z_FLR + 0.824, Z_FLR + 0.86, "VM_Porcelain")
    g_furn.add_box(18.54, 18.604, 8.88, 8.94, Z_FLR + 0.74, Z_FLR + 0.77, "VM_Chrome")
    # Stainless ADA Grab Bars along East wall (cleanly above & beside toilet tank -> 0 overlap!)
    g_furn.add_cyl_v(18.78, 9.48, 10.35, Z_FLR + 0.90, 0.018, "VM_Stainless", segs=10)
    g_furn.add_cyl(18.78, 8.38, Z_FLR + 0.86, Z_FLR + 1.48, 0.018, "VM_Stainless", segs=10)
    add_ceiling_troffer(g_furn, "LT_Restroom", 17.60, 9.45, Z_CLG, power=190.0, size=(0.56, 1.16), warm=True)

    # ==================================================================
    # 10. CLINICIAN & 24/7 STALL VIDEO MONITORING OFFICE (u=19.04..21.97, v=6.61..12.54)
    # ==================================================================
    # Clinician L-Desk (East wall u=20.98..21.90, v=8.10..11.20 + return u=19.65..20.96, v=10.50..11.20, clear of N window!)
    g_furn.add_box(20.98, 21.90, 8.10, 11.20, Z_FLR + 0.72, Z_FLR + 0.77, "VM_WoodOak")
    g_furn.add_box(19.65, 20.96, 10.50, 11.20, Z_FLR + 0.72, Z_FLR + 0.77, "VM_WoodOak")
    g_furn.add_box(21.02, 21.86, 8.14, 8.65, Z_FLR + 0.01, Z_FLR + 0.715, "VM_CabGrey")
    g_furn.add_box(21.02, 21.86, 10.54, 11.16, Z_FLR + 0.01, Z_FLR + 0.715, "VM_CabGrey")
    g_furn.add_cyl(19.72, 10.58, Z_FLR + 0.01, Z_FLR + 0.715, 0.025, "VM_DarkBronze", segs=10)
    g_furn.add_cyl(19.72, 11.12, Z_FLR + 0.01, Z_FLR + 0.715, 0.025, "VM_DarkBronze", segs=10)

    # Dual-Monitor 24/7 Split-Screen 8-Stall CCTV Video Surveillance Workstation!
    for mv in (9.05, 9.95):
        g_furn.add_box(21.56, 21.74, mv - 0.14, mv + 0.14, Z_FLR + 0.775, Z_FLR + 0.80, "VM_DarkBronze")
        g_furn.add_cyl(21.65, mv, Z_FLR + 0.805, Z_FLR + 0.96, 0.022, "VM_DarkBronze", segs=10)
        g_furn.add_box(21.58, 21.65, mv - 0.36, mv + 0.36, Z_FLR + 0.92, Z_FLR + 1.38, "VM_DarkBronze")
        g_furn.add_quad_uv("V", 21.568, -1, mv - 0.33, mv + 0.33, Z_FLR + 0.95, Z_FLR + 1.35, "VM_MonitorCCTV")
    # Keyboard & mouse on desk
    g_furn.add_box(21.14, 21.34, 9.18, 9.68, Z_FLR + 0.775, Z_FLR + 0.80, "VM_DarkBronze")
    # Ergonomic 5-Star Caster Office Chair with solid continuous radial chrome spider legs + armrests! (u=20.42, v=9.48)
    g_furn.add_cyl(20.42, 9.48, Z_FLR + 0.125, Z_FLR + 0.44, 0.032, "VM_Chrome", segs=12)
    g_furn.add_cyl(20.42, 9.48, Z_FLR + 0.070, Z_FLR + 0.120, 0.055, "VM_Chrome", segs=12)
    for k in range(5):
        ang = k * 2.0 * math.pi / 5.0
        ca, sa = math.cos(ang), math.sin(ang)
        wx, wy = 20.42 + 0.27 * ca, 9.48 + 0.27 * sa
        g_furn.add_cyl(wx, wy, Z_FLR + 0.01, Z_FLR + 0.062, 0.026, "VM_RubberBlack", segs=8)
        # Solid continuous radial chrome spider arm connecting center hub directly to caster wheel!
        g_furn.add_bar_uv(20.42 + 0.04 * ca, 9.48 + 0.04 * sa, wx, wy, Z_FLR + 0.072, Z_FLR + 0.104, 0.017, "VM_Chrome")
    # Contoured Ergonomic Office Chair Seat Pan, Cushioned Waterfall Seat, Lumbar Spine & Curved Backrest!
    g_furn.add_box(20.20, 20.64, 9.26, 9.70, Z_FLR + 0.445, Z_FLR + 0.475, "VM_DarkBronze")
    g_furn.add_box(20.18, 20.64, 9.24, 9.72, Z_FLR + 0.480, Z_FLR + 0.535, "VM_ChairFabric")
    g_furn.add_cyl_v(20.64, 9.25, 9.71, Z_FLR + 0.505, 0.030, "VM_ChairFabric", segs=10)  # Rounded front waterfall edge!
    # Chrome lumbar spine support + sculpted 2-tier contoured lumbar & upper backrest cushions
    g_furn.add_box(20.13, 20.17, 9.44, 9.52, Z_FLR + 0.475, Z_FLR + 0.96, "VM_DarkBronze")
    g_furn.add_box(20.16, 20.23, 9.27, 9.69, Z_FLR + 0.58, Z_FLR + 0.80, "VM_ChairFabric")  # Lumbar bolster
    g_furn.add_box(20.14, 20.21, 9.25, 9.71, Z_FLR + 0.805, Z_FLR + 1.04, "VM_ChairFabric") # Upper contoured backrest
    g_furn.add_cyl_v(20.175, 9.26, 9.70, Z_FLR + 1.04, 0.032, "VM_ChairFabric", segs=10)    # Rounded top headrest edge!
    # Chair armrests
    for av in (9.22, 9.74):
        g_furn.add_cyl(20.42, av, Z_FLR + 0.48, Z_FLR + 0.68, 0.015, "VM_DarkBronze", segs=8)
        g_furn.add_box(20.22, 20.60, av - 0.025, av + 0.025, Z_FLR + 0.685, Z_FLR + 0.715, "VM_DarkBronze")

    # Wall-Mounted Biosecurity Stall Chart Whiteboard (West partition u=19.06..19.12, v=8.40..10.50)
    g_furn.add_box(19.055, 19.105, 8.40, 10.50, Z_FLR + 1.15, Z_FLR + 2.25, "VM_Aluminum")
    g_furn.add_box(19.108, 19.122, 8.46, 10.44, Z_FLR + 1.21, Z_FLR + 2.19, "VM_Whiteboard")
    # Open-Shelf Oak Bookcase on UNOBSTRUCTED SW West wall section (u=19.08..19.44, v=6.88..8.12, south of whiteboard!)
    g_furn.add_box(19.08, 19.12, 6.88, 8.12, Z_FLR + 0.01, Z_FLR + 1.88, "VM_WoodOak")
    g_furn.add_box(19.125, 19.44, 6.88, 6.92, Z_FLR + 0.01, Z_FLR + 1.88, "VM_WoodOak")
    g_furn.add_box(19.125, 19.44, 8.08, 8.12, Z_FLR + 0.01, Z_FLR + 1.88, "VM_WoodOak")
    for sz in (0.04, 0.48, 0.94, 1.40, 1.84):
        g_furn.add_box(19.125, 19.44, 6.924, 8.076, Z_FLR + sz, Z_FLR + sz + 0.036, "VM_WoodOak")
    for bz in (0.525, 0.985, 1.445):
        for bi, bm in enumerate(("VM_BookNavy", "VM_BookGreen", "VM_BookGold", "VM_BioRed", "VM_BookNavy")):
            bv0 = 6.98 + bi * 0.21
            g_furn.add_box(19.16, 19.41, bv0, bv0 + 0.16, Z_FLR + bz, Z_FLR + bz + 0.34, bm)
    # Lateral 4-Drawer Steel Filing Cabinet (u=21.30..21.90, v=6.92..7.90)
    g_furn.add_box(21.30, 21.90, 6.92, 7.90, Z_FLR + 0.01, Z_FLR + 1.38, "VM_CabGrey")
    add_ceiling_troffer(g_furn, "LT_Office", 20.48, 9.60, Z_CLG, power=230.0, size=(0.56, 1.16), warm=True)

    # ==================================================================
    # 11. NEGATIVE-PRESSURE HEPA / HVAC MECHANICAL PLANT (u=12.21..21.97, v=-7.13..3.84)
    # ==================================================================
    # 4 Dedicated Negative-Pressure Air-Handling Units (AHUs) w/ HEPA Bag-In/Bag-Out Filter Housings & Duct Risers!
    ahu_specs = [
        (13.00, 15.30, -4.70, -2.20),  # AHU-1 (SW)
        (18.85, 21.15, -4.70, -2.20),  # AHU-2 (SE)
        (13.00, 15.30, -0.50,  2.00),  # AHU-3 (NW)
        (18.85, 21.15, -0.50,  2.00),  # AHU-4 (NE)
    ]
    for au0, au1, av0, av1 in ahu_specs:
        ac_u, ac_v = 0.5*(au0+au1), 0.5*(av0+av1)
        # Concrete housekeeping pad
        g_furn.add_box(au0 - 0.12, au1 + 0.12, av0 - 0.12, av1 + 0.12, Z_FLR + 0.008, Z_FLR + 0.14, "VM_Concrete")
        # Insulated AHU cabinet + HEPA filter bank access doors + latches & pressure gauge panels
        g_furn.add_box(au0, au1, av0, av1, Z_FLR + 0.148, Z_FLR + 2.22, "VM_HVACBody")
        g_furn.add_box(au0 + 0.18, ac_u - 0.06, av0 - 0.025, av0 - 0.008, Z_FLR + 0.38, Z_FLR + 1.98, "VM_GalvSteel")
        g_furn.add_box(ac_u + 0.06, au1 - 0.18, av0 - 0.025, av0 - 0.008, Z_FLR + 0.38, Z_FLR + 1.98, "VM_GalvSteel")
        # Door latch handles & pressure differential gauges facing central mechanical aisle!
        aisle_u = au1 + 0.012 if ac_u < 17.0 else au0 - 0.032
        g_furn.add_box(aisle_u, aisle_u + 0.020, av0 + 0.25, av1 - 0.25, Z_FLR + 0.40, Z_FLR + 1.95, "VM_GalvSteel")
        g_furn.add_box(aisle_u + (0.024 if ac_u < 17.0 else -0.024), aisle_u + (0.044 if ac_u < 17.0 else -0.004),
                       ac_v - 0.32, ac_v + 0.32, Z_FLR + 1.38, Z_FLR + 1.72, "VM_DarkBronze")
        q_u = aisle_u + (0.052 if ac_u < 17.0 else -0.032)
        g_furn.add_quad_uv("V", q_u, +1 if ac_u < 17.0 else -1, ac_v - 0.28, ac_v + 0.28, Z_FLR + 1.42, Z_FLR + 1.68, "VM_BMSDisplay")
        # Vertical insulated supply & exhaust risers ascending cleanly into ceiling plenum
        g_furn.add_box(ac_u - 0.42, ac_u + 0.42, ac_v - 0.42, ac_v + 0.42, Z_FLR + 2.228, Z_CLG - 0.012, "VM_GalvSteel")
    # Overhead Galvanized Main Duct Plenums connecting AHU banks across mechanical hall (z = 2.86..3.36)
    g_furn.add_box(13.75, 14.55, -2.18, -0.52, 2.86, 3.36, "VM_GalvSteel")
    g_furn.add_box(19.60, 20.40, -2.18, -0.52, 2.86, 3.36, "VM_GalvSteel")
    g_furn.add_box(14.58, 19.58, 0.38, 1.12, 2.86, 3.36, "VM_GalvSteel")
    # Twin Commercial Hot-Water Boilers & Color-Coded Red/Blue Hydronic Piping Manifolds (NW Mech corner)
    for bu in (13.30, 14.55):
        g_furn.add_cyl(bu, 3.05, Z_FLR + 0.01, Z_FLR + 1.92, 0.42, "VM_MedicalBlue", segs=18)
        g_furn.add_cyl(bu, 3.05, Z_FLR + 1.925, Z_CLG - 0.012, 0.14, "VM_GalvSteel", segs=12)
    g_furn.add_cyl_u(13.20, 20.60, 2.42, 2.58, 0.055, "VM_PipeRed", segs=12)
    g_furn.add_cyl_u(13.20, 20.60, 2.58, 2.58, 0.055, "VM_PipeBlue", segs=12)
    # Electrical Switchgear & Illuminated BMS Negative-Pressure Differential Control Cabinet (NE Mech corner)
    g_furn.add_box(21.32, 21.92, 2.38, 3.68, Z_FLR + 0.01, Z_FLR + 2.15, "VM_CabGrey")
    g_furn.add_quad_uv("V", 21.308, -1, 2.65, 3.40, Z_FLR + 1.25, Z_FLR + 1.85, "VM_BMSDisplay")
    # Recessed central stainless floor trench drain grate down mechanical aisle (uniform VM_MechFloor!)
    g_furn.add_box(16.90, 17.26, -5.60, 2.80, Z_FLR + 0.008, Z_FLR + 0.016, "VM_Stainless")
    # Bright Industrial Mechanical Room LED Troffers
    add_ceiling_troffer(g_furn, "LT_Mech_1", 17.08, -5.60, Z_CLG, power=260.0, size=(1.16, 0.56))
    add_ceiling_troffer(g_furn, "LT_Mech_2", 17.08, -1.40, Z_CLG, power=260.0, size=(1.16, 0.56))
    add_ceiling_troffer(g_furn, "LT_Mech_3", 17.08,  2.60, Z_CLG, power=260.0, size=(1.16, 0.56))

# ==============================================================================
# 7. SCENE ASSEMBLY, 3D MESH SIGNAGE, NATIVE CYCLES LIGHTS & CLEAN SAVE
# ==============================================================================
def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    scene.unit_settings.system = "METRIC"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    build_materials()
    LIGHTS_SPEC.clear()

    g_shell = MeshGroup("VMIF_ExteriorShell")
    g_roof  = MeshGroup("VMIF_Roofs")
    g_trim  = MeshGroup("VMIF_ArchitecturalTrim")
    g_glass = MeshGroup("VMIF_Glazing")
    g_int   = MeshGroup("VMIF_InteriorStructure")
    g_furn  = MeshGroup("VMIF_InteriorFurnishings")

    build_exterior(g_shell, g_roof, g_trim, g_glass)
    build_interior(g_int, g_furn, g_glass)

    objs = []
    for grp in (g_shell, g_roof, g_trim, g_glass, g_int, g_furn):
        objs.append(grp.finalize(coll, root))

    # Crisp 3D Extruded Mesh Signage (converted from Blender built-in font -> pure MESH, zero font datablocks!)
    # North Facade Parapet Signboard: "VETERINARY MEDICINE ISOLATION FACILITY"
    sign1 = add_3d_sign_mesh(
        coll, root, "VETERINARY MEDICINE ISOLATION FACILITY",
        u_c=17.10, v_plane=VN + 0.082, z_c=4.06, size=0.31, extrude=0.024,
        facing="N", mat_name="VM_GoldMetal", obj_name="VMIF_Sign_NorthHeader"
    )
    # West Animal Receiving Bay Plaque: "VMIF  LARGE ANIMAL RECEIVING" mounted directly on sunlit front fascia of West Canopy!
    sign2 = add_3d_sign_mesh(
        coll, root, "VMIF  LARGE ANIMAL RECEIVING",
        u_c=-1.468, v_plane=5.22, z_c=3.32, size=0.145, extrude=0.016,
        facing="W", mat_name="VM_GoldMetal", obj_name="VMIF_Sign_WestReceiving"
    )
    objs.extend([sign1, sign2])

    # Purge ALL leftover curve/font datablocks so saved .blend has ZERO font objects and ZERO font datablocks!
    for cv in list(bpy.data.curves):
        bpy.data.curves.remove(cv)
    for ft in list(bpy.data.fonts):
        bpy.data.fonts.remove(ft)

    # Instantiate 100% Native Invisible Cycles AREA Lights aligned strictly beneath ceiling troffers
    for name, (lu, lv, lz), (sx, sy), power, col in LIGHTS_SPEC:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = power
        ldata.color = col
        ldata.spread = math.radians(150.0)
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = uv_to_world(lu, lv, lz)
        lobj.rotation_euler = (0.0, 0.0, THETA)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        coll.objects.link(lobj)
        lobj.parent = root

    # Custom metadata properties documenting exact campus world coordinate restoration
    scene["building_id"] = ASSET_ID
    scene["coordinate_space"] = "campus_world_m_identity"
    scene["source_gis"] = "Purdue BuildingShapesZip4 VMIF (402 S University St, GlobalID {3F2DAB32-C1BF-4A2B-8C89-4AB9BA50A014})"
    coll["building_id"] = ASSET_ID
    coll["coordinate_space"] = "campus_world_m_identity"

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(objs)} meshes: {tot_v} verts / {tot_f} faces, {len(LIGHTS_SPEC)} native lights, 1 root empty)")

if __name__ == "__main__":
    build_all()
