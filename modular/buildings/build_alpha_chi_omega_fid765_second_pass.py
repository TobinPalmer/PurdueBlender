"""
Second-Pass Museum-Grade Builder — R202 Alpha Chi Omega (Alpha Beta Chapter, 851 David Ross Rd)
Asset ID: alpha_chi_omega_fid765
Contract: local_coordinates=True (origin at GIS FID 765 centroid X=-1081.0865, Y=+817.2397),
          Scene=Building_alpha_chi_omega_fid765, Collection=Asset_alpha_chi_omega_fid765,
          Root=AssetRoot_alpha_chi_omega_fid765 at (0,0,0), Z >= 0.00m.
"""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "alpha_chi_omega_fid765"
OUT_BLEND = REPO / "modular" / "buildings" / f"{ASSET_ID}.blend"
TEX_DIR = REPO / "audit" / ASSET_ID / "second_pass" / "textures"

# Exact Building Principal Bearing from Purdue GIS FID 765 (orthogonal to <= 0.02 deg!)
# +u = SW -> NE along front facade; +v = SE -> NW toward rear Kampen Golf Course
THETA = math.radians(46.28)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def W(u: float, v: float, z: float) -> tuple[float, float, float]:
    return (u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z)

# Exact 19-Vertex GIS FID 765 Envelope Coordinates (meters, building-aligned u,v)
U_SW = -18.53
U_CL = -10.78
U_NW_L = -7.13
U_NW_R = +6.86
U_CR = +10.93
U_NE = +18.69
U_NE_BAY = +19.13  # NE projecting end bay (v = -5.77..-3.89)

V_FRONT = -11.06    # Projecting central front block (u = -10.78..+10.93)
V_WING_F = -8.88    # Recessed SW & NE wing front faces
V_PORT_BK = -8.88   # Recessed 3-arch front portico back wall (aligns cleanly with wing fronts!)
V_REAR_BAR = +1.32  # Main bar rear face
V_NW_END = +16.56   # Rear NW stem end face

T_EXT = 0.36
T_INT = 0.14

# Vertical Datums (2 full red-brick stories + 3rd-story steep charcoal-slate mansard = 10.16m = 33.3 ft -> exact GIS Extrution=33 ft!)
Z_GRADE = 0.00
Z_PLINTH = 0.48
FLOOR_Z = [0.35, 3.65, 6.95]
CLG_Z   = [3.45, 6.75, 9.92]
Z_EAVE  = 7.06
Z_MANS_0 = 7.22
Z_MANS_1 = 10.16
M_INSET  = 1.04     # Steep ~70.5 deg French Second Empire mansard horizontal taper
Z_DECK   = 10.08
Z_PED_APEX = 10.62

LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []


# ==============================================================================
# 1. PACKED RGBA TEXTURE LOADER & PROCEDURAL PBR MATERIAL LIBRARY (0 FLAT SHADERS!)
# ==============================================================================
def load_and_pack_textures() -> dict[str, bpy.types.Image]:
    imgs: dict[str, bpy.types.Image] = {}
    files = {
        "chalkboard":  "axo_chalkboard_mural.png",
        "lyre_wall":   "axo_lyre_wall_logo.png",
        "centennial":  "axo_centennial_plaque.png",
        "crest":       "axo_pediment_crest.png",
        "triptych":    "axo_snack_triptych.png",
        "composite":   "axo_composite_wall.png",
        "purdue_art":  "axo_purdue_art.png",
        "carnation":   "axo_carnation_botanical.png",
        "persian_rug": "axo_persian_rug.png",
        "chevron":     "axo_chevron_pillow.png",
        "monitor_ui":  "axo_monitor_ui.png",
        "exit_sign":   "axo_exit_sign.png",
    }
    for key, fn in files.items():
        p = TEX_DIR / fn
        im = bpy.data.images.load(str(p), check_existing=False)
        im.name = f"AXO_Tex_{key}"
        im.pack()
        imgs[key] = im
    return imgs


def build_materials(imgs: dict[str, bpy.types.Image]) -> dict[str, bpy.types.Material]:
    mats: dict[str, bpy.types.Material] = {}

    def add_pbr(key, name, col, rough=0.55, metal=0.0, spec=0.42, noise_scale=14.0, noise_amp=0.08,
                bump=0.025, emit=None, emit_s=0.0, no_emit_sample=False):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Specular IOR Level"].default_value = spec
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.60
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        # Subtle color variation
        c_lo = tuple(max(0.0, c * (1.0 - noise_amp)) for c in col) + (1.0,)
        c_hi = tuple(min(1.0, c * (1.0 + noise_amp)) for c in col) + (1.0,)
        mix_c = nt.nodes.new("ShaderNodeMix")
        mix_c.data_type = "RGBA"
        mix_c.inputs["A"].default_value = c_lo
        mix_c.inputs["B"].default_value = c_hi
        nt.links.new(ns.outputs["Fac"], mix_c.inputs["Factor"])
        nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])
        # Roughness variation
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0.02, rough - 0.06)
        mr.inputs["To Max"].default_value = min(0.98, rough + 0.06)
        nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        if bump > 0.001:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            bp.inputs["Distance"].default_value = 0.008
            nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        if emit is not None:
            bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_s
        if no_emit_sample and hasattr(m, "cycles"):
            m.cycles.emission_sampling = "NONE"
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m
        return m

    def add_uv_brick(key, name, c1, c2, mortar, rough=0.82, bw=0.28, rh=0.085, ms=0.008, offset=0.5,
                     spec=0.18, bump_s=0.38, noise_mul=0.18):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Specular IOR Level"].default_value = spec
        tc = nt.nodes.new("ShaderNodeTexCoord")
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = offset
        brk.inputs["Color1"].default_value = (*c1, 1.0)
        brk.inputs["Color2"].default_value = (*c2, 1.0)
        brk.inputs["Mortar"].default_value = (*mortar, 1.0)
        brk.inputs["Scale"].default_value = 1.0
        brk.inputs["Mortar Size"].default_value = ms
        brk.inputs["Mortar Smooth"].default_value = 0.12
        brk.inputs["Bias"].default_value = 0.0
        brk.inputs["Brick Width"].default_value = bw
        brk.inputs["Row Height"].default_value = rh
        nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
        if noise_mul > 0.0:
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = 6.5
            ns.inputs["Detail"].default_value = 8.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            mx.blend_type = "MULTIPLY"
            mx.inputs["Factor"].default_value = noise_mul
            nt.links.new(brk.outputs["Color"], mx.inputs["A"])
            nt.links.new(ns.outputs["Color"], mx.inputs["B"])
            nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_s
        bp.inputs["Distance"].default_value = 0.012
        nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m
        return m

    def add_glass(key, name, tint_out=(0.14, 0.22, 0.30), tint_in=(0.94, 0.97, 0.99), refl_min=0.16, refl_max=0.52, is_int=False):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lp = nt.nodes.new("ShaderNodeLightPath")
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.22
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        tr_out = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr_out.inputs["Color"].default_value = (*tint_out, 1.0)
        tr_in = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr_in.inputs["Color"].default_value = (*tint_in, 1.0)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (0.90, 0.95, 1.0, 1.0)
        gl.inputs["Roughness"].default_value = 0.025
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = refl_min
        mr.inputs["To Max"].default_value = refl_max
        nt.links.new(lw.outputs["Fresnel"], mr.inputs["Value"])
        mx_out = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mr.outputs["Result"], mx_out.inputs["Fac"])
        nt.links.new(tr_out.outputs["BSDF"], mx_out.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mx_out.inputs[2])
        mx_in = nt.nodes.new("ShaderNodeMixShader")
        mx_in.inputs["Fac"].default_value = 0.05 if is_int else 0.07
        nt.links.new(tr_in.outputs["BSDF"], mx_in.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mx_in.inputs[2])
        mx_side = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(geo.outputs["Backfacing"], mx_side.inputs["Fac"])
        nt.links.new(mx_out.outputs["Shader"], mx_side.inputs[1])
        nt.links.new(mx_in.outputs["Shader"], mx_side.inputs[2])
        # Shadow rays pass cleanly through architectural glass!
        mx_sh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mx_sh.inputs["Fac"])
        nt.links.new(mx_side.outputs["Shader"], mx_sh.inputs[1])
        nt.links.new(tr_in.outputs["BSDF"], mx_sh.inputs[2])
        nt.links.new(mx_sh.outputs["Shader"], out.inputs["Surface"])
        mats[key] = m
        return m

    def add_img_mat(key, name, img, rough=0.38, metal=0.05, emit_s=0.0):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.extension = "CLIP"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if emit_s > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_s
            if hasattr(m, "cycles"):
                m.cycles.emission_sampling = "NONE"
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m
        return m

    # --- Exterior Architectural Palette (Deepened physical albedos matched directly to axo_2016_ext_crop.png & axo_real_front_crop.png!) ---
    add_uv_brick("brick", "AXO_Brick_HeritageRed",
                 (0.155, 0.036, 0.022), (0.092, 0.021, 0.013), (0.24, 0.21, 0.18),
                 rough=0.86, bw=0.28, rh=0.085, ms=0.008, spec=0.14, bump_s=0.44, noise_mul=0.22)
    add_uv_brick("stone_fp", "AXO_Outdoor_StackedStone",
                 (0.22, 0.19, 0.16), (0.12, 0.10, 0.085), (0.09, 0.08, 0.07),
                 rough=0.88, bw=0.32, rh=0.09, ms=0.010, spec=0.16, bump_s=0.55, noise_mul=0.28)
    add_uv_brick("patio_paver", "AXO_Patio_BrickPaver",
                 (0.17, 0.055, 0.036), (0.12, 0.040, 0.026), (0.16, 0.15, 0.13),
                 rough=0.86, bw=0.22, rh=0.11, ms=0.009, spec=0.15, bump_s=0.32, noise_mul=0.18)
    add_uv_brick("mansard_slate", "AXO_Roof_MansardSlate",
                 (0.020, 0.024, 0.030), (0.034, 0.038, 0.046), (0.009, 0.011, 0.013),
                 rough=0.86, bw=0.30, rh=0.16, ms=0.012, spec=0.18, bump_s=0.40, noise_mul=0.18)
    add_pbr("epdm_deck",    "AXO_Roof_FlatMembrane",  (0.028, 0.030, 0.034), rough=0.90, spec=0.14, noise_scale=8.0, noise_amp=0.14, bump=0.08)
    add_pbr("limestone",    "AXO_IndianaLimestone",   (0.54, 0.50, 0.42), rough=0.78, noise_scale=4.5, noise_amp=0.14, bump=0.08, spec=0.22)
    add_pbr("cream_trim",   "AXO_Portico_CreamTrim",  (0.74, 0.70, 0.62), rough=0.54, noise_scale=8.0, noise_amp=0.07, bump=0.03, spec=0.28)
    add_pbr("white_dormer", "AXO_Dormer_WhiteTrim",   (0.86, 0.85, 0.82), rough=0.40, noise_scale=10.0, noise_amp=0.05, bump=0.02)
    add_pbr("eave_green",   "AXO_Cornice_HunterGreen",(0.014, 0.048, 0.026), rough=0.42, metal=0.20, noise_scale=12.0, noise_amp=0.08, bump=0.02)
    add_pbr("win_black",    "AXO_Window_BlackFrame",  (0.020, 0.022, 0.026), rough=0.34, metal=0.68, noise_scale=16.0, noise_amp=0.06)
    add_pbr("iron_black",   "AXO_Metal_WroughtIron",  (0.018, 0.018, 0.022), rough=0.36, metal=0.86, noise_scale=22.0, noise_amp=0.08)
    add_pbr("bronze_dark",  "AXO_Metal_DarkBronze",   (0.016, 0.011, 0.008), rough=0.30, metal=0.82)
    add_pbr("brass_gold",   "AXO_Metal_LyreGold",     (0.76, 0.54, 0.14), rough=0.22, metal=0.94)
    add_pbr("chrome",       "AXO_Metal_Chrome",       (0.84, 0.86, 0.88), rough=0.12, metal=0.96)
    add_pbr("stainless",    "AXO_Metal_Stainless",    (0.66, 0.68, 0.71), rough=0.24, metal=0.92)
    add_pbr("concrete",     "AXO_Site_Concrete",      (0.42, 0.41, 0.38), rough=0.86, noise_scale=8.0, noise_amp=0.12, bump=0.07)
    add_pbr("mulch",        "AXO_Site_DarkMulch",     (0.040, 0.026, 0.016), rough=0.95, noise_scale=28.0, noise_amp=0.24, bump=0.22)
    add_pbr("shrub_dark",   "AXO_Foliage_Boxwood",    (0.016, 0.062, 0.014), rough=0.88, spec=0.12, noise_scale=36.0, noise_amp=0.32, bump=0.30)
    add_pbr("shrub_olive",  "AXO_Foliage_Olive",      (0.032, 0.095, 0.020), rough=0.86, spec=0.14, noise_scale=32.0, noise_amp=0.30, bump=0.28)
    add_pbr("umbrella_red", "AXO_Patio_CrimsonCanvas",(0.30, 0.015, 0.022), rough=0.84, noise_scale=24.0, noise_amp=0.12, bump=0.05)

    # Glazing
    add_glass("glass_ext", "AXO_Glass_Exterior", tint_out=(0.14, 0.22, 0.30), tint_in=(0.94, 0.97, 0.99), refl_min=0.18, refl_max=0.54)
    add_glass("glass_int", "AXO_Glass_Interior", tint_out=(0.92, 0.96, 0.98), tint_in=(0.92, 0.96, 0.98), refl_min=0.04, refl_max=0.10, is_int=True)

    # --- Interior Finishes (Matched directly to axo_2016_lounge_crop.png & axo_2016_dining_crop.png!) ---
    add_pbr("wall_cream",   "AXO_Int_CreamPlaster",   (0.86, 0.83, 0.77), rough=0.78, noise_scale=12.0, noise_amp=0.05)
    add_pbr("wall_slate",   "AXO_Int_LoungeSlate",    (0.32, 0.38, 0.46), rough=0.74, noise_scale=10.0, noise_amp=0.07)
    add_pbr("wall_blush",   "AXO_Int_CarnationBlush", (0.88, 0.80, 0.80), rough=0.76, noise_scale=12.0, noise_amp=0.05)
    add_pbr("wall_sage",    "AXO_Int_OliveSageWall",  (0.64, 0.69, 0.58), rough=0.76, noise_scale=12.0, noise_amp=0.06)
    add_pbr("wall_white",   "AXO_Int_CrispWhite",     (0.91, 0.90, 0.88), rough=0.50, noise_scale=14.0, noise_amp=0.04)
    add_pbr("ceil_plaster", "AXO_Int_CeilingPlaster", (0.90, 0.89, 0.86), rough=0.84, noise_scale=10.0, noise_amp=0.04)
    add_pbr("trim_white",   "AXO_Int_MillworkWhite",  (0.92, 0.91, 0.89), rough=0.34, noise_scale=16.0, noise_amp=0.03)
    add_uv_brick("foyer_marble", "AXO_Int_FoyerMarble",
                 (0.84, 0.82, 0.78), (0.20, 0.21, 0.23), (0.56, 0.54, 0.50),
                 rough=0.20, bw=0.45, rh=0.45, ms=0.006, offset=0.5, spec=0.62, bump_s=0.04, noise_mul=0.10)
    add_uv_brick("oak_floor", "AXO_Int_HardwoodOak",
                 (0.34, 0.21, 0.11), (0.26, 0.15, 0.08), (0.14, 0.08, 0.04),
                 rough=0.34, bw=1.10, rh=0.11, ms=0.004, offset=0.38, spec=0.44, bump_s=0.08, noise_mul=0.14)
    add_pbr("carpet_lounge","AXO_Int_LoungeCarpet",   (0.24, 0.25, 0.27), rough=0.92, noise_scale=28.0, noise_amp=0.16, bump=0.08)
    add_pbr("carpet_corr",  "AXO_Int_CorridorCarpet", (0.28, 0.24, 0.23), rough=0.92, noise_scale=26.0, noise_amp=0.14, bump=0.07)
    add_pbr("carpet_bed",   "AXO_Int_BedroomCarpet",  (0.58, 0.55, 0.50), rough=0.94, noise_scale=28.0, noise_amp=0.12, bump=0.06)
    add_uv_brick("bath_tile", "AXO_Int_BathMarbleTile",
                 (0.84, 0.83, 0.81), (0.76, 0.75, 0.74), (0.58, 0.57, 0.56),
                 rough=0.24, bw=0.32, rh=0.32, ms=0.008, offset=0.0, spec=0.48, bump_s=0.06, noise_mul=0.08)
    add_uv_brick("subway_tile", "AXO_Int_SubwayTile",
                 (0.90, 0.90, 0.88), (0.85, 0.85, 0.83), (0.58, 0.58, 0.56),
                 rough=0.16, bw=0.22, rh=0.10, ms=0.007, offset=0.5, spec=0.58, bump_s=0.14, noise_mul=0.0)
    add_uv_brick("kitchen_tile", "AXO_Int_KitchenQuarry",
                 (0.32, 0.24, 0.21), (0.28, 0.21, 0.18), (0.18, 0.17, 0.16),
                 rough=0.42, bw=0.25, rh=0.25, ms=0.009, offset=0.0, spec=0.34, bump_s=0.08, noise_mul=0.08)

    # Woods, Stone, Furniture & Props
    add_pbr("walnut",       "AXO_Wood_DarkWalnut",    (0.095, 0.048, 0.024), rough=0.32, noise_scale=14.0, noise_amp=0.16, bump=0.05)
    add_pbr("mahogany",     "AXO_Wood_Mahogany",      (0.085, 0.026, 0.015), rough=0.30, noise_scale=14.0, noise_amp=0.14, bump=0.05)
    add_pbr("oak",          "AXO_Wood_WarmOak",       (0.36, 0.21, 0.10), rough=0.38, noise_scale=12.0, noise_amp=0.16, bump=0.05)
    add_pbr("quartz",       "AXO_Stone_WhiteQuartz",  (0.88, 0.87, 0.84), rough=0.16, spec=0.58, noise_scale=20.0, noise_amp=0.05)
    add_pbr("porcelain",    "AXO_Fix_Porcelain",      (0.93, 0.93, 0.92), rough=0.10, spec=0.65)
    add_pbr("mirror",       "AXO_Fix_Mirror",         (0.95, 0.96, 0.97), rough=0.018, metal=1.0, spec=1.0)
    add_pbr("stall_panel",  "AXO_Fix_StallCream",     (0.82, 0.79, 0.75), rough=0.36)
    add_pbr("piano_black",  "AXO_Prop_PianoBlack",    (0.020, 0.020, 0.024), rough=0.06, spec=0.80)
    add_pbr("red_pendant",  "AXO_Prop_RedPendant",    (0.48, 0.045, 0.055), rough=0.22, metal=0.25, spec=0.60)
    add_pbr("billiard_felt","AXO_Prop_BilliardFelt",  (0.045, 0.26, 0.12), rough=0.90)
    add_pbr("pingpong_top", "AXO_Prop_PingPongGreen", (0.048, 0.21, 0.14), rough=0.42)
    add_pbr("drape_white",  "AXO_Fab_WhiteDrapery",   (0.89, 0.88, 0.85), rough=0.86, noise_scale=22.0, noise_amp=0.06, bump=0.04)
    add_pbr("sofa_char",    "AXO_Fab_CharcoalVelvet", (0.11, 0.115, 0.13), rough=0.86)
    add_pbr("sofa_crimson", "AXO_Fab_ScarletVelvet",  (0.34, 0.042, 0.055), rough=0.82)
    add_pbr("sofa_cream",   "AXO_Fab_IvoryLinen",     (0.82, 0.79, 0.73), rough=0.86)
    add_pbr("throw_olive",  "AXO_Fab_OliveGreen",     (0.18, 0.32, 0.11), rough=0.88)
    add_pbr("bed_white",    "AXO_Lin_WhiteDuvet",     (0.91, 0.90, 0.88), rough=0.86)
    add_pbr("bed_rose",     "AXO_Lin_RoseThrow",      (0.66, 0.28, 0.34), rough=0.84)
    add_pbr("bed_sage",     "AXO_Lin_SageThrow",      (0.32, 0.44, 0.28), rough=0.84)
    add_pbr("chair_leather","AXO_Fab_CognacLeather",  (0.24, 0.10, 0.045), rough=0.42)
    add_pbr("book_red",     "AXO_Prop_BookScarlet",   (0.42, 0.06, 0.08), rough=0.76)
    add_pbr("book_olive",   "AXO_Prop_BookOlive",     (0.14, 0.28, 0.12), rough=0.76)
    add_pbr("book_navy",    "AXO_Prop_BookNavy",      (0.08, 0.16, 0.32), rough=0.76)
    add_pbr("book_gold",    "AXO_Prop_BookGold",      (0.64, 0.48, 0.16), rough=0.72)
    add_pbr("banker_green", "AXO_Prop_BankerGreen",   (0.04, 0.34, 0.12), rough=0.14, spec=0.65, emit=(0.06, 0.42, 0.14), emit_s=1.2, no_emit_sample=True)
    add_pbr("firebox",      "AXO_Prop_Firebox",       (0.035, 0.032, 0.030), rough=0.95)
    add_pbr("ember",        "AXO_Prop_FireEmber",     (1.0, 0.42, 0.06), rough=0.45, emit=(1.0, 0.44, 0.06), emit_s=12.0, no_emit_sample=True)
    add_pbr("lamp_warm",    "AXO_Lum_Warm",           (1.0, 0.95, 0.86), rough=0.20, emit=(1.0, 0.93, 0.80), emit_s=5.5, no_emit_sample=True)
    add_pbr("lamp_led",     "AXO_Lum_LED",            (0.98, 0.98, 0.96), rough=0.20, emit=(0.98, 0.97, 0.94), emit_s=4.8, no_emit_sample=True)

    # Packed RGBA Texture Materials
    add_img_mat("mat_chalkboard", "AXO_Art_ChalkboardMural", imgs["chalkboard"], rough=0.86, metal=0.0)
    add_img_mat("mat_lyre_wall",  "AXO_Sign_LyreWallLogo",   imgs["lyre_wall"],  rough=0.42, metal=0.05)
    add_img_mat("mat_centennial", "AXO_Art_CentennialPlaque",imgs["centennial"], rough=0.34, metal=0.22)
    add_img_mat("mat_crest",      "AXO_Sign_LyreMedallion",  imgs["crest"],      rough=0.28, metal=0.45)
    add_img_mat("mat_triptych",   "AXO_Art_SnackTriptych",   imgs["triptych"],   rough=0.38, metal=0.04)
    add_img_mat("mat_composite",  "AXO_Art_Composite2026",   imgs["composite"],  rough=0.36, metal=0.04)
    add_img_mat("mat_purdue_art", "AXO_Art_PurduePrint",     imgs["purdue_art"], rough=0.40, metal=0.04)
    add_img_mat("mat_carnation",  "AXO_Art_RedCarnation",    imgs["carnation"],  rough=0.40, metal=0.04)
    add_img_mat("mat_persian",    "AXO_Tex_PersianRug",      imgs["persian_rug"],rough=0.92, metal=0.0)
    add_img_mat("mat_chevron",    "AXO_Fab_ChevronPillow",   imgs["chevron"],    rough=0.86, metal=0.0)
    add_img_mat("mat_monitor",    "AXO_UI_MonitorScreen",    imgs["monitor_ui"], rough=0.18, metal=0.02, emit_s=0.65)
    add_img_mat("mat_exit",       "AXO_Sign_Exit",           imgs["exit_sign"],  rough=0.25, metal=0.05, emit_s=2.4)
    return mats


