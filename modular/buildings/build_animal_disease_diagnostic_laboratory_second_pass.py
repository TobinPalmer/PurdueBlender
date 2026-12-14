"""
Willie M. Reed Animal Disease Diagnostic Laboratory (ADDL) — Second-Pass Builder
Rank 168 | Asset ID: animal_disease_diagnostic_laboratory | Purdue ArcGIS FID 241
Address: 406 S. University Street, West Lafayette, IN 47907
Photographic revision. Interior arrangements are architectural approximations.
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector, Matrix

# ==============================================================================
# 1. EXACT ASSET CONTRACT & LOCAL COORDINATE SYSTEM (GIS FID 241)
# ==============================================================================
ASSET_ID = "animal_disease_diagnostic_laboratory"
SCENE_NAME = "Scene"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Exact GIS polygon weighted grid orientation (-1.4589 deg) in local centroid space
THETA = math.radians(-1.4589)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def uv_to_local(u: float, v: float, z: float = 0.0) -> Vector:
    x = u * COS_T - v * SIN_T
    y = u * SIN_T + v * COS_T
    return Vector((x, y, z))

# Vertical Architectural Datums (meters, grade Z=0.00 -> High-Plume Stacks Z=17.72)
Z_GRADE   = 0.00
Z_1F      = 0.36   # 1F finished floor (limestone water-table plinth)
Z_1C      = 4.10   # 1F acoustic ceiling / necropsy ceiling (3.74 m clear)
Z_2F      = 4.50   # 2F finished floor (diagnostic labs + BSL-3 wing)
Z_2C      = 8.10   # 2F ceiling (3.60 m clear)
Z_3F      = 8.50   # 3F finished floor (pathology, admin, imaging; also SE/West wing roof deck)
Z_3C      = 12.10  # 3F ceiling (3.60 m clear)
Z_ROOF    = 12.60  # Main 3-story roof EPDM membrane
Z_PARAPET = 13.45  # Main 3-story parapet coping top
Z_WING_PAR = 9.35  # 2-story SE BSL-3 & West Pavilion parapet coping top
Z_PH_FLR  = 12.80  # Rooftop mechanical/HEPA penthouse slab
Z_PH_CLG  = 15.65  # Penthouse interior ceiling (2.85 m clear)
Z_PH_ROOF = 15.90  # Penthouse roof membrane
Z_PH_PAR  = 16.12  # Penthouse coping top (high-plume stacks rise boldly 1.60 m above to Z=17.72!)
Z_STACK_T = 17.72  # High-plume bio-containment exhaust nozzles (matches baseline 17.724 m)

WALL_T = 0.36      # Exterior masonry + insulated interior drywall assembly
INT_T  = 0.14      # Interior partition wall thickness

# Principal Building Plan Coordinates in Rotated Local (u, v)
U_W, U_E       = -15.20, 13.34
V_S, V_N       = -33.03, 37.52
U_WP_S         = -18.73   # West Pavilion South Bay & 1F Entry Vestibule glass line
U_WP_N         = -19.84   # West Pavilion North Bay overhang / canopy line
V_WP_S, V_WP_M, V_WP_N = -8.70, -1.69, 5.79
U_SE_W, U_SE_E = -2.56, 19.84
V_SE_S, V_SE_N = -36.97, -14.95
U_NE_W, U_NE_E = 1.54, 11.20
V_NE_N         = 40.95

# ==============================================================================
# 2. 100% PORTABLE PROCEDURAL PBR MATERIAL LIBRARY
# ==============================================================================
MATS: dict[str, bpy.types.Material] = {}
LIGHTS_SPEC: list[tuple] = []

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

def _brick_mat(name, c1, c2, mortar, rough=0.86):
    m, nt, bsdf = _new_mat(name, c1, rough=rough, spec=0.25)
    _, mp = _uv_map(nt)
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.5
    bk.offset_frequency = 2
    bk.inputs["Scale"].default_value = 3.2
    bk.inputs["Mortar Size"].default_value = 0.017
    bk.inputs["Mortar Smooth"].default_value = 0.14
    bk.inputs["Bias"].default_value = -0.08
    bk.inputs["Brick Width"].default_value = 0.68
    bk.inputs["Row Height"].default_value = 0.22
    bk.inputs["Color1"].default_value = (*c1, 1.0)
    bk.inputs["Color2"].default_value = (*c2, 1.0)
    bk.inputs["Mortar"].default_value = (*mortar, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.6
    ns.inputs["Detail"].default_value = 5.0
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.22
    nt.links.new(mp.outputs["Vector"], bk.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(bk.outputs["Color"], mx.inputs[6])
    nt.links.new(ns.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.007
    nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

def build_materials():
    MATS.clear()
    # Exterior Masonry & Stone (calibrated for neutral daylight sky strength=0.16, AgX)
    _brick_mat("ADDL_Brick",      (0.068, 0.018, 0.011), (0.125, 0.036, 0.020), (0.22, 0.20, 0.175))
    _brick_mat("ADDL_Brick_BSL3", (0.045, 0.013, 0.009), (0.086, 0.025, 0.015), (0.19, 0.175, 0.155))

    m, nt, bsdf = _new_mat("ADDL_Limestone", (0.38, 0.34, 0.27), rough=0.78, spec=0.28)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2; ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.31, 0.28, 0.22, 1.0)
    cr.color_ramp.elements[1].color = (0.45, 0.41, 0.33, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.09; bp.inputs["Distance"].default_value = 0.005
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Concrete & Roof Membrane
    _new_mat("ADDL_Concrete",     (0.28, 0.275, 0.26), rough=0.86, spec=0.24)
    _new_mat("ADDL_DockConcrete", (0.22, 0.22, 0.21), rough=0.90, spec=0.22)
    m, nt, bsdf = _new_mat("ADDL_EPDM", (0.075, 0.078, 0.084), rough=0.88, spec=0.20)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 3.0; ns.inputs["Detail"].default_value = 5.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.060, 0.063, 0.068, 1.0)
    cr.color_ramp.elements[1].color = (0.096, 0.100, 0.106, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    _new_mat("ADDL_WalkPad",      (0.032, 0.034, 0.038), rough=0.92, spec=0.18)

    # Architectural Metals, Louvers & Signage
    _new_mat("ADDL_Canopy", (0.089, 0.049, 0.032), rough=0.58, metal=0.20)
    _new_mat("ADDL_BronzeAnod",   (0.042, 0.034, 0.028), rough=0.34, metal=0.84)
    _new_mat("ADDL_PenthouseMet", (0.28, 0.30, 0.32), rough=0.44, metal=0.72)
    _new_mat("ADDL_LouverDark",   (0.065, 0.070, 0.078), rough=0.46, metal=0.78)
    _new_mat("ADDL_GalvSteel",    (0.46, 0.48, 0.50), rough=0.38, metal=0.85)
    _new_mat("ADDL_Stainless",    (0.66, 0.69, 0.72), rough=0.24, metal=0.93)
    _new_mat("ADDL_Chrome",       (0.84, 0.86, 0.88), rough=0.10, metal=0.97)
    _new_mat("ADDL_BrushedAlum",  (0.76, 0.78, 0.80), rough=0.22, metal=0.92)
    _new_mat("ADDL_PurdueGold",   (0.68, 0.52, 0.18), rough=0.26, metal=0.90)
    _new_mat("ADDL_DockDoor",     (0.56, 0.55, 0.52), rough=0.42, metal=0.45)
    _new_mat("ADDL_SafetyYellow", (0.78, 0.58, 0.03), rough=0.38, spec=0.45)
    _new_mat("ADDL_RubberBlack",  (0.022, 0.022, 0.024), rough=0.86, spec=0.18)
    _new_mat("ADDL_PipeBlue",     (0.05, 0.24, 0.56), rough=0.36, metal=0.35)
    _new_mat("ADDL_PipeRed",      (0.52, 0.06, 0.05), rough=0.36, metal=0.35)
    _new_mat("ADDL_PipeGreen",    (0.08, 0.36, 0.16), rough=0.36, metal=0.35)

    # Clear Architectural Glazing (subtle exterior reflection + 95% shadow pass-through!)
    m, nt, bsdf = _new_mat("ADDL_Glass", (0.86, 0.93, 0.96), rough=0.04, spec=0.65)
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.93, 0.97, 0.99, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.82, 0.90, 0.96, 1.0); gl.inputs["Roughness"].default_value = 0.03
    fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.48
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.32
    m1 = nt.nodes.new("ShaderNodeMixShader"); m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fac"], mm.inputs[0]); nt.links.new(mm.outputs["Value"], m1.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], m1.inputs[1]); nt.links.new(gl.outputs["BSDF"], m1.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], m2.inputs["Fac"])
    nt.links.new(m1.outputs["Shader"], m2.inputs[1]); nt.links.new(tr.outputs["BSDF"], m2.inputs[2])
    nt.links.new(m2.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # Interior Finishes (Drywall, Lab Epoxy, Terrazzo, Tile, Acoustic Ceiling, Wood)
    _new_mat("ADDL_Drywall",      (0.76, 0.75, 0.72), rough=0.82, spec=0.22)
    _new_mat("ADDL_AccentWall",   (0.20, 0.25, 0.30), rough=0.76, spec=0.24)
    _new_mat("ADDL_EpoxyWall",    (0.70, 0.75, 0.77), rough=0.38, spec=0.40)
    _new_mat("ADDL_IntTrim",      (0.80, 0.80, 0.78), rough=0.40, spec=0.35)
    _new_mat("ADDL_CeilingTile",  (0.78, 0.78, 0.76), rough=0.86, spec=0.18)
    _new_mat("ADDL_GridMetal",    (0.68, 0.69, 0.70), rough=0.38, metal=0.55)

    # Terrazzo Lobby & Corridor Floor
    m, nt, bsdf = _new_mat("ADDL_Terrazzo", (0.58, 0.56, 0.52), rough=0.24, spec=0.50)
    _, mp = _uv_map(nt, (3.5, 3.5, 1.0))
    vr = nt.nodes.new("ShaderNodeTexVoronoi"); vr.inputs["Scale"].default_value = 24.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.36, 0.34, 0.31, 1.0)
    cr.color_ramp.elements[1].position = 0.45; cr.color_ramp.elements[1].color = (0.64, 0.62, 0.58, 1.0)
    nt.links.new(mp.outputs["Vector"], vr.inputs["Vector"])
    nt.links.new(vr.outputs["Color"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # Lab VCT / Seamless Epoxy Floors
    _new_mat("ADDL_LabFloor",     (0.46, 0.49, 0.51), rough=0.34, spec=0.40)
    _new_mat("ADDL_NecropsyFloor",(0.36, 0.39, 0.41), rough=0.42, spec=0.36)
    _new_mat("ADDL_BSL3Floor",    (0.38, 0.46, 0.48), rough=0.30, spec=0.42)
    _new_mat("ADDL_CarpetOffice", (0.22, 0.25, 0.29), rough=0.92, spec=0.18)
    _new_mat("ADDL_MechFloor",    (0.24, 0.25, 0.26), rough=0.84, spec=0.22)

    # Restroom Ceramic Tile
    m, nt, bsdf = _new_mat("ADDL_TileFloor", (0.52, 0.54, 0.55), rough=0.36)
    _, mp = _uv_map(nt)
    tk = nt.nodes.new("ShaderNodeTexBrick")
    tk.offset = 0.0; tk.inputs["Scale"].default_value = 3.0; tk.inputs["Mortar Size"].default_value = 0.015
    tk.inputs["Brick Width"].default_value = 0.5; tk.inputs["Row Height"].default_value = 0.5
    tk.inputs["Color1"].default_value = (0.48, 0.50, 0.52, 1.0); tk.inputs["Color2"].default_value = (0.56, 0.58, 0.59, 1.0)
    tk.inputs["Mortar"].default_value = (0.28, 0.29, 0.30, 1.0)
    nt.links.new(mp.outputs["Vector"], tk.inputs["Vector"])
    nt.links.new(tk.outputs["Color"], bsdf.inputs["Base Color"])

    # Wood, Casework, Lab Epoxy Tops, Fabrics, Porcelain, Screens
    def _wood(name, c1, c2, rough=0.34):
        m, nt, bsdf = _new_mat(name, c1, rough=rough)
        _, mp = _uv_map(nt, (1.5, 14.0, 1.5))
        ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 5.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    _wood("ADDL_OakDoor",      (0.32, 0.20, 0.10), (0.46, 0.30, 0.16), rough=0.36)
    _wood("ADDL_Walnut",       (0.14, 0.075, 0.042), (0.24, 0.135, 0.075), rough=0.30)
    _new_mat("ADDL_LabTop",    (0.055, 0.060, 0.066), rough=0.28, spec=0.45)   # Black chemical-resistant epoxy benchtop
    _new_mat("ADDL_LabCab",    (0.62, 0.65, 0.67), rough=0.38, spec=0.35)      # Powder-coated steel lab casework
    _new_mat("ADDL_LabBlue",   (0.14, 0.26, 0.40), rough=0.40, spec=0.35)
    _new_mat("ADDL_EquipWhite",(0.82, 0.83, 0.84), rough=0.32, spec=0.42)
    _new_mat("ADDL_Porcelain", (0.88, 0.88, 0.87), rough=0.10, spec=0.65)
    _new_mat("ADDL_Mirror",    (0.92, 0.94, 0.95), rough=0.02, metal=0.98)
    _new_mat("ADDL_StallPanel",(0.48, 0.51, 0.54), rough=0.42, spec=0.30)
    _new_mat("ADDL_FabricNavy",(0.08, 0.13, 0.24), rough=0.85)
    _new_mat("ADDL_FabricChar",(0.12, 0.13, 0.15), rough=0.84)
    _new_mat("ADDL_FabricGold",(0.62, 0.47, 0.16), rough=0.80)
    _new_mat("ADDL_Whiteboard",(0.86, 0.87, 0.88), rough=0.14)
    _new_mat("ADDL_ScreenDark",(0.03, 0.04, 0.06), rough=0.14)
    _new_mat("ADDL_LeafGreen", (0.048, 0.135, 0.038), rough=0.62)
    _new_mat("ADDL_LeafDark",  (0.025, 0.082, 0.022), rough=0.66)
    _new_mat("ADDL_LeafOlive", (0.072, 0.155, 0.044), rough=0.58)
    _new_mat("ADDL_SoilDark",  (0.065, 0.045, 0.030), rough=0.94)
    _new_mat("ADDL_Biohazard", (0.76, 0.18, 0.03), rough=0.42)

    # Packed Self-Contained Diagnostic Display & Surveillance Screen Graphics (100% portable!)
    def _make_screen(mat_name, img_name, mode):
        W, H = 512, 320
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u, v = xx / W, yy / H
        img = np.zeros((H, W, 4), dtype=np.float32); img[:, :, 3] = 1.0
        if mode == "map":
            img[:, :, 0] = 0.05; img[:, :, 1] = 0.09; img[:, :, 2] = 0.15
            # Grid lines
            g = ((np.abs((u * 10) % 1.0) < 0.025) | (np.abs((v * 6) % 1.0) < 0.03))
            img[g, 0] = 0.10; img[g, 1] = 0.18; img[g, 2] = 0.28
            # Indiana state silhouette block + surveillance hotspots
            ind = (u > 0.34) & (u < 0.66) & (v > 0.12) & (v < 0.88)
            img[ind, 0] = 0.14; img[ind, 1] = 0.26; img[ind, 2] = 0.36
            for cx, cy, r, col in (
                (0.46, 0.56, 0.045, (0.95, 0.72, 0.12)), (0.54, 0.44, 0.038, (0.92, 0.28, 0.16)),
                (0.49, 0.72, 0.032, (0.20, 0.82, 0.52)), (0.58, 0.26, 0.035, (0.95, 0.72, 0.12)),
            ):
                m_c = ((u - cx)*1.6)**2 + (v - cy)**2 < r*r
                for c in range(3): img[m_c, c] = col[c]
        else:  # pathology slide / digital microscopy screen
            img[:, :, 0] = 0.88; img[:, :, 1] = 0.84; img[:, :, 2] = 0.90
            for cx, cy, rx, ry, col in (
                (0.28, 0.52, 0.14, 0.18, (0.64, 0.28, 0.54)), (0.52, 0.48, 0.18, 0.22, (0.52, 0.20, 0.46)),
                (0.74, 0.56, 0.13, 0.16, (0.68, 0.34, 0.58)), (0.44, 0.64, 0.07, 0.09, (0.26, 0.12, 0.36)),
                (0.62, 0.38, 0.08, 0.10, (0.28, 0.14, 0.38)),
            ):
                m_c = ((u - cx)/rx)**2 + ((v - cy)/ry)**2 < 1.0
                for c in range(3): img[m_c, c] = col[c]
            # Dark UI sidebar
            bar = u < 0.14
            img[bar, 0] = 0.08; img[bar, 1] = 0.10; img[bar, 2] = 0.14
        bimg = bpy.data.images.new(img_name, width=W, height=H, alpha=True)
        bimg.pixels.foreach_set(img.ravel())
        bimg.pack()
        m, nt, bsdf = _new_mat(mat_name, (0.5, 0.5, 0.5), rough=0.22)
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bimg; tx.extension = "EXTEND"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["UV"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.65

    _make_screen("ADDL_ScreenMap",   "ADDL_Img_SurveillanceMap", "map")
    _make_screen("ADDL_ScreenSlide", "ADDL_Img_DigitalPathology", "slide")

    # Emissive Luminaires (paired with invisible Cycles AREA lights)
    m, nt, bsdf = _new_mat("ADDL_LEDLens", (0.98, 0.99, 1.00), rough=0.18)
    bsdf.inputs["Emission Color"].default_value = (0.97, 0.98, 1.00, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.2

    m, nt, bsdf = _new_mat("ADDL_LEDWarm", (1.00, 0.95, 0.86), rough=0.20)
    bsdf.inputs["Emission Color"].default_value = (1.00, 0.93, 0.80, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.5

# ==============================================================================
# 3. FAST BMesh ACCUMULATOR WITH TRIPLANAR LOCAL-UV & ZERO-OVERLAP WALLS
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
                u = co.x * COS_T + co.y * SIN_T
                v = -co.x * SIN_T + co.y * COS_T
                z = co.z
                if az >= ax and az >= ay:
                    lp[uv_l].uv = (u, v)
                elif ax >= ay:
                    lp[uv_l].uv = (v, z)
                else:
                    lp[uv_l].uv = (u, z)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat: str, face_mats: dict[str, str] | None = None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        pts = [
            uv_to_local(u0, v0, z0), uv_to_local(u1, v0, z0),
            uv_to_local(u1, v1, z0), uv_to_local(u0, v1, z0),
            uv_to_local(u0, v0, z1), uv_to_local(u1, v0, z1),
            uv_to_local(u1, v1, z1), uv_to_local(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        spec = [
            ("D", (0, 3, 2, 1)), ("U", (4, 5, 6, 7)),
            ("S", (0, 1, 5, 4)), ("N", (2, 3, 7, 6)),
            ("W", (3, 0, 4, 7)), ("E", (1, 2, 6, 5)),
        ]
        nf = []
        for tag, idx in spec:
            mname = face_mats.get(tag, mat) if face_mats else mat
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = self._mid(mname)
            nf.append(f)
        self._box_uv(nf)

    def add_cyl(self, uc, vc, z0, z1, r, mat: str, segs: int = 16, r_top: float | None = None):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new(uv_to_local(uc + r * ca, vc + r * sa, z0)))
            vt.append(self.bm.verts.new(uv_to_local(uc + rt * ca, vc + rt * sa, z1)))
        mid = self._mid(mat)
        nf = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; nf.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; nf.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid
            fs.smooth = True
            nf.append(fs)
        self._box_uv(nf)

    def add_pipe_u(self, u0, u1, vc, zc, r, mat: str, segs: int = 20, smooth: bool = True):
        if u1 <= u0 + 1e-5:
            return
        v0s, v1s = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            dv, dz = r * math.cos(a), r * math.sin(a)
            v0s.append(self.bm.verts.new(uv_to_local(u0, vc + dv, zc + dz)))
            v1s.append(self.bm.verts.new(uv_to_local(u1, vc + dv, zc + dz)))
        mid = self._mid(mat)
        nf = []
        f0 = self.bm.faces.new(list(reversed(v0s))); f0.material_index = mid; nf.append(f0)
        f1 = self.bm.faces.new(v1s); f1.material_index = mid; nf.append(f1)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]])
            fs.material_index = mid
            fs.smooth = smooth
            nf.append(fs)
        self._box_uv(nf)

    def add_pipe_v(self, uc, v0, v1, zc, r, mat: str, segs: int = 20, smooth: bool = True):
        if v1 <= v0 + 1e-5:
            return
        v0s, v1s = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            du, dz = r * math.cos(a), r * math.sin(a)
            v0s.append(self.bm.verts.new(uv_to_local(uc + du, v0, zc + dz)))
            v1s.append(self.bm.verts.new(uv_to_local(uc + du, v1, zc + dz)))
        mid = self._mid(mat)
        nf = []
        f0 = self.bm.faces.new(v0s); f0.material_index = mid; nf.append(f0)
        f1 = self.bm.faces.new(list(reversed(v1s))); f1.material_index = mid; nf.append(f1)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([v1s[i], v1s[j], v0s[j], v0s[i]])
            fs.material_index = mid
            fs.smooth = smooth
            nf.append(fs)
        self._box_uv(nf)

    def add_quad_uv_mapped(self, p0, p1, p2, p3, mat: str):
        vs = [self.bm.verts.new(uv_to_local(*p)) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = self._mid(mat)
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv_layer].uv = uv

    def add_sphere(self, uc, vc, zc, r, mat: str, segs: int = 12, rings: int = 8, smooth: bool = True, scale_xyz=(1.0, 1.0, 1.0)):
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=r)
        vs = res["verts"]
        c_loc = uv_to_local(uc, vc, zc)
        sx, sy, sz = scale_xyz
        for v in vs:
            v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz)) + c_loc
        mid = self._mid(mat)
        fs = list({f for v in vs for f in v.link_faces})
        for f in fs:
            f.material_index = mid
            f.smooth = smooth
        self._box_uv(fs)

    def add_botanical_foliage(self, uc, vc, z_base, radius: float, height: float, seed: int = 0):
        """Layered multi-cluster smooth botanical foliage (natural dark/olive/forest green variation — ZERO crude low-poly balls!)."""
        mats = ("ADDL_LeafDark", "ADDL_LeafGreen", "ADDL_LeafOlive")
        n_layers = 4
        for ly in range(n_layers):
            t = ly / (n_layers - 1)
            z_l = z_base + height * (0.18 + 0.72 * t)
            ring_r = radius * (0.58 if ly in (1, 2) else (0.42 if ly == 0 else 0.14))
            n_cl = 6 if ly in (1, 2) else (5 if ly == 0 else 3)
            for k in range(n_cl):
                ang = (2.0 * math.pi * k / n_cl) + ly * 0.65 + seed * 0.37
                ru = uc + ring_r * math.cos(ang) * (0.85 + 0.25 * ((k + seed) % 3) / 2.0)
                rv = vc + ring_r * math.sin(ang) * (0.85 + 0.25 * ((k + ly) % 3) / 2.0)
                rz = z_l + (0.04 if k % 2 == 0 else -0.03) * height
                rr = radius * (0.34 if ly < 3 else 0.28)
                mt = mats[(ly + k + seed) % 3]
                self.add_sphere(ru, rv, rz, rr, mt, segs=14, rings=9, smooth=True, scale_xyz=(1.15, 0.92, 0.72))

    def add_sloped_ramp_u(self, u0, u1, v0, v1, z_bot, z_u0, z_u1, mat: str):
        """Solid triangular/trapezoidal concrete ramp sloping along U from (u0,z_u0) to (u1,z_u1)."""
        pts = [
            uv_to_local(u0, v0, z_bot), uv_to_local(u1, v0, z_bot),
            uv_to_local(u1, v1, z_bot), uv_to_local(u0, v1, z_bot),
            uv_to_local(u0, v0, z_u0), uv_to_local(u1, v0, z_u1),
            uv_to_local(u1, v1, z_u1), uv_to_local(u0, v1, z_u0),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        mid = self._mid(mat)
        nf = []
        for idx in ((0,3,2,1), (4,5,6,7), (0,1,5,4), (2,3,7,6), (3,0,4,7), (1,2,6,5)):
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = mid
            nf.append(f)
        self._box_uv(nf)

    def add_box_rot_z(self, uc, vc, du, dv, z0, z1, angle_deg: float, mat: str):
        """Box centered at (uc, vc) in (u, v) rotated by angle_deg around Z (for open hinged doors / curved segments)."""
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        hx, hy = du * 0.5, dv * 0.5
        corners = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
        pts = []
        for z in (z0, z1):
            for lx, ly in corners:
                pts.append(uv_to_local(uc + lx*ca - ly*sa, vc + lx*sa + ly*ca, z))
        vs = [self.bm.verts.new(p) for p in pts]
        mid = self._mid(mat)
        nf = []
        for idx in ((0,3,2,1), (4,5,6,7), (0,1,5,4), (2,3,7,6), (3,0,4,7), (1,2,6,5)):
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = mid
            nf.append(f)
        self._box_uv(nf)

    def add_sloped_bar_u(self, u0, z0, u1, z1, v0, v1, h_z, mat: str):
        """Continuous sloped steel stringer or handrail running along U from (u0,z0) to (u1,z1)."""
        pts = [
            uv_to_local(u0, v0, z0), uv_to_local(u1, v0, z1),
            uv_to_local(u1, v1, z1), uv_to_local(u0, v1, z0),
            uv_to_local(u0, v0, z0 + h_z), uv_to_local(u1, v0, z1 + h_z),
            uv_to_local(u1, v1, z1 + h_z), uv_to_local(u0, v1, z0 + h_z),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        mid = self._mid(mat)
        nf = []
        for idx in ((0,3,2,1), (4,5,6,7), (0,1,5,4), (2,3,7,6), (3,0,4,7), (1,2,6,5)):
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = mid
            nf.append(f)
        self._box_uv(nf)

    def add_wall_openings(self, axis: str, fixed0: float, thick: float,
                          s0: float, s1: float, z0: float, z1: float,
                          openings: list[tuple[float, float, float, float]],
                          mat: str, face_mats: dict[str, str] | None = None,
                          end_mat: str | None = None,
                          end_mat_low: str | None = None, end_mat_high: str | None = None):
        """Build a solid wall along axis ('U' or 'V') punched cleanly by rectangular openings.
        Outer wall ends (s==s0, s==s1) use end_mat_low / end_mat_high (falling back to end_mat)
        so exterior corners stay seamless brick while interior stepped corners are 100% drywall!"""
        low_tag, high_tag = ("W", "E") if axis == "U" else ("S", "N")
        em_lo = end_mat_low if end_mat_low is not None else end_mat
        em_hi = end_mat_high if end_mat_high is not None else end_mat
        def _fm_for(a, b):
            if not face_mats or (em_lo is None and em_hi is None):
                return face_mats
            fm = dict(face_mats)
            if em_lo is not None and abs(a - s0) < 1e-4:
                fm[low_tag] = em_lo
            if em_hi is not None and abs(b - s1) < 1e-4:
                fm[high_tag] = em_hi
            return fm
        ops = sorted([op for op in openings if op[1] > s0 + 1e-4 and op[0] < s1 - 1e-4 and op[3] > z0 + 1e-4 and op[2] < z1 - 1e-4],
                     key=lambda x: (x[0], x[2]))
        if not ops:
            fm = _fm_for(s0, s1)
            if axis == "U":
                self.add_box(s0, s1, fixed0, fixed0 + thick, z0, z1, mat, fm)
            else:
                self.add_box(fixed0, fixed0 + thick, s0, s1, z0, z1, mat, fm)
            return
        xs = sorted({s0, s1} | {max(s0, min(s1, op[0])) for op in ops} | {max(s0, min(s1, op[1])) for op in ops})
        for i in range(len(xs) - 1):
            a, b = xs[i], xs[i + 1]
            if b <= a + 1e-4:
                continue
            mid_s = 0.5 * (a + b)
            z_cuts = sorted([(max(z0, op[2]), min(z1, op[3])) for op in ops if op[0] <= mid_s <= op[1]])
            merged = []
            for za, zb in z_cuts:
                if merged and za <= merged[-1][1] + 1e-4:
                    merged[-1] = (merged[-1][0], max(merged[-1][1], zb))
                else:
                    merged.append((za, zb))
            fm = _fm_for(a, b)
            cur = z0
            for za, zb in merged:
                if za > cur + 1e-4:
                    if axis == "U":
                        self.add_box(a, b, fixed0, fixed0 + thick, cur, za, mat, fm)
                    else:
                        self.add_box(fixed0, fixed0 + thick, a, b, cur, za, mat, fm)
                cur = max(cur, zb)
            if cur < z1 - 1e-4:
                if axis == "U":
                    self.add_box(a, b, fixed0, fixed0 + thick, cur, z1, mat, fm)
                else:
                    self.add_box(fixed0, fixed0 + thick, a, b, cur, z1, mat, fm)

    def finalize(self, coll, root):
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.normal_update()
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mn in self.mat_list:
            mesh.materials.append(MATS[mn])
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = root
        return obj

# ==============================================================================
# 4. SMOOTH 3D EXTRUDED TYPOGRAPHY (CONVERTED TO MESH, FONT DATABLOCK DELETED!)
# ==============================================================================
def add_3d_text_to_group(grp: MeshGroup, text: str, u: float, v: float, z: float,
                         facing: str, size: float, depth: float, mat: str, align_x: str = "CENTER"):
    """Create crisp extruded 3D lettering using Blender's built-in font, convert to mesh,
    merge into MeshGroup, and immediately delete temporary font object & curve datablock."""
    fc = bpy.data.curves.new("_tmp_font", type="FONT")
    fc.body = text
    fc.size = size
    fc.extrude = depth * 0.5
    fc.bevel_depth = min(0.0025, depth * 0.12)
    fc.bevel_resolution = 1
    fc.resolution_u = 4
    fc.align_x = align_x
    fc.align_y = "CENTER"
    fo = bpy.data.objects.new("_tmp_font_obj", fc)
    bpy.context.scene.collection.objects.link(fo)
    # Orient text in local (u, v, z): default font lies in XY facing +Z
    if facing == "W":       # Face -U (West)
        rot_local = Matrix.Rotation(math.radians(-90.0), 4, "Z") @ Matrix.Rotation(math.radians(90.0), 4, "X")
    elif facing == "E":     # Face +U (East)
        rot_local = Matrix.Rotation(math.radians(90.0), 4, "Z") @ Matrix.Rotation(math.radians(90.0), 4, "X")
    elif facing == "S":     # Face -V (South)
        rot_local = Matrix.Rotation(math.radians(90.0), 4, "X")
    else:                   # Face +V (North)
        rot_local = Matrix.Rotation(math.radians(180.0), 4, "Z") @ Matrix.Rotation(math.radians(90.0), 4, "X")
    rot_grid = Matrix.Rotation(THETA, 4, "Z")
    fo.matrix_world = Matrix.Translation(uv_to_local(u, v, z)) @ rot_grid @ rot_local
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = fo.evaluated_get(dg)
    tmp_mesh = bpy.data.meshes.new_from_object(ev)
    bm_t = bmesh.new()
    bm_t.from_mesh(tmp_mesh)
    bmesh.ops.transform(bm_t, matrix=fo.matrix_world, verts=bm_t.verts)
    mid = grp._mid(mat)
    vmap = [grp.bm.verts.new(vt.co) for vt in bm_t.verts]
    nf = []
    for f in bm_t.faces:
        try:
            fnew = grp.bm.faces.new([vmap[vt.index] for vt in f.verts])
            fnew.material_index = mid
            nf.append(fnew)
        except ValueError:
            pass
    grp._box_uv(nf)
    bm_t.free()
    bpy.data.meshes.remove(tmp_mesh)
    bpy.data.objects.remove(fo, do_unlink=True)
    bpy.data.curves.remove(fc)

# ==============================================================================
# 5. ARCHITECTURAL WINDOW, DOOR, LIGHTING & ROOF HELPERS
# ==============================================================================
def add_ceiling_light(g_clg: MeshGroup, name: str, u: float, v: float, z_clg: float,
                      power: float = 220.0, size=(0.60, 1.20), warm: bool = False):
    """Physical recessed LED troffer flush beneath ceiling + native invisible Cycles AREA light."""
    su, sv = size
    g_clg.add_box(u - su*0.5, u + su*0.5, v - sv*0.5, v + sv*0.5, z_clg - 0.030, z_clg - 0.014, "ADDL_GridMetal")
    g_clg.add_box(u - su*0.44, u + su*0.44, v - sv*0.46, v + sv*0.46, z_clg - 0.044, z_clg - 0.030,
                  "ADDL_LEDWarm" if warm else "ADDL_LEDLens")
    col = (1.0, 0.94, 0.84) if warm else (0.97, 0.985, 1.0)
    LIGHTS_SPEC.append((name, (u, v, z_clg - 0.070), (su * 0.85, sv * 0.85), power, col))

def add_window_unit(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_out: float,
                    out_dir: int, s0: float, s1: float, z0: float, z1: float,
                    panes: int = 3, transom_z: float | None = None):
    """Recessed architectural ribbon window: limestone sill & lintel outside, dark bronze
    anodized frame + mullions, clear glazing, and interior white wood stool/trim (ZERO overlaps!)."""
    # Wall occupies [wall_out, wall_out + WALL_T] if out_dir == -1 else [wall_out - WALL_T, wall_out]
    t_out = wall_out
    t_in  = wall_out - out_dir * WALL_T
    # Ordered transverse coords from outer to inner
    def _span(d0, d1):
        # d=0 is outer face, d=WALL_T is inner face
        a = t_out - out_dir * d0
        b = t_out - out_dir * d1
        return (min(a, b), max(a, b))

    def _box(sa, sb, d0, d1, za, zb, mat, target=g_trim):
        fa, fb = _span(d0, d1)
        if axis == "U":
            target.add_box(sa, sb, fa, fb, za, zb, mat)
        else:
            target.add_box(fa, fb, sa, sb, za, zb, mat)

    # Exterior Limestone Sill (projects 65 mm outside wall, sits strictly below opening z0)
    _box(s0 - 0.08, s1 + 0.08, -0.065, 0.00, z0 - 0.11, z0 - 0.006, "ADDL_Limestone")
    # Exterior Limestone Lintel header (projects 35 mm outside wall, sits strictly above z1)
    _box(s0 - 0.08, s1 + 0.08, -0.035, 0.00, z1 + 0.006, z1 + 0.14, "ADDL_Limestone")

    # Outer Bronze Frame Perimeter (recessed cleanly 0.05..0.19 m inside opening, 8 mm clear of masonry reveals!)
    f_t = 0.055
    _box(s0 + 0.008, s1 - 0.008, 0.05, 0.19, z0 + 0.008, z0 + f_t, "ADDL_BronzeAnod")
    _box(s0 + 0.008, s1 - 0.008, 0.05, 0.19, z1 - f_t, z1 - 0.008, "ADDL_BronzeAnod")
    _box(s0 + 0.008, s0 + f_t, 0.05, 0.19, z0 + f_t, z1 - f_t, "ADDL_BronzeAnod")
    _box(s1 - f_t, s1 - 0.008, 0.05, 0.19, z0 + f_t, z1 - f_t, "ADDL_BronzeAnod")

    # Interior Painted Wood Window Stool (strictly inside opening 0.20..WALL_T + 0.03)
    _box(s0 - 0.04, s1 + 0.04, 0.20, WALL_T + 0.032, z0 + 0.008, z0 + 0.042, "ADDL_IntTrim")

    # Vertical Bronze Mullions
    inner_w = (s1 - f_t) - (s0 + f_t)
    if panes > 1:
        for k in range(1, panes):
            sm = (s0 + f_t) + inner_w * k / panes
            _box(sm - 0.024, sm + 0.024, 0.06, 0.18, z0 + f_t, z1 - f_t, "ADDL_BronzeAnod")

    # Optional Horizontal Transom Bar
    tz_use = transom_z if (transom_z and z0 + f_t + 0.20 < transom_z < z1 - f_t - 0.15) else None
    if tz_use:
        for k in range(panes):
            pa = (s0 + f_t) + inner_w * k / panes + (0.024 if k > 0 else 0.0)
            pb = (s0 + f_t) + inner_w * (k + 1) / panes - (0.024 if k < panes - 1 else 0.0)
            _box(pa, pb, 0.06, 0.18, tz_use - 0.022, tz_use + 0.022, "ADDL_BronzeAnod")

    # Clear Architectural Glazing Panes (centered at d = 0.11..0.13 m, 20 mm glass unit)
    z_bands = [(z0 + f_t, tz_use - 0.022), (tz_use + 0.022, z1 - f_t)] if tz_use else [(z0 + f_t, z1 - f_t)]
    for k in range(panes):
        pa = (s0 + f_t) + inner_w * k / panes + (0.024 if k > 0 else 0.0)
        pb = (s0 + f_t) + inner_w * (k + 1) / panes - (0.024 if k < panes - 1 else 0.0)
        for za, zb in z_bands:
            _box(pa + 0.002, pb - 0.002, 0.11, 0.13, za + 0.002, zb - 0.002, "ADDL_Glass", target=g_glass)

def add_framed_door(g_door: MeshGroup, g_glass: MeshGroup, axis: str, fixed0: float, thick: float,
                    s0: float, s1: float, z0: float, z1: float,
                    leaf_mat: str = "ADDL_OakDoor", frame_mat: str = "ADDL_BronzeAnod",
                    vision_lite: bool = True, double_leaf: bool = False):
    """Interior/service door with jambs, header, solid leaf (or double leaves), vision glass & lever handles on BOTH sides."""
    ft = 0.045
    def _box(sa, sb, fa, fb, za, zb, mat, target=g_door):
        if axis == "U":
            target.add_box(sa, sb, fa, fb, za, zb, mat)
        else:
            target.add_box(fa, fb, sa, sb, za, zb, mat)

    # Hollow-metal door frame (8 mm inset from wall cutout faces -> ZERO SAT overlap!)
    _box(s0 + 0.008, s0 + ft, fixed0 - 0.012, fixed0 + thick + 0.012, z0 + 0.005, z1 - 0.008, frame_mat)
    _box(s1 - ft, s1 - 0.008, fixed0 - 0.012, fixed0 + thick + 0.012, z0 + 0.005, z1 - 0.008, frame_mat)
    _box(s0 + ft, s1 - ft, fixed0 - 0.012, fixed0 + thick + 0.012, z1 - ft, z1 - 0.008, frame_mat)

    mid_f = fixed0 + thick * 0.5
    la, lb = mid_f - 0.024, mid_f + 0.024
    leaves = [(s0 + ft + 0.004, 0.5*(s0 + s1) - 0.004), (0.5*(s0 + s1) + 0.004, s1 - ft - 0.004)] if double_leaf else [(s0 + ft + 0.004, s1 - ft - 0.004)]

    for idx_l, (ds0, ds1) in enumerate(leaves):
        dw = ds1 - ds0
        if vision_lite and dw > 0.65:
            # Punch clean vision lite glass in upper quarter of door leaf!
            vx0 = ds1 - 0.28 if idx_l == 0 else ds0 + 0.12
            vx1 = vx0 + 0.16
            vz0, vz1 = z0 + 1.18, z1 - ft - 0.20
            _box(ds0, vx0, la, lb, z0 + 0.008, z1 - ft - 0.004, leaf_mat)
            _box(vx1, ds1, la, lb, z0 + 0.008, z1 - ft - 0.004, leaf_mat)
            _box(vx0, vx1, la, lb, z0 + 0.008, vz0, leaf_mat)
            _box(vx0, vx1, la, lb, vz1, z1 - ft - 0.004, leaf_mat)
            _box(vx0 + 0.004, vx1 - 0.004, mid_f - 0.006, mid_f + 0.006, vz0 + 0.004, vz1 - 0.004, "ADDL_Glass", target=g_glass)
        else:
            _box(ds0, ds1, la, lb, z0 + 0.008, z1 - ft - 0.004, leaf_mat)
        # Stainless lever handles on BOTH sides of door leaf!
        hs = (ds1 - 0.10) if (not double_leaf or idx_l == 0) else (ds0 + 0.10)
        hz = z0 + 0.96
        for side in (-1, 1):
            base_f = lb if side > 0 else la
            # Rose escutcheon
            _box(hs - 0.032, hs + 0.032, min(base_f, base_f + side*0.014), max(base_f, base_f + side*0.014), hz - 0.032, hz + 0.032, "ADDL_Stainless")
            # Spindle + horizontal lever bar
            _box(hs - 0.012, hs + 0.012, min(base_f + side*0.014, base_f + side*0.052), max(base_f + side*0.014, base_f + side*0.052), hz - 0.012, hz + 0.012, "ADDL_Chrome")
            l_dir = -1 if (not double_leaf or idx_l == 0) else 1
            _box(min(hs, hs + l_dir*0.12), max(hs, hs + l_dir*0.12),
                 min(base_f + side*0.044, base_f + side*0.062), max(base_f + side*0.044, base_f + side*0.062),
                 hz - 0.012, hz + 0.012, "ADDL_Chrome")

def add_overhead_dock_door(g_door: MeshGroup, g_glass: MeshGroup, g_trim: MeshGroup,
                           u_wall_out: float, v0: float, v1: float, z0: float, z1: float):
    """Outward-facing industrial overhead sectional steel loading-dock door with vision lites,
    heavy black rubber dock bumpers, steel dock leveler plate, and yellow safety bollards."""
    # Recessed door panels inside wall opening (outer face at u_wall_out - 0.08)
    u_a, u_b = u_wall_out - 0.16, u_wall_out - 0.08
    # Steel jambs & header
    g_trim.add_box(u_wall_out - 0.24, u_wall_out - 0.01, v0 + 0.008, v0 + 0.07, z0 + 0.008, z1 - 0.008, "ADDL_GalvSteel")
    g_trim.add_box(u_wall_out - 0.24, u_wall_out - 0.01, v1 - 0.07, v1 - 0.008, z0 + 0.008, z1 - 0.008, "ADDL_GalvSteel")
    g_trim.add_box(u_wall_out - 0.24, u_wall_out - 0.01, v0 + 0.07, v1 - 0.07, z1 - 0.07, z1 - 0.008, "ADDL_GalvSteel")
    # 5 horizontal insulated steel door sections with recessed black rubber weatherseal backing (ZERO open daylight slits!)
    n_sec = 5
    h_tot = (z1 - 0.07) - (z0 + 0.01)
    sh = h_tot / n_sec
    # Continuous bottom weatherseal rubber sweep
    g_door.add_box(u_a + 0.018, u_b - 0.018, v0 + 0.075, v1 - 0.075, z0 + 0.002, z0 + 0.019, "ADDL_RubberBlack")
    for k in range(n_sec):
        za = z0 + 0.01 + k * sh + 0.008
        zb = z0 + 0.01 + (k + 1) * sh - 0.008
        if k > 0:
            # Recessed dark rubber joint gasket bridging 16 mm panel seam light-tight!
            g_door.add_box(u_a + 0.018, u_b - 0.018, v0 + 0.075, v1 - 0.075, za - 0.016, za, "ADDL_RubberBlack")
        if k == 3:  # Row 4 has 3 vision glass lites!
            n_l = 3
            lw = (v1 - v0 - 0.16) / n_l
            cur_v = v0 + 0.075
            for j in range(n_l):
                ga = v0 + 0.08 + j * lw + 0.14
                gb = v0 + 0.08 + (j + 1) * lw - 0.14
                g_door.add_box(u_a, u_b, cur_v, ga, za, zb, "ADDL_DockDoor")
                g_door.add_box(u_a, u_b, ga, gb, za, za + 0.12, "ADDL_DockDoor")
                g_door.add_box(u_a, u_b, ga, gb, zb - 0.12, zb, "ADDL_DockDoor")
                g_glass.add_box(u_a + 0.03, u_a + 0.05, ga + 0.006, gb - 0.006, za + 0.124, zb - 0.124, "ADDL_Glass")
                cur_v = gb
            g_door.add_box(u_a, u_b, cur_v, v1 - 0.075, za, zb, "ADDL_DockDoor")
        else:
            g_door.add_box(u_a, u_b, v0 + 0.075, v1 - 0.075, za, zb, "ADDL_DockDoor")
    # Top header weatherseal gasket
    g_door.add_box(u_a + 0.018, u_b - 0.018, v0 + 0.075, v1 - 0.075, z1 - 0.078, z1 - 0.068, "ADDL_RubberBlack")
    # Rubber weather dock seal pads framing the overhead sectional door jambs & head
    g_trim.add_box(u_wall_out + 0.008, u_wall_out + 0.14, v0 - 0.14, v0 + 0.01, z0 + 0.02, z1 + 0.10, "ADDL_RubberBlack")
    g_trim.add_box(u_wall_out + 0.008, u_wall_out + 0.14, v1 - 0.01, v1 + 0.14, z0 + 0.02, z1 + 0.10, "ADDL_RubberBlack")
    g_trim.add_box(u_wall_out + 0.008, u_wall_out + 0.14, v0 - 0.14, v1 + 0.14, z1 - 0.01, z1 + 0.14, "ADDL_RubberBlack")
    # Heavy rubber dock bumpers flanking dock edge (at concrete platform edge u = U_SE_E)
    for bv in (v0 + 0.25, v1 - 0.25):
        g_trim.add_box(U_SE_E - 0.01, U_SE_E + 0.09, bv - 0.16, bv + 0.16, 0.72, 1.10, "ADDL_RubberBlack")
    # Steel dock leveler tread plate flush on dock deck
    g_trim.add_box(u_wall_out + 0.15, U_SE_E - 0.02, v0 + 0.45, v1 - 0.45, 1.102, 1.128, "ADDL_GalvSteel")
    # Safety-yellow steel pipe bollards flanking opening outside dock edge
    for bv in (v0 - 0.28, v1 + 0.28):
        g_trim.add_cyl(U_SE_E - 0.18, bv, 1.104, 2.15, 0.075, "ADDL_SafetyYellow", 14)

# ==============================================================================
# 6. EXTERIOR SHELL, LIMESTONE TRIM, GLAZING, ENTRANCE, DOCK & ROOF PENTHOUSE
# ==============================================================================
def build_exterior(g_shell: MeshGroup, g_trim: MeshGroup, g_roof: MeshGroup,
                   g_glass: MeshGroup, g_door: MeshGroup, g_sign: MeshGroup):
    # Precompute clean, non-overlapping ribbon-window bay coordinates per facade
    # Main West Wall (U = U_W = -15.20, outward -U):
    #   North run v = [5.79..37.52], South run v = [-33.03..-8.70], plus 3F above West Pavilion v = [-8.70..5.79]
    w_north_bays = [(8.2, 11.4), (13.6, 16.8), (19.0, 22.2), (25.4, 28.6), (33.4, 36.2)]  # aligned clear of partitions & restrooms!
    w_south_bays = [(-31.8, -28.8), (-27.0, -25.4), (-23.6, -20.4), (-18.8, -16.8)]        # clear of South stair v=-16..-8.8!
    w_mid_3f_bays = [(-7.4, -4.2), (-2.6, +0.6), (+2.2, +5.0)]                            # 3F Conference Room windows!

    # East Main Spine Wall (U = U_E = 13.34, outward +U): v = [-14.95..37.52]
    e_main_bays = [(-13.4, -10.2), (-8.4, -5.2), (-3.4, -0.4), (2.4, 5.6), (7.6, 10.8),
                   (12.8, 16.0), (19.4, 22.6), (24.6, 27.8), (29.8, 33.0), (34.2, 36.4)]
    # 3F East Wall extends all the way south over 2-story SE wing: v = [-33.03..-14.95]
    e_3f_south_bays = [(-31.6, -28.4), (-26.6, -23.4), (-21.6, -18.4)]

    # North Wall (V = V_N = 37.52, outward +V): u = [-15.20..1.54] and [11.20..13.34]
    n_west_bays = [(-13.8, -10.6), (-8.8, -5.6)]
    # North Face of NE Core (V = V_NE_N = 40.95): u = [1.54..11.20] -> Stairwell vertical daylight glazing clear of East half-landing (u>=8.95)!
    ne_core_bays = [(3.0, 5.4), (6.2, 8.6)]

    # South Wall of Main Spine (V = V_S = -33.03, outward -V): u = [-15.20..-2.56] (1F-3F) & [-2.56..13.34] (3F only!)
    s_west_bays = [(-13.6, -10.4), (-8.6, -5.4)]
    s_3f_east_bays = [(1.4, 4.6), (6.4, 9.6)]

    # SE BSL-3 / Necropsy Wing (2 stories, Z = 0.00..9.35):
    #   South wall (V = V_SE_S = -36.97, u = -2.56..19.84): high clerestory windows on 1F necropsy & 2F BSL-3!
    se_south_bays = [(-0.8, 2.2), (4.0, 7.0), (11.6, 14.6), (16.0, 18.4)]
    #   East wall (U = U_SE_E = 19.84, v = -36.97..-14.95): 1F has recessed Loading Dock (v=-30.5..-17.5), 2F has BSL-3 ribbon windows!
    se_east_2f_bays = [(-35.4, -32.4), (-29.4, -26.2), (-23.8, -20.6), (-18.6, -16.2)]

    # West Pavilion (2 stories, Z = 0.00..9.35):
    #   South bay (U = U_WP_S = -18.73, v = -8.70..-1.69): lobby windows (1F) & library windows (2F)
    wp_south_bays = [(-7.8, -5.2), (-4.4, -2.4)]
    #   North bay (U = U_WP_N = -19.84 on 2F; U = U_WP_S = -18.73 on 1F entry vestibule):
    wp_north_2f_bays = [(-0.24, 1.91), (2.34, 4.49)]

    def _win_ops(bays, z_flrs, sill_off=0.98, head_off=3.12):
        res = []
        for zf in z_flrs:
            for sa, sb in bays:
                res.append((sa, sb, zf + sill_off, zf + head_off))
        return res

    # Helper to build an exterior wall cleanly with outer Brick + inner Drywall + recessed Trim reveals + configurable outer/inner ends!
    def _ext_wall(axis, fixed0, s0, s1, z0, z1, ops, out_tag, brick_mat="ADDL_Brick", inner_mat="ADDL_Drywall",
                  end_mat_low=None, end_mat_high=None):
        in_tag = {"W": "E", "E": "W", "S": "N", "N": "S"}[out_tag]
        fm = {out_tag: brick_mat, in_tag: inner_mat, "U": "ADDL_Limestone", "D": "ADDL_Concrete"}
        for k in ("W", "E", "S", "N"):
            if k not in (out_tag, in_tag):
                fm[k] = "ADDL_IntTrim"
        g_shell.add_wall_openings(axis, fixed0, WALL_T, s0, s1, z0, z1, ops, "ADDL_IntTrim",
                                  face_mats=fm, end_mat=brick_mat,
                                  end_mat_low=end_mat_low, end_mat_high=end_mat_high)

    # ---- 1. WATER-TABLE PLINTH (Continuous Indiana Limestone base Z = 0.00..0.342, leaving 18 mm for 1F floor topping!) ----
    Z_PL_TOP = Z_1F - 0.018
    g_trim.add_box(U_W - 0.035, U_E + 0.035, V_S - 0.035, V_N + 0.035, Z_GRADE, Z_PL_TOP, "ADDL_Limestone")
    g_trim.add_box(U_WP_S - 0.035, U_W - 0.035, V_WP_S - 0.035, V_WP_N + 0.035, Z_GRADE, Z_PL_TOP, "ADDL_Limestone")
    g_trim.add_box(U_SE_W - 0.035, U_SE_E + 0.035, V_SE_S - 0.035, V_S - 0.035, Z_GRADE, Z_PL_TOP, "ADDL_Limestone")
    g_trim.add_box(U_E + 0.035, U_SE_E + 0.035, V_S - 0.035, V_SE_N + 0.035, Z_GRADE, Z_PL_TOP, "ADDL_Limestone")
    g_trim.add_box(U_NE_W - 0.035, U_NE_E + 0.035, V_N + 0.035, V_NE_N + 0.035, Z_GRADE, Z_PL_TOP, "ADDL_Limestone")
    # Entry loggia concrete terrace pad (flush beneath entry doors u=-19.84..-18.73, v=-1.69..5.79)
    g_trim.add_box(U_WP_N - 0.035, U_WP_S - 0.035, V_WP_M - 0.035, V_WP_N + 0.035, Z_GRADE, Z_1F - 0.002, "ADDL_Concrete")

    # ---- 2. MAIN 3-STORY LAB SPINE EXTERIOR WALLS (Z = Z_1F..Z_PARAPET) ----
    # West Main Wall — North section (v = V_WP_N..V_N)
    ops = _win_ops(w_north_bays, (Z_1F, Z_2F, Z_3F))
    _ext_wall("V", U_W, V_WP_N, V_N, Z_1F, Z_PARAPET, ops, "W")
    for sa, sb, za, zb in ops:
        add_window_unit(g_trim, g_glass, "V", U_W, -1, sa, sb, za, zb, panes=3, transom_z=zb - 0.55)

    # West Main Wall — South section (v = V_S..V_WP_S):
    #   Split at Z_3F so 1F-2F North end (v = V_WP_S facing inside 1F Lobby & 2F West Study!) is ADDL_Drywall (ZERO raw brick indoors!)
    ops_ws_lo = _win_ops(w_south_bays, (Z_1F, Z_2F))
    _ext_wall("V", U_W, V_S, V_WP_S, Z_1F, Z_3F, ops_ws_lo, "W", end_mat_high="ADDL_Drywall")
    ops_ws_hi = _win_ops(w_south_bays, (Z_3F,))
    _ext_wall("V", U_W, V_S, V_WP_S, Z_3F, Z_PARAPET, ops_ws_hi, "W")
    for sa, sb, za, zb in ops_ws_lo + ops_ws_hi:
        add_window_unit(g_trim, g_glass, "V", U_W, -1, sa, sb, za, zb, panes=3, transom_z=zb - 0.55)

    # West Main Wall — 3F section above 2-story West Pavilion (v = V_WP_S..V_WP_N, Z = Z_3F..Z_PARAPET)
    ops = _win_ops(w_mid_3f_bays, (Z_3F,))
    _ext_wall("V", U_W, V_WP_S, V_WP_N, Z_3F, Z_PARAPET, ops, "W")
    for sa, sb, za, zb in ops:
        add_window_unit(g_trim, g_glass, "V", U_W, -1, sa, sb, za, zb, panes=3, transom_z=zb - 0.55)

    # East Main Spine Wall — North of SE Wing (v = V_SE_N..V_N, Z = Z_1F..Z_PARAPET)
    ops = _win_ops(e_main_bays, (Z_1F, Z_2F, Z_3F))
    _ext_wall("V", U_E - WALL_T, V_SE_N, V_N, Z_1F, Z_PARAPET, ops, "E")
    for sa, sb, za, zb in ops:
        add_window_unit(g_trim, g_glass, "V", U_E, +1, sa, sb, za, zb, panes=3, transom_z=zb - 0.55)

    # East Main Spine Wall — 3F section above 2-story SE Wing (v = V_S..V_SE_N, Z = Z_3F..Z_PARAPET)
    ops = _win_ops(e_3f_south_bays, (Z_3F,))
    _ext_wall("V", U_E - WALL_T, V_S, V_SE_N, Z_3F, Z_PARAPET, ops, "E")
    for sa, sb, za, zb in ops:
        add_window_unit(g_trim, g_glass, "V", U_E, +1, sa, sb, za, zb, panes=3, transom_z=zb - 0.55)

    # North Main Wall — West of NE Core (u = U_W + WALL_T..U_NE_W) & East sliver (u = U_NE_E..U_E - WALL_T)
    ops = _win_ops(n_west_bays, (Z_1F, Z_2F, Z_3F))
    _ext_wall("U", V_N - WALL_T, U_W + WALL_T, U_NE_W, Z_1F, Z_PARAPET, ops, "N")
    for sa, sb, za, zb in ops:
        add_window_unit(g_trim, g_glass, "U", V_N, +1, sa, sb, za, zb, panes=3, transom_z=zb - 0.55)
    _ext_wall("U", V_N - WALL_T, U_NE_E, U_E - WALL_T, Z_1F, Z_PARAPET, [], "N")

    # NE Stairwell & Service Core Tower (u = U_NE_W..U_NE_E, v = V_N..V_NE_N, rises to Z = 15.80 for roof stair headhouse!)
    Z_NE_TOP = 15.80
    ops = _win_ops(ne_core_bays, (Z_1F, Z_2F, Z_3F), sill_off=0.80, head_off=3.20)
    _ext_wall("U", V_NE_N - WALL_T, U_NE_W, U_NE_E, Z_1F, Z_NE_TOP, ops, "N")
    for sa, sb, za, zb in ops:
        add_window_unit(g_trim, g_glass, "U", V_NE_N, +1, sa, sb, za, zb, panes=2, transom_z=zb - 0.60)
    _ext_wall("V", U_NE_W, V_N - WALL_T, V_NE_N - WALL_T, Z_1F, Z_NE_TOP, [], "W")
    _ext_wall("V", U_NE_E - WALL_T, V_N - WALL_T, V_NE_N - WALL_T, Z_1F, Z_NE_TOP, [], "E")
    # South wall of NE headhouse above Main Roof (Z = Z_ROOF..Z_NE_TOP) with roof access door!
    _ext_wall("U", V_N - WALL_T, U_NE_W + WALL_T, U_NE_E - WALL_T, Z_ROOF, Z_NE_TOP, [(4.20, 5.40, Z_ROOF + 0.06, Z_ROOF + 2.26)], "S")
    add_framed_door(g_door, g_glass, "U", V_N - WALL_T, WALL_T, 4.20, 5.40, Z_ROOF + 0.06, Z_ROOF + 2.26, leaf_mat="ADDL_GalvSteel", vision_lite=True)

    # South Main Wall — West of SE Wing (u = U_W + WALL_T..U_SE_W, 1F-3F) & East 3F above SE Wing (u = U_SE_W..U_E - WALL_T, Z=Z_3F..Z_PARAPET)
    ops = _win_ops(s_west_bays, (Z_1F, Z_2F, Z_3F))
    _ext_wall("U", V_S, U_W + WALL_T, U_SE_W, Z_1F, Z_PARAPET, ops, "S")
    for sa, sb, za, zb in ops:
        add_window_unit(g_trim, g_glass, "U", V_S, -1, sa, sb, za, zb, panes=3, transom_z=zb - 0.55)
    ops = _win_ops(s_3f_east_bays, (Z_3F,))
    _ext_wall("U", V_S, U_SE_W, U_E - WALL_T, Z_3F, Z_PARAPET, ops, "S")
    for sa, sb, za, zb in ops:
        add_window_unit(g_trim, g_glass, "U", V_S, -1, sa, sb, za, zb, panes=3, transom_z=zb - 0.55)

    # ---- 3. WEST MAIN PUBLIC ENTRANCE PAVILION (2 Stories, Z = Z_1F..Z_WING_PAR) ----
    # South half (u = U_WP_S..U_W, v = V_WP_S..V_WP_M):
    #   Split at Z_2F so 2F North end (v = V_WP_M facing inside overhanging 2F Study!) is ADDL_Drywall (ZERO raw brick indoors!)
    ops_wp1 = []  # Solid masonry beside the entrance in the west photograph.
    _ext_wall("V", U_WP_S, V_WP_S, V_WP_M, Z_1F, Z_2F, ops_wp1, "W")
    ops_wp2 = _win_ops([(-4.45, -2.72)], (Z_2F,), sill_off=2.15, head_off=3.49)
    _ext_wall("V", U_WP_S, V_WP_S, V_WP_M, Z_2F, Z_WING_PAR, ops_wp2, "W", end_mat_high="ADDL_Drywall")
    for sa, sb, za, zb in ops_wp1 + ops_wp2:
        add_window_unit(g_trim, g_glass, "V", U_WP_S, -1, sa, sb, za, zb, panes=1)
    _ext_wall("U", V_WP_S, U_WP_S + WALL_T, U_W, Z_1F, Z_WING_PAR, [(-17.8, -16.0, Z_1F + 0.98, Z_1F + 3.12), (-17.8, -16.0, Z_2F + 0.98, Z_2F + 3.12)], "S")
    for zf in (Z_1F, Z_2F):
        add_window_unit(g_trim, g_glass, "U", V_WP_S, -1, -17.8, -16.0, zf + 0.98, zf + 3.12, panes=2)

    # North half (v = V_WP_M..V_WP_N):
    #   1F recessed glazed double-door public entrance wall at U = U_WP_S (-18.73), stops cleanly at Z_1C (below 2F slab!)
    entry_ops = [(V_WP_M + 0.65, V_WP_N - 0.65, Z_1F, Z_1F + 3.35)]
    _ext_wall("V", U_WP_S, V_WP_M, V_WP_N, Z_1F, Z_1C, entry_ops, "W")
    # Storefront aluminum entry curtainwall + glazed double entry doors inside loggia (u = U_WP_S + 0.06..0.20)
    v_ec = 0.5 * (V_WP_M + V_WP_N)  # +2.05
    # Sidelights left & right of central 2.20 m double entry doors
    for sv0, sv1 in ((V_WP_M + 0.66, v_ec - 1.12), (v_ec + 1.12, V_WP_N - 0.66)):
        g_trim.add_box(U_WP_S + 0.06, U_WP_S + 0.18, sv0, sv0 + 0.06, Z_1F + 0.01, Z_1F + 3.34, "ADDL_BronzeAnod")
        g_trim.add_box(U_WP_S + 0.06, U_WP_S + 0.18, sv1 - 0.06, sv1, Z_1F + 0.01, Z_1F + 3.34, "ADDL_BronzeAnod")
        g_trim.add_box(U_WP_S + 0.06, U_WP_S + 0.18, sv0 + 0.06, sv1 - 0.06, Z_1F + 0.01, Z_1F + 0.16, "ADDL_BronzeAnod")
        g_trim.add_box(U_WP_S + 0.06, U_WP_S + 0.18, sv0 + 0.06, sv1 - 0.06, Z_1F + 2.40, Z_1F + 2.48, "ADDL_BronzeAnod")
        g_trim.add_box(U_WP_S + 0.06, U_WP_S + 0.18, sv0 + 0.06, sv1 - 0.06, Z_1F + 3.26, Z_1F + 3.34, "ADDL_BronzeAnod")
        g_glass.add_box(U_WP_S + 0.11, U_WP_S + 0.13, sv0 + 0.065, sv1 - 0.065, Z_1F + 0.165, Z_1F + 2.395, "ADDL_Glass")
        g_glass.add_box(U_WP_S + 0.11, U_WP_S + 0.13, sv0 + 0.065, sv1 - 0.065, Z_1F + 2.485, Z_1F + 3.255, "ADDL_Glass")
    # Central glazed storefront double doors + upper transom
    g_trim.add_box(U_WP_S + 0.06, U_WP_S + 0.18, v_ec - 1.12, v_ec + 1.12, Z_1F + 2.40, Z_1F + 2.48, "ADDL_BronzeAnod")
    g_trim.add_box(U_WP_S + 0.06, U_WP_S + 0.18, v_ec - 1.12, v_ec + 1.12, Z_1F + 3.26, Z_1F + 3.34, "ADDL_BronzeAnod")
    g_glass.add_box(U_WP_S + 0.11, U_WP_S + 0.13, v_ec - 1.10, v_ec + 1.10, Z_1F + 2.485, Z_1F + 3.255, "ADDL_Glass")
    for dv0, dv1 in ((v_ec - 1.10, v_ec - 0.015), (v_ec + 0.015, v_ec + 1.10)):
        # Aluminum stile & rail glazed door leaf
        g_door.add_box(U_WP_S + 0.08, U_WP_S + 0.16, dv0, dv0 + 0.11, Z_1F + 0.015, Z_1F + 2.39, "ADDL_BronzeAnod")
        g_door.add_box(U_WP_S + 0.08, U_WP_S + 0.16, dv1 - 0.11, dv1, Z_1F + 0.015, Z_1F + 2.39, "ADDL_BronzeAnod")
        g_door.add_box(U_WP_S + 0.08, U_WP_S + 0.16, dv0 + 0.11, dv1 - 0.11, Z_1F + 0.015, Z_1F + 0.28, "ADDL_BronzeAnod")
        g_door.add_box(U_WP_S + 0.08, U_WP_S + 0.16, dv0 + 0.11, dv1 - 0.11, Z_1F + 2.26, Z_1F + 2.39, "ADDL_BronzeAnod")
        g_glass.add_box(U_WP_S + 0.11, U_WP_S + 0.13, dv0 + 0.115, dv1 - 0.115, Z_1F + 0.285, Z_1F + 2.255, "ADDL_Glass")
        # Exterior pull handle & interior crash bar
        hv = dv1 - 0.16 if dv0 < v_ec else dv0 + 0.16
        g_door.add_cyl(U_WP_S + 0.03, hv, Z_1F + 0.88, Z_1F + 1.32, 0.014, "ADDL_BrushedAlum", 10)
        g_door.add_box(U_WP_S + 0.165, U_WP_S + 0.215, dv0 + 0.14, dv1 - 0.14, Z_1F + 0.96, Z_1F + 1.03, "ADDL_BrushedAlum")

    # Brick Entry Loggia Piers supporting 2F Overhang at U = U_WP_N (-19.84), stopping cleanly under soffit (Z=3.96)!
    g_trim.add_box(U_WP_N, U_WP_N + 0.52, V_WP_M, V_WP_M + 1.28, Z_1F, 3.96, "ADDL_Brick")
    g_trim.add_box(U_WP_N, U_WP_N + 0.52, V_WP_N - 1.28, V_WP_N, Z_1F, 3.96, "ADDL_Brick")
    # Loggia soffit & bronze-trimmed fascia band (strictly below 2F slab Z_1C=4.10 -> ZERO overlap w/ 2F floor!)
    g_trim.add_box(U_WP_N, U_WP_S, V_WP_M, V_WP_N, 3.96, Z_1C - 0.010, "ADDL_Limestone", {"D": "ADDL_CeilingTile"})
    # Exterior loggia recessed downlights (2 fixtures!)
    add_ceiling_light(g_trim, "LT_Ext_EntryLoggia_S", 0.5*(U_WP_N + U_WP_S), v_ec - 1.40, 3.955, power=140.0, size=(0.35, 0.35), warm=True)
    add_ceiling_light(g_trim, "LT_Ext_EntryLoggia_N", 0.5*(U_WP_N + U_WP_S), v_ec + 1.40, 3.955, power=140.0, size=(0.35, 0.35), warm=True)
    # 2F Overhanging West Wall of North Pavilion (U = U_WP_N, Z = Z_2F..Z_WING_PAR)
    ops = _win_ops(wp_north_2f_bays, (Z_2F,), sill_off=1.53, head_off=2.72)
    _ext_wall("V", U_WP_N, V_WP_M, V_WP_N, Z_2F, Z_WING_PAR, ops, "W")
    for sa, sb, za, zb in ops:
        add_window_unit(g_trim, g_glass, "V", U_WP_N, -1, sa, sb, za, zb, panes=3)
    # Photo review. The west entry has a shallow dark cap, pale lintel and brick piers.
    x, a, b = U_WP_N, V_WP_M, V_WP_N
    g_trim.add_box(x - 0.32, x, a - 0.06, b + 0.06, 3.96, 4.38, "ADDL_Limestone")
    g_trim.add_box(x - 0.40, x, a - 0.12, b + 0.12, 4.38, 4.47, "ADDL_BronzeAnod")
    g_trim.add_box(x - 0.61, x, a - 0.22, b + 0.22, 4.47, 4.60, "ADDL_BronzeAnod")
    g_trim.add_sloped_ramp_u(x - 0.61, x, a - 0.22, b + 0.22, 4.60, 4.63, 5.03, "ADDL_Canopy")
    for k in range(1, 34):
        v = a - 0.22 + (b - a + 0.44) * k / 34
        g_trim.add_sloped_bar_u(x - 0.61, 4.63, x, 5.03, v - 0.009, v + 0.009, 0.025, "ADDL_BronzeAnod")
    g_trim.add_box(x - 0.025, x, a + 0.30, a + 0.93, 1.32, 1.72, "ADDL_Limestone")
    add_3d_text_to_group(g_sign, "406", x - 0.035, a + 0.615, 1.52, "W", size=0.12, depth=0.012, mat="ADDL_BronzeAnod")

    # West Pavilion North & Step Walls
    _ext_wall("U", V_WP_N - WALL_T, U_WP_S + WALL_T, U_W, Z_1F, Z_1C, [], "N")
    _ext_wall("U", V_WP_N - WALL_T, U_WP_N + WALL_T, U_W, Z_2F, Z_WING_PAR, [(-18.6, -16.2, Z_2F + 1.05, Z_2F + 3.15)], "N")
    add_window_unit(g_trim, g_glass, "U", V_WP_N, +1, -18.6, -16.2, Z_2F + 1.05, Z_2F + 3.15, panes=2)
    _ext_wall("U", V_WP_M, U_WP_N + WALL_T, U_WP_S, Z_2F, Z_WING_PAR, [], "S", end_mat_high="ADDL_Drywall")

    # Entry steps, bronze bollards & sculpted exterior limestone planter w/ recessed mulch & layered multi-cluster botanical shrubs!
    g_trim.add_box(U_WP_N - 0.02, U_WP_N + 0.50, V_WP_M - 1.18, V_WP_M - 0.04, Z_GRADE, 0.58, "ADDL_Limestone")
    # Limestone planter coping rim (4 sides forming real recessed soil bed!)
    g_trim.add_box(U_WP_N - 0.03, U_WP_N + 0.51, V_WP_M - 1.19, V_WP_M - 1.11, 0.58, 0.65, "ADDL_Limestone")
    g_trim.add_box(U_WP_N - 0.03, U_WP_N + 0.51, V_WP_M - 0.11, V_WP_M - 0.03, 0.58, 0.65, "ADDL_Limestone")
    g_trim.add_box(U_WP_N - 0.03, U_WP_N + 0.05, V_WP_M - 1.11, V_WP_M - 0.11, 0.58, 0.65, "ADDL_Limestone")
    g_trim.add_box(U_WP_N + 0.43, U_WP_N + 0.51, V_WP_M - 1.11, V_WP_M - 0.11, 0.58, 0.65, "ADDL_Limestone")
    g_trim.add_box(U_WP_N + 0.05, U_WP_N + 0.43, V_WP_M - 1.11, V_WP_M - 0.11, 0.58, 0.62, "ADDL_SoilDark")
    for s_idx, (sv_p, r_p, h_p) in enumerate(((V_WP_M - 0.90, 0.22, 0.42), (V_WP_M - 0.60, 0.26, 0.52), (V_WP_M - 0.30, 0.22, 0.44))):
        g_trim.add_botanical_foliage(U_WP_N + 0.24, sv_p, 0.62, r_p, h_p, seed=s_idx + 1)
    # ---- 4. SOUTHEAST BSL-3 / NECROPSY & LOADING DOCK WING (2 Stories, Z = Z_1F..Z_WING_PAR) ----
    # South Wall (V = V_SE_S = -36.97, u = U_SE_W..U_SE_E) — darker ironspot brick + high bio-containment clerestories!
    ops = _win_ops(se_south_bays, (Z_1F,), sill_off=2.15, head_off=3.35) + _win_ops(se_south_bays, (Z_2F,), sill_off=1.15, head_off=3.10)
    _ext_wall("U", V_SE_S, U_SE_W, U_SE_E, Z_1F, Z_WING_PAR, ops, "S", brick_mat="ADDL_Brick_BSL3", inner_mat="ADDL_EpoxyWall")
    for sa, sb, za, zb in ops:
        add_window_unit(g_trim, g_glass, "U", V_SE_S, -1, sa, sb, za, zb, panes=2)

    # West Wall of SE Wing projecting south of main spine (U = U_SE_W, v = V_SE_S + WALL_T..V_S)
    _ext_wall("V", U_SE_W, V_SE_S + WALL_T, V_S, Z_1F, Z_WING_PAR, [], "W", brick_mat="ADDL_Brick_BSL3", inner_mat="ADDL_EpoxyWall", end_mat_high="ADDL_EpoxyWall")

    # North Wall of SE Wing projecting east of main spine (V = V_SE_N - WALL_T, u = U_E..U_SE_E - WALL_T)
    # 1F exterior service door positioned cleanly at u=[13.90..15.05] on floor-level apron (100% clear of raised dock deck u>=15.80 & pallet rack!)
    se_n_ops = [(13.90, 15.05, Z_1F + 0.02, Z_1F + 2.26), (15.00, 18.00, Z_2F + 1.15, Z_2F + 3.10)]
    _ext_wall("U", V_SE_N - WALL_T, U_E, U_SE_E - WALL_T, Z_1F, Z_WING_PAR, se_n_ops, "N", brick_mat="ADDL_Brick_BSL3", inner_mat="ADDL_EpoxyWall")
    add_framed_door(g_door, g_glass, "U", V_SE_N - WALL_T, WALL_T, 13.90, 15.05, Z_1F + 0.02, Z_1F + 2.26, leaf_mat="ADDL_GalvSteel", vision_lite=True)
    add_window_unit(g_trim, g_glass, "U", V_SE_N, +1, 15.00, 18.00, Z_2F + 1.15, Z_2F + 3.10, panes=2)

    # East Wall of SE Wing (U = U_SE_E = 19.84):
    #   2F runs straight along U_SE_E - WALL_T..U_SE_E from V_SE_S+WALL_T..V_SE_N with BSL-3 windows
    ops_se2 = _win_ops(se_east_2f_bays, (Z_2F,), sill_off=1.15, head_off=3.10)
    _ext_wall("V", U_SE_E - WALL_T, V_SE_S + WALL_T, V_SE_N, Z_2F, Z_WING_PAR, ops_se2, "E", brick_mat="ADDL_Brick_BSL3", inner_mat="ADDL_EpoxyWall")
    for sa, sb, za, zb in ops_se2:
        add_window_unit(g_trim, g_glass, "V", U_SE_E, +1, sa, sb, za, zb, panes=2)

    #   1F East Wall: South & North solid piers extend continuously from Z_1F to Z_2F (SEALING NE corner spandrel 100% light-tight — 0 sky-leak rays!)
    #   Recessed Loading Dock Bay (v = -30.50..-17.50) set back cleanly at U_DOCK = 18.60 beneath 2F slab (Z_1F..Z_1C)!
    U_DOCK = 18.60
    _ext_wall("V", U_SE_E - WALL_T, V_SE_S + WALL_T, -30.50, Z_1F, Z_2F, [], "E", brick_mat="ADDL_Brick_BSL3", inner_mat="ADDL_EpoxyWall")
    _ext_wall("V", U_SE_E - WALL_T, -17.50, V_SE_N, Z_1F, Z_2F, [], "E", brick_mat="ADDL_Brick_BSL3", inner_mat="ADDL_EpoxyWall")
    # Recessed dock side cheeks
    _ext_wall("U", -30.50 - WALL_T, U_DOCK, U_SE_E - WALL_T, Z_1F, Z_1C, [], "N", brick_mat="ADDL_Brick_BSL3", inner_mat="ADDL_EpoxyWall")
    _ext_wall("U", -17.50, U_DOCK, U_SE_E - WALL_T, Z_1F, Z_1C, [], "S", brick_mat="ADDL_Brick_BSL3", inner_mat="ADDL_EpoxyWall")
    # Recessed dock back wall with TWO large outward-facing overhead sectional steel doors (extends +/-WALL_T to close cheek corners light-tight!)
    dock_ops = [(-29.10, -25.50, 1.12, 3.92), (-22.50, -18.90, 1.12, 3.92)]
    _ext_wall("V", U_DOCK - WALL_T, -30.50 - WALL_T, -17.50 + WALL_T, Z_1F, Z_1C, dock_ops, "E", brick_mat="ADDL_Brick_BSL3", inner_mat="ADDL_EpoxyWall")
    for dv0, dv1, dz0, dz1 in dock_ops:
        add_overhead_dock_door(g_door, g_glass, g_trim, U_DOCK, dv0, dv1, dz0, dz1)
    # Raised reinforced-concrete loading dock platform (Z = 0.342..1.10) + overhang soffit + dock canopy fascia + signage!
    g_trim.add_box(U_DOCK + 0.01, U_SE_E, -30.48, -17.52, Z_PL_TOP, 1.10, "ADDL_DockConcrete")
    g_trim.add_box(U_DOCK + 0.01, U_SE_E, -30.48, -17.52, 4.18, Z_2F - 0.01, "ADDL_PenthouseMet", {"D": "ADDL_GalvSteel"})
    add_ceiling_light(g_trim, "LT_Ext_Dock_1", 19.22, -27.30, 4.175, power=160.0, size=(0.35, 1.10))
    add_ceiling_light(g_trim, "LT_Ext_Dock_2", 19.22, -20.70, 4.175, power=160.0, size=(0.35, 1.10))
    # Concrete access stairs along North dock edge (strictly outside -17.50 wall -> ZERO brick/concrete overlap!)
    for st in range(4):
        z_st = Z_PL_TOP + (st + 1) * (1.10 - Z_PL_TOP) / 4.0
        g_trim.add_box(U_DOCK + 0.06 + st*0.28, U_DOCK + 0.34 + st*0.28, -17.48, -16.55, Z_PL_TOP + 0.01, z_st, "ADDL_Concrete")
    # Biosecurity Loading Dock Signage on East 2F spandrel above dock doors!
    g_trim.add_box(U_SE_E, U_SE_E + 0.032, -28.80, -19.20, 4.54, 5.32, "ADDL_Limestone")
    add_3d_text_to_group(g_sign, "SPECIMEN RECEIVING  |  LOADING DOCK", U_SE_E + 0.052, -24.00, 4.93, "E", size=0.28, depth=0.024, mat="ADDL_BronzeAnod")

    # ---- 5. INDIANA LIMESTONE BELT COURSES & PARAPET COPING (strictly outside brick -> 0 SAT overlaps!) ----
    def _band_h(axis, pos_out, out_dir, s0, s1, z0, z1, proj=0.055, mat="ADDL_Limestone"):
        fa = pos_out if out_dir > 0 else pos_out - proj
        fb = pos_out + proj if out_dir > 0 else pos_out
        if axis == "U":
            g_trim.add_box(s0, s1, fa, fb, z0, z1, mat)
        else:
            g_trim.add_box(fa, fb, s0, s1, z0, z1, mat)

    # Inter-floor belt courses (1F/2F at Z=4.22..4.46, 2F/3F at Z=8.22..8.46) & top cornice (Z=13.12..13.48)
    for zb0, zb1, pr in ((4.22, 4.46, 0.05), (8.22, 8.46, 0.05), (13.12, 13.48, 0.09)):
        _band_h("V", U_W, -1, V_WP_N + 0.02, V_N + 0.05, zb0, zb1, pr)
        _band_h("V", U_W, -1, V_S - 0.05, V_WP_S - 0.02, zb0, zb1, pr)
        if zb0 > 10.0:
            _band_h("V", U_W, -1, V_WP_S - 0.02, V_WP_N + 0.02, zb0, zb1, pr)
        _band_h("V", U_E, +1, V_SE_N + 0.02, V_N + 0.05, zb0, zb1, pr)
        if zb0 > 10.0:
            _band_h("V", U_E, +1, V_S - 0.05, V_SE_N + 0.02, zb0, zb1, pr)
        _band_h("U", V_N, +1, U_W, U_NE_W - 0.02, zb0, zb1, pr)
        _band_h("U", V_N, +1, U_NE_E + 0.02, U_E, zb0, zb1, pr)
        _band_h("U", V_NE_N, +1, U_NE_W - 0.05, U_NE_E + 0.05, zb0, zb1, pr)
        _band_h("U", V_S, -1, U_W, U_SE_W - 0.02, zb0, zb1, pr)
        if zb0 > 10.0:
            _band_h("U", V_S, -1, U_SE_W - 0.02, U_E, zb0, zb1, pr)

    # 2-Story Wing Parapet Copings (Z = 9.08..9.38) & 1F/2F Belt Courses on SE & West Wings
    for zb0, zb1, pr in ((4.22, 4.46, 0.05), (9.08, 9.38, 0.085)):
        _band_h("U", V_SE_S, -1, U_SE_W - 0.05, U_SE_E + 0.05, zb0, zb1, pr)
        _band_h("V", U_SE_W, -1, V_SE_S, V_S - 0.02, zb0, zb1, pr)
        _band_h("U", V_SE_N, +1, U_E + 0.02, U_SE_E, zb0, zb1, pr)
        if zb0 > 8.0:
            _band_h("V", U_SE_E, +1, V_SE_S, V_SE_N + 0.05, zb0, zb1, pr)
        _band_h("V", U_WP_S, -1, V_WP_S - 0.05, V_WP_M, zb0, zb1, pr)
        _band_h("U", V_WP_S, -1, U_WP_S, U_W - 0.02, zb0, zb1, pr)
        if zb0 > 8.0:
            _band_h("V", U_WP_N, -1, V_WP_M - 0.05, V_WP_N + 0.05, zb0, zb1, pr)
            _band_h("U", V_WP_N, +1, U_WP_N, U_W - 0.02, zb0, zb1, pr)
    # Top cap of NE Stair Headhouse (Z = 15.60..15.88)
    _band_h("U", V_NE_N, +1, U_NE_W - 0.06, U_NE_E + 0.06, 15.60, 15.88, 0.08)
    _band_h("V", U_NE_W, -1, V_N - 0.05, V_NE_N, 15.60, 15.88, 0.08)
    _band_h("V", U_NE_E, +1, V_N - 0.05, V_NE_N, 15.60, 15.88, 0.08)

    # ---- 6. FLAT EPDM ROOFS, PARAPET TOP CAPS, DRAINS, CHILLER & BIO-CONTAINMENT PENTHOUSE ----
    # Main 3F Roof Slab (Z = Z_3C..Z_ROOF) cleanly inset 12 mm inside exterior walls -> ZERO wall/roof SAT overlaps!
    g_roof.add_box(U_W + WALL_T + 0.012, U_E - WALL_T - 0.012, V_S + WALL_T + 0.012, V_N - WALL_T - 0.012, Z_3C, Z_ROOF, "ADDL_EPDM", {"D": "ADDL_CeilingTile"})
    # NE Core Headhouse Roof (Z = 15.20..15.60)
    g_roof.add_box(U_NE_W + WALL_T + 0.012, U_NE_E - WALL_T - 0.012, V_N + 0.012, V_NE_N - WALL_T - 0.012, 15.20, 15.60, "ADDL_EPDM", {"D": "ADDL_CeilingTile"})
    # West Pavilion 2F Roof (Z = Z_2C..Z_3F, closed tightly to U_W - 0.008 -> ZERO ceiling slit!)
    g_roof.add_box(U_WP_S + WALL_T + 0.012, U_W - 0.008, V_WP_S + WALL_T + 0.012, V_WP_M - 0.012, Z_2C, Z_3F, "ADDL_EPDM", {"D": "ADDL_CeilingTile"})
    g_roof.add_box(U_WP_N + WALL_T + 0.012, U_W - 0.008, V_WP_M + 0.012, V_WP_N - WALL_T - 0.012, Z_2C, Z_3F, "ADDL_EPDM", {"D": "ADDL_CeilingTile"})
    # SE BSL-3 Wing 2F Roof (Z = Z_2C..Z_3F, closed cleanly to U_E + 0.008 & V_S - 0.008 -> ZERO ceiling slit in 2F BSL-3!)
    g_roof.add_box(U_SE_W + WALL_T + 0.012, U_SE_E - WALL_T - 0.012, V_SE_S + WALL_T + 0.012, V_S - 0.008, Z_2C, Z_3F, "ADDL_EPDM", {"D": "ADDL_CeilingTile"})
    g_roof.add_box(U_E + 0.008, U_SE_E - WALL_T - 0.012, V_S - 0.006, V_SE_N - WALL_T - 0.012, Z_2C, Z_3F, "ADDL_EPDM", {"D": "ADDL_CeilingTile"})
    # Seamless interior soffit bridge strips closing the 36 cm wall-thickness zone between Main Spine & 2-story Wings!
    g_roof.add_box(U_W - 0.006, U_W + WALL_T + 0.006, V_WP_S + WALL_T + 0.012, V_WP_N - WALL_T - 0.012, Z_2C, Z_3F - 0.010, "ADDL_CeilingTile")
    g_roof.add_box(U_SE_W + WALL_T + 0.012, U_E + 0.006, V_S - 0.006, V_S + WALL_T + 0.006, Z_2C, Z_3F - 0.010, "ADDL_CeilingTile")
    g_roof.add_box(U_E - WALL_T - 0.006, U_E + 0.006, V_S + WALL_T + 0.008, V_SE_N - WALL_T - 0.012, Z_2C, Z_3F - 0.010, "ADDL_CeilingTile")

    # Roof Walkway Pads, Roof Access Hatch w/ Safety Rail & Scupper Roof Drains
    g_roof.add_box(-1.5, 0.5, 24.5, 36.2, Z_ROOF + 0.008, Z_ROOF + 0.032, "ADDL_WalkPad")
    g_roof.add_box(-10.5, 9.5, -28.0, -26.5, Z_ROOF + 0.008, Z_ROOF + 0.032, "ADDL_WalkPad")
    # Roof Access Hatch w/ Complete OSHA Safety Guardrail (4 posts + top rails + mid rails + toe-boards + self-closing gate!)
    g_roof.add_box(-5.5, -4.1, 29.5, 30.9, Z_ROOF + 0.008, Z_ROOF + 0.42, "ADDL_GalvSteel")
    g_roof.add_box(-5.6, -4.0, 29.4, 31.0, Z_ROOF + 0.42, Z_ROOF + 0.48, "ADDL_PenthouseMet")
    for pu in (-5.55, -4.05):
        for pv in (29.45, 30.95):
            g_roof.add_cyl(pu, pv, Z_ROOF + 0.48, Z_ROOF + 1.48, 0.024, "ADDL_SafetyYellow", 12)
    # Top rails (z = +1.44) & mid rails (z = +0.98) on West, North, South + self-closing spring gate bars on East entry side!
    for rz in (Z_ROOF + 0.98, Z_ROOF + 1.44):
        g_roof.add_pipe_v(-5.55, 29.45, 30.95, rz, 0.022, "ADDL_SafetyYellow", 12)  # West fixed rail
        g_roof.add_pipe_u(-5.55, -4.05, 30.95, rz, 0.022, "ADDL_SafetyYellow", 12)  # North fixed rail
        g_roof.add_pipe_u(-5.55, -4.05, 29.45, rz, 0.022, "ADDL_SafetyYellow", 12)  # South fixed rail
        # Self-closing safety gate bars on East entry side (with 8 cm hinge/latch clearance from corner posts)
        g_roof.add_pipe_v(-4.05, 29.53, 30.87, rz, 0.020, "ADDL_SafetyYellow", 12)
    # Self-closing dark-bronze spring gate hinges & latch post stop on East side
    g_roof.add_cyl(-4.05, 30.90, Z_ROOF + 0.92, Z_ROOF + 1.48, 0.030, "ADDL_BronzeAnod", 10)
    # Yellow toe-boards along West, North & South hatch edges
    g_roof.add_box(-5.58, -5.52, 29.48, 30.92, Z_ROOF + 0.49, Z_ROOF + 0.61, "ADDL_SafetyYellow")
    g_roof.add_box(-5.52, -4.08, 30.92, 30.98, Z_ROOF + 0.49, Z_ROOF + 0.61, "ADDL_SafetyYellow")
    g_roof.add_box(-5.52, -4.08, 29.42, 29.48, Z_ROOF + 0.49, Z_ROOF + 0.61, "ADDL_SafetyYellow")
    for du, dv in ((-11.5, 28.0), (9.5, 28.0), (-11.5, -24.0), (9.5, -24.0)):
        g_roof.add_cyl(du, dv, Z_ROOF + 0.005, Z_ROOF + 0.09, 0.24, "ADDL_GalvSteel", 14)

    # Rooftop Bio-Containment Mechanical & HEPA Filtration Penthouse (u = -9.60..+8.40, v = -18.00..+24.00)
    U_PH0, U_PH1 = -9.60, 8.40
    V_PH0, V_PH1 = -18.00, 24.00
    PH_T = 0.28
    # Raised mechanical floor curb (Z = Z_ROOF..Z_PH_FLR)
    g_roof.add_box(U_PH0, U_PH1, V_PH0, V_PH1, Z_ROOF + 0.006, Z_PH_FLR, "ADDL_MechFloor")
    # Corrugated architectural metal penthouse walls with intake/exhaust louvers & north service double door!
    ph_fm_w = {"W": "ADDL_PenthouseMet", "E": "ADDL_Drywall"}
    ph_fm_e = {"E": "ADDL_PenthouseMet", "W": "ADDL_Drywall"}
    ph_fm_n = {"N": "ADDL_PenthouseMet", "S": "ADDL_Drywall"}
    ph_fm_s = {"S": "ADDL_PenthouseMet", "N": "ADDL_Drywall"}
    g_roof.add_wall_openings("V", U_PH0, PH_T, V_PH0, V_PH1, Z_PH_FLR, Z_PH_PAR, [], "ADDL_PenthouseMet", ph_fm_w)
    g_roof.add_wall_openings("V", U_PH1 - PH_T, PH_T, V_PH0, V_PH1, Z_PH_FLR, Z_PH_PAR, [], "ADDL_PenthouseMet", ph_fm_e)
    g_roof.add_wall_openings("U", V_PH1 - PH_T, PH_T, U_PH0 + PH_T, U_PH1 - PH_T, Z_PH_FLR, Z_PH_PAR,
                             [(-1.60, 0.40, Z_PH_FLR + 0.02, Z_PH_FLR + 2.30)], "ADDL_PenthouseMet", ph_fm_n)
    add_framed_door(g_door, g_glass, "U", V_PH1 - PH_T, PH_T, -1.60, 0.40, Z_PH_FLR + 0.02, Z_PH_FLR + 2.30,
                    leaf_mat="ADDL_GalvSteel", vision_lite=False, double_leaf=True)
    g_roof.add_wall_openings("U", V_PH0, PH_T, U_PH0 + PH_T, U_PH1 - PH_T, Z_PH_FLR, Z_PH_PAR, [], "ADDL_PenthouseMet", ph_fm_s)
    # Penthouse Roof Deck & Coping
    g_roof.add_box(U_PH0 + PH_T, U_PH1 - PH_T, V_PH0 + PH_T, V_PH1 - PH_T, Z_PH_CLG, Z_PH_ROOF, "ADDL_EPDM", {"D": "ADDL_GalvSteel"})
    g_roof.add_box(U_PH0 - 0.05, U_PH1 + 0.05, V_PH0 - 0.05, V_PH0 + PH_T + 0.03, Z_PH_PAR, Z_PH_PAR + 0.08, "ADDL_BronzeAnod")
    g_roof.add_box(U_PH0 - 0.05, U_PH1 + 0.05, V_PH1 - PH_T - 0.03, V_PH1 + 0.05, Z_PH_PAR, Z_PH_PAR + 0.08, "ADDL_BronzeAnod")
    g_roof.add_box(U_PH0 - 0.05, U_PH0 + PH_T + 0.03, V_PH0 + PH_T + 0.03, V_PH1 - PH_T - 0.03, Z_PH_PAR, Z_PH_PAR + 0.08, "ADDL_BronzeAnod")
    g_roof.add_box(U_PH1 - PH_T - 0.03, U_PH1 + 0.05, V_PH0 + PH_T + 0.03, V_PH1 - PH_T - 0.03, Z_PH_PAR, Z_PH_PAR + 0.08, "ADDL_BronzeAnod")

    # Louvered Intake/Exhaust Banks + Architectural Metal Standing-Seam Ribs on Penthouse Walls!
    for lv0, lv1 in ((-14.0, -6.0), (-2.0, 6.0), (10.0, 18.0)):
        for side_u, sgn in ((U_PH0, -1), (U_PH1, +1)):
            ua = side_u + 0.010 if sgn > 0 else side_u - 0.048
            ub = side_u + 0.048 if sgn > 0 else side_u - 0.010
            ba = side_u + 0.050 if sgn > 0 else side_u - 0.108
            bb = side_u + 0.108 if sgn > 0 else side_u - 0.050
            g_roof.add_box(ua, ub, lv0, lv1, Z_PH_FLR + 0.65, Z_PH_FLR + 2.45, "ADDL_LouverDark")
            for lz in np.linspace(Z_PH_FLR + 0.78, Z_PH_FLR + 2.32, 8):
                g_roof.add_box(ba, bb, lv0 + 0.06, lv1 - 0.06, float(lz), float(lz) + 0.045, "ADDL_BronzeAnod")
    # Vertical standing-seam architectural panel ribs along North & South penthouse walls
    for ru in np.linspace(U_PH0 + 1.2, U_PH1 - 1.2, 12):
        g_roof.add_box(float(ru) - 0.025, float(ru) + 0.025, V_PH0 - 0.045, V_PH0 - 0.010, Z_PH_FLR + 0.05, Z_PH_PAR - 0.05, "ADDL_GalvSteel")
        if not (-2.0 < ru < 0.8):
            g_roof.add_box(float(ru) - 0.025, float(ru) + 0.025, V_PH1 + 0.010, V_PH1 + 0.045, Z_PH_FLR + 0.05, Z_PH_PAR - 0.05, "ADDL_GalvSteel")

    # 4 Bold High-Plume Bio-Containment Lab Exhaust Fan Stacks atop Penthouse Roof (rising 1.60 m above parapet to Z = 17.72 m!)
    for su, sv in ((-4.8, -8.5), (3.6, -8.5), (-4.8, 10.5), (3.6, 10.5)):
        g_roof.add_box(su - 1.40, su + 1.40, sv - 1.40, sv + 1.40, Z_PH_ROOF + 0.008, Z_PH_ROOF + 0.58, "ADDL_GalvSteel")
        for du in (-0.60, 0.60):
            g_roof.add_cyl(su + du, sv, Z_PH_ROOF + 0.585, Z_PH_ROOF + 1.05, 0.44, "ADDL_PenthouseMet", 18, r_top=0.36)
            g_roof.add_cyl(su + du, sv, Z_PH_ROOF + 1.055, Z_STACK_T, 0.38, "ADDL_GalvSteel", 18, r_top=0.34)
        g_roof.add_box(su - 0.55, su + 0.55, sv + 1.41, sv + 3.20, Z_PH_ROOF + 0.18, Z_PH_ROOF + 0.68, "ADDL_GalvSteel")
        g_roof.add_box(su - 0.60, su + 0.60, sv + 2.80, sv + 3.22, Z_PH_ROOF + 0.008, Z_PH_ROOF + 0.18, "ADDL_BronzeAnod")

    # SE BSL-3 Wing Roof Equipment: Louvered Chiller/Condenser Screen Wall + BIBO HEPA Exhaust Stack!
    g_roof.add_box(13.80, 18.80, -35.60, -24.00, Z_3F + 0.008, Z_3F + 0.26, "ADDL_Concrete")
    # Chiller unit inside acoustic screen
    g_roof.add_box(14.35, 18.25, -34.80, -25.20, Z_3F + 0.265, Z_3F + 2.05, "ADDL_PenthouseMet")
    for fv in (-33.0, -30.0, -27.0):
        g_roof.add_cyl(16.30, fv, Z_3F + 2.055, Z_3F + 2.38, 0.82, "ADDL_LouverDark", 18)
    # Dedicated Stainless Thermal Incinerator / Bio-Exhaust Flue Stack on SE Roof (Z = 8.50..13.80)
    g_roof.add_box(15.20, 17.60, -21.20, -18.80, Z_3F + 0.008, Z_3F + 0.75, "ADDL_GalvSteel")
    g_roof.add_cyl(16.40, -20.00, Z_3F + 0.755, 13.80, 0.42, "ADDL_Stainless", 20, r_top=0.36)
    g_roof.add_cyl(16.40, -20.00, 13.805, 14.02, 0.52, "ADDL_Stainless", 20, r_top=0.52)

# ==============================================================================
# 7. INTERIOR ARCHITECTURAL & LABORATORY EQUIPMENT HELPERS
# ==============================================================================
def add_lab_bench(g_lab: MeshGroup, u0: float, u1: float, v0: float, v1: float, z_flr: float,
                  reagent_shelf: bool = True, sink_end: bool = True, stools_side: str | None = None):
    """Island or wall laboratory bench: steel base casework, black epoxy top, reagent riser,
    stainless lab sink w/ gooseneck faucet, and optional lab stools."""
    # Toe kick + steel base casework
    g_lab.add_box(u0 + 0.05, u1 - 0.05, v0 + 0.05, v1 - 0.05, z_flr + 0.005, z_flr + 0.11, "ADDL_BronzeAnod")
    g_lab.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z_flr + 0.11, z_flr + 0.87, "ADDL_LabCab")
    # Black chemical-resistant epoxy worktop
    g_lab.add_box(u0, u1, v0, v1, z_flr + 0.87, z_flr + 0.92, "ADDL_LabTop")
    # Overhead center reagent shelf on steel uprights (for island benches)
    um = 0.5 * (u0 + u1); vm = 0.5 * (v0 + v1)
    du = u1 - u0; dv = v1 - v0
    if reagent_shelf:
        if du >= dv:
            for pu in (u0 + 0.35, um, u1 - 0.35):
                g_lab.add_box(pu - 0.03, pu + 0.03, vm - 0.04, vm + 0.04, z_flr + 0.925, z_flr + 1.66, "ADDL_GalvSteel")
            g_lab.add_box(u0 + 0.25, u1 - 0.25, vm - 0.18, vm + 0.18, z_flr + 1.32, z_flr + 1.355, "ADDL_LabTop")
            g_lab.add_box(u0 + 0.25, u1 - 0.25, vm - 0.18, vm + 0.18, z_flr + 1.66, z_flr + 1.695, "ADDL_LabTop")
            # Reagent bottles & lab glassware on shelves!
            for bi, bu in enumerate(np.linspace(u0 + 0.85, u1 - 0.85, max(3, int(du // 1.4)))):
                rmat = ("ADDL_LabBlue", "ADDL_EquipWhite", "ADDL_Biohazard", "ADDL_PipeGreen")[bi % 4]
                g_lab.add_cyl(float(bu), vm + (0.04 if bi % 2 == 0 else -0.04), z_flr + 1.358, z_flr + 1.56, 0.048, rmat, 10)
                g_lab.add_cyl(float(bu), vm + (0.04 if bi % 2 == 0 else -0.04), z_flr + 1.56, z_flr + 1.60, 0.022, "ADDL_BronzeAnod", 8)
        else:
            for pv in (v0 + 0.35, vm, v1 - 0.35):
                g_lab.add_box(um - 0.04, um + 0.04, pv - 0.03, pv + 0.03, z_flr + 0.925, z_flr + 1.66, "ADDL_GalvSteel")
            g_lab.add_box(um - 0.18, um + 0.18, v0 + 0.25, v1 - 0.25, z_flr + 1.32, z_flr + 1.355, "ADDL_LabTop")
            g_lab.add_box(um - 0.18, um + 0.18, v0 + 0.25, v1 - 0.25, z_flr + 1.66, z_flr + 1.695, "ADDL_LabTop")
    # End stainless sink basin & chrome gooseneck lab faucet
    if sink_end:
        su = u0 + 0.24 if du >= dv else um
        sv = vm if du >= dv else v0 + 0.24
        g_lab.add_box(su - 0.18, su + 0.18, sv - 0.18, sv + 0.18, z_flr + 0.922, z_flr + 0.935, "ADDL_Stainless")
        g_lab.add_cyl(su - 0.12 if du >= dv else su, sv if du >= dv else sv - 0.12, z_flr + 0.936, z_flr + 1.24, 0.014, "ADDL_Chrome", 10)
        g_lab.add_box(su - 0.12, su + 0.02, sv - 0.015, sv + 0.015, z_flr + 1.22, z_flr + 1.25, "ADDL_Chrome")
    # Benchtop sculpted binocular microscope + PCR/ELISA analytical instrument + lab rack
    if du >= dv and du >= 2.2:
        # Sculpted Binocular Research Microscope (base, stage, C-arm, objective turret, dual angled eyepieces!)
        mx, my = u0 + du * 0.65, vm + 0.24
        g_lab.add_box(mx - 0.11, mx + 0.11, my - 0.15, my + 0.13, z_flr + 0.924, z_flr + 0.962, "ADDL_EquipWhite")
        g_lab.add_cyl(mx, my - 0.04, z_flr + 0.962, z_flr + 0.985, 0.035, "ADDL_BronzeAnod", 10)  # illuminator lens
        g_lab.add_box(mx - 0.085, mx + 0.085, my - 0.11, my + 0.03, z_flr + 1.03, z_flr + 1.048, "ADDL_BronzeAnod")  # mechanical stage
        g_lab.add_box(mx - 0.038, mx + 0.038, my + 0.04, my + 0.11, z_flr + 0.962, z_flr + 1.24, "ADDL_EquipWhite")  # C-arm upright
        g_lab.add_box(mx - 0.042, mx + 0.042, my - 0.07, my + 0.08, z_flr + 1.20, z_flr + 1.26, "ADDL_EquipWhite")   # head arm
        g_lab.add_cyl(mx, my - 0.03, z_flr + 1.13, z_flr + 1.20, 0.038, "ADDL_BronzeAnod", 12)  # objective turret
        for ox in (-0.018, 0.0, 0.018):
            g_lab.add_cyl(mx + ox, my - 0.03, z_flr + 1.08, z_flr + 1.13, 0.008, "ADDL_Chrome", 8)  # 3 objective lenses
        for ex in (-0.024, 0.024):
            g_lab.add_cyl(mx + ex, my - 0.09, z_flr + 1.24, z_flr + 1.33, 0.013, "ADDL_BronzeAnod", 8)  # binocular eyepieces
        # Sculpted PCR / ELISA Analytical Diagnostic Instrument (stepped chassis, blue trim, glowing UI screen, sample bay)
        ax, ay = u0 + du * 0.34, vm - 0.24
        g_lab.add_box(ax - 0.24, ax + 0.24, ay - 0.20, ay + 0.20, z_flr + 0.924, z_flr + 1.16, "ADDL_EquipWhite")
        g_lab.add_box(ax - 0.24, ax + 0.24, ay - 0.04, ay + 0.20, z_flr + 1.16, z_flr + 1.28, "ADDL_EquipWhite")
        g_lab.add_box(ax - 0.22, ax + 0.22, ay - 0.210, ay - 0.200, z_flr + 0.95, z_flr + 1.04, "ADDL_LabBlue")
        g_lab.add_box(ax - 0.16, ax + 0.16, ay - 0.052, ay - 0.040, z_flr + 1.17, z_flr + 1.26, "ADDL_ScreenMap")
        g_lab.add_box(ax - 0.14, ax + 0.14, ay - 0.18, ay - 0.06, z_flr + 1.162, z_flr + 1.182, "ADDL_Stainless")  # sample microplate deck
        # Micropipette carousel stand + tip boxes
        px, py = u0 + du * 0.50, vm + 0.26
        g_lab.add_cyl(px, py, z_flr + 0.924, z_flr + 0.945, 0.07, "ADDL_LabBlue", 10)
        g_lab.add_cyl(px, py, z_flr + 0.945, z_flr + 1.18, 0.014, "ADDL_Chrome", 8)
        g_lab.add_cyl(px, py, z_flr + 1.17, z_flr + 1.195, 0.065, "ADDL_EquipWhite", 10)
    # Rolling ergonomic lab stools with 5-star caster base, chrome footring & cushioned seat!
    if stools_side:
        if du >= dv:
            sv_s = v0 - 0.38 if stools_side == "S" else v1 + 0.38
            for st_u in np.linspace(u0 + 0.65, u1 - 0.65, max(2, int(du // 1.4))):
                su = float(st_u)
                for spk in range(5):
                    a = 2.0 * math.pi * spk / 5.0
                    g_lab.add_box_rot_z(su + 0.11*math.cos(a), sv_s + 0.11*math.sin(a), 0.22, 0.028, z_flr + 0.036, z_flr + 0.060, math.degrees(a), "ADDL_BronzeAnod")
                    g_lab.add_cyl(su + 0.21*math.cos(a), sv_s + 0.21*math.sin(a), z_flr + 0.008, z_flr + 0.036, 0.018, "ADDL_RubberBlack", 6)
                g_lab.add_cyl(su, sv_s, z_flr + 0.060, z_flr + 0.60, 0.026, "ADDL_Chrome", 10)
                # Chrome footring
                for fk in range(8):
                    a = 2.0 * math.pi * fk / 8.0
                    g_lab.add_box_rot_z(su + 0.16*math.cos(a), sv_s + 0.16*math.sin(a), 0.13, 0.016, z_flr + 0.22, z_flr + 0.236, math.degrees(a) + 90.0, "ADDL_Chrome")
                g_lab.add_cyl(su, sv_s, z_flr + 0.60, z_flr + 0.67, 0.185, "ADDL_FabricChar", 16)

def add_biosafety_cabinet(g_lab: MeshGroup, g_glass: MeshGroup, uc: float, vc: float, z_flr: float,
                          z_clg: float, facing: str = "S", width: float = 1.65, depth: float = 0.82):
    """Class II Biosafety Cabinet / Chemical Fume Hood w/ stainless work zone, glass sash,
    HEPA upper housing, control strip & exhaust collar ducted cleanly to ceiling!"""
    if facing in ("S", "N"):
        u0, u1 = uc - width*0.5, uc + width*0.5
        v0, v1 = vc - depth*0.5, vc + depth*0.5
        # Base steel stand legs & lower cabinet
        g_lab.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z_flr + 0.006, z_flr + 0.80, "ADDL_LabCab")
        # Stainless steel work deck
        g_lab.add_box(u0, u1, v0, v1, z_flr + 0.80, z_flr + 0.88, "ADDL_Stainless")
        # Side & back containment walls (Z = 0.88..1.72)
        g_lab.add_box(u0, u0 + 0.09, v0, v1, z_flr + 0.88, z_flr + 1.72, "ADDL_EquipWhite")
        g_lab.add_box(u1 - 0.09, u1, v0, v1, z_flr + 0.88, z_flr + 1.72, "ADDL_EquipWhite")
        if facing == "S":
            g_lab.add_box(u0 + 0.09, u1 - 0.09, v1 - 0.14, v1, z_flr + 0.88, z_flr + 1.72, "ADDL_Stainless")
            # Clear glass sash at front (v0 + 0.04..0.06, leaving 24 cm ergonomic arm opening at bottom!)
            g_glass.add_box(u0 + 0.095, u1 - 0.095, v0 + 0.04, v0 + 0.06, z_flr + 1.12, z_flr + 1.68, "ADDL_Glass")
            g_lab.add_box(u0 + 0.095, u1 - 0.095, v0 + 0.02, v0 + 0.08, z_flr + 1.10, z_flr + 1.12, "ADDL_BronzeAnod")
            # Upper HEPA plenum + blue accent control fascia
            g_lab.add_box(u0, u1, v0, v1, z_flr + 1.72, z_flr + 2.26, "ADDL_EquipWhite")
            g_lab.add_box(u0 + 0.06, u1 - 0.06, v0 - 0.015, v0 - 0.002, z_flr + 1.88, z_flr + 2.12, "ADDL_LabBlue")
        else:
            g_lab.add_box(u0 + 0.09, u1 - 0.09, v0, v0 + 0.14, z_flr + 0.88, z_flr + 1.72, "ADDL_Stainless")
            g_glass.add_box(u0 + 0.095, u1 - 0.095, v1 - 0.06, v1 - 0.04, z_flr + 1.12, z_flr + 1.68, "ADDL_Glass")
            g_lab.add_box(u0 + 0.095, u1 - 0.095, v1 - 0.08, v1 - 0.02, z_flr + 1.10, z_flr + 1.12, "ADDL_BronzeAnod")
            g_lab.add_box(u0, u1, v0, v1, z_flr + 1.72, z_flr + 2.26, "ADDL_EquipWhite")
            g_lab.add_box(u0 + 0.06, u1 - 0.06, v1 + 0.002, v1 + 0.015, z_flr + 1.88, z_flr + 2.12, "ADDL_LabBlue")
        # Galvanized exhaust duct collar rising solidly to ceiling!
        g_lab.add_cyl(uc, vc, z_flr + 2.265, z_clg - 0.01, 0.14, "ADDL_GalvSteel", 14)
    else:  # facing E or W
        u0, u1 = uc - depth*0.5, uc + depth*0.5
        v0, v1 = vc - width*0.5, vc + width*0.5
        g_lab.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z_flr + 0.006, z_flr + 0.80, "ADDL_LabCab")
        g_lab.add_box(u0, u1, v0, v1, z_flr + 0.80, z_flr + 0.88, "ADDL_Stainless")
        g_lab.add_box(u0, u1, v0, v0 + 0.09, z_flr + 0.88, z_flr + 1.72, "ADDL_EquipWhite")
        g_lab.add_box(u0, u1, v1 - 0.09, v1, z_flr + 0.88, z_flr + 1.72, "ADDL_EquipWhite")
        if facing == "E":
            g_lab.add_box(u0, u0 + 0.14, v0 + 0.09, v1 - 0.09, z_flr + 0.88, z_flr + 1.72, "ADDL_Stainless")
            g_glass.add_box(u1 - 0.06, u1 - 0.04, v0 + 0.095, v1 - 0.095, z_flr + 1.12, z_flr + 1.68, "ADDL_Glass")
            g_lab.add_box(u1 - 0.08, u1 - 0.02, v0 + 0.095, v1 - 0.095, z_flr + 1.10, z_flr + 1.12, "ADDL_BronzeAnod")
            g_lab.add_box(u0, u1, v0, v1, z_flr + 1.72, z_flr + 2.26, "ADDL_EquipWhite")
            g_lab.add_box(u1 + 0.002, u1 + 0.015, v0 + 0.06, v1 - 0.06, z_flr + 1.88, z_flr + 2.12, "ADDL_LabBlue")
        else:
            g_lab.add_box(u1 - 0.14, u1, v0 + 0.09, v1 - 0.09, z_flr + 0.88, z_flr + 1.72, "ADDL_Stainless")
            g_glass.add_box(u0 + 0.04, u0 + 0.06, v0 + 0.095, v1 - 0.095, z_flr + 1.12, z_flr + 1.68, "ADDL_Glass")
            g_lab.add_box(u0 + 0.02, u0 + 0.08, v0 + 0.095, v1 - 0.095, z_flr + 1.10, z_flr + 1.12, "ADDL_BronzeAnod")
            g_lab.add_box(u0, u1, v0, v1, z_flr + 1.72, z_flr + 2.26, "ADDL_EquipWhite")
            g_lab.add_box(u0 - 0.015, u0 - 0.002, v0 + 0.06, v1 - 0.06, z_flr + 1.88, z_flr + 2.12, "ADDL_LabBlue")
        g_lab.add_cyl(uc, vc, z_flr + 2.265, z_clg - 0.01, 0.14, "ADDL_GalvSteel", 14)

def add_necropsy_table(g_lab: MeshGroup, uc: float, vc: float, z_flr: float, z_clg: float):
    """Heavy stainless hydraulic veterinary necropsy table w/ recessed end sink, floor drain & overhead surgical lamp."""
    # Pedestal base + hydraulic column
    g_lab.add_box(uc - 0.55, uc + 0.55, vc - 0.42, vc + 0.42, z_flr + 0.006, z_flr + 0.10, "ADDL_Stainless")
    g_lab.add_box(uc - 0.34, uc + 0.34, vc - 0.30, vc + 0.30, z_flr + 0.10, z_flr + 0.82, "ADDL_Stainless")
    # Stainless raised-rim necropsy deck (2.40 m long x 1.05 m wide)
    g_lab.add_box(uc - 1.20, uc + 1.20, vc - 0.52, vc + 0.52, z_flr + 0.82, z_flr + 0.90, "ADDL_Stainless")
    # Raised perimeter splash rim + integrated sink basin at +U end
    g_lab.add_box(uc - 1.20, uc + 1.20, vc - 0.52, vc - 0.47, z_flr + 0.90, z_flr + 0.94, "ADDL_Stainless")
    g_lab.add_box(uc - 1.20, uc + 1.20, vc + 0.47, vc + 0.52, z_flr + 0.90, z_flr + 0.94, "ADDL_Stainless")
    g_lab.add_cyl(uc + 1.05, vc, z_flr + 0.90, z_flr + 1.32, 0.016, "ADDL_Chrome", 10)
    g_lab.add_box(uc + 0.82, uc + 1.05, vc - 0.018, vc + 0.018, z_flr + 1.30, z_flr + 1.33, "ADDL_Chrome")
    # Overhead ceiling-suspended surgical inspection light boom
    g_lab.add_cyl(uc, vc, z_clg - 1.25, z_clg - 0.01, 0.032, "ADDL_Chrome", 12)
    g_lab.add_cyl(uc, vc, z_clg - 1.38, z_clg - 1.25, 0.34, "ADDL_EquipWhite", 18, r_top=0.14)
    g_lab.add_cyl(uc, vc, z_clg - 1.40, z_clg - 1.38, 0.30, "ADDL_LEDLens", 18)

def add_ultralow_freezer(g_lab: MeshGroup, uc: float, vc: float, z_flr: float, facing: str = "S"):
    """-80C upright laboratory ultra-low temperature freezer with stainless handle & digital display."""
    u0, u1 = uc - 0.46, uc + 0.46
    v0, v1 = vc - 0.44, vc + 0.44
    g_lab.add_box(u0, u1, v0, v1, z_flr + 0.008, z_flr + 1.96, "ADDL_EquipWhite")
    if facing == "S":
        g_lab.add_box(u0 + 0.05, u1 - 0.05, v0 - 0.025, v0 - 0.005, z_flr + 0.14, z_flr + 1.72, "ADDL_LabCab")
        g_lab.add_box(u1 - 0.14, u1 - 0.09, v0 - 0.065, v0 - 0.025, z_flr + 0.92, z_flr + 1.32, "ADDL_Chrome")
        g_lab.add_box(u0 + 0.16, u1 - 0.16, v0 - 0.018, v0 - 0.002, z_flr + 1.78, z_flr + 1.90, "ADDL_LabBlue")
    elif facing == "W":
        g_lab.add_box(u0 - 0.025, u0 - 0.005, v0 + 0.05, v1 - 0.05, z_flr + 0.14, z_flr + 1.72, "ADDL_LabCab")
        g_lab.add_box(u0 - 0.065, u0 - 0.025, v1 - 0.14, v1 - 0.09, z_flr + 0.92, z_flr + 1.32, "ADDL_Chrome")
    elif facing == "E":
        g_lab.add_box(u1 + 0.005, u1 + 0.025, v0 + 0.05, v1 - 0.05, z_flr + 0.14, z_flr + 1.72, "ADDL_LabCab")
        g_lab.add_box(u1 + 0.025, u1 + 0.065, v0 + 0.09, v0 + 0.14, z_flr + 0.92, z_flr + 1.32, "ADDL_Chrome")

def add_chair(g_furn: MeshGroup, uc: float, vc: float, z_flr: float, facing: str = "N", mat: str = "ADDL_FabricNavy"):
    """Sculpted ergonomic office/conference chair with 5-spoke caster base, chrome gas lift,
    contoured padded seat, lumbar backrest & twin armrests."""
    for spk in range(5):
        a = 2.0 * math.pi * spk / 5.0
        g_furn.add_box_rot_z(uc + 0.125*math.cos(a), vc + 0.125*math.sin(a), 0.25, 0.030, z_flr + 0.036, z_flr + 0.062, math.degrees(a), "ADDL_BronzeAnod")
        g_furn.add_cyl(uc + 0.24*math.cos(a), vc + 0.24*math.sin(a), z_flr + 0.008, z_flr + 0.036, 0.019, "ADDL_RubberBlack", 6)
    g_furn.add_cyl(uc, vc, z_flr + 0.062, z_flr + 0.43, 0.026, "ADDL_Chrome", 10)
    g_furn.add_box(uc - 0.22, uc + 0.22, vc - 0.21, vc + 0.21, z_flr + 0.43, z_flr + 0.46, "ADDL_BronzeAnod")
    g_furn.add_box(uc - 0.23, uc + 0.23, vc - 0.22, vc + 0.22, z_flr + 0.46, z_flr + 0.515, mat)
    if facing == "N":
        g_furn.add_box(uc - 0.22, uc + 0.22, vc - 0.22, vc - 0.16, z_flr + 0.52, z_flr + 0.96, mat)
        g_furn.add_box(uc - 0.18, uc + 0.18, vc - 0.235, vc - 0.22, z_flr + 0.54, z_flr + 0.92, "ADDL_BronzeAnod")
        for sx in (-0.23, 0.23):
            g_furn.add_box(uc + sx - 0.018, uc + sx + 0.018, vc - 0.14, vc - 0.08, z_flr + 0.50, z_flr + 0.68, "ADDL_BronzeAnod")
            g_furn.add_box(uc + sx - 0.024, uc + sx + 0.024, vc - 0.18, vc + 0.14, z_flr + 0.68, z_flr + 0.71, "ADDL_BronzeAnod")
    elif facing == "S":
        g_furn.add_box(uc - 0.22, uc + 0.22, vc + 0.16, vc + 0.22, z_flr + 0.52, z_flr + 0.96, mat)
        g_furn.add_box(uc - 0.18, uc + 0.18, vc + 0.22, vc + 0.235, z_flr + 0.54, z_flr + 0.92, "ADDL_BronzeAnod")
        for sx in (-0.23, 0.23):
            g_furn.add_box(uc + sx - 0.018, uc + sx + 0.018, vc + 0.08, vc + 0.14, z_flr + 0.50, z_flr + 0.68, "ADDL_BronzeAnod")
            g_furn.add_box(uc + sx - 0.024, uc + sx + 0.024, vc - 0.14, vc + 0.18, z_flr + 0.68, z_flr + 0.71, "ADDL_BronzeAnod")
    elif facing == "E":
        g_furn.add_box(uc - 0.23, uc - 0.17, vc - 0.21, vc + 0.21, z_flr + 0.52, z_flr + 0.96, mat)
        g_furn.add_box(uc - 0.245, uc - 0.23, vc - 0.17, vc + 0.17, z_flr + 0.54, z_flr + 0.92, "ADDL_BronzeAnod")
        for sy in (-0.22, 0.22):
            g_furn.add_box(uc - 0.14, uc - 0.08, vc + sy - 0.018, vc + sy + 0.018, z_flr + 0.50, z_flr + 0.68, "ADDL_BronzeAnod")
            g_furn.add_box(uc - 0.18, uc + 0.14, vc + sy - 0.024, vc + sy + 0.024, z_flr + 0.68, z_flr + 0.71, "ADDL_BronzeAnod")
    else:
        g_furn.add_box(uc + 0.17, uc + 0.23, vc - 0.21, vc + 0.21, z_flr + 0.52, z_flr + 0.96, mat)
        g_furn.add_box(uc + 0.23, uc + 0.245, vc - 0.17, vc + 0.17, z_flr + 0.54, z_flr + 0.92, "ADDL_BronzeAnod")
        for sy in (-0.22, 0.22):
            g_furn.add_box(uc + 0.08, uc + 0.14, vc + sy - 0.018, vc + sy + 0.018, z_flr + 0.50, z_flr + 0.68, "ADDL_BronzeAnod")
            g_furn.add_box(uc - 0.14, uc + 0.18, vc + sy - 0.024, vc + sy + 0.024, z_flr + 0.68, z_flr + 0.71, "ADDL_BronzeAnod")

def add_office_suite(g_furn: MeshGroup, g_clg: MeshGroup, u0: float, u1: float, v0: float, v1: float, z_flr: float, z_clg: float, tag: str):
    """Complete pathologist/faculty office: walnut desk, dual monitors, keyboard/mouse, articulated desk lamp,
    ergonomic chair, 2 guest chairs, 5-shelf bookcase, framed wall whiteboard, framed Purdue art & lighting."""
    um, vm = 0.5*(u0 + u1), 0.5*(v0 + v1)
    # Walnut executive desk + return
    du0, du1 = um - 0.85, um + 0.85
    dv0, dv1 = vm - 0.40, vm + 0.40
    g_furn.add_box(du0, du1, dv0, dv1, z_flr + 0.72, z_flr + 0.76, "ADDL_Walnut")
    g_furn.add_box(du0 + 0.04, du0 + 0.44, dv0 + 0.04, dv1 - 0.04, z_flr + 0.008, z_flr + 0.72, "ADDL_Walnut")
    g_furn.add_box(du1 - 0.44, du1 - 0.04, dv0 + 0.04, dv1 - 0.04, z_flr + 0.008, z_flr + 0.72, "ADDL_Walnut")
    # Dual monitors on desk + keyboard, mouse & sleek brushed-chrome task lamp!
    for mu in (um - 0.28, um + 0.28):
        g_furn.add_box(mu - 0.12, mu + 0.12, dv0 + 0.08, dv0 + 0.20, z_flr + 0.762, z_flr + 0.778, "ADDL_BronzeAnod")
        g_furn.add_cyl(mu, dv0 + 0.14, z_flr + 0.778, z_flr + 0.88, 0.022, "ADDL_Chrome", 10)
        g_furn.add_box(mu - 0.22, mu + 0.22, dv0 + 0.12, dv0 + 0.15, z_flr + 0.88, z_flr + 1.16, "ADDL_BronzeAnod")
        g_furn.add_box(mu - 0.20, mu + 0.20, dv0 + 0.158, dv0 + 0.168, z_flr + 0.90, z_flr + 1.14, "ADDL_ScreenSlide")
    # Keyboard & mouse on desktop
    g_furn.add_box(um - 0.22, um + 0.16, dv1 - 0.24, dv1 - 0.10, z_flr + 0.762, z_flr + 0.780, "ADDL_BronzeAnod")
    g_furn.add_box(um + 0.24, um + 0.32, dv1 - 0.22, dv1 - 0.12, z_flr + 0.762, z_flr + 0.785, "ADDL_BronzeAnod")
    # Articulated brushed-chrome desk task lamp at West desk corner
    lx, ly = du0 + 0.16, dv0 + 0.18
    g_furn.add_cyl(lx, ly, z_flr + 0.762, z_flr + 0.788, 0.075, "ADDL_BronzeAnod", 12)
    g_furn.add_cyl(lx, ly, z_flr + 0.788, z_flr + 1.16, 0.012, "ADDL_Chrome", 10)
    g_furn.add_box(lx - 0.02, lx + 0.20, ly - 0.02, ly + 0.02, z_flr + 1.15, z_flr + 1.175, "ADDL_Chrome")
    g_furn.add_box(lx + 0.10, lx + 0.26, ly - 0.055, ly + 0.055, z_flr + 1.12, z_flr + 1.15, "ADDL_BronzeAnod")
    add_chair(g_furn, um, dv1 + 0.42, z_flr, "S", "ADDL_FabricChar")
    add_chair(g_furn, um - 0.45, dv0 - 0.48, z_flr, "N", "ADDL_FabricNavy")
    add_chair(g_furn, um + 0.45, dv0 - 0.48, z_flr, "N", "ADDL_FabricNavy")
    # Framed dry-erase whiteboard w/ marker tray on North office partition (v1 + 0.05..0.072, cleanly 8 mm off wall!)
    g_furn.add_box(um - 1.15, um + 1.15, v1 + 0.044, v1 + 0.068, z_flr + 1.18, z_flr + 2.18, "ADDL_BrushedAlum")
    g_furn.add_box(um - 1.10, um + 1.10, v1 + 0.032, v1 + 0.044, z_flr + 1.23, z_flr + 2.13, "ADDL_Whiteboard")
    g_furn.add_box(um - 0.70, um + 0.70, v1 - 0.020, v1 + 0.044, z_flr + 1.16, z_flr + 1.19, "ADDL_BrushedAlum")
    # Framed Purdue architectural artwork plaque on South office partition (v0 - 0.068..v0 - 0.044, cleanly 8 mm off wall!)
    g_furn.add_box(um - 0.85, um + 0.85, v0 - 0.068, v0 - 0.044, z_flr + 1.28, z_flr + 2.18, "ADDL_Walnut")
    g_furn.add_quad_uv_mapped((um - 0.78, v0 - 0.034, z_flr + 1.35), (um + 0.78, v0 - 0.034, z_flr + 1.35),
                              (um + 0.78, v0 - 0.034, z_flr + 2.11), (um - 0.78, v0 - 0.034, z_flr + 2.11), "ADDL_ScreenMap")
    # Open 5-shelf walnut bookcase with veterinary reference textbooks along East partition (u1 - 0.42..u1 - 0.02)
    g_furn.add_box(u1 - 0.06, u1 - 0.02, vm - 0.80, vm + 0.80, z_flr + 0.008, z_flr + 1.85, "ADDL_Walnut")
    g_furn.add_box(u1 - 0.42, u1 - 0.06, vm - 0.80, vm - 0.75, z_flr + 0.008, z_flr + 1.85, "ADDL_Walnut")
    g_furn.add_box(u1 - 0.42, u1 - 0.06, vm + 0.75, vm + 0.80, z_flr + 0.008, z_flr + 1.85, "ADDL_Walnut")
    for si, sz in enumerate((0.08, 0.44, 0.80, 1.16, 1.52, 1.81)):
        g_furn.add_box(u1 - 0.42, u1 - 0.06, vm - 0.75, vm + 0.75, z_flr + sz, z_flr + sz + 0.036, "ADDL_Walnut")
        if si < 4:
            for bi, bv in enumerate((-0.62, -0.44, -0.22, 0.08, 0.28, 0.48)):
                bmat = ("ADDL_LabBlue", "ADDL_FabricNavy", "ADDL_FabricGold", "ADDL_Biohazard", "ADDL_EquipWhite")[(si + bi) % 5]
                g_furn.add_box(u1 - 0.34, u1 - 0.08, vm + bv - 0.06, vm + bv + 0.06, z_flr + sz + 0.038, z_flr + sz + 0.28 + (bi % 3)*0.02, bmat)
    add_ceiling_light(g_clg, f"LT_{tag}", um, vm, z_clg, power=160.0, size=(0.60, 1.20))

def add_ada_restroom_block(g_int: MeshGroup, g_furn: MeshGroup, g_clg: MeshGroup, g_door: MeshGroup, g_glass: MeshGroup,
                           u0: float, u1: float, v0: float, v1: float, z_flr: float, z_clg: float, flr_tag: str):
    """Complete pair of Men's (South) & Women's (North) ADA Restrooms:
    ceramic tile floor, clear doorway swings, recessed porcelain vanity sinks, arched chrome faucets,
    framed mirrors, hinged stall doors w/ latches, sculpted porcelain toilets & stainless ADA grab bars."""
    vm = 0.5 * (v0 + v1)
    # Dividing wall between Men's (v0..vm) & Women's (vm..v1)
    g_int.add_box(u0 + 0.012, u1 - 0.012, vm - 0.07, vm + 0.07, z_flr, z_clg - 0.016, "ADDL_EpoxyWall")
    # Ceramic tile floors cleanly placed 10 mm thick on top of structural deck (top at z_flr + 0.010, bottom at z_flr -> opposite normal!)
    g_int.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, vm - 0.08, z_flr, z_flr + 0.010, "ADDL_TileFloor")
    g_int.add_box(u0 + 0.02, u1 - 0.02, vm + 0.08, v1 - 0.02, z_flr, z_flr + 0.010, "ADDL_TileFloor")

    for r_idx, (rv0, rv1, rname) in enumerate([(v0 + 0.08, vm - 0.08, "Mens"), (vm + 0.08, v1 - 0.08, "Womens")]):
        # Ceramic tile wall wainscot (Z = z_flr + 0.014..z_flr + 1.32, 8 mm clear of drywall -> ZERO SAT overlap!)
        g_furn.add_box(u0 + 0.04, u1 - 0.04, rv0 + 0.008, rv0 + 0.022, z_flr + 0.014, z_flr + 1.32, "ADDL_TileFloor")
        g_furn.add_box(u0 + 0.04, u1 - 0.04, rv1 - 0.022, rv1 - 0.008, z_flr + 0.014, z_flr + 1.32, "ADDL_TileFloor")
        # Vanity Counter & 2 Recessed Porcelain Sinks + Arched Gooseneck Chrome Faucets + Soap Dispensers + Framed Mirror!
        van_v0 = rv1 - 0.64 if r_idx == 0 else rv0 + 0.024
        van_v1 = rv1 - 0.024 if r_idx == 0 else rv0 + 0.64
        mir_v = rv1 - 0.024 if r_idx == 0 else rv0 + 0.024
        # Solid granite/epoxy vanity top + ADA knee-clearance apron (u = u0 + 4.20..u0 + 7.60, well clear of doorway at East end u1!)
        vu0, vu1 = u0 + 4.20, u0 + 7.60
        g_furn.add_box(vu0, vu1, van_v0, van_v1, z_flr + 0.78, z_flr + 0.85, "ADDL_LabTop")
        g_furn.add_box(vu0 + 0.06, vu1 - 0.06, van_v0 + 0.06, van_v1 - 0.06, z_flr + 0.64, z_flr + 0.78, "ADDL_LabCab")
        for su in (vu0 + 0.95, vu1 - 0.95):
            vc_s = 0.5 * (van_v0 + van_v1)
            v_sgn = +1 if r_idx == 0 else -1
            # Sculpted recessed porcelain sink rim + inner basin + chrome drain (all vertical face steps >= 8 mm -> ZERO SAT overlap!)
            g_furn.add_cyl(su, vc_s, z_flr + 0.852, z_flr + 0.870, 0.225, "ADDL_Porcelain", 18)
            g_furn.add_cyl(su, vc_s, z_flr + 0.870, z_flr + 0.880, 0.175, "ADDL_EpoxyWall", 16)
            g_furn.add_cyl(su, vc_s, z_flr + 0.880, z_flr + 0.888, 0.028, "ADDL_Chrome", 10)
            # True multi-segment Arched Gooseneck Chrome Faucet + lever handle + deck soap dispenser!
            fv = vc_s + v_sgn * 0.21
            g_furn.add_cyl(su, fv, z_flr + 0.852, z_flr + 0.875, 0.028, "ADDL_Chrome", 12)
            g_furn.add_cyl(su, fv, z_flr + 0.875, z_flr + 1.01, 0.013, "ADDL_Chrome", 10)
            # Smooth continuous curved gooseneck arch (12 tightly spaced spheres -> sleek tubular chrome!)
            arch_r = 0.082
            for ak in range(12):
                tm = math.pi * (ak + 0.5) / 12.0
                av = fv - v_sgn * arch_r * (1.0 - math.cos(tm))
                az = z_flr + 1.01 + arch_r * math.sin(tm)
                g_furn.add_sphere(su, av, az, 0.0145, "ADDL_Chrome", 8, 6)
            # Aerator spout tip pointing straight down into basin
            g_furn.add_cyl(su, fv - v_sgn * 2.0 * arch_r, z_flr + 0.975, z_flr + 1.012, 0.014, "ADDL_Chrome", 10)
            # Deck-mounted chrome soap dispenser beside faucet
            g_furn.add_cyl(su + 0.18, fv, z_flr + 0.852, z_flr + 0.94, 0.016, "ADDL_Chrome", 10)
            g_furn.add_box(su + 0.168, su + 0.192, min(fv, fv - v_sgn*0.075), max(fv, fv - v_sgn*0.075), z_flr + 0.925, z_flr + 0.942, "ADDL_Chrome")
        # Framed mirror above vanity (mirror pane strictly in front of stainless frame -> ZERO coplanar overlap!)
        mva = mir_v - 0.030 if r_idx == 0 else mir_v + 0.006
        mvb = mir_v - 0.006 if r_idx == 0 else mir_v + 0.030
        g_furn.add_box(vu0 + 0.12, vu1 - 0.12, mva, mvb, z_flr + 1.14, z_flr + 2.12, "ADDL_Stainless")
        g_furn.add_box(vu0 + 0.16, vu1 - 0.16,
                       (mva - 0.012) if r_idx == 0 else mvb,
                       mva if r_idx == 0 else (mvb + 0.012),
                       z_flr + 1.18, z_flr + 2.08, "ADDL_Mirror")
        # Stainless Paper Towel Dispenser + Waste Receptacle mounted cleanly beside vanity!
        pv_a = rv1 - 0.14 if r_idx == 0 else rv0 + 0.03
        pv_b = rv1 - 0.03 if r_idx == 0 else rv0 + 0.14
        g_furn.add_box(vu1 + 0.28, vu1 + 0.62, pv_a, pv_b, z_flr + 1.12, z_flr + 1.62, "ADDL_Stainless")
        g_furn.add_box(vu1 + 0.24, vu1 + 0.66, rv1 - 0.34 if r_idx == 0 else rv0 + 0.03,
                       rv1 - 0.03 if r_idx == 0 else rv0 + 0.34, z_flr + 0.014, z_flr + 0.72, "ADDL_BronzeAnod")

        # 2 Toilet Stalls (Wide ADA Stall w/ Ajar Door + Standard Stall) along Outer Wall (u = u0 + 0.24..u0 + 3.60)
        st_back = rv0 + 0.024 if r_idx == 0 else rv1 - 0.024
        st_dir  = +1 if r_idx == 0 else -1
        st_d = 1.68
        front_v = st_back + st_dir * st_d
        # Continuous anodized aluminum overhead stall headrail spanning full stall bank
        g_furn.add_box(u0 + 0.22, u0 + 3.60, front_v - 0.028, front_v + 0.028, z_flr + 2.08, z_flr + 2.13, "ADDL_BrushedAlum")
        for st_i, (su0, su1) in enumerate([(u0 + 0.24, u0 + 2.04), (u0 + 2.04, u0 + 3.56)]):
            va = min(st_back, st_back + st_dir * st_d)
            vb = max(st_back, st_back + st_dir * st_d)
            # Side privacy divider panel (Z = +0.28..+2.05) + floor-anchored pilasters
            g_furn.add_box(su1 - 0.032, su1, va + 0.04, vb - 0.04, z_flr + 0.28, z_flr + 2.05, "ADDL_StallPanel")
            g_furn.add_box(su0 + 0.01, su0 + 0.16, front_v - 0.025, front_v + 0.025, z_flr + 0.014, z_flr + 2.08, "ADDL_StallPanel")
            g_furn.add_box(su1 - 0.16, su1 - 0.01, front_v - 0.025, front_v + 0.025, z_flr + 0.014, z_flr + 2.08, "ADDL_StallPanel")
            # Hinged stall door w/ chrome barrel hinges & slide latch (Wide ADA stall door slightly ajar 35 deg so grab bars & toilet show!)
            dw = (su1 - 0.18) - (su0 + 0.18)
            if st_i == 0:
                hinge_u = su0 + 0.18
                ang_open = 38.0 * st_dir
                rad = math.radians(ang_open)
                duc = hinge_u + 0.5 * dw * math.cos(rad)
                dvc = front_v + 0.5 * dw * math.sin(rad)
                g_furn.add_box_rot_z(duc, dvc, dw, 0.032, z_flr + 0.30, z_flr + 2.02, ang_open, "ADDL_StallPanel")
            else:
                g_furn.add_box(su0 + 0.18, su1 - 0.18, front_v - 0.016, front_v + 0.016, z_flr + 0.30, z_flr + 2.02, "ADDL_StallPanel")
                g_furn.add_box(su1 - 0.30, su1 - 0.18, front_v - 0.036, front_v + 0.036, z_flr + 1.04, z_flr + 1.09, "ADDL_Chrome")
            # Chrome barrel hinges
            for hz in (z_flr + 0.52, z_flr + 1.76):
                g_furn.add_cyl(su0 + 0.17, front_v, hz - 0.045, hz + 0.045, 0.014, "ADDL_Chrome", 8)
            # Sculpted commercial porcelain toilet (pedestal + elongated bowl + seat + chrome flushometer valve + TP dispenser!)
            tu = 0.5 * (su0 + su1)
            tv_bowl = st_back + st_dir * 0.46
            g_furn.add_cyl(tu, tv_bowl - st_dir * 0.10, z_flr + 0.014, z_flr + 0.36, 0.135, "ADDL_Porcelain", 14)
            g_furn.add_cyl(tu, tv_bowl, z_flr + 0.36, z_flr + 0.44, 0.215, "ADDL_Porcelain", 18)
            g_furn.add_cyl(tu, tv_bowl, z_flr + 0.44, z_flr + 0.465, 0.20, "ADDL_EquipWhite", 16)
            # Commercial chrome Sloan flushometer valve + vertical tailpiece
            g_furn.add_cyl(tu, st_back + st_dir * 0.16, z_flr + 0.44, z_flr + 0.84, 0.016, "ADDL_Chrome", 10)
            g_furn.add_cyl(tu, st_back + st_dir * 0.16, z_flr + 0.80, z_flr + 0.90, 0.034, "ADDL_Chrome", 10)
            g_furn.add_box(tu + 0.02, tu + 0.12, st_back + st_dir * 0.145, st_back + st_dir * 0.175, z_flr + 0.83, z_flr + 0.855, "ADDL_Chrome")
            # Dual-roll stainless toilet paper dispenser on divider wall
            g_furn.add_box(su1 - 0.14, su1 - 0.04, tv_bowl + st_dir * 0.10, tv_bowl + st_dir * 0.38, z_flr + 0.62, z_flr + 0.80, "ADDL_Stainless")
            # ADA Stainless Grab Bars (36" rear + 42" side) in Wide ADA Stall (st_i == 0)!
            if st_i == 0:
                g_furn.add_pipe_u(su0 + 0.20, su0 + 1.15, st_back + st_dir * 0.075, z_flr + 0.88, 0.020, "ADDL_Stainless", 10)
                g_furn.add_pipe_v(su0 + 0.09, va + 0.18, va + 1.28, z_flr + 0.88, 0.020, "ADDL_Stainless", 10)

        # Wall-mounted stainless hand dryer near exit (clear of doorway!)
        g_furn.add_box(u1 - 0.38, u1 - 0.14, van_v0 + (0.04 if r_idx == 1 else 0.35), van_v0 + (0.28 if r_idx == 1 else 0.59),
                       z_flr + 1.12, z_flr + 1.42, "ADDL_Stainless")
        add_ceiling_light(g_clg, f"LT_{flr_tag}_{rname}_1", u0 + 2.40, 0.5*(rv0 + rv1), z_clg, power=165.0, size=(0.60, 0.90))
        add_ceiling_light(g_clg, f"LT_{flr_tag}_{rname}_2", u0 + 6.40, 0.5*(rv0 + rv1), z_clg, power=165.0, size=(0.60, 0.90))

def add_steel_stair_flight(g_int: MeshGroup, g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                           z0: float, z1: float, run_axis: str = "U", run_dir: int = +1, n_steps: int = 18):
    """TRUE continuous sloped steel-stringer staircase w/ monolithic closed concrete treads (ZERO riser gaps!),
    continuous sloped handrails & proper horizontal landing returns at both ends!"""
    dz = (z1 - z0) / n_steps
    if run_axis == "U":
        du = (u1 - u0) / n_steps
        # Continuous solid concrete soffit belly slab sealing ALL tread/riser seams light-tight!
        ua_s, za_s = (u0, z0) if run_dir > 0 else (u1, z0)
        ub_s, zb_s = (u1, z1) if run_dir > 0 else (u0, z1)
        if ua_s > ub_s:
            ua_s, ub_s = ub_s, ua_s
            za_s, zb_s = zb_s, za_s
        g_int.add_sloped_bar_u(ua_s, za_s - 0.14, ub_s, zb_s - 0.14, v0 + 0.06, v1 - 0.06, 0.15, "ADDL_Concrete")
        for i in range(n_steps):
            sa = (u0 + i*du) if run_dir > 0 else (u1 - (i + 1)*du)
            sb = sa + du
            za = z0 + i * dz
            zb = za + dz
            g_int.add_box(sa, sb, v0 + 0.06, v1 - 0.06, za - 0.015, zb - 0.030, "ADDL_Concrete")
            g_furn.add_box(sa + 0.008, sb - 0.008, v0 + 0.068, v1 - 0.068, zb - 0.030, zb, "ADDL_GalvSteel")
        # TRUE continuous sloped steel stringers & continuous sloped stainless handrails w/ horizontal landing returns!
        for sv in (v0 + 0.025, v1 - 0.025):
            g_furn.add_sloped_bar_u(ua_s, za_s - 0.15, ub_s, zb_s - 0.15, sv - 0.026, sv + 0.026, 0.25, "ADDL_BronzeAnod")
            g_furn.add_sloped_bar_u(ua_s, za_s + 0.94, ub_s, zb_s + 0.94, sv - 0.016, sv + 0.016, 0.042, "ADDL_Stainless")
            g_furn.add_sloped_bar_u(ua_s, za_s + 0.50, ub_s, zb_s + 0.50, sv - 0.012, sv + 0.012, 0.024, "ADDL_Stainless")
            # Horizontal 32 cm landing handrail returns + vertical terminal stanchions at BOTH ends!
            g_furn.add_box(ua_s - 0.32, ua_s, sv - 0.016, sv + 0.016, za_s + 0.94, za_s + 0.982, "ADDL_Stainless")
            g_furn.add_box(ua_s - 0.32, ua_s, sv - 0.012, sv + 0.012, za_s + 0.50, za_s + 0.524, "ADDL_Stainless")
            g_furn.add_cyl(ua_s - 0.30, sv, za_s + 0.01, za_s + 0.94, 0.015, "ADDL_Stainless", 8)
            g_furn.add_box(ub_s, ub_s + 0.32, sv - 0.016, sv + 0.016, zb_s + 0.94, zb_s + 0.982, "ADDL_Stainless")
            g_furn.add_box(ub_s, ub_s + 0.32, sv - 0.012, sv + 0.012, zb_s + 0.50, zb_s + 0.524, "ADDL_Stainless")
            g_furn.add_cyl(ub_s + 0.30, sv, zb_s + 0.01, zb_s + 0.94, 0.015, "ADDL_Stainless", 8)
            for k in range(0, n_steps + 1, 3):
                t = k / n_steps
                pu = ua_s + t * (ub_s - ua_s)
                pz = za_s + t * (zb_s - za_s)
                g_furn.add_cyl(pu, sv, pz + 0.06, pz + 0.94, 0.014, "ADDL_Stainless", 8)
    else:
        dv = (v1 - v0) / n_steps
        for i in range(n_steps):
            sa = (v0 + i*dv) if run_dir > 0 else (v1 - (i + 1)*dv)
            sb = sa + dv
            za = z0 + i * dz
            zb = za + dz
            g_int.add_box(u0 + 0.06, u1 - 0.06, sa, sb, za - 0.015, zb - 0.030, "ADDL_Concrete")
            g_furn.add_box(u0 + 0.068, u1 - 0.068, sa + 0.008, sb - 0.008, zb - 0.030, zb, "ADDL_GalvSteel")

def add_ceiling_grid(g_clg: MeshGroup, u0: float, u1: float, v0: float, v1: float, z_clg: float, step: float = 2.40):
    """Physical suspended acoustic T-bar ceiling grid bars flush at z_clg - 0.014..z_clg - 0.004 (skipping South Stair cutout!)."""
    u = u0 + step
    while u < u1 - 0.30:
        if -14.90 < u < -7.30:
            g_clg.add_box(u - 0.018, u + 0.018, v0 + 0.05, -16.05, z_clg - 0.014, z_clg - 0.004, "ADDL_GridMetal")
            g_clg.add_box(u - 0.018, u + 0.018, -8.95, v1 - 0.05, z_clg - 0.014, z_clg - 0.004, "ADDL_GridMetal")
        else:
            g_clg.add_box(u - 0.018, u + 0.018, v0 + 0.05, v1 - 0.05, z_clg - 0.014, z_clg - 0.004, "ADDL_GridMetal")
        u += step
    v = v0 + step
    while v < v1 - 0.30:
        if -16.05 < v < -8.95:
            g_clg.add_box(-7.30, u1 - 0.05, v - 0.018, v + 0.018, z_clg - 0.014, z_clg - 0.004, "ADDL_GridMetal")
        else:
            g_clg.add_box(u0 + 0.05, u1 - 0.05, v - 0.018, v + 0.018, z_clg - 0.014, z_clg - 0.004, "ADDL_GridMetal")
        v += step

def add_sofa(g_furn: MeshGroup, uc: float, vc: float, z_flr: float, length: float = 2.10, facing: str = "E", mat: str = "ADDL_FabricNavy"):
    """Modern upholstered institutional lounge sofa w/ walnut plinth, chrome legs, segmented seat & backrest cushions & bolsters."""
    d = 0.86
    n_cush = 3
    pillow_mat = "ADDL_FabricGold" if mat == "ADDL_FabricNavy" else "ADDL_FabricNavy"
    if facing in ("E", "W"):
        u0, u1 = uc - d*0.5, uc + d*0.5
        v0, v1 = vc - length*0.5, vc + length*0.5
        # Recessed walnut plinth base
        g_furn.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z_flr + 0.14, z_flr + 0.25, "ADDL_Walnut")
        # Armrest frames & top padded bolsters
        for av0, av1 in ((v0, v0 + 0.15), (v1 - 0.15, v1)):
            g_furn.add_box(u0, u1, av0, av1, z_flr + 0.25, z_flr + 0.62, mat)
            g_furn.add_box(u0 + 0.02, u1 - 0.02, av0 + 0.015, av1 - 0.015, z_flr + 0.62, z_flr + 0.66, mat)
        # Segmented seat & backrest cushions with crisp upholstery reveals
        cw = (length - 0.34) / n_cush
        for k in range(n_cush):
            ca = v0 + 0.17 + k * cw + 0.012
            cb = v0 + 0.17 + (k + 1) * cw - 0.012
            g_furn.add_box(u0 + 0.02, u1 - 0.01, ca, cb, z_flr + 0.25, z_flr + 0.44, mat)
            if facing == "E":
                g_furn.add_box(u0, u0 + 0.16, ca, cb, z_flr + 0.44, z_flr + 0.84, mat)
                g_furn.add_box(u0 + 0.16, u0 + 0.25, ca + 0.015, cb - 0.015, z_flr + 0.45, z_flr + 0.80, mat)
            else:
                g_furn.add_box(u1 - 0.16, u1, ca, cb, z_flr + 0.44, z_flr + 0.84, mat)
                g_furn.add_box(u1 - 0.25, u1 - 0.16, ca + 0.015, cb - 0.015, z_flr + 0.45, z_flr + 0.80, mat)
        # Accent throw pillows at both corners
        pu_p = u0 + 0.32 if facing == "E" else u1 - 0.32
        for pv_p in (v0 + 0.26, v1 - 0.26):
            g_furn.add_box_rot_z(pu_p, pv_p, 0.12, 0.26, z_flr + 0.445, z_flr + 0.72, 18.0 if pv_p < vc else -18.0, pillow_mat)
    else:
        u0, u1 = uc - length*0.5, uc + length*0.5
        v0, v1 = vc - d*0.5, vc + d*0.5
        g_furn.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z_flr + 0.14, z_flr + 0.25, "ADDL_Walnut")
        for au0, au1 in ((u0, u0 + 0.15), (u1 - 0.15, u1)):
            g_furn.add_box(au0, au1, v0, v1, z_flr + 0.25, z_flr + 0.62, mat)
            g_furn.add_box(au0 + 0.015, au1 - 0.015, v0 + 0.02, v1 - 0.02, z_flr + 0.62, z_flr + 0.66, mat)
        cw = (length - 0.34) / n_cush
        for k in range(n_cush):
            ca = u0 + 0.17 + k * cw + 0.012
            cb = u0 + 0.17 + (k + 1) * cw - 0.012
            g_furn.add_box(ca, cb, v0 + 0.02, v1 - 0.01, z_flr + 0.25, z_flr + 0.44, mat)
            if facing == "N":
                g_furn.add_box(ca, cb, v0, v0 + 0.16, z_flr + 0.44, z_flr + 0.84, mat)
                g_furn.add_box(ca + 0.015, cb - 0.015, v0 + 0.16, v0 + 0.25, z_flr + 0.45, z_flr + 0.80, mat)
            else:
                g_furn.add_box(ca, cb, v1 - 0.16, v1, z_flr + 0.44, z_flr + 0.84, mat)
                g_furn.add_box(ca + 0.015, cb - 0.015, v1 - 0.25, v1 - 0.16, z_flr + 0.45, z_flr + 0.80, mat)
        pv_p = v0 + 0.32 if facing == "N" else v1 - 0.32
        for pu_p in (u0 + 0.26, u1 - 0.26):
            g_furn.add_box_rot_z(pu_p, pv_p, 0.26, 0.12, z_flr + 0.445, z_flr + 0.72, -18.0 if pu_p < uc else 18.0, pillow_mat)
    for pu in (u0 + 0.10, u1 - 0.10):
        for pv in (v0 + 0.10, v1 - 0.10):
            g_furn.add_cyl(pu, pv, z_flr + 0.008, z_flr + 0.14, 0.024, "ADDL_Chrome", 10)

# ==============================================================================
# 8. COMPLETE 3-STORY + MECHANICAL PENTHOUSE INTERIOR ASSEMBLY
# ==============================================================================
def build_interior(g_int: MeshGroup, g_door: MeshGroup, g_glass: MeshGroup,
                   g_clg: MeshGroup, g_lab: MeshGroup, g_furn: MeshGroup,
                   g_mech: MeshGroup, g_sign: MeshGroup):
    # Inner face boundaries of exterior walls (strictly inset by WALL_T = 0.36 -> ZERO overlap!)
    IW = U_W + WALL_T        # -14.84
    IE = U_E - WALL_T        # +12.98
    IS = V_S + WALL_T        # -32.67
    IN = V_N - WALL_T        # +37.16
    I_WP_S = U_WP_S + WALL_T # -18.37
    I_WP_N = U_WP_N + WALL_T # -19.48
    I_SE_W = U_SE_W + WALL_T # -2.20
    I_SE_E = U_SE_E - WALL_T # +19.48
    I_SE_S = V_SE_S + WALL_T # -36.61
    I_SE_N = V_SE_N - WALL_T # -15.31
    I_NE_W = U_NE_W + WALL_T # +1.90
    I_NE_E = U_NE_E - WALL_T # +10.84
    I_NE_N = V_NE_N - WALL_T # +40.59

    # Central N-S Corridor Spine: u = [-2.20 .. +0.40] (2.60 m clear wide institutional corridor!)
    CU0, CU1 = -2.20, 0.40
    # South Stairwell Enclosure: u = [-14.84..-7.40], v = [-16.00..-9.00] (well clear of all windows!)
    # North Stairwell Enclosure (in NE Core): u = [1.90..10.84], v = [37.16..40.59]
    # Central Elevator Shaft: u = [-5.80..-2.34], v = [8.20..12.20]

    # ---- STRUCTURAL FLOOR SLABS (1F finished top at Z_1F, bottom at Z_PL_TOP = 0.342 -> ZERO overlap w/ partitions or plinth!) ----
    Z_PL_TOP = Z_1F - 0.018
    # Disjoint 1F finished floor zones (NO stacking!)
    g_int.add_box(IW, CU0, IS, V_WP_S + WALL_T, Z_PL_TOP, Z_1F, "ADDL_LabFloor")
    g_int.add_box(IW, CU0, 8.20, IN, Z_PL_TOP, Z_1F, "ADDL_LabFloor")
    g_int.add_box(CU0, CU1, IS, IN, Z_PL_TOP, Z_1F, "ADDL_Terrazzo")
    g_int.add_box(CU1, IE, I_SE_N, IN, Z_PL_TOP, Z_1F, "ADDL_LabFloor")
    # 1F West Reception Lobby terrazzo (disjoint!)
    g_int.add_box(I_WP_S, IW, V_WP_S + WALL_T, V_WP_N - WALL_T, Z_PL_TOP, Z_1F, "ADDL_Terrazzo")
    g_int.add_box(IW, CU0, V_WP_S + WALL_T, 8.20, Z_PL_TOP, Z_1F, "ADDL_Terrazzo")
    # 1F NE Core stair base
    g_int.add_box(I_NE_W, I_NE_E, IN, I_NE_N, Z_PL_TOP, Z_1F, "ADDL_Concrete")
    # 1F SE Necropsy & Loading Dock floors (disjoint!)
    g_int.add_box(CU1, 10.10, I_SE_S, I_SE_N, Z_PL_TOP, Z_1F, "ADDL_NecropsyFloor")
    g_int.add_box(CU0, CU1, I_SE_S, IS, Z_PL_TOP, Z_1F, "ADDL_NecropsyFloor")
    g_int.add_box(10.10, 18.24, -31.00, I_SE_N, Z_PL_TOP, Z_1F, "ADDL_DockConcrete")
    g_int.add_box(10.10, I_SE_E, I_SE_S, -31.00, Z_PL_TOP, Z_1F, "ADDL_Concrete")

    # Helper to build disjoint upper floor slab (Z_bot..Z_top) with REAL cutouts for South Stair, North Stair, & Elevator!
    def _add_upper_slab(z_bot, z_top, include_wings=True):
        fm = {"D": "ADDL_CeilingTile"}
        # South Stairwell East floor landing (inside fire door u=-8.85..-7.54) & West half-landing clear cutout
        g_int.add_box(IW + 0.012, CU0, IS + 0.012, -16.00, z_bot, z_top, "ADDL_CarpetOffice", fm)
        g_int.add_box(-8.85, CU0, -16.00, -9.00, z_bot, z_top, "ADDL_Concrete", fm)
        g_int.add_box(IW + 0.012, CU0, -9.00, 8.20, z_bot, z_top, "ADDL_CarpetOffice", fm)
        g_int.add_box(IW + 0.012, -5.80, 8.20, 12.20, z_bot, z_top, "ADDL_LabFloor", fm)
        g_int.add_box(IW + 0.012, CU0, 12.20, IN - 0.012, z_bot, z_top, "ADDL_LabFloor", fm)
        g_int.add_box(CU0, CU1, IS + 0.012, IN - 0.012, z_bot, z_top, "ADDL_Terrazzo", fm)
        g_int.add_box(CU1, IE - 0.012, IS + 0.012, IN - 0.012, z_bot, z_top, "ADDL_LabFloor", fm)
        g_int.add_box(I_NE_W + 0.012, 4.20, IN + 0.012, I_NE_N - 0.012, z_bot, z_top, "ADDL_Concrete", fm)
        if include_wings:
            g_int.add_box(I_WP_S + 0.012, IW + 0.012, V_WP_S + WALL_T + 0.012, V_WP_M, z_bot, z_top, "ADDL_CarpetOffice", fm)
            g_int.add_box(I_WP_N + 0.012, IW + 0.012, V_WP_M, V_WP_N - WALL_T - 0.012, z_bot, z_top, "ADDL_CarpetOffice", fm)
            g_int.add_box(I_SE_W + 0.012, I_SE_E - 0.012, I_SE_S + 0.012, IS + 0.012, z_bot, z_top, "ADDL_BSL3Floor", fm)
            g_int.add_box(IE - 0.012, I_SE_E - 0.002, IS + 0.012, I_SE_N - 0.002, z_bot, z_top, "ADDL_BSL3Floor", fm)

    _add_upper_slab(Z_1C, Z_2F, include_wings=True)
    _add_upper_slab(Z_2C, Z_3F, include_wings=False)

    # ---- VERTICAL CORES (ELEVATOR + NORTH & SOUTH CONTINUOUS STEEL-STRINGER STAIRWELLS) ----
    # Partition top stops at zc - 0.016 (16 mm clear of ceiling grid bars at zc - 0.014..zc - 0.004 -> ZERO SAT overlap!)
    for flr_i, (zf, zc) in enumerate([(Z_1F, Z_1C), (Z_2F, Z_2C), (Z_3F, Z_3C)]):
        zpt = zc - 0.016
        g_int.add_box(-5.80, -5.66, 8.20, 12.20, zf, zpt, "ADDL_Drywall")
        g_int.add_box(-5.66, -2.34, 8.20, 8.34, zf, zpt, "ADDL_Drywall")
        g_int.add_box(-5.66, -2.34, 12.06, 12.20, zf, zpt, "ADDL_Drywall")
        g_int.add_wall_openings("V", -2.34, INT_T, 8.20, 12.20, zf, zpt, [(9.50, 10.90, zf, zf + 2.25)], "ADDL_Drywall")
        g_door.add_box(-2.36, -2.18, 9.50, 9.56, zf + 0.008, zf + 2.25, "ADDL_Stainless")
        g_door.add_box(-2.36, -2.18, 10.84, 10.90, zf + 0.008, zf + 2.25, "ADDL_Stainless")
        g_door.add_box(-2.36, -2.18, 9.56, 10.84, zf + 2.19, zf + 2.25, "ADDL_Stainless")
        g_door.add_box(-2.30, -2.24, 9.56, 10.19, zf + 0.01, zf + 2.19, "ADDL_Stainless")
        g_door.add_box(-2.30, -2.24, 10.21, 10.84, zf + 0.01, zf + 2.19, "ADDL_Stainless")
        g_furn.add_box(-2.195, -2.18, 11.12, 11.28, zf + 1.05, zf + 1.32, "ADDL_Stainless")
        g_furn.add_box(-2.195, -2.18, 10.02, 10.38, zf + 2.38, zf + 2.58, "ADDL_BronzeAnod")

        g_int.add_box(IW + 0.012, -7.40, -16.00, -15.86, zf, zpt, "ADDL_Drywall")
        g_int.add_box(IW + 0.012, -7.40, -9.14, -9.00, zf, zpt, "ADDL_Drywall")
        g_int.add_wall_openings("V", -7.54, INT_T, -15.86, -9.14, zf, zpt, [(-11.40, -10.20, zf, zf + 2.24)], "ADDL_Drywall")
        add_framed_door(g_door, g_glass, "V", -7.54, INT_T, -11.40, -10.20, zf, zf + 2.24, leaf_mat="ADDL_GalvSteel", vision_lite=True)
        # North Stairwell south partition extended flush to I_NE_W..I_NE_E (1.90..10.84) — seals 12 mm vertical light crack!
        g_int.add_wall_openings("U", IN - INT_T, INT_T, I_NE_W, I_NE_E, zf, zpt, [(2.35, 3.55, zf, zf + 2.24)], "ADDL_Drywall")
        add_framed_door(g_door, g_glass, "U", IN - INT_T, INT_T, 2.35, 3.55, zf, zf + 2.24, leaf_mat="ADDL_GalvSteel", vision_lite=True)

        z_next = (Z_2F, Z_3F, Z_ROOF)[flr_i]
        zm = 0.5 * (zf + z_next)
        # Continuous drywall shaft fascia covering inter-floor slab bands (>=8 mm clear of slab faces -> 0 SAT overlaps & 0 exposed dark concrete!)
        if flr_i < 2:
            g_int.add_box(IW + 0.012, -8.862, -15.990, -15.860, zpt, z_next - 0.008, "ADDL_Drywall")
            g_int.add_box(IW + 0.012, -8.862, -9.140, -9.010, zpt, z_next - 0.008, "ADDL_Drywall")
            g_int.add_box(-8.862, -8.850, -15.860, -9.140, zc, z_next - 0.008, "ADDL_Drywall")
            g_int.add_box(I_NE_W, I_NE_E, IN - 0.002, IN + 0.010, zpt, z_next - 0.008, "ADDL_Drywall")
            g_int.add_box(4.200, 4.212, IN + 0.012, I_NE_N - 0.012, zc, z_next - 0.008, "ADDL_Drywall")
        # Helper for glass & stainless steel safety guardrails on open stair landing edges!
        def _add_guardrail_v(ug, vg0, vg1, z_base):
            g_furn.add_box(ug - 0.018, ug + 0.018, vg0, vg1, z_base + 1.00, z_base + 1.045, "ADDL_Stainless")
            g_furn.add_box(ug - 0.014, ug + 0.014, vg0, vg1, z_base + 0.06, z_base + 0.09, "ADDL_Stainless")
            g_glass.add_box(ug - 0.006, ug + 0.006, vg0 + 0.04, vg1 - 0.04, z_base + 0.095, z_base + 0.995, "ADDL_Glass")
            for pv in (vg0 + 0.02, 0.5*(vg0 + vg1), vg1 - 0.02):
                g_furn.add_cyl(ug, pv, z_base + 0.008, z_base + 1.00, 0.018, "ADDL_Stainless", 8)

        if flr_i < 2:
            # South Switchback Stair: West half-landing + two continuous sloped steel-stringer flights to East floor landing!
            g_int.add_box(IW + 0.02, -12.60, -15.82, -9.18, zm - 0.16, zm, "ADDL_Concrete")
            add_steel_stair_flight(g_int, g_furn, -12.58, -8.87, -15.65, -12.65, zf + 0.01, zm, "U", -1, 10)
            add_steel_stair_flight(g_int, g_furn, -12.58, -8.87, -12.35, -9.35, zm, z_next, "U", +1, 10)
            _add_guardrail_v(-12.56, -12.64, -12.36, zm)
            if flr_i > 0:
                _add_guardrail_v(-8.82, -15.70, -12.66, zf)
            add_ceiling_light(g_clg, f"LT_StairS_{flr_i+1}", -8.15, -12.50, zc, power=180.0, size=(0.50, 1.10))
            add_ceiling_light(g_clg, f"LT_StairS_Mid_{flr_i+1}", -13.70, -12.50, zm - 0.162, power=160.0, size=(0.45, 1.00))

        # North Switchback Stair (NE Core): West floor landing (u=1.90..4.20) <-> East half-landing (u=8.95..10.82)!
        g_int.add_box(8.95, I_NE_E - 0.02, IN + 0.02, I_NE_N - 0.02, zm - 0.16, zm, "ADDL_Concrete")
        add_steel_stair_flight(g_int, g_furn, 4.22, 8.93, IN + 0.14, 38.76, zf + 0.01, zm, "U", +1, 10)
        add_steel_stair_flight(g_int, g_furn, 4.22, 8.93, 38.98, I_NE_N - 0.14, zm, z_next, "U", -1, 10)
        _add_guardrail_v(8.98, 38.77, 38.97, zm)
        if flr_i > 0:
            _add_guardrail_v(4.16, 38.98, I_NE_N - 0.14, zf)
        # Mount stairwell ceiling troffer strictly flush on West floor-landing soffit & East half-landing soffit — ZERO floating lights!
        add_ceiling_light(g_clg, f"LT_StairN_{flr_i+1}", 3.05 if flr_i < 2 else 6.50, 38.90, zc if flr_i < 2 else 15.18, power=185.0, size=(0.55, 1.10))
        add_ceiling_light(g_clg, f"LT_StairN_Mid_{flr_i+1}", 9.88, 38.90, zm - 0.162, power=150.0, size=(0.45, 0.90))

    # Helper for corridor walls & acoustic ceiling grids per floor
    def _build_corridor_and_restrooms(zf, zc, tag):
        zpt = zc - 0.016
        w_doors = [(-28.6, -27.4, zf, zf + 2.24), (-20.4, -19.2, zf, zf + 2.24),
                   (-11.4, -10.2, zf, zf + 2.24), (-3.8, -1.6, zf, zf + 2.34),
                   (18.0, 19.2, zf, zf + 2.24), (26.0, 27.1, zf, zf + 2.24),
                   (29.8, 30.9, zf, zf + 2.24), (34.4, 35.6, zf, zf + 2.24)]
        g_int.add_wall_openings("V", CU0 - INT_T, INT_T, IS + 0.012, 8.20, zf, zpt, w_doors, "ADDL_Drywall")
        g_int.add_wall_openings("V", CU0 - INT_T, INT_T, 12.20, IN - 0.012, zf, zpt, w_doors, "ADDL_Drywall")
        for da, db, za, zb in w_doors:
            dbl = (db - da) > 1.8
            add_framed_door(g_door, g_glass, "V", CU0 - INT_T, INT_T, da, db, za, zb,
                            leaf_mat="ADDL_OakDoor", vision_lite=not (25.5 < da < 31.5), double_leaf=dbl)

        e_doors = [(-25.0, -23.0, zf, zf + 2.34), (-8.5, -7.3, zf, zf + 2.24),
                   (8.0, 9.2, zf, zf + 2.24), (24.0, 25.4, zf, zf + 2.24)]
        g_int.add_wall_openings("V", CU1, INT_T, IS + 0.012, IN - 0.012, zf, zpt, e_doors, "ADDL_Drywall")
        for da, db, za, zb in e_doors:
            dbl = (db - da) > 1.8
            add_framed_door(g_door, g_glass, "V", CU1, INT_T, da, db, za, zb,
                            leaf_mat="ADDL_OakDoor", vision_lite=True, double_leaf=dbl)

        g_int.add_box(IW + 0.012, CU0 - INT_T, 24.46, 24.60, zf, zpt, "ADDL_Drywall")
        g_int.add_box(IW + 0.012, CU0 - INT_T, 32.60, 32.74, zf, zpt, "ADDL_Drywall")
        add_ada_restroom_block(g_int, g_furn, g_clg, g_door, g_glass, IW + 0.012, CU0 - INT_T, 24.60, 32.60, zf, zc, tag)

        add_ceiling_grid(g_clg, IW + 0.08, IE - 0.08, IS + 0.08, IN - 0.08, zc, step=2.80)
        for cv in (-28.0, -20.0, -12.0, -4.0, 4.0, 12.0, 20.0, 28.0, 34.5):
            add_ceiling_light(g_clg, f"LT_{tag}_Corr_{int(cv+40)}", 0.5*(CU0 + CU1), cv, zc, power=150.0, size=(0.55, 1.20))

    # ==================================================================
    # FLOOR 1 (Z = 0.36..4.10): RECEPTION LOBBY, DIAGNOSTIC LABS, NECROPSY & DOCK
    # ==================================================================
    _build_corridor_and_restrooms(Z_1F, Z_1C, "1F")

    # 1F West Reception Lobby & Client Waiting Lounge (u = I_WP_S..CU0-INT_T, v = -8.34..8.20)
    g_int.add_box(IW + 0.012, CU0 - INT_T, 8.06, 8.20, Z_1F, Z_1C - 0.016, "ADDL_Drywall")
    # The winter 2016 reception portrait shows a pale wall and pinned notices
    # above side-by-side displays. Keep the public counter and clear the sightline.
    g_furn.add_box(-5.40,-5.28,-2.20,4.20,.38,4.08,"ADDL_Drywall")
    for y in (0.1,2.2):
        g_furn.add_box(-5.47,-5.4,y-.83,y+.83,1.41,2.54,"ADDL_BrushedAlum")
        g_furn.add_box(-5.481,-5.47,y-.80,y+.80,1.44,2.51,"ADDL_OakDoor")
        for j in range(4):
            v = y-.58+j*.38
            z = 2.18-.065*(j%3)
            g_furn.add_box(-5.494,-5.481,v-.14,v+.14,z-.195,z+.195,
                           ["ADDL_Drywall","ADDL_FabricGold","ADDL_EquipWhite","ADDL_PipeRed"][j])
            for k in range(4):
                g_furn.add_box(-5.499,-5.494,v-.096,v+.096,z+.077-k*.041,z+.086-k*.041,"ADDL_AccentWall")
            g_furn.add_box(-5.505,-5.494,v-.016,v+.016,z+.143,z+.175,"ADDL_BronzeAnod")
        g_furn.add_box(-7.72,-7.34,y+.44,y+.71,1.143,1.166,"ADDL_BronzeAnod")
        g_furn.add_box(-7.55,-7.50,y+.56,y+.61,1.166,1.43,"ADDL_Chrome")
        g_furn.add_box(-7.57,-7.49,y+.33,y+.84,1.34,1.68,"ADDL_BrushedAlum")
        g_furn.add_box(-7.49,-7.48,y+.35,y+.82,1.36,1.66,"ADDL_ScreenDark")
        g_furn.add_box(-7.26,-7.075,y-.23,y+.23,1.143,1.166,"ADDL_BronzeAnod")
        for k in range(5):
            u=-7.244+.034*k
            g_furn.add_box(u,u+.025,y-.208,y+.208,1.166,1.175,"ADDL_BrushedAlum")

    # Curved/L-shaped Specimen Check-In & Reception Desk (u = -8.20..-6.60, v = -1.20..+3.80)
    g_furn.add_box(-8.20, -6.60, -1.20, 3.80, Z_1F + 0.015, Z_1F + 0.78, "ADDL_Walnut")
    g_furn.add_box(-8.24, -7.85, -1.20, 3.80, Z_1F + 0.78, Z_1F + 1.12, "ADDL_Walnut")
    g_furn.add_box(-8.28, -7.78, -1.24, 3.84, Z_1F + 1.12, Z_1F + 1.17, "ADDL_Limestone")
    # Glass bio-shield screen & dual receptionist monitors w/ solid stands
    g_glass.add_box(-8.12, -8.10, -0.80, 3.40, Z_1F + 1.175, Z_1F + 1.72, "ADDL_Glass")
    for rv in (0.10, 2.20):
        g_furn.add_cyl(-7.48, rv, Z_1F + 0.782, Z_1F + 0.88, 0.022, "ADDL_Chrome", 8)
        g_furn.add_box(-7.50, -7.46, rv - 0.25, rv + 0.25, Z_1F + 0.88, Z_1F + 1.18, "ADDL_BronzeAnod")
        add_chair(g_furn, -6.95, rv, Z_1F + 0.015, "W", "ADDL_FabricChar")
    # Client Waiting Lounge Sofas, Coffee Tables, Visitor Seating, Digital Directory Kiosk & Sculpted Ficus Trees!
    add_sofa(g_furn, -13.20, -4.60, Z_1F + 0.015, 2.20, "N", "ADDL_FabricNavy")
    add_sofa(g_furn, -15.80, -2.50, Z_1F + 0.015, 2.10, "E", "ADDL_FabricNavy")
    add_sofa(g_furn, -10.40, -2.60, Z_1F + 0.015, 1.90, "W", "ADDL_FabricGold")
    g_furn.add_box(-14.00, -12.20, -3.10, -2.10, Z_1F + 0.40, Z_1F + 0.45, "ADDL_Walnut")
    for pu in (-13.90, -12.30):
        for pv in (-3.00, -2.20):
            g_furn.add_cyl(pu, pv, Z_1F + 0.015, Z_1F + 0.40, 0.022, "ADDL_Chrome", 8)
    # Double-sided Free-standing Purdue ADDL Digital Wayfinding & Directory Kiosk near North lobby entry
    g_furn.add_box(-12.60, -11.80, 4.55, 5.15, Z_1F + 0.015, Z_1F + 0.08, "ADDL_BronzeAnod")
    g_furn.add_box(-12.35, -12.05, 4.70, 5.00, Z_1F + 0.08, Z_1F + 1.88, "ADDL_BronzeAnod")
    g_furn.add_quad_uv_mapped((-12.362, 4.72, Z_1F + 0.92), (-12.362, 4.98, Z_1F + 0.92),
                              (-12.362, 4.98, Z_1F + 1.80), (-12.362, 4.72, Z_1F + 1.80), "ADDL_ScreenMap")
    g_furn.add_quad_uv_mapped((-12.038, 4.98, Z_1F + 0.92), (-12.038, 4.72, Z_1F + 0.92),
                              (-12.038, 4.72, Z_1F + 1.80), (-12.038, 4.98, Z_1F + 1.80), "ADDL_ScreenMap")
    # Framed Purdue Veterinary Diagnostic Wall Display on North Lobby Wall (v = 8.05)
    g_furn.add_box(-11.40, -8.20, 7.98, 8.05, Z_1F + 1.25, Z_1F + 2.45, "ADDL_Walnut")
    g_furn.add_quad_uv_mapped((-8.28, 7.972, Z_1F + 1.32), (-11.32, 7.972, Z_1F + 1.32),
                              (-11.32, 7.972, Z_1F + 2.38), (-8.28, 7.972, Z_1F + 2.38), "ADDL_ScreenMap")
    # Complete West Pavilion 1F acoustic ceiling grid
    add_ceiling_grid(g_clg, I_WP_S + 0.06, IW - 0.04, V_WP_S + WALL_T + 0.06, V_WP_N - WALL_T - 0.06, Z_1C, step=2.40)
    # Layered multi-cluster indoor ficus trees in recessed limestone planters (ZERO crude spheres!)
    for p_idx, (pu, pv) in enumerate(((-17.2, 4.8), (-17.2, -7.4), (-5.8, -6.8))):
        g_furn.add_cyl(pu, pv, Z_1F + 0.015, Z_1F + 0.54, 0.29, "ADDL_Limestone", 18)
        g_furn.add_cyl(pu, pv, Z_1F + 0.54, Z_1F + 0.565, 0.25, "ADDL_SoilDark", 16)
        g_furn.add_cyl(pu, pv, Z_1F + 0.565, Z_1F + 1.22, 0.038, "ADDL_Walnut", 12, r_top=0.026)
        g_furn.add_botanical_foliage(pu, pv, Z_1F + 1.05, radius=0.40, height=0.72, seed=p_idx + 10)
    for lu, lv in ((-14.8, 1.8), (-11.2, 1.8), (-13.5, -4.4), (-8.5, 4.8), (-4.0, -4.0)):
        add_ceiling_light(g_clg, f"LT_1F_Lobby_{int(lu+20)}_{int(lv+10)}", lu, lv, Z_1C, power=240.0, size=(0.65, 1.30), warm=True)

    # 1F Specimen Accessioning & Sample Intake Lab (u = IW..CU0-INT_T, v = 12.20..24.46)
    add_lab_bench(g_lab, -13.6, -4.2, 14.4, 15.8, Z_1F, reagent_shelf=True, sink_end=True, stools_side="N")
    add_lab_bench(g_lab, -13.6, -4.2, 19.2, 20.6, Z_1F, reagent_shelf=True, sink_end=True, stools_side="S")
    add_biosafety_cabinet(g_lab, g_glass, -12.6, 23.85, Z_1F, Z_1C, "S", width=1.80)
    add_biosafety_cabinet(g_lab, g_glass, -8.8, 23.85, Z_1F, Z_1C, "S", width=1.80)
    add_ultralow_freezer(g_lab, -5.2, 23.90, Z_1F, "S")
    add_ultralow_freezer(g_lab, -3.8, 23.90, Z_1F, "S")
    for lu, lv in ((-11.0, 15.5), (-6.2, 15.5), (-11.0, 21.5), (-6.2, 21.5)):
        add_ceiling_light(g_clg, f"LT_1F_Intake_{int(lu+20)}_{int(lv)}", lu, lv, Z_1C, power=240.0)

    # 1F Staff Locker & Bio-Change / Gowning Room (u = IW..CU0-INT_T, v = 32.74..IN)
    for lk in range(8):
        lu = -13.8 + lk * 0.55
        g_furn.add_box(lu, lu + 0.50, 32.82, 33.42, Z_1F + 0.01, Z_1F + 1.98, "ADDL_LabBlue")
    g_furn.add_box(-13.2, -9.8, 34.60, 35.15, Z_1F + 0.42, Z_1F + 0.47, "ADDL_OakDoor")
    for pu in (-12.9, -10.1):
        g_furn.add_box(pu - 0.04, pu + 0.04, 34.68, 35.07, Z_1F + 0.01, Z_1F + 0.42, "ADDL_BronzeAnod")
    add_lab_bench(g_lab, -7.8, -3.2, 33.2, 34.0, Z_1F, reagent_shelf=False, sink_end=True)
    add_ceiling_light(g_clg, "LT_1F_Locker_1", -11.0, 35.0, Z_1C, power=180.0)
    add_ceiling_light(g_clg, "LT_1F_Locker_2", -5.8, 35.0, Z_1C, power=180.0)

    # 1F West-South: Client Consultation Room (-24.5..-16.0) & Media Prep / Autoclave Sterilization (-32.67..-24.64)
    g_int.add_box(IW + 0.012, CU0 - INT_T, -24.64, -24.50, Z_1F, Z_1C - 0.016, "ADDL_Drywall")
    # Consultation table & chairs
    g_furn.add_box(-11.4, -6.2, -21.2, -19.4, Z_1F + 0.72, Z_1F + 0.77, "ADDL_Walnut")
    for pu in (-10.8, -6.8):
        g_furn.add_cyl(pu, -20.3, Z_1F + 0.01, Z_1F + 0.72, 0.08, "ADDL_Chrome", 12)
    for cu in (-10.4, -9.1, -7.8, -6.8):
        add_chair(g_furn, cu, -21.75, Z_1F, "N")
        add_chair(g_furn, cu, -18.85, Z_1F, "S")
    add_ceiling_light(g_clg, "LT_1F_Consult_1", -10.8, -20.3, Z_1C, power=200.0, warm=True)
    add_ceiling_light(g_clg, "LT_1F_Consult_2", -6.2, -20.3, Z_1C, power=200.0, warm=True)
    # Media Prep & Twin Pass-Through Stainless Autoclaves (v = -32.67..-24.64)
    for au in (-12.8, -10.2):
        g_lab.add_box(au - 0.85, au + 0.85, -26.2, -24.75, Z_1F + 0.01, Z_1F + 2.08, "ADDL_Stainless")
        g_lab.add_box(au - 0.55, au + 0.55, -26.26, -26.20, Z_1F + 0.65, Z_1F + 1.65, "ADDL_LabCab")
    add_lab_bench(g_lab, -13.2, -4.4, -30.2, -28.8, Z_1F, reagent_shelf=True, sink_end=True, stools_side="N")
    add_ceiling_light(g_clg, "LT_1F_Auto_1", -11.0, -28.6, Z_1C, power=220.0)
    add_ceiling_light(g_clg, "LT_1F_Auto_2", -5.8, -28.6, Z_1C, power=220.0)

    # 1F East-North Diagnostic Labs (u = CU1+INT_T..IE, v = -14.95..IN):
    #   Virology/Serology (-14.95..+1.0), Avian Lab (+1.14..+18.0), Bacteriology & Culture (+18.14..+37.16)
    g_int.add_box(CU1 + INT_T, IE - 0.012, 1.00, 1.14, Z_1F, Z_1C - 0.016, "ADDL_Drywall")
    g_int.add_box(CU1 + INT_T, IE - 0.012, 18.00, 18.14, Z_1F, Z_1C - 0.016, "ADDL_Drywall")
    # Virology/Serology Prep
    add_lab_bench(g_lab, 2.2, 11.4, -10.8, -9.4, Z_1F, True, True, "N")
    add_lab_bench(g_lab, 2.2, 11.4, -4.8, -3.4, Z_1F, True, True, "S")
    add_biosafety_cabinet(g_lab, g_glass, 4.4, 0.42, Z_1F, Z_1C, "S", width=1.80)
    add_biosafety_cabinet(g_lab, g_glass, 8.8, 0.42, Z_1F, Z_1C, "S", width=1.80)
    for lv in (-10.0, -4.0):
        add_ceiling_light(g_clg, f"LT_1F_Viro_{int(lv+20)}_W", 4.2, lv, Z_1C, power=240.0)
        add_ceiling_light(g_clg, f"LT_1F_Viro_{int(lv+20)}_E", 9.6, lv, Z_1C, power=240.0)
    # Avian & Poultry Diagnostic Lab
    add_lab_bench(g_lab, 2.2, 11.4, 4.8, 6.2, Z_1F, True, True, "N")
    add_lab_bench(g_lab, 2.2, 11.4, 11.6, 13.0, Z_1F, True, True, "S")
    add_biosafety_cabinet(g_lab, g_glass, 4.5, 17.42, Z_1F, Z_1C, "S", width=1.80)
    add_biosafety_cabinet(g_lab, g_glass, 9.2, 17.42, Z_1F, Z_1C, "S", width=1.80)
    for lv in (5.5, 12.5):
        add_ceiling_light(g_clg, f"LT_1F_Avian_{int(lv)}_W", 4.2, lv, Z_1C, power=240.0)
        add_ceiling_light(g_clg, f"LT_1F_Avian_{int(lv)}_E", 9.6, lv, Z_1C, power=240.0)
    # Bacteriology & Culture Lab (3 island benches + 3 biosafety cabinets + upper glass-front wall cabinets + ultra-low freezers!)
    for bv in (21.6, 27.6, 33.4):
        add_lab_bench(g_lab, 2.2, 11.4, bv - 0.70, bv + 0.70, Z_1F, True, True, "N")
    for bu in (3.2, 6.6, 10.0):
        add_biosafety_cabinet(g_lab, g_glass, bu, 18.70, Z_1F, Z_1C, "N", width=1.70)
    # Upper wall-mounted glass-front lab cabinetry along solid West corridor partition (u = CU1+INT_T+0.02..+0.42)
    for cv in (20.8, 22.8, 29.0, 31.0, 33.0):
        g_lab.add_box(CU1 + INT_T + 0.02, CU1 + INT_T + 0.40, cv - 0.85, cv + 0.85, Z_1F + 1.55, Z_1F + 2.38, "ADDL_LabCab")
        g_glass.add_box(CU1 + INT_T + 0.402, CU1 + INT_T + 0.415, cv - 0.76, cv + 0.76, Z_1F + 1.64, Z_1F + 2.28, "ADDL_Glass")
    add_ultralow_freezer(g_lab, 5.6, 36.50, Z_1F, "S")
    add_ultralow_freezer(g_lab, 7.0, 36.50, Z_1F, "S")
    for lv in (21.5, 27.5, 33.5):
        add_ceiling_light(g_clg, f"LT_1F_Bact_{int(lv)}_W", 4.2, lv, Z_1C, power=240.0)
        add_ceiling_light(g_clg, f"LT_1F_Bact_{int(lv)}_E", 9.6, lv, Z_1C, power=240.0)

    # 1F SOUTHEAST NECROPSY / POSTMORTEM SUITE & SPECIMEN RECEIVING LOADING DOCK!
    # Partition dividing Main Necropsy Floor (u = CU1+INT_T..10.10) from Receiving Dock (u = 10.24..18.24) w/ double stainless impact doors!
    g_int.add_wall_openings("V", 10.10, INT_T, I_SE_S + 0.012, I_SE_N - 0.012, Z_1F, Z_1C - 0.016,
                            [(-25.8, -23.4, Z_1F, Z_1F + 2.50)], "ADDL_EpoxyWall")
    add_framed_door(g_door, g_glass, "V", 10.10, INT_T, -25.8, -23.4, Z_1F, Z_1F + 2.50,
                    leaf_mat="ADDL_Stainless", vision_lite=True, double_leaf=True)
    # Walk-in Cooler partition (v = -31.14..-31.00, u = 10.24..I_SE_E) w/ insulated stainless cooler door!
    g_int.add_wall_openings("U", -31.14, INT_T, 10.24, I_SE_E - 0.012, Z_1F, Z_1C - 0.016, [(13.5, 15.1, Z_1F, Z_1F + 2.40)], "ADDL_Stainless")
    add_framed_door(g_door, g_glass, "U", -31.14, INT_T, 13.5, 15.1, Z_1F, Z_1F + 2.40, leaf_mat="ADDL_Stainless", vision_lite=False)
    # Glazed Student Viewing Gallery along North wall of Necropsy Hall (v = -15.45..-15.31, u = 1.6..9.6)
    g_int.add_wall_openings("U", I_SE_N - INT_T, INT_T, CU1 + INT_T, 10.10, Z_1F, Z_1C - 0.016,
                            [(2.0, 9.2, Z_1F + 1.05, Z_1F + 2.60)], "ADDL_EpoxyWall")
    g_glass.add_box(2.02, 9.18, I_SE_N - 0.08, I_SE_N - 0.06, Z_1F + 1.07, Z_1F + 2.58, "ADDL_Glass")

    # 3 Hydraulic Stainless Necropsy Tables + Floor Trench Drain + Overhead Steel I-Beam Monorail Hoist!
    for nv in (-32.4, -26.2, -20.0):
        add_necropsy_table(g_lab, 5.20, nv, Z_1F + 0.01, Z_1C)
    # Recessed stainless floor trench drain running N-S behind tables
    g_lab.add_box(7.80, 8.20, -35.2, -17.0, Z_1F + 0.011, Z_1F + 0.020, "ADDL_GalvSteel")
    # Overhead steel I-beam monorail hoist suspended from ceiling (runs into Receiving Dock!)
    g_lab.add_box(1.50, 9.80, -24.75, -24.45, Z_1C - 0.34, Z_1C - 0.14, "ADDL_SafetyYellow")
    for hu in (2.2, 5.2, 8.2):
        g_lab.add_box(hu - 0.06, hu + 0.06, -24.66, -24.54, Z_1C - 0.14, Z_1C - 0.008, "ADDL_BronzeAnod")
    # Hoist trolley & chain hook
    g_lab.add_box(4.85, 5.55, -24.85, -24.35, Z_1C - 0.56, Z_1C - 0.34, "ADDL_BronzeAnod")
    g_lab.add_cyl(5.20, -24.60, Z_1C - 1.50, Z_1C - 0.56, 0.018, "ADDL_Chrome", 8)
    # Specimen trim downdraft station along West necropsy wall
    add_lab_bench(g_lab, 0.80, 1.80, -33.0, -27.0, Z_1F + 0.01, reagent_shelf=False, sink_end=True)
    # Receiving Dock interior: Raised concrete staging deck flush w/ overhead doors (Z=1.10 m) + forklift ramp + stairs + railing!
    g_int.add_box(15.80, 18.23, -30.98, -15.32, Z_1F + 0.008, 1.10, "ADDL_DockConcrete")
    g_int.add_sloped_ramp_u(12.40, 15.80, -23.00, -19.80, Z_1F + 0.008, Z_1F + 0.04, 1.10, "ADDL_DockConcrete")
    # Concrete access stairs beside ramp (v = -19.50..-18.10)
    for st in range(4):
        z_st = Z_1F + 0.01 + (st + 1) * (1.10 - Z_1F) / 4.0
        g_int.add_box(14.52 + st*0.32, 14.84 + st*0.32, -19.50, -18.10, Z_1F + 0.008, z_st, "ADDL_Concrete")
    # Safety-yellow steel pipe guardrail along open interior staging platform drop-offs
    for rg0, rg1 in ((-30.80, -23.10), (-18.00, -15.50)):
        g_lab.add_pipe_v(15.92, rg0, rg1, 2.08, 0.024, "ADDL_SafetyYellow", 10)
        g_lab.add_pipe_v(15.92, rg0, rg1, 1.62, 0.020, "ADDL_SafetyYellow", 10)
        for pv in np.linspace(rg0 + 0.15, rg1 - 0.15, max(2, int((rg1 - rg0) // 1.8) + 1)):
            g_lab.add_cyl(15.92, float(pv), 1.104, 2.08, 0.024, "ADDL_SafetyYellow", 8)
    # Stainless intake worktables + specimen floor scale + barcode desk
    for cv in (-28.0, -25.0):
        g_lab.add_box(12.2, 14.2, cv - 0.45, cv + 0.45, Z_1F + 0.80, Z_1F + 0.86, "ADDL_Stainless")
        g_lab.add_box(12.3, 14.1, cv - 0.38, cv + 0.38, Z_1F + 0.24, Z_1F + 0.27, "ADDL_GalvSteel")
        for pu in (12.3, 14.1):
            for pv in (cv - 0.38, cv + 0.38):
                g_lab.add_cyl(pu, pv, Z_1F + 0.01, Z_1F + 0.80, 0.024, "ADDL_Chrome", 8)
    # Specimen coolers sitting on stainless intake table & staging platform
    g_lab.add_box(12.6, 13.4, -28.30, -27.70, Z_1F + 0.862, Z_1F + 1.24, "ADDL_LabBlue")
    g_lab.add_box(12.58, 13.42, -28.32, -27.68, Z_1F + 1.24, Z_1F + 1.30, "ADDL_EquipWhite")
    g_lab.add_box(16.3, 17.2, -28.20, -27.40, 1.104, 1.56, "ADDL_LabBlue")
    g_lab.add_box(16.28, 17.22, -28.22, -27.38, 1.56, 1.63, "ADDL_EquipWhite")
    # Heavy-duty 3-tier industrial steel pallet racking along North dock wall (u=[10.45..13.45], 100% clear of service door u=[13.90..15.05]!)
    for ru in (10.50, 11.95, 13.40):
        for rv in (-16.45, -15.52):
            g_lab.add_box(ru - 0.04, ru + 0.04, rv - 0.04, rv + 0.04, Z_1F + 0.01, Z_1F + 2.55, "ADDL_LabBlue")
    for rz in (Z_1F + 0.65, Z_1F + 1.45, Z_1F + 2.25):
        g_lab.add_box(10.44, 13.46, -16.42, -15.56, rz, rz + 0.06, "ADDL_SafetyYellow")
        for cu, cm in ((10.95, "ADDL_EquipWhite"), (11.55, "ADDL_LabBlue"), (12.40, "ADDL_Biohazard"), (13.00, "ADDL_EquipWhite")):
            g_lab.add_box(cu - 0.24, cu + 0.24, -16.32, -15.65, rz + 0.062, rz + 0.50, cm)
    # Enclose North wall of 1F Receiving Dock cleanly across U_E junction (ZERO raw brick visible indoors!)
    g_int.add_box(10.24, U_E - 0.006, -15.42, -15.28, Z_1F, Z_1C - 0.016, "ADDL_EpoxyWall")
    # Complete SE Wing 1F acoustic ceiling grid (Necropsy + Receiving Dock + Cooler!)
    add_ceiling_grid(g_clg, CU1 + INT_T + 0.06, 18.18, I_SE_S + 0.06, I_SE_N - 0.06, Z_1C, step=2.80)
    for lu, lv in ((3.2, -32.0), (7.6, -32.0), (3.2, -26.0), (7.6, -26.0), (3.2, -19.5), (7.6, -19.5), (14.2, -27.5), (14.2, -20.5), (14.6, -34.0)):
        add_ceiling_light(g_clg, f"LT_1F_Nec_{int(lu)}_{int(lv+40)}", lu, lv, Z_1C, power=260.0)

    # ==================================================================
    # FLOOR 2 (Z = 4.50..8.10): MOLECULAR PCR, HISTOLOGY, TOXICOLOGY, OFFICES, LIBRARY & BSL-3!
    # ==================================================================
    _build_corridor_and_restrooms(Z_2F, Z_2C, "2F")

    # 2F West Pavilion: Reference Library & Collaboration Lounge (u = I_WP_N..CU0-INT_T, v = -8.34..8.20)
    g_int.add_box(IW + 0.012, CU0 - INT_T, 8.06, 8.20, Z_2F, Z_2C - 0.016, "ADDL_Drywall")
    # Reading tables, bookshelves & lounge chairs overlooking S. University St.
    for tv in (-4.8, +2.0):
        g_furn.add_box(-16.2, -11.4, tv - 0.75, tv + 0.75, Z_2F + 0.72, Z_2F + 0.77, "ADDL_Walnut")
        for pu in (-15.6, -12.0):
            g_furn.add_cyl(pu, tv, Z_2F + 0.008, Z_2F + 0.72, 0.06, "ADDL_Chrome", 10)
        for cu in (-15.2, -13.8, -12.4):
            add_chair(g_furn, cu, tv - 1.15, Z_2F, "N")
            add_chair(g_furn, cu, tv + 1.15, Z_2F, "S")
    for bu in (-8.2, -5.8):
        g_furn.add_box(bu - 0.28, bu + 0.28, -5.5, 4.5, Z_2F + 0.008, Z_2F + 1.92, "ADDL_Walnut")
    # Stepped 2F West Pavilion acoustic ceiling grids strictly inside drywall boundaries (0 vertices outside footprint!)
    add_ceiling_grid(g_clg, I_WP_S + 0.06, IW - 0.04, V_WP_S + WALL_T + 0.06, V_WP_M - 0.06, Z_2C, step=2.40)
    add_ceiling_grid(g_clg, I_WP_N + 0.06, IW - 0.04, V_WP_M + WALL_T + 0.06, V_WP_N - WALL_T - 0.06, Z_2C, step=2.40)
    for lu, lv in ((-14.0, -4.8), (-14.0, 2.0), (-7.0, -2.0), (-7.0, 4.0)):
        add_ceiling_light(g_clg, f"LT_2F_Lib_{int(lu+20)}_{int(lv+10)}", lu, lv, Z_2C, power=220.0, warm=True)

    # 2F West-North: Molecular Diagnostics / PCR Suite (v = 12.20..24.46) & Staff Break Room (v = 32.74..IN)
    add_lab_bench(g_lab, -13.6, -4.2, 14.5, 15.9, Z_2F, True, True, "N")
    add_lab_bench(g_lab, -13.6, -4.2, 19.5, 20.9, Z_2F, True, True, "S")
    add_biosafety_cabinet(g_lab, g_glass, -12.4, 23.85, Z_2F, Z_2C, "S", width=1.80)
    add_biosafety_cabinet(g_lab, g_glass, -8.4, 23.85, Z_2F, Z_2C, "S", width=1.80)
    for lu, lv in ((-11.0, 15.5), (-6.2, 15.5), (-11.0, 21.5), (-6.2, 21.5)):
        add_ceiling_light(g_clg, f"LT_2F_PCR_{int(lu+20)}_{int(lv)}", lu, lv, Z_2C, power=240.0)
    # Break Room kitchenette
    g_furn.add_box(-13.8, -8.8, 32.82, 33.52, Z_2F + 0.008, Z_2F + 0.90, "ADDL_LabCab")
    g_furn.add_box(-13.8, -8.8, 32.80, 33.54, Z_2F + 0.90, Z_2F + 0.95, "ADDL_LabTop")
    g_furn.add_box(-8.5, -7.4, 32.82, 33.62, Z_2F + 0.008, Z_2F + 2.02, "ADDL_Stainless")
    for tu in (-11.6, -6.2):
        g_furn.add_cyl(tu, 35.3, Z_2F + 0.72, Z_2F + 0.76, 0.65, "ADDL_OakDoor", 16)
        g_furn.add_cyl(tu, 35.3, Z_2F + 0.008, Z_2F + 0.72, 0.05, "ADDL_Chrome", 10)
        add_chair(g_furn, tu - 0.85, 35.3, Z_2F, "E", "ADDL_FabricGold")
        add_chair(g_furn, tu + 0.85, 35.3, Z_2F, "W", "ADDL_FabricGold")
    add_ceiling_light(g_clg, "LT_2F_Break_1", -11.0, 35.0, Z_2C, power=180.0, warm=True)
    add_ceiling_light(g_clg, "LT_2F_Break_2", -5.8, 35.0, Z_2C, power=180.0, warm=True)

    # 2F West-South: 4 Private Pathologist & Diagnostician Offices (v = -32.67..-16.00)
    off_vs = [-32.67, -28.50, -24.34, -20.17, -16.00]
    for oi in range(4):
        if oi > 0:
            g_int.add_box(IW + 0.012, CU0 - INT_T, off_vs[oi] - 0.07, off_vs[oi] + 0.07, Z_2F, Z_2C - 0.016, "ADDL_Drywall")
        add_office_suite(g_furn, g_clg, IW + 0.30, CU0 - INT_T - 0.20, off_vs[oi] + 0.15, off_vs[oi+1] - 0.15, Z_2F, Z_2C, f"2F_Off{oi+1}")

    # 2F East-North: Toxicology (-14.95..-2.0), Clinical Pathology (-1.86..+16.0), Histology (+16.14..+37.16)
    g_int.add_box(CU1 + INT_T, IE - 0.012, -2.00, -1.86, Z_2F, Z_2C - 0.016, "ADDL_Drywall")
    g_int.add_box(CU1 + INT_T, IE - 0.012, 16.00, 16.14, Z_2F, Z_2C - 0.016, "ADDL_Drywall")
    # Toxicology & Analytical Chemistry (fume hoods + LC-MS benches)
    add_lab_bench(g_lab, 2.2, 11.4, -10.8, -9.4, Z_2F, True, True, "N")
    add_lab_bench(g_lab, 2.2, 11.4, -5.6, -4.2, Z_2F, True, True, "S")
    add_biosafety_cabinet(g_lab, g_glass, 4.4, -2.55, Z_2F, Z_2C, "S", width=1.90)
    add_biosafety_cabinet(g_lab, g_glass, 8.8, -2.55, Z_2F, Z_2C, "S", width=1.90)
    for lv in (-10.0, -5.0):
        add_ceiling_light(g_clg, f"LT_2F_Tox_{int(lv+20)}_W", 4.2, lv, Z_2C, power=240.0)
        add_ceiling_light(g_clg, f"LT_2F_Tox_{int(lv+20)}_E", 9.6, lv, Z_2C, power=240.0)
    # Clinical Pathology & Hematology
    add_lab_bench(g_lab, 2.2, 11.4, 2.8, 4.2, Z_2F, True, True, "N")
    add_lab_bench(g_lab, 2.2, 11.4, 10.4, 11.8, Z_2F, True, True, "S")
    for lv in (3.5, 11.0):
        add_ceiling_light(g_clg, f"LT_2F_Clin_{int(lv)}_W", 4.2, lv, Z_2C, power=240.0)
        add_ceiling_light(g_clg, f"LT_2F_Clin_{int(lv)}_E", 9.6, lv, Z_2C, power=240.0)
    # Histology & Histopathology (3 benches + 2 fume hoods + upper wall cabinetry)
    for bv in (20.2, 26.8, 33.2):
        add_lab_bench(g_lab, 2.2, 11.4, bv - 0.70, bv + 0.70, Z_2F, True, True, "N")
    add_biosafety_cabinet(g_lab, g_glass, 4.6, 16.70, Z_2F, Z_2C, "N", width=1.80)
    add_biosafety_cabinet(g_lab, g_glass, 9.0, 16.70, Z_2F, Z_2C, "N", width=1.80)
    for cv in (19.6, 21.8, 28.2, 30.4, 32.6):
        g_lab.add_box(CU1 + INT_T + 0.02, CU1 + INT_T + 0.40, cv - 0.85, cv + 0.85, Z_2F + 1.55, Z_2F + 2.38, "ADDL_LabCab")
        g_glass.add_box(CU1 + INT_T + 0.402, CU1 + INT_T + 0.415, cv - 0.76, cv + 0.76, Z_2F + 1.64, Z_2F + 2.28, "ADDL_Glass")
    for lv in (20.5, 27.0, 33.5):
        add_ceiling_light(g_clg, f"LT_2F_Hist_{int(lv)}_W", 4.2, lv, Z_2C, power=240.0)
        add_ceiling_light(g_clg, f"LT_2F_Hist_{int(lv)}_E", 9.6, lv, Z_2C, power=240.0)

    # 2F SOUTHEAST BSL-3 HIGH-CONTAINMENT SUITE (u = CU1+INT_T..I_SE_E, v = I_SE_S..I_SE_N)!
    # Interlocked Gowning Airlock Vestibule (u = 0.54..4.80, v = -21.0..-15.31)
    g_int.add_wall_openings("U", -21.14, INT_T, CU1 + INT_T, 4.80, Z_2F, Z_2C - 0.016, [(1.8, 3.2, Z_2F, Z_2F + 2.28)], "ADDL_EpoxyWall")
    add_framed_door(g_door, g_glass, "U", -21.14, INT_T, 1.8, 3.2, Z_2F, Z_2F + 2.28, leaf_mat="ADDL_Stainless", vision_lite=True)
    g_int.add_box(4.80, 4.94, -21.14, I_SE_N - 0.012, Z_2F, Z_2C - 0.016, "ADDL_EpoxyWall")
    # Enclose North bio-containment wall of 2F BSL-3 cleanly across U_E junction (ZERO raw brick visible indoors!)
    g_int.add_box(4.94, U_E - 0.006, -15.42, -15.28, Z_2F, Z_2C - 0.016, "ADDL_EpoxyWall")
    # 4 Class II/III Biosafety Cabinets aligned cleanly to solid piers (ZERO cabinets blocking windows OR corridor double door!),
    # plus BSL-3 Island Benches, Detailed Pass-Through Autoclave & Ultra-Low Freezers!
    add_lab_bench(g_lab, 2.8, 11.4, -30.5, -29.1, Z_2F, True, True, "N")
    add_lab_bench(g_lab, 12.6, 17.8, -28.8, -27.4, Z_2F, True, True, "S")
    # 2 Biosafety Cabinets on solid North BSL-3 wall & 2 on solid West wall well south of corridor double door (v=[-25.0..-23.0])!
    for bu in (7.8, 10.6):
        add_biosafety_cabinet(g_lab, g_glass, bu, -15.85, Z_2F, Z_2C, "S", width=1.80)
    for bv in (-28.0, -33.2):
        add_biosafety_cabinet(g_lab, g_glass, 1.10, bv, Z_2F, Z_2C, "E", width=1.80)
    add_ultralow_freezer(g_lab, 18.70, -18.50, Z_2F, "W")
    add_ultralow_freezer(g_lab, 18.70, -20.00, Z_2F, "W")
    # Detailed Pass-Through BSL-3 Steam Autoclave / Sterilizer (chamber door, radial locking wheel, pressure gauges, controller & exhaust)
    g_lab.add_box(5.2, 6.6, -16.8, -15.44, Z_2F + 0.01, Z_2F + 2.08, "ADDL_Stainless")
    g_lab.add_box(5.36, 6.44, -16.84, -16.80, Z_2F + 0.62, Z_2F + 1.56, "ADDL_BronzeAnod")
    g_lab.add_box(5.44, 6.36, -16.87, -16.84, Z_2F + 0.70, Z_2F + 1.48, "ADDL_GalvSteel")
    # Radial locking handwheel & spokes on autoclave chamber door
    g_lab.add_pipe_v(5.90, -16.95, -16.87, Z_2F + 1.09, 0.032, "ADDL_BronzeAnod", 12)
    g_lab.add_pipe_v(5.90, -16.98, -16.95, Z_2F + 1.09, 0.16, "ADDL_BronzeAnod", 16)
    g_lab.add_pipe_v(5.90, -16.995, -16.98, Z_2F + 1.09, 0.11, "ADDL_Chrome", 14)
    # Upper control header w/ glowing cycle display + dual round pressure/temp gauges
    g_lab.add_box(5.32, 6.48, -16.83, -16.80, Z_2F + 1.66, Z_2F + 1.98, "ADDL_LabBlue")
    g_lab.add_box(5.40, 5.96, -16.85, -16.83, Z_2F + 1.72, Z_2F + 1.92, "ADDL_ScreenMap")
    for gu in (6.12, 6.34):
        g_lab.add_pipe_v(gu, -16.85, -16.83, Z_2F + 1.82, 0.065, "ADDL_EquipWhite", 14)
    g_lab.add_cyl(5.90, -16.10, Z_2F + 2.082, Z_2C - 0.01, 0.12, "ADDL_GalvSteel", 14)
    add_ceiling_grid(g_clg, CU1 + INT_T + 0.06, I_SE_E - 0.06, I_SE_S + 0.06, I_SE_N - 0.06, Z_2C, step=2.80)
    for lu, lv in ((3.2, -32.0), (8.6, -32.0), (15.2, -32.0), (3.2, -25.0), (8.6, -25.0), (15.2, -22.0), (2.6, -18.2)):
        add_ceiling_light(g_clg, f"LT_2F_BSL3_{int(lu)}_{int(lv+40)}", lu, lv, Z_2C, power=250.0)

    # ==================================================================
    # FLOOR 3 (Z = 8.50..12.10): BOARDROOM, DIGITAL PATHOLOGY, ELECTRON MICROSCOPY, SURVEILLANCE, ADMIN!
    # ==================================================================
    _build_corridor_and_restrooms(Z_3F, Z_3C, "3F")

    # 3F West-Center Main Boardroom & Seminar Conference Room (u = IW..CU0-INT_T, v = -8.86..8.06)
    g_int.add_box(IW + 0.012, CU0 - INT_T, 8.06, 8.20, Z_3F, Z_3C - 0.016, "ADDL_Drywall")
    # Large Walnut Executive Conference Table (u = -10.8..-6.4, v = -5.2..+3.8) w/ power grommets, laptops & 14 Ergonomic Chairs!
    g_furn.add_box(-10.8, -6.4, -5.2, 3.8, Z_3F + 0.72, Z_3F + 0.77, "ADDL_Walnut")
    for pv in (-3.6, -0.7, 2.2):
        g_furn.add_box(-9.5, -7.7, pv - 0.34, pv + 0.34, Z_3F + 0.008, Z_3F + 0.050, "ADDL_Chrome")
        g_furn.add_box(-9.4, -7.8, pv - 0.28, pv + 0.28, Z_3F + 0.050, Z_3F + 0.720, "ADDL_BronzeAnod")
        g_furn.add_box(-8.95, -8.25, pv - 0.16, pv + 0.16, Z_3F + 0.771, Z_3F + 0.782, "ADDL_BrushedAlum")
    # Conference speakerphone + open laptops on boardroom table
    g_furn.add_cyl(-8.60, -0.70, Z_3F + 0.782, Z_3F + 0.825, 0.14, "ADDL_BronzeAnod", 12)
    for lu, lv, ang in ((-10.1, -3.0, 12.0), (-10.1, 0.8, -8.0), (-7.1, -1.8, 175.0)):
        g_furn.add_box_rot_z(lu, lv, 0.34, 0.24, Z_3F + 0.772, Z_3F + 0.786, ang, "ADDL_BrushedAlum")
        g_furn.add_box_rot_z(lu + (0.12 if lu < -8.6 else -0.12), lv, 0.014, 0.24, Z_3F + 0.786, Z_3F + 0.99, ang, "ADDL_BronzeAnod")
    for cv in (-4.4, -3.1, -1.8, -0.5, 0.8, 2.1, 3.2):
        add_chair(g_furn, -11.42, cv, Z_3F, "E", "ADDL_FabricNavy")
        add_chair(g_furn, -5.78, cv, Z_3F, "W", "ADDL_FabricNavy")
    # 85" Presentation Screen & Walnut Credenza w/ brushed handles along North Wall (v = 7.95)
    g_furn.add_box(-11.2, -6.0, 7.30, 8.02, Z_3F + 0.008, Z_3F + 0.82, "ADDL_Walnut")
    for du in (-10.6, -9.3, -8.0, -6.7):
        g_furn.add_box(du - 0.56, du + 0.56, 7.285, 7.30, Z_3F + 0.08, Z_3F + 0.76, "ADDL_OakDoor")
        g_furn.add_box(du - 0.08, du + 0.08, 7.265, 7.285, Z_3F + 0.64, Z_3F + 0.67, "ADDL_Chrome")
    g_furn.add_box(-10.4, -6.8, 7.98, 8.05, Z_3F + 1.25, Z_3F + 2.55, "ADDL_BronzeAnod")
    g_furn.add_quad_uv_mapped((-6.86, 7.970, Z_3F + 1.31), (-10.34, 7.970, Z_3F + 1.31),
                              (-10.34, 7.970, Z_3F + 2.49), (-6.86, 7.970, Z_3F + 2.49), "ADDL_ScreenMap")
    # Framed Dry-Erase Whiteboard centered strictly on solid South partition wall (u=[-13.20..-8.80] inside wall [-14.83..-7.40]!)
    g_furn.add_box(-13.25, -8.75, -8.990, -8.960, Z_3F + 1.12, Z_3F + 2.38, "ADDL_BrushedAlum")
    g_furn.add_box(-13.19, -8.81, -8.960, -8.942, Z_3F + 1.18, Z_3F + 2.32, "ADDL_Whiteboard")
    # Protruding aluminum marker tray + dry-erase markers & eraser
    g_furn.add_box(-12.60, -9.40, -8.960, -8.875, Z_3F + 1.10, Z_3F + 1.135, "ADDL_BrushedAlum")
    for m_u, m_mat in ((-11.80, "ADDL_PipeBlue"), (-11.55, "ADDL_PipeRed"), (-11.30, "ADDL_PipeGreen")):
        g_furn.add_pipe_u(m_u - 0.06, m_u + 0.06, -8.91, Z_3F + 1.148, 0.010, m_mat, 10)
    g_furn.add_box(-10.85, -10.70, -8.94, -8.89, Z_3F + 1.138, Z_3F + 1.178, "ADDL_BronzeAnod")
    for lu, lv in ((-11.2, -4.0), (-6.2, -4.0), (-11.2, 2.2), (-6.2, 2.2)):
        add_ceiling_light(g_clg, f"LT_3F_Conf_{int(lu+20)}_{int(lv+10)}", lu, lv, Z_3C, power=240.0, warm=True)

    # 3F West-North: Digital Pathology & Whole-Slide Imaging Suite (v = 12.20..24.46)
    for bv in (15.2, 20.6):
        g_furn.add_box(-13.4, -4.4, bv - 0.65, bv + 0.65, Z_3F + 0.72, Z_3F + 0.76, "ADDL_LabTop")
        for pu in (-13.0, -8.9, -4.8):
            g_furn.add_box(pu - 0.05, pu + 0.05, bv - 0.55, bv + 0.55, Z_3F + 0.008, Z_3F + 0.72, "ADDL_GalvSteel")
        for mu in (-12.0, -9.2, -6.4):
            # Solid monitor stand base + stem + keyboard (ZERO floating monitors!)
            g_furn.add_box(mu - 0.14, mu + 0.14, bv - 0.08, bv + 0.08, Z_3F + 0.762, Z_3F + 0.782, "ADDL_BronzeAnod")
            g_furn.add_cyl(mu, bv, Z_3F + 0.782, Z_3F + 0.90, 0.022, "ADDL_Chrome", 8)
            g_furn.add_box(mu - 0.22, mu + 0.22, bv - 0.42, bv - 0.26, Z_3F + 0.762, Z_3F + 0.778, "ADDL_BronzeAnod")
            g_furn.add_box(mu - 0.34, mu + 0.34, bv - 0.04, bv + 0.04, Z_3F + 0.88, Z_3F + 1.28, "ADDL_BronzeAnod")
            g_furn.add_quad_uv_mapped((mu - 0.31, bv - 0.050, Z_3F + 0.90), (mu + 0.31, bv - 0.050, Z_3F + 0.90),
                                      (mu + 0.31, bv - 0.050, Z_3F + 1.26), (mu - 0.31, bv - 0.050, Z_3F + 1.26), "ADDL_ScreenSlide")
            add_chair(g_furn, mu, bv - 1.05, Z_3F, "N", "ADDL_FabricChar")
    # Detailed Whole-Slide High-Throughput Digital Pathology Scanners along North wall (recessed loading bay, touchscreen bezel, slide tray!)
    for su in (-11.8, -8.8, -5.8):
        g_lab.add_box(su - 0.56, su + 0.56, 23.62, 24.38, Z_3F + 0.008, Z_3F + 0.72, "ADDL_LabCab")
        g_lab.add_box(su - 0.56, su + 0.56, 23.60, 24.38, Z_3F + 0.72, Z_3F + 1.44, "ADDL_EquipWhite")
        # Recessed dark-bronze optical cassette loading bay & stainless pull tray
        g_lab.add_box(su - 0.44, su + 0.08, 23.56, 23.60, Z_3F + 0.80, Z_3F + 1.32, "ADDL_BronzeAnod")
        g_lab.add_box(su - 0.38, su + 0.02, 23.54, 23.56, Z_3F + 0.86, Z_3F + 1.04, "ADDL_Stainless")
        g_lab.add_box(su - 0.24, su - 0.10, 23.515, 23.54, Z_3F + 0.93, Z_3F + 0.97, "ADDL_Chrome")
        # Glowing integrated scan-status touchscreen bezel on right side of scanner
        g_lab.add_box(su + 0.14, su + 0.48, 23.575, 23.60, Z_3F + 0.92, Z_3F + 1.30, "ADDL_LabBlue")
        g_lab.add_quad_uv_mapped((su + 0.17, 23.568, Z_3F + 0.96), (su + 0.45, 23.568, Z_3F + 0.96),
                                 (su + 0.45, 23.568, Z_3F + 1.26), (su + 0.17, 23.568, Z_3F + 1.26), "ADDL_ScreenSlide")
        # Status LED indicator strip
        g_lab.add_box(su - 0.44, su + 0.48, 23.58, 23.60, Z_3F + 1.36, Z_3F + 1.40, "ADDL_PipeGreen")
    for lu, lv in ((-11.0, 15.5), (-6.2, 15.5), (-11.0, 21.0), (-6.2, 21.0)):
        add_ceiling_light(g_clg, f"LT_3F_DigPath_{int(lu+20)}_{int(lv)}", lu, lv, Z_3C, power=220.0)

    # 3F Director's Administrative Suite (v = 32.74..IN) & 4 Faculty Offices (v = -32.67..-16.00)
    add_office_suite(g_furn, g_clg, IW + 0.40, -6.20, 33.10, IN - 0.40, Z_3F, Z_3C, "3F_Director")
    add_sofa(g_furn, -4.60, 35.00, Z_3F, 1.90, "W", "ADDL_FabricNavy")
    for oi in range(4):
        if oi > 0:
            g_int.add_box(IW + 0.012, CU0 - INT_T, off_vs[oi] - 0.07, off_vs[oi] + 0.07, Z_3F, Z_3C - 0.016, "ADDL_Drywall")
        add_office_suite(g_furn, g_clg, IW + 0.30, CU0 - INT_T - 0.20, off_vs[oi] + 0.15, off_vs[oi+1] - 0.15, Z_3F, Z_3C, f"3F_Off{oi+1}")

    # 3F East Wing: Teaching Microscopy (-32.67..-16.0), QA/IT Server (-15.86..+2.0), Surveillance Ops (+2.14..+20.0), Electron Microscopy (+20.14..IN)
    for pv in (-16.00, 2.00, 20.00):
        g_int.add_box(CU1 + INT_T, IE - 0.012, pv - 0.07, pv + 0.07, Z_3F, Z_3C - 0.016, "ADDL_Drywall")
    # Teaching Multi-Head Microscopy Lab
    add_lab_bench(g_lab, 2.4, 11.2, -28.0, -26.4, Z_3F, False, True, "N")
    add_lab_bench(g_lab, 2.4, 11.2, -22.2, -20.6, Z_3F, False, True, "S")
    for lv in (-27.0, -21.5):
        add_ceiling_light(g_clg, f"LT_3F_Teach_{int(lv+40)}_W", 4.4, lv, Z_3C, power=230.0)
        add_ceiling_light(g_clg, f"LT_3F_Teach_{int(lv+40)}_E", 9.6, lv, Z_3C, power=230.0)
    # QA, Slide Archive & IT Server Room
    for rv in (-12.5, -8.5, -4.5):
        g_lab.add_box(2.0, 5.8, rv - 0.45, rv + 0.45, Z_3F + 0.008, Z_3F + 2.15, "ADDL_BronzeAnod")
        g_lab.add_box(7.8, 11.4, rv - 0.40, rv + 0.40, Z_3F + 0.008, Z_3F + 1.85, "ADDL_LabCab")
    for lv in (-11.0, -4.5):
        add_ceiling_light(g_clg, f"LT_3F_IT_{int(lv+20)}_W", 4.2, lv, Z_3C, power=200.0)
        add_ceiling_light(g_clg, f"LT_3F_IT_{int(lv+20)}_E", 9.6, lv, Z_3C, power=200.0)
    # Epidemiology & Disease Surveillance Ops Center (with solid table legs & monitor stands!)
    for bv in (7.5, 13.5):
        g_furn.add_box(2.4, 11.0, bv - 0.70, bv + 0.70, Z_3F + 0.72, Z_3F + 0.76, "ADDL_Walnut")
        for pu in (2.8, 6.7, 10.6):
            g_furn.add_box(pu - 0.05, pu + 0.05, bv - 0.55, bv + 0.55, Z_3F + 0.008, Z_3F + 0.72, "ADDL_GalvSteel")
        for mu in (4.2, 6.8, 9.4):
            g_furn.add_box(mu - 0.12, mu + 0.12, bv - 0.08, bv + 0.08, Z_3F + 0.762, Z_3F + 0.782, "ADDL_BronzeAnod")
            g_furn.add_cyl(mu, bv, Z_3F + 0.782, Z_3F + 0.88, 0.022, "ADDL_Chrome", 8)
            g_furn.add_box(mu - 0.30, mu + 0.30, bv - 0.04, bv + 0.04, Z_3F + 0.88, Z_3F + 1.24, "ADDL_BronzeAnod")
            add_chair(g_furn, mu, bv - 1.05, Z_3F, "N")
            add_chair(g_furn, mu, bv + 1.05, Z_3F, "S")
    # Giant Statewide Surveillance Map Display Wall on North Wall (v = 19.86)
    g_furn.add_box(3.4, 10.0, 19.82, 19.90, Z_3F + 1.20, Z_3F + 2.75, "ADDL_BronzeAnod")
    g_furn.add_quad_uv_mapped((9.90, 19.810, Z_3F + 1.28), (3.50, 19.810, Z_3F + 1.28),
                              (3.50, 19.810, Z_3F + 2.67), (9.90, 19.810, Z_3F + 2.67), "ADDL_ScreenMap")
    for lv in (7.5, 14.0):
        add_ceiling_light(g_clg, f"LT_3F_Ops_{int(lv)}_W", 4.2, lv, Z_3C, power=220.0)
        add_ceiling_light(g_clg, f"LT_3F_Ops_{int(lv)}_E", 9.6, lv, Z_3C, power=220.0)
    # Electron Microscopy (TEM/SEM) Suite (v = 20.14..IN)
    # Sculpted TEM column & anti-vibration console
    g_lab.add_box(5.4, 8.6, 27.6, 30.8, Z_3F + 0.008, Z_3F + 0.82, "ADDL_EquipWhite")
    g_lab.add_cyl(7.0, 29.2, Z_3F + 0.82, Z_3F + 2.72, 0.24, "ADDL_Stainless", 20)
    g_lab.add_cyl(7.0, 29.2, Z_3F + 1.50, Z_3F + 1.90, 0.34, "ADDL_BronzeAnod", 20)
    add_lab_bench(g_lab, 2.2, 11.4, 22.8, 24.0, Z_3F, False, True, "N")
    add_lab_bench(g_lab, 2.2, 11.4, 34.4, 35.6, Z_3F, False, False, "S")
    for lv in (24.0, 29.5, 34.5):
        add_ceiling_light(g_clg, f"LT_3F_EM_{int(lv)}_W", 4.2, lv, Z_3C, power=220.0)
        add_ceiling_light(g_clg, f"LT_3F_EM_{int(lv)}_E", 9.6, lv, Z_3C, power=220.0)

    # ==================================================================
    # LEVEL 4: ROOFTOP MECHANICAL & HEPA FILTRATION PENTHOUSE INTERIOR (Z = 12.80..15.65)
    # ==================================================================
    # Dual Custom Air Handling Units (AHU-1 West & AHU-2 East) on concrete inertia pads w/ access doors, gauges & flanged ducts!
    for au0, au1 in ((-8.2, -3.4), (2.2, 7.0)):
        g_mech.add_box(au0 - 0.10, au1 + 0.10, -13.6, 4.6, Z_PH_FLR + 0.006, Z_PH_FLR + 0.14, "ADDL_Concrete")
        g_mech.add_box(au0, au1, -13.5, 4.5, Z_PH_FLR + 0.14, Z_PH_FLR + 2.15, "ADDL_PenthouseMet")
        aisle_u = au1 if au0 < 0 else au0
        sgn = +1 if au0 < 0 else -1
        for dv in (-10.5, -6.0, -1.5, 2.2):
            g_mech.add_box(min(aisle_u, aisle_u + sgn*0.03), max(aisle_u, aisle_u + sgn*0.03), dv - 0.55, dv + 0.55, Z_PH_FLR + 0.28, Z_PH_FLR + 1.88, "ADDL_GalvSteel")
            g_mech.add_box(min(aisle_u + sgn*0.03, aisle_u + sgn*0.06), max(aisle_u + sgn*0.03, aisle_u + sgn*0.06), dv + 0.34, dv + 0.42, Z_PH_FLR + 0.96, Z_PH_FLR + 1.24, "ADDL_BronzeAnod")
        # Digital DDC control panel box on aisle face of each AHU
        g_mech.add_box(min(aisle_u, aisle_u + sgn*0.18), max(aisle_u, aisle_u + sgn*0.18), -3.8, -3.0, Z_PH_FLR + 1.15, Z_PH_FLR + 1.75, "ADDL_LabCab")
        g_mech.add_box(min(aisle_u + sgn*0.18, aisle_u + sgn*0.195), max(aisle_u + sgn*0.18, aisle_u + sgn*0.195), -3.65, -3.15, Z_PH_FLR + 1.42, Z_PH_FLR + 1.66, "ADDL_ScreenMap")
        um = 0.5 * (au0 + au1)
        g_mech.add_box(um - 0.70, um + 0.70, -10.0, 12.0, Z_PH_FLR + 2.16, Z_PH_CLG - 0.06, "ADDL_GalvSteel")
        for fv in (-8.0, -3.0, 2.0, 7.0):
            g_mech.add_box(um - 0.75, um + 0.75, fv - 0.03, fv + 0.03, Z_PH_FLR + 2.15, Z_PH_CLG - 0.04, "ADDL_BronzeAnod")
    # Galvanized Maintenance Catwalk & Safety-Yellow Handrail along East AHU Service Aisle!
    g_mech.add_box(1.10, 2.05, -12.5, 4.0, Z_PH_FLR + 0.01, Z_PH_FLR + 0.16, "ADDL_GalvSteel")
    g_mech.add_pipe_v(1.16, -12.4, 3.9, Z_PH_FLR + 1.12, 0.024, "ADDL_SafetyYellow", 10)
    g_mech.add_pipe_v(1.16, -12.4, 3.9, Z_PH_FLR + 0.64, 0.020, "ADDL_SafetyYellow", 10)
    for pv in (-12.2, -9.0, -5.8, -2.6, 0.6, 3.8):
        g_mech.add_cyl(1.16, pv, Z_PH_FLR + 0.16, Z_PH_FLR + 1.12, 0.024, "ADDL_SafetyYellow", 8)
    # Bag-In / Bag-Out (BIBO) Stainless HEPA Filtration Banks (v = 8.0..18.5) w/ inspection hatches!
    for hu0, hu1 in ((-8.0, -3.6), (2.4, 6.8)):
        g_mech.add_box(hu0, hu1, 8.2, 18.2, Z_PH_FLR + 0.01, Z_PH_FLR + 2.00, "ADDL_Stainless")
        g_mech.add_box(hu0 + 0.30, hu1 - 0.30, 8.2, 18.2, Z_PH_FLR + 2.00, Z_PH_FLR + 2.40, "ADDL_GalvSteel")
        for dv in (10.2, 13.2, 16.2):
            g_mech.add_box(hu0 - 0.025, hu1 + 0.025, dv - 0.55, dv + 0.55, Z_PH_FLR + 0.45, Z_PH_FLR + 1.65, "ADDL_BronzeAnod")
    # Chilled-Water & Heating Pump Skid + Properly Supported Color-Coded Piping Headers w/ Ceiling Trapeze Hangers!
    g_mech.add_box(-2.2, 1.0, -16.2, -13.2, Z_PH_FLR + 0.01, Z_PH_FLR + 0.28, "ADDL_Concrete")
    for pu in (-1.5, -0.6, 0.3):
        g_mech.add_cyl(pu, -14.7, Z_PH_FLR + 0.28, Z_PH_FLR + 1.08, 0.24, "ADDL_PipeBlue", 14)
    z_pipe = Z_PH_FLR + 2.38
    g_mech.add_pipe_v(-1.8, -14.7, 18.0, z_pipe, 0.085, "ADDL_PipeBlue", 24, smooth=True)
    g_mech.add_pipe_v(-1.1, -14.7, 18.0, z_pipe, 0.085, "ADDL_PipeRed", 24, smooth=True)
    g_mech.add_pipe_v(-0.4, -14.7, 18.0, z_pipe, 0.075, "ADDL_PipeGreen", 24, smooth=True)
    # Bolted steel pipe flange rings every 4.5 m along smooth-shaded mechanical headers!
    for fv in (-11.0, -6.5, -2.0, 2.5, 7.0, 11.5, 16.0):
        for pu, pr in ((-1.8, 0.115), (-1.1, 0.115), (-0.4, 0.105)):
            g_mech.add_pipe_v(pu, fv - 0.032, fv + 0.032, z_pipe, pr, "ADDL_BronzeAnod", 20, smooth=True)
    # Vertical risers connecting pipes cleanly down to pump skid (South) and floor manifold (North) — ZERO floating ends!
    for pu, pm in ((-1.8, "ADDL_PipeBlue"), (-1.1, "ADDL_PipeRed"), (-0.4, "ADDL_PipeGreen")):
        g_mech.add_cyl(pu, -14.7, Z_PH_FLR + 1.08, z_pipe, 0.08, pm, 20)
        g_mech.add_cyl(pu, 18.0, Z_PH_FLR + 0.01, z_pipe, 0.08, pm, 20)
    # Steel clevis trapeze hangers bolted cleanly to penthouse ceiling every 4.5 m!
    for hv in (-11.0, -6.5, -2.0, 2.5, 7.0, 11.5, 16.0):
        g_mech.add_box(-2.10, -0.10, hv - 0.04, hv + 0.04, z_pipe - 0.14, z_pipe - 0.09, "ADDL_BronzeAnod")
        g_mech.add_cyl(-2.02, hv, z_pipe - 0.09, Z_PH_CLG - 0.01, 0.018, "ADDL_GalvSteel", 8)
        g_mech.add_cyl(-0.18, hv, z_pipe - 0.09, Z_PH_CLG - 0.01, 0.018, "ADDL_GalvSteel", 8)
    # Electrical MCC Switchgear Panels along South Wall
    g_mech.add_box(-7.5, -3.2, -17.5, -16.7, Z_PH_FLR + 0.01, Z_PH_FLR + 2.15, "ADDL_LabCab")
    g_mech.add_box(2.5, 6.8, -17.5, -16.7, Z_PH_FLR + 0.01, Z_PH_FLR + 2.15, "ADDL_LabCab")
    # Industrial LED strip lights along penthouse central aisle
    for lv in (-12.0, -4.0, 4.0, 12.0, 20.0):
        add_ceiling_light(g_clg, f"LT_4F_Mech_{int(lv+20)}", 0.85, lv, Z_PH_CLG, power=240.0, size=(0.45, 1.40))

# ==============================================================================
# 9. SCENE ASSEMBLY, NATIVE INVISIBLE CYCLES LIGHTS & SAVE
# ==============================================================================
def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)
    scene.name = SCENE_NAME

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = 0.0

    # Ensure ONLY Asset_animal_disease_diagnostic_laboratory exists in bpy.data.collections!
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    build_materials()
    LIGHTS_SPEC.clear()

    g_shell = MeshGroup("ADDL_ExteriorShell")
    g_trim  = MeshGroup("ADDL_TrimLimestone")
    g_roof  = MeshGroup("ADDL_RoofsPenthouse")
    g_glass = MeshGroup("ADDL_Glazing")
    g_door  = MeshGroup("ADDL_DoorsFrames")
    g_sign  = MeshGroup("ADDL_Signage")
    g_int   = MeshGroup("ADDL_InteriorStructure")
    g_clg   = MeshGroup("ADDL_CeilingsLights")
    g_lab   = MeshGroup("ADDL_LabEquipment")
    g_furn  = MeshGroup("ADDL_FurnitureFixtures")
    # Low visitor counter fittings and conference writing pads.
    for y in (-0.45, 3.36):
        g_furn.add_box(-8.18, -7.82, y-.24, y+.24, 1.53, 1.555, "ADDL_Walnut")
        g_furn.add_box(-8.12, -7.86, y-.16, y+.16, 1.555, 1.573, "ADDL_Drywall")
    for k in range(6):
        y = -4.04 + k*1.365
        for x in (-10.16, -7.02):
            g_furn.add_box(x-.28,x+.28,y-.23,y+.23,9.27,9.282,"ADDL_BronzeAnod")
            g_furn.add_box(x-.16,x+.16,y-.11,y+.11,9.282,9.292,"ADDL_Drywall")
            g_furn.add_box(x-.1,x+.1,y+.14,y+.153,9.282,9.295,"ADDL_BrushedAlum")

    g_mech  = MeshGroup("ADDL_MechanicalHVAC")

    build_exterior(g_shell, g_trim, g_roof, g_glass, g_door, g_sign)
    build_interior(g_int, g_door, g_glass, g_clg, g_lab, g_furn, g_mech, g_sign)

    objs = []
    for grp in (g_shell, g_trim, g_roof, g_glass, g_door, g_sign, g_int, g_clg, g_lab, g_furn, g_mech):
        objs.append(grp.finalize(coll, root))

    # Instantiate 100% Native Invisible Cycles AREA Lights paired strictly beneath physical fixtures
    for name, (lu, lv, lz), (sx, sy), power, col in LIGHTS_SPEC:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = power
        ldata.color = col
        ldata.spread = math.radians(150.0)
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = uv_to_local(lu, lv, lz)
        lobj.rotation_euler = (0.0, 0.0, THETA)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        coll.objects.link(lobj)
        lobj.parent = root

    # Purge any leftover unused datablocks (including temporary font curves/fonts)
    for db in (bpy.data.curves, bpy.data.fonts, bpy.data.cameras, bpy.data.meshes):
        for blk in list(db):
            if blk.users == 0:
                db.remove(blk)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(objs)} meshes: {tot_v} verts / {tot_f} faces, "
          f"{len(LIGHTS_SPEC)} native lights, 1 root empty, collections={[c.name for c in bpy.data.collections]})", flush=True)

if __name__ == "__main__":
    build_all()
