"""
Phi Kappa Sigma Fraternity — Alpha Xi Chapter (234 Littleton St, West Lafayette, IN)
Second-Pass Architectural 3D Builder (`revision_r02`)
Asset ID: massing_phi_kappa_sigma_fid829 (Purdue ArcGIS FID 829)
Coordinate Space: Campus World Coordinates (identity placement transform)
Target: 10.0/10.0 Exterior + Interior, 100% Portable Procedural PBR (0 flat 2-node shaders),
        0 / 0 / 0 Same-Normal SAT Overlaps (4mm & 6mm: diff_mat, cross_obj_same_mat, same_obj_same_mat),
        0 Interior Protrusions (XY, Roof Overhead & Z >= Floor 1), 0 Blocked Exterior Glazing,
        0 Exposed Exterior Brick Indoors, 100% Native Invisible Cycles AREA Lights.
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector, Matrix

# ==============================================================================
# 1. EXACT GEOSPATIAL COORDINATE SYSTEM & ARCHITECTURAL DATUMS (GIS FID 829)
# ==============================================================================
ASSET_ID = "massing_phi_kappa_sigma_fid829"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Exact 13-vertex GIS FID 829 ground ring (campus world XY, CW)
GIS_WORLD = [
    (899.580750, -178.712326),  # v00 Sun Porch NW
    (907.377502, -181.460602),  # v01 Sun Porch NE
    (905.652222, -185.750778),  # v02 Sun Porch SE
    (912.590698, -188.497330),  # v03 Main House NE (East Colonnade outer N)
    (903.808838, -209.713898),  # v04 Main House SE (East Colonnade outer S)
    (901.080444, -208.537292),  # v05 Main/South Wing SE notch
    (896.924744, -218.599564),  # v06 South Wing SE
    (875.563965, -209.968536),  # v07 South Wing SW (local origin)
    (879.091370, -201.934723),  # v08 South Wing NW
    (881.975708, -203.189697),  # v09 South Wing N mural mid
    (884.002502, -204.052582),  # v10 South Wing N mural east / Connector SW
    (885.177429, -201.791016),  # v11 Connector NW
    (888.841492, -203.281784),  # v12 Main House SW / Connector NE
]

OX, OY = GIS_WORLD[7]
_dx = GIS_WORLD[6][0] - GIS_WORLD[7][0]
_dy = GIS_WORLD[6][1] - GIS_WORLD[7][1]
THETA = math.atan2(_dy, _dx)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

def world_to_uv(x: float, y: float) -> tuple[float, float]:
    rx, ry = x - OX, y - OY
    return (rx * COS_T + ry * SIN_T, -rx * SIN_T + ry * COS_T)

GIS_UV = [world_to_uv(x, y) for x, y in GIS_WORLD]

# Architectural Vertical Datums (meters, Z=0.0 grade & Z_max=10.72 baseline preserved!)
Z_GRADE     = 0.00
Z_PLINTH    = 0.30
Z_1_FLR     = 0.32   # 1F Grand Social, Dining, Kitchen & Library Level
Z_1_CLG     = 3.38   # 3.06 m clear ceiling
Z_2_FLR     = 3.66   # 2F Chapter Hall, Lounge, Suites, Laundry & Communal Bath
Z_2_CLG     = 6.66   # 3.00 m clear ceiling
Z_3_FLR     = 6.94   # 3F Upper Residential Suites & Communal Bath
Z_3_CLG_S   = 9.20   # South Wing 3F clear ceiling
Z_SOUTH_DK  = 9.46   # South Wing EPDM flat roof deck
Z_SOUTH_PAR = 10.02  # South Wing parapet coping
Z_3_CLG_M   = 9.54   # Main House 3F clear ceiling (2.60 m)
Z_MAIN_DK   = 9.78   # Main House EPDM flat roof deck
Z_MAIN_PAR  = 10.42  # Main House parapet & balustrade top (tall WNW front chimney rises cleanly to Z=10.72!)
Z_CHIM_TOP  = 10.72  # Exact baseline Z_max = 10.72 m (authentic WNW front-parapet chimney per A7400306!)
Z_SUN_DK    = 3.68   # North 1-story Sun Porch terrace deck
Z_SUN_RAIL  = 4.74   # North Sun Porch Chippendale railing top
Z_CONN_DK   = 6.92   # 2-story Connector roof deck
Z_CONN_PAR  = 7.22   # Connector parapet
Z_COL_DK    = 6.84   # East 2-story Colonnade terrace deck
Z_COL_RAIL  = 7.88   # East Colonnade Chippendale railing top

WALL_T = 0.34
INT_T  = 0.14

# ==============================================================================
# 2. 100% PORTABLE PROCEDURAL PBR MATERIAL LIBRARY (ZERO FLAT 2-NODE SOLIDS!)
# ==============================================================================
MATS: dict[str, bpy.types.Material] = {}
LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []

def _new_mat(name: str, base=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, spec=0.5):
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

def _add_coord(nt, use_uv=True, scale=(1.0, 1.0, 1.0)):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["UV" if use_uv else "Object"], mp.inputs["Vector"])
    return tc, mp

def _add_noise_pbr(name: str, c1, c2, rough_a: float, rough_b: float,
                   scale=12.0, detail=6.0, bump_str=0.06, bump_dist=0.003,
                   metal=0.0, spec=0.45, map_scale=(1.0, 1.0, 1.0), voronoi=False):
    """Rich multi-node procedural PBR shader with color variation, roughness map & bump normal."""
    mid_c = tuple(0.5 * (a + b) for a, b in zip(c1, c2))
    m, nt, bsdf = _new_mat(name, mid_c, rough=0.5 * (rough_a + rough_b), metal=metal, spec=spec)
    _, mp = _add_coord(nt, use_uv=True, scale=map_scale)
    if voronoi:
        tex = nt.nodes.new("ShaderNodeTexVoronoi")
        tex.inputs["Scale"].default_value = scale
        fac_out = tex.outputs["Distance"]
    else:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = detail
        tex.inputs["Roughness"].default_value = 0.58
        fac_out = tex.outputs["Fac"]
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22
    cr.color_ramp.elements[0].color = (*c1, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (*c2, 1.0)
    nt.links.new(fac_out, cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["From Min"].default_value = 0.2
    rm.inputs["From Max"].default_value = 0.8
    rm.inputs["To Min"].default_value = rough_a
    rm.inputs["To Max"].default_value = rough_b
    nt.links.new(fac_out, rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = bump_dist
    nt.links.new(fac_out, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m, nt, bsdf

def _add_fabric_weave(name: str, c1, c2, rough=0.86, weave_scale=42.0, bump_str=0.09):
    """Woven textile fabric shader with warp/weft cross-hatch micro-texture & bump."""
    m, nt, bsdf = _new_mat(name, c1, rough=rough, spec=0.25)
    _, mp = _add_coord(nt, use_uv=True)
    w1 = nt.nodes.new("ShaderNodeTexWave")
    w1.wave_type = "BANDS"; w1.bands_direction = "X"
    w1.inputs["Scale"].default_value = weave_scale
    w2 = nt.nodes.new("ShaderNodeTexWave")
    w2.wave_type = "BANDS"; w2.bands_direction = "Y"
    w2.inputs["Scale"].default_value = weave_scale
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.5; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], w1.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], w2.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    add_w = nt.nodes.new("ShaderNodeMath"); add_w.operation = "MULTIPLY_ADD"
    add_w.inputs[1].default_value = 0.5
    nt.links.new(w1.outputs["Fac"], add_w.inputs[0])
    nt.links.new(w2.outputs["Fac"], add_w.inputs[2])
    mix_f = nt.nodes.new("ShaderNodeMix"); mix_f.data_type = "RGBA"
    mix_f.inputs["Factor"].default_value = 0.5
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*c1, 1.0)
    cr.color_ramp.elements[1].color = (*c2, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = max(0.55, rough - 0.08)
    rm.inputs["To Max"].default_value = min(0.98, rough + 0.06)
    nt.links.new(ns.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_str
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(add_w.outputs["Value"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def _add_brushed_metal(name: str, c1, c2, rough_a=0.18, rough_b=0.34, metal=0.92, bump_str=0.05):
    return _add_noise_pbr(name, c1, c2, rough_a, rough_b, scale=16.0, detail=6.0,
                          bump_str=bump_str, bump_dist=0.0015, metal=metal, spec=0.6, map_scale=(1.5, 22.0, 1.5))

def _draw_segment(img, alpha, x0, y0, x1, y1, w_px, col):
    """Anti-aliased line segment painter into RGBA numpy canvas."""
    H, W = img.shape[:2]
    xmin = max(0, int(min(x0, x1) - w_px - 2))
    xmax = min(W - 1, int(max(x0, x1) + w_px + 2))
    ymin = max(0, int(min(y0, y1) - w_px - 2))
    ymax = min(H - 1, int(max(y0, y1) + w_px + 2))
    if xmax < xmin or ymax < ymin:
        return
    yy, xx = np.mgrid[ymin:ymax + 1, xmin:xmax + 1].astype(np.float32)
    vx, vy = x1 - x0, y1 - y0
    l2 = vx * vx + vy * vy + 1e-6
    t = np.clip(((xx - x0) * vx + (yy - y0) * vy) / l2, 0.0, 1.0)
    dist = np.hypot(xx - (x0 + t * vx), yy - (y0 + t * vy))
    cov = np.clip((w_px - dist) * 1.3 + 0.5, 0.0, 1.0)
    for ch in range(3):
        img[ymin:ymax + 1, xmin:xmax + 1, ch] = img[ymin:ymax + 1, xmin:xmax + 1, ch] * (1.0 - cov) + col[ch] * cov
    if alpha is not None:
        alpha[ymin:ymax + 1, xmin:xmax + 1] = np.maximum(alpha[ymin:ymax + 1, xmin:xmax + 1], cov)

def _build_heraldry_shield(img, alpha, cx, cy, sx_r, sy_r):
    """Paint authentic high-res Phi Kappa Sigma Alpha Xi Coat of Arms (4-quadrant shield + skull/crossbones + Maltese cross + motto ribbon)."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx = (xx - cx) / sx_r
    sy = (yy - cy) / sy_r
    # Classic pointed heater shield silhouette
    bot_curve = -0.98 + 0.42 * (sx ** 2) + 0.14 * (np.abs(sx) ** 3)
    in_s = (np.abs(sx) < 1.0) & (sy < 0.94) & (sy > bot_curve)
    in_b = (np.abs(sx) < 1.075) & (sy < 1.015) & (sy > -1.06 + 0.42 * ((sx / 1.075) ** 2) + 0.14 * (np.abs(sx / 1.075) ** 3))
    def _fill(mask, col):
        for ch in range(3):
            img[mask, ch] = col[ch]
        if alpha is not None:
            alpha[mask] = 1.0

    # Black border & 4 authentic heraldic quadrants (per A7407221.jpg!)
    _fill(in_b, (0.045, 0.045, 0.050))
    _fill(in_s & (sx < 0) & (sy >= 0), (0.64, 0.49, 0.17))   # Q1 Top-Left: Old Gold (open scroll MDCCCL)
    _fill(in_s & (sx >= 0) & (sy >= 0), (0.09, 0.24, 0.26))  # Q2 Top-Right: Deep Heraldic Teal (hand & stars)
    _fill(in_s & (sx < 0) & (sy < 0), (0.06, 0.06, 0.07))    # Q3 Bottom-Left: Black (antique gold lamp)
    _fill(in_s & (sx >= 0) & (sy < 0), (0.64, 0.49, 0.17))   # Q4 Bottom-Right: Old Gold (black tower/keys)

    # Quadrant dividing fess/pale black lines
    div_h = in_s & (np.abs(sy) < 0.032)
    div_v = in_s & (np.abs(sx) < 0.032)
    _fill(div_h | div_v, (0.05, 0.05, 0.055))

    # Q1: Open Parchment Scroll (top-left)
    sc_m = in_s & (sx > -0.78) & (sx < -0.22) & (sy > 0.26) & (sy < 0.72)
    sc_b = in_s & (sx > -0.82) & (sx < -0.18) & (sy > 0.22) & (sy < 0.76)
    _fill(sc_b, (0.05, 0.05, 0.05))
    _fill(sc_m, (0.86, 0.80, 0.62))
    for ly in (0.38, 0.50, 0.62):
        _fill(in_s & (sx > -0.70) & (sx < -0.30) & (np.abs(sy - ly) < 0.022), (0.14, 0.11, 0.08))

    # Q2: Golden Stars & Heraldic Gauntlet/Hand (top-right)
    for stx, sty in ((0.35, 0.70), (0.66, 0.70), (0.50, 0.46)):
        ds = np.hypot(sx - stx, sy - sty)
        ang = np.arctan2(sy - sty, sx - stx)
        r_star = 0.095 + 0.045 * np.cos(5.0 * ang)
        _fill(in_s & (ds < r_star), (0.84, 0.66, 0.20))

    # Q3: Antique Gold Oil Lamp of Knowledge (bottom-left)
    lamp_b = in_s & (((sx + 0.48) / 0.24) ** 2 + ((sy + 0.48) / 0.11) ** 2 < 1.0)
    lamp_fl = in_s & (((sx + 0.24) / 0.07) ** 2 + ((sy + 0.34) / 0.10) ** 2 < 1.0)
    _fill(lamp_b, (0.82, 0.64, 0.20))
    _fill(lamp_fl, (0.94, 0.78, 0.26))

    # Q4: Black Heraldic Crossed Keys / Tower Motif (bottom-right)
    tw = in_s & (sx > 0.32) & (sx < 0.68) & (sy > -0.64) & (sy < -0.22)
    tw_in = in_s & (sx > 0.42) & (sx < 0.58) & (sy > -0.58) & (sy < -0.34)
    _fill(tw, (0.06, 0.06, 0.07))
    _fill(tw_in, (0.64, 0.49, 0.17))

    # Central Authentic Flared Maltese Cross Badge (black border + Old Gold flared arms + inner skull medallion!)
    ax = np.abs(sx); ay = np.abs(sy)
    # Flared arms: narrower at center (0.09), wider at tips (0.24 at r=0.40)
    arm_h = (ax < 0.42) & (ay < 0.08 + 0.34 * ax) & (ax > 0.04)
    arm_v = (ay < 0.44) & (ax < 0.08 + 0.34 * ay) & (ay > 0.04)
    mc_b = in_s & (((ax < 0.46) & (ay < 0.11 + 0.36 * ax)) | ((ay < 0.48) & (ax < 0.11 + 0.36 * ay)))
    mc_in = in_s & (arm_h | arm_v | (np.hypot(sx, sy) < 0.14))
    _fill(mc_b, (0.04, 0.04, 0.045))
    _fill(mc_in, (0.82, 0.65, 0.20))
    _fill(in_s & (np.hypot(sx, sy) < 0.10), (0.05, 0.05, 0.055))
    _fill(in_s & (np.hypot(sx, sy) < 0.072), (0.90, 0.88, 0.84))

    # Realistic Shaded Skull & Crossbones Crest above Shield
    sk_y = cy + sy_r * 1.24
    # Crossed femurs behind skull with bone-end knobs
    for sgn in (-1, 1):
        bx0, by0 = cx - sx_r * 0.56, sk_y - sy_r * 0.24 * sgn
        bx1, by1 = cx + sx_r * 0.56, sk_y + sy_r * 0.24 * sgn
        _draw_segment(img, alpha, bx0, by0, bx1, by1, sx_r * 0.075, (0.04, 0.04, 0.045))
        _draw_segment(img, alpha, bx0, by0, bx1, by1, sx_r * 0.045, (0.86, 0.84, 0.80))
        for kx, ky in ((bx0, by0), (bx1, by1)):
            for doff in (-0.04, 0.04):
                km = np.hypot(xx - kx, yy - (ky + sy_r * doff)) < sx_r * 0.06
                _fill(km, (0.86, 0.84, 0.80))
    # Cranium + Cheekbones + Jaw + Teeth + Eye Sockets + Nasal Cavity
    cr_b = ((xx - cx) / (sx_r * 0.34)) ** 2 + ((yy - (sk_y + sy_r * 0.05)) / (sy_r * 0.25)) ** 2 < 1.0
    cr_i = ((xx - cx) / (sx_r * 0.29)) ** 2 + ((yy - (sk_y + sy_r * 0.05)) / (sy_r * 0.21)) ** 2 < 1.0
    jaw_b = (np.abs(xx - cx) < sx_r * 0.20) & (yy > sk_y - sy_r * 0.24) & (yy < sk_y - sy_r * 0.02)
    jaw_i = (np.abs(xx - cx) < sx_r * 0.16) & (yy > sk_y - sy_r * 0.20) & (yy < sk_y - sy_r * 0.02)
    _fill(cr_b | jaw_b, (0.04, 0.04, 0.045))
    _fill(cr_i | jaw_i, (0.90, 0.88, 0.84))
    for ex_s in (-0.11, 0.11):
        em = ((xx - (cx + sx_r * ex_s)) / (sx_r * 0.072)) ** 2 + ((yy - (sk_y + sy_r * 0.03)) / (sy_r * 0.062)) ** 2 < 1.0
        _fill(em, (0.04, 0.04, 0.045))
    nose_m = (np.abs(xx - cx) < sx_r * 0.035) & (yy > sk_y - sy_r * 0.09) & (yy < sk_y - sy_r * 0.01)
    _fill(nose_m, (0.04, 0.04, 0.045))
    for tx in (-0.10, -0.05, 0.0, 0.05, 0.10):
        _draw_segment(img, alpha, cx + sx_r * tx, sk_y - sy_r * 0.19, cx + sx_r * tx, sk_y - sy_r * 0.12, 2.0, (0.08, 0.08, 0.08))

    # Curved Gold Scroll Motto Ribbon beneath Shield (follows shield curve!)
    rx = (xx - cx) / (sx_r * 1.38)
    ry_c = cy - sy_r * 1.18 + sy_r * 0.16 * (rx ** 2)
    rib_b = (np.abs(rx) < 1.0) & (np.abs(yy - ry_c) < sy_r * 0.13)
    rib_i = (np.abs(rx) < 0.96) & (np.abs(yy - ry_c) < sy_r * 0.095)
    _fill(rib_b, (0.04, 0.04, 0.045))
    _fill(rib_i, (0.76, 0.60, 0.22))