# ==============================================================================
# 2. CLEAN ZERO-INVERTED-NORMAL MULTI-MATERIAL MESH BUILDER (RIGHT-HANDED ROTATION!)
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
        t_h.normalize()
        return [(q[0] * t_h.x + q[1] * t_h.y, q[2]) for q in pts_uvz]

    def quad(self, p0, p1, p2, p3, mat_key: str, uv01: bool = False, smooth: bool = False):
        k = len(self.verts)
        for p in (p0, p1, p2, p3):
            self.verts.append(W(*p))
        fi = len(self.faces)
        self.faces.append((k, k + 1, k + 2, k + 3))
        self.f_mats.append(self._mi(mat_key))
        self.f_uvs[fi] = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] if uv01 else self._auto_uv([p0, p1, p2, p3])
        if smooth:
            self.f_smooth.add(fi)

    def tri(self, p0, p1, p2, mat_key: str, smooth: bool = False):
        k = len(self.verts)
        for p in (p0, p1, p2):
            self.verts.append(W(*p))
        fi = len(self.faces)
        self.faces.append((k, k + 1, k + 2))
        self.f_mats.append(self._mi(mat_key))
        self.f_uvs[fi] = self._auto_uv([p0, p1, p2])
        if smooth:
            self.f_smooth.add(fi)

    def box(self, u0, u1, v0, v1, z0, z1, mat_key: str, face_mats: dict[str, str | None] | None = None, uv01_top: bool = False):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        fm = face_mats or {}
        k = len(self.verts)
        pts = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        for p in pts:
            self.verts.append(W(*p))
        # Outward CCW faces in right-handed (u, v, z):
        specs = [
            ("S", (0, 1, 5, 4), [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]),
            ("N", (2, 3, 7, 6), [(u1, z0), (u0, z0), (u0, z1), (u1, z1)]),
            ("W", (3, 0, 4, 7), [(v1, z0), (v0, z0), (v0, z1), (v1, z1)]),
            ("E", (1, 2, 6, 5), [(v0, z0), (v1, z0), (v1, z1), (v0, z1)]),
            ("D", (3, 2, 1, 0), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]),
            ("U", (4, 5, 6, 7), ([(0, 0), (1, 0), (1, 1), (0, 1)] if uv01_top else [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])),
        ]
        for tag, idxs, uvs in specs:
            mk = fm[tag] if tag in fm else mat_key
            if mk is None:
                continue
            fi = len(self.faces)
            self.faces.append(tuple(k + i for i in idxs))
            self.f_mats.append(self._mi(mk))
            self.f_uvs[fi] = uvs

    def poly_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float,
                   mat_key: str, side_mat=None, top_mat=None, bot_mat=None):
        if z1 <= z0 + 1e-5 or len(poly_uv) < 3:
            return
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
                sl = math.hypot(poly_uv[ni][0] - poly_uv[i][0], poly_uv[ni][1] - poly_uv[i][1])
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

    def extrude_v(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat_key: str,
                  mat_s: str | None = None, mat_n: str | None = None):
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
        mi_s = self._mi(mat_s) if mat_s is not None else mi
        mi_n = self._mi(mat_n) if mat_n is not None else mi
        # South face (-v outward): CCW when looking from -v is +u -> +z = original CCW order!
        fi_s = len(self.faces)
        self.faces.append(tuple(ks + i for i in range(n)))
        self.f_mats.append(mi_s)
        self.f_uvs[fi_s] = [(u, z) for u, z in poly_uz]
        fi_n = len(self.faces)
        self.faces.append(tuple(kn + i for i in range(n - 1, -1, -1)))
        self.f_mats.append(mi_n)
        self.f_uvs[fi_n] = [(poly_uz[i][0], poly_uz[i][1]) for i in range(n - 1, -1, -1)]
        for i in range(n):
            ni = (i + 1) % n
            fi = len(self.faces)
            self.faces.append((ks + ni, ks + i, kn + i, kn + ni))
            self.f_mats.append(mi)
            self.f_uvs[fi] = [(v0, poly_uz[ni][1]), (v0, poly_uz[i][1]), (v1, poly_uz[i][1]), (v1, poly_uz[ni][1])]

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
        if cap_bot:
            self.faces.append(tuple(kb + i for i in range(segs - 1, -1, -1)))
            self.f_mats.append(mi)
        if cap_top and rt > 1e-4:
            self.faces.append(tuple(kt + i for i in range(segs)))
            self.f_mats.append(mi)

    def cyl_axis(self, p0, p1, r: float, mat_key: str, segs: int = 10):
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
                    mat_key: str, seed: int = 0, segs: int = 13, rings: int = 7, amp: float = 0.23):
        mi = self._mi(mat_key)
        p1, p2, p3 = seed * 1.37, seed * 2.41 + 0.7, seed * 3.19 + 1.9
        th_off = (seed * 2.399963) % (2.0 * math.pi)
        def disp(th, phi):
            return 1.0 + amp * (0.50 * math.sin(3*th + p1) * math.cos(2*phi + p2)
                                + 0.32 * math.cos(5*th - p2) * math.sin(4*phi + p1)
                                + 0.18 * math.sin(7*th + p3) * math.cos(6*phi - p3))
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
        self.verts.append(W(cu, cv, cz + rz * disp(th_off, 0.5 * math.pi)))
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

    def add_sign_panel(self, facing: str, wall_pos: float, s_c: float, z_c: float, w: float, h: float,
                       img_mat: str, frame_mat: str | None = "walnut", bezel: float = 0.028, depth: float = 0.022):
        """Right-reading framed wall plaque/art anchored flush <= 4mm from wall (0 floating props, 0 mirroring!)."""
        hw, hh = w * 0.5, h * 0.5
        d_off = 0.004
        if facing == "S":  # faces -v; left-to-right viewer is +u!
            v_b, v_f = wall_pos - d_off, wall_pos - d_off - depth
            if frame_mat:
                self.box(s_c - hw - bezel, s_c + hw + bezel, v_f, v_b, z_c - hh - bezel, z_c + hh + bezel, frame_mat)
            self.quad((s_c - hw, v_f - 0.004, z_c - hh), (s_c + hw, v_f - 0.004, z_c - hh),
                      (s_c + hw, v_f - 0.004, z_c + hh), (s_c - hw, v_f - 0.004, z_c + hh), img_mat, uv01=True)
        elif facing == "N":  # faces +v; left-to-right viewer is -u!
            v_b, v_f = wall_pos + d_off, wall_pos + d_off + depth
            if frame_mat:
                self.box(s_c - hw - bezel, s_c + hw + bezel, v_b, v_f, z_c - hh - bezel, z_c + hh + bezel, frame_mat)
            self.quad((s_c + hw, v_f + 0.004, z_c - hh), (s_c - hw, v_f + 0.004, z_c - hh),
                      (s_c - hw, v_f + 0.004, z_c + hh), (s_c + hw, v_f + 0.004, z_c + hh), img_mat, uv01=True)
        elif facing == "W":  # faces -u; left-to-right viewer is -v!
            u_b, u_f = wall_pos - d_off, wall_pos - d_off - depth
            if frame_mat:
                self.box(u_f, u_b, s_c - hw - bezel, s_c + hw + bezel, z_c - hh - bezel, z_c + hh + bezel, frame_mat)
            self.quad((u_f - 0.004, s_c + hw, z_c - hh), (u_f - 0.004, s_c - hw, z_c - hh),
                      (u_f - 0.004, s_c - hw, z_c + hh), (u_f - 0.004, s_c + hw, z_c + hh), img_mat, uv01=True)
        else:  # "E": faces +u; left-to-right viewer is +v!
            u_b, u_f = wall_pos + d_off, wall_pos + d_off + depth
            if frame_mat:
                self.box(u_b, u_f, s_c - hw - bezel, s_c + hw + bezel, z_c - hh - bezel, z_c + hh + bezel, frame_mat)
            self.quad((u_f + 0.004, s_c - hw, z_c - hh), (u_f + 0.004, s_c + hw, z_c - hh),
                      (u_f + 0.004, s_c + hw, z_c + hh), (u_f + 0.004, s_c - hw, z_c + hh), img_mat, uv01=True)

    def add_wall_openings(self, axis: str, fixed: float, t: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str = "wall_cream",
                          reveal_mat: str | None = "wall_cream", z_bands: list[tuple[float, float, str]] | None = None,
                          cap_s0_mat: str | None = None, cap_s1_mat: str | None = None):
        s_cuts = sorted(set([s0, s1] + [c for o in openings for c in (o[0], o[1]) if s0 < c < s1]))
        z_extra = []
        if z_bands:
            for za, zb, _ in z_bands:
                if z0 < za < z1: z_extra.append(za)
                if z0 < zb < z1: z_extra.append(zb)
        z_cuts = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1] + z_extra))

        def is_open(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            return any(oa <= sm <= ob and oza <= zm <= ozb for (oa, ob, oza, ozb) in openings)

        def band_mat(za, zb):
            if z_bands:
                zm = 0.5 * (za + zb)
                for b0, b1, bm in z_bands:
                    if b0 <= zm <= b1:
                        return bm
            return ext_mat

        ns, nz = len(s_cuts) - 1, len(z_cuts) - 1
        grid = [[not is_open(s_cuts[i], s_cuts[i + 1], z_cuts[j], z_cuts[j + 1]) for j in range(nz)] for i in range(ns)]
        for i in range(ns):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            for j in range(nz):
                if not grid[i][j]:
                    continue
                za, zb = z_cuts[j], z_cuts[j + 1]
                bm = band_mat(za, zb)
                fm: dict[str, str | None] = {}
                if inner_face:
                    fm[inner_face] = inner_mat
                if axis == "U":
                    fm["W"] = (None if (i > 0 and grid[i - 1][j]) else (cap_s0_mat if i == 0 and cap_s0_mat else (reveal_mat if i > 0 else bm)))
                    fm["E"] = (None if (i + 1 < ns and grid[i + 1][j]) else (cap_s1_mat if i + 1 == ns and cap_s1_mat else (reveal_mat if i + 1 < ns else bm)))
                    fm["D"] = (None if (j > 0 and grid[i][j - 1]) else (reveal_mat if j > 0 else bm))
                    fm["U"] = (None if (j + 1 < nz and grid[i][j + 1]) else (reveal_mat if j + 1 < nz else bm))
                    self.box(sa, sb, fixed, fixed + t, za, zb, bm, fm)
                else:
                    fm["S"] = (None if (i > 0 and grid[i - 1][j]) else (cap_s0_mat if i == 0 and cap_s0_mat else (reveal_mat if i > 0 else bm)))
                    fm["N"] = (None if (i + 1 < ns and grid[i + 1][j]) else (cap_s1_mat if i + 1 == ns and cap_s1_mat else (reveal_mat if i + 1 < ns else bm)))
                    fm["D"] = (None if (j > 0 and grid[i][j - 1]) else (reveal_mat if j > 0 else bm))
                    fm["U"] = (None if (j + 1 < nz and grid[i][j + 1]) else (reveal_mat if j + 1 < nz else bm))
                    self.box(fixed, fixed + t, sa, sb, za, zb, bm, fm)

    def finalize(self, coll: bpy.types.Collection, parent: bpy.types.Object, recalc_normals: bool = True) -> bpy.types.Object:
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts, [], self.faces)
        for m in self.mat_list:
            me.materials.append(m)
        uv_layer = me.uv_layers.new(name="UVMap")
        for fi, poly in enumerate(me.polygons):
            poly.material_index = self.f_mats[fi]
            poly.use_smooth = (fi in self.f_smooth)
            uvs = self.f_uvs.get(fi)
            if uvs and len(uvs) == len(poly.loop_indices):
                for li, uv in zip(poly.loop_indices, uvs):
                    uv_layer.data[li].uv = uv
        if recalc_normals and len(me.polygons) > 0:
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            bm.edges.ensure_lookup_table()
            visited: set[int] = set()
            for f in bm.faces:
                if f.index in visited:
                    continue
                comp = []
                stack = [f]
                visited.add(f.index)
                while stack:
                    cur = stack.pop()
                    comp.append(cur)
                    for e in cur.edges:
                        for nf in e.link_faces:
                            if nf.index not in visited:
                                visited.add(nf.index)
                                stack.append(nf)
                if len(comp) >= 4 and all(len(e.link_faces) == 2 for fc in comp for e in fc.edges):
                    bmesh.ops.recalc_face_normals(bm, faces=comp)
                    vol = 0.0
                    for fc in comp:
                        vs = [v.co for v in fc.verts]
                        for k in range(1, len(vs) - 1):
                            vol += vs[0].dot(vs[k].cross(vs[k + 1]))
                    if vol < 0.0:
                        bmesh.ops.reverse_faces(bm, faces=comp)
            bm.to_mesh(me)
            bm.free()
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = parent
        return obj


# ==============================================================================
# 3. EXTERIOR ARCHITECTURAL COMPONENTS (WINDOWS, DORMERS, PORTICO, MANSARD, PATIO)
# ==============================================================================
def add_framed_window(g_trim: MeshBuilder, g_glass: MeshBuilder, axis: str, wall_ext: float, t_wall: float,
                      s0: float, s1: float, z0: float, z1: float, out_dir: int,
                      n_cols: int = 2, n_rows: int = 2, keystone: bool = True, sill_limestone: bool = True):
    """Authentic tall black-framed Georgian/Second-Empire window w/ limestone sill & keystone lintel (0 SAT, outward glass!)."""
    w_in = wall_ext - out_dir * t_wall
    w_mid = wall_ext - out_dir * 0.14
    fw = 0.052
    def wbox(sa, sb, d0, d1, za, zb, mat):
        lo, hi = min(d0, d1), max(d0, d1)
        if axis == "U":
            g_trim.box(sa, sb, lo, hi, za, zb, mat)
        else:
            g_trim.box(lo, hi, sa, sb, za, zb, mat)

    # Limestone exterior sill & flat jack-arch lintel + keystone (matching axo_2016_ext_crop.png!)
    if sill_limestone:
        wbox(s0 - 0.06, s1 + 0.06, wall_ext + out_dir * 0.065, wall_ext - out_dir * 0.04, z0 - 0.085, z0 - 0.008, "limestone")
        # Interior white window sill ledge
        wbox(s0 - 0.04, s1 + 0.04, w_in + out_dir * 0.02, w_in - out_dir * 0.045, z0 - 0.035, z0 - 0.005, "trim_white")
    if keystone:
        sm = 0.5 * (s0 + s1)
        wbox(sm - 0.09, sm + 0.09, wall_ext + out_dir * 0.035, wall_ext - out_dir * 0.008, z1 + 0.008, z1 + 0.19, "limestone")

    # Black outer perimeter sash frame (vertical jambs strictly separated from horizontal head/sill by 8mm -> 0 SAT!)
    wbox(s0 + 0.008, s0 + fw, w_mid - out_dir * 0.045, w_mid + out_dir * 0.045, z0 + 0.008, z1 - 0.008, "win_black")
    wbox(s1 - fw, s1 - 0.008, w_mid - out_dir * 0.045, w_mid + out_dir * 0.045, z0 + 0.008, z1 - 0.008, "win_black")
    wbox(s0 + fw + 0.008, s1 - fw - 0.008, w_mid - out_dir * 0.045, w_mid + out_dir * 0.045, z0 + 0.008, z0 + fw, "win_black")
    wbox(s0 + fw + 0.008, s1 - fw - 0.008, w_mid - out_dir * 0.045, w_mid + out_dir * 0.045, z1 - fw, z1 - 0.008, "win_black")

    # Divided-light muntins (vertical & horizontal separated along depth by 10mm -> 0 SAT!)
    if n_cols >= 2:
        for ci in range(1, n_cols):
            sc = s0 + ci * (s1 - s0) / n_cols
            wbox(sc - 0.014, sc + 0.014, w_mid + out_dir * 0.004, w_mid + out_dir * 0.028, z0 + fw + 0.008, z1 - fw - 0.008, "win_black")
    if n_rows >= 2:
        for ri in range(1, n_rows):
            zr = z0 + ri * (z1 - z0) / n_rows
            rh = 0.020 if ri == 1 else 0.013
            wbox(s0 + fw + 0.008, s1 - fw - 0.008, w_mid - out_dir * 0.026, w_mid - out_dir * 0.004, zr - rh, zr + rh, "win_black")

    # Single-sheet OUTWARD-normal glass quad!
    gs0, gs1, gz0, gz1 = s0 + fw + 0.006, s1 - fw - 0.006, z0 + fw + 0.006, z1 - fw - 0.006
    g_d = w_mid - out_dir * 0.036
    if axis == "U":
        if out_dir < 0:  # faces -v (SE front)
            g_glass.quad((gs0, g_d, gz0), (gs1, g_d, gz0), (gs1, g_d, gz1), (gs0, g_d, gz1), "glass_ext")
        else:            # faces +v (NW rear)
            g_glass.quad((gs1, g_d, gz0), (gs0, g_d, gz0), (gs0, g_d, gz1), (gs1, g_d, gz1), "glass_ext")
    else:
        if out_dir < 0:  # faces -u (SW end)
            g_glass.quad((g_d, gs1, gz0), (g_d, gs0, gz0), (g_d, gs0, gz1), (g_d, gs1, gz1), "glass_ext")
        else:            # faces +u (NE end / patio)
            g_glass.quad((g_d, gs0, gz0), (g_d, gs1, gz0), (g_d, gs1, gz1), (g_d, gs0, gz1), "glass_ext")


def add_mansard_dormer(g_trim: MeshBuilder, g_glass: MeshBuilder, axis: str, wall_eave: float, out_dir: int,
                       s_c: float, w: float = 1.24, z0: float = 7.56, z1: float = 9.48):
    """Authentic tall white-cased segmental-arch French Second Empire mansard dormer (0 blocked glazing, 0 SAT!)."""
    # Dormer front sits cleanly proud of sloped mansard (wall_eave + out_dir*0.18), cheeks extend cleanly back into mansard
    d_fr = wall_eave + out_dir * 0.18
    d_bk = wall_eave - out_dir * 0.96
    hw = w * 0.5
    cw = 0.11

    def dbox(sa, sb, da, db, za, zb, mat):
        lo, hi = min(da, db), max(da, db)
        if axis == "U":
            g_trim.box(sa, sb, lo, hi, za, zb, mat)
        else:
            g_trim.box(lo, hi, sa, sb, za, zb, mat)

    # White cheek walls stopped cleanly 8mm below arched hood (0 SAT!) & white sill box
    dbox(s_c - hw - cw, s_c - hw, d_bk, d_fr, z0 - 0.08, z1 - 0.052, "white_dormer")
    dbox(s_c + hw, s_c + hw + cw, d_bk, d_fr, z0 - 0.08, z1 - 0.052, "white_dormer")
    dbox(s_c - hw + 0.008, s_c + hw - 0.008, d_bk, d_fr + out_dir * 0.04, z0 - 0.08, z0 - 0.008, "white_dormer")

    # Graceful curved white segmental-arch pediment hood built from 8 convex voussoir quads (0 concave N-gon SAT!)
    n_seg = 8
    arch_rise = 0.24
    lo_h, hi_h = min(d_bk, d_fr + out_dir * 0.05), max(d_bk, d_fr + out_dir * 0.05)
    for k in range(n_seg):
        t0 = -1.0 + 2.0 * k / n_seg
        t1 = -1.0 + 2.0 * (k + 1) / n_seg
        s_a = s_c + (hw + cw + 0.03) * t0
        s_b = s_c + (hw + cw + 0.03) * t1
        z_bot_a = z1 - 0.042 + 0.14 * (1.0 - t0 * t0)
        z_bot_b = z1 - 0.042 + 0.14 * (1.0 - t1 * t1)
        z_top_a = z1 + 0.08 + arch_rise * (1.0 - t0 * t0)
        z_top_b = z1 + 0.08 + arch_rise * (1.0 - t1 * t1)
        # Tiny 1mm bevel gap between radial joints prevents any coplanar joint artifact
        q_poly = [(s_a + 0.001, z_bot_a), (s_b - 0.001, z_bot_b), (s_b - 0.001, z_top_b), (s_a + 0.001, z_top_a)]
        if axis == "U":
            g_trim.extrude_v(q_poly, lo_h, hi_h, "white_dormer")
        else:
            g_trim.extrude_u(q_poly, lo_h, hi_h, "white_dormer")

    # Black-framed tall 2-over-2 dormer sash + outward glass quad (100% clear of mansard roof!)
    fw = 0.048
    w_d = d_fr - out_dir * 0.07
    dbox(s_c - hw + 0.008, s_c - hw + fw, w_d - out_dir * 0.035, w_d + out_dir * 0.035, z0 + 0.008, z1 - 0.052, "win_black")
    dbox(s_c + hw - fw, s_c + hw - 0.008, w_d - out_dir * 0.035, w_d + out_dir * 0.035, z0 + 0.008, z1 - 0.052, "win_black")
    dbox(s_c - hw + fw + 0.008, s_c + hw - fw - 0.008, w_d - out_dir * 0.035, w_d + out_dir * 0.035, z0 + 0.008, z0 + fw, "win_black")
    dbox(s_c - hw + fw + 0.008, s_c + hw - fw - 0.008, w_d - out_dir * 0.035, w_d + out_dir * 0.035, z1 - 0.052 - fw, z1 - 0.052, "win_black")
    dbox(s_c - 0.013, s_c + 0.013, w_d + out_dir * 0.005, w_d + out_dir * 0.024, z0 + fw + 0.008, z1 - 0.052 - fw - 0.008, "win_black")
    zm = 0.5 * (z0 + z1 - 0.04)
    dbox(s_c - hw + fw + 0.008, s_c + hw - fw - 0.008, w_d - out_dir * 0.024, w_d - out_dir * 0.005, zm - 0.016, zm + 0.016, "win_black")

    gs0, gs1, gz0, gz1 = s_c - hw + fw + 0.006, s_c + hw - fw - 0.006, z0 + fw + 0.006, z1 - 0.052 - fw - 0.006
    g_d = w_d - out_dir * 0.030
    if axis == "U":
        if out_dir < 0:
            g_glass.quad((gs0, g_d, gz0), (gs1, g_d, gz0), (gs1, g_d, gz1), (gs0, g_d, gz1), "glass_ext")
        else:
            g_glass.quad((gs1, g_d, gz0), (gs0, g_d, gz0), (gs0, g_d, gz1), (gs1, g_d, gz1), "glass_ext")
    else:
        if out_dir < 0:
            g_glass.quad((g_d, gs1, gz0), (g_d, gs0, gz0), (g_d, gs0, gz1), (g_d, gs1, gz1), "glass_ext")
        else:
            g_glass.quad((g_d, gs0, gz0), (g_d, gs1, gz0), (g_d, gs1, gz1), (g_d, gs0, gz1), "glass_ext")


def add_3d_greek_axo(g: MeshBuilder, u_c: float, v_front: float, z_c: float, scale: float = 0.86, mat_key: str = "bronze_dark"):
    """Pure-mesh 3D ΑΧΩ Greek letters (ZERO Blender FONT objects, 0 SAT crossing planes!) mounted proud on cream front pediment."""
    h = scale
    t = 0.075 * scale
    d = 0.062
    va, vb = v_front - d, v_front - 0.004

    def bar(p0, p1, w_half=t * 0.5, dv_off=0.0):
        du, dz = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(du, dz)
        if L < 1e-4: return
        nu, nz = -dz / L * w_half, du / L * w_half
        poly = [(p0[0] - nu, p0[1] - nz), (p1[0] - nu, p1[1] - nz),
                (p1[0] + nu, p1[1] + nz), (p0[0] + nu, p0[1] + nz)]
        g.extrude_v(poly, va + dv_off, vb - dv_off, mat_key)

    # Letter Α (staggered legs & crossbar -> 0 coplanar crossing SAT!)
    ua = u_c - 0.96 * h
    bar((ua - 0.32*h, z_c - 0.48*h), (ua, z_c + 0.48*h), dv_off=0.0)
    bar((ua + 0.32*h, z_c - 0.48*h), (ua, z_c + 0.48*h), dv_off=0.008)
    g.box(ua - 0.16*h, ua + 0.16*h, va + 0.015, vb - 0.015, z_c - 0.14*h, z_c - 0.05*h, mat_key)

    # Letter Χ (staggered crossing diagonals -> 0 SAT!)
    ux = u_c
    bar((ux - 0.30*h, z_c - 0.48*h), (ux + 0.30*h, z_c + 0.48*h), dv_off=0.0)
    bar((ux - 0.30*h, z_c + 0.48*h), (ux + 0.30*h, z_c - 0.48*h), dv_off=0.008)

    # Letter Ω (14 convex extruded arc voussoirs -> 0 concave N-gon artifacts, 0 SAT!)
    uo = u_c + 0.96 * h
    r_o = 0.36 * h
    r_i = r_o - t * 0.96
    n_arc = 14
    for k in range(n_arc):
        a0 = math.radians(-42.0 + 264.0 * k / n_arc + 0.4)
        a1 = math.radians(-42.0 + 264.0 * (k + 1) / n_arc - 0.4)
        q_om = [
            (uo + r_i * math.cos(a0), z_c + 0.06*h + r_i * math.sin(a0)),
            (uo + r_o * math.cos(a0), z_c + 0.06*h + r_o * math.sin(a0)),
            (uo + r_o * math.cos(a1), z_c + 0.06*h + r_o * math.sin(a1)),
            (uo + r_i * math.cos(a1), z_c + 0.06*h + r_i * math.sin(a1)),
        ]
        g.extrude_v(q_om, va, vb, mat_key)
    g.box(uo - 0.38*h, uo - 0.14*h, va + 0.008, vb - 0.008, z_c - 0.50*h, z_c - 0.40*h, mat_key)
    g.box(uo + 0.14*h, uo + 0.38*h, va + 0.008, vb - 0.008, z_c - 0.50*h, z_c - 0.40*h, mat_key)


def add_organic_shrub(mb: MeshBuilder, cu: float, cv: float, z0: float, r: float = 0.54, h: float = 0.68, seed: int = 0):
    mb.cylinder(cu, cv, z0 + 0.008, z0 + h * 0.36, r * 0.10, "walnut", segs=8)
    mats_l = ("shrub_dark", "shrub_olive")
    mb.leafy_clump(cu, cv, z0 + h * 0.55, r * 0.50, r * 0.48, h * 0.40, "shrub_dark", seed=seed * 11 + 1, segs=13, rings=7, amp=0.22)
    for k in range(4):
        ang = seed * 0.91 + k * (2.0 * math.pi / 4.0) + 0.25 * (k % 2)
        dist = r * 0.58
        mb.leafy_clump(cu + dist * math.cos(ang), cv + dist * math.sin(ang), z0 + h * (0.40 + 0.15 * (k % 2)),
                       r * 0.27, r * 0.26, h * 0.25, mats_l[(k + seed) % 2], seed=seed * 19 + k * 7 + 3, segs=10 + (k % 3), rings=5, amp=0.24)


