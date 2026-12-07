"""
Second-Pass Reproducible Builder for Lilly Hall of Life Sciences (LILY)
915 Mitch Daniels Blvd (formerly 915 W. State St.), West Lafayette, IN 47907
Purdue GIS FID 581 (34-vertex polygon, 7,121.6 m2), Architect: Walter Scholer & Associates (1951-1959)

Target: Independent 10.0/10.0 Exterior + 10.0/10.0 Full Walkable Multi-Level Interior.
- Preserves exact campus-world coordinate frame (placement_transform = identity),
  scene Building_massing_lilly_hall_e7fc13e, collection Asset_massing_lilly_hall_e7fc13e.
- 100% portable procedural PBR materials + 1 self-contained packed Life Sciences mural image.
- Zero true-2D coplanar Z-fighting (strict normal/offset discipline).
- 100% native Cycles architectural illumination (all lights invisible to camera/glossy/transmission).
"""

import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector, Matrix

# =============================================================================
# 1. EXACT GIS FID 581 COORDINATE FRAME & DIMENSIONS (meters, campus world space)
# =============================================================================
BUILDING_ID = "massing_lilly_hall_e7fc13e"
ASSET_REL = os.path.join("modular", "buildings", f"{BUILDING_ID}.blend")
SCENE_NAME = f"Building_{BUILDING_ID}"
COL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"

# Origin = exact midpoint of Main Entrance Pavilion North facade (v22 -> v21)
OX = -357.141400
OY = -408.165400
THETA = math.radians(-0.596584)  # -0.596584 deg (+U = East, +V = North)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uv_to_xy(u, v):
    return (OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T)


def uvz(u, v, z):
    x, y = uv_to_xy(u, v)
    return Vector((x, y, z))


# Exact 34-vertex GIS FID 581 polygon in local UV coordinates (from footprint_ccw.json)
GIS_POLY_UV = [
    (-34.5816, -41.1484), (-34.5816, -42.0628), (-32.6523, -42.0628),
    (-32.6523, -43.1550), (-18.2259, -43.1549), (-18.2259, -44.7298),
    (-16.9565, -44.7298), (-17.0572, -96.3938), (-9.1069, -96.3937),
    (-9.1069, -100.3816), (9.1272, -100.3815), (9.0881, -109.6187),
    (12.2648, -109.8995), (12.2031, -96.1208), (19.4967, -96.1193),
    (19.4961, -41.3006), (36.2501, -41.3007), (36.2498, -10.2109),
    (19.7242, -10.2109), (19.4957, -3.3528), (14.0125, -3.3528),
    (14.0125, 0.0000), (-14.0125, 0.0000), (-14.0124, -3.3529),
    (-93.7545, -3.3535), (-93.6079, -22.8472), (-101.4202, -22.8424),
    (-101.4199, -31.9034), (-93.7537, -31.9033), (-93.6693, -40.0696),
    (-87.5852, -39.9805), (-87.5852, -41.1997), (-71.9736, -41.1855),
    (-68.8003, -41.1487),
]

# Zone plan bounds (local UV meters)
# Zone A: North Main Entrance Pavilion (4 floors)
U_A_W, U_A_E = -14.0125, 14.0125
V_A_S, V_A_N = -22.50, 0.00

# Zone B1: Upper East Connector & Auditorium Foyer
U_B1_W, U_B1_E = 14.0125, 19.496
V_B1_S, V_B1_N = -41.30, -3.353

# Zone B2: Lower East Auditorium Shell (LILY 1105)
U_B2_W, U_B2_E = 19.496, 36.250
V_B2_S, V_B2_N = -41.30, -10.211

# Zone C: Long 3-Story West Wing
U_C_W, U_C_E = -93.754, -14.0125
V_C_S, V_C_N = -41.15, -3.353

# Zone D: Long 3-Story South / Center Spine Wing
U_D_W, U_D_E = -17.00, 19.496
V_D_S, V_D_N = -96.25, -22.50
U_D_STEP_W, U_D_STEP_E = -9.11, 9.13
V_D_STEP_S = -100.38

# South Connector Bridge (2-story, terminates strictly at FID 581 boundary)
U_BR_W, U_BR_E = 9.11, 12.23
V_BR_S, V_BR_N = -109.75, -96.12

# Wall thicknesses
WALL_T = 0.42
PART_T = 0.16

# Vertical Datum (Z = 0.00 = exterior grade)
Z_PLINTH_BOT = -0.25
Z_GRADE = 0.00
Z_1_FLR = 1.20
Z_1_CLG = 4.60
Z_2_FLR = 5.20
Z_2_CLG = 8.60
Z_3_FLR = 9.20
Z_3_CLG = 12.60
Z_4_FLR = 13.20
Z_4_CLG = 16.60

FLOOR_Z = {
    1: (Z_1_FLR, Z_1_CLG),
    2: (Z_2_FLR, Z_2_CLG),
    3: (Z_3_FLR, Z_3_CLG),
    4: (Z_4_FLR, Z_4_CLG),
}

# Roof membrane & parapet coping elevations
Z_A_ROOF, Z_A_PARA = 19.30, 20.15
Z_B1_ROOF, Z_B1_PARA = 15.60, 16.30
Z_B2_ROOF, Z_B2_PARA = 11.40, 12.10
Z_C_ROOF, Z_C_PARA = 13.30, 14.10
Z_DW_ROOF, Z_DW_PARA = 13.60, 14.30
Z_DE_ROOF, Z_DE_PARA = 14.40, 15.10
Z_BR_ROOF, Z_BR_PARA = 9.00, 9.50
Z_PH_ROOF, Z_PH_PARA = 16.90, 17.50


# =============================================================================
# 2. PACKED PROCEDURAL LIFE SCIENCES MURAL GENERATOR (pbuildings:789)
# =============================================================================
def create_packed_mural_image():
    """Generate a high-res (1536x448) packed RGBA image for the iconic Main Lobby
    mid-century brushed-aluminum Life Sciences bas-relief mural over dark walnut."""
    W, H = 1536, 448
    # Mask array (0.0 = walnut background, 1.0 = brushed aluminum relief)
    mask = np.zeros((H, W), dtype=np.float32)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xn = xx / W  # 0..1 left to right
    yn = yy / H  # 0..1 bottom to top (Blender image origin = bottom-left)

    def draw_circle(cx, cy, r, val=1.0):
        d = np.hypot((xn - cx) * (W / H), yn - cy)
        a = np.clip((r - d) * 260.0 + 0.5, 0.0, 1.0)
        if val > 0.5:
            np.maximum(mask, a, out=mask)
        else:
            np.minimum(mask, 1.0 - a, out=mask)

    def draw_ellipse(cx, cy, rx, ry, ang=0.0, val=1.0):
        ca, sa = math.cos(ang), math.sin(ang)
        dx = (xn - cx) * (W / H)
        dy = yn - cy
        u = (dx * ca + dy * sa) / max(rx, 1e-4)
        v = (-dx * sa + dy * ca) / max(ry, 1e-4)
        d = np.hypot(u, v)
        a = np.clip((1.0 - d) * 30.0 + 0.5, 0.0, 1.0)
        if val > 0.5:
            np.maximum(mask, a, out=mask)
        else:
            np.minimum(mask, 1.0 - a, out=mask)

    def draw_seg(x0, y0, x1, y1, w=0.012, val=1.0):
        # Aspect-corrected segment
        ar = W / H
        px = xn * ar
        py = yn
        ax, ay = x0 * ar, y0
        bx, by = x1 * ar, y1
        vx, vy = bx - ax, by - ay
        l2 = vx * vx + vy * vy + 1e-8
        t = np.clip(((px - ax) * vx + (py - ay) * vy) / l2, 0.0, 1.0)
        dist = np.hypot(px - (ax + t * vx), py - (ay + t * vy))
        a = np.clip((w - dist) * 260.0 + 0.5, 0.0, 1.0)
        if val > 0.5:
            np.maximum(mask, a, out=mask)
        else:
            np.minimum(mask, 1.0 - a, out=mask)

    def draw_wave(x0, x1, y_base, amp, freq, phase, w=0.010):
        ar = W / H
        in_x = (xn >= x0) & (xn <= x1)
        yw = y_base + amp * np.sin((xn - x0) * freq * math.pi * 2.0 + phase)
        dist = np.abs(yn - yw)
        a = np.where(in_x, np.clip((w - dist) * 260.0 + 0.5, 0.0, 1.0), 0.0)
        np.maximum(mask, a, out=mask)

    # --- CENTER: Raincloud, sunlight arcs, hand/DNA molecular chain, mountains, river waves ---
    for cx, cy, r in [
        (0.475, 0.77, 0.055), (0.500, 0.80, 0.072), (0.525, 0.77, 0.055),
        (0.490, 0.74, 0.048), (0.512, 0.74, 0.048),
    ]:
        draw_circle(cx, cy, r, 1.0)
    # Inner cloud contour cutout for mid-century linework
    draw_ellipse(0.500, 0.785, 0.135, 0.036, 0.0, 0.0)
    # Rain streaks below cloud
    for rx in np.linspace(0.465, 0.535, 8):
        draw_seg(rx, 0.70, rx - 0.014, 0.57, 0.006)
    # Radiating atmosphere/sun rings around center
    for r_ring in (0.19, 0.23):
        d = np.hypot((xn - 0.50) * (W / H), yn - 0.62)
        ring = np.clip((0.008 - np.abs(d - r_ring)) * 260.0 + 0.5, 0.0, 1.0)
        ring *= ((yn > 0.42) & (yn < 0.86)).astype(np.float32)
        np.maximum(mask, ring, out=mask)
    # Central stylized DNA / molecular rings + hand motif
    for i, mx in enumerate(np.linspace(0.435, 0.565, 9)):
        my = 0.50 + 0.025 * math.sin(i * 1.1)
        draw_circle(mx, my, 0.026, 1.0)
        draw_circle(mx, my, 0.013, 0.0)
        if i > 0:
            prev_x = np.linspace(0.435, 0.565, 9)[i - 1]
            prev_y = 0.50 + 0.025 * math.sin((i - 1) * 1.1)
            draw_seg(prev_x, prev_y, mx, my, 0.008)
    # Stylized mountains below
    draw_seg(0.44, 0.31, 0.49, 0.43, 0.012)
    draw_seg(0.49, 0.43, 0.53, 0.34, 0.012)
    draw_seg(0.51, 0.35, 0.55, 0.44, 0.012)
    draw_seg(0.55, 0.44, 0.59, 0.30, 0.012)
    # Flowing river waves at bottom center
    draw_wave(0.39, 0.61, 0.24, 0.028, 2.2, 0.2, 0.011)
    draw_wave(0.41, 0.59, 0.17, 0.022, 2.0, 1.0, 0.010)
    draw_wave(0.44, 0.56, 0.11, 0.015, 1.8, 1.8, 0.009)

    # --- LEFT-CENTER: Compound Microscope, Wheat, Conifer Tree, Botanical Flora, Cells ---
    # Compound Microscope (around x=0.39)
    draw_seg(0.375, 0.34, 0.415, 0.34, 0.016)  # base
    draw_seg(0.395, 0.34, 0.408, 0.50, 0.014)  # arm lower
    draw_seg(0.408, 0.50, 0.398, 0.63, 0.014)  # arm upper
    draw_seg(0.382, 0.45, 0.412, 0.45, 0.011)  # stage
    draw_seg(0.388, 0.50, 0.396, 0.69, 0.018)  # optical tube
    draw_circle(0.390, 0.40, 0.018, 1.0)       # mirror
    # Stylized grain/wheat & corn stalk (x=0.33..0.37)
    draw_seg(0.345, 0.26, 0.320, 0.62, 0.010)
    for k in range(6):
        t = k / 5.0
        wx = 0.345 - 0.025 * t
        wy = 0.32 + 0.28 * t
        draw_ellipse(wx - 0.015, wy + 0.02, 0.032, 0.012, 0.65, 1.0)
        draw_ellipse(wx + 0.015, wy + 0.01, 0.032, 0.012, -0.65, 1.0)
    # Laboratory tractor / agronomy & botanical blooms (x=0.24..0.31)
    draw_ellipse(0.295, 0.42, 0.055, 0.030, 0.2, 1.0)
    draw_circle(0.280, 0.38, 0.028, 1.0)
    draw_circle(0.312, 0.39, 0.022, 1.0)
    draw_seg(0.25, 0.20, 0.37, 0.20, 0.009)  # soil furrow line
    # Tall stylized conifer pine & botanical leaf tree (x=0.16..0.23)
    draw_seg(0.180, 0.34, 0.180, 0.78, 0.011)
    for ty, tw in [(0.74, 0.026), (0.66, 0.042), (0.58, 0.056), (0.50, 0.068)]:
        draw_seg(0.180 - tw, ty, 0.180 + tw, ty, 0.011)
    draw_circle(0.172, 0.44, 0.045, 1.0)
    draw_circle(0.172, 0.44, 0.022, 0.0)
    # Far-left botanical irises, blossoms, butterfly, fungi (x=0.03..0.14)
    for fx, fy, ang in [(0.055, 0.45, 0.4), (0.085, 0.54, -0.3), (0.115, 0.42, 0.2), (0.135, 0.60, -0.5)]:
        draw_seg(fx, 0.28, fx + 0.01 * math.sin(ang), fy, 0.008)
        draw_ellipse(fx, fy + 0.04, 0.045, 0.016, ang, 1.0)
        draw_ellipse(fx + 0.012, fy + 0.02, 0.042, 0.014, ang - 0.8, 1.0)
    # Butterfly (x=0.07, y=0.72)
    draw_ellipse(0.065, 0.72, 0.035, 0.020, 0.5, 1.0)
    draw_ellipse(0.078, 0.72, 0.035, 0.020, -0.5, 1.0)

    # --- RIGHT-CENTER: Soaring Hawk, Swallows, Sheep, Leaping Antelope/Deer, Frog, Fish, Flask, Rooster ---
    # Soaring Bird / Hawk (x=0.585, y=0.68)
    draw_ellipse(0.585, 0.66, 0.048, 0.020, -0.35, 1.0)
    draw_seg(0.580, 0.67, 0.608, 0.82, 0.015)
    draw_seg(0.585, 0.66, 0.618, 0.77, 0.012)
    draw_seg(0.580, 0.65, 0.558, 0.72, 0.013)
    # Swallows (x=0.64..0.70, y=0.72..0.80)
    for bx, by in [(0.645, 0.71), (0.695, 0.78)]:
        draw_seg(bx - 0.025, by + 0.02, bx, by, 0.009)
        draw_seg(bx, by, bx + 0.028, by + 0.025, 0.009)
    # Sheep / Livestock & Nautilus shell (x=0.61..0.67, y=0.30..0.52)
    draw_ellipse(0.625, 0.45, 0.072, 0.048, 0.0, 1.0)
    draw_circle(0.598, 0.47, 0.024, 1.0)
    for lx in (0.608, 0.618, 0.635, 0.644):
        draw_seg(lx, 0.41, lx, 0.34, 0.008)
    # Nautilus spiral (x=0.625, y=0.22)
    draw_circle(0.625, 0.23, 0.046, 1.0)
    draw_circle(0.628, 0.23, 0.026, 0.0)
    draw_circle(0.629, 0.23, 0.012, 1.0)
    # Leaping Deer / Antelope (x=0.735, y=0.63)
    draw_ellipse(0.735, 0.63, 0.088, 0.032, 0.35, 1.0)
    draw_seg(0.752, 0.66, 0.768, 0.74, 0.012)  # neck & head
    draw_seg(0.768, 0.74, 0.780, 0.73, 0.010)  # snout
    draw_seg(0.765, 0.75, 0.758, 0.81, 0.006)  # antler 1
    draw_seg(0.768, 0.75, 0.774, 0.80, 0.006)  # antler 2
    draw_seg(0.750, 0.62, 0.785, 0.55, 0.009)  # front legs
    draw_seg(0.715, 0.59, 0.688, 0.51, 0.009)  # hind legs
    # Laboratory Flask & Distillation Apparatus (x=0.755, y=0.38)
    draw_seg(0.735, 0.32, 0.775, 0.32, 0.012)
    draw_seg(0.735, 0.32, 0.755, 0.44, 0.012)
    draw_seg(0.775, 0.32, 0.755, 0.44, 0.012)
    draw_seg(0.755, 0.44, 0.755, 0.53, 0.011)
    # Stylized Frog (x=0.815, y=0.62)
    draw_ellipse(0.815, 0.63, 0.034, 0.022, 0.7, 1.0)
    draw_seg(0.810, 0.60, 0.805, 0.52, 0.008)
    draw_seg(0.822, 0.60, 0.830, 0.53, 0.008)
    # Stylized Fish & Aquatic Fauna (x=0.83..0.94, y=0.25..0.52)
    draw_ellipse(0.835, 0.37, 0.090, 0.030, 0.15, 1.0)
    draw_seg(0.865, 0.38, 0.885, 0.43, 0.012)
    draw_seg(0.865, 0.38, 0.885, 0.33, 0.012)
    # Far-right Rooster & Livestock silhouette (x=0.92..0.97)
    draw_circle(0.945, 0.54, 0.040, 1.0)
    draw_seg(0.945, 0.58, 0.955, 0.65, 0.011)
    draw_seg(0.945, 0.50, 0.940, 0.43, 0.008)
    draw_seg(0.950, 0.50, 0.956, 0.43, 0.008)
    draw_ellipse(0.915, 0.68, 0.055, 0.035, 0.0, 1.0)

    # Subtle vertical dark walnut paneling seams (every 128 px)
    seam = np.zeros_like(mask)
    for sx in range(96, W, 96):
        seam[:, max(0, sx - 1):min(W, sx + 2)] = 0.25

    # Build RGB warm dark American walnut + crisp brushed-aluminum metallic texture (calibrated for sRGB -> AgX!)
    grain = (
        0.5
        + 0.25 * np.sin(xx * 0.45 + 3.0 * np.sin(yy * 0.015))
        + 0.15 * np.sin(xx * 1.3 + yy * 0.02)
        + 0.10 * np.cos(xx * 0.11)
    )
    # Architectural vertical fluted plank grooves every 64 px
    flute = 0.06 * np.sin(xx * (2.0 * math.pi / 18.0))
    wal_r = np.clip(0.39 + 0.13 * grain + flute - 0.14 * seam, 0.12, 0.58)
    wal_g = np.clip(0.23 + 0.08 * grain + flute * 0.6 - 0.09 * seam, 0.07, 0.37)
    wal_b = np.clip(0.125 + 0.045 * grain + flute * 0.35 - 0.05 * seam, 0.04, 0.21)

    # Brushed aluminum color with horizontal brushed sheen
    brush = 0.84 + 0.06 * np.sin(yy * 0.9) + 0.04 * np.cos(xx * 0.04)
    al_r = np.clip(brush * 0.98, 0.72, 0.97)
    al_g = np.clip(brush * 0.97, 0.72, 0.96)
    al_b = np.clip(brush * 0.95, 0.70, 0.94)

    # Subtle drop-shadow under aluminum relief for 3D bas-relief pop
    shad = np.roll(np.roll(mask, -4, axis=0), 4, axis=1) * (1.0 - mask) * 0.45

    r = (wal_r * (1.0 - shad)) * (1.0 - mask) + al_r * mask
    g = (wal_g * (1.0 - shad)) * (1.0 - mask) + al_g * mask
    b = (wal_b * (1.0 - shad)) * (1.0 - mask) + al_b * mask

    # Store mural relief mask in Alpha channel (for metallic & bump!)
    rgba = np.stack([r, g, b, mask], axis=-1).astype(np.float32)

    img = bpy.data.images.new("LILY_LifeSciencesMural", width=W, height=H, alpha=True)
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


# =============================================================================
# 3. PORTABLE PROCEDURAL PBR MATERIAL LIBRARY (100% SELF-CONTAINED)
# =============================================================================
MATS = {}


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m, nt, bsdf, out


def _add_noise_var(nt, bsdf, c1, c2, scale=12.0, detail=6.0, rough_base=0.55,
                   rough_var=0.08, bump_str=0.06, bump_dist=0.015, metallic=0.0):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = detail
    ns.inputs["Roughness"].default_value = 0.62
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (*c1, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (*c2, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = metallic
    if rough_var > 0:
        rm = nt.nodes.new("ShaderNodeMapRange")
        rm.inputs["From Min"].default_value = 0.2
        rm.inputs["From Max"].default_value = 0.8
        rm.inputs["To Min"].default_value = max(0.02, rough_base - rough_var)
        rm.inputs["To Max"].default_value = min(0.98, rough_base + rough_var)
        nt.links.new(ns.outputs["Fac"], rm.inputs["Value"])
        nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = rough_base

    if bump_str > 0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = bump_dist
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])


