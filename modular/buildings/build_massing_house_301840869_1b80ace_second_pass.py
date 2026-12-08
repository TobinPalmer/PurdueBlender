"""
Second-Pass Architectural Builder: Rank 117 — Sigma Kappa Sorority (Phi Chapter, 427 N. Russell St.)
Asset ID: massing_house_301840869_1b80ace (Purdue GIS FID 780, BLDG_ABBR = SOSK)
Exact Footprint: 21-vertex Purdue GIS FID 780 ring (623.97 m2), campus world coordinates, identity transform.
Heights: Reconciled 1:1 against Indiana 2018 5-ft 3DEP LiDAR NDHM (in2018_29951885_12_ndhm.tif) & 10 Street View photos:
  - Raised basement floor: -2.15 m; 1F: +0.75 m; 2F: +3.95 m; 3F / Eave: +7.00 m; 3F Ceiling: +9.85 m
  - North/East/South charcoal-slate gable roof ridges: 11.20 - 11.35 m
  - East main 4-column pedimented portico w/ 'Σ Κ' (U=24.32..26.64, V=14.12..22.92): cornice 7.00 m, apex 8.75 m
  - North 4-column secondary portico (U=7.95..16.89, V=36.58..38.33): cornice 7.00 m
  - SW 1-story brick kitchen wing + 2F white-balustraded rooftop sun deck (U=5.90..13.52, V=13.91..23.96): deck 4.02 m, rail 5.35 m
  - 3 monumental tapered red-brick chimneys: NE (12.25 m), NW (12.25 m), SW (12.60 m)
Complete walkable 4-level sorority interior, 100% native Cycles illumination, 0 SAT (<=6mm), 0 blocked glazing.
"""
from __future__ import annotations
import os
import math
import bpy
import bmesh
from mathutils import Vector

# ==============================================================================
# 1. EXACT GIS FID 780 COORDINATE FRAME & LIDAR VERTICAL DATUMS
# ==============================================================================
ASSET_ID   = "massing_house_301840869_1b80ace"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME  = f"Asset_{ASSET_ID}"
ROOT_NAME  = f"AssetRoot_{ASSET_ID}"
OUT_BLEND  = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

OX, OY  = -508.848457, 162.412921
THETA_U = math.radians(1.421044)
COS_U, SIN_U = math.cos(THETA_U), math.sin(THETA_U)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * COS_U - v * SIN_U, OY + u * SIN_U + v * COS_U, z))

Z_BSM    = -2.15  # Walkable Garden / Basement slab top
Z_GRADE  =  0.00  # Exterior site grade
Z_F1     =  0.75  # First Floor finished floor top (+4 steps above grade)
Z_F1_CLG =  3.75  # First Floor ceiling
Z_F2     =  3.95  # Second Floor finished floor top
Z_F2_CLG =  6.80  # Second Floor ceiling
Z_F3     =  7.00  # Third Floor attic finished floor top (= LiDAR 7.00 m eave!)
Z_F3_CLG =  9.45  # Third Floor flat collar-tie ceiling (strictly >= 20cm inside pitched roofs!)
Z_RIDGE  = 11.28  # Main North & East roof ridge height (LiDAR 11.20-11.25 m)
Z_RIDGE_S= 11.35  # South wing roof ridge height (LiDAR 11.35 m)

WALL_T   = 0.34   # Exterior insulated masonry wall thickness
INT_T    = 0.14   # Interior partition wall thickness
SLAB_T   = 0.20   # Inter-floor structural slab thickness