# ==============================================================================
# 4. EXTERIOR SHELL, 3-ARCH PORTICO, MANSARD ROOF, DORMERS & REAR BRICK PATIO
# ==============================================================================
def build_exterior_shell(g_shell: MeshBuilder, g_trim: MeshBuilder, g_roof: MeshBuilder,
                         g_glass: MeshBuilder, g_site: MeshBuilder):
    T = T_EXT
    WALL_BANDS = [(0.00, Z_PLINTH, "limestone")]

    def add_ext_wall(axis: str, fixed: float, s0: float, s1: float, out_dir: int,
                     win_centers: list[float], win_w: float = 1.24, fls=(0, 1),
                     extra_ops=None, custom_wins=None, inner_mat: str = "wall_cream",
                     z_top: float = Z_EAVE, n_cols: int = 2, n_rows: int = 2,
                     cap_s0: str | None = None, cap_s1: str | None = None):
        inner_f = {"U": ("N" if out_dir == -1 else "S"), "V": ("E" if out_dir == -1 else "W")}[axis]
        wall_ext = fixed if out_dir == -1 else (fixed + T)
        ops = []
        wspecs = []
        for fl in fls:
            zf, zc = FLOOR_Z[fl], CLG_Z[fl]
            wz0 = zf + 0.72
            wz1 = zc - 0.34
            for sc in win_centers:
                oa, ob = sc - win_w * 0.5, sc + win_w * 0.5
                ops.append((oa, ob, wz0, wz1))
                wspecs.append((oa, ob, wz0, wz1, n_cols, n_rows, True, True))
        if custom_wins:
            for cw in custom_wins:
                ops.append((cw[0], cw[1], cw[2], cw[3]))
                wspecs.append(cw)
        if extra_ops:
            ops.extend(extra_ops)
        g_shell.add_wall_openings(axis, fixed, T, s0, s1, Z_GRADE, z_top, ops,
                                  ext_mat="brick", inner_face=inner_f, inner_mat=inner_mat,
                                  reveal_mat=inner_mat, z_bands=WALL_BANDS,
                                  cap_s0_mat=cap_s0, cap_s1_mat=cap_s1)
        for (oa, ob, oz0, oz1, nc, nr, ks, sl) in wspecs:
            add_framed_window(g_trim, g_glass, axis, wall_ext, T, oa, ob, oz0, oz1,
                              out_dir=out_dir, n_cols=nc, n_rows=nr, keystone=ks, sill_limestone=sl)

    # ------------------------------------------------------------------
    # A. MAIN 2-STORY RED-BRICK EXTERIOR WALLS (EXACT 19-VERTEX GIS FID 765!)
    # ------------------------------------------------------------------
    # 1. SW Recessed Wing (u = -18.53..-10.78, v = -8.88..+1.32)
    # Front SE wall (v = -8.88): 2 window columns (-16.15, -12.95) matching axo_2016_ext_crop.png!
    add_ext_wall("U", V_WING_F, U_SW + T, U_CL, -1, [-16.15, -12.95], win_w=1.24)
    # SW End wall (u = -18.53, v = -8.88..+1.32): 2 windows clear of SW projecting chimney (v=-7.6..-6.15)!
    add_ext_wall("V", U_SW, V_WING_F, V_REAR_BAR, -1, [-3.60, -0.80], win_w=1.20)
    # SW Wing Rear wall (v = +1.32, u = -18.53..-7.13): 3 windows
    add_ext_wall("U", V_REAR_BAR - T, U_SW + T, U_NW_L, +1, [-16.00, -12.60, -9.20], win_w=1.20)

    # 2. Projecting Central Front Block (u = -10.78..+10.93, v = -11.06..+1.32)
    # Left & Right forward step cheeks (u = -10.78 and u = +10.93, v = -11.06..-8.88) — interior re-entrant end-caps painted cream plaster!
    add_ext_wall("V", U_CL, V_FRONT, V_WING_F + T, -1, [], cap_s1="wall_cream")
    add_ext_wall("V", U_CR - T, V_FRONT, V_WING_F + T, +1, [], cap_s1="wall_cream")
    # Left & Right brick front piers flanking central 3-bay portico (u = -10.78..-6.60 and +6.75..+10.93)
    # 1 tall window column on each side (-8.68, +8.84) matching axo_2016_ext_crop.png!
    add_ext_wall("U", V_FRONT, U_CL + T, -6.58, -1, [-8.68], win_w=1.24)
    add_ext_wall("U", V_FRONT, +6.73, U_CR - T, -1, [+8.84], win_w=1.24)
    # Recessed Portico Back Wall (v = -8.88, u = -6.58..+6.73, Z = 0.00..7.06):
    # - 1F: Center grand double entry doors (u = -1.10..+1.25, z = 0.35..3.05) + flanking tall arched porch windows (-4.45, +4.60)
    # - 2F: 3 tall French balcony doors (-4.45, +0.075, +4.60, z = 3.65..6.35) opening onto covered loggia!
    port_back_ops = [(-1.10, +1.25, FLOOR_Z[0] + 0.004, FLOOR_Z[0] + 2.75)]
    port_custom_wins = [
        # 1F flanking paired porch multi-pane windows
        (-5.55, -3.35, FLOOR_Z[0] + 0.65, FLOOR_Z[0] + 2.72, 3, 2, False, True),
        (+3.50, +5.70, FLOOR_Z[0] + 0.65, FLOOR_Z[0] + 2.72, 3, 2, False, True),
        # 2F 3 tall French balcony doors opening onto the 2F covered loggia!
        (-5.25, -3.65, FLOOR_Z[1] + 0.04, FLOOR_Z[1] + 2.48, 2, 3, False, False),
        (-0.72, +0.88, FLOOR_Z[1] + 0.04, FLOOR_Z[1] + 2.48, 2, 3, False, False),
        (+3.80, +5.40, FLOOR_Z[1] + 0.04, FLOOR_Z[1] + 2.48, 2, 3, False, False),
    ]
    add_ext_wall("U", V_PORT_BK, -6.58, +6.73, -1, [], fls=(), extra_ops=port_back_ops, custom_wins=port_custom_wins)
    # Portico side return brick walls enclosing recessed porch ends (u = -6.58 and u = +6.73, v = -11.06..-8.88)
    g_shell.box(-6.94, -6.58, V_FRONT + T, V_PORT_BK, Z_GRADE, Z_PLINTH, "limestone")
    g_shell.box(-6.94, -6.58, V_FRONT + T, V_PORT_BK, Z_PLINTH, Z_EAVE, "brick")
    g_shell.box(+6.73, +7.09, V_FRONT + T, V_PORT_BK, Z_GRADE, Z_PLINTH, "limestone")
    g_shell.box(+6.73, +7.09, V_FRONT + T, V_PORT_BK, Z_PLINTH, Z_EAVE, "brick")

    # 3. NE Recessed Wing (u = +10.93..+18.69, v = -8.88..+1.32) + NE projecting bay (u = +18.69..+19.13, v = -5.77..-3.89)
    add_ext_wall("U", V_WING_F, U_CR, U_NE - T, -1, [+13.10, +16.30], win_w=1.24)
    # NE End wall (u = +18.69, v = -8.88..+1.32) — 2 windows clear of projecting stair/bay (-7.35, -1.20)
    add_ext_wall("V", U_NE - T, V_WING_F, V_REAR_BAR, +1, [-7.35, -1.20], win_w=1.20)
    # Subtle NE end masonry projection matching GIS V08..V11 (u = +18.69..+19.13, v = -5.77..-3.89)
    g_shell.box(U_NE + 0.006, U_NE_BAY, -5.77, -3.89, Z_GRADE, Z_PLINTH, "limestone")
    g_shell.box(U_NE + 0.006, U_NE_BAY, -5.77, -3.89, Z_PLINTH, Z_EAVE, "brick")
    # NE Wing Rear wall facing Rear Brick Patio (v = +1.32, u = +6.86..+18.69): 3 windows
    add_ext_wall("U", V_REAR_BAR - T, U_NW_R, U_NE - T, +1, [+9.40, +12.80, +16.20], win_w=1.24)

    # 4. NW Rear Stem Wing (u = -7.13..+6.86, v = +1.32..+16.56)
    # West wall of NW wing (u = -7.13, v = +1.32..+16.56): 4 windows aligned cleanly with lounge/bedrooms; interior S end-cap cream!
    add_ext_wall("V", U_NW_L, V_REAR_BAR, V_NW_END - T, -1, [+3.60, +7.20, +10.80, +14.20], win_w=1.24, inner_mat="wall_slate", cap_s0="wall_cream")
    # NW Rear End wall (v = +16.56, u = -7.13..+6.86):
    # - 1F: Solid drywall behind Rec Lounge chalkboard & arched white snack bar (EXACT axo_2016_lounge_crop.png!), 2 windows on Dining Room East half!
    # - 2F: 3 balanced bedroom windows (-4.30, -0.15, +4.00)!
    nw_end_1f_wins = [
        (+1.30, +2.64, FLOOR_Z[0] + 0.72, CLG_Z[0] - 0.34, 2, 2, True, True),
        (+3.85, +5.19, FLOOR_Z[0] + 0.72, CLG_Z[0] - 0.34, 2, 2, True, True),
    ]
    add_ext_wall("U", V_NW_END - T, U_NW_L, U_NW_R, +1, [-4.30, -0.15, +4.00], win_w=1.34, fls=(1,), custom_wins=nw_end_1f_wins)
    # EAST WALL OF NW WING OVERLOOKING REAR BRICK PATIO (u = +6.86, v = +1.32..+16.56):
    # - 1F: FULL-HEIGHT BLACK-MULLIONED DINING ROOM PICTURE WINDOWS & FRENCH PATIO DOORS (matching axo_2016_dining_crop.png!)
    # - 2F: 4 crisp Carnation Bath & Bedroom windows (+3.60, +7.20, +10.80, +14.20)!
    dining_patio_wins = [
        (+2.20, +5.40, FLOOR_Z[0] + 0.14, CLG_Z[0] - 0.18, 3, 2, False, False),  # Picture window bay 1
        (+5.75, +9.15, FLOOR_Z[0] + 0.14, CLG_Z[0] - 0.18, 3, 2, False, False),  # Center fireplace view bay 2
        (+9.50, +12.70, FLOOR_Z[0] + 0.14, CLG_Z[0] - 0.18, 3, 2, False, False), # Picture window bay 3
        (+13.05, +15.35, FLOOR_Z[0] + 0.04, CLG_Z[0] - 0.18, 2, 3, False, False),# Double black French patio doors!
    ]
    add_ext_wall("V", U_NW_R - T, V_REAR_BAR, V_NW_END - T, +1, [+3.60, +7.20, +10.80, +14.20],
                 win_w=1.24, fls=(1,), custom_wins=dining_patio_wins, cap_s0="wall_cream")

    # ------------------------------------------------------------------
    # B. SIGNATURE POST-2017 CREAM CLASSICAL FRONT PORTICO, 3 ARCHES, 2F LOGGIA & PEDIMENT
    #    (Direct match to axo_real_front_crop.png & axo_2016_ext_crop.png!)
    # ------------------------------------------------------------------
    u_p0, u_p1 = -6.58, +6.73
    v_pf = V_FRONT           # -11.06
    v_pi = V_FRONT + 0.44    # -10.62
    # 1F Portico Limestone Floor Terrace (flush with 1F Foyer Z = 0.350 -> 0 step gap!) + 2 broad front entry steps
    g_shell.box(u_p0 + 0.004, u_p1 - 0.004, v_pf - 0.12, V_PORT_BK, 0.00, FLOOR_Z[0], "limestone")
    g_site.box(-2.40, +2.55, v_pf - 0.62, v_pf - 0.128, 0.00, 0.22, "limestone")
    g_site.box(-2.60, +2.75, v_pf - 1.04, v_pf - 0.628, 0.00, 0.11, "limestone")

    # 4 Stout Cream-Limestone Ground Arcade Piers (u = -6.58..-5.88, -2.52..-1.82, +1.97..+2.67, +6.03..+6.73)
    pier_xs = [(-6.58, -5.88), (-2.52, -1.82), (+1.97, +2.67), (+6.03, +6.73)]
    for pa, pb in pier_xs:
        # Molded plinth base, pier shaft & impost capital
        g_trim.box(pa - 0.05, pb + 0.05, v_pf - 0.05, v_pi + 0.05, FLOOR_Z[0] + 0.004, 1.05, "cream_trim")
        g_trim.box(pa, pb, v_pf, v_pi, 1.058, 2.52, "cream_trim")
        g_trim.box(pa - 0.045, pb + 0.045, v_pf - 0.045, v_pi + 0.045, 2.528, 2.66, "cream_trim")

    # 3 Wide Cream-Limestone Semicircular Ground Arches (Z = 2.66..3.65)
    bay_spans = [(-5.88, -2.52), (-1.82, +1.97), (+2.67, +6.03)]
    n_arch = 12
    for ba, bb in bay_spans:
        bm = 0.5 * (ba + bb)
        br = 0.5 * (bb - ba)
        z_spring = 2.56
        z_crown = 3.38
        rise = z_crown - z_spring
        for k in range(n_arch):
            t0 = -1.0 + 2.0 * k / n_arch
            t1 = -1.0 + 2.0 * (k + 1) / n_arch
            u0_a, u1_a = bm + br * t0, bm + br * t1
            za0 = z_spring + rise * math.sqrt(max(0.0, 1.0 - t0 * t0))
            za1 = z_spring + rise * math.sqrt(max(0.0, 1.0 - t1 * t1))
            # Solid cream spandrel above semicircular arch up to 2F balcony slab bottom (Z = 3.64)
            g_trim.extrude_v([(u0_a, za0), (u1_a, za1), (u1_a, 3.642), (u0_a, 3.642)], v_pf, v_pi, "cream_trim")
        # Crisp molded limestone keystone at crown of each arch!
        g_trim.box(bm - 0.12, bm + 0.12, v_pf - 0.04, v_pf - 0.006, z_crown - 0.04, z_crown + 0.24, "limestone")

    # 1F Grand Center Double Entry Doors (u = -1.10..+1.25, v = V_PORT_BK, z = 0.35..3.10) + Gold Lyre Transom Medallion!
    g_trim.box(-1.10, -1.00, V_PORT_BK - 0.03, V_PORT_BK + T + 0.02, FLOOR_Z[0] + 0.004, FLOOR_Z[0] + 2.75, "win_black")
    g_trim.box(+1.15, +1.25, V_PORT_BK - 0.03, V_PORT_BK + T + 0.02, FLOOR_Z[0] + 0.004, FLOOR_Z[0] + 2.75, "win_black")
    g_trim.box(-0.99, +1.14, V_PORT_BK - 0.03, V_PORT_BK + T + 0.02, FLOOR_Z[0] + 2.66, FLOOR_Z[0] + 2.75, "win_black")
    g_trim.box(-0.99, +1.14, V_PORT_BK - 0.02, V_PORT_BK + 0.14, FLOOR_Z[0] + 2.18, FLOOR_Z[0] + 2.26, "win_black")
    # Twin mahogany/dark-bronze glazed entry leaves + brass lever handles
    for la, lb in ((-0.98, +0.055), (+0.095, +1.13)):
        g_trim.box(la, lb, V_PORT_BK + 0.05, V_PORT_BK + 0.12, FLOOR_Z[0] + 0.012, FLOOR_Z[0] + 0.56, "mahogany")
        g_trim.box(la, la + 0.12, V_PORT_BK + 0.05, V_PORT_BK + 0.12, FLOOR_Z[0] + 0.568, FLOOR_Z[0] + 2.172, "mahogany")
        g_trim.box(lb - 0.12, lb, V_PORT_BK + 0.05, V_PORT_BK + 0.12, FLOOR_Z[0] + 0.568, FLOOR_Z[0] + 2.172, "mahogany")
        g_trim.box(la + 0.128, lb - 0.128, V_PORT_BK + 0.05, V_PORT_BK + 0.12, FLOOR_Z[0] + 2.06, FLOOR_Z[0] + 2.172, "mahogany")
        g_glass.quad((la + 0.126, V_PORT_BK + 0.085, FLOOR_Z[0] + 0.568), (lb - 0.126, V_PORT_BK + 0.085, FLOOR_Z[0] + 0.568),
                     (lb - 0.126, V_PORT_BK + 0.085, FLOOR_Z[0] + 2.055), (la + 0.126, V_PORT_BK + 0.085, FLOOR_Z[0] + 2.055), "glass_ext")
    g_glass.quad((-0.98, V_PORT_BK + 0.085, FLOOR_Z[0] + 2.268), (+1.13, V_PORT_BK + 0.085, FLOOR_Z[0] + 2.268),
                 (+1.13, V_PORT_BK + 0.085, FLOOR_Z[0] + 2.655), (-0.98, V_PORT_BK + 0.085, FLOOR_Z[0] + 2.655), "glass_ext")
    # Brass door pulls w/ dual horizontal standoff brackets anchored flush into mahogany door stiles (0 floating!)
    for hu in (-0.04, +0.19):
        g_trim.cylinder(hu, V_PORT_BK + 0.018, FLOOR_Z[0] + 0.88, FLOOR_Z[0] + 1.18, 0.014, "brass_gold", 10)
        for hz_b in (FLOOR_Z[0] + 0.92, FLOOR_Z[0] + 1.14):
            g_trim.box(hu - 0.010, hu + 0.010, V_PORT_BK + 0.022, V_PORT_BK + 0.048, hz_b - 0.010, hz_b + 0.010, "brass_gold")
    for bu in (-4.45, +4.60):
        # Black wrought-iron porch bench (matching axo_2016_ext_crop.png!)
        g_trim.box(bu - 0.68, bu + 0.68, V_PORT_BK - 0.68, V_PORT_BK - 0.16, FLOOR_Z[0] + 0.42, FLOOR_Z[0] + 0.47, "iron_black")
        g_trim.box(bu - 0.68, bu + 0.68, V_PORT_BK - 0.20, V_PORT_BK - 0.14, FLOOR_Z[0] + 0.48, FLOOR_Z[0] + 0.90, "iron_black")
        for lu in (bu - 0.62, bu + 0.62):
            for lv in (V_PORT_BK - 0.64, V_PORT_BK - 0.18):
                g_trim.box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, FLOOR_Z[0] + 0.008, FLOOR_Z[0] + 0.415, "iron_black")

    # 2F Covered Balcony Loggia Floor Deck (Z = 3.45..3.65, flush w/ 2F floor!) + Cream Classical Entablature
    g_shell.box(u_p0 + 0.004, u_p1 - 0.004, v_pf - 0.06, V_PORT_BK, CLG_Z[0], FLOOR_Z[1], "cream_trim", {"D": "trim_white", "U": "limestone"})
    # 4 Cream Classical Square Columns on 2F Loggia (aligned strictly above the 4 ground piers!)
    for pa, pb in pier_xs:
        pc = 0.5 * (pa + pb)
        g_trim.box(pc - 0.24, pc + 0.24, v_pf + 0.02, v_pf + 0.42, FLOOR_Z[1] + 0.008, FLOOR_Z[1] + 0.18, "cream_trim")
        g_trim.box(pc - 0.19, pc + 0.19, v_pf + 0.05, v_pf + 0.39, FLOOR_Z[1] + 0.188, Z_EAVE - 0.26, "cream_trim")
        g_trim.box(pc - 0.25, pc + 0.25, v_pf + 0.01, v_pf + 0.43, Z_EAVE - 0.252, Z_EAVE - 0.06, "cream_trim")
    # 2F Upper Portico Frieze Beam & Center Segmental Arch (directly matching axo_real_front_crop.png!)
    g_trim.box(u_p0, -1.82, v_pf, v_pi, Z_EAVE - 0.22, Z_MANS_0, "cream_trim")
    g_trim.box(+1.97, u_p1, v_pf, v_pi, Z_EAVE - 0.22, Z_MANS_0, "cream_trim")
    # Center Bay graceful segmental arch rising into pediment base
    bm_c, br_c = 0.075, 1.895
    for k in range(10):
        t0, t1 = -1.0 + 2.0 * k / 10.0, -1.0 + 2.0 * (k + 1) / 10.0
        za0 = 6.32 + 0.52 * (1.0 - t0 * t0)
        za1 = 6.32 + 0.52 * (1.0 - t1 * t1)
        g_trim.extrude_v([(bm_c + br_c * t0, za0), (bm_c + br_c * t1, za1), (bm_c + br_c * t1, Z_MANS_0), (bm_c + br_c * t0, Z_MANS_0)],
                         v_pf, v_pi, "cream_trim")
    # 2F Loggia Ceiling Soffit (sealing underside of 3F floor/mansard above balcony!)
    g_shell.box(u_p0 + 0.004, u_p1 - 0.004, v_pi + 0.004, V_PORT_BK, CLG_Z[1], FLOOR_Z[2], "cream_trim", {"D": "trim_white"})

    # Black Wrought-Iron Balcony Picket Balustrade across all 3 bays + Gold 3D Alpha Chi Omega Lyre Crest at Center!
    v_rail = v_pf + 0.22
    for ba, bb in bay_spans:
        g_trim.box(ba + 0.02, bb - 0.02, v_rail - 0.025, v_rail + 0.025, FLOOR_Z[1] + 0.94, FLOOR_Z[1] + 0.99, "iron_black")
        g_trim.box(ba + 0.02, bb - 0.02, v_rail - 0.020, v_rail + 0.020, FLOOR_Z[1] + 0.08, FLOOR_Z[1] + 0.12, "iron_black")
        n_bal = int((bb - ba) / 0.16)
        for bi in range(1, n_bal):
            bu = ba + bi * (bb - ba) / n_bal
            g_trim.box(bu - 0.010, bu + 0.010, v_rail - 0.010, v_rail + 0.010, FLOOR_Z[1] + 0.128, FLOOR_Z[1] + 0.932, "iron_black")
    # Center Gold Alpha Chi Omega Lyre Medallion mounted proudly on center balcony railing (axo_2016_ext_crop.png!)
    g_trim.add_sign_panel("S", v_rail - 0.026, 0.075, FLOOR_Z[1] + 0.54, 0.62, 0.62, "mat_crest", frame_mat="brass_gold", bezel=0.028, depth=0.024)

    # 3F SIGNATURE CREAM CLASSICAL TRIANGULAR PEDIMENT + BOLD 3D DARK-BRONZE ΑΧΩ LETTERS (axo_real_front_crop.png!)
    # Seated flush atop the eave cornice (Z_EAVE + 0.04) with ZERO slate strip gap underneath!
    u_ped0, u_ped1 = -2.72, +2.87
    u_ped_c = 0.075
    z_ped0 = Z_EAVE + 0.04
    ped_poly = [(u_ped0, z_ped0), (u_ped1, z_ped0), (u_ped_c, Z_PED_APEX)]
    g_trim.extrude_v(ped_poly, v_pf - 0.02, v_pf + 1.24, "cream_trim", mat_s="cream_trim", mat_n="mansard_slate")
    # Crisp dark-charcoal/white raking cornice moldings framing pediment gable!
    for sgn_p, u_end in ((-1, u_ped0 - 0.20), (+1, u_ped1 + 0.20)):
        rake_poly = [
            (u_end, z_ped0 - 0.06), (u_ped_c, Z_PED_APEX + 0.18),
            (u_ped_c, Z_PED_APEX + 0.02), (u_end + (-0.18 if sgn_p > 0 else +0.18), z_ped0 - 0.06),
        ]
        g_trim.extrude_v(rake_poly, v_pf - 0.14, v_pf + 1.28, "white_dormer")
        cap_poly = [
            (u_end - (0.04 if sgn_p < 0 else -0.04), z_ped0 - 0.04), (u_ped_c, Z_PED_APEX + 0.24),
            (u_ped_c, Z_PED_APEX + 0.185), (u_end, z_ped0 - 0.06),
        ]
        g_roof.extrude_v(cap_poly, v_pf - 0.16, v_pf + 1.32, "mansard_slate")
    # Horizontal molded cream pediment cornice bar & bold 3D pure-mesh ΑΧΩ Greek letters!
    g_trim.box(u_ped0 - 0.16, u_ped1 + 0.16, v_pf - 0.12, v_pf + 0.02, z_ped0 - 0.04, z_ped0 + 0.12, "cream_trim")
    add_3d_greek_axo(g_trim, u_ped_c, v_pf - 0.02, z_ped0 + 1.18, scale=0.84, mat_key="bronze_dark")

    # ------------------------------------------------------------------
    # C. DARK HUNTER-GREEN/BRONZE PERIMETER-ONLY EAVE CORNICE & TRUE FRENCH MANSARD ROOF
    #    (Hollow perimeter eave ring so 3F floor interior is 100% unobstructed + flat dark EPDM deck!)
    # ------------------------------------------------------------------
    # Exact outer perimeter polygon of main T-footprint (CCW in u,v):
    outer_ring = [
        (U_SW, V_WING_F), (U_CL, V_WING_F), (U_CL, V_FRONT), (U_CR, V_FRONT),
        (U_CR, V_WING_F), (U_NE, V_WING_F), (U_NE, V_REAR_BAR), (U_NW_R, V_REAR_BAR),
        (U_NW_R, V_NW_END), (U_NW_L, V_NW_END), (U_NW_L, V_REAR_BAR), (U_SW, V_REAR_BAR),
    ]
    # Outer eave cornice ring (0.24m overhang strictly OUTSIDE outer_ring -> 0 interior encroachment!)
    eave_ring = [
        (U_SW - 0.24, V_WING_F - 0.24), (U_CL - 0.24, V_WING_F - 0.24), (U_CL - 0.24, V_FRONT - 0.24),
        (U_CR + 0.24, V_FRONT - 0.24), (U_CR + 0.24, V_WING_F - 0.24), (U_NE + 0.24, V_WING_F - 0.24),
        (U_NE + 0.24, V_REAR_BAR + 0.24), (U_NW_R + 0.24, V_REAR_BAR + 0.24), (U_NW_R + 0.24, V_NW_END + 0.24),
        (U_NW_L - 0.24, V_NW_END + 0.24), (U_NW_L - 0.24, V_REAR_BAR + 0.24), (U_SW - 0.24, V_REAR_BAR + 0.24),
    ]
    n_r = len(outer_ring)
    # Build perimeter-only dark hunter-green eave fascia/soffit segments (0 overlap at corners, 0 3F floor intrusion!)
    for i in range(n_r):
        ni = (i + 1) % n_r
        o0, o1 = outer_ring[i], outer_ring[ni]
        e0, e1 = eave_ring[i], eave_ring[ni]
        # Inset quad slightly at reflex/convex corners along edge by 0.004m -> 0 SAT!
        du, dv = e1[0] - e0[0], e1[1] - e0[1]
        L = math.hypot(du, dv)
        if L < 0.05: continue
        tx, ty = du / L * 0.004, dv / L * 0.004
        seg_poly = [
            (e0[0] + tx, e0[1] + ty), (e1[0] - tx, e1[1] - ty),
            (o1[0] - tx, o1[1] - ty), (o0[0] + tx, o0[1] + ty),
        ]
        # Ensure CCW
        area2 = sum(seg_poly[k][0]*seg_poly[(k+1)%4][1] - seg_poly[(k+1)%4][0]*seg_poly[k][1] for k in range(4))
        if area2 < 0:
            seg_poly = list(reversed(seg_poly))
        g_trim.poly_prism(seg_poly, Z_EAVE + 0.004, Z_MANS_0 - 0.004, "eave_green",
                          side_mat="eave_green", top_mat="eave_green", bot_mat="eave_green")

    # Inner mansard crest polygon (tapered inward by M_INSET = 1.04 m on EVERY exterior edge -> ~70 deg steep slate!)
    inner_ring = [
        (U_SW + M_INSET, V_WING_F + M_INSET), (U_CL + M_INSET, V_WING_F + M_INSET), (U_CL + M_INSET, V_FRONT + M_INSET),
        (U_CR - M_INSET, V_FRONT + M_INSET), (U_CR - M_INSET, V_WING_F + M_INSET), (U_NE - M_INSET, V_WING_F + M_INSET),
        (U_NE - M_INSET, V_REAR_BAR - M_INSET), (U_NW_R - M_INSET, V_REAR_BAR - M_INSET), (U_NW_R - M_INSET, V_NW_END - M_INSET),
        (U_NW_L + M_INSET, V_NW_END - M_INSET), (U_NW_L + M_INSET, V_REAR_BAR - M_INSET), (U_SW + M_INSET, V_REAR_BAR - M_INSET),
    ]
    # Build solid thick sloped mansard panels around all 12 perimeter segments (closed outward prisms -> 0 inverted shells!)
    n_r = len(outer_ring)
    for i in range(n_r):
        ni = (i + 1) % n_r
        o0, o1 = eave_ring[i], eave_ring[ni]
        in0, in1 = inner_ring[i], inner_ring[ni]
        # Outer sloped charcoal-slate mansard face (CCW outward!)
        g_roof.quad((o0[0], o0[1], Z_MANS_0), (o1[0], o1[1], Z_MANS_0),
                    (in1[0], in1[1], Z_MANS_1), (in0[0], in0[1], Z_MANS_1), "mansard_slate")
    # Flat dark-charcoal EPDM membrane upper roof deck + low mansard crest coping (matching esri_z20_aerial.png!)
    g_roof.poly_prism(inner_ring, Z_DECK - 0.14, Z_DECK, "epdm_deck",
                      side_mat="mansard_slate", top_mat="epdm_deck", bot_mat="ceil_plaster")
    # Perimeter dark-bronze mansard crest coping strip around inner_ring (inset 0.16m from corners -> 0 corner miter SAT!)
    for i in range(n_r):
        ni = (i + 1) % n_r
        p0, p1 = inner_ring[i], inner_ring[ni]
        du, dv = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(du, dv)
        if L < 0.40: continue
        tx, ty = du / L, dv / L
        nx, ny = -ty * 0.14, tx * 0.14
        q0 = (p0[0] + tx * 0.15, p0[1] + ty * 0.15)
        q1 = (p1[0] - tx * 0.15, p1[1] - ty * 0.15)
        c_poly = [q0, q1, (q1[0] + nx, q1[1] + ny), (q0[0] + nx, q0[1] + ny)]
        g_roof.poly_prism(c_poly, Z_DECK + 0.008, Z_MANS_1 + 0.04, "mansard_slate")

    # Compact Rooftop Vents & Small Central Brick Flue matching esri_z20_aerial.png!
    for vu, vv in ((-14.5, -3.8), (-12.5, -3.8), (-0.8, 12.2), (+8.2, -3.6), (+11.2, -3.6)):
        g_roof.box(vu - 0.34, vu + 0.34, vv - 0.34, vv + 0.34, Z_DECK + 0.008, Z_DECK + 0.44, "white_dormer")
        g_roof.box(vu - 0.38, vu + 0.38, vv - 0.38, vv + 0.38, Z_DECK + 0.448, Z_DECK + 0.52, "win_black")
    # Small central brick flue chimney (visible as white-capped dot right at center of T in esri_z20_aerial.png!)
    g_roof.box(-0.65, +0.65, -4.40, -3.20, Z_DECK + 0.008, Z_DECK + 1.35, "brick")
    g_roof.box(-0.75, +0.75, -4.50, -3.10, Z_DECK + 1.358, Z_DECK + 1.50, "limestone")

    # TALL PROJECTING SW END RED-BRICK CHIMNEY (axo_2016_ext_crop.png & axo_2015_ext_crop.png!)
    g_shell.box(U_SW - 0.72, U_SW - 0.006, -7.65, -6.10, Z_GRADE, Z_PLINTH, "limestone")
    g_shell.box(U_SW - 0.72, U_SW - 0.006, -7.65, -6.10, Z_PLINTH, 11.45, "brick")
    g_shell.box(U_SW - 0.80, U_SW + 0.04, -7.73, -6.02, 11.458, 11.65, "brick")
    g_trim.box(U_SW - 0.84, U_SW + 0.08, -7.77, -5.98, 11.658, 11.82, "limestone")
    # Sloped pyramidal limestone chimney crown & twin terracotta/dark flues
    g_trim.box(U_SW - 0.62, U_SW - 0.14, -7.45, -6.30, 11.828, 12.14, "limestone")

    # ------------------------------------------------------------------
    # D. 18 TALL WHITE-CASED SEGMENTAL-ARCH FRENCH MANSARD DORMERS (ALL 4 SIDES!)
    #    Aligned 1:1 above 1F/2F window columns (0 blocked dormer glazing!)
    # ------------------------------------------------------------------
    # 6 Front SE Dormers (2 SW wing + 1 left-center + pediment + 1 right-center + 2 NE wing -> EXACT axo_2016_ext_crop.png!)
    for du in (-16.15, -12.95):
        add_mansard_dormer(g_trim, g_glass, "U", V_WING_F, -1, du)
    for du in (-8.68, +8.84):
        add_mansard_dormer(g_trim, g_glass, "U", V_FRONT, -1, du)
    for du in (+13.10, +16.30):
        add_mansard_dormer(g_trim, g_glass, "U", V_WING_F, -1, du)
    # SW & NE End Dormers
    for dv in (-3.60, -0.80):
        add_mansard_dormer(g_trim, g_glass, "V", U_SW, -1, dv)
    for dv in (-7.35, -1.20):
        add_mansard_dormer(g_trim, g_glass, "V", U_NE, +1, dv)
    # Rear SW/NE Bar & NW Rear Wing Dormers
    for du in (-15.80, -12.20):
        add_mansard_dormer(g_trim, g_glass, "U", V_REAR_BAR, +1, du)
    for du in (+10.80, +15.20):
        add_mansard_dormer(g_trim, g_glass, "U", V_REAR_BAR, +1, du)
    for dv in (+5.20, +9.60, +13.60):
        add_mansard_dormer(g_trim, g_glass, "V", U_NW_L, -1, dv)
        add_mansard_dormer(g_trim, g_glass, "V", U_NW_R, +1, dv)
    for du in (-4.10, +0.00, +4.10):
        add_mansard_dormer(g_trim, g_glass, "U", V_NW_END, +1, du)

    # ------------------------------------------------------------------
    # E. RENOVATED NE REAR BRICK PATIO, MONUMENTAL STACKED-STONE OUTDOOR FIREPLACE & CRIMSON UMBRELLAS
    #    (Tucked strictly inside exact manifest local_bounds_m! Directly matches esri_z20_aerial.png & axo_2016_dining_crop.png!)
    # ------------------------------------------------------------------
    pu0, pu1 = U_NW_R + 0.04, +14.60
    pv0, pv1 = V_REAR_BAR + 0.04, +9.40
    # Herringbone red-brick patio terrace flush at Z = 0.00..0.34m right outside Dining Room French doors!
    g_site.box(pu0, pu1, pv0, pv1, 0.00, 0.34, "patio_paver")
    # Low red-brick courtyard garden wall w/ Indiana limestone coping enclosing NE & NW sides of patio
    g_site.box(pu0, pu1, pv1 - 0.34, pv1, 0.348, 1.24, "brick")
    g_site.box(pu0 - 0.04, pu1 + 0.04, pv1 - 0.38, pv1 + 0.04, 1.248, 1.34, "limestone")
    g_site.box(pu1 - 0.34, pu1, pv0, pv1 - 0.348, 0.348, 1.24, "brick")
    g_site.box(pu1 - 0.38, pu1 + 0.04, pv0, pv1 - 0.388, 1.248, 1.34, "limestone")
    # MONUMENTAL STACKED-STONE OUTDOOR FIREPLACE centered directly opposite Dining Room glass wall (v = +4.65..+7.75)!
    fp_u0, fp_u1 = pu1 - 1.38, pu1 - 0.35
    fp_v0, fp_v1 = +4.65, +7.75
    g_site.box(fp_u0 - 0.35, fp_u0 - 0.006, fp_v0 - 0.15, fp_v1 + 0.15, 0.348, 0.72, "limestone")  # raised stone hearth bench
    g_site.box(fp_u0, fp_u1, fp_v0, fp_v0 + 0.85, 0.348, 2.55, "stone_fp")
    g_site.box(fp_u0, fp_u1, fp_v1 - 0.85, fp_v1, 0.348, 2.55, "stone_fp")
    g_site.box(fp_u0 + 0.55, fp_u1, fp_v0 + 0.858, fp_v1 - 0.858, 0.348, 1.72, "firebox")
    g_site.box(fp_u0, fp_u1, fp_v0 + 0.858, fp_v1 - 0.858, 1.728, 2.55, "stone_fp")
    g_site.box(fp_u0 - 0.06, fp_u1 + 0.06, fp_v0 - 0.06, fp_v1 + 0.06, 2.558, 2.70, "limestone")  # limestone mantel cap
    g_site.box(fp_u0 + 0.18, fp_u1 - 0.08, fp_v0 + 0.65, fp_v1 - 0.65, 2.708, 4.15, "stone_fp")   # upper stone chimney stack
    g_site.box(fp_u0 + 0.12, fp_u1 - 0.02, fp_v0 + 0.59, fp_v1 - 0.59, 4.158, 4.30, "limestone")  # chimney crown
    # Glowing fire logs & warm embers inside outdoor fireplace (clearly visible from Dining Room!)
    g_site.box(fp_u0 + 0.12, fp_u0 + 0.50, fp_v0 + 1.02, fp_v1 - 1.02, 0.728, 0.88, "ember")
    g_site.cyl_axis((fp_u0 + 0.28, fp_v0 + 1.12, 0.94), (fp_u0 + 0.36, fp_v1 - 1.12, 1.02), 0.075, "walnut", 8)
    g_site.cyl_axis((fp_u0 + 0.34, fp_v0 + 1.20, 1.04), (fp_u0 + 0.24, fp_v1 - 1.20, 0.96), 0.065, "walnut", 8)

    # 2 Outdoor Patio Dining Sets w/ Iconic Crimson Patio Umbrellas (directly matching axo_2016_dining_crop.png!)
    for idx_u, (tu, tv) in enumerate(((+10.20, +3.70), (+10.30, +7.20))):
        # Wrought-iron round patio table + 4 patio chairs + tall crimson octagonal umbrella!
        g_site.cylinder(tu, tv, 0.348, 1.08, 0.045, "iron_black", 10)
        g_site.cylinder(tu, tv, 1.085, 1.125, 0.62, "iron_black", 16)
        g_site.cylinder(tu, tv, 1.132, 2.76, 0.024, "iron_black", 8)
        # Octagonal crimson canvas umbrella canopy (sloped 8-sided cone!)
        n_um = 8
        r_um = 1.32
        z_um0, z_um1 = 2.42, 2.86
        for k in range(n_um):
            a0 = 2.0 * math.pi * k / n_um
            a1 = 2.0 * math.pi * (k + 1) / n_um
            p0 = (tu + r_um * math.cos(a0), tv + r_um * math.sin(a0), z_um0)
            p1 = (tu + r_um * math.cos(a1), tv + r_um * math.sin(a1), z_um0)
            ptop = (tu, tv, z_um1)
            g_site.tri(p0, p1, ptop, "umbrella_red")
            g_site.tri(p1, p0, (tu, tv, z_um1 - 0.04), "umbrella_red")
        for c_ang in (0.4, 1.97, 3.54, 5.11):
            cu_c, cv_c = tu + 0.88 * math.cos(c_ang), tv + 0.88 * math.sin(c_ang)
            g_site.box(cu_c - 0.22, cu_c + 0.22, cv_c - 0.22, cv_c + 0.22, 0.78, 0.82, "iron_black")
            for dx_c in (-0.18, +0.18):
                for dy_c in (-0.18, +0.18):
                    g_site.box(cu_c + dx_c - 0.015, cu_c + dx_c + 0.015, cv_c + dy_c - 0.015, cv_c + dy_c + 0.015, 0.348, 0.775, "iron_black")

    # Compact Front Foundation Mulch Beds & Sculpted Organic Boxwood Hedges (strictly tucked <= 0.75m along front walls!)
    for ua, ub, vf_b in ((U_SW + 0.20, U_CL - 0.20, V_WING_F), (U_CR + 0.20, U_NE - 0.20, V_WING_F),
                         (U_CL + 0.20, -6.70, V_FRONT), (+6.85, U_CR - 0.20, V_FRONT)):
        g_site.box(ua, ub, vf_b - 0.95, vf_b - 0.02, 0.00, 0.08, "mulch")
        n_sh = max(2, int((ub - ua) / 1.05))
        for k in range(n_sh):
            su = ua + 0.50 + k * ((ub - ua - 1.00) / max(1, n_sh - 1))
            add_organic_shrub(g_site, su, vf_b - 0.48, 0.085, r=0.46, h=0.62 + 0.06 * (k % 2), seed=k * 5 + int(abs(ua)))

    # Exterior Colonial Dark-Bronze Porch Lanterns flanking center entry & patio
    for lu in (-2.17, +2.32):
        g_trim.cylinder(lu, v_pf - 0.14, 2.38, 2.66, 0.085, "lamp_warm", 10)
        g_trim.cylinder(lu, v_pf - 0.14, 2.668, 2.76, 0.11, "iron_black", 10, r_top=0.02)
        g_trim.box(lu - 0.03, lu + 0.03, v_pf - 0.14, v_pf - 0.006, 2.50, 2.56, "iron_black")