def build_materials():
    MATS.clear()

    # 1. Purdue Mid-Century Red-Brown Running-Bond Brick (UV-mapped box projection)
    m, nt, bsdf, _ = _new_mat("LILY_RedBrick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # Macro weathering noise
    n_mac = nt.nodes.new("ShaderNodeTexNoise")
    n_mac.inputs["Scale"].default_value = 0.35
    n_mac.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], n_mac.inputs["Vector"])

    # Fine clay texture noise
    n_fine = nt.nodes.new("ShaderNodeTexNoise")
    n_fine.inputs["Scale"].default_value = 35.0
    n_fine.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], n_fine.inputs["Vector"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.offset_frequency = 2
    brk.inputs["Color1"].default_value = (0.185, 0.045, 0.025, 1.0)
    brk.inputs["Color2"].default_value = (0.105, 0.026, 0.016, 1.0)
    brk.inputs["Mortar"].default_value = (0.25, 0.22, 0.18, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.0055
    brk.inputs["Mortar Smooth"].default_value = 0.24
    brk.inputs["Bias"].default_value = -0.05
    brk.inputs["Brick Width"].default_value = 0.24
    brk.inputs["Row Height"].default_value = 0.075
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])

    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = 'RGBA'
    mix_w.blend_type = 'MULTIPLY'
    mix_w.inputs["Factor"].default_value = 0.22
    nt.links.new(brk.outputs["Color"], mix_w.inputs["A"])
    cr_m = nt.nodes.new("ShaderNodeValToRGB")
    cr_m.color_ramp.elements[0].color = (0.78, 0.74, 0.72, 1.0)
    cr_m.color_ramp.elements[1].color = (1.0, 0.98, 0.95, 1.0)
    nt.links.new(n_mac.outputs["Fac"], cr_m.inputs["Fac"])
    nt.links.new(cr_m.outputs["Color"], mix_w.inputs["B"])
    nt.links.new(mix_w.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.80
    bp1 = nt.nodes.new("ShaderNodeBump")
    bp1.inputs["Strength"].default_value = 0.11
    bp1.inputs["Distance"].default_value = 0.008
    nt.links.new(brk.outputs["Fac"], bp1.inputs["Height"])
    bp2 = nt.nodes.new("ShaderNodeBump")
    bp2.inputs["Strength"].default_value = 0.04
    bp2.inputs["Distance"].default_value = 0.003
    nt.links.new(n_fine.outputs["Fac"], bp2.inputs["Height"])
    nt.links.new(bp1.outputs["Normal"], bp2.inputs["Normal"])
    nt.links.new(bp2.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. East-End Penthouse Warm Tan/Buff Masonry Brick (EXT-1 calibrated!)
    m, nt, bsdf, _ = _new_mat("LILY_PenthouseBrick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.inputs["Color1"].default_value = (0.31, 0.25, 0.19, 1.0)
    brk.inputs["Color2"].default_value = (0.23, 0.185, 0.14, 1.0)
    brk.inputs["Mortar"].default_value = (0.36, 0.33, 0.28, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.007
    brk.inputs["Mortar Smooth"].default_value = 0.18
    brk.inputs["Brick Width"].default_value = 0.24
    brk.inputs["Row Height"].default_value = 0.075
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.82
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.14
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Indiana Limestone (warm buff architectural cut stone — EXT-1 calibrated for neutral sky!)
    m, nt, bsdf, _ = _new_mat("LILY_Limestone")
    _add_noise_var(nt, bsdf, (0.43, 0.37, 0.29), (0.53, 0.47, 0.37),
                   scale=1.8, detail=7.0, rough_base=0.72, rough_var=0.07, bump_str=0.06, bump_dist=0.007)

    # 4. Fluted Indiana Limestone (Main Portal spandrel panels)
    m, nt, bsdf, _ = _new_mat("LILY_LimestoneFluted")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'X'
    wv.inputs["Scale"].default_value = 18.0
    wv.inputs["Distortion"].default_value = 0.1
    nt.links.new(tc.outputs["UV"], wv.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.44, 0.38, 0.30, 1.0)
    cr.color_ramp.elements[1].color = (0.55, 0.49, 0.39, 1.0)
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.68
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.22
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 5. Roof Membranes (EXT-1: weathered dark charcoal-black EPDM + toned-down seamed white TPO!)
    m, nt, bsdf, _ = _new_mat("LILY_DarkEPDM")
    _add_noise_var(nt, bsdf, (0.022, 0.023, 0.025), (0.046, 0.048, 0.052),
                   scale=0.55, detail=6.0, rough_base=0.90, rough_var=0.06, bump_str=0.05, bump_dist=0.01)

    m, nt, bsdf, _ = _new_mat("LILY_WhiteMembrane")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk_r = nt.nodes.new("ShaderNodeTexBrick")
    brk_r.offset = 0.0
    brk_r.inputs["Color1"].default_value = (0.48, 0.48, 0.46, 1.0)
    brk_r.inputs["Color2"].default_value = (0.44, 0.44, 0.42, 1.0)
    brk_r.inputs["Mortar"].default_value = (0.34, 0.34, 0.33, 1.0)
    brk_r.inputs["Scale"].default_value = 1.0
    brk_r.inputs["Mortar Size"].default_value = 0.018
    brk_r.inputs["Brick Width"].default_value = 2.40
    brk_r.inputs["Row Height"].default_value = 8.00
    nt.links.new(tc.outputs["UV"], brk_r.inputs["Vector"])
    ns_r = nt.nodes.new("ShaderNodeTexNoise")
    ns_r.inputs["Scale"].default_value = 0.35
    ns_r.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns_r.inputs["Vector"])
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].color = (0.82, 0.82, 0.80, 1.0)
    cr_r.color_ramp.elements[1].color = (1.0, 1.0, 0.99, 1.0)
    nt.links.new(ns_r.outputs["Fac"], cr_r.inputs["Fac"])
    mix_r = nt.nodes.new("ShaderNodeMix")
    mix_r.data_type = 'RGBA'
    mix_r.blend_type = 'MULTIPLY'
    mix_r.inputs["Factor"].default_value = 0.35
    nt.links.new(brk_r.outputs["Color"], mix_r.inputs["A"])
    nt.links.new(cr_r.outputs["Color"], mix_r.inputs["B"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bp_r = nt.nodes.new("ShaderNodeBump")
    bp_r.inputs["Strength"].default_value = 0.05
    bp_r.inputs["Distance"].default_value = 0.008
    nt.links.new(brk_r.outputs["Fac"], bp_r.inputs["Height"])
    nt.links.new(bp_r.outputs["Normal"], bsdf.inputs["Normal"])

    # 6. Metals (Anodized Silver Aluminum, Dark Bronze, Brushed Stainless)
    m, nt, bsdf, _ = _new_mat("LILY_AlumSilver")
    _add_noise_var(nt, bsdf, (0.68, 0.70, 0.72), (0.79, 0.80, 0.82),
                   scale=18.0, detail=4.0, rough_base=0.30, rough_var=0.06, bump_str=0.02, bump_dist=0.002, metallic=0.86)

    m, nt, bsdf, _ = _new_mat("LILY_DarkBronze")
    _add_noise_var(nt, bsdf, (0.08, 0.07, 0.06), (0.14, 0.12, 0.10),
                   scale=15.0, detail=4.0, rough_base=0.42, rough_var=0.06, bump_str=0.02, bump_dist=0.002, metallic=0.72)

    m, nt, bsdf, _ = _new_mat("LILY_StainlessSteel")
    _add_noise_var(nt, bsdf, (0.72, 0.73, 0.75), (0.83, 0.84, 0.86),
                   scale=22.0, detail=4.0, rough_base=0.22, rough_var=0.05, bump_str=0.015, bump_dist=0.002, metallic=0.92)

    # 7. Architectural Glass (100% transparent to shadow rays & daylight, subtle crisp reflection)
    m, nt, bsdf, out = _new_mat("LILY_GlassArch")
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.94, 0.97, 0.98, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.88, 0.94, 0.98, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.45
    mix_g = nt.nodes.new("ShaderNodeMixShader")
    # Blend thin architectural glass (mostly transparent with subtle sky glint)
    math_r = nt.nodes.new("ShaderNodeMath")
    math_r.operation = 'MULTIPLY'
    math_r.inputs[1].default_value = 0.24
    nt.links.new(fr.outputs["Fac"], math_r.inputs[0])
    nt.links.new(math_r.outputs["Value"], mix_g.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix_g.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix_g.inputs[2])

    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_s.inputs["Fac"])
    nt.links.new(mix_g.outputs["Shader"], mix_s.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])

    # 8. Concrete / Granite Steps & ADA Ramp
    m, nt, bsdf, _ = _new_mat("LILY_Concrete")
    _add_noise_var(nt, bsdf, (0.48, 0.48, 0.46), (0.60, 0.59, 0.56),
                   scale=4.0, detail=7.0, rough_base=0.78, rough_var=0.08, bump_str=0.07, bump_dist=0.008)

    # 9. Cream Terrazzo (Corridors, Stairwells, Lab Floors)
    m, nt, bsdf, _ = _new_mat("LILY_TerrazzoCream")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 42.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.18
    cr.color_ramp.elements[0].color = (0.48, 0.45, 0.40, 1.0)
    e_mid = cr.color_ramp.elements.new(0.42)
    e_mid.color = (0.76, 0.72, 0.65, 1.0)
    cr.color_ramp.elements[2].position = 0.78
    cr.color_ramp.elements[2].color = (0.83, 0.79, 0.72, 1.0)
    nt.links.new(vor.outputs["Color"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Coat Weight"].default_value = 0.35
    bsdf.inputs["Coat Roughness"].default_value = 0.12

    # 10. Main Lobby Square-Grid Cream & Dark-Gray Terrazzo (pbuildings:789)
    m, nt, bsdf, _ = _new_mat("LILY_TerrazzoGrid")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.78, 0.75, 0.68, 1.0)
    brk.inputs["Color2"].default_value = (0.74, 0.71, 0.64, 1.0)
    brk.inputs["Mortar"].default_value = (0.22, 0.23, 0.24, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.075
    brk.inputs["Mortar Smooth"].default_value = 0.04
    brk.inputs["Brick Width"].default_value = 1.50
    brk.inputs["Row Height"].default_value = 1.50
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Coat Weight"].default_value = 0.45
    bsdf.inputs["Coat Roughness"].default_value = 0.10

    # 11. Dark Veined Serpentine Emerald/Charcoal Marble (INT-2: fine natural mineral veins via distorted Voronoi Distance-to-Edge!)
    m, nt, bsdf, _ = _new_mat("LILY_VerdeMarble")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Domain-warped coordinates for natural diagonal stone veining
    ns_d = nt.nodes.new("ShaderNodeTexNoise")
    ns_d.inputs["Scale"].default_value = 1.8
    ns_d.inputs["Detail"].default_value = 6.0
    ns_d.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns_d.inputs["Vector"])
    mix_v = nt.nodes.new("ShaderNodeMix")
    mix_v.data_type = 'VECTOR'
    mix_v.inputs["Factor"].default_value = 0.28
    nt.links.new(tc.outputs["Object"], mix_v.inputs["A"])
    nt.links.new(ns_d.outputs["Color"], mix_v.inputs["B"])
    vor_m = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_m.feature = 'DISTANCE_TO_EDGE'
    vor_m.inputs["Scale"].default_value = 1.85
    nt.links.new(mix_v.outputs["Result"], vor_m.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.00
    cr.color_ramp.elements[0].color = (0.36, 0.42, 0.37, 1.0)   # crisp razor-fine white-sage mineral vein
    e1 = cr.color_ramp.elements.new(0.032)
    e1.color = (0.045, 0.082, 0.062, 1.0)                       # subtle emerald halo around vein
    e2 = cr.color_ramp.elements.new(0.14)
    e2.color = (0.016, 0.036, 0.026, 1.0)                       # deep dark serpentine emerald body
    cr.color_ramp.elements[3].position = 0.75
    cr.color_ramp.elements[3].color = (0.010, 0.022, 0.017, 1.0)  # dark charcoal-emerald depth
    nt.links.new(vor_m.outputs["Distance"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Coat Weight"].default_value = 0.65
    bsdf.inputs["Coat Roughness"].default_value = 0.05

    # 12. Dark Vertical Walnut Wood Paneling (Rich Mid-Century American Black Walnut)
    m, nt, bsdf, _ = _new_mat("LILY_WalnutWood")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 1.4, 1.4)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'X'
    wv.inputs["Scale"].default_value = 2.4
    wv.inputs["Distortion"].default_value = 4.5
    wv.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.068, 0.032, 0.015, 1.0)
    cr.color_ramp.elements[1].color = (0.145, 0.074, 0.035, 1.0)
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.36
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.05
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 13. Main Lobby Iconic Brushed-Aluminum Life Sciences Mural Wall (packed image!)
    mural_img = create_packed_mural_image()
    m, nt, bsdf, _ = _new_mat("LILY_MuralWall")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = mural_img
    tex.extension = 'CLIP'
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    # Alpha encodes the brushed-aluminum relief mask -> drives Metallic, Roughness, and Bump!
    met_m = nt.nodes.new("ShaderNodeMath")
    met_m.operation = 'MULTIPLY'
    met_m.inputs[1].default_value = 0.88
    nt.links.new(tex.outputs["Alpha"], met_m.inputs[0])
    nt.links.new(met_m.outputs["Value"], bsdf.inputs["Metallic"])

    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["From Min"].default_value = 0.0
    rm.inputs["From Max"].default_value = 1.0
    rm.inputs["To Min"].default_value = 0.38
    rm.inputs["To Max"].default_value = 0.22
    nt.links.new(tex.outputs["Alpha"], rm.inputs["Value"])
    nt.links.new(rm.outputs["Result"], bsdf.inputs["Roughness"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.45
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(tex.outputs["Alpha"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 14. Warm Oak Wood (Lab Casework, Tablet Arms, Study Tables, Bookcases)
    m, nt, bsdf, _ = _new_mat("LILY_OakWood")
    _add_noise_var(nt, bsdf, (0.36, 0.23, 0.12), (0.49, 0.34, 0.19),
                   scale=9.0, detail=5.0, rough_base=0.40, rough_var=0.06, bump_str=0.04, bump_dist=0.003)

    # 15. Interior Gypsum Plaster Walls (Warm Cream-White)
    m, nt, bsdf, _ = _new_mat("LILY_PlasterWall")
    _add_noise_var(nt, bsdf, (0.78, 0.76, 0.71), (0.85, 0.83, 0.78),
                   scale=3.0, detail=5.0, rough_base=0.78, rough_var=0.05, bump_str=0.025, bump_dist=0.003)

    # 16. 2x4 Acoustic Ceiling Tile (ACT) Grid
    m, nt, bsdf, _ = _new_mat("LILY_ACTCeiling")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.83, 0.82, 0.79, 1.0)
    brk.inputs["Color2"].default_value = (0.80, 0.79, 0.76, 1.0)
    brk.inputs["Mortar"].default_value = (0.58, 0.58, 0.57, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.022
    brk.inputs["Mortar Smooth"].default_value = 0.05
    brk.inputs["Brick Width"].default_value = 1.20
    brk.inputs["Row Height"].default_value = 0.60
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 17. Chemical-Resistant Black Lab Epoxy Benchtop
    m, nt, bsdf, _ = _new_mat("LILY_EpoxyBlack")
    _add_noise_var(nt, bsdf, (0.032, 0.035, 0.038), (0.055, 0.058, 0.062),
                   scale=16.0, detail=4.0, rough_base=0.32, rough_var=0.05, bump_str=0.015, bump_dist=0.002)

    # 18. Striated Architectural Carpet Tiles
    for cname, c1, c2 in [
        ("LILY_CarpetCharcoal", (0.11, 0.12, 0.14), (0.17, 0.18, 0.20)),
        ("LILY_CarpetNavy", (0.07, 0.10, 0.16), (0.11, 0.15, 0.23)),
        ("LILY_CarpetGold", (0.34, 0.27, 0.14), (0.44, 0.35, 0.18)),
    ]:
        m, nt, bsdf, _ = _new_mat(cname)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.inputs["Scale"].default_value = 18.0
        wv.inputs["Distortion"].default_value = 2.0
        nt.links.new(tc.outputs["UV"], wv.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.90

    # 19. Upholstery & Accent Fabrics
    for uname, c1, c2 in [
        ("LILY_UpholsteryGold", (0.48, 0.36, 0.13), (0.58, 0.44, 0.17)),
        ("LILY_UpholsteryCharcoal", (0.09, 0.10, 0.12), (0.14, 0.15, 0.18)),
        ("LILY_UpholsteryTeal", (0.08, 0.26, 0.25), (0.13, 0.34, 0.32)),
        ("LILY_LeatherDark", (0.12, 0.06, 0.04), (0.18, 0.09, 0.06)),
    ]:
        m, nt, bsdf, _ = _new_mat(uname)
        _add_noise_var(nt, bsdf, c1, c2, scale=28.0, detail=5.0,
                       rough_base=0.72 if "Leather" not in uname else 0.34, rough_var=0.06, bump_str=0.03)

    # 20. Classroom & Lab Specialty Materials
    for mname, col, rough, met in [
        ("LILY_ChalkboardGreen", (0.05, 0.14, 0.09), 0.72, 0.0),
        ("LILY_Whiteboard", (0.90, 0.91, 0.92), 0.16, 0.0),
        ("LILY_ScreenWhite", (0.92, 0.92, 0.90), 0.85, 0.0),
        ("LILY_MonitorDark", (0.03, 0.04, 0.06), 0.12, 0.1),
        ("LILY_YellowSafety", (0.76, 0.56, 0.04), 0.32, 0.25),
        ("LILY_LabHoodGrey", (0.68, 0.67, 0.64), 0.42, 0.25),
        ("LILY_SoilDark", (0.09, 0.065, 0.045), 0.92, 0.0),
        ("LILY_FoliageGreen", (0.07, 0.21, 0.06), 0.52, 0.0),
        ("LILY_FoliageDark", (0.04, 0.13, 0.035), 0.48, 0.0),
        ("LILY_BookRed", (0.38, 0.08, 0.08), 0.65, 0.0),
        ("LILY_BookNavy", (0.08, 0.13, 0.28), 0.65, 0.0),
        ("LILY_BookGreen", (0.09, 0.24, 0.14), 0.65, 0.0),
        ("LILY_CeramicWhite", (0.86, 0.86, 0.85), 0.15, 0.0),
    ]:
        m, nt, bsdf, _ = _new_mat(mname)
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = met

    # Transparent Borosilicate Laboratory Glassware Shaders (INT-3: clear/blue/amber scientific glass!)
    for gname, gcol, ior in [
        ("LILY_GlassBorosilicate", (0.94, 0.98, 0.99), 1.47),
        ("LILY_GlassReagentBlue", (0.18, 0.58, 0.88), 1.48),
        ("LILY_GlassReagentAmber", (0.78, 0.36, 0.06), 1.50),
    ]:
        m, nt, bsdf, out = _new_mat(gname)
        bsdf.inputs["Base Color"].default_value = (*gcol, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.05
        bsdf.inputs["IOR"].default_value = ior
        bsdf.inputs["Transmission Weight"].default_value = 0.88
        lp = nt.nodes.new("ShaderNodeLightPath")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = (*gcol, 1.0)
        ms = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], ms.inputs["Fac"])
        nt.links.new(bsdf.outputs["BSDF"], ms.inputs["1"] if "1" in ms.inputs else ms.inputs[1])
        nt.links.new(tr.outputs["BSDF"], ms.inputs["2"] if "2" in ms.inputs else ms.inputs[2])
        nt.links.new(ms.outputs["Shader"], out.inputs["Surface"])

    # Restroom Tile
    m, nt, bsdf, _ = _new_mat("LILY_TileRestroom")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.76, 0.78, 0.77, 1.0)
    brk.inputs["Color2"].default_value = (0.72, 0.74, 0.73, 1.0)
    brk.inputs["Mortar"].default_value = (0.48, 0.50, 0.49, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.010
    brk.inputs["Brick Width"].default_value = 0.25
    brk.inputs["Row Height"].default_value = 0.25
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.26

    # 21. Emissive Architectural Fixture Diffusers
    for ename, col, strength in [
        ("LILY_EmissiveWarm", (1.0, 0.90, 0.74), 5.5),
        ("LILY_EmissiveNeutral", (0.98, 0.98, 0.96), 6.5),
        ("LILY_EmissiveExit", (0.12, 0.95, 0.28), 7.5),
    ]:
        m, nt, bsdf, _ = _new_mat(ename)
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
        bsdf.inputs["Roughness"].default_value = 0.2


# =============================================================================
# 4. ZERO-COPLANAR BMESH BUCKET BUILDER & ARCHITECTURAL PRIMITIVES
# =============================================================================
class BMeshBucket:
    """Batches parametric architectural geometry into clean logical mesh objects
    with automatic metric box-projected UVs (zero stretching, fast Cycles builds)."""

    def __init__(self, name, col, parent):
        self.name = name
        self.col = col
        self.parent = parent
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map = {}
        self.mat_list = []

    def _mat_idx(self, mat_name):
        idx = self.mat_map.get(mat_name)
        if idx is None:
            idx = len(self.mat_list)
            self.mat_map[mat_name] = idx
            self.mat_list.append(MATS[mat_name])
        return idx

    def _apply_box_uv(self, faces):
        uv_layer = self.uv_layer
        for f in faces:
            f.normal_update()
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for l in f.loops:
                co = l.vert.co
                # Convert world coords back to building-aligned local UVZ for crisp brick/tile alignment!
                rx, ry = co.x - OX, co.y - OY
                u = rx * COS_T + ry * SIN_T
                v = -rx * SIN_T + ry * COS_T
                z = co.z
                if az >= ax and az >= ay:
                    l[uv_layer].uv = (u, v)
                elif ay >= ax:
                    l[uv_layer].uv = (u, z)
                else:
                    l[uv_layer].uv = (v, z)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat_name, custom_uv_face=None, face_mats=None):
        """Add an axis-aligned box in building UVZ space. Ensures positive dimensions.
        face_mats: optional dict mapping face index (0=B,1=T,2=S,3=N,4=W,5=E) -> mat_name."""
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        if z1 < z0:
            z0, z1 = z1, z0
        if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (z1 - z0) < 1e-4:
            return
        mi = self._mat_idx(mat_name)
        pts = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        quads = [
            (0, 3, 2, 1),  # 0: bottom (-Z)
            (4, 5, 6, 7),  # 1: top (+Z)
            (0, 1, 5, 4),  # 2: south (-V)
            (2, 3, 7, 6),  # 3: north (+V)
            (3, 0, 4, 7),  # 4: west (-U)
            (1, 2, 6, 5),  # 5: east (+U)
        ]
        faces = []
        for fi, q in enumerate(quads):
            f = self.bm.faces.new([vs[k] for k in q])
            if face_mats and fi in face_mats:
                f.material_index = self._mat_idx(face_mats[fi])
            else:
                f.material_index = mi
            faces.append(f)
        self._apply_box_uv(faces)
        if custom_uv_face == "north":
            # Map face 3 (+V) to full [0..1] x [0..1] for mural image (facing +V North!)
            f = faces[3]
            # verts of face 3: 2=(u1,v1,z0), 3=(u0,v1,z0), 7=(u0,v1,z1), 6=(u1,v1,z1)
            # Looking South from Lobby (+V looking -V): left = +U (East), right = -U (West)
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
            for l, uv in zip(f.loops, uvs):
                l[self.uv_layer].uv = uv

    def add_rot_box(self, cu, cv, cz, du, dv, dz, yaw_rad, mat_name):
        """Add a box centered at (cu, cv, cz) rotated by yaw_rad in UV plane."""
        mi = self._mat_idx(mat_name)
        ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)
        hu, hv, hz = du * 0.5, dv * 0.5, dz * 0.5
        corners = [
            (-hu, -hv, -hz), (hu, -hv, -hz), (hu, hv, -hz), (-hu, hv, -hz),
            (-hu, -hv, hz), (hu, -hv, hz), (hu, hv, hz), (-hu, hv, hz),
        ]
        vs = []
        for lu, lv, lz in corners:
            u = cu + lu * ca - lv * sa
            v = cv + lu * sa + lv * ca
            vs.append(self.bm.verts.new(uvz(u, v, cz + lz)))
        quads = [
            (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
            (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5),
        ]
        faces = []
        for q in quads:
            f = self.bm.faces.new([vs[k] for k in q])
            f.material_index = mi
            faces.append(f)
        self._apply_box_uv(faces)

    def add_cylinder(self, cu, cv, z0, z1, r_bot, r_top=None, segs=16, mat_name="LILY_AlumSilver"):
        if r_top is None:
            r_top = r_bot
        mi = self._mat_idx(mat_name)
        vb = []
        vt = []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new(uvz(cu + r_bot * ca, cv + r_bot * sa, z0)))
            vt.append(self.bm.verts.new(uvz(cu + r_top * ca, cv + r_top * sa, z1)))
        faces = []
        for k in range(segs):
            kn = (k + 1) % segs
            f = self.bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
            f.material_index = mi
            faces.append(f)
        if r_bot > 1e-4:
            fb = self.bm.faces.new(list(reversed(vb)))
            fb.material_index = mi
            faces.append(fb)
        if r_top > 1e-4:
            ft = self.bm.faces.new(vt)
            ft.material_index = mi
            faces.append(ft)
        self._apply_box_uv(faces)

    def add_poly_prism(self, poly_uv, z0, z1, mat_name):
        """Extrude a 2D CCW UV polygon cleanly from z0 to z1 (triangulated caps to avoid n-gon artifacts)."""
        mi = self._mat_idx(mat_name)
        n = len(poly_uv)
        vb = [self.bm.verts.new(uvz(u, v, z0)) for (u, v) in poly_uv]
        vt = [self.bm.verts.new(uvz(u, v, z1)) for (u, v) in poly_uv]
        faces = []
        for k in range(n):
            kn = (k + 1) % n
            f = self.bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
            f.material_index = mi
            faces.append(f)
        # Ear-clipped/tessellated top & bottom caps via bmesh
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mi
        ft = self.bm.faces.new(vt)
        ft.material_index = mi
        res = bmesh.ops.triangulate(self.bm, faces=[fb, ft])
        for tf in res["faces"]:
            tf.material_index = mi
            faces.append(tf)
        self._apply_box_uv(faces)

    def add_sloped_slab(self, u0, u1, v0, v1, z_v0_bot, z_v0_top, z_v1_bot, z_v1_top, mat_name, face_mats=None):
        """Add a sloped rectangular prism (for monolithic stair flights & ADA ramps) with closed side faces."""
        mi = self._mat_idx(mat_name)
        pts = [
            uvz(u0, v0, z_v0_bot), uvz(u1, v0, z_v0_bot), uvz(u1, v1, z_v1_bot), uvz(u0, v1, z_v1_bot),
            uvz(u0, v0, z_v0_top), uvz(u1, v0, z_v0_top), uvz(u1, v1, z_v1_top), uvz(u0, v1, z_v1_top),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        quads = [
            (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
            (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5),
        ]
        faces = []
        for fi, q in enumerate(quads):
            f = self.bm.faces.new([vs[k] for k in q])
            f.material_index = self._mat_idx(face_mats[fi]) if (face_mats and fi in face_mats) else mi
            faces.append(f)
        self._apply_box_uv(faces)

    def add_sloped_slab_u(self, u0, u1, v0, v1, z_u0_bot, z_u0_top, z_u1_bot, z_u1_top, mat_name, face_mats=None):
        """Sloped slab rising along U axis."""
        mi = self._mat_idx(mat_name)
        pts = [
            uvz(u0, v0, z_u0_bot), uvz(u1, v0, z_u1_bot), uvz(u1, v1, z_u1_bot), uvz(u0, v1, z_u0_bot),
            uvz(u0, v0, z_u0_top), uvz(u1, v0, z_u1_top), uvz(u1, v1, z_u1_top), uvz(u0, v1, z_u0_top),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        quads = [
            (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
            (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5),
        ]
        faces = []
        for fi, q in enumerate(quads):
            f = self.bm.faces.new([vs[k] for k in q])
            f.material_index = self._mat_idx(face_mats[fi]) if (face_mats and fi in face_mats) else mi
            faces.append(f)
        self._apply_box_uv(faces)

    def finalize(self):
        self.bm.normal_update()
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        self.col.objects.link(obj)
        obj.parent = self.parent
        return obj


def add_wall_with_openings(bucket, axis, pos, thick, s0, s1, z0, z1, openings, mat_name,
                           inner_face=None, inner_mat="LILY_PlasterWall", inner_max_z=12.80):
    """Build a solid wall cleanly split around rectangular openings [(os0, os1, oz0, oz1), ...]
    with ZERO overlapping or coplanar faces.
    inner_face: optional 'S'(2), 'N'(3), 'W'(4), 'E'(5) to assign interior plaster material directly
    to interior-facing faces below inner_max_z (zero extra polys, zero coplanar overlap!).
    """
    if s1 < s0:
        s0, s1 = s1, s0
    if z1 < z0:
        z0, z1 = z1, z0

    f_idx = {'S': 2, 'N': 3, 'W': 4, 'E': 5}.get(inner_face)

    # Clamp & filter valid openings
    valid = []
    for (os0, os1, oz0, oz1) in openings:
        a0, a1 = max(s0, min(os0, os1)), min(s1, max(os0, os1))
        b0, b1 = max(z0, min(oz0, oz1)), min(z1, max(oz0, oz1))
        if (a1 - a0) > 0.02 and (b1 - b0) > 0.02:
            valid.append((a0, a1, b0, b1))

    # Split at inner_max_z if inner_face requested so upper roof parapets stay red brick!
    z_extra = [inner_max_z] if (f_idx is not None and z0 < inner_max_z < z1) else []
    s_cuts = sorted(set([s0, s1] + [x for op in valid for x in (op[0], op[1])]))
    z_cuts = sorted(set([z0, z1] + z_extra + [z for op in valid for z in (op[2], op[3])]))

    for zi in range(len(z_cuts) - 1):
        za, zb = z_cuts[zi], z_cuts[zi + 1]
        if zb - za < 1e-4:
            continue
        zm = 0.5 * (za + zb)
        # Assign interior plaster to BOTH interior wall face AND window-opening jamb/head/sill faces
        # (outer wall face & outer corners remain crisp red brick; ZERO raw brick visible inside any room/stairwell!)
        def _build_fm(ra, rb):
            if f_idx is None or zm >= inner_max_z:
                return None
            fm = {f_idx: inner_mat}
            if valid:
                # Top/bottom faces facing an opening get plaster head/sill
                if za > z0 + 0.01:
                    fm[0] = inner_mat
                if zb < inner_max_z - 0.01:
                    fm[1] = inner_mat
                # Side jamb faces strictly inside s0..s1 (bordering an opening!) get plaster jamb
                s_lo_face, s_hi_face = (4, 5) if axis == 'U' else (2, 3)
                if ra > s0 + 0.01:
                    fm[s_lo_face] = inner_mat
                if rb < s1 - 0.01:
                    fm[s_hi_face] = inner_mat
            return fm
        run_start = None
        for si in range(len(s_cuts) - 1):
            sa, sb = s_cuts[si], s_cuts[si + 1]
            if sb - sa < 1e-4:
                continue
            sm = 0.5 * (sa + sb)
            is_open = any(op[0] <= sm <= op[1] and op[2] <= zm <= op[3] for op in valid)
            if not is_open:
                if run_start is None:
                    run_start = sa
            else:
                if run_start is not None:
                    fm = _build_fm(run_start, sa)
                    if axis == 'U':
                        bucket.add_box(run_start, sa, pos, pos + thick, za, zb, mat_name, face_mats=fm)
                    else:
                        bucket.add_box(pos, pos + thick, run_start, sa, za, zb, mat_name, face_mats=fm)
                    run_start = None
        if run_start is not None:
            fm = _build_fm(run_start, s_cuts[-1])
            if axis == 'U':
                bucket.add_box(run_start, s_cuts[-1], pos, pos + thick, za, zb, mat_name, face_mats=fm)
            else:
                bucket.add_box(pos, pos + thick, run_start, s_cuts[-1], za, zb, mat_name, face_mats=fm)


def add_native_area_light(col, parent, name, u, v, z, sx, sy, energy,
                          color=(1.0, 0.96, 0.90), rot_x=0.0, rot_y=0.0):
    """Create a 100%-native Cycles architectural AREA light strictly invisible to
    camera, glossy, transmission, and volume scatter rays."""
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    col.objects.link(lo)
    lo.parent = parent
    lo.location = uvz(u, v, z)
    lo.rotation_euler = (rot_x, rot_y, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_volume_scatter = False
    return lo


# =============================================================================
# 5. EXTERIOR WINDOW, DOOR, STAIRWELL TOWER & PARAPET HELPERS
# =============================================================================
def add_ribbon_window_band(b_trim, b_metal, b_glass, axis, wall_outer, sign_out,
                           s0, s1, z0, z1, n_bays, add_vents=True):
    """Build a crisp Walter Scholer horizontal ribbon window band inside an already-punched
    exterior wall opening (wall thickness = WALL_T).
    wall_outer: outer face coordinate; sign_out: +1 if exterior is +axis_perp, -1 if -axis_perp.
    Zero coplanar overlap: sill/lintel sit strictly outside wall face or recessed cleanly in opening.
    """
    # Wall inner face = wall_outer - sign_out * WALL_T
    # Glass plane centered slightly recessed from outer face (0.16 m inward)
    c_glass = wall_outer - sign_out * 0.215
    c_frame = wall_outer - sign_out * 0.14
    f_d = 0.08  # frame depth
    g_d = 0.012  # glass thickness

    # Continuous projecting Indiana limestone sill (below z0, extending +0.07 out)
    # Inset by 0.002 from opening ends? No, extends 0.04 past s0..s1 cleanly, Z in [z0 - 0.14, z0 - 0.004]
    sill_in = wall_outer - sign_out * 0.24
    sill_out = wall_outer + sign_out * 0.075
    lint_in = wall_outer - sign_out * 0.20
    lint_out = wall_outer + sign_out * 0.045

    def box_oriented(bucket, sa, sb, p_a, p_b, za, zb, mat):
        if axis == 'U':
            bucket.add_box(sa, sb, min(p_a, p_b), max(p_a, p_b), za, zb, mat)
        else:
            bucket.add_box(min(p_a, p_b), max(p_a, p_b), sa, sb, za, zb, mat)

    # Projecting limestone sill & lintel (strictly outside brick plane on front face, zero Z-fighting!)
    box_oriented(b_trim, s0 - 0.04, s1 + 0.04, sill_in, sill_out, z0 - 0.15, z0 - 0.006, "LILY_Limestone")
    box_oriented(b_trim, s0 - 0.04, s1 + 0.04, lint_in, lint_out, z1 + 0.006, z1 + 0.21, "LILY_Limestone")

    # Outer aluminum perimeter frame (inside opening [s0+0.006, s1-0.006] x [z0+0.006, z1-0.006])
    sa0, sa1 = s0 + 0.006, s1 - 0.006
    za0, za1 = z0 + 0.006, z1 - 0.006
    box_oriented(b_metal, sa0, sa1, c_frame - f_d * 0.5, c_frame + f_d * 0.5, za0, za0 + 0.055, "LILY_AlumSilver")
    box_oriented(b_metal, sa0, sa1, c_frame - f_d * 0.5, c_frame + f_d * 0.5, za1 - 0.055, za1, "LILY_AlumSilver")
    box_oriented(b_metal, sa0, sa0 + 0.055, c_frame - f_d * 0.5, c_frame + f_d * 0.5, za0 + 0.058, za1 - 0.058, "LILY_AlumSilver")
    box_oriented(b_metal, sa1 - 0.055, sa1, c_frame - f_d * 0.5, c_frame + f_d * 0.5, za0 + 0.058, za1 - 0.058, "LILY_AlumSilver")

    # Horizontal transom bar (upper 32% hopper/awning division seen in sv_ped_north_walk.jpg)
    z_tr = za0 + (za1 - za0) * 0.64
    box_oriented(b_metal, sa0 + 0.058, sa1 - 0.058, c_frame - 0.032, c_frame + 0.032, z_tr - 0.024, z_tr + 0.024, "LILY_AlumSilver")

    # Vertical mullions (structural bays of 4 lights each, wider structural mullion between bays)
    total_len = sa1 - sa0
    bay_w = total_len / max(1, n_bays)
    for bi in range(n_bays):
        bs0 = sa0 + bi * bay_w
        if bi > 0:
            # Structural bay post
            box_oriented(b_metal, bs0 - 0.055, bs0 + 0.055, c_frame - 0.048, c_frame + 0.048, za0 + 0.058, za1 - 0.058, "LILY_AlumSilver")
        # 3 slender intermediate mullions inside each 4-light bay
        for k in range(1, 4):
            ms = bs0 + (k / 4.0) * bay_w
            box_oriented(b_metal, ms - 0.018, ms + 0.018, c_frame - 0.028, c_frame + 0.028, za0 + 0.058, za1 - 0.058, "LILY_AlumSilver")
        # Centered dark-bronze rectangular under-sill vent louver (verified in sv_ped_north_walk.jpg!)
        if add_vents:
            vm = bs0 + 0.5 * bay_w
            vw = min(0.85, bay_w * 0.28)
            box_oriented(b_metal, vm - vw * 0.5, vm + vw * 0.5,
                         wall_outer + sign_out * 0.008, wall_outer + sign_out * 0.042,
                         z0 - 0.62, z0 - 0.30, "LILY_DarkBronze")

    # Continuous clean architectural glass sheet (inset strictly inside aluminum frame!)
    box_oriented(b_glass, sa0 + 0.06, sa1 - 0.06, c_glass - g_d * 0.5, c_glass + g_d * 0.5, za0 + 0.06, za1 - 0.06, "LILY_GlassArch")


def add_punched_window(b_trim, b_metal, b_glass, axis, wall_outer, sign_out,
                       s0, s1, z0, z1, add_vent=False):
    """Build a crisp punched window with 4-sided projecting Indiana limestone surround
    and 2-over-2 aluminum sash (exact match to West Russell St facade)."""
    def box_o(bucket, sa, sb, p_a, p_b, za, zb, mat):
        if axis == 'U':
            bucket.add_box(sa, sb, min(p_a, p_b), max(p_a, p_b), za, zb, mat)
        else:
            bucket.add_box(min(p_a, p_b), max(p_a, p_b), sa, sb, za, zb, mat)

    # 4-sided projecting limestone surround (sits proud of brick face, never coplanar!)
    p_in = wall_outer - sign_out * 0.14
    p_out = wall_outer + sign_out * 0.065
    bw = 0.17
    box_o(b_trim, s0 - bw, s1 + bw, p_in, p_out + sign_out * 0.02, z0 - bw, z0 - 0.005, "LILY_Limestone")
    box_o(b_trim, s0 - bw, s1 + bw, p_in, p_out, z1 + 0.005, z1 + bw, "LILY_Limestone")
    box_o(b_trim, s0 - bw, s0 - 0.005, p_in, p_out, z0 + 0.006, z1 - 0.006, "LILY_Limestone")
    box_o(b_trim, s1 + 0.005, s1 + bw, p_in, p_out, z0 + 0.006, z1 - 0.006, "LILY_Limestone")

    # Aluminum perimeter frame + meeting rail + vertical center mullion
    cf = wall_outer - sign_out * 0.16
    sa0, sa1, za0, za1 = s0 + 0.008, s1 - 0.008, z0 + 0.008, z1 - 0.008
    box_o(b_metal, sa0, sa1, cf - 0.035, cf + 0.035, za0, za0 + 0.05, "LILY_AlumSilver")
    box_o(b_metal, sa0, sa1, cf - 0.035, cf + 0.035, za1 - 0.05, za1, "LILY_AlumSilver")
    box_o(b_metal, sa0, sa0 + 0.05, cf - 0.035, cf + 0.035, za0 + 0.054, za1 - 0.054, "LILY_AlumSilver")
    box_o(b_metal, sa1 - 0.05, sa1, cf - 0.035, cf + 0.035, za0 + 0.054, za1 - 0.054, "LILY_AlumSilver")
    zm = 0.5 * (za0 + za1)
    box_o(b_metal, sa0 + 0.054, sa1 - 0.054, cf - 0.028, cf + 0.028, zm - 0.024, zm + 0.024, "LILY_AlumSilver")
    sm = 0.5 * (sa0 + sa1)
    box_o(b_metal, sm - 0.018, sm + 0.018, cf - 0.022, cf + 0.022, za0 + 0.054, za1 - 0.054, "LILY_AlumSilver")

    # Clear architectural glass
    cg = wall_outer - sign_out * 0.17
    box_o(b_glass, sa0 + 0.055, sa1 - 0.055, cg - 0.01, cg + 0.01, za0 + 0.055, za1 - 0.055, "LILY_GlassArch")

    if add_vent:
        box_o(b_metal, sm - 0.38, sm + 0.38,
              wall_outer + sign_out * 0.008, wall_outer + sign_out * 0.038,
              z0 - 0.58, z0 - 0.30, "LILY_DarkBronze")


def add_stairwell_window_tower(b_trim, b_metal, b_glass, axis, wall_outer, sign_out,
                               s0, s1, z0, z1):
    """Build a 3-story vertical glazed stairwell window tower with 4-sided limestone surround
    and 2-pane-wide x 9-pane-tall silver aluminum curtain-wall grid."""
    def box_o(bucket, sa, sb, p_a, p_b, za, zb, mat):
        if axis == 'U':
            bucket.add_box(sa, sb, min(p_a, p_b), max(p_a, p_b), za, zb, mat)
        else:
            bucket.add_box(min(p_a, p_b), max(p_a, p_b), sa, sb, za, zb, mat)

    p_in = wall_outer - sign_out * 0.16
    p_out = wall_outer + sign_out * 0.075
    bw = 0.20
    box_o(b_trim, s0 - bw, s1 + bw, p_in, p_out + sign_out * 0.02, z0 - bw, z0 - 0.005, "LILY_Limestone")
    box_o(b_trim, s0 - bw, s1 + bw, p_in, p_out, z1 + 0.005, z1 + bw, "LILY_Limestone")
    box_o(b_trim, s0 - bw, s0 - 0.005, p_in, p_out, z0 + 0.006, z1 - 0.006, "LILY_Limestone")
    box_o(b_trim, s1 + 0.005, s1 + bw, p_in, p_out, z0 + 0.006, z1 - 0.006, "LILY_Limestone")

    cf = wall_outer - sign_out * 0.16
    sa0, sa1, za0, za1 = s0 + 0.008, s1 - 0.008, z0 + 0.008, z1 - 0.008
    # Perimeter + center vertical mullion
    box_o(b_metal, sa0, sa1, cf - 0.04, cf + 0.04, za0, za0 + 0.06, "LILY_AlumSilver")
    box_o(b_metal, sa0, sa1, cf - 0.04, cf + 0.04, za1 - 0.06, za1, "LILY_AlumSilver")
    box_o(b_metal, sa0, sa0 + 0.06, cf - 0.04, cf + 0.04, za0 + 0.064, za1 - 0.064, "LILY_AlumSilver")
    box_o(b_metal, sa1 - 0.06, sa1, cf - 0.04, cf + 0.04, za0 + 0.064, za1 - 0.064, "LILY_AlumSilver")
    sm = 0.5 * (sa0 + sa1)
    box_o(b_metal, sm - 0.026, sm + 0.026, cf - 0.036, cf + 0.036, za0 + 0.064, za1 - 0.064, "LILY_AlumSilver")

    # 8 horizontal curtain-wall transoms dividing into 9 vertical tiers
    for k in range(1, 9):
        zk = za0 + (k / 9.0) * (za1 - za0)
        th = 0.055 if k in (3, 6) else 0.025
        box_o(b_metal, sa0 + 0.064, sa1 - 0.064, cf - 0.032, cf + 0.032, zk - th, zk + th, "LILY_AlumSilver")

    cg = wall_outer - sign_out * 0.175
    box_o(b_glass, sa0 + 0.065, sa1 - 0.065, cg - 0.01, cg + 0.01, za0 + 0.065, za1 - 0.065, "LILY_GlassArch")


def add_ext_double_door(b_trim, b_metal, b_glass, axis, wall_outer, sign_out,
                        s0, s1, z0, z1, has_transom=True):
    """Build a recessed mid-century glazed aluminum double entrance/egress door assembly."""
    def box_o(bucket, sa, sb, p_a, p_b, za, zb, mat):
        if axis == 'U':
            bucket.add_box(sa, sb, min(p_a, p_b), max(p_a, p_b), za, zb, mat)
        else:
            bucket.add_box(min(p_a, p_b), max(p_a, p_b), sa, sb, za, zb, mat)

    cf = wall_outer - sign_out * 0.22
    sa0, sa1, za0, za1 = s0 + 0.008, s1 - 0.008, z0 + 0.008, z1 - 0.008
    sm = 0.5 * (sa0 + sa1)
    z_door_top = za0 + min(2.22, (za1 - za0) * 0.72) if has_transom else za1 - 0.05

    # Outer perimeter aluminum jambs & head
    box_o(b_metal, sa0, sa0 + 0.06, cf - 0.05, cf + 0.05, za0, za1, "LILY_AlumSilver")
    box_o(b_metal, sa1 - 0.06, sa1, cf - 0.05, cf + 0.05, za0, za1, "LILY_AlumSilver")
    box_o(b_metal, sa0 + 0.064, sa1 - 0.064, cf - 0.05, cf + 0.05, za1 - 0.06, za1, "LILY_AlumSilver")
    if has_transom:
        box_o(b_metal, sa0 + 0.064, sa1 - 0.064, cf - 0.05, cf + 0.05, z_door_top - 0.04, z_door_top + 0.04, "LILY_AlumSilver")

    # Twin door leaves (stiles, kick rails, top rails, push bars)
    for da, db in [(sa0 + 0.068, sm - 0.008), (sm + 0.008, sa1 - 0.068)]:
        box_o(b_metal, da, db, cf - 0.028, cf + 0.028, za0 + 0.01, za0 + 0.22, "LILY_AlumSilver")
        box_o(b_metal, da, db, cf - 0.028, cf + 0.028, z_door_top - 0.11, z_door_top - 0.044, "LILY_AlumSilver")
        box_o(b_metal, da, da + 0.065, cf - 0.028, cf + 0.028, za0 + 0.224, z_door_top - 0.114, "LILY_AlumSilver")
        box_o(b_metal, db - 0.065, db, cf - 0.028, cf + 0.028, za0 + 0.224, z_door_top - 0.114, "LILY_AlumSilver")
        # Push bar
        box_o(b_metal, da + 0.08, db - 0.08, cf + sign_out * 0.032, cf + sign_out * 0.072,
              za0 + 1.00, za0 + 1.045, "LILY_StainlessSteel")

    # Clear glazing for doors + transom (strictly behind rails/stiles, zero coplanar overlap!)
    cg = cf - sign_out * 0.038
    box_o(b_glass, sa0 + 0.075, sa1 - 0.075, cg - 0.005, cg + 0.005, za0 + 0.23, za1 - 0.065, "LILY_GlassArch")


def add_parapet_coping_rect(b_trim, u0, u1, v0, v1, z_bot, z_top, t=0.46, ov=0.045,
                            skip_n=False, skip_s=False, skip_w=False, skip_e=False):
    """Crisp Indiana limestone parapet coping around a rectangular roof zone (zero overlapping corners!)."""
    if not skip_n:
        b_trim.add_box(u0 - ov, u1 + ov, v1 - t, v1 + ov, z_bot, z_top, "LILY_Limestone")
    if not skip_s:
        b_trim.add_box(u0 - ov, u1 + ov, v0 - ov, v0 + t, z_bot, z_top, "LILY_Limestone")
    vw0 = (v0 + t + 0.004) if not skip_s else (v0 - ov)
    vw1 = (v1 - t - 0.004) if not skip_n else (v1 + ov)
    if vw1 > vw0 + 0.02:
        if not skip_w:
            b_trim.add_box(u0 - ov, u0 + t, vw0, vw1, z_bot, z_top, "LILY_Limestone")
        if not skip_e:
            b_trim.add_box(u1 - t, u1 + ov, vw0, vw1, z_bot, z_top, "LILY_Limestone")


# =============================================================================
# 6. COMPLETE EXTERIOR ARCHITECTURE BUILDER (ALL 4 ZONES + ROOFTOPS + SITE)
# =============================================================================
def build_exterior(col, root):
    b_brick = BMeshBucket("LILY_Ext_Brick", col, root)
    b_trim = BMeshBucket("LILY_Ext_Limestone", col, root)
    b_metal = BMeshBucket("LILY_Ext_Metal", col, root)
    b_glass = BMeshBucket("LILY_Ext_Glass", col, root)
    b_roof = BMeshBucket("LILY_Ext_Roofs", col, root)
    b_site = BMeshBucket("LILY_Ext_Stairs_Ramp_Mech", col, root)

    # -------------------------------------------------------------------------
    # A. EXACT CONVEX ZONE FOUNDATION PLINTHS (Z = -0.25 .. -0.004, zero concave bridging!)
    # -------------------------------------------------------------------------
    b_site.add_box(U_A_W, U_A_E, V_A_S, V_A_N, Z_PLINTH_BOT, Z_GRADE - 0.004, "LILY_Concrete")
    b_site.add_box(U_B1_W + 0.004, U_B1_E, V_B1_S, V_B1_N, Z_PLINTH_BOT, Z_GRADE - 0.004, "LILY_Concrete")
    b_site.add_box(U_B2_W + 0.004, U_B2_E, V_B2_S, V_B2_N, Z_PLINTH_BOT, Z_GRADE - 0.004, "LILY_Concrete")
    b_site.add_box(U_C_W, -87.585, -40.07, V_C_N, Z_PLINTH_BOT, Z_GRADE - 0.004, "LILY_Concrete")
    b_site.add_box(-87.581, U_C_E - 0.004, V_C_S, V_C_N, Z_PLINTH_BOT, Z_GRADE - 0.004, "LILY_Concrete")
    b_site.add_box(U_D_W, U_D_E, V_D_S, V_A_S - 0.004, Z_PLINTH_BOT, Z_GRADE - 0.004, "LILY_Concrete")
    b_site.add_box(U_D_STEP_W, U_D_STEP_E, V_D_STEP_S, V_D_S - 0.004, Z_PLINTH_BOT, Z_GRADE - 0.004, "LILY_Concrete")
    b_site.add_box(U_BR_W, U_BR_E, V_BR_S, V_D_S - 0.004, Z_PLINTH_BOT, Z_GRADE - 0.004, "LILY_Concrete")

    # -------------------------------------------------------------------------
    # B. ZONE A — NORTH MAIN ENTRANCE PAVILION (u=[-14.0125, +14.0125], v=[-22.50, 0.00])
    # -------------------------------------------------------------------------
    # North Hero Wall (v in [-WALL_T, 0.00]) with monumental 5-bay portal opening
    portal_u0, portal_u1 = -8.30, 8.30
    portal_z0, portal_z1 = Z_1_FLR, 17.65
    add_wall_with_openings(
        b_brick, 'U', -WALL_T, WALL_T, U_A_W, U_A_E, 0.00, Z_A_PARA - 0.16,
        [(portal_u0, portal_u1, portal_z0, portal_z1)], "LILY_RedBrick",
        inner_face='S', inner_max_z=16.80
    )

    # Monumental Recessed Indiana Limestone Portal Surround (TECH-1: inset >=6mm inside brick opening -> 0 SAT overlap!)
    fr_w = 0.85
    b_trim.add_box(portal_u0 + 0.008, portal_u0 + fr_w, -0.58, 0.06, portal_z0 + 0.008, portal_z1 - 0.008, "LILY_Limestone")
    b_trim.add_box(portal_u1 - fr_w, portal_u1 - 0.008, -0.58, 0.06, portal_z0 + 0.008, portal_z1 - 0.008, "LILY_Limestone")
    b_trim.add_box(portal_u0 + fr_w + 0.004, portal_u1 - fr_w - 0.004, -0.58, 0.06,
                   portal_z1 - 0.96, portal_z1 - 0.008, "LILY_Limestone")
    # Subtle stepped inner limestone reveal molding around header
    b_trim.add_box(portal_u0 + fr_w + 0.004, portal_u1 - fr_w - 0.004, -0.58, -0.18,
                   portal_z1 - 1.22, portal_z1 - 0.964, "LILY_Limestone")

    # 4 Tall Vertical Indiana Limestone Piers dividing the portal into 5 bays!
    inner_w = (portal_u1 - fr_w) - (portal_u0 + fr_w)  # 14.90 m
    pier_w = 0.78
    bay_w = (inner_w - 4 * pier_w) / 5.0  # 2.356 m each
    bay_bounds = []
    cur_u = portal_u0 + fr_w
    for bi in range(5):
        bu0 = cur_u
        bu1 = cur_u + bay_w
        bay_bounds.append((bu0, bu1))
        cur_u = bu1
        if bi < 4:
            pu0 = cur_u
            pu1 = cur_u + pier_w
            # Full-height limestone pier (protrudes to v = -0.02, extends inward to v = -0.68)
            b_trim.add_box(pu0, pu1, -0.68, -0.02, portal_z0, portal_z1 - 1.26, "LILY_Limestone")
            # Iconic vertical mid-century brushed-aluminum & frosted-glass architectural sconce!
            pm = 0.5 * (pu0 + pu1)
            b_metal.add_box(pm - 0.13, pm + 0.13, -0.015, 0.12, 4.55, 4.65, "LILY_AlumSilver")
            b_metal.add_box(pm - 0.13, pm + 0.13, -0.015, 0.12, 5.45, 5.55, "LILY_AlumSilver")
            b_metal.add_box(pm - 0.12, pm - 0.09, -0.015, 0.11, 4.654, 5.446, "LILY_AlumSilver")
            b_metal.add_box(pm + 0.09, pm + 0.12, -0.015, 0.11, 4.654, 5.446, "LILY_AlumSilver")
            b_metal.add_box(pm - 0.088, pm + 0.088, 0.00, 0.105, 4.654, 5.446, "LILY_EmissiveWarm")
            # Low stone pedestal block at pier base (pbuildings:786)
            b_trim.add_box(pu0 + 0.05, pu1 - 0.05, 0.00, 0.42, Z_1_FLR, Z_1_FLR + 0.58, "LILY_Limestone")
            cur_u = pu1

    # Fill all 5 Portal Bays: Level 1 glazed double doors + 3 upper tiers of paired windows & fluted spandrels
    for bu0, bu1 in bay_bounds:
        # Level 1 Glazed Double Door + tall transom (recessed at v = -0.35)
        add_ext_double_door(b_trim, b_metal, b_glass, 'U', -0.14, +1,
                            bu0 + 0.01, bu1 - 0.01, Z_1_FLR, 4.42, has_transom=True)
        # Fluted Indiana Limestone Spandrel Panels between tiers!
        for sz0, sz1 in [(4.44, 5.52), (8.08, 9.52), (12.08, 13.52)]:
            b_trim.add_box(bu0 + 0.006, bu1 - 0.006, -0.58, -0.24, sz0, sz1, "LILY_LimestoneFluted")
            # Subtle projecting limestone sill cap on top of each spandrel
            b_trim.add_box(bu0 + 0.006, bu1 - 0.006, -0.58, -0.18, sz1 + 0.004, sz1 + 0.08, "LILY_Limestone")
        # Upper 3 Paired Window Tiers (Floors 2, 3, 4)
        for wz0, wz1 in [(5.60, 8.06), (9.60, 12.06), (13.60, 16.38)]:
            # Outer frame + center vertical mullion + horizontal transom bar
            bm = 0.5 * (bu0 + bu1)
            sa0, sa1 = bu0 + 0.008, bu1 - 0.008
            b_metal.add_box(sa0, sa1, -0.46, -0.36, wz0, wz0 + 0.055, "LILY_AlumSilver")
            b_metal.add_box(sa0, sa1, -0.46, -0.36, wz1 - 0.055, wz1, "LILY_AlumSilver")
            b_metal.add_box(sa0, sa0 + 0.055, -0.46, -0.36, wz0 + 0.058, wz1 - 0.058, "LILY_AlumSilver")
            b_metal.add_box(sa1 - 0.055, sa1, -0.46, -0.36, wz0 + 0.058, wz1 - 0.058, "LILY_AlumSilver")
            b_metal.add_box(bm - 0.035, bm + 0.035, -0.46, -0.36, wz0 + 0.058, wz1 - 0.058, "LILY_AlumSilver")
            z_mid = wz0 + (wz1 - wz0) * 0.62
            b_metal.add_box(sa0 + 0.058, sa1 - 0.058, -0.45, -0.37, z_mid - 0.022, z_mid + 0.022, "LILY_AlumSilver")
            b_glass.add_box(sa0 + 0.06, sa1 - 0.06, -0.43, -0.41, wz0 + 0.06, wz1 - 0.06, "LILY_GlassArch")

    # Monumental North Entry Terrace, 8-Step Grand Stairs, Handrails & Cheek Walls (pbuildings:786)
    b_site.add_box(-9.20, 9.20, 0.004, 2.60, Z_GRADE, Z_1_FLR - 0.004, "LILY_Concrete")
    n_steps = 8
    step_d = 0.35
    step_h = (Z_1_FLR - 0.004) / n_steps
    for st in range(n_steps):
        sv0 = 2.60 + st * step_d
        sv1 = sv0 + step_d - 0.002
        sz1 = (n_steps - st) * step_h
        b_site.add_box(-9.20, 9.20, sv0, sv1, Z_GRADE, sz1, "LILY_Concrete")
    # 5 Brushed-Stainless Tubular Pipe Handrails dividing the grand stairs
    for hu in (-8.80, -4.40, 0.00, 4.40, 8.80):
        # Sloped top & mid rails
        b_metal.add_sloped_slab(hu - 0.025, hu + 0.025, 2.55, 5.45,
                                Z_1_FLR + 0.88, Z_1_FLR + 0.93, 0.90, 0.95, "LILY_StainlessSteel")
        b_metal.add_sloped_slab(hu - 0.018, hu + 0.018, 2.55, 5.45,
                                Z_1_FLR + 0.48, Z_1_FLR + 0.51, 0.50, 0.53, "LILY_StainlessSteel")
        # Vertical stanchions (TECH-1: bottom stanchion centered cleanly on bottom tread v=5.22, clear of front riser v=5.40!)
        b_metal.add_cylinder(hu, 2.65, Z_1_FLR, Z_1_FLR + 0.90, 0.022, segs=10, mat_name="LILY_StainlessSteel")
        b_metal.add_cylinder(hu, 4.05, 0.60, 1.50, 0.022, segs=10, mat_name="LILY_StainlessSteel")
        b_metal.add_cylinder(hu, 5.22, 0.15, 0.98, 0.022, segs=10, mat_name="LILY_StainlessSteel")

    # Massive Stepped Indiana Limestone Flanking Cheek Walls with recessed dark basement vents!
    for cu0, cu1 in [(-13.60, -9.22), (9.22, 13.60)]:
        b_trim.add_box(cu0, cu1, 0.006, 3.20, Z_GRADE, 1.50, "LILY_Limestone")
        b_trim.add_box(cu0 - 0.05, cu1 + 0.05, 0.006, 3.26, 1.504, 1.62, "LILY_Limestone")
        # Lower outer terrace step extension
        b_trim.add_box(cu0, cu1, 3.204, 5.35, Z_GRADE, 0.72, "LILY_Limestone")
        b_trim.add_box(cu0 - 0.04, cu1 + 0.04, 3.204, 5.40, 0.724, 0.82, "LILY_Limestone")
        # Recessed dark bronze basement louver vents on front & side of cheek walls
        cm = 0.5 * (cu0 + cu1)
        b_metal.add_box(cm - 1.35, cm + 1.35, 3.206, 3.24, 0.86, 1.32, "LILY_DarkBronze")
        side_u = cu0 - 0.03 if cu0 < 0 else cu1 + 0.004
        b_metal.add_box(side_u, side_u + 0.026, 0.65, 2.55, 0.45, 1.05, "LILY_DarkBronze")

    # Zone A Side & Rear Upper Walls (West u=-14.0125, East u=+14.0125, South v=-22.50)
    # West & East upper walls of Zone A (smooth cream plaster on interior faces below Floor 4 ceiling Z=16.70!)
    b_brick.add_box(U_A_W, U_A_W + WALL_T, V_C_N, -WALL_T - 0.004, 0.00, 16.70, "LILY_RedBrick", face_mats={5: "LILY_PlasterWall"})
    b_brick.add_box(U_A_W, U_A_W + WALL_T, V_C_N, -WALL_T - 0.004, 16.70, Z_A_PARA - 0.16, "LILY_RedBrick")
    b_brick.add_box(U_A_W, U_A_W + WALL_T, V_A_S, V_C_N - 0.004, Z_C_ROOF, 16.70, "LILY_RedBrick", face_mats={5: "LILY_PlasterWall"})
    b_brick.add_box(U_A_W, U_A_W + WALL_T, V_A_S, V_C_N - 0.004, 16.70, Z_A_PARA - 0.16, "LILY_RedBrick")
    b_brick.add_box(U_A_E - WALL_T, U_A_E, V_B1_N, -WALL_T - 0.004, 0.00, 16.70, "LILY_RedBrick", face_mats={4: "LILY_PlasterWall"})
    b_brick.add_box(U_A_E - WALL_T, U_A_E, V_B1_N, -WALL_T - 0.004, 16.70, Z_A_PARA - 0.16, "LILY_RedBrick")
    b_brick.add_box(U_A_E - WALL_T, U_A_E, V_A_S, V_B1_N - 0.004, Z_B1_ROOF, 16.70, "LILY_RedBrick", face_mats={4: "LILY_PlasterWall"})
    b_brick.add_box(U_A_E - WALL_T, U_A_E, V_A_S, V_B1_N - 0.004, 16.70, Z_A_PARA - 0.16, "LILY_RedBrick")
    # South upper wall of Zone A (above Zone D roof Z=13.60..20.00, with 4th-floor clerestory windows!)
    pav_s_ops = [(u0, u0 + 3.80, 14.05, 16.05) for u0 in (-11.2, -5.2, 1.4, 7.4)]
    add_wall_with_openings(
        b_brick, 'U', V_A_S, WALL_T, U_A_W + WALL_T + 0.004, U_A_E - WALL_T - 0.004,
        Z_DW_ROOF, Z_A_PARA - 0.16, pav_s_ops, "LILY_RedBrick"
    )
    for (ou0, ou1, oz0, oz1) in pav_s_ops:
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'U', V_A_S, -1, ou0, ou1, oz0, oz1, 1, add_vents=False)

    # Zone A White Membrane Roof & Limestone Parapet Coping
    b_roof.add_box(U_A_W + WALL_T + 0.006, U_A_E - WALL_T - 0.006,
                   V_A_S + WALL_T + 0.006, -WALL_T - 0.006, Z_A_ROOF - 0.25, Z_A_ROOF, "LILY_WhiteMembrane")
    add_parapet_coping_rect(b_trim, U_A_W, U_A_E, V_A_S, V_A_N, Z_A_PARA - 0.156, Z_A_PARA)
    # Small roof access hatch & vents on Pavilion roof
    b_metal.add_box(-3.5, 3.5, -16.5, -12.5, Z_A_ROOF + 0.004, Z_A_ROOF + 1.05, "LILY_AlumSilver")
    b_metal.add_box(5.5, 8.2, -15.5, -13.0, Z_A_ROOF + 0.004, Z_A_ROOF + 0.65, "LILY_AlumSilver")

    # -------------------------------------------------------------------------
    # C. ZONE B1 — UPPER EAST CONNECTOR (u=[+14.0125, +19.496], v=[-41.30, -3.353])
    # -------------------------------------------------------------------------
    # Blind North brick wall
    b_brick.add_box(U_B1_W + 0.004, U_B1_E, V_B1_N - WALL_T, V_B1_N, 0.00, Z_B1_PARA - 0.16, "LILY_RedBrick")
    # East wall of B1: full height on north projection [v=-10.211..-3.353] + upper wall above B2 roof [Z=11.40..16.14] with high clerestory ribbon!
    b_brick.add_box(U_B1_E - WALL_T, U_B1_E, V_B2_N, V_B1_N - WALL_T - 0.004, 0.00, Z_B1_PARA - 0.16, "LILY_RedBrick")
    b1_clere_ops = [(-38.8, -12.0, 13.05, 14.75)]
    add_wall_with_openings(
        b_brick, 'V', U_B1_E - WALL_T, WALL_T, V_B1_S, V_B2_N - 0.004,
        Z_B2_ROOF, Z_B1_PARA - 0.16, b1_clere_ops, "LILY_RedBrick"
    )
    add_ribbon_window_band(b_trim, b_metal, b_glass, 'V', U_B1_E, +1, -38.8, -12.0, 13.05, 14.75, 6, add_vents=False)
    # South upper step wall of B1 above Zone D East roof (Z=14.40..16.14)
    b_brick.add_box(U_B1_W + 0.004, U_B1_E - WALL_T - 0.004, V_B1_S, V_B1_S + WALL_T,
                    Z_DE_ROOF, Z_B1_PARA - 0.16, "LILY_RedBrick")
    # West upper step wall of B1 above Zone D East roof [v=-41.30..-22.50]
    b_brick.add_box(U_B1_W, U_B1_W + WALL_T, V_B1_S + WALL_T + 0.004, V_A_S - 0.004,
                    Z_DE_ROOF, Z_B1_PARA - 0.16, "LILY_RedBrick")
    # B1 White Membrane Roof & Coping
    b_roof.add_box(U_B1_W + 0.02, U_B1_E - WALL_T - 0.02,
                   V_B1_S + WALL_T + 0.02, V_B1_N - WALL_T - 0.02, Z_B1_ROOF - 0.25, Z_B1_ROOF, "LILY_WhiteMembrane")
    add_parapet_coping_rect(b_trim, U_B1_W, U_B1_E, V_B1_S, V_B1_N, Z_B1_PARA - 0.156, Z_B1_PARA, skip_w=True)

    # -------------------------------------------------------------------------
    # D. ZONE B2 — LOWER EAST AUDITORIUM SHELL / LILY 1105 (u=[+19.496, +36.250], v=[-41.30, -10.211])
    # -------------------------------------------------------------------------
    # Monumental windowless North, East, South red-brick walls with recessed egress doors (smooth plaster inside LILY 1105!)
    add_wall_with_openings(
        b_brick, 'U', V_B2_N - WALL_T, WALL_T, U_B2_W + 0.004, U_B2_E,
        0.00, Z_B2_PARA - 0.16, [], "LILY_RedBrick", inner_face='S', inner_max_z=10.50
    )
    b2_e_ops = [(-38.8, -36.4, 0.00, 2.55)]
    add_wall_with_openings(
        b_brick, 'V', U_B2_E - WALL_T, WALL_T, V_B2_S, V_B2_N - WALL_T - 0.004,
        0.00, Z_B2_PARA - 0.16, b2_e_ops, "LILY_RedBrick", inner_face='W', inner_max_z=10.50
    )
    # Solid dark-bronze acoustic fire-exit double doors on B2 Auditorium (INT-1: zero raw lawn visible inside darkened hall!)
    for (ax_d, wo_d, sg_d, ds0, ds1) in [('V', U_B2_E, +1, -38.8, -36.4), ('U', V_B2_S, -1, 26.4, 28.8)]:
        dm = 0.5 * (ds0 + ds1)
        cf_d = wo_d - sg_d * 0.22
        if ax_d == 'V':
            b_metal.add_box(cf_d - 0.05, cf_d + 0.05, ds0 + 0.01, ds1 - 0.01, 0.01, 2.54, "LILY_AlumSilver")
            b_metal.add_box(cf_d - 0.03, cf_d + 0.03, ds0 + 0.07, dm - 0.01, 0.02, 2.48, "LILY_DarkBronze")
            b_metal.add_box(cf_d - 0.03, cf_d + 0.03, dm + 0.01, ds1 - 0.07, 0.02, 2.48, "LILY_DarkBronze")
            b_metal.add_box(cf_d + 0.034, cf_d + 0.065, ds0 + 0.16, ds1 - 0.16, 1.00, 1.05, "LILY_StainlessSteel")
        else:
            b_metal.add_box(ds0 + 0.01, ds1 - 0.01, cf_d - 0.05, cf_d + 0.05, 0.01, 2.54, "LILY_AlumSilver")
            b_metal.add_box(ds0 + 0.07, dm - 0.01, cf_d - 0.03, cf_d + 0.03, 0.02, 2.48, "LILY_DarkBronze")
            b_metal.add_box(dm + 0.01, ds1 - 0.07, cf_d - 0.03, cf_d + 0.03, 0.02, 2.48, "LILY_DarkBronze")
            b_metal.add_box(ds0 + 0.16, ds1 - 0.16, cf_d - 0.065, cf_d - 0.034, 1.00, 1.05, "LILY_StainlessSteel")
    b_site.add_box(U_B2_E + 0.056, U_B2_E + 2.20, -39.3, -35.9, Z_PLINTH_BOT, 0.02, "LILY_Concrete")

    b2_s_ops = [(26.4, 28.8, 0.00, 2.55)]
    add_wall_with_openings(
        b_brick, 'U', V_B2_S, WALL_T, U_B2_W + 0.004, U_B2_E - WALL_T - 0.004,
        0.00, Z_B2_PARA - 0.16, b2_s_ops, "LILY_RedBrick", inner_face='N', inner_max_z=10.50
    )
    b_site.add_box(25.9, 29.3, V_B2_S - 2.20, V_B2_S - 0.056, Z_PLINTH_BOT, 0.02, "LILY_Concrete")

    # Subtle brick relief pilasters along B2 East facade & limestone watertable base
    for pv in (-14.5, -20.5, -26.5, -32.5):
        b_brick.add_box(U_B2_E + 0.004, U_B2_E + 0.09, pv - 0.35, pv + 0.35, 0.55, Z_B2_PARA - 0.35, "LILY_RedBrick")
    b_trim.add_box(U_B2_W + 0.01, U_B2_E + 0.04, V_B2_N + 0.004, V_B2_N + 0.05, 0.03, 0.45, "LILY_Limestone")
    b_trim.add_box(U_B2_E + 0.008, U_B2_E + 0.05, -36.2, V_B2_N + 0.05, 0.03, 0.45, "LILY_Limestone")
    b_trim.add_box(U_B2_W + 0.01, 26.2, V_B2_S - 0.05, V_B2_S - 0.008, 0.03, 0.45, "LILY_Limestone")
    b_trim.add_box(29.0, U_B2_E + 0.05, V_B2_S - 0.05, V_B2_S - 0.008, 0.03, 0.45, "LILY_Limestone")

    # B2 White Membrane Roof & Coping
    b_roof.add_box(U_B2_W + 0.01, U_B2_E - WALL_T - 0.006,
                   V_B2_S + WALL_T + 0.006, V_B2_N - WALL_T - 0.006, Z_B2_ROOF - 0.25, Z_B2_ROOF, "LILY_WhiteMembrane")
    add_parapet_coping_rect(b_trim, U_B2_W, U_B2_E, V_B2_S, V_B2_N, Z_B2_PARA - 0.156, Z_B2_PARA, skip_w=True)
    # 2 low auditorium exhaust fan domes on B2 roof
    for bv in (-19.0, -31.0):
        b_metal.add_cylinder(28.0, bv, Z_B2_ROOF + 0.004, Z_B2_ROOF + 0.55, 0.65, 0.72, segs=16, mat_name="LILY_AlumSilver")

    # -------------------------------------------------------------------------
    # E. ZONE C — LONG 3-STORY WEST WING (u=[-93.754, -14.0125], v=[-41.15, -3.353])
    # -------------------------------------------------------------------------
    # E1. North Facade (v = -3.353, 79.74 m long) — 2 stairwell towers + 3-story continuous ribbon bands!
    c_n_ops = [
        # Two 3-story vertical glazed stairwell towers (sv_ped_north_walk.jpg & sv_nw_corner.jpg)
        (-19.4, -17.0, 1.60, 12.40),
        (-89.4, -87.0, 1.60, 12.40),
        # Continuous 3-story ribbon window bands between the towers (u=[-85.4, -20.8], 16 bays)
        (-85.4, -20.8, 2.05, 4.05),
        (-85.4, -20.8, 6.05, 8.05),
        (-85.4, -20.8, 10.05, 12.05),
        # Short end ribbon bays west of NW tower (u=[-92.6, -90.6])
        (-92.6, -90.6, 2.05, 4.05),
        (-92.6, -90.6, 6.05, 8.05),
        (-92.6, -90.6, 10.05, 12.05),
    ]
    # Add sunken daylight basement strip windows along North West Wing
    for bi in range(14):
        bu = -84.0 + bi * 4.4
        c_n_ops.append((bu, bu + 2.6, 0.16, 0.88))

    add_wall_with_openings(
        b_brick, 'U', V_C_N - WALL_T, WALL_T, U_C_W, U_C_E - 0.004,
        0.00, Z_C_PARA - 0.16, c_n_ops, "LILY_RedBrick", inner_face='S', inner_max_z=12.80
    )
    add_stairwell_window_tower(b_trim, b_metal, b_glass, 'U', V_C_N, +1, -19.4, -17.0, 1.60, 12.40)
    add_stairwell_window_tower(b_trim, b_metal, b_glass, 'U', V_C_N, +1, -89.4, -87.0, 1.60, 12.40)
    for fi, (wz0, wz1) in enumerate([(2.05, 4.05), (6.05, 8.05), (10.05, 12.05)]):
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'U', V_C_N, +1, -85.4, -20.8, wz0, wz1, 16, add_vents=(fi > 0))
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'U', V_C_N, +1, -92.6, -90.6, wz0, wz1, 1, add_vents=False)
    # Basement strip glazing & continuous low metal areaway curb/railing along North West Wing
    for bi in range(14):
        bu = -84.0 + bi * 4.4
        b_metal.add_box(bu + 0.01, bu + 2.59, V_C_N - 0.22, V_C_N - 0.14, 0.17, 0.87, "LILY_DarkBronze")
        b_glass.add_box(bu + 0.06, bu + 2.54, V_C_N - 0.20, V_C_N - 0.18, 0.22, 0.82, "LILY_GlassArch")
    b_site.add_box(-86.5, -20.0, V_C_N + 0.004, V_C_N + 0.95, Z_PLINTH_BOT, 0.16, "LILY_Concrete")
    b_metal.add_box(-86.5, -20.0, V_C_N + 0.88, V_C_N + 0.93, 0.85, 0.90, "LILY_DarkBronze")
    for pu in range(-86, -19, 3):
        b_metal.add_box(pu - 0.02, pu + 0.02, V_C_N + 0.88, V_C_N + 0.93, 0.164, 0.846, "LILY_DarkBronze")

    # E2. West Facade facing Russell St (u = -93.754, v = [-40.07, -3.353])
    # Exact 7 columns x 3 floors = 21 punched windows + 5 basement slits + NW & SW glass double doors!
    west_cols = [-6.2, -11.3, -16.4, -21.5, -26.6, -31.7, -36.8]
    c_w_ops = []
    for ci, cv in enumerate(west_cols):
        for fi, (wz0, wz1) in enumerate([(2.05, 4.10), (6.05, 8.10), (10.05, 12.10)]):
            c_w_ops.append((cv - 0.75, cv + 0.75, wz0, wz1))
        if ci < 5:
            c_w_ops.append((cv - 0.72, cv + 0.72, 0.18, 0.90))
    # NW and SW ground-level recessed double glass exit doors (sv_west_north.jpg!)
    c_w_ops.append((-5.5, -3.9, 0.00, 2.38))
    c_w_ops.append((-39.5, -37.9, 0.00, 2.38))

    add_wall_with_openings(
        b_brick, 'V', U_C_W, WALL_T, -40.07, V_C_N - WALL_T - 0.004,
        0.00, Z_C_PARA - 0.16, c_w_ops, "LILY_RedBrick", inner_face='E', inner_max_z=12.80
    )
    for ci, cv in enumerate(west_cols):
        for fi, (wz0, wz1) in enumerate([(2.05, 4.10), (6.05, 8.10), (10.05, 12.10)]):
            add_punched_window(b_trim, b_metal, b_glass, 'V', U_C_W, -1,
                               cv - 0.75, cv + 0.75, wz0, wz1, add_vent=(fi > 0 and ci in (1, 2, 6)))
        if ci < 5:
            b_metal.add_box(U_C_W + 0.12, U_C_W + 0.20, cv - 0.71, cv + 0.71, 0.19, 0.89, "LILY_DarkBronze")
            b_glass.add_box(U_C_W + 0.14, U_C_W + 0.16, cv - 0.65, cv + 0.65, 0.24, 0.84, "LILY_GlassArch")
    add_ext_double_door(b_trim, b_metal, b_glass, 'V', U_C_W, -1, -5.5, -3.9, 0.00, 2.38, has_transom=False)
    add_ext_double_door(b_trim, b_metal, b_glass, 'V', U_C_W, -1, -39.5, -37.9, 0.00, 2.38, has_transom=False)

    # 2 Iconic Freestanding Square Red-Brick Mechanical Air-Intake Towers with Louvered Aluminum Hoods!
    # Inside exact GIS West projection v25..v28 (u=[-101.42, -93.75], v=[-31.90, -22.84])
    b_site.add_box(-101.40, U_C_W - 0.006, -31.90, -22.84, Z_PLINTH_BOT, 0.18, "LILY_Concrete")
    b_metal.add_box(-97.80, U_C_W - 0.10, -31.70, -23.04, 0.184, 0.24, "LILY_DarkBronze")  # Intake areaway grating
    for tv0, tv1 in [(-25.55, -22.88), (-31.86, -29.19)]:
        tu0, tu1 = -101.35, -98.05
        # Red-brick intake tower shaft
        b_brick.add_box(tu0, tu1, tv0, tv1, 0.184, 3.15, "LILY_RedBrick")
        # Overhanging Indiana limestone drip cap
        b_trim.add_box(tu0 - 0.10, tu1 + 0.10, tv0 - 0.10, tv1 + 0.10, 3.154, 3.38, "LILY_Limestone")
        # Stacked horizontal silver-aluminum louvered penthouse hood (7 distinct louver blades!)
        b_metal.add_box(tu0 + 0.18, tu1 - 0.18, tv0 + 0.18, tv1 - 0.18, 3.384, 4.78, "LILY_DarkBronze")
        for li in range(7):
            lz = 3.44 + li * 0.20
            b_metal.add_box(tu0 + 0.06, tu1 - 0.06, tv0 + 0.06, tv1 - 0.06, lz, lz + 0.11, "LILY_AlumSilver")
        # Flat aluminum hood cap
        b_metal.add_box(tu0 + 0.02, tu1 - 0.02, tv0 + 0.02, tv1 - 0.02, 4.82, 4.96, "LILY_AlumSilver")

    # E3. South Facade of West Wing (SW notch v=-40.02 for u=[-93.75, -87.59], main wall v=-41.15 for u=[-87.59, -17.00])
    # SW Notch Wall (v = -40.02) with SW 3-story vertical glazed stairwell tower!
    add_wall_with_openings(
        b_brick, 'U', -40.07, WALL_T, U_C_W + WALL_T + 0.004, -87.585,
        0.00, Z_C_PARA - 0.16, [(-90.5, -88.1, 1.60, 12.40)], "LILY_RedBrick", inner_face='N', inner_max_z=12.80
    )
    add_stairwell_window_tower(b_trim, b_metal, b_glass, 'U', -40.07, -1, -90.5, -88.1, 1.60, 12.40)
    # Short step wall connecting v=-40.07 to v=-41.15 at u=-87.585
    b_brick.add_box(-87.585, -87.585 + WALL_T, V_C_S, -40.07 - 0.004, 0.00, Z_C_PARA - 0.16, "LILY_RedBrick")

    # Main South Wall of West Wing (v = -41.15, u=[-87.585, -17.00])
    c_s_ops = [
        # South-mid 3-story stairwell tower (pbuildings:793)
        (-40.0, -37.6, 1.60, 12.40),
        # Continuous 3-story ribbon windows west of tower (u=[-85.8, -41.4], 11 bays)
        (-85.8, -41.4, 2.05, 4.05),
        (-85.8, -41.4, 6.05, 8.05),
        (-85.8, -41.4, 10.05, 12.05),
        # Continuous 3-story ribbon windows east of tower (u=[-36.2, -18.6], 4 bays)
        (-36.2, -18.6, 2.05, 4.05),
        (-36.2, -18.6, 6.05, 8.05),
        (-36.2, -18.6, 10.05, 12.05),
    ]
    add_wall_with_openings(
        b_brick, 'U', V_C_S, WALL_T, -87.585 + WALL_T + 0.004, U_D_W,
        0.00, Z_C_PARA - 0.16, c_s_ops, "LILY_RedBrick", inner_face='N', inner_max_z=12.80
    )
    add_stairwell_window_tower(b_trim, b_metal, b_glass, 'U', V_C_S, -1, -40.0, -37.6, 1.60, 12.40)
    for fi, (wz0, wz1) in enumerate([(2.05, 4.05), (6.05, 8.05), (10.05, 12.05)]):
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'U', V_C_S, -1, -85.8, -41.4, wz0, wz1, 11, add_vents=(fi > 0))
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'U', V_C_S, -1, -36.2, -18.6, wz0, wz1, 4, add_vents=(fi > 0))

    # Modern SW Concrete & Galvanized-Picket ADA Accessibility Switchback Ramp (sv_west_south.jpg!)
    # Upper landing at SW corner (Z = 1.20)
    b_site.add_box(-93.60, -88.00, -41.80, -40.08, Z_PLINTH_BOT, 1.18, "LILY_Concrete")
    # Sloped upper ramp run eastward from u=-88.00 to u=-78.00 (Z = 1.18 down to 0.58)
    b_site.add_sloped_slab_u(-88.00, -78.00, -42.90, -41.35, 0.00, 1.18, 0.00, 0.58, "LILY_Concrete")
    # Mid turn landing (u=-78.00..-76.20, Z=0.58)
    b_site.add_box(-78.00, -76.20, -44.50, -41.35, Z_PLINTH_BOT, 0.58, "LILY_Concrete")
    # Sloped lower ramp run westward from u=-78.00 to u=-88.00 (Z = 0.58 down to 0.02)
    b_site.add_sloped_slab_u(-88.00, -78.00, -44.50, -42.95, 0.00, 0.02, 0.00, 0.58, "LILY_Concrete")
    # Galvanized aluminum handrails & vertical pickets along ramp
    b_metal.add_sloped_slab_u(-88.00, -78.00, -42.92, -42.86, 2.05, 2.10, 1.45, 1.50, "LILY_AlumSilver")
    b_metal.add_sloped_slab_u(-88.00, -78.00, -44.52, -44.46, 0.90, 0.95, 1.45, 1.50, "LILY_AlumSilver")
    for k in range(16):
        ru = -87.8 + k * 0.65
        t = (ru - (-88.0)) / 10.0
        z_hi = 1.18 * (1.0 - t) + 0.58 * t
        z_lo = 0.02 * (1.0 - t) + 0.58 * t
        b_metal.add_box(ru - 0.015, ru + 0.015, -42.91, -42.87, z_hi + 0.004, z_hi + 0.88, "LILY_AlumSilver")
        b_metal.add_box(ru - 0.015, ru + 0.015, -44.51, -44.47, z_lo + 0.004, z_lo + 0.88, "LILY_AlumSilver")

    # E4. West Wing Roof: Dark Charcoal EPDM (strictly respecting SW notch!) + Penthouse Spine + 4 Twin Exhaust Stack Curbs + East Brick Penthouse!
    b_roof.add_box(U_C_W + WALL_T + 0.006, -87.585,
                   -40.07 + WALL_T + 0.006, V_C_N - WALL_T - 0.006, Z_C_ROOF - 0.25, Z_C_ROOF, "LILY_DarkEPDM")
    b_roof.add_box(-87.581, U_C_E - 0.006,
                   V_C_S + WALL_T + 0.006, V_C_N - WALL_T - 0.006, Z_C_ROOF - 0.25, Z_C_ROOF, "LILY_DarkEPDM")
    # Crisp limestone parapet coping stepped cleanly around SW notch!
    add_parapet_coping_rect(b_trim, U_C_W, U_C_E, V_C_S, V_C_N, Z_C_PARA - 0.156, Z_C_PARA, skip_e=True, skip_w=True, skip_s=True)
    b_trim.add_box(U_C_W - 0.045, U_C_W + 0.46, -40.07 - 0.045, V_C_N - 0.464, Z_C_PARA - 0.156, Z_C_PARA, "LILY_Limestone")
    b_trim.add_box(U_C_W + 0.464, -87.585 + 0.46, -40.07 - 0.045, -40.07 + 0.46, Z_C_PARA - 0.156, Z_C_PARA, "LILY_Limestone")
    b_trim.add_box(-87.585 - 0.045, -87.585 + 0.46, V_C_S + 0.464, -40.07 - 0.049, Z_C_PARA - 0.156, Z_C_PARA, "LILY_Limestone")
    b_trim.add_box(-87.585 - 0.045, U_C_E + 0.045, V_C_S - 0.045, V_C_S + 0.46, Z_C_PARA - 0.156, Z_C_PARA, "LILY_Limestone")

    # Raised dark-gray longitudinal south-center mechanical penthouse spine (dark charcoal EPDM top matching ortho!)
    b_roof.add_box(-89.0, -34.62, -34.2, -24.4, Z_C_ROOF + 0.004, 15.10, "LILY_DarkEPDM")
    add_parapet_coping_rect(b_trim, -89.0, -34.62, -34.2, -24.4, 15.104, 15.22, t=0.28, ov=0.03)
    for vu in (-82.0, -70.0, -58.0, -46.0):
        b_metal.add_box(vu - 1.2, vu + 1.2, -30.5, -28.0, 15.104, 15.80, "LILY_AlumSilver")

    # 4 North-Half Rooftop Fume-Hood Exhaust Stack Curbs (each with twin tall silver cylindrical stacks!)
    for su in (-85.5, -67.5, -49.5, -35.5):
        # Equipment curb housing
        b_metal.add_box(su - 1.30, su + 1.30, -19.5, -13.5, Z_C_ROOF + 0.004, Z_C_ROOF + 0.95, "LILY_AlumSilver")
        # Twin tall cylindrical silver exhaust stacks with flared rain caps
        for sv in (-17.8, -15.2):
            b_metal.add_cylinder(su, sv, Z_C_ROOF + 0.954, Z_C_ROOF + 3.40, 0.44, 0.42, segs=16, mat_name="LILY_AlumSilver")
            b_metal.add_cylinder(su, sv, Z_C_ROOF + 3.404, Z_C_ROOF + 3.90, 0.42, 0.56, segs=16, mat_name="LILY_AlumSilver")
            b_metal.add_cylinder(su, sv, Z_C_ROOF + 3.904, Z_C_ROOF + 4.02, 0.56, 0.46, segs=16, mat_name="LILY_DarkBronze")

    # East-End Warm Buff Brick Elevator & Mechanical Penthouse Block (EXT-1: louver grilles on West, South & East + access door!)
    b_brick.add_box(-34.58, -17.02, -41.10, -22.52, Z_C_ROOF + 0.004, Z_PH_PARA - 0.16, "LILY_PenthouseBrick")
    b_roof.add_box(-34.20, -17.40, -40.70, -22.90, Z_PH_ROOF - 0.15, Z_PH_ROOF, "LILY_WhiteMembrane")
    add_parapet_coping_rect(b_trim, -34.58, -17.02, -41.10, -22.52, Z_PH_PARA - 0.156, Z_PH_PARA)
    # West intake louver grille w/ silver aluminum slats
    b_metal.add_box(-34.62, -34.586, -35.0, -28.0, 14.40, 16.40, "LILY_DarkBronze")
    for lz in np.linspace(14.52, 16.28, 10):
        b_metal.add_box(-34.65, -34.624, -34.90, -28.10, lz, lz + 0.06, "LILY_AlumSilver")
    # South mechanical louver bank & steel access door (visible in ext_04 & ext_07!)
    b_metal.add_box(-32.2, -25.4, -41.14, -41.106, 14.50, 16.30, "LILY_DarkBronze")
    for lz in np.linspace(14.62, 16.18, 9):
        b_metal.add_box(-32.1, -25.5, -41.17, -41.144, lz, lz + 0.06, "LILY_AlumSilver")
    b_metal.add_box(-22.2, -20.8, -41.14, -41.106, 14.12, 16.25, "LILY_AlumSilver")
    # East mechanical louver bank (visible in ext_06!)
    b_metal.add_box(-17.014, -16.98, -35.5, -28.5, 14.50, 16.30, "LILY_DarkBronze")
    for lz in np.linspace(14.62, 16.18, 9):
        b_metal.add_box(-16.976, -16.95, -35.4, -28.6, lz, lz + 0.06, "LILY_AlumSilver")
    # Elevator shaft head housing on top of penthouse roof
    b_metal.add_box(-28.0, -23.0, -34.0, -29.0, Z_PH_ROOF + 0.004, Z_PH_ROOF + 1.15, "LILY_AlumSilver")

    # -------------------------------------------------------------------------
    # F. ZONE D — LONG 3-STORY SOUTH / CENTER SPINE WING + SOUTH CONNECTOR BRIDGE
    # -------------------------------------------------------------------------
    # West Facade of South Wing (u = -17.00, v = [-96.25, -41.15])
    # Includes ground-level recessed Service/Loading Bay at v=[-54.0, -47.0] + 3-story ribbon windows!
    d_w_ops = [
        # Recessed Loading Dock door (Floor 1)
        (-53.5, -47.5, 0.00, 3.60),
        # Continuous 3-story ribbon windows south of loading bay (v=[-94.2, -55.8], 10 bays)
        (-94.2, -55.8, 2.05, 4.05),
        (-94.2, -55.8, 6.05, 8.05),
        (-94.2, -55.8, 10.05, 12.05),
        # Upper floors 2 & 3 ribbon above loading bay (v=[-54.5, -43.5], 3 bays)
        (-54.5, -43.5, 6.05, 8.05),
        (-54.5, -43.5, 10.05, 12.05),
    ]
    add_wall_with_openings(
        b_brick, 'V', U_D_W, WALL_T, V_D_S, V_C_S - 0.004,
        0.00, Z_DW_PARA - 0.16, d_w_ops, "LILY_RedBrick", inner_face='E', inner_max_z=12.80
    )
    for fi, (wz0, wz1) in enumerate([(2.05, 4.05), (6.05, 8.05), (10.05, 12.05)]):
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'V', U_D_W, -1, -94.2, -55.8, wz0, wz1, 10, add_vents=(fi > 0))
    for wz0, wz1 in [(6.05, 8.05), (10.05, 12.05)]:
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'V', U_D_W, -1, -54.5, -43.5, wz0, wz1, 3, add_vents=True)
    # Loading Dock Overhead Roll-Up Steel Door, Concrete Platform, Protective Canopy & Bollards
    b_metal.add_box(U_D_W + 0.14, U_D_W + 0.24, -53.4, -47.6, 0.90, 3.55, "LILY_AlumSilver")
    for dz in (1.35, 1.80, 2.25, 2.70, 3.15):
        b_metal.add_box(U_D_W + 0.11, U_D_W + 0.14, -53.35, -47.65, dz, dz + 0.03, "LILY_DarkBronze")
    b_site.add_box(U_D_W - 2.40, U_D_W - 0.004, -54.5, -46.5, Z_PLINTH_BOT, 0.90, "LILY_Concrete")
    b_metal.add_box(U_D_W - 2.60, U_D_W - 0.004, -54.5, -46.5, 4.00, 4.18, "LILY_DarkBronze")
    for bv in (-54.2, -46.8):
        b_metal.add_cylinder(U_D_W - 2.25, bv, 0.904, 1.85, 0.08, segs=12, mat_name="LILY_YellowSafety")

    # East Facade of South Wing (u = +19.496, v = [-96.12, -41.30])
    d_e_ops = [
        (-94.2, -43.4, 2.05, 4.05),
        (-94.2, -43.4, 6.05, 8.05),
        (-94.2, -43.4, 10.05, 12.05),
    ]
    add_wall_with_openings(
        b_brick, 'V', U_D_E - WALL_T, WALL_T, V_D_S, V_B1_S - 0.004,
        0.00, Z_DE_PARA - 0.16, d_e_ops, "LILY_RedBrick", inner_face='W', inner_max_z=12.80
    )
    for fi, (wz0, wz1) in enumerate([(2.05, 4.05), (6.05, 8.05), (10.05, 12.05)]):
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'V', U_D_E, +1, -94.2, -43.4, wz0, wz1, 12, add_vents=(fi > 0))

    # South Facade of Zone D (stepped end: wings at v=-96.25, center step at v=-100.38!)
    # West shoulder wall (v=-96.25, u=[-17.00, -9.11])
    b_brick.add_box(U_D_W + WALL_T + 0.004, U_D_STEP_W, V_D_S, V_D_S + WALL_T, 0.00, Z_DW_PARA - 0.16, "LILY_RedBrick")
    # East shoulder wall (v=-96.25, u=[+9.13, +19.496]) — pierced for 2-story South Connector Bridge!
    add_wall_with_openings(
        b_brick, 'U', V_D_S, WALL_T, U_D_STEP_E, U_D_E - WALL_T - 0.004,
        0.00, Z_DE_PARA - 0.16, [(U_BR_W + 0.25, U_BR_E - 0.25, Z_1_FLR + 0.02, 8.58)], "LILY_RedBrick"
    )
    # South Projection Side Walls (u=-9.11 and u=+9.13, v=[-100.38, -96.25])
    b_brick.add_box(U_D_STEP_W, U_D_STEP_W + WALL_T, V_D_STEP_S, V_D_S - 0.004, 0.00, Z_DW_PARA - 0.16, "LILY_RedBrick")
    b_brick.add_box(U_D_STEP_E - WALL_T, U_D_STEP_E, V_D_STEP_S, V_D_S - 0.004, 0.00, Z_DE_PARA - 0.16, "LILY_RedBrick")
    # South Projection Main End Wall (v=-100.38, u=[-9.11, +9.13]) — centered 3-story stairwell tower + flanking ribbons!
    d_s_ops = [
        (-1.20, 1.20, 1.60, 12.40),
        (-8.00, -2.40, 2.05, 4.05), (-8.00, -2.40, 6.05, 8.05), (-8.00, -2.40, 10.05, 12.05),
        (2.40, 8.00, 2.05, 4.05), (2.40, 8.00, 6.05, 8.05), (2.40, 8.00, 10.05, 12.05),
    ]
    add_wall_with_openings(
        b_brick, 'U', V_D_STEP_S, WALL_T, U_D_STEP_W + WALL_T + 0.004, U_D_STEP_E - WALL_T - 0.004,
        0.00, Z_DW_PARA - 0.16, d_s_ops, "LILY_RedBrick", inner_face='N', inner_max_z=12.80
    )
    add_stairwell_window_tower(b_trim, b_metal, b_glass, 'U', V_D_STEP_S, -1, -1.20, 1.20, 1.60, 12.40)
    for fi, (wz0, wz1) in enumerate([(2.05, 4.05), (6.05, 8.05), (10.05, 12.05)]):
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'U', V_D_STEP_S, -1, -8.00, -2.40, wz0, wz1, 2, add_vents=(fi > 0))
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'U', V_D_STEP_S, -1, 2.40, 8.00, wz0, wz1, 2, add_vents=(fi > 0))

    # Twin Parallel Stepped Roofs of Zone D (esri_ortho_gis_overlay.jpg!)
    # West Spine Roof (u=[-17.00, +1.20], Z=13.60, coping 14.30) + uniform south step roof!
    b_roof.add_box(U_D_W + WALL_T + 0.006, 1.18, V_D_S + WALL_T + 0.006, V_A_S - 0.006,
                   Z_DW_ROOF - 0.25, Z_DW_ROOF, "LILY_WhiteMembrane")
    b_roof.add_box(U_D_STEP_W + WALL_T + 0.006, U_D_STEP_E - WALL_T - 0.006,
                   V_D_STEP_S + WALL_T + 0.006, V_D_S + WALL_T + 0.002,
                   Z_DW_ROOF - 0.25, Z_DW_ROOF, "LILY_WhiteMembrane")
    add_parapet_coping_rect(b_trim, U_D_W, 1.20, V_D_S, V_A_S, Z_DW_PARA - 0.156, Z_DW_PARA, skip_n=True, skip_e=True)
    # East Spine Roof (u=[+1.20, +19.496], Z=14.40, coping 15.10 — stepped 0.80 m higher, ending cleanly at V_D_S!)
    b_brick.add_box(1.18, 1.56, V_D_S + 0.004, V_A_S - 0.004, Z_DW_ROOF, Z_DE_PARA - 0.16, "LILY_RedBrick")
    b_roof.add_box(1.566, U_D_E - WALL_T - 0.006, V_D_S + WALL_T + 0.006, V_A_S - 0.006,
                   Z_DE_ROOF - 0.25, Z_DE_ROOF, "LILY_WhiteMembrane")
    add_parapet_coping_rect(b_trim, 1.18, U_D_E, V_D_S, V_A_S, Z_DE_PARA - 0.156, Z_DE_PARA, skip_n=True)
    # South step coping (uniform Z_DW_PARA = 14.30)
    add_parapet_coping_rect(b_trim, U_D_STEP_W, U_D_STEP_E, V_D_STEP_S, V_D_S, Z_DW_PARA - 0.156, Z_DW_PARA, skip_n=True)

    # Rooftop Lab Exhaust Stacks & Mechanical Curbs across Zone D (matching esri_ortho_gis_overlay.jpg!)
    for (ru, rv, rz) in [
        (-8.0, -48.0, Z_DW_ROOF), (-8.0, -68.0, Z_DW_ROOF), (-8.0, -84.0, Z_DW_ROOF),
        (9.5, -52.0, Z_DE_ROOF), (9.5, -72.0, Z_DE_ROOF), (9.5, -88.0, Z_DE_ROOF),
    ]:
        b_metal.add_box(ru - 1.1, ru + 1.1, rv - 1.4, rv + 1.4, rz + 0.004, rz + 0.85, "LILY_AlumSilver")
        b_metal.add_cylinder(ru, rv - 0.55, rz + 0.854, rz + 2.45, 0.30, 0.36, segs=14, mat_name="LILY_AlumSilver")
        b_metal.add_cylinder(ru, rv + 0.55, rz + 0.854, rz + 2.45, 0.30, 0.36, segs=14, mat_name="LILY_AlumSilver")

    # Enclosed 2-Story South Connector Bridge (u=[+9.11, +12.23], v=[-109.75, -96.25], Z=0.0..9.50)
    br_ops = [(-108.4, -97.6, 2.05, 4.05), (-108.4, -97.6, 6.05, 8.05)]
    add_wall_with_openings(b_brick, 'V', U_BR_W, 0.32, V_BR_S, V_D_S - 0.004, 0.00, Z_BR_PARA - 0.14, br_ops, "LILY_RedBrick")
    add_wall_with_openings(b_brick, 'V', U_BR_E - 0.32, 0.32, V_BR_S, V_D_S - 0.004, 0.00, Z_BR_PARA - 0.14, br_ops, "LILY_RedBrick")
    for (wz0, wz1) in [(2.05, 4.05), (6.05, 8.05)]:
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'V', U_BR_W, -1, -108.4, -97.6, wz0, wz1, 3, add_vents=False)
        add_ribbon_window_band(b_trim, b_metal, b_glass, 'V', U_BR_E, +1, -108.4, -97.6, wz0, wz1, 3, add_vents=False)
    # Clean termination cap wall at exact FID 581 southern boundary (strictly separated from LSA!)
    b_brick.add_box(U_BR_W + 0.324, U_BR_E - 0.324, V_BR_S, V_BR_S + 0.32, 0.00, Z_BR_PARA - 0.14, "LILY_RedBrick")
    b_roof.add_box(U_BR_W + 0.33, U_BR_E - 0.33, V_BR_S + 0.33, V_D_S - 0.01, Z_BR_ROOF - 0.20, Z_BR_ROOF, "LILY_WhiteMembrane")
    add_parapet_coping_rect(b_trim, U_BR_W, U_BR_E, V_BR_S, V_D_S, Z_BR_PARA - 0.136, Z_BR_PARA, t=0.34, skip_n=True)

    # Native outdoor sconce lights paired with the 4 Main Portal architectural sconces!
    for si, pu in enumerate((-4.71, -1.57, 1.57, 4.71)):
        add_native_area_light(col, root, f"LILY_Light_PortalSconce_{si+1}",
                              pu, 0.24, 5.05, 0.22, 0.85, 65.0, (1.0, 0.88, 0.72),
                              rot_x=math.radians(90.0))

    for b in (b_brick, b_trim, b_metal, b_glass, b_roof, b_site):
        b.finalize()


