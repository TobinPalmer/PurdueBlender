"""Second-pass full exterior + walkable interior builder for Marriott Hall (MRRT).

Building ID : massing_marriot_hall_7cd3eb5 (Purdue GIS FID 862, Rank 41)
Asset Path  : modular/buildings/massing_marriot_hall_7cd3eb5.blend
Collection  : Asset_massing_marriot_hall_7cd3eb5
Scene       : Building_massing_marriot_hall_7cd3eb5
Coordinates : Campus world space (meters, X=east, Y=north, Z=up; identity placement)

Run:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python modular/buildings/build_massing_marriot_hall_7cd3eb5_second_pass.py < /dev/null
"""

import bpy
import bmesh
import math
import os
import json
from mathutils import Vector

ASSET_ID = "massing_marriot_hall_7cd3eb5"
SCENE_NAME = "Building_" + ASSET_ID
COLLECTION_NAME = "Asset_" + ASSET_ID
BLEND_PATH = os.path.abspath("modular/buildings/massing_marriot_hall_7cd3eb5.blend")

# Exact Purdue GIS FID 862 local orthogonal frame (rotated +0.2325 deg CCW)
OX = -280.50
OY = -311.00
ANG = 0.0040579
CA = math.cos(ANG)
SA = math.sin(ANG)

# Vertical datum (meters, reconciled with GIS F01=16ft, F02=16ft, Extrution=39ft & V1-V4)
Z0 = 0.00
Z_F1 = 0.06
Z_F1_CEIL = 4.34
Z_F2 = 4.76
Z_F2_CEIL = 8.92
Z_EAVE = 9.42
Z_RIDGE = 12.10


def uvz(u, v, z):
    return (OX + u * CA - v * SA, OY + u * SA + v * CA, z)


# ---------------------------------------------------------------------------
# Procedural PBR Material Library (100% portable, zero external images)
# ---------------------------------------------------------------------------
MATS = {}


def _set_bsdf(bsdf, color, roughness=0.5, metallic=0.0, ior=1.45,
              transmission=0.0, emission=None, emission_strength=0.0,
              coat=0.0, alpha=1.0):
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength


def make_mat(name, color, roughness=0.55, metallic=0.0, ior=1.45,
             transmission=0.0, emission=None, emission_strength=0.0,
             coat=0.0, alpha=1.0, noise_scale=0.0, bump_strength=0.0,
             color_var=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    _set_bsdf(bsdf, color, roughness, metallic, ior, transmission,
              emission, emission_strength, coat, alpha)
    if noise_scale > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = noise_scale
        n.inputs["Detail"].default_value = 6.0
        n.inputs["Roughness"].default_value = 0.6
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        if bump_strength > 0.0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_strength
            bmp.inputs["Distance"].default_value = 0.015
            nt.links.new(n.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        if color_var > 0.0:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["Factor"].default_value = color_var
            c_dark = tuple(max(0.0, c * 0.78) for c in color)
            c_lit = tuple(min(1.0, c * 1.15) for c in color)
            mix.inputs[6].default_value = (*c_dark, 1.0)
            mix.inputs[7].default_value = (*c_lit, 1.0)
            nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    MATS[name] = m
    return m


def make_brick_mat(name, col1, col2, mortar, scale=1.0, brick_w=0.22, brick_h=0.072, bump=0.28):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.85
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.20
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Triplanar-friendly XY+Z projection via CombineXYZ(X+Y, Z, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    nt.links.new(add.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = scale
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Mortar Smooth"].default_value = 0.10
    bt.inputs["Brick Width"].default_value = brick_w
    bt.inputs["Row Height"].default_value = brick_h
    bt.inputs["Color1"].default_value = (*col1, 1.0)
    bt.inputs["Color2"].default_value = (*col2, 1.0)
    bt.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], bt.inputs["Vector"])

    # Subtle brick-to-brick noise variation
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.4
    nz.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(bt.outputs["Color"], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_tile_mat(name, col1, col2, grout, scale=1.0, tile_w=0.60, tile_h=0.60,
                  roughness=0.28, bump=0.06, offset=0.0, coat=0.15):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = offset
    bt.inputs["Scale"].default_value = scale
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Mortar Smooth"].default_value = 0.10
    bt.inputs["Brick Width"].default_value = tile_w
    bt.inputs["Row Height"].default_value = tile_h
    bt.inputs["Color1"].default_value = (*col1, 1.0)
    bt.inputs["Color2"].default_value = (*col2, 1.0)
    bt.inputs["Mortar"].default_value = (*grout, 1.0)
    nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_wood_mat(name, col1, col2, scale=16.0, roughness=0.36, coat=0.18):
    """Fine straight architectural wood grain (zero heavy sinusoidal zebra stripes)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.5, 1.5, 0.35)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 0.55
    wv.inputs["Detail"].default_value = 3.0
    wv.inputs["Detail Roughness"].default_value = 0.45
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*col1, 1.0)
    mix.inputs[7].default_value = (*col2, 1.0)
    nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.035
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(wv.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_packed_image_mat(name, img_name, width, height, pixel_fn, emission_strength=0.0, roughness=0.32):
    """Create a 100% portable packed procedural RGBA image texture (zero external files!)."""
    img = bpy.data.images.new(img_name, width=width, height=height, alpha=True)
    buf = [0.0] * (width * height * 4)
    for y in range(height):
        for x in range(width):
            r, g, b = pixel_fn(x, y, width, height)
            idx = (y * width + x) * 4
            buf[idx] = r
            buf[idx + 1] = g
            buf[idx + 2] = b
            buf[idx + 3] = 1.0
    img.pixels.foreach_set(buf)
    img.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_strength > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    MATS[name] = m
    return m


def _px_bistro_menu(x, y, W, H):
    u, v = x / W, y / H
    # Dark charcoal menu border
    if u < 0.02 or u > 0.98 or v < 0.04 or v > 0.96:
        return (0.04, 0.05, 0.06)
    # Top chartreuse-green & navy header banner
    if v > 0.80:
        if u < 0.32:
            return (0.28, 0.36, 0.08)  # Boiler Bistro olive badge
        return (0.06, 0.14, 0.22)      # Dark slate title bar
    # 3 Columns with cream background, green/gold subheaders, text stripes & food photo thumbnails
    col_i = 0 if u < 0.34 else (1 if u < 0.67 else 2)
    lu = (u - col_i * 0.333) / 0.333
    if lu < 0.04 or lu > 0.96:
        return (0.88, 0.87, 0.82)
    # Food photo accent block at bottom-left of col 0 and top-right of col 2
    if col_i == 0 and 0.10 < v < 0.32 and 0.10 < lu < 0.88:
        # Warm burger/sandwich illustration swatch
        if v < 0.16: return (0.55, 0.30, 0.10)
        if v < 0.21: return (0.22, 0.42, 0.10)
        if v < 0.26: return (0.48, 0.12, 0.06)
        return (0.64, 0.42, 0.14)
    # Category subheader bar
    if (0.70 < v < 0.76) or (0.38 < v < 0.44 and col_i > 0):
        return (0.14, 0.34, 0.42) if col_i % 2 == 0 else (0.32, 0.40, 0.10)
    # Menu item text lines + right-aligned price dots
    row = int(v * 24)
    fy = (v * 24) - row
    if 0.28 < fy < 0.62 and 0.08 < lu < 0.92:
        if lu > 0.78:
            return (0.42, 0.26, 0.05)  # Price column
        if (int(lu * 20) + row * 3) % 5 != 0 and lu < 0.68:
            return (0.12, 0.13, 0.14)  # Text words
    return (0.92, 0.91, 0.86)


def _px_lavazza_menu(x, y, W, H):
    u, v = x / W, y / H
    if u < 0.02 or u > 0.98 or v < 0.04 or v > 0.96:
        return (0.05, 0.04, 0.04)
    # Crimson Lavazza header banner
    if v > 0.78:
        if 0.25 < u < 0.75 and 0.84 < v < 0.92 and int(u * 30) % 2 == 0:
            return (0.95, 0.94, 0.92)
        return (0.44, 0.03, 0.02)
    # 2 espresso / pastry columns on dark espresso-brown slate with warm cream lettering
    col_i = 0 if u < 0.50 else 1
    lu = (u - col_i * 0.50) / 0.50
    if 0.66 < v < 0.73 and 0.08 < lu < 0.92:
        return (0.70, 0.52, 0.22)  # Gold section bar
    row = int(v * 20)
    fy = (v * 20) - row
    if 0.30 < fy < 0.62 and 0.08 < lu < 0.92:
        if lu > 0.76:
            return (0.85, 0.70, 0.35)
        if (int(lu * 18) + row * 7) % 5 != 0 and lu < 0.66:
            return (0.88, 0.85, 0.78)
    return (0.09, 0.06, 0.05)


def _px_jpr_painting(x, y, W, H):
    """Pastoral Indiana meadow & sky impressionist painting (matched to CSO I7 over JPR fireplace!)."""
    u, v = x / W, y / H
    # Subtle soft brush ripple
    w1 = 0.035 * math.sin(u * 14.0 + v * 5.0) + 0.02 * math.cos(u * 29.0 - v * 11.0)
    # Sky top half (v > 0.58)
    if v + w1 * 0.4 > 0.60:
        t = min(1.0, max(0.0, (v - 0.58) / 0.42))
        cloud = 0.14 * max(0.0, math.sin(u * 9.0 + 0.5) * math.cos(v * 14.0))
        return (0.56 + 0.22 * (1 - t) + cloud, 0.68 + 0.16 * (1 - t) + cloud, 0.76 + 0.10 * t + cloud)
    # Distant dark-olive treeline band (0.46..0.60)
    tree_h = 0.56 + 0.05 * math.sin(u * 18.0) + 0.03 * math.sin(u * 43.0)
    if v > 0.45 and v < tree_h:
        shade = 0.85 + 0.25 * math.sin(u * 65.0 + v * 35.0)
        return (0.14 * shade, 0.24 * shade, 0.11 * shade)
    # Sunlit golden-green Indiana prairie meadow foreground (v <= 0.45)
    t = v / 0.48
    stalk = 0.12 * math.sin(u * 95.0 + v * 22.0) * math.cos(u * 37.0)
    r = max(0.0, min(1.0, 0.36 + 0.26 * (1 - t) + stalk))
    g = max(0.0, min(1.0, 0.42 + 0.14 * (1 - t) + stalk * 0.9))
    b = max(0.0, min(1.0, 0.14 + 0.06 * t + stalk * 0.3))
    return (r, g, b)


def make_carpet_mat(name, col1, col2, col3, stripe=False):
    """Crisp architectural striated or geometric carpet tile material (matched to CSO I6 & I10)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.92
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.2, 16.0, 1.0) if stripe else (2.0, 2.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5 if not stripe else 0.0
    bt.inputs["Scale"].default_value = 2.0 if stripe else 1.5
    bt.inputs["Mortar Size"].default_value = 0.015
    bt.inputs["Brick Width"].default_value = 0.50
    bt.inputs["Row Height"].default_value = 0.25 if stripe else 0.50
    bt.inputs["Color1"].default_value = (*col1, 1.0)
    bt.inputs["Color2"].default_value = (*col2, 1.0)
    bt.inputs["Mortar"].default_value = (*col3, 1.0)
    nt.links.new(mp.outputs["Vector"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.08
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def init_materials():
    MATS.clear()
    # Exterior architectural materials calibrated in LINEAR RGB for physical Nishita daylight sky!
    make_brick_mat("MRRT_Brick_Red", (0.068, 0.015, 0.010), (0.118, 0.029, 0.018),
                   (0.19, 0.17, 0.14), scale=1.0, brick_w=0.24, brick_h=0.075, bump=0.34)
    make_brick_mat("MRRT_Limestone", (0.56, 0.52, 0.44), (0.48, 0.44, 0.37),
                   (0.40, 0.37, 0.32), scale=1.0, brick_w=0.85, brick_h=0.42, bump=0.14)
    make_brick_mat("MRRT_Fireplace_Stone", (0.54, 0.49, 0.41), (0.40, 0.35, 0.28),
                   (0.30, 0.27, 0.23), scale=1.0, brick_w=0.45, brick_h=0.18, bump=0.36)
    make_mat("MRRT_Alum_Panel_Pale", (0.60, 0.58, 0.52), roughness=0.36, metallic=0.26,
             noise_scale=2.0, bump_strength=0.02)
    make_mat("MRRT_Soffit_Warm", (0.52, 0.49, 0.44), roughness=0.44, metallic=0.18)
    make_mat("MRRT_Mullion_Silver", (0.38, 0.39, 0.37), roughness=0.30, metallic=0.68)
    make_mat("MRRT_Mullion_Bronze", (0.15, 0.13, 0.11), roughness=0.32, metallic=0.62)
    make_mat("MRRT_Sign_Aluminum", (0.82, 0.82, 0.80), roughness=0.20, metallic=0.88)
    make_mat("MRRT_Terracotta_Roof", (0.19, 0.036, 0.014), roughness=0.44, metallic=0.24,
             noise_scale=3.5, bump_strength=0.05, color_var=0.08)
    make_mat("MRRT_Downspout_Red", (0.18, 0.034, 0.014), roughness=0.38, metallic=0.38)
    make_mat("MRRT_Roof_TPO_White", (0.72, 0.72, 0.70), roughness=0.72, noise_scale=1.2,
             bump_strength=0.05, color_var=0.08)
    make_mat("MRRT_HVAC_Metal", (0.38, 0.40, 0.42), roughness=0.45, metallic=0.58)
    make_mat("MRRT_Dark_Louver", (0.10, 0.11, 0.12), roughness=0.48, metallic=0.50)
    make_mat("MRRT_Patio_Paver", (0.44, 0.41, 0.37), roughness=0.78, noise_scale=6.0, bump_strength=0.15)
    make_mat("MRRT_Concrete_Dock", (0.40, 0.39, 0.37), roughness=0.82, noise_scale=4.0, bump_strength=0.18)
    make_mat("MRRT_Bollard_Yellow", (0.76, 0.52, 0.04), roughness=0.36, metallic=0.25)

    # Clear transparent architectural glass (lets daylight in and interiors show through!)
    m_gl = bpy.data.materials.new("MRRT_Glass_Clear")
    m_gl.use_nodes = True
    nt = m_gl.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.93, 0.96, 0.97, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfPrincipled")
    _set_bsdf(gl, (0.74, 0.84, 0.88), roughness=0.05, metallic=0.0, ior=1.52, transmission=0.90)
    math_add = nt.nodes.new("ShaderNodeMath")
    math_add.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Shadow Ray"], math_add.inputs[0])
    nt.links.new(lp.outputs["Is Diffuse Ray"], math_add.inputs[1])
    nt.links.new(math_add.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    MATS["MRRT_Glass_Clear"] = m_gl

    # Interior architectural finishes (matched to CSO I4, I5, I6, I7, I9, I10)
    make_mat("MRRT_Drywall_White", (0.80, 0.79, 0.76), roughness=0.72)
    make_mat("MRRT_Drywall_Warm", (0.70, 0.65, 0.56), roughness=0.72)
    make_mat("MRRT_Ceiling_Grid", (0.82, 0.82, 0.80), roughness=0.78)
    make_tile_mat("MRRT_Ceiling_ACT", (0.82, 0.82, 0.80), (0.79, 0.79, 0.77),
                  (0.64, 0.64, 0.62), scale=1.0, tile_w=0.61, tile_h=1.22, roughness=0.82, bump=0.04)
    make_mat("MRRT_Chartreuse_Accent", (0.42, 0.48, 0.12), roughness=0.58)
    make_mat("MRRT_SkyBlue_Bistro", (0.44, 0.64, 0.68), roughness=0.52)
    make_mat("MRRT_Mint_Kitchen", (0.56, 0.72, 0.70), roughness=0.50)
    make_mat("MRRT_Lavazza_Red", (0.38, 0.028, 0.018), roughness=0.36)
    make_mat("MRRT_White_Sign_3D", (0.94, 0.94, 0.93), roughness=0.22,
             emission=(0.95, 0.95, 0.94), emission_strength=0.35)
    make_tile_mat("MRRT_Tile_Charcoal", (0.20, 0.19, 0.18), (0.24, 0.23, 0.22),
                  (0.38, 0.37, 0.35), scale=1.0, tile_w=0.60, tile_h=0.60, roughness=0.28, bump=0.05)
    make_tile_mat("MRRT_Tile_Pale_Border", (0.72, 0.70, 0.64), (0.68, 0.66, 0.60),
                  (0.54, 0.52, 0.48), scale=1.0, tile_w=0.60, tile_h=0.60, roughness=0.32, bump=0.04)
    make_tile_mat("MRRT_Tile_Quarry", (0.28, 0.12, 0.08), (0.32, 0.14, 0.09),
                  (0.18, 0.16, 0.15), scale=1.0, tile_w=0.20, tile_h=0.20, roughness=0.52, bump=0.08)
    make_tile_mat("MRRT_Tile_Restroom", (0.68, 0.67, 0.64), (0.63, 0.62, 0.59),
                  (0.46, 0.46, 0.44), scale=1.0, tile_w=0.30, tile_h=0.30, roughness=0.32, bump=0.05)
    make_brick_mat("MRRT_Mosaic_Bistro", (0.08, 0.38, 0.64), (0.50, 0.66, 0.16),
                   (0.84, 0.84, 0.82), scale=1.0, brick_w=0.14, brick_h=0.05, bump=0.10)

    # Fine straight architectural wood grains (zero heavy zebra waves!)
    make_wood_mat("MRRT_Wood_Walnut", (0.22, 0.12, 0.065), (0.29, 0.17, 0.095), scale=16.0, roughness=0.34)
    make_wood_mat("MRRT_Wood_Oak_Floor", (0.38, 0.21, 0.085), (0.48, 0.28, 0.12), scale=18.0, roughness=0.30)
    make_wood_mat("MRRT_Wood_Espresso", (0.10, 0.055, 0.032), (0.15, 0.085, 0.048), scale=16.0, roughness=0.28)
    make_wood_mat("MRRT_Wood_Maple_Block", (0.64, 0.48, 0.28), (0.56, 0.40, 0.22), scale=20.0, roughness=0.38)

    # Soft furnishings & patterned architectural carpets (matched to CSO I4-I10)
    make_carpet_mat("MRRT_Carpet_Atrium", (0.18, 0.26, 0.30), (0.34, 0.24, 0.18), (0.24, 0.28, 0.28), stripe=False)
    make_carpet_mat("MRRT_Carpet_Striped", (0.16, 0.16, 0.15), (0.22, 0.21, 0.20), (0.12, 0.12, 0.12), stripe=True)
    make_mat("MRRT_Fabric_Terracotta", (0.56, 0.22, 0.14), roughness=0.86, noise_scale=25.0, bump_strength=0.08)
    make_mat("MRRT_Fabric_SkyBlue", (0.24, 0.44, 0.58), roughness=0.86, noise_scale=25.0, bump_strength=0.06)
    make_mat("MRRT_Fabric_Teal_Banquette", (0.06, 0.28, 0.33), roughness=0.82, noise_scale=20.0, bump_strength=0.10, color_var=0.18)
    make_mat("MRRT_Linen_Charcoal", (0.09, 0.09, 0.11), roughness=0.86)
    make_mat("MRRT_Linen_PurdueGold", (0.82, 0.64, 0.18), roughness=0.78)
    make_mat("MRRT_Chair_Tan", (0.54, 0.44, 0.31), roughness=0.82)
    make_mat("MRRT_Chair_Red_Cafe", (0.48, 0.04, 0.04), roughness=0.24, coat=0.35)
    make_mat("MRRT_Chair_White_Cafe", (0.88, 0.88, 0.86), roughness=0.22, coat=0.38)
    make_mat("MRRT_Chair_Mesh_Gray", (0.20, 0.21, 0.23), roughness=0.76)
    make_mat("MRRT_Plant_Leaf", (0.10, 0.28, 0.08), roughness=0.62, noise_scale=14.0, bump_strength=0.08)
    make_mat("MRRT_Gold_Sign", (0.76, 0.58, 0.16), roughness=0.22, metallic=0.88)
    make_mat("MRRT_Blind_Fabric", (0.80, 0.78, 0.73), roughness=0.80)
    make_mat("MRRT_Porcelain_White", (0.92, 0.92, 0.90), roughness=0.14, coat=0.55)
    make_mat("MRRT_Drink_Blue", (0.08, 0.34, 0.72), roughness=0.20, coat=0.50)
    make_mat("MRRT_Drink_Orange", (0.78, 0.34, 0.04), roughness=0.20, coat=0.50)
    make_mat("MRRT_Drink_Green", (0.12, 0.52, 0.14), roughness=0.20, coat=0.50)

    # Diamond-quilted stainless steel for Boiler Bistro backsplash (CSO I4!)
    m_sq = make_tile_mat("MRRT_Stainless_Quilted", (0.72, 0.74, 0.76), (0.64, 0.66, 0.68),
                         (0.42, 0.44, 0.46), scale=1.0, tile_w=0.16, tile_h=0.16, roughness=0.22, bump=0.18, offset=0.5)
    m_sq.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.90

    # Packed procedural menu boards & John Purdue Room framed pastoral painting (100% portable!)
    make_packed_image_mat("MRRT_Menu_Bistro_Mat", "MRRT_Menu_Bistro_Tex", 256, 128,
                          _px_bistro_menu, emission_strength=1.45, roughness=0.22)
    make_packed_image_mat("MRRT_Menu_Lavazza_Mat", "MRRT_Menu_Lavazza_Tex", 256, 128,
                          _px_lavazza_menu, emission_strength=1.45, roughness=0.22)
    make_packed_image_mat("MRRT_JPR_Painting_Mat", "MRRT_JPR_Painting_Tex", 256, 160,
                          _px_jpr_painting, emission_strength=0.0, roughness=0.62)
    make_mat("MRRT_Chair_Tan", (0.62, 0.53, 0.40), roughness=0.82)
    make_mat("MRRT_Chair_Red_Cafe", (0.64, 0.10, 0.10), roughness=0.28, coat=0.30)
    make_mat("MRRT_Chair_White_Cafe", (0.90, 0.90, 0.88), roughness=0.25, coat=0.35)
    make_mat("MRRT_Chair_Mesh_Gray", (0.28, 0.29, 0.31), roughness=0.75)

    # Surfaces, stainless commercial kitchen, electronics, lighting emitters
    make_mat("MRRT_Quartz_White", (0.88, 0.87, 0.84), roughness=0.20, coat=0.35)
    make_mat("MRRT_Laminate_Gray", (0.68, 0.69, 0.68), roughness=0.36)
    make_mat("MRRT_Stainless", (0.72, 0.74, 0.76), roughness=0.24, metallic=0.90, noise_scale=15.0, bump_strength=0.02)
    make_mat("MRRT_Chrome", (0.82, 0.84, 0.86), roughness=0.14, metallic=0.96)
    make_mat("MRRT_Black_Metal", (0.09, 0.09, 0.10), roughness=0.36, metallic=0.65)
    make_mat("MRRT_Screen_Dark", (0.04, 0.05, 0.06), roughness=0.14, coat=0.50)
    make_mat("MRRT_Projection_Screen", (0.90, 0.90, 0.88), roughness=0.45,
             emission=(0.88, 0.90, 0.92), emission_strength=0.35)
    make_mat("MRRT_Menu_Lit", (0.94, 0.95, 0.90), roughness=0.20,
             emission=(0.95, 0.96, 0.88), emission_strength=2.6)
    make_mat("MRRT_Menu_Accent", (0.14, 0.42, 0.56), roughness=0.22,
             emission=(0.18, 0.52, 0.70), emission_strength=1.6)
    make_mat("MRRT_Pendant_Glow", (0.98, 0.95, 0.86), roughness=0.25,
             emission=(1.0, 0.95, 0.84), emission_strength=4.5)
    make_mat("MRRT_Troffer_Glow", (0.96, 0.97, 0.98), roughness=0.20,
             emission=(0.96, 0.97, 1.0), emission_strength=4.0)
    make_mat("MRRT_Fire_Glow", (1.0, 0.52, 0.12), roughness=0.40,
             emission=(1.0, 0.48, 0.08), emission_strength=8.5)
    make_mat("MRRT_Painting_Canvas", (0.42, 0.54, 0.36), roughness=0.72, noise_scale=8.0, color_var=0.35)
    make_mat("MRRT_Mirror", (0.88, 0.90, 0.92), roughness=0.03, metallic=0.98)


# ---------------------------------------------------------------------------
# Clean Disjoint Mesh Builder Helper
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.f_mats = []
        self.f_uvs = {}
        self.mat_map = {}
        self.mat_list = []

    def _mid(self, mat_name):
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_list)
            self.mat_list.append(MATS[mat_name])
        return self.mat_map[mat_name]

    def quad(self, p0, p1, p2, p3, mat_name, uvs=None):
        """Add oriented quad in local (u, v, z) converted to campus world space."""
        mi = self._mid(mat_name)
        k = len(self.verts)
        self.verts.extend([uvz(*p0), uvz(*p1), uvz(*p2), uvz(*p3)])
        fi = len(self.faces)
        self.faces.append((k, k + 1, k + 2, k + 3))
        self.f_mats.append(mi)
        if uvs is not None:
            self.f_uvs[fi] = uvs

    def tri(self, p0, p1, p2, mat_name):
        mi = self._mid(mat_name)
        k = len(self.verts)
        self.verts.extend([uvz(*p0), uvz(*p1), uvz(*p2)])
        self.faces.append((k, k + 1, k + 2))
        self.f_mats.append(mi)

    def box(self, u0, u1, v0, v1, z0, z1, mat_name):
        if u1 < u0: u0, u1 = u1, u0
        if v1 < v0: v0, v1 = v1, v0
        if z1 < z0: z0, z1 = z1, z0
        if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (z1 - z0) < 1e-4:
            return
        mi = self._mid(mat_name)
        k = len(self.verts)
        corners = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        self.verts.extend(uvz(*c) for c in corners)
        # Outward-facing winding on all 6 faces
        for f in (
            (0, 3, 2, 1),  # bottom -Z
            (4, 5, 6, 7),  # top +Z
            (0, 1, 5, 4),  # south -V
            (2, 3, 7, 6),  # north +V
            (3, 0, 4, 7),  # west -U
            (1, 2, 6, 5),  # east +U
        ):
            self.faces.append(tuple(k + i for i in f))
            self.f_mats.append(mi)

    def cylinder(self, uc, vc, z0, z1, r, mat_name, segs=20):
        mi = self._mid(mat_name)
        k = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(uvz(uc + r * math.cos(a), vc + r * math.sin(a), z0))
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(uvz(uc + r * math.cos(a), vc + r * math.sin(a), z1))
        for i in range(segs):
            ni = (i + 1) % segs
            self.faces.append((k + i, k + ni, k + segs + ni, k + segs + i))
            self.f_mats.append(mi)
        # Bottom and top caps
        self.faces.append(tuple(k + i for i in range(segs - 1, -1, -1)))
        self.f_mats.append(mi)
        self.faces.append(tuple(k + segs + i for i in range(segs)))
        self.f_mats.append(mi)

    def frustum(self, uc, vc, z0, z1, r0, r1, mat_name, segs=16):
        """Tapered cylinder / flared shade / ceramic pot / stemmed goblet."""
        mi = self._mid(mat_name)
        k = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(uvz(uc + r0 * math.cos(a), vc + r0 * math.sin(a), z0))
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(uvz(uc + r1 * math.cos(a), vc + r1 * math.sin(a), z1))
        for i in range(segs):
            ni = (i + 1) % segs
            self.faces.append((k + i, k + ni, k + segs + ni, k + segs + i))
            self.f_mats.append(mi)
        self.faces.append(tuple(k + i for i in range(segs - 1, -1, -1)))
        self.f_mats.append(mi)
        self.faces.append(tuple(k + segs + i for i in range(segs)))
        self.f_mats.append(mi)

    def strut(self, p0, p1, r, mat_name, segs=8):
        """3D tubular strut between arbitrary local (u,v,z) endpoints p0 -> p1."""
        v0 = Vector(p0)
        v1 = Vector(p1)
        axis = v1 - v0
        L = axis.length
        if L < 1e-4:
            return
        d = axis / L
        ref = Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        t1 = d.cross(ref).normalized()
        t2 = d.cross(t1).normalized()
        mi = self._mid(mat_name)
        k = len(self.verts)
        for end_v in (v0, v1):
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                p = end_v + (t1 * math.cos(a) + t2 * math.sin(a)) * r
                self.verts.append(uvz(p.x, p.y, p.z))
        for i in range(segs):
            ni = (i + 1) % segs
            self.faces.append((k + i, k + ni, k + segs + ni, k + segs + i))
            self.f_mats.append(mi)
        self.faces.append(tuple(k + i for i in range(segs - 1, -1, -1)))
        self.f_mats.append(mi)
        self.faces.append(tuple(k + segs + i for i in range(segs)))
        self.f_mats.append(mi)

    def rot_box(self, uc, vc, du0, du1, dv0, dv1, z0, z1, yaw_deg, mat_name, tilt_dv=0.0, taper_u=0.0):
        """Oriented/reclined hexahedron around (uc, vc) rotated by yaw_deg (positive tilt_dv leans +dv at top)."""
        rad = math.radians(yaw_deg)
        c, s = math.cos(rad), math.sin(rad)
        def loc(du, dv, z):
            return uvz(uc + du * c - dv * s, vc + du * s + dv * c, z)
        mi = self._mid(mat_name)
        k = len(self.verts)
        corners = [
            loc(du0, dv0, z0), loc(du1, dv0, z0), loc(du1, dv1, z0), loc(du0, dv1, z0),
            loc(du0 + taper_u, dv0 + tilt_dv, z1), loc(du1 - taper_u, dv0 + tilt_dv, z1),
            loc(du1 - taper_u, dv1 + tilt_dv, z1), loc(du0 + taper_u, dv1 + tilt_dv, z1),
        ]
        self.verts.extend(corners)
        for f in (
            (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
            (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5),
        ):
            self.faces.append(tuple(k + i for i in f))
            self.f_mats.append(mi)

    def wall_u(self, u0, u1, v0, v1, z0, z1, mat_name, openings=None):
        """Wall running along U (thickness v0..v1) with strictly disjoint punched openings [(ou0,ou1,oz0,oz1)]."""
        if not openings:
            self.box(u0, u1, v0, v1, z0, z1, mat_name)
            return
        ops = sorted(openings, key=lambda o: o[0])
        us = sorted(set([u0, u1] + [x for o in ops for x in (max(u0, o[0]), min(u1, o[1]))]))
        for i in range(len(us) - 1):
            a, b = us[i], us[i + 1]
            if b - a < 1e-4:
                continue
            mid = 0.5 * (a + b)
            z_cuts = sorted([o for o in ops if o[0] <= mid <= o[1]], key=lambda o: o[2])
            cur_z = z0
            for o in z_cuts:
                oz0 = max(cur_z, o[2])
                oz1 = min(z1, o[3])
                if oz0 - cur_z > 1e-4:
                    self.box(a, b, v0, v1, cur_z, oz0, mat_name)
                cur_z = max(cur_z, oz1)
            if z1 - cur_z > 1e-4:
                self.box(a, b, v0, v1, cur_z, z1, mat_name)

    def wall_v(self, u0, u1, v0, v1, z0, z1, mat_name, openings=None):
        """Wall running along V (thickness u0..u1) with strictly disjoint punched openings [(ov0,ov1,oz0,oz1)]."""
        if not openings:
            self.box(u0, u1, v0, v1, z0, z1, mat_name)
            return
        ops = sorted(openings, key=lambda o: o[0])
        vs = sorted(set([v0, v1] + [x for o in ops for x in (max(v0, o[0]), min(v1, o[1]))]))
        for i in range(len(vs) - 1):
            a, b = vs[i], vs[i + 1]
            if b - a < 1e-4:
                continue
            mid = 0.5 * (a + b)
            z_cuts = sorted([o for o in ops if o[0] <= mid <= o[1]], key=lambda o: o[2])
            cur_z = z0
            for o in z_cuts:
                oz0 = max(cur_z, o[2])
                oz1 = min(z1, o[3])
                if oz0 - cur_z > 1e-4:
                    self.box(u0, u1, a, b, cur_z, oz0, mat_name)
                cur_z = max(cur_z, oz1)
            if z1 - cur_z > 1e-4:
                self.box(u0, u1, a, b, cur_z, z1, mat_name)

    def window_u(self, u0, u1, vc, z0, z1, cols=2, rows=2, frame_mat="MRRT_Mullion_Silver",
                 sill_mat=None, outward=-1, depth=0.14):
        """Recessed window/curtain-wall running along U, centered at v=vc, strictly disjoint mullions."""
        fw = 0.055
        mw = 0.042
        g_t = 0.018
        v0 = vc - depth * 0.5
        v1 = vc + depth * 0.5
        # Perimeter frame: top/bottom full width, left/right strictly inside top/bottom (+8 mm clearance from opening!)
        self.box(u0 + 0.008, u1 - 0.008, v0, v1, z0 + 0.008, z0 + fw, frame_mat)
        self.box(u0 + 0.008, u1 - 0.008, v0, v1, z1 - fw, z1 - 0.008, frame_mat)
        self.box(u0 + 0.008, u0 + fw, v0, v1, z0 + fw + 0.002, z1 - fw - 0.002, frame_mat)
        self.box(u1 - fw, u1 - 0.008, v0, v1, z0 + fw + 0.002, z1 - fw - 0.002, frame_mat)
        iu0, iu1 = u0 + fw + 0.002, u1 - fw - 0.002
        iz0, iz1 = z0 + fw + 0.002, z1 - fw - 0.002
        # Vertical mullions (full inner height)
        col_us = [iu0 + (iu1 - iu0) * i / cols for i in range(cols + 1)]
        for i in range(1, cols):
            self.box(col_us[i] - mw * 0.5, col_us[i] + mw * 0.5, v0 + 0.01, v1 - 0.01, iz0, iz1, frame_mat)
        # Horizontal transoms split cleanly between vertical mullions (ZERO crossing overlap!)
        row_zs = [iz0 + (iz1 - iz0) * j / rows for j in range(rows + 1)]
        for i in range(cols):
            su0 = col_us[i] + (0.0 if i == 0 else mw * 0.5 + 0.002)
            su1 = col_us[i + 1] - (0.0 if i == cols - 1 else mw * 0.5 + 0.002)
            for j in range(1, rows):
                self.box(su0, su1, v0 + 0.015, v1 - 0.015, row_zs[j] - mw * 0.45, row_zs[j] + mw * 0.45, frame_mat)
            # Individual glass panes strictly disjoint from mullions & transoms
            for j in range(rows):
                gz0 = row_zs[j] + (0.0 if j == 0 else mw * 0.45 + 0.002)
                gz1 = row_zs[j + 1] - (0.0 if j == rows - 1 else mw * 0.45 + 0.002)
                self.box(su0 + 0.002, su1 - 0.002, vc - g_t * 0.5, vc + g_t * 0.5, gz0 + 0.002, gz1 - 0.002, "MRRT_Glass_Clear")
        if sill_mat:
            # Strictly proud outside exterior wall plane (+0.18..+0.26 from wall center) & strictly clear below z0!
            sv0 = vc + outward * 0.28
            sv1 = vc + outward * 0.185
            self.box(u0 - 0.03, u1 + 0.03, min(sv0, sv1), max(sv0, sv1), z0 - 0.068, z0 - 0.008, sill_mat)

    def window_v(self, uc, v0, v1, z0, z1, cols=2, rows=2, frame_mat="MRRT_Mullion_Silver",
                 sill_mat=None, outward=1, depth=0.14):
        """Recessed window/curtain-wall running along V, centered at u=uc, strictly disjoint mullions."""
        fw = 0.055
        mw = 0.042
        g_t = 0.018
        u0 = uc - depth * 0.5
        u1 = uc + depth * 0.5
        self.box(u0, u1, v0 + 0.008, v1 - 0.008, z0 + 0.008, z0 + fw, frame_mat)
        self.box(u0, u1, v0 + 0.008, v1 - 0.008, z1 - fw, z1 - 0.008, frame_mat)
        self.box(u0, u1, v0 + 0.008, v0 + fw, z0 + fw + 0.002, z1 - fw - 0.002, frame_mat)
        self.box(u0, u1, v1 - fw, v1 - 0.008, z0 + fw + 0.002, z1 - fw - 0.002, frame_mat)
        iv0, iv1 = v0 + fw + 0.002, v1 - fw - 0.002
        iz0, iz1 = z0 + fw + 0.002, z1 - fw - 0.002
        col_vs = [iv0 + (iv1 - iv0) * i / cols for i in range(cols + 1)]
        for i in range(1, cols):
            self.box(u0 + 0.01, u1 - 0.01, col_vs[i] - mw * 0.5, col_vs[i] + mw * 0.5, iz0, iz1, frame_mat)
        row_zs = [iz0 + (iz1 - iz0) * j / rows for j in range(rows + 1)]
        for i in range(cols):
            sv0 = col_vs[i] + (0.0 if i == 0 else mw * 0.5 + 0.002)
            sv1 = col_vs[i + 1] - (0.0 if i == cols - 1 else mw * 0.5 + 0.002)
            for j in range(1, rows):
                self.box(u0 + 0.015, u1 - 0.015, sv0, sv1, row_zs[j] - mw * 0.45, row_zs[j] + mw * 0.45, frame_mat)
            for j in range(rows):
                gz0 = row_zs[j] + (0.0 if j == 0 else mw * 0.45 + 0.002)
                gz1 = row_zs[j + 1] - (0.0 if j == rows - 1 else mw * 0.45 + 0.002)
                self.box(uc - g_t * 0.5, uc + g_t * 0.5, sv0 + 0.002, sv1 - 0.002, gz0 + 0.002, gz1 - 0.002, "MRRT_Glass_Clear")
        if sill_mat:
            su0 = uc + outward * 0.28
            su1 = uc + outward * 0.185
            self.box(min(su0, su1), max(su0, su1), v0 - 0.03, v1 + 0.03, z0 - 0.068, z0 - 0.008, sill_mat)

    def add_3d_text(self, text, u, v, z, height, depth, face_axis, mat_name):
        """Crisp 3D block lettering built strictly from disjoint strokes (portable, zero font dependency)."""
        # Minimal clean 5x7 stroke map for MARRIOTT HALL & LAVAZZA
        GLYPHS = {
            'M': [(0,0,.18,1),(.82,0,1,1),(.19,.68,.40,1),(.60,.68,.81,1),(.41,.46,.59,.74)],
            'A': [(0,0,.18,.81),(.82,0,1,.81),(.18,.82,.82,1),(.19,.38,.81,.54)],
            'R': [(0,0,.18,1),(.19,.82,.86,1),(.72,.56,.90,.81),(.19,.44,.71,.58),(.56,0,.74,.43),(.75,0,.94,.24)],
            'I': [(.38,0,.62,1)],
            'O': [(0,.16,.18,.84),(.82,.16,1,.84),(.14,.85,.86,1),(.14,0,.86,.15)],
            'T': [(0,.82,1,1),(.40,0,.60,.81)],
            'H': [(0,0,.18,1),(.82,0,1,1),(.19,.42,.81,.58)],
            'L': [(0,0,.18,1),(.19,0,.92,.18)],
            'V': [(0,.46,.20,1),(.80,.46,1,1),(.18,.20,.38,.45),(.62,.20,.82,.45),(.36,0,.64,.19)],
            'Z': [(0,.82,1,1),(0,0,1,.18),(.18,.19,.42,.40),(.40,.41,.62,.61),(.60,.62,.82,.81)],
            ' ': [],
        }
        cw = height * 0.68
        step = height * 0.84
        total_w = len(text) * step
        for idx, ch in enumerate(text):
            strokes = GLYPHS.get(ch.upper(), [])
            offset = idx * step - total_w * 0.5
            for (x0, y0, x1, y1) in strokes:
                a0 = offset + x0 * cw
                a1 = offset + x1 * cw
                bz0 = z + y0 * height
                bz1 = z + y1 * height
                if face_axis == "+U":
                    self.box(u, u + depth, v + a0, v + a1, bz0, bz1, mat_name)
                elif face_axis == "-U":
                    self.box(u - depth, u, v - a1, v - a0, bz0, bz1, mat_name)
                elif face_axis == "-V":
                    self.box(u + a0, u + a1, v - depth, v, bz0, bz1, mat_name)
                elif face_axis == "+V":
                    self.box(u - a1, u - a0, v, v + depth, bz0, bz1, mat_name)

    def build_object(self, col):
        mesh = bpy.data.meshes.new(self.name + "_mesh")
        mesh.from_pydata(self.verts, [], self.faces)
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.update()
        for poly, mi in zip(mesh.polygons, self.f_mats):
            poly.material_index = mi
        if self.f_uvs:
            uv_layer = mesh.uv_layers.new(name="UVMap")
            for fi, uvs in self.f_uvs.items():
                poly = mesh.polygons[fi]
                for li, uv in zip(poly.loop_indices, uvs):
                    uv_layer.data[li].uv = uv
        obj = bpy.data.objects.new(self.name, mesh)
        obj.location = (0.0, 0.0, 0.0)
        obj.rotation_euler = (0.0, 0.0, 0.0)
        obj.scale = (1.0, 1.0, 1.0)
        col.objects.link(obj)
        return obj


# ---------------------------------------------------------------------------
# Exterior Architecture (GIS FID 862 + CSO V1/V2 + Purdue V3/V4 + Aerial A1/A2)
# ---------------------------------------------------------------------------
def add_brick_pier(mb, u0, u1, v0, v1, z_top=Z_EAVE - 0.04, mid_band=True, full_base=True):
    """Articulated Marriott Hall structural brick pier: stone plinth, brick, white mid-band, capital."""
    if full_base:
        mb.box(u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, Z0, 0.90, "MRRT_Limestone")
        z_shaft0 = 0.904
    else:
        z_shaft0 = 4.78
    if mid_band and z_shaft0 < 4.28:
        mb.box(u0, u1, v0, v1, z_shaft0, 4.28, "MRRT_Brick_Red")
        mb.box(u0 - 0.015, u1 + 0.015, v0 - 0.015, v1 + 0.015, 4.284, 4.66, "MRRT_Limestone")
        mb.box(u0, u1, v0, v1, 4.664, 8.28, "MRRT_Brick_Red")
    else:
        mb.box(u0, u1, v0, v1, z_shaft0, 8.28, "MRRT_Brick_Red")
    # Pale architectural precast/limestone capital block meeting roof soffit
    mb.box(u0 - 0.015, u1 + 0.015, v0 - 0.015, v1 + 0.015, 8.284, z_top, "MRRT_Limestone")


def add_downspout(mb, uc, vc, axis, z0=0.05, z1=Z_EAVE - 0.05):
    """Signature terracotta-red rectangular metal rain leader running down outer pier."""
    w = 0.11
    d = 0.11
    if axis == "+U":
        mb.box(uc, uc + d, vc - w * 0.5, vc + w * 0.5, z0, z1 - 0.124, "MRRT_Downspout_Red")
        mb.box(uc - 0.05, uc + d + 0.45, vc - w * 0.5, vc + w * 0.5, z1 - 0.12, z1, "MRRT_Downspout_Red")
    elif axis == "-V":
        mb.box(uc - w * 0.5, uc + w * 0.5, vc - d, vc, z0, z1 - 0.124, "MRRT_Downspout_Red")
        mb.box(uc - w * 0.5, uc + w * 0.5, vc - d - 0.45, vc + 0.05, z1 - 0.12, z1, "MRRT_Downspout_Red")
    elif axis == "-U":
        mb.box(uc - d, uc, vc - w * 0.5, vc + w * 0.5, z0, z1 - 0.124, "MRRT_Downspout_Red")
        mb.box(uc - d - 0.45, uc + 0.05, vc - w * 0.5, vc + w * 0.5, z1 - 0.12, z1, "MRRT_Downspout_Red")


def build_exterior(col):
    ext = MeshBuilder("Marriot Hall")
    glz = MeshBuilder("MRRT_Exterior_Glazing")
    roof = MeshBuilder("MRRT_Roof_Terracotta")
    flat = MeshBuilder("MRRT_Roof_Flat_HVAC")

    # =========================================================================
    # 1. MAIN SOUTH BLOCK STRUCTURAL BRICK PIERS (South + East + West 2F)
    # =========================================================================
    # SE Corner massive pier (exact visual anchor in V1/V2/V3/V4)
    add_brick_pier(ext, 17.50, 18.80, -31.80, -30.50)
    # East facade piers going north from SE corner (2F piers shifted cleanly OUTSIDE glazing u=18.18..18.92 per INT-1!)
    add_brick_pier(ext, 17.65, 18.80, -24.60, -23.50)  # Pier E2 (south of Lavazza)
    add_brick_pier(ext, 18.18, 18.92, -17.60, -16.50, mid_band=False, full_base=False)  # Pier E3 above brick wall
    add_brick_pier(ext, 18.18, 18.92, -10.80, -9.70, mid_band=False, full_base=False)   # Pier E4
    add_brick_pier(ext, 18.18, 18.92, -4.00, -2.90, mid_band=False, full_base=False)    # Pier E5
    add_brick_pier(ext, 18.18, 18.92, 2.20, 3.20, mid_band=False, full_base=False)      # Pier E6
    add_brick_pier(ext, 18.18, 18.92, 4.45, 5.25, mid_band=False, full_base=False)      # Pier E7 (NE open loggia corner)

    # South facade piers going west from SE corner (matched to CSO V2)
    add_brick_pier(ext, 10.50, 11.60, -31.80, -30.65)  # Pier S2 (west of SE entry)
    add_brick_pier(ext, 3.20, 4.60, -31.80, -30.65)    # Pier S3 (broad brick pier)
    add_brick_pier(ext, -3.90, -2.50, -31.80, -30.65)  # Pier S4 (broad brick pier)
    add_brick_pier(ext, -10.70, -9.60, -31.80, -30.65) # Pier S5 (east of SW patio)
    add_brick_pier(ext, -14.40, -13.20, -31.80, -30.65) # SW Corner massive brick pier

    # West 2F piers above 1-story West Wing roof (u=-14.2..-13.4, z=4.78..Z_EAVE)
    for pv0, pv1 in ((-24.6, -23.5), (-17.6, -16.5), (-10.8, -9.7), (-4.0, -2.9), (3.8, 4.9)):
        add_brick_pier(ext, -14.25, -13.35, pv0, pv1, mid_band=False, full_base=False)

    # Terracotta-red corner downspouts (matched to V1/V2/V3)
    add_downspout(ext, 18.82, -24.05, "+U")
    add_downspout(ext, 18.82, 2.70, "+U", z0=4.795)
    add_downspout(ext, 11.05, -31.82, "-V")
    add_downspout(ext, -10.15, -31.82, "-V")
    add_downspout(ext, -14.27, -24.05, "-U", z0=4.795)

    # =========================================================================
    # 2. SE CORNER WRAPPING FLAT ALUMINUM CANOPY & RECESSED GLASS ENTRANCE
    # =========================================================================
    # Thin broad light-aluminum canopy wrapping around SE corner pier (V1/V2/V3/V4) — strictly disjoint!
    ext.box(17.51, 19.65, -31.20, -24.62, 3.74, 4.24, "MRRT_Alum_Panel_Pale")  # East wing canopy
    ext.box(11.62, 17.50, -32.85, -30.50, 3.74, 4.24, "MRRT_Alum_Panel_Pale")  # South wing canopy
    # Crisp dark modular aluminum fascia reveal seams matching Purdue V3
    for sv in (-29.55, -27.90, -26.25):
        ext.box(19.652, 19.67, sv - 0.015, sv + 0.015, 3.75, 4.23, "MRRT_Mullion_Bronze")
    for su in (13.10, 14.60, 16.10):
        ext.box(su - 0.015, su + 0.015, -32.87, -32.852, 3.75, 4.23, "MRRT_Mullion_Bronze")
    # Recessed SE entry soffit ceiling underside spanning inner colonnade
    ext.box(12.42, 17.48, -30.48, -24.64, 3.74, 4.24, "MRRT_Soffit_Warm")
    # Canopy steel support tie-in beams & fascia trim lines
    ext.box(17.51, 19.67, -31.22, -24.60, 4.244, 4.30, "MRRT_Mullion_Silver")
    ext.box(11.60, 17.50, -32.87, -30.48, 4.244, 4.30, "MRRT_Mullion_Silver")

    # Recessed SE Main Entrance Glass Storefront & Double Vestibule Doors (u=12.40 east face & v=-25.80 south face)
    # East-facing glass entry wall at u=12.40 (v=-30.5..-24.6): double glass doors + sidelights + 2F Atrium curtain wall
    glz.window_v(12.40, -30.48, -24.62, 0.08, 3.72, cols=4, rows=2, frame_mat="MRRT_Mullion_Silver", depth=0.14)
    # Door push bars & dark base kickplates on center double doors (v=-28.3..-26.8)
    ext.box(12.49, 12.53, -28.22, -27.58, 1.02, 1.08, "MRRT_Chrome")
    ext.box(12.49, 12.53, -27.52, -26.88, 1.02, 1.08, "MRRT_Chrome")
    # Pale spandrel band above entry doors (z=3.74..4.66) + 2F tall Atrium curtain wall above (z=4.68..8.82)
    ext.box(12.28, 12.52, -30.48, -24.62, 4.26, 4.66, "MRRT_Alum_Panel_Pale")
    glz.window_v(12.40, -30.48, -24.62, 4.68, 8.82, cols=4, rows=3, frame_mat="MRRT_Mullion_Silver", depth=0.14)
    # Upper spandrel fascia closing to soffit
    ext.box(12.28, 18.80, -30.48, -24.62, 8.84, Z_EAVE - 0.02, "MRRT_Alum_Panel_Pale")

    # South-facing glass return of SE recessed vestibule (v=-25.80, u=12.42..17.62) + high 2F Atrium soffit return
    # Wait: the South entrance opens between Pier S2 (u=11.6) and SE Pier (u=17.5) with glass wall at v=-25.80?
    # Look at V2/V3: the glass wall sits cleanly at v=-30.50 between u=11.6 and u=12.40, and turns north at u=12.40!
    # Plus on the north side of the SE alcove (v=-24.60, u=12.42..17.62), the Lavazza south corner wall faces the entry!
    ext.box(12.42, 17.62, -24.62, -24.30, 0.08, 0.88, "MRRT_Limestone")
    glz.window_u(12.44, 17.60, -24.46, 0.90, 3.72, cols=3, rows=2, frame_mat="MRRT_Mullion_Silver", depth=0.14)
    ext.box(12.42, 17.62, -24.62, -24.30, 4.26, 4.66, "MRRT_Alum_Panel_Pale")
    glz.window_u(12.44, 17.60, -24.46, 4.68, 8.82, cols=3, rows=3, frame_mat="MRRT_Mullion_Silver", depth=0.14)
    # Entry walk-off plaza pavement slab at grade under SE colonnade
    ext.box(11.62, 19.30, -32.60, -24.62, -0.02, 0.05, "MRRT_Patio_Paver")

    # =========================================================================
    # 3. EAST FACADE (UNIVERSITY ST) — LAVAZZA BAY + 7-WINDOW BRICK WING + 2F RIBBON
    # =========================================================================
    # East Bay 2 — Lavazza Espression Cafe full-height storefront + 2F Atrium glass (v=-23.50..-17.60)
    ext.box(17.95, 18.42, -23.48, -17.62, 0.00, 0.22, "MRRT_Limestone")
    glz.window_v(18.22, -23.48, -17.62, 0.24, 3.72, cols=4, rows=2, frame_mat="MRRT_Mullion_Silver", depth=0.16)
    # Translucent white architectural roller shades on upper third of Bay 2 storefront & 2F glass (matched to CSO V1!)
    for bi in range(4):
        bv0 = -23.40 + bi * 1.44
        bv1 = bv0 + 1.32
        ext.box(18.06, 18.09, bv0, bv1, 2.55, 3.66, "MRRT_Blind_Fabric")
        ext.box(18.06, 18.09, bv0, bv1, 7.45, 8.58, "MRRT_Blind_Fabric")
    ext.box(17.95, 18.55, -23.48, -17.62, 3.74, 4.66, "MRRT_Alum_Panel_Pale")
    glz.window_v(18.22, -23.48, -17.62, 4.68, 8.64, cols=4, rows=3, frame_mat="MRRT_Mullion_Silver", depth=0.16)
    ext.box(17.95, 18.55, -23.48, -17.62, 8.66, Z_EAVE - 0.02, "MRRT_Alum_Panel_Pale")

    # Lower East Red-Brick Wing (v=-17.60..+5.10, outer face u=+19.13 — EXACT GIS Edge 4!)
    # 7 tall narrow vertical punched windows counted directly from V1/V2/V3/V4 (opening z starts at 0.904 -> 0 coplanar!)
    east_lower_v_centers = [-15.50, -12.70, -9.90, -7.10, -4.30, -1.50, 1.30]
    east_ops = [(vc - 0.52, vc + 0.52, 0.904, 3.56) for vc in east_lower_v_centers]
    # Limestone plinth base (z=0.00..0.90)
    ext.box(18.75, 19.15, -17.60, 5.10, Z0, 0.90, "MRRT_Limestone")
    # Punched red-brick wall (z=0.904..4.50)
    ext.wall_v(18.75, 19.13, -17.60, 5.10, 0.904, 4.50, "MRRT_Brick_Red", openings=east_ops)
    # Pale limestone coping cap at top of lower East wing (z=4.504..4.76)
    ext.box(18.52, 19.20, -17.62, 5.14, 4.504, 4.76, "MRRT_Limestone")
    # South return wall of lower brick projection (v=-17.60, u=18.22..19.13)
    ext.box(18.24, 18.74, -17.60, -17.25, Z0, 0.90, "MRRT_Limestone")
    ext.box(18.24, 18.74, -17.60, -17.25, 0.904, 4.50, "MRRT_Brick_Red")
    # North return wall of lower brick projection (v=+5.10, u=12.02..19.13)
    ext.box(12.04, 18.74, 4.76, 5.10, Z0, 0.90, "MRRT_Limestone")
    ext.box(12.04, 18.74, 4.76, 5.10, 0.904, 4.50, "MRRT_Brick_Red")
    ext.box(12.04, 18.50, 4.74, 5.14, 4.504, 4.76, "MRRT_Limestone")
    # 7 tall narrow windows sitting directly on continuous limestone plinth (matched to V1/V3!)
    for vc in east_lower_v_centers:
        glz.window_v(18.92, vc - 0.52, vc + 0.52, 0.904, 3.56, cols=2, rows=3,
                     frame_mat="MRRT_Mullion_Silver", sill_mat=None, outward=1, depth=0.14)
    # Signature 3D brushed-aluminum "MARRIOTT HALL" raised letters (matched to V1/V3/V4!)
    ext.add_3d_text("MARRIOTT HALL", 19.135, -13.85, 3.94, height=0.34, depth=0.05,
                    face_axis="+U", mat_name="MRRT_Sign_Aluminum")

    # Upper East 2F Set-back Ribbon Windows (Bays 3, 4, 5 — glass cleanly at u=18.08 INSIDE outer brick piers per INT-1!)
    for bv0, bv1 in ((-16.48, -10.82), (-9.68, -4.02), (-2.88, 2.18)):
        ext.box(17.98, 18.42, bv0, bv1, 4.78, 5.18, "MRRT_Brick_Red")
        glz.window_v(18.08, bv0, bv1, 5.20, 8.48, cols=4, rows=2, frame_mat="MRRT_Mullion_Silver", depth=0.14)
        ext.box(17.98, 18.46, bv0, bv1, 8.50, Z_EAVE - 0.02, "MRRT_Alum_Panel_Pale")
    # NE Corner Open Covered 2F Loggia (v=3.22..4.43): floor deck, east & north guardrails, recessed glass wall at u=12.40
    ext.box(12.40, 18.48, 2.20, 4.72, 4.56, 4.76, "MRRT_Patio_Paver")
    ext.box(18.25, 18.35, 3.22, 4.43, 5.76, 5.84, "MRRT_Mullion_Silver")  # East top rail
    for rv in (3.45, 3.82, 4.20):
        ext.box(18.27, 18.33, rv - 0.02, rv + 0.02, 4.78, 5.75, "MRRT_Mullion_Silver")
    ext.box(12.44, 17.62, 4.62, 4.70, 5.76, 5.84, "MRRT_Mullion_Silver")  # North top rail
    ext.box(12.48, 17.58, 4.64, 4.68, 4.82, 5.74, "MRRT_Glass_Clear")     # North glass balustrade
    for ru in (13.6, 15.0, 16.4):
        ext.box(ru - 0.02, ru + 0.02, 4.63, 4.69, 4.78, 5.75, "MRRT_Mullion_Silver")
    glz.window_v(12.40, 2.20, 4.95, 4.78, 8.50, cols=2, rows=2, frame_mat="MRRT_Mullion_Silver", depth=0.14)
    ext.box(12.40, 18.50, 4.95, 5.20, 8.52, Z_EAVE - 0.02, "MRRT_Alum_Panel_Pale")

    # =========================================================================
    # 4. SOUTH FACADE (STATE ST / MITCH DANIELS BLVD) — 5 BAYS MATCHED TO V2!
    # =========================================================================
    # South Bay 1 (u=11.62..17.48): open SE entrance bay (recessed glass already at u=12.40; close soffit beam above)
    ext.box(11.62, 17.48, -31.55, -30.65, 8.66, Z_EAVE - 0.02, "MRRT_Alum_Panel_Pale")
    # South Bay 2 (u=4.62..10.48): full 2-story Atrium curtain wall (glazing recessed cleanly behind piers)
    ext.box(4.62, 10.48, -31.35, -30.85, Z0, 0.24, "MRRT_Limestone")
    glz.window_u(4.62, 10.48, -31.08, 0.26, 4.26, cols=4, rows=3, frame_mat="MRRT_Mullion_Bronze", depth=0.16)
    ext.box(4.62, 10.48, -31.32, -30.85, 4.28, 4.66, "MRRT_Alum_Panel_Pale")
    glz.window_u(4.62, 10.48, -31.08, 4.68, 8.64, cols=4, rows=3, frame_mat="MRRT_Mullion_Bronze", depth=0.16)
    ext.box(4.62, 10.48, -31.38, -30.85, 8.66, Z_EAVE - 0.02, "MRRT_Alum_Panel_Pale")

    # South Bays 3 & 4 (u=-2.48..3.18 and u=-9.58..-3.92): 2-story glass + projecting horizontal sunshade louvers!
    for bu0, bu1 in ((-2.48, 3.18), (-9.58, -3.92)):
        ext.box(bu0, bu1, -31.35, -30.85, Z0, 0.24, "MRRT_Limestone")
        glz.window_u(bu0, bu1, -31.08, 0.26, 4.26, cols=4, rows=3, frame_mat="MRRT_Mullion_Bronze", depth=0.16)
        ext.box(bu0, bu1, -31.32, -30.85, 4.28, 4.66, "MRRT_Alum_Panel_Pale")
        glz.window_u(bu0, bu1, -31.08, 4.68, 8.64, cols=4, rows=3, frame_mat="MRRT_Mullion_Bronze", depth=0.16)
        ext.box(bu0, bu1, -31.38, -30.85, 8.66, Z_EAVE - 0.02, "MRRT_Alum_Panel_Pale")
        # Projecting architectural horizontal aluminum sunshade louvers (matched to V2!)
        ext.box(bu0 + 0.05, bu1 - 0.05, -32.25, -31.22, 3.64, 3.72, "MRRT_Mullion_Bronze")
        for lv in (-32.10, -31.86, -31.62, -31.38):
            ext.box(bu0 + 0.12, bu1 - 0.12, lv - 0.04, lv + 0.04, 3.60, 3.64, "MRRT_Mullion_Silver")

    # South Bay 5 (u=-13.18..-10.72): open SW corner patio colonnade bay (recessed glazed wall at v=-26.30)
    ext.box(-13.18, -10.72, -31.55, -30.65, 8.66, Z_EAVE - 0.02, "MRRT_Alum_Panel_Pale")
    # Recessed SW inner corner closure returning from Pier S5 (u=-10.20, v=-30.60..-26.30)
    ext.box(-10.50, -10.16, -30.60, -26.30, Z0, 0.88, "MRRT_Limestone")
    glz.window_v(-10.33, -30.58, -26.34, 0.90, 4.26, cols=3, rows=2, frame_mat="MRRT_Mullion_Bronze", depth=0.14)
    ext.box(-10.50, -10.16, -30.60, -26.30, 4.28, 4.66, "MRRT_Alum_Panel_Pale")
    glz.window_v(-10.50, -30.58, -26.34, 4.68, 8.64, cols=3, rows=3, frame_mat="MRRT_Mullion_Bronze", depth=0.14)
    ext.box(-10.52, -10.14, -30.60, -26.30, 8.66, Z_EAVE - 0.02, "MRRT_Alum_Panel_Pale")
    # SW outdoor patio paving slab (matched to A1/A2 bottom-left)
    ext.box(-19.20, -10.52, -31.60, -26.30, -0.02, 0.05, "MRRT_Patio_Paver")

    # =========================================================================
    # 5. 1-STORY WEST WING (JOHN PURDUE ROOM + PRODUCTION KITCHEN, GIS EDGE 26!)
    # =========================================================================
    # West face u=-19.25..-18.90, v=-26.29..+8.15 (EXACT GIS Edge 26!)
    # John Purdue Room West fireplace chimney breast (v=-19.4..-16.8) flanked by 4 tall windows (matched to I7!)
    # Openings start cleanly at 0.884 (top of limestone plinth) -> 0 coplanar brick/sill overlap!
    west_jpr_ops = [
        (-25.10, -22.80, 0.884, 3.72),
        (-21.60, -20.15, 0.884, 3.72),
        (-16.05, -14.60, 0.884, 3.72),
        (-13.40, -11.10, 0.884, 3.72),
    ]
    # North kitchen high punched windows along West wall (v=-10.0..+8.15)
    west_kit_ops = [
        (-8.20, -5.80, 2.05, 3.65),
        (-3.60, -1.20, 2.05, 3.65),
        (1.00, 3.40, 2.05, 3.65),
        (5.20, 6.40, 0.08, 2.35),  # West kitchen service exit door
    ]
    all_west_1f_ops = west_jpr_ops + west_kit_ops
    ext.wall_v(-19.25, -18.90, -26.29, 8.15, Z0, 0.88, "MRRT_Limestone",
               openings=[(5.20, 6.40, 0.08, 0.88)])
    ext.wall_v(-19.25, -18.90, -26.29, 8.15, 0.884, 5.10, "MRRT_Brick_Red", openings=all_west_1f_ops)
    # Projecting stacked limestone exterior fireplace chimney breast on West JPR wall
    ext.box(-19.55, -19.254, -19.45, -16.75, Z0, 5.38, "MRRT_Fireplace_Stone")
    ext.box(-19.60, -19.22, -19.50, -16.70, 5.384, 5.52, "MRRT_Limestone")
    # West 1F parapet coping (z=5.104..5.22)
    ext.box(-19.32, -18.82, -26.34, 8.20, 5.104, 5.22, "MRRT_Limestone")
    # South end wall of 1-story West Wing (v=-26.29, u=-18.89..-10.52) w/ glazed JPR patio windows
    south_w1_ops = [(-18.10, -15.30, 0.884, 3.72), (-14.10, -11.40, 0.08, 3.72)]
    ext.wall_u(-18.89, -10.52, -26.29, -25.95, Z0, 0.88, "MRRT_Limestone",
               openings=[(-14.10, -11.40, 0.08, 0.88)])
    ext.wall_u(-18.89, -10.52, -26.29, -25.95, 0.884, 5.10, "MRRT_Brick_Red", openings=south_w1_ops)
    ext.box(-18.81, -10.52, -26.35, -25.88, 5.104, 5.22, "MRRT_Limestone")
    # North end wall of 1-story West Wing (v=+8.15, u=-18.89..-13.19)
    ext.box(-18.89, -13.19, 7.80, 8.15, Z0, 0.88, "MRRT_Limestone")
    ext.box(-18.89, -13.19, 7.80, 8.15, 0.884, 5.10, "MRRT_Brick_Red")
    ext.box(-18.81, -13.19, 7.76, 8.20, 5.104, 5.22, "MRRT_Limestone")
    # Populate West 1F windows & service door (JPR windows sit cleanly on continuous limestone plinth -> sill_mat=None!)
    for (ov0, ov1, oz0, oz1) in west_jpr_ops:
        cols = 2 if (ov1 - ov0) > 1.8 else 1
        glz.window_v(-19.08, ov0, ov1, oz0, oz1, cols=cols, rows=2,
                     frame_mat="MRRT_Mullion_Silver", sill_mat=None, outward=-1, depth=0.14)
    for (ov0, ov1, oz0, oz1) in west_kit_ops[:3]:
        glz.window_v(-19.08, ov0, ov1, oz0, oz1, cols=2, rows=1,
                     frame_mat="MRRT_Mullion_Silver", sill_mat="MRRT_Limestone", outward=-1, depth=0.14)
    # Service metal door at v=5.20..6.40
    ext.box(-19.12, -19.02, 5.24, 6.36, 0.08, 2.32, "MRRT_Mullion_Bronze")
    # South JPR patio windows/door (sits directly on limestone plinth -> sill_mat=None!)
    glz.window_u(-18.10, -15.30, -26.12, 0.884, 3.72, cols=2, rows=2,
                 frame_mat="MRRT_Mullion_Silver", sill_mat=None, outward=-1, depth=0.14)
    glz.window_u(-14.10, -11.40, -26.12, 0.08, 3.72, cols=2, rows=3,
                 frame_mat="MRRT_Mullion_Silver", depth=0.14)
    # 1-Story West Wing flat white TPO roof deck (u=-18.88..-13.55, v=-25.94..7.78, z=4.74..4.82)
    flat.box(-18.88, -13.55, -25.94, 7.78, 4.74, 4.82, "MRRT_Roof_TPO_White")

    # =========================================================================
    # 6. MAIN SOUTH BLOCK 2F WEST WALL (u=-13.85..-13.50, v=-26.30..+5.10)
    # =========================================================================
    for bv0, bv1 in ((-25.95, -24.62), (-23.48, -17.62), (-16.48, -10.82), (-9.68, -4.02), (-2.88, 3.78)):
        ext.box(-13.85, -13.50, bv0, bv1, 4.84, 5.42, "MRRT_Brick_Red")
        cols = 1 if (bv1 - bv0) < 2.2 else 4
        glz.window_v(-13.68, bv0, bv1, 5.44, 8.48, cols=cols, rows=2, frame_mat="MRRT_Mullion_Silver", depth=0.14)
        ext.box(-13.88, -13.48, bv0, bv1, 8.50, Z_EAVE - 0.02, "MRRT_Alum_Panel_Pale")
    # Seal NW 2F junction cleanly between West Pier W5 (v=4.90) and North Wing West wall (v=8.15), ZERO vertical roof slit!
    ext.box(-13.85, -13.194, 4.904, 8.146, 4.84, 9.12, "MRRT_Brick_Red")
    ext.box(-13.90, -13.254, 4.904, 8.146, 9.124, 9.26, "MRRT_Limestone")
    # Continuous roof flashing cap bridging West Wing parapet into North Wing brick wall (seals aerial NW slit per EXT-2!)
    flat.box(-13.19, -12.85, 5.80, 8.140, 8.64, 8.74, "MRRT_Roof_TPO_White")

    # =========================================================================
    # 7. 2-STORY NORTH WING (SOLID DARK-RED BRICK + FLAT WHITE TPO ROOF, GIS 0/31/32)
    # =========================================================================
    # East wall (u=11.68..12.02, v=5.10..32.435) — visible behind NE corner in V1/V2!
    nw_e_2f_ops = [(vc - 0.62, vc + 0.62, 5.45, 7.90) for vc in (7.8, 11.4, 15.0, 18.6, 22.2, 25.8, 29.4)]
    nw_e_1f_ops = [(8.40, 10.20, 0.08, 2.45)] + [(vc - 0.70, vc + 0.70, 2.10, 3.60) for vc in (15.0, 22.2, 27.6)]
    ext.wall_v(11.68, 12.02, 5.10, 32.435, Z0, 0.88, "MRRT_Limestone", openings=[(8.40, 10.20, 0.08, 0.88)])
    ext.wall_v(11.68, 12.02, 5.10, 32.435, 0.884, 4.46, "MRRT_Brick_Red", openings=nw_e_1f_ops)
    ext.box(11.66, 12.06, 5.10, 32.46, 4.464, 4.68, "MRRT_Limestone")
    ext.wall_v(11.68, 12.02, 5.10, 32.435, 4.684, 9.12, "MRRT_Brick_Red", openings=nw_e_2f_ops)
    ext.box(11.62, 12.10, 5.08, 32.50, 9.124, 9.26, "MRRT_Limestone")
    for (ov0, ov1, oz0, oz1) in nw_e_2f_ops:
        glz.window_v(11.86, ov0, ov1, oz0, oz1, cols=1, rows=2,
                     frame_mat="MRRT_Mullion_Silver", sill_mat="MRRT_Limestone", outward=1, depth=0.14)
    for (ov0, ov1, oz0, oz1) in nw_e_1f_ops[1:]:
        glz.window_v(11.86, ov0, ov1, oz0, oz1, cols=2, rows=1,
                     frame_mat="MRRT_Mullion_Silver", sill_mat="MRRT_Limestone", outward=1, depth=0.14)
    # Recessed East egress door at v=8.40..10.20 (visible in V1/V2!)
    ext.box(11.72, 11.82, 8.44, 10.16, 0.08, 2.42, "MRRT_Mullion_Bronze")

    # North wall (v=32.09..32.435, u=-13.19..11.67) — loading dock + 2F punched windows
    nw_n_2f_ops = [(uc - 0.72, uc + 0.72, 5.45, 7.90) for uc in (-10.2, -6.2, -2.2, 1.8, 5.8, 9.4)]
    nw_n_1f_ops = [(-10.20, -7.20, 0.90, 3.65), (-6.40, -3.40, 0.90, 3.65), (7.80, 9.60, 0.08, 2.45)]
    ext.wall_u(-13.19, 11.67, 32.09, 32.435, Z0, 0.88, "MRRT_Limestone", openings=[(7.80, 9.60, 0.08, 0.88)])
    ext.wall_u(-13.19, 11.67, 32.09, 32.435, 0.884, 4.46, "MRRT_Brick_Red", openings=nw_n_1f_ops)
    ext.box(-13.21, 11.61, 32.07, 32.47, 4.464, 4.68, "MRRT_Limestone")
    ext.wall_u(-13.19, 11.67, 32.09, 32.435, 4.684, 9.12, "MRRT_Brick_Red", openings=nw_n_2f_ops)
    ext.box(-13.25, 11.61, 32.03, 32.50, 9.124, 9.26, "MRRT_Limestone")
    for (ou0, ou1, oz0, oz1) in nw_n_2f_ops:
        glz.window_u(ou0, ou1, 32.26, oz0, oz1, cols=2, rows=2,
                     frame_mat="MRRT_Mullion_Silver", sill_mat="MRRT_Limestone", outward=1, depth=0.14)
    # Loading Dock concrete platform, dual sectional overhead doors, canopy, bollards
    ext.box(-10.60, -3.00, 32.44, 33.40, 0.00, 0.88, "MRRT_Concrete_Dock")
    for du0, du1 in ((-10.16, -7.24), (-6.36, -3.44)):
        ext.box(du0, du1, 32.16, 32.26, 0.92, 3.62, "MRRT_Alum_Panel_Pale")
        for sz in (1.45, 2.00, 2.55, 3.10):
            ext.box(du0 + 0.04, du1 - 0.04, 32.264, 32.29, sz - 0.02, sz + 0.02, "MRRT_Dark_Louver")
    ext.box(-10.60, -3.00, 32.44, 33.85, 3.92, 4.10, "MRRT_Mullion_Bronze")  # Dock steel canopy
    for bu in (-10.45, -6.80, -3.15):
        ext.cylinder(bu, 33.65, 0.00, 1.05, 0.09, "MRRT_Bollard_Yellow", segs=12)
    # Framed multi-blade horizontal mechanical intake louver grille (per EXT-2!) & North egress door
    ext.box(1.16, 4.64, 32.44, 32.54, 1.56, 1.66, "MRRT_Mullion_Bronze")
    ext.box(1.16, 4.64, 32.44, 32.54, 3.34, 3.44, "MRRT_Mullion_Bronze")
    ext.box(1.16, 1.26, 32.44, 32.54, 1.664, 3.336, "MRRT_Mullion_Bronze")
    ext.box(4.54, 4.64, 32.44, 32.54, 1.664, 3.336, "MRRT_Mullion_Bronze")
    ext.box(1.264, 4.536, 32.44, 32.47, 1.664, 3.336, "MRRT_Black_Metal")
    for li in range(9):
        lz = 1.76 + li * 0.18
        ext.box(1.264, 4.536, 32.474, 32.55, lz, lz + 0.06, "MRRT_HVAC_Metal")
    ext.box(7.84, 9.56, 32.18, 32.28, 0.08, 2.42, "MRRT_Mullion_Bronze")

    # North Wing West wall (u=-13.19..-12.85, v=8.15..32.08) — keep windows strictly in North Classroom/Kitchen zone (v>19.5) so Auditorium acoustic wall stays 100% solid!
    nw_w_2f_ops = [(vc - 0.62, vc + 0.62, 5.45, 7.90) for vc in (21.0, 24.0, 27.0, 30.0)]
    nw_w_1f_ops = [(vc - 0.70, vc + 0.70, 2.10, 3.60) for vc in (21.5, 25.8, 29.6)]
    ext.box(-13.19, -12.85, 8.15, 32.08, Z0, 0.88, "MRRT_Limestone")
    ext.wall_v(-13.19, -12.85, 8.15, 32.08, 0.884, 4.46, "MRRT_Brick_Red", openings=nw_w_1f_ops)
    ext.box(-13.23, -12.83, 8.15, 32.02, 4.464, 4.68, "MRRT_Limestone")
    ext.wall_v(-13.19, -12.85, 8.15, 32.08, 4.684, 9.12, "MRRT_Brick_Red", openings=nw_w_2f_ops)
    ext.box(-13.25, -12.79, 8.15, 32.02, 9.124, 9.26, "MRRT_Limestone")
    for (ov0, ov1, oz0, oz1) in nw_w_2f_ops:
        glz.window_v(-13.02, ov0, ov1, oz0, oz1, cols=1, rows=2,
                     frame_mat="MRRT_Mullion_Silver", sill_mat="MRRT_Limestone", outward=-1, depth=0.14)
    for (ov0, ov1, oz0, oz1) in nw_w_1f_ops:
        glz.window_v(-13.02, ov0, ov1, oz0, oz1, cols=2, rows=1,
                     frame_mat="MRRT_Mullion_Silver", sill_mat="MRRT_Limestone", outward=-1, depth=0.14)

    # North Wing flat white TPO roof slab + rooftop kitchen exhaust hoods & makeup-air units (matched to A1!)
    flat.box(-12.84, 11.67, 5.40, 32.08, 8.64, 8.74, "MRRT_Roof_TPO_White")
    # Rooftop kitchen exhaust & mechanical units centered near u=-2..+3, v=19..24 (visible in A1!)
    flat.box(-4.20, -1.20, 19.00, 22.80, 8.744, 10.05, "MRRT_HVAC_Metal")
    flat.box(-4.00, -1.40, 22.804, 22.90, 9.00, 9.85, "MRRT_Dark_Louver")
    flat.box(0.80, 2.20, 20.50, 22.10, 8.744, 9.75, "MRRT_HVAC_Metal")
    flat.box(2.80, 4.20, 20.50, 22.10, 8.744, 9.75, "MRRT_HVAC_Metal")

    # =========================================================================
    # 8. TERRACOTTA STANDING-SEAM PERIMETER HIPPED ROOF + CANTILEVERED SOFFIT
    #    + RECESSED CENTRAL WHITE TPO ROOF WELL & HVAC (Matched to V1/V2 & A1!)
    # =========================================================================
    # Outer eave bounds & inner roof-well curb bounds (measured directly from A1/A2!)
    eu0, eu1 = -15.30, 19.65
    ev0, ev1 = -32.85, 6.10
    iu0, iu1 = -8.60, 13.40
    iv0, iv1 = -26.50, 0.15

    # Deep pale warm cantilevered soffit perimeter ring (z=Z_EAVE-0.02 .. Z_EAVE+0.04)
    roof.box(eu0, eu1, ev0, iv0, Z_EAVE - 0.02, Z_EAVE + 0.04, "MRRT_Soffit_Warm")
    roof.box(eu0, eu1, iv1, ev1, Z_EAVE - 0.02, Z_EAVE + 0.04, "MRRT_Soffit_Warm")
    roof.box(eu0, iu0, iv0 + 0.004, iv1 - 0.004, Z_EAVE - 0.02, Z_EAVE + 0.04, "MRRT_Soffit_Warm")
    roof.box(iu1, eu1, iv0 + 0.004, iv1 - 0.004, Z_EAVE - 0.02, Z_EAVE + 0.04, "MRRT_Soffit_Warm")

    # Exposed projecting structural soffit beams / cantilevered rafters under the deep eave (matched to V1/V2/V3!)
    for ru in [u for u in range(-14, 19, 2)]:
        roof.box(ru - 0.06, ru + 0.06, ev0 + 0.10, -31.82, Z_EAVE - 0.24, Z_EAVE - 0.024, "MRRT_Alum_Panel_Pale")
        roof.box(ru - 0.06, ru + 0.06, 5.26, ev1 - 0.10, Z_EAVE - 0.24, Z_EAVE - 0.024, "MRRT_Alum_Panel_Pale")
    for rv in [v for v in range(-31, 6, 2)]:
        roof.box(18.82, eu1 - 0.10, rv - 0.06, rv + 0.06, Z_EAVE - 0.24, Z_EAVE - 0.024, "MRRT_Alum_Panel_Pale")
        roof.box(eu0 + 0.10, -14.26, rv - 0.06, rv + 0.06, Z_EAVE - 0.24, Z_EAVE - 0.024, "MRRT_Alum_Panel_Pale")

    # Terracotta perimeter eave fascia / gutter trim band (z=Z_EAVE-0.06..Z_EAVE+0.26)
    f_t = 0.14
    roof.box(eu0 - f_t, eu1 + f_t, ev0 - f_t, ev0, Z_EAVE - 0.06, Z_EAVE + 0.24, "MRRT_Terracotta_Roof")
    roof.box(eu0 - f_t, eu1 + f_t, ev1, ev1 + f_t, Z_EAVE - 0.06, Z_EAVE + 0.24, "MRRT_Terracotta_Roof")
    roof.box(eu0 - f_t, eu0, ev0 + 0.004, ev1 - 0.004, Z_EAVE - 0.06, Z_EAVE + 0.24, "MRRT_Terracotta_Roof")
    roof.box(eu1, eu1 + f_t, ev0 + 0.004, ev1 - 0.004, Z_EAVE - 0.06, Z_EAVE + 0.24, "MRRT_Terracotta_Roof")

    # 4 Sloped Terracotta Hip Aprons (outer eave at z=Z_EAVE+0.22 -> inner ridge curb at z=Z_RIDGE)
    ze = Z_EAVE + 0.22
    zr = Z_RIDGE
    # South slope
    roof.quad((eu0, ev0, ze), (eu1, ev0, ze), (iu1, iv0, zr), (iu0, iv0, zr), "MRRT_Terracotta_Roof")
    # North slope
    roof.quad((eu1, ev1, ze), (eu0, ev1, ze), (iu0, iv1, zr), (iu1, iv1, zr), "MRRT_Terracotta_Roof")
    # East slope
    roof.quad((eu1, ev0, ze), (eu1, ev1, ze), (iu1, iv1, zr), (iu1, iv0, zr), "MRRT_Terracotta_Roof")
    # West slope
    roof.quad((eu0, ev1, ze), (eu0, ev0, ze), (iu0, iv0, zr), (iu0, iv1, zr), "MRRT_Terracotta_Roof")

    # Physical 3D standing-seam ribs on all 4 terracotta hip slopes (spaced every 0.72 m!)
    def add_seam_rib(p_bot, p_top):
        # Small raised triangular/rectangular ridge cap standing 0.045 m proud of roof slope
        u0, v0, z0 = p_bot
        u1, v1, z1 = p_top
        du, dv = u1 - u0, v1 - v0
        L = math.hypot(du, dv)
        if L < 0.2:
            return
        px, py = -dv / L * 0.022, du / L * 0.022
        dz = 0.045
        roof.quad((u0 - px, v0 - py, z0 + dz), (u0 + px, v0 + py, z0 + dz),
                  (u1 + px, v1 + py, z1 + dz), (u1 - px, v1 - py, z1 + dz), "MRRT_Terracotta_Roof")
        roof.quad((u0 + px, v0 + py, z0 + 0.004), (u1 + px, v1 + py, z1 + 0.004),
                  (u1 + px, v1 + py, z1 + dz), (u0 + px, v0 + py, z0 + dz), "MRRT_Terracotta_Roof")
        roof.quad((u1 - px, v1 - py, z1 + 0.004), (u0 - px, v0 - py, z0 + 0.004),
                  (u0 - px, v0 - py, z0 + dz), (u1 - px, v1 - py, z1 + dz), "MRRT_Terracotta_Roof")

    # South & North slope standing seams
    n_u = int((eu1 - eu0) / 0.75)
    for i in range(1, n_u):
        u = eu0 + (eu1 - eu0) * i / n_u
        # South slope: clip against SW and SE hip lines
        if iu0 <= u <= iu1:
            add_seam_rib((u, ev0, ze), (u, iv0, zr))
            add_seam_rib((u, ev1, ze), (u, iv1, zr))
        elif u < iu0:
            t = (u - eu0) / (iu0 - eu0)
            add_seam_rib((u, ev0, ze), (u, ev0 + t * (iv0 - ev0), ze + t * (zr - ze)))
            add_seam_rib((u, ev1, ze), (u, ev1 + t * (iv1 - ev1), ze + t * (zr - ze)))
        else:
            t = (eu1 - u) / (eu1 - iu1)
            add_seam_rib((u, ev0, ze), (u, ev0 + t * (iv0 - ev0), ze + t * (zr - ze)))
            add_seam_rib((u, ev1, ze), (u, ev1 + t * (iv1 - ev1), ze + t * (zr - ze)))
    # East & West slope standing seams
    n_v = int((ev1 - ev0) / 0.75)
    for i in range(1, n_v):
        v = ev0 + (ev1 - ev0) * i / n_v
        if iv0 <= v <= iv1:
            add_seam_rib((eu1, v, ze), (iu1, v, zr))
            add_seam_rib((eu0, v, ze), (iu0, v, zr))
        elif v < iv0:
            t = (v - ev0) / (iv0 - ev0)
            add_seam_rib((eu1, v, ze), (eu1 + t * (iu1 - eu1), v, ze + t * (zr - ze)))
            add_seam_rib((eu0, v, ze), (eu0 + t * (iu0 - eu0), v, ze + t * (zr - ze)))
        else:
            t = (ev1 - v) / (ev1 - iv1)
            add_seam_rib((eu1, v, ze), (eu1 + t * (iu1 - eu1), v, ze + t * (zr - ze)))
            add_seam_rib((eu0, v, ze), (eu0 + t * (iu0 - eu0), v, ze + t * (zr - ze)))
    # 4 Prominent Diagonal Hip Ridge Caps
    for pb, pt in (
        ((eu0, ev0, ze), (iu0, iv0, zr)),
        ((eu1, ev0, ze), (iu1, iv0, zr)),
        ((eu1, ev1, ze), (iu1, iv1, zr)),
        ((eu0, ev1, ze), (iu0, iv1, zr)),
    ):
        add_seam_rib(pb, pt)

    # Inner Roof Well Parapet Walls & Coping Curb (closing the hip ridge down to the flat well at z=9.85!)
    w_t = 0.24
    flat.box(iu0, iu1, iv0, iv0 + w_t, 9.85, zr + 0.06, "MRRT_Alum_Panel_Pale")
    flat.box(iu0, iu1, iv1 - w_t, iv1, 9.85, zr + 0.06, "MRRT_Alum_Panel_Pale")
    flat.box(iu0, iu0 + w_t, iv0 + w_t + 0.004, iv1 - w_t - 0.004, 9.85, zr + 0.06, "MRRT_Alum_Panel_Pale")
    flat.box(iu1 - w_t, iu1, iv0 + w_t + 0.004, iv1 - w_t - 0.004, 9.85, zr + 0.06, "MRRT_Alum_Panel_Pale")
    # Flat recessed white TPO central roof well floor (z=9.78..9.85)
    flat.box(iu0 + w_t + 0.004, iu1 - w_t - 0.004, iv0 + w_t + 0.004, iv1 - w_t - 0.004, 9.78, 9.85, "MRRT_Roof_TPO_White")
    # Central Roof Well Rooftop Mechanical / HVAC Equipment (matched directly to A1 aerial!)
    for mu in (-4.8, -3.2, -1.6):
        flat.box(mu - 0.55, mu + 0.55, -13.20, -9.20, 9.854, 11.15, "MRRT_HVAC_Metal")
        flat.box(mu - 0.45, mu + 0.45, -9.196, -9.12, 10.10, 10.95, "MRRT_Dark_Louver")
    flat.box(7.80, 9.90, -12.60, -9.80, 9.854, 11.05, "MRRT_HVAC_Metal")
    # NW mechanical louver box & North apron recessed exhaust well (visible in A1!)
    flat.box(-6.80, -2.20, -1.60, -0.10, 9.854, 11.45, "MRRT_HVAC_Metal")
    flat.box(-5.20, -1.20, 1.40, 4.40, 10.60, 11.18, "MRRT_Dark_Louver")

    for mb in (ext, glz, roof, flat):
        mb.build_object(col)


# ---------------------------------------------------------------------------
# Walkable Multi-Floor Interior (Matched to CSO I4, I5, I6, I7, I9, I10)
# ---------------------------------------------------------------------------
def _loc_uv(uc, vc, du, dv, yaw_deg):
    rad = math.radians(yaw_deg)
    c, s = math.cos(rad), math.sin(rad)
    return (uc + du * c - dv * s, vc + du * s + dv * c)


def add_chair_bentwood(mb, uc, vc, z, yaw_deg=0.0, seat_mat="MRRT_Wood_Espresso", leg_mat="MRRT_Chrome"):
    """Sculpted Atrium & Bistro bentwood chair: splayed tubular legs, contoured seat, curved 3-panel shell back."""
    # 4 splayed tubular legs (narrower under seat, wider at floor!)
    for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p0 = (*_loc_uv(uc, vc, su * 0.21, sv * 0.21, yaw_deg), z + 0.004)
        p1 = (*_loc_uv(uc, vc, su * 0.14, sv * 0.14, yaw_deg), z + 0.435)
        mb.strut(p0, p1, 0.012, leg_mat, segs=8)
    # Under-seat steel frame rails
    mb.rot_box(uc, vc, -0.15, 0.15, -0.15, 0.15, z + 0.425, z + 0.445, yaw_deg, "MRRT_Black_Metal")
    # Contoured bentwood seat pan + tapered waterfall front edge
    mb.rot_box(uc, vc, -0.20, 0.20, -0.19, 0.17, z + 0.446, z + 0.474, yaw_deg, seat_mat, taper_u=0.01)
    mb.rot_box(uc, vc, -0.19, 0.19, 0.17, 0.215, z + 0.436, z + 0.468, yaw_deg, seat_mat, tilt_dv=-0.01)
    # Curved twin chrome spine posts leaning gently backward
    for su in (-0.11, 0.11):
        p0 = (*_loc_uv(uc, vc, su, -0.16, yaw_deg), z + 0.46)
        p1 = (*_loc_uv(uc, vc, su * 1.05, -0.225, yaw_deg), z + 0.72)
        mb.strut(p0, p1, 0.011, leg_mat, segs=8)
    # 3-segment curved wraparound bentwood backrest shell (center + angled forward-curving wings!)
    mb.rot_box(uc, vc, -0.13, 0.13, -0.22, -0.195, z + 0.56, z + 0.85, yaw_deg, seat_mat, tilt_dv=-0.045, taper_u=-0.015)
    for side in (-1, 1):
        wu, wv = _loc_uv(uc, vc, side * 0.175, -0.185, yaw_deg)
        mb.rot_box(wu, wv, -0.065, 0.065, -0.013, 0.013, z + 0.57, z + 0.84, yaw_deg - side * 24.0,
                   seat_mat, tilt_dv=-0.04)


def add_cafe_bucket_chair(mb, uc, vc, z, yaw_deg=0.0, shell_mat="MRRT_Chair_Red_Cafe"):
    """Molded glossy Lavazza wraparound bucket chair on splayed Eiffel chrome wire legs (CSO I9!)."""
    for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p0 = (*_loc_uv(uc, vc, su * 0.22, sv * 0.22, yaw_deg), z + 0.004)
        p1 = (*_loc_uv(uc, vc, su * 0.13, sv * 0.13, yaw_deg), z + 0.43)
        mb.strut(p0, p1, 0.010, "MRRT_Chrome", segs=8)
    # Cross wire Eiffel braces (staggered vertically like real welded Eiffel wire frames!)
    mb.strut((*_loc_uv(uc, vc, -0.18, -0.18, yaw_deg), z + 0.205),
             (*_loc_uv(uc, vc, 0.18, 0.18, yaw_deg), z + 0.205), 0.006, "MRRT_Chrome", segs=6)
    mb.strut((*_loc_uv(uc, vc, 0.18, -0.18, yaw_deg), z + 0.228),
             (*_loc_uv(uc, vc, -0.18, 0.18, yaw_deg), z + 0.228), 0.006, "MRRT_Chrome", segs=6)
    # Contoured bucket seat + curved side hip bolsters + reclined wraparound shell back
    mb.rot_box(uc, vc, -0.20, 0.20, -0.19, 0.18, z + 0.432, z + 0.466, yaw_deg, shell_mat, taper_u=0.015)
    mb.rot_box(uc, vc, -0.18, 0.18, 0.18, 0.22, z + 0.422, z + 0.458, yaw_deg, shell_mat)
    # Reclined curved back shell + swept lower side wraparound wings (strictly disjoint Z bases!)
    mb.rot_box(uc, vc, -0.15, 0.15, -0.205, -0.175, z + 0.468, z + 0.81, yaw_deg, shell_mat, tilt_dv=-0.065, taper_u=-0.02)
    for side in (-1, 1):
        wu, wv = _loc_uv(uc, vc, side * 0.195, -0.135, yaw_deg)
        mb.rot_box(wu, wv, -0.075, 0.075, -0.016, 0.016, z + 0.474, z + 0.77, yaw_deg - side * 38.0,
                   shell_mat, tilt_dv=-0.05)
        au, av = _loc_uv(uc, vc, side * 0.215, 0.02, yaw_deg)
        mb.rot_box(au, av, -0.016, 0.016, -0.11, 0.11, z + 0.480, z + 0.62, yaw_deg, shell_mat, tilt_dv=-0.04)


def add_swivel_chair(mb, uc, vc, z, yaw_deg=0.0, mesh_mat="MRRT_Chair_Mesh_Gray", base_mat="MRRT_Chrome"):
    """Ergonomic 5-star caster swivel task/conference chair (CSO I5 & I6!)."""
    # 5-star radial caster base + wheel casters
    for i in range(5):
        ang = math.radians(yaw_deg + i * 72.0)
        eu = uc + 0.28 * math.cos(ang)
        ev = vc + 0.28 * math.sin(ang)
        mb.strut((uc, vc, z + 0.095), (eu, ev, z + 0.055), 0.014, base_mat, segs=6)
        mb.cylinder(eu, ev, z + 0.004, z + 0.050, 0.024, "MRRT_Black_Metal", segs=8)
    # Central pneumatic gas-lift column & tilt mechanism
    mb.cylinder(uc, vc, z + 0.08, z + 0.43, 0.026, "MRRT_Black_Metal", segs=10)
    mb.rot_box(uc, vc, -0.10, 0.10, -0.12, 0.10, z + 0.41, z + 0.445, yaw_deg, "MRRT_Black_Metal")
    # Contoured waterfall upholstered seat cushion
    mb.rot_box(uc, vc, -0.23, 0.23, -0.21, 0.19, z + 0.448, z + 0.495, yaw_deg, "MRRT_Black_Metal", taper_u=0.01)
    mb.rot_box(uc, vc, -0.22, 0.22, -0.20, 0.18, z + 0.496, z + 0.516, yaw_deg, mesh_mat, taper_u=0.015)
    mb.rot_box(uc, vc, -0.21, 0.21, 0.18, 0.225, z + 0.468, z + 0.506, yaw_deg, mesh_mat)
    # Curved lumbar spine bracket + framed gray mesh backrest
    mb.strut((*_loc_uv(uc, vc, 0.0, -0.14, yaw_deg), z + 0.43),
             (*_loc_uv(uc, vc, 0.0, -0.24, yaw_deg), z + 0.62), 0.018, "MRRT_Black_Metal", segs=8)
    mb.rot_box(uc, vc, -0.215, 0.215, -0.24, -0.215, z + 0.56, z + 0.94, yaw_deg, mesh_mat, tilt_dv=-0.06, taper_u=0.015)
    # Slim curved outer backrest frame rails
    for side in (-1, 1):
        p0 = (*_loc_uv(uc, vc, side * 0.215, -0.228, yaw_deg), z + 0.56)
        p1 = (*_loc_uv(uc, vc, side * 0.200, -0.288, yaw_deg), z + 0.94)
        mb.strut(p0, p1, 0.013, "MRRT_Black_Metal", segs=6)
        # Curved L-shaped armrests
        a0 = (*_loc_uv(uc, vc, side * 0.24, -0.03, yaw_deg), z + 0.47)
        a1 = (*_loc_uv(uc, vc, side * 0.255, -0.03, yaw_deg), z + 0.66)
        mb.strut(a0, a1, 0.012, "MRRT_Black_Metal", segs=6)
        mb.rot_box(uc, vc, side * 0.23 - 0.025, side * 0.23 + 0.025, -0.14, 0.14, z + 0.66, z + 0.688,
                   yaw_deg, "MRRT_Black_Metal")


def add_dining_chair_jpr(mb, uc, vc, z, yaw_deg=0.0):
    """Fine-dining John Purdue Room walnut & upholstered tan chair (CSO I7!)."""
    # 4 tapered walnut legs (rear legs gently splayed back)
    for su in (-1, 1):
        mb.strut((*_loc_uv(uc, vc, su * 0.20, 0.19, yaw_deg), z + 0.004),
                 (*_loc_uv(uc, vc, su * 0.18, 0.17, yaw_deg), z + 0.44), 0.018, "MRRT_Wood_Walnut", segs=8)
        mb.strut((*_loc_uv(uc, vc, su * 0.20, -0.23, yaw_deg), z + 0.004),
                 (*_loc_uv(uc, vc, su * 0.18, -0.18, yaw_deg), z + 0.44), 0.018, "MRRT_Wood_Walnut", segs=8)
        # Rear walnut stiles sweeping gracefully up to top crest rail
        mb.strut((*_loc_uv(uc, vc, su * 0.18, -0.18, yaw_deg), z + 0.44),
                 (*_loc_uv(uc, vc, su * 0.17, -0.255, yaw_deg), z + 0.89), 0.016, "MRRT_Wood_Walnut", segs=8)
    # Slim walnut seat apron + plush rounded tan upholstered seat cushion
    mb.rot_box(uc, vc, -0.21, 0.21, -0.19, 0.19, z + 0.415, z + 0.455, yaw_deg, "MRRT_Wood_Walnut")
    mb.rot_box(uc, vc, -0.215, 0.215, -0.195, 0.205, z + 0.456, z + 0.505, yaw_deg, "MRRT_Chair_Tan", taper_u=0.012)
    # Reclined upholstered tan cushioned backrest + top walnut crest rail
    mb.rot_box(uc, vc, -0.165, 0.165, -0.215, -0.175, z + 0.56, z + 0.87, yaw_deg, "MRRT_Chair_Tan", tilt_dv=-0.065)
    mb.rot_box(uc, vc, -0.185, 0.185, -0.275, -0.235, z + 0.865, z + 0.905, yaw_deg, "MRRT_Wood_Walnut")


def add_chair(mb, uc, vc, z, yaw_deg=0.0, seat_mat="MRRT_Wood_Espresso", leg_mat="MRRT_Chrome"):
    """Dispatch cleanly to sculpted chair family based on material."""
    if seat_mat in ("MRRT_Chair_Red_Cafe", "MRRT_Chair_White_Cafe"):
        add_cafe_bucket_chair(mb, uc, vc, z, yaw_deg, shell_mat=seat_mat)
    elif seat_mat == "MRRT_Chair_Mesh_Gray":
        add_swivel_chair(mb, uc, vc, z, yaw_deg, mesh_mat=seat_mat, base_mat=leg_mat)
    elif seat_mat == "MRRT_Chair_Tan":
        add_dining_chair_jpr(mb, uc, vc, z, yaw_deg)
    else:
        add_chair_bentwood(mb, uc, vc, z, yaw_deg, seat_mat=seat_mat, leg_mat=leg_mat)


def add_lounge_armchair(mb, uc, vc, z, facing="N"):
    """Sculpted Atrium terracotta-orange lounge armchair w/ rounded sky-blue seat cushion & sloped arms (CSO I10!)."""
    yaw_map = {"N": 0.0, "S": 180.0, "E": -90.0, "W": 90.0}
    yaw = yaw_map.get(facing, 0.0)
    # 4 splayed tapered chrome cylinder legs
    for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p0 = (*_loc_uv(uc, vc, su * 0.36, sv * 0.34, yaw), z + 0.004)
        p1 = (*_loc_uv(uc, vc, su * 0.31, sv * 0.29, yaw), z + 0.14)
        mb.strut(p0, p1, 0.018, "MRRT_Chrome", segs=8)
    # Tapered terracotta lower chassis deck (floating cleanly off floor on chrome legs)
    mb.rot_box(uc, vc, -0.39, 0.39, -0.36, 0.36, z + 0.135, z + 0.265, yaw, "MRRT_Fabric_Terracotta", taper_u=-0.02)
    # Plush sky-blue seat cushion (multi-layer rounded crown + soft front bullnose, strictly disjoint from back/arms!)
    mb.rot_box(uc, vc, -0.285, 0.285, -0.212, 0.326, z + 0.268, z + 0.405, yaw, "MRRT_Fabric_SkyBlue", taper_u=0.01)
    mb.rot_box(uc, vc, -0.265, 0.265, -0.19, 0.312, z + 0.408, z + 0.442, yaw, "MRRT_Fabric_SkyBlue", taper_u=0.018)
    mb.rot_box(uc, vc, -0.27, 0.27, 0.330, 0.370, z + 0.285, z + 0.415, yaw, "MRRT_Fabric_SkyBlue", tilt_dv=-0.015)
    # Reclined sculpted terracotta backrest (gently angled back 13 deg + rounded top crest bolster!)
    mb.rot_box(uc, vc, -0.39, 0.39, -0.360, -0.220, z + 0.274, z + 0.74, yaw,
               "MRRT_Fabric_Terracotta", tilt_dv=-0.10, taper_u=0.015)
    mb.rot_box(uc, vc, -0.365, 0.365, -0.450, -0.315, z + 0.744, z + 0.835, yaw,
               "MRRT_Fabric_Terracotta", tilt_dv=-0.02, taper_u=0.03)
    # Contoured sloped armrests w/ chamfered top pads (strictly clear of seat cushion & backrest)
    for side in (-1, 1):
        u0 = side * 0.355 - 0.060
        u1 = side * 0.355 + 0.060
        mb.rot_box(uc, vc, u0, u1, -0.212, 0.33, z + 0.280, z + 0.56, yaw, "MRRT_Fabric_Terracotta", tilt_dv=-0.03)
        mb.rot_box(uc, vc, u0 + 0.01, u1 - 0.01, -0.22, 0.31, z + 0.564, z + 0.615, yaw,
                   "MRRT_Fabric_Terracotta", tilt_dv=-0.02, taper_u=0.012)


def add_potted_plant(mb, uc, vc, z, scale=1.0):
    """Architectural indoor ficus/palm planter in tapered ceramic pot."""
    r = 0.26 * scale
    h = 0.50 * scale
    mb.frustum(uc, vc, z + 0.004, z + h, r * 0.78, r, "MRRT_Porcelain_White", segs=16)
    mb.cylinder(uc, vc, z + h - 0.03, z + h + 0.005, r * 0.88, "MRRT_Wood_Espresso", segs=14)
    # Multi-stem woody trunk
    for du, dv, ht in ((0.0, 0.0, 1.35), (-0.06, 0.05, 1.15), (0.07, -0.04, 1.22)):
        mb.strut((uc, vc, z + h), (uc + du * scale, vc + dv * scale, z + ht * scale), 0.018 * scale, "MRRT_Wood_Walnut", segs=6)
    # Layered leafy canopy fronds
    leaves = [
        (0.0, 0.0, 1.48, 0.30, 0.26), (-0.22, 0.14, 1.28, 0.26, 0.22), (0.24, -0.10, 1.32, 0.26, 0.22),
        (-0.14, -0.22, 1.18, 0.24, 0.20), (0.18, 0.20, 1.22, 0.24, 0.20), (0.04, -0.06, 1.62, 0.22, 0.18),
    ]
    for du, dv, lz, rad, lh in leaves:
        mb.frustum(uc + du * scale, vc + dv * scale, z + (lz - lh * 0.5) * scale, z + (lz + lh * 0.5) * scale,
                   rad * scale * 0.6, rad * scale, "MRRT_Plant_Leaf", segs=10)


def add_craftsman_column(mb, uc, vc, z0, z1, size=0.66):
    """Walnut-paneled Marriott Hall structural column w/ slatted Craftsman wood capital (I4/I7/I10)."""
    hs = size * 0.5
    mb.box(uc - hs - 0.02, uc + hs + 0.02, vc - hs - 0.02, vc + hs + 0.02, z0 + 0.004, z0 + 0.14, "MRRT_Tile_Charcoal")
    mb.box(uc - hs, uc + hs, vc - hs, vc + hs, z0 + 0.144, z1 - 0.68, "MRRT_Wood_Walnut")
    # Slatted Craftsman capital collar
    mb.box(uc - hs - 0.04, uc + hs + 0.04, vc - hs - 0.04, vc + hs + 0.04, z1 - 0.676, z1 - 0.60, "MRRT_Wood_Walnut")
    mb.box(uc - hs - 0.02, uc + hs + 0.02, vc - hs - 0.02, vc + hs + 0.02, z1 - 0.596, z1 - 0.14, "MRRT_Wood_Walnut")
    mb.box(uc - hs - 0.06, uc + hs + 0.06, vc - hs - 0.06, vc + hs + 0.06, z1 - 0.136, z1 - 0.004, "MRRT_Wood_Walnut")
    # Vertical white/pale Craftsman inlay strips around collar
    for off in (-hs * 0.55, 0.0, hs * 0.55):
        mb.box(uc + off - 0.025, uc + off + 0.025, vc - hs - 0.032, vc - hs - 0.022, z1 - 0.56, z1 - 0.18, "MRRT_Drywall_White")
        mb.box(uc + off - 0.025, uc + off + 0.025, vc + hs + 0.022, vc + hs + 0.032, z1 - 0.56, z1 - 0.18, "MRRT_Drywall_White")
        mb.box(uc - hs - 0.032, uc - hs - 0.022, vc + off - 0.025, vc + off + 0.025, z1 - 0.56, z1 - 0.18, "MRRT_Drywall_White")
        mb.box(uc + hs + 0.022, uc + hs + 0.032, vc + off - 0.025, vc + off + 0.025, z1 - 0.56, z1 - 0.18, "MRRT_Drywall_White")


def add_pendant_cluster(mb, uc, vc, z_ceil, drop=2.2):
    """Signature Atrium staggered vertical white translucent cylindrical tube pendant cluster (CSO I6/I10!)."""
    offsets = [(0.0, 0.0, 0.0, 1.35), (-0.28, 0.16, 0.35, 1.10), (0.26, -0.18, 0.20, 1.20),
               (-0.14, -0.26, 0.55, 0.95), (0.22, 0.24, 0.45, 1.00)]
    for du, dv, dz, h in offsets:
        zt = z_ceil - drop - dz
        zb = zt - h
        # Thin suspension cable
        mb.cylinder(uc + du, vc + dv, zt + 0.004, z_ceil - 0.01, 0.006, "MRRT_Chrome", segs=8)
        # Glowing frosted glass tube
        mb.cylinder(uc + du, vc + dv, zb, zt, 0.058, "MRRT_Pendant_Glow", segs=14)


def build_interior_core_and_f1(col):
    st = MeshBuilder("MRRT_Interior_Structure")
    atr = MeshBuilder("MRRT_Interior_Atrium")
    jpr = MeshBuilder("MRRT_Interior_JohnPurdueRoom")

    # =========================================================================
    # 1. FLOOR 1 SLABS (Strictly disjoint zone-by-zone, Z = 0.004 .. Z_F1=0.06)
    # =========================================================================
    ZF0 = 0.004
    # South Lounge Carpeted Zone (u=-10.1..+12.2, v=-30.60..-24.4)
    st.box(-10.12, 12.24, -30.60, -24.40, ZF0, Z_F1, "MRRT_Carpet_Atrium")
    # Pale stone border strip separating carpet & tile (v=-24.39..-23.50)
    st.box(-10.12, 12.24, -24.396, -23.50, ZF0, Z_F1, "MRRT_Tile_Pale_Border")
    # Central Atrium Charcoal Porcelain Floor (u=-10.12..+12.24, v=-23.49..-9.80)
    st.box(-10.12, 12.24, -23.496, -9.80, ZF0, Z_F1, "MRRT_Tile_Charcoal")
    # Lavazza Corner Floor (u=12.244..17.60, v=-24.28..-17.62)
    st.box(12.244, 17.60, -24.28, -17.62, ZF0, Z_F1, "MRRT_Tile_Charcoal")
    # East Corridor & 1F Offices Floor (u=12.244..18.72, v=-17.24..4.74)
    st.box(12.244, 18.72, -17.24, 4.74, ZF0, Z_F1, "MRRT_Tile_Charcoal")
    # Elevator/Restroom/Central Transition Floor (u=5.50..12.24, v=-9.79..4.74)
    st.box(5.50, 12.24, -9.796, 4.74, ZF0, Z_F1, "MRRT_Tile_Restroom")
    # Boiler Bistro & Back-of-House Prep Floor (u=-10.12..5.49, v=-9.79..4.74)
    st.box(-10.12, 5.496, -9.796, 4.74, ZF0, Z_F1, "MRRT_Tile_Quarry")
    # John Purdue Room Honey-Oak Hardwood Floor (u=-18.88..-10.13, v=-25.92..-10.20)
    st.box(-18.88, -10.13, -25.92, -10.20, ZF0, Z_F1, "MRRT_Wood_Oak_Floor")
    # West Commercial Production Kitchen Quarry Tile (strictly clear of North Wing!)
    st.box(-18.88, -10.13, -10.196, 4.74, ZF0, Z_F1, "MRRT_Tile_Quarry")
    st.box(-18.88, -12.86, 4.744, 7.78, ZF0, Z_F1, "MRRT_Tile_Quarry")
    # North Wing Floor 1: Culinary Demo Auditorium (v=4.75..18.80) + Production Kitchen/Dock (v=18.81..32.06)
    st.box(-12.82, 11.65, 4.75, 18.80, ZF0, Z_F1, "MRRT_Carpet_Striped")
    st.box(-12.82, 11.65, 18.804, 32.06, ZF0, Z_F1, "MRRT_Tile_Quarry")

    # =========================================================================
    # 2. FLOOR 1 CEILINGS & FLOOR 2 STRUCTURAL SLAB (Z=4.34..4.76)
    #    Note: Leave 2-story Atrium void OPEN at (u=-2.6..+18.1, v=-30.8..-21.2)
    #          and 2-story Culinary Demo Auditorium OPEN at (u=-12.6..+11.4, v=5.0..18.6)!
    # =========================================================================
    # F1 Ceiling + F2 Floor Slab over Boiler Bistro / West Atrium / Central Core (u=-13.48..+18.60, v=-21.18..+4.74)
    # Exclude Monumental Stairwell opening at (u=1.60..6.00, v=-14.80..-8.60)
    def add_f2_slab_zone(u0, u1, v0, v1, floor_mat="MRRT_Carpet_Striped", ceil_mat="MRRT_Ceiling_ACT"):
        st.box(u0, u1, v0, v1, Z_F1_CEIL, Z_F1_CEIL + 0.05, ceil_mat)
        st.box(u0, u1, v0, v1, Z_F1_CEIL + 0.054, Z_F2 - 0.054, "MRRT_Drywall_White")
        st.box(u0, u1, v0, v1, Z_F2 - 0.05, Z_F2, floor_mat)

    # South-West 2F zone strictly inside enclosed SW wall (u=-10.48..-2.62 for v<-26.28, u=-13.48..-2.62 for v>=-26.28!)
    add_f2_slab_zone(-10.48, -2.62, -30.78, -26.28, "MRRT_Carpet_Striped")
    add_f2_slab_zone(-13.48, -2.62, -26.276, -21.20, "MRRT_Carpet_Striped")
    # Mid-South 2F zone west of stair (u=-13.48..1.58, v=-21.18..-8.58)
    add_f2_slab_zone(-13.48, 1.58, -21.18, -8.58, "MRRT_Carpet_Striped")
    # Mid-South 2F zone east of stair (u=6.02..18.18, v=-21.18..-8.58) — includes 2F Conference & East Classroom 1
    add_f2_slab_zone(6.02, 18.18, -21.18, -8.58, "MRRT_Carpet_Striped")
    # South strip in front of stair (u=1.60..6.00, v=-21.18..-14.82) — 2F Atrium Overlook Balcony!
    add_f2_slab_zone(1.60, 6.00, -21.18, -14.82, "MRRT_Tile_Charcoal")
    # North central 2F zone (strictly clear of NE open loggia at u=12.40..18.48, v=2.20..4.74)
    add_f2_slab_zone(-13.48, 12.38, -8.56, 4.74, "MRRT_Carpet_Striped")
    add_f2_slab_zone(12.39, 18.18, -8.56, 2.18, "MRRT_Carpet_Striped")
    # Lavazza lower wood soffit ceiling over East corner bay (u=12.40..18.18, v=-24.28..-21.20, only F1 partial soffit!)
    atr.box(15.60, 18.18, -24.28, -21.20, 3.68, 3.84, "MRRT_Wood_Walnut")

    # 1-Story West Wing F1 Ceilings (John Purdue Room + West Kitchen — unified white ACT & sealed NE alcove per INT-3!)
    st.box(-18.88, -13.484, -25.92, -10.20, Z_F1_CEIL, 4.68, "MRRT_Ceiling_ACT")
    st.box(-18.88, -13.484, -10.196, 4.74, Z_F1_CEIL, 4.68, "MRRT_Ceiling_ACT")
    st.box(-18.88, -12.85, 4.744, 7.78, Z_F1_CEIL, 4.68, "MRRT_Ceiling_ACT")

    # North Wing 2F Floor Slab (ONLY north of the 2-story Demo Auditorium: v=18.82..32.06!)
    add_f2_slab_zone(-12.82, 11.65, 18.82, 32.06, "MRRT_Carpet_Striped", "MRRT_Ceiling_Grid")

    # FLOOR 2 CEILINGS (strictly inside SW enclosed wall for v<-26.28!)
    st.box(-10.48, 18.18, -30.78, -26.28, Z_F2_CEIL, 9.12, "MRRT_Ceiling_ACT")
    st.box(-13.48, 18.18, -26.276, 4.74, Z_F2_CEIL, 9.12, "MRRT_Ceiling_ACT")
    st.box(-12.82, 11.65, 4.76, 32.06, 8.42, 8.60, "MRRT_Ceiling_ACT")

    # =========================================================================
    # 3. INTERIOR DRYWALL LININGS (Strictly inside exterior walls, punched at windows!)
    # =========================================================================
    # East 1F interior drywall lining along 7-window wall (u=18.66..18.72, v=-17.55..4.70)
    east_lower_v_centers = [-15.50, -12.70, -9.90, -7.10, -4.30, -1.50, 1.30]
    east_ops = [(vc - 0.52, vc + 0.52, 0.92, 3.56) for vc in east_lower_v_centers]
    st.wall_v(18.66, 18.72, -17.55, 4.70, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_White", openings=east_ops)

    # West 1F John Purdue Room warm cream drywall lining + 4-sided window reveals (zero raw brick!)
    west_jpr_ops = [(-25.10, -22.80, 0.90, 3.72), (-21.60, -20.15, 0.90, 3.72),
                    (-16.05, -14.60, 0.90, 3.72), (-13.40, -11.10, 0.90, 3.72)]
    st.wall_v(-18.88, -18.82, -25.88, -10.22, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_Warm", openings=west_jpr_ops)
    for (ov0, ov1, oz0, oz1) in west_jpr_ops:
        st.box(-18.99, -18.884, ov0, ov0 + 0.025, oz0 + 0.014, oz1 - 0.014, "MRRT_Drywall_Warm")
        st.box(-18.99, -18.884, ov1 - 0.025, ov1, oz0 + 0.014, oz1 - 0.014, "MRRT_Drywall_Warm")
        st.box(-18.99, -18.884, ov0 + 0.026, ov1 - 0.026, oz1 - 0.035, oz1 - 0.014, "MRRT_Drywall_Warm")
    # West 1F Production Kitchen hygienic white FRP wall lining + 4-sided FRP window reveals + sealed NE alcove (zero raw brick!)
    west_kit_ops = [(-8.20, -5.80, 2.05, 3.65), (-3.60, -1.20, 2.05, 3.65),
                    (1.00, 3.40, 2.05, 3.65), (5.20, 6.40, 0.08, 2.35)]
    st.wall_v(-18.88, -18.82, -10.18, 7.76, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_White", openings=west_kit_ops)
    for (ov0, ov1, oz0, oz1) in west_kit_ops[:3]:
        st.box(-18.99, -18.884, ov0, ov0 + 0.025, oz0 + 0.022, oz1 - 0.022, "MRRT_Drywall_White")
        st.box(-18.99, -18.884, ov1 - 0.025, ov1, oz0 + 0.022, oz1 - 0.022, "MRRT_Drywall_White")
        st.box(-18.99, -18.884, ov0 + 0.026, ov1 - 0.026, oz0 + 0.022, oz0 + 0.044, "MRRT_Drywall_White")
        st.box(-18.99, -18.884, ov0 + 0.026, ov1 - 0.026, oz1 - 0.044, oz1 - 0.022, "MRRT_Drywall_White")
    st.box(-18.81, -12.86, 7.72, 7.78, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_White")
    st.box(-13.18, -12.84, 4.744, 7.716, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_White")
    # Floor 2 East & West painted knee-wall drywall linings + smooth white interior column casings over Piers E3..E5 (per INT-1!)
    for bv0, bv1 in ((-16.48, -10.82), (-9.68, -4.02), (-2.88, 2.18)):
        st.box(17.90, 17.97, bv0, bv1, Z_F2 + 0.006, 5.192, "MRRT_Drywall_White")
        st.box(17.88, 17.90, bv0, bv1, Z_F2 + 0.006, Z_F2 + 0.11, "MRRT_Black_Metal")
    for pv0, pv1 in ((-17.60, -16.50), (-10.80, -9.70), (-4.00, -2.90)):
        st.box(17.90, 18.17, pv0, pv1, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")
        st.box(17.88, 17.898, pv0, pv1, Z_F2 + 0.006, Z_F2 + 0.11, "MRRT_Black_Metal")
    for bv0, bv1 in ((-25.95, -24.62), (-23.48, -17.62), (-16.48, -10.82), (-9.68, -4.02), (-2.88, 3.78)):
        st.box(-13.49, -13.42, bv0, bv1, Z_F2 + 0.006, 5.432, "MRRT_Drywall_White")
    # South wall of JPR drywall lining (v=-25.92..-25.86)
    south_w1_ops = [(-18.10, -15.30, 0.90, 3.72), (-14.10, -11.40, 0.08, 3.72)]
    st.wall_u(-18.81, -10.54, -25.92, -25.86, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_Warm", openings=south_w1_ops)

    # =========================================================================
    # 4. FLOOR 1 INTERIOR PARTITIONS, RESTROOMS, ELEVATORS & MONUMENTAL STAIR
    # =========================================================================
    # Wall separating John Purdue Room from Atrium / Lounge (u=-10.26..-10.08, v=-25.88..-10.22)
    # Wide double entry doors into JPR from Atrium at v=-23.5..-21.5
    st.wall_v(-10.26, -10.08, -25.88, -10.22, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_Warm",
              openings=[(-23.60, -21.40, Z_F1 + 0.006, 2.55)])
    # Walnut door frame into John Purdue Room (strictly inside opening -23.60..-21.40)
    jpr.box(-10.30, -10.04, -23.596, -23.52, Z_F1 + 0.006, 2.55, "MRRT_Wood_Walnut")
    jpr.box(-10.30, -10.04, -21.48, -21.404, Z_F1 + 0.006, 2.55, "MRRT_Wood_Walnut")
    jpr.box(-10.30, -10.04, -23.596, -21.404, 2.554, 2.65, "MRRT_Wood_Walnut")

    # Wall separating John Purdue Room (South) from Production Kitchen (North) at v=-10.22 (u=-18.82..-10.28)
    # Double kitchen swinging service doors w/ oval porthole windows (matched to CSO I7 right side!)
    st.wall_u(-18.81, -10.28, -10.28, -10.10, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_Warm",
              openings=[(-13.20, -11.40, Z_F1 + 0.006, 2.35)])
    jpr.box(-13.18, -12.32, -10.22, -10.16, Z_F1 + 0.01, 2.32, "MRRT_Wood_Walnut")
    jpr.box(-12.28, -11.42, -10.22, -10.16, Z_F1 + 0.01, 2.32, "MRRT_Wood_Walnut")
    jpr.box(-12.82, -12.56, -10.24, -10.14, 1.35, 1.82, "MRRT_Glass_Clear")  # Oval/rect porthole
    jpr.box(-11.98, -11.72, -10.24, -10.14, 1.35, 1.82, "MRRT_Glass_Clear")

    # East 1F Hospitality Offices / Tasting Lab partitions (u=12.40..18.65, v=-17.50..4.70)
    # Corridor runs along u=10.00..12.38; 3 rooms divided at v=-11.20 and v=-2.80 (strictly clear of all 7 East windows!)
    st.wall_v(12.38, 12.54, -17.50, 4.70, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_White",
              openings=[(-15.0, -13.8, Z_F1 + 0.006, 2.30), (-7.8, -6.6, Z_F1 + 0.006, 2.30), (0.2, 1.4, Z_F1 + 0.006, 2.30)])
    st.box(12.55, 18.65, -11.28, -11.12, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_White")
    st.box(12.55, 18.65, -2.88, -2.72, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_White")
    # Furnishing the 3 East 1F rooms (Tasting Lab, Advising Suite, HTM Collab Room w/ credenzas, monitors & bookshelves!)
    book_mats = ("MRRT_Lavazza_Red", "MRRT_Fabric_SkyBlue", "MRRT_Linen_PurdueGold", "MRRT_Chartreuse_Accent", "MRRT_Wood_Espresso")
    for idx_r, rv in enumerate((-14.2, -7.0, 1.0)):
        atr.box(14.2, 17.2, rv - 0.65, rv + 0.65, 0.72, 0.77, "MRRT_Wood_Walnut")
        for lu in (14.4, 17.0):
            for lv in (rv - 0.55, rv + 0.55):
                atr.box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, Z_F1 + 0.006, 0.718, "MRRT_Black_Metal")
        for cu in (14.8, 15.7, 16.6):
            add_chair(atr, cu, rv - 0.96, Z_F1, 0.0, "MRRT_Chair_Mesh_Gray")
            add_chair(atr, cu, rv + 0.96, Z_F1, 180.0, "MRRT_Chair_Mesh_Gray")
        # Walnut side credenza w/ wall-mounted presentation display & bookshelf on west room wall
        atr.box(12.62, 13.12, rv - 1.15, rv + 1.15, Z_F1 + 0.006, 0.76, "MRRT_Wood_Walnut")
        atr.box(12.60, 13.14, rv - 1.17, rv + 1.17, 0.764, 0.80, "MRRT_Quartz_White")
        atr.box(12.56, 12.62, rv - 0.85, rv + 0.85, 1.35, 2.25, "MRRT_Black_Metal")
        atr.box(12.622, 12.64, rv - 0.80, rv + 0.80, 1.40, 2.20, "MRRT_Screen_Dark")
        for bi in range(6):
            atr.box(12.68, 12.96, rv - 0.95 + bi * 0.14, rv - 0.85 + bi * 0.14, 0.804, 1.04 + (bi % 3) * 0.03,
                    book_mats[(bi + idx_r) % len(book_mats)])

    # 1F Elevator Shaft (u=6.40..9.20, v=-7.20..-4.20) rising full height through F2!
    st.wall_v(9.06, 9.24, -7.20, -4.20, Z_F1 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White",
              openings=[(-6.30, -5.10, Z_F1 + 0.006, 2.30), (-6.30, -5.10, Z_F2 + 0.006, Z_F2 + 2.30)])
    st.box(6.40, 9.05, -7.20, -7.02, Z_F1 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")
    st.box(6.40, 9.05, -4.38, -4.20, Z_F1 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")
    st.box(6.40, 6.58, -7.01, -4.39, Z_F1 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")
    # Stainless elevator doors on F1 & F2
    for ez in (Z_F1, Z_F2):
        st.box(9.10, 9.18, -6.28, -5.71, ez + 0.01, ez + 2.28, "MRRT_Stainless")
        st.box(9.10, 9.18, -5.69, -5.12, ez + 0.01, ez + 2.28, "MRRT_Stainless")

    # 1F & 2F Stacked Restrooms (u=6.40..9.90, v=-3.80..+4.20)
    for rz, rceil in ((Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL)):
        st.wall_v(9.74, 9.90, -3.80, 4.20, rz + 0.006, rceil - 0.006, "MRRT_Drywall_White",
                  openings=[(-2.6, -1.6, rz + 0.006, rz + 2.25), (1.6, 2.6, rz + 0.006, rz + 2.25)])
        st.box(6.40, 9.73, -3.80, -3.64, rz + 0.006, rceil - 0.006, "MRRT_Drywall_White")
        st.box(6.57, 9.73, 0.12, 0.28, rz + 0.006, rceil - 0.006, "MRRT_Drywall_White")
        st.box(6.40, 9.73, 4.04, 4.20, rz + 0.006, rceil - 0.006, "MRRT_Drywall_White")
        st.box(6.40, 6.56, -3.63, 4.03, rz + 0.006, rceil - 0.006, "MRRT_Drywall_White")
        # Vanity counters, inset porcelain sinks + faucets, mirrors, dispensers, stalls, doors & porcelain toilets (per INT-4!)
        for rv0, rv1 in ((-3.50, -0.10), (0.40, 3.80)):
            st.box(6.62, 7.22, rv0 + 0.30, rv1 - 0.30, rz + 0.80, rz + 0.88, "MRRT_Quartz_White")
            st.box(6.58, 6.62, rv0 + 0.35, rv1 - 0.35, rz + 1.05, rz + 2.05, "MRRT_Mirror")
            # Twin inset porcelain sink basins + arched chrome faucets + soap dispensers
            for skv in (rv0 + 1.05, rv1 - 1.05):
                st.cylinder(6.92, skv, rz + 0.87, rz + 0.895, 0.19, "MRRT_Porcelain_White", segs=14)
                st.cylinder(6.92, skv, rz + 0.74, rz + 0.87, 0.14, "MRRT_Porcelain_White", segs=12)
                st.strut((6.70, skv, rz + 0.882), (6.74, skv, rz + 1.02), 0.012, "MRRT_Chrome", segs=6)
                st.strut((6.74, skv, rz + 1.02), (6.86, skv, rz + 0.98), 0.010, "MRRT_Chrome", segs=6)
                st.box(6.62, 6.72, skv + 0.24, skv + 0.34, rz + 0.98, rz + 1.18, "MRRT_Stainless")  # Soap dispenser
            # Privacy stall side panels, front pilasters, hinged stall doors w/ chrome latches, and porcelain toilets!
            for sv in (rv0 + 1.15, rv0 + 2.20):
                st.box(7.80, 9.68, sv - 0.022, sv + 0.022, rz + 0.30, rz + 2.00, "MRRT_Laminate_Gray")
            for st_v0, st_v1 in ((rv0 + 0.08, rv0 + 1.12), (rv0 + 1.18, rv0 + 2.17)):
                vm = 0.5 * (st_v0 + st_v1)
                # Front stall door & latch
                st.box(7.80, 7.84, st_v0 + 0.08, st_v1 - 0.08, rz + 0.32, rz + 1.98, "MRRT_Laminate_Gray")
                st.box(7.78, 7.80, st_v1 - 0.16, st_v1 - 0.11, rz + 0.98, rz + 1.08, "MRRT_Chrome")
                # White porcelain toilet (pedestal + bowl + tank + chrome flush handle) mounted against east wall u=9.68
                st.cylinder(9.26, vm, rz + 0.006, rz + 0.38, 0.14, "MRRT_Porcelain_White", segs=12)
                st.cylinder(9.18, vm, rz + 0.382, rz + 0.44, 0.20, "MRRT_Porcelain_White", segs=14)
                st.box(9.42, 9.66, vm - 0.20, vm + 0.20, rz + 0.42, rz + 0.84, "MRRT_Porcelain_White")
                st.box(9.38, 9.42, vm - 0.16, vm - 0.10, rz + 0.74, rz + 0.78, "MRRT_Chrome")

    # =========================================================================
    # 5. MONUMENTAL OPEN ATRIUM STAIRCASE (Matched to CSO I4 & I10!)
    #    Rising from u=1.8..5.8, v=-14.6..-8.8 against a signature RED-BRICK feature wall!
    # =========================================================================
    # Red-brick feature stair wall behind stair (u=5.70..6.04, v=-14.6..-8.8, full 2-story height!)
    atr.box(5.70, 6.04, -14.60, -8.80, Z_F1 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Brick_Red")
    # Flight 1 (west half u=1.80..3.65, climbing north from v=-14.60 to v=-10.30, z=Z_F1..2.41)
    n_steps = 14
    for i in range(n_steps):
        z_s = Z_F1 + (2.41 - Z_F1) * (i + 1) / n_steps
        v_s = -14.60 + 4.20 * i / n_steps
        atr.box(1.90, 3.60, v_s, v_s + 0.32, z_s - 0.16, z_s, "MRRT_Drywall_White")
        atr.box(1.92, 3.58, v_s - 0.01, v_s + 0.31, z_s + 0.002, z_s + 0.035, "MRRT_Wood_Walnut")
    # Sleek sloped white steel stringer carriage flanking Flight 1 (follows step slope cleanly!)
    for i in range(n_steps):
        z_s = Z_F1 + (2.41 - Z_F1) * (i + 1) / n_steps
        v_s = -14.60 + 4.20 * i / n_steps
        atr.box(1.78, 1.88, v_s, v_s + 0.30, max(Z_F1 + 0.006, z_s - 0.32), z_s + 0.04, "MRRT_Drywall_White")
    # Mid-landing (u=1.80..5.65, v=-10.30..-8.85, z=2.24..2.44)
    atr.box(1.80, 5.65, -10.30, -8.85, 2.24, 2.41, "MRRT_Drywall_White")
    atr.box(1.82, 5.63, -10.28, -8.87, 2.412, 2.445, "MRRT_Tile_Charcoal")
    # Flight 2 (east half u=3.80..5.65, climbing south from v=-10.35 to v=-14.65, z=2.44..Z_F2)
    for i in range(n_steps):
        z_s = 2.44 + (Z_F2 - 2.44) * (i + 1) / n_steps
        v_s = -10.35 - 4.20 * i / n_steps
        atr.box(3.85, 5.62, v_s - 0.32, v_s, z_s - 0.16, z_s, "MRRT_Drywall_White")
        atr.box(3.87, 5.60, v_s - 0.31, v_s + 0.01, z_s + 0.002, z_s + 0.035, "MRRT_Wood_Walnut")
    # Sloped brushed-steel & glass stair handrail posts along Flight 1 (strictly above sloped stringer!)
    for i in range(0, n_steps, 3):
        z_s = Z_F1 + (2.41 - Z_F1) * (i + 1) / n_steps
        v_s = -14.50 + 4.20 * i / n_steps
        atr.box(1.81, 1.85, v_s, v_s + 0.04, z_s + 0.044, z_s + 0.96, "MRRT_Chrome")
    atr.box(3.68, 3.74, -14.65, -10.30, 2.46, 4.95, "MRRT_Glass_Clear")
    # 2F Balcony Overlook Guardrail (v=-21.14, u=-2.60..+12.20)
    atr.box(-2.60, 12.20, -21.18, -21.08, Z_F2 + 1.02, Z_F2 + 1.08, "MRRT_Chrome")
    atr.box(-2.58, 12.18, -21.15, -21.11, Z_F2 + 0.06, Z_F2 + 1.01, "MRRT_Glass_Clear")
    for gu in (-2.5, 0.0, 2.5, 5.0, 7.5, 10.0, 12.1):
        atr.box(gu - 0.025, gu + 0.025, -21.18, -21.08, Z_F2 + 0.006, Z_F2 + 1.02, "MRRT_Chrome")
    # 2F Monumental Stairwell Perimeter Safety Guardrails (West edge u=1.60 & North edge v=-8.60!)
    atr.box(1.56, 1.64, -14.80, -8.56, Z_F2 + 1.02, Z_F2 + 1.08, "MRRT_Chrome")
    atr.box(1.58, 1.62, -14.78, -8.62, Z_F2 + 0.06, Z_F2 + 1.01, "MRRT_Glass_Clear")
    for gv in (-14.75, -12.70, -10.65, -8.60):
        atr.box(1.56, 1.64, gv - 0.025, gv + 0.025, Z_F2 + 0.006, Z_F2 + 1.02, "MRRT_Chrome")
    atr.box(1.65, 5.70, -8.64, -8.56, Z_F2 + 1.02, Z_F2 + 1.08, "MRRT_Chrome")
    atr.box(1.66, 5.68, -8.62, -8.58, Z_F2 + 0.06, Z_F2 + 1.01, "MRRT_Glass_Clear")
    for gu in (3.00, 4.35, 5.65):
        atr.box(gu - 0.025, gu + 0.025, -8.64, -8.56, Z_F2 + 0.006, Z_F2 + 1.02, "MRRT_Chrome")

    # =========================================================================
    # 6. TWO-STORY ATRIUM FURNISHINGS, COLUMNS, PENDANT CLUSTERS & CLOUDS (I10)
    # =========================================================================
    # Walnut Craftsman columns matching CSO I4 & I10 (west Bistro column shifted to u=-9.5 so Bistro menus stay 100% unobstructed!)
    for cu, cv in ((-9.5, -16.8), (2.4, -16.8), (8.2, -16.8), (8.2, -23.2)):
        add_craftsman_column(atr, cu, cv, Z_F1, Z_F1_CEIL)
    # Architectural indoor planters framing Atrium lounge & SE entrance
    add_potted_plant(atr, -9.2, -29.4, Z_F1, scale=1.05)
    add_potted_plant(atr, 9.6, -29.2, Z_F1, scale=1.05)
    # Exposed interior red-brick column at SE atrium entrance (matched to CSO I10 right!)
    atr.box(10.70, 11.55, -26.20, -25.35, Z_F1 + 0.004, 0.90, "MRRT_Limestone")
    atr.box(10.72, 11.53, -26.18, -25.37, 0.904, 4.30, "MRRT_Brick_Red")
    atr.box(10.70, 11.55, -26.20, -25.35, 4.304, 4.68, "MRRT_Limestone")
    atr.box(10.72, 11.53, -26.18, -25.37, 4.684, Z_F2_CEIL - 0.01, "MRRT_Brick_Red")

    # Foreground South Lounge Groups (Sculpted terracotta armchairs w/ sky-blue cushions + round walnut tables, I10!)
    for gu in (-6.2, 0.2, 6.4):
        gv = -27.4
        atr.cylinder(gu, gv, Z_F1 + 0.004, Z_F1 + 0.03, 0.34, "MRRT_Chrome", segs=16)
        atr.cylinder(gu, gv, Z_F1 + 0.034, Z_F1 + 0.39, 0.055, "MRRT_Chrome", segs=12)
        atr.cylinder(gu, gv, Z_F1 + 0.394, Z_F1 + 0.43, 0.65, "MRRT_Wood_Walnut", segs=24)
        add_lounge_armchair(atr, gu - 1.38, gv - 0.58, Z_F1, "E")
        add_lounge_armchair(atr, gu + 1.38, gv - 0.58, Z_F1, "W")
        add_lounge_armchair(atr, gu - 1.38, gv + 0.82, Z_F1, "E")
        add_lounge_armchair(atr, gu + 1.38, gv + 0.82, Z_F1, "W")

    # Central Porcelain-Tiled Dining Zone (White round tables + sculpted bentwood chairs, FIXED E/W yaws!)
    for tu in (-7.2, -4.0, -0.8, 2.4, 5.6):
        for tv in (-21.8, -18.8):
            atr.cylinder(tu, tv, Z_F1 + 0.004, Z_F1 + 0.03, 0.30, "MRRT_Chrome", segs=18)
            atr.cylinder(tu, tv, Z_F1 + 0.034, Z_F1 + 0.72, 0.045, "MRRT_Chrome", segs=12)
            atr.cylinder(tu, tv, Z_F1 + 0.724, Z_F1 + 0.76, 0.54, "MRRT_Quartz_White", segs=24)
            add_chair(atr, tu - 0.70, tv, Z_F1, -90.0, "MRRT_Wood_Espresso")
            add_chair(atr, tu + 0.70, tv, Z_F1, 90.0, "MRRT_Wood_Espresso")
            add_chair(atr, tu, tv - 0.70, Z_F1, 0.0, "MRRT_Wood_Espresso")
            add_chair(atr, tu, tv + 0.70, Z_F1, 180.0, "MRRT_Wood_Espresso")

    # 2-Story Atrium Hanging White Cylindrical Tube Pendant Clusters (matched to CSO I6 & I10!)
    for pu in (0.5, 4.5, 8.5, 12.5, 15.5):
        for pv in (-28.4, -24.8):
            add_pendant_cluster(atr, pu, pv, Z_F2_CEIL, drop=1.55)
    # Sculptural white acoustic ceiling clouds suspended high in 2-story Atrium (I10!)
    for cv in (-29.2, -26.4, -23.6):
        atr.box(1.5, 15.8, cv - 0.48, cv + 0.48, Z_F2_CEIL - 0.78, Z_F2_CEIL - 0.70, "MRRT_Drywall_White")
    # Crisp white acoustic panels along 2F Atrium balcony fascia (z=4.95..5.95, v=-21.05, matched to I10!)
    for au in (-2.0, 0.6, 3.2, 5.8, 8.4, 11.0):
        atr.box(au - 1.15, au + 1.15, -21.06, -21.00, 4.92, 5.88, "MRRT_Drywall_White")

    # =========================================================================
    # 7. LAVAZZA ESPRESSION CAFE (SE Corner u=12.4..18.0, v=-24.2..-17.6, CSO I9!)
    # =========================================================================
    # Crimson wraparound corner fascia w/ 3D white "LAVAZZA" letters on BOTH Atrium & Entry faces!
    atr.box(12.40, 17.80, -24.15, -23.82, 3.00, 3.68, "MRRT_Lavazza_Red")  # South fascia (facing SE entry)
    atr.box(12.40, 12.74, -23.81, -17.70, 3.00, 3.68, "MRRT_Lavazza_Red")  # West fascia (facing Atrium)
    atr.add_3d_text("LAVAZZA", 15.10, -24.155, 3.12, height=0.40, depth=0.055, face_axis="-V", mat_name="MRRT_White_Sign_3D")
    atr.add_3d_text("LAVAZZA", 12.395, -20.75, 3.12, height=0.40, depth=0.055, face_axis="-U", mat_name="MRRT_White_Sign_3D")
    # White corner pier & crimson interior accent wall (full height to F1 ceiling, zero top brick sliver!)
    atr.box(12.42, 13.45, -24.14, -23.25, Z_F1 + 0.006, 2.996, "MRRT_Drywall_White")
    atr.box(12.50, 17.95, -17.90, -17.64, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Lavazza_Red")
    # Curved glass pastry / gelato display case w/ pastry trays & espresso bar counter
    atr.box(13.80, 16.40, -19.80, -18.70, Z_F1 + 0.006, 0.92, "MRRT_Stainless")
    atr.box(13.84, 16.36, -19.76, -18.74, 0.924, 1.48, "MRRT_Glass_Clear")  # Glass pastry hood
    atr.box(13.95, 16.25, -19.55, -18.90, 1.15, 1.18, "MRRT_Quartz_White")  # Display shelf
    for pu in (14.25, 14.85, 15.45, 16.00):
        atr.box(pu - 0.22, pu + 0.22, -19.45, -19.00, 1.184, 1.25, "MRRT_Wood_Maple_Block")  # Pastry trays
    atr.box(16.45, 17.65, -20.60, -18.30, Z_F1 + 0.006, 0.96, "MRRT_Quartz_White")  # Espresso counter
    # Detailed commercial espresso machine w/ group heads, red accent trim & top porcelain cup row
    atr.box(16.65, 17.35, -19.90, -19.10, 0.964, 1.48, "MRRT_Chrome")
    atr.box(16.64, 17.36, -19.91, -19.09, 1.38, 1.46, "MRRT_Lavazza_Red")
    for cu in (16.76, 16.94, 17.12, 17.26):
        atr.cylinder(cu, -19.50, 1.484, 1.56, 0.038, "MRRT_Porcelain_White", segs=10)
    # UV-mapped backlit Lavazza menu boards w/ graphic coffee/espresso pricing layout (per INT-3!)
    for mu in (13.9, 15.4, 16.9):
        atr.box(mu - 0.62, mu + 0.62, -17.94, -17.904, 2.05, 2.72, "MRRT_Black_Metal")
        atr.quad((mu - 0.58, -17.946, 2.09), (mu + 0.58, -17.946, 2.09),
                 (mu + 0.58, -17.946, 2.68), (mu - 0.58, -17.946, 2.68),
                 "MRRT_Menu_Lavazza_Mat", uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    # Lavazza café seating: white square tables + sculpted red & white bucket chairs (FIXED E/W yaws + window seating!)
    for tu, tv in ((13.8, -22.2), (16.6, -22.4), (11.2, -21.8)):
        atr.cylinder(tu, tv, Z_F1 + 0.004, Z_F1 + 0.03, 0.24, "MRRT_Chrome", segs=14)
        atr.cylinder(tu, tv, Z_F1 + 0.034, Z_F1 + 0.72, 0.04, "MRRT_Chrome", segs=12)
        atr.box(tu - 0.42, tu + 0.42, tv - 0.42, tv + 0.42, Z_F1 + 0.724, Z_F1 + 0.755, "MRRT_Quartz_White")
        add_chair(atr, tu - 0.68, tv, Z_F1, -90.0, "MRRT_Chair_Red_Cafe")
        add_chair(atr, tu + 0.68, tv, Z_F1, 90.0, "MRRT_Chair_White_Cafe")

    # =========================================================================
    # 8. BOILER BISTRO QUICK-SERVICE CAFE (u=-9.6..+1.5, v=-15.5..-10.0, CSO I4!)
    # =========================================================================
    # Chartreuse/olive-green structural fascia header & cylindrical olive column!
    atr.box(-9.80, 1.45, -15.45, -14.80, 3.62, Z_F1_CEIL - 0.006, "MRRT_Chartreuse_Accent")
    atr.cylinder(1.15, -15.10, Z_F1 + 0.006, 3.616, 0.28, "MRRT_Chartreuse_Accent", segs=24)
    # Pale sky-blue suspended menu soffit + linear LED light bar + dual UV-mapped backlit Bistro menu boards!
    atr.box(-9.40, 0.20, -14.78, -13.60, 2.75, 3.60, "MRRT_SkyBlue_Bistro")
    atr.box(-9.10, 0.00, -14.45, -14.32, 2.72, 2.748, "MRRT_Troffer_Glow")  # Linear recessed LED
    for mu in (-6.0, -3.9):
        atr.box(mu - 0.96, mu + 0.96, -14.86, -14.79, 2.86, 3.46, "MRRT_Black_Metal")
        atr.quad((mu - 0.92, -14.868, 2.90), (mu + 0.92, -14.868, 2.90),
                 (mu + 0.92, -14.868, 3.42), (mu - 0.92, -14.868, 3.42),
                 "MRRT_Menu_Bistro_Mat", uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    # Open commercial grill kitchen behind Bistro: stainless hood, quilted stainless backsplash, flared black dome pendants!
    atr.box(-9.50, -0.40, -11.40, -10.10, 2.38, 3.60, "MRRT_Stainless")  # Commercial exhaust hood
    atr.box(-9.60, 0.40, -10.15, -10.05, 0.95, 2.38, "MRRT_Stainless_Quilted")  # Quilted diamond stainless backsplash
    atr.box(-9.50, -0.40, -11.20, -10.20, Z_F1 + 0.006, 0.94, "MRRT_Stainless")  # Grill & fryer line
    for gv in (-8.2, -5.8, -3.4, -1.4):
        atr.box(gv - 0.65, gv + 0.65, -11.12, -10.30, 0.944, 0.975, "MRRT_Black_Metal")  # Flat-top / grill plates
    for pu in (-8.4, -6.9, -5.4, -3.9, -2.4, -0.9):
        atr.cylinder(pu, -12.60, 2.52, 2.74, 0.008, "MRRT_Black_Metal", segs=8)
        atr.frustum(pu, -12.60, 2.38, 2.52, 0.14, 0.06, "MRRT_Black_Metal", segs=16)
        atr.frustum(pu, -12.60, 2.24, 2.38, 0.22, 0.14, "MRRT_Black_Metal", segs=16)
        atr.cylinder(pu, -12.60, 2.22, 2.28, 0.08, "MRRT_Pendant_Glow", segs=12)
    # Front Bistro Service Counter (strictly split around refrigerated grab-and-go cooler at u=-5.60..-3.10!)
    atr.box(-9.60, -5.62, -14.10, -13.10, Z_F1 + 0.006, 0.94, "MRRT_Wood_Walnut")
    atr.box(-3.08, 0.50, -14.10, -13.10, Z_F1 + 0.006, 0.94, "MRRT_Wood_Walnut")
    atr.box(-9.60, -5.62, -14.15, -13.06, 0.944, 1.00, "MRRT_Quartz_White")
    atr.box(-3.08, 0.50, -14.15, -13.06, 0.944, 1.00, "MRRT_Quartz_White")
    # Signature blue/green/gold glass mosaic tile inlay on counter front (CSO I4!)
    atr.box(-9.40, -6.20, -14.12, -14.102, 0.12, 0.56, "MRRT_Mosaic_Bistro")
    atr.box(-2.40, 0.30, -14.12, -14.102, 0.12, 0.56, "MRRT_Mosaic_Bistro")
    # Open-fronted glass refrigerated grab-and-go display case stocked w/ drinks & wraps (per INT-3!)
    atr.box(-5.60, -3.10, -14.18, -13.20, Z_F1 + 0.006, 0.52, "MRRT_Stainless")     # Lower compressor base
    atr.box(-5.60, -3.10, -13.30, -13.20, 0.524, 1.32, "MRRT_Stainless")            # Rear cold wall
    atr.box(-5.58, -3.12, -14.10, -13.22, 1.324, 1.36, "MRRT_Glass_Clear")          # Top glass canopy
    atr.box(-5.60, -5.56, -14.18, -13.30, 0.524, 1.32, "MRRT_Glass_Clear")          # Left glass cheek
    atr.box(-3.14, -3.10, -14.18, -13.30, 0.524, 1.32, "MRRT_Glass_Clear")          # Right glass cheek
    drink_mats = ("MRRT_Drink_Blue", "MRRT_Drink_Orange", "MRRT_Drink_Green", "MRRT_Lavazza_Red")
    for s_idx, sz in enumerate((0.64, 0.88, 1.12)):
        atr.box(-5.54, -3.16, -14.04, -13.34, sz, sz + 0.022, "MRRT_Chrome")        # Refrigerated wire shelf
        for bi in range(11):
            bu = -5.38 + bi * 0.205
            if s_idx < 2:
                atr.cylinder(bu, -13.86, sz + 0.026, sz + 0.19, 0.036, drink_mats[(bi + s_idx) % 4], segs=10)
                atr.cylinder(bu, -13.62, sz + 0.026, sz + 0.19, 0.036, drink_mats[(bi + s_idx + 2) % 4], segs=10)
            else:
                atr.box(bu - 0.07, bu + 0.07, -13.94, -13.52, sz + 0.026, sz + 0.12,
                        "MRRT_Porcelain_White" if bi % 2 == 0 else "MRRT_Wood_Maple_Block")  # Grab-and-go boxes
    # Dual angled touchscreen POS terminals on Bistro counter
    for ru in (-7.2, -1.6):
        atr.box(ru - 0.10, ru + 0.10, -13.62, -13.48, 1.004, 1.18, "MRRT_Black_Metal")
        atr.rot_box(ru, -13.56, -0.22, 0.22, -0.025, 0.025, 1.16, 1.44, 0.0, "MRRT_Screen_Dark", tilt_dv=0.07)
        atr.box(ru + 0.28, ru + 0.40, -13.88, -13.72, 1.004, 1.09, "MRRT_Black_Metal")  # Card reader
    # Coca-Cola soda fountain & beverage kiosk beside walnut column (CSO I4/I10!)
    atr.box(6.40, 9.60, -14.60, -13.70, Z_F1 + 0.006, 0.94, "MRRT_Wood_Walnut")
    atr.box(6.38, 9.62, -14.64, -13.68, 0.944, 1.00, "MRRT_Quartz_White")
    atr.box(7.10, 8.10, -14.35, -13.78, 1.004, 1.92, "MRRT_Stainless")  # Ice/soda dispenser
    atr.box(7.20, 8.00, -14.38, -14.352, 1.48, 1.84, "MRRT_Lavazza_Red")  # Red soda faceplate

    # =========================================================================
    # 9. THE JOHN PURDUE ROOM — FINE-DINING RESTAURANT (West 1F Wing, CSO I7!)
    # =========================================================================
    # Dual suspended warm walnut wood-veneer ceiling clouds recessed with circular downlights!
    jpr.box(-17.80, -14.80, -24.80, -11.40, Z_F1_CEIL - 0.18, Z_F1_CEIL - 0.06, "MRRT_Wood_Walnut")
    jpr.box(-13.80, -11.00, -24.80, -11.40, Z_F1_CEIL - 0.18, Z_F1_CEIL - 0.06, "MRRT_Wood_Walnut")
    for du in (-16.3, -12.4):
        for dv in (-23.2, -19.8, -16.4, -13.0):
            jpr.cylinder(du, dv, Z_F1_CEIL - 0.19, Z_F1_CEIL - 0.175, 0.11, "MRRT_Pendant_Glow", segs=14)
    # Iconic floor-to-ceiling stacked Indiana limestone fireplace centered on West wall (v=-19.35..-16.85)!
    jpr.box(-18.81, -18.08, -19.35, -16.85, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Fireplace_Stone")
    jpr.box(-18.80, -17.94, -19.48, -16.72, 1.48, 1.60, "MRRT_Wood_Walnut")  # Timber mantel shelf
    jpr.box(-18.80, -17.98, -19.48, -16.72, 3.68, 3.82, "MRRT_Wood_Walnut")  # Upper walnut crown
    # Dark hearth firebox + glowing warm embers (strictly proud of stone breast u=-18.08)
    jpr.box(-18.076, -18.00, -18.75, -17.45, Z_F1 + 0.006, 1.12, "MRRT_Black_Metal")
    jpr.box(-17.996, -17.92, -18.55, -17.65, Z_F1 + 0.12, 0.42, "MRRT_Fire_Glow")
    # Framed UV-mapped pastoral landscape painting above mantel (matched to CSO I7 per INT-3!)
    jpr.box(-18.075, -18.01, -18.82, -17.38, 1.98, 2.94, "MRRT_Wood_Walnut")
    jpr.quad((-18.004, -18.74, 2.06), (-18.004, -17.46, 2.06),
             (-18.004, -17.46, 2.86), (-18.004, -18.74, 2.86),
             "MRRT_JPR_Painting_Mat", uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    # Flanking warm wall sconces on West piers
    for sv in (-22.2, -14.0):
        jpr.box(-18.81, -18.72, sv - 0.07, sv + 0.07, 1.85, 2.45, "MRRT_Pendant_Glow")
    # Built-in teal patterned upholstered banquettes beneath all 4 West dining windows (CSO I7!)
    for bv0, bv1 in ((-25.40, -19.42), (-16.78, -10.80)):
        jpr.box(-18.81, -18.20, bv0, bv1, Z_F1 + 0.006, 0.46, "MRRT_Wood_Walnut")
        jpr.box(-18.81, -18.18, bv0 + 0.02, bv1 - 0.02, 0.464, 0.56, "MRRT_Fabric_Teal_Banquette")
        jpr.box(-18.81, -18.68, bv0 + 0.02, bv1 - 0.02, 0.564, 1.06, "MRRT_Fabric_Teal_Banquette")
    # Walnut Craftsman corner columns matching CSO I7
    for cv in (-25.3, -10.9):
        add_craftsman_column(jpr, -18.35, cv, Z_F1, Z_F1_CEIL, size=0.62)
    # 12 Fine-Dining Tables: draped charcoal linen skirts over pedestals + porcelain plates + wine glasses + gold napkins (CSO I7!)
    for tu in (-16.6, -14.2, -11.9):
        for tv in (-23.6, -20.4, -17.2, -14.0):
            # Slender black pedestal base + strictly disjoint cross feet under table
            jpr.box(tu - 0.30, tu + 0.30, tv - 0.04, tv + 0.04, Z_F1 + 0.004, Z_F1 + 0.032, "MRRT_Black_Metal")
            jpr.box(tu - 0.04, tu + 0.04, tv - 0.30, tv - 0.042, Z_F1 + 0.004, Z_F1 + 0.032, "MRRT_Black_Metal")
            jpr.box(tu - 0.04, tu + 0.04, tv + 0.042, tv + 0.30, Z_F1 + 0.004, Z_F1 + 0.032, "MRRT_Black_Metal")
            jpr.cylinder(tu, tv, Z_F1 + 0.034, 0.72, 0.048, "MRRT_Black_Metal", segs=12)
            # Draped charcoal linen tabletop + 4 thin overhanging fabric skirts + corner pleats (NO concrete block!)
            jpr.box(tu - 0.56, tu + 0.56, tv - 0.45, tv + 0.45, 0.724, 0.764, "MRRT_Linen_Charcoal")
            jpr.box(tu - 0.56, tu + 0.56, tv - 0.45, tv - 0.425, 0.40, 0.722, "MRRT_Linen_Charcoal")
            jpr.box(tu - 0.56, tu + 0.56, tv + 0.425, tv + 0.45, 0.40, 0.722, "MRRT_Linen_Charcoal")
            jpr.box(tu - 0.56, tu - 0.535, tv - 0.422, tv + 0.422, 0.40, 0.722, "MRRT_Linen_Charcoal")
            jpr.box(tu + 0.535, tu + 0.56, tv - 0.422, tv + 0.422, 0.40, 0.722, "MRRT_Linen_Charcoal")
            # Corner pleated linen overhang drops (strictly below hem z=0.40 -> 0 coplanar!)
            for cu_s in (-1, 1):
                for cv_s in (-1, 1):
                    jpr.box(tu + cu_s * 0.535 - 0.024, tu + cu_s * 0.535 + 0.024,
                            tv + cv_s * 0.425 - 0.024, tv + cv_s * 0.425 + 0.024,
                            0.28, 0.396, "MRRT_Linen_Charcoal")
            # Table centerpiece bud vase
            jpr.frustum(tu, tv, 0.766, 0.89, 0.035, 0.022, "MRRT_Chrome", segs=10)
            jpr.frustum(tu, tv, 0.892, 0.96, 0.02, 0.065, "MRRT_Plant_Leaf", segs=8)
            # Full fine-dining place settings: porcelain plates, Purdue Gold napkins, silver flatware, stemmed wine glasses!
            for nu in (tu - 0.30, tu + 0.30):
                for nv in (tv - 0.24, tv + 0.24):
                    jpr.cylinder(nu, nv, 0.766, 0.782, 0.112, "MRRT_Porcelain_White", segs=14)
                    jpr.box(nu - 0.055, nu + 0.055, nv - 0.045, nv + 0.045, 0.784, 0.806, "MRRT_Linen_PurdueGold")
                    jpr.box(nu - 0.155, nu - 0.135, nv - 0.08, nv + 0.08, 0.768, 0.775, "MRRT_Chrome")  # Fork
                    jpr.box(nu + 0.135, nu + 0.155, nv - 0.08, nv + 0.08, 0.768, 0.775, "MRRT_Chrome")  # Knife
                    # Stemmed crystal wine glass (strictly clear of plate & flatware!)
                    gu, gv = nu + (0.185 if nu < tu else -0.185), nv + (0.12 if nv < tv else -0.12)
                    jpr.cylinder(gu, gv, 0.770, 0.776, 0.028, "MRRT_Glass_Clear", segs=10)
                    jpr.cylinder(gu, gv, 0.777, 0.848, 0.006, "MRRT_Glass_Clear", segs=8)
                    jpr.frustum(gu, gv, 0.849, 0.935, 0.018, 0.036, "MRRT_Glass_Clear", segs=10)
            # Sculpted walnut & tan upholstered dining chairs (FIXED E/W yaws!)
            add_chair(jpr, tu, tv - 0.68, Z_F1, 0.0, "MRRT_Chair_Tan", "MRRT_Wood_Walnut")
            add_chair(jpr, tu, tv + 0.68, Z_F1, 180.0, "MRRT_Chair_Tan", "MRRT_Wood_Walnut")
            if tu > -16.0:
                add_chair(jpr, tu - 0.80, tv, Z_F1, -90.0, "MRRT_Chair_Tan", "MRRT_Wood_Walnut")
                add_chair(jpr, tu + 0.80, tv, Z_F1, 90.0, "MRRT_Chair_Tan", "MRRT_Wood_Walnut")
    # Maitre d' walnut host podium near JPR entry & service credenza
    jpr.box(-11.40, -10.65, -24.40, -23.70, Z_F1 + 0.006, 1.18, "MRRT_Wood_Walnut")
    jpr.box(-17.80, -16.60, -11.50, -10.80, Z_F1 + 0.006, 1.05, "MRRT_Wood_Walnut")

    for mb in (st, atr, jpr):
        mb.build_object(col)


def build_interior_auditorium_kitchen_f2(col):
    aud = MeshBuilder("MRRT_Interior_DemoAuditorium")
    kit = MeshBuilder("MRRT_Interior_ProductionKitchen")
    f2 = MeshBuilder("MRRT_Interior_Floor2")

    # =========================================================================
    # 1. DOUBLE-HEIGHT TIERED CULINARY DEMONSTRATION AUDITORIUM (CSO I5!)
    #    u=-12.78..+8.40, v=+5.00..+18.78, z=0.06..8.40 (East hallway u=+8.55..+11.65 lights East 2F windows!)
    # =========================================================================
    # Enclosing auditorium walls (South wall v=4.78..5.04 seals cleanly to Z_F2_CEIL on F2 Commons side!)
    aud.wall_u(-12.80, 11.62, 4.78, 5.04, Z_F1 + 0.006, 8.40, "MRRT_Drywall_White",
               openings=[(8.80, 10.60, Z_F1 + 0.006, 2.40), (8.80, 10.60, Z_F2 + 0.006, Z_F2 + 2.40)])
    aud.box(-13.48, 12.38, 4.74, 4.98, 8.404, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")
    aud.wall_u(-12.80, 11.62, 18.62, 18.82, Z_F1 + 0.006, 8.40, "MRRT_Drywall_White",
               openings=[(-10.5, -8.5, Z_F2 + 0.006, Z_F2 + 2.35), (8.80, 10.60, Z_F1 + 0.006, 2.40), (8.80, 10.60, Z_F2 + 0.006, Z_F2 + 2.40)])
    # Smooth chartreuse/olive acoustic drywall lining on West & East auditorium walls (ZERO raw brick, matched to CSO I5!)
    aud.box(-12.83, -12.75, 5.05, 18.60, Z_F1 + 0.006, 8.40, "MRRT_Chartreuse_Accent")
    aud.wall_v(8.40, 8.56, 5.05, 18.60, Z_F1 + 0.006, 8.40, "MRRT_Chartreuse_Accent",
               openings=[(6.0, 7.6, Z_F1 + 0.006, 2.35), (16.4, 17.8, Z_F2 + 0.006, Z_F2 + 2.35)])
    # East 2F auditorium access hallway floor slab (u=8.57..11.64, v=5.05..18.60) so East North Wing 2F windows open into a bright finished corridor!
    aud.box(8.57, 11.64, 5.05, 18.60, Z_F1_CEIL, Z_F2, "MRRT_Carpet_Striped")

    # Chef's Culinary Demonstration Stage along South wall (v=5.06..8.80, full width u=-12.74..+8.38, CSO I5!)
    # Chartreuse/olive upper demo wall (z=3.45..8.40) w/ large central projection screen + flanking HD monitors!
    aud.box(-12.74, 8.38, 5.06, 6.45, 3.45, 8.38, "MRRT_Chartreuse_Accent")
    # Central projection screen
    aud.box(-5.20, 0.80, 6.454, 6.50, 4.30, 7.65, "MRRT_Black_Metal")
    aud.box(-5.12, 0.72, 6.502, 6.52, 4.38, 7.57, "MRRT_Projection_Screen")
    # Flanking overhead HD chef-camera flat-screen monitors + white acoustic wall speakers (matched to CSO I5!)
    for mu in (-8.6, 3.8):
        aud.box(mu - 1.30, mu + 1.30, 6.454, 6.54, 4.70, 6.20, "MRRT_Black_Metal")
        aud.box(mu - 1.24, mu + 1.24, 6.542, 6.56, 4.76, 6.14, "MRRT_Screen_Dark")
    for spu in (-11.2, 6.8):
        aud.box(spu - 0.28, spu + 0.28, 6.454, 6.72, 5.80, 6.65, "MRRT_Drywall_White")
        aud.box(spu - 0.22, spu + 0.22, 6.722, 6.74, 5.88, 6.57, "MRRT_Alum_Panel_Pale")
    # Pale mint-blue lower demo kitchen back wall (z=0.06..3.44)
    aud.box(-12.74, 8.38, 5.06, 5.14, Z_F1 + 0.006, 3.44, "MRRT_Mint_Kitchen")
    # Full commercial stainless steel demo exhaust hood suspended above chef island + angled overhead chef camera!
    aud.box(-8.40, 3.20, 5.40, 7.50, 2.38, 3.44, "MRRT_Stainless")
    aud.cylinder(-2.60, 7.45, 2.02, 2.37, 0.045, "MRRT_Black_Metal", segs=12)  # Camera mount
    aud.box(-2.78, -2.42, 7.36, 7.64, 1.88, 2.02, "MRRT_Black_Metal")          # Overhead demo camera housing
    # White culinary demonstration island counter w/ twin stainless sinks, arched gooseneck faucet & maple butcher blocks!
    aud.box(-7.80, 2.60, 7.20, 8.35, Z_F1 + 0.006, 0.94, "MRRT_Quartz_White")
    aud.box(-6.90, -5.60, 7.45, 8.05, 0.944, 0.96, "MRRT_Stainless")  # Twin sink
    aud.strut((-6.25, 7.38, 0.944), (-6.25, 7.38, 1.32), 0.014, "MRRT_Chrome", segs=8)  # Gooseneck faucet riser
    aud.strut((-6.25, 7.38, 1.32), (-6.25, 7.60, 1.36), 0.013, "MRRT_Chrome", segs=8)   # Faucet arch
    aud.strut((-6.25, 7.60, 1.36), (-6.25, 7.66, 1.20), 0.012, "MRRT_Chrome", segs=8)   # Spray nozzle
    aud.box(-3.80, -1.60, 7.38, 8.18, 0.944, 1.00, "MRRT_Wood_Maple_Block")  # Maple butcher block 1
    aud.box(-1.20, 1.00, 7.38, 8.18, 0.944, 1.00, "MRRT_Wood_Maple_Block")   # Maple butcher block 2
    # Detailed chef back-line appliances: Hobart planetary mixer, 6-burner range, glass-door combi-oven & pan rack!
    aud.box(-11.40, -8.80, 5.25, 6.15, Z_F1 + 0.006, 0.92, "MRRT_Stainless")
    # Detailed Hobart planetary mixer (pedestal base, column, top motor head, stainless bowl!)
    aud.box(-10.35, -9.85, 5.45, 5.95, 0.924, 1.02, "MRRT_HVAC_Metal")
    aud.box(-10.22, -9.98, 5.45, 5.72, 1.024, 1.62, "MRRT_HVAC_Metal")
    aud.box(-10.26, -9.94, 5.45, 6.02, 1.624, 1.78, "MRRT_HVAC_Metal")
    aud.frustum(-10.10, 5.82, 1.08, 1.44, 0.16, 0.21, "MRRT_Chrome", segs=14)
    # Detailed commercial 6-burner range w/ cast-iron grates, control knobs & twin oven doors w/ chrome handles
    aud.box(-7.20, -4.00, 5.25, 6.25, Z_F1 + 0.006, 0.92, "MRRT_Stainless")
    for gu in (-6.65, -5.60, -4.55):
        aud.box(gu - 0.45, gu + 0.45, 5.34, 6.16, 0.924, 0.96, "MRRT_Black_Metal")
    for ku in (-6.8, -6.4, -6.0, -5.6, -5.2, -4.8, -4.4):
        aud.cylinder(ku, 6.26, 0.80, 0.85, 0.025, "MRRT_Black_Metal", segs=8)
    for ou0, ou1 in ((-7.05, -5.70), (-5.50, -4.15)):
        aud.box(ou0, ou1, 6.254, 6.29, 0.20, 0.74, "MRRT_Chrome")
        aud.box(ou0 + 0.14, ou1 - 0.14, 6.294, 6.34, 0.64, 0.68, "MRRT_Chrome")
    # Detailed stainless combi-oven w/ recessed dark glass door, vertical handle & digital control panel
    aud.box(2.20, 3.80, 5.25, 6.25, Z_F1 + 0.006, 1.88, "MRRT_Stainless")
    aud.box(2.36, 3.32, 6.254, 6.29, 0.86, 1.68, "MRRT_Screen_Dark")
    aud.box(3.38, 3.44, 6.254, 6.33, 1.02, 1.54, "MRRT_Chrome")
    aud.box(3.48, 3.72, 6.254, 6.28, 1.15, 1.68, "MRRT_Menu_Accent")
    # Multi-tier chrome sheet-pan rack w/ stainless trays
    for lu in (4.24, 5.16):
        for lv in (5.28, 6.06):
            aud.cylinder(lu, lv, Z_F1 + 0.006, 1.95, 0.016, "MRRT_Chrome", segs=8)
    for pz in (0.45, 0.72, 0.99, 1.26, 1.53, 1.80):
        aud.box(4.28, 5.12, 5.34, 6.00, pz, pz + 0.02, "MRRT_Stainless")

    # 4 Rising Stepped Walnut-Fronted Student Seating Tiers + angled silver wheeled desk legs (CSO I5 per INT-2!)
    for tier in range(4):
        zt = Z_F1 + 0.56 * tier
        vt0 = 9.80 + 2.15 * tier
        vt1 = vt0 + 2.12
        if tier > 0:
            aud.box(-9.58, 6.38, vt0, vt1, Z_F1 + 0.006, zt, "MRRT_Carpet_Striped")
        aud.box(-9.40, 6.20, vt0 + 0.14, vt0 + 0.26, zt + 0.006, zt + 0.76, "MRRT_Wood_Walnut")
        aud.box(-9.40, 6.20, vt0 + 0.12, vt0 + 0.72, zt + 0.764, zt + 0.81, "MRRT_Laminate_Gray")
        # Angled tubular silver steel wheeled desk support legs beneath every overhanging student tier desk!
        for dlu in (-9.15, -6.40, -3.65, -0.90, 1.85, 4.60, 5.95):
            aud.strut((dlu, vt0 + 0.26, zt + 0.74), (dlu, vt0 + 0.64, zt + 0.74), 0.018, "MRRT_Chrome", segs=6)
            aud.strut((dlu, vt0 + 0.56, zt + 0.74), (dlu, vt0 + 0.64, zt + 0.06), 0.020, "MRRT_Chrome", segs=8)
            aud.strut((dlu, vt0 + 0.34, zt + 0.06), (dlu, vt0 + 0.68, zt + 0.06), 0.016, "MRRT_Chrome", segs=6)
            aud.cylinder(dlu, vt0 + 0.66, zt + 0.004, zt + 0.055, 0.024, "MRRT_Black_Metal", segs=8)
        for ci in range(10):
            cu = -8.60 + ci * 1.54
            add_chair(aud, cu, vt0 + 1.20, zt, 180.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
        for s in range(3):
            sv0 = vt0 + s * 0.68
            sz = zt + (s + 1) * 0.18
            aud.box(-12.20, -9.60, sv0, sv0 + 0.66, Z_F1 + 0.006, sz, "MRRT_Carpet_Striped")
            aud.box(6.40, 8.36, sv0, sv0 + 0.66, Z_F1 + 0.006, sz, "MRRT_Carpet_Striped")

    # Warm walnut 4-quadrant acoustic wall panels w/ crisp dark cross-reveal grooves (strictly disjoint cross bars!)
    for pv in (7.4, 11.2, 15.0):
        for pz0, pz1 in ((2.4, 4.3), (4.9, 7.6)):
            pzm = 0.5 * (pz0 + pz1)
            aud.box(-12.746, -12.68, pv - 1.45, pv + 1.45, pz0, pz1, "MRRT_Wood_Walnut")
            aud.box(-12.678, -12.668, pv - 0.016, pv + 0.016, pz0 + 0.02, pz1 - 0.02, "MRRT_Black_Metal")
            aud.box(-12.678, -12.668, pv - 1.43, pv - 0.020, pzm - 0.016, pzm + 0.016, "MRRT_Black_Metal")
            aud.box(-12.678, -12.668, pv + 0.020, pv + 1.43, pzm - 0.016, pzm + 0.016, "MRRT_Black_Metal")
            aud.box(8.33, 8.396, pv - 1.45, pv + 1.45, pz0, pz1, "MRRT_Wood_Walnut")
            aud.box(8.318, 8.328, pv - 0.016, pv + 0.016, pz0 + 0.02, pz1 - 0.02, "MRRT_Black_Metal")
            aud.box(8.318, 8.328, pv - 1.43, pv - 0.020, pzm - 0.016, pzm + 0.016, "MRRT_Black_Metal")
            aud.box(8.318, 8.328, pv + 0.020, pv + 1.43, pzm - 0.016, pzm + 0.016, "MRRT_Black_Metal")
    # Coffered white ceiling beams strictly inside auditorium u=-12.74..+8.38 (z offset 0.006 m!)
    for bu in (-9.0, -4.5, 0.0, 4.5):
        aud.box(bu - 0.18, bu + 0.18, 5.10, 18.58, 7.98, 8.41, "MRRT_Drywall_White")
    for bv in (8.0, 11.5, 15.0):
        aud.box(-12.72, 8.36, bv - 0.18, bv + 0.18, 7.986, 8.404, "MRRT_Drywall_White")
    for tu in (-6.8, -2.2, 2.2, 6.2):
        for tv in (9.8, 13.2, 16.8):
            aud.box(tu - 0.65, tu + 0.65, tv - 0.45, tv + 0.45, 8.38, 8.41, "MRRT_Troffer_Glow")

    # =========================================================================
    # 2. COMMERCIAL PRODUCTION KITCHEN & NORTH RECEIVING BAY (F1 West, Central & North)
    # =========================================================================
    def add_stainless_prep_table(u0, u1, v0, v1):
        """Open-legged commercial stainless steel culinary prep table w/ undershelf & butcher board."""
        kit.box(u0, u1, v0, v1, 0.88, 0.93, "MRRT_Stainless")          # Tabletop
        kit.box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, 0.24, 0.28, "MRRT_Stainless")  # Undershelf
        for lu in (u0 + 0.07, u1 - 0.07):
            for lv in (v0 + 0.07, v1 - 0.07):
                kit.cylinder(lu, lv, Z_F1 + 0.006, 0.878, 0.025, "MRRT_Chrome", segs=10)
        # Maple cutting board & stainless prep pan on tabletop
        um = 0.5 * (u0 + u1); vm = 0.5 * (v0 + v1)
        kit.box(um - 0.45, um + 0.05, vm - 0.25, vm + 0.25, 0.934, 0.965, "MRRT_Wood_Maple_Block")
        kit.box(um + 0.20, um + 0.65, vm - 0.20, vm + 0.20, 0.934, 1.04, "MRRT_Chrome")

    # West Production Kitchen (u=-18.80..-10.40, v=-10.00..+7.60): open-legged stainless tables, range battery & hood!
    for kv in (-7.2, -3.0, 1.2):
        add_stainless_prep_table(-16.80, -13.20, kv - 0.55, kv + 0.55)
    # Detailed commercial range/fryer/sink cooking battery along East kitchen wall (per INT-3!)
    # Quilted stainless backsplash behind entire cooking battery
    kit.box(-10.50, -10.42, -8.50, 3.70, 0.90, 2.35, "MRRT_Stainless_Quilted")
    # 3 distinct commercial 6-burner range/oven units w/ cast-iron grates, control knobs & chrome oven handles
    for gv in (-7.2, -4.6, -2.0):
        kit.box(-11.60, -10.52, gv - 1.15, gv + 1.15, Z_F1 + 0.006, 0.90, "MRRT_Stainless")
        kit.box(-11.52, -10.62, gv - 1.05, gv + 1.05, 0.904, 0.945, "MRRT_Black_Metal")
        for kn in (-0.85, -0.50, -0.15, 0.20, 0.55, 0.90):
            kit.cylinder(-11.62, gv + kn, 0.78, 0.83, 0.025, "MRRT_Black_Metal", segs=8)
        kit.box(-11.63, -11.604, gv - 0.95, gv + 0.95, 0.18, 0.72, "MRRT_Chrome")       # Oven door
        kit.box(-11.68, -11.634, gv - 0.78, gv + 0.78, 0.62, 0.66, "MRRT_Chrome")       # Chrome oven handle
    # Commercial deep fryer station w/ twin wire baskets (v=-0.5..+1.3)
    kit.box(-11.60, -10.52, -0.55, 1.25, Z_F1 + 0.006, 0.90, "MRRT_Stainless")
    for fv in (-0.15, 0.85):
        kit.box(-11.42, -10.75, fv - 0.30, fv + 0.30, 0.904, 0.94, "MRRT_Black_Metal")
        kit.box(-11.45, -11.15, fv - 0.20, fv + 0.20, 0.944, 1.08, "MRRT_Chrome")       # Fryer basket
    # Commercial stainless prep/hand-wash sink station w/ arched gooseneck faucet (v=+1.5..+3.5)
    kit.box(-11.60, -10.52, 1.45, 3.55, Z_F1 + 0.006, 0.90, "MRRT_Stainless")
    kit.box(-11.46, -10.66, 1.70, 3.30, 0.904, 0.92, "MRRT_Chrome")                     # Twin basin deck
    kit.strut((-10.62, 2.50, 0.92), (-10.62, 2.50, 1.38), 0.015, "MRRT_Chrome", segs=8)
    kit.strut((-10.62, 2.50, 1.38), (-10.92, 2.50, 1.42), 0.014, "MRRT_Chrome", segs=8)
    kit.strut((-10.92, 2.50, 1.42), (-10.98, 2.50, 1.24), 0.012, "MRRT_Chrome", segs=8)
    # Wall-mounted stainless pot shelf + hanging cookware above West prep tables
    kit.box(-18.80, -18.25, -5.20, 0.60, 1.65, 1.69, "MRRT_Stainless")
    for pv in (-4.6, -3.6, -2.6, -1.6, -0.6):
        kit.cylinder(-18.52, pv, 1.694, 1.92, 0.14, "MRRT_Chrome", segs=12)             # Commercial stockpots
    kit.box(-11.80, -10.45, -8.50, 3.70, 2.35, 3.45, "MRRT_Stainless")                  # Overhead exhaust hood
    kit.box(-11.55, -10.75, -8.20, 3.40, 2.32, 2.346, "MRRT_Troffer_Glow")              # Under-hood LED strip
    # Walk-in stainless cooler & freezer w/ framed door, chrome latch & digital dial thermometer!
    kit.box(-18.60, -14.20, 4.60, 7.55, Z_F1 + 0.006, 2.85, "MRRT_Stainless")
    kit.box(-16.90, -15.70, 4.55, 4.596, Z_F1 + 0.02, 2.22, "MRRT_Chrome")     # Cooler door leaf
    kit.box(-15.92, -15.84, 4.50, 4.546, 1.05, 1.38, "MRRT_Black_Metal")       # Heavy cooler latch handle
    kit.box(-17.40, -17.15, 4.56, 4.596, 1.65, 1.85, "MRRT_Menu_Lit")          # Digital temp readout
    # Central F1 Culinary Teaching Lab & Warewashing Suite (u=-9.6..+5.0, v=-9.2..+4.2 — populates central F1!)
    kit.wall_v(-10.12, -9.96, -9.70, 4.70, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_White",
               openings=[(-5.5, -3.5, Z_F1 + 0.006, 2.40), (1.0, 2.8, Z_F1 + 0.006, 2.40)])
    for cu in (-7.2, -2.8, 1.8):
        for cv in (-6.8, -2.6, 1.6):
            add_stainless_prep_table(cu - 1.35, cu + 1.35, cv - 0.55, cv + 0.55)
    # North Wing Floor 1 Culinary Teaching Lab & Loading/Receiving (v=18.90..32.00)
    kit.wall_v(-2.05, -1.85, 18.85, 32.00, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "MRRT_Drywall_White",
               openings=[(22.0, 24.4, Z_F1 + 0.006, 2.50)])
    for ku in (0.4, 4.4):
        for kv in (22.0, 26.2, 29.6):
            add_stainless_prep_table(ku - 1.15, ku + 1.15, kv - 0.50, kv + 0.50)
            kit.box(ku - 1.05, ku + 1.05, kv - 0.45, kv + 0.45, 2.40, 3.20, "MRRT_Stainless")
    # Receiving bay wire shelving racks & dry storage pallets
    for ru in (-11.8, -8.4, -4.6):
        kit.box(ru - 0.45, ru + 0.45, 21.00, 26.80, Z_F1 + 0.006, 2.10, "MRRT_Chrome")

    # North Egress Stairwell (u=7.60..11.60, v=18.90..25.60, connecting F1 to F2!)
    kit.wall_v(7.45, 7.62, 18.85, 25.80, Z_F1 + 0.006, 8.38, "MRRT_Drywall_White",
               openings=[(19.6, 20.8, Z_F1 + 0.006, 2.30), (19.6, 20.8, Z_F2 + 0.006, Z_F2 + 2.30)])
    kit.box(7.63, 11.60, 25.62, 25.80, Z_F1 + 0.006, 8.38, "MRRT_Drywall_White")
    for i in range(14):
        zs = Z_F1 + (2.40 - Z_F1) * (i + 1) / 14
        vs = 20.6 + 3.6 * i / 14
        kit.box(7.70, 9.45, vs, vs + 0.28, zs - 0.16, zs, "MRRT_Concrete_Dock")
        zs2 = 2.40 + (Z_F2 - 0.008 - 2.40) * (i + 1) / 14
        vs2 = 24.2 - 3.6 * i / 14
        kit.box(9.65, 11.45, vs2 - 0.28, vs2, zs2 - 0.16, zs2, "MRRT_Concrete_Dock")
    kit.box(7.70, 11.45, 24.25, 25.55, 2.24, 2.42, "MRRT_Concrete_Dock")

    # =========================================================================
    # 3. FLOOR 2 INTERIOR — EXECUTIVE GLASS-WALLED CONFERENCE ROOM (CSO I6!),
    #    EAST RIBBON CLASSROOMS, WEST HTM FACULTY SUITE & NORTH CLASSROOMS!
    # =========================================================================
    # A. 2F Executive Glass-Walled Conference Room (u=6.40..18.08, v=-21.00..-11.20 — directly overlooking
    #    the 2-story Atrium pendant clusters through a 4-bay bronze-framed interior window wall, matched to CSO I6!)
    # South Atrium-overlook interior glass wall (v=-21.02..-20.88, u=6.40..17.95):
    f2.box(6.40, 17.95, -21.02, -20.88, Z_F2 + 0.006, Z_F2 + 0.92, "MRRT_Drywall_White")
    f2.window_u(6.60, 17.75, -20.95, Z_F2 + 0.94, Z_F2 + 3.18, cols=4, rows=1,
                frame_mat="MRRT_Mullion_Bronze", depth=0.12)
    f2.box(6.40, 17.95, -21.02, -20.88, Z_F2 + 3.20, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")
    # West & North walls of Conference Room (w/ walnut door frame & acoustic panels above 4-bay glass, matched to CSO I6!)
    f2.wall_v(6.35, 6.52, -20.86, -11.20, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White",
              openings=[(-16.2, -14.8, Z_F2 + 0.006, Z_F2 + 2.35)])
    # Crisp bronze door frame + open walnut door strictly inside Conference Room opening (-16.20..-14.80, z..Z_F2+2.35)
    f2.box(6.33, 6.54, -16.196, -16.14, Z_F2 + 0.006, Z_F2 + 2.346, "MRRT_Mullion_Bronze")
    f2.box(6.33, 6.54, -14.86, -14.804, Z_F2 + 0.006, Z_F2 + 2.346, "MRRT_Mullion_Bronze")
    f2.box(6.33, 6.54, -16.136, -14.864, Z_F2 + 2.29, Z_F2 + 2.346, "MRRT_Mullion_Bronze")
    f2.box(6.54, 7.45, -16.12, -16.06, Z_F2 + 0.01, Z_F2 + 2.28, "MRRT_Wood_Walnut")
    # Paired white wall acoustic panels above the 4-bay interior glass wall + dark cove baseboard (CSO I6!)
    for au0, au1 in ((6.70, 12.10), (12.30, 17.70)):
        f2.box(au0, au1, -20.875, -20.84, Z_F2 + 3.28, Z_F2_CEIL - 0.12, "MRRT_Drywall_White")
    f2.box(6.54, 17.95, -20.875, -20.855, Z_F2 + 0.006, Z_F2 + 0.11, "MRRT_Black_Metal")
    f2.box(6.54, 17.875, -11.30, -11.284, Z_F2 + 0.006, Z_F2 + 0.11, "MRRT_Black_Metal")
    f2.box(6.53, 17.875, -11.28, -11.12, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")
    # Hollow-square modular light-gray Executive Conference Table + 18 mesh swivel chairs + projector (CSO I6!)
    tu0, tu1, tv0, tv1 = 8.40, 15.80, -19.00, -13.20
    tw = 1.05
    f2.box(tu0, tu1, tv0, tv0 + tw, Z_F2 + 0.72, Z_F2 + 0.78, "MRRT_Laminate_Gray")
    f2.box(tu0, tu1, tv1 - tw, tv1, Z_F2 + 0.72, Z_F2 + 0.78, "MRRT_Laminate_Gray")
    f2.box(tu0, tu0 + tw, tv0 + tw + 0.004, tv1 - tw - 0.004, Z_F2 + 0.72, Z_F2 + 0.78, "MRRT_Laminate_Gray")
    f2.box(tu1 - tw, tu1, tv0 + tw + 0.004, tv1 - tw - 0.004, Z_F2 + 0.72, Z_F2 + 0.78, "MRRT_Laminate_Gray")
    for lu in (8.9, 12.1, 15.3):
        for lv in (-18.5, -13.7):
            f2.cylinder(lu, lv, Z_F2 + 0.006, Z_F2 + 0.718, 0.045, "MRRT_Chrome", segs=10)
    # 18 Ergonomic 5-star caster swivel chairs all around the hollow-square table (FIXED E/W yaws!)
    for cu in (9.2, 10.6, 12.0, 13.4, 14.8):
        add_chair(f2, cu, tv0 - 0.48, Z_F2, 0.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
        add_chair(f2, cu, tv1 + 0.48, Z_F2, 180.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
    for cv in (-17.5, -16.1, -14.7):
        add_chair(f2, tu0 - 0.48, cv, Z_F2, -90.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
        add_chair(f2, tu1 + 0.48, cv, Z_F2, 90.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
    # Ceiling-mounted white LCD projector (matched to CSO I6!)
    f2.cylinder(12.1, -16.1, Z_F2_CEIL - 0.65, Z_F2_CEIL - 0.01, 0.03, "MRRT_Drywall_White", segs=10)
    f2.box(11.82, 12.38, -16.38, -15.82, Z_F2_CEIL - 0.82, Z_F2_CEIL - 0.654, "MRRT_Drywall_White")

    # B. Floor 2 East Ribbon-Window HTM Classrooms (u=11.40..18.08, v=-11.10..+2.10 — aligned to East 2F Bays 4 & 5!)
    f2.wall_v(11.24, 11.40, -11.10, 2.20, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White",
              openings=[(-8.4, -7.2, Z_F2 + 0.006, Z_F2 + 2.30), (-1.4, -0.2, Z_F2 + 0.006, Z_F2 + 2.30)])
    f2.box(11.41, 17.875, -3.98, -3.82, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")  # Divider at Pier E5!
    f2.box(11.41, 17.875, 2.12, 2.28, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")    # Divider at NE loggia!
    for rv0, rv1 in ((-10.8, -4.1), (-3.7, 2.0)):
        # Classroom rows of student tables WITH tubular steel legs + chairs + framed whiteboard & walnut lectern!
        for row_v in (rv0 + 1.6, rv0 + 3.2, rv0 + 4.8):
            f2.box(12.60, 16.80, row_v - 0.34, row_v + 0.34, Z_F2 + 0.72, Z_F2 + 0.77, "MRRT_Laminate_Gray")
            for lu in (12.75, 14.70, 16.65):
                for lv in (row_v - 0.24, row_v + 0.24):
                    f2.cylinder(lu, lv, Z_F2 + 0.006, Z_F2 + 0.718, 0.022, "MRRT_Chrome", segs=8)
            for cu in (13.2, 14.7, 16.2):
                add_chair(f2, cu, row_v + 0.55, Z_F2, 180.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
        # Framed aluminum whiteboard w/ marker tray + walnut instructor lectern
        f2.box(13.15, 16.25, rv0 + 0.11, rv0 + 0.14, Z_F2 + 1.02, Z_F2 + 2.38, "MRRT_Mullion_Silver")
        f2.box(13.20, 16.20, rv0 + 0.144, rv0 + 0.17, Z_F2 + 1.07, Z_F2 + 2.33, "MRRT_Projection_Screen")
        f2.box(13.20, 16.20, rv0 + 0.144, rv0 + 0.24, Z_F2 + 1.00, Z_F2 + 1.04, "MRRT_Mullion_Silver")  # Marker tray
        f2.box(12.10, 12.75, rv0 + 0.55, rv0 + 1.05, Z_F2 + 0.006, Z_F2 + 1.12, "MRRT_Wood_Walnut")    # Instructor lectern

    # C. Floor 2 West HTM Faculty & Administrative Suite (u=-13.40..-2.65, v=-30.70..+4.60 — aligned to West 2F bays!)
    # Glass-fronted Atrium-overlook West corridor wall (u=-2.78..-2.62, v=-30.70..-21.15)
    f2.box(-2.78, -2.62, -30.70, -21.15, Z_F2 + 0.006, Z_F2 + 0.92, "MRRT_Drywall_White")
    f2.window_v(-2.70, -30.50, -21.35, Z_F2 + 0.94, Z_F2 + 3.18, cols=4, rows=1,
                frame_mat="MRRT_Mullion_Bronze", depth=0.12)
    f2.box(-2.78, -2.62, -30.70, -21.15, Z_F2 + 3.20, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")
    # Corridor wall along West faculty offices (strictly north of v=-26.20 so zero furniture hangs out SW corner!)
    office_divs = [-23.9, -17.0, -10.2, -3.4]
    f2.wall_v(-7.20, -7.04, -26.20, 4.50, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White",
              openings=[(dv - 3.6, dv - 2.6, Z_F2 + 0.006, Z_F2 + 2.30) for dv in (-17.0, -10.2, -3.4, 3.6)])
    for dv in office_divs:
        f2.box(-13.40, -7.21, dv - 0.08, dv + 0.08, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Drywall_White")
    # Furnishing the 4 West Faculty & Dean Offices (full pedestals, credenzas, books, dual monitors & guest chairs per INT-4!)
    book_mats_f2 = ("MRRT_Lavazza_Red", "MRRT_Fabric_SkyBlue", "MRRT_Linen_PurdueGold", "MRRT_Chartreuse_Accent", "MRRT_Wood_Espresso")
    for idx_o, ov in enumerate((-20.4, -13.6, -6.8, 0.4)):
        f2.box(-11.80, -9.40, ov - 0.45, ov + 0.45, Z_F2 + 0.72, Z_F2 + 0.77, "MRRT_Wood_Walnut")
        f2.box(-11.78, -11.30, ov - 0.42, ov + 0.42, Z_F2 + 0.006, Z_F2 + 0.718, "MRRT_Wood_Walnut")  # Drawer pedestal
        f2.box(-9.88, -9.42, ov - 0.42, ov + 0.42, Z_F2 + 0.006, Z_F2 + 0.718, "MRRT_Wood_Walnut")    # Side pedestal
        # Dual desk monitors + keyboard
        f2.box(-11.10, -10.52, ov - 0.05, ov + 0.05, Z_F2 + 0.80, Z_F2 + 1.18, "MRRT_Screen_Dark")
        f2.box(-10.45, -9.87, ov - 0.05, ov + 0.05, Z_F2 + 0.80, Z_F2 + 1.18, "MRRT_Screen_Dark")
        f2.box(-10.80, -10.20, ov - 0.32, ov - 0.14, Z_F2 + 0.774, Z_F2 + 0.795, "MRRT_Black_Metal")
        add_chair(f2, -10.50, ov - 0.82, Z_F2, 0.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
        # Pair of visitor guest chairs facing faculty desk
        add_chair(f2, -11.15, ov + 1.10, Z_F2, 180.0, "MRRT_Wood_Espresso", "MRRT_Chrome")
        add_chair(f2, -9.85, ov + 1.10, Z_F2, 180.0, "MRRT_Wood_Espresso", "MRRT_Chrome")
        # Matching walnut bookshelf stocked w/ colorful book rows
        bv = office_divs[idx_o] + 0.12
        f2.box(-11.60, -9.20, bv, bv + 0.36, Z_F2 + 0.006, Z_F2 + 1.85, "MRRT_Wood_Walnut")
        for shz in (Z_F2 + 0.45, Z_F2 + 0.90, Z_F2 + 1.35):
            for bi in range(10):
                bu = -11.46 + bi * 0.21
                f2.box(bu, bu + 0.14, bv + 0.10, bv + 0.38, shz, shz + 0.24 + (bi % 3) * 0.03,
                       book_mats_f2[(bi + idx_o) % len(book_mats_f2)])

    # C2. Floor 2 Central HTM Dean's Reception & Student Study Commons (richly populated gallery u=-6.5..+5.5 per INT-4!)
    # Two-tier walnut & white quartz Dean's Reception desk w/ dual monitors + walnut feature wall w/ 3D gold "HTM" letters!
    f2.box(-4.80, -1.20, -7.20, -6.30, Z_F2 + 0.006, Z_F2 + 0.76, "MRRT_Wood_Walnut")
    f2.box(-4.80, -1.20, -7.22, -6.82, Z_F2 + 0.764, Z_F2 + 1.08, "MRRT_Wood_Walnut")
    f2.box(-4.84, -1.16, -7.26, -6.78, Z_F2 + 1.084, Z_F2 + 1.14, "MRRT_Quartz_White")
    f2.box(-4.78, -1.22, -6.80, -6.28, Z_F2 + 0.764, Z_F2 + 0.80, "MRRT_Quartz_White")
    f2.box(-3.60, -3.05, -6.72, -6.64, Z_F2 + 0.82, Z_F2 + 1.16, "MRRT_Screen_Dark")
    f2.box(-2.95, -2.40, -6.72, -6.64, Z_F2 + 0.82, Z_F2 + 1.16, "MRRT_Screen_Dark")
    add_chair(f2, -3.0, -5.75, Z_F2, 180.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
    # Walnut architectural feature wall behind reception w/ 3D gold "HTM" letters
    f2.box(-4.90, -1.10, -4.92, -4.76, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "MRRT_Wood_Walnut")
    f2.add_3d_text("HTM", -3.00, -4.925, Z_F2 + 1.85, height=0.52, depth=0.06, face_axis="-V", mat_name="MRRT_Gold_Sign")
    # 4 Collaborative Student Study Tables w/ tubular legs, chairs & laptops (v=-2.6 & v=+1.5)
    for sv in (-2.6, 1.5):
        for su in (-3.6, 1.8):
            f2.box(su - 1.15, su + 1.15, sv - 0.55, sv + 0.55, Z_F2 + 0.72, Z_F2 + 0.77, "MRRT_Wood_Walnut")
            for lu in (su - 1.00, su + 1.00):
                for lv in (sv - 0.42, sv + 0.42):
                    f2.cylinder(lu, lv, Z_F2 + 0.006, Z_F2 + 0.718, 0.025, "MRRT_Chrome", segs=8)
            f2.box(su - 0.45, su - 0.12, sv - 0.18, sv + 0.06, Z_F2 + 0.774, Z_F2 + 0.79, "MRRT_Mullion_Silver")  # Laptop
            f2.rot_box(su - 0.28, sv + 0.06, -0.16, 0.16, -0.01, 0.01, Z_F2 + 0.79, Z_F2 + 1.00, 0.0,
                       "MRRT_Screen_Dark", tilt_dv=0.05)
            for cu in (su - 0.58, su + 0.58):
                add_chair(f2, cu, sv - 0.80, Z_F2, 0.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
                add_chair(f2, cu, sv + 0.80, Z_F2, 180.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
    # 2F Atrium-Overlook Lounge Seating Clusters on patterned area rugs (u=-6.0..+1.5, v=-19.0..-10.5)
    for lv in (-16.8, -11.4):
        f2.box(-5.80, -0.80, lv - 1.95, lv + 1.95, Z_F2 + 0.004, Z_F2 + 0.016, "MRRT_Carpet_Atrium")
        f2.cylinder(-3.3, lv, Z_F2 + 0.018, Z_F2 + 0.044, 0.30, "MRRT_Chrome", segs=16)
        f2.cylinder(-3.3, lv, Z_F2 + 0.048, Z_F2 + 0.40, 0.05, "MRRT_Chrome", segs=12)
        f2.cylinder(-3.3, lv, Z_F2 + 0.404, Z_F2 + 0.44, 0.62, "MRRT_Wood_Walnut", segs=20)
        add_lounge_armchair(f2, -4.85, lv - 0.55, Z_F2 + 0.016, "E")
        add_lounge_armchair(f2, -1.75, lv - 0.55, Z_F2 + 0.016, "W")
        add_lounge_armchair(f2, -4.85, lv + 0.65, Z_F2 + 0.016, "E")
        add_lounge_armchair(f2, -1.75, lv + 0.65, Z_F2 + 0.016, "W")
    # Architectural indoor ficus planters framing F2 Commons & Balcony Overlook
    add_potted_plant(f2, -6.2, -19.8, Z_F2, scale=0.95)
    add_potted_plant(f2, 5.2, -19.8, Z_F2, scale=0.95)
    add_potted_plant(f2, -6.2, -5.2, Z_F2, scale=0.95)
    add_potted_plant(f2, 5.2, 3.6, Z_F2, scale=0.95)

    # D. Floor 2 North Wing Lecture Classrooms (u=-12.78..+7.40, v=18.85..32.00 — WITH table legs & framed screens!)
    f2.wall_u(-12.78, 7.40, 21.30, 21.46, Z_F2 + 0.006, 8.38, "MRRT_Drywall_White",
              openings=[(-8.0, -6.6, Z_F2 + 0.006, Z_F2 + 2.30), (1.8, 3.2, Z_F2 + 0.006, Z_F2 + 2.30)])
    f2.box(-2.88, -2.72, 21.48, 32.00, Z_F2 + 0.006, 8.38, "MRRT_Drywall_White")  # Classroom divider
    for cu0, cu1 in ((-11.8, -3.6), (-2.0, 6.6)):
        for rv in (24.0, 26.5, 29.0):
            f2.box(cu0 + 0.8, cu1 - 0.8, rv - 0.35, rv + 0.35, Z_F2 + 0.72, Z_F2 + 0.77, "MRRT_Laminate_Gray")
            for lu in (cu0 + 1.0, 0.5 * (cu0 + cu1), cu1 - 1.0):
                for lv in (rv - 0.25, rv + 0.25):
                    f2.cylinder(lu, lv, Z_F2 + 0.006, Z_F2 + 0.718, 0.022, "MRRT_Chrome", segs=8)
            for ci in range(4):
                cx = cu0 + 1.6 + ci * ((cu1 - cu0 - 3.2) / 3.0)
                add_chair(f2, cx, rv + 0.56, Z_F2, 180.0, "MRRT_Chair_Mesh_Gray", "MRRT_Chrome")
        f2.box(cu0 + 1.95, cu1 - 1.95, 21.47, 21.50, Z_F2 + 1.06, Z_F2 + 2.44, "MRRT_Mullion_Silver")
        f2.box(cu0 + 2.0, cu1 - 2.0, 21.504, 21.53, Z_F2 + 1.10, Z_F2 + 2.40, "MRRT_Projection_Screen")
        f2.box(cu0 + 0.6, cu0 + 1.25, 22.1, 22.6, Z_F2 + 0.006, Z_F2 + 1.12, "MRRT_Wood_Walnut")

    for mb in (aud, kit, f2):
        mb.build_object(col)


# ---------------------------------------------------------------------------
# Calibrated 100% Native Invisible Cycles Architectural Lighting
# ---------------------------------------------------------------------------
def add_area_light(col, name, u, v, z, energy, color=(1.0, 0.96, 0.90), sx=2.2, sy=2.2):
    ld = bpy.data.lights.new(name + "_data", type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = uvz(u, v, z)
    lo.rotation_euler = (0.0, 0.0, ANG)
    lo.visible_camera = False
    lo.visible_glossy = False
    col.objects.link(lo)
    return lo


def build_native_lighting(col):
    warm = (1.0, 0.92, 0.80)
    neutral = (1.0, 0.97, 0.93)
    crisp = (0.96, 0.98, 1.0)
    fire = (1.0, 0.58, 0.22)

    # 1. Two-Story Main Atrium & South Lounge (high warm illumination!)
    for i, (u, v) in enumerate([(-6.0, -27.2), (0.5, -27.2), (7.5, -27.2), (14.0, -27.2),
                                (-5.0, -20.5), (2.0, -20.5), (9.0, -20.5)]):
        add_area_light(col, f"MRRT_Light_Atrium_{i+1}", u, v, Z_F2_CEIL - 0.35 if v < -21.5 else Z_F1_CEIL - 0.12,
                       520.0 if v < -21.5 else 260.0, warm, 3.2, 3.2)

    # 2. Boiler Bistro (bright warm counter & open kitchen task lighting)
    for i, u in enumerate((-7.5, -4.5, -1.5)):
        add_area_light(col, f"MRRT_Light_Bistro_{i+1}", u, -13.4, 2.68, 180.0, warm, 2.2, 1.4)
    add_area_light(col, "MRRT_Light_Stair", 3.8, -12.0, Z_F2_CEIL - 0.35, 320.0, neutral, 3.0, 3.0)

    # 3. Lavazza Espression Cafe (crisp bright display & seating light)
    add_area_light(col, "MRRT_Light_Lavazza_1", 15.2, -20.6, 3.60, 240.0, warm, 2.6, 2.6)
    add_area_light(col, "MRRT_Light_Lavazza_2", 15.6, -22.6, 3.55, 180.0, warm, 2.2, 1.8)

    # 4. John Purdue Room (warm fine-dining ambiance + limestone fireplace glow!)
    for i, (u, v) in enumerate([(-16.2, -22.2), (-16.2, -14.2), (-12.4, -22.2), (-12.4, -14.2)]):
        add_area_light(col, f"MRRT_Light_JPR_{i+1}", u, v, Z_F1_CEIL - 0.25, 220.0, warm, 2.4, 2.8)
    add_area_light(col, "MRRT_Light_JPR_Fire", -17.6, -18.1, 0.75, 85.0, fire, 0.7, 0.9)

    # 5. Double-Height Tiered Culinary Demonstration Auditorium (troffers + bright chef stage!)
    for i, (u, v) in enumerate([(-6.5, 10.5), (0.0, 10.5), (6.5, 10.5), (-6.5, 15.5), (0.0, 15.5), (6.5, 15.5)]):
        add_area_light(col, f"MRRT_Light_Aud_{i+1}", u, v, 8.20, 440.0, neutral, 3.0, 2.6)
    add_area_light(col, "MRRT_Light_Aud_Stage", -2.5, 7.6, 2.30, 280.0, crisp, 4.5, 1.6)

    # 6. Commercial Production Kitchens (bright crisp task lighting across West, Central & North labs!)
    for i, (u, v) in enumerate([(-15.0, -5.5), (-15.0, 1.5), (-5.0, -4.0), (0.5, -4.0), (-2.5, 1.5),
                                (2.5, 24.5), (2.5, 29.0), (-7.0, 25.5)]):
        add_area_light(col, f"MRRT_Light_Kit_{i+1}", u, v, Z_F1_CEIL - 0.14, 280.0, crisp, 3.0, 2.6)

    # 7. East 1F Offices, Corridors & Restrooms
    for i, (u, v) in enumerate([(15.5, -14.2), (15.5, -7.0), (15.5, 1.0), (11.2, -8.0), (8.2, -1.8), (8.2, 2.0)]):
        add_area_light(col, f"MRRT_Light_F1East_{i+1}", u, v, Z_F1_CEIL - 0.14, 150.0, neutral, 2.0, 2.0)

    # 8. Floor 2 Executive Conference Room, East Classrooms, West Faculty Suite, F2 Commons & North Classrooms
    add_area_light(col, "MRRT_Light_F2_Conf_1", 10.4, -16.1, Z_F2_CEIL - 0.14, 280.0, neutral, 3.0, 3.4)
    add_area_light(col, "MRRT_Light_F2_Conf_2", 14.4, -16.1, Z_F2_CEIL - 0.14, 280.0, neutral, 3.0, 3.4)
    for i, (u, v) in enumerate([(14.8, -7.4), (14.8, -0.8), (-10.2, -20.4), (-10.2, -13.6), (-10.2, -6.8), (-10.2, 0.4),
                                (-7.8, 26.8), (2.4, 26.8), (2.0, -17.5),
                                (-3.0, -14.0), (-2.0, -0.8)]):
        add_area_light(col, f"MRRT_Light_F2_{i+1}", u, v, Z_F2_CEIL - 0.14 if v < 18.0 else 8.26,
                       240.0, neutral, 2.8, 2.8)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.render.engine = "CYCLES"

    col = bpy.data.collections.new(COLLECTION_NAME)
    sc.collection.children.link(col)

    init_materials()
    build_exterior(col)
    build_interior_core_and_f1(col)
    build_interior_auditorium_kitchen_f2(col)
    build_native_lighting(col)

    # Verify clean scene hygiene (keep ONLY packed procedural graphics, zero external images, zero cameras)
    for img in list(bpy.data.images):
        if not img.packed_file:
            bpy.data.images.remove(img)

    os.makedirs(os.path.dirname(BLEND_PATH), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

    # Summary stats
    mesh_objs = [o for o in col.objects if o.type == "MESH"]
    light_objs = [o for o in col.objects if o.type == "LIGHT"]
    total_v = sum(len(o.data.vertices) for o in mesh_objs)
    total_f = sum(len(o.data.polygons) for o in mesh_objs)
    xs, ys, zs = [], [], []
    for o in mesh_objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    print("MRRT_SECOND_PASS_BUILT=" + json.dumps({
        "asset_path": "modular/buildings/massing_marriot_hall_7cd3eb5.blend",
        "scene": sc.name,
        "collection": col.name,
        "object_count": len(col.objects),
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "total_verts": total_v,
        "total_faces": total_f,
        "bounds_world_m": [[round(min(xs), 3), round(max(xs), 3)],
                           [round(min(ys), 3), round(max(ys), 3)],
                           [round(min(zs), 3), round(max(zs), 3)]],
    }))


if __name__ == "__main__":
    main()