# ==============================================================================
# 5. INTERIOR ARCHITECTURE, MILLWORK, LIGHTING & FURNITURE HELPERS
# ==============================================================================
def add_ceiling_fixture(g: MeshBuilder, name: str, u: float, v: float, z_clg: float,
                        power: float = 160.0, kind: str = "drum", size: tuple[float, float] = (0.55, 0.55),
                        color: tuple[float, float, float] = (1.0, 0.94, 0.85)):
    sx, sy = size
    if kind == "red_pendant":
        # Iconic red-enamel cone pendant lamp over Billiard & Ping-Pong tables (axo_2016_lounge_crop.png!)
        g.cylinder(u, v, z_clg - 0.032, z_clg - 0.004, 0.065, "bronze_dark", 12)
        g.cylinder(u, v, z_clg - 0.78, z_clg - 0.036, 0.008, "bronze_dark", 8)
        g.cylinder(u, v, z_clg - 0.98, z_clg - 0.785, 0.19, "red_pendant", 16, r_top=0.045)
        g.cylinder(u, v, z_clg - 1.00, z_clg - 0.984, 0.14, "lamp_warm", 14)
        lz = z_clg - 1.06
    elif kind == "chandelier":
        # Classical brass sorority foyer / formal parlor chandelier
        g.cylinder(u, v, z_clg - 0.035, z_clg - 0.004, 0.08, "brass_gold", 12)
        g.cylinder(u, v, z_clg - 0.68, z_clg - 0.040, 0.015, "brass_gold", 8)
        g.cylinder(u, v, z_clg - 0.74, z_clg - 0.68, 0.09, "brass_gold", 12)
        for k in range(6):
            a = 2.0 * math.pi * k / 6.0
            pu, pv = u + 0.34 * math.cos(a), v + 0.34 * math.sin(a)
            g.cyl_axis((u + 0.08 * math.cos(a), v + 0.08 * math.sin(a), z_clg - 0.71), (pu, pv, z_clg - 0.62), 0.010, "brass_gold", 6)
            g.cylinder(pu, pv, z_clg - 0.62, z_clg - 0.50, 0.055, "lamp_warm", 10, r_top=0.04)
        lz = z_clg - 0.80
    elif kind == "can":
        g.cylinder(u, v, z_clg - 0.025, z_clg - 0.004, 0.11, "trim_white", 12)
        g.cylinder(u, v, z_clg - 0.036, z_clg - 0.028, 0.085, "lamp_warm", 12)
        lz = z_clg - 0.08
    else:  # flush warm drum
        g.cylinder(u, v, z_clg - 0.042, z_clg - 0.004, 0.22, "trim_white", 14)
        g.cylinder(u, v, z_clg - 0.072, z_clg - 0.046, 0.18, "lamp_warm", 14)
        lz = z_clg - 0.11
    LIGHTS_SPEC.append((name, (u, v, lz), (sx, sy), power, color))


def add_baseboard(g: MeshBuilder, axis: str, wall_face: float, out_dir: int,
                  s0: float, s1: float, z_flr: float, h: float = 0.115, mat: str = "trim_white"):
    if s1 <= s0 + 0.03:
        return
    a0 = wall_face + (0.004 if out_dir > 0 else -0.020)
    a1 = wall_face + (0.020 if out_dir > 0 else -0.004)
    if axis == "U":
        g.box(s0, s1, a0, a1, z_flr + 0.006, z_flr + h, mat)
    else:
        g.box(a0, a1, s0, s1, z_flr + 0.006, z_flr + h, mat)


def add_crown(g: MeshBuilder, axis: str, wall_face: float, out_dir: int,
              s0: float, s1: float, z_clg: float, h: float = 0.095, mat: str = "trim_white"):
    """Continuous white crown molding running uninterrupted over door headers & exterior walls!"""
    if s1 <= s0 + 0.03:
        return
    a0 = wall_face + (0.004 if out_dir > 0 else -0.045)
    a1 = wall_face + (0.045 if out_dir > 0 else -0.004)
    if axis == "U":
        g.box(s0, s1, a0, a1, z_clg - h, z_clg - 0.004, mat)
    else:
        g.box(a0, a1, s0, s1, z_clg - h, z_clg - 0.004, mat)


def add_chair_rail(g: MeshBuilder, axis: str, wall_face: float, out_dir: int,
                   s0: float, s1: float, z_flr: float):
    """Crisp white wainscoting dado + chair rail (matching axo_2016_lounge_crop.png!)."""
    if s1 <= s0 + 0.04:
        return
    d0 = wall_face + (0.004 if out_dir > 0 else -0.016)
    d1 = wall_face + (0.016 if out_dir > 0 else -0.004)
    r0 = wall_face + (0.004 if out_dir > 0 else -0.034)
    r1 = wall_face + (0.034 if out_dir > 0 else -0.004)
    if axis == "U":
        g.box(s0, s1, d0, d1, z_flr + 0.120, z_flr + 0.92, "wall_white")
        g.box(s0, s1, r0, r1, z_flr + 0.925, z_flr + 0.985, "trim_white")
    else:
        g.box(d0, d1, s0, s1, z_flr + 0.120, z_flr + 0.92, "wall_white")
        g.box(r0, r1, s0, s1, z_flr + 0.925, z_flr + 0.985, "trim_white")


def add_framed_door(g_s: MeshBuilder, axis: str, wall_c: float, s_c: float, z0: float,
                    w: float = 0.88, h: float = 2.12, t_wall: float = T_INT, open_in: bool = False,
                    leaf_mat: str = "walnut", trim_mat: str = "trim_white"):
    """Dual-sided white-cased sorority interior door w/ strictly proud casings (0 wall-face SAT!) & brushed-brass levers."""
    hw = w * 0.5
    jw = 0.044
    def bx(sa, sb, d0, d1, za, zb, mat):
        if axis == "U":
            g_s.box(sa, sb, d0, d1, za, zb, mat)
        else:
            g_s.box(d0, d1, sa, sb, za, zb, mat)
    # Inner jamb liners strictly inside opening (0.004 clear of drywall reveal) + proud dual-side trim casings (0.005 proud of wall face!)
    bx(s_c - hw + 0.004, s_c - hw + 0.032, wall_c + 0.004, wall_c + t_wall - 0.004, z0 + 0.006, z0 + h - 0.006, trim_mat)
    bx(s_c + hw - 0.032, s_c + hw - 0.004, wall_c + 0.004, wall_c + t_wall - 0.004, z0 + 0.006, z0 + h - 0.006, trim_mat)
    for da, db in ((wall_c - 0.022, wall_c - 0.005), (wall_c + t_wall + 0.005, wall_c + t_wall + 0.022)):
        bx(s_c - hw - jw, s_c - hw + 0.025, da, db, z0 + 0.006, z0 + h, trim_mat)
        bx(s_c + hw - 0.025, s_c + hw + jw, da, db, z0 + 0.006, z0 + h, trim_mat)
        bx(s_c - hw - jw, s_c + hw + jw, da, db, z0 + h + 0.006, z0 + h + 0.068, trim_mat)
    if not open_in:
        dm = wall_c + 0.5 * t_wall
        bx(s_c - hw + 0.036, s_c + hw - 0.036, dm - 0.022, dm + 0.022, z0 + 0.012, z0 + h - 0.010, leaf_mat)
        hs = s_c + hw - 0.12
        hz = z0 + 0.96
        for sg in (-1, +1):
            a0, a1 = (dm + 0.028, dm + 0.048) if sg > 0 else (dm - 0.048, dm - 0.028)
            b0, b1 = (dm + 0.054, dm + 0.070) if sg > 0 else (dm - 0.070, dm - 0.054)
            bx(hs - 0.010, hs + 0.010, a0, a1, hz - 0.010, hz + 0.010, "brass_gold")
            bx(hs - 0.115, hs + 0.012, b0, b1, hz - 0.013, hz + 0.013, "brass_gold")


def add_stair_run(g: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                  axis: str = "V", run_dir: int = +1, rail_lo: bool = True, rail_hi: bool = True):
    """Elegant classical sorority staircase built strictly from convex step boxes + mahogany handrail over white balusters (0 concave N-gon SAT!)."""
    n_steps = 14
    span = (v1 - v0) if axis == "V" else (u1 - u0)
    ds = span / n_steps
    dz = (z1 - z0) / n_steps
    if axis == "V":
        for i in range(n_steps):
            sa = (v0 + i*ds) if run_dir > 0 else (v1 - (i+1)*ds)
            sb = sa + ds - 0.008
            zt = z0 + (i + 1) * dz
            zb = max(z0, zt - dz - 0.18)
            g.box(u0 + 0.06, u1 - 0.06, sa, sb, zb, zt, "trim_white")
            g.box(u0 + 0.055, u1 - 0.055, sa, sb, zt + 0.006, zt + 0.034, "oak")
        sa_r, sb_r = v0 + 0.08, v1 - 0.08
        za_r = (z0 + 0.06) if run_dir > 0 else (z1 - 0.06)
        zb_r = (z1 - 0.06) if run_dir > 0 else (z0 + 0.06)
        for flag, rx in ((rail_lo, u0 + 0.032), (rail_hi, u1 - 0.032)):
            if not flag: continue
            g.cyl_axis((rx, sa_r, za_r + 0.94), (rx, sb_r, zb_r + 0.94), 0.026, "mahogany", 8)
            for k in range(11):
                t = k / 10.0
                vp = sa_r + t * (sb_r - sa_r)
                zp = za_r + t * (zb_r - za_r)
                r_bal = 0.034 if k in (0, 10) else 0.013
                mat_b = "mahogany" if k in (0, 10) else "trim_white"
                g.cylinder(rx, vp, zp + 0.02, zp + 0.91, r_bal, mat_b, 8)
    else:
        for i in range(n_steps):
            sa = (u0 + i*ds) if run_dir > 0 else (u1 - (i+1)*ds)
            sb = sa + ds - 0.008
            zt = z0 + (i + 1) * dz
            zb = max(z0, zt - dz - 0.18)
            g.box(sa, sb, v0 + 0.06, v1 - 0.06, zb, zt, "trim_white")
            g.box(sa, sb, v0 + 0.055, v1 - 0.055, zt + 0.006, zt + 0.034, "oak")
        sa_r, sb_r = u0 + 0.08, u1 - 0.08
        za_r = (z0 + 0.06) if run_dir > 0 else (z1 - 0.06)
        zb_r = (z1 - 0.06) if run_dir > 0 else (z0 + 0.06)
        for flag, ry in ((rail_lo, v0 + 0.032), (rail_hi, v1 - 0.032)):
            if not flag: continue
            g.cyl_axis((sa_r, ry, za_r + 0.94), (sb_r, ry, zb_r + 0.94), 0.026, "mahogany", 8)
            for k in range(11):
                t = k / 10.0
                up = sa_r + t * (sb_r - sa_r)
                zp = za_r + t * (zb_r - za_r)
                r_bal = 0.034 if k in (0, 10) else 0.013
                mat_b = "mahogany" if k in (0, 10) else "trim_white"
                g.cylinder(up, ry, zp + 0.02, zp + 0.91, r_bal, mat_b, 8)


