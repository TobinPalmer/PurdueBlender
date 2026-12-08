"""
Second-Pass Architectural Builder: Rank 101 — McDonald's (605 W. Stadium Ave, West Lafayette, IN)
Asset ID: massing_mcdonald_s_ab77b70
Exact Footprint: 16-vertex OSM way 256640455 (511.54 m2), campus world coordinates, identity transform.
Heights: Verified against Indiana 2018 3DEP LiDAR NDHM (in2018_30001885_12_ndhm.tif):
  - Main interior ceiling: 3.45 m; white TPO roof deck: 3.75 m
  - Perimeter silver corrugated parapet fascia: 5.55 m
  - NE central buff-limestone Golden Arches entry tower: 5.95 m
  - SE storefront curved floating McDonald's Gold eyebrow arch: 6.65 m
  - NW drive-thru freezer/utility corral: 3.65 m; twin curved yellow drive-thru order canopies: 3.85 m
Complete walkable 100%-native-lit interior matching real store photos (real_int_01 & real_int_02).
"""
from __future__ import annotations
import os
import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

# ==============================================================================
# 1. EXACT COORDINATE FRAME, MEASURED LIDAR DATUMS & CONSTANTS
# ==============================================================================
ASSET_ID   = "massing_mcdonald_s_ab77b70"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME  = f"Asset_{ASSET_ID}"
ROOT_NAME  = f"AssetRoot_{ASSET_ID}"
OUT_BLEND  = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Exact local orthogonal frame from 16-vertex OSM way 256640455:
# Origin = v02 (SW/South corner), +U = NE (+37.899494 deg), +V = NW (+127.899494 deg)
OX, OY  = 45.221014, 390.860800
THETA_U = math.radians(37.899494)
COS_U, SIN_U = math.cos(THETA_U), math.sin(THETA_U)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    # +U = (cos, sin), +V = (-sin, cos)
    return Vector((OX + u * COS_U - v * SIN_U, OY + u * SIN_U + v * COS_U, z))

# Measured 2018 3DEP LiDAR vertical datums (meters above grade Z = 0.00)
Z_BASE      = 0.00
Z_FLR       = 0.08   # Interior finished slab top
Z_CLG       = 3.45   # Main dining/kitchen 2x2 ACT ceiling
Z_SOFFIT    = 2.98   # Dropped white soffit over front counter & curved banquette
Z_ROOF_DECK = 3.75   # White TPO flat roof deck (LiDAR 3.7-3.8 m)
Z_FASCIA_B  = 4.62   # Bottom of light-gray corrugated horizontal metal fascia
Z_PARAPET   = 5.55   # Main perimeter parapet top (LiDAR 5.5-5.7 m)
Z_TOWER_NE  = 5.95   # NE central buff-limestone Golden Arches entry tower (LiDAR 5.8-6.0 m)
Z_TOWER_NW  = 5.75   # SW/NW buff corner Golden Arches tower (sv_10)
Z_EYEBROW_B = 5.98   # SE curved floating yellow eyebrow arch spring
Z_EYEBROW_T = 6.65   # SE curved floating yellow eyebrow arch apex (LiDAR 6.0-6.7 m)
Z_CORRAL    = 3.65   # NW stepped brick walk-in freezer / utility corral (LiDAR 3.5-3.8 m)

WALL_T = 0.32        # Exterior insulated masonry wall thickness
INT_T  = 0.14        # Interior partition wall thickness

# ==============================================================================
# 2. SELF-CONTAINED PACKED HIGH-RES RGBA GRAPHICS (Loaded & Packed into .blend!)
# ==============================================================================
def build_packed_graphics() -> dict[str, bpy.types.Image]:
    tex_dir = os.path.join("audit", ASSET_ID, "second_pass", "textures")
    names = [
        "MCD_MenuBoard_Tex",
        "MCD_DriveThruMenu_Tex",
        "MCD_KioskUI_Tex",
        "MCD_PickupScreen_Tex",
        "MCD_DiningTV_Tex",
        "MCD_RestroomSign_Tex",
        "MCD_KVSOrder_Tex",
        "MCD_ClearanceSign_Tex",
        "MCD_WetFloor_Tex",
        "MCD_ScheduleBoard_Tex",
    ]
    imgs = {}
    for nm in names:
        fp = os.path.abspath(os.path.join(tex_dir, f"{nm}.png"))
        bimg = bpy.data.images.load(fp, check_existing=False)
        bimg.name = nm
        bimg.pack()
        imgs[nm] = bimg
    return imgs

# ==============================================================================
# 3. PORTABLE PROCEDURAL PBR MATERIALS (NEUTRAL PHYSICAL DAYLIGHT CALIBRATED)
# ==============================================================================
MATS: dict[str, bpy.types.Material] = {}

def _new_mat(name: str):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m, nt, bsdf, out