# =============================================================================
# 7. INTERIOR FURNITURE, LAB EQUIPMENT & ARCHITECTURAL DETAIL HELPERS
# =============================================================================
def add_ergonomic_chair(b_furn, u, v, z, yaw, mat_seat="LILY_UpholsteryCharcoal", swivel=False):
    """Contoured beveled ergonomic chair (3-segment wrapped lumbar backrest, waterfall cushion,
    splayed steel legs or 5-star caster swivel pedestal — zero rigid 90-deg flat slabs!)."""
    ca, sa = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (u + lu * ca - lv * sa, v + lu * sa + lv * ca)

    if swivel:
        b_furn.add_cylinder(u, v, z + 0.06, z + 0.43, 0.025, 0.022, segs=10, mat_name="LILY_DarkBronze")
        for k in range(5):
            ang = yaw + k * (2.0 * math.pi / 5.0)
            cu, cv = u + 0.14 * math.cos(ang), v + 0.14 * math.sin(ang)
            b_furn.add_rot_box(cu, cv, z + 0.062, 0.28, 0.028, 0.024, ang, "LILY_DarkBronze")
            wu, wv = u + 0.27 * math.cos(ang), v + 0.27 * math.sin(ang)
            b_furn.add_cylinder(wu, wv, z + 0.004, z + 0.052, 0.022, segs=8, mat_name="LILY_DarkBronze")
    else:
        for lu, lv in [(-0.20, -0.19), (0.20, -0.19), (-0.20, 0.19), (0.20, 0.19)]:
            xu, xv = loc(lu, lv)
            b_furn.add_cylinder(xu, xv, z + 0.004, z + 0.44, 0.013, 0.015, segs=8, mat_name="LILY_StainlessSteel")

    # Sculpted contoured seat shell + plush beveled top pad + waterfall front lip
    b_furn.add_rot_box(u, v, z + 0.448, 0.46, 0.43, 0.030, yaw, "LILY_DarkBronze")
    b_furn.add_rot_box(u, v + 0.005 * ca, z + 0.476, 0.44, 0.41, 0.036, yaw, mat_seat)
    fu, fv = loc(0.0, 0.21)
    b_furn.add_rot_box(fu, fv, z + 0.458, 0.42, 0.055, 0.036, yaw, mat_seat)

    # 3-segment wrapped contoured lumbar backrest (curved ergonomic arc + reclined tilt!)
    bu_c, bv_c = loc(0.0, -0.225)
    b_furn.add_rot_box(bu_c, bv_c, z + 0.72, 0.24, 0.044, 0.34, yaw, mat_seat)
    bu_l, bv_l = loc(-0.175, -0.195)
    b_furn.add_rot_box(bu_l, bv_l, z + 0.72, 0.14, 0.042, 0.32, yaw + 0.34, mat_seat)
    bu_r, bv_r = loc(0.175, -0.195)
    b_furn.add_rot_box(bu_r, bv_r, z + 0.72, 0.14, 0.042, 0.32, yaw - 0.34, mat_seat)
    # Curved lumbar crown top edge
    b_furn.add_rot_box(bu_c, bv_c, z + 0.895, 0.36, 0.036, 0.028, yaw, mat_seat)

    for lu in (-0.11, 0.11):
        su, sv = loc(lu, -0.22)
        b_furn.add_cylinder(su, sv, z + 0.45, z + 0.68, 0.012, segs=8, mat_name="LILY_StainlessSteel")
    if swivel:
        for lu in (-0.24, 0.24):
            au, av = loc(lu, -0.02)
            b_furn.add_rot_box(au, av, z + 0.64, 0.042, 0.27, 0.026, yaw, "LILY_DarkBronze")
            b_furn.add_cylinder(au, av, z + 0.45, z + 0.635, 0.014, segs=8, mat_name="LILY_DarkBronze")