def add_table(g: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float,
              h: float = 0.76, top_mat: str = "walnut", leg_mat: str = "walnut"):
    g.box(u0, u1, v0, v1, z0 + h - 0.044, z0 + h, top_mat)
    ins = min(0.08, 0.2 * (u1 - u0), 0.2 * (v1 - v0))
    for lu in (u0 + ins, u1 - ins):
        for lv in (v0 + ins, v1 - ins):
            g.box(lu - 0.024, lu + 0.024, lv - 0.024, lv + 0.024, z0 + 0.006, z0 + h - 0.048, leg_mat)


def add_dining_chair(g: MeshBuilder, cu: float, cv: float, z0: float, facing: str = "N",
                     wood: str = "walnut", seat_fab: str = "sofa_crimson"):
    """Classic dark-walnut spindle-back sorority dining chair w/ upholstered cushion (axo_2016_dining_crop.png!)."""
    w = 0.21
    g.box(cu - w, cu + w, cv - w, cv + w, z0 + 0.43, z0 + 0.465, wood)
    g.box(cu - w + 0.02, cu + w - 0.02, cv - w + 0.02, cv + w - 0.02, z0 + 0.470, z0 + 0.505, seat_fab)
    for du in (-w + 0.03, +w - 0.03):
        for dv in (-w + 0.03, +w - 0.03):
            g.box(cu + du - 0.018, cu + du + 0.018, cv + dv - 0.018, cv + dv + 0.018, z0 + 0.006, z0 + 0.425, wood)
    # Backrest stiles stopped strictly 8mm below top rail (0 SAT!) + 3 vertical spindles on back edge
    if facing in ("N", "S"):
        by = (cv - w + 0.025) if facing == "N" else (cv + w - 0.025)
        for du in (-w + 0.03, +w - 0.03):
            g.box(cu + du - 0.018, cu + du + 0.018, by - 0.018, by + 0.018, z0 + 0.470, z0 + 0.802, wood)
        g.box(cu - w + 0.012, cu + w - 0.012, by - 0.018, by + 0.018, z0 + 0.810, z0 + 0.91, wood)
        for sp in (-0.09, 0.0, +0.09):
            g.box(cu + sp - 0.010, cu + sp + 0.010, by - 0.010, by + 0.010, z0 + 0.472, z0 + 0.802, wood)
    else:
        bx = (cu - w + 0.025) if facing == "E" else (cu + w - 0.025)
        for dv in (-w + 0.03, +w - 0.03):
            g.box(bx - 0.018, bx + 0.018, cv + dv - 0.018, cv + dv + 0.018, z0 + 0.470, z0 + 0.802, wood)
        g.box(bx - 0.018, bx + 0.018, cv - w + 0.012, cv + w - 0.012, z0 + 0.810, z0 + 0.91, wood)
        for sp in (-0.09, 0.0, +0.09):
            g.box(bx - 0.010, bx + 0.010, cv + sp - 0.010, cv + sp + 0.010, z0 + 0.472, z0 + 0.802, wood)


def add_sofa(g: MeshBuilder, cu: float, cv: float, z0: float, length: float = 2.15, depth: float = 0.88,
             facing: str = "N", fabric: str = "sofa_char", pillow_mat: str = "mat_chevron", throw_olive: bool = False):
    """Plush sorority lounge sofa w/ rolled arms, tapered oak feet, smooth cushion throw pillows & optional olive throw."""
    hl, hd = length * 0.5, depth * 0.5
    ang = {"N": 0.0, "S": math.pi, "E": -0.5 * math.pi, "W": 0.5 * math.pi}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def rbox(lx0, lx1, ly0, ly1, za, zb, mat):
        pts = [(lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)]
        poly = [(cu + x*ca - y*sa, cv + x*sa + y*ca) for x, y in pts]
        g.poly_prism(poly, za, zb, mat)
    def rp(lx, ly):
        return (cu + lx*ca - ly*sa, cv + lx*sa + ly*ca)
    # 4 solid tapered wooden feet
    for fx in (-hl + 0.12, +hl - 0.12):
        for fy in (-hd + 0.12, +hd - 0.12):
            pu, pv = rp(fx, fy)
            g.cylinder(pu, pv, z0 + 0.006, z0 + 0.105, 0.028, "walnut", 8, r_top=0.036)
    # Base plinth, back frame & rolled arms
    rbox(-hl, +hl, -hd, +hd, z0 + 0.11, z0 + 0.28, fabric)
    rbox(-hl, +hl, -hd, -hd + 0.20, z0 + 0.285, z0 + 0.82, fabric)
    for sx in (-1, +1):
        ax0 = (-hl) if sx < 0 else (+hl - 0.18)
        ax1 = (-hl + 0.18) if sx < 0 else (+hl)
        rbox(ax0, ax1, -hd + 0.21, +hd, z0 + 0.285, z0 + 0.62, fabric)
        p0, p1 = rp(0.5*(ax0+ax1), -hd + 0.22), rp(0.5*(ax0+ax1), +hd - 0.02)
        g.cyl_axis((p0[0], p0[1], z0 + 0.62), (p1[0], p1[1], z0 + 0.62), 0.088, fabric, 10)
    # 3 plush seat & back cushions
    in_l = length - 0.38
    cw = in_l / 3.0
    for k in range(3):
        cx0 = -in_l * 0.5 + k * cw + 0.012
        cx1 = cx0 + cw - 0.024
        rbox(cx0, cx1, -hd + 0.22, +hd - 0.02, z0 + 0.288, z0 + 0.44, fabric)
        rbox(cx0, cx1, -hd + 0.21, -hd + 0.35, z0 + 0.448, z0 + 0.85, fabric)
    # 2 tailored flat-cushion throw pillows (oriented flush against backrest — never round balls!)
    for sx in (-1, +1):
        px, py = rp(sx * (in_l * 0.34), -hd + 0.42)
        if facing in ("N", "S"):
            g.sphere(px, py, z0 + 0.60, 0.20, 0.072, 0.18, pillow_mat, 12, 6)
        else:
            g.sphere(px, py, z0 + 0.60, 0.072, 0.20, 0.18, pillow_mat, 12, 6)
    # Optional draped olive-green blanket over left backrest (matching axo_2016_lounge_crop.png!)
    if throw_olive:
        rbox(-in_l * 0.46, -in_l * 0.14, -hd + 0.18, -hd + 0.38, z0 + 0.455, z0 + 0.875, "throw_olive")
        rbox(-in_l * 0.46, -in_l * 0.14, -hd + 0.38, +hd - 0.06, z0 + 0.445, z0 + 0.465, "throw_olive")


def add_pleated_drape(g: MeshBuilder, axis: str, wall_pos: float, out_dir: int, s_c: float,
                      z0: float, z1: float, width: float = 0.48, mat: str = "drape_white"):
    """Sculpted floor-to-ceiling pleated white drapery panels framing Dining Room patio windows (axo_2016_dining_crop.png!)."""
    n_pleats = 5
    pw = width / n_pleats
    s0 = s_c - width * 0.5
    for k in range(n_pleats):
        sc = s0 + (k + 0.5) * pw
        d_c = wall_pos + out_dir * (0.065 + 0.022 * (k % 2))
        if axis == "V":
            g.cylinder(d_c, sc, z0 + 0.01, z1 - 0.02, pw * 0.48, mat, 8)
        else:
            g.cylinder(sc, d_c, z0 + 0.01, z1 - 0.02, pw * 0.48, mat, 8)


def add_billiard_table(g: MeshBuilder, cu: float, cv: float, z0: float):
    """Mahogany green-felt billiard table w/ 6 brass pockets, racked balls & cues (axo_2016_lounge_crop.png!)."""
    u0, u1, v0, v1 = cu - 0.72, cu + 0.72, cv - 1.32, cv + 1.32
    for lu in (u0 + 0.16, u1 - 0.16):
        for lv in (v0 + 0.22, v1 - 0.22):
            g.box(lu - 0.075, lu + 0.075, lv - 0.075, lv + 0.075, z0 + 0.006, z0 + 0.58, "mahogany")
    g.box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z0 + 0.588, z0 + 0.76, "mahogany")
    g.box(u0 + 0.12, u1 - 0.12, v0 + 0.12, v1 - 0.12, z0 + 0.768, z0 + 0.805, "billiard_felt")
    # Cushioned mahogany rails
    g.box(u0 + 0.02, u0 + 0.12, v0 + 0.14, v1 - 0.14, z0 + 0.768, z0 + 0.845, "mahogany")
    g.box(u1 - 0.12, u1 - 0.02, v0 + 0.14, v1 - 0.14, z0 + 0.768, z0 + 0.845, "mahogany")
    g.box(u0 + 0.14, u1 - 0.14, v0 + 0.02, v0 + 0.12, z0 + 0.768, z0 + 0.845, "mahogany")
    g.box(u0 + 0.14, u1 - 0.14, v1 - 0.12, v1 - 0.02, z0 + 0.768, z0 + 0.845, "mahogany")
    for pu, pv in ((u0+0.10, v0+0.10), (u1-0.10, v0+0.10), (u0+0.10, v1-0.10), (u1-0.10, v1-0.10), (u0+0.09, cv), (u1-0.09, cv)):
        g.cylinder(pu, pv, z0 + 0.775, z0 + 0.850, 0.062, "brass_gold", 10)
        g.cylinder(pu, pv, z0 + 0.800, z0 + 0.858, 0.046, "firebox", 10)
    g.sphere(cu, cv - 0.62, z0 + 0.835, 0.029, 0.029, 0.029, "porcelain", 10, 5)
    cols = ("book_gold", "book_red", "book_navy", "book_olive", "piano_black")
    bi = 0
    for row in range(5):
        for col in range(row + 1):
            g.sphere(cu + (col - row*0.5)*0.062, cv + 0.34 + row*0.056, z0 + 0.835, 0.029, 0.029, 0.029, cols[bi % len(cols)], 8, 5)
            bi += 1
    g.cyl_axis((u0 + 0.07, cv - 0.88, z0 + 0.865), (u0 + 0.07, cv + 0.45, z0 + 0.865), 0.011, "oak", 8)


def add_pingpong_table(g: MeshBuilder, cu: float, cv: float, z0: float):
    """Dark-green ping-pong table w/ white court lines, center net & 2 paddles (axo_2016_lounge_crop.png!)."""
    u0, u1, v0, v1 = cu - 0.76, cu + 0.76, cv - 1.36, cv + 1.36
    g.box(u0, u1, v0, v1, z0 + 0.74, z0 + 0.78, "pingpong_top")
    g.box(u0 + 0.02, u1 - 0.02, cv - 0.012, cv + 0.012, z0 + 0.785, z0 + 0.93, "trim_white")
    for lu in (u0 + 0.14, u1 - 0.14):
        for lv in (v0 + 0.24, v1 - 0.24):
            g.box(lu - 0.022, lu + 0.022, lv - 0.022, lv + 0.022, z0 + 0.006, z0 + 0.735, "iron_black")
    for pu, pv in ((cu - 0.28, cv - 0.75), (cu + 0.24, cv + 0.78)):
        g.cylinder(pu, pv, z0 + 0.785, z0 + 0.805, 0.082, "sofa_crimson", 12)
        g.box(pu - 0.016, pu + 0.016, pv - 0.17, pv - 0.075, z0 + 0.785, z0 + 0.805, "oak")


def add_baby_grand_piano(g: MeshBuilder, cu: float, cv: float, z0: float):
    """Polished-ebony baby grand piano & bench for 1F Formal Living Room."""
    poly = [(cu - 0.74, cv - 0.72), (cu + 0.74, cv - 0.72), (cu + 0.74, cv + 0.25),
            (cu + 0.44, cv + 0.85), (cu - 0.18, cv + 0.98), (cu - 0.68, cv + 0.62), (cu - 0.74, cv + 0.05)]
    g.poly_prism(poly, z0 + 0.72, z0 + 0.96, "piano_black")
    g.box(cu - 0.68, cu + 0.68, cv - 0.94, cv - 0.725, z0 + 0.72, z0 + 0.81, "piano_black")
    g.box(cu - 0.62, cu + 0.62, cv - 0.91, cv - 0.75, z0 + 0.814, z0 + 0.838, "porcelain")
    for lu, lv in ((cu - 0.60, cv - 0.68), (cu + 0.60, cv - 0.68), (cu - 0.10, cv + 0.78)):
        g.cylinder(lu, lv, z0 + 0.006, z0 + 0.715, 0.042, "piano_black", 10)
    # Piano bench
    add_table(g, cu - 0.42, cu + 0.42, cv - 1.48, cv - 1.12, z0, h=0.48, top_mat="piano_black", leg_mat="piano_black")


def add_bookshelf(g: MeshBuilder, axis: str, wall_pos: float, out_dir: int, s_c: float, z0: float,
                  w: float = 1.45, h: float = 2.15, mat: str = "walnut"):
    """Grounded floor-to-top bookcase filled w/ colorful bound volumes (0 floating gap!)."""
    hw = w * 0.5
    d0 = wall_pos + (0.006 if out_dir > 0 else -0.34)
    d1 = wall_pos + (0.34 if out_dir > 0 else -0.006)
    def bx(sa, sb, da, db, za, zb, mk):
        if axis == "U": g.box(sa, sb, da, db, za, zb, mk)
        else: g.box(da, db, sa, sb, za, zb, mk)
    bx(s_c - hw, s_c - hw + 0.035, d0, d1, z0 + 0.006, z0 + h, mat)
    bx(s_c + hw - 0.035, s_c + hw, d0, d1, z0 + 0.006, z0 + h, mat)
    bk0 = d0 if out_dir > 0 else (d1 - 0.022)
    bk1 = (d0 + 0.022) if out_dir > 0 else d1
    bx(s_c - hw + 0.038, s_c + hw - 0.038, bk0, bk1, z0 + 0.006, z0 + h, mat)
    bcols = ("book_red", "book_olive", "book_navy", "book_gold")
    for sh in range(6):
        zs = z0 + 0.08 + sh * 0.39
        bx(s_c - hw + 0.038, s_c + hw - 0.038, d0 + 0.025, d1 - 0.025, zs, zs + 0.028, mat)
        if sh < 5:
            nb = int((w - 0.14) / 0.11)
            for bi in range(nb):
                bs = s_c - hw + 0.09 + bi * ((w - 0.18) / max(1, nb))
                bh = 0.24 + 0.05 * ((bi + sh) % 3)
                bx(bs, bs + 0.082, d0 + 0.04, d1 - 0.06, zs + 0.032, zs + 0.032 + bh, bcols[(bi + sh * 2) % 4])


def add_bed(g: MeshBuilder, cu: float, cv: float, z0: float, head_dir: str = "N",
            w: float = 1.04, length: float = 2.02, throw_mat: str = "bed_rose"):
    """Grounded Twin-XL/Queen sorority bed w/ 4 solid legs, paneled headboard, separated pillows & folded throw."""
    hw, hl = w * 0.5, length * 0.5
    if head_dir in ("N", "S"):
        u0, u1, v0, v1 = cu - hw, cu + hw, cv - hl, cv + hl
        g.box(u0, u1, v0, v1, z0 + 0.28, z0 + 0.38, "oak")
        for lu in (u0 + 0.05, u1 - 0.05):
            for lv in (v0 + 0.05, v1 - 0.05):
                g.box(lu - 0.026, lu + 0.026, lv - 0.026, lv + 0.026, z0 + 0.006, z0 + 0.275, "oak")
        hb0, hb1 = (v1 - 0.05, v1) if head_dir == "N" else (v0, v0 + 0.05)
        g.box(u0, u1, hb0, hb1, z0 + 0.386, z0 + 1.08, "oak")
        g.box(u0 - 0.01, u1 + 0.01, hb0 - 0.008, hb1 + 0.008, z0 + 1.086, z0 + 1.12, "walnut")
        g.box(u0 + 0.03, u1 - 0.03, v0 + 0.055, v1 - 0.055, z0 + 0.386, z0 + 0.58, "bed_white")
        tv0, tv1 = (v0 + 0.04, v0 + 0.62) if head_dir == "N" else (v1 - 0.62, v1 - 0.04)
        g.box(u0 + 0.015, u1 - 0.015, tv0, tv1, z0 + 0.586, z0 + 0.618, throw_mat)
        pv = (v1 - 0.25) if head_dir == "N" else (v0 + 0.25)
        g.sphere(cu, pv, z0 + 0.65, min(0.36, hw * 0.72), 0.14, 0.072, "bed_white", 12, 6)
        g.sphere(cu, pv + (-0.26 if head_dir == "N" else +0.26), z0 + 0.64, min(0.24, hw * 0.50), 0.095, 0.062, throw_mat, 10, 5)
    else:
        u0, u1, v0, v1 = cu - hl, cu + hl, cv - hw, cv + hw
        g.box(u0, u1, v0, v1, z0 + 0.28, z0 + 0.38, "oak")
        for lu in (u0 + 0.05, u1 - 0.05):
            for lv in (v0 + 0.05, v1 - 0.05):
                g.box(lu - 0.026, lu + 0.026, lv - 0.026, lv + 0.026, z0 + 0.006, z0 + 0.275, "oak")
        hb0, hb1 = (u1 - 0.05, u1) if head_dir == "E" else (u0, u0 + 0.05)
        g.box(hb0, hb1, v0, v1, z0 + 0.386, z0 + 1.08, "oak")
        g.box(hb0 - 0.008, hb1 + 0.008, v0 - 0.01, v1 + 0.01, z0 + 1.086, z0 + 1.12, "walnut")
        g.box(u0 + 0.055, u1 - 0.055, v0 + 0.03, v1 - 0.03, z0 + 0.386, z0 + 0.58, "bed_white")
        tu0, tu1 = (u0 + 0.04, u0 + 0.62) if head_dir == "E" else (u1 - 0.62, u1 - 0.04)
        g.box(tu0, tu1, v0 + 0.015, v1 - 0.015, z0 + 0.586, z0 + 0.618, throw_mat)
        pu = (u1 - 0.25) if head_dir == "E" else (u0 + 0.25)
        g.sphere(pu, cv, z0 + 0.65, 0.14, min(0.36, hw * 0.72), 0.072, "bed_white", 12, 6)
        g.sphere(pu + (-0.26 if head_dir == "E" else +0.26), cv, z0 + 0.64, 0.095, min(0.24, hw * 0.50), 0.062, throw_mat, 10, 5)


def add_desk_set(g: MeshBuilder, cu: float, cv: float, z0: float, facing: str = "N", has_monitor: bool = True):
    """Oak study desk w/ grounded 3-drawer pedestal, chair & Brightspace monitor."""
    if facing in ("N", "S"):
        add_table(g, cu - 0.62, cu + 0.62, cv - 0.32, cv + 0.32, z0, h=0.75, top_mat="oak", leg_mat="oak")
        g.box(cu + 0.16, cu + 0.56, cv - 0.27, cv + 0.27, z0 + 0.006, z0 + 0.695, "oak")
        if has_monitor:
            m_v = (cv - 0.20) if facing == "N" else (cv + 0.20)
            g.box(cu - 0.025, cu + 0.025, m_v - 0.02, m_v + 0.02, z0 + 0.755, z0 + 0.87, "iron_black")
            g.add_sign_panel(facing, m_v, cu, z0 + 1.03, 0.50, 0.28, "mat_monitor", frame_mat="iron_black", bezel=0.014, depth=0.016)
        add_dining_chair(g, cu - 0.10, cv + (0.58 if facing == "N" else -0.58), z0, facing=("S" if facing == "N" else "N"), wood="oak", seat_fab="sofa_cream")
    else:
        add_table(g, cu - 0.32, cu + 0.32, cv - 0.62, cv + 0.62, z0, h=0.75, top_mat="oak", leg_mat="oak")
        g.box(cu - 0.27, cu + 0.27, cv + 0.16, cv + 0.56, z0 + 0.006, z0 + 0.695, "oak")
        if has_monitor:
            m_u = (cu - 0.20) if facing == "E" else (cu + 0.20)
            g.box(m_u - 0.02, m_u + 0.02, cv - 0.025, cv + 0.025, z0 + 0.755, z0 + 0.87, "iron_black")
            g.add_sign_panel(facing, m_u, cv, z0 + 1.03, 0.50, 0.28, "mat_monitor", frame_mat="iron_black", bezel=0.014, depth=0.016)
        add_dining_chair(g, cu + (0.58 if facing == "E" else -0.58), cv - 0.10, z0, facing=("W" if facing == "E" else "E"), wood="oak", seat_fab="sofa_cream")


def add_dresser_mirror(g: MeshBuilder, axis: str, wall_pos: float, out_dir: int, s_c: float, z0: float):
    """Grounded oak 4-drawer dresser w/ twin oak vanity mirror stanchions anchoring mirror solidly (0 floating mirrors!)."""
    d0 = wall_pos + (0.006 if out_dir > 0 else -0.48)
    d1 = wall_pos + (0.48 if out_dir > 0 else -0.006)
    dm = wall_pos + (0.045 if out_dir > 0 else -0.045)
    def bx(sa, sb, da, db, za, zb, mk):
        if axis == "U": g.box(sa, sb, da, db, za, zb, mk)
        else: g.box(da, db, sa, sb, za, zb, mk)
    bx(s_c - 0.56, s_c + 0.56, d0, d1, z0 + 0.006, z0 + 0.86, "oak")
    # Twin vertical oak stanchions rising from dresser top to frame mirror
    for ss in (-0.34, +0.34):
        bx(s_c + ss - 0.025, s_c + ss + 0.025, dm - 0.02, dm + 0.02, z0 + 0.866, z0 + 1.02, "oak")
    bx(s_c - 0.44, s_c + 0.44, dm - 0.022, dm + 0.022, z0 + 1.025, z0 + 1.72, "walnut")
    m_f = dm + (0.026 if out_dir > 0 else -0.026)
    if axis == "U":
        if out_dir > 0:
            g.quad((s_c + 0.39, m_f, z0 + 1.07), (s_c - 0.39, m_f, z0 + 1.07), (s_c - 0.39, m_f, z0 + 1.67), (s_c + 0.39, m_f, z0 + 1.67), "mirror")
        else:
            g.quad((s_c - 0.39, m_f, z0 + 1.07), (s_c + 0.39, m_f, z0 + 1.07), (s_c + 0.39, m_f, z0 + 1.67), (s_c - 0.39, m_f, z0 + 1.67), "mirror")
    else:
        if out_dir > 0:
            g.quad((m_f, s_c - 0.39, z0 + 1.07), (m_f, s_c + 0.39, z0 + 1.07), (m_f, s_c + 0.39, z0 + 1.67), (m_f, s_c - 0.39, z0 + 1.67), "mirror")
        else:
            g.quad((m_f, s_c + 0.39, z0 + 1.07), (m_f, s_c - 0.39, z0 + 1.07), (m_f, s_c - 0.39, z0 + 1.67), (m_f, s_c + 0.39, z0 + 1.67), "mirror")


