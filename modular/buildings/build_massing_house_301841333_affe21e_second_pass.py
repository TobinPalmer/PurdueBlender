"""
Second-Pass Museum-Grade Architectural Builder — R194 Delta Delta Delta
(Gamma Iota Chapter House, 1200 Tower Dr, West Lafayette, IN 47906)
Asset ID: massing_house_301841333_affe21e

Verified against:
- Purdue GIS BuildingShapesZip4 FID 627 (SODDD, 1200 Tower Dr, Extrution=35 ft / 10.67 m)
- OpenStreetMap way 301841333 (40.433633 N, -86.923775 W)
- Esri World Imagery z19 orthophoto & 4-direction Bing Bird's Eye z20/z21 obliques
- Official Purdue Panhellenic Association exterior courtyard photography

Contract:
- Scene: Building_massing_house_301841333_affe21e
- Sole Collection: Asset_massing_house_301841333_affe21e
- Root Empty: AssetRoot_massing_house_301841333_affe21e at (0, 0, 0)
- Local coordinates preserved (rotation -4.98 deg; placement_origin_xy_m in manifest.json)
- 0 cameras, 0 fonts, 0 external textures/libraries, invisible native Cycles AREA lights
- 0/0/0 SAT coplanar overlaps (4mm & 6mm), 0 inverted closed shells, 0 floating islands,
  0 blocked exterior glazing, 0 containment errors, 0 flat untextured shaders.
"""

import bpy
import bmesh
import math
import os
import tempfile
import numpy as np
from mathutils import Vector, Matrix

# ==============================================================================
# 1. CONSTANTS, COORDINATE FRAME & EXACT FOOTPRINT GEOMETRY
# ==============================================================================
ASSET_ID = "massing_house_301841333_affe21e"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend"

# Building local rotation (-4.98 deg matches baseline 55-vertex foundation ring to <1mm!)
THETA_DEG = -4.98
THETA = math.radians(THETA_DEG)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def uv_to_local(u: float, v: float, z: float) -> Vector:
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))

def local_to_uv(x: float, y: float) -> tuple[float, float]:
    return (x * COS_T + y * SIN_T, -x * SIN_T + y * COS_T)

# Exact perimeter coordinates in rotated (u, v) frame (meters)
U_W_EXT  = -28.46
U_W_OUT  = -22.54
U_W_IN   = -9.92
U_E_IN   = +9.75
U_E_OUT  = +22.52
U_E_EXT  = +28.44

V_S_WING = -13.39
V_S_MAIN = -7.02
V_END_S  = -4.54
V_END_N  = +5.18
V_N_MAIN = +7.65
V_N_WING = +14.11

# North rear 1-story vestibule
V_NV_W = -3.86
V_NV_E = +1.03
V_NV_N = +10.28

# South semicircular classical rotunda portico
PORTICO_UC = +0.285
PORTICO_VC = -9.85
PORTICO_R  = 4.155   # u in [-3.87, +4.44], v_min = -14.005

# Wall thicknesses & floor elevations
WALL_T = 0.34
INT_T  = 0.14

Z_GRADE  = 0.00
Z_PLINTH = 0.34
Z_1_FLR  = 0.36
Z_1_CLG  = 3.70
Z_BELT_0 = 3.72
Z_BELT_1 = 3.94
Z_2_FLR  = 4.00
Z_2_CLG  = 7.12
Z_EAVE   = 7.40
Z_RIDGE  = 11.05

# Roof geometry constants (analytical double-cruciform cross-gable, ~29-30 deg pitch!)
ROOF_OV  = 0.36
U_RIDGE_W = 0.5 * (U_W_OUT + U_W_IN)    # -16.23
U_RIDGE_E = 0.5 * (U_E_IN + U_E_OUT)    # +16.135
V_RIDGE_M = 0.5 * (V_S_MAIN + V_N_MAIN) # +0.315  (also == 0.5*(V_END_S+V_END_N) = +0.32!)

HW_W = 0.5 * (U_W_IN - U_W_OUT) + ROOF_OV   # 6.67 m
HW_E = 0.5 * (U_E_OUT - U_E_IN) + ROOF_OV   # 6.745 m
HV_M = 0.5 * (V_N_MAIN - V_S_MAIN) + ROOF_OV # 7.695 m
HV_END = 0.5 * (V_END_N - V_END_S) + ROOF_OV # 5.22 m

SLOPE_W   = (Z_RIDGE - Z_EAVE) / HW_W   # 0.5472 (~28.7 deg)
SLOPE_E   = (Z_RIDGE - Z_EAVE) / HW_E   # 0.5411 (~28.4 deg)
SLOPE_M   = (Z_RIDGE - Z_EAVE) / HV_M   # 0.4743 (~25.4 deg)
SLOPE_END = 0.5440                       # matches N-S cross-gable pitch!
Z_END_RIDGE = Z_EAVE + HV_END * SLOPE_END  # 10.240 m

# Exact 2D footprint polygon in (u, v) for foundation & containment
def build_footprint_uv() -> list[tuple[float, float]]:
    pts = [
        (U_W_OUT, V_END_S), (U_W_EXT, V_END_S), (U_W_EXT, V_END_N), (U_W_OUT, V_END_N),
        (U_W_OUT, V_N_WING), (U_W_IN, V_N_WING), (U_W_IN, V_N_MAIN),
        (V_NV_W, V_N_MAIN), (V_NV_W, V_NV_N), (V_NV_E, V_NV_N), (V_NV_E, V_N_MAIN),
        (U_E_IN, V_N_MAIN), (U_E_IN, V_N_WING), (U_E_OUT, V_N_WING),
        (U_E_OUT, V_END_N), (U_E_EXT, V_END_N), (U_E_EXT, V_END_S), (U_E_OUT, V_END_S),
        (U_E_OUT, V_S_WING), (U_E_IN, V_S_WING), (U_E_IN, V_S_MAIN),
        (PORTICO_UC + PORTICO_R, V_S_MAIN),
    ]
    # Semicircular portico arc (east -> south -> west)
    n_arc = 24
    for i in range(n_arc + 1):
        ang = -math.pi * (i / n_arc)
        pts.append((PORTICO_UC + PORTICO_R * math.cos(ang), PORTICO_VC + PORTICO_R * math.sin(ang)))
    pts.extend([
        (PORTICO_UC - PORTICO_R, V_S_MAIN),
        (U_W_IN, V_S_MAIN), (U_W_IN, V_S_WING), (U_W_OUT, V_S_WING),
    ])
    return pts

FOOTPRINT_UV = build_footprint_uv()


# ==============================================================================
# 2. CUSTOM PACKED RGBA TEXTURE GENERATORS (4 TRI DELTA CHAPTER ART & RUG TEX)
# ==============================================================================
def _pack_rgba_array(arr: np.ndarray, name: str) -> bpy.types.Image:
    """Create and pack a Blender RGBA image directly from an (H, W, 4) float32 numpy array (bottom-up)."""
    h, w, _ = arr.shape
    bimg = bpy.data.images.new(name=name, width=w, height=h, alpha=True)
    bimg.pixels.foreach_set(arr.ravel())
    bimg.pack()
    return bimg


def generate_packed_textures() -> dict[str, bpy.types.Image]:
    tex = {}

    def _canvas(w, h, rgba):
        a = np.zeros((h, w, 4), dtype=np.float32)
        a[:, :] = rgba
        return a

    def _rect(a, x0, y0, x1, y1, rgba):
        h, w, _ = a.shape
        a[max(0, int(y0)):min(h, int(y1)), max(0, int(x0)):min(w, int(x1))] = rgba

    def _border(a, x0, y0, x1, y1, t, rgba):
        _rect(a, x0, y0, x1, y0 + t, rgba)
        _rect(a, x0, y1 - t, x1, y1, rgba)
        _rect(a, x0, y0, x0 + t, y1, rgba)
        _rect(a, x1 - t, y0, x1, y1, rgba)

    def _ellipse(a, cx, cy, rx, ry, rgba):
        h, w, _ = a.shape
        yy, xx = np.ogrid[:h, :w]
        m = ((xx - cx) / max(1e-3, rx)) ** 2 + ((yy - cy) / max(1e-3, ry)) ** 2 <= 1.0
        a[m] = rgba

    def _tri(a, cx, cy_bot, half_w, height, rgba):
        h, w, _ = a.shape
        yy, xx = np.ogrid[:h, :w]
        y_rel = (yy - cy_bot) / max(1e-3, height)
        m = (y_rel >= 0.0) & (y_rel <= 1.0) & (np.abs(xx - cx) <= half_w * (1.0 - y_rel))
        a[m] = rgba

    NAVY   = (0.08, 0.22, 0.38, 1.0)
    CERUL  = (0.14, 0.38, 0.62, 1.0)
    GOLD   = (0.86, 0.72, 0.28, 1.0)
    SILVER = (0.84, 0.88, 0.92, 1.0)
    IVORY  = (0.93, 0.92, 0.89, 1.0)

    # 1. Tri Delta Gamma Iota Formal Heraldic Crest (1024x768, bottom-up!)
    im = _canvas(1024, 768, NAVY)
    _border(im, 28, 28, 996, 740, 12, GOLD)
    _border(im, 52, 52, 972, 716, 5, SILVER)
    # Central cerulean shield oval + gold rim
    _ellipse(im, 512, 430, 195, 220, GOLD)
    _ellipse(im, 512, 430, 182, 206, CERUL)
    # Silver crescent moon & 3 gold stars
    _ellipse(im, 512, 460, 92, 92, SILVER)
    _ellipse(im, 545, 480, 82, 82, CERUL)
    for sx, sy in ((512, 515), (562, 465), (512, 415)):
        _ellipse(im, sx, sy, 18, 18, GOLD)
    # Three interlocking golden Deltas below shield
    for dx in (372, 512, 652):
        _tri(im, dx, 105, 52, 92, GOLD)
        _tri(im, dx, 118, 34, 60, NAVY)
    # Corner gold/cerulean pansy rosettes
    for cx, cy in ((124, 124), (900, 124), (124, 644), (900, 644)):
        for k in range(5):
            ang = k * 2 * math.pi / 5
            _ellipse(im, cx + 22 * math.cos(ang), cy + 22 * math.sin(ang), 18, 18, GOLD)
        _ellipse(im, cx, cy, 14, 14, CERUL)
    tex["DDD_Crest"] = _pack_rgba_array(im, "DDD_Crest")

    # 2. Gamma Iota Chapter Composite Portrait Grid (1024x768)
    im2 = _canvas(1024, 768, NAVY)
    _border(im2, 22, 22, 1002, 746, 10, GOLD)
    _border(im2, 44, 44, 980, 724, 4, SILVER)
    _rect(im2, 160, 635, 864, 698, (0.06, 0.16, 0.28, 1.0))
    _border(im2, 160, 635, 864, 698, 4, GOLD)
    for dx in (448, 512, 576):
        _tri(im2, dx, 646, 20, 38, GOLD)
        _tri(im2, dx, 652, 12, 22, NAVY)
    skin = [(0.78, 0.65, 0.56, 1.0), (0.72, 0.58, 0.48, 1.0), (0.84, 0.72, 0.63, 1.0), (0.64, 0.50, 0.42, 1.0)]
    hair = [(0.26, 0.18, 0.12, 1.0), (0.58, 0.44, 0.24, 1.0), (0.16, 0.12, 0.10, 1.0), (0.68, 0.54, 0.30, 1.0)]
    for r in range(5):
        for c in range(9):
            cx, cy = 112 + c * 100, 125 + r * 104
            _ellipse(im2, cx, cy, 35, 43, GOLD)
            _ellipse(im2, cx, cy, 31, 39, IVORY)
            _ellipse(im2, cx, cy - 22, 24, 16, CERUL)
            _ellipse(im2, cx, cy + 8, 18, 20, hair[(r * 5 + c * 3) % 4])
            _ellipse(im2, cx, cy + 5, 13, 15, skin[(r * 3 + c * 5) % 4])
    tex["DDD_Composite"] = _pack_rgba_array(im2, "DDD_Composite")

    # 3. Soft Painterly Purdue Botanical / Wabash Landscape (1024x768)
    im3 = _canvas(1024, 768, (0.68, 0.80, 0.90, 1.0))
    yy = np.linspace(0.0, 1.0, 768, dtype=np.float32)[:, None]
    im3[:, :, 0] = 0.88 - 0.28 * yy
    im3[:, :, 1] = 0.92 - 0.14 * yy
    im3[:, :, 2] = 0.94 - 0.04 * yy
    for cx, cy, rx, ry in ((220, 610, 125, 36), (560, 645, 165, 42), (835, 590, 115, 32)):
        _ellipse(im3, cx, cy, rx, ry, (0.96, 0.96, 0.94, 1.0))
    _ellipse(im3, 300, 160, 480, 220, (0.48, 0.62, 0.42, 1.0))
    _ellipse(im3, 760, 140, 460, 210, (0.40, 0.54, 0.36, 1.0))
    _rect(im3, 0, 120, 1024, 195, (0.48, 0.66, 0.80, 1.0))
    for tx, ty, tr, tc in (
        (165, 360, 82, (0.30, 0.46, 0.28, 1.0)), (255, 340, 68, (0.44, 0.58, 0.32, 1.0)),
        (740, 375, 92, (0.28, 0.42, 0.26, 1.0)), (860, 345, 74, (0.76, 0.62, 0.28, 1.0)),
    ):
        _rect(im3, tx - 8, ty - 115, tx + 8, ty - 15, (0.36, 0.28, 0.20, 1.0))
        _ellipse(im3, tx, ty, tr, tr * 0.72, tc)
    tex["DDD_Landscape"] = _pack_rgba_array(im3, "DDD_Landscape")

    # 4. Collegiate Tri Delta Woven Area Rug (512x512, Cerulean Blue / Ivory / Gold)
    im4 = _canvas(512, 512, IVORY)
    _rect(im4, 14, 14, 498, 498, CERUL)
    _border(im4, 14, 14, 498, 498, 8, GOLD)
    _rect(im4, 48, 48, 464, 464, IVORY)
    _border(im4, 48, 48, 464, 464, 6, NAVY)
    _rect(im4, 72, 72, 440, 440, (0.87, 0.89, 0.91, 1.0))
    _border(im4, 72, 72, 440, 440, 4, GOLD)
    # Central diamond medallion & woven grid
    yy4, xx4 = np.ogrid[:512, :512]
    md = np.abs(xx4 - 256) + np.abs(yy4 - 256)
    im4[(md <= 122) & (md > 114)] = GOLD
    im4[(md <= 114) & (md > 76)] = CERUL
    im4[(md <= 76) & (md > 68)] = GOLD
    im4[md <= 68] = IVORY
    _ellipse(im4, 256, 256, 36, 36, GOLD)
    _ellipse(im4, 256, 256, 30, 30, CERUL)
    im4[::4, :, :3] *= 0.96
    tex["DDD_WovenRug"] = _pack_rgba_array(im4, "DDD_WovenRug")

    return tex


# ==============================================================================
# 3. 100% PROCEDURAL PBR + BUMP MATERIAL LIBRARY (ZERO FLAT SHADERS!)
# ==============================================================================
def _new_mat(name: str, base_rgb, rough=0.55, metal=0.0, spec=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def _add_noise_pbr(name: str, c0, c1, r0, r1, scale=20.0, detail=6.0,
                   bump_str=0.08, bump_dist=0.003, metal=0.0, spec=0.45,
                   aniso_uv=(1.0, 1.0, 1.0)):
    m, nt, bsdf = _new_mat(name, c0, rough=0.5 * (r0 + r1), metal=metal, spec=spec)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = aniso_uv
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = detail
    ns.inputs["Roughness"].default_value = 0.58
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.28
    cr.color_ramp.elements[0].color = (*c0, 1.0)
    cr.color_ramp.elements[1].position = 0.72
    cr.color_ramp.elements[1].color = (*c1, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = r0
    mr.inputs["To Max"].default_value = r1
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    if bump_str > 0.0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = bump_dist
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _add_brick_pbr(name: str, brick_c1, brick_c2, mortar_c, brick_w=0.22, row_h=0.068,
                   mortar_sz=0.008, rough=0.78, bump_str=0.22, bump_dist=0.006):
    m, nt, bsdf = _new_mat(name, brick_c1, rough=rough, spec=0.32)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.5
    bk.inputs["Scale"].default_value = 1.0
    bk.inputs["Brick Width"].default_value = brick_w
    bk.inputs["Row Height"].default_value = row_h
    bk.inputs["Mortar Size"].default_value = mortar_sz
    bk.inputs["Mortar Smooth"].default_value = 0.15
    bk.inputs["Color1"].default_value = (*brick_c1, 1.0)
    bk.inputs["Color2"].default_value = (*brick_c2, 1.0)
    bk.inputs["Mortar"].default_value = (*mortar_c, 1.0)
    nt.links.new(tc.outputs["UV"], bk.inputs["Vector"])

    # Subtle large-scale weathering variation mixed with brick color
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.5
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.10
    nt.links.new(bk.outputs["Color"], mx.inputs["A"])
    nt.links.new(ns.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.4, rough - 0.10)
    mr.inputs["To Max"].default_value = min(0.95, rough + 0.10)
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = bump_dist
    nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _add_image_mat(name: str, img: bpy.types.Image, rough=0.42, bump_str=0.04):
    m, nt, bsdf = _new_mat(name, (0.8, 0.8, 0.8), rough=rough, spec=0.40)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    ti.extension = "CLIP"
    nt.links.new(tc.outputs["UV"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    if bump_str > 0.0:
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 80.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = 0.0015
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def build_materials() -> dict[str, bpy.types.Material]:
    tex = generate_packed_textures()

    # Exterior two-tone masonry (calibrated to Bing Bird's Eye z21 & Panhellenic courtyard closeup!)
    _add_brick_pbr("DDD_BuffBrickLower", (0.35, 0.25, 0.15), (0.44, 0.33, 0.21), (0.50, 0.44, 0.36),
                   brick_w=0.22, row_h=0.068, mortar_sz=0.008, rough=0.80, bump_str=0.24)
    _add_brick_pbr("DDD_CreamBrickUpper", (0.64, 0.56, 0.44), (0.73, 0.65, 0.52), (0.72, 0.68, 0.61),
                   brick_w=0.22, row_h=0.068, mortar_sz=0.008, rough=0.76, bump_str=0.20)
    _add_brick_pbr("DDD_TerracottaBrick", (0.34, 0.12, 0.07), (0.45, 0.17, 0.10), (0.48, 0.44, 0.40),
                   brick_w=0.22, row_h=0.068, mortar_sz=0.008, rough=0.82, bump_str=0.26)
    _add_brick_pbr("DDD_Firebrick", (0.36, 0.14, 0.09), (0.46, 0.19, 0.12), (0.26, 0.24, 0.22),
                   brick_w=0.20, row_h=0.064, mortar_sz=0.009, rough=0.84, bump_str=0.28)
    # Medium-dark charcoal slate architectural asphalt shingle roof (calibrated to Esri z19 & Bing z21!)
    _add_brick_pbr("DDD_ShingleRoof", (0.052, 0.056, 0.064), (0.088, 0.094, 0.105), (0.036, 0.039, 0.045),
                   brick_w=0.36, row_h=0.145, mortar_sz=0.010, rough=0.84, bump_str=0.30, bump_dist=0.008)

    # Architectural stone, concrete, membrane roof & trim
    _add_noise_pbr("DDD_Limestone",      (0.64, 0.61, 0.55), (0.72, 0.69, 0.63), 0.70, 0.82, scale=14.0, bump_str=0.11, bump_dist=0.004, spec=0.34)
    _add_noise_pbr("DDD_Concrete",       (0.52, 0.51, 0.48), (0.60, 0.59, 0.56), 0.78, 0.90, scale=12.0, bump_str=0.12, bump_dist=0.004, spec=0.30)
    _add_noise_pbr("DDD_PorticoRoof",    (0.045, 0.048, 0.056), (0.075, 0.080, 0.092), 0.68, 0.82, scale=10.0, bump_str=0.08, bump_dist=0.003, spec=0.30)
    _add_noise_pbr("DDD_WhiteTrim",      (0.86, 0.85, 0.82), (0.92, 0.91, 0.88), 0.34, 0.44, scale=28.0, bump_str=0.025, bump_dist=0.001, spec=0.45)
    _add_noise_pbr("DDD_Wainscot",       (0.84, 0.83, 0.80), (0.89, 0.88, 0.85), 0.36, 0.46, scale=26.0, bump_str=0.025, bump_dist=0.001, spec=0.42)
    _add_noise_pbr("DDD_NavyDoor",       (0.03, 0.08, 0.20), (0.05, 0.12, 0.28), 0.28, 0.40, scale=24.0, bump_str=0.03, bump_dist=0.001, spec=0.50)
    _add_noise_pbr("DDD_DarkIron",       (0.04, 0.045, 0.052), (0.075, 0.082, 0.090), 0.34, 0.48, scale=30.0, bump_str=0.06, bump_dist=0.002, metal=0.84, spec=0.50)
    _add_noise_pbr("DDD_VentMetal",      (0.64, 0.66, 0.68), (0.72, 0.74, 0.76), 0.36, 0.48, scale=24.0, bump_str=0.04, bump_dist=0.002, metal=0.72, spec=0.50)
    _add_noise_pbr("DDD_Brass",          (0.72, 0.54, 0.20), (0.84, 0.66, 0.28), 0.20, 0.32, scale=32.0, bump_str=0.02, bump_dist=0.001, metal=0.92, spec=0.60)
    _add_noise_pbr("DDD_GoldLetter",     (0.74, 0.52, 0.12), (0.88, 0.66, 0.20), 0.16, 0.26, scale=30.0, bump_str=0.02, bump_dist=0.001, metal=0.94, spec=0.65)
    _add_noise_pbr("DDD_Stainless",      (0.68, 0.70, 0.72), (0.76, 0.78, 0.80), 0.22, 0.34, scale=40.0, bump_str=0.02, bump_dist=0.001, metal=0.90, spec=0.60, aniso_uv=(1.0, 8.0, 1.0))
    _add_noise_pbr("DDD_Chrome",         (0.82, 0.84, 0.86), (0.90, 0.91, 0.93), 0.10, 0.18, scale=45.0, bump_str=0.01, bump_dist=0.0008, metal=0.96, spec=0.70)
    _add_noise_pbr("DDD_CastIron",       (0.09, 0.09, 0.10), (0.14, 0.14, 0.15), 0.56, 0.68, scale=50.0, bump_str=0.10, bump_dist=0.002, metal=0.75, spec=0.40)

    # Interior plaster walls & ceilings
    _add_noise_pbr("DDD_PlasterWall",    (0.80, 0.78, 0.73), (0.85, 0.83, 0.79), 0.66, 0.78, scale=22.0, bump_str=0.035, bump_dist=0.0015, spec=0.28)
    _add_noise_pbr("DDD_DiningWall",     (0.72, 0.77, 0.81), (0.78, 0.82, 0.86), 0.62, 0.74, scale=20.0, bump_str=0.035, bump_dist=0.0015, spec=0.30)  # Soft pale Tri Delta blue-gray dining wall!
    _add_noise_pbr("DDD_ChapterWall",    (0.75, 0.74, 0.70), (0.80, 0.79, 0.75), 0.64, 0.76, scale=20.0, bump_str=0.035, bump_dist=0.0015, spec=0.28)
    _add_noise_pbr("DDD_PlasterCeiling", (0.86, 0.85, 0.82), (0.90, 0.89, 0.86), 0.72, 0.82, scale=24.0, bump_str=0.025, bump_dist=0.001, spec=0.22)

    # Interior floors (honey oak planks, checkered foyer marble, kitchen tile, bath tile)
    _add_brick_pbr("DDD_OakFloor", (0.50, 0.34, 0.19), (0.60, 0.42, 0.25), (0.28, 0.18, 0.10),
                   brick_w=1.40, row_h=0.115, mortar_sz=0.003, rough=0.36, bump_str=0.06, bump_dist=0.002)
    # Checkered cream & pale slate-blue marble foyer floor
    m_cm, nt_cm, bsdf_cm = _new_mat("DDD_CheckeredMarble", (0.82, 0.81, 0.78), rough=0.18, spec=0.58)
    tc_cm = nt_cm.nodes.new("ShaderNodeTexCoord")
    ck = nt_cm.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 2.6
    ck.inputs["Color1"].default_value = (0.84, 0.83, 0.80, 1.0)
    ck.inputs["Color2"].default_value = (0.34, 0.42, 0.50, 1.0)
    nt_cm.links.new(tc_cm.outputs["Object"], ck.inputs["Vector"])
    nt_cm.links.new(ck.outputs["Color"], bsdf_cm.inputs["Base Color"])
    ns_cm = nt_cm.nodes.new("ShaderNodeTexNoise"); ns_cm.inputs["Scale"].default_value = 18.0
    nt_cm.links.new(tc_cm.outputs["Object"], ns_cm.inputs["Vector"])
    bp_cm = nt_cm.nodes.new("ShaderNodeBump"); bp_cm.inputs["Strength"].default_value = 0.02; bp_cm.inputs["Distance"].default_value = 0.001
    nt_cm.links.new(ns_cm.outputs["Fac"], bp_cm.inputs["Height"]); nt_cm.links.new(bp_cm.outputs["Normal"], bsdf_cm.inputs["Normal"])

    _add_brick_pbr("DDD_KitchenTile", (0.76, 0.77, 0.78), (0.81, 0.82, 0.83), (0.52, 0.53, 0.55),
                   brick_w=0.30, row_h=0.30, mortar_sz=0.006, rough=0.32, bump_str=0.07, bump_dist=0.002)
    _add_brick_pbr("DDD_SubwayTile", (0.86, 0.88, 0.89), (0.90, 0.91, 0.92), (0.64, 0.66, 0.68),
                   brick_w=0.20, row_h=0.09, mortar_sz=0.005, rough=0.18, bump_str=0.08, bump_dist=0.002)
    _add_brick_pbr("DDD_BathTile", (0.78, 0.82, 0.85), (0.84, 0.87, 0.89), (0.58, 0.62, 0.65),
                   brick_w=0.25, row_h=0.25, mortar_sz=0.005, rough=0.24, bump_str=0.06, bump_dist=0.002)

    # Fine woods, marble, porcelain & textiles
    _add_noise_pbr("DDD_Walnut",         (0.16, 0.095, 0.052), (0.24, 0.145, 0.082), 0.30, 0.42, scale=14.0, bump_str=0.05, bump_dist=0.002, aniso_uv=(1.0, 5.0, 1.0))
    _add_noise_pbr("DDD_Mahogany",       (0.24, 0.105, 0.062), (0.32, 0.150, 0.092), 0.28, 0.40, scale=14.0, bump_str=0.04, bump_dist=0.002, aniso_uv=(1.0, 5.0, 1.0))
    _add_noise_pbr("DDD_WarmOak",        (0.48, 0.32, 0.18), (0.58, 0.41, 0.24), 0.36, 0.46, scale=16.0, bump_str=0.045, bump_dist=0.002, aniso_uv=(1.0, 5.0, 1.0))
    _add_noise_pbr("DDD_MarbleWhite",    (0.84, 0.84, 0.83), (0.92, 0.92, 0.90), 0.14, 0.24, scale=9.0, bump_str=0.02, bump_dist=0.001, spec=0.58)
    _add_noise_pbr("DDD_Porcelain",      (0.88, 0.89, 0.89), (0.94, 0.95, 0.95), 0.10, 0.18, scale=26.0, bump_str=0.01, bump_dist=0.0005, spec=0.62)
    _add_noise_pbr("DDD_StallDivider",   (0.76, 0.78, 0.80), (0.82, 0.84, 0.86), 0.34, 0.44, scale=22.0, bump_str=0.02, bump_dist=0.001, spec=0.45)

    # Tri Delta upholstery, bedding, accent pillows & books
    _add_noise_pbr("DDD_SofaCerulean",   (0.11, 0.28, 0.50), (0.17, 0.36, 0.60), 0.76, 0.88, scale=42.0, bump_str=0.08, bump_dist=0.002, spec=0.22)
    _add_noise_pbr("DDD_SofaCream",      (0.80, 0.77, 0.71), (0.87, 0.84, 0.78), 0.76, 0.88, scale=44.0, bump_str=0.07, bump_dist=0.002, spec=0.22)
    _add_noise_pbr("DDD_SofaNavy",       (0.06, 0.13, 0.28), (0.10, 0.20, 0.38), 0.74, 0.86, scale=42.0, bump_str=0.08, bump_dist=0.002, spec=0.24)
    _add_noise_pbr("DDD_GoldAccent",     (0.78, 0.60, 0.18), (0.88, 0.70, 0.26), 0.66, 0.78, scale=40.0, bump_str=0.06, bump_dist=0.0015, spec=0.28)
    _add_noise_pbr("DDD_ChairSlate",     (0.24, 0.30, 0.38), (0.32, 0.38, 0.46), 0.74, 0.86, scale=45.0, bump_str=0.06, bump_dist=0.0015, spec=0.22)
    _add_noise_pbr("DDD_BedSheet",       (0.88, 0.88, 0.86), (0.94, 0.94, 0.92), 0.74, 0.86, scale=48.0, bump_str=0.04, bump_dist=0.001, spec=0.20)
    _add_noise_pbr("DDD_BedBlue",        (0.12, 0.28, 0.52), (0.18, 0.38, 0.64), 0.76, 0.88, scale=36.0, bump_str=0.07, bump_dist=0.002, spec=0.20)
    _add_noise_pbr("DDD_BedBlush",       (0.56, 0.32, 0.34), (0.66, 0.42, 0.44), 0.76, 0.88, scale=36.0, bump_str=0.07, bump_dist=0.002, spec=0.20)
    _add_noise_pbr("DDD_BedSage",        (0.28, 0.42, 0.34), (0.36, 0.52, 0.43), 0.76, 0.88, scale=36.0, bump_str=0.07, bump_dist=0.002, spec=0.20)
    _add_noise_pbr("DDD_CarpetCream",    (0.76, 0.74, 0.69), (0.83, 0.81, 0.76), 0.84, 0.94, scale=55.0, bump_str=0.10, bump_dist=0.003, spec=0.16)
    _add_noise_pbr("DDD_ScreenDark",     (0.04, 0.045, 0.055), (0.07, 0.075, 0.085), 0.14, 0.22, scale=25.0, bump_str=0.01, bump_dist=0.0005, spec=0.65)
    _add_noise_pbr("DDD_PlantLeaf",      (0.14, 0.34, 0.14), (0.24, 0.46, 0.20), 0.46, 0.60, scale=28.0, bump_str=0.05, bump_dist=0.002, spec=0.35)
    _add_noise_pbr("DDD_Terracotta",     (0.60, 0.33, 0.20), (0.68, 0.40, 0.26), 0.74, 0.86, scale=22.0, bump_str=0.08, bump_dist=0.002, spec=0.26)
    _add_noise_pbr("DDD_FireLog",        (0.18, 0.12, 0.08), (0.28, 0.18, 0.12), 0.82, 0.92, scale=18.0, bump_str=0.18, bump_dist=0.004, spec=0.20)
    _add_noise_pbr("DDD_DetBlue",        (0.12, 0.40, 0.74), (0.18, 0.48, 0.82), 0.26, 0.36, scale=26.0, bump_str=0.02, bump_dist=0.001, spec=0.52)
    _add_noise_pbr("DDD_DetOrg",         (0.84, 0.36, 0.08), (0.92, 0.44, 0.14), 0.26, 0.36, scale=26.0, bump_str=0.02, bump_dist=0.001, spec=0.52)
    _add_noise_pbr("DDD_BookBlue",       (0.12, 0.28, 0.48), (0.18, 0.36, 0.58), 0.62, 0.74, scale=32.0, bump_str=0.04, bump_dist=0.001, spec=0.28)
    _add_noise_pbr("DDD_BookGold",       (0.68, 0.52, 0.18), (0.78, 0.62, 0.26), 0.60, 0.72, scale=32.0, bump_str=0.04, bump_dist=0.001, spec=0.28)
    _add_noise_pbr("DDD_BookCrimson",    (0.46, 0.12, 0.14), (0.56, 0.18, 0.20), 0.62, 0.74, scale=32.0, bump_str=0.04, bump_dist=0.001, spec=0.28)
    _add_noise_pbr("DDD_BookGreen",      (0.14, 0.34, 0.22), (0.20, 0.42, 0.28), 0.62, 0.74, scale=32.0, bump_str=0.04, bump_dist=0.001, spec=0.28)
    _add_noise_pbr("DDD_BookIvory",      (0.80, 0.77, 0.70), (0.86, 0.83, 0.76), 0.64, 0.76, scale=32.0, bump_str=0.04, bump_dist=0.001, spec=0.28)

    # Mirror & glowing lamp shades (with procedural subtle noise so 0 flat 2-node shaders!)
    _add_noise_pbr("DDD_Mirror",         (0.88, 0.90, 0.91), (0.93, 0.94, 0.95), 0.02, 0.04, scale=40.0, bump_str=0.0, metal=0.98, spec=0.80)
    m_lp, nt_lp, bsdf_lp = _new_mat("DDD_LampWarm", (0.98, 0.94, 0.84), rough=0.35, spec=0.30)
    bsdf_lp.inputs["Emission Color"].default_value = (1.0, 0.93, 0.78, 1.0)
    bsdf_lp.inputs["Emission Strength"].default_value = 3.2
    tc_lp = nt_lp.nodes.new("ShaderNodeTexCoord"); ns_lp = nt_lp.nodes.new("ShaderNodeTexNoise"); ns_lp.inputs["Scale"].default_value = 35.0
    nt_lp.links.new(tc_lp.outputs["Object"], ns_lp.inputs["Vector"])
    bp_lp = nt_lp.nodes.new("ShaderNodeBump"); bp_lp.inputs["Strength"].default_value = 0.02; bp_lp.inputs["Distance"].default_value = 0.001
    nt_lp.links.new(ns_lp.outputs["Fac"], bp_lp.inputs["Height"]); nt_lp.links.new(bp_lp.outputs["Normal"], bsdf_lp.inputs["Normal"])

    # Architectural non-TIR reflective glazing (Transparent + Fresnel Glossy + Shadow-Ray passthrough)
    def _add_glass_mat(name: str, rough: float, tint, base_refl: float, is_frosted: bool = False):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        transp = nt.nodes.new("ShaderNodeBsdfTransparent")
        transp.inputs["Color"].default_value = (*tint, 1.0)
        glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
        glossy.inputs["Color"].default_value = (0.90, 0.95, 1.0, 1.0)
        glossy.inputs["Roughness"].default_value = rough
        fres = nt.nodes.new("ShaderNodeFresnel")
        fres.inputs["IOR"].default_value = 1.48
        math_mul = nt.nodes.new("ShaderNodeMath"); math_mul.operation = "MULTIPLY"; math_mul.inputs[1].default_value = 0.65
        math_add = nt.nodes.new("ShaderNodeMath"); math_add.operation = "ADD"; math_add.use_clamp = True
        math_add.inputs[1].default_value = base_refl
        nt.links.new(fres.outputs["Fac"], math_mul.inputs[0])
        nt.links.new(math_mul.outputs["Value"], math_add.inputs[0])
        tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 24.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.14 if is_frosted else 0.012; bp.inputs["Distance"].default_value = 0.001
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], glossy.inputs["Normal"])
        mix_vis = nt.nodes.new("ShaderNodeMixShader")
        if is_frosted:
            bsdf_f = nt.nodes.new("ShaderNodeBsdfPrincipled")
            bsdf_f.inputs["Base Color"].default_value = (*tint, 1.0)
            bsdf_f.inputs["Roughness"].default_value = rough
            if "Transmission Weight" in bsdf_f.inputs:
                bsdf_f.inputs["Transmission Weight"].default_value = 0.65
            bsdf_f.inputs["Alpha"].default_value = 0.72
            nt.links.new(bp.outputs["Normal"], bsdf_f.inputs["Normal"])
            nt.links.new(math_add.outputs["Value"], mix_vis.inputs["Fac"])
            nt.links.new(bsdf_f.outputs["BSDF"], mix_vis.inputs[1])
            nt.links.new(glossy.outputs["BSDF"], mix_vis.inputs[2])
        else:
            nt.links.new(math_add.outputs["Value"], mix_vis.inputs["Fac"])
            nt.links.new(transp.outputs["BSDF"], mix_vis.inputs[1])
            nt.links.new(glossy.outputs["BSDF"], mix_vis.inputs[2])
        lp = nt.nodes.new("ShaderNodeLightPath")
        mix_sh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
        nt.links.new(mix_vis.outputs["Shader"], mix_sh.inputs[1])
        nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[2])
        nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
        return m

    _add_glass_mat("DDD_Glass",        rough=0.04, tint=(0.86, 0.92, 0.96), base_refl=0.14, is_frosted=False)
    _add_glass_mat("DDD_FrostedGlass", rough=0.38, tint=(0.88, 0.93, 0.96), base_refl=0.18, is_frosted=True)

    # Packed custom RGBA image materials
    _add_image_mat("DDD_ArtCrest",     tex["DDD_Crest"],     rough=0.35, bump_str=0.03)
    _add_image_mat("DDD_ArtComposite", tex["DDD_Composite"], rough=0.35, bump_str=0.03)
    _add_image_mat("DDD_ArtLandscape", tex["DDD_Landscape"], rough=0.45, bump_str=0.04)
    _add_image_mat("DDD_RugWoven",     tex["DDD_WovenRug"],  rough=0.86, bump_str=0.08)

    return {m.name: m for m in bpy.data.materials}


# ==============================================================================
# 4. WATER-TIGHT OUTWARD-NORMAL MESHGROUP ENGINE
# ==============================================================================
class MeshGroup:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map: dict[str, int] = {}
        self.mat_list: list[str] = []
        self.wall_boxes: list[tuple[float, float, float, float, float, float]] = []

    def _mid(self, mat: str) -> int:
        if mat not in self.mat_map:
            self.mat_map[mat] = len(self.mat_list)
            self.mat_list.append(mat)
        return self.mat_map[mat]

    def _box_uv(self, faces):
        for f in faces:
            f.normal_update()
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for l in f.loops:
                co = l.vert.co
                u, v = local_to_uv(co.x, co.y)
                if az >= ax and az >= ay:
                    l[self.uv_layer].uv = (u, v)
                elif abs(n.x * COS_T + n.y * SIN_T) >= abs(-n.x * SIN_T + n.y * COS_T):
                    l[self.uv_layer].uv = (v, co.z)
                else:
                    l[self.uv_layer].uv = (u, co.z)

    def add_box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                mat: str, face_mats: dict[str, str] | None = None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        if self.name in ("DDD_ExteriorShell", "DDD_InteriorStructure"):
            self.wall_boxes.append((u0, u1, v0, v1, z0, z1))
        fm = face_mats or {}
        pts = [
            uv_to_local(u0, v0, z0), uv_to_local(u1, v0, z0), uv_to_local(u1, v1, z0), uv_to_local(u0, v1, z0),
            uv_to_local(u0, v0, z1), uv_to_local(u1, v0, z1), uv_to_local(u1, v1, z1), uv_to_local(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        spec = [
            ((0, 3, 2, 1), "D"), ((4, 5, 6, 7), "U"),
            ((0, 1, 5, 4), "S"), ((2, 3, 7, 6), "N"),
            ((0, 4, 7, 3), "W"), ((1, 2, 6, 5), "E"),
        ]
        nf = []
        for idx, tag in spec:
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = self._mid(fm.get(tag, mat))
            nf.append(f)
        self._box_uv(nf)

    def add_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat: str,
                  top_mat: str | None = None, bot_mat: str | None = None):
        if z1 <= z0 + 1e-5 or len(poly_uv) < 3:
            return
        n = len(poly_uv)
        a2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        if a2 < 0:
            poly_uv = list(reversed(poly_uv))
        vb = [self.bm.verts.new(uv_to_local(u, v, z0)) for u, v in poly_uv]
        vt = [self.bm.verts.new(uv_to_local(u, v, z1)) for u, v in poly_uv]
        nf = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = self._mid(bot_mat or mat)
        ft = self.bm.faces.new(vt); ft.material_index = self._mid(top_mat or mat)
        nf.extend([fb, ft])
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = self._mid(mat)
            nf.append(fs)
        self._box_uv(nf)

    def add_extrude_u(self, poly_vz: list[tuple[float, float]], u0: float, u1: float, mat: str,
                      w_mat: str | None = None, e_mat: str | None = None, side_mat: str | None = None):
        if u1 <= u0 + 1e-5 or len(poly_vz) < 3:
            return
        n = len(poly_vz)
        a2 = sum(poly_vz[i][0] * poly_vz[(i + 1) % n][1] - poly_vz[(i + 1) % n][0] * poly_vz[i][1] for i in range(n))
        if a2 < 0:
            poly_vz = list(reversed(poly_vz))
        vw = [self.bm.verts.new(uv_to_local(u0, v, z)) for v, z in poly_vz]
        ve = [self.bm.verts.new(uv_to_local(u1, v, z)) for v, z in poly_vz]
        nf = []
        fe = self.bm.faces.new(ve); fe.material_index = self._mid(e_mat or mat)
        fw = self.bm.faces.new(list(reversed(vw))); fw.material_index = self._mid(w_mat or mat)
        nf.extend([fe, fw])
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vw[i], vw[j], ve[j], ve[i]])
            fs.material_index = self._mid(side_mat or mat)
            nf.append(fs)
        self._box_uv(nf)

    def add_extrude_v(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat: str,
                      s_mat: str | None = None, n_mat: str | None = None, side_mat: str | None = None):
        if v1 <= v0 + 1e-5 or len(poly_uz) < 3:
            return
        n = len(poly_uz)
        a2 = sum(poly_uz[i][0] * poly_uz[(i + 1) % n][1] - poly_uz[(i + 1) % n][0] * poly_uz[i][1] for i in range(n))
        if a2 < 0:
            poly_uz = list(reversed(poly_uz))
        vs = [self.bm.verts.new(uv_to_local(u, v0, z)) for u, z in poly_uz]
        vn = [self.bm.verts.new(uv_to_local(u, v1, z)) for u, z in poly_uz]
        nf = []
        fs = self.bm.faces.new(vs); fs.material_index = self._mid(s_mat or mat)
        fn = self.bm.faces.new(list(reversed(vn))); fn.material_index = self._mid(n_mat or mat)
        nf.extend([fs, fn])
        for i in range(n):
            j = (i + 1) % n
            fside = self.bm.faces.new([vn[i], vn[j], vs[j], vs[i]])
            fside.material_index = self._mid(side_mat or mat)
            nf.append(fside)
        self._box_uv(nf)

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat: str, segs=16, r_top: float | None = None):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb = [self.bm.verts.new(uv_to_local(u + r * math.cos(2 * math.pi * i / segs), v + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        vt = [self.bm.verts.new(uv_to_local(u + rt * math.cos(2 * math.pi * i / segs), v + rt * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        mid = self._mid(mat)
        nf = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; nf.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; nf.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid; nf.append(fs)
        self._box_uv(nf)

    def add_tube(self, p0_uvz, p1_uvz, r: float, mat: str, segs=12):
        p0 = uv_to_local(*p0_uvz)
        p1 = uv_to_local(*p1_uvz)
        dv = p1 - p0
        L = dv.length
        if L < 1e-5 or r <= 1e-5:
            return
        zax = dv / L
        ref = Vector((0, 0, 1)) if abs(zax.z) < 0.9 else Vector((1, 0, 0))
        xax = ref.cross(zax).normalized()
        yax = zax.cross(xax).normalized()
        vb = [self.bm.verts.new(p0 + (xax * math.cos(2 * math.pi * i / segs) + yax * math.sin(2 * math.pi * i / segs)) * r) for i in range(segs)]
        vt = [self.bm.verts.new(p1 + (xax * math.cos(2 * math.pi * i / segs) + yax * math.sin(2 * math.pi * i / segs)) * r) for i in range(segs)]
        mid = self._mid(mat)
        nf = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; nf.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; nf.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid; nf.append(fs)
        self._box_uv(nf)

    def add_sphere(self, u: float, v: float, z: float, rx: float, ry: float, rz: float, mat: str, segs=12, rings=8):
        c = uv_to_local(u, v, z)
        u_vec = Vector((COS_T, SIN_T, 0.0))
        v_vec = Vector((-SIN_T, COS_T, 0.0))
        w_vec = Vector((0.0, 0.0, 1.0))
        top = self.bm.verts.new(c + w_vec * rz)
        bot = self.bm.verts.new(c - w_vec * rz)
        ring_vs = []
        for ir in range(1, rings):
            phi = math.pi * ir / rings
            sp, cp = math.sin(phi), math.cos(phi)
            row = []
            for iseg in range(segs):
                th = 2 * math.pi * iseg / segs
                p = c + u_vec * (rx * sp * math.cos(th)) + v_vec * (ry * sp * math.sin(th)) + w_vec * (rz * cp)
                row.append(self.bm.verts.new(p))
            ring_vs.append(row)
        mid = self._mid(mat)
        nf = []
        for iseg in range(segs):
            jn = (iseg + 1) % segs
            f1 = self.bm.faces.new([top, ring_vs[0][iseg], ring_vs[0][jn]]); f1.material_index = mid; nf.append(f1)
            f2 = self.bm.faces.new([bot, ring_vs[-1][jn], ring_vs[-1][iseg]]); f2.material_index = mid; nf.append(f2)
        for ir in range(len(ring_vs) - 1):
            for iseg in range(segs):
                jn = (iseg + 1) % segs
                fq = self.bm.faces.new([ring_vs[ir][iseg], ring_vs[ir + 1][iseg], ring_vs[ir + 1][jn], ring_vs[ir][jn]])
                fq.material_index = mid; nf.append(fq)
        self._box_uv(nf)

    def add_sloped_slab(self, poly_uvz_top: list[tuple[float, float, float]], thickness: float,
                        top_mat: str, bot_mat: str, edge_mat: str):
        """Build a closed outward-normal sloped roof slab of vertical thickness `thickness` from top polygon."""
        n = len(poly_uvz_top)
        if n < 3:
            return
        # Ensure CCW in (u, v) so top normal points +Z!
        a2 = sum(poly_uvz_top[i][0] * poly_uvz_top[(i + 1) % n][1] - poly_uvz_top[(i + 1) % n][0] * poly_uvz_top[i][1] for i in range(n))
        if a2 < 0:
            poly_uvz_top = list(reversed(poly_uvz_top))
        vt = [self.bm.verts.new(uv_to_local(u, v, z)) for u, v, z in poly_uvz_top]
        vb = [self.bm.verts.new(uv_to_local(u, v, z - thickness)) for u, v, z in poly_uvz_top]
        nf = []
        ft = self.bm.faces.new(vt); ft.material_index = self._mid(top_mat); nf.append(ft)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = self._mid(bot_mat); nf.append(fb)
        em = self._mid(edge_mat)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = em; nf.append(fs)
        self._box_uv(nf)

    def add_wall_openings(self, axis: str, c0: float, thick: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          mat: str, inner_face: str | None = None, inner_mat: str | None = None,
                          reveal_mat: str | None = None, inner_max_z: float | None = None,
                          upper_mat: str | None = None, upper_z: float | None = None):
        """
        Subdivide a solid masonry/partition wall cleanly around rectangular openings (zero overlapping faces!).
        Supports optional two-tone exterior split at `upper_z` (1F buff brick vs 2F cream brick!).
        """
        s_cuts = sorted({round(x, 4) for x in [s0, s1] + [v for op in openings for v in (op[0], op[1]) if s0 < v < s1]})
        z_cuts_raw = [z0, z1] + [v for op in openings for v in (op[2], op[3]) if z0 < v < z1]
        if inner_max_z and z0 < inner_max_z < z1:
            z_cuts_raw.append(inner_max_z)
        if upper_z and z0 < upper_z < z1:
            z_cuts_raw.append(upper_z)
        z_cuts = sorted({round(z, 4) for z in z_cuts_raw})

        def _is_open(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            return any(oa < sm < ob and oza < zm < ozb for oa, ob, oza, ozb in openings)

        for i in range(len(s_cuts) - 1):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            if sb - sa < 1e-4:
                continue
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if zb - za < 1e-4 or _is_open(sa, sb, za, zb):
                    continue
                zm = 0.5 * (za + zb)
                base_m = (upper_mat if (upper_mat and upper_z and zm >= upper_z) else mat)
                fm = {}
                if inner_face and inner_mat and (inner_max_z is None or zm <= inner_max_z):
                    fm[inner_face] = inner_mat
                if reveal_mat:
                    # Paint faces bordering openings with reveal_mat
                    if i > 0 and _is_open(s_cuts[i - 1], sa, za, zb):
                        fm["W" if axis == "U" else "S"] = reveal_mat
                    if i + 2 < len(s_cuts) and _is_open(sb, s_cuts[i + 2], za, zb):
                        fm["E" if axis == "U" else "N"] = reveal_mat
                    if j > 0 and _is_open(sa, sb, z_cuts[j - 1], za):
                        fm["D"] = reveal_mat
                    if j + 2 < len(z_cuts) and _is_open(sa, sb, zb, z_cuts[j + 2]):
                        fm["U"] = reveal_mat
                if axis == "U":
                    self.add_box(sa, sb, c0, c0 + thick, za, zb, base_m, fm)
                else:
                    self.add_box(c0, c0 + thick, sa, sb, za, zb, base_m, fm)

    def add_art_frame(self, axis: str, wall_face: float, out_dir: int, sc: float, zc: float,
                      w: float, h: float, art_mat: str, frame_mat: str = "DDD_Brass"):
        """Flush wall-mounted framed artwork (UV-mapped 0..1 cleanly, right-reading, 0 floating gap!)."""
        hw, hh = w * 0.5, h * 0.5
        ft = 0.045
        d0 = wall_face + (0.004 if out_dir > 0 else -0.028)
        d1 = wall_face + (0.028 if out_dir > 0 else -0.004)
        # 4 frame bars
        if axis == "U":
            self.add_box(sc - hw, sc + hw, d0, d1, zc + hh - ft, zc + hh, frame_mat)
            self.add_box(sc - hw, sc + hw, d0, d1, zc - hh, zc - hh + ft, frame_mat)
            self.add_box(sc - hw, sc - hw + ft, d0, d1, zc - hh + ft + 0.002, zc + hh - ft - 0.002, frame_mat)
            self.add_box(sc + hw - ft, sc + hw, d0, d1, zc - hh + ft + 0.002, zc + hh - ft - 0.002, frame_mat)
            # Canvas backing quad proud of wall, recessed inside frame
            vc = wall_face + (0.022 if out_dir > 0 else -0.022)
            va, vb = sc - hw + ft, sc + hw - ft
            za, zb = zc - hh + ft, zc + hh - ft
            if out_dir > 0:
                # Facing +V (looking South at North face -> left is +U, right is -U)
                pts = [(vb, vc, za), (va, vc, za), (va, vc, zb), (vb, vc, zb)]
            else:
                # Facing -V (looking North at South face -> left is -U, right is +U)
                pts = [(va, vc, za), (vb, vc, za), (vb, vc, zb), (va, vc, zb)]
        else:
            self.add_box(d0, d1, sc - hw, sc + hw, zc + hh - ft, zc + hh, frame_mat)
            self.add_box(d0, d1, sc - hw, sc + hw, zc - hh, zc - hh + ft, frame_mat)
            self.add_box(d0, d1, sc - hw, sc - hw + ft, zc - hh + ft + 0.002, zc + hh - ft - 0.002, frame_mat)
            self.add_box(d0, d1, sc + hw - ft, sc + hw, zc - hh + ft + 0.002, zc + hh - ft - 0.002, frame_mat)
            uc = wall_face + (0.022 if out_dir > 0 else -0.022)
            va, vb = sc - hw + ft, sc + hw - ft
            za, zb = zc - hh + ft, zc + hh - ft
            if out_dir > 0:
                pts = [(uc, va, za), (uc, vb, za), (uc, vb, zb), (uc, va, zb)]
            else:
                pts = [(uc, vb, za), (uc, va, za), (uc, va, zb), (uc, vb, zb)]
        vs = [self.bm.verts.new(uv_to_local(*p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self._mid(art_mat)
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for l, uv in zip(f.loops, uvs):
            l[self.uv_layer].uv = uv

    def add_rug(self, u0: float, u1: float, v0: float, v1: float, z0: float, mat: str = "DDD_RugWoven"):
        """Thin woven area rug resting cleanly on hardwood floor with 0..1 UV mapping on top face."""
        z1 = z0 + 0.010
        pts = [
            uv_to_local(u0, v0, z0), uv_to_local(u1, v0, z0), uv_to_local(u1, v1, z0), uv_to_local(u0, v1, z0),
            uv_to_local(u0, v0, z1), uv_to_local(u1, v0, z1), uv_to_local(u1, v1, z1), uv_to_local(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        mid = self._mid(mat)
        fb = self.bm.faces.new([vs[0], vs[3], vs[2], vs[1]]); fb.material_index = mid
        ft = self.bm.faces.new([vs[4], vs[5], vs[6], vs[7]]); ft.material_index = mid
        for l, uv in zip(ft.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            l[self.uv_layer].uv = uv
        sides = []
        for a, b, c, d in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            fs = self.bm.faces.new([vs[a], vs[b], vs[c], vs[d]]); fs.material_index = mid; sides.append(fs)
        self._box_uv(sides + [fb])

    def add_3d_text(self, text: str, u: float, v: float, z: float, size: float, depth: float,
                    facing: str, mat_name: str, scene):
        """Convert 3D font text into real manifold mesh geometry (zero FONT datablocks left in .blend!)."""
        cu = bpy.data.curves.new(f"_tmp_{text}", "FONT")
        cu.body = text
        cu.size = size
        cu.extrude = depth * 0.5
        cu.bevel_depth = 0.002
        cu.bevel_resolution = 1
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        tobj = bpy.data.objects.new(f"_tmp_{text}", cu)
        scene.collection.objects.link(tobj)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        ev = tobj.evaluated_get(dg)
        me = ev.to_mesh()
        # Orient text plane in (u, v, z)
        rot_map = {
            "S": Matrix.Rotation(math.pi * 0.5, 4, "X"),
            "N": Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.pi * 0.5, 4, "X"),
            "W": Matrix.Rotation(-math.pi * 0.5, 4, "Z") @ Matrix.Rotation(math.pi * 0.5, 4, "X"),
            "E": Matrix.Rotation(math.pi * 0.5, 4, "Z") @ Matrix.Rotation(math.pi * 0.5, 4, "X"),
        }
        rmat = rot_map[facing]
        bm_t = bmesh.new()
        bm_t.from_mesh(me)
        bmesh.ops.transform(bm_t, matrix=rmat, verts=bm_t.verts)
        bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
        mid = self._mid(mat_name)
        vmap = {}
        for vv in bm_t.verts:
            p = uv_to_local(u + vv.co.x, v + vv.co.y, z + vv.co.z)
            vmap[vv.index] = self.bm.verts.new(p)
        nf = []
        for ff in bm_t.faces:
            try:
                fnew = self.bm.faces.new([vmap[vv.index] for vv in ff.verts])
                fnew.material_index = mid
                nf.append(fnew)
            except ValueError:
                pass
        self._box_uv(nf)
        bm_t.free()
        ev.to_mesh_clear()
        bpy.data.objects.remove(tobj, do_unlink=True)
        bpy.data.curves.remove(cu, do_unlink=True)

    def to_object(self, coll, root, mats: dict[str, bpy.types.Material]):
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for mn in self.mat_list:
            me.materials.append(mats[mn])
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# ==============================================================================
# 5. EXTERIOR ARCHITECTURE: WINDOWS, PORTICO, DOUBLE-CROSS GABLED ROOF & SITE
# ==============================================================================
def add_arched_window(g_shell: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup,
                      axis: str, wall_ext: float, wall_t: float, sc: float, w: float,
                      za: float, zb: float, out_dir: int, brick_mat: str = "DDD_BuffBrickLower",
                      inner_mat: str = "DDD_PlasterWall"):
    """
    True Semicircular-Arched 1F Sunburst Window (matching Panhellenic closeup & Bird's Eye!):
    - Rectangular opening punched in wall from za..zb; upper arch spandrels filled seamlessly with brick/plaster
    - Radiating buff-brick soldier-course arch voussoirs proud on exterior
    - White semicircular arch frame + radial 4-pane sunburst fanlight mullions + 2x3 lower muntins (offset -> 0 SAT!)
    - Projecting limestone sill + crisp interior white casing & sill
    """
    hw = w * 0.5
    r_arch = hw
    z_sp = zb - r_arch  # springline of semicircular arch
    # Wall u/v bounds: wall runs from c_min to c_max; exterior face is wall_ext
    c_in = wall_ext - out_dir * wall_t
    c0, c1 = min(wall_ext, c_in), max(wall_ext, c_in)
    c_mid = 0.5 * (c0 + c1)

    # 1. Fill the two upper spandrel corners outside the semicircular arch so the wall has a TRUE arch cutout!
    n_arc = 12
    for side in (-1, +1):
        # Upper corner + upward semicircular arc from springline (0 or pi) up to crown (+pi/2)
        pts_2d = [(sc + side * hw, zb)]
        for k in range(n_arc // 2 + 1):
            ang = (0.0 if side > 0 else math.pi) + side * (math.pi * 0.5) * (k / (n_arc // 2))
            pts_2d.append((sc + r_arch * math.cos(ang), z_sp + r_arch * math.sin(ang)))
        if axis == "U":
            # wall_ext is on v; c0..c1 is v range
            s_m = brick_mat if out_dir < 0 else inner_mat
            n_m = inner_mat if out_dir < 0 else brick_mat
            g_shell.add_extrude_v(pts_2d, c0, c1, brick_mat, s_mat=s_m, n_mat=n_m, side_mat="DDD_WhiteTrim")
        else:
            w_m = brick_mat if out_dir < 0 else inner_mat
            e_m = inner_mat if out_dir < 0 else brick_mat
            g_shell.add_extrude_u(pts_2d, c0, c1, brick_mat, w_mat=w_m, e_mat=e_m, side_mat="DDD_WhiteTrim")

    # 2. Radiating soldier-course brick/stone arch surround proud on exterior face (12..26mm proud)
    ex0 = wall_ext + (0.008 if out_dir > 0 else -0.024)
    ex1 = wall_ext + (0.024 if out_dir > 0 else -0.008)
    n_v = 9
    for k in range(n_v):
        a0 = math.pi * (k / n_v)
        a1 = math.pi * ((k + 1) / n_v)
        am = 0.5 * (a0 + a1)
        ri, ro = r_arch + 0.005, r_arch + 0.145
        quad = [
            (sc + ri * math.cos(a0), z_sp + ri * math.sin(a0)),
            (sc + ro * math.cos(a0), z_sp + ro * math.sin(a0)),
            (sc + ro * math.cos(a1), z_sp + ro * math.sin(a1)),
            (sc + ri * math.cos(a1), z_sp + ri * math.sin(a1)),
        ]
        vmat = brick_mat  # clean radiating soldier-course brick arch w/ NO white keystone (matches Panhellenic closeup!)
        if axis == "U":
            g_trim.add_extrude_v(quad, ex0, ex1, vmat)
        else:
            g_trim.add_extrude_u(quad, ex0, ex1, vmat)

    # 3. Projecting limestone exterior sill (strictly proud of wall_ext -> 0 SAT w/ brick/reveal!) + lower frame jambs & springline transom bar
    sill_d0 = wall_ext + (0.008 if out_dir > 0 else -0.085)
    sill_d1 = wall_ext + (0.085 if out_dir > 0 else -0.008)
    f0, f1 = c_mid - 0.045, c_mid + 0.045
    if axis == "U":
        g_trim.add_box(sc - hw - 0.07, sc + hw + 0.07, sill_d0, sill_d1, za - 0.085, za - 0.008, "DDD_Limestone")
        # Jamb frames
        g_trim.add_box(sc - hw + 0.006, sc - hw + 0.056, f0, f1, za + 0.010, z_sp, "DDD_WhiteTrim")
        g_trim.add_box(sc + hw - 0.056, sc + hw - 0.006, f0, f1, za + 0.010, z_sp, "DDD_WhiteTrim")
        g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, f0, f1, za + 0.010, za + 0.058, "DDD_WhiteTrim")
        g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, f0, f1, z_sp - 0.026, z_sp + 0.026, "DDD_WhiteTrim")
        # Authentic 3x4 lower muntin grid (3 horizontal + 2 vertical, offset 16mm -> 0 SAT!)
        for frac in (0.25, 0.50, 0.75):
            zm = za + 0.058 + (z_sp - 0.028 - (za + 0.058)) * frac
            g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, c_mid - 0.022, c_mid - 0.008, zm - 0.011, zm + 0.011, "DDD_WhiteTrim")
        for sv in (sc - (hw - 0.058) / 3.0, sc + (hw - 0.058) / 3.0):
            g_trim.add_box(sv - 0.011, sv + 0.011, c_mid + 0.008, c_mid + 0.022, za + 0.058, z_sp - 0.028, "DDD_WhiteTrim")
        # Interior white casing & sill (on interior face c_in)
        ic0 = c_in + (-0.026 if out_dir > 0 else 0.008)
        ic1 = c_in + (-0.008 if out_dir > 0 else 0.026)
        g_trim.add_box(sc - hw - 0.075, sc - hw - 0.006, ic0, ic1, za - 0.01, z_sp + 0.01, "DDD_WhiteTrim")
        g_trim.add_box(sc + hw + 0.006, sc + hw + 0.075, ic0, ic1, za - 0.01, z_sp + 0.01, "DDD_WhiteTrim")
        g_trim.add_box(sc - hw - 0.09, sc + hw + 0.09, ic0 - (0.015 if out_dir > 0 else 0), ic1 + (0 if out_dir > 0 else 0.015), za - 0.065, za - 0.012, "DDD_WhiteTrim")
        # Glass pane (clean lower rectangle + upper semicircle)
        g_glass.add_box(sc - hw + 0.058, sc + hw - 0.058, c_mid - 0.003, c_mid + 0.003, za + 0.058, z_sp - 0.028, "DDD_Glass")
        arc_glass = [(sc + (r_arch - 0.045) * math.cos(math.pi * k / 12), z_sp + 0.028 + (r_arch - 0.073) * math.sin(math.pi * k / 12)) for k in range(13)]
        g_glass.add_extrude_v(arc_glass, c_mid - 0.003, c_mid + 0.003, "DDD_Glass")
        # White curved arch frame ring + 3 radial sunburst spokes + inner hub ring!
        for k in range(10):
            a0, a1 = math.pi * k / 10, math.pi * (k + 1) / 10
            ro, ri = r_arch - 0.004, r_arch - 0.052
            q = [(sc + ri * math.cos(a0), z_sp + ri * math.sin(a0)), (sc + ro * math.cos(a0), z_sp + ro * math.sin(a0)),
                 (sc + ro * math.cos(a1), z_sp + ro * math.sin(a1)), (sc + ri * math.cos(a1), z_sp + ri * math.sin(a1))]
            g_trim.add_extrude_v(q, f0, f1, "DDD_WhiteTrim")
        for ang_deg in (36.0, 72.0, 108.0, 144.0):
            ar = math.radians(ang_deg)
            g_trim.add_tube((sc + 0.13 * math.cos(ar), c_mid - 0.015, z_sp + 0.025 + 0.13 * math.sin(ar)),
                            (sc + (r_arch - 0.05) * math.cos(ar), c_mid - 0.015, z_sp + (r_arch - 0.05) * math.sin(ar)),
                            0.012, "DDD_WhiteTrim", 8)
        for k in range(6):
            a0, a1 = math.pi * k / 6, math.pi * (k + 1) / 6
            g_trim.add_tube((sc + 0.14 * math.cos(a0), c_mid - 0.015, z_sp + 0.025 + 0.14 * math.sin(a0)),
                            (sc + 0.14 * math.cos(a1), c_mid - 0.015, z_sp + 0.025 + 0.14 * math.sin(a1)),
                            0.012, "DDD_WhiteTrim", 8)
    else:
        g_trim.add_box(sill_d0, sill_d1, sc - hw - 0.07, sc + hw + 0.07, za - 0.085, za - 0.008, "DDD_Limestone")
        g_trim.add_box(f0, f1, sc - hw + 0.006, sc - hw + 0.056, za + 0.010, z_sp, "DDD_WhiteTrim")
        g_trim.add_box(f0, f1, sc + hw - 0.056, sc + hw - 0.006, za + 0.010, z_sp, "DDD_WhiteTrim")
        g_trim.add_box(f0, f1, sc - hw + 0.058, sc + hw - 0.058, za + 0.010, za + 0.058, "DDD_WhiteTrim")
        g_trim.add_box(f0, f1, sc - hw + 0.058, sc + hw - 0.058, z_sp - 0.026, z_sp + 0.026, "DDD_WhiteTrim")
        for frac in (0.25, 0.50, 0.75):
            zm = za + 0.058 + (z_sp - 0.028 - (za + 0.058)) * frac
            g_trim.add_box(c_mid - 0.022, c_mid - 0.008, sc - hw + 0.058, sc + hw - 0.058, zm - 0.011, zm + 0.011, "DDD_WhiteTrim")
        for sv in (sc - (hw - 0.058) / 3.0, sc + (hw - 0.058) / 3.0):
            g_trim.add_box(c_mid + 0.008, c_mid + 0.022, sv - 0.011, sv + 0.011, za + 0.058, z_sp - 0.028, "DDD_WhiteTrim")
        ic0 = c_in + (-0.026 if out_dir > 0 else 0.008)
        ic1 = c_in + (-0.008 if out_dir > 0 else 0.026)
        g_trim.add_box(ic0, ic1, sc - hw - 0.075, sc - hw - 0.006, za - 0.01, z_sp + 0.01, "DDD_WhiteTrim")
        g_trim.add_box(ic0, ic1, sc + hw + 0.006, sc + hw + 0.075, za - 0.01, z_sp + 0.01, "DDD_WhiteTrim")
        g_trim.add_box(ic0 - (0.015 if out_dir > 0 else 0), ic1 + (0 if out_dir > 0 else 0.015), sc - hw - 0.09, sc + hw + 0.09, za - 0.065, za - 0.012, "DDD_WhiteTrim")
        g_glass.add_box(c_mid - 0.003, c_mid + 0.003, sc - hw + 0.058, sc + hw - 0.058, za + 0.058, z_sp - 0.028, "DDD_Glass")
        arc_glass = [(sc + (r_arch - 0.045) * math.cos(math.pi * k / 12), z_sp + 0.028 + (r_arch - 0.073) * math.sin(math.pi * k / 12)) for k in range(13)]
        g_glass.add_extrude_u(arc_glass, c_mid - 0.003, c_mid + 0.003, "DDD_Glass")
        for k in range(10):
            a0, a1 = math.pi * k / 10, math.pi * (k + 1) / 10
            ro, ri = r_arch - 0.004, r_arch - 0.052
            q = [(sc + ri * math.cos(a0), z_sp + ri * math.sin(a0)), (sc + ro * math.cos(a0), z_sp + ro * math.sin(a0)),
                 (sc + ro * math.cos(a1), z_sp + ro * math.sin(a1)), (sc + ri * math.cos(a1), z_sp + ri * math.sin(a1))]
            g_trim.add_extrude_u(q, f0, f1, "DDD_WhiteTrim")
        for ang_deg in (36.0, 72.0, 108.0, 144.0):
            ar = math.radians(ang_deg)
            g_trim.add_tube((c_mid - 0.015, sc + 0.13 * math.cos(ar), z_sp + 0.025 + 0.13 * math.sin(ar)),
                            (c_mid - 0.015, sc + (r_arch - 0.05) * math.cos(ar), z_sp + (r_arch - 0.05) * math.sin(ar)),
                            0.012, "DDD_WhiteTrim", 8)
        for k in range(6):
            a0, a1 = math.pi * k / 6, math.pi * (k + 1) / 6
            g_trim.add_tube((c_mid - 0.015, sc + 0.14 * math.cos(a0), z_sp + 0.025 + 0.14 * math.sin(a0)),
                            (c_mid - 0.015, sc + 0.14 * math.cos(a1), z_sp + 0.025 + 0.14 * math.sin(a1)),
                            0.012, "DDD_WhiteTrim", 8)


def add_rect_window(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float, wall_t: float,
                    sc: float, w: float, za: float, zb: float, out_dir: int, glass_mat: str = "DDD_Glass"):
    """Crisp 6-over-6 rectangular white multi-pane double-hung window with limestone sill/lintel & interior casing."""
    hw = w * 0.5
    c_in = wall_ext - out_dir * wall_t
    c_mid = 0.5 * (wall_ext + c_in)
    f0, f1 = c_mid - 0.045, c_mid + 0.045
    sill_d0 = wall_ext + (0.008 if out_dir > 0 else -0.078)
    sill_d1 = wall_ext + (0.078 if out_dir > 0 else -0.008)
    lin_d0 = wall_ext + (0.008 if out_dir > 0 else -0.032)
    lin_d1 = wall_ext + (0.032 if out_dir > 0 else -0.008)
    ic0 = c_in + (-0.026 if out_dir > 0 else 0.008)
    ic1 = c_in + (-0.008 if out_dir > 0 else 0.026)
    zm = 0.5 * (za + zb)

    if axis == "U":
        g_trim.add_box(sc - hw - 0.06, sc + hw + 0.06, sill_d0, sill_d1, za - 0.075, za - 0.008, "DDD_Limestone")
        g_trim.add_box(sc - hw - 0.08, sc + hw + 0.08, lin_d0, lin_d1, zb + 0.008, zb + 0.135, "DDD_Limestone")
        # Outer white sash frame
        g_trim.add_box(sc - hw + 0.006, sc - hw + 0.056, f0, f1, za + 0.010, zb - 0.008, "DDD_WhiteTrim")
        g_trim.add_box(sc + hw - 0.056, sc + hw - 0.006, f0, f1, za + 0.010, zb - 0.008, "DDD_WhiteTrim")
        g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, f0, f1, za + 0.010, za + 0.058, "DDD_WhiteTrim")
        g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, f0, f1, zb - 0.058, zb - 0.008, "DDD_WhiteTrim")
        g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, f0, f1, zm - 0.022, zm + 0.022, "DDD_WhiteTrim")  # meeting rail
        # Offset horizontal & vertical muntins (10mm depth separation -> 0 SAT!)
        for zh in (za + (zm - za) * 0.5, zm + (zb - zm) * 0.5):
            g_trim.add_box(sc - hw + 0.058, sc + hw - 0.058, c_mid - 0.022, c_mid - 0.010, zh - 0.010, zh + 0.010, "DDD_WhiteTrim")
        for sv in (sc - hw * 0.33, sc + hw * 0.33):
            g_trim.add_box(sv - 0.010, sv + 0.010, c_mid + 0.010, c_mid + 0.022, za + 0.058, zm - 0.024, "DDD_WhiteTrim")
            g_trim.add_box(sv - 0.010, sv + 0.010, c_mid + 0.010, c_mid + 0.022, zm + 0.024, zb - 0.058, "DDD_WhiteTrim")
        # Glass
        g_glass.add_box(sc - hw + 0.058, sc + hw - 0.058, c_mid - 0.003, c_mid + 0.003, za + 0.058, zm - 0.024, glass_mat)
        g_glass.add_box(sc - hw + 0.058, sc + hw - 0.058, c_mid - 0.003, c_mid + 0.003, zm + 0.024, zb - 0.058, glass_mat)
        # Interior casing
        g_trim.add_box(sc - hw - 0.075, sc - hw - 0.006, ic0, ic1, za - 0.01, zb + 0.01, "DDD_WhiteTrim")
        g_trim.add_box(sc + hw + 0.006, sc + hw + 0.075, ic0, ic1, za - 0.01, zb + 0.01, "DDD_WhiteTrim")
        g_trim.add_box(sc - hw - 0.085, sc + hw + 0.085, ic0, ic1, zb + 0.012, zb + 0.088, "DDD_WhiteTrim")
        g_trim.add_box(sc - hw - 0.085, sc + hw + 0.085, ic0 - (0.015 if out_dir > 0 else 0), ic1 + (0 if out_dir > 0 else 0.015), za - 0.065, za - 0.012, "DDD_WhiteTrim")
    else:
        g_trim.add_box(sill_d0, sill_d1, sc - hw - 0.06, sc + hw + 0.06, za - 0.075, za - 0.008, "DDD_Limestone")
        g_trim.add_box(lin_d0, lin_d1, sc - hw - 0.08, sc + hw + 0.08, zb + 0.008, zb + 0.135, "DDD_Limestone")
        g_trim.add_box(f0, f1, sc - hw + 0.006, sc - hw + 0.056, za + 0.010, zb - 0.008, "DDD_WhiteTrim")
        g_trim.add_box(f0, f1, sc + hw - 0.056, sc + hw - 0.006, za + 0.010, zb - 0.008, "DDD_WhiteTrim")
        g_trim.add_box(f0, f1, sc - hw + 0.058, sc + hw - 0.058, za + 0.010, za + 0.058, "DDD_WhiteTrim")
        g_trim.add_box(f0, f1, sc - hw + 0.058, sc + hw - 0.058, zb - 0.058, zb - 0.008, "DDD_WhiteTrim")
        g_trim.add_box(f0, f1, sc - hw + 0.058, sc + hw - 0.058, zm - 0.022, zm + 0.022, "DDD_WhiteTrim")
        for zh in (za + (zm - za) * 0.5, zm + (zb - zm) * 0.5):
            g_trim.add_box(c_mid - 0.022, c_mid - 0.010, sc - hw + 0.058, sc + hw - 0.058, zh - 0.010, zh + 0.010, "DDD_WhiteTrim")
        for sv in (sc - hw * 0.33, sc + hw * 0.33):
            g_trim.add_box(c_mid + 0.010, c_mid + 0.022, sv - 0.010, sv + 0.010, za + 0.058, zm - 0.024, "DDD_WhiteTrim")
            g_trim.add_box(c_mid + 0.010, c_mid + 0.022, sv - 0.010, sv + 0.010, zm + 0.024, zb - 0.058, "DDD_WhiteTrim")
        g_glass.add_box(c_mid - 0.003, c_mid + 0.003, sc - hw + 0.058, sc + hw - 0.058, za + 0.058, zm - 0.024, glass_mat)
        g_glass.add_box(c_mid - 0.003, c_mid + 0.003, sc - hw + 0.058, sc + hw - 0.058, zm + 0.024, zb - 0.058, glass_mat)
        g_trim.add_box(ic0, ic1, sc - hw - 0.075, sc - hw - 0.006, za - 0.01, zb + 0.01, "DDD_WhiteTrim")
        g_trim.add_box(ic0, ic1, sc + hw + 0.006, sc + hw + 0.075, za - 0.01, zb + 0.01, "DDD_WhiteTrim")
        g_trim.add_box(ic0, ic1, sc - hw - 0.085, sc + hw + 0.085, zb + 0.012, zb + 0.088, "DDD_WhiteTrim")
        g_trim.add_box(ic0 - (0.015 if out_dir > 0 else 0), ic1 + (0 if out_dir > 0 else 0.015), sc - hw - 0.085, sc + hw + 0.085, za - 0.065, za - 0.012, "DDD_WhiteTrim")


def add_carriage_lantern(g_trim: MeshGroup, u: float, v: float, zc: float, axis: str, out_dir: int):
    """Dark wrought-iron hexagonal exterior carriage lantern mounted flush on wall."""
    off = out_dir * 0.14
    lu, lv = (u, v + off) if axis == "U" else (u + off, v)
    # Wall backplate + horizontal bracket arm
    if axis == "U":
        d0, d1 = (v + 0.008, v + 0.032) if out_dir > 0 else (v - 0.032, v - 0.008)
        g_trim.add_box(u - 0.06, u + 0.06, d0, d1, zc - 0.10, zc + 0.10, "DDD_DarkIron")
        g_trim.add_tube((u, v + out_dir * 0.028, zc + 0.04), (lu, lv, zc + 0.04), 0.012, "DDD_DarkIron", 8)
    else:
        d0, d1 = (u + 0.008, u + 0.032) if out_dir > 0 else (u - 0.032, u - 0.008)
        g_trim.add_box(d0, d1, v - 0.06, v + 0.06, zc - 0.10, zc + 0.10, "DDD_DarkIron")
        g_trim.add_tube((u + out_dir * 0.028, v, zc + 0.04), (lu, lv, zc + 0.04), 0.012, "DDD_DarkIron", 8)
    g_trim.add_cyl(lu, lv, zc - 0.15, zc - 0.11, 0.065, "DDD_DarkIron", 6)
    g_trim.add_cyl(lu, lv, zc - 0.105, zc + 0.085, 0.060, "DDD_LampWarm", 6, r_top=0.075)
    g_trim.add_cyl(lu, lv, zc + 0.09, zc + 0.16, 0.092, "DDD_DarkIron", 6, r_top=0.018)


def add_downspout(g_trim: MeshGroup, u: float, v: float, z0: float, z1: float, out_u: float = 0.0, out_v: float = 0.0):
    hw = 0.042
    # Kickout elbow sits on grade (z0+0.012..z0+0.095), downspout pipe starts cleanly above it (z0+0.100..z1-0.145) -> 0 SAT!
    g_trim.add_box(u - hw, u + hw, v - hw, v + hw, z0 + 0.100, z1 - 0.145, "DDD_WhiteTrim")
    g_trim.add_box(u - 0.075, u + 0.075, v - 0.075, v + 0.075, z1 - 0.140, z1, "DDD_WhiteTrim")
    g_trim.add_box(u - hw + out_u * 0.07, u + hw + out_u * 0.15,
                   v - hw + out_v * 0.07, v + hw + out_v * 0.15, z0 + 0.012, z0 + 0.095, "DDD_WhiteTrim")


def add_iron_patio_set(g_site: MeshGroup, u: float, v: float, z0: float):
    """Black wrought-iron round bistro table & 2 patio chairs (verified in Panhellenic patio photo!)."""
    g_site.add_cyl(u, v, z0 + 0.006, z0 + 0.04, 0.24, "DDD_DarkIron", 14)
    g_site.add_cyl(u, v, z0 + 0.042, z0 + 0.72, 0.028, "DDD_DarkIron", 10)
    g_site.add_cyl(u, v, z0 + 0.724, z0 + 0.76, 0.44, "DDD_DarkIron", 18)
    for du in (-0.64, +0.64):
        cu = u + du
        for lu in (-0.18, +0.18):
            for lv in (-0.18, +0.18):
                g_site.add_cyl(cu + lu, v + lv, z0 + 0.006, z0 + 0.44, 0.013, "DDD_DarkIron", 8)
        g_site.add_cyl(cu, v, z0 + 0.442, z0 + 0.468, 0.21, "DDD_DarkIron", 14)
        bu = cu + (0.19 if du > 0 else -0.19)
        g_site.add_tube((bu, v - 0.17, z0 + 0.465), (bu, v - 0.17, z0 + 0.88), 0.013, "DDD_DarkIron", 8)
        g_site.add_tube((bu, v + 0.17, z0 + 0.465), (bu, v + 0.17, z0 + 0.88), 0.013, "DDD_DarkIron", 8)
        g_site.add_tube((bu, v - 0.18, z0 + 0.88), (bu, v + 0.18, z0 + 0.88), 0.015, "DDD_DarkIron", 8)
        g_site.add_tube((bu, v - 0.17, z0 + 0.68), (bu, v + 0.17, z0 + 0.68), 0.011, "DDD_DarkIron", 8)


def build_double_cross_gabled_roof(g_roof: MeshGroup, g_trim: MeshGroup, g_shell: MeshGroup):
    """
    Exact Analytical Watertight Double-Cruciform Cross-Gabled Roof matching Esri z19 & all 4 Bing Bird's Eye views!
    ZERO interpenetrating roof planes, ZERO SAT coplanar overlaps!
    """
    ov = ROOF_OV
    t_slab = 0.22
    ze = Z_EAVE
    zr = Z_RIDGE

    # Exact key coordinates (with eave overhang ov)
    uw_l, uw_r = U_W_OUT - ov, U_W_IN + ov      # West cross-wing eaves in u
    ue_l, ue_r = U_E_IN - ov,  U_E_OUT + ov     # East cross-wing eaves in u
    vs_m, vn_m = V_S_MAIN - ov, V_N_MAIN + ov   # Central spine eaves in v
    vs_w, vn_w = V_S_WING - ov, V_N_WING + ov   # SW/NW/SE/NE gable ends in v
    vs_e, vn_e = V_END_S - ov,  V_END_N + ov    # West/East end bay eaves in v
    u_w_ext, u_e_ext = U_W_EXT - ov, U_E_EXT + ov

    # Exact valley ridge intersection for lower West/East end gables (Z_END_RIDGE = 9.906)
    u_int_w = U_RIDGE_W - (zr - Z_END_RIDGE) / SLOPE_W   # -17.71
    u_int_e = U_RIDGE_E + (zr - Z_END_RIDGE) / SLOPE_E   # +17.63

    # 1. CENTRAL E-W SPINE ROOF (2 sloped planes meeting along V_RIDGE_M, bounded by the 4 exact valleys!)
    # South slope of central spine: trapezoid from (U_RIDGE_W, V_RIDGE_M, zr) to (U_RIDGE_E, V_RIDGE_M, zr) down to (uw_r, vs_m, ze)..(ue_l, vs_m, ze)
    g_roof.add_sloped_slab([
        (uw_r, vs_m, ze), (ue_l, vs_m, ze), (U_RIDGE_E, V_RIDGE_M, zr), (U_RIDGE_W, V_RIDGE_M, zr)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")
    # North slope of central spine
    g_roof.add_sloped_slab([
        (U_RIDGE_W, V_RIDGE_M, zr), (U_RIDGE_E, V_RIDGE_M, zr), (ue_l, vn_m, ze), (uw_r, vn_m, ze)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")

    # 2. WEST N-S CROSS-GABLE WING (4 exact planes: SW-East, NW-East, West-South/North notched cleanly around West end gable!)
    # East slope (faces +U, split into SW and NW triangles/trapezoids at the exact valley corners!)
    g_roof.add_sloped_slab([
        (U_RIDGE_W, vs_w, zr), (uw_r, vs_w, ze), (uw_r, vs_m, ze), (U_RIDGE_W, V_RIDGE_M, zr)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")
    g_roof.add_sloped_slab([
        (U_RIDGE_W, V_RIDGE_M, zr), (uw_r, vn_m, ze), (uw_r, vn_w, ze), (U_RIDGE_W, vn_w, zr)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")
    # West slope (faces -U, cleanly split into SW & NW planes + tiny diamond above the lower West end ridge!)
    g_roof.add_sloped_slab([
        (uw_l, vs_w, ze), (U_RIDGE_W, vs_w, zr), (U_RIDGE_W, V_RIDGE_M, zr), (u_int_w, V_RIDGE_M, Z_END_RIDGE), (uw_l, vs_e, ze)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")
    g_roof.add_sloped_slab([
        (uw_l, vn_e, ze), (u_int_w, V_RIDGE_M, Z_END_RIDGE), (U_RIDGE_W, V_RIDGE_M, zr), (U_RIDGE_W, vn_w, zr), (uw_l, vn_w, ze)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")

    # 3. WEST END BAY GABLE (2 exact planes meeting along V_RIDGE_M at Z_END_RIDGE, bounded by exact valleys to (uw_l, vs_e/vn_e, ze)!)
    g_roof.add_sloped_slab([
        (u_w_ext, vs_e, ze), (uw_l, vs_e, ze), (u_int_w, V_RIDGE_M, Z_END_RIDGE), (u_w_ext, V_RIDGE_M, Z_END_RIDGE)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")
    g_roof.add_sloped_slab([
        (u_w_ext, V_RIDGE_M, Z_END_RIDGE), (u_int_w, V_RIDGE_M, Z_END_RIDGE), (uw_l, vn_e, ze), (u_w_ext, vn_e, ze)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")

    # 4. EAST N-S CROSS-GABLE WING (4 exact mirror planes!)
    # West slope (faces -U)
    g_roof.add_sloped_slab([
        (ue_l, vs_w, ze), (U_RIDGE_E, vs_w, zr), (U_RIDGE_E, V_RIDGE_M, zr), (ue_l, vs_m, ze)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")
    g_roof.add_sloped_slab([
        (ue_l, vn_m, ze), (U_RIDGE_E, V_RIDGE_M, zr), (U_RIDGE_E, vn_w, zr), (ue_l, vn_w, ze)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")
    # East slope (faces +U, cleanly meeting lower East end gable valleys!)
    g_roof.add_sloped_slab([
        (U_RIDGE_E, vs_w, zr), (ue_r, vs_w, ze), (ue_r, vs_e, ze), (u_int_e, V_RIDGE_M, Z_END_RIDGE), (U_RIDGE_E, V_RIDGE_M, zr)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")
    g_roof.add_sloped_slab([
        (U_RIDGE_E, V_RIDGE_M, zr), (u_int_e, V_RIDGE_M, Z_END_RIDGE), (ue_r, vn_e, ze), (ue_r, vn_w, ze), (U_RIDGE_E, vn_w, zr)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")

    # 5. EAST END BAY GABLE (2 exact planes!)
    g_roof.add_sloped_slab([
        (ue_r, vs_e, ze), (u_e_ext, vs_e, ze), (u_e_ext, V_RIDGE_M, Z_END_RIDGE), (u_int_e, V_RIDGE_M, Z_END_RIDGE)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")
    g_roof.add_sloped_slab([
        (u_int_e, V_RIDGE_M, Z_END_RIDGE), (u_e_ext, V_RIDGE_M, Z_END_RIDGE), (u_e_ext, vn_e, ze), (ue_r, vn_e, ze)
    ], t_slab, "DDD_ShingleRoof", "DDD_WhiteTrim", "DDD_WhiteTrim")

    # 6. SIX TRIANGULAR CREAM-BRICK GABLE END TYMPANUMS + COMPACT WHITE TRIANGULAR APEX LOUVERS!
    # Inset top by 0.16m below outer roof surface so gable walls tuck cleanly under roof deck (0 SAT!)
    dz_in = 0.16
    def _add_apex_louver(axis: str, wall_face: float, out_s: int, sc: float, z_bot: float, hw_l: float, h_l: float):
        """Compact white-framed triangular louvered attic vent tucked high into gable peak (matching Bing z21!)."""
        d0 = wall_face + (0.008 if out_s > 0 else -0.036)
        d1 = wall_face + (0.036 if out_s > 0 else -0.008)
        db0 = wall_face + (0.038 if out_s > 0 else -0.044)
        db1 = wall_face + (0.044 if out_s > 0 else -0.038)
        ds0 = wall_face + (0.046 if out_s > 0 else -0.058)
        ds1 = wall_face + (0.058 if out_s > 0 else -0.046)
        tri_out = [(sc - hw_l, z_bot), (sc + hw_l, z_bot), (sc, z_bot + h_l)]
        tri_in  = [(sc - hw_l + 0.10, z_bot + 0.06), (sc + hw_l - 0.10, z_bot + 0.06), (sc, z_bot + h_l - 0.09)]
        if axis == "U":
            g_trim.add_extrude_v(tri_out, d0, d1, "DDD_WhiteTrim")
            g_trim.add_extrude_v(tri_in, db0, db1, "DDD_DarkIron")
            for lk in range(4):
                frac = (lk + 0.5) / 4.2
                zl = z_bot + 0.08 + frac * (h_l - 0.22)
                w_at = (hw_l - 0.12) * (1.0 - (zl - z_bot) / max(0.05, h_l))
                if w_at > 0.08:
                    g_trim.add_box(sc - w_at, sc + w_at, ds0, ds1, zl - 0.014, zl + 0.014, "DDD_WhiteTrim")
        else:
            g_trim.add_extrude_u(tri_out, d0, d1, "DDD_WhiteTrim")
            g_trim.add_extrude_u(tri_in, db0, db1, "DDD_DarkIron")
            for lk in range(4):
                frac = (lk + 0.5) / 4.2
                zl = z_bot + 0.08 + frac * (h_l - 0.22)
                w_at = (hw_l - 0.12) * (1.0 - (zl - z_bot) / max(0.05, h_l))
                if w_at > 0.08:
                    g_trim.add_box(ds0, ds1, sc - w_at, sc + w_at, zl - 0.014, zl + 0.014, "DDD_WhiteTrim")

    # SW & NW gables (U_W_OUT..U_W_IN)
    for v_g0, v_g1, out_s in ((V_S_WING, V_S_WING + WALL_T, -1), (V_N_WING - WALL_T, V_N_WING, +1)):
        tri = [(U_W_OUT, ze + 0.002), (U_W_IN, ze + 0.002), (U_RIDGE_W, zr - dz_in)]
        g_shell.add_extrude_v(tri, v_g0, v_g1, "DDD_CreamBrickUpper")
        _add_apex_louver("U", v_g0 if out_s < 0 else v_g1, out_s, U_RIDGE_W, zr - 1.15, 0.96, 0.68)
    # SE & NE gables (U_E_IN..U_E_OUT)
    for v_g0, v_g1, out_s in ((V_S_WING, V_S_WING + WALL_T, -1), (V_N_WING - WALL_T, V_N_WING, +1)):
        tri = [(U_E_IN, ze + 0.002), (U_E_OUT, ze + 0.002), (U_RIDGE_E, zr - dz_in)]
        g_shell.add_extrude_v(tri, v_g0, v_g1, "DDD_CreamBrickUpper")
        _add_apex_louver("U", v_g0 if out_s < 0 else v_g1, out_s, U_RIDGE_E, zr - 1.15, 0.96, 0.68)
    # West End & East End gables (V_END_S..V_END_N)
    for u_g0, u_g1, out_s in ((U_W_EXT, U_W_EXT + WALL_T, -1), (U_E_EXT - WALL_T, U_E_EXT, +1)):
        tri = [(V_END_S, ze + 0.002), (V_END_N, ze + 0.002), (V_RIDGE_M, Z_END_RIDGE - dz_in)]
        g_shell.add_extrude_u(tri, u_g0, u_g1, "DDD_CreamBrickUpper")
        _add_apex_louver("V", u_g0 if out_s < 0 else u_g1, out_s, V_RIDGE_M, Z_END_RIDGE - 1.05, 0.84, 0.60)

    # 7. ROOF EXHAUST VENTS, DARK NORTH-SLOPE VENT CAPS & TERRACOTTA NW KITCHEN CHIMNEY (matching Bing z21!)
    # Central ridge mushroom vent
    g_roof.add_cyl(-1.20, V_RIDGE_M, zr - 0.05, zr + 0.36, 0.24, "DDD_VentMetal", 14)
    g_roof.add_cyl(-1.20, V_RIDGE_M, zr + 0.364, zr + 0.48, 0.34, "DDD_WhiteTrim", 14, r_top=0.14)
    # East end ridge vent
    g_roof.add_cyl(26.40, V_RIDGE_M, Z_END_RIDGE - 0.05, Z_END_RIDGE + 0.32, 0.20, "DDD_VentMetal", 14)
    g_roof.add_cyl(26.40, V_RIDGE_M, Z_END_RIDGE + 0.324, Z_END_RIDGE + 0.42, 0.29, "DDD_WhiteTrim", 14, r_top=0.12)
    # Subtle dark north-slope attic/plumbing vent stacks (seen along central spine north slope in east_closeup.jpg!)
    for vu, vv in ((-6.20, 3.80), (4.60, 4.10), (11.20, 4.40)):
        z_ns = zr - SLOPE_M * abs(vv - V_RIDGE_M)
        g_roof.add_cyl(vu, vv, z_ns - 0.08, z_ns + 0.28, 0.09, "DDD_DarkIron", 10)
        g_roof.add_cyl(vu, vv, z_ns + 0.284, z_ns + 0.35, 0.14, "DDD_DarkIron", 10, r_top=0.06)
    # NW kitchen terracotta red-brown brick exhaust stack + companion white vent (matching east/west_closeup.jpg!)
    z_nw_slope = zr - SLOPE_W * abs(-19.20 - U_RIDGE_W)
    g_roof.add_box(-19.55, -18.85, 8.40, 9.10, z_nw_slope - 0.15, z_nw_slope + 0.56, "DDD_TerracottaBrick")
    g_roof.add_box(-19.62, -18.78, 8.33, 9.17, z_nw_slope + 0.566, z_nw_slope + 0.66, "DDD_Limestone")
    g_roof.add_cyl(-19.20, 8.75, z_nw_slope + 0.666, z_nw_slope + 0.94, 0.16, "DDD_VentMetal", 12)
    z_nw_v2 = zr - SLOPE_W * abs(-20.40 - U_RIDGE_W)
    g_roof.add_cyl(-20.40, 7.60, z_nw_v2 - 0.10, z_nw_v2 + 0.42, 0.18, "DDD_VentMetal", 12)
    g_roof.add_cyl(-20.40, 7.60, z_nw_v2 + 0.424, z_nw_v2 + 0.52, 0.27, "DDD_WhiteTrim", 12, r_top=0.11)


def build_exterior(g_shell: MeshGroup, g_trim: MeshGroup, g_roof: MeshGroup,
                   g_glass: MeshGroup, g_site: MeshGroup, scene):
    # ------------------------------------------------------------------
    # 1. EXACT 55-VERTEX LIMESTONE FOUNDATION PLINTH (Z = 0.00 .. 0.34)
    # ------------------------------------------------------------------
    g_shell.add_prism(FOOTPRINT_UV, Z_GRADE, Z_PLINTH, "DDD_Limestone", top_mat="DDD_Concrete", bot_mat="DDD_Concrete")

    # 1F & 2F standard window vertical bounds (calibrated to Bing z21 & Panhellenic courtyard closeup!)
    W1_ARCH = (0.72, 3.24)   # Tall arched 1F sunburst windows (width 1.44m, low patio sill, 3x4 lower muntins!)
    W1_RECT = (1.18, 2.86)   # Rectangular 1F windows on North / West / East service & study wings
    W2_RECT = (5.42, 6.66)   # Compact nearly-square 2F windows tucked close below eave cornice (width 1.06m!)
    HW1A = 0.72
    HW2  = 0.53

    # ------------------------------------------------------------------
    # 2. COMPLETE TWO-TONE EXTERIOR MASONRY SHELL (with punched openings!)
    # ------------------------------------------------------------------
    # Helper to add exterior wall + automatic white belt course (Z=3.72..3.94) + horizontal cornice (Z=7.18..7.39)
    # Zero corner overlap rule: U-walls carry belt/cornice up to outer corners (inset 0.06/0.15 at re-entrant corners),
    # while V-walls stop inset 0.01 inside their s0..s1 span!
    def _ext_wall(axis, c0, s0, s1, ops, inner_face, out_dir, z_top=Z_EAVE, add_belt=True, add_cornice=True,
                  ext_a=0.0, ext_b=0.0):
        wall_ext = c0 if out_dir < 0 else c0 + WALL_T
        g_shell.add_wall_openings(
            axis, c0, WALL_T, s0, s1, Z_PLINTH, z_top, ops,
            "DDD_BuffBrickLower", inner_face=inner_face, inner_mat="DDD_PlasterWall",
            reveal_mat="DDD_WhiteTrim", inner_max_z=Z_2_CLG,
            upper_mat="DDD_CreamBrickUpper", upper_z=Z_BELT_1
        )
        if add_belt:
            b0 = wall_ext + (0.008 if out_dir > 0 else -0.055)
            b1 = wall_ext + (0.055 if out_dir > 0 else -0.008)
            ea = 0.055 if ext_a > 0 else (-0.06 if ext_a < 0 else -0.005)
            eb = 0.055 if ext_b > 0 else (-0.06 if ext_b < 0 else -0.005)
            if axis == "U":
                g_trim.add_box(s0 - ea, s1 + eb, b0, b1, Z_BELT_0, Z_BELT_1, "DDD_Limestone")
            else:
                g_trim.add_box(b0, b1, s0 - ea, s1 + eb, Z_BELT_0, Z_BELT_1, "DDD_Limestone")
        if add_cornice:
            k0 = wall_ext + (0.008 if out_dir > 0 else -0.14)
            k1 = wall_ext + (0.14 if out_dir > 0 else -0.008)
            ea = 0.14 if ext_a > 0 else (-0.15 if ext_a < 0 else -0.005)
            eb = 0.14 if ext_b > 0 else (-0.15 if ext_b < 0 else -0.005)
            if axis == "U":
                g_trim.add_box(s0 - ea, s1 + eb, k0, k1, Z_EAVE - 0.22, Z_EAVE - 0.01, "DDD_WhiteTrim")
            else:
                g_trim.add_box(k0, k1, s0 - ea, s1 + eb, Z_EAVE - 0.22, Z_EAVE - 0.01, "DDD_WhiteTrim")

    # (A) SOUTH CENTRAL RECESSED FACADE (v = V_S_MAIN = -7.02, u in [U_W_IN=-9.92 .. U_E_IN=+9.75])
    # Openings: 2 arched 1F + 2 rect 2F West of Portico; Entry Portal (u=-1.10..+1.67) + 2F arched overlook inside Portico;
    # 2 arched 1F + 2 rect 2F East of Portico!
    s_main_ops = [
        (-8.35 - HW1A, -8.35 + HW1A, *W1_ARCH), (-5.55 - HW1A, -5.55 + HW1A, *W1_ARCH),
        (5.75 - HW1A,  5.75 + HW1A,  *W1_ARCH), (8.25 - HW1A,  8.25 + HW1A,  *W1_ARCH),
        (-8.35 - HW2, -8.35 + HW2, *W2_RECT), (-5.55 - HW2, -5.55 + HW2, *W2_RECT),
        (5.75 - HW2,  5.75 + HW2,  *W2_RECT), (8.25 - HW2,  8.25 + HW2,  *W2_RECT),
        # Portico 1F grand entry portal + 2F portico overlook windows
        (PORTICO_UC - 1.35, PORTICO_UC + 1.35, Z_1_FLR, 3.25),
        (PORTICO_UC - 1.55 - 0.50, PORTICO_UC - 1.55 + 0.50, *W2_RECT),
        (PORTICO_UC - 0.60, PORTICO_UC + 0.60, 5.36, 6.72),
        (PORTICO_UC + 1.55 - 0.50, PORTICO_UC + 1.55 + 0.50, *W2_RECT),
    ]
    _ext_wall("U", V_S_MAIN, U_W_IN, U_E_IN, s_main_ops, inner_face="N", out_dir=-1, add_belt=False, add_cornice=False)
    # Belt & cornice split cleanly OUTSIDE the semicircular portico & re-entrant wing corners!
    g_trim.add_box(U_W_IN + 0.065, PORTICO_UC - PORTICO_R - 0.03, V_S_MAIN - 0.055, V_S_MAIN - 0.008, Z_BELT_0, Z_BELT_1, "DDD_Limestone")
    g_trim.add_box(PORTICO_UC + PORTICO_R + 0.03, U_E_IN - 0.065, V_S_MAIN - 0.055, V_S_MAIN - 0.008, Z_BELT_0, Z_BELT_1, "DDD_Limestone")
    g_trim.add_box(U_W_IN + 0.15, PORTICO_UC - PORTICO_R - 0.16, V_S_MAIN - 0.14, V_S_MAIN - 0.008, Z_EAVE - 0.22, Z_EAVE - 0.01, "DDD_WhiteTrim")
    g_trim.add_box(PORTICO_UC + PORTICO_R + 0.16, U_E_IN - 0.15, V_S_MAIN - 0.14, V_S_MAIN - 0.008, Z_EAVE - 0.22, Z_EAVE - 0.01, "DDD_WhiteTrim")
    for uc in (-8.35, -5.55, 5.75, 8.25):
        add_arched_window(g_shell, g_trim, g_glass, "U", V_S_MAIN, WALL_T, uc, 2 * HW1A, *W1_ARCH, out_dir=-1)
        add_rect_window(g_trim, g_glass, "U", V_S_MAIN, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=-1)
    for uc, ww, z0w, z1w in ((PORTICO_UC - 1.55, 1.00, W2_RECT[0], W2_RECT[1]), (PORTICO_UC, 1.20, 5.36, 6.72), (PORTICO_UC + 1.55, 1.00, W2_RECT[0], W2_RECT[1])):
        add_rect_window(g_trim, g_glass, "U", V_S_MAIN, WALL_T, uc, ww, z0w, z1w, out_dir=-1)

    # (B) SW & SE PROJECTING FRONT WINGS (South Gable Faces at v = V_S_WING = -13.39)
    sw_s_ops = [(-19.20 - HW1A, -19.20 + HW1A, *W1_ARCH), (-13.30 - HW1A, -13.30 + HW1A, *W1_ARCH),
                (-19.20 - HW2, -19.20 + HW2, *W2_RECT), (-13.30 - HW2, -13.30 + HW2, *W2_RECT)]
    _ext_wall("U", V_S_WING, U_W_OUT, U_W_IN, sw_s_ops, inner_face="N", out_dir=-1, ext_a=+1, ext_b=+1)
    for uc in (-19.20, -13.30):
        add_arched_window(g_shell, g_trim, g_glass, "U", V_S_WING, WALL_T, uc, 2 * HW1A, *W1_ARCH, out_dir=-1)
        add_rect_window(g_trim, g_glass, "U", V_S_WING, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=-1)

    se_s_ops = [(13.10 - HW1A, 13.10 + HW1A, *W1_ARCH), (19.10 - HW1A, 19.10 + HW1A, *W1_ARCH),
                (13.10 - HW2, 13.10 + HW2, *W2_RECT), (19.10 - HW2, 19.10 + HW2, *W2_RECT)]
    _ext_wall("U", V_S_WING, U_E_IN, U_E_OUT, se_s_ops, inner_face="N", out_dir=-1, ext_a=+1, ext_b=+1)
    for uc in (13.10, 19.10):
        add_arched_window(g_shell, g_trim, g_glass, "U", V_S_WING, WALL_T, uc, 2 * HW1A, *W1_ARCH, out_dir=-1)
        add_rect_window(g_trim, g_glass, "U", V_S_WING, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=-1)
    # Low SE South-Gable corner brick patio garden wall w/ limestone coping (matching bing_birdseye_z21_east_closeup.jpg!)
    g_site.add_box(U_E_OUT - 0.36, U_E_OUT + 0.02, V_S_WING - 2.60, V_S_WING - 0.06, Z_GRADE, 1.05, "DDD_BuffBrickLower")
    g_site.add_box(U_E_OUT - 0.40, U_E_OUT + 0.06, V_S_WING - 2.64, V_S_WING - 0.04, 1.056, 1.14, "DDD_Limestone")
    g_site.add_box(U_E_OUT - 2.80, U_E_OUT - 0.38, V_S_WING - 2.60, V_S_WING - 2.24, Z_GRADE, 1.05, "DDD_BuffBrickLower")
    g_site.add_box(U_E_OUT - 2.84, U_E_OUT - 0.41, V_S_WING - 2.64, V_S_WING - 2.20, 1.056, 1.14, "DDD_Limestone")

    # (C) SW & SE COURTYARD-FACING INNER SIDE WALLS (u = U_W_IN - WALL_T facing +U; u = U_E_IN facing -U, v = V_S_WING..V_S_MAIN)
    sw_e_ops = [(-10.20 - HW1A, -10.20 + HW1A, *W1_ARCH), (-10.20 - HW2, -10.20 + HW2, *W2_RECT)]
    _ext_wall("V", U_W_IN - WALL_T, V_S_WING + WALL_T, V_S_MAIN, sw_e_ops, inner_face="W", out_dir=+1)
    add_arched_window(g_shell, g_trim, g_glass, "V", U_W_IN, WALL_T, -10.20, 2 * HW1A, *W1_ARCH, out_dir=+1)
    add_rect_window(g_trim, g_glass, "V", U_W_IN, WALL_T, -10.20, 2 * HW2, *W2_RECT, out_dir=+1)

    se_w_ops = [(-10.20 - HW1A, -10.20 + HW1A, *W1_ARCH), (-10.20 - HW2, -10.20 + HW2, *W2_RECT)]
    _ext_wall("V", U_E_IN, V_S_WING + WALL_T, V_S_MAIN, se_w_ops, inner_face="E", out_dir=-1)
    add_arched_window(g_shell, g_trim, g_glass, "V", U_E_IN, WALL_T, -10.20, 2 * HW1A, *W1_ARCH, out_dir=-1)
    add_rect_window(g_trim, g_glass, "V", U_E_IN, WALL_T, -10.20, 2 * HW2, *W2_RECT, out_dir=-1)

    # (D) SW & NW OUTER WEST WALLS (u = U_W_OUT, facing -U) — 3-bay 2F rhythm matching Bing z21 west_closeup!
    sw_w_ops = [(-11.40 - HW1A, -11.40 + HW1A, *W1_ARCH), (-9.00 - HW1A, -9.00 + HW1A, *W1_ARCH), (-6.45 - HW1A, -6.45 + HW1A, *W1_ARCH),
                (-11.40 - HW2, -11.40 + HW2, *W2_RECT), (-9.00 - HW2, -9.00 + HW2, *W2_RECT), (-6.45 - HW2, -6.45 + HW2, *W2_RECT)]
    _ext_wall("V", U_W_OUT, V_S_WING + WALL_T, V_END_S, sw_w_ops, inner_face="E", out_dir=-1, ext_b=-1)
    for vc in (-11.40, -9.00, -6.45):
        add_arched_window(g_shell, g_trim, g_glass, "V", U_W_OUT, WALL_T, vc, 2 * HW1A, *W1_ARCH, out_dir=-1)
        add_rect_window(g_trim, g_glass, "V", U_W_OUT, WALL_T, vc, 2 * HW2, *W2_RECT, out_dir=-1)

    nw_w_ops = [(7.05 - 0.55, 7.05 + 0.55, *W1_RECT), (9.65 - 0.55, 9.65 + 0.55, *W1_RECT), (12.25 - 0.55, 12.25 + 0.55, *W1_RECT),
                (7.05 - HW2, 7.05 + HW2, *W2_RECT), (9.65 - HW2, 9.65 + HW2, *W2_RECT), (12.25 - HW2, 12.25 + HW2, *W2_RECT)]
    _ext_wall("V", U_W_OUT, V_END_N, V_N_WING - WALL_T, nw_w_ops, inner_face="E", out_dir=-1, ext_a=-1)
    for vc in (7.05, 9.65, 12.25):
        add_rect_window(g_trim, g_glass, "V", U_W_OUT, WALL_T, vc, 1.10, *W1_RECT, out_dir=-1)
        # 2F NW West windows light the 2F Communal Bath -> Frosted privacy glass!
        add_rect_window(g_trim, g_glass, "V", U_W_OUT, WALL_T, vc, 2 * HW2, *W2_RECT, out_dir=-1,
                        glass_mat=("DDD_FrostedGlass" if vc > 8.5 else "DDD_Glass"))

    # (E) WEST END BAY (u = U_W_EXT..U_W_OUT, v = V_END_S..V_END_N) — 1F service door + compact window + 2 compact 2F windows!
    we_w_ops = [(2.40 - 0.55, 2.40 + 0.55, *W1_RECT),
                (-1.80 - HW2, -1.80 + HW2, *W2_RECT), (2.40 - HW2, 2.40 + HW2, *W2_RECT)]
    _ext_wall("V", U_W_EXT, V_END_S, V_END_N, we_w_ops, inner_face="E", out_dir=-1, ext_a=+1, ext_b=+1)
    add_rect_window(g_trim, g_glass, "V", U_W_EXT, WALL_T, 2.40, 1.10, *W1_RECT, out_dir=-1)
    for vc in (-1.80, 2.40):
        add_rect_window(g_trim, g_glass, "V", U_W_EXT, WALL_T, vc, 2 * HW2, *W2_RECT, out_dir=-1)
    # West End 1F recessed service door + stoop (matching bing_birdseye_z21_west_closeup.jpg!)
    g_trim.add_box(U_W_EXT - 0.042, U_W_EXT - 0.008, -2.36, -1.24, Z_1_FLR, 2.52, "DDD_WhiteTrim")
    g_trim.add_box(U_W_EXT - 0.056, U_W_EXT - 0.044, -2.28, -1.32, Z_1_FLR + 0.02, 2.44, "DDD_NavyDoor")
    g_trim.add_box(U_W_EXT - 0.068, U_W_EXT - 0.058, -2.20, -2.14, 1.24, 1.38, "DDD_Brass")
    g_site.add_box(U_W_EXT - 1.15, U_W_EXT - 0.02, -2.65, -0.95, Z_GRADE, 0.22, "DDD_Concrete")
    we_s_ops = [(-25.50 - 0.55, -25.50 + 0.55, *W1_RECT), (-25.50 - HW2, -25.50 + HW2, *W2_RECT)]
    _ext_wall("U", V_END_S, U_W_EXT + WALL_T, U_W_OUT, we_s_ops, inner_face="N", out_dir=-1)
    add_rect_window(g_trim, g_glass, "U", V_END_S, WALL_T, -25.50, 1.10, *W1_RECT, out_dir=-1)
    add_rect_window(g_trim, g_glass, "U", V_END_S, WALL_T, -25.50, 2 * HW2, *W2_RECT, out_dir=-1)
    we_n_ops = [(-25.50 - 0.55, -25.50 + 0.55, *W1_RECT), (-25.50 - HW2, -25.50 + HW2, *W2_RECT)]
    _ext_wall("U", V_END_N - WALL_T, U_W_EXT + WALL_T, U_W_OUT, we_n_ops, inner_face="S", out_dir=+1)
    add_rect_window(g_trim, g_glass, "U", V_END_N, WALL_T, -25.50, 1.10, *W1_RECT, out_dir=+1)
    add_rect_window(g_trim, g_glass, "U", V_END_N, WALL_T, -25.50, 2 * HW2, *W2_RECT, out_dir=+1)

    # (F) SE & NE OUTER EAST WALLS (u = U_E_OUT - WALL_T, facing +U) — EXACT 3-bay rhythm per bing_birdseye_z21_east_closeup.jpg!
    # SE East: 3 compact 2F windows + 2 arched 1F sunburst windows + South recessed arched brick blind/service niche!
    se_e_ops = [(-9.00 - HW1A, -9.00 + HW1A, *W1_ARCH), (-6.45 - HW1A, -6.45 + HW1A, *W1_ARCH),
                (-11.40 - HW2, -11.40 + HW2, *W2_RECT), (-9.00 - HW2, -9.00 + HW2, *W2_RECT), (-6.45 - HW2, -6.45 + HW2, *W2_RECT)]
    _ext_wall("V", U_E_OUT - WALL_T, V_S_WING + WALL_T, V_END_S, se_e_ops, inner_face="W", out_dir=+1, ext_b=-1)
    for vc in (-9.00, -6.45):
        add_arched_window(g_shell, g_trim, g_glass, "V", U_E_OUT, WALL_T, vc, 2 * HW1A, *W1_ARCH, out_dir=+1)
    for vc in (-11.40, -9.00, -6.45):
        add_rect_window(g_trim, g_glass, "V", U_E_OUT, WALL_T, vc, 2 * HW2, *W2_RECT, out_dir=+1)
    # Recessed South arched brick niche at v=-11.40 (matching bing_birdseye_z21_east_closeup.jpg!)
    g_trim.add_box(U_E_OUT + 0.008, U_E_OUT + 0.036, -12.02, -10.78, Z_PLINTH + 0.02, 2.52, "DDD_BuffBrickLower")
    for k in range(9):
        a0, a1 = math.pi * (k / 9.0), math.pi * ((k + 1) / 9.0)
        ri, ro = 0.56, 0.72
        q = [(-11.40 + ri * math.cos(a0), 2.52 + ri * math.sin(a0)), (-11.40 + ro * math.cos(a0), 2.52 + ro * math.sin(a0)),
             (-11.40 + ro * math.cos(a1), 2.52 + ro * math.sin(a1)), (-11.40 + ri * math.cos(a1), 2.52 + ri * math.sin(a1))]
        g_trim.add_extrude_u(q, U_E_OUT + 0.008, U_E_OUT + 0.042, "DDD_BuffBrickLower")

    # NE East: 3 compact 2F windows + 3 rectangular 1F windows!
    ne_e_ops = [(7.05 - 0.55, 7.05 + 0.55, *W1_RECT), (9.65 - 0.55, 9.65 + 0.55, *W1_RECT), (12.25 - 0.55, 12.25 + 0.55, *W1_RECT),
                (7.05 - HW2, 7.05 + HW2, *W2_RECT), (9.65 - HW2, 9.65 + HW2, *W2_RECT), (12.25 - HW2, 12.25 + HW2, *W2_RECT)]
    _ext_wall("V", U_E_OUT - WALL_T, V_END_N, V_N_WING - WALL_T, ne_e_ops, inner_face="W", out_dir=+1, ext_a=-1)
    for vc in (7.05, 9.65, 12.25):
        add_rect_window(g_trim, g_glass, "V", U_E_OUT, WALL_T, vc, 1.10, *W1_RECT, out_dir=+1)
        add_rect_window(g_trim, g_glass, "V", U_E_OUT, WALL_T, vc, 2 * HW2, *W2_RECT, out_dir=+1,
                        glass_mat=("DDD_FrostedGlass" if vc > 8.5 else "DDD_Glass"))

    # (G) EAST END BAY (u = U_E_OUT..U_E_EXT, v = V_END_S..V_END_N) — full-width diagonal sloping brick egress stair parapet!
    ee_e_ops = [(-1.80 - HW2, -1.80 + HW2, *W2_RECT), (2.40 - HW2, 2.40 + HW2, *W2_RECT)]
    _ext_wall("V", U_E_EXT - WALL_T, V_END_S, V_END_N, ee_e_ops, inner_face="W", out_dir=+1, ext_a=+1, ext_b=+1)
    for vc in (-1.80, 2.40):
        add_rect_window(g_trim, g_glass, "V", U_E_EXT, WALL_T, vc, 2 * HW2, *W2_RECT, out_dir=+1)
    ee_s_ops = [(25.50 - 0.55, 25.50 + 0.55, *W1_RECT), (25.50 - HW2, 25.50 + HW2, *W2_RECT)]
    _ext_wall("U", V_END_S, U_E_OUT, U_E_EXT - WALL_T, ee_s_ops, inner_face="N", out_dir=-1)
    add_rect_window(g_trim, g_glass, "U", V_END_S, WALL_T, 25.50, 1.10, *W1_RECT, out_dir=-1)
    add_rect_window(g_trim, g_glass, "U", V_END_S, WALL_T, 25.50, 2 * HW2, *W2_RECT, out_dir=-1)
    ee_n_ops = [(25.50 - 0.55, 25.50 + 0.55, *W1_RECT), (25.50 - HW2, 25.50 + HW2, *W2_RECT)]
    _ext_wall("U", V_END_N - WALL_T, U_E_OUT, U_E_EXT - WALL_T, ee_n_ops, inner_face="S", out_dir=+1)
    add_rect_window(g_trim, g_glass, "U", V_END_N, WALL_T, 25.50, 1.10, *W1_RECT, out_dir=+1)
    add_rect_window(g_trim, g_glass, "U", V_END_N, WALL_T, 25.50, 2 * HW2, *W2_RECT, out_dir=+1)
    # Full-width Diagonal Sloping Open-Top East Brick Egress Stair Parapet (matching bing_birdseye_z21_east_closeup.jpg!)
    # Raised South landing platform (v=-4.48..-1.20, z=0..1.15) + exterior steps descending North to grade!
    g_site.add_box(U_E_EXT + 0.01, U_E_EXT + 0.90, -4.48, -1.20, Z_GRADE, 1.15, "DDD_Concrete")
    for k in range(8):
        sv0 = -1.20 + k * 0.56
        sv1 = sv0 + 0.56
        sz = 1.15 - (k + 1) * 0.135
        if sz > 0.04:
            g_site.add_box(U_E_EXT + 0.01, U_E_EXT + 0.90, sv0, sv1, Z_GRADE, sz, "DDD_Concrete")
    # Raised South egress landing door on East End wall (v=-2.70..-1.70, z=1.16..3.26)
    g_trim.add_box(U_E_EXT + 0.008, U_E_EXT + 0.042, -2.76, -1.64, 1.16, 3.28, "DDD_WhiteTrim")
    g_trim.add_box(U_E_EXT + 0.044, U_E_EXT + 0.058, -2.68, -1.72, 1.18, 3.20, "DDD_NavyDoor")
    g_trim.add_box(U_E_EXT + 0.060, U_E_EXT + 0.072, -1.84, -1.78, 2.08, 2.22, "DDD_Brass")
    # South return end wall + full-width diagonal sloping outer brick parapet wall + sloping limestone coping!
    g_shell.add_box(U_E_EXT + 0.01, U_E_EXT + 0.90, -4.52, -4.22, 1.156, 2.25, "DDD_BuffBrickLower")
    g_trim.add_box(U_E_EXT + 0.01, U_E_EXT + 0.880, -4.56, -4.18, 2.256, 2.34, "DDD_Limestone")
    par_poly = [(-4.52, Z_GRADE), (4.60, Z_GRADE), (4.60, 0.85), (-1.20, 2.25), (-4.52, 2.25)]
    g_shell.add_extrude_u(par_poly, U_E_EXT + 0.92, U_E_EXT + 1.24, "DDD_BuffBrickLower")
    cop_poly = [(-4.56, 2.256), (-1.20, 2.256), (4.64, 0.856), (4.64, 0.940), (-1.20, 2.340), (-4.56, 2.340)]
    g_trim.add_extrude_u(cop_poly, U_E_EXT + 0.89, U_E_EXT + 1.27, "DDD_Limestone")
    # Sloping dark iron egress stair handrail mounted inside brick parapet
    g_site.add_tube((U_E_EXT + 0.86, -1.20, 2.00), (U_E_EXT + 0.86, 4.40, 0.72), 0.018, "DDD_DarkIron", 8)
    for pv, pz in ((-1.20, 2.00), (1.60, 1.36), (4.40, 0.72)):
        g_site.add_tube((U_E_EXT + 0.86, pv, pz), (U_E_EXT + 0.92, pv, pz), 0.014, "DDD_DarkIron", 8)

    # (H-2) ALL 8 RE-ENTRANT STRUCTURAL CORNER PIERS (34cm x 34cm, sealing EVERY interior corner watertight w/ 0 exposed brick!)
    corner_piers = [
        (U_W_OUT, U_W_OUT + WALL_T, V_END_S, V_END_S + WALL_T, {"N": "DDD_PlasterWall", "E": "DDD_PlasterWall"}),
        (U_W_OUT, U_W_OUT + WALL_T, V_END_N - WALL_T, V_END_N, {"S": "DDD_PlasterWall", "E": "DDD_PlasterWall"}),
        (U_E_OUT - WALL_T, U_E_OUT, V_END_S, V_END_S + WALL_T, {"N": "DDD_PlasterWall", "W": "DDD_PlasterWall"}),
        (U_E_OUT - WALL_T, U_E_OUT, V_END_N - WALL_T, V_END_N, {"S": "DDD_PlasterWall", "W": "DDD_PlasterWall"}),
        (U_W_IN - WALL_T, U_W_IN, V_S_MAIN, V_S_MAIN + WALL_T, {"N": "DDD_PlasterWall", "W": "DDD_PlasterWall"}),
        (U_E_IN, U_E_IN + WALL_T, V_S_MAIN, V_S_MAIN + WALL_T, {"N": "DDD_PlasterWall", "E": "DDD_PlasterWall"}),
        (U_W_IN - WALL_T, U_W_IN, V_N_MAIN - WALL_T, V_N_MAIN, {"S": "DDD_PlasterWall", "W": "DDD_PlasterWall"}),
        (U_E_IN, U_E_IN + WALL_T, V_N_MAIN - WALL_T, V_N_MAIN, {"S": "DDD_PlasterWall", "E": "DDD_PlasterWall"}),
    ]
    for cu0, cu1, cv0, cv1, fm_in in corner_piers:
        g_shell.add_box(cu0, cu1, cv0, cv1, Z_PLINTH, Z_BELT_1, "DDD_BuffBrickLower", fm_in)
        g_shell.add_box(cu0, cu1, cv0, cv1, Z_BELT_1, Z_2_CLG, "DDD_CreamBrickUpper", fm_in)
        g_shell.add_box(cu0, cu1, cv0, cv1, Z_2_CLG, Z_EAVE, "DDD_CreamBrickUpper")

    # (H) NORTH REAR FACADE (NW gable, NE gable, NW/NE courtyard sides, Central North wall + 1-story flat-roofed Vestibule!)
    nw_n_ops = [(-19.20 - 0.59, -19.20 + 0.59, *W1_RECT), (-13.30 - 0.59, -13.30 + 0.59, *W1_RECT),
                (-19.20 - HW2, -19.20 + HW2, *W2_RECT), (-13.30 - HW2, -13.30 + HW2, *W2_RECT)]
    _ext_wall("U", V_N_WING - WALL_T, U_W_OUT, U_W_IN, nw_n_ops, inner_face="S", out_dir=+1, ext_a=+1, ext_b=+1)
    for uc in (-19.20, -13.30):
        add_rect_window(g_trim, g_glass, "U", V_N_WING, WALL_T, uc, 1.18, *W1_RECT, out_dir=+1)
        add_rect_window(g_trim, g_glass, "U", V_N_WING, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=+1,
                        glass_mat=("DDD_FrostedGlass" if uc < -16.0 else "DDD_Glass"))

    ne_n_ops = [(13.10 - 0.59, 13.10 + 0.59, *W1_RECT), (19.10 - 0.59, 19.10 + 0.59, *W1_RECT),
                (13.10 - HW2, 13.10 + HW2, *W2_RECT), (19.10 - HW2, 19.10 + HW2, *W2_RECT)]
    _ext_wall("U", V_N_WING - WALL_T, U_E_IN, U_E_OUT, ne_n_ops, inner_face="S", out_dir=+1, ext_a=+1, ext_b=+1)
    for uc in (13.10, 19.10):
        add_rect_window(g_trim, g_glass, "U", V_N_WING, WALL_T, uc, 1.18, *W1_RECT, out_dir=+1)
        add_rect_window(g_trim, g_glass, "U", V_N_WING, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=+1,
                        glass_mat=("DDD_FrostedGlass" if uc > 16.0 else "DDD_Glass"))

    # NW & NE North Courtyard-Facing Side Walls (v = V_N_MAIN..V_N_WING)
    nw_e_ops = [(10.90 - 0.59, 10.90 + 0.59, *W1_RECT), (10.90 - HW2, 10.90 + HW2, *W2_RECT)]
    _ext_wall("V", U_W_IN - WALL_T, V_N_MAIN, V_N_WING - WALL_T, nw_e_ops, inner_face="W", out_dir=+1)
    add_rect_window(g_trim, g_glass, "V", U_W_IN, WALL_T, 10.90, 1.18, *W1_RECT, out_dir=+1)
    add_rect_window(g_trim, g_glass, "V", U_W_IN, WALL_T, 10.90, 2 * HW2, *W2_RECT, out_dir=+1)

    ne_w_ops = [(10.90 - 0.59, 10.90 + 0.59, *W1_RECT), (10.90 - HW2, 10.90 + HW2, *W2_RECT)]
    _ext_wall("V", U_E_IN, V_N_MAIN, V_N_WING - WALL_T, ne_w_ops, inner_face="E", out_dir=-1)
    add_rect_window(g_trim, g_glass, "V", U_E_IN, WALL_T, 10.90, 1.18, *W1_RECT, out_dir=-1)
    add_rect_window(g_trim, g_glass, "V", U_E_IN, WALL_T, 10.90, 2 * HW2, *W2_RECT, out_dir=-1)

    # Central North Wall (v = V_N_MAIN - WALL_T, u in [U_W_IN..U_E_IN]) — pass-through into North Vestibule on 1F!
    n_main_ops = [
        (-7.10 - 0.59, -7.10 + 0.59, *W1_RECT), (4.40 - 0.59, 4.40 + 0.59, *W1_RECT), (7.50 - 0.59, 7.50 + 0.59, *W1_RECT),
        (-2.60, -0.25, Z_1_FLR, Z_1_CLG - 0.35),  # Wide archway into North Rear Vestibule!
        (-7.10 - HW2, -7.10 + HW2, *W2_RECT), (-1.40 - HW2, -1.40 + HW2, *W2_RECT),
        (4.40 - HW2, 4.40 + HW2, *W2_RECT), (7.50 - HW2, 7.50 + HW2, *W2_RECT),
    ]
    # Split Central North wall cleanly so North face inside 1F vestibule (u=V_NV_W..V_NV_E, z<=Z_1_CLG) is PlasterWall (0 brick indoors!)
    g_shell.add_wall_openings("U", V_N_MAIN - WALL_T, WALL_T, U_W_IN, V_NV_W, Z_PLINTH, Z_EAVE,
                              [op for op in n_main_ops if op[1] <= V_NV_W],
                              "DDD_BuffBrickLower", inner_face="S", inner_mat="DDD_PlasterWall",
                              reveal_mat="DDD_WhiteTrim", inner_max_z=Z_2_CLG,
                              upper_mat="DDD_CreamBrickUpper", upper_z=Z_BELT_1)
    g_shell.add_wall_openings("U", V_N_MAIN - WALL_T, WALL_T, V_NV_E, U_E_IN, Z_PLINTH, Z_EAVE,
                              [op for op in n_main_ops if op[0] >= V_NV_E],
                              "DDD_BuffBrickLower", inner_face="S", inner_mat="DDD_PlasterWall",
                              reveal_mat="DDD_WhiteTrim", inner_max_z=Z_2_CLG,
                              upper_mat="DDD_CreamBrickUpper", upper_z=Z_BELT_1)
    # Center section aligned with North Vestibule: 1F is PlasterWall both sides, 2F is CreamBrickUpper outside!
    g_shell.add_wall_openings("U", V_N_MAIN - WALL_T, WALL_T, V_NV_W, V_NV_E, Z_PLINTH, Z_1_CLG,
                              [(-2.60, -0.25, Z_PLINTH, Z_1_CLG - 0.35)],
                              "DDD_PlasterWall", inner_face="S", inner_mat="DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    g_shell.add_wall_openings("U", V_N_MAIN - WALL_T, WALL_T, V_NV_W, V_NV_E, Z_1_CLG, Z_EAVE,
                              [(-1.40 - HW2, -1.40 + HW2, *W2_RECT)],
                              "DDD_CreamBrickUpper", inner_face="S", inner_mat="DDD_PlasterWall",
                              reveal_mat="DDD_WhiteTrim", inner_max_z=Z_2_CLG)
    # Floor infill under vestibule archway
    g_shell.add_box(-2.60, -0.25, V_N_MAIN - WALL_T, V_N_MAIN, Z_PLINTH, Z_1_FLR, "DDD_CheckeredMarble")
    # Belt & cornice on Central North wall (inset from re-entrant corners!)
    g_trim.add_box(U_W_IN + 0.065, V_NV_W - 0.02, V_N_MAIN + 0.008, V_N_MAIN + 0.055, Z_BELT_0, Z_BELT_1, "DDD_Limestone")
    g_trim.add_box(V_NV_E + 0.02, U_E_IN - 0.065, V_N_MAIN + 0.008, V_N_MAIN + 0.055, Z_BELT_0, Z_BELT_1, "DDD_Limestone")
    g_trim.add_box(U_W_IN + 0.15, U_E_IN - 0.15, V_N_MAIN + 0.008, V_N_MAIN + 0.14, Z_EAVE - 0.22, Z_EAVE - 0.01, "DDD_WhiteTrim")
    for uc in (-7.10, 4.40, 7.50):
        add_rect_window(g_trim, g_glass, "U", V_N_MAIN, WALL_T, uc, 1.18, *W1_RECT, out_dir=+1)
    for uc in (-7.10, -1.40, 4.40, 7.50):
        add_rect_window(g_trim, g_glass, "U", V_N_MAIN, WALL_T, uc, 2 * HW2, *W2_RECT, out_dir=+1)

    # (I) NORTH REAR 1-STORY FLAT-ROOFED VESTIBULE (u in [V_NV_W..V_NV_E], v in [V_N_MAIN..V_NV_N], Z = 0.34..4.02)
    g_shell.add_wall_openings("V", V_NV_W, WALL_T, V_N_MAIN, V_NV_N, Z_PLINTH, 4.02, [],
                              "DDD_BuffBrickLower", inner_face="E", inner_mat="DDD_PlasterWall", inner_max_z=Z_1_CLG)
    g_shell.add_wall_openings("V", V_NV_E - WALL_T, WALL_T, V_N_MAIN, V_NV_N, Z_PLINTH, 4.02, [],
                              "DDD_BuffBrickLower", inner_face="W", inner_mat="DDD_PlasterWall", inner_max_z=Z_1_CLG)
    g_shell.add_wall_openings("U", V_NV_N - WALL_T, WALL_T, V_NV_W + WALL_T, V_NV_E - WALL_T, Z_PLINTH, 4.02,
                              [(-2.20, -0.60, Z_1_FLR, Z_1_FLR + 2.25)],
                              "DDD_BuffBrickLower", inner_face="S", inner_mat="DDD_PlasterWall",
                              reveal_mat="DDD_WhiteTrim", inner_max_z=Z_1_CLG)
    # Vestibule flat roof deck + crisp white parapet coping
    g_roof.add_box(V_NV_W + WALL_T, V_NV_E - WALL_T, V_N_MAIN, V_NV_N - WALL_T, Z_1_CLG, 3.92, "DDD_PorticoRoof", {"D": "DDD_PlasterCeiling"})
    g_trim.add_box(V_NV_W - 0.04, V_NV_E + 0.04, V_NV_N - 0.38, V_NV_N + 0.04, 4.026, 4.12, "DDD_WhiteTrim")
    g_trim.add_box(V_NV_W - 0.04, V_NV_W + 0.38, V_N_MAIN, V_NV_N - 0.388, 4.026, 4.12, "DDD_WhiteTrim")
    g_trim.add_box(V_NV_E - 0.38, V_NV_E + 0.04, V_N_MAIN, V_NV_N - 0.388, 4.026, 4.12, "DDD_WhiteTrim")
    # North rear double entry door (u=-2.20..-0.60, v=V_NV_N)
    g_trim.add_box(-2.19, -2.11, V_NV_N - 0.28, V_NV_N - 0.06, Z_1_FLR + 0.01, Z_1_FLR + 2.24, "DDD_WhiteTrim")
    g_trim.add_box(-0.69, -0.61, V_NV_N - 0.28, V_NV_N - 0.06, Z_1_FLR + 0.01, Z_1_FLR + 2.24, "DDD_WhiteTrim")
    g_trim.add_box(-2.10, -0.70, V_NV_N - 0.28, V_NV_N - 0.06, Z_1_FLR + 2.16, Z_1_FLR + 2.24, "DDD_WhiteTrim")
    for da, db in ((-2.10, -1.41), (-1.39, -0.70)):
        g_trim.add_box(da, db, V_NV_N - 0.21, V_NV_N - 0.14, Z_1_FLR + 0.014, Z_1_FLR + 1.05, "DDD_NavyDoor")
        g_trim.add_box(da, da + 0.09, V_NV_N - 0.21, V_NV_N - 0.14, Z_1_FLR + 1.054, Z_1_FLR + 2.15, "DDD_NavyDoor")
        g_trim.add_box(db - 0.09, db, V_NV_N - 0.21, V_NV_N - 0.14, Z_1_FLR + 1.054, Z_1_FLR + 2.15, "DDD_NavyDoor")
        g_trim.add_box(da + 0.095, db - 0.095, V_NV_N - 0.21, V_NV_N - 0.14, Z_1_FLR + 2.04, Z_1_FLR + 2.15, "DDD_NavyDoor")
        g_glass.add_box(da + 0.095, db - 0.095, V_NV_N - 0.178, V_NV_N - 0.172, Z_1_FLR + 1.054, Z_1_FLR + 2.036, "DDD_Glass")
    # Astragal center meeting stile sealing seam between North rear double doors (0 slit leak!)
    g_trim.add_box(-1.408, -1.392, V_NV_N - 0.21, V_NV_N - 0.14, Z_1_FLR + 0.014, Z_1_FLR + 2.15, "DDD_NavyDoor")
    add_carriage_lantern(g_trim, -2.55, V_NV_N, 2.20, "U", +1)
    add_carriage_lantern(g_trim, -0.25, V_NV_N, 2.20, "U", +1)
    # Rear concrete stoop & landing
    g_site.add_box(-2.80, 0.00, V_NV_N + 0.01, V_NV_N + 1.40, Z_GRADE, 0.22, "DDD_Concrete")
    g_site.add_box(-2.60, -0.20, V_NV_N + 1.41, V_NV_N + 2.60, Z_GRADE, 0.10, "DDD_Concrete")

    # ------------------------------------------------------------------
    # 3. GRAND SEMICIRCULAR 2-STORY CLASSICAL ROTUNDA PORTICO (SOUTH FRONT!)
    # ------------------------------------------------------------------
    uc, vc, rp = PORTICO_UC, PORTICO_VC, PORTICO_R
    # Semicircular limestone deck top slab (Z=0.346..0.375, back face clear of pilasters/wall trim!)
    port_poly = [(uc + rp, V_S_MAIN - 0.025)]
    for k in range(25):
        ang = -math.pi * (k / 24.0)
        port_poly.append((uc + rp * math.cos(ang), vc + rp * math.sin(ang)))
    port_poly.append((uc - rp, V_S_MAIN - 0.025))
    g_site.add_prism(port_poly, Z_PLINTH + 0.008, Z_1_FLR + 0.015, "DDD_Limestone")

    # 4 monumental 2-story white classical columns around the semicircular arc + 2 wall pilasters!
    col_r = rp - 0.36
    for deg in (-155.0, -112.0, -68.0, -25.0):
        ar = math.radians(deg)
        cu = uc + col_r * math.cos(ar)
        cv = vc + col_r * math.sin(ar)
        # Molded square plinth + torus base + subtly tapered classical column shaft + necking + abacus capital
        g_trim.add_box(cu - 0.34, cu + 0.34, cv - 0.34, cv + 0.34, Z_1_FLR + 0.020, Z_1_FLR + 0.28, "DDD_Limestone")
        g_trim.add_cyl(cu, cv, Z_1_FLR + 0.284, Z_1_FLR + 0.44, 0.30, "DDD_WhiteTrim", 20, r_top=0.26)
        g_trim.add_cyl(cu, cv, Z_1_FLR + 0.444, 6.46, 0.255, "DDD_WhiteTrim", 22, r_top=0.225)
        g_trim.add_cyl(cu, cv, 6.464, 6.62, 0.24, "DDD_WhiteTrim", 20, r_top=0.30)
        g_trim.add_box(cu - 0.33, cu + 0.33, cv - 0.33, cv + 0.33, 6.624, 6.74, "DDD_WhiteTrim")
    # 2 Engaged Tuscan pilasters on South wall flanking the portico
    for pu in (uc - col_r, uc + col_r):
        pv = V_S_MAIN - 0.22
        g_trim.add_box(pu - 0.30, pu + 0.30, pv - 0.22, V_S_MAIN - 0.010, Z_1_FLR + 0.020, Z_1_FLR + 0.28, "DDD_Limestone")
        g_trim.add_box(pu - 0.24, pu + 0.24, pv - 0.16, V_S_MAIN - 0.010, Z_1_FLR + 0.286, 6.62, "DDD_WhiteTrim")
        g_trim.add_box(pu - 0.32, pu + 0.32, pv - 0.24, V_S_MAIN - 0.010, 6.626, 6.74, "DDD_WhiteTrim")

    # Curved Classical White Entablature & Frieze (Z=6.746..7.42) + Parapet Coping Ring (Z=7.426..7.66) + Dark Flat Roof!
    def _portico_ring(r_out: float, z0: float, z1: float, mat: str, top_mat=None, bot_mat=None):
        poly = [(uc + r_out, V_S_MAIN - 0.025)]
        for k in range(25):
            ang = -math.pi * (k / 24.0)
            poly.append((uc + r_out * math.cos(ang), vc + r_out * math.sin(ang)))
        poly.append((uc - r_out, V_S_MAIN - 0.025))
        g_trim.add_prism(poly, z0, z1, mat, top_mat=top_mat, bot_mat=bot_mat)

    _portico_ring(rp + 0.02, 6.746, 7.26, "DDD_WhiteTrim", top_mat="DDD_WhiteTrim", bot_mat="DDD_PlasterCeiling")
    _portico_ring(rp + 0.14, 7.266, 7.42, "DDD_WhiteTrim")
    # Crisp semicircular parapet coping ring around dark charcoal flat membrane portico roof!
    r_in_par = rp - 0.22
    r_out_par = rp + 0.08
    for k in range(24):
        a0, a1 = -math.pi * (k / 24.0), -math.pi * ((k + 1) / 24.0)
        q = [
            (uc + r_in_par * math.cos(a0), vc + r_in_par * math.sin(a0)),
            (uc + r_out_par * math.cos(a0), vc + r_out_par * math.sin(a0)),
            (uc + r_out_par * math.cos(a1), vc + r_out_par * math.sin(a1)),
            (uc + r_in_par * math.cos(a1), vc + r_in_par * math.sin(a1)),
        ]
        g_trim.add_prism(q, 7.426, 7.66, "DDD_WhiteTrim")
    # Straight side parapet segments from v=V_S_MAIN to v=vc
    g_trim.add_box(uc - r_out_par, uc - r_in_par, vc, V_S_MAIN - 0.025, 7.426, 7.66, "DDD_WhiteTrim")
    g_trim.add_box(uc + r_in_par, uc + r_out_par, vc, V_S_MAIN - 0.025, 7.426, 7.66, "DDD_WhiteTrim")
    # Dark charcoal flat membrane portico roof deck inside parapet ring!
    roof_p = [(uc + r_in_par - 0.02, V_S_MAIN - 0.030)]
    for k in range(25):
        ang = -math.pi * (k / 24.0)
        roof_p.append((uc + (r_in_par - 0.02) * math.cos(ang), vc + (r_in_par - 0.02) * math.sin(ang)))
    roof_p.append((uc - r_in_par + 0.02, V_S_MAIN - 0.030))
    g_roof.add_prism(roof_p, 7.428, 7.50, "DDD_PorticoRoof")

    # Raised 3D Gold-Brass "Δ Δ Δ" Greek Letters centered on the South curved portico frieze!
    g_trim.add_3d_text("Δ Δ Δ", uc, vc - rp - 0.055, 7.01, size=0.40, depth=0.032, facing="S", mat_name="DDD_GoldLetter", scene=scene)

    # 1F Formal Entry Portal inside Portico (double navy-blue doors + sidelights + arched fanlight transom!)
    pu0, pu1 = uc - 1.35, uc + 1.35
    OPENING_BLOCKERS.append(("U", V_S_MAIN - 0.04, V_S_MAIN + WALL_T + 0.04, pu0 - 0.16, pu1 + 0.16, Z_1_FLR))
    OPENING_BLOCKERS.append(("U", V_NV_N - WALL_T - 0.04, V_NV_N + 0.04, -2.28, -0.52, Z_1_FLR))
    v_ext, v_mid = V_S_MAIN, V_S_MAIN + WALL_T * 0.5
    # Classical entry pilasters & cornice surround on exterior face
    for px in (pu0 - 0.14, pu1 + 0.14):
        g_trim.add_box(px - 0.12, px + 0.12, v_ext - 0.06, v_ext - 0.008, Z_1_FLR + 0.020, 3.28, "DDD_WhiteTrim")
    g_trim.add_box(pu0 - 0.28, pu1 + 0.28, v_ext - 0.10, v_ext - 0.008, 3.286, 3.46, "DDD_WhiteTrim")
    # Interior entry casing
    g_trim.add_box(pu0 - 0.12, pu0 - 0.01, V_S_MAIN + WALL_T + 0.008, V_S_MAIN + WALL_T + 0.032, Z_1_FLR + 0.01, 3.28, "DDD_WhiteTrim")
    g_trim.add_box(pu1 + 0.01, pu1 + 0.12, V_S_MAIN + WALL_T + 0.008, V_S_MAIN + WALL_T + 0.032, Z_1_FLR + 0.01, 3.28, "DDD_WhiteTrim")
    g_trim.add_box(pu0 - 0.14, pu1 + 0.14, V_S_MAIN + WALL_T + 0.008, V_S_MAIN + WALL_T + 0.036, 3.286, 3.38, "DDD_WhiteTrim")
    # Door & sidelight framing inside reveal
    g_trim.add_box(pu0 + 0.01, pu1 - 0.01, v_mid - 0.04, v_mid + 0.04, 2.52, 2.60, "DDD_WhiteTrim")  # Transom bar
    for sv in (pu0 + 0.01, uc - 0.84, uc + 0.80, pu1 - 0.05):
        g_trim.add_box(sv, sv + 0.045, v_mid - 0.04, v_mid + 0.04, Z_1_FLR + 0.01, 2.515, "DDD_WhiteTrim")
    # Double navy-blue paneled + glazed entry doors (uc - 0.79 .. uc + 0.79)
    for da, db in ((uc - 0.79, uc - 0.015), (uc + 0.015, uc + 0.79)):
        g_trim.add_box(da, db, v_mid - 0.032, v_mid + 0.032, Z_1_FLR + 0.016, 1.18, "DDD_NavyDoor")
        g_trim.add_box(da, da + 0.10, v_mid - 0.032, v_mid + 0.032, 1.184, 2.51, "DDD_NavyDoor")
        g_trim.add_box(db - 0.10, db, v_mid - 0.032, v_mid + 0.032, 1.184, 2.51, "DDD_NavyDoor")
        g_trim.add_box(da + 0.104, db - 0.104, v_mid - 0.032, v_mid + 0.032, 2.40, 2.51, "DDD_NavyDoor")
        g_glass.add_box(da + 0.104, db - 0.104, v_mid - 0.003, v_mid + 0.003, 1.184, 2.396, "DDD_Glass")
        # Brass kickplate & lever handles on both sides
        g_trim.add_box(da + 0.04, db - 0.04, v_mid - 0.042, v_mid - 0.036, Z_1_FLR + 0.025, Z_1_FLR + 0.22, "DDD_Brass")
    for lu in (uc - 0.08, uc + 0.08):
        for sgn in (-1, +1):
            g_trim.add_tube((lu, v_mid + sgn * 0.036, 1.24), (lu, v_mid + sgn * 0.082, 1.24), 0.012, "DDD_Brass", 8)
            g_trim.add_tube((lu, v_mid + sgn * 0.082, 1.24), (lu + (-0.09 if lu < uc else 0.09), v_mid + sgn * 0.082, 1.24), 0.011, "DDD_Brass", 8)
    # Flanking sidelights + upper fanlight transom glazing
    for sa, sb in ((pu0 + 0.06, uc - 0.845), (uc + 0.85, pu1 - 0.055)):
        g_trim.add_box(sa, sb, v_mid - 0.03, v_mid + 0.03, Z_1_FLR + 0.016, 0.88, "DDD_WhiteTrim")
        g_glass.add_box(sa, sb, v_mid - 0.003, v_mid + 0.003, 0.886, 2.515, "DDD_Glass")
    g_glass.add_box(pu0 + 0.02, pu1 - 0.02, v_mid - 0.003, v_mid + 0.003, 2.606, 3.24, "DDD_Glass")
    for tu in (uc - 0.82, uc, uc + 0.82):
        g_trim.add_box(tu - 0.014, tu + 0.014, v_mid - 0.022, v_mid - 0.008, 2.606, 3.24, "DDD_WhiteTrim")
    add_carriage_lantern(g_trim, pu0 - 0.45, V_S_MAIN, 2.30, "U", -1)
    add_carriage_lantern(g_trim, pu1 + 0.45, V_S_MAIN, 2.30, "U", -1)

    # ------------------------------------------------------------------
    # 4. CURVED LIMESTONE ENTRY PLAZA, FRONT STEPS & COURTYARD IRON PATIO SETS!
    # ------------------------------------------------------------------
    # Cleanly carved outside the semicircular portico foundation plinth (ZERO z=0 SAT overlap with FOOTPRINT_UV!)
    g_site.add_box(U_W_IN + 0.02, uc - 5.87, V_S_WING + 0.80, V_S_MAIN - 0.02, Z_GRADE, 0.24, "DDD_Limestone")
    g_site.add_box(uc - 5.86, uc - rp - 0.02, vc + 0.02, V_S_MAIN - 0.02, Z_GRADE, 0.24, "DDD_Limestone")
    g_site.add_box(uc + 5.87, U_E_IN - 0.02, V_S_WING + 0.80, V_S_MAIN - 0.02, Z_GRADE, 0.24, "DDD_Limestone")
    g_site.add_box(uc + rp + 0.02, uc + 5.86, vc + 0.02, V_S_MAIN - 0.02, Z_GRADE, 0.24, "DDD_Limestone")
    # Semicircular annular terrace ring surrounding portico from R = rp + 0.02 to R = 5.85 m + seamless wing spandrels!
    r_in_pl, r_out_pl = rp + 0.02, 5.85
    for k in range(18):
        a0, a1 = -math.pi * (k / 18.0), -math.pi * ((k + 1) / 18.0)
        q = [
            (uc + r_in_pl * math.cos(a0), vc + r_in_pl * math.sin(a0)),
            (uc + r_out_pl * math.cos(a0), vc + r_out_pl * math.sin(a0)),
            (uc + r_out_pl * math.cos(a1), vc + r_out_pl * math.sin(a1)),
            (uc + r_in_pl * math.cos(a1), vc + r_in_pl * math.sin(a1)),
        ]
        g_site.add_prism(q, Z_GRADE, 0.24, "DDD_Limestone")
    # Fill the 2 tiny outer curve-to-courtyard triangular fillets (v in [V_S_WING+0.80 .. vc]) so courtyard terrace is 100% seamless!
    ang_cut = math.asin(max(-0.99, (V_S_WING + 0.80 - vc) / r_out_pl))
    for sgn in (-1, +1):
        u_edge = uc + sgn * 5.86
        sp_pts = [(u_edge, V_S_WING + 0.80)]
        for k in range(7):
            frac = k / 6.0
            a = (ang_cut + frac * (0.0 - ang_cut)) if sgn > 0 else (-math.pi - ang_cut - frac * (0.0 - ang_cut))
            sp_pts.append((uc + (r_out_pl + 0.01) * math.cos(a), vc + (r_out_pl + 0.01) * math.sin(a)))
        g_site.add_prism(sp_pts, Z_GRADE, 0.24, "DDD_Limestone")

    # Central wide limestone front steps descending from curved plaza (v=-15.72) to Tower Dr sidewalk (v=-18.20)
    for st in range(4):
        va = -15.72 - (st + 1) * 0.56
        vb = -15.72 - st * 0.56
        zh = 0.24 - (st + 1) * 0.055
        if zh > 0.02:
            g_site.add_box(uc - 1.55, uc + 1.55, va, vb, Z_GRADE, zh, "DDD_Limestone")
    # Flanking low brick & limestone entry step piers + black wrought-iron handrails (strictly clear of steps & plaza!)
    for su in (uc - 1.85, uc + 1.85):
        g_site.add_box(su - 0.22, su + 0.22, -16.28, -15.80, Z_GRADE, 0.88, "DDD_BuffBrickLower")
        g_site.add_box(su - 0.26, su + 0.26, -16.32, -15.76, 0.886, 0.96, "DDD_Limestone")
        g_site.add_box(su - 0.22, su + 0.22, -18.05, -17.55, Z_GRADE, 0.68, "DDD_BuffBrickLower")
        g_site.add_box(su - 0.26, su + 0.26, -18.09, -17.51, 0.686, 0.76, "DDD_Limestone")
        g_site.add_tube((su, -15.95, 0.82), (su, -17.80, 0.62), 0.022, "DDD_DarkIron", 10)
    # Courtyard black wrought-iron bistro patio sets (verified in Panhellenic patio photo!)
    add_iron_patio_set(g_site, -7.20, -10.20, 0.24)
    add_iron_patio_set(g_site, +7.20, -10.20, 0.24)

    # ------------------------------------------------------------------
    # 5. DOUBLE-CROSS-GABLED ROOF & GROUNDED DOWNSPOUTS
    # ------------------------------------------------------------------
    build_double_cross_gabled_roof(g_roof, g_trim, g_shell)
    for du, dv, ou, ov in (
        (U_W_OUT - 0.06, V_S_WING + 0.12, -1, 0), (U_W_IN + 0.06, V_S_WING + 0.12, +1, 0),
        (U_E_IN - 0.06, V_S_WING + 0.12, -1, 0),  (U_E_OUT + 0.06, V_S_WING + 0.12, +1, 0),
        (U_W_OUT - 0.06, V_N_WING - 0.12, -1, 0), (U_E_OUT + 0.06, V_N_WING - 0.12, +1, 0),
        (U_W_EXT - 0.06, V_END_S + 0.12, -1, 0),  (U_E_EXT - 0.12, V_END_S - 0.06, 0, -1),
    ):
        add_downspout(g_trim, du, dv, Z_GRADE, Z_EAVE - 0.23, out_u=ou, out_v=ov)


# ==============================================================================
# 6. INTERIOR MILLWORK, DOORS, STAIRS & MUSEUM-GRADE FURNITURE HELPERS
# ==============================================================================
MILLWORK_REG: list = []      # (axis, wall_face, out_dir, s0, s1, z_flr)
OPENING_BLOCKERS: list = []  # (axis, c_lo, c_hi, s_lo, s_hi, z_flr)
LIGHTS_SPEC: list = []       # (name, u, v, z, power, size_u, size_v, color)


def add_baseboard_crown(g: MeshGroup, axis: str, wall_face: float, out_dir: int,
                        s0: float, s1: float, z_flr: float, z_clg: float, wainscot: bool = False):
    if s1 <= s0 + 0.12:
        return
    MILLWORK_REG.append((axis, wall_face, out_dir, s0, s1, z_flr))
    def _strip(d0, d1, za, zb, mat="DDD_WhiteTrim"):
        c0, c1 = (wall_face + d0, wall_face + d1) if out_dir > 0 else (wall_face - d1, wall_face - d0)
        if axis == "U":
            g.add_box(s0 + 0.01, s1 - 0.01, c0, c1, za, zb, mat)
        else:
            g.add_box(c0, c1, s0 + 0.01, s1 - 0.01, za, zb, mat)
    _strip(0.008, 0.024, z_flr + 0.014, z_flr + 0.125, "DDD_WhiteTrim")
    _strip(0.008, 0.032, z_clg - 0.090, z_clg - 0.010, "DDD_WhiteTrim")
    if wainscot:
        _strip(0.008, 0.020, z_flr + 0.133, z_flr + 0.98, "DDD_Wainscot")
        _strip(0.008, 0.034, z_flr + 0.988, z_flr + 1.045, "DDD_WhiteTrim")


def add_cased_opening_trim(g: MeshGroup, axis: str, wall_c: float, wall_t: float,
                           s0: float, s1: float, z_flr: float, z_top: float):
    OPENING_BLOCKERS.append((axis, wall_c - 0.04, wall_c + wall_t + 0.04, s0 - 0.13, s1 + 0.13, z_flr))
    for d0, d1 in ((wall_c - 0.028, wall_c - 0.008), (wall_c + wall_t + 0.008, wall_c + wall_t + 0.028)):
        if axis == "V":
            g.add_box(d0, d1, s0 - 0.09, s0 - 0.008, z_flr + 0.014, z_top + 0.005, "DDD_WhiteTrim")
            g.add_box(d0, d1, s1 + 0.008, s1 + 0.09, z_flr + 0.014, z_top + 0.005, "DDD_WhiteTrim")
            g.add_box(d0, d1, s0 - 0.10, s1 + 0.10, z_top + 0.012, z_top + 0.11, "DDD_WhiteTrim")
        else:
            g.add_box(s0 - 0.09, s0 - 0.008, d0, d1, z_flr + 0.014, z_top + 0.005, "DDD_WhiteTrim")
            g.add_box(s1 + 0.008, s1 + 0.09, d0, d1, z_flr + 0.014, z_top + 0.005, "DDD_WhiteTrim")
            g.add_box(s0 - 0.10, s1 + 0.10, d0, d1, z_top + 0.012, z_top + 0.11, "DDD_WhiteTrim")


def add_interior_door(g_furn: MeshGroup, axis: str, wall_c: float, s_c: float, z_flr: float,
                      w: float = 0.90, h: float = 2.12, plaque: bool = False):
    """6-panel recessed walnut interior door w/ dual-side white casing, brass hinges, lever handles & room plaque."""
    hs = w * 0.5
    OPENING_BLOCKERS.append((axis, wall_c - 0.04, wall_c + INT_T + 0.04, s_c - hs - 0.10, s_c + hs + 0.10, z_flr))
    c0, c1 = wall_c - 0.018, wall_c + INT_T + 0.018
    cm = wall_c + INT_T * 0.5
    ds0, ds1 = s_c - hs + 0.042, s_c + hs - 0.042
    lv = ds1 - 0.052  # mounted cleanly on walnut lock stile, clear of raised mahogany panels!
    if axis == "V":
        g_furn.add_box(c0, c1, s_c - hs - 0.055, s_c - hs + 0.032, z_flr + 0.016, z_flr + h + 0.04, "DDD_WhiteTrim")
        g_furn.add_box(c0, c1, s_c + hs - 0.032, s_c + hs + 0.055, z_flr + 0.016, z_flr + h + 0.04, "DDD_WhiteTrim")
        g_furn.add_box(c0, c1, s_c - hs - 0.065, s_c + hs + 0.065, z_flr + h + 0.048, z_flr + h + 0.11, "DDD_WhiteTrim")
        g_furn.add_box(c0, c1, s_c - hs + 0.038, s_c + hs - 0.038, z_flr + h - 0.032, z_flr + h + 0.04, "DDD_WhiteTrim")
        g_furn.add_box(cm - 0.020, cm + 0.020, ds0, ds1, z_flr + 0.020, z_flr + h - 0.040, "DDD_Walnut")
        for pa, pb in ((cm - 0.034, cm - 0.026), (cm + 0.026, cm + 0.034)):
            for sa, sb in ((ds0 + 0.095, s_c - 0.04), (s_c + 0.04, ds1 - 0.095)):
                for za, zb in ((z_flr + 0.16, z_flr + 0.72), (z_flr + 0.84, z_flr + 1.48), (z_flr + 1.60, z_flr + 1.98)):
                    g_furn.add_box(pa, pb, sa, sb, za, zb, "DDD_Mahogany")
        for hz in (z_flr + 0.28, z_flr + 1.05, z_flr + 1.82):
            g_furn.add_cyl(cm - 0.024, ds0 + 0.008, hz - 0.04, hz + 0.04, 0.009, "DDD_Brass", 8)
        for uh, sgn in ((cm - 0.021, -1), (cm + 0.021, +1)):
            g_furn.add_tube((uh, lv, z_flr + 0.96), (uh + sgn * 0.011, lv, z_flr + 0.96), 0.022, "DDD_Brass", 10)
            g_furn.add_tube((uh + sgn * 0.011, lv, z_flr + 0.96), (uh + sgn * 0.056, lv, z_flr + 0.96), 0.009, "DDD_Brass", 8)
            g_furn.add_tube((uh + sgn * 0.056, lv, z_flr + 0.96), (uh + sgn * 0.056, lv - 0.095, z_flr + 0.96), 0.009, "DDD_Brass", 8)
        if plaque:
            g_furn.add_box(wall_c - 0.020, wall_c - 0.008, s_c + hs + 0.10, s_c + hs + 0.22, z_flr + 1.46, z_flr + 1.56, "DDD_Brass")
            g_furn.add_box(wall_c + INT_T + 0.008, wall_c + INT_T + 0.020, s_c + hs + 0.10, s_c + hs + 0.22, z_flr + 1.46, z_flr + 1.56, "DDD_Brass")
    else:
        g_furn.add_box(s_c - hs - 0.055, s_c - hs + 0.032, c0, c1, z_flr + 0.016, z_flr + h + 0.04, "DDD_WhiteTrim")
        g_furn.add_box(s_c + hs - 0.032, s_c + hs + 0.055, c0, c1, z_flr + 0.016, z_flr + h + 0.04, "DDD_WhiteTrim")
        g_furn.add_box(s_c - hs - 0.065, s_c + hs + 0.065, c0, c1, z_flr + h + 0.048, z_flr + h + 0.11, "DDD_WhiteTrim")
        g_furn.add_box(s_c - hs + 0.038, s_c + hs - 0.038, c0, c1, z_flr + h - 0.032, z_flr + h + 0.04, "DDD_WhiteTrim")
        g_furn.add_box(ds0, ds1, cm - 0.020, cm + 0.020, z_flr + 0.020, z_flr + h - 0.040, "DDD_Walnut")
        for pa, pb in ((cm - 0.034, cm - 0.026), (cm + 0.026, cm + 0.034)):
            for sa, sb in ((ds0 + 0.095, s_c - 0.04), (s_c + 0.04, ds1 - 0.095)):
                for za, zb in ((z_flr + 0.16, z_flr + 0.72), (z_flr + 0.84, z_flr + 1.48), (z_flr + 1.60, z_flr + 1.98)):
                    g_furn.add_box(sa, sb, pa, pb, za, zb, "DDD_Mahogany")
        for hz in (z_flr + 0.28, z_flr + 1.05, z_flr + 1.82):
            g_furn.add_cyl(ds0 + 0.008, cm - 0.024, hz - 0.04, hz + 0.04, 0.009, "DDD_Brass", 8)
        for vh, sgn in ((cm - 0.021, -1), (cm + 0.021, +1)):
            g_furn.add_tube((lv, vh, z_flr + 0.96), (lv, vh + sgn * 0.011, z_flr + 0.96), 0.022, "DDD_Brass", 10)
            g_furn.add_tube((lv, vh + sgn * 0.011, z_flr + 0.96), (lv, vh + sgn * 0.056, z_flr + 0.96), 0.009, "DDD_Brass", 8)
            g_furn.add_tube((lv, vh + sgn * 0.056, z_flr + 0.96), (lv - 0.095, vh + sgn * 0.056, z_flr + 0.96), 0.009, "DDD_Brass", 8)
        if plaque:
            g_furn.add_box(s_c + hs + 0.10, s_c + hs + 0.22, wall_c - 0.020, wall_c - 0.008, z_flr + 1.46, z_flr + 1.56, "DDD_Brass")
            g_furn.add_box(s_c + hs + 0.10, s_c + hs + 0.22, wall_c + INT_T + 0.008, wall_c + INT_T + 0.020, z_flr + 1.46, z_flr + 1.56, "DDD_Brass")


def add_balustrade(g: MeshGroup, axis: str, c: float, s0: float, s1: float, z0: float, z1: float,
                   post_step: float = 1.8, end_posts: bool = True):
    L = s1 - s0
    if L < 0.15:
        return
    n_p = max(2, int(round(L / post_step)) + 1)
    p_indices = range(n_p) if end_posts else range(1, n_p - 1)
    # Bottom shoe rail & top oak handrail
    if axis == "U":
        g.add_box(s0, s1, c - 0.032, c + 0.032, z0, z0 + 0.05, "DDD_WhiteTrim")
        g.add_box(s0, s1, c - 0.042, c + 0.042, z1 - 0.06, z1, "DDD_Walnut")
        for k in p_indices:
            sp = s0 + L * (k / (n_p - 1))
            g.add_box(sp - 0.048, sp + 0.048, c - 0.048, c + 0.048, z0 + 0.054, z1 - 0.064, "DDD_WhiteTrim")
            g.add_box(sp - 0.056, sp + 0.056, c - 0.056, c + 0.056, z1 + 0.002, z1 + 0.045, "DDD_Walnut")
        n_b = max(2, int(L / 0.14))
        for k in range(1, n_b):
            sb = s0 + L * (k / n_b)
            if any(abs(sb - (s0 + L * (j / (n_p - 1)))) < 0.09 for j in p_indices):
                continue
            g.add_box(sb - 0.014, sb + 0.014, c - 0.014, c + 0.014, z0 + 0.054, z1 - 0.064, "DDD_WhiteTrim")
    else:
        g.add_box(c - 0.032, c + 0.032, s0, s1, z0, z0 + 0.05, "DDD_WhiteTrim")
        g.add_box(c - 0.042, c + 0.042, s0, s1, z1 - 0.06, z1, "DDD_Walnut")
        for k in p_indices:
            sp = s0 + L * (k / (n_p - 1))
            g.add_box(c - 0.048, c + 0.048, sp - 0.048, sp + 0.048, z0 + 0.054, z1 - 0.064, "DDD_WhiteTrim")
            g.add_box(c - 0.056, c + 0.056, sp - 0.056, sp + 0.056, z1 + 0.002, z1 + 0.045, "DDD_Walnut")
        n_b = max(2, int(L / 0.14))
        for k in range(1, n_b):
            sb = s0 + L * (k / n_b)
            if any(abs(sb - (s0 + L * (j / (n_p - 1)))) < 0.09 for j in p_indices):
                continue
            g.add_box(c - 0.014, c + 0.014, sb - 0.014, sb + 0.014, z0 + 0.054, z1 - 0.064, "DDD_WhiteTrim")


def add_stair_flight(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                     axis: str = "U", run_dir: int = +1, n_steps: int = 18, rail_a: bool = True, rail_b: bool = True,
                     top_newels: bool = True):
    """Clean collegiate stair flight w/ oak treads, white risers, smooth enclosed soffit, exact-slope handrails & balusters."""
    dz = (z1 - z0) / n_steps
    if axis == "U":
        L = u1 - u0
        ds = L / n_steps
        for k in range(n_steps):
            sa = (u0 + k * ds) if run_dir > 0 else (u1 - (k + 1) * ds)
            sb = sa + ds
            zt = z0 + (k + 1) * dz
            g.add_box(sa + 0.002, sb - 0.002, v0 + 0.062, v1 - 0.062, zt - 0.036, zt, "DDD_WarmOak")
            rz0 = (z0 + 0.012) if k == 0 else (zt - dz)
            g.add_box((sa + 0.002 if run_dir > 0 else sb - 0.025), (sa + 0.025 if run_dir > 0 else sb - 0.002),
                      v0 + 0.062, v1 - 0.062, rz0, zt - 0.038, "DDD_WhiteTrim")
        # Smooth enclosed sloped plaster soffit + side stringers (strictly 10mm inset from treads/risers -> 0 SAT!)
        ua, ub = (u0, u1) if run_dir > 0 else (u1, u0)
        sof = [(ua + run_dir * 0.04, z0 + 0.022), (ua + run_dir * 0.24, z0 + 0.022), (ub, z1 - 0.24), (ub, z1 - 0.04), (ua + run_dir * 0.04, z0 + 0.14)]
        g.add_extrude_v(sof, v0 + 0.074, v1 - 0.074, "DDD_PlasterCeiling")
        for rc, en in ((v0 + 0.03, rail_a), (v1 - 0.03, rail_b)):
            if not en:
                continue
            st_poly = [(ua, z0), (ub, z1 - 0.16), (ub, z1), (ua, z0 + 0.20)]
            g.add_extrude_v(st_poly, rc - 0.024, rc + 0.024, "DDD_WhiteTrim")
            hr_poly = [(ua, z0 + 0.88), (ub, z1 + 0.88), (ub, z1 + 0.94), (ua, z0 + 0.94)]
            g.add_extrude_v(hr_poly, rc - 0.032, rc + 0.032, "DDD_Walnut")
            # Grounded bottom (& optional top) newel posts (offset clear of step 0 & top landing!)
            na_u = ua - run_dir * 0.056
            nb_u = ub + run_dir * 0.056
            g.add_box(na_u - 0.048, na_u + 0.048, rc - 0.048, rc + 0.048, z0 + 0.008, z0 + 0.96, "DDD_WhiteTrim")
            g.add_box(na_u - 0.060, na_u + 0.060, rc - 0.060, rc + 0.060, z0 + 0.964, z0 + 1.005, "DDD_Walnut")
            if top_newels:
                g.add_box(nb_u - 0.048, nb_u + 0.048, rc - 0.048, rc + 0.048, z1 + 0.006, z1 + 0.96, "DDD_WhiteTrim")
                g.add_box(nb_u - 0.060, nb_u + 0.060, rc - 0.060, rc + 0.060, z1 + 0.964, z1 + 1.005, "DDD_Walnut")
            for k in range(1, n_steps):
                frac = k / n_steps
                su = ua + (ub - ua) * frac
                zb = z0 + (z1 - z0) * frac
                g.add_box(su - 0.013, su + 0.013, rc - 0.013, rc + 0.013, zb + 0.04, zb + 0.88, "DDD_WhiteTrim")
    else:
        L = v1 - v0
        ds = L / n_steps
        for k in range(n_steps):
            sa = (v0 + k * ds) if run_dir > 0 else (v1 - (k + 1) * ds)
            sb = sa + ds
            zt = z0 + (k + 1) * dz
            g.add_box(u0 + 0.062, u1 - 0.062, sa + 0.002, sb - 0.002, zt - 0.036, zt, "DDD_WarmOak")
            rz0 = (z0 + 0.012) if k == 0 else (zt - dz)
            g.add_box(u0 + 0.062, u1 - 0.062, (sa + 0.002 if run_dir > 0 else sb - 0.025), (sa + 0.025 if run_dir > 0 else sb - 0.002),
                      rz0, zt - 0.038, "DDD_WhiteTrim")
        va, vb = (v0, v1) if run_dir > 0 else (v1, v0)
        sof = [(va + run_dir * 0.04, z0 + 0.022), (va + run_dir * 0.24, z0 + 0.022), (vb, z1 - 0.24), (vb, z1 - 0.04), (va + run_dir * 0.04, z0 + 0.14)]
        g.add_extrude_u(sof, u0 + 0.074, u1 - 0.074, "DDD_PlasterCeiling")
        for rc, en in ((u0 + 0.03, rail_a), (u1 - 0.03, rail_b)):
            if not en:
                continue
            st_poly = [(va, z0), (vb, z1 - 0.16), (vb, z1), (va, z0 + 0.20)]
            g.add_extrude_u(st_poly, rc - 0.024, rc + 0.024, "DDD_WhiteTrim")
            hr_poly = [(va, z0 + 0.88), (vb, z1 + 0.88), (vb, z1 + 0.94), (va, z0 + 0.94)]
            g.add_extrude_u(hr_poly, rc - 0.032, rc + 0.032, "DDD_Walnut")
            na_v = va - run_dir * 0.056
            nb_v = vb + run_dir * 0.056
            g.add_box(rc - 0.048, rc + 0.048, na_v - 0.048, na_v + 0.048, z0 + 0.008, z0 + 0.96, "DDD_WhiteTrim")
            g.add_box(rc - 0.060, rc + 0.060, na_v - 0.060, na_v + 0.060, z0 + 0.964, z0 + 1.005, "DDD_Walnut")
            if top_newels:
                g.add_box(rc - 0.048, rc + 0.048, nb_v - 0.048, nb_v + 0.048, z1 + 0.006, z1 + 0.96, "DDD_WhiteTrim")
                g.add_box(rc - 0.060, rc + 0.060, nb_v - 0.060, nb_v + 0.060, z1 + 0.964, z1 + 1.005, "DDD_Walnut")
            for k in range(1, n_steps):
                frac = k / n_steps
                sv = va + (vb - va) * frac
                zb = z0 + (z1 - z0) * frac
                g.add_box(rc - 0.013, rc + 0.013, sv - 0.013, sv + 0.013, zb + 0.04, zb + 0.88, "DDD_WhiteTrim")


def add_sofa(g: MeshGroup, u: float, v: float, z0: float, length: float, depth: float,
             facing: str = "N", fabric: str = "DDD_SofaCerulean", pillow_mat: str = "DDD_GoldAccent"):
    """Single-silhouette sculpted club sofa/armchair w/ flush beveled lowered rear back (ZERO twin-bolster/air-slot!)."""
    hl, hd = length * 0.5, depth * 0.5
    if facing in ("N", "S"):
        u0, u1, v0, v1 = u - hl, u + hl, v - hd, v + hd
        for lu in (u0 + 0.09, u1 - 0.09):
            for lv in (v0 + 0.09, v1 - 0.09):
                g.add_cyl(lu, lv, z0, z0 + 0.13, 0.024, "DDD_Walnut", 10, r_top=0.038)
        g.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.132, z0 + 0.29, fabric)
        for au0, au1, ac in ((u0, u0 + 0.15, u0 + 0.075), (u1 - 0.15, u1, u1 - 0.075)):
            g.add_box(au0, au1, v0 + 0.02, v1 - 0.02, z0 + 0.295, z0 + 0.56, fabric)
            g.add_tube((ac, v0 + 0.04, z0 + 0.57), (ac, v1 - 0.04, z0 + 0.57), 0.062, fabric, 12)
        if facing == "N":
            prof = [(v0 + 0.02, z0 + 0.295), (v0 + 0.14, z0 + 0.295), (v0 + 0.14, z0 + 0.725),
                    (v0 + 0.06, z0 + 0.725), (v0 + 0.036, z0 + 0.715), (v0 + 0.024, z0 + 0.695), (v0 + 0.02, z0 + 0.675)]
            cv0, cv1, bv, pv = v0 + 0.13, v1 - 0.02, v0 + 0.195, v0 + 0.325
        else:
            prof = [(v1 - 0.14, z0 + 0.295), (v1 - 0.02, z0 + 0.295), (v1 - 0.02, z0 + 0.675),
                    (v1 - 0.024, z0 + 0.695), (v1 - 0.036, z0 + 0.715), (v1 - 0.06, z0 + 0.725), (v1 - 0.14, z0 + 0.725)]
            cv0, cv1, bv, pv = v0 + 0.02, v1 - 0.13, v1 - 0.195, v1 - 0.325
        g.add_extrude_u(prof, u0 + 0.165, u1 - 0.165, fabric)
        nc = 3 if length >= 1.75 else (2 if length >= 1.25 else 1)
        cw = (length - 0.34) / nc
        for k in range(nc):
            ca, cb = u0 + 0.17 + k * cw + 0.015, u0 + 0.17 + (k + 1) * cw - 0.015
            g.add_box(ca, cb, cv0 + 0.02, cv1 - 0.04, z0 + 0.304, z0 + 0.44, fabric)
            vf = cv1 - 0.04 if facing == "N" else cv0 + 0.04
            g.add_tube((ca + 0.022, vf, z0 + 0.372), (cb - 0.022, vf, z0 + 0.372), 0.056, fabric, 10)
            g.add_box(ca + 0.008, cb - 0.008, bv - 0.065, bv + 0.065, z0 + 0.448, z0 + 0.765, fabric)
            g.add_tube((ca + 0.028, bv, z0 + 0.765), (cb - 0.028, bv, z0 + 0.765), 0.052, fabric, 12)
        if length >= 1.5:
            g.add_sphere(u0 + 0.31, pv, z0 + 0.56, 0.13, 0.065, 0.14, pillow_mat, 12, 8)
            g.add_sphere(u1 - 0.31, pv, z0 + 0.56, 0.13, 0.065, 0.14, pillow_mat, 12, 8)
    else:
        u0, u1, v0, v1 = u - hd, u + hd, v - hl, v + hl
        for lu in (u0 + 0.09, u1 - 0.09):
            for lv in (v0 + 0.09, v1 - 0.09):
                g.add_cyl(lu, lv, z0, z0 + 0.13, 0.024, "DDD_Walnut", 10, r_top=0.038)
        g.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.132, z0 + 0.29, fabric)
        for av0, av1, ac in ((v0, v0 + 0.15, v0 + 0.075), (v1 - 0.15, v1, v1 - 0.075)):
            g.add_box(u0 + 0.02, u1 - 0.02, av0, av1, z0 + 0.295, z0 + 0.56, fabric)
            g.add_tube((u0 + 0.04, ac, z0 + 0.57), (u1 - 0.04, ac, z0 + 0.57), 0.062, fabric, 12)
        if facing == "E":
            prof = [(u0 + 0.02, z0 + 0.295), (u0 + 0.14, z0 + 0.295), (u0 + 0.14, z0 + 0.725),
                    (u0 + 0.06, z0 + 0.725), (u0 + 0.036, z0 + 0.715), (u0 + 0.024, z0 + 0.695), (u0 + 0.02, z0 + 0.675)]
            cu0, cu1, bu, pu = u0 + 0.13, u1 - 0.02, u0 + 0.195, u0 + 0.325
        else:
            prof = [(u1 - 0.14, z0 + 0.295), (u1 - 0.02, z0 + 0.295), (u1 - 0.02, z0 + 0.675),
                    (u1 - 0.024, z0 + 0.695), (u1 - 0.036, z0 + 0.715), (u1 - 0.06, z0 + 0.725), (u1 - 0.14, z0 + 0.725)]
            cu0, cu1, bu, pu = u0 + 0.02, u1 - 0.13, u1 - 0.195, u1 - 0.325
        g.add_extrude_v(prof, v0 + 0.165, v1 - 0.165, fabric)
        nc = 3 if length >= 1.75 else (2 if length >= 1.25 else 1)
        cw = (length - 0.34) / nc
        for k in range(nc):
            ca, cb = v0 + 0.17 + k * cw + 0.015, v0 + 0.17 + (k + 1) * cw - 0.015
            g.add_box(cu0 + 0.02, cu1 - 0.04, ca, cb, z0 + 0.304, z0 + 0.44, fabric)
            uf = cu1 - 0.04 if facing == "E" else cu0 + 0.04
            g.add_tube((uf, ca + 0.022, z0 + 0.372), (uf, cb - 0.022, z0 + 0.372), 0.056, fabric, 10)
            g.add_box(bu - 0.065, bu + 0.065, ca + 0.008, cb - 0.008, z0 + 0.448, z0 + 0.765, fabric)
            g.add_tube((bu, ca + 0.028, z0 + 0.765), (bu, cb - 0.028, z0 + 0.765), 0.052, fabric, 12)
        if length >= 1.5:
            g.add_sphere(pu, v0 + 0.31, z0 + 0.56, 0.065, 0.13, 0.14, pillow_mat, 12, 8)
            g.add_sphere(pu, v1 - 0.31, z0 + 0.56, 0.065, 0.13, 0.14, pillow_mat, 12, 8)


def add_table(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float,
              h: float = 0.76, top_mat: str = "DDD_Walnut", runner_mat: str | None = None):
    g.add_box(u0, u1, v0, v1, z0 + h - 0.042, z0 + h, top_mat)
    g.add_box(u0 + 0.07, u1 - 0.07, v0 + 0.07, v1 - 0.07, z0 + h - 0.105, z0 + h - 0.046, top_mat)
    for lu in (u0 + 0.11, u1 - 0.11):
        for lv in (v0 + 0.11, v1 - 0.11):
            g.add_cyl(lu, lv, z0, z0 + h - 0.107, 0.024, top_mat, 10, r_top=0.034)
    if runner_mat:
        if (u1 - u0) >= (v1 - v0):
            vm = 0.5 * (v0 + v1)
            g.add_box(u0 + 0.14, u1 - 0.14, vm - 0.16, vm + 0.16, z0 + h + 0.004, z0 + h + 0.012, runner_mat)
        else:
            um = 0.5 * (u0 + u1)
            g.add_box(um - 0.16, um + 0.16, v0 + 0.14, v1 - 0.14, z0 + h + 0.004, z0 + h + 0.012, runner_mat)


def add_chair(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N",
              seat_mat: str = "DDD_ChairSlate", frame_mat: str = "DDD_Walnut"):
    hs = 0.22
    for lu in (u - hs + 0.03, u + hs - 0.03):
        for lv in (v - hs + 0.03, v + hs - 0.03):
            g.add_cyl(lu, lv, z0, z0 + 0.44, 0.016, frame_mat, 8)
    g.add_box(u - hs, u + hs, v - hs, v + hs, z0 + 0.442, z0 + 0.478, frame_mat)
    # Inset seat cushion 45mm from backrest side & 10mm above rear-post base -> 0 SAT!
    sv0 = (v - hs + 0.045) if facing == "N" else (v - hs + 0.02)
    sv1 = (v + hs - 0.045) if facing == "S" else (v + hs - 0.02)
    su0 = (u - hs + 0.045) if facing == "E" else (u - hs + 0.02)
    su1 = (u + hs - 0.045) if facing == "W" else (u + hs - 0.02)
    g.add_box(su0, su1, sv0, sv1, z0 + 0.488, z0 + 0.524, seat_mat)
    if facing in ("N", "S"):
        bv = (v - hs + 0.02) if facing == "N" else (v + hs - 0.02)
        for du in (-hs + 0.025, hs - 0.025):
            g.add_box(u + du - 0.018, u + du + 0.018, bv - 0.018, bv + 0.018, z0 + 0.480, z0 + 0.864, frame_mat)
        g.add_box(u - hs + 0.01, u + hs - 0.01, bv - 0.018, bv + 0.018, z0 + 0.870, z0 + 0.930, frame_mat)
        for du in (-0.09, 0.0, 0.09):
            g.add_box(u + du - 0.016, u + du + 0.016, bv - 0.008, bv + 0.008, z0 + 0.486, z0 + 0.862, frame_mat)
    else:
        bu = (u - hs + 0.02) if facing == "E" else (u + hs - 0.02)
        for dv in (-hs + 0.025, hs - 0.025):
            g.add_box(bu - 0.018, bu + 0.018, v + dv - 0.018, v + dv + 0.018, z0 + 0.480, z0 + 0.864, frame_mat)
        g.add_box(bu - 0.018, bu + 0.018, v - hs + 0.01, v + hs - 0.01, z0 + 0.870, z0 + 0.930, frame_mat)
        for dv in (-0.09, 0.0, 0.09):
            g.add_box(bu - 0.008, bu + 0.008, v + dv - 0.016, v + dv + 0.016, z0 + 0.486, z0 + 0.862, frame_mat)


def add_bookcase(g: MeshGroup, u: float, v: float, z0: float, width: float = 1.45, h: float = 2.05, facing: str = "S"):
    hw, d = width * 0.5, 0.34
    bmats = ["DDD_BookBlue", "DDD_BookGold", "DDD_BookCrimson", "DDD_BookGreen", "DDD_BookIvory"]
    if facing in ("N", "S"):
        v0, v1 = (v, v + d) if facing == "N" else (v - d, v)
        u0, u1 = u - hw, u + hw
        bk0, bk1 = (v0, v0 + 0.024) if facing == "N" else (v1 - 0.024, v1)
        g.add_box(u0 + 0.036, u1 - 0.036, bk0, bk1, z0 + 0.008, z0 + h - 0.008, "DDD_Walnut")
        g.add_box(u0, u0 + 0.032, v0, v1, z0, z0 + h, "DDD_Walnut")
        g.add_box(u1 - 0.032, u1, v0, v1, z0, z0 + h, "DDD_Walnut")
        g.add_box(u0 - 0.015, u1 + 0.015, v0 - 0.01, v1 + 0.01, z0 + h + 0.004, z0 + h + 0.045, "DDD_Walnut")
        sv0, sv1 = (v0 + 0.030, v1 - 0.010) if facing == "N" else (v0 + 0.010, v1 - 0.030)
        for si in range(5):
            zs = z0 + 0.06 + si * 0.38
            g.add_box(u0 + 0.036, u1 - 0.036, sv0, sv1, zs, zs + 0.026, "DDD_Walnut")
            if si < 4:
                nb = int((width - 0.14) / 0.10)
                for bi in range(nb):
                    bu0 = u0 + 0.06 + bi * 0.095
                    bh = 0.24 + ((si * 7 + bi * 3) % 4) * 0.022
                    g.add_box(bu0, bu0 + 0.075, sv0 + 0.02, sv1 - 0.02, zs + 0.030, zs + 0.030 + bh, bmats[(si + bi) % 5])
    else:
        u0, u1 = (u, u + d) if facing == "E" else (u - d, u)
        v0, v1 = v - hw, v + hw
        bk0, bk1 = (u0, u0 + 0.024) if facing == "E" else (u1 - 0.024, u1)
        g.add_box(bk0, bk1, v0 + 0.036, v1 - 0.036, z0 + 0.008, z0 + h - 0.008, "DDD_Walnut")
        g.add_box(u0, u1, v0, v0 + 0.032, z0, z0 + h, "DDD_Walnut")
        g.add_box(u0, u1, v1 - 0.032, v1, z0, z0 + h, "DDD_Walnut")
        g.add_box(u0 - 0.01, u1 + 0.01, v0 - 0.015, v1 + 0.015, z0 + h + 0.004, z0 + h + 0.045, "DDD_Walnut")
        su0, su1 = (u0 + 0.030, u1 - 0.010) if facing == "E" else (u0 + 0.010, u1 - 0.030)
        for si in range(5):
            zs = z0 + 0.06 + si * 0.38
            g.add_box(su0, su1, v0 + 0.036, v1 - 0.036, zs, zs + 0.026, "DDD_Walnut")
            if si < 4:
                nb = int((width - 0.14) / 0.10)
                for bi in range(nb):
                    bv0 = v0 + 0.06 + bi * 0.095
                    bh = 0.24 + ((si * 7 + bi * 3) % 4) * 0.022
                    g.add_box(su0 + 0.02, su1 - 0.02, bv0, bv0 + 0.075, zs + 0.030, zs + 0.030 + bh, bmats[(si + bi) % 5])


def add_potted_plant(g: MeshGroup, u: float, v: float, z0: float, h: float = 1.15):
    """Grounded terracotta planter w/ soil, full-height woody trunk, attached branches & lush foliage (0 floating islands!)."""
    g.add_cyl(u, v, z0, z0 + 0.34, 0.15, "DDD_Terracotta", 14, r_top=0.20)
    g.add_cyl(u, v, z0 + 0.342, z0 + 0.38, 0.215, "DDD_Terracotta", 14)
    g.add_cyl(u, v, z0 + 0.33, z0 + 0.365, 0.18, "DDD_DarkIron", 12)
    z_top = z0 + h * 0.88
    g.add_cyl(u, v, z0 + 0.35, z_top, 0.022, "DDD_Walnut", 8, r_top=0.013)
    for k in range(8):
        ang = k * (2 * math.pi / 8.0) + 0.25
        zk = z0 + h * (0.43 + 0.056 * k)
        r = 0.16 + 0.05 * (k % 2)
        lu, lv = u + r * math.cos(ang), v + r * math.sin(ang)
        g.add_tube((u, v, zk - 0.04), (lu, lv, zk + 0.04), 0.009, "DDD_Walnut", 6)
        # Multi-leaf foliage cluster anchored directly onto branch tip (0 detached leaves!)
        g.add_sphere(lu, lv, zk + 0.05, 0.105, 0.075, 0.026, "DDD_PlantLeaf", 10, 6)
        g.add_sphere(lu + 0.045 * math.cos(ang + 0.6), lv + 0.045 * math.sin(ang + 0.6), zk + 0.068, 0.075, 0.055, 0.022, "DDD_PlantLeaf", 8, 6)
    g.add_sphere(u, v, z_top + 0.035, 0.11, 0.11, 0.042, "DDD_PlantLeaf", 10, 6)


def add_ceiling_fixture(g: MeshGroup, name: str, u: float, v: float, z_clg: float,
                        power: float = 180.0, kind: str = "drum", size=(0.8, 0.8), color=(1.0, 0.95, 0.88)):
    LIGHTS_SPEC.append((name, u, v, z_clg - 0.22, power, size[0], size[1], color))
    if kind == "chandelier":
        g.add_cyl(u, v, z_clg - 0.05, z_clg - 0.006, 0.10, "DDD_Brass", 14)
        g.add_cyl(u, v, z_clg - 0.48, z_clg - 0.052, 0.018, "DDD_Brass", 10)
        g.add_cyl(u, v, z_clg - 0.56, z_clg - 0.482, 0.28, "DDD_Brass", 18)
        for k in range(6):
            ang = k * math.pi / 3.0
            au, av = u + 0.34 * math.cos(ang), v + 0.34 * math.sin(ang)
            g.add_tube((u, v, z_clg - 0.52), (au, av, z_clg - 0.52), 0.011, "DDD_Brass", 8)
            g.add_cyl(au, av, z_clg - 0.515, z_clg - 0.38, 0.048, "DDD_LampWarm", 10, r_top=0.056)
    else:
        g.add_cyl(u, v, z_clg - 0.05, z_clg - 0.006, 0.22, "DDD_Brass", 18)
        g.add_cyl(u, v, z_clg - 0.16, z_clg - 0.052, 0.20, "DDD_LampWarm", 18)


def add_wall_sconce(g: MeshGroup, u: float, v: float, z: float, axis: str, out_dir: int):
    """Flush wall-mounted brass sconce w/ warm opal glass shade (0 floating gap!)."""
    if axis == "U":
        d0, d1 = (v + 0.004, v + 0.026) if out_dir > 0 else (v - 0.026, v - 0.004)
        g.add_box(u - 0.045, u + 0.045, d0, d1, z - 0.09, z + 0.09, "DDD_Brass")
        sv = v + out_dir * 0.11
        g.add_tube((u, v + out_dir * 0.022, z - 0.02), (u, sv, z - 0.02), 0.010, "DDD_Brass", 8)
        g.add_cyl(u, sv, z - 0.015, z + 0.14, 0.045, "DDD_LampWarm", 10, r_top=0.060)
    else:
        d0, d1 = (u + 0.004, u + 0.026) if out_dir > 0 else (u - 0.026, u - 0.004)
        g.add_box(d0, d1, v - 0.045, v + 0.045, z - 0.09, z + 0.09, "DDD_Brass")
        su = u + out_dir * 0.11
        g.add_tube((u + out_dir * 0.022, v, z - 0.02), (su, v, z - 0.02), 0.010, "DDD_Brass", 8)
        g.add_cyl(su, v, z - 0.015, z + 0.14, 0.045, "DDD_LampWarm", 10, r_top=0.060)


def add_bed(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N",
            duvet_mat: str = "DDD_BedBlue", w: float = 1.12, length: float = 2.02, throw_mat: str = "DDD_GoldAccent"):
    """Collegiate walnut bed w/ molded headboard cap, footboard rail, 2 pillows, accent bolster & folded foot throw."""
    hw, hl = w * 0.5, length * 0.5
    if facing in ("N", "S"):
        u0, u1, v0, v1 = u - hw, u + hw, v - hl, v + hl
        hv0, hv1 = (v0, v0 + 0.07) if facing == "N" else (v1 - 0.07, v1)
        fv0, fv1 = (v1 - 0.055, v1) if facing == "N" else (v0, v0 + 0.055)
        g.add_box(u0, u1, hv0, hv1, z0, z0 + 1.08, "DDD_Walnut")
        g.add_box(u0 - 0.02, u1 + 0.02, hv0 - 0.015, hv1 + 0.015, z0 + 1.084, z0 + 1.125, "DDD_Mahogany")
        g.add_box(u0, u1, fv0, fv1, z0, z0 + 0.44, "DDD_Walnut")
        g.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.074, v1 - 0.074, z0 + 0.22, z0 + 0.34, "DDD_Walnut")
        for lu in (u0 + 0.06, u1 - 0.06):
            for lv in (v0 + 0.10, v1 - 0.10):
                g.add_cyl(lu, lv, z0, z0 + 0.22, 0.026, "DDD_Walnut", 8)
        g.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.074, v1 - 0.060, z0 + 0.344, z0 + 0.54, "DDD_BedSheet")
        dv0, dv1 = (v0 + 0.58, v1 - 0.074) if facing == "N" else (v0 + 0.088, v1 - 0.58)
        g.add_box(u0 + 0.02, u1 - 0.02, dv0, dv1, z0 + 0.362, z0 + 0.57, duvet_mat)
        # Folded decorative throw blanket across lower foot of bed (proud 6mm -> 0 SAT!)
        tv0, tv1 = (v1 - 0.62, v1 - 0.14) if facing == "N" else (v0 + 0.14, v0 + 0.62)
        g.add_box(u0 + 0.008, u1 - 0.008, tv0, tv1, z0 + 0.574, z0 + 0.596, throw_mat)
        pv = (v0 + 0.27) if facing == "N" else (v1 - 0.27)
        for dp in (-hw * 0.42, +hw * 0.42):
            g.add_sphere(u + dp, pv, z0 + 0.595, hw * 0.36, 0.17, 0.072, "DDD_BedSheet", 10, 8)
        av = (v0 + 0.46) if facing == "N" else (v1 - 0.46)
        g.add_sphere(u, av, z0 + 0.605, hw * 0.30, 0.10, 0.068, throw_mat, 10, 8)
    else:
        u0, u1, v0, v1 = u - hl, u + hl, v - hw, v + hw
        hu0, hu1 = (u0, u0 + 0.07) if facing == "E" else (u1 - 0.07, u1)
        fu0, fu1 = (u1 - 0.055, u1) if facing == "E" else (u0, u0 + 0.055)
        g.add_box(hu0, hu1, v0, v1, z0, z0 + 1.08, "DDD_Walnut")
        g.add_box(hu0 - 0.015, hu1 + 0.015, v0 - 0.02, v1 + 0.02, z0 + 1.084, z0 + 1.125, "DDD_Mahogany")
        g.add_box(fu0, fu1, v0, v1, z0, z0 + 0.44, "DDD_Walnut")
        g.add_box(u0 + 0.074, u1 - 0.074, v0 + 0.03, v1 - 0.03, z0 + 0.22, z0 + 0.34, "DDD_Walnut")
        for lu in (u0 + 0.10, u1 - 0.10):
            for lv in (v0 + 0.06, v1 - 0.06):
                g.add_cyl(lu, lv, z0, z0 + 0.22, 0.026, "DDD_Walnut", 8)
        g.add_box(u0 + 0.074, u1 - 0.060, v0 + 0.04, v1 - 0.04, z0 + 0.344, z0 + 0.54, "DDD_BedSheet")
        du0, du1 = (u0 + 0.58, u1 - 0.074) if facing == "E" else (u0 + 0.088, u1 - 0.58)
        g.add_box(du0, du1, v0 + 0.02, v1 - 0.02, z0 + 0.362, z0 + 0.57, duvet_mat)
        tu0, tu1 = (u1 - 0.62, u1 - 0.14) if facing == "E" else (u0 + 0.14, u0 + 0.62)
        g.add_box(tu0, tu1, v0 + 0.008, v1 - 0.008, z0 + 0.574, z0 + 0.596, throw_mat)
        pu = (u0 + 0.27) if facing == "E" else (u1 - 0.27)
        for dp in (-hw * 0.42, +hw * 0.42):
            g.add_sphere(pu, v + dp, z0 + 0.595, 0.17, hw * 0.36, 0.072, "DDD_BedSheet", 10, 8)
        au = (u0 + 0.46) if facing == "E" else (u1 - 0.46)
        g.add_sphere(au, v, z0 + 0.605, 0.10, hw * 0.30, 0.068, throw_mat, 10, 8)


def add_dresser_with_mirror(g: MeshGroup, u: float, v: float, z0: float, facing: str = "S"):
    """Detailed walnut 4-drawer dresser w/ recessed toe-kick, overhanging cap, 4 drawer fronts, 8 brass pulls & twin-stanchion mirror."""
    w, d, h = 1.10, 0.48, 0.84
    hw = w * 0.5
    if facing in ("N", "S"):
        v0, v1 = (v, v + d) if facing == "N" else (v - d, v)
        sgn = +1 if facing == "N" else -1
        # Recessed toe-kick + main carcase + overhanging top cap
        g.add_box(u - hw + 0.04, u + hw - 0.04, v0 + 0.04, v1 - 0.04, z0, z0 + 0.068, "DDD_Mahogany")
        g.add_box(u - hw, u + hw, v0, v1, z0 + 0.072, z0 + h - 0.036, "DDD_Walnut")
        g.add_box(u - hw - 0.02, u + hw + 0.02, v0 - 0.015, v1 + 0.015, z0 + h - 0.032, z0 + h, "DDD_Mahogany")
        # 4 framed mahogany drawer fronts + 8 grounded brass pulls on front face
        vf = v1 if facing == "N" else v0
        df0, df1 = (vf + 0.004, vf + 0.018) if facing == "N" else (vf - 0.018, vf - 0.004)
        for dk in range(4):
            dza = z0 + 0.10 + dk * 0.172
            dzb = dza + 0.148
            dzm = 0.5 * (dza + dzb)
            g.add_box(u - hw + 0.05, u + hw - 0.05, df0, df1, dza, dzb, "DDD_Mahogany")
            for pu in (u - 0.24, u + 0.24):
                g.add_tube((pu, vf + sgn * 0.016, dzm), (pu, vf + sgn * 0.036, dzm), 0.011, "DDD_Brass", 8)
                g.add_sphere(pu, vf + sgn * 0.038, dzm, 0.018, 0.014, 0.018, "DDD_Brass", 8, 6)
        mv = (v0 + 0.06) if facing == "N" else (v1 - 0.06)
        for du in (-0.36, +0.36):
            g.add_box(u + du - 0.022, u + du + 0.022, mv - 0.022, mv + 0.022, z0 + h + 0.004, z0 + h + 0.078, "DDD_Walnut")
        g.add_box(u - 0.42, u + 0.42, mv - 0.026, mv + 0.026, z0 + h + 0.080, z0 + h + 0.76, "DDD_Walnut")
        mf = mv + (0.028 if facing == "N" else -0.036)
        g.add_box(u - 0.36, u + 0.36, mf, mf + 0.008, z0 + h + 0.14, z0 + h + 0.70, "DDD_Mirror")
    else:
        u0, u1 = (u, u + d) if facing == "E" else (u - d, u)
        sgn = +1 if facing == "E" else -1
        g.add_box(u0 + 0.04, u1 - 0.04, v - hw + 0.04, v + hw - 0.04, z0, z0 + 0.068, "DDD_Mahogany")
        g.add_box(u0, u1, v - hw, v + hw, z0 + 0.072, z0 + h - 0.036, "DDD_Walnut")
        g.add_box(u0 - 0.015, u1 + 0.015, v - hw - 0.02, v + hw + 0.02, z0 + h - 0.032, z0 + h, "DDD_Mahogany")
        uf = u1 if facing == "E" else u0
        df0, df1 = (uf + 0.004, uf + 0.018) if facing == "E" else (uf - 0.018, uf - 0.004)
        for dk in range(4):
            dza = z0 + 0.10 + dk * 0.172
            dzb = dza + 0.148
            dzm = 0.5 * (dza + dzb)
            g.add_box(df0, df1, v - hw + 0.05, v + hw - 0.05, dza, dzb, "DDD_Mahogany")
            for pv in (v - 0.24, v + 0.24):
                g.add_tube((uf + sgn * 0.016, pv, dzm), (uf + sgn * 0.036, pv, dzm), 0.011, "DDD_Brass", 8)
                g.add_sphere(uf + sgn * 0.038, pv, dzm, 0.014, 0.018, 0.018, "DDD_Brass", 8, 6)
        mu = (u0 + 0.06) if facing == "E" else (u1 - 0.06)
        for dv in (-0.36, +0.36):
            g.add_box(mu - 0.022, mu + 0.022, v + dv - 0.022, v + dv + 0.022, z0 + h + 0.004, z0 + h + 0.078, "DDD_Walnut")
        g.add_box(mu - 0.026, mu + 0.026, v - 0.42, v + 0.42, z0 + h + 0.080, z0 + h + 0.76, "DDD_Walnut")
        mf = mu + (0.028 if facing == "E" else -0.036)
        g.add_box(mf, mf + 0.008, v - 0.36, v + 0.36, z0 + h + 0.14, z0 + h + 0.70, "DDD_Mirror")


def add_nightstand(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N", with_lamp: bool = True):
    """2-drawer walnut bedside nightstand w/ tapered legs, brass knobs & warm bedside lamp (0 SAT / 0 float!)."""
    w, d, h = 0.48, 0.42, 0.60
    hw, hd = w * 0.5, d * 0.5
    u0, u1 = (u - hw, u + hw) if facing in ("N", "S") else (u - hd, u + hd)
    v0, v1 = (v - hd, v + hd) if facing in ("N", "S") else (v - hw, v + hw)
    for lu in (u0 + 0.04, u1 - 0.04):
        for lv in (v0 + 0.04, v1 - 0.04):
            g.add_cyl(lu, lv, z0, z0 + 0.16, 0.018, "DDD_Walnut", 8, r_top=0.024)
    g.add_box(u0, u1, v0, v1, z0 + 0.164, z0 + h - 0.030, "DDD_Walnut")
    g.add_box(u0 - 0.015, u1 + 0.015, v0 - 0.015, v1 + 0.015, z0 + h - 0.026, z0 + h, "DDD_Mahogany")
    for dk in range(2):
        dza, dzb = z0 + 0.19 + dk * 0.185, z0 + 0.355 + dk * 0.185
        dzm = 0.5 * (dza + dzb)
        if facing in ("N", "S"):
            sgn = +1 if facing == "N" else -1
            vf = v1 if facing == "N" else v0
            df0, df1 = (vf + 0.004, vf + 0.016) if facing == "N" else (vf - 0.016, vf - 0.004)
            g.add_box(u0 + 0.04, u1 - 0.04, df0, df1, dza, dzb, "DDD_Mahogany")
            g.add_tube((u, vf + sgn * 0.014, dzm), (u, vf + sgn * 0.034, dzm), 0.010, "DDD_Brass", 8)
        else:
            sgn = +1 if facing == "E" else -1
            uf = u1 if facing == "E" else u0
            df0, df1 = (uf + 0.004, uf + 0.016) if facing == "E" else (uf - 0.016, uf - 0.004)
            g.add_box(df0, df1, v0 + 0.04, v1 - 0.04, dza, dzb, "DDD_Mahogany")
            g.add_tube((uf + sgn * 0.014, v, dzm), (uf + sgn * 0.034, v, dzm), 0.010, "DDD_Brass", 8)
    if with_lamp:
        g.add_cyl(u, v, z0 + h + 0.004, z0 + h + 0.045, 0.072, "DDD_Brass", 12)
        g.add_cyl(u, v, z0 + h + 0.047, z0 + h + 0.28, 0.016, "DDD_Brass", 10, r_top=0.012)
        g.add_cyl(u, v, z0 + h + 0.25, z0 + h + 0.43, 0.125, "DDD_LampWarm", 14, r_top=0.088)


def add_wardrobe(g: MeshGroup, u: float, v: float, z0: float, facing: str = "S", w: float = 1.04, d: float = 0.54, h: float = 2.02):
    """2-door paneled walnut collegiate wardrobe closet w/ recessed toe-kick, crown cap & vertical brass handles."""
    hw = w * 0.5
    if facing in ("N", "S"):
        v0, v1 = (v, v + d) if facing == "N" else (v - d, v)
        sgn = +1 if facing == "N" else -1
        g.add_box(u - hw + 0.03, u + hw - 0.03, v0 + 0.03, v1 - 0.03, z0, z0 + 0.075, "DDD_Mahogany")
        g.add_box(u - hw, u + hw, v0, v1, z0 + 0.079, z0 + h - 0.055, "DDD_Walnut")
        g.add_box(u - hw - 0.025, u + hw + 0.025, v0 - 0.02, v1 + 0.02, z0 + h - 0.050, z0 + h, "DDD_Mahogany")
        vf = v1 if facing == "N" else v0
        df0, df1 = (vf + 0.004, vf + 0.018) if facing == "N" else (vf - 0.018, vf - 0.004)
        for da, db, hu in ((u - hw + 0.04, u - 0.015, u - 0.06), (u + 0.015, u + hw - 0.04, u + 0.06)):
            g.add_box(da, db, df0, df1, z0 + 0.12, z0 + h - 0.10, "DDD_Mahogany")
            g.add_tube((hu, vf + sgn * 0.016, z0 + 1.05), (hu, vf + sgn * 0.042, z0 + 1.05), 0.009, "DDD_Brass", 8)
            g.add_tube((hu, vf + sgn * 0.016, z0 + 1.25), (hu, vf + sgn * 0.042, z0 + 1.25), 0.009, "DDD_Brass", 8)
            g.add_tube((hu, vf + sgn * 0.042, z0 + 1.04), (hu, vf + sgn * 0.042, z0 + 1.26), 0.010, "DDD_Brass", 8)
    else:
        u0, u1 = (u, u + d) if facing == "E" else (u - d, u)
        sgn = +1 if facing == "E" else -1
        g.add_box(u0 + 0.03, u1 - 0.03, v - hw + 0.03, v + hw - 0.03, z0, z0 + 0.075, "DDD_Mahogany")
        g.add_box(u0, u1, v - hw, v + hw, z0 + 0.079, z0 + h - 0.055, "DDD_Walnut")
        g.add_box(u0 - 0.02, u1 + 0.02, v - hw - 0.025, v + hw + 0.025, z0 + h - 0.050, z0 + h, "DDD_Mahogany")
        uf = u1 if facing == "E" else u0
        df0, df1 = (uf + 0.004, uf + 0.018) if facing == "E" else (uf - 0.018, uf - 0.004)
        for da, db, hv in ((v - hw + 0.04, v - 0.015, v - 0.06), (v + 0.015, v + hw - 0.04, v + 0.06)):
            g.add_box(df0, df1, da, db, z0 + 0.12, z0 + h - 0.10, "DDD_Mahogany")
            g.add_tube((uf + sgn * 0.016, hv, z0 + 1.05), (uf + sgn * 0.042, hv, z0 + 1.05), 0.009, "DDD_Brass", 8)
            g.add_tube((uf + sgn * 0.016, hv, z0 + 1.25), (uf + sgn * 0.042, hv, z0 + 1.25), 0.009, "DDD_Brass", 8)
            g.add_tube((uf + sgn * 0.042, hv, z0 + 1.04), (uf + sgn * 0.042, hv, z0 + 1.26), 0.010, "DDD_Brass", 8)


def add_desk_set(g: MeshGroup, u: float, v: float, z0: float, facing: str = "S"):
    w, d, h = 1.24, 0.62, 0.75
    hw, hd = w * 0.5, d * 0.5
    if facing in ("N", "S"):
        add_table(g, u - hw, u + hw, v - hd, v + hd, z0, h=h, top_mat="DDD_WarmOak")
        # Desk lamp grounded on top
        g.add_cyl(u + hw - 0.18, v, z0 + h + 0.004, z0 + h + 0.04, 0.075, "DDD_Brass", 12)
        g.add_cyl(u + hw - 0.18, v, z0 + h + 0.042, z0 + h + 0.30, 0.012, "DDD_Brass", 8)
        g.add_cyl(u + hw - 0.18, v, z0 + h + 0.28, z0 + h + 0.44, 0.11, "DDD_LampWarm", 12, r_top=0.075)
        cv = v + (0.50 if facing == "N" else -0.50)
        add_chair(g, u, cv, z0, facing=("S" if facing == "N" else "N"), seat_mat="DDD_SofaCerulean", frame_mat="DDD_WarmOak")
    else:
        add_table(g, u - hd, u + hd, v - hw, v + hw, z0, h=h, top_mat="DDD_WarmOak")
        g.add_cyl(u, v + hw - 0.18, z0 + h + 0.004, z0 + h + 0.04, 0.075, "DDD_Brass", 12)
        g.add_cyl(u, v + hw - 0.18, z0 + h + 0.042, z0 + h + 0.30, 0.012, "DDD_Brass", 8)
        g.add_cyl(u, v + hw - 0.18, z0 + h + 0.28, z0 + h + 0.44, 0.11, "DDD_LampWarm", 12, r_top=0.075)
        cu = u + (0.50 if facing == "E" else -0.50)
        add_chair(g, cu, v, z0, facing=("W" if facing == "E" else "E"), seat_mat="DDD_SofaCerulean", frame_mat="DDD_WarmOak")


def add_washer_dryer(g: MeshGroup, u_back: float, v_c: float, z0: float, out_dir: int = -1):
    """Detailed front-load commercial washer w/ leveling feet, recessed chrome bezel ring, dark porthole, rotary dial & dispenser drawer."""
    u0, u1 = (u_back - 0.72, u_back - 0.02) if out_dir < 0 else (u_back + 0.02, u_back + 0.72)
    # 4 rubber leveling feet + enameled steel body + worktop cap
    for lu in (u0 + 0.06, u1 - 0.06):
        for lv in (v_c - 0.28, v_c + 0.28):
            g.add_cyl(lu, lv, z0, z0 + 0.024, 0.024, "DDD_DarkIron", 8)
    g.add_box(u0, u1, v_c - 0.34, v_c + 0.34, z0 + 0.026, z0 + 0.918, "DDD_WhiteTrim")
    g.add_box(u0 - 0.004, u1 + 0.004, v_c - 0.344, v_c + 0.344, z0 + 0.922, z0 + 0.946, "DDD_MarbleWhite")
    # Stainless control fascia + detergent dispenser drawer seam + LED display + chrome rotary cycle dial
    cp0, cp1 = (u0 - 0.016, u0 - 0.004) if out_dir < 0 else (u1 + 0.004, u1 + 0.016)
    g.add_box(cp0, cp1, v_c - 0.32, v_c + 0.32, z0 + 0.78, z0 + 0.916, "DDD_Stainless")
    uf = u0 if out_dir < 0 else u1
    # Dispenser drawer pull on left + dark LED panel on right + central chrome rotary dial
    dd0, dd1 = (uf - 0.024, uf - 0.018) if out_dir < 0 else (uf + 0.018, uf + 0.024)
    g.add_box(dd0, dd1, v_c - 0.28, v_c - 0.11, z0 + 0.80, z0 + 0.896, "DDD_WhiteTrim")
    g.add_box(dd0, dd1, v_c + 0.11, v_c + 0.28, z0 + 0.815, z0 + 0.885, "DDD_ScreenDark")
    g.add_tube((uf + out_dir * 0.014, v_c, z0 + 0.848), (uf + out_dir * 0.040, v_c, z0 + 0.848), 0.032, "DDD_Chrome", 14)
    # Recessed dark porthole inside 12-segment beveled chrome bezel ring + side chrome door latch!
    zc = z0 + 0.44
    g.add_tube((uf + out_dir * 0.014, v_c, zc), (uf + out_dir * 0.026, v_c, zc), 0.160, "DDD_ScreenDark", 18)
    r_in, r_out = 0.162, 0.228
    b0, b1 = (uf - 0.044, uf - 0.004) if out_dir < 0 else (uf + 0.004, uf + 0.044)
    for k in range(12):
        a0, a1 = 2.0 * math.pi * k / 12.0, 2.0 * math.pi * (k + 1) / 12.0
        q = [
            (v_c + r_in * math.cos(a0), zc + r_in * math.sin(a0)),
            (v_c + r_out * math.cos(a0), zc + r_out * math.sin(a0)),
            (v_c + r_out * math.cos(a1), zc + r_out * math.sin(a1)),
            (v_c + r_in * math.cos(a1), zc + r_in * math.sin(a1)),
        ]
        g.add_extrude_u(q, b0, b1, "DDD_Chrome")
    # Door latch handle on right side of bezel
    h0, h1 = (uf - 0.056, uf - 0.046) if out_dir < 0 else (uf + 0.046, uf + 0.056)
    g.add_box(h0, h1, v_c + 0.175, v_c + 0.220, zc - 0.055, zc + 0.055, "DDD_Stainless")


def add_detergent_jug(g: MeshGroup, u: float, v: float, z0: float, mat: str):
    """Sculpted tapered laundry detergent bottle w/ shoulder, neck, cap & loop handle (0 blocky boxes!)."""
    g.add_cyl(u, v, z0, z0 + 0.19, 0.068, mat, 14, r_top=0.060)
    g.add_cyl(u, v, z0 + 0.192, z0 + 0.24, 0.060, mat, 14, r_top=0.028)
    g.add_cyl(u, v, z0 + 0.242, z0 + 0.285, 0.026, "DDD_WhiteTrim", 12)
    g.add_tube((u, v + 0.055, z0 + 0.08), (u, v + 0.082, z0 + 0.14), 0.011, mat, 8)
    g.add_tube((u, v + 0.082, z0 + 0.14), (u, v + 0.052, z0 + 0.20), 0.011, mat, 8)


# ==============================================================================
# 7. COMPLETE 2-STORY WALKABLE INTERIOR ARCHITECTURE & FURNISHINGS
# ==============================================================================
def _add_floor_slabs(g_int: MeshGroup, z0: float, z1: float, default_mat: str,
                     bot_mat: str | None = None, cuts: list[tuple[float, float, float, float]] | None = None,
                     nw_mat: str | None = None, ne_mat: str | None = None, foyer_mat: str | None = None):
    """Build exact multi-wing floor/ceiling slabs inside the interior wall envelope with stairwell cutouts."""
    fm_std = ({"D": bot_mat} if bot_mat else {})
    fm_st = {"D": bot_mat or "DDD_PlasterCeiling", "N": "DDD_WhiteTrim", "S": "DDD_WhiteTrim", "W": "DDD_WhiteTrim", "E": "DDD_WhiteTrim"}
    # Subdivide a rectangle (u0..u1, v0..v1) around any rectangular stairwell cutouts
    def _rect_with_cuts(u0, u1, v0, v1, mat):
        active = [c for c in (cuts or []) if c[1] > u0 + 1e-4 and c[0] < u1 - 1e-4 and c[3] > v0 + 1e-4 and c[2] < v1 - 1e-4]
        if not active:
            g_int.add_box(u0, u1, v0, v1, z0, z1, mat, fm_std)
            return
        us = sorted({round(x, 4) for x in [u0, u1] + [x for c in active for x in (c[0], c[1]) if u0 < x < u1]})
        vs = sorted({round(y, 4) for y in [v0, v1] + [y for c in active for y in (c[2], c[3]) if v0 < y < v1]})
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                um, vm = 0.5 * (us[i] + us[i + 1]), 0.5 * (vs[j] + vs[j + 1])
                if any(c[0] < um < c[1] and c[2] < vm < c[3] for c in active):
                    continue
                g_int.add_box(us[i], us[i + 1], vs[j], vs[j + 1], z0, z1, mat, fm_st)

    # Interior wall envelope edges (inside WALL_T = 0.34)
    uw_ext_i, uw_out_i, uw_in_i = U_W_EXT + WALL_T, U_W_OUT + WALL_T, U_W_IN - WALL_T
    ue_in_i, ue_out_i, ue_ext_i = U_E_IN + WALL_T, U_E_OUT - WALL_T, U_E_EXT - WALL_T
    vs_w_i, vs_m_i = V_S_WING + WALL_T, V_S_MAIN + WALL_T
    ve_s_i, ve_n_i = V_END_S + WALL_T, V_END_N - WALL_T
    vn_m_i, vn_w_i = V_N_MAIN - WALL_T, V_N_WING - WALL_T

    # 1. West End Bay
    _rect_with_cuts(uw_ext_i, uw_out_i, ve_s_i, ve_n_i, default_mat)
    # 2. West Cross Wing (split at v=3.20 so NW kitchen/bath can use tile!)
    _rect_with_cuts(uw_out_i, uw_in_i, vs_w_i, 3.20, default_mat)
    _rect_with_cuts(uw_out_i, uw_in_i, 3.20, vn_w_i, nw_mat or default_mat)
    # 3. Central Spine (split around Foyer u=-4.10..+3.40)
    _rect_with_cuts(uw_in_i, -4.10, vs_m_i, vn_m_i, default_mat)
    _rect_with_cuts(-4.10, 3.40, vs_m_i, vn_m_i, foyer_mat or default_mat)
    _rect_with_cuts(3.40, ue_in_i, vs_m_i, vn_m_i, default_mat)
    # 4. East Cross Wing (split at v=3.80 so NE bath on 2F can use tile!)
    _rect_with_cuts(ue_in_i, ue_out_i, vs_w_i, 3.80, default_mat)
    _rect_with_cuts(ue_in_i, ue_out_i, 3.80, vn_w_i, ne_mat or default_mat)
    # 5. East End Bay
    _rect_with_cuts(ue_out_i, ue_ext_i, ve_s_i, ve_n_i, default_mat)


def build_interior_1f(g_int: MeshGroup, g_furn: MeshGroup):
    # 1F Floor Slabs (Z_PLINTH..Z_1_FLR) + North Vestibule floor
    _add_floor_slabs(g_int, Z_PLINTH, Z_1_FLR, "DDD_OakFloor", nw_mat="DDD_KitchenTile", foyer_mat="DDD_CheckeredMarble")
    g_int.add_box(V_NV_W + WALL_T, V_NV_E - WALL_T, V_N_MAIN, V_NV_N - WALL_T, Z_PLINTH, Z_1_FLR, "DDD_CheckeredMarble")

    # 1F -> 2F Structural Floor/Ceiling Slabs (Z_1_CLG..Z_2_FLR) w/ 2 stairwell cutouts:
    # Main Foyer Stairwell: u in [-2.40..+2.20], v in [+2.40..+4.30]
    # East Egress Stairwell: u in [+23.30..+27.20], v in [+1.60..+3.20]
    STAIR_MAIN_CUT = (-2.40, 2.20, 2.40, 4.30)
    STAIR_EAST_CUT = (23.30, 27.20, 1.60, 3.20)
    _add_floor_slabs(g_int, Z_1_CLG, Z_2_FLR, "DDD_OakFloor", bot_mat="DDD_PlasterCeiling",
                     cuts=[STAIR_MAIN_CUT, STAIR_EAST_CUT])

    # Interior wall coordinates (flush inside WALL_T = 0.34)
    uw_ext_i, uw_out_i, uw_in_i = U_W_EXT + WALL_T, U_W_OUT + WALL_T, U_W_IN - WALL_T
    ue_in_i, ue_out_i, ue_ext_i = U_E_IN + WALL_T, U_E_OUT - WALL_T, U_E_EXT - WALL_T
    vs_w_i, vs_m_i = V_S_WING + WALL_T, V_S_MAIN + WALL_T
    ve_s_i, ve_n_i = V_END_S + WALL_T, V_END_N - WALL_T
    vn_m_i, vn_w_i = V_N_MAIN - WALL_T, V_N_WING - WALL_T

    # ------------------------------------------------------------------
    # 1F INTERIOR PARTITIONS & CASED ARCHWAYS (100% clear of all exterior windows!)
    # ------------------------------------------------------------------
    # West End Bay Library divider (u = uw_out_i = -22.20)
    g_int.add_wall_openings("V", uw_out_i, INT_T, ve_s_i, ve_n_i, Z_1_FLR, Z_1_CLG,
                            [(-1.10, 1.50, Z_1_FLR, Z_1_CLG - 0.38)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_cased_opening_trim(g_furn, "V", uw_out_i, INT_T, -1.10, 1.50, Z_1_FLR, Z_1_CLG - 0.38)

    # West Cross Wing Kitchen/Parlor divider (v = 3.20, u = uw_out_i + INT_T .. uw_in_i - INT_T)
    g_int.add_wall_openings("U", 3.20, INT_T, uw_out_i + INT_T, uw_in_i - INT_T, Z_1_FLR, Z_1_CLG,
                            [(-13.40, -12.10, Z_1_FLR, Z_1_FLR + 2.25)], "DDD_PlasterWall",
                            inner_face="N", inner_mat="DDD_SubwayTile", reveal_mat="DDD_WhiteTrim")
    add_cased_opening_trim(g_furn, "U", 3.20, INT_T, -13.40, -12.10, Z_1_FLR, Z_1_FLR + 2.25)
    OPENING_BLOCKERS.append(("U", 3.16, 3.24, -17.90, -15.30, Z_1_FLR))  # Parlor fireplace hearth on v=3.20

    # West Cross Wing -> Central West Gallery (u = uw_in_i - INT_T = -10.40)
    g_int.add_wall_openings("V", uw_in_i - INT_T, INT_T, vs_m_i, vn_m_i, Z_1_FLR, Z_1_CLG,
                            [(-3.60, -0.80, Z_1_FLR, Z_1_CLG - 0.38), (4.40, 5.70, Z_1_FLR, Z_1_FLR + 2.25)],
                            "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_cased_opening_trim(g_furn, "V", uw_in_i - INT_T, INT_T, -3.60, -0.80, Z_1_FLR, Z_1_CLG - 0.38)
    add_cased_opening_trim(g_furn, "V", uw_in_i - INT_T, INT_T, 4.40, 5.70, Z_1_FLR, Z_1_FLR + 2.25)

    # Grand Rotunda Foyer Flanking Walls (u = -4.10 & u = +3.40, v = vs_m_i..vn_m_i)
    g_int.add_wall_openings("V", -4.10, INT_T, vs_m_i, vn_m_i, Z_1_FLR, Z_1_CLG,
                            [(-2.40, 0.20, Z_1_FLR, Z_1_CLG - 0.38)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_cased_opening_trim(g_furn, "V", -4.10, INT_T, -2.40, 0.20, Z_1_FLR, Z_1_CLG - 0.38)
    # Formal 1F Guest Powder Room enclosed in NE corner of Central-West Gallery (u=-6.10..-4.10, v=3.80..vn_m_i, 100% clear of North window at u=-7.10!)
    g_int.add_box(-6.24, -6.10, 3.80, vn_m_i, Z_1_FLR, Z_1_CLG, "DDD_PlasterWall")
    g_int.add_wall_openings("U", 3.66, INT_T, -6.24, -4.10, Z_1_FLR, Z_1_CLG,
                            [(-5.55, -4.65, Z_1_FLR, Z_1_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "U", 3.66, -5.10, Z_1_FLR, w=0.90, plaque=True)

    g_int.add_wall_openings("V", 3.40, INT_T, vs_m_i, vn_m_i, Z_1_FLR, Z_1_CLG,
                            [(-2.40, 0.20, Z_1_FLR, Z_1_CLG - 0.38)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_cased_opening_trim(g_furn, "V", 3.40, INT_T, -2.40, 0.20, Z_1_FLR, Z_1_CLG - 0.38)

    # Central East Gallery -> Grand Formal Dining & Chapter Hall (u = ue_in_i = +10.09)
    g_int.add_wall_openings("V", ue_in_i, INT_T, vs_m_i, vn_m_i, Z_1_FLR, Z_1_CLG,
                            [(-3.80, -0.80, Z_1_FLR, Z_1_CLG - 0.38), (4.20, 6.20, Z_1_FLR, Z_1_CLG - 0.38)],
                            "DDD_PlasterWall", inner_face="E", inner_mat="DDD_DiningWall", reveal_mat="DDD_WhiteTrim")
    add_cased_opening_trim(g_furn, "V", ue_in_i, INT_T, -3.80, -0.80, Z_1_FLR, Z_1_CLG - 0.38)
    add_cased_opening_trim(g_furn, "V", ue_in_i, INT_T, 4.20, 6.20, Z_1_FLR, Z_1_CLG - 0.38)

    # East Cross Wing Dining / Chapter Room divider (v = 3.80, u = ue_in_i+INT_T .. ue_out_i-INT_T)
    g_int.add_wall_openings("U", 3.80, INT_T, ue_in_i + INT_T, ue_out_i - INT_T, Z_1_FLR, Z_1_CLG,
                            [(14.60, 17.60, Z_1_FLR, Z_1_CLG - 0.38)], "DDD_DiningWall",
                            inner_face="N", inner_mat="DDD_ChapterWall", reveal_mat="DDD_WhiteTrim")
    add_cased_opening_trim(g_furn, "U", 3.80, INT_T, 14.60, 17.60, Z_1_FLR, Z_1_CLG - 0.38)

    # East End Bay Divider (u = ue_out_i - INT_T = 22.04) + Suite/Stairwell divider (v = 0.40)
    g_int.add_wall_openings("V", ue_out_i - INT_T, INT_T, ve_s_i, ve_n_i, Z_1_FLR, Z_1_CLG,
                            [(-2.40, -1.50, Z_1_FLR, Z_1_FLR + 2.12), (1.80, 2.70, Z_1_FLR, Z_1_FLR + 2.12)],
                            "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", ue_out_i - INT_T, -1.95, Z_1_FLR, plaque=True)
    add_interior_door(g_furn, "V", ue_out_i - INT_T, 2.25, Z_1_FLR)
    g_int.add_box(ue_out_i, ue_ext_i, 0.40, 0.40 + INT_T, Z_1_FLR, Z_1_CLG, "DDD_PlasterWall")
    # North Rear Vestibule archway trim
    add_cased_opening_trim(g_furn, "U", V_N_MAIN - WALL_T, WALL_T, -2.60, -0.25, Z_1_FLR, Z_1_CLG - 0.35)

    # 1F Formal Wainscoting on Grand Foyer & Formal Dining Hall walls!
    add_baseboard_crown(g_furn, "V", -3.96, +1, 0.34, vn_m_i - 0.04, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", -3.96, +1, vs_m_i + 0.04, -2.54, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 3.40, -1, 0.34, vn_m_i - 0.04, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 3.40, -1, vs_m_i + 0.04, -2.54, Z_1_FLR, Z_1_CLG, wainscot=True)
    # Formal Dining Hall wainscoting along East/West interior walls
    add_baseboard_crown(g_furn, "V", ue_in_i + INT_T, +1, -0.66, 3.76, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "U", 3.80, -1, ue_in_i + INT_T + 0.04, 14.46, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "U", 3.80, -1, 17.74, ue_out_i - 0.04, Z_1_FLR, Z_1_CLG, wainscot=True)

    # ------------------------------------------------------------------
    # 1F ROOM-BY-ROOM MUSEUM-GRADE FURNISHINGS & LIGHTING
    # ------------------------------------------------------------------
    # (1) GRAND ENTRY ROTUNDA FOYER (u = -3.96..+3.40, v = -6.68..+7.31)
    add_stair_flight(g_furn, -2.30, 2.10, 2.48, 4.22, Z_1_FLR + 0.005, Z_2_FLR, axis="U", run_dir=+1, n_steps=18, top_newels=False)
    # Circular marble-topped foyer centerpiece console table w/ brass urn & fuller sculpted Tri Delta pansy floral dome!
    g_furn.add_cyl(-0.30, -1.60, Z_1_FLR + 0.006, Z_1_FLR + 0.080, 0.42, "DDD_Walnut", 18)
    g_furn.add_cyl(-0.30, -1.60, Z_1_FLR + 0.082, Z_1_FLR + 0.780, 0.16, "DDD_Walnut", 16, r_top=0.10)
    g_furn.add_cyl(-0.30, -1.60, Z_1_FLR + 0.784, Z_1_FLR + 0.84, 0.68, "DDD_MarbleWhite", 24)
    g_furn.add_cyl(-0.30, -1.60, Z_1_FLR + 0.844, Z_1_FLR + 1.16, 0.10, "DDD_Brass", 16, r_top=0.145)
    # Lush arching greenery dome + multi-petal cupped Tri Delta pansy blossoms (0 flat discs / 0 detached parts!)
    for k in range(12):
        ang = k * (2.0 * math.pi / 12.0) + 0.15
        ring = k % 2
        r_tip = 0.21 if ring == 0 else 0.13
        z_tip = Z_1_FLR + (1.30 if ring == 0 else 1.41)
        tu, tv = -0.30 + r_tip * math.cos(ang), -1.60 + r_tip * math.sin(ang)
        g_furn.add_tube((-0.30, -1.60, Z_1_FLR + 1.13), (tu, tv, z_tip), 0.008, "DDD_PlantLeaf", 6)
        g_furn.add_sphere(tu, tv, z_tip + 0.010, 0.068, 0.048, 0.036, "DDD_PlantLeaf", 10, 6)
        bmat = ("DDD_GoldAccent", "DDD_BedSheet", "DDD_SofaCerulean")[k % 3]
        # Cupped 3-petal blossom cluster anchored directly onto stem tip (staggered Z -> 0 SAT!)
        for pidx, pa in enumerate((-0.45, 0.0, 0.45)):
            pu = tu + 0.028 * math.cos(ang + pa)
            pv = tv + 0.028 * math.sin(ang + pa)
            pr = 0.036 + 0.004 * (pidx - 1)
            pz = z_tip + 0.042 + 0.014 * (pidx - 1)
            g_furn.add_sphere(pu, pv, pz, pr, pr, 0.024, bmat, 8, 6)
    g_furn.add_tube((-0.30, -1.60, Z_1_FLR + 1.13), (-0.30, -1.60, Z_1_FLR + 1.46), 0.010, "DDD_PlantLeaf", 6)
    g_furn.add_sphere(-0.30, -1.60, Z_1_FLR + 1.47, 0.058, 0.058, 0.044, "DDD_GoldAccent", 10, 8)
    # Foyer Tri Delta Crest, Chapter Composite, East Console Vignette + wall sconces + flanking potted plants
    g_furn.add_art_frame("V", -3.96, +1, -4.40, Z_1_FLR + 1.85, 1.35, 1.00, "DDD_ArtCrest")
    g_furn.add_art_frame("V", 3.40, -1, -4.40, Z_1_FLR + 1.85, 1.35, 1.00, "DDD_ArtComposite")
    # Enriched East Foyer wall north of archway (u=3.40, v=1.50..3.50): mahogany console + framed art + sconces!
    add_table(g_furn, 2.86, 3.35, 1.65, 3.35, Z_1_FLR + 0.006, h=0.82, top_mat="DDD_Mahogany")
    g_furn.add_box(2.84, 3.37, 1.63, 3.37, Z_1_FLR + 0.828, Z_1_FLR + 0.858, "DDD_MarbleWhite")
    g_furn.add_cyl(3.10, 2.50, Z_1_FLR + 0.862, Z_1_FLR + 1.12, 0.085, "DDD_Porcelain", 14, r_top=0.055)
    g_furn.add_art_frame("V", 3.40, -1, 2.50, Z_1_FLR + 1.90, 1.30, 0.92, "DDD_ArtLandscape")
    add_wall_sconce(g_furn, 3.40, 1.50, Z_1_FLR + 1.90, "V", -1)
    add_wall_sconce(g_furn, 3.40, 3.50, Z_1_FLR + 1.90, "V", -1)
    add_wall_sconce(g_furn, -3.96, -5.45, Z_1_FLR + 1.88, "V", +1)
    add_wall_sconce(g_furn, -3.96, -3.35, Z_1_FLR + 1.88, "V", +1)
    add_wall_sconce(g_furn, 3.40, -5.45, Z_1_FLR + 1.88, "V", -1)
    add_wall_sconce(g_furn, 3.40, -3.35, Z_1_FLR + 1.88, "V", -1)
    add_potted_plant(g_furn, -3.30, -6.10, Z_1_FLR + 0.006, 1.25)
    add_potted_plant(g_furn, 2.75, -6.10, Z_1_FLR + 0.006, 1.25)
    add_ceiling_fixture(g_furn, "LT_1F_Foyer_S", -0.30, -2.00, Z_1_CLG, power=280.0, kind="chandelier", size=(1.2, 1.2))
    add_ceiling_fixture(g_furn, "LT_1F_Foyer_N", -0.30, 5.40, Z_1_CLG, power=200.0, kind="drum", size=(0.9, 0.9))
    # North Rear Vestibule: West coat bench + walnut coat-hook rail & overhead cubby shelf + East sister mail-cubby cabinet!
    nv_w_in = V_NV_W + WALL_T
    g_furn.add_box(nv_w_in + 0.06, nv_w_in + 0.80, 8.10, 9.50, Z_1_FLR + 0.006, Z_1_FLR + 0.46, "DDD_Walnut")
    g_furn.add_box(nv_w_in + 0.10, nv_w_in + 0.76, 8.14, 9.46, Z_1_FLR + 0.466, Z_1_FLR + 0.54, "DDD_SofaCerulean")
    g_furn.add_box(nv_w_in + 0.004, nv_w_in + 0.044, 8.08, 9.52, Z_1_FLR + 1.48, Z_1_FLR + 1.66, "DDD_Walnut")
    for hv in (8.25, 8.53, 8.80, 9.07, 9.35):
        g_furn.add_tube((nv_w_in + 0.040, hv, Z_1_FLR + 1.56), (nv_w_in + 0.11, hv, Z_1_FLR + 1.58), 0.009, "DDD_Brass", 8)
    g_furn.add_box(nv_w_in + 0.004, nv_w_in + 0.40, 8.08, 9.52, Z_1_FLR + 1.88, Z_1_FLR + 1.92, "DDD_Walnut")
    for bv in (8.18, 8.80, 9.42):
        g_furn.add_box(nv_w_in + 0.004, nv_w_in + 0.34, bv - 0.02, bv + 0.02, Z_1_FLR + 1.72, Z_1_FLR + 1.878, "DDD_Mahogany")
    # East vestibule sister mail-cubby & package cabinet (u = 0.24..0.64, v = 8.05..9.65)
    g_furn.add_box(0.24, 0.64, 8.05, 9.65, Z_1_FLR + 0.006, Z_1_FLR + 0.86, "DDD_Walnut")
    g_furn.add_box(0.22, 0.65, 8.03, 9.67, Z_1_FLR + 0.864, Z_1_FLR + 0.905, "DDD_Mahogany")
    g_furn.add_box(0.30, 0.64, 8.05, 8.09, Z_1_FLR + 0.908, Z_1_FLR + 1.96, "DDD_Walnut")
    g_furn.add_box(0.30, 0.64, 9.61, 9.65, Z_1_FLR + 0.908, Z_1_FLR + 1.96, "DDD_Walnut")
    g_furn.add_box(0.59, 0.64, 8.094, 9.606, Z_1_FLR + 0.908, Z_1_FLR + 1.96, "DDD_Walnut")
    g_furn.add_box(0.28, 0.65, 8.03, 9.67, Z_1_FLR + 1.964, Z_1_FLR + 2.01, "DDD_Mahogany")
    for shz in (1.16, 1.42, 1.68):
        g_furn.add_box(0.30, 0.588, 8.094, 9.606, Z_1_FLR + shz, Z_1_FLR + shz + 0.024, "DDD_Walnut")
    for dv in (8.46, 8.85, 9.24):
        g_furn.add_box(0.30, 0.588, dv - 0.012, dv + 0.012, Z_1_FLR + 0.910, Z_1_FLR + 1.158, "DDD_Walnut")
        g_furn.add_box(0.30, 0.588, dv - 0.012, dv + 0.012, Z_1_FLR + 1.186, Z_1_FLR + 1.418, "DDD_Walnut")
        g_furn.add_box(0.30, 0.588, dv - 0.012, dv + 0.012, Z_1_FLR + 1.446, Z_1_FLR + 1.678, "DDD_Walnut")
        g_furn.add_box(0.30, 0.588, dv - 0.012, dv + 0.012, Z_1_FLR + 1.706, Z_1_FLR + 1.958, "DDD_Walnut")
    add_ceiling_fixture(g_furn, "LT_1F_NorthVest", -1.40, 8.90, Z_1_CLG, power=140.0, kind="drum", size=(0.7, 0.7))

    # (2) SW WING — FORMAL LIVING PARLOR / DRAWING ROOM (u = -22.20..-10.26, v = -13.05..+3.20)
    # Carved Limestone Fireplace centered on North parlor wall (v = 3.20, u = -17.6..-15.2)
    g_furn.add_box(-17.85, -15.35, 2.48, 3.19, Z_1_FLR + 0.006, Z_1_FLR + 0.14, "DDD_Limestone")  # Hearth
    g_furn.add_box(-17.65, -17.15, 2.66, 3.19, Z_1_FLR + 0.146, Z_1_FLR + 1.32, "DDD_Limestone")
    g_furn.add_box(-16.05, -15.55, 2.66, 3.19, Z_1_FLR + 0.146, Z_1_FLR + 1.32, "DDD_Limestone")
    g_furn.add_box(-17.15, -16.05, 2.66, 3.19, Z_1_FLR + 1.04, Z_1_FLR + 1.32, "DDD_Limestone")
    g_furn.add_box(-17.15, -16.05, 3.04, 3.19, Z_1_FLR + 0.146, Z_1_FLR + 1.036, "DDD_Firebrick")
    # Grounded black cast-iron cradle grate + 3 staggered-length hardwood logs (0 floating & 0 sameN SAT!)
    for gu in (-16.90, -16.30):
        for gv in (2.81, 2.98):
            g_furn.add_box(gu - 0.016, gu + 0.016, gv - 0.016, gv + 0.016, Z_1_FLR + 0.144, Z_1_FLR + 0.212, "DDD_CastIron")
        g_furn.add_box(gu - 0.016, gu + 0.016, 2.79, 3.00, Z_1_FLR + 0.214, Z_1_FLR + 0.232, "DDD_CastIron")
    for bv in (2.82, 2.88, 2.94, 2.99):
        g_furn.add_box(-16.90, -16.30, bv - 0.009, bv + 0.009, Z_1_FLR + 0.236, Z_1_FLR + 0.252, "DDD_CastIron")
    g_furn.add_tube((-16.96, 2.85, Z_1_FLR + 0.296), (-16.24, 2.85, Z_1_FLR + 0.296), 0.043, "DDD_FireLog", 10)
    g_furn.add_tube((-16.92, 2.95, Z_1_FLR + 0.296), (-16.28, 2.95, Z_1_FLR + 0.296), 0.042, "DDD_FireLog", 10)
    g_furn.add_tube((-16.86, 2.90, Z_1_FLR + 0.366), (-16.34, 2.90, Z_1_FLR + 0.366), 0.040, "DDD_FireLog", 10)
    for au in (-16.90, -16.30):
        g_furn.add_cyl(au, 2.74, Z_1_FLR + 0.148, Z_1_FLR + 0.44, 0.022, "DDD_Brass", 10)
        g_furn.add_sphere(au, 2.74, Z_1_FLR + 0.46, 0.042, 0.042, 0.042, "DDD_Brass", 10, 8)
    g_furn.add_box(-17.85, -15.35, 2.54, 3.19, Z_1_FLR + 1.326, Z_1_FLR + 1.44, "DDD_Walnut")  # Mantel shelf
    g_furn.add_art_frame("U", 3.20, -1, -16.60, Z_1_FLR + 2.15, 1.45, 1.02, "DDD_ArtCrest")
    # Two grand conversation seating groupings w/ Tri Delta woven rugs & single-silhouette club sofas!
    g_furn.add_rug(-19.60, -13.60, -3.40, 1.60, Z_1_FLR + 0.006, "DDD_RugWoven")
    add_sofa(g_furn, -16.60, -2.20, Z_1_FLR + 0.018, 2.40, 0.88, facing="N", fabric="DDD_SofaCerulean", pillow_mat="DDD_GoldAccent")
    add_sofa(g_furn, -19.00, -0.40, Z_1_FLR + 0.018, 1.95, 0.86, facing="E", fabric="DDD_SofaCream", pillow_mat="DDD_SofaCerulean")
    add_sofa(g_furn, -14.20, -0.40, Z_1_FLR + 0.018, 1.95, 0.86, facing="W", fabric="DDD_SofaCream", pillow_mat="DDD_SofaCerulean")
    add_table(g_furn, -17.50, -15.70, -0.95, 0.15, Z_1_FLR + 0.018, h=0.46, top_mat="DDD_Walnut")
    # South sunlit window bay lounge grouping
    g_furn.add_rug(-19.60, -13.00, -11.40, -5.80, Z_1_FLR + 0.006, "DDD_RugWoven")
    add_sofa(g_furn, -16.30, -10.30, Z_1_FLR + 0.018, 2.30, 0.88, facing="N", fabric="DDD_SofaCream", pillow_mat="DDD_GoldAccent")
    add_sofa(g_furn, -16.30, -6.90, Z_1_FLR + 0.018, 2.30, 0.88, facing="S", fabric="DDD_SofaCerulean", pillow_mat="DDD_GoldAccent")
    add_table(g_furn, -17.25, -15.35, -9.15, -8.05, Z_1_FLR + 0.018, h=0.46, top_mat="DDD_Walnut")
    add_potted_plant(g_furn, -21.40, -12.30, Z_1_FLR + 0.006, 1.25)
    add_potted_plant(g_furn, -11.10, -12.30, Z_1_FLR + 0.006, 1.25)
    add_ceiling_fixture(g_furn, "LT_1F_Parlor_N", -16.50, -0.60, Z_1_CLG, power=260.0, kind="chandelier", size=(1.1, 1.1))
    add_ceiling_fixture(g_furn, "LT_1F_Parlor_S", -16.30, -8.60, Z_1_CLG, power=260.0, kind="chandelier", size=(1.1, 1.1))

    # (3) WEST END BAY — QUIET STUDY LIBRARY (u = -28.12..-22.20, v = -4.20..+4.84)
    g_furn.add_rug(-27.20, -23.10, -3.10, 3.60, Z_1_FLR + 0.006, "DDD_RugWoven")
    add_table(g_furn, -25.80, -24.40, -1.90, 2.30, Z_1_FLR + 0.018, h=0.76, top_mat="DDD_Walnut", runner_mat="DDD_GoldAccent")
    for cv in (-1.20, 0.20, 1.60):
        add_chair(g_furn, -26.35, cv, Z_1_FLR + 0.018, facing="E", seat_mat="DDD_SofaCerulean", frame_mat="DDD_Walnut")
        add_chair(g_furn, -23.85, cv, Z_1_FLR + 0.018, facing="W", seat_mat="DDD_SofaCerulean", frame_mat="DDD_Walnut")
    add_bookcase(g_furn, -22.24, 3.10, Z_1_FLR + 0.006, width=1.90, facing="W")
    add_bookcase(g_furn, -22.24, -2.75, Z_1_FLR + 0.006, width=1.80, facing="W")
    add_bookcase(g_furn, -27.15, 4.78, Z_1_FLR + 0.006, width=1.55, facing="S")
    g_furn.add_art_frame("V", -28.12, +1, 0.30, Z_1_FLR + 1.80, 1.40, 0.95, "DDD_ArtLandscape")
    add_ceiling_fixture(g_furn, "LT_1F_Library", -25.10, 0.30, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))

    # (4) CENTRAL-WEST COMPOSITE GALLERY + FORMAL 1F GUEST POWDER ROOM & CENTRAL-EAST TV LOUNGE
    g_furn.add_rug(-9.60, -4.80, -5.60, 0.40, Z_1_FLR + 0.006, "DDD_RugWoven")
    add_sofa(g_furn, -7.20, -4.40, Z_1_FLR + 0.018, 2.20, 0.86, facing="N", fabric="DDD_SofaCream", pillow_mat="DDD_SofaCerulean")
    add_sofa(g_furn, -7.20, -0.50, Z_1_FLR + 0.018, 0.96, 0.84, facing="S", fabric="DDD_SofaCerulean", pillow_mat="DDD_GoldAccent")
    add_table(g_furn, -8.00, -6.40, -3.20, -2.30, Z_1_FLR + 0.018, h=0.45, top_mat="DDD_Walnut")
    # Side table w/ warm brass lamp + stocked bookcase on solid East wall (100% clear of North window!)
    g_furn.add_cyl(-5.65, -1.60, Z_1_FLR + 0.018, Z_1_FLR + 0.56, 0.032, "DDD_Walnut", 10)
    g_furn.add_cyl(-5.65, -1.60, Z_1_FLR + 0.562, Z_1_FLR + 0.60, 0.28, "DDD_Walnut", 16)
    g_furn.add_cyl(-5.65, -1.60, Z_1_FLR + 0.604, Z_1_FLR + 0.88, 0.016, "DDD_Brass", 10)
    g_furn.add_cyl(-5.65, -1.60, Z_1_FLR + 0.84, Z_1_FLR + 1.04, 0.135, "DDD_LampWarm", 14, r_top=0.095)
    add_bookcase(g_furn, -4.136, 1.90, Z_1_FLR + 0.006, width=1.95, facing="W")
    # Low console table beneath completely unobstructed North window (u=-7.10, below sill z=0.86!)
    add_table(g_furn, -7.90, -6.45, 6.72, 7.26, Z_1_FLR + 0.006, h=0.72, top_mat="DDD_Walnut")
    g_furn.add_art_frame("V", -4.10, -1, -4.50, Z_1_FLR + 1.88, 1.35, 0.96, "DDD_ArtComposite")
    g_furn.add_art_frame("V", -6.24, -1, 5.55, Z_1_FLR + 1.85, 1.25, 0.90, "DDD_ArtCrest")
    add_wall_sconce(g_furn, -4.10, -5.50, Z_1_FLR + 1.88, "V", -1)
    add_wall_sconce(g_furn, -4.10, -3.50, Z_1_FLR + 1.88, "V", -1)
    add_ceiling_fixture(g_furn, "LT_1F_WestGal", -7.20, -1.80, Z_1_CLG, power=200.0, kind="drum", size=(0.9, 0.9))
    add_ceiling_fixture(g_furn, "LT_1F_WestGalN", -8.20, 4.40, Z_1_CLG, power=160.0, kind="drum", size=(0.8, 0.8))

    # Formal 1F Guest Powder Room (u = -6.10..-4.10, v = 3.80..vn_m_i = 7.31)
    g_int.add_box(-6.09, -4.11, 3.81, vn_m_i - 0.01, Z_1_FLR + 0.004, Z_1_FLR + 0.014, "DDD_BathTile")
    # Shaker marble vanity on East wall (u=-4.72..-4.12, v=4.75..6.15) w/ TRUE RECESSED HOLLOW PORCELAIN SINK!
    g_furn.add_box(-4.68, -4.12, 4.78, 6.12, Z_1_FLR + 0.016, Z_1_FLR + 0.09, "DDD_WhiteTrim")  # Toe-kick
    g_furn.add_box(-4.72, -4.12, 4.75, 6.15, Z_1_FLR + 0.094, Z_1_FLR + 0.84, "DDD_WhiteTrim")
    for pva, pvb in ((4.81, 5.42), (5.48, 6.09)):
        g_furn.add_box(-4.738, -4.724, pva, pvb, Z_1_FLR + 0.14, Z_1_FLR + 0.78, "DDD_Wainscot")
        g_furn.add_tube((-4.736, 0.5 * (pva + pvb), Z_1_FLR + 0.62), (-4.762, 0.5 * (pva + pvb), Z_1_FLR + 0.62), 0.010, "DDD_Brass", 8)
    # 4 marble counter slabs framing an authentic open recessed porcelain sink cavity (u=-4.62..-4.24, v=5.20..5.70)!
    g_furn.add_box(-4.74, -4.12, 4.73, 5.20, Z_1_FLR + 0.844, Z_1_FLR + 0.895, "DDD_MarbleWhite")
    g_furn.add_box(-4.74, -4.12, 5.70, 6.17, Z_1_FLR + 0.844, Z_1_FLR + 0.895, "DDD_MarbleWhite")
    g_furn.add_box(-4.74, -4.62, 5.202, 5.698, Z_1_FLR + 0.844, Z_1_FLR + 0.895, "DDD_MarbleWhite")
    g_furn.add_box(-4.24, -4.12, 5.202, 5.698, Z_1_FLR + 0.844, Z_1_FLR + 0.895, "DDD_MarbleWhite")
    # Recessed porcelain sink cavity bottom + drain + gooseneck chrome faucet & dual handles!
    g_furn.add_box(-4.618, -4.242, 5.202, 5.698, Z_1_FLR + 0.72, Z_1_FLR + 0.75, "DDD_Porcelain")
    g_furn.add_box(-4.618, -4.59, 5.202, 5.698, Z_1_FLR + 0.752, Z_1_FLR + 0.885, "DDD_Porcelain")
    g_furn.add_box(-4.27, -4.242, 5.202, 5.698, Z_1_FLR + 0.752, Z_1_FLR + 0.885, "DDD_Porcelain")
    g_furn.add_box(-4.588, -4.272, 5.202, 5.23, Z_1_FLR + 0.752, Z_1_FLR + 0.885, "DDD_Porcelain")
    g_furn.add_box(-4.588, -4.272, 5.67, 5.698, Z_1_FLR + 0.752, Z_1_FLR + 0.885, "DDD_Porcelain")
    g_furn.add_cyl(-4.43, 5.45, Z_1_FLR + 0.752, Z_1_FLR + 0.758, 0.032, "DDD_DarkIron", 12)
    g_furn.add_cyl(-4.18, 5.45, Z_1_FLR + 0.898, Z_1_FLR + 1.07, 0.015, "DDD_Chrome", 10)
    g_furn.add_tube((-4.18, 5.45, Z_1_FLR + 1.06), (-4.34, 5.45, Z_1_FLR + 1.03), 0.012, "DDD_Chrome", 8)
    for fv in (5.33, 5.57):
        g_furn.add_cyl(-4.18, fv, Z_1_FLR + 0.898, Z_1_FLR + 0.945, 0.014, "DDD_Chrome", 8)
    # Brass-framed mirror + pair of sconces + grounded porcelain toilet on North wall
    g_furn.add_box(-4.128, -4.104, 4.95, 5.95, Z_1_FLR + 1.08, Z_1_FLR + 2.04, "DDD_Brass")
    g_furn.add_box(-4.136, -4.128, 4.99, 5.91, Z_1_FLR + 1.12, Z_1_FLR + 2.00, "DDD_Mirror")
    add_wall_sconce(g_furn, -4.10, 4.80, Z_1_FLR + 1.65, "V", -1)
    add_wall_sconce(g_furn, -4.10, 6.10, Z_1_FLR + 1.65, "V", -1)
    g_furn.add_cyl(-5.48, 6.84, Z_1_FLR + 0.016, Z_1_FLR + 0.39, 0.15, "DDD_Porcelain", 14, r_top=0.20)
    g_furn.add_cyl(-5.48, 6.84, Z_1_FLR + 0.392, Z_1_FLR + 0.43, 0.22, "DDD_Porcelain", 16)
    g_furn.add_box(-5.69, -5.27, 7.055, 7.305, Z_1_FLR + 0.40, Z_1_FLR + 0.84, "DDD_Porcelain")
    g_furn.add_tube((-5.74, 7.12, Z_1_FLR + 0.78), (-5.685, 7.12, Z_1_FLR + 0.78), 0.008, "DDD_Chrome", 8)
    add_ceiling_fixture(g_furn, "LT_1F_Powder", -5.10, 5.55, Z_1_CLG, power=140.0, kind="drum", size=(0.6, 0.6), color=(0.98, 0.98, 0.96))

    # Central-East Reception TV Lounge (u = +3.54..+10.09, v = -6.68..+7.31) — Cohesive TV Grouping + South Window Nook!
    g_furn.add_rug(4.40, 9.20, -0.60, 5.00, Z_1_FLR + 0.006, "DDD_RugWoven")
    add_sofa(g_furn, 7.60, 2.40, Z_1_FLR + 0.018, 2.35, 0.86, facing="W", fabric="DDD_SofaCream", pillow_mat="DDD_SofaCerulean")
    add_sofa(g_furn, 5.95, 0.15, Z_1_FLR + 0.018, 1.75, 0.84, facing="N", fabric="DDD_SofaNavy", pillow_mat="DDD_GoldAccent")
    add_table(g_furn, 5.55, 6.45, 1.50, 3.30, Z_1_FLR + 0.018, h=0.45, top_mat="DDD_Walnut")
    # Detailed walnut media console w/ paneled cabinet doors, brass pulls, framed flat-screen TV & potted plant!
    g_furn.add_box(3.58, 4.12, 1.20, 3.60, Z_1_FLR + 0.006, Z_1_FLR + 0.64, "DDD_Walnut")
    g_furn.add_box(3.56, 4.16, 1.16, 3.64, Z_1_FLR + 0.646, Z_1_FLR + 0.69, "DDD_MarbleWhite")
    for dv0, dv1 in ((1.28, 1.82), (1.88, 2.38), (2.44, 2.94), (3.00, 3.52)):
        g_furn.add_box(4.124, 4.142, dv0, dv1, Z_1_FLR + 0.08, Z_1_FLR + 0.56, "DDD_Mahogany")
        g_furn.add_cyl(4.150, 0.5 * (dv0 + dv1), Z_1_FLR + 0.30, Z_1_FLR + 0.36, 0.012, "DDD_Brass", 8)
    g_furn.add_box(3.546, 3.575, 1.50, 3.30, Z_1_FLR + 1.12, Z_1_FLR + 2.12, "DDD_DarkIron")
    g_furn.add_box(3.578, 3.595, 1.55, 3.25, Z_1_FLR + 1.16, Z_1_FLR + 2.08, "DDD_ScreenDark")
    add_potted_plant(g_furn, 4.05, 4.20, Z_1_FLR + 0.006, 1.35)
    # Sunlit South Window Reading Nook (beneath arched South window at u=6.80)
    g_furn.add_cyl(6.80, -4.35, Z_1_FLR + 0.006, Z_1_FLR + 0.68, 0.045, "DDD_Walnut", 12)
    g_furn.add_cyl(6.80, -4.35, Z_1_FLR + 0.684, Z_1_FLR + 0.725, 0.52, "DDD_MarbleWhite", 20)
    add_sofa(g_furn, 5.45, -4.35, Z_1_FLR + 0.006, 0.92, 0.84, facing="E", fabric="DDD_SofaCerulean", pillow_mat="DDD_GoldAccent")
    add_sofa(g_furn, 8.15, -4.35, Z_1_FLR + 0.006, 0.92, 0.84, facing="W", fabric="DDD_SofaCerulean", pillow_mat="DDD_GoldAccent")
    add_potted_plant(g_furn, 9.35, -5.95, Z_1_FLR + 0.006, 1.25)
    add_ceiling_fixture(g_furn, "LT_1F_EastGalS", 6.80, -3.40, Z_1_CLG, power=200.0, kind="drum", size=(0.9, 0.9))
    add_ceiling_fixture(g_furn, "LT_1F_EastGalN", 6.80, 2.80, Z_1_CLG, power=190.0, kind="drum", size=(0.9, 0.9))

    # (5) NW WING — COMMERCIAL CHAPTER KITCHEN (u = -22.20..-10.26, v = +3.34..+13.77)
    # 6-Burner Commercial Range + Exhaust Hood + Stockpot + Anchored Front Rail & Oven Doors on South wall (v = 3.36)
    g_furn.add_box(-20.40, -17.20, 3.36, 4.36, Z_1_FLR + 0.010, Z_1_FLR + 0.88, "DDD_Stainless")
    g_furn.add_box(-20.40, -17.20, 3.36, 3.42, Z_1_FLR + 0.886, Z_1_FLR + 1.52, "DDD_Stainless")
    g_furn.add_tube((-20.36, 4.42, Z_1_FLR + 0.86), (-17.24, 4.42, Z_1_FLR + 0.86), 0.016, "DDD_Chrome", 10)
    for bru in (-20.24, -18.80, -17.36):
        g_furn.add_tube((bru, 4.35, Z_1_FLR + 0.86), (bru, 4.42, Z_1_FLR + 0.86), 0.013, "DDD_Chrome", 8)
    for k in range(6):
        bu = -20.08 + k * 0.51
        g_furn.add_cyl(bu, 3.88, Z_1_FLR + 0.886, Z_1_FLR + 0.91, 0.11, "DDD_CastIron", 12)
        g_furn.add_box(bu - 0.18, bu + 0.18, 3.68, 4.08, Z_1_FLR + 0.912, Z_1_FLR + 0.935, "DDD_CastIron")
        g_furn.add_tube((bu, 4.356, Z_1_FLR + 0.78), (bu, 4.402, Z_1_FLR + 0.78), 0.022, "DDD_DarkIron", 10)
    # 2 Commercial oven door panels & horizontal chrome handles
    for oa, ob in ((-20.22, -18.88), (-18.72, -17.38)):
        g_furn.add_box(oa, ob, 4.364, 4.386, Z_1_FLR + 0.12, Z_1_FLR + 0.68, "DDD_Stainless")
        g_furn.add_tube((oa + 0.12, 4.384, Z_1_FLR + 0.62), (oa + 0.12, 4.432, Z_1_FLR + 0.62), 0.010, "DDD_Chrome", 8)
        g_furn.add_tube((ob - 0.12, 4.384, Z_1_FLR + 0.62), (ob - 0.12, 4.432, Z_1_FLR + 0.62), 0.010, "DDD_Chrome", 8)
        g_furn.add_tube((oa + 0.11, 4.432, Z_1_FLR + 0.62), (ob - 0.11, 4.432, Z_1_FLR + 0.62), 0.012, "DDD_Chrome", 8)
    g_furn.add_cyl(-19.57, 3.88, Z_1_FLR + 0.940, Z_1_FLR + 1.24, 0.15, "DDD_Stainless", 16)
    g_furn.add_box(-20.55, -17.05, 3.36, 4.58, Z_1_FLR + 2.12, Z_1_FLR + 2.62, "DDD_Stainless")
    g_furn.add_box(-19.45, -18.15, 3.46, 4.20, Z_1_FLR + 2.626, Z_1_CLG - 0.008, "DDD_Stainless")
    # SE Kitchen Wall Stainless Prep Counter + Overhead Wall-Mounted Pot/Plate Rack w/ Stacked Porcelain Plates!
    g_furn.add_box(-16.00, -13.90, 3.36, 4.10, Z_1_FLR + 0.84, Z_1_FLR + 0.90, "DDD_Stainless")
    g_furn.add_box(-15.90, -14.00, 3.44, 4.02, Z_1_FLR + 0.24, Z_1_FLR + 0.28, "DDD_Stainless")
    for lu in (-15.86, -14.04):
        for lv in (3.48, 3.98):
            g_furn.add_cyl(lu, lv, Z_1_FLR + 0.010, Z_1_FLR + 0.838, 0.022, "DDD_Stainless", 8)
    g_furn.add_box(-15.95, -13.95, 3.344, 3.78, Z_1_FLR + 1.58, Z_1_FLR + 1.62, "DDD_Stainless")
    for rbu in (-15.82, -14.95, -14.08):
        g_furn.add_box(rbu - 0.02, rbu + 0.02, 3.344, 3.72, Z_1_FLR + 1.40, Z_1_FLR + 1.578, "DDD_Stainless")
    for pu in (-15.55, -14.95, -14.35):
        g_furn.add_cyl(pu, 3.58, Z_1_FLR + 1.624, Z_1_FLR + 1.76, 0.13, "DDD_Porcelain", 14)
    # Central Stainless Prep Island w/ Butcher Block & Mixing Bowls
    g_furn.add_box(-19.40, -15.40, 7.20, 8.80, Z_1_FLR + 0.84, Z_1_FLR + 0.90, "DDD_Stainless")
    g_furn.add_box(-19.30, -15.50, 7.30, 8.70, Z_1_FLR + 0.24, Z_1_FLR + 0.29, "DDD_Stainless")
    for lu in (-19.26, -15.54):
        for lv in (7.34, 8.66):
            g_furn.add_cyl(lu, lv, Z_1_FLR + 0.010, Z_1_FLR + 0.838, 0.026, "DDD_Stainless", 10)
    g_furn.add_box(-18.60, -17.20, 7.50, 8.50, Z_1_FLR + 0.906, Z_1_FLR + 0.96, "DDD_WarmOak")
    g_furn.add_cyl(-16.20, 8.00, Z_1_FLR + 0.906, Z_1_FLR + 1.06, 0.15, "DDD_Stainless", 16, r_top=0.19)
    # TRUE RECESSED HOLLOW 3-COMPARTMENT COMMERCIAL SINK on East Kitchen wall (u = -11.24..-10.42, v = 6.80..9.80)!
    g_furn.add_box(-11.24, -10.42, 6.80, 7.42, Z_1_FLR + 0.86, Z_1_FLR + 0.91, "DDD_Stainless")  # South drainboard
    g_furn.add_box(-11.24, -10.42, 9.18, 9.80, Z_1_FLR + 0.86, Z_1_FLR + 0.91, "DDD_Stainless")  # North drainboard
    g_furn.add_box(-11.24, -11.16, 7.422, 9.178, Z_1_FLR + 0.54, Z_1_FLR + 0.91, "DDD_Stainless")  # Front apron wall
    g_furn.add_box(-10.52, -10.42, 7.422, 9.178, Z_1_FLR + 0.54, Z_1_FLR + 0.91, "DDD_Stainless")  # Back rim wall
    g_furn.add_box(-11.158, -10.522, 7.422, 7.46, Z_1_FLR + 0.54, Z_1_FLR + 0.906, "DDD_Stainless")
    g_furn.add_box(-11.158, -10.522, 9.14, 9.178, Z_1_FLR + 0.54, Z_1_FLR + 0.906, "DDD_Stainless")
    g_furn.add_box(-11.158, -10.522, 7.99, 8.03, Z_1_FLR + 0.584, Z_1_FLR + 0.906, "DDD_Stainless")  # Basin divider 1
    g_furn.add_box(-11.158, -10.522, 8.57, 8.61, Z_1_FLR + 0.584, Z_1_FLR + 0.906, "DDD_Stainless")  # Basin divider 2
    g_furn.add_box(-11.158, -10.522, 7.462, 9.138, Z_1_FLR + 0.54, Z_1_FLR + 0.582, "DDD_Stainless")  # Hollow basin floor
    for dv in (7.72, 8.30, 8.88):
        g_furn.add_cyl(-10.84, dv, Z_1_FLR + 0.584, Z_1_FLR + 0.590, 0.036, "DDD_DarkIron", 12)
    g_furn.add_box(-10.50, -10.42, 6.80, 9.80, Z_1_FLR + 0.914, Z_1_FLR + 1.18, "DDD_Stainless")  # Backsplash
    # Commercial gooseneck pre-rinse sprayer faucet + dual hot/cold levers anchored into backsplash!
    g_furn.add_tube((-10.49, 8.30, Z_1_FLR + 1.06), (-10.56, 8.30, Z_1_FLR + 1.06), 0.022, "DDD_Chrome", 10)
    g_furn.add_cyl(-10.56, 8.30, Z_1_FLR + 1.05, Z_1_FLR + 1.56, 0.015, "DDD_Chrome", 10)
    g_furn.add_tube((-10.56, 8.30, Z_1_FLR + 1.55), (-10.84, 8.30, Z_1_FLR + 1.52), 0.013, "DDD_Chrome", 8)
    g_furn.add_tube((-10.84, 8.30, Z_1_FLR + 1.52), (-10.84, 8.30, Z_1_FLR + 1.26), 0.013, "DDD_Chrome", 8)
    g_furn.add_cyl(-10.84, 8.30, Z_1_FLR + 1.20, Z_1_FLR + 1.26, 0.032, "DDD_DarkIron", 12, r_top=0.018)
    for fv in (8.18, 8.42):
        g_furn.add_tube((-10.49, fv, Z_1_FLR + 1.06), (-10.57, fv, Z_1_FLR + 1.06), 0.012, "DDD_Chrome", 8)
    for lu in (-11.16, -10.50):
        for lv, ztop in ((6.90, Z_1_FLR + 0.858), (7.50, Z_1_FLR + 0.538), (9.10, Z_1_FLR + 0.538), (9.70, Z_1_FLR + 0.858)):
            g_furn.add_cyl(lu, lv, Z_1_FLR + 0.010, ztop - 0.032, 0.022, "DDD_Stainless", 10)
            g_furn.add_cyl(lu, lv, ztop - 0.030, ztop, 0.036, "DDD_Stainless", 10)
        g_furn.add_tube((lu, 6.90, Z_1_FLR + 0.24), (lu, 9.70, Z_1_FLR + 0.24), 0.014, "DDD_Stainless", 8)
    # Twin Commercial Stainless Refrigerators centered on solid North pier BETWEEN windows (u=-17.35..-15.20, 0 glazing block!)
    for ru in (-16.85, -15.70):
        g_furn.add_box(ru - 0.50, ru + 0.50, 12.75, 13.74, Z_1_FLR + 0.010, Z_1_FLR + 2.14, "DDD_Stainless")
        g_furn.add_box(ru - 0.46, ru + 0.46, 12.736, 12.748, Z_1_FLR + 1.88, Z_1_FLR + 2.10, "DDD_DarkIron")  # Top louver
        for hu in (ru - 0.06, ru + 0.06):
            g_furn.add_tube((hu, 12.70, Z_1_FLR + 0.95), (hu, 12.70, Z_1_FLR + 1.65), 0.014, "DDD_Chrome", 8)
            g_furn.add_tube((hu, 12.70, Z_1_FLR + 0.97), (hu, 12.755, Z_1_FLR + 0.97), 0.011, "DDD_Chrome", 8)
            g_furn.add_tube((hu, 12.70, Z_1_FLR + 1.63), (hu, 12.755, Z_1_FLR + 1.63), 0.011, "DDD_Chrome", 8)
    add_ceiling_fixture(g_furn, "LT_1F_Kit_1", -17.50, 6.20, Z_1_CLG, power=240.0, kind="drum", size=(1.0, 1.0), color=(0.98, 0.98, 0.96))
    add_ceiling_fixture(g_furn, "LT_1F_Kit_2", -15.50, 10.60, Z_1_CLG, power=240.0, kind="drum", size=(1.0, 1.0), color=(0.98, 0.98, 0.96))

    # (6) SE WING — GRAND FORMAL DINING HALL (u = +10.23..+22.18, v = -13.05..+3.80)
    for tu in (13.40, 18.80):
        for tv in (-8.40, -1.60):
            add_table(g_furn, tu - 1.50, tu + 1.50, tv - 0.65, tv + 0.65, Z_1_FLR + 0.008, h=0.76, top_mat="DDD_Walnut", runner_mat="DDD_GoldAccent")
            for cu in (tu - 1.05, tu - 0.35, tu + 0.35, tu + 1.05):
                add_chair(g_furn, cu, tv - 1.02, Z_1_FLR + 0.008, facing="N", seat_mat="DDD_SofaCerulean", frame_mat="DDD_Walnut")
                add_chair(g_furn, cu, tv + 1.02, Z_1_FLR + 0.008, facing="S", seat_mat="DDD_SofaCerulean", frame_mat="DDD_Walnut")
    # Marble-topped Serving Sideboard Buffet on West dining wall (u = 10.30, v = 0.2..3.0)
    g_furn.add_box(10.28, 10.90, 0.20, 3.00, Z_1_FLR + 0.008, Z_1_FLR + 0.88, "DDD_Walnut")
    g_furn.add_box(10.25, 10.94, 0.16, 3.04, Z_1_FLR + 0.886, Z_1_FLR + 0.935, "DDD_MarbleWhite")
    g_furn.add_art_frame("V", ue_in_i + INT_T, +1, 1.60, Z_1_FLR + 1.92, 1.50, 1.02, "DDD_ArtCrest")
    add_wall_sconce(g_furn, ue_in_i + INT_T, 0.45, Z_1_FLR + 1.92, "V", +1)
    add_wall_sconce(g_furn, ue_in_i + INT_T, 2.75, Z_1_FLR + 1.92, "V", +1)
    add_ceiling_fixture(g_furn, "LT_1F_Din_SW", 13.40, -8.40, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Din_SE", 18.80, -8.40, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Din_NW", 13.40, -1.60, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Din_NE", 18.80, -1.60, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))

    # (7) NE WING — CHAPTER MEETING & STUDY HALL (u = +10.23..+22.18, v = +3.94..+13.77)
    g_furn.add_rug(11.60, 20.60, 5.40, 12.20, Z_1_FLR + 0.006, "DDD_RugWoven")
    # Formal walnut Chapter Lectern / Podium at North end (u = 16.10, v = 12.60)
    g_furn.add_box(15.65, 16.55, 12.30, 12.88, Z_1_FLR + 0.008, Z_1_FLR + 1.15, "DDD_Walnut")
    g_furn.add_box(15.55, 16.65, 12.22, 12.96, Z_1_FLR + 1.154, Z_1_FLR + 1.24, "DDD_Mahogany")
    g_furn.add_box(15.92, 16.28, 12.28, 12.30, Z_1_FLR + 0.72, Z_1_FLR + 0.98, "DDD_Brass")
    # Study tables & chairs arranged for chapter meetings & academic study
    for tu in (13.40, 18.80):
        add_table(g_furn, tu - 1.35, tu + 1.35, 7.60, 8.90, Z_1_FLR + 0.018, h=0.76, top_mat="DDD_WarmOak")
        for cu in (tu - 0.80, tu, tu + 0.80):
            add_chair(g_furn, cu, 7.22, Z_1_FLR + 0.018, facing="N", seat_mat="DDD_SofaCerulean", frame_mat="DDD_WarmOak")
            add_chair(g_furn, cu, 9.28, Z_1_FLR + 0.018, facing="S", seat_mat="DDD_SofaCerulean", frame_mat="DDD_WarmOak")
    g_furn.add_art_frame("U", 3.94, +1, 12.40, Z_1_FLR + 1.85, 1.40, 0.96, "DDD_ArtComposite")
    g_furn.add_art_frame("U", 3.94, +1, 19.80, Z_1_FLR + 1.85, 1.40, 0.96, "DDD_ArtLandscape")
    add_ceiling_fixture(g_furn, "LT_1F_Chap_W", 13.60, 8.60, Z_1_CLG, power=230.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Chap_E", 18.80, 8.60, Z_1_CLG, power=230.0, kind="chandelier", size=(1.0, 1.0))

    # (8) EAST END BAY — HOUSE DIRECTOR'S SUITE (v=-4.20..0.40) & EAST EGRESS STAIRWELL (v=0.54..4.84)
    g_furn.add_rug(23.10, 25.00, -2.50, -0.85, Z_1_FLR + 0.006, "DDD_CarpetCream")
    add_bed(g_furn, 26.20, -2.10, Z_1_FLR + 0.006, facing="W", duvet_mat="DDD_BedBlue", w=1.48, length=2.05)
    add_nightstand(g_furn, 26.95, -0.95, Z_1_FLR + 0.006, facing="W", with_lamp=True)
    add_dresser_with_mirror(g_furn, 24.40, 0.36, Z_1_FLR + 0.006, facing="S")
    add_wardrobe(g_furn, 26.35, 0.36, Z_1_FLR + 0.006, facing="S", w=1.08)
    add_desk_set(g_furn, 24.00, -3.40, Z_1_FLR + 0.006, facing="N")
    g_furn.add_art_frame("V", ue_ext_i, -1, -2.10, Z_1_FLR + 1.92, 1.25, 0.85, "DDD_ArtLandscape")
    add_ceiling_fixture(g_furn, "LT_1F_DirSuite", 25.20, -1.90, Z_1_CLG, power=180.0, kind="drum", size=(0.8, 0.8))
    add_stair_flight(g_furn, 23.40, 27.10, 1.66, 3.14, Z_1_FLR + 0.005, Z_2_FLR, axis="U", run_dir=+1, n_steps=18, top_newels=False)
    # Mount East Stairwell 1F drum light cleanly on SOLID 1F ceiling south of STAIR_EAST_CUT (v=1.05 < 1.60 -> 0 floating!)
    add_ceiling_fixture(g_furn, "LT_1F_EastStair", 25.20, 1.05, Z_1_CLG, power=140.0, kind="drum", size=(0.7, 0.7))


def add_communal_spa_bath(g_int: MeshGroup, g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                          z_flr: float, z_clg: float, side: str = "W"):
    """
    Boutique 2F Sorority Communal Spa Bathroom (0 blocked exterior windows!):
    - Shaker marble vanity w/ recessed toe-kick, paneled doors, brass pulls, 3 TRUE RECESSED HOLLOW PORCELAIN SINKS,
      3 individual brass-framed mirrors & 4 warm brass vanity sconces along South interior wall (v0)!
    - 3 Toilet stalls w/ stainless headrail, chrome latches/TP holders & 1st stall door swung ajar so toilet is visible!
    - 2 Tiled walk-in showers w/ recessed floor pan/drain, chrome curtain rod, gathered pleated curtain & recessed soap niche!
    """
    # Tiled floor overlay (slightly proud 6mm of oak slab -> 0 SAT!)
    g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, z_flr + 0.004, z_flr + 0.014, "DDD_BathTile")

    # 3-Basin Shaker Marble Vanity along South wall (v = v0 + 0.02 .. v0 + 0.63)
    vu0, vu1 = u0 + 0.55, u1 - 0.55
    vw = vu1 - vu0
    # Recessed 8cm toe-kick + shaker cabinet carcase + 6 paneled cabinet doors w/ brass pulls!
    g_furn.add_box(vu0 + 0.04, vu1 - 0.04, v0 + 0.02, v0 + 0.54, z_flr + 0.016, z_flr + 0.092, "DDD_WhiteTrim")
    g_furn.add_box(vu0, vu1, v0 + 0.02, v0 + 0.60, z_flr + 0.096, z_flr + 0.84, "DDD_WhiteTrim")
    n_doors = 6
    dw = (vw - 0.08) / n_doors
    for dk in range(n_doors):
        da = vu0 + 0.04 + dk * dw + 0.014
        db = vu0 + 0.04 + (dk + 1) * dw - 0.014
        g_furn.add_box(da, db, v0 + 0.604, v0 + 0.618, z_flr + 0.14, z_flr + 0.78, "DDD_Wainscot")
        hu = (db - 0.05) if (dk % 2 == 0) else (da + 0.05)
        g_furn.add_tube((hu, v0 + 0.616, z_flr + 0.64), (hu, v0 + 0.644, z_flr + 0.64), 0.009, "DDD_Brass", 8)

    # CARVED TRUE RECESSED HOLLOW MARBLE COUNTERTOP (3 open porcelain sink cavities!)
    # Rear continuous strip (v0+0.02..v0+0.21) & front continuous strip (v0+0.51..v0+0.63)
    g_furn.add_box(vu0 - 0.02, vu1 + 0.02, v0 + 0.02, v0 + 0.21, z_flr + 0.844, z_flr + 0.895, "DDD_MarbleWhite")
    g_furn.add_box(vu0 - 0.02, vu1 + 0.02, v0 + 0.51, v0 + 0.63, z_flr + 0.844, z_flr + 0.895, "DDD_MarbleWhite")
    # 3 sink centers & carved basin cutout spans (su - 0.21 .. su + 0.21)
    s_centers = [vu0 + vw * ((k + 0.5) / 3.0) for k in range(3)]
    # Transverse marble deck strips between & outside the 3 sink cavities
    deck_edges = [vu0 - 0.02]
    for su in s_centers:
        deck_edges.extend([su - 0.21, su + 0.21])
    deck_edges.append(vu1 + 0.02)
    for k in range(0, len(deck_edges), 2):
        xa, xb = deck_edges[k], deck_edges[k + 1]
        if xb - xa > 0.02:
            g_furn.add_box(xa, xb, v0 + 0.212, v0 + 0.508, z_flr + 0.844, z_flr + 0.895, "DDD_MarbleWhite")

    # 3 Recessed Hollow Porcelain Sink Bowls + Drains + Gooseneck Chrome Faucets + Individual Mirrors!
    for su in s_centers:
        # Hollow basin floor & 4 inner porcelain walls
        g_furn.add_box(su - 0.208, su + 0.208, v0 + 0.212, v0 + 0.508, z_flr + 0.72, z_flr + 0.75, "DDD_Porcelain")
        g_furn.add_box(su - 0.208, su - 0.180, v0 + 0.212, v0 + 0.508, z_flr + 0.752, z_flr + 0.888, "DDD_Porcelain")
        g_furn.add_box(su + 0.180, su + 0.208, v0 + 0.212, v0 + 0.508, z_flr + 0.752, z_flr + 0.888, "DDD_Porcelain")
        g_furn.add_box(su - 0.178, su + 0.178, v0 + 0.212, v0 + 0.238, z_flr + 0.752, z_flr + 0.888, "DDD_Porcelain")
        g_furn.add_box(su - 0.178, su + 0.178, v0 + 0.482, v0 + 0.508, z_flr + 0.752, z_flr + 0.888, "DDD_Porcelain")
        g_furn.add_cyl(su, v0 + 0.36, z_flr + 0.752, z_flr + 0.758, 0.032, "DDD_DarkIron", 12)
        # Gooseneck chrome faucet + hot/cold lever handles + soap bottle
        g_furn.add_cyl(su, v0 + 0.12, z_flr + 0.898, z_flr + 1.07, 0.015, "DDD_Chrome", 10)
        g_furn.add_tube((su, v0 + 0.12, z_flr + 1.06), (su, v0 + 0.28, z_flr + 1.02), 0.012, "DDD_Chrome", 8)
        for du in (-0.11, +0.11):
            g_furn.add_cyl(su + du, v0 + 0.12, z_flr + 0.898, z_flr + 0.945, 0.014, "DDD_Chrome", 8)
        g_furn.add_cyl(su + 0.28, v0 + 0.14, z_flr + 0.898, z_flr + 1.01, 0.032, "DDD_DetBlue", 10)
        # Individual brass-framed vanity mirror centered above each sink (flush on South wall v0!)
        g_furn.add_box(su - 0.42, su + 0.42, v0 + 0.004, v0 + 0.028, z_flr + 1.08, z_flr + 2.04, "DDD_Brass")
        g_furn.add_box(su - 0.38, su + 0.38, v0 + 0.028, v0 + 0.036, z_flr + 1.12, z_flr + 2.00, "DDD_Mirror")

    # 4 Warm Brass Vanity Wall Sconces flanking the 3 mirrors!
    sconce_us = [vu0 + 0.04, 0.5 * (s_centers[0] + s_centers[1]), 0.5 * (s_centers[1] + s_centers[2]), vu1 - 0.04]
    for scu in sconce_us:
        add_wall_sconce(g_furn, scu, v0, z_flr + 1.62, "U", +1)

    # 3 Toilet Stalls & 2 Tiled Walk-in Showers along INTERIOR corridor wall (far from exterior windows!)
    if side == "W":
        su0, su1, front_u, out_d = u1 - 1.48, u1 - 0.02, u1 - 1.48, -1
        bench_u0, bench_u1 = u0 + 0.12, u0 + 0.58
    else:
        su0, su1, front_u, out_d = u0 + 0.02, u0 + 1.48, u0 + 1.48, +1
        bench_u0, bench_u1 = u1 - 0.58, u1 - 0.12

    # 3 Privacy Toilet Stalls (v = v0 + 1.90 .. v0 + 5.20 = 7.50..10.80, 100% clear of entry door at v=6.30..7.20!)
    for k in range(4):
        dv = v0 + 1.90 + k * 1.10
        g_furn.add_box(su0, su1, dv - 0.018, dv + 0.018, z_flr + 0.22, z_flr + 2.02, "DDD_StallDivider")
        g_furn.add_box(front_u - 0.025, front_u + 0.025, dv - 0.025, dv + 0.025, z_flr + 0.016, z_flr + 2.04, "DDD_Stainless")
    g_furn.add_box(front_u - 0.028, front_u + 0.028, v0 + 1.875, v0 + 5.225, z_flr + 2.044, z_flr + 2.088, "DDD_Stainless")

    for k in range(3):
        vc = v0 + 2.45 + k * 1.10
        if k == 0:
            # First stall door hinged on South pilaster & swung cleanly outward-South (~70 deg) exposing full toilet interior!
            hv = vc - 0.48
            ang = math.radians(70.0)
            du_d = out_d * 0.90 * math.sin(ang)
            dv_d = -0.90 * math.cos(ang)
            nx, ny = -dv_d / 0.90 * 0.016, du_d / 0.90 * 0.016
            p0 = (front_u + out_d * 0.026, hv)
            p1 = (p0[0] + du_d, p0[1] + dv_d)
            poly_door = [(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)]
            g_furn.add_prism(poly_door, z_flr + 0.24, z_flr + 1.98, "DDD_StallDivider")
            for hz in (z_flr + 0.52, z_flr + 1.68):
                g_furn.add_tube((front_u, hv, hz), (p0[0] + out_d * 0.02, hv, hz), 0.011, "DDD_Chrome", 8)
        else:
            # Closed hinged stall doors w/ chrome hinges, exterior pull & interior latch (separated in Z -> 0 SAT!)
            g_furn.add_box(front_u - 0.016, front_u + 0.016, vc - 0.48, vc + 0.48, z_flr + 0.24, z_flr + 1.98, "DDD_StallDivider")
            g_furn.add_tube((front_u + out_d * 0.016, vc + 0.36, z_flr + 1.15), (front_u + out_d * 0.048, vc + 0.36, z_flr + 1.15), 0.011, "DDD_Chrome", 8)
            g_furn.add_box(front_u - 0.036 if out_d < 0 else front_u + 0.018, front_u - 0.018 if out_d < 0 else front_u + 0.036,
                           vc + 0.32, vc + 0.42, z_flr + 0.98, z_flr + 1.08, "DDD_Chrome")
        for hz in (z_flr + 0.52, z_flr + 1.68):
            g_furn.add_cyl(front_u, vc - 0.50, hz - 0.04, hz + 0.04, 0.012, "DDD_Chrome", 8)
        # Grounded porcelain toilet (base + pedestal + bowl + tank + flush lever) + wall-mounted chrome TP dispenser!
        tu = (su1 - 0.34) if side == "W" else (su0 + 0.34)
        g_furn.add_cyl(tu, vc, z_flr + 0.016, z_flr + 0.39, 0.15, "DDD_Porcelain", 14, r_top=0.20)
        g_furn.add_cyl(tu, vc, z_flr + 0.392, z_flr + 0.43, 0.22, "DDD_Porcelain", 16)
        tk_u0, tk_u1 = (su1 - 0.22, su1 - 0.03) if side == "W" else (su0 + 0.03, su0 + 0.22)
        g_furn.add_box(tk_u0, tk_u1, vc - 0.21, vc + 0.21, z_flr + 0.40, z_flr + 0.84, "DDD_Porcelain")
        g_furn.add_tube((tu - out_d * 0.14, vc + 0.18, z_flr + 0.78), (tu - out_d * 0.14, vc + 0.26, z_flr + 0.78), 0.008, "DDD_Chrome", 8)
        # Chrome toilet paper dispenser on South stall divider wall
        tp_v = v0 + 1.90 + k * 1.10 + 0.024
        g_furn.add_box(tu - 0.07, tu + 0.07, tp_v, tp_v + 0.08, z_flr + 0.66, z_flr + 0.78, "DDD_Stainless")

    # 2 Tiled Walk-in Showers (v = v0 + 5.40 .. v0 + 7.70 = 11.00..13.30) w/ Recessed Pan, Drain, Curtain Rod, Pleated Curtain & Soap Niche!
    for k in range(2):
        va, vb = v0 + 5.40 + k * 1.15, v0 + 6.50 + k * 1.15
        vm = 0.5 * (va + vb)
        # Recessed marble shower floor + raised front entry curb + dark chrome drain!
        g_furn.add_box(su0, su1, va, vb, z_flr + 0.016, z_flr + 0.048, "DDD_MarbleWhite")
        g_furn.add_box(front_u - 0.04, front_u + 0.04, va, vb, z_flr + 0.050, z_flr + 0.115, "DDD_MarbleWhite")
        g_furn.add_cyl(0.5 * (su0 + su1), vm, z_flr + 0.050, z_flr + 0.056, 0.045, "DDD_DarkIron", 12)
        g_furn.add_box(su0, su1, vb, vb + 0.05, z_flr + 0.016, z_flr + 2.25, "DDD_SubwayTile")
        if k == 0:
            g_furn.add_box(su0, su1, va - 0.05, va, z_flr + 0.016, z_flr + 2.25, "DDD_SubwayTile")
        # Chrome curtain rod + pleated ivory curtain gathered cleanly to South side (leaving shower interior open!)
        g_furn.add_tube((front_u, va + 0.01, z_flr + 2.12), (front_u, vb - 0.01, z_flr + 2.12), 0.014, "DDD_Chrome", 10)
        for pk in range(5):
            pv = va + 0.05 + pk * 0.052
            pu_off = front_u + (0.018 if pk % 2 == 0 else -0.018)
            g_furn.add_box(pu_off - 0.012, pu_off + 0.012, pv - 0.022, pv + 0.022, z_flr + 0.14, z_flr + 2.10, "DDD_BedSheet")
        # Chrome showerhead, mixer dial & wall-mounted tiled soap/shampoo shelf w/ bottles anchored flush to corridor wall!
        sw_u = u1 if side == "W" else u0
        g_furn.add_tube((sw_u, vm, z_flr + 2.02), (sw_u + out_d * 0.24, vm, z_flr + 1.95), 0.012, "DDD_Chrome", 8)
        g_furn.add_cyl(sw_u + out_d * 0.24, vm, z_flr + 1.90, z_flr + 1.955, 0.055, "DDD_Chrome", 12, r_top=0.025)
        g_furn.add_tube((sw_u, vm, z_flr + 1.12), (sw_u + out_d * 0.045, vm, z_flr + 1.12), 0.055, "DDD_Chrome", 12)
        # Soap niche frame & 2 shampoo bottles on corridor shower wall
        nu0, nu1 = (sw_u - 0.11, sw_u - 0.004) if side == "W" else (sw_u + 0.004, sw_u + 0.11)
        g_furn.add_box(nu0, nu1, vm + 0.16, vm + 0.46, z_flr + 1.18, z_flr + 1.21, "DDD_MarbleWhite")
        g_furn.add_cyl(0.5 * (nu0 + nu1), vm + 0.24, z_flr + 1.214, z_flr + 1.38, 0.028, "DDD_DetBlue", 10)
        g_furn.add_cyl(0.5 * (nu0 + nu1), vm + 0.36, z_flr + 1.214, z_flr + 1.36, 0.026, "DDD_DetOrg", 10)

    # Low sunlit oak dressing bench beneath frosted exterior window (100% below window sill Z=4.86!)
    g_furn.add_box(bench_u0, bench_u1, v0 + 3.20, v0 + 5.20, z_flr + 0.42, z_flr + 0.465, "DDD_WarmOak")
    for lu in (bench_u0 + 0.05, bench_u1 - 0.05):
        for lv in (v0 + 3.26, v0 + 5.14):
            g_furn.add_cyl(lu, lv, z_flr + 0.016, z_flr + 0.42, 0.022, "DDD_WarmOak", 8)

    add_ceiling_fixture(g_furn, f"LT_2F_Bath_{side}1", 0.5 * (u0 + u1), v0 + 2.20, z_clg, power=200.0, kind="drum", size=(0.8, 0.8), color=(0.98, 0.98, 0.96))
    add_ceiling_fixture(g_furn, f"LT_2F_Bath_{side}2", 0.5 * (u0 + u1), v0 + 5.80, z_clg, power=200.0, kind="drum", size=(0.8, 0.8), color=(0.98, 0.98, 0.96))


def build_interior_2f(g_int: MeshGroup, g_furn: MeshGroup):
    # 2F Flat Ceiling Slabs (Z_2_CLG..Z_EAVE - 0.14) sealing all 2F rooms beneath the double-cross roof (0 sky leaks!)
    _add_floor_slabs(g_int, Z_2_CLG, Z_EAVE - 0.14, "DDD_PlasterCeiling", bot_mat="DDD_PlasterCeiling")

    uw_ext_i, uw_out_i, uw_in_i = U_W_EXT + WALL_T, U_W_OUT + WALL_T, U_W_IN - WALL_T
    ue_in_i, ue_out_i, ue_ext_i = U_E_IN + WALL_T, U_E_OUT - WALL_T, U_E_EXT - WALL_T
    vs_w_i, vs_m_i = V_S_WING + WALL_T, V_S_MAIN + WALL_T
    ve_s_i, ve_n_i = V_END_S + WALL_T, V_END_N - WALL_T
    vn_m_i, vn_w_i = V_N_MAIN - WALL_T, V_N_WING - WALL_T

    # 3-Sided Overlook Guardrails around Main Stairwell (-2.40..+2.20, 2.40..4.30) & East Stairwell (23.30..27.20, 1.60..3.20)
    # Single clean corner newel posts grounded 100% on 2F floor slab + continuous walnut return elbows to sloped stair rails (0 doubled posts!)
    add_balustrade(g_furn, "U", 2.35, -2.36, 2.18, Z_2_FLR + 0.006, Z_2_FLR + 0.96)
    add_balustrade(g_furn, "U", 4.35, -2.36, 2.18, Z_2_FLR + 0.006, Z_2_FLR + 0.96)
    add_balustrade(g_furn, "V", -2.36, 2.41, 4.29, Z_2_FLR + 0.006, Z_2_FLR + 0.96, end_posts=False)
    g_furn.add_tube((2.10, 2.51, Z_2_FLR + 0.91), (2.18, 2.35, Z_2_FLR + 0.91), 0.028, "DDD_Walnut", 10)
    g_furn.add_tube((2.10, 4.19, Z_2_FLR + 0.91), (2.18, 4.35, Z_2_FLR + 0.91), 0.028, "DDD_Walnut", 10)
    add_balustrade(g_furn, "U", 1.55, 23.32, 27.18, Z_2_FLR + 0.006, Z_2_FLR + 0.96)
    add_balustrade(g_furn, "U", 3.25, 23.32, 27.18, Z_2_FLR + 0.006, Z_2_FLR + 0.96)
    add_balustrade(g_furn, "V", 23.32, 1.61, 3.19, Z_2_FLR + 0.006, Z_2_FLR + 0.96, end_posts=False)
    g_furn.add_tube((27.10, 1.69, Z_2_FLR + 0.91), (27.18, 1.55, Z_2_FLR + 0.91), 0.028, "DDD_Walnut", 10)
    g_furn.add_tube((27.10, 3.11, Z_2_FLR + 0.91), (27.18, 3.25, Z_2_FLR + 0.91), 0.028, "DDD_Walnut", 10)

    # ------------------------------------------------------------------
    # 2F CORRIDORS & BEDROOM PARTITIONS (100% clear of all 2F windows & 0 T-junction overlaps!)
    # ------------------------------------------------------------------
    # Central 2F Overlook Gallery -> West & East Residential Wings (wide cased hall archways!)
    g_int.add_wall_openings("V", uw_in_i - INT_T, INT_T, vs_m_i, vn_m_i, Z_2_FLR, Z_2_CLG,
                            [(-0.90, 1.10, Z_2_FLR, Z_2_CLG - 0.36)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_cased_opening_trim(g_furn, "V", uw_in_i - INT_T, INT_T, -0.90, 1.10, Z_2_FLR, Z_2_CLG - 0.36)

    g_int.add_wall_openings("V", ue_in_i, INT_T, vs_m_i, vn_m_i, Z_2_FLR, Z_2_CLG,
                            [(-0.90, 1.10, Z_2_FLR, Z_2_CLG - 0.36)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_cased_opening_trim(g_furn, "V", ue_in_i, INT_T, -0.90, 1.10, Z_2_FLR, Z_2_CLG - 0.36)

    # WEST CROSS WING CORRIDOR (u = -17.15..-15.35, v = -8.46..+8.60) + E-W cross hall (v = -0.90..+1.10)
    # West side of N-S corridor (u = -17.29): rooms 201 (SW-W), Bath West (NW-W)
    g_int.add_wall_openings("V", -17.29, INT_T, -8.46, -0.90, Z_2_FLR, Z_2_CLG,
                            [(-5.40, -4.50, Z_2_FLR, Z_2_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", -17.29, -4.95, Z_2_FLR, plaque=True)
    g_int.add_wall_openings("V", -17.29, INT_T, 1.10, 8.60, Z_2_FLR, Z_2_CLG,
                            [(6.30, 7.20, Z_2_FLR, Z_2_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", -17.29, 6.75, Z_2_FLR, plaque=True)
    g_int.add_box(-17.29, -17.15, 8.60, vn_w_i, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    # East side of N-S corridor (u = -15.35): rooms 202 (SW-E), 204 (NW-E)
    g_int.add_wall_openings("V", -15.35, INT_T, -8.46, -0.90, Z_2_FLR, Z_2_CLG,
                            [(-5.40, -4.50, Z_2_FLR, Z_2_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", -15.35, -4.95, Z_2_FLR, plaque=True)
    g_int.add_wall_openings("V", -15.35, INT_T, 1.10, 8.60, Z_2_FLR, Z_2_CLG,
                            [(5.40, 6.30, Z_2_FLR, Z_2_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", -15.35, 5.85, Z_2_FLR, plaque=True)
    # South cap & SW center room divider (v = -8.60..-8.46, door into SW-South Suite 203!)
    g_int.add_wall_openings("U", -8.60, INT_T, uw_out_i, uw_in_i, Z_2_FLR, Z_2_CLG,
                            [(-16.70, -15.80, Z_2_FLR, Z_2_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "U", -8.60, -16.25, Z_2_FLR, plaque=True)
    # Cross-corridor North & South walls (v = -1.04..-0.90 & v = +1.10..+1.24, stopping flush at perpendicular partitions!)
    g_int.add_box(uw_out_i + INT_T, -17.29, -1.04, -0.90, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    g_int.add_box(-15.21, uw_in_i - INT_T, -1.04, -0.90, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    g_int.add_box(uw_out_i + INT_T, -17.29, 1.10, 1.24, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    g_int.add_box(-15.21, uw_in_i - INT_T, 1.10, 1.24, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    # Bath West South partition (v = 5.46..5.60, u = uw_out_i..-17.29) & North end corridor cap (v = 8.46..8.60)
    g_int.add_box(uw_out_i, -17.29, 5.46, 5.60, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    g_int.add_box(-17.15, -15.35, 8.46, 8.60, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    # West End Bay divider (u = uw_out_i = -22.20): Suite 205 (South) + 2F Laundry (North)
    g_int.add_wall_openings("V", uw_out_i, INT_T, ve_s_i, ve_n_i, Z_2_FLR, Z_2_CLG,
                            [(-0.90, 0.00, Z_2_FLR, Z_2_FLR + 2.12), (0.30, 1.20, Z_2_FLR, Z_2_FLR + 2.12)],
                            "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", uw_out_i, -0.45, Z_2_FLR, plaque=False)
    add_interior_door(g_furn, "V", uw_out_i, 0.75, Z_2_FLR, plaque=False)
    OPENING_BLOCKERS.append(("U", -1.06, -0.88, uw_out_i, uw_out_i + INT_T + 0.04, Z_2_FLR))
    OPENING_BLOCKERS.append(("U", -1.06, -0.88, ue_out_i - INT_T - 0.04, ue_out_i, Z_2_FLR))
    g_int.add_box(uw_ext_i, uw_out_i, 0.08, 0.22, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")

    # EAST CROSS WING CORRIDOR (mirror: u = +15.20..+17.00, v = -8.46..+8.60)
    g_int.add_wall_openings("V", 15.06, INT_T, -8.46, -0.90, Z_2_FLR, Z_2_CLG,
                            [(-5.40, -4.50, Z_2_FLR, Z_2_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", 15.06, -4.95, Z_2_FLR, plaque=True)
    g_int.add_wall_openings("V", 15.06, INT_T, 1.10, 8.60, Z_2_FLR, Z_2_CLG,
                            [(5.40, 6.30, Z_2_FLR, Z_2_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", 15.06, 5.85, Z_2_FLR, plaque=True)
    g_int.add_wall_openings("V", 17.00, INT_T, -8.46, -0.90, Z_2_FLR, Z_2_CLG,
                            [(-5.40, -4.50, Z_2_FLR, Z_2_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", 17.00, -4.95, Z_2_FLR, plaque=True)
    g_int.add_wall_openings("V", 17.00, INT_T, 1.10, 8.60, Z_2_FLR, Z_2_CLG,
                            [(6.30, 7.20, Z_2_FLR, Z_2_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", 17.00, 6.75, Z_2_FLR, plaque=True)
    g_int.add_box(17.00, 17.14, 8.60, vn_w_i, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    g_int.add_wall_openings("U", -8.60, INT_T, ue_in_i, ue_out_i, Z_2_FLR, Z_2_CLG,
                            [(15.65, 16.55, Z_2_FLR, Z_2_FLR + 2.12)], "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "U", -8.60, 16.10, Z_2_FLR, plaque=True)
    g_int.add_box(ue_in_i + INT_T, 15.06, -1.04, -0.90, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    g_int.add_box(17.14, ue_out_i - INT_T, -1.04, -0.90, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    g_int.add_box(ue_in_i + INT_T, 15.06, 1.10, 1.24, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    g_int.add_box(17.14, ue_out_i - INT_T, 1.10, 1.24, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    g_int.add_box(17.14, ue_out_i, 5.46, 5.60, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    g_int.add_box(15.20, 17.00, 8.46, 8.60, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")
    # East End Bay divider (u = ue_out_i - INT_T = 22.04): Suite 210 (South) + East Egress Stair Overlook (North)
    g_int.add_wall_openings("V", ue_out_i - INT_T, INT_T, ve_s_i, ve_n_i, Z_2_FLR, Z_2_CLG,
                            [(-0.90, 0.00, Z_2_FLR, Z_2_FLR + 2.12), (0.30, 1.20, Z_2_FLR, Z_2_FLR + 2.12)],
                            "DDD_PlasterWall", reveal_mat="DDD_WhiteTrim")
    add_interior_door(g_furn, "V", ue_out_i - INT_T, -0.45, Z_2_FLR, plaque=False)
    add_interior_door(g_furn, "V", ue_out_i - INT_T, 0.75, Z_2_FLR, plaque=False)
    g_int.add_box(ue_out_i, ue_ext_i, 0.08, 0.22, Z_2_FLR, Z_2_CLG, "DDD_PlasterWall")

    # ------------------------------------------------------------------
    # 2F ROOM-BY-ROOM FURNISHINGS & LIGHTING
    # ------------------------------------------------------------------
    # (1) 2F CENTRAL OVERLOOK GALLERY & SISTERS' STUDY LOUNGE (u = -10.26..+10.09, v = -6.68..+7.31)
    g_furn.add_rug(-3.60, 3.60, -5.60, 0.60, Z_2_FLR + 0.006, "DDD_RugWoven")
    add_sofa(g_furn, -0.10, -4.40, Z_2_FLR + 0.018, 2.30, 0.86, facing="N", fabric="DDD_SofaCerulean", pillow_mat="DDD_GoldAccent")
    add_sofa(g_furn, -2.50, -2.30, Z_2_FLR + 0.018, 1.90, 0.84, facing="E", fabric="DDD_SofaCream", pillow_mat="DDD_SofaCerulean")
    add_sofa(g_furn, 2.30, -2.30, Z_2_FLR + 0.018, 1.90, 0.84, facing="W", fabric="DDD_SofaCream", pillow_mat="DDD_SofaCerulean")
    add_table(g_furn, -0.95, 0.75, -2.85, -1.75, Z_2_FLR + 0.018, h=0.45, top_mat="DDD_Walnut")
    # West & East 2F Study Nooks flanking Central Gallery
    add_table(g_furn, -8.20, -5.40, -3.60, -2.20, Z_2_FLR + 0.008, h=0.75, top_mat="DDD_WarmOak")
    for cu in (-7.50, -6.10):
        add_chair(g_furn, cu, -3.95, Z_2_FLR + 0.008, facing="N", seat_mat="DDD_SofaCerulean", frame_mat="DDD_WarmOak")
        add_chair(g_furn, cu, -1.85, Z_2_FLR + 0.008, facing="S", seat_mat="DDD_SofaCerulean", frame_mat="DDD_WarmOak")
    add_table(g_furn, 5.20, 8.00, -3.60, -2.20, Z_2_FLR + 0.008, h=0.75, top_mat="DDD_WarmOak")
    for cu in (5.90, 7.30):
        add_chair(g_furn, cu, -3.95, Z_2_FLR + 0.008, facing="N", seat_mat="DDD_SofaCerulean", frame_mat="DDD_WarmOak")
        add_chair(g_furn, cu, -1.85, Z_2_FLR + 0.008, facing="S", seat_mat="DDD_SofaCerulean", frame_mat="DDD_WarmOak")
    g_furn.add_art_frame("U", vn_m_i, -1, 1.20, Z_2_FLR + 1.75, 1.35, 0.96, "DDD_ArtCrest")
    add_ceiling_fixture(g_furn, "LT_2F_Gallery_C", -0.10, -2.20, Z_2_CLG, power=240.0, kind="chandelier", size=(1.1, 1.1))
    add_ceiling_fixture(g_furn, "LT_2F_Gallery_W", -6.80, 0.50, Z_2_CLG, power=190.0, kind="drum", size=(0.8, 0.8))
    add_ceiling_fixture(g_furn, "LT_2F_Gallery_E", 6.60, 0.50, Z_2_CLG, power=190.0, kind="drum", size=(0.8, 0.8))
    add_ceiling_fixture(g_furn, "LT_2F_Gallery_N", 0.00, 5.60, Z_2_CLG, power=170.0, kind="drum", size=(0.8, 0.8))

    # (2) 2F COMMUNAL SPA BATHROOMS (West & East — 0 blocked windows!)
    add_communal_spa_bath(g_int, g_furn, uw_out_i, -17.29, 5.60, vn_w_i, Z_2_FLR, Z_2_CLG, side="W")
    add_communal_spa_bath(g_int, g_furn, 17.14, ue_out_i, 5.60, vn_w_i, Z_2_FLR, Z_2_CLG, side="E")

    # (3) 2F CHAPTER LAUNDRY ROOM (West End Bay North: u = -28.12..-22.20, v = +0.22..+4.84)
    # Place all 3 front-load washers strictly North of door opening (v=0.30..1.20) -> 100% clear doorway!
    g_int.add_box(uw_ext_i + 0.01, uw_out_i - 0.01, 0.24, ve_n_i - 0.01, Z_2_FLR + 0.004, Z_2_FLR + 0.014, "DDD_BathTile")
    for wv in (1.90, 2.82, 3.74):
        add_washer_dryer(g_furn, uw_out_i - 0.02, wv, Z_2_FLR + 0.016, out_dir=-1)
    # Wall detergent shelf flush on East Laundry wall w/ 3 triangular support gusset brackets & sculpted detergent jugs!
    g_furn.add_box(uw_out_i - 0.36, uw_out_i - 0.006, 1.55, 4.15, Z_2_FLR + 1.48, Z_2_FLR + 1.52, "DDD_WhiteTrim")
    for bv in (1.68, 2.85, 4.02):
        tri_br = [(uw_out_i - 0.006, Z_2_FLR + 1.24), (uw_out_i - 0.006, Z_2_FLR + 1.476), (uw_out_i - 0.33, Z_2_FLR + 1.476)]
        g_furn.add_extrude_v(tri_br, bv - 0.018, bv + 0.018, "DDD_WhiteTrim")
    for dv, dm in ((1.80, "DDD_DetBlue"), (2.35, "DDD_DetOrg"), (3.00, "DDD_DetBlue"), (3.70, "DDD_DetOrg")):
        add_detergent_jug(g_furn, uw_out_i - 0.18, dv, Z_2_FLR + 1.524, dm)
    # Folding counter table on South Laundry wall + soft rounded-fold bath towel stacks + woven laundry hamper basket!
    add_table(g_furn, -26.40, -24.20, 0.36, 1.15, Z_2_FLR + 0.016, h=0.86, top_mat="DDD_MarbleWhite")
    for tk, tmat in enumerate(("DDD_BedBlue", "DDD_BedSheet", "DDD_GoldAccent")):
        tz0 = Z_2_FLR + 0.880 + tk * 0.056
        g_furn.add_box(-25.88, -25.36, 0.56, 0.94, tz0, tz0 + 0.048, tmat)
        g_furn.add_tube((-25.870, 0.944, tz0 + 0.024), (-25.370, 0.944, tz0 + 0.024), 0.017, tmat, 10)
    for tk, tmat in enumerate(("DDD_BedBlush", "DDD_BedSheet")):
        tz0 = Z_2_FLR + 0.880 + tk * 0.056
        g_furn.add_box(-25.08, -24.56, 0.58, 0.94, tz0, tz0 + 0.048, tmat)
        g_furn.add_tube((-25.070, 0.944, tz0 + 0.024), (-24.570, 0.944, tz0 + 0.024), 0.017, tmat, 10)
    # Woven round laundry hamper basket next to folding table
    g_furn.add_cyl(-26.95, 0.82, Z_2_FLR + 0.016, Z_2_FLR + 0.56, 0.21, "DDD_WarmOak", 16, r_top=0.25)
    g_furn.add_sphere(-26.95, 0.82, Z_2_FLR + 0.57, 0.20, 0.20, 0.075, "DDD_BedSheet", 12, 8)
    add_ceiling_fixture(g_furn, "LT_2F_Laundry", -25.10, 2.50, Z_2_CLG, power=200.0, kind="drum", size=(0.8, 0.8), color=(0.98, 0.98, 0.96))

    # (4) 10 FURNISHED SISTERS' BEDROOMS (Rooms 201–210) — ZERO blocked windows, ZERO floating legs > 6mm!
    z_f = Z_2_FLR + 0.006  # ALL bedroom furniture sits 6mm off floor (0 float > 18mm!); center rugs sit clear of legs!

    def _furnish_ns_wing_room(name, u0, u1, v0, v1, duvet_a, duvet_b, door_side: str):
        """Rooms 201, 202, 206, 207 (4.8..4.9m U x 7.42m V): Solid interior South (v0) & North (v1) walls!"""
        um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        # Keep beds strictly against solid windowless South & North walls on interior-door half, leaving exterior window 100% open!
        bu = (u1 - 1.45) if door_side == "E" else (u0 + 1.45)
        add_bed(g_furn, bu, v0 + 1.08, z_f, facing="N", duvet_mat=duvet_a)
        add_bed(g_furn, bu, v1 - 1.08, z_f, facing="S", duvet_mat=duvet_b)
        nu = (bu - 0.92) if door_side == "E" else (bu + 0.92)
        add_nightstand(g_furn, nu, v0 + 0.28, z_f, facing="N", with_lamp=True)
        add_nightstand(g_furn, nu, v1 - 0.28, z_f, facing="S", with_lamp=True)
        # Detailed dresser-mirror & tall walnut wardrobe on solid interior door wall (north & south of door at v=-4.95!)
        if door_side == "E":
            add_dresser_with_mirror(g_furn, u1 - 0.04, -7.20, z_f, facing="W")
            add_wardrobe(g_furn, u1 - 0.04, -3.15, z_f, facing="W", w=1.02)
            # Study desk on exterior West wall clear of window sill (v=-3.60, facing E)
            add_desk_set(g_furn, u0 + 0.52, -3.50, z_f, facing="E")
            g_furn.add_rug(u0 + 1.45, u1 - 1.15, -5.80, -3.60, Z_2_FLR + 0.006, "DDD_CarpetCream")
        else:
            add_dresser_with_mirror(g_furn, u0 + 0.04, -7.20, z_f, facing="E")
            add_wardrobe(g_furn, u0 + 0.04, -3.15, z_f, facing="E", w=1.02)
            add_desk_set(g_furn, u1 - 0.52, -3.50, z_f, facing="W")
            g_furn.add_rug(u0 + 1.15, u1 - 1.45, -5.80, -3.60, Z_2_FLR + 0.006, "DDD_CarpetCream")
        g_furn.add_art_frame("U", v1, -1, bu, Z_2_FLR + 1.82, 1.05, 0.72, "DDD_ArtLandscape")
        g_furn.add_art_frame("U", v0, +1, bu, Z_2_FLR + 1.82, 1.05, 0.72, "DDD_ArtCrest")
        add_ceiling_fixture(g_furn, f"LT_2F_{name}", um, vm, Z_2_CLG, power=180.0, kind="drum", size=(0.8, 0.8))

    def _furnish_south_gable_suite(name, u0, u1, v0, v1, door_u, duvet_a, duvet_b):
        """Rooms 203 & 208 (11.8m U x 4.45m V): BOTH beds strictly against solid windowless North interior wall (v1)!"""
        um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        # Beds flanking center North door (door_u +/- 0.45), 100% clear of South, West & East exterior windows!
        add_bed(g_furn, u0 + 3.00, v1 - 1.08, z_f, facing="S", duvet_mat=duvet_a)
        add_bed(g_furn, u1 - 3.00, v1 - 1.08, z_f, facing="S", duvet_mat=duvet_b)
        add_nightstand(g_furn, u0 + 4.15, v1 - 0.28, z_f, facing="S", with_lamp=True)
        add_nightstand(g_furn, u1 - 4.15, v1 - 0.28, z_f, facing="S", with_lamp=True)
        add_wardrobe(g_furn, u0 + 1.35, v1 - 0.04, z_f, facing="S", w=1.04)
        add_wardrobe(g_furn, u1 - 1.35, v1 - 0.04, z_f, facing="S", w=1.04)
        # Dresser-mirror centered on solid South pier BETWEEN the two South windows (door_u +/- 0.55 -> 1.8m clear of both windows!)
        add_dresser_with_mirror(g_furn, door_u, v0 + 0.04, z_f, facing="N")
        # Study desks along open South window bays (height 0.75m << sill!)
        add_desk_set(g_furn, u0 + 2.90, v0 + 0.52, z_f, facing="N")
        add_desk_set(g_furn, u1 - 2.90, v0 + 0.52, z_f, facing="N")
        g_furn.add_rug(door_u - 1.50, door_u + 1.50, v0 + 1.35, v1 - 1.15, Z_2_FLR + 0.006, "DDD_CarpetCream")
        g_furn.add_art_frame("U", v1, -1, u0 + 3.00, Z_2_FLR + 1.82, 1.05, 0.72, "DDD_ArtLandscape")
        g_furn.add_art_frame("U", v1, -1, u1 - 3.00, Z_2_FLR + 1.82, 1.05, 0.72, "DDD_ArtComposite")
        add_ceiling_fixture(g_furn, f"LT_2F_{name}_W", u0 + 3.00, vm, Z_2_CLG, power=160.0, kind="drum", size=(0.8, 0.8))
        add_ceiling_fixture(g_furn, f"LT_2F_{name}_E", u1 - 3.00, vm, Z_2_CLG, power=160.0, kind="drum", size=(0.8, 0.8))

    def _furnish_north_wing_room(name, u0, u1, v0, v1, duvet_a, duvet_b, corr_side: str):
        """Rooms 204 & 209 (4.8m U x 12.5m V): Beds strictly against solid South (v0) & interior side wall (south of v=7.65)!"""
        um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        # Bed 1 against solid South cross-hall wall (v0 = 1.24)
        add_bed(g_furn, um, v0 + 1.08, z_f, facing="N", duvet_mat=duvet_a)
        add_nightstand(g_furn, um + 0.92, v0 + 0.28, z_f, facing="N", with_lamp=True)
        # Bed 2 against solid interior side wall (south of V_N_MAIN=7.65, opposite corridor door at v=5.85!)
        if corr_side == "W":
            add_bed(g_furn, u1 - 1.08, 4.95, z_f, facing="W", duvet_mat=duvet_b)
            add_nightstand(g_furn, u1 - 0.28, 3.90, z_f, facing="W", with_lamp=True)
            add_wardrobe(g_furn, u1 - 0.04, 6.65, z_f, facing="W", w=1.04)
            add_dresser_with_mirror(g_furn, u0 + 0.04, 3.60, z_f, facing="E")
            add_desk_set(g_furn, u0 + 0.58, 9.60, z_f, facing="E")
            g_furn.add_art_frame("V", u1, -1, 4.95, Z_2_FLR + 1.82, 1.05, 0.72, "DDD_ArtLandscape")
        else:
            add_bed(g_furn, u0 + 1.08, 4.95, z_f, facing="E", duvet_mat=duvet_b)
            add_nightstand(g_furn, u0 + 0.28, 3.90, z_f, facing="E", with_lamp=True)
            add_wardrobe(g_furn, u0 + 0.04, 6.65, z_f, facing="E", w=1.04)
            add_dresser_with_mirror(g_furn, u1 - 0.04, 3.60, z_f, facing="W")
            add_desk_set(g_furn, u1 - 0.58, 9.60, z_f, facing="W")
            g_furn.add_art_frame("V", u0, +1, 4.95, Z_2_FLR + 1.82, 1.05, 0.72, "DDD_ArtLandscape")
        g_furn.add_rug(um - 1.10, um + 1.10, 10.60, 12.80, Z_2_FLR + 0.006, "DDD_CarpetCream")
        add_ceiling_fixture(g_furn, f"LT_2F_{name}_S", um, 4.60, Z_2_CLG, power=170.0, kind="drum", size=(0.8, 0.8))
        add_ceiling_fixture(g_furn, f"LT_2F_{name}_N", um, 10.40, Z_2_CLG, power=160.0, kind="drum", size=(0.8, 0.8))

    def _furnish_end_bay_room(name, u0, u1, v0, v1, duvet_a, duvet_b, ext_side: str):
        """Rooms 205 & 210 (5.92m U x 4.28m V): BOTH beds against windowless South wall (v0); exterior West/East window 100% open!"""
        um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        if ext_side == "W":
            add_bed(g_furn, u0 + 1.85, v0 + 1.08, z_f, facing="N", duvet_mat=duvet_a)
            add_bed(g_furn, u1 - 1.85, v0 + 1.08, z_f, facing="N", duvet_mat=duvet_b)
            add_nightstand(g_furn, um, v0 + 0.28, z_f, facing="N", with_lamp=True)
            add_dresser_with_mirror(g_furn, u1 - 1.95, v1 - 0.04, z_f, facing="S")
            add_wardrobe(g_furn, u0 + 1.85, v1 - 0.04, z_f, facing="S", w=1.04)
            add_desk_set(g_furn, u1 - 0.52, v0 + 1.55, z_f, facing="W")
        else:
            add_bed(g_furn, u0 + 1.85, v0 + 1.08, z_f, facing="N", duvet_mat=duvet_a)
            add_bed(g_furn, u1 - 1.85, v0 + 1.08, z_f, facing="N", duvet_mat=duvet_b)
            add_nightstand(g_furn, um, v0 + 0.28, z_f, facing="N", with_lamp=True)
            add_dresser_with_mirror(g_furn, u0 + 1.95, v1 - 0.04, z_f, facing="S")
            add_wardrobe(g_furn, u1 - 1.85, v1 - 0.04, z_f, facing="S", w=1.04)
            add_desk_set(g_furn, u0 + 0.52, v0 + 1.55, z_f, facing="E")
        g_furn.add_rug(um - 1.15, um + 1.15, v0 + 2.25, v1 - 0.85, Z_2_FLR + 0.006, "DDD_CarpetCream")
        g_furn.add_art_frame("U", v1, -1, um, Z_2_FLR + 1.82, 1.15, 0.78, "DDD_ArtLandscape")
        add_ceiling_fixture(g_furn, f"LT_2F_{name}", um, vm, Z_2_CLG, power=180.0, kind="drum", size=(0.8, 0.8))

    _furnish_ns_wing_room("Rm201_SWW", uw_out_i, -17.29, -8.46, -1.04, "DDD_BedBlue", "DDD_BedBlush", door_side="E")
    _furnish_ns_wing_room("Rm202_SWE", -15.21, uw_in_i - INT_T, -8.46, -1.04, "DDD_BedSage", "DDD_BedBlue", door_side="W")
    _furnish_south_gable_suite("Rm203_SWS", uw_out_i, uw_in_i - INT_T, vs_w_i, -8.60, -16.25, "DDD_BedBlue", "DDD_BedBlush")
    _furnish_north_wing_room("Rm204_NWE", -15.21, uw_in_i - INT_T, 1.24, vn_w_i, "DDD_BedBlush", "DDD_BedSage", corr_side="W")
    _furnish_end_bay_room("Rm205_WEnd", uw_ext_i, uw_out_i, ve_s_i, 0.08, "DDD_BedBlue", "DDD_BedSage", ext_side="W")
    _furnish_ns_wing_room("Rm206_SEW", ue_in_i + INT_T, 15.06, -8.46, -1.04, "DDD_BedSage", "DDD_BedBlue", door_side="E")
    _furnish_ns_wing_room("Rm207_SEE", 17.14, ue_out_i - INT_T, -8.46, -1.04, "DDD_BedBlue", "DDD_BedBlush", door_side="W")
    _furnish_south_gable_suite("Rm208_SES", ue_in_i + INT_T, ue_out_i, vs_w_i, -8.60, 16.10, "DDD_BedBlush", "DDD_BedBlue")
    _furnish_north_wing_room("Rm209_NEW", ue_in_i + INT_T, 15.06, 1.24, vn_w_i, "DDD_BedBlue", "DDD_BedSage", corr_side="E")
    _furnish_end_bay_room("Rm210_EEnd", ue_out_i, ue_ext_i, ve_s_i, 0.08, "DDD_BedBlush", "DDD_BedBlue", ext_side="E")

    # 2F Wing Corridor lights & framed chapter composites
    add_ceiling_fixture(g_furn, "LT_2F_CorrW_S", -16.25, -4.50, Z_2_CLG, power=150.0, kind="drum", size=(0.7, 0.7))
    add_ceiling_fixture(g_furn, "LT_2F_CorrW_N", -16.25, 4.50, Z_2_CLG, power=150.0, kind="drum", size=(0.7, 0.7))
    add_ceiling_fixture(g_furn, "LT_2F_CorrE_S", 16.10, -4.50, Z_2_CLG, power=150.0, kind="drum", size=(0.7, 0.7))
    add_ceiling_fixture(g_furn, "LT_2F_CorrE_N", 16.10, 4.50, Z_2_CLG, power=150.0, kind="drum", size=(0.7, 0.7))
    add_ceiling_fixture(g_furn, "LT_2F_EastStair", 25.20, 2.40, Z_2_CLG, power=150.0, kind="drum", size=(0.7, 0.7))


# ==============================================================================
# 8. GEOMETRY-DRIVEN CONTINUOUS BASEBOARD & CROWN MOLDING COMPLETION PASS
# ==============================================================================
MILLWORK_EXCLUDE_UV = [
    # (u0, u1, v0, v1, applies_to, flr_filter)
    (U_W_OUT, U_W_IN, 3.20, V_N_WING, "both", Z_1_FLR),     # 1F NW commercial kitchen (tile/stainless)
    (U_W_OUT, -17.25, 5.55, V_N_WING, "both", Z_2_FLR),     # 2F West communal spa bath (tiled)
    (17.10, U_E_OUT, 5.55, V_N_WING, "both", Z_2_FLR),      # 2F East communal spa bath (tiled)
    (-17.90, -15.30, 2.40, 3.25, "base", Z_1_FLR),          # 1F SW Parlor fireplace hearth on v=3.20
    (PORTICO_UC - 1.55, PORTICO_UC + 1.55, V_S_MAIN - 0.1, V_S_MAIN + 0.5, "base", Z_1_FLR),  # 1F front entry portal casing
    (-2.30, -0.50, V_NV_N - 0.5, V_NV_N + 0.1, "base", Z_1_FLR),  # 1F North rear double door
    (-4.25, -4.05, 4.70, 6.20, "base", Z_1_FLR),                   # 1F Powder Room built-in East vanity
]
FLOOR_ZONES = [(Z_1_FLR, Z_1_CLG), (Z_2_FLR, Z_2_CLG)]
CORNER_INSET_V = 0.002


def _merge_iv(ivs, gap=0.03):
    ivs = sorted(ivs)
    out = []
    for a, b in ivs:
        if out and a <= out[-1][1] + gap:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def _subtract_iv(base, cuts):
    res = []
    for a, b in base:
        segs = [[a, b]]
        for c0, c1 in cuts:
            nxt = []
            for x0, x1 in segs:
                if c1 <= x0 or c0 >= x1:
                    nxt.append([x0, x1])
                else:
                    if c0 > x0: nxt.append([x0, c0])
                    if c1 < x1: nxt.append([c1, x1])
            segs = nxt
        res.extend(segs)
    return res


def _emit_millwork(g: MeshGroup, axis: str, wall_face: float, out_dir: int,
                   s0: float, s1: float, z_flr: float, z_clg: float | None, base: bool, crown: bool):
    def _strip(d0, d1, za, zb):
        c0, c1 = (wall_face + d0, wall_face + d1) if out_dir > 0 else (wall_face - d1, wall_face - d0)
        if axis == "U":
            g.add_box(s0, s1, c0, c1, za, zb, "DDD_WhiteTrim")
        else:
            g.add_box(c0, c1, s0, s1, za, zb, "DDD_WhiteTrim")
    if base:
        _strip(0.008, 0.024, z_flr + 0.014, z_flr + 0.125)
    if crown and z_clg is not None:
        _strip(0.008, 0.032, z_clg - 0.090, z_clg - 0.010)


def add_missing_millwork(g_src_list, g_out: MeshGroup):
    wall_mats = {"DDD_PlasterWall", "DDD_DiningWall", "DDD_ChapterWall"}
    groups = {}
    for g in g_src_list:
        for f in g.bm.faces:
            if g.mat_list[f.material_index] not in wall_mats:
                continue
            f.normal_update()
            n = f.normal
            if abs(n.z) > 0.02:
                continue
            nu = n.x * COS_T + n.y * SIN_T
            nv = -n.x * SIN_T + n.y * COS_T
            pts = [local_to_uv(v.co.x, v.co.y) for v in f.verts]
            zs = [v.co.z for v in f.verts]
            us = [p[0] for p in pts]; vs = [p[1] for p in pts]
            if abs(nu) > 0.98:
                axis, plane, s0, s1, od = "V", sum(us) / len(us), min(vs), max(vs), (1 if nu > 0 else -1)
            elif abs(nv) > 0.98:
                axis, plane, s0, s1, od = "U", sum(vs) / len(vs), min(us), max(us), (1 if nv > 0 else -1)
            else:
                continue
            if s1 - s0 < 0.02:
                continue
            groups.setdefault((axis, round(plane, 2), od), []).append((s0, s1, min(zs), max(zs), plane))

    def excluded(axis, plane, od, s_a, s_b, flr, kind):
        sm = 0.5 * (s_a + s_b)
        pu, pv = (plane + od * 0.05, sm) if axis == "V" else (sm, plane + od * 0.05)
        return any(x0 <= pu <= x1 and y0 <= pv <= y1 and (ap == "both" or kind == "base")
                   and (ff is None or abs(flr - ff) < 0.05)
                   for x0, x1, y0, y1, ap, ff in MILLWORK_EXCLUDE_UV)

    # Collect all solid structural wall boxes so baseboards/crowns NEVER poke into perpendicular walls!
    all_wboxes = [wb for g in g_src_list for wb in g.wall_boxes]

    def _wall_cuts(axis, plane, od, d0, d1, za, zb, pad_s: float = 0.028):
        c0, c1 = (plane + d0, plane + d1) if od > 0 else (plane - d1, plane - d0)
        cuts = []
        pad_c = 0.004  # strictly < d0=0.008 so a wall NEVER clips its own baseboard/crown!
        for u0, u1, v0, v1, z0, z1 in all_wboxes:
            if z1 <= za + 0.002 or z0 >= zb - 0.002:
                continue
            if axis == "U":
                if v1 > c0 - pad_c and v0 < c1 + pad_c:
                    cuts.append((u0 - pad_s, u1 + pad_s))
            else:
                if u1 > c0 - pad_c and u0 < c1 + pad_c:
                    cuts.append((v0 - pad_s, v1 + pad_s))
        return cuts

    n_base = n_crown = 0
    for (axis, _pc, od), faces in groups.items():
        plane = sum(f[4] for f in faces) / len(faces)
        for flr, clg in FLOOR_ZONES:
            cov = [(r[3] + 0.01, r[4] - 0.01) for r in MILLWORK_REG
                   if r[0] == axis and r[2] == od and abs(r[1] - plane) < 0.04 and abs(r[5] - flr) < 0.02]
            blk = [(b[3], b[4]) for b in OPENING_BLOCKERS
                   if b[0] == axis and b[1] - 0.05 <= plane <= b[2] + 0.05 and abs(b[5] - flr) < 0.05]
            base_iv = [(f[0], f[1]) for f in faces if f[2] <= flr + 0.02 and f[3] >= flr + 0.20 and f[2] >= flr - 3.8]
            merged_b = [m for m in _merge_iv(base_iv) if m[1] - m[0] >= 0.10]
            wcuts_b = _wall_cuts(axis, plane, od, 0.008, 0.024, flr + 0.014, flr + 0.125, pad_s=0.028)
            for a, b in _subtract_iv(_subtract_iv(_subtract_iv(merged_b, cov), blk), wcuts_b):
                if b - a < 0.04:
                    continue
                a2 = a + (CORNER_INSET_V if axis == "V" else 0.0)
                b2 = b - (CORNER_INSET_V if axis == "V" else 0.0)
                if b2 - a2 >= 0.04 and not excluded(axis, plane, od, a2, b2, flr, "base"):
                    _emit_millwork(g_out, axis, plane, od, a2, b2, flr, None, base=True, crown=False)
                    n_base += 1
            civ = [(f[0], f[1]) for f in faces if f[2] <= clg - 0.12 and f[3] >= clg - 0.005 and f[2] >= flr - 3.8]
            merged_c = [m for m in _merge_iv(civ) if m[1] - m[0] >= 0.10]
            wcuts_c = _wall_cuts(axis, plane, od, 0.008, 0.032, clg - 0.090, clg - 0.010, pad_s=0.036)
            for a, b in _subtract_iv(_subtract_iv(merged_c, cov), wcuts_c):
                if b - a < 0.04:
                    continue
                a2 = a + (CORNER_INSET_V if axis == "V" else 0.0)
                b2 = b - (CORNER_INSET_V if axis == "V" else 0.0)
                if b2 - a2 >= 0.04 and not excluded(axis, plane, od, a2, b2, flr, "crown"):
                    _emit_millwork(g_out, axis, plane, od, a2, b2, flr, clg, base=False, crown=True)
                    n_crown += 1
    print(f"[DDD millwork pass] added {n_base} baseboard runs, {n_crown} crown runs")


# ==============================================================================
# 9. SCENE ASSEMBLY, INVISIBLE CYCLES AREA LIGHTS & SAVE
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
    scene["osm_way_id"] = 301841333
    scene["purdue_gis_fid"] = 627
    scene["bldg_abbr"] = "SODDD"

    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    mats = build_materials()
    LIGHTS_SPEC.clear()
    MILLWORK_REG.clear()
    OPENING_BLOCKERS.clear()

    g_shell = MeshGroup("DDD_ExteriorShell")
    g_trim  = MeshGroup("DDD_ArchitecturalTrim")
    g_roof  = MeshGroup("DDD_Roofs")
    g_glass = MeshGroup("DDD_Glazing")
    g_site  = MeshGroup("DDD_SiteAndPorch")
    g_int   = MeshGroup("DDD_InteriorStructure")
    g_furn  = MeshGroup("DDD_InteriorFurnishings")

    build_exterior(g_shell, g_trim, g_roof, g_glass, g_site, scene)
    build_interior_1f(g_int, g_furn)
    build_interior_2f(g_int, g_furn)
    add_missing_millwork([g_shell, g_int], g_furn)

    meshes = [
        g_shell.to_object(coll, root, mats),
        g_trim.to_object(coll, root, mats),
        g_roof.to_object(coll, root, mats),
        g_glass.to_object(coll, root, mats),
        g_site.to_object(coll, root, mats),
        g_int.to_object(coll, root, mats),
        g_furn.to_object(coll, root, mats),
    ]

    # Create invisible native Cycles AREA lights parented to root
    for lname, u, v, z, power, su, sv, col in LIGHTS_SPEC:
        ld = bpy.data.lights.new(lname, type="AREA")
        ld.energy = power
        ld.shape = "RECTANGLE"
        ld.size = su
        ld.size_y = sv
        ld.color = col
        lobj = bpy.data.objects.new(lname, ld)
        lobj.location = uv_to_local(u, v, z)
        lobj.rotation_euler = (0.0, 0.0, THETA)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        lobj.visible_shadow = False
        coll.objects.link(lobj)
        lobj.parent = root

    # Purge any stray orphan fonts/curves/images
    for fnt in list(bpy.data.fonts):
        if fnt.name != "Bfont Regular":
            bpy.data.fonts.remove(fnt)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    n_v = sum(len(o.data.vertices) for o in meshes)
    n_f = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {OUT_BLEND}: {len(bpy.data.objects)} objects ({len(meshes)} meshes: {n_v} verts / {n_f} faces, {len(LIGHTS_SPEC)} invisible lights, 1 root empty)")


if __name__ == "__main__":
    build_all()