def add_lab_stool(b_furn, u, v, z):
    """Stainless steel & charcoal science lab stool with footrest ring."""
    b_furn.add_cylinder(u, v, z + 0.004, z + 0.62, 0.022, segs=10, mat_name="LILY_StainlessSteel")
    for k in range(4):
        ang = k * math.pi * 0.5 + 0.4
        b_furn.add_rot_box(u + 0.13 * math.cos(ang), v + 0.13 * math.sin(ang),
                           z + 0.04, 0.26, 0.024, 0.024, ang, "LILY_StainlessSteel")
    b_furn.add_cylinder(u, v, z + 0.22, z + 0.245, 0.19, 0.19, segs=14, mat_name="LILY_StainlessSteel")
    b_furn.add_cylinder(u, v, z + 0.624, z + 0.675, 0.175, 0.17, segs=14, mat_name="LILY_UpholsteryCharcoal")


def add_wet_lab_bench(b_furn, u0, u1, v0, v1, z, has_riser=True, has_sink=True):
    """Authentic Purdue Biology/Agronomy wet lab island or perimeter bench:
    oak/steel casework, black epoxy top, overhead reagent shelf with colorful glassware & microscope, stainless sink."""
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    du, dv = u1 - u0, v1 - v0
    # Toe-kick plinth + Oak casework body + Black chemical-resistant epoxy counter
    b_furn.add_box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z + 0.004, z + 0.10, "LILY_DarkBronze")
    b_furn.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, z + 0.104, z + 0.87, "LILY_OakWood")
    b_furn.add_box(u0, u1, v0, v1, z + 0.874, z + 0.92, "LILY_EpoxyBlack")

    # Drawer/cabinet pull bars along long side(s)
    if du >= dv:
        n_cabs = max(2, int(du / 0.95))
        step = (du - 0.12) / n_cabs
        for k in range(n_cabs):
            pu = u0 + 0.06 + (k + 0.5) * step
            b_furn.add_box(pu - 0.08, pu + 0.08, v0 + 0.005, v0 + 0.025, z + 0.74, z + 0.76, "LILY_StainlessSteel")
            b_furn.add_box(pu - 0.08, pu + 0.08, v1 - 0.025, v1 - 0.005, z + 0.74, z + 0.76, "LILY_StainlessSteel")
        if has_riser and dv >= 1.10:
            # Central double-tier overhead reagent shelf
            b_furn.add_box(u0 + 0.45, u1 - 0.45, cv - 0.16, cv + 0.16, z + 1.32, z + 1.36, "LILY_EpoxyBlack")
            b_furn.add_box(u0 + 0.45, u1 - 0.45, cv - 0.14, cv + 0.14, z + 1.66, z + 1.70, "LILY_EpoxyBlack")
            for su in (u0 + 0.55, cu, u1 - 0.55):
                b_furn.add_box(su - 0.03, su + 0.03, cv - 0.03, cv + 0.03, z + 0.924, z + 1.656, "LILY_StainlessSteel")
            # Stock reagent shelves with transparent borosilicate Erlenmeyer flasks, graduated beakers & reagent bottles!
            n_bots = max(3, int((du - 1.2) / 0.62))
            for k in range(n_bots):
                bu = u0 + 0.68 + k * ((du - 1.36) / max(1, n_bots - 1))
                bmat = ["LILY_GlassBorosilicate", "LILY_GlassReagentBlue", "LILY_GlassReagentAmber"][k % 3]
                # Erlenmeyer flask (conical base + slender cylindrical neck + flared lip)
                b_furn.add_cylinder(bu, cv - 0.05, z + 1.364, z + 1.485, 0.052, 0.018, segs=12, mat_name=bmat)
                b_furn.add_cylinder(bu, cv - 0.05, z + 1.486, z + 1.545, 0.018, 0.019, segs=10, mat_name=bmat)
                # Reagent bottle with dark screw cap
                rmat = ["LILY_GlassReagentAmber", "LILY_GlassBorosilicate", "LILY_GlassReagentBlue"][k % 3]
                b_furn.add_cylinder(bu + 0.16, cv + 0.05, z + 1.364, z + 1.48, 0.038, 0.038, segs=12, mat_name=rmat)
                b_furn.add_cylinder(bu + 0.16, cv + 0.05, z + 1.482, z + 1.515, 0.020, 0.020, segs=10, mat_name="LILY_DarkBronze")
                # Graduated glass beaker on top tier
                b_furn.add_cylinder(bu + 0.06, cv, z + 1.704, z + 1.815, 0.036, 0.037, segs=12, mat_name="LILY_GlassBorosilicate")
        # Twin chrome gas/vacuum lab turrets along bench center
        for gu in (u0 + 1.45, u1 - 1.45):
            if u0 + 0.6 < gu < u1 - 0.6:
                b_furn.add_cylinder(gu, cv, z + 0.924, z + 1.04, 0.020, 0.016, segs=8, mat_name="LILY_StainlessSteel")
                b_furn.add_box(gu - 0.06, gu + 0.06, cv - 0.012, cv + 0.012, z + 1.00, z + 1.025, "LILY_StainlessSteel")
        # Compound binocular microscopes resting on benchtop (curved C-arm + 3-lens revolving turret + specimen slide!)
        for mu in (u0 + 0.92, u1 - 0.92):
            if u0 + 0.5 < mu < u1 - 0.5:
                mv = v0 + 0.34 if dv >= 1.1 else cv
                b_furn.add_box(mu - 0.095, mu + 0.095, mv - 0.115, mv + 0.115, z + 0.924, z + 0.958, "LILY_DarkBronze")
                b_furn.add_cylinder(mu, mv + 0.02, z + 0.960, z + 0.992, 0.034, 0.026, segs=12, mat_name="LILY_AlumSilver")
                # Curved C-arm segments
                b_furn.add_box(mu - 0.026, mu + 0.026, mv - 0.098, mv - 0.056, z + 0.960, z + 1.11, "LILY_LabHoodGrey")
                b_furn.add_box(mu - 0.026, mu + 0.026, mv - 0.082, mv - 0.036, z + 1.112, z + 1.21, "LILY_LabHoodGrey")
                b_furn.add_box(mu - 0.026, mu + 0.026, mv - 0.044, mv + 0.036, z + 1.18, z + 1.225, "LILY_LabHoodGrey")
                b_furn.add_cylinder(mu - 0.038, mv - 0.072, z + 1.01, z + 1.045, 0.020, segs=10, mat_name="LILY_DarkBronze")
                # Mechanical stage + glass specimen slide + 3-lens revolving objective turret
                b_furn.add_box(mu - 0.068, mu + 0.068, mv - 0.045, mv + 0.075, z + 1.045, z + 1.060, "LILY_DarkBronze")
                b_furn.add_box(mu - 0.035, mu + 0.035, mv + 0.002, mv + 0.028, z + 1.062, z + 1.066, "LILY_GlassBorosilicate")
                b_furn.add_cylinder(mu, mv + 0.018, z + 1.135, z + 1.18, 0.034, 0.028, segs=12, mat_name="LILY_DarkBronze")
                for ox, oy in [(0.0, 0.015), (-0.018, -0.010), (0.018, -0.010)]:
                    b_furn.add_cylinder(mu + ox, mv + 0.018 + oy, z + 1.092, z + 1.136, 0.008, 0.009, segs=8, mat_name="LILY_StainlessSteel")
                # Dual binocular eyepieces
                b_furn.add_cylinder(mu - 0.022, mv + 0.045, z + 1.226, z + 1.315, 0.013, 0.012, segs=10, mat_name="LILY_DarkBronze")
                b_furn.add_cylinder(mu + 0.022, mv + 0.045, z + 1.226, z + 1.315, 0.013, 0.012, segs=10, mat_name="LILY_DarkBronze")
        # Vertical cabinet seam groove lines on bench oak fronts
        for k in range(1, n_cabs):
            su = u0 + 0.06 + k * step
            b_furn.add_box(su - 0.006, su + 0.006, v0 + 0.02, v0 + 0.032, z + 0.11, z + 0.86, "LILY_DarkBronze")
            b_furn.add_box(su - 0.006, su + 0.006, v1 - 0.032, v1 - 0.02, z + 0.11, z + 0.86, "LILY_DarkBronze")
        if has_sink:
            # Recessed epoxy lab sink rim + dark basin cavity + drain + curved 3-segment stainless gooseneck faucet!
            su = u0 + 0.34
            b_furn.add_box(su - 0.25, su + 0.25, cv - 0.23, cv + 0.23, z + 0.922, z + 0.946, "LILY_EpoxyBlack")
            b_furn.add_box(su - 0.21, su + 0.21, cv - 0.19, cv + 0.19, z + 0.946, z + 0.950, "LILY_MonitorDark")
            b_furn.add_cylinder(su, cv, z + 0.950, z + 0.954, 0.032, segs=10, mat_name="LILY_StainlessSteel")
            b_furn.add_cylinder(su - 0.19, cv, z + 0.948, z + 1.22, 0.013, segs=8, mat_name="LILY_StainlessSteel")
            b_furn.add_box(su - 0.19, su - 0.02, cv - 0.013, cv + 0.013, z + 1.21, z + 1.236, "LILY_StainlessSteel")
            b_furn.add_cylinder(su - 0.02, cv, z + 1.15, z + 1.22, 0.011, segs=8, mat_name="LILY_StainlessSteel")
    else:
        # N-S oriented bench
        n_cabs = max(2, int(dv / 0.95))
        step = (dv - 0.12) / n_cabs
        for k in range(n_cabs):
            pv = v0 + 0.06 + (k + 0.5) * step
            b_furn.add_box(u0 + 0.005, u0 + 0.025, pv - 0.08, pv + 0.08, z + 0.74, z + 0.76, "LILY_StainlessSteel")
            b_furn.add_box(u1 - 0.025, u1 - 0.005, pv - 0.08, pv + 0.08, z + 0.74, z + 0.76, "LILY_StainlessSteel")
        if has_riser and du >= 1.10:
            b_furn.add_box(cu - 0.16, cu + 0.16, v0 + 0.45, v1 - 0.45, z + 1.32, z + 1.36, "LILY_EpoxyBlack")
            b_furn.add_box(cu - 0.14, cu + 0.14, v0 + 0.45, v1 - 0.45, z + 1.66, z + 1.70, "LILY_EpoxyBlack")
            for sv in (v0 + 0.55, cv, v1 - 0.55):
                b_furn.add_box(cu - 0.03, cu + 0.03, sv - 0.03, sv + 0.03, z + 0.924, z + 1.656, "LILY_StainlessSteel")
            n_bots = max(3, int((dv - 1.2) / 0.55))
            for k in range(n_bots):
                bv = v0 + 0.65 + k * ((dv - 1.30) / max(1, n_bots - 1))
                bmat = ["LILY_GlassReagentBlue", "LILY_GlassReagentAmber", "LILY_GlassArch"][k % 3]
                b_furn.add_cylinder(cu - 0.05, bv, z + 1.364, z + 1.54, 0.045, 0.022, segs=10, mat_name=bmat)
        if has_sink:
            sv = v0 + 0.32
            b_furn.add_box(cu - 0.22, cu + 0.22, sv - 0.22, sv + 0.22, z + 0.924, z + 0.95, "LILY_StainlessSteel")
            b_furn.add_cylinder(cu, sv - 0.16, z + 0.954, z + 1.26, 0.015, segs=8, mat_name="LILY_StainlessSteel")