def add_vanity(g: MeshBuilder, axis: str, wall_pos: float, s0: float, s1: float, z0: float,
               out_dir: int, n_sinks: int = 2, h: float = 0.86):
    """Grounded white-cabinet & quartz bathroom vanity w/ recessed porcelain basins, chrome gooseneck faucets & flush framed mirror."""
    d0 = wall_pos + (0.006 if out_dir > 0 else -0.56)
    d1 = wall_pos + (0.56 if out_dir > 0 else -0.006)
    def bx(sa, sb, da, db, za, zb, mk):
        if axis == "U": g.box(sa, sb, da, db, za, zb, mk)
        else: g.box(da, db, sa, sb, za, zb, mk)
    bx(s0, s1, d0, d1, z0 + 0.006, z0 + h - 0.045, "trim_white")
    bx(s0 - 0.01, s1 + 0.01, d0, d1, z0 + h - 0.040, z0 + h, "quartz")
    # Recessed porcelain bowls & chrome faucets
    for k in range(n_sinks):
        sc = s0 + (k + 0.5) * (s1 - s0) / n_sinks
        dc = 0.5 * (d0 + d1)
        bx(sc - 0.20, sc + 0.20, dc - 0.15, dc + 0.15, z0 + h + 0.003, z0 + h + 0.022, "porcelain")
        fc_d = wall_pos + (0.10 if out_dir > 0 else -0.10)
        fc_t = wall_pos + (0.20 if out_dir > 0 else -0.20)
        if axis == "U":
            g.cylinder(sc, fc_d, z0 + h + 0.004, z0 + h + 0.16, 0.014, "chrome", 8)
            g.cyl_axis((sc, fc_d, z0 + h + 0.15), (sc, fc_t, z0 + h + 0.12), 0.011, "chrome", 8)
        else:
            g.cylinder(fc_d, sc, z0 + h + 0.004, z0 + h + 0.16, 0.014, "chrome", 8)
            g.cyl_axis((fc_d, sc, z0 + h + 0.15), (fc_t, sc, z0 + h + 0.12), 0.011, "chrome", 8)
    # Flush wall-mounted brass-framed mirror directly above vanity (gap <= 4mm!)
    m0 = wall_pos + (0.004 if out_dir > 0 else -0.024)
    m1 = wall_pos + (0.024 if out_dir > 0 else -0.004)
    bx(s0 + 0.05, s1 - 0.05, m0, m1, z0 + h + 0.18, z0 + h + 1.06, "brass_gold")
    mf = wall_pos + (0.028 if out_dir > 0 else -0.028)
    if axis == "U":
        if out_dir > 0:
            g.quad((s1 - 0.08, mf, z0 + h + 0.21), (s0 + 0.08, mf, z0 + h + 0.21), (s0 + 0.08, mf, z0 + h + 1.03), (s1 - 0.08, mf, z0 + h + 1.03), "mirror")
        else:
            g.quad((s0 + 0.08, mf, z0 + h + 0.21), (s1 - 0.08, mf, z0 + h + 0.21), (s1 - 0.08, mf, z0 + h + 1.03), (s0 + 0.08, mf, z0 + h + 1.03), "mirror")
    else:
        if out_dir > 0:
            g.quad((mf, s0 + 0.08, z0 + h + 0.21), (mf, s1 - 0.08, z0 + h + 0.21), (mf, s1 - 0.08, z0 + h + 1.03), (mf, s0 + 0.08, z0 + h + 1.03), "mirror")
        else:
            g.quad((mf, s1 - 0.08, z0 + h + 0.21), (mf, s0 + 0.08, z0 + h + 0.21), (mf, s0 + 0.08, z0 + h + 1.03), (mf, s1 - 0.08, z0 + h + 1.03), "mirror")


def add_toilet(g: MeshBuilder, cu: float, cv: float, z0: float, facing: str = "S"):
    ang = {"N": 0.0, "S": math.pi, "E": -0.5 * math.pi, "W": 0.5 * math.pi}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def rp(lx, ly): return (cu + lx*ca - ly*sa, cv + lx*sa + ly*ca)
    def rbox(lx0, lx1, ly0, ly1, za, zb, mk):
        poly = [rp(x, y) for x, y in ((lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1))]
        g.poly_prism(poly, za, zb, mk)
    rbox(-0.21, +0.21, 0.02, 0.22, z0 + 0.36, z0 + 0.80, "porcelain")
    rbox(-0.225, +0.225, 0.01, 0.23, z0 + 0.805, z0 + 0.835, "porcelain")
    bu, bv = rp(0.0, 0.44)
    g.cylinder(bu, bv, z0 + 0.006, z0 + 0.39, 0.145, "porcelain", 12, r_top=0.185)
    g.cylinder(bu, bv, z0 + 0.395, z0 + 0.425, 0.19, "porcelain", 12)
    rbox(-0.26, -0.20, 0.125, 0.155, z0 + 0.72, z0 + 0.745, "chrome")


def add_potted_plant(g: MeshBuilder, cu: float, cv: float, z0: float, scale: float = 1.0):
    g.cylinder(cu, cv, z0 + 0.006, z0 + 0.36*scale, 0.13*scale, "trim_white", 12, r_top=0.18*scale)
    g.cylinder(cu, cv, z0 + 0.365*scale, z0 + 0.88*scale, 0.020*scale, "walnut", 8)
    g.leafy_clump(cu, cv, z0 + 0.94*scale, 0.16*scale, 0.16*scale, 0.14*scale, "shrub_dark", seed=3, segs=11, rings=6, amp=0.26)
    for k in range(6):
        a = k * (2.0 * math.pi / 6.0) + 0.25 * (k % 2)
        g.leafy_clump(cu + 0.15*scale*math.cos(a), cv + 0.15*scale*math.sin(a), z0 + (0.78 + 0.11*(k%2))*scale,
                      0.11*scale, 0.11*scale, 0.10*scale, "shrub_olive" if k%2 else "shrub_dark", seed=k*7+5, segs=9+(k%2), rings=5, amp=0.26)


def add_floor_slabs(g_s: MeshBuilder, z0: float, z1: float, top_mat: str, bot_mat: str,
                    cut_stairs: bool = False, inset_3f: bool = False):
    """Exact non-overlapping T-shaped structural floor/ceiling slabs covering all zones (0 threshold gaps, 0 SAT!)."""
    fm = {"U": top_mat, "D": bot_mat, "W": None, "E": None, "S": None, "N": None}
    M = T_EXT + 0.004
    if inset_3f:
        M = M_INSET + 0.10
    # 1. SW Wing (U_SW+M .. U_CL, V_WING_F+M .. V_REAR_BAR-M)
    g_s.box(U_SW + M, U_CL, V_WING_F + M, V_REAR_BAR - M, z0, z1, "wall_cream", fm)
    # 2. NE Wing (U_CR .. U_NE-M, V_WING_F+M .. V_REAR_BAR-M)
    g_s.box(U_CR, U_NE - M, V_WING_F + M, V_REAR_BAR - M, z0, z1, "wall_cream", fm)
    # 3. Central Block (U_CL .. U_CR, V_PORT_BK+M .. V_REAR_BAR-M) — split cleanly around front grand stair cutout if cut_stairs!
    if not cut_stairs:
        g_s.box(U_CL, U_CR, V_PORT_BK + M, V_REAR_BAR - M, z0, z1, "wall_cream", fm)
    else:
        # Grand stair well cutout at u in [-4.50, -1.70], v in [-5.40, -1.80]
        g_s.box(U_CL, -4.50, V_PORT_BK + M, V_REAR_BAR - M, z0, z1, "wall_cream", fm)
        g_s.box(-4.50, -1.70, V_PORT_BK + M, -5.40, z0, z1, "wall_cream", fm)
        g_s.box(-4.50, -1.70, -1.80, V_REAR_BAR - M, z0, z1, "wall_cream", fm)
        g_s.box(-1.70, U_CR, V_PORT_BK + M, V_REAR_BAR - M, z0, z1, "wall_cream", fm)
    # Front-projecting left & right flanking piers (u = U_CL+M..-6.58 & +6.73..U_CR-M, v = V_FRONT+M..V_PORT_BK+M)
    if not inset_3f:
        g_s.box(U_CL + M, -6.58, V_FRONT + M, V_PORT_BK + M, z0, z1, "wall_cream", fm)
        g_s.box(+6.73, U_CR - M, V_FRONT + M, V_PORT_BK + M, z0, z1, "wall_cream", fm)
    # 4. NW Rear Stem Wing (U_NW_L+M .. U_NW_R-M, V_REAR_BAR-M .. V_NW_END-M) — split around rear stair at u in [-1.55, +0.05], v in [+1.30, +4.90]
    if not cut_stairs:
        g_s.box(U_NW_L + M, U_NW_R - M, V_REAR_BAR - M, V_NW_END - M, z0, z1, "wall_cream", fm)
    else:
        g_s.box(U_NW_L + M, -1.55, V_REAR_BAR - M, V_NW_END - M, z0, z1, "wall_cream", fm)
        g_s.box(-1.55, +0.05, +4.90, V_NW_END - M, z0, z1, "wall_cream", fm)
        g_s.box(+0.05, U_NW_R - M, V_REAR_BAR - M, V_NW_END - M, z0, z1, "wall_cream", fm)