# ==============================================================================
# 2. SELF-CONTAINED PACKED HIGH-RES RGBA GRAPHICS (6 PNGs)
# ==============================================================================
def build_packed_graphics() -> dict[str, bpy.types.Image]:
    tex_dir = os.path.join("audit", ASSET_ID, "second_pass", "textures")
    names = [
        "SK_SigKapBench_Tex",
        "SK_HeritagePlaque_Tex",
        "SK_AddressPlaque_Tex",
        "SK_ArtBotanical_Tex",
        "SK_ArtCampus_Tex",
        "SK_RugMedallion_Tex",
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
# 3. PORTABLE PROCEDURAL PBR MATERIALS (AGX NEUTRAL DAYLIGHT CALIBRATED)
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

    def add_brick_mat(name, c1, c2, mortar, scale=4.2, bw=0.42, bh=0.14, m_size=0.014, rough=0.86, bump_str=0.32, spec=0.14):
        m, nt, bsdf, _ = _new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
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
        brk.inputs["Mortar Size"].default_value = m_size
        brk.inputs["Mortar Smooth"].default_value = 0.25
        brk.inputs["Brick Width"].default_value = bw
        brk.inputs["Row Height"].default_value = bh
        nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])

        n_mac = nt.nodes.new("ShaderNodeTexNoise")
        n_mac.inputs["Scale"].default_value = 0.42; n_mac.inputs["Detail"].default_value = 4.0
        nt.links.new(tc.outputs["Object"], n_mac.inputs["Vector"])
        mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = "RGBA"; mix_w.blend_type = "MULTIPLY"
        mix_w.inputs["Factor"].default_value = 0.22
        nt.links.new(brk.outputs["Color"], mix_w.inputs["A"])
        nt.links.new(n_mac.outputs["Color"], mix_w.inputs["B"])

        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str; bump.inputs["Distance"].default_value = 0.010
        nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(mix_w.outputs["Result"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    # Exterior Colonial Brick, Shingle Roof, Trim, Limestone, Shrubs (deep rich calibration for neutral daylight bg=0.16!)
    add_brick_mat("SK_BrickRed", (0.112, 0.025, 0.014), (0.078, 0.017, 0.010), (0.145, 0.130, 0.115),
                  scale=4.2, bw=0.40, bh=0.14, m_size=0.013, rough=0.87, bump_str=0.34, spec=0.14)
    # Charcoal-slate asphalt-shingle roof w/ subtle horizontal shingle tab texture
    m_rf, nt_rf, bsdf_rf, _ = _new_mat("SK_RoofShingle")
    tc_r = nt_rf.nodes.new("ShaderNodeTexCoord")
    brk_r = nt_rf.nodes.new("ShaderNodeTexBrick")
    brk_r.offset = 0.5
    brk_r.inputs["Color1"].default_value = (0.028, 0.031, 0.036, 1.0)
    brk_r.inputs["Color2"].default_value = (0.044, 0.048, 0.054, 1.0)
    brk_r.inputs["Mortar"].default_value = (0.015, 0.017, 0.021, 1.0)
    brk_r.inputs["Scale"].default_value = 3.6
    brk_r.inputs["Mortar Size"].default_value = 0.018
    brk_r.inputs["Brick Width"].default_value = 0.36
    brk_r.inputs["Row Height"].default_value = 0.18
    nt_rf.links.new(tc_r.outputs["Object"], brk_r.inputs["Vector"])
    bump_r = nt_rf.nodes.new("ShaderNodeBump")
    bump_r.inputs["Strength"].default_value = 0.28; bump_r.inputs["Distance"].default_value = 0.008
    nt_rf.links.new(brk_r.outputs["Fac"], bump_r.inputs["Height"])
    nt_rf.links.new(brk_r.outputs["Color"], bsdf_rf.inputs["Base Color"])
    bsdf_rf.inputs["Roughness"].default_value = 0.86
    nt_rf.links.new(bump_r.outputs["Normal"], bsdf_rf.inputs["Normal"])

    # Crisp horizontal white clapboard siding (for South/West shed dormers & gabled dormer cheeks!)
    m_sd, nt_sd, bsdf_sd, _ = _new_mat("SK_WhiteSiding")
    tc_s = nt_sd.nodes.new("ShaderNodeTexCoord")
    wv_s = nt_sd.nodes.new("ShaderNodeTexWave")
    wv_s.wave_type = "BANDS"; wv_s.bands_direction = "Z"; wv_s.inputs["Scale"].default_value = 14.0
    nt_sd.links.new(tc_s.outputs["Object"], wv_s.inputs["Vector"])
    mix_s = nt_sd.nodes.new("ShaderNodeMix"); mix_s.data_type = "RGBA"
    mix_s.inputs["A"].default_value = (0.64, 0.63, 0.60, 1.0)
    mix_s.inputs["B"].default_value = (0.74, 0.73, 0.70, 1.0)
    nt_sd.links.new(wv_s.outputs["Fac"], mix_s.inputs["Factor"])
    bump_s = nt_sd.nodes.new("ShaderNodeBump")
    bump_s.inputs["Strength"].default_value = 0.22; bump_s.inputs["Distance"].default_value = 0.006
    nt_sd.links.new(wv_s.outputs["Fac"], bump_s.inputs["Height"])
    nt_sd.links.new(mix_s.outputs["Result"], bsdf_sd.inputs["Base Color"])
    bsdf_sd.inputs["Roughness"].default_value = 0.58
    nt_sd.links.new(bump_s.outputs["Normal"], bsdf_sd.inputs["Normal"])

    add_simple("SK_WhiteTrim",     (0.74, 0.73, 0.70), rough=0.46, spec=0.35)
    add_simple("SK_ShutterWhite",  (0.70, 0.70, 0.68), rough=0.50, spec=0.30)
    add_simple("SK_Limestone",     (0.46, 0.43, 0.37), rough=0.82, spec=0.18)
    add_simple("SK_FriezeGray",    (0.28, 0.29, 0.30), rough=0.72, spec=0.20)
    add_simple("SK_DeckWood",      (0.24, 0.16, 0.10), rough=0.76, spec=0.20)
    add_simple("SK_BronzeLetter",  (0.24, 0.15, 0.045), rough=0.28, metal=0.88, spec=0.55)
    add_simple("SK_CrestMaroon",   (0.16, 0.014, 0.028), rough=0.42, spec=0.32)
    add_simple("SK_LavenderWood",  (0.17, 0.09, 0.34), rough=0.54, spec=0.28)
    add_simple("SK_Concrete",      (0.34, 0.33, 0.31), rough=0.88, spec=0.14)
    add_simple("SK_Mulch",         (0.036, 0.024, 0.016), rough=0.95, spec=0.08)
    add_simple("SK_DarkIron",      (0.028, 0.030, 0.034), rough=0.38, metal=0.72, spec=0.45)
    add_simple("SK_BilliardFelt",  (0.018, 0.145, 0.068), rough=0.90, spec=0.10)

    # Organic variegated dark-forest-green leafy evergreen foliage (Voronoi+Noise leaf micro-texture -> 0 plastic spheres!)
    m_sh, nt_sh, bsdf_sh, _ = _new_mat("SK_ShrubBoxwood")
    tc_sh = nt_sh.nodes.new("ShaderNodeTexCoord")
    n_sh = nt_sh.nodes.new("ShaderNodeTexNoise")
    n_sh.inputs["Scale"].default_value = 18.0; n_sh.inputs["Detail"].default_value = 8.0; n_sh.inputs["Roughness"].default_value = 0.72
    nt_sh.links.new(tc_sh.outputs["Object"], n_sh.inputs["Vector"])
    vor_sh = nt_sh.nodes.new("ShaderNodeTexVoronoi")
    vor_sh.inputs["Scale"].default_value = 32.0
    nt_sh.links.new(tc_sh.outputs["Object"], vor_sh.inputs["Vector"])
    mix_sh = nt_sh.nodes.new("ShaderNodeMix"); mix_sh.data_type = "RGBA"
    mix_sh.inputs["A"].default_value = (0.006, 0.024, 0.005, 1.0)
    mix_sh.inputs["B"].default_value = (0.022, 0.056, 0.011, 1.0)
    nt_sh.links.new(n_sh.outputs["Fac"], mix_sh.inputs["Factor"])
    math_sh = nt_sh.nodes.new("ShaderNodeMath"); math_sh.operation = "MULTIPLY_ADD"
    math_sh.inputs[1].default_value = 0.55
    nt_sh.links.new(vor_sh.outputs["Distance"], math_sh.inputs[0])
    nt_sh.links.new(n_sh.outputs["Fac"], math_sh.inputs[2])
    bump_sh = nt_sh.nodes.new("ShaderNodeBump")
    bump_sh.inputs["Strength"].default_value = 0.85; bump_sh.inputs["Distance"].default_value = 0.035
    nt_sh.links.new(math_sh.outputs["Value"], bump_sh.inputs["Height"])
    nt_sh.links.new(mix_sh.outputs["Result"], bsdf_sh.inputs["Base Color"])
    bsdf_sh.inputs["Roughness"].default_value = 0.90
    bsdf_sh.inputs["Specular IOR Level"].default_value = 0.14
    nt_sh.links.new(bump_sh.outputs["Normal"], bsdf_sh.inputs["Normal"])

    # Thin-sheet crystal-clear architectural glazing (ZERO grazing-angle TIR, real specular reflection, shadow bypass!)
    m_gl, nt_gl, bsdf_gl, out_gl = _new_mat("SK_Glass")
    nt_gl.nodes.remove(bsdf_gl)
    tr_gl = nt_gl.nodes.new("ShaderNodeBsdfTransparent")
    tr_gl.inputs["Color"].default_value = (0.94, 0.97, 0.99, 1.0)
    gy_gl = nt_gl.nodes.new("ShaderNodeBsdfGlossy")
    gy_gl.inputs["Color"].default_value = (0.88, 0.94, 0.98, 1.0)
    gy_gl.inputs["Roughness"].default_value = 0.04
    lw_gl = nt_gl.nodes.new("ShaderNodeLayerWeight")
    lw_gl.inputs["Blend"].default_value = 0.14
    mx_vis = nt_gl.nodes.new("ShaderNodeMixShader")
    nt_gl.links.new(lw_gl.outputs["Facing"], mx_vis.inputs["Fac"])
    nt_gl.links.new(tr_gl.outputs["BSDF"], mx_vis.inputs[1])
    nt_gl.links.new(gy_gl.outputs["BSDF"], mx_vis.inputs[2])
    lp_gl = nt_gl.nodes.new("ShaderNodeLightPath")
    mx_sh = nt_gl.nodes.new("ShaderNodeMixShader")
    nt_gl.links.new(lp_gl.outputs["Is Shadow Ray"], mx_sh.inputs["Fac"])
    nt_gl.links.new(mx_vis.outputs["Shader"], mx_sh.inputs[1])
    nt_gl.links.new(tr_gl.outputs["BSDF"], mx_sh.inputs[2])
    nt_gl.links.new(mx_sh.outputs["Shader"], out_gl.inputs["Surface"])

    # Interior Floors (Checkered marble foyer, warm honey-oak hardwood, soft residential carpet, quarry kitchen, mosaic bath)
    # 1. Checkered Cream & Charcoal Marble Foyer Floor
    m_ck, nt_ck, bsdf_ck, _ = _new_mat("SK_FoyerMarble")
    tc_ck = nt_ck.nodes.new("ShaderNodeTexCoord")
    mp_ck = nt_ck.nodes.new("ShaderNodeMapping")
    mp_ck.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    nt_ck.links.new(tc_ck.outputs["Object"], mp_ck.inputs["Vector"])
    chk = nt_ck.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Color1"].default_value = (0.70, 0.67, 0.61, 1.0)
    chk.inputs["Color2"].default_value = (0.14, 0.15, 0.16, 1.0)
    chk.inputs["Scale"].default_value = 2.4
    nt_ck.links.new(mp_ck.outputs["Vector"], chk.inputs["Vector"])
    nt_ck.links.new(chk.outputs["Color"], bsdf_ck.inputs["Base Color"])
    bsdf_ck.inputs["Roughness"].default_value = 0.24

    # 2. Warm Honey-Oak Plank Hardwood (Parlor, Dining, Study)
    m_ok, nt_ok, bsdf_ok, _ = _new_mat("SK_OakFloor")
    tc_ok = nt_ok.nodes.new("ShaderNodeTexCoord")
    brk_ok = nt_ok.nodes.new("ShaderNodeTexBrick")
    brk_ok.offset = 0.5
    brk_ok.inputs["Color1"].default_value = (0.28, 0.16, 0.08, 1.0)
    brk_ok.inputs["Color2"].default_value = (0.22, 0.12, 0.06, 1.0)
    brk_ok.inputs["Mortar"].default_value = (0.11, 0.06, 0.03, 1.0)
    brk_ok.inputs["Scale"].default_value = 3.0
    brk_ok.inputs["Mortar Size"].default_value = 0.008
    brk_ok.inputs["Brick Width"].default_value = 0.85
    brk_ok.inputs["Row Height"].default_value = 0.14
    nt_ok.links.new(tc_ok.outputs["Object"], brk_ok.inputs["Vector"])
    nt_ok.links.new(brk_ok.outputs["Color"], bsdf_ok.inputs["Base Color"])
    bsdf_ok.inputs["Roughness"].default_value = 0.36

    # 3. Commercial Quarry-Red Non-Slip Kitchen Tile
    m_kt, nt_kt, bsdf_kt, _ = _new_mat("SK_KitchenTile")
    tc_kt = nt_kt.nodes.new("ShaderNodeTexCoord")
    brk_kt = nt_kt.nodes.new("ShaderNodeTexBrick")
    brk_kt.offset = 0.0
    brk_kt.inputs["Color1"].default_value = (0.19, 0.075, 0.055, 1.0)
    brk_kt.inputs["Color2"].default_value = (0.16, 0.062, 0.046, 1.0)
    brk_kt.inputs["Mortar"].default_value = (0.09, 0.085, 0.080, 1.0)
    brk_kt.inputs["Scale"].default_value = 4.0
    brk_kt.inputs["Mortar Size"].default_value = 0.018
    brk_kt.inputs["Brick Width"].default_value = 0.25
    brk_kt.inputs["Row Height"].default_value = 0.25
    nt_kt.links.new(tc_kt.outputs["Object"], brk_kt.inputs["Vector"])
    nt_kt.links.new(brk_kt.outputs["Color"], bsdf_kt.inputs["Base Color"])
    bsdf_kt.inputs["Roughness"].default_value = 0.54

    # 4. Restroom Ceramic Mosaic Tile & White Glazed Subway Tile
    m_bf, nt_bf, bsdf_bf, _ = _new_mat("SK_BathFloor")
    tc_bf = nt_bf.nodes.new("ShaderNodeTexCoord")
    brk_bf = nt_bf.nodes.new("ShaderNodeTexBrick")
    brk_bf.offset = 0.0
    brk_bf.inputs["Color1"].default_value = (0.52, 0.52, 0.54, 1.0)
    brk_bf.inputs["Color2"].default_value = (0.46, 0.46, 0.49, 1.0)
    brk_bf.inputs["Mortar"].default_value = (0.28, 0.28, 0.30, 1.0)
    brk_bf.inputs["Scale"].default_value = 4.5
    brk_bf.inputs["Mortar Size"].default_value = 0.016
    brk_bf.inputs["Brick Width"].default_value = 0.25
    brk_bf.inputs["Row Height"].default_value = 0.25
    nt_bf.links.new(tc_bf.outputs["Object"], brk_bf.inputs["Vector"])
    nt_bf.links.new(brk_bf.outputs["Color"], bsdf_bf.inputs["Base Color"])
    bsdf_bf.inputs["Roughness"].default_value = 0.38

    add_brick_mat("SK_SubwayTile", (0.76, 0.75, 0.72), (0.72, 0.71, 0.68), (0.48, 0.47, 0.45),
                  scale=5.0, bw=0.25, bh=0.12, m_size=0.014, rough=0.20, bump_str=0.12, spec=0.52)

    # Interior Walls, Ceilings, Woods, Fabrics, Metals & Luminaires
    add_simple("SK_PlasterCream",  (0.76, 0.72, 0.65), rough=0.82, spec=0.18)
    add_simple("SK_CeilingWhite",  (0.84, 0.83, 0.80), rough=0.86, spec=0.14)
    add_simple("SK_KitchenWall",   (0.78, 0.78, 0.76), rough=0.38, spec=0.38)
    add_simple("SK_CarpetWarm",    (0.38, 0.33, 0.30), rough=0.94, spec=0.08)
    add_simple("SK_CarpetPlum",    (0.24, 0.14, 0.22), rough=0.94, spec=0.08)
    add_simple("SK_WalnutWood",    (0.085, 0.048, 0.026), rough=0.36, spec=0.40)
    add_simple("SK_WarmOak",       (0.32, 0.19, 0.095), rough=0.42, spec=0.34)
    add_simple("SK_PianoEbony",    (0.015, 0.015, 0.018), rough=0.10, spec=0.65)
    add_simple("SK_SofaCream",     (0.68, 0.64, 0.58), rough=0.84, spec=0.14)
    add_simple("SK_SofaLavender",  (0.32, 0.22, 0.42), rough=0.84, spec=0.14)
    add_simple("SK_QuiltPlum",     (0.34, 0.14, 0.24), rough=0.86, spec=0.12)
    add_simple("SK_QuiltSage",     (0.22, 0.34, 0.26), rough=0.86, spec=0.12)
    add_simple("SK_QuiltCream",    (0.74, 0.71, 0.66), rough=0.86, spec=0.12)
    add_simple("SK_MarbleTop",     (0.80, 0.79, 0.77), rough=0.22, spec=0.50)
    add_simple("SK_Porcelain",     (0.88, 0.88, 0.87), rough=0.16, spec=0.55)
    add_simple("SK_Stainless",     (0.62, 0.64, 0.66), rough=0.24, metal=0.90, spec=0.55)
    add_simple("SK_Chrome",        (0.78, 0.80, 0.82), rough=0.10, metal=0.96, spec=0.60)
    add_simple("SK_Brass",         (0.66, 0.46, 0.14), rough=0.22, metal=0.92, spec=0.55)
    add_simple("SK_StallPanel",    (0.56, 0.55, 0.52), rough=0.36, metal=0.15, spec=0.38)
    add_simple("SK_FireEmber",     (1.0, 0.38, 0.05), rough=0.40, emit_col=(1.0, 0.42, 0.08), emit_str=10.0)
    add_simple("SK_LEDWarm",       (1.0, 0.94, 0.82), rough=0.20, emit_col=(1.0, 0.94, 0.82), emit_str=9.0)
    add_simple("SK_LEDNeutral",    (0.98, 0.99, 1.0), rough=0.20, emit_col=(0.98, 0.99, 1.0), emit_str=9.0)
    add_simple("SK_BookRed",       (0.32, 0.06, 0.06), rough=0.78, spec=0.15)
    add_simple("SK_BookNavy",      (0.06, 0.10, 0.24), rough=0.78, spec=0.15)
    add_simple("SK_BookGreen",     (0.07, 0.19, 0.11), rough=0.78, spec=0.15)
    add_simple("SK_BookTan",       (0.42, 0.32, 0.18), rough=0.78, spec=0.15)

    # Pure reflective silvered bathroom & foyer mirror
    m_mr, nt_mr, _, out_mr = _new_mat("SK_Mirror")
    gl_mr = nt_mr.nodes.new("ShaderNodeBsdfGlossy")
    gl_mr.inputs["Color"].default_value = (0.88, 0.91, 0.92, 1.0)
    gl_mr.inputs["Roughness"].default_value = 0.02
    nt_mr.links.new(gl_mr.outputs["BSDF"], out_mr.inputs["Surface"])

    # Packed RGBA graphics materials
    def add_packed_mat(mat_name: str, img_name: str, rough: float = 0.42):
        m, nt, bsdf, _ = _new_mat(mat_name)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = packed_imgs[img_name]
        tex.extension = "CLIP"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        return m

    add_packed_mat("SK_BenchSignMat",     "SK_SigKapBench_Tex",    rough=0.52)
    add_packed_mat("SK_HeritagePlaqueMat","SK_HeritagePlaque_Tex", rough=0.32)
    add_packed_mat("SK_AddressPlaqueMat", "SK_AddressPlaque_Tex",  rough=0.35)
    add_packed_mat("SK_ArtBotanicalMat",  "SK_ArtBotanical_Tex",   rough=0.45)
    add_packed_mat("SK_ArtCampusMat",     "SK_ArtCampus_Tex",      rough=0.45)
    add_packed_mat("SK_RugMedallionMat",  "SK_RugMedallion_Tex",   rough=0.92)

# ==============================================================================
# 4. CLEAN BMesh GEOMETRY HELPER (EXACT WORLD COORDS, 0 COPLANAR, EXACT UVs)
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

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat: str, segs: int = 16, r_top: float | None = None, smooth: bool = True):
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
            if smooth: f.smooth = True
            fs.append(f)
        self._box_uv(fs)

    def add_cyl_horiz(self, axis: str, c0: float, c1: float, s_c: float, z_c: float, r: float, mat: str, segs: int = 16, smooth: bool = True):
        """Horizontal cylinder along U (axis='U', c0..c1 in U, centered at V=s_c, Z=z_c) or V (axis='V', c0..c1 in V, centered at U=s_c, Z=z_c)."""
        if c1 <= c0 + 1e-5 or r <= 1e-5:
            return
        if axis == "U":
            va = [self.bm.verts.new(uv_to_world(c0, s_c + r*math.cos(2*math.pi*k/segs), z_c + r*math.sin(2*math.pi*k/segs))) for k in range(segs)]
            vb = [self.bm.verts.new(uv_to_world(c1, s_c + r*math.cos(2*math.pi*k/segs), z_c + r*math.sin(2*math.pi*k/segs))) for k in range(segs)]
        else:
            va = [self.bm.verts.new(uv_to_world(s_c + r*math.cos(2*math.pi*k/segs), c0, z_c + r*math.sin(2*math.pi*k/segs))) for k in range(segs)]
            vb = [self.bm.verts.new(uv_to_world(s_c + r*math.cos(2*math.pi*k/segs), c1, z_c + r*math.sin(2*math.pi*k/segs))) for k in range(segs)]
        ms = self._mid(mat)
        fs = []
        f1 = self.bm.faces.new(list(reversed(va))); f1.material_index = ms; fs.append(f1)
        f2 = self.bm.faces.new(vb); f2.material_index = ms; fs.append(f2)
        for k in range(segs):
            kn = (k + 1) % segs
            f = self.bm.faces.new([va[k], va[kn], vb[kn], vb[k]])
            f.material_index = ms
            if smooth: f.smooth = True
            fs.append(f)
        self._box_uv(fs)

    def add_sphere(self, u: float, v: float, z: float, rx: float, ry: float, rz: float, mat: str, segs: int = 16, rings: int = 9, smooth: bool = True):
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
            if smooth: nf.smooth = True
            fs.append(nf)
        bm_tmp.free()
        self._box_uv(fs)

    def add_trapezoid_wall(self, axis: str, c0: float, thick: float, s0: float, s1: float,
                           z0_a: float, z1_a: float, z0_b: float, z1_b: float,
                           ext_mat: str, inner_face: str | None = None, inner_mat: str | None = None):
        """Watertight sloped-top / sloped-bottom cheek wall (for shed dormers — zero hollow roof cavities, zero roof protrusions!)."""
        c1 = c0 + thick
        if axis == "U":
            pa = [uv_to_world(s0, c0, z0_a), uv_to_world(s1, c0, z0_b), uv_to_world(s1, c0, z1_b), uv_to_world(s0, c0, z1_a)]
            pb = [uv_to_world(s0, c1, z0_a), uv_to_world(s1, c1, z0_b), uv_to_world(s1, c1, z1_b), uv_to_world(s0, c1, z1_a)]
            m_a = inner_mat if inner_face == "S" and inner_mat else ext_mat
            m_b = inner_mat if inner_face == "N" and inner_mat else ext_mat
        else:
            pa = [uv_to_world(c0, s0, z0_a), uv_to_world(c0, s1, z0_b), uv_to_world(c0, s1, z1_b), uv_to_world(c0, s0, z1_a)]
            pb = [uv_to_world(c1, s0, z0_a), uv_to_world(c1, s1, z0_b), uv_to_world(c1, s1, z1_b), uv_to_world(c1, s0, z1_a)]
            m_a = inner_mat if inner_face == "W" and inner_mat else ext_mat
            m_b = inner_mat if inner_face == "E" and inner_mat else ext_mat
        va = [self.bm.verts.new(p) for p in pa]
        vb = [self.bm.verts.new(p) for p in pb]
        fs = []
        f1 = self.bm.faces.new(va); f1.material_index = self._mid(m_a); fs.append(f1)
        f2 = self.bm.faces.new(list(reversed(vb))); f2.material_index = self._mid(m_b); fs.append(f2)
        me = self._mid(ext_mat)
        for i in range(4):
            j = (i + 1) % 4
            f = self.bm.faces.new([va[i], va[j], vb[j], vb[i]])
            f.material_index = me; fs.append(f)
        self._box_uv(fs)

    def add_quad_uv(self, p0: Vector, p1: Vector, p2: Vector, p3: Vector, mat: str):
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = self._mid(mat)
        for l, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            l[self.uv_layer].uv = uv

    def add_framed_art(self, axis: str, c_pos: float, face_dir: int, s_c: float, z_c: float,
                       w: float, h: float, art_mat: str, frame_mat: str = "SK_WalnutWood", depth: float = 0.032):
        hw, hh = w * 0.5, h * 0.5
        if axis == "U":
            v0 = c_pos if face_dir > 0 else c_pos - depth
            v1 = c_pos + depth if face_dir > 0 else c_pos
            self.add_box(s_c - hw - 0.035, s_c + hw + 0.035, v0, v1, z_c - hh - 0.035, z_c + hh + 0.035, frame_mat)
            vf = v1 + 0.008 if face_dir > 0 else v0 - 0.008
            if face_dir > 0:
                p0, p1, p2, p3 = uv_to_world(s_c+hw, vf, z_c-hh), uv_to_world(s_c-hw, vf, z_c-hh), uv_to_world(s_c-hw, vf, z_c+hh), uv_to_world(s_c+hw, vf, z_c+hh)
            else:
                p0, p1, p2, p3 = uv_to_world(s_c-hw, vf, z_c-hh), uv_to_world(s_c+hw, vf, z_c-hh), uv_to_world(s_c+hw, vf, z_c+hh), uv_to_world(s_c-hw, vf, z_c+hh)
            self.add_quad_uv(p0, p1, p2, p3, art_mat)
        else:
            u0 = c_pos if face_dir > 0 else c_pos - depth
            u1 = c_pos + depth if face_dir > 0 else c_pos
            self.add_box(u0, u1, s_c - hw - 0.035, s_c + hw + 0.035, z_c - hh - 0.035, z_c + hh + 0.035, frame_mat)
            uf = u1 + 0.008 if face_dir > 0 else u0 - 0.008
            if face_dir > 0:
                p0, p1, p2, p3 = uv_to_world(uf, s_c-hw, z_c-hh), uv_to_world(uf, s_c+hw, z_c-hh), uv_to_world(uf, s_c+hw, z_c+hh), uv_to_world(uf, s_c-hw, z_c+hh)
            else:
                p0, p1, p2, p3 = uv_to_world(uf, s_c+hw, z_c-hh), uv_to_world(uf, s_c-hw, z_c-hh), uv_to_world(uf, s_c-hw, z_c+hh), uv_to_world(uf, s_c+hw, z_c+hh)
            self.add_quad_uv(p0, p1, p2, p3, art_mat)

    def add_pitched_slab(self, axis: str, s0: float, s1: float, c_a: float, z_a: float, c_b: float, z_b: float,
                         thick: float, top_mat: str, bot_mat: str = "SK_WhiteTrim", edge_mat: str = "SK_WhiteTrim"):
        """Extruded sloped roof plane from (c_a, z_a) to (c_b, z_b) along axis U or V (clean watertight roof)."""
        if s1 <= s0 + 1e-4: return
        # Build 8 corners: bottom face offset downward vertically by thick
        if axis == "U":
            pts = [
                uv_to_world(s0, c_a, z_a - thick), uv_to_world(s1, c_a, z_a - thick),
                uv_to_world(s1, c_b, z_b - thick), uv_to_world(s0, c_b, z_b - thick),
                uv_to_world(s0, c_a, z_a),         uv_to_world(s1, c_a, z_a),
                uv_to_world(s1, c_b, z_b),         uv_to_world(s0, c_b, z_b),
            ]
        else:
            pts = [
                uv_to_world(c_a, s0, z_a - thick), uv_to_world(c_a, s1, z_a - thick),
                uv_to_world(c_b, s1, z_b - thick), uv_to_world(c_b, s0, z_b - thick),
                uv_to_world(c_a, s0, z_a),         uv_to_world(c_a, s1, z_a),
                uv_to_world(c_b, s1, z_b),         uv_to_world(c_b, s0, z_b),
            ]
        vs = [self.bm.verts.new(p) for p in pts]
        defs = [
            (bot_mat, (0, 3, 2, 1)), (top_mat, (4, 5, 6, 7)),
            (edge_mat, (0, 1, 5, 4)), (edge_mat, (2, 3, 7, 6)),
            (edge_mat, (3, 0, 4, 7)), (edge_mat, (1, 2, 6, 5)),
        ]
        fs = []
        for mn, idxs in defs:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = self._mid(mn)
            fs.append(f)
        self._box_uv(fs)

    def add_gable_tri(self, axis: str, c0: float, thick: float, s0: float, s1: float, z0: float, z_peak: float,
                      ext_mat: str, inner_face: str | None = None, inner_mat: str | None = None):
        """Solid triangular brick gable wall prism from z0 to z_peak."""
        sm = 0.5 * (s0 + s1)
        c1 = c0 + thick
        if axis == "U":
            pa = [uv_to_world(s0, c0, z0), uv_to_world(s1, c0, z0), uv_to_world(sm, c0, z_peak)]
            pb = [uv_to_world(s0, c1, z0), uv_to_world(s1, c1, z0), uv_to_world(sm, c1, z_peak)]
            m_a = inner_mat if inner_face == "S" and inner_mat else ext_mat
            m_b = inner_mat if inner_face == "N" and inner_mat else ext_mat
        else:
            pa = [uv_to_world(c0, s0, z0), uv_to_world(c0, s1, z0), uv_to_world(c0, sm, z_peak)]
            pb = [uv_to_world(c1, s0, z0), uv_to_world(c1, s1, z0), uv_to_world(c1, sm, z_peak)]
            m_a = inner_mat if inner_face == "W" and inner_mat else ext_mat
            m_b = inner_mat if inner_face == "E" and inner_mat else ext_mat
        va = [self.bm.verts.new(p) for p in pa]
        vb = [self.bm.verts.new(p) for p in pb]
        fs = []
        f1 = self.bm.faces.new(va); f1.material_index = self._mid(m_a); fs.append(f1)
        f2 = self.bm.faces.new(list(reversed(vb))); f2.material_index = self._mid(m_b); fs.append(f2)
        me = self._mid(ext_mat)
        for i in range(3):
            j = (i + 1) % 3
            f = self.bm.faces.new([va[i], va[j], vb[j], vb[i]])
            f.material_index = me; fs.append(f)
        self._box_uv(fs)

    def add_wall_openings(self, axis: str, c0: float, thick: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str | None = None):
        """Exact 2D horizontal-then-vertical merged subdivision around multi-story openings (ZERO skinny sliver SAT, ZERO seams!)."""
        c1 = c0 + thick
        fm = {inner_face: inner_mat} if (inner_face and inner_mat) else {}
        s_cuts = sorted(set([s0, s1] + [max(s0, min(s1, x)) for op in openings for x in (op[0], op[1])]))
        z_cuts = sorted(set([z0, z1] + [max(z0, min(z1, x)) for op in openings for x in (op[2], op[3])]))
        # Build row-wise merged horizontal runs, then merge identical-span vertically adjacent rows!
        rects = []  # list of [sa, sb, za, zb]
        for j in range(len(z_cuts) - 1):
            za, zb = z_cuts[j], z_cuts[j + 1]
            if zb - za < 1e-4: continue
            zm = 0.5 * (za + zb)
            row_runs = []
            for i in range(len(s_cuts) - 1):
                sa, sb = s_cuts[i], s_cuts[i + 1]
                if sb - sa < 1e-4: continue
                sm = 0.5 * (sa + sb)
                in_op = any(op[0] <= sm <= op[1] and op[2] <= zm <= op[3] for op in openings)
                if not in_op:
                    if row_runs and abs(row_runs[-1][1] - sa) < 1e-4:
                        row_runs[-1] = (row_runs[-1][0], sb)
                    else:
                        row_runs.append((sa, sb))
            for sa, sb in row_runs:
                merged = False
                for r in rects:
                    if abs(r[0] - sa) < 1e-4 and abs(r[1] - sb) < 1e-4 and abs(r[3] - za) < 1e-4:
                        r[3] = zb
                        merged = True
                        break
                if not merged:
                    rects.append([sa, sb, za, zb])
        for sa, sb, za, zb in rects:
            if axis == "U":
                self.add_box(sa, sb, c0, c1, za, zb, ext_mat, fm)
            else:
                self.add_box(c0, c1, sa, sb, za, zb, ext_mat, fm)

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
# 5. EXTERIOR ARCHITECTURAL DETAIL HELPERS (WINDOWS, SHUTTERS, PORTICOES, DORMERS)
# ==============================================================================
def add_window(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, c_ext: float, wall_t: float,
               out_dir: int, s0: float, s1: float, z0: float, z1: float,
               shutters: bool = False, panes_v: int = 2, is_hopper: bool = False, paired: bool = False):
    """Authentic 6-over-6 Colonial white-framed double-hung window w/ limestone sill, full interior reveal liner & 4-sided Colonial
    interior casing + sill apron (ZERO raw red brick visible indoors, ZERO SAT, ZERO blocked glazing!)."""
    def bx(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        ca, cb = (c_ext + d0, c_ext + d1) if out_dir == -1 else (c_ext - d1, c_ext - d0)
        if axis == "U":
            grp.add_box(sa, sb, ca, cb, za, zb, mat)
        else:
            grp.add_box(ca, cb, sa, sb, za, zb, mat)

    fr = 0.055 if not is_hopper else 0.042
    # Limestone exterior sill strictly proud of exterior masonry & >= 8mm below opening sill (ZERO brick SAT!)
    bx(-0.058, -0.008, s0 - 0.04, s1 + 0.04, z0 - 0.080, z0 - 0.008, "SK_Limestone")
    # 4-sided white frame & full-depth interior jamb/head/sill liner extending cleanly to wall_t + 0.004 -> ZERO raw brick indoors!
    bx(0.025, wall_t + 0.004, s0 + 0.008, s0 + fr, z0 + 0.008, z1 - 0.008, "SK_WhiteTrim")
    bx(0.025, wall_t + 0.004, s1 - fr, s1 - 0.008, z0 + 0.008, z1 - 0.008, "SK_WhiteTrim")
    bx(0.025, wall_t + 0.004, s0 + fr + 0.002, s1 - fr - 0.002, z0 + 0.008, z0 + fr, "SK_WhiteTrim")
    bx(0.025, wall_t + 0.004, s0 + fr + 0.002, s1 - fr - 0.002, z1 - fr, z1 - 0.008, "SK_WhiteTrim")
    # Full 4-sided Colonial interior white casing + proud sill stool & apron (strictly >= 8mm proud of interior plaster!)
    if not is_hopper:
        cw_i = 0.068
        bx(wall_t + 0.008, wall_t + 0.048, s0 - cw_i - 0.02, s1 + cw_i + 0.02, z0 - 0.012, z0 + 0.026, "SK_WhiteTrim")  # Stool
        bx(wall_t + 0.008, wall_t + 0.026, s0 - cw_i, s1 + cw_i, z0 - 0.072, z0 - 0.014, "SK_WhiteTrim")                # Apron
        bx(wall_t + 0.008, wall_t + 0.026, s0 - cw_i, s0 + 0.008, z0 + 0.028, z1 + cw_i, "SK_WhiteTrim")                # Left casing
        bx(wall_t + 0.008, wall_t + 0.026, s1 - 0.008, s1 + cw_i, z0 + 0.028, z1 + cw_i, "SK_WhiteTrim")                # Right casing
        bx(wall_t + 0.008, wall_t + 0.026, s0 + 0.010, s1 - 0.010, z1 - 0.006, z1 + cw_i, "SK_WhiteTrim")               # Head casing

    ga, gb = s0 + fr + 0.004, s1 - fr - 0.004
    gza, gzb = z0 + fr + 0.004, z1 - fr - 0.004

    def add_sash_grid(sa, sb, za, zb, cols):
        # Single uninterrupted glass pane + slender white 6-over-6 muntin bars cleanly proud 8mm on exterior/interior side (0 glass SAT!)
        bx(0.146, 0.154, sa + 0.004, sb - 0.004, za, zb, "SK_Glass", g_glass)
        if not is_hopper and (sb - sa) > 0.36 and (zb - za) > 0.34:
            # Horizontal mid-sash muntin bar
            zmid = 0.5 * (za + zb)
            bx(0.122, 0.140, sa + 0.006, sb - 0.006, zmid - 0.009, zmid + 0.009, "SK_WhiteTrim")
            # Vertical muntin bars (2 bars -> 3 panes wide = authentic 6-over-6 Colonial!)
            for ci in range(1, cols):
                ms = sa + (sb - sa) * ci / cols
                bx(0.122, 0.140, ms - 0.009, ms + 0.009, za + 0.004, zmid - 0.011, "SK_WhiteTrim")
                bx(0.122, 0.140, ms - 0.009, ms + 0.009, zmid + 0.011, zb - 0.004, "SK_WhiteTrim")

    if paired and (gb - ga) > 1.30:
        # Paired side-by-side multi-pane windows (2F Center East Portico window, sv_01!)
        sm = 0.5 * (ga + gb)
        bx(0.06, wall_t - 0.02, sm - 0.042, sm + 0.042, gza - 0.002, gzb + 0.002, "SK_WhiteTrim")
        for sub_a, sub_b in ((ga, sm - 0.046), (sm + 0.046, gb)):
            zm = 0.5 * (gza + gzb)
            bx(0.10, 0.20, sub_a, sub_b, zm - 0.020, zm + 0.020, "SK_WhiteTrim")
            add_sash_grid(sub_a, sub_b, gza, zm - 0.024, 3)
            add_sash_grid(sub_a, sub_b, zm + 0.024, gzb, 3)
    elif panes_v == 2 and (gzb - gza) > 0.70:
        zm = 0.5 * (gza + gzb)
        bx(0.10, 0.20, ga, gb, zm - 0.020, zm + 0.020, "SK_WhiteTrim")  # Meeting rail
        cols = 3 if (gb - ga) > 0.78 else 2
        add_sash_grid(ga, gb, gza, zm - 0.024, cols)
        add_sash_grid(ga, gb, zm + 0.024, gzb, cols)
    else:
        bx(0.146, 0.154, ga + 0.004, gb - 0.004, gza, gzb, "SK_Glass", g_glass)

    if shutters:
        # Iconic white Colonial louvered shutters cleanly mounted 10mm proud of exterior brick face (sv_01..05!)
        sw = min(0.46, (s1 - s0) * 0.42)
        for sa, sb in ((s0 - sw - 0.03, s0 - 0.03), (s1 + 0.03, s1 + sw + 0.03)):
            bx(-0.042, -0.012, sa, sb, z0 + 0.01, z1 - 0.01, "SK_ShutterWhite")
            bx(-0.056, -0.042, sa + 0.02, sb - 0.02, 0.5*(z0+z1) - 0.022, 0.5*(z0+z1) + 0.022, "SK_WhiteTrim")

def add_colonial_entry(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, c_ext: float, wall_t: float,
                       out_dir: int, s0: float, s1: float, z0: float, z1: float, has_sidelights: bool = True,
                       has_address: bool = False):
    """Framed white Georgian Colonial main entrance door w/ glazed upper pane, sidelights, transom & brass hardware."""
    def bx(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        ca, cb = (c_ext + d0, c_ext + d1) if out_dir == -1 else (c_ext - d1, c_ext - d0)
        if axis == "U": grp.add_box(sa, sb, ca, cb, za, zb, mat)
        else: grp.add_box(ca, cb, sa, sb, za, zb, mat)

    fr = 0.065
    # Outer white door surround frame & threshold
    bx(-0.02, wall_t - 0.02, s0 + 0.004, s1 - 0.004, z0, z0 + 0.028, "SK_Limestone")
    bx(0.02, wall_t - 0.02, s0 + 0.004, s0 + fr, z0 + 0.030, z1 - 0.004, "SK_WhiteTrim")
    bx(0.02, wall_t - 0.02, s1 - fr, s1 - 0.004, z0 + 0.030, z1 - 0.004, "SK_WhiteTrim")
    bx(0.02, wall_t - 0.02, s0 + fr + 0.002, s1 - fr - 0.002, z1 - fr, z1 - 0.004, "SK_WhiteTrim")
    # Decorative Colonial crown pediment molding above entrance
    bx(-0.10, -0.010, s0 - 0.08, s1 + 0.08, z1 - 0.02, z1 + 0.14, "SK_WhiteTrim")

    tz = z0 + 2.18
    if z1 - tz > 0.24:
        bx(0.04, wall_t - 0.04, s0 + fr + 0.002, s1 - fr - 0.002, tz - 0.03, tz + 0.03, "SK_WhiteTrim")
        bx(0.145, 0.155, s0 + fr + 0.01, s1 - fr - 0.01, tz + 0.034, z1 - fr - 0.006, "SK_Glass", g_glass)
    sm = 0.5 * (s0 + s1)
    if has_sidelights and (s1 - s0) > 1.70:
        da, db = sm - 0.50, sm + 0.50
        # Sidelight mullions + clear glass sidelights
        bx(0.04, wall_t - 0.04, da - 0.055, da, z0 + 0.03, tz - 0.032, "SK_WhiteTrim")
        bx(0.04, wall_t - 0.04, db, db + 0.055, z0 + 0.03, tz - 0.032, "SK_WhiteTrim")
        # Lower paneled kicks under sidelights + upper clear glass sidelights
        for sa, sb in ((s0 + fr + 0.004, da - 0.059), (db + 0.059, s1 - fr - 0.004)):
            bx(0.10, 0.20, sa, sb, z0 + 0.03, z0 + 0.72, "SK_WhiteTrim")
            bx(0.145, 0.155, sa + 0.004, sb - 0.004, z0 + 0.725, tz - 0.036, "SK_Glass", g_glass)
    else:
        da, db = s0 + fr + 0.004, s1 - fr - 0.004
    # Crisp white Colonial door leaf (lower solid panel + upper glazed lite + brass lever & kickplate!)
    bx(0.10, 0.17, da + 0.004, db - 0.004, z0 + 0.032, z0 + 1.15, "SK_WhiteTrim")
    bx(0.10, 0.17, da + 0.004, da + 0.14, z0 + 1.152, tz - 0.036, "SK_WhiteTrim")
    bx(0.10, 0.17, db - 0.14, db - 0.004, z0 + 1.152, tz - 0.036, "SK_WhiteTrim")
    bx(0.10, 0.17, da + 0.142, db - 0.142, tz - 0.16, tz - 0.036, "SK_WhiteTrim")
    bx(0.130, 0.140, da + 0.145, db - 0.145, z0 + 1.156, tz - 0.164, "SK_Glass", g_glass)
    # Brass kickplate & lever handle on BOTH sides
    bx(0.090, 0.098, da + 0.03, db - 0.03, z0 + 0.04, z0 + 0.26, "SK_Brass")
    bx(0.172, 0.180, da + 0.03, db - 0.03, z0 + 0.04, z0 + 0.26, "SK_Brass")
    bx(0.055, 0.098, db - 0.11, db - 0.04, z0 + 0.94, z0 + 1.02, "SK_Brass")
    bx(0.172, 0.215, db - 0.11, db - 0.04, z0 + 0.94, z0 + 1.02, "SK_Brass")
    if has_address:
        # Crisp '427' address plaque centered above transom (sv_01!)
        c_pl = c_ext - 0.108 if out_dir == -1 else c_ext + 0.108
        g_trim.add_framed_art(axis, c_pl, out_dir, sm, z1 + 0.06, 0.34, 0.14, "SK_AddressPlaqueMat", "SK_WhiteTrim", depth=0.018)

def add_3d_sigma_kappa(g: MeshGroup, axis: str, c_face: float, out_dir: int, s_c: float, z_bot: float, h: float = 0.52):
    """Crisp sculpted 3D antique-bronze 'Σ  Κ' Greek letters centered in the East portico pediment (sv_01!)."""
    d0 = c_face + (0.012 if out_dir > 0 else -0.062)
    d1 = d0 + 0.050
    t = 0.052
    def seg(sa, za, sb, zb, th=t):
        dx, dz = sb - sa, zb - za
        L = math.hypot(dx, dz)
        nx, nz = -dz / L * th * 0.5, dx / L * th * 0.5
        quad = [(sa + nx, za + nz), (sb + nx, zb + nz), (sb - nx, zb - nz), (sa - nx, za - nz)]
        if axis == "V":
            vf = [g.bm.verts.new(uv_to_world(d1, qs, z_bot + qz)) for qs, qz in quad]
            vb = [g.bm.verts.new(uv_to_world(d0, qs, z_bot + qz)) for qs, qz in quad]
        else:
            vf = [g.bm.verts.new(uv_to_world(qs, d1, z_bot + qz)) for qs, qz in quad]
            vb = [g.bm.verts.new(uv_to_world(qs, d0, z_bot + qz)) for qs, qz in quad]
        mid = g._mid("SK_BronzeLetter")
        fs = [g.bm.faces.new(vf), g.bm.faces.new(list(reversed(vb)))]
        for i in range(4):
            j = (i + 1) % 4
            fs.append(g.bm.faces.new([vf[i], vf[j], vb[j], vb[i]]))
        for f in fs: f.material_index = mid
        g._box_uv(fs)
    # Left: Sigma (Σ), Right: Kappa (Κ) — viewed from East (+U looking -U), left is -V, right is +V (d_dir = +1)!
    sg = s_c - 0.32
    kp = s_c + 0.32
    d_dir = 1.0  # reading direction left->right
    # Σ
    seg(sg - 0.16*d_dir, h - t*0.5, sg + 0.16*d_dir, h - t*0.5)
    seg(sg - 0.16*d_dir, t*0.5,     sg + 0.16*d_dir, t*0.5)
    seg(sg - 0.13*d_dir, h - t,     sg + 0.03*d_dir, h * 0.50)
    seg(sg + 0.03*d_dir, h * 0.50,  sg - 0.13*d_dir, t)
    # Κ
    seg(kp - 0.14*d_dir, 0.0,       kp - 0.14*d_dir, h)
    seg(kp - 0.10*d_dir, h * 0.46,  kp + 0.15*d_dir, h - 0.02)
    seg(kp - 0.04*d_dir, h * 0.52,  kp + 0.16*d_dir, 0.02)

def add_gabled_dormer(g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup,
                      axis: str, c_front: float, c_back: float, out_dir: int,
                      s_c: float, z_sill: float, w: float = 1.56, h_wall: float = 1.50, h_gable: float = 0.58):
    """Watertight Colonial gabled dormer: exterior white siding & shingle roof stop cleanly AT roof slope (NEVER poking inside attic!),
    interior alcove 100% warm plaster & flat ceiling letting bright daylight stream into 3F dorm, ZERO cheek-to-front SAT!"""
    hw = w * 0.5
    wt = 0.14
    z_top = z_sill + h_wall
    z_bot_cheek = Z_F3 + 0.006
    cf0 = c_front if out_dir < 0 else c_front - wt
    # Strictly disjoint cheek span behind front face (eliminates ALL SK_WhiteSiding <-> SK_WhiteTrim SAT hits!)
    # Dormer pitched shingle roof runs full depth to c_back (0 sky gap in int_09 & ext_09!), while an interior SK_PlasterCream
    # header spandrel at c_back cleanly seals the 16cm space between dormer tunnel ceiling & main sloped roof underside (0 dark triangles!)
    if out_dir > 0:
        ck0, ck1 = c_back, cf0 - 0.008
        rf0, rf1 = c_back - 0.04, c_front + 0.12
        sp0, sp1 = c_back, c_back + 0.14
    else:
        ck0, ck1 = cf0 + wt + 0.008, c_back
        rf0, rf1 = c_front - 0.12, c_back + 0.04
        sp0, sp1 = c_back - 0.14, c_back
    if axis == "U":
        # Dormer front wall + 6-over-6 window + crisp gable pediment
        ops = [(s_c - hw + 0.22, s_c + hw - 0.22, z_sill + 0.16, z_top - 0.16)]
        g_trim.add_wall_openings("U", cf0, wt, s_c - hw, s_c + hw, z_bot_cheek, z_top, ops,
                                 "SK_WhiteTrim", inner_face="N" if out_dir < 0 else "S", inner_mat="SK_PlasterCream")
        add_window(g_trim, g_glass, "U", c_front, wt, out_dir, s_c - hw + 0.22, s_c + hw - 0.22, z_sill + 0.16, z_top - 0.16, shutters=False, panes_v=2)
        g_trim.add_gable_tri("U", cf0, wt, s_c - hw - 0.04, s_c + hw + 0.04, z_top, z_top + h_gable, "SK_WhiteTrim")
        # Seamless interior plaster dormer cheeks (ZERO exterior siding visible inside 3F!)
        g_trim.add_box(s_c - hw, s_c - hw + wt, ck0, ck1, z_bot_cheek, z_top, "SK_PlasterCream")
        g_trim.add_box(s_c + hw - wt, s_c + hw, ck0, ck1, z_bot_cheek, z_top, "SK_PlasterCream")
        # Flat interior dormer tunnel ceiling + sealed vertical plaster spandrel up into main roof deck (ZERO sky gap / ZERO dark triangles in int_09!)
        g_trim.add_box(s_c - hw + wt + 0.004, s_c + hw - wt - 0.004, ck0, ck1, z_top - 0.075, z_top - 0.005, "SK_CeilingWhite")
        g_trim.add_box(s_c - hw - 0.01, s_c + hw + 0.01, sp0, sp1, z_top + 0.004, z_top + 0.36, "SK_PlasterCream")
        # Pitched charcoal-shingle dormer roof (strictly disjoint halves at s_c ± 0.004 -> ZERO ridge SAT!)
        g_roof.add_pitched_slab("V", rf0, rf1, s_c - hw - 0.12, z_top - 0.03, s_c - 0.004, z_top + h_gable + 0.06, 0.09, "SK_RoofShingle", "SK_CeilingWhite", "SK_WhiteTrim")
        g_roof.add_pitched_slab("V", rf0, rf1, s_c + 0.004, z_top + h_gable + 0.06, s_c + hw + 0.12, z_top - 0.03, 0.09, "SK_RoofShingle", "SK_CeilingWhite", "SK_WhiteTrim")
    else:
        ops = [(s_c - hw + 0.22, s_c + hw - 0.22, z_sill + 0.16, z_top - 0.16)]
        g_trim.add_wall_openings("V", cf0, wt, s_c - hw, s_c + hw, z_bot_cheek, z_top, ops,
                                 "SK_WhiteTrim", inner_face="E" if out_dir < 0 else "W", inner_mat="SK_PlasterCream")
        add_window(g_trim, g_glass, "V", c_front, wt, out_dir, s_c - hw + 0.22, s_c + hw - 0.22, z_sill + 0.16, z_top - 0.16, shutters=False, panes_v=2)
        g_trim.add_gable_tri("V", cf0, wt, s_c - hw - 0.04, s_c + hw + 0.04, z_top, z_top + h_gable, "SK_WhiteTrim")
        g_trim.add_box(ck0, ck1, s_c - hw, s_c - hw + wt, z_bot_cheek, z_top, "SK_PlasterCream")
        g_trim.add_box(ck0, ck1, s_c + hw - wt, s_c + hw, z_bot_cheek, z_top, "SK_PlasterCream")
        g_trim.add_box(ck0, ck1, s_c - hw + wt + 0.004, s_c + hw - wt - 0.004, z_top - 0.075, z_top - 0.005, "SK_CeilingWhite")
        g_trim.add_box(sp0, sp1, s_c - hw - 0.01, s_c + hw + 0.01, z_top + 0.004, z_top + 0.36, "SK_PlasterCream")
        g_roof.add_pitched_slab("U", rf0, rf1, s_c - hw - 0.12, z_top - 0.03, s_c - 0.004, z_top + h_gable + 0.06, 0.09, "SK_RoofShingle", "SK_CeilingWhite", "SK_WhiteTrim")
        g_roof.add_pitched_slab("U", rf0, rf1, s_c + 0.004, z_top + h_gable + 0.06, s_c + hw + 0.12, z_top - 0.03, 0.09, "SK_RoofShingle", "SK_CeilingWhite", "SK_WhiteTrim")

def add_tapered_chimney(g_shell: MeshGroup, g_trim: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float, z_top: float):
    """Monumental Georgian tapered exterior red-brick chimney w/ limestone shoulder caps, corbelled crown & clay flue pots (sv_01, sv_08, sv_09!)."""
    g_shell.add_box(u0, u1, v0, v1, z0, z_top - 0.24, "SK_BrickRed")
    g_trim.add_box(u0 - 0.05, u1 + 0.05, v0 - 0.05, v1 + 0.05, z_top - 0.24, z_top - 0.08, "SK_BrickRed")
    g_trim.add_box(u0 - 0.07, u1 + 0.07, v0 - 0.07, v1 + 0.07, z_top - 0.08, z_top, "SK_Limestone")
    # Twin dark flue liners crowning top
    uc, vc = 0.5*(u0+u1), 0.5*(v0+v1)
    if (v1 - v0) >= (u1 - u0):
        for dv in (-0.36, 0.36):
            g_trim.add_cyl(uc, vc + dv, z_top, z_top + 0.22, 0.16, "SK_DarkIron", 12)
    else:
        for du in (-0.36, 0.36):
            g_trim.add_cyl(uc + du, vc, z_top, z_top + 0.22, 0.16, "SK_DarkIron", 12)

def add_organic_shrub(g: MeshGroup, u: float, v: float, z0: float, r: float = 0.65, h_scale: float = 1.05, conical: bool = False):
    """Dense multi-tuft ruffled leafy dark-forest-green boxwood or organic tapered arborvitae evergreen (0 plastic spheres, 0 SAT!)."""
    if conical:
        # Organic tapered columnar arborvitae cypress flanking East portico steps (sv_01!)
        g.add_cyl(u, v, z0 + 0.02, z0 + 1.92, r * 0.56, "SK_ShrubBoxwood", 14, r_top=0.06)
        for k in range(26):
            frac = k / 25.0
            ang = k * 2.39996  # golden angle spiral for natural uneven evergreen boughs!
            zk = z0 + 0.16 + frac * 1.62
            rk = r * (0.58 * (1.0 - 0.80 * frac))
            rad = rk * (0.55 + 0.35 * ((k * 7) % 3) / 2.0)
            tr = rk * (0.48 + 0.18 * (k % 2))
            g.add_sphere(u + rad * math.cos(ang), v + rad * math.sin(ang), zk, tr, tr * 0.90, tr * 1.25, "SK_ShrubBoxwood", 10, 6, smooth=True)
        return
    # Dense 28-tuft golden-spiral ruffled evergreen boxwood mound (organic canopy, never smooth green balls!)
    for k in range(28):
        ang = k * 2.39996
        layer = (k % 4) / 3.0
        rad = r * (0.14 + 0.62 * math.sqrt(k / 28.0))
        dz  = r * (0.16 + 0.52 * (1.0 - 0.55 * (rad / max(r, 1e-3))) + 0.14 * layer) * h_scale
        tx  = r * (0.20 + 0.10 * ((k * 3) % 3) / 2.0)
        tz  = r * (0.17 + 0.09 * ((k + 1) % 3) / 2.0) * h_scale
        g.add_sphere(u + rad * math.cos(ang), v + rad * math.sin(ang), z0 + dz, tx, tx * 0.88, tz, "SK_ShrubBoxwood", 10, 6, smooth=True)

def add_sigkap_bench(g: MeshGroup, u: float, v: float, z0: float):
    """Iconic lavender-purple 'SIG KAP' wooden sorority lawn bench on the NE lawn facing East toward N. Russell St. (sv_02, sv_03!)."""
    # 2 side A-frame legs (V = v-0.90 and v+0.90)
    for sv in (v - 0.86, v + 0.86):
        g.add_box(u - 0.34, u + 0.34, sv - 0.04, sv + 0.04, z0, z0 + 0.46, "SK_LavenderWood")
        g.add_box(u - 0.36, u - 0.26, sv - 0.04, sv + 0.04, z0 + 0.46, z0 + 1.04, "SK_LavenderWood")
    # Slatted wooden seat + footrest bar + wide backrest (strictly between legs -> 0 same-mat SAT!)
    g.add_box(u - 0.258, u + 0.30, v - 0.818, v + 0.818, z0 + 0.44, z0 + 0.49, "SK_LavenderWood")
    g.add_box(u + 0.24, u + 0.34, v - 0.818, v + 0.818, z0 + 0.16, z0 + 0.21, "SK_LavenderWood")
    g.add_box(u - 0.34, u - 0.26, v - 0.818, v + 0.818, z0 + 0.56, z0 + 1.02, "SK_LavenderWood")
    g.add_quad_uv(uv_to_world(u - 0.250, v - 0.80, z0 + 0.58), uv_to_world(u - 0.250, v + 0.80, z0 + 0.58),
                  uv_to_world(u - 0.250, v + 0.80, z0 + 1.00), uv_to_world(u - 0.250, v - 0.80, z0 + 1.00), "SK_BenchSignMat")

# ==============================================================================
# 6. EXTERIOR SHELL, TWIN 4-COLUMN PORTICOES, ROOFS, 12+ DORMERS, SUN DECK & SITE
# ==============================================================================
def build_exterior(g_shell: MeshGroup, g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup):
    # ------------------------------------------------------------------
    # A. STRUCTURAL FLOOR SLABS (DISJOINT RECTANGLES MATCHING EXACT GIS FID 780!)
    # ------------------------------------------------------------------
    # Basement slab (Z = -2.35 .. -2.15), F1 slab (0.55..0.75), F2 slab (3.75..3.95), F3 slab (6.80..7.00)
    # Disjoint blocks:
    #   North Wing:  U = 0.00..24.61,  V = 23.96..36.58  (+ NW bump U=0..7.95, V=36.58..36.88)
    #   Central Core:U = 13.52..24.32, V = 13.91..23.96
    #   South Wing:  U = 11.77..24.32, V = 0.73..13.91
    #   SW Kitchen:  U = 5.90..13.52,  V = 13.91..23.96  (BSM + F1 + 2F Rooftop Sun Deck ONLY!)
    #   South Stair: U = 16.10..18.85, V = 0.00..0.73    (Grade/BSM..3F)
    def add_full_level_slabs(z0, z1, top_mat, bot_mat="SK_CeilingWhite", include_sw=True, stair_cutouts=None):
        # Strictly inset inside exterior masonry walls (WALL_T = 0.34); F2 slab ONLY (not include_sw!) extends to U=13.520 sealing F1 ceiling seam!
        u_core_w = 13.520 if (not include_sw and z1 <= 4.0) else 13.865
        blocks = [
            (0.345, 24.265, 24.305, 36.235, top_mat),
            (u_core_w, 23.975, 13.915, 24.300, top_mat),
            (12.115, 23.975, 1.075, 13.910, top_mat),
            (16.445, 18.505, 0.345, 1.070, top_mat),
        ]
        if include_sw:
            blocks.append((6.245, 13.860, 14.255, 24.300, "SK_KitchenTile" if z1 < 1.0 else top_mat))
        holes = stair_cutouts or []
        for u0, u1, v0, v1, tm in blocks:
            # Subdivide block around any overlapping stairwell holes
            rel_h = [h for h in holes if h[1] > u0 + 1e-3 and h[0] < u1 - 1e-3 and h[3] > v0 + 1e-3 and h[2] < v1 - 1e-3]
            if not rel_h:
                g_shell.add_box(u0, u1, v0, v1, z0, z1, "SK_Concrete", {"U": tm, "D": bot_mat})
            else:
                uc = sorted(set([u0, u1] + [max(u0, min(u1, x)) for h in rel_h for x in (h[0], h[1])]))
                vc = sorted(set([v0, v1] + [max(v0, min(v1, y)) for h in rel_h for y in (h[2], h[3])]))
                for i in range(len(uc) - 1):
                    for j in range(len(vc) - 1):
                        ua, ub, va, vb = uc[i], uc[i+1], vc[j], vc[j+1]
                        if ub - ua < 1e-3 or vb - va < 1e-3: continue
                        um, vm = 0.5*(ua+ub), 0.5*(va+vb)
                        if any(h[0] <= um <= h[1] and h[2] <= vm <= h[3] for h in rel_h):
                            continue
                        g_shell.add_box(ua, ub, va, vb, z0, z1, "SK_Concrete", {"U": tm, "D": bot_mat})

    # Stairwell openings:
    # 1. Grand Foyer Stairwell (F1->F2->F3): U = 15.20..18.40, V = 18.40..23.60 (enclosed cleanly in central core!)
    # 2. South Fire/Service Stairwell (BSM->F1->F2->F3): U = 16.25..18.70, V = 0.80..4.35
    STAIR_MAIN = (15.20, 18.40, 18.40, 23.60)
    STAIR_SOUTH = (16.25, 18.70, 0.80, 4.35)

    add_full_level_slabs(Z_BSM - 0.20, Z_BSM, "SK_CarpetWarm", bot_mat="SK_Concrete", include_sw=True, stair_cutouts=[])
    add_full_level_slabs(Z_F1 - SLAB_T, Z_F1, "SK_OakFloor", bot_mat="SK_CeilingWhite", include_sw=True, stair_cutouts=[STAIR_SOUTH])
    add_full_level_slabs(Z_F2 - SLAB_T, Z_F2, "SK_CarpetWarm", bot_mat="SK_CeilingWhite", include_sw=False, stair_cutouts=[STAIR_MAIN, STAIR_SOUTH])
    add_full_level_slabs(Z_F3 - SLAB_T, Z_F3, "SK_CarpetWarm", bot_mat="SK_CeilingWhite", include_sw=False, stair_cutouts=[STAIR_MAIN, STAIR_SOUTH])
    # SW 1-Story Kitchen Roof / 2F Elevated Rooftop Sun Deck slab (cleanly inset inside perimeter frieze -> 0 SAT!)
    g_shell.add_box(6.268, 13.515, 14.275, 23.945, Z_F1_CLG, 4.02, "SK_Concrete", {"U": "SK_DeckWood", "D": "SK_CeilingWhite"})

    # ------------------------------------------------------------------
    # B. EXTERIOR MASONRY WALLS & PHOTO-VERIFIED FENESTRATION (ALL 4 FACADES!)
    # ------------------------------------------------------------------
    # Helper to emit a full-height brick wall from Z_BSM to Z_F3 with plaster inside & crisp white-framed windows
    def ext_wall(axis, c0, out_dir, s0, s1, z0, z1, win_specs, inner_mat="SK_PlasterCream", door_specs=None):
        """win_specs: list of (sa, sb, za, zb, shutters, is_hopper); door_specs: list of (sa, sb, za, zb, sidelights, addr)."""
        ops = [(w[0], w[1], w[2], w[3]) for w in win_specs]
        for d in (door_specs or []):
            ops.append((d[0], d[1], d[2], d[3]))
        iface = ("N" if out_dir < 0 else "S") if axis == "U" else ("E" if out_dir < 0 else "W")
        c_ext = c0 if out_dir < 0 else c0 + WALL_T
        g_shell.add_wall_openings(axis, c0, WALL_T, s0, s1, z0, z1, ops, "SK_BrickRed", inner_face=iface, inner_mat=inner_mat)
        for w in win_specs:
            sa, sb, za, zb, sh, hop = w[:6]
            is_paired = w[6] if len(w) > 6 else False
            add_window(g_trim, g_glass, axis, c_ext, WALL_T, out_dir, sa, sb, za, zb, shutters=sh, panes_v=(1 if hop else 2), is_hopper=hop, paired=is_paired)
        for sa, sb, za, zb, sl, addr in (door_specs or []):
            add_colonial_entry(g_trim, g_glass, axis, c_ext, WALL_T, out_dir, sa, sb, za, zb, has_sidelights=sl, has_address=addr)

    # --- 1. EAST MAIN FRONT FACADE (facing N. Russell St., sv_01, sv_02, sv_03!) ---
    # 1a. South Wing East Gable Face (U = 23.98..24.32, V = 0.73..13.91, 3 bays white-shuttered 1F & 2F + 2 attic 3F!)
    w_e_south = []
    for cv in (3.45, 7.32, 11.15):
        w_e_south.append((cv - 0.65, cv + 0.65, Z_F1 + 0.78, Z_F1 + 2.38, True, False))
        w_e_south.append((cv - 0.65, cv + 0.65, Z_F2 + 0.78, Z_F2 + 2.28, True, False))
    ext_wall("V", 23.98, +1, 0.73, 13.91, Z_BSM, Z_F3, w_e_south)

    # 1b. Central East Portico Back Wall (U = 23.98..24.32, V = 13.91..23.96; sv_01!)
    # Aligned 1F/2F edge spans + paired 6-over-6 2F center portico window (V=17.55..19.65, paired=True -> exact sv_01!)
    w_e_mid = [
        (15.05, 16.25, Z_F1 + 0.70, Z_F1 + 2.38, False, False),
        (20.95, 22.10, Z_F1 + 0.70, Z_F1 + 2.38, False, False),
        (15.05, 15.62, Z_F2 + 0.85, Z_F2 + 2.25, False, False),
        (15.95, 16.52, Z_F2 + 0.85, Z_F2 + 2.25, False, False),
        (17.55, 19.65, Z_F2 + 0.85, Z_F2 + 2.25, False, False, True),
        (20.95, 21.55, Z_F2 + 0.85, Z_F2 + 2.25, False, False),
    ]
    d_e_mid = [(17.55, 19.65, Z_F1, Z_F1 + 2.65, True, True)]
    ext_wall("V", 23.98, +1, 13.91, 23.96, Z_BSM, Z_F3, w_e_mid, door_specs=d_e_mid)

    # 1c. North Wing East Gable Face (U = 24.27..24.61, V = 23.96..36.235; cleanly south of North wall -> 0 corner SAT!)
    w_e_north = [
        (26.15, 27.45, Z_F1 + 0.78, Z_F1 + 2.38, True, False),
        (33.15, 34.45, Z_F1 + 0.78, Z_F1 + 2.38, True, False),
        (26.15, 27.45, Z_F2 + 0.78, Z_F2 + 2.28, True, False),
        (33.15, 34.45, Z_F2 + 0.78, Z_F2 + 2.28, True, False),
    ]
    ext_wall("V", 24.27, +1, 23.96, 36.235, Z_BSM, Z_F3, w_e_north)
    add_tapered_chimney(g_shell, g_trim, 24.618, 25.35, 29.20, 31.45, Z_GRADE, 12.25)
    # Iconic NE chimney 2F 6-over-6 decorative window + white-bordered crimson ΣΚ triangular gablet directly above it (exact sv_01!)
    g_trim.add_box(25.358, 25.41, 29.82, 30.82, Z_F2 + 0.72, Z_F2 + 0.80, "SK_Limestone")
    g_trim.add_box(25.358, 25.39, 29.86, 30.78, Z_F2 + 0.802, Z_F2 + 2.08, "SK_WhiteTrim")
    g_trim.add_box(25.392, 25.405, 29.92, 30.72, Z_F2 + 0.86, Z_F2 + 2.02, "SK_DarkIron")
    g_trim.add_box(25.406, 25.420, 29.92, 30.72, Z_F2 + 1.42, Z_F2 + 1.46, "SK_WhiteTrim")
    for mv in (30.18, 30.46):
        g_trim.add_box(25.406, 25.418, mv - 0.010, mv + 0.010, Z_F2 + 0.86, Z_F2 + 1.418, "SK_WhiteTrim")
        g_trim.add_box(25.406, 25.418, mv - 0.010, mv + 0.010, Z_F2 + 1.462, Z_F2 + 2.02, "SK_WhiteTrim")
    g_trim.add_gable_tri("V", 25.36, 0.04, 29.78, 30.86, 6.18, 7.04, "SK_WhiteTrim")
    g_trim.add_gable_tri("V", 25.408, 0.025, 29.92, 30.72, 6.26, 6.92, "SK_CrestMaroon")

    # --- 2. NORTH FACADE (V = 36.24..36.58, U = 0.00..24.61; sv_04, sv_08!) ---
    # Aligned 1F door & 2F center window edges (11.60..13.25) -> ZERO skinny wall sliver SAT!
    w_north = []
    for cu in (2.40, 5.40, 19.20, 22.10):
        w_north.append((cu - 0.62, cu + 0.62, Z_F1 + 0.78, Z_F1 + 2.38, True, False))
        w_north.append((cu - 0.62, cu + 0.62, Z_F2 + 0.78, Z_F2 + 2.28, True, False))
    for cu in (9.65, 15.20):
        w_north.append((cu - 0.60, cu + 0.60, Z_F1 + 0.78, Z_F1 + 2.38, False, False))
        w_north.append((cu - 0.60, cu + 0.60, Z_F2 + 0.78, Z_F2 + 2.28, False, False))
    w_north.append((11.60, 13.25, Z_F2 + 0.78, Z_F2 + 2.28, False, False))
    d_north = [(11.60, 13.25, Z_F1, Z_F1 + 2.55, True, False)]
    ext_wall("U", 36.24, +1, 0.00, 24.61, Z_BSM, Z_F3, w_north, door_specs=d_north)

    # --- 3. SOUTH ELEVATION (V = 0.73..1.07, U = 12.115..23.975 — strictly between E/W walls -> 0 corner SAT!) ---
    w_south = [
        (13.25, 14.40, Z_F1 + 0.78, Z_F1 + 2.28, False, False),
        (13.25, 14.40, Z_F2 + 0.78, Z_F2 + 2.28, False, False),
        (20.55, 21.70, Z_F1 + 0.78, Z_F1 + 2.28, False, False),
        (20.55, 21.70, Z_F2 + 0.78, Z_F2 + 2.28, False, False),
        # Raised basement hopper windows on South facade (sv_05, sv_06!)
        (13.35, 14.30, 0.12, 0.56, False, True),
        (20.65, 21.60, 0.12, 0.56, False, True),
    ]
    # Split South main wall cleanly around projecting South stair bay (U = 16.10..18.85)!
    ext_wall("U", 0.73, -1, 12.115, 16.095, Z_BSM, Z_F3, [w for w in w_south if w[1] <= 16.10])
    ext_wall("U", 0.73, -1, 18.855, 23.975, Z_BSM, Z_F3, [w for w in w_south if w[0] >= 18.85])
    # Projecting 3-Story South Red-Brick Stair Bay (U = 16.10..18.85, V = 0.00..1.72, Z = Z_BSM..9.52; sv_05, sv_06!)
    # Side walls extend cleanly to V=0.728 below 3F, AND extend from V=0.73..1.72 on 3F (Z_F3..9.58) 100% SEALING BOTH the
    # exterior tunnel in probe_ext_03 AND the interior 3F sky hole in probe_int_04 (w/ cream plaster inside)!
    g_shell.add_box(16.10, 16.44, 0.00, 0.728, Z_BSM, 9.52, "SK_BrickRed", {"E": "SK_PlasterCream"})
    g_shell.add_box(18.51, 18.85, 0.00, 0.728, Z_BSM, 9.52, "SK_BrickRed", {"W": "SK_PlasterCream"})
    g_shell.add_box(16.10, 16.44, 0.735, 1.72, Z_F3, 9.58, "SK_BrickRed", {"E": "SK_PlasterCream", "W": "SK_BrickRed", "N": "SK_PlasterCream"})
    g_shell.add_box(18.51, 18.85, 0.735, 1.72, Z_F3, 9.58, "SK_BrickRed", {"W": "SK_PlasterCream", "E": "SK_BrickRed", "N": "SK_PlasterCream"})
    w_sbay = [
        (16.95, 18.00, 2.72, 3.66, False, False),                # 1F/2F stair window cleanly ABOVE door canopy & BELOW F2 slab!
        (16.95, 18.00, Z_F2 + 1.35, Z_F2 + 2.60, False, False),  # 2F/3F stair window cleanly clear of F3 floor slab!
    ]
    d_sbay = [(16.95, 18.00, Z_GRADE + 0.04, 2.22, False, False)]  # Grade-level South side door (sv_06!)
    ext_wall("U", 0.00, -1, 16.44, 18.51, Z_BSM, 9.52, w_sbay, door_specs=d_sbay)
    # Tight sloped dark-shingle entry hood cleanly below 1F/2F stair window + flush stair bay roof (sv_05, sv_06!)
    g_roof.add_pitched_slab("U", 16.35, 18.60, -0.76, 2.22, -0.01, 2.58, 0.08, "SK_RoofShingle")
    g_roof.add_pitched_slab("U", 16.04, 18.91, -0.14, 9.56, 1.46, 9.72, 0.12, "SK_RoofShingle", "SK_CeilingWhite", "SK_WhiteTrim")

    # --- 4. WEST FACADES, SW 1-STORY KITCHEN WING & ELEVATED 2F SUN DECK (sv_07, sv_08, sv_09!) ---
    # 4a. North Wing West Gable End (U = 0.00..0.34, V = 23.96..36.58; sv_08!) w/ monumental NW chimney (12.25 m)
    w_w_north = [
        (26.10, 27.30, Z_F1 + 0.78, Z_F1 + 2.38, False, False),
        (33.20, 34.40, Z_F1 + 0.78, Z_F1 + 2.38, False, False),
        (26.10, 27.30, Z_F2 + 0.78, Z_F2 + 2.28, False, False),
        (33.20, 34.40, Z_F2 + 0.78, Z_F2 + 2.28, False, False),
    ]
    ext_wall("V", 0.00, -1, 23.96, 36.24, Z_BSM, Z_F3, w_w_north)
    add_tapered_chimney(g_shell, g_trim, -0.74, -0.006, 29.25, 31.45, Z_GRADE, 12.25)

    # 4b. North Wing South Face overlooking SW Courtyard (V = 23.96..24.30, U = 0.34..13.52)
    # Lower 1F open to SW Kitchen across U=5.90..13.52; exterior brick across U=0.34..5.90 (1F & 2F) + U=5.90..13.52 (2F above sun deck!)
    ext_wall("U", 23.96, -1, 0.34, 5.90, Z_BSM, Z_F3, [
        (2.10, 3.30, Z_F1 + 0.78, Z_F1 + 2.28, False, False),
        (2.10, 3.30, Z_F2 + 0.78, Z_F2 + 2.28, False, False),
    ])
    # 2F wall above SW Sun Deck (U = 5.90..13.52, V = 23.96..24.30, Z = 4.02..7.00): 2F Study Alcove glazed patio door + window (clear of North Bath!)
    ext_wall("U", 23.96, -1, 5.90, 13.52, 4.02, Z_F3,
             [(6.95, 8.15, Z_F2 + 0.78, Z_F2 + 2.28, False, False)],
             door_specs=[(8.95, 10.35, 4.02, 6.28, False, False)])

    # 4c. Central Core West Wall above SW Sun Deck (U = 13.52..13.86, V = 13.91..23.96, Z = 4.02..7.00; sv_09!)
    # Patio door V=16.35..17.85 strictly inside 2F Sun Deck Study Lounge (V=14.00..18.26) -> ZERO stairwell wall split!
    ext_wall("V", 13.52, -1, 13.91, 23.96, 4.02, Z_F3, [
        (14.55, 15.75, Z_F2 + 0.78, Z_F2 + 2.28, False, False),
        (20.60, 21.90, Z_F2 + 0.78, Z_F2 + 2.28, False, False),
    ], door_specs=[(16.35, 17.85, 4.02, 6.28, False, False)])

    # 4d. SW 1-Story Brick Kitchen Wing + Elevated 2F Sun Deck Parapet & White Balustrade (U=5.90..13.52, V=13.91..23.96; sv_07, sv_09!)
    # West wall (U = 5.90..6.24, V = 13.91..23.96, Z = Z_BSM..4.35) w/ West double rear entry doors + kitchen windows
    ext_wall("V", 5.90, -1, 13.91, 23.96, Z_BSM, 3.65, [
        (15.10, 16.35, Z_F1 + 0.90, Z_F1 + 2.15, False, False),
        (20.80, 22.40, Z_F1 + 0.90, Z_F1 + 2.15, False, False),
        (21.00, 22.15, 0.12, 0.56, False, True),
    ], inner_mat="SK_KitchenWall", door_specs=[(17.55, 19.25, Z_F1, Z_F1 + 2.25, False, False)])
    # South wall of SW Kitchen Wing (V = 13.91..14.25, U = 6.24..11.77, Z = Z_BSM..3.65)
    ext_wall("U", 13.91, -1, 6.24, 11.77, Z_BSM, 3.65, [
        (7.50, 8.65, Z_F1 + 0.90, Z_F1 + 2.15, False, False),
        (9.65, 10.80, Z_F1 + 0.90, Z_F1 + 2.15, False, False),
    ], inner_mat="SK_KitchenWall")
    # Gray perimeter frieze parapet around 2F Sun Deck (Z = 3.65..4.35) + White Classical Balustrade (Z = 4.35..5.32; sv_07, sv_09!)
    g_trim.add_box(5.86, 6.26, 13.87, 23.96, 3.65, 4.35, "SK_FriezeGray")
    g_trim.add_box(6.265, 11.77, 13.87, 14.27, 3.65, 4.35, "SK_FriezeGray")
    # Crisp white balustrade rails & balusters along West (U=6.06) & South (V=14.07) deck edges
    g_trim.add_box(5.98, 6.14, 13.98, 23.90, 4.355, 4.44, "SK_WhiteTrim")
    g_trim.add_box(5.96, 6.16, 13.98, 23.90, 5.22, 5.32, "SK_WhiteTrim")
    g_trim.add_box(6.165, 11.75, 13.99, 14.15, 4.355, 4.44, "SK_WhiteTrim")
    g_trim.add_box(6.165, 11.75, 13.97, 14.17, 5.22, 5.32, "SK_WhiteTrim")
    for k_b in range(28):
        bv = 14.22 + k_b * 0.35
        if bv < 23.75:
            g_trim.add_box(6.02, 6.10, bv - 0.03, bv + 0.03, 4.445, 5.215, "SK_WhiteTrim")
    for k_b in range(15):
        bu = 6.38 + k_b * 0.36
        if bu < 11.65:
            g_trim.add_box(bu - 0.03, bu + 0.03, 14.03, 14.11, 4.445, 5.215, "SK_WhiteTrim")
    # West rear entry stoop w/ red-brick cheek walls, concrete stair & crisp white picket balustrade (sv_07, sv_09!)
    g_shell.add_box(4.55, 5.89, 17.24, 17.52, Z_GRADE, Z_F1, "SK_BrickRed")
    g_shell.add_box(4.55, 5.89, 19.28, 19.56, Z_GRADE, Z_F1, "SK_BrickRed")
    g_trim.add_box(4.55, 5.89, 17.525, 19.275, Z_GRADE, Z_F1, "SK_Concrete")
    for st in range(4):
        g_trim.add_box(4.55 - (st + 1) * 0.32, 4.55 - st * 0.32, 17.55, 19.25, Z_GRADE, Z_F1 - (st + 1) * 0.16, "SK_Concrete")
    for rv in (17.38, 19.42):
        # Porch level white top/bottom rails & dense pickets + sloped stair handrail & posts
        g_trim.add_box(4.60, 5.86, rv - 0.032, rv + 0.032, Z_F1 + 0.88, Z_F1 + 0.94, "SK_WhiteTrim")
        g_trim.add_box(4.60, 5.86, rv - 0.028, rv + 0.028, Z_F1 + 0.04, Z_F1 + 0.09, "SK_WhiteTrim")
        for pi in range(6):
            pu = 4.66 + pi * 0.23
            g_trim.add_box(pu - 0.022, pu + 0.022, rv - 0.022, rv + 0.022, Z_F1 + 0.092, Z_F1 + 0.878, "SK_WhiteTrim")
        # Sloped stair handrail descending from stoop (U=4.60) to bottom step (U=3.35)
        g_trim.add_pitched_slab("V", rv - 0.03, rv + 0.03, 3.35, Z_GRADE + 0.88, 4.60, Z_F1 + 0.94, 0.06, "SK_WhiteTrim", "SK_WhiteTrim", "SK_WhiteTrim")
        g_trim.add_box(3.32, 3.39, rv - 0.032, rv + 0.032, Z_GRADE + 0.01, Z_GRADE + 0.88, "SK_WhiteTrim")

    # 4e. South Wing West Gable End (U = 11.77..12.11, V = 0.73..13.91; sv_09!) w/ monumental SW chimney (12.60 m!)
    w_w_south = [
        (3.15, 4.35, Z_F1 + 0.78, Z_F1 + 2.28, False, False),
        (10.25, 11.45, Z_F1 + 0.78, Z_F1 + 2.28, False, False),
        (3.15, 4.35, Z_F2 + 0.78, Z_F2 + 2.28, False, False),
        (10.25, 11.45, Z_F2 + 0.78, Z_F2 + 2.28, False, False),
    ]
    ext_wall("V", 11.77, -1, 0.73, 13.91, Z_BSM, Z_F3, w_w_south)
    add_tapered_chimney(g_shell, g_trim, 11.02, 11.762, 6.20, 8.45, Z_GRADE, 12.60)

    # ------------------------------------------------------------------
    # C. EXACT PITCHED CHARCOAL-SHINGLE ROOFS, 4 BRICK GABLES, 12 GABLED DORMERS & 2 SHED DORMERS!
    # ------------------------------------------------------------------
    # Helper: exact full triangular brick gable w/ 2 optional attic 3F windows cleanly cut inside!
    def add_brick_gable_end(u_pos: float, out_dir: int, v0: float, v1: float, z_eave: float, z_ridge: float,
                            win_vs: list[tuple[float, float]]):
        """Exact triangular brick gable wall with 2 real attic windows and white raking cornice."""
        vm = 0.5 * (v0 + v1)
        hv = 0.5 * (v1 - v0)
        c_ext = u_pos if out_dir < 0 else u_pos + WALL_T
        iface = "E" if out_dir < 0 else "W"
        # Rectangular middle strip up to z_mid = 9.25 strictly INSIDE roof slope -> slope hits 9.25 at dv = hv * (1 - 2.25/(z_ridge-z_eave))
        z_mid = z_eave + 2.22
        dv_mid = hv * (1.0 - (z_mid - z_eave) / (z_ridge - z_eave))
        va_m, vb_m = vm - dv_mid, vm + dv_mid
        ops = [(wa, wb, z_eave + 0.65, z_eave + 1.98) for wa, wb in win_vs]
        g_shell.add_wall_openings("V", u_pos, WALL_T, va_m, vb_m, z_eave, z_mid, ops, "SK_BrickRed", inner_face=iface, inner_mat="SK_PlasterCream")
        for wa, wb in win_vs:
            add_window(g_trim, g_glass, "V", c_ext, WALL_T, out_dir, wa, wb, z_eave + 0.65, z_eave + 1.98, shutters=False)
        # Left & right lower slope triangles + upper peak triangle (zero overlap!)
        for sa, sb in ((v0, va_m), (vb_m, v1)):
            # Right-angle triangle between eave & z_mid
            pts_a = [uv_to_world(u_pos, sa, z_eave), uv_to_world(u_pos, sb, z_eave), uv_to_world(u_pos, sb if sa == v0 else sa, z_mid)]
            pts_b = [uv_to_world(u_pos+WALL_T, sa, z_eave), uv_to_world(u_pos+WALL_T, sb, z_eave), uv_to_world(u_pos+WALL_T, sb if sa == v0 else sa, z_mid)]
            va = [g_shell.bm.verts.new(p) for p in pts_a]; vb = [g_shell.bm.verts.new(p) for p in pts_b]
            m_ex = g_shell._mid("SK_BrickRed"); m_in = g_shell._mid("SK_PlasterCream")
            f1 = g_shell.bm.faces.new(va); f1.material_index = m_in if iface == "W" else m_ex
            f2 = g_shell.bm.faces.new(list(reversed(vb))); f2.material_index = m_in if iface == "E" else m_ex
            fs = [f1, f2]
            for i in range(3):
                j = (i + 1) % 3
                ff = g_shell.bm.faces.new([va[i], va[j], vb[j], vb[i]]); ff.material_index = m_ex; fs.append(ff)
            g_shell._box_uv(fs)
        # Upper peak triangle above z_mid
        g_shell.add_gable_tri("V", u_pos, WALL_T, va_m, vb_m, z_mid, z_ridge, "SK_BrickRed", inner_face=iface, inner_mat="SK_PlasterCream")

    # 4 Full Brick Gable Ends (start strictly at Z_F3 + 0.002 above 2F walls -> 0 wall overlap SAT, tucked cleanly inside roof eave!):
    add_brick_gable_end(23.98, +1, 0.73, 13.78, Z_F3 + 0.002, Z_RIDGE_S - 0.14, [(4.95, 6.05), (8.60, 9.70)])
    add_brick_gable_end(11.77, -1, 0.73, 13.78, Z_F3 + 0.002, Z_RIDGE_S - 0.14, [(4.75, 5.75), (8.90, 9.90)])
    add_brick_gable_end(24.27, +1, 23.96, 36.58, Z_F3 + 0.002, Z_RIDGE - 0.12, [(27.60, 28.60), (32.00, 33.00)])
    add_brick_gable_end(0.00, -1, 23.96, 36.58, Z_F3 + 0.002, Z_RIDGE - 0.12, [(27.60, 28.60), (32.00, 33.00)])

    # --- PITCHED CHARCOAL-SHINGLE ROOF SLOPES (EXACT COPLANAR LINEAR SLOPES -> 0 NORMAL DRIFT SAT, ZERO SEAMS!) ---
    # 1. North Wing Roof (U = -0.25..24.86, V_RIDGE_N = 30.27, V = 23.70..36.84, Z = 6.92..11.28)
    V_RN = 30.27
    def z_nn(v): return Z_RIDGE + (6.92 - Z_RIDGE) * (v - V_RN) / (36.84 - V_RN)
    def z_ns(v): return 6.92 + (Z_RIDGE - 6.92) * (v - 23.70) / (V_RN - 23.70)
    n_dorm_us = [2.60, 5.80, 10.60, 14.20, 19.00, 22.20]
    g_roof.add_pitched_slab("U", -0.25, 24.86, V_RN, z_nn(V_RN), 33.35, z_nn(33.35), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    g_roof.add_pitched_slab("U", -0.25, 24.86, 35.94, z_nn(35.94), 36.84, z_nn(36.84), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_WhiteTrim")
    cur_u = -0.25
    for du in n_dorm_us:
        g_roof.add_pitched_slab("U", cur_u, du - 0.79, 33.35, z_nn(33.35), 35.94, z_nn(35.94), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
        add_gabled_dormer(g_roof, g_trim, g_glass, "U", 35.85, 33.35, +1, du, Z_F3 + 0.42, w=1.56, h_wall=1.52, h_gable=0.56)
        cur_u = du + 0.79
    g_roof.add_pitched_slab("U", cur_u, 24.86, 33.35, z_nn(33.35), 35.94, z_nn(35.94), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")

    # South slope of North Wing (V = 23.70..30.27): exact linear z_ns(v) -> ZERO slope-drift SAT; Central Core starts at V=23.96 (above 2F ceiling!)
    g_roof.add_pitched_slab("U", -0.25, 24.86, 27.15, z_ns(27.15), V_RN, z_ns(V_RN), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    g_roof.add_pitched_slab("U", -0.25, 13.50, 23.70, z_ns(23.70), 24.66, z_ns(24.66), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    cur_u = -0.25
    for du in (3.20, 9.20):
        g_roof.add_pitched_slab("U", cur_u, du - 0.79, 24.66, z_ns(24.66), 27.15, z_ns(27.15), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
        add_gabled_dormer(g_roof, g_trim, g_glass, "U", 24.75, 27.15, -1, du, Z_F3 + 0.42, w=1.56, h_wall=1.52, h_gable=0.56)
        cur_u = du + 0.79
    g_roof.add_pitched_slab("U", cur_u, 13.50, 24.66, z_ns(24.66), 27.15, z_ns(27.15), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    # Closed roof transition over Central Core junction starting at V=23.98 (clear of V=23.96 brick end & above 2F ceiling!)
    g_roof.add_pitched_slab("U", 13.54, 24.86, 23.98, z_ns(23.98), 27.15, z_ns(27.15), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")

    # 2. Central East Wing Roof (N-S ridge at U_RE = 18.92, V = 13.91..23.96, exact linear z_ce(u) -> ZERO slope-drift SAT!)
    U_RE = 18.92
    def z_ce(u): return Z_RIDGE + (6.94 - Z_RIDGE) * (u - U_RE) / (24.55 - U_RE)
    e_dorm_vs = [15.25, 17.55, 19.85, 22.15]
    g_roof.add_pitched_slab("V", 13.91, 23.96, U_RE, z_ce(U_RE), 21.65, z_ce(21.65), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    g_roof.add_pitched_slab("V", 13.91, 23.96, 23.74, z_ce(23.74), 24.55, z_ce(24.55), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_WhiteTrim")
    cur_v = 13.91
    for dv in e_dorm_vs:
        g_roof.add_pitched_slab("V", cur_v, dv - 0.75, 21.65, z_ce(21.65), 23.74, z_ce(23.74), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
        add_gabled_dormer(g_roof, g_trim, g_glass, "V", 23.65, 21.65, +1, dv, Z_F3 + 0.42, w=1.48, h_wall=1.50, h_gable=0.54)
        cur_v = dv + 0.75
    g_roof.add_pitched_slab("V", cur_v, 23.96, 21.65, z_ce(21.65), 23.74, z_ce(23.74), 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")

    # West slope of Central Core overlooking SW Sun Deck (U = 13.52..18.92, V = 13.91..23.96):
    # Watertight white-sided 3F WEST SHED DORMER w/ sloped-top trapezoid cheeks (ZERO black cavities, ZERO overhang gaps!)
    g_roof.add_pitched_slab("V", 13.91, 14.80, 13.30, 6.92, U_RE, Z_RIDGE, 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    g_roof.add_pitched_slab("V", 23.10, 23.96, 13.30, 6.92, U_RE, Z_RIDGE, 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    g_roof.add_pitched_slab("V", 14.78, 23.12, 13.54, 9.56, U_RE, 10.74, 0.13, "SK_RoofShingle", "SK_CeilingWhite", "SK_WhiteTrim")
    ws_ops = [(15.65, 16.75, Z_F3 + 0.65, Z_F3 + 1.95), (18.40, 19.50, Z_F3 + 0.65, Z_F3 + 1.95), (21.15, 22.25, Z_F3 + 0.65, Z_F3 + 1.95)]
    g_trim.add_wall_openings("V", 13.68, 0.16, 14.80, 23.10, Z_F3, 9.55, ws_ops, "SK_WhiteSiding", inner_face="E", inner_mat="SK_PlasterCream")
    for wa, wb, za, zb in ws_ops:
        add_window(g_trim, g_glass, "V", 13.68, 0.16, -1, wa, wb, za, zb, shutters=False)
    # Sloped-top trapezoid shed dormer cheeks rising flush to sloped shed roof underside & staying strictly inside main roof!
    g_trim.add_trapezoid_wall("U", 14.80, 0.16, 13.85, 17.90, 7.02, 9.52, 10.36, 10.42, "SK_WhiteSiding", "N", "SK_PlasterCream")
    g_trim.add_trapezoid_wall("U", 22.94, 0.16, 13.85, 17.90, 7.02, 9.52, 10.36, 10.42, "SK_WhiteSiding", "S", "SK_PlasterCream")

    # 3. South Wing Roof (E-W ridge at V_RS = 7.32, U = 11.52..24.58, V = 0.45..14.08, Z = 6.92..11.35)
    V_RS = 7.32
    g_roof.add_pitched_slab("U", 11.52, 24.58, V_RS, Z_RIDGE_S, 14.08, 7.12, 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    g_roof.add_pitched_slab("U", 11.52, 13.00, 0.45, 6.92, V_RS, Z_RIDGE_S, 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    g_roof.add_pitched_slab("U", 22.80, 24.58, 0.45, 6.92, V_RS, Z_RIDGE_S, 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    g_roof.add_pitched_slab("U", 13.008, 16.08, 0.45, 6.92, 1.55, 7.65, 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    g_roof.add_pitched_slab("U", 18.87, 22.792, 0.45, 6.92, 1.55, 7.65, 0.16, "SK_RoofShingle", "SK_CeilingWhite", "SK_RoofShingle")
    # Tight-eave South shed dormer roof + sloped-top trapezoid cheeks (ZERO hollow cavities, ZERO white strips in ext_09!)
    g_roof.add_pitched_slab("U", 12.98, 22.82, 1.44, 9.65, V_RS, 11.18, 0.14, "SK_RoofShingle", "SK_CeilingWhite", "SK_WhiteTrim")
    ss_ops_w = [(13.75, 14.95, Z_F3 + 0.65, Z_F3 + 1.95)]
    ss_ops_e = [(20.45, 21.65, Z_F3 + 0.65, Z_F3 + 1.95)]
    g_trim.add_wall_openings("U", 1.55, 0.16, 13.00, 16.09, Z_F3, 9.64, ss_ops_w, "SK_WhiteSiding", inner_face="N", inner_mat="SK_PlasterCream")
    g_trim.add_wall_openings("U", 1.55, 0.16, 18.86, 22.80, Z_F3, 9.64, ss_ops_e, "SK_WhiteSiding", inner_face="N", inner_mat="SK_PlasterCream")
    for wa, wb, za, zb in ss_ops_w + ss_ops_e:
        add_window(g_trim, g_glass, "U", 1.55, 0.16, -1, wa, wb, za, zb, shutters=False)
    # Sloped-top trapezoid South shed dormer cheeks staying strictly below main roof slope (z0_b=9.45 -> ZERO corner daylight triangle in probe_int_04!)
    g_trim.add_trapezoid_wall("V", 13.00, 0.16, 1.72, 6.80, Z_F3, 9.62, 9.45, 10.96, "SK_WhiteSiding", "E", "SK_PlasterCream")
    g_trim.add_trapezoid_wall("V", 22.64, 0.16, 1.72, 6.80, Z_F3, 9.62, 9.45, 10.96, "SK_WhiteSiding", "W", "SK_PlasterCream")

    # ------------------------------------------------------------------
    # D. TWIN MONUMENTAL 2-STORY 4-COLUMN WHITE PORTICOES (EAST 'Σ Κ' FRONT & NORTH PORTICO!)
    # ------------------------------------------------------------------
    # 1. EAST MAIN PEDIMENTED PORTICO (U = 24.32..26.64, V = 14.12..22.92; sv_01, sv_03!)
    g_trim.add_box(24.325, 26.64, 14.12, 22.92, Z_GRADE, Z_F1, "SK_Limestone")
    # 4 Tall Fluted White Tuscan Columns (V = 14.62, 17.18, 19.86, 22.42) w/ square plinths, shafts & capitals!
    for cv in (14.62, 17.18, 19.86, 22.42):
        g_trim.add_box(25.92, 26.52, cv - 0.30, cv + 0.30, Z_F1 + 0.004, Z_F1 + 0.24, "SK_WhiteTrim")
        g_trim.add_cyl(26.22, cv, Z_F1 + 0.24, 6.52, 0.23, "SK_WhiteTrim", 20, r_top=0.19)
        g_trim.add_box(25.96, 26.48, cv - 0.26, cv + 0.26, 6.52, 6.72, "SK_WhiteTrim")
    # Full Classical Entablature + White Triangular Pediment + Charcoal Shingle Portico Roof + 3D Bronze 'Σ Κ'!
    g_trim.add_box(24.325, 26.68, 14.08, 22.96, 6.72, 7.22, "SK_WhiteTrim")
    g_trim.add_gable_tri("V", 26.40, 0.28, 14.02, 23.02, 7.22, 8.85, "SK_WhiteTrim")
    g_roof.add_pitched_slab("U", 24.35, 26.82, 13.92, 7.18, 18.52, 8.95, 0.14, "SK_RoofShingle")
    g_roof.add_pitched_slab("U", 24.35, 26.82, 18.52, 8.95, 23.12, 7.18, 0.14, "SK_RoofShingle")
    add_3d_sigma_kappa(g_trim, "V", 26.68, +1, 18.52, 7.45, h=0.56)
    # Brick-trimmed stone front entry steps + crisp white metal handrails + twin white porch benches (sv_01!)
    for st in range(4):
        g_trim.add_box(26.64 + st * 0.34, 26.64 + (st + 1) * 0.34, 16.50, 20.54, Z_GRADE, Z_F1 - (st + 1) * 0.15, "SK_Limestone")
    for rv in (16.56, 20.48):
        g_trim.add_box(26.68, 27.95, rv - 0.025, rv + 0.025, Z_F1 + 0.42, Z_F1 + 0.48, "SK_WhiteTrim")
        g_trim.add_box(27.85, 27.93, rv - 0.03, rv + 0.03, Z_GRADE + 0.15, Z_F1 + 0.42, "SK_WhiteTrim")
    for bv in (15.70, 21.35):
        g_trim.add_box(24.48, 25.02, bv - 0.65, bv + 0.65, Z_F1 + 0.40, Z_F1 + 0.45, "SK_WhiteTrim")
        g_trim.add_box(24.42, 24.50, bv - 0.65, bv + 0.65, Z_F1 + 0.45, Z_F1 + 0.92, "SK_WhiteTrim")
        for lv in (bv - 0.58, bv + 0.58):
            g_trim.add_box(24.48, 24.98, lv - 0.03, lv + 0.03, Z_F1 + 0.004, Z_F1 + 0.40, "SK_WhiteTrim")
    # Hanging brass entry lantern under East portico ceiling
    g_trim.add_cyl(25.35, 18.52, 4.95, 6.70, 0.014, "SK_DarkIron", 8)
    g_trim.add_cyl(25.35, 18.52, 4.55, 4.95, 0.14, "SK_LEDWarm", 10)
    g_trim.add_cyl(25.35, 18.52, 4.95, 5.05, 0.18, "SK_Brass", 10, r_top=0.05)

    # 2. NORTH SECONDARY 4-COLUMN WHITE PORTICO (U = 7.95..16.89, V = 36.58..38.33; sv_04!)
    g_trim.add_box(7.95, 16.89, 36.585, 38.33, Z_GRADE, Z_F1, "SK_Limestone")
    for cu in (8.45, 11.15, 13.70, 16.40):
        g_trim.add_box(cu - 0.28, cu + 0.28, 37.65, 38.21, Z_F1 + 0.004, Z_F1 + 0.24, "SK_WhiteTrim")
        g_trim.add_cyl(cu, 37.93, Z_F1 + 0.24, 6.45, 0.22, "SK_WhiteTrim", 20, r_top=0.18)
        g_trim.add_box(cu - 0.25, cu + 0.25, 37.68, 38.18, 6.45, 6.65, "SK_WhiteTrim")
    g_trim.add_box(7.90, 16.94, 36.585, 38.38, 6.65, 7.12, "SK_WhiteTrim")
    g_roof.add_box(7.96, 16.88, 36.60, 38.32, 7.12, 7.22, "SK_RoofShingle")
    for st in range(4):
        g_trim.add_box(10.80, 14.05, 38.33 + st * 0.34, 38.33 + (st + 1) * 0.34, Z_GRADE, Z_F1 - (st + 1) * 0.15, "SK_Limestone")

    # ------------------------------------------------------------------
    # E. SITE FEATURES: BRICK RETAINING WALLS, LUSH BOXWOOD HEDGES & LAVENDER 'SIG KAP' BENCH (sv_01..05!)
    # ------------------------------------------------------------------
    # Low SE brick retaining wall along South driveway edge (sv_03, sv_05!)
    g_shell.add_box(24.40, 29.20, 12.20, 12.56, Z_GRADE, 0.62, "SK_BrickRed")
    g_trim.add_box(24.36, 29.24, 12.16, 12.60, 0.62, 0.70, "SK_Limestone")
    # Low North courtyard brick retaining wall + NE entry brick piers (sv_02, sv_04!)
    g_shell.add_box(24.80, 28.40, 36.20, 36.56, Z_GRADE, 0.78, "SK_BrickRed")
    g_trim.add_box(24.76, 28.44, 36.16, 36.60, 0.78, 0.86, "SK_Limestone")
    g_shell.add_box(28.00, 28.60, 35.95, 36.55, Z_GRADE, 1.15, "SK_BrickRed")
    g_trim.add_box(27.95, 28.65, 35.90, 36.60, 1.15, 1.24, "SK_Limestone")
    # Iconic Lavender-Purple 'SIG KAP' Wooden Sorority Bench on NE Front Lawn (sv_02, sv_03!)
    add_sigkap_bench(g_trim, 26.85, 31.60, Z_GRADE)
    # Grounded dark mulch beds + lush dark-forest-green ruffled boxwood foundation shrubs (ZERO floating!)
    g_trim.add_box(24.36, 25.95, 1.20, 12.00, Z_GRADE, 0.08, "SK_Mulch")
    g_trim.add_box(24.65, 26.35, 24.40, 29.00, Z_GRADE, 0.08, "SK_Mulch")
    g_trim.add_box(24.65, 26.35, 31.65, 35.90, Z_GRADE, 0.08, "SK_Mulch")
    for idx_s, sv in enumerate((2.20, 4.40, 6.60, 8.80, 10.90, 25.30, 27.60, 33.40, 35.10)):
        add_organic_shrub(g_trim, 25.35 if sv < 14.0 else 25.55, sv, 0.06, r=0.72 + 0.08*(idx_s % 2), h_scale=1.22 + 0.10*(idx_s % 3))
    for sv in (14.55, 22.50):
        add_organic_shrub(g_trim, 26.85, sv, 0.00, r=0.58, h_scale=1.10, conical=True)
    for sv in (15.45, 21.60):
        add_organic_shrub(g_trim, 27.60, sv, 0.00, r=0.68, h_scale=0.95)
    for idx_s, su in enumerate((1.80, 4.60, 19.60, 22.80)):
        add_organic_shrub(g_trim, su, 37.35, 0.00, r=0.68 + 0.07*(idx_s % 2), h_scale=1.20)

# ==============================================================================
# 7. INTERIOR ARCHITECTURAL HELPERS & MUSEUM-GRADE FURNISHINGS
# ==============================================================================
LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []

def add_downlight(g: MeshGroup, name: str, u: float, v: float, z_clg: float, power: float = 110.0,
                  color=(1.0, 0.93, 0.82), radius: float = 0.13):
    """Recessed warm-white LED ceiling downlight + paired invisible Cycles AREA light (>= 12mm offset -> 0 SAT!)."""
    g.add_cyl(u, v, z_clg - 0.014, z_clg - 0.004, radius + 0.03, "SK_WhiteTrim", 14)
    g.add_cyl(u, v, z_clg - 0.026, z_clg - 0.016, radius, "SK_LEDWarm", 14)
    LIGHTS_SPEC.append((name, (u, v, z_clg - 0.055), (0.65, 0.65), power, color))

def add_chandelier(g: MeshGroup, name: str, u: float, v: float, z_clg: float, power: float = 285.0,
                   drop: float = 0.72, radius: float = 0.42):
    """Classical Colonial satin-brass 6-arm globe chandelier w/ radial brass arms + paired invisible Cycles AREA light."""
    g.add_cyl(u, v, z_clg - 0.025, z_clg - 0.004, 0.11, "SK_Brass", 20)
    g.add_cyl(u, v, z_clg - drop, z_clg - 0.025, 0.018, "SK_Brass", 12)
    g.add_cyl(u, v, z_clg - drop - 0.06, z_clg - drop + 0.06, 0.075, "SK_Brass", 20)
    for k in range(6):
        ang = 2 * math.pi * k / 6
        ca, sa = math.cos(ang), math.sin(ang)
        gx, gy = u + radius * ca, v + radius * sa
        # Radial brass arm connecting central hub cleanly to each sconce cup (0 floating globes!)
        r0, r1 = 0.065, radius - 0.015
        nx, ny = -sa * 0.011, ca * 0.011
        p0 = (u + r0*ca, v + r0*sa); p1 = (u + r1*ca, v + r1*sa)
        g.add_prism([(p0[0]-nx, p0[1]-ny), (p1[0]-nx, p1[1]-ny), (p1[0]+nx, p1[1]+ny), (p0[0]+nx, p0[1]+ny)],
                    z_clg - drop - 0.012, z_clg - drop + 0.012, "SK_Brass")
        g.add_cyl(gx, gy, z_clg - drop - 0.02, z_clg - drop + 0.05, 0.032, "SK_Brass", 14)
        g.add_sphere(gx, gy, z_clg - drop + 0.125, 0.078, 0.078, 0.088, "SK_LEDWarm", 18, 10)
    LIGHTS_SPEC.append((name, (u, v, z_clg - drop - 0.12), (1.05, 1.05), power, (1.0, 0.92, 0.78)))

def add_troffer(g: MeshGroup, name: str, u: float, v: float, z_clg: float, power: float = 220.0,
                w: float = 0.58, l: float = 1.15):
    g.add_box(u - w*0.5, u + w*0.5, v - l*0.5, v + l*0.5, z_clg - 0.016, z_clg - 0.004, "SK_WhiteTrim")
    g.add_box(u - w*0.44, u + w*0.44, v - l*0.46, v + l*0.46, z_clg - 0.028, z_clg - 0.018, "SK_LEDNeutral")
    LIGHTS_SPEC.append((name, (u, v, z_clg - 0.06), (w * 0.95, l * 0.95), power, (0.98, 0.99, 1.0)))

def add_int_door_frame(g: MeshGroup, axis: str, c_wall: float, thick: float, s0: float, s1: float,
                       z_flr: float, z_top: float, has_door: bool = True, door_mat: str = "SK_WhiteTrim"):
    """3-sided white Colonial door jamb + dual-face casing + optional paneled door w/ brass levers (z_flr+0.018 -> 0 SAT!)."""
    jb = 0.040; cw = 0.060; cp = 0.014
    zb0 = z_flr + 0.018  # >= 10mm above floor slab top/inlay -> ZERO floor-jamb SAT!
    def bx(ca, cb, sa, sb, za, zb, mat):
        if axis == "U": g.add_box(sa, sb, ca, cb, za, zb, mat)
        else: g.add_box(ca, cb, sa, sb, za, zb, mat)
    # Jambs strictly inset 8mm inside wall faces & opening reveals -> ZERO wall SAT!
    bx(c_wall + 0.008, c_wall + thick - 0.008, s0 + 0.008, s0 + jb, zb0, z_top - 0.008, "SK_WhiteTrim")
    bx(c_wall + 0.008, c_wall + thick - 0.008, s1 - jb, s1 - 0.008, zb0, z_top - 0.008, "SK_WhiteTrim")
    bx(c_wall + 0.008, c_wall + thick - 0.008, s0 + jb + 0.002, s1 - jb - 0.002, z_top - jb, z_top - 0.008, "SK_WhiteTrim")
    for ca, cb in ((c_wall - 0.018, c_wall - 0.002), (c_wall + thick + 0.002, c_wall + thick + 0.018)):
        bx(ca, cb, s0 - cw, s0 + 0.001, zb0, z_top + cw, "SK_WhiteTrim")
        bx(ca, cb, s1 - 0.001, s1 + cw, zb0, z_top + cw, "SK_WhiteTrim")
        bx(ca, cb, s0 + 0.002, s1 - 0.002, z_top + 0.001, z_top + cw, "SK_WhiteTrim")
    if has_door:
        da, db = s0 + jb + 0.003, s1 - jb - 0.003
        dc0, dc1 = c_wall + 0.044, c_wall + 0.094
        bx(dc0, dc1, da, db, zb0 + 0.004, z_top - jb - 0.003, door_mat)
        lh = db - 0.11
        bx(dc0 - 0.048, dc0 - 0.004, lh - 0.09, lh + 0.02, z_flr + 0.94, z_flr + 0.98, "SK_Brass")
        bx(dc1 + 0.004, dc1 + 0.048, lh - 0.09, lh + 0.02, z_flr + 0.94, z_flr + 0.98, "SK_Brass")

def add_colonial_fireplace(g: MeshGroup, axis: str, c_wall: float, face_dir: int, s_c: float, z_flr: float, art_mat: str = "SK_ArtBotanicalMat"):
    """Georgian carved white colonial fireplace mantel, limestone hearth, glowing embers & framed portrait above."""
    d_h = 0.52; hw = 0.95
    if axis == "V":
        u0 = c_wall if face_dir > 0 else c_wall - d_h
        u1 = c_wall + d_h if face_dir > 0 else c_wall
        uf = u1 if face_dir > 0 else u0
        g.add_box(u0, u1, s_c - hw - 0.16, s_c + hw + 0.16, z_flr + 0.015, z_flr + 0.08, "SK_Limestone")
        # Flanking pilasters & mantel shelf
        g.add_box(u0, u1 - (0.04 if face_dir > 0 else 0), s_c - hw, s_c - 0.52, z_flr + 0.082, z_flr + 1.24, "SK_WhiteTrim")
        g.add_box(u0, u1 - (0.04 if face_dir > 0 else 0), s_c + 0.52, s_c + hw, z_flr + 0.082, z_flr + 1.24, "SK_WhiteTrim")
        g.add_box(u0, u1 + (0.06 if face_dir > 0 else 0), s_c - hw - 0.10, s_c + hw + 0.10, z_flr + 1.24, z_flr + 1.38, "SK_WhiteTrim")
        # Dark firebox + twin brass andirons + charred oak firewood logs + sculpted glowing amber flames!
        fb0 = u0 + 0.04 if face_dir > 0 else u0 + 0.16
        fb1 = u1 - 0.16 if face_dir > 0 else u1 - 0.04
        g.add_box(fb0, fb1, s_c - 0.50, s_c + 0.50, z_flr + 0.082, z_flr + 0.98, "SK_DarkIron")
        uc_f = fb1 + 0.06 if face_dir > 0 else fb0 - 0.06
        for av in (s_c - 0.30, s_c + 0.30):
            g.add_cyl(uc_f, av, z_flr + 0.085, z_flr + 0.34, 0.022, "SK_Brass", 12)
            g.add_sphere(uc_f, av, z_flr + 0.37, 0.040, 0.040, 0.044, "SK_Brass", 14, 8)
        # 3 charred dark oak firewood logs resting on andirons + layered sculpted amber/orange flames
        g.add_cyl_horiz("V", s_c - 0.34, s_c + 0.34, uc_f, z_flr + 0.18, 0.048, "SK_WalnutWood", 12)
        g.add_cyl_horiz("V", s_c - 0.30, s_c + 0.30, uc_f - 0.04*face_dir, z_flr + 0.23, 0.042, "SK_DarkIron", 12)
        g.add_cyl_horiz("V", s_c - 0.24, s_c + 0.24, uc_f + 0.02*face_dir, z_flr + 0.26, 0.036, "SK_WalnutWood", 12)
        for fi, (dfv, fh, fr) in enumerate([(-0.18, 0.20, 0.055), (-0.08, 0.29, 0.068), (0.02, 0.34, 0.075), (0.12, 0.26, 0.062), (0.20, 0.18, 0.048)]):
            g.add_sphere(uc_f, s_c + dfv, z_flr + 0.24 + fh*0.42, fr*0.75, fr, fh*0.62, "SK_FireEmber", 12, 8)
        # Framed botanical painting centered above mantel
        g.add_framed_art("V", c_wall + (0.012 if face_dir > 0 else -0.012), face_dir, s_c, z_flr + 2.02, 0.88, 1.05, art_mat, "SK_Brass")
    else:
        v0 = c_wall if face_dir > 0 else c_wall - d_h
        v1 = c_wall + d_h if face_dir > 0 else c_wall
        g.add_box(s_c - hw - 0.16, s_c + hw + 0.16, v0, v1, z_flr + 0.015, z_flr + 0.08, "SK_Limestone")
        g.add_box(s_c - hw, s_c - 0.52, v0, v1, z_flr + 0.082, z_flr + 1.24, "SK_WhiteTrim")
        g.add_box(s_c + 0.52, s_c + hw, v0, v1, z_flr + 0.082, z_flr + 1.24, "SK_WhiteTrim")
        g.add_box(s_c - hw - 0.10, s_c + hw + 0.10, v0, v1, z_flr + 1.24, z_flr + 1.38, "SK_WhiteTrim")
        g.add_framed_art("U", c_wall + (0.012 if face_dir > 0 else -0.012), face_dir, s_c, z_flr + 2.02, 0.88, 1.05, art_mat, "SK_Brass")

def add_plush_sofa(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N", mat: str = "SK_SofaCream", length: float = 2.05):
    """Contoured Georgian parlor sofa / armchair w/ tapered turned legs, multi-cushion seat deck, rounded rolled arms & plump pillows!"""
    hl = length * 0.5
    def bx(a0, a1, b0, b1, za, zb, m):
        if facing == "N":   g.add_box(u + a0, u + a1, v + b0, v + b1, z0 + za, z0 + zb, m)
        elif facing == "S": g.add_box(u - a1, u - a0, v - b1, v - b0, z0 + za, z0 + zb, m)
        elif facing == "E": g.add_box(u + b0, u + b1, v - a1, v - a0, z0 + za, z0 + zb, m)
        else:               g.add_box(u - b1, u - b0, v + a0, v + a1, z0 + za, z0 + zb, m)
    def pt(a, b, dz):
        if facing == "N":   return (u + a, v + b, z0 + dz)
        elif facing == "S": return (u - a, v - b, z0 + dz)
        elif facing == "E": return (u + b, v - a, z0 + dz)
        else:               return (u - b, v + a, z0 + dz)
    # Tapered walnut legs
    for la in (-hl + 0.11, hl - 0.11):
        for lb in (-0.34, 0.34):
            px, py, pz = pt(la, lb, 0.0)
            g.add_cyl(px, py, pz, pz + 0.15, 0.028, "SK_WalnutWood", 12, r_top=0.036)
    # Upholstered base skirt
    bx(-hl + 0.03, hl - 0.03, -0.42, 0.42, 0.15, 0.33, mat)
    # Separate sculpted seat cushions w/ soft rounded front bullnose edge (strictly in front of backrest -> 0 sofa SAT!)
    n_cush = 3 if length >= 1.95 else (2 if length >= 1.35 else 1)
    cw_span = (length - 0.38) / n_cush
    for ci in range(n_cush):
        ca0 = -hl + 0.19 + ci * cw_span + 0.012
        ca1 = -hl + 0.19 + (ci + 1) * cw_span - 0.012
        bx(ca0, ca1, -0.228, 0.38, 0.335, 0.465, mat)
        px, py, pz = pt(0.5*(ca0+ca1), 0.37, 0.40)
        rx = 0.5*(ca1-ca0)
        g.add_sphere(px, py, pz, rx if facing in ("N","S") else 0.085, 0.085 if facing in ("N","S") else rx, 0.068, mat, 14, 8)
    # Sculpted Georgian backrest + tailored plush tufted back cushions (sleek upholstered silhouette, no round balls!)
    bx(-hl + 0.04, hl - 0.04, -0.42, -0.26, 0.338, 0.80, mat)
    for ci in range(n_cush):
        ca0 = -hl + 0.19 + ci * cw_span + 0.014
        ca1 = -hl + 0.19 + (ci + 1) * cw_span - 0.014
        bx(ca0, ca1, -0.248, -0.145, 0.472, 0.82, mat)
        if facing in ("N", "S"):
            g.add_cyl_horiz("U", u + (ca0 if facing == "N" else -ca1), u + (ca1 if facing == "N" else -ca0),
                            v + (-0.20 if facing == "N" else 0.20), z0 + 0.82, 0.055, mat, 12)
        else:
            g.add_cyl_horiz("V", v + (-ca1 if facing == "E" else ca0), v + (-ca0 if facing == "E" else ca1),
                            u + (-0.20 if facing == "E" else 0.20), z0 + 0.82, 0.055, mat, 12)
    # Classic rolled Colonial armrests (strictly in front of backrest -0.232..0.38 -> ZERO sofa SAT!)
    for side_a in (-hl + 0.10, hl - 0.10):
        bx(side_a - 0.082, side_a + 0.082, -0.232, 0.38, 0.342, 0.57, mat)
        if facing in ("N", "S"):
            g.add_cyl_horiz("V", v - 0.37, v + 0.37, u + (side_a if facing == "N" else -side_a), z0 + 0.60, 0.088, mat, 14)
        else:
            g.add_cyl_horiz("U", u - 0.37, u + 0.37, v + (-side_a if facing == "E" else side_a), z0 + 0.60, 0.088, mat, 14)
    # Plump rounded accent throw pillows (lavender on cream sofa, cream on lavender sofa!)
    p_mat = "SK_SofaCream" if mat == "SK_SofaLavender" else "SK_SofaLavender"
    for side_p in (-hl + 0.31, hl - 0.31) if length >= 1.4 else (0.0,):
        px, py, pz = pt(side_p, -0.10, 0.58)
        g.add_sphere(px, py, pz, 0.14 if facing in ("N","S") else 0.085, 0.085 if facing in ("N","S") else 0.14, 0.145, p_mat, 14, 8)

def add_baby_grand_piano(g: MeshGroup, u: float, v: float, z0: float):
    """Glossy ebony baby grand piano w/ curved tail, propped lid, ivory keyboard, pedal lyre & bench."""
    for lu, lv in ((u - 0.68, v - 0.48), (u + 0.68, v - 0.48), (u, v + 0.78)):
        g.add_cyl(lu, lv, z0, z0 + 0.70, 0.042, "SK_PianoEbony", 12)
    # Sculpted grand body + strictly disjoint half-circle tail prism (ZERO piano same-mat SAT!)
    g.add_box(u - 0.72, u + 0.72, v - 0.55, v + 0.25, z0 + 0.70, z0 + 0.96, "SK_PianoEbony")
    tail_pts = [(u + 0.68 * math.cos(math.pi * k / 12), v + 0.254 + 0.68 * math.sin(math.pi * k / 12)) for k in range(13)]
    g.add_prism(tail_pts, z0 + 0.70, z0 + 0.96, "SK_PianoEbony")
    # Keyboard deck & crisp white/black keys
    g.add_box(u - 0.68, u + 0.68, v - 0.78, v - 0.55, z0 + 0.68, z0 + 0.76, "SK_PianoEbony")
    g.add_box(u - 0.62, u + 0.62, v - 0.76, v - 0.58, z0 + 0.762, z0 + 0.79, "SK_Porcelain")
    # Brass pedal lyre & ebony piano bench
    g.add_cyl(u, v - 0.38, z0 + 0.12, z0 + 0.68, 0.022, "SK_Brass", 8)
    g.add_box(u - 0.14, u + 0.14, v - 0.42, v - 0.34, z0 + 0.08, z0 + 0.12, "SK_Brass")
    g.add_box(u - 0.38, u + 0.38, v - 1.24, v - 0.90, z0 + 0.45, z0 + 0.50, "SK_PianoEbony")
    for lu in (u - 0.34, u + 0.34):
        for lv in (v - 1.20, v - 0.94):
            g.add_box(lu - 0.02, lu + 0.02, lv - 0.02, lv + 0.02, z0, z0 + 0.45, "SK_PianoEbony")

def add_stocked_bookcase(g: MeshGroup, axis: str, c_wall: float, face_dir: int, s_c: float, z0: float, w: float = 1.40, h: float = 2.05):
    """Walnut bookcase w/ dark backing & 4 shelves densely stocked with varied slender books (0 sparse Lego blocks!)."""
    d = 0.34; hw = w * 0.5
    b_mats = ["SK_BookRed", "SK_BookNavy", "SK_BookGreen", "SK_BookTan", "SK_CrestMaroon", "SK_WalnutWood"]
    def bx(d0, d1, sa, sb, za, zb, m):
        ca, cb = (c_wall + d0, c_wall + d1) if face_dir > 0 else (c_wall - d1, c_wall - d0)
        if axis == "U": g.add_box(sa, sb, ca, cb, z0 + za, z0 + zb, m)
        else: g.add_box(ca, cb, sa, sb, z0 + za, z0 + zb, m)
    bx(0.01, 0.035, s_c - hw + 0.042, s_c + hw - 0.042, 0.00, h - 0.052, "SK_WalnutWood")  # Rabbeted back strictly between sides -> 0 SAT!
    bx(0.036, d, s_c - hw, s_c - hw + 0.04, 0.00, h - 0.052, "SK_WalnutWood")     # Left side
    bx(0.036, d, s_c + hw - 0.04, s_c + hw, 0.00, h - 0.052, "SK_WalnutWood")     # Right side
    bx(0.036, d + 0.02, s_c - hw - 0.02, s_c + hw + 0.02, h - 0.05, h + 0.02, "SK_WalnutWood")  # Crown
    for sh_i, sz in enumerate((0.08, 0.54, 1.00, 1.46)):
        bx(0.038, d - 0.01, s_c - hw + 0.042, s_c + hw - 0.042, sz, sz + 0.03, "SK_WalnutWood")
        # Pack 14 slender varied books across each shelf!
        cur_s = s_c - hw + 0.07
        k = 0
        while cur_s + 0.075 < s_c + hw - 0.07:
            bw = 0.055 + 0.018 * ((k + sh_i) % 3)
            bh = 0.24 + 0.08 * ((k * 3 + sh_i) % 3)
            bx(0.05, d - 0.05, cur_s, cur_s + bw - 0.006, sz + 0.034, sz + 0.034 + bh, b_mats[(k + sh_i * 2) % len(b_mats)])
            cur_s += bw
            k += 1

def add_dining_chair(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N", seat_mat: str = "SK_SofaCream"):
    """Clean Colonial walnut dining chair (zero backrest rod clipping, zero SAT!)."""
    def bx(a0, a1, b0, b1, za, zb, m):
        if facing == "N":   g.add_box(u + a0, u + a1, v + b0, v + b1, z0 + za, z0 + zb, m)
        elif facing == "S": g.add_box(u - a1, u - a0, v - b1, v - b0, z0 + za, z0 + zb, m)
        elif facing == "E": g.add_box(u + b0, u + b1, v - a1, v - a0, z0 + za, z0 + zb, m)
        else:               g.add_box(u - b1, u - b0, v + a0, v + a1, z0 + za, z0 + zb, m)
    for la in (-0.18, 0.18):
        for lb in (-0.18, 0.18):
            bx(la - 0.018, la + 0.018, lb - 0.018, lb + 0.018, 0.00, 0.44, "SK_WalnutWood")
    bx(-0.21, 0.21, -0.21, 0.21, 0.44, 0.48, "SK_WalnutWood")
    bx(-0.19, 0.19, -0.19, 0.19, 0.482, 0.515, seat_mat)
    # Clean rear vertical walnut stiles & crest rail (strictly non-overlapping!)
    bx(-0.20, -0.16, -0.22, -0.18, 0.482, 0.88, "SK_WalnutWood")
    bx(0.16, 0.20, -0.22, -0.18, 0.482, 0.88, "SK_WalnutWood")
    bx(-0.158, 0.158, -0.22, -0.18, 0.74, 0.87, "SK_WalnutWood")
    bx(-0.04, 0.04, -0.215, -0.185, 0.485, 0.738, "SK_WalnutWood")

def add_banquet_table(g: MeshGroup, u: float, v: float, z0: float, w: float = 2.10, l: float = 0.96, axis: str = "U"):
    """Walnut sorority dining hall banquet table + 6 upholstered chairs (pedestal strictly above foot -> 0 walnut SAT!)."""
    if axis == "U":
        g.add_box(u - w*0.5, u + w*0.5, v - l*0.5, v + l*0.5, z0 + 0.72, z0 + 0.765, "SK_WalnutWood")
        for lu in (u - w*0.36, u + w*0.36):
            g.add_cyl(lu, v, z0 + 0.052, z0 + 0.718, 0.055, "SK_WalnutWood", 14)
            g.add_box(lu - 0.08, lu + 0.08, v - 0.34, v + 0.34, z0, z0 + 0.05, "SK_WalnutWood")
        for cu in (u - 0.68, u, u + 0.68):
            add_dining_chair(g, cu, v - l*0.5 - 0.28, z0, "N")
            add_dining_chair(g, cu, v + l*0.5 + 0.28, z0, "S")
    else:
        g.add_box(u - l*0.5, u + l*0.5, v - w*0.5, v + w*0.5, z0 + 0.72, z0 + 0.765, "SK_WalnutWood")
        for lv in (v - w*0.36, v + w*0.36):
            g.add_cyl(u, lv, z0 + 0.052, z0 + 0.718, 0.055, "SK_WalnutWood", 14)
            g.add_box(u - 0.34, u + 0.34, lv - 0.08, lv + 0.08, z0, z0 + 0.05, "SK_WalnutWood")
        for cv in (v - 0.68, v, v + 0.68):
            add_dining_chair(g, u - l*0.5 - 0.28, cv, z0, "E")
            add_dining_chair(g, u + l*0.5 + 0.28, cv, z0, "W")

def add_nightstand(g: MeshGroup, u: float, v: float, z0: float, face_dir: str = "S", has_lamp: bool = True):
    """Articulated 2-drawer Colonial walnut nightstand w/ beveled top, brass pulls & optional glowing brass bedside lamp!"""
    def bx(a0, a1, b0, b1, za, zb, m):
        if face_dir == "N":   g.add_box(u + a0, u + a1, v + b0, v + b1, z0 + za, z0 + zb, m)
        elif face_dir == "S": g.add_box(u - a1, u - a0, v - b1, v - b0, z0 + za, z0 + zb, m)
        elif face_dir == "E": g.add_box(u + b0, u + b1, v - a1, v - a0, z0 + za, z0 + zb, m)
        else:                 g.add_box(u - b1, u - b0, v + a0, v + a1, z0 + za, z0 + zb, m)
    for la in (-0.22, 0.22):
        for lb in (-0.19, 0.19):
            bx(la - 0.02, la + 0.02, lb - 0.02, lb + 0.02, 0.00, 0.08, "SK_WalnutWood")
    bx(-0.25, 0.25, -0.22, 0.22, 0.08, 0.54, "SK_WarmOak")
    bx(-0.27, 0.27, -0.24, 0.24, 0.54, 0.58, "SK_WalnutWood")
    for k in range(2):
        za = 0.12 + k * 0.20
        bx(-0.21, 0.21, 0.222, 0.240, za, za + 0.16, "SK_WalnutWood")
        bx(-0.07, 0.07, 0.242, 0.258, za + 0.065, za + 0.095, "SK_Brass")
    if has_lamp:
        g.add_cyl(u, v, z0 + 0.582, z0 + 0.80, 0.048, "SK_Brass", 14, r_top=0.020)
        g.add_cyl(u, v, z0 + 0.77, z0 + 0.97, 0.125, "SK_SofaCream", 18, r_top=0.082)

def add_bed(g: MeshGroup, u: float, v: float, z0: float, head_dir: str = "N", w: float = 1.06, l: float = 1.98, quilt: str = "SK_QuiltPlum"):
    """Sculpted sorority suite bed w/ paneled walnut headboard, softly draped overhanging quilt, folded throw & plump smooth pillows!"""
    hw, hl = w * 0.5, l * 0.5
    def bx(a0, a1, b0, b1, za, zb, m):
        if head_dir == "N":   g.add_box(u + a0, u + a1, v + b0, v + b1, z0 + za, z0 + zb, m)
        elif head_dir == "S": g.add_box(u - a1, u - a0, v - b1, v - b0, z0 + za, z0 + zb, m)
        elif head_dir == "E": g.add_box(u + b0, u + b1, v - a1, v - a0, z0 + za, z0 + zb, m)
        else:                 g.add_box(u - b1, u - b0, v + a0, v + a1, z0 + za, z0 + zb, m)
    def pt(a, b, dz):
        if head_dir == "N":   return (u + a, v + b, z0 + dz)
        elif head_dir == "S": return (u - a, v - b, z0 + dz)
        elif head_dir == "E": return (u + b, v - a, z0 + dz)
        else:                 return (u - b, v + a, z0 + dz)
    for la in (-hw + 0.06, hw - 0.06):
        for lb in (-hl + 0.06, hl - 0.06):
            bx(la - 0.03, la + 0.03, lb - 0.03, lb + 0.03, 0.00, 0.24, "SK_WalnutWood")
    bx(-hw, hw, -hl, hl, 0.24, 0.36, "SK_WalnutWood")            # Bed frame
    bx(-hw - 0.02, hw + 0.02, hl - 0.06, hl + 0.02, 0.362, 1.10, "SK_WalnutWood")  # Headboard
    bx(-hw - 0.04, hw + 0.04, hl - 0.07, hl + 0.03, 1.102, 1.16, "SK_WalnutWood")  # Molded headboard crown
    bx(-hw + 0.03, hw - 0.03, -hl + 0.03, hl - 0.07, 0.362, 0.54, "SK_QuiltCream") # Crisp fitted sheet/mattress
    # Softly draped duvet top + strictly disjoint overhanging side & foot skirts + cuff behind duvet (ZERO bed SAT!)
    bx(-hw + 0.01, hw - 0.01, -hl + 0.01, hl - 0.50, 0.548, 0.595, quilt)
    bx(-hw - 0.032, -hw - 0.002, -hl + 0.01, hl - 0.50, 0.39, 0.588, quilt)        # Left draped skirt
    bx(hw + 0.002, hw + 0.032, -hl + 0.01, hl - 0.50, 0.39, 0.588, quilt)          # Right draped skirt
    bx(-hw - 0.028, hw + 0.028, -hl - 0.032, -hl - 0.002, 0.39, 0.588, quilt)      # Foot draped skirt
    # Folded crisp white top sheet cuff strictly behind duvet edge -> ZERO Porcelain/Quilt SAT!
    bx(-hw + 0.015, hw - 0.015, hl - 0.492, hl - 0.38, 0.548, 0.602, "SK_Porcelain")
    p_offs = (-0.24, 0.24) if w >= 1.25 else (0.0,)
    pr_w = 0.26 if w >= 1.25 else (hw * 0.68)
    for po in p_offs:
        px, py, pz = pt(po, hl - 0.27, 0.605)
        g.add_sphere(px, py, pz, pr_w if head_dir in ("N","S") else 0.16, 0.16 if head_dir in ("N","S") else pr_w, 0.095, "SK_Porcelain", 16, 8)

def add_dresser_and_desk(g: MeshGroup, u_dr: float, v_dr: float, dr_face: str, u_dk: float, v_dk: float, dk_face: str, z0: float):
    """Articulated 4-drawer walnut dresser w/ brass pulls + study desk w/ pedestal drawers & chair!"""
    def bx(uc, vc, fdir, a0, a1, b0, b1, za, zb, m):
        if fdir == "N":   g.add_box(uc + a0, uc + a1, vc + b0, vc + b1, z0 + za, z0 + zb, m)
        elif fdir == "S": g.add_box(uc - a1, uc - a0, vc - b1, vc - b0, z0 + za, z0 + zb, m)
        elif fdir == "E": g.add_box(uc + b0, uc + b1, vc - a1, vc - a0, z0 + za, z0 + zb, m)
        else:             g.add_box(uc - b1, uc - b0, vc + a0, vc + a1, z0 + za, z0 + zb, m)
    # 4-Drawer Dresser (0.90 x 0.48 x 1.06 m)
    bx(u_dr, v_dr, dr_face, -0.45, 0.45, -0.24, 0.24, 0.00, 1.02, "SK_WarmOak")
    bx(u_dr, v_dr, dr_face, -0.47, 0.47, -0.26, 0.26, 1.02, 1.06, "SK_WalnutWood")
    for k in range(4):
        za = 0.08 + k * 0.23
        bx(u_dr, v_dr, dr_face, -0.40, 0.40, 0.242, 0.262, za, za + 0.19, "SK_WalnutWood")
        bx(u_dr, v_dr, dr_face, -0.12, 0.12, 0.264, 0.282, za + 0.08, za + 0.11, "SK_Brass")
    # Study Desk (1.10 x 0.56 x 0.75 m) w/ right 3-drawer pedestal & chair
    bx(u_dk, v_dk, dk_face, -0.55, 0.55, -0.28, 0.28, 0.71, 0.75, "SK_WalnutWood")
    bx(u_dk, v_dk, dk_face, -0.52, -0.46, -0.24, 0.24, 0.00, 0.71, "SK_WalnutWood")
    bx(u_dk, v_dk, dk_face, 0.18, 0.52, -0.24, 0.24, 0.00, 0.71, "SK_WarmOak")
    for k in range(3):
        za = 0.06 + k * 0.21
        bx(u_dk, v_dk, dk_face, 0.21, 0.49, 0.242, 0.258, za, za + 0.17, "SK_WalnutWood")
        bx(u_dk, v_dk, dk_face, 0.30, 0.40, 0.260, 0.275, za + 0.07, za + 0.095, "SK_Brass")
    # Chair tucked neatly in front of desk
    off = {"N": (0, 0.52, "S"), "S": (0, -0.52, "N"), "E": (0.52, 0, "W"), "W": (-0.52, 0, "E")}[dk_face]
    add_dining_chair(g, u_dk + off[0], v_dk + off[1], z0, off[2], "SK_SofaLavender")

def add_community_bath(g_int: MeshGroup, g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                       z_flr: float, z_clg: float, tag: str, n_sinks: int = 2, has_shower: bool = True):
    """Tiled Sorority Community Bathroom: mosaic floor, subway-tile wainscot, punched marble vanity w/ recessed hollow
    porcelain sinks, Shaker doors w/ chrome pulls, reflective mirror, enclosed toilet stalls & walk-in shower!"""
    g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, z_flr + 0.008, z_flr + 0.016, "SK_BathFloor")
    # Punched marble vanity along North wall (v1 - 0.62 .. v1 - 0.03)
    vu0 = u0 + 0.15
    vu1 = min(u0 + 0.15 + n_sinks * 0.92, u1 - (1.45 if has_shower else 0.15))
    vv0, vv1 = v1 - 0.60, v1 - 0.03
    # Continuous 4-wall subway-tile wainscot (strictly inset inside bath walls, clearing doorway!)
    g_int.add_box(u0 + 0.02, u1 - 0.02, v1 - 0.026, v1 - 0.010, z_flr + 0.02, z_flr + 1.40, "SK_SubwayTile")
    g_int.add_box(u1 - 0.026, u1 - 0.010, v0 + 0.02, v1 - 0.030, z_flr + 0.02, z_flr + 1.40, "SK_SubwayTile")
    g_int.add_box(u0 + 0.02, u1 - 0.030, v0 + 0.010, v0 + 0.026, z_flr + 0.02, z_flr + 1.40, "SK_SubwayTile")
    # Vanity base w/ recessed toe-kick, Shaker cabinet doors & chrome pulls!
    g_furn.add_box(vu0 + 0.02, vu1 - 0.02, vv0 + 0.12, vv1, z_flr + 0.02, z_flr + 0.10, "SK_DarkIron")
    g_furn.add_box(vu0, vu1, vv0 + 0.06, vv1, z_flr + 0.10, z_flr + 0.80, "SK_WhiteTrim")
    dw = (vu1 - vu0 - 0.12) / (n_sinks * 2)
    for k in range(n_sinks * 2):
        da = vu0 + 0.06 + k * dw + 0.015
        db = vu0 + 0.06 + (k + 1) * dw - 0.015
        g_furn.add_box(da, db, vv0 + 0.042, vv0 + 0.058, z_flr + 0.16, z_flr + 0.73, "SK_WarmOak")
        hx = db - 0.06 if k % 2 == 0 else da + 0.06
        g_furn.add_cyl(hx, vv0 + 0.032, z_flr + 0.48, z_flr + 0.58, 0.008, "SK_Chrome", 8)
    # Punched marble deck strictly around n_sinks hollow rectangular porcelain undermount bowls (ZERO corner holes!)
    g_furn.add_box(vu0, vu1, vv0, vv0 + 0.11, z_flr + 0.80, z_flr + 0.85, "SK_MarbleTop")
    g_furn.add_box(vu0, vu1, vv1 - 0.13, vv1, z_flr + 0.80, z_flr + 0.85, "SK_MarbleTop")
    g_furn.add_box(vu0, vu1, vv1 - 0.03, vv1, z_flr + 0.85, z_flr + 0.96, "SK_MarbleTop")
    prev_u = vu0
    for k in range(n_sinks):
        su = vu0 + (vu1 - vu0) * (k + 0.5) / n_sinks
        g_furn.add_box(prev_u, su - 0.21, vv0 + 0.11, vv1 - 0.13, z_flr + 0.80, z_flr + 0.85, "SK_MarbleTop")
        # Real 14cm deep hollow porcelain basin + chrome drain + arched faucet
        g_furn.add_box(su - 0.21, su + 0.21, vv0 + 0.11, vv1 - 0.13, z_flr + 0.65, z_flr + 0.68, "SK_Porcelain")
        g_furn.add_box(su - 0.21, su - 0.175, vv0 + 0.112, vv1 - 0.132, z_flr + 0.682, z_flr + 0.845, "SK_Porcelain")
        g_furn.add_box(su + 0.175, su + 0.21, vv0 + 0.112, vv1 - 0.132, z_flr + 0.682, z_flr + 0.845, "SK_Porcelain")
        g_furn.add_box(su - 0.173, su + 0.173, vv0 + 0.112, vv0 + 0.145, z_flr + 0.682, z_flr + 0.845, "SK_Porcelain")
        g_furn.add_box(su - 0.173, su + 0.173, vv1 - 0.165, vv1 - 0.132, z_flr + 0.682, z_flr + 0.845, "SK_Porcelain")
        g_furn.add_cyl(su, vv0 + 0.28, z_flr + 0.682, z_flr + 0.696, 0.028, "SK_DarkIron", 10)
        g_furn.add_cyl(su, vv1 - 0.08, z_flr + 0.852, z_flr + 1.04, 0.014, "SK_Chrome", 10)
        g_furn.add_box(su - 0.014, su + 0.014, vv1 - 0.23, vv1 - 0.08, z_flr + 1.02, z_flr + 1.05, "SK_Chrome")
        prev_u = su + 0.21
    g_furn.add_box(prev_u, vu1, vv0 + 0.11, vv1 - 0.13, z_flr + 0.80, z_flr + 0.85, "SK_MarbleTop")
    # Chrome-framed mirror + linear brushed-chrome LED vanity light bar + soap pumps, wall paper-towel dispenser & waste bin!
    g_furn.add_box(vu0 + 0.06, vu1 - 0.06, v1 - 0.052, v1 - 0.028, z_flr + 1.08, z_flr + 1.98, "SK_Chrome")
    g_furn.add_box(vu0 + 0.10, vu1 - 0.10, v1 - 0.060, v1 - 0.054, z_flr + 1.12, z_flr + 1.94, "SK_Mirror")
    # Linear brushed-chrome & warm LED vanity light bar above mirror
    g_furn.add_box(vu0 + 0.20, vu1 - 0.20, v1 - 0.10, v1 - 0.028, z_flr + 2.04, z_flr + 2.11, "SK_Chrome")
    g_furn.add_box(vu0 + 0.24, vu1 - 0.24, v1 - 0.112, v1 - 0.102, z_flr + 2.048, z_flr + 2.102, "SK_LEDWarm")
    g_furn.add_box(vu0 + 0.08, vu0 + 0.24, vv1 - 0.12, vv1 - 0.04, z_flr + 0.852, z_flr + 1.02, "SK_Porcelain")
    g_furn.add_cyl(vu0 + 0.20, vv0 - 0.16, z_flr + 0.02, z_flr + 0.42, 0.12, "SK_Stainless", 16)
    # Wall-mounted stainless paper-towel dispenser beside vanity (left wall u0+0.02..u0+0.13)
    g_furn.add_box(u0 + 0.02, u0 + 0.13, vv0 - 0.46, vv0 - 0.14, z_flr + 1.12, z_flr + 1.54, "SK_Stainless")
    # Enclosed Toilet Stall on East end (u1 - 1.28 .. u1 - 0.04, v1 - 1.66 .. v1 - 0.04) w/ flush closed pilasters, ajar South-facing door & visible porcelain toilet!
    if u1 - u0 > 2.40:
        su_f, sv_f = u1 - 1.26, v1 - 1.64
        # West divider panel strictly clear of front pilaster (sv_f + 0.042 -> 0 SK_StallPanel SAT!)
        g_furn.add_box(su_f - 0.022, su_f + 0.022, sv_f + 0.042, v1 - 0.04, z_flr + 0.28, z_flr + 1.98, "SK_StallPanel")
        # Front pilasters grounded to floor + continuous chrome headrail
        g_furn.add_box(su_f - 0.032, su_f + 0.18, sv_f - 0.030, sv_f + 0.030, z_flr + 0.02, z_flr + 2.04, "SK_StallPanel")
        g_furn.add_box(u1 - 0.22, u1 - 0.032, sv_f - 0.030, sv_f + 0.030, z_flr + 0.02, z_flr + 2.04, "SK_StallPanel")
        g_furn.add_box(su_f - 0.038, u1 - 0.030, sv_f - 0.036, sv_f + 0.036, z_flr + 2.042, z_flr + 2.09, "SK_Chrome")
        # Hinged stall door cleanly framed between pilasters, swung 58 deg inward from East pilaster revealing porcelain toilet!
        dw_s = (u1 - 0.235) - (su_f + 0.195)
        ang = math.radians(58.0)
        p0 = (u1 - 0.235, sv_f); p1 = (p0[0] - dw_s*math.cos(ang), p0[1] + dw_s*math.sin(ang))
        nx, ny = math.sin(ang)*0.016, math.cos(ang)*0.016
        g_furn.add_prism([(p0[0]-nx, p0[1]-ny), (p1[0]-nx, p1[1]-ny), (p1[0]+nx, p1[1]+ny), (p0[0]+nx, p0[1]+ny)],
                         z_flr + 0.30, z_flr + 1.96, "SK_StallPanel")
        tu, tv = u1 - 0.62, v1 - 0.44
        g_furn.add_cyl(tu, tv - 0.05, z_flr + 0.02, z_flr + 0.40, 0.17, "SK_Porcelain", 16, r_top=0.20)
        g_furn.add_box(tu - 0.19, tu + 0.19, tv + 0.08, v1 - 0.05, z_flr + 0.38, z_flr + 0.78, "SK_Porcelain")
        g_furn.add_cyl(tu - 0.14, tv + 0.07, z_flr + 0.70, z_flr + 0.72, 0.02, "SK_Chrome", 8)
    if has_shower and (v1 - v0) > 2.80:
        # Walk-in subway-tiled shower stall in SW corner (u0+0.04..u0+1.15, v0+0.04..v0+1.10) w/ curb, valve, drain & chrome showerhead!
        g_furn.add_box(u0 + 0.04, u0 + 1.15, v0 + 1.02, v0 + 1.12, z_flr + 0.018, z_flr + 0.14, "SK_MarbleTop")
        g_furn.add_box(u0 + 1.08, u0 + 1.16, v0 + 0.04, v0 + 1.02, z_flr + 0.018, z_flr + 2.08, "SK_SubwayTile")
        g_furn.add_cyl(u0 + 0.58, v0 + 0.14, z_flr + 1.88, z_flr + 1.96, 0.045, "SK_Chrome", 12)
        g_furn.add_box(u0 + 0.56, u0 + 0.60, v0 + 0.03, v0 + 0.16, z_flr + 1.94, z_flr + 1.98, "SK_Chrome")
        g_furn.add_cyl(u0 + 0.58, v0 + 0.06, z_flr + 1.12, z_flr + 1.24, 0.055, "SK_Chrome", 12)
        g_furn.add_cyl(u0 + 0.58, v0 + 0.56, z_flr + 0.018, z_flr + 0.030, 0.045, "SK_Chrome", 12)
    add_troffer(g_furn, f"LT_Bath_{tag}", 0.5*(u0+u1), 0.5*(v0+v1), z_clg, power=180.0, w=0.52, l=1.00)

def add_switchback_stair(g_int: MeshGroup, g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                         z_bot: float, z_top: float, tag: str):
    """Code-compliant grounded Colonial switchback staircase w/ 4 support columns, monolithic smooth sloped white-plaster waist
    soffits on BOTH flights (ZERO sawtooth blocks protruding underneath!), walnut treads & dense 2-per-tread white balusters!"""
    um = 0.5 * (u0 + u1)
    z_mid = 0.5 * (z_bot + z_top)
    v_land = v1 - 1.15
    # Grounded mid-landing slab + 4 solid square white structural columns extending straight down to z_bot!
    g_int.add_box(u0 + 0.02, u1 - 0.02, v_land, v1 - 0.02, z_mid - 0.16, z_mid, "SK_WalnutWood", {"D": "SK_CeilingWhite"})
    for cu in (u0 + 0.08, u1 - 0.08):
        for cv in (v_land + 0.06, v1 - 0.08):
            g_furn.add_box(cu - 0.055, cu + 0.055, cv - 0.055, cv + 0.055, z_bot + 0.018, z_mid - 0.162, "SK_WhiteTrim")
    n_st = 9
    dv = (v_land - 0.01 - (v0 + 0.15)) / n_st
    dz = (z_mid - z_bot) / n_st
    # Flight 1: Monolithic smooth sloped waist carriage strictly BELOW treads & >= 15mm clear of risers/tread ends (0 SAT!)
    g_int.add_pitched_slab("U", u0 + 0.04, um - 0.06, v0 + 0.185, z_bot + 0.04, v_land - 0.035, z_mid - 0.04, 0.20,
                           "SK_WhiteTrim", "SK_CeilingWhite", "SK_WhiteTrim")
    for k in range(n_st):
        va = v0 + 0.15 + k * dv
        vb = va + dv - 0.002
        za = z_bot + k * dz
        zb = z_bot + (k + 1) * dz
        # Clean vertical white riser face strictly ABOVE the sloped waist soffit (10mm clear of soffit front edge -> 0 SAT!)
        g_int.add_box(u0 + 0.052, um - 0.072, va + 0.002, va + 0.036, max(z_bot + 0.020, za + 0.004), zb - 0.032, "SK_WhiteTrim")
        g_furn.add_box(u0 + 0.04, um - 0.06, va - 0.008, vb, zb - 0.032, zb, "SK_WalnutWood")
        for bfrac in (0.25, 0.72):
            g_furn.add_box(um - 0.105, um - 0.075, va + dv*bfrac, va + dv*bfrac + 0.030, zb + 0.004, zb + 0.90, "SK_WhiteTrim")
    # Flight 2: Monolithic smooth sloped waist carriage strictly BELOW treads & >= 15mm clear of risers/tread ends (0 SAT!)
    g_int.add_pitched_slab("U", um + 0.06, u1 - 0.04, v0 + 0.185, z_top - 0.04, v_land - 0.035, z_mid - 0.04, 0.20,
                           "SK_WhiteTrim", "SK_CeilingWhite", "SK_WhiteTrim")
    dz2 = (z_top - z_mid) / n_st
    for k in range(n_st):
        vb = (v_land - 0.012) - k * dv
        va = vb - dv + 0.002
        za = z_mid + k * dz2
        zb = z_mid + (k + 1) * dz2
        # Clean vertical white riser face strictly ABOVE the sloped waist soffit (10mm clear of soffit end -> 0 SAT!)
        g_int.add_box(um + 0.072, u1 - 0.052, vb - 0.036, vb - 0.002, za + 0.004, zb - 0.032, "SK_WhiteTrim")
        g_furn.add_box(um + 0.06, u1 - 0.04, va, vb + 0.008, zb - 0.032, zb, "SK_WalnutWood")
        for bfrac in (0.25, 0.72):
            g_furn.add_box(um + 0.075, um + 0.105, va + dv*bfrac, va + dv*bfrac + 0.030, zb + 0.004, zb + 0.90, "SK_WhiteTrim")
    # Newel posts at bottom, mid-landing (strictly on landing v_land+0.005 -> 0 riser SAT!) & top + sloped walnut handrails
    g_furn.add_box(um - 0.14, um - 0.04, v0 + 0.10, v0 + 0.20, z_bot + 0.018, z_bot + 1.02, "SK_WhiteTrim")
    g_furn.add_box(um - 0.14, um - 0.04, v_land + 0.005, v_land + 0.105, z_mid + 0.004, z_mid + 1.02, "SK_WhiteTrim")
    g_furn.add_box(um + 0.04, um + 0.14, v_land + 0.005, v_land + 0.105, z_mid + 0.004, z_mid + 1.02, "SK_WhiteTrim")
    g_furn.add_box(um + 0.04, um + 0.14, v0 + 0.10, v0 + 0.20, z_top + 0.004, z_top + 1.02, "SK_WhiteTrim")
    g_furn.add_pitched_slab("U", um - 0.12, um - 0.06, v0 + 0.16, z_bot + 0.98, v_land, z_mid + 0.98, 0.06, "SK_WalnutWood", "SK_WalnutWood", "SK_WalnutWood")
    g_furn.add_pitched_slab("U", um + 0.06, um + 0.12, v0 + 0.16, z_top + 0.98, v_land, z_mid + 0.98, 0.06, "SK_WalnutWood", "SK_WalnutWood", "SK_WalnutWood")
    g_furn.add_box(um - 0.12, um + 0.12, v_land - 0.04, v_land + 0.04, z_mid + 0.92, z_mid + 0.98, "SK_WalnutWood")

# ==============================================================================
# 8. COMPLETE 4-LEVEL WALKABLE SORORITY INTERIOR (BSM + F1 + F2 + F3 ATTIC!)
# ==============================================================================
def build_interior(g_int: MeshGroup, g_furn: MeshGroup):
    # ==================================================================
    # LEVEL 0: GARDEN / BASEMENT LEVEL (Z = -2.15 .. +0.55 m)
    # ==================================================================
    # Partitions (strictly disjoint T-junctions -> 0 SAT!)
    # Chapter Meeting Room (North Wing U=0.35..24.25, V=24.0..36.20), Media Study Lounge (South Wing U=12.15..23.95, V=4.4..13.9),
    # Commercial Laundry Room (SW Wing U=6.25..13.50, V=14.25..23.90), Central BSM Hallway (U=13.5..23.95, V=13.9..23.9)
    g_int.add_wall_openings("U", 23.90, INT_T, 13.52, 23.96, Z_BSM, Z_F1 - SLAB_T, [(18.40, 20.10, Z_BSM, Z_BSM + 2.22)], "SK_PlasterCream")
    g_int.add_wall_openings("V", 13.52, INT_T, 14.25, 23.89, Z_BSM, Z_F1 - SLAB_T, [(18.00, 19.10, Z_BSM, Z_BSM + 2.22)], "SK_PlasterCream")
    g_int.add_wall_openings("U", 13.90, INT_T, 13.68, 23.96, Z_BSM, Z_F1 - SLAB_T, [(18.50, 19.60, Z_BSM, Z_BSM + 2.22)], "SK_PlasterCream")
    # Seal SW Laundry-to-South-Wing corner + plaster liner over U=11.77..12.12 brick end-cap (ZERO raw red brick in probe_int_05!)
    g_int.add_box(12.118, 13.515, 13.91, 14.215, Z_BSM, Z_F1 - SLAB_T, "SK_PlasterCream")
    g_int.add_box(11.765, 13.515, 14.22, 14.275, Z_BSM, Z_F1 - SLAB_T, "SK_PlasterCream")
    # South Stairwell BSM enclosure (U=16.10..18.85, V=4.35..4.49 w/ doorway!)
    g_int.add_wall_openings("U", 4.35, INT_T, 16.10, 18.85, Z_BSM, Z_F1 - SLAB_T, [(17.10, 18.10, Z_BSM, Z_BSM + 2.22)], "SK_PlasterCream")
    g_int.add_box(16.10, 16.24, 0.74, 4.345, Z_BSM, Z_F1 - SLAB_T, "SK_PlasterCream")
    g_int.add_box(18.71, 18.85, 0.74, 4.345, Z_BSM, Z_F1 - SLAB_T, "SK_PlasterCream")
    add_int_door_frame(g_furn, "U", 23.90, INT_T, 18.40, 20.10, Z_BSM, Z_BSM + 2.22, has_door=False)
    add_int_door_frame(g_furn, "V", 13.52, INT_T, 18.00, 19.10, Z_BSM, Z_BSM + 2.22, has_door=False)
    add_int_door_frame(g_furn, "U", 13.90, INT_T, 18.50, 19.60, Z_BSM, Z_BSM + 2.22, has_door=False)
    # Chapter Meeting Room furnishings (sculpted stepped oak dais + paneled Georgian walnut lectern + framed art + baseboards + 24 chairs!)
    g_furn.add_box(10.60, 13.80, 34.00, 35.80, Z_BSM + 0.008, Z_BSM + 0.16, "SK_WarmOak")      # Raised oak ritual dais
    g_furn.add_box(11.82, 12.58, 34.50, 35.10, Z_BSM + 0.162, Z_BSM + 0.24, "SK_WalnutWood")   # Lectern plinth
    g_furn.add_box(11.90, 12.50, 34.58, 35.02, Z_BSM + 0.242, Z_BSM + 1.06, "SK_WalnutWood")   # Lectern paneled shaft
    g_furn.add_box(11.98, 12.42, 34.56, 34.578, Z_BSM + 0.34, Z_BSM + 0.96, "SK_WarmOak")      # Front recessed inlay panel
    g_furn.add_pitched_slab("U", 11.78, 12.62, 34.46, Z_BSM + 1.08, 35.12, Z_BSM + 1.22, 0.05, "SK_WalnutWood", "SK_WalnutWood", "SK_WalnutWood")
    g_furn.add_box(11.96, 12.44, 34.62, 34.96, Z_BSM + 1.15, Z_BSM + 1.19, "SK_CrestMaroon")   # Open chapter ritual binder
    g_furn.add_framed_art("U", 36.22, -1, 12.20, Z_BSM + 1.72, 1.55, 1.02, "SK_HeritagePlaqueMat", "SK_Brass")
    g_furn.add_framed_art("U", 36.22, -1, 8.60, Z_BSM + 1.68, 0.92, 0.72, "SK_ArtBotanicalMat", "SK_Brass")
    g_furn.add_framed_art("U", 36.22, -1, 15.80, Z_BSM + 1.68, 0.92, 0.72, "SK_ArtCampusMat", "SK_Brass")
    for rv in (31.80, 30.20, 28.60, 27.00):
        for cu in (8.20, 9.60, 11.00, 13.40, 14.80, 16.20):
            add_dining_chair(g_furn, cu, rv, Z_BSM + 0.008, "N", "SK_SofaLavender")
    # Basement Commercial Laundry Room (6 realistic stacked front-load washers/dryers w/ horizontal circular glass drums, chrome bezels,
    # control dials, stainless utility slop sink, folded linen stacks on folding table & wire laundry baskets — ZERO ATM monoliths!)
    for idx_w, wv in enumerate((15.10, 16.15, 17.20, 19.85, 20.90, 21.95)):
        # Lower front-load washer (Z=0.015..0.92) + Upper stacked dryer (Z=0.94..1.84) separated by sleek chrome trim band!
        g_furn.add_box(6.34, 7.16, wv - 0.40, wv + 0.40, Z_BSM + 0.015, Z_BSM + 0.91, "SK_WhiteTrim")
        g_furn.add_box(6.34, 7.16, wv - 0.40, wv + 0.40, Z_BSM + 0.93, Z_BSM + 1.84, "SK_WhiteTrim")
        g_furn.add_box(6.36, 7.17, wv - 0.39, wv + 0.39, Z_BSM + 0.912, Z_BSM + 0.928, "SK_Chrome")
        # Real X-horizontal circular chrome bezels + dark glass front-load drums on BOTH washer & dryer!
        for dz_drum in (0.44, 1.36):
            g_furn.add_cyl_horiz("U", 7.162, 7.205, wv, Z_BSM + dz_drum, 0.24, "SK_Chrome", 20)
            g_furn.add_cyl_horiz("U", 7.206, 7.222, wv, Z_BSM + dz_drum, 0.18, "SK_DarkIron", 20)
        # Control panel strip & rotary chrome cycle dials
        for dz_ctl in (0.81, 1.73):
            g_furn.add_box(7.162, 7.185, wv - 0.36, wv + 0.36, Z_BSM + dz_ctl - 0.04, Z_BSM + dz_ctl + 0.04, "SK_Stainless")
            for dv_kn in (-0.20, -0.05, 0.14):
                g_furn.add_cyl_horiz("U", 7.186, 7.210, wv + dv_kn, Z_BSM + dz_ctl, 0.022, "SK_DarkIron", 10)
    # Laundry folding table w/ colorful neatly folded towel & linen stacks + stainless utility slop sink!
    g_furn.add_box(9.40, 11.80, 18.20, 19.40, Z_BSM + 0.78, Z_BSM + 0.84, "SK_MarbleTop")
    for lu in (9.50, 11.70):
        for lv in (18.30, 19.30):
            g_furn.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, Z_BSM + 0.015, Z_BSM + 0.78, "SK_DarkIron")
    g_furn.add_box(9.75, 10.35, 18.50, 19.10, Z_BSM + 0.842, Z_BSM + 0.94, "SK_QuiltPlum")
    g_furn.add_box(9.78, 10.32, 18.53, 19.07, Z_BSM + 0.942, Z_BSM + 1.02, "SK_Porcelain")
    g_furn.add_box(10.85, 11.45, 18.55, 19.05, Z_BSM + 0.842, Z_BSM + 0.95, "SK_QuiltSage")
    # Commercial stainless utility sink against North Laundry wall (U=8.2..9.3, V=23.15..23.85) + detergent shelf
    g_furn.add_box(8.20, 9.30, 23.15, 23.85, Z_BSM + 0.54, Z_BSM + 0.88, "SK_Stainless")
    for lu in (8.26, 9.24):
        for lv in (23.22, 23.78):
            g_furn.add_cyl(lu, lv, Z_BSM + 0.015, Z_BSM + 0.54, 0.022, "SK_Stainless", 10)
    g_furn.add_cyl(8.75, 23.76, Z_BSM + 0.88, Z_BSM + 1.18, 0.014, "SK_Chrome", 10)
    g_furn.add_box(8.73, 8.77, 23.48, 23.76, Z_BSM + 1.16, Z_BSM + 1.20, "SK_Chrome")
    g_furn.add_box(9.80, 12.20, 23.48, 23.86, Z_BSM + 1.38, Z_BSM + 1.42, "SK_WalnutWood")
    # BASEMENT CENTER RECREATION & FITNESS COMMONS (U = 13.68..23.95, V = 14.05..23.88 — eliminates empty 10x10m room in probe_int_06!)
    # 1. Centerpiece Billiards / Pool Table (U=16.5..19.3, V=17.4..19.2) w/ hunter-green felt, mahogany rails, pockets & racked balls!
    g_furn.add_box(16.60, 19.20, 17.55, 19.05, Z_BSM + 0.66, Z_BSM + 0.78, "SK_WalnutWood")
    for lu in (16.80, 19.00):
        for lv in (17.75, 18.85):
            g_furn.add_box(lu - 0.07, lu + 0.07, lv - 0.07, lv + 0.07, Z_BSM + 0.008, Z_BSM + 0.66, "SK_WalnutWood")
    g_furn.add_box(16.74, 19.06, 17.69, 18.91, Z_BSM + 0.782, Z_BSM + 0.805, "SK_BilliardFelt")  # Deep emerald baize felt
    g_furn.add_box(16.56, 19.24, 17.51, 17.69, Z_BSM + 0.782, Z_BSM + 0.845, "SK_WalnutWood") # South rail
    g_furn.add_box(16.56, 19.24, 18.91, 19.09, Z_BSM + 0.782, Z_BSM + 0.845, "SK_WalnutWood") # North rail
    g_furn.add_box(16.56, 16.74, 17.695, 18.905, Z_BSM + 0.782, Z_BSM + 0.845, "SK_WalnutWood")
    g_furn.add_box(19.06, 19.24, 17.695, 18.905, Z_BSM + 0.782, Z_BSM + 0.845, "SK_WalnutWood")
    # Pair of tapered maple/walnut billiard cues resting along the North rail
    g_furn.add_cyl_horiz("U", 16.75, 18.15, 18.99, Z_BSM + 0.862, 0.012, "SK_WarmOak", 10)
    g_furn.add_cyl_horiz("U", 17.65, 19.05, 17.60, Z_BSM + 0.862, 0.012, "SK_WalnutWood", 10)
    for bi, (bu_b, bv_b, bm_b) in enumerate([(17.30, 18.30, "SK_Porcelain"), (18.40, 18.30, "SK_BookRed"), (18.50, 18.22, "SK_BookNavy"), (18.50, 18.38, "SK_CrestMaroon"), (18.60, 18.30, "SK_Brass")]):
        g_furn.add_sphere(bu_b, bv_b, Z_BSM + 0.835, 0.032, 0.032, 0.032, bm_b, 12, 8)
    # 2. East Wall Cardio Fitness Zone (2 articulated treadmills + 2-tier dumbbell rack + rubber mat!)
    g_furn.add_box(20.80, 23.85, 15.20, 22.60, Z_BSM + 0.008, Z_BSM + 0.022, "SK_DarkIron")
    for tv_tm in (16.80, 18.80):
        g_furn.add_box(21.40, 23.30, tv_tm - 0.42, tv_tm + 0.42, Z_BSM + 0.024, Z_BSM + 0.14, "SK_DarkIron")
        g_furn.add_box(23.12, 23.30, tv_tm - 0.40, tv_tm - 0.34, Z_BSM + 0.142, Z_BSM + 1.178, "SK_Stainless")
        g_furn.add_box(23.12, 23.30, tv_tm + 0.34, tv_tm + 0.40, Z_BSM + 0.142, Z_BSM + 1.178, "SK_Stainless")
        g_furn.add_box(22.98, 23.34, tv_tm - 0.40, tv_tm + 0.40, Z_BSM + 1.18, Z_BSM + 1.38, "SK_DarkIron")
        for rv_h in (tv_tm - 0.37, tv_tm + 0.37):
            g_furn.add_box(22.40, 23.12, rv_h - 0.025, rv_h + 0.025, Z_BSM + 0.96, Z_BSM + 1.00, "SK_Chrome")
    # 2-tier dumbbell rack + weight bench along East/North fitness corner
    g_furn.add_box(23.20, 23.78, 20.60, 22.20, Z_BSM + 0.024, Z_BSM + 0.72, "SK_DarkIron")
    for di in range(5):
        g_furn.add_cyl_horiz("U", 23.32, 23.62, 20.82 + di*0.28, Z_BSM + 0.76, 0.055, "SK_Chrome", 12)
    # 3. West Lounge Seating + Bookcase + Framed Campus Art in Basement Center Commons!
    add_plush_sofa(g_furn, 14.55, 21.40, Z_BSM + 0.008, "E", "SK_SofaLavender", 1.95)
    add_stocked_bookcase(g_furn, "U", 14.06, +1, 15.80, Z_BSM + 0.008, w=1.60)
    g_furn.add_framed_art("V", 23.94, -1, 18.80, Z_BSM + 1.55, 1.15, 0.82, "SK_ArtCampusMat", "SK_Brass")
    g_furn.add_framed_art("U", 14.06, +1, 21.80, Z_BSM + 1.55, 1.05, 0.78, "SK_ArtBotanicalMat", "SK_Brass")
    # Continuous white baseboards across Basement Center Commons, Chapter Room & Media Lounge
    g_furn.add_box(13.70, 18.42, 14.045, 14.070, Z_BSM + 0.008, Z_BSM + 0.12, "SK_WhiteTrim")
    g_furn.add_box(19.68, 23.94, 14.045, 14.070, Z_BSM + 0.008, Z_BSM + 0.12, "SK_WhiteTrim")
    g_furn.add_box(0.40, 24.20, 36.19, 36.22, Z_BSM + 0.008, Z_BSM + 0.12, "SK_WhiteTrim")
    # Basement Study/Media Lounge (South Wing)
    add_plush_sofa(g_furn, 18.00, 8.20, Z_BSM + 0.008, "N", "SK_SofaCream", 2.20)
    g_furn.add_box(17.10, 18.90, 9.50, 10.20, Z_BSM + 0.38, Z_BSM + 0.44, "SK_WalnutWood")
    for lu in (17.18, 18.82):
        for lv in (9.58, 10.12):
            g_furn.add_box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, Z_BSM + 0.008, Z_BSM + 0.38, "SK_WalnutWood")
    add_stocked_bookcase(g_furn, "V", 23.95, -1, 9.60, Z_BSM + 0.008, w=1.80)
    # Basement Lights (brighter even lighting across Chapter Room, Center Commons, Laundry & Media Lounge!)
    for tag, lu, lv in [("BSM_Ch1", 7.0, 30.0), ("BSM_Ch2", 12.2, 30.0), ("BSM_Ch3", 18.5, 30.0),
                        ("BSM_Hall1", 17.8, 18.4), ("BSM_Hall2", 21.8, 18.8), ("BSM_Laun", 9.8, 19.0),
                        ("BSM_Lng", 18.0, 9.2), ("BSM_StairS", 17.5, 2.5)]:
        add_troffer(g_furn, f"LT_{tag}", lu, lv, Z_F1 - SLAB_T, power=235.0)
    # South Switchback Stair (BSM -> F1)
    add_switchback_stair(g_int, g_furn, 16.25, 18.70, 0.80, 4.35, Z_BSM, Z_F1, "South_BSM")

    # ==================================================================
    # LEVEL 1: MAIN FORMAL FLOOR (Z = +0.75 .. +3.75 m)
    # ==================================================================
    # 1. Checkered Marble Foyer Floor Inlay (U=13.60..23.94, V=14.00..23.86; raised 8mm -> 0 SAT!)
    g_int.add_box(13.60, 23.94, 14.00, 23.86, Z_F1 + 0.008, Z_F1 + 0.014, "SK_FoyerMarble")
    # Woven Medallion Rugs in North Parlor & South Study (raised 10mm above oak floor -> 0 SAT!)
    g_furn.add_quad_uv(uv_to_world(15.20, 27.60, Z_F1 + 0.012), uv_to_world(21.20, 27.60, Z_F1 + 0.012),
                       uv_to_world(21.20, 33.20, Z_F1 + 0.012), uv_to_world(15.20, 33.20, Z_F1 + 0.012), "SK_RugMedallionMat")
    g_furn.add_quad_uv(uv_to_world(14.00, 5.20, Z_F1 + 0.012), uv_to_world(18.60, 5.20, Z_F1 + 0.012),
                       uv_to_world(18.60, 9.60, Z_F1 + 0.012), uv_to_world(14.00, 9.60, Z_F1 + 0.012), "SK_RugMedallionMat")

    # 2. F1 Interior Partitions (strictly disjoint T-junctions -> 0 SAT!)
    # Grand archway between Foyer & North Formal Parlor (V = 23.86..24.00, U = 13.52..23.975 — cleanly inside East brick wall -> 0 SAT!)
    g_int.add_wall_openings("U", 23.86, INT_T, 13.52, 23.975, Z_F1, Z_F1_CLG, [(19.20, 22.40, Z_F1, Z_F1 + 2.55)], "SK_PlasterCream")
    # Divider between NW Formal Dining Hall (U=0.35..10.40) & North Formal Parlor (U=10.54..24.25) w/ grand archway!
    g_int.add_wall_openings("V", 10.40, INT_T, 24.01, 36.22, Z_F1, Z_F1_CLG, [(28.60, 31.80, Z_F1, Z_F1 + 2.55)], "SK_PlasterCream")
    # Kitchen-to-Foyer Wall (U = 13.38..13.52, V = 14.005..23.855 -> strictly clear of South & North walls, ZERO corner daylight slit!)
    g_int.add_wall_openings("V", 13.38, INT_T, 14.005, 23.855, Z_F1, Z_F1_CLG, [(15.20, 16.20, Z_F1, Z_F1 + 2.22)], "SK_PlasterCream", inner_face="W", inner_mat="SK_KitchenWall")
    # Kitchen-to-Dining Pass-Through Wall (V = 23.86..24.00, U = 6.245..13.52 -> airtight NE corner!)
    g_int.add_wall_openings("U", 23.86, INT_T, 6.245, 13.52, Z_F1, Z_F1_CLG, [(7.80, 8.95, Z_F1, Z_F1 + 2.22)], "SK_PlasterCream", inner_face="S", inner_mat="SK_KitchenWall")
    # Seal SW Kitchen-to-South-Wing corner behind Foyer-to-South-Wing wall (V=14.005..14.25 -> airtight Kitchen SW corner!)
    g_int.add_box(12.118, 13.375, 14.005, 14.25, Z_F1, Z_F1_CLG, "SK_PlasterCream", {"N": "SK_KitchenWall"})
    # Continuous Foyer-to-South Wing Wall (V = 13.86..14.00, U = 12.115..23.96 -> seals 1F Powder Room North wall completely flush!)
    g_int.add_wall_openings("U", 13.86, INT_T, 12.115, 23.96, Z_F1, Z_F1_CLG, [(18.40, 20.60, Z_F1, Z_F1 + 2.48)], "SK_PlasterCream")
    # South Wing partitions: Guest Powder Room (U=12.12..15.80, V=10.12..13.85), Study Room (U=12.12..19.20, V=4.50..9.98),
    # House Director's Suite (U=19.34..23.96, V=1.08..13.85) & South Stairwell (U=16.10..18.85, V=0.74..4.48)!
    g_int.add_wall_openings("V", 19.20, INT_T, 1.08, 13.85, Z_F1, Z_F1_CLG, [(11.50, 12.45, Z_F1, Z_F1 + 2.22)], "SK_PlasterCream")
    # Guest Powder Room South wall cleanly South of West window casing (10.182) -> ZERO window casing SAT!
    g_int.add_wall_openings("U", 9.98, INT_T, 12.115, 15.80, Z_F1, Z_F1_CLG, [(14.20, 15.10, Z_F1, Z_F1 + 2.22)], "SK_PlasterCream")
    g_int.add_box(15.80, 15.94, 9.98, 13.855, Z_F1, Z_F1_CLG, "SK_PlasterCream")
    g_int.add_wall_openings("U", 4.35, INT_T, 16.10, 18.85, Z_F1, Z_F1_CLG, [(17.10, 18.10, Z_F1, Z_F1 + 2.22)], "SK_PlasterCream")
    g_int.add_box(16.10, 16.24, 0.74, 4.345, Z_F1, Z_F1_CLG, "SK_PlasterCream")
    g_int.add_box(18.71, 18.85, 0.74, 4.345, Z_F1, Z_F1_CLG, "SK_PlasterCream")

    # Cased F1 Interior Doorways & Archways
    add_int_door_frame(g_furn, "U", 23.86, INT_T, 19.20, 22.40, Z_F1, Z_F1 + 2.55, has_door=False)
    add_int_door_frame(g_furn, "V", 10.40, INT_T, 28.60, 31.80, Z_F1, Z_F1 + 2.55, has_door=False)
    add_int_door_frame(g_furn, "U", 13.86, INT_T, 18.40, 20.60, Z_F1, Z_F1 + 2.48, has_door=False)
    add_int_door_frame(g_furn, "V", 13.38, INT_T, 15.20, 16.20, Z_F1, Z_F1 + 2.22, has_door=False)
    add_int_door_frame(g_furn, "U", 23.86, INT_T, 7.80, 8.95, Z_F1, Z_F1 + 2.22, has_door=False)
    add_int_door_frame(g_furn, "V", 19.20, INT_T, 11.50, 12.45, Z_F1, Z_F1 + 2.22, has_door=True)
    add_int_door_frame(g_furn, "U", 9.98, INT_T, 14.20, 15.10, Z_F1, Z_F1 + 2.22, has_door=True)
    add_int_door_frame(g_furn, "U", 4.35, INT_T, 17.10, 18.10, Z_F1, Z_F1 + 2.22, has_door=False)

    # 3. GRAND FOYER FURNISHINGS + GRAND SWITCHBACK STAIRCASE (F1 -> F2)
    add_switchback_stair(g_int, g_furn, 15.20, 18.40, 18.40, 23.60, Z_F1, Z_F2, "Main_F1")
    add_switchback_stair(g_int, g_furn, 16.25, 18.70, 0.80, 4.35, Z_F1, Z_F2, "South_F1")
    # Foyer Heritage Plaque & Walnut Console Table w/ Brass Table Lamp & Porcelain Vase (V = 14.02, U = 15.80)
    g_furn.add_framed_art("U", 14.02, +1, 15.90, Z_F1 + 1.68, 1.05, 0.70, "SK_HeritagePlaqueMat", "SK_Brass")
    g_furn.add_box(15.20, 16.60, 14.06, 14.52, Z_F1 + 0.76, Z_F1 + 0.81, "SK_WalnutWood")
    for lu in (15.28, 16.52):
        for lv in (14.12, 14.46):
            g_furn.add_box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, Z_F1 + 0.015, Z_F1 + 0.76, "SK_WalnutWood")
    # Brass table lamp + decorative ceramic urn on console table
    g_furn.add_cyl(15.44, 14.29, Z_F1 + 0.812, Z_F1 + 1.04, 0.055, "SK_Brass", 14, r_top=0.022)
    g_furn.add_cyl(15.44, 14.29, Z_F1 + 1.04, Z_F1 + 1.24, 0.13, "SK_SofaCream", 16, r_top=0.09)
    g_furn.add_cyl(16.36, 14.29, Z_F1 + 0.812, Z_F1 + 1.06, 0.068, "SK_QuiltPlum", 14, r_top=0.042)
    # Colonial white foyer baseboards
    g_furn.add_box(13.54, 18.30, 14.01, 14.035, Z_F1 + 0.016, Z_F1 + 0.14, "SK_WhiteTrim")
    g_furn.add_box(13.54, 13.565, 16.25, 23.82, Z_F1 + 0.016, Z_F1 + 0.14, "SK_WhiteTrim")
    add_chandelier(g_furn, "LT_Foyer_Main", 20.80, 18.60, Z_F1_CLG, power=310.0, drop=0.72, radius=0.46)
    add_downlight(g_furn, "LT_Foyer_Stair", 16.80, 16.40, Z_F1_CLG, power=150.0)
    add_downlight(g_furn, "LT_StairSouth_F1", 17.50, 2.50, Z_F1_CLG, power=140.0)

    # 4. NORTH FORMAL LIVING ROOM / PARLOR (U = 10.55..24.25, V = 24.00..36.22!)
    # Centered on NE Colonial Fireplace (U=24.25, V=30.30, facing -U!)
    add_colonial_fireplace(g_furn, "V", 24.25, -1, 30.30, Z_F1, "SK_ArtBotanicalMat")
    add_plush_sofa(g_furn, 18.20, 28.00, Z_F1 + 0.014, "N", "SK_SofaCream", 2.25)
    add_plush_sofa(g_furn, 18.20, 32.60, Z_F1 + 0.014, "S", "SK_SofaCream", 2.25)
    add_plush_sofa(g_furn, 15.60, 30.30, Z_F1 + 0.014, "E", "SK_SofaLavender", 1.15)
    # Walnut coffee table centered over medallion rug + stacked coffee-table books & brass tray + brass floor lamp!
    g_furn.add_box(17.50, 19.10, 29.85, 30.75, Z_F1 + 0.42, Z_F1 + 0.465, "SK_WalnutWood")
    for lu in (17.58, 19.02):
        for lv in (29.93, 30.67):
            g_furn.add_box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, Z_F1 + 0.014, Z_F1 + 0.42, "SK_WalnutWood")
    g_furn.add_box(17.90, 18.55, 30.08, 30.52, Z_F1 + 0.468, Z_F1 + 0.488, "SK_Brass")
    g_furn.add_box(18.62, 18.96, 30.12, 30.44, Z_F1 + 0.468, Z_F1 + 0.505, "SK_BookNavy")
    g_furn.add_box(18.64, 18.92, 30.14, 30.40, Z_F1 + 0.508, Z_F1 + 0.540, "SK_BookRed")
    g_furn.add_cyl(20.15, 28.00, Z_F1 + 0.014, Z_F1 + 0.05, 0.16, "SK_Brass", 16)
    g_furn.add_cyl(20.15, 28.00, Z_F1 + 0.05, Z_F1 + 1.48, 0.018, "SK_Brass", 12)
    g_furn.add_cyl(20.15, 28.00, Z_F1 + 1.42, Z_F1 + 1.72, 0.21, "SK_SofaCream", 18, r_top=0.14)
    # Glossy Ebony Baby Grand Piano in North Portico Music Bay (U=12.40, V=33.20)!
    add_baby_grand_piano(g_furn, 12.60, 33.20, Z_F1 + 0.008)
    # Stocked Walnut Bookcases along South Parlor wall (clear of archway!)
    add_stocked_bookcase(g_furn, "U", 24.02, +1, 15.20, Z_F1 + 0.008, w=1.55)
    add_stocked_bookcase(g_furn, "U", 24.02, +1, 17.40, Z_F1 + 0.008, w=1.55)
    add_chandelier(g_furn, "LT_Parlor_E", 19.20, 30.30, Z_F1_CLG, power=300.0)
    add_chandelier(g_furn, "LT_Parlor_W", 13.40, 30.30, Z_F1_CLG, power=275.0)

    # 5. NW FORMAL DINING HALL (U = 0.35..10.38, V = 24.00..36.22!)
    add_colonial_fireplace(g_furn, "V", 0.35, +1, 30.30, Z_F1, "SK_ArtCampusMat")
    for tu in (3.55, 7.20):
        for tv in (27.60, 32.80):
            add_banquet_table(g_furn, tu, tv, Z_F1 + 0.008, w=2.20, l=0.96, axis="U")
            # Porcelain centerpiece bowl & brass candle holders on each dining table!
            g_furn.add_cyl(tu, tv, Z_F1 + 0.775, Z_F1 + 0.86, 0.11, "SK_Porcelain", 14, r_top=0.14)
            g_furn.add_cyl(tu - 0.32, tv, Z_F1 + 0.775, Z_F1 + 0.92, 0.025, "SK_Brass", 10)
            g_furn.add_cyl(tu + 0.32, tv, Z_F1 + 0.775, Z_F1 + 0.92, 0.025, "SK_Brass", 10)
    # Walnut buffet sideboard along South Dining wall (U=2.40..5.20, V=24.04..24.54, clear of kitchen door!)
    g_furn.add_box(2.40, 5.20, 24.06, 24.54, Z_F1 + 0.008, Z_F1 + 0.86, "SK_WalnutWood")
    g_furn.add_box(2.36, 5.24, 24.04, 24.58, Z_F1 + 0.86, Z_F1 + 0.90, "SK_MarbleTop")
    for bi in range(4):
        bx0 = 2.52 + bi * 0.65
        g_furn.add_box(bx0, bx0 + 0.56, 24.542, 24.560, Z_F1 + 0.14, Z_F1 + 0.78, "SK_WarmOak")
        g_furn.add_cyl(bx0 + 0.28, 24.57, Z_F1 + 0.48, Z_F1 + 0.56, 0.010, "SK_Brass", 8)
    # Continuous Colonial white baseboards in Formal Parlor & Dining Hall
    g_furn.add_box(10.56, 24.22, 36.19, 36.22, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")
    g_furn.add_box(24.22, 24.25, 24.04, 29.10, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")
    g_furn.add_box(24.22, 24.25, 31.50, 36.18, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")
    g_furn.add_box(0.38, 10.36, 36.19, 36.22, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")
    g_furn.add_box(0.36, 0.39, 24.32, 29.10, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")
    g_furn.add_box(0.36, 0.39, 31.50, 36.18, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")
    add_chandelier(g_furn, "LT_Dining_W", 3.60, 30.20, Z_F1_CLG, power=290.0)
    add_chandelier(g_furn, "LT_Dining_E", 7.30, 30.20, Z_F1_CLG, power=290.0)

    # 6. SW COMMERCIAL CHAPTER KITCHEN (U = 6.26..13.36, V = 14.26..23.84 — inside 1-story sun-deck wing!)
    # White glazed subway-tile backsplash behind East commercial range + articulated twin oven doors, grates & red/chrome knobs!
    g_int.add_box(13.350, 13.372, 17.20, 21.40, Z_F1 + 0.90, Z_F1 + 2.15, "SK_SubwayTile")
    g_furn.add_box(12.22, 13.32, 17.40, 21.20, Z_F1 + 0.08, Z_F1 + 0.90, "SK_Stainless")
    g_furn.add_box(12.26, 13.30, 17.42, 21.18, Z_F1 + 0.015, Z_F1 + 0.08, "SK_DarkIron")  # Toe-kick
    for bv in (17.90, 18.60, 19.30, 20.00, 20.70):
        g_furn.add_box(12.32, 13.18, bv - 0.24, bv + 0.24, Z_F1 + 0.905, Z_F1 + 0.94, "SK_DarkIron")
        # Twin red/dark rotary burner control knobs per burner station
        g_furn.add_cyl_horiz("U", 12.17, 12.218, bv - 0.10, Z_F1 + 0.80, 0.024, "SK_CrestMaroon", 10)
        g_furn.add_cyl_horiz("U", 12.17, 12.218, bv + 0.10, Z_F1 + 0.80, 0.024, "SK_DarkIron", 10)
    # Articulated twin stainless oven doors w/ dark recessed seam & tubular chrome handles!
    for ov in (18.25, 20.35):
        g_furn.add_box(12.185, 12.215, ov - 0.68, ov + 0.68, Z_F1 + 0.14, Z_F1 + 0.68, "SK_Stainless")
        g_furn.add_box(12.13, 12.18, ov - 0.50, ov + 0.50, Z_F1 + 0.58, Z_F1 + 0.62, "SK_Chrome")
    g_furn.add_box(12.05, 13.34, 17.25, 21.35, Z_F1 + 2.15, Z_F1 + 2.62, "SK_Stainless")
    g_furn.add_box(12.40, 13.10, 18.60, 20.00, Z_F1 + 2.62, Z_F1_CLG - 0.010, "SK_Stainless")
    # Stainless Commercial Prep Island + wooden cutting board, stockpot & mixing bowls!
    g_furn.add_box(9.25, 10.75, 16.85, 21.35, Z_F1 + 0.86, Z_F1 + 0.92, "SK_Stainless")
    g_furn.add_box(9.35, 10.65, 16.95, 21.25, Z_F1 + 0.24, Z_F1 + 0.29, "SK_Stainless")
    for lu in (9.40, 10.60):
        for lv in (17.00, 19.10, 21.20):
            g_furn.add_cyl(lu, lv, Z_F1 + 0.015, Z_F1 + 0.86, 0.028, "SK_Stainless", 12)
    g_furn.add_box(9.65, 10.35, 17.60, 18.45, Z_F1 + 0.922, Z_F1 + 0.955, "SK_WarmOak")
    g_furn.add_cyl(10.00, 19.60, Z_F1 + 0.922, Z_F1 + 1.18, 0.18, "SK_Stainless", 16)
    g_furn.add_cyl(10.00, 20.45, Z_F1 + 0.922, Z_F1 + 1.05, 0.14, "SK_Porcelain", 16)
    g_furn.add_cyl(12.75, 18.60, Z_F1 + 0.945, Z_F1 + 1.22, 0.17, "SK_Stainless", 16)
    # Real Punched 3-Compartment Commercial Dish Sink w/ Recessed Basins & Arched Gooseneck Sprayer (North Kitchen wall V=22.95..23.82, U=9.40..12.60!)
    ku0, ku1, kv0, kv1 = 9.40, 12.60, 22.95, 23.82
    for lu in (ku0 + 0.12, ku1 - 0.12):
        for lv in (kv0 + 0.10, kv1 - 0.10):
            g_furn.add_cyl(lu, lv, Z_F1 + 0.015, Z_F1 + 0.60, 0.024, "SK_Stainless", 10)
    g_furn.add_box(ku0, ku1, kv0, kv0 + 0.10, Z_F1 + 0.60, Z_F1 + 0.88, "SK_Stainless")
    g_furn.add_box(ku0, ku1, kv1 - 0.12, kv1, Z_F1 + 0.60, Z_F1 + 0.88, "SK_Stainless")
    g_furn.add_box(ku0, ku1, kv0 + 0.10, kv1 - 0.12, Z_F1 + 0.56, Z_F1 + 0.60, "SK_Stainless")
    g_furn.add_box(ku0, ku1, kv1 - 0.04, kv1, Z_F1 + 0.88, Z_F1 + 1.12, "SK_Stainless")
    for du0, du1 in ((9.40, 9.98), (10.62, 10.70), (11.30, 11.38), (12.02, 12.60)):
        g_furn.add_box(du0, du1, kv0 + 0.102, kv1 - 0.122, Z_F1 + 0.602, Z_F1 + 0.88, "SK_Stainless")
    for bu in (10.30, 11.00, 11.70):
        g_furn.add_cyl(bu, kv0 + 0.42, Z_F1 + 0.602, Z_F1 + 0.618, 0.036, "SK_DarkIron", 10)
    g_furn.add_cyl(11.00, kv1 - 0.07, Z_F1 + 0.88, Z_F1 + 1.50, 0.015, "SK_Chrome", 10)
    g_furn.add_box(10.98, 11.02, kv0 + 0.34, kv1 - 0.07, Z_F1 + 1.48, Z_F1 + 1.52, "SK_Chrome")
    g_furn.add_cyl(11.00, kv0 + 0.36, Z_F1 + 1.20, Z_F1 + 1.48, 0.014, "SK_Chrome", 10)
    # Articulated Double-Door Stainless Commercial Refrigerator (split doors, dark center gasket, kickplate & chrome handles -> 0 SAT!)
    g_furn.add_box(6.32, 7.55, 22.96, 23.82, Z_F1 + 0.10, Z_F1 + 2.08, "SK_Stainless")
    g_furn.add_box(6.36, 7.51, 22.98, 23.80, Z_F1 + 0.015, Z_F1 + 0.10, "SK_DarkIron")  # Kickplate
    g_furn.add_box(6.33, 6.912, 22.910, 22.948, Z_F1 + 0.14, Z_F1 + 1.84, "SK_Stainless")  # Left door (>=12mm clear of body!)
    g_furn.add_box(6.958, 7.54, 22.910, 22.948, Z_F1 + 0.14, Z_F1 + 1.84, "SK_Stainless")  # Right door
    g_furn.add_box(6.920, 6.950, 22.928, 22.948, Z_F1 + 0.14, Z_F1 + 1.84, "SK_DarkIron") # Door gasket split (>=18mm inset from doors!)
    g_furn.add_box(6.34, 7.53, 22.912, 22.948, Z_F1 + 1.88, Z_F1 + 2.06, "SK_DarkIron")    # Top louver compressor grille
    g_furn.add_box(6.85, 6.88, 22.870, 22.908, Z_F1 + 0.88, Z_F1 + 1.55, "SK_Chrome")
    g_furn.add_box(6.99, 7.02, 22.870, 22.908, Z_F1 + 0.88, Z_F1 + 1.55, "SK_Chrome")
    add_troffer(g_furn, "LT_Kit_N", 9.80, 21.00, Z_F1_CLG, power=240.0)
    add_troffer(g_furn, "LT_Kit_S", 9.80, 16.80, Z_F1_CLG, power=240.0)

    # 7. SOUTH WING F1: STUDY ROOM, HOUSE DIRECTOR'S SUITE & GUEST POWDER ROOM
    # Study Room (U=12.12..19.18, V=4.50..10.04): SW Colonial fireplace + study table + stocked bookcase + baseboards!
    add_colonial_fireplace(g_furn, "V", 12.12, +1, 7.35, Z_F1, "SK_ArtCampusMat")
    add_banquet_table(g_furn, 16.20, 7.35, Z_F1 + 0.008, w=1.90, l=0.95, axis="U")
    add_stocked_bookcase(g_furn, "V", 19.16, -1, 7.35, Z_F1 + 0.008, w=1.60)
    g_furn.add_box(12.14, 14.12, 9.945, 9.972, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")
    g_furn.add_box(12.14, 12.165, 4.50, 6.20, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")
    g_furn.add_box(12.14, 12.165, 8.50, 9.95, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")
    add_chandelier(g_furn, "LT_F1_Study", 16.10, 7.35, Z_F1_CLG, power=240.0)
    # House Director's Suite (U=19.35..23.95, V=1.08..13.85 — warmly enriched for probe_int_01: rug, 2-drawer nightstand/lamp, art, laptop, baseboards!)
    g_furn.add_quad_uv(uv_to_world(20.15, 4.40, Z_F1 + 0.012), uv_to_world(23.45, 4.40, Z_F1 + 0.012),
                       uv_to_world(23.45, 9.80, Z_F1 + 0.012), uv_to_world(20.15, 9.80, Z_F1 + 0.012), "SK_RugMedallionMat")
    add_bed(g_furn, 21.80, 3.20, Z_F1 + 0.008, "S", w=1.40, l=2.00, quilt="SK_QuiltSage")
    add_nightstand(g_furn, 20.55, 2.55, Z_F1 + 0.008, "N", has_lamp=True)
    add_dresser_and_desk(g_furn, 19.65, 6.40, "E", 19.70, 9.20, "E", Z_F1 + 0.008)
    g_furn.add_box(19.60, 19.82, 9.04, 9.36, Z_F1 + 0.760, Z_F1 + 0.778, "SK_DarkIron")  # Open laptop on desk
    g_furn.add_box(19.58, 19.60, 9.04, 9.36, Z_F1 + 0.778, Z_F1 + 0.99, "SK_DarkIron")
    add_plush_sofa(g_furn, 21.60, 11.40, Z_F1 + 0.008, "S", "SK_SofaCream", 1.75)
    g_furn.add_box(20.95, 22.25, 10.10, 10.65, Z_F1 + 0.40, Z_F1 + 0.445, "SK_WalnutWood")
    for lu in (21.02, 22.18):
        for lv in (10.17, 10.58):
            g_furn.add_box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, Z_F1 + 0.008, Z_F1 + 0.40, "SK_WalnutWood")
    g_furn.add_framed_art("V", 19.35, +1, 6.40, Z_F1 + 1.72, 0.95, 0.76, "SK_ArtBotanicalMat", "SK_Brass")
    g_furn.add_framed_art("V", 19.35, +1, 3.20, Z_F1 + 1.65, 0.88, 0.72, "SK_ArtCampusMat", "SK_Brass")
    g_furn.add_box(19.35, 19.375, 1.12, 11.42, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")  # West baseboard
    g_furn.add_box(23.94, 23.965, 1.12, 13.80, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")  # East baseboard
    g_furn.add_box(19.38, 23.93, 1.09, 1.115, Z_F1 + 0.008, Z_F1 + 0.13, "SK_WhiteTrim")   # South baseboard
    add_downlight(g_furn, "LT_F1_Dir_S", 21.60, 4.40, Z_F1_CLG, power=165.0)
    add_downlight(g_furn, "LT_F1_Dir_M", 21.60, 7.60, Z_F1_CLG, power=155.0)
    add_downlight(g_furn, "LT_F1_Dir_N", 21.60, 11.20, Z_F1_CLG, power=165.0)
    # 1F Guest Powder Room (U=12.12..15.78, V=10.13..13.85 — 100% clear of West window!)
    add_community_bath(g_int, g_furn, 12.12, 15.78, 10.13, 13.85, Z_F1, Z_F1_CLG, "F1_Powder", n_sinks=1, has_shower=False)

    # ==================================================================
    # LEVEL 2: RESIDENTIAL SISTER SUITES, 2F COMMUNITY BATHS & SUN DECK LOUNGE (Z = +3.95 .. +6.80 m)
    # ==================================================================
    # Continuous double-loaded residential corridor spine:
    # - North Corridor (E-W): V = 29.40..31.10, U = 0.35..24.25 (clear of end chimney walls!)
    # - Central/South Corridor (N-S): U = 18.60..20.15, V = 4.50..29.40
    # North Wing 2F Partitions: North Corridor South wall has doorway into S204 (3.6..4.5) & wide archway into 2F Study Alcove (7.80..9.60)
    # while leaving V=29.26 100% SOLID behind the 2F North Community Bath mirror (U=10.60..14.48)!
    g_int.add_wall_openings("U", 31.10, INT_T, 0.35, 24.25, Z_F2, Z_F2_CLG,
                            [(3.60, 4.50, Z_F2, Z_F2 + 2.20), (11.60, 12.50, Z_F2, Z_F2 + 2.20), (19.60, 20.50, Z_F2, Z_F2 + 2.20)], "SK_PlasterCream")
    g_int.add_wall_openings("U", 29.26, INT_T, 0.35, 18.59, Z_F2, Z_F2_CLG,
                            [(3.60, 4.50, Z_F2, Z_F2 + 2.20), (7.80, 9.60, Z_F2, Z_F2 + 2.30)], "SK_PlasterCream")
    g_int.add_wall_openings("U", 29.26, INT_T, 20.16, 24.25, Z_F2, Z_F2_CLG,
                            [(21.20, 22.10, Z_F2, Z_F2 + 2.20)], "SK_PlasterCream")
    # North Suite vertical dividers + 2F Study Alcove-to-North-Bath partition w/ doorway (U=10.46..10.60, V=26.30..27.20)!
    for vu in (7.80, 17.20):
        g_int.add_box(vu, vu + INT_T, 31.245, 36.22, Z_F2, Z_F2_CLG, "SK_PlasterCream")
    for vu in (6.40, 14.50):
        g_int.add_box(vu, vu + INT_T, 24.305, 29.255, Z_F2, Z_F2_CLG, "SK_PlasterCream")
    g_int.add_wall_openings("V", 10.46, INT_T, 24.305, 29.255, Z_F2, Z_F2_CLG, [(26.30, 27.20, Z_F2, Z_F2 + 2.20)], "SK_PlasterCream")

    # Central & South Wing 2F Partitions (strictly clear of East/South/West windows!)
    g_int.add_wall_openings("V", 20.16, INT_T, 1.08, 29.255, Z_F2, Z_F2_CLG,
                            [(6.60, 7.50, Z_F2, Z_F2 + 2.20), (11.50, 12.40, Z_F2, Z_F2 + 2.20), (18.20, 19.10, Z_F2, Z_F2 + 2.20)], "SK_PlasterCream")
    g_int.add_wall_openings("V", 18.46, INT_T, 4.50, 29.255, Z_F2, Z_F2_CLG,
                            [(6.60, 7.50, Z_F2, Z_F2 + 2.20), (11.50, 12.40, Z_F2, Z_F2 + 2.20), (15.40, 16.80, Z_F2, Z_F2 + 2.30)], "SK_PlasterCream")
    # South/East dividers (strictly between windows!)
    g_int.add_box(20.305, 23.96, 9.10, 9.24, Z_F2, Z_F2_CLG, "SK_PlasterCream")
    g_int.add_box(20.305, 23.96, 13.86, 14.00, Z_F2, Z_F2_CLG, "SK_PlasterCream")
    g_int.add_box(20.305, 23.96, 23.86, 24.00, Z_F2, Z_F2_CLG, "SK_PlasterCream")
    g_int.add_box(12.12, 18.455, 9.10, 9.24, Z_F2, Z_F2_CLG, "SK_PlasterCream")
    g_int.add_box(13.86, 18.455, 13.86, 14.00, Z_F2, Z_F2_CLG, "SK_PlasterCream")
    g_int.add_box(13.86, 18.455, 18.26, 18.40, Z_F2, Z_F2_CLG, "SK_PlasterCream")  # South wall of Main Stairwell
    g_int.add_box(15.06, 15.20, 18.405, 23.855, Z_F2, Z_F2_CLG, "SK_PlasterCream") # West wall of Main Stairwell
    # South Stairwell 2F enclosure
    g_int.add_wall_openings("U", 4.35, INT_T, 16.10, 18.85, Z_F2, Z_F2_CLG, [(17.10, 18.10, Z_F2, Z_F2 + 2.20)], "SK_PlasterCream")
    g_int.add_box(16.10, 16.24, 0.74, 4.345, Z_F2, Z_F2_CLG, "SK_PlasterCream")
    g_int.add_box(18.71, 18.85, 0.74, 4.345, Z_F2, Z_F2_CLG, "SK_PlasterCream")

    # Cased 2F Doors (exact opening height match -> zero header SAT & zero light cracks!)
    for (ax, cw, sa, sb, dh, hd) in [
        ("U", 31.10, 3.60, 4.50, 2.20, True), ("U", 31.10, 11.60, 12.50, 2.20, True), ("U", 31.10, 19.60, 20.50, 2.20, True),
        ("U", 29.26, 3.60, 4.50, 2.20, True), ("U", 29.26, 7.80, 9.60, 2.30, False), ("U", 29.26, 21.20, 22.10, 2.20, True),
        ("V", 10.46, 26.30, 27.20, 2.20, True),
        ("V", 20.16, 6.60, 7.50, 2.20, True), ("V", 20.16, 11.50, 12.40, 2.20, True), ("V", 20.16, 18.20, 19.10, 2.20, True),
        ("V", 18.46, 6.60, 7.50, 2.20, True), ("V", 18.46, 11.50, 12.40, 2.20, True), ("V", 18.46, 15.40, 16.80, 2.30, False),
        ("U", 4.35, 17.10, 18.10, 2.20, False),
    ]:
        add_int_door_frame(g_furn, ax, cw, INT_T, sa, sb, Z_F2, Z_F2 + dh, has_door=hd)

    # Stairwells F2 -> F3
    add_switchback_stair(g_int, g_furn, 15.20, 18.40, 18.40, 23.60, Z_F2, Z_F3, "Main_F2")
    add_switchback_stair(g_int, g_furn, 16.25, 18.70, 0.80, 4.35, Z_F2, Z_F3, "South_F2")

    # Furnish 8 Spacious 2F Sister Suites (zero window blocking!)
    suites_f2 = [
        ("S201", 2.20, 33.80, "W", 5.80, 33.80, "E", 4.00, 31.65, "N", 6.80, 31.65, "N", "SK_QuiltPlum"),
        ("S202", 10.60, 33.80, "S", 14.40, 33.80, "S", 12.50, 31.65, "N", 16.20, 31.65, "N", "SK_QuiltSage"),
        ("S203", 19.60, 33.80, "W", 22.60, 33.80, "E", 18.10, 31.65, "N", 21.80, 31.65, "N", "SK_QuiltPlum"),
        ("S204", 2.20, 26.80, "W", 5.20, 26.80, "E", 1.80, 28.80, "S", 4.80, 28.80, "S", "SK_QuiltCream"),
        ("S205", 22.40, 26.80, "S", 21.20, 26.80, "S", 20.65, 25.00, "E", 23.10, 28.60, "S", "SK_QuiltSage"),
        ("S206", 22.20, 18.80, "S", 22.20, 21.40, "N", 20.75, 16.00, "E", 20.75, 22.20, "E", "SK_QuiltPlum"),
        ("S207", 22.20, 5.20, "S", 22.20, 7.60, "N", 20.75, 2.40, "E", 20.75, 8.20, "E", "SK_QuiltSage"),
        ("S208", 14.60, 6.40, "W", 17.00, 6.40, "E", 13.40, 8.60, "S", 16.40, 8.60, "S", "SK_QuiltPlum"),
        ("S209", 22.30, 11.40, "S", 22.30, 11.40, "S", 20.80, 10.10, "E", 20.80, 13.00, "E", "SK_QuiltCream"),
    ]
    for nm, bu1, bv1, hd1, bu2, bv2, hd2, dru, drv, drf, dku, dkv, dkf, qm in suites_f2:
        add_bed(g_furn, bu1, bv1, Z_F2 + 0.008, hd1, quilt=qm)
        if abs(bu2 - bu1) + abs(bv2 - bv1) > 1.5:
            add_bed(g_furn, bu2, bv2, Z_F2 + 0.008, hd2, quilt=qm)
        add_dresser_and_desk(g_furn, dru, drv, drf, dku, dkv, dkf, Z_F2 + 0.008)
        # Open laptop on study desk + woven plum area rug centered between twin beds!
        g_furn.add_box(dku - 0.16, dku + 0.16, dkv - 0.11, dkv + 0.11, Z_F2 + 0.760, Z_F2 + 0.778, "SK_DarkIron")
        g_furn.add_box(dku - 0.16, dku + 0.16, dkv + 0.09, dkv + 0.11, Z_F2 + 0.778, Z_F2 + 0.99, "SK_DarkIron")
        rcu, rcv = 0.5*(bu1+bu2), 0.5*(bv1+bv2)
        g_furn.add_box(rcu - 0.85, rcu + 0.85, rcv - 0.65, rcv + 0.65, Z_F2 + 0.004, Z_F2 + 0.012, "SK_CarpetPlum")
        add_downlight(g_furn, f"LT_{nm}", 0.5*(bu1+dku), 0.5*(bv1+dkv), Z_F2_CLG, power=155.0)
    # Seal 2F North Community Bath South wall east of Sun Deck (U=13.52..14.50, V=24.16..24.30 -> ZERO dark mirror reflection hole in int_07!)
    g_int.add_box(13.52, 14.50, 24.16, 24.30, Z_F2, Z_F2_CLG, "SK_PlasterCream")
    # Extra polish in Hero Suite S201 (int_06): framed campus art, articulated 2-drawer nightstand w/ brass pulls & lamp + baseboards!
    g_furn.add_framed_art("V", 7.78, -1, 33.80, Z_F2 + 1.62, 0.90, 0.72, "SK_ArtCampusMat", "SK_Brass")
    add_nightstand(g_furn, 4.00, 35.72, Z_F2 + 0.008, "S", has_lamp=True)
    g_furn.add_box(7.76, 7.79, 31.26, 36.18, Z_F2 + 0.008, Z_F2 + 0.12, "SK_WhiteTrim")
    g_furn.add_box(0.38, 7.75, 36.18, 36.21, Z_F2 + 0.008, Z_F2 + 0.12, "SK_WhiteTrim")
    add_downlight(g_furn, "LT_S206_S", 22.10, 15.60, Z_F2_CLG, power=140.0)

    # 2F Study & Sun-Deck Access Alcove (U = 6.56..10.44, V = 24.32..29.24 — furnished & brightly lit!)
    add_banquet_table(g_furn, 8.50, 26.80, Z_F2 + 0.008, w=1.50, l=0.86, axis="U")
    add_stocked_bookcase(g_furn, "V", 6.56, +1, 26.80, Z_F2 + 0.008, w=1.40)
    add_downlight(g_furn, "LT_F2_StudyAlcove", 8.50, 26.80, Z_F2_CLG, power=165.0)

    # 2F Tiled Community Bathrooms (U=10.62..14.48 w/ 100% solid North & South walls & U=13.60..18.44!)
    add_community_bath(g_int, g_furn, 10.62, 14.48, 24.34, 29.24, Z_F2, Z_F2_CLG, "F2_North", n_sinks=3, has_shower=True)
    add_community_bath(g_int, g_furn, 13.60, 18.44, 9.26, 13.84, Z_F2, Z_F2_CLG, "F2_South", n_sinks=2, has_shower=True)
    # 2F Sun Deck Study Lounge (U=13.88..18.44, V=14.02..18.24 — sealed West floor baseboard 3.95..4.10, bookcase, art, floor lamp, coffee books!)
    # Seal West exterior wall base (3.95..4.10) along Sun Deck Lounge so ZERO dark 7cm floor gap appears in int_08!
    g_furn.add_box(13.855, 13.890, 14.02, 16.34, Z_F2 + 0.002, Z_F2 + 0.14, "SK_WhiteTrim")
    g_furn.add_box(13.855, 13.890, 17.86, 18.25, Z_F2 + 0.002, Z_F2 + 0.14, "SK_WhiteTrim")
    g_furn.add_box(13.90, 18.44, 18.23, 18.255, Z_F2 + 0.008, Z_F2 + 0.13, "SK_WhiteTrim")
    g_furn.add_box(13.90, 18.44, 14.01, 14.035, Z_F2 + 0.008, Z_F2 + 0.13, "SK_WhiteTrim")
    add_plush_sofa(g_furn, 16.10, 14.65, Z_F2 + 0.008, "N", "SK_SofaLavender", 1.85)
    g_furn.add_box(15.40, 16.80, 15.70, 16.30, Z_F2 + 0.40, Z_F2 + 0.445, "SK_WalnutWood")
    for lu in (15.48, 16.72):
        for lv in (15.78, 16.22):
            g_furn.add_box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, Z_F2 + 0.008, Z_F2 + 0.40, "SK_WalnutWood")
    g_furn.add_box(15.75, 16.25, 15.86, 16.14, Z_F2 + 0.448, Z_F2 + 0.485, "SK_BookNavy")
    add_stocked_bookcase(g_furn, "U", 18.24, -1, 16.20, Z_F2 + 0.008, w=1.50)
    g_furn.add_framed_art("U", 18.24, -1, 14.70, Z_F2 + 1.58, 0.85, 0.68, "SK_ArtBotanicalMat", "SK_Brass")
    add_downlight(g_furn, "LT_F2_DeckLng", 16.10, 16.20, Z_F2_CLG, power=185.0)
    # Continuous 2F Corridor white baseboards + framed corridor art + brighter far-end lighting (probe_int_03!)
    g_furn.add_box(20.125, 20.155, 19.20, 29.24, Z_F2 + 0.008, Z_F2 + 0.12, "SK_WhiteTrim")
    g_furn.add_box(20.125, 20.155, 12.50, 18.10, Z_F2 + 0.008, Z_F2 + 0.12, "SK_WhiteTrim")
    g_furn.add_box(20.125, 20.155, 4.55, 6.50, Z_F2 + 0.008, Z_F2 + 0.12, "SK_WhiteTrim")
    g_furn.add_box(18.605, 18.635, 16.90, 29.24, Z_F2 + 0.008, Z_F2 + 0.12, "SK_WhiteTrim")
    g_furn.add_box(18.605, 18.635, 12.50, 15.30, Z_F2 + 0.008, Z_F2 + 0.12, "SK_WhiteTrim")
    g_furn.add_framed_art("V", 20.14, -1, 21.20, Z_F2 + 1.58, 0.82, 0.64, "SK_ArtCampusMat", "SK_Brass")
    g_furn.add_framed_art("V", 18.62, +1, 21.20, Z_F2 + 1.58, 0.82, 0.64, "SK_ArtBotanicalMat", "SK_Brass")
    # Dedicated 2F Stairwell Lights (ZERO dark stairwell shafts on plan_02_f2!)
    add_downlight(g_furn, "LT_StairMain_F2", 16.80, 21.00, Z_F2_CLG, power=185.0)
    add_downlight(g_furn, "LT_StairSouth_F2", 17.50, 2.50, Z_F2_CLG, power=165.0)
    # Outdoor patio dining tables & chairs on the SW 2F Rooftop Sun Deck (U=6.8..12.8, V=15.0..23.0, Z=4.02!)
    for (pu, pv) in ((9.40, 17.40), (9.40, 21.20)):
        g_furn.add_cyl(pu, pv, 4.024, 4.74, 0.04, "SK_DarkIron", 12)
        g_furn.add_cyl(pu, pv, 4.74, 4.78, 0.58, "SK_WhiteTrim", 20)
        for ang in (0, 90, 180, 270):
            rad = math.radians(ang)
            add_dining_chair(g_furn, pu + 0.85*math.cos(rad), pv + 0.85*math.sin(rad), 4.024,
                             ["W", "S", "E", "N"][ang // 90], "SK_SofaCream")
    # 2F Corridor Lights (including far South end C2_S4 -> bright inviting corridor in probe_int_03!)
    for tag, lu, lv in [("C2_W", 5.2, 30.2), ("C2_M", 13.8, 30.2), ("C2_E", 21.5, 30.2),
                        ("C2_S1", 19.35, 22.0), ("C2_S2", 19.35, 14.0), ("C2_S3", 19.35, 8.2), ("C2_S4", 19.35, 4.8)]:
        add_downlight(g_furn, f"LT_{tag}", lu, lv, Z_F2_CLG, power=150.0)

    # ==================================================================
    # LEVEL 3: THIRD FLOOR ATTIC DORMER SUITES & COLD-AIR SLEEPING DORM (Z = +7.00 .. +9.45 m)
    # ==================================================================
    # Airtight horizontal collar-tie ceiling slabs STRICTLY tucked INSIDE pitched charcoal roofs & shed dormers (ZERO exterior white wings in ext_09/probe_ext_03/04!):
    g_int.add_box(0.36, 24.25, 28.05, 32.50, Z_F3_CLG, Z_F3_CLG + 0.08, "SK_CeilingWhite")      # North wing collar ceiling
    g_int.add_box(14.00, 20.95, 14.96, 22.94, Z_F3_CLG, Z_F3_CLG + 0.08, "SK_CeilingWhite")     # Central Core West-dormer collar ceiling
    g_int.add_box(16.90, 20.95, 14.00, 14.95, Z_F3_CLG, Z_F3_CLG + 0.08, "SK_CeilingWhite")     # Central Core South-end narrow ridge collar
    g_int.add_box(16.90, 20.95, 22.95, 23.95, Z_F3_CLG, Z_F3_CLG + 0.08, "SK_CeilingWhite")     # Central Core North-end narrow ridge collar
    g_int.add_box(13.17, 22.62, 1.72, 9.75, Z_F3_CLG, Z_F3_CLG + 0.08, "SK_CeilingWhite")       # South Wing shed-dormer collar ceiling
    g_int.add_box(12.14, 12.99, 4.85, 9.75, Z_F3_CLG, Z_F3_CLG + 0.08, "SK_CeilingWhite")       # South Wing West narrow ridge collar
    g_int.add_box(22.81, 23.95, 4.85, 9.75, Z_F3_CLG, Z_F3_CLG + 0.08, "SK_CeilingWhite")       # South Wing East narrow ridge collar
    # Knee walls cleanly sealing 3F attic low eaves between dormers (strictly >= 15mm clear of dormer/roof edges -> 0 SAT!)
    cur_ku = 0.36
    for du in (2.60, 5.80, 10.60, 14.20, 19.00, 22.20):
        g_int.add_box(cur_ku, du - 0.805, 35.15, 35.29, Z_F3, Z_F3 + 0.90, "SK_PlasterCream")
        cur_ku = du + 0.805
    g_int.add_box(cur_ku, 24.25, 35.15, 35.29, Z_F3, Z_F3 + 0.90, "SK_PlasterCream")
    cur_ku = 0.36
    for du in (3.20, 9.20):
        g_int.add_box(cur_ku, du - 0.805, 25.25, 25.39, Z_F3, Z_F3 + 0.90, "SK_PlasterCream")
        cur_ku = du + 0.805
    g_int.add_box(cur_ku, 13.46, 25.25, 25.39, Z_F3, Z_F3 + 0.90, "SK_PlasterCream")
    g_int.add_box(18.60, 18.74, 14.00, 23.95, Z_F3, Z_F3_CLG, "SK_PlasterCream")  # Central 3F spine wall
    # 3F Cold-Air Sleeping Dormitory (North Wing U=0.36..24.25 — twin draped beds + 2-drawer nightstands w/ lamps + plum aisle runner!)
    g_furn.add_box(1.40, 23.20, 29.85, 30.65, Z_F3 + 0.004, Z_F3 + 0.012, "SK_CarpetPlum")
    for idx_b, bu in enumerate((2.60, 5.80, 10.60, 14.20, 19.00, 22.20)):
        add_bed(g_furn, bu, 31.70, Z_F3 + 0.008, "S", w=0.96, l=1.92, quilt=("SK_QuiltPlum" if idx_b % 2 == 0 else "SK_QuiltSage"))
        add_nightstand(g_furn, bu + 0.86, 32.35, Z_F3 + 0.008, "S", has_lamp=(idx_b % 2 == 0))
    for idx_b, bu in enumerate((3.20, 9.20)):
        add_bed(g_furn, bu, 28.60, Z_F3 + 0.008, "N", w=0.96, l=1.92, quilt="SK_QuiltCream")
    # 3F South Dormer Suites (U=12.14..23.95, V=1.72..9.75 — enriched w/ rug, nightstands w/ lamps, framed art & white baseboards!)
    g_furn.add_quad_uv(uv_to_world(15.20, 5.20, Z_F3 + 0.012), uv_to_world(20.60, 5.20, Z_F3 + 0.012),
                       uv_to_world(20.60, 8.60, Z_F3 + 0.012), uv_to_world(15.20, 8.60, Z_F3 + 0.012), "SK_RugMedallionMat")
    add_bed(g_furn, 14.20, 6.20, Z_F3 + 0.008, "N", quilt="SK_QuiltPlum")
    add_nightstand(g_furn, 15.10, 6.85, Z_F3 + 0.008, "S", has_lamp=True)
    add_bed(g_furn, 21.80, 6.20, Z_F3 + 0.008, "N", quilt="SK_QuiltSage")
    add_nightstand(g_furn, 20.90, 6.85, Z_F3 + 0.008, "S", has_lamp=True)
    add_dresser_and_desk(g_furn, 14.20, 9.20, "S", 21.60, 9.20, "S", Z_F3 + 0.008)
    g_furn.add_box(13.18, 16.08, 1.725, 1.750, Z_F3 + 0.008, Z_F3 + 0.12, "SK_WhiteTrim")
    g_furn.add_box(18.88, 22.62, 1.725, 1.750, Z_F3 + 0.008, Z_F3 + 0.12, "SK_WhiteTrim")
    # 3F Code-Compliant Perimeter Guardrails enclosing BOTH Grand Stairwell AND South Stairwell cutouts (ZERO unguarded drop-offs!)
    # 1. Grand Stairwell South rail
    g_furn.add_box(15.20, 18.40, 18.36, 18.44, Z_F3 + 0.90, Z_F3 + 0.96, "SK_WalnutWood")
    for k in range(13):
        g_furn.add_box(15.25 + k*0.25, 15.29 + k*0.25, 18.38, 18.42, Z_F3 + 0.008, Z_F3 + 0.90, "SK_WhiteTrim")
    # 2. South Stairwell 3F Cutout Guardrails (West edge U=16.22, East edge U=18.74, North edge V=4.36 west half -> leaves clean 1.10m entry gate at top of Flight 2!)
    g_furn.add_box(16.18, 16.26, 1.72, 4.40, Z_F3 + 0.90, Z_F3 + 0.96, "SK_WalnutWood")   # West guardrail
    for k in range(11):
        g_furn.add_box(16.20, 16.24, 1.80 + k*0.25, 1.84 + k*0.25, Z_F3 + 0.008, Z_F3 + 0.90, "SK_WhiteTrim")
    g_furn.add_box(18.70, 18.78, 1.72, 4.40, Z_F3 + 0.90, Z_F3 + 0.96, "SK_WalnutWood")   # East guardrail
    for k in range(11):
        g_furn.add_box(18.72, 18.76, 1.80 + k*0.25, 1.84 + k*0.25, Z_F3 + 0.008, Z_F3 + 0.90, "SK_WhiteTrim")
    g_furn.add_box(16.265, 17.65, 4.32, 4.40, Z_F3 + 0.90, Z_F3 + 0.96, "SK_WalnutWood")  # North drop-off rail (clear of Flight 2 exit!)
    for k in range(6):
        g_furn.add_box(16.38 + k*0.24, 16.42 + k*0.24, 4.34, 4.38, Z_F3 + 0.008, Z_F3 + 0.90, "SK_WhiteTrim")
    # 3F Native Lights (incl. Main & South Stairwell top lights -> ZERO dark 3F zones!)
    for tag, lu, lv in [("F3_NW", 5.8, 30.2), ("F3_NM", 13.5, 30.2), ("F3_NE", 20.8, 30.2),
                        ("F3_Mid", 20.2, 20.0), ("F3_StairMain", 16.8, 20.5),
                        ("F3_SW", 14.5, 7.2), ("F3_SE", 21.2, 7.2), ("F3_StairSouth", 17.5, 2.8)]:
        add_downlight(g_furn, f"LT_{tag}", lu, lv, Z_F3_CLG, power=155.0)

# ==============================================================================
# 9. SCENE ASSEMBLY, NATIVE INVISIBLE CYCLES LIGHTS & SAVE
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

    g_shell = MeshGroup("SK_ExteriorShell")
    g_roof  = MeshGroup("SK_RoofAndDormers")
    g_trim  = MeshGroup("SK_ArchitecturalTrim")
    g_glass = MeshGroup("SK_Glazing")
    g_int   = MeshGroup("SK_InteriorStructure")
    g_furn  = MeshGroup("SK_InteriorFurnishings")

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

    root["building_id"] = ASSET_ID
    root["address"] = "427 North Russell Street, West Lafayette, IN 47906"
    root["gis_fid"] = 780
    root["bldg_abbr"] = "SOSK"
    root["coordinate_frame"] = "Campus world coordinates, identity transform"

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    n_verts = sum(len(o.data.vertices) for o in meshes)
    n_faces = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {OUT_BLEND}: {len(coll.all_objects)} objects ({len(meshes)} meshes: {n_verts} verts / {n_faces} faces, {len(LIGHTS_SPEC)} native lights, 1 root empty)")

if __name__ == "__main__":
    main()