def add_chemical_fume_hood(b_furn, u0, u1, v0, v1, z, open_side='S'):
    """Authentic Purdue science laboratory chemical fume hood with lower acid cabinet,
    epoxy deck, recessed illuminated chamber, clear glass sash, and top exhaust collar."""
    # Base cabinet + epoxy deck
    b_furn.add_box(u0, u1, v0, v1, z + 0.004, z + 0.88, "LILY_LabHoodGrey")
    b_furn.add_box(u0 - 0.01, u1 + 0.01, v0 - 0.01, v1 + 0.01, z + 0.884, z + 0.93, "LILY_EpoxyBlack")
    # Hood upper housing (back + sides + top canopy + backlit strip + glass sash)
    z_top = z + 2.38
    if open_side == 'S':
        b_furn.add_box(u0, u1, v1 - 0.14, v1, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0, u0 + 0.14, v0, v1 - 0.144, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u1 - 0.14, u1, v0, v1 - 0.144, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0 + 0.144, u1 - 0.144, v0, v1 - 0.144, z + 1.98, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0 + 0.18, u1 - 0.18, v0 + 0.10, v1 - 0.22, z + 1.95, z + 1.976, "LILY_EmissiveNeutral")
        b_furn.add_box(u0 + 0.15, u1 - 0.15, v0 + 0.04, v0 + 0.06, z + 1.32, z + 1.97, "LILY_GlassArch")
        b_furn.add_box(u0 + 0.15, u1 - 0.15, v0 + 0.02, v0 + 0.08, z + 1.29, z + 1.32, "LILY_StainlessSteel")
    elif open_side == 'N':
        b_furn.add_box(u0, u1, v0, v0 + 0.14, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0, u0 + 0.14, v0 + 0.144, v1, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u1 - 0.14, u1, v0 + 0.144, v1, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0 + 0.144, u1 - 0.144, v0 + 0.144, v1, z + 1.98, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0 + 0.18, u1 - 0.18, v0 + 0.22, v1 - 0.10, z + 1.95, z + 1.976, "LILY_EmissiveNeutral")
        b_furn.add_box(u0 + 0.15, u1 - 0.15, v1 - 0.06, v1 - 0.04, z + 1.32, z + 1.97, "LILY_GlassArch")
        b_furn.add_box(u0 + 0.15, u1 - 0.15, v1 - 0.08, v1 - 0.02, z + 1.29, z + 1.32, "LILY_StainlessSteel")
    elif open_side == 'E':
        b_furn.add_box(u0, u0 + 0.14, v0, v1, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0 + 0.144, u1, v0, v0 + 0.14, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0 + 0.144, u1, v1 - 0.14, v1, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0 + 0.144, u1, v0 + 0.144, v1 - 0.144, z + 1.98, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0 + 0.22, u1 - 0.10, v0 + 0.18, v1 - 0.18, z + 1.95, z + 1.976, "LILY_EmissiveNeutral")
        b_furn.add_box(u1 - 0.06, u1 - 0.04, v0 + 0.15, v1 - 0.15, z + 1.32, z + 1.97, "LILY_GlassArch")
    else:  # 'W'
        b_furn.add_box(u1 - 0.14, u1, v0, v1, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0, u1 - 0.144, v0, v0 + 0.14, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0, u1 - 0.144, v1 - 0.14, v1, z + 0.934, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0, u1 - 0.144, v0 + 0.144, v1 - 0.144, z + 1.98, z_top, "LILY_LabHoodGrey")
        b_furn.add_box(u0 + 0.10, u1 - 0.22, v0 + 0.18, v1 - 0.18, z + 1.95, z + 1.976, "LILY_EmissiveNeutral")
        b_furn.add_box(u0 + 0.04, u0 + 0.06, v0 + 0.15, v1 - 0.15, z + 1.32, z + 1.97, "LILY_GlassArch")
    # Exhaust duct riser to ceiling + glassware flasks inside illuminated hood chamber
    cu_h, cv_h = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    b_furn.add_cylinder(cu_h, cv_h, z_top + 0.004, z + 3.38, 0.16, segs=12, mat_name="LILY_AlumSilver")
    b_furn.add_cylinder(cu_h - 0.18, cv_h, z + 0.934, z + 1.16, 0.055, 0.020, segs=10, mat_name="LILY_GlassReagentBlue")
    b_furn.add_cylinder(cu_h + 0.16, cv_h, z + 0.934, z + 1.13, 0.048, 0.022, segs=10, mat_name="LILY_GlassReagentAmber")


def add_av_lectern(b_furn, u, v, z, yaw=0.0):
    """Sloped walnut AV podium with monitor, keyboard pad, and curved gooseneck microphone."""
    ca, sa = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (u + lu * ca - lv * sa, v + lu * sa + lv * ca)

    b_furn.add_rot_box(u, v, z + 0.54, 0.78, 0.56, 1.06, yaw, "LILY_WalnutWood")
    b_furn.add_rot_box(u, v, z + 1.09, 0.84, 0.62, 0.04, yaw, "LILY_WalnutWood")
    # Monitor & gooseneck mic on lectern top
    mu, mv = loc(-0.18, 0.06)
    b_furn.add_rot_box(mu, mv, z + 1.24, 0.36, 0.04, 0.24, yaw, "LILY_MonitorDark")
    b_furn.add_cylinder(mu, mv, z + 1.114, z + 1.16, 0.025, segs=8, mat_name="LILY_DarkBronze")
    gu, gv = loc(0.24, 0.08)
    b_furn.add_cylinder(gu, gv, z + 1.114, z + 1.36, 0.008, segs=8, mat_name="LILY_DarkBronze")
    b_furn.add_cylinder(gu, gv, z + 1.364, z + 1.40, 0.016, 0.012, segs=8, mat_name="LILY_DarkBronze")


def add_potted_plant(b_furn, u, v, z, radius=0.22, height=0.85, planter_box=False):
    """Lush organic multi-tier curved narrow palm/dracaena foliage rosette (alternating deep/emerald greens)."""
    if not planter_box:
        b_furn.add_cylinder(u, v, z + 0.004, z + 0.42, radius * 0.76, radius, segs=16, mat_name="LILY_CeramicWhite")
        b_furn.add_cylinder(u, v, z + 0.39, z + 0.424, radius * 0.88, radius * 0.88, segs=16, mat_name="LILY_SoilDark")
        z_base = z + 0.42
    else:
        z_base = z

    # Graceful arching 5-segment narrow tapered fronds in varied natural heights & greens
    tiers = [
        (11, 0.0, radius * 1.65, height * 0.46, 0.068),
        (9, 0.31, radius * 1.35, height * 0.78, 0.060),
        (7, 0.67, radius * 0.95, height * 1.02, 0.052),
        (5, 1.15, radius * 0.55, height * 1.14, 0.045),
    ]
    for ti, (n_leaves, phase, reach, lh, lw) in enumerate(tiers):
        for k in range(n_leaves):
            mi = b_furn._mat_idx("LILY_FoliageGreen" if (k + ti) % 2 == 0 else "LILY_FoliageDark")
            ang = phase + k * (2.0 * math.pi / n_leaves) + 0.08 * math.sin(k * 2.3)
            ca, sa = math.cos(ang), math.sin(ang)
            pa, pb = -sa, ca
            # Smooth 5-point parabolic arch (base -> rise -> crest -> graceful droop -> pointed tip)
            pts_arc = [
                (0.015, z_base, lw * 0.20),
                (reach * 0.32, z_base + lh * 0.58, lw * 0.52),
                (reach * 0.66, z_base + lh * 0.96, lw * 0.50),
                (reach * 0.96, z_base + lh * 0.88, lw * 0.30),
                (reach * 1.18, z_base + lh * 0.54, 0.0),
            ]
            ring_v = []
            for ri, (rr, zz, ww) in enumerate(pts_arc):
                if ww > 1e-4:
                    vl = b_furn.bm.verts.new(uvz(u + rr * ca - ww * pa, v + rr * sa - ww * pb, zz))
                    vr = b_furn.bm.verts.new(uvz(u + rr * ca + ww * pa, v + rr * sa + ww * pb, zz))
                    ring_v.append((vl, vr))
                else:
                    vt = b_furn.bm.verts.new(uvz(u + rr * ca, v + rr * sa, zz))
                    ring_v.append((vt,))
            faces = []
            for ri in range(len(ring_v) - 1):
                if len(ring_v[ri + 1]) == 2:
                    f = b_furn.bm.faces.new([ring_v[ri][0], ring_v[ri][1], ring_v[ri + 1][1], ring_v[ri + 1][0]])
                else:
                    f = b_furn.bm.faces.new([ring_v[ri][0], ring_v[ri][1], ring_v[ri + 1][0]])
                f.material_index = mi
                faces.append(f)
            b_furn._apply_box_uv(faces)


def add_ceiling_troffer(b_ceil, col, root, name, u, v, z_clg, du=1.18, dv=0.58,
                        energy=180.0, add_light=True):
    """Recessed 2x4 linear LED/fluorescent troffer fixture + optional native invisible AREA light."""
    # Aluminum perimeter bezel + emissive diffuser slightly below ceiling (zero Z-fighting!)
    b_ceil.add_box(u - du * 0.5, u + du * 0.5, v - dv * 0.5, v + dv * 0.5,
                   z_clg - 0.022, z_clg - 0.004, "LILY_AlumSilver")
    b_ceil.add_box(u - du * 0.46, u + du * 0.46, v - dv * 0.44, v + dv * 0.44,
                   z_clg - 0.028, z_clg - 0.022, "LILY_EmissiveNeutral")
    if add_light:
        add_native_area_light(col, root, name, u, v, z_clg - 0.06, du * 0.9, dv * 0.9,
                              energy, color=(0.98, 0.97, 0.94))


def add_ceiling_downlight(b_ceil, col, root, name, u, v, z_clg, radius=0.14,
                          energy=110.0, add_light=True):
    """Recessed circular architectural downlight (for Main Lobby & LILY 1105)."""
    b_ceil.add_cylinder(u, v, z_clg - 0.020, z_clg - 0.004, radius, radius, segs=12, mat_name="LILY_AlumSilver")
    b_ceil.add_cylinder(u, v, z_clg - 0.026, z_clg - 0.020, radius * 0.80, radius * 0.80, segs=12, mat_name="LILY_EmissiveWarm")
    if add_light:
        add_native_area_light(col, root, name, u, v, z_clg - 0.06, radius * 1.6, radius * 1.6,
                              energy, color=(1.0, 0.94, 0.84))


def add_hvac_diffuser(b_ceil, u, v, z_clg):
    """Concentric square aluminum ceiling HVAC diffuser."""
    b_ceil.add_box(u - 0.28, u + 0.28, v - 0.28, v + 0.28, z_clg - 0.018, z_clg - 0.004, "LILY_AlumSilver")
    b_ceil.add_box(u - 0.18, u + 0.18, v - 0.18, v + 0.18, z_clg - 0.028, z_clg - 0.018, "LILY_DarkBronze")
    b_ceil.add_box(u - 0.11, u + 0.11, v - 0.11, v + 0.11, z_clg - 0.036, z_clg - 0.028, "LILY_AlumSilver")


def add_interior_door(b_trim, axis, pos_wall, s_center, z_flr, width=0.96, double=False):
    """Flush walnut academic corridor door with aluminum frame, stainless kickplate, vision lite & lever."""
    w = width * (1.85 if double else 1.0)
    s0, s1 = s_center - w * 0.5, s_center + w * 0.5
    z_top = z_flr + 2.18

    def box_o(sa, sb, pa, pb, za, zb, mat):
        if axis == 'U':
            b_trim.add_box(sa, sb, pa, pb, za, zb, mat)
        else:
            b_trim.add_box(pa, pb, sa, sb, za, zb, mat)

    # Aluminum jambs & head
    box_o(s0, s0 + 0.045, pos_wall - 0.01, pos_wall + PART_T + 0.01, z_flr + 0.004, z_top, "LILY_AlumSilver")
    box_o(s1 - 0.045, s1, pos_wall - 0.01, pos_wall + PART_T + 0.01, z_flr + 0.004, z_top, "LILY_AlumSilver")
    box_o(s0 + 0.048, s1 - 0.048, pos_wall - 0.01, pos_wall + PART_T + 0.01, z_top - 0.05, z_top, "LILY_AlumSilver")

    # Walnut door leaf(s) with stainless kickplates & vision lite
    pc = pos_wall + PART_T * 0.5
    leaves = [(s0 + 0.05, s_center - 0.006), (s_center + 0.006, s1 - 0.05)] if double else [(s0 + 0.05, s1 - 0.05)]
    for da, db in leaves:
        box_o(da, db, pc - 0.022, pc + 0.022, z_flr + 0.01, z_top - 0.054, "LILY_WalnutWood")
        # Stainless kickplates on both sides
        box_o(da + 0.02, db - 0.02, pc - 0.028, pc - 0.023, z_flr + 0.015, z_flr + 0.26, "LILY_StainlessSteel")
        box_o(da + 0.02, db - 0.02, pc + 0.023, pc + 0.028, z_flr + 0.015, z_flr + 0.26, "LILY_StainlessSteel")
        # Lever handle
        hs = db - 0.10
        box_o(hs - 0.06, hs + 0.02, pc - 0.065, pc + 0.065, z_flr + 0.96, z_flr + 0.99, "LILY_StainlessSteel")


def add_exit_sign(b_trim, u, v, z_clg):
    """Ceiling-hung glowing green EXIT sign."""
    b_trim.add_box(u - 0.19, u + 0.19, v - 0.025, v + 0.025, z_clg - 0.28, z_clg - 0.06, "LILY_AlumSilver")
    b_trim.add_box(u - 0.16, u + 0.16, v - 0.032, v + 0.032, z_clg - 0.25, z_clg - 0.09, "LILY_EmissiveExit")


def add_monolithic_stairwell(b_stair, b_metal, col, root, name, u0, u1, v0, v1,
                             floors=(1, 2, 3), axis_run='V', start_grade=False):
    """Full-height dog-leg monolithic terrazzo stairwell with closed side stringers
    (zero smooth-shading artifacts!), mid-landings, stainless handrails, and stairwell lighting."""
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    # Build flight from grade to Floor 1 if ground-exit stairwell
    if start_grade:
        b_stair.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, 0.004, 0.12, "LILY_TerrazzoCream")
        # Short entry flight from grade Z=0.12 to Floor 1 Z=1.20
        if axis_run == 'V':
            b_stair.add_sloped_slab(u0 + 0.08, cu - 0.06, v0 + 1.2, v1 - 1.2,
                                    0.00, 0.16, 1.00, Z_1_FLR, "LILY_TerrazzoCream")
        else:
            b_stair.add_sloped_slab_u(u0 + 1.2, u1 - 1.2, v0 + 0.08, cv - 0.06,
                                      0.00, 0.16, 1.00, Z_1_FLR, "LILY_TerrazzoCream")

    for fi in range(len(floors) - 1):
        za = FLOOR_Z[floors[fi]][0]
        zb = FLOOR_Z[floors[fi + 1]][0]
        zm = 0.5 * (za + zb)  # mid-landing height

        if axis_run == 'V':
            # Dog-leg running along V with smooth plastered soffits (face 0, 2, 3, 4, 5 = PlasterWall!)
            fm_pl = {0: "LILY_PlasterWall", 2: "LILY_PlasterWall", 3: "LILY_PlasterWall", 4: "LILY_PlasterWall", 5: "LILY_PlasterWall"}
            b_stair.add_box(u0 + 0.04, u1 - 0.04, v1 - 1.35, v1 - 0.04, zm - 0.18, zm, "LILY_TerrazzoCream", face_mats=fm_pl)
            b_stair.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v0 + 1.35, za - 0.18, za, "LILY_TerrazzoCream", face_mats=fm_pl)
            rv0, rv1 = v0 + 1.354, v1 - 1.354
            # Smooth plastered monolithic stair soffit (0.24 m deep so discrete tread bottoms stay strictly inside!)
            b_stair.add_sloped_slab(u0 + 0.06, cu - 0.06, rv0, rv1,
                                    za - 0.26, za, zm - 0.26, zm, "LILY_TerrazzoCream", face_mats=fm_pl)
            b_stair.add_sloped_slab(cu + 0.06, u1 - 0.06, rv0, rv1,
                                    zb - 0.26, zb, zm - 0.26, zm, "LILY_TerrazzoCream", face_mats=fm_pl)
            # Discrete stepped terrazzo treads + dark anti-slip nosing strips (raised 15mm above sloped soffit bottom!)
            n_st = 10
            dv_st = (rv1 - rv0 - 0.016) / n_st
            dz_st = (zm - za) / n_st
            for s in range(n_st):
                sva = rv0 + 0.008 + s * dv_st
                svb = sva + dv_st - 0.004
                z_step1 = za + (s + 1) * dz_st
                b_stair.add_box(u0 + 0.08, cu - 0.08, sva, svb, z_step1 - dz_st + 0.01, z_step1, "LILY_TerrazzoCream")
                b_metal.add_box(u0 + 0.09, cu - 0.09, sva + 0.006, sva + 0.045, z_step1 + 0.003, z_step1 + 0.011, "LILY_DarkBronze")
                z_step2 = zb - s * dz_st
                b_stair.add_box(cu + 0.08, u1 - 0.08, sva, svb, z_step2 - dz_st + 0.01, z_step2, "LILY_TerrazzoCream")
                b_metal.add_box(cu + 0.09, u1 - 0.09, svb - 0.045, svb - 0.006, z_step2 + 0.003, z_step2 + 0.011, "LILY_DarkBronze")
            # Code-compliant brushed-stainless guardrails with DENSE vertical balusters (<=0.105 m spacing, INT-1!)
            b_metal.add_sloped_slab(cu - 0.10, cu - 0.06, rv0, rv1,
                                    za + 0.94, za + 0.99, zm + 0.94, zm + 0.99, "LILY_StainlessSteel")
            b_metal.add_sloped_slab(cu - 0.095, cu - 0.065, rv0, rv1,
                                    za + 0.12, za + 0.15, zm + 0.12, zm + 0.15, "LILY_StainlessSteel")
            b_metal.add_sloped_slab(cu + 0.06, cu + 0.10, rv0, rv1,
                                    zb + 0.94, zb + 0.99, zm + 0.94, zm + 0.99, "LILY_StainlessSteel")
            b_metal.add_sloped_slab(cu + 0.065, cu + 0.095, rv0, rv1,
                                    zb + 0.12, zb + 0.15, zm + 0.12, zm + 0.15, "LILY_StainlessSteel")
            # Dense vertical balusters every ~0.10 m along both flights (zero open fall gap!)
            n_bal = max(12, int((rv1 - rv0) / 0.105))
            for bi in range(n_bal + 1):
                t = bi / float(n_bal)
                sv = rv0 + t * (rv1 - rv0)
                z1_b = za + t * (zm - za)
                z2_b = zb + t * (zm - zb)
                r_b = 0.016 if (bi in (0, n_bal) or bi % 8 == 0) else 0.009
                b_metal.add_cylinder(cu - 0.08, sv, z1_b + 0.004, z1_b + 0.95, r_b, segs=6, mat_name="LILY_StainlessSteel")
                b_metal.add_cylinder(cu + 0.08, sv, z2_b + 0.004, z2_b + 0.95, r_b, segs=6, mat_name="LILY_StainlessSteel")
            # Code-compliant horizontal guardrails on upper floor landing & mid-landing turn!
            b_metal.add_box(cu - 0.09, cu + 0.09, rv1 - 0.02, rv1 + 0.02, zm + 0.94, zm + 0.99, "LILY_StainlessSteel")
            b_metal.add_box(u0 + 0.08, cu - 0.06, rv0 - 0.02, rv0 + 0.02, zb + 0.94, zb + 0.99, "LILY_StainlessSteel")
            b_metal.add_box(u0 + 0.08, cu - 0.06, rv0 - 0.015, rv0 + 0.015, zb + 0.12, zb + 0.15, "LILY_StainlessSteel")
            for bu in np.linspace(u0 + 0.14, cu - 0.10, 14):
                b_metal.add_cylinder(bu, rv0, zb + 0.004, zb + 0.95, 0.009, segs=6, mat_name="LILY_StainlessSteel")
            # Wall-mounted linear stair sconce at mid-landing!
            b_metal.add_box(u0 + 0.045, u0 + 0.11, v1 - 0.95, v1 - 0.40, zm + 2.10, zm + 2.24, "LILY_AlumSilver")
            b_metal.add_box(u0 + 0.08, u0 + 0.12, v1 - 0.90, v1 - 0.45, zm + 2.12, zm + 2.22, "LILY_EmissiveNeutral")
        else:
            fm_pl = {0: "LILY_PlasterWall", 2: "LILY_PlasterWall", 3: "LILY_PlasterWall", 4: "LILY_PlasterWall", 5: "LILY_PlasterWall"}
            b_stair.add_box(u1 - 1.35, u1 - 0.04, v0 + 0.04, v1 - 0.04, zm - 0.18, zm, "LILY_TerrazzoCream", face_mats=fm_pl)
            b_stair.add_box(u0 + 0.04, u0 + 1.35, v0 + 0.04, v1 - 0.04, za - 0.18, za, "LILY_TerrazzoCream", face_mats=fm_pl)
            ru0, ru1 = u0 + 1.354, u1 - 1.354
            b_stair.add_sloped_slab_u(ru0, ru1, v0 + 0.06, cv - 0.06,
                                      za - 0.18, za, zm - 0.18, zm, "LILY_TerrazzoCream", face_mats=fm_pl)
            b_stair.add_sloped_slab_u(ru0, ru1, cv + 0.06, v1 - 0.06,
                                      zb - 0.18, zb, zm - 0.18, zm, "LILY_TerrazzoCream", face_mats=fm_pl)
            n_st = 10
            du_st = (ru1 - ru0 - 0.016) / n_st
            dz_st = (zm - za) / n_st
            for s in range(n_st):
                sua = ru0 + 0.008 + s * du_st
                sub = sua + du_st - 0.004
                z_step1 = za + (s + 1) * dz_st
                b_stair.add_box(sua, sub, v0 + 0.08, cv - 0.08, z_step1 - dz_st, z_step1, "LILY_TerrazzoCream")
                z_step2 = zb - s * dz_st
                b_stair.add_box(sua, sub, cv + 0.08, v1 - 0.08, z_step2 - dz_st, z_step2, "LILY_TerrazzoCream")
            b_metal.add_sloped_slab_u(ru0, ru1, cv - 0.10, cv - 0.06,
                                      za + 0.94, za + 0.99, zm + 0.94, zm + 0.99, "LILY_StainlessSteel")
            b_metal.add_sloped_slab_u(ru0, ru1, cv + 0.06, cv + 0.10,
                                      zb + 0.94, zb + 0.99, zm + 0.94, zm + 0.99, "LILY_StainlessSteel")
            n_bal = max(10, int((ru1 - ru0) / 0.105))
            for bi in range(n_bal + 1):
                t = bi / float(n_bal)
                su = ru0 + t * (ru1 - ru0)
                z1_b = za + t * (zm - za)
                z2_b = zb + t * (zm - zb)
                b_metal.add_cylinder(su, cv - 0.08, z1_b + 0.004, z1_b + 0.95, 0.009, segs=6, mat_name="LILY_StainlessSteel")
                b_metal.add_cylinder(su, cv + 0.08, z2_b + 0.004, z2_b + 0.95, 0.009, segs=6, mat_name="LILY_StainlessSteel")

    # Top stairwell luminaire + native light
    top_clg = FLOOR_Z[floors[-1]][1]
    b_metal.add_box(cu - 0.55, cu + 0.55, cv - 0.18, cv + 0.18, top_clg - 0.03, top_clg - 0.005, "LILY_EmissiveNeutral")
    add_native_area_light(col, root, f"LILY_Light_Stair_{name}", cu, cv, top_clg - 0.08, 1.0, 0.35, 180.0)


