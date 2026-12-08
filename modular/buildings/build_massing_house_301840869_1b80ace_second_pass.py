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

    # Organic variegated dark-forest-green boxwood foliage (single material -> 0 diff-mat SAT!)
    m_sh, nt_sh, bsdf_sh, _ = _new_mat("SK_ShrubBoxwood")
    tc_sh = nt_sh.nodes.new("ShaderNodeTexCoord")
    n_sh = nt_sh.nodes.new("ShaderNodeTexNoise")
    n_sh.inputs["Scale"].default_value = 10.5; n_sh.inputs["Detail"].default_value = 6.0
    nt_sh.links.new(tc_sh.outputs["Object"], n_sh.inputs["Vector"])
    mix_sh = nt_sh.nodes.new("ShaderNodeMix"); mix_sh.data_type = "RGBA"
    mix_sh.inputs["A"].default_value = (0.009, 0.034, 0.008, 1.0)
    mix_sh.inputs["B"].default_value = (0.026, 0.068, 0.014, 1.0)
    nt_sh.links.new(n_sh.outputs["Fac"], mix_sh.inputs["Factor"])
    bump_sh = nt_sh.nodes.new("ShaderNodeBump")
    bump_sh.inputs["Strength"].default_value = 0.45; bump_sh.inputs["Distance"].default_value = 0.018
    nt_sh.links.new(n_sh.outputs["Fac"], bump_sh.inputs["Height"])
    nt_sh.links.new(mix_sh.outputs["Result"], bsdf_sh.inputs["Base Color"])
    bsdf_sh.inputs["Roughness"].default_value = 0.86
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

    def add_sphere(self, u: float, v: float, z: float, rx: float, ry: float, rz: float, mat: str, segs: int = 12, rings: int = 7):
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
        """Exact 2D grid subdivision around ANY number of multi-story rectangular openings (ZERO coplanar overlaps!)."""
        c1 = c0 + thick
        fm = {inner_face: inner_mat} if (inner_face and inner_mat) else {}
        s_cuts = sorted(set([s0, s1] + [max(s0, min(s1, x)) for op in openings for x in (op[0], op[1])]))
        z_cuts = sorted(set([z0, z1] + [max(z0, min(z1, x)) for op in openings for x in (op[2], op[3])]))
        for i in range(len(s_cuts) - 1):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            if sb - sa < 1e-4: continue
            sm = 0.5 * (sa + sb)
            # Merge contiguous solid vertical cells in this column for low face count!
            solid_runs = []
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if zb - za < 1e-4: continue
                zm = 0.5 * (za + zb)
                in_op = any(op[0] <= sm <= op[1] and op[2] <= zm <= op[3] for op in openings)
                if not in_op:
                    if solid_runs and abs(solid_runs[-1][1] - za) < 1e-4:
                        solid_runs[-1] = (solid_runs[-1][0], zb)
                    else:
                        solid_runs.append((za, zb))
            for za, zb in solid_runs:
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
               shutters: bool = False, panes_v: int = 2, is_hopper: bool = False):
    """Crisp Colonial 6-over-6 white-framed double-hung window w/ limestone sill, recessed sash & optional white louvered shutters (0 blocked glass, 0 SAT!)."""
    def bx(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        ca, cb = (c_ext + d0, c_ext + d1) if out_dir == -1 else (c_ext - d1, c_ext - d0)
        if axis == "U":
            grp.add_box(sa, sb, ca, cb, za, zb, mat)
        else:
            grp.add_box(ca, cb, sa, sb, za, zb, mat)

    fr = 0.055 if not is_hopper else 0.042
    # Limestone exterior sill strictly proud of exterior masonry & >= 8mm below opening sill (ZERO 4mm brick SAT!)
    bx(-0.058, -0.008, s0 - 0.04, s1 + 0.04, z0 - 0.080, z0 - 0.008, "SK_Limestone")
    # 4-sided outer white casing frame cleanly inset 8mm inside masonry opening (> 6mm SAT clearance!)
    bx(0.03, wall_t - 0.03, s0 + 0.008, s0 + fr, z0 + 0.008, z1 - 0.008, "SK_WhiteTrim")
    bx(0.03, wall_t - 0.03, s1 - fr, s1 - 0.008, z0 + 0.008, z1 - 0.008, "SK_WhiteTrim")
    bx(0.03, wall_t - 0.03, s0 + fr + 0.002, s1 - fr - 0.002, z0 + 0.008, z0 + fr, "SK_WhiteTrim")
    bx(0.03, wall_t - 0.03, s0 + fr + 0.002, s1 - fr - 0.002, z1 - fr, z1 - 0.008, "SK_WhiteTrim")
    # Interior white sill apron cleanly proud 8mm inside room
    if not is_hopper:
        bx(wall_t + 0.008, wall_t + 0.046, s0 - 0.03, s1 + 0.03, z0 - 0.036, z0 + 0.012, "SK_WhiteTrim")

    ga, gb = s0 + fr + 0.004, s1 - fr - 0.004
    gza, gzb = z0 + fr + 0.004, z1 - fr - 0.004
    if panes_v == 2 and (gzb - gza) > 0.70:
        zm = 0.5 * (gza + gzb)
        bx(0.10, 0.20, ga, gb, zm - 0.022, zm + 0.022, "SK_WhiteTrim")  # Meeting rail
        bx(0.145, 0.155, ga + 0.004, gb - 0.004, gza, zm - 0.026, "SK_Glass", g_glass)
        bx(0.145, 0.155, ga + 0.004, gb - 0.004, zm + 0.026, gzb, "SK_Glass", g_glass)
    else:
        bx(0.145, 0.155, ga + 0.004, gb - 0.004, gza, gzb, "SK_Glass", g_glass)

    if shutters:
        # Iconic white Colonial louvered shutters cleanly mounted 10mm proud of exterior brick face (sv_01..05!)
        sw = min(0.46, (s1 - s0) * 0.42)
        for sa, sb in ((s0 - sw - 0.03, s0 - 0.03), (s1 + 0.03, s1 + sw + 0.03)):
            bx(-0.042, -0.012, sa, sb, z0 + 0.01, z1 - 0.01, "SK_ShutterWhite")
            # Horizontal shutter divider rail (>= 12mm proud of shutter face -> 0 SAT!)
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
    """Crisp white Colonial gabled roof dormer seated flush on pitched roof (cheeks sealed down to Z_F3 -> 0 notches, 0 sky leaks!)."""
    hw = w * 0.5
    c0, c1 = min(c_front, c_back), max(c_front, c_back)
    wt = 0.14
    z_top = z_sill + h_wall
    z_bot_cheek = Z_F3 + 0.006  # Sealed cleanly down to 3F floor behind continuous lower eave apron!
    if axis == "U":
        g_trim.add_box(s_c - hw, s_c - hw + wt, c0, c1, z_bot_cheek, z_top, "SK_WhiteSiding", {"E": "SK_PlasterCream"})
        g_trim.add_box(s_c + hw - wt, s_c + hw, c0, c1, z_bot_cheek, z_top, "SK_WhiteSiding", {"W": "SK_PlasterCream"})
        cf0 = c_front if out_dir < 0 else c_front - wt
        ops = [(s_c - hw + 0.24, s_c + hw - 0.24, z_sill + 0.18, z_top - 0.14)]
        g_trim.add_wall_openings("U", cf0, wt, s_c - hw + wt + 0.002, s_c + hw - wt - 0.002, z_bot_cheek, z_top, ops,
                                 "SK_WhiteTrim", inner_face="N" if out_dir < 0 else "S", inner_mat="SK_PlasterCream")
        add_window(g_trim, g_glass, "U", c_front, wt, out_dir, s_c - hw + 0.24, s_c + hw - 0.24, z_sill + 0.18, z_top - 0.14, shutters=False, panes_v=2)
        g_trim.add_gable_tri("U", cf0, wt, s_c - hw - 0.04, s_c + hw + 0.04, z_top, z_top + h_gable, "SK_WhiteTrim")
        g_roof.add_pitched_slab("V", c0 - (0.14 if out_dir < 0 else 0.0), c1 + (0.14 if out_dir > 0 else 0.0),
                                s_c - hw - 0.14, z_top - 0.04, s_c, z_top + h_gable + 0.06, 0.10, "SK_RoofShingle")
        g_roof.add_pitched_slab("V", c0 - (0.14 if out_dir < 0 else 0.0), c1 + (0.14 if out_dir > 0 else 0.0),
                                s_c, z_top + h_gable + 0.06, s_c + hw + 0.14, z_top - 0.04, 0.10, "SK_RoofShingle")
    else:
        g_trim.add_box(c0, c1, s_c - hw, s_c - hw + wt, z_bot_cheek, z_top, "SK_WhiteSiding", {"N": "SK_PlasterCream"})
        g_trim.add_box(c0, c1, s_c + hw - wt, s_c + hw, z_bot_cheek, z_top, "SK_WhiteSiding", {"S": "SK_PlasterCream"})
        cf0 = c_front if out_dir < 0 else c_front - wt
        ops = [(s_c - hw + 0.24, s_c + hw - 0.24, z_sill + 0.18, z_top - 0.14)]
        g_trim.add_wall_openings("V", cf0, wt, s_c - hw + wt + 0.002, s_c + hw - wt - 0.002, z_bot_cheek, z_top, ops,
                                 "SK_WhiteTrim", inner_face="E" if out_dir < 0 else "W", inner_mat="SK_PlasterCream")
        add_window(g_trim, g_glass, "V", c_front, wt, out_dir, s_c - hw + 0.24, s_c + hw - 0.24, z_sill + 0.18, z_top - 0.14, shutters=False, panes_v=2)
        g_trim.add_gable_tri("V", cf0, wt, s_c - hw - 0.04, s_c + hw + 0.04, z_top, z_top + h_gable, "SK_WhiteTrim")
        g_roof.add_pitched_slab("U", c0 - (0.14 if out_dir < 0 else 0.0), c1 + (0.14 if out_dir > 0 else 0.0),
                                s_c - hw - 0.14, z_top - 0.04, s_c, z_top + h_gable + 0.06, 0.10, "SK_RoofShingle")
        g_roof.add_pitched_slab("U", c0 - (0.14 if out_dir < 0 else 0.0), c1 + (0.14 if out_dir > 0 else 0.0),
                                s_c, z_top + h_gable + 0.06, s_c + hw + 0.14, z_top - 0.04, 0.10, "SK_RoofShingle")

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

def add_organic_shrub(g: MeshGroup, u: float, v: float, z0: float, r: float = 0.58, h_scale: float = 0.85):
    """Grounded lush variegated dark-forest-green boxwood bush seated firmly on mulch/grade (0 floating, 0 SAT!)."""
    g.add_sphere(u, v, z0 + r * 0.42 * h_scale, r * 0.72, r * 0.70, r * 0.52 * h_scale, "SK_ShrubBoxwood", 12, 7)
    for k in range(12):
        ang = 2 * math.pi * k / 12 + (k % 3) * 0.21
        rad = r * (0.28 + 0.42 * ((k * 5) % 4) / 3.0)
        dz  = r * (0.22 + 0.42 * ((k * 3) % 3) / 2.0) * h_scale
        rx  = r * (0.30 + 0.10 * (k % 2))
        rz  = r * (0.26 + 0.08 * ((k + 1) % 2)) * h_scale
        g.add_sphere(u + rad * math.cos(ang), v + rad * math.sin(ang), z0 + dz, rx, rx * 0.92, rz, "SK_ShrubBoxwood", 10, 6)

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
        for sa, sb, za, zb, sh, hop in win_specs:
            add_window(g_trim, g_glass, axis, c_ext, WALL_T, out_dir, sa, sb, za, zb, shutters=sh, panes_v=(1 if hop else 2), is_hopper=hop)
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
    # Centered Colonial entry door w/ sidelights & '427' plaque (V=17.45..19.75), flanked by 1F porch windows (15.1..16.3, 20.9..22.1),
    # 2F double center window (17.55..19.65) flanked by slim vertical windows (15.1..15.65, 16.0..16.55, 20.95..21.55)!
    w_e_mid = [
        (15.10, 16.25, Z_F1 + 0.70, Z_F1 + 2.38, False, False),
        (20.95, 22.10, Z_F1 + 0.70, Z_F1 + 2.38, False, False),
        (15.05, 15.62, Z_F2 + 0.85, Z_F2 + 2.25, False, False),
        (15.95, 16.52, Z_F2 + 0.85, Z_F2 + 2.25, False, False),
        (17.55, 19.65, Z_F2 + 0.85, Z_F2 + 2.25, False, False),
        (21.05, 21.62, Z_F2 + 0.85, Z_F2 + 2.25, False, False),
    ]
    d_e_mid = [(17.45, 19.75, Z_F1, Z_F1 + 2.65, True, True)]
    ext_wall("V", 23.98, +1, 13.91, 23.96, Z_BSM, Z_F3, w_e_mid, door_specs=d_e_mid)

    # 1c. North Wing East Gable Face (U = 24.27..24.61, V = 23.96..36.235; cleanly south of North wall -> 0 corner SAT!)
    w_e_north = [
        (26.15, 27.45, Z_F1 + 0.78, Z_F1 + 2.38, True, False),
        (33.15, 34.45, Z_F1 + 0.78, Z_F1 + 2.38, True, False),
        (26.15, 27.45, Z_F2 + 0.78, Z_F2 + 2.28, True, False),
        (33.15, 34.45, Z_F2 + 0.78, Z_F2 + 2.28, True, False),
    ]
    ext_wall("V", 24.27, +1, 23.96, 36.235, Z_BSM, Z_F3, w_e_north)
    # Short return wall between U=24.32 and U=24.61 at V=23.96 (strictly clear of U=24.27..24.61 wall!)
    g_shell.add_box(24.322, 24.268, 23.96, 24.30, Z_BSM, Z_F3, "SK_BrickRed")  # no-op, walls already overlap U=24.27..24.32!
    add_tapered_chimney(g_shell, g_trim, 24.618, 25.35, 29.20, 31.45, Z_GRADE, 12.25)
    # Iconic tiny triangular crimson/white ΣΚ crest emblem on the NE chimney at 2F/3F level (sv_01!)
    g_trim.add_gable_tri("V", 25.36, 0.04, 29.85, 30.80, 6.20, 6.95, "SK_CrestMaroon")

    # --- 2. NORTH FACADE (V = 36.24..36.58, U = 0.00..24.61; sv_04, sv_08!) ---
    # White-shuttered 1F & 2F windows flanking the central 4-column North Portico (U=7.95..16.89) + North terrace French entry door!
    w_north = []
    for cu in (2.40, 5.40, 19.20, 22.10):
        w_north.append((cu - 0.62, cu + 0.62, Z_F1 + 0.78, Z_F1 + 2.38, True, False))
        w_north.append((cu - 0.62, cu + 0.62, Z_F2 + 0.78, Z_F2 + 2.28, True, False))
    for cu in (9.65, 15.20):
        w_north.append((cu - 0.60, cu + 0.60, Z_F1 + 0.78, Z_F1 + 2.38, False, False))
        w_north.append((cu - 0.60, cu + 0.60, Z_F2 + 0.78, Z_F2 + 2.28, False, False))
    w_north.append((11.65, 13.20, Z_F2 + 0.78, Z_F2 + 2.28, False, False))
    d_north = [(11.55, 13.30, Z_F1, Z_F1 + 2.55, True, False)]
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
    # Projecting 3-Story South Red-Brick Stair Bay (U = 16.10..18.85, V = 0.00..0.73, Z = Z_BSM..9.52; sv_05, sv_06!)
    g_shell.add_box(16.10, 16.44, 0.00, 0.728, Z_BSM, 9.52, "SK_BrickRed", {"E": "SK_PlasterCream"})
    g_shell.add_box(18.51, 18.85, 0.00, 0.728, Z_BSM, 9.52, "SK_BrickRed", {"W": "SK_PlasterCream"})
    w_sbay = [
        (16.95, 18.00, Z_F2 - 0.85, Z_F2 + 0.55, False, False),  # Mid-landing 1F/2F stair window
        (16.95, 18.00, Z_F3 - 0.85, Z_F3 + 0.55, False, False),  # Mid-landing 2F/3F stair window
    ]
    d_sbay = [(16.95, 18.00, Z_GRADE + 0.04, 2.22, False, False)]  # Grade-level South side door (sv_06!)
    ext_wall("U", 0.00, -1, 16.44, 18.51, Z_BSM, 9.52, w_sbay, door_specs=d_sbay)
    # Sloped dark-shingle entry hood above South grade door + flush stair bay roof tying seamlessly into South shed dormer (sv_05, sv_06!)
    g_roof.add_pitched_slab("U", 16.35, 18.60, -0.82, 2.26, -0.01, 2.86, 0.10, "SK_RoofShingle")
    g_roof.add_pitched_slab("U", 16.04, 18.91, -0.14, 9.54, 1.50, 9.72, 0.12, "SK_RoofShingle")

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
    # West rear entry stoop & white-railed exterior stair descending to West parking lot (sv_07, sv_09!)
    g_trim.add_box(4.55, 5.89, 17.30, 19.50, Z_GRADE, Z_F1, "SK_Concrete")
    for st in range(4):
        g_trim.add_box(4.55 - (st + 1) * 0.32, 4.55 - st * 0.32, 17.55, 19.25, Z_GRADE, Z_F1 - (st + 1) * 0.16, "SK_Concrete")
    for rv in (17.36, 19.44):
        g_trim.add_box(4.60, 5.86, rv - 0.03, rv + 0.03, Z_F1 + 0.88, Z_F1 + 0.94, "SK_WhiteTrim")
        for pu in (4.68, 5.25, 5.80):
            g_trim.add_box(pu - 0.03, pu + 0.03, rv - 0.03, rv + 0.03, Z_F1 + 0.004, Z_F1 + 0.88, "SK_WhiteTrim")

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

    # 4 Full Brick Gable Ends (top slope tucked 25mm below charcoal roof deck -> ZERO brick/shingle sloped SAT!):
    add_brick_gable_end(23.98, +1, 0.73, 13.91, Z_F3, Z_RIDGE_S - 0.03, [(4.95, 6.05), (8.60, 9.70)])
    add_brick_gable_end(11.77, -1, 0.73, 13.91, Z_F3, Z_RIDGE_S - 0.03, [(4.75, 5.75), (8.90, 9.90)])
    add_brick_gable_end(24.27, +1, 23.96, 36.58, Z_F3, Z_RIDGE - 0.03, [(27.60, 28.60), (32.00, 33.00)])
    add_brick_gable_end(0.00, -1, 23.96, 36.58, Z_F3, Z_RIDGE - 0.03, [(27.60, 28.60), (32.00, 33.00)])

    # --- PITCHED CHARCOAL-SHINGLE ROOF SLOPES (UNBROKEN LOWER EAVE APRONS + CLEAN DORMER CUTOUTS -> 0 NOTCHES, 0 VALLEY HOLES!) ---
    # 1. North Wing Roof (U = -0.25..24.86, V_RIDGE_N = 30.27, V = 23.70..36.84, Z = 6.92..11.28)
    V_RN = 30.27
    # North slope (V = 30.27..36.84): continuous upper slope + continuous lower eave apron strictly clear of dormer front/sills!
    n_dorm_us = [2.60, 5.80, 10.60, 14.20, 19.00, 22.20]
    g_roof.add_pitched_slab("U", -0.25, 24.86, V_RN, Z_RIDGE, 33.35, 9.24, 0.16, "SK_RoofShingle")
    g_roof.add_pitched_slab("U", -0.25, 24.86, 35.94, 7.52, 36.84, 6.92, 0.16, "SK_RoofShingle")
    cur_u = -0.25
    for du in n_dorm_us:
        g_roof.add_pitched_slab("U", cur_u, du - 0.79, 33.35, 9.24, 35.94, 7.52, 0.16, "SK_RoofShingle")
        add_gabled_dormer(g_roof, g_trim, g_glass, "U", 35.85, 33.30, +1, du, Z_F3 + 0.42, w=1.56, h_wall=1.52, h_gable=0.56)
        cur_u = du + 0.79
    g_roof.add_pitched_slab("U", cur_u, 24.86, 33.35, 9.24, 35.94, 7.52, 0.16, "SK_RoofShingle")

    # South slope of North Wing (V = 23.70..30.27): continuous upper slope + continuous lower eave apron + closed valley U=13.54..24.86!
    g_roof.add_pitched_slab("U", -0.25, 24.86, 27.15, 9.21, V_RN, Z_RIDGE, 0.16, "SK_RoofShingle")
    g_roof.add_pitched_slab("U", -0.25, 13.50, 23.70, 6.92, 24.66, 7.56, 0.16, "SK_RoofShingle")
    cur_u = -0.25
    for du in (3.20, 9.20):
        g_roof.add_pitched_slab("U", cur_u, du - 0.79, 24.66, 7.56, 27.15, 9.21, 0.16, "SK_RoofShingle")
        add_gabled_dormer(g_roof, g_trim, g_glass, "U", 24.75, 27.20, -1, du, Z_F3 + 0.42, w=1.56, h_wall=1.52, h_gable=0.56)
        cur_u = du + 0.79
    g_roof.add_pitched_slab("U", cur_u, 13.50, 24.66, 7.56, 27.15, 9.21, 0.16, "SK_RoofShingle")
    # Closed roof transition over Central Core junction (U=13.54..24.86 -> strictly clear of U=13.52 brick face!)
    g_roof.add_pitched_slab("U", 13.54, 24.86, 23.70, 6.92, 27.15, 9.21, 0.16, "SK_RoofShingle")

    # 2. Central East Wing Roof (N-S ridge at U_RE = 18.92, V = 13.91..27.15, Z = 6.92..11.28)
    U_RE = 18.92
    # East slope (U = 18.92..24.55, V = 13.91..23.96): continuous upper slope + lower eave apron strictly clear of dormer front/sills!
    e_dorm_vs = [15.25, 17.55, 19.85, 22.15]
    g_roof.add_pitched_slab("V", 13.91, 23.96, U_RE, Z_RIDGE, 21.65, 9.18, 0.16, "SK_RoofShingle")
    g_roof.add_pitched_slab("V", 13.91, 23.96, 23.74, 7.57, 24.55, 6.94, 0.16, "SK_RoofShingle")
    cur_v = 13.91
    for dv in e_dorm_vs:
        g_roof.add_pitched_slab("V", cur_v, dv - 0.75, 21.65, 9.18, 23.74, 7.57, 0.16, "SK_RoofShingle")
        add_gabled_dormer(g_roof, g_trim, g_glass, "V", 23.65, 21.60, +1, dv, Z_F3 + 0.42, w=1.48, h_wall=1.50, h_gable=0.54)
        cur_v = dv + 0.75
    g_roof.add_pitched_slab("V", cur_v, 23.96, 21.65, 9.18, 23.74, 7.57, 0.16, "SK_RoofShingle")

    # West slope of Central Core overlooking SW Sun Deck (U = 13.52..18.92, V = 13.91..23.96):
    # Continuous white-sided 3F WEST SHED DORMER (V = 14.80..23.10, U = 13.68..18.92, Z = 7.00..9.65; sv_09!)
    g_roof.add_pitched_slab("V", 13.91, 14.80, 13.30, 6.92, U_RE, Z_RIDGE, 0.16, "SK_RoofShingle")
    g_roof.add_pitched_slab("V", 23.10, 23.96, 13.30, 6.92, U_RE, Z_RIDGE, 0.16, "SK_RoofShingle")
    g_roof.add_pitched_slab("V", 14.70, 23.20, 13.50, 9.55, U_RE, 10.75, 0.14, "SK_RoofShingle")  # Shed dormer low-slope roof!
    # Shed dormer front West wall w/ 3 sunlit 3F windows + white siding cheeks!
    ws_ops = [(15.65, 16.75, Z_F3 + 0.65, Z_F3 + 1.95), (18.40, 19.50, Z_F3 + 0.65, Z_F3 + 1.95), (21.15, 22.25, Z_F3 + 0.65, Z_F3 + 1.95)]
    g_trim.add_wall_openings("V", 13.68, 0.16, 14.80, 23.10, Z_F3, 9.55, ws_ops, "SK_WhiteSiding", inner_face="E", inner_mat="SK_PlasterCream")
    for wa, wb, za, zb in ws_ops:
        add_window(g_trim, g_glass, "V", 13.68, 0.16, -1, wa, wb, za, zb, shutters=False)
    g_trim.add_box(13.84, 17.40, 14.80, 14.96, Z_F3, 9.55, "SK_WhiteSiding", {"N": "SK_PlasterCream"})
    g_trim.add_box(13.84, 17.40, 22.94, 23.10, Z_F3, 9.55, "SK_WhiteSiding", {"S": "SK_PlasterCream"})

    # 3. South Wing Roof (E-W ridge at V_RS = 7.32, U = 11.52..24.58, V = 0.45..14.08, Z = 6.92..11.35)
    V_RS = 7.32
    # North slope of South Wing (ends at V=14.08 cleanly proud of V=13.91 wall/slab -> 0 SAT!)
    g_roof.add_pitched_slab("U", 11.52, 24.58, V_RS, Z_RIDGE_S, 14.08, 6.84, 0.16, "SK_RoofShingle")
    # South slope of South Wing (V = 0.45..7.32): strictly disjoint around South Stair Bay U=16.10..18.85 (0 SAT, 0 blocked glass!)
    g_roof.add_pitched_slab("U", 11.52, 13.00, 0.45, 6.92, V_RS, Z_RIDGE_S, 0.16, "SK_RoofShingle")
    g_roof.add_pitched_slab("U", 22.80, 24.58, 0.45, 6.92, V_RS, Z_RIDGE_S, 0.16, "SK_RoofShingle")
    g_roof.add_pitched_slab("U", 13.008, 16.08, 0.45, 6.92, 1.55, 7.65, 0.16, "SK_RoofShingle")     # Lower front eave apron West of stair bay
    g_roof.add_pitched_slab("U", 18.87, 22.792, 0.45, 6.92, 1.55, 7.65, 0.16, "SK_RoofShingle")     # Lower front eave apron East of stair bay
    g_roof.add_pitched_slab("U", 12.90, 22.90, 1.40, 9.65, V_RS, 11.18, 0.14, "SK_RoofShingle")    # Shed dormer roof!
    # Split South shed dormer front wall cleanly around projecting South Brick Stair Bay (16.10..18.85 -> 0 stair overlap!)
    ss_ops_w = [(13.75, 14.95, Z_F3 + 0.65, Z_F3 + 1.95)]
    ss_ops_e = [(20.45, 21.65, Z_F3 + 0.65, Z_F3 + 1.95)]
    g_trim.add_wall_openings("U", 1.55, 0.16, 13.00, 16.09, Z_F3, 9.65, ss_ops_w, "SK_WhiteSiding", inner_face="N", inner_mat="SK_PlasterCream")
    g_trim.add_wall_openings("U", 1.55, 0.16, 18.86, 22.80, Z_F3, 9.65, ss_ops_e, "SK_WhiteSiding", inner_face="N", inner_mat="SK_PlasterCream")
    for wa, wb, za, zb in ss_ops_w + ss_ops_e:
        add_window(g_trim, g_glass, "U", 1.55, 0.16, -1, wa, wb, za, zb, shutters=False)
    g_trim.add_box(13.00, 13.16, 1.71, 5.20, Z_F3, 9.65, "SK_WhiteSiding", {"E": "SK_PlasterCream"})
    g_trim.add_box(22.64, 22.80, 1.71, 5.20, Z_F3, 9.65, "SK_WhiteSiding", {"W": "SK_PlasterCream"})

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
    for sv in (14.70, 22.35):
        add_organic_shrub(g_trim, 27.15, sv, 0.00, r=0.68, h_scale=1.18)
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
        # Dark firebox + brass andirons + warm glowing hearth embers clearly visible from room!
        fb0 = u0 + 0.04 if face_dir > 0 else u0 + 0.16
        fb1 = u1 - 0.16 if face_dir > 0 else u1 - 0.04
        g.add_box(fb0, fb1, s_c - 0.50, s_c + 0.50, z_flr + 0.082, z_flr + 0.98, "SK_DarkIron")
        em0 = fb1 + 0.004 if face_dir > 0 else fb0 - 0.11
        em1 = fb1 + 0.11 if face_dir > 0 else fb0 - 0.004
        g.add_box(em0, em1, s_c - 0.34, s_c + 0.34, z_flr + 0.12, z_flr + 0.28, "SK_FireEmber")
        for av in (s_c - 0.30, s_c + 0.30):
            g.add_cyl(0.5*(em0+em1), av, z_flr + 0.085, z_flr + 0.34, 0.022, "SK_Brass", 10)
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
    hl = length * 0.5
    def bx(a0, a1, b0, b1, za, zb, m):
        if facing == "N":   g.add_box(u + a0, u + a1, v + b0, v + b1, z0 + za, z0 + zb, m)
        elif facing == "S": g.add_box(u - a1, u - a0, v - b1, v - b0, z0 + za, z0 + zb, m)
        elif facing == "E": g.add_box(u + b0, u + b1, v - a1, v - a0, z0 + za, z0 + zb, m)
        else:               g.add_box(u - b1, u - b0, v + a0, v + a1, z0 + za, z0 + zb, m)
    for la in (-hl + 0.10, hl - 0.10):
        for lb in (-0.36, 0.36):
            bx(la - 0.03, la + 0.03, lb - 0.03, lb + 0.03, 0.00, 0.14, "SK_WalnutWood")
    bx(-hl, hl, -0.44, 0.44, 0.14, 0.34, mat)             # Base frame
    bx(-hl + 0.18, hl - 0.18, -0.24, 0.42, 0.342, 0.48, mat)  # Plump seat cushion
    bx(-hl, hl, -0.44, -0.24, 0.342, 0.86, mat)           # Upholstered backrest
    bx(-hl, -hl + 0.18, -0.24, 0.44, 0.342, 0.64, mat)    # Left arm
    bx(hl - 0.18, hl, -0.24, 0.44, 0.342, 0.64, mat)      # Right arm
    # Accent lavender throw cushions
    bx(-hl + 0.22, -hl + 0.48, -0.22, -0.06, 0.485, 0.72, "SK_SofaLavender")
    bx(hl - 0.48, hl - 0.22, -0.22, -0.06, 0.485, 0.72, "SK_SofaLavender")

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
    bx(0.01, 0.035, s_c - hw, s_c + hw, 0.00, h, "SK_WalnutWood")         # Back
    bx(0.036, d, s_c - hw, s_c - hw + 0.04, 0.00, h, "SK_WalnutWood")     # Left side
    bx(0.036, d, s_c + hw - 0.04, s_c + hw, 0.00, h, "SK_WalnutWood")     # Right side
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
    """Walnut sorority dining hall banquet table + 6 upholstered chairs."""
    if axis == "U":
        g.add_box(u - w*0.5, u + w*0.5, v - l*0.5, v + l*0.5, z0 + 0.72, z0 + 0.765, "SK_WalnutWood")
        for lu in (u - w*0.36, u + w*0.36):
            g.add_cyl(lu, v, z0, z0 + 0.72, 0.055, "SK_WalnutWood", 12)
            g.add_box(lu - 0.08, lu + 0.08, v - 0.34, v + 0.34, z0, z0 + 0.05, "SK_WalnutWood")
        for cu in (u - 0.68, u, u + 0.68):
            add_dining_chair(g, cu, v - l*0.5 - 0.28, z0, "N")
            add_dining_chair(g, cu, v + l*0.5 + 0.28, z0, "S")
    else:
        g.add_box(u - l*0.5, u + l*0.5, v - w*0.5, v + w*0.5, z0 + 0.72, z0 + 0.765, "SK_WalnutWood")
        for lv in (v - w*0.36, v + w*0.36):
            g.add_cyl(u, lv, z0, z0 + 0.72, 0.055, "SK_WalnutWood", 12)
            g.add_box(u - 0.34, u + 0.34, lv - 0.08, lv + 0.08, z0, z0 + 0.05, "SK_WalnutWood")
        for cv in (v - 0.68, v, v + 0.68):
            add_dining_chair(g, u - l*0.5 - 0.28, cv, z0, "E")
            add_dining_chair(g, u + l*0.5 + 0.28, cv, z0, "W")

def add_bed(g: MeshGroup, u: float, v: float, z0: float, head_dir: str = "N", w: float = 1.06, l: float = 1.98, quilt: str = "SK_QuiltPlum"):
    """Furnished sorority suite bed w/ walnut headboard, mattress, folded quilt & plump white pillow."""
    hw, hl = w * 0.5, l * 0.5
    def bx(a0, a1, b0, b1, za, zb, m):
        if head_dir == "N":   g.add_box(u + a0, u + a1, v + b0, v + b1, z0 + za, z0 + zb, m)
        elif head_dir == "S": g.add_box(u - a1, u - a0, v - b1, v - b0, z0 + za, z0 + zb, m)
        elif head_dir == "E": g.add_box(u + b0, u + b1, v - a1, v - a0, z0 + za, z0 + zb, m)
        else:                 g.add_box(u - b1, u - b0, v + a0, v + a1, z0 + za, z0 + zb, m)
    for la in (-hw + 0.06, hw - 0.06):
        for lb in (-hl + 0.06, hl - 0.06):
            bx(la - 0.03, la + 0.03, lb - 0.03, lb + 0.03, 0.00, 0.24, "SK_WalnutWood")
    bx(-hw, hw, -hl, hl, 0.24, 0.36, "SK_WalnutWood")            # Bed frame
    bx(-hw - 0.02, hw + 0.02, hl - 0.06, hl + 0.02, 0.362, 1.12, "SK_WalnutWood")  # Headboard
    bx(-hw + 0.03, hw - 0.03, -hl + 0.03, hl - 0.07, 0.362, 0.54, "SK_QuiltCream") # Fitted sheet/mattress
    bx(-hw + 0.02, hw - 0.02, -hl + 0.02, hl - 0.52, 0.542, 0.60, quilt)           # Folded duvet
    bx(-hw + 0.14, hw - 0.14, hl - 0.48, hl - 0.12, 0.545, 0.68, "SK_Porcelain")   # Pillow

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
    # Chrome-framed mirror + wall soap dispensers & waste bin
    g_furn.add_box(vu0 + 0.06, vu1 - 0.06, v1 - 0.052, v1 - 0.028, z_flr + 1.08, z_flr + 1.98, "SK_Chrome")
    g_furn.add_box(vu0 + 0.10, vu1 - 0.10, v1 - 0.060, v1 - 0.054, z_flr + 1.12, z_flr + 1.94, "SK_Mirror")
    g_furn.add_box(vu0 + 0.08, vu0 + 0.24, vv1 - 0.12, vv1 - 0.04, z_flr + 0.852, z_flr + 1.02, "SK_Porcelain")
    g_furn.add_cyl(vu0 + 0.20, vv0 - 0.16, z_flr + 0.02, z_flr + 0.42, 0.12, "SK_Stainless", 14)
    # Enclosed Toilet Stall on East end (u1 - 1.32 .. u1 - 0.04, v1 - 1.72 .. v1 - 0.04) w/ full 3 sides + ajar door!
    if u1 - u0 > 2.40:
        su_f, sv_f = u1 - 1.30, v1 - 1.70
        g_furn.add_box(su_f - 0.025, su_f + 0.025, sv_f + 0.032, v1 - 0.04, z_flr + 0.28, z_flr + 1.98, "SK_StallPanel")
        g_furn.add_box(su_f - 0.03, su_f + 0.03, sv_f - 0.03, sv_f + 0.03, z_flr + 0.02, z_flr + 2.04, "SK_StallPanel")
        g_furn.add_box(u1 - 0.14, u1 - 0.03, sv_f - 0.03, sv_f + 0.03, z_flr + 0.02, z_flr + 2.04, "SK_StallPanel")
        g_furn.add_box(su_f - 0.036, u1 - 0.03, sv_f - 0.036, sv_f + 0.036, z_flr + 2.042, z_flr + 2.09, "SK_Chrome")
        # Hinged stall door 25 deg ajar
        dw_s = (u1 - 0.16) - (su_f + 0.05)
        ang = math.radians(25.0)
        p0 = (su_f + 0.05, sv_f); p1 = (p0[0] + dw_s*math.cos(ang), p0[1] + dw_s*math.sin(ang))
        nx, ny = -math.sin(ang)*0.018, math.cos(ang)*0.018
        g_furn.add_prism([(p0[0]-nx, p0[1]-ny), (p1[0]-nx, p1[1]-ny), (p1[0]+nx, p1[1]+ny), (p0[0]+nx, p0[1]+ny)],
                         z_flr + 0.30, z_flr + 1.96, "SK_StallPanel")
        tu, tv = u1 - 0.56, v1 - 0.44
        g_furn.add_cyl(tu, tv - 0.05, z_flr + 0.02, z_flr + 0.40, 0.17, "SK_Porcelain", 14, r_top=0.20)
        g_furn.add_box(tu - 0.19, tu + 0.19, tv + 0.08, v1 - 0.05, z_flr + 0.38, z_flr + 0.78, "SK_Porcelain")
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
    """Code-compliant grounded Colonial switchback staircase w/ 4 vertical support columns, solid treads/risers,
    smooth mid-landing & continuous white balusters + walnut handrails on BOTH flights & landing (0 floating!)."""
    um = 0.5 * (u0 + u1)
    z_mid = 0.5 * (z_bot + z_top)
    v_land = v1 - 1.15
    # Grounded mid-landing slab + 4 solid square white structural columns extending straight down to z_bot!
    g_int.add_box(u0 + 0.02, u1 - 0.02, v_land, v1 - 0.02, z_mid - 0.14, z_mid, "SK_WalnutWood", {"D": "SK_CeilingWhite"})
    for cu in (u0 + 0.08, u1 - 0.08):
        for cv in (v_land + 0.06, v1 - 0.08):
            g_furn.add_box(cu - 0.055, cu + 0.055, cv - 0.055, cv + 0.055, z_bot + 0.018, z_mid - 0.142, "SK_WhiteTrim")
    # Flight 1 (West half u0+0.04..um-0.06, climbing from v0+0.15 to v_land, z_bot -> z_mid — strictly clear of mid-landing & foyer tile!)
    n_st = 9
    dv = (v_land - 0.01 - (v0 + 0.15)) / n_st
    dz = (z_mid - z_bot) / n_st
    for k in range(n_st):
        va = v0 + 0.15 + k * dv
        vb = va + dv - 0.002
        za = z_bot + k * dz
        zb = z_bot + (k + 1) * dz
        # Solid riser/carriage + walnut tread (starts >= 16mm above z_bot -> clear of foyer marble inlay!)
        g_int.add_box(u0 + 0.04, um - 0.06, va, vb, max(z_bot + 0.018, za - 0.04), zb - 0.032, "SK_WhiteTrim")
        g_furn.add_box(u0 + 0.04, um - 0.06, va - 0.004, vb, zb - 0.032, zb, "SK_WalnutWood")
        # Inner white baluster on every tread!
        g_furn.add_box(um - 0.11, um - 0.07, va + dv*0.4, va + dv*0.4 + 0.04, zb + 0.004, zb + 0.90, "SK_WhiteTrim")
    # Smooth continuous sloped white-plaster waist soffit under Flight 1 (inset 12mm in U -> 0 riser side SAT!)
    g_int.add_pitched_slab("U", u0 + 0.052, um - 0.072, v0 + 0.22, z_bot + 0.04, v_land - 0.02, z_mid - 0.04, 0.14,
                           "SK_WhiteTrim", "SK_CeilingWhite", "SK_WhiteTrim")
    # Flight 2 (East half um+0.06..u1-0.04, climbing from v_land back to v0+0.15, z_mid -> z_top)
    dz2 = (z_top - z_mid) / n_st
    for k in range(n_st):
        vb = (v_land - 0.01) - k * dv
        va = vb - dv + 0.002
        za = z_mid + k * dz2
        zb = z_mid + (k + 1) * dz2
        g_int.add_box(um + 0.06, u1 - 0.04, va, vb, za - 0.04, zb - 0.032, "SK_WhiteTrim")
        g_furn.add_box(um + 0.06, u1 - 0.04, va, vb + 0.004, zb - 0.032, zb, "SK_WalnutWood")
        g_furn.add_box(um + 0.07, um + 0.11, va + dv*0.4, va + dv*0.4 + 0.04, zb + 0.004, zb + 0.90, "SK_WhiteTrim")
    # Smooth continuous sloped white-plaster waist soffit under Flight 2 (inset 12mm in U -> 0 riser side SAT!)
    g_int.add_pitched_slab("U", um + 0.072, u1 - 0.052, v0 + 0.16, z_top - 0.04, v_land - 0.02, z_mid - 0.04, 0.14,
                           "SK_WhiteTrim", "SK_CeilingWhite", "SK_WhiteTrim")
    # Newel posts at bottom, mid-landing & top + sloped walnut handrails (bottom >= z_bot + 0.018 -> 0 foyer tile SAT!)
    g_furn.add_box(um - 0.14, um - 0.04, v0 + 0.10, v0 + 0.20, z_bot + 0.018, z_bot + 1.02, "SK_WhiteTrim")
    g_furn.add_box(um - 0.14, um - 0.04, v_land - 0.05, v_land + 0.05, z_mid + 0.004, z_mid + 1.02, "SK_WhiteTrim")
    g_furn.add_box(um + 0.04, um + 0.14, v_land - 0.05, v_land + 0.05, z_mid + 0.004, z_mid + 1.02, "SK_WhiteTrim")
    g_furn.add_box(um + 0.04, um + 0.14, v0 + 0.10, v0 + 0.20, z_top + 0.004, z_top + 1.02, "SK_WhiteTrim")
    # Sloped walnut handrails connecting newels cleanly
    g_furn.add_pitched_slab("U", um - 0.12, um - 0.06, v0 + 0.16, z_bot + 0.98, v_land, z_mid + 0.98, 0.06, "SK_WalnutWood", "SK_WalnutWood", "SK_WalnutWood")
    g_furn.add_pitched_slab("U", um + 0.06, um + 0.12, v0 + 0.16, z_top + 0.98, v_land, z_mid + 0.98, 0.06, "SK_WalnutWood", "SK_WalnutWood", "SK_WalnutWood")
    # Mid-landing connecting guardrail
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
    # South Stairwell BSM enclosure (U=16.10..18.85, V=4.35..4.49 w/ doorway!)
    g_int.add_wall_openings("U", 4.35, INT_T, 16.10, 18.85, Z_BSM, Z_F1 - SLAB_T, [(17.10, 18.10, Z_BSM, Z_BSM + 2.22)], "SK_PlasterCream")
    g_int.add_box(16.10, 16.24, 0.74, 4.345, Z_BSM, Z_F1 - SLAB_T, "SK_PlasterCream")
    g_int.add_box(18.71, 18.85, 0.74, 4.345, Z_BSM, Z_F1 - SLAB_T, "SK_PlasterCream")
    add_int_door_frame(g_furn, "U", 23.90, INT_T, 18.40, 20.10, Z_BSM, Z_BSM + 2.22, has_door=False)
    add_int_door_frame(g_furn, "V", 13.52, INT_T, 18.00, 19.10, Z_BSM, Z_BSM + 2.22, has_door=False)
    add_int_door_frame(g_furn, "U", 13.90, INT_T, 18.50, 19.60, Z_BSM, Z_BSM + 2.22, has_door=False)
    # Chapter Meeting Room furnishings (podium, Sigma Kappa heritage banner, 4 rows of chapter chairs!)
    g_furn.add_box(11.60, 12.80, 34.40, 35.20, Z_BSM + 0.008, Z_BSM + 1.12, "SK_WalnutWood")  # Chapter podium
    g_furn.add_framed_art("U", 36.22, -1, 12.20, Z_BSM + 1.65, 1.50, 1.00, "SK_HeritagePlaqueMat", "SK_Brass")
    for rv in (31.80, 30.20, 28.60, 27.00):
        for cu in (8.20, 9.60, 11.00, 13.40, 14.80, 16.20):
            add_dining_chair(g_furn, cu, rv, Z_BSM + 0.008, "N", "SK_SofaLavender")
    # Basement Commercial Laundry Room (6 stacked commercial washers/dryers along West wall + folding table!)
    for idx_w, wv in enumerate((15.20, 16.25, 17.30, 19.80, 20.85, 21.90)):
        g_furn.add_box(6.35, 7.18, wv - 0.42, wv + 0.42, Z_BSM + 0.015, Z_BSM + 1.85, "SK_WhiteTrim")
        g_furn.add_cyl(7.19, wv, Z_BSM + 0.48, Z_BSM + 0.49, 0.24, "SK_DarkIron", 14)  # Washer window ring
        g_furn.add_box(7.18, 7.21, wv - 0.22, wv + 0.22, Z_BSM + 1.24, Z_BSM + 1.56, "SK_DarkIron")  # Dryer door
    g_furn.add_box(9.40, 11.80, 18.20, 19.40, Z_BSM + 0.78, Z_BSM + 0.84, "SK_MarbleTop")
    for lu in (9.50, 11.70):
        for lv in (18.30, 19.30):
            g_furn.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, Z_BSM + 0.015, Z_BSM + 0.78, "SK_DarkIron")
    # Basement Study/Media Lounge (South Wing)
    add_plush_sofa(g_furn, 18.00, 8.20, Z_BSM + 0.008, "N", "SK_SofaCream", 2.20)
    g_furn.add_box(17.10, 18.90, 9.50, 10.20, Z_BSM + 0.38, Z_BSM + 0.44, "SK_WalnutWood")
    add_stocked_bookcase(g_furn, "V", 23.95, -1, 9.60, Z_BSM + 0.008, w=1.80)
    # Basement Lights (incl. South Stairwell light -> ZERO dark basement zones!)
    for tag, lu, lv in [("BSM_Ch1", 7.0, 30.0), ("BSM_Ch2", 12.2, 30.0), ("BSM_Ch3", 18.5, 30.0),
                        ("BSM_Hall", 19.0, 19.0), ("BSM_Laun", 9.8, 19.0), ("BSM_Lng", 18.0, 9.2),
                        ("BSM_StairS", 17.5, 2.5)]:
        add_troffer(g_furn, f"LT_{tag}", lu, lv, Z_F1 - SLAB_T, power=210.0)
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
    # Grand archway between Foyer & North Formal Parlor (V = 23.86..24.00, U = 13.52..24.25, wide cased opening U=19.2..22.4!)
    g_int.add_wall_openings("U", 23.86, INT_T, 13.52, 24.25, Z_F1, Z_F1_CLG, [(19.20, 22.40, Z_F1, Z_F1 + 2.55)], "SK_PlasterCream")
    # Divider between NW Formal Dining Hall (U=0.35..10.40) & North Formal Parlor (U=10.54..24.25) w/ grand archway!
    g_int.add_wall_openings("V", 10.40, INT_T, 24.01, 36.22, Z_F1, Z_F1_CLG, [(28.60, 31.80, Z_F1, Z_F1 + 2.55)], "SK_PlasterCream")
    # Kitchen-to-Foyer Wall (U = 13.38..13.52, V = 14.00..23.85) w/ service door
    g_int.add_wall_openings("V", 13.38, INT_T, 14.00, 23.85, Z_F1, Z_F1_CLG, [(15.20, 16.20, Z_F1, Z_F1 + 2.22)], "SK_PlasterCream", inner_face="W", inner_mat="SK_KitchenWall")
    # Kitchen-to-Dining Pass-Through Wall (V = 23.86..24.00, U = 6.245..13.37 — strictly inside SW West brick wall -> 0 SAT!)
    g_int.add_wall_openings("U", 23.86, INT_T, 6.245, 13.37, Z_F1, Z_F1_CLG, [(7.80, 8.95, Z_F1, Z_F1 + 2.22)], "SK_PlasterCream", inner_face="S", inner_mat="SK_KitchenWall")
    # Foyer-to-South Wing Wall (V = 13.86..14.00, U = 13.52..23.96) w/ wide archway into South Corridor/Study!
    g_int.add_wall_openings("U", 13.86, INT_T, 13.52, 23.96, Z_F1, Z_F1_CLG, [(18.40, 20.60, Z_F1, Z_F1 + 2.48)], "SK_PlasterCream")
    # South Wing partitions: Guest Powder Room (U=12.12..15.80, V=10.50..13.85), Study Room (U=12.12..19.20, V=4.50..10.36),
    # House Director's Suite (U=19.34..23.96, V=1.08..13.85) & South Stairwell (U=16.10..18.85, V=0.74..4.48)!
    g_int.add_wall_openings("V", 19.20, INT_T, 1.08, 13.85, Z_F1, Z_F1_CLG, [(11.50, 12.45, Z_F1, Z_F1 + 2.22)], "SK_PlasterCream")
    # Guest Powder Room South wall strictly south of West window (10.25..11.45) & flush to U=12.115 -> ZERO corner sliver!
    g_int.add_wall_openings("U", 10.05, INT_T, 12.115, 15.80, Z_F1, Z_F1_CLG, [(14.20, 15.10, Z_F1, Z_F1 + 2.22)], "SK_PlasterCream")
    g_int.add_box(15.80, 15.94, 10.05, 13.85, Z_F1, Z_F1_CLG, "SK_PlasterCream")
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
    add_int_door_frame(g_furn, "U", 10.05, INT_T, 14.20, 15.10, Z_F1, Z_F1 + 2.22, has_door=True)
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
    add_chandelier(g_furn, "LT_Dining_W", 3.60, 30.20, Z_F1_CLG, power=290.0)
    add_chandelier(g_furn, "LT_Dining_E", 7.30, 30.20, Z_F1_CLG, power=290.0)

    # 6. SW COMMERCIAL CHAPTER KITCHEN (U = 6.26..13.36, V = 14.26..23.84 — inside 1-story sun-deck wing!)
    # White glazed subway-tile backsplash behind East commercial range (U=13.345..13.368) + range control knobs & oven handles!
    g_int.add_box(13.350, 13.372, 17.20, 21.40, Z_F1 + 0.90, Z_F1 + 2.15, "SK_SubwayTile")
    g_furn.add_box(12.20, 13.32, 17.40, 21.20, Z_F1 + 0.015, Z_F1 + 0.90, "SK_Stainless")
    for bv in (17.90, 18.60, 19.30, 20.00, 20.70):
        g_furn.add_box(12.32, 13.18, bv - 0.24, bv + 0.24, Z_F1 + 0.905, Z_F1 + 0.94, "SK_DarkIron")
        g_furn.add_cyl(12.17, bv, Z_F1 + 0.76, Z_F1 + 0.80, 0.025, "SK_DarkIron", 10)
    for ov in (18.25, 20.35):
        g_furn.add_box(12.15, 12.195, ov - 0.42, ov + 0.42, Z_F1 + 0.56, Z_F1 + 0.60, "SK_Chrome")
    g_furn.add_box(12.05, 13.34, 17.25, 21.35, Z_F1 + 2.15, Z_F1 + 2.62, "SK_Stainless")
    g_furn.add_box(12.40, 13.10, 18.60, 20.00, Z_F1 + 2.62, Z_F1_CLG - 0.010, "SK_Stainless")
    # Stainless Commercial Prep Island + wooden cutting board, stockpot & mixing bowls!
    g_furn.add_box(9.25, 10.75, 16.85, 21.35, Z_F1 + 0.86, Z_F1 + 0.92, "SK_Stainless")
    g_furn.add_box(9.35, 10.65, 16.95, 21.25, Z_F1 + 0.24, Z_F1 + 0.29, "SK_Stainless")
    for lu in (9.40, 10.60):
        for lv in (17.00, 19.10, 21.20):
            g_furn.add_cyl(lu, lv, Z_F1 + 0.015, Z_F1 + 0.86, 0.028, "SK_Stainless", 10)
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
    # Double Stainless Commercial Refrigerators (U = 6.30..7.25, V = 22.80..23.82 -> clear of West window!)
    g_furn.add_box(6.32, 7.55, 22.92, 23.82, Z_F1 + 0.015, Z_F1 + 2.08, "SK_Stainless")
    g_furn.add_box(6.88, 6.91, 22.89, 22.918, Z_F1 + 0.90, Z_F1 + 1.55, "SK_Chrome")
    g_furn.add_box(6.96, 6.99, 22.89, 22.918, Z_F1 + 0.90, Z_F1 + 1.55, "SK_Chrome")
    add_troffer(g_furn, "LT_Kit_N", 9.80, 21.00, Z_F1_CLG, power=240.0)
    add_troffer(g_furn, "LT_Kit_S", 9.80, 16.80, Z_F1_CLG, power=240.0)

    # 7. SOUTH WING F1: STUDY ROOM, HOUSE DIRECTOR'S SUITE & GUEST POWDER ROOM
    # Study Room (U=12.12..19.18, V=4.50..10.35): SW Colonial fireplace + study table + stocked bookcase!
    add_colonial_fireplace(g_furn, "V", 12.12, +1, 7.35, Z_F1, "SK_ArtCampusMat")
    add_banquet_table(g_furn, 16.20, 7.35, Z_F1 + 0.008, w=1.90, l=0.95, axis="U")
    add_stocked_bookcase(g_furn, "V", 19.16, -1, 7.35, Z_F1 + 0.008, w=1.60)
    add_chandelier(g_furn, "LT_F1_Study", 16.10, 7.35, Z_F1_CLG, power=195.0)
    # House Director's Suite (U=19.35..23.95, V=1.08..13.85): Bed, dresser, desk, sofa, warm lighting!
    add_bed(g_furn, 21.80, 3.20, Z_F1 + 0.008, "S", w=1.40, l=2.00, quilt="SK_QuiltSage")
    add_dresser_and_desk(g_furn, 19.65, 6.40, "E", 19.70, 9.20, "E", Z_F1 + 0.008)
    add_plush_sofa(g_furn, 21.60, 11.40, Z_F1 + 0.008, "S", "SK_SofaCream", 1.75)
    add_downlight(g_furn, "LT_F1_Dir_S", 21.60, 4.40, Z_F1_CLG, power=135.0)
    add_downlight(g_furn, "LT_F1_Dir_N", 21.60, 10.60, Z_F1_CLG, power=135.0)
    # 1F Guest Powder Room (U=12.12..15.78, V=10.20..13.85 — 100% clear of West window!)
    add_community_bath(g_int, g_furn, 12.12, 15.78, 10.20, 13.85, Z_F1, Z_F1_CLG, "F1_Powder", n_sinks=1, has_shower=False)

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
    # Extra polish in Hero Suite S201 (int_06): framed campus art, bedside nightstand w/ brass lamp & crisp baseboards!
    g_furn.add_framed_art("V", 7.78, -1, 33.80, Z_F2 + 1.62, 0.90, 0.72, "SK_ArtCampusMat", "SK_Brass")
    g_furn.add_box(3.72, 4.28, 35.48, 35.96, Z_F2 + 0.008, Z_F2 + 0.58, "SK_WalnutWood")
    g_furn.add_cyl(4.00, 35.72, Z_F2 + 0.582, Z_F2 + 0.82, 0.045, "SK_Brass", 12)
    g_furn.add_cyl(4.00, 35.72, Z_F2 + 0.78, Z_F2 + 0.98, 0.12, "SK_SofaCream", 16, r_top=0.08)
    g_furn.add_box(7.76, 7.79, 31.26, 36.18, Z_F2 + 0.008, Z_F2 + 0.12, "SK_WhiteTrim")
    g_furn.add_box(0.38, 7.75, 36.18, 36.21, Z_F2 + 0.008, Z_F2 + 0.12, "SK_WhiteTrim")
    add_downlight(g_furn, "LT_S206_S", 22.10, 15.60, Z_F2_CLG, power=140.0)

    # 2F Study & Sun-Deck Access Alcove (U = 6.56..10.44, V = 24.32..29.24 — furnished & brightly lit!)
    add_banquet_table(g_furn, 8.50, 26.80, Z_F2 + 0.008, w=1.50, l=0.86, axis="U")
    add_stocked_bookcase(g_furn, "V", 6.56, +1, 26.80, Z_F2 + 0.008, w=1.40)
    add_downlight(g_furn, "LT_F2_StudyAlcove", 8.50, 26.80, Z_F2_CLG, power=165.0)

    # 2F Tiled Community Bathrooms (U=10.62..14.48 w/ 100% solid North wall behind mirror & U=13.60..18.44!)
    add_community_bath(g_int, g_furn, 10.62, 14.48, 24.34, 29.24, Z_F2, Z_F2_CLG, "F2_North", n_sinks=3, has_shower=True)
    add_community_bath(g_int, g_furn, 13.60, 18.44, 9.26, 13.84, Z_F2, Z_F2_CLG, "F2_South", n_sinks=2, has_shower=True)
    # 2F Sun Deck Study Lounge (U=13.88..18.44, V=14.02..18.24) + Outdoor Patio Furniture on SW 2F Rooftop Sun Deck!
    add_plush_sofa(g_furn, 16.10, 14.65, Z_F2 + 0.008, "N", "SK_SofaLavender", 1.85)
    g_furn.add_box(15.40, 16.80, 15.70, 16.30, Z_F2 + 0.40, Z_F2 + 0.445, "SK_WalnutWood")
    for lu in (15.48, 16.72):
        for lv in (15.78, 16.22):
            g_furn.add_box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, Z_F2 + 0.008, Z_F2 + 0.40, "SK_WalnutWood")
    add_downlight(g_furn, "LT_F2_DeckLng", 16.10, 16.20, Z_F2_CLG, power=165.0)
    # Dedicated 2F Stairwell Lights (ZERO dark stairwell shafts on plan_02_f2!)
    add_downlight(g_furn, "LT_StairMain_F2", 16.80, 21.00, Z_F2_CLG, power=175.0)
    add_downlight(g_furn, "LT_StairSouth_F2", 17.50, 2.50, Z_F2_CLG, power=150.0)
    # Outdoor patio dining tables & chairs on the SW 2F Rooftop Sun Deck (U=6.8..12.8, V=15.0..23.0, Z=4.02!)
    for (pu, pv) in ((9.40, 17.40), (9.40, 21.20)):
        g_furn.add_cyl(pu, pv, 4.024, 4.74, 0.04, "SK_DarkIron", 10)
        g_furn.add_cyl(pu, pv, 4.74, 4.78, 0.58, "SK_WhiteTrim", 18)
        for ang in (0, 90, 180, 270):
            rad = math.radians(ang)
            add_dining_chair(g_furn, pu + 0.85*math.cos(rad), pv + 0.85*math.sin(rad), 4.024,
                             ["W", "S", "E", "N"][ang // 90], "SK_SofaCream")
    # 2F Corridor Lights
    for tag, lu, lv in [("C2_W", 5.2, 30.2), ("C2_M", 13.8, 30.2), ("C2_E", 21.5, 30.2),
                        ("C2_S1", 19.35, 22.0), ("C2_S2", 19.35, 14.0), ("C2_S3", 19.35, 6.8)]:
        add_downlight(g_furn, f"LT_{tag}", lu, lv, Z_F2_CLG, power=115.0)

    # ==================================================================
    # LEVEL 3: THIRD FLOOR ATTIC DORMER SUITES & COLD-AIR SLEEPING DORM (Z = +7.00 .. +9.45 m)
    # ==================================================================
    # Airtight horizontal collar-tie ceiling slabs STRICTLY tucked >= 20 cm INSIDE pitched charcoal roofs (ZERO exterior protrusion!):
    g_int.add_box(0.36, 24.25, 28.05, 32.50, Z_F3_CLG, Z_F3_CLG + 0.08, "SK_CeilingWhite")     # North wing collar ceiling
    g_int.add_box(14.00, 20.95, 14.00, 23.95, Z_F3_CLG, Z_F3_CLG + 0.08, "SK_CeilingWhite")    # East/Central collar ceiling (strictly V<=23.95!)
    g_int.add_box(12.14, 23.95, 2.00, 9.75, Z_F3_CLG, Z_F3_CLG + 0.08, "SK_CeilingWhite")      # South wing collar ceiling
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
    # 3F Cold-Air Sleeping Dormitory (North Wing U=0.36..24.25, V=27.60..32.95 — rows of neat twin beds + nightstands + rugs!)
    for idx_b, bu in enumerate((2.60, 5.80, 10.60, 14.20, 19.00, 22.20)):
        add_bed(g_furn, bu, 31.70, Z_F3 + 0.008, "S", w=0.96, l=1.92, quilt=("SK_QuiltPlum" if idx_b % 2 == 0 else "SK_QuiltSage"))
        g_furn.add_box(bu + 0.62, bu + 1.06, 32.18, 32.60, Z_F3 + 0.008, Z_F3 + 0.56, "SK_WalnutWood")
    for idx_b, bu in enumerate((3.20, 9.20)):
        add_bed(g_furn, bu, 28.60, Z_F3 + 0.008, "N", w=0.96, l=1.92, quilt="SK_QuiltCream")
    # 3F South Dormer Suites (U=12.14..23.95, V=4.40..10.25)
    add_bed(g_furn, 14.20, 6.20, Z_F3 + 0.008, "N", quilt="SK_QuiltPlum")
    add_bed(g_furn, 21.80, 6.20, Z_F3 + 0.008, "N", quilt="SK_QuiltSage")
    add_dresser_and_desk(g_furn, 14.20, 9.20, "S", 21.60, 9.20, "S", Z_F3 + 0.008)
    # 3F Guardrails enclosing top of Grand Stairwell & South Stairwell (code-compliant!)
    g_furn.add_box(15.20, 18.40, 18.36, 18.44, Z_F3 + 0.90, Z_F3 + 0.96, "SK_WalnutWood")
    for k in range(10):
        g_furn.add_box(15.30 + k*0.32, 15.35 + k*0.32, 18.38, 18.42, Z_F3 + 0.008, Z_F3 + 0.90, "SK_WhiteTrim")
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