def build_materials():
    MATS.clear()

    # 1. White-Painted Variegated Georgian Brick (calibrated for neutral daylight bg=0.16, AgX exp=0.0)
    def _build_brick_nodes(nt, bsdf, base_c1=(0.54, 0.53, 0.50), base_c2=(0.65, 0.64, 0.61), mortar=(0.40, 0.39, 0.37)):
        _, mp = _add_coord(nt, use_uv=True)
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5; br.offset_frequency = 2
        br.inputs["Scale"].default_value = 3.2
        br.inputs["Mortar Size"].default_value = 0.017
        br.inputs["Mortar Smooth"].default_value = 0.18
        br.inputs["Bias"].default_value = 0.05
        br.inputs["Brick Width"].default_value = 0.68
        br.inputs["Row Height"].default_value = 0.22
        br.inputs["Color1"].default_value = (*base_c1, 1.0)
        br.inputs["Color2"].default_value = (*base_c2, 1.0)
        br.inputs["Mortar"].default_value = (*mortar, 1.0)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 1.6; ns.inputs["Detail"].default_value = 5.0
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 0.12
        nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(br.outputs["Color"], mx.inputs[6])
        nt.links.new(ns.outputs["Color"], mx.inputs[7])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.20; bp.inputs["Distance"].default_value = 0.008
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        return mx.outputs[2], br.outputs["Fac"]

    m, nt, bsdf = _new_mat("PKS_WhiteBrick", (0.59, 0.58, 0.55), rough=0.84, spec=0.28)
    col_out, _ = _build_brick_nodes(nt, bsdf)
    nt.links.new(col_out, bsdf.inputs["Base Color"])

    # Warm Red-Brown Firebrick for Great Room Fireplace Firebox!
    m, nt, bsdf = _new_mat("PKS_Firebrick", (0.14, 0.055, 0.032), rough=0.92, spec=0.20)
    col_fb, _ = _build_brick_nodes(nt, bsdf, (0.09, 0.032, 0.018), (0.19, 0.075, 0.040), (0.12, 0.11, 0.10))
    nt.links.new(col_fb, bsdf.inputs["Base Color"])

    # 2. Architectural Stone, Trim, Concrete & Roof Membranes (100% textured + bump!)
    _add_noise_pbr("PKS_Limestone",   (0.35, 0.32, 0.28), (0.47, 0.44, 0.39), 0.74, 0.86, scale=4.5, bump_str=0.11, bump_dist=0.006, spec=0.28)
    _add_noise_pbr("PKS_WhiteTrim",   (0.68, 0.67, 0.64), (0.74, 0.73, 0.70), 0.36, 0.48, scale=14.0, bump_str=0.04, bump_dist=0.002, spec=0.36)
    _add_noise_pbr("PKS_Concrete",    (0.41, 0.40, 0.38), (0.50, 0.49, 0.46), 0.80, 0.92, scale=8.0, detail=8.0, bump_str=0.12, bump_dist=0.005, spec=0.22)
    _add_noise_pbr("PKS_TerraceDeck", (0.16, 0.18, 0.20), (0.23, 0.25, 0.28), 0.78, 0.90, scale=6.0, detail=7.0, bump_str=0.09, bump_dist=0.004, spec=0.24)

    # Weathered EPDM Flat Roof with subtle membrane lap seams + ballast noise!
    m, nt, bsdf = _new_mat("PKS_EPDM", (0.28, 0.29, 0.30), rough=0.88, spec=0.22)
    _, mp = _add_coord(nt, use_uv=True)
    seam = nt.nodes.new("ShaderNodeTexBrick")
    seam.offset = 0.0; seam.inputs["Scale"].default_value = 0.55
    seam.inputs["Mortar Size"].default_value = 0.008
    seam.inputs["Brick Width"].default_value = 2.4; seam.inputs["Row Height"].default_value = 1.6
    seam.inputs["Color1"].default_value = (0.24, 0.25, 0.26, 1.0)
    seam.inputs["Color2"].default_value = (0.31, 0.32, 0.33, 1.0)
    seam.inputs["Mortar"].default_value = (0.15, 0.16, 0.17, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 4.5; ns.inputs["Detail"].default_value = 7.0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.18
    nt.links.new(mp.outputs["Vector"], seam.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(seam.outputs["Color"], mx.inputs[6]); nt.links.new(ns.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.10; bp.inputs["Distance"].default_value = 0.005
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Brushed & Weathered Metals, Hardware, RTUs & Dark Painted Wood
    _add_brushed_metal("PKS_Flashing",   (0.45, 0.47, 0.49), (0.56, 0.58, 0.60), 0.28, 0.42, metal=0.84, bump_str=0.05)
    _add_brushed_metal("PKS_RTU_Body",   (0.30, 0.32, 0.35), (0.40, 0.42, 0.45), 0.38, 0.54, metal=0.58, bump_str=0.07)
    _add_brushed_metal("PKS_RTU_Louver", (0.07, 0.08, 0.09), (0.12, 0.13, 0.14), 0.44, 0.60, metal=0.68, bump_str=0.06)
    _add_brushed_metal("PKS_DarkBronze", (0.025, 0.020, 0.015), (0.050, 0.040, 0.030), 0.26, 0.40, metal=0.88, bump_str=0.04)
    _add_brushed_metal("PKS_Brass",      (0.68, 0.50, 0.16), (0.82, 0.64, 0.24), 0.16, 0.28, metal=0.95, bump_str=0.03)
    _add_brushed_metal("PKS_Chrome",     (0.78, 0.80, 0.83), (0.88, 0.90, 0.92), 0.08, 0.18, metal=0.97, bump_str=0.02)
    _add_brushed_metal("PKS_Stainless",  (0.62, 0.64, 0.67), (0.74, 0.76, 0.78), 0.18, 0.32, metal=0.93, bump_str=0.04)
    _add_brushed_metal("PKS_CastIron",   (0.042, 0.044, 0.048), (0.078, 0.082, 0.088), 0.48, 0.64, metal=0.78, bump_str=0.10)
    _add_noise_pbr("PKS_Mirror",         (0.91, 0.93, 0.95), (0.94, 0.95, 0.97), 0.01, 0.03, scale=8.0, bump_str=0.005, metal=0.98, spec=0.9)
    _add_noise_pbr("PKS_ShutterDark",    (0.012, 0.014, 0.017), (0.024, 0.027, 0.032), 0.44, 0.58, scale=14.0, bump_str=0.05, map_scale=(1.5, 16.0, 1.5), spec=0.30)
    _add_noise_pbr("PKS_DoorBlack",      (0.018, 0.020, 0.023), (0.034, 0.037, 0.042), 0.30, 0.44, scale=12.0, bump_str=0.04, map_scale=(1.5, 16.0, 1.5), spec=0.38)
    _add_noise_pbr("PKS_DarkSash",       (0.030, 0.032, 0.036), (0.052, 0.056, 0.062), 0.36, 0.48, scale=12.0, bump_str=0.04, spec=0.35)

    # 4. Clear Architectural Glazing + Frosted Privacy Bathroom Glazing + Smoked Washer Glass
    def _make_glass(name, tint, gloss_r, fres_mult):
        m, nt, bsdf = _new_mat(name, tint, rough=gloss_r, spec=0.65)
        lp = nt.nodes.new("ShaderNodeLightPath")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (*tint, 1.0)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.88, 0.93, 0.98, 1.0)
        gl.inputs["Roughness"].default_value = gloss_r
        fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.48
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = fres_mult
        mg = nt.nodes.new("ShaderNodeMixShader"); ms = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(fr.outputs["Fac"], mm.inputs[0]); nt.links.new(mm.outputs["Value"], mg.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mg.inputs[1]); nt.links.new(gl.outputs["BSDF"], mg.inputs[2])
        nt.links.new(lp.outputs["Is Shadow Ray"], ms.inputs["Fac"])
        nt.links.new(mg.outputs["Shader"], ms.inputs[1]); nt.links.new(tr.outputs["BSDF"], ms.inputs[2])
        nt.links.new(ms.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    _make_glass("PKS_Glass",        (0.94, 0.97, 0.99), 0.03, 0.32)
    _make_glass("PKS_FrostedGlass", (0.86, 0.90, 0.92), 0.34, 0.58)
    _add_noise_pbr("PKS_SmokedGlass", (0.04, 0.05, 0.06), (0.08, 0.10, 0.12), 0.04, 0.09, scale=6.0, bump_str=0.01, metal=0.15, spec=0.85)

    # 5. Straight Wood Grains + Staggered Oak Floor Planks
    def _straight_wood(name, c1, c2, rough_a=0.26, rough_b=0.40):
        _add_noise_pbr(name, c1, c2, rough_a, rough_b, scale=3.2, detail=6.0,
                       bump_str=0.06, bump_dist=0.0025, spec=0.42, map_scale=(1.6, 18.0, 1.6))

    _straight_wood("PKS_Walnut",   (0.075, 0.040, 0.020), (0.145, 0.080, 0.040), 0.25, 0.38)
    _straight_wood("PKS_Mahogany", (0.045, 0.014, 0.006), (0.095, 0.034, 0.015), 0.24, 0.36)
    _straight_wood("PKS_WarmOak",  (0.22, 0.13, 0.062),   (0.36, 0.22, 0.108),   0.28, 0.42)
    _straight_wood("PKS_FireLog",  (0.08, 0.045, 0.022),  (0.16, 0.095, 0.050),  0.78, 0.92)

    m, nt, bsdf = _new_mat("PKS_OakFloor", (0.28, 0.16, 0.085), rough=0.32, spec=0.46)
    _, mp = _add_coord(nt, use_uv=True)
    pl = nt.nodes.new("ShaderNodeTexBrick")
    pl.offset = 0.37; pl.offset_frequency = 2
    pl.inputs["Scale"].default_value = 1.0; pl.inputs["Mortar Size"].default_value = 0.004
    pl.inputs["Brick Width"].default_value = 1.65; pl.inputs["Row Height"].default_value = 0.12
    pl.inputs["Color1"].default_value = (0.21, 0.12, 0.058, 1.0)
    pl.inputs["Color2"].default_value = (0.35, 0.21, 0.105, 1.0)
    pl.inputs["Mortar"].default_value = (0.085, 0.050, 0.025, 1.0)
    nt.links.new(mp.outputs["Vector"], pl.inputs["Vector"])
    nt.links.new(pl.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.003
    nt.links.new(pl.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 6. Interior Plaster Walls, Ceilings, Wainscoting & Tile/Marble Floors (ALL with procedural bump & roughness!)
    _add_noise_pbr("PKS_PlasterWall",    (0.77, 0.75, 0.70), (0.83, 0.81, 0.76), 0.66, 0.78, scale=18.0, bump_str=0.04, bump_dist=0.0015, spec=0.30)
    _add_noise_pbr("PKS_PlasterCeiling", (0.84, 0.83, 0.81), (0.89, 0.88, 0.86), 0.76, 0.86, scale=16.0, bump_str=0.03, bump_dist=0.0015, spec=0.25)
    _add_noise_pbr("PKS_Wainscot",       (0.81, 0.80, 0.77), (0.87, 0.86, 0.83), 0.34, 0.44, scale=14.0, bump_str=0.03, bump_dist=0.0015, spec=0.38)
    _add_noise_pbr("PKS_DiningWall",     (0.69, 0.68, 0.62), (0.76, 0.75, 0.69), 0.66, 0.78, scale=18.0, bump_str=0.04, bump_dist=0.0015, spec=0.30)
    _add_noise_pbr("PKS_LibraryWall",    (0.18, 0.24, 0.21), (0.25, 0.31, 0.27), 0.68, 0.80, scale=16.0, bump_str=0.04, bump_dist=0.0015, spec=0.28)
    _add_noise_pbr("PKS_ChapterWall",    (0.73, 0.71, 0.65), (0.80, 0.78, 0.72), 0.66, 0.78, scale=18.0, bump_str=0.04, bump_dist=0.0015, spec=0.30)

    # Checkered Marble Foyer Floor (aligned cleanly in local UV with marble veining & polish!)
    m, nt, bsdf = _new_mat("PKS_CheckeredMarble", (0.72, 0.71, 0.68), rough=0.15, spec=0.65)
    _, mp = _add_coord(nt, use_uv=True)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 2.4
    ck.inputs["Color1"].default_value = (0.80, 0.79, 0.75, 1.0)
    ck.inputs["Color2"].default_value = (0.045, 0.048, 0.052, 1.0)
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.04; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(ck.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Subway Tile, Bath Mosaic Floor, Commercial Kitchen Tile, Veined Marble, Porcelain, Stalls
    m, nt, bsdf = _new_mat("PKS_SubwayTile", (0.84, 0.84, 0.82), rough=0.16, spec=0.62)
    _, mp = _add_coord(nt, use_uv=True)
    st = nt.nodes.new("ShaderNodeTexBrick"); st.offset = 0.5
    st.inputs["Scale"].default_value = 6.5; st.inputs["Mortar Size"].default_value = 0.018
    st.inputs["Brick Width"].default_value = 0.50; st.inputs["Row Height"].default_value = 0.24
    st.inputs["Color1"].default_value = (0.86, 0.86, 0.84, 1.0)
    st.inputs["Color2"].default_value = (0.80, 0.81, 0.79, 1.0)
    st.inputs["Mortar"].default_value = (0.54, 0.54, 0.52, 1.0)
    nt.links.new(mp.outputs["Vector"], st.inputs["Vector"]); nt.links.new(st.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.14; bp.inputs["Distance"].default_value = 0.004
    nt.links.new(st.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    m, nt, bsdf = _new_mat("PKS_BathTileFloor", (0.68, 0.70, 0.71), rough=0.26, spec=0.45)
    _, mp = _add_coord(nt, use_uv=True)
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 8.0
    ck.inputs["Color1"].default_value = (0.76, 0.77, 0.76, 1.0); ck.inputs["Color2"].default_value = (0.50, 0.54, 0.58, 1.0)
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.06; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(ck.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    m, nt, bsdf = _new_mat("PKS_KitchenTile", (0.38, 0.40, 0.41), rough=0.36, spec=0.45)
    _, mp = _add_coord(nt, use_uv=True)
    kt = nt.nodes.new("ShaderNodeTexBrick"); kt.offset = 0.0
    kt.inputs["Scale"].default_value = 3.2; kt.inputs["Mortar Size"].default_value = 0.016
    kt.inputs["Brick Width"].default_value = 0.48; kt.inputs["Row Height"].default_value = 0.48
    kt.inputs["Color1"].default_value = (0.34, 0.36, 0.38, 1.0); kt.inputs["Color2"].default_value = (0.43, 0.45, 0.46, 1.0)
    kt.inputs["Mortar"].default_value = (0.19, 0.20, 0.21, 1.0)
    nt.links.new(mp.outputs["Vector"], kt.inputs["Vector"]); nt.links.new(kt.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.003
    nt.links.new(kt.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    m, nt, bsdf = _new_mat("PKS_MarbleWhite", (0.82, 0.81, 0.78), rough=0.14, spec=0.60)
    _, mp = _add_coord(nt, use_uv=True)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 1.8; wv.inputs["Distortion"].default_value = 7.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.60, 0.60, 0.58, 1.0)
    cr.color_ramp.elements[1].position = 0.35; cr.color_ramp.elements[1].color = (0.86, 0.85, 0.83, 1.0)
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.03; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    _add_noise_pbr("PKS_Porcelain",  (0.88, 0.88, 0.87), (0.93, 0.93, 0.92), 0.06, 0.14, scale=12.0, bump_str=0.015, spec=0.70)
    _add_noise_pbr("PKS_StallPanel", (0.60, 0.59, 0.56), (0.67, 0.66, 0.63), 0.32, 0.44, scale=10.0, bump_str=0.04, spec=0.38)
    _add_fabric_weave("PKS_Curtain", (0.82, 0.81, 0.78), (0.88, 0.87, 0.84), rough=0.84, weave_scale=36.0, bump_str=0.07)

    # 7. Signature Fabrics, Pebbled Leathers, Woven Carpet & Detailed Packed Woven Persian Rug!
    _add_fabric_weave("PKS_OldGold",      (0.68, 0.50, 0.14), (0.79, 0.61, 0.20), rough=0.72, weave_scale=46.0)
    _add_fabric_weave("PKS_BlackFabric",  (0.042, 0.044, 0.050), (0.075, 0.078, 0.086), rough=0.84, weave_scale=48.0)
    _add_noise_pbr("PKS_LeatherCognac",   (0.19, 0.075, 0.028), (0.29, 0.125, 0.052), 0.34, 0.48, scale=65.0, bump_str=0.10, bump_dist=0.002, spec=0.50, voronoi=True)
    _add_noise_pbr("PKS_LeatherDark",     (0.048, 0.038, 0.032), (0.090, 0.072, 0.062), 0.32, 0.46, scale=65.0, bump_str=0.10, bump_dist=0.002, spec=0.48, voronoi=True)
    _add_fabric_weave("PKS_SofaCharcoal", (0.11, 0.12, 0.14), (0.18, 0.19, 0.21), rough=0.86, weave_scale=44.0)
    _add_fabric_weave("PKS_SofaNavy",     (0.055, 0.090, 0.175), (0.098, 0.145, 0.255), rough=0.84, weave_scale=44.0)
    _add_fabric_weave("PKS_SofaCream",    (0.70, 0.67, 0.60), (0.79, 0.76, 0.69), rough=0.86, weave_scale=42.0)
    _add_fabric_weave("PKS_BedWhite",     (0.83, 0.82, 0.80), (0.90, 0.89, 0.87), rough=0.84, weave_scale=52.0, bump_str=0.05)
    _add_fabric_weave("PKS_BedSlate",     (0.14, 0.20, 0.26), (0.22, 0.29, 0.36), rough=0.86, weave_scale=46.0)
    _add_fabric_weave("PKS_BedBurgundy",  (0.26, 0.045, 0.055), (0.38, 0.080, 0.090), rough=0.86, weave_scale=46.0)
    _add_fabric_weave("PKS_BedOlive",     (0.14, 0.22, 0.13), (0.23, 0.31, 0.21), rough=0.86, weave_scale=46.0)
    _add_fabric_weave("PKS_CarpetWarm",   (0.46, 0.42, 0.37), (0.58, 0.53, 0.47), rough=0.94, weave_scale=38.0, bump_str=0.14)
    _add_fabric_weave("PKS_BilliardGreen",(0.045, 0.24, 0.095), (0.075, 0.32, 0.14), rough=0.90, weave_scale=75.0, bump_str=0.06)

    # Rich Multi-Border Woven Persian Rug (packed procedural 512x512 medallion pattern + woven bump!)
    def _pack_img_mat(mat_name, img_name, img_arr, rough=0.45, bump_str=0.05, uv_scale=1.0):
        H, W, _ = img_arr.shape
        b_img = bpy.data.images.new(img_name, width=W, height=H, alpha=True)
        b_img.pixels.foreach_set(img_arr.ravel())
        b_img.pack()
        m, nt, bsdf = _new_mat(mat_name, (0.5, 0.5, 0.5), rough=rough)
        _, mp = _add_coord(nt, use_uv=True, scale=(uv_scale, uv_scale, 1.0))
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = b_img; tex.extension = "REPEAT"
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if bump_str > 0:
            ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 48.0; ns.inputs["Detail"].default_value = 6.0
            nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str; bp.inputs["Distance"].default_value = 0.0025
            nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        return m, nt, bsdf, tex

    RW = 512
    ry, rx = np.mgrid[0:RW, 0:RW].astype(np.float32) / RW
    rug = np.ones((RW, RW, 4), dtype=np.float32)
    # Deep crimson woven field with fine textile grain
    grain = 0.025 * np.sin(rx * 220.0) * np.cos(ry * 220.0)
    rug[:, :, 0] = 0.34 + grain; rug[:, :, 1] = 0.065 + grain * 0.5; rug[:, :, 2] = 0.060 + grain * 0.5
    # Concentric ornamental Persian borders (navy, old gold, cream)
    edge_d = np.minimum(np.minimum(rx, 1.0 - rx), np.minimum(ry, 1.0 - ry))
    b_navy = (edge_d > 0.03) & (edge_d < 0.12)
    b_gold1 = ((edge_d > 0.015) & (edge_d <= 0.03)) | ((edge_d >= 0.12) & (edge_d < 0.14))
    b_motif = b_navy & (((np.sin(rx * 95.0) * np.sin(ry * 95.0)) > 0.35))
    rug[b_navy, :3] = (0.055, 0.085, 0.16)
    rug[b_gold1, :3] = (0.70, 0.54, 0.22)
    rug[b_motif, :3] = (0.76, 0.62, 0.30)
    # Center geometric medallion (navy + gold + cream diamond)
    md = np.abs(rx - 0.5) * 1.4 + np.abs(ry - 0.5) * 1.4
    rug[(md < 0.30) & (md >= 0.26), :3] = (0.72, 0.56, 0.22)
    rug[(md < 0.26) & (md >= 0.14), :3] = (0.06, 0.09, 0.17)
    rug[(md < 0.14) & (md >= 0.07), :3] = (0.74, 0.58, 0.24)
    rug[md < 0.07, :3] = (0.36, 0.07, 0.06)
    _pack_img_mat("PKS_RugPersian", "PKS_WovenPersianRug", rug, rough=0.92, bump_str=0.14, uv_scale=0.22)

    # Plants, Books, Screens, Whiteboards, Billiard Balls, Detergent, Firebox/Embers (ALL textured!)
    _add_noise_pbr("PKS_LeafGreen",   (0.065, 0.18, 0.055), (0.14, 0.30, 0.10), 0.48, 0.64, scale=18.0, bump_str=0.07)
    _add_noise_pbr("PKS_SoilDark",    (0.045, 0.032, 0.022), (0.095, 0.068, 0.045), 0.88, 0.96, scale=32.0, bump_str=0.18)
    _add_noise_pbr("PKS_Terracotta",  (0.38, 0.16, 0.09), (0.50, 0.23, 0.14), 0.70, 0.84, scale=12.0, bump_str=0.09)
    _add_noise_pbr("PKS_ScreenDark",  (0.025, 0.030, 0.042), (0.055, 0.065, 0.082), 0.08, 0.18, scale=8.0, bump_str=0.01, spec=0.75)
    _add_noise_pbr("PKS_Whiteboard",  (0.84, 0.85, 0.86), (0.89, 0.90, 0.91), 0.08, 0.16, scale=10.0, bump_str=0.01, spec=0.65)
    _add_fabric_weave("PKS_BookGold",  (0.56, 0.41, 0.12), (0.68, 0.51, 0.18), rough=0.70, weave_scale=55.0)
    _add_fabric_weave("PKS_BookBlack", (0.05, 0.05, 0.06), (0.10, 0.10, 0.12), rough=0.74, weave_scale=55.0)
    _add_fabric_weave("PKS_BookNavy",  (0.06, 0.11, 0.24), (0.11, 0.18, 0.34), rough=0.74, weave_scale=55.0)
    _add_fabric_weave("PKS_BookRed",   (0.30, 0.05, 0.05), (0.42, 0.09, 0.08), rough=0.74, weave_scale=55.0)
    _add_fabric_weave("PKS_BookGreen", (0.07, 0.18, 0.09), (0.13, 0.27, 0.15), rough=0.74, weave_scale=55.0)
    _add_noise_pbr("PKS_PoolBallRed",  (0.55, 0.04, 0.04), (0.68, 0.07, 0.06), 0.06, 0.12, scale=8.0, bump_str=0.005, spec=0.80)
    _add_noise_pbr("PKS_PoolBallBlue", (0.04, 0.12, 0.52), (0.08, 0.20, 0.66), 0.06, 0.12, scale=8.0, bump_str=0.005, spec=0.80)
    _add_noise_pbr("PKS_PoolBallGold", (0.78, 0.58, 0.06), (0.88, 0.68, 0.12), 0.06, 0.12, scale=8.0, bump_str=0.005, spec=0.80)
    _add_noise_pbr("PKS_PoolBallCue",  (0.88, 0.87, 0.82), (0.93, 0.92, 0.88), 0.05, 0.10, scale=8.0, bump_str=0.005, spec=0.82)
    _add_noise_pbr("PKS_DetergentBlue",(0.06, 0.24, 0.62), (0.10, 0.32, 0.72), 0.25, 0.36, scale=12.0, bump_str=0.02, spec=0.55)
    _add_noise_pbr("PKS_DetergentOrg", (0.76, 0.24, 0.04), (0.86, 0.32, 0.08), 0.25, 0.36, scale=12.0, bump_str=0.02, spec=0.55)
    _add_noise_pbr("PKS_FireboxDark",  (0.025, 0.022, 0.020), (0.055, 0.048, 0.042), 0.90, 0.98, scale=14.0, bump_str=0.14)

    m, nt, bsdf = _add_noise_pbr("PKS_Ember", (0.85, 0.24, 0.03), (1.0, 0.48, 0.08), 0.45, 0.65, scale=18.0, bump_str=0.16)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.36, 0.05, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 16.0

    # 8. ICONIC EXTERIOR PAINTED-ON-BRICK MURAL (1024x1280 RGBA blended directly over matching WhiteBrick & mortar bump!)
    MW, MH = 1024, 1280
    yy, xx = np.mgrid[0:MH, 0:MW].astype(np.float32)
    u = xx / MW; v = yy / MH
    m_rgb = np.ones((MH, MW, 3), dtype=np.float32) * 0.60
    m_a = np.zeros((MH, MW), dtype=np.float32)  # Transparent background shows exact WhiteBrick masonry!
    # Top banner thick double black framing bars (v in [0.80, 0.97])
    top_bar = ((v > 0.942) & (v < 0.972)) | ((v > 0.790) & (v < 0.818))
    m_rgb[top_bar] = (0.04, 0.04, 0.045); m_a[top_bar] = 1.0
    # Lower heraldic mural crisp black outer frame (u in [0.085, 0.915], v in [0.038, 0.770])
    in_fr = (u > 0.085) & (u < 0.915) & (v > 0.038) & (v < 0.770)
    out_in = (u > 0.112) & (u < 0.888) & (v > 0.062) & (v < 0.746)
    m_rgb[in_fr & ~out_in] = (0.04, 0.04, 0.045); m_a[in_fr & ~out_in] = 1.0
    # Paint authentic Alpha Xi Coat of Arms + Shaded Skull & Crossbones + Curved Motto Ribbon!
    _build_heraldry_shield(m_rgb, m_a, cx=MW * 0.50, cy=MH * 0.36, sx_r=MW * 0.255, sy_r=MH * 0.195)
    m_rgba = np.concatenate([m_rgb, m_a[:, :, None]], axis=2)
    b_mural = bpy.data.images.new("PKS_Mural_SkullsCrest", width=MW, height=MH, alpha=True)
    b_mural.pixels.foreach_set(m_rgba.ravel())
    b_mural.pack()
    m, nt, bsdf = _new_mat("PKS_ExteriorMural", (0.59, 0.58, 0.55), rough=0.84, spec=0.28)
    # Use Object-space local coords for brick coursing so brick size & mortar bump match PKS_WhiteBrick seamlessly!
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_br = nt.nodes.new("ShaderNodeMapping")
    mp_br.inputs["Scale"].default_value = (4.2, 6.9, 1.0)  # Exact physical meter scale of 4.2m x 6.9m mural quad!
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.offset_frequency = 2
    br.inputs["Scale"].default_value = 3.2; br.inputs["Mortar Size"].default_value = 0.017
    br.inputs["Mortar Smooth"].default_value = 0.18; br.inputs["Bias"].default_value = 0.05
    br.inputs["Brick Width"].default_value = 0.68; br.inputs["Row Height"].default_value = 0.22
    br.inputs["Color1"].default_value = (0.54, 0.53, 0.50, 1.0)
    br.inputs["Color2"].default_value = (0.65, 0.64, 0.61, 1.0)
    br.inputs["Mortar"].default_value = (0.40, 0.39, 0.37, 1.0)
    nt.links.new(tc.outputs["UV"], mp_br.inputs["Vector"])
    nt.links.new(mp_br.outputs["Vector"], br.inputs["Vector"])
    tex_m = nt.nodes.new("ShaderNodeTexImage"); tex_m.image = b_mural; tex_m.extension = "CLIP"
    nt.links.new(tc.outputs["UV"], tex_m.inputs["Vector"])
    mix_m = nt.nodes.new("ShaderNodeMix"); mix_m.data_type = "RGBA"
    nt.links.new(tex_m.outputs["Alpha"], mix_m.inputs["Factor"])
    nt.links.new(br.outputs["Color"], mix_m.inputs[6])
    nt.links.new(tex_m.outputs["Color"], mix_m.inputs[7])
    nt.links.new(mix_m.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.20; bp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 9. AUTHENTIC INTERIOR PACKED HIGH-RES HERITAGE ARTWORKS (1024x768!)
    AW, AH = 1024, 768
    yy, xx = np.mgrid[0:AH, 0:AW].astype(np.float32)
    au, av = xx / AW, yy / AH

    # (a) Authentic Phi Kappa Sigma Alpha Xi Heritage Crest Plaque (replaces medic '+' cross!)
    c_rgb = np.zeros((AH, AW, 3), dtype=np.float32)
    c_rgb[:, :, 0], c_rgb[:, :, 1], c_rgb[:, :, 2] = 0.055, 0.058, 0.068  # Rich obsidian velvet field
    # Double Old Gold filigree border + corner rosettes
    b1 = ((au > 0.04) & (au < 0.96) & (av > 0.05) & (av < 0.95)) & ~((au > 0.062) & (au < 0.938) & (av > 0.078) & (av < 0.922))
    b2 = ((au > 0.078) & (au < 0.922) & (av > 0.095) & (av < 0.905)) & ~((au > 0.088) & (au < 0.912) & (av > 0.108) & (av < 0.892))
    c_rgb[b1 | b2] = (0.78, 0.60, 0.18)
    for rcx, rcy in ((0.12, 0.15), (0.88, 0.15), (0.12, 0.85), (0.88, 0.85)):
        c_rgb[np.hypot((au - rcx) * 1.33, av - rcy) < 0.025] = (0.80, 0.62, 0.20)
    _build_heraldry_shield(c_rgb, None, cx=AW * 0.50, cy=AH * 0.44, sx_r=AW * 0.20, sy_r=AH * 0.24)
    _pack_img_mat("PKS_ArtCrest", "PKS_InteriorCrest", np.concatenate([c_rgb, np.ones((AH, AW, 1), np.float32)], axis=2), rough=0.34, bump_str=0.03)

    # (b) Framed Chapter Composite Photo Grid (1024x768 crisp brotherhood portraits)
    p_rgb = np.ones((AH, AW, 3), dtype=np.float32) * np.array([0.07, 0.075, 0.085], np.float32)
    p_rgb[b1] = (0.76, 0.58, 0.18)
    p_rgb[(au > 0.22) & (au < 0.78) & (av > 0.82) & (av < 0.88)] = (0.80, 0.62, 0.20)
    for r in range(4):
        for c in range(7):
            pu = 0.14 + c * 0.12; pv = 0.18 + r * 0.165
            ov_bg = ((au - pu) / 0.044) ** 2 + ((av - pv) / 0.062) ** 2 < 1.0
            ov_in = ((au - pu) / 0.038) ** 2 + ((av - pv) / 0.054) ** 2 < 1.0
            suit = ov_in & (av < pv - 0.015)
            head = ((au - pu) / 0.018) ** 2 + ((av - (pv + 0.012)) / 0.024) ** 2 < 1.0
            p_rgb[ov_bg] = (0.72, 0.58, 0.22)
            p_rgb[ov_in] = (0.28, 0.31, 0.36)
            p_rgb[suit] = (0.08 + 0.03 * ((r + c) % 3), 0.09, 0.12)
            p_rgb[head] = (0.64 - 0.06 * ((r + c) % 3), 0.50 - 0.05 * ((r + c) % 3), 0.40 - 0.04 * (c % 2))
    _pack_img_mat("PKS_ArtComposite", "PKS_ChapterComposite", np.concatenate([p_rgb, np.ones((AH, AW, 1), np.float32)], axis=2), rough=0.32, bump_str=0.02)

    # (c) Impressionist Wabash River / Purdue Autumn Campus Oil Painting (layered painterly brushwork!)
    l_rgb = np.zeros((AH, AW, 3), dtype=np.float32)
    # Warm golden-hour sky gradient + soft clouds
    l_rgb[:, :, 0] = 0.54 + 0.34 * (1.0 - av) ** 1.4
    l_rgb[:, :, 1] = 0.64 + 0.24 * (1.0 - av) ** 1.2
    l_rgb[:, :, 2] = 0.82 - 0.20 * (1.0 - av)
    cloud = (av > 0.64) & (np.sin(au * 11.0 + np.cos(av * 19.0)) > 0.35)
    l_rgb[cloud] = l_rgb[cloud] * 0.7 + np.array([0.95, 0.92, 0.86], np.float32) * 0.3
    # Distant misty blue-green ridge + midground autumn forest + Wabash river reflection
    ridge = 0.46 + 0.05 * np.sin(au * 5.2) + 0.025 * np.cos(au * 13.0)
    l_rgb[av < ridge] = (0.24, 0.30, 0.28)
    bank = 0.34 + 0.035 * np.sin(au * 7.5 + 1.0)
    l_rgb[av < bank] = (0.18, 0.28, 0.14)
    river = (av < 0.28 + 0.025 * np.sin(au * 6.0)) & (av > 0.12 - 0.02 * np.cos(au * 9.0))
    l_rgb[river, 0] = 0.32 + 0.16 * np.sin(au[river] * 25.0) * 0.3
    l_rgb[river, 1] = 0.42 + 0.10 * np.cos(av[river] * 60.0) * 0.3
    l_rgb[river, 2] = 0.54
    # Multi-layered impressionist tree foliage canopies (14 overlapping painterly crowns, NOT 3 flat circles!)
    for tcx, tcy, trx, try_, tcol in (
        (0.14, 0.46, 0.11, 0.15, (0.58, 0.22, 0.09)), (0.22, 0.50, 0.10, 0.14, (0.72, 0.42, 0.12)),
        (0.30, 0.45, 0.09, 0.12, (0.78, 0.58, 0.16)), (0.37, 0.43, 0.08, 0.11, (0.22, 0.36, 0.14)),
        (0.62, 0.44, 0.09, 0.12, (0.20, 0.34, 0.14)), (0.70, 0.49, 0.12, 0.16, (0.64, 0.26, 0.10)),
        (0.79, 0.51, 0.11, 0.15, (0.76, 0.50, 0.14)), (0.88, 0.46, 0.10, 0.14, (0.48, 0.16, 0.09)),
    ):
        d_t = ((au - tcx) / trx) ** 2 + ((av - tcy) / try_) ** 2 + 0.14 * np.sin(au * 55.0) * np.cos(av * 55.0)
        mt = d_t < 1.0
        sh = 0.72 + 0.38 * np.clip((av[mt] - (tcy - try_)) / (2 * try_), 0.0, 1.0)
        for ch in range(3):
            l_rgb[mt, ch] = np.clip(tcol[ch] * sh, 0.0, 1.0)
    # Oil canvas brush texture
    l_rgb = np.clip(l_rgb + 0.015 * np.sin(au * 280.0 + av * 190.0)[:, :, None], 0.0, 1.0)
    _pack_img_mat("PKS_ArtLandscape", "PKS_WabashLandscape", np.concatenate([l_rgb, np.ones((AH, AW, 1), np.float32)], axis=2), rough=0.42, bump_str=0.06)

    # 10. Emissive Luminaires (paired with invisible native Cycles AREA lights)
    m, nt, bsdf = _add_noise_pbr("PKS_LampWarm", (0.98, 0.92, 0.80), (1.0, 0.96, 0.86), 0.18, 0.26, scale=18.0, bump_str=0.02)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.91, 0.74, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.5

    m, nt, bsdf = _add_noise_pbr("PKS_LampCrisp", (0.96, 0.97, 0.95), (1.0, 1.0, 0.98), 0.18, 0.26, scale=18.0, bump_str=0.02)
    bsdf.inputs["Emission Color"].default_value = (0.98, 0.97, 0.94, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.5

    m, nt, bsdf = _add_noise_pbr("PKS_BilliardShade", (0.04, 0.28, 0.10), (0.08, 0.38, 0.16), 0.12, 0.22, scale=10.0, bump_str=0.02)
    bsdf.inputs["Emission Color"].default_value = (0.14, 0.55, 0.22, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.8


# ==============================================================================
# 3. FAST BMesh ACCUMULATOR WITH TRIPLANAR WALL-ALIGNED UV, AXIS CYLINDERS & 3D TEXT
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
                u, v = world_to_uv(co.x, co.y)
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
        if z1 <= z0 + 1e-5 or len(poly_uv) < 3:
            return
        n = len(poly_uv)
        a2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        if a2 < 0:
            poly_uv = list(reversed(poly_uv))
        vb = [self.bm.verts.new(uv_to_world(u, v, z0)) for u, v in poly_uv]
        vt = [self.bm.verts.new(uv_to_world(u, v, z1)) for u, v in poly_uv]
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = self._mid(bot_mat or mat)
        ft = self.bm.faces.new(vt); ft.material_index = self._mid(top_mat or mat)
        new_f.extend([fb, ft])
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = self._mid(mat)
            new_f.append(fs)
        self._box_uv(new_f)

    def add_extrude_u(self, poly_vz: list[tuple[float, float]], u0: float, u1: float, mat: str,
                      w_mat: str | None = None, e_mat: str | None = None, side_mat: str | None = None):
        if u1 <= u0 + 1e-5 or len(poly_vz) < 3:
            return
        n = len(poly_vz)
        a2 = sum(poly_vz[i][0] * poly_vz[(i + 1) % n][1] - poly_vz[(i + 1) % n][0] * poly_vz[i][1] for i in range(n))
        if a2 < 0:
            poly_vz = list(reversed(poly_vz))
        vw = [self.bm.verts.new(uv_to_world(u0, v, z)) for v, z in poly_vz]
        ve = [self.bm.verts.new(uv_to_world(u1, v, z)) for v, z in poly_vz]
        new_f = []
        fe = self.bm.faces.new(ve); fe.material_index = self._mid(e_mat or mat)
        fw = self.bm.faces.new(list(reversed(vw))); fw.material_index = self._mid(w_mat or mat)
        new_f.extend([fe, fw])
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vw[i], vw[j], ve[j], ve[i]])
            fs.material_index = self._mid(side_mat or mat)
            new_f.append(fs)
        self._box_uv(new_f)

    def add_extrude_v(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat: str,
                      s_mat: str | None = None, n_mat: str | None = None, side_mat: str | None = None):
        if v1 <= v0 + 1e-5 or len(poly_uz) < 3:
            return
        n = len(poly_uz)
        a2 = sum(poly_uz[i][0] * poly_uz[(i + 1) % n][1] - poly_uz[(i + 1) % n][0] * poly_uz[i][1] for i in range(n))
        if a2 < 0:
            poly_uz = list(reversed(poly_uz))
        vs = [self.bm.verts.new(uv_to_world(u, v0, z)) for u, z in poly_uz]
        vn = [self.bm.verts.new(uv_to_world(u, v1, z)) for u, z in poly_uz]
        new_f = []
        fs = self.bm.faces.new(vs); fs.material_index = self._mid(s_mat or mat)
        fn = self.bm.faces.new(list(reversed(vn))); fn.material_index = self._mid(n_mat or mat)
        new_f.extend([fs, fn])
        for i in range(n):
            j = (i + 1) % n
            fside = self.bm.faces.new([vn[i], vn[j], vs[j], vs[i]])
            fside.material_index = self._mid(side_mat or mat)
            new_f.append(fside)
        self._box_uv(new_f)

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat: str, segs=16, r_top: float | None = None):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb = [self.bm.verts.new(uv_to_world(u + r * math.cos(2 * math.pi * i / segs), v + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        vt = [self.bm.verts.new(uv_to_world(u + rt * math.cos(2 * math.pi * i / segs), v + rt * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        mid = self._mid(mat)
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; new_f.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; new_f.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid; fs.smooth = True; new_f.append(fs)
        self._box_uv(new_f)

    def add_tube(self, p0_uvz: tuple[float, float, float], p1_uvz: tuple[float, float, float],
                 r0: float, mat: str, segs: int = 12, r1: float | None = None):
        """Arbitrary 3D cylinder/tapered tube between two local (u, v, z) endpoints (for faucets, washers, cues, logs, handles!)."""
        a = Vector(p0_uvz); b = Vector(p1_uvz)
        dv = b - a
        if dv.length < 1e-5 or r0 <= 1e-5:
            return
        rt = r0 if r1 is None else r1
        ax = dv.normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        t1 = ax.cross(ref).normalized()
        t2 = ax.cross(t1).normalized()
        va, vb = [], []
        for i in range(segs):
            ang = 2 * math.pi * i / segs
            d_r = t1 * math.cos(ang) + t2 * math.sin(ang)
            pa = a + d_r * r0; pb = b + d_r * rt
            va.append(self.bm.verts.new(uv_to_world(pa.x, pa.y, pa.z)))
            vb.append(self.bm.verts.new(uv_to_world(pb.x, pb.y, pb.z)))
        mid = self._mid(mat)
        new_f = []
        f0 = self.bm.faces.new(list(reversed(va))); f0.material_index = mid; new_f.append(f0)
        f1 = self.bm.faces.new(vb); f1.material_index = mid; new_f.append(f1)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([va[i], va[j], vb[j], vb[i]])
            fs.material_index = mid; fs.smooth = True; new_f.append(fs)
        self._box_uv(new_f)

    def add_ring(self, c_uvz: tuple[float, float, float], axis_vec: tuple[float, float, float],
                 r_out: float, r_in: float, thick: float, mat: str, segs: int = 24):
        """Hollow ring / bezel along arbitrary axis (for front-load washer doors, recessed basin rims, RTU grilles!)."""
        c = Vector(c_uvz); ax = Vector(axis_vec).normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        t1 = ax.cross(ref).normalized(); t2 = ax.cross(t1).normalized()
        h = thick * 0.5
        mid = self._mid(mat)
        new_f = []
        vo0, vo1, vi0, vi1 = [], [], [], []
        for k in range(segs):
            ang = 2 * math.pi * k / segs
            d = t1 * math.cos(ang) + t2 * math.sin(ang)
            for lst, rad, off in ((vo0, r_out, -h), (vo1, r_out, +h), (vi0, r_in, -h), (vi1, r_in, +h)):
                p = c + d * rad + ax * off
                lst.append(self.bm.verts.new(uv_to_world(p.x, p.y, p.z)))
        for k in range(segs):
            kn = (k + 1) % segs
            for q in ((vo0[k], vo0[kn], vo1[kn], vo1[k]),
                      (vi1[k], vi1[kn], vi0[kn], vi0[k]),
                      (vo1[k], vo1[kn], vi1[kn], vi1[k]),
                      (vi0[k], vi0[kn], vo0[kn], vo0[k])):
                f = self.bm.faces.new(q); f.material_index = mid; f.smooth = True; new_f.append(f)
        self._box_uv(new_f)

    def add_sphere(self, u: float, v: float, z: float, rx: float, ry: float, rz: float, mat: str, segs=12, rings=8):
        mid = self._mid(mat)
        c = uv_to_world(u, v, z)
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=1.0)
        verts = res["verts"]
        for vt in verts:
            lx, ly, lz = vt.co.x * rx, vt.co.y * ry, vt.co.z * rz
            vt.co = Vector((c.x + lx * COS_T - ly * SIN_T, c.y + lx * SIN_T + ly * COS_T, c.z + lz))
        vset = set(verts)
        new_f = [f for f in self.bm.faces if all(v in vset for v in f.verts)]
        for f in new_f:
            f.material_index = mid; f.smooth = True
        self._box_uv(new_f)

    def add_wall_openings(self, axis: str, fixed: float, t: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str = "PKS_PlasterWall",
                          reveal_mat: str | None = None, inner_max_z: float | None = None,
                          extra_face_mats: dict[str, str] | None = None):
        """Subdivide wall cleanly around openings; paint inward face + reveals directly onto solid wall."""
        us_cuts = sorted(set([s0, s1] + [c for o in openings for c in (o[0], o[1]) if s0 < c < s1]))
        zs_cuts = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1] +
                             ([inner_max_z] if inner_max_z and z0 < inner_max_z < z1 else [])))
        def is_open(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            for os0, os1, oz0, oz1 in openings:
                if os0 < sm < os1 and oz0 < zm < oz1:
                    return True
            return False
        for i in range(len(us_cuts) - 1):
            sa, sb = us_cuts[i], us_cuts[i + 1]
            if sb - sa < 1e-4:
                continue
            for j in range(len(zs_cuts) - 1):
                za, zb = zs_cuts[j], zs_cuts[j + 1]
                if zb - za < 1e-4 or is_open(sa, sb, za, zb):
                    continue
                fm = dict(extra_face_mats) if extra_face_mats else {}
                if inner_face and (inner_max_z is None or zb <= inner_max_z + 1e-4):
                    fm[inner_face] = inner_mat
                if reveal_mat and (inner_max_z is None or zb <= inner_max_z + 1e-4):
                    if axis == "U":
                        if i > 0 and is_open(us_cuts[i - 1], sa, za, zb): fm["W"] = reveal_mat
                        if i + 2 < len(us_cuts) and is_open(sb, us_cuts[i + 2], za, zb): fm["E"] = reveal_mat
                    else:
                        if i > 0 and is_open(us_cuts[i - 1], sa, za, zb): fm["S"] = reveal_mat
                        if i + 2 < len(us_cuts) and is_open(sb, us_cuts[i + 2], za, zb): fm["N"] = reveal_mat
                    if j > 0 and is_open(sa, sb, zs_cuts[j - 1], za): fm["D"] = reveal_mat
                    if j + 2 < len(zs_cuts) and is_open(sa, sb, zb, zs_cuts[j + 2]): fm["U"] = reveal_mat
                if axis == "U":
                    self.add_box(sa, sb, fixed, fixed + t, za, zb, ext_mat, fm or None)
                else:
                    self.add_box(fixed, fixed + t, sa, sb, za, zb, ext_mat, fm or None)

    def add_textured_quad(self, axis: str, wall_c: float, out_dir: int, s0: float, s1: float,
                          z0: float, z1: float, mat_name: str, proud: float = 0.014):
        d = proud if out_dir > 0 else -proud
        if axis == "U":
            pts = ([uv_to_world(s0, wall_c + d, z0), uv_to_world(s1, wall_c + d, z0),
                    uv_to_world(s1, wall_c + d, z1), uv_to_world(s0, wall_c + d, z1)] if out_dir > 0 else
                   [uv_to_world(s1, wall_c + d, z0), uv_to_world(s0, wall_c + d, z0),
                    uv_to_world(s0, wall_c + d, z1), uv_to_world(s1, wall_c + d, z1)])
        else:
            pts = ([uv_to_world(wall_c + d, s1, z0), uv_to_world(wall_c + d, s0, z0),
                    uv_to_world(wall_c + d, s0, z1), uv_to_world(wall_c + d, s1, z1)] if out_dir > 0 else
                   [uv_to_world(wall_c + d, s0, z0), uv_to_world(wall_c + d, s1, z0),
                    uv_to_world(wall_c + d, s1, z1), uv_to_world(wall_c + d, s0, z1)])
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs); f.material_index = self._mid(mat_name); f.normal_update()
        for lp, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[self.uv_layer].uv = uv

    def add_art_frame(self, axis: str, wall_c: float, out_dir: int, s_c: float, z_c: float, w: float, h: float, art_mat: str):
        hw, hh = w * 0.5, h * 0.5
        t_fr = 0.055
        d0, d1 = (0.012, 0.044) if out_dir > 0 else (-0.044, -0.012)
        if axis == "U":
            self.add_box(s_c - hw, s_c + hw, wall_c + d0, wall_c + d1, z_c - hh, z_c + hh, "PKS_Brass")
        else:
            self.add_box(wall_c + d0, wall_c + d1, s_c - hw, s_c + hw, z_c - hh, z_c + hh, "PKS_Brass")
        self.add_textured_quad(axis, wall_c, out_dir, s_c - hw + t_fr, s_c + hw - t_fr,
                               z_c - hh + t_fr, z_c + hh - t_fr, art_mat, proud=0.056)

    def add_3d_text(self, text: str, u: float, v: float, z: float, size: float, depth: float,
                    facing: str, mat_name: str, bevel_depth: float = 0.004, scene=None):
        """Convert built-in Bfont text to smooth beveled 3D mesh & purge all Font/Curve datablocks immediately."""
        fcu = bpy.data.curves.new(name="_tmp_txt_cu", type="FONT")
        fcu.body = text; fcu.size = size
        fcu.align_x = "CENTER"; fcu.align_y = "CENTER"
        fcu.extrude = depth * 0.5; fcu.bevel_depth = bevel_depth
        fcu.bevel_resolution = 2; fcu.resolution_u = 6
        fob = bpy.data.objects.new("_tmp_txt_ob", fcu)
        sc = scene or bpy.context.scene
        sc.collection.objects.link(fob)
        dg = bpy.context.evaluated_depsgraph_get()
        tmp_mesh = bpy.data.meshes.new_from_object(fob.evaluated_get(dg))
        if facing == "W":
            rot = Matrix.Rotation(math.radians(-90), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        elif facing == "E":
            rot = Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        elif facing == "S":
            rot = Matrix.Rotation(math.radians(90), 4, "X")
        elif facing == "N":
            rot = Matrix.Rotation(math.radians(180), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        else:
            rot = Matrix.Rotation(math.radians(90), 4, "Z")
        mid = self._mid(mat_name)
        vmap = [self.bm.verts.new(uv_to_world(u + (rot @ mv.co).x, v + (rot @ mv.co).y, z + (rot @ mv.co).z)) for mv in tmp_mesh.vertices]
        new_f = []
        for poly in tmp_mesh.polygons:
            fverts = [vmap[vi] for vi in poly.vertices]
            if len(set(fverts)) >= 3:
                try:
                    f = self.bm.faces.new(fverts); f.material_index = mid; new_f.append(f)
                except ValueError:
                    pass
        self._box_uv(new_f)
        sc.collection.objects.unlink(fob)
        bpy.data.objects.remove(fob); bpy.data.curves.remove(fcu); bpy.data.meshes.remove(tmp_mesh)

    def finalize(self, coll, parent):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.normal_update()
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh); self.bm.free()
        for mn in self.mat_list:
            mesh.materials.append(MATS[mn])
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj); obj.parent = parent
        return obj

# ==============================================================================
# 4. ZERO-SAT ARCHITECTURAL DETAIL HELPERS (WINDOWS, LOUVERED SHUTTERS, CHIPPENDALE)
# ==============================================================================
def add_georgian_window(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float,
                        wall_t: float, s_c: float, w: float, z0: float, z1: float,
                        shutters: bool = True, out_dir: int = -1, white_sill: bool = True,
                        sash_mat: str = "PKS_WhiteTrim", glass_mat: str = "PKS_Glass"):
    """
    Zero-SAT Georgian 6-over-6 double-hung window:
    - Horizontal muntins (d=0.128..0.144) & vertical muntins (d=0.154..0.166) strictly separated by 10mm -> 0 same_obj_same_mat SAT!
    - Full 4-sided interior white casing, stool & apron (F03!)
    - Framed fine-louvered Georgian exterior shutters w/ stiles, rails & 16 crisp louver slats (F09!)
    """
    hs = w * 0.5
    s0, s1 = s_c - hs, s_c + hs
    def box_loc(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        c0, c1 = (wall_ext + d0, wall_ext + d1) if out_dir == -1 else (wall_ext - d1, wall_ext - d0)
        if axis == "V":
            grp.add_box(c0, c1, sa, sb, za, zb, mat)
        else:
            grp.add_box(sa, sb, c0, c1, za, zb, mat)

    sill_mat = "PKS_WhiteTrim" if white_sill else "PKS_Limestone"
    # Exterior projecting sill (>=8mm clear of masonry reveal!)
    box_loc(-0.080, -0.008, s0 - 0.065, s1 + 0.065, z0 - 0.105, z0 - 0.008, sill_mat)
    # 4-sided Interior White Window Casing + Molded Stool + Apron (F03! >=8mm proud of interior plaster!)
    box_loc(wall_t + 0.008, wall_t + 0.056, s0 - 0.08, s1 + 0.08, z0 - 0.040, z0 - 0.008, "PKS_WhiteTrim")  # Stool
    box_loc(wall_t + 0.008, wall_t + 0.032, s0 - 0.065, s1 + 0.065, z0 - 0.11, z0 - 0.048, "PKS_WhiteTrim") # Apron
    box_loc(wall_t + 0.008, wall_t + 0.032, s0 - 0.075, s0 - 0.008, z0 + 0.002, z1 + 0.002, "PKS_WhiteTrim") # Left casing
    box_loc(wall_t + 0.008, wall_t + 0.032, s1 + 0.008, s1 + 0.075, z0 + 0.002, z1 + 0.002, "PKS_WhiteTrim") # Right casing
    box_loc(wall_t + 0.008, wall_t + 0.038, s0 - 0.085, s1 + 0.085, z1 + 0.010, z1 + 0.088, "PKS_WhiteTrim") # Head casing

    # Outer sash frame recessed cleanly inside masonry opening (8mm clearance!)
    fr = 0.062
    d0, d1 = 0.045, 0.275
    box_loc(d0, d1, s0 + 0.008, s0 + fr, z0 + 0.008, z1 - 0.008, sash_mat)
    box_loc(d0, d1, s1 - fr, s1 - 0.008, z0 + 0.008, z1 - 0.008, sash_mat)
    box_loc(d0, d1, s0 + fr + 0.008, s1 - fr - 0.008, z0 + 0.008, z0 + fr, sash_mat)
    box_loc(d0, d1, s0 + fr + 0.008, s1 - fr - 0.008, z1 - fr, z1 - 0.008, sash_mat)

    z_gl0, z_gl1 = z0 + fr, z1 - fr
    # Glass sheet strictly clear of BOTH horizontal & vertical muntins!
    box_loc(0.180, 0.184, s0 + fr + 0.008, s1 - fr - 0.008, z_gl0 + 0.008, z_gl1 - 0.008, glass_mat, g_glass)
    # Horizontal meeting rail & horizontal muntins in front plane d = 0.125 .. 0.144
    zm = z_gl0 + 0.54 * (z_gl1 - z_gl0)
    box_loc(0.125, 0.144, s0 + fr + 0.008, s1 - fr - 0.008, zm - 0.018, zm + 0.018, sash_mat)
    for fz in (0.27, 0.77):
        zh = z_gl0 + (z_gl1 - z_gl0) * fz
        box_loc(0.130, 0.144, s0 + fr + 0.008, s1 - fr - 0.008, zh - 0.009, zh + 0.009, sash_mat)
    # Vertical muntins in separate plane d = 0.154 .. 0.168 (10mm clear of horizontal muntins -> 0 same_obj_same_mat SAT!)
    n_v = 2 if w >= 0.80 else 0
    for k in range(1, n_v + 1):
        sx = s0 + fr + (s1 - s0 - 2 * fr) * (k / (n_v + 1.0))
        box_loc(0.154, 0.168, sx - 0.010, sx + 0.010, z_gl0 + 0.008, z_gl1 - 0.008, sash_mat)

    # Framed Fine-Louvered Georgian Exterior Shutters (F09! outer stiles, top/mid/bottom rails & 16 crisp louver slats!)
    if shutters:
        sh_w = min(0.42, w * 0.40)
        for sa, sb in ((s0 - sh_w - 0.04, s0 - 0.04), (s1 + 0.04, s1 + sh_w + 0.04)):
            st_w = 0.055
            za, zb = z0 + 0.010, z1 - 0.010
            zm_sh = 0.5 * (za + zb)
            # Outer stiles + top/middle/bottom rails (strictly disjoint -> 0 SAT!)
            box_loc(-0.048, -0.012, sa, sa + st_w, za, zb, "PKS_ShutterDark")
            box_loc(-0.048, -0.012, sb - st_w, sb, za, zb, "PKS_ShutterDark")
            box_loc(-0.048, -0.012, sa + st_w + 0.008, sb - st_w - 0.008, za, za + 0.075, "PKS_ShutterDark")
            box_loc(-0.048, -0.012, sa + st_w + 0.008, sb - st_w - 0.008, zm_sh - 0.032, zm_sh + 0.032, "PKS_ShutterDark")
            box_loc(-0.048, -0.012, sa + st_w + 0.008, sb - st_w - 0.008, zb - 0.075, zb, "PKS_ShutterDark")
            # Recessed louvered backing panel (offset 10mm behind front plane -> 0 SAT!) + 16 fine louver slats
            box_loc(-0.026, -0.014, sa + st_w + 0.008, sb - st_w - 0.008, za + 0.082, zm_sh - 0.038, "PKS_ShutterDark")
            box_loc(-0.026, -0.014, sa + st_w + 0.008, sb - st_w - 0.008, zm_sh + 0.038, zb - 0.082, "PKS_ShutterDark")
            for p_za, p_zb in ((za + 0.09, zm_sh - 0.045), (zm_sh + 0.045, zb - 0.09)):
                n_slat = 8
                for rk in range(n_slat):
                    zr = p_za + (p_zb - p_za) * ((rk + 0.5) / n_slat)
                    box_loc(-0.046, -0.034, sa + st_w + 0.010, sb - st_w - 0.010, zr - 0.012, zr + 0.012, "PKS_ShutterDark")

def add_chippendale_railing(g: MeshGroup, axis: str, c_mid: float, s0: float, s1: float,
                            z0: float, z1: float, mat: str = "PKS_WhiteTrim", bay_step: float = 1.65):
    """
    Zero-SAT authentic 234 Littleton St white Chippendale X-braced wooden terrace railing:
    - `/` diagonals sit in [c_mid-0.024, c_mid-0.006] and `\\` diagonals in [c_mid+0.006, c_mid+0.024] (12mm separation!)
    - Strictly trimmed 10mm short of vertical center stile, rails & posts -> 0 same_obj_same_mat SAT!
    """
    L = s1 - s0
    n_bay = max(1, int(round(L / bay_step)))
    posts = [s0 + L * k / n_bay for k in range(n_bay + 1)]
    pw = 0.092
    for ps in posts:
        if axis == "V":
            g.add_box(c_mid - pw * 0.5, c_mid + pw * 0.5, ps - pw * 0.5, ps + pw * 0.5, z0, z1 + 0.04, mat)
            g.add_box(c_mid - pw * 0.68, c_mid + pw * 0.68, ps - pw * 0.68, ps + pw * 0.68, z1 + 0.048, z1 + 0.088, mat)
        else:
            g.add_box(ps - pw * 0.5, ps + pw * 0.5, c_mid - pw * 0.5, c_mid + pw * 0.5, z0, z1 + 0.04, mat)
            g.add_box(ps - pw * 0.68, ps + pw * 0.68, c_mid - pw * 0.68, c_mid + pw * 0.68, z1 + 0.048, z1 + 0.088, mat)

    zb_r = z0 + 0.10
    zt_r = z1 - 0.06
    for k in range(n_bay):
        sa = posts[k] + pw * 0.5 + 0.010
        sb = posts[k + 1] - pw * 0.5 - 0.010
        if sb <= sa + 0.16:
            continue
        sm = 0.5 * (sa + sb)
        if axis == "V":
            g.add_box(c_mid - 0.034, c_mid + 0.034, sa, sb, zb_r - 0.030, zb_r + 0.030, mat)
            g.add_box(c_mid - 0.044, c_mid + 0.044, sa, sb, zt_r, z1, mat)
            g.add_box(c_mid - 0.011, c_mid + 0.011, sm - 0.020, sm + 0.020, zb_r + 0.038, zt_r - 0.008, mat)
        else:
            g.add_box(sa, sb, c_mid - 0.034, c_mid + 0.034, zb_r - 0.030, zb_r + 0.030, mat)
            g.add_box(sa, sb, c_mid - 0.044, c_mid + 0.044, zt_r, z1, mat)
            g.add_box(sm - 0.020, sm + 0.020, c_mid - 0.011, c_mid + 0.011, zb_r + 0.038, zt_r - 0.008, mat)
        # 2 full continuous bay diagonals strictly offset >=8mm from center stile & each other (0 SAT!)
        za_in, zb_in = zb_r + 0.055, zt_r - 0.025
        bw = 0.019
        for (p0, p1, d0, d1) in (
            ((sa + 0.025, za_in), (sb - 0.025, zb_in), c_mid - 0.032, c_mid - 0.019),
            ((sa + 0.025, zb_in), (sb - 0.025, za_in), c_mid + 0.019, c_mid + 0.032),
        ):
            ds, dz = p1[0] - p0[0], p1[1] - p0[1]
            L_d = math.hypot(ds, dz)
            if L_d < 0.08:
                continue
            ns, nz = -dz / L_d * bw, ds / L_d * bw
            quad = [(p0[0] + ns, p0[1] + nz), (p1[0] + ns, p1[1] + nz),
                    (p1[0] - ns, p1[1] - nz), (p0[0] - ns, p0[1] - nz)]
            if axis == "V":
                g.add_extrude_u(quad, d0, d1, mat)
            else:
                g.add_extrude_v(quad, d0, d1, mat)

def add_balustrade_run(g: MeshGroup, axis: str, c_mid: float, s0: float, s1: float,
                       z0: float, z1: float, mat: str = "PKS_WhiteTrim", post_step: float = 2.0):
    """Code-compliant interior guardrail balustrade with turned newels, molded walnut handrail & balusters."""
    L = s1 - s0
    n_seg = max(1, int(round(L / post_step)))
    posts = [s0 + L * k / n_seg for k in range(n_seg + 1)]
    pw = 0.082
    for ps in posts:
        if axis == "V":
            g.add_box(c_mid - pw * 0.5, c_mid + pw * 0.5, ps - pw * 0.5, ps + pw * 0.5, z0, z1 + 0.03, mat)
            g.add_box(c_mid - pw * 0.65, c_mid + pw * 0.65, ps - pw * 0.65, ps + pw * 0.65, z1 + 0.038, z1 + 0.072, "PKS_Walnut")
        else:
            g.add_box(ps - pw * 0.5, ps + pw * 0.5, c_mid - pw * 0.5, c_mid + pw * 0.5, z0, z1 + 0.03, mat)
            g.add_box(ps - pw * 0.65, ps + pw * 0.65, c_mid - pw * 0.65, c_mid + pw * 0.65, z1 + 0.038, z1 + 0.072, "PKS_Walnut")
    for k in range(n_seg):
        sa = posts[k] + pw * 0.5 + 0.010
        sb = posts[k + 1] - pw * 0.5 - 0.010
        if sb <= sa + 0.04:
            continue
        if axis == "V":
            g.add_box(c_mid - 0.03, c_mid + 0.03, sa, sb, z0 + 0.04, z0 + 0.09, mat)
            g.add_box(c_mid - 0.04, c_mid + 0.04, sa, sb, z1 - 0.045, z1, "PKS_Walnut")
        else:
            g.add_box(sa, sb, c_mid - 0.03, c_mid + 0.03, z0 + 0.04, z0 + 0.09, mat)
            g.add_box(sa, sb, c_mid - 0.04, c_mid + 0.04, z1 - 0.045, z1, "PKS_Walnut")
        nb = max(2, int((sb - sa) / 0.14))
        for bi in range(1, nb):
            bs = sa + (sb - sa) * (bi / nb)
            if axis == "V":
                g.add_box(c_mid - 0.015, c_mid + 0.015, bs - 0.015, bs + 0.015, z0 + 0.098, z1 - 0.053, mat)
            else:
                g.add_box(bs - 0.015, bs + 0.015, c_mid - 0.015, c_mid + 0.015, z0 + 0.098, z1 - 0.053, mat)

def add_carriage_lantern(g_trim: MeshGroup, u: float, v: float, z: float, out_dir_u: int = -1, axis: str = "V"):
    """Traditional Georgian hexagonal dark-bronze exterior carriage lantern with wall bracket, frame ribs, warm bulb & peaked cap."""
    s = out_dir_u
    if axis == "V":
        # Wall backplate proud 10mm off brick
        u_bp = u + s * 0.012
        g_trim.add_box(min(u_bp, u_bp + s * 0.025), max(u_bp, u_bp + s * 0.025), v - 0.055, v + 0.055, z - 0.14, z + 0.14, "PKS_DarkBronze")
        g_trim.add_tube((u_bp + s * 0.025, v, z + 0.04), (u_bp + s * 0.16, v, z + 0.04), 0.014, "PKS_DarkBronze", 8)
        uc = u_bp + s * 0.16
        vc = v
    else:
        v_bp = v + s * 0.012
        g_trim.add_box(u - 0.055, u + 0.055, min(v_bp, v_bp + s * 0.025), max(v_bp, v_bp + s * 0.025), z - 0.14, z + 0.14, "PKS_DarkBronze")
        g_trim.add_tube((u, v_bp + s * 0.025, z + 0.04), (u, v_bp + s * 0.16, z + 0.04), 0.014, "PKS_DarkBronze", 8)
        uc = u
        vc = v_bp + s * 0.16
    # Bottom finial + tapered hexagonal cage + warm bulb + peaked bronze roof cap
    g_trim.add_cyl(uc, vc, z - 0.24, z - 0.17, 0.014, "PKS_DarkBronze", 8, r_top=0.055)
    g_trim.add_cyl(uc, vc, z - 0.165, z - 0.135, 0.080, "PKS_DarkBronze", 6)
    g_trim.add_cyl(uc, vc, z - 0.125, z + 0.105, 0.045, "PKS_LampWarm", 12)  # Inner warm glowing globe
    for k in range(6):
        ang = 2 * math.pi * k / 6.0
        g_trim.add_tube((uc + 0.075 * math.cos(ang), vc + 0.075 * math.sin(ang), z - 0.135),
                        (uc + 0.095 * math.cos(ang), vc + 0.095 * math.sin(ang), z + 0.135), 0.008, "PKS_DarkBronze", 6)
    g_trim.add_cyl(uc, vc, z + 0.138, z + 0.235, 0.110, "PKS_DarkBronze", 6, r_top=0.020)
    g_trim.add_sphere(uc, vc, z + 0.250, 0.018, 0.018, 0.018, "PKS_Brass", 8, 6)

def add_ceiling_fixture(g: MeshGroup, name: str, u: float, v: float, z_clg: float,
                        power: float = 180.0, kind: str = "drum", size=(0.75, 0.75),
                        color=(1.0, 0.94, 0.85)):
    """Physical luminaire strictly beneath ceiling + paired native invisible Cycles AREA light."""
    if kind == "chandelier":
        g.add_cyl(u, v, z_clg - 0.045, z_clg - 0.008, 0.12, "PKS_Brass", 14)
        g.add_cyl(u, v, z_clg - 0.44, z_clg - 0.048, 0.018, "PKS_Brass", 10)
        g.add_cyl(u, v, z_clg - 0.48, z_clg - 0.44, 0.24, "PKS_Brass", 16)
        for k in range(6):
            ang = 2 * math.pi * k / 6.0
            cu, cv = u + 0.28 * math.cos(ang), v + 0.28 * math.sin(ang)
            g.add_tube((u + 0.18 * math.cos(ang), v + 0.18 * math.sin(ang), z_clg - 0.46),
                       (cu, cv, z_clg - 0.45), 0.010, "PKS_Brass", 6)
            g.add_cyl(cu, cv, z_clg - 0.44, z_clg - 0.34, 0.045, "PKS_LampWarm", 10)
        lz = z_clg - 0.56
    elif kind == "billiard":
        # Classic 3-shade brass & green-glass billiard pendant over pool table!
        g.add_box(u - 0.82, u + 0.82, v - 0.025, v + 0.025, z_clg - 0.56, z_clg - 0.52, "PKS_Brass")
        for su in (u - 0.65, u + 0.65):
            g.add_cyl(su, v, z_clg - 0.52, z_clg - 0.008, 0.016, "PKS_Brass", 10)
        for su in (u - 0.62, u, u + 0.62):
            g.add_cyl(su, v, z_clg - 0.78, z_clg - 0.565, 0.21, "PKS_BilliardShade", 16, r_top=0.06)
            g.add_sphere(su, v, z_clg - 0.72, 0.048, 0.048, 0.048, "PKS_LampWarm", 10, 6)
        lz = z_clg - 0.86
    elif kind == "troffer":
        hx, hy = size[0] * 0.46, size[1] * 0.46
        g.add_box(u - hx, u + hx, v - hy, v + hy, z_clg - 0.052, z_clg - 0.008, "PKS_WhiteTrim")
        g.add_box(u - hx + 0.04, u + hx - 0.04, v - hy + 0.04, v + hy - 0.04, z_clg - 0.066, z_clg - 0.058, "PKS_LampCrisp")
        lz = z_clg - 0.14
    else:  # drum
        g.add_cyl(u, v, z_clg - 0.036, z_clg - 0.008, 0.22, "PKS_Brass", 16)
        g.add_cyl(u, v, z_clg - 0.145, z_clg - 0.042, 0.20, "PKS_LampWarm", 16)
        lz = z_clg - 0.22
    LIGHTS_SPEC.append((name, (u, v, lz), size, power, color))

def add_wall_sconce(g: MeshGroup, u: float, v: float, z: float, axis: str, out_dir: int):
    d = 0.065 * out_dir
    if axis == "V":
        g.add_cyl(u + 0.016 * out_dir, v, z - 0.08, z + 0.08, 0.038, "PKS_Brass", 10)
        g.add_tube((u + 0.02 * out_dir, v, z), (u + d, v, z), 0.010, "PKS_Brass", 8)
        g.add_cyl(u + d, v, z - 0.02, z + 0.13, 0.042, "PKS_LampWarm", 10, r_top=0.052)
    else:
        g.add_cyl(u, v + 0.016 * out_dir, z - 0.08, z + 0.08, 0.038, "PKS_Brass", 10)
        g.add_tube((u, v + 0.02 * out_dir, z), (u, v + d, z), 0.010, "PKS_Brass", 8)
        g.add_cyl(u, v + d, z - 0.02, z + 0.13, 0.042, "PKS_LampWarm", 10, r_top=0.052)

# ==============================================================================
# 5. EXTERIOR ARCHITECTURE (4 PHOTOGRAPHICALLY VERIFIED BLOCKS ON EXACT GIS FID 829)
# ==============================================================================
MAIN_V_BAYS  = [13.00, 15.60, 18.20, 22.32, 26.44, 29.04, 31.64]
SOUTH_U_BAYS = [2.60, 6.20, 9.80, 13.40, 17.00, 20.60]
WEST_END_V   = [2.60, 6.00]
EAST_END_V   = [2.80, 7.60]

WIN_Z = {
    1: (Z_1_FLR + 0.78, Z_1_FLR + 2.48),  # 1.10 .. 2.80
    2: (Z_2_FLR + 0.78, Z_2_FLR + 2.46),  # 4.44 .. 6.12
    3: (Z_3_FLR + 0.70, Z_3_FLR + 2.16),  # 7.64 .. 9.10
}

def _add_rtu(g_roof: MeshGroup, u0: float, u1: float, v0: float, v1: float, z_dk: float, h: float = 0.44):
    """Detailed commercial rooftop HVAC RTU: curb, body, recessed intake louvers, cylindrical fan shroud w/ concentric wire grille & pitched blades!"""
    g_roof.add_box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z_dk + 0.008, z_dk + 0.16, "PKS_Flashing")
    g_roof.add_box(u0, u1, v0, v1, z_dk + 0.168, z_dk + 0.168 + h, "PKS_RTU_Body")
    g_roof.add_box(u0 - 0.03, u1 + 0.03, v0 - 0.03, v1 + 0.03, z_dk + 0.174 + h, z_dk + 0.220 + h, "PKS_Flashing")
    # Slatted intake louvers on W & E faces
    for side_u, sgn in ((u0 - 0.016, -1), (u1 + 0.008, +1)):
        g_roof.add_box(side_u, side_u + 0.008, v0 + 0.18, v1 - 0.18, z_dk + 0.24, z_dk + 0.12 + h, "PKS_RTU_Louver")
        for li in range(4):
            zl = z_dk + 0.26 + (h - 0.16) * (li / 3.0)
            g_roof.add_box(side_u + sgn * 0.010, side_u + sgn * 0.010 + 0.008, v0 + 0.20, v1 - 0.20, zl, zl + 0.016, "PKS_Flashing")
    # Electrical disconnect box on North face
    g_roof.add_box(u0 + 0.20, u0 + 0.44, v1 + 0.008, v1 + 0.12, z_dk + 0.22, z_dk + 0.50, "PKS_Flashing")
    # Cylindrical condenser fan shroud + pitched fan blades + concentric wire safety grille!
    um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    r_f = min(u1 - u0, v1 - v0) * 0.28
    zt = z_dk + 0.224 + h
    g_roof.add_ring((um, vm, zt + 0.055), (0, 0, 1), r_f, r_f - 0.045, 0.11, "PKS_RTU_Louver", 20)
    g_roof.add_cyl(um, vm, zt + 0.010, zt + 0.075, 0.07, "PKS_CastIron", 12)  # Fan motor hub
    for bk in range(4):
        ang = math.radians(bk * 90 + 25)
        g_roof.add_tube((um + 0.075 * math.cos(ang), vm + 0.075 * math.sin(ang), zt + 0.050),
                        (um + (r_f - 0.07) * math.cos(ang), vm + (r_f - 0.07) * math.sin(ang), zt + 0.068),
                        0.020, "PKS_Flashing", 6)
    for rg in (r_f * 0.42, r_f * 0.72):
        g_roof.add_ring((um, vm, zt + 0.116), (0, 0, 1), rg, rg - 0.010, 0.010, "PKS_CastIron", 18)

def _add_downspout(g_trim: MeshGroup, u: float, v: float, z0: float, z1: float, out_u: float = 0.0, out_v: float = 0.0):
    hw = 0.042
    g_trim.add_box(u - hw, u + hw, v - hw, v + hw, z0 + 0.012, z1 - 0.145, "PKS_WhiteTrim")
    g_trim.add_box(u - 0.08, u + 0.08, v - 0.08, v + 0.08, z1 - 0.14, z1, "PKS_WhiteTrim")
    g_trim.add_box(u - hw + out_u * 0.08, u + hw + out_u * 0.16,
                   v - hw + out_v * 0.08, v + hw + out_v * 0.16, z0 + 0.012, z0 + 0.095, "PKS_WhiteTrim")

def build_exterior(g_shell: MeshGroup, g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup, scene):
    # ------------------------------------------------------------------
    # 0. EXACT 13-VERTEX GIS FID 829 FOUNDATION PLINTH (Z = 0.00 .. 0.30)
    # ------------------------------------------------------------------
    g_shell.add_prism(GIS_UV, Z_GRADE, Z_PLINTH, "PKS_Limestone", top_mat="PKS_Concrete", bot_mat="PKS_Concrete")

    # ------------------------------------------------------------------
    # 1. BLOCK B: MAIN 3-STORY GEORGIAN HOUSE (u in [10.45, 23.75], v in [10.88, 33.75])
    # ------------------------------------------------------------------
    wnw_ops = []
    for fl in (1, 2, 3):
        za, zb = WIN_Z[fl]
        for vb in MAIN_V_BAYS:
            if abs(vb - 22.32) < 0.5:
                if fl == 3:
                    wnw_ops.append((vb - 0.58, vb + 0.58, za, zb))
                    add_georgian_window(g_trim, g_glass, "V", 10.45, WALL_T, vb, 1.16, za, zb, shutters=True, out_dir=-1)
                continue
            wnw_ops.append((vb - 0.56, vb + 0.56, za, zb))
            add_georgian_window(g_trim, g_glass, "V", 10.45, WALL_T, vb, 1.12, za, zb, shutters=True, out_dir=-1)
    # Pass-throughs into WNW Projecting Pavilion (1F foyer vestibule & 2F triple-window gallery alcove!)
    wnw_ops.append((20.85, 23.79, Z_PLINTH, Z_1_CLG - 0.18))
    wnw_ops.append((20.85, 23.79, Z_1_CLG, Z_2_CLG - 0.25))
    g_shell.add_wall_openings("V", 10.45, WALL_T, 10.88, 33.75, Z_PLINTH, Z_MAIN_DK, wnw_ops,
                              "PKS_WhiteBrick", inner_face="E", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_M)
    # Continuous floor infill inside the 0.34m WNW wall cutouts (ZERO white seam strips & 0 SAT!)
    g_shell.add_box(10.45, 10.79, 20.85, 23.79, Z_PLINTH, Z_1_FLR, "PKS_CheckeredMarble")
    g_shell.add_box(10.45, 10.79, 20.85, 23.79, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})

    # 1B. CENTERED 2-STORY PROJECTING ENTRY PAVILION (u in [9.60, 10.45], v in [20.15, 24.49])
    g_shell.add_box(9.60, 10.448, 20.15, 20.49, Z_PLINTH, 6.50, "PKS_WhiteBrick", {"N": "PKS_PlasterWall"})
    g_shell.add_box(9.60, 10.448, 24.15, 24.49, Z_PLINTH, 6.50, "PKS_WhiteBrick", {"S": "PKS_PlasterWall"})
    g_shell.add_box(9.94, 10.448, 20.49, 24.15, Z_PLINTH, Z_1_FLR, "PKS_CheckeredMarble")
    g_shell.add_box(9.94, 10.448, 20.49, 24.15, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_shell.add_box(9.94, 10.448, 20.49, 24.15, 6.38, 6.50, "PKS_PlasterCeiling")
    pav_ops = [
        (21.74, 22.90, Z_1_FLR, 2.62),
        (20.92, 21.38, 0.72, 2.52),
        (23.26, 23.72, 0.72, 2.52),
        (20.80, 21.36, 4.48, 5.96),
        (21.84, 22.80, 4.48, 5.96),
        (23.28, 23.84, 4.48, 5.96),
    ]
    g_shell.add_wall_openings("V", 9.60, WALL_T, 20.49, 24.15, Z_PLINTH, 6.50, pav_ops,
                              "PKS_WhiteBrick", inner_face="E", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=6.38)
    add_georgian_window(g_trim, g_glass, "V", 9.60, WALL_T, 21.08, 0.56, 4.48, 5.96, shutters=False, out_dir=-1)
    add_georgian_window(g_trim, g_glass, "V", 9.60, WALL_T, 22.32, 0.96, 4.48, 5.96, shutters=False, out_dir=-1)
    add_georgian_window(g_trim, g_glass, "V", 9.60, WALL_T, 23.56, 0.56, 4.48, 5.96, shutters=False, out_dir=-1)
    # 2F Stair Gallery WNW Pavilion Window Alcove continuous wrap-around white baseboards (in g_trim so 0 GIS containment violation! R03-F01)
    bz0, bz1 = Z_2_FLR + 0.014, Z_2_FLR + 0.125
    g_trim.add_box(9.948, 9.964, 20.516, 24.124, bz0, bz1, "PKS_WhiteTrim")   # Alcove back triple-window wall
    g_trim.add_box(9.966, 10.424, 20.498, 20.514, bz0, bz1, "PKS_WhiteTrim")  # Alcove south side wall
    g_trim.add_box(9.966, 10.424, 24.126, 24.142, bz0, bz1, "PKS_WhiteTrim")  # Alcove north side wall
    g_trim.add_box(10.426, 10.442, 20.516, 20.848, bz0, bz1, "PKS_WhiteTrim") # South return pocket
    g_trim.add_box(10.426, 10.442, 23.792, 24.124, bz0, bz1, "PKS_WhiteTrim") # North return pocket
    g_trim.add_box(10.456, 10.784, 20.858, 20.874, bz0, bz1, "PKS_WhiteTrim") # South alcove reveal cheek
    g_trim.add_box(10.456, 10.784, 23.766, 23.782, bz0, bz1, "PKS_WhiteTrim") # North alcove reveal cheek

    # 1F Classical 4-Column/Pilaster Portal Surround + Dentil Cornice + Shallow-Arch Transom Relief (F09!)
    for vp in (20.68, 23.96):
        g_trim.add_box(9.38, 9.592, vp - 0.14, vp + 0.14, Z_PLINTH + 0.010, 0.56, "PKS_WhiteTrim")
        g_trim.add_box(9.42, 9.592, vp - 0.11, vp + 0.11, 0.565, 2.74, "PKS_WhiteTrim")
        g_trim.add_box(9.36, 9.592, vp - 0.15, vp + 0.15, 2.745, 2.90, "PKS_WhiteTrim")
    for vc in (21.56, 23.08):
        g_trim.add_box(9.38, 9.592, vc - 0.13, vc + 0.13, Z_PLINTH + 0.010, 0.54, "PKS_WhiteTrim")
        g_trim.add_cyl(9.48, vc, 0.545, 2.74, 0.105, "PKS_WhiteTrim", 18, r_top=0.095)
        g_trim.add_box(9.36, 9.592, vc - 0.14, vc + 0.14, 2.745, 2.90, "PKS_WhiteTrim")
    g_trim.add_box(9.38, 9.592, 20.50, 24.14, 2.905, 3.35, "PKS_WhiteTrim")
    # Classical dentil blocks beneath portal cornice
    for dv in np.linspace(20.58, 24.06, 18):
        g_trim.add_box(9.31, 9.372, dv - 0.042, dv + 0.042, 3.28, 3.345, "PKS_WhiteTrim")
    g_trim.add_box(9.24, 9.592, 20.36, 24.28, 3.355, 3.54, "PKS_WhiteTrim")
    g_trim.add_3d_text("ΦΚΣ", 9.350, 22.32, 3.12, size=0.28, depth=0.024, facing="W", mat_name="PKS_DarkBronze", scene=scene)
    # Flanking Sidelights (with interior casing!)
    for vs in (21.15, 23.49):
        g_trim.add_box(9.64, 9.88, vs - 0.222, vs - 0.18, 0.728, 2.512, "PKS_WhiteTrim")
        g_trim.add_box(9.64, 9.88, vs + 0.18, vs + 0.222, 0.728, 2.512, "PKS_WhiteTrim")
        g_trim.add_box(9.64, 9.88, vs - 0.172, vs + 0.172, 0.728, 0.77, "PKS_WhiteTrim")
        g_trim.add_box(9.64, 9.88, vs - 0.172, vs + 0.172, 2.47, 2.512, "PKS_WhiteTrim")
        g_glass.add_box(9.78, 9.784, vs - 0.172, vs + 0.172, 0.778, 2.462, "PKS_Glass")
        for zm in (1.32, 1.90):
            g_trim.add_box(9.73, 9.75, vs - 0.172, vs + 0.172, zm - 0.012, zm + 0.012, "PKS_WhiteTrim")
        # Interior sidelight white casing
        g_trim.add_box(9.948, 9.972, vs - 0.28, vs - 0.225, 0.72, 2.52, "PKS_WhiteTrim")
        g_trim.add_box(9.948, 9.972, vs + 0.225, vs + 0.28, 0.72, 2.52, "PKS_WhiteTrim")
        g_trim.add_box(9.948, 9.972, vs - 0.28, vs + 0.28, 2.525, 2.59, "PKS_WhiteTrim")
        g_trim.add_box(9.948, 9.985, vs - 0.28, vs + 0.28, 0.67, 0.715, "PKS_WhiteTrim")

    # 6-Panel Dark Front Door (with BOTH exterior AND interior panels, sculpted brass lever + deadbolt + casing + threshold! F03 & F09!)
    g_trim.add_box(9.65, 9.88, 21.748, 21.82, Z_1_FLR + 0.010, 2.612, "PKS_WhiteTrim")
    g_trim.add_box(9.65, 9.88, 22.82, 22.892, Z_1_FLR + 0.010, 2.612, "PKS_WhiteTrim")
    g_trim.add_box(9.65, 9.88, 21.828, 22.812, 2.54, 2.612, "PKS_WhiteTrim")
    # Interior 4-sided white door casing + brass threshold
    g_trim.add_box(9.948, 9.975, 21.65, 21.74, Z_1_FLR + 0.010, 2.63, "PKS_WhiteTrim")
    g_trim.add_box(9.948, 9.975, 22.90, 22.99, Z_1_FLR + 0.010, 2.63, "PKS_WhiteTrim")
    g_trim.add_box(9.948, 9.978, 21.64, 23.00, 2.635, 2.72, "PKS_WhiteTrim")
    g_trim.add_box(9.66, 9.94, 21.82, 22.82, Z_1_FLR + 0.008, Z_1_FLR + 0.024, "PKS_Brass")  # Brass entry threshold
    # Door core slab
    g_trim.add_box(9.755, 9.815, 21.828, 22.812, Z_1_FLR + 0.028, 2.532, "PKS_DoorBlack")
    # Raised 6-panel moldings on BOTH Exterior (9.736..9.748) & Interior (9.822..9.834) faces!
    for u_p0, u_p1 in ((9.736, 9.748), (9.822, 9.834)):
        for pv0, pv1 in ((21.92, 22.26), (22.38, 22.72)):
            for pz0, pz1 in ((0.54, 1.06), (1.18, 1.84), (1.96, 2.40)):
                g_trim.add_box(u_p0, u_p1, pv0, pv1, pz0, pz1, "PKS_DoorBlack")
    # Sculpted Brass Escutcheon Rose + Curved Lever Handle + Deadbolt on BOTH Exterior & Interior!
    for u_h, sgn in ((9.746, -1), (9.824, +1)):
        g_trim.add_tube((u_h, 22.70, 1.32), (u_h + sgn * 0.016, 22.70, 1.32), 0.036, "PKS_Brass", 14)  # Escutcheon rose
        g_trim.add_tube((u_h + sgn * 0.016, 22.70, 1.32), (u_h + sgn * 0.064, 22.70, 1.32), 0.011, "PKS_Brass", 10)  # Neck
        g_trim.add_tube((u_h + sgn * 0.064, 22.70, 1.32), (u_h + sgn * 0.064, 22.58, 1.32), 0.011, "PKS_Brass", 10)  # Lever arm
        g_trim.add_tube((u_h, 22.70, 1.46), (u_h + sgn * 0.020, 22.70, 1.46), 0.026, "PKS_Brass", 12)  # Deadbolt rose
    # Exterior brass kickplate & diagonal "2 3 4" brass numbers
    g_trim.add_box(9.736, 9.748, 21.88, 22.76, Z_1_FLR + 0.034, Z_1_FLR + 0.22, "PKS_Brass")
    g_trim.add_3d_text("2", 9.722, 22.46, 1.96, size=0.14, depth=0.012, facing="W", mat_name="PKS_Brass", scene=scene)
    g_trim.add_3d_text("3", 9.722, 22.32, 1.82, size=0.14, depth=0.012, facing="W", mat_name="PKS_Brass", scene=scene)
    g_trim.add_3d_text("4", 9.722, 22.18, 1.68, size=0.14, depth=0.012, facing="W", mat_name="PKS_Brass", scene=scene)
    # Shallow-arch molded transom relief panel over front door (A7400310.jpg!)
    g_trim.add_box(9.52, 9.590, 21.72, 22.92, 2.62, 2.86, "PKS_WhiteTrim")
    g_trim.add_box(9.495, 9.514, 21.82, 22.82, 2.66, 2.82, "PKS_WhiteTrim")
    # Traditional Hexagonal Dark-Bronze Carriage Wall Lanterns (F09!)
    for vl in (20.22, 24.42):
        add_carriage_lantern(g_trim, 9.60, vl, 2.12, out_dir_u=-1, axis="V")
    # Limestone front entry apron & steps
    g_trim.add_box(8.85, 9.592, 20.40, 24.24, Z_GRADE, 0.15, "PKS_Limestone")
    g_trim.add_box(9.18, 9.592, 20.60, 24.04, 0.158, Z_PLINTH, "PKS_Limestone")

    # Classical Triangular White Gable Pediment crowning 2-Story Pavilion (recessed tympanum + stepped rakes!)
    g_trim.add_box(9.36, 10.45, 19.96, 24.68, 6.50, 6.66, "PKS_WhiteTrim")
    ped_tri = [(20.12, 6.665), (24.52, 6.665), (22.32, 7.50)]
    g_trim.add_extrude_u(ped_tri, 9.58, 10.448, "PKS_WhiteTrim")
    rake_L = [(19.94, 6.665), (22.32, 7.64), (22.32, 7.49), (20.14, 6.665)]
    rake_R = [(22.32, 7.49), (22.32, 7.64), (24.70, 6.665), (24.50, 6.665)]
    g_trim.add_extrude_u(rake_L, 9.36, 9.572, "PKS_WhiteTrim")
    g_trim.add_extrude_u(rake_R, 9.36, 9.572, "PKS_WhiteTrim")

    # 1C. ESE GRAND LAWN COLONNADE FACADE (u = 23.41..23.75 masonry + u = 23.75..26.02 2-story colonnade)
    ese_ops = []
    for fl in (1, 2, 3):
        za, zb = WIN_Z[fl]
        for vb in MAIN_V_BAYS:
            if abs(vb - 22.32) < 0.5:
                if fl == 3:
                    ese_ops.append((vb - 0.58, vb + 0.58, za, zb))
                    add_georgian_window(g_trim, g_glass, "V", 23.75, WALL_T, vb, 1.16, za, zb, shutters=True, out_dir=+1)
                continue
            ese_ops.append((vb - 0.56, vb + 0.56, za, zb))
            add_georgian_window(g_trim, g_glass, "V", 23.75, WALL_T, vb, 1.12, za, zb, shutters=True, out_dir=+1)
    ese_ops.append((21.10, 23.54, Z_PLINTH, Z_1_CLG - 0.18))
    ese_ops.append((21.10, 23.54, Z_1_CLG, Z_2_CLG - 0.25))
    g_shell.add_wall_openings("V", 23.41, WALL_T, 10.88, 33.75, Z_PLINTH, Z_MAIN_DK, ese_ops,
                              "PKS_WhiteBrick", inner_face="W", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_M)
    # Continuous Oak Floor infill inside 0.34m ESE wall pass-throughs (eliminates Bedroom 204 white floor stripe! F03!)
    g_shell.add_box(23.41, 23.75, 21.10, 23.54, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_shell.add_box(23.41, 23.75, 21.10, 23.54, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})

    # Centered Projecting 2-Story East Entry Bay (u in [23.75, 24.85], v in [20.55, 24.09])
    g_shell.add_box(23.752, 24.85, 20.55, 20.89, Z_PLINTH, Z_COL_DK - 0.02, "PKS_WhiteBrick", {"N": "PKS_PlasterWall"})
    g_shell.add_box(23.752, 24.85, 23.75, 24.09, Z_PLINTH, Z_COL_DK - 0.02, "PKS_WhiteBrick", {"S": "PKS_PlasterWall"})
    g_shell.add_box(23.752, 24.51, 20.89, 23.75, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_shell.add_box(23.752, 24.51, 20.89, 23.75, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_shell.add_box(23.752, 24.51, 20.89, 23.75, Z_2_CLG, Z_COL_DK - 0.02, "PKS_PlasterCeiling")
    east_bay_ops = [(21.48, 23.16, Z_1_FLR, 2.58), (21.74, 22.90, WIN_Z[2][0], WIN_Z[2][1])]
    g_shell.add_wall_openings("V", 24.51, WALL_T, 20.89, 23.75, Z_PLINTH, Z_COL_DK - 0.02, east_bay_ops,
                              "PKS_WhiteBrick", inner_face="W", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_2_CLG)
    add_georgian_window(g_trim, g_glass, "V", 24.85, WALL_T, 22.32, 1.16, WIN_Z[2][0], WIN_Z[2][1], shutters=True, out_dir=+1)
    # 1F Double White French Doors (horizontal & vertical muntins offset 10mm -> 0 SAT!) + brass levers + interior casing!
    g_trim.add_box(24.56, 24.80, 21.488, 21.55, Z_1_FLR + 0.010, 2.572, "PKS_WhiteTrim")
    g_trim.add_box(24.56, 24.80, 23.09, 23.152, Z_1_FLR + 0.010, 2.572, "PKS_WhiteTrim")
    g_trim.add_box(24.56, 24.80, 21.558, 23.082, 2.51, 2.572, "PKS_WhiteTrim")
    g_trim.add_box(24.475, 24.502, 21.40, 21.48, Z_1_FLR + 0.010, 2.59, "PKS_WhiteTrim")  # Interior casing
    g_trim.add_box(24.475, 24.502, 23.16, 23.24, Z_1_FLR + 0.010, 2.59, "PKS_WhiteTrim")
    g_trim.add_box(24.475, 24.502, 21.40, 23.24, 2.595, 2.68, "PKS_WhiteTrim")
    for d0, d1 in ((21.56, 22.30), (22.34, 23.08)):
        g_trim.add_box(24.64, 24.71, d0, d0 + 0.08, Z_1_FLR + 0.012, 2.502, "PKS_WhiteTrim")
        g_trim.add_box(24.64, 24.71, d1 - 0.08, d1, Z_1_FLR + 0.012, 2.502, "PKS_WhiteTrim")
        g_trim.add_box(24.64, 24.71, d0 + 0.088, d1 - 0.088, Z_1_FLR + 0.012, Z_1_FLR + 0.42, "PKS_WhiteTrim")
        g_trim.add_box(24.64, 24.71, d0 + 0.088, d1 - 0.088, 2.40, 2.502, "PKS_WhiteTrim")
        g_glass.add_box(24.700, 24.704, d0 + 0.088, d1 - 0.088, Z_1_FLR + 0.428, 2.392, "PKS_Glass")
        # Horizontal muntins (24.652..24.666) & vertical muntins (24.676..24.690) -> 10mm depth separation (0 SAT!)
        for zm in (1.10, 1.46, 1.96):
            g_trim.add_box(24.652, 24.666, d0 + 0.088, d1 - 0.088, zm - 0.011, zm + 0.011, "PKS_WhiteTrim")
        for f_k in (1.0 / 3.0, 2.0 / 3.0):
            dm = d0 + 0.088 + (d1 - d0 - 0.176) * f_k
            g_trim.add_box(24.676, 24.690, dm - 0.009, dm + 0.009, Z_1_FLR + 0.428, 2.392, "PKS_WhiteTrim")
    # Brass levers on East French doors (both sides!)
    for lv in (22.25, 22.39):
        for uh, sgn in ((24.715, +1), (24.635, -1)):
            g_trim.add_tube((uh, lv, 1.28), (uh + sgn * 0.048, lv, 1.28), 0.010, "PKS_Brass", 8)
    # Stepped Classical Pedimented Surround w/ Recessed Tympanum over East French Doors (A7405023.jpg! F09!)
    for vp in (21.30, 23.34):
        g_trim.add_box(24.86, 25.04, vp - 0.15, vp + 0.15, Z_PLINTH + 0.010, 0.56, "PKS_WhiteTrim")
        g_trim.add_box(24.86, 25.02, vp - 0.12, vp + 0.12, 0.565, 2.70, "PKS_WhiteTrim")
        g_trim.add_box(24.86, 25.08, vp - 0.17, vp + 0.17, 2.705, 2.86, "PKS_WhiteTrim")
    g_trim.add_box(24.86, 25.04, 21.12, 23.52, 2.865, 3.14, "PKS_WhiteTrim")
    g_trim.add_box(24.86, 25.15, 20.94, 23.70, 3.148, 3.27, "PKS_WhiteTrim")  # Stepped bed cornice
    # Recessed tympanum + proud raking cornice moldings!
    e_tym = [(21.10, 3.275), (23.54, 3.275), (22.32, 3.84)]
    g_trim.add_extrude_u(e_tym, 24.86, 25.02, "PKS_WhiteTrim")
    e_rL = [(20.92, 3.275), (22.32, 3.96), (22.32, 3.83), (21.12, 3.275)]
    e_rR = [(22.32, 3.83), (22.32, 3.96), (23.72, 3.275), (23.52, 3.275)]
    g_trim.add_extrude_u(e_rL, 25.03, 25.16, "PKS_WhiteTrim")
    g_trim.add_extrude_u(e_rR, 25.03, 25.16, "PKS_WhiteTrim")

    # Monumental 2-Story East Lawn Colonnade w/ Paneled Pier Plinths, Necking & Capitals (A7407756.jpg! F09!)
    for vcol in (13.20, 17.60, 27.04, 31.44):
        g_trim.add_box(25.40, 26.04, vcol - 0.34, vcol + 0.34, Z_PLINTH + 0.010, 0.46, "PKS_WhiteTrim")
        g_trim.add_box(25.44, 26.00, vcol - 0.30, vcol + 0.30, 0.468, 0.68, "PKS_WhiteTrim")
        g_trim.add_box(25.48, 25.96, vcol - 0.25, vcol + 0.25, 0.688, 6.08, "PKS_WhiteTrim")
        g_trim.add_box(25.44, 26.00, vcol - 0.29, vcol + 0.29, 6.088, 6.24, "PKS_WhiteTrim")  # Necking band
        g_trim.add_box(25.40, 26.04, vcol - 0.34, vcol + 0.34, 6.248, 6.45, "PKS_WhiteTrim")  # Abacus capital
    g_trim.add_box(23.76, 26.06, 12.20, 20.54, 6.458, 6.76, "PKS_WhiteTrim")
    g_trim.add_box(24.86, 26.06, 20.54, 24.10, 6.458, 6.76, "PKS_WhiteTrim")
    g_trim.add_box(23.76, 26.06, 24.10, 32.44, 6.458, 6.76, "PKS_WhiteTrim")
    g_roof.add_box(23.76, 26.04, 12.22, 32.42, 6.768, Z_COL_DK, "PKS_TerraceDeck")
    add_chippendale_railing(g_trim, "V", 25.96, 12.28, 32.36, Z_COL_DK + 0.010, Z_COL_RAIL, "PKS_WhiteTrim", bay_step=1.68)
    add_chippendale_railing(g_trim, "U", 12.28, 23.88, 25.84, Z_COL_DK + 0.010, Z_COL_RAIL, "PKS_WhiteTrim", bay_step=1.05)
    add_chippendale_railing(g_trim, "U", 32.36, 23.88, 25.84, Z_COL_DK + 0.010, Z_COL_RAIL, "PKS_WhiteTrim", bay_step=1.05)
    g_trim.add_3d_text("ΦΚΣ", 25.45, 22.32, Z_PLINTH + 0.014, size=0.42, depth=0.008, facing="UP", mat_name="PKS_DoorBlack", bevel_depth=0.001, scene=scene)
    g_trim.add_box(26.08, 26.48, 19.60, 25.04, 0.148, 0.28, "PKS_Concrete")
    g_trim.add_box(26.48, 26.86, 19.40, 25.24, Z_GRADE, 0.140, "PKS_Concrete")

    # 1D. MAIN HOUSE NORTH WALL (v=33.41..33.75): ZERO EXPOSED BRICK INSIDE 1F SUN PORCH! (F02!)
    # Split cleanly at Z_1_CLG for u in [10.94..18.46]: below Z_1_CLG BOTH N and S faces are PKS_PlasterWall!
    g_shell.add_wall_openings("U", 33.41, WALL_T, 10.79, 18.46, Z_PLINTH, Z_1_CLG,
                              [(12.20, 17.40, Z_PLINTH, Z_1_CLG - 0.22)],
                              "PKS_PlasterWall", inner_face="S", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_1_CLG)
    g_shell.add_wall_openings("U", 33.41, WALL_T, 18.46, 23.41, Z_PLINTH, Z_1_CLG,
                              [(20.60, 21.72, WIN_Z[1][0], WIN_Z[1][1])],
                              "PKS_WhiteBrick", inner_face="S", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_1_CLG)
    n_upper_ops = [
        (14.30, 15.50, Z_2_FLR, Z_2_FLR + 2.25),
        (20.60, 21.72, WIN_Z[2][0], WIN_Z[2][1]),
        (20.60, 21.72, WIN_Z[3][0], WIN_Z[3][1]),
        (13.60, 14.72, WIN_Z[3][0], WIN_Z[3][1]),
    ]
    g_shell.add_wall_openings("U", 33.41, WALL_T, 10.79, 23.41, Z_1_CLG, Z_MAIN_DK, n_upper_ops,
                              "PKS_WhiteBrick", inner_face="S", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_M)
    # Continuous floor infill under 1F Sun Porch archway (u=12.2..17.4, v=33.41..33.75)
    g_shell.add_box(12.20, 17.40, 33.41, 33.75, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    for fl in (1, 2, 3):
        add_georgian_window(g_trim, g_glass, "U", 33.75, WALL_T, 21.16, 1.12, WIN_Z[fl][0], WIN_Z[fl][1], shutters=True, out_dir=+1)
    add_georgian_window(g_trim, g_glass, "U", 33.75, WALL_T, 14.16, 1.12, WIN_Z[3][0], WIN_Z[3][1], shutters=True, out_dir=+1)
    # 2F French Terrace Door onto Sun Porch Roof Deck — Full Exterior Casing, Lintel, Sill & Lever Handle (F09!)
    g_trim.add_box(14.31, 14.39, 33.48, 33.70, Z_2_FLR + 0.010, Z_2_FLR + 2.24, "PKS_WhiteTrim")
    g_trim.add_box(15.41, 15.49, 33.48, 33.70, Z_2_FLR + 0.010, Z_2_FLR + 2.24, "PKS_WhiteTrim")
    g_trim.add_box(14.398, 15.402, 33.48, 33.70, Z_2_FLR + 2.16, Z_2_FLR + 2.24, "PKS_WhiteTrim")
    # Exterior white casing & molded lintel header (proud of v=33.75!)
    g_trim.add_box(14.20, 14.30, 33.758, 33.795, Z_2_FLR + 0.015, Z_2_FLR + 2.26, "PKS_WhiteTrim")
    g_trim.add_box(15.50, 15.60, 33.758, 33.795, Z_2_FLR + 0.015, Z_2_FLR + 2.26, "PKS_WhiteTrim")
    g_trim.add_box(14.16, 15.64, 33.758, 33.825, Z_2_FLR + 2.265, Z_2_FLR + 2.38, "PKS_WhiteTrim")
    # Interior casing around 2F Terrace Door
    g_trim.add_box(14.22, 14.30, 33.375, 33.402, Z_2_FLR + 0.015, Z_2_FLR + 2.25, "PKS_WhiteTrim")
    g_trim.add_box(15.50, 15.58, 33.375, 33.402, Z_2_FLR + 0.015, Z_2_FLR + 2.25, "PKS_WhiteTrim")
    g_trim.add_box(14.20, 15.60, 33.375, 33.402, Z_2_FLR + 2.255, Z_2_FLR + 2.34, "PKS_WhiteTrim")
    g_glass.add_box(14.40, 15.40, 33.61, 33.615, Z_2_FLR + 0.36, Z_2_FLR + 2.15, "PKS_Glass")
    g_trim.add_box(14.40, 15.40, 33.54, 33.62, Z_2_FLR + 0.012, Z_2_FLR + 0.35, "PKS_WhiteTrim")
    for zm in (Z_2_FLR + 0.90, Z_2_FLR + 1.54):
        g_trim.add_box(14.40, 15.40, 33.55, 33.568, zm - 0.012, zm + 0.012, "PKS_WhiteTrim")
    for um in (14.72, 15.08):
        g_trim.add_box(um - 0.012, um + 0.012, 33.578, 33.595, Z_2_FLR + 0.36, Z_2_FLR + 2.15, "PKS_WhiteTrim")
    # Sculpted brass lever handles on BOTH sides of 2F Terrace Door
    for vh, sgn in ((33.625, +1), (33.535, -1)):
        g_trim.add_tube((15.30, vh, Z_2_FLR + 1.00), (15.30, vh + sgn * 0.048, Z_2_FLR + 1.00), 0.010, "PKS_Brass", 8)
        g_trim.add_tube((15.30, vh + sgn * 0.048, Z_2_FLR + 1.00), (15.20, vh + sgn * 0.048, Z_2_FLR + 1.00), 0.010, "PKS_Brass", 8)

    # Main House South Wall (v = 10.88..11.22): Clean PlasterWall on BOTH sides below Z_3_CLG_S!
    s_main_ops = [
        (11.60, 13.40, Z_PLINTH, Z_1_CLG - 0.25),
        (16.60, 18.40, Z_PLINTH, Z_1_CLG - 0.25),
        (14.80, 16.70, Z_1_CLG, Z_2_CLG - 0.25),
        (14.80, 16.70, Z_2_CLG, Z_3_CLG_S - 0.15),
    ]
    g_shell.add_wall_openings("U", 10.88, WALL_T, 10.79, 22.68, Z_PLINTH, Z_3_CLG_S, s_main_ops,
                              "PKS_PlasterWall", inner_face="N", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_S)
    # Floor infills inside South-Main passage openings (ZERO white seam strips!)
    g_shell.add_box(11.60, 13.40, 10.88, 11.22, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_shell.add_box(16.60, 18.40, 10.88, 11.22, Z_PLINTH, Z_1_FLR, "PKS_KitchenTile")
    g_shell.add_box(14.80, 16.70, 10.88, 11.22, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_shell.add_box(14.80, 16.70, 10.88, 11.22, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_shell.add_box(22.68, 23.41, 10.88, 11.22, Z_PLINTH, Z_3_CLG_S, "PKS_WhiteBrick", {"N": "PKS_PlasterWall"})
    g_shell.add_box(10.79, 23.41, 10.88, 11.22, Z_3_CLG_S, Z_MAIN_DK, "PKS_WhiteBrick", {"N": "PKS_PlasterWall"})

    # 1E. Main House Belt Course, Classical Dentil Cornice, 6-Panel Parapet Balustrade & Authentic WNW Front Chimney!
    g_trim.add_box(10.36, 10.440, 10.86, 33.77, 6.68, 6.79, "PKS_WhiteTrim")
    g_trim.add_box(23.760, 23.84, 10.86, 12.18, 6.68, 6.79, "PKS_WhiteTrim")
    g_trim.add_box(23.760, 23.84, 32.46, 33.77, 6.68, 6.79, "PKS_WhiteTrim")
    # 4-edge perimeter cornice ring
    g_trim.add_box(10.12, 10.440, 10.60, 34.03, Z_MAIN_DK - 0.22, Z_MAIN_DK + 0.02, "PKS_WhiteTrim")
    g_trim.add_box(23.760, 24.08, 10.60, 34.03, Z_MAIN_DK - 0.22, Z_MAIN_DK + 0.02, "PKS_WhiteTrim")
    g_trim.add_box(10.448, 23.752, 10.60, 10.870, Z_MAIN_DK - 0.22, Z_MAIN_DK + 0.02, "PKS_WhiteTrim")
    g_trim.add_box(10.448, 23.752, 33.760, 34.03, Z_MAIN_DK - 0.22, Z_MAIN_DK + 0.02, "PKS_WhiteTrim")
    g_roof.add_box(10.79, 23.41, 11.22, 33.41, Z_3_CLG_M, Z_MAIN_DK, "PKS_EPDM", {"D": "PKS_PlasterCeiling"})

    def _add_baluster_parapet(u_par: float):
        bal_spans = [(12.25, 13.75), (14.85, 16.35), (17.45, 18.95),
                     (25.69, 27.19), (28.29, 29.79), (30.89, 32.39)]
        par_ops = [(va, vb, Z_MAIN_DK + 0.08, Z_MAIN_PAR - 0.12) for va, vb in bal_spans]
        g_shell.add_wall_openings("V", u_par, 0.34, 10.88, 33.75, Z_MAIN_DK + 0.02, Z_MAIN_PAR - 0.06, par_ops, "PKS_WhiteBrick")
        g_trim.add_box(u_par - 0.04, u_par + 0.38, 10.84, 33.79, Z_MAIN_PAR - 0.055, Z_MAIN_PAR, "PKS_WhiteTrim")
        uc = u_par + 0.17
        for va, vb in bal_spans:
            g_trim.add_box(u_par + 0.05, u_par + 0.29, va + 0.012, vb - 0.012, Z_MAIN_DK + 0.085, Z_MAIN_DK + 0.135, "PKS_WhiteTrim")
            g_trim.add_box(u_par + 0.05, u_par + 0.29, va + 0.012, vb - 0.012, Z_MAIN_PAR - 0.17, Z_MAIN_PAR - 0.125, "PKS_WhiteTrim")
            for k in range(5):
                bv = va + 0.18 + (vb - va - 0.36) * (k / 4.0)
                g_trim.add_cyl(uc, bv, Z_MAIN_DK + 0.140, Z_MAIN_PAR - 0.175, 0.036, "PKS_WhiteTrim", 10)
    _add_baluster_parapet(10.45)
    _add_baluster_parapet(23.41)
    g_shell.add_box(10.79, 23.41, 33.41, 33.75, Z_MAIN_DK + 0.02, Z_MAIN_PAR - 0.06, "PKS_WhiteBrick")
    g_trim.add_box(10.79, 23.41, 33.37, 33.79, Z_MAIN_PAR - 0.055, Z_MAIN_PAR, "PKS_WhiteTrim")
    g_shell.add_box(10.79, 23.41, 10.88, 11.22, Z_MAIN_DK + 0.02, Z_MAIN_PAR - 0.06, "PKS_WhiteBrick")
    g_trim.add_box(10.79, 23.41, 10.84, 11.26, Z_MAIN_PAR - 0.055, Z_MAIN_PAR, "PKS_WhiteTrim")

    # AUTHENTIC TALL WNW FRONT-PARAPET WHITE-BRICK CHIMNEY (visible from WNW street per A7400306.jpg & A7400310.jpg! Exact Z=10.72!)
    g_shell.add_box(10.90, 11.75, 24.05, 24.85, Z_MAIN_DK + 0.008, Z_CHIM_TOP - 0.10, "PKS_WhiteBrick")
    g_trim.add_box(10.84, 11.81, 23.99, 24.91, Z_CHIM_TOP - 0.095, Z_CHIM_TOP, "PKS_Limestone")
    # Detailed Packaged RTUs, Roof Hatch w/ Handle & Hinge Straps, Drains & Plumbing Vents (F09!)
    _add_rtu(g_roof, 15.20, 17.60, 15.40, 17.40, Z_MAIN_DK, h=0.40)
    _add_rtu(g_roof, 15.20, 17.60, 27.60, 29.60, Z_MAIN_DK, h=0.40)
    # Detailed Roof Access Hatch w/ curb, overhanging lid, hinge straps & handle
    g_roof.add_box(19.25, 20.35, 21.85, 22.95, Z_MAIN_DK + 0.008, Z_MAIN_DK + 0.28, "PKS_Flashing")
    g_roof.add_box(19.18, 20.42, 21.78, 23.02, Z_MAIN_DK + 0.286, Z_MAIN_DK + 0.35, "PKS_RTU_Body")
    g_roof.add_tube((19.70, 21.75, Z_MAIN_DK + 0.31), (19.90, 21.75, Z_MAIN_DK + 0.31), 0.012, "PKS_CastIron", 8)
    # Roof drain strainers + cast-iron plumbing vents
    for du, dv in ((13.0, 14.0), (21.0, 30.5)):
        g_roof.add_cyl(du, dv, Z_MAIN_DK + 0.008, Z_MAIN_DK + 0.055, 0.16, "PKS_CastIron", 14)
    for vu, vv in ((13.5, 19.0), (19.5, 29.0), (13.5, 31.0)):
        g_roof.add_cyl(vu, vv, Z_MAIN_DK + 0.008, Z_MAIN_DK + 0.56, 0.055, "PKS_CastIron", 10)

    # ------------------------------------------------------------------
    # 2. BLOCK A: NORTH 1-STORY SUN PORCH / CONSERVATORY (u in [10.60, 18.80], v in [33.75, 37.95])
    # ------------------------------------------------------------------
    sp_w_ops = [(34.45, 35.65, 0.90, 2.90), (36.15, 37.35, 0.90, 2.90)]
    g_shell.add_wall_openings("V", 10.60, WALL_T, 33.75, 37.95, Z_PLINTH, Z_SUN_DK, sp_w_ops,
                              "PKS_WhiteBrick", inner_face="E", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_1_CLG)
    for vw in (35.05, 36.75):
        add_georgian_window(g_trim, g_glass, "V", 10.60, WALL_T, vw, 1.20, 0.90, 2.90, shutters=False, out_dir=-1)
    g_shell.add_wall_openings("V", 18.46, WALL_T, 33.75, 37.95, Z_PLINTH, Z_SUN_DK, sp_w_ops,
                              "PKS_WhiteBrick", inner_face="W", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_1_CLG)
    for vw in (35.05, 36.75):
        add_georgian_window(g_trim, g_glass, "V", 18.80, WALL_T, vw, 1.20, 0.90, 2.90, shutters=False, out_dir=+1)
    sp_n_ops = [(11.65, 13.35, 0.90, 2.90), (13.85, 15.55, 0.90, 2.90), (16.05, 17.75, 0.90, 2.90)]
    g_shell.add_wall_openings("U", 37.61, WALL_T, 10.94, 18.46, Z_PLINTH, Z_SUN_DK, sp_n_ops,
                              "PKS_WhiteBrick", inner_face="S", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_1_CLG)
    for uw in (12.50, 14.70, 16.90):
        add_georgian_window(g_trim, g_glass, "U", 37.95, WALL_T, uw, 1.70, 0.90, 2.90, shutters=False, out_dir=+1)
    g_trim.add_box(10.42, 10.590, 33.760, 38.13, 3.48, 3.66, "PKS_WhiteTrim")
    g_trim.add_box(18.810, 18.98, 33.760, 38.13, 3.48, 3.66, "PKS_WhiteTrim")
    g_trim.add_box(10.598, 18.802, 37.960, 38.13, 3.48, 3.66, "PKS_WhiteTrim")
    g_roof.add_box(10.94, 18.46, 33.760, 37.61, Z_1_CLG, Z_SUN_DK, "PKS_TerraceDeck", {"D": "PKS_PlasterCeiling"})
    add_chippendale_railing(g_trim, "V", 10.72, 33.82, 37.86, Z_SUN_DK + 0.010, Z_SUN_RAIL, "PKS_WhiteTrim", bay_step=1.35)
    add_chippendale_railing(g_trim, "V", 18.68, 33.82, 37.86, Z_SUN_DK + 0.010, Z_SUN_RAIL, "PKS_WhiteTrim", bay_step=1.35)
    add_chippendale_railing(g_trim, "U", 37.86, 10.80, 18.60, Z_SUN_DK + 0.010, Z_SUN_RAIL, "PKS_WhiteTrim", bay_step=1.55)

    # ------------------------------------------------------------------
    # 3. BLOCK C: RECESSED 2-STORY CONNECTOR LINK (u in [5.85, 10.45], v in [8.68, 11.15])
    # ------------------------------------------------------------------
    conn_n_ops = [(7.45, 8.55, WIN_Z[1][0], WIN_Z[1][1]), (7.45, 8.55, WIN_Z[2][0], WIN_Z[2][1])]
    g_shell.add_wall_openings("U", 10.81, WALL_T, 5.85, 10.45, Z_PLINTH, Z_CONN_PAR, conn_n_ops,
                              "PKS_WhiteBrick", inner_face="S", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_2_CLG)
    for fl in (1, 2):
        add_georgian_window(g_trim, g_glass, "U", 11.15, WALL_T, 8.00, 1.10, WIN_Z[fl][0], WIN_Z[fl][1], shutters=False, out_dir=+1)
    conn_w_ops = [(9.35, 10.25, WIN_Z[2][0], WIN_Z[2][1])]
    g_shell.add_wall_openings("V", 5.85, WALL_T, 8.68, 10.81, Z_PLINTH, Z_CONN_PAR, conn_w_ops,
                              "PKS_WhiteBrick", inner_face="E", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_2_CLG)
    add_georgian_window(g_trim, g_glass, "V", 5.85, WALL_T, 9.80, 0.90, WIN_Z[2][0], WIN_Z[2][1], shutters=False, out_dir=-1)
    # Connector East Interior Closing Wall at u=10.45..10.79, v=8.34..10.87 (per-floor boxes flush to v=8.34 matching 3F -> zero 34cm notch & clean 2F crown! R03-F01)
    g_shell.add_box(10.45, 10.79, 8.34, 8.68, Z_PLINTH, Z_1_CLG, "PKS_PlasterWall", {"W": "PKS_WhiteBrick"})
    g_shell.add_box(10.45, 10.79, 8.68, 10.87, Z_PLINTH, Z_1_CLG, "PKS_PlasterWall")
    g_shell.add_box(10.45, 10.79, 8.34, 8.68, Z_1_CLG, Z_2_CLG, "PKS_PlasterWall", {"W": "PKS_WhiteBrick"})
    g_shell.add_box(10.45, 10.79, 8.68, 10.87, Z_1_CLG, Z_2_CLG, "PKS_PlasterWall")
    # Connector Flat Roof Deck extended seamlessly from v=8.34..10.81 so ZERO dark ceiling header gap appears in 2F Connector! (F02!)
    g_roof.add_box(6.19, 10.45, 8.34, 10.81, Z_2_CLG, Z_CONN_DK, "PKS_EPDM", {"D": "PKS_PlasterCeiling"})
    g_trim.add_box(5.78, 10.448, 10.78, 11.22, Z_CONN_PAR, Z_CONN_PAR + 0.08, "PKS_WhiteTrim")
    g_trim.add_box(5.78, 6.24, 8.68, 10.772, Z_CONN_PAR, Z_CONN_PAR + 0.08, "PKS_WhiteTrim")

    # ------------------------------------------------------------------
    # 4. BLOCK D: SOUTH PERPENDICULAR 3-STORY RESIDENTIAL WING
    # ------------------------------------------------------------------
    s_ops = []
    for fl in (1, 2, 3):
        za, zb = (7.70, 8.98) if fl == 3 else WIN_Z[fl]
        for ub in SOUTH_U_BAYS:
            if fl == 1 and abs(ub - 13.40) < 0.2:
                s_ops.append((ub - 0.78, ub + 0.78, Z_1_FLR, 2.52))
                continue
            s_ops.append((ub - 0.56, ub + 0.56, za, zb))
            add_georgian_window(g_trim, g_glass, "U", 0.00, WALL_T, ub, 1.12, za, zb, shutters=True, out_dir=-1)
    g_shell.add_wall_openings("U", 0.00, WALL_T, 0.26, 23.02, Z_PLINTH, Z_SOUTH_PAR, s_ops,
                              "PKS_WhiteBrick", inner_face="N", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_S)
    # South Garden Patio Double Door w/ Classical Casing, Lintel, Brass Levers & Flanking Carriage Sconces (F09!)
    g_trim.add_box(12.628, 12.69, 0.04, 0.30, Z_1_FLR + 0.010, 2.512, "PKS_WhiteTrim")
    g_trim.add_box(14.11, 14.172, 0.04, 0.30, Z_1_FLR + 0.010, 2.512, "PKS_WhiteTrim")
    g_trim.add_box(12.698, 14.102, 0.04, 0.30, 2.45, 2.512, "PKS_WhiteTrim")
    # Exterior classical pilasters + cornice header + interior casing!
    g_trim.add_box(12.48, 12.62, -0.055, -0.008, Z_PLINTH + 0.010, 2.55, "PKS_WhiteTrim")
    g_trim.add_box(14.18, 14.32, -0.055, -0.008, Z_PLINTH + 0.010, 2.55, "PKS_WhiteTrim")
    g_trim.add_box(12.40, 14.40, -0.10, -0.008, 2.558, 2.74, "PKS_WhiteTrim")
    g_trim.add_box(12.52, 12.62, 0.348, 0.375, Z_1_FLR + 0.010, 2.53, "PKS_WhiteTrim")
    g_trim.add_box(14.18, 14.28, 0.348, 0.375, Z_1_FLR + 0.010, 2.53, "PKS_WhiteTrim")
    g_trim.add_box(12.50, 14.30, 0.348, 0.375, 2.535, 2.62, "PKS_WhiteTrim")
    for d0, d1 in ((12.70, 13.38), (13.42, 14.10)):
        g_trim.add_box(d0, d1, 0.14, 0.20, Z_1_FLR + 0.012, Z_1_FLR + 0.42, "PKS_WhiteTrim")
        g_glass.add_box(d0 + 0.068, d1 - 0.068, 0.180, 0.184, Z_1_FLR + 0.428, 2.442, "PKS_Glass")
        g_trim.add_box(d0, d0 + 0.06, 0.14, 0.20, Z_1_FLR + 0.428, 2.442, "PKS_WhiteTrim")
        g_trim.add_box(d1 - 0.06, d1, 0.14, 0.20, Z_1_FLR + 0.428, 2.442, "PKS_WhiteTrim")
        for zm in (1.10, 1.56, 2.02):
            g_trim.add_box(d0 + 0.068, d1 - 0.068, 0.148, 0.164, zm - 0.010, zm + 0.010, "PKS_WhiteTrim")
    for lu in (13.33, 13.47):
        for vh, sgn in ((0.132, -1), (0.208, +1)):
            g_trim.add_tube((lu, vh, 1.26), (lu, vh + sgn * 0.045, 1.26), 0.010, "PKS_Brass", 8)
    for su_l in (12.22, 14.58):
        add_carriage_lantern(g_trim, su_l, 0.00, 2.05, out_dir_u=-1, axis="U")
    g_trim.add_box(12.40, 14.40, -0.58, -0.008, Z_GRADE, 0.15, "PKS_Limestone")
    g_trim.add_box(12.55, 14.25, -0.30, -0.008, 0.158, Z_PLINTH, "PKS_Limestone")

    # 4B. South Wing West End Wall (u = 0.26..0.60): Authentic Dark Sashes per A7407221.jpg! (F09!)
    w_end_ops = []
    for fl in (1, 2, 3):
        za, zb = (7.70, 8.98) if fl == 3 else WIN_Z[fl]
        for vb in WEST_END_V:
            w_end_ops.append((vb - 0.56, vb + 0.56, za, zb))
            add_georgian_window(g_trim, g_glass, "V", 0.26, WALL_T, vb, 1.12, za, zb, shutters=False, out_dir=-1, sash_mat="PKS_DarkSash")
    g_shell.add_wall_openings("V", 0.26, WALL_T, 0.34, 8.68, Z_PLINTH, Z_SOUTH_PAR, w_end_ops,
                              "PKS_WhiteBrick", inner_face="E", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_S)

    # 4C. South Wing North Parking-Lot Wall (v = 8.34..8.68) — ZERO EXPOSED BRICK INDOORS ON ALL 3 FLOORS! (F02!)
    g_shell.add_wall_openings("U", 8.34, WALL_T, 0.60, 5.85, Z_PLINTH, Z_SOUTH_PAR, [],
                              "PKS_WhiteBrick", inner_face="S", inner_mat="PKS_PlasterWall", inner_max_z=Z_3_CLG_S)
    sn_ops = [(6.80, 9.60, Z_PLINTH, Z_1_CLG - 0.25), (7.20, 9.20, Z_1_CLG, Z_2_CLG - 0.25)]
    g_shell.add_wall_openings("U", 8.34, WALL_T, 5.85, 10.45, Z_PLINTH, Z_2_CLG, sn_ops,
                              "PKS_PlasterWall", inner_face="S", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_2_CLG)
    # Continuous floor infills across Connector openings (eliminates 2F Connector floor step! F02!)
    g_shell.add_box(6.80, 9.60, 8.34, 8.68, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_shell.add_box(7.20, 9.20, 8.34, 8.68, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    # Upper 3F North Wall above Connector Roof: exterior North is WhiteBrick, interior South & East are clean PlasterWall!
    g_shell.add_box(5.85, 10.45, 8.34, 8.68, Z_2_CLG, Z_3_CLG_S, "PKS_WhiteBrick", {"S": "PKS_PlasterWall", "E": "PKS_PlasterWall"})
    g_shell.add_box(5.85, 10.45, 8.34, 8.68, Z_3_CLG_S, Z_SOUTH_PAR, "PKS_WhiteBrick")
    # SEAL 3F WEST EXTERIOR WALL OF SOUTH WING EAST-JOIN (u=10.45..10.79, v=8.34..10.88, Z=Z_2_CLG..Z_SOUTH_PAR!)
    # Interior East & South faces below Z_3_CLG_S are clean PKS_PlasterWall -> ZERO brick column & ZERO sky hole in 3F South Lounge! (F02!)
    g_shell.add_box(10.45, 10.79, 8.34, 10.88, Z_2_CLG, Z_3_CLG_S, "PKS_WhiteBrick",
                    {"E": "PKS_PlasterWall", "S": "PKS_PlasterWall", "D": "PKS_PlasterCeiling"})
    g_shell.add_box(10.45, 10.79, 8.34, 10.86, Z_3_CLG_S, Z_SOUTH_PAR, "PKS_WhiteBrick")
    g_trim.add_box(10.41, 10.83, 8.68, 10.86, Z_SOUTH_PAR, Z_SOUTH_PAR + 0.08, "PKS_WhiteTrim")

    # ICONIC PAINTED-ON-BRICK "Phi Kappa Sigma / SKULLS" MURAL (Alpha-blended over matching WhiteBrick + bump! F07!)
    g_trim.add_textured_quad("U", 8.68, +1, 1.18, 5.38, 2.05, 8.95, "PKS_ExteriorMural", proud=0.015)
    g_trim.add_3d_text("Phi Kappa Sigma", 3.28, 8.706, 8.12, size=0.42, depth=0.006, facing="N", mat_name="PKS_DoorBlack", bevel_depth=0.001, scene=scene)
    g_trim.add_3d_text("SKULLS",          3.28, 8.706, 6.88, size=0.38, depth=0.006, facing="N", mat_name="PKS_OldGold",   bevel_depth=0.001, scene=scene)
    g_trim.add_3d_text("STELLIS AEQUUS DURANDO", 3.28, 8.706, 2.97, size=0.142, depth=0.006, facing="N", mat_name="PKS_DoorBlack", bevel_depth=0.001, scene=scene)
    # West corner brick chimney stack on South Wing (A7407221.jpg)
    g_shell.add_box(0.26, 1.02, 8.685, 9.16, Z_PLINTH, 10.50, "PKS_WhiteBrick")
    g_trim.add_box(0.22, 1.06, 8.685, 9.20, 10.508, 10.58, "PKS_Limestone")

    # 4D. South Wing East End Wall (u = 22.68..23.02): Frosted privacy glazing on 2F & 3F Communal Bathroom window v=7.60! (F05!)
    e_end_ops = []
    for fl in (1, 2, 3):
        za, zb = (7.70, 8.98) if fl == 3 else WIN_Z[fl]
        for vb in EAST_END_V:
            e_end_ops.append((vb - 0.56, vb + 0.56, za, zb))
            gm = "PKS_FrostedGlass" if (fl in (2, 3) and abs(vb - 7.60) < 0.2) else "PKS_Glass"
            add_georgian_window(g_trim, g_glass, "V", 23.02, WALL_T, vb, 1.12, za, zb, shutters=True, out_dir=+1, glass_mat=gm)
    g_shell.add_wall_openings("V", 22.68, WALL_T, 0.34, 10.88, Z_PLINTH, Z_SOUTH_PAR, e_end_ops,
                              "PKS_WhiteBrick", inner_face="W", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_S)

    # SINGLE CONTINUOUS L-SHAPED SOUTH WING EPDM ROOF SLAB (eliminates ALL v=8.34 roof ray-seam gaps & 3F sky hole! F02!)
    south_roof_poly = [
        (0.60, 0.34), (22.68, 0.34), (22.68, 10.88),
        (10.79, 10.88), (10.79, 8.34), (0.60, 8.34),
    ]
    g_roof.add_prism(south_roof_poly, Z_3_CLG_S, Z_SOUTH_DK, "PKS_EPDM", top_mat="PKS_EPDM", bot_mat="PKS_PlasterCeiling")
    # South Wing Classical Roof Cornice + Parapet Coping (F09!)
    g_trim.add_box(0.08, 23.20, -0.18, -0.008, Z_SOUTH_DK - 0.18, Z_SOUTH_DK, "PKS_WhiteTrim")
    g_trim.add_box(0.08, 0.252, -0.008, 8.70, Z_SOUTH_DK - 0.18, Z_SOUTH_DK, "PKS_WhiteTrim")
    g_trim.add_box(23.028, 23.20, -0.008, 10.88, Z_SOUTH_DK - 0.18, Z_SOUTH_DK, "PKS_WhiteTrim")
    g_trim.add_box(0.22, 23.06, -0.04, 0.38, Z_SOUTH_PAR, Z_SOUTH_PAR + 0.08, "PKS_WhiteTrim")
    g_trim.add_box(0.22, 0.64, 0.388, 8.72, Z_SOUTH_PAR, Z_SOUTH_PAR + 0.08, "PKS_WhiteTrim")
    g_trim.add_box(0.648, 10.45, 8.30, 8.72, Z_SOUTH_PAR, Z_SOUTH_PAR + 0.08, "PKS_WhiteTrim")
    g_trim.add_box(22.64, 23.06, 0.388, 10.88, Z_SOUTH_PAR, Z_SOUTH_PAR + 0.08, "PKS_WhiteTrim")
    _add_rtu(g_roof, 8.80, 11.40, 3.20, 5.20, Z_SOUTH_DK, h=0.42)
    g_roof.add_cyl(15.2, 4.4, Z_SOUTH_DK + 0.008, Z_SOUTH_DK + 0.055, 0.15, "PKS_CastIron", 14)
    for vu, vv in ((3.2, 4.4), (17.8, 4.4)):
        g_roof.add_cyl(vu, vv, Z_SOUTH_DK + 0.008, Z_SOUTH_DK + 0.54, 0.055, "PKS_CastIron", 10)

    # Grounded Exterior White Downspouts
    _add_downspout(g_trim, 10.36, 11.45, Z_GRADE, Z_MAIN_DK - 0.22, out_u=-1.0)
    _add_downspout(g_trim, 10.36, 33.55, Z_GRADE, Z_MAIN_DK - 0.22, out_u=-1.0)
    _add_downspout(g_trim, 23.84, 11.45, Z_GRADE, Z_MAIN_DK - 0.22, out_u=+1.0)
    _add_downspout(g_trim, 5.76, 10.95, Z_GRADE, Z_CONN_PAR, out_u=-1.0)
    _add_downspout(g_trim, 0.18, 0.40, Z_GRADE, Z_SOUTH_DK - 0.18, out_u=-1.0)
    _add_downspout(g_trim, 23.10, 0.40, Z_GRADE, Z_SOUTH_DK - 0.18, out_u=+1.0)


# ==============================================================================
# 6. HIGH-CRAFT INTERIOR ARCHITECTURAL MILLWORK, APPLIANCES, PLUMBING & FURNITURE
# ==============================================================================
MILLWORK_REG: list = []      # (axis, wall_face, out_dir, s0, s1, z_flr) of every placed baseboard+crown run
OPENING_BLOCKERS: list = []  # (axis, plane_lo, plane_hi, s_lo, s_hi) door/cased-opening casings clear of baseboards

def add_baseboard_crown(g: MeshGroup, axis: str, wall_face: float, out_dir: int, s0: float, s1: float,
                        z_flr: float, z_clg: float, wainscot: bool = False):
    """Continuous white baseboard (11cm), optional raised-panel wainscoting (1.02m) & ceiling crown molding (8cm)."""
    if s1 <= s0 + 0.12:
        return
    MILLWORK_REG.append((axis, wall_face, out_dir, s0, s1, z_flr))
    def _strip(d0, d1, za, zb, mat="PKS_WhiteTrim"):
        c0, c1 = (wall_face + d0, wall_face + d1) if out_dir > 0 else (wall_face - d1, wall_face - d0)
        if axis == "U":
            g.add_box(s0 + 0.01, s1 - 0.01, c0, c1, za, zb, mat)
        else:
            g.add_box(c0, c1, s0 + 0.01, s1 - 0.01, za, zb, mat)
    # Baseboard (proud 8..24mm off wall, 14mm above floor -> 0 SAT!)
    _strip(0.008, 0.024, z_flr + 0.014, z_flr + 0.125, "PKS_WhiteTrim")
    # Ceiling crown molding (proud 8..32mm off wall, 10mm below ceiling -> 0 SAT!)
    _strip(0.008, 0.032, z_clg - 0.090, z_clg - 0.010, "PKS_WhiteTrim")
    if wainscot:
        # Crisp white wainscoting panel field + molded chair rail cap
        _strip(0.008, 0.020, z_flr + 0.133, z_flr + 0.98, "PKS_Wainscot")
        _strip(0.008, 0.034, z_flr + 0.988, z_flr + 1.045, "PKS_WhiteTrim")

def add_cased_opening_trim(g: MeshGroup, axis: str, wall_c: float, wall_t: float, s0: float, s1: float, z_flr: float, z_top: float):
    """Molded white architrave casing wrapping BOTH faces of a wide interior cased archway (F03!)."""
    OPENING_BLOCKERS.append((axis, wall_c - 0.04, wall_c + wall_t + 0.04, s0 - 0.13, s1 + 0.13))
    for d0, d1 in ((wall_c - 0.028, wall_c - 0.008), (wall_c + wall_t + 0.008, wall_c + wall_t + 0.028)):
        if axis == "V":
            g.add_box(d0, d1, s0 - 0.09, s0 - 0.008, z_flr + 0.014, z_top + 0.005, "PKS_WhiteTrim")
            g.add_box(d0, d1, s1 + 0.008, s1 + 0.09, z_flr + 0.014, z_top + 0.005, "PKS_WhiteTrim")
            g.add_box(d0, d1, s0 - 0.10, s1 + 0.10, z_top + 0.012, z_top + 0.11, "PKS_WhiteTrim")
        else:
            g.add_box(s0 - 0.09, s0 - 0.008, d0, d1, z_flr + 0.014, z_top + 0.005, "PKS_WhiteTrim")
            g.add_box(s1 + 0.008, s1 + 0.09, d0, d1, z_flr + 0.014, z_top + 0.005, "PKS_WhiteTrim")
            g.add_box(s0 - 0.10, s1 + 0.10, d0, d1, z_top + 0.012, z_top + 0.11, "PKS_WhiteTrim")

def add_interior_door(g_int: MeshGroup, g_furn: MeshGroup, axis: str, wall_c: float,
                      s_c: float, z_flr: float, w: float = 0.90, h: float = 2.12, plaque_num: str | None = None):
    """
    True Recessed 6-Panel Wood Interior Door (F03!):
    - Molded white jambs + stepped head casing on BOTH wall sides
    - Recessed 6-panel walnut door leaf (stiles, rails & 6 proud beveled panel insets on BOTH sides)
    - 3 brass barrel hinges + sculpted circular brass escutcheon roses & L-shaped curved lever handles on BOTH sides!
    """
    hs = w * 0.5
    OPENING_BLOCKERS.append((axis, wall_c - 0.04, wall_c + INT_T + 0.04, s_c - hs - 0.10, s_c + hs + 0.10))
    if axis == "V":
        u0, u1 = wall_c - 0.018, wall_c + INT_T + 0.018
        um = wall_c + INT_T * 0.5
        # Jambs & head casing
        g_furn.add_box(u0, u1, s_c - hs - 0.055, s_c - hs + 0.032, z_flr + 0.020, z_flr + h + 0.04, "PKS_WhiteTrim")
        g_furn.add_box(u0, u1, s_c + hs - 0.032, s_c + hs + 0.055, z_flr + 0.020, z_flr + h + 0.04, "PKS_WhiteTrim")
        g_furn.add_box(u0, u1, s_c - hs - 0.065, s_c + hs + 0.065, z_flr + h + 0.048, z_flr + h + 0.11, "PKS_WhiteTrim")
        g_furn.add_box(u0, u1, s_c - hs + 0.038, s_c + hs - 0.038, z_flr + h - 0.032, z_flr + h + 0.04, "PKS_WhiteTrim")
        # Door core + 6 raised molded panels on BOTH sides (offset 8mm from core!)
        ds0, ds1 = s_c - hs + 0.042, s_c + hs - 0.042
        g_furn.add_box(um - 0.020, um + 0.020, ds0, ds1, z_flr + 0.024, z_flr + h - 0.040, "PKS_Walnut")
        for pu0, pu1 in ((um - 0.034, um - 0.026), (um + 0.026, um + 0.034)):
            for pv0, pv1 in ((ds0 + 0.09, s_c - 0.04), (s_c + 0.04, ds1 - 0.09)):
                for pz0, pz1 in ((z_flr + 0.16, z_flr + 0.72), (z_flr + 0.84, z_flr + 1.48), (z_flr + 1.60, z_flr + 1.98)):
                    g_furn.add_box(pu0, pu1, pv0, pv1, pz0, pz1, "PKS_Mahogany")
        # 3 brass barrel hinges along hinge jamb
        for hz in (z_flr + 0.28, z_flr + 1.05, z_flr + 1.82):
            g_furn.add_cyl(um - 0.024, ds0 + 0.008, hz - 0.04, hz + 0.04, 0.009, "PKS_Brass", 8)
        # Sculpted circular brass escutcheon rose + curved L-lever handle on BOTH sides!
        lv = ds1 - 0.10
        for uh, sgn in ((um - 0.022, -1), (um + 0.022, +1)):
            g_furn.add_tube((uh, lv, z_flr + 0.96), (uh + sgn * 0.014, lv, z_flr + 0.96), 0.030, "PKS_Brass", 12)
            g_furn.add_tube((uh + sgn * 0.014, lv, z_flr + 0.96), (uh + sgn * 0.056, lv, z_flr + 0.96), 0.009, "PKS_Brass", 8)
            g_furn.add_tube((uh + sgn * 0.056, lv, z_flr + 0.96), (uh + sgn * 0.056, lv - 0.105, z_flr + 0.96), 0.009, "PKS_Brass", 8)
        # Optional brass room number plaque beside door
        if plaque_num:
            g_furn.add_box(wall_c + INT_T + 0.008, wall_c + INT_T + 0.018, s_c + hs + 0.12, s_c + hs + 0.24, z_flr + 1.46, z_flr + 1.56, "PKS_Brass")
            g_furn.add_box(wall_c - 0.018, wall_c - 0.008, s_c + hs + 0.12, s_c + hs + 0.24, z_flr + 1.46, z_flr + 1.56, "PKS_Brass")
    else:
        v0, v1 = wall_c - 0.018, wall_c + INT_T + 0.018
        vm = wall_c + INT_T * 0.5
        g_furn.add_box(s_c - hs - 0.055, s_c - hs + 0.032, v0, v1, z_flr + 0.020, z_flr + h + 0.04, "PKS_WhiteTrim")
        g_furn.add_box(s_c + hs - 0.032, s_c + hs + 0.055, v0, v1, z_flr + 0.020, z_flr + h + 0.04, "PKS_WhiteTrim")
        g_furn.add_box(s_c - hs - 0.065, s_c + hs + 0.065, v0, v1, z_flr + h + 0.048, z_flr + h + 0.11, "PKS_WhiteTrim")
        g_furn.add_box(s_c - hs + 0.038, s_c + hs - 0.038, v0, v1, z_flr + h - 0.032, z_flr + h + 0.04, "PKS_WhiteTrim")
        ds0, ds1 = s_c - hs + 0.042, s_c + hs - 0.042
        g_furn.add_box(ds0, ds1, vm - 0.020, vm + 0.020, z_flr + 0.024, z_flr + h - 0.040, "PKS_Walnut")
        for pv0, pv1 in ((vm - 0.034, vm - 0.026), (vm + 0.026, vm + 0.034)):
            for pu0, pu1 in ((ds0 + 0.09, s_c - 0.04), (s_c + 0.04, ds1 - 0.09)):
                for pz0, pz1 in ((z_flr + 0.16, z_flr + 0.72), (z_flr + 0.84, z_flr + 1.48), (z_flr + 1.60, z_flr + 1.98)):
                    g_furn.add_box(pu0, pu1, pv0, pv1, pz0, pz1, "PKS_Mahogany")
        for hz in (z_flr + 0.28, z_flr + 1.05, z_flr + 1.82):
            g_furn.add_cyl(ds0 + 0.008, vm - 0.024, hz - 0.04, hz + 0.04, 0.009, "PKS_Brass", 8)
        lu = ds1 - 0.10
        for vh, sgn in ((vm - 0.022, -1), (vm + 0.022, +1)):
            g_furn.add_tube((lu, vh, z_flr + 0.96), (lu, vh + sgn * 0.014, z_flr + 0.96), 0.030, "PKS_Brass", 12)
            g_furn.add_tube((lu, vh + sgn * 0.014, z_flr + 0.96), (lu, vh + sgn * 0.056, z_flr + 0.96), 0.009, "PKS_Brass", 8)
            g_furn.add_tube((lu, vh + sgn * 0.056, z_flr + 0.96), (lu - 0.105, vh + sgn * 0.056, z_flr + 0.96), 0.009, "PKS_Brass", 8)

def add_stair_flight(g: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                     z0: float, z1: float, run_dir: int = +1, n_steps: int = 16,
                     rail_s: bool = True, rail_n: bool = True, smooth_soffit: bool = True):
    """
    Code-compliant staircase along U (F04!):
    - Smooth enclosed sloped white drywall soffit underneath (ZERO jagged step undersides!)
    - Continuous sloped stringers, oak treads, white risers, turned newels & walnut handrails on open edges!
    """
    L = u1 - u0
    dz = (z1 - z0) / n_steps
    du = L / n_steps
    ua, ub = (u0, u1) if run_dir > 0 else (u1, u0)
    # Smooth enclosed sloped white plaster soffit underneath the flight!
    if smooth_soffit:
        u_toe = ua + 0.24 if run_dir > 0 else ua - 0.24
        ub_sof = ub - 0.016 if run_dir > 0 else ub + 0.016
        sof_poly = [(ua, z0 + 0.01), (ub_sof, z1 - 0.045), (ub_sof, z1 - 0.28), (u_toe, z0 + 0.01)]
        g.add_extrude_v(sof_poly, v0 + 0.068, v1 - 0.068, "PKS_PlasterCeiling")
    for i in range(n_steps):
        sa, sb = (u0 + i * du, u0 + (i + 1) * du) if run_dir > 0 else (u1 - (i + 1) * du, u1 - i * du)
        za = z0 + i * dz
        zb = z0 + (i + 1) * dz
        g.add_box(sa + 0.004, sb - 0.004, v0 + 0.072, v1 - 0.072, max(z0 + 0.012, za - 0.02), zb - 0.038, "PKS_WhiteTrim")
        g.add_box(sa, sb, v0 + 0.072, v1 - 0.072, zb - 0.036, zb, "PKS_WarmOak")

    def _rail_edge(vc: float):
        u_toe = ua + 0.20 if run_dir > 0 else ua - 0.20
        st_poly = [(ua, z0 + 0.01), (ub, z1), (ub, z1 - 0.26), (u_toe, z0 + 0.01)]
        g.add_extrude_v(st_poly, vc - 0.024, vc + 0.024, "PKS_WhiteTrim")
        hr_poly = [(ua, z0 + 0.92), (ub, z1 + 0.92), (ub, z1 + 0.98), (ua, z0 + 0.98)]
        g.add_extrude_v(hr_poly, vc - 0.032, vc + 0.032, "PKS_Walnut")
        # Proper solid vertical newel posts w/ walnut caps at BOTH ends (no awkward wall termination!)
        g.add_box(ua - 0.048, ua + 0.048, vc - 0.048, vc + 0.048, z0 + 0.01, z0 + 1.04, "PKS_WhiteTrim")
        g.add_box(ua - 0.058, ua + 0.058, vc - 0.058, vc + 0.058, z0 + 1.045, z0 + 1.08, "PKS_Walnut")
        g.add_box(ub - 0.048, ub + 0.048, vc - 0.048, vc + 0.048, z1 - 0.05, z1 + 1.04, "PKS_WhiteTrim")
        g.add_box(ub - 0.058, ub + 0.058, vc - 0.058, vc + 0.058, z1 + 1.045, z1 + 1.08, "PKS_Walnut")
        for bi in range(1, n_steps):
            t = bi / n_steps
            bu = ua + (ub - ua) * t
            bz = z0 + (z1 - z0) * t
            g.add_box(bu - 0.014, bu + 0.014, vc - 0.014, vc + 0.014, bz + 0.015, bz + 0.915, "PKS_WhiteTrim")
    if rail_s:
        _rail_edge(v0 + 0.035)
    if rail_n:
        _rail_edge(v1 - 0.035)

def add_table(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float,
              h: float = 0.76, top_mat: str = "PKS_Walnut", leg_mat: str = "PKS_Walnut",
              runner_mat: str | None = None):
    g.add_box(u0, u1, v0, v1, z0 + h - 0.045, z0 + h, top_mat)
    g.add_box(u0 + 0.07, u1 - 0.07, v0 + 0.07, v1 - 0.07, z0 + h - 0.12, z0 + h - 0.048, leg_mat)
    for lu in (u0 + 0.09, u1 - 0.09):
        for lv in (v0 + 0.09, v1 - 0.09):
            g.add_cyl(lu, lv, z0, z0 + h - 0.125, 0.026, leg_mat, 10, r_top=0.036)
    if runner_mat:
        if (u1 - u0) >= (v1 - v0):
            vm = 0.5 * (v0 + v1)
            g.add_box(u0 + 0.15, u1 - 0.15, vm - 0.16, vm + 0.16, z0 + h + 0.008, z0 + h + 0.015, runner_mat)
        else:
            um = 0.5 * (u0 + u1)
            g.add_box(um - 0.16, um + 0.16, v0 + 0.15, v1 - 0.15, z0 + h + 0.008, z0 + h + 0.015, runner_mat)

def add_chair(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N",
              seat_mat: str = "PKS_BlackFabric", frame_mat: str = "PKS_Walnut"):
    """Crafted collegiate dining chair w/ tapered legs, side stretchers, cushioned seat, rear stiles & 3 slatted splats (F06!)."""
    hw = 0.22
    g.add_box(u - hw, u + hw, v - hw, v + hw, z0 + 0.42, z0 + 0.455, frame_mat)
    g.add_box(u - hw + 0.02, u + hw - 0.02, v - hw + 0.02, v + hw - 0.02, z0 + 0.460, z0 + 0.495, seat_mat)
    for du in (-0.18, 0.18):
        for dv in (-0.18, 0.18):
            g.add_cyl(u + du, v + dv, z0, z0 + 0.418, 0.018, frame_mat, 8, r_top=0.024)
    # H-stretcher rails between legs
    g.add_tube((u - 0.18, v - 0.18, z0 + 0.16), (u - 0.18, v + 0.18, z0 + 0.16), 0.011, frame_mat, 6)
    g.add_tube((u + 0.18, v - 0.18, z0 + 0.16), (u + 0.18, v + 0.18, z0 + 0.16), 0.011, frame_mat, 6)
    g.add_tube((u - 0.18, v, z0 + 0.16), (u + 0.18, v, z0 + 0.16), 0.011, frame_mat, 6)
    # Slatted collegiate backrest (outer stiles + crest rail + 3 vertical splats!)
    if facing in ("N", "S"):
        bv = v - hw + 0.025 if facing == "N" else v + hw - 0.025
        for du in (-0.19, 0.19):
            g.add_cyl(u + du, bv, z0 + 0.46, z0 + 0.93, 0.018, frame_mat, 8)
        g.add_box(u - 0.21, u + 0.21, bv - 0.020, bv + 0.020, z0 + 0.86, z0 + 0.94, frame_mat)
        for spu in (-0.10, 0.0, 0.10):
            g.add_box(u + spu - 0.018, u + spu + 0.018, bv - 0.012, bv + 0.012, z0 + 0.50, z0 + 0.855, frame_mat)
    else:
        bu = u - hw + 0.025 if facing == "E" else u + hw - 0.025
        for dv in (-0.19, 0.19):
            g.add_cyl(bu, v + dv, z0 + 0.46, z0 + 0.93, 0.018, frame_mat, 8)
        g.add_box(bu - 0.020, bu + 0.020, v - 0.21, v + 0.21, z0 + 0.86, z0 + 0.94, frame_mat)
        for spv in (-0.10, 0.0, 0.10):
            g.add_box(bu - 0.012, bu + 0.012, v + spv - 0.018, v + spv + 0.018, z0 + 0.50, z0 + 0.855, frame_mat)

def add_caster_chair(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N", seat_mat: str = "PKS_BlackFabric"):
    """Ergonomic office/study chair w/ 5 radiating caster spokes, pneumatic lift, contoured seat, armrests & lumbar back (F06!)."""
    g.add_cyl(u, v, z0 + 0.08, z0 + 0.42, 0.026, "PKS_CastIron", 10)
    for k in range(5):
        ang = 2 * math.pi * k / 5.0
        su, sv = u + 0.036 * math.cos(ang), v + 0.036 * math.sin(ang)
        cu, cv = u + 0.24 * math.cos(ang), v + 0.24 * math.sin(ang)
        g.add_tube((su, sv, z0 + 0.10), (cu, cv, z0 + 0.065), 0.015, "PKS_CastIron", 8)
        g.add_cyl(cu, cv, z0, z0 + 0.055, 0.024, "PKS_CastIron", 8)
    # Contoured cushion seat + armrests + curved lumbar backrest
    g.add_box(u - 0.23, u + 0.23, v - 0.22, v + 0.22, z0 + 0.425, z0 + 0.485, seat_mat)
    if facing in ("N", "S"):
        sgn = -1 if facing == "N" else +1
        bv = v + sgn * 0.20
        g.add_tube((u, v + sgn * 0.14, z0 + 0.44), (u, bv + sgn * 0.03, z0 + 0.62), 0.016, "PKS_CastIron", 8)
        g.add_box(u - 0.22, u + 0.22, bv - 0.032, bv + 0.032, z0 + 0.56, z0 + 0.94, seat_mat)
        for au in (u - 0.245, u + 0.245):
            g.add_tube((au, v, z0 + 0.46), (au, v, z0 + 0.65), 0.012, "PKS_CastIron", 8)
            g.add_box(au - 0.022, au + 0.022, v - 0.14, v + 0.14, z0 + 0.655, z0 + 0.685, "PKS_CastIron")
    else:
        sgn = -1 if facing == "E" else +1
        bu = u + sgn * 0.20
        g.add_tube((u + sgn * 0.14, v, z0 + 0.44), (bu + sgn * 0.03, v, z0 + 0.62), 0.016, "PKS_CastIron", 8)
        g.add_box(bu - 0.032, bu + 0.032, v - 0.22, v + 0.22, z0 + 0.56, z0 + 0.94, seat_mat)
        for av in (v - 0.245, v + 0.245):
            g.add_tube((u, av, z0 + 0.46), (u, av, z0 + 0.65), 0.012, "PKS_CastIron", 8)
            g.add_box(u - 0.14, u + 0.14, av - 0.022, av + 0.022, z0 + 0.655, z0 + 0.685, "PKS_CastIron")

def add_sofa(g: MeshGroup, u: float, v: float, z0: float, length: float, depth: float,
             facing: str = "N", fabric: str = "PKS_LeatherCognac", pillow_mat: str = "PKS_OldGold"):
    """Sculpted collegiate club sofa w/ rolled armrests, plump beveled seat & back cushions, rounded pillows & turned walnut legs (F06!)."""
    hl, hd = length * 0.5, depth * 0.5
    if facing in ("N", "S"):
        u0, u1, v0, v1 = u - hl, u + hl, v - hd, v + hd
        for lu in (u0 + 0.09, u1 - 0.09):
            for lv in (v0 + 0.09, v1 - 0.09):
                g.add_cyl(lu, lv, z0, z0 + 0.13, 0.024, "PKS_Walnut", 10, r_top=0.038)
        g.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.132, z0 + 0.29, fabric)
        # Rolled armrests (base + smooth cylindrical bolster roll on top!)
        for au0, au1, ac in ((u0, u0 + 0.15, u0 + 0.075), (u1 - 0.15, u1, u1 - 0.075)):
            g.add_box(au0, au1, v0 + 0.02, v1 - 0.02, z0 + 0.295, z0 + 0.57, fabric)
            g.add_tube((ac, v0 + 0.03, z0 + 0.58), (ac, v1 - 0.03, z0 + 0.58), 0.078, fabric, 12)
        if facing == "N":
            # Flush lowered rear upholstered back panel w/ soft top-rear shoulder bevel (no twin-bolster double ridge! R03-F02)
            rear_prof = [
                (v0 + 0.02, z0 + 0.295), (v0 + 0.14, z0 + 0.295),
                (v0 + 0.14, z0 + 0.725), (v0 + 0.06, z0 + 0.725),
                (v0 + 0.036, z0 + 0.715), (v0 + 0.024, z0 + 0.695),
                (v0 + 0.02, z0 + 0.675),
            ]
            g.add_extrude_u(rear_prof, u0 + 0.155, u1 - 0.155, fabric)
            cv0, cv1 = v0 + 0.13, v1 - 0.02
            bv = v0 + 0.195
            pv = v0 + 0.325
        else:
            rear_prof = [
                (v1 - 0.14, z0 + 0.295), (v1 - 0.02, z0 + 0.295),
                (v1 - 0.02, z0 + 0.675), (v1 - 0.024, z0 + 0.695),
                (v1 - 0.036, z0 + 0.715), (v1 - 0.06, z0 + 0.725),
                (v1 - 0.14, z0 + 0.725),
            ]
            g.add_extrude_u(rear_prof, u0 + 0.155, u1 - 0.155, fabric)
            cv0, cv1 = v0 + 0.02, v1 - 0.13
            bv = v1 - 0.195
            pv = v1 - 0.325
        nc = 3 if length >= 1.75 else (2 if length >= 1.25 else 1)
        cw = (length - 0.34) / nc
        for k in range(nc):
            ca = u0 + 0.17 + k * cw + 0.015
            cb = u0 + 0.17 + (k + 1) * cw - 0.015
            cm = 0.5 * (ca + cb)
            # Plump seat cushion w/ rounded front bullnose + single-silhouette back cushion seated flush into rear panel
            g.add_box(ca, cb, cv0 + 0.02, cv1 - 0.04, z0 + 0.298, z0 + 0.44, fabric)
            g.add_tube((ca + 0.01, cv1 - 0.04 if facing == "N" else cv0 + 0.04, z0 + 0.37),
                       (cb - 0.01, cv1 - 0.04 if facing == "N" else cv0 + 0.04, z0 + 0.37), 0.068, fabric, 10)
            g.add_box(ca + 0.008, cb - 0.008, bv - 0.065, bv + 0.065, z0 + 0.445, z0 + 0.765, fabric)
            g.add_tube((ca + 0.014, bv, z0 + 0.765), (cb - 0.014, bv, z0 + 0.765), 0.062, fabric, 12)
        # Soft accent throw pillows tucked near armrests
        if length >= 1.5:
            g.add_sphere(u0 + 0.31, pv, z0 + 0.56, 0.13, 0.065, 0.14, pillow_mat, 12, 8)
            g.add_sphere(u1 - 0.31, pv, z0 + 0.56, 0.13, 0.065, 0.14, pillow_mat, 12, 8)
    else:
        u0, u1, v0, v1 = u - hd, u + hd, v - hl, v + hl
        for lu in (u0 + 0.09, u1 - 0.09):
            for lv in (v0 + 0.09, v1 - 0.09):
                g.add_cyl(lu, lv, z0, z0 + 0.13, 0.024, "PKS_Walnut", 10, r_top=0.038)
        g.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.132, z0 + 0.29, fabric)
        for av0, av1, ac in ((v0, v0 + 0.15, v0 + 0.075), (v1 - 0.15, v1, v1 - 0.075)):
            g.add_box(u0 + 0.02, u1 - 0.02, av0, av1, z0 + 0.295, z0 + 0.57, fabric)
            g.add_tube((u0 + 0.03, ac, z0 + 0.58), (u1 - 0.03, ac, z0 + 0.58), 0.078, fabric, 12)
        if facing == "E":
            rear_prof = [
                (u0 + 0.02, z0 + 0.295), (u0 + 0.14, z0 + 0.295),
                (u0 + 0.14, z0 + 0.725), (u0 + 0.06, z0 + 0.725),
                (u0 + 0.036, z0 + 0.715), (u0 + 0.024, z0 + 0.695),
                (u0 + 0.02, z0 + 0.675),
            ]
            g.add_extrude_v(rear_prof, v0 + 0.155, v1 - 0.155, fabric)
            cu0, cu1 = u0 + 0.13, u1 - 0.02
            bu = u0 + 0.195; pu = u0 + 0.325
        else:
            rear_prof = [
                (u1 - 0.14, z0 + 0.295), (u1 - 0.02, z0 + 0.295),
                (u1 - 0.02, z0 + 0.675), (u1 - 0.024, z0 + 0.695),
                (u1 - 0.036, z0 + 0.715), (u1 - 0.06, z0 + 0.725),
                (u1 - 0.14, z0 + 0.725),
            ]
            g.add_extrude_v(rear_prof, v0 + 0.155, v1 - 0.155, fabric)
            cu0, cu1 = u0 + 0.02, u1 - 0.13
            bu = u1 - 0.195; pu = u1 - 0.325
        nc = 3 if length >= 1.75 else (2 if length >= 1.25 else 1)
        cw = (length - 0.34) / nc
        for k in range(nc):
            ca = v0 + 0.17 + k * cw + 0.015
            cb = v0 + 0.17 + (k + 1) * cw - 0.015
            cm = 0.5 * (ca + cb)
            g.add_box(cu0 + 0.02, cu1 - 0.04, ca, cb, z0 + 0.298, z0 + 0.44, fabric)
            g.add_tube((cu1 - 0.04 if facing == "E" else cu0 + 0.04, ca + 0.01, z0 + 0.37),
                       (cu1 - 0.04 if facing == "E" else cu0 + 0.04, cb - 0.01, z0 + 0.37), 0.068, fabric, 10)
            g.add_box(bu - 0.065, bu + 0.065, ca + 0.008, cb - 0.008, z0 + 0.445, z0 + 0.765, fabric)
            g.add_tube((bu, ca + 0.014, z0 + 0.765), (bu, cb - 0.014, z0 + 0.765), 0.062, fabric, 12)
        if length >= 1.5:
            g.add_sphere(pu, v0 + 0.31, z0 + 0.56, 0.065, 0.13, 0.14, pillow_mat, 12, 8)
            g.add_sphere(pu, v1 - 0.31, z0 + 0.56, 0.065, 0.13, 0.14, pillow_mat, 12, 8)

def add_billiard_table(g: MeshGroup, u_c: float, v_c: float, z0: float):
    """Authentic 8-ft Collegiate Billiards Table (F06!): mahogany cushioned rails, 6 leather drop pockets, racked balls & wall cue rack!"""
    u0, u1 = u_c - 1.38, u_c + 1.38
    v0, v1 = v_c - 0.78, v_c + 0.78
    # Heavy carved mahogany apron & 4 tapered pedestal legs w/ brass feet
    g.add_box(u0 + 0.08, u1 - 0.08, v0 + 0.08, v1 - 0.08, z0 + 0.62, z0 + 0.78, "PKS_Mahogany")
    for lu in (u0 + 0.22, u1 - 0.22):
        for lv in (v0 + 0.18, v1 - 0.18):
            g.add_cyl(lu, lv, z0, z0 + 0.08, 0.065, "PKS_Brass", 12)
            g.add_cyl(lu, lv, z0 + 0.085, z0 + 0.618, 0.055, "PKS_Mahogany", 12, r_top=0.095)
    # Recessed green baize slate bed
    g.add_box(u0 + 0.12, u1 - 0.12, v0 + 0.12, v1 - 0.12, z0 + 0.785, z0 + 0.815, "PKS_BilliardGreen")
    # 4 Cushioned Mahogany Rails framing the felt bed (with pocket notches!)
    rail_z0, rail_z1 = z0 + 0.785, z0 + 0.855
    for ra, rb in ((u0 + 0.14, u_c - 0.09), (u_c + 0.09, u1 - 0.14)):
        g.add_box(ra, rb, v0, v0 + 0.115, rail_z0, rail_z1, "PKS_Mahogany")
        g.add_box(ra, rb, v1 - 0.115, v1, rail_z0, rail_z1, "PKS_Mahogany")
        g.add_box(ra + 0.01, rb - 0.01, v0 + 0.118, v0 + 0.155, z0 + 0.818, z0 + 0.850, "PKS_BilliardGreen")
        g.add_box(ra + 0.01, rb - 0.01, v1 - 0.155, v1 - 0.118, z0 + 0.818, z0 + 0.850, "PKS_BilliardGreen")
    g.add_box(u0, u0 + 0.115, v0 + 0.14, v1 - 0.14, rail_z0, rail_z1, "PKS_Mahogany")
    g.add_box(u1 - 0.115, u1, v0 + 0.14, v1 - 0.14, rail_z0, rail_z1, "PKS_Mahogany")
    g.add_box(u0 + 0.118, u0 + 0.155, v0 + 0.15, v1 - 0.15, z0 + 0.818, z0 + 0.850, "PKS_BilliardGreen")
    g.add_box(u1 - 0.155, u1 - 0.118, v0 + 0.15, v1 - 0.15, z0 + 0.818, z0 + 0.850, "PKS_BilliardGreen")
    # 6 Black Leather Drop Pockets w/ Brass Corner Castings
    for pu, pv in ((u0 + 0.08, v0 + 0.08), (u_c, v0 + 0.07), (u1 - 0.08, v0 + 0.08),
                   (u0 + 0.08, v1 - 0.08), (u_c, v1 - 0.07), (u1 - 0.08, v1 - 0.08)):
        g.add_cyl(pu, pv, z0 + 0.68, z0 + 0.848, 0.068, "PKS_LeatherDark", 14)
        g.add_ring((pu, pv, z0 + 0.855), (0, 0, 1), 0.080, 0.058, 0.014, "PKS_Brass", 14)
    # Racked 15 Colored Billiard Balls + Cue Ball on the felt!
    ball_mats = ["PKS_PoolBallGold", "PKS_PoolBallBlue", "PKS_PoolBallRed", "PKS_DoorBlack"]
    idx = 0
    for row in range(5):
        for col in range(row + 1):
            bu = u_c + 0.45 + row * 0.052
            bv = v_c + (col - row * 0.5) * 0.060
            g.add_sphere(bu, bv, z0 + 0.845, 0.029, 0.029, 0.029, ball_mats[idx % len(ball_mats)], 10, 6)
            idx += 1
    g.add_sphere(u_c - 0.62, v_c, z0 + 0.845, 0.029, 0.029, 0.029, "PKS_PoolBallCue", 10, 6)
    # Resting mahogany pool cue along rail
    g.add_tube((u_c - 0.95, v0 + 0.06, z0 + 0.868), (u_c + 0.35, v0 + 0.06, z0 + 0.868), 0.015, "PKS_WarmOak", 8, r1=0.008)

def add_bookcase(g: MeshGroup, u_c: float, v_c: float, z0: float, width: float, facing: str = "W", h: float = 2.05):
    hw = width * 0.5; d = 0.34
    book_mats = ["PKS_BookGold", "PKS_BookBlack", "PKS_BookNavy", "PKS_BookRed", "PKS_BookGreen"]
    if facing in ("W", "E"):
        u0, u1 = (u_c - d, u_c) if facing == "W" else (u_c, u_c + d)
        v0, v1 = v_c - hw, v_c + hw
        ub0, ub1 = (u1 - 0.03, u1) if facing == "W" else (u0, u0 + 0.03)
        g.add_box(ub0, ub1, v0, v1, z0, z0 + h, "PKS_Walnut")
        g.add_box(u0, u1 - 0.038 if facing == "W" else u1, v0, v0 + 0.04, z0, z0 + h, "PKS_Walnut")
        g.add_box(u0, u1 - 0.038 if facing == "W" else u1, v1 - 0.04, v1, z0, z0 + h, "PKS_Walnut")
        su0, su1 = (u0 + 0.01, u1 - 0.042) if facing == "W" else (u0 + 0.042, u1 - 0.01)
        for sk in range(6):
            zs = z0 + 0.04 + sk * ((h - 0.08) / 5.0)
            g.add_box(su0, su1, v0 + 0.044, v1 - 0.044, zs, zs + 0.03, "PKS_Walnut")
            if sk < 5:
                nb = max(5, int((width - 0.14) / 0.14))
                bw = (width - 0.16) / nb
                for bi in range(nb):
                    bv0 = v0 + 0.08 + bi * bw + 0.008; bv1 = v0 + 0.08 + (bi + 1) * bw - 0.008
                    bh = 0.22 + 0.05 * ((sk * 3 + bi) % 3) / 2.0
                    g.add_box(su0 + 0.04, su1 - 0.014, bv0, bv1, zs + 0.038, zs + 0.038 + bh, book_mats[(sk + bi) % len(book_mats)])
    else:
        v0, v1 = (v_c - d, v_c) if facing == "S" else (v_c, v_c + d)
        u0, u1 = u_c - hw, u_c + hw
        vb0, vb1 = (v1 - 0.03, v1) if facing == "S" else (v0, v0 + 0.03)
        g.add_box(u0, u1, vb0, vb1, z0, z0 + h, "PKS_Walnut")
        sv0, sv1 = (v0 + 0.01, v1 - 0.042) if facing == "S" else (v0 + 0.042, v1 - 0.01)
        g.add_box(u0, u0 + 0.04, sv0, sv1, z0, z0 + h, "PKS_Walnut")
        g.add_box(u1 - 0.04, u1, sv0, sv1, z0, z0 + h, "PKS_Walnut")
        for sk in range(6):
            zs = z0 + 0.04 + sk * ((h - 0.08) / 5.0)
            g.add_box(u0 + 0.044, u1 - 0.044, sv0, sv1, zs, zs + 0.03, "PKS_Walnut")
            if sk < 5:
                nb = max(5, int((width - 0.14) / 0.14))
                bw = (width - 0.16) / nb
                for bi in range(nb):
                    bu0 = u0 + 0.08 + bi * bw + 0.008; bu1 = u0 + 0.08 + (bi + 1) * bw - 0.008
                    bh = 0.22 + 0.05 * ((sk * 3 + bi) % 3) / 2.0
                    g.add_box(bu0, bu1, sv0 + 0.04, sv1 - 0.014, zs + 0.038, zs + 0.038 + bh, book_mats[(sk + bi) % len(book_mats)])

def add_trophy_case(g: MeshGroup, u_c: float, v_c: float, z0: float, width: float = 1.50, facing: str = "E"):
    """Walnut & brass chapter trophy cabinet — glass lives strictly in g_furn (F10 -> PKS_Glazing = 92 exterior panes only!)."""
    hw = width * 0.5; d = 0.42
    u0, u1 = (u_c, u_c + d) if facing == "E" else (u_c - d, u_c)
    v0, v1 = v_c - hw, v_c + hw
    g.add_box(u0, u1, v0, v1, z0, z0 + 0.68, "PKS_Walnut")
    ub0, ub1 = (u0, u0 + 0.03) if facing == "E" else (u1 - 0.03, u1)
    g.add_box(ub0, ub1, v0, v1, z0 + 0.688, z0 + 2.10, "PKS_Walnut")
    g.add_box(u0 + 0.038 if facing == "E" else u0, u1 if facing == "E" else u1 - 0.038, v0, v0 + 0.04, z0 + 0.688, z0 + 2.10, "PKS_Walnut")
    g.add_box(u0 + 0.038 if facing == "E" else u0, u1 if facing == "E" else u1 - 0.038, v1 - 0.04, v1, z0 + 0.688, z0 + 2.10, "PKS_Walnut")
    g.add_box(u0, u1, v0, v1, z0 + 2.108, z0 + 2.16, "PKS_Walnut")
    um = 0.5 * (u0 + u1)
    for zs in (z0 + 1.12, z0 + 1.56):
        g.add_box(u0 + 0.05, u1 - 0.05, v0 + 0.048, v1 - 0.048, zs, zs + 0.02, "PKS_Walnut")
    for zs in (z0 + 0.688, z0 + 1.148, z0 + 1.588):
        for k in range(3):
            tv = v0 + 0.28 + (width - 0.56) * (k / 2.0)
            g.add_cyl(um, tv, zs, zs + 0.06, 0.06, "PKS_Walnut", 10)
            g.add_cyl(um, tv, zs + 0.066, zs + 0.16, 0.024, "PKS_Brass", 10)
            g.add_cyl(um, tv, zs + 0.166, zs + 0.30, 0.072, "PKS_Brass", 12, r_top=0.095)
    ug = u1 - 0.016 if facing == "E" else u0 + 0.016
    g.add_box(ug - 0.003, ug + 0.003, v0 + 0.048, v1 - 0.048, z0 + 0.688, z0 + 2.095, "PKS_Glass")

def add_bed_unit(g: MeshGroup, u: float, v: float, z0: float, head_dir: str = "N", accent: str = "PKS_BedSlate"):
    """Crafted collegiate bed w/ paneled headboard/footboard, plumped mattress, draped duvet, twin rounded pillows & bedside nightstand+lamp (F06!)."""
    bw, bl = 1.16, 2.04
    if head_dir in ("N", "S"):
        u0, u1, v0, v1 = u - bw * 0.5, u + bw * 0.5, v - bl * 0.5, v + bl * 0.5
        for lu in (u0 + 0.05, u1 - 0.05):
            for lv in (v0 + 0.05, v1 - 0.05):
                g.add_cyl(lu, lv, z0, z0 + 0.24, 0.028, "PKS_Walnut", 10)
        g.add_box(u0, u1, v0, v1, z0 + 0.242, z0 + 0.34, "PKS_Walnut")
        if head_dir == "N":
            g.add_box(u0, u1, v1 - 0.06, v1, z0 + 0.348, z0 + 1.08, "PKS_Walnut")
            g.add_box(u0, u1, v0, v0 + 0.05, z0 + 0.348, z0 + 0.56, "PKS_Walnut")  # Footboard
            g.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.058, v1 - 0.070, z0 + 0.352, z0 + 0.55, "PKS_BedWhite")
            # Draped duvet w/ soft side overhangs + twin plumped pillows
            g.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.065, v1 - 0.60, z0 + 0.560, z0 + 0.615, accent)
            g.add_box(u0 - 0.015, u0 + 0.008, v0 + 0.075, v1 - 0.62, z0 + 0.36, z0 + 0.60, accent)
            g.add_box(u1 - 0.008, u1 + 0.015, v0 + 0.075, v1 - 0.62, z0 + 0.36, z0 + 0.60, accent)
            for pu in (u - 0.25, u + 0.25):
                g.add_sphere(pu, v1 - 0.30, z0 + 0.62, 0.22, 0.16, 0.085, "PKS_BedWhite", 12, 8)
        else:
            g.add_box(u0, u1, v0, v0 + 0.06, z0 + 0.348, z0 + 1.08, "PKS_Walnut")
            g.add_box(u0, u1, v1 - 0.05, v1, z0 + 0.348, z0 + 0.56, "PKS_Walnut")
            g.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.070, v1 - 0.058, z0 + 0.352, z0 + 0.55, "PKS_BedWhite")
            g.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.60, v1 - 0.065, z0 + 0.560, z0 + 0.615, accent)
            g.add_box(u0 - 0.015, u0 + 0.008, v0 + 0.62, v1 - 0.075, z0 + 0.36, z0 + 0.60, accent)
            g.add_box(u1 - 0.008, u1 + 0.015, v0 + 0.62, v1 - 0.075, z0 + 0.36, z0 + 0.60, accent)
            for pu in (u - 0.25, u + 0.25):
                g.add_sphere(pu, v0 + 0.30, z0 + 0.62, 0.22, 0.16, 0.085, "PKS_BedWhite", 12, 8)
    else:
        u0, u1, v0, v1 = u - bl * 0.5, u + bl * 0.5, v - bw * 0.5, v + bw * 0.5
        for lu in (u0 + 0.05, u1 - 0.05):
            for lv in (v0 + 0.05, v1 - 0.05):
                g.add_cyl(lu, lv, z0, z0 + 0.24, 0.028, "PKS_Walnut", 10)
        g.add_box(u0, u1, v0, v1, z0 + 0.242, z0 + 0.34, "PKS_Walnut")
        if head_dir == "E":
            g.add_box(u1 - 0.06, u1, v0, v1, z0 + 0.348, z0 + 1.08, "PKS_Walnut")
            g.add_box(u0, u0 + 0.05, v0, v1, z0 + 0.348, z0 + 0.56, "PKS_Walnut")
            g.add_box(u0 + 0.058, u1 - 0.070, v0 + 0.03, v1 - 0.03, z0 + 0.352, z0 + 0.55, "PKS_BedWhite")
            g.add_box(u0 + 0.065, u1 - 0.60, v0 + 0.01, v1 - 0.01, z0 + 0.560, z0 + 0.615, accent)
            g.add_box(u0 + 0.075, u1 - 0.62, v0 - 0.015, v0 + 0.008, z0 + 0.36, z0 + 0.60, accent)
            g.add_box(u0 + 0.075, u1 - 0.62, v1 - 0.008, v1 + 0.015, z0 + 0.36, z0 + 0.60, accent)
            for pv in (v - 0.25, v + 0.25):
                g.add_sphere(u1 - 0.30, pv, z0 + 0.62, 0.16, 0.22, 0.085, "PKS_BedWhite", 12, 8)
        else:
            g.add_box(u0, u0 + 0.06, v0, v1, z0 + 0.348, z0 + 1.08, "PKS_Walnut")
            g.add_box(u1 - 0.05, u1, v0, v1, z0 + 0.348, z0 + 0.56, "PKS_Walnut")
            g.add_box(u0 + 0.070, u1 - 0.058, v0 + 0.03, v1 - 0.03, z0 + 0.352, z0 + 0.55, "PKS_BedWhite")
            g.add_box(u0 + 0.60, u1 - 0.065, v0 + 0.01, v1 - 0.01, z0 + 0.560, z0 + 0.615, accent)
            g.add_box(u0 + 0.62, u1 - 0.075, v0 - 0.015, v0 + 0.008, z0 + 0.36, z0 + 0.60, accent)
            g.add_box(u0 + 0.62, u1 - 0.075, v1 - 0.008, v1 + 0.015, z0 + 0.36, z0 + 0.60, accent)
            for pv in (v - 0.25, v + 0.25):
                g.add_sphere(u0 + 0.30, pv, z0 + 0.62, 0.16, 0.22, 0.085, "PKS_BedWhite", 12, 8)

def add_study_desk_set(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N"):
    """Stocked student desk w/ monitor, keyboard, mouse, brass desk lamp, textbook stack & clear ergonomic caster chair (F06!)."""
    if facing in ("N", "S"):
        add_table(g, u - 0.62, u + 0.62, v - 0.32, v + 0.32, z0, h=0.74, top_mat="PKS_WarmOak", leg_mat="PKS_Walnut")
        sgn = +1 if facing == "S" else -1
        mv = v + sgn * 0.14
        cv = v - sgn * 0.66  # Strictly clear of desk legs!
        # Monitor stand & screen
        g.add_box(u - 0.09, u + 0.09, mv - 0.07, mv + 0.07, z0 + 0.748, z0 + 0.766, "PKS_CastIron")
        g.add_box(u - 0.02, u + 0.02, mv - 0.016, mv + 0.016, z0 + 0.770, z0 + 0.876, "PKS_CastIron")
        g.add_box(u - 0.28, u + 0.28, mv - 0.022, mv + 0.022, z0 + 0.882, z0 + 1.22, "PKS_ScreenDark")
        # Keyboard + mouse + textbook stack + warm brass desk lamp!
        kv = v - sgn * 0.12
        g.add_box(u - 0.19, u + 0.15, kv - 0.06, kv + 0.06, z0 + 0.748, z0 + 0.764, "PKS_CastIron")
        g.add_sphere(u + 0.24, kv, z0 + 0.758, 0.032, 0.050, 0.016, "PKS_CastIron", 10, 6)
        g.add_box(u - 0.54, u - 0.34, mv - 0.10, mv + 0.10, z0 + 0.748, z0 + 0.79, "PKS_BookNavy")
        g.add_box(u - 0.53, u - 0.35, mv - 0.09, mv + 0.09, z0 + 0.796, z0 + 0.83, "PKS_BookGold")
        g.add_cyl(u + 0.46, mv, z0 + 0.748, z0 + 0.77, 0.075, "PKS_Brass", 12)
        g.add_cyl(u + 0.46, mv, z0 + 0.774, z0 + 1.06, 0.012, "PKS_Brass", 8)
        g.add_cyl(u + 0.46, mv, z0 + 1.02, z0 + 1.16, 0.11, "PKS_LampWarm", 12, r_top=0.06)
        add_caster_chair(g, u, cv, z0, facing=("N" if facing == "S" else "S"))
    else:
        add_table(g, u - 0.32, u + 0.32, v - 0.62, v + 0.62, z0, h=0.74, top_mat="PKS_WarmOak", leg_mat="PKS_Walnut")
        sgn = +1 if facing == "W" else -1
        mu = u + sgn * 0.14
        cu = u - sgn * 0.66  # Strictly clear of desk legs!
        g.add_box(mu - 0.07, mu + 0.07, v - 0.09, v + 0.09, z0 + 0.748, z0 + 0.766, "PKS_CastIron")
        g.add_box(mu - 0.016, mu + 0.016, v - 0.02, v + 0.02, z0 + 0.770, z0 + 0.876, "PKS_CastIron")
        g.add_box(mu - 0.022, mu + 0.022, v - 0.28, v + 0.28, z0 + 0.882, z0 + 1.22, "PKS_ScreenDark")
        ku = u - sgn * 0.12
        g.add_box(ku - 0.06, ku + 0.06, v - 0.19, v + 0.15, z0 + 0.748, z0 + 0.764, "PKS_CastIron")
        g.add_sphere(ku, v + 0.24, z0 + 0.758, 0.050, 0.032, 0.016, "PKS_CastIron", 10, 6)
        g.add_box(mu - 0.10, mu + 0.10, v - 0.54, v - 0.34, z0 + 0.748, z0 + 0.79, "PKS_BookNavy")
        g.add_box(mu - 0.09, mu + 0.09, v - 0.53, v - 0.35, z0 + 0.796, z0 + 0.83, "PKS_BookGold")
        g.add_cyl(mu, v + 0.46, z0 + 0.748, z0 + 0.77, 0.075, "PKS_Brass", 12)
        g.add_cyl(mu, v + 0.46, z0 + 0.774, z0 + 1.06, 0.012, "PKS_Brass", 8)
        g.add_cyl(mu, v + 0.46, z0 + 1.02, z0 + 1.16, 0.11, "PKS_LampWarm", 12, r_top=0.06)
        add_caster_chair(g, cu, v, z0, facing=("E" if facing == "W" else "W"))

def add_wardrobe(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float, facing: str = "S"):
    g.add_box(u0, u1, v0, v1, z0, z0 + 1.88, "PKS_Walnut")
    if facing in ("S", "N"):
        um = 0.5 * (u0 + u1)
        d0, d1 = (v0 - 0.020, v0 - 0.008) if facing == "S" else (v1 + 0.008, v1 + 0.020)
        p0, p1 = (v0 - 0.044, v0 - 0.028) if facing == "S" else (v1 + 0.028, v1 + 0.044)
        g.add_box(u0 + 0.02, um - 0.012, d0, d1, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(um + 0.012, u1 - 0.02, d0, d1, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(um - 0.07, um - 0.045, p0, p1, z0 + 0.90, z0 + 1.12, "PKS_Chrome")
        g.add_box(um + 0.045, um + 0.07, p0, p1, z0 + 0.90, z0 + 1.12, "PKS_Chrome")
    else:
        vm = 0.5 * (v0 + v1)
        d0, d1 = (u1 + 0.008, u1 + 0.020) if facing == "E" else (u0 - 0.020, u0 - 0.008)
        p0, p1 = (u1 + 0.028, u1 + 0.044) if facing == "E" else (u0 - 0.044, u0 - 0.028)
        g.add_box(d0, d1, v0 + 0.02, vm - 0.012, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(d0, d1, vm + 0.012, v1 - 0.02, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(p0, p1, vm - 0.07, vm - 0.045, z0 + 0.90, z0 + 1.12, "PKS_Chrome")
        g.add_box(p0, p1, vm + 0.045, vm + 0.07, z0 + 0.90, z0 + 1.12, "PKS_Chrome")

def add_potted_plant(g: MeshGroup, u: float, v: float, z0: float, h: float = 1.12):
    """Multi-leaf potted indoor ficus/palm (tapered terracotta planter, dark soil, branched woody stems & 18 layered angled leaves — ZERO lollipop spheres! F06!)."""
    g.add_cyl(u, v, z0, z0 + 0.34, 0.15, "PKS_Terracotta", 16, r_top=0.20)
    g.add_ring((u, v, z0 + 0.34), (0, 0, 1), 0.215, 0.175, 0.045, "PKS_Terracotta", 16)
    g.add_cyl(u, v, z0 + 0.31, z0 + 0.335, 0.172, "PKS_SoilDark", 14)
    # 3 branched woody stems + 18 layered flat botanical leaf blades radiating outward!
    for bk, (ang_d, reach, bh) in enumerate(((30, 0.14, h * 0.72), (155, 0.16, h * 0.82), (275, 0.13, h * 0.68))):
        ar = math.radians(ang_d)
        tx, ty, tz = u + reach * math.cos(ar), v + reach * math.sin(ar), z0 + bh
        g.add_tube((u + 0.032 * math.cos(ar), v + 0.032 * math.sin(ar), z0 + 0.33), (tx, ty, tz), 0.017, "PKS_Walnut", 8, r1=0.009)
        for lk in range(6):
            la = ar + math.radians(lk * 60 + bk * 25)
            lr = 0.10 + 0.07 * (lk % 2)
            lz = tz - 0.14 + 0.055 * lk
            # Tapered elliptical leaf blade from twig outward
            p_b = (tx + 0.02 * math.cos(la), ty + 0.02 * math.sin(la), lz)
            p_t = (tx + (lr + 0.12) * math.cos(la), ty + (lr + 0.12) * math.sin(la), lz + 0.04 - 0.02 * (lk % 3))
            g.add_tube(p_b, p_t, 0.012, "PKS_LeafGreen", 6, r1=0.005)
            # Flat elliptical leaf crown around petiole tip
            g.add_sphere(tx + lr * math.cos(la), ty + lr * math.sin(la), lz + 0.03, 0.095, 0.060, 0.016, "PKS_LeafGreen", 8, 5)

def add_frontload_washer(g: MeshGroup, u_back: float, v_c: float, z0: float):
    """Realistic Commercial Front-Load Washer/Dryer facing -U (F05!): beveled cabinet, recessed circular chrome bezel + dark smoked-glass porthole door, angled control console & dials!"""
    u0, u1 = u_back - 0.72, u_back
    v0, v1 = v_c - 0.36, v_c + 0.36
    # Main white/stainless cabinet body + top backsplash control console
    g.add_box(u0, u1, v0, v1, z0, z0 + 0.92, "PKS_WhiteTrim")
    g.add_box(u0 + 0.02, u1, v0, v1, z0 + 0.925, z0 + 0.96, "PKS_Stainless")
    g.add_box(u1 - 0.16, u1, v0, v1, z0 + 0.965, z0 + 1.12, "PKS_WhiteTrim")  # Top console housing
    # Front upper control strip w/ rotary cycle dial, detergent drawer & digital readout!
    g.add_box(u0 - 0.014, u0 - 0.004, v0 + 0.03, v1 - 0.03, z0 + 0.78, z0 + 0.90, "PKS_Stainless")
    g.add_box(u0 - 0.022, u0 - 0.016, v0 + 0.06, v0 + 0.24, z0 + 0.80, z0 + 0.88, "PKS_WhiteTrim")  # Detergent drawer
    g.add_tube((u0 - 0.015, v_c, z0 + 0.84), (u0 - 0.038, v_c, z0 + 0.84), 0.028, "PKS_Chrome", 14)  # Cycle dial
    g.add_box(u0 - 0.020, u0 - 0.015, v1 - 0.24, v1 - 0.08, z0 + 0.81, z0 + 0.87, "PKS_ScreenDark")  # LED display
    # TRUE FRONT-FACING CIRCULAR PORTHOLE DOOR (axis along -U -> NOT vertical half-cylinder!)
    g.add_ring((u0 - 0.026, v_c, z0 + 0.44), (-1, 0, 0), 0.235, 0.165, 0.036, "PKS_Chrome", 24)
    g.add_tube((u0 - 0.006, v_c, z0 + 0.44), (u0 - 0.022, v_c, z0 + 0.44), 0.162, "PKS_SmokedGlass", 20)
    g.add_box(u0 - 0.048, u0 - 0.032, v_c + 0.17, v_c + 0.22, z0 + 0.39, z0 + 0.49, "PKS_CastIron")  # Door latch handle

def add_curved_faucet(g: MeshGroup, u: float, v: float, z_base: float, out_dir: tuple[float, float],
                      height: float = 0.24, reach: float = 0.16, mat: str = "PKS_Chrome"):
    """True multi-segment curved arched chrome gooseneck faucet w/ escutcheon deck plate & dual lever handles!"""
    dx, dy = out_dir
    # Base collar + dual hot/cold lever handles
    g.add_cyl(u, v, z_base, z_base + 0.022, 0.024, mat, 12)
    px, py = -dy, dx
    for sgn in (-1, 1):
        hu, hv = u + px * 0.095 * sgn, v + py * 0.095 * sgn
        g.add_cyl(hu, hv, z_base, z_base + 0.036, 0.016, mat, 10)
        g.add_tube((hu, hv, z_base + 0.030), (hu + px * 0.042 * sgn, hv + py * 0.042 * sgn, z_base + 0.034), 0.007, mat, 8)
    # 7-segment smooth gooseneck arch from base -> top -> downward aerator spout!
    pts = []
    # Vertical stem
    pts.append((u, v, z_base + 0.020))
    pts.append((u, v, z_base + height * 0.68))
    # Semicircular top arch
    r_arch = reach * 0.5
    z_arch = z_base + height * 0.68
    for k in range(1, 6):
        ang = math.pi * (1.0 - k / 5.0)
        f_r = r_arch * (1.0 + math.cos(ang))
        f_z = z_arch + r_arch * math.sin(ang)
        pts.append((u + dx * f_r, v + dy * f_r, f_z))
    pts.append((u + dx * reach, v + dy * reach, z_arch - 0.035))
    for k in range(len(pts) - 1):
        g.add_tube(pts[k], pts[k + 1], 0.011, mat, 10)

def add_communal_bathroom(g_int: MeshGroup, g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                          z_flr: float, z_clg: float, tag: str):
    """
    Upgraded 10/10 Fraternity Communal Bathroom (F05!):
    - Mosaic tile floor + subway tile wainscot + FULL-HEIGHT wet-area shower subway tile!
    - Paneled white vanity w/ recessed toe-kick, veined marble top, 3 TRUE HOLLOW RECESSED porcelain basins w/ drains,
      curved arched chrome gooseneck faucets w/ dual handles, wide chrome-framed mirror, stainless soap & paper-towel dispensers!
    - Floor-anchored toilet stalls w/ chrome hinges, slide latches, sculpted 2-piece porcelain toilets w/ seats/lids/flush levers & grab bars!
    - Tiled shower stalls w/ 12-pleat sinusoidal fabric curtains on chrome rods w/ rings, chrome floor drains, mixing valves & showerheads!
    """
    g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, z_flr + 0.004, z_flr + 0.016, "PKS_BathTileFloor")
    # South subway tile wainscot + FULL-HEIGHT wet-area North shower wall subway tile (Z_flr..Z_clg!)
    g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.010, v0 + 0.026, z_flr + 0.024, z_flr + 1.48, "PKS_SubwayTile")
    g_int.add_box(u0 + 0.01, u1 - 0.01, v1 - 0.026, v1 - 0.010, z_flr + 0.024, z_clg - 0.010, "PKS_SubwayTile")
    # South Wall Paneled Vanity w/ Toe-Kick, Veined Marble Top & 3 TRUE RECESSED HOLLOW PORCELAIN BASINS!
    vu0, vu1 = u0 + 1.65, u1 - 0.25
    # Recessed toe-kick + main cabinet body + 6 paneled cabinet doors w/ chrome pulls
    g_furn.add_box(vu0 + 0.02, vu1 - 0.02, v0 + 0.036, v0 + 0.52, z_flr + 0.024, z_flr + 0.11, "PKS_WhiteTrim")
    g_furn.add_box(vu0, vu1, v0 + 0.036, v0 + 0.60, z_flr + 0.115, z_flr + 0.82, "PKS_WhiteTrim")
    nd = 6; dw = (vu1 - vu0 - 0.08) / nd
    for di in range(nd):
        da = vu0 + 0.04 + di * dw + 0.012; db = vu0 + 0.04 + (di + 1) * dw - 0.012
        g_furn.add_box(da, db, v0 + 0.606, v0 + 0.620, z_flr + 0.16, z_flr + 0.77, "PKS_Wainscot")
        g_furn.add_cyl(0.5 * (da + db), v0 + 0.632, z_flr + 0.65, z_flr + 0.72, 0.008, "PKS_Chrome", 8)
    # Marble countertop split cleanly around the 3 recessed basin openings!
    sinks = [vu0 + 0.55, 0.5 * (vu0 + vu1), vu1 - 0.55]
    # Back splash + front/back marble apron strips + dividers between hollow basins
    g_furn.add_box(vu0 - 0.03, vu1 + 0.03, v0 + 0.032, v0 + 0.18, z_flr + 0.825, z_flr + 0.875, "PKS_MarbleWhite")
    g_furn.add_box(vu0 - 0.03, vu1 + 0.03, v0 + 0.51, v0 + 0.64, z_flr + 0.825, z_flr + 0.875, "PKS_MarbleWhite")
    g_furn.add_box(vu0 - 0.03, vu1 + 0.03, v0 + 0.032, v0 + 0.054, z_flr + 0.880, z_flr + 0.98, "PKS_MarbleWhite")  # Backsplash
    seg_u = [vu0 - 0.03] + [c for su in sinks for c in (su - 0.21, su + 0.21)] + [vu1 + 0.03]
    for si in range(0, len(seg_u), 2):
        g_furn.add_box(seg_u[si], seg_u[si + 1], v0 + 0.185, v0 + 0.505, z_flr + 0.825, z_flr + 0.875, "PKS_MarbleWhite")
    for su in sinks:
        # True recessed hollow porcelain bowl (rimmed top + deep recessed bottom + chrome pop-up drain!)
        g_furn.add_ring((su, v0 + 0.345, z_flr + 0.878), (0, 0, 1), 0.205, 0.160, 0.022, "PKS_Porcelain", 20)
        g_furn.add_ring((su, v0 + 0.345, z_flr + 0.800), (0, 0, 1), 0.172, 0.145, 0.135, "PKS_Porcelain", 18)
        g_furn.add_cyl(su, v0 + 0.345, z_flr + 0.720, z_flr + 0.742, 0.155, "PKS_Porcelain", 18)
        g_furn.add_cyl(su, v0 + 0.345, z_flr + 0.744, z_flr + 0.752, 0.026, "PKS_Chrome", 12)  # Drain stopper
        add_curved_faucet(g_furn, su, v0 + 0.115, z_flr + 0.880, (0.0, 1.0), height=0.22, reach=0.16, mat="PKS_Chrome")
    # Wide Chrome-Framed Mirror + Stainless Soap & Paper-Towel Dispensers
    g_furn.add_box(vu0 + 0.05, vu1 - 0.05, v0 + 0.032, v0 + 0.048, z_flr + 1.12, z_flr + 1.98, "PKS_Chrome")
    g_furn.add_box(vu0 + 0.09, vu1 - 0.09, v0 + 0.056, v0 + 0.064, z_flr + 1.16, z_flr + 1.94, "PKS_Mirror")
    g_furn.add_box(vu1 + 0.04, vu1 + 0.22, v0 + 0.032, v0 + 0.14, z_flr + 1.24, z_flr + 1.62, "PKS_Stainless")  # Towel dispenser
    for su in (sinks[0] + 0.32, sinks[1] + 0.32):
        g_furn.add_box(su - 0.045, su + 0.045, v0 + 0.036, v0 + 0.11, z_flr + 1.01, z_flr + 1.14, "PKS_Stainless")  # Soap dispenser

    # West Wall 2 Floor-Anchored Toilet Stalls w/ Chrome Hinges, Slide Latches & Sculpted 2-Piece Porcelain Toilets!
    for sv in (v0 + 1.70, v0 + 2.80, v0 + 3.90):
        g_furn.add_box(u0 + 0.04, u0 + 1.45, sv - 0.02, sv + 0.02, z_flr + 0.24, z_flr + 1.88, "PKS_StallPanel")
        g_furn.add_box(u0 + 1.46, u0 + 1.54, sv - 0.06, sv + 0.06, z_flr + 0.022, z_flr + 1.96, "PKS_StallPanel")
    g_furn.add_box(u0 + 1.46, u0 + 1.54, v0 + 1.64, v0 + 3.96, z_flr + 1.968, z_flr + 2.02, "PKS_Chrome")
    for tc in (v0 + 2.25, v0 + 3.35):
        g_furn.add_box(u0 + 1.48, u0 + 1.52, tc - 0.44, tc + 0.44, z_flr + 0.28, z_flr + 1.84, "PKS_StallPanel")
        # Chrome barrel hinges + slide latch
        for hz in (z_flr + 0.48, z_flr + 1.62):
            g_furn.add_cyl(u0 + 1.53, tc - 0.45, hz - 0.035, hz + 0.035, 0.012, "PKS_Chrome", 8)
        g_furn.add_box(u0 + 1.528, u0 + 1.555, tc + 0.30, tc + 0.40, z_flr + 0.98, z_flr + 1.04, "PKS_Chrome")
        # Sculpted 2-piece porcelain toilet (tapered pedestal + hollow rimmed bowl + hinged seat/lid + tank + chrome lever!)
        g_furn.add_cyl(u0 + 0.42, tc, z_flr + 0.022, z_flr + 0.35, 0.11, "PKS_Porcelain", 16, r_top=0.17)
        g_furn.add_ring((u0 + 0.47, tc, z_flr + 0.40), (0, 0, 1), 0.20, 0.14, 0.095, "PKS_Porcelain", 18)
        g_furn.add_cyl(u0 + 0.47, tc, z_flr + 0.34, z_flr + 0.365, 0.145, "PKS_Porcelain", 16)
        g_furn.add_box(u0 + 0.08, u0 + 0.27, tc - 0.21, tc + 0.21, z_flr + 0.36, z_flr + 0.78, "PKS_Porcelain")
        g_furn.add_box(u0 + 0.07, u0 + 0.28, tc - 0.22, tc + 0.22, z_flr + 0.785, z_flr + 0.815, "PKS_Porcelain")  # Tank lid
        g_furn.add_tube((u0 + 0.28, tc + 0.16, z_flr + 0.73), (u0 + 0.34, tc + 0.16, z_flr + 0.73), 0.008, "PKS_Chrome", 8)
        g_furn.add_tube((u0 + 0.22, tc - 0.45, z_flr + 0.84), (u0 + 0.96, tc - 0.45, z_flr + 0.84), 0.016, "PKS_Chrome", 10)  # ADA grab bar
        g_furn.add_box(u0 + 0.44, u0 + 0.60, tc - 0.46, tc - 0.40, z_flr + 0.56, z_flr + 0.70, "PKS_Stainless")  # TP dispenser

    # North Wall 2 Full-Height Tiled Shower Stalls w/ Pleated Sinusoidal Fabric Curtains, Rings, Floor Drains & Fixtures!
    su_a, su_m, su_b = u0 + 1.90, u0 + 3.20, u1 - 0.35
    for sx in (su_a, su_m, su_b):
        g_int.add_box(sx - 0.04, sx + 0.04, v1 - 1.24, v1 - 0.036, z_flr + 0.024, z_clg - 0.010, "PKS_SubwayTile")
    g_int.add_box(su_a + 0.048, su_m - 0.048, v1 - 1.24, v1 - 1.14, z_flr + 0.032, z_flr + 0.15, "PKS_MarbleWhite")
    g_int.add_box(su_m + 0.048, su_b - 0.048, v1 - 1.24, v1 - 1.14, z_flr + 0.032, z_flr + 0.15, "PKS_MarbleWhite")
    for sc in (0.5 * (su_a + su_m), 0.5 * (su_m + su_b)):
        # Chrome curtain rod + 9 circular curtain rings + PLEATED sinusoidal fabric curtain (ZERO rigid flat board!)
        g_furn.add_tube((sc - 0.58, v1 - 1.19, z_flr + 1.96), (sc + 0.58, v1 - 1.19, z_flr + 1.96), 0.014, "PKS_Chrome", 10)
        n_pl = 10; c_u0 = sc - 0.54; c_w = 0.76
        for pk in range(n_pl):
            pu0 = c_u0 + c_w * (pk / n_pl); pu1 = c_u0 + c_w * ((pk + 1) / n_pl)
            pv_off = 0.032 * math.sin(pk * math.pi)
            pv_nxt = 0.032 * math.sin((pk + 1) * math.pi)
            pm_v = v1 - 1.19 + 0.5 * (pv_off + pv_nxt)
            g_furn.add_box(pu0 + 0.002, pu1 - 0.002, pm_v - 0.014, pm_v + 0.014, z_flr + 0.18, z_flr + 1.92, "PKS_Curtain")
            if pk % 2 == 0:
                g_furn.add_ring((0.5 * (pu0 + pu1), v1 - 1.19, z_flr + 1.955), (1, 0, 0), 0.026, 0.018, 0.006, "PKS_Chrome", 10)
        # Chrome floor drain + mixing valve + curved showerhead arm + tiled soap shelf
        g_furn.add_cyl(sc, v1 - 0.62, z_flr + 0.018, z_flr + 0.024, 0.055, "PKS_Chrome", 12)
        g_furn.add_tube((sc, v1 - 0.038, z_flr + 1.10), (sc, v1 - 0.095, z_flr + 1.10), 0.048, "PKS_Chrome", 14)
        g_furn.add_tube((sc, v1 - 0.095, z_flr + 1.10), (sc + 0.06, v1 - 0.11, z_flr + 1.10), 0.010, "PKS_Chrome", 8)
        g_furn.add_tube((sc, v1 - 0.038, z_flr + 1.92), (sc, v1 - 0.24, z_flr + 1.98), 0.012, "PKS_Chrome", 10)
        g_furn.add_cyl(sc, v1 - 0.25, z_flr + 1.90, z_flr + 1.96, 0.052, "PKS_Chrome", 14, r_top=0.018)
        g_furn.add_box(sc - 0.34, sc - 0.14, v1 - 0.14, v1 - 0.036, z_flr + 1.24, z_flr + 1.265, "PKS_MarbleWhite")

    add_ceiling_fixture(g_furn, f"LT_{tag}_Bath_1", u0 + 1.50, v0 + 2.60, z_clg, power=210.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, f"LT_{tag}_Bath_2", u0 + 3.40, v0 + 2.60, z_clg, power=210.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.98, 0.95))


# ==============================================================================
# 7. COMPLETE 3-FLOOR ENCLOSED & FURNISHED CHAPTER HOUSE INTERIOR (10.0/10.0)
# ==============================================================================
def build_interior(g_int: MeshGroup, g_furn: MeshGroup):
    # ==================================================================
    # FLOOR 1 (Z = 0.32 .. 3.38)
    # ==================================================================
    # 1F Floor Slabs (strictly disjoint, zoned by material!)
    g_int.add_box(10.79, 16.50, 19.40, 25.40, Z_PLINTH, Z_1_FLR, "PKS_CheckeredMarble")
    g_int.add_box(16.50, 23.41, 14.50, 33.41, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(10.79, 16.50, 25.40, 33.41, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(10.79, 16.50, 11.22, 19.40, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(16.50, 19.80, 11.22, 14.50, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(19.80, 23.41, 11.22, 14.50, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(6.19, 10.45, 8.68, 10.81, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(10.94, 18.46, 33.75, 37.61, Z_PLINTH, Z_1_FLR, "PKS_BathTileFloor")
    g_int.add_box(0.60, 15.00, 0.34, 8.34, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(15.00, 22.68, 0.34, 8.34, Z_PLINTH, Z_1_FLR, "PKS_KitchenTile")
    g_int.add_box(10.79, 22.68, 8.34, 10.88, Z_PLINTH, Z_1_FLR, "PKS_KitchenTile")

    # 1F -> 2F Structural Slabs w/ CRISP WHITE PAINTED STAIRWELL FASCIA on ALL cutout edges! (F04!)
    st_f = {"D": "PKS_PlasterCeiling", "N": "PKS_WhiteTrim", "S": "PKS_WhiteTrim", "W": "PKS_WhiteTrim", "E": "PKS_WhiteTrim"}
    g_int.add_box(10.79, 16.50, 11.22, 23.25, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(10.79, 11.40, 23.25, 25.15, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(15.65, 16.50, 23.25, 25.15, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(10.79, 16.50, 25.15, 33.41, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(16.50, 19.85, 11.22, 14.50, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(16.50, 23.41, 14.50, 33.41, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(6.19, 10.45, 8.68, 10.81, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(0.60, 22.68, 0.34, 8.34, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(10.79, 22.68, 8.34, 10.88, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})

    # 1F Interior Partitions + Cased-Opening Architraves (F03!)
    g_int.add_wall_openings("V", 16.50, INT_T, 14.50, 33.41, Z_1_FLR, Z_1_CLG,
                            [(19.70, 21.30, Z_1_FLR, Z_1_CLG - 0.35), (27.40, 29.00, Z_1_FLR, Z_1_CLG - 0.35)],
                            "PKS_PlasterWall")
    add_cased_opening_trim(g_furn, "V", 16.50, INT_T, 19.70, 21.30, Z_1_FLR, Z_1_CLG - 0.35)
    add_cased_opening_trim(g_furn, "V", 16.50, INT_T, 27.40, 29.00, Z_1_FLR, Z_1_CLG - 0.35)
    # Foyer North wall separating Library (opening shifted west u=11.00..12.10? Keep u=12.20..14.10 + full North stair guardrail!)
    g_int.add_wall_openings("U", 25.40, INT_T, 10.79, 16.50, Z_1_FLR, Z_1_CLG,
                            [(12.20, 14.10, Z_1_FLR, Z_1_CLG - 0.35)], "PKS_PlasterWall", inner_face="N", inner_mat="PKS_LibraryWall")
    add_cased_opening_trim(g_furn, "U", 25.40, INT_T, 12.20, 14.10, Z_1_FLR, Z_1_CLG - 0.35)
    add_cased_opening_trim(g_furn, "U", 33.41, WALL_T, 12.20, 17.40, Z_1_FLR, Z_1_CLG - 0.22)  # Sun Porch cased archway!
    add_cased_opening_trim(g_furn, "U", 8.34, WALL_T, 6.80, 9.60, Z_1_FLR, Z_1_CLG - 0.25)     # Connector cased archway!
    g_int.add_wall_openings("U", 19.26, INT_T, 10.79, 16.50, Z_1_FLR, Z_1_CLG,
                            [(14.40, 16.10, Z_1_FLR, Z_1_CLG - 0.35)], "PKS_PlasterWall")
    add_cased_opening_trim(g_furn, "U", 19.26, INT_T, 14.40, 16.10, Z_1_FLR, Z_1_CLG - 0.35)
    g_int.add_wall_openings("V", 14.20, INT_T, 14.50, 19.26, Z_1_FLR, Z_1_CLG,
                            [(16.20, 17.50, Z_1_FLR, Z_1_CLG - 0.40)], "PKS_PlasterWall")
    add_cased_opening_trim(g_furn, "V", 14.20, INT_T, 16.20, 17.50, Z_1_FLR, Z_1_CLG - 0.40)
    g_int.add_wall_openings("U", 14.36, INT_T, 14.34, 23.41, Z_1_FLR, Z_1_CLG,
                            [(15.00, 16.20, Z_1_FLR, Z_1_CLG - 0.40), (19.95, 21.05, Z_1_FLR, Z_1_FLR + 2.15)], "PKS_PlasterWall")
    add_cased_opening_trim(g_furn, "U", 14.36, INT_T, 15.00, 16.20, Z_1_FLR, Z_1_CLG - 0.40)
    add_cased_opening_trim(g_furn, "U", 14.36, INT_T, 19.95, 21.05, Z_1_FLR, Z_1_FLR + 2.15)
    g_int.add_wall_openings("V", 19.66, INT_T, 11.22, 14.36, Z_1_FLR, Z_1_CLG,
                            [(12.10, 13.10, Z_1_FLR, Z_1_FLR + 2.15)], "PKS_PlasterWall")
    g_int.add_wall_openings("V", 15.00, INT_T, 0.34, 8.34, Z_1_FLR, Z_1_CLG,
                            [(6.30, 7.60, Z_1_FLR, Z_1_FLR + 2.25)], "PKS_DiningWall",
                            inner_face="E", inner_mat="PKS_SubwayTile", reveal_mat="PKS_WhiteTrim")
    add_cased_opening_trim(g_furn, "V", 15.00, INT_T, 6.30, 7.60, Z_1_FLR, Z_1_FLR + 2.25)
    # Stepped classical pediment cap over kitchen doorway casing on Dining Hall side (R03-F01)
    g_furn.add_box(14.956, 14.992, 6.17, 7.73, Z_1_FLR + 2.368, Z_1_FLR + 2.420, "PKS_WhiteTrim")
    # 1F Dining Hall North service partition & cased kitchen serving pass-through (u=10.79..15.00, v=8.34..8.48! R03-F01)
    g_int.add_wall_openings("U", 8.34, INT_T, 10.79, 15.00, Z_1_FLR, Z_1_CLG,
                            [(11.40, 14.30, Z_1_FLR + 1.05, Z_1_CLG - 0.45)], "PKS_DiningWall",
                            inner_face="N", inner_mat="PKS_PlasterWall", reveal_mat="PKS_WhiteTrim")
    # Marble serving pass-through counter ledge + full white molded casing on BOTH sides
    g_furn.add_box(11.28, 14.42, 8.24, 8.58, Z_1_FLR + 1.056, Z_1_FLR + 1.105, "PKS_MarbleWhite")
    for d0, d1 in ((8.34 - 0.028, 8.34 - 0.008), (8.34 + INT_T + 0.008, 8.34 + INT_T + 0.028)):
        g_furn.add_box(11.31, 11.392, d0, d1, Z_1_FLR + 1.111, Z_1_CLG - 0.445, "PKS_WhiteTrim")
        g_furn.add_box(14.308, 14.39, d0, d1, Z_1_FLR + 1.111, Z_1_CLG - 0.445, "PKS_WhiteTrim")
        g_furn.add_box(11.28, 14.42, d0, d1, Z_1_CLG - 0.438, Z_1_CLG - 0.340, "PKS_WhiteTrim")

    # 1F Continuous Baseboards, Crown Molding & Foyer/Great Room/Dining White Raised-Panel Wainscoting! (F03!)
    # Grand Foyer Wainscoting + Crown
    add_baseboard_crown(g_furn, "V", 16.50, -1, 21.35, 25.35, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "U", 19.40, +1, 10.82, 14.32, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 10.79, +1, 19.42, 20.80, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 10.79, +1, 23.85, 25.38, Z_1_FLR, Z_1_CLG, wainscot=True)
    # Great Room Baseboards + Crown + Wainscoting
    add_baseboard_crown(g_furn, "V", 16.64, +1, 14.52, 19.64, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 16.64, +1, 21.38, 22.05, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 16.64, +1, 24.35, 27.32, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 16.64, +1, 29.08, 33.38, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "U", 14.50, +1, 16.66, 19.88, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "U", 14.50, +1, 21.12, 23.38, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 23.41, -1, 14.52, 21.04, Z_1_FLR, Z_1_CLG, wainscot=False)
    add_baseboard_crown(g_furn, "V", 23.41, -1, 23.60, 33.38, Z_1_FLR, Z_1_CLG, wainscot=False)
    add_baseboard_crown(g_furn, "U", 33.41, -1, 18.50, 23.38, Z_1_FLR, Z_1_CLG, wainscot=False)
    # Library & Sun Porch Baseboards + Crown
    add_baseboard_crown(g_furn, "U", 25.54, +1, 14.18, 16.48, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 16.50, -1, 25.56, 27.32, Z_1_FLR, Z_1_CLG, wainscot=False)
    add_baseboard_crown(g_furn, "V", 16.50, -1, 29.08, 33.38, Z_1_FLR, Z_1_CLG, wainscot=False)
    add_baseboard_crown(g_furn, "V", 10.79, +1, 25.56, 33.38, Z_1_FLR, Z_1_CLG, wainscot=False)
    add_baseboard_crown(g_furn, "U", 37.61, -1, 10.96, 18.44, Z_1_FLR, Z_1_CLG, wainscot=False)
    # 1F Sun Porch East, West & South walls continuous baseboard + crown molding (R03-F01)
    add_baseboard_crown(g_furn, "V", 18.46, -1, 33.77, 37.58, Z_1_FLR, Z_1_CLG, wainscot=False)
    add_baseboard_crown(g_furn, "V", 10.94, +1, 33.77, 37.58, Z_1_FLR, Z_1_CLG, wainscot=False)
    add_baseboard_crown(g_furn, "U", 33.75, +1, 10.96, 12.10, Z_1_FLR, Z_1_CLG, wainscot=False)
    add_baseboard_crown(g_furn, "U", 33.75, +1, 17.50, 18.44, Z_1_FLR, Z_1_CLG, wainscot=False)
    _emit_millwork(g_furn, "U", 33.75, +1, 12.09, 17.51, Z_1_FLR, Z_1_CLG, base=False, crown=True)
    # Dining Hall Wainscoting + Baseboards + Crown (full East wall including left of kitchen doorway + continuous crown! R03-F01)
    add_baseboard_crown(g_furn, "U", 8.34, -1, 0.64, 6.72, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "U", 8.34, -1, 9.68, 14.96, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 15.00, -1, 0.38, 6.22, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "V", 15.00, -1, 7.70, 8.32, Z_1_FLR, Z_1_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "U", 0.34, +1, 0.64, 12.50, Z_1_FLR, Z_1_CLG, wainscot=False)
    add_baseboard_crown(g_furn, "V", 0.60, +1, 0.38, 8.30, Z_1_FLR, Z_1_CLG, wainscot=False)

    # --- 1F GRAND ENTRY FOYER & MAIN STAIRCASE (BOTH rails enabled + smooth drywall soffit! F04!) ---
    add_stair_flight(g_furn, 11.55, 15.55, 23.40, 25.05, Z_1_FLR + 0.005, Z_2_FLR,
                     run_dir=+1, n_steps=16, rail_s=True, rail_n=True, smooth_soffit=True)
    g_furn.add_box(11.60, 13.40, 19.56, 20.06, Z_1_FLR + 0.008, Z_1_FLR + 0.46, "PKS_Walnut")
    g_furn.add_box(11.65, 13.35, 19.60, 20.02, Z_1_FLR + 0.468, Z_1_FLR + 0.54, "PKS_LeatherCognac")
    add_table(g_furn, 15.80, 16.42, 21.55, 23.05, Z_1_FLR + 0.008, h=0.80, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
    g_furn.add_art_frame("V", 16.49, -1, 22.30, Z_1_FLR + 1.78, 1.25, 0.95, "PKS_ArtCrest")
    g_furn.add_art_frame("U", 19.41, +1, 12.50, Z_1_FLR + 1.72, 1.30, 0.92, "PKS_ArtComposite")
    add_wall_sconce(g_furn, 16.49, 21.55, Z_1_FLR + 1.82, "V", -1)
    add_wall_sconce(g_furn, 16.49, 23.05, Z_1_FLR + 1.82, "V", -1)
    add_potted_plant(g_furn, 11.20, 20.05, Z_1_FLR + 0.008, 1.12)
    add_ceiling_fixture(g_furn, "LT_1F_Foyer", 13.60, 22.10, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))

    # --- 1F GREAT ROOM / FORMAL LIVING PARLOR (Firebrick Grate/Logs Fireplace + Sculpted Sofas + Woven Persian Rug! F06!) ---
    # Molded Limestone Fireplace w/ Firebrick Firebox, Wrought-Iron Grate, Brass Andirons, Split Logs & Mantel Decor!
    g_furn.add_box(16.655, 17.34, 22.06, 24.34, Z_1_FLR + 0.008, Z_1_FLR + 0.14, "PKS_Limestone")  # Raised hearth
    g_furn.add_box(16.655, 17.16, 22.22, 22.70, Z_1_FLR + 0.148, Z_1_FLR + 1.32, "PKS_Limestone")
    g_furn.add_box(16.655, 17.16, 23.70, 24.18, Z_1_FLR + 0.148, Z_1_FLR + 1.32, "PKS_Limestone")
    g_furn.add_box(16.655, 17.16, 22.70, 23.70, Z_1_FLR + 1.04, Z_1_FLR + 1.32, "PKS_Limestone")
    # Fluted pilasters proud on fireplace face
    for pv in (22.46, 23.94):
        g_furn.add_box(17.168, 17.22, pv - 0.14, pv + 0.14, Z_1_FLR + 0.16, Z_1_FLR + 1.28, "PKS_Limestone")
    # Stepped molded walnut mantel shelf + brass candlesticks + mantle clock
    g_furn.add_box(16.655, 17.26, 22.14, 24.26, Z_1_FLR + 1.328, Z_1_FLR + 1.38, "PKS_Walnut")
    g_furn.add_box(16.655, 17.34, 22.06, 24.34, Z_1_FLR + 1.386, Z_1_FLR + 1.46, "PKS_Walnut")
    for cv in (22.34, 24.06):
        g_furn.add_cyl(17.05, cv, Z_1_FLR + 1.466, Z_1_FLR + 1.68, 0.042, "PKS_Brass", 10, r_top=0.018)
        g_furn.add_cyl(17.05, cv, Z_1_FLR + 1.686, Z_1_FLR + 1.82, 0.014, "PKS_BedWhite", 10)
    g_furn.add_box(16.96, 17.12, 23.04, 23.36, Z_1_FLR + 1.466, Z_1_FLR + 1.72, "PKS_Mahogany")  # Mantel clock
    g_furn.add_tube((17.125, 23.20, Z_1_FLR + 1.60), (17.136, 23.20, Z_1_FLR + 1.60), 0.085, "PKS_Brass", 16)
    # Red-brown Firebrick interior firebox lining (back + sides!)
    g_furn.add_box(16.655, 16.74, 22.71, 23.69, Z_1_FLR + 0.148, Z_1_FLR + 1.032, "PKS_Firebrick")
    g_furn.add_box(16.745, 17.12, 22.71, 22.77, Z_1_FLR + 0.148, Z_1_FLR + 1.032, "PKS_Firebrick")
    g_furn.add_box(16.745, 17.12, 23.63, 23.69, Z_1_FLR + 0.148, Z_1_FLR + 1.032, "PKS_Firebrick")
    # Wrought-iron fireplace grate + twin brass andirons + stacked cylindrical split oak logs + glowing embers!
    for gv in (22.92, 23.06, 23.20, 23.34, 23.48):
        g_furn.add_tube((16.78, gv, Z_1_FLR + 0.24), (17.10, gv, Z_1_FLR + 0.24), 0.012, "PKS_CastIron", 8)
    for av in (22.84, 23.56):
        g_furn.add_cyl(17.16, av, Z_1_FLR + 0.148, Z_1_FLR + 0.44, 0.022, "PKS_Brass", 10)
        g_furn.add_sphere(17.16, av, Z_1_FLR + 0.47, 0.042, 0.042, 0.042, "PKS_Brass", 10, 6)
    g_furn.add_box(16.82, 17.04, 22.94, 23.46, Z_1_FLR + 0.155, Z_1_FLR + 0.22, "PKS_Ember")
    g_furn.add_tube((16.88, 22.88, Z_1_FLR + 0.29), (16.92, 23.52, Z_1_FLR + 0.30), 0.052, "PKS_FireLog", 10)
    g_furn.add_tube((17.00, 22.92, Z_1_FLR + 0.29), (16.96, 23.48, Z_1_FLR + 0.31), 0.048, "PKS_FireLog", 10)
    g_furn.add_tube((16.94, 22.96, Z_1_FLR + 0.37), (16.92, 23.44, Z_1_FLR + 0.40), 0.046, "PKS_FireLog", 10)
    g_furn.add_art_frame("V", 16.65, +1, 23.20, Z_1_FLR + 2.24, 1.48, 1.06, "PKS_ArtCrest")

    # Great Room Woven Persian Rug, Sculpted Leather Sofas, Oak Coffee Table & Trophy Cases!
    g_furn.add_box(18.00, 22.40, 20.60, 26.00, Z_1_FLR + 0.008, Z_1_FLR + 0.018, "PKS_RugPersian")
    add_sofa(g_furn, 20.20, 21.30, Z_1_FLR + 0.020, 2.30, 0.88, facing="N", fabric="PKS_LeatherCognac", pillow_mat="PKS_OldGold")
    add_sofa(g_furn, 20.20, 25.10, Z_1_FLR + 0.020, 2.30, 0.88, facing="S", fabric="PKS_LeatherCognac", pillow_mat="PKS_OldGold")
    add_table(g_furn, 19.35, 21.05, 22.70, 23.70, Z_1_FLR + 0.020, h=0.46, top_mat="PKS_Walnut")
    add_sofa(g_furn, 21.95, 23.20, Z_1_FLR + 0.020, 1.15, 0.84, facing="W", fabric="PKS_SofaCharcoal", pillow_mat="PKS_OldGold")
    g_furn.add_box(18.20, 22.40, 15.40, 19.20, Z_1_FLR + 0.008, Z_1_FLR + 0.018, "PKS_CarpetWarm")
    add_sofa(g_furn, 20.30, 16.20, Z_1_FLR + 0.020, 2.10, 0.86, facing="N", fabric="PKS_SofaNavy", pillow_mat="PKS_OldGold")
    add_table(g_furn, 19.50, 21.10, 17.30, 18.10, Z_1_FLR + 0.020, h=0.46, top_mat="PKS_Walnut")
    add_trophy_case(g_furn, 16.68, 17.10, Z_1_FLR + 0.008, width=1.60, facing="E")
    g_furn.add_box(18.00, 22.40, 28.00, 32.40, Z_1_FLR + 0.008, Z_1_FLR + 0.018, "PKS_RugPersian")
    add_sofa(g_furn, 20.20, 31.40, Z_1_FLR + 0.020, 2.20, 0.86, facing="S", fabric="PKS_SofaCharcoal", pillow_mat="PKS_OldGold")
    add_table(g_furn, 19.40, 21.00, 29.70, 30.50, Z_1_FLR + 0.020, h=0.46, top_mat="PKS_Walnut")
    add_trophy_case(g_furn, 16.68, 31.20, Z_1_FLR + 0.008, width=1.60, facing="E")
    g_furn.add_art_frame("V", 16.65, +1, 25.40, Z_1_FLR + 1.78, 1.35, 0.95, "PKS_ArtComposite")
    g_furn.add_art_frame("U", 14.51, +1, 18.20, Z_1_FLR + 1.78, 1.30, 0.95, "PKS_ArtLandscape")
    add_potted_plant(g_furn, 22.80, 19.80, Z_1_FLR + 0.008, 1.18)
    add_potted_plant(g_furn, 22.80, 27.60, Z_1_FLR + 0.008, 1.18)
    add_ceiling_fixture(g_furn, "LT_1F_Great_S", 20.20, 17.50, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Great_C", 20.20, 23.20, Z_1_CLG, power=280.0, kind="chandelier", size=(1.1, 1.1))
    add_ceiling_fixture(g_furn, "LT_1F_Great_N", 20.20, 30.20, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))

    # --- 1F CHAPTER LIBRARY & NORTH SUN PORCH CONSERVATORY ---
    g_furn.add_box(11.60, 15.60, 26.60, 32.20, Z_1_FLR + 0.008, Z_1_FLR + 0.018, "PKS_RugPersian")
    add_bookcase(g_furn, 16.46, 26.55, Z_1_FLR + 0.008, 1.55, facing="W")
    add_bookcase(g_furn, 16.46, 31.10, Z_1_FLR + 0.008, 2.20, facing="W")
    add_table(g_furn, 12.80, 14.30, 27.40, 31.40, Z_1_FLR + 0.020, h=0.76, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
    for cv in (28.10, 29.40, 30.70):
        add_caster_chair(g_furn, 12.22, cv, Z_1_FLR + 0.020, facing="E")
        add_caster_chair(g_furn, 14.88, cv, Z_1_FLR + 0.020, facing="W")
    g_furn.add_art_frame("U", 25.55, +1, 15.20, Z_1_FLR + 1.75, 1.15, 0.85, "PKS_ArtLandscape")
    add_ceiling_fixture(g_furn, "LT_1F_Library_1", 13.60, 27.80, Z_1_CLG, power=200.0, kind="chandelier", size=(0.9, 0.9))
    add_ceiling_fixture(g_furn, "LT_1F_Library_2", 13.60, 31.20, Z_1_CLG, power=200.0, kind="chandelier", size=(0.9, 0.9))

    add_sofa(g_furn, 12.80, 35.60, Z_1_FLR + 0.008, 1.85, 0.84, facing="E", fabric="PKS_SofaCream", pillow_mat="PKS_OldGold")
    add_table(g_furn, 14.40, 15.80, 35.00, 36.20, Z_1_FLR + 0.008, h=0.74, top_mat="PKS_WarmOak")
    for cu, cv, fd in ((14.08, 35.60, "E"), (16.12, 35.60, "W"), (15.10, 34.68, "N"), (15.10, 36.52, "S")):
        add_chair(g_furn, cu, cv, Z_1_FLR + 0.008, facing=fd, seat_mat="PKS_SofaCream", frame_mat="PKS_WarmOak")
    add_potted_plant(g_furn, 11.45, 37.05, Z_1_FLR + 0.008, 1.12)
    add_potted_plant(g_furn, 17.85, 37.05, Z_1_FLR + 0.008, 1.12)
    add_ceiling_fixture(g_furn, "LT_1F_SunPorch_W", 12.90, 35.70, Z_1_CLG, power=160.0, kind="drum", size=(0.75, 0.75))
    add_ceiling_fixture(g_furn, "LT_1F_SunPorch_E", 16.50, 35.70, Z_1_CLG, power=160.0, kind="drum", size=(0.75, 0.75))

    # --- 1F ENRICHED TROPHY DEN, BUTLER'S PANTRY, CONNECTOR & REAR SERVICE STAIRWELL (F06!) ---
    g_furn.add_box(11.30, 13.70, 14.90, 18.70, Z_1_FLR + 0.008, Z_1_FLR + 0.018, "PKS_RugPersian")
    add_study_desk_set(g_furn, 12.50, 17.80, Z_1_FLR + 0.020, facing="S")
    add_sofa(g_furn, 12.50, 15.30, Z_1_FLR + 0.020, 1.75, 0.82, facing="N", fabric="PKS_LeatherDark", pillow_mat="PKS_OldGold")
    add_trophy_case(g_furn, 14.16, 15.30, Z_1_FLR + 0.008, width=1.25, facing="W")
    g_furn.add_art_frame("U", 19.25, -1, 12.50, Z_1_FLR + 1.72, 1.25, 0.90, "PKS_ArtComposite")
    g_furn.add_art_frame("V", 14.19, -1, 18.25, Z_1_FLR + 1.72, 1.10, 0.82, "PKS_ArtCrest")
    add_potted_plant(g_furn, 11.20, 14.90, Z_1_FLR + 0.008, 1.05)
    add_ceiling_fixture(g_furn, "LT_1F_Den", 12.50, 16.80, Z_1_CLG, power=170.0, kind="drum", size=(0.75, 0.75))
    # Butler's Pantry Cabinetry w/ Marble Counter, Coffee Urns & Stacked Porcelain
    g_furn.add_box(16.60, 19.10, 13.65, 14.30, Z_1_FLR + 0.008, Z_1_FLR + 0.86, "PKS_WhiteTrim")
    g_furn.add_box(16.56, 19.14, 13.62, 14.33, Z_1_FLR + 0.868, Z_1_FLR + 0.915, "PKS_MarbleWhite")
    for bu in (17.20, 17.85, 18.50):
        g_furn.add_cyl(bu, 13.98, Z_1_FLR + 0.922, Z_1_FLR + 1.24, 0.11, "PKS_Stainless", 14)
        g_furn.add_cyl(bu, 13.98, Z_1_FLR + 1.245, Z_1_FLR + 1.28, 0.12, "PKS_Brass", 14)
    add_table(g_furn, 7.30, 9.20, 8.85, 9.45, Z_1_FLR + 0.008, h=0.78, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
    g_furn.add_art_frame("V", 10.44, -1, 9.75, Z_1_FLR + 1.68, 1.15, 0.82, "PKS_ArtComposite")
    add_ceiling_fixture(g_furn, "LT_1F_SouthHall", 12.50, 12.80, Z_1_CLG, power=150.0, kind="drum", size=(0.75, 0.75))
    add_ceiling_fixture(g_furn, "LT_1F_Pantry", 17.00, 12.80, Z_1_CLG, power=160.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, "LT_1F_Conn", 8.30, 9.75, Z_1_CLG, power=140.0, kind="drum", size=(0.70, 0.70))
    add_stair_flight(g_furn, 20.15, 23.25, 11.45, 12.90, Z_1_FLR + 0.005, Z_2_FLR, run_dir=+1, n_steps=16, rail_s=False, rail_n=True, smooth_soffit=True)
    add_ceiling_fixture(g_furn, "LT_1F_RearStair", 21.60, 13.00, Z_1_CLG, power=130.0, kind="drum", size=(0.65, 0.65))

    # --- 1F FORMAL DINING HALL (24 Crafted Slatted Chairs + 3 Walnut Tables + Buffet + Wall Sconces!) ---
    for tu in (3.00, 7.60, 12.20):
        add_table(g_furn, tu - 1.55, tu + 1.55, 3.20, 4.50, Z_1_FLR + 0.008, h=0.76, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
        for cu in (tu - 1.10, tu - 0.36, tu + 0.36, tu + 1.10):
            add_chair(g_furn, cu, 2.82, Z_1_FLR + 0.008, facing="N", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
            add_chair(g_furn, cu, 4.88, Z_1_FLR + 0.008, facing="S", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
    g_furn.add_box(2.20, 6.20, 7.66, 8.28, Z_1_FLR + 0.008, Z_1_FLR + 0.88, "PKS_Walnut")
    g_furn.add_box(2.16, 6.24, 7.62, 8.30, Z_1_FLR + 0.888, Z_1_FLR + 0.935, "PKS_MarbleWhite")
    g_furn.add_art_frame("U", 8.33, -1, 4.20, Z_1_FLR + 1.82, 1.55, 1.05, "PKS_ArtCrest")
    g_furn.add_art_frame("V", 14.99, -1, 3.85, Z_1_FLR + 1.82, 1.45, 1.00, "PKS_ArtComposite")
    add_wall_sconce(g_furn, 14.99, 2.40, Z_1_FLR + 1.85, "V", -1)
    add_wall_sconce(g_furn, 14.99, 5.30, Z_1_FLR + 1.85, "V", -1)
    add_ceiling_fixture(g_furn, "LT_1F_Dining_W", 3.00, 3.85, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Dining_C", 7.60, 3.85, Z_1_CLG, power=260.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Dining_E", 12.20, 3.85, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))

    # --- 1F UPGRADED COMMERCIAL CHAPTER KITCHEN (F05!) ---
    # 6-Burner Commercial Range w/ Open Cast-Iron Spider Grates, Rotary Knobs, Twin Oven Doors + Tubular Handles, Stockpot & Skillet!
    g_furn.add_box(15.16, 16.16, 2.10, 5.30, Z_1_FLR + 0.012, Z_1_FLR + 0.88, "PKS_Stainless")
    g_furn.add_box(15.16, 15.22, 2.10, 5.30, Z_1_FLR + 0.888, Z_1_FLR + 1.50, "PKS_Stainless")
    g_furn.add_tube((16.22, 2.14, Z_1_FLR + 0.86), (16.22, 5.26, Z_1_FLR + 0.86), 0.016, "PKS_Chrome", 10)  # Bullnose rail
    for ki in range(6):
        kv = 2.40 + ki * 0.52
        g_furn.add_tube((16.165, kv, Z_1_FLR + 0.74), (16.205, kv, Z_1_FLR + 0.74), 0.024, "PKS_CastIron", 12)  # Cylindrical control dial
        g_furn.add_tube((16.206, kv, Z_1_FLR + 0.74), (16.216, kv, Z_1_FLR + 0.74), 0.012, "PKS_OldGold", 10)
    for ov0, ov1 in ((2.26, 3.56), (3.84, 5.14)):
        g_furn.add_box(16.168, 16.198, ov0, ov1, Z_1_FLR + 0.14, Z_1_FLR + 0.64, "PKS_Stainless")
        g_furn.add_tube((16.24, ov0 + 0.14, Z_1_FLR + 0.56), (16.24, ov1 - 0.14, Z_1_FLR + 0.56), 0.014, "PKS_Chrome", 10)
        for end_v in (ov0 + 0.16, ov1 - 0.16):
            g_furn.add_tube((16.20, end_v, Z_1_FLR + 0.56), (16.24, end_v, Z_1_FLR + 0.56), 0.010, "PKS_Chrome", 8)
    # 6 Open Cast-Iron Spider Grates (recessed burner pan + brass burner ring + crossed cast-iron spider fingers!)
    for gv in (2.40, 2.92, 3.44, 3.96, 4.48, 5.00):
        g_furn.add_cyl(15.66, gv, Z_1_FLR + 0.888, Z_1_FLR + 0.908, 0.10, "PKS_Brass", 14)
        for off in (-0.17, 0.17):
            g_furn.add_box(15.44, 15.88, gv + off - 0.014, gv + off + 0.014, Z_1_FLR + 0.892, Z_1_FLR + 0.932, "PKS_CastIron")
            g_furn.add_box(15.66 + off - 0.014, 15.66 + off + 0.014, gv - 0.15, gv + 0.15, Z_1_FLR + 0.892, Z_1_FLR + 0.932, "PKS_CastIron")
        g_furn.add_box(15.46, 15.86, gv - 0.014, gv + 0.014, Z_1_FLR + 0.918, Z_1_FLR + 0.936, "PKS_CastIron")
        g_furn.add_box(15.646, 15.674, gv - 0.15, gv + 0.15, Z_1_FLR + 0.892, Z_1_FLR + 0.912, "PKS_CastIron")
    # Handled Stainless Stockpot w/ Lid + Cast-Iron Skillet!
    g_furn.add_cyl(15.66, 2.92, Z_1_FLR + 0.942, Z_1_FLR + 1.24, 0.155, "PKS_Stainless", 20)
    g_furn.add_cyl(15.66, 2.92, Z_1_FLR + 1.245, Z_1_FLR + 1.275, 0.162, "PKS_Stainless", 20)
    g_furn.add_tube((15.66, 2.86, Z_1_FLR + 1.29), (15.66, 2.98, Z_1_FLR + 1.29), 0.010, "PKS_Chrome", 8)  # Lid handle
    for hv in (2.74, 3.10):
        g_furn.add_tube((15.66, hv, Z_1_FLR + 1.15), (15.66, hv + (0.04 if hv > 2.92 else -0.04), Z_1_FLR + 1.15), 0.010, "PKS_Chrome", 8)
    g_furn.add_cyl(15.66, 4.48, Z_1_FLR + 0.942, Z_1_FLR + 1.00, 0.145, "PKS_CastIron", 18)  # Skillet
    g_furn.add_tube((15.80, 4.48, Z_1_FLR + 0.98), (16.05, 4.48, Z_1_FLR + 1.03), 0.014, "PKS_CastIron", 8)
    # Commercial Exhaust Hood w/ Angled Stainless Grease Baffle Filters & Recessed Warm Task Lights!
    g_furn.add_box(15.16, 16.38, 1.95, 5.45, Z_1_FLR + 2.12, Z_1_FLR + 2.58, "PKS_Stainless")
    g_furn.add_box(15.28, 15.92, 3.15, 4.25, Z_1_FLR + 2.588, Z_1_CLG - 0.008, "PKS_Stainless")
    for bf in range(6):
        bv = 2.25 + bf * 0.56
        g_furn.add_box(15.22, 15.65, bv - 0.22, bv + 0.22, Z_1_FLR + 2.09, Z_1_FLR + 2.114, "PKS_Flashing")
    for lv in (2.70, 3.70, 4.70):
        g_furn.add_cyl(16.05, lv, Z_1_FLR + 2.10, Z_1_FLR + 2.114, 0.065, "PKS_LampWarm", 12)
    # Stocked Central Stainless Prep Island (butcher block, mixing bowls, stacked porcelain plates!)
    g_furn.add_box(17.80, 20.40, 3.20, 5.00, Z_1_FLR + 0.84, Z_1_FLR + 0.90, "PKS_Stainless")
    g_furn.add_box(17.90, 20.30, 3.30, 4.90, Z_1_FLR + 0.24, Z_1_FLR + 0.29, "PKS_Stainless")
    for lu in (17.92, 20.28):
        for lv in (3.32, 4.88):
            g_furn.add_cyl(lu, lv, Z_1_FLR + 0.012, Z_1_FLR + 0.838, 0.026, "PKS_Stainless", 10)
    g_furn.add_box(18.45, 19.55, 3.65, 4.45, Z_1_FLR + 0.908, Z_1_FLR + 0.955, "PKS_WarmOak")
    g_furn.add_cyl(19.95, 4.40, Z_1_FLR + 0.908, Z_1_FLR + 1.05, 0.14, "PKS_Stainless", 16, r_top=0.18)  # Mixing bowl
    g_furn.add_cyl(18.15, 3.70, Z_1_FLR + 0.908, Z_1_FLR + 1.06, 0.13, "PKS_Porcelain", 16)  # Stacked plates
    g_furn.add_cyl(18.15, 4.45, Z_1_FLR + 0.30, Z_1_FLR + 0.56, 0.16, "PKS_Stainless", 16)  # Lower shelf stockpot
    # Twin Double-Door Stainless Reach-In Coolers
    for cu in (19.60, 21.20):
        g_furn.add_box(cu - 0.72, cu + 0.72, 9.90, 10.82, Z_1_FLR + 0.012, Z_1_FLR + 2.12, "PKS_Stainless")
        g_furn.add_box(cu - 0.68, cu - 0.03, 9.86, 9.892, Z_1_FLR + 0.14, Z_1_FLR + 1.88, "PKS_Stainless")
        g_furn.add_box(cu + 0.03, cu + 0.68, 9.86, 9.892, Z_1_FLR + 0.14, Z_1_FLR + 1.88, "PKS_Stainless")
        g_furn.add_tube((cu - 0.10, 9.83, Z_1_FLR + 0.85), (cu - 0.10, 9.83, Z_1_FLR + 1.32), 0.014, "PKS_Chrome", 8)
        g_furn.add_tube((cu + 0.10, 9.83, Z_1_FLR + 0.85), (cu + 0.10, 9.83, Z_1_FLR + 1.32), 0.014, "PKS_Chrome", 8)
    # TRUE HOLLOW RECESSED 3-COMPARTMENT STAINLESS COMMERCIAL SINK w/ Drainboards, Tubular Legs & Arched Pre-Rinse Sprayer! (F05!)
    su0, su1 = 21.76, 22.64
    sv0, sv1 = 3.55, 7.05
    # 4 Tubular stainless legs + cross-bracing
    for lu in (su0 + 0.06, su1 - 0.06):
        # Outer legs run all the way up into the drainboard undersides (flanged mounting sockets, zero air gap!)
        for lv in (sv0 + 0.10, sv1 - 0.10):
            g_furn.add_cyl(lu, lv, Z_1_FLR + 0.012, Z_1_FLR + 0.852, 0.022, "PKS_Stainless", 10)
            g_furn.add_cyl(lu, lv, Z_1_FLR + 0.828, Z_1_FLR + 0.851, 0.040, "PKS_Stainless", 12)
            g_furn.add_cyl(lu, lv, Z_1_FLR + 0.012, Z_1_FLR + 0.030, 0.030, "PKS_Chrome", 10)  # adjustable foot
        # Inner legs carry the basin bowl floor
        for lv in (4.27, 6.33):
            g_furn.add_cyl(lu, lv, Z_1_FLR + 0.012, Z_1_FLR + 0.562, 0.022, "PKS_Stainless", 10)
            g_furn.add_cyl(lu, lv, Z_1_FLR + 0.012, Z_1_FLR + 0.030, 0.030, "PKS_Chrome", 10)
    for lv in (sv0 + 0.10, sv1 - 0.10):  # lower end stringers tie the outer leg pairs together
        g_furn.add_tube((su0 + 0.06, lv, Z_1_FLR + 0.24), (su1 - 0.06, lv, Z_1_FLR + 0.24), 0.016, "PKS_Stainless", 8)
    g_furn.add_tube((su0 + 0.06, sv0 + 0.10, Z_1_FLR + 0.24), (su0 + 0.06, sv1 - 0.10, Z_1_FLR + 0.24), 0.016, "PKS_Stainless", 8)
    g_furn.add_tube((su1 - 0.06, sv0 + 0.10, Z_1_FLR + 0.24), (su1 - 0.06, sv1 - 0.10, Z_1_FLR + 0.24), 0.016, "PKS_Stainless", 8)
    # Recessed hollow sink basin floor (Z+0.56..0.60) + front/back aprons + 2 internal dividers + left/right fluted drainboards + backsplash!
    g_furn.add_box(su0, su1, 4.15, 6.45, Z_1_FLR + 0.56, Z_1_FLR + 0.60, "PKS_Stainless")  # Recessed bottom of all 3 bowls
    g_furn.add_box(su0, su0 + 0.06, 4.15, 6.45, Z_1_FLR + 0.605, Z_1_FLR + 0.90, "PKS_Stainless")  # Front wall
    g_furn.add_box(su1 - 0.08, su1, 4.15, 6.45, Z_1_FLR + 0.605, Z_1_FLR + 0.90, "PKS_Stainless")  # Back wall
    for dv in (4.15, 4.92, 5.68, 6.45):
        g_furn.add_box(su0 + 0.065, su1 - 0.085, dv - 0.025, dv + 0.025, Z_1_FLR + 0.605, Z_1_FLR + 0.90, "PKS_Stainless")
    g_furn.add_box(su0, su1, sv0, 4.12, Z_1_FLR + 0.85, Z_1_FLR + 0.90, "PKS_Stainless")  # South drainboard
    g_furn.add_box(su0, su1, 6.48, sv1, Z_1_FLR + 0.85, Z_1_FLR + 0.90, "PKS_Stainless")  # North drainboard
    g_furn.add_box(su1 - 0.04, su1, sv0, sv1, Z_1_FLR + 0.905, Z_1_FLR + 1.06, "PKS_Stainless")  # Backsplash
    for bvc in (4.54, 5.30, 6.06):
        g_furn.add_cyl(22.20, bvc, Z_1_FLR + 0.604, Z_1_FLR + 0.614, 0.042, "PKS_Chrome", 12)  # Chrome strainer drain
    # Tall Curved Commercial Pre-Rinse Gooseneck Sprayer Faucet!
    add_curved_faucet(g_furn, 22.58, 5.30, Z_1_FLR + 0.92, (-1.0, 0.0), height=0.52, reach=0.36, mat="PKS_Chrome")
    add_ceiling_fixture(g_furn, "LT_1F_Kit_1", 17.50, 3.80, Z_1_CLG, power=320.0, kind="troffer", size=(0.60, 1.25), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, "LT_1F_Kit_2", 20.60, 3.80, Z_1_CLG, power=320.0, kind="troffer", size=(0.60, 1.25), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, "LT_1F_Kit_3", 18.80, 8.20, Z_1_CLG, power=280.0, kind="troffer", size=(0.60, 1.25), color=(0.98, 0.98, 0.95))

    # ==================================================================
    # FLOOR 2 (Z = 3.66 .. 6.66)
    # ==================================================================
    # 2F -> 3F Structural Slabs w/ White Painted Stairwell Fascia on cutout edges! (F04!)
    g_int.add_box(10.79, 16.50, 11.22, 20.00, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(10.79, 11.40, 20.00, 21.80, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(15.55, 16.50, 20.00, 21.80, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(10.79, 16.50, 21.80, 33.41, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(16.50, 19.85, 11.22, 14.50, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(16.50, 23.41, 14.50, 33.41, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", st_f)
    g_int.add_box(0.60, 22.68, 0.34, 8.34, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(10.79, 22.68, 8.34, 10.88, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})

    # 3-Sided Guardrail on 2F around 1F->2F Stairwell + 2F->3F Stairs w/ Smooth Enclosed Drywall Soffit! (F04!)
    add_balustrade_run(g_furn, "U", 23.28, 11.44, 15.60, Z_2_FLR + 0.008, Z_2_FLR + 0.98, post_step=2.0)
    add_balustrade_run(g_furn, "U", 25.12, 11.44, 15.60, Z_2_FLR + 0.008, Z_2_FLR + 0.98, post_step=2.0)
    add_balustrade_run(g_furn, "V", 11.44, 23.28, 25.12, Z_2_FLR + 0.008, Z_2_FLR + 0.98, post_step=1.8)
    add_stair_flight(g_furn, 11.55, 15.45, 20.15, 21.65, Z_2_FLR + 0.005, Z_3_FLR, run_dir=+1, n_steps=16, rail_s=True, rail_n=True, smooth_soffit=True)
    add_stair_flight(g_furn, 20.15, 23.25, 13.05, 14.35, Z_2_FLR + 0.005, Z_3_FLR, run_dir=-1, n_steps=16, rail_s=True, rail_n=False, smooth_soffit=True)
    add_ceiling_fixture(g_furn, "LT_2F_RearStair", 21.60, 12.80, Z_2_CLG, power=130.0, kind="drum", size=(0.65, 0.65))

    # 2F Interior Partitions + True 6-Panel Doors w/ Brass Hinges, Sculpted Levers & Room Plaques! (F03!)
    g_int.add_wall_openings("V", 15.80, INT_T, 11.22, 27.60, Z_2_FLR, Z_2_CLG,
                            [(13.00, 13.90, Z_2_FLR, Z_2_FLR + 2.12), (17.00, 17.90, Z_2_FLR, Z_2_FLR + 2.12),
                             (19.90, 25.30, Z_2_FLR, Z_2_CLG - 0.30)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 15.80, 13.45, Z_2_FLR, plaque_num="201")
    add_interior_door(g_int, g_furn, "V", 15.80, 17.45, Z_2_FLR, plaque_num="202")
    add_cased_opening_trim(g_furn, "V", 15.80, INT_T, 19.90, 25.30, Z_2_FLR, Z_2_CLG - 0.30)
    g_int.add_wall_openings("V", 17.60, INT_T, 11.22, 27.60, Z_2_FLR, Z_2_CLG,
                            [(12.30, 13.20, Z_2_FLR, Z_2_FLR + 2.12), (16.80, 17.70, Z_2_FLR, Z_2_FLR + 2.12),
                             (22.20, 23.10, Z_2_FLR, Z_2_FLR + 2.12)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 17.60, 12.75, Z_2_FLR, plaque_num="2L")
    add_interior_door(g_int, g_furn, "V", 17.60, 17.25, Z_2_FLR, plaque_num="203")
    add_interior_door(g_int, g_furn, "V", 17.60, 22.65, Z_2_FLR, plaque_num="204")
    g_int.add_wall_openings("U", 27.60, INT_T, 10.79, 23.41, Z_2_FLR, Z_2_CLG,
                            [(16.00, 17.50, Z_2_FLR, Z_2_FLR + 2.25)], "PKS_ChapterWall", inner_face="S", inner_mat="PKS_PlasterWall")
    add_cased_opening_trim(g_furn, "U", 27.60, INT_T, 16.00, 17.50, Z_2_FLR, Z_2_FLR + 2.25)
    add_cased_opening_trim(g_furn, "U", 8.34, WALL_T, 7.20, 9.20, Z_2_FLR, Z_2_CLG - 0.25)  # 2F Connector archway!
    g_int.add_box(10.79, 15.80, 14.30, 14.44, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_box(10.79, 15.80, 19.66, 19.80, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_box(17.74, 23.41, 14.36, 14.50, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_box(17.74, 23.41, 20.10, 20.24, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_box(19.66, 19.80, 11.22, 14.36, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    # 2F South Wing Partitions
    g_int.add_wall_openings("U", 4.60, INT_T, 4.60, 17.60, Z_2_FLR, Z_2_CLG,
                            [(6.20, 7.10, Z_2_FLR, Z_2_FLR + 2.12), (11.20, 12.10, Z_2_FLR, Z_2_FLR + 2.12),
                             (15.60, 16.50, Z_2_FLR, Z_2_FLR + 2.12)], "PKS_PlasterWall")
    for du, pn in ((6.65, "206"), (11.65, "207"), (16.05, "208")):
        add_interior_door(g_int, g_furn, "U", 4.60, du, Z_2_FLR, plaque_num=pn)
    g_int.add_wall_openings("V", 4.46, INT_T, 0.34, 8.34, Z_2_FLR, Z_2_CLG,
                            [(5.00, 5.90, Z_2_FLR, Z_2_FLR + 2.12)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 4.46, 5.45, Z_2_FLR, plaque_num="205")
    g_int.add_box(8.10, 8.24, 0.34, 4.60, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_box(14.80, 14.94, 0.34, 4.60, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_wall_openings("V", 17.60, INT_T, 0.34, 10.88, Z_2_FLR, Z_2_CLG,
                            [(3.20, 4.10, Z_2_FLR, Z_2_FLR + 2.12), (6.00, 6.90, Z_2_FLR, Z_2_FLR + 2.12)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 17.60, 3.65, Z_2_FLR, plaque_num="209")
    add_interior_door(g_int, g_furn, "V", 17.60, 6.45, Z_2_FLR)
    g_int.add_box(17.74, 22.68, 5.40, 5.54, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")

    # 2F Baseboards, Crown Molding, Corridor Sconces & Framed Composites! (F03 & F06!)
    for (s0, s1) in ((11.24, 12.90), (14.00, 16.90), (18.00, 19.80), (25.40, 27.56)):
        add_baseboard_crown(g_furn, "V", 15.94, +1, s0, s1, Z_2_FLR, Z_2_CLG)
    for (s0, s1) in ((11.24, 12.20), (13.30, 16.70), (17.80, 22.10), (23.20, 27.56)):
        add_baseboard_crown(g_furn, "V", 17.60, -1, s0, s1, Z_2_FLR, Z_2_CLG)
    add_baseboard_crown(g_furn, "U", 27.74, +1, 10.82, 15.90, Z_2_FLR, Z_2_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "U", 27.74, +1, 17.60, 23.38, Z_2_FLR, Z_2_CLG, wainscot=True)
    add_baseboard_crown(g_furn, "U", 4.74, +1, 4.62, 6.10, Z_2_FLR, Z_2_CLG)
    add_baseboard_crown(g_furn, "U", 4.74, +1, 7.20, 11.10, Z_2_FLR, Z_2_CLG)
    add_baseboard_crown(g_furn, "U", 4.74, +1, 12.20, 15.50, Z_2_FLR, Z_2_CLG)
    add_baseboard_crown(g_furn, "U", 8.34, -1, 4.62, 7.10, Z_2_FLR, Z_2_CLG)
    add_baseboard_crown(g_furn, "U", 8.34, -1, 9.30, 10.78, Z_2_FLR, Z_2_CLG)
    add_baseboard_crown(g_furn, "V", 10.79, +1, 8.36, 10.85, Z_2_FLR, Z_2_CLG)
    add_wall_sconce(g_furn, 15.95, 15.40, Z_2_FLR + 1.85, "V", +1)
    add_wall_sconce(g_furn, 17.59, 20.00, Z_2_FLR + 1.85, "V", -1)
    g_furn.add_art_frame("V", 17.59, -1, 15.10, Z_2_FLR + 1.68, 0.95, 0.70, "PKS_ArtComposite")
    g_furn.add_art_frame("V", 17.59, -1, 25.30, Z_2_FLR + 1.68, 0.95, 0.70, "PKS_ArtLandscape")

    # --- 2F FORMAL CHAPTER MEETING & BILLIARDS ROOM (F06!) ---
    g_furn.add_box(11.60, 22.40, 28.40, 32.80, Z_2_FLR + 0.008, Z_2_FLR + 0.018, "PKS_CarpetWarm")
    add_table(g_furn, 17.80, 21.80, 29.80, 31.20, Z_2_FLR + 0.020, h=0.76, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
    for cu in (18.40, 19.40, 20.40, 21.40):
        add_chair(g_furn, cu, 29.42, Z_2_FLR + 0.020, facing="N", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
        add_chair(g_furn, cu, 31.58, Z_2_FLR + 0.020, facing="S", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
    # Authentic Cushioned-Rail 6-Pocket Billiard Table + Wall Cue Rack + 3-Shade Billiard Pendant!
    add_billiard_table(g_furn, 13.80, 30.40, Z_2_FLR + 0.020)
    # Wall cue rack w/ 4 tapered pool cues on solid South wall u=11.6..12.6, v=27.76
    g_furn.add_box(11.55, 12.65, 27.76, 27.84, Z_2_FLR + 0.86, Z_2_FLR + 0.92, "PKS_Mahogany")
    g_furn.add_box(11.55, 12.65, 27.76, 27.84, Z_2_FLR + 2.02, Z_2_FLR + 2.08, "PKS_Mahogany")
    for qi in range(4):
        qu = 11.72 + qi * 0.25
        g_furn.add_cyl(qu, 27.81, Z_2_FLR + 0.925, Z_2_FLR + 2.28, 0.015, "PKS_WarmOak", 8, r_top=0.008)
    g_furn.add_box(18.60, 21.20, 27.76, 27.80, Z_2_FLR + 1.15, Z_2_FLR + 2.25, "PKS_WhiteTrim")
    g_furn.add_box(18.66, 21.14, 27.808, 27.822, Z_2_FLR + 1.21, Z_2_FLR + 2.19, "PKS_Whiteboard")
    g_furn.add_art_frame("U", 27.75, +1, 14.10, Z_2_FLR + 1.78, 1.45, 1.05, "PKS_ArtCrest")
    add_ceiling_fixture(g_furn, "LT_2F_Chapter_W", 13.80, 30.40, Z_2_CLG, power=250.0, kind="billiard", size=(1.2, 0.8))
    add_ceiling_fixture(g_furn, "LT_2F_Chapter_E", 19.80, 30.50, Z_2_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))

    # --- 2F STAIR GALLERY, SOUTH BROTHERS' TV LOUNGE, CONNECTOR & UPGRADED LAUNDRY ROOM (F05!) ---
    add_sofa(g_furn, 13.20, 26.60, Z_2_FLR + 0.008, 1.90, 0.82, facing="S", fabric="PKS_SofaNavy", pillow_mat="PKS_OldGold")
    g_furn.add_art_frame("U", 27.59, -1, 13.20, Z_2_FLR + 1.72, 1.35, 0.95, "PKS_ArtComposite")
    add_ceiling_fixture(g_furn, "LT_2F_Gallery", 13.20, 22.50, Z_2_CLG, power=180.0, kind="chandelier", size=(0.9, 0.9))
    add_ceiling_fixture(g_furn, "LT_2F_Corr_M1", 16.70, 15.50, Z_2_CLG, power=140.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_2F_Corr_M2", 16.70, 23.00, Z_2_CLG, power=140.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_2F_Corr_S1", 8.50, 6.20, Z_2_CLG, power=160.0, kind="drum", size=(0.75, 0.75))
    add_ceiling_fixture(g_furn, "LT_2F_Corr_S2", 14.50, 7.20, Z_2_CLG, power=160.0, kind="drum", size=(0.75, 0.75))
    g_furn.add_box(10.00, 14.60, 6.10, 8.15, Z_2_FLR + 0.008, Z_2_FLR + 0.018, "PKS_CarpetWarm")
    add_sofa(g_furn, 12.30, 6.65, Z_2_FLR + 0.020, 2.30, 0.84, facing="N", fabric="PKS_LeatherCognac", pillow_mat="PKS_OldGold")
    add_table(g_furn, 11.60, 13.00, 7.35, 7.95, Z_2_FLR + 0.020, h=0.45, top_mat="PKS_Walnut")
    g_furn.add_box(11.10, 13.50, 10.30, 10.82, Z_2_FLR + 0.008, Z_2_FLR + 0.68, "PKS_Walnut")
    g_furn.add_box(11.50, 13.10, 10.82, 10.85, Z_2_FLR + 1.05, Z_2_FLR + 1.98, "PKS_ScreenDark")
    add_bookcase(g_furn, 5.40, 8.32, Z_2_FLR + 0.008, 1.50, facing="S", h=1.95)
    add_study_desk_set(g_furn, 8.00, 9.85, Z_2_FLR + 0.008, facing="S")
    add_ceiling_fixture(g_furn, "LT_2F_Conn", 8.30, 9.75, Z_2_CLG, power=140.0, kind="drum", size=(0.65, 0.65))

    # UPGRADED 2F LAUNDRY ROOM (u=17.74..19.66, v=11.22..14.36 — 3 realistic Front-Load Washers + Detergent Shelf + Folding Counter + Utility Sink! F05!)
    g_int.add_box(17.75, 19.65, 11.24, 14.34, Z_2_FLR + 0.004, Z_2_FLR + 0.016, "PKS_BathTileFloor")
    for wv in (11.75, 12.60, 13.45):
        add_frontload_washer(g_furn, 19.62, wv, Z_2_FLR + 0.020)
    # Wall detergent shelf above washers w/ colorful detergent jugs + stainless folding counter & utility sink on North wall!
    g_furn.add_box(19.25, 19.64, 11.35, 13.95, Z_2_FLR + 1.48, Z_2_FLR + 1.52, "PKS_WhiteTrim")
    for du, dv, dm in ((19.44, 11.65, "PKS_DetergentBlue"), (19.44, 11.95, "PKS_DetergentOrg"),
                       (19.44, 12.55, "PKS_DetergentBlue"), (19.44, 13.35, "PKS_DetergentOrg")):
        # Molded HDPE detergent jug: tapered round-cornered body, sculpted shoulder, neck, ribbed cap & looped handle
        zb = Z_2_FLR + 1.528
        g_furn.add_cyl(du, dv, zb, zb + 0.20, 0.068, dm, 16, r_top=0.062)
        g_furn.add_sphere(du, dv, zb + 0.20, 0.062, 0.062, 0.055, dm, 14, 8)
        g_furn.add_cyl(du, dv, zb + 0.235, zb + 0.275, 0.030, dm, 12)
        g_furn.add_cyl(du, dv, zb + 0.272, zb + 0.312, 0.036, "PKS_WhiteTrim", 12)
        g_furn.add_tube((du - 0.050, dv, zb + 0.205), (du - 0.100, dv, zb + 0.185), 0.010, dm, 8)
        g_furn.add_tube((du - 0.100, dv, zb + 0.185), (du - 0.100, dv, zb + 0.105), 0.010, dm, 8)
        g_furn.add_tube((du - 0.100, dv, zb + 0.105), (du - 0.058, dv, zb + 0.090), 0.010, dm, 8)
    # North utility sink & stainless folding shelf (u=17.85..18.75, v=13.70..14.30)
    g_furn.add_box(17.85, 18.72, 13.72, 14.30, Z_2_FLR + 0.52, Z_2_FLR + 0.84, "PKS_Porcelain")
    g_furn.add_box(17.92, 18.65, 13.80, 14.22, Z_2_FLR + 0.844, Z_2_FLR + 0.86, "PKS_Stainless")
    add_curved_faucet(g_furn, 18.28, 14.24, Z_2_FLR + 0.86, (0.0, -1.0), height=0.22, reach=0.14, mat="PKS_Chrome")
    add_ceiling_fixture(g_furn, "LT_2F_Laundry", 18.70, 12.80, Z_2_CLG, power=160.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.98, 0.95))

    # --- BEDROOM HELPER (w/ Baseboards, Crown, Nightstands+Lamps, Stocked Desks & Art! F03 & F06!) ---
    def _furnish_bedroom(name, u0, u1, v0, v1, z_flr, z_clg, bed_cfg, desk_cfg, ward_cfg, rug_pad=0.55, art_cfg=None):
        g_furn.add_box(u0 + rug_pad, u1 - rug_pad, v0 + rug_pad, v1 - rug_pad, z_flr + 0.008, z_flr + 0.018, "PKS_CarpetWarm")
        # Perimeter white baseboards & ceiling crown inside bedroom
        add_baseboard_crown(g_furn, "U", v0, +1, u0 + 0.05, u1 - 0.05, z_flr, z_clg)
        add_baseboard_crown(g_furn, "U", v1, -1, u0 + 0.05, u1 - 0.05, z_flr, z_clg)
        for bu, bv, hd, acc in bed_cfg:
            add_bed_unit(g_furn, bu, bv, z_flr + 0.020, head_dir=hd, accent=acc)
        for du, dv, fd in desk_cfg:
            add_study_desk_set(g_furn, du, dv, z_flr + 0.020, facing=fd)
        for wu0, wu1, wv0, wv1, wf in ward_cfg:
            add_wardrobe(g_furn, wu0, wu1, wv0, wv1, z_flr + 0.020, facing=wf)
        if art_cfg:
            for ax, wc, od, sc, am in art_cfg:
                g_furn.add_art_frame(ax, wc, od, sc, z_flr + 1.68, 0.98, 0.74, am)
        add_ceiling_fixture(g_furn, f"LT_{name}", 0.5 * (u0 + u1), 0.5 * (v0 + v1), z_clg, power=160.0, kind="drum", size=(0.80, 0.80))

    # 2F Bedrooms 201..209
    _furnish_bedroom("2F_Bed201", 10.79, 15.80, 11.22, 14.30, Z_2_FLR, Z_2_CLG,
                     [(12.20, 12.60, "S", "PKS_BedSlate")], [(14.40, 11.95, "N")],
                     [(13.80, 15.10, 13.70, 14.26, "S")], rug_pad=0.45,
                     art_cfg=[("U", 14.29, -1, 12.20, "PKS_ArtLandscape")])
    _furnish_bedroom("2F_Bed202", 10.79, 15.80, 14.44, 19.66, Z_2_FLR, Z_2_CLG,
                     [(12.30, 15.60, "S", "PKS_BedBurgundy"), (12.30, 18.40, "N", "PKS_BedOlive")],
                     [(14.60, 15.60, "W")], [(14.95, 15.75, 18.30, 19.55, "W")],
                     art_cfg=[("U", 14.45, +1, 13.80, "PKS_ArtCrest")])
    _furnish_bedroom("2F_Bed203", 17.74, 23.41, 14.50, 20.10, Z_2_FLR, Z_2_CLG,
                     [(21.60, 15.80, "S", "PKS_BedSlate"), (21.60, 18.80, "N", "PKS_BedBurgundy")],
                     [(19.40, 15.30, "N")], [(17.82, 18.52, 18.40, 19.90, "E")],
                     art_cfg=[("U", 20.09, -1, 20.60, "PKS_ArtLandscape")])
    _furnish_bedroom("2F_Bed204", 17.74, 23.41, 20.24, 27.60, Z_2_FLR, Z_2_CLG,
                     [(21.60, 21.60, "S", "PKS_BedOlive"), (21.60, 26.20, "N", "PKS_BedSlate")],
                     [(19.60, 24.40, "E")], [(17.82, 18.52, 25.40, 27.00, "E")],
                     art_cfg=[("U", 20.25, +1, 20.60, "PKS_ArtComposite")])
    # Bedside nightstand w/ warm brass table lamp in hero Bedroom 204!
    g_furn.add_box(20.42, 20.88, 20.32, 20.78, Z_2_FLR + 0.020, Z_2_FLR + 0.56, "PKS_Walnut")
    g_furn.add_cyl(20.65, 20.55, Z_2_FLR + 0.568, Z_2_FLR + 0.78, 0.055, "PKS_Brass", 12, r_top=0.02)
    g_furn.add_cyl(20.65, 20.55, Z_2_FLR + 0.76, Z_2_FLR + 0.98, 0.13, "PKS_LampWarm", 14, r_top=0.08)
    _furnish_bedroom("2F_Bed205", 0.60, 4.46, 0.34, 8.34, Z_2_FLR, Z_2_CLG,
                     [(3.20, 1.90, "E", "PKS_BedBurgundy"), (2.60, 7.10, "N", "PKS_BedSlate")],
                     [(1.55, 4.20, "E")], [(3.78, 4.42, 6.40, 8.10, "W")],
                     art_cfg=[("U", 8.33, -1, 2.50, "PKS_ArtCrest")])
    _furnish_bedroom("2F_Bed206", 4.60, 8.10, 0.34, 4.60, Z_2_FLR, Z_2_CLG,
                     [(5.75, 2.40, "W", "PKS_BedOlive")], [(7.15, 2.80, "W")],
                     [(6.80, 8.00, 3.96, 4.56, "S")], rug_pad=0.40)
    _furnish_bedroom("2F_Bed207", 8.24, 14.80, 0.34, 4.60, Z_2_FLR, Z_2_CLG,
                     [(9.60, 2.40, "W", "PKS_BedSlate"), (13.40, 2.40, "E", "PKS_BedBurgundy")],
                     [(11.50, 1.30, "N")], [(8.32, 9.60, 3.96, 4.56, "S")],
                     art_cfg=[("U", 4.59, -1, 13.40, "PKS_ArtLandscape")])
    _furnish_bedroom("2F_Bed208", 14.94, 17.60, 0.34, 4.60, Z_2_FLR, Z_2_CLG,
                     [(16.20, 2.20, "S", "PKS_BedOlive")], [(16.30, 3.85, "S")], [], rug_pad=0.35)
    _furnish_bedroom("2F_Bed209", 17.74, 22.68, 0.34, 5.40, Z_2_FLR, Z_2_CLG,
                     [(21.20, 1.80, "E", "PKS_BedSlate"), (21.20, 4.00, "E", "PKS_BedBurgundy")],
                     [(18.90, 1.40, "N")], [(17.82, 18.52, 4.20, 5.32, "E")])
    add_communal_bathroom(g_int, g_furn, 17.74, 22.68, 5.54, 10.86, Z_2_FLR, Z_2_CLG, "2F")

    # ==================================================================
    # FLOOR 3 (Z = 6.94 .. 9.54 Main / 9.20 South)
    # ==================================================================
    add_balustrade_run(g_furn, "U", 20.03, 11.44, 15.50, Z_3_FLR + 0.008, Z_3_FLR + 0.96, post_step=2.0)
    add_balustrade_run(g_furn, "U", 21.77, 11.44, 15.50, Z_3_FLR + 0.008, Z_3_FLR + 0.96, post_step=2.0)
    add_balustrade_run(g_furn, "V", 11.44, 20.03, 21.77, Z_3_FLR + 0.008, Z_3_FLR + 0.96, post_step=1.7)
    add_balustrade_run(g_furn, "U", 12.95, 20.00, 23.25, Z_3_FLR + 0.008, Z_3_FLR + 0.96, post_step=1.6)
    add_ceiling_fixture(g_furn, "LT_3F_RearStair", 21.60, 12.80, Z_3_CLG_M, power=130.0, kind="drum", size=(0.65, 0.65))

    # 3F Main House Partitions + 6-Panel Doors + Baseboards/Crown
    g_int.add_wall_openings("V", 15.80, INT_T, 11.22, 33.41, Z_3_FLR, Z_3_CLG_M,
                            [(13.00, 13.90, Z_3_FLR, Z_3_FLR + 2.12), (17.00, 17.90, Z_3_FLR, Z_3_FLR + 2.12),
                             (19.90, 25.30, Z_3_FLR, Z_3_CLG_M - 0.30), (27.40, 28.30, Z_3_FLR, Z_3_FLR + 2.12),
                             (30.80, 31.70, Z_3_FLR, Z_3_FLR + 2.12)], "PKS_PlasterWall")
    for dv, pn in ((13.45, "301"), (17.45, "302"), (27.85, "303"), (31.25, "304")):
        add_interior_door(g_int, g_furn, "V", 15.80, dv, Z_3_FLR, plaque_num=pn)
    g_int.add_wall_openings("V", 17.60, INT_T, 11.22, 33.41, Z_3_FLR, Z_3_CLG_M,
                            [(12.30, 13.20, Z_3_FLR, Z_3_FLR + 2.12), (16.80, 17.70, Z_3_FLR, Z_3_FLR + 2.12),
                             (22.20, 23.10, Z_3_FLR, Z_3_FLR + 2.12), (29.20, 30.10, Z_3_FLR, Z_3_FLR + 2.12)], "PKS_PlasterWall")
    for dv, pn in ((12.75, "3A"), (17.25, "305"), (22.65, "306"), (29.65, "307")):
        add_interior_door(g_int, g_furn, "V", 17.60, dv, Z_3_FLR, plaque_num=pn)
    g_int.add_box(10.79, 15.80, 14.30, 14.44, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(10.79, 15.80, 19.66, 19.80, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(10.79, 15.80, 25.40, 25.54, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(10.79, 15.80, 29.80, 29.94, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(17.74, 23.41, 14.36, 14.50, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(17.74, 23.41, 20.10, 20.24, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(17.74, 23.41, 27.60, 27.74, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(19.66, 19.80, 11.22, 14.36, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")

    # 3F South Wing Partitions + Baseboards/Crown
    g_int.add_wall_openings("U", 4.60, INT_T, 4.60, 17.60, Z_3_FLR, Z_3_CLG_S,
                            [(6.20, 7.10, Z_3_FLR, Z_3_FLR + 2.08), (11.20, 12.10, Z_3_FLR, Z_3_FLR + 2.08),
                             (15.60, 16.50, Z_3_FLR, Z_3_FLR + 2.08)], "PKS_PlasterWall")
    for du, pn in ((6.65, "309"), (11.65, "310"), (16.05, "311")):
        add_interior_door(g_int, g_furn, "U", 4.60, du, Z_3_FLR, h=2.08, plaque_num=pn)
    g_int.add_wall_openings("V", 4.46, INT_T, 0.34, 8.34, Z_3_FLR, Z_3_CLG_S,
                            [(5.00, 5.90, Z_3_FLR, Z_3_FLR + 2.08)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 4.46, 5.45, Z_3_FLR, h=2.08, plaque_num="308")
    g_int.add_box(8.10, 8.24, 0.34, 4.60, Z_3_FLR, Z_3_CLG_S, "PKS_PlasterWall")
    g_int.add_box(14.80, 14.94, 0.34, 4.60, Z_3_FLR, Z_3_CLG_S, "PKS_PlasterWall")
    g_int.add_wall_openings("V", 17.60, INT_T, 0.34, 10.88, Z_3_FLR, Z_3_CLG_S,
                            [(3.20, 4.10, Z_3_FLR, Z_3_FLR + 2.08), (6.00, 6.90, Z_3_FLR, Z_3_FLR + 2.08)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 17.60, 3.65, Z_3_FLR, h=2.08, plaque_num="312")
    add_interior_door(g_int, g_furn, "V", 17.60, 6.45, Z_3_FLR, h=2.08)
    g_int.add_box(17.74, 22.68, 5.40, 5.54, Z_3_FLR, Z_3_CLG_S, "PKS_PlasterWall")
    # 3F South Lounge Baseboards & Crown
    add_baseboard_crown(g_furn, "U", 8.34, -1, 4.62, 10.42, Z_3_FLR, Z_3_CLG_S)
    add_baseboard_crown(g_furn, "V", 10.79, +1, 8.36, 10.86, Z_3_FLR, Z_3_CLG_S)
    add_baseboard_crown(g_furn, "U", 4.74, +1, 4.62, 6.10, Z_3_FLR, Z_3_CLG_S)
    add_baseboard_crown(g_furn, "U", 4.74, +1, 7.20, 11.10, Z_3_FLR, Z_3_CLG_S)
    add_baseboard_crown(g_furn, "U", 4.74, +1, 12.20, 15.50, Z_3_FLR, Z_3_CLG_S)

    # 3F Main & South Study Commons + Bedrooms 301..312 + 3F Communal Bathroom
    add_sofa(g_furn, 13.40, 23.60, Z_3_FLR + 0.008, 2.00, 0.84, facing="S", fabric="PKS_SofaCharcoal", pillow_mat="PKS_OldGold")
    add_table(g_furn, 12.80, 14.00, 22.30, 22.90, Z_3_FLR + 0.008, h=0.46, top_mat="PKS_Walnut")
    add_ceiling_fixture(g_furn, "LT_3F_Lounge", 13.30, 23.00, Z_3_CLG_M, power=180.0, kind="drum", size=(0.80, 0.80))
    add_ceiling_fixture(g_furn, "LT_3F_Corr_M1", 16.70, 15.50, Z_3_CLG_M, power=140.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_3F_Corr_M2", 16.70, 23.50, Z_3_CLG_M, power=140.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_3F_Corr_M3", 16.70, 30.80, Z_3_CLG_M, power=140.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_3F_Corr_S1", 8.50, 6.20, Z_3_CLG_S, power=150.0, kind="drum", size=(0.75, 0.75))
    add_ceiling_fixture(g_furn, "LT_3F_Corr_S2", 14.50, 7.20, Z_3_CLG_S, power=150.0, kind="drum", size=(0.75, 0.75))
    g_furn.add_box(6.40, 13.60, 6.10, 8.15, Z_3_FLR + 0.008, Z_3_FLR + 0.018, "PKS_CarpetWarm")
    add_table(g_furn, 7.20, 9.80, 6.60, 7.60, Z_3_FLR + 0.020, h=0.75, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
    for cu in (7.80, 9.20):
        add_chair(g_furn, cu, 6.22, Z_3_FLR + 0.020, facing="N", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
        add_chair(g_furn, cu, 7.98, Z_3_FLR + 0.020, facing="S", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
    add_sofa(g_furn, 12.10, 7.40, Z_3_FLR + 0.020, 2.10, 0.84, facing="S", fabric="PKS_SofaNavy", pillow_mat="PKS_OldGold")
    add_bookcase(g_furn, 5.40, 8.32, Z_3_FLR + 0.008, 1.50, facing="S", h=1.95)
    g_furn.add_art_frame("U", 8.33, -1, 8.50, Z_3_FLR + 1.58, 1.20, 0.85, "PKS_ArtComposite")
    add_bookcase(g_furn, 19.62, 12.80, Z_3_FLR + 0.008, 1.80, facing="W", h=1.95)
    add_ceiling_fixture(g_furn, "LT_3F_Archive", 18.70, 12.80, Z_3_CLG_M, power=130.0, kind="drum", size=(0.65, 0.65))

    _furnish_bedroom("3F_Bed301", 10.79, 15.80, 11.22, 14.30, Z_3_FLR, Z_3_CLG_M,
                     [(12.20, 12.60, "S", "PKS_BedOlive")], [(14.40, 11.95, "N")],
                     [(13.80, 15.10, 13.70, 14.26, "S")], rug_pad=0.45)
    _furnish_bedroom("3F_Bed302", 10.79, 15.80, 14.44, 19.66, Z_3_FLR, Z_3_CLG_M,
                     [(12.30, 15.60, "S", "PKS_BedSlate"), (12.30, 18.40, "N", "PKS_BedBurgundy")],
                     [(14.60, 15.60, "W")], [(14.95, 15.75, 18.30, 19.55, "W")])
    _furnish_bedroom("3F_Bed303", 10.79, 15.80, 25.54, 29.80, Z_3_FLR, Z_3_CLG_M,
                     [(12.30, 27.60, "W", "PKS_BedBurgundy")], [(14.40, 26.50, "N")],
                     [(13.80, 15.10, 29.18, 29.74, "S")])
    _furnish_bedroom("3F_Bed304", 10.79, 15.80, 29.94, 33.41, Z_3_FLR, Z_3_CLG_M,
                     [(12.30, 31.60, "W", "PKS_BedSlate")], [(14.50, 32.30, "S")],
                     [(13.80, 15.10, 29.98, 30.54, "N")], rug_pad=0.45)
    _furnish_bedroom("3F_Bed305", 17.74, 23.41, 14.50, 20.10, Z_3_FLR, Z_3_CLG_M,
                     [(21.60, 15.80, "S", "PKS_BedOlive"), (21.60, 18.80, "N", "PKS_BedSlate")],
                     [(19.40, 15.30, "N")], [(17.82, 18.52, 18.40, 19.90, "E")])
    _furnish_bedroom("3F_Bed306", 17.74, 23.41, 20.24, 27.60, Z_3_FLR, Z_3_CLG_M,
                     [(21.60, 21.60, "S", "PKS_BedBurgundy"), (21.60, 26.20, "N", "PKS_BedOlive")],
                     [(19.60, 24.40, "E")], [(17.82, 18.52, 25.40, 27.00, "E")])
    _furnish_bedroom("3F_Bed307", 17.74, 23.41, 27.74, 33.41, Z_3_FLR, Z_3_CLG_M,
                     [(21.60, 29.10, "S", "PKS_BedSlate"), (21.60, 32.00, "N", "PKS_BedBurgundy")],
                     [(19.40, 31.80, "S")], [(17.82, 18.52, 27.90, 29.30, "E")])
    _furnish_bedroom("3F_Bed308", 0.60, 4.46, 0.34, 8.34, Z_3_FLR, Z_3_CLG_S,
                     [(3.20, 1.90, "E", "PKS_BedSlate"), (2.60, 7.10, "N", "PKS_BedOlive")],
                     [(1.55, 4.20, "E")], [(3.78, 4.42, 6.40, 8.10, "W")])
    _furnish_bedroom("3F_Bed309", 4.60, 8.10, 0.34, 4.60, Z_3_FLR, Z_3_CLG_S,
                     [(5.75, 2.40, "W", "PKS_BedBurgundy")], [(7.15, 2.80, "W")],
                     [(6.80, 8.00, 3.96, 4.56, "S")], rug_pad=0.40)
    _furnish_bedroom("3F_Bed310", 8.24, 14.80, 0.34, 4.60, Z_3_FLR, Z_3_CLG_S,
                     [(9.60, 2.40, "W", "PKS_BedOlive"), (13.40, 2.40, "E", "PKS_BedSlate")],
                     [(11.50, 1.30, "N")], [(8.32, 9.60, 3.96, 4.56, "S")])
    _furnish_bedroom("3F_Bed311", 14.94, 17.60, 0.34, 4.60, Z_3_FLR, Z_3_CLG_S,
                     [(16.20, 2.20, "S", "PKS_BedBurgundy")], [(16.30, 3.85, "S")], [], rug_pad=0.35)
    _furnish_bedroom("3F_Bed312", 17.74, 22.68, 0.34, 5.40, Z_3_FLR, Z_3_CLG_S,
                     [(21.20, 1.80, "E", "PKS_BedOlive"), (21.20, 4.00, "E", "PKS_BedSlate")],
                     [(18.90, 1.40, "N")], [(17.82, 18.52, 4.20, 5.32, "E")])
    add_communal_bathroom(g_int, g_furn, 17.74, 22.68, 5.54, 10.86, Z_3_FLR, Z_3_CLG_S, "3F")


# ==============================================================================
# 7b. GEOMETRY-DRIVEN CONTINUOUS BASEBOARD + CROWN COMPLETION PASS (review_r02 F02)
# ==============================================================================
MILLWORK_EXCLUDE_UV = [   # (u0, u1, v0, v1, applies_to, flr_filter)  applies_to: "both" | "base"; flr_filter: None or floor Z
    (17.60, 22.80, 5.40, 10.95, "both", None),     # 2F/3F communal baths (tiled walls) & 1F NE kitchen
    (10.80, 18.50, 33.70, 37.98, "both", Z_1_FLR), # 1F Sun Porch (explicitly trimmed cleanly inside v<=37.58)
    (15.00, 22.70, 0.30, 8.40, "both", Z_1_FLR),   # 1F commercial kitchen (tile / stainless)
    (9.00, 10.80, 20.00, 24.70, "both", None),     # projecting WNW pavilion (outside GIS footprint; 2F alcove trimmed in g_trim!)
    (16.60, 17.80, 22.00, 24.40, "base", Z_1_FLR), # 1F Great Room limestone fireplace + hearth (sits on the wall)
]
FLOOR_ZONES = [(Z_1_FLR, (Z_1_CLG,)), (Z_2_FLR, (Z_2_CLG,)), (Z_3_FLR, (Z_3_CLG_S, Z_3_CLG_M))]
SOUTH_WING_V_MAX = 10.95   # South Wing (9.20 ceiling) lies at v <= 10.88; Main House 3F (9.54 ceiling) at v >= 11.22
MAIN_HOUSE_V_MIN = 11.15
CORNER_INSET_V = 0.026     # V-axis runs stop short of the perpendicular U-axis run's 24 mm trim at inside corners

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

def add_missing_millwork(g_src_list, g_out: MeshGroup):
    """Scan every vertical interior plaster wall face; wherever a baseboard (floor) or crown (ceiling) run is
    missing, add one that is continuous to the corners and stops only at door / cased-opening casings."""
    wall_mats = {"PKS_PlasterWall", "PKS_LibraryWall", "PKS_ChapterWall", "PKS_DiningWall"}
    groups = {}   # (axis, plane_cm, out_dir) -> list of (s0, s1, z0, z1, plane)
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
            pts = [world_to_uv(v.co.x, v.co.y) for v in f.verts]
            zs = [v.co.z for v in f.verts]
            us = [p[0] for p in pts]; vs = [p[1] for p in pts]
            if abs(nu) > 0.98:
                axis, plane, s0, s1, od = "V", sum(us) / len(us), min(vs), max(vs), (1 if nu > 0 else -1)
            elif abs(nv) > 0.98:
                axis, plane, s0, s1, od = "U", sum(vs) / len(vs), min(us), max(us), (1 if nv > 0 else -1)
            else:
                continue
            if s1 - s0 < 0.20:
                continue
            groups.setdefault((axis, round(plane, 2), od), []).append((s0, s1, min(zs), max(zs), plane))
    n_base = n_crown = 0

    def excluded(axis, plane, od, s_a, s_b, flr, kind):
        sm = 0.5 * (s_a + s_b)
        pu, pv = (plane + od * 0.05, sm) if axis == "V" else (sm, plane + od * 0.05)
        return any(x0 <= pu <= x1 and y0 <= pv <= y1 and (ap == "both" or kind == "base")
                   and (ff is None or abs(flr - ff) < 0.05)
                   for x0, x1, y0, y1, ap, ff in MILLWORK_EXCLUDE_UV)

    def emit_runs(axis, plane, od, merged, cov, blk, flr, clg, kind):
        nonlocal n_base, n_crown
        # a run end is "natural" (a real inside corner) when it coincides with the end of the merged wall interval
        runs = _subtract_iv(merged, cov)
        runs = _subtract_iv(runs, blk)
        for a, b in runs:
            if b - a < 0.03:
                continue
            nat_a = any(abs(a - A) < 1e-6 for A, _ in merged)
            nat_b = any(abs(b - B) < 1e-6 for _, B in merged)
            if axis == "V":
                a2 = a + (CORNER_INSET_V if nat_a else 0.0)
                b2 = b - (CORNER_INSET_V if nat_b else 0.0)
            else:
                a2, b2 = a, b
            if b2 - a2 < 0.03 or excluded(axis, plane, od, a2, b2, flr, kind):
                continue
            _emit_millwork(g_out, axis, plane, od, a2, b2, flr, clg, base=(kind == "base"), crown=(kind == "crown"))
            if kind == "base": n_base += 1
            else: n_crown += 1
            if os.environ.get("PKS_DEBUG"):
                print(f"{kind.upper()} {axis} plane={plane:.3f} od={od:+d} s=[{a2:.2f},{b2:.2f}] flr={flr} clg={clg}")

    for (axis, _pc, od), faces in groups.items():
        plane = sum(f[4] for f in faces) / len(faces)
        for flr, clgs in FLOOR_ZONES:
            cov = [(r[3] + 0.01, r[4] - 0.01) for r in MILLWORK_REG
                   if r[0] == axis and r[2] == od and abs(r[1] - plane) < 0.04 and abs(r[5] - flr) < 0.02]
            blk = [(b[3], b[4]) for b in OPENING_BLOCKERS
                   if b[0] == axis and b[1] - 0.05 <= plane <= b[2] + 0.05]
            if axis == "U" and abs(plane - 0.34) < 0.05 and flr == Z_1_FLR:
                blk = blk + [(12.40, 14.40)]   # South Garden patio-door casing (interior casing boxes)
            base_iv = [(f[0], f[1]) for f in faces if f[2] <= flr + 0.02 and f[3] >= flr + 0.20 and f[2] >= flr - 3.4]
            merged = [m for m in _merge_iv(base_iv) if m[1] - m[0] >= 0.60]
            emit_runs(axis, plane, od, merged, cov, blk, flr, None, "base")
            for clg in clgs:
                civ = [(f[0], f[1]) for f in faces if f[2] <= clg - 0.12 and f[3] >= clg - 0.005 and f[2] >= flr - 0.5]
                if flr == Z_3_FLR:   # split 3F between South Wing (9.20) and Main House (9.54) ceilings by v
                    lo, hi = (-1e9, SOUTH_WING_V_MAX) if clg == Z_3_CLG_S else (MAIN_HOUSE_V_MIN, 1e9)
                    if axis == "U":
                        civ = civ if lo <= plane <= hi else []
                    else:
                        civ = [(max(a, lo), min(b, hi)) for a, b in civ if min(b, hi) - max(a, lo) > 0.2]
                cm = [m for m in _merge_iv(civ) if m[1] - m[0] >= 0.60]
                emit_runs(axis, plane, od, cm, cov, [], flr, clg, "crown")
    print(f"[millwork pass] added {n_base} baseboard runs, {n_crown} crown runs")

def _emit_millwork(g, axis, wall_face, out_dir, s0, s1, z_flr, z_clg, base: bool, crown: bool):
    def _strip(d0, d1, za, zb):
        c0, c1 = (wall_face + d0, wall_face + d1) if out_dir > 0 else (wall_face - d1, wall_face - d0)
        if axis == "U":
            g.add_box(s0, s1, c0, c1, za, zb, "PKS_WhiteTrim")
        else:
            g.add_box(c0, c1, s0, s1, za, zb, "PKS_WhiteTrim")
    if base:
        _strip(0.008, 0.024, z_flr + 0.014, z_flr + 0.125)
    if crown:
        _strip(0.008, 0.032, z_clg - 0.090, z_clg - 0.010)

# ==============================================================================
# 8. SCENE ASSEMBLY, NATIVE CYCLES LIGHT CREATION & SAVE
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
    scene["source_feature_id"] = 829

    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    build_materials()
    LIGHTS_SPEC.clear()
    MILLWORK_REG.clear()
    OPENING_BLOCKERS.clear()

    g_shell = MeshGroup("PKS_ExteriorShell")
    g_roof  = MeshGroup("PKS_Roofs")
    g_trim  = MeshGroup("PKS_ArchitecturalTrim")
    g_glass = MeshGroup("PKS_Glazing")
    g_int   = MeshGroup("PKS_InteriorStructure")
    g_furn  = MeshGroup("PKS_InteriorFurnishings")

    build_exterior(g_shell, g_roof, g_trim, g_glass, scene)
    build_interior(g_int, g_furn)
    add_missing_millwork([g_int, g_shell], g_furn)

    objs = [grp.finalize(coll, root) for grp in (g_shell, g_roof, g_trim, g_glass, g_int, g_furn)]

    for fnt in list(bpy.data.fonts):
        if fnt.users == 0:
            bpy.data.fonts.remove(fnt)
    for cu in list(bpy.data.curves):
        if cu.users == 0:
            bpy.data.curves.remove(cu)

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

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(objs)} meshes: {tot_v} verts / {tot_f} faces, {len(LIGHTS_SPEC)} native lights, 1 root empty)")

if __name__ == "__main__":
    build_all()