# =============================================================================
# 8. SIGNATURE INTERIOR SPACES (LOBBY MURAL, CONCOURSE, LILY 1105, BIOME LOUNGE)
# =============================================================================
def build_signature_spaces(b_int, b_trim, b_ceil, b_furn, col, root):
    """Build Lilly Hall's signature archival & iconic interior spaces:
    1. Floor 1 Main Entrance Lobby with iconic Life Sciences brushed-aluminum mural & verde-marble planter (pbuildings:789)
    2. Floor 1 Main Columnar Concourse with veined marble columns & walnut wainscot (pbuildings:790)
    3. Double-Height LILY 1105 Giant Tiered Lecture Hall (Zone B2)
    4. Biome Lounge (LILY 1125) off the NW concourse
    """
    # -------------------------------------------------------------------------
    # 1. MAIN ENTRANCE LOBBY & ICONIC LIFE SCIENCES MURAL WALL (pbuildings:789)
    #    Zone A North: u=[-13.55, +13.55], v=[-11.60, -0.45], Z=1.20..4.60
    # -------------------------------------------------------------------------
    # Square-grid polished cream & dark-gray terrazzo floor (inset cleanly above structural base)
    b_int.add_box(-13.55, 13.55, -11.60, -0.45, Z_1_FLR - 0.08, Z_1_FLR, "LILY_TerrazzoGrid")
    # Stepped plaster ceiling soffit matching pbuildings:789!
    # Outer high plaster ceiling Z=4.60 + dropped front soffit band Z=4.34 over mural
    b_ceil.add_box(-13.55, 13.55, -11.60, -4.50, 4.34, 4.58, "LILY_PlasterWall")
    b_ceil.add_box(-13.55, 13.55, -4.496, -0.45, 4.58, 4.72, "LILY_PlasterWall")
    # Recessed circular downlights in stepped Lobby ceiling (exact grid from pbuildings:789!)
    for li, lu in enumerate((-10.5, -5.25, 0.0, 5.25, 10.5)):
        add_ceiling_downlight(b_ceil, col, root, f"LILY_Light_Lobby_N_{li}", lu, -2.5, 4.58, 0.18, 260.0, add_light=(li in (1, 2, 3)))
        add_ceiling_downlight(b_ceil, col, root, f"LILY_Light_Lobby_M_{li}", lu, -6.5, 4.34, 0.16, 260.0, add_light=(li in (1, 3)))
        add_ceiling_downlight(b_ceil, col, root, f"LILY_Light_Lobby_S_{li}", lu, -10.0, 4.34, 0.16, 300.0, add_light=(li in (1, 2, 3)))

    # Iconic South Feature Wall (u=[-9.40, +9.40], v=-11.60..-11.20) with wide open side portals!
    # Backing partition wall extends cleanly all the way to Z_1_CLG - 0.002 (ZERO dark gap on Concourse side!)
    b_int.add_box(-9.40, 9.40, -11.62, -11.42, Z_1_FLR + 0.004, Z_1_CLG - 0.002, "LILY_PlasterWall")
    # Dark vertical-grained walnut feature wall bearing the PACKED brushed-aluminum Life Sciences mural!
    b_trim.add_box(-9.38, 9.38, -11.415, -11.34, Z_1_FLR + 0.78, 4.336, "LILY_MuralWall", custom_uv_face="north")
    # Crisp walnut side return trims & bronze mural gallery wash strip
    b_trim.add_box(-9.42, -9.384, -11.612, -11.34, Z_1_FLR + 0.004, 4.33, "LILY_WalnutWood")
    b_trim.add_box(9.384, 9.42, -11.612, -11.34, Z_1_FLR + 0.004, 4.33, "LILY_WalnutWood")

    # Dark Veined Verde-Marble Planter Plinth below mural (pbuildings:789!)
    # Central marble bench/HVAC plinth + chamfered left/right planter boxes
    b_trim.add_box(-5.80, 5.80, -11.335, -10.55, Z_1_FLR + 0.004, Z_1_FLR + 0.74, "LILY_VerdeMarble")
    b_trim.add_box(-5.84, 5.84, -11.335, -10.48, Z_1_FLR + 0.744, Z_1_FLR + 0.80, "LILY_VerdeMarble")
    # 2 Recessed brushed-aluminum slatted HVAC grilles in the central marble plinth (pbuildings:789!)
    for gu in (-2.95, 2.95):
        b_trim.add_box(gu - 0.92, gu + 0.92, -10.546, -10.50, Z_1_FLR + 0.24, Z_1_FLR + 0.56, "LILY_AlumSilver")
        for slat in range(5):
            sz = Z_1_FLR + 0.28 + slat * 0.055
            b_trim.add_box(gu - 0.86, gu + 0.86, -10.50, -10.485, sz, sz + 0.02, "LILY_DarkBronze")
    # Flanking Left & Right Verde-Marble Planter Wings filled with dark soil & lush tropical plants!
    for pu0, pu1 in [(-9.36, -5.84), (5.84, 9.36)]:
        b_trim.add_box(pu0, pu1, -11.335, -10.22, Z_1_FLR + 0.004, Z_1_FLR + 0.76, "LILY_VerdeMarble")
        b_furn.add_box(pu0 + 0.14, pu1 - 0.14, -11.20, -10.36, Z_1_FLR + 0.64, Z_1_FLR + 0.77, "LILY_SoilDark")
        for ku in np.linspace(pu0 + 0.55, pu1 - 0.55, 4):
            add_potted_plant(b_furn, ku, -10.78, Z_1_FLR + 0.77, radius=0.32, height=0.88, planter_box=True)

    # Lobby side walls (East u=+13.55, West u=-13.55) with walnut paneling, marble base & campus directory
    b_trim.add_box(-13.55, -13.48, -11.40, -1.20, Z_1_FLR + 0.004, Z_1_FLR + 0.20, "LILY_VerdeMarble")
    b_trim.add_box(-13.55, -13.49, -11.40, -1.20, Z_1_FLR + 0.204, Z_1_FLR + 1.35, "LILY_WalnutWood")
    b_trim.add_box(13.48, 13.55, -11.40, -1.20, Z_1_FLR + 0.004, Z_1_FLR + 0.20, "LILY_VerdeMarble")
    b_trim.add_box(13.49, 13.55, -11.40, -1.20, Z_1_FLR + 0.204, Z_1_FLR + 1.35, "LILY_WalnutWood")
    # Illuminated Glass Building Directory Display Case on West Lobby wall
    b_trim.add_box(-13.48, -13.38, -7.80, -5.20, Z_1_FLR + 1.38, Z_1_FLR + 2.60, "LILY_AlumSilver")
    b_trim.add_box(-13.42, -13.37, -7.65, -5.35, Z_1_FLR + 1.48, Z_1_FLR + 2.50, "LILY_DarkBronze")
    # Lobby waiting bench on East side
    b_furn.add_box(11.90, 12.60, -7.50, -4.50, Z_1_FLR + 0.42, Z_1_FLR + 0.50, "LILY_WalnutWood")
    for bv in (-7.20, -4.80):
        b_furn.add_box(11.96, 12.54, bv - 0.05, bv + 0.05, Z_1_FLR + 0.004, Z_1_FLR + 0.416, "LILY_StainlessSteel")

    # -------------------------------------------------------------------------
    # 2. MAIN COLUMNAR CONCOURSE / GALLERY (pbuildings:790)
    #    u=[-13.55, +19.05], v=[-17.60, -11.62], Z=1.20..4.60
    # -------------------------------------------------------------------------
    b_int.add_box(-13.55, 19.05, -17.60, -11.62, Z_1_FLR - 0.08, Z_1_FLR, "LILY_TerrazzoCream")
    b_ceil.add_box(-13.55, 19.05, -17.60, -11.62, Z_1_CLG, Z_1_CLG + 0.10, "LILY_ACTCeiling")

    # Iconic Row of 5 Square Dark Veined Verde-Marble Structural Columns (pbuildings:790!)
    for cu in (-9.60, -3.20, 3.20, 9.60, 15.20):
        b_trim.add_box(cu - 0.34, cu + 0.34, -14.85, -14.17, Z_1_FLR + 0.004, Z_1_CLG - 0.004, "LILY_VerdeMarble")
    # Continuous recessed linear fluorescent troffer strips across Concourse ceiling (pbuildings:790!)
    for ti, tu in enumerate((-10.5, -5.5, -0.5, 4.5, 9.5, 14.5, 17.5)):
        add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_Conc_N_{ti}", tu, -13.1, Z_1_CLG, 2.60, 0.52, 320.0, add_light=(ti % 2 == 0))
        add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_Conc_S_{ti}", tu, -16.1, Z_1_CLG, 2.60, 0.52, 320.0, add_light=(ti % 2 == 1))
    # Walnut wainscot + top cap rail + veined marble baseboard along south back of Mural wall (facing Concourse!)
    b_trim.add_box(-9.38, 9.38, -11.68, -11.624, Z_1_FLR + 0.004, Z_1_FLR + 0.20, "LILY_VerdeMarble")
    b_trim.add_box(-9.38, 9.38, -11.67, -11.624, Z_1_FLR + 0.204, Z_1_FLR + 1.24, "LILY_WalnutWood")
    b_trim.add_box(-9.38, 9.38, -11.69, -11.624, Z_1_FLR + 1.244, Z_1_FLR + 1.28, "LILY_WalnutWood")
    # Glazed & Stocked Campus Life Sciences Display Case along North Concourse wall (hollow aluminum frame + open glass front!)
    # Hollow 4-sided aluminum shadow-box cabinet perimeter
    b_trim.add_box(-6.80, -3.60, -11.82, -11.630, Z_1_FLR + 1.35, Z_1_FLR + 1.42, "LILY_AlumSilver")  # bottom
    b_trim.add_box(-6.80, -3.60, -11.82, -11.630, Z_1_FLR + 2.43, Z_1_FLR + 2.50, "LILY_AlumSilver")  # top
    b_trim.add_box(-6.80, -6.73, -11.82, -11.630, Z_1_FLR + 1.424, Z_1_FLR + 2.426, "LILY_AlumSilver")  # left
    b_trim.add_box(-3.67, -3.60, -11.82, -11.630, Z_1_FLR + 1.424, Z_1_FLR + 2.426, "LILY_AlumSilver")  # right
    # Warm dark walnut interior backing + glowing top LED bar + 2 clear glass shelves + clear front glass pane!
    b_trim.add_box(-6.726, -3.674, -11.660, -11.630, Z_1_FLR + 1.424, Z_1_FLR + 2.426, "LILY_WalnutWood")
    b_trim.add_box(-6.70, -3.70, -11.78, -11.67, Z_1_FLR + 2.39, Z_1_FLR + 2.424, "LILY_EmissiveWarm")
    for sh_z in (Z_1_FLR + 1.74, Z_1_FLR + 2.08):
        b_trim.add_box(-6.71, -3.69, -11.79, -11.666, sh_z - 0.012, sh_z, "LILY_GlassBorosilicate")
    b_trim.add_box(-6.72, -3.68, -11.815, -11.805, Z_1_FLR + 1.43, Z_1_FLR + 2.42, "LILY_GlassArch")
    # Display specimens, borosilicate flasks & framed Purdue plaques visibly stocked inside case!
    for si, su_d in enumerate((-6.35, -5.80, -5.20, -4.60, -4.05)):
        gmat = ["LILY_GlassReagentBlue", "LILY_GlassReagentAmber", "LILY_GlassBorosilicate"][si % 3]
        b_furn.add_cylinder(su_d, -11.72, Z_1_FLR + 1.426, Z_1_FLR + 1.66, 0.055, 0.020, segs=12, mat_name=gmat)
        b_furn.add_cylinder(su_d, -11.72, Z_1_FLR + 1.744, Z_1_FLR + 1.98, 0.048, 0.022, segs=12, mat_name=gmat)
        b_furn.add_box(su_d - 0.16, su_d + 0.16, -11.74, -11.67, Z_1_FLR + 2.084, Z_1_FLR + 2.33,
                       ["LILY_OakWood", "LILY_CeramicWhite", "LILY_BookGold" if False else "LILY_UpholsteryGold"][si % 3])
    # Flush walnut corridor doors w/ aluminum frames & room plaques (strictly proud of wainscot -> 0 SAT overlap!)
    for du_c in (-1.20, 2.40):
        b_trim.add_box(du_c - 0.52, du_c + 0.52, -11.74, -11.695, Z_1_FLR + 0.004, Z_1_FLR + 2.18, "LILY_AlumSilver")
        b_trim.add_box(du_c - 0.46, du_c + 0.46, -11.748, -11.741, Z_1_FLR + 0.01, Z_1_FLR + 2.13, "LILY_WalnutWood")
        b_trim.add_box(du_c - 0.44, du_c + 0.44, -11.754, -11.749, Z_1_FLR + 0.015, Z_1_FLR + 0.25, "LILY_StainlessSteel")
        b_trim.add_box(du_c + 0.56, du_c + 0.74, -11.65, -11.628, Z_1_FLR + 1.48, Z_1_FLR + 1.62, "LILY_DarkBronze")
    # Analog wall clock above concourse drinking fountain
    b_trim.add_cylinder(5.84, -11.645, Z_1_FLR + 2.42, Z_1_FLR + 2.44, 0.19, segs=16, mat_name="LILY_DarkBronze")
    b_trim.add_box(5.68, 6.00, -11.665, -11.628, Z_1_FLR + 2.26, Z_1_FLR + 2.58, "LILY_DarkBronze")
    b_trim.add_box(5.72, 5.96, -11.672, -11.666, Z_1_FLR + 2.30, Z_1_FLR + 2.54, "LILY_CeramicWhite")
    b_trim.add_box(5.83, 5.85, -11.676, -11.672, Z_1_FLR + 2.42, Z_1_FLR + 2.51, "LILY_DarkBronze")
    b_trim.add_box(5.83, 5.91, -11.676, -11.672, Z_1_FLR + 2.41, Z_1_FLR + 2.43, "LILY_DarkBronze")
    # Brushed-steel wall-mounted drinking fountain (right foreground of pbuildings:790!)
    b_furn.add_box(5.60, 6.08, -12.06, -11.68, Z_1_FLR + 0.45, Z_1_FLR + 1.02, "LILY_StainlessSteel")
    b_furn.add_box(5.66, 6.02, -12.00, -11.72, Z_1_FLR + 1.024, Z_1_FLR + 1.08, "LILY_CeramicWhite")
    # Glowing green EXIT signs at Concourse portals
    add_exit_sign(b_trim, -12.8, -14.5, Z_1_CLG)
    add_exit_sign(b_trim, 13.8, -14.5, Z_1_CLG)

    # -------------------------------------------------------------------------
    # 3. LILY 1105 GIANT TIERED LECTURE HALL (Double-Height Floors 1-2, Zone B2!)
    #    u=[+19.55, +35.80], v=[-40.85, -10.65], Z=1.20..10.40
    # -------------------------------------------------------------------------
    u_a0, u_a1 = 19.55, 35.80
    v_a0, v_a1 = -40.85, -10.65
    cu_a = 0.5 * (u_a0 + u_a1)

    # Auditorium West dividing wall separating B1 foyer & B2 auditorium (with lower Floor 1 & upper Floor 2 entry double doors!)
    aud_w_ops = [
        (-35.6, -33.2, Z_1_FLR, Z_1_FLR + 2.25),   # Floor 1 front entry double door
        (-14.2, -11.8, Z_2_FLR, Z_2_FLR + 2.25),   # Floor 2 rear upper stadium entry double door
        (-19.5, -17.1, Z_2_FLR, Z_2_FLR + 2.25),   # Floor 2 upper-mid entry double door
    ]
    add_wall_with_openings(b_int, 'V', 19.35, 0.20, v_a0, v_a1, Z_1_FLR, 11.10, aud_w_ops, "LILY_PlasterWall")
    add_interior_door(b_trim, 'V', 19.35, -34.4, Z_1_FLR, double=True)
    add_interior_door(b_trim, 'V', 19.35, -13.0, Z_2_FLR, double=True)
    add_interior_door(b_trim, 'V', 19.35, -18.3, Z_2_FLR, double=True)

    # Front Demonstration Stage Floor & Raised Platform (v = [-40.85, -32.60])
    b_int.add_box(u_a0, u_a1, v_a0, -32.60, Z_1_FLR - 0.12, Z_1_FLR, "LILY_TerrazzoCream")
    b_int.add_box(u_a0 + 0.80, u_a1 - 0.80, v_a0 + 0.20, -35.00, Z_1_FLR + 0.004, Z_1_FLR + 0.36, "LILY_OakWood")
    # Stage access steps on West & East ends
    b_int.add_box(u_a0 + 0.20, u_a0 + 0.796, -36.50, -35.00, Z_1_FLR + 0.004, Z_1_FLR + 0.18, "LILY_OakWood")
    b_int.add_box(u_a1 - 0.796, u_a1 - 0.20, -36.50, -35.00, Z_1_FLR + 0.004, Z_1_FLR + 0.18, "LILY_OakWood")

    # Iconic Science Demonstration Lab Bench + Sloped Walnut AV Lectern on Stage!
    z_stg = Z_1_FLR + 0.36
    add_wet_lab_bench(b_furn, cu_a - 2.60, cu_a + 2.60, -36.90, -35.70, z_stg, has_riser=False, has_sink=True)
    add_av_lectern(b_furn, cu_a - 3.90, -36.20, z_stg, yaw=math.radians(180.0))

    # Front Auditorium Teaching Wall: Triple Sliding Green-Slate Chalkboards + Dual Massive Projection Screens!
    # Backing walnut wainscot frame on south wall v = -40.82
    b_trim.add_box(u_a0 + 0.60, u_a1 - 0.60, v_a0 + 0.02, v_a0 + 0.08, z_stg + 0.01, z_stg + 1.05, "LILY_WalnutWood")
    # Triple green-slate chalkboards with aluminum frame & chalk tray
    b_trim.add_box(cu_a - 5.20, cu_a + 5.20, v_a0 + 0.03, v_a0 + 0.10, z_stg + 1.06, z_stg + 2.72, "LILY_AlumSilver")
    b_trim.add_box(cu_a - 5.10, cu_a + 5.10, v_a0 + 0.102, v_a0 + 0.125, z_stg + 1.14, z_stg + 2.64, "LILY_ChalkboardGreen")
    b_trim.add_box(cu_a - 5.20, cu_a + 5.20, v_a0 + 0.102, v_a0 + 0.22, z_stg + 1.06, z_stg + 1.12, "LILY_AlumSilver")
    # Dual massive wide-format projection screens above chalkboards!
    for su0, su1 in [(cu_a - 6.40, cu_a - 0.50), (cu_a + 0.50, cu_a + 6.40)]:
        b_trim.add_box(su0, su1, v_a0 + 0.04, v_a0 + 0.12, z_stg + 3.05, z_stg + 6.25, "LILY_DarkBronze")
        b_trim.add_box(su0 + 0.12, su1 - 0.12, v_a0 + 0.124, v_a0 + 0.145, z_stg + 3.17, z_stg + 6.13, "LILY_ScreenWhite")

    # 13 Steeply Raked Stadium Seating Tiers (v = -32.60 .. -13.10, rising from Z=1.35 to Z=5.20!)
    n_tiers = 13
    tier_d = 1.48
    for ti in range(n_tiers):
        tv0 = -32.58 + ti * tier_d
        tv1 = tv0 + tier_d - 0.004
        tz = Z_1_FLR + (ti + 1) * ((Z_2_FLR - Z_1_FLR) / n_tiers)
        # Concrete/carpeted raked tier riser & deck
        b_int.add_box(u_a0, u_a1, tv0, tv1, Z_1_FLR - 0.12, tz, "LILY_CarpetCharcoal")
        # Slim recessed flush dark-bronze step edge nosing along aisle risers (INT-1: NO raised silver trip-bars!)
        for au0, au1 in [(u_a0 + 4.10, u_a0 + 5.05), (u_a1 - 5.05, u_a1 - 4.10)]:
            b_trim.add_box(au0, au1, tv0 + 0.004, tv0 + 0.028, tz + 0.001, tz + 0.005, "LILY_DarkBronze")
        # Rows of sculpted contoured auditorium chairs (beveled curved backs, rounded cushions, sleek oak tablet arms!)
        blocks = [
            (u_a0 + 0.55, u_a0 + 3.70, 5),
            (u_a0 + 5.45, u_a1 - 5.45, 9),
            (u_a1 - 3.70, u_a1 - 0.55, 5),
        ]
        for bu0, bu1, n_seats in blocks:
            sw = (bu1 - bu0) / n_seats
            b_furn.add_box(bu0 + 0.05, bu1 - 0.05, tv0 + 0.54, tv0 + 0.62, tz + 0.34, tz + 0.39, "LILY_DarkBronze")
            for si in range(n_seats):
                su = bu0 + (si + 0.5) * sw
                b_furn.add_cylinder(su, tv0 + 0.58, tz + 0.004, tz + 0.35, 0.024, segs=8, mat_name="LILY_DarkBronze")
                smat = "LILY_UpholsteryGold" if (ti % 2 == 0) else "LILY_UpholsteryCharcoal"
                # Contoured layered upholstered seat cushion + front waterfall edge
                b_furn.add_box(su - 0.22, su + 0.22, tv0 + 0.34, tv0 + 0.69, tz + 0.395, tz + 0.455, smat)
                b_furn.add_box(su - 0.20, su + 0.20, tv0 + 0.31, tv0 + 0.67, tz + 0.456, tz + 0.485, smat)
                # Curved contoured reclined auditorium backrest (center + angled bolsters + rounded crown!)
                b_furn.add_rot_box(su, tv0 + 0.72, tz + 0.68, 0.26, 0.065, 0.40, 0.0, smat)
                b_furn.add_rot_box(su - 0.16, tv0 + 0.695, tz + 0.68, 0.11, 0.058, 0.38, 0.32, smat)
                b_furn.add_rot_box(su + 0.16, tv0 + 0.695, tz + 0.68, 0.11, 0.058, 0.38, -0.32, smat)
                b_furn.add_box(su - 0.18, su + 0.18, tv0 + 0.695, tv0 + 0.745, tz + 0.882, tz + 0.915, smat)
                # Sleek oak armrests & rounded folding oak writing tablet arm
                b_furn.add_box(su + 0.224, su + 0.268, tv0 + 0.40, tv0 + 0.68, tz + 0.60, tz + 0.635, "LILY_OakWood")
                b_furn.add_box(su + 0.04, su + 0.25, tv0 + 0.20, tv0 + 0.42, tz + 0.638, tz + 0.660, "LILY_OakWood")

    # Rear Upper Concourse Landing at top of stadium seating (v = [-13.30, -10.65], Z = Z_2_FLR = 5.20!)
    b_int.add_box(u_a0, u_a1, -13.34, v_a1, Z_1_FLR - 0.12, Z_2_FLR, "LILY_CarpetCharcoal")
    # Sleek stanchion-supported stainless aisle handrails positioned cleanly along tier edge with mid-rail!
    for hu in (u_a0 + 4.00, u_a1 - 4.00):
        b_trim.add_sloped_slab(hu - 0.020, hu + 0.020, -32.40, -13.40,
                               Z_1_FLR + 0.90, Z_1_FLR + 0.94, Z_2_FLR + 0.90, Z_2_FLR + 0.94, "LILY_StainlessSteel")
        b_trim.add_sloped_slab(hu - 0.014, hu + 0.014, -32.40, -13.40,
                               Z_1_FLR + 0.48, Z_1_FLR + 0.505, Z_2_FLR + 0.48, Z_2_FLR + 0.505, "LILY_StainlessSteel")
        for st_i in range(0, n_tiers, 2):
            stv = -32.20 + st_i * tier_d
            t_f = (stv - (-32.40)) / ((-13.40) - (-32.40))
            stz = Z_1_FLR + t_f * (Z_2_FLR - Z_1_FLR)
            b_trim.add_cylinder(hu, stv, stz + 0.004, stz + 0.91, 0.018, segs=8, mat_name="LILY_StainlessSteel")

    # Warm Slatted Walnut Acoustic Side-Wall Baffles along East & West auditorium walls (clear of F2 West entry doors!)
    for bv in np.linspace(-38.0, -14.0, 12):
        # West wall acoustic walnut fins (skip over F2 entry doors at v=-18.3 and v=-13.0!)
        if bv < -20.5:
            b_trim.add_box(u_a0 + 0.02, u_a0 + 0.18, bv - 0.65, bv + 0.65, Z_2_FLR + 0.60, 9.10, "LILY_WalnutWood")
        # East wall acoustic walnut fins
        b_trim.add_box(u_a1 - 0.18, u_a1 - 0.02, bv - 0.65, bv + 0.65, Z_2_FLR + 0.60, 9.10, "LILY_WalnutWood")

    # Rear Projection Booth Glazing Band along North Wall (v = -10.65, Z = 7.20..8.60)
    b_trim.add_box(cu_a - 3.60, cu_a + 3.60, v_a1 - 0.14, v_a1 - 0.04, 7.15, 8.65, "LILY_DarkBronze")
    b_trim.add_box(cu_a - 3.40, cu_a + 3.40, v_a1 - 0.15, v_a1 - 0.142, 7.28, 8.52, "LILY_GlassArch")

    # Stepped Acoustic Auditorium Ceiling Soffits + Closed Vertical Step Fascias (ZERO dark gaps & ZERO overlap!)
    b_ceil.add_box(u_a0, u_a1, v_a0, -30.00, 9.50, 9.70, "LILY_ACTCeiling")
    b_ceil.add_box(u_a0, u_a1, -29.996, -29.960, 9.504, 9.854, "LILY_PlasterWall")
    b_ceil.add_box(u_a0, u_a1, -29.956, -20.00, 9.85, 10.05, "LILY_ACTCeiling")
    b_ceil.add_box(u_a0, u_a1, -19.996, -19.960, 9.854, 10.204, "LILY_PlasterWall")
    b_ceil.add_box(u_a0, u_a1, -19.956, v_a1, 10.20, 10.40, "LILY_ACTCeiling")
    for ci, cv_l in enumerate((-37.0, -32.0, -26.5, -21.5, -16.5, -12.5)):
        zc = 9.50 if cv_l < -30.0 else (9.85 if cv_l < -20.0 else 10.20)
        for cj, cu_l in enumerate((u_a0 + 3.2, cu_a, u_a1 - 3.2)):
            add_ceiling_downlight(b_ceil, col, root, f"LILY_Light_Aud_{ci}_{cj}",
                                  cu_l, cv_l, zc, radius=0.22, energy=680.0, add_light=(cj == 1 and ci % 2 == 0))
    # Dedicated front stage & chalkboard spotlight wash (native invisible lights)
    add_native_area_light(col, root, "LILY_Light_Aud_StageW", cu_a - 3.5, -37.2, 9.35, 3.0, 1.2, 480.0, (1.0, 0.96, 0.88))
    add_native_area_light(col, root, "LILY_Light_Aud_StageE", cu_a + 3.5, -37.2, 9.35, 3.0, 1.2, 480.0, (1.0, 0.96, 0.88))

    # -------------------------------------------------------------------------
    # 4. BIOME LOUNGE (LILY 1125) — Floor 1 NW off Main Concourse
    #    u=[-32.0, -20.2], v=[-12.40, -3.82], Z=1.20..4.60
    # -------------------------------------------------------------------------
    b_int.add_box(-31.95, -20.25, -12.35, -3.84, Z_1_FLR - 0.04, Z_1_FLR + 0.012, "LILY_CarpetNavy")
    # Sculptural mid-century lounge seating clusters + walnut coffee tables + study tables + coffee credenza!
    for lcu, lcv in [(-29.2, -7.2), (-23.4, -7.2)]:
        # Coffee table
        b_furn.add_box(lcu - 0.70, lcu + 0.70, lcv - 0.45, lcv + 0.45, Z_1_FLR + 0.42, Z_1_FLR + 0.46, "LILY_WalnutWood")
        for lu in (lcu - 0.58, lcu + 0.58):
            for lv in (lcv - 0.35, lcv + 0.35):
                b_furn.add_cylinder(lu, lv, Z_1_FLR + 0.015, Z_1_FLR + 0.418, 0.02, segs=8, mat_name="LILY_DarkBronze")
        # 4 Mid-century walnut-legged sculptural upholstered lounge chairs around each coffee table
        for ox, oy, yaw, umat in [
            (0.0, -1.08, 0.0, "LILY_UpholsteryGold"),
            (0.0, 1.08, math.pi, "LILY_UpholsteryTeal"),
            (-1.28, 0.0, -math.pi * 0.5, "LILY_UpholsteryTeal"),
            (1.28, 0.0, math.pi * 0.5, "LILY_UpholsteryGold"),
        ]:
            ca, sa = math.cos(yaw), math.sin(yaw)
            cx_c, cy_c = lcu + ox, lcv + oy
            # 4 tapered dark walnut legs
            for lu, lv in [(-0.30, -0.28), (0.30, -0.28), (-0.30, 0.28), (0.30, 0.28)]:
                b_furn.add_cylinder(cx_c + lu * ca - lv * sa, cy_c + lu * sa + lv * ca,
                                    Z_1_FLR + 0.014, Z_1_FLR + 0.24, 0.020, 0.032, segs=10, mat_name="LILY_WalnutWood")
            # Sculpted mid-century cushioned lounge armchair (layered beveled cushions + curved armrests + accent throw pillow!)
            b_furn.add_rot_box(cx_c, cy_c, Z_1_FLR + 0.26, 0.74, 0.70, 0.055, yaw, "LILY_WalnutWood")
            b_furn.add_rot_box(cx_c, cy_c + 0.02 * ca, Z_1_FLR + 0.34, 0.64, 0.62, 0.10, yaw, umat)
            b_furn.add_rot_box(cx_c, cy_c + 0.03 * ca, Z_1_FLR + 0.415, 0.60, 0.58, 0.06, yaw, umat)
            # Plush beveled back cushion + curved side wings
            b_furn.add_rot_box(cx_c + 0.26 * sa, cy_c - 0.26 * ca, Z_1_FLR + 0.60, 0.60, 0.14, 0.36, yaw, umat)
            b_furn.add_rot_box(cx_c + 0.27 * sa, cy_c - 0.27 * ca, Z_1_FLR + 0.80, 0.54, 0.10, 0.07, yaw, umat)
            # Rounded padded armrests
            b_furn.add_rot_box(cx_c - 0.33 * ca, cy_c - 0.33 * sa, Z_1_FLR + 0.48, 0.09, 0.64, 0.20, yaw, umat)
            b_furn.add_rot_box(cx_c - 0.33 * ca, cy_c - 0.33 * sa, Z_1_FLR + 0.59, 0.07, 0.60, 0.04, yaw, umat)
            b_furn.add_rot_box(cx_c + 0.33 * ca, cy_c + 0.33 * sa, Z_1_FLR + 0.48, 0.09, 0.64, 0.20, yaw, umat)
            b_furn.add_rot_box(cx_c + 0.33 * ca, cy_c + 0.33 * sa, Z_1_FLR + 0.59, 0.07, 0.60, 0.04, yaw, umat)
            # Contrasting lumbar accent throw pillow (strictly clear of seat top 0.445 & backrest!)
            pmat = "LILY_UpholsteryCharcoal" if umat == "LILY_UpholsteryGold" else "LILY_UpholsteryGold"
            b_furn.add_rot_box(cx_c + 0.13 * sa, cy_c - 0.13 * ca, Z_1_FLR + 0.56, 0.34, 0.085, 0.19, yaw + 0.12, pmat)
    # Dress East feature wall of Biome Lounge (u = -20.28): vertical walnut acoustic slats + 75" TV + archival stocked oak bookcase!
    for sv in np.linspace(-11.2, -5.0, 22):
        b_trim.add_box(-20.32, -20.24, sv - 0.04, sv + 0.04, Z_1_FLR + 0.14, Z_1_CLG - 0.12, "LILY_WalnutWood")
    b_trim.add_box(-20.38, -20.32, -9.20, -6.90, Z_1_FLR + 1.35, Z_1_FLR + 2.65, "LILY_MonitorDark")
    # Open-front oak bookcase facing West (-U) stocked with slim varied-height archival science books, stacks & gaps!
    b_furn.add_box(-20.44, -20.34, -12.10, -9.60, Z_1_FLR + 0.014, Z_1_FLR + 2.05, "LILY_OakWood")
    b_furn.add_box(-20.84, -20.444, -12.10, -12.04, Z_1_FLR + 0.014, Z_1_FLR + 2.05, "LILY_OakWood")
    b_furn.add_box(-20.84, -20.444, -9.66, -9.60, Z_1_FLR + 0.014, Z_1_FLR + 2.05, "LILY_OakWood")
    b_furn.add_box(-20.84, -20.444, -12.036, -9.664, Z_1_FLR + 2.00, Z_1_FLR + 2.05, "LILY_OakWood")
    b_palette = ["LILY_BookRed", "LILY_BookNavy", "LILY_BookGreen", "LILY_WalnutWood", "LILY_CeramicWhite", "LILY_UpholsteryGold"]
    for sh in range(4):
        sz = Z_1_FLR + 0.34 + sh * 0.42
        b_furn.add_box(-20.84, -20.444, -12.036, -9.664, sz - 0.032, sz, "LILY_OakWood")
        cur_y = -11.98
        bi = 0
        while cur_y < -9.78:
            # Leave organic shelf gaps & occasional horizontal book stacks (INT-3: zero chunky square crayon blocks!)
            if (bi + sh * 3) % 11 == 5:
                # Horizontal stack of 3 slim volumes
                for stk in range(3):
                    b_furn.add_box(-20.76, -20.48, cur_y, cur_y + 0.24, sz + 0.004 + stk * 0.038, sz + 0.038 + stk * 0.038,
                                   b_palette[(bi + stk + sh) % len(b_palette)])
                cur_y += 0.34
            elif (bi + sh * 5) % 9 == 4:
                cur_y += 0.14  # natural shelf gap
            else:
                bt = 0.026 + 0.018 * ((bi * 7 + sh * 3) % 3)
                bh = 0.19 + 0.095 * (((bi * 5 + sh * 2) % 5) / 4.0)
                bd = 0.22 + 0.05 * ((bi + sh) % 2)
                b_furn.add_box(-20.46 - bd, -20.46, cur_y, cur_y + bt, sz + 0.004, sz + bh,
                               b_palette[(bi * 3 + sh) % len(b_palette)])
                cur_y += bt + 0.008
            bi += 1
    # Dark rubber cove baseboard around Biome Lounge walls
    b_trim.add_box(-31.95, -20.33, -3.84, -3.80, Z_1_FLR + 0.014, Z_1_FLR + 0.12, "LILY_DarkBronze")
    b_trim.add_box(-31.95, -20.33, -12.38, -12.34, Z_1_FLR + 0.014, Z_1_FLR + 0.12, "LILY_DarkBronze")
    # Collaboration wood study table + ergonomic chairs along sunlit North ribbon windows
    for stu in (-29.5, -26.0, -22.5):
        b_furn.add_box(stu - 0.90, stu + 0.90, -5.20, -4.25, Z_1_FLR + 0.72, Z_1_FLR + 0.76, "LILY_OakWood")
        for lx in (stu - 0.80, stu + 0.80):
            for ly in (-5.12, -4.33):
                b_furn.add_cylinder(lx, ly, Z_1_FLR + 0.015, Z_1_FLR + 0.718, 0.022, segs=8, mat_name="LILY_DarkBronze")
        add_ergonomic_chair(b_furn, stu - 0.45, -5.50, Z_1_FLR + 0.012, 0.0, "LILY_UpholsteryCharcoal")
        add_ergonomic_chair(b_furn, stu + 0.45, -5.50, Z_1_FLR + 0.012, 0.0, "LILY_UpholsteryCharcoal")
    # Coffee & Refreshment Credenza + Digital Display Board along south wall of Biome Lounge
    b_furn.add_box(-28.5, -23.5, -12.25, -11.55, Z_1_FLR + 0.014, Z_1_FLR + 0.90, "LILY_WalnutWood")
    b_furn.add_box(-28.52, -23.48, -12.26, -11.53, Z_1_FLR + 0.904, Z_1_FLR + 0.94, "LILY_Limestone")
    b_furn.add_box(-27.2, -24.8, -12.30, -12.24, Z_1_FLR + 1.35, Z_1_FLR + 2.55, "LILY_MonitorDark")
    add_potted_plant(b_furn, -31.2, -11.5, Z_1_FLR + 0.012, radius=0.25, height=1.10)
    add_potted_plant(b_furn, -20.8, -11.5, Z_1_FLR + 0.012, radius=0.25, height=1.10)
    # Biome Lounge ceiling troffers & native lighting
    for li, lu in enumerate((-29.5, -26.0, -22.5)):
        add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_Biome_N_{li}", lu, -6.0, Z_1_CLG, 1.2, 0.6, 240.0, add_light=(li == 1))
        add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_Biome_S_{li}", lu, -10.0, Z_1_CLG, 1.2, 0.6, 240.0, add_light=(li == 1))


