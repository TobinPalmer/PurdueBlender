"""Shared exact-GIS coordinate frame, MeshBuilder, and PBR materials for Rank 181 Hull AAMB Complex."""
from __future__ import annotations
import math
from pathlib import Path
import bpy
from mathutils import Vector

ASSET_ID = "massing_hull_all_american_marching_band_complex_665bcb7"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

ROOT_DIR = Path(__file__).resolve().parents[4]
TEX_DIR = Path(__file__).resolve().parents[1] / "textures"
BLEND_OUT = ROOT_DIR / "modular" / "buildings" / f"{ASSET_ID}.blend"

# Exact Purdue GIS FID 431 local frame (matching V0..V7 to <= 0.0005 m!)
CX, CY = -0.050806, -2.013703
THETA = math.radians(-1.446215)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

U_W, U_E = -6.5624, +6.5624       # Main high-bay width = 13.1248 m
U_NW, U_NE = -5.6333, +5.6333     # North TREC connector width = 11.2666 m
V_S, V_M, V_N = -8.03155, +8.03155, +12.57819  # Main = 16.0631 m, North bay = 4.5466 m

# Verified vertical datums (calibrated vs TREC 3DEP LiDAR 3.85m brick + April 2026 GSV)
Z_SLAB = 0.08          # Interior finished floor slab top
Z_CONN = 3.85          # North TREC connector bay flat parapet top
Z_CONN_CLG = 3.25      # North connector ceiling underside
Z_INT_CLG = 3.10       # Acoustic drop ceiling in Office/Uniform/Locker/Restroom zones
Z_WEST = 7.35          # High-bay West (Hull Field) parapet top
Z_EAST = 5.95          # High-bay East (Parking) parapet top
Z_BAND0, Z_BAND1 = 4.25, 4.90      # Signature silver-gray horizontal accent band
Z_JOG0, Z_JOG1 = 5.30, 5.95        # Signature NW vertical step-up band on West facade
T_EXT = 0.24           # Exterior insulated wall assembly thickness (dual-wythe)
T_INT = 0.14           # Interior drywall partition thickness


def z_parapet(u: float) -> float:
    """Exact linear West->East mono-slope parapet top at building coordinate u."""
    t = max(0.0, min(1.0, (u - U_W) / (U_E - U_W)))
    return Z_WEST + (Z_EAST - Z_WEST) * t


def z_deck(u: float) -> float:
    """Top of low-slope TPO roof membrane recessed cleanly inside parapet."""
    return z_parapet(u) - 0.26


def z_soffit(u: float) -> float:
    """Underside of bright white insulated high-bay roof liner."""
    return z_parapet(u) - 0.56


def W(u: float, v: float, z: float) -> tuple[float, float, float]:
    """Transform building-aligned (u, v, z) into exact manifest local (X, Y, Z)."""
    return (CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z)


def load_img(fname: str, colorspace: str = "sRGB"):
    p = TEX_DIR / fname
    img = bpy.data.images.load(str(p), check_existing=True)
    img.colorspace_settings.name = colorspace
    img.pack()
    return img


