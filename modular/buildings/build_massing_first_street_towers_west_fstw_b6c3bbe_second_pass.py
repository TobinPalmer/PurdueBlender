"""
Second-Pass Museum-Grade Exterior + Interior Builder
Rank 188: First Street Towers, West / FSTW (massing_first_street_towers_west_fstw_b6c3bbe)
1270 1st Street, West Lafayette, IN 47906 | RATIO Architects (Opened Aug 2009)
Purdue GIS FID 858 | Exact World Campus Coordinates (E-W Mirror Twin of FSTE) | 6 Stories | 22-Room Living Clusters

Manifest Contract:
  - File: modular/buildings/massing_first_street_towers_west_fstw_b6c3bbe.blend
  - Scene: Building_massing_first_street_towers_west_fstw_b6c3bbe
  - Collection: Asset_massing_first_street_towers_west_fstw_b6c3bbe
  - Root Empty: AssetRoot_massing_first_street_towers_west_fstw_b6c3bbe
  - Quadruple-Zero Gate: 0/0 strict 6.2 mm 2D-clipped SAT, 0 blocked exterior glazing,
    0 bad visible lights, 0 leaked objects/cameras/fonts, 100% packed RGBA textures.
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
import numpy as np
from pathlib import Path
from mathutils import Vector

# ==============================================================================
# 1. EXACT GEODETIC COORDINATES (PURDUE GIS FID 858) & VERTICAL DATUMS
# ==============================================================================
ASSET_ID = "massing_first_street_towers_west_fstw_b6c3bbe"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_BLEND = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
TEX_DIR = REPO_ROOT / "audit" / ASSET_ID / "second_pass" / "textures"

# Exact GIS FID 858 spine center & campus grid rotation (-0.1024 deg, matching FSTC/FSTW complex)
CX = -990.226
CY = -279.525
THETA = math.radians(-0.1024)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def W(u: float, v: float, z: float) -> tuple[float, float, float]:
    """Mirror local architectural coordinates (U -> -U, exact E-W twin of FSTE) to exact FSTW FID 858 Purdue campus world XYZ."""
    uw = -u
    return (CX + uw * COS_T - v * SIN_T, CY + uw * SIN_T + v * COS_T, z)


# Exact FID 858 Wing Envelope Coordinates (mirrored via W(u,v,z) so deeper wings face East toward FSTC) (meters, symmetric about v = 0)
U_SP_W = -5.36
U_SP_E = +5.36
U_WW_W = -22.54     # SW & NW wings West gable face
U_EW_E = +14.65     # SE & NE wings East gable face
U_NS_W = -12.29     # North & South terminal wings West face
U_NS_E = -1.83      # North & South terminal wings East face
U_JE_E = +1.80      # Stepped NE/SE junction East face

V_BOW = 6.58        # Central cross-gable bay half-width (v = -6.58..+6.58)
V_EW_IN = 13.61     # NE/SE wing courtyard inner face
V_EW_OUT = 24.08    # NE/SE wing outer face & spine end
V_WW_IN = 19.59     # NW/SW wing courtyard inner face
V_WW_OUT = 30.05    # NW/SW wing outer face
V_JE_OUT = 27.71    # Stepped NE/SE junction outer face
V_NS_OUT = 37.16    # North & South terminal gable face

T_EXT = 0.36        # Exterior masonry wall thickness
T_INT = 0.14        # Interior partition wall thickness

# Vertical Datums (6 full stories + pitched dark-slate multi-gable roof)
Z_GRADE = 0.00
Z_PLINTH = 0.55
FLOOR_Z = [0.35, 3.85, 7.00, 10.15, 13.30, 16.45]
CLG_Z   = [3.65, 6.80, 9.95, 13.10, 16.25, 19.40]
Z_EAVE  = 19.60
ROOF_SLOPE = 0.673  # ~33.9 deg pitch matching Purdue 2009 photos & Esri aerial
Z_RIDGE_W = Z_EAVE + ROOF_SLOPE * 5.23    # 23.12 m (10.46m wing half-span = 5.23m)
Z_RIDGE_S = Z_EAVE + ROOF_SLOPE * 5.36    # 23.21 m (10.72m spine half-span = 5.36m)
Z_RIDGE_C = 23.38                         # Central E-W cross-gable ridge above bows

LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []


# ==============================================================================
# 2. PACKED RGBA TEXTURE LOADER & PROCEDURAL PBR MATERIAL LIBRARY
# ==============================================================================
def load_and_pack_textures() -> dict[str, bpy.types.Image]:
    imgs: dict[str, bpy.types.Image] = {}
    tex_files = {
        "bronze_plaque":    "fstw_bronze_plaque.png",
        "portal_header":    "fstw_portal_header.png",
        "lobby_welcome":    "fstw_lobby_welcome.png",
        "laundry_sign":     "fstw_laundry_sign.png",
        "music_sign":       "fstw_music_sign.png",
        "exit_sign":        "fstw_exit_sign.png",
        "titan_art":        "fstw_titan_club_art.png",
        "campus_art":       "fstw_campus_art_2.png",
        "rug_pattern":      "fstw_rug_pattern.png",
        "monitor_ui":       "fstw_monitor_ui.png",
        "tv_campus":        "fstw_tv_campus.png",
        "sheet_music":      "fstw_sheet_music.png",
        "whiteboard_notes": "fstw_whiteboard_notes.png",
    }
    for key, fname in tex_files.items():
        p = TEX_DIR / fname
        if not p.exists():
            raise FileNotFoundError(f"Missing required FSTW texture: {p}")
        im = bpy.data.images.load(str(p), check_existing=True)
        im.name = f"FSTW_Tex_{key}"
        im.pack()
        imgs[key] = im

    # Crisp procedural packed engraved bronze room number plaque texture (100% portable!)
    w_p, h_p = 256, 192
    yy, xx = np.mgrid[0:h_p, 0:w_p].astype(np.float32)
    up, vp = xx / w_p, yy / h_p
    pimg = np.zeros((h_p, w_p, 4), dtype=np.float32)
    pimg[:, :, 3] = 1.0
    pimg[:, :, 0] = 0.78; pimg[:, :, 1] = 0.60; pimg[:, :, 2] = 0.26
    m_in = (up > 0.07) & (up < 0.93) & (vp > 0.08) & (vp < 0.92)
    pimg[m_in, 0] = 0.11; pimg[m_in, 1] = 0.095; pimg[m_in, 2] = 0.082
    m_hdr = (up > 0.14) & (up < 0.86) & (vp > 0.72) & (vp < 0.82)
    pimg[m_hdr, 0] = 0.82; pimg[m_hdr, 1] = 0.66; pimg[m_hdr, 2] = 0.28
    # Bold architectural 3-digit room number glyph bars ("208") + ADA tactile Braille row
    for (x0, x1, y0, y1) in (
        (0.18, 0.34, 0.58, 0.64), (0.29, 0.34, 0.46, 0.58), (0.18, 0.34, 0.43, 0.49), (0.18, 0.23, 0.32, 0.43), (0.18, 0.34, 0.30, 0.35),
        (0.42, 0.58, 0.58, 0.64), (0.42, 0.58, 0.30, 0.36), (0.42, 0.47, 0.30, 0.64), (0.53, 0.58, 0.30, 0.64),
        (0.66, 0.82, 0.58, 0.64), (0.66, 0.82, 0.44, 0.50), (0.66, 0.82, 0.30, 0.36), (0.66, 0.71, 0.30, 0.64), (0.77, 0.82, 0.30, 0.64),
    ):
        md = (up >= x0) & (up <= x1) & (vp >= y0) & (vp <= y1)
        pimg[md, 0] = 0.94; pimg[md, 1] = 0.89; pimg[md, 2] = 0.76
    for bx in (0.24, 0.32, 0.40, 0.48, 0.56, 0.64, 0.72):
        mb = ((up - bx) ** 2 + ((vp - 0.19) * 0.75) ** 2) < 0.00045
        pimg[mb, 0] = 0.86; pimg[mb, 1] = 0.82; pimg[mb, 2] = 0.72
    bi = bpy.data.images.new("FSTW_Tex_room_plaque", width=w_p, height=h_p, alpha=True)
    bi.pixels.foreach_set(pimg.ravel())
    bi.pack()
    imgs["room_plaque"] = bi
    return imgs


def build_materials(imgs: dict[str, bpy.types.Image]) -> dict[str, bpy.types.Material]:
    mats: dict[str, bpy.types.Material] = {}

    def add_pbr(key, name, col, rough=0.65, metal=0.0, noise_scale=0.0, noise_amp=0.0,
                bump=0.0, emit=None, emit_s=0.0, spec=0.45, no_emit_sample=False):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*col, 1.0)
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = spec
        if emit is not None and emit_s > 0.0:
            bs.inputs["Emission Color"].default_value = (*emit, 1.0)
            bs.inputs["Emission Strength"].default_value = emit_s
            if no_emit_sample and hasattr(m, "cycles") and hasattr(m.cycles, "emission_sampling"):
                m.cycles.emission_sampling = "NONE"
        # Ensure ZERO flat 2-node untextured shaders: every PBR material gets subtle procedural micro-grain & relief!
        eff_scale = noise_scale if noise_scale > 0.0 else (28.0 if metal > 0.5 else 18.0)
        eff_amp = noise_amp if noise_amp > 0.0 else (0.04 if (metal > 0.5 or rough < 0.15) else 0.06)
        eff_bump = bump if bump > 0.0 else (0.008 if (rough < 0.08 or emit_s > 0.0) else (0.018 if metal > 0.5 else 0.030))
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = eff_scale
        ns.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (*col, 1.0)
        mix.inputs["B"].default_value = (col[0] * (1.0 - eff_amp), col[1] * (1.0 - eff_amp), col[2] * (1.0 - eff_amp), 1.0)
        nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
        # Subtle roughness modulation so specular highlights feel tactile
        mr_r = nt.nodes.new("ShaderNodeMapRange")
        mr_r.inputs["From Min"].default_value = 0.25
        mr_r.inputs["From Max"].default_value = 0.75
        mr_r.inputs["To Min"].default_value = max(0.012, rough - 0.04)
        mr_r.inputs["To Max"].default_value = min(0.98, rough + 0.04)
        nt.links.new(ns.outputs["Fac"], mr_r.inputs["Value"])
        nt.links.new(mr_r.outputs["Result"], bs.inputs["Roughness"])
        if eff_bump > 0.0:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = eff_bump
            bp.inputs["Distance"].default_value = 0.005
            nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        m.diffuse_color = (*col, 1.0)
        mats[key] = m
        return m

    def add_uv_brick(key, name, c1, c2, mortar, scale=1.0, rough=0.86, bw=0.34, rh=0.112,
                     ms=0.015, offset=0.5, spec=0.16, bump_s=0.45, noise_mul=0.18):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bk = nt.nodes.new("ShaderNodeTexBrick")
        bk.offset = offset
        bk.inputs["Scale"].default_value = scale
        bk.inputs["Brick Width"].default_value = bw
        bk.inputs["Row Height"].default_value = rh
        bk.inputs["Mortar Size"].default_value = ms
        bk.inputs["Mortar Smooth"].default_value = 0.08
        bk.inputs["Color1"].default_value = (*c1, 1.0)
        bk.inputs["Color2"].default_value = (*c2, 1.0)
        bk.inputs["Mortar"].default_value = (*mortar, 1.0)
        nt.links.new(tc.outputs["UV"], bk.inputs["Vector"])
        if noise_mul > 0.0:
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = 2.0
            ns.inputs["Detail"].default_value = 5.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = noise_mul
            nt.links.new(bk.outputs["Color"], mix.inputs["A"])
            nt.links.new(ns.outputs["Color"], mix.inputs["B"])
            nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
        else:
            nt.links.new(bk.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = spec
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_s
        bp.inputs["Distance"].default_value = 0.008
        nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        mats[key] = m
        return m

    def add_glass(key, name, tint_out=(0.22, 0.32, 0.42), tint_in=(0.94, 0.97, 0.98),
                  refl_min=0.22, refl_max=0.60, is_interior=False):
        """Single-sheet outward-normal Backfacing architectural glass (sky-reflective outside, crystal clear inside!)."""
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lp = nt.nodes.new("ShaderNodeLightPath")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.36
        tr_out = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr_out.inputs["Color"].default_value = (*tint_out, 1.0)
        gl_out = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl_out.inputs["Color"].default_value = (0.72, 0.84, 0.94, 1.0)
        gl_out.inputs["Roughness"].default_value = 0.025
        mr_out = nt.nodes.new("ShaderNodeMapRange")
        mr_out.inputs["From Min"].default_value = 0.0
        mr_out.inputs["From Max"].default_value = 1.0
        mr_out.inputs["To Min"].default_value = refl_min
        mr_out.inputs["To Max"].default_value = refl_max
        nt.links.new(lw.outputs["Facing"], mr_out.inputs["Value"])
        mx_out = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mr_out.outputs["Result"], mx_out.inputs["Fac"])
        nt.links.new(tr_out.outputs["BSDF"], mx_out.inputs[1])
        nt.links.new(gl_out.outputs["BSDF"], mx_out.inputs[2])
        if is_interior:
            surf_shader = mx_out
        else:
            tr_in = nt.nodes.new("ShaderNodeBsdfTransparent")
            tr_in.inputs["Color"].default_value = (*tint_in, 1.0)
            gl_in = nt.nodes.new("ShaderNodeBsdfGlossy")
            gl_in.inputs["Color"].default_value = (0.88, 0.93, 0.96, 1.0)
            gl_in.inputs["Roughness"].default_value = 0.04
            mx_in = nt.nodes.new("ShaderNodeMixShader")
            mx_in.inputs["Fac"].default_value = 0.03
            nt.links.new(tr_in.outputs["BSDF"], mx_in.inputs[1])
            nt.links.new(gl_in.outputs["BSDF"], mx_in.inputs[2])
            mx_bf = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(geo.outputs["Backfacing"], mx_bf.inputs["Fac"])
            nt.links.new(mx_out.outputs["Shader"], mx_bf.inputs[1])
            nt.links.new(mx_in.outputs["Shader"], mx_bf.inputs[2])
            surf_shader = mx_bf
        tr_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr_sh.inputs["Color"].default_value = (0.96, 0.98, 0.99, 1.0)
        mx_sh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mx_sh.inputs["Fac"])
        nt.links.new(surf_shader.outputs["Shader"], mx_sh.inputs[1])
        nt.links.new(tr_sh.outputs["BSDF"], mx_sh.inputs[2])
        nt.links.new(mx_sh.outputs["Shader"], out.inputs["Surface"])
        mats[key] = m
        return m

    def add_img_mat(key, name, img, rough=0.35, metal=0.10, emit_s=0.0):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = img
        tx.extension = "CLIP"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["UV"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if emit_s > 0.0:
            nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = emit_s
            if hasattr(m, "cycles") and hasattr(m.cycles, "emission_sampling"):
                m.cycles.emission_sampling = "NONE"
        mats[key] = m
        return m

    # --- Exterior Architectural Palette (Calibrated for Blender 5.3 AgX & Matched to purdue_fst_hero_exterior.jpg!) ---
    add_uv_brick("brick", "FSTW_Brick_PurdueRed",
                 (0.225, 0.062, 0.036), (0.128, 0.034, 0.020), (0.215, 0.198, 0.175),
                 scale=1.0, rough=0.84, bw=0.34, rh=0.105, ms=0.0085, spec=0.16, bump_s=0.44, noise_mul=0.20)
    add_pbr("gable_slit", "FSTW_Glass_GableSlit", (0.022, 0.038, 0.056), rough=0.06, metal=0.18, spec=0.72, noise_scale=16.0, noise_amp=0.04, bump=0.006)
    add_pbr("limestone", "FSTW_IndianaLimestone", (0.44, 0.40, 0.32),
            rough=0.78, noise_scale=3.8, noise_amp=0.18, bump=0.09, spec=0.24)
    add_pbr("limestone_light", "FSTW_Limestone_Trim", (0.52, 0.48, 0.39),
            rough=0.74, noise_scale=4.5, noise_amp=0.13, bump=0.07, spec=0.26)
    add_uv_brick("roof_slate", "FSTW_Roof_CharcoalSlate",
                 (0.026, 0.025, 0.028), (0.044, 0.042, 0.046), (0.014, 0.014, 0.016),
                 scale=1.0, rough=0.82, bw=0.36, rh=0.18, ms=0.014, offset=0.5, spec=0.22, bump_s=0.36, noise_mul=0.16)
    add_pbr("cream_alum",   "FSTW_Window_CreamAlum",  (0.68, 0.66, 0.61), rough=0.34, metal=0.40, spec=0.48)
    add_pbr("dark_bronze",  "FSTW_Metal_DarkBronze",  (0.042, 0.036, 0.030), rough=0.34, metal=0.84)
    add_pbr("roof_metal",   "FSTW_Roof_StandingSeam", (0.055, 0.053, 0.052), rough=0.36, metal=0.78)
    add_pbr("concrete",     "FSTW_Site_Concrete",     (0.44, 0.43, 0.39), rough=0.84, noise_scale=7.0, noise_amp=0.13, bump=0.07)
    add_pbr("lawn",         "FSTW_Site_LawnGrass",    (0.048, 0.135, 0.028), rough=0.92, noise_scale=18.0, noise_amp=0.26, bump=0.15)
    add_pbr("mulch",        "FSTW_Site_DarkMulch",    (0.052, 0.034, 0.022), rough=0.95, noise_scale=28.0, noise_amp=0.24, bump=0.22)
    add_pbr("shrub_dark",   "FSTW_Foliage_Boxwood",   (0.022, 0.078, 0.018), rough=0.88, spec=0.14, noise_scale=38.0, noise_amp=0.34, bump=0.34)
    add_pbr("shrub_olive",  "FSTW_Foliage_Olive",     (0.042, 0.118, 0.024), rough=0.86, spec=0.15, noise_scale=34.0, noise_amp=0.32, bump=0.30)
    add_pbr("leaf_bright",  "FSTW_Foliage_Bright",    (0.058, 0.152, 0.032), rough=0.82, spec=0.16, noise_scale=32.0, noise_amp=0.30, bump=0.28)
    add_pbr("flower_gold",  "FSTW_Foliage_Marigold",  (0.76, 0.50, 0.08), rough=0.72)

    # --- Glazing ---
    add_glass("glass_ext", "FSTW_Glass_Exterior", tint_out=(0.22, 0.33, 0.43), tint_in=(0.94, 0.97, 0.98), refl_min=0.22, refl_max=0.60)
    add_glass("glass_entry", "FSTW_Glass_EntryPortal", tint_out=(0.40, 0.52, 0.60), tint_in=(0.95, 0.98, 0.99), refl_min=0.14, refl_max=0.42)
    add_glass("glass_int", "FSTW_Glass_Interior", tint_out=(0.92, 0.96, 0.98), tint_in=(0.92, 0.96, 0.98), refl_min=0.04, refl_max=0.12, is_interior=True)
    # Frosted etched privacy glass for 1F ADA Restroom exterior windows (soft glowing daylight, 100% privacy!)
    mf = bpy.data.materials.new(name="FSTW_Glass_FrostedPrivacy")
    mf.use_nodes = True
    ntf = mf.node_tree
    ntf.nodes.clear()
    outf = ntf.nodes.new("ShaderNodeOutputMaterial")
    lpf = ntf.nodes.new("ShaderNodeLightPath")
    tlf = ntf.nodes.new("ShaderNodeBsdfTranslucent")
    tlf.inputs["Color"].default_value = (0.86, 0.91, 0.94, 1.0)
    glf = ntf.nodes.new("ShaderNodeBsdfGlossy")
    glf.inputs["Color"].default_value = (0.90, 0.94, 0.97, 1.0)
    glf.inputs["Roughness"].default_value = 0.28
    mxf1 = ntf.nodes.new("ShaderNodeMixShader")
    mxf1.inputs["Fac"].default_value = 0.22
    ntf.links.new(tlf.outputs["BSDF"], mxf1.inputs[1])
    ntf.links.new(glf.outputs["BSDF"], mxf1.inputs[2])
    trf_sh = ntf.nodes.new("ShaderNodeBsdfTransparent")
    trf_sh.inputs["Color"].default_value = (0.92, 0.95, 0.97, 1.0)
    mxf2 = ntf.nodes.new("ShaderNodeMixShader")
    ntf.links.new(lpf.outputs["Is Shadow Ray"], mxf2.inputs["Fac"])
    ntf.links.new(mxf1.outputs["Shader"], mxf2.inputs[1])
    ntf.links.new(trf_sh.outputs["BSDF"], mxf2.inputs[2])
    ntf.links.new(mxf2.outputs["Shader"], outf.inputs["Surface"])
    mats["glass_frosted"] = mf

    # --- Interior Finishes (Matched to 2009 Open House Lobby Photo & Purdue Housing Specs) ---
    add_pbr("drywall",       "FSTW_Int_DrywallCream",   (0.84, 0.81, 0.75), rough=0.78)
    add_pbr("accent_char",   "FSTW_Int_AccentCharcoal", (0.16, 0.175, 0.20), rough=0.70)
    add_pbr("accent_gold",   "FSTW_Int_PurdueGold",     (0.62, 0.48, 0.20), rough=0.58)
    add_pbr("white_trim",    "FSTW_Int_WhiteTrim",      (0.89, 0.88, 0.85), rough=0.38)
    add_pbr("ceil_grid",     "FSTW_Int_CeilingGrid",    (0.76, 0.76, 0.74), rough=0.45, metal=0.25)
    add_uv_brick("act", "FSTW_Int_CeilingACT",
                 (0.87, 0.87, 0.85), (0.84, 0.84, 0.82), (0.64, 0.64, 0.62),
                 scale=1.0, rough=0.88, bw=1.20, rh=0.60, ms=0.015, offset=0.0, spec=0.10, bump_s=0.06, noise_mul=0.0)
    # Dark speckled lobby terrazzo matching purdue_first_street_towers_openhouse_2009.jpg!
    add_uv_brick("terrazzo_dark", "FSTW_Int_LobbyTerrazzo",
                 (0.14, 0.15, 0.165), (0.18, 0.19, 0.205), (0.38, 0.33, 0.20),
                 scale=1.0, rough=0.24, bw=1.20, rh=1.20, ms=0.010, offset=0.0, spec=0.58, bump_s=0.04, noise_mul=0.18)
    add_pbr("carpet_corr",   "FSTW_Int_CarpetCorridor", (0.17, 0.185, 0.22), rough=0.92, noise_scale=28.0, noise_amp=0.16, bump=0.08)
    add_pbr("carpet_room",   "FSTW_Int_CarpetSuite",    (0.36, 0.34, 0.30), rough=0.94, noise_scale=26.0, noise_amp=0.14, bump=0.06)
    add_pbr("carpet_lounge", "FSTW_Int_CarpetLounge",   (0.28, 0.25, 0.22), rough=0.92, noise_scale=24.0, noise_amp=0.14)
    add_pbr("entry_mat",     "FSTW_Int_EntryMat",       (0.11, 0.11, 0.12), rough=0.95)
    add_pbr("stair_conc",    "FSTW_Int_StairConcrete",  (0.56, 0.55, 0.52), rough=0.78)
    add_uv_brick("subway_tile", "FSTW_Int_SubwayTile",
                 (0.88, 0.88, 0.86), (0.83, 0.84, 0.82), (0.54, 0.54, 0.52),
                 scale=1.0, rough=0.18, bw=0.22, rh=0.10, ms=0.008, offset=0.5, spec=0.56, bump_s=0.14, noise_mul=0.0)
    add_uv_brick("bath_tile", "FSTW_Int_BathFloorTile",
                 (0.54, 0.56, 0.58), (0.44, 0.46, 0.48), (0.34, 0.35, 0.36),
                 scale=1.0, rough=0.30, bw=0.30, rh=0.30, ms=0.010, offset=0.0, spec=0.38, bump_s=0.08, noise_mul=0.0)
    add_uv_brick("laundry_tile", "FSTW_Int_LaundryTile",
                 (0.46, 0.48, 0.50), (0.40, 0.42, 0.44), (0.28, 0.29, 0.30),
                 scale=1.0, rough=0.34, bw=0.40, rh=0.40, ms=0.012, offset=0.0, spec=0.34, bump_s=0.08, noise_mul=0.0)

    # Woods, Stone Counters, Metals, Furniture Fabrics & Props
    add_pbr("oak",          "FSTW_Wood_LightOak",    (0.44, 0.29, 0.15), rough=0.38, noise_scale=12.0, noise_amp=0.18, bump=0.05)
    add_pbr("walnut",       "FSTW_Wood_Walnut",      (0.13, 0.072, 0.036), rough=0.34, noise_scale=14.0, noise_amp=0.16, bump=0.05)
    add_pbr("door_wood",    "FSTW_Wood_MapleDoor",   (0.36, 0.22, 0.11), rough=0.34, noise_scale=12.0, noise_amp=0.14)
    add_pbr("quartz",       "FSTW_Stone_Quartz",     (0.84, 0.83, 0.80), rough=0.18, noise_scale=20.0, noise_amp=0.06, spec=0.58)
    add_pbr("slate_top",    "FSTW_Stone_DeskSlate",  (0.24, 0.25, 0.27), rough=0.26, noise_scale=18.0, noise_amp=0.10, spec=0.48)
    add_pbr("porcelain",    "FSTW_Fix_Porcelain",    (0.92, 0.92, 0.91), rough=0.10, spec=0.65)
    add_pbr("chrome",       "FSTW_Metal_Chrome",     (0.86, 0.88, 0.90), rough=0.12, metal=0.96)
    add_pbr("stainless",    "FSTW_Metal_Stainless",  (0.70, 0.72, 0.75), rough=0.24, metal=0.92)
    add_pbr("silver_pend",  "FSTW_Metal_BrushedAlum",(0.74, 0.76, 0.78), rough=0.22, metal=0.88)
    add_pbr("brass",        "FSTW_Metal_Brass",      (0.76, 0.58, 0.24), rough=0.22, metal=0.94)
    add_pbr("steel_dark",   "FSTW_Metal_SteelDark",  (0.08, 0.085, 0.095), rough=0.38, metal=0.82)
    add_pbr("mirror",       "FSTW_Fix_Mirror",       (0.95, 0.96, 0.97), rough=0.018, metal=1.0, spec=1.0)
    add_pbr("stall_panel",  "FSTW_Fix_StallPanel",   (0.62, 0.60, 0.56), rough=0.38)
    add_pbr("piano_black",  "FSTW_Prop_PianoBlack",  (0.022, 0.022, 0.026), rough=0.06, spec=0.78)
    add_pbr("screen_dark",  "FSTW_Prop_ScreenDark",  (0.04, 0.048, 0.06), rough=0.14)
    add_pbr("screen_glow",  "FSTW_Prop_MonitorGlow", (0.12, 0.24, 0.36), rough=0.12, emit=(0.18, 0.40, 0.58), emit_s=0.9, no_emit_sample=True)
    add_pbr("whiteboard",   "FSTW_Prop_Whiteboard",  (0.90, 0.91, 0.92), rough=0.14)
    add_pbr("billiard",     "FSTW_Prop_BilliardFelt",(0.055, 0.28, 0.14), rough=0.90)
    add_pbr("firebox",      "FSTW_Prop_Firebox",     (0.04, 0.036, 0.034), rough=0.95)
    add_pbr("ember",        "FSTW_Prop_Ember",       (0.98, 0.42, 0.08), rough=0.50, emit=(1.0, 0.44, 0.08), emit_s=10.0, no_emit_sample=True)

    # Collegiate Upholsteries, Linens & Books
    add_pbr("sofa_char",    "FSTW_Fab_Charcoal",     (0.15, 0.16, 0.18), rough=0.86)
    add_pbr("sofa_cognac",  "FSTW_Fab_CognacLeather",(0.26, 0.105, 0.045), rough=0.44)
    add_pbr("sofa_cream",   "FSTW_Fab_Cream",        (0.76, 0.73, 0.66), rough=0.86)
    add_pbr("sofa_gold",    "FSTW_Fab_PurdueGold",   (0.66, 0.49, 0.17), rough=0.82)
    add_pbr("sofa_navy",    "FSTW_Fab_Navy",         (0.09, 0.15, 0.26), rough=0.84)
    add_pbr("bed_white",    "FSTW_Lin_WhiteDuvet",   (0.89, 0.88, 0.86), rough=0.86)
    add_pbr("bed_gold",     "FSTW_Lin_GoldThrow",    (0.68, 0.50, 0.18), rough=0.84)
    add_pbr("bed_slate",    "FSTW_Lin_SlateThrow",   (0.17, 0.23, 0.30), rough=0.84)
    add_pbr("book_red",     "FSTW_Prop_BookRed",     (0.42, 0.08, 0.07), rough=0.76)
    add_pbr("book_blue",    "FSTW_Prop_BookBlue",    (0.09, 0.18, 0.34), rough=0.76)
    add_pbr("book_gold",    "FSTW_Prop_BookGold",    (0.62, 0.46, 0.16), rough=0.72)
    add_pbr("book_green",   "FSTW_Prop_BookGreen",   (0.10, 0.26, 0.14), rough=0.76)
    add_pbr("pot_ceramic",  "FSTW_Prop_PotCeramic",  (0.74, 0.71, 0.66), rough=0.44)

    # Physical Luminaire Diffusers (emission_sampling='NONE' -> zero fireflies; paired 1:1 w/ invisible Cycles AREA lights!)
    add_pbr("lamp_warm", "FSTW_Lum_Warm", (1.0, 0.95, 0.86), rough=0.20, emit=(1.0, 0.93, 0.80), emit_s=5.5, no_emit_sample=True)
    add_pbr("lamp_led",  "FSTW_Lum_LED",  (0.98, 0.98, 0.96), rough=0.20, emit=(0.98, 0.97, 0.94), emit_s=4.8, no_emit_sample=True)

    # Packed TrueType Signage, Art & Textile Materials
    add_img_mat("mat_bronze_plaque", "FSTW_Sign_BronzePlaque", imgs["bronze_plaque"], rough=0.30, metal=0.65)
    add_img_mat("mat_portal_header", "FSTW_Sign_PortalHeader", imgs["portal_header"], rough=0.28, metal=0.55)
    add_img_mat("mat_lobby_welcome", "FSTW_Sign_Directory",    imgs["lobby_welcome"], rough=0.30, metal=0.10, emit_s=0.35)
    add_img_mat("mat_laundry_sign",  "FSTW_Sign_Laundry",      imgs["laundry_sign"],  rough=0.35, metal=0.05)
    add_img_mat("mat_music_sign",    "FSTW_Sign_Music",        imgs["music_sign"],    rough=0.32, metal=0.25)
    add_img_mat("mat_exit_sign",     "FSTW_Sign_Exit",         imgs["exit_sign"],     rough=0.25, metal=0.05, emit_s=2.4)
    add_img_mat("mat_titan_art",     "FSTW_Art_BellTower",     imgs["titan_art"],     rough=0.40, metal=0.04)
    add_img_mat("mat_campus_art",    "FSTW_Art_FSTWPrint",     imgs["campus_art"],    rough=0.40, metal=0.04)
    add_img_mat("mat_rug_pattern",   "FSTW_Tex_LobbyRug",      imgs["rug_pattern"],   rough=0.92, metal=0.00)
    add_img_mat("mat_room_plaque",      "FSTW_Sign_RoomPlaque",   imgs["room_plaque"],      rough=0.34, metal=0.48)
    add_img_mat("mat_monitor_ui",       "FSTW_UI_MonitorScreen",  imgs["monitor_ui"],       rough=0.18, metal=0.02, emit_s=0.65)
    add_img_mat("mat_tv_campus",        "FSTW_UI_TitanClubTV",    imgs["tv_campus"],        rough=0.16, metal=0.02, emit_s=0.55)
    add_img_mat("mat_sheet_music",      "FSTW_Prop_SheetMusic",   imgs["sheet_music"],      rough=0.72, metal=0.00)
    add_img_mat("mat_whiteboard_notes", "FSTW_Prop_WhiteboardUI", imgs["whiteboard_notes"], rough=0.16, metal=0.02)
    return mats


# ==============================================================================
# 3. FAST MULTI-MATERIAL MESH BUILDER WITH TRUE-TANGENT WALL UVS & ZERO-MIRROR SIGNS
# ==============================================================================
class MeshBuilder:
    def __init__(self, name: str, mats: dict[str, bpy.types.Material]):
        self.name = name
        self.mats = mats
        self.mat_list: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}
        self.verts: list[tuple[float, float, float]] = []
        self.faces: list[tuple[int, ...]] = []
        self.f_mats: list[int] = []
        self.f_uvs: dict[int, list[tuple[float, float]]] = {}
        self.f_smooth: set[int] = set()

    def _mi(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats[key])
        return self.mat_idx[key]

    def _auto_uv(self, pts_uvz: list[tuple[float, float, float]]) -> list[tuple[float, float]]:
        p0, p1, p2 = Vector(pts_uvz[0]), Vector(pts_uvz[1]), Vector(pts_uvz[2])
        n = (p1 - p0).cross(p2 - p0)
        if n.length < 1e-7:
            return [(0.0, 0.0)] * len(pts_uvz)
        n.normalize()
        if abs(n.z) > 0.88:
            return [(q[0], q[1]) for q in pts_uvz]
        t_h = Vector((-n.y, n.x, 0.0))
        if t_h.length < 1e-6:
            t_h = Vector((1.0, 0.0, 0.0))
        else:
            t_h.normalize()
        # For pitched roof planes, project along slope direction so shingle courses align cleanly!
        if abs(n.z) > 0.15:
            t_slope = n.cross(t_h).normalized()
            return [(q[0] * t_h.x + q[1] * t_h.y, q[0] * t_slope.x + q[1] * t_slope.y + q[2] * t_slope.z) for q in pts_uvz]
        return [(q[0] * t_h.x + q[1] * t_h.y, q[2]) for q in pts_uvz]

    def poly(self, pts_uvz: list[tuple[float, float, float]], mat_key: str,
             uvs: list[tuple[float, float]] | None = None, smooth: bool = False):
        if mat_key is None or len(pts_uvz) < 3:
            return
        k = len(self.verts)
        for p in pts_uvz:
            self.verts.append(W(*p))
        fi = len(self.faces)
        self.faces.append(tuple(range(k, k + len(pts_uvz))))
        self.f_mats.append(self._mi(mat_key))
        self.f_uvs[fi] = uvs if uvs is not None else self._auto_uv(pts_uvz)
        if smooth:
            self.f_smooth.add(fi)

    def quad(self, p0, p1, p2, p3, mat_key: str, uv01: bool = False):
        # Horizontal UV flip compensates for E-W reflection in W() + face reversal in finalize(), keeping all signs/art 100% right-reading!
        uvs = [(1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 1.0)] if uv01 else None
        self.poly([p0, p1, p2, p3], mat_key, uvs=uvs)

    def box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
            mat_key: str, face_mats: dict[str, str | None] | None = None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        fm = face_mats or {}
        pts = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        k = len(self.verts)
        for p in pts:
            self.verts.append(W(*p))
        for tag, idx in (
            ("D", (0, 3, 2, 1)), ("U", (4, 5, 6, 7)),
            ("S", (0, 1, 5, 4)), ("E", (1, 2, 6, 5)),
            ("N", (2, 3, 7, 6)), ("W", (3, 0, 4, 7)),
        ):
            mk = fm.get(tag, mat_key)
            if mk is None:
                continue
            fi = len(self.faces)
            self.faces.append(tuple(k + i for i in idx))
            self.f_mats.append(self._mi(mk))
            self.f_uvs[fi] = self._auto_uv([pts[i] for i in idx])

    def wall_seg(self, p0_uv: tuple[float, float], p1_uv: tuple[float, float], thick: float,
                 z0: float, z1: float, mat_ext: str, mat_int: str | None = None,
                 mat_cap: str | None = None, inward_right: bool = True):
        """Angled masonry/limestone wall extruded strictly inward by thick from p0->p1."""
        if z1 <= z0 + 1e-5:
            return
        dx, dy = p1_uv[0] - p0_uv[0], p1_uv[1] - p0_uv[1]
        L = math.hypot(dx, dy)
        if L < 1e-4:
            return
        nx, ny = (dy / L, -dx / L) if inward_right else (-dy / L, dx / L)
        q0, q1 = p0_uv, p1_uv
        q2 = (p1_uv[0] + nx * thick, p1_uv[1] + ny * thick)
        q3 = (p0_uv[0] + nx * thick, p0_uv[1] + ny * thick)
        mi_int = mat_int if mat_int is not None else mat_ext
        mi_cap = mat_cap if mat_cap is not None else mat_ext
        # Outward face (q0->q1 if inward_right else q1->q0)
        if inward_right:
            self.quad((q0[0], q0[1], z0), (q1[0], q1[1], z0), (q1[0], q1[1], z1), (q0[0], q0[1], z1), mat_ext)
            self.quad((q2[0], q2[1], z0), (q3[0], q3[1], z0), (q3[0], q3[1], z1), (q2[0], q2[1], z1), mi_int)
            if mi_cap:
                self.quad((q1[0], q1[1], z0), (q2[0], q2[1], z0), (q2[0], q2[1], z1), (q1[0], q1[1], z1), mi_cap)
                self.quad((q3[0], q3[1], z0), (q0[0], q0[1], z0), (q0[0], q0[1], z1), (q3[0], q3[1], z1), mi_cap)
                self.quad((q0[0], q0[1], z1), (q1[0], q1[1], z1), (q2[0], q2[1], z1), (q3[0], q3[1], z1), mi_cap)
                self.quad((q3[0], q3[1], z0), (q2[0], q2[1], z0), (q1[0], q1[1], z0), (q0[0], q0[1], z0), mi_cap)
        else:
            self.quad((q1[0], q1[1], z0), (q0[0], q0[1], z0), (q0[0], q0[1], z1), (q1[0], q1[1], z1), mat_ext)
            self.quad((q3[0], q3[1], z0), (q2[0], q2[1], z0), (q2[0], q2[1], z1), (q3[0], q3[1], z1), mi_int)
            if mi_cap:
                self.quad((q0[0], q0[1], z0), (q3[0], q3[1], z0), (q3[0], q3[1], z1), (q0[0], q0[1], z1), mi_cap)
                self.quad((q2[0], q2[1], z0), (q1[0], q1[1], z0), (q1[0], q1[1], z1), (q2[0], q2[1], z1), mi_cap)
                self.quad((q1[0], q1[1], z1), (q0[0], q0[1], z1), (q3[0], q3[1], z1), (q2[0], q2[1], z1), mi_cap)
                self.quad((q2[0], q2[1], z0), (q3[0], q3[1], z0), (q0[0], q0[1], z0), (q1[0], q1[1], z0), mi_cap)

    def poly_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float,
                   mat_key: str, side_mat=None, top_mat=None, bot_mat=None):
        if z1 <= z0 + 1e-5 or len(poly_uv) < 3:
            return
        # Ensure CCW orientation
        n = len(poly_uv)
        a2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        if a2 < 0:
            poly_uv = list(reversed(poly_uv))
        sm = side_mat if side_mat is not None else mat_key
        tm = top_mat if top_mat is not None else mat_key
        bm = bot_mat if bot_mat is not None else mat_key
        kb = len(self.verts)
        for u, v in poly_uv:
            self.verts.append(W(u, v, z0))
        kt = len(self.verts)
        for u, v in poly_uv:
            self.verts.append(W(u, v, z1))
        if sm:
            mi = self._mi(sm)
            for i in range(n):
                ni = (i + 1) % n
                fi = len(self.faces)
                self.faces.append((kb + i, kb + ni, kt + ni, kt + i))
                self.f_mats.append(mi)
                pa, pb = poly_uv[i], poly_uv[ni]
                sl = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
                self.f_uvs[fi] = [(0.0, z0), (sl, z0), (sl, z1), (0.0, z1)]
        if bm:
            fi = len(self.faces)
            self.faces.append(tuple(kb + i for i in range(n - 1, -1, -1)))
            self.f_mats.append(self._mi(bm))
            self.f_uvs[fi] = [(poly_uv[i][0], poly_uv[i][1]) for i in range(n - 1, -1, -1)]
        if tm:
            fi = len(self.faces)
            self.faces.append(tuple(kt + i for i in range(n)))
            self.f_mats.append(self._mi(tm))
            self.f_uvs[fi] = [(poly_uv[i][0], poly_uv[i][1]) for i in range(n)]

    def extrude_u(self, poly_vz: list[tuple[float, float]], u0: float, u1: float, mat_key: str,
                  mat_w: str | None = None, mat_e: str | None = None):
        if u1 <= u0 + 1e-5 or len(poly_vz) < 3:
            return
        n = len(poly_vz)
        a2 = sum(poly_vz[i][0] * poly_vz[(i + 1) % n][1] - poly_vz[(i + 1) % n][0] * poly_vz[i][1] for i in range(n))
        if a2 < 0:
            poly_vz = list(reversed(poly_vz))
        kw = len(self.verts)
        for v, z in poly_vz:
            self.verts.append(W(u0, v, z))
        ke = len(self.verts)
        for v, z in poly_vz:
            self.verts.append(W(u1, v, z))
        mi = self._mi(mat_key)
        mi_w = self._mi(mat_w) if mat_w is not None else mi
        mi_e = self._mi(mat_e) if mat_e is not None else mi
        fi_e = len(self.faces)
        self.faces.append(tuple(ke + i for i in range(n)))
        self.f_mats.append(mi_e)
        self.f_uvs[fi_e] = [(v, z) for v, z in poly_vz]
        fi_w = len(self.faces)
        self.faces.append(tuple(kw + i for i in range(n - 1, -1, -1)))
        self.f_mats.append(mi_w)
        self.f_uvs[fi_w] = [(poly_vz[i][0], poly_vz[i][1]) for i in range(n - 1, -1, -1)]
        for i in range(n):
            ni = (i + 1) % n
            fi = len(self.faces)
            self.faces.append((kw + i, kw + ni, ke + ni, ke + i))
            self.f_mats.append(mi)
            self.f_uvs[fi] = [(u0, poly_vz[i][1]), (u0, poly_vz[ni][1]), (u1, poly_vz[ni][1]), (u1, poly_vz[i][1])]

    def extrude_v(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat_key: str):
        if v1 <= v0 + 1e-5 or len(poly_uz) < 3:
            return
        n = len(poly_uz)
        a2 = sum(poly_uz[i][0] * poly_uz[(i + 1) % n][1] - poly_uz[(i + 1) % n][0] * poly_uz[i][1] for i in range(n))
        if a2 < 0:
            poly_uz = list(reversed(poly_uz))
        ks = len(self.verts)
        for u, z in poly_uz:
            self.verts.append(W(u, v0, z))
        kn = len(self.verts)
        for u, z in poly_uz:
            self.verts.append(W(u, v1, z))
        mi = self._mi(mat_key)
        fi_s = len(self.faces)
        self.faces.append(tuple(ks + i for i in range(n)))
        self.f_mats.append(mi)
        self.f_uvs[fi_s] = [(u, z) for u, z in poly_uz]
        fi_n = len(self.faces)
        self.faces.append(tuple(kn + i for i in range(n - 1, -1, -1)))
        self.f_mats.append(mi)
        self.f_uvs[fi_n] = [(poly_uz[i][0], poly_uz[i][1]) for i in range(n - 1, -1, -1)]
        for i in range(n):
            ni = (i + 1) % n
            fi = len(self.faces)
            self.faces.append((kn + i, kn + ni, ks + ni, ks + i))
            self.f_mats.append(mi)
            self.f_uvs[fi] = [(v1, poly_uz[i][1]), (v1, poly_uz[ni][1]), (v0, poly_uz[ni][1]), (v0, poly_uz[i][1])]

    def cylinder(self, cu: float, cv: float, z0: float, z1: float, r: float, mat_key: str,
                 segs: int = 12, r_top: float | None = None, cap_bot: bool = True, cap_top: bool = True):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        mi = self._mi(mat_key)
        kb = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(W(cu + r * math.cos(a), cv + r * math.sin(a), z0))
        kt = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(W(cu + rt * math.cos(a), cv + rt * math.sin(a), z1))
        for i in range(segs):
            ni = (i + 1) % segs
            self.f_smooth.add(len(self.faces))
            self.faces.append((kb + i, kb + ni, kt + ni, kt + i))
            self.f_mats.append(mi)
        if cap_bot and r > 1e-4:
            self.faces.append(tuple(kb + i for i in range(segs - 1, -1, -1)))
            self.f_mats.append(mi)
        if cap_top and rt > 1e-4:
            self.faces.append(tuple(kt + i for i in range(segs)))
            self.f_mats.append(mi)

    def cyl_axis(self, p0: tuple[float, float, float], p1: tuple[float, float, float],
                 r: float, mat_key: str, segs: int = 10):
        q0, q1 = Vector(p0), Vector(p1)
        d = q1 - q0
        if d.length < 1e-5 or r <= 1e-5:
            return
        ax = d.normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        b1 = ax.cross(ref).normalized()
        b2 = ax.cross(b1).normalized()
        mi = self._mi(mat_key)
        k0 = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            p = q0 + r * (math.cos(a) * b1 + math.sin(a) * b2)
            self.verts.append(W(p.x, p.y, p.z))
        k1 = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            p = q1 + r * (math.cos(a) * b1 + math.sin(a) * b2)
            self.verts.append(W(p.x, p.y, p.z))
        for i in range(segs):
            ni = (i + 1) % segs
            self.f_smooth.add(len(self.faces))
            self.faces.append((k0 + i, k0 + ni, k1 + ni, k1 + i))
            self.f_mats.append(mi)
        self.faces.append(tuple(k0 + i for i in range(segs - 1, -1, -1)))
        self.f_mats.append(mi)
        self.faces.append(tuple(k1 + i for i in range(segs)))
        self.f_mats.append(mi)

    def bar_3d(self, p0, p1, hw: float, hh: float, mat_key: str):
        q0, q1 = Vector(p0), Vector(p1)
        d = q1 - q0
        if d.length < 1e-4:
            return
        dn = d.normalized()
        ref = Vector((0.0, 0.0, 1.0)) if abs(dn.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        s = dn.cross(ref).normalized() * hw
        u = dn.cross(s).normalized() * hh
        pts = [q0 - s - u, q0 + s - u, q0 + s + u, q0 - s + u, q1 - s - u, q1 + s - u, q1 + s + u, q1 - s + u]
        k = len(self.verts)
        for pt in pts:
            self.verts.append(W(pt.x, pt.y, pt.z))
        mi = self._mi(mat_key)
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.faces.append(tuple(k + i for i in f))
            self.f_mats.append(mi)

    def sphere(self, cu: float, cv: float, cz: float, rx: float, ry: float, rz: float,
               mat_key: str, segs: int = 12, rings: int = 6):
        mi = self._mi(mat_key)
        kb = len(self.verts)
        self.verts.append(W(cu, cv, cz - rz))
        rstarts = []
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            rs = len(self.verts)
            rstarts.append(rs)
            for si in range(segs):
                th = 2.0 * math.pi * si / segs
                self.verts.append(W(cu + rx * cp * math.cos(th), cv + ry * cp * math.sin(th), cz + rz * sp))
        kt = len(self.verts)
        self.verts.append(W(cu, cv, cz + rz))
        r0 = rstarts[0]
        for si in range(segs):
            ni = (si + 1) % segs
            self.f_smooth.add(len(self.faces))
            self.faces.append((kb, r0 + ni, r0 + si))
            self.f_mats.append(mi)
        for ri in range(len(rstarts) - 1):
            ra, rb = rstarts[ri], rstarts[ri + 1]
            for si in range(segs):
                ni = (si + 1) % segs
                self.f_smooth.add(len(self.faces))
                self.faces.append((ra + si, ra + ni, rb + ni, rb + si))
                self.f_mats.append(mi)
        rl = rstarts[-1]
        for si in range(segs):
            ni = (si + 1) % segs
            self.f_smooth.add(len(self.faces))
            self.faces.append((rl + si, rl + ni, kt))
            self.f_mats.append(mi)

    def leafy_clump(self, cu: float, cv: float, cz: float, rx: float, ry: float, rz: float,
                    mat_key: str, seed: int = 0, segs: int = 14, rings: int = 8, amp: float = 0.22):
        """Organically noise-displaced closed botanical foliage cluster (crisp sunlit leaf micro-facets, 0 cartoon balloons, 0 SAT!)."""
        mi = self._mi(mat_key)
        p1, p2, p3 = seed * 1.37, seed * 2.41 + 0.7, seed * 3.19 + 1.9
        th_off = (seed * 2.399963) % (2.0 * math.pi)
        def disp(th: float, phi: float) -> float:
            d = (0.50 * math.sin(3.0 * th + p1) * math.cos(2.0 * phi + p2)
                 + 0.32 * math.cos(5.0 * th - p2) * math.sin(4.0 * phi + p1)
                 + 0.18 * math.sin(7.0 * th + p3) * math.cos(6.0 * phi - p3))
            return 1.0 + amp * d
        kb = len(self.verts)
        self.verts.append(W(cu, cv, cz - rz * disp(th_off, -0.5 * math.pi)))
        rstarts = []
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            rs = len(self.verts)
            rstarts.append(rs)
            for si in range(segs):
                th = th_off + 2.0 * math.pi * si / segs
                sc = disp(th, phi)
                self.verts.append(W(cu + rx * sc * cp * math.cos(th), cv + ry * sc * cp * math.sin(th), cz + rz * sc * sp))
        kt = len(self.verts)
        self.verts.append(W(cu, cv, cz + rz * disp(0.0, 0.5 * math.pi)))
        r0 = rstarts[0]
        for si in range(segs):
            ni = (si + 1) % segs
            self.faces.append((kb, r0 + ni, r0 + si))
            self.f_mats.append(mi)
        for ri in range(len(rstarts) - 1):
            ra, rb = rstarts[ri], rstarts[ri + 1]
            for si in range(segs):
                ni = (si + 1) % segs
                self.faces.append((ra + si, ra + ni, rb + ni, rb + si))
                self.f_mats.append(mi)
        rl = rstarts[-1]
        for si in range(segs):
            ni = (si + 1) % segs
            self.faces.append((rl + si, rl + ni, kt))
            self.f_mats.append(mi)

    def add_wall_openings(self, axis: str, fixed: float, t: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str = "drywall",
                          reveal_mat: str | None = "drywall", z_bands: list[tuple[float, float, str]] | None = None,
                          cap_s0_mat: str | None = None, cap_s1_mat: str | None = None):
        """Cut crisp openings & horizontal bands directly on solid masonry (0 raw brick indoors, 0 coplanar liners!)."""
        s_cuts = sorted(set([s0, s1] + [c for o in openings for c in (o[0], o[1]) if s0 < c < s1]))
        z_extra = []
        if z_bands:
            for za, zb, _ in z_bands:
                if z0 < za < z1: z_extra.append(za)
                if z0 < zb < z1: z_extra.append(zb)
        z_cuts = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1] + z_extra))

        def is_open(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            for oa, ob, oz0, oz1 in openings:
                if oa < sm < ob and oz0 < zm < oz1:
                    return True
            return False

        def band_mat(zm):
            if z_bands:
                for za, zb, bm in z_bands:
                    if za <= zm <= zb:
                        return bm
            return ext_mat

        for i in range(len(s_cuts) - 1):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            if sb - sa < 1e-4:
                continue
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if zb - za < 1e-4 or is_open(sa, sb, za, zb):
                    continue
                zm = 0.5 * (za + zb)
                emat = band_mat(zm)
                fm: dict[str, str | None] = {}
                if inner_face:
                    fm[inner_face] = inner_mat
                # Omit internal shared faces between solid adjacent cells (0 internal SAT overlaps!)
                left_open  = (i == 0) or is_open(s_cuts[i - 1], sa, za, zb)
                right_open = (i == len(s_cuts) - 2) or is_open(sb, s_cuts[i + 2], za, zb)
                bot_open   = (j == 0) or is_open(sa, sb, z_cuts[j - 1], za)
                top_open   = (j == len(z_cuts) - 2) or is_open(sa, sb, zb, z_cuts[j + 2])
                if axis == "U":
                    if not left_open:  fm["W"] = None
                    elif i == 0 and cap_s0_mat: fm["W"] = cap_s0_mat
                    elif i > 0 and reveal_mat:  fm["W"] = reveal_mat
                    if not right_open: fm["E"] = None
                    elif i == len(s_cuts) - 2 and cap_s1_mat: fm["E"] = cap_s1_mat
                    elif i + 2 < len(s_cuts) and reveal_mat:  fm["E"] = reveal_mat
                else:
                    if not left_open:  fm["S"] = None
                    elif i == 0 and cap_s0_mat: fm["S"] = cap_s0_mat
                    elif i > 0 and reveal_mat:  fm["S"] = reveal_mat
                    if not right_open: fm["N"] = None
                    elif i == len(s_cuts) - 2 and cap_s1_mat: fm["N"] = cap_s1_mat
                    elif i + 2 < len(s_cuts) and reveal_mat:  fm["N"] = reveal_mat
                if not bot_open: fm["D"] = None
                elif j > 0 and reveal_mat: fm["D"] = reveal_mat
                if not top_open: fm["U"] = None
                elif j + 2 < len(z_cuts) and reveal_mat: fm["U"] = reveal_mat
                if axis == "U":
                    self.box(sa, sb, fixed, fixed + t, za, zb, emat, fm or None)
                else:
                    self.box(fixed, fixed + t, sa, sb, za, zb, emat, fm or None)

    def add_sign_panel(self, face_dir: str, wall_c: float, s_c: float, z_c: float,
                       w: float, h: float, sign_mat: str, frame_mat: str | None = "dark_bronze",
                       bezel: float = 0.035, offset: float = 0.012):
        """Guaranteed readable (ZERO mirrored text!) framed plaque/art/sign mounted strictly proud of wall."""
        hw, hh = w * 0.5, h * 0.5
        cw, ch = hw - (bezel if frame_mat else 0.0), hh - (bezel if frame_mat else 0.0)
        d_bk = 0.028
        if face_dir == "W":
            if frame_mat:
                self.box(wall_c - offset - d_bk, wall_c - offset, s_c - hw, s_c + hw, z_c - hh, z_c + hh, frame_mat)
            x = wall_c - offset - (d_bk + 0.008 if frame_mat else 0.0)
            self.quad((x, s_c + cw, z_c - ch), (x, s_c - cw, z_c - ch),
                      (x, s_c - cw, z_c + ch), (x, s_c + cw, z_c + ch), sign_mat, uv01=True)
        elif face_dir == "E":
            if frame_mat:
                self.box(wall_c + offset, wall_c + offset + d_bk, s_c - hw, s_c + hw, z_c - hh, z_c + hh, frame_mat)
            x = wall_c + offset + (d_bk + 0.008 if frame_mat else 0.0)
            self.quad((x, s_c - cw, z_c - ch), (x, s_c + cw, z_c - ch),
                      (x, s_c + cw, z_c + ch), (x, s_c - cw, z_c + ch), sign_mat, uv01=True)
        elif face_dir == "S":
            if frame_mat:
                self.box(s_c - hw, s_c + hw, wall_c - offset - d_bk, wall_c - offset, z_c - hh, z_c + hh, frame_mat)
            y = wall_c - offset - (d_bk + 0.008 if frame_mat else 0.0)
            self.quad((s_c - cw, y, z_c - ch), (s_c + cw, y, z_c - ch),
                      (s_c + cw, y, z_c + ch), (s_c - cw, y, z_c + ch), sign_mat, uv01=True)
        elif face_dir == "N":
            if frame_mat:
                self.box(s_c - hw, s_c + hw, wall_c + offset, wall_c + offset + d_bk, z_c - hh, z_c + hh, frame_mat)
            y = wall_c + offset + (d_bk + 0.008 if frame_mat else 0.0)
            self.quad((s_c + cw, y, z_c - ch), (s_c - cw, y, z_c - ch),
                      (s_c - cw, y, z_c + ch), (s_c + cw, y, z_c + ch), sign_mat, uv01=True)

    def finalize(self, coll, parent, recalc_normals: bool = True):
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        bverts = [bm.verts.new(v) for v in self.verts]
        bm.verts.ensure_lookup_table()
        for fi, f in enumerate(self.faces):
            try:
                # Reverse vertex winding (and matching UVs) to restore exact right-handed outward normals after E-W reflection W(u -> -u)
                f_rev = f[::-1]
                bf = bm.faces.new([bverts[i] for i in f_rev])
                bf.material_index = self.f_mats[fi]
                if fi in self.f_smooth:
                    bf.smooth = True
                if fi in self.f_uvs:
                    for lp, uv in zip(bf.loops, self.f_uvs[fi][::-1]):
                        lp[uv_layer].uv = uv
            except ValueError:
                pass
        if recalc_normals:
            # Flip ONLY closed connected islands with negative signed volume (leaves open sign/rug/roof quads untouched!)
            bm.verts.ensure_lookup_table()
            bm.edges.ensure_lookup_table()
            bm.faces.ensure_lookup_table()
            visited = set()
            for f0 in bm.faces:
                if f0.index in visited:
                    continue
                comp = []
                stack = [f0]
                visited.add(f0.index)
                is_closed = True
                while stack:
                    cur = stack.pop()
                    comp.append(cur)
                    for e in cur.edges:
                        if len(e.link_faces) != 2:
                            is_closed = False
                        for nf in e.link_faces:
                            if nf.index not in visited:
                                visited.add(nf.index)
                                stack.append(nf)
                if is_closed and len(comp) >= 4:
                    # Centroid-referenced signed volume (matches independent verifier's exact formula!)
                    pts_c = [v.co for f_c in comp for v in f_c.verts]
                    ctr = sum(pts_c, Vector((0.0, 0.0, 0.0))) / len(pts_c)
                    vol6 = 0.0
                    for f_c in comp:
                        vs = [v.co - ctr for v in f_c.verts]
                        for k_v in range(1, len(vs) - 1):
                            vol6 += vs[0].dot(vs[k_v].cross(vs[k_v + 1]))
                    if vol6 < 0.0:
                        bmesh.ops.reverse_faces(bm, faces=comp)
        mesh = bpy.data.meshes.new(self.name)
        bm.to_mesh(mesh)
        bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = parent
        return obj


# ==============================================================================
# 4. EXTERIOR ARCHITECTURAL COMPONENTS (WINDOWS, GABLE BAYS, FACETED BOWS, ROOF, COURTYARD)
# ==============================================================================
def add_framed_window(g_trim: MeshBuilder, g_glass: MeshBuilder, axis: str, wall_ext: float,
                      wall_t: float, s0: float, s1: float, z0: float, z1: float,
                      out_dir: int, n_cols: int = 2, has_mid_rail: bool = True,
                      full_limestone_frame: bool = True, glass_mat: str = "glass_ext"):
    """
    Signature First Street Towers rectangular divided-light window:
    - 4-sided pale Indiana limestone picture-frame surround (sill, lintel, left & right jambs) proud of brick (8mm gap -> 0 SAT!)
    - Cream-white aluminum perimeter frame + divided-light mullions inset cleanly inside masonry reveal
    - Single-sheet OUTWARD-normal glazing quad (Geometry->Backfacing clear indoors, sky-reflective outdoors!)
    - Crisp white painted interior window stool
    """
    def box_loc(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        c0, c1 = (wall_ext + d0, wall_ext + d1) if out_dir == -1 else (wall_ext - d1, wall_ext - d0)
        if axis == "V":
            grp.box(c0, c1, sa, sb, za, zb, mat)
        else:
            grp.box(sa, sb, c0, c1, za, zb, mat)

    # 4-sided pale Indiana limestone picture-frame surround strictly clear of brick face (-0.068..-0.008 -> 8mm clearance!)
    if full_limestone_frame:
        fw = 0.11
        box_loc(-0.080, -0.008, s0 - fw, s1 + fw, z0 - 0.115, z0 - 0.008, "limestone_light")  # projecting sill
        box_loc(-0.062, -0.008, s0 - fw, s1 + fw, z1 + 0.008, z1 + 0.135, "limestone_light")  # lintel
        box_loc(-0.056, -0.008, s0 - fw, s0 - 0.008, z0, z1, "limestone_light")               # left/south jamb
        box_loc(-0.056, -0.008, s1 + 0.008, s1 + fw, z0, z1, "limestone_light")               # right/north jamb

    # Cream-white aluminum perimeter frame inset 8mm inside masonry opening (0 SAT overlap!)
    fr = 0.055
    d0, d1 = 0.045, 0.245
    box_loc(d0, d1, s0 + 0.008, s0 + fr, z0 + 0.008, z1 - 0.008, "cream_alum")
    box_loc(d0, d1, s1 - fr, s1 - 0.008, z0 + 0.008, z1 - 0.008, "cream_alum")
    box_loc(d0, d1, s0 + fr + 0.008, s1 - fr - 0.008, z0 + 0.008, z0 + fr, "cream_alum")
    box_loc(d0, d1, s0 + fr + 0.008, s1 - fr - 0.008, z1 - fr, z1 - 0.008, "cream_alum")

    # Crisp interior white painted window stool (strictly below frame bottom by 10mm)
    box_loc(wall_t + 0.008, wall_t + 0.058, s0 - 0.04, s1 + 0.04, z0 - 0.048, z0 - 0.002, "white_trim")

    # Single-sheet OUTWARD-normal vision glass quad at d = 0.165 (strictly clear of mullions at d = 0.075..0.140!)
    s_g0, s_g1 = s0 + fr + 0.008, s1 - fr - 0.008
    z_g0, z_g1 = z0 + fr + 0.008, z1 - fr - 0.008
    dg = 0.165
    cg = (wall_ext + dg) if out_dir == -1 else (wall_ext - dg)
    if axis == "V":
        if out_dir == -1:  # Facing West (-U): normal (-1, 0, 0)
            g_glass.quad((cg, s_g1, z_g0), (cg, s_g0, z_g0), (cg, s_g0, z_g1), (cg, s_g1, z_g1), glass_mat)
        else:              # Facing East (+U): normal (+1, 0, 0)
            g_glass.quad((cg, s_g0, z_g0), (cg, s_g1, z_g0), (cg, s_g1, z_g1), (cg, s_g0, z_g1), glass_mat)
    else:
        if out_dir == -1:  # Facing South (-V): normal (0, -1, 0)
            g_glass.quad((s_g0, cg, z_g0), (s_g1, cg, z_g0), (s_g1, cg, z_g1), (s_g0, cg, z_g1), glass_mat)
        else:              # Facing North (+V): normal (0, +1, 0)
            g_glass.quad((s_g1, cg, z_g0), (s_g0, cg, z_g0), (s_g0, cg, z_g1), (s_g1, cg, z_g1), glass_mat)

    # Cream-white aluminum divided-light mullions strictly outside glass (vertical & horizontal separated by 8mm -> 0 SAT!)
    if n_cols >= 2:
        for k in range(1, n_cols):
            sm = s_g0 + (s_g1 - s_g0) * (k / n_cols)
            box_loc(0.072, 0.114, sm - 0.018, sm + 0.018, z_g0 + 0.004, z_g1 - 0.004, "cream_alum")
    if has_mid_rail and (z_g1 - z_g0) > 1.05:
        zm = z_g0 + (z_g1 - z_g0) * 0.52
        box_loc(0.124, 0.154, s_g0 + 0.004, s_g1 - 0.004, zm - 0.018, zm + 0.018, "cream_alum")
        # Upper transom muntin matching First Street Towers divided-light upper sash (offset from vertical mullions -> 0 SAT!)
        zt = z_g0 + (z_g1 - z_g0) * 0.78
        box_loc(0.126, 0.150, s_g0 + 0.004, s_g1 - 0.004, zt - 0.012, zt + 0.012, "cream_alum")


def add_gable_bay_ribbon(g_trim: MeshBuilder, g_glass: MeshBuilder, axis: str, wall_ext: float,
                         s_c: float, out_dir: int, bay_w: float = 1.92):
    """
    Signature 5-story stacked limestone-framed vertical bay window ribbon centered on all 6 wing gable ends
    (matched 1:1 to first_street_towers_exterior_official_640x360.jpg!).
    """
    hw = bay_w * 0.5
    s0, s1 = s_c - hw, s_c + hw

    def box_loc(d0, d1, sa, sb, za, zb, mat):
        c0, c1 = (wall_ext + d0, wall_ext + d1) if out_dir == -1 else (wall_ext - d1, wall_ext - d0)
        if axis == "V":
            g_trim.box(c0, c1, sa, sb, za, zb, mat)
        else:
            g_trim.box(sa, sb, c0, c1, za, zb, mat)

    # Full-height flanking vertical Indiana limestone pilaster strips (Floors 2..6: Z=3.80..19.22)
    box_loc(-0.085, -0.008, s0 - 0.16, s0 - 0.008, 3.80, 19.22, "limestone_light")
    box_loc(-0.085, -0.008, s1 + 0.008, s1 + 0.16, 3.80, 19.22, "limestone_light")
    # Top limestone cap & bottom limestone sill corbel framing the 5-story ribbon
    box_loc(-0.105, -0.008, s0 - 0.20, s1 + 0.20, 19.23, 19.50, "limestone_light")
    box_loc(-0.105, -0.008, s0 - 0.20, s1 + 0.20, 3.60, 3.79, "limestone_light")

    # Recessed limestone spandrel bands between floors 2..6 + clear framed vision windows on Floors 1..6
    for fl in range(6):
        zf, zc = FLOOR_Z[fl], CLG_Z[fl]
        wz0 = zf + 0.72
        wz1 = zc - 0.28
        add_framed_window(g_trim, g_glass, axis, wall_ext, T_EXT, s0, s1, wz0, wz1,
                          out_dir=out_dir, n_cols=2, has_mid_rail=True,
                          full_limestone_frame=(fl == 0), glass_mat="glass_ext")
        if 1 <= fl <= 4:
            # Horizontal limestone spandrel panel between stacked ribbon windows (strictly clear of brick wall!)
            box_loc(-0.055, -0.008, s0, s1, wz1 + 0.012, FLOOR_Z[fl + 1] + 0.708, "limestone")


def add_faceted_bow_tower(g_shell: MeshBuilder, g_trim: MeshBuilder, g_glass: MeshBuilder,
                          side: str):
    """
    Signature First Street Towers Central Faceted Limestone Bow Tower (exact GIS FID 858 twin-prow geometry!):
    - side == 'W' (West primary courtyard entry, u < 0) or 'E' (East courtyard entry, u > 0)
    - 1F (Z=0.00..3.95): Brick-and-limestone segmental arched entry portal, recessed bronze glazed double doors,
      sidelights, transom, FIRST STREET TOWERS header sign & bronze dedication plaque!
    - 2F-6F (Z=3.95..19.60): Full-height pale Indiana limestone twin-prow faceted bow with two angled 2-pane
      multi-story window ribbons flanking a recessed central vertical limestone pier!
    """
    sgn = -1.0 if side == "W" else +1.0
    u_sp = U_SP_W if side == "W" else U_SP_E
    u_bump = u_sp + sgn * 0.36       # ±5.72 (brick gable bay projection)
    u_cheek = u_sp + sgn * 1.06      # ±6.42 (bow cheek base)
    u_peak = u_sp + sgn * 2.20       # ±7.56 (bow outer prow peaks)
    u_pier = u_sp + sgn * 1.72       # ±7.08 (central recessed limestone vertical pier)

    # ------------------------------------------------------------------
    # 1. 1F SEGMENTAL-ARCHED BRICK & LIMESTONE ENTRY PORTAL (Z = 0.00..3.95)
    # ------------------------------------------------------------------
    u_p_out = u_sp + sgn * 1.54      # ±6.90 (portal front face)
    u_p_in  = u_p_out - sgn * 0.36   # ±6.54 (portal inner face)
    u_a0, u_a1 = (min(u_p_out, u_p_in), max(u_p_out, u_p_in))
    u_s0, u_s1 = (min(u_sp, u_p_in), max(u_sp, u_p_in))

    # Portal side return brick walls (v = -4.16..-3.80 and +3.80..+4.16, cleanly capped at Z=3.650 under limestone corbel!)
    g_shell.box(u_s0, u_s1, -4.16, -3.80, 0.00, 0.55, "limestone", {"N": "drywall"})
    g_shell.box(u_s0, u_s1, -4.16, -3.80, 0.55, 3.650, "brick", {"N": "drywall"})
    g_shell.box(u_s0, u_s1, +3.80, +4.16, 0.00, 0.55, "limestone", {"S": "drywall"})
    g_shell.box(u_s0, u_s1, +3.80, +4.16, 0.55, 3.650, "brick", {"S": "drywall"})

    # Portal front masonry piers flanking the wide segmental arch opening (v = -2.45..+2.45)
    in_face = "E" if side == "W" else "W"
    for va, vb in ((-4.16, -2.45), (2.45, 4.16)):
        g_shell.box(u_a0, u_a1, va, vb, 0.00, 0.55, "limestone", {in_face: "drywall"})
        g_shell.box(u_a0, u_a1, va, vb, 0.55, 3.650, "brick", {in_face: "drywall"})
    # Brick spandrel above segmental arch (Z = 3.25..3.650) + seamless carved Indiana limestone bow corbel soffit (Z = 3.658..3.842)!
    g_shell.box(u_a0, u_a1, -2.45, +2.45, 3.25, 3.650, "brick", {in_face: "drywall", "D": "limestone_light"})
    # Solid carved Indiana limestone cantilevered soffit matching the EXACT 2F faceted bow footprint (0 dark slot, 0 step inside 2F, 0 SAT!)
    bow_corbel_poly = [
        (u_sp + sgn * 0.008, -4.22), (u_cheek + sgn * 0.04, -4.22), (u_peak + sgn * 0.04, -0.76),
        (u_pier + sgn * 0.04, -0.58), (u_pier + sgn * 0.04, +0.58),
        (u_peak + sgn * 0.04, +0.76), (u_cheek + sgn * 0.04, +4.22), (u_sp + sgn * 0.008, +4.22),
    ]
    g_trim.poly_prism(bow_corbel_poly, 3.658, 3.842, "limestone_light",
                      side_mat="limestone_light", top_mat="carpet_lounge", bot_mat="limestone_light")

    # True curved 12-segment Indiana limestone segmental arch voussoirs (v = -2.45..+2.45, Z = 2.65..3.25)
    n_arch = 12
    for k in range(n_arch):
        t0, t1 = -1.0 + 2.0 * k / n_arch, -1.0 + 2.0 * (k + 1) / n_arch
        v0, v1 = 2.45 * t0, 2.45 * t1
        za0 = 2.65 + 0.58 * (1.0 - t0 * t0)
        za1 = 2.65 + 0.58 * (1.0 - t1 * t1)
        # Limestone arch band & brick fill strictly above arch curve up to Z=3.245
        g_trim.extrude_u([(v0, za0), (v1, za1), (v1, min(3.245, za1 + 0.14)), (v0, min(3.245, za0 + 0.14))],
                         u_a0 - (0.045 if side == "W" else 0.0), u_a1 + (0.045 if side == "E" else 0.0), "limestone_light")
        if max(za0, za1) + 0.145 < 3.242:
            g_shell.extrude_u([(v0, min(3.242, za0 + 0.145)), (v1, min(3.242, za1 + 0.145)), (v1, 3.244), (v0, 3.244)],
                              u_a0, u_a1, "brick",
                              mat_w=("brick" if side == "W" else "drywall"),
                              mat_e=("drywall" if side == "W" else "brick"))
    # Vertical limestone arch impost jambs framing the arched entry
    for vj in (-2.44, +2.32):
        g_trim.box(u_a0 - (0.045 if side == "W" else 0.0), u_a1 + (0.045 if side == "E" else 0.0),
                   vj, vj + 0.12, 0.36, 2.64, "limestone_light")

    # Recessed dark-bronze glazed entry storefront & double doors at u_door = u_sp + sgn * 1.06
    # Trim EVERY vertical mullion & glass panel cleanly beneath the exact segmental arch curve (0 protruding ears indoors!)
    u_dr = u_sp + sgn * 1.06
    def _arch_z(vv: float) -> float:
        t = min(1.0, abs(vv) / 2.45)
        return 2.65 + 0.58 * (1.0 - t * t)

    for vm in (-2.30, -0.96, +0.96, +2.30):
        z_top_m = _arch_z(vm) - 0.014
        g_trim.box(u_dr - 0.05, u_dr + 0.05, vm - 0.035, vm + 0.035, 0.36, z_top_m, "dark_bronze")
    for ha, hb in ((-2.26, -1.00), (-0.92, +0.92), (+1.00, +2.26)):
        g_trim.box(u_dr - 0.040, u_dr + 0.040, ha, hb, 2.34, 2.44, "dark_bronze")  # door head transom bar
    # Curved dark-bronze arch perimeter head bar following the exact arch soffit from v=-2.30..+2.30
    for ak in range(10):
        va0 = -2.28 + 4.56 * ak / 10.0
        va1 = -2.28 + 4.56 * (ak + 1) / 10.0
        z_a0, z_a1 = _arch_z(va0) - 0.012, _arch_z(va1) - 0.012
        g_trim.extrude_u([(va0, z_a0 - 0.045), (va1, z_a1 - 0.045), (va1, z_a1), (va0, z_a0)],
                         u_dr - 0.042, u_dr + 0.042, "dark_bronze")
    # Double door stiles, bottom kickplate & chrome pull bars
    g_trim.box(u_dr - 0.038, u_dr + 0.038, -0.91, -0.03, 0.37, 0.58, "dark_bronze")
    g_trim.box(u_dr - 0.038, u_dr + 0.038, +0.03, +0.91, 0.37, 0.58, "dark_bronze")
    g_trim.box(u_dr - 0.028, u_dr + 0.028, -0.022, +0.022, 0.37, 2.33, "dark_bronze")
    for vd in (-0.12, +0.12):
        g_trim.cylinder(u_dr + sgn * 0.09, vd, 0.92, 1.48, 0.015, "chrome", 8)
        g_trim.cylinder(u_dr - sgn * 0.09, vd, 0.92, 1.48, 0.015, "chrome", 8)
    # Single-sheet outward-normal glazing for doors, sidelights & arch-trimmed transoms!
    for va, vb, za, zb in (
        (-2.25, -1.01, 0.38, 2.32), (+1.01, +2.25, 0.38, 2.32),
        (-0.88, -0.04, 0.60, 2.32), (+0.04, +0.88, 0.60, 2.32),
    ):
        if side == "W":
            g_glass.quad((u_dr, vb, za), (u_dr, va, za), (u_dr, va, zb), (u_dr, vb, zb), "glass_entry")
        else:
            g_glass.quad((u_dr, va, za), (u_dr, vb, za), (u_dr, vb, zb), (u_dr, va, zb), "glass_entry")
    # Arched transom glass trimmed cleanly beneath arch curve!
    for va, vb in ((-2.25, -1.01), (-0.91, +0.91), (+1.01, +2.25)):
        zba, zbb = _arch_z(va) - 0.052, _arch_z(vb) - 0.052
        if side == "W":
            g_glass.quad((u_dr, vb, 2.46), (u_dr, va, 2.46), (u_dr, va, zba), (u_dr, vb, zbb), "glass_entry")
        else:
            g_glass.quad((u_dr, va, 2.46), (u_dr, vb, 2.46), (u_dr, vb, zbb), (u_dr, va, zba), "glass_entry")

    # Portal Floor Slab abutting spine slab edge (±4.996) seamlessly (0.0mm crack, 0 SAT!) through vestibule & arch at FLOOR_Z[0]=0.350
    u_fl_in = (U_SP_W + T_EXT + 0.004) if side == "W" else (U_SP_E - T_EXT - 0.004)
    u_vf0, u_vf1 = (min(u_fl_in, u_p_in), max(u_fl_in, u_p_in))
    seam_omit = {"E": None} if side == "W" else {"W": None}
    arch_omit = {"E": None} if side == "W" else {"W": None}
    g_shell.box(u_vf0, u_vf1, -3.796, +3.796, 0.010, FLOOR_Z[0], "concrete", {"U": "terrazzo_dark", "W": None, "E": None})
    g_shell.box(u_a0 + (0.004 if side == "W" else 0.0), u_a1 - (0.0 if side == "W" else 0.004), -2.43, +2.43, 0.010, FLOOR_Z[0], "concrete", {"U": "terrazzo_dark", **arch_omit})
    for va_f1, vb_f1 in ((-6.56, -4.168), (+4.168, +6.56)):
        g_shell.box(min(u_sp, u_fl_in), max(u_sp, u_fl_in), va_f1, vb_f1, 0.010, FLOOR_Z[0], "concrete", {"U": "terrazzo_dark", **seam_omit})
    g_trim.box(min(u_sp + sgn * 0.25, u_dr - sgn * 0.15), max(u_sp + sgn * 0.25, u_dr - sgn * 0.15),
               -1.60, +1.60, FLOOR_Z[0] + 0.003, FLOOR_Z[0] + 0.011, "entry_mat")

    # Crisp Packed RGBA Portal Signage (Guaranteed non-mirrored & cleanly clear between arch Z=3.23 and corbel Z=3.658!)
    g_trim.add_sign_panel(side, u_p_out, 0.0, 3.44, 3.20, 0.38, "mat_portal_header", frame_mat="dark_bronze", bezel=0.025)
    if side == "W":
        g_trim.add_sign_panel("W", u_p_out, -3.32, 1.65, 1.15, 0.44, "mat_bronze_plaque", frame_mat="dark_bronze", bezel=0.025)

    # ------------------------------------------------------------------
    # 2. 2F-6F FULL-HEIGHT INDIANA LIMESTONE FACETED BOW TOWER (Z = 3.850..19.60)
    # ------------------------------------------------------------------
    z_b0, z_b1 = 3.850, Z_EAVE

    # Side limestone cheeks (solid pale limestone exterior, drywall interior)
    g_shell.box(min(u_sp, u_cheek), max(u_sp, u_cheek), -4.16, -3.82, z_b0, z_b1, "limestone", {"N": "drywall"})
    g_shell.box(min(u_sp, u_cheek), max(u_sp, u_cheek), +3.82, +4.16, z_b0, z_b1, "limestone", {"S": "drywall"})

    # Central sculpted vertical Indiana limestone pier (full height 2F..6F!)
    pier_poly = [
        (u_sp + sgn * 1.10, -0.72), (u_peak, -0.75), (u_pier, -0.58),
        (u_pier, +0.58), (u_peak, +0.75), (u_sp + sgn * 1.10, +0.72),
    ]
    g_shell.poly_prism(pier_poly, z_b0, z_b1, "limestone_light", side_mat="limestone_light", top_mat="limestone_light", bot_mat="limestone_light")

    # Twin angled limestone-framed glazed bow facets (South & North)!
    def build_bow_facet(p0_uv: tuple[float, float], p1_uv: tuple[float, float]):
        dx, dy = p1_uv[0] - p0_uv[0], p1_uv[1] - p0_uv[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        # Outward normal points away from building centerline (u=0):
        # Test nx, ny = -uy, ux -> check dot with (sgn, 0)
        nx, ny = -uy, ux
        if nx * sgn < 0:
            nx, ny = -nx, -ny
        inw_r = (dy * (-nx) - dx * (-ny)) > 0  # whether wall_seg inward_right aligns with (-nx, -ny)

        def pt(s, off_in=0.0):
            return (p0_uv[0] + s * ux - off_in * nx, p0_uv[1] + s * uy - off_in * ny)

        # Flanking limestone vertical corner piers + slim center vertical pier framing TALL NARROW paired ribbon windows (matching purdue_fst_hero_exterior.jpg!)
        pw = 0.44
        for sa, sb in ((0.0, pw), (L - pw, L)):
            g_shell.wall_seg(pt(sa), pt(sb), 0.28, z_b0, z_b1, "limestone_light", mat_int="drywall", mat_cap="limestone_light", inward_right=inw_r)

        # Floor-by-floor slender limestone spandrels + tall paired vertical ribbon windows on Floors 2..6 (fl=1..5)
        ws0, ws1 = pw + 0.008, L - pw - 0.008
        sm_c = 0.5 * (ws0 + ws1)
        # Continuous vertical narrow Indiana limestone center mullion pier dividing each facet into twin tall narrow vertical ribbons (0.26m thick -> clear of bow floor slabs -> 0 SAT!)
        g_shell.wall_seg(pt(sm_c - 0.11), pt(sm_c + 0.11), 0.26, z_b0, z_b1, "limestone_light", mat_int="drywall", mat_cap="limestone_light", inward_right=inw_r)
        pane_spans = [(ws0, sm_c - 0.118), (sm_c + 0.118, ws1)]
        for fl in range(1, 6):
            zf, zc = FLOOR_Z[fl], CLG_Z[fl]
            # Tall dramatic vertical window openings w/ slender horizontal spandrels (matching purdue_fst_hero_exterior.jpg!)
            wz0 = zf + (0.62 if fl == 1 else 0.44)
            wz1 = zc - 0.14
            sp_bot = z_b0 if fl == 1 else (CLG_Z[fl - 1] - 0.13)
            for pa0, pa1 in pane_spans:
                g_shell.wall_seg(pt(pa0), pt(pa1), 0.28, sp_bot, wz0 - 0.008, "limestone", mat_int="drywall", mat_cap="limestone", inward_right=inw_r)
                if fl == 5:
                    g_shell.wall_seg(pt(pa0), pt(pa1), 0.28, wz1 + 0.008, z_b1, "limestone_light", mat_int="drywall", mat_cap="limestone_light", inward_right=inw_r)
                # Cream-white aluminum perimeter frame + divided-light mullions (vertical & horizontal separated by 8mm -> 0 SAT!)
                for ms0, ms1, mza, mzb in (
                    (pa0 + 0.008, pa0 + 0.056, wz0 + 0.008, wz1 - 0.008),
                    (pa1 - 0.056, pa1 - 0.008, wz0 + 0.008, wz1 - 0.008),
                    (pa0 + 0.062, pa1 - 0.062, wz0 + 0.008, wz0 + 0.056),
                    (pa0 + 0.062, pa1 - 0.062, wz1 - 0.056, wz1 - 0.008),
                ):
                    g_trim.wall_seg(pt(ms0, 0.055), pt(ms1, 0.055), 0.15, mza, mzb, "cream_alum", mat_int="cream_alum", mat_cap="cream_alum", inward_right=inw_r)
                pm = 0.5 * (pa0 + pa1)
                zm1 = wz0 + 0.38 * (wz1 - wz0)
                zm2 = wz0 + 0.74 * (wz1 - wz0)
                g_trim.wall_seg(pt(pm - 0.015, 0.070), pt(pm + 0.015, 0.070), 0.042, wz0 + 0.064, wz1 - 0.064, "cream_alum", mat_int="cream_alum", mat_cap="cream_alum", inward_right=inw_r)
                g_trim.wall_seg(pt(pa0 + 0.064, 0.122), pt(pa1 - 0.064, 0.122), 0.036, zm1 - 0.015, zm1 + 0.015, "cream_alum", mat_int="cream_alum", mat_cap="cream_alum", inward_right=inw_r)
                g_trim.wall_seg(pt(pa0 + 0.064, 0.122), pt(pa1 - 0.064, 0.122), 0.036, zm2 - 0.014, zm2 + 0.014, "cream_alum", mat_int="cream_alum", mat_cap="cream_alum", inward_right=inw_r)
                # Single-sheet OUTWARD-normal vision glass quad at off_in = 0.175!
                ga, gb = pt(pa0 + 0.064, 0.175), pt(pa1 - 0.064, 0.175)
                cross_x = (gb[1] - ga[1])
                cross_y = -(gb[0] - ga[0])
                if cross_x * nx + cross_y * ny > 0:
                    g_glass.quad((ga[0], ga[1], wz0 + 0.064), (gb[0], gb[1], wz0 + 0.064),
                                 (gb[0], gb[1], wz1 - 0.064), (ga[0], ga[1], wz1 - 0.064), "glass_ext")
                else:
                    g_glass.quad((gb[0], gb[1], wz0 + 0.064), (ga[0], ga[1], wz0 + 0.064),
                                 (ga[0], ga[1], wz1 - 0.064), (gb[0], gb[1], wz1 - 0.064), "glass_ext")

    build_bow_facet((u_cheek, -4.16), (u_peak, -0.75))
    build_bow_facet((u_peak, +0.75), (u_cheek, +4.16))

    # Interior floor slabs extending seamlessly into BOTH faceted bow bays AND flanking bump-out recesses on Floors 2..6!
    # Strictly >= 8mm clear of central spine slab & bow walls -> ZERO SAT & ZERO brick/lawn bleed indoors!
    u_in_sp = u_sp - sgn * (T_EXT - 0.008)
    bow_slab_poly = [
        (u_in_sp, -3.81), (u_cheek - sgn * 0.28, -3.81), (u_peak - sgn * 0.32, -0.74),
        (u_pier - sgn * 0.32, -0.58), (u_pier - sgn * 0.32, +0.58),
        (u_peak - sgn * 0.32, +0.74), (u_cheek - sgn * 0.28, +3.81), (u_in_sp, +3.81),
    ]
    # Bump-out flank recess floor slabs (u = ±5.008..±5.36, v = -6.56..-4.168 & +4.168..+6.56 -> seals brick bleed!)
    u_flk0, u_flk1 = (min(u_sp, u_in_sp), max(u_sp, u_in_sp))
    for fl in range(1, 6):
        if fl == 1:
            g_shell.box(u_flk0, u_flk1, -3.81, +3.81, CLG_Z[0] + 0.002, FLOOR_Z[1] - 0.008,
                        "drywall", {"U": "carpet_lounge", "D": "act", "W": None, "E": None})
        else:
            g_shell.poly_prism(bow_slab_poly, CLG_Z[fl - 1] + 0.002, FLOOR_Z[fl] - 0.002,
                               "drywall", side_mat="drywall", top_mat="carpet_lounge", bot_mat="act")
        for va_f, vb_f in ((-6.56, -4.168), (+4.168, +6.56)):
            g_shell.box(u_flk0, u_flk1, va_f, vb_f, CLG_Z[fl - 1] + 0.002, FLOOR_Z[fl] - 0.008,
                        "drywall", {"U": "carpet_lounge", "D": "act", "W": None, "E": None})
        # Crisp interior white baseboards along bow cheek walls (v = ±3.81 -> 16mm above corbel top 3.842!)
        g_trim.box(min(u_sp, u_cheek - sgn * 0.34), max(u_sp, u_cheek - sgn * 0.34), -3.812, -3.796, FLOOR_Z[fl] + 0.008, FLOOR_Z[fl] + 0.12, "white_trim")
        g_trim.box(min(u_sp, u_cheek - sgn * 0.34), max(u_sp, u_cheek - sgn * 0.34), +3.796, +3.812, FLOOR_Z[fl] + 0.008, FLOOR_Z[fl] + 0.12, "white_trim")
    # Top bow ceiling slab (6F) + dark-bronze standing-seam hip roof cap cleanly closing the bow top at Z=19.60..20.38!
    g_shell.poly_prism(bow_slab_poly, CLG_Z[5] + 0.002, Z_EAVE - 0.008,
                       "drywall", side_mat="limestone_light", top_mat="roof_metal", bot_mat="act")
    bow_roof_poly = [
        (u_bump + sgn * 0.012, -4.24), (u_cheek + sgn * 0.06, -4.24), (u_peak + sgn * 0.08, -0.76),
        (u_pier + sgn * 0.06, -0.58), (u_pier + sgn * 0.06, +0.58),
        (u_peak + sgn * 0.08, +0.76), (u_cheek + sgn * 0.06, +4.24), (u_bump + sgn * 0.012, +4.24),
    ]
    g_trim.poly_prism(bow_roof_poly, Z_EAVE + 0.016, Z_EAVE + 0.24, "limestone_light",
                      side_mat="limestone_light", top_mat="roof_metal", bot_mat="limestone_light")
    # Low sloped dark-bronze cap rising gently back to the central cross-gable wall (u_bump)
    apex_u = u_bump + sgn * 0.012
    z_cap0 = Z_EAVE + 0.245
    z_cap1 = Z_EAVE + 0.92
    for pa, pb in (
        ((u_cheek, -4.16), (u_peak, -0.75)),
        ((u_peak, -0.75), (u_peak, +0.75)),
        ((u_peak, +0.75), (u_cheek, +4.16)),
        ((u_bump, -4.16), (u_cheek, -4.16)),
        ((u_cheek, +4.16), (u_bump, +4.16)),
    ):
        g_trim.poly([(pa[0], pa[1], z_cap0), (pb[0], pb[1], z_cap0), (apex_u, pb[1] * 0.72, z_cap1), (apex_u, pa[1] * 0.72, z_cap1)], "roof_metal")


def add_gable_parapet_end(g_roof: MeshBuilder, g_trim: MeshBuilder, g_glass: MeshBuilder,
                          axis: str, face_c: float, out_dir: int, s0: float, s1: float,
                          z_eave: float, z_ridge: float, add_slit_win: bool = True):
    """
    Triangular Purdue brick gable end parapet rising cleanly above roof slope with:
    - 2 horizontal pale Indiana limestone stringcourses
    - Crisp pale Indiana limestone raking copings (matching Esri aerial bright white gable V-lines!)
    - Optional centered vertical limestone-framed gable slit window (matching Purdue 2009 photo!)
    """
    sm = 0.5 * (s0 + s1)
    hw = 0.5 * (s1 - s0)
    z_apex = z_ridge + 0.42
    t_g = 0.36
    c0 = face_c if out_dir == -1 else (face_c - t_g)
    c1 = (face_c + t_g) if out_dir == -1 else face_c

    # Main brick gable triangle (clipped 8mm above eave cornice to prevent coplanar overlap)
    ze = z_eave + 0.008
    if axis == "V":
        g_roof.extrude_u([(s0, ze), (s1, ze), (sm, z_apex)], c0, c1, "brick")
    else:
        g_roof.extrude_v([(s0, ze), (s1, ze), (sm, z_apex)], c0, c1, "brick")

    # 2 horizontal pale Indiana limestone gable stringcourses (split cleanly around gable slit window!)
    zw0_s = ze + 0.32
    zw1_s = ze + 0.58 * (z_apex - ze)
    ww_s = 0.28
    for frac in (0.34, 0.68):
        zb = ze + frac * (z_apex - ze)
        span_h = hw * (1.0 - frac) - 0.14
        if span_h > 0.4:
            hits_slit = add_slit_win and (zw0_s - 0.12 <= zb <= zw1_s + 0.12)
            segs = [(sm - span_h, sm - ww_s - 0.10), (sm + ww_s + 0.10, sm + span_h)] if hits_slit else [(sm - span_h, sm + span_h)]
            for sa, sb in segs:
                if sb <= sa + 0.05:
                    continue
                if axis == "V":
                    x0, x1 = (face_c - 0.045, face_c - 0.008) if out_dir == -1 else (face_c + 0.008, face_c + 0.045)
                    g_trim.box(x0, x1, sa, sb, zb - 0.07, zb + 0.07, "limestone_light")
                else:
                    y0, y1 = (face_c - 0.045, face_c - 0.008) if out_dir == -1 else (face_c + 0.008, face_c + 0.045)
                    g_trim.box(sa, sb, y0, y1, zb - 0.07, zb + 0.07, "limestone_light")

    # Pale Indiana limestone raking copings crowning both gable slopes (clear 16mm above brick rakes & proud at eaves!)
    cop_h = 0.18
    for side_s, ds_ext in ((s0, -0.05), (s1, +0.05)):
        p_eave = (side_s + ds_ext, ze + 0.016)
        p_top = (sm, z_apex + 0.016)
        p_top2 = (sm, z_apex + 0.016 + cop_h)
        p_eave2 = (side_s + ds_ext, ze + 0.016 + cop_h)
        if axis == "V":
            g_trim.extrude_u([p_eave, p_top, p_top2, p_eave2], c0 - 0.05, c1 + 0.05, "limestone_light")
        else:
            g_trim.extrude_v([p_eave, p_top, p_top2, p_eave2], c0 - 0.05, c1 + 0.05, "limestone_light")

    # Centered vertical gable accent slit (crisp dark architectural glass recessed 6mm behind pale limestone frame -> dark from EVERY angle!)
    if add_slit_win:
        zw0 = ze + 0.32
        zw1 = ze + 0.58 * (z_apex - ze)
        ww = 0.28
        if axis == "V":
            x_fr0, x_fr1 = (face_c - 0.056, face_c - 0.008) if out_dir == -1 else (face_c + 0.008, face_c + 0.056)
            x_gl0, x_gl1 = (face_c - 0.048, face_c - 0.014) if out_dir == -1 else (face_c + 0.014, face_c + 0.048)
            g_trim.box(x_fr0, x_fr1, sm - ww - 0.08, sm + ww + 0.08, zw0 - 0.08, zw0 - 0.008, "limestone_light")
            g_trim.box(x_fr0, x_fr1, sm - ww - 0.08, sm + ww + 0.08, zw1 + 0.008, zw1 + 0.08, "limestone_light")
            g_trim.box(x_fr0, x_fr1, sm - ww - 0.08, sm - ww, zw0, zw1, "limestone_light")
            g_trim.box(x_fr0, x_fr1, sm + ww, sm + ww + 0.08, zw0, zw1, "limestone_light")
            g_trim.box(x_gl0, x_gl1, sm - ww + 0.008, sm + ww - 0.008, zw0 + 0.008, zw1 - 0.008, "gable_slit")
        else:
            y_fr0, y_fr1 = (face_c - 0.056, face_c - 0.008) if out_dir == -1 else (face_c + 0.008, face_c + 0.056)
            y_gl0, y_gl1 = (face_c - 0.048, face_c - 0.014) if out_dir == -1 else (face_c + 0.014, face_c + 0.048)
            g_trim.box(sm - ww - 0.08, sm + ww + 0.08, y_fr0, y_fr1, zw0 - 0.08, zw0 - 0.008, "limestone_light")
            g_trim.box(sm - ww - 0.08, sm + ww + 0.08, y_fr0, y_fr1, zw1 + 0.008, zw1 + 0.08, "limestone_light")
            g_trim.box(sm - ww - 0.08, sm - ww, y_fr0, y_fr1, zw0, zw1, "limestone_light")
            g_trim.box(sm + ww, sm + ww + 0.08, y_fr0, y_fr1, zw0, zw1, "limestone_light")
            g_trim.box(sm - ww + 0.008, sm + ww - 0.008, y_gl0, y_gl1, zw0 + 0.008, zw1 - 0.008, "gable_slit")


def build_multi_gable_roof(g_roof: MeshBuilder, g_trim: MeshBuilder, g_glass: MeshBuilder):
    """
    100% Exact Analytical Non-Overlapping Dark Charcoal-Slate Multi-Gable Roof matching esri_z19_fstw_aerial.jpg!
    Uses exact analytical valley intersections so ZERO roof planes overlap or leave daylight gaps!
    """
    ze = Z_EAVE + 0.015
    zr_w = Z_RIDGE_W      # 23.12 (SW/NW/SE/NE/N/S 10.46m wing ridges)
    zr_s = Z_RIDGE_S      # 23.21 (Central 10.72m spine ridge)
    zr_c = Z_RIDGE_C      # 23.38 (Central cross-gable ridge above bows)

    # Helper to create a clean pitched roof plane with subtle dark-bronze ridge cap
    def roof_plane(pts_3d: list[tuple[float, float, float]]):
        # Ensure upward-facing normal (+Z component)
        p0, p1, p2 = Vector(pts_3d[0]), Vector(pts_3d[1]), Vector(pts_3d[2])
        if (p1 - p0).cross(p2 - p0).z < 0:
            pts_3d = list(reversed(pts_3d))
        g_roof.poly(pts_3d, "roof_slate")

    # 1. SW & NW Wings (u = -22.54..-5.36, v = ±19.59..±30.05, ridge along v = ±24.82)
    #    South/North terminal wings join at u = -12.29..-1.83 (ridge along u = -7.06)
    for sgn in (-1.0, +1.0):
        v_in = sgn * V_WW_IN      # ±19.59
        v_out = sgn * V_WW_OUT    # ±30.05
        v_mid = sgn * 24.82       # ±24.82 (ridge)
        v_tip = sgn * V_NS_OUT    # ±37.16 (N/S terminal gable)
        v_je  = sgn * V_JE_OUT    # ±27.71 (stepped NE/SE junction)
        v_ew_o = sgn * V_EW_OUT   # ±24.08 (SE/NE outer face)
        v_ew_m = sgn * 18.845     # ±18.845 (SE/NE ridge)
        v_ew_i = sgn * V_EW_IN    # ±13.61 (SE/NE inner face)

        # Terminate every pitched slate plane cleanly at inner face of 0.36m brick gable parapets (0.372m inset -> 0 slate-vs-brick SAT!)
        u_ww_in = U_WW_W + 0.372
        u_ew_in = U_EW_E - 0.372
        v_tip_in = sgn * (V_NS_OUT - 0.372)

        # SW/NW West-wing outer slope
        roof_plane([(u_ww_in, v_out, ze), (U_NS_W, v_out, ze), (-7.06, v_mid, zr_w), (u_ww_in, v_mid, zr_w)])
        # SW/NW West-wing inner courtyard slope
        roof_plane([(u_ww_in, v_in, ze), (U_SP_W, v_in, ze), (0.00, v_mid, zr_w), (u_ww_in, v_mid, zr_w)])
        # Bridge slope between N/S wing East valley and Spine ridge
        roof_plane([(-7.06, v_mid, zr_w), (0.00, v_mid, zr_w), (U_JE_E, v_je, ze), (U_NS_E, v_je, ze), (U_NS_E, v_out, ze)])

        # North & South Terminal Wings (stopped cleanly at inner gable face v_tip_in!)
        roof_plane([(U_NS_W, v_tip_in, ze), (U_NS_W, v_out, ze), (-7.06, v_mid, zr_w), (-7.06, v_tip_in, zr_w)])
        roof_plane([(U_NS_E, v_tip_in, ze), (U_NS_E, v_out, ze), (-7.06, v_mid, zr_w), (-7.06, v_tip_in, zr_w)])

        # SE & NE East-projecting Wings (stopped cleanly at inner gable face u_ew_in!)
        roof_plane([(u_ew_in, v_ew_o, ze), (U_JE_E, v_ew_o, ze), (0.00, v_ew_m, zr_w), (u_ew_in, v_ew_m, zr_w)])
        roof_plane([(u_ew_in, v_ew_i, ze), (U_SP_E, v_ew_i, ze), (0.00, v_ew_m, zr_w), (u_ew_in, v_ew_m, zr_w)])
        # Stepped corner triangle closing (0, v_mid)-(0, v_ew_m)-(U_JE_E, v_ew_o)-(U_JE_E, v_je)
        roof_plane([(0.00, v_mid, zr_w), (0.00, v_ew_m, zr_w), (U_JE_E, v_ew_o, ze), (U_JE_E, v_je, ze)])

        # Central Spine North/South Segments between Central Cross-Gable (v = ±6.58) and Wing Valleys
        v_cg_e = sgn * V_BOW      # ±6.58
        v_cg_r = sgn * 1.22       # where spine ridge meets cross-gable slope
        roof_plane([(U_SP_W, v_cg_e, ze), (U_SP_W, v_in, ze), (0.00, v_mid, zr_w), (0.00, v_cg_r, zr_s)])
        roof_plane([(U_SP_E, v_cg_e, ze), (U_SP_E, v_ew_i, ze), (0.00, v_ew_m, zr_w), (0.00, v_cg_r, zr_s)])

        # Ridge caps along major ridges (strictly clear at T-junctions -> 0 SAT!)
        g_trim.bar_3d((u_ww_in + 0.04, v_mid, zr_w + 0.05), (-0.12, v_mid, zr_w + 0.05), 0.09, 0.05, "dark_bronze")
        g_trim.bar_3d((-7.06, v_tip_in - sgn * 0.04, zr_w + 0.05), (-7.06, v_mid + sgn * 0.12, zr_w + 0.05), 0.09, 0.05, "dark_bronze")
        g_trim.bar_3d((+0.12, v_ew_m, zr_w + 0.05), (u_ew_in - 0.04, v_ew_m, zr_w + 0.05), 0.09, 0.05, "dark_bronze")
        g_trim.bar_3d((0.00, v_cg_r, zr_s + 0.05), (0.00, v_mid - sgn * 0.12, zr_w + 0.05), 0.09, 0.05, "dark_bronze")

    # 2. Central E-W Cross-Gable Roof above Twin Limestone Bows (stopped cleanly at inner bow parapet u=±5.348 -> 0 SAT!)
    roof_plane([(-5.348, -V_BOW, ze), (5.348, -V_BOW, ze), (5.348, 0.0, zr_c), (-5.348, 0.0, zr_c)])
    roof_plane([(-5.348, +V_BOW, ze), (5.348, +V_BOW, ze), (5.348, 0.0, zr_c), (-5.348, 0.0, zr_c)])
    g_trim.bar_3d((-5.30, 0.0, zr_c + 0.05), (5.30, 0.0, zr_c + 0.05), 0.09, 0.05, "dark_bronze")

    # 3. ALL 8 Brick Gable End Parapets + Limestone Stringcourses + Limestone Raking Copings + Slit Windows!
    add_gable_parapet_end(g_roof, g_trim, g_glass, "V", U_WW_W, -1, -V_WW_OUT, -V_WW_IN, Z_EAVE, zr_w, True)   # SW West gable
    add_gable_parapet_end(g_roof, g_trim, g_glass, "V", U_WW_W, -1, +V_WW_IN, +V_WW_OUT, Z_EAVE, zr_w, True)   # NW West gable
    add_gable_parapet_end(g_roof, g_trim, g_glass, "V", U_EW_E, +1, -V_EW_OUT, -V_EW_IN, Z_EAVE, zr_w, True)   # SE East gable
    add_gable_parapet_end(g_roof, g_trim, g_glass, "V", U_EW_E, +1, +V_EW_IN, +V_EW_OUT, Z_EAVE, zr_w, True)   # NE East gable
    add_gable_parapet_end(g_roof, g_trim, g_glass, "U", -V_NS_OUT, -1, U_NS_W, U_NS_E, Z_EAVE, zr_w, True)     # South gable
    add_gable_parapet_end(g_roof, g_trim, g_glass, "U", +V_NS_OUT, +1, U_NS_W, U_NS_E, Z_EAVE, zr_w, True)     # North gable
    add_gable_parapet_end(g_roof, g_trim, g_glass, "V", -5.72, -1, -V_BOW, +V_BOW, Z_EAVE, zr_c, True)         # West Bow gable
    add_gable_parapet_end(g_roof, g_trim, g_glass, "V", +5.72, +1, -V_BOW, +V_BOW, Z_EAVE, zr_c, True)         # East Bow gable

    # 4. Dark-Bronze Exterior Corner Downspouts (iconic vertical dark pipes on wing corners in Purdue 2009 photo!)
    downspouts = [
        (U_WW_W + 0.16, -V_WW_IN + 0.08), (U_WW_W + 0.16, +V_WW_IN - 0.08),
        (U_SP_W - 0.08, -V_WW_IN + 0.08), (U_SP_W - 0.08, +V_WW_IN - 0.08),
        (U_EW_E - 0.16, -V_EW_IN + 0.08), (U_EW_E - 0.16, +V_EW_IN - 0.08),
        (U_SP_E + 0.08, -V_EW_IN + 0.08), (U_SP_E + 0.08, +V_EW_IN - 0.08),
        (U_NS_W - 0.08, -V_WW_OUT - 0.08), (U_NS_W - 0.08, +V_WW_OUT + 0.08),
        (U_NS_E + 0.08, -V_NS_OUT + 0.16), (U_NS_E + 0.08, +V_NS_OUT - 0.16),
    ]
    for du, dv in downspouts:
        g_trim.box(du - 0.055, du + 0.055, dv - 0.055, dv + 0.055, 0.35, Z_EAVE - 0.25, "dark_bronze")
        # Catch box at eave strictly above shaft
        g_trim.box(du - 0.11, du + 0.11, dv - 0.11, dv + 0.11, Z_EAVE - 0.24, Z_EAVE - 0.02, "dark_bronze")


def _add_leaf_frond(mb: MeshBuilder, p_base, p_tip, half_w: float, mat_key: str):
    q0, q1 = Vector(p_base), Vector(p_tip)
    d = q1 - q0
    L = d.length
    if L < 1e-4:
        return
    dn = d / L
    ref = Vector((0.0, 0.0, 1.0)) if abs(dn.z) < 0.90 else Vector((1.0, 0.0, 0.0))
    s = dn.cross(ref).normalized() * half_w
    u = s.cross(dn).normalized() * (half_w * 0.22)
    pm = q0 + d * 0.45 + u
    pl, pr = pm - s, pm + s
    mb.quad((q0.x, q0.y, q0.z), (pr.x, pr.y, pr.z), (q1.x, q1.y, q1.z), (pl.x, pl.y, pl.z), mat_key)


def add_organic_shrub(mb: MeshBuilder, cu: float, cv: float, z0: float, r: float = 0.62, h: float = 0.80, seed: int = 0):
    """Lush organic evergreen boxwood hedge shrub composed of multi-lobe organically displaced leafy clusters (0 cartoon spheres, 0 SAT!)."""
    mb.cylinder(cu, cv, z0 + 0.01, z0 + h * 0.40, r * 0.11, "walnut", segs=8)
    lobe_mats = ("shrub_dark", "shrub_olive", "leaf_bright")
    mb.leafy_clump(cu, cv, z0 + h * 0.54, r * 0.72, r * 0.70, h * 0.44, "shrub_dark", seed=seed * 7 + 1, segs=13, rings=7, amp=0.22)
    for k in range(6):
        ang = seed * 0.83 + k * (2.0 * math.pi / 6.0) + 0.18 * (k % 2)
        dist = r * (0.36 + 0.08 * ((k + seed) % 3))
        z_c = z0 + h * (0.44 + 0.14 * ((k * 2 + seed) % 3))
        rx = r * (0.42 + 0.06 * ((k + seed) % 2))
        ry = r * (0.40 + 0.05 * ((k + 1) % 2))
        rz = h * (0.30 + 0.05 * ((k + seed) % 3))
        mb.leafy_clump(cu + dist * math.cos(ang), cv + dist * math.sin(ang), z_c, rx, ry, rz,
                       lobe_mats[(k + seed) % 3], seed=seed * 17 + k * 5 + 3, segs=11, rings=6, amp=0.25)


def add_courtyard_tree(mb: MeshBuilder, cu: float, cv: float, z0: float, h: float = 6.4, r: float = 2.45, seed: int = 0):
    """Lush natural Indiana maple/oak deciduous tree w/ mulch ring, tapered trunk, diverging scaffold limbs & 30 organically sculpted broadleaf foliage tufts."""
    # Circular dark-mulch tree ring grounded cleanly on lawn (8mm proud -> 0 SAT!)
    mb.cylinder(cu, cv, z0 + 0.008, z0 + 0.065, 0.92, "mulch", segs=18)
    # Tapered woody trunk + natural root flare + upper leader
    mb.cylinder(cu, cv, z0 + 0.068, z0 + 0.58, 0.25, "walnut", segs=12, r_top=0.175, cap_bot=False)
    mb.cylinder(cu, cv, z0 + 0.56, z0 + h * 0.46, 0.175, "walnut", segs=12, r_top=0.115, cap_bot=False)
    # 8 natural diverging dark-walnut scaffold limbs visible under the lower canopy skirt
    lobe_mats = ("shrub_dark", "shrub_olive", "leaf_bright")
    for b in range(8):
        ba = seed * 0.87 + b * (2.0 * math.pi / 8.0) + 0.15 * (b % 2)
        tier = b % 2
        z_br0 = z0 + h * (0.34 + 0.06 * tier)
        rmid = r * (0.56 if tier == 0 else 0.42)
        zmid = z0 + h * (0.56 if tier == 0 else 0.74)
        p0 = (cu + 0.04 * math.cos(ba), cv + 0.04 * math.sin(ba), z_br0)
        p1 = (cu + rmid * math.cos(ba), cv + rmid * math.sin(ba), zmid)
        mb.cyl_axis(p0, p1, 0.062 if tier == 0 else 0.044, "walnut", segs=8)
        # 3 organically displaced leafy foliage bough tufts per scaffold branch (varied radii, elevations & foliage greens)
        for ci, (frac_r, dz_off, sc) in enumerate(((1.05, 0.08, 0.40), (0.72, 0.26, 0.35), (1.16, -0.14, 0.30))):
            la = ba + (ci - 1) * 0.32 + 0.09 * ((seed + b) % 3)
            cx_l = cu + rmid * frac_r * math.cos(la)
            cy_l = cv + rmid * frac_r * math.sin(la)
            cz_l = zmid + dz_off * h * 0.22
            rx_l = r * sc * (0.94 + 0.10 * ((b + ci + seed) % 3))
            ry_l = r * sc * (0.92 + 0.10 * ((b * 2 + ci) % 3))
            rz_l = r * sc * (0.66 + 0.08 * ((ci + seed) % 2))
            mb.leafy_clump(cx_l, cy_l, cz_l, rx_l, ry_l, rz_l, lobe_mats[(b + ci + seed) % 3],
                           seed=seed * 31 + b * 7 + ci + 2, segs=14, rings=8, amp=0.25)
    # 5 upper crown leafy tufts rounding the top silhouette organically
    for k in range(5):
        ka = seed * 1.1 + k * (2.0 * math.pi / 5.0)
        dr = r * (0.28 if k < 4 else 0.05)
        mb.leafy_clump(cu + dr * math.cos(ka), cv + dr * math.sin(ka), z0 + h * (0.84 + 0.05 * (k % 2)),
                       r * 0.40, r * 0.38, h * 0.16, lobe_mats[(k + seed) % 3],
                       seed=seed * 19 + k + 5, segs=14, rings=8, amp=0.24)


def build_courtyard_landscape(g_site: MeshBuilder, g_trim: MeshBuilder):
    """
    Lush landscaped East (Primary FSTC Courtyard) & West (MacArthur Dr) Courtyards matching esri_z19_fstw_aerial.jpg:
    - Smooth curved teardrop walkway loop around OPEN central green lawn (0 portal obstruction, 0 Z-fighting walk overlaps!)
    - ADA-flush ramped concrete aprons meeting BOTH East & West portal thresholds cleanly (0 raised 25cm step!)
    - Low Indiana limestone-curbed central planter, evergreen foundation hedges, organic deciduous trees, bollards & pole lamps!
    """
    def add_curved_walk(pts_uv: list[tuple[float, float]], half_w: float, z0: float = 0.008, z1: float = 0.080,
                        t0_uv: tuple[float, float] | None = None, t1_uv: tuple[float, float] | None = None):
        left, right = [], []
        n = len(pts_uv)
        for i, (pu, pv) in enumerate(pts_uv):
            if i == 0:
                du, dv = t0_uv if t0_uv is not None else (pts_uv[1][0] - pu, pts_uv[1][1] - pv)
            elif i == n - 1:
                du, dv = t1_uv if t1_uv is not None else (pu - pts_uv[i - 1][0], pv - pts_uv[i - 1][1])
            else:
                du, dv = pts_uv[i + 1][0] - pts_uv[i - 1][0], pts_uv[i + 1][1] - pts_uv[i - 1][1]
            L = math.hypot(du, dv)
            nx, ny = -dv / L, du / L
            left.append((pu + nx * half_w, pv + ny * half_w))
            right.append((pu - nx * half_w, pv - ny * half_w))
        poly = left + list(reversed(right))
        g_site.poly_prism(poly, z0, z1, "concrete")

    # 1. Primary East Courtyard (local u in [-22.20..-5.42], v in [-19.50..+19.50])
    g_site.box(-22.20, -5.42, -19.50, +19.50, -0.10, 0.00, "lawn")
    # ADA-flush entry apron smoothly ramping from portal threshold Z=0.335 down to plaza Z=0.080 over 3.2m (1:12.5 slope!)
    g_site.extrude_v([(-10.10, 0.008), (-6.92, 0.008), (-6.92, 0.338), (-7.65, 0.338), (-10.10, 0.080)], -4.40, +4.40, "concrete")
    # Plaza terrace & smooth cubic-Bezier sweeping teardrop loop matching esri_z19_fstw_aerial.jpg (0 self-fold, 8mm joints!)
    g_site.box(-11.40, -10.115, -4.40, +4.40, 0.008, 0.080, "concrete")
    p0, p1, p2, p3 = (-11.408, +2.85), (-14.60, +2.85), (-16.60, +15.80), (-19.842, +15.80)
    arc_n = []
    for bi in range(15):
        t = bi / 14.0
        mt = 1.0 - t
        bu = (mt**3)*p0[0] + 3*(mt**2)*t*p1[0] + 3*mt*(t**2)*p2[0] + (t**3)*p3[0]
        bv = (mt**3)*p0[1] + 3*(mt**2)*t*p1[1] + 3*mt*(t**2)*p2[1] + (t**3)*p3[1]
        arc_n.append((bu, bv))
    arc_s = [(u, -v) for (u, v) in arc_n]
    add_curved_walk(arc_n, half_w=1.22, z0=0.008, z1=0.080, t0_uv=(-1.0, 0.0), t1_uv=(-1.0, 0.0))
    add_curved_walk(arc_s, half_w=1.22, z0=0.008, z1=0.080, t0_uv=(-1.0, 0.0), t1_uv=(-1.0, 0.0))
    # Outer continuous courtyard promenade connecting North & South arcs cleanly along East edge (-22.15..-19.85 -> 0 dead-end!)
    g_site.box(-22.15, -19.85, -17.50, +17.50, 0.008, 0.080, "concrete")

    # Signature Low Limestone-Curbed Central Planter right in front of East Entry Portal (placed on level plaza -11.35..-10.15)
    g_site.box(-11.30, -11.12, -2.05, +2.05, 0.088, 0.42, "limestone_light")
    g_site.box(-10.22, -10.04, -2.05, +2.05, 0.088, 0.42, "limestone_light")
    g_site.box(-11.11, -10.23, -2.05, -1.87, 0.088, 0.42, "limestone_light")
    g_site.box(-11.11, -10.23, +1.87, +2.05, 0.088, 0.42, "limestone_light")
    g_site.box(-11.10, -10.24, -1.86, +1.86, 0.098, 0.38, "mulch")
    for fi, (fu, fv) in enumerate(((-10.67, -1.25), (-10.67, -0.42), (-10.67, +0.42), (-10.67, +1.25))):
        add_organic_shrub(g_site, fu, fv, 0.39, r=0.38, h=0.44, seed=fi + 3)
        g_site.leafy_clump(fu, fv, 0.72, 0.13, 0.13, 0.09, "flower_gold", seed=fi + 9, segs=10, rings=5, amp=0.22)

    # Dark-mulch foundation beds along East courtyard spine & NE/SE inner wing walls + continuous lush boxwood hedges
    for va, vb in ((-19.45, -4.55), (+4.55, +19.45)):
        g_site.box(-7.50, -5.42, va, vb, 0.016, 0.07, "mulch")
        n_sh = int((vb - va) / 0.85)
        for k in range(n_sh):
            sv = va + 0.55 + k * ((vb - va - 1.10) / max(1, n_sh - 1))
            add_organic_shrub(g_site, -6.50 + 0.08 * ((k % 3) - 1), sv, 0.075, r=0.64, h=0.82 + 0.08 * (k % 3), seed=k * 3 + (1 if va > 0 else 7))
    for v_bed in (-19.45, +17.70):
        g_site.box(-22.00, -7.52, v_bed, v_bed + 1.75, 0.016, 0.07, "mulch")
        for k in range(17):
            su = -21.40 + k * 0.82
            add_organic_shrub(g_site, su, v_bed + 0.88 + 0.08 * ((k % 3) - 1), 0.075, r=0.62, h=0.80 + 0.07 * (k % 3), seed=k * 5 + (2 if v_bed > 0 else 11))

    # 2 Flanking Organic Broadleaf Courtyard Trees in North & South lawn pockets (leaving central East portal & teardrop lawn 100% open per aerial!)
    for ti, (tu, tv, th, tr) in enumerate((
        (-11.80, +12.80, 6.4, 2.35), (-11.80, -12.80, 6.2, 2.30),
    )):
        add_courtyard_tree(g_site, tu, tv, 0.00, h=th, r=tr, seed=ti + 1)

    # Contemporary dark-bronze rectangular courtyard pole lamps & pedestrian bollards
    for pu, pv in ((-12.20, +5.40), (-12.20, -5.40), (-19.10, +15.80), (-19.10, -15.80)):
        g_trim.box(pu - 0.14, pu + 0.14, pv - 0.14, pv + 0.14, 0.018, 0.28, "concrete")
        g_trim.box(pu - 0.065, pu + 0.065, pv - 0.065, pv + 0.065, 0.288, 3.73, "dark_bronze")
        g_trim.box(pu - 0.065, pu + 0.62, pv - 0.075, pv + 0.075, 3.74, 3.85, "dark_bronze")
        g_trim.box(pu + 0.14, pu + 0.56, pv - 0.055, pv + 0.055, 3.71, 3.732, "lamp_warm")
    for bu, bv in ((-11.65, +1.50), (-11.65, -1.50), (-19.45, +5.40), (-19.45, -5.40)):
        g_trim.box(bu - 0.09, bu + 0.09, bv - 0.09, bv + 0.09, 0.088, 0.77, "dark_bronze")
        g_trim.box(bu - 0.075, bu + 0.075, bv - 0.075, bv + 0.075, 0.778, 0.872, "lamp_warm")
        g_trim.box(bu - 0.09, bu + 0.09, bv - 0.09, bv + 0.09, 0.880, 0.94, "dark_bronze")

    # 2. West Courtyard (facing MacArthur Dr: local u in [+5.42..+14.55], v in [-13.55..+13.55])
    #    ADA-flush ramped entry apron (eliminates 25cm white threshold step!) + curved walkways & lush foundation hedges!
    g_site.box(+5.42, +14.55, -13.55, +13.55, -0.10, 0.00, "lawn")
    # ADA-flush entry ramp smoothly meeting West portal threshold at Z=0.338 -> Z=0.080!
    g_site.extrude_v([(+6.92, 0.008), (+10.10, 0.008), (+10.10, 0.080), (+7.65, 0.338), (+6.92, 0.338)], -3.60, +3.60, "concrete")
    g_site.box(+10.115, +14.52, -3.60, +3.60, 0.008, 0.080, "concrete")
    # Curved West walkway branches starting strictly perpendicular to plaza edge (v=±3.608 -> 0 overlap / 0 Z-fighting!)
    add_curved_walk([(+11.80, +3.608), (+11.80, +4.95), (+12.45, +7.60), (+13.20, +10.40), (+13.50, +11.80)], half_w=1.02, z0=0.008, z1=0.080)
    add_curved_walk([(+11.80, -3.608), (+11.80, -4.95), (+12.45, -7.60), (+13.20, -10.40), (+13.50, -11.80)], half_w=1.02, z0=0.008, z1=0.080)
    for va, vb in ((-13.50, -4.35), (+4.35, +13.50)):
        g_site.box(+5.42, +7.20, va, vb, 0.016, 0.07, "mulch")
        n_sh_e = 10
        for k in range(n_sh_e):
            sv = va + 0.55 + k * ((vb - va - 1.10) / (n_sh_e - 1))
            add_organic_shrub(g_site, +6.30 + 0.08 * ((k % 3) - 1), sv, 0.075, r=0.60, h=0.78 + 0.07 * (k % 3), seed=k * 4 + 9)
    for v_bed_w in (-13.50, +11.85):
        g_site.box(+7.25, +14.20, v_bed_w, v_bed_w + 1.65, 0.016, 0.07, "mulch")
        for k in range(8):
            su = +7.75 + k * 0.85
            add_organic_shrub(g_site, su, v_bed_w + 0.82, 0.075, r=0.56, h=0.74 + 0.06 * (k % 3), seed=k * 6 + 3)
    for pu, pv in ((+10.50, +4.10), (+10.50, -4.10), (+13.90, +4.10), (+13.90, -4.10)):
        g_trim.box(pu - 0.09, pu + 0.09, pv - 0.09, pv + 0.09, 0.018, 0.77, "dark_bronze")
        g_trim.box(pu - 0.075, pu + 0.075, pv - 0.075, pv + 0.075, 0.778, 0.872, "lamp_warm")
        g_trim.box(pu - 0.09, pu + 0.09, pv - 0.09, pv + 0.09, 0.880, 0.94, "dark_bronze")


# ==============================================================================
# 5. INTERIOR ARCHITECTURE, LIGHTING, FURNITURE & SUITE BUILDERS
# ==============================================================================
def add_ceiling_fixture(g: MeshBuilder, name: str, u: float, v: float, z_clg: float,
                        power: float = 150.0, kind: str = "troffer", size: tuple[float, float] = (0.60, 1.20),
                        color: tuple[float, float, float] = (1.0, 0.94, 0.85)):
    """Physical recessed LED troffer, brushed-silver conical lobby pendant, or warm drum paired 1:1 w/ invisible Cycles AREA light."""
    sx, sy = size
    if kind == "troffer":
        g.box(u - sx * 0.5, u + sx * 0.5, v - sy * 0.5, v + sy * 0.5, z_clg - 0.048, z_clg - 0.022, "white_trim")
        g.box(u - sx * 0.44, u + sx * 0.44, v - sy * 0.44, v + sy * 0.44, z_clg - 0.062, z_clg - 0.050, "lamp_led")
        lz = z_clg - 0.095
    elif kind == "bell_pendant":
        # Authentic brushed-silver conical/bell pendant over FSTW reception desk (purdue_first_street_towers_openhouse_2009.jpg!)
        g.cylinder(u, v, z_clg - 0.045, z_clg - 0.010, 0.07, "silver_pend", 12)
        g.cylinder(u, v, z_clg - 0.72, z_clg - 0.052, 0.009, "dark_bronze", 8)
        g.cylinder(u, v, z_clg - 0.96, z_clg - 0.725, 0.14, "silver_pend", 16, r_top=0.055)
        g.cylinder(u, v, z_clg - 0.99, z_clg - 0.962, 0.12, "lamp_warm", 14)
        lz = z_clg - 1.04
    elif kind == "pendant":
        g.cylinder(u, v, z_clg - 0.042, z_clg - 0.010, 0.085, "dark_bronze", 12)
        g.cylinder(u, v, z_clg - 0.36, z_clg - 0.048, 0.013, "dark_bronze", 8)
        g.cylinder(u, v, z_clg - 0.54, z_clg - 0.365, 0.22, "lamp_warm", 16)
        lz = z_clg - 0.59
    else:  # flush drum
        g.cylinder(u, v, z_clg - 0.044, z_clg - 0.010, 0.21, "white_trim", 14)
        g.cylinder(u, v, z_clg - 0.074, z_clg - 0.046, 0.17, "lamp_warm", 14)
        lz = z_clg - 0.105
    LIGHTS_SPEC.append((name, (u, v, lz), (sx, sy), power, color))


def add_baseboard(g: MeshBuilder, axis: str, wall_face: float, out_dir: int,
                  s0: float, s1: float, z_flr: float, h: float = 0.11):
    if s1 <= s0 + 0.05:
        return
    d0, d1 = (0.008, 0.022) if out_dir > 0 else (-0.022, -0.008)
    za, zb = z_flr + 0.024, z_flr + 0.024 + h
    if axis == "U":
        g.box(s0 + 0.008, s1 - 0.008, wall_face + d0, wall_face + d1, za, zb, "white_trim")
    else:
        g.box(wall_face + d0, wall_face + d1, s0 + 0.008, s1 - 0.008, za, zb, "white_trim")


def add_framed_door(g_s: MeshBuilder, g_gl: MeshBuilder, axis: str, wall_c: float,
                    s_c: float, z0: float, w: float = 0.92, h: float = 2.12,
                    fire_vision: bool = False, room_plate: bool = True, plate_dir: int = -1,
                    open_inward: int = 0, t_wall: float = T_INT, exit_sign: bool = False):
    """Solid-core framed maple/oak door with zero-SAT bronze casing, dual chrome lever handles, room plaque & optional glowing EXIT sign."""
    hw = w * 0.5
    ft = 0.045
    # Stop jambs cleanly 8mm below full-width header (0 coplanar dark_bronze SAT overlaps!)
    if axis == "U":
        g_s.box(s_c - hw + 0.008, s_c - hw + ft, wall_c - 0.012, wall_c + t_wall + 0.012, z0 + 0.008, z0 + h - ft - 0.008, "dark_bronze")
        g_s.box(s_c + hw - ft, s_c + hw - 0.008, wall_c - 0.012, wall_c + t_wall + 0.012, z0 + 0.008, z0 + h - ft - 0.008, "dark_bronze")
        g_s.box(s_c - hw + 0.008, s_c + hw - 0.008, wall_c - 0.012, wall_c + t_wall + 0.012, z0 + h - ft, z0 + h - 0.008, "dark_bronze")
    else:
        g_s.box(wall_c - 0.012, wall_c + t_wall + 0.012, s_c - hw + 0.008, s_c - hw + ft, z0 + 0.008, z0 + h - ft - 0.008, "dark_bronze")
        g_s.box(wall_c - 0.012, wall_c + t_wall + 0.012, s_c + hw - ft, s_c + hw - 0.008, z0 + 0.008, z0 + h - ft - 0.008, "dark_bronze")
        g_s.box(wall_c - 0.012, wall_c + t_wall + 0.012, s_c - hw + 0.008, s_c + hw - 0.008, z0 + h - ft, z0 + h - 0.008, "dark_bronze")

    if room_plate:
        fdir = ("S" if plate_dir < 0 else "N") if axis == "U" else ("W" if plate_dir < 0 else "E")
        w_face = wall_c if plate_dir < 0 else (wall_c + t_wall)
        g_s.add_sign_panel(fdir, w_face, s_c + hw + 0.16, z0 + 1.48, 0.19, 0.14, "mat_room_plaque", frame_mat="dark_bronze", bezel=0.015)

    if exit_sign:
        fdir = ("S" if plate_dir < 0 else "N") if axis == "U" else ("W" if plate_dir < 0 else "E")
        w_face = wall_c if plate_dir < 0 else (wall_c + t_wall)
        g_s.add_sign_panel(fdir, w_face, s_c, z0 + h + 0.22, 0.36, 0.16, "mat_exit_sign", frame_mat="dark_bronze", bezel=0.014)

    ds0, ds1 = s_c - hw + ft + 0.008, s_c + hw - ft - 0.008
    dz0, dz1 = z0 + 0.016, z0 + h - ft - 0.010
    dm = wall_c + t_wall * 0.5
    dt = 0.022

    if open_inward != 0:
        # Swing door cleanly 38 deg ajar into room with visible maple door leaf, 2 chrome barrel hinges & brushed lever handle!
        leaf_len = ds1 - ds0
        ang = math.radians(38.0) * (1.0 if open_inward > 0 else -1.0)
        ca, sa = math.cos(ang), math.sin(ang)
        if axis == "U":
            hu = ds0 + 0.012
            hv = (wall_c + t_wall + 0.008) if open_inward > 0 else (wall_c - 0.008)
            du, dv = ca, sa
            nu, nv = -sa, ca
            poly = [
                (hu - nu * dt, hv - nv * dt),
                (hu + du * leaf_len - nu * dt, hv + dv * leaf_len - nv * dt),
                (hu + du * leaf_len + nu * dt, hv + dv * leaf_len + nv * dt),
                (hu + nu * dt, hv + nv * dt),
            ]
            g_s.poly_prism(poly, dz0, dz1, "door_wood")
            for hzh in (z0 + 0.36, z0 + 1.66):
                g_s.cylinder(hu - 0.010, hv, hzh, hzh + 0.085, 0.010, "chrome", 8)
            # Dual brushed-chrome lever handle on ajar door leaf (clearly visible from bedroom!)
            hl_s = leaf_len - 0.10
            for sg in (-1, 1):
                h_off = sg * (dt + 0.028)
                pu_c = hu + du * hl_s + nu * h_off
                pv_c = hv + dv * hl_s + nv * h_off
                g_s.cyl_axis((hu + du * hl_s + nu * sg * (dt + 0.004), hv + dv * hl_s + nv * sg * (dt + 0.004), z0 + 0.98),
                             (pu_c, pv_c, z0 + 0.98), 0.009, "chrome", 8)
                g_s.cyl_axis((pu_c, pv_c, z0 + 0.98),
                             (pu_c - du * 0.11, pv_c - dv * 0.11, z0 + 0.98), 0.010, "chrome", 8)
        else:
            hv = ds0 + 0.012
            hu = (wall_c + t_wall + 0.008) if open_inward > 0 else (wall_c - 0.008)
            du, dv = sa, ca
            nu, nv = ca, -sa
            poly = [
                (hu - nu * dt, hv - nv * dt),
                (hu + du * leaf_len - nu * dt, hv + dv * leaf_len - nv * dt),
                (hu + du * leaf_len + nu * dt, hv + dv * leaf_len + nv * dt),
                (hu + nu * dt, hv + nv * dt),
            ]
            g_s.poly_prism(poly, dz0, dz1, "door_wood")
            for hzh in (z0 + 0.36, z0 + 1.66):
                g_s.cylinder(hu, hv - 0.010, hzh, hzh + 0.085, 0.010, "chrome", 8)
        return

    def dbox(sa, sb, d_lo, d_hi, za, zb, mat):
        if axis == "U":
            g_s.box(sa, sb, dm + d_lo, dm + d_hi, za, zb, mat)
        else:
            g_s.box(dm + d_lo, dm + d_hi, sa, sb, za, zb, mat)

    if fire_vision:
        vs0, vs1 = s_c + 0.06, s_c + 0.24
        vz0, vz1 = z0 + 1.05, z0 + 1.90
        dbox(ds0, vs0, -dt, dt, dz0, dz1, "door_wood")
        dbox(vs1, ds1, -dt, dt, dz0, dz1, "door_wood")
        dbox(vs0 + 0.008, vs1 - 0.008, -dt, dt, dz0, vz0, "door_wood")
        dbox(vs0 + 0.008, vs1 - 0.008, -dt, dt, vz1, dz1, "door_wood")
        if axis == "U":
            g_gl.quad((vs0 + 0.006, dm, vz0 + 0.006), (vs1 - 0.006, dm, vz0 + 0.006),
                      (vs1 - 0.006, dm, vz1 - 0.006), (vs0 + 0.006, dm, vz1 - 0.006), "glass_int")
        else:
            g_gl.quad((dm, vs0 + 0.006, vz0 + 0.006), (dm, vs1 - 0.006, vz0 + 0.006),
                      (dm, vs1 - 0.006, vz1 - 0.006), (dm, vs0 + 0.006, vz1 - 0.006), "glass_int")
    else:
        dbox(ds0, ds1, -dt, dt, dz0, dz1, "door_wood")

    # Separate escutcheon plate, stem & horizontal lever handle cleanly (0 coplanar chrome SAT overlaps!)
    hs = ds1 - 0.10
    hz = z0 + 0.98
    for sg in (-1, 1):
        lo0, hi0 = (dt + 0.008, dt + 0.017) if sg > 0 else (-(dt + 0.017), -(dt + 0.008))
        dbox(hs - 0.026, hs + 0.026, lo0, hi0, hz - 0.030, hz + 0.030, "chrome")
        lo1, hi1 = (dt + 0.019, dt + 0.044) if sg > 0 else (-(dt + 0.044), -(dt + 0.019))
        dbox(hs - 0.009, hs + 0.009, lo1, hi1, hz - 0.009, hz + 0.009, "chrome")
        lo2, hi2 = (dt + 0.047, dt + 0.064) if sg > 0 else (-(dt + 0.064), -(dt + 0.047))
        dbox(hs - 0.125, hs + 0.012, lo2, hi2, hz - 0.013, hz + 0.013, "chrome")


def add_stair_flight(g: MeshBuilder, u0: float, u1: float, v0: float, v1: float,
                     z0: float, z1: float, run_dir: int = 1, rail_west: bool = True, rail_east: bool = True,
                     wall_rail_side: str | None = None):
    """Monolithic solid cast-in-place concrete stair flight w/ non-colliding steel guardrails & wall-mounted tubular handrails."""
    n_steps = 12
    dv = (v1 - v0) / n_steps
    dz = (z1 - z0) / n_steps
    if run_dir > 0:
        sp = [(v0, z0), (v1, z1), (v1, z1 - 0.24), (v0, z0 - 0.18)]
        st_poly = []
        for i in range(n_steps):
            st_poly.append((v0 + i * dv, z0 + i * dz))
            st_poly.append((v0 + i * dv, z0 + (i + 1) * dz))
            st_poly.append((v0 + (i + 1) * dv, z0 + (i + 1) * dz))
        st_poly.append((v1, z1 - 0.24))
        st_poly.append((v0, z0 - 0.18))
    else:
        sp = [(v1, z0), (v0, z1), (v0, z1 - 0.24), (v1, z0 - 0.18)]
        st_poly = []
        for i in range(n_steps):
            st_poly.append((v1 - i * dv, z0 + i * dz))
            st_poly.append((v1 - i * dv, z0 + (i + 1) * dz))
            st_poly.append((v1 - (i + 1) * dv, z0 + (i + 1) * dz))
        st_poly.append((v0, z1 - 0.24))
        st_poly.append((v1, z0 - 0.18))
    g.extrude_u(sp, u0 + 0.012, u0 + 0.062, "steel_dark")
    g.extrude_u(sp, u1 - 0.062, u1 - 0.012, "steel_dark")
    g.extrude_u(st_poly, u0 + 0.072, u1 - 0.072, "stair_conc")

    # Non-overshooting tubular handrails cleanly terminated at vertical newel posts (0 SAT, 0 rail collision!)
    va_r, vb_r = v0 + 0.08, v1 - 0.08
    za_r = z0 + (0.08 / (v1 - v0)) * (z1 - z0) if run_dir > 0 else z1 - (0.08 / (v1 - v0)) * (z1 - z0)
    zb_r = z1 - (0.08 / (v1 - v0)) * (z1 - z0) if run_dir > 0 else z0 + (0.08 / (v1 - v0)) * (z1 - z0)
    for flag, rx in ((rail_west, u0 + 0.037), (rail_east, u1 - 0.037)):
        if not flag:
            continue
        # Clean cylindrical top & mid handrails stopping strictly between end newel posts (0 overshoot!)
        g.cyl_axis((rx, va_r, za_r + 0.98), (rx, vb_r, zb_r + 0.98), 0.020, "dark_bronze", 8)
        g.cyl_axis((rx, va_r, za_r + 0.50), (rx, vb_r, zb_r + 0.50), 0.013, "dark_bronze", 8)
        for k in range(7):
            t = k / 6.0
            vp = va_r + t * (vb_r - va_r)
            zp = za_r + t * (zb_r - za_r)
            pr = 0.022 if k in (0, 6) else 0.012
            g.cylinder(rx, vp, zp + 0.025, zp + 0.98, pr, "dark_bronze", 8)

    # Continuous wall-mounted ADA steel tubular handrail + 3 flush wall-return brackets & rosettes (0 coplanar cap overlap!)
    if wall_rail_side in ("W", "E"):
        wx = (u0 + 0.055) if wall_rail_side == "W" else (u1 - 0.055)
        w_wall = (u0 - 0.034) if wall_rail_side == "W" else (u1 + 0.034)
        w_ros  = (u0 - 0.020) if wall_rail_side == "W" else (u1 + 0.020)
        w_stem = (u0 - 0.027) if wall_rail_side == "W" else (u1 + 0.027)
        g.cyl_axis((wx, va_r, za_r + 0.90), (wx, vb_r, zb_r + 0.90), 0.018, "dark_bronze", 8)
        for t in (0.12, 0.50, 0.88):
            vp = va_r + t * (vb_r - va_r)
            zp = za_r + t * (zb_r - za_r) + 0.90
            g.cyl_axis((wx, vp, zp), (w_stem, vp, zp), 0.010, "dark_bronze", 6)
            g.cyl_axis((w_ros, vp, zp), (w_wall, vp, zp), 0.026, "dark_bronze", 8)


def add_table(g: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float,
              h: float = 0.75, top_mat: str = "oak", leg_mat: str = "steel_dark"):
    g.box(u0, u1, v0, v1, z0 + h - 0.042, z0 + h, top_mat)
    ins = min(0.08, 0.2 * (u1 - u0), 0.2 * (v1 - v0))
    for lu in (u0 + ins, u1 - ins):
        for lv in (v0 + ins, v1 - ins):
            g.box(lu - 0.022, lu + 0.022, lv - 0.022, lv + 0.022, z0 + 0.008, z0 + h - 0.048, leg_mat)


def add_ergo_chair(g: MeshBuilder, cu: float, cv: float, z_fl: float, deg: float = 0.0, fab: str = "sofa_char"):
    """Smooth deeply-contoured ergonomic swivel task chair w/ 5-star base & rear-mounted spine (0 clipping through backrest!)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(lx, ly): return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca)
    g.cylinder(cu, cv, z_fl + 0.09, z_fl + 0.43, 0.024, "chrome", 10)
    for k in range(5):
        la = a + k * 2.0 * math.pi / 5.0
        x0, y0 = cu + 0.032 * math.cos(la), cv + 0.032 * math.sin(la)
        x1, y1 = cu + 0.24 * math.cos(la), cv + 0.24 * math.sin(la)
        g.bar_3d((x0, y0, z_fl + 0.105), (x1, y1, z_fl + 0.056), 0.013, 0.011, "chrome")
        g.cylinder(x1, y1, z_fl + 0.008, z_fl + 0.052, 0.020, "dark_bronze", 8)
    g.cylinder(cu, cv, z_fl + 0.425, z_fl + 0.450, 0.195, "steel_dark", 14)
    g.sphere(cu, cv, z_fl + 0.474, 0.228, 0.222, 0.038, fab, segs=16, rings=6)
    # Rear-mounted steel lumbar spine STRICTLY behind backrest (-0.268..-0.250 -> ZERO clipping through back!)
    bx0, by0 = pt(-0.245, 0.0)
    bx1, by1 = pt(-0.272, 0.0)
    g.bar_3d((cu, cv, z_fl + 0.432), (bx0, by0, z_fl + 0.465), 0.016, 0.011, "steel_dark")
    g.bar_3d((bx0, by0, z_fl + 0.465), (bx1, by1, z_fl + 0.640), 0.014, 0.011, "steel_dark")
    # Deeply curved 12-segment ergonomic contoured lumbar shell + rounded top bolster
    n_arc = 12
    pf, pb = [], []
    for k in range(n_arc + 1):
        t = -1.0 + 2.0 * k / n_arc
        ly = 0.215 * t
        lx = -0.222 + 0.072 * (t * t)
        pf.append(pt(lx + 0.022, ly))
        pb.append(pt(lx - 0.022, ly))
    bpoly = pf + list(reversed(pb))
    g.poly_prism(bpoly, z_fl + 0.54, z_fl + 0.87, fab)
    for s_arm in (-0.228, 0.228):
        ab, af = pt(-0.12, s_arm), pt(0.12, s_arm)
        abase = pt(-0.02, s_arm * 0.80)
        g.bar_3d((abase[0], abase[1], z_fl + 0.445), (ab[0], ab[1], z_fl + 0.635), 0.010, 0.010, "steel_dark")
        g.bar_3d((ab[0], ab[1], z_fl + 0.640), (af[0], af[1], z_fl + 0.640), 0.018, 0.013, "steel_dark")