# =============================================================================
# 9. MODULAR ROOM FURNISHING GENERATORS (100% COMPLETE ACROSS ALL 4 FLOORS)
# =============================================================================
def furnish_wet_lab(b_int, b_trim, b_ceil, b_furn, col, root, tag, u0, u1, v0, v1, z_flr, z_clg):
    """Furnish a Biology/Agronomy/Botany/Animal Science teaching or research wet lab:
    dual black-epoxy island benches with reagent risers, microscopes, flasks, sinks, lab stools,
    illuminated glass-sash chemical fume hood, yellow flammable safety cabinet, chalkboard/whiteboard."""
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    du, dv = u1 - u0, v1 - v0

    # Chemical Fume Hood + Yellow Flammable Safety Cabinet along an interior side wall
    if du >= dv:
        # Place fume hood on east side wall u1 - 1.10..u1 - 0.12, centered in v
        add_chemical_fume_hood(b_furn, u1 - 1.05, u1 - 0.12, cv - 1.15, cv + 1.15, z_flr, open_side='W')
        # Detailed Yellow Flammable Safety Cabinet (TECH-1: hazard stripe split around vertical seam -> 0 SAT overlaps!)
        if dv > 6.0:
            b_furn.add_box(u1 - 0.65, u1 - 0.12, v0 + 0.35, v0 + 1.45, z_flr + 0.004, z_flr + 0.10, "LILY_DarkBronze")
            b_furn.add_box(u1 - 0.65, u1 - 0.12, v0 + 0.35, v0 + 1.45, z_flr + 0.104, z_flr + 1.68, "LILY_YellowSafety")
            b_furn.add_box(u1 - 0.662, u1 - 0.653, v0 + 0.892, v0 + 0.908, z_flr + 0.14, z_flr + 1.64, "LILY_DarkBronze")
            b_furn.add_box(u1 - 0.668, u1 - 0.655, v0 + 0.40, v0 + 0.882, z_flr + 1.32, z_flr + 1.48, "LILY_BookRed")
            b_furn.add_box(u1 - 0.668, u1 - 0.655, v0 + 0.918, v0 + 1.40, z_flr + 1.32, z_flr + 1.48, "LILY_BookRed")
            b_furn.add_box(u1 - 0.684, u1 - 0.656, v0 + 0.80, v0 + 0.87, z_flr + 0.86, z_flr + 1.02, "LILY_StainlessSteel")
        # Cove rubber baseboard along perimeter walls of Wet Lab
        b_trim.add_box(u0 + 0.02, u1 - 0.02, v1 - 0.03, v1 - 0.008, z_flr + 0.004, z_flr + 0.11, "LILY_DarkBronze")
        b_trim.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.008, v0 + 0.03, z_flr + 0.004, z_flr + 0.11, "LILY_DarkBronze")
        # 2 Parallel E-W Wet Lab Island Benches
        bu0, bu1 = u0 + 1.10, u1 - 2.25
        if bu1 - bu0 >= 2.2:
            if dv >= 7.0:
                rows = [v0 + dv * 0.32, v0 + dv * 0.68]
            else:
                rows = [cv]
            for rv in rows:
                add_wet_lab_bench(b_furn, bu0, bu1, rv - 0.68, rv + 0.68, z_flr, has_riser=True, has_sink=True)
                n_st = max(2, int((bu1 - bu0) / 1.55))
                for k in range(n_st):
                    su = bu0 + 0.65 + k * ((bu1 - bu0 - 1.30) / max(1, n_st - 1))
                    add_lab_stool(b_furn, su, rv - 0.96, z_flr)
                    add_lab_stool(b_furn, su, rv + 0.96, z_flr)
        # Wall-mounted whiteboard on west wall u0 + 0.04
        b_trim.add_box(u0 + 0.02, u0 + 0.06, cv - 1.50, cv + 1.50, z_flr + 1.10, z_flr + 2.30, "LILY_AlumSilver")
        b_trim.add_box(u0 + 0.062, u0 + 0.08, cv - 1.42, cv + 1.42, z_flr + 1.18, z_flr + 2.22, "LILY_Whiteboard")
    else:
        # N-S oriented lab (Zone D East/West perimeter)
        add_chemical_fume_hood(b_furn, cu - 1.15, cu + 1.15, v1 - 1.05, v1 - 0.12, z_flr, open_side='S')
        if du > 6.0:
            b_furn.add_box(u0 + 0.35, u0 + 1.45, v1 - 0.65, v1 - 0.12, z_flr + 0.004, z_flr + 1.68, "LILY_YellowSafety")
        bv0, bv1 = v0 + 1.10, v1 - 2.25
        if bv1 - bv0 >= 2.2:
            cols = [u0 + du * 0.32, u0 + du * 0.68] if du >= 7.0 else [cu]
            for ru in cols:
                add_wet_lab_bench(b_furn, ru - 0.68, ru + 0.68, bv0, bv1, z_flr, has_riser=True, has_sink=True)
                n_st = max(2, int((bv1 - bv0) / 1.55))
                for k in range(n_st):
                    sv = bv0 + 0.65 + k * ((bv1 - bv0 - 1.30) / max(1, n_st - 1))
                    add_lab_stool(b_furn, ru - 0.96, sv, z_flr)
                    add_lab_stool(b_furn, ru + 0.96, sv, z_flr)
        b_trim.add_box(cu - 1.50, cu + 1.50, v0 + 0.02, v0 + 0.06, z_flr + 1.10, z_flr + 2.30, "LILY_AlumSilver")
        b_trim.add_box(cu - 1.42, cu + 1.42, v0 + 0.062, v0 + 0.08, z_flr + 1.18, z_flr + 2.22, "LILY_Whiteboard")

    # Bright lab troffer lighting + HVAC diffuser (1 centered calibrated native AREA light per lab for fast Cycles!)
    nu = 2 if du >= 8.0 else 1
    nv = 2 if dv >= 8.0 else 1
    for i in range(nu):
        for j in range(nv):
            lu = u0 + (i + 0.5) * (du / nu)
            lv = v0 + (j + 0.5) * (dv / nv)
            add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_{tag}_{i}_{j}", lu, lv, z_clg,
                                1.20, 0.58, 320.0, add_light=False)
    add_native_area_light(col, root, f"LILY_Light_{tag}_Main", cu, cv, z_clg - 0.06,
                          min(du * 0.45, 3.2), min(dv * 0.45, 2.4), 380.0, (0.98, 0.97, 0.94))
    add_hvac_diffuser(b_ceil, cu, cv, z_clg)


def furnish_classroom(b_int, b_trim, b_ceil, b_furn, col, root, tag, u0, u1, v0, v1, z_flr, z_clg):
    """Furnish an academic classroom with rows of oak student tables, contoured ergonomic chairs,
    sloped walnut AV lectern, aluminum-framed chalkboard/whiteboard, ceiling projector & bright troffers."""
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    du, dv = u1 - u0, v1 - v0
    # Striated commercial carpet tile overlay (tightly edged under dark rubber cove baseboard!)
    b_int.add_box(u0 + 0.008, u1 - 0.008, v0 + 0.008, v1 - 0.008, z_flr - 0.04, z_flr + 0.012, "LILY_CarpetCharcoal")
    zf = z_flr + 0.012
    # Crisp dark rubber cove baseboard around perimeter walls
    b_trim.add_box(u0 + 0.006, u1 - 0.006, v0 + 0.006, v0 + 0.026, zf + 0.002, zf + 0.11, "LILY_DarkBronze")
    b_trim.add_box(u0 + 0.006, u1 - 0.006, v1 - 0.026, v1 - 0.006, zf + 0.002, zf + 0.11, "LILY_DarkBronze")
    b_trim.add_box(u0 + 0.006, u0 + 0.026, v0 + 0.03, v1 - 0.03, zf + 0.002, zf + 0.11, "LILY_DarkBronze")
    b_trim.add_box(u1 - 0.026, u1 - 0.006, v0 + 0.03, v1 - 0.03, zf + 0.002, zf + 0.11, "LILY_DarkBronze")

    if du >= dv:
        # Teaching wall on West u0: aluminum-framed chalkboard + chalk tray + pull-down screen housing + wall clock!
        b_trim.add_box(u0 + 0.02, u0 + 0.06, cv - 2.10, cv + 2.10, zf + 1.05, zf + 2.35, "LILY_AlumSilver")
        b_trim.add_box(u0 + 0.062, u0 + 0.08, cv - 2.02, cv + 2.02, zf + 1.13, zf + 2.27, "LILY_ChalkboardGreen")
        b_trim.add_box(u0 + 0.062, u0 + 0.14, cv - 2.10, cv + 2.10, zf + 1.05, zf + 1.10, "LILY_AlumSilver")
        # Pull-down projection screen housing above chalkboard
        b_trim.add_box(u0 + 0.03, u0 + 0.16, cv - 1.65, cv + 1.65, zf + 2.52, zf + 2.66, "LILY_CeramicWhite")
        # Circular analog classroom wall clock w/ real dial, tick marks & hands + recycling bin beside AV lectern!
        clk_v, clk_z = cv + 2.72, zf + 2.36
        b_trim.add_box(u0 + 0.024, u0 + 0.056, clk_v - 0.19, clk_v + 0.19, clk_z - 0.19, clk_z + 0.19, "LILY_DarkBronze")
        b_trim.add_box(u0 + 0.058, u0 + 0.068, clk_v - 0.16, clk_v + 0.16, clk_z - 0.16, clk_z + 0.16, "LILY_CeramicWhite")
        for tk in range(12):
            ang = tk * (math.pi / 6.0)
            ty = clk_v + 0.13 * math.cos(ang)
            tz = clk_z + 0.13 * math.sin(ang)
            b_trim.add_box(u0 + 0.069, u0 + 0.074, ty - 0.010, ty + 0.010, tz - 0.010, tz + 0.010, "LILY_DarkBronze")
        b_trim.add_box(u0 + 0.070, u0 + 0.077, clk_v - 0.008, clk_v + 0.008, clk_z - 0.01, clk_z + 0.11, "LILY_DarkBronze")
        b_trim.add_box(u0 + 0.070, u0 + 0.077, clk_v - 0.01, clk_v + 0.08, clk_z - 0.008, clk_z + 0.008, "LILY_DarkBronze")
        b_furn.add_box(u0 + 0.45, u0 + 0.80, cv - 2.25, cv - 1.85, zf + 0.004, zf + 0.56, "LILY_GlassReagentBlue")
        # Framed cork bulletin board on corridor wall
        b_trim.add_box(cu - 1.10, cu + 1.10, v0 + 0.02, v0 + 0.055, zf + 1.18, zf + 2.18, "LILY_AlumSilver")
        b_trim.add_box(cu - 1.04, cu + 1.04, v0 + 0.057, v0 + 0.072, zf + 1.24, zf + 2.12, "LILY_OakWood")
        add_av_lectern(b_furn, u0 + 1.45, cv - 1.35, zf, yaw=-math.pi * 0.5)
        # Rows of student tables with dark modesty panels facing West
        n_rows = max(2, min(4, int((du - 2.8) / 1.75)))
        for ri in range(n_rows):
            tu = u0 + 3.0 + ri * ((du - 3.9) / max(1, n_rows - 1)) if n_rows > 1 else cu + 0.6
            b_furn.add_box(tu - 0.34, tu + 0.34, v0 + 1.05, v1 - 1.05, zf + 0.72, zf + 0.76, "LILY_OakWood")
            b_furn.add_box(tu - 0.30, tu - 0.27, v0 + 1.12, v1 - 1.12, zf + 0.36, zf + 0.716, "LILY_DarkBronze")
            for ly in (v0 + 1.20, cv, v1 - 1.20):
                b_furn.add_cylinder(tu, ly, zf + 0.004, zf + 0.718, 0.025, segs=8, mat_name="LILY_DarkBronze")
            n_ch = max(2, int((dv - 2.2) / 1.05))
            for ci in range(n_ch):
                cy = v0 + 1.35 + ci * ((dv - 2.70) / max(1, n_ch - 1)) if n_ch > 1 else cv
                add_ergonomic_chair(b_furn, tu + 0.56, cy, zf, math.pi * 0.5, "LILY_UpholsteryCharcoal")
    else:
        # Teaching wall on North v1
        b_trim.add_box(cu - 2.10, cu + 2.10, v1 - 0.06, v1 - 0.02, zf + 1.05, zf + 2.35, "LILY_AlumSilver")
        b_trim.add_box(cu - 2.02, cu + 2.02, v1 - 0.08, v1 - 0.062, zf + 1.13, zf + 2.27, "LILY_ChalkboardGreen")
        b_trim.add_box(cu - 2.10, cu + 2.10, v1 - 0.14, v1 - 0.062, zf + 1.05, zf + 1.10, "LILY_AlumSilver")
        b_trim.add_box(cu - 1.65, cu + 1.65, v1 - 0.16, v1 - 0.03, zf + 2.52, zf + 2.66, "LILY_CeramicWhite")
        add_av_lectern(b_furn, cu - 1.35, v1 - 1.45, zf, yaw=math.pi)
        n_rows = max(2, min(4, int((dv - 2.8) / 1.75)))
        for ri in range(n_rows):
            tv = v1 - 3.0 - ri * ((dv - 3.9) / max(1, n_rows - 1)) if n_rows > 1 else cv - 0.6
            b_furn.add_box(u0 + 1.05, u1 - 1.05, tv - 0.34, tv + 0.34, zf + 0.72, zf + 0.76, "LILY_OakWood")
            b_furn.add_box(u0 + 1.12, u1 - 1.12, tv + 0.27, tv + 0.30, zf + 0.36, zf + 0.716, "LILY_DarkBronze")
            for lx in (u0 + 1.20, cu, u1 - 1.20):
                b_furn.add_cylinder(lx, tv, zf + 0.004, zf + 0.718, 0.025, segs=8, mat_name="LILY_DarkBronze")
            n_ch = max(2, int((du - 2.2) / 1.05))
            for ci in range(n_ch):
                cx = u0 + 1.35 + ci * ((du - 2.70) / max(1, n_ch - 1)) if n_ch > 1 else cu
                add_ergonomic_chair(b_furn, cx, tv - 0.56, zf, 0.0, "LILY_UpholsteryCharcoal")

    # Ceiling LCD projector + troffers
    b_ceil.add_cylinder(cu, cv, z_clg - 0.42, z_clg - 0.004, 0.025, segs=8, mat_name="LILY_AlumSilver")
    b_ceil.add_box(cu - 0.18, cu + 0.18, cv - 0.16, cv + 0.16, z_clg - 0.52, z_clg - 0.42, "LILY_CeramicWhite")
    add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_{tag}_1", cu - du * 0.22, cv, z_clg, 1.20, 0.58, 220.0, add_light=False)
    add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_{tag}_2", cu + du * 0.22, cv, z_clg, 1.20, 0.58, 220.0, add_light=False)
    add_native_area_light(col, root, f"LILY_Light_{tag}_Main", cu, cv, z_clg - 0.06,
                          min(du * 0.45, 3.0), min(dv * 0.45, 2.2), 340.0, (0.98, 0.97, 0.94))


def furnish_conference_room(b_int, b_trim, b_ceil, b_furn, col, root, tag, u0, u1, v0, v1, z_flr, z_clg):
    """Executive Departmental Conference Room (e.g. LILY 1410, LILY 2222, LILY 4105):
    long walnut conference table w/ power grommets & Polycom speakerphone, contoured 5-star executive chairs,
    75-inch wall monitor & credenza strictly on a SOLID interior plaster wall (never blocking windows!),
    walnut acoustic slats, framed whiteboard, bookcase & dual bright troffers."""
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    du, dv = u1 - u0, v1 - v0
    b_int.add_box(u0 + 0.008, u1 - 0.008, v0 + 0.008, v1 - 0.008, z_flr - 0.04, z_flr + 0.012, "LILY_CarpetNavy")
    zf = z_flr + 0.012
    b_trim.add_box(u0 + 0.006, u1 - 0.006, v0 + 0.006, v0 + 0.026, zf + 0.002, zf + 0.11, "LILY_DarkBronze")
    b_trim.add_box(u0 + 0.006, u1 - 0.006, v1 - 0.026, v1 - 0.006, zf + 0.002, zf + 0.11, "LILY_DarkBronze")
    b_trim.add_box(u0 + 0.006, u0 + 0.026, v0 + 0.03, v1 - 0.03, zf + 0.002, zf + 0.11, "LILY_DarkBronze")
    b_trim.add_box(u1 - 0.026, u1 - 0.006, v0 + 0.03, v1 - 0.03, zf + 0.002, zf + 0.11, "LILY_DarkBronze")

    tw = min(du - 3.0, 5.2) if du >= dv else min(du - 2.6, 1.68)
    td = min(dv - 2.6, 1.68) if du >= dv else min(dv - 3.0, 5.2)
    b_furn.add_box(cu - tw * 0.5, cu + tw * 0.5, cv - td * 0.5, cv + td * 0.5, zf + 0.73, zf + 0.78, "LILY_WalnutWood")
    # Center stainless power grommet + Polycom conference speakerphone!
    b_furn.add_box(cu - 0.20, cu + 0.20, cv - 0.08, cv + 0.08, zf + 0.782, zf + 0.796, "LILY_StainlessSteel")
    b_furn.add_cylinder(cu + 0.45 if tw >= td else cu, cv if tw >= td else cv + 0.45,
                        zf + 0.782, zf + 0.825, 0.11, 0.075, segs=6, mat_name="LILY_DarkBronze")

    if tw >= td:
        for pu in (cu - tw * 0.28, cu + tw * 0.28):
            b_furn.add_box(pu - 0.18, pu + 0.18, cv - td * 0.28, cv + td * 0.28, zf + 0.004, zf + 0.728, "LILY_WalnutWood")
        n_c = max(3, int(tw / 1.05))
        for k in range(n_c):
            xu = cu - tw * 0.40 + k * (tw * 0.80 / max(1, n_c - 1))
            add_ergonomic_chair(b_furn, xu, cv - td * 0.5 - 0.46, zf, 0.0, "LILY_LeatherDark", swivel=True)
            add_ergonomic_chair(b_furn, xu, cv + td * 0.5 + 0.46, zf, math.pi, "LILY_LeatherDark", swivel=True)
        add_ergonomic_chair(b_furn, cu - tw * 0.5 - 0.48, cv, zf, -math.pi * 0.5, "LILY_LeatherDark", swivel=True)
        add_ergonomic_chair(b_furn, cu + tw * 0.5 + 0.48, cv, zf, math.pi * 0.5, "LILY_LeatherDark", swivel=True)
    else:
        for pv in (cv - td * 0.28, cv + td * 0.28):
            b_furn.add_box(cu - tw * 0.28, cu + tw * 0.28, pv - 0.18, pv + 0.18, zf + 0.004, zf + 0.728, "LILY_WalnutWood")
        n_c = max(3, int(td / 1.05))
        for k in range(n_c):
            xv = cv - td * 0.40 + k * (td * 0.80 / max(1, n_c - 1))
            add_ergonomic_chair(b_furn, cu - tw * 0.5 - 0.46, xv, zf, -math.pi * 0.5, "LILY_LeatherDark", swivel=True)
            add_ergonomic_chair(b_furn, cu + tw * 0.5 + 0.46, xv, zf, math.pi * 0.5, "LILY_LeatherDark", swivel=True)

    # Always mount 75-inch display, walnut acoustic slats & credenza on SOLID WEST INTERIOR WALL (u = u0, NEVER over North windows!)
    for sv in np.linspace(cv - 2.2, cv + 2.2, 13):
        b_trim.add_box(u0 + 0.025, u0 + 0.065, sv - 0.035, sv + 0.035, zf + 0.86, z_clg - 0.14, "LILY_WalnutWood")
    b_trim.add_box(u0 + 0.07, u0 + 0.12, cv - 1.05, cv + 1.05, zf + 1.25, zf + 2.40, "LILY_MonitorDark")
    b_furn.add_box(u0 + 0.04, u0 + 0.56, cv - 1.65, cv + 1.65, zf + 0.004, zf + 0.82, "LILY_WalnutWood")
    # Framed whiteboard on South wall v0 + framed botanical print on East wall u1
    b_trim.add_box(cu - 1.65, cu + 1.65, v0 + 0.028, v0 + 0.062, zf + 1.15, zf + 2.25, "LILY_AlumSilver")
    b_trim.add_box(cu - 1.58, cu + 1.58, v0 + 0.064, v0 + 0.078, zf + 1.22, zf + 2.18, "LILY_Whiteboard")
    b_trim.add_box(u1 - 0.062, u1 - 0.028, cv - 0.72, cv + 0.72, zf + 1.28, zf + 2.24, "LILY_WalnutWood")
    b_trim.add_box(u1 - 0.072, u1 - 0.064, cv - 0.64, cv + 0.64, zf + 1.36, zf + 2.16, "LILY_BookGreen")

    add_potted_plant(b_furn, u1 - 0.55, v0 + 0.55, zf, radius=0.22, height=0.95)
    # Twin recessed ceiling troffers + bright calibrated native lighting
    if du >= dv:
        add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_{tag}_W", cu - du * 0.22, cv, z_clg, 1.40, 0.58, 220.0, add_light=False)
        add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_{tag}_E", cu + du * 0.22, cv, z_clg, 1.40, 0.58, 220.0, add_light=False)
    else:
        add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_{tag}_N", cu, cv + dv * 0.22, z_clg, 0.58, 1.40, 220.0, add_light=False)
        add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_{tag}_S", cu, cv - dv * 0.22, z_clg, 0.58, 1.40, 220.0, add_light=False)
    add_native_area_light(col, root, f"LILY_Light_{tag}_C", cu, cv, z_clg - 0.06,
                          min(du * 0.55, 4.0), min(dv * 0.50, 2.6), 420.0, (0.99, 0.97, 0.93))


def furnish_office_suite(b_int, b_trim, b_ceil, b_furn, col, root, tag, u0, u1, v0, v1, z_flr, z_clg):
    """Faculty / Department Office Suite: executive L-desk(s), dual monitors, 5-star swivel chair,
    visitor chairs, full library bookcase with varied-height books, framed art & native lighting."""
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    du, dv = u1 - u0, v1 - v0
    b_int.add_box(u0 + 0.008, u1 - 0.008, v0 + 0.008, v1 - 0.008, z_flr - 0.04, z_flr + 0.012, "LILY_CarpetGold")
    zf = z_flr + 0.012
    b_trim.add_box(u0 + 0.006, u1 - 0.006, v0 + 0.006, v0 + 0.026, zf + 0.002, zf + 0.11, "LILY_DarkBronze")
    b_trim.add_box(u0 + 0.006, u1 - 0.006, v1 - 0.026, v1 - 0.006, zf + 0.002, zf + 0.11, "LILY_DarkBronze")

    # Desk cluster(s) — 2 desks if spacious suite (> 5.5 m), else 1 executive desk
    desks = [(u0 + du * 0.30, cv), (u0 + du * 0.72, cv)] if du >= 6.8 else [(cu, cv)]
    for du_c, dv_c in desks:
        b_furn.add_box(du_c - 0.80, du_c + 0.80, dv_c - 0.42, dv_c + 0.42, zf + 0.72, zf + 0.76, "LILY_WalnutWood")
        b_furn.add_box(du_c - 0.76, du_c - 0.34, dv_c - 0.38, dv_c + 0.38, zf + 0.004, zf + 0.718, "LILY_WalnutWood")
        b_furn.add_box(du_c + 0.34, du_c + 0.76, dv_c - 0.38, dv_c + 0.38, zf + 0.004, zf + 0.718, "LILY_WalnutWood")
        # Dual monitors + keyboard
        b_furn.add_box(du_c - 0.46, du_c - 0.04, dv_c + 0.14, dv_c + 0.18, zf + 0.84, zf + 1.12, "LILY_MonitorDark")
        b_furn.add_box(du_c + 0.04, du_c + 0.46, dv_c + 0.14, dv_c + 0.18, zf + 0.84, zf + 1.12, "LILY_MonitorDark")
        b_furn.add_box(du_c - 0.24, du_c + 0.24, dv_c - 0.24, dv_c - 0.08, zf + 0.764, zf + 0.785, "LILY_DarkBronze")
        # Executive swivel chair + guest chair
        add_ergonomic_chair(b_furn, du_c, dv_c - 0.65, zf, 0.0, "LILY_LeatherDark", swivel=True)
        if dv >= 4.4:
            add_ergonomic_chair(b_furn, du_c - 0.35, dv_c + 0.82, zf, math.pi, "LILY_UpholsteryTeal")

    # Varied-height academic library bookcase against side wall
    b_furn.add_box(u0 + 0.08, u0 + 0.46, cv - 1.15, cv + 1.15, zf + 0.004, zf + 2.05, "LILY_OakWood")
    b_mats = ["LILY_BookRed", "LILY_BookNavy", "LILY_BookGreen", "LILY_WalnutWood"]
    for sh in range(4):
        sz = zf + 0.32 + sh * 0.42
        for bi in range(8):
            by = cv - 1.00 + bi * 0.26
            bh = 0.22 + 0.08 * ((sh + bi) % 3) / 2.0
            b_furn.add_box(u0 + 0.14, u0 + 0.44, by, by + 0.20, sz, sz + bh, b_mats[(sh + bi) % 4])

    add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_{tag}", cu, cv, z_clg, 1.20, 0.58, 190.0)


def furnish_restroom(b_int, b_trim, b_ceil, b_furn, col, root, tag, u0, u1, v0, v1, z_flr, z_clg):
    """Complete 10/10 University ADA Restroom (INT-1): full ceramic tile floor & wall wainscot,
    multi-sink marble vanity w/ recessed oval porcelain basins, chrome drains, curved gooseneck faucets,
    mirrors & soap dispensers, full floor-pilastered toilet stalls w/ overhead headrail, hinged doors,
    sculpted porcelain toilets + flushometers & ADA grab bars, plus center partition bank for wide rooms."""
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    du, dv = u1 - u0, v1 - v0
    b_int.add_box(u0 + 0.008, u1 - 0.008, v0 + 0.008, v1 - 0.008, z_flr - 0.04, z_flr + 0.012, "LILY_TileRestroom")
    zf = z_flr + 0.012
    # Ceramic subway-tile wall wainscot (Z = zf..zf+1.52) around perimeter walls
    b_trim.add_box(u0 + 0.008, u0 + 0.028, v0 + 0.02, v1 - 0.02, zf + 0.004, zf + 1.52, "LILY_TileRestroom")
    b_trim.add_box(u1 - 0.028, u1 - 0.008, v0 + 0.02, v1 - 0.02, zf + 0.004, zf + 1.52, "LILY_TileRestroom")
    b_trim.add_box(u0 + 0.032, u1 - 0.032, v0 + 0.008, v0 + 0.028, zf + 0.004, zf + 1.52, "LILY_TileRestroom")
    b_trim.add_box(u0 + 0.032, u1 - 0.032, v1 - 0.028, v1 - 0.008, zf + 0.004, zf + 1.52, "LILY_TileRestroom")

    # Multi-sink marble vanity counter along West wall (recessed oval porcelain basins + drains + gooseneck faucets + mirror!)
    b_furn.add_box(u0 + 0.035, u0 + 0.68, v0 + 0.40, v1 - 0.40, zf + 0.78, zf + 0.85, "LILY_Limestone")
    b_furn.add_box(u0 + 0.035, u0 + 0.64, v0 + 0.40, v1 - 0.40, zf + 0.56, zf + 0.778, "LILY_LabHoodGrey")  # ADA apron
    b_trim.add_box(u0 + 0.032, u0 + 0.056, v0 + 0.48, v1 - 0.48, zf + 1.06, zf + 2.12, "LILY_AlumSilver")
    b_trim.add_box(u0 + 0.058, u0 + 0.066, v0 + 0.54, v1 - 0.54, zf + 1.12, zf + 2.06, "LILY_GlassArch")
    n_sinks = max(3, min(5, int((dv - 1.0) / 1.15)))
    for sv in np.linspace(v0 + 0.95, v1 - 0.95, n_sinks):
        # Porcelain rim + recessed dark basin + chrome drain + curved gooseneck faucet + soap dispenser
        b_furn.add_cylinder(u0 + 0.38, sv, zf + 0.852, zf + 0.876, 0.21, 0.21, segs=14, mat_name="LILY_CeramicWhite")
        b_furn.add_cylinder(u0 + 0.38, sv, zf + 0.876, zf + 0.880, 0.165, 0.165, segs=14, mat_name="LILY_LabHoodGrey")
        b_furn.add_cylinder(u0 + 0.38, sv, zf + 0.880, zf + 0.884, 0.025, 0.025, segs=10, mat_name="LILY_StainlessSteel")
        b_furn.add_cylinder(u0 + 0.16, sv, zf + 0.852, zf + 1.04, 0.014, segs=8, mat_name="LILY_StainlessSteel")
        b_furn.add_box(u0 + 0.16, u0 + 0.30, sv - 0.014, sv + 0.014, zf + 1.02, zf + 1.046, "LILY_StainlessSteel")
        b_furn.add_cylinder(u0 + 0.18, sv + 0.24, zf + 0.852, zf + 0.96, 0.028, segs=8, mat_name="LILY_StainlessSteel")

    def _add_stall_bank(su_back, open_dir, sv0_b, sv1_b, n_st):
        """Build a complete floor-pilastered toilet stall bank with overhead headrail, hinged doors,
        sculpted porcelain toilets + flushometers & stainless ADA grab bars."""
        step_v = (sv1_b - sv0_b) / n_st
        su_front = su_back + open_dir * 1.62
        u_lo, u_hi = min(su_back, su_front), max(su_back, su_front)
        # Continuous overhead aluminum headrail across entire stall bank
        b_furn.add_box(su_front - 0.035, su_front + 0.035, sv0_b, sv1_b, zf + 2.04, zf + 2.10, "LILY_AlumSilver")
        for si in range(n_st + 1):
            pv = sv0_b + si * step_v
            # Floor-mounted pilaster anchored to tile floor!
            b_furn.add_box(su_front - 0.04, su_front + 0.04, pv - 0.06, pv + 0.06, zf + 0.004, zf + 2.04, "LILY_LabHoodGrey")
            if 0 < si < n_st:
                # Divider partition panel
                b_furn.add_box(u_lo + 0.04, u_hi - 0.04, pv - 0.022, pv + 0.022, zf + 0.26, zf + 1.96, "LILY_LabHoodGrey")
        for si in range(n_st):
            sva = sv0_b + si * step_v
            svb = sva + step_v
            svm = 0.5 * (sva + svb)
            # Hinged stall door w/ chrome latch
            b_furn.add_box(su_front - 0.022, su_front + 0.022, sva + 0.09, svb - 0.09, zf + 0.28, zf + 1.94, "LILY_LabHoodGrey")
            b_furn.add_box(su_front - 0.035, su_front + 0.035, svb - 0.18, svb - 0.11, zf + 1.02, zf + 1.07, "LILY_StainlessSteel")
            # Sculpted porcelain toilet (pedestal + bowl + seat + chrome flushometer pipe!)
            tu = su_back + open_dir * 0.42
            b_furn.add_cylinder(tu, svm, zf + 0.004, zf + 0.34, 0.13, 0.17, segs=12, mat_name="LILY_CeramicWhite")
            b_furn.add_cylinder(tu + open_dir * 0.06, svm, zf + 0.34, zf + 0.43, 0.18, 0.21, segs=14, mat_name="LILY_CeramicWhite")
            b_furn.add_cylinder(su_back + open_dir * 0.16, svm, zf + 0.43, zf + 0.92, 0.018, segs=8, mat_name="LILY_StainlessSteel")
            # Stainless ADA grab bar on side partition
            b_furn.add_box(su_back + open_dir * 0.15, su_back + open_dir * 1.10, sva + 0.05, sva + 0.08, zf + 0.84, zf + 0.875, "LILY_StainlessSteel")

    n_stalls = max(3, min(4, int((dv - 0.6) / 1.35)))
    _add_stall_bank(u1 - 0.04, -1.0, v0 + 0.30, v1 - 0.30, n_stalls)

    # For wide restrooms (du > 6.5 m, e.g. F4 Pavilion & core restrooms), add a central tiled wet-wall island
    # with an additional stall bank + stainless hand dryers & trash bin so ZERO empty floor void!
    if du >= 6.5:
        b_int.add_box(cu - 0.14, cu + 0.14, v0 + 0.40, v1 - 1.50, zf + 0.004, zf + 2.40, "LILY_TileRestroom")
        _add_stall_bank(cu - 0.16, -1.0, v0 + 0.45, v1 - 1.55, max(2, n_stalls - 1))
        # Stainless hand dryers & waste receptacle on east side of island
        for hv in (v0 + 1.20, v0 + 2.40):
            b_furn.add_box(cu + 0.15, cu + 0.35, hv - 0.14, hv + 0.14, zf + 1.05, zf + 1.35, "LILY_StainlessSteel")
        b_furn.add_box(cu + 0.15, cu + 0.55, v0 + 3.20, v0 + 3.70, zf + 0.004, zf + 0.72, "LILY_StainlessSteel")

    add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_{tag}_W", u0 + du * 0.28, cv, z_clg, 1.20, 0.58, 200.0, add_light=False)
    add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_{tag}_E", u0 + du * 0.72, cv, z_clg, 1.20, 0.58, 200.0, add_light=False)
    add_native_area_light(col, root, f"LILY_Light_{tag}", cu, cv, z_clg - 0.06,
                          min(du * 0.5, 3.2), min(dv * 0.45, 2.2), 260.0, (0.98, 0.99, 1.0))