# ==============================================================================
# 6. FLOOR 1 (1F): GRAND FOYER, FORMAL PARLOR, LIBRARY, EXEC OFFICE, HOUSE DIRECTOR,
#    COMMERCIAL KITCHEN, RENOVATED REC/BILLIARD LOUNGE & PATIO DINING ROOM!
# ==============================================================================
def build_floor_1(g_s: MeshBuilder, g_f: MeshBuilder):
    zf, zc = FLOOR_Z[0], CLG_Z[0]
    M = T_EXT + 0.004
    # Solid ground floor slab (Z=0.00..0.35, 100% above grade!) + 1F ceiling / 2F floor slab (with stair wells!)
    add_floor_slabs(g_s, 0.00, zf, top_mat="oak_floor", bot_mat="concrete", cut_stairs=False)
    add_floor_slabs(g_s, zc, FLOOR_Z[1], top_mat="carpet_bed", bot_mat="ceil_plaster", cut_stairs=True)
    # Seamless floor bridge inside 1F front entry doorway opening (v = V_PORT_BK..V_PORT_BK+M -> 0 threshold gap!)
    g_s.box(-1.12, +1.27, V_PORT_BK, V_PORT_BK + M, 0.01, zf, "concrete", {"U": "foyer_marble", "S": None, "N": None})

    # ------------------------------------------------------------------
    # 1. GRAND FRONT ATRIUM / FOYER (u = -4.60..+4.60, v = -8.52..-1.65)
    # ------------------------------------------------------------------
    g_f.box(-4.58, +4.58, -8.50, -1.70, zf + 0.004, zf + 0.012, "foyer_marble")
    # Partition walls framing Grand Foyer:
    # West wall (u = -4.65): wide cased archway opening into Formal Living Room/Parlor (v = -7.20..-4.60)
    g_s.add_wall_openings("V", -4.65, T_INT, -8.52, -1.65, zf + 0.004, zc - 0.004,
                          [(-7.20, -4.60, zf + 0.004, zf + 2.65)], "wall_cream")
    add_framed_door(g_s, "V", -4.65, -5.90, zf, w=2.60, h=2.65, open_in=True)
    # East wall (u = +4.60): wide cased archway opening into Chapter Library (v = -7.20..-4.80) + Guest Powder door (-3.10)
    g_s.add_wall_openings("V", +4.60, T_INT, -8.52, -1.65, zf + 0.004, zc - 0.004,
                          [(-7.20, -4.80, zf + 0.004, zf + 2.65), (-3.55, -2.65, zf + 0.004, zf + 2.12)], "wall_cream")
    add_framed_door(g_s, "V", +4.60, -6.00, zf, w=2.40, h=2.65, open_in=True)
    add_framed_door(g_s, "V", +4.60, -3.10, zf, w=0.88, h=2.12)
    # Rear Foyer Wall (v = -1.70) w/ wide gallery archways leading into Rec Lounge (-1.2..+0.4) & Dining Room (+2.0..+4.0)!
    g_s.add_wall_openings("U", -1.70, T_INT, -4.65, +4.74, zf + 0.004, zc - 0.004,
                          [(-1.20, +0.40, zf + 0.004, zf + 2.55), (+1.85, +3.85, zf + 0.004, zf + 2.55)], "wall_cream")
    add_framed_door(g_s, "U", -1.70, -0.40, zf, w=1.60, h=2.55, open_in=True)
    add_framed_door(g_s, "U", -1.70, +2.85, zf, w=2.00, h=2.55, open_in=True)

    # Grand Sweeping Foyer Staircase rising 1F -> 2F (u = -4.45..-1.75, v = -5.35..-1.85) + Structural Mid-Landing Support Wall!
    mid_z1 = 0.5 * (zf + FLOOR_Z[1])
    add_stair_run(g_s, -4.45, -3.12, -5.30, -1.90, zf, mid_z1, axis="V", run_dir=+1, rail_lo=False, rail_hi=True)
    g_s.box(-4.48, -1.74, -2.10, -1.74, mid_z1 - 0.16, mid_z1, "oak")
    g_s.box(-4.46, -1.76, -2.06, -1.78, zf + 0.014, mid_z1 - 0.166, "wall_white")  # solid structural landing support wall
    add_stair_run(g_s, -3.02, -1.75, -5.30, -1.90, mid_z1, FLOOR_Z[1], axis="V", run_dir=-1, rail_lo=True, rail_hi=True)

    # Foyer Center Console Table w/ Lush Red Carnation Bouquet, Centennial Plaque, Composite Art & Brass Chandelier!
    add_table(g_f, +0.40, +1.85, -5.80, -5.05, zf + 0.012, h=0.82, top_mat="mahogany", leg_mat="mahogany")
    g_f.cylinder(+1.12, -5.42, zf + 0.836, zf + 1.06, 0.080, "porcelain", 14, r_top=0.105)
    for ci_b in range(9):
        ang_b = ci_b * (2.0 * math.pi / 9.0)
        rad_b = 0.0 if ci_b == 0 else (0.085 + 0.035 * (ci_b % 2))
        zh_b = zf + (1.24 if ci_b == 0 else (1.16 + 0.04 * (ci_b % 3)))
        bu_b, bv_b = +1.12 + rad_b * math.cos(ang_b), -5.42 + rad_b * math.sin(ang_b)
        g_f.cyl_axis((+1.12 + 0.3*rad_b*math.cos(ang_b), -5.42 + 0.3*rad_b*math.sin(ang_b), zf + 1.04), (bu_b, bv_b, zh_b - 0.025), 0.006, "shrub_dark", 6)
        g_f.sphere(bu_b, bv_b, zh_b, 0.042, 0.042, 0.034, "sofa_crimson", 10, 5)
    g_f.add_sign_panel("S", -1.70, +1.12, zf + 1.72, 1.15, 0.72, "mat_centennial", frame_mat="brass_gold", bezel=0.032)
    g_f.add_sign_panel("W", +4.59, -4.05, zf + 1.72, 1.05, 0.78, "mat_composite", frame_mat="walnut", bezel=0.030)
    add_potted_plant(g_f, -3.85, -7.85, zf + 0.012, scale=1.15)
    add_potted_plant(g_f, +3.95, -7.85, zf + 0.012, scale=1.15)
    add_ceiling_fixture(g_f, "LT_1F_Foyer_C", +0.40, -5.40, zc, power=260.0, kind="chandelier", size=(0.90, 0.90))
    add_ceiling_fixture(g_f, "LT_1F_Foyer_N", +0.90, -2.50, zc, power=160.0, kind="can", size=(0.50, 0.50))
    # Continuous Crown Molding & Baseboards around Foyer!
    add_crown(g_f, "U", -8.52, +1, -4.50, +4.58, zc)
    add_crown(g_f, "U", -1.70, -1, -4.50, +4.58, zc)
    add_crown(g_f, "V", -4.51, +1, -8.50, -1.72, zc)
    add_crown(g_f, "V", +4.60, -1, -8.50, -1.72, zc)
    add_baseboard(g_f, "U", -8.52, +1, -4.50, -1.16, zf)
    add_baseboard(g_f, "U", -8.52, +1, +1.30, +4.58, zf)
    add_baseboard(g_f, "U", -1.70, -1, +0.46, +1.79, zf)

    # ------------------------------------------------------------------
    # 2. FORMAL LIVING ROOM & PARLOR (u = -18.16..-4.66, v = -8.52..-2.15, SW Wing)
    #    2013 Remodel: SW Brick Hearth Fireplace, Baby Grand Piano, Crimson/Cream Sofas, Persian Rug!
    # ------------------------------------------------------------------
    # Partition separating Formal Living from House Director Suite (v = -2.15, u = -18.16..-7.13)
    g_s.add_wall_openings("U", -2.15, T_INT, -18.16, -7.13, zf + 0.004, zc - 0.004,
                          [(-8.60, -7.70, zf + 0.004, zf + 2.12)], "wall_cream")
    add_framed_door(g_s, "U", -2.15, -8.15, zf, w=0.88, h=2.12)
    # SW Wall Classical Hearth Fireplace directly backed by the SW exterior brick chimney (v = -7.65..-6.10)!
    g_f.box(-18.15, -17.62, -7.65, -6.10, zf + 0.006, zf + 0.14, "limestone")  # raised marble hearth
    g_f.box(-18.15, -17.78, -7.55, -7.18, zf + 0.145, zf + 1.32, "trim_white")
    g_f.box(-18.15, -17.78, -6.57, -6.20, zf + 0.145, zf + 1.32, "trim_white")
    g_f.box(-18.15, -17.86, -7.17, -6.58, zf + 0.145, zf + 1.04, "firebox")
    g_f.box(-18.08, -17.88, -7.08, -6.67, zf + 0.16, zf + 0.32, "ember")
    g_f.cyl_axis((-17.98, -7.05, zf + 0.36), (-17.94, -6.70, zf + 0.42), 0.048, "walnut", 8)
    g_f.cyl_axis((-17.95, -7.02, zf + 0.43), (-18.02, -6.72, zf + 0.35), 0.042, "walnut", 8)
    g_f.box(-18.15, -17.78, -7.17, -6.58, zf + 1.045, zf + 1.32, "trim_white")
    g_f.box(-18.15, -17.66, -7.68, -6.07, zf + 1.326, zf + 1.44, "trim_white")  # mantel shelf
    g_f.add_sign_panel("E", -18.15, -6.88, zf + 2.02, 1.10, 0.76, "mat_purdue_art", frame_mat="brass_gold", bezel=0.032)

    # Plush Formal Seating Grouping + Persian Rug + Baby Grand Piano + Flanking Bookcases!
    g_f.box(-16.20, -11.40, -7.55, -3.55, zf + 0.006, zf + 0.016, "carpet_corr", {"U": "mat_persian"}, uv01_top=True)
    add_sofa(g_f, -13.80, -3.95, zf + 0.018, length=2.35, depth=0.88, facing="S", fabric="sofa_crimson", pillow_mat="sofa_cream")
    add_sofa(g_f, -13.80, -7.15, zf + 0.018, length=2.35, depth=0.88, facing="N", fabric="sofa_cream", pillow_mat="sofa_crimson")
    add_sofa(g_f, -11.95, -5.55, zf + 0.018, length=1.85, depth=0.84, facing="W", fabric="sofa_cream", pillow_mat="throw_olive")
    add_table(g_f, -14.70, -13.10, -5.98, -5.12, zf + 0.018, h=0.45, top_mat="mahogany", leg_mat="mahogany")
    add_baby_grand_piano(g_f, -8.50, -7.10, zf + 0.008)
    add_bookshelf(g_f, "U", -2.16, -1, -14.40, zf, w=1.75, h=2.25, mat="mahogany")
    add_bookshelf(g_f, "U", -2.16, -1, -10.80, zf, w=1.65, h=2.25, mat="mahogany")
    g_f.add_sign_panel("S", -2.16, -12.60, zf + 1.72, 0.85, 1.05, "mat_carnation", frame_mat="brass_gold", bezel=0.028)
    add_ceiling_fixture(g_f, "LT_1F_Parlor_W", -14.00, -5.50, zc, power=240.0, kind="chandelier", size=(0.85, 0.85))
    add_ceiling_fixture(g_f, "LT_1F_Parlor_E", -8.50, -5.80, zc, power=210.0, kind="drum", size=(0.65, 0.65))
    # Continuous Crown & Baseboards around Formal Living Room
    add_crown(g_f, "U", -8.52, +1, -18.14, -10.80, zc)
    add_crown(g_f, "U", -2.16, -1, -18.14, -4.68, zc)
    add_crown(g_f, "V", -18.16, +1, -8.50, -2.18, zc)
    add_baseboard(g_f, "U", -8.52, +1, -18.14, -10.80, zf)
    add_baseboard(g_f, "U", -2.16, -1, -18.14, -8.66, zf)
    add_baseboard(g_f, "U", -2.16, -1, -7.64, -4.68, zf)
    add_baseboard(g_f, "V", -18.16, +1, -6.05, -2.18, zf)

    # ------------------------------------------------------------------
    # 3. HOUSE DIRECTOR'S SUITE (u = -18.16..-7.15, v = -2.00..+0.96, Fall 2015 Newsletter!)
    # ------------------------------------------------------------------
    # En-suite private bathroom on west end (u = -18.16..-15.20), private bedroom (u = -15.05..-7.15)
    g_s.add_wall_openings("V", -15.20, T_INT, -2.00, +0.96, zf + 0.004, zc - 0.004,
                          [(-1.45, -0.65, zf + 0.004, zf + 2.08)], "wall_cream")
    add_framed_door(g_s, "V", -15.20, -1.05, zf, w=0.78, h=2.08)
    g_f.box(-18.12, -15.24, -1.96, +0.92, zf + 0.004, zf + 0.012, "bath_tile")
    add_vanity(g_f, "U", +0.94, -17.60, -16.10, zf + 0.012, out_dir=-1, n_sinks=1)
    add_toilet(g_f, -15.65, +0.90, zf + 0.012, facing="S")
    g_f.box(-18.12, -16.85, -1.96, -0.95, zf + 0.014, zf + 0.12, "quartz")  # tiled shower curb
    g_f.box(-13.80, -10.90, -1.75, +0.60, zf + 0.004, zf + 0.012, "carpet_bed")  # warm bedroom area rug
    add_bed(g_f, -12.40, -0.55, zf + 0.014, head_dir="S", w=1.52, length=2.04, throw_mat="bed_rose")
    add_table(g_f, -11.45, -10.95, -1.55, -1.05, zf + 0.014, h=0.58, top_mat="oak", leg_mat="oak")
    g_f.cylinder(-11.20, -1.30, zf + 0.600, zf + 0.78, 0.045, "brass_gold", 10)
    g_f.cylinder(-11.20, -1.30, zf + 0.785, zf + 0.98, 0.13, "lamp_warm", 14, r_top=0.10)
    g_f.add_sign_panel("N", -2.00, -12.40, zf + 1.82, 0.72, 0.92, "mat_carnation", frame_mat="brass_gold", bezel=0.025)
    add_dresser_mirror(g_f, "U", -1.99, +1, -9.80, zf)
    add_desk_set(g_f, -14.20, +0.42, zf, facing="S")
    add_ceiling_fixture(g_f, "LT_1F_HD_Bed", -11.50, -0.50, zc, power=180.0, kind="drum", size=(0.55, 0.55))
    add_ceiling_fixture(g_f, "LT_1F_HD_Bath", -16.70, -0.50, zc, power=110.0, kind="can", size=(0.40, 0.40))
    add_crown(g_f, "U", +0.94, -1, -18.14, -7.20, zc)
    add_crown(g_f, "U", -2.00, +1, -15.04, -7.20, zc)
    add_baseboard(g_f, "U", +0.94, -1, -15.04, -7.20, zf)
    add_baseboard(g_f, "U", -2.00, +1, -15.04, -8.66, zf)

    # ------------------------------------------------------------------
    # 4. CHAPTER LIBRARY, EXECUTIVE OFFICE & GUEST POWDER ROOM (u = +4.75..+18.32, v = -8.52..-2.15)
    # ------------------------------------------------------------------
    # Rear wall separating Library/Office from Commercial Kitchen (v = -2.15, u = +6.90..+18.32)
    g_s.add_wall_openings("U", -2.15, T_INT, +6.90, +18.32, zf + 0.004, zc - 0.004,
                          [(+7.55, +8.45, zf + 0.004, zf + 2.12)], "wall_cream")
    add_framed_door(g_s, "U", -2.15, +8.00, zf, w=0.88, h=2.12)
    # Partition between Chapter Library (+4.75..+12.80) and Executive Office (+12.95..+18.32)
    g_s.add_wall_openings("V", +12.80, T_INT, -8.52, -2.15, zf + 0.004, zc - 0.004,
                          [(-5.90, -5.00, zf + 0.004, zf + 2.12)], "wall_cream")
    add_framed_door(g_s, "V", +12.80, -5.45, zf, w=0.88, h=2.12)
    # Guest Powder Room tucked at NE of Foyer (u = +4.74..+6.85, v = -3.80..-1.72)
    g_s.box(+4.74, +6.85, -3.94, -3.80, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(+6.76, +6.90, -3.94, -1.72, zf + 0.004, zc - 0.004, "wall_cream")
    g_f.box(+4.76, +6.74, -3.78, -1.74, zf + 0.004, zf + 0.012, "bath_tile")
    add_vanity(g_f, "U", -1.74, +5.05, +6.35, zf + 0.012, out_dir=-1, n_sinks=1)
    add_toilet(g_f, +6.20, -3.76, zf + 0.012, facing="N")
    add_ceiling_fixture(g_f, "LT_1F_Powder", +5.75, -2.75, zc, power=95.0, kind="can", size=(0.35, 0.35))

    # Chapter Library Furnishings: Persian rug, long walnut study table, 6 cognac leather chairs, 2 green-glass banker's lamps, bookcases!
    g_f.box(+7.30, +12.10, -7.60, -3.40, zf + 0.006, zf + 0.016, "carpet_corr", {"U": "mat_persian"}, uv01_top=True)
    add_table(g_f, +8.10, +11.40, -6.25, -4.85, zf + 0.018, h=0.76, top_mat="walnut", leg_mat="walnut")
    for cu_l in (+8.70, +9.75, +10.80):
        add_dining_chair(g_f, cu_l, -6.58, zf + 0.018, facing="N", wood="walnut", seat_fab="chair_leather")
        add_dining_chair(g_f, cu_l, -4.52, zf + 0.018, facing="S", wood="walnut", seat_fab="chair_leather")
    for lu_b in (+9.05, +10.45):
        # Sculpted curved emerald-green glass banker's lamp on brass base!
        g_f.cylinder(lu_b, -5.55, zf + 0.782, zf + 0.805, 0.075, "brass_gold", 12)
        g_f.cylinder(lu_b, -5.55, zf + 0.808, zf + 1.08, 0.010, "brass_gold", 8)
        g_f.cyl_axis((lu_b - 0.11, -5.55, zf + 1.12), (lu_b + 0.11, -5.55, zf + 1.12), 0.055, "banker_green", 10)
    add_bookshelf(g_f, "U", -2.16, -1, +10.20, zf, w=2.40, h=2.35, mat="walnut")
    add_bookshelf(g_f, "V", +12.78, -1, -7.20, zf, w=1.70, h=2.35, mat="walnut")
    g_f.add_sign_panel("W", +12.79, -3.55, zf + 1.75, 1.05, 0.78, "mat_composite", frame_mat="walnut", bezel=0.028)
    add_crown(g_f, "U", -2.16, -1, +6.92, +12.76, zc)
    add_crown(g_f, "V", +12.79, -1, -8.50, -2.18, zc)
    add_ceiling_fixture(g_f, "LT_1F_Library", +9.75, -5.55, zc, power=230.0, kind="chandelier", size=(0.80, 0.80))

    # Executive Office Furnishings (+12.95..+18.32, v = -8.52..-2.15)
    add_table(g_f, +14.80, +16.60, -6.20, -5.25, zf + 0.008, h=0.76, top_mat="mahogany", leg_mat="mahogany")
    g_f.box(+15.67, +15.73, -5.49, -5.44, zf + 0.768, zf + 0.895, "iron_black")
    g_f.add_sign_panel("S", -5.45, +15.70, zf + 1.04, 0.54, 0.30, "mat_monitor", frame_mat="iron_black", bezel=0.014, depth=0.016)
    add_dining_chair(g_f, +15.70, -4.85, zf + 0.008, facing="S", wood="mahogany", seat_fab="chair_leather")
    add_dining_chair(g_f, +15.20, -6.62, zf + 0.008, facing="N", wood="mahogany", seat_fab="sofa_cream")
    add_dining_chair(g_f, +16.20, -6.62, zf + 0.008, facing="N", wood="mahogany", seat_fab="sofa_cream")
    add_bookshelf(g_f, "U", -2.16, -1, +15.70, zf, w=2.20, h=2.20, mat="mahogany")
    add_ceiling_fixture(g_f, "LT_1F_ExecOff", +15.70, -5.55, zc, power=190.0, kind="drum", size=(0.60, 0.60))
    add_crown(g_f, "U", -8.52, +1, +11.00, +18.30, zc)
    add_crown(g_f, "U", -2.16, -1, +6.92, +18.30, zc)
    add_baseboard(g_f, "U", -8.52, +1, +11.00, +18.30, zf)
    add_baseboard(g_f, "U", -2.16, -1, +8.52, +18.30, zf)

    # ------------------------------------------------------------------
    # 5. COMMERCIAL KITCHEN & SERVING AREA (u = +6.85..+18.32, v = -2.00..+0.96)
    # ------------------------------------------------------------------
    g_f.box(+6.88, +18.30, -1.98, +0.94, zf + 0.004, zf + 0.012, "kitchen_tile")
    # Commercial stainless counters, 6-burner range + exhaust hood, double sinks & stainless prep island
    g_f.box(+9.20, +17.90, -1.95, -1.25, zf + 0.014, zf + 0.90, "stainless")
    # Commercial 6-burner range w/ raised grates, red control knobs, stainless exhaust hood & flue!
    g_f.box(+12.40, +14.60, -1.94, -1.22, zf + 0.908, zf + 0.945, "iron_black")
    for bu_k in (+12.75, +13.50, +14.25):
        for bv_k in (-1.74, -1.42):
            g_f.box(bu_k - 0.14, bu_k + 0.14, bv_k - 0.12, bv_k + 0.12, zf + 0.950, zf + 0.975, "bronze_dark")
        g_f.cylinder(bu_k, -1.232, zf + 0.82, zf + 0.86, 0.022, "red_pendant", 10)
    g_f.box(+12.30, +14.70, -1.94, -1.05, zf + 2.08, zf + 2.68, "stainless")     # stainless exhaust hood
    g_f.box(+12.90, +14.10, -1.94, -1.35, zf + 2.688, zc - 0.004, "stainless")   # hood flue to ceiling
    # Commercial double stainless prep sink + gooseneck chrome faucet at u = +10.6
    g_f.box(+10.10, +11.10, -1.82, -1.36, zf + 0.904, zf + 0.922, "chrome")
    g_f.cylinder(+10.60, -1.88, zf + 0.906, zf + 1.24, 0.016, "chrome", 8)
    g_f.cyl_axis((+10.60, -1.88, zf + 1.23), (+10.60, -1.64, zf + 1.15), 0.013, "chrome", 8)
    # Commercial double fridge/freezer bank on NE end w/ stainless vertical handles
    g_f.box(+17.25, +18.26, -1.10, +0.85, zf + 0.014, zf + 2.18, "stainless")
    for rv_h in (-0.22, +0.08):
        g_f.cylinder(+17.22, rv_h, zf + 0.95, zf + 1.65, 0.014, "chrome", 8)
        for rz_b in (zf + 1.00, zf + 1.60):
            g_f.box(+17.22, +17.246, rv_h - 0.01, rv_h + 0.01, rz_b - 0.01, rz_b + 0.01, "chrome")
    # Center stainless prep island w/ walnut cutting board & stainless stockpots!
    add_table(g_f, +10.20, +15.40, -0.35, +0.55, zf + 0.012, h=0.90, top_mat="stainless", leg_mat="stainless")
    g_f.box(+11.40, +12.10, -0.15, +0.35, zf + 0.918, zf + 0.950, "oak")
    g_f.cylinder(+13.40, +0.10, zf + 0.918, zf + 1.16, 0.14, "chrome", 14)
    g_f.cylinder(+13.85, +0.12, zf + 0.918, zf + 1.10, 0.11, "chrome", 14)
    add_ceiling_fixture(g_f, "LT_1F_Kit_W", +10.20, -0.50, zc, power=200.0, kind="drum", size=(0.65, 0.65))
    add_ceiling_fixture(g_f, "LT_1F_Kit_E", +15.20, -0.50, zc, power=200.0, kind="drum", size=(0.65, 0.65))

    # ------------------------------------------------------------------
    # 6. RENOVATED REC / BILLIARD COMMON LOUNGE (u = -6.76..-0.10, v = +1.10..+16.18)
    #    DIRECT RECREATION OF KJG ARCHITECTURE PHOTO axo_2016_lounge_crop.png!!
    # ------------------------------------------------------------------
    g_f.box(-6.74, -0.10, +1.10, +16.16, zf + 0.004, zf + 0.012, "carpet_lounge")
    # Partition dividing Rec Lounge (West) from Dining Room (East) at u = -0.05 (open wide social walkway v = +1.3..+3.8!)
    g_s.box(-0.08, +0.06, +4.95, +16.18, zf + 0.004, zc - 0.004, "wall_slate", {"E": "wall_cream", "W": "wall_white"})
    # Rear Open White-Spindle Staircase rising 1F -> 2F right beside the white "Alpha Chi Omega" Lyre feature wall!
    add_stair_run(g_s, -1.50, -0.10, +1.35, +4.85, zf, FLOOR_Z[1], axis="V", run_dir=+1, rail_lo=True, rail_hi=False)
    # Crisp white feature wall displaying the Alpha Chi Omega Lyre + "Alpha Chi Omega" logo (axo_2016_lounge_crop.png!)
    g_f.add_sign_panel("W", -0.08, +6.60, zf + 1.85, 1.85, 0.70, "mat_lyre_wall", frame_mat=None, bezel=0.0, depth=0.004)

    # White wainscoting, chair rail, baseboards & crown along slate-blue West wall!
    add_baseboard(g_f, "V", -6.76, +1, +1.20, +16.14, zf)
    add_chair_rail(g_f, "V", -6.76, +1, +1.20, +16.14, zf)
    add_crown(g_f, "V", -6.76, +1, +1.20, +16.14, zc)
    add_crown(g_f, "U", +16.18, -1, -6.74, -0.10, zc)
    add_crown(g_f, "V", -0.09, -1, +4.98, +16.14, zc)
    add_baseboard(g_f, "V", -0.09, -1, +4.98, +16.14, zf)

    # NW Back Wall (v = +16.18): Chalkboard Quote Mural on West + Arched White Built-In Snack/Coffee Bar on East!
    g_f.add_sign_panel("S", +16.17, -5.25, zf + 1.82, 1.95, 1.95, "mat_chalkboard", frame_mat="walnut", bezel=0.042)
    # Arched White Built-In Snack/Coffee Bar Alcove (u = -3.65..-0.45, v = +15.40..+16.16)
    g_f.box(-3.65, -0.45, +15.42, +16.15, zf + 0.014, zf + 0.90, "trim_white")
    g_f.box(-3.68, -0.42, +15.38, +16.15, zf + 0.905, zf + 0.95, "quartz")
    g_f.box(-3.75, -3.55, +15.40, +16.15, zf + 0.955, zc - 0.004, "trim_white")
    g_f.box(-0.55, -0.35, +15.40, +16.15, zf + 0.955, zc - 0.004, "trim_white")
    g_f.box(-3.55, -0.55, +15.40, +15.62, zc - 0.56, zc - 0.004, "trim_white")
    # 3-Panel Black & White Botanical Triptych + Coffee/Beverage Dispensers on Snack Bar!
    g_f.add_sign_panel("S", +16.16, -2.05, zf + 1.85, 2.25, 0.90, "mat_triptych", frame_mat="iron_black", bezel=0.018)
    g_f.cylinder(-1.75, +15.72, zf + 0.956, zf + 1.38, 0.11, "stainless", 12)
    g_f.cylinder(-2.35, +15.72, zf + 0.956, zf + 1.32, 0.09, "iron_black", 12)

    # Mahogany Billiard Table (West) + Dark-Green Ping-Pong Table (East) under 4 Iconic Red Cone Pendants!
    add_billiard_table(g_f, -4.95, +12.60, zf + 0.012)
    add_pingpong_table(g_f, -2.10, +12.50, zf + 0.012)
    add_ceiling_fixture(g_f, "LT_1F_Billiard_1", -4.95, +11.95, zc, power=165.0, kind="red_pendant", size=(0.55, 0.55))
    add_ceiling_fixture(g_f, "LT_1F_Billiard_2", -4.95, +13.25, zc, power=165.0, kind="red_pendant", size=(0.55, 0.55))
    add_ceiling_fixture(g_f, "LT_1F_PingPong_1", -2.10, +11.85, zc, power=165.0, kind="red_pendant", size=(0.55, 0.55))
    add_ceiling_fixture(g_f, "LT_1F_PingPong_2", -2.10, +13.15, zc, power=165.0, kind="red_pendant", size=(0.55, 0.55))

    # Dark-Charcoal Tufted Lounge Sofas w/ Olive Throw & Red/White Chevron Pillows around Crisp White Coffee Table!
    add_sofa(g_f, -4.15, +8.45, zf + 0.014, length=2.25, depth=0.90, facing="S", fabric="sofa_char", pillow_mat="mat_chevron", throw_olive=True)
    add_sofa(g_f, -1.65, +6.65, zf + 0.014, length=2.05, depth=0.88, facing="W", fabric="sofa_char", pillow_mat="mat_chevron", throw_olive=False)
    add_table(g_f, -4.70, -3.15, +6.25, +7.25, zf + 0.014, h=0.44, top_mat="trim_white", leg_mat="trim_white")
    add_table(g_f, -2.55, -1.95, +8.10, +8.75, zf + 0.014, h=0.62, top_mat="trim_white", leg_mat="trim_white")
    g_f.cylinder(-2.25, +8.42, zf + 0.638, zf + 0.84, 0.065, "porcelain", 12, r_top=0.045)
    g_f.cylinder(-2.25, +8.42, zf + 0.845, zf + 1.08, 0.16, "lamp_warm", 16, r_top=0.13)
    add_ceiling_fixture(g_f, "LT_1F_Lounge_S", -3.40, +6.80, zc, power=210.0, kind="can", size=(0.65, 0.65))
    add_ceiling_fixture(g_f, "LT_1F_Lounge_M", -3.40, +3.60, zc, power=180.0, kind="can", size=(0.60, 0.60))

    # ------------------------------------------------------------------
    # 7. RENOVATED DINING ROOM (u = +0.08..+6.48, v = +1.10..+16.18)
    #    DIRECT RECREATION OF KJG ARCHITECTURE PHOTO axo_2016_dining_crop.png!!
    #    Floor-to-ceiling black-mullioned patio windows, pleated white drapes, dark walnut dining tables & chairs!
    # ------------------------------------------------------------------
    # Sculpted Floor-to-Ceiling Pleated White Drapery Panels framing each black-mullioned patio picture window!
    for dv_d in (+2.02, +5.58, +9.32, +12.88, +15.52):
        add_pleated_drape(g_f, "V", +6.46, -1, dv_d, zf + 0.01, zc - 0.02, width=0.46)
    # 4 Long Dark-Walnut Sorority Dining Tables + 24 Spindle-Back Chairs w/ Crimson Cushions!
    for tv_d in (+4.20, +7.20, +10.20, +13.20):
        add_table(g_f, +1.70, +4.85, tv_d - 0.52, tv_d + 0.52, zf + 0.008, h=0.76, top_mat="walnut", leg_mat="walnut")
        for cu_d in (+2.22, +3.28, +4.32):
            add_dining_chair(g_f, cu_d, tv_d - 0.78, zf + 0.008, facing="N", wood="walnut", seat_fab="sofa_crimson")
            add_dining_chair(g_f, cu_d, tv_d + 0.78, zf + 0.008, facing="S", wood="walnut", seat_fab="sofa_crimson")
    # Dining Buffet & Serving Credenza along West dividing wall (u = +0.08..+0.68, v = +6.0..+13.8)
    g_f.box(+0.08, +0.68, +6.00, +13.80, zf + 0.008, zf + 0.90, "walnut")
    g_f.box(+0.08, +0.72, +5.96, +13.84, zf + 0.905, zf + 0.945, "quartz")
    g_f.add_sign_panel("E", +0.07, +9.90, zf + 1.80, 1.35, 0.92, "mat_purdue_art", frame_mat="walnut", bezel=0.032)
    add_crown(g_f, "V", +0.07, +1, +4.98, +16.14, zc)
    add_crown(g_f, "U", +16.18, -1, +0.08, +6.46, zc)
    add_baseboard(g_f, "V", +0.07, +1, +4.98, +16.14, zf)
    add_baseboard(g_f, "U", +16.18, -1, +0.08, +6.46, zf)
    for dy_l in (+4.20, +8.60, +13.00):
        add_ceiling_fixture(g_f, f"LT_1F_Din_{int(dy_l)}", +3.30, dy_l, zc, power=210.0, kind="drum", size=(0.65, 0.65))


# ==============================================================================
# 7. FLOOR 2 (2F): CENTRAL GALLERY & BALCONY LOGGIA, CARNATION BATHROOM & 10 SUITES
# ==============================================================================
def build_floor_2(g_s: MeshBuilder, g_f: MeshBuilder):
    zf, zc = FLOOR_Z[1], CLG_Z[1]
    M = T_EXT + 0.004
    # 2F Ceiling / 3F Mansard Floor Slab (with stair wells!)
    add_floor_slabs(g_s, zc, FLOOR_Z[2], top_mat="carpet_bed", bot_mat="ceil_plaster", cut_stairs=True)

    # Central Corridor Runner (E-W across wings v = -3.90..-2.30 & N-S into NW rear wing u = -1.65..+0.05)
    g_f.box(-14.60, +14.80, -3.85, -2.35, zf + 0.004, zf + 0.012, "carpet_corr")
    g_f.box(-1.60, +0.02, -2.35, +12.60, zf + 0.004, zf + 0.012, "carpet_corr")

    # Grand Front Stair continuing 2F -> 3F (u = -4.45..-1.75, v = -5.35..-1.85) + Protective Balustrade around stair well!
    add_stair_run(g_s, -4.45, -3.12, -5.30, -1.90, zf, 0.5*(zf + FLOOR_Z[2]), axis="V", run_dir=+1, rail_lo=False, rail_hi=True)
    g_s.box(-4.48, -1.74, -2.10, -1.74, 0.5*(zf + FLOOR_Z[2]) - 0.16, 0.5*(zf + FLOOR_Z[2]), "oak")
    add_stair_run(g_s, -3.02, -1.75, -5.30, -1.90, 0.5*(zf + FLOOR_Z[2]), FLOOR_Z[2], axis="V", run_dir=-1, rail_lo=True, rail_hi=True)
    # Rear Stair continuing 2F -> 3F
    add_stair_run(g_s, -1.50, -0.10, +1.35, +4.85, zf, FLOOR_Z[2], axis="V", run_dir=+1, rail_lo=True, rail_hi=False)

    # 2F Central Gallery Lounge opening onto Covered Balcony Loggia (u = -4.55..+4.65, v = -8.52..-4.05)
    add_sofa(g_f, +1.60, -6.55, zf + 0.008, length=2.10, depth=0.84, facing="S", fabric="sofa_cream", pillow_mat="sofa_crimson")
    add_table(g_f, +0.90, +2.30, -7.85, -7.15, zf + 0.008, h=0.45, top_mat="oak", leg_mat="oak")
    add_potted_plant(g_f, +4.10, -7.90, zf + 0.008)
    add_ceiling_fixture(g_f, "LT_2F_Gal_W", -1.20, -6.80, zc, power=190.0, kind="drum", size=(0.60, 0.60))
    add_ceiling_fixture(g_f, "LT_2F_Gal_E", +2.20, -6.80, zc, power=190.0, kind="drum", size=(0.60, 0.60))
    add_crown(g_f, "U", -8.52, +1, -4.50, +4.65, zc)

    # ------------------------------------------------------------------
    # SIGNATURE 2F "CARNATION BATHROOM" (u = +0.08..+6.48, v = +1.30..+8.60)
    # Blush-cream walls, marble floor tile, 4-sink quartz vanity + backlit mirrors,
    # DEDICATED OAK BATHROOM-BUCKET CUBBY SHELVING (Fall 2015 Newsletter!), 3 toilet stalls & 3 tiled showers!
    # ------------------------------------------------------------------
    g_s.add_wall_openings("V", +0.06, T_INT, +1.30, +8.60, zf + 0.004, zc - 0.004,
                          [(+5.20, +6.10, zf + 0.004, zf + 2.12)], "wall_blush", inner_face="W", inner_mat="wall_cream")
    add_framed_door(g_s, "V", +0.06, +5.65, zf, w=0.88, h=2.12)
    g_s.box(+0.08, +6.48, +8.54, +8.68, zf + 0.004, zc - 0.004, "wall_blush", {"N": "wall_cream"})
    g_s.box(+0.08, +6.48, +1.20, +1.34, zf + 0.004, zc - 0.004, "wall_blush", {"S": "wall_cream"})
    g_f.box(+0.22, +6.46, +1.36, +8.52, zf + 0.004, zf + 0.012, "bath_tile")
    # 4-Sink Quartz Vanity along West wall (u = +0.22, v = +1.60..+4.95)
    add_vanity(g_f, "V", +0.22, +1.65, +4.95, zf + 0.012, out_dir=+1, n_sinks=4)
    # Dedicated Open-Front Oak Bathroom-Bucket Cubby Shelving Unit along North wall (v = +8.02..+8.50, u = +0.55..+2.85)!
    g_f.box(+0.55, +0.60, +8.02, +8.50, zf + 0.014, zf + 2.08, "oak")   # Left side panel
    g_f.box(+2.80, +2.85, +8.02, +8.50, zf + 0.014, zf + 2.08, "oak")   # Right side panel
    g_f.box(+0.606, +2.794, +8.46, +8.50, zf + 0.014, zf + 2.08, "oak") # Back panel
    g_f.box(+0.606, +2.794, +8.02, +8.454, zf + 2.04, zf + 2.08, "oak") # Top cap
    for sh_z in (0.04, 0.45, 0.90, 1.35, 1.72):
        g_f.box(+0.606, +2.794, +8.02, +8.454, zf + sh_z, zf + sh_z + 0.030, "oak")
        if sh_z < 1.70:
            for bi in range(4):
                bu_c = +0.88 + bi * 0.54
                g_f.cylinder(bu_c, +8.24, zf + sh_z + 0.036, zf + sh_z + 0.28, 0.11, "bed_rose" if (bi % 2 == 0) else "bed_sage", 10, r_top=0.13)
    # 3 Private Toilet Stalls along South wall w/ full dividers, pilasters & hinged stall doors (v = +1.36..+3.10, u = +2.40..+5.85)
    for ti in range(3):
        tu_a = +2.40 + ti * 1.15
        g_f.box(tu_a, tu_a + 0.038, +1.38, +3.05, zf + 0.24, zf + 2.08, "stall_panel")
        # Front pilasters (grounded to floor) + hinged stall door w/ chrome latch
        g_f.box(tu_a + 0.044, tu_a + 0.22, +3.01, +3.05, zf + 0.014, zf + 2.12, "stall_panel")
        g_f.box(tu_a + 0.96, tu_a + 1.142, +3.01, +3.05, zf + 0.014, zf + 2.12, "stall_panel")
        g_f.box(tu_a + 0.24, tu_a + 0.94, +3.015, +3.045, zf + 0.26, zf + 2.06, "stall_panel")
        g_f.box(tu_a + 0.84, tu_a + 0.91, +3.050, +3.068, zf + 1.02, zf + 1.06, "chrome")
        add_toilet(g_f, tu_a + 0.58, +1.40, zf + 0.012, facing="N")
    g_f.box(+5.85, +5.888, +1.38, +3.05, zf + 0.24, zf + 2.08, "stall_panel")
    # 3 Tiled Walk-in Shower Stalls along North-East (v = +6.75..+8.50, u = +3.10..+6.25, clear of East window at +7.20!)
    for si in range(3):
        su_a = +3.10 + si * 1.05
        g_f.box(su_a, su_a + 0.042, +6.95, +8.50, zf + 0.014, zf + 2.15, "subway_tile")
        g_f.box(su_a + 0.05, su_a + 1.00, +6.92, +7.00, zf + 0.014, zf + 0.12, "quartz")
        g_f.cyl_axis((su_a + 0.52, +8.36, zf + 2.02), (su_a + 0.52, +8.535, zf + 2.12), 0.014, "chrome", 8)
        g_f.cylinder(su_a + 0.52, +8.36, zf + 1.98, zf + 2.04, 0.045, "chrome", 10)
    g_f.add_sign_panel("E", +0.21, +7.25, zf + 1.72, 0.72, 0.96, "mat_carnation", frame_mat="brass_gold", bezel=0.025)
    add_crown(g_f, "V", +0.21, +1, +1.36, +8.50, zc)
    add_crown(g_f, "U", +8.52, -1, +0.22, +6.46, zc)
    add_ceiling_fixture(g_f, "LT_2F_Carn_S", +3.20, +3.40, zc, power=200.0, kind="drum", size=(0.60, 0.60))
    add_ceiling_fixture(g_f, "LT_2F_Carn_N", +3.20, +6.40, zc, power=200.0, kind="drum", size=(0.60, 0.60))

    # ------------------------------------------------------------------
    # 10 FURNISHED 2F SORORITY STUDY-BEDROOMS (SW Wing, NE Wing & NW Rear Wing!)
    # ------------------------------------------------------------------
    def build_2f_bedroom(u0, u1, v0, v1, door_wall: str, door_s: float, bed_dir: str, room_id: str, throw_m: str):
        # Continuous perimeter baseboards & crown molding inside every bedroom!
        add_crown(g_f, "U", v0, +1, u0 + 0.02, u1 - 0.02, zc)
        add_crown(g_f, "U", v1, -1, u0 + 0.02, u1 - 0.02, zc)
        add_crown(g_f, "V", u0, +1, v0 + 0.02, v1 - 0.02, zc)
        add_crown(g_f, "V", u1, -1, v0 + 0.02, v1 - 0.02, zc)
        for ax, wp, od, sa, sb, tag in (
            ("U", v0, +1, u0+0.02, u1-0.02, "S"), ("U", v1, -1, u0+0.02, u1-0.02, "N"),
            ("V", u0, +1, v0+0.02, v1-0.02, "W"), ("V", u1, -1, v0+0.02, v1-0.02, "E"),
        ):
            if tag == door_wall:
                add_baseboard(g_f, ax, wp, od, sa, door_s - 0.50, zf)
                add_baseboard(g_f, ax, wp, od, door_s + 0.50, sb, zf)
            else:
                add_baseboard(g_f, ax, wp, od, sa, sb, zf)
        um, vm = 0.5*(u0+u1), 0.5*(v0+v1)
        # Warm bedroom area rug under bed + grounded bed, study desk & dresser-mirror placed strictly on SOLID interior walls (never blocking windows!)
        g_f.box(u0 + 0.25, u1 - 0.25, v0 + 0.25, v1 - 0.25, zf + 0.004, zf + 0.010, "carpet_corr")
        if bed_dir in ("N", "S"):
            add_bed(g_f, u0 + 0.78, vm, zf + 0.012, head_dir=bed_dir, w=1.02, length=2.00, throw_mat=throw_m)
            add_desk_set(g_f, u1 - 0.52, vm, zf + 0.012, facing="W", has_monitor=(room_id in ("2F_SW1", "2F_NW2")))
            # Place dresser-mirror along West interior partition wall clear of exterior window wall!
            add_dresser_mirror(g_f, "V", u0 + 0.01, +1, (v1 - 0.72 if bed_dir == "S" else v0 + 0.72), zf + 0.012)
            g_f.add_sign_panel("E", u0 + 0.01, vm, zf + 1.72, 0.65, 0.85, "mat_carnation", frame_mat="brass_gold", bezel=0.022)
        else:
            add_bed(g_f, um, v0 + 0.78, zf + 0.012, head_dir=bed_dir, w=1.02, length=2.00, throw_mat=throw_m)
            add_desk_set(g_f, um, v1 - 0.52, zf + 0.012, facing="S", has_monitor=(room_id in ("2F_NE1", "2F_NW3")))
            add_dresser_mirror(g_f, "U", v0 + 0.01, +1, (u1 - 0.72 if bed_dir == "W" else u0 + 0.72), zf + 0.012)
            g_f.add_sign_panel("N", v0 + 0.01, um, zf + 1.72, 0.65, 0.85, "mat_carnation", frame_mat="brass_gold", bezel=0.022)
        add_ceiling_fixture(g_f, f"LT_{room_id}", um, vm, zc, power=165.0, kind="drum", size=(0.55, 0.55))

    # SW Wing Corridor Walls (v = -3.95 and v = -2.25, u = -14.45..-4.65 strictly clear of V-wall at -14.60..-14.46!)
    g_s.add_wall_openings("U", -3.95, T_INT, -14.45, -4.65, zf + 0.004, zc - 0.004,
                          [(-13.40, -12.50, zf + 0.004, zf + 2.12), (-9.20, -8.30, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.add_wall_openings("U", -2.25, T_INT, -14.45, -7.15, zf + 0.004, zc - 0.004,
                          [(-13.40, -12.50, zf + 0.004, zf + 2.12), (-9.60, -8.70, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.add_wall_openings("V", -14.60, T_INT, -8.52, +0.96, zf + 0.004, zc - 0.004,
                          [(-3.55, -2.65, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.box(-10.80, -10.66, -8.50, -3.965, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(-10.80, -10.66, -2.095, +0.94, zf + 0.004, zc - 0.004, "wall_cream")
    add_framed_door(g_s, "V", -14.60, -3.10, zf)
    add_framed_door(g_s, "U", -3.95, -12.95, zf)
    add_framed_door(g_s, "U", -3.95, -8.75, zf)
    add_framed_door(g_s, "U", -2.25, -12.95, zf)
    add_framed_door(g_s, "U", -2.25, -9.15, zf)
    build_2f_bedroom(-18.15, -14.62, -8.50, +0.94, "E", -3.10, "W", "2F_SW_End", "bed_rose")
    build_2f_bedroom(-14.44, -10.82, -8.50, -3.97, "N", -12.95, "N", "2F_SW1", "bed_sage")
    build_2f_bedroom(-10.64, -6.60,  -8.50, -3.97, "N", -8.75, "N", "2F_SW2", "bed_rose")
    build_2f_bedroom(-14.44, -10.82, -2.09, +0.94, "S", -12.95, "S", "2F_SW3", "bed_sage")
    build_2f_bedroom(-10.64, -7.15,  -2.09, +0.94, "S", -9.15, "S", "2F_SW4", "bed_rose")

    # NE Wing Corridor Walls (v = -3.95 and v = -2.25, u = +4.65..+14.79 strictly clear of V-wall at +14.80..+14.94!)
    g_s.add_wall_openings("U", -3.95, T_INT, +4.65, +14.79, zf + 0.004, zc - 0.004,
                          [(+8.40, +9.30, zf + 0.004, zf + 2.12), (+12.60, +13.50, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.add_wall_openings("U", -2.25, T_INT, +6.90, +14.79, zf + 0.004, zc - 0.004,
                          [(+8.80, +9.70, zf + 0.004, zf + 2.12), (+12.60, +13.50, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.add_wall_openings("V", +14.80, T_INT, -8.52, +0.96, zf + 0.004, zc - 0.004,
                          [(-3.55, -2.65, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.box(+10.80, +10.94, -8.50, -3.965, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(+10.80, +10.94, -2.095, +0.94, zf + 0.004, zc - 0.004, "wall_cream")
    add_framed_door(g_s, "V", +14.80, -3.10, zf)
    add_framed_door(g_s, "U", -3.95, +8.85, zf)
    add_framed_door(g_s, "U", -3.95, +13.05, zf)
    add_framed_door(g_s, "U", -2.25, +9.25, zf)
    add_framed_door(g_s, "U", -2.25, +13.05, zf)
    build_2f_bedroom(+14.96, +18.30, -8.50, +0.94, "W", -3.10, "E", "2F_NE_End", "bed_sage")
    build_2f_bedroom(+6.75, +10.78,  -8.50, -3.97, "N", +8.85, "N", "2F_NE1", "bed_rose")
    build_2f_bedroom(+10.96, +14.78, -8.50, -3.97, "N", +13.05, "N", "2F_NE2", "bed_sage")
    build_2f_bedroom(+6.90, +10.78,  -2.09, +0.94, "S", +9.25, "S", "2F_NE3", "bed_rose")
    build_2f_bedroom(+10.96, +14.78, -2.09, +0.94, "S", +13.05, "S", "2F_NE4", "bed_sage")

    # NW Rear Wing Bedrooms (West side u = -6.75..-1.66 + NE rear corner u = +0.08..+6.48, v = +8.70..+16.18)
    g_s.add_wall_openings("V", -1.66, T_INT, +1.30, +12.59, zf + 0.004, zc - 0.004,
                          [(+3.40, +4.30, zf + 0.004, zf + 2.12), (+7.20, +8.10, zf + 0.004, zf + 2.12), (+11.00, +11.90, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.add_wall_openings("V", +0.06, T_INT, +8.68, +12.59, zf + 0.004, zc - 0.004,
                          [(+10.20, +11.10, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.add_wall_openings("U", +12.60, T_INT, -1.66, +0.20, zf + 0.004, zc - 0.004,
                          [(-1.20, -0.30, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.box(-6.75, -1.68, +5.40, +5.54, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(-6.75, -1.68, +9.10, +9.24, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(-6.75, -1.68, +12.60, +12.74, zf + 0.004, zc - 0.004, "wall_cream")
    add_framed_door(g_s, "V", -1.66, +3.85, zf)
    add_framed_door(g_s, "V", -1.66, +7.65, zf)
    add_framed_door(g_s, "V", -1.66, +11.45, zf)
    add_framed_door(g_s, "V", +0.06, +10.65, zf)
    add_framed_door(g_s, "U", +12.60, -0.75, zf)
    build_2f_bedroom(-6.74, -1.68, +1.34, +5.38, "E", +3.85, "E", "2F_NW1", "bed_rose")
    build_2f_bedroom(-6.74, -1.68, +5.56, +9.08, "E", +7.65, "E", "2F_NW2", "bed_sage")
    build_2f_bedroom(-6.74, -1.68, +9.26, +12.58, "E", +11.45, "E", "2F_NW3", "bed_rose")
    build_2f_bedroom(-6.74, +0.04, +12.76, +16.16, "S", -0.75, "N", "2F_NW4", "bed_sage")
    build_2f_bedroom(+0.22, +6.46, +8.70, +16.16, "W", +10.65, "N", "2F_NW5", "bed_rose")
    # Corridor lighting on 2F
    for cu_c in (-11.0, -5.8, +0.0, +5.8, +11.0):
        add_ceiling_fixture(g_f, f"LT_2F_Corr_{int(cu_c+20)}", cu_c, -3.10, zc, power=145.0, kind="can", size=(0.45, 0.45))
    add_ceiling_fixture(g_f, "LT_2F_Corr_NW", -0.80, +8.50, zc, power=145.0, kind="can", size=(0.45, 0.45))


# ==============================================================================
# 8. FLOOR 3 (3F MANSARD DORMER LEVEL): COLD-AIR SLEEPING DORMS, SUITES, 3F BATH & LAUNDRY
# ==============================================================================
def build_floor_3(g_s: MeshBuilder, g_f: MeshBuilder):
    zf, zc = FLOOR_Z[2], CLG_Z[2]
    # Perimeter walls inset safely inside steep mansard roof (M_INSET + 0.14 = 1.18m -> ZERO roof poke-through!)
    MI = M_INSET + 0.14
    # Enclose 3F habitable perimeter cleanly inside mansard attic (with crisp drywall walls + recessed dormer alcoves!)
    u_w3, u_e3 = U_SW + MI, U_NE - MI
    v_s3, v_n3 = V_WING_F + MI, V_REAR_BAR - MI
    u_nwl3, u_nwr3, v_nwe3 = U_NW_L + MI, U_NW_R - MI, V_NW_END - MI

    # Outer 3F mansard kneewalls (strictly non-overlapping corners -> 0 corner SAT!)
    g_s.box(u_w3, u_w3 + T_INT, v_s3, v_n3, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(u_e3 - T_INT, u_e3, v_s3, v_n3, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(u_w3 + T_INT + 0.006, u_e3 - T_INT - 0.006, v_s3, v_s3 + T_INT, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(u_w3 + T_INT + 0.006, u_nwl3 - 0.006, v_n3 - T_INT, v_n3, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(u_nwr3 + 0.006, u_e3 - T_INT - 0.006, v_n3 - T_INT, v_n3, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(u_nwl3, u_nwl3 + T_INT, v_n3 - T_INT, v_nwe3, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(u_nwr3 - T_INT, u_nwr3, v_n3 - T_INT, v_nwe3, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(u_nwl3 + T_INT + 0.006, u_nwr3 - T_INT - 0.006, v_nwe3 - T_INT, v_nwe3, zf + 0.004, zc - 0.004, "wall_cream")

    # 3F Central Corridor Runner & Protective Stairwell Guardrails!
    g_f.box(-12.50, +12.50, -3.85, -2.35, zf + 0.004, zf + 0.012, "carpet_corr")
    g_f.box(-1.60, +0.02, -2.35, +11.80, zf + 0.004, zf + 0.012, "carpet_corr")
    # Front stair protective mahogany-and-white balustrade on 3F landing
    g_s.box(-4.52, -1.68, -5.42, -5.34, zf + 0.90, zf + 0.96, "mahogany")
    for k in range(16):
        g_s.cylinder(-4.46 + k * 0.18, -5.38, zf + 0.008, zf + 0.895, 0.014, "trim_white", 8)

    # 1. SW COLD-AIR SLEEPING DORM (u = u_w3+0.15..-8.20, v = v_s3+0.15..v_n3-0.15 — Fall 2015 Newsletter!)
    g_s.add_wall_openings("V", -8.20, T_INT, v_s3 + T_INT + 0.006, v_n3 - T_INT - 0.006, zf + 0.004, zc - 0.004,
                          [(-3.55, -2.65, zf + 0.004, zf + 2.12)], "wall_sage")
    add_framed_door(g_s, "V", -8.20, -3.10, zf)
    add_baseboard(g_f, "V", u_w3 + T_INT, +1, v_s3 + T_INT + 0.02, v_n3 - T_INT - 0.02, zf)
    add_crown(g_f, "V", u_w3 + T_INT, +1, v_s3 + T_INT + 0.02, v_n3 - T_INT - 0.02, zc)
    add_crown(g_f, "U", v_s3 + T_INT, +1, u_w3 + T_INT + 0.02, -8.22, zc)
    add_crown(g_f, "U", v_n3 - T_INT, -1, u_w3 + T_INT + 0.02, -8.22, zc)
    g_f.add_sign_panel("E", u_w3 + T_INT, -3.80, zf + 1.65, 1.05, 0.76, "mat_purdue_art", frame_mat="walnut", bezel=0.028)
    for bi, bu in enumerate((-15.80, -13.60, -11.40, -9.40)):
        add_bed(g_f, bu, -6.30, zf, head_dir="S", w=0.98, length=1.96, throw_mat=("bed_rose" if bi % 2 == 0 else "bed_sage"))
        add_bed(g_f, bu, -1.25, zf, head_dir="N", w=0.98, length=1.96, throw_mat=("bed_sage" if bi % 2 == 0 else "bed_rose"))
        if bi < 3:
            add_table(g_f, bu + 0.85, bu + 1.35, -7.20, -6.70, zf, h=0.56, top_mat="oak", leg_mat="oak")
            add_table(g_f, bu + 0.85, bu + 1.35, -0.82, -0.32, zf, h=0.56, top_mat="oak", leg_mat="oak")
    add_ceiling_fixture(g_f, "LT_3F_Dorm_W", -14.20, -3.80, zc, power=200.0, kind="drum", size=(0.60, 0.60))
    add_ceiling_fixture(g_f, "LT_3F_Dorm_E", -10.20, -3.80, zc, power=200.0, kind="drum", size=(0.60, 0.60))

    # 2. NE COLD-AIR SLEEPING DORM & STUDY SUITE (u = +8.20..u_e3-0.15, v = v_s3+0.15..v_n3-0.15)
    g_s.add_wall_openings("V", +8.20, T_INT, v_s3 + T_INT + 0.006, v_n3 - T_INT - 0.006, zf + 0.004, zc - 0.004,
                          [(-3.55, -2.65, zf + 0.004, zf + 2.12)], "wall_cream")
    add_framed_door(g_s, "V", +8.20, -3.10, zf)
    for bi, bu in enumerate((+9.80, +12.00, +14.20, +16.10)):
        add_bed(g_f, bu, -6.30, zf, head_dir="S", w=0.98, length=1.96, throw_mat=("bed_sage" if bi % 2 == 0 else "bed_rose"))
        add_bed(g_f, bu, -1.25, zf, head_dir="N", w=0.98, length=1.96, throw_mat=("bed_rose" if bi % 2 == 0 else "bed_sage"))
    add_ceiling_fixture(g_f, "LT_3F_NDorm_W", +10.80, -3.80, zc, power=200.0, kind="drum", size=(0.60, 0.60))
    add_ceiling_fixture(g_f, "LT_3F_NDorm_E", +14.80, -3.80, zc, power=200.0, kind="drum", size=(0.60, 0.60))

    # 3. 3F COMMUNAL BATHROOM (u = +0.08..u_nwr3-0.15, v = +1.30..+8.50 — fully enclosed w/ South partition, Stalls, Showers & Buckets!)
    g_s.add_wall_openings("V", +0.06, T_INT, +1.30, +8.49, zf + 0.004, zc - 0.004,
                          [(+5.20, +6.10, zf + 0.004, zf + 2.12)], "wall_blush")
    add_framed_door(g_s, "V", +0.06, +5.65, zf)
    g_s.box(+0.206, u_nwr3 - 0.146, +1.20, +1.34, zf + 0.004, zc - 0.004, "wall_blush", {"S": "wall_cream"})
    g_s.box(+0.206, u_nwr3 - 0.146, +8.50, +8.64, zf + 0.004, zc - 0.004, "wall_blush", {"N": "wall_cream"})
    g_f.box(+0.22, u_nwr3 - 0.16, +1.36, +8.48, zf + 0.004, zf + 0.012, "bath_tile")
    add_vanity(g_f, "V", +0.22, +1.70, +4.80, zf + 0.012, out_dir=+1, n_sinks=3)
    for ti in range(3):
        tu_a = +1.90 + ti * 1.15
        g_f.box(tu_a, tu_a + 0.038, +1.38, +3.02, zf + 0.24, zf + 2.06, "stall_panel")
        g_f.box(tu_a + 0.044, tu_a + 0.22, +2.98, +3.02, zf + 0.014, zf + 2.10, "stall_panel")
        g_f.box(tu_a + 0.96, tu_a + 1.142, +2.98, +3.02, zf + 0.014, zf + 2.10, "stall_panel")
        g_f.box(tu_a + 0.232, tu_a + 0.948, +2.985, +3.015, zf + 0.26, zf + 2.04, "stall_panel")
        add_toilet(g_f, tu_a + 0.58, +1.42, zf + 0.012, facing="N")
    g_f.box(+5.35, +5.388, +1.38, +3.02, zf + 0.24, zf + 2.06, "stall_panel")
    for si in range(2):
        su_a = +3.10 + si * 1.15
        g_f.box(su_a, su_a + 0.042, +6.95, +8.48, zf + 0.014, zf + 2.12, "subway_tile")
        g_f.box(su_a + 0.05, su_a + 1.10, +6.92, +7.00, zf + 0.014, zf + 0.12, "quartz")
        g_f.cyl_axis((su_a + 0.55, +8.34, zf + 2.00), (su_a + 0.55, +8.495, zf + 2.10), 0.014, "chrome", 8)
        g_f.cylinder(su_a + 0.55, +8.34, zf + 1.96, zf + 2.02, 0.045, "chrome", 10)
    # Open-front oak bucket cubby shelving on 3F bath too
    g_f.box(+0.60, +0.65, +8.02, +8.48, zf + 0.014, zf + 2.02, "oak")
    g_f.box(+2.55, +2.60, +8.02, +8.48, zf + 0.014, zf + 2.02, "oak")
    g_f.box(+0.656, +2.544, +8.44, +8.48, zf + 0.014, zf + 2.02, "oak")
    for sh_z in (0.04, 0.50, 1.00, 1.50, 1.98):
        g_f.box(+0.656, +2.544, +8.02, +8.434, zf + sh_z, zf + sh_z + 0.030, "oak")
        if sh_z < 1.90:
            for bi in range(3):
                g_f.cylinder(+0.98 + bi * 0.62, +8.22, zf + sh_z + 0.036, zf + sh_z + 0.28, 0.11, "bed_sage" if bi % 2 == 0 else "bed_rose", 10, r_top=0.13)
    add_ceiling_fixture(g_f, "LT_3F_Bath", +2.90, +4.90, zc, power=190.0, kind="drum", size=(0.60, 0.60))

    # 4. 3F RESIDENT LAUNDRY ROOM (u = u_nwl3+0.15..-1.66, v = +1.30..+7.60 — fully enclosed w/ South partition!)
    g_s.add_wall_openings("V", -1.66, T_INT, +1.30, +7.59, zf + 0.004, zc - 0.004,
                          [(+4.00, +4.90, zf + 0.004, zf + 2.12)], "wall_cream")
    add_framed_door(g_s, "V", -1.66, +4.45, zf)
    g_s.box(u_nwl3 + 0.146, -1.666, +1.20, +1.34, zf + 0.004, zc - 0.004, "wall_cream")
    g_s.box(u_nwl3 + 0.146, -1.666, +7.60, +7.74, zf + 0.004, zc - 0.004, "wall_cream")
    g_f.box(u_nwl3 + 0.16, -1.68, +1.36, +7.58, zf + 0.004, zf + 0.012, "bath_tile")
    # 3 Commercial Washers + 3 Dryers along West wall (chrome door bezel + dark drum glass + dials!) + Oak Folding Table + Baskets!
    for wi in range(6):
        wv = +1.85 + wi * 0.92
        g_f.box(u_nwl3 + 0.20, u_nwl3 + 0.96, wv - 0.38, wv + 0.38, zf + 0.014, zf + 1.02, "trim_white")
        g_f.box(u_nwl3 + 0.962, u_nwl3 + 0.978, wv - 0.35, wv + 0.35, zf + 0.84, zf + 1.00, "stainless")
        g_f.cyl_axis((u_nwl3 + 0.955, wv, zf + 0.48), (u_nwl3 + 0.992, wv, zf + 0.48), 0.22, "chrome", 16)
        g_f.cyl_axis((u_nwl3 + 0.993, wv, zf + 0.48), (u_nwl3 + 1.004, wv, zf + 0.48), 0.17, "piano_black", 16)
        g_f.cyl_axis((u_nwl3 + 0.979, wv - 0.18, zf + 0.92), (u_nwl3 + 1.002, wv - 0.18, zf + 0.92), 0.026, "iron_black", 10)
    add_table(g_f, -3.55, -2.45, +2.60, +5.80, zf + 0.012, h=0.86, top_mat="oak", leg_mat="iron_black")
    # 2 woven laundry baskets & folded linens on oak folding table!
    g_f.box(-3.30, -2.75, +3.10, +3.75, zf + 0.878, zf + 1.12, "bed_rose")
    g_f.box(-3.28, -2.77, +4.45, +5.10, zf + 0.878, zf + 1.06, "bed_white")
    add_crown(g_f, "V", u_nwl3 + T_INT, +1, +1.36, +7.58, zc)
    add_ceiling_fixture(g_f, "LT_3F_Laundry", -3.80, +4.50, zc, power=180.0, kind="drum", size=(0.55, 0.55))

    # 5. 3F NW QUIET STUDY & UPPER RESIDENT SUITES (v = +7.76..v_nwe3-0.16)
    g_s.add_wall_openings("V", -1.66, T_INT, +7.75, +11.79, zf + 0.004, zc - 0.004,
                          [(+9.30, +10.20, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.add_wall_openings("V", +0.06, T_INT, +8.65, +11.79, zf + 0.004, zc - 0.004,
                          [(+9.60, +10.50, zf + 0.004, zf + 2.12)], "wall_cream")
    g_s.add_wall_openings("U", +11.80, T_INT, u_nwl3 + 0.146, u_nwr3 - 0.146, zf + 0.004, zc - 0.004,
                          [(-1.20, -0.30, zf + 0.004, zf + 2.12)], "wall_cream")
    add_framed_door(g_s, "V", -1.66, +9.75, zf)
    add_framed_door(g_s, "V", +0.06, +10.05, zf)
    add_framed_door(g_s, "U", +11.80, -0.75, zf)
    add_bed(g_f, -3.85, +9.60, zf, head_dir="W", w=1.02, length=2.00, throw_mat="bed_rose")
    add_desk_set(g_f, -3.85, +11.20, zf, facing="S")
    add_bed(g_f, +3.20, +10.10, zf, head_dir="E", w=1.02, length=2.00, throw_mat="bed_sage")
    add_desk_set(g_f, +2.60, +13.50, zf, facing="S")
    add_bed(g_f, -2.40, +13.60, zf, head_dir="N", w=1.02, length=2.00, throw_mat="bed_rose")
    add_ceiling_fixture(g_f, "LT_3F_NW_W", -3.80, +9.80, zc, power=165.0, kind="drum", size=(0.55, 0.55))
    add_ceiling_fixture(g_f, "LT_3F_NW_E", +2.90, +10.20, zc, power=165.0, kind="drum", size=(0.55, 0.55))
    add_ceiling_fixture(g_f, "LT_3F_NW_N", +0.00, +13.60, zc, power=180.0, kind="drum", size=(0.55, 0.55))
    add_ceiling_fixture(g_f, "LT_3F_Center", +1.80, -5.20, zc, power=190.0, kind="drum", size=(0.60, 0.60))
    add_sofa(g_f, +2.00, -6.40, zf + 0.008, length=2.10, depth=0.84, facing="N", fabric="sofa_char", pillow_mat="mat_chevron")
    add_table(g_f, +1.30, +2.70, -5.45, -4.75, zf + 0.008, h=0.45, top_mat="oak", leg_mat="oak")


# ==============================================================================
# 9. MAIN SCENE ASSEMBLY & CLEAN EXPORT CONTRACT
# ==============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(f"Building_{ASSET_ID}")
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    coll = bpy.data.collections.new(f"Asset_{ASSET_ID}")
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(f"AssetRoot_{ASSET_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    imgs = load_and_pack_textures()
    mats = build_materials(imgs)

    g_shell = MeshBuilder("AXO_ExteriorShell", mats)
    g_trim  = MeshBuilder("AXO_ExteriorTrim", mats)
    g_roof  = MeshBuilder("AXO_MansardRoof", mats)
    g_glass = MeshBuilder("AXO_ExteriorGlazing", mats)
    g_site  = MeshBuilder("AXO_PatioAndSite", mats)
    g_f1s   = MeshBuilder("AXO_F1_Structure", mats)
    g_f1f   = MeshBuilder("AXO_F1_Furnishings", mats)
    g_f2s   = MeshBuilder("AXO_F2_Structure", mats)
    g_f2f   = MeshBuilder("AXO_F2_Furnishings", mats)
    g_f3s   = MeshBuilder("AXO_F3_Structure", mats)
    g_f3f   = MeshBuilder("AXO_F3_Furnishings", mats)

    build_exterior_shell(g_shell, g_trim, g_roof, g_glass, g_site)
    build_floor_1(g_f1s, g_f1f)
    build_floor_2(g_f2s, g_f2f)
    build_floor_3(g_f3s, g_f3f)

    meshes_created = []
    for mb, recalc in (
        (g_shell, True), (g_trim, True), (g_roof, True), (g_glass, False), (g_site, True),
        (g_f1s, True), (g_f1f, True), (g_f2s, True), (g_f2f, True), (g_f3s, True), (g_f3f, True),
    ):
        obj = mb.finalize(coll, root, recalc_normals=recalc)
        meshes_created.append(obj)

    # Invisible Native Cycles AREA Lights paired 1:1 with ceiling fixtures (0 visible planes, 0 fireflies!)
    for lname, (lu, lv, lz), (sx, sy), pwr, col in LIGHTS_SPEC:
        ld = bpy.data.lights.new(name=lname, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = pwr
        ld.color = col
        lo = bpy.data.objects.new(name=lname, object_data=ld)
        lo.location = W(lu, lv, lz)
        lo.rotation_euler = (0.0, 0.0, THETA)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.visible_shadow = False
        coll.objects.link(lo)
        lo.parent = root

    bpy.ops.file.pack_all()
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    tot_v = sum(len(o.data.vertices) for o in meshes_created)
    tot_f = sum(len(o.data.polygons) for o in meshes_created)
    print(f"AXO_SECOND_PASS_SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(meshes_created)} meshes: {tot_v} verts / {tot_f} faces, {len(LIGHTS_SPEC)} invisible AREA lights, {len(imgs)} packed images)")


if __name__ == "__main__":
    main()