def add_dining_chair(g: MeshBuilder, cu: float, cv: float, z_fl: float, deg: float = 0.0, fab: str = "sofa_navy"):
    """Modern collegiate cafe/study chair w/ 4 tapered steel legs, cushioned seat & deeply curved contoured backrest."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(lx, ly): return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca)
    for lx in (-0.17, 0.17):
        for ly in (-0.17, 0.17):
            p0 = pt(lx * 1.12, ly * 1.12)
            p1 = pt(lx, ly)
            g.cyl_axis((p0[0], p0[1], z_fl + 0.010), (p1[0], p1[1], z_fl + 0.435), 0.013, "steel_dark", 8)
    g.sphere(cu, cv, z_fl + 0.460, 0.218, 0.218, 0.034, fab, segs=16, rings=6)
    for ly in (-0.135, 0.135):
        p0 = pt(-0.18, ly)
        p1 = pt(-0.232, ly)
        g.cyl_axis((p0[0], p0[1], z_fl + 0.44), (p1[0], p1[1], z_fl + 0.72), 0.012, "steel_dark", 8)
    n_arc = 12
    pf, pb = [], []
    for k in range(n_arc + 1):
        t = -1.0 + 2.0 * k / n_arc
        ly = 0.21 * t
        lx = -0.215 + 0.068 * (t * t)
        pf.append(pt(lx + 0.018, ly))
        pb.append(pt(lx - 0.018, ly))
    g.poly_prism(pf + list(reversed(pb)), z_fl + 0.61, z_fl + 0.86, fab)


def add_barstool(g: MeshBuilder, u: float, v: float, z0: float):
    g.cylinder(u, v, z0 + 0.63, z0 + 0.68, 0.165, "walnut", 14)
    for k in range(4):
        ang = math.radians(45.0 + 90.0 * k)
        g.cyl_axis((u + 0.10 * math.cos(ang), v + 0.10 * math.sin(ang), z0 + 0.625),
                   (u + 0.16 * math.cos(ang), v + 0.16 * math.sin(ang), z0 + 0.012), 0.013, "steel_dark", 8)
    # Footrest bars
    for k in range(4):
        a0, a1 = math.radians(45.0 + 90.0 * k), math.radians(135.0 + 90.0 * k)
        g.cyl_axis((u + 0.14 * math.cos(a0), v + 0.14 * math.sin(a0), z0 + 0.22),
                   (u + 0.14 * math.cos(a1), v + 0.14 * math.sin(a1), z0 + 0.22), 0.009, "chrome", 8)


def add_sofa(g: MeshBuilder, cu: float, cv: float, z0: float, length: float = 2.10, depth: float = 0.86,
             facing: str = "N", fabric: str = "sofa_cognac", pillow: str = "sofa_gold"):
    """Plush beveled collegiate lounge sofa w/ walnut legs, crowned cushions, plush back pillows, soft armrests & natural square throw pillows (0 ball pillows!)."""
    hl, hd = length * 0.5, depth * 0.5

    def _square_throw_pillow(pu, pv, pz, along_u: bool, lean_sgn: float):
        """Smooth softly puffed superellipsoid cushion throw pillow (ZERO fried-egg sphere-in-box!)."""
        hw, hh, ht = 0.175, 0.165, 0.068
        # Smooth tilted puffy pillow built as a single unified rounded ellipsoid-cushion mesh
        segs_a, rings_b = 14, 7
        tilt = math.radians(14.0) * (-lean_sgn)
        ct, st = math.cos(tilt), math.sin(tilt)
        mi = g._mi(pillow)
        def _pt(x_l, y_l, z_l):
            # Subtle superellipsoid squaring on (x, z) while keeping thickness y smoothly puffed!
            if along_u:
                yr = y_l * ct - z_l * st
                zr = y_l * st + z_l * ct
                return W(pu + x_l, pv + yr, pz + zr)
            else:
                xr = x_l * ct - z_l * st
                zr = x_l * st + z_l * ct
                return W(pu + xr, pv + y_l, pz + zr)

        def _s(v, p): return math.copysign(abs(v) ** p, v)

        kb = len(g.verts)
        g.verts.append(_pt(0.0, 0.0, -hh))
        rstarts = []
        for ri in range(1, rings_b):
            phi = -0.5 * math.pi + math.pi * ri / rings_b
            cp, sp = math.cos(phi), math.sin(phi)
            rs = len(g.verts)
            rstarts.append(rs)
            for si in range(segs_a):
                th = 2.0 * math.pi * si / segs_a
                if along_u:
                    lx = hw * _s(cp * math.cos(th), 0.72)
                    ly = ht * _s(cp * math.sin(th), 0.95)
                    lz = hh * _s(sp, 0.72)
                else:
                    lx = ht * _s(cp * math.cos(th), 0.95)
                    ly = hw * _s(cp * math.sin(th), 0.72)
                    lz = hh * _s(sp, 0.72)
                g.verts.append(_pt(lx, ly, lz))
        kt = len(g.verts)
        g.verts.append(_pt(0.0, 0.0, +hh))
        r0 = rstarts[0]
        for si in range(segs_a):
            ni = (si + 1) % segs_a
            g.f_smooth.add(len(g.faces))
            g.faces.append((kb, r0 + ni, r0 + si))
            g.f_mats.append(mi)
        for ri in range(len(rstarts) - 1):
            ra, rb = rstarts[ri], rstarts[ri + 1]
            for si in range(segs_a):
                ni = (si + 1) % segs_a
                g.f_smooth.add(len(g.faces))
                g.faces.append((ra + si, ra + ni, rb + ni, rb + si))
                g.f_mats.append(mi)
        rl = rstarts[-1]
        for si in range(segs_a):
            ni = (si + 1) % segs_a
            g.f_smooth.add(len(g.faces))
            g.faces.append((rl + si, rl + ni, kt))
            g.f_mats.append(mi)

    if facing in ("N", "S"):
        sgn = +1.0 if facing == "N" else -1.0
        for lu in (cu - hl + 0.10, cu + hl - 0.10):
            for lv in (cv - hd + 0.10, cv + hd - 0.10):
                g.cylinder(lu, lv, z0 + 0.008, z0 + 0.13, 0.022, "walnut", 10, r_top=0.032)
        g.box(cu - hl, cu + hl, cv - hd, cv + hd, z0 + 0.135, z0 + 0.285, fabric)
        cw = (length - 0.30) / 3.0
        for k in range(3):
            ca = cu - hl + 0.15 + k * cw
            cm = ca + cw * 0.5
            sv0, sv1 = (cv - hd + 0.20, cv + hd - 0.02) if facing == "N" else (cv - hd + 0.02, cv + hd - 0.20)
            # Plush beveled seat cushion + tailored rectangular back cushion (0 round balls!)
            g.box(ca + 0.016, ca + cw - 0.016, sv0, sv1, z0 + 0.294, z0 + 0.435, fabric)
            g.box(ca + 0.034, ca + cw - 0.034, sv0 + 0.025, sv1 - 0.025, z0 + 0.436, z0 + 0.456, fabric)
            bc0, bc1 = (cv - hd + 0.148, cv - hd + 0.285) if facing == "N" else (cv + hd - 0.285, cv + hd - 0.148)
            g.box(ca + 0.022, ca + cw - 0.022, bc0, bc1, z0 + 0.458, z0 + 0.805, fabric)
            g.box(ca + 0.044, ca + cw - 0.044, bc0 + 0.015, bc1 - 0.015, z0 + 0.806, z0 + 0.832, fabric)
        # Soft beveled armrests with rounded top bolster
        for au in (cu - hl + 0.07, cu + hl - 0.07):
            g.box(au - 0.07, au + 0.07, cv - hd, cv + hd, z0 + 0.294, z0 + 0.61, fabric)
            g.cyl_axis((au, cv - hd + 0.04, z0 + 0.61), (au, cv + hd - 0.04, z0 + 0.61), 0.068, fabric, 10)
        # Flush lower rear panel behind cushions (clean unified silhouette, zero boxy double-ridge!)
        by0, by1 = (cv - hd, cv - hd + 0.14) if facing == "N" else (cv + hd - 0.14, cv + hd)
        g.box(cu - hl + 0.148, cu + hl - 0.148, by0, by1, z0 + 0.294, z0 + 0.75, fabric)
        py = (cv - hd + 0.335) if facing == "N" else (cv + hd - 0.335)
        for pu in (cu - hl + 0.36, cu + hl - 0.36):
            _square_throw_pillow(pu, py, z0 + 0.63, along_u=True, lean_sgn=sgn)
    else:
        sgn = +1.0 if facing == "E" else -1.0
        for lu in (cu - hd + 0.10, cu + hd - 0.10):
            for lv in (cv - hl + 0.10, cv + hl - 0.10):
                g.cylinder(lu, lv, z0 + 0.008, z0 + 0.13, 0.022, "walnut", 10, r_top=0.032)
        g.box(cu - hd, cu + hd, cv - hl, cv + hl, z0 + 0.135, z0 + 0.285, fabric)
        cw = (length - 0.30) / 3.0
        for k in range(3):
            ca = cv - hl + 0.15 + k * cw
            cm = ca + cw * 0.5
            su0, su1 = (cu - hd + 0.20, cu + hd - 0.02) if facing == "E" else (cu - hd + 0.02, cu + hd - 0.20)
            g.box(su0, su1, ca + 0.016, ca + cw - 0.016, z0 + 0.294, z0 + 0.435, fabric)
            g.box(su0 + 0.025, su1 - 0.025, ca + 0.034, ca + cw - 0.034, z0 + 0.436, z0 + 0.456, fabric)
            bc0, bc1 = (cu - hd + 0.148, cu - hd + 0.285) if facing == "E" else (cu + hd - 0.285, cu + hd - 0.148)
            g.box(bc0, bc1, ca + 0.022, ca + cw - 0.022, z0 + 0.458, z0 + 0.805, fabric)
            g.box(bc0 + 0.015, bc1 - 0.015, ca + 0.044, ca + cw - 0.044, z0 + 0.806, z0 + 0.832, fabric)
        for av in (cv - hl + 0.07, cv + hl - 0.07):
            g.box(cu - hd, cu + hd, av - 0.07, av + 0.07, z0 + 0.294, z0 + 0.61, fabric)
            g.cyl_axis((cu - hd + 0.04, av, z0 + 0.61), (cu + hd - 0.04, av, z0 + 0.61), 0.068, fabric, 10)
        bx0, bx1 = (cu - hd, cu - hd + 0.14) if facing == "E" else (cu + hd - 0.14, cu + hd)
        g.box(bx0, bx1, cv - hl + 0.148, cv + hl - 0.148, z0 + 0.294, z0 + 0.75, fabric)
        px = (cu - hd + 0.335) if facing == "E" else (cu + hd - 0.335)
        for pv in (cv - hl + 0.36, cv + hl - 0.36):
            _square_throw_pillow(px, pv, z0 + 0.63, along_u=False, lean_sgn=sgn)


def add_potted_ficus(g: MeshBuilder, cu: float, cv: float, z_fl: float, pot_r: float = 0.26, pot_h: float = 0.52, tree_h: float = 1.55):
    g.cylinder(cu, cv, z_fl + 0.008, z_fl + pot_h - 0.04, pot_r * 0.74, "pot_ceramic", 14, r_top=pot_r * 0.98)
    g.cylinder(cu, cv, z_fl + pot_h - 0.038, z_fl + pot_h, pot_r * 1.03, "pot_ceramic", 14)
    g.cylinder(cu, cv, z_fl + pot_h - 0.045, z_fl + pot_h - 0.012, pot_r * 0.86, "mulch", 12)
    z0 = z_fl + pot_h - 0.008
    branches = [
        ((cu, cv, z0), (cu + 0.04, cv + 0.03, z0 + tree_h * 0.56)),
        ((cu - 0.02, cv, z0 + 0.08), (cu - 0.22, cv - 0.13, z0 + tree_h * 0.44)),
        ((cu + 0.02, cv - 0.02, z0 + 0.10), (cu + 0.24, cv - 0.11, z0 + tree_h * 0.42)),
        ((cu, cv + 0.02, z0 + 0.14), (cu - 0.11, cv + 0.22, z0 + tree_h * 0.48)),
    ]
    for bi, (pa, pb) in enumerate(branches):
        g.bar_3d(pa, pb, 0.015 if bi == 0 else 0.011, 0.015 if bi == 0 else 0.011, "walnut")
        pm = (0.35 * pa[0] + 0.65 * pb[0], 0.35 * pa[1] + 0.65 * pb[1], 0.35 * pa[2] + 0.65 * pb[2])
        for ki in range(8):
            ang = bi * 1.15 + ki * (2.0 * math.pi / 8.0)
            orig = pb if ki < 5 else pm
            rl = 0.22 + 0.05 * ((ki + bi) % 3)
            dz = 0.15 - 0.045 * (ki % 4)
            tip = (orig[0] + rl * math.cos(ang), orig[1] + rl * math.sin(ang), orig[2] + dz)
            _add_leaf_frond(g, orig, tip, 0.078, "leaf_bright" if (ki + bi) % 2 == 0 else "shrub_olive")


def add_bookcase(g: MeshBuilder, u: float, v: float, z0: float, width: float = 1.25, facing: str = "S", h: float = 1.80):
    hw, d = width * 0.5, 0.32
    bcols = ("book_red", "book_blue", "book_gold", "book_green")
    if facing in ("S", "N"):
        v0, v1 = (v - d, v - 0.012) if facing == "S" else (v + 0.012, v + d)
        bv0, bv1 = (v1 - 0.024, v1) if facing == "S" else (v0, v0 + 0.024)
        g.box(u - hw, u - hw + 0.028, v0, v1, z0 + 0.008, z0 + h, "oak")
        g.box(u + hw - 0.028, u + hw, v0, v1, z0 + 0.008, z0 + h, "oak")
        g.box(u - hw + 0.032, u + hw - 0.032, bv0, bv1, z0 + 0.008, z0 + h, "oak")
        for k in range(5):
            sz = z0 + 0.08 + k * ((h - 0.12) / 4.0)
            sv0, sv1 = (v0, bv0 - 0.006) if facing == "S" else (bv1 + 0.006, v1)
            g.box(u - hw + 0.032, u + hw - 0.032, sv0, sv1, sz, sz + 0.026, "oak")
            if k < 4:
                nb = max(4, int((width - 0.14) / 0.13))
                bw = (width - 0.14) / nb
                for bi in range(nb):
                    bu0 = u - hw + 0.07 + bi * bw + 0.008
                    bu1 = bu0 + bw - 0.018
                    bh = 0.22 + 0.06 * ((bi + k) % 3) / 2.0
                    g.box(bu0, bu1, sv0 + 0.03, sv1 - 0.02, sz + 0.032, sz + 0.032 + bh, bcols[(bi + k) % 4])
    else:
        u0, u1 = (u - d, u - 0.012) if facing == "W" else (u + 0.012, u + d)
        bu0, bu1 = (u1 - 0.024, u1) if facing == "W" else (u0, u0 + 0.024)
        g.box(u0, u1, v - hw, v - hw + 0.028, z0 + 0.008, z0 + h, "oak")
        g.box(u0, u1, v + hw - 0.028, v + hw, z0 + 0.008, z0 + h, "oak")
        g.box(bu0, bu1, v - hw + 0.032, v + hw - 0.032, z0 + 0.008, z0 + h, "oak")
        for k in range(5):
            sz = z0 + 0.08 + k * ((h - 0.12) / 4.0)
            su0, su1 = (u0, bu0 - 0.006) if facing == "W" else (bu1 + 0.006, u1)
            g.box(su0, su1, v - hw + 0.032, v + hw - 0.032, sz, sz + 0.026, "oak")
            if k < 4:
                nb = max(4, int((width - 0.14) / 0.13))
                bw = (width - 0.14) / nb
                for bi in range(nb):
                    bv0 = v - hw + 0.07 + bi * bw + 0.008
                    bv1 = bv0 + bw - 0.018
                    bh = 0.22 + 0.06 * ((bi + k) % 3) / 2.0
                    g.box(su0 + 0.03, su1 - 0.02, bv0, bv1, sz + 0.032, sz + 0.032 + bh, bcols[(bi + k) % 4])


def add_toilet(g: MeshBuilder, u: float, v: float, z0: float, facing: str = "S"):
    """Detailed porcelain flush toilet w/ contoured tank lid, prominent chrome front flush lever & escutcheon."""
    if facing == "S":
        g.box(u - 0.20, u + 0.20, v - 0.22, v - 0.02, z0 + 0.42, z0 + 0.76, "porcelain")
        g.box(u - 0.215, u + 0.215, v - 0.232, v - 0.014, z0 + 0.766, z0 + 0.798, "porcelain")
        # Front-left chrome flush lever + escutcheon cleanly visible from room!
        g.cylinder(u + 0.14, v - 0.236, z0 + 0.68, z0 + 0.72, 0.015, "chrome", 8)
        g.box(u + 0.06, u + 0.15, v - 0.258, v - 0.240, z0 + 0.692, z0 + 0.712, "chrome")
        g.cylinder(u, v - 0.37, z0 + 0.008, z0 + 0.38, 0.12, "porcelain", 14, r_top=0.185)
        g.cylinder(u, v - 0.39, z0 + 0.386, z0 + 0.425, 0.195, "porcelain", 14)
        g.cylinder(u, v - 0.39, z0 + 0.430, z0 + 0.448, 0.185, "white_trim", 14)
    elif facing == "N":
        g.box(u - 0.20, u + 0.20, v + 0.02, v + 0.22, z0 + 0.42, z0 + 0.76, "porcelain")
        g.box(u - 0.215, u + 0.215, v + 0.014, v + 0.232, z0 + 0.766, z0 + 0.798, "porcelain")
        # Front-left chrome flush lever + escutcheon (clearly visible on tank front!)
        g.cyl_axis((u - 0.14, v + 0.224, z0 + 0.70), (u - 0.14, v + 0.246, z0 + 0.70), 0.014, "chrome", 8)
        g.box(u - 0.15, u - 0.06, v + 0.242, v + 0.260, z0 + 0.692, z0 + 0.712, "chrome")
        g.cylinder(u, v + 0.37, z0 + 0.008, z0 + 0.38, 0.12, "porcelain", 14, r_top=0.185)
        g.cylinder(u, v + 0.39, z0 + 0.386, z0 + 0.425, 0.195, "porcelain", 14)
        g.cylinder(u, v + 0.39, z0 + 0.430, z0 + 0.448, 0.185, "white_trim", 14)
    elif facing == "E":
        g.box(u + 0.02, u + 0.22, v - 0.20, v + 0.20, z0 + 0.42, z0 + 0.76, "porcelain")
        g.box(u + 0.014, u + 0.232, v - 0.215, v + 0.215, z0 + 0.766, z0 + 0.798, "porcelain")
        g.cyl_axis((u + 0.224, v + 0.14, z0 + 0.70), (u + 0.246, v + 0.14, z0 + 0.70), 0.014, "chrome", 8)
        g.box(u + 0.242, u + 0.260, v + 0.06, v + 0.15, z0 + 0.692, z0 + 0.712, "chrome")
        g.cylinder(u + 0.37, v, z0 + 0.008, z0 + 0.38, 0.12, "porcelain", 14, r_top=0.185)
        g.cylinder(u + 0.39, v, z0 + 0.386, z0 + 0.425, 0.195, "porcelain", 14)
        g.cylinder(u + 0.39, v, z0 + 0.430, z0 + 0.448, 0.185, "white_trim", 14)
    else:
        g.box(u - 0.22, u - 0.02, v - 0.20, v + 0.20, z0 + 0.42, z0 + 0.76, "porcelain")
        g.box(u - 0.232, u - 0.014, v - 0.215, v + 0.215, z0 + 0.766, z0 + 0.798, "porcelain")
        g.cyl_axis((u - 0.246, v - 0.14, z0 + 0.70), (u - 0.224, v - 0.14, z0 + 0.70), 0.014, "chrome", 8)
        g.box(u - 0.260, u - 0.242, v - 0.15, v - 0.06, z0 + 0.692, z0 + 0.712, "chrome")
        g.cylinder(u - 0.37, v, z0 + 0.008, z0 + 0.38, 0.12, "porcelain", 14, r_top=0.185)
        g.cylinder(u - 0.39, v, z0 + 0.386, z0 + 0.425, 0.195, "porcelain", 14)
        g.cylinder(u - 0.39, v, z0 + 0.430, z0 + 0.448, 0.185, "white_trim", 14)


def add_vanity_sink(g: MeshBuilder, axis: str, wall_c: float, s0: float, s1: float, z0: float,
                    out_dir: int, n_sinks: int = 1, h: float = 0.86, mirror: bool = True):
    d = 0.54
    c0, c1 = (wall_c + 0.012, wall_c + d) if out_dir > 0 else (wall_c - d, wall_c - 0.012)
    sb_w = min(0.40, (s1 - s0) * 0.68 / max(1, n_sinks))
    sink_cs = [s0 + (s1 - s0) * (k + 0.5) / n_sinks for k in range(n_sinks)]
    cuts = sorted(set([s0, s1] + [x for sc in sink_cs for x in (sc - sb_w * 0.5, sc + sb_w * 0.5)]))

    if axis == "U":
        # Grounded recessed dark-bronze architectural toe-kick plinth (0 floating cabinets anywhere!)
        tk0, tk1 = (c0, c1 - 0.055) if out_dir > 0 else (c0 + 0.055, c1)
        g.box(s0 + 0.010, s1 - 0.010, tk0, tk1, z0 + 0.004, z0 + 0.084, "dark_bronze")
        g.box(s0, s1, c0, c1, z0 + 0.09, z0 + h - 0.175, "oak")
        # Front & back apron strips + flush left/right end panels strictly outside recessed porcelain sink basin (0 SAT, 0 corner notch!)
        g.box(s0, s1, c0, c0 + 0.05, z0 + h - 0.168, z0 + h - 0.048, "oak")
        g.box(s0, s1, c1 - 0.05, c1, z0 + h - 0.168, z0 + h - 0.048, "oak")
        g.box(s0, s0 + 0.04, c0 + 0.058, c1 - 0.058, z0 + h - 0.168, z0 + h - 0.048, "oak")
        g.box(s1 - 0.04, s1, c0 + 0.058, c1 - 0.058, z0 + h - 0.168, z0 + h - 0.048, "oak")
        n_dr = max(2, int((s1 - s0) / 0.58))
        dw = (s1 - s0) / n_dr
        pf0, pf1 = (c1 + 0.008, c1 + 0.020) if out_dir > 0 else (c0 - 0.020, c0 - 0.008)
        for di in range(n_dr):
            da = s0 + di * dw
            if di > 0:
                g.box(da - 0.006, da + 0.006, pf0, pf1, z0 + 0.11, z0 + h - 0.18, "dark_bronze")
            pu = da + (0.14 if di % 2 == 1 else (dw - 0.14))
            g.box(pu - 0.008, pu + 0.008, pf0, pf1, z0 + h - 0.34, z0 + h - 0.20, "chrome")
        for i in range(len(cuts) - 1):
            a, b = cuts[i], cuts[i + 1]
            if b - a < 0.01:
                continue
            mid = 0.5 * (a + b)
            if not any(abs(mid - sc) < sb_w * 0.48 for sc in sink_cs):
                g.box(a, b, c0, c1, z0 + h - 0.042, z0 + h, "quartz")
            else:
                bc0, bc1 = c0 + 0.10, c1 - 0.08
                g.box(a, b, c0, bc0, z0 + h - 0.042, z0 + h, "quartz")
                g.box(a, b, bc1, c1, z0 + h - 0.042, z0 + h, "quartz")
                # Complete watertight 5-sided recessed white porcelain undermount sink basin (0 horizontal gap, 0 corner slits!) + chrome drain!
                g.box(a - 0.004, b + 0.004, bc0 - 0.004, bc1 + 0.004, z0 + h - 0.160, z0 + h - 0.132, "porcelain")
                g.box(a - 0.004, a + 0.024, bc0 - 0.004, bc1 + 0.004, z0 + h - 0.131, z0 + h - 0.043, "porcelain")
                g.box(b - 0.024, b + 0.004, bc0 - 0.004, bc1 + 0.004, z0 + h - 0.131, z0 + h - 0.043, "porcelain")
                g.box(a + 0.025, b - 0.025, bc0 - 0.004, bc0 + 0.024, z0 + h - 0.131, z0 + h - 0.043, "porcelain")
                g.box(a + 0.025, b - 0.025, bc1 - 0.024, bc1 + 0.004, z0 + h - 0.131, z0 + h - 0.043, "porcelain")
                g.cylinder(mid, 0.5 * (bc0 + bc1), z0 + h - 0.130, z0 + h - 0.122, 0.028, "chrome", 10)
        for sc in sink_cs:
            fv = (c0 + 0.055) if out_dir > 0 else (c1 - 0.055)
            g.cylinder(sc, fv, z0 + h + 0.008, z0 + h + 0.195, 0.015, "chrome", 10)
            g.cyl_axis((sc, fv, z0 + h + 0.195), (sc, fv + out_dir * 0.075, z0 + h + 0.228), 0.011, "chrome", 8)
            g.cyl_axis((sc, fv + out_dir * 0.075, z0 + h + 0.228), (sc, fv + out_dir * 0.135, z0 + h + 0.175), 0.011, "chrome", 8)
            g.cylinder(sc, fv + out_dir * 0.135, z0 + h + 0.145, z0 + h + 0.178, 0.011, "chrome", 8)
        if mirror:
            m0, m1 = (wall_c + 0.012, wall_c + 0.034) if out_dir > 0 else (wall_c - 0.034, wall_c - 0.012)
            g.box(s0 + 0.06, s1 - 0.06, m0, m1, z0 + h + 0.18, z0 + h + 1.08, "mirror")
    else:
        tk0, tk1 = (c0, c1 - 0.055) if out_dir > 0 else (c0 + 0.055, c1)
        g.box(tk0, tk1, s0 + 0.010, s1 - 0.010, z0 + 0.004, z0 + 0.084, "dark_bronze")
        g.box(c0, c1, s0, s1, z0 + 0.09, z0 + h - 0.175, "oak")
        g.box(c0, c0 + 0.05, s0, s1, z0 + h - 0.168, z0 + h - 0.048, "oak")
        g.box(c1 - 0.05, c1, s0, s1, z0 + h - 0.168, z0 + h - 0.048, "oak")
        g.box(c0 + 0.058, c1 - 0.058, s0, s0 + 0.04, z0 + h - 0.168, z0 + h - 0.048, "oak")
        g.box(c0 + 0.058, c1 - 0.058, s1 - 0.04, s1, z0 + h - 0.168, z0 + h - 0.048, "oak")
        n_dr = max(2, int((s1 - s0) / 0.58))
        dw = (s1 - s0) / n_dr
        pf0, pf1 = (c1 + 0.008, c1 + 0.020) if out_dir > 0 else (c0 - 0.020, c0 - 0.008)
        for di in range(n_dr):
            da = s0 + di * dw
            if di > 0:
                g.box(pf0, pf1, da - 0.006, da + 0.006, z0 + 0.11, z0 + h - 0.18, "dark_bronze")
            pv = da + (0.14 if di % 2 == 1 else (dw - 0.14))
            g.box(pf0, pf1, pv - 0.008, pv + 0.008, z0 + h - 0.34, z0 + h - 0.20, "chrome")
        for i in range(len(cuts) - 1):
            a, b = cuts[i], cuts[i + 1]
            if b - a < 0.01:
                continue
            mid = 0.5 * (a + b)
            if not any(abs(mid - sc) < sb_w * 0.48 for sc in sink_cs):
                g.box(c0, c1, a, b, z0 + h - 0.042, z0 + h, "quartz")
            else:
                bc0, bc1 = c0 + 0.10, c1 - 0.08
                g.box(c0, bc0, a, b, z0 + h - 0.042, z0 + h, "quartz")
                g.box(bc1, c1, a, b, z0 + h - 0.042, z0 + h, "quartz")
                g.box(bc0 - 0.004, bc1 + 0.004, a - 0.004, b + 0.004, z0 + h - 0.160, z0 + h - 0.132, "porcelain")
                g.box(bc0 - 0.004, bc1 + 0.004, a - 0.004, a + 0.024, z0 + h - 0.131, z0 + h - 0.043, "porcelain")
                g.box(bc0 - 0.004, bc1 + 0.004, b - 0.024, b + 0.004, z0 + h - 0.131, z0 + h - 0.043, "porcelain")
                g.box(bc0 - 0.004, bc0 + 0.024, a + 0.025, b - 0.025, z0 + h - 0.131, z0 + h - 0.043, "porcelain")
                g.box(bc1 - 0.024, bc1 + 0.004, a + 0.025, b - 0.025, z0 + h - 0.131, z0 + h - 0.043, "porcelain")
                g.cylinder(0.5 * (bc0 + bc1), mid, z0 + h - 0.130, z0 + h - 0.122, 0.028, "chrome", 10)
        for sc in sink_cs:
            fu = (c0 + 0.055) if out_dir > 0 else (c1 - 0.055)
            g.cylinder(fu, sc, z0 + h + 0.008, z0 + h + 0.195, 0.015, "chrome", 10)
            g.cyl_axis((fu, sc, z0 + h + 0.195), (fu + out_dir * 0.075, sc, z0 + h + 0.228), 0.011, "chrome", 8)
            g.cyl_axis((fu + out_dir * 0.075, sc, z0 + h + 0.228), (fu + out_dir * 0.135, sc, z0 + h + 0.175), 0.011, "chrome", 8)
            g.cylinder(fu + out_dir * 0.135, sc, z0 + h + 0.145, z0 + h + 0.178, 0.011, "chrome", 8)
        if mirror:
            m0, m1 = (wall_c + 0.012, wall_c + 0.034) if out_dir > 0 else (wall_c - 0.034, wall_c - 0.012)
            g.box(m0, m1, s0 + 0.06, s1 - 0.06, z0 + h + 0.18, z0 + h + 1.08, "mirror")


def add_washer_dryer(g: MeshBuilder, g_igl: MeshBuilder, axis: str, wall_back: float, s_c: float, z0: float, out_dir: int = 1):
    """Commercial stainless front-load washer/dryer w/ transparent glass drum door, recessed stainless tumbling drum, bezel, drawer & dial."""
    d, hw = 0.72, 0.35
    if axis == "V":
        # Back along wall_back (U), facing +/-U
        u0, u1 = (wall_back, wall_back + d) if out_dir > 0 else (wall_back - d, wall_back)
        fu = u1 if out_dir > 0 else u0
        g.box(u0, u1, s_c - hw, s_c + hw, z0 + 0.012, z0 + 0.078, "steel_dark")
        g.box(u0, u1, s_c - hw, s_c + hw, z0 + 0.086, z0 + 0.98, "stainless")
        f0, f1 = (fu + 0.008, fu + 0.024) if out_dir > 0 else (fu - 0.024, fu - 0.008)
        fd0, fd1 = (fu + 0.030, fu + 0.042) if out_dir > 0 else (fu - 0.042, fu - 0.030)
        g.box(f0, f1, s_c - hw + 0.02, s_c + hw - 0.02, z0 + 0.80, z0 + 0.96, "steel_dark")
        g.box(fd0, fd1, s_c - hw + 0.04, s_c - 0.11, z0 + 0.83, z0 + 0.93, "white_trim")
        g.cyl_axis((fu + out_dir * 0.026, s_c + 0.04, z0 + 0.88), (fu + out_dir * 0.048, s_c + 0.04, z0 + 0.88), 0.030, "chrome", 10)
        # Outer chrome bezel ring (16-segment hollow ring) + dark recessed interior drum + clear circular glass door!
        r_out, r_in = 0.225, 0.168
        for k in range(16):
            a0 = 2.0 * math.pi * k / 16.0
            a1 = 2.0 * math.pi * (k + 1) / 16.0
            am = 0.5 * (a0 + a1)
            rm = 0.5 * (r_out + r_in)
            g.cyl_axis((fu + out_dir * 0.026, s_c + rm * math.cos(a0), z0 + 0.45 + rm * math.sin(a0)),
                       (fu + out_dir * 0.026, s_c + rm * math.cos(a1), z0 + 0.45 + rm * math.sin(a1)), 0.028, "chrome", 8)
        # Dark-cavity interior drum + brushed-stainless inner tumbling cylinder clearly visible through clear glass door!
        g.cyl_axis((fu + out_dir * 0.004, s_c, z0 + 0.45), (fu + out_dir * 0.014, s_c, z0 + 0.45), r_in, "steel_dark", 16)
        g.cyl_axis((fu + out_dir * 0.016, s_c, z0 + 0.45), (fu + out_dir * 0.022, s_c, z0 + 0.45), r_in * 0.72, "stainless", 14)
        # Clear circular glass porthole quad/octadecagon in g_igl
        gx = fu + out_dir * 0.046
        pts_gl = [(gx, s_c + r_in * math.cos(2.0 * math.pi * k / 16.0), z0 + 0.45 + r_in * math.sin(2.0 * math.pi * k / 16.0)) for k in range(16)]
        if out_dir < 0:
            pts_gl = list(reversed(pts_gl))
        g_igl.poly(pts_gl, "glass_int")
    else:
        # Back along wall_back (V), facing +/-V
        v0, v1 = (wall_back, wall_back + d) if out_dir > 0 else (wall_back - d, wall_back)
        fv = v1 if out_dir > 0 else v0
        g.box(s_c - hw, s_c + hw, v0, v1, z0 + 0.012, z0 + 0.078, "steel_dark")
        g.box(s_c - hw, s_c + hw, v0, v1, z0 + 0.086, z0 + 0.98, "stainless")
        f0, f1 = (fv + 0.008, fv + 0.024) if out_dir > 0 else (fv - 0.024, fv - 0.008)
        fd0, fd1 = (fv + 0.030, fv + 0.042) if out_dir > 0 else (fv - 0.042, fv - 0.030)
        g.box(s_c - hw + 0.02, s_c + hw - 0.02, f0, f1, z0 + 0.80, z0 + 0.96, "steel_dark")
        g.box(s_c - hw + 0.04, s_c - 0.11, fd0, fd1, z0 + 0.83, z0 + 0.93, "white_trim")
        g.cyl_axis((s_c + 0.04, fv + out_dir * 0.026, z0 + 0.88), (s_c + 0.04, fv + out_dir * 0.048, z0 + 0.88), 0.030, "chrome", 10)
        r_out, r_in = 0.225, 0.168
        for k in range(16):
            a0 = 2.0 * math.pi * k / 16.0
            a1 = 2.0 * math.pi * (k + 1) / 16.0
            rm = 0.5 * (r_out + r_in)
            g.cyl_axis((s_c + rm * math.cos(a0), fv + out_dir * 0.026, z0 + 0.45 + rm * math.sin(a0)),
                       (s_c + rm * math.cos(a1), fv + out_dir * 0.026, z0 + 0.45 + rm * math.sin(a1)), 0.028, "chrome", 8)
        g.cyl_axis((s_c, fv + out_dir * 0.004, z0 + 0.45), (s_c, fv + out_dir * 0.014, z0 + 0.45), r_in, "steel_dark", 16)
        g.cyl_axis((s_c, fv + out_dir * 0.016, z0 + 0.45), (s_c, fv + out_dir * 0.022, z0 + 0.45), r_in * 0.72, "stainless", 14)
        gy = fv + out_dir * 0.046
        pts_gl = [(s_c + r_in * math.cos(2.0 * math.pi * k / 16.0), gy, z0 + 0.45 + r_in * math.sin(2.0 * math.pi * k / 16.0)) for k in range(16)]
        if out_dir > 0:
            pts_gl = list(reversed(pts_gl))
        g_igl.poly(pts_gl, "glass_int")


def add_workstation_monitor(g: MeshBuilder, cu: float, cv: float, z_desk: float, facing: str = "W",
                            w: float = 0.54, h: float = 0.32, double_sided: bool = False):
    """Grounded dark-steel monitor w/ weighted base, vertical stand, sleek bezel, crisp packed Purdue Brightspace UI, keyboard & mouse!"""
    # Base plate + vertical stand
    g.box(cu - 0.11, cu + 0.11, cv - 0.11, cv + 0.11, z_desk + 0.006, z_desk + 0.024, "steel_dark")
    g.box(cu - 0.024, cu + 0.024, cv - 0.024, cv + 0.024, z_desk + 0.028, z_desk + 0.145, "steel_dark")
    zc = z_desk + 0.150 + h * 0.5
    if facing in ("W", "E"):
        g.box(cu - 0.022, cu + 0.022, cv - w * 0.5, cv + w * 0.5, zc - h * 0.5, zc + h * 0.5, "steel_dark")
        faces = ("W", "E") if double_sided else (facing,)
        for fdir in faces:
            sgn = -1.0 if fdir == "W" else +1.0
            g.add_sign_panel(fdir, cu + sgn * 0.022, cv, zc, w - 0.028, h - 0.028, "mat_monitor_ui", frame_mat=None, offset=0.008)
            # Slim keyboard & mouse on user side
            ku = cu + sgn * 0.24
            g.box(ku - 0.075, ku + 0.075, cv - 0.18, cv + 0.16, z_desk + 0.006, z_desk + 0.024, "steel_dark")
            g.box(ku - 0.048, ku + 0.048, cv + 0.20, cv + 0.27, z_desk + 0.006, z_desk + 0.028, "dark_bronze")
    else:
        g.box(cu - w * 0.5, cu + w * 0.5, cv - 0.022, cv + 0.022, zc - h * 0.5, zc + h * 0.5, "steel_dark")
        faces = ("S", "N") if double_sided else (facing,)
        for fdir in faces:
            sgn = -1.0 if fdir == "S" else +1.0
            g.add_sign_panel(fdir, cv + sgn * 0.022, cu, zc, w - 0.028, h - 0.028, "mat_monitor_ui", frame_mat=None, offset=0.008)
            kv = cv + sgn * 0.24
            g.box(cu - 0.18, cu + 0.16, kv - 0.075, kv + 0.075, z_desk + 0.006, z_desk + 0.024, "steel_dark")
            g.box(cu + 0.20, cu + 0.27, kv - 0.048, kv + 0.048, z_desk + 0.006, z_desk + 0.028, "dark_bronze")


def add_upright_piano(g: MeshBuilder, u_wall: float, v_c: float, z0: float, facing: str = "W"):
    """Gloss-black upright acoustic piano with 88-key keyboard, brass pedals, crisp printed sheet music score, bench & music stand."""
    sgn = -1.0 if facing == "W" else +1.0
    u0, u1 = (u_wall - 0.42, u_wall - 0.04) if facing == "W" else (u_wall + 0.04, u_wall + 0.42)
    ku0, ku1 = (u_wall - 0.68, u_wall - 0.428) if facing == "W" else (u_wall + 0.428, u_wall + 0.68)
    g.box(u0, u1, v_c - 0.74, v_c + 0.74, z0 + 0.012, z0 + 1.26, "piano_black")
    g.box(ku0, ku1, v_c - 0.72, v_c + 0.72, z0 + 0.66, z0 + 0.74, "piano_black")
    for lv in (v_c - 0.66, v_c + 0.66):
        g.box(ku0 + 0.04, ku0 + 0.12, lv - 0.028, lv + 0.028, z0 + 0.012, z0 + 0.652, "piano_black")
    # White & black keys
    g.box(ku0 + 0.02, ku1 - 0.02, v_c - 0.62, v_c + 0.62, z0 + 0.748, z0 + 0.776, "porcelain")
    bk0, bk1 = (ku0 + 0.10, ku1 - 0.02) if facing == "W" else (ku0 + 0.02, ku1 - 0.10)
    for k in range(-9, 10):
        if k % 7 in (0, 3):
            continue
        g.box(bk0, bk1, v_c + k * 0.062 - 0.014, v_c + k * 0.062 + 0.014, z0 + 0.782, z0 + 0.800, "piano_black")
    # Crisp printed open 2-page grand-staff musical score ("HAIL PURDUE!") + brass pedals
    g.add_sign_panel(facing, u0 if facing == "W" else u1, v_c, z0 + 1.03, 0.50, 0.31, "mat_sheet_music", frame_mat="walnut", bezel=0.012, offset=0.010)
    for pv in (v_c - 0.10, v_c, v_c + 0.10):
        pa, pb = (u_wall - 0.50, u_wall - 0.428) if facing == "W" else (u_wall + 0.428, u_wall + 0.50)
        g.box(pa, pb, pv - 0.016, pv + 0.016, z0 + 0.05, z0 + 0.08, "brass")
    # Matching bench
    bu0, bu1 = (u_wall - 1.16, u_wall - 0.82) if facing == "W" else (u_wall + 0.82, u_wall + 1.16)
    g.box(bu0, bu1, v_c - 0.38, v_c + 0.38, z0 + 0.46, z0 + 0.52, "piano_black")
    for lu in (bu0 + 0.04, bu1 - 0.04):
        for lv in (v_c - 0.33, v_c + 0.33):
            g.box(lu - 0.022, lu + 0.022, lv - 0.022, lv + 0.022, z0 + 0.012, z0 + 0.452, "piano_black")
    # Music stand with printed score
    msu = u_wall + sgn * 1.08
    msv = v_c - 1.05
    g.cylinder(msu, msv, z0 + 0.012, z0 + 0.045, 0.16, "steel_dark", 10)
    g.cylinder(msu, msv, z0 + 0.048, z0 + 1.12, 0.014, "steel_dark", 8)
    g.box(msu - 0.018, msu + 0.018, msv - 0.24, msv + 0.24, z0 + 1.04, z0 + 1.32, "steel_dark")
    g.add_sign_panel(facing, msu + sgn * 0.018, msv, z0 + 1.18, 0.42, 0.25, "mat_sheet_music", frame_mat=None, offset=0.008)


def add_billiard_table(g: MeshBuilder, u: float, v: float, z0: float):
    """Collegiate walnut billiard table w/ 6 brass-trimmed recessed pockets, 15-ball racked triangle, cue ball & 2 pool cues."""
    L, Wd = 2.40, 1.32
    u0, u1, v0, v1 = u - L * 0.5, u + L * 0.5, v - Wd * 0.5, v + Wd * 0.5
    for lu in (u0 + 0.18, u1 - 0.18):
        for lv in (v0 + 0.16, v1 - 0.16):
            g.box(lu - 0.06, lu + 0.06, lv - 0.06, lv + 0.06, z0 + 0.09, z0 + 0.62, "walnut")
            g.box(lu - 0.068, lu + 0.068, lv - 0.068, lv + 0.068, z0 + 0.012, z0 + 0.082, "brass")
    g.box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z0 + 0.625, z0 + 0.77, "walnut")
    g.box(u0 + 0.14, u1 - 0.14, v0 + 0.14, v1 - 0.14, z0 + 0.778, z0 + 0.808, "billiard")
    # Split walnut rails leaving crisp recessed gaps for 6 corner & side pockets!
    for ua_r, ub_r in ((u0 + 0.16, u - 0.07), (u + 0.07, u1 - 0.16)):
        g.box(ua_r, ub_r, v0 + 0.02, v0 + 0.132, z0 + 0.778, z0 + 0.855, "walnut")
        g.box(ua_r, ub_r, v1 - 0.132, v1 - 0.02, z0 + 0.778, z0 + 0.855, "walnut")
    g.box(u0 + 0.02, u0 + 0.132, v0 + 0.16, v1 - 0.16, z0 + 0.778, z0 + 0.855, "walnut")
    g.box(u1 - 0.132, u1 - 0.02, v0 + 0.16, v1 - 0.16, z0 + 0.778, z0 + 0.855, "walnut")
    # 6 brass-collared dark recessed pockets (4 corners + 2 sides!)
    for pu, pv in ((u0 + 0.11, v0 + 0.11), (u0 + 0.11, v1 - 0.11), (u1 - 0.11, v0 + 0.11), (u1 - 0.11, v1 - 0.11),
                   (u, v0 + 0.095), (u, v1 - 0.095)):
        g.cylinder(pu, pv, z0 + 0.785, z0 + 0.858, 0.068, "brass", 12)
        g.cylinder(pu, pv, z0 + 0.810, z0 + 0.868, 0.052, "firebox", 12)
    # White cue ball + full 15-ball colorful racked triangle + resting walnut pool cue sticks!
    g.sphere(u - 0.56, v, z0 + 0.838, 0.030, 0.030, 0.030, "porcelain", 10, 6)
    bcols = ("book_gold", "book_red", "book_blue", "book_green", "piano_black", "sofa_cognac", "book_red", "book_gold",
             "book_blue", "book_green", "book_gold", "book_red", "book_blue", "book_green", "sofa_cognac")
    idx_b = 0
    for row in range(5):
        for col in range(row + 1):
            bu = u + 0.32 + row * 0.056
            bv = v + (col - row * 0.5) * 0.064
            g.sphere(bu, bv, z0 + 0.838, 0.030, 0.030, 0.030, bcols[idx_b % len(bcols)], 8, 5)
            idx_b += 1
    # 2 resting wooden pool cues angled along the South walnut rail
    g.cyl_axis((u - 0.92, v0 + 0.075, z0 + 0.875), (u + 0.45, v0 + 0.075, z0 + 0.875), 0.011, "oak", 8)
    g.cyl_axis((u - 0.85, v1 - 0.075, z0 + 0.875), (u + 0.52, v1 - 0.075, z0 + 0.875), 0.011, "walnut", 8)


def add_single_student_suite(g_s: MeshBuilder, g_f: MeshBuilder, g_gl: MeshBuilder,
                             u0: float, u1: float, v0: float, v1: float, z_flr: float, z_clg: float,
                             win_side: str, suite_id: str, accent: str = "bed_gold", showcase: bool = False):
    """
    Official First Street Towers Single-Occupancy Room (9'-8" x 13'-9" module) WITH En-Suite Private Bathroom!
    Bedroom sits directly on exterior window wall (0 blocked glazing!), private tiled bathroom on corridor side.
    """
    wu, dv = u1 - u0, v1 - v0
    if win_side in ("S", "N"):
        bath_d = min(1.42, dv * 0.35)
        bu0, bu1 = u1 - min(2.05, wu * 0.62), u1 - 0.012
        if win_side == "S":
            bv0, bv1 = v1 - bath_d, v1 - 0.012
            rv0, rv1 = v0 + 0.012, v1 - bath_d - 0.13
            bw_v = v1 - bath_d - 0.12
            g_s.box(bu0 - 0.12, bu0, bw_v + 0.125, v1 - 0.004, z_flr + 0.008, z_clg - 0.008, "drywall")
            g_s.add_wall_openings("U", bw_v, 0.12, bu0 - 0.12, u1 - 0.004, z_flr + 0.008, z_clg - 0.008,
                                  [(bu0 + 0.08, bu0 + 0.82, z_flr + 0.008, z_flr + 2.08)], "drywall")
            add_framed_door(g_s, g_gl, "U", bw_v, bu0 + 0.45, z_flr, w=0.74, h=2.08, room_plate=False, t_wall=0.12, open_inward=(1 if showcase else 0))
            t_face, t_v, v_dir = "S", bv1 - 0.012, -1
        else:
            bv0, bv1 = v0 + 0.012, v0 + bath_d
            rv0, rv1 = v0 + bath_d + 0.13, v1 - 0.012
            bw_v = v0 + bath_d
            g_s.box(bu0 - 0.12, bu0, v0 + 0.004, bw_v - 0.005, z_flr + 0.008, z_clg - 0.008, "drywall")
            g_s.add_wall_openings("U", bw_v, 0.12, bu0 - 0.12, u1 - 0.004, z_flr + 0.008, z_clg - 0.008,
                                  [(bu0 + 0.08, bu0 + 0.82, z_flr + 0.008, z_flr + 2.08)], "drywall")
            add_framed_door(g_s, g_gl, "U", bw_v, bu0 + 0.45, z_flr, w=0.74, h=2.08, room_plate=False, t_wall=0.12, open_inward=(-1 if showcase else 0))
            t_face, t_v, v_dir = "N", bv0 + 0.012, +1

        # Bathroom tile floor & fixtures (shower, toilet, quartz vanity w/ recessed sink & mirror)
        g_f.box(bu0 + 0.012, bu1 - 0.012, bv0 + 0.012, bv1 - 0.012, z_flr + 0.008, z_flr + 0.018, "bath_tile")
        if bu1 - bu0 >= 1.75:
            g_f.box(bu1 - 0.78, bu1 - 0.72, bv0 + 0.02, bv1 - 0.02, z_flr + 0.022, z_flr + 0.11, "quartz")
            g_f.cylinder(bu1 - 0.14, 0.5 * (bv0 + bv1), z_flr + 1.96, z_flr + 2.02, 0.048, "chrome", 10)
            add_toilet(g_f, bu1 - 1.10, t_v, z_flr + 0.020, facing=t_face)
            add_vanity_sink(g_f, "U", t_v, bu0 + 0.06, bu1 - 1.38, z_flr + 0.020, out_dir=v_dir, n_sinks=1, h=0.84, mirror=True)
        else:
            add_toilet(g_f, bu1 - 0.36, t_v, z_flr + 0.020, facing=t_face)
            add_vanity_sink(g_f, "U", t_v, bu0 + 0.06, bu1 - 0.68, z_flr + 0.020, out_dir=v_dir, n_sinks=1, h=0.84, mirror=True)

        # Baseboards inside bedroom (strictly broken cleanly at en-suite bathroom doorway threshold bu0+0.03..bu0+0.87!)
        add_baseboard(g_f, "V", u0, +1, rv0, rv1, z_flr)
        add_baseboard(g_f, "V", u1, -1, rv0, rv1, z_flr)
        if win_side == "S":
            add_baseboard(g_f, "U", bw_v, -1, bu0 - 0.12, bu0 + 0.03, z_flr)
            add_baseboard(g_f, "U", bw_v, -1, bu0 + 0.87, u1 - 0.01, z_flr)
            add_baseboard(g_f, "V", bu0 - 0.12, -1, bw_v + 0.12, v1 - 0.01, z_flr)
        else:
            add_baseboard(g_f, "U", bw_v + 0.12, +1, bu0 - 0.12, bu0 + 0.03, z_flr)
            add_baseboard(g_f, "U", bw_v + 0.12, +1, bu0 + 0.87, u1 - 0.01, z_flr)
            add_baseboard(g_f, "V", bu0 - 0.12, -1, v0 + 0.01, bw_v, z_flr)

        # Twin-XL Oak Bed along West wall (strictly clear of exterior window by >= 0.42m!)
        bu_a, bu_b = u0 + 0.08, min(u0 + 1.06, u1 - 1.40)
        bed_v0, bed_v1 = (rv0 + 0.42, min(rv1 - 0.10, rv0 + 2.34)) if win_side == "S" else (max(rv0 + 0.10, rv1 - 2.34), rv1 - 0.42)
        g_f.box(bu_a, bu_b, bed_v0, bed_v1, z_flr + 0.30, z_flr + 0.40, "oak")
        for lu in (bu_a + 0.05, bu_b - 0.05):
            for lv in (bed_v0 + 0.05, bed_v1 - 0.05):
                g_f.box(lu - 0.028, lu + 0.028, lv - 0.028, lv + 0.028, z_flr + 0.008, z_flr + 0.292, "oak")
        hb0, hb1 = (bed_v1 - 0.048, bed_v1) if win_side == "S" else (bed_v0, bed_v0 + 0.048)
        g_f.box(bu_a, bu_b, hb0, hb1, z_flr + 0.408, z_flr + 1.04, "oak")
        # Beveled dark-bronze headboard trim cap + recessed upper walnut accent rail
        g_f.box(bu_a - 0.01, bu_b + 0.01, hb0 - 0.008, hb1 + 0.008, z_flr + 1.046, z_flr + 1.078, "walnut")
        g_f.box(bu_a + 0.028, bu_b - 0.028, bed_v0 + 0.055, bed_v1 - 0.055, z_flr + 0.408, z_flr + 0.59, "bed_white")
        tv0, tv1 = (bed_v0 + 0.045, bed_v0 + 0.64) if win_side == "S" else (bed_v1 - 0.64, bed_v1 - 0.045)
        g_f.box(bu_a + 0.015, bu_b - 0.015, tv0, tv1, z_flr + 0.598, z_flr + 0.628, accent)
        pv_c = (bed_v1 - 0.24) if win_side == "S" else (bed_v0 + 0.24)
        g_f.sphere(0.5 * (bu_a + bu_b), pv_c, z_flr + 0.655, 0.34, 0.15, 0.075, "bed_white", 12, 6)
        g_f.sphere(0.5 * (bu_a + bu_b), pv_c + (-0.27 if win_side == "S" else +0.27), z_flr + 0.648, 0.24, 0.10, 0.065, accent, 10, 5)

        # Brill-Style Oak Study Desk + 3-Drawer Pedestal w/ Pulls + Brightspace Monitor + Desk Lamp & Textbooks!
        du0, du1 = u1 - 0.66, u1 - 0.06
        dv0, dv1 = (rv0 + 0.46, rv0 + 1.68) if win_side == "S" else (rv1 - 1.68, rv1 - 0.46)
        add_table(g_f, du0, du1, dv0, dv1, z_flr + 0.002, h=0.75, top_mat="oak", leg_mat="oak")
        # Grounded 3-drawer desk pedestal w/ crisp dark-bronze drawer reveals & brushed-chrome bar pulls
        g_f.box(du0 + 0.05, du1 - 0.04, dv0 + 0.05, dv0 + 0.44, z_flr + 0.006, z_flr + 0.055, "dark_bronze")
        g_f.box(du0 + 0.04, du1 - 0.04, dv0 + 0.04, dv0 + 0.44, z_flr + 0.06, z_flr + 0.70, "oak")
        for di in range(3):
            dz0_d = z_flr + 0.09 + di * 0.20
            if di > 0:
                g_f.box(du0 + 0.028, du0 + 0.036, dv0 + 0.05, dv0 + 0.43, dz0_d - 0.010, dz0_d - 0.002, "dark_bronze")
            g_f.box(du0 + 0.018, du0 + 0.032, dv0 + 0.18, dv0 + 0.30, dz0_d + 0.075, dz0_d + 0.092, "chrome")
        dm_v = 0.5 * (dv0 + dv1)
        if showcase:
            add_workstation_monitor(g_f, du1 - 0.14, dm_v, z_flr + 0.752, facing="W", w=0.54, h=0.31)
            # Sleek desk lamp + colorful textbook stack on right/left corners of desk
            lu_p, lv_p = du1 - 0.16, dv1 - 0.18
            g_f.cylinder(lu_p, lv_p, z_flr + 0.756, z_flr + 0.778, 0.075, "dark_bronze", 10)
            g_f.cyl_axis((lu_p, lv_p, z_flr + 0.778), (lu_p - 0.08, lv_p - 0.06, z_flr + 1.12), 0.010, "brass", 8)
            g_f.cylinder(lu_p - 0.09, lv_p - 0.07, z_flr + 1.07, z_flr + 1.17, 0.085, "lamp_warm", 12, r_top=0.055)
            for bi, bm in enumerate(("book_red", "book_blue", "book_gold")):
                g_f.box(du0 + 0.10, du0 + 0.34, dv0 + 0.08 + bi * 0.01, dv0 + 0.26 + bi * 0.01,
                        z_flr + 0.756 + bi * 0.036, z_flr + 0.786 + bi * 0.036, bm)
        else:
            g_f.box(du1 - 0.14, du1 - 0.08, dm_v - 0.26, dm_v + 0.26, z_flr + 0.86, z_flr + 1.18, "screen_dark")
            g_f.box(du1 - 0.12, du1 - 0.09, dm_v - 0.02, dm_v + 0.02, z_flr + 0.758, z_flr + 0.855, "steel_dark")
        add_ergo_chair(g_f, du0 - 0.34, dm_v, z_flr + 0.002, deg=0.0, fab="sofa_char")
        if showcase:
            g_f.add_sign_panel("W", u1 - 0.012, dm_v, z_flr + 1.68, 0.96, 0.68, "mat_titan_art", frame_mat="dark_bronze", bezel=0.025)
            add_ceiling_fixture(g_f, f"LT_{suite_id}_B", 0.5 * (bu0 + bu1), 0.5 * (bv0 + bv1), z_clg, power=85.0, kind="drum", size=(0.45, 0.45))

        # Built-in 3'-2" Oak Closet / Wardrobe
        if (rv1 - rv0) > 2.30:
            wv0, wv1 = (rv1 - 0.96, rv1 - 0.08) if win_side == "S" else (rv0 + 0.08, rv0 + 0.96)
            if (win_side == "S" and wv0 > dv1 + 0.10) or (win_side == "N" and wv1 < dv0 - 0.10):
                g_f.box(u1 - 0.60, u1 - 0.06, wv0, wv1, z_flr + 0.008, z_flr + 1.94, "oak")
                wm = 0.5 * (wv0 + wv1)
                g_f.box(u1 - 0.635, u1 - 0.608, wm - 0.045, wm - 0.025, z_flr + 0.90, z_flr + 1.10, "chrome")
                g_f.box(u1 - 0.635, u1 - 0.608, wm + 0.025, wm + 0.045, z_flr + 0.90, z_flr + 1.10, "chrome")

        # Room ceiling luminaire on EVERY suite (100% illuminated upper bedrooms — zero pitch-dark suites!)
        add_ceiling_fixture(g_f, f"LT_{suite_id}", 0.5 * (u0 + u1), 0.5 * (rv0 + rv1), z_clg, power=140.0, kind="drum", size=(0.55, 0.55))
    else:
        # East or West window side (North & South terminal wings!)
        bath_d = min(1.42, wu * 0.35)
        bv0, bv1 = v1 - min(2.05, dv * 0.58), v1 - 0.012
        if win_side == "W":
            bu0, bu1 = u1 - bath_d, u1 - 0.012
            ru0, ru1 = u0 + 0.012, u1 - bath_d - 0.13
            bw_u = u1 - bath_d - 0.12
            g_s.box(bw_u + 0.125, u1 - 0.004, bv0 - 0.12, bv0, z_flr + 0.008, z_clg - 0.008, "drywall")
            g_s.add_wall_openings("V", bw_u, 0.12, bv0 - 0.12, v1 - 0.004, z_flr + 0.008, z_clg - 0.008,
                                  [(bv0 + 0.08, bv0 + 0.82, z_flr + 0.008, z_flr + 2.08)], "drywall")
            add_framed_door(g_s, g_gl, "V", bw_u, bv0 + 0.45, z_flr, w=0.74, h=2.08, room_plate=False, t_wall=0.12)
            t_face, t_u, u_dir = "W", bu1 - 0.012, -1
        else:
            bu0, bu1 = u0 + 0.012, u0 + bath_d
            ru0, ru1 = u0 + bath_d + 0.13, u1 - 0.012
            bw_u = u0 + bath_d
            g_s.box(u0 + 0.004, bw_u - 0.005, bv0 - 0.12, bv0, z_flr + 0.008, z_clg - 0.008, "drywall")
            g_s.add_wall_openings("V", bw_u, 0.12, bv0 - 0.12, v1 - 0.004, z_flr + 0.008, z_clg - 0.008,
                                  [(bv0 + 0.08, bv0 + 0.82, z_flr + 0.008, z_flr + 2.08)], "drywall")
            add_framed_door(g_s, g_gl, "V", bw_u, bv0 + 0.45, z_flr, w=0.74, h=2.08, room_plate=False, t_wall=0.12)
            t_face, t_u, u_dir = "E", bu0 + 0.012, +1

        g_f.box(bu0 + 0.012, bu1 - 0.012, bv0 + 0.012, bv1 - 0.012, z_flr + 0.008, z_flr + 0.018, "bath_tile")
        add_toilet(g_f, t_u, bv1 - 0.42, z_flr + 0.020, facing=t_face)
        add_vanity_sink(g_f, "V", t_u, bv0 + 0.08, bv1 - 0.78, z_flr + 0.020, out_dir=u_dir, n_sinks=1, h=0.84, mirror=True)

        # Complete continuous perimeter baseboards inside terminal-wing bedroom (all walls incl. exterior window wall & bathroom wall!)
        add_baseboard(g_f, "U", v0, +1, u0 + 0.01, u1 - 0.01, z_flr)
        add_baseboard(g_f, "U", v1, -1, ru0, ru1, z_flr)
        add_baseboard(g_f, "U", bv0 - 0.12, -1, bu0, bu1, z_flr)
        if win_side == "W":
            add_baseboard(g_f, "V", u0, +1, v0 + 0.02, v1 - 0.02, z_flr)
            add_baseboard(g_f, "V", u1, -1, v0 + 0.02, bv0 - 0.13, z_flr)
            add_baseboard(g_f, "V", bw_u, -1, bv0 - 0.12, bv0 + 0.03, z_flr)
            add_baseboard(g_f, "V", bw_u, -1, bv0 + 0.87, v1 - 0.02, z_flr)
        else:
            add_baseboard(g_f, "V", u1, -1, v0 + 0.02, v1 - 0.02, z_flr)
            add_baseboard(g_f, "V", u0, +1, v0 + 0.02, bv0 - 0.13, z_flr)
            add_baseboard(g_f, "V", bw_u + 0.12, +1, bv0 - 0.12, bv0 + 0.03, z_flr)
            add_baseboard(g_f, "V", bw_u + 0.12, +1, bv0 + 0.87, v1 - 0.02, z_flr)

        # Grounded Twin-XL Oak Bed WITH 4 SOLID LEGS & PANELED HEADBOARD + WALNUT CAP (0 floating beds!)
        bu_a, bu_b = (ru0 + 0.44, min(ru1 - 0.08, ru0 + 2.34)) if win_side == "W" else (max(ru0 + 0.08, ru1 - 2.34), ru1 - 0.44)
        bed_v0_t, bed_v1_t = v0 + 0.08, v0 + 1.06
        g_f.box(bu_a, bu_b, bed_v0_t, bed_v1_t, z_flr + 0.30, z_flr + 0.40, "oak")
        for lu in (bu_a + 0.05, bu_b - 0.05):
            for lv in (bed_v0_t + 0.05, bed_v1_t - 0.05):
                g_f.box(lu - 0.028, lu + 0.028, lv - 0.028, lv + 0.028, z_flr + 0.008, z_flr + 0.292, "oak")
        hb_u0, hb_u1 = (bu_b - 0.048, bu_b) if win_side == "W" else (bu_a, bu_a + 0.048)
        g_f.box(hb_u0, hb_u1, bed_v0_t, bed_v1_t, z_flr + 0.408, z_flr + 1.04, "oak")
        g_f.box(hb_u0 - 0.008, hb_u1 + 0.008, bed_v0_t - 0.01, bed_v1_t + 0.01, z_flr + 1.046, z_flr + 1.078, "walnut")
        g_f.box(bu_a + 0.055, bu_b - 0.055, bed_v0_t + 0.03, bed_v1_t - 0.03, z_flr + 0.408, z_flr + 0.60, "bed_white")
        tu0, tu1 = (bu_a + 0.045, bu_a + 0.60) if win_side == "W" else (bu_b - 0.60, bu_b - 0.045)
        g_f.box(tu0, tu1, bed_v0_t + 0.02, bed_v1_t - 0.02, z_flr + 0.608, z_flr + 0.635, accent)
        pu_p = (bu_b - 0.23) if win_side == "W" else (bu_a + 0.23)
        g_f.sphere(pu_p, bed_v0_t + 0.49, z_flr + 0.665, 0.15, 0.32, 0.072, "bed_white", 12, 6)
        g_f.sphere(pu_p + (-0.27 if win_side == "W" else +0.27), bed_v0_t + 0.49, z_flr + 0.658, 0.10, 0.22, 0.062, accent, 10, 5)

        # Brill Desk + 3-drawer pedestal + monitor + ergonomic chair
        du0, du1 = (ru0 + 0.46, min(ru1 - 0.08, ru0 + 1.66)) if win_side == "W" else (max(ru0 + 0.08, ru1 - 1.66), ru1 - 0.46)
        add_table(g_f, du0, du1, v1 - 0.66, v1 - 0.06, z_flr + 0.002, h=0.75, top_mat="oak", leg_mat="oak")
        g_f.box(du0 + 0.05, du0 + 0.44, v1 - 0.62, v1 - 0.08, z_flr + 0.006, z_flr + 0.055, "dark_bronze")
        g_f.box(du0 + 0.04, du0 + 0.44, v1 - 0.62, v1 - 0.08, z_flr + 0.06, z_flr + 0.70, "oak")
        g_f.box(0.5 * (du0 + du1) - 0.26, 0.5 * (du0 + du1) + 0.26, v1 - 0.14, v1 - 0.08, z_flr + 0.86, z_flr + 1.18, "screen_dark")
        g_f.box(0.5 * (du0 + du1) - 0.02, 0.5 * (du0 + du1) + 0.02, v1 - 0.12, v1 - 0.09, z_flr + 0.758, z_flr + 0.855, "steel_dark")
        add_ergo_chair(g_f, 0.5 * (du0 + du1), v1 - 1.00, z_flr + 0.002, deg=90.0, fab="sofa_char")
        # Room ceiling luminaire on EVERY terminal suite (0 dark bedrooms!)
        add_ceiling_fixture(g_f, f"LT_{suite_id}", 0.5 * (ru0 + ru1), 0.5 * (v0 + v1), z_clg, power=140.0, kind="drum", size=(0.55, 0.55))


# ==============================================================================
# 6. EXTERIOR SHELL ASSEMBLY (EXACT NON-OVERLAPPING GIS FID 858 PERIMETER!)
# ==============================================================================
def build_exterior_shell(g_shell: MeshBuilder, g_trim: MeshBuilder, g_roof: MeshBuilder,
                         g_glass: MeshBuilder, g_site: MeshBuilder):
    T = T_EXT
    WALL_BANDS = [
        (0.00,  Z_PLINTH, "limestone"),        # Indiana limestone ground plinth
        (3.64,  3.90,     "limestone"),        # 1F->2F Indiana limestone belt course
        (19.28, Z_EAVE,   "limestone_light"),  # Continuous roofline limestone eave cornice
    ]

    def win_ops(centers, w=1.24, fl_range=range(6)):
        ops = []
        for fl in fl_range:
            zf, zc = FLOOR_Z[fl], CLG_Z[fl]
            wz0 = max(Z_PLINTH + 0.35, zf + 0.78)
            wz1 = zc - 0.32
            for sc in centers:
                ops.append((sc - w * 0.5, sc + w * 0.5, wz0, wz1))
        return ops

    def add_ext_wall(axis: str, fixed: float, s0: float, s1: float, out_dir: int,
                     win_centers: list[float], win_w: float = 1.24, fl_range=range(6),
                     extra_ops=None, n_cols: int = 2, gable_bay_center: float | None = None,
                     frosted_keys: set[tuple[int, float]] | None = None,
                     custom_wins: list[tuple[float, float, float, float, str]] | None = None):
        inner_f = {"U": ("N" if out_dir == -1 else "S"), "V": ("E" if out_dir == -1 else "W")}[axis]
        wall_ext = fixed if out_dir == -1 else (fixed + T)
        ops = []
        win_specs = []
        for fl in fl_range:
            zf, zc = FLOOR_Z[fl], CLG_Z[fl]
            wz0 = max(Z_PLINTH + 0.35, zf + 0.78)
            wz1 = zc - 0.32
            for sc in win_centers:
                oa, ob = sc - win_w * 0.5, sc + win_w * 0.5
                ops.append((oa, ob, wz0, wz1))
                gm = "glass_frosted" if (frosted_keys and (fl, sc) in frosted_keys) else "glass_ext"
                win_specs.append((oa, ob, wz0, wz1, gm))
        if custom_wins:
            for (oa, ob, oz0, oz1, gm) in custom_wins:
                ops.append((oa, ob, oz0, oz1))
                win_specs.append((oa, ob, oz0, oz1, gm))
        if gable_bay_center is not None:
            for fl in range(6):
                ops.append((gable_bay_center - 0.96, gable_bay_center + 0.96, FLOOR_Z[fl] + 0.72, CLG_Z[fl] - 0.28))
        if extra_ops:
            ops.extend(extra_ops)
        g_shell.add_wall_openings(axis, fixed, T, s0, s1, Z_GRADE, Z_EAVE, ops,
                                  ext_mat="brick", inner_face=inner_f, inner_mat="drywall",
                                  reveal_mat="drywall", z_bands=WALL_BANDS,
                                  cap_s0_mat="drywall", cap_s1_mat="drywall")
        for (oa, ob, oz0, oz1, gm) in win_specs:
            add_framed_window(g_trim, g_glass, axis, wall_ext, T, oa, ob, oz0, oz1,
                              out_dir=out_dir, n_cols=n_cols, has_mid_rail=True, full_limestone_frame=True, glass_mat=gm)
        if gable_bay_center is not None:
            add_gable_bay_ribbon(g_trim, g_glass, axis, wall_ext, gable_bay_center, out_dir=out_dir, bay_w=1.92)

    # --- 1. CENTRAL SPINE WEST & EAST FACES (strictly between wing junctions & central bows!) ---
    # Uniform graceful mid-landing stairwell windows at v = ±18.60 across ALL 6 floors (consistent 1.50m tall proportion!)
    stair_custom_s, stair_custom_n = [], []
    for fl in range(6):
        if fl < 5:
            z_mid = 0.5 * (FLOOR_Z[fl] + FLOOR_Z[fl + 1])
            z_lo = z_mid + 0.06
            z_hi = min(z_lo + 1.48, (3.58 if fl == 0 else (FLOOR_Z[fl + 1] - 0.18)))
        else:
            z_lo, z_hi = FLOOR_Z[5] + 0.94, FLOOR_Z[5] + 2.42
        stair_custom_s.append((-18.60 - 0.58, -18.60 + 0.58, z_lo, z_hi, "glass_ext"))
        stair_custom_n.append((+18.60 - 0.58, +18.60 + 0.58, z_lo, z_hi, "glass_ext"))

    # West Spine South & North segments (1F ADA restroom windows at +8.40, +11.40 use frosted privacy glass!)
    add_ext_wall("V", U_SP_W, -V_WW_IN + 0.008, -V_BOW, -1, [-14.60, -11.40, -8.40], win_w=1.24, custom_wins=stair_custom_s)
    add_ext_wall("V", U_SP_W, +V_BOW, +V_WW_IN - 0.008, -1, [+8.40, +11.40, +14.60], win_w=1.24,
                 frosted_keys={(0, +8.40), (0, +11.40)}, custom_wins=stair_custom_n)
    # West Central Gable-Bay Bump-out Flanks (u = -5.72..-5.36, v = -6.58..-4.16 & +4.16..+6.58)
    for va, vb, wc in ((-V_BOW, -4.16, -5.36), (+4.16, +V_BOW, +5.36)):
        add_ext_wall("V", U_SP_W - T, va, vb, -1, [wc], win_w=1.18)
    # Narrow return pier bridging bow cheek to bump-out flank (v = -4.16..-3.80 & +3.80..+4.16 -> 0 blocked glazing!)
    g_shell.box(U_SP_W + 0.008, U_SP_W + T, -4.16, -3.80, Z_GRADE, Z_EAVE, "drywall")
    g_shell.box(U_SP_W + 0.008, U_SP_W + T, +3.80, +4.16, Z_GRADE, Z_EAVE, "drywall")

    # East Spine South & North segments (extended cleanly to ±(V_EW_IN - 0.008) -> zero re-entrant corner gap!)
    add_ext_wall("V", U_SP_E - T, -V_EW_IN + 0.008, -V_BOW, +1, [-11.40, -8.40], win_w=1.24)
    add_ext_wall("V", U_SP_E - T, +V_BOW, +V_EW_IN - 0.008, +1, [+8.40, +11.40], win_w=1.24)
    # East Central Gable-Bay Bump-out Flanks (u = +5.36..+5.72, v = -6.58..-4.16 & +4.16..+6.58)
    for va, vb, wc in ((-V_BOW, -4.16, -5.36), (+4.16, +V_BOW, +5.36)):
        add_ext_wall("V", U_SP_E, va, vb, +1, [wc], win_w=1.18)
    g_shell.box(U_SP_E - T, U_SP_E - 0.008, -4.16, -3.80, Z_GRADE, Z_EAVE, "drywall")
    g_shell.box(U_SP_E - T, U_SP_E - 0.008, +3.80, +4.16, Z_GRADE, Z_EAVE, "drywall")

    # --- 2. SW & NW WINGS (u = -22.54..-5.36, v = ±19.59..±30.05) ---
    for sgn in (-1, +1):
        # Inner courtyard wall (v = -19.59 facing +V or +19.59 facing -V) -> 4 suite windows!
        v_in_wall = (-V_WW_IN - T) if sgn < 0 else V_WW_IN
        add_ext_wall("U", v_in_wall, U_WW_W + T, U_SP_W + T, +1 if sgn < 0 else -1,
                     [-20.12, -16.01, -11.89, -7.78], win_w=1.26)
        # Outer wall west of N/S wing (u = -22.54..-12.29) -> 3 suite windows!
        v_out_wall = -V_WW_OUT if sgn < 0 else (V_WW_OUT - T)
        add_ext_wall("U", v_out_wall, U_WW_W + T, U_NS_W + T, -1 if sgn < 0 else +1,
                     [-20.53, -17.24, -13.94], win_w=1.24)
        # West Gable End wall (u = -22.54, v = ±19.59..±30.05) -> 5-story stacked limestone bay ribbon!
        va, vb = (-V_WW_OUT, -V_WW_IN) if sgn < 0 else (V_WW_IN, V_WW_OUT)
        add_ext_wall("V", U_WW_W, va, vb, -1, [], gable_bay_center=sgn * 24.82)

    # --- 3. SE & NE WINGS (u = +5.36..+14.65, v = ±13.61..±24.08) ---
    for sgn in (-1, +1):
        # Inner courtyard wall (v = ±13.61) -> 2 windows!
        v_in_wall = (-V_EW_IN - T) if sgn < 0 else V_EW_IN
        add_ext_wall("U", v_in_wall, U_SP_E - T, U_EW_E - T, +1 if sgn < 0 else -1,
                     [+7.86, +12.15], win_w=1.30)
        # Outer wall east of stepped junction (u = +1.80..+14.65, v = ±24.08) -> 3 windows!
        v_out_wall = -V_EW_OUT if sgn < 0 else (V_EW_OUT - T)
        add_ext_wall("U", v_out_wall, U_JE_E - T, U_EW_E - T, -1 if sgn < 0 else +1,
                     [+3.80, +7.86, +12.15], win_w=1.28)
        # East Gable End wall (u = +14.65, v = ±13.61..±24.08) -> 5-story stacked limestone bay ribbon!
        va, vb = (-V_EW_OUT, -V_EW_IN) if sgn < 0 else (V_EW_IN, V_EW_OUT)
        add_ext_wall("V", U_EW_E - T, va, vb, +1, [], gable_bay_center=sgn * 18.845)

    # --- 4. SOUTH & NORTH TERMINAL WINGS + STEPPED NE/SE JUNCTIONS ---
    for sgn in (-1, +1):
        # West wall of N/S wing (u = -12.29, v = ±30.05..±37.16) -> 2 windows!
        va, vb = (-V_NS_OUT + T, -V_WW_OUT) if sgn < 0 else (V_WW_OUT, V_NS_OUT - T)
        add_ext_wall("V", U_NS_W, va, vb, -1, [sgn * 31.85, sgn * 35.15], win_w=1.24)
        # East wall of N/S wing (u = -1.83, v = ±27.71..±37.16) -> 2 windows!
        va_e, vb_e = (-V_NS_OUT + T, -V_JE_OUT) if sgn < 0 else (V_JE_OUT, V_NS_OUT - T)
        add_ext_wall("V", U_NS_E - T, va_e, vb_e, +1, [sgn * 31.85, sgn * 35.15], win_w=1.24)
        # Stepped junction wall (v = ±27.71, u = -1.83..+1.80) + East return (u = +1.80, v = ±24.08..±27.71)
        vj_w = -V_JE_OUT if sgn < 0 else (V_JE_OUT - T)
        add_ext_wall("U", vj_w, U_NS_E - T, U_JE_E, -1 if sgn < 0 else +1, [0.0], win_w=1.24)
        va_j, vb_j = (-V_JE_OUT + T, -V_EW_OUT) if sgn < 0 else (V_EW_OUT, V_JE_OUT - T)
        add_ext_wall("V", U_JE_E - T, va_j, vb_j, +1, [], win_w=1.20)
        # South / North Terminal Gable End wall (v = ±37.16, u = -12.29..-1.83) -> 5-story stacked limestone bay ribbon!
        v_end = -V_NS_OUT if sgn < 0 else (V_NS_OUT - T)
        add_ext_wall("U", v_end, U_NS_W, U_NS_E, -1 if sgn < 0 else +1, [], gable_bay_center=-7.06)

    # --- 5. TWIN CENTRAL FACETED INDIANA LIMESTONE BOW TOWERS (WEST & EAST!) ---
    add_faceted_bow_tower(g_shell, g_trim, g_glass, "W")
    add_faceted_bow_tower(g_shell, g_trim, g_glass, "E")

    # --- 6. MULTI-GABLE DARK-SLATE ROOF, 8 BRICK GABLES & CORNER DOWNSPOUTS ---
    build_multi_gable_roof(g_roof, g_trim, g_glass)

    # --- 7. RECESSED WEST & EAST LANDSCAPED COURTYARDS (100% INSIDE GIS BOUNDING BOX!) ---
    build_courtyard_landscape(g_site, g_trim)


# ==============================================================================
# 7. FLOOR SLABS & VERTICAL CIRCULATION CORE (6 STORIES: STAIRWELLS + ELEVATORS)
# ==============================================================================
def add_floor_slabs(g_s: MeshBuilder, z0: float, z1: float, top_mat: str, bot_mat: str,
                    cut_core: bool = True):
    """
    Exact non-overlapping structural floor/ceiling slabs covering all 7 zones of FID 858.
    When cut_core=True (floors 2..6), cleanly leaves shafts open at:
      - North Stairwell: u in [-5.00, -1.60], v in [+13.80, +19.50]
      - South Stairwell: u in [-5.00, -1.60], v in [-19.50, -13.80]
      - Twin Elevators:  u in [+1.80, +5.00], v in [+7.20, +11.60]
    """
    fm = {"U": top_mat, "D": bot_mat}
    M = T_EXT + 0.004

    # 1. Central Spine (u = -5.00..+5.00, v = -24.08+M..+24.08-M) — omit internal slab seam caps!
    if not cut_core:
        g_s.box(U_SP_W + M, U_SP_E - M, -V_EW_OUT + M, +V_EW_OUT - M, z0, z1, "drywall", {**fm, "W": None, "E": None, "S": None, "N": None})
    else:
        g_s.box(U_SP_W + M, U_SP_E - M, -13.80, +7.20, z0, z1, "drywall", {**fm, "N": None, "S": None, "W": None, "E": None})
        g_s.box(U_SP_W + M, +1.80, +7.20, +13.80, z0, z1, "drywall", {**fm, "S": None, "N": None, "E": None, "W": None})
        g_s.box(+1.80, U_SP_E - M, +11.60, +13.80, z0, z1, "drywall", {**fm, "W": None, "N": None, "E": None})
        g_s.box(-1.60, U_SP_E - M, +13.80, +19.50, z0, z1, "drywall", {**fm, "S": None, "N": None, "E": None})
        g_s.box(-1.60, U_SP_E - M, -19.50, -13.80, z0, z1, "drywall", {**fm, "S": None, "N": None, "E": None})
        g_s.box(U_SP_W + M, U_SP_E - M, +19.50, +V_EW_OUT - M, z0, z1, "drywall", {**fm, "S": None, "N": None, "W": None, "E": None})
        g_s.box(U_SP_W + M, U_SP_E - M, -V_EW_OUT + M, -19.50, z0, z1, "drywall", {**fm, "S": None, "N": None, "W": None, "E": None})

    # 2. SW & NW Wings + SE & NE Wings + N/S Wings & Junctions (omit internal abutting side caps -> 0 slab SAT!)
    for sgn in (-1, +1):
        va, vb = (-V_WW_OUT + M, -V_WW_IN - M) if sgn < 0 else (V_WW_IN + M, V_WW_OUT - M)
        g_s.box(U_WW_W + M, U_SP_W + M, va, vb, z0, z1, "drywall", {**fm, "E": None, "S": None, "N": None})
        vea, veb = (-V_EW_OUT + M, -V_EW_IN - M) if sgn < 0 else (V_EW_IN + M, V_EW_OUT - M)
        g_s.box(U_SP_E - M, U_EW_E - M, vea, veb, z0, z1, "drywall", {**fm, "W": None})
        vna, vnb = (-V_NS_OUT + M, -V_WW_OUT + M) if sgn < 0 else (V_WW_OUT - M, V_NS_OUT - M)
        g_s.box(U_NS_W + M, U_NS_E - M, vna, vnb, z0, z1, "drywall", {**fm, "N": None, "S": None})
        vja, vjb = (-V_WW_OUT + M, -V_EW_OUT + M) if sgn < 0 else (V_EW_OUT - M, V_WW_OUT - M)
        g_s.box(U_SP_W + M, U_NS_E - M, vja, vjb, z0, z1, "drywall", {**fm, "W": None, "E": None, "N": None, "S": None})
        veja, vejb = (-V_JE_OUT + M, -V_EW_OUT + M) if sgn < 0 else (V_EW_OUT - M, V_JE_OUT - M)
        g_s.box(U_NS_E - M, U_JE_E - M, veja, vejb, z0, z1, "drywall", {**fm, "W": None, "N": None, "S": None})


def add_vertical_core(g_s: MeshBuilder, g_f: MeshBuilder, g_gl: MeshBuilder, fl: int):
    """6-story enclosed North & South Fire Stairwells + Twin Brushed-Stainless Passenger Elevators."""
    zf, zc = FLOOR_Z[fl], CLG_Z[fl]
    # 1. Twin Passenger Elevators (u = +1.80..+4.98, v = +7.20..+11.60), opening West into Central Corridor!
    # Walls run cleanly to zc - 0.002 + white cove trim at ceiling -> ZERO top-right elevator ceiling hairline!
    g_s.box(+1.80, +4.98, +7.20, +7.34, zf + 0.008, zc - 0.002, "drywall")
    g_s.box(+1.80, +4.98, +11.46, +11.60, zf + 0.008, zc - 0.002, "drywall")
    g_s.add_wall_openings("V", +1.80, T_INT, +7.34, +11.46, zf + 0.008, zc - 0.002,
                          [(+7.80, +9.00, zf + 0.008, zf + 2.22), (+9.80, +11.00, zf + 0.008, zf + 2.22)], "drywall")
    g_f.box(+1.775, +1.792, +7.20, +11.60, zc - 0.048, zc - 0.002, "white_trim")
    g_f.box(+1.792, +4.98, +7.175, +7.192, zc - 0.048, zc - 0.002, "white_trim")
    g_f.box(+1.792, +4.98, +11.608, +11.625, zc - 0.048, zc - 0.002, "white_trim")
    for ec in (+8.40, +10.40):
        # Dark-bronze elevator portal surround (strictly clear of drywall opening by 8mm!) + brushed-stainless split sliding doors
        g_s.box(+1.77, +1.96, ec - 0.592, ec - 0.54, zf + 0.008, zf + 2.210, "dark_bronze")
        g_s.box(+1.77, +1.96, ec + 0.54, ec + 0.592, zf + 0.008, zf + 2.210, "dark_bronze")
        g_s.box(+1.77, +1.96, ec - 0.592, ec + 0.592, zf + 2.228, zf + 2.295, "dark_bronze")
        g_s.box(+1.86, +1.91, ec - 0.53, ec - 0.008, zf + 0.012, zf + 2.21, "stainless")
        g_s.box(+1.86, +1.91, ec + 0.008, ec + 0.53, zf + 0.012, zf + 2.21, "stainless")
        g_f.box(+1.76, +1.79, ec - 0.14, ec + 0.14, zf + 2.34, zf + 2.46, "dark_bronze")
        g_f.box(+1.742, +1.751, ec - 0.10, ec + 0.10, zf + 2.36, zf + 2.44, "lamp_warm")
    # Call button plate between elevators
    g_f.box(+1.76, +1.79, +9.32, +9.48, zf + 1.04, zf + 1.24, "stainless")

    # 2. North & South Enclosed Fire Stairwells (u = -5.00..-1.60, v = ±13.80..±19.50)
    z_shaft_top = (FLOOR_Z[fl + 1] - 0.002) if fl < 5 else (zc - 0.002)
    for st_i, sgn in enumerate((-1, +1)):
        va, vb = (-19.50, -13.80) if sgn < 0 else (+13.80, +19.50)
        v_door = -14.80 if sgn < 0 else +14.80
        # Seamless continuous stairwell enclosure walls extending cleanly to next floor (0 horizontal inter-floor gap!)
        g_s.box(-5.00, -1.60, va, va + T_INT, zf + 0.004, z_shaft_top, "drywall")
        g_s.box(-5.00, -1.60, vb - T_INT, vb, zf + 0.004, z_shaft_top, "drywall")
        g_s.add_wall_openings("V", -1.74, T_INT, va + T_INT, vb - T_INT, zf + 0.004, z_shaft_top,
                              [(v_door - 0.48, v_door + 0.48, zf + 0.008, zf + 2.14)], "drywall")
        add_framed_door(g_s, g_gl, "V", -1.74, v_door, zf, w=0.96, h=2.14, fire_vision=True,
                        room_plate=False, plate_dir=+1, exit_sign=True)
        # Floor landing slab inside stair shaft + monolithic return flights + wall-mounted ADA handrails!
        if fl >= 1:
            if sgn > 0:
                g_s.box(-4.98, -1.76, va + 0.15, va + 1.65, zf - 0.18, zf, "stair_conc")
            else:
                g_s.box(-4.98, -1.76, vb - 1.65, vb - 0.15, zf - 0.18, zf, "stair_conc")
        if fl < 5:
            z_next = FLOOR_Z[fl + 1]
            z_mid = 0.5 * (zf + z_next)
            if sgn > 0:
                g_s.box(-4.98, -1.76, vb - 1.60, vb - 0.15, z_mid - 0.18, z_mid, "stair_conc")
                add_stair_flight(g_s, -3.28, -1.78, va + 1.65, vb - 1.60, zf, z_mid, run_dir=+1, rail_west=True, rail_east=False, wall_rail_side="E")
                add_stair_flight(g_s, -4.96, -3.46, va + 1.65, vb - 1.60, z_mid, z_next, run_dir=-1, rail_west=False, rail_east=True, wall_rail_side="W")
            else:
                g_s.box(-4.98, -1.76, va + 0.15, va + 1.60, z_mid - 0.18, z_mid, "stair_conc")
                add_stair_flight(g_s, -3.28, -1.78, va + 1.60, vb - 1.65, zf, z_mid, run_dir=-1, rail_west=True, rail_east=False, wall_rail_side="E")
                add_stair_flight(g_s, -4.96, -3.46, va + 1.60, vb - 1.65, z_mid, z_next, run_dir=+1, rail_west=False, rail_east=True, wall_rail_side="W")
        # Bright ceiling luminaire on EVERY floor inside both stairwells!
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_Stair{st_i}", -3.35, 0.5 * (va + vb), zc, power=195.0, kind="troffer", size=(0.50, 1.10))


# ==============================================================================
# 8. GROUND FLOOR (1F): LOBBY, TITAN CLUB, ACTIVITY/PC, MUSIC, LAUNDRY, ADA SUITES
# ==============================================================================
def build_ground_floor(g_s: MeshBuilder, g_f: MeshBuilder, g_gl: MeshBuilder):
    zf, zc = FLOOR_Z[0], CLG_Z[0]
    add_floor_slabs(g_s, 0.00, zf, top_mat="terrazzo_dark", bot_mat="concrete", cut_core=False)
    add_floor_slabs(g_s, zc, FLOOR_Z[1], top_mat="carpet_room", bot_mat="act", cut_core=True)
    add_vertical_core(g_s, g_f, g_gl, fl=0)

    # ------------------------------------------------------------------
    # 1. GRAND CENTRAL LOBBY & FRONT RECEPTION DESK (u = -5.00..+5.00, v = -7.20..+7.20)
    #    Matched directly to purdue_first_street_towers_openhouse_2009.jpg!
    # ------------------------------------------------------------------
    # Custom woven gold-bordered lobby rug centered in lounge zone
    g_f.quad((-3.40, -5.60, zf + 0.010), (-0.40, -5.60, zf + 0.010),
             (-0.40, -2.40, zf + 0.010), (-3.40, -2.40, zf + 0.010), "mat_rug_pattern", uv01=True)
    # Tiered Light-Oak & Dark-Slate Front Reception Desk (North-East of Lobby, facing West entry!)
    g_f.box(+0.92, +1.55, +1.24, +5.36, zf + 0.008, zf + 0.095, "dark_bronze") # recessed architectural toe-kick
    g_f.box(+0.85, +1.55, +1.20, +5.40, zf + 0.102, zf + 0.88, "oak")          # main desk body
    # Architectural front millwork panels, dark-bronze vertical reveals (stopped 15mm below brass bar -> 0 SAT!) & slim brushed-brass inlay bar
    for pi in range(4):
        pv0 = +1.30 + pi * 1.01
        pv1 = pv0 + 0.94
        g_f.box(+0.822, +0.842, pv0, pv1, zf + 0.14, zf + 0.76, "oak")
        if pi < 3:
            g_f.box(+0.828, +0.842, pv1 + 0.012, pv1 + 0.058, zf + 0.12, zf + 0.760, "dark_bronze")
    g_f.box(+0.818, +0.842, +1.24, +5.36, zf + 0.775, zf + 0.805, "brass")
    # Crisp baseboards around 1F Grand Lobby perimeter walls
    add_baseboard(g_f, "U", +7.04, -1, -1.74, +1.79, zf)
    add_baseboard(g_f, "V", -4.98, +1, -13.60, -4.18, zf)
    add_baseboard(g_f, "V", -4.98, +1, +4.18, +7.18, zf)
    add_baseboard(g_f, "V", +4.98, -1, -13.60, -4.18, zf)
    add_baseboard(g_f, "V", +4.98, -1, +4.18, +7.18, zf)
    g_f.box(+0.80, +1.62, +1.16, +5.44, zf + 0.886, zf + 0.935, "slate_top")   # dark slate work counter
    g_f.box(+0.78, +1.08, +1.60, +5.00, zf + 0.942, zf + 1.10, "oak")          # raised front transaction lip
    g_f.box(+0.74, +1.12, +1.56, +5.04, zf + 1.106, zf + 1.148, "slate_top")   # raised slate transaction top
    # Front brochure/visitor check-in tray on transaction counter
    g_f.box(+0.82, +1.00, +3.12, +3.48, zf + 1.156, zf + 1.178, "dark_bronze")
    g_f.box(+0.85, +0.97, +3.16, +3.44, zf + 1.186, zf + 1.24, "porcelain")
    # Light-oak architectural dropped wood soffit fascia above reception desk (seen in 2009 open-house photo!)
    g_s.box(+0.75, +1.55, +1.15, +5.45, zc - 0.42, zc - 0.010, "oak")
    # 3 Brushed-Silver Conical Bell Pendant Lamps suspended cleanly over the reception counter!
    for pv in (+2.10, +3.30, +4.50):
        add_ceiling_fixture(g_f, f"LT_F1_DeskPend_{int(pv*10)}", +0.96, pv, zc - 0.42, power=135.0, kind="bell_pendant", size=(0.45, 0.45))
    # Dual front-desk workstations w/ crisp packed Purdue Brightspace UI screens, keyboards, mice & ergonomic chairs!
    for mv in (+2.40, +4.10):
        add_workstation_monitor(g_f, +1.22, mv, zf + 0.938, facing="E", w=0.52, h=0.31)
        add_ergo_chair(g_f, +2.05, mv, zf + 0.002, deg=180.0, fab="sofa_char")
    # Crisp Backlit Building Directory Wall mounted seamlessly between ADA restroom (-1.74) & elevators (+1.80)
    g_s.box(-1.74, +1.79, +7.04, +7.18, zf + 0.008, zc - 0.008, "accent_char")
    g_f.add_sign_panel("S", +7.04, +0.04, zf + 1.72, 2.50, 1.40, "mat_lobby_welcome", frame_mat="dark_bronze", bezel=0.04)
    # Resident Mailbox & Package Locker Bank along East wall North of East Portal (u = +4.48..+4.98, v = +3.90..+6.85)
    g_f.box(+4.48, +4.98, +3.90, +6.85, zf + 0.008, zf + 2.05, "dark_bronze")
    for k in range(5):
        mv = +4.20 + k * 0.57
        # 2 lower large parcel lockers + 5 upper resident mailbox compartments per column w/ crisp dark reveals & chrome locks!
        g_f.box(+4.442, +4.472, mv - 0.24, mv + 0.24, zf + 0.20, zf + 0.62, "brass")
        g_f.box(+4.426, +4.434, mv + 0.14, mv + 0.18, zf + 0.36, zf + 0.46, "chrome")
        for r in range(5):
            rz0 = zf + 0.68 + r * 0.255
            rz1 = rz0 + 0.225
            g_f.box(+4.442, +4.472, mv - 0.24, mv - 0.015, rz0, rz1, "brass")
            g_f.box(+4.442, +4.472, mv + 0.015, mv + 0.24, rz0, rz1, "brass")
            g_f.box(+4.428, +4.435, mv - 0.07, mv - 0.04, rz0 + 0.09, rz0 + 0.13, "chrome")
            g_f.box(+4.428, +4.435, mv + 0.04, mv + 0.07, rz0 + 0.09, rz0 + 0.13, "chrome")
    # Plush Collegiate Lobby Seating Cluster (West-South of Lobby)
    add_sofa(g_f, -1.90, -5.20, zf + 0.018, length=2.30, depth=0.86, facing="N", fabric="sofa_cognac", pillow="sofa_gold")
    add_sofa(g_f, -1.90, -2.80, zf + 0.018, length=2.30, depth=0.86, facing="S", fabric="sofa_char", pillow="sofa_gold")
    add_table(g_f, -2.55, -1.25, -4.45, -3.55, zf + 0.018, h=0.44, top_mat="walnut", leg_mat="dark_bronze")
    add_potted_ficus(g_f, -4.35, -5.80, zf + 0.008)
    add_potted_ficus(g_f, -4.35, +5.80, zf + 0.008)
    add_potted_ficus(g_f, +4.25, -5.80, zf + 0.008)
    # Main Lobby Warm Pendants + Ceiling-Suspended Glowing EXIT Signs over East & West Entry Portals (twin conduit stems + canopies -> 0 floating!)
    add_ceiling_fixture(g_f, "LT_F1_Lobby_W", -2.20, 0.00, zc, power=240.0, kind="pendant", size=(0.90, 0.90))
    add_ceiling_fixture(g_f, "LT_F1_Lobby_E", +2.50, -1.40, zc, power=220.0, kind="pendant", size=(0.90, 0.90))
    add_ceiling_fixture(g_f, "LT_F1_Lobby_S", -1.90, -4.00, zc, power=200.0, kind="pendant", size=(0.85, 0.85))
    for ex_dir, ex_u, ex_rod_u in (("E", U_SP_W + T_EXT + 0.01, U_SP_W + T_EXT + 0.024),
                                   ("W", U_SP_E - T_EXT - 0.01, U_SP_E - T_EXT - 0.024)):
        g_f.add_sign_panel(ex_dir, ex_u, 0.0, zf + 2.65, 0.42, 0.18, "mat_exit_sign", frame_mat="dark_bronze", bezel=0.014)
        for rv in (-0.14, +0.14):
            g_f.cylinder(ex_rod_u, rv, zf + 2.748, zc - 0.010, 0.008, "dark_bronze", 8)
            g_f.cylinder(ex_rod_u, rv, zc - 0.018, zc - 0.002, 0.032, "dark_bronze", 10)

    # ------------------------------------------------------------------
    # 2. 1F DUAL ADA RESTROOMS (u = -4.98..-1.74, v = +7.20..+13.66)
    #    ADA Stall strictly against SOUTH interior wall (0 partition splitting West frosted privacy window!)
    # ------------------------------------------------------------------
    g_s.box(-4.98, -1.75, +7.20, +7.34, zf + 0.008, zc - 0.002, "drywall")
    g_s.box(-4.98, -1.75, +10.40, +10.54, zf + 0.008, zc - 0.002, "drywall")
    g_s.add_wall_openings("V", -1.74, T_INT, +7.34, +13.66, zf + 0.008, zc - 0.002,
                          [(+8.75, +9.67, zf + 0.008, zf + 2.12), (+11.95, +12.87, zf + 0.008, zf + 2.12)], "drywall")
    for ri, (va, vb, dv_c) in enumerate(((+7.34, +10.40, +9.21), (+10.54, +13.66, +12.41))):
        add_framed_door(g_s, g_gl, "V", -1.74, dv_c, zf, w=0.92, h=2.12, room_plate=True, plate_dir=+1)
        g_f.box(-4.96, -1.76, va + 0.01, vb - 0.01, zf + 0.008, zf + 0.018, "bath_tile")
        # Grounded double quartz vanity along North wall (vb - 0.02) w/ recessed porcelain bowls, faucets, soap dispensers & mirror!
        add_vanity_sink(g_f, "U", vb - 0.02, -4.48, -2.36, zf + 0.020, out_dir=-1, n_sinks=2, h=0.86, mirror=True)
        for s_u in (-4.28, -3.22):
            g_f.cylinder(s_u, vb - 0.14, zf + 0.888, zf + 1.00, 0.032, "chrome", 10)
            g_f.box(s_u - 0.010, s_u + 0.010, vb - 0.21, vb - 0.14, zf + 0.985, zf + 1.005, "chrome")
        # Recessed stainless paper-towel dispenser & grounded stainless waste bin on North wall right beside vanity (100% visible!)
        g_f.box(-4.90, -4.56, vb - 0.11, vb - 0.02, zf + 1.18, zf + 1.66, "stainless")
        g_f.box(-4.84, -4.62, vb - 0.128, vb - 0.114, zf + 1.24, zf + 1.28, "steel_dark")
        g_f.box(-4.90, -4.56, vb - 0.36, vb - 0.04, zf + 0.022, zf + 0.62, "stainless")
        g_f.box(-4.86, -4.60, vb - 0.32, vb - 0.08, zf + 0.624, zf + 0.642, "steel_dark")
        # ADA Toilet Stall strictly against SOUTH interior wall (u = -3.98..-1.76, v = va+0.04..va+1.46 -> 1.00m clear of West window!)
        g_f.box(-3.98, -3.94, va + 0.04, va + 1.32, zf + 0.26, zf + 2.02, "stall_panel")   # West side stall divider
        g_f.box(-3.98, -3.94, va + 1.33, va + 1.46, zf + 0.022, zf + 2.10, "stall_panel")  # Floor-mounted West pilaster
        g_f.box(-2.22, -2.02, va + 1.33, va + 1.46, zf + 0.022, zf + 2.10, "stall_panel")  # Floor-mounted East pilaster
        g_f.box(-2.012, -1.76, va + 1.36, va + 1.40, zf + 0.26, zf + 2.02, "stall_panel")  # East return panel to East wall
        g_f.box(-3.99, -1.76, va + 1.35, va + 1.43, zf + 2.106, zf + 2.15, "chrome")       # Continuous brushed-chrome headrail!
        # ADA-compliant OUTWARD-SWINGING stall door (60 deg outward into open corridor, 100% clear of divider, grab bar, TP dispenser & vanity!)
        d_ang = math.radians(60.0)
        du_d, dv_d = math.cos(d_ang), math.sin(d_ang)
        nu_d, nv_d = -dv_d, du_d
        uh_d, vh_d, dw_d, ht_d = -3.94, va + 1.484, 0.78, 0.018
        door_poly = [
            (uh_d - nu_d * ht_d, vh_d - nv_d * ht_d),
            (uh_d + du_d * dw_d - nu_d * ht_d, vh_d + dv_d * dw_d - nv_d * ht_d),
            (uh_d + du_d * dw_d + nu_d * ht_d, vh_d + dv_d * dw_d + nv_d * ht_d),
            (uh_d + nu_d * ht_d, vh_d + nv_d * ht_d),
        ]
        g_f.poly_prism(door_poly, zf + 0.28, zf + 2.00, "stall_panel")
        # Prominent brushed-chrome barrel hinges & mounting leaves linking West pilaster to outward-swung 60 deg ADA stall door!
        for hz in (zf + 0.50, zf + 1.68):
            g_f.cylinder(-3.945, va + 1.468, hz, hz + 0.095, 0.014, "chrome", 10)
            g_f.box(-3.988, -3.938, va + 1.41, va + 1.472, hz + 0.012, hz + 0.082, "chrome")
        # Inner brushed-chrome slide latch & outer vertical pull handle (strictly >= 6mm proud of door faces -> 0 SAT!)
        for (sa, sb, o0, o1, zl, zh) in (
            (0.64, 0.74, -(ht_d + 0.024), -(ht_d + 0.006), zf + 1.08, zf + 1.13),
            (0.69, 0.72, +(ht_d + 0.006), +(ht_d + 0.028), zf + 1.00, zf + 1.18),
        ):
            hp = [
                (uh_d + du_d * sa + nu_d * o0, vh_d + dv_d * sa + nv_d * o0),
                (uh_d + du_d * sb + nu_d * o0, vh_d + dv_d * sb + nv_d * o0),
                (uh_d + du_d * sb + nu_d * o1, vh_d + dv_d * sb + nv_d * o1),
                (uh_d + du_d * sa + nu_d * o1, vh_d + dv_d * sa + nv_d * o1),
            ]
            g_f.poly_prism(hp, zl, zh, "chrome")
        # ADA Porcelain Toilet + Stainless Grab Bars WITH Wall Mounting Flanges & Return Elbows + TP Dispenser!
        add_toilet(g_f, -3.46, va + 0.02, zf + 0.020, facing="N")
        g_f.cyl_axis((-3.86, va + 0.09, zf + 0.86), (-2.94, va + 0.09, zf + 0.86), 0.018, "chrome", 10)  # rear ADA grab bar
        for gu in (-3.86, -2.94):
            g_f.cyl_axis((gu, va + 0.014, zf + 0.86), (gu, va + 0.09, zf + 0.86), 0.016, "chrome", 8)
            g_f.cyl_axis((gu, va + 0.004, zf + 0.86), (gu, va + 0.018, zf + 0.86), 0.042, "chrome", 12)   # rear wall flange!
        g_f.cyl_axis((-3.86, va + 0.16, zf + 0.86), (-3.86, va + 1.14, zf + 0.86), 0.018, "chrome", 10)  # side ADA grab bar
        for gv in (va + 0.16, va + 1.14):
            g_f.cyl_axis((-3.938, gv, zf + 0.86), (-3.86, gv, zf + 0.86), 0.016, "chrome", 8)
            g_f.cyl_axis((-3.942, gv, zf + 0.86), (-3.928, gv, zf + 0.86), 0.042, "chrome", 12)          # partition flange!
        g_f.box(-3.93, -3.82, va + 0.42, va + 0.68, zf + 0.62, zf + 0.78, "stainless")                  # TP dispenser
        add_ceiling_fixture(g_f, f"LT_F1_ADA_{ri}", -3.35, 0.5 * (va + vb), zc, power=160.0, kind="troffer", size=(0.60, 1.20))

    # ------------------------------------------------------------------
    # 3. MUSIC PRACTICE SUITE (u = +0.60..+5.08, v = +13.80..+19.40)
    # ------------------------------------------------------------------
    g_s.box(+0.60, +5.072, +13.80, +13.94, zf + 0.008, zc - 0.002, "drywall")
    g_s.box(+0.60, +5.072, +19.26, +19.40, zf + 0.008, zc - 0.002, "drywall")
    g_s.add_wall_openings("V", +0.60, T_INT, +13.94, +19.26, zf + 0.008, zc - 0.002,
                          [(+15.60, +16.56, zf + 0.008, zf + 2.12)], "drywall")
    add_framed_door(g_s, g_gl, "V", +0.60, +16.08, zf, w=0.96, h=2.12, fire_vision=True, room_plate=False)
    g_f.add_sign_panel("W", +0.60, +17.40, zf + 1.62, 0.84, 0.30, "mat_music_sign", frame_mat="dark_bronze", bezel=0.015)
    # Continuous carpet strictly wall-to-wall (+0.76..+5.072) + crisp baseboards (0 floor-to-wall gap!)
    g_f.box(+0.76, +5.072, +13.948, +19.252, zf + 0.008, zf + 0.018, "carpet_lounge")
    add_baseboard(g_f, "V", +5.08, -1, +13.95, +19.25, zf)
    add_baseboard(g_f, "U", +19.26, -1, +0.76, +5.07, zf)
    add_baseboard(g_f, "U", +13.94, +1, +0.76, +5.07, zf)
    # Acoustic walnut wall slats along North & South walls
    for ku in range(7):
        su = +1.25 + ku * 0.55
        g_f.box(su - 0.04, su + 0.04, +19.20, +19.24, zf + 0.45, zc - 0.35, "walnut")
        g_f.box(su - 0.04, su + 0.04, +13.96, +14.00, zf + 0.45, zc - 0.35, "walnut")
    add_upright_piano(g_f, +5.04, +16.60, zf + 0.018, facing="W")
    add_dining_chair(g_f, +2.40, +18.20, zf + 0.018, deg=-90.0, fab="sofa_char")
    # Warm brushed-bronze standing corner floor lamp
    g_f.cylinder(+4.55, +14.45, zf + 0.020, zf + 0.055, 0.16, "dark_bronze", 12)
    g_f.cylinder(+4.55, +14.45, zf + 0.058, zf + 1.56, 0.016, "brass", 8)
    g_f.cylinder(+4.55, +14.45, zf + 1.50, zf + 1.76, 0.17, "lamp_warm", 14, r_top=0.13)
    add_ceiling_fixture(g_f, "LT_F1_Music", +2.85, +16.60, zc, power=180.0, kind="pendant", size=(0.75, 0.75))

    # ------------------------------------------------------------------
    # 4. ACTIVITY / STUDY ROOM & COMPUTER/PRINT STATION (NE Wing: u = +5.36..+14.28, v = +13.98..+23.70)
    # ------------------------------------------------------------------
    g_f.box(+5.24, +14.26, +14.00, +23.68, zf + 0.008, zf + 0.018, "carpet_room")
    # Glass-and-drywall West partition wall separating Activity Room from Spine Corridor & Music Suite (u = +5.08)
    g_s.add_wall_openings("V", +5.08, T_INT, +13.98, +23.68, zf + 0.008, zc - 0.002,
                          [(+19.80, +21.30, zf + 0.008, zf + 2.18)], "drywall")
    # Crisp printed Study Whiteboard (ME 270 / MA 265 equations & truss!) on North wall + framed art on Music & East walls!
    g_f.add_sign_panel("S", +23.68, +9.95, zf + 1.66, 2.10, 1.08, "mat_whiteboard_notes", frame_mat="silver_pend", bezel=0.035)
    g_f.box(+9.10, +10.80, +23.56, +23.64, zf + 1.08, zf + 1.11, "silver_pend")  # marker tray
    for mi_c, (mu_c, mmat) in enumerate(((+9.45, "book_red"), (+9.68, "book_blue"), (+9.91, "book_green"))):
        g_f.box(mu_c - 0.06, mu_c + 0.06, +23.58, +23.62, zf + 1.116, zf + 1.132, mmat)
    g_f.box(+5.24, +5.28, +14.80, +18.60, zf + 0.92, zf + 2.16, "whiteboard")
    g_f.add_sign_panel("W", +5.06, +18.30, zf + 1.72, 1.15, 0.78, "mat_campus_art", frame_mat="dark_bronze", bezel=0.025)
    g_f.add_sign_panel("W", +14.26, +15.80, zf + 1.70, 1.25, 0.85, "mat_titan_art", frame_mat="dark_bronze", bezel=0.03)
    # Group study & activity tables w/ deeply curved chairs (South side)
    for tu in (+7.60, +11.60):
        add_table(g_f, tu - 1.20, tu + 1.20, +15.80, +17.10, zf + 0.018, h=0.75, top_mat="oak")
        for du in (-0.65, +0.65):
            add_dining_chair(g_f, tu + du, +15.42, zf + 0.018, deg=90.0, fab="sofa_navy")
            add_dining_chair(g_f, tu + du, +17.48, zf + 0.018, deg=-90.0, fab="sofa_navy")
    # Computer & Print Station (North side: 6 grounded workstations w/ crisp Purdue Brightspace UI, keyboards & mice!)
    add_table(g_f, +6.80, +12.60, +20.40, +21.70, zf + 0.018, h=0.75, top_mat="oak")
    for cu in (+7.80, +9.70, +11.60):
        add_workstation_monitor(g_f, cu, +21.05, zf + 0.770, facing="S", w=0.54, h=0.32, double_sided=True)
        add_ergo_chair(g_f, cu, +19.96, zf + 0.018, deg=90.0, fab="sofa_char")
        add_ergo_chair(g_f, cu, +22.14, zf + 0.018, deg=-90.0, fab="sofa_char")
    # Detailed Multi-Tray Campus ITAP Print Kiosk (dark plinth, 3 paper drawers w/ pulls, output paper tray, touchscreen & ADF scanner!)
    g_f.box(+13.12, +13.86, +20.62, +21.48, zf + 0.020, zf + 0.095, "dark_bronze")
    g_f.box(+13.10, +13.88, +20.60, +21.50, zf + 0.102, zf + 0.88, "white_trim")
    for ti_p in range(3):
        tz0 = zf + 0.14 + ti_p * 0.24
        g_f.box(+13.075, +13.092, +20.66, +21.44, tz0, tz0 + 0.20, "ceil_grid")
        g_f.box(+13.058, +13.070, +20.92, +21.18, tz0 + 0.12, tz0 + 0.15, "steel_dark")
    # Output tray recess w/ crisp white paper stack + dark scanner body + angled ITAP touchscreen!
    g_f.box(+13.14, +13.84, +20.64, +21.46, zf + 0.888, zf + 1.04, "steel_dark")
    g_f.box(+13.12, +13.52, +20.78, +21.32, zf + 0.90, zf + 0.95, "porcelain")   # printed paper stack
    g_f.box(+13.12, +13.86, +20.62, +21.48, zf + 1.048, zf + 1.18, "white_trim") # top ADF scanner lid
    g_f.box(+13.16, +13.78, +20.74, +21.36, zf + 1.186, zf + 1.24, "steel_dark") # ADF feeder
    g_f.add_sign_panel("W", +13.10, +21.05, zf + 1.11, 0.26, 0.14, "mat_monitor_ui", frame_mat="dark_bronze", bezel=0.012, offset=0.012)
    # Continuous baseboards around 1F Activity / Computer Room
    add_baseboard(g_f, "U", +23.68, -1, +5.24, +14.26, zf)
    add_baseboard(g_f, "U", +13.98, +1, +5.24, +14.26, zf)
    add_baseboard(g_f, "V", +14.28, -1, +14.00, +23.68, zf)
    add_baseboard(g_f, "V", +5.22,  +1, +14.00, +19.78, zf)
    add_ceiling_fixture(g_f, "LT_F1_Act_1", +7.80, +18.85, zc, power=210.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, "LT_F1_Act_2", +11.80, +18.85, zc, power=210.0, kind="troffer", size=(0.60, 1.20))

    # ------------------------------------------------------------------
    # 5. TITAN CLUB LOUNGE & COMMUNITY KITCHENETTE (SE Wing: u = +5.49..+14.26, v = -23.68..-14.00)
    # ------------------------------------------------------------------
    g_f.box(+5.49, +14.26, -23.68, -17.62, zf + 0.008, zf + 0.018, "carpet_lounge")
    g_f.box(+5.21, +5.48, -19.19, -17.62, zf + 0.008, zf + 0.018, "carpet_lounge")
    # Woven rug in Titan Club lounge (8mm above carpet -> 0 SAT!)
    g_f.quad((+6.20, -22.20, zf + 0.026), (+10.40, -22.20, zf + 0.026),
             (+10.40, -18.80, zf + 0.026), (+6.20, -18.80, zf + 0.026), "mat_rug_pattern", uv01=True)
    # Continuous Drywall Partition Wall behind Fireplace & Kitchenette (v = -21.80..-13.98 -> ZERO vertical light sliver!)
    g_s.box(+5.06, +5.20, -21.80, -13.98, zf + 0.008, zc - 0.002, "drywall")
    # Limestone fireplace hearth mounted strictly in front of drywall (+5.208..+5.48) + glowing embers + live Purdue TV!
    g_s.box(+5.208, +5.48, -21.80, -19.20, zf + 0.008, zc - 0.002, "limestone")
    g_f.box(+5.488, +5.56, -21.10, -19.90, zf + 0.35, zf + 0.92, "firebox")
    g_f.box(+5.565, +5.60, -20.95, -20.05, zf + 0.42, zf + 0.62, "ember")
    g_f.add_sign_panel("E", +5.48, -20.50, zf + 1.82, 1.54, 0.90, "mat_tv_campus", frame_mat="dark_bronze", bezel=0.032)
    g_f.add_sign_panel("E", +5.22, -17.40, zf + 1.72, 1.25, 0.85, "mat_titan_art", frame_mat="dark_bronze", bezel=0.03)
    g_f.add_sign_panel("E", +5.22, -15.40, zf + 1.72, 1.25, 0.85, "mat_campus_art", frame_mat="dark_bronze", bezel=0.03)
    # Plush Titan Club lounge sofas + walnut coffee table w/ books + billiard table w/ pockets/racked balls & wall cue rack!
    add_sofa(g_f, +8.40, -22.20, zf + 0.027, length=2.40, depth=0.88, facing="N", fabric="sofa_navy", pillow="sofa_gold")
    add_sofa(g_f, +9.90, -20.50, zf + 0.027, length=2.20, depth=0.88, facing="W", fabric="sofa_cream", pillow="sofa_gold")
    add_table(g_f, +7.60, +8.90, -21.05, -19.95, zf + 0.027, h=0.45, top_mat="walnut")
    g_f.box(+7.95, +8.32, -20.68, -20.42, zf + 0.482, zf + 0.514, "book_gold")
    g_f.box(+8.00, +8.35, -20.65, -20.40, zf + 0.520, zf + 0.548, "book_red")
    add_billiard_table(g_f, +11.90, -20.60, zf + 0.018)
    # Wall-mounted walnut cue rack w/ 4 vertical pool cues on South wall behind billiard table
    g_f.box(+11.40, +12.40, -23.66, -23.58, zf + 0.55, zf + 0.64, "walnut")
    g_f.box(+11.40, +12.40, -23.66, -23.58, zf + 1.82, zf + 1.90, "walnut")
    for qi in range(4):
        qu = +11.55 + qi * 0.23
        g_f.cylinder(qu, -23.60, zf + 0.648, zf + 2.02, 0.012, "oak" if qi % 2 == 0 else "walnut", 8)
    # Community Kitchenette along North wall STRICTLY BETWEEN the two SE North windows (u = +8.68..+11.25; fridge at u = +5.75..+6.65 -> 0 blocked glazing!)
    g_f.box(+5.24, +14.26, -17.60, -14.02, zf + 0.008, zf + 0.018, "laundry_tile")
    add_vanity_sink(g_f, "U", -14.02, +8.68, +11.25, zf + 0.024, out_dir=-1, n_sinks=1, h=0.90, mirror=False)
    g_f.box(+8.68, +11.25, -14.06, -14.02, zf + 0.91, zf + 1.50, "subway_tile")
    # Upper oak cabinets with crisp vertical door reveals & brushed-chrome pulls
    g_f.box(+8.68, +11.25, -14.42, -14.04, zf + 1.52, zf + 2.30, "oak")
    for ci in range(4):
        ca = +8.68 + ci * (2.57 / 4.0)
        if ci > 0:
            g_f.box(ca - 0.006, ca + 0.006, -14.438, -14.428, zf + 1.54, zf + 2.28, "dark_bronze")
        pu = ca + (0.12 if ci % 2 == 1 else (2.57 / 4.0 - 0.12))
        g_f.box(pu - 0.008, pu + 0.008, -14.442, -14.430, zf + 1.58, zf + 1.72, "chrome")
    # Detailed stainless microwave w/ dark glass door, keypad & chrome pull handle
    g_f.box(+10.48, +11.16, -14.48, -14.08, zf + 0.935, zf + 1.26, "stainless")
    g_f.box(+10.52, +10.94, -14.496, -14.488, zf + 0.975, zf + 1.22, "screen_dark")
    g_f.box(+10.98, +11.12, -14.496, -14.488, zf + 0.975, zf + 1.22, "steel_dark")
    g_f.box(+10.945, +10.962, -14.516, -14.498, zf + 1.00, zf + 1.20, "chrome")
    # Detailed split-door stainless refrigerator w/ horizontal freezer reveal, twin vertical handles & water dispenser!
    g_f.box(+5.75, +6.65, -14.78, -14.06, zf + 0.024, zf + 2.08, "stainless")
    g_f.box(+5.77, +6.63, -14.796, -14.788, zf + 1.44, zf + 1.46, "dark_bronze")
    g_f.box(+6.19, +6.21, -14.796, -14.788, zf + 0.04, zf + 1.43, "dark_bronze")
    g_f.box(+6.13, +6.155, -14.828, -14.800, zf + 0.92, zf + 1.38, "chrome")
    g_f.box(+6.245, +6.270, -14.828, -14.800, zf + 0.92, zf + 1.38, "chrome")
    g_f.box(+5.95, +6.45, -14.828, -14.800, zf + 1.50, zf + 1.525, "chrome")
    g_f.box(+5.88, +6.08, -14.798, -14.788, zf + 0.98, zf + 1.26, "steel_dark")
    # Grounded Dining Island w/ dark recessed toe-kick + 4 Barstools
    g_f.box(+7.26, +10.54, -16.74, -15.91, zf + 0.022, zf + 0.092, "dark_bronze")
    g_f.box(+7.20, +10.60, -16.80, -15.85, zf + 0.098, zf + 0.88, "oak")
    g_f.box(+7.14, +10.66, -16.92, -15.78, zf + 0.886, zf + 0.935, "quartz")
    for bu in (+7.65, +8.50, +9.35, +10.20):
        add_barstool(g_f, bu, -17.20, zf + 0.022)
    # Continuous baseboards around 1F Titan Club Lounge & Community Kitchenette
    add_baseboard(g_f, "U", -23.68, +1, +5.50, +14.26, zf)
    add_baseboard(g_f, "V", +14.28, -1, -23.68, -14.02, zf)
    add_baseboard(g_f, "V", +5.20,  +1, -19.18, -14.02, zf)
    add_ceiling_fixture(g_f, "LT_F1_Titan_1", +8.40, -20.50, zc, power=210.0, kind="pendant", size=(0.85, 0.85))
    add_ceiling_fixture(g_f, "LT_F1_Titan_2", +11.90, -20.50, zc, power=210.0, kind="pendant", size=(0.85, 0.85))
    add_ceiling_fixture(g_f, "LT_F1_Kitch",   +8.90, -15.80, zc, power=200.0, kind="troffer", size=(0.60, 1.20))

    # ------------------------------------------------------------------
    # 6. FREE RESIDENT LAUNDRY ROOM (u = -1.55..+5.052, v = -19.50..-13.80)
    #    100% UNBLOCKED West entry doorway (>2.0m clearance!), 4 Washers on South wall + 4 Dryers on East wall,
    #    transparent glass washer doors w/ recessed stainless drums, sculpted tapered HE detergent jugs & slatted baskets!
    # ------------------------------------------------------------------
    g_s.box(-1.55, +5.052, -13.94, -13.80, zf + 0.008, zc - 0.002, "drywall")
    g_s.box(-1.55, +5.052, -19.50, -19.36, zf + 0.008, zc - 0.002, "drywall")
    g_s.add_wall_openings("V", -1.55, T_INT, -19.36, -13.94, zf + 0.008, zc - 0.002,
                          [(-17.15, -16.15, zf + 0.008, zf + 2.14)], "drywall")
    add_framed_door(g_s, g_gl, "V", -1.55, -16.65, zf, w=1.00, h=2.14, fire_vision=True, room_plate=False)
    g_f.box(-1.39, +5.052, -19.35, -13.95, zf + 0.008, zf + 0.018, "laundry_tile")
    add_baseboard(g_f, "U", -13.94, -1, -1.39, +5.04, zf)
    add_baseboard(g_f, "V", +5.06, -1, -19.35, -13.95, zf)
    add_baseboard(g_f, "V", -1.41, +1, -19.35, -17.18, zf)
    add_baseboard(g_f, "V", -1.41, +1, -16.12, -13.95, zf)
    # Crisp RESIDENT LAUNDRY wall sign on North wall facing South!
    g_f.add_sign_panel("S", -13.96, +1.80, zf + 1.85, 2.10, 0.74, "mat_laundry_sign", frame_mat="dark_bronze", bezel=0.025)
    # 4 Commercial Washers cleanly along SOUTH wall (v = -19.34, facing North -> ZERO obstruction of West entry door!)
    for wu in (+0.15, +1.20, +2.25, +3.30):
        add_washer_dryer(g_f, g_gl, "U", -19.34, wu, zf + 0.018, out_dir=+1)
    # 4 Commercial Dryers along EAST wall (u = +5.00, facing West)
    for wv in (-18.15, -17.10, -16.05, -15.00):
        add_washer_dryer(g_f, g_gl, "V", +5.00, wv, zf + 0.018, out_dir=-1)
    # Dual Warm-Oak Folding Islands centered cleanly in room (u = +1.35..+2.55, v = -17.40..-14.95 -> >2.5m clear of door!)
    for fv0, fv1 in ((-17.45, -16.35), (-15.95, -14.85)):
        add_table(g_f, +1.30, +2.50, fv0, fv1, zf + 0.018, h=0.88, top_mat="oak")
        g_f.box(+1.38, +2.42, fv0 + 0.08, fv1 - 0.08, zf + 0.24, zf + 0.27, "steel_dark")
    # Refined Rounded-Rim Woven/Slatted Laundry Baskets w/ Soft Folded Linen Stacks!
    def _add_laundry_basket(bu, bv, bz, cloth_mat):
        rx, ry, bh = 0.23, 0.17, 0.21
        # Tapered smooth oval basket shell (base + upper rolled rim + slatted side body)
        g_f.cylinder(bu, bv, bz, bz + 0.020, rx * 0.82, "white_trim", 16)
        g_f.cylinder(bu, bv, bz + 0.022, bz + bh - 0.020, rx * 0.84, "white_trim", 16, r_top=rx * 0.96, cap_top=False)
        g_f.cylinder(bu, bv, bz + bh - 0.020, bz + bh, rx * 1.00, "ceil_grid", 16, r_top=rx * 1.00, cap_bot=False, cap_top=False)
        # Soft folded linen stack resting inside basket
        g_f.sphere(bu, bv, bz + 0.10, rx * 0.70, ry * 0.72, 0.065, cloth_mat, 12, 5)
        g_f.sphere(bu + 0.02, bv - 0.01, bz + 0.165, rx * 0.62, ry * 0.64, 0.052, "bed_white", 12, 5)
    _add_laundry_basket(+1.68, -16.85, zf + 0.904, "sofa_navy")
    _add_laundry_basket(+2.05, -15.35, zf + 0.904, "bed_gold")
    _add_laundry_basket(+1.88, -15.40, zf + 0.276, "sofa_cognac")
    # Sculpted Tapered HE Liquid Detergent Jugs (cylindrical body + tapered shoulder + neck + cap + ergonomic side handle!)
    def _add_detergent_jug(ju, jv, jz, body_mat, cap_mat):
        g_f.cylinder(ju, jv, jz, jz + 0.16, 0.068, body_mat, 14, r_top=0.072)
        g_f.cylinder(ju, jv, jz + 0.162, jz + 0.225, 0.072, body_mat, 14, r_top=0.030, cap_bot=False)
        g_f.cylinder(ju, jv, jz + 0.226, jz + 0.252, 0.026, "white_trim", 12, cap_bot=False)
        g_f.cylinder(ju, jv, jz + 0.254, jz + 0.292, 0.032, cap_mat, 12)
        # Sculpted curved side pour handle
        g_f.cyl_axis((ju + 0.062, jv, jz + 0.175), (ju + 0.095, jv, jz + 0.155), 0.011, body_mat, 8)
        g_f.cyl_axis((ju + 0.095, jv, jz + 0.155), (ju + 0.095, jv, jz + 0.075), 0.011, body_mat, 8)
        g_f.cyl_axis((ju + 0.095, jv, jz + 0.075), (ju + 0.062, jv, jz + 0.062), 0.011, body_mat, 8)
    _add_detergent_jug(+2.18, -17.12, zf + 0.904, "book_blue", "book_red")
    _add_detergent_jug(+1.52, -15.18, zf + 0.904, "book_red", "book_gold")
    g_f.box(+1.46, +1.70, -15.68, -15.54, zf + 0.904, zf + 0.985, "bed_gold")  # dryer sheet box
    add_ceiling_fixture(g_f, "LT_F1_Laun_1", +1.85, -17.40, zc, power=195.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, "LT_F1_Laun_2", +1.85, -15.30, zc, power=195.0, kind="troffer", size=(0.60, 1.20))

    # ------------------------------------------------------------------
    # 7. 1F CORRIDOR RUNNERS (strictly outside terrazzo Lobby!) & GROUND-FLOOR SINGLE ADA SUITES
    # ------------------------------------------------------------------
    g_f.box(-1.55, +1.76, +7.22, +13.78, zf + 0.008, zf + 0.016, "carpet_corr")
    g_f.box(-1.55, +1.76, -13.78, -7.22, zf + 0.008, zf + 0.016, "carpet_corr")
    add_ceiling_fixture(g_f, "LT_F1_Corr_N", +0.10, +10.20, zc, power=160.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, "LT_F1_Corr_S", +0.10, -10.20, zc, power=160.0, kind="troffer", size=(0.60, 1.20))
    _build_residential_wings(g_s, g_f, g_gl, fl=0, include_east_wings=False)


def _build_residential_wings(g_s: MeshBuilder, g_f: MeshBuilder, g_gl: MeshBuilder,
                             fl: int, include_east_wings: bool = True):
    """Build exact 22-suite-per-floor double-loaded residential wings (or 18 ADA suites on 1F)."""
    zf, zc = FLOOR_Z[fl], CLG_Z[fl]
    M = T_EXT + 0.01

    # 1. SW & NW WINGS (4 inner courtyard suites + 3 outer suites = 7 suites per wing, 14 total!)
    for wi, sgn in enumerate((-1, +1)):
        v_cm = sgn * 24.82           # wing corridor center
        vc0, vc1 = v_cm - 0.98, v_cm + 0.98
        g_f.box(U_WW_W + M, -5.30, vc0 + 0.02, vc1 - 0.02, zf + 0.008, zf + 0.016, "carpet_corr")
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_W{wi}_1", -18.50, v_cm, zc, power=140.0, kind="troffer", size=(0.55, 1.10))
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_W{wi}_2", -10.50, v_cm, zc, power=140.0, kind="troffer", size=(0.55, 1.10))

        # Inner courtyard 4 suites: u in [-22.18, -5.72], 4 equal bays of 4.115 m!
        inner_cuts = [-22.18, -18.065, -13.950, -9.835, -5.72]
        v_in_w = (-V_WW_IN - M) if sgn < 0 else (+V_WW_IN + M)
        v_cw_in = (vc1 - 0.00) if sgn < 0 else (vc0 - T_INT)
        ops_in = [(0.5 * (inner_cuts[k] + inner_cuts[k + 1]) - 0.46, 0.5 * (inner_cuts[k] + inner_cuts[k + 1]) + 0.46, zf + 0.008, zf + 2.12) for k in range(4)]
        g_s.add_wall_openings("U", v_cw_in, T_INT, -22.18, -5.72, zf + 0.008, zc - 0.008, ops_in, "drywall")
        for k in range(4):
            ua, ub = inner_cuts[k], inner_cuts[k + 1]
            if k > 0:
                sva, svb = (v_cw_in + T_INT, v_in_w) if sgn < 0 else (v_in_w, v_cw_in)
                g_s.box(ua - 0.07, ua + 0.07, min(sva, svb), max(sva, svb), zf + 0.008, zc - 0.008, "drywall")
            add_framed_door(g_s, g_gl, "U", v_cw_in, 0.5 * (ua + ub), zf, w=0.92, h=2.12,
                            room_plate=True, plate_dir=(-1 if sgn < 0 else +1))
            sva, svb = (v_cw_in + T_INT + 0.01, v_in_w - 0.01) if sgn < 0 else (v_in_w + 0.01, v_cw_in - 0.01)
            is_show = (fl == 1 and sgn < 0 and k == 1)
            add_single_student_suite(g_s, g_f, g_gl, ua + 0.08, ub - 0.08, min(sva, svb), max(sva, svb), zf, zc,
                                     win_side=("N" if sgn < 0 else "S"), suite_id=f"F{fl+1}_W{wi}_I{k}",
                                     accent=("bed_gold" if k % 2 == 0 else "bed_slate"), showcase=is_show)

        # Outer 3 suites west of North/South terminal wing: u in [-22.18, -12.29], 3 bays of 3.297 m!
        outer_cuts = [-22.18, -18.88, -15.59, -12.29]
        v_out_w = (-V_WW_OUT + M) if sgn < 0 else (+V_WW_OUT - M)
        v_cw_out = (vc0 - T_INT) if sgn < 0 else vc1
        ops_out = [(0.5 * (outer_cuts[k] + outer_cuts[k + 1]) - 0.46, 0.5 * (outer_cuts[k] + outer_cuts[k + 1]) + 0.46, zf + 0.008, zf + 2.12) for k in range(3)]
        g_s.add_wall_openings("U", v_cw_out, T_INT, -22.18, -12.29, zf + 0.008, zc - 0.008, ops_out, "drywall")
        for k in range(3):
            ua, ub = outer_cuts[k], outer_cuts[k + 1]
            if k > 0:
                sva, svb = (v_out_w, v_cw_out) if sgn < 0 else (v_cw_out + T_INT, v_out_w)
                g_s.box(ua - 0.07, ua + 0.07, min(sva, svb), max(sva, svb), zf + 0.008, zc - 0.008, "drywall")
            add_framed_door(g_s, g_gl, "U", v_cw_out, 0.5 * (ua + ub), zf, w=0.92, h=2.12,
                            room_plate=True, plate_dir=(+1 if sgn < 0 else -1))
            sva, svb = (v_out_w + 0.01, v_cw_out - 0.01) if sgn < 0 else (v_cw_out + T_INT + 0.01, v_out_w - 0.01)
            add_single_student_suite(g_s, g_f, g_gl, ua + 0.08, ub - 0.08, min(sva, svb), max(sva, svb), zf, zc,
                                     win_side=("S" if sgn < 0 else "N"), suite_id=f"F{fl+1}_W{wi}_O{k}",
                                     accent=("bed_slate" if k % 2 == 0 else "bed_gold"))

        # 2. NORTH & SOUTH TERMINAL WINGS (u = -11.92..-2.20, v = ±30.05..±36.80 -> 2 fully enclosed corner suites!)
        uc0, uc1 = -8.12, -6.00
        va_t, vb_t = (-V_NS_OUT + M, -V_WW_OUT + 0.02) if sgn < 0 else (V_WW_OUT - 0.02, V_NS_OUT - M)
        g_f.box(uc0 + 0.02, uc1 - 0.02, va_t, vb_t, zf + 0.008, zf + 0.016, "carpet_corr")
        dm_v = 0.5 * (va_t + vb_t)
        # Full-height corridor-side partition walls + FULL-HEIGHT CLOSING WALLS at junction (v = ±V_WW_OUT) enclosing ALL 24 terminal suites!
        g_s.add_wall_openings("V", uc0 - T_INT, T_INT, va_t, vb_t, zf + 0.008, zc - 0.008,
                              [(dm_v - 0.46, dm_v + 0.46, zf + 0.008, zf + 2.12)], "drywall")
        g_s.add_wall_openings("V", uc1, T_INT, va_t, vb_t, zf + 0.008, zc - 0.008,
                              [(dm_v - 0.46, dm_v + 0.46, zf + 0.008, zf + 2.12)], "drywall")
        v_close = (-V_WW_OUT - T_INT) if sgn < 0 else (+V_WW_OUT)
        g_s.box(U_NS_W + M, uc0 - T_INT - 0.004, v_close, v_close + T_INT, zf + 0.008, zc - 0.008, "drywall")
        g_s.box(uc1 + T_INT + 0.004, U_NS_E - M, v_close, v_close + T_INT, zf + 0.008, zc - 0.008, "drywall")
        # Baseboards along terminal wing corridor & closing junction walls
        add_baseboard(g_f, "V", uc0, +1, va_t + 0.02, dm_v - 0.48, zf)
        add_baseboard(g_f, "V", uc0, +1, dm_v + 0.48, vb_t - 0.02, zf)
        add_baseboard(g_f, "V", uc1, -1, va_t + 0.02, dm_v - 0.48, zf)
        add_baseboard(g_f, "V", uc1, -1, dm_v + 0.48, vb_t - 0.02, zf)
        add_baseboard(g_f, "U", (v_close + T_INT) if sgn < 0 else v_close, (+1 if sgn < 0 else -1), U_NS_W + M, uc0 - T_INT, zf)
        add_baseboard(g_f, "U", (v_close + T_INT) if sgn < 0 else v_close, (+1 if sgn < 0 else -1), uc1 + T_INT, U_NS_E - M, zf)
        add_framed_door(g_s, g_gl, "V", uc0 - T_INT, dm_v, zf, w=0.92, h=2.12, room_plate=True, plate_dir=+1)
        add_framed_door(g_s, g_gl, "V", uc1, dm_v, zf, w=0.92, h=2.12, room_plate=True, plate_dir=-1)
        v_s0, v_s1 = (va_t + 0.02, v_close - 0.01) if sgn < 0 else (v_close + T_INT + 0.01, vb_t - 0.02)
        add_single_student_suite(g_s, g_f, g_gl, U_NS_W + M, uc0 - T_INT - 0.01, v_s0, v_s1, zf, zc,
                                 win_side="W", suite_id=f"F{fl+1}_NS{wi}_W", accent="bed_gold")
        add_single_student_suite(g_s, g_f, g_gl, uc1 + T_INT + 0.01, U_NS_E - M, v_s0, v_s1, zf, zc,
                                 win_side="E", suite_id=f"F{fl+1}_NS{wi}_E", accent="bed_slate")
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_NS{wi}", -7.06, dm_v, zc, power=145.0, kind="troffer", size=(0.55, 1.10))

    # 3. SE & NE WINGS (2F-6F: 2 inner + 2 outer = 4 suites per wing -> 8 suites total -> 14 + 4 + 8 = 22 SUITES/FLOOR!)
    if include_east_wings:
        for ei, sgn in enumerate((-1, +1)):
            v_cm = sgn * 18.845
            vc0, vc1 = v_cm - 0.96, v_cm + 0.96
            g_f.box(+5.20, U_EW_E - M, vc0 + 0.02, vc1 - 0.02, zf + 0.008, zf + 0.016, "carpet_corr")
            add_ceiling_fixture(g_f, f"LT_F{fl+1}_E{ei}", +9.80, v_cm, zc, power=145.0, kind="troffer", size=(0.55, 1.10))
            ecuts = [+5.72, +10.005, +14.28]
            v_in_w = (-V_EW_IN - M) if sgn < 0 else (+V_EW_IN + M)
            v_out_w = (-V_EW_OUT + M) if sgn < 0 else (+V_EW_OUT - M)
            v_cw_in = vc1 if sgn < 0 else (vc0 - T_INT)
            v_cw_out = (vc0 - T_INT) if sgn < 0 else vc1
            ops_e = [(0.5 * (ecuts[k] + ecuts[k + 1]) - 0.46, 0.5 * (ecuts[k] + ecuts[k + 1]) + 0.46, zf + 0.008, zf + 2.12) for k in range(2)]
            g_s.add_wall_openings("U", v_cw_in, T_INT, +5.72, +14.28, zf + 0.008, zc - 0.008, ops_e, "drywall")
            g_s.add_wall_openings("U", v_cw_out, T_INT, +5.72, +14.28, zf + 0.008, zc - 0.008, ops_e, "drywall")
            g_s.box(+9.935, +10.075, min(v_in_w, v_cw_in + (T_INT if sgn < 0 else 0)), max(v_in_w, v_cw_in + (T_INT if sgn < 0 else 0)), zf + 0.008, zc - 0.008, "drywall")
            g_s.box(+9.935, +10.075, min(v_out_w, v_cw_out + (0 if sgn < 0 else T_INT)), max(v_out_w, v_cw_out + (0 if sgn < 0 else T_INT)), zf + 0.008, zc - 0.008, "drywall")
            for k in range(2):
                ua, ub = ecuts[k], ecuts[k + 1]
                add_framed_door(g_s, g_gl, "U", v_cw_in, 0.5 * (ua + ub), zf, w=0.92, h=2.12, room_plate=True, plate_dir=(-1 if sgn < 0 else +1))
                add_framed_door(g_s, g_gl, "U", v_cw_out, 0.5 * (ua + ub), zf, w=0.92, h=2.12, room_plate=True, plate_dir=(+1 if sgn < 0 else -1))
                svi0, svi1 = (v_cw_in + T_INT + 0.01, v_in_w - 0.01) if sgn < 0 else (v_in_w + 0.01, v_cw_in - 0.01)
                svo0, svo1 = (v_out_w + 0.01, v_cw_out - 0.01) if sgn < 0 else (v_cw_out + T_INT + 0.01, v_out_w - 0.01)
                add_single_student_suite(g_s, g_f, g_gl, ua + 0.08, ub - 0.08, min(svi0, svi1), max(svi0, svi1), zf, zc,
                                         win_side=("N" if sgn < 0 else "S"), suite_id=f"F{fl+1}_E{ei}_I{k}", accent="bed_gold")
                add_single_student_suite(g_s, g_f, g_gl, ua + 0.08, ub - 0.08, min(svo0, svo1), max(svo0, svo1), zf, zc,
                                         win_side=("S" if sgn < 0 else "N"), suite_id=f"F{fl+1}_E{ei}_O{k}", accent="bed_slate")


# ==============================================================================
# 9. UPPER FLOORS (2F-6F): TWIN DAYLIGHT BOW LIVING ROOMS, COFFEE BARS, STUDY, 22 SUITES
# ==============================================================================
def build_upper_floor(g_s: MeshBuilder, g_f: MeshBuilder, g_gl: MeshBuilder, fl: int):
    zf, zc = FLOOR_Z[fl], CLG_Z[fl]
    if fl < 5:
        add_floor_slabs(g_s, zc, FLOOR_Z[fl + 1], top_mat="carpet_room", bot_mat="act", cut_core=True)
    else:
        # Solid 6F attic slab sealing roof cavity completely (0 sky leaks!)
        add_floor_slabs(g_s, zc, Z_EAVE - 0.008, top_mat="concrete", bot_mat="act", cut_core=False)

    add_vertical_core(g_s, g_f, g_gl, fl=fl)

    # Continuous Central N-S Carpeted Corridor Runner extending seamlessly into North & South wing junctions (-24.80..+24.80!)
    g_f.box(-1.30, +1.30, -24.80, +24.80, zf + 0.008, zf + 0.016, "carpet_corr")
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_CN",  0.0, +10.20, zc, power=165.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_CS",  0.0, -10.20, zc, power=165.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_CN2", 0.0, +18.20, zc, power=175.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_CN3", 0.0, +24.20, zc, power=175.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_CS2", 0.0, -18.20, zc, power=165.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_CS3", 0.0, -24.20, zc, power=165.0, kind="troffer", size=(0.60, 1.20))

    # ------------------------------------------------------------------
    # 1. TWIN SIGNATURE DAYLIGHT FACETED BOW LIVING ROOMS & COFFEE BARS (WEST & EAST!)
    #    Directly inside the twin faceted Indiana limestone bow towers (v = -6.58..+6.58)!
    # ------------------------------------------------------------------
    for side in ("W", "E"):
        sgn = -1.0 if side == "W" else +1.0
        # Open architectural oak portal columns framing bow lounge off central corridor (u = ±1.45)
        u_col = sgn * 1.48
        g_s.box(u_col - 0.14, u_col + 0.14, -6.50, -6.20, zf + 0.008, zc - 0.008, "oak")
        g_s.box(u_col - 0.14, u_col + 0.14, +6.20, +6.50, zf + 0.008, zc - 0.008, "oak")
        g_s.box(u_col - 0.12, u_col + 0.12, -6.19, +6.19, zc - 0.22, zc - 0.004, "drywall")
        # Woven charcoal-and-gold area rug inside bow living room
        ru0, ru1 = (-5.80, -2.10) if side == "W" else (+2.10, +5.80)
        g_f.quad((ru0, -2.60, zf + 0.018), (ru1, -2.60, zf + 0.018),
                 (ru1, +2.60, zf + 0.018), (ru0, +2.60, zf + 0.018), "mat_rug_pattern", uv01=True)
        # Plush collegiate lounge sofas facing across walnut coffee table w/ view out the faceted limestone bow!
        u_sofa = sgn * 3.85
        add_sofa(g_f, u_sofa, -2.10, zf + 0.024, length=2.20, depth=0.86, facing="N",
                 fabric=("sofa_cognac" if side == "W" else "sofa_navy"), pillow="sofa_gold")
        add_sofa(g_f, u_sofa, +2.10, zf + 0.024, length=2.20, depth=0.86, facing="S",
                 fabric="sofa_cream", pillow="sofa_gold")
        add_table(g_f, u_sofa - 0.65, u_sofa + 0.65, -0.58, +0.58, zf + 0.024, h=0.44, top_mat="walnut", leg_mat="dark_bronze")
        g_f.box(u_sofa - 0.22, u_sofa + 0.10, -0.18, +0.10, zf + 0.470, zf + 0.502, "book_gold")
        g_f.box(u_sofa - 0.18, u_sofa + 0.12, -0.15, +0.12, zf + 0.508, zf + 0.536, "book_blue")
        # Flat-panel TV on South-inner accent wall + framed Purdue campus art cleanly clear of Coffee Bar cabinets!
        g_s.box(min(sgn * 1.65, sgn * 4.80), max(sgn * 1.65, sgn * 4.80), -6.58, -6.44, zf + 0.008, zc - 0.002, "accent_char")
        g_f.add_sign_panel("N", -6.44, sgn * 3.25, zf + 1.67, 1.56, 0.88, "mat_tv_campus", frame_mat="dark_bronze", bezel=0.030)
        # Cluster Coffee Bar / Kitchenette along North lounge wall (v = +6.44, u = ±1.80..±3.85) + Framed Art beside it (u = ±4.45)!
        g_s.box(min(sgn * 1.65, sgn * 4.95), max(sgn * 1.65, sgn * 4.95), +6.44, +6.58, zf + 0.008, zc - 0.002, "drywall")
        ku0, ku1 = (-3.85, -1.80) if side == "W" else (+1.80, +3.85)
        add_vanity_sink(g_f, "U", +6.42, ku0, ku1, zf + 0.008, out_dir=-1, n_sinks=1, h=0.88, mirror=False)
        g_f.box(ku0, ku1, +6.38, +6.42, zf + 0.89, zf + 1.46, "subway_tile")
        # Upper oak wall cabinets w/ crisp vertical door reveals & brushed-chrome pulls!
        g_f.box(ku0, ku1, +6.04, +6.41, zf + 1.48, zf + 2.22, "oak")
        for ci in range(3):
            ca = ku0 + ci * ((ku1 - ku0) / 3.0)
            if ci > 0:
                g_f.box(ca - 0.006, ca + 0.006, +6.022, +6.032, zf + 1.50, zf + 2.20, "dark_bronze")
            pu = ca + (0.12 if ci % 2 == 1 else ((ku1 - ku0) / 3.0 - 0.12))
            g_f.box(pu - 0.008, pu + 0.008, +6.018, +6.030, zf + 1.54, zf + 1.68, "chrome")
        # Detailed stainless microwave (dark glass door + keypad + chrome handle!) + drip coffee maker & mugs!
        g_f.box(ku1 - 0.62, ku1 - 0.06, +5.96, +6.36, zf + 0.896, zf + 1.21, "stainless")
        g_f.box(ku1 - 0.58, ku1 - 0.24, +5.944, +5.952, zf + 0.935, zf + 1.17, "screen_dark")
        g_f.box(ku1 - 0.20, ku1 - 0.09, +5.944, +5.952, zf + 0.935, zf + 1.17, "steel_dark")
        g_f.box(ku1 - 0.235, ku1 - 0.218, +5.926, +5.942, zf + 0.96, zf + 1.15, "chrome")
        g_f.box(ku0 + 0.12, ku0 + 0.36, +6.06, +6.32, zf + 0.896, zf + 1.24, "steel_dark")  # coffee maker
        g_f.cylinder(ku0 + 0.24, +6.14, zf + 0.91, zf + 1.08, 0.065, "stainless", 10)       # thermal carafe
        g_f.cylinder(ku0 + 0.46, +6.12, zf + 0.896, zf + 0.99, 0.036, "porcelain", 10)      # mug 1
        g_f.cylinder(ku0 + 0.56, +6.16, zf + 0.896, zf + 0.99, 0.036, "book_gold", 10)      # mug 2
        g_f.add_sign_panel("S", +6.44, sgn * 4.48, zf + 1.68, 0.96, 0.66, "mat_campus_art" if side == "W" else "mat_titan_art", frame_mat="dark_bronze", bezel=0.025)
        # Dinette Table + 4 Curved Chairs near Coffee Bar (v = +4.35)
        add_table(g_f, u_sofa - 0.85, u_sofa + 0.85, +3.85, +4.85, zf + 0.008, h=0.75, top_mat="oak")
        for du in (-0.42, +0.42):
            add_dining_chair(g_f, u_sofa + du, +3.48, zf + 0.008, deg=90.0, fab="sofa_navy")
            add_dining_chair(g_f, u_sofa + du, +5.22, zf + 0.008, deg=-90.0, fab="sofa_navy")
        # Daylight Study Counter + 2 Barstools overlooking courtyard inside bow!
        u_sc = sgn * 5.95
        g_f.box(u_sc - 0.28, u_sc + 0.28, -1.35, +1.35, zf + 0.88, zf + 0.93, "oak")
        for sv in (-1.20, +1.20):
            g_f.box(u_sc - 0.03, u_sc + 0.03, sv - 0.03, sv + 0.03, zf + 0.008, zf + 0.875, "steel_dark")
        for sv in (-0.65, +0.65):
            add_barstool(g_f, u_sc - sgn * 0.56, sv, zf + 0.008)
        add_potted_ficus(g_f, sgn * 5.10, -3.10, zf + 0.008, pot_r=0.22, pot_h=0.45, tree_h=1.35)
        # Baseboards inside Bow Living Rooms (South accent wall & North wall clear of kitchenette)
        add_baseboard(g_f, "U", -6.44, +1, min(sgn * 1.65, sgn * 4.80), max(sgn * 1.65, sgn * 4.80), zf)
        add_baseboard(g_f, "U", +6.44, -1, min(sgn * 3.90, sgn * 4.95), max(sgn * 3.90, sgn * 4.95), zf)
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_Bow_{side}1", u_sofa, 0.0, zc, power=210.0, kind="pendant", size=(0.85, 0.85))
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_Bow_{side}2", u_sofa, +4.35, zc, power=160.0, kind="pendant", size=(0.70, 0.70))

    # ------------------------------------------------------------------
    # 2. SHARED FLOOR STUDY ROOM (u = -4.98..-1.60, v = +7.20..+13.66) + SOUTH-SPINE READING ALCOVE + MOP-SINK
    # ------------------------------------------------------------------
    g_s.box(-4.98, -1.60, +7.20, +7.34, zf + 0.008, zc - 0.008, "drywall")
    g_s.add_wall_openings("V", -1.74, T_INT, +7.34, +13.66, zf + 0.008, zc - 0.008,
                          [(+9.90, +10.86, zf + 0.008, zf + 2.12)], "drywall")
    add_framed_door(g_s, g_gl, "V", -1.74, +10.38, zf, w=0.96, h=2.12, fire_vision=True, room_plate=True, plate_dir=+1)
    # Continuous baseboards inside Study Room & along Central Spine Corridor
    add_baseboard(g_f, "U", +7.34, +1, -4.96, -1.75, zf)
    add_baseboard(g_f, "V", -4.98, +1, +7.36, +13.64, zf)
    add_baseboard(g_f, "V", -1.74, -1, +7.36, +9.88, zf)
    add_baseboard(g_f, "V", -1.74, -1, +10.88, +13.64, zf)
    add_baseboard(g_f, "V", -1.60, +1, +7.36, +9.88, zf)
    add_baseboard(g_f, "V", -1.60, +1, +10.88, +13.64, zf)
    add_baseboard(g_f, "V", +1.80, -1, -13.50, -10.88, zf)
    add_baseboard(g_f, "V", +1.80, -1, -9.90, -7.36, zf)
    # Conference Study Table + 6 Ergonomic Chairs + Whiteboard + Bookcase
    add_table(g_f, -4.10, -2.55, +8.80, +12.10, zf + 0.008, h=0.75, top_mat="oak")
    for cv in (+9.35, +10.45, +11.55):
        add_ergo_chair(g_f, -4.45, cv, zf + 0.008, deg=0.0, fab="sofa_char")
        add_ergo_chair(g_f, -2.20, cv, zf + 0.008, deg=180.0, fab="sofa_char")
    g_f.box(-4.40, -2.20, +7.36, +7.40, zf + 0.92, zf + 2.12, "whiteboard")
    add_bookcase(g_f, -3.30, +13.64, zf + 0.008, width=1.60, facing="S", h=1.80)
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_Study", -3.35, +10.45, zc, power=190.0, kind="troffer", size=(0.60, 1.20))

    # Furnished South-Spine Quiet Reading / Study Alcove (u = -4.98..-1.60, v = -13.66..-7.20 -> eliminates bare void!)
    g_f.quad((-4.55, -12.60, zf + 0.018), (-1.95, -12.60, zf + 0.018),
             (-1.95, -8.20, zf + 0.018), (-4.55, -8.20, zf + 0.018), "mat_rug_pattern", uv01=True)
    add_bookcase(g_f, -3.30, -13.62, zf + 0.008, width=1.60, facing="N", h=1.80)
    add_sofa(g_f, -3.45, -11.45, zf + 0.022, length=1.70, depth=0.82, facing="N", fabric="sofa_navy", pillow="sofa_gold")
    add_sofa(g_f, -3.45, -9.25, zf + 0.022, length=1.70, depth=0.82, facing="S", fabric="sofa_cognac", pillow="sofa_gold")
    add_table(g_f, -4.05, -2.85, -10.70, -10.00, zf + 0.022, h=0.44, top_mat="walnut", leg_mat="dark_bronze")
    add_baseboard(g_f, "V", -4.98, +1, -13.64, -7.22, zf)
    add_baseboard(g_f, "U", -13.66, +1, -4.96, -1.65, zf)
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_ReadAlcove", -3.35, -10.40, zc, power=175.0, kind="pendant", size=(0.75, 0.75))

    # Mop-Sink Custodial Room (u = +1.80..+4.98, v = -13.66..-7.20)
    g_s.box(+1.80, +4.98, -7.34, -7.20, zf + 0.008, zc - 0.008, "drywall")
    g_s.box(+1.80, +4.98, -13.66, -13.52, zf + 0.008, zc - 0.008, "drywall")
    g_s.add_wall_openings("V", +1.80, T_INT, -13.52, -7.34, zf + 0.008, zc - 0.008,
                          [(-10.85, -9.93, zf + 0.008, zf + 2.12)], "drywall")
    add_framed_door(g_s, g_gl, "V", +1.80, -10.39, zf, w=0.92, h=2.12, room_plate=False)
    g_f.box(+1.96, +4.96, -13.50, -7.36, zf + 0.008, zf + 0.018, "laundry_tile")
    g_f.box(+3.80, +4.85, -13.20, -12.15, zf + 0.022, zf + 0.42, "porcelain")  # floor mop basin

    # ------------------------------------------------------------------
    # 3. 22 FURNISHED SINGLE-OCCUPANCY STUDENT SUITES WITH EN-SUITE BATHROOMS
    # ------------------------------------------------------------------
    _build_residential_wings(g_s, g_f, g_gl, fl=fl, include_east_wings=True)


# ==============================================================================
# 10. MAIN SCENE BUILD, NATIVE CYCLES LIGHTS & CLEAN PORTABLE EXPORT
# ==============================================================================
def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    imgs = load_and_pack_textures()
    mats = build_materials(imgs)
    LIGHTS_SPEC.clear()

    g_shell = MeshBuilder("FSTW_ExteriorShell", mats)
    g_trim  = MeshBuilder("FSTW_ExteriorTrim",  mats)
    g_roof  = MeshBuilder("FSTW_MultiGableRoof", mats)
    g_glass = MeshBuilder("FSTW_Glazing",       mats)
    g_igl   = MeshBuilder("FSTW_InteriorGlazing", mats)
    g_site  = MeshBuilder("FSTW_Courtyards",    mats)
    g_f1_s  = MeshBuilder("FSTW_F1_Structure",  mats)
    g_f1_f  = MeshBuilder("FSTW_F1_Furnishings", mats)
    g_f2_s  = MeshBuilder("FSTW_F2_Structure",  mats)
    g_f2_f  = MeshBuilder("FSTW_F2_Furnishings", mats)
    g_up_s  = MeshBuilder("FSTW_F3_F6_Structure", mats)
    g_up_f  = MeshBuilder("FSTW_F3_F6_Furnishings", mats)

    build_exterior_shell(g_shell, g_trim, g_roof, g_glass, g_site)
    build_ground_floor(g_f1_s, g_f1_f, g_igl)
    build_upper_floor(g_f2_s, g_f2_f, g_igl, fl=1)
    for fl in (2, 3, 4, 5):
        build_upper_floor(g_up_s, g_up_f, g_igl, fl=fl)

    objs = []
    for grp, do_recalc in (
        (g_shell, True), (g_trim, True), (g_roof, True),
        (g_glass, False), (g_igl, False), (g_site, True),
        (g_f1_s, True), (g_f1_f, True), (g_f2_s, True), (g_f2_f, True),
        (g_up_s, True), (g_up_f, True),
    ):
        objs.append(grp.finalize(coll, root, recalc_normals=do_recalc))

    # Instantiate 100% Native Invisible Cycles AREA Lights paired 1:1 beneath physical luminaires!
    for name, (lu, lv, lz), (sx, sy), power, col in LIGHTS_SPEC:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = power
        ldata.color = col
        ldata.spread = math.radians(145.0)
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = W(lu, lv, lz)
        lobj.rotation_euler = (0.0, 0.0, THETA)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        lobj.visible_shadow = False
        coll.objects.link(lobj)
        lobj.parent = root

    # Ensure zero stray cameras, fonts, or unpacked images
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam)
    for ft in list(bpy.data.fonts):
        try:
            bpy.data.fonts.remove(ft)
        except Exception:
            pass
    for im in bpy.data.images:
        if im.packed_file is None and im.source != "GENERATED":
            im.pack()

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"FSTW_SECOND_PASS_SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(objs)} meshes: {tot_v} verts / {tot_f} faces, {len(LIGHTS_SPEC)} invisible AREA lights, {len(bpy.data.images)} packed images)")


if __name__ == "__main__":
    build_all()