def build_materials() -> dict[str, bpy.types.Material]:
    mats: dict[str, bpy.types.Material] = {}

    def add_pbr(key: str, name: str, col, rough=0.55, metal=0.0, spec=0.5, noise_s=0.0, noise_amp=0.04, bump=0.0):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*col, 1.0)
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = spec
        if noise_s > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_s
            ns.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["Factor"].default_value = noise_amp
            mix.inputs[6].default_value = (*col, 1.0)
            mix.inputs[7].default_value = (col[0] * 0.78, col[1] * 0.78, col[2] * 0.78, 1.0)
            nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
            if bump > 0.0:
                bp = nt.nodes.new("ShaderNodeBump")
                bp.inputs["Strength"].default_value = bump
                bp.inputs["Distance"].default_value = 0.008
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
                nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        mats[key] = m

    def add_tex(key: str, name: str, fname: str, rough=0.35, metal=0.0, emit=0.0, alpha=False):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = load_img(fname, "sRGB")
        tex.extension = "CLIP"
        nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if emit > 0.0 and "Emission Color" in bs.inputs:
            nt.links.new(tex.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = emit
        if alpha:
            nt.links.new(tex.outputs["Alpha"], bs.inputs["Alpha"])
        mats[key] = m

    # --- Exterior Architectural Metals & Roof ---
    # Dark charcoal vertical standing-rib metal wall panels (using packed seamless rib height map!)
    m_rib = bpy.data.materials.new("HULL_Metal_CharcoalRib")
    m_rib.use_nodes = True
    nt = m_rib.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.115, 0.122, 0.134, 1.0)
    bs.inputs["Roughness"].default_value = 0.44
    bs.inputs["Metallic"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.35, 1.35, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    rtex = nt.nodes.new("ShaderNodeTexImage")
    rtex.image = load_img("hull_metal_rib_bump.png", "Non-Color")
    nt.links.new(mp.outputs["Vector"], rtex.inputs["Vector"])
    # Subtle rib shading modulation + crisp normal bump (deep dark charcoal matching April 2026 GSV!)
    rmix = nt.nodes.new("ShaderNodeMix")
    rmix.data_type = "RGBA"
    rmix.inputs["Factor"].default_value = 0.28
    rmix.inputs[6].default_value = (0.034, 0.038, 0.044, 1.0)
    rmix.inputs[7].default_value = (0.064, 0.070, 0.080, 1.0)
    nt.links.new(rtex.outputs["Color"], rmix.inputs["Factor"])
    nt.links.new(rmix.outputs[2], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.72
    bp.inputs["Distance"].default_value = 0.022
    nt.links.new(rtex.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    mats["charcoal_rib"] = m_rib

    add_pbr("charcoal_flat", "HULL_Metal_CharcoalFlat", (0.042, 0.046, 0.054), rough=0.38, metal=0.62)
    add_pbr("charcoal_door", "HULL_Metal_OverheadDoor", (0.056, 0.060, 0.070), rough=0.40, metal=0.58)
    add_pbr("silver_band",   "HULL_Metal_SilverBand",   (0.32, 0.34, 0.38), rough=0.32, metal=0.65)
    add_pbr("silver_trim",   "HULL_Metal_SilverCoping", (0.44, 0.46, 0.50), rough=0.28, metal=0.70)
    add_pbr("white_alum",    "HULL_Metal_WhiteAlum",    (0.86, 0.87, 0.88), rough=0.30, metal=0.25)
    add_pbr("bollard_yel",   "HULL_Safety_Yellow",      (0.95, 0.62, 0.01), rough=0.32, metal=0.10)
    add_pbr("roof_tpo",      "HULL_Roof_TPO_Light",     (0.68, 0.70, 0.72), rough=0.68, noise_s=3.5, noise_amp=0.14, bump=0.10)
    add_pbr("roof_epdm",     "HULL_Roof_EPDM_Dark",     (0.18, 0.19, 0.21), rough=0.78, noise_s=4.0, noise_amp=0.12, bump=0.08)
    add_pbr("concrete_ext",  "HULL_Site_Concrete",      (0.58, 0.57, 0.54), rough=0.84, noise_s=4.5, noise_amp=0.14, bump=0.14)
    add_pbr("louver_dark",   "HULL_Metal_LouverDark",   (0.08, 0.085, 0.095), rough=0.45, metal=0.65)
    add_pbr("galv_steel",    "HULL_Metal_Galvanized",   (0.54, 0.56, 0.59), rough=0.36, metal=0.85, noise_s=8.0, noise_amp=0.12)

    # --- Glazing (Single-Sheet Backfacing Exterior + Frosted Privacy + Clear Interior) ---
    for key, name, t_out, t_in, r_min, r_max in (
        ("glass_ext", "HULL_Glass_Exterior", (0.24, 0.34, 0.42), (0.94, 0.97, 0.99), 0.16, 0.48),
        ("glass_int", "HULL_Glass_Interior", (0.93, 0.96, 0.98), (0.93, 0.96, 0.98), 0.04, 0.12),
    ):
        mg = bpy.data.materials.new(name)
        mg.use_nodes = True
        gnt = mg.node_tree
        gnt.nodes.clear()
        out = gnt.nodes.new("ShaderNodeOutputMaterial")
        geom = gnt.nodes.new("ShaderNodeNewGeometry")
        lp = gnt.nodes.new("ShaderNodeLightPath")
        tr_in = gnt.nodes.new("ShaderNodeBsdfTransparent")
        tr_in.inputs["Color"].default_value = (*t_in, 1.0)
        tr_out = gnt.nodes.new("ShaderNodeBsdfTransparent")
        tr_out.inputs["Color"].default_value = (*t_out, 1.0)
        gl = gnt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (0.86, 0.92, 0.98, 1.0)
        gl.inputs["Roughness"].default_value = 0.03
        lw = gnt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.25
        mp_r = gnt.nodes.new("ShaderNodeMapRange")
        mp_r.inputs["To Min"].default_value = r_min
        mp_r.inputs["To Max"].default_value = r_max
        gnt.links.new(lw.outputs["Facing"], mp_r.inputs["Value"])
        mx_out = gnt.nodes.new("ShaderNodeMixShader")
        gnt.links.new(mp_r.outputs["Result"], mx_out.inputs["Fac"])
        gnt.links.new(tr_out.outputs["BSDF"], mx_out.inputs[1])
        gnt.links.new(gl.outputs["BSDF"], mx_out.inputs[2])
        mx_bf = gnt.nodes.new("ShaderNodeMixShader")
        gnt.links.new(geom.outputs["Backfacing"], mx_bf.inputs["Fac"])
        gnt.links.new(mx_out.outputs["Shader"], mx_bf.inputs[1])
        gnt.links.new(tr_in.outputs["BSDF"], mx_bf.inputs[2])
        mx_sh = gnt.nodes.new("ShaderNodeMixShader")
        gnt.links.new(lp.outputs["Is Shadow Ray"], mx_sh.inputs["Fac"])
        gnt.links.new(mx_bf.outputs["Shader"], mx_sh.inputs[1])
        gnt.links.new(tr_in.outputs["BSDF"], mx_sh.inputs[2])
        gnt.links.new(mx_sh.outputs["Shader"], out.inputs["Surface"])
        mats[key] = mg

    # Acid-etched frosted privacy glass for ADA Restroom clerestory windows
    mf = bpy.data.materials.new("HULL_Glass_FrostedPrivacy")
    mf.use_nodes = True
    fnt = mf.node_tree
    fnt.nodes.clear()
    outf = fnt.nodes.new("ShaderNodeOutputMaterial")
    lpf = fnt.nodes.new("ShaderNodeLightPath")
    tlf = fnt.nodes.new("ShaderNodeBsdfTranslucent")
    tlf.inputs["Color"].default_value = (0.86, 0.90, 0.93, 1.0)
    glf = fnt.nodes.new("ShaderNodeBsdfGlossy")
    glf.inputs["Color"].default_value = (0.90, 0.94, 0.97, 1.0)
    glf.inputs["Roughness"].default_value = 0.22
    mxf1 = fnt.nodes.new("ShaderNodeMixShader")
    mxf1.inputs["Fac"].default_value = 0.22
    fnt.links.new(tlf.outputs["BSDF"], mxf1.inputs[1])
    fnt.links.new(glf.outputs["BSDF"], mxf1.inputs[2])
    trf = fnt.nodes.new("ShaderNodeBsdfTransparent")
    trf.inputs["Color"].default_value = (0.92, 0.95, 0.97, 1.0)
    mxf2 = fnt.nodes.new("ShaderNodeMixShader")
    fnt.links.new(lpf.outputs["Is Shadow Ray"], mxf2.inputs["Fac"])
    fnt.links.new(mxf1.outputs["Shader"], mxf2.inputs[1])
    fnt.links.new(trf.outputs["BSDF"], mxf2.inputs[2])
    fnt.links.new(mxf2.outputs["Shader"], outf.inputs["Surface"])
    mats["glass_frosted"] = mf

    # --- Interior Finishes & Equipment ---
    add_pbr("drywall",        "HULL_Int_Drywall",        (0.84, 0.83, 0.80), rough=0.78)
    add_pbr("liner_white",    "HULL_Int_RoofLiner",      (0.88, 0.89, 0.90), rough=0.72)
    add_pbr("accent_char",    "HULL_Int_AccentChar",     (0.08, 0.088, 0.102), rough=0.66)
    add_pbr("purdue_gold",    "HULL_Purdue_OldGold",     (0.62, 0.46, 0.14), rough=0.28, metal=0.68)
    add_pbr("purdue_black",   "HULL_Purdue_Black",       (0.024, 0.026, 0.032), rough=0.36, metal=0.25)
    add_pbr("brass",          "HULL_Metal_Brass",        (0.82, 0.64, 0.22), rough=0.16, metal=0.95)
    add_pbr("brass_dark",     "HULL_Metal_BrassThroat",  (0.18, 0.13, 0.04), rough=0.38, metal=0.88)
    add_pbr("chrome",         "HULL_Metal_Chrome",       (0.84, 0.86, 0.88), rough=0.14, metal=0.96)
    add_pbr("stainless",      "HULL_Metal_Stainless",    (0.68, 0.70, 0.74), rough=0.24, metal=0.92)
    add_pbr("steel_dark",     "HULL_Metal_SteelDark",    (0.042, 0.046, 0.054), rough=0.38, metal=0.82)
    add_pbr("steel_beam",     "HULL_Struct_SteelBeam",   (0.085, 0.095, 0.110), rough=0.42, metal=0.76)
    add_pbr("concrete_int",   "HULL_Int_SealedConcrete", (0.42, 0.43, 0.44), rough=0.38, noise_s=3.5, noise_amp=0.12, bump=0.05)
    add_pbr("terrazzo",       "HULL_Int_Terrazzo",       (0.64, 0.63, 0.60), rough=0.28, noise_s=14.0, noise_amp=0.14)
    add_pbr("carpet_office",  "HULL_Int_CarpetChar",     (0.085, 0.092, 0.105), rough=0.92, noise_s=18.0, noise_amp=0.16, bump=0.14)
    add_pbr("oak",            "HULL_Wood_WarmOak",       (0.48, 0.33, 0.18), rough=0.42, noise_s=9.0, noise_amp=0.14)
    add_pbr("rosewood",       "HULL_Wood_Rosewood",      (0.24, 0.11, 0.06), rough=0.34)
    add_pbr("quartz",         "HULL_Fix_Quartz",         (0.86, 0.85, 0.82), rough=0.18)
    add_pbr("porcelain",      "HULL_Fix_Porcelain",      (0.92, 0.93, 0.94), rough=0.12)
    add_pbr("mirror",         "HULL_Fix_Mirror",         (0.95, 0.96, 0.97), rough=0.018, metal=1.0, spec=1.0)
    add_pbr("stall_panel",    "HULL_Fix_StallPanel",     (0.32, 0.34, 0.38), rough=0.36)
    add_pbr("slate_cap",      "HULL_Fix_SlateCap",       (0.16, 0.17, 0.19), rough=0.38)
    add_pbr("act_ceil",       "HULL_Int_ACT_Ceiling",    (0.86, 0.86, 0.84), rough=0.80)
    add_pbr("led_lens",       "HULL_Fix_LED_Lens",       (0.96, 0.97, 0.98), rough=0.22)
    add_pbr("rubber_black",   "HULL_Prop_RubberBlack",   (0.04, 0.04, 0.045), rough=0.72)
    add_pbr("drum_cream",     "HULL_Prop_DrumHead",      (0.90, 0.88, 0.80), rough=0.42)
    add_pbr("case_black",     "HULL_Prop_FlightCase",    (0.07, 0.075, 0.085), rough=0.48)
    add_pbr("cooler_gold",    "HULL_Prop_CoolerGold",    (0.76, 0.58, 0.14), rough=0.36)
    add_pbr("fire_red",       "HULL_Prop_FireRed",       (0.68, 0.08, 0.07), rough=0.32)
    add_pbr("chair_fabric",   "HULL_Prop_ChairMesh",     (0.12, 0.13, 0.15), rough=0.82)

    # Ceramic wall/floor tile with procedural crisp grout grid (bath_tile)
    m_bt = bpy.data.materials.new("HULL_Int_BathTile")
    m_bt.use_nodes = True
    bnt = m_bt.node_tree
    bbs = bnt.nodes["Principled BSDF"]
    bbs.inputs["Roughness"].default_value = 0.28
    btc = bnt.nodes.new("ShaderNodeTexCoord")
    brk = bnt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Mortar Size"].default_value = 0.015
    brk.inputs["Brick Width"].default_value = 0.50
    brk.inputs["Row Height"].default_value = 0.50
    brk.inputs["Color1"].default_value = (0.83, 0.84, 0.85, 1.0)
    brk.inputs["Color2"].default_value = (0.80, 0.81, 0.82, 1.0)
    brk.inputs["Mortar"].default_value = (0.52, 0.54, 0.56, 1.0)
    bnt.links.new(btc.outputs["UV"], brk.inputs["Vector"])
    bnt.links.new(brk.outputs["Color"], bbs.inputs["Base Color"])
    mats["bath_tile"] = m_bt

    # --- Packed RGBA Graphic Materials ---
    add_tex("mat_medallion",  "HULL_Sign_AAMB_Medallion", "hull_aamb_medallion.png", rough=0.30, metal=0.15, alpha=True)
    add_tex("mat_big_drum",   "HULL_Prop_WorldsLargestDrum", "hull_worlds_largest_drum.png", rough=0.38)
    add_tex("mat_donor",      "HULL_Sign_DonorPlaque",    "hull_donor_plaque.png", rough=0.26, metal=0.55)
    add_tex("mat_trec_sign",  "HULL_Sign_TREC_Portal",    "hull_trec_portal_sign.png", rough=0.28)
    add_tex("mat_drill_ui",   "HULL_Prop_DrillMonitor",   "hull_drill_monitor.png", rough=0.18, emit=0.75)
    add_tex("mat_whiteboard", "HULL_Prop_Whiteboard",     "hull_schedule_whiteboard.png", rough=0.24)
    add_tex("mat_history",    "HULL_Prop_HistoryArt",     "hull_aamb_history_art.png", rough=0.32)
    add_tex("mat_exit",       "HULL_Sign_Exit",           "hull_exit_sign.png", rough=0.25, emit=1.6)
    add_tex("mat_aed",        "HULL_Sign_AED",            "hull_aed_sign.png", rough=0.28)
    return mats


class MeshBuilder:
    """Zero-coplanar bmesh/pydata geometry accumulator in building-aligned (u, v, z) space."""
    def __init__(self, name: str, mats: dict[str, bpy.types.Material]):
        self.name = name
        self.mats = mats
        self.mat_list: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}
        self.verts: list[tuple[float, float, float]] = []
        self.faces: list[tuple[int, ...]] = []
        self.f_mats: list[int] = []
        self.f_uvs: dict[int, list[tuple[float, float]]] = {}

    def _mi(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats[key])
        return self.mat_idx[key]

    @staticmethod
    def _auto_uv(pts: list[tuple[float, float, float]]) -> list[tuple[float, float]]:
        p0, p1, p2 = Vector(pts[0]), Vector(pts[1]), Vector(pts[2])
        n = (p1 - p0).cross(p2 - p0)
        if abs(n.z) >= abs(n.x) and abs(n.z) >= abs(n.y):
            return [(p[0], p[1]) for p in pts]
        if abs(n.x) >= abs(n.y):
            return [(p[1], p[2]) for p in pts]
        return [(p[0], p[2]) for p in pts]

    def poly(self, pts: list[tuple[float, float, float]], mat_key: str, uvs=None):
        if len(pts) < 3:
            return
        k = len(self.verts)
        for p in pts:
            self.verts.append(W(*p))
        fi = len(self.faces)
        self.faces.append(tuple(range(k, k + len(pts))))
        self.f_mats.append(self._mi(mat_key))
        self.f_uvs[fi] = list(uvs) if uvs is not None else self._auto_uv(pts)

    def quad(self, p0, p1, p2, p3, mat_key: str, uv01: bool = False):
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] if uv01 else None
        self.poly([p0, p1, p2, p3], mat_key, uvs=uvs)

    def box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
            mat_key: str, face_mats: dict[str, str | None] | None = None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        fm = face_mats or {}
        pts = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
               (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
        k = len(self.verts)
        for p in pts:
            self.verts.append(W(*p))
        for tag, idx in (("D", (0, 3, 2, 1)), ("U", (4, 5, 6, 7)),
                         ("S", (0, 1, 5, 4)), ("E", (1, 2, 6, 5)),
                         ("N", (2, 3, 7, 6)), ("W", (3, 0, 4, 7))):
            mk = fm.get(tag, mat_key)
            if mk is None:
                continue
            fi = len(self.faces)
            self.faces.append(tuple(k + i for i in idx))
            self.f_mats.append(self._mi(mk))
            self.f_uvs[fi] = self._auto_uv([pts[i] for i in idx])

    def poly_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat_key: str,
                   side_mat=None, top_mat=None, bot_mat=None):
        n = len(poly_uv)
        if z1 <= z0 + 1e-5 or n < 3:
            return
        a2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        if a2 < 0:
            poly_uv = list(reversed(poly_uv))
        sm = side_mat or mat_key
        tm = top_mat or mat_key
        bm = bot_mat or mat_key
        kb = len(self.verts)
        for u, v in poly_uv:
            self.verts.append(W(u, v, z0))
        kt = len(self.verts)
        for u, v in poly_uv:
            self.verts.append(W(u, v, z1))
        for i in range(n):
            ni = (i + 1) % n
            fi = len(self.faces)
            self.faces.append((kb + i, kb + ni, kt + ni, kt + i))
            self.f_mats.append(self._mi(sm))
            sl = math.hypot(poly_uv[ni][0] - poly_uv[i][0], poly_uv[ni][1] - poly_uv[i][1])
            self.f_uvs[fi] = [(0.0, z0), (sl, z0), (sl, z1), (0.0, z1)]
        for seq, base_k, mk in (
            (tuple(kb + i for i in range(n - 1, -1, -1)), kb, bm),
            (tuple(kt + i for i in range(n)), kt, tm),
        ):
            fi = len(self.faces)
            self.faces.append(seq)
            self.f_mats.append(self._mi(mk))
            self.f_uvs[fi] = [(poly_uv[idx - base_k][0], poly_uv[idx - base_k][1]) for idx in seq]

    def cylinder(self, cu: float, cv: float, z0: float, z1: float, r: float, mat_key: str,
                 segs: int = 12, r_top: float | None = None):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        kb = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(W(cu + r * math.cos(a), cv + r * math.sin(a), z0))
        kt = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(W(cu + rt * math.cos(a), cv + rt * math.sin(a), z1))
        mi = self._mi(mat_key)
        for i in range(segs):
            ni = (i + 1) % segs
            fi = len(self.faces)
            self.faces.append((kb + i, kb + ni, kt + ni, kt + i))
            self.f_mats.append(mi)
            self.f_uvs[fi] = [(i / segs, 0.0), ((i + 1) / segs, 0.0), ((i + 1) / segs, 1.0), (i / segs, 1.0)]
        for seq in (tuple(kb + i for i in range(segs - 1, -1, -1)), tuple(kt + i for i in range(segs))):
            fi = len(self.faces)
            self.faces.append(seq)
            self.f_mats.append(mi)
            self.f_uvs[fi] = [(0.5 + 0.5 * math.cos(2 * math.pi * k / segs),
                               0.5 + 0.5 * math.sin(2 * math.pi * k / segs)) for k in range(segs)]

    def cyl_axis(self, p0: tuple[float, float, float], p1: tuple[float, float, float],
                 r: float, mat_key: str, segs: int = 10, cap: bool = True, uv_cap_circle: bool = False,
                 cap_mat: str | None = None):
        v0, v1 = Vector(p0), Vector(p1)
        ax = v1 - v0
        if ax.length < 1e-5:
            return
        ax.normalize()
        ref = Vector((0.0, 0.0, 1.0)) if abs(ax.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        bx = ax.cross(ref).normalized()
        by = ax.cross(bx).normalized()
        kb = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            pt = v0 + (bx * math.cos(a) + by * math.sin(a)) * r
            self.verts.append(W(pt.x, pt.y, pt.z))
        kt = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            pt = v1 + (bx * math.cos(a) + by * math.sin(a)) * r
            self.verts.append(W(pt.x, pt.y, pt.z))
        mi = self._mi(mat_key)
        for i in range(segs):
            ni = (i + 1) % segs
            fi = len(self.faces)
            self.faces.append((kb + i, kb + ni, kt + ni, kt + i))
            self.f_mats.append(mi)
            self.f_uvs[fi] = [(i / segs, 0.0), ((i + 1) / segs, 0.0), ((i + 1) / segs, 1.0), (i / segs, 1.0)]
        if cap:
            cmi = self._mi(cap_mat or mat_key)
            for idx_list, flip in ((tuple(kb + i for i in range(segs - 1, -1, -1)), True),
                                   (tuple(kt + i for i in range(segs)), False)):
                fi = len(self.faces)
                self.faces.append(idx_list)
                self.f_mats.append(cmi)
                if uv_cap_circle:
                    # Map cap so +Z is up in UV space!
                    up_v = Vector((0.0, 0.0, 1.0))
                    rt_v = ax.cross(up_v)
                    if rt_v.length < 1e-4:
                        rt_v = bx
                    else:
                        rt_v.normalize()
                    up_p = rt_v.cross(ax).normalized()
                    if not flip:
                        rt_v = -rt_v
                    uvs = []
                    for k in range(segs):
                        ii = (segs - 1 - k) if flip else k
                        a = 2.0 * math.pi * ii / segs
                        off = bx * math.cos(a) + by * math.sin(a)
                        uvs.append((0.5 + 0.5 * off.dot(rt_v), 0.5 + 0.5 * off.dot(up_p)))
                    self.f_uvs[fi] = uvs
                else:
                    self.f_uvs[fi] = [(0.5 + 0.5 * math.cos(2 * math.pi * k / segs),
                                       0.5 + 0.5 * math.sin(2 * math.pi * k / segs)) for k in range(segs)]

    def add_wall_openings(self, axis: str, fixed: float, thick: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          mat_ext: str, mat_int: str | None = None, inner_face: str | None = None,
                          z_bands: list[tuple[float, float, str]] | None = None):
        """Exact non-overlapping rectangular wall grid cleanly carving openings & optional horizontal accent bands."""
        z_cuts = {z0, z1}
        s_cuts = {s0, s1}
        for oa, ob, oz0, oz1 in openings:
            s_cuts.update([max(s0, oa), min(s1, ob)])
            z_cuts.update([max(z0, oz0), min(z1, oz1)])
        if z_bands:
            for ba, bb, _ in z_bands:
                if z0 < ba < z1:
                    z_cuts.add(ba)
                if z0 < bb < z1:
                    z_cuts.add(bb)
        sc = sorted(s_cuts)
        zc = sorted(z_cuts)
        for i in range(len(sc) - 1):
            a, b = sc[i], sc[i + 1]
            if b - a < 1e-4:
                continue
            sm = 0.5 * (a + b)
            for j in range(len(zc) - 1):
                za, zb = zc[j], zc[j + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                if any(oa < sm < ob and oz0 < zm < oz1 for oa, ob, oz0, oz1 in openings):
                    continue
                mk = mat_ext
                if z_bands:
                    for ba, bb, bm in z_bands:
                        if ba <= zm <= bb:
                            mk = bm
                            break
                fm = {inner_face: mat_int} if (inner_face and mat_int) else None
                if axis == "V":
                    self.box(fixed, fixed + thick, a, b, za, zb, mk, face_mats=fm)
                else:
                    self.box(a, b, fixed, fixed + thick, za, zb, mk, face_mats=fm)

    def add_sign_panel(self, facing: str, wall_c: float, sc: float, zc: float, w: float, h: float,
                       mat_key: str, frame_mat: str | None = "steel_dark", bezel: float = 0.02, offset: float = 0.016):
        hw, hh = w * 0.5, h * 0.5
        if facing == "S":
            y_b, y_f = wall_c - offset, wall_c - offset - 0.014
            if frame_mat:
                self.box(sc - hw - bezel, sc + hw + bezel, y_f, y_b, zc - hh - bezel, zc + hh + bezel, frame_mat)
            self.quad((sc - hw, y_f - 0.004, zc - hh), (sc + hw, y_f - 0.004, zc - hh),
                      (sc + hw, y_f - 0.004, zc + hh), (sc - hw, y_f - 0.004, zc + hh), mat_key, uv01=True)
        elif facing == "N":
            y_b, y_f = wall_c + offset, wall_c + offset + 0.014
            if frame_mat:
                self.box(sc - hw - bezel, sc + hw + bezel, y_b, y_f, zc - hh - bezel, zc + hh + bezel, frame_mat)
            self.quad((sc + hw, y_f + 0.004, zc - hh), (sc - hw, y_f + 0.004, zc - hh),
                      (sc - hw, y_f + 0.004, zc + hh), (sc + hw, y_f + 0.004, zc + hh), mat_key, uv01=True)
        elif facing == "W":
            x_b, x_f = wall_c - offset, wall_c - offset - 0.014
            if frame_mat:
                self.box(x_f, x_b, sc - hw - bezel, sc + hw + bezel, zc - hh - bezel, zc + hh + bezel, frame_mat)
            self.quad((x_f - 0.004, sc + hw, zc - hh), (x_f - 0.004, sc - hw, zc - hh),
                      (x_f - 0.004, sc - hw, zc + hh), (x_f - 0.004, sc + hw, zc + hh), mat_key, uv01=True)
        else:  # "E"
            x_b, x_f = wall_c + offset, wall_c + offset + 0.014
            if frame_mat:
                self.box(x_b, x_f, sc - hw - bezel, sc + hw + bezel, zc - hh - bezel, zc + hh + bezel, frame_mat)
            self.quad((x_f + 0.004, sc - hw, zc - hh), (x_f + 0.004, sc + hw, zc - hh),
                      (x_f + 0.004, sc + hw, zc + hh), (x_f + 0.004, sc - hw, zc + hh), mat_key, uv01=True)

    def build_object(self, col: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts, [], self.faces)
        for m in self.mat_list:
            me.materials.append(m)
        uv_layer = me.uv_layers.new(name="UVMap")
        for fi, poly in enumerate(me.polygons):
            poly.material_index = self.f_mats[fi]
            uvs = self.f_uvs.get(fi)
            if uvs:
                for li, uv in zip(poly.loop_indices, uvs):
                    uv_layer.data[li].uv = uv
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        col.objects.link(obj)
        obj.parent = root
        return obj


def add_area_light(col, root, name: str, u: float, v: float, z: float, energy: float,
                   sx: float, sy: float, rgb=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.color = rgb
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    lo = bpy.data.objects.new(name, ld)
    lo.location = W(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_diffuse = True
    col.objects.link(lo)
    lo.parent = root
    return lo