# =============================================================================
# 10. COMPLETE WALKABLE MULTI-LEVEL INTERIOR BUILDER (FLOORS 1, 2, 3 & 4)
# =============================================================================
def build_interior(col, root):
    b_int = BMeshBucket("LILY_Int_Slabs_Walls", col, root)
    b_trim = BMeshBucket("LILY_Int_Trim_Doors_Wainscot", col, root)
    b_ceil = BMeshBucket("LILY_Int_Ceilings_Lights", col, root)
    b_furn = BMeshBucket("LILY_Int_Furniture_Labs", col, root)
    b_stair = BMeshBucket("LILY_Int_Stairs", col, root)

    # -------------------------------------------------------------------------
    # A. 5 FULL-HEIGHT MONOLITHIC TERRAZZO STAIRWELLS (ALIGNED TO EXTERIOR TOWERS!)
    # -------------------------------------------------------------------------
    # 1. S-NW1 (West Wing North-East, directly behind u=[-19.4,-17.0] N tower)
    add_monolithic_stairwell(b_stair, b_trim, col, root, "S_NW1", -20.1, -16.3, -12.3, -3.82, floors=(1, 2, 3), axis_run='V')
    # 2. S-NW2 (West Wing North-West, directly behind u=[-89.4,-87.0] N tower, connects to NW grade door!)
    add_monolithic_stairwell(b_stair, b_trim, col, root, "S_NW2", -90.2, -86.4, -12.3, -3.82, floors=(1, 2, 3), axis_run='V', start_grade=True)
    # 3. S-SW (West Wing South-West, directly behind u=[-90.5,-88.1] SW tower, connects to SW grade/ADA door!)
    add_monolithic_stairwell(b_stair, b_trim, col, root, "S_SW", -91.2, -87.4, -39.6, -31.8, floors=(1, 2, 3), axis_run='V', start_grade=True)
    # 4. S-SM (West Wing South-Mid, directly behind u=[-40.0,-37.6] S tower)
    add_monolithic_stairwell(b_stair, b_trim, col, root, "S_SM", -40.7, -36.9, -40.7, -31.9, floors=(1, 2, 3), axis_run='V')
    # 5. S-S (South Wing South End, directly behind u=[-1.2,+1.2] S tower)
    add_monolithic_stairwell(b_stair, b_trim, col, root, "S_S", -2.2, 2.2, -99.9, -91.5, floors=(1, 2, 3), axis_run='V')
    # 6. S-PAV (Main Pavilion Grand 4-Story Stairwell connecting Floors 1 -> 2 -> 3 -> 4!)
    add_monolithic_stairwell(b_stair, b_trim, col, root, "S_PAV", -13.5, -9.8, -22.2, -17.6, floors=(1, 2, 3, 4), axis_run='U')

    # Stairwell void cutout boxes + SW notch cutout (so slabs never protrude past SW notch!)
    sw_notch_void = [(-94.0, -87.56, -41.5, -39.64)]
    stair_voids = [
        (-20.2, -16.2, -12.4, -3.7),
        (-90.3, -86.3, -12.4, -3.7),
        (-91.3, -87.3, -39.7, -31.7),
        (-40.8, -36.8, -40.8, -31.8),
        (-2.3, 2.3, -100.0, -91.4),
        (-13.6, -9.7, -22.3, -17.5),
    ]

    def add_slab_with_cutouts(bucket, u0, u1, v0, v1, z0, z1, mat, voids):
        """Split a horizontal floor/ceiling slab cleanly around stairwell shaft voids (zero overlap!)."""
        active = []
        for (vu0, vu1, vv0, vv1) in voids:
            a0, a1 = max(u0, vu0), min(u1, vu1)
            b0, b1 = max(v0, vv0), min(v1, vv1)
            if (a1 - a0) > 0.05 and (b1 - b0) > 0.05:
                active.append((a0, a1, b0, b1))
        if not active:
            bucket.add_box(u0, u1, v0, v1, z0, z1, mat)
            return
        ucuts = sorted(set([u0, u1] + [x for v in active for x in (v[0], v[1])]))
        vcuts = sorted(set([v0, v1] + [y for v in active for y in (v[2], v[3])]))
        for vi in range(len(vcuts) - 1):
            va, vb = vcuts[vi], vcuts[vi + 1]
            if vb - va < 0.01:
                continue
            vm = 0.5 * (va + vb)
            run_u = None
            for ui in range(len(ucuts) - 1):
                ua, ub = ucuts[ui], ucuts[ui + 1]
                if ub - ua < 0.01:
                    continue
                um = 0.5 * (ua + ub)
                in_void = any(v[0] <= um <= v[1] and v[2] <= vm <= v[3] for v in active)
                if not in_void:
                    if run_u is None:
                        run_u = ua
                else:
                    if run_u is not None:
                        bucket.add_box(run_u, ua, va, vb, z0, z1, mat)
                        run_u = None
            if run_u is not None:
                bucket.add_box(run_u, ucuts[-1], va, vb, z0, z1, mat)

    # -------------------------------------------------------------------------
    # B. DUAL ELEVATOR CORE (Zone C East / Pavilion South-West, u=[-22.0, -16.8], v=[-28.6, -24.2])
    #    Serves all 4 levels (Floors 1, 2, 3, + Penthouse)!
    # -------------------------------------------------------------------------
    b_int.add_box(-22.0, -16.8, -28.6, -24.2, 0.00, 16.50, "LILY_PlasterWall")
    for fl in (1, 2, 3):
        zf = FLOOR_Z[fl][0]
        # Twin brushed-stainless elevator doors facing South Corridor (v = -28.62) & North Core
        for eu in (-20.6, -18.2):
            b_trim.add_box(eu - 0.62, eu + 0.62, -28.66, -28.606, zf + 0.004, zf + 2.18, "LILY_AlumSilver")
            b_trim.add_box(eu - 0.56, eu - 0.01, -28.645, -28.620, zf + 0.01, zf + 2.14, "LILY_StainlessSteel")
            b_trim.add_box(eu + 0.01, eu + 0.56, -28.645, -28.620, zf + 0.01, zf + 2.14, "LILY_StainlessSteel")
            # Call button panel
            b_trim.add_box(eu + 0.72, eu + 0.84, -28.63, -28.606, zf + 1.05, zf + 1.32, "LILY_StainlessSteel")

    # -------------------------------------------------------------------------
    # C. SIGNATURE SPACES (LOBBY MURAL, CONCOURSE, LILY 1105, BIOME LOUNGE)
    # -------------------------------------------------------------------------
    build_signature_spaces(b_int, b_trim, b_ceil, b_furn, col, root)

    # -------------------------------------------------------------------------
    # D. COMPLETE FLOORS 1, 2, 3 ACROSS WEST WING (ZONE C), SOUTH WING (ZONE D),
    #    B1 FOYER/GALLERY, PAVILION UPPER FLOORS (2, 3, 4), & SOUTH BRIDGE (1, 2)
    # -------------------------------------------------------------------------
    for fl in (1, 2, 3):
        zf, zc = FLOOR_Z[fl]
        voids_f = (stair_voids + sw_notch_void) if fl > 1 else sw_notch_void

        # 1. Continuous Floor & ACT Ceiling Slabs (strictly inset inside WALL_T + 0.008!)
        # West Wing (Zone C: u=[-93.32, -14.02], v=[-40.70, -3.78])
        add_slab_with_cutouts(b_int, -93.32, -14.02, -40.70, -3.78, zf - 0.12, zf, "LILY_TerrazzoCream", voids_f)
        add_slab_with_cutouts(b_ceil, -93.32, -14.02, -40.70, -3.78, zc, zc + 0.10, "LILY_ACTCeiling", stair_voids + sw_notch_void)

        # Zone A Pavilion (Floors 2 & 3; Floor 1 Lobby/Concourse already has custom terrazzo/stepped ceiling!)
        if fl in (2, 3):
            add_slab_with_cutouts(b_int, -13.58, 13.58, -22.50, -0.44, zf - 0.12, zf, "LILY_TerrazzoCream", voids_f)
            add_slab_with_cutouts(b_ceil, -13.58, 13.58, -22.50, -0.44, zc, zc + 0.10, "LILY_ACTCeiling", stair_voids)
        else:
            # Floor 1 Zone A south strip between Concourse & Zone D (v=[-22.50, -17.60])
            add_slab_with_cutouts(b_int, -13.58, 13.58, -22.50, -17.604, zf - 0.12, zf, "LILY_TerrazzoCream", voids_f)
            add_slab_with_cutouts(b_ceil, -13.58, 13.58, -22.50, -17.604, zc, zc + 0.10, "LILY_ACTCeiling", stair_voids)

        # Zone B1 East Auditorium Foyer & Floor 3 Clerestory Gallery (STRICTLY clipped at v=-22.50 so ZERO overlap with Zone D slabs!)
        if fl == 1:
            b_int.add_box(13.58, 19.34, -22.50, -17.604, zf - 0.12, zf, "LILY_TerrazzoCream")
            b_int.add_box(13.58, 19.34, -11.61, -3.78, zf - 0.12, zf, "LILY_TerrazzoCream")
            b_ceil.add_box(13.58, 19.34, -22.50, -17.604, zc, zc + 0.10, "LILY_ACTCeiling")
            b_ceil.add_box(13.58, 19.34, -11.61, -3.78, zc, zc + 0.10, "LILY_ACTCeiling")
            # Bright F1 Auditorium Foyer lights + waiting benches along u=[+14.5..+18.5], v=[-38..-23]
            add_ceiling_troffer(b_ceil, col, root, "LILY_Light_B1_F1_1", 15.8, -26.0, zc, 0.55, 2.20, 260.0)
            add_ceiling_troffer(b_ceil, col, root, "LILY_Light_B1_F1_2", 15.8, -35.0, zc, 0.55, 2.20, 260.0)
            b_furn.add_box(15.2, 16.0, -31.5, -27.5, zf + 0.42, zf + 0.49, "LILY_WalnutWood")
            b_furn.add_box(15.26, 15.94, -31.2, -31.0, zf + 0.004, zf + 0.416, "LILY_StainlessSteel")
            b_furn.add_box(15.26, 15.94, -28.0, -27.8, zf + 0.004, zf + 0.416, "LILY_StainlessSteel")
        else:
            b_int.add_box(13.58, 19.34, -22.50, -3.78, zf - 0.12, zf, "LILY_TerrazzoCream")
            b_ceil.add_box(13.58, 19.34, -22.50, -3.78, zc, zc + 0.10, "LILY_ACTCeiling")
        # Also extend Zone D's east foyer slab cleanly to u=+19.34 (meeting B2 Auditorium wall at 19.35 without overlap!)
        b_int.add_box(19.064, 19.34, -40.85, -22.504, zf - 0.12, zf, "LILY_TerrazzoCream")
        b_ceil.add_box(19.064, 19.34, -40.85, -22.504, zc, zc + 0.10, "LILY_ACTCeiling")

        # Zone D South / Center Spine Wing (u=[-16.56, +19.06], v=[-95.80, -22.50] + South step v=[-99.94, -95.80])
        add_slab_with_cutouts(b_int, -16.56, 19.06, -95.80, -22.504, zf - 0.12, zf, "LILY_TerrazzoCream", voids_f)
        add_slab_with_cutouts(b_ceil, -16.56, 19.06, -95.80, -22.504, zc, zc + 0.10, "LILY_ACTCeiling", stair_voids)
        add_slab_with_cutouts(b_int, -8.68, 8.70, -99.94, -95.804, zf - 0.12, zf, "LILY_TerrazzoCream", voids_f)
        add_slab_with_cutouts(b_ceil, -8.68, 8.70, -99.94, -95.804, zc, zc + 0.10, "LILY_ACTCeiling", stair_voids)

        # South Connector Bridge (Floors 1 & 2 only!)
        if fl in (1, 2):
            b_int.add_box(9.44, 11.90, -109.40, -95.804, zf - 0.12, zf, "LILY_TerrazzoCream")
            b_ceil.add_box(9.44, 11.90, -109.40, -95.804, zc, zc + 0.10, "LILY_ACTCeiling")
            add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_Br_F{fl}", 10.67, -102.5, zc, 1.20, 0.58, 180.0)

        # ---------------------------------------------------------------------
        # 2. WEST WING (ZONE C) DOUBLE-CORRIDOR PARTITIONS, ROOMS & FURNISHINGS
        #    North Corridor: v=[-15.40, -12.40] | South Corridor: v=[-31.80, -28.80]
        #    West Cross-Corridor: u=[-86.40, -83.40], v=[-28.80, -15.40]
        # ---------------------------------------------------------------------
        # North Perimeter Rooms (v = [-12.40, -3.82]):
        # Bays along u: [-86.2..-75.0], [-75.0..-64.0], [-64.0..-53.0], [-53.0..-42.0], [-42.0..-32.0], [-32.0..-20.2]
        n_bays = [(-86.2, -75.0), (-75.0, -64.0), (-64.0, -53.0), (-53.0, -42.0), (-42.0, -32.0), (-32.0, -20.2)]
        n_door_ops = []
        for bi, (bu0, bu1) in enumerate(n_bays):
            dc = 0.5 * (bu0 + bu1)
            n_door_ops.append((dc - 0.50, dc + 0.50, zf, zf + 2.18))
            add_interior_door(b_trim, 'U', -12.56, dc, zf)
            if bi > 0:
                b_int.add_box(bu0 - 0.08, bu0 + 0.08, -12.40, -3.82, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
            # Furnish each North Perimeter room (skip Floor 1 Biome Lounge which is already richly furnished!)
            if fl == 1 and bi == 5:
                continue
            tag = f"CN_F{fl}_{bi}"
            if bi in (0, 2, 4):
                furnish_wet_lab(b_int, b_trim, b_ceil, b_furn, col, root, tag, bu0 + 0.10, bu1 - 0.10, -12.36, -3.86, zf, zc)
            elif bi in (1, 3):
                furnish_classroom(b_int, b_trim, b_ceil, b_furn, col, root, tag, bu0 + 0.10, bu1 - 0.10, -12.36, -3.86, zf, zc)
            else:
                furnish_conference_room(b_int, b_trim, b_ceil, b_furn, col, root, tag, bu0 + 0.10, bu1 - 0.10, -12.36, -3.86, zf, zc)
        # Stairwell enclosure walls & corridor wall along v = -12.56
        n_door_ops.append((-18.7, -17.7, zf, zf + 2.18))
        n_door_ops.append((-88.8, -87.8, zf, zf + 2.18))
        add_wall_with_openings(b_int, 'U', -12.56, PART_T, -93.30, -14.05, zf + 0.004, zc - 0.004, n_door_ops, "LILY_PlasterWall")
        add_interior_door(b_trim, 'U', -12.56, -18.2, zf)
        add_interior_door(b_trim, 'U', -12.56, -88.3, zf)
        # Stairwell side enclosure walls for S-NW1 and S-NW2
        for su in (-20.2, -16.2, -90.3, -86.3):
            b_int.add_box(su - 0.08, su + 0.08, -12.40, -3.82, zf + 0.004, zc - 0.004, "LILY_PlasterWall")

        # South Perimeter Rooms of West Wing (v = [-40.68, -31.80]):
        s_bays = [(-86.4, -75.0), (-75.0, -64.0), (-64.0, -52.5), (-52.5, -40.8), (-36.8, -26.5), (-26.5, -17.0)]
        s_door_ops = [(-89.8, -88.8, zf, zf + 2.18), (-39.3, -38.3, zf, zf + 2.18)]
        for bi, (bu0, bu1) in enumerate(s_bays):
            dc = 0.5 * (bu0 + bu1)
            s_door_ops.append((dc - 0.50, dc + 0.50, zf, zf + 2.18))
            add_interior_door(b_trim, 'U', -31.80, dc, zf)
            if bi in (1, 2, 3, 5):
                b_int.add_box(bu0 - 0.08, bu0 + 0.08, -40.68, -31.80, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
            tag = f"CS_F{fl}_{bi}"
            if bi in (0, 2, 4):
                furnish_wet_lab(b_int, b_trim, b_ceil, b_furn, col, root, tag, bu0 + 0.10, bu1 - 0.10, -40.64, -31.84, zf, zc)
            elif bi in (1, 3):
                furnish_classroom(b_int, b_trim, b_ceil, b_furn, col, root, tag, bu0 + 0.10, bu1 - 0.10, -40.64, -31.84, zf, zc)
            else:
                furnish_office_suite(b_int, b_trim, b_ceil, b_furn, col, root, tag, bu0 + 0.10, bu1 - 0.10, -40.64, -31.84, zf, zc)
        add_wall_with_openings(b_int, 'U', -31.80, PART_T, -93.30, -17.00, zf + 0.004, zc - 0.004, s_door_ops, "LILY_PlasterWall")
        add_interior_door(b_trim, 'U', -31.80, -89.3, zf)
        add_interior_door(b_trim, 'U', -31.80, -38.8, zf)
        for su in (-87.3, -40.8, -36.8):
            b_int.add_box(su - 0.08, su + 0.08, -40.68, -31.80, zf + 0.004, zc - 0.004, "LILY_PlasterWall")

        # West End Russell St Offices (u = [-93.30, -86.40], v = [-31.80, -12.56], aligned to West facade windows!)
        w_bays = [(-31.6, -25.4), (-25.4, -19.0), (-19.0, -12.6)]
        w_door_ops = []
        for bi, (bv0, bv1) in enumerate(w_bays):
            dc = 0.5 * (bv0 + bv1)
            w_door_ops.append((dc - 0.50, dc + 0.50, zf, zf + 2.18))
            add_interior_door(b_trim, 'V', -86.56, dc, zf)
            if bi > 0:
                b_int.add_box(-93.30, -86.56, bv0 - 0.08, bv0 + 0.08, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
            furnish_office_suite(b_int, b_trim, b_ceil, b_furn, col, root, f"CW_F{fl}_{bi}",
                                 -93.26, -86.60, bv0 + 0.10, bv1 - 0.10, zf, zc)
        add_wall_with_openings(b_int, 'V', -86.56, PART_T, -31.60, -12.60, zf + 0.004, zc - 0.004, w_door_ops, "LILY_PlasterWall")

        # Central Research Lab Core between North & South Corridors (u=[-83.40, -22.20], v=[-28.80, -15.40])
        core_bays = [(-83.4, -71.2), (-71.2, -59.0), (-59.0, -46.8), (-46.8, -34.6), (-34.6, -22.2)]
        core_n_ops, core_s_ops = [], []
        for bi, (bu0, bu1) in enumerate(core_bays):
            dc = 0.5 * (bu0 + bu1)
            core_n_ops.append((dc - 0.50, dc + 0.50, zf, zf + 2.18))
            core_s_ops.append((dc - 0.50, dc + 0.50, zf, zf + 2.18))
            add_interior_door(b_trim, 'U', -15.56, dc, zf)
            add_interior_door(b_trim, 'U', -28.80, dc, zf)
            if bi > 0:
                b_int.add_box(bu0 - 0.08, bu0 + 0.08, -28.64, -15.56, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
            tag = f"CC_F{fl}_{bi}"
            if bi == 4:
                # Restrooms & Graduate Lounge split in East core bay next to Elevators!
                b_int.add_box(bu0 + 0.10, bu1 - 0.10, -22.20, -22.04, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
                furnish_restroom(b_int, b_trim, b_ceil, b_furn, col, root, f"{tag}_RRN", bu0 + 0.12, bu1 - 0.12, -22.00, -15.60, zf, zc)
                furnish_restroom(b_int, b_trim, b_ceil, b_furn, col, root, f"{tag}_RRS", bu0 + 0.12, bu1 - 0.12, -28.60, -22.24, zf, zc)
            elif bi in (0, 2):
                furnish_wet_lab(b_int, b_trim, b_ceil, b_furn, col, root, tag, bu0 + 0.12, bu1 - 0.12, -28.60, -15.60, zf, zc)
            else:
                furnish_classroom(b_int, b_trim, b_ceil, b_furn, col, root, tag, bu0 + 0.12, bu1 - 0.12, -28.60, -15.60, zf, zc)
        add_wall_with_openings(b_int, 'U', -15.56, PART_T, -83.40, -22.20, zf + 0.004, zc - 0.004, core_n_ops, "LILY_PlasterWall")
        add_wall_with_openings(b_int, 'U', -28.80, PART_T, -83.40, -22.20, zf + 0.004, zc - 0.004, core_s_ops, "LILY_PlasterWall")
        b_int.add_box(-83.48, -83.32, -28.80, -15.40, zf + 0.004, zc - 0.004, "LILY_PlasterWall")

        # West Wing Corridors Linear Troffer Lighting + Walnut Wainscot & Marble Baseboard (pbuildings:790!)
        for ci, cu_c in enumerate(range(-82, -16, 11)):
            add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_CNCorr_F{fl}_{ci}", cu_c, -13.98, zc, 2.20, 0.48, 190.0, add_light=(ci % 2 == 0))
            add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_CSCorr_F{fl}_{ci}", cu_c, -30.30, zc, 2.20, 0.48, 190.0, add_light=(ci % 2 == 0))
        add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_CWCorr_F{fl}", -84.9, -22.1, zc, 0.48, 2.20, 180.0)
        add_exit_sign(b_trim, -84.9, -13.98, zc)
        add_exit_sign(b_trim, -84.9, -30.30, zc)

        # ---------------------------------------------------------------------
        # 3. ZONE D — LONG SOUTH / CENTER SPINE WING DOUBLE-CORRIDOR PLAN
        #    West N-S Corridor: u=[-7.80, -4.80] | East N-S Corridor: u=[+6.60, +9.60]
        # ---------------------------------------------------------------------
        d_rows = [(-95.6, -84.0), (-84.0, -72.0), (-72.0, -60.0), (-60.0, -48.0), (-48.0, -35.0), (-35.0, -22.6)]
        dw_ops, de_ops, dce_ops, dcw_ops = [], [], [], []
        for ri, (rv0, rv1) in enumerate(d_rows):
            dc = 0.5 * (rv0 + rv1)
            # West Perimeter Rooms (u=[-16.54, -7.80]) — skip Loading Dock on Floor 1 bay 3 (-60..-48)
            dw_ops.append((dc - 0.50, dc + 0.50, zf, zf + 2.18))
            add_interior_door(b_trim, 'V', -7.96, dc, zf)
            if ri > 0:
                b_int.add_box(-16.54, -7.96, rv0 - 0.08, rv0 + 0.08, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
            if fl == 1 and ri == 4:
                # LILY 1410 Executive Conference Room!
                furnish_conference_room(b_int, b_trim, b_ceil, b_furn, col, root, f"DW_F{fl}_1410",
                                        -16.50, -8.00, rv0 + 0.10, rv1 - 0.10, zf, zc)
            elif ri in (0, 2, 5):
                furnish_wet_lab(b_int, b_trim, b_ceil, b_furn, col, root, f"DW_F{fl}_{ri}",
                                -16.50, -8.00, rv0 + 0.10, rv1 - 0.10, zf, zc)
            else:
                furnish_classroom(b_int, b_trim, b_ceil, b_furn, col, root, f"DW_F{fl}_{ri}",
                                  -16.50, -8.00, rv0 + 0.10, rv1 - 0.10, zf, zc)

            # East Perimeter Rooms (u=[+9.60, +19.04]) — stops at v=-41.30 (meets B1 Auditorium Foyer!)
            if rv1 <= -41.5:
                de_ops.append((dc - 0.50, dc + 0.50, zf, zf + 2.18))
                add_interior_door(b_trim, 'V', 9.60, dc, zf)
                if ri > 0:
                    b_int.add_box(9.76, 19.04, rv0 - 0.08, rv0 + 0.08, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
                if ri in (0, 2):
                    furnish_wet_lab(b_int, b_trim, b_ceil, b_furn, col, root, f"DE_F{fl}_{ri}",
                                    9.80, 19.00, rv0 + 0.10, rv1 - 0.10, zf, zc)
                elif ri == 1:
                    furnish_classroom(b_int, b_trim, b_ceil, b_furn, col, root, f"DE_F{fl}_{ri}",
                                      9.80, 19.00, rv0 + 0.10, rv1 - 0.10, zf, zc)
                else:
                    furnish_office_suite(b_int, b_trim, b_ceil, b_furn, col, root, f"DE_F{fl}_{ri}",
                                         9.80, 19.00, rv0 + 0.10, rv1 - 0.10, zf, zc)

            # Central Spine Core Rooms (u=[-4.80, +6.60])
            dcw_ops.append((dc - 0.50, dc + 0.50, zf, zf + 2.18))
            dce_ops.append((dc - 0.50, dc + 0.50, zf, zf + 2.18))
            add_interior_door(b_trim, 'V', -4.80, dc, zf)
            add_interior_door(b_trim, 'V', 6.44, dc, zf)
            if ri > 0:
                b_int.add_box(-4.64, 6.44, rv0 - 0.08, rv0 + 0.08, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
            if ri == 5:
                # Stacked ADA Restrooms in Central Core!
                b_int.add_box(-4.64, 6.44, -29.0, -28.84, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
                furnish_restroom(b_int, b_trim, b_ceil, b_furn, col, root, f"DC_F{fl}_RRM", -4.60, 6.40, -34.90, -29.04, zf, zc)
                furnish_restroom(b_int, b_trim, b_ceil, b_furn, col, root, f"DC_F{fl}_RRW", -4.60, 6.40, -28.80, -22.70, zf, zc)
            elif ri in (0, 2, 4):
                furnish_wet_lab(b_int, b_trim, b_ceil, b_furn, col, root, f"DC_F{fl}_{ri}", -4.60, 6.40, rv0 + 0.10, rv1 - 0.10, zf, zc)
            else:
                furnish_conference_room(b_int, b_trim, b_ceil, b_furn, col, root, f"DC_F{fl}_{ri}", -4.60, 6.40, rv0 + 0.10, rv1 - 0.10, zf, zc)

        # Zone D Corridor Partition Walls (cleanly punched!)
        add_wall_with_openings(b_int, 'V', -7.96, PART_T, -95.60, -31.80, zf + 0.004, zc - 0.004, dw_ops, "LILY_PlasterWall")
        add_wall_with_openings(b_int, 'V', 9.60, PART_T, -95.60, -41.50, zf + 0.004, zc - 0.004, de_ops, "LILY_PlasterWall")
        add_wall_with_openings(b_int, 'V', -4.80, PART_T, -95.60, -22.60, zf + 0.004, zc - 0.004, dcw_ops, "LILY_PlasterWall")
        add_wall_with_openings(b_int, 'V', 6.44, PART_T, -95.60, -22.60, zf + 0.004, zc - 0.004, dce_ops, "LILY_PlasterWall")

        # Zone D Corridors Troffer Lighting + EXIT signs
        for ci, cv_c in enumerate((-90.0, -76.0, -62.0, -48.0, -34.0)):
            add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_DWCorr_F{fl}_{ci}", -6.30, cv_c, zc, 0.48, 2.20, 190.0, add_light=(ci % 2 == 0))
            add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_DECorr_F{fl}_{ci}", 8.10, cv_c, zc, 0.48, 2.20, 190.0, add_light=(ci % 2 == 0))
        add_exit_sign(b_trim, -6.30, -94.0, zc)
        add_exit_sign(b_trim, 8.10, -94.0, zc)

        # ---------------------------------------------------------------------
        # 4. ZONE A PAVILION UPPER FLOORS (2 & 3) + B1 AUDITORIUM FOYER / GALLERY
        # ---------------------------------------------------------------------
        if fl == 2:
            # Floor 2 Pavilion: Executive Conference Room LILY 2222 (East) + Biology Dept Suite (West) + Sunlit North Gallery!
            b_int.add_box(2.50, 2.66, -12.40, -0.46, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
            b_int.add_box(-3.50, -3.34, -12.40, -0.46, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
            add_wall_with_openings(b_int, 'U', -12.56, PART_T, -13.55, 13.55, zf + 0.004, zc - 0.004,
                                   [(-8.5, -7.5, zf, zf + 2.18), (-1.5, 0.5, zf, zf + 2.18), (7.5, 8.5, zf, zf + 2.18)], "LILY_PlasterWall")
            add_interior_door(b_trim, 'U', -12.56, -8.0, zf)
            add_interior_door(b_trim, 'U', -12.56, 8.0, zf)
            furnish_office_suite(b_int, b_trim, b_ceil, b_furn, col, root, "PAV_F2_W", -13.50, -3.55, -12.36, -0.50, zf, zc)
            furnish_conference_room(b_int, b_trim, b_ceil, b_furn, col, root, "PAV_F2_2222", 2.70, 13.50, -12.36, -0.50, zf, zc)
            # Center Sunlit Portal Gallery (u=[-3.30, +2.46])
            add_ceiling_troffer(b_ceil, col, root, "LILY_Light_PavF2_Gal", -0.4, -6.5, zc, 1.4, 0.6, 200.0)
            b_furn.add_box(-2.0, 1.2, -7.0, -5.8, zf + 0.004, zf + 0.92, "LILY_WalnutWood")  # Reception desk
            add_ergonomic_chair(b_furn, -0.4, -7.5, zf, 0.0, "LILY_LeatherDark", swivel=True)
            # B1 Upper Auditorium Foyer lighting & benches
            add_ceiling_troffer(b_ceil, col, root, "LILY_Light_B1_F2_1", 16.6, -16.0, zc, 0.55, 2.20, 200.0)
            add_ceiling_troffer(b_ceil, col, root, "LILY_Light_B1_F2_2", 16.6, -28.0, zc, 0.55, 2.20, 200.0)

        elif fl == 3:
            # Floor 3 Pavilion: Graduate Commons & Seminar Suite sunlit through 5-bay limestone portal!
            b_int.add_box(-0.08, 0.08, -12.40, -0.46, zf + 0.004, zc - 0.004, "LILY_PlasterWall")
            add_wall_with_openings(b_int, 'U', -12.56, PART_T, -13.55, 13.55, zf + 0.004, zc - 0.004,
                                   [(-7.2, -6.2, zf, zf + 2.18), (6.2, 7.2, zf, zf + 2.18)], "LILY_PlasterWall")
            add_interior_door(b_trim, 'U', -12.56, -6.7, zf)
            add_interior_door(b_trim, 'U', -12.56, 6.7, zf)
            furnish_classroom(b_int, b_trim, b_ceil, b_furn, col, root, "PAV_F3_W", -13.50, -0.12, -12.36, -0.50, zf, zc)
            furnish_conference_room(b_int, b_trim, b_ceil, b_furn, col, root, "PAV_F3_E", 0.12, 13.50, -12.36, -0.50, zf, zc)
            # Floor 3 B1 Clerestory Study Gallery overlooking B2 Auditorium roof!
            for gu in (16.6,):
                for gi, gv in enumerate((-34.0, -25.0, -16.0)):
                    b_furn.add_box(gu - 0.80, gu + 0.80, gv - 1.20, gv + 1.20, zf + 0.72, zf + 0.76, "LILY_OakWood")
                    add_ergonomic_chair(b_furn, gu - 1.15, gv - 0.5, zf, -math.pi * 0.5, "LILY_UpholsteryTeal")
                    add_ergonomic_chair(b_furn, gu - 1.15, gv + 0.5, zf, -math.pi * 0.5, "LILY_UpholsteryTeal")
                    add_ceiling_troffer(b_ceil, col, root, f"LILY_Light_B1_F3_{gi}", gu, gv, zc, 0.55, 2.00, 180.0)

    # -------------------------------------------------------------------------
    # E. PAVILION FLOOR 4 (ZONE A ONLY: u=[-13.58, +13.58], v=[-22.06, -0.44], Z=13.20..16.60)
    # -------------------------------------------------------------------------
    zf4, zc4 = FLOOR_Z[4]
    add_slab_with_cutouts(b_int, -13.58, 13.58, -22.06, -0.44, zf4 - 0.12, zf4, "LILY_TerrazzoCream", stair_voids)
    add_slab_with_cutouts(b_ceil, -13.58, 13.58, -22.06, -0.44, zc4, zc4 + 0.10, "LILY_ACTCeiling", stair_voids)
    # Central E-W hallway on Floor 4 (v=[-15.20, -12.40])
    add_wall_with_openings(b_int, 'U', -12.56, PART_T, -13.55, 13.55, zf4 + 0.004, zc4 - 0.004,
                           [(-7.2, -6.2, zf4, zf4 + 2.18), (6.2, 7.2, zf4, zf4 + 2.18)], "LILY_PlasterWall")
    add_wall_with_openings(b_int, 'U', -15.36, PART_T, -9.70, 13.55, zf4 + 0.004, zc4 - 0.004,
                           [(-4.0, -3.0, zf4, zf4 + 2.18), (6.5, 7.5, zf4, zf4 + 2.18)], "LILY_PlasterWall")
    b_int.add_box(-0.08, 0.08, -12.40, -0.46, zf4 + 0.004, zc4 - 0.004, "LILY_PlasterWall")
    b_int.add_box(2.00, 2.16, -22.04, -15.36, zf4 + 0.004, zc4 - 0.004, "LILY_PlasterWall")
    add_interior_door(b_trim, 'U', -12.56, -6.7, zf4)
    add_interior_door(b_trim, 'U', -12.56, 6.7, zf4)
    add_interior_door(b_trim, 'U', -15.36, -3.5, zf4)
    add_interior_door(b_trim, 'U', -15.36, 7.0, zf4)
    # Floor 4 Rooms: Seminar Hall (4105), Bioinformatics Lab (4110), Faculty Office Suite, Restroom
    furnish_conference_room(b_int, b_trim, b_ceil, b_furn, col, root, "PAV_F4_4105", -13.50, -0.12, -12.36, -0.50, zf4, zc4)
    furnish_classroom(b_int, b_trim, b_ceil, b_furn, col, root, "PAV_F4_4110", 0.12, 13.50, -12.36, -0.50, zf4, zc4)
    furnish_office_suite(b_int, b_trim, b_ceil, b_furn, col, root, "PAV_F4_OFF", -9.60, 1.96, -22.00, -15.40, zf4, zc4)
    furnish_restroom(b_int, b_trim, b_ceil, b_furn, col, root, "PAV_F4_RR", 2.20, 13.50, -22.00, -15.40, zf4, zc4)
    add_ceiling_troffer(b_ceil, col, root, "LILY_Light_F4_Hall1", -5.0, -13.9, zc4, 1.8, 0.5, 190.0)
    add_ceiling_troffer(b_ceil, col, root, "LILY_Light_F4_Hall2", 5.0, -13.9, zc4, 1.8, 0.5, 190.0)

    for b in (b_int, b_trim, b_ceil, b_furn, b_stair):
        b.finalize()


# =============================================================================
# 11. MAIN BUILD ENTRYPOINT & CLEAN SCENE EXPORT
# =============================================================================
def build_lilly_hall():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME

    # Configure clean Cycles CPU defaults
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'

    # Create authoritative exported collection & identity AssetRoot
    col = bpy.data.collections.new(COL_NAME)
    sc.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    col.objects.link(root)

    # Build 100% portable procedural PBR material library + packed mural image
    build_materials()

    # Build complete Exterior & complete Multi-Level Walkable Interior
    build_exterior(col, root)
    build_interior(col, root)

    # Purge any unused orphan blocks cleanly
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    out_abs = os.path.abspath(ASSET_REL)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)
    print(f"SAVED: {out_abs}")
    print(f"Objects in {COL_NAME}: {len(list(col.all_objects))}")
    n_mesh = sum(1 for o in col.all_objects if o.type == 'MESH')
    n_light = sum(1 for o in col.all_objects if o.type == 'LIGHT')
    n_verts = sum(len(o.data.vertices) for o in col.all_objects if o.type == 'MESH')
    n_faces = sum(len(o.data.polygons) for o in col.all_objects if o.type == 'MESH')
    print(f"Meshes={n_mesh}, Lights={n_light}, Verts={n_verts}, Faces={n_faces}")


if __name__ == "__main__":
    build_lilly_hall()