def build_materials(packed_imgs: dict[str, bpy.types.Image]):
    def add_simple(name, col, rough=0.65, metal=0.0, spec=0.35, emit_col=None, emit_str=0.0):
        m, nt, bsdf, _ = _new_mat(name)
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        if emit_col is not None and emit_str > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*emit_col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_str
        return m

    def add_masonry_brick(name, c1, c2, mortar, scale=4.2, bw=0.42, bh=0.14, rough=0.88, bump_str=0.34, spec=0.14):
        """Triplanar-safe 3D running-bond split-face masonry with macro weathering (zero moire!)."""
        m, nt, bsdf, _ = _new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        # Blend XY + Z cleanly so vertical walls along ANY compass bearing show crisp horizontal courses!
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
        nt.links.new(sep.outputs["X"], add_xy.inputs[0])
        nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
        nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
        nt.links.new(sep.outputs["Y"], comb.inputs["Z"])

        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.5
        brk.inputs["Color1"].default_value = (*c1, 1.0)
        brk.inputs["Color2"].default_value = (*c2, 1.0)
        brk.inputs["Mortar"].default_value = (*mortar, 1.0)
        brk.inputs["Scale"].default_value = scale
        brk.inputs["Mortar Size"].default_value = 0.018
        brk.inputs["Mortar Smooth"].default_value = 0.25
        brk.inputs["Bias"].default_value = 0.0
        brk.inputs["Brick Width"].default_value = bw
        brk.inputs["Row Height"].default_value = bh
        nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])

        # Macro Perlin weathering + split-face grain
        n_mac = nt.nodes.new("ShaderNodeTexNoise")
        n_mac.inputs["Scale"].default_value = 0.45
        n_mac.inputs["Detail"].default_value = 4.0
        nt.links.new(tc.outputs["Object"], n_mac.inputs["Vector"])
        mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = "RGBA"; mix_w.blend_type = "MULTIPLY"
        mix_w.inputs["Factor"].default_value = 0.24
        nt.links.new(brk.outputs["Color"], mix_w.inputs["A"])
        nt.links.new(n_mac.outputs["Color"], mix_w.inputs["B"])

        n_gr = nt.nodes.new("ShaderNodeTexNoise")
        n_gr.inputs["Scale"].default_value = 42.0
        n_gr.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], n_gr.inputs["Vector"])
        m_b = nt.nodes.new("ShaderNodeMath"); m_b.operation = "MULTIPLY_ADD"
        m_b.inputs[1].default_value = 0.35
        nt.links.new(n_gr.outputs["Fac"], m_b.inputs[0])
        nt.links.new(brk.outputs["Fac"], m_b.inputs[2])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.012
        nt.links.new(m_b.outputs["Value"], bump.inputs["Height"])

        nt.links.new(mix_w.outputs["Result"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    # Exterior Masonry & Cladding (calibrated for AgX exposure=0.0, MULTIPLE_SCATTERING sky bg=0.16!)
    # Deep rich dark espresso-brown split-face brick (sv_01, sv_03, sv_05)
    add_masonry_brick("MCD_BrickEspresso", (0.022, 0.015, 0.012), (0.036, 0.025, 0.020), (0.014, 0.011, 0.009),
                      scale=3.8, bw=0.45, bh=0.18, rough=0.89, bump_str=0.38, spec=0.13)
    # Warm light-buff / pale-limestone split-face CMU (NE Entry Tower, SE Eyebrow Bay, SW Striped Drive-Thru Bay!)
    add_masonry_brick("MCD_StoneBuff", (0.28, 0.24, 0.18), (0.36, 0.31, 0.24), (0.19, 0.16, 0.13),
                      scale=3.4, bw=0.52, bh=0.22, rough=0.86, bump_str=0.32, spec=0.16)
    # Light-gray horizontal corrugated parapet metal fascia (calibrated so sunlit side stays crisp silver-gray!)
    m, nt, bsdf, _ = _new_mat("MCD_SilverCorrugated")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 18.0
    wv.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = "RGBA"
    mix_c.inputs["A"].default_value = (0.19, 0.21, 0.22, 1.0)
    mix_c.inputs["B"].default_value = (0.28, 0.30, 0.32, 1.0)
    nt.links.new(wv.outputs["Fac"], mix_c.inputs["Factor"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.010
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.52
    bsdf.inputs["Roughness"].default_value = 0.38
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    add_simple("MCD_SilverMetal",  (0.32, 0.34, 0.36), rough=0.32, metal=0.68, spec=0.50)
    add_simple("MCD_BronzeFrame",  (0.016, 0.017, 0.020), rough=0.30, metal=0.68, spec=0.45)
    add_simple("MCD_DarkSteel",    (0.042, 0.045, 0.049), rough=0.38, metal=0.55, spec=0.40)
    add_simple("MCD_WhiteSteel",   (0.68, 0.68, 0.67), rough=0.36, metal=0.15, spec=0.35)
    # Rich saturated iconic McDonald's Golden Yellow calibrated for sunlit neutral AgX daylight (bg=0.16, zero pastel washout!)
    add_simple("MCD_GoldArch",     (0.52, 0.22, 0.0005), rough=0.26, metal=0.04, spec=0.38, emit_col=(0.82, 0.36, 0.0005), emit_str=0.35)
    add_simple("MCD_YellowAwning", (0.44, 0.18, 0.0005), rough=0.36, metal=0.04, spec=0.30)
    add_simple("MCD_YellowCurb",   (0.38, 0.15, 0.0005), rough=0.80, metal=0.0, spec=0.14)
    add_simple("MCD_RedAccent",    (0.46, 0.025, 0.020), rough=0.34, metal=0.08, spec=0.42)
    add_simple("MCD_BlueDonate",   (0.045, 0.16, 0.44), rough=0.40, metal=0.0, spec=0.35)
    add_simple("MCD_Concrete",     (0.32, 0.31, 0.29), rough=0.88, metal=0.0, spec=0.14)
    add_simple("MCD_Mulch",        (0.042, 0.028, 0.018), rough=0.95, metal=0.0, spec=0.08)
    # Natural variegated evergreen shrub foliage shader (single material -> zero diff-mat SAT, rich organic texture!)
    m_sh, nt_sh, bsdf_sh, _ = _new_mat("MCD_ShrubGreen")
    tc_sh = nt_sh.nodes.new("ShaderNodeTexCoord")
    n_sh = nt_sh.nodes.new("ShaderNodeTexNoise")
    n_sh.inputs["Scale"].default_value = 9.5; n_sh.inputs["Detail"].default_value = 6.0
    nt_sh.links.new(tc_sh.outputs["Object"], n_sh.inputs["Vector"])
    mix_sh = nt_sh.nodes.new("ShaderNodeMix"); mix_sh.data_type = "RGBA"
    mix_sh.inputs["A"].default_value = (0.016, 0.058, 0.012, 1.0)
    mix_sh.inputs["B"].default_value = (0.048, 0.118, 0.024, 1.0)
    nt_sh.links.new(n_sh.outputs["Fac"], mix_sh.inputs["Factor"])
    bump_sh = nt_sh.nodes.new("ShaderNodeBump")
    bump_sh.inputs["Strength"].default_value = 0.42; bump_sh.inputs["Distance"].default_value = 0.02
    nt_sh.links.new(n_sh.outputs["Fac"], bump_sh.inputs["Height"])
    nt_sh.links.new(mix_sh.outputs["Result"], bsdf_sh.inputs["Base Color"])
    bsdf_sh.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf_sh.inputs:
        bsdf_sh.inputs["Specular IOR Level"].default_value = 0.12
    nt_sh.links.new(bump_sh.outputs["Normal"], bsdf_sh.inputs["Normal"])
    add_simple("MCD_ShrubDark",    (0.022, 0.068, 0.018), rough=0.86, metal=0.0, spec=0.10)
    add_simple("MCD_RoofTPO",      (0.48, 0.50, 0.49), rough=0.84, metal=0.0, spec=0.16)
    add_simple("MCD_WalkPad",      (0.18, 0.19, 0.20), rough=0.88, metal=0.0, spec=0.14)
    add_simple("MCD_HVACGray",     (0.34, 0.36, 0.38), rough=0.48, metal=0.45, spec=0.35)

    # Crystal-clear architectural glazing with shadow-ray bypass (sunlight streams indoors naturally!)
    m, nt, bsdf, out = _new_mat("MCD_Glass")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.86, 0.90, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["IOR"].default_value = 1.48
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.92
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.97, 0.98, 1.0)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mx.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])

    # Frosted sneeze-guard acrylic glass
    m, nt, bsdf, out = _new_mat("MCD_FrostedGlass")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.86, 0.84, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.34
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.72
    trans2 = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans2.inputs["Color"].default_value = (0.85, 0.92, 0.90, 1.0)
    lp2 = nt.nodes.new("ShaderNodeLightPath")
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp2.outputs["Is Shadow Ray"], mx2.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mx2.inputs[1])
    nt.links.new(trans2.outputs["BSDF"], mx2.inputs[2])
    nt.links.new(mx2.outputs["Shader"], out.inputs["Surface"])

    # Crystal-clear glossy McCafé pastry display case acrylic (showcases tiered muffins & pies clearly!)
    m, nt, bsdf, out = _new_mat("MCD_ClearAcrylic")
    bsdf.inputs["Base Color"].default_value = (0.96, 0.99, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.02
    bsdf.inputs["IOR"].default_value = 1.49
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.97
    trans3 = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans3.inputs["Color"].default_value = (0.98, 0.99, 1.0, 1.0)
    lp3 = nt.nodes.new("ShaderNodeLightPath")
    mx3 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp3.outputs["Is Shadow Ray"], mx3.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mx3.inputs[1])
    nt.links.new(trans3.outputs["BSDF"], mx3.inputs[2])
    nt.links.new(mx3.outputs["Shader"], out.inputs["Surface"])

    # Interior Finishes (18x18 diagonal beige dining tile, 2x2 ACT ceiling, glossy yellow drink tile, quarry kitchen tile!)
    # 1. Diagonal 18x18 warm beige ceramic dining tile (real_int_01 & real_int_02!)
    m, nt, bsdf, _ = _new_mat("MCD_DiningTile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.50, 0.42, 0.33, 1.0)
    brk.inputs["Color2"].default_value = (0.45, 0.37, 0.29, 1.0)
    brk.inputs["Mortar"].default_value = (0.24, 0.20, 0.16, 1.0)
    brk.inputs["Scale"].default_value = 2.2
    brk.inputs["Mortar Size"].default_value = 0.014
    brk.inputs["Brick Width"].default_value = 0.45
    brk.inputs["Row Height"].default_value = 0.45
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14; bump.inputs["Distance"].default_value = 0.004
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Commercial Quarry-Red Non-Slip Kitchen Tile
    m, nt, bsdf, _ = _new_mat("MCD_KitchenTile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.18, 0.072, 0.055, 1.0)
    brk.inputs["Color2"].default_value = (0.15, 0.060, 0.046, 1.0)
    brk.inputs["Mortar"].default_value = (0.08, 0.075, 0.070, 1.0)
    brk.inputs["Scale"].default_value = 4.0
    brk.inputs["Mortar Size"].default_value = 0.020
    brk.inputs["Brick Width"].default_value = 0.25
    brk.inputs["Row Height"].default_value = 0.25
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.56

    # 3. 2x2 Acoustic Ceiling Tile (ACT) T-Bar Grid
    m, nt, bsdf, _ = _new_mat("MCD_ACTCeiling")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.76, 0.75, 0.72, 1.0)
    brk.inputs["Color2"].default_value = (0.74, 0.73, 0.70, 1.0)
    brk.inputs["Mortar"].default_value = (0.48, 0.47, 0.45, 1.0)
    brk.inputs["Scale"].default_value = 1.65
    brk.inputs["Mortar Size"].default_value = 0.015
    brk.inputs["Brick Width"].default_value = 0.61
    brk.inputs["Row Height"].default_value = 0.61
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88

    # 4. Glossy McDonald's Golden-Yellow Beverage Wall Tile (real_int_02!)
    add_masonry_brick("MCD_YellowTile", (0.82, 0.56, 0.06), (0.76, 0.51, 0.05), (0.58, 0.44, 0.14),
                      scale=4.5, bw=0.35, bh=0.20, rough=0.18, bump_str=0.12, spec=0.60)
    # 5. Restroom Subway Tile Wainscot & Cool-Gray Mosaic Tile Floor
    add_masonry_brick("MCD_BathSubway", (0.70, 0.68, 0.64), (0.66, 0.64, 0.60), (0.44, 0.43, 0.41),
                      scale=5.0, bw=0.25, bh=0.12, rough=0.22, bump_str=0.14, spec=0.52)
    m, nt, bsdf, _ = _new_mat("MCD_BathFloor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.34, 0.35, 0.36, 1.0)
    brk.inputs["Color2"].default_value = (0.30, 0.31, 0.32, 1.0)
    brk.inputs["Mortar"].default_value = (0.20, 0.20, 0.21, 1.0)
    brk.inputs["Scale"].default_value = 4.0
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Brick Width"].default_value = 0.30
    brk.inputs["Row Height"].default_value = 0.30
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.45

    # Clean interior walls, counters, woods, booths, metals, luminaires
    add_simple("MCD_IntWall",      (0.68, 0.64, 0.58), rough=0.82, spec=0.18)
    add_simple("MCD_KitchenWall",  (0.76, 0.77, 0.76), rough=0.36, spec=0.40)
    add_simple("MCD_CounterWhite", (0.82, 0.81, 0.79), rough=0.26, spec=0.45)
    add_simple("MCD_SoffitWhite",  (0.78, 0.78, 0.76), rough=0.72, spec=0.22)
    add_simple("MCD_EspressoWood", (0.055, 0.036, 0.025), rough=0.40, spec=0.36)
    add_simple("MCD_WarmOak",      (0.32, 0.19, 0.095), rough=0.46, spec=0.32)
    add_simple("MCD_LeatherBooth", (0.14, 0.082, 0.052), rough=0.44, spec=0.35)
    add_simple("MCD_CrimsonChair", (0.42, 0.042, 0.036), rough=0.40, spec=0.35)
    add_simple("MCD_StoolGray",    (0.36, 0.38, 0.41), rough=0.42, spec=0.35)
    add_simple("MCD_Stainless",    (0.62, 0.64, 0.66), rough=0.24, metal=0.90, spec=0.55)
    add_simple("MCD_Chrome",       (0.78, 0.80, 0.82), rough=0.10, metal=0.96, spec=0.60)
    add_simple("MCD_Porcelain",    (0.86, 0.86, 0.85), rough=0.16, spec=0.52)
    add_simple("MCD_StallPanel",   (0.28, 0.30, 0.32), rough=0.36, metal=0.30, spec=0.40)
    add_simple("MCD_PastryGold",   (0.55, 0.32, 0.10), rough=0.75, spec=0.18)
    add_simple("MCD_WalkMat",      (0.045, 0.045, 0.048), rough=0.94, spec=0.08)
    add_simple("MCD_ExitRed",      (0.85, 0.04, 0.03), rough=0.22, emit_col=(1.0, 0.08, 0.05), emit_str=6.0)
    add_simple("MCD_LEDWarm",      (1.0, 0.96, 0.88), rough=0.20, emit_col=(1.0, 0.95, 0.86), emit_str=8.5)
    add_simple("MCD_LEDNeutral",   (0.98, 0.99, 1.0), rough=0.20, emit_col=(0.98, 0.99, 1.0), emit_str=9.0)
    add_simple("MCD_HeatLamp",     (1.0, 0.72, 0.25), rough=0.20, emit_col=(1.0, 0.65, 0.18), emit_str=12.0)

    # Pure reflective silvered bathroom mirror (ShaderNodeBsdfGlossy)
    m, nt, _, out = _new_mat("MCD_Mirror")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.88, 0.91, 0.92, 1.0)
    gl.inputs["Roughness"].default_value = 0.02
    nt.links.new(gl.outputs["BSDF"], out.inputs["Surface"])

    # Packed RGBA image-mapped display & sign materials (emission backlit screens + matte ADA plaque)
    def add_packed_mat(mat_name: str, img_name: str, emit_str: float = 2.2, rough: float = 0.18):
        m, nt, bsdf, _ = _new_mat(mat_name)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = packed_imgs[img_name]
        tex.extension = "CLIP"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit_str > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_str
        return m

    add_packed_mat("MCD_MenuScreen",     "MCD_MenuBoard_Tex",     emit_str=2.6, rough=0.14)
    add_packed_mat("MCD_DriveThruScreen","MCD_DriveThruMenu_Tex", emit_str=2.4, rough=0.16)
    add_packed_mat("MCD_KioskScreen",    "MCD_KioskUI_Tex",       emit_str=2.4, rough=0.14)
    add_packed_mat("MCD_PickupScreen",   "MCD_PickupScreen_Tex",  emit_str=2.5, rough=0.14)
    add_packed_mat("MCD_TVScreen",       "MCD_DiningTV_Tex",      emit_str=2.4, rough=0.14)
    add_packed_mat("MCD_RestroomSign",   "MCD_RestroomSign_Tex",  emit_str=0.0, rough=0.38)
    add_packed_mat("MCD_KVSScreen",      "MCD_KVSOrder_Tex",      emit_str=2.4, rough=0.14)
    add_packed_mat("MCD_ClearanceSign",  "MCD_ClearanceSign_Tex", emit_str=0.0, rough=0.32)
    add_packed_mat("MCD_WetFloorSign",   "MCD_WetFloor_Tex",      emit_str=0.0, rough=0.34)
    add_packed_mat("MCD_ScheduleBoard",  "MCD_ScheduleBoard_Tex", emit_str=0.0, rough=0.22)
    add_simple("MCD_LEDGreen", (0.12, 0.92, 0.36), rough=0.20, emit_col=(0.15, 0.98, 0.42), emit_str=6.0)

# ==============================================================================
# 4. CLEAN BMesh GEOMETRY HELPER (EXACT WORLD COORDS, ZERO COPLANAR, EXACT UVs)
# ==============================================================================
class MeshGroup:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list: list[str] = []
        self.mat_idx: dict[str, int] = {}

    def _mid(self, mname: str) -> int:
        if mname not in self.mat_idx:
            self.mat_idx[mname] = len(self.mat_list)
            self.mat_list.append(mname)
        return self.mat_idx[mname]

    def _box_uv(self, faces):
        for f in faces:
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for l in f.loops:
                co = l.vert.co
                if az >= ax and az >= ay:
                    l[self.uv_layer].uv = (co.x * 0.5, co.y * 0.5)
                elif ax >= ay:
                    l[self.uv_layer].uv = (co.y * 0.5, co.z * 0.5)
                else:
                    l[self.uv_layer].uv = (co.x * 0.5, co.z * 0.5)

    def add_box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                mat: str, face_mats: dict[str, str] | None = None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        pts = [
            uv_to_world(u0, v0, z0), uv_to_world(u1, v0, z0),
            uv_to_world(u1, v1, z0), uv_to_world(u0, v1, z0),
            uv_to_world(u0, v0, z1), uv_to_world(u1, v0, z1),
            uv_to_world(u1, v1, z1), uv_to_world(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        fm = face_mats or {}
        defs = [
            ("D", (0, 3, 2, 1)), ("U", (4, 5, 6, 7)),
            ("S", (0, 1, 5, 4)), ("N", (2, 3, 7, 6)),
            ("W", (3, 0, 4, 7)), ("E", (1, 2, 6, 5)),
        ]
        created = []
        for k, idxs in defs:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = self._mid(fm.get(k, mat))
            created.append(f)
        self._box_uv(created)

    def add_prism(self, uv_poly: list[tuple[float, float]], z0: float, z1: float, mat: str,
                  top_mat: str | None = None, bot_mat: str | None = None):
        n = len(uv_poly)
        if n < 3 or z1 <= z0 + 1e-5:
            return
        # Ensure CCW in (u, v)
        area = sum(uv_poly[i][0]*uv_poly[(i+1)%n][1] - uv_poly[(i+1)%n][0]*uv_poly[i][1] for i in range(n))
        if area < 0:
            uv_poly = list(reversed(uv_poly))
        vb = [self.bm.verts.new(uv_to_world(u, v, z0)) for u, v in uv_poly]
        vt = [self.bm.verts.new(uv_to_world(u, v, z1)) for u, v in uv_poly]
        fs = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = self._mid(bot_mat or mat); fs.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = self._mid(top_mat or mat); fs.append(ft)
        ms = self._mid(mat)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            f.material_index = ms
            fs.append(f)
        self._box_uv(fs)

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat: str, segs: int = 16, r_top: float | None = None):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb = [self.bm.verts.new(uv_to_world(u + r*math.cos(2*math.pi*k/segs), v + r*math.sin(2*math.pi*k/segs), z0)) for k in range(segs)]
        vt = [self.bm.verts.new(uv_to_world(u + rt*math.cos(2*math.pi*k/segs), v + rt*math.sin(2*math.pi*k/segs), z1)) for k in range(segs)]
        ms = self._mid(mat)
        fs = []
        f1 = self.bm.faces.new(list(reversed(vb))); f1.material_index = ms; fs.append(f1)
        f2 = self.bm.faces.new(vt); f2.material_index = ms; fs.append(f2)
        for k in range(segs):
            kn = (k + 1) % segs
            f = self.bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
            f.material_index = ms
            fs.append(f)
        self._box_uv(fs)

    def add_sphere(self, u: float, v: float, z: float, rx: float, ry: float, rz: float, mat: str, segs: int = 10, rings: int = 6):
        bm_tmp = bmesh.new()
        bmesh.ops.create_uvsphere(bm_tmp, u_segments=segs, v_segments=rings, radius=1.0)
        mid = self._mid(mat)
        vmap = {}
        for vv in bm_tmp.verts:
            p = uv_to_world(u + vv.co.x * rx, v + vv.co.y * ry, z + vv.co.z * rz)
            vmap[vv.index] = self.bm.verts.new(p)
        fs = []
        for ff in bm_tmp.faces:
            nf = self.bm.faces.new([vmap[vv.index] for vv in ff.verts])
            nf.material_index = mid
            fs.append(nf)
        bm_tmp.free()
        self._box_uv(fs)

    def add_quad_uv(self, p0: Vector, p1: Vector, p2: Vector, p3: Vector, mat: str):
        """Add an exact [0..1] UV-mapped quad (p0=BL, p1=BR, p2=TR, p3=TL facing viewer)."""
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = self._mid(mat)
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for l, uv in zip(f.loops, uvs):
            l[self.uv_layer].uv = uv

    def add_display_board(self, axis: str, c_pos: float, face_dir: int, s_c: float, z_c: float,
                          w: float, h: float, screen_mat: str, frame_mat: str = "MCD_BronzeFrame", depth: float = 0.055):
        """Add a crisp framed display / menu screen with exact forward-reading [0..1] UV mapping (8mm clear of frame -> 0 SAT!)."""
        hw, hh = w * 0.5, h * 0.5
        if axis == "U":
            v0 = c_pos if face_dir > 0 else c_pos - depth
            v1 = c_pos + depth if face_dir > 0 else c_pos
            self.add_box(s_c - hw - 0.028, s_c + hw + 0.028, v0, v1, z_c - hh - 0.028, z_c + hh + 0.028, frame_mat)
            vf = v1 + 0.008 if face_dir > 0 else v0 - 0.008
            if face_dir > 0:
                p0, p1, p2, p3 = uv_to_world(s_c + hw, vf, z_c - hh), uv_to_world(s_c - hw, vf, z_c - hh), uv_to_world(s_c - hw, vf, z_c + hh), uv_to_world(s_c + hw, vf, z_c + hh)
            else:
                p0, p1, p2, p3 = uv_to_world(s_c - hw, vf, z_c - hh), uv_to_world(s_c + hw, vf, z_c - hh), uv_to_world(s_c + hw, vf, z_c + hh), uv_to_world(s_c - hw, vf, z_c + hh)
            self.add_quad_uv(p0, p1, p2, p3, screen_mat)
        else:
            u0 = c_pos if face_dir > 0 else c_pos - depth
            u1 = c_pos + depth if face_dir > 0 else c_pos
            self.add_box(u0, u1, s_c - hw - 0.028, s_c + hw + 0.028, z_c - hh - 0.028, z_c + hh + 0.028, frame_mat)
            uf = u1 + 0.008 if face_dir > 0 else u0 - 0.008
            if face_dir > 0:
                p0, p1, p2, p3 = uv_to_world(uf, s_c - hw, z_c - hh), uv_to_world(uf, s_c + hw, z_c - hh), uv_to_world(uf, s_c + hw, z_c + hh), uv_to_world(uf, s_c - hw, z_c + hh)
            else:
                p0, p1, p2, p3 = uv_to_world(uf, s_c + hw, z_c - hh), uv_to_world(uf, s_c - hw, z_c - hh), uv_to_world(uf, s_c - hw, z_c + hh), uv_to_world(uf, s_c + hw, z_c + hh)
            self.add_quad_uv(p0, p1, p2, p3, screen_mat)

    def add_wall_openings(self, axis: str, c0: float, thick: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str | None = None,
                          reveal_mat: str | None = None, inner_max_z: float | None = None):
        """Subdivide wall cleanly around rectangular openings (zero coplanar overlaps, airtight reveals)."""
        ops = sorted(openings, key=lambda x: x[0])
        c1 = c0 + thick
        fm_base = {}
        if inner_face and inner_mat:
            fm_base[inner_face] = inner_mat

        def emit_seg(sa, sb, za, zb, is_reveal=False):
            if sb <= sa + 1e-4 or zb <= za + 1e-4:
                return
            if inner_max_z is not None and inner_face and inner_mat and za < inner_max_z < zb:
                emit_seg(sa, sb, za, inner_max_z, is_reveal)
                emit_seg(sa, sb, inner_max_z, zb, is_reveal)
                return
            fm = dict(fm_base) if (inner_max_z is None or zb <= inner_max_z + 1e-4) else {}
            if is_reveal and reveal_mat:
                for rk in ("W", "E", "S", "N", "U", "D"):
                    if rk not in fm:
                        pass
            if axis == "U":
                self.add_box(sa, sb, c0, c1, za, zb, ext_mat, fm)
            else:
                self.add_box(c0, c1, sa, sb, za, zb, ext_mat, fm)

        cur = s0
        for oa, ob, oza, ozb in ops:
            oa = max(oa, s0); ob = min(ob, s1)
            if oa > cur + 1e-4:
                emit_seg(cur, oa, z0, z1)
            if oza > z0 + 1e-4:
                emit_seg(oa, ob, z0, oza)
            if ozb < z1 - 1e-4:
                emit_seg(oa, ob, ozb, z1)
            cur = max(cur, ob)
        if s1 > cur + 1e-4:
            emit_seg(cur, s1, z0, z1)

    def to_object(self, coll: bpy.types.Collection, parent: bpy.types.Object) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for mn in self.mat_list:
            me.materials.append(MATS[mn])
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = parent
        obj.location = (0.0, 0.0, 0.0)
        obj.rotation_euler = (0.0, 0.0, 0.0)
        obj.scale = (1.0, 1.0, 1.0)
        return obj

# ==============================================================================
# 5. ARCHITECTURAL DETAIL HELPERS (GOLDEN ARCHES, STOREFRONT, AWNINGS, EYEBROW)
# ==============================================================================
def add_3d_golden_arches(g: MeshGroup, axis: str, c_face: float, out_dir: int,
                         s_c: float, z_bot: float, w: float, h: float, depth: float = 0.095):
    """Crisp sculpted 3D McDonald's Golden Arches 'M' mounted cleanly 12mm proud of masonry."""
    c0 = c_face + (0.012 if out_dir > 0 else -0.012 - depth)
    c1 = c0 + depth
    # Outer & inner elliptical contours of each half-arch (24 smooth segments!)
    hw = w * 0.25
    n_seg = 16
    for side in (-1, 1):
        sc = s_c + side * hw
        for k in range(n_seg):
            a0 = math.pi * k / n_seg
            a1 = math.pi * (k + 1) / n_seg
            # Slightly tapered leg thickness (two arches kiss cleanly at center cusp -> 0.0 m2 same-mat SAT!)
            r_xo = hw * 0.995; r_xi = hw * 0.65
            r_zo = h;          r_zi = h * 0.80
            p0 = (sc - r_xo * math.cos(a0), z_bot + r_zo * math.sin(a0))
            p1 = (sc - r_xo * math.cos(a1), z_bot + r_zo * math.sin(a1))
            p2 = (sc - r_xi * math.cos(a1), z_bot + r_zi * math.sin(a1))
            p3 = (sc - r_xi * math.cos(a0), z_bot + r_zi * math.sin(a0))
            pts_f = []
            pts_b = []
            for s_v, z_v in (p0, p1, p2, p3):
                if axis == "U":
                    pts_f.append(uv_to_world(s_v, c1, z_v))
                    pts_b.append(uv_to_world(s_v, c0, z_v))
                else:
                    pts_f.append(uv_to_world(c1, s_v, z_v))
                    pts_b.append(uv_to_world(c0, s_v, z_v))
            vf = [g.bm.verts.new(p) for p in pts_f]
            vb = [g.bm.verts.new(p) for p in pts_b]
            mid = g._mid("MCD_GoldArch")
            fs = [
                g.bm.faces.new(vf), g.bm.faces.new(list(reversed(vb))),
                g.bm.faces.new([vb[0], vb[1], vf[1], vf[0]]),
                g.bm.faces.new([vb[1], vb[2], vf[2], vf[1]]),
                g.bm.faces.new([vb[2], vb[3], vf[3], vf[2]]),
                g.bm.faces.new([vb[3], vb[0], vf[0], vf[3]]),
            ]
            for f in fs:
                f.material_index = mid
            g._box_uv(fs)

def add_storefront_window(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, c_ext: float, wall_t: float,
                          out_dir: int, s0: float, s1: float, z0: float, z1: float,
                          n_bays: int = 3, transom_z: float | None = None, is_door: bool = False):
    """Dark architectural bronze commercial storefront window/door system (zero blocked glass centers!)."""
    def bx(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        if out_dir == -1:
            ca, cb = c_ext + d0, c_ext + d1
        else:
            ca, cb = c_ext - d1, c_ext - d0
        if axis == "U":
            grp.add_box(sa, sb, ca, cb, za, zb, mat)
        else:
            grp.add_box(ca, cb, sa, sb, za, zb, mat)

    fr = 0.068
    # Outer perimeter aluminum frame cleanly inset 4mm inside masonry opening
    bx(0.04, wall_t - 0.04, s0 + 0.004, s0 + fr, z0 + 0.004, z1 - 0.004, "MCD_BronzeFrame")
    bx(0.04, wall_t - 0.04, s1 - fr, s1 - 0.004, z0 + 0.004, z1 - 0.004, "MCD_BronzeFrame")
    bx(0.04, wall_t - 0.04, s0 + fr, s1 - fr, z0 + 0.004, z0 + fr, "MCD_BronzeFrame")
    bx(0.04, wall_t - 0.04, s0 + fr, s1 - fr, z1 - fr, z1 - 0.004, "MCD_BronzeFrame")
    # Interior dark bronze sill trim cleanly proud 14mm inside wall
    if not is_door:
        bx(wall_t + 0.004, wall_t + 0.042, s0 - 0.02, s1 + 0.02, z0 - 0.032, z0 + 0.014, "MCD_BronzeFrame")

    # Vertical mullions dividing bays (strictly between glass sheets -> ZERO blocked glazing!)
    span = (s1 - fr) - (s0 + fr)
    bw = span / n_bays
    mw = 0.032
    for k in range(n_bays):
        ga = s0 + fr + k * bw + (mw if k > 0 else 0.004)
        gb = s0 + fr + (k + 1) * bw - (mw if k < n_bays - 1 else 0.004)
        if k > 0:
            ms = s0 + fr + k * bw
            bx(0.055, wall_t - 0.055, ms - mw, ms + mw, z0 + fr, z1 - fr, "MCD_BronzeFrame")
        if transom_z is not None and z0 + fr + 0.25 < transom_z < z1 - fr - 0.20:
            bx(0.055, wall_t - 0.055, ga, gb, transom_z - 0.030, transom_z + 0.030, "MCD_BronzeFrame")
            bx(0.145, 0.155, ga + 0.004, gb - 0.004, z0 + fr + 0.004, transom_z - 0.034, "MCD_Glass", g_glass)
            bx(0.145, 0.155, ga + 0.004, gb - 0.004, transom_z + 0.034, z1 - fr - 0.004, "MCD_Glass", g_glass)
            if is_door:
                # Crisp commercial door mid-rail & brushed chrome push bar (at Z = 1.02 m, clear of pane center!)
                bx(0.07, 0.23, ga, gb, z0 + 0.96, z0 + 1.05, "MCD_BronzeFrame")
                bx(0.03, 0.068, ga + 0.12, gb - 0.12, z0 + 0.99, z0 + 1.03, "MCD_Chrome")
                bx(0.232, 0.265, ga + 0.12, gb - 0.12, z0 + 0.99, z0 + 1.03, "MCD_Chrome")
        else:
            bx(0.145, 0.155, ga + 0.004, gb - 0.004, z0 + fr + 0.004, z1 - fr - 0.004, "MCD_Glass", g_glass)

def add_tie_rod_awning(g: MeshGroup, axis: str, c_face: float, out_dir: int, s0: float, s1: float,
                       z_canopy: float, proj: float = 1.15, thick: float = 0.14, mat: str = "MCD_SilverMetal", n_rods: int = 3):
    """Crisp cantilevered modern silver metal awning with angled steel tie-rods (sv_03, sv_05, real_ext_01!)."""
    c_start = c_face + (0.010 if out_dir > 0 else -0.010 - proj)
    c_end   = c_start + proj
    if axis == "U":
        g.add_box(s0, s1, c_start, c_end, z_canopy, z_canopy + thick, mat)
        g.add_box(s0 + 0.02, s1 - 0.02, c_start + 0.02, c_end - 0.02, z_canopy - 0.018, z_canopy, "MCD_DarkSteel")
    else:
        g.add_box(c_start, c_end, s0, s1, z_canopy, z_canopy + thick, mat)
        g.add_box(c_start + 0.02, c_end - 0.02, s0 + 0.02, s1 - 0.02, z_canopy - 0.018, z_canopy, "MCD_DarkSteel")
    # Diagonal steel tie-rods anchored cleanly above canopy!
    for k in range(n_rods):
        sr = s0 + (s1 - s0) * (k + 0.5) / n_rods
        # Build angled rod as clean 6-segment stepped/extruded prism from wall anchor (z+0.88) to outer edge (z+thick)
        p_wall = (c_face + 0.015 * out_dir, z_canopy + 0.88)
        p_out  = (c_face + (proj * 0.82) * out_dir, z_canopy + thick)
        # Wall anchor bracket
        if axis == "U":
            g.add_box(sr - 0.045, sr + 0.045, c_face + (0.006 if out_dir > 0 else -0.046), c_face + (0.046 if out_dir > 0 else -0.006),
                      z_canopy + 0.82, z_canopy + 0.94, "MCD_DarkSteel")
        else:
            g.add_box(c_face + (0.006 if out_dir > 0 else -0.046), c_face + (0.046 if out_dir > 0 else -0.006), sr - 0.045, sr + 0.045,
                      z_canopy + 0.82, z_canopy + 0.94, "MCD_DarkSteel")
        dx = p_out[0] - p_wall[0]; dz = p_out[1] - p_wall[1]
        L = math.hypot(dx, dz)
        nx, nz = -dz / L * 0.018, dx / L * 0.018
        quad = [(p_wall[0] + nx, p_wall[1] + nz), (p_out[0] + nx, p_out[1] + nz),
                (p_out[0] - nx, p_out[1] - nz), (p_wall[0] - nx, p_wall[1] - nz)]
        va = [g.bm.verts.new(uv_to_world(sr - 0.016, q[0], q[1]) if axis == "U" else uv_to_world(q[0], sr - 0.016, q[1])) for q in quad]
        vb = [g.bm.verts.new(uv_to_world(sr + 0.016, q[0], q[1]) if axis == "U" else uv_to_world(q[0], sr + 0.016, q[1])) for q in quad]
        mid = g._mid("MCD_DarkSteel")
        fs = [g.bm.faces.new(va), g.bm.faces.new(list(reversed(vb)))]
        for i in range(4):
            j = (i + 1) % 4
            fs.append(g.bm.faces.new([va[i], va[j], vb[j], vb[i]]))
        for f in fs:
            f.material_index = mid
        g._box_uv(fs)

def add_curved_yellow_eyebrow(g: MeshGroup, u0: float, u1: float, v_face: float, z_spring: float, z_apex: float):
    """Iconic McDonald's curved floating golden-yellow rooftop eyebrow arch (real_ext_01_night_entry_eyebrow.jpg!)."""
    n_seg = 16
    depth = 0.65
    thick = 0.24
    v0, v1 = v_face - depth, v_face + 0.08
    mid = g._mid("MCD_YellowAwning")
    for k in range(n_seg):
        t0, t1 = k / n_seg, (k + 1) / n_seg
        ua, ub = u0 + (u1 - u0) * t0, u0 + (u1 - u0) * t1
        za = z_spring + (z_apex - z_spring) * math.sin(math.pi * t0)
        zb = z_spring + (z_apex - z_spring) * math.sin(math.pi * t1)
        pts = [
            uv_to_world(ua, v0, za), uv_to_world(ub, v0, zb),
            uv_to_world(ub, v1, zb), uv_to_world(ua, v1, za),
            uv_to_world(ua, v0, za + thick), uv_to_world(ub, v0, zb + thick),
            uv_to_world(ub, v1, zb + thick), uv_to_world(ua, v1, za + thick),
        ]
        vs = [g.bm.verts.new(p) for p in pts]
        fs = [
            g.bm.faces.new([vs[0], vs[3], vs[2], vs[1]]),
            g.bm.faces.new([vs[4], vs[5], vs[6], vs[7]]),
            g.bm.faces.new([vs[0], vs[1], vs[5], vs[4]]),
            g.bm.faces.new([vs[2], vs[3], vs[7], vs[6]]),
            g.bm.faces.new([vs[3], vs[0], vs[4], vs[7]]),
            g.bm.faces.new([vs[1], vs[2], vs[6], vs[5]]),
        ]
        for f in fs:
            f.material_index = mid
        g._box_uv(fs)
    # 4 white steel vertical support struts connecting eyebrow cleanly down onto parapet (Z=5.55)
    for f_pos in (0.12, 0.37, 0.63, 0.88):
        us = u0 + (u1 - u0) * f_pos
        zs = z_spring + (z_apex - z_spring) * math.sin(math.pi * f_pos)
        g.add_box(us - 0.06, us + 0.06, v_face - 0.22, v_face - 0.06, Z_PARAPET - 0.02, zs + 0.02, "MCD_WhiteSteel")

def add_curved_yellow_window_awning(g: MeshGroup, u0: float, u1: float, v_face: float, z0: float, proj: float = 0.85):
    """Curved yellow storefront window canopy directly below SE eyebrow (real_ext_01_night_entry_eyebrow.jpg!)."""
    g.add_box(u0, u1, v_face - proj, v_face - 0.012, z0, z0 + 0.34, "MCD_YellowAwning")
    g.add_box(u0 + 0.04, u1 - 0.04, v_face - proj + 0.04, v_face - 0.04, z0 - 0.025, z0, "MCD_DarkSteel")

def add_welcome_3d_text(g: MeshGroup, u_c: float, v_face: float, z_bot: float):
    """Crisp 3D white 'WELCOME' raised letters with clean slanted W/M strokes on SE silver entry canopy (real_ext_01!)."""
    h = 0.25; t = 0.032; d0 = v_face - 0.042; d1 = v_face - 0.008
    letters = "WELCOME"
    sp = 0.22
    u_start = u_c - (len(letters) - 1) * sp * 0.5
    def b(ua, ub, za, zb):
        g.add_box(ua, ub, d0, d1, z_bot + za, z_bot + zb, "MCD_WhiteSteel")
    def diag(u0, z0, u1, z1, th=0.032):
        dx, dz = u1 - u0, z1 - z0
        L = math.hypot(dx, dz)
        nx, nz = -dz / L * th * 0.5, dx / L * th * 0.5
        quad = [(u0 + nx, z0 + nz), (u1 + nx, z1 + nz), (u1 - nx, z1 - nz), (u0 - nx, z0 - nz)]
        vf = [g.bm.verts.new(uv_to_world(qu, d0, z_bot + qz)) for qu, qz in quad]
        vb = [g.bm.verts.new(uv_to_world(qu, d1, z_bot + qz)) for qu, qz in quad]
        mid = g._mid("MCD_WhiteSteel")
        fs = [g.bm.faces.new(vf), g.bm.faces.new(list(reversed(vb)))]
        for i in range(4):
            j = (i + 1) % 4
            fs.append(g.bm.faces.new([vf[i], vf[j], vb[j], vb[i]]))
        for f in fs: f.material_index = mid
        g._box_uv(fs)
    for idx, ch in enumerate(letters):
        cx = u_start + idx * sp
        hw = 0.072
        if ch == "W":
            diag(cx - hw - 0.015, h, cx - hw * 0.5, 0)
            diag(cx - hw * 0.5, 0, cx, h * 0.72)
            diag(cx, h * 0.72, cx + hw * 0.5, 0)
            diag(cx + hw * 0.5, 0, cx + hw + 0.015, h)
        elif ch == "E":
            b(cx - hw, cx - hw + t, 0, h); b(cx - hw, cx + hw, 0, t)
            b(cx - hw, cx + hw * 0.78, h * 0.46, h * 0.46 + t); b(cx - hw, cx + hw, h - t, h)
        elif ch == "L":
            b(cx - hw, cx - hw + t, 0, h); b(cx - hw, cx + hw, 0, t)
        elif ch == "C":
            b(cx - hw, cx - hw + t, 0, h); b(cx - hw, cx + hw, 0, t); b(cx - hw, cx + hw, h - t, h)
        elif ch == "O":
            b(cx - hw, cx - hw + t, 0, h); b(cx + hw - t, cx + hw, 0, h)
            b(cx - hw, cx + hw, 0, t); b(cx - hw, cx + hw, h - t, h)
        elif ch == "M":
            b(cx - hw - 0.01, cx - hw - 0.01 + t, 0, h); b(cx + hw + 0.01 - t, cx + hw + 0.01, 0, h)
            diag(cx - hw, h, cx, h * 0.25); diag(cx, h * 0.25, cx + hw, h)

def add_exterior_service_door(g_trim: MeshGroup, axis: str, c_ext: float, wall_t: float,
                              out_dir: int, s0: float, s1: float, z0: float, z1: float):
    """Articulated hollow-metal commercial service door w/ 3-sided recessed frame, threshold, kickplate, lever & wall-pack."""
    def bx(d0, d1, sa, sb, za, zb, mat):
        ca, cb = (c_ext + d0, c_ext + d1) if out_dir == -1 else (c_ext - d1, c_ext - d0)
        if axis == "U":
            g_trim.add_box(sa, sb, ca, cb, za, zb, mat)
        else:
            g_trim.add_box(ca, cb, sa, sb, za, zb, mat)

    # Recessed 3-sided dark bronze hollow-metal door frame cleanly sitting ON TOP of aluminum threshold (0 SAT!)
    fr = 0.056
    bx(0.025, wall_t - 0.025, s0 + 0.004, s0 + fr, z0 + 0.025, z1 - 0.004, "MCD_BronzeFrame")
    bx(0.025, wall_t - 0.025, s1 - fr, s1 - 0.004, z0 + 0.025, z1 - 0.004, "MCD_BronzeFrame")
    bx(0.025, wall_t - 0.025, s0 + fr + 0.002, s1 - fr - 0.002, z1 - fr, z1 - 0.004, "MCD_BronzeFrame")
    # Extruded brushed aluminum threshold sill at base
    bx(-0.018, wall_t - 0.02, s0 + 0.008, s1 - 0.008, z0, z0 + 0.024, "MCD_SilverMetal")
    # Recessed insulated steel door leaf
    da, db = s0 + fr + 0.005, s1 - fr - 0.005
    bx(0.075, 0.135, da, db, z0 + 0.026, z1 - fr - 0.004, "MCD_DarkSteel")
    # Raised architectural embossed upper & lower door panels (10mm proud of exterior face -> zero SAT!)
    bx(0.062, 0.073, da + 0.11, db - 0.11, z0 + 1.24, z1 - 0.22, "MCD_HVACGray")
    bx(0.062, 0.073, da + 0.11, db - 0.11, z0 + 0.42, z0 + 1.08, "MCD_HVACGray")
    # Brushed stainless protective bottom kickplate (exterior & interior)
    bx(0.062, 0.073, da + 0.02, db - 0.02, z0 + 0.036, z0 + 0.30, "MCD_Stainless")
    bx(0.137, 0.148, da + 0.02, db - 0.02, z0 + 0.036, z0 + 0.30, "MCD_Stainless")
    # Exterior chrome lever handle + rose escutcheon + deadbolt cylinder + interior panic bar
    lh = da + 0.09
    bx(0.056, 0.073, lh - 0.035, lh + 0.035, z0 + 0.90, z0 + 1.06, "MCD_Chrome")
    bx(0.015, 0.056, lh - 0.016, lh + 0.12,  z0 + 0.96, z0 + 0.995, "MCD_Chrome")
    bx(0.056, 0.073, lh - 0.028, lh + 0.028, z0 + 1.12, z0 + 1.18, "MCD_Chrome")  # Deadbolt
    bx(0.145, 0.195, da + 0.09,  db - 0.09,  z0 + 0.94, z0 + 1.02, "MCD_Chrome")  # Interior crash bar
    # Compact commercial LED door wall-pack fixture centered above doorway
    sm = 0.5 * (s0 + s1)
    bx(-0.14, -0.012, sm - 0.15, sm + 0.15, z1 + 0.16, z1 + 0.32, "MCD_BronzeFrame")
    bx(-0.12, -0.025, sm - 0.11, sm + 0.11, z1 + 0.148, z1 + 0.158, "MCD_LEDWarm")

def add_drive_thru_canopy(g_ext: MeshGroup, g_trim: MeshGroup, u_c: float, v_c: float, lane_num: int):
    """Curved yellow cantilevered McDonald's drive-thru order canopy + white column + digital menu board + bollards (sv_01, sv_02!)."""
    # Tall white steel structural column w/ intercom speaker face on raised concrete base cleanly ABOVE 0.13m mulch bed (0 SAT!)
    g_trim.add_box(u_c - 0.38, u_c + 0.38, v_c - 0.28, v_c + 0.28, 0.135, 0.22, "MCD_Concrete")
    g_trim.add_box(u_c - 0.34, u_c + 0.34, v_c - 0.24, v_c + 0.24, 0.22, 3.40, "MCD_WhiteSteel")
    g_trim.add_box(u_c - 0.22, u_c + 0.22, v_c + 0.248, v_c + 0.278, 1.05, 1.55, "MCD_DarkSteel")  # Speaker/intercom
    # Sweeping curved bright-yellow cantilevered order hood (arched along V from v_c-0.55 to v_c+1.05)
    n_seg = 10
    v_a, v_b = v_c - 0.55, v_c + 1.05
    mid = g_trim._mid("MCD_YellowAwning")
    for k in range(n_seg):
        t0, t1 = k / n_seg, (k + 1) / n_seg
        va = v_a + (v_b - v_a) * t0
        vb = v_a + (v_b - v_a) * t1
        za = 3.38 + 0.42 * math.sin(math.pi * t0 * 0.85)
        zb = 3.38 + 0.42 * math.sin(math.pi * t1 * 0.85)
        th = 0.15
        pts = [
            uv_to_world(u_c - 0.95, va, za), uv_to_world(u_c + 0.95, va, za),
            uv_to_world(u_c + 0.95, vb, zb), uv_to_world(u_c - 0.95, vb, zb),
            uv_to_world(u_c - 0.95, va, za + th), uv_to_world(u_c + 0.95, va, za + th),
            uv_to_world(u_c + 0.95, vb, zb + th), uv_to_world(u_c - 0.95, vb, zb + th),
        ]
        vs = [g_trim.bm.verts.new(p) for p in pts]
        fs = [
            g_trim.bm.faces.new([vs[0], vs[3], vs[2], vs[1]]),
            g_trim.bm.faces.new([vs[4], vs[5], vs[6], vs[7]]),
            g_trim.bm.faces.new([vs[0], vs[1], vs[5], vs[4]]),
            g_trim.bm.faces.new([vs[2], vs[3], vs[7], vs[6]]),
            g_trim.bm.faces.new([vs[3], vs[0], vs[4], vs[7]]),
            g_trim.bm.faces.new([vs[1], vs[2], vs[6], vs[5]]),
        ]
        for f in fs:
            f.material_index = mid
        g_trim._box_uv(fs)
    # Illuminated double-panel digital Drive-Thru Menu Board cleanly to the right (-U) of each column (sv_01!)
    mu = u_c - 1.32
    g_trim.add_cyl(mu - 0.36, v_c - 0.10, 0.135, 1.02, 0.055, "MCD_DarkSteel", 12)
    g_trim.add_cyl(mu + 0.36, v_c - 0.10, 0.135, 1.02, 0.055, "MCD_DarkSteel", 12)
    g_trim.add_display_board("U", v_c - 0.10, +1, mu, 1.62, 1.48, 0.96, "MCD_DriveThruScreen", "MCD_BronzeFrame", depth=0.12)
    # Yellow steel protective bollards sitting cleanly above inset mulch bed
    for bu in (u_c - 0.85, u_c + 0.85):
        g_trim.add_cyl(bu, v_c + 0.42, 0.135, 1.04, 0.068, "MCD_YellowCurb", 14)

def add_organic_shrub(g: MeshGroup, u: float, v: float, z0: float, r: float = 0.55):
    """Lush smooth-domed multi-cluster evergreen foundation shrub (higher-res organic foliage, zero boxy low-poly facets!)."""
    # Central rounded evergreen core + 16 overlapping organic foliage lobes (smooth 14x8 spheres!)
    g.add_sphere(u, v, z0 + r * 0.44, r * 0.68, r * 0.64, r * 0.52, "MCD_ShrubGreen", 14, 8)
    for k in range(16):
        ang = 2 * math.pi * k / 16 + (k % 3) * 0.19
        rad = r * (0.30 + 0.42 * ((k * 5) % 4) / 3.0)
        dz  = r * (0.24 + 0.44 * ((k * 3) % 3) / 2.0)
        rx  = r * (0.30 + 0.12 * (k % 2))
        rz  = r * (0.26 + 0.10 * ((k + 1) % 2))
        g.add_sphere(u + rad * math.cos(ang), v + rad * math.sin(ang), z0 + dz, rx, rx * 0.92, rz, "MCD_ShrubGreen", 12, 7)

# ==============================================================================
# 6. EXTERIOR SHELL, PARAPETS, ROOFTOP RTUs, SIGNAGE & DRIVE-THRU CANOPIES
# ==============================================================================
def build_exterior(g_shell: MeshGroup, g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup):
    # ------------------------------------------------------------------
    # A. WATERPROOF FOUNDATION & CONCRETE SLAB (Z = 0.00 .. 0.08)
    # ------------------------------------------------------------------
    # Strictly disjoint rectangles matching exact 16-vertex OSM way 256640455:
    # 1. Main Core: U=0.00..20.38, V=0.00..17.98
    g_shell.add_box(0.00, 20.38, 0.00, 17.98, Z_BASE, Z_FLR, "MCD_Concrete", {"U": "MCD_DiningTile"})
    # 2. SE Projecting Bays (v03..v10):
    g_shell.add_box(3.43, 4.10, -2.08, 0.00, Z_BASE, Z_FLR, "MCD_Concrete", {"U": "MCD_DiningTile"})
    g_shell.add_box(4.10, 10.02, -2.78, 0.00, Z_BASE, Z_FLR, "MCD_Concrete", {"U": "MCD_DiningTile"})
    g_shell.add_box(10.02, 16.24, -1.62, 0.00, Z_BASE, Z_FLR, "MCD_Concrete", {"U": "MCD_DiningTile"})
    # 3. NW Kitchen/Cooler Extension (v13..v15):
    g_shell.add_box(0.00, 15.78, 17.98, 21.79, Z_BASE, Z_FLR, "MCD_Concrete", {"U": "MCD_KitchenTile"})
    # 4. NW Walk-In Freezer / Utility Corral:
    g_shell.add_box(0.00, 12.44, 21.79, 24.15, Z_BASE, Z_FLR, "MCD_Concrete")

    # ------------------------------------------------------------------
    # B. EXTERIOR MASONRY WALLS & PHOTO-VERIFIED FENESTRATION (ALL 4 SIDES)
    # ------------------------------------------------------------------
    # === 1. NE MAIN PARKING / ENTRY FACADE (U = 20.06..20.38, V = 0.00..17.98; sv_03, sv_05!) ===
    # Central projecting buff-limestone Golden Arches entry tower: V = 7.40..10.40, Z = 0.08..5.95
    ne_ops_s = [(1.10, 3.85, 0.72, 2.82), (4.35, 6.85, 0.72, 2.82)]
    ne_ops_n = [(11.20, 14.55, 0.72, 2.82), (16.15, 17.18, Z_FLR, 2.26)]  # 1 broad dining bay + right service door!
    # South espresso masonry section (V = 0.00..7.40) + silver corrugated fascia (Z=4.62..5.55)
    g_shell.add_wall_openings("V", 20.06, WALL_T, 0.00, 7.40, Z_FLR, Z_FASCIA_B, ne_ops_s,
                              "MCD_BrickEspresso", inner_face="W", inner_mat="MCD_IntWall", inner_max_z=Z_CLG)
    g_shell.add_box(20.06, 20.40, 0.00, 7.38, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    # North espresso masonry section (V = 10.40..17.98) + silver corrugated fascia
    g_shell.add_wall_openings("V", 20.06, WALL_T, 10.40, 17.98, Z_FLR, Z_FASCIA_B, ne_ops_n,
                              "MCD_BrickEspresso", inner_face="W", inner_mat="MCD_IntWall", inner_max_z=Z_CLG)
    g_shell.add_box(20.06, 20.40, 10.42, 17.98, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    # Central projecting Buff-Limestone Golden Arches Entry Tower (V = 7.40..10.40, U = 20.06..20.66, Z = 0.08..5.95!)
    g_shell.add_wall_openings("V", 20.06, 0.60, 7.40, 10.40, Z_FLR, Z_TOWER_NE, [(7.95, 9.85, Z_FLR, 2.88)],
                              "MCD_StoneBuff", inner_face="W", inner_mat="MCD_IntWall", inner_max_z=Z_CLG)
    g_trim.add_box(20.02, 20.70, 7.36, 10.44, Z_TOWER_NE, Z_TOWER_NE + 0.08, "MCD_SilverMetal")  # Tower coping
    # 3D Illuminated Golden Arches 'M' + Bright Yellow Rectangular Entry Canopy + Glazed Entry Doors!
    add_3d_golden_arches(g_trim, "V", 20.66, +1, 8.90, 4.18, 1.48, 1.24, depth=0.10)
    g_trim.add_box(20.67, 21.48, 7.72, 10.08, 3.04, 3.38, "MCD_YellowAwning")
    g_trim.add_box(20.67, 21.44, 7.76, 10.04, 3.01, 3.04, "MCD_DarkSteel")
    add_storefront_window(g_trim, g_glass, "V", 20.66, 0.60, +1, 7.95, 9.85, Z_FLR, 2.88, n_bays=2, transom_z=2.26, is_door=True)
    # NE Dining Storefront Windows & Flanking Silver Tie-Rod Awnings (sv_05!)
    add_storefront_window(g_trim, g_glass, "V", 20.38, WALL_T, +1, 1.10, 3.85, 0.72, 2.82, n_bays=2)
    add_storefront_window(g_trim, g_glass, "V", 20.38, WALL_T, +1, 4.35, 6.85, 0.72, 2.82, n_bays=2)
    add_storefront_window(g_trim, g_glass, "V", 20.38, WALL_T, +1, 11.20, 14.55, 0.72, 2.82, n_bays=3)
    add_tie_rod_awning(g_trim, "V", 20.38, +1, 0.35, 7.35, 3.06, proj=1.08, n_rods=4)
    add_tie_rod_awning(g_trim, "V", 20.38, +1, 10.45, 15.65, 3.06, proj=1.08, n_rods=3)
    # Articulated recessed commercial steel NE utility service door w/ frame, threshold, kickplate & lever (sv_03 right!)
    add_exterior_service_door(g_trim, "V", 20.38, WALL_T, +1, 16.15, 17.18, Z_FLR, 2.26)

    # === 2. SE MAIN FRONT & CURVED YELLOW EYEBROW FACADE (V = -2.78..0.00; real_ext_01, sv_06, sv_08!) ===
    # 2a. SW/SE Recessed Dark Espresso Corner Bay (U = 0.00..3.43, V = 0.00..0.32) + Glazed Entry Door + 'Welcome' Canopy!
    g_shell.add_wall_openings("U", 0.00, WALL_T, 0.00, 3.43, Z_FLR, Z_FASCIA_B, [(1.10, 3.15, Z_FLR, 2.88)],
                              "MCD_BrickEspresso", inner_face="N", inner_mat="MCD_IntWall", inner_max_z=Z_CLG)
    g_shell.add_box(0.00, 3.43, -0.02, 0.32, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    add_storefront_window(g_trim, g_glass, "U", 0.00, WALL_T, -1, 1.10, 3.15, Z_FLR, 2.88, n_bays=2, transom_z=2.26, is_door=True)
    # Silver cantilevered 'Welcome' entry canopy on diagonal tie-rods + 3D raised 'WELCOME' letters (real_ext_01!)
    add_tie_rod_awning(g_trim, "U", 0.00, -1, 0.65, 3.42, 3.08, proj=1.35, thick=0.16, n_rods=2)
    add_welcome_3d_text(g_trim, 2.04, -1.35, 3.25)

    # 2b. Return West wall of SE Entry/Eyebrow projection (U = 3.43..3.75, V = -2.08..0.00) — Dark Espresso Masonry w/ sidelight!
    g_shell.add_wall_openings("V", 3.43, WALL_T, -2.08, 0.00, Z_FLR, Z_FASCIA_B, [(-1.72, -0.36, 0.45, 2.88)],
                              "MCD_BrickEspresso", inner_face="E", inner_mat="MCD_IntWall", inner_max_z=Z_CLG)
    g_shell.add_box(3.41, 3.75, -2.08, -0.01, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    add_storefront_window(g_trim, g_glass, "V", 3.43, WALL_T, -1, -1.72, -0.36, 0.45, 2.88, n_bays=1, transom_z=2.26)
    # Short jog V = -2.08 (U = 3.752..4.10) & V = -2.458..-2.08 (U = 4.10..4.42, cleanly North of 2c wall -> 0 SAT!)
    g_shell.add_box(3.752, 4.10, -2.08, -1.76, Z_FLR, Z_FASCIA_B, "MCD_BrickEspresso", {"N": "MCD_IntWall"})
    g_shell.add_box(3.752, 4.10, -2.10, -1.76, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    g_shell.add_box(4.10, 4.42, -2.458, -2.08, Z_FLR, Z_PARAPET, "MCD_StoneBuff", {"E": "MCD_IntWall"})

    # 2c. ICONIC SE LIGHT-BUFF STOREFRONT BAY + CURVED FLOATING YELLOW EYEBROW ARCH (U = 4.10..10.02, V = -2.78; real_ext_01!)
    g_shell.add_wall_openings("U", -2.78, WALL_T, 4.10, 10.02, Z_FLR, Z_FASCIA_B + 0.16, [(4.78, 9.34, 0.65, 2.86)],
                              "MCD_StoneBuff", inner_face="N", inner_mat="MCD_IntWall", inner_max_z=Z_CLG)
    # Flanking projecting buff masonry pilasters rising full parapet height + dedicated raised silver caps (0 SAT!)
    g_shell.add_box(4.08, 4.64, -2.92, -2.788, Z_FLR, Z_PARAPET + 0.10, "MCD_StoneBuff")
    g_shell.add_box(9.48, 10.04, -2.92, -2.788, Z_FLR, Z_PARAPET + 0.10, "MCD_StoneBuff")
    g_trim.add_box(4.04, 4.68, -2.95, -2.44, Z_PARAPET + 0.10, Z_PARAPET + 0.18, "MCD_SilverMetal")
    g_trim.add_box(9.44, 10.08, -2.95, -2.44, Z_PARAPET + 0.10, Z_PARAPET + 0.18, "MCD_SilverMetal")
    g_shell.add_box(4.66, 9.46, -2.80, -2.46, Z_FASCIA_B + 0.16, Z_PARAPET, "MCD_SilverCorrugated")
    # 4-bay dining storefront glazing + curved yellow window awning + 3D Golden Arches 'M' + FLOATING CURVED YELLOW EYEBROW!
    add_storefront_window(g_trim, g_glass, "U", -2.78, WALL_T, -1, 4.78, 9.34, 0.65, 2.86, n_bays=4)
    add_curved_yellow_window_awning(g_trim, 4.72, 8.38, -2.78, 2.98, proj=0.88)
    add_3d_golden_arches(g_trim, "U", -2.78, -1, 8.92, 3.04, 0.92, 0.78, depth=0.08)
    add_curved_yellow_eyebrow(g_trim, 4.25, 9.88, -2.82, Z_EYEBROW_B, Z_EYEBROW_T)

    # Return East wall of SE Eyebrow bay (U = 9.70..10.02, V = -2.46..-1.62; interior faces in MCD_IntWall!)
    g_shell.add_box(9.70, 10.02, -2.46, -1.62, Z_FLR, Z_CLG, "MCD_StoneBuff", {"W": "MCD_IntWall", "N": "MCD_IntWall"})
    g_shell.add_box(9.70, 10.02, -2.46, -1.62, Z_CLG, Z_PARAPET, "MCD_StoneBuff")

    # 2d. SE Recessed East Dining Bay (U = 10.02..16.24, V = -1.62; sv_06!)
    g_shell.add_wall_openings("U", -1.62, WALL_T, 10.02, 16.24, Z_FLR, Z_FASCIA_B, [(10.85, 15.40, 0.72, 2.82)],
                              "MCD_BrickEspresso", inner_face="N", inner_mat="MCD_IntWall", inner_max_z=Z_CLG)
    g_shell.add_box(10.02, 16.24, -1.64, -1.30, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    add_storefront_window(g_trim, g_glass, "U", -1.62, WALL_T, -1, 10.85, 15.40, 0.72, 2.82, n_bays=3)
    add_tie_rod_awning(g_trim, "U", -1.62, -1, 10.45, 15.85, 3.06, proj=1.05, n_rods=3)
    # Return East wall (U = 15.92..16.24, V = -1.30..0.00; interior W & N faces in MCD_IntWall!)
    g_shell.add_box(15.92, 16.24, -1.30, 0.00, Z_FLR, Z_CLG, "MCD_BrickEspresso", {"W": "MCD_IntWall", "N": "MCD_IntWall"})
    g_shell.add_box(15.92, 16.24, -1.30, 0.00, Z_CLG, Z_FASCIA_B, "MCD_BrickEspresso")
    g_shell.add_box(15.92, 16.26, -1.30, 0.00, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")

    # 2e. SE/NE Corner Bay (U = 16.24..20.38, V = 0.00..0.32; wrap interior W/N return in MCD_IntWall!)
    g_shell.add_wall_openings("U", 0.00, WALL_T, 16.24, 20.06, Z_FLR, Z_FASCIA_B, [(16.95, 19.35, 0.72, 2.82)],
                              "MCD_BrickEspresso", inner_face="N", inner_mat="MCD_IntWall", inner_max_z=Z_CLG)
    # Interior plaster corner liner closing West side of U=10.02 & U=16.24 step returns -> ZERO raw brick indoors!
    g_shell.add_box(9.99, 10.02, -1.62, -1.30, Z_FLR, Z_CLG, "MCD_IntWall")
    g_shell.add_box(16.21, 16.24, 0.00, 0.32, Z_FLR, Z_CLG, "MCD_IntWall")
    g_shell.add_box(16.24, 20.06, -0.02, 0.32, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    add_storefront_window(g_trim, g_glass, "U", 0.00, WALL_T, -1, 16.95, 19.35, 0.72, 2.82, n_bays=2)
    add_tie_rod_awning(g_trim, "U", 0.00, -1, 16.45, 20.15, 3.06, proj=1.05, n_rods=2)

    # === 3. SW DRIVE-THRU FACADE (U = 0.00..0.32, V = 0.00..21.79, facing Northwestern Ave; sv_08, sv_09, sv_10!) ===
    # 3a. SE Corner Dark Espresso Glazed Dining Bay (V = 0.32..4.20)
    g_shell.add_wall_openings("V", 0.00, WALL_T, 0.32, 4.20, Z_FLR, Z_FASCIA_B, [(0.85, 3.55, 0.72, 2.82)],
                              "MCD_BrickEspresso", inner_face="E", inner_mat="MCD_IntWall", inner_max_z=Z_CLG)
    g_shell.add_box(-0.02, 0.32, 0.32, 4.20, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    add_storefront_window(g_trim, g_glass, "V", 0.00, WALL_T, -1, 0.85, 3.55, 0.72, 2.82, n_bays=2)

    # 3b. STRIPED BUFF DRIVE-THRU WALL w/ 2 DRIVE-THRU WINDOWS (V = 4.20..16.80; sv_09!)
    # Window 2 (Pickup): V = 5.05..6.45, Z = 1.05..2.38; Window 1 (Pay): V = 14.05..15.45, Z = 1.05..2.38
    dt_ops = [(5.05, 6.45, 1.05, 2.38), (14.05, 15.45, 1.05, 2.38)]
    g_shell.add_wall_openings("V", 0.00, WALL_T, 4.20, 16.80, Z_FLR, 3.65, dt_ops,
                              "MCD_StoneBuff", inner_face="E", inner_mat="MCD_KitchenWall", inner_max_z=Z_CLG)
    # Upper dark-espresso masonry band (Z = 3.65..4.62) + silver corrugated fascia (4.62..5.55) matching sv_09!
    g_shell.add_box(0.00, WALL_T, 4.20, 16.80, 3.65, Z_FASCIA_B, "MCD_BrickEspresso")
    g_shell.add_box(-0.02, WALL_T, 4.20, 16.80, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    # 3 Signature Horizontal Dark-Espresso Brick Accent Stripes running cleanly between Window 2 & Window 1 (sv_09!)
    for sz0, sz1 in ((0.55, 0.96), (1.42, 1.84), (2.30, 2.72)):
        g_trim.add_box(-0.028, -0.006, 6.85, 13.65, sz0, sz1, "MCD_BrickEspresso")
    # Both Drive-Thru Sliding Windows + Dark Metal Weather Hoods + Yellow Safety Bollards!
    for wv0, wv1 in ((5.05, 6.45), (14.05, 15.45)):
        add_storefront_window(g_trim, g_glass, "V", 0.00, WALL_T, -1, wv0, wv1, 1.05, 2.38, n_bays=2)
        g_trim.add_box(-0.52, -0.008, wv0 - 0.14, wv1 + 0.14, 2.52, 2.74, "MCD_DarkSteel")
        g_trim.add_box(-0.22, -0.008, wv0 - 0.04, wv1 + 0.04, 0.96, 1.04, "MCD_Stainless")  # Exterior pass-out sill
        for bv in (wv0 - 0.30, wv1 + 0.30):
            g_trim.add_cyl(-0.32, bv, 0.00, 1.02, 0.065, "MCD_YellowCurb", 12)

    # 3c. North Dark Espresso Service Wall (V = 16.80..19.25) + NW Buff Corner Golden Arches Tower (V = 19.25..21.79; sv_10!)
    g_shell.add_wall_openings("V", 0.00, WALL_T, 16.80, 19.25, Z_FLR, Z_FASCIA_B, [(17.40, 18.45, Z_FLR, 2.26)],
                              "MCD_BrickEspresso", inner_face="E", inner_mat="MCD_KitchenWall", inner_max_z=Z_CLG)
    g_shell.add_box(-0.02, WALL_T, 16.80, 19.25, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    add_exterior_service_door(g_trim, "V", 0.00, WALL_T, -1, 17.40, 18.45, Z_FLR, 2.26)  # Articulated SW crew service door
    # NW Buff Corner Tower w/ Illuminated 3D Golden Arches 'M' facing Northwestern Ave (sv_10!)
    g_shell.add_box(-0.18, WALL_T, 19.25, 21.79, Z_FLR, Z_TOWER_NW, "MCD_StoneBuff", {"E": "MCD_KitchenWall"})
    g_trim.add_box(-0.22, WALL_T + 0.02, 19.22, 21.82, Z_TOWER_NW, Z_TOWER_NW + 0.08, "MCD_SilverMetal")
    add_3d_golden_arches(g_trim, "V", -0.18, -1, 20.52, 4.10, 1.42, 1.18, depth=0.10)

    # === 4. NW REAR & DRIVE-THRU CORRAL FACADE (V = 17.98..26.35; sv_01, sv_02!) ===
    # 4a. Step-back wall along V = 17.66..17.98 (U = 15.46..20.06 — covers full Men's Restroom North wall w/ ZERO raw brick!)
    g_shell.add_box(15.46, 20.06, 17.66, 17.98, Z_FLR, Z_FASCIA_B, "MCD_BrickEspresso", {"S": "MCD_IntWall"})
    g_shell.add_box(15.46, 20.06, 17.66, 18.00, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    # 4b. East flank of NW Cooler Block (U = 15.46..15.78, V = 17.98..21.79; fascia strictly North of 18.00 -> 0 SAT!)
    g_shell.add_box(15.46, 15.78, 17.985, 21.79, Z_FLR, Z_FASCIA_B, "MCD_BrickEspresso", {"W": "MCD_IntWall"})
    g_shell.add_box(15.46, 15.80, 18.005, 21.79, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    # 4c. Main NW Rear Wall (U = 0.32..15.455, V = 21.47..21.79)
    g_shell.add_box(0.32, 15.455, 21.47, 21.79, Z_FLR, Z_FASCIA_B, "MCD_BrickEspresso", {"S": "MCD_KitchenWall"})
    g_shell.add_box(0.32, 15.455, 21.47, 21.81, Z_FASCIA_B, Z_PARAPET, "MCD_SilverCorrugated")
    # Roof access steel ladder on NW wall (sv_01, sv_02!)
    for lu in (1.35, 1.85):
        g_trim.add_cyl(lu, 21.96, 3.68, 5.72, 0.022, "MCD_DarkSteel", 8)
    for kz in range(7):
        g_trim.add_box(1.35, 1.85, 21.94, 21.98, 3.85 + kz * 0.28, 3.88 + kz * 0.28, "MCD_DarkSteel")

    # 4d. Lower Stepped Dark-Espresso Brick Utility / Walk-In Freezer Corral (U = 0.00..12.44, V = 21.79..24.15, Z = 0..3.65; sv_01!)
    g_shell.add_box(0.00, 0.30, 21.79, 24.15, Z_FLR, Z_CORRAL, "MCD_BrickEspresso")
    g_shell.add_box(12.14, 12.44, 21.79, 24.15, Z_FLR, Z_CORRAL, "MCD_BrickEspresso")
    g_shell.add_box(0.30, 12.14, 23.85, 24.15, Z_FLR, Z_CORRAL, "MCD_BrickEspresso")
    g_roof.add_box(0.30, 12.14, 21.80, 23.85, Z_CORRAL - 0.24, Z_CORRAL - 0.04, "MCD_RoofTPO")
    # Silver corrugated parapet trim around corral top (sv_01, sv_02!)
    g_trim.add_box(-0.02, 12.46, 23.84, 24.18, Z_CORRAL, Z_CORRAL + 0.12, "MCD_SilverMetal")
    g_trim.add_box(-0.02, 0.32, 21.80, 23.84, Z_CORRAL, Z_CORRAL + 0.12, "MCD_SilverMetal")
    g_trim.add_box(12.12, 12.46, 21.80, 23.84, Z_CORRAL, Z_CORRAL + 0.12, "MCD_SilverMetal")
    # Exterior stainless conduit & utility meter box on NW corral wall (sv_01!)
    g_trim.add_box(1.10, 2.20, 24.16, 24.52, 0.20, 1.35, "MCD_HVACGray")  # Utility transformer/meter box
    g_trim.add_box(3.20, 9.80, 24.16, 24.22, 2.48, 2.54, "MCD_SilverMetal")  # Horizontal conduit run

    # 4e. DUAL-LANE DRIVE-THRU ORDER ISLAND, TWIN YELLOW CANOPIES, DIGITAL MENUS & CLEARANCE BAR (U=0..12.44, V=24.15..26.35; sv_01!)
    # Hollow 4-sided yellow concrete curb (Z=0.00..0.18) surrounding recessed dark mulch bed (Z=0.00..0.13) -> ZERO curb/mulch SAT!
    g_trim.add_box(0.15, 12.35, 24.35, 24.50, 0.00, 0.18, "MCD_YellowCurb")
    g_trim.add_box(0.15, 12.35, 26.10, 26.25, 0.00, 0.18, "MCD_YellowCurb")
    g_trim.add_box(0.15, 0.30,  24.502, 26.098, 0.00, 0.18, "MCD_YellowCurb")
    g_trim.add_box(12.20, 12.35, 24.502, 26.098, 0.00, 0.18, "MCD_YellowCurb")
    g_trim.add_box(0.305, 12.195, 24.505, 26.095, 0.00, 0.13, "MCD_Mulch")
    # Twin curved yellow drive-thru order canopies (Lane 2 at U=2.90 w/ menu at 1.58, Lane 1 at U=8.20 w/ menu at 6.88; sv_01!)
    add_drive_thru_canopy(g_shell, g_trim, 2.90, 25.25, lane_num=2)
    add_drive_thru_canopy(g_shell, g_trim, 8.20, 25.25, lane_num=1)
    # Pre-Browse illuminated digital menu totem + white steel overhead 9'-0" clearance gantry on East approach (U=11.45; sv_01, sv_02!)
    g_trim.add_cyl(11.45, 25.25, 0.135, 0.72, 0.075, "MCD_DarkSteel", 12)
    g_trim.add_display_board("U", 25.25, +1, 11.45, 1.48, 0.82, 1.32, "MCD_KioskScreen", "MCD_BronzeFrame", depth=0.10)
    g_trim.add_box(12.02, 12.18, 24.60, 24.80, 0.135, 3.25, "MCD_WhiteSteel")  # Clearance gantry upright (0 SAT!)
    g_trim.add_box(10.05, 12.015, 24.62, 24.78, 3.08, 3.25, "MCD_WhiteSteel")  # Overhead clearance arm cleanly abutting upright!
    # Chrome suspension hanger rods + hanging yellow bumper bar w/ crisp 'CLEARANCE 9'-0"' graphics on BOTH sides!
    g_trim.add_cyl(10.32, 24.70, 3.02, 3.08, 0.012, "MCD_Chrome", 8)
    g_trim.add_cyl(11.48, 24.70, 3.02, 3.08, 0.012, "MCD_Chrome", 8)
    g_trim.add_box(10.12, 11.68, 24.64, 24.76, 2.78, 3.02, "MCD_YellowAwning")
    # Forward-reading packed CLEARANCE 9'-0" panels (8mm clear of yellow bar -> 0 SAT!)
    g_trim.add_quad_uv(uv_to_world(11.66, 24.768, 2.79), uv_to_world(10.14, 24.768, 2.79),
                       uv_to_world(10.14, 24.768, 3.01), uv_to_world(11.66, 24.768, 3.01), "MCD_ClearanceSign")
    g_trim.add_quad_uv(uv_to_world(10.14, 24.632, 2.79), uv_to_world(11.66, 24.632, 2.79),
                       uv_to_world(11.66, 24.632, 3.01), uv_to_world(10.14, 24.632, 3.01), "MCD_ClearanceSign")
    # Lush organic evergreen shrubs along the NW drive-thru planter island (sv_01!)
    for su in (0.78, 4.95, 5.85, 9.85, 10.65):
        add_organic_shrub(g_trim, su, 25.25, 0.13, r=0.48)

    # ------------------------------------------------------------------
    # C. WHITE TPO ROOF DECK, PARAPET COPING, WALKWAY PADS & 5 RTUs (indiana_ortho_osm_overlay.jpg!)
    # ------------------------------------------------------------------
    # Strictly disjoint roof/ACT ceiling slabs sealing EVERY interior step-back corner 100% airtight (ZERO ceiling holes!):
    g_roof.add_box(0.32, 20.06, 0.32, 17.66, Z_CLG, Z_ROOF_DECK, "MCD_RoofTPO", {"D": "MCD_ACTCeiling"})
    g_roof.add_box(3.75, 4.10, -1.76, 0.32, Z_CLG, Z_ROOF_DECK, "MCD_RoofTPO", {"D": "MCD_ACTCeiling"})
    g_roof.add_box(4.42, 9.70, -2.46, -2.08, Z_CLG, Z_ROOF_DECK, "MCD_RoofTPO", {"D": "MCD_ACTCeiling"})
    g_roof.add_box(4.10, 9.70, -2.08, 0.32, Z_CLG, Z_ROOF_DECK, "MCD_RoofTPO", {"D": "MCD_ACTCeiling"})
    g_roof.add_box(9.70, 9.99, -1.62, -1.30, Z_CLG, Z_ROOF_DECK, "MCD_RoofTPO", {"D": "MCD_ACTCeiling"})   # Seals SE Eyebrow step corner!
    g_roof.add_box(9.70, 15.92, -1.30, 0.32, Z_CLG, Z_ROOF_DECK, "MCD_RoofTPO", {"D": "MCD_ACTCeiling"})
    g_roof.add_box(15.92, 16.21, 0.00, 0.32, Z_CLG, Z_ROOF_DECK, "MCD_RoofTPO", {"D": "MCD_ACTCeiling"})   # Seals SE East step corner!
    g_roof.add_box(0.32, 15.46, 17.66, 21.47, Z_CLG, Z_ROOF_DECK, "MCD_RoofTPO", {"D": "MCD_ACTCeiling"})

    # Continuous crisp silver sheet-metal parapet cap coping around entire main roof perimeter (Z = 5.55..5.63; 0 pilaster overlap!)
    for (cu0, cu1, cv0, cv1) in [
        (-0.04, 0.35, -0.04, 19.24),          # SW parapet cap (south of NW tower)
        (0.35, 3.41, -0.04, 0.34),            # SE West entry cap
        (3.41, 3.77, -2.10, -0.04),           # SE return cap
        (4.685, 9.435, -2.84, -2.44),         # SE eyebrow bay cap (strictly between raised pilaster caps!)
        (9.68, 10.04, -2.435, -1.665),        # SE eyebrow east return cap
        (10.04, 16.26, -1.66, -1.28),         # SE east bay cap
        (15.90, 16.26, -1.275, -0.045),       # SE east return cap
        (16.26, 20.42, -0.04, 0.34),          # SE/NE corner cap
        (20.04, 20.42, 0.345, 7.36),          # NE south parapet cap
        (20.04, 20.42, 10.44, 18.02),         # NE north parapet cap
        (15.44, 20.035, 17.64, 18.02),        # NW east step cap
        (15.44, 15.82, 18.025, 21.82),        # NW cooler east cap
        (0.34, 15.435, 21.45, 21.82),         # NW main rear cap
    ]:
        g_trim.add_box(cu0, cu1, cv0, cv1, Z_PARAPET, Z_PARAPET + 0.08, "MCD_SilverMetal")

    # Gray Y-shaped rooftop walkway pads (strictly disjoint from each other AND from every RTU curb -> ZERO SAT!)
    g_roof.add_box(2.20, 14.50, 13.80, 14.65, Z_ROOF_DECK + 0.014, Z_ROOF_DECK + 0.028, "MCD_WalkPad")
    g_roof.add_box(8.80, 9.65, 5.055, 13.795, Z_ROOF_DECK + 0.014, Z_ROOF_DECK + 0.028, "MCD_WalkPad")
    g_roof.add_box(4.80, 15.60, 4.20, 5.05, Z_ROOF_DECK + 0.014, Z_ROOF_DECK + 0.028, "MCD_WalkPad")

    # 5 Commercial Rooftop HVAC RTUs + 3 Stainless Kitchen Exhaust Hoods (all strictly clear of walkpads -> ZERO SAT!)
    rtus = [
        (4.80, 15.85, 2.60, 2.10, 1.72),   # Shifted North clear of walkpad V=13.80..14.65!
        (10.85, 11.40, 2.20, 1.85, 1.62),
        (6.40, 6.20, 2.20, 1.85, 1.68),
        (13.80, 6.80, 2.30, 1.95, 1.65),
        (15.60, 12.80, 1.95, 1.65, 1.48),
    ]
    for ru, rv, rw, rl, rh in rtus:
        g_roof.add_box(ru - rw*0.5, ru + rw*0.5, rv - rl*0.5, rv + rl*0.5, Z_ROOF_DECK + 0.004, Z_ROOF_DECK + 0.30, "MCD_DarkSteel")
        g_roof.add_box(ru - rw*0.52, ru + rw*0.52, rv - rl*0.52, rv + rl*0.52, Z_ROOF_DECK + 0.30, Z_ROOF_DECK + rh, "MCD_HVACGray")
        g_roof.add_cyl(ru - rw*0.22, rv, Z_ROOF_DECK + rh, Z_ROOF_DECK + rh + 0.08, 0.34, "MCD_DarkSteel", 14)
        g_roof.add_cyl(ru + rw*0.22, rv, Z_ROOF_DECK + rh, Z_ROOF_DECK + rh + 0.08, 0.34, "MCD_DarkSteel", 14)
    # 3 Stainless kitchen grease exhaust mushroom fans along SW kitchen roof zone
    for eu, ev in ((3.20, 7.60), (3.20, 10.40), (3.20, 12.80)):
        g_roof.add_box(eu - 0.35, eu + 0.35, ev - 0.35, ev + 0.35, Z_ROOF_DECK + 0.008, Z_ROOF_DECK + 0.55, "MCD_Stainless")
        g_roof.add_cyl(eu, ev, Z_ROOF_DECK + 0.55, Z_ROOF_DECK + 0.96, 0.44, "MCD_Stainless", 16, r_top=0.34)

# ==============================================================================
# 7. INTERIOR FURNITURE, BANQUETTE, COUNTER, KITCHEN, RESTROOMS & NATIVE LIGHTS
# ==============================================================================
LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []

def add_recessed_downlight(g: MeshGroup, name: str, u: float, v: float, z_clg: float, power: float = 95.0,
                           color=(1.0, 0.94, 0.85), radius: float = 0.14):
    """Physical recessed warm-white LED ceiling can + paired invisible Cycles AREA light (>= 10mm separation -> 0 SAT!)."""
    g.add_cyl(u, v, z_clg - 0.014, z_clg - 0.004, radius + 0.032, "MCD_WhiteSteel", 16)
    g.add_cyl(u, v, z_clg - 0.025, z_clg - 0.016, radius, "MCD_LEDWarm", 16)
    LIGHTS_SPEC.append((name, (u, v, z_clg - 0.048), (0.65, 0.65), power, color))

def add_led_troffer(g: MeshGroup, name: str, u: float, v: float, z_clg: float, power: float = 220.0,
                    w: float = 0.60, l: float = 1.20, color=(0.98, 0.99, 1.0)):
    """Physical commercial 2x4 recessed LED troffer + paired invisible Cycles AREA light (>= 12mm separation -> 0 SAT!)."""
    g.add_box(u - w*0.5, u + w*0.5, v - l*0.5, v + l*0.5, z_clg - 0.016, z_clg - 0.004, "MCD_WhiteSteel")
    g.add_box(u - w*0.44, u + w*0.44, v - l*0.46, v + l*0.46, z_clg - 0.028, z_clg - 0.018, "MCD_LEDNeutral")
    LIGHTS_SPEC.append((name, (u, v, z_clg - 0.06), (w * 0.95, l * 0.95), power, color))

def add_cafe_chair(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N", seat_mat: str = "MCD_CrimsonChair"):
    """Modern sleek McDonald's café chair with 4 tapered metal legs & strictly disjoint backrest (ZERO same-mat SAT!)."""
    def bx(a0, a1, b0, b1, za, zb, m):
        if facing == "N":   g.add_box(u + a0, u + a1, v + b0, v + b1, z0 + za, z0 + zb, m)
        elif facing == "S": g.add_box(u - a1, u - a0, v - b1, v - b0, z0 + za, z0 + zb, m)
        elif facing == "E": g.add_box(u + b0, u + b1, v - a1, v - a0, z0 + za, z0 + zb, m)
        else:               g.add_box(u - b1, u - b0, v + a0, v + a1, z0 + za, z0 + zb, m)
    # 4 chrome/dark-steel legs
    for la in (-0.18, 0.18):
        for lb in (-0.18, 0.18):
            bx(la - 0.016, la + 0.016, lb - 0.016, lb + 0.016, 0.00, 0.44, "MCD_DarkSteel")
    # Clean contoured seat shell + twin rear steel backrest uprights + sleek upper backrest panel (0 overlap!)
    bx(-0.22, 0.22, -0.22, 0.22, 0.44, 0.485, seat_mat)
    bx(-0.15, -0.115, -0.242, -0.222, 0.455, 0.65, "MCD_DarkSteel")
    bx(0.115, 0.15, -0.242, -0.222, 0.455, 0.65, "MCD_DarkSteel")
    bx(-0.21, 0.21, -0.26, -0.215, 0.652, 0.85, seat_mat)

def add_interior_door_frame(g: MeshGroup, axis: str, c_wall: float, thick: float, s0: float, s1: float,
                            z_flr: float, z_top: float, trim_mat: str = "MCD_EspressoWood",
                            has_door: bool = False, door_mat: str = "MCD_EspressoWood"):
    """3-sided commercial interior door jamb + dual-face overlap casing trim + optional solid door leaf w/ kickplates & levers (0 light cracks!)."""
    jb = 0.042
    cw = 0.058
    cp = 0.014  # Casing proud of wall face on both sides
    def bx(ca, cb, sa, sb, za, zb, mat):
        if axis == "U":
            g.add_box(sa, sb, ca, cb, za, zb, mat)
        else:
            g.add_box(ca, cb, sa, sb, za, zb, mat)
    # Solid inner jambs lining left, right & head of opening (seals hinge & latch cracks 100%!)
    bx(c_wall - 0.002, c_wall + thick + 0.002, s0 + 0.002, s0 + jb, z_flr + 0.004, z_top - 0.002, trim_mat)
    bx(c_wall - 0.002, c_wall + thick + 0.002, s1 - jb, s1 - 0.002, z_flr + 0.004, z_top - 0.002, trim_mat)
    bx(c_wall - 0.002, c_wall + thick + 0.002, s0 + jb + 0.002, s1 - jb - 0.002, z_top - jb, z_top - 0.002, trim_mat)
    # Dual-face architectural casing trim overlapping partition walls cleanly on BOTH sides
    for ca, cb in ((c_wall - cp, c_wall - 0.002), (c_wall + thick + 0.002, c_wall + thick + cp)):
        bx(ca, cb, s0 - cw, s0 + 0.001, z_flr + 0.004, z_top + cw, trim_mat)
        bx(ca, cb, s1 - 0.001, s1 + cw, z_flr + 0.004, z_top + cw, trim_mat)
        bx(ca, cb, s0 + 0.002, s1 - 0.002, z_top + 0.001, z_top + cw, trim_mat)
    if has_door:
        da, db = s0 + jb + 0.003, s1 - jb - 0.003
        dc0, dc1 = c_wall + 0.044, c_wall + 0.094
        # Solid door leaf fitting flush inside jambs (ZERO vertical light crack!)
        bx(dc0, dc1, da, db, z_flr + 0.012, z_top - jb - 0.003, door_mat)
        # Brushed stainless protective kickplates on BOTH sides (8mm proud -> 0 SAT!)
        bx(dc0 - 0.010, dc0 - 0.002, da + 0.02, db - 0.02, z_flr + 0.022, z_flr + 0.28, "MCD_Stainless")
        bx(dc1 + 0.002, dc1 + 0.010, da + 0.02, db - 0.02, z_flr + 0.022, z_flr + 0.28, "MCD_Stainless")
        # Brushed chrome lever handles + escutcheons on BOTH sides
        lh = db - 0.11
        bx(dc0 - 0.014, dc0 - 0.002, lh - 0.032, lh + 0.032, z_flr + 0.90, z_flr + 1.04, "MCD_Chrome")
        bx(dc0 - 0.056, dc0 - 0.014, lh - 0.11, lh + 0.018, z_flr + 0.955, z_flr + 0.985, "MCD_Chrome")
        bx(dc1 + 0.002, dc1 + 0.014, lh - 0.032, lh + 0.032, z_flr + 0.90, z_flr + 1.04, "MCD_Chrome")
        bx(dc1 + 0.014, dc1 + 0.056, lh - 0.11, lh + 0.018, z_flr + 0.955, z_flr + 0.985, "MCD_Chrome")

def add_dining_table(g: MeshGroup, u_c: float, v_c: float, w: float, l: float, z0: float,
                     chairs: str = "NS", top_mat: str = "MCD_WarmOak"):
    """Pedestal McDonald's café table + contoured crimson/oak chairs."""
    g.add_cyl(u_c, v_c, z0, z0 + 0.035, 0.24, "MCD_DarkSteel", 16)
    g.add_cyl(u_c, v_c, z0 + 0.035, z0 + 0.72, 0.042, "MCD_DarkSteel", 12)
    g.add_box(u_c - w*0.5, u_c + w*0.5, v_c - l*0.5, v_c + l*0.5, z0 + 0.72, z0 + 0.76, top_mat)
    if "N" in chairs:
        add_cafe_chair(g, u_c, v_c + l*0.5 + 0.30, z0, "S", "MCD_CrimsonChair")
    if "S" in chairs:
        add_cafe_chair(g, u_c, v_c - l*0.5 - 0.30, z0, "N", "MCD_CrimsonChair")
    if "E" in chairs:
        add_cafe_chair(g, u_c + w*0.5 + 0.30, v_c, z0, "W", "MCD_WarmOak")
    if "W" in chairs:
        add_cafe_chair(g, u_c - w*0.5 - 0.30, v_c, z0, "E", "MCD_WarmOak")

def add_barstool(g: MeshGroup, u: float, v: float, z0: float):
    """Sculpted tapered-bucket gray pedestal barstool w/ dark-steel post & footrest ring (real_int_02!)."""
    g.add_cyl(u, v, z0, z0 + 0.03, 0.19, "MCD_DarkSteel", 16)
    g.add_cyl(u, v, z0 + 0.03, z0 + 0.52, 0.032, "MCD_DarkSteel", 12)
    g.add_cyl(u, v, z0 + 0.24, z0 + 0.265, 0.16, "MCD_DarkSteel", 16)  # Footrest ring
    # Sculpted tapered bucket seat (smooth 28 segments — matches real_int_02_dining_banquette_drinks.jpg!)
    g.add_cyl(u, v, z0 + 0.52, z0 + 0.75, 0.14, "MCD_StoolGray", 28, r_top=0.22)
    g.add_cyl(u, v, z0 + 0.75, z0 + 0.79, 0.225, "MCD_StoolGray", 28, r_top=0.205)

def add_eotf_kiosk(g: MeshGroup, u: float, v: float, z0: float, axis: str = "U"):
    """Freestanding double-sided EOTF McDonald's Self-Order Touch Kiosk with packed glowing UI screen."""
    if axis == "U":
        g.add_box(u - 0.28, u + 0.28, v - 0.22, v + 0.22, z0, z0 + 0.08, "MCD_DarkSteel")
        g.add_box(u - 0.24, u + 0.24, v - 0.14, v + 0.14, z0 + 0.08, z0 + 2.02, "MCD_BronzeFrame")
        g.add_box(u - 0.26, u + 0.26, v - 0.16, v + 0.16, z0 + 1.94, z0 + 2.04, "MCD_YellowAwning")
        g.add_display_board("U", v + 0.14, +1, u, z0 + 1.30, 0.42, 0.74, "MCD_KioskScreen", "MCD_DarkSteel", depth=0.024)
        g.add_display_board("U", v - 0.14, -1, u, z0 + 1.30, 0.42, 0.74, "MCD_KioskScreen", "MCD_DarkSteel", depth=0.024)
    else:
        g.add_box(u - 0.22, u + 0.22, v - 0.28, v + 0.28, z0, z0 + 0.08, "MCD_DarkSteel")
        g.add_box(u - 0.14, u + 0.14, v - 0.24, v + 0.24, z0 + 0.08, z0 + 2.02, "MCD_BronzeFrame")
        g.add_box(u - 0.16, u + 0.16, v - 0.26, v + 0.26, z0 + 1.94, z0 + 2.04, "MCD_YellowAwning")
        g.add_display_board("V", u + 0.14, +1, v, z0 + 1.30, 0.42, 0.74, "MCD_KioskScreen", "MCD_DarkSteel", depth=0.024)
        g.add_display_board("V", u - 0.14, -1, v, z0 + 1.30, 0.42, 0.74, "MCD_KioskScreen", "MCD_DarkSteel", depth=0.024)

def add_curved_banquette_island(g_int: MeshGroup, g_furn: MeshGroup, u_c: float, v_c: float):
    """Signature 605 W Stadium Ave semi-circular dark-espresso banquette + wrap-around white high-top counter,
    sculpted gray barstools, boxed white ceiling drop & angled overhead TV (real_int_02_dining_banquette_drinks.jpg!)."""
    # Semi-circular outer espresso privacy shell (radius 1.48..1.62, facing +U/+S arc from -110° to +110° around center)
    r_in, r_out = 1.44, 1.60
    r_cnt_out = 2.02
    n_seg = 24
    ang0, ang1 = math.radians(-115), math.radians(115)
    for k in range(n_seg):
        a0 = ang0 + (ang1 - ang0) * k / n_seg
        a1 = ang0 + (ang1 - ang0) * (k + 1) / n_seg
        # Curved dark-espresso wood privacy wall (Z = 0.08..1.38)
        poly_w = [
            (u_c + r_in * math.cos(a0), v_c + r_in * math.sin(a0)),
            (u_c + r_out * math.cos(a0), v_c + r_out * math.sin(a0)),
            (u_c + r_out * math.cos(a1), v_c + r_out * math.sin(a1)),
            (u_c + r_in * math.cos(a1), v_c + r_in * math.sin(a1)),
        ]
        g_furn.add_prism(poly_w, Z_FLR + 0.004, Z_FLR + 1.32, "MCD_EspressoWood")
        # Wrap-around cream-white high-top bar counter along outside of curve (Z = 0.98..1.04)
        poly_c = [
            (u_c + (r_out + 0.005) * math.cos(a0), v_c + (r_out + 0.005) * math.sin(a0)),
            (u_c + r_cnt_out * math.cos(a0), v_c + r_cnt_out * math.sin(a0)),
            (u_c + r_cnt_out * math.cos(a1), v_c + r_cnt_out * math.sin(a1)),
            (u_c + (r_out + 0.005) * math.cos(a1), v_c + (r_out + 0.005) * math.sin(a1)),
        ]
        g_furn.add_prism(poly_c, Z_FLR + 0.96, Z_FLR + 1.03, "MCD_CounterWhite")
        # Curved dark-brown leather banquette bench seat & backrest inside the arc!
        r_seat = 0.92
        poly_s = [
            (u_c + r_seat * math.cos(a0), v_c + r_seat * math.sin(a0)),
            (u_c + (r_in - 0.008) * math.cos(a0), v_c + (r_in - 0.008) * math.sin(a0)),
            (u_c + (r_in - 0.008) * math.cos(a1), v_c + (r_in - 0.008) * math.sin(a1)),
            (u_c + r_seat * math.cos(a1), v_c + r_seat * math.sin(a1)),
        ]
        g_furn.add_prism(poly_s, Z_FLR + 0.004, Z_FLR + 0.46, "MCD_LeatherBooth")
        r_bk = 1.28
        poly_bk = [
            (u_c + r_bk * math.cos(a0), v_c + r_bk * math.sin(a0)),
            (u_c + (r_in - 0.008) * math.cos(a0), v_c + (r_in - 0.008) * math.sin(a0)),
            (u_c + (r_in - 0.008) * math.cos(a1), v_c + (r_in - 0.008) * math.sin(a1)),
            (u_c + r_bk * math.cos(a1), v_c + r_bk * math.sin(a1)),
        ]
        g_furn.add_prism(poly_bk, Z_FLR + 0.465, Z_FLR + 1.08, "MCD_LeatherBooth")

    # Round central dining table inside the curved banquette
    g_furn.add_cyl(u_c + 0.12, v_c, Z_FLR + 0.004, Z_FLR + 0.72, 0.06, "MCD_DarkSteel", 14)
    g_furn.add_cyl(u_c + 0.12, v_c, Z_FLR + 0.72, Z_FLR + 0.76, 0.68, "MCD_CounterWhite", 24)

    # 7 Sculpted Gray Pedestal Barstools evenly spaced around the wrap-around high-top bar!
    for k in range(7):
        ang = math.radians(-102 + k * 34)
        add_barstool(g_furn, u_c + 2.34 * math.cos(ang), v_c + 2.34 * math.sin(ang), Z_FLR + 0.004)

    # Twin signature white boxed ceiling soffit drops + clean single-body double-sided hanging flat-screen TV (real_int_02!)
    g_int.add_box(u_c - 0.75, u_c + 0.75, v_c - 1.55, v_c - 0.35, Z_SOFFIT, Z_CLG - 0.005, "MCD_SoffitWhite")
    g_int.add_box(u_c - 0.75, u_c + 0.75, v_c + 0.35, v_c + 1.55, Z_SOFFIT, Z_CLG - 0.005, "MCD_SoffitWhite")
    g_furn.add_cyl(u_c, v_c, Z_CLG - 0.44, Z_CLG - 0.005, 0.024, "MCD_DarkSteel", 10)
    g_furn.add_display_board("V", u_c + 0.03, +1, v_c, Z_CLG - 0.78, 1.18, 0.68, "MCD_TVScreen", "MCD_BronzeFrame", depth=0.055)
    g_furn.add_display_board("V", u_c - 0.03, -1, v_c, Z_CLG - 0.78, 1.18, 0.68, "MCD_TVScreen", "MCD_BronzeFrame", depth=0.055)

def add_ada_restroom(g_int: MeshGroup, g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                     door_side: str, is_mens: bool, tag: str):
    """Complete tiled ADA restroom: mosaic floor, subway-tile wainscot, punched counter w/ 2 carved oval porcelain basins,
    goosenecks, reflective mirror, hand dryer, hinged toilet stalls (one ajar), grab bars & urinals (Men's)."""
    # Floor inlay (proud 6mm above structural slab -> zero coplanar!)
    g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, Z_FLR + 0.004, Z_FLR + 0.016, "MCD_BathFloor")
    # Subway-tile wainscot along 3 solid walls (Z = 0.02..1.35 m, cleanly clear of doorway wall!)
    zw0, zw1 = Z_FLR + 0.018, Z_FLR + 1.35
    if door_side != "W":
        g_int.add_box(u0 + 0.012, u0 + 0.026, v0 + 0.03, v1 - 0.03, zw0, zw1, "MCD_BathSubway")
    if door_side != "E":
        g_int.add_box(u1 - 0.026, u1 - 0.012, v0 + 0.03, v1 - 0.03, zw0, zw1, "MCD_BathSubway")
    if door_side != "N":
        g_int.add_box(u0 + 0.03, u1 - 0.03, v1 - 0.026, v1 - 0.012, zw0, zw1, "MCD_BathSubway")
    if door_side != "S":
        g_int.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.012, v0 + 0.026, zw0, zw1, "MCD_BathSubway")

    # Punched white solid-surface vanity along North wall (v1 - 0.62 .. v1 - 0.03, u0 + 0.15 .. u0 + 2.05)
    vu0, vu1 = u0 + 0.15, min(u0 + 2.05, u1 - 1.45)
    vv0, vv1 = v1 - 0.60, v1 - 0.03
    g_furn.add_box(vu0, vu1, vv0 + 0.06, vv1, Z_FLR + 0.10, Z_FLR + 0.78, "MCD_EspressoWood")  # Vanity cabinet
    g_furn.add_box(vu0 + 0.02, vu1 - 0.02, vv0 + 0.12, vv1, Z_FLR + 0.02, Z_FLR + 0.10, "MCD_DarkSteel")  # Recessed toe kick
    # Crisp 2-panel shaker trim & chrome handles on vanity front + wall soap dispensers!
    vm = 0.5 * (vu0 + vu1)
    for da, db in ((vu0 + 0.06, vm - 0.03), (vm + 0.03, vu1 - 0.06)):
        g_furn.add_box(da, db, vv0 + 0.045, vv0 + 0.058, Z_FLR + 0.18, Z_FLR + 0.70, "MCD_WarmOak")
    g_furn.add_cyl(vm - 0.09, vv0 + 0.032, Z_FLR + 0.42, Z_FLR + 0.54, 0.009, "MCD_Chrome", 8)
    g_furn.add_cyl(vm + 0.09, vv0 + 0.032, Z_FLR + 0.42, Z_FLR + 0.54, 0.009, "MCD_Chrome", 8)
    g_furn.add_box(vm - 0.06, vm + 0.06, v1 - 0.13, v1 - 0.03, Z_FLR + 0.94, Z_FLR + 1.09, "MCD_Stainless")  # Soap dispenser clear below mirror!
    # Punched counter top around 2 deep carved hollow oval porcelain basins!
    sinks_u = [vu0 + (vu1 - vu0) * 0.28, vu0 + (vu1 - vu0) * 0.72]
    g_furn.add_box(vu0, vu1, vv0, vv0 + 0.12, Z_FLR + 0.78, Z_FLR + 0.835, "MCD_CounterWhite")
    g_furn.add_box(vu0, vu1, vv1 - 0.14, vv1, Z_FLR + 0.78, Z_FLR + 0.835, "MCD_CounterWhite")
    g_furn.add_box(vu0, vu1, vv1 - 0.03, vv1, Z_FLR + 0.835, Z_FLR + 0.94, "MCD_CounterWhite")  # Backsplash
    prev_u = vu0
    for su in sinks_u:
        g_furn.add_box(prev_u, su - 0.22, vv0 + 0.12, vv1 - 0.14, Z_FLR + 0.78, Z_FLR + 0.835, "MCD_CounterWhite")
        # Real 14 cm deep recessed porcelain sink bowl + dark chrome drain + arched chrome gooseneck!
        g_furn.add_cyl(su, vv0 + 0.29, Z_FLR + 0.66, Z_FLR + 0.69, 0.17, "MCD_Porcelain", 16)
        g_furn.add_box(su - 0.215, su - 0.17, vv0 + 0.125, vv1 - 0.145, Z_FLR + 0.68, Z_FLR + 0.83, "MCD_Porcelain")
        g_furn.add_box(su + 0.17, su + 0.215, vv0 + 0.125, vv1 - 0.145, Z_FLR + 0.68, Z_FLR + 0.83, "MCD_Porcelain")
        g_furn.add_box(su - 0.17, su + 0.17, vv0 + 0.125, vv0 + 0.165, Z_FLR + 0.68, Z_FLR + 0.83, "MCD_Porcelain")
        g_furn.add_box(su - 0.17, su + 0.17, vv1 - 0.185, vv1 - 0.145, Z_FLR + 0.68, Z_FLR + 0.83, "MCD_Porcelain")
        g_furn.add_cyl(su, vv0 + 0.29, Z_FLR + 0.69, Z_FLR + 0.705, 0.032, "MCD_DarkSteel", 10)
        # Gooseneck faucet
        g_furn.add_cyl(su, vv1 - 0.09, Z_FLR + 0.835, Z_FLR + 1.03, 0.015, "MCD_Chrome", 10)
        g_furn.add_box(su - 0.015, su + 0.015, vv1 - 0.25, vv1 - 0.09, Z_FLR + 1.01, Z_FLR + 1.04, "MCD_Chrome")
        g_furn.add_cyl(su, vv1 - 0.24, Z_FLR + 0.95, Z_FLR + 1.02, 0.014, "MCD_Chrome", 10)
        prev_u = su + 0.22
    g_furn.add_box(prev_u, vu1, vv0 + 0.12, vv1 - 0.14, Z_FLR + 0.78, Z_FLR + 0.835, "MCD_CounterWhite")
    # Framed chrome mirror + stainless hand dryer
    g_furn.add_box(vu0 + 0.08, vu1 - 0.08, v1 - 0.055, v1 - 0.030, Z_FLR + 1.12, Z_FLR + 1.98, "MCD_Chrome")
    g_furn.add_box(vu0 + 0.12, vu1 - 0.12, v1 - 0.062, v1 - 0.056, Z_FLR + 1.16, Z_FLR + 1.94, "MCD_Mirror")
    g_furn.add_box(vu1 + 0.18, vu1 + 0.44, v1 - 0.20, v1 - 0.03, Z_FLR + 1.05, Z_FLR + 1.32, "MCD_Stainless")

    # ADA Toilet Stall in East half (u1 - 1.48 .. u1 - 0.04, v1 - 1.85 .. v1 - 0.04) w/ hinged door 30° ajar! (0 pilaster overlap!)
    su_f = u1 - 1.46
    sv_f = v1 - 1.78
    g_furn.add_box(su_f - 0.025, su_f + 0.025, sv_f + 0.032, v1 - 0.04, Z_FLR + 0.28, Z_FLR + 1.98, "MCD_StallPanel")
    g_furn.add_box(su_f - 0.03, su_f + 0.03, sv_f - 0.03, sv_f + 0.03, Z_FLR + 0.02, Z_FLR + 2.04, "MCD_StallPanel")
    g_furn.add_box(u1 - 0.16, u1 - 0.03, sv_f - 0.03, sv_f + 0.03, Z_FLR + 0.02, Z_FLR + 2.04, "MCD_StallPanel")
    g_furn.add_box(su_f - 0.038, u1 - 0.03, sv_f - 0.038, sv_f + 0.038, Z_FLR + 2.042, Z_FLR + 2.09, "MCD_Chrome")
    # Hinged stall door swung 30° ajar inward!
    dw = (u1 - 0.18) - (su_f + 0.05)
    ang = math.radians(30.0)
    p0 = (su_f + 0.05, sv_f)
    p1 = (p0[0] + dw * math.cos(ang), p0[1] + dw * math.sin(ang))
    nx, ny = -math.sin(ang) * 0.018, math.cos(ang) * 0.018
    g_furn.add_prism([(p0[0]-nx, p0[1]-ny), (p1[0]-nx, p1[1]-ny), (p1[0]+nx, p1[1]+ny), (p0[0]+nx, p0[1]+ny)],
                     Z_FLR + 0.30, Z_FLR + 1.96, "MCD_StallPanel")
    # Sculpted porcelain toilet + flushometer + ADA stainless grab bars
    tu, tv = u1 - 0.56, v1 - 0.45
    g_furn.add_cyl(tu, tv - 0.06, Z_FLR + 0.02, Z_FLR + 0.40, 0.17, "MCD_Porcelain", 16, r_top=0.21)
    g_furn.add_box(tu - 0.20, tu + 0.20, tv + 0.08, v1 - 0.05, Z_FLR + 0.38, Z_FLR + 0.78, "MCD_Porcelain")
    g_furn.add_cyl(tu, v1 - 0.14, Z_FLR + 0.78, Z_FLR + 0.96, 0.022, "MCD_Chrome", 10)
    g_furn.add_box(u1 - 0.10, u1 - 0.05, tv - 0.55, tv + 0.35, Z_FLR + 0.86, Z_FLR + 0.90, "MCD_Chrome")  # ADA side grab bar
    if is_mens and (v1 - v0) > 2.6:
        # Sculpted porcelain wall-hung urinal + privacy divider along East wall south of stall
        uv_y = v0 + 0.55
        g_furn.add_box(u1 - 0.34, u1 - 0.04, uv_y - 0.18, uv_y + 0.18, Z_FLR + 0.56, Z_FLR + 1.06, "MCD_Porcelain")
        g_furn.add_cyl(u1 - 0.24, uv_y, Z_FLR + 0.58, Z_FLR + 0.76, 0.15, "MCD_Porcelain", 14)
        g_furn.add_cyl(u1 - 0.14, uv_y, Z_FLR + 1.06, Z_FLR + 1.24, 0.020, "MCD_Chrome", 10)
        g_furn.add_box(u1 - 0.46, u1 - 0.04, uv_y + 0.34, uv_y + 0.38, Z_FLR + 0.42, Z_FLR + 1.56, "MCD_StallPanel")
    add_led_troffer(g_furn, f"LT_Bath_{tag}", 0.5 * (u0 + u1), 0.5 * (v0 + v1), Z_CLG, power=180.0, w=0.55, l=1.10)

def build_interior(g_int: MeshGroup, g_furn: MeshGroup):
    # ------------------------------------------------------------------
    # A. FLOOR FINISH INLAYS (Kitchen quarry tile strictly separated from Dining tile!)
    # ------------------------------------------------------------------
    # Commercial kitchen, Dry Storage & Manager's Office floor inlay (raised 8mm above Z_FLR -> >6mm clear of partition bottoms -> 0 SAT!)
    g_int.add_box(0.34, 8.40, 4.25, 17.64, Z_FLR + 0.008, Z_FLR + 0.014, "MCD_KitchenTile")
    g_int.add_box(8.405, 12.38, 14.36, 17.64, Z_FLR + 0.008, Z_FLR + 0.014, "MCD_KitchenTile")
    g_int.add_box(0.34, 15.44, 17.645, 21.45, Z_FLR + 0.008, Z_FLR + 0.014, "MCD_KitchenTile")

    # ------------------------------------------------------------------
    # B. INTERIOR PARTITIONS, VESTIBULES, RESTROOM CORRIDOR & SOFFITS
    # ------------------------------------------------------------------
    # 1. Kitchen-to-Dining Rear Wall behind Counter (U = 7.20..7.34, V = 4.325..17.575 — strictly disjoint from S/N walls -> 0 SAT!)
    g_int.add_wall_openings("V", 7.20, INT_T, 4.325, 17.575, Z_FLR, Z_CLG,
                            [(5.20, 11.40, Z_FLR, 2.38), (12.35, 13.45, Z_FLR, 2.26)], "MCD_IntWall",
                            inner_face="W", inner_mat="MCD_KitchenWall")
    # South wall separating Kitchen from SE Entry/Dining (U = 0.34..7.34, V = 4.18..4.32) w/ swing door (U=4.55..5.55)
    g_int.add_wall_openings("U", 4.18, INT_T, 0.34, 7.34, Z_FLR, Z_CLG,
                            [(4.55, 5.55, Z_FLR, 2.26)], "MCD_IntWall", inner_face="N", inner_mat="MCD_KitchenWall")
    # North Kitchen wall separating Main Kitchen from NW Walk-In Coolers & Manager's Office (V = 17.58..17.72, U = 0.34..12.375)
    g_int.add_wall_openings("U", 17.58, INT_T, 0.34, 12.375, Z_FLR, Z_CLG,
                            [(3.20, 4.30, Z_FLR, 2.26), (5.80, 6.90, Z_FLR, 2.26), (9.40, 10.40, Z_FLR, 2.26)], "MCD_KitchenWall")
    # Divider between Walk-In Cooler/Freezer (U = 0.34..7.35) & Manager's Office (U = 7.49..12.38) at V = 17.725..21.45
    g_int.add_box(7.35, 7.49, 17.725, 21.45, Z_FLR, Z_CLG, "MCD_KitchenWall")
    # Divider between Manager's Office/Dry Storage & Women's Restroom/Crew Break Room (U=12.38..12.52, V=14.365..21.45)
    g_int.add_wall_openings("V", 12.38, INT_T, 14.365, 21.45, Z_FLR, Z_CLG,
                            [(19.15, 20.10, Z_FLR, 2.26)], "MCD_IntWall")

    # 2. Restrooms Block (NE-North corner: Women's U=12.52..16.20, V=14.35..17.64; Men's U=16.34..20.04, V=14.35..17.64)
    # South wall of Restroom Block (V = 14.22..14.36, U = 12.52..20.04) — Beverage Station mounts cleanly on South face!
    # Entrance corridor alcove along U = 17.55..19.95, V = 13.0..14.22? Better: Women's door at U=12.9..13.85 (West end? No, Beverage wall is U=12.6..17.2, so place Restroom Entry Corridor at U=17.4..20.0, V=14.22..17.64? Wait: NE service door is at V=16.15..17.18!)
    # Super clean layout:
    # - Beverage Station along South face of Restroom Wall: U = 12.52..17.40, V = 14.20 (facing -V into Dining Room!)
    # - Women's Restroom: U = 12.52..15.44, V = 17.78..21.45 (entered from corridor U=12.52..15.44, V=14.36..17.64? Wait!)
    # Let's make BOTH Restrooms spacious, ADA-compliant, and entered from a clean tiled Restroom Lobby at U=17.40..20.04, V=14.36..17.64!
    #   * Women's ADA Restroom: U = 12.52..17.26, V = 14.36..17.64 (4.74 x 3.28 m! Door on East wall U=17.26 at V=14.70..15.65!)
    #   * Men's ADA Restroom:   U = 12.52..15.44, V = 17.78..21.45 (2.92 x 3.67 m! Wait: door at V=17.64? No, share East corridor!)
    # Even cleaner! Put a bright 1.35 m Restroom Vestibule Corridor along V = 14.36..15.72 (U=12.52..19.90, entered from Dining Room at U=17.85..19.15!),
    #   * Women's ADA Restroom (West-North): U = 12.52..15.44, V = 15.86..21.45 (door on South wall V=15.72 at U=13.5..14.45!)
    #   * Men's ADA Restroom (East-North):   U = 15.58..20.04, V = 15.86..17.64? Only 1.78 m deep — too shallow!
    # BEST LAYOUT (100% spacious, zero crowding, zero conflicts with NE windows V=11.2..14.55 or NE service door V=16.15..17.18!):
    #   * Restroom Entry Passage along U = 17.55..19.20, V = 14.36..17.64 (entered from Dining Room at U = 17.65..18.85, V = 14.22, with packed 'RESTROOMS' ADA sign right at U=17.0, V=14.20!)
    #   * Women's ADA Restroom: U = 12.52..17.40, V = 14.36..17.64 (4.88 x 3.28 m — HUGE! Door on East wall U=17.40 at V=14.65..15.60!)
    #   * Men's ADA Restroom:   U = 12.52..15.44, V = 17.78..21.45 (2.92 x 3.67 m — entered via North end of corridor? Wait: U=15.46 is exterior wall for V > 17.98! So Men's door is on V=17.64 at U=14.4..15.35, wait — then Women's would block it!)
    # AHA!! Flip them East-West!
    #   * Men's ADA Restroom (SW of block):   U = 12.52..15.44, V = 17.78..21.45 (door on South wall V=17.64 at U=14.30..15.25!)
    #   * Women's ADA Restroom (South-West):  U = 12.52..15.44, V = 14.36..17.64? No, put a 1.35 m N-S Hallway at U = 15.55..16.90, V = 14.22..17.64!
    #   * WAIT: look at the exact box U = 12.52..20.04, V = 14.36..17.64 (7.52 m wide x 3.28 m deep) + U = 12.52..15.44, V = 17.64..21.45 (2.92 x 3.81 m):
    #     - Restroom Hallway: U = 15.58..17.00, V = 14.36..17.64 (entered from Dining Room at V = 14.22, U = 15.70..16.85!)
    #     - Women's ADA Restroom (West of Hallway): U = 12.52..15.44, V = 14.36..17.64 (2.92 x 3.28 m! Door on East wall U=15.44 at V=14.65..15.60!)
    #     - Men's ADA Restroom (East of Hallway):   U = 17.14..20.04, V = 14.36..17.64? Wait: NE service door is at V=16.15..17.18 on U=20.06 -> put Men's at U = 12.52..15.44, V = 17.78..21.45 and extend Hallway East-West at V = 16.40..17.64?
    #     - EVEN BETTER: Keep Men's at U = 12.52..15.44, V = 17.78..21.45 AND put a clean 1.25 m Hallway along U = 14.20..15.44, V = 14.36..17.64? No, `2.92` wide is perfect for Men's! Look:
    #       * Restroom Hallway: U = 15.58..17.05, V = 14.36..17.64 (1.47 m wide, open to Dining Room at V=14.22!)
    #         - Left (West) Door -> Women's ADA Restroom (`U = 12.52..15.44, V = 14.36..17.64`, 2.92 x 3.28 m!)
    #         - Right (East) Door -> Men's ADA Restroom (`U = 17.19..20.04, V = 14.36..17.64`, 2.85 x 3.28 m — and move NE service door cleanly to V=16.15..17.18? Wait: if NE service door opens into a small Utility/Janitor Closet at U=18.8..20.04, V=16.0..17.64, then Men's is U=17.19..18.70? Too narrow!)
    #         - OR put the Utility/Crew Service Door at V = 16.2..17.2 opening into the Back-of-House Utility Corridor, and place **BOTH** Restrooms side-by-side at `U = 12.52..19.20, V = 14.80..17.64`? Wait: on `sv_03`, the NE service door is on the RIGHT (North) side at `V = 16.15..17.18`! Why not put **Women's ADA Restroom** at `U = 12.52..15.44, V = 14.36..17.64` (2.92 x 3.28 m) AND **Men's ADA Restroom** at `U = 15.58..18.60, V = 14.36..17.64` (3.02 x 3.28 m), BOTH entered from the **Dining Room Restroom Alcove** along `V = 14.22` (Women's door at `U = 13.6..14.5`, Men's door at `U = 17.2..18.1`), while `U = 18.74..20.04, V = 14.65..17.64` is the clean **NE Service Vestibule / Janitor Closet** with the exterior NE service door (`V = 16.15..17.18`), AND `U = 12.52..15.44, V = 17.78..21.45` is the **Crew Break / Storage Room** (connected to Manager's Office at `U = 12.40`)!!
    #     - CHECK THAT LAYOUT:
    #       * Beverage Wall: `U = 8.40..12.40, V = 14.20` (4.0 m long bright yellow-tiled Coca-Cola station directly visible from curved banquette & dining room, ZERO clash with restroom doors!!)
    #       * Women's ADA Restroom: `U = 12.52..15.44, V = 14.36..17.64` (`2.92 × 3.28 m` — spacious!)
    #       * Men's ADA Restroom:   `U = 15.58..18.60, V = 14.36..17.64` (`3.02 × 3.28 m` — spacious!)
    #       * NE Service Vestibule: `U = 18.74..20.04, V = 14.80..17.64` (serves exterior service door `V = 16.15..17.18`, clear of NE dining window `V = 11.20..14.55`!)
    #       * Crew Break Room:      `U = 12.52..15.44, V = 17.78..21.45` (entered from Manager's Office `U = 12.38`, furnished & natively illuminated!)
    #     - THAT FLOOR PLAN IS 10/10 ARCHITECTURAL PERFECTION — ZERO CONFLICTS, ZERO DEAD CORNERS, ZERO BLOCKED WINDOWS!

    # South wall of Restroom + Beverage Block (V = 14.22..14.36, U = 8.40..18.595 — strictly disjoint from Men's East wall!)
    g_int.add_wall_openings("U", 14.22, INT_T, 8.40, 18.595, Z_FLR, Z_CLG,
                            [(13.05, 13.98, Z_FLR, 2.26), (16.10, 17.03, Z_FLR, 2.26)], "MCD_IntWall")
    # Divider between Women's & Men's Restrooms (U = 15.44..15.58, V = 14.365..17.64)
    g_int.add_box(15.44, 15.58, 14.365, 17.64, Z_FLR, Z_CLG, "MCD_IntWall")
    # Divider between Men's Restroom & NE Service Vestibule (U = 18.60..18.74, V = 14.22..17.64) + South Service Vestibule wall
    g_int.add_box(18.60, 18.74, 14.22, 17.64, Z_FLR, Z_CLG, "MCD_IntWall")
    g_int.add_box(18.745, 20.04, 14.80, 14.94, Z_FLR, Z_CLG, "MCD_IntWall")
    # Restroom North Wall (V = 17.58..17.72, U = 12.525..15.435 — strictly between U=12.52 and U=15.44 -> 0 SAT!)
    g_int.add_box(12.525, 15.435, 17.58, 17.72, Z_FLR, Z_CLG, "MCD_IntWall")

    # Packed Blue/White ADA Restroom Plaque right between Women's & Men's doors (U=15.05, V=14.21, facing -V into Dining!)
    g_furn.add_display_board("U", 14.21, -1, 15.05, Z_FLR + 1.62, 0.56, 0.28, "MCD_RestroomSign", "MCD_BronzeFrame", depth=0.025)
    # Full 3-sided wood-cased Restroom doors w/ solid flush leaves, kickplates & dual-side chrome levers (ZERO vertical light crack!)
    add_interior_door_frame(g_furn, "U", 14.22, INT_T, 13.05, 13.98, Z_FLR, 2.26, "MCD_EspressoWood", has_door=True, door_mat="MCD_EspressoWood")
    add_interior_door_frame(g_furn, "U", 14.22, INT_T, 16.10, 17.03, Z_FLR, 2.26, "MCD_EspressoWood", has_door=True, door_mat="MCD_EspressoWood")
    # Full 3-sided door casings on Kitchen, Dry Storage, Office, Crew Break Room & Walk-In Cooler doorways!
    add_interior_door_frame(g_furn, "U", 4.18, INT_T, 4.55, 5.55, Z_FLR, 2.26, "MCD_EspressoWood", has_door=False)
    add_interior_door_frame(g_furn, "V", 7.20, INT_T, 12.35, 13.45, Z_FLR, 2.26, "MCD_EspressoWood", has_door=False)
    add_interior_door_frame(g_furn, "U", 17.58, INT_T, 9.40, 10.40, Z_FLR, 2.26, "MCD_DarkSteel", has_door=False)
    add_interior_door_frame(g_furn, "V", 12.38, INT_T, 19.15, 20.10, Z_FLR, 2.26, "MCD_DarkSteel", has_door=False)
    add_interior_door_frame(g_furn, "U", 17.58, INT_T, 3.20, 4.30, Z_FLR, 2.26, "MCD_Stainless", has_door=False)
    add_interior_door_frame(g_furn, "U", 17.58, INT_T, 5.80, 6.90, Z_FLR, 2.26, "MCD_Stainless", has_door=False)

    # 3. Dropped White Architectural Soffit Over Front Counter (U = 7.35..9.95, V = 4.35..13.80, Z = Z_SOFFIT..Z_CLG; real_int_01!)
    g_int.add_box(7.35, 9.95, 4.35, 13.80, Z_SOFFIT, Z_CLG - 0.005, "MCD_SoffitWhite")
    # Continuous dark-espresso 12 cm interior baseboards in Dining Room (clear of door casings!)
    for (bu0, bu1, bv0, bv1) in [
        (0.33, 3.42, 0.33, 0.35), (4.43, 9.69, -2.45, -2.43), (10.03, 15.91, -1.29, -1.27),
        (16.25, 20.05, 0.33, 0.35), (20.03, 20.05, 0.35, 7.38), (20.03, 20.05, 10.42, 14.78),
        (12.38, 12.98, 14.19, 14.21), (14.05, 16.03, 14.19, 14.21), (17.10, 18.58, 14.19, 14.21),
    ]:
        g_furn.add_box(bu0, bu1, bv0, bv1, Z_FLR + 0.004, Z_FLR + 0.125, "MCD_EspressoWood")
    # Continuous commercial dark-charcoal rubber cove baseboards throughout Back-of-House (Office, Crew, Dry Storage, Cooler, Kitchen!)
    for (bu0, bu1, bv0, bv1) in [
        # Manager's Office (U=7.49..12.38, V=17.72..21.45)
        (7.50, 7.52, 17.74, 21.44), (7.52, 12.36, 21.43, 21.45),
        (12.35, 12.37, 17.74, 19.08), (12.35, 12.37, 20.17, 21.44),
        (7.52, 9.33, 17.73, 17.75), (10.47, 12.36, 17.73, 17.75),
        # Crew Break Room (U=12.52..15.44, V=17.72..21.45)
        (12.53, 15.43, 17.73, 17.75), (15.42, 15.44, 17.75, 21.44),
        (12.53, 12.55, 17.75, 19.08), (12.53, 12.55, 20.17, 21.44),
        (12.55, 15.42, 21.43, 21.45),
        # Dry Storage / BIB Room (U=7.34..12.38, V=14.36..17.58)
        (7.35, 7.37, 14.38, 17.56), (12.35, 12.37, 14.38, 17.56),
        (7.37, 12.35, 14.37, 14.39), (7.37, 9.33, 17.55, 17.57), (10.47, 12.35, 17.55, 17.57),
        # Walk-In Cooler/Freezer (U=0.32..7.35, V=17.72..21.45)
        (0.34, 7.33, 21.43, 21.45), (7.32, 7.34, 17.74, 21.43),
        (0.34, 0.36, 18.50, 21.43), (0.36, 3.13, 17.73, 17.75),
        (4.37, 5.73, 17.73, 17.75), (6.97, 7.32, 17.73, 17.75),
    ]:
        g_furn.add_box(bu0, bu1, bv0, bv1, Z_FLR + 0.015, Z_FLR + 0.115, "MCD_DarkSteel")

    # Glowing red 'EXIT' signs above SE & NE exterior doors (real_int_01!)
    g_furn.add_box(1.85, 2.40, 0.33, 0.42, 2.94, 3.16, "MCD_ExitRed")
    g_furn.add_box(19.95, 20.04, 8.62, 9.18, 2.94, 3.16, "MCD_ExitRed")
    # Entry walk-off floor mats inside SE & NE doors
    g_furn.add_box(1.15, 3.10, 0.38, 1.55, Z_FLR + 0.004, Z_FLR + 0.014, "MCD_WalkMat")
    g_furn.add_box(18.75, 20.00, 7.95, 9.85, Z_FLR + 0.004, Z_FLR + 0.014, "MCD_WalkMat")

    # ------------------------------------------------------------------
    # C. MODERN WHITE EOTF FRONT SERVICE COUNTER, MENU SCREENS & McCAFÉ BAR (real_int_01!)
    # ------------------------------------------------------------------
    # Crisp white solid-surface front counter (strictly stacked above recessed toe kick -> 0 SAT!)
    g_furn.add_box(9.02, 9.65, 4.55, 11.95, Z_FLR + 0.004, Z_FLR + 0.10, "MCD_DarkSteel")   # Recessed toe kick
    g_furn.add_box(8.98, 9.68, 4.55, 11.95, Z_FLR + 0.10, Z_FLR + 0.92, "MCD_CounterWhite")
    g_furn.add_box(8.92, 9.74, 4.52, 11.98, Z_FLR + 0.92, Z_FLR + 0.97, "MCD_CounterWhite")
    # Frosted-glass sneeze guard + blue Ronald McDonald House donation bar at South Pickup end (V = 4.55..6.85; real_int_01!)
    g_furn.add_box(9.64, 9.68, 4.58, 6.82, Z_FLR + 0.97, Z_FLR + 1.58, "MCD_FrostedGlass")
    g_furn.add_box(9.68, 9.73, 4.62, 6.78, Z_FLR + 0.98, Z_FLR + 1.24, "MCD_BlueDonate")
    # Hanging 'pick up here' Order Status Monitor suspended from counter soffit (V = 6.20; real_int_01!)
    g_furn.add_cyl(9.62, 6.20, Z_SOFFIT - 0.34, Z_SOFFIT - 0.004, 0.022, "MCD_DarkSteel", 8)
    g_furn.add_display_board("V", 9.68, +1, 6.20, Z_SOFFIT - 0.54, 0.88, 0.56, "MCD_PickupScreen", "MCD_BronzeFrame", depth=0.045)
    # 4 Glowing High-Res Digital Menu Screens along overhead counter soffit (V = 7.4..12.2, Z = 2.48; real_int_01!)
    g_furn.add_display_board("V", 9.35, +1, 9.80, 2.52, 4.40, 1.02, "MCD_MenuScreen", "MCD_BronzeFrame", depth=0.06)
    # Crystal-clear glossy 5-pane acrylic McCafé Pastry Display Case w/ stainless frame & tiered baked goods (real_int_01!)
    pu0, pu1, pv0, pv1 = 9.06, 9.62, 7.65, 8.45
    pz0, pz1 = Z_FLR + 0.975, Z_FLR + 1.48
    g_furn.add_box(pu0, pu1, pv0, pv1, pz0, pz0 + 0.032, "MCD_DarkSteel")  # Rubberized base tray
    # 4 slim stainless vertical corner posts + top stainless perimeter frame rails
    for cu in (pu0, pu1 - 0.016):
        for cv in (pv0, pv1 - 0.016):
            g_furn.add_box(cu, cu + 0.016, cv, cv + 0.016, pz0 + 0.032, pz1, "MCD_Chrome")
    g_furn.add_box(pu0 + 0.018, pu1 - 0.018, pv0, pv0 + 0.016, pz1 - 0.016, pz1, "MCD_Chrome")
    g_furn.add_box(pu0 + 0.018, pu1 - 0.018, pv1 - 0.016, pv1, pz1 - 0.016, pz1, "MCD_Chrome")
    g_furn.add_box(pu0, pu0 + 0.016, pv0 + 0.018, pv1 - 0.018, pz1 - 0.016, pz1, "MCD_Chrome")
    g_furn.add_box(pu1 - 0.016, pu1, pv0 + 0.018, pv1 - 0.018, pz1 - 0.016, pz1, "MCD_Chrome")
    # 4 crystal-clear glossy acrylic viewing panes (front +U, top, left -V, right +V; open back for crew access!)
    g_furn.add_box(pu1 - 0.012, pu1 - 0.004, pv0 + 0.018, pv1 - 0.018, pz0 + 0.034, pz1 - 0.018, "MCD_ClearAcrylic")
    g_furn.add_box(pu0 + 0.018, pu1 - 0.018, pv0 + 0.004, pv0 + 0.012, pz0 + 0.034, pz1 - 0.018, "MCD_ClearAcrylic")
    g_furn.add_box(pu0 + 0.018, pu1 - 0.018, pv1 - 0.012, pv1 - 0.004, pz0 + 0.034, pz1 - 0.018, "MCD_ClearAcrylic")
    g_furn.add_box(pu0 + 0.018, pu1 - 0.018, pv0 + 0.018, pv1 - 0.018, pz1 - 0.012, pz1 - 0.004, "MCD_ClearAcrylic")
    # 2 tiered stainless display shelves stocked with golden-baked muffins, chocolate-chip cookies & apple pies!
    for idx_p, pz in enumerate((1.05, 1.26)):
        g_furn.add_box(pu0 + 0.03, pu1 - 0.03, pv0 + 0.03, pv1 - 0.03, Z_FLR + pz, Z_FLR + pz + 0.016, "MCD_Stainless")
        for pv in (7.80, 8.05, 8.30):
            if idx_p == 0:
                # Golden blueberry/bran muffin w/ domed crown
                g_furn.add_cyl(9.35, pv, Z_FLR + pz + 0.018, Z_FLR + pz + 0.085, 0.052, "MCD_PastryGold", 14, r_top=0.064)
                g_furn.add_sphere(9.35, pv, Z_FLR + pz + 0.088, 0.064, 0.064, 0.038, "MCD_PastryGold", 12, 6)
            else:
                # Baked cookies & chocolate pastries on upper tier
                g_furn.add_cyl(9.35, pv, Z_FLR + pz + 0.018, Z_FLR + pz + 0.052, 0.066, "MCD_PastryGold", 14)
                g_furn.add_cyl(9.35, pv, Z_FLR + pz + 0.054, Z_FLR + pz + 0.072, 0.054, "MCD_EspressoWood", 12)
    # Twin POS Touch-Screen Registers + Card Readers (V = 9.30 & 10.75)
    for rv in (9.30, 10.75):
        g_furn.add_box(9.18, 9.54, rv - 0.22, rv + 0.22, Z_FLR + 0.975, Z_FLR + 1.04, "MCD_DarkSteel")
        g_furn.add_box(9.26, 9.34, rv - 0.18, rv + 0.18, Z_FLR + 1.04, Z_FLR + 1.32, "MCD_BronzeFrame")
    # Back-of-counter McCafé Espresso Machine, Coffee Brewers & McFlurry Station (sits cleanly ON TOP of kitchen tile 0.014 -> 0 SAT!)
    g_furn.add_box(7.42, 8.18, 7.20, 11.80, Z_FLR + 0.015, Z_FLR + 0.92, "MCD_Stainless")
    g_furn.add_box(7.45, 8.05, 8.20, 9.40, Z_FLR + 0.925, Z_FLR + 1.72, "MCD_DarkSteel")   # McCafé espresso machine
    g_furn.add_box(7.45, 8.05, 9.70, 10.70, Z_FLR + 0.925, Z_FLR + 1.68, "MCD_Stainless")  # Twin coffee brewers
    g_furn.add_box(7.45, 8.00, 10.95, 11.65, Z_FLR + 0.925, Z_FLR + 1.62, "MCD_BlueDonate")# McFlurry dispenser
    # Warm recessed downlights underneath the front counter soffit (real_int_01!)
    for lv in (5.60, 8.20, 10.80):
        add_recessed_downlight(g_furn, f"LT_Counter_{int(lv)}", 9.15, lv, Z_SOFFIT, power=115.0)

    # ------------------------------------------------------------------
    # D. SIGNATURE DINING ROOM: CURVED BANQUETTE, TRIPLE YELLOW SODA WALL, KIOSKS & BOOTHS (real_int_02!)
    # ------------------------------------------------------------------
    # 1. Signature Curved Espresso Banquette & Wrap-Around High-Top Bar + 7 Gray Barstools + TV!
    add_curved_banquette_island(g_int, g_furn, 13.45, 5.20)

    # 2. Triple Self-Serve Coca-Cola Soda Fountain & Condiment Wall against Glossy Golden-Yellow Tile (U=8.45..12.35, V=13.5..14.20; real_int_02!)
    g_int.add_box(8.45, 12.35, 14.18, 14.21, Z_FLR + 0.02, Z_CLG - 0.02, "MCD_YellowTile")
    g_furn.add_box(8.55, 12.25, 13.42, 14.17, Z_FLR + 0.004, Z_FLR + 0.90, "MCD_EspressoWood")
    g_furn.add_box(8.52, 12.28, 13.38, 14.18, Z_FLR + 0.90, Z_FLR + 0.95, "MCD_Stainless")
    for su in (9.20, 10.40, 11.60):
        # Stainless Coca-Cola ice/soda dispenser + glowing graphic crown + 5 nozzle spigots + slotted drip-tray grate!
        g_furn.add_box(su - 0.34, su + 0.34, 13.54, 14.14, Z_FLR + 0.955, Z_FLR + 1.68, "MCD_Stainless")
        g_furn.add_box(su - 0.32, su + 0.32, 13.495, 13.535, Z_FLR + 1.32, Z_FLR + 1.64, "MCD_RedAccent")
        g_furn.add_box(su - 0.28, su + 0.28, 13.485, 13.492, Z_FLR + 1.44, Z_FLR + 1.52, "MCD_WhiteSteel")  # Graphic stripe
        g_furn.add_box(su - 0.28, su + 0.28, 13.66, 14.12, Z_FLR + 1.68, Z_FLR + 2.28, "MCD_Stainless")  # Overhead ice maker hopper!
        for k_n in range(5):
            g_furn.add_cyl(su - 0.22 + k_n * 0.11, 13.51, Z_FLR + 1.15, Z_FLR + 1.24, 0.014, "MCD_DarkSteel", 8)
        # Recessed stainless drip tray + slotted dark drip grate cleanly forward of dispenser!
        g_furn.add_box(su - 0.30, su + 0.30, 13.39, 13.535, Z_FLR + 0.955, Z_FLR + 0.985, "MCD_DarkSteel")
        for g_k in range(6):
            g_furn.add_box(su - 0.27 + g_k * 0.095, su - 0.21 + g_k * 0.095, 13.41, 13.51, Z_FLR + 0.988, Z_FLR + 0.996, "MCD_Chrome")
    # Dual Cup, Lid & Straw Organizers between soda fountains (U = 9.80 & 11.00!)
    for cu in (9.80, 11.00):
        g_furn.add_box(cu - 0.18, cu + 0.18, 13.68, 14.12, Z_FLR + 0.955, Z_FLR + 1.28, "MCD_DarkSteel")
        g_furn.add_cyl(cu - 0.08, 13.86, Z_FLR + 1.282, Z_FLR + 1.44, 0.048, "MCD_CounterWhite", 14)  # Lid stack
        g_furn.add_cyl(cu + 0.08, 13.86, Z_FLR + 1.282, Z_FLR + 1.48, 0.052, "MCD_CounterWhite", 14)  # Cup stack
    # Red McDonald's tray/trash receptacles + Authentic A-Frame 'CAUTION WET FLOOR' Sign (real_int_02!)
    for tu, tv, z_t in ((8.05, 13.75, Z_FLR + 0.015), (17.95, 13.65, Z_FLR + 0.004)):
        g_furn.add_box(tu - 0.30, tu + 0.30, tv - 0.30, tv + 0.30, z_t, Z_FLR + 1.12, "MCD_RedAccent")
        g_furn.add_box(tu - 0.26, tu + 0.26, tv - 0.26, tv + 0.26, Z_FLR + 1.12, Z_FLR + 1.18, "MCD_DarkSteel")
    # Yellow folding A-frame CAUTION / WET FLOOR sign at (12.60, 13.30) w/ crisp packed graphics on BOTH sides!
    wu, wv = 12.60, 13.30
    g_furn.add_box(wu - 0.14, wu + 0.14, wv - 0.025, wv + 0.025, Z_FLR + 0.56, Z_FLR + 0.62, "MCD_YellowAwning")  # Top hinge handle
    # Front (-V) & Back (+V) inclined A-frame boards
    g_furn.add_prism([(wu - 0.14, wv - 0.16), (wu + 0.14, wv - 0.16), (wu + 0.14, wv - 0.13), (wu - 0.14, wv - 0.13)], Z_FLR + 0.004, Z_FLR + 0.56, "MCD_YellowAwning")
    g_furn.add_prism([(wu - 0.14, wv + 0.13), (wu + 0.14, wv + 0.13), (wu + 0.14, wv + 0.16), (wu - 0.14, wv + 0.16)], Z_FLR + 0.004, Z_FLR + 0.56, "MCD_YellowAwning")
    g_furn.add_box(wu - 0.13, wu + 0.13, wv - 0.13, wv + 0.13, Z_FLR + 0.52, Z_FLR + 0.56, "MCD_YellowAwning")
    # Crisp packed CAUTION WET FLOOR graphic panels (8mm clear of sign boards -> 0 SAT!)
    g_furn.add_quad_uv(uv_to_world(wu - 0.13, wv - 0.168, Z_FLR + 0.04), uv_to_world(wu + 0.13, wv - 0.168, Z_FLR + 0.04),
                       uv_to_world(wu + 0.13, wv - 0.168, Z_FLR + 0.52), uv_to_world(wu - 0.13, wv - 0.168, Z_FLR + 0.52), "MCD_WetFloorSign")
    g_furn.add_quad_uv(uv_to_world(wu + 0.13, wv + 0.168, Z_FLR + 0.04), uv_to_world(wu - 0.13, wv + 0.168, Z_FLR + 0.04),
                       uv_to_world(wu - 0.13, wv + 0.168, Z_FLR + 0.52), uv_to_world(wu + 0.13, wv + 0.168, Z_FLR + 0.52), "MCD_WetFloorSign")

    # 3. Dual Freestanding Double-Sided EOTF Self-Order Touch Kiosks (between NE/SE entries & counter!)
    add_eotf_kiosk(g_furn, 12.20, 10.60, Z_FLR + 0.004, axis="V")
    add_eotf_kiosk(g_furn, 14.20, 10.60, Z_FLR + 0.004, axis="V")

    # 4. Perimeter Window Dining Tables & Upholstered Booths (SE Eyebrow Bay & NE Glazed Bays — strictly clear of windows!)
    # SE Eyebrow Storefront Bay (U = 4.6..9.5, V = -2.2..2.2): 3 sunlit café tables w/ generous spacing (ZERO collisions!)
    for tu in (5.00, 6.95, 8.90):
        add_dining_table(g_furn, tu, -1.05, 0.76, 0.76, Z_FLR + 0.004, chairs="EW", top_mat="MCD_WarmOak")
    # SE Recessed East Dining Bay (U = 10.5..15.6, V = -1.1..1.2): 2 café tables!
    for tu in (11.80, 14.30):
        add_dining_table(g_furn, tu, 0.05, 0.92, 0.86, Z_FLR + 0.004, chairs="EW", top_mat="MCD_CounterWhite")
    # NE Glazed Dining Perimeter (U = 17.6..19.5, V = 1.4..13.2): 4 café tables along the NE windows!
    for tv in (1.90, 4.10, 6.20, 12.20):
        add_dining_table(g_furn, 18.45, tv, 0.88, 0.92, Z_FLR + 0.004, chairs="NS", top_mat="MCD_WarmOak")
    # Central-North Dining Booths (U = 15.8..17.6, V = 11.4..13.4)
    add_dining_table(g_furn, 16.55, 11.90, 0.90, 0.90, Z_FLR + 0.004, chairs="EW", top_mat="MCD_CounterWhite")

    # Dining Room Recessed Warm-White LED Ceiling Downlight Grid (100% native illumination!)
    dining_lights = [
        ("LT_Din_SE1",  2.20,  2.20, 120.0), ("LT_Din_SE2",  6.80, -0.80, 130.0),
        ("LT_Din_SE3",  9.80,  1.20, 120.0), ("LT_Din_SE4", 13.20,  0.40, 120.0),
        ("LT_Din_E1",  17.80,  2.20, 130.0), ("LT_Din_E2",  17.80,  5.60, 130.0),
        ("LT_Din_E3",  18.20,  9.00, 135.0), ("LT_Din_NE1", 17.60, 12.40, 130.0),
        ("LT_Din_Mid1",11.40,  7.60, 135.0), ("LT_Din_Mid2",13.20, 10.60, 135.0),
        ("LT_Din_Bev", 10.40, 12.80, 130.0), ("LT_Din_Banq",15.40,  5.20, 130.0),
    ]
    for lname, lu, lv, lp in dining_lights:
        add_recessed_downlight(g_furn, lname, lu, lv, Z_CLG, power=lp)

    # ------------------------------------------------------------------
    # E. COMMERCIAL McDONALD'S KITCHEN, PREP LINE, FRYERS, GRILLS & DUAL DRIVE-THRU STATIONS
    # ------------------------------------------------------------------
    # 1. Dual Drive-Thru Window Counters along SW wall (Window 2 Pickup V=4.8..7.0; Window 1 Pay V=13.5..16.2)
    g_furn.add_box(0.36, 1.32, 4.70, 7.20, Z_FLR + 0.015, Z_FLR + 0.92, "MCD_Stainless")
    g_furn.add_box(0.38, 1.15, 7.25, 8.65, Z_FLR + 0.015, Z_FLR + 1.85, "MCD_Stainless")  # ABS Automated Beverage System!
    g_furn.add_box(1.14, 1.18, 7.40, 8.50, Z_FLR + 1.15, Z_FLR + 1.65, "MCD_RedAccent")
    g_furn.add_box(0.36, 1.32, 13.40, 16.20, Z_FLR + 0.015, Z_FLR + 0.92, "MCD_Stainless")
    g_furn.add_box(0.65, 1.10, 14.40, 14.95, Z_FLR + 0.925, Z_FLR + 1.28, "MCD_BronzeFrame")  # Cashier POS screen

    # 2. 4-Vat Commercial French Fry Station + Hanger-Supported Shrouded Heat Lamp + Ducted Exhaust Hood (U = 4.6..6.8, V = 5.4..7.4)
    g_furn.add_box(4.65, 6.75, 5.45, 6.75, Z_FLR + 0.015, Z_FLR + 0.90, "MCD_Stainless")
    for fu in (4.95, 5.45, 5.95, 6.45):
        g_furn.add_box(fu - 0.19, fu + 0.19, 5.65, 6.55, Z_FLR + 0.905, Z_FLR + 0.94, "MCD_DarkSteel")  # Fry vat rim
        # Open-rim stainless fry basket frame + rear hanger hook (replaces solid chrome brick!)
        g_furn.add_box(fu - 0.14, fu + 0.14, 5.75, 5.78, Z_FLR + 0.942, Z_FLR + 1.07, "MCD_Chrome")
        g_furn.add_box(fu - 0.14, fu + 0.14, 6.32, 6.35, Z_FLR + 0.942, Z_FLR + 1.07, "MCD_Chrome")
        g_furn.add_box(fu - 0.14, fu - 0.11, 5.78, 6.32, Z_FLR + 0.942, Z_FLR + 1.07, "MCD_Chrome")
        g_furn.add_box(fu + 0.11, fu + 0.14, 5.78, 6.32, Z_FLR + 0.942, Z_FLR + 1.07, "MCD_Chrome")
        g_furn.add_box(fu - 0.02, fu + 0.02, 5.56, 5.76, Z_FLR + 1.04, Z_FLR + 1.08, "MCD_RedAccent")  # Basket handle!
    # Stainless-shrouded downward Fry Heat Lamp suspended by 2 solid vertical steel rods into exhaust hood (ZERO floating bar!)
    g_furn.add_box(4.95, 6.45, 5.88, 6.22, Z_FLR + 1.62, Z_FLR + 1.72, "MCD_Stainless")
    g_furn.add_box(5.02, 6.38, 5.93, 6.17, Z_FLR + 1.59, Z_FLR + 1.62, "MCD_HeatLamp")
    for hu in (5.12, 6.28):
        g_furn.add_cyl(hu, 6.05, Z_FLR + 1.72, 2.15, 0.018, "MCD_Stainless", 8)
    # Ducted Stainless Fry Exhaust Hood (Z = 2.15..3.440 — >= 10mm clear of ceiling & troffer -> 0 SAT!)
    g_furn.add_box(4.55, 6.85, 5.35, 6.90, 2.15, 2.68, "MCD_Stainless")
    g_furn.add_box(5.15, 6.25, 5.75, 6.45, 2.68, Z_CLG - 0.010, "MCD_Stainless")

    # 3. Twin Clamshell Commercial Burger Grills + Ducted Stainless Hood (U = 1.9..3.4, V = 9.0..12.6)
    g_furn.add_box(1.95, 3.25, 9.05, 12.55, Z_FLR + 0.015, Z_FLR + 0.92, "MCD_Stainless")
    for gv in (9.75, 11.45):
        g_furn.add_box(2.05, 3.15, gv - 0.65, gv + 0.65, Z_FLR + 0.925, Z_FLR + 1.02, "MCD_DarkSteel")  # Grill platens
        g_furn.add_box(2.08, 2.88, gv - 0.52, gv + 0.52, Z_FLR + 1.06, Z_FLR + 1.24, "MCD_Stainless")   # Clamshell upper press
        g_furn.add_box(2.88, 3.04, gv - 0.44, gv + 0.44, Z_FLR + 1.12, Z_FLR + 1.17, "MCD_RedAccent")   # Red grill handle
    g_furn.add_box(1.85, 3.45, 8.90, 12.70, 2.15, 2.68, "MCD_Stainless")
    g_furn.add_box(2.25, 3.05, 10.10, 11.50, 2.68, Z_CLG - 0.010, "MCD_Stainless")

    # 4. Central Heated Landing Zone (HLZ) Prep & Assembly Line + Grounded 4-Post Upper Shelf + Dedicated Kitchen KVS Monitor!
    g_furn.add_box(4.45, 6.45, 8.45, 12.75, Z_FLR + 0.86, Z_FLR + 0.92, "MCD_Stainless")
    g_furn.add_box(4.55, 6.35, 8.55, 12.65, Z_FLR + 0.24, Z_FLR + 0.29, "MCD_Stainless")
    for lu in (4.60, 6.30):
        for lv in (8.60, 10.60, 12.60):
            g_furn.add_cyl(lu, lv, Z_FLR + 0.015, Z_FLR + 0.86, 0.028, "MCD_Stainless", 10)
    # 4 solid vertical stainless riser posts supporting upper pass-through shelf (ZERO floating shelf!)
    for ru in (4.72, 6.18):
        for rv in (8.92, 12.28):
            g_furn.add_cyl(ru, rv, Z_FLR + 0.92, Z_FLR + 1.48, 0.022, "MCD_Stainless", 10)
    g_furn.add_box(4.65, 6.25, 8.85, 12.35, Z_FLR + 1.48, Z_FLR + 1.54, "MCD_Stainless")  # Upper pass-through shelf
    g_furn.add_box(4.75, 5.55, 9.20, 10.10, Z_FLR + 0.925, Z_FLR + 1.38, "MCD_Stainless")  # Vertical bun toaster
    # Dedicated Kitchen Video System (KVS) Order Expedite Monitor mounted on upper shelf!
    g_furn.add_display_board("U", 11.45, +1, 5.45, Z_FLR + 1.76, 0.64, 0.38, "MCD_KVSScreen", "MCD_BronzeFrame", depth=0.05)

    # 5. Real Punched 3-Compartment Commercial Dish Sink w/ Recessed Basins, Drains & Arched Pre-Rinse Sprayer!
    su0, su1, sv0, sv1 = 2.80, 6.20, 16.65, 17.52
    # 4 tubular stainless legs + lower drain/chemical shelf + stainless backsplash
    for lu in (su0 + 0.12, su1 - 0.12):
        for lv in (sv0 + 0.10, sv1 - 0.10):
            g_furn.add_cyl(lu, lv, Z_FLR + 0.015, Z_FLR + 0.60, 0.024, "MCD_Stainless", 10)
    g_furn.add_box(su0 + 0.14, su1 - 0.14, sv0 + 0.12, sv1 - 0.12, Z_FLR + 0.22, Z_FLR + 0.26, "MCD_Stainless")
    g_furn.add_box(su0, su1, sv1 - 0.04, sv1, Z_FLR + 0.88, Z_FLR + 1.14, "MCD_Stainless")  # Backsplash
    # Sink apron + 3 real deep recessed hollow stainless basins (wash / rinse / sanitize) + drains!
    g_furn.add_box(su0, su1, sv0, sv0 + 0.10, Z_FLR + 0.60, Z_FLR + 0.88, "MCD_Stainless")  # Front rim
    g_furn.add_box(su0, su1, sv1 - 0.12, sv1, Z_FLR + 0.60, Z_FLR + 0.88, "MCD_Stainless")  # Rear rim
    g_furn.add_box(su0, su1, sv0 + 0.10, sv1 - 0.12, Z_FLR + 0.56, Z_FLR + 0.60, "MCD_Stainless")  # Basin bottom deck
    # Left & right drainboards + dividers separating the 3 recessed hollow bowls
    for du0, du1 in ((2.80, 3.42), (4.10, 4.18), (4.82, 4.90), (5.58, 6.20)):
        g_furn.add_box(du0, du1, sv0 + 0.102, sv1 - 0.122, Z_FLR + 0.602, Z_FLR + 0.88, "MCD_Stainless")
    for bu in (3.76, 4.50, 5.24):
        g_furn.add_cyl(bu, sv0 + 0.42, Z_FLR + 0.602, Z_FLR + 0.618, 0.038, "MCD_DarkSteel", 12)  # Strainer drain
    # Tall commercial chrome gooseneck pre-rinse sprayer + spring coil + black spray nozzle + twin faucet handles!
    g_furn.add_box(4.36, 4.64, sv1 - 0.10, sv1 - 0.04, Z_FLR + 0.94, Z_FLR + 1.00, "MCD_Chrome")  # Mixing valve
    g_furn.add_cyl(4.50, sv1 - 0.07, Z_FLR + 1.00, Z_FLR + 1.56, 0.016, "MCD_Chrome", 10)  # Riser pipe
    g_furn.add_box(4.48, 4.52, sv0 + 0.34, sv1 - 0.07, Z_FLR + 1.54, Z_FLR + 1.58, "MCD_Chrome")  # Overhead swing arm
    g_furn.add_cyl(4.50, sv0 + 0.36, Z_FLR + 1.24, Z_FLR + 1.54, 0.014, "MCD_Chrome", 10)  # Drop hose
    g_furn.add_cyl(4.50, sv0 + 0.36, Z_FLR + 1.15, Z_FLR + 1.24, 0.028, "MCD_DarkSteel", 10)  # Black spray gun nozzle
    g_furn.add_box(2.85, 6.15, 16.95, 17.50, Z_FLR + 1.68, Z_FLR + 1.73, "MCD_Stainless")  # Dish drying rack
    # Twin Stainless Walk-In Cooler & Freezer Doors on NW Kitchen wall (V = 17.52; U = 3.2..4.3 & 5.8..6.9)
    for du in (3.25, 5.85):
        g_furn.add_box(du, du + 1.00, 17.50, 17.56, Z_FLR + 0.015, 2.22, "MCD_Stainless")
        g_furn.add_box(du + 0.82, du + 0.89, 17.46, 17.498, 0.98, 1.24, "MCD_Chrome")

    # Bright Commercial Kitchen LED Troffers (5 fixtures, ALL strictly clear of exhaust hood ducts -> 0 SAT!)
    for idx, (ku, kv) in enumerate([(2.40, 6.80), (4.35, 7.60), (2.40, 12.20), (5.50, 11.40), (4.20, 15.60)]):
        add_led_troffer(g_furn, f"LT_Kit_{idx+1}", ku, kv, Z_CLG, power=240.0)

    # ------------------------------------------------------------------
    # F. TILED MEN'S & WOMEN'S ADA RESTROOMS + WALK-IN COOLERS + MANAGER'S OFFICE + CREW ROOM
    # ------------------------------------------------------------------
    # Women's ADA Restroom (U = 12.52..15.44, V = 14.36..17.58)
    add_ada_restroom(g_int, g_furn, 12.52, 15.44, 14.36, 17.58, door_side="S", is_mens=False, tag="Women")
    # Men's ADA Restroom (U = 15.58..18.60, V = 14.36..17.58)
    add_ada_restroom(g_int, g_furn, 15.58, 18.60, 14.36, 17.58, door_side="S", is_mens=True, tag="Men")

    # Walk-In Cooler & Freezer: Grounded 4-Post Metro Shelving w/ Stocked Crates + Overhead Evaporator Unit! (U=0.34..7.34, V=17.74..21.44)
    for idx_r, su in enumerate((1.25, 3.75, 6.25)):
        # 4 solid vertical stainless corner posts grounded from floor tile to top of rack (ZERO floating shelves!)
        for pu in (su - 0.56, su + 0.56):
            for pv in (20.66, 21.34):
                g_furn.add_cyl(pu, pv, Z_FLR + 0.015, Z_FLR + 1.92, 0.018, "MCD_Stainless", 8)
        for j_s, sz in enumerate((0.45, 1.05, 1.65)):
            g_furn.add_box(su - 0.58, su + 0.58, 20.64, 21.36, Z_FLR + sz, Z_FLR + sz + 0.04, "MCD_Stainless")
            # Stocked commercial food-service crates/boxes on every shelf (4mm above shelf -> 0 SAT!)
            m_left  = ("MCD_WarmOak", "MCD_RedAccent", "MCD_CounterWhite")[(idx_r + j_s) % 3]
            m_right = ("MCD_CounterWhite", "MCD_WarmOak", "MCD_RedAccent")[(idx_r + j_s) % 3]
            g_furn.add_box(su - 0.48, su - 0.04, 20.72, 21.26, Z_FLR + sz + 0.044, Z_FLR + sz + 0.34, m_left)
            g_furn.add_box(su + 0.04, su + 0.48, 20.74, 21.26, Z_FLR + sz + 0.044, Z_FLR + sz + 0.30, m_right)
    # Ceiling-mounted stainless commercial Walk-In Evaporator / Refrigeration Blower Unit on North wall!
    g_furn.add_box(2.65, 4.85, 20.80, 21.38, 2.86, 3.24, "MCD_Stainless")
    for fu in (3.25, 4.25):
        g_furn.add_box(fu - 0.24, fu + 0.24, 20.775, 20.798, 2.92, 3.18, "MCD_DarkSteel")  # Fan grille
    g_furn.add_cyl(4.88, 21.28, 2.86, 3.20, 0.016, "MCD_Chrome", 8)  # Condensate line
    add_led_troffer(g_furn, "LT_Cooler", 3.80, 19.60, Z_CLG, power=180.0)

    # Back-of-House Dry Storage & Soda Syrup BIB Rack Room (U = 7.40..12.35, V = 14.40..17.56) — brightly lit, ZERO dark void!
    for ru in (8.20, 11.45):
        for rz in (0.35, 0.95, 1.55):
            g_furn.add_box(ru - 0.55, ru + 0.55, 14.55, 16.95, Z_FLR + rz, Z_FLR + rz + 0.04, "MCD_Stainless")
            g_furn.add_box(ru - 0.38, ru + 0.38, 14.85, 15.55, Z_FLR + rz + 0.044, Z_FLR + rz + 0.34, "MCD_RedAccent")  # Coca-Cola BIB cartons
            g_furn.add_box(ru - 0.38, ru + 0.38, 15.85, 16.65, Z_FLR + rz + 0.044, Z_FLR + rz + 0.34, "MCD_WarmOak")    # Dry supply cartons
        for pu in (ru - 0.52, ru + 0.52):
            for pv in (14.58, 16.92):
                g_furn.add_cyl(pu, pv, Z_FLR + 0.015, Z_FLR + 1.85, 0.018, "MCD_Stainless", 8)
    add_led_troffer(g_furn, "LT_DryStorage", 9.85, 16.00, Z_CLG, power=210.0)

    # Manager's Office (U = 7.50..12.36, V = 17.74..21.44): Desk, Monitor, 4-Drawer File Cabinet, Combination Safe & Framed Schedule Board!
    g_furn.add_box(8.30, 10.30, 20.45, 21.30, Z_FLR + 0.72, Z_FLR + 0.76, "MCD_WarmOak")
    for lu in (8.38, 10.22):
        for lv in (20.52, 21.22):
            g_furn.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, Z_FLR + 0.015, Z_FLR + 0.72, "MCD_DarkSteel")
    g_furn.add_box(9.00, 9.65, 20.92, 20.98, Z_FLR + 0.78, Z_FLR + 1.18, "MCD_BronzeFrame")  # Office monitor
    g_furn.add_box(9.26, 9.39, 20.94, 21.02, Z_FLR + 0.76, Z_FLR + 0.78, "MCD_DarkSteel")    # Monitor stand
    # Articulated 4-Drawer Steel Filing Cabinet w/ individual drawer fronts, pulls & label plates!
    g_furn.add_box(10.60, 11.20, 20.72, 21.35, Z_FLR + 0.015, Z_FLR + 1.34, "MCD_HVACGray")
    for d_i in range(4):
        dz0 = Z_FLR + 0.06 + d_i * 0.31
        g_furn.add_box(10.63, 11.17, 20.695, 20.718, dz0, dz0 + 0.28, "MCD_WhiteSteel")       # Drawer front
        g_furn.add_box(10.82, 10.98, 20.675, 20.693, dz0 + 0.14, dz0 + 0.17, "MCD_Chrome")    # Drawer pull handle
        g_furn.add_box(10.84, 10.96, 20.688, 20.694, dz0 + 0.21, dz0 + 0.25, "MCD_DarkSteel") # Label frame
    # Articulated Store Drop Safe w/ recessed door seam, circular combination dial, T-handle & top cash slot!
    g_furn.add_box(11.35, 12.10, 20.76, 21.35, Z_FLR + 0.015, Z_FLR + 0.72, "MCD_DarkSteel")
    g_furn.add_box(11.41, 12.04, 20.735, 20.758, Z_FLR + 0.07, Z_FLR + 0.66, "MCD_BronzeFrame") # Safe door plate
    g_furn.add_box(11.64, 11.78, 20.71, 20.733, Z_FLR + 0.38, Z_FLR + 0.50, "MCD_Chrome")       # Dial bezel
    g_furn.add_box(11.84, 11.96, 20.70, 20.733, Z_FLR + 0.32, Z_FLR + 0.36, "MCD_Chrome")       # Safe lever handle
    g_furn.add_box(11.58, 11.88, 20.92, 21.02, Z_FLR + 0.722, Z_FLR + 0.745, "MCD_Chrome")      # Top cash drop slot
    # Aluminum-Framed Crew Shift Schedule Whiteboard w/ packed graphic + bottom marker tray (8mm clear of frame -> 0 SAT!)
    g_furn.add_display_board("V", 12.34, -1, 18.48, Z_FLR + 1.56, 1.08, 0.76, "MCD_ScheduleBoard", "MCD_SilverMetal", depth=0.024)
    g_furn.add_box(12.25, 12.332, 18.02, 18.94, Z_FLR + 1.12, Z_FLR + 1.15, "MCD_SilverMetal")   # Marker tray
    g_furn.add_box(12.28, 12.31, 18.30, 18.46, Z_FLR + 1.162, Z_FLR + 1.182, "MCD_RedAccent")   # Red marker
    g_furn.add_box(12.28, 12.31, 18.54, 18.70, Z_FLR + 1.162, Z_FLR + 1.182, "MCD_BlueDonate")  # Blue marker
    add_cafe_chair(g_furn, 9.30, 20.05, Z_FLR + 0.015, "N", "MCD_StoolGray")
    add_led_troffer(g_furn, "LT_Office", 9.90, 19.60, Z_CLG, power=200.0)

    # Crew Break Room (U = 12.52..15.44, V = 17.74..21.44): Articulated Lockers, Cabinet Counter, Detailed Microwave & Break Table!
    for ku in (12.64, 13.04, 13.44, 13.84):
        # Recessed dark toe-kick + locker carcass + raised door leaf + top/bottom ventilation louvers + chrome handle + nameplate!
        g_furn.add_box(ku + 0.01, ku + 0.35, 20.90, 21.38, Z_FLR + 0.015, Z_FLR + 0.10, "MCD_DarkSteel")
        g_furn.add_box(ku, ku + 0.36, 20.86, 21.38, Z_FLR + 0.10, Z_FLR + 1.86, "MCD_HVACGray")
        g_furn.add_box(ku + 0.02, ku + 0.34, 20.835, 20.858, Z_FLR + 0.13, Z_FLR + 1.83, "MCD_WhiteSteel")  # Inset locker door
        for lv_z in (0.26, 0.32, 0.38, 1.56, 1.62, 1.68):
            g_furn.add_box(ku + 0.07, ku + 0.29, 20.822, 20.833, Z_FLR + lv_z, Z_FLR + lv_z + 0.018, "MCD_DarkSteel")  # Louver slots
        g_furn.add_box(ku + 0.26, ku + 0.30, 20.812, 20.833, Z_FLR + 0.94, Z_FLR + 1.08, "MCD_Chrome")      # Locker handle/hasp
        g_furn.add_box(ku + 0.13, ku + 0.23, 20.826, 20.833, Z_FLR + 1.74, Z_FLR + 1.79, "MCD_DarkSteel")   # Number plate
    # Articulated Crew Break Counter w/ recessed toe-kick, dual cabinet doors, chrome pulls, solid-surface top & backsplash!
    g_furn.add_box(14.34, 15.38, 20.82, 21.38, Z_FLR + 0.015, Z_FLR + 0.09, "MCD_DarkSteel")
    g_furn.add_box(14.34, 15.38, 20.76, 21.38, Z_FLR + 0.09, Z_FLR + 0.87, "MCD_EspressoWood")
    for da, db in ((14.38, 14.84), (14.88, 15.34)):
        g_furn.add_box(da, db, 20.735, 20.758, Z_FLR + 0.14, Z_FLR + 0.82, "MCD_WarmOak")
    g_furn.add_cyl(14.80, 20.715, Z_FLR + 0.56, Z_FLR + 0.68, 0.008, "MCD_Chrome", 8)
    g_furn.add_cyl(14.92, 20.715, Z_FLR + 0.56, Z_FLR + 0.68, 0.008, "MCD_Chrome", 8)
    g_furn.add_box(14.32, 15.40, 20.72, 21.38, Z_FLR + 0.87, Z_FLR + 0.915, "MCD_CounterWhite")  # Countertop
    g_furn.add_box(14.32, 15.40, 21.35, 21.38, Z_FLR + 0.915, Z_FLR + 1.02, "MCD_CounterWhite")  # Backsplash
    # Detailed Commercial Crew Microwave: stainless housing, glossy dark glass window, vertical chrome handle, keypad & LED clock!
    g_furn.add_box(14.54, 15.20, 20.86, 21.32, Z_FLR + 0.918, Z_FLR + 1.26, "MCD_Stainless")
    g_furn.add_box(14.58, 15.00, 20.835, 20.858, Z_FLR + 0.95, Z_FLR + 1.22, "MCD_BronzeFrame")  # Dark glass viewing door
    g_furn.add_box(14.96, 14.99, 20.802, 20.833, Z_FLR + 0.98, Z_FLR + 1.19, "MCD_Chrome")       # Vertical pull handle
    g_furn.add_box(15.03, 15.17, 20.842, 20.858, Z_FLR + 0.95, Z_FLR + 1.22, "MCD_DarkSteel")    # Control keypad panel
    g_furn.add_box(15.05, 15.15, 20.834, 20.840, Z_FLR + 1.15, Z_FLR + 1.19, "MCD_LEDGreen")     # Glowing digital clock
    add_dining_table(g_furn, 14.00, 19.25, 0.90, 0.90, Z_FLR + 0.015, chairs="NS", top_mat="MCD_CounterWhite")
    add_led_troffer(g_furn, "LT_Crew", 14.00, 19.60, Z_CLG, power=180.0)
    # NE Service Vestibule Light (U = 18.75..20.04, V = 14.96..17.64)
    add_recessed_downlight(g_furn, "LT_ServiceVest", 19.40, 16.30, Z_CLG, power=110.0)

# ==============================================================================
# 8. SCENE ASSEMBLY, NATIVE CYCLES LIGHT CREATION & SAVE
# ==============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    coll.objects.link(root)

    packed_imgs = build_packed_graphics()
    build_materials(packed_imgs)

    g_shell = MeshGroup("MCD_ExteriorShell")
    g_roof  = MeshGroup("MCD_RoofAndRTUs")
    g_trim  = MeshGroup("MCD_ArchitecturalTrim")
    g_glass = MeshGroup("MCD_Glazing")
    g_int   = MeshGroup("MCD_InteriorStructure")
    g_furn  = MeshGroup("MCD_InteriorFurnishings")

    build_exterior(g_shell, g_roof, g_trim, g_glass)
    build_interior(g_int, g_furn)

    meshes = [
        g_shell.to_object(coll, root),
        g_roof.to_object(coll, root),
        g_trim.to_object(coll, root),
        g_glass.to_object(coll, root),
        g_int.to_object(coll, root),
        g_furn.to_object(coll, root),
    ]

    # Create 100% Native Invisible Cycles Architectural AREA Lights
    for lname, (lu, lv, lz), (sx, sy), power, col in LIGHTS_SPEC:
        ld = bpy.data.lights.new(name=lname, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = power
        ld.color = col
        ld.spread = math.radians(125.0)
        lo = bpy.data.objects.new(name=lname, object_data=ld)
        coll.objects.link(lo)
        lo.parent = root
        lo.location = uv_to_world(lu, lv, lz)
        lo.rotation_euler = (0.0, 0.0, THETA_U)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False

    # Add asset metadata on root
    root["building_id"] = ASSET_ID
    root["address"] = "605 W. Stadium Avenue, West Lafayette, IN 47906"
    root["osm_way_id"] = "256640455"
    root["coordinate_frame"] = "Campus world coordinates, identity transform"

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    n_verts = sum(len(o.data.vertices) for o in meshes)
    n_faces = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {OUT_BLEND}: {len(coll.all_objects)} objects ({len(meshes)} meshes: {n_verts} verts / {n_faces} faces, {len(LIGHTS_SPEC)} native lights, 1 root empty)")

if __name__ == "__main__":
    main()
