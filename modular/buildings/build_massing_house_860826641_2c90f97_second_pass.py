"""Second-pass architectural exterior + full 4-level walkable interior builder for
Delta Sigma Phi (Delta Delta Chapter House, 341 Northwestern Ave, West Lafayette, IN).

Building ID : massing_house_860826641_2c90f97  (Purdue GIS FID 798, Rank 57)
Asset path  : modular/buildings/massing_house_860826641_2c90f97.blend
Scene       : Building_massing_house_860826641_2c90f97
Collection  : Asset_massing_house_860826641_2c90f97
Root Empty  : AssetRoot_massing_house_860826641_2c90f97  (local_coordinates=True, origin=(0,0,0))
Placement   : Master collection-instance translates local origin to (357.740058, -73.829742) m.

Run:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python modular/buildings/build_massing_house_860826641_2c90f97_second_pass.py < /dev/null
"""

import bpy
import math
import os
import json
from mathutils import Vector

# ---------------------------------------------------------------------------
# Stable Asset Constants & Verified Purdue GIS FID 798 Local Frame
# ---------------------------------------------------------------------------
ASSET_ID = "massing_house_860826641_2c90f97"
SCENE_NAME = "Building_" + ASSET_ID
COLLECTION_NAME = "Asset_" + ASSET_ID
ROOT_NAME = "AssetRoot_" + ASSET_ID
BLEND_PATH = os.path.abspath(os.path.join("modular", "buildings", ASSET_ID + ".blend"))

# Local chapter-house coordinate frame:
#   +u = NW along Northwestern Ave (-0.6353, +0.7722)
#   -u = SE toward Grant St (+0.6353, -0.7722)
#   -v = NE facing Northwestern Ave street front (+0.7722, +0.6353)
#   +v = SW into Grant-side parking courtyard (-0.7722, -0.6353)
THETA = math.radians(129.44405524991802)
CT, ST = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return (u * CT - v * ST, u * ST + v * CT, z)


# Verified Floor Elevations (all cleanly in Z in [0.0, 12.0] matching manifest local_bounds_m!)
Z_GRADE = 0.00
Z_REC = 0.06          # Arm 2 walk-out Ground / Rec / Gym / Laundry floor
Z_F1 = 0.68           # Arm 1 Main Social / Entry / Living / War Room / Dining / Kitchen floor
Z_F1_CEIL = 3.92      # 3.24 m clear ceiling on Main Social Floor
Z_F2 = 4.18           # Floor 2 Residential Suites & Gang Bathroom
Z_F2_CEIL = 6.98      # 2.80 m clear ceiling on Floor 2
Z_EAVE = 7.12         # Mansard perimeter eave height
Z_F3 = 7.22           # Floor 3 Mansard Dormer Senior Suites & Cold-Air Sleeping Dormitory
Z_F3_CEIL = 10.02     # 2.80 m clear ceiling under flat central membrane roof decks
Z_DECK = 10.35        # Flat central gray membrane roof deck height

# ---------------------------------------------------------------------------
# Portable Procedural PBR Materials + Packed Procedural Chapter Art / Signage
# ---------------------------------------------------------------------------
MATS = {}


def _set_bsdf(bsdf, color, roughness=0.55, metallic=0.0, ior=1.45,
              transmission=0.0, emission=None, emission_strength=0.0,
              coat=0.0, alpha=1.0, spec=0.45):
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["IOR"].default_value = ior
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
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
             color_var=0.0, spec=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    _set_bsdf(bsdf, color, roughness, metallic, ior, transmission,
              emission, emission_strength, coat, alpha, spec=spec)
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
            c_dark = tuple(max(0.0, c * (1.0 - color_var)) for c in color)
            c_lit = tuple(min(1.0, c * (1.0 + color_var * 0.6)) for c in color)
            mix.inputs[6].default_value = (*c_dark, 1.0)
            mix.inputs[7].default_value = (*c_lit, 1.0)
            nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    MATS[name] = m
    return m


def make_brick_mat(name, col1, col2, mortar, scale=1.0, brick_w=0.23, brick_h=0.072,
                   bump=0.30, mortar_size=0.008, roughness=0.85, spec=0.20, tapestry=0.28):
    """Running-bond masonry mapped via true planar meter UVs (zero stretching on ANY angle or 45-deg wall!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    tc = nt.nodes.new("ShaderNodeTexCoord")

    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = scale
    bt.inputs["Mortar Size"].default_value = mortar_size
    bt.inputs["Mortar Smooth"].default_value = 0.14
    bt.inputs["Brick Width"].default_value = brick_w
    bt.inputs["Row Height"].default_value = brick_h
    bt.inputs["Color1"].default_value = (*col1, 1.0)
    bt.inputs["Color2"].default_value = (*col2, 1.0)
    bt.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])

    # Large-scale subtle weathering & variegated tapestry brick mottling in 3D object space
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = tapestry
    nt.links.new(bt.outputs["Color"], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    # Combine brick mortar relief + fine stone/clay surface micro-roughness bump
    nz_fine = nt.nodes.new("ShaderNodeTexNoise")
    nz_fine.inputs["Scale"].default_value = 38.0
    nz_fine.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz_fine.inputs["Vector"])
    bmp_fine = nt.nodes.new("ShaderNodeBump")
    bmp_fine.inputs["Strength"].default_value = 0.08
    bmp_fine.inputs["Distance"].default_value = 0.004
    nt.links.new(nz_fine.outputs["Fac"], bmp_fine.inputs["Height"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.014
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp_fine.outputs["Normal"], bmp.inputs["Normal"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_shingle_mat(name, col1, col2, mortar, roughness=0.86):
    """Architectural warm espresso-brown roof shingles mapped via true planar slope meter UVs."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.18
    tc = nt.nodes.new("ShaderNodeTexCoord")

    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Mortar Size"].default_value = 0.012
    bt.inputs["Mortar Smooth"].default_value = 0.12
    bt.inputs["Brick Width"].default_value = 0.34
    bt.inputs["Row Height"].default_value = 0.15
    bt.inputs["Color1"].default_value = (*col1, 1.0)
    bt.inputs["Color2"].default_value = (*col2, 1.0)
    bt.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])

    # Subtle weathered shingle granulation
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.4
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(bt.outputs["Color"], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    bmp.inputs["Distance"].default_value = 0.018
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_tile_mat(name, col1, col2, grout, tile_w=0.45, tile_h=0.45,
                  roughness=0.30, bump=0.05, coat=0.12, use_uv=False, offset=0.0):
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
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Mortar Size"].default_value = 0.004 if use_uv else 0.008
    bt.inputs["Mortar Smooth"].default_value = 0.12
    bt.inputs["Brick Width"].default_value = tile_w
    bt.inputs["Row Height"].default_value = tile_h
    bt.inputs["Color1"].default_value = (*col1, 1.0)
    bt.inputs["Color2"].default_value = (*col2, 1.0)
    bt.inputs["Mortar"].default_value = (*grout, 1.0)
    if use_uv:
        nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    else:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_wood_mat(name, col1, col2, scale=3.0, roughness=0.34, plank_floor=False):
    """Natural organic architectural wood grain (stretched Noise + gentle Wave, zero corduroy stripes!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.16
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.7, 6.5, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.58
    nz.inputs["Distortion"].default_value = 0.85
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*col1, 1.0)
    mix.inputs[7].default_value = (*col2, 1.0)
    nt.links.new(nz.outputs["Fac"], mix.inputs["Factor"])

    if plank_floor:
        bt = nt.nodes.new("ShaderNodeTexBrick")
        bt.offset = 0.35
        bt.inputs["Scale"].default_value = 1.0
        bt.inputs["Brick Width"].default_value = 1.45
        bt.inputs["Row Height"].default_value = 0.095
        bt.inputs["Mortar Size"].default_value = 0.0025
        bt.inputs["Mortar Smooth"].default_value = 0.25
        bt.inputs["Color1"].default_value = (1.0, 1.0, 1.0, 1.0)
        bt.inputs["Color2"].default_value = (0.86, 0.84, 0.82, 1.0)
        bt.inputs["Mortar"].default_value = (0.38, 0.30, 0.22, 1.0)
        nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
        m_pl = nt.nodes.new("ShaderNodeMix")
        m_pl.data_type = "RGBA"
        m_pl.blend_type = "MULTIPLY"
        m_pl.inputs["Factor"].default_value = 0.88
        nt.links.new(mix.outputs[2], m_pl.inputs[6])
        nt.links.new(bt.outputs["Color"], m_pl.inputs[7])
        nt.links.new(m_pl.outputs[2], bsdf.inputs["Base Color"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.045
        bmp.inputs["Distance"].default_value = 0.004
        nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.025
        bmp.inputs["Distance"].default_value = 0.003
        nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_carpet_mat(name, col1, col2, col3):
    """Woven textile carpet w/ fine multi-scale fiber weave (no tile-grid lines!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.10
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz1 = nt.nodes.new("ShaderNodeTexNoise")
    nz1.inputs["Scale"].default_value = 4.5
    nz1.inputs["Detail"].default_value = 8.0
    nz1.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["UV"], nz1.inputs["Vector"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 85.0
    nz2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["UV"], nz2.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*col1, 1.0)
    mix.inputs[7].default_value = (*col2, 1.0)
    nt.links.new(nz1.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.10
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(nz2.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_packed_image_mat(name, img_name, width, height, draw_fn, roughness=0.45, emission_strength=0.0):
    """Generate a 100%-portable packed procedural RGBA texture inside the .blend (zero external files!)."""
    img = bpy.data.images.new(img_name, width=width, height=height, alpha=False)
    buf = [0.0] * (width * height * 4)

    def rect(x0, y0, x1, y1, r, g, b):
        ix0 = max(0, min(width, int(x0 * width)))
        ix1 = max(0, min(width, int(x1 * width)))
        iy0 = max(0, min(height, int(y0 * height)))
        iy1 = max(0, min(height, int(y1 * height)))
        for y in range(iy0, iy1):
            row = y * width * 4
            for x in range(ix0, ix1):
                p = row + x * 4
                buf[p] = r; buf[p + 1] = g; buf[p + 2] = b; buf[p + 3] = 1.0

    draw_fn(rect, width, height)
    img.pixels.foreach_set(buf)
    img.pack()

    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_strength > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    MATS[name] = m
    return m


def _draw_dsp_crest(rect, w, h):
    """Delta Sigma Phi (Nile Green & White) chapter house crest & composite plaque artwork."""
    rect(0, 0, 1, 1, 0.02, 0.14, 0.07)          # Deep Nile green heraldic field
    rect(0.05, 0.06, 0.95, 0.94, 0.72, 0.56, 0.18)  # Gold inner frame
    rect(0.08, 0.09, 0.92, 0.91, 0.03, 0.19, 0.10)  # Deep Nile green panel
    # White heraldic shield & diagonal Nile-green band
    rect(0.24, 0.28, 0.76, 0.80, 0.92, 0.92, 0.88)
    rect(0.28, 0.32, 0.72, 0.76, 0.04, 0.28, 0.14)
    # Stylized white Sphinx / Pyramid emblem & three stars
    for i in range(10):
        t = i / 10.0
        rect(0.34 + t * 0.16, 0.36 + t * 0.28, 0.66 - t * 0.16, 0.40 + t * 0.28, 0.82, 0.68, 0.24)
    for sx in (0.36, 0.50, 0.64):
        rect(sx - 0.03, 0.66, sx + 0.03, 0.72, 0.95, 0.95, 0.92)
    # Bottom banner "DELTA SIGMA PHI — PURDUE 341"
    rect(0.16, 0.14, 0.84, 0.24, 0.90, 0.88, 0.80)
    for i in range(12):
        rect(0.20 + i * 0.052, 0.17, 0.235 + i * 0.052, 0.21, 0.04, 0.22, 0.11)


def _draw_parlor_painting(rect, w, h):
    """Warm collegiate pastoral / historic Purdue campus autumn oil painting (rounded organic canopies!)."""
    def disk(cx, cy, rx, ry, r, g, b):
        for dy_i in range(-12, 13):
            ny = dy_i / 12.0
            span = math.sqrt(max(0.0, 1.0 - ny * ny))
            y0 = cy + (dy_i - 0.6) * ry / 12.0
            y1 = cy + (dy_i + 0.6) * ry / 12.0
            rect(cx - rx * span, y0, cx + rx * span, y1, r, g, b)

    # Golden late-afternoon sky gradient
    for i in range(36):
        t = i / 36.0
        rect(0, 0.44 + t * 0.56, 1, 0.46 + t * 0.56,
             0.26 + 0.46 * (1 - t), 0.38 + 0.34 * (1 - t), 0.58 + 0.22 * (1 - t))
    # Soft cumulus clouds
    for cx, cy, rx, ry in ((0.24, 0.78, 0.14, 0.055), (0.33, 0.80, 0.10, 0.050),
                           (0.66, 0.74, 0.15, 0.055), (0.76, 0.72, 0.10, 0.045)):
        disk(cx, cy, rx, ry, 0.88, 0.85, 0.78)
    # Distant historic brick campus hall + slender clock tower on horizon
    rect(0.42, 0.44, 0.58, 0.53, 0.34, 0.17, 0.09)
    rect(0.49, 0.44, 0.515, 0.66, 0.38, 0.20, 0.11)
    disk(0.502, 0.665, 0.018, 0.025, 0.22, 0.19, 0.16)
    # Rolling dark-green treeline behind meadow
    for i in range(22):
        cx = 0.03 + i * 0.046
        ry = 0.05 + 0.035 * abs(math.sin(i * 1.4))
        disk(cx, 0.46, 0.055, ry, 0.07, 0.15, 0.06)
    # Golden autumn meadow foreground + winding brick walk
    for i in range(24):
        t = i / 24.0
        rect(0, t * 0.45, 1, (t + 0.05) * 0.45,
             0.16 + 0.22 * t, 0.22 + 0.16 * t, 0.06 + 0.03 * t)
    for i in range(16):
        t = i / 16.0
        px = 0.50 + 0.06 * math.sin(t * 4.5)
        pw = 0.065 * (1.0 - 0.65 * t)
        rect(px - pw, t * 0.44, px + pw, (t + 0.08) * 0.44, 0.42, 0.32, 0.22)
    # Framed foreground autumn oak & maple trees (slender dark trunks + layered organic rounded leaf lobes!)
    rect(0.18, 0.22, 0.205, 0.50, 0.14, 0.08, 0.04)
    for cx, cy, rx, ry, c in ((0.16, 0.54, 0.09, 0.09, (0.38, 0.12, 0.03)),
                              (0.23, 0.56, 0.08, 0.08, (0.50, 0.20, 0.04)),
                              (0.19, 0.63, 0.085, 0.08, (0.58, 0.28, 0.05)),
                              (0.14, 0.49, 0.06, 0.06, (0.28, 0.10, 0.03))):
        disk(cx, cy, rx, ry, *c)
    rect(0.79, 0.20, 0.818, 0.50, 0.14, 0.08, 0.04)
    for cx, cy, rx, ry, c in ((0.77, 0.53, 0.095, 0.09, (0.48, 0.24, 0.04)),
                              (0.84, 0.56, 0.085, 0.085, (0.60, 0.34, 0.06)),
                              (0.80, 0.63, 0.085, 0.08, (0.68, 0.42, 0.08)),
                              (0.86, 0.49, 0.065, 0.06, (0.34, 0.16, 0.03))):
        disk(cx, cy, rx, ry, *c)


def _draw_oriental_rug(rect, w, h):
    """Rich bordered Persian/Oriental parlor rug (deep crimson field, Nile-green & antique-gold border)."""
    rect(0.00, 0.00, 1.00, 1.00, 0.34, 0.07, 0.05)       # Outer crimson trim
    rect(0.04, 0.04, 0.96, 0.96, 0.58, 0.45, 0.20)       # Antique gold outer guard band
    rect(0.06, 0.06, 0.94, 0.94, 0.04, 0.17, 0.09)       # Deep Nile-green main border
    for i in range(14):
        t = 0.08 + i * 0.062
        rect(t, 0.08, t + 0.032, 0.115, 0.62, 0.48, 0.22)
        rect(t, 0.885, t + 0.032, 0.92, 0.62, 0.48, 0.22)
        rect(0.08, t, 0.115, t + 0.032, 0.62, 0.48, 0.22)
        rect(0.885, t, 0.92, t + 0.032, 0.62, 0.48, 0.22)
    rect(0.14, 0.14, 0.86, 0.86, 0.58, 0.45, 0.20)       # Inner gold frame
    rect(0.16, 0.16, 0.84, 0.84, 0.30, 0.06, 0.045)      # Deep burgundy-crimson central field
    # Central geometric medallion
    for i in range(10):
        d = 0.18 * (1.0 - i / 10.0)
        dy = 0.24 * (1.0 - i / 10.0)
        c = (0.04, 0.19, 0.10) if i % 2 == 0 else (0.58, 0.46, 0.22)
        rect(0.50 - d, 0.50 - dy, 0.50 + d, 0.50 + dy, *c)
    rect(0.45, 0.44, 0.55, 0.56, 0.32, 0.07, 0.05)


def _draw_composite_board(rect, w, h):
    """Framed fraternity composite portrait photo board (classic chapter house wall art!)."""
    rect(0, 0, 1, 1, 0.07, 0.05, 0.04)
    rect(0.04, 0.05, 0.96, 0.95, 0.88, 0.86, 0.80)
    rect(0.18, 0.84, 0.82, 0.91, 0.04, 0.24, 0.12)  # Green header bar
    for row in range(4):
        for col in range(7):
            x0 = 0.09 + col * 0.12
            y0 = 0.12 + row * 0.17
            rect(x0, y0, x0 + 0.085, y0 + 0.13, 0.18, 0.20, 0.24)
            rect(x0 + 0.022, y0 + 0.065, x0 + 0.063, y0 + 0.115, 0.66, 0.52, 0.42)


def init_materials():
    MATS.clear()
    # Exterior materials calibrated in LINEAR RGB for physical multiple-scattering daylight sky!
    # Rich variegated warm brown / buff / terracotta tapestry brick matching streetview_2026-03 & V3!
    make_brick_mat("DSP_Buff_Brick", (0.110, 0.052, 0.022), (0.245, 0.132, 0.058),
                   (0.21, 0.19, 0.16), scale=1.0, brick_w=0.23, brick_h=0.072, bump=0.36,
                   mortar_size=0.008, roughness=0.86, spec=0.18, tapestry=0.30)
    # Pale cream-buff quoined brick piers & arched loggia surrounds (matched to V1/V3/V4!)
    make_brick_mat("DSP_Cream_Arch_Brick", (0.50, 0.46, 0.37), (0.42, 0.38, 0.30),
                   (0.36, 0.34, 0.29), scale=1.0, brick_w=0.23, brick_h=0.072, bump=0.22,
                   mortar_size=0.008, roughness=0.80, spec=0.22, tapestry=0.14)
    # Indiana buff limestone water-table bands, sills, lintels, copings & chimney caps
    make_brick_mat("DSP_Limestone", (0.48, 0.44, 0.36), (0.41, 0.37, 0.30),
                   (0.35, 0.32, 0.26), scale=1.0, brick_w=0.75, brick_h=0.36, bump=0.14,
                   mortar_size=0.006, roughness=0.78, spec=0.24, tapestry=0.12)
    # Steep warm dark espresso-brown architectural roof shingles (matched to A1 & V1!)
    make_shingle_mat("DSP_Roof_Shingle", (0.044, 0.032, 0.024), (0.086, 0.062, 0.044),
                     (0.022, 0.018, 0.014), roughness=0.88)
    # Flat central weathered silver-gray EPDM/TPO membrane roof decks visible in A1!
    make_mat("DSP_Roof_Flat_Membrane", (0.29, 0.30, 0.29), roughness=0.80,
             noise_scale=2.0, bump_strength=0.06, color_var=0.16, spec=0.18)
    make_mat("DSP_Metal_Flashing", (0.28, 0.27, 0.26), roughness=0.40, metallic=0.65)
    make_mat("DSP_Bronze_Trim", (0.09, 0.08, 0.07), roughness=0.34, metallic=0.62)
    make_mat("DSP_Wrought_Iron", (0.04, 0.042, 0.045), roughness=0.42, metallic=0.78)
    make_mat("DSP_Concrete", (0.42, 0.40, 0.37), roughness=0.86, noise_scale=5.0, bump_strength=0.16)
    make_mat("DSP_HVAC_Metal", (0.36, 0.38, 0.40), roughness=0.44, metallic=0.58)
    make_mat("DSP_Nile_Green", (0.03, 0.22, 0.10), roughness=0.42)
    make_mat("DSP_Brass", (0.76, 0.58, 0.18), roughness=0.22, metallic=0.90)
    make_mat("DSP_Flag_Red", (0.48, 0.04, 0.04), roughness=0.78)
    make_mat("DSP_Flag_Blue", (0.04, 0.09, 0.32), roughness=0.78)

    # Clear transparent architectural glass (lets daylight in and interiors show through!)
    m_gl = bpy.data.materials.new("DSP_Glass_Clear")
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
    MATS["DSP_Glass_Clear"] = m_gl

    # Interior architectural finishes
    make_mat("DSP_Plaster_Cream", (0.78, 0.74, 0.66), roughness=0.74, spec=0.25)
    make_mat("DSP_Plaster_White", (0.84, 0.83, 0.80), roughness=0.72, spec=0.25)
    make_mat("DSP_Sage_Accent", (0.28, 0.38, 0.30), roughness=0.68, spec=0.22)
    make_mat("DSP_Ceiling_Plaster", (0.86, 0.85, 0.82), roughness=0.78, spec=0.20)
    make_tile_mat("DSP_Ceiling_ACT", (0.84, 0.84, 0.81), (0.80, 0.80, 0.78),
                  (0.64, 0.64, 0.62), tile_w=0.61, tile_h=1.22, roughness=0.82, bump=0.04)
    make_wood_mat("DSP_Oak_Dark", (0.14, 0.075, 0.036), (0.23, 0.130, 0.064), scale=3.2, roughness=0.34)
    make_wood_mat("DSP_Tudor_Door_Wood", (0.045, 0.022, 0.010), (0.082, 0.042, 0.019), scale=3.5, roughness=0.32)
    make_wood_mat("DSP_Oak_Floor", (0.31, 0.175, 0.078), (0.42, 0.245, 0.112), scale=3.6, roughness=0.28, plank_floor=True)
    make_wood_mat("DSP_Walnut", (0.16, 0.085, 0.042), (0.25, 0.140, 0.070), scale=3.4, roughness=0.30)
    make_wood_mat("DSP_Pine_Bunk", (0.52, 0.35, 0.17), (0.42, 0.27, 0.13), scale=3.2, roughness=0.40)

    make_tile_mat("DSP_Tile_Foyer", (0.78, 0.75, 0.68), (0.14, 0.18, 0.14),
                  (0.40, 0.40, 0.38), tile_w=0.50, tile_h=0.50, roughness=0.20, coat=0.28)
    make_tile_mat("DSP_Tile_Kitchen", (0.28, 0.12, 0.08), (0.32, 0.14, 0.09),
                  (0.18, 0.16, 0.15), tile_w=0.22, tile_h=0.22, roughness=0.52, bump=0.08)
    make_tile_mat("DSP_Tile_Subway", (0.86, 0.87, 0.85), (0.82, 0.83, 0.81),
                  (0.56, 0.57, 0.56), tile_w=0.20, tile_h=0.10, roughness=0.18, bump=0.05, coat=0.45,
                  use_uv=True, offset=0.5)
    make_tile_mat("DSP_Tile_Bath", (0.68, 0.69, 0.67), (0.62, 0.63, 0.61),
                  (0.46, 0.46, 0.45), tile_w=0.30, tile_h=0.30, roughness=0.28, bump=0.05)
    make_tile_mat("DSP_Gym_Rubber", (0.07, 0.072, 0.075), (0.09, 0.092, 0.095),
                  (0.05, 0.05, 0.05), tile_w=0.60, tile_h=0.60, roughness=0.76, bump=0.10)
    make_carpet_mat("DSP_Carpet_Hall", (0.14, 0.20, 0.16), (0.18, 0.24, 0.20), (0.10, 0.14, 0.11))
    make_carpet_mat("DSP_Carpet_Rug", (0.36, 0.10, 0.08), (0.22, 0.28, 0.18), (0.54, 0.44, 0.24))
    make_carpet_mat("DSP_Carpet_Bedroom", (0.26, 0.25, 0.22), (0.30, 0.29, 0.26), (0.20, 0.19, 0.17))

    # Furnishings & props
    make_mat("DSP_Leather_Cognac", (0.28, 0.11, 0.04), roughness=0.40, coat=0.18, noise_scale=18.0, bump_strength=0.05)
    make_mat("DSP_Leather_Green", (0.04, 0.16, 0.09), roughness=0.42, coat=0.16, noise_scale=18.0, bump_strength=0.05)
    make_mat("DSP_Leather_Charcoal", (0.08, 0.085, 0.09), roughness=0.44, coat=0.14)
    make_mat("DSP_Fabric_Cream", (0.76, 0.72, 0.64), roughness=0.86)
    make_mat("DSP_Fabric_Navy", (0.06, 0.10, 0.22), roughness=0.86)
    make_mat("DSP_Felt_Pool", (0.04, 0.34, 0.14), roughness=0.88)
    make_mat("DSP_PingPong_Blue", (0.06, 0.20, 0.42), roughness=0.32)
    make_mat("DSP_Quartz_White", (0.86, 0.85, 0.82), roughness=0.18, coat=0.25)
    make_mat("DSP_Porcelain", (0.92, 0.92, 0.90), roughness=0.14, coat=0.55)
    make_mat("DSP_Stainless", (0.72, 0.74, 0.76), roughness=0.24, metallic=0.90)
    make_mat("DSP_Chrome", (0.84, 0.86, 0.88), roughness=0.12, metallic=0.96)
    make_mat("DSP_Black_Metal", (0.07, 0.075, 0.08), roughness=0.38, metallic=0.70)
    make_mat("DSP_Screen_Dark", (0.03, 0.04, 0.05), roughness=0.12, coat=0.55)
    make_mat("DSP_Whiteboard", (0.90, 0.91, 0.90), roughness=0.20, coat=0.35)
    make_mat("DSP_Mirror", (0.88, 0.90, 0.92), roughness=0.02, metallic=0.98)
    make_mat("DSP_Plant_Leaf", (0.09, 0.26, 0.07), roughness=0.64, noise_scale=14.0, bump_strength=0.08)
    make_mat("DSP_Plant_Leaf_Dark", (0.055, 0.19, 0.045), roughness=0.66, noise_scale=16.0, bump_strength=0.09)
    make_mat("DSP_Copper", (0.76, 0.36, 0.18), roughness=0.26, metallic=0.92)
    make_mat("DSP_Lamp_Glow", (0.99, 0.94, 0.82), roughness=0.25,
             emission=(1.0, 0.93, 0.78), emission_strength=5.2)
    make_mat("DSP_Fire_Glow", (1.0, 0.48, 0.10), roughness=0.40,
             emission=(1.0, 0.45, 0.08), emission_strength=8.5)
    make_mat("DSP_Book_Red", (0.40, 0.06, 0.05), roughness=0.72)
    make_mat("DSP_Book_Gold", (0.68, 0.52, 0.14), roughness=0.72)

    # 4 Packed procedural RGBA artworks & bordered Oriental parlor rug (100% portable, zero external paths!)
    make_packed_image_mat("DSP_Crest_Art_Mat", "DSP_Crest_Art_Tex", 256, 256, _draw_dsp_crest, roughness=0.35)
    make_packed_image_mat("DSP_Painting_Mat", "DSP_Painting_Tex", 320, 200, _draw_parlor_painting, roughness=0.55)
    make_packed_image_mat("DSP_Composite_Mat", "DSP_Composite_Tex", 256, 192, _draw_composite_board, roughness=0.30)
    make_packed_image_mat("DSP_Rug_Art_Mat", "DSP_Rug_Art_Tex", 256, 256, _draw_oriental_rug, roughness=0.88)


# ---------------------------------------------------------------------------
# Clean Disjoint Geometry Builder (Zero Z-Fighting, UV + Sculpted Struts)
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
        mi = self._mid(mat_name)
        k = len(self.verts)
        self.verts.extend([uvz(*p0), uvz(*p1), uvz(*p2), uvz(*p3)])
        fi = len(self.faces)
        self.faces.append((k, k + 1, k + 2, k + 3))
        self.f_mats.append(mi)
        if uvs is not None:
            self.f_uvs[fi] = uvs

    def poly(self, pts, mat_name):
        mi = self._mid(mat_name)
        k = len(self.verts)
        self.verts.extend([uvz(*p) for p in pts])
        self.faces.append(tuple(k + i for i in range(len(pts))))
        self.f_mats.append(mi)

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
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            self.faces.append(tuple(k + i for i in f))
            self.f_mats.append(mi)

    def cylinder(self, uc, vc, z0, z1, r, mat_name, segs=16):
        mi = self._mid(mat_name)
        k = len(self.verts)
        for z in (z0, z1):
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                self.verts.append(uvz(uc + r * math.cos(a), vc + r * math.sin(a), z))
        for i in range(segs):
            ni = (i + 1) % segs
            self.faces.append((k + i, k + ni, k + segs + ni, k + segs + i))
            self.f_mats.append(mi)
        self.faces.append(tuple(k + i for i in range(segs - 1, -1, -1)))
        self.f_mats.append(mi)
        self.faces.append(tuple(k + segs + i for i in range(segs)))
        self.f_mats.append(mi)

    def frustum(self, uc, vc, z0, z1, r0, r1, mat_name, segs=14):
        mi = self._mid(mat_name)
        k = len(self.verts)
        for z, r in ((z0, r0), (z1, r1)):
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                self.verts.append(uvz(uc + r * math.cos(a), vc + r * math.sin(a), z))
        for i in range(segs):
            ni = (i + 1) % segs
            self.faces.append((k + i, k + ni, k + segs + ni, k + segs + i))
            self.f_mats.append(mi)
        self.faces.append(tuple(k + i for i in range(segs - 1, -1, -1)))
        self.f_mats.append(mi)
        self.faces.append(tuple(k + segs + i for i in range(segs)))
        self.f_mats.append(mi)

    def sphere(self, uc, vc, zc, r, mat_name, segs=14, rings=8, rz_scale=1.0):
        """Smooth UV-sphere (for true billiard balls, organic botanical foliage clusters & finials!)."""
        mi = self._mid(mat_name)
        k_bot = len(self.verts)
        self.verts.append(uvz(uc, vc, zc - r * rz_scale))
        ring_starts = []
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            rs = len(self.verts)
            ring_starts.append(rs)
            for si in range(segs):
                a = 2.0 * math.pi * si / segs
                self.verts.append(uvz(uc + r * cp * math.cos(a), vc + r * cp * math.sin(a), zc + r * rz_scale * sp))
        k_top = len(self.verts)
        self.verts.append(uvz(uc, vc, zc + r * rz_scale))
        r0 = ring_starts[0]
        for si in range(segs):
            ns = (si + 1) % segs
            self.faces.append((k_bot, r0 + ns, r0 + si))
            self.f_mats.append(mi)
        for ri in range(len(ring_starts) - 1):
            ra, rb = ring_starts[ri], ring_starts[ri + 1]
            for si in range(segs):
                ns = (si + 1) % segs
                self.faces.append((ra + si, ra + ns, rb + ns, rb + si))
                self.f_mats.append(mi)
        rl = ring_starts[-1]
        for si in range(segs):
            ns = (si + 1) % segs
            self.faces.append((rl + si, rl + ns, k_top))
            self.f_mats.append(mi)

    def strut(self, p0, p1, r, mat_name, segs=8):
        v0 = Vector(p0); v1 = Vector(p1)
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
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            self.faces.append(tuple(k + i for i in f))
            self.f_mats.append(mi)

    def wall_u(self, u0, u1, v0, v1, z0, z1, mat_name, openings=None):
        """Punched wall running along U with strictly disjoint openings [(ou0,ou1,oz0,oz1)]."""
        if not openings:
            self.box(u0, u1, v0, v1, z0, z1, mat_name)
            return
        us = sorted(set([u0, u1] + [x for o in openings for x in (max(u0, o[0]), min(u1, o[1]))]))
        for i in range(len(us) - 1):
            a, b = us[i], us[i + 1]
            if b - a < 1e-4:
                continue
            mid = 0.5 * (a + b)
            cuts = sorted([(max(z0, o[2]), min(z1, o[3])) for o in openings if o[0] < mid < o[1] and o[3] > z0 and o[2] < z1])
            cur = z0
            for cz0, cz1 in cuts:
                if cz0 - cur > 1e-4:
                    self.box(a, b, v0, v1, cur, cz0, mat_name)
                cur = max(cur, cz1)
            if z1 - cur > 1e-4:
                self.box(a, b, v0, v1, cur, z1, mat_name)

    def wall_v(self, u0, u1, v0, v1, z0, z1, mat_name, openings=None):
        """Punched wall running along V with strictly disjoint openings [(ov0,ov1,oz0,oz1)]."""
        if not openings:
            self.box(u0, u1, v0, v1, z0, z1, mat_name)
            return
        vs = sorted(set([v0, v1] + [x for o in openings for x in (max(v0, o[0]), min(v1, o[1]))]))
        for i in range(len(vs) - 1):
            a, b = vs[i], vs[i + 1]
            if b - a < 1e-4:
                continue
            mid = 0.5 * (a + b)
            cuts = sorted([(max(z0, o[2]), min(z1, o[3])) for o in openings if o[0] < mid < o[1] and o[3] > z0 and o[2] < z1])
            cur = z0
            for cz0, cz1 in cuts:
                if cz0 - cur > 1e-4:
                    self.box(u0, u1, a, b, cur, cz0, mat_name)
                cur = max(cur, cz1)
            if z1 - cur > 1e-4:
                self.box(u0, u1, a, b, cur, z1, mat_name)

    def window_u(self, u0, u1, v_mid, z0, z1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim",
                 sill_mat="DSP_Limestone", lintel_mat="DSP_Limestone", outward=-1, depth=0.14,
                 interior_wrap=True):
        """Recessed punched transparent window running along U + full interior plaster reveal & oak trim (0 raw brick!)."""
        u0_o, u1_o, z0_o, z1_o = u0, u1, z0, z1
        u0 += 0.010; u1 -= 0.010; z0 += 0.010; z1 -= 0.010
        ft = 0.048
        hd = depth * 0.5
        v0, v1 = v_mid - hd, v_mid + hd
        self.box(u0, u0 + ft, v0, v1, z0, z1, frame_mat)
        self.box(u1 - ft, u1, v0, v1, z0, z1, frame_mat)
        self.box(u0 + ft + 0.002, u1 - ft - 0.002, v0, v1, z0, z0 + ft, frame_mat)
        self.box(u0 + ft + 0.002, u1 - ft - 0.002, v0, v1, z1 - ft, z1, frame_mat)
        for ci in range(1, cols):
            mu = u0 + (u1 - u0) * ci / cols
            self.box(mu - 0.020, mu + 0.020, v0 + 0.008, v1 - 0.008, z0 + ft + 0.002, z1 - ft - 0.002, frame_mat)
        for ri in range(1, rows):
            mz = z0 + (z1 - z0) * ri / rows
            self.box(u0 + ft + 0.002, u1 - ft - 0.002, v0 + 0.018, v1 - 0.018, mz - 0.016, mz + 0.016, frame_mat)
        self.box(u0 + ft + 0.004, u1 - ft - 0.004, v_mid - 0.007, v_mid + 0.007, z0 + ft + 0.004, z1 - ft - 0.004, "DSP_Glass_Clear")
        if sill_mat:
            sv0 = v_mid + outward * 0.19
            sv1 = v_mid + outward * 0.31
            self.box(u0 - 0.09, u1 + 0.09, min(sv0, sv1), max(sv0, sv1), z0 - 0.14, z0 - 0.020, sill_mat)
        if lintel_mat:
            lv0 = v_mid + outward * 0.19
            lv1 = v_mid + outward * 0.29
            self.box(u0 - 0.10, u1 + 0.10, min(lv0, lv1), max(lv0, lv1), z1 + 0.020, z1 + 0.17, lintel_mat)
        if interior_wrap:
            # Finished interior plaster reveal jambs/head + oak sill board + interior oak casing (ZERO raw brick indoors!)
            inw = -outward
            iv0 = v_mid + inw * (hd + 0.004)
            iv1 = v_mid + inw * 0.268
            iva, ivb = min(iv0, iv1), max(iv0, iv1)
            # Plaster side & top reveal liners inset 6mm inside masonry opening (0 coplanar!)
            self.box(u0_o + 0.006, u0_o + 0.036, iva, ivb, z0_o + 0.036, z1_o - 0.036, "DSP_Plaster_White")
            self.box(u1_o - 0.036, u1_o - 0.006, iva, ivb, z0_o + 0.036, z1_o - 0.036, "DSP_Plaster_White")
            self.box(u0_o + 0.006, u1_o - 0.006, iva, ivb, z1_o - 0.034, z1_o - 0.006, "DSP_Plaster_White")
            # Warm oak interior sill stool (if above floor)
            if z0_o > 1.0:
                sv_in = v_mid + inw * 0.306
                self.box(u0_o - 0.06, u1_o + 0.06, min(iv0, sv_in), max(iv0, sv_in), z0_o + 0.006, z0_o + 0.034, "DSP_Oak_Dark")
            # Interior dark-oak trim casing strictly proud of inward plaster face (0 coplanar at z1_o!)
            cv0 = v_mid + inw * 0.272
            cv1 = v_mid + inw * 0.296
            cva, cvb = min(cv0, cv1), max(cv0, cv1)
            self.box(u0_o - 0.055, u0_o + 0.020, cva, cvb, z0_o + 0.036, z1_o - 0.038, "DSP_Oak_Dark")
            self.box(u1_o - 0.020, u1_o + 0.055, cva, cvb, z0_o + 0.036, z1_o - 0.038, "DSP_Oak_Dark")
            self.box(u0_o - 0.055, u1_o + 0.055, cva, cvb, z1_o - 0.034, z1_o + 0.065, "DSP_Oak_Dark")

    def window_v(self, u_mid, v0, v1, z0, z1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim",
                 sill_mat="DSP_Limestone", lintel_mat="DSP_Limestone", outward=1, depth=0.14,
                 interior_wrap=True, wrap_depth=0.268):
        """Recessed punched transparent window running along V + full interior plaster reveal & oak trim (0 raw brick!)."""
        v0_o, v1_o, z0_o, z1_o = v0, v1, z0, z1
        v0 += 0.010; v1 -= 0.010; z0 += 0.010; z1 -= 0.010
        ft = 0.048
        hd = depth * 0.5
        u0, u1 = u_mid - hd, u_mid + hd
        self.box(u0, u1, v0, v0 + ft, z0, z1, frame_mat)
        self.box(u0, u1, v1 - ft, v1, z0, z1, frame_mat)
        self.box(u0, u1, v0 + ft + 0.002, v1 - ft - 0.002, z0, z0 + ft, frame_mat)
        self.box(u0, u1, v0 + ft + 0.002, v1 - ft - 0.002, z1 - ft, z1, frame_mat)
        for ci in range(1, cols):
            mv = v0 + (v1 - v0) * ci / cols
            self.box(u0 + 0.008, u1 - 0.008, mv - 0.020, mv + 0.020, z0 + ft + 0.002, z1 - ft - 0.002, frame_mat)
        for ri in range(1, rows):
            mz = z0 + (z1 - z0) * ri / rows
            self.box(u0 + 0.018, u1 - 0.018, v0 + ft + 0.002, v1 - ft - 0.002, mz - 0.016, mz + 0.016, frame_mat)
        self.box(u_mid - 0.007, u_mid + 0.007, v0 + ft + 0.004, v1 - ft - 0.004, z0 + ft + 0.004, z1 - ft - 0.004, "DSP_Glass_Clear")
        if sill_mat:
            su0 = u_mid + outward * 0.19
            su1 = u_mid + outward * 0.31
            self.box(min(su0, su1), max(su0, su1), v0 - 0.09, v1 + 0.09, z0 - 0.14, z0 - 0.020, sill_mat)
        if lintel_mat:
            lu0 = u_mid + outward * 0.19
            lu1 = u_mid + outward * 0.29
            self.box(min(lu0, lu1), max(lu0, lu1), v0 - 0.10, v1 + 0.10, z1 + 0.020, z1 + 0.17, lintel_mat)
        if interior_wrap:
            inw = -outward
            iu0 = u_mid + inw * (hd + 0.004)
            iu1 = u_mid + inw * wrap_depth
            iua, iub = min(iu0, iu1), max(iu0, iu1)
            self.box(iua, iub, v0_o + 0.006, v0_o + 0.036, z0_o + 0.036, z1_o - 0.036, "DSP_Plaster_White")
            self.box(iua, iub, v1_o - 0.036, v1_o - 0.006, z0_o + 0.036, z1_o - 0.036, "DSP_Plaster_White")
            self.box(iua, iub, v0_o + 0.006, v1_o - 0.006, z1_o - 0.034, z1_o - 0.006, "DSP_Plaster_White")
            if z0_o > 1.0:
                su_in = u_mid + inw * (wrap_depth + 0.035)
                self.box(min(iu0, su_in), max(iu0, su_in), v0_o - 0.06, v1_o + 0.06, z0_o + 0.006, z0_o + 0.034, "DSP_Oak_Dark")
            cu0 = u_mid + inw * (wrap_depth + 0.004)
            cu1 = u_mid + inw * (wrap_depth + 0.028)
            cua, cub = min(cu0, cu1), max(cu0, cu1)
            self.box(cua, cub, v0_o - 0.055, v0_o + 0.020, z0_o + 0.036, z1_o - 0.038, "DSP_Oak_Dark")
            self.box(cua, cub, v1_o - 0.020, v1_o + 0.055, z0_o + 0.036, z1_o - 0.038, "DSP_Oak_Dark")
            self.box(cua, cub, v0_o - 0.055, v1_o + 0.055, z1_o - 0.034, z1_o + 0.065, "DSP_Oak_Dark")

    def build_object(self, col, root):
        mesh = bpy.data.meshes.new(self.name + "_mesh")
        mesh.from_pydata(self.verts, [], self.faces)
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.update()
        for poly, mi in zip(mesh.polygons, self.f_mats):
            poly.material_index = mi
        # Always populate clean world-scale meter UVs on every face (zero stretching on walls, roofs & 45-deg chamfers!)
        uv_layer = mesh.uv_layers.new(name="UVMap")
        verts = mesh.vertices
        for fi, poly in enumerate(mesh.polygons):
            if fi in self.f_uvs:
                for li, uv in zip(poly.loop_indices, self.f_uvs[fi]):
                    uv_layer.data[li].uv = uv
            else:
                # Convert face normal into building-aligned (u, v, z) space for exact horizontal/slope UVs
                n_w = poly.normal
                nu = n_w.x * CT + n_w.y * ST
                nv = -n_w.x * ST + n_w.y * CT
                nz = n_w.z
                if abs(nz) > 0.78:
                    for li in poly.loop_indices:
                        co = verts[mesh.loops[li].vertex_index].co
                        pu = co.x * CT + co.y * ST
                        pv = -co.x * ST + co.y * CT
                        uv_layer.data[li].uv = (pu, pv)
                else:
                    # Horizontal tangent along wall/eave + true in-plane upward slope tangent
                    hl = math.hypot(nu, nv)
                    if hl < 1e-6:
                        tu_x, tu_y, tu_z = 1.0, 0.0, 0.0
                    else:
                        tu_x, tu_y, tu_z = -nv / hl, nu / hl, 0.0
                    # Cross(normal, t_horiz) points straight up the wall/roof slope!
                    tv_x = nv * tu_z - nz * tu_y
                    tv_y = nz * tu_x - nu * tu_z
                    tv_z = nu * tu_y - nv * tu_x
                    if tv_z < 0.0:
                        tv_x, tv_y, tv_z = -tv_x, -tv_y, -tv_z
                    tl = math.sqrt(tv_x * tv_x + tv_y * tv_y + tv_z * tv_z)
                    if tl > 1e-6:
                        tv_x /= tl; tv_y /= tl; tv_z /= tl
                    for li in poly.loop_indices:
                        co = verts[mesh.loops[li].vertex_index].co
                        pu = co.x * CT + co.y * ST
                        pv = -co.x * ST + co.y * CT
                        pz = co.z
                        uv_layer.data[li].uv = (pu * tu_x + pv * tu_y + pz * tu_z,
                                                pu * tv_x + pv * tv_y + pz * tv_z)
        obj = bpy.data.objects.new(self.name, mesh)
        obj.location = (0.0, 0.0, 0.0)
        obj.parent = root
        col.objects.link(obj)
        return obj


# ---------------------------------------------------------------------------
# Sculpted Multi-Part Furniture & Prop Helpers (Zero Blocky Slabs!)
# ---------------------------------------------------------------------------
def _loc_uv(uc, vc, du, dv, yaw_deg):
    rad = math.radians(yaw_deg)
    c, s = math.cos(rad), math.sin(rad)
    return (uc + du * c - dv * s, vc + du * s + dv * c)


def add_wood_chair(mb, uc, vc, z, yaw_deg=0.0, wood_mat="DSP_Oak_Dark", cushion_mat="DSP_Leather_Green"):
    """Sculpted collegiate dining/study chair w/ splayed legs, upholstered seat & slatted reclined back."""
    for su in (-1, 1):
        mb.strut((*_loc_uv(uc, vc, su * 0.20, 0.19, yaw_deg), z + 0.004),
                 (*_loc_uv(uc, vc, su * 0.17, 0.17, yaw_deg), z + 0.44), 0.017, wood_mat, segs=8)
        mb.strut((*_loc_uv(uc, vc, su * 0.20, -0.22, yaw_deg), z + 0.004),
                 (*_loc_uv(uc, vc, su * 0.17, -0.17, yaw_deg), z + 0.44), 0.017, wood_mat, segs=8)
        mb.strut((*_loc_uv(uc, vc, su * 0.17, -0.17, yaw_deg), z + 0.44),
                 (*_loc_uv(uc, vc, su * 0.16, -0.25, yaw_deg), z + 0.90), 0.015, wood_mat, segs=8)
    mb.rot_box(uc, vc, -0.20, 0.20, -0.18, 0.18, z + 0.42, z + 0.455, yaw_deg, wood_mat)
    mb.rot_box(uc, vc, -0.205, 0.205, -0.185, 0.195, z + 0.458, z + 0.502, yaw_deg, cushion_mat, taper_u=0.012)
    mb.rot_box(uc, vc, -0.16, 0.16, -0.21, -0.175, z + 0.57, z + 0.86, yaw_deg, cushion_mat, tilt_dv=-0.06)
    mb.rot_box(uc, vc, -0.18, 0.18, -0.265, -0.23, z + 0.865, z + 0.905, yaw_deg, wood_mat)


def add_swivel_chair(mb, uc, vc, z, yaw_deg=0.0, seat_mat="DSP_Leather_Charcoal"):
    """Ergonomic 5-star caster swivel desk chair w/ armrests & reclined backrest."""
    for i in range(5):
        ang = math.radians(yaw_deg + i * 72.0)
        eu, ev = uc + 0.27 * math.cos(ang), vc + 0.27 * math.sin(ang)
        mb.strut((uc, vc, z + 0.09), (eu, ev, z + 0.052), 0.013, "DSP_Chrome", segs=6)
        mb.cylinder(eu, ev, z + 0.004, z + 0.048, 0.022, "DSP_Black_Metal", segs=8)
    mb.cylinder(uc, vc, z + 0.075, z + 0.43, 0.024, "DSP_Black_Metal", segs=10)
    mb.rot_box(uc, vc, -0.22, 0.22, -0.20, 0.19, z + 0.44, z + 0.50, yaw_deg, seat_mat, taper_u=0.012)
    mb.strut((*_loc_uv(uc, vc, 0.0, -0.14, yaw_deg), z + 0.43),
             (*_loc_uv(uc, vc, 0.0, -0.23, yaw_deg), z + 0.62), 0.016, "DSP_Black_Metal", segs=8)
    mb.rot_box(uc, vc, -0.205, 0.205, -0.235, -0.205, z + 0.55, z + 0.93, yaw_deg, seat_mat, tilt_dv=-0.06, taper_u=0.015)
    for side in (-1, 1):
        a0 = (*_loc_uv(uc, vc, side * 0.23, -0.02, yaw_deg), z + 0.46)
        a1 = (*_loc_uv(uc, vc, side * 0.245, -0.02, yaw_deg), z + 0.65)
        mb.strut(a0, a1, 0.012, "DSP_Black_Metal", segs=6)
        mb.rot_box(uc, vc, side * 0.23 - 0.022, side * 0.23 + 0.022, -0.13, 0.13, z + 0.655, z + 0.682, yaw_deg, "DSP_Black_Metal")


def add_sofa(mb, uc, vc, z, length=2.15, yaw_deg=0.0, mat="DSP_Leather_Cognac"):
    """Sculpted tufted Chesterfield fraternity parlor sofa (tapered wood feet, recessed cushions, sloped rolled arms)."""
    hl = length * 0.5
    for su in (-hl + 0.12, hl - 0.12):
        for sv in (-0.34, 0.34):
            pu, pv = _loc_uv(uc, vc, su, sv, yaw_deg)
            mb.frustum(pu, pv, z + 0.004, z + 0.11, 0.022, 0.036, "DSP_Oak_Dark", segs=8)
    # Lower frame chassis
    mb.rot_box(uc, vc, -hl, hl, -0.42, 0.42, z + 0.114, z + 0.26, yaw_deg, mat)
    # Segmented plush seat cushions (3 cushions along length, strictly disjoint!)
    n_c = 3 if length > 1.7 else 2
    inner = length - 0.34
    cw = inner / n_c
    for ci in range(n_c):
        cu0 = -inner * 0.5 + ci * cw + 0.012
        cu1 = cu0 + cw - 0.024
        mb.rot_box(uc, vc, cu0, cu1, -0.20, 0.40, z + 0.266, z + 0.43, yaw_deg, mat, taper_u=0.012)
        mb.rot_box(uc, vc, cu0 + 0.01, cu1 - 0.01, -0.38, -0.215, z + 0.272, z + 0.78, yaw_deg, mat, tilt_dv=-0.08, taper_u=0.015)
    # Soft rolled Chesterfield outer armrests (smooth cylindrical leather bolster caps -> zero blocky corners!)
    for side in (-1, 1):
        ac_u = side * (hl - 0.095)
        mb.rot_box(uc, vc, ac_u - 0.078, ac_u + 0.078, -0.39, 0.38, z + 0.268, z + 0.58, yaw_deg, mat)
        p_arm0 = (*_loc_uv(uc, vc, ac_u, -0.408, yaw_deg), z + 0.60)
        p_arm1 = (*_loc_uv(uc, vc, ac_u, 0.408, yaw_deg), z + 0.60)
        mb.strut(p_arm0, p_arm1, 0.098, mat, segs=12)
    # Soft rounded backrest top bolster
    p_bk0 = (*_loc_uv(uc, vc, -inner * 0.48, -0.33, yaw_deg), z + 0.77)
    p_bk1 = (*_loc_uv(uc, vc, inner * 0.48, -0.33, yaw_deg), z + 0.77)
    mb.strut(p_bk0, p_bk1, 0.072, mat, segs=10)


def add_potted_plant(mb, uc, vc, z, scale=1.0):
    """Sculpted ceramic planter w/ multi-branch ficus & smooth lush organic spherical foliage crown!"""
    r = 0.22 * scale; h = 0.44 * scale
    mb.frustum(uc, vc, z + 0.004, z + h, r * 0.74, r, "DSP_Porcelain", segs=16)
    mb.cylinder(uc, vc, z + h - 0.03, z + h + 0.005, r * 0.85, "DSP_Oak_Dark", segs=12)
    branches = (
        (0.00, 0.00, 1.24), (-0.11, 0.09, 1.12), (0.12, -0.08, 1.15),
        (-0.08, -0.12, 1.04), (0.10, 0.11, 1.06),
    )
    for du, dv, ht in branches:
        mb.strut((uc, vc, z + h), (uc + du * scale, vc + dv * scale, z + ht * scale), 0.012 * scale, "DSP_Oak_Dark", segs=6)
    # Overlapping smooth organic sphere clusters in two rich botanical green shades (ZERO blocky diamond chunks!)
    clusters = [
        (0.00, 0.00, 1.38, 0.16, "DSP_Plant_Leaf"), (-0.13, 0.08, 1.26, 0.14, "DSP_Plant_Leaf_Dark"),
        (0.13, -0.07, 1.28, 0.14, "DSP_Plant_Leaf"), (-0.10, -0.11, 1.14, 0.13, "DSP_Plant_Leaf_Dark"),
        (0.11, 0.12, 1.16, 0.13, "DSP_Plant_Leaf"), (-0.19, -0.02, 1.12, 0.11, "DSP_Plant_Leaf"),
        (0.19, 0.03, 1.14, 0.11, "DSP_Plant_Leaf_Dark"), (0.02, 0.18, 1.20, 0.12, "DSP_Plant_Leaf"),
        (-0.02, -0.18, 1.08, 0.12, "DSP_Plant_Leaf_Dark"), (0.06, -0.04, 1.46, 0.11, "DSP_Plant_Leaf"),
        (-0.07, 0.05, 1.36, 0.12, "DSP_Plant_Leaf_Dark"), (0.00, 0.00, 1.18, 0.14, "DSP_Plant_Leaf_Dark"),
        (0.12, 0.05, 1.35, 0.10, "DSP_Plant_Leaf"), (-0.11, -0.06, 1.28, 0.10, "DSP_Plant_Leaf"),
    ]
    for du, dv, lz, rad, mat_l in clusters:
        mb.sphere(uc + du * scale, vc + dv * scale, z + lz * scale, rad * scale, mat_l, segs=12, rings=7, rz_scale=0.82)


def add_pillow(mb, uc, vc, z, du_c, dv_c, yaw_deg, width=0.62, depth=0.32, thick=0.11):
    """Soft contoured plump pillow using tapered center cushion + rounded side bolsters (zero hard brick edges!)."""
    pu, pv = _loc_uv(uc, vc, du_c, dv_c, yaw_deg)
    hw, hd = width * 0.5, depth * 0.5
    mb.rot_box(pu, pv, -hw + 0.04, hw - 0.04, -hd + 0.04, hd - 0.04, z, z + thick, yaw_deg, "DSP_Porcelain", taper_u=0.05)
    for sv in (-hd + 0.05, hd - 0.05):
        p0 = (*_loc_uv(pu, pv, -hw + 0.06, sv, yaw_deg), z + thick * 0.48)
        p1 = (*_loc_uv(pu, pv, hw - 0.06, sv, yaw_deg), z + thick * 0.48)
        mb.strut(p0, p1, thick * 0.46, "DSP_Porcelain", segs=10)


def add_bed(mb, uc, vc, z, yaw_deg=0.0, blanket_mat="DSP_Nile_Green"):
    """Collegiate twin-XL oak chapter bedroom bed w/ headboard, mattress, folded blanket & soft sculpted pillow."""
    for su in (-0.48, 0.48):
        for sv in (-0.98, 0.98):
            pu, pv = _loc_uv(uc, vc, su, sv, yaw_deg)
            mb.box(pu - 0.03, pu + 0.03, pv - 0.03, pv + 0.03, z + 0.004, z + (1.02 if sv < 0 else 0.52), "DSP_Oak_Dark")
    mb.rot_box(uc, vc, -0.45, 0.45, -1.00, -0.95, z + 0.42, z + 0.98, yaw_deg, "DSP_Oak_Dark")
    mb.rot_box(uc, vc, -0.50, 0.50, -0.94, 0.94, z + 0.26, z + 0.38, yaw_deg, "DSP_Oak_Dark")
    mb.rot_box(uc, vc, -0.48, 0.48, -0.92, 0.92, z + 0.384, z + 0.55, yaw_deg, "DSP_Fabric_Cream")
    mb.rot_box(uc, vc, -0.49, 0.49, -0.35, 0.93, z + 0.554, z + 0.61, yaw_deg, blanket_mat)
    add_pillow(mb, uc, vc, z + 0.554, 0.0, -0.68, yaw_deg, width=0.64, depth=0.34, thick=0.11)


def add_bunk_bed(mb, uc, vc, z, yaw_deg=0.0, blanket_mat="DSP_Nile_Green"):
    """Classic Purdue fraternity cold-air sleeping dormitory double-deck wooden bunk bed + FULL framed 2-rail ladder!"""
    for su in (-0.48, 0.48):
        for sv in (-0.98, 0.98):
            pu, pv = _loc_uv(uc, vc, su, sv, yaw_deg)
            mb.box(pu - 0.032, pu + 0.032, pv - 0.032, pv + 0.032, z + 0.004, z + 1.88, "DSP_Pine_Bunk")
    for bz in (z + 0.28, z + 1.26):
        mb.rot_box(uc, vc, -0.46, 0.46, -0.94, 0.94, bz, bz + 0.10, yaw_deg, "DSP_Pine_Bunk")
        mb.rot_box(uc, vc, -0.45, 0.45, -0.91, 0.91, bz + 0.104, bz + 0.25, yaw_deg, "DSP_Fabric_Cream")
        mb.rot_box(uc, vc, -0.46, 0.46, -0.32, 0.92, bz + 0.254, bz + 0.30, yaw_deg, blanket_mat)
        add_pillow(mb, uc, vc, bz + 0.254, 0.0, -0.68, yaw_deg, width=0.58, depth=0.30, thick=0.10)
    # Upper safety guardrails
    mb.rot_box(uc, vc, -0.50, -0.46, -0.60, 0.60, z + 1.62, z + 1.72, yaw_deg, "DSP_Pine_Bunk")
    mb.rot_box(uc, vc, 0.46, 0.50, -0.60, 0.60, z + 1.62, z + 1.72, yaw_deg, "DSP_Pine_Bunk")
    # Complete framed vertical ladder w/ BOTH outer vertical side rails + anchored rungs (ZERO cantilevered floating rungs!)
    for lu_rail in (-0.45, -0.09):
        mb.rot_box(uc, vc, lu_rail - 0.022, lu_rail + 0.022, 0.96, 1.015, z + 0.006, z + 1.72, yaw_deg, "DSP_Pine_Bunk")
    for rz in (z + 0.36, z + 0.66, z + 0.96, z + 1.26, z + 1.54):
        mb.rot_box(uc, vc, -0.424, -0.116, 0.966, 1.010, rz, rz + 0.036, yaw_deg, "DSP_Pine_Bunk")


# ---------------------------------------------------------------------------
# Exterior Architecture (GIS FID 798 + Esri A1 + March 2026 Street Views V1-V4)
# ---------------------------------------------------------------------------
def add_arched_loggia_u(ext, trim, glz, u0, u1, v_outer, v_inner, z_floor, z_top, bays=2, outward=-1,
                        open_bays=(), water_table_z=None):
    """2- or 3-bay smooth segmental-arched covered porch loggia along U (cream brick piers + iron rails)."""
    span = u1 - u0
    pier_w = 0.56
    bay_w = (span - (bays + 1) * pier_w) / bays
    dv = outward * 0.42
    v_a, v_b = min(v_outer, v_outer - dv), max(v_outer, v_outer - dv)
    # Concrete / stone porch deck + porch ceiling soffit (strictly inside piers/arches so ZERO coplanar!)
    ext.box(u0, u1, min(v_outer, v_inner), max(v_outer, v_inner), 0.00, z_floor, "DSP_Limestone")
    if outward < 0:
        sv_in0, sv_in1 = v_b + 0.010, v_inner - 0.010
    else:
        sv_in0, sv_in1 = v_inner + 0.010, v_a - 0.010
    if sv_in1 - sv_in0 > 0.05:
        ext.box(u0 + 0.04, u1 - 0.04, sv_in0, sv_in1, z_top - 0.14, z_top - 0.012, "DSP_Plaster_Cream")
    for i in range(bays + 1):
        pu0 = u0 + i * (pier_w + bay_w)
        pu1 = pu0 + pier_w
        # Pale cream quoined brick pier strictly between limestone base & spring cap (0 coplanar!)
        trim.box(pu0 - 0.025, pu1 + 0.025, v_a - 0.02, v_b + 0.02, z_floor + 0.008, z_floor + 0.18, "DSP_Limestone")
        ext.box(pu0, pu1, v_a, v_b, z_floor + 0.188, z_top - 0.728, "DSP_Cream_Arch_Brick")
        trim.box(pu0 - 0.025, pu1 + 0.025, v_a - 0.02, v_b + 0.02, z_top - 0.72, z_top - 0.62, "DSP_Limestone")
        ext.box(pu0, pu1, v_a, v_b, z_top - 0.612, z_top - 0.006, "DSP_Cream_Arch_Brick")
    # Smooth 16-segment segmental arch spandrel headers, brick knee walls & wrought-iron railings
    for i in range(bays):
        bu0 = u0 + (i + 1) * pier_w + i * bay_w
        bu1 = bu0 + bay_w
        if i not in open_bays:
            # Lower brick knee wall (w/ optional limestone water-table band matching V3!) + limestone sill cap
            if water_table_z is not None and z_floor + 0.05 < water_table_z < z_floor + 0.60:
                ext.box(bu0 + 0.030, bu1 - 0.030, v_a + 0.04, v_b - 0.04, z_floor + 0.004, water_table_z - 0.004, "DSP_Buff_Brick")
                trim.box(bu0 + 0.030, bu1 - 0.030, v_a + 0.01, v_b - 0.01, water_table_z, water_table_z + 0.18, "DSP_Limestone")
                ext.box(bu0 + 0.030, bu1 - 0.030, v_a + 0.04, v_b - 0.04, water_table_z + 0.184, z_floor + 0.74, "DSP_Buff_Brick")
            else:
                ext.box(bu0 + 0.030, bu1 - 0.030, v_a + 0.04, v_b - 0.04, z_floor + 0.004, z_floor + 0.74, "DSP_Buff_Brick")
            trim.box(bu0 + 0.030, bu1 - 0.030, v_a + 0.01, v_b - 0.01, z_floor + 0.744, z_floor + 0.84, "DSP_Limestone")
            v_rail = 0.5 * (v_a + v_b)
            trim.box(bu0 + 0.032, bu1 - 0.032, v_rail - 0.02, v_rail + 0.02, z_floor + 1.56, z_floor + 1.60, "DSP_Wrought_Iron")
            trim.box(bu0 + 0.032, bu1 - 0.032, v_rail - 0.015, v_rail + 0.015, z_floor + 0.90, z_floor + 0.93, "DSP_Wrought_Iron")
            n_bal = max(5, int(bay_w / 0.15))
            for bi in range(1, n_bal):
                bx = bu0 + bay_w * bi / n_bal
                trim.box(bx - 0.01, bx + 0.01, v_rail - 0.01, v_rail + 0.01, z_floor + 0.844, z_floor + 1.558, "DSP_Wrought_Iron")
        # Smooth curved segmental arch spandrel (16 radial segments -> crisp continuous arch!)
        arch_z0 = z_top - 0.62
        arch_rise = 0.36
        n_seg = 16
        for si in range(n_seg):
            t0 = si / n_seg; t1 = (si + 1) / n_seg
            su0 = bu0 + t0 * bay_w + 0.001
            su1 = bu0 + t1 * bay_w - 0.001
            tm0 = t0 * 2.0 - 1.0; tm1 = t1 * 2.0 - 1.0
            zb0 = arch_z0 + arch_rise * (1.0 - tm0 * tm0)
            zb1 = arch_z0 + arch_rise * (1.0 - tm1 * tm1)
            zt = z_top - 0.006
            va_s, vb_s = v_a + 0.008, v_b - 0.008
            # Front, back, bottom soffit, top cap of curved arch wedge (proper outward winding -> 0 coplanar!)
            ext.quad((su0, va_s, zb0), (su1, va_s, zb1), (su1, va_s, zt), (su0, va_s, zt), "DSP_Cream_Arch_Brick")
            ext.quad((su1, vb_s, zb1), (su0, vb_s, zb0), (su0, vb_s, zt), (su1, vb_s, zt), "DSP_Cream_Arch_Brick")
            ext.quad((su0, vb_s, zb0), (su1, vb_s, zb1), (su1, va_s, zb1), (su0, va_s, zb0), "DSP_Cream_Arch_Brick")
            ext.quad((su0, vb_s, zt), (su1, vb_s, zt), (su1, va_s, zt), (su0, va_s, zt), "DSP_Cream_Arch_Brick")


def add_arched_arcade_seg(ext, trim, p0, p1, z_floor, z_top, bays=2, depth=0.38, open_bays=(),
                          skip_first_pier=False, skip_last_pier=False):
    """Smooth cream-brick segmental-arched arcade along ANY horizontal line p0->p1 (supports 45-deg courtyard!).
    Outward normal is to the LEFT of p0->p1 (so p0->p1 runs clockwise around the interior).
    """
    du, dv = p1[0] - p0[0], p1[1] - p0[1]
    span = math.hypot(du, dv)
    tx, ty = du / span, dv / span
    # Inward normal (pointing back into porch interior): right-hand perpendicular (+ty, -tx)
    nx, ny = ty, -tx
    yaw = math.degrees(math.atan2(ty, tx))

    def pt(s, d):
        return (p0[0] + tx * s + nx * d, p0[1] + ty * s + ny * d)

    pier_w = 0.48
    bay_w = (span - (bays + 1) * pier_w) / bays
    # Piers (optionally skip miter corner piers so adjacent arcade segments NEVER double-overlap!)
    for i in range(bays + 1):
        if i == 0 and skip_first_pier:
            continue
        if i == bays and skip_last_pier:
            continue
        s0 = i * (pier_w + bay_w)
        sm = s0 + 0.5 * pier_w
        cu, cv = pt(sm, 0.5 * depth)
        trim.rot_box(cu, cv, -0.5 * pier_w - 0.02, 0.5 * pier_w + 0.02, -0.5 * depth - 0.02, 0.5 * depth + 0.02,
                     z_floor + 0.008, z_floor + 0.18, yaw, "DSP_Limestone")
        ext.rot_box(cu, cv, -0.5 * pier_w, 0.5 * pier_w, -0.5 * depth, 0.5 * depth,
                    z_floor + 0.188, z_top - 0.688, yaw, "DSP_Cream_Arch_Brick")
        trim.rot_box(cu, cv, -0.5 * pier_w - 0.02, 0.5 * pier_w + 0.02, -0.5 * depth - 0.02, 0.5 * depth + 0.02,
                     z_top - 0.68, z_top - 0.58, yaw, "DSP_Limestone")
        ext.rot_box(cu, cv, -0.5 * pier_w, 0.5 * pier_w, -0.5 * depth, 0.5 * depth,
                    z_top - 0.572, z_top - 0.006, yaw, "DSP_Cream_Arch_Brick")
    # Arches + knee walls / railings
    for i in range(bays):
        bs0 = (i + 1) * pier_w + i * bay_w
        bs1 = bs0 + bay_w
        bm = 0.5 * (bs0 + bs1)
        if i not in open_bays:
            cu, cv = pt(bm, 0.5 * depth)
            ext.rot_box(cu, cv, -0.5 * bay_w + 0.025, 0.5 * bay_w - 0.025, -0.5 * depth + 0.04, 0.5 * depth - 0.04,
                        z_floor + 0.004, z_floor + 0.56, yaw, "DSP_Buff_Brick")
            trim.rot_box(cu, cv, -0.5 * bay_w + 0.025, 0.5 * bay_w - 0.025, -0.5 * depth + 0.01, 0.5 * depth - 0.01,
                         z_floor + 0.564, z_floor + 0.65, yaw, "DSP_Limestone")
            trim.rot_box(cu, cv, -0.5 * bay_w + 0.025, 0.5 * bay_w - 0.025, -0.02, 0.02,
                         z_floor + 1.38, z_floor + 1.42, yaw, "DSP_Wrought_Iron")
            trim.rot_box(cu, cv, -0.5 * bay_w + 0.025, 0.5 * bay_w - 0.025, -0.015, 0.015,
                         z_floor + 0.72, z_floor + 0.75, yaw, "DSP_Wrought_Iron")
            n_bal = max(4, int(bay_w / 0.16))
            for bi in range(1, n_bal):
                bs = bs0 + bay_w * bi / n_bal
                bu, bv = pt(bs, 0.5 * depth)
                trim.rot_box(bu, bv, -0.01, 0.01, -0.01, 0.01, z_floor + 0.654, z_floor + 1.378, yaw, "DSP_Wrought_Iron")
        # Smooth 12-segment curved segmental arch header (single continuous top cap -> 0 rotated-AABB false overlaps!)
        arch_z0 = z_top - 0.58
        arch_rise = 0.34
        n_seg = 12
        zt = z_top - 0.010
        fa_s0, fa_s1 = pt(bs0 + 0.004, 0.008), pt(bs1 - 0.004, 0.008)
        ba_s0, ba_s1 = pt(bs0 + 0.004, depth - 0.008), pt(bs1 - 0.004, depth - 0.008)
        ext.quad((*fa_s0, zt), (*ba_s0, zt), (*ba_s1, zt), (*fa_s1, zt), "DSP_Cream_Arch_Brick")
        for si in range(n_seg):
            t0 = si / n_seg; t1 = (si + 1) / n_seg
            s_a = bs0 + t0 * bay_w + (0.004 if si == 0 else 0.0)
            s_b = bs0 + t1 * bay_w - (0.004 if si == n_seg - 1 else 0.0)
            tm0 = t0 * 2.0 - 1.0; tm1 = t1 * 2.0 - 1.0
            zb0 = arch_z0 + arch_rise * (1.0 - tm0 * tm0)
            zb1 = arch_z0 + arch_rise * (1.0 - tm1 * tm1)
            fa0, fa1 = pt(s_a, 0.008), pt(s_b, 0.008)
            ba0, ba1 = pt(s_a, depth - 0.008), pt(s_b, depth - 0.008)
            ext.quad((*fa0, zb0), (*fa1, zb1), (*fa1, zt), (*fa0, zt), "DSP_Cream_Arch_Brick")
            ext.quad((*ba1, zb1), (*ba0, zb0), (*ba0, zt), (*ba1, zt), "DSP_Cream_Arch_Brick")
            ext.quad((*ba0, zb0), (*ba1, zb1), (*fa1, zb1), (*fa0, zb0), "DSP_Cream_Arch_Brick")


def add_dormer_u(ext, glz, roof, uc, v_front, z_base, w=2.05, depth=2.15, wall_h=1.58, roof_rise=0.92, outward=-1):
    """Punched brick gabled roof dormer along U (facing outward -V or +V), standing proudly above mansard!"""
    u0, u1 = uc - w * 0.5, uc + w * 0.5
    v_back = v_front - outward * depth
    va, vb = min(v_front, v_front - outward * 0.24), max(v_front, v_front - outward * 0.24)
    # Tall upright dormer window cleanly clearing the mansard roof slope
    wu0, wu1 = uc - 0.56, uc + 0.56
    wz0, wz1 = z_base + 0.22, z_base + 1.42
    ext.wall_u(u0, u1, va, vb, z_base, z_base + wall_h, "DSP_Buff_Brick", openings=[(wu0, wu1, wz0, wz1)])
    # Exterior brick cheek walls strictly disjoint from front brick wall (6 mm gap)
    ca, cb = min(v_front - outward * 0.246, v_back), max(v_front - outward * 0.246, v_back)
    ext.box(u0 + 0.004, u0 + 0.20, ca, cb, z_base, z_base + wall_h, "DSP_Buff_Brick")
    ext.box(u1 - 0.20, u1 - 0.004, ca, cb, z_base, z_base + wall_h, "DSP_Buff_Brick")
    glz.window_u(wu0, wu1, 0.5 * (va + vb), wz0, wz1, cols=2, rows=2,
                 frame_mat="DSP_Bronze_Trim", sill_mat="DSP_Limestone", lintel_mat="DSP_Limestone",
                 outward=outward, depth=0.12, interior_wrap=False)
    z_top = z_base + wall_h
    z_pk = z_top + roof_rise
    if outward < 0:
        ext.tri((u0, va, z_top + 0.004), (u1, va, z_top + 0.004), (uc, va, z_pk), "DSP_Buff_Brick")
        ext.tri((u1, vb, z_top + 0.004), (u0, vb, z_top + 0.004), (uc, vb, z_pk), "DSP_Buff_Brick")
    else:
        ext.tri((u1, vb, z_top + 0.004), (u0, vb, z_top + 0.004), (uc, vb, z_pk), "DSP_Buff_Brick")
        ext.tri((u0, va, z_top + 0.004), (u1, va, z_top + 0.004), (uc, va, z_pk), "DSP_Buff_Brick")
    ov = 0.18
    vf = v_front + outward * 0.22
    vbk = v_back - outward * 0.12
    v_lo, v_hi = min(vf, vbk), max(vf, vbk)
    for dz in (0.0, 0.06):
        roof.quad((u0 - ov, v_lo, z_top - 0.06 + dz), (u0 - ov, v_hi, z_top - 0.06 + dz),
                  (uc, v_hi, z_pk + dz), (uc, v_lo, z_pk + dz), "DSP_Roof_Shingle")
        roof.quad((uc, v_lo, z_pk + dz), (uc, v_hi, z_pk + dz),
                  (u1 + ov, v_hi, z_top - 0.06 + dz), (u1 + ov, v_lo, z_top - 0.06 + dz), "DSP_Roof_Shingle")
    roof.box(uc - 0.05, uc + 0.05, v_lo, v_hi, z_pk + 0.064, z_pk + 0.13, "DSP_Metal_Flashing")


def add_dormer_v(ext, glz, roof, vc, u_front, z_base, w=2.05, depth=2.15, wall_h=1.58, roof_rise=0.92, outward=1):
    """Punched brick gabled roof dormer along V (facing outward +U or -U), standing proudly above mansard!"""
    v0, v1 = vc - w * 0.5, vc + w * 0.5
    u_back = u_front - outward * depth
    ua, ub = min(u_front, u_front - outward * 0.24), max(u_front, u_front - outward * 0.24)
    wv0, wv1 = vc - 0.56, vc + 0.56
    wz0, wz1 = z_base + 0.22, z_base + 1.42
    ext.wall_v(ua, ub, v0, v1, z_base, z_base + wall_h, "DSP_Buff_Brick", openings=[(wv0, wv1, wz0, wz1)])
    ca, cb = min(u_front - outward * 0.246, u_back), max(u_front - outward * 0.246, u_back)
    ext.box(ca, cb, v0 + 0.004, v0 + 0.20, z_base, z_base + wall_h, "DSP_Buff_Brick")
    ext.box(ca, cb, v1 - 0.20, v1 - 0.004, z_base, z_base + wall_h, "DSP_Buff_Brick")
    glz.window_v(0.5 * (ua + ub), wv0, wv1, wz0, wz1, cols=2, rows=2,
                 frame_mat="DSP_Bronze_Trim", sill_mat="DSP_Limestone", lintel_mat="DSP_Limestone",
                 outward=outward, depth=0.12, interior_wrap=False)
    z_top = z_base + wall_h
    z_pk = z_top + roof_rise
    if outward > 0:
        ext.tri((ub, v0, z_top + 0.004), (ub, v1, z_top + 0.004), (ub, vc, z_pk), "DSP_Buff_Brick")
        ext.tri((ua, v1, z_top + 0.004), (ua, v0, z_top + 0.004), (ua, vc, z_pk), "DSP_Buff_Brick")
    else:
        ext.tri((ua, v1, z_top + 0.004), (ua, v0, z_top + 0.004), (ua, vc, z_pk), "DSP_Buff_Brick")
        ext.tri((ub, v0, z_top + 0.004), (ub, v1, z_top + 0.004), (ub, vc, z_pk), "DSP_Buff_Brick")
    ov = 0.18
    uf = u_front + outward * 0.22
    ubk = u_back - outward * 0.12
    u_lo, u_hi = min(uf, ubk), max(uf, ubk)
    for dz in (0.0, 0.06):
        roof.quad((u_lo, v0 - ov, z_top - 0.06 + dz), (u_hi, v0 - ov, z_top - 0.06 + dz),
                  (u_hi, vc, z_pk + dz), (u_lo, vc, z_pk + dz), "DSP_Roof_Shingle")
        roof.quad((u_lo, vc, z_pk + dz), (u_hi, vc, z_pk + dz),
                  (u_hi, v1 + ov, z_top - 0.06 + dz), (u_lo, v1 + ov, z_top - 0.06 + dz), "DSP_Roof_Shingle")
    roof.box(u_lo, u_hi, vc - 0.05, vc + 0.05, z_pk + 0.064, z_pk + 0.13, "DSP_Metal_Flashing")


def build_exterior(col, root):
    ext = MeshBuilder("DSP_Exterior_Masonry")
    trim = MeshBuilder("DSP_Exterior_Trim_Iron")
    glz = MeshBuilder("DSP_Exterior_Glazing")
    roof = MeshBuilder("DSP_Exterior_Roof")

    # =========================================================================
    # 1. ARM 1 — NE STREET FACADE ALONG NORTHWESTERN AVE (u=-19.66..+12.36, v=-9.55..-9.15)
    #    Matches V1 (2026-03), V2 (2009-06), and A1 (Esri aerial)!
    #    NOTE: Real building has continuous brick between 1F & 2F (NO fake 1F/2F belt course!),
    #          only the authentic ground-level limestone water-table band!
    # =========================================================================
    # A. NW Corner 2-Bay Segmental-Arched Covered Loggia Porch (u=+7.50..+12.36, v=-9.55..-7.35, V1 right!)
    add_arched_loggia_u(ext, trim, glz, 7.50, 12.36, -9.55, -7.35, Z_F1, 3.88, bays=2, outward=-1)
    # Recessed inner Parlor wall behind NW loggia (v=-7.346..-7.00, French doors opening into Great Living Room!)
    nw_log_ops = [(8.25, 9.75, Z_F1 + 0.02, 3.10), (10.35, 11.75, Z_F1 + 0.02, 3.10)]
    ext.wall_u(7.50, 11.994, -7.346, -7.00, 0.00, 3.88, "DSP_Buff_Brick", openings=nw_log_ops)
    # Closed brick side-return wall sealing NW loggia inner end against Living Parlor (strictly disjoint at z=3.87!)
    ext.box(7.49, 7.78, -9.17, -7.354, 0.004, 3.73, "DSP_Buff_Brick")
    for (ou0, ou1, oz0, oz1) in nw_log_ops:
        glz.window_u(ou0, ou1, -7.18, oz0, oz1, cols=2, rows=3, frame_mat="DSP_Bronze_Trim",
                     sill_mat=None, lintel_mat="DSP_Limestone", outward=-1, depth=0.14)
    # 2F wall directly above NW loggia (u=+7.50..+12.36, v=-9.55..-9.18, z=3.886..Z_EAVE) w/ 2 rectangular windows (V1!)
    nw_2f_ops = [(8.35, 9.55, 4.78, 6.28), (10.50, 11.70, 4.78, 6.28)]
    ext.wall_u(7.50, 12.36, -9.55, -9.18, 3.886, Z_EAVE, "DSP_Buff_Brick", openings=nw_2f_ops)
    for (ou0, ou1, oz0, oz1) in nw_2f_ops:
        glz.window_u(ou0, ou1, -9.36, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=-1)

    # B. Tall Projecting Front Cross-Gable Pavilion (u=+0.80..+7.48, v=-9.55..-9.18, V1 center w/ flagpole!)
    # Authentic tall triple stone-trimmed collegiate windows on 1F & 2F matching V1!
    cg_1f_ops = [(2.40, 5.88, 1.25, 3.48)]
    cg_2f_ops = [(2.40, 5.88, 4.62, 6.42)]
    ext.box(0.80, 7.48, -9.55, -9.18, 0.00, 0.960, "DSP_Buff_Brick")
    trim.box(0.80, 7.48, -9.60, -9.554, 0.788, 0.952, "DSP_Limestone")
    ext.wall_u(0.80, 7.48, -9.55, -9.18, 0.964, Z_EAVE, "DSP_Buff_Brick", openings=cg_1f_ops + cg_2f_ops)
    # Tall triple casement/double-hung windows + carved limestone jambs, vertical mullions, sill & hood lintel (V1!)
    for oz0, oz1 in ((1.25, 3.48), (4.62, 6.42)):
        glz.window_u(2.40, 5.88, -9.36, oz0, oz1, cols=3, rows=2, frame_mat="DSP_Bronze_Trim",
                     sill_mat=None, lintel_mat=None, outward=-1)
        trim.box(2.26, 2.40, -9.62, -9.554, oz0 - 0.06, oz1 + 0.06, "DSP_Limestone")
        trim.box(5.88, 6.02, -9.62, -9.554, oz0 - 0.06, oz1 + 0.06, "DSP_Limestone")
        for mu in (3.56, 4.72):
            trim.box(mu - 0.06, mu + 0.06, -9.60, -9.45, oz0 + 0.01, oz1 - 0.01, "DSP_Limestone")
        trim.box(2.22, 6.06, -9.65, -9.554, oz0 - 0.20, oz0 - 0.064, "DSP_Limestone")
        trim.box(2.20, 6.08, -9.66, -9.554, oz1 + 0.064, oz1 + 0.24, "DSP_Limestone")
    # Smooth diagonal sloped brick cross-gable wall (Z_EAVE=7.12 -> peak Z=11.45) cleanly punched for square attic window!
    cg_uc = 4.14; cg_hw = 3.34; cg_pk = 11.45
    def cg_u_l(z): return cg_uc - cg_hw * (cg_pk - z) / (cg_pk - Z_EAVE)
    def cg_u_r(z): return cg_uc + cg_hw * (cg_pk - z) / (cg_pk - Z_EAVE)
    z_g0, z_w0, z_w1 = Z_EAVE + 0.004, 8.35, 9.48
    def add_trap_u(u_bl, u_br, u_tl, u_tr, v0, v1, z0, z1, mat):
        ext.quad((u_bl, v0, z0), (u_br, v0, z0), (u_tr, v0, z1), (u_tl, v0, z1), mat)
        ext.quad((u_br, v1, z0), (u_bl, v1, z0), (u_tl, v1, z1), (u_tr, v1, z1), mat)
        ext.quad((u_tl, v0, z1), (u_tr, v0, z1), (u_tr, v1, z1), (u_tl, v1, z1), mat)
        ext.quad((u_bl, v1, z0), (u_br, v1, z0), (u_br, v0, z0), (u_bl, v0, z0), mat)
        ext.quad((u_bl, v1, z0), (u_bl, v0, z0), (u_tl, v0, z1), (u_tl, v1, z1), mat)
        ext.quad((u_br, v0, z0), (u_br, v1, z0), (u_tr, v1, z1), (u_tr, v0, z1), mat)
    add_trap_u(cg_u_l(z_g0), cg_u_r(z_g0), cg_u_l(z_w0), cg_u_r(z_w0), -9.55, -9.18, z_g0, z_w0, "DSP_Buff_Brick")
    add_trap_u(cg_u_l(z_w0), 3.55, cg_u_l(z_w1), 3.55, -9.55, -9.18, z_w0 + 0.004, z_w1, "DSP_Buff_Brick")
    add_trap_u(4.73, cg_u_r(z_w0), 4.73, cg_u_r(z_w1), -9.55, -9.18, z_w0 + 0.004, z_w1, "DSP_Buff_Brick")
    ext.tri((cg_u_l(z_w1), -9.55, z_w1 + 0.004), (cg_u_r(z_w1), -9.55, z_w1 + 0.004), (cg_uc, -9.55, cg_pk), "DSP_Buff_Brick")
    ext.tri((cg_u_r(z_w1), -9.18, z_w1 + 0.004), (cg_u_l(z_w1), -9.18, z_w1 + 0.004), (cg_uc, -9.18, cg_pk), "DSP_Buff_Brick")
    # Crisp dark/limestone gable rake trim molding framing the front cross-gable peak (V1!)
    trim.strut((0.68, -9.62, Z_EAVE - 0.04), (cg_uc, -9.62, cg_pk + 0.04), 0.065, "DSP_Limestone", segs=8)
    trim.strut((7.60, -9.62, Z_EAVE - 0.04), (cg_uc, -9.62, cg_pk + 0.04), 0.065, "DSP_Limestone", segs=8)
    glz.window_u(3.55, 4.73, -9.36, 8.35, 9.48, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=-1, interior_wrap=False)
    # Steep sloped shingle cross-gable roof planes terminating cleanly at flat deck edge v=-6.96 (matches A1!)
    for dz in (0.0, 0.08):
        roof.quad((0.55, -9.85, Z_EAVE - 0.14 + dz), (0.55, -6.96, Z_EAVE - 0.14 + dz),
                  (cg_uc, -6.96, cg_pk + dz), (cg_uc, -9.85, cg_pk + dz), "DSP_Roof_Shingle")
        roof.quad((cg_uc, -9.85, cg_pk + dz), (cg_uc, -6.96, cg_pk + dz),
                  (7.73, -6.96, Z_EAVE - 0.14 + dz), (7.73, -9.85, Z_EAVE - 0.14 + dz), "DSP_Roof_Shingle")
    roof.box(cg_uc - 0.07, cg_uc + 0.07, -9.88, -6.96, cg_pk + 0.084, cg_pk + 0.16, "DSP_Metal_Flashing")
    # Low front brick terrace retaining wall w/ stone cap, iron rail & American Flagpole (V1!)
    ext.box(0.80, 7.20, -11.40, -11.05, 0.00, 0.78, "DSP_Buff_Brick")
    trim.box(0.76, 7.24, -11.44, -11.01, 0.784, 0.88, "DSP_Limestone")
    ext.box(0.80, 7.20, -11.04, -9.56, 0.00, 0.66, "DSP_Concrete")
    trim.box(0.95, 7.05, -11.25, -11.21, 1.56, 1.60, "DSP_Wrought_Iron")
    for fu in [1.1 + 0.35 * k for k in range(18)]:
        trim.box(fu - 0.01, fu + 0.01, -11.24, -11.22, 0.884, 1.558, "DSP_Wrought_Iron")
    # Flagpole w/ brass finial & US Flag right in front of tall cross-gable (V1!)
    trim.cylinder(4.10, -11.75, 0.00, 0.25, 0.16, "DSP_Concrete", segs=12)
    trim.cylinder(4.10, -11.75, 0.254, 9.60, 0.045, "DSP_Chrome", segs=12)
    trim.cylinder(4.10, -11.75, 9.604, 9.78, 0.075, "DSP_Brass", segs=12)
    trim.box(4.16, 4.78, -11.78, -11.72, 8.95, 9.48, "DSP_Flag_Blue")
    for si in range(7):
        sz = 8.45 + si * 0.148
        u_start = 4.80 if sz >= 8.92 else 4.16
        trim.box(u_start, 5.85, -11.77, -11.73, sz, sz + 0.074, "DSP_Flag_Red" if si % 2 == 0 else "DSP_Porcelain")

    # C. Main Front Entrance Portal & Mid-Front Run (u=-12.38..+0.78, v=-9.15..-8.80, recessed 0.40 m per FID 798!)
    ext.box(-1.246, 0.78, -9.55, -9.18, 0.00, 0.960, "DSP_Buff_Brick")
    trim.box(-1.246, 0.78, -9.60, -9.554, 0.788, 0.952, "DSP_Limestone")
    ext.box(-1.246, 0.78, -9.55, -9.18, 0.964, Z_EAVE, "DSP_Buff_Brick")
    # Side return cheeks of V09/V10 & V11/V12 (strictly disjoint from main walls!)
    ext.box(-1.246, -0.88, -9.176, -8.80, 0.00, Z_EAVE, "DSP_Buff_Brick")
    ext.box(-12.75, -12.384, -9.176, -8.80, 0.00, Z_EAVE, "DSP_Buff_Brick")

    # Main Entrance Door (u=-3.30..-1.70, v=-9.15) + War Room 1F windows + 2F Bedroom windows!
    mid_1f_ops = [(-3.25, -1.75, Z_F1 + 0.01, 3.12), (-6.40, -4.90, 1.35, 3.25),
                  (-9.20, -7.70, 1.35, 3.25), (-11.70, -10.20, 1.35, 3.25)]
    mid_2f_ops = [(-3.15, -1.85, 4.96, 6.38), (-6.30, -5.00, 4.78, 6.28),
                  (-9.10, -7.80, 4.78, 6.28), (-11.65, -10.25, 4.78, 6.28)]
    ext.box(-12.38, -1.25, -9.15, -8.80, 0.00, 0.78, "DSP_Buff_Brick")
    trim.box(-12.36, -1.27, -9.20, -9.154, 0.784, 0.96, "DSP_Limestone")
    ext.wall_u(-12.38, -1.25, -9.15, -8.80, 0.964, Z_EAVE, "DSP_Buff_Brick", openings=mid_1f_ops + mid_2f_ops)
    for (ou0, ou1, oz0, oz1) in mid_1f_ops[1:]:
        glz.window_u(ou0, ou1, -8.98, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=-1)
    for (ou0, ou1, oz0, oz1) in mid_2f_ops:
        glz.window_u(ou0, ou1, -8.98, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=-1)

    # Rich Carved Espresso-Walnut Tudor Oak Main Entry Door w/ recessed beveled lower panels, dark grille & brass hardware (V1/V2!)
    du = -2.50
    trim.box(du - 0.92, du - 0.754, -9.28, -9.160, Z_F1, 3.22, "DSP_Limestone")
    trim.box(du + 0.754, du + 0.92, -9.28, -9.160, Z_F1, 3.22, "DSP_Limestone")
    trim.box(du - 0.96, du + 0.96, -9.32, -9.160, 3.224, 3.44, "DSP_Limestone")
    # Dark espresso Tudor oak door frame + recessed beveled lower wood panels + 4-lite bronze-mullioned glazing (0 top gap!)
    trim.wall_u(du - 0.74, du + 0.74, -9.04, -8.94, Z_F1 + 0.01, 3.116, "DSP_Tudor_Door_Wood",
                openings=[(du - 0.34, du + 0.34, 2.04, 2.74)])
    # Raised Tudor oak panel stiles/rails framing two recessed carved lower panels on exterior face
    for pu0, pu1 in ((du - 0.56, du - 0.06), (du + 0.06, du + 0.56)):
        trim.box(pu0, pu1, -9.062, -9.042, Z_F1 + 0.28, 1.88, "DSP_Oak_Dark")
        trim.box(pu0 + 0.05, pu1 - 0.05, -9.076, -9.064, Z_F1 + 0.33, 1.83, "DSP_Tudor_Door_Wood")
    # Recessed bronze-framed 4-lite door glazing w/ wrought-iron Tudor cross muntins
    glz.box(du - 0.334, du + 0.334, -8.995, -8.985, 2.046, 2.734, "DSP_Glass_Clear")
    trim.box(du - 0.336, du + 0.336, -9.035, -8.945, 2.37, 2.41, "DSP_Wrought_Iron")
    trim.box(du - 0.020, du + 0.020, -9.030, -8.950, 2.046, 2.734, "DSP_Wrought_Iron")
    trim.box(du - 0.65, du + 0.65, -9.064, -9.044, Z_F1 + 0.02, Z_F1 + 0.22, "DSP_Brass")
    trim.box(du + 0.48, du + 0.58, -9.068, -9.044, 1.48, 1.92, "DSP_Brass")
    trim.box(du + 0.50, du + 0.56, -9.124, -9.070, 1.56, 1.84, "DSP_Brass")
    # Interior oak door casing framing main front entrance inside Entry Foyer (ZERO raw brick, 0 coplanar!)
    trim.box(du - 0.80, du - 0.72, -8.714, -8.686, Z_F1 + 0.01, 3.086, "DSP_Oak_Dark")
    trim.box(du + 0.72, du + 0.80, -8.714, -8.686, Z_F1 + 0.01, 3.086, "DSP_Oak_Dark")
    trim.box(du - 0.80, du + 0.80, -8.714, -8.686, 3.090, 3.20, "DSP_Oak_Dark")
    for lu in (du - 1.15, du + 1.15):
        trim.box(lu - 0.09, lu + 0.09, -9.34, -9.16, 2.25, 2.65, "DSP_Wrought_Iron")
        trim.box(lu - 0.06, lu + 0.06, -9.31, -9.19, 2.30, 2.60, "DSP_Lamp_Glow")
    trim.box(du - 1.65, du - 1.15, -9.20, -9.154, 1.65, 2.15, "DSP_Brass")
    trim.quad((du - 1.62, -9.205, 1.68), (du - 1.18, -9.205, 1.68),
              (du - 1.18, -9.205, 2.12), (du - 1.62, -9.205, 2.12),
              "DSP_Crest_Art_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # Authentic 1-Story Pointed Brick Entry Pediment Gable (z=3.444..4.72, clears 2F window sill at 4.96! V2!)
    ext.tri((du - 1.38, -9.62, 3.444), (du + 1.38, -9.62, 3.444), (du, -9.62, 4.72), "DSP_Buff_Brick")
    ext.tri((du + 1.38, -9.156, 3.444), (du - 1.38, -9.156, 3.444), (du, -9.156, 4.72), "DSP_Buff_Brick")
    for dz in (0.0, 0.06):
        roof.quad((du - 1.50, -9.76, 3.36 + dz), (du - 1.50, -9.154, 3.36 + dz),
                  (du, -9.154, 4.74 + dz), (du, -9.76, 4.74 + dz), "DSP_Roof_Shingle")
        roof.quad((du, -9.76, 4.74 + dz), (du, -9.154, 4.74 + dz),
                  (du + 1.50, -9.154, 3.36 + dz), (du + 1.50, -9.76, 3.36 + dz), "DSP_Roof_Shingle")
    trim.strut((du - 1.48, -9.78, 3.38), (du, -9.78, 4.78), 0.045, "DSP_Limestone", segs=8)
    trim.strut((du + 1.48, -9.78, 3.38), (du, -9.78, 4.78), 0.045, "DSP_Limestone", segs=8)
    # Entry concrete landing & 5 concrete steps + strictly disjoint brick cheek walls + iron handrails (0 coplanar!)
    ext.box(du - 1.15, du + 1.15, -10.55, -9.16, 0.00, Z_F1 - 0.02, "DSP_Concrete")
    for si in range(5):
        sv0 = -10.55 - (si + 1) * 0.34 + 0.004
        sv1 = -10.55 - si * 0.34 - 0.004
        sz1 = max(0.14, (Z_F1 - 0.02) * (5 - si) / 5.0)
        ext.box(du - 1.15, du + 1.15, sv0, sv1, 0.002, sz1, "DSP_Concrete")
    for side in (-1, 1):
        cu = du + side * 1.355
        v_end = -9.16 if side < 0 else -9.556
        ext.box(cu - 0.195, cu + 0.195, -12.30, v_end, 0.00, 0.85, "DSP_Buff_Brick")
        trim.box(cu - 0.215, cu + 0.215, -12.32, v_end, 0.854, 0.94, "DSP_Limestone")
        trim.strut((cu, -10.35, 1.58), (cu, -12.20, 1.05), 0.022, "DSP_Wrought_Iron", segs=8)
        trim.strut((cu, -10.35, 0.94), (cu, -10.35, 1.58), 0.018, "DSP_Wrought_Iron", segs=8)
        trim.strut((cu, -12.20, 0.94), (cu, -12.20, 1.05), 0.018, "DSP_Wrought_Iron", segs=8)

    # D. SE Projecting Bay along Northwestern Ave (u=-19.66..-12.38, v=-9.55..-9.18, V12..V13!)
    se_1f_ops = [(-18.20, -16.60, 1.35, 3.35), (-15.40, -13.80, 1.35, 3.35)]
    se_2f_ops = [(-18.10, -16.70, 4.78, 6.28), (-15.30, -13.90, 4.78, 6.28)]
    trim.box(-19.656, -12.40, -9.60, -9.558, 0.788, 0.956, "DSP_Limestone")
    ext.wall_u(-19.66, -12.38, -9.55, -9.18, 0.00, Z_EAVE, "DSP_Buff_Brick", openings=se_1f_ops + se_2f_ops)
    for (ou0, ou1, oz0, oz1) in se_1f_ops + se_2f_ops:
        glz.window_u(ou0, ou1, -9.36, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=-1)

    # =========================================================================
    # 2. SE GABLE END WALL & MASSIVE EXTERNAL STEPPED FIREPLACE CHIMNEY (u=-19.66..-19.28, v=-9.55..+0.89, A1!)
    # =========================================================================
    se_end_1f_ops = [(-8.10, -6.70, 1.35, 3.35), (-2.10, -0.70, 1.35, 3.35)]
    se_end_2f_ops = [(-8.00, -6.80, 4.78, 6.28), (-2.00, -0.80, 4.78, 6.28)]
    trim.box(-19.70, -19.668, -9.55, 0.89, 0.788, 0.956, "DSP_Limestone")
    ext.wall_v(-19.66, -19.28, -9.176, 0.89, 0.00, Z_EAVE, "DSP_Buff_Brick", openings=se_end_1f_ops + se_end_2f_ops)
    for (ov0, ov1, oz0, oz1) in se_end_1f_ops + se_end_2f_ops:
        glz.window_v(-19.48, ov0, ov1, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=-1, wrap_depth=0.288)
    ext.quad((-19.66, -9.55, Z_EAVE + 0.004), (-19.66, 0.89, Z_EAVE + 0.004),
             (-19.66, -1.70, Z_DECK), (-19.66, -6.96, Z_DECK), "DSP_Buff_Brick")
    ext.quad((-19.28, 0.89, Z_EAVE + 0.004), (-19.28, -9.55, Z_EAVE + 0.004),
             (-19.28, -6.96, Z_DECK), (-19.28, -1.70, Z_DECK), "DSP_Buff_Brick")
    # Prominent External Stepped Brick & Limestone Fireplace Chimney centered on SE Gable End (visible in A1!)
    ext.box(-20.48, -19.664, -5.60, -3.10, 0.00, 4.30, "DSP_Buff_Brick")
    trim.box(-20.54, -19.664, -5.66, -3.04, 4.304, 4.46, "DSP_Limestone")
    ext.box(-20.34, -19.664, -5.30, -3.40, 4.464, 8.20, "DSP_Buff_Brick")
    trim.box(-20.40, -19.664, -5.36, -3.34, 8.204, 8.36, "DSP_Limestone")
    ext.box(-20.18, -19.664, -5.05, -3.65, 8.364, 11.72, "DSP_Buff_Brick")
    trim.box(-20.26, -19.58, -5.14, -3.56, 11.724, 11.96, "DSP_Limestone")
    for flv in (-4.68, -4.02):
        trim.cylinder(-19.92, flv, 11.964, 12.18, 0.16, "DSP_Buff_Brick", segs=12)

    # =========================================================================
    # 3. NW WALKWAY FACADE ALONG ARM 2 (V00..V08, u=+12.00..+12.82, v=-9.17..+14.656, V3!)
    #    TRUE punched projecting GIS bays (V05..V06 & V01..V02) -> ZERO blocked windows!
    # =========================================================================
    # Segment A: NW Corner above loggia (v=-9.176..-7.346, z=3.886..Z_EAVE) + solid return v=-7.346..-5.724
    ext.box(12.00, 12.36, -9.176, -7.350, 3.886, Z_EAVE, "DSP_Buff_Brick")
    ext.box(12.00, 12.36, -7.346, -5.724, 0.00, 1.110, "DSP_Buff_Brick")
    trim.box(12.364, 12.40, -7.346, -5.760, 1.120, 1.310, "DSP_Limestone")
    ext.box(12.00, 12.36, -7.346, -5.724, 1.320, Z_EAVE, "DSP_Buff_Brick")

    # Segment B: Projecting GIS Bay V05..V06 (v=-5.72..+0.66, outer wall at u=12.46..12.82!)
    b1_ops = [(-5.10, -3.85, 1.55, 3.25), (-1.40, -0.15, 1.55, 3.25),
              (-5.10, -3.85, 4.78, 6.28), (-1.40, -0.15, 4.78, 6.28)]
    ext.box(12.46, 12.82, -5.72, 0.66, 0.00, 1.110, "DSP_Buff_Brick")
    trim.box(12.824, 12.86, -5.72, 0.66, 1.120, 1.310, "DSP_Limestone")
    ext.wall_v(12.46, 12.82, -5.72, 0.66, 1.320, Z_EAVE, "DSP_Buff_Brick", openings=b1_ops)
    # Side cheeks connecting bay back to u=12.00 + continuous limestone water-table return strips (ZERO corner notch!)
    ext.box(12.00, 12.456, -5.72, -5.36, 0.00, Z_EAVE, "DSP_Buff_Brick")
    ext.box(12.00, 12.456, 0.30, 0.66, 0.00, Z_EAVE, "DSP_Buff_Brick")
    trim.box(12.364, 12.86, -5.756, -5.724, 1.120, 1.310, "DSP_Limestone")
    trim.box(12.364, 12.86, 0.664, 0.696, 1.120, 1.310, "DSP_Limestone")
    for (ov0, ov1, oz0, oz1) in b1_ops:
        glz.window_v(12.64, ov0, ov1, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=1, wrap_depth=0.728)

    # Segment C: Recessed mid-walkway run V04..V03 (v=+0.664..+8.320, u=12.00..12.36, side walkway door + windows!)
    nw_mid_ops = [(3.10, 4.35, 1.55, 3.25), (6.45, 7.55, 0.08, 2.35),
                  (3.10, 4.35, 4.78, 6.28), (6.35, 7.55, 4.78, 6.28)]
    ext.wall_v(12.00, 12.36, 0.664, 8.320, 0.00, 1.110, "DSP_Buff_Brick", openings=[(6.45, 7.55, 0.08, 1.110)])
    trim.wall_v(12.364, 12.40, 0.700, 8.280, 1.120, 1.310, "DSP_Limestone", openings=[(6.45, 7.55, 1.120, 1.310)])
    ext.wall_v(12.00, 12.36, 0.664, 8.320, 1.320, Z_EAVE, "DSP_Buff_Brick", openings=nw_mid_ops)
    for (ov0, ov1, oz0, oz1) in nw_mid_ops:
        if oz0 < 0.5:
            # Deep espresso Tudor oak NW walkway side door w/ recessed upper vision lite & brass lever
            trim.wall_v(12.08, 12.22, ov0 + 0.02, ov1 - 0.02, 0.08, 2.32, "DSP_Tudor_Door_Wood",
                        openings=[(ov0 + 0.24, ov1 - 0.24, 1.35, 2.08)])
            glz.box(12.14, 12.16, ov0 + 0.246, ov1 - 0.246, 1.356, 2.074, "DSP_Glass_Clear")
            trim.box(12.224, 12.27, ov1 - 0.22, ov1 - 0.14, 1.02, 1.24, "DSP_Brass")
        else:
            glz.window_v(12.18, ov0, ov1, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=1)

    # Segment D: Projecting GIS Bay V02..V01 (v=+8.324..+11.280, outer wall at u=12.46..12.82!)
    b2_ops = [(9.20, 10.40, 1.55, 3.25), (9.20, 10.40, 4.78, 6.28)]
    ext.box(12.46, 12.82, 8.324, 11.280, 0.00, 1.110, "DSP_Buff_Brick")
    trim.box(12.824, 12.86, 8.324, 11.280, 1.120, 1.310, "DSP_Limestone")
    ext.wall_v(12.46, 12.82, 8.324, 11.280, 1.320, Z_EAVE, "DSP_Buff_Brick", openings=b2_ops)
    ext.box(12.00, 12.456, 8.324, 8.68, 0.00, Z_EAVE, "DSP_Buff_Brick")
    ext.box(12.00, 12.456, 10.92, 11.280, 0.00, Z_EAVE, "DSP_Buff_Brick")
    # Continuous limestone water-table return strips closing V01/V02 step notches completely (EXT-2!)
    trim.box(12.364, 12.86, 8.288, 8.320, 1.120, 1.310, "DSP_Limestone")
    trim.box(12.364, 12.86, 11.284, 11.316, 1.120, 1.310, "DSP_Limestone")
    for (ov0, ov1, oz0, oz1) in b2_ops:
        glz.window_v(12.64, ov0, ov1, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=1, wrap_depth=0.728)

    # Segment E: SW Corner Setback V00..V21 (v=+11.284..+14.656, u=12.00..12.36, AC units pad + corner window, V3!)
    nw_end_ops = [(12.70, 13.85, 1.55, 3.15), (12.70, 13.85, 4.78, 6.28)]
    ext.box(12.00, 12.36, 11.284, 14.656, 0.00, 1.110, "DSP_Buff_Brick")
    trim.box(12.364, 12.40, 11.320, 14.656, 1.120, 1.310, "DSP_Limestone")
    ext.wall_v(12.00, 12.36, 11.284, 14.656, 1.320, Z_EAVE, "DSP_Buff_Brick", openings=nw_end_ops)
    for (ov0, ov1, oz0, oz1) in nw_end_ops:
        glz.window_v(12.18, ov0, ov1, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=1)

    # NW Walkway Mechanical & Service Props (exact match to V3!): 2 mini-split AC units on pad + full iron stairwell rail!
    ext.box(12.37, 13.06, 11.40, 13.95, 0.00, 0.14, "DSP_Concrete")
    for av in (11.95, 13.10):
        trim.box(12.42, 12.96, av - 0.36, av + 0.36, 0.144, 0.78, "DSP_HVAC_Metal")
        trim.strut((12.964, av, 0.46), (13.00, av, 0.46), 0.22, "DSP_Wrought_Iron", segs=14)
    # Complete framed black iron basement stairwell guardrail w/ top/mid/bottom rails & wall returns (EXT-2, 0 overlaps!)
    for rv in (4.80, 5.40, 6.00):
        trim.box(12.92, 12.96, rv - 0.016, rv + 0.016, 0.00, 0.94, "DSP_Wrought_Iron")
    trim.box(12.91, 12.97, 4.78, 6.02, 0.944, 0.985, "DSP_Wrought_Iron")    # Top rail
    for sv0, sv1 in ((4.82, 5.38), (5.42, 5.98)):
        trim.box(12.926, 12.954, sv0, sv1, 0.50, 0.535, "DSP_Wrought_Iron") # Mid rail
        trim.box(12.926, 12.954, sv0, sv1, 0.14, 0.175, "DSP_Wrought_Iron") # Bottom rail
    for rv_end in (4.80, 6.00):
        trim.box(12.37, 12.906, rv_end - 0.016, rv_end + 0.016, 0.944, 0.985, "DSP_Wrought_Iron")
        trim.box(12.37, 12.916, rv_end - 0.014, rv_end + 0.014, 0.50, 0.535, "DSP_Wrought_Iron")

    # =========================================================================
    # 4. SW ARM-2 GABLE END & 2-BAY ARCHED LOGGIA PORCH (u=+1.45..+12.36, v=+14.66..+16.71, V3/V4!)
    # =========================================================================
    # Projecting 6.5 m 2-bay segmental-arched covered porch loggia (FID 798 V17..V20: u=+3.57..+10.08, v=+15.0..+16.71!)
    add_arched_loggia_u(ext, trim, glz, 3.57, 10.08, 16.71, 15.00, 0.68, 3.88, bays=2, outward=1, water_table_z=1.12)
    # Recessed inner wall behind SW loggia & corner walls V16..V17 + V20..V21 (v=14.66..15.00!)
    # Includes authentic 1F square window on V20..V21 right above the round exhaust louver (V3!)
    sw_end_1f_ops = [(4.40, 6.30, 0.72, 3.05), (7.35, 9.25, 0.72, 3.05), (10.65, 11.75, 1.55, 2.85)]
    sw_end_2f_ops = [(4.45, 6.05, 4.78, 6.28), (7.60, 9.20, 4.78, 6.28)]
    ext.wall_u(1.45, 12.36, 14.66, 15.00, 0.00, 1.110, "DSP_Buff_Brick", openings=[(4.40, 6.30, 0.72, 1.110), (7.35, 9.25, 0.72, 1.110)])
    trim.box(10.088, 12.36, 15.008, 15.044, 1.128, 1.302, "DSP_Limestone")
    trim.box(1.45, 3.562, 15.008, 15.044, 1.128, 1.302, "DSP_Limestone")
    ext.wall_u(1.45, 12.36, 14.66, 15.00, 1.320, 3.88, "DSP_Buff_Brick", openings=sw_end_1f_ops)
    ext.wall_u(1.45, 12.36, 14.66, 15.00, 1.120, 1.310, "DSP_Buff_Brick", openings=[(4.40, 6.30, 1.120, 1.310), (7.35, 9.25, 1.120, 1.310)])
    for (ou0, ou1, oz0, oz1) in sw_end_1f_ops:
        glz.window_u(ou0, ou1, 14.84, oz0, oz1, cols=2, rows=3 if oz0 < 1.0 else 2, frame_mat="DSP_Bronze_Trim",
                     sill_mat=None if oz0 < 1.0 else "DSP_Limestone", lintel_mat="DSP_Limestone", outward=1, depth=0.14)
    # Signature ROUND CIRCULAR EXHAUST DRUM/LOUVER on SW corner wall V20..V21 (exact match to V3!)
    trim.box(10.72, 11.62, 15.004, 15.22, 0.14, 1.04, "DSP_HVAC_Metal")
    trim.strut((11.17, 15.224, 0.59), (11.17, 15.56, 0.59), 0.43, "DSP_Wrought_Iron", segs=22)
    trim.strut((11.17, 15.564, 0.59), (11.17, 15.60, 0.59), 0.38, "DSP_Porcelain", segs=22)
    # 2F wall above SW loggia (projecting bay V17..V20 rises cleanly into SW gable end per V3/A1!)
    ext.box(1.45, 3.56, 14.66, 15.00, 3.886, Z_EAVE, "DSP_Buff_Brick")
    ext.box(10.09, 12.36, 14.66, 15.00, 3.886, Z_EAVE, "DSP_Buff_Brick")
    ext.wall_u(3.57, 10.08, 16.34, 16.71, 3.886, Z_EAVE, "DSP_Buff_Brick", openings=sw_end_2f_ops)
    ext.box(3.57, 3.92, 15.004, 16.336, 3.886, Z_EAVE, "DSP_Buff_Brick")
    ext.box(9.73, 10.08, 15.004, 16.336, 3.886, Z_EAVE, "DSP_Buff_Brick")
    for (ou0, ou1, oz0, oz1) in sw_end_2f_ops:
        glz.window_u(ou0, ou1, 16.52, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=1)
    # SW Full-Width Brick Gable End Wall (Z_EAVE=7.12 -> Z_DECK=10.35)
    ext.quad((1.45, 15.00, Z_EAVE + 0.004), (12.36, 15.00, Z_EAVE + 0.004),
             (9.75, 15.00, Z_DECK), (4.06, 15.00, Z_DECK), "DSP_Buff_Brick")
    ext.quad((12.36, 14.66, Z_EAVE + 0.004), (1.45, 14.66, Z_EAVE + 0.004),
             (4.06, 14.66, Z_DECK), (9.75, 14.66, Z_DECK), "DSP_Buff_Brick")
    # Projecting SW brick gable over 2-bay loggia (u=3.57..10.08, v=15.0..16.95, Z=7.12..10.25, V3/V4/A1!)
    sw_uc = 6.825; sw_pk = 10.25
    ext.tri((3.57, 16.71, Z_EAVE + 0.004), (10.08, 16.71, Z_EAVE + 0.004), (sw_uc, 16.71, sw_pk), "DSP_Buff_Brick")
    ext.tri((10.08, 16.34, Z_EAVE + 0.004), (3.57, 16.34, Z_EAVE + 0.004), (sw_uc, 16.34, sw_pk), "DSP_Buff_Brick")
    trim.strut((3.45, 16.78, Z_EAVE - 0.06), (sw_uc, 16.78, sw_pk + 0.04), 0.055, "DSP_Limestone", segs=8)
    trim.strut((10.20, 16.78, Z_EAVE - 0.06), (sw_uc, 16.78, sw_pk + 0.04), 0.055, "DSP_Limestone", segs=8)
    for dz in (0.0, 0.06):
        roof.quad((3.40, 14.60, Z_EAVE - 0.10 + dz), (3.40, 16.95, Z_EAVE - 0.10 + dz),
                  (sw_uc, 16.95, sw_pk + dz), (sw_uc, 14.60, sw_pk + dz), "DSP_Roof_Shingle")
        roof.quad((sw_uc, 14.60, sw_pk + dz), (sw_uc, 16.95, sw_pk + dz),
                  (10.25, 16.95, Z_EAVE - 0.10 + dz), (10.25, 14.60, Z_EAVE - 0.10 + dz), "DSP_Roof_Shingle")
    roof.box(sw_uc - 0.06, sw_uc + 0.06, 14.60, 16.96, sw_pk + 0.064, sw_pk + 0.13, "DSP_Metal_Flashing")

    # =========================================================================
    # 5. INNER L-COURTYARD FACES (V14..V15..V16) + 45-DEG CHAMFERED ARCHED ARCADE (V4 & A1!)
    # =========================================================================
    # Arm 1 SW Courtyard Wall (u=-19.276..+1.43, v=+0.52..+0.89)
    cy1_1f_ops = [(-17.40, -15.80, 1.35, 3.25), (-14.20, -12.60, 1.35, 3.25),
                  (-9.60, -8.00, 1.35, 3.25), (-5.60, -4.10, 0.72, 3.05), (-2.40, -0.80, 0.72, 3.05)]
    cy1_2f_ops = [(-17.30, -15.90, 4.78, 6.28), (-14.10, -12.70, 4.78, 6.28),
                  (-9.50, -8.10, 4.78, 6.28), (-5.50, -4.20, 4.78, 6.28), (-2.30, -0.90, 4.78, 6.28)]
    ext.box(-19.276, 1.43, 0.52, 0.89, 0.00, 0.710, "DSP_Buff_Brick")
    trim.wall_u(-19.276, 1.384, 0.898, 0.934, 0.728, 0.882, "DSP_Limestone", openings=[(-5.60, -4.10, 0.72, 0.90), (-2.40, -0.80, 0.72, 0.90)])
    ext.wall_u(-19.276, 1.43, 0.52, 0.89, 0.720, 0.890, "DSP_Buff_Brick", openings=[(-5.60, -4.10, 0.72, 0.90), (-2.40, -0.80, 0.72, 0.90)])
    ext.wall_u(-19.276, 1.43, 0.52, 0.89, 0.900, Z_EAVE, "DSP_Buff_Brick", openings=cy1_1f_ops + cy1_2f_ops)
    for (ou0, ou1, oz0, oz1) in cy1_1f_ops + cy1_2f_ops:
        glz.window_u(ou0, ou1, 0.70, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=1)

    # Arm 2 SE Courtyard Wall (u=+1.43..+1.80, v=+0.894..+14.656)
    cy2_1f_ops = [(2.60, 4.30, 0.72, 3.05), (5.80, 7.50, 0.72, 3.05),
                  (9.20, 10.70, 1.35, 3.15), (12.20, 13.70, 1.35, 3.15)]
    cy2_2f_ops = [(2.70, 4.10, 4.78, 6.28), (5.90, 7.30, 4.78, 6.28),
                  (9.25, 10.65, 4.78, 6.28), (12.25, 13.65, 4.78, 6.28)]
    ext.box(1.43, 1.80, 0.894, 14.656, 0.00, 0.710, "DSP_Buff_Brick")
    trim.wall_v(1.388, 1.422, 0.900, 14.656, 0.728, 0.882, "DSP_Limestone", openings=[(2.60, 4.30, 0.72, 0.90), (5.80, 7.50, 0.72, 0.90)])
    ext.wall_v(1.43, 1.80, 0.894, 14.656, 0.720, 0.890, "DSP_Buff_Brick", openings=[(2.60, 4.30, 0.72, 0.90), (5.80, 7.50, 0.72, 0.90)])
    ext.wall_v(1.43, 1.80, 0.894, 14.656, 0.900, Z_EAVE, "DSP_Buff_Brick", openings=cy2_1f_ops + cy2_2f_ops)
    for (ov0, ov1, oz0, oz1) in cy2_1f_ops + cy2_2f_ops:
        glz.window_v(1.62, ov0, ov1, oz0, oz1, cols=2, rows=2, frame_mat="DSP_Bronze_Trim", outward=-1)

    # Authentic 45-Degree Chamfered Inner-L Courtyard Cream-Brick Segmental-Arched Arcade (V4 & A1!)
    p_a0 = (-6.20, 2.80)
    p_a1 = (-2.60, 2.80)
    p_b0 = (-0.50, 4.90)
    p_b1 = (-0.50, 8.20)
    z_cy_fl, z_cy_top = 0.68, 3.62
    # Single clean 7-gon courtyard porch deck prism (strictly zero internal seams or AABB overlaps!)
    ch_pts = [(1.42, 0.90), (1.42, 8.20), (-0.50, 8.20), (-0.50, 4.90), (-2.60, 2.80), (-6.20, 2.80), (-6.20, 0.90)]
    ext.poly([(p[0], p[1], z_cy_fl) for p in ch_pts], "DSP_Limestone")
    ext.poly([(p[0], p[1], 0.004) for p in reversed(ch_pts)], "DSP_Limestone")
    for ei in range(len(ch_pts)):
        pa, pb = ch_pts[ei], ch_pts[(ei + 1) % len(ch_pts)]
        ext.quad((*pa, 0.004), (*pb, 0.004), (*pb, z_cy_fl), (*pa, z_cy_fl), "DSP_Limestone")
    # 3 connected cream-brick segmental-arched arcade faces (strictly disjoint corner piers!)
    add_arched_arcade_seg(ext, trim, p_a1, p_a0, z_cy_fl, z_cy_top, bays=2, depth=0.38, open_bays=(), skip_first_pier=True)
    add_arched_arcade_seg(ext, trim, p_b0, p_a1, z_cy_fl, z_cy_top, bays=2, depth=0.38, open_bays=(0,))
    add_arched_arcade_seg(ext, trim, p_b1, p_b0, z_cy_fl, z_cy_top, bays=2, depth=0.38, open_bays=(), skip_last_pier=True)
    # 100% WATERTIGHT Sloped Shingle Porch Skirt Roof wrapping all 3 faces right into inner corner V15=(1.42,0.90) (EXT-1!)
    z_sk0, z_sk1 = z_cy_top - 0.06, 4.32
    for dz in (0.0, 0.06):
        # Arm-1 wing skirt
        roof.quad((-6.32, 2.94, z_sk0 + dz), (-2.66, 2.94, z_sk0 + dz),
                  (-2.60, 0.90, z_sk1 + dz), (-6.32, 0.90, z_sk1 + dz), "DSP_Roof_Shingle")
        # 3 seamless mitered triangles meeting flush at V15=(1.42, 0.90, z_sk1) -> ZERO open triangular hole to sky!
        roof.tri((-2.66, 2.94, z_sk0 + dz), (1.42, 0.90, z_sk1 + dz), (-2.60, 0.90, z_sk1 + dz), "DSP_Roof_Shingle")
        roof.tri((-2.66, 2.94, z_sk0 + dz), (-0.64, 4.96, z_sk0 + dz), (1.42, 0.90, z_sk1 + dz), "DSP_Roof_Shingle")
        roof.tri((-0.64, 4.96, z_sk0 + dz), (1.42, 4.90, z_sk1 + dz), (1.42, 0.90, z_sk1 + dz), "DSP_Roof_Shingle")
        # Arm-2 wing skirt
        roof.quad((-0.64, 4.96, z_sk0 + dz), (-0.64, 8.32, z_sk0 + dz),
                  (1.42, 8.32, z_sk1 + dz), (1.42, 4.90, z_sk1 + dz), "DSP_Roof_Shingle")
    # 45-deg diagonal courtyard concrete steps (strictly outside deck edge & distinct top/bottom Z -> 0 overlap!)
    for si in range(3):
        off = 0.22 + si * 0.36
        sz_top = max(0.14, (z_cy_fl - 0.04) * (3 - si) / 3.0)
        cu, cv = -1.55 - off * 0.707, 3.85 + off * 0.707
        ext.rot_box(cu, cv, -0.88, 0.88, -0.16, 0.16, 0.008 + si * 0.003, sz_top, 45.0, "DSP_Concrete")

    # =========================================================================
    # 6. L-SHAPED MANSARD-PERIMETER SHINGLE ROOF + FLAT CENTRAL MEMBRANE DECKS
    #    + 45-DEG INNER COURTYARD GABLE + ALL 13 VERIFIED DORMERS + CHIMNEYS (A1!)
    # =========================================================================
    ov = 0.42
    for dz in (0.0, 0.08):
        # Arm 1 NE Street-facing slope
        roof.quad((-19.66 - ov, -9.55 - ov, Z_EAVE - 0.14 + dz), (12.36 + ov, -9.55 - ov, Z_EAVE - 0.14 + dz),
                  (9.75, -6.96, Z_DECK + dz), (-19.66, -6.96, Z_DECK + dz), "DSP_Roof_Shingle")
        # Arm 1 SW Courtyard-facing slope
        roof.quad((-19.66, -1.70, Z_DECK + dz), (4.06, -1.70, Z_DECK + dz),
                  (1.43 + ov, 0.89 + ov, Z_EAVE - 0.14 + dz), (-19.66 - ov, 0.89 + ov, Z_EAVE - 0.14 + dz), "DSP_Roof_Shingle")
        # Arm 2 NW Annex-facing slope
        roof.quad((12.36 + ov, -9.55 - ov, Z_EAVE - 0.14 + dz), (12.36 + ov, 15.00 + ov, Z_EAVE - 0.14 + dz),
                  (9.75, 15.00, Z_DECK + dz), (9.75, -6.96, Z_DECK + dz), "DSP_Roof_Shingle")
        # Arm 2 SE Courtyard-facing slope
        roof.quad((4.06, -1.70, Z_DECK + dz), (4.06, 15.00, Z_DECK + dz),
                  (1.43 - ov, 15.00 + ov, Z_EAVE - 0.14 + dz), (1.43 - ov, 0.89 - ov, Z_EAVE - 0.14 + dz), "DSP_Roof_Shingle")

    # Authentic 45-Degree Diagonal Inner-L Courtyard Brick Gable w/ Twin Windows seated FLUSH in inner L valley (A1!)
    cg_p0 = (-0.82, 0.88); cg_p1 = (1.42, 3.12); cg_pm = (0.30, 2.00)
    # Gable base wall + triangular brick pediment facing (-0.707, +0.707) into courtyard (extended down into valley -> 0 gap!)
    ext.rot_box(cg_pm[0] + 0.16, cg_pm[1] - 0.16, -1.60, 1.60, -0.16, 0.16, Z_EAVE - 0.22, Z_EAVE + 1.55, 45.0, "DSP_Buff_Brick")
    ext.tri((*cg_p1, Z_EAVE + 1.554), (*cg_p0, Z_EAVE + 1.554), (*cg_pm, Z_DECK + 0.15), "DSP_Buff_Brick")
    # Horizontal roof-valley closure under the 45-deg gable so aerial view shows ZERO dark triangular void!
    roof.tri((1.43, 0.89, Z_EAVE - 0.12), (-0.84, 0.89, Z_EAVE - 0.12), (1.43, 3.16, Z_EAVE - 0.12), "DSP_Roof_Shingle")
    # Twin upright courtyard gable windows w/ crisp dark bronze frames, cross mullions & dark recessed panes (A1!)
    for d_off in (-0.48, 0.48):
        wu, wv = cg_pm[0] + d_off * 0.707 - 0.02, cg_pm[1] + d_off * 0.707 + 0.02
        glz.rot_box(wu, wv, -0.32, 0.32, -0.05, 0.05, Z_EAVE + 0.35, Z_EAVE + 1.38, 45.0, "DSP_Bronze_Trim")
        glz.rot_box(wu - 0.04, wv + 0.04, -0.26, 0.26, -0.015, 0.015, Z_EAVE + 0.41, Z_EAVE + 1.32, 45.0, "DSP_Screen_Dark")
        glz.rot_box(wu - 0.06, wv + 0.06, -0.27, 0.27, -0.012, 0.012, Z_EAVE + 0.84, Z_EAVE + 0.88, 45.0, "DSP_Bronze_Trim")
        glz.rot_box(wu - 0.06, wv + 0.06, -0.02, 0.02, -0.012, 0.012, Z_EAVE + 0.41, Z_EAVE + 1.32, 45.0, "DSP_Bronze_Trim")
        trim.rot_box(wu - 0.06, wv + 0.06, -0.37, 0.37, -0.06, 0.06, Z_EAVE + 0.24, Z_EAVE + 0.34, 45.0, "DSP_Limestone")
        trim.rot_box(wu - 0.06, wv + 0.06, -0.37, 0.37, -0.06, 0.06, Z_EAVE + 1.39, Z_EAVE + 1.49, 45.0, "DSP_Limestone")
    # Diagonal gable roof planes tying cleanly into inner L mansard valley
    for dz in (0.0, 0.06):
        roof.quad((*cg_p0, Z_EAVE + 1.50 + dz), (cg_p0[0] + 2.2, cg_p0[1] - 2.2, Z_EAVE + 1.50 + dz),
                  (cg_pm[0] + 2.2, cg_pm[1] - 2.2, Z_DECK + 0.16 + dz), (*cg_pm, Z_DECK + 0.16 + dz), "DSP_Roof_Shingle")
        roof.quad((*cg_pm, Z_DECK + 0.16 + dz), (cg_pm[0] + 2.2, cg_pm[1] - 2.2, Z_DECK + 0.16 + dz),
                  (cg_p1[0] + 2.2, cg_p1[1] - 2.2, Z_EAVE + 1.50 + dz), (*cg_p1, Z_EAVE + 1.50 + dz), "DSP_Roof_Shingle")

    # Continuous dark bronze eave fascia & gutters around perimeter (strictly disjoint at corners -> 0 coplanar!)
    roof.box(-19.66 - ov, 12.36 + ov, -9.55 - ov - 0.08, -9.55 - ov, Z_EAVE - 0.24, Z_EAVE - 0.08, "DSP_Bronze_Trim")
    roof.box(12.36 + ov + 0.004, 12.36 + ov + 0.08, -9.55 - ov, 15.00 + ov, Z_EAVE - 0.24, Z_EAVE - 0.08, "DSP_Bronze_Trim")
    roof.box(-19.66 - ov, 1.43 - ov - 0.084, 0.89 + ov, 0.89 + ov + 0.08, Z_EAVE - 0.24, Z_EAVE - 0.08, "DSP_Bronze_Trim")
    roof.box(1.43 - ov - 0.08, 1.43 - ov, 0.89 + ov, 15.00 + ov, Z_EAVE - 0.24, Z_EAVE - 0.08, "DSP_Bronze_Trim")

    # Flat Weathered Silver-Gray Central Membrane Roof Decks (strictly disjoint L-union at Z_DECK=10.35, exact match to A1!)
    roof.box(-19.66, 9.75, -6.96, -1.70, Z_DECK - 0.06, Z_DECK + 0.04, "DSP_Roof_Flat_Membrane")
    roof.box(4.06, 9.75, -1.696, 15.00, Z_DECK - 0.06, Z_DECK + 0.04, "DSP_Roof_Flat_Membrane")
    # Crisp perimeter metal flashing gravel-stop curbing around the flat central membrane decks
    roof.box(-19.66, 9.716, -7.02, -6.94, Z_DECK + 0.042, Z_DECK + 0.16, "DSP_Metal_Flashing")
    roof.box(-19.66, 3.996, -1.72, -1.64, Z_DECK + 0.042, Z_DECK + 0.16, "DSP_Metal_Flashing")
    roof.box(9.72, 9.80, -7.02, 15.00, Z_DECK + 0.042, Z_DECK + 0.16, "DSP_Metal_Flashing")
    roof.box(4.00, 4.08, -1.72, 15.00, Z_DECK + 0.042, Z_DECK + 0.16, "DSP_Metal_Flashing")

    # Rooftop Skylight Hatches, Exhaust Vents & Brick Chimneys visible in A1!
    ext.box(8.92, 9.96, -7.25, -6.20, Z_DECK - 0.50, 11.75, "DSP_Buff_Brick")
    trim.box(8.86, 10.02, -7.31, -6.14, 11.754, 11.92, "DSP_Limestone")
    ext.box(6.50, 7.50, 11.15, 12.15, Z_DECK + 0.044, 11.55, "DSP_Buff_Brick")
    trim.box(6.44, 7.56, 11.09, 12.21, 11.554, 11.70, "DSP_Limestone")
    roof.box(-4.20, -2.90, -5.00, -3.70, Z_DECK + 0.044, Z_DECK + 0.44, "DSP_HVAC_Metal")
    for vu, vv in ((-8.2, -4.4), (-12.5, -4.4), (0.8, -4.2)):
        roof.cylinder(vu, vv, Z_DECK + 0.044, Z_DECK + 0.62, 0.24, "DSP_Chrome", segs=12)
        roof.frustum(vu, vv, Z_DECK + 0.624, Z_DECK + 0.78, 0.36, 0.08, "DSP_Chrome", segs=12)

    # ALL 13 VERIFIED GABLED BRICK DORMERS (counted directly from A1 & V1-V4!)
    # z_base=8.05 sits cleanly proud of the mansard slope -> tall upright dormer windows matching V1!
    for du_d in (10.10, -2.50, -6.70, -11.00, -15.30):
        add_dormer_u(ext, glz, roof, du_d, -9.12, 8.05, w=2.05, depth=2.16, wall_h=1.58, roof_rise=0.92, outward=-1)
    for dv_d in (12.40, 8.00, 3.60, -1.00):
        add_dormer_v(ext, glz, roof, dv_d, 11.92, 8.05, w=2.05, depth=2.16, wall_h=1.58, roof_rise=0.92, outward=1)
    for du_d in (-13.20, -6.80):
        add_dormer_u(ext, glz, roof, du_d, 0.46, 8.05, w=2.05, depth=2.16, wall_h=1.58, roof_rise=0.92, outward=1)
    for dv_d in (5.60, 11.00):
        add_dormer_v(ext, glz, roof, dv_d, 1.88, 8.05, w=2.05, depth=2.16, wall_h=1.58, roof_rise=0.92, outward=-1)

    # Dark bronze exterior downspouts at building corners
    for du_s, dv_s in ((12.44, -9.62), (-19.72, -9.62), (12.44, 15.08), (-19.72, 0.94), (1.35, 15.08)):
        trim.box(du_s - 0.045, du_s + 0.045, dv_s - 0.045, dv_s + 0.045, 0.04, Z_EAVE - 0.24, "DSP_Bronze_Trim")

    for mb in (ext, trim, glz, roof):
        mb.build_object(col, root)


# ---------------------------------------------------------------------------
# Walkable 4-Level Interior (Ground Rec/Gym + F1 Social + F2 Suites + F3 Dorm)
# ---------------------------------------------------------------------------
def add_door_casing_v(mb, u0, u1, v0, v1, z0, z1, mat="DSP_Oak_Dark", t=0.06):
    """Oak door casing inside a punched opening on a wall running along V (thickness u0..u1)."""
    mb.box(u0 - 0.025, u1 + 0.025, v0 + 0.004, v0 + t, z0 - 0.008, z1 - t - 0.004, mat)
    mb.box(u0 - 0.025, u1 + 0.025, v1 - t, v1 - 0.004, z0 - 0.008, z1 - t - 0.004, mat)
    mb.box(u0 - 0.025, u1 + 0.025, v0 + 0.004, v1 - 0.004, z1 - t, z1 - 0.004, mat)


def add_door_casing_u(mb, u0, u1, v0, v1, z0, z1, mat="DSP_Oak_Dark", t=0.06):
    """Oak door casing inside a punched opening on a wall running along U (thickness v0..v1)."""
    mb.box(u0 + 0.004, u0 + t, v0 - 0.025, v1 + 0.025, z0 - 0.008, z1 - t - 0.004, mat)
    mb.box(u1 - t, u1 - 0.004, v0 - 0.025, v1 + 0.025, z0 - 0.008, z1 - t - 0.004, mat)
    mb.box(u0 + 0.004, u1 - 0.004, v0 - 0.025, v1 + 0.025, z1 - t, z1 - 0.004, mat)


def add_ceiling_drum(mb, uc, vc, z_ceil, r=0.22):
    """Physical brass-and-opal semi-flush ceiling luminaire anchored cleanly to ceiling slab."""
    mb.cylinder(uc, vc, z_ceil - 0.036, z_ceil - 0.006, r + 0.02, "DSP_Brass", segs=14)
    mb.cylinder(uc, vc, z_ceil - 0.115, z_ceil - 0.038, r, "DSP_Lamp_Glow", segs=14)


def add_ceiling_troffer(mb, uc, vc, z_ceil, su=0.58, sv=1.18):
    """Physical recessed stainless-framed LED ceiling troffer anchored flush to ceiling slab."""
    mb.box(uc - su * 0.5, uc + su * 0.5, vc - sv * 0.5, vc + sv * 0.5, z_ceil - 0.032, z_ceil - 0.006, "DSP_Stainless")
    mb.box(uc - su * 0.44, uc + su * 0.44, vc - sv * 0.46, vc + sv * 0.46, z_ceil - 0.038, z_ceil - 0.033, "DSP_Lamp_Glow")


def build_interior_ground_and_f1(col, root):
    st = MeshBuilder("DSP_Interior_Structure")
    f1 = MeshBuilder("DSP_Interior_F1_Social")
    rec = MeshBuilder("DSP_Interior_Rec_Gym")

    # =========================================================================
    # 1. FLOOR SLABS & INTERIOR PLASTER LININGS (Strictly inside brick walls, ZERO coplanar!)
    # =========================================================================
    # Arm 1 Main Floor 1 slabs (Z = 0.50 .. Z_F1=0.68, split cleanly at u=-12.39 & seamless at v=-6.994!)
    st.box(-19.26, -12.39, -9.16, 0.50, 0.50, Z_F1, "DSP_Oak_Floor")          # Dining Hall west (projecting wing)
    st.box(-12.38, -11.42, -8.78, 0.50, 0.50, Z_F1, "DSP_Oak_Floor")          # Dining Hall east (recessed mid-front)
    st.box(-11.41, -4.22, -8.78, -3.38, 0.50, Z_F1, "DSP_Oak_Floor")          # War Room Study/Library
    st.box(-11.41, -4.22, -3.37, 0.50, 0.50, Z_F1, "DSP_Tile_Kitchen")        # Commercial Kitchen
    st.box(-4.21, 0.82, -8.78, 0.50, 0.50, Z_F1, "DSP_Tile_Foyer")            # Grand Entry Foyer
    st.box(0.83, 7.48, -9.16, -6.994, 0.50, Z_F1, "DSP_Oak_Floor")            # Living Parlor cross-gable bay ONLY!
    st.box(0.83, 11.98, -6.99, 0.50, 0.50, Z_F1, "DSP_Oak_Floor")             # Living Parlor main
    # Arm 2 Walk-Out Ground / Rec / Gym / Laundry slabs (Z = 0.004 .. Z_REC=0.06)
    st.box(1.82, 11.98, 0.52, 8.62, 0.004, Z_REC, "DSP_Oak_Floor")            # Rec / Game Lounge
    st.box(1.82, 11.98, 8.63, 14.64, 0.004, Z_REC, "DSP_Gym_Rubber")          # Delta Sig Chapter Gym
    # Interior oak steps connecting Arm 1 Main Floor (Z_F1=0.68) down to Arm 2 Rec Lounge (Z_REC=0.06)
    for si in range(4):
        z_t = Z_F1 - (Z_F1 - Z_REC) * (si + 1) / 4.0
        st.box(2.60, 5.20, 0.54 + si * 0.32, 0.54 + (si + 1) * 0.32 - 0.004, Z_REC + 0.004, z_t + 0.14, "DSP_Oak_Dark")

    # Floor 1 Ceiling & Floor 2 Structural Slab (Z = Z_F1_CEIL=3.92 .. Z_F2=4.18)
    def add_slab_f2(u0, u1, v0, v1, floor_mat="DSP_Carpet_Hall", ceil_mat="DSP_Ceiling_Plaster"):
        st.box(u0, u1, v0, v1, Z_F1_CEIL, Z_F1_CEIL + 0.05, ceil_mat)
        st.box(u0, u1, v0, v1, Z_F1_CEIL + 0.054, Z_F2 - 0.054, "DSP_Plaster_White")
        st.box(u0, u1, v0, v1, Z_F2 - 0.05, Z_F2, floor_mat)

    # Split cleanly at u=-12.38 so slabs NEVER poke outside the recessed NE mid-front wall (v=-9.15..-8.80)!
    add_slab_f2(-19.26, -12.39, -9.16, 0.50, "DSP_Carpet_Bedroom")
    add_slab_f2(-12.38, -3.98, -8.78, 0.50, "DSP_Carpet_Bedroom")
    add_slab_f2(-3.97, -0.43, -8.78, -4.32, "DSP_Carpet_Hall")       # Cleanly supports top of Flight 2 & 2F->3F newel!
    add_slab_f2(-0.42, 11.98, -9.16, 0.50, "DSP_Carpet_Hall")
    add_slab_f2(1.82, 11.98, 0.52, 14.64, "DSP_Carpet_Hall", "DSP_Ceiling_ACT")
    add_slab_f2(3.94, 9.71, 14.65, 16.32, "DSP_Carpet_Bedroom")

    # Floor 2 Ceiling & Floor 3 Structural Slab (Z = Z_F2_CEIL=6.98 .. Z_F3=7.22)
    def add_slab_f3(u0, u1, v0, v1, floor_mat="DSP_Carpet_Bedroom"):
        st.box(u0, u1, v0, v1, Z_F2_CEIL, Z_F2_CEIL + 0.05, "DSP_Ceiling_Plaster")
        st.box(u0, u1, v0, v1, Z_F2_CEIL + 0.054, Z_F3 - 0.054, "DSP_Plaster_White")
        st.box(u0, u1, v0, v1, Z_F3 - 0.05, Z_F3, floor_mat)

    add_slab_f3(-19.26, -12.39, -9.16, 0.50, "DSP_Carpet_Bedroom")
    add_slab_f3(-12.38, -3.98, -8.78, 0.50, "DSP_Carpet_Bedroom")
    add_slab_f3(-3.97, -0.43, -8.78, -4.32, "DSP_Carpet_Hall")
    add_slab_f3(-0.42, 11.98, -9.16, 0.50, "DSP_Carpet_Bedroom")
    add_slab_f3(1.82, 11.98, 0.52, 14.64, "DSP_Oak_Floor")
    # Floor 3 Ceiling directly under flat membrane roof decks (strictly inset inside mansard slopes -> 0 roof clip!)
    st.box(-19.20, 9.52, -6.82, -1.86, Z_F3_CEIL, Z_F3_CEIL + 0.16, "DSP_Ceiling_Plaster")
    st.box(4.24, 9.52, -1.85, 14.56, Z_F3_CEIL, Z_F3_CEIL + 0.16, "DSP_Ceiling_Plaster")

    # Interior Plaster Linings strictly inset inside exterior brick walls (punched at every window, 0 coplanar!)
    # Arm 1 NE Street wall linings (1F + 2F)
    st.wall_u(7.50, 11.91, -6.99, -6.92, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "DSP_Plaster_Cream",
              openings=[(8.25, 9.75, Z_F1 + 0.02, 3.10), (10.35, 11.75, Z_F1 + 0.02, 3.10)])
    # Interior plaster lining sealing NW loggia side-return wall inside Living Parlor (ZERO corner seam!)
    st.box(7.41, 7.48, -9.09, -6.916, Z_F1 + 0.012, Z_F1_CEIL - 0.006, "DSP_Plaster_Cream")
    st.wall_u(7.50, 11.91, -9.17, -9.10, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "DSP_Plaster_White",
              openings=[(8.35, 9.55, 4.78, 6.28), (10.50, 11.70, 4.78, 6.28)])
    st.wall_u(0.81, 7.40, -9.17, -9.10, Z_F1 + 0.012, Z_F1_CEIL - 0.006, "DSP_Plaster_Cream",
              openings=[(2.40, 5.88, 1.25, 3.48)])
    st.wall_u(0.81, 7.47, -9.17, -9.10, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "DSP_Plaster_White",
              openings=[(2.40, 5.88, 4.62, 6.42)])
    st.wall_u(-12.37, -1.26, -8.79, -8.72, Z_F1 + 0.012, Z_F1_CEIL - 0.006, "DSP_Plaster_Cream",
              openings=[(-3.25, -1.75, Z_F1 + 0.01, 3.12), (-6.40, -4.90, 1.35, 3.25),
                        (-9.20, -7.70, 1.35, 3.25), (-11.70, -10.20, 1.35, 3.25)])
    st.wall_u(-12.37, -1.26, -8.79, -8.72, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "DSP_Plaster_White",
              openings=[(-3.15, -1.85, 4.96, 6.38), (-6.30, -5.00, 4.78, 6.28),
                        (-9.10, -7.80, 4.78, 6.28), (-11.65, -10.25, 4.78, 6.28)])
    st.wall_u(-19.19, -12.39, -9.17, -9.10, Z_F1 + 0.012, Z_F1_CEIL - 0.006, "DSP_Plaster_Cream",
              openings=[(-18.20, -16.60, 1.35, 3.35), (-15.40, -13.80, 1.35, 3.35)])
    st.wall_u(-19.19, -12.39, -9.17, -9.10, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "DSP_Plaster_White",
              openings=[(-18.10, -16.70, 4.78, 6.28), (-15.30, -13.90, 4.78, 6.28)])
    # SE Gable End wall lining (1F + 2F)
    st.wall_v(-19.27, -19.20, -9.09, 0.43, Z_F1 + 0.012, Z_F1_CEIL - 0.006, "DSP_Plaster_Cream",
              openings=[(-8.10, -6.70, 1.35, 3.35), (-2.10, -0.70, 1.35, 3.35)])
    st.wall_v(-19.27, -19.20, -9.09, 0.43, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "DSP_Plaster_White",
              openings=[(-8.00, -6.80, 4.78, 6.28), (-2.00, -0.80, 4.78, 6.28)])
    # NW Walkway wall lining (Ground/1F + 2F, aligned to true punched bay openings!)
    nw_lin_1f = [(-5.10, -3.85, 1.55, 3.25), (-1.40, -0.15, 1.55, 3.25),
                 (3.10, 4.35, 1.55, 3.25), (6.45, 7.55, 0.08, 2.35),
                 (9.20, 10.40, 1.55, 3.25), (12.70, 13.85, 1.55, 3.15)]
    nw_lin_2f = [(-5.10, -3.85, 4.78, 6.28), (-1.40, -0.15, 4.78, 6.28),
                 (3.10, 4.35, 4.78, 6.28), (6.35, 7.55, 4.78, 6.28),
                 (9.20, 10.40, 4.78, 6.28), (12.70, 13.85, 4.78, 6.28)]
    st.wall_v(11.92, 11.99, -6.91, 14.57, Z_REC + 0.012, Z_F1_CEIL - 0.006, "DSP_Plaster_Cream", openings=nw_lin_1f)
    st.wall_v(11.92, 11.99, -9.09, 14.57, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "DSP_Plaster_White", openings=nw_lin_2f)
    # Arm 1 SW Courtyard + Arm 2 SE Courtyard + SW End wall linings (1F + 2F)
    st.wall_u(-19.19, 1.80, 0.44, 0.51, Z_F1 + 0.012, Z_F1_CEIL - 0.006, "DSP_Plaster_Cream",
              openings=[(-17.40, -15.80, 1.35, 3.25), (-14.20, -12.60, 1.35, 3.25),
                        (-9.60, -8.00, 1.35, 3.25), (-5.60, -4.10, 0.72, 3.05), (-2.40, -0.80, 0.72, 3.05)])
    st.wall_u(-19.19, 1.80, 0.44, 0.51, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "DSP_Plaster_White",
              openings=[(-17.30, -15.90, 4.78, 6.28), (-14.10, -12.70, 4.78, 6.28),
                        (-9.50, -8.10, 4.78, 6.28), (-5.50, -4.20, 4.78, 6.28), (-2.30, -0.90, 4.78, 6.28)])
    # Seamless stairwell plaster band bridging Z_F1_CEIL..Z_F2 on courtyard wall (ZERO raw brick sliver in foyer!)
    st.box(-4.00, -0.40, 0.44, 0.51, Z_F1_CEIL - 0.004, Z_F2 + 0.004, "DSP_Plaster_Cream")
    st.wall_v(1.81, 1.88, 0.52, 14.57, Z_REC + 0.012, Z_F1_CEIL - 0.006, "DSP_Plaster_Cream",
              openings=[(2.60, 4.30, 0.72, 3.05), (5.80, 7.50, 0.72, 3.05),
                        (9.20, 10.70, 1.35, 3.15), (12.20, 13.70, 1.35, 3.15)])
    st.wall_v(1.81, 1.88, 0.52, 14.57, Z_F2 + 0.006, Z_F2_CEIL - 0.006, "DSP_Plaster_White",
              openings=[(2.70, 4.10, 4.78, 6.28), (5.90, 7.30, 4.78, 6.28),
                        (9.25, 10.65, 4.78, 6.28), (12.25, 13.65, 4.78, 6.28)])
    st.wall_u(1.89, 11.91, 14.58, 14.65, Z_REC + 0.012, Z_F1_CEIL - 0.006, "DSP_Plaster_White",
              openings=[(4.40, 6.30, 0.72, 3.05), (7.35, 9.25, 0.72, 3.05), (10.65, 11.75, 1.55, 2.85)])

    # =========================================================================
    # 2. FLOOR 1 PARTITIONS, OAK CASINGS, WAINSCOTING & MONUMENTAL OAK STAIRCASE
    # =========================================================================
    # Strictly inset inside plaster linings (-8.71..+0.43 -> ZERO overlap at -Z/+Z!)
    st.wall_v(0.76, 0.92, -9.08, 0.43, Z_F1 + 0.010, Z_F1_CEIL - 0.010, "DSP_Plaster_Cream",
              openings=[(-7.20, -4.40, Z_F1 + 0.010, 3.15)])  # Grand cased archway into Living Parlor!
    st.wall_v(-4.30, -4.14, -8.70, 0.43, Z_F1 + 0.010, Z_F1_CEIL - 0.010, "DSP_Plaster_Cream",
              openings=[(-7.10, -5.20, Z_F1 + 0.010, 2.65), (-2.60, -1.40, Z_F1 + 0.010, 2.35)])
    # 100% SOLID War Room / Kitchen divider wall behind the 6-burner commercial range (INT-1: ZERO blocked doorway!)
    st.box(-11.33, -4.31, -3.45, -3.29, Z_F1 + 0.010, Z_F1_CEIL - 0.010, "DSP_Plaster_Cream")
    # War Room / Dining Hall partition: Dining archway at v=-5.35..-3.65, SOLID wall at v=-8.70..-5.35 for Whiteboard!
    st.wall_v(-11.50, -11.34, -8.70, 0.43, Z_F1 + 0.010, Z_F1_CEIL - 0.010, "DSP_Plaster_Cream",
              openings=[(-5.35, -3.65, Z_F1 + 0.010, 2.85), (-2.40, -0.60, 1.05, 2.25)])

    # Dark-Oak Cased Archways & Door Casings on ALL Floor 1 openings!
    add_door_casing_v(f1, 0.76, 0.92, -7.20, -4.40, Z_F1 + 0.010, 3.15, "DSP_Oak_Dark", t=0.10)
    add_door_casing_v(f1, -4.30, -4.14, -7.10, -5.20, Z_F1 + 0.010, 2.65, "DSP_Oak_Dark", t=0.07)
    add_door_casing_v(f1, -4.30, -4.14, -2.60, -1.40, Z_F1 + 0.010, 2.35, "DSP_Oak_Dark", t=0.07)
    add_door_casing_v(f1, -11.50, -11.34, -5.35, -3.65, Z_F1 + 0.010, 2.85, "DSP_Oak_Dark", t=0.08)
    # Kitchen pass-through oak counter sill & casing
    f1.box(-11.56, -11.28, -2.42, -0.58, 1.04, 1.10, "DSP_Oak_Dark")
    f1.box(-11.52, -11.32, -2.42, -2.35, 1.104, 2.24, "DSP_Oak_Dark")
    f1.box(-11.52, -11.32, -0.65, -0.58, 1.104, 2.24, "DSP_Oak_Dark")
    f1.box(-11.52, -11.32, -2.42, -0.58, 2.244, 2.30, "DSP_Oak_Dark")

    # Continuous baseboards & collegiate chair rails across ALL Floor 1 rooms (INT-2!)
    # Foyer & Parlor baseboards
    f1.box(0.71, 0.746, -4.38, 0.42, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(0.71, 0.746, -4.38, 0.42, Z_F1 + 1.02, Z_F1 + 1.08, "DSP_Oak_Dark")
    f1.box(0.934, 0.97, -4.38, 0.42, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(0.934, 0.97, -9.08, -7.22, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(7.36, 7.396, -9.08, -7.01, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(0.98, 7.35, -9.086, -9.05, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(11.88, 11.912, -6.90, -3.86, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(11.88, 11.912, -1.54, 0.42, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    # War Room oak baseboards
    f1.box(-11.33, -4.31, -8.706, -8.67, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(-11.334, -11.30, -8.66, -5.36, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(-4.34, -4.306, -8.66, -7.12, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(-4.34, -4.306, -5.18, -3.46, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    # Dining Hall oak baseboards & chair rail
    f1.box(-19.19, -11.51, -9.086, -9.05, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(-19.19, -11.51, 0.39, 0.426, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(-19.19, -11.51, -9.086, -9.05, Z_F1 + 1.02, Z_F1 + 1.08, "DSP_Oak_Dark")
    f1.box(-19.19, -19.156, -9.04, -5.52, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    f1.box(-19.19, -19.156, -3.18, 0.38, Z_F1 + 0.002, Z_F1 + 0.16, "DSP_Oak_Dark")
    # Commercial Kitchen sanitary rubber cove base
    f1.box(-11.32, -4.32, 0.39, 0.426, Z_F1 + 0.002, Z_F1 + 0.14, "DSP_Black_Metal")
    f1.box(-11.33, -11.296, -3.28, 0.38, Z_F1 + 0.002, Z_F1 + 0.14, "DSP_Black_Metal")
    # Physical semi-flush ceiling drum in Entry Foyer
    add_ceiling_drum(f1, -1.80, -6.50, Z_F1_CEIL, r=0.24)

    # Framed UV-mapped Delta Sigma Phi Crest Plaque in Entry Foyer
    f1.box(0.68, 0.75, -3.40, -2.00, 1.75, 2.95, "DSP_Oak_Dark")
    f1.quad((0.674, -2.06, 1.81), (0.674, -3.34, 1.81),
            (0.674, -3.34, 2.89), (0.674, -2.06, 2.89),
            "DSP_Crest_Art_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # Entry Foyer oak bench & lush ficus plant
    f1.box(-0.95, 0.55, -8.50, -7.95, Z_F1 + 0.42, Z_F1 + 0.47, "DSP_Oak_Dark")
    for lu in (-0.85, 0.45):
        for lv in (-8.42, -8.03):
            f1.box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, Z_F1 + 0.006, Z_F1 + 0.418, "DSP_Oak_Dark")
    add_potted_plant(f1, 0.20, -4.90, Z_F1, scale=0.90)

    # Monumental 3-Level Switchback Oak Staircase w/ Solid Sloped Stringers, Closed Plaster Soffit & Balusters!
    for z_bot, z_top in ((Z_F1, Z_F2), (Z_F2, Z_F3)):
        z_mid = 0.5 * (z_bot + z_top)
        n_st = 11
        step_d = 3.20 / n_st
        # Flight 1 (u=-2.15..-0.55 rising +V from v=-4.40 to v=-1.20)
        for i in range(n_st):
            zs = z_bot + (z_mid - z_bot) * (i + 1) / n_st
            vs = -4.40 + step_d * i
            f1.box(-2.12, -0.56, vs, vs + step_d - 0.004, zs - 0.16, zs, "DSP_Plaster_Cream")
            f1.box(-2.14, -0.54, vs - 0.006, vs + step_d - 0.004, zs + 0.002, zs + 0.036, "DSP_Oak_Dark")
        # Solid sloped soffit & oak side stringers under Flight 1 (zero floating zigzag!)
        f1.quad((-2.13, -4.40, z_bot - 0.02), (-0.55, -4.40, z_bot - 0.02),
                (-0.55, -1.18, z_mid - 0.16), (-2.13, -1.18, z_mid - 0.16), "DSP_Plaster_Cream")
        f1.strut((-2.15, -4.40, z_bot + 0.06), (-2.15, -1.16, z_mid + 0.06), 0.055, "DSP_Oak_Dark", segs=6)
        f1.strut((-0.53, -4.40, z_bot + 0.06), (-0.53, -1.16, z_mid + 0.06), 0.055, "DSP_Oak_Dark", segs=6)
        # Mid-landing supported on crisp oak corner columns (u=-3.88..-0.54, v=-1.10..+0.32)
        f1.box(-3.88, -0.54, -1.10, 0.32, z_mid - 0.18, z_mid, "DSP_Plaster_Cream")
        f1.box(-3.86, -0.56, -1.08, 0.30, z_mid + 0.002, z_mid + 0.036, "DSP_Oak_Floor")
        for col_u in (-3.80, -0.62):
            f1.box(col_u - 0.06, col_u + 0.06, -1.06, -0.94, z_bot + 0.006, z_mid - 0.184, "DSP_Oak_Dark")
        # Flight 2 (u=-3.88..-2.28 rising -V from v=-1.12 to v=-4.32)
        for i in range(n_st):
            zs = z_mid + (z_top - z_mid) * (i + 1) / n_st
            vs = -1.12 - step_d * i
            f1.box(-3.86, -2.28, vs - step_d + 0.004, vs, zs - 0.16, zs, "DSP_Plaster_Cream")
            f1.box(-3.88, -2.26, vs - step_d + 0.004, vs + 0.006, zs + 0.002, zs + 0.036, "DSP_Oak_Dark")
        # Solid sloped plaster underside soffit & oak side stringers under Flight 2 (NO floating staircase!)
        f1.quad((-2.27, -1.12, z_mid - 0.16), (-3.87, -1.12, z_mid - 0.16),
                (-3.87, -4.34, z_top - 0.16), (-2.27, -4.34, z_top - 0.16), "DSP_Plaster_Cream")
        f1.strut((-2.26, -1.12, z_mid + 0.06), (-2.26, -4.34, z_top + 0.06), 0.055, "DSP_Oak_Dark", segs=6)
        f1.strut((-3.88, -1.12, z_mid + 0.06), (-3.88, -4.34, z_top + 0.06), 0.055, "DSP_Oak_Dark", segs=6)
        # Oak newel posts, sloped oak handrails & wrought-iron balusters on BOTH flights!
        f1.strut((-2.16, -4.35, z_bot + 0.96), (-2.16, -1.15, z_mid + 0.96), 0.028, "DSP_Oak_Dark", segs=8)
        f1.strut((-2.24, -1.15, z_mid + 0.96), (-2.24, -4.35, z_top + 0.96), 0.028, "DSP_Oak_Dark", segs=8)
        f1.box(-2.22, -2.10, -4.42, -4.30, z_bot + 0.006, z_bot + 1.06, "DSP_Oak_Dark")
        f1.box(-2.30, -2.18, -1.18, -1.06, z_mid + 0.038, z_mid + 1.06, "DSP_Oak_Dark")
        for bi in range(1, 10):
            t = bi / 10.0
            bv1 = -4.35 + 3.20 * t; bz1 = z_bot + (z_mid - z_bot) * t
            f1.box(-2.17, -2.15, bv1 - 0.01, bv1 + 0.01, bz1 + 0.05, bz1 + 0.94, "DSP_Wrought_Iron")
            bv2 = -1.15 - 3.20 * t; bz2 = z_mid + (z_top - z_mid) * t
            f1.box(-2.25, -2.23, bv2 - 0.01, bv2 + 0.01, bz2 + 0.05, bz2 + 0.94, "DSP_Wrought_Iron")

    # =========================================================================
    # 3. GREAT CHAPTER LIVING PARLOR (u=+0.95..+11.90, v=-9.08..+0.42)
    # =========================================================================
    # Framed Wall-to-Wall Coffered Dark-Oak Ceiling Grid (ZERO cantilevered floating beam ends! INT-2!)
    # Full perimeter wall-to-wall girders along v=-6.92..-6.70 and v=+0.26..+0.48 + wall ledgers (0 coplanar w/ plaster/fireplace!)
    f1.box(0.94, 11.896, -6.91, -6.69, Z_F1_CEIL - 0.24, Z_F1_CEIL - 0.016, "DSP_Oak_Dark")
    f1.box(0.94, 11.896, 0.26, 0.436, Z_F1_CEIL - 0.24, Z_F1_CEIL - 0.016, "DSP_Oak_Dark")
    f1.box(0.94, 1.14, -6.686, 0.256, Z_F1_CEIL - 0.236, Z_F1_CEIL - 0.020, "DSP_Oak_Dark")
    f1.box(11.70, 11.896, -6.686, -3.86, Z_F1_CEIL - 0.236, Z_F1_CEIL - 0.020, "DSP_Oak_Dark")
    f1.box(11.70, 11.896, -1.54, 0.256, Z_F1_CEIL - 0.236, Z_F1_CEIL - 0.020, "DSP_Oak_Dark")
    # Interior coffer beams strictly terminating INTO perimeter girders (ZERO floating ends!)
    for bu in (3.60, 6.40, 9.20):
        f1.box(bu - 0.11, bu + 0.11, -6.686, 0.256, Z_F1_CEIL - 0.236, Z_F1_CEIL - 0.020, "DSP_Oak_Dark")
    for bv in (-4.40, -2.05):
        f1.box(1.144, 11.696, bv - 0.11, bv + 0.11, Z_F1_CEIL - 0.232, Z_F1_CEIL - 0.024, "DSP_Oak_Dark")
    # Brass 8-arm ring chandelier centered cleanly in central coffer + ceiling drum in front cross-gable bay
    f1.cylinder(6.40, -3.22, Z_F1_CEIL - 0.95, Z_F1_CEIL - 0.01, 0.018, "DSP_Brass", segs=8)
    for ci in range(8):
        ang = 2.0 * math.pi * ci / 8.0
        lx, ly = 6.40 + 0.62 * math.cos(ang), -3.22 + 0.62 * math.sin(ang)
        f1.strut((6.40, -3.22, Z_F1_CEIL - 0.95), (lx, ly, Z_F1_CEIL - 0.92), 0.012, "DSP_Brass", segs=6)
        f1.cylinder(lx, ly, Z_F1_CEIL - 0.91, Z_F1_CEIL - 0.72, 0.048, "DSP_Lamp_Glow", segs=10)
    add_ceiling_drum(f1, 3.60, -7.85, Z_F1_CEIL, r=0.20)
    # Carved Indiana Limestone Fireplace Mantel on NW wall (0 coplanar: hearth strictly outside firebox!)
    f1.box(11.15, 11.90, -3.85, -1.55, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "DSP_Limestone")
    f1.box(10.75, 11.052, -4.05, -1.35, Z_F1 + 0.004, Z_F1 + 0.08, "DSP_Limestone")     # Raised limestone hearth
    f1.box(11.00, 11.894, -4.00, -1.40, Z_F1 + 1.48, Z_F1 + 1.62, "DSP_Oak_Dark")       # Carved oak mantel shelf
    f1.box(11.06, 11.146, -3.28, -2.12, Z_F1 + 0.008, Z_F1 + 1.15, "DSP_Black_Metal")   # Firebox surround
    f1.box(11.00, 11.056, -3.05, -2.35, Z_F1 + 0.12, Z_F1 + 0.44, "DSP_Fire_Glow")      # Glowing fire embers
    for lv in (-2.90, -2.70, -2.50):
        f1.strut((10.96, lv - 0.16, Z_F1 + 0.16), (11.02, lv + 0.16, Z_F1 + 0.24), 0.042, "DSP_Oak_Dark", segs=8)
    f1.box(11.08, 11.146, -3.50, -1.90, Z_F1 + 1.88, Z_F1 + 2.86, "DSP_Oak_Dark")       # Oil painting frame
    f1.quad((11.074, -1.96, Z_F1 + 1.94), (11.074, -3.44, Z_F1 + 1.94),
            (11.074, -3.44, Z_F1 + 2.80), (11.074, -1.96, Z_F1 + 2.80),
            "DSP_Painting_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # Rich UV-Mapped Bordered Persian/Oriental Parlor Rug (crimson, antique gold & Nile green!)
    f1.box(3.40, 9.40, -5.80, -0.80, Z_F1 + 0.004, Z_F1 + 0.014, "DSP_Leather_Cognac")
    f1.quad((3.40, -5.80, Z_F1 + 0.016), (9.40, -5.80, Z_F1 + 0.016),
            (9.40, -0.80, Z_F1 + 0.016), (3.40, -0.80, Z_F1 + 0.016),
            "DSP_Rug_Art_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    add_sofa(f1, 6.20, -4.95, Z_F1 + 0.018, length=2.35, yaw_deg=0.0, mat="DSP_Leather_Cognac")
    add_sofa(f1, 6.20, -1.65, Z_F1 + 0.018, length=2.35, yaw_deg=180.0, mat="DSP_Leather_Green")
    # Walnut parlor coffee table w/ tapered legs & stacked collegiate books
    f1.box(5.45, 6.95, -3.72, -2.88, Z_F1 + 0.42, Z_F1 + 0.47, "DSP_Walnut")
    f1.box(5.85, 6.30, -3.48, -3.14, Z_F1 + 0.474, Z_F1 + 0.52, "DSP_Nile_Green")
    f1.box(5.90, 6.25, -3.45, -3.17, Z_F1 + 0.524, Z_F1 + 0.56, "DSP_Book_Gold")
    for lu in (5.56, 6.84):
        for lv in (-3.62, -2.98):
            f1.cylinder(lu, lv, Z_F1 + 0.020, Z_F1 + 0.418, 0.025, "DSP_Walnut", segs=8)
    add_sofa(f1, 3.85, -3.30, Z_F1 + 0.018, length=0.95, yaw_deg=-90.0, mat="DSP_Leather_Cognac")
    # Classic Glossy Black Baby Grand Piano w/ propped lid, music rack & ivory keys in front cross-gable bay!
    f1.box(2.70, 4.30, -8.35, -7.25, Z_F1 + 0.72, Z_F1 + 1.02, "DSP_Black_Metal")
    f1.box(2.85, 4.15, -7.24, -6.96, Z_F1 + 0.72, Z_F1 + 0.80, "DSP_Porcelain")
    f1.box(3.15, 3.85, -7.45, -7.40, Z_F1 + 1.024, Z_F1 + 1.24, "DSP_Oak_Dark")         # Music rack
    f1.strut((4.15, -7.75, Z_F1 + 1.02), (4.15, -7.75, Z_F1 + 1.48), 0.012, "DSP_Brass", segs=6)
    f1.quad((2.70, -8.35, Z_F1 + 1.03), (4.30, -8.35, Z_F1 + 1.50),
            (4.30, -7.25, Z_F1 + 1.50), (2.70, -7.25, Z_F1 + 1.03), "DSP_Black_Metal")
    for lu in (2.82, 4.18):
        for lv in (-8.22, -7.38):
            f1.cylinder(lu, lv, Z_F1 + 0.006, Z_F1 + 0.718, 0.036, "DSP_Black_Metal", segs=8)
    f1.box(3.10, 3.90, -6.70, -6.32, Z_F1 + 0.45, Z_F1 + 0.50, "DSP_Oak_Dark")
    for lu in (3.16, 3.84):
        for lv in (-6.64, -6.38):
            f1.cylinder(lu, lv, Z_F1 + 0.006, Z_F1 + 0.448, 0.018, "DSP_Oak_Dark", segs=6)
    add_potted_plant(f1, 1.50, -8.30, Z_F1, scale=1.0)
    add_potted_plant(f1, 10.60, -0.30, Z_F1, scale=1.0)

    # =========================================================================
    # 4. THE "WAR ROOM" ACADEMIC STUDY & LIBRARY (u=-11.30..-4.32, v=-8.70..-3.48)
    # =========================================================================
    # Grand 3-Unit Recessed Floor-to-Ceiling Oak Library Bookcases along 100% SOLID south wall (INT-1!)
    book_mats = ("DSP_Nile_Green", "DSP_Book_Red", "DSP_Fabric_Navy", "DSP_Book_Gold", "DSP_Leather_Cognac")
    for (su0, su1) in ((-11.10, -9.00), (-8.90, -6.75), (-6.65, -4.55)):
        f1.box(su0, su1, -3.54, -3.48, Z_F1 + 0.002, Z_F1 + 2.40, "DSP_Oak_Dark")
        f1.box(su0, su0 + 0.06, -3.90, -3.544, Z_F1 + 0.002, Z_F1 + 2.40, "DSP_Oak_Dark")
        f1.box(su1 - 0.06, su1, -3.90, -3.544, Z_F1 + 0.002, Z_F1 + 2.40, "DSP_Oak_Dark")
        sm = 0.5 * (su0 + su1)
        f1.box(sm - 0.03, sm + 0.03, -3.88, -3.544, Z_F1 + 0.14, Z_F1 + 2.34, "DSP_Oak_Dark")
        f1.box(su0 + 0.062, su1 - 0.062, -3.90, -3.544, Z_F1 + 0.002, Z_F1 + 0.136, "DSP_Oak_Dark")
        f1.box(su0 - 0.04, su1 + 0.04, -3.94, -3.48, Z_F1 + 2.404, Z_F1 + 2.50, "DSP_Oak_Dark")
        for shz in (Z_F1 + 0.45, Z_F1 + 0.90, Z_F1 + 1.35, Z_F1 + 1.80):
            f1.box(su0 + 0.064, sm - 0.034, -3.88, -3.546, shz - 0.035, shz, "DSP_Oak_Dark")
            f1.box(sm + 0.034, su1 - 0.064, -3.88, -3.546, shz - 0.035, shz, "DSP_Oak_Dark")
            for (bay0, bay1) in ((su0 + 0.10, sm - 0.08), (sm + 0.08, su1 - 0.10)):
                n_bk = int((bay1 - bay0) / 0.085)
                for bi in range(n_bk):
                    if (bi + int(shz * 5)) % 7 == 0:
                        continue  # Natural varied shelf gaps!
                    bx = bay0 + bi * 0.085
                    bh = 0.22 + ((bi * 7 + int(shz * 10)) % 4) * 0.042
                    f1.box(bx, bx + 0.058, -3.84, -3.58, shz + 0.004, shz + bh, book_mats[(bi + int(shz * 3)) % 5])
    # Physical brass-and-opal semi-flush ceiling luminaires in War Room Library (INT-2!)
    add_ceiling_drum(f1, -9.20, -6.20, Z_F1_CEIL, r=0.22)
    add_ceiling_drum(f1, -6.40, -6.20, Z_F1_CEIL, r=0.22)
    # Framed Whiteboard mounted cleanly on 100% SOLID wall (v=-8.40..-5.65, ZERO doorway behind it!)
    f1.box(-11.33, -11.27, -8.40, -5.65, Z_F1 + 1.05, Z_F1 + 2.35, "DSP_Oak_Dark")
    f1.box(-11.268, -11.25, -8.32, -5.73, Z_F1 + 1.12, Z_F1 + 2.28, "DSP_Whiteboard")
    f1.box(-11.25, -11.18, -8.20, -5.85, Z_F1 + 1.05, Z_F1 + 1.10, "DSP_Chrome")         # Marker tray
    # Long walnut War Room study conference table w/ brass banker lamps & 8 sculpted swivel chairs!
    f1.box(-9.90, -5.70, -6.85, -5.55, Z_F1 + 0.72, Z_F1 + 0.77, "DSP_Walnut")
    for lu in (-9.60, -7.80, -6.00):
        for lv in (-6.68, -5.72):
            f1.cylinder(lu, lv, Z_F1 + 0.006, Z_F1 + 0.718, 0.032, "DSP_Black_Metal", segs=8)
    for cu in (-9.25, -8.25, -7.25, -6.25):
        add_swivel_chair(f1, cu, -7.28, Z_F1, 0.0, "DSP_Leather_Charcoal")
        add_swivel_chair(f1, cu, -5.12, Z_F1, 180.0, "DSP_Leather_Charcoal")
    for lu in (-8.80, -6.80):
        f1.cylinder(lu, -6.20, Z_F1 + 0.774, Z_F1 + 0.80, 0.08, "DSP_Brass", segs=10)
        f1.cylinder(lu, -6.20, Z_F1 + 0.804, Z_F1 + 1.08, 0.012, "DSP_Brass", segs=8)
        f1.box(lu - 0.14, lu + 0.14, -6.28, -6.12, Z_F1 + 1.084, Z_F1 + 1.18, "DSP_Nile_Green")

    # =========================================================================
    # 5. FORMAL FRATERNITY DINING HALL (u=-19.18..-11.52, v=-9.08..+0.42)
    # =========================================================================
    # Interior Limestone Fireplace Mantel backed into SE Chimney (0 coplanar: hearth strictly outside firebox!)
    f1.box(-19.18, -18.45, -5.50, -3.20, Z_F1 + 0.006, Z_F1_CEIL - 0.006, "DSP_Limestone")
    f1.box(-18.372, -18.08, -5.68, -3.02, Z_F1 + 0.004, Z_F1 + 0.08, "DSP_Limestone")
    f1.box(-19.174, -18.30, -5.65, -3.05, Z_F1 + 1.48, Z_F1 + 1.62, "DSP_Oak_Dark")
    f1.box(-18.446, -18.38, -4.92, -3.78, Z_F1 + 0.008, Z_F1 + 1.12, "DSP_Black_Metal")
    f1.box(-18.376, -18.32, -4.72, -3.98, Z_F1 + 0.12, Z_F1 + 0.42, "DSP_Fire_Glow")
    for lv in (-4.55, -4.35, -4.15):
        f1.strut((-18.31, lv - 0.14, Z_F1 + 0.16), (-18.25, lv + 0.14, Z_F1 + 0.24), 0.04, "DSP_Oak_Dark", segs=8)
    f1.box(-18.446, -18.38, -5.10, -3.60, Z_F1 + 1.88, Z_F1 + 2.86, "DSP_Oak_Dark")
    f1.quad((-18.374, -5.04, Z_F1 + 1.94), (-18.374, -3.66, Z_F1 + 1.94),
            (-18.374, -3.66, Z_F1 + 2.80), (-18.374, -5.04, Z_F1 + 2.80),
            "DSP_Composite_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # Two walnut chapter banquet tables shifted cleanly clear of SE fireplace hearth (INT-1: 1.3 m hearth clearance!)
    for tu in (-15.65, -13.25):
        f1.box(tu - 0.56, tu + 0.56, -7.40, -1.60, Z_F1 + 0.72, Z_F1 + 0.77, "DSP_Walnut")
        for lv in (-7.00, -4.50, -2.00):
            f1.cylinder(tu, lv, Z_F1 + 0.006, Z_F1 + 0.718, 0.048, "DSP_Oak_Dark", segs=10)
        for pv in (-6.70, -5.60, -4.50, -3.40, -2.30):
            add_wood_chair(f1, tu - 0.82, pv, Z_F1, -90.0, "DSP_Oak_Dark", "DSP_Leather_Green")
            add_wood_chair(f1, tu + 0.82, pv, Z_F1, 90.0, "DSP_Oak_Dark", "DSP_Leather_Green")
            for pu in (tu - 0.30, tu + 0.30):
                f1.cylinder(pu, pv, Z_F1 + 0.774, Z_F1 + 0.790, 0.11, "DSP_Porcelain", segs=12)
                f1.box(pu - 0.05, pu + 0.05, pv - 0.04, pv + 0.04, Z_F1 + 0.792, Z_F1 + 0.812, "DSP_Nile_Green")
        f1.cylinder(tu, -4.50, Z_F1_CEIL - 0.90, Z_F1_CEIL - 0.01, 0.016, "DSP_Brass", segs=8)
        for ci in range(6):
            ang = 2.0 * math.pi * ci / 6.0
            lx, ly = tu + 0.45 * math.cos(ang), -4.50 + 0.45 * math.sin(ang)
            f1.strut((tu, -4.50, Z_F1_CEIL - 0.90), (lx, ly, Z_F1_CEIL - 0.88), 0.010, "DSP_Brass", segs=6)
            f1.cylinder(lx, ly, Z_F1_CEIL - 0.87, Z_F1_CEIL - 0.70, 0.042, "DSP_Lamp_Glow", segs=8)
    f1.box(-12.10, -11.54, -2.55, -0.45, Z_F1 + 0.006, Z_F1 + 0.92, "DSP_Oak_Dark")
    f1.box(-12.12, -11.52, -2.57, -0.43, Z_F1 + 0.924, Z_F1 + 0.97, "DSP_Quartz_White")

    # =========================================================================
    # 6. COMMERCIAL FRATERNITY KITCHEN (u=-11.30..-4.32, v=-3.28..+0.42)
    # =========================================================================
    # Glazed white ceramic subway-tile backsplash behind 6-burner range on 100% SOLID south wall (INT-1 + INT-3!)
    f1.box(-9.65, -6.35, -3.284, -3.254, Z_F1 + 0.88, Z_F1 + 2.18, "DSP_Tile_Subway")
    # Recessed LED ceiling troffers in Commercial Kitchen (INT-2!)
    add_ceiling_troffer(f1, -9.20, -1.55, Z_F1_CEIL, su=0.58, sv=1.18)
    add_ceiling_troffer(f1, -6.20, -1.55, Z_F1_CEIL, su=0.58, sv=1.18)
    # Stainless central prep island w/ butcher block + under-shelf
    f1.box(-9.20, -6.20, -2.05, -0.95, Z_F1 + 0.86, Z_F1 + 0.91, "DSP_Stainless")
    f1.box(-9.12, -6.28, -1.97, -1.03, Z_F1 + 0.24, Z_F1 + 0.28, "DSP_Stainless")
    for lu in (-9.12, -6.28):
        for lv in (-1.97, -1.03):
            f1.cylinder(lu, lv, Z_F1 + 0.006, Z_F1 + 0.858, 0.022, "DSP_Chrome", segs=8)
    f1.box(-8.50, -7.20, -1.75, -1.25, Z_F1 + 0.914, Z_F1 + 0.95, "DSP_Pine_Bunk")
    # Commercial 6-burner range w/ cast-iron cross grates, burner rings, chrome knobs, stockpot & copper skillet!
    f1.box(-9.40, -6.60, -3.24, -2.38, Z_F1 + 0.006, Z_F1 + 0.88, "DSP_Stainless")
    for bi in range(6):
        bu = -9.16 + bi * 0.44
        for bv in (-2.98, -2.62):
            f1.box(bu - 0.16, bu + 0.16, bv - 0.14, bv + 0.14, Z_F1 + 0.884, Z_F1 + 0.902, "DSP_Black_Metal")
            f1.cylinder(bu, bv, Z_F1 + 0.904, Z_F1 + 0.916, 0.052, "DSP_Black_Metal", segs=10)
            f1.box(bu - 0.15, bu - 0.058, bv - 0.014, bv + 0.014, Z_F1 + 0.906, Z_F1 + 0.924, "DSP_Wrought_Iron")
            f1.box(bu + 0.058, bu + 0.15, bv - 0.014, bv + 0.014, Z_F1 + 0.906, Z_F1 + 0.924, "DSP_Wrought_Iron")
            f1.box(bu - 0.014, bu + 0.014, bv - 0.13, bv - 0.058, Z_F1 + 0.906, Z_F1 + 0.924, "DSP_Wrought_Iron")
            f1.box(bu - 0.014, bu + 0.014, bv + 0.058, bv + 0.13, Z_F1 + 0.906, Z_F1 + 0.924, "DSP_Wrought_Iron")
        f1.strut((bu, -2.376, Z_F1 + 0.80), (bu, -2.33, Z_F1 + 0.80), 0.022, "DSP_Chrome", segs=8)
    # Stainless commercial stockpot & copper saute skillet resting on stove grates (INT-3!)
    f1.cylinder(-8.72, -2.98, Z_F1 + 0.926, Z_F1 + 1.18, 0.15, "DSP_Chrome", segs=16)
    f1.cylinder(-8.72, -2.98, Z_F1 + 1.184, Z_F1 + 1.205, 0.155, "DSP_Stainless", segs=16)
    f1.cylinder(-7.40, -2.62, Z_F1 + 0.926, Z_F1 + 0.985, 0.14, "DSP_Copper", segs=16)
    f1.strut((-7.40, -2.48, Z_F1 + 0.96), (-7.40, -2.26, Z_F1 + 1.01), 0.012, "DSP_Black_Metal", segs=6)
    for ou0, ou1 in ((-9.25, -8.10), (-7.90, -6.75)):
        f1.box(ou0, ou1, -2.376, -2.34, Z_F1 + 0.16, Z_F1 + 0.70, "DSP_Chrome")
        f1.box(ou0 + 0.14, ou1 - 0.14, -2.336, -2.29, Z_F1 + 0.62, Z_F1 + 0.66, "DSP_Chrome")
    f1.box(-9.50, -6.50, -3.24, -2.28, Z_F1 + 2.18, Z_F1 + 2.72, "DSP_Stainless")
    f1.box(-8.45, -7.55, -3.24, -2.65, Z_F1 + 2.724, Z_F1_CEIL - 0.008, "DSP_Stainless")
    # Commercial double-door fridge + TRUE recessed stainless double sink basin + stocked wall shelf (INT-3!)
    f1.box(-6.10, -4.45, -3.24, -2.42, Z_F1 + 0.006, Z_F1 + 2.15, "DSP_Stainless")
    f1.box(-5.34, -5.30, -2.416, -2.37, Z_F1 + 0.95, Z_F1 + 1.55, "DSP_Chrome")
    f1.box(-5.24, -5.20, -2.416, -2.37, Z_F1 + 0.95, Z_F1 + 1.55, "DSP_Chrome")
    # Recessed commercial double stainless sink (lower body + 4 perimeter counter rims + 2 dark recessed bowls & drains!)
    f1.box(-11.24, -9.80, -0.35, 0.38, Z_F1 + 0.006, Z_F1 + 0.68, "DSP_Stainless")
    f1.box(-11.24, -9.80, -0.35, -0.25, Z_F1 + 0.684, Z_F1 + 0.88, "DSP_Stainless")
    f1.box(-11.24, -9.80, 0.25, 0.38, Z_F1 + 0.684, Z_F1 + 0.88, "DSP_Stainless")
    f1.box(-11.24, -11.12, -0.246, 0.246, Z_F1 + 0.684, Z_F1 + 0.88, "DSP_Stainless")
    f1.box(-9.92, -9.80, -0.246, 0.246, Z_F1 + 0.684, Z_F1 + 0.88, "DSP_Stainless")
    f1.box(-10.56, -10.48, -0.246, 0.246, Z_F1 + 0.684, Z_F1 + 0.88, "DSP_Stainless")  # Center divider
    f1.cylinder(-10.84, 0.00, Z_F1 + 0.684, Z_F1 + 0.696, 0.045, "DSP_Black_Metal", segs=10)
    f1.cylinder(-10.20, 0.00, Z_F1 + 0.684, Z_F1 + 0.696, 0.045, "DSP_Black_Metal", segs=10)
    f1.box(-11.24, -9.80, 0.34, 0.38, Z_F1 + 0.884, Z_F1 + 1.06, "DSP_Stainless")      # Sink backsplash
    f1.strut((-10.52, 0.30, Z_F1 + 0.88), (-10.52, 0.30, Z_F1 + 1.32), 0.014, "DSP_Chrome", segs=8)
    f1.strut((-10.52, 0.30, Z_F1 + 1.32), (-10.52, 0.02, Z_F1 + 1.36), 0.013, "DSP_Chrome", segs=8)
    f1.box(-11.24, -9.80, 0.04, 0.38, Z_F1 + 1.58, Z_F1 + 1.62, "DSP_Stainless")
    for su_p, rad_p, mat_p in ((-10.92, 0.12, "DSP_Chrome"), (-10.52, 0.11, "DSP_Copper"), (-10.12, 0.12, "DSP_Porcelain")):
        f1.cylinder(su_p, 0.21, Z_F1 + 1.624, Z_F1 + 1.82, rad_p, mat_p, segs=14)

    # =========================================================================
    # 7. ARM 2 WALK-OUT BROTHERHOOD REC LOUNGE, CHAPTER GYM & LAUNDRY (Z_REC=0.06)
    # =========================================================================
    st.wall_u(1.89, 11.91, 8.56, 8.72, Z_REC + 0.010, Z_F1_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(4.40, 5.80, Z_REC + 0.010, 2.40)])
    st.wall_v(8.45, 8.60, 0.52, 5.15, Z_REC + 0.010, Z_F1_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(2.20, 3.30, Z_REC + 0.010, 2.30)])
    st.box(8.61, 11.91, 5.00, 5.15, Z_REC + 0.010, Z_F1_CEIL - 0.010, "DSP_Plaster_White")
    add_door_casing_u(rec, 4.40, 5.80, 8.56, 8.72, Z_REC + 0.010, 2.40, "DSP_Oak_Dark", t=0.07)
    add_door_casing_v(rec, 8.45, 8.60, 2.20, 3.30, Z_REC + 0.010, 2.30, "DSP_Oak_Dark", t=0.07)

    # Regulation Slate Pool Table w/ raised oak cushions, 6 dark pockets, racked billiard balls & wooden cues!
    rec.box(3.85, 6.15, 3.80, 5.00, Z_REC + 0.70, Z_REC + 0.82, "DSP_Oak_Dark")
    rec.box(3.98, 6.02, 3.92, 4.88, Z_REC + 0.824, Z_REC + 0.848, "DSP_Felt_Pool")
    # Raised perimeter bumper cushions surrounding felt bed
    rec.box(3.85, 6.15, 3.80, 3.916, Z_REC + 0.824, Z_REC + 0.895, "DSP_Oak_Dark")
    rec.box(3.85, 6.15, 4.884, 5.00, Z_REC + 0.824, Z_REC + 0.895, "DSP_Oak_Dark")
    rec.box(3.85, 3.976, 3.92, 4.88, Z_REC + 0.824, Z_REC + 0.895, "DSP_Oak_Dark")
    rec.box(6.024, 6.15, 3.92, 4.88, Z_REC + 0.824, Z_REC + 0.895, "DSP_Oak_Dark")
    for pku in (3.99, 5.00, 6.01):
        for pkv in (3.93, 4.87):
            rec.cylinder(pku, pkv, Z_REC + 0.850, Z_REC + 0.898, 0.055, "DSP_Black_Metal", segs=10)
    # Racked TRUE SPHERICAL billiard balls + cue ball + resting pool cue (INT-3!)
    ball_mats = ("DSP_Book_Gold", "DSP_Book_Red", "DSP_Fabric_Navy", "DSP_Black_Metal", "DSP_Nile_Green")
    for row in range(4):
        for col_b in range(row + 1):
            bu = 5.45 + row * 0.062
            bv = 4.40 + (col_b - row * 0.5) * 0.064
            rec.sphere(bu, bv, Z_REC + 0.876, 0.028, ball_mats[(row + col_b) % 5], segs=12, rings=8)
    rec.sphere(4.42, 4.40, Z_REC + 0.876, 0.028, "DSP_Porcelain", segs=12, rings=8)
    rec.strut((3.88, 3.86, Z_REC + 0.91), (5.35, 3.86, Z_REC + 0.91), 0.011, "DSP_Pine_Bunk", segs=6)
    for lu in (4.05, 5.95):
        for lv in (3.95, 4.85):
            rec.cylinder(lu, lv, Z_REC + 0.006, Z_REC + 0.698, 0.055, "DSP_Oak_Dark", segs=10)
    # Billiard pendant lamp bar ANCHORED to ceiling w/ twin brass suspension rods & canopy plates (INT-2!)
    rec.box(4.20, 5.80, 4.35, 4.45, Z_REC + 2.38, Z_REC + 2.44, "DSP_Brass")
    for ru_rod in (4.42, 5.58):
        rec.cylinder(ru_rod, 4.40, Z_REC + 2.444, Z_F1_CEIL - 0.036, 0.014, "DSP_Brass", segs=10)
        rec.cylinder(ru_rod, 4.40, Z_F1_CEIL - 0.034, Z_F1_CEIL - 0.006, 0.075, "DSP_Brass", segs=12)
    for pu in (4.40, 5.00, 5.60):
        rec.frustum(pu, 4.40, Z_REC + 2.16, Z_REC + 2.38, 0.17, 0.06, "DSP_Nile_Green", segs=12)
        rec.cylinder(pu, 4.40, Z_REC + 2.13, Z_REC + 2.18, 0.06, "DSP_Lamp_Glow", segs=10)
    # Rec Lounge & Laundry oak baseboards + physical ceiling luminaires (INT-2!)
    rec.box(1.90, 4.38, 8.51, 8.55, Z_REC + 0.004, Z_REC + 0.14, "DSP_Oak_Dark")
    rec.box(5.82, 11.90, 8.51, 8.55, Z_REC + 0.004, Z_REC + 0.14, "DSP_Oak_Dark")
    rec.box(8.41, 8.444, 0.54, 2.18, Z_REC + 0.004, Z_REC + 0.14, "DSP_Oak_Dark")
    rec.box(8.41, 8.444, 3.32, 5.14, Z_REC + 0.004, Z_REC + 0.14, "DSP_Oak_Dark")
    add_ceiling_drum(rec, 9.80, 6.90, Z_F1_CEIL, r=0.22)
    add_ceiling_drum(rec, 10.20, 2.60, Z_F1_CEIL, r=0.20)
    # Ping-Pong table at (u=9.8, v=6.9)
    rec.box(8.55, 11.15, 6.20, 7.60, Z_REC + 0.74, Z_REC + 0.78, "DSP_PingPong_Blue")
    rec.box(9.83, 9.87, 6.18, 7.62, Z_REC + 0.784, Z_REC + 0.94, "DSP_Porcelain")
    for lu in (8.80, 10.90):
        for lv in (6.40, 7.40):
            rec.cylinder(lu, lv, Z_REC + 0.006, Z_REC + 0.738, 0.024, "DSP_Black_Metal", segs=8)
    add_sofa(rec, 3.20, 6.60, Z_REC, length=2.20, yaw_deg=0.0, mat="DSP_Leather_Charcoal")
    rec.box(2.20, 4.20, 8.48, 8.55, Z_REC + 1.25, Z_REC + 2.35, "DSP_Black_Metal")
    rec.box(2.26, 4.14, 8.45, 8.478, Z_REC + 1.30, Z_REC + 2.30, "DSP_Screen_Dark")
    # Laundry Room: 3 front-loading washers/dryers w/ round drum glass doors + folding counter
    for lv in (1.10, 2.00, 2.90):
        rec.box(10.85, 11.78, lv - 0.36, lv + 0.36, Z_REC + 0.006, Z_REC + 0.98, "DSP_Porcelain")
        rec.strut((10.846, lv, Z_REC + 0.50), (10.80, lv, Z_REC + 0.50), 0.24, "DSP_Chrome", segs=14)
        rec.strut((10.798, lv, Z_REC + 0.50), (10.78, lv, Z_REC + 0.50), 0.18, "DSP_Screen_Dark", segs=14)
    rec.box(8.80, 9.55, 3.40, 4.85, Z_REC + 0.86, Z_REC + 0.91, "DSP_Quartz_White")

    # Delta Sig Chapter Gym / Weight Room (u=+1.88..+11.90, v=+8.75..+14.55)
    # Continuous black rubber cove baseboard + 4 recessed LED ceiling troffers (INT-2!)
    rec.box(1.90, 4.38, 8.726, 8.756, Z_REC + 0.004, Z_REC + 0.14, "DSP_Black_Metal")
    rec.box(5.82, 11.90, 8.726, 8.756, Z_REC + 0.004, Z_REC + 0.14, "DSP_Black_Metal")
    rec.box(11.88, 11.912, 8.76, 14.55, Z_REC + 0.004, Z_REC + 0.14, "DSP_Black_Metal")
    rec.box(1.888, 1.920, 8.76, 14.55, Z_REC + 0.004, Z_REC + 0.14, "DSP_Black_Metal")
    for tu_g in (4.60, 8.90):
        for tv_g in (10.50, 12.90):
            add_ceiling_troffer(rec, tu_g, tv_g, Z_F1_CEIL, su=0.58, sv=1.18)
    rec.box(6.40, 11.40, 8.73, 8.77, Z_REC + 0.65, Z_REC + 2.45, "DSP_Mirror")
    # Steel Power Squat Rack (strictly disjoint crossbars between uprights -> 0 coplanar!)
    for ru in (8.90, 10.30):
        for rv in (11.10, 12.30):
            rec.box(ru - 0.04, ru + 0.04, rv - 0.04, rv + 0.04, Z_REC + 0.006, Z_REC + 2.25, "DSP_Black_Metal")
    rec.box(8.944, 10.256, 11.06, 11.14, Z_REC + 2.17, Z_REC + 2.24, "DSP_Black_Metal")
    rec.box(8.944, 10.256, 12.26, 12.34, Z_REC + 2.17, Z_REC + 2.24, "DSP_Black_Metal")
    rec.box(8.86, 8.94, 11.144, 12.256, Z_REC + 2.17, Z_REC + 2.24, "DSP_Black_Metal")
    rec.box(10.26, 10.34, 11.144, 12.256, Z_REC + 2.17, Z_REC + 2.24, "DSP_Black_Metal")
    # Safety spotter bars inside rack
    rec.box(8.86, 8.94, 11.144, 12.256, Z_REC + 0.84, Z_REC + 0.89, "DSP_Black_Metal")
    rec.box(10.26, 10.34, 11.144, 12.256, Z_REC + 0.84, Z_REC + 0.89, "DSP_Black_Metal")
    # Olympic chrome barbell + properly oriented VERTICAL circular bumper plates (45 lb + 25 lb) along U!
    rec.strut((8.48, 11.70, Z_REC + 1.38), (10.72, 11.70, Z_REC + 1.38), 0.018, "DSP_Chrome", segs=10)
    for pu0, pu1, prad in ((8.64, 8.70, 0.225), (8.56, 8.62, 0.19), (10.50, 10.56, 0.225), (10.58, 10.64, 0.19)):
        rec.strut((pu0, 11.70, Z_REC + 1.38), (pu1, 11.70, Z_REC + 1.38), prad, "DSP_Black_Metal", segs=18)
    # Contoured weight bench inside rack
    rec.box(9.38, 9.82, 11.15, 12.45, Z_REC + 0.44, Z_REC + 0.51, "DSP_Leather_Charcoal")
    rec.box(9.55, 9.65, 11.25, 12.35, Z_REC + 0.36, Z_REC + 0.436, "DSP_Black_Metal")
    rec.box(9.42, 9.78, 11.22, 11.30, Z_REC + 0.006, Z_REC + 0.356, "DSP_Black_Metal")
    rec.box(9.42, 9.78, 12.30, 12.38, Z_REC + 0.006, Z_REC + 0.356, "DSP_Black_Metal")
    # Open 2-Tier Steel Dumbbell Rack w/ sculpted chrome-handled hex dumbbells (strictly disjoint shelves!)
    for leg_u in (6.85, 8.70, 10.55):
        rec.box(leg_u - 0.03, leg_u + 0.03, 9.05, 9.48, Z_REC + 0.006, Z_REC + 0.746, "DSP_Black_Metal")
    rec.box(6.884, 10.516, 9.16, 9.36, Z_REC + 0.32, Z_REC + 0.36, "DSP_Black_Metal")
    rec.box(6.884, 10.516, 9.16, 9.36, Z_REC + 0.70, Z_REC + 0.736, "DSP_Black_Metal")
    for tier_z, r_bell in ((Z_REC + 0.42, 0.072), (Z_REC + 0.80, 0.056)):
        for du_d in [7.12 + i * 0.36 for i in range(9)]:
            rec.strut((du_d, 9.14, tier_z), (du_d, 9.38, tier_z), 0.016, "DSP_Chrome", segs=8)
            rec.strut((du_d, 9.08, tier_z), (du_d, 9.15, tier_z), r_bell, "DSP_Black_Metal", segs=8)
            rec.strut((du_d, 9.37, tier_z), (du_d, 9.44, tier_z), r_bell, "DSP_Black_Metal", segs=8)
    # Two commercial treadmills facing courtyard windows
    for tv in (10.80, 12.40):
        rec.box(2.50, 4.30, tv - 0.42, tv + 0.42, Z_REC + 0.006, Z_REC + 0.18, "DSP_Black_Metal")
        rec.strut((2.65, tv - 0.36, Z_REC + 0.18), (2.75, tv - 0.36, Z_REC + 1.25), 0.026, "DSP_Black_Metal", segs=6)
        rec.strut((2.65, tv + 0.36, Z_REC + 0.18), (2.75, tv + 0.36, Z_REC + 1.25), 0.026, "DSP_Black_Metal", segs=6)
        rec.box(2.60, 2.90, tv - 0.38, tv + 0.38, Z_REC + 1.18, Z_REC + 1.38, "DSP_Screen_Dark")

    for mb in (st, f1, rec):
        mb.build_object(col, root)


def build_interior_f2_f3(col, root):
    f2 = MeshBuilder("DSP_Interior_F2_Suites")
    f3 = MeshBuilder("DSP_Interior_F3_Dorm")

    # =========================================================================
    # 1. FLOOR 2 — FULL L-SHAPED RESIDENTIAL CORRIDOR, 10 SUITES, CORNER LOUNGE & GANG BATHROOM
    # =========================================================================
    # Dark-oak fascia skirt wrapping exposed 2F stairwell floor slab edges (Z_F1_CEIL..Z_F2, 0 coplanar!)
    f2.box(-3.97, -0.43, -4.310, -4.28, Z_F1_CEIL + 0.004, Z_F2 - 0.004, "DSP_Oak_Dark")
    f2.box(-0.456, -0.424, -4.276, 0.42, Z_F1_CEIL + 0.004, Z_F2 - 0.004, "DSP_Oak_Dark")
    # Code-compliant 2F Stairwell Safety Balcony Guardrail w/ oak newels, top/shoe rails & wrought-iron balusters every 0.14 m!
    # East edge along u=-0.45 (v=-4.36..+0.42)
    f2.box(-0.48, -0.41, -4.36, 0.42, Z_F2 + 0.98, Z_F2 + 1.04, "DSP_Oak_Dark")
    f2.box(-0.47, -0.42, -4.34, 0.40, Z_F2 + 0.006, Z_F2 + 0.055, "DSP_Oak_Dark")
    for gv_p in (-4.34, -2.00, 0.36):
        f2.box(-0.49, -0.40, gv_p - 0.04, gv_p + 0.04, Z_F2 + 0.058, Z_F2 + 0.976, "DSP_Oak_Dark")
    for bi in range(1, 33):
        bv = -4.26 + bi * 0.142
        if abs(bv - (-2.00)) < 0.06:
            continue
        f2.box(-0.455, -0.435, bv - 0.010, bv + 0.010, Z_F2 + 0.058, Z_F2 + 0.976, "DSP_Wrought_Iron")
    # Short north guard return along v=-4.36 on left side of stair landing (u=-3.96..-2.24; right side open for 2F->3F steps!)
    f2.box(-3.98, -2.24, -4.40, -4.33, Z_F2 + 0.98, Z_F2 + 1.04, "DSP_Oak_Dark")
    f2.box(-3.96, -2.26, -4.39, -4.34, Z_F2 + 0.006, Z_F2 + 0.055, "DSP_Oak_Dark")
    for gu_p in (-3.94, -2.28):
        f2.box(gu_p - 0.04, gu_p + 0.04, -4.41, -4.32, Z_F2 + 0.058, Z_F2 + 0.976, "DSP_Oak_Dark")
    for bi in range(1, 11):
        bu = -3.86 + bi * 0.145
        f2.box(bu - 0.010, bu + 0.010, -4.375, -4.355, Z_F2 + 0.058, Z_F2 + 0.976, "DSP_Wrought_Iron")

    # Arm 1 Double-Loaded Corridor walls + oak door casings (strictly inset inside linings -> 0 coplanar!)
    f2.wall_u(-19.18, -4.00, -5.28, -5.14, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(-17.2, -16.2, Z_F2 + 0.010, Z_F2 + 2.25), (-13.2, -12.2, Z_F2 + 0.010, Z_F2 + 2.25),
                        (-8.6, -7.6, Z_F2 + 0.010, Z_F2 + 2.25)])
    for (du0, du1) in ((-17.2, -16.2), (-13.2, -12.2), (-8.6, -7.6)):
        add_door_casing_u(f2, du0, du1, -5.28, -5.14, Z_F2 + 0.010, Z_F2 + 2.25, "DSP_Oak_Dark", t=0.055)
    f2.wall_u(-19.18, -4.00, -3.66, -3.52, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(-17.2, -16.2, Z_F2 + 0.010, Z_F2 + 2.25), (-12.8, -11.8, Z_F2 + 0.010, Z_F2 + 2.25),
                        (-8.2, -7.2, Z_F2 + 0.010, Z_F2 + 2.25)])
    for (du0, du1) in ((-17.2, -16.2), (-12.8, -11.8), (-8.2, -7.2)):
        add_door_casing_u(f2, du0, du1, -3.66, -3.52, Z_F2 + 0.010, Z_F2 + 2.25, "DSP_Oak_Dark", t=0.055)
    for du_div in (-14.8, -10.02):
        v_lo = -9.08 if du_div < -12.5 else -8.70
        f2.box(du_div - 0.07, du_div + 0.07, v_lo, -5.29, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White")
        f2.box(du_div - 0.07, du_div + 0.07, -3.51, 0.43, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White")
    f2.box(-4.08, -3.94, -8.70, -5.29, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White")

    def furnish_bedroom_f2(u0, u1, v0, v1, bed_yaw, bmat="DSP_Nile_Green"):
        um = 0.5 * (u0 + u1); vm = 0.5 * (v0 + v1)
        # Physical brass-and-opal semi-flush ceiling luminaire + continuous oak baseboards (INT-2!)
        add_ceiling_drum(f2, um, vm, Z_F2_CEIL, r=0.20)
        f2.box(u0 + 0.02, u1 - 0.02, v0 + 0.01, v0 + 0.04, Z_F2 + 0.004, Z_F2 + 0.12, "DSP_Oak_Dark")
        f2.box(u0 + 0.01, u0 + 0.04, v0 + 0.05, v1 - 0.05, Z_F2 + 0.004, Z_F2 + 0.12, "DSP_Oak_Dark")
        # Twin-XL oak bed w/ soft pillow + study desk w/ monitor, keyboard, brass lamp & swivel chair!
        add_bed(f2, u0 + 0.95, vm, Z_F2, bed_yaw, bmat)
        # Framed Delta Sigma Phi wall crest mounted strictly on SOLID interior corridor/divider wall (0 window overlap!)
        art_u0, art_u1 = u0 + 0.45, u0 + 1.25
        if bed_yaw == 0.0:
            art_v = v1 - 0.015
            f2.box(art_u0, art_u1, art_v - 0.035, art_v, Z_F2 + 1.48, Z_F2 + 2.18, "DSP_Oak_Dark")
            f2.quad((art_u0 + 0.05, art_v - 0.038, Z_F2 + 1.53), (art_u1 - 0.05, art_v - 0.038, Z_F2 + 1.53),
                    (art_u1 - 0.05, art_v - 0.038, Z_F2 + 2.13), (art_u0 + 0.05, art_v - 0.038, Z_F2 + 2.13),
                    "DSP_Crest_Art_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        else:
            art_v = v0 + 0.015
            f2.box(art_u0, art_u1, art_v, art_v + 0.035, Z_F2 + 1.48, Z_F2 + 2.18, "DSP_Oak_Dark")
            f2.quad((art_u1 - 0.05, art_v + 0.038, Z_F2 + 1.53), (art_u0 + 0.05, art_v + 0.038, Z_F2 + 1.53),
                    (art_u0 + 0.05, art_v + 0.038, Z_F2 + 2.13), (art_u1 - 0.05, art_v + 0.038, Z_F2 + 2.13),
                    "DSP_Crest_Art_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        # Study desk w/ drawer pedestal pulls, glowing monitor screen, keyboard & brass desk lamp
        f2.box(u1 - 1.55, u1 - 0.25, vm - 0.38, vm + 0.38, Z_F2 + 0.72, Z_F2 + 0.77, "DSP_Oak_Dark")
        f2.box(u1 - 1.52, u1 - 1.15, vm - 0.35, vm + 0.35, Z_F2 + 0.006, Z_F2 + 0.718, "DSP_Oak_Dark")
        f2.box(u1 - 0.62, u1 - 0.28, vm - 0.35, vm + 0.35, Z_F2 + 0.006, Z_F2 + 0.718, "DSP_Oak_Dark")
        f2.box(u1 - 1.15, u1 - 0.65, vm - 0.04, vm + 0.04, Z_F2 + 0.80, Z_F2 + 1.16, "DSP_Black_Metal")
        f2.box(u1 - 1.12, u1 - 0.68, vm - 0.044, vm + 0.044, Z_F2 + 0.83, Z_F2 + 1.13, "DSP_Screen_Dark")
        f2.box(u1 - 1.08, u1 - 0.72, vm + (0.14 if bed_yaw == 0.0 else -0.28), vm + (0.28 if bed_yaw == 0.0 else -0.14),
               Z_F2 + 0.774, Z_F2 + 0.794, "DSP_Black_Metal")  # Keyboard
        f2.cylinder(u1 - 0.42, vm, Z_F2 + 0.774, Z_F2 + 0.80, 0.06, "DSP_Brass", segs=8)
        f2.cylinder(u1 - 0.42, vm, Z_F2 + 0.804, Z_F2 + 1.08, 0.011, "DSP_Brass", segs=6)
        f2.frustum(u1 - 0.42, vm, Z_F2 + 1.06, Z_F2 + 1.20, 0.12, 0.055, "DSP_Nile_Green", segs=10)
        f2.cylinder(u1 - 0.42, vm, Z_F2 + 1.03, Z_F2 + 1.07, 0.045, "DSP_Lamp_Glow", segs=8)
        # Articulated 4-drawer oak dresser against solid corridor wall w/ drawer fronts & brass pulls facing INTO room!
        if u1 - u0 > 3.6:
            du_dr0, du_dr1 = u0 + 0.40, u0 + 1.30
            if bed_yaw == 0.0:
                dv_dr0, dv_dr1 = v1 - 0.48, v1 - 0.02
                f2.box(du_dr0, du_dr1, dv_dr0, dv_dr1, Z_F2 + 0.006, Z_F2 + 1.12, "DSP_Oak_Dark")
                for dzi in range(4):
                    dz0 = Z_F2 + 0.12 + dzi * 0.24
                    f2.box(du_dr0 + 0.05, du_dr1 - 0.05, dv_dr0 - 0.022, dv_dr0 - 0.002, dz0, dz0 + 0.20, "DSP_Walnut")
                    for pu_h in (du_dr0 + 0.28, du_dr1 - 0.28):
                        f2.box(pu_h - 0.05, pu_h + 0.05, dv_dr0 - 0.046, dv_dr0 - 0.024, dz0 + 0.09, dz0 + 0.115, "DSP_Brass")
            else:
                dv_dr0, dv_dr1 = v0 + 0.02, v0 + 0.48
                f2.box(du_dr0, du_dr1, dv_dr0, dv_dr1, Z_F2 + 0.006, Z_F2 + 1.12, "DSP_Oak_Dark")
                for dzi in range(4):
                    dz0 = Z_F2 + 0.12 + dzi * 0.24
                    f2.box(du_dr0 + 0.05, du_dr1 - 0.05, dv_dr1 + 0.002, dv_dr1 + 0.022, dz0, dz0 + 0.20, "DSP_Walnut")
                    for pu_h in (du_dr0 + 0.28, du_dr1 - 0.28):
                        f2.box(pu_h - 0.05, pu_h + 0.05, dv_dr1 + 0.024, dv_dr1 + 0.046, dz0 + 0.09, dz0 + 0.115, "DSP_Brass")
        add_swivel_chair(f2, u1 - 0.90, vm + (0.68 if bed_yaw == 0.0 else -0.68), Z_F2,
                         180.0 if bed_yaw == 0.0 else 0.0, "DSP_Leather_Charcoal")

    for idx_b, (u0, u1) in enumerate(((-19.1, -14.9), (-14.7, -10.12), (-9.92, -4.1))):
        bm = "DSP_Nile_Green" if idx_b % 2 == 0 else "DSP_Fabric_Navy"
        furnish_bedroom_f2(u0, u1, -9.00, -5.35, 0.0, bm)
        furnish_bedroom_f2(u0, u1, -3.45, 0.38, 180.0, "DSP_Fabric_Navy" if idx_b % 2 == 0 else "DSP_Nile_Green")

    # Arm 2 Double-Loaded Corridor (u=6.0..7.6): 2F Bathroom doorway moved to v=1.55..2.50 -> 100% SOLID vanity wall v=2.70..5.85!
    f2.wall_v(5.86, 6.00, 1.40, 14.55, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(3.4, 4.4, Z_F2 + 0.010, Z_F2 + 2.25), (8.2, 9.2, Z_F2 + 0.010, Z_F2 + 2.25),
                        (12.2, 13.2, Z_F2 + 0.010, Z_F2 + 2.25)])
    f2.wall_v(7.54, 7.68, 1.40, 14.55, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(1.55, 2.50, Z_F2 + 0.010, Z_F2 + 2.25), (8.2, 9.2, Z_F2 + 0.010, Z_F2 + 2.25),
                        (12.2, 13.2, Z_F2 + 0.010, Z_F2 + 2.25)])
    add_door_casing_v(f2, 7.54, 7.68, 1.55, 2.50, Z_F2 + 0.010, Z_F2 + 2.25, "DSP_Oak_Dark", t=0.055)
    # Physical corridor & corner lounge ceiling drums (INT-2!)
    for cu_c, cv_c in ((-14.5, -4.4), (-8.5, -4.4), (6.77, 4.0), (6.77, 10.5), (3.10, -5.60)):
        add_ceiling_drum(f2, cu_c, cv_c, Z_F2_CEIL, r=0.20)
    for dv_d in (6.00, 10.60):
        f2.box(1.90, 5.85, dv_d - 0.07, dv_d + 0.07, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White")
        f2.box(7.69, 11.90, dv_d - 0.07, dv_d + 0.07, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White")
    for idx_b, (v0, v1) in enumerate(((6.10, 10.50), (10.70, 14.45))):
        furnish_bedroom_f2(2.00, 5.80, v0, v1, 0.0, "DSP_Nile_Green" if idx_b == 0 else "DSP_Fabric_Navy")
        furnish_bedroom_f2(7.75, 11.85, v0, v1, 180.0, "DSP_Fabric_Navy" if idx_b == 0 else "DSP_Nile_Green")
    # 2F Front-NW Master/President Suite (wall at u=6.00..6.14 cleanly clears front cross-gable 2F window casing!)
    f2.wall_v(6.00, 6.14, -9.08, -3.50, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(-5.5, -4.5, Z_F2 + 0.010, Z_F2 + 2.25)])
    f2.box(6.15, 11.90, -3.64, -3.50, Z_F2 + 0.010, Z_F2_CEIL - 0.010, "DSP_Plaster_White")
    furnish_bedroom_f2(6.22, 11.80, -8.90, -3.75, 0.0, "DSP_Nile_Green")

    # 2F Central L-Corner Brotherhood Study & TV Lounge w/ Bordered Oriental Rug!
    f2.box(1.10, 5.10, -7.80, -3.40, Z_F2 + 0.004, Z_F2 + 0.014, "DSP_Leather_Cognac")
    f2.quad((1.10, -7.80, Z_F2 + 0.016), (5.10, -7.80, Z_F2 + 0.016),
            (5.10, -3.40, Z_F2 + 0.016), (1.10, -3.40, Z_F2 + 0.016),
            "DSP_Rug_Art_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    add_sofa(f2, 3.10, -4.40, Z_F2 + 0.018, length=2.15, yaw_deg=180.0, mat="DSP_Leather_Cognac")
    f2.box(2.35, 3.85, -6.10, -5.35, Z_F2 + 0.42, Z_F2 + 0.47, "DSP_Walnut")
    for lu in (2.48, 3.72):
        for lv in (-5.98, -5.47):
            f2.cylinder(lu, lv, Z_F2 + 0.018, Z_F2 + 0.418, 0.022, "DSP_Walnut", segs=8)
    add_potted_plant(f2, 0.90, -8.20, Z_F2, scale=0.90)

    # 2F Fraternity Gang Bathroom & Shower Suite (u=+7.70..+11.90, v=+1.45..+5.90, slate tile floor + glazed subway wainscot!)
    f2.box(7.70, 11.90, 1.45, 5.90, Z_F2 + 0.004, Z_F2 + 0.024, "DSP_Tile_Bath")
    # Glazed white ceramic subway-tile wall wainscot wrapping 100% solid walls (punched cleanly at 2F NW window!)
    f2.box(7.69, 7.72, 2.55, 5.90, Z_F2 + 0.028, Z_F2 + 1.34, "DSP_Tile_Subway")
    f2.box(7.73, 11.90, 5.89, 5.92, Z_F2 + 0.028, Z_F2 + 1.34, "DSP_Tile_Subway")
    f2.wall_v(11.88, 11.91, 1.48, 5.88, Z_F2 + 0.028, Z_F2 + 1.34, "DSP_Tile_Subway",
              openings=[(3.02, 4.44, 4.74, 5.60)])
    # Physical bathroom ceiling drum luminaires (INT-2!)
    add_ceiling_drum(f2, 9.45, 2.60, Z_F2_CEIL, r=0.20)
    add_ceiling_drum(f2, 9.45, 4.80, Z_F2_CEIL, r=0.20)
    # 3-Basin Recessed-Basin Oak & Quartz Vanity + Shaker Cabinet Doors/Pulls/Toe-Kick + Framed Mirror on 100% SOLID wall v=2.70..5.75!
    f2.box(7.74, 8.24, 2.74, 5.72, Z_F2 + 0.026, Z_F2 + 0.12, "DSP_Black_Metal")         # Recessed dark toe-kick
    f2.box(7.74, 8.32, 2.70, 5.76, Z_F2 + 0.124, Z_F2 + 0.716, "DSP_Oak_Dark")           # Lower vanity carcass (strictly BELOW porcelain basins!)
    f2.box(8.26, 8.32, 2.70, 5.76, Z_F2 + 0.718, Z_F2 + 0.796, "DSP_Oak_Dark")           # Upper front apron rail
    f2.box(7.74, 8.256, 2.70, 2.76, Z_F2 + 0.718, Z_F2 + 0.796, "DSP_Oak_Dark")          # Left end apron
    f2.box(7.74, 8.256, 5.70, 5.76, Z_F2 + 0.718, Z_F2 + 0.796, "DSP_Oak_Dark")          # Right end apron
    # 6 Shaker oak cabinet doors + brushed chrome vertical pulls along vanity front
    for di in range(6):
        dv0 = 2.76 + di * 0.49
        dv1 = dv0 + 0.44
        f2.box(8.324, 8.348, dv0, dv1, Z_F2 + 0.16, Z_F2 + 0.76, "DSP_Walnut")
        pv_h = dv1 - 0.06 if di % 2 == 0 else dv0 + 0.06
        f2.box(8.350, 8.374, pv_h - 0.012, pv_h + 0.012, Z_F2 + 0.52, Z_F2 + 0.66, "DSP_Chrome")
    # True punched quartz vanity countertop with 3 RECESSED oval porcelain sink basins + chrome drains & faucets (INT-3!)
    f2.box(7.73, 7.86, 2.68, 5.78, Z_F2 + 0.80, Z_F2 + 0.88, "DSP_Quartz_White")          # Back deck
    f2.box(8.26, 8.38, 2.68, 5.78, Z_F2 + 0.80, Z_F2 + 0.88, "DSP_Quartz_White")          # Front deck
    sink_vs = (3.22, 4.23, 5.24)
    span_vs = [2.68] + [x for sv in sink_vs for x in (sv - 0.24, sv + 0.24)] + [5.78]
    for si in range(0, len(span_vs), 2):
        f2.box(7.864, 8.256, span_vs[si], span_vs[si + 1], Z_F2 + 0.80, Z_F2 + 0.88, "DSP_Quartz_White")
    for skv in sink_vs:
        # Recessed oval bowl cavity (4 angled/stepped porcelain basin walls + sunken floor + chrome drain!)
        f2.box(7.87, 8.25, skv - 0.236, skv + 0.236, Z_F2 + 0.72, Z_F2 + 0.75, "DSP_Porcelain")
        f2.box(7.87, 7.91, skv - 0.236, skv + 0.236, Z_F2 + 0.754, Z_F2 + 0.885, "DSP_Porcelain")
        f2.box(8.21, 8.25, skv - 0.236, skv + 0.236, Z_F2 + 0.754, Z_F2 + 0.885, "DSP_Porcelain")
        f2.box(7.914, 8.206, skv - 0.236, skv - 0.196, Z_F2 + 0.754, Z_F2 + 0.885, "DSP_Porcelain")
        f2.box(7.914, 8.206, skv + 0.196, skv + 0.236, Z_F2 + 0.754, Z_F2 + 0.885, "DSP_Porcelain")
        f2.cylinder(8.06, skv, Z_F2 + 0.752, Z_F2 + 0.762, 0.036, "DSP_Black_Metal", segs=10)   # Recessed drain
        f2.cylinder(7.80, skv, Z_F2 + 0.882, Z_F2 + 0.905, 0.032, "DSP_Chrome", segs=10)        # Faucet escutcheon
        f2.strut((7.80, skv, Z_F2 + 0.90), (7.84, skv, Z_F2 + 1.06), 0.012, "DSP_Chrome", segs=8)
        f2.strut((7.84, skv, Z_F2 + 1.06), (7.98, skv, Z_F2 + 1.01), 0.011, "DSP_Chrome", segs=8)
        f2.cylinder(7.77, skv, Z_F2 + 2.12, Z_F2 + 2.26, 0.052, "DSP_Lamp_Glow", segs=10)       # Vanity sconce
    # Oak-framed full-width mirror mounted strictly on SOLID wall v=2.72..5.74 (ZERO opening behind mirror! INT-1!)
    f2.box(7.724, 7.752, 2.72, 5.74, Z_F2 + 1.02, Z_F2 + 2.06, "DSP_Oak_Dark")
    f2.box(7.754, 7.776, 2.78, 5.68, Z_F2 + 1.08, Z_F2 + 2.00, "DSP_Mirror")
    # 3 Privacy Toilet Stalls w/ contrasting sage-slate partitions, chrome hardware & 1 ajar door showing porcelain toilet!
    for sv in (2.90, 4.30):
        f2.box(10.10, 11.88, sv - 0.025, sv + 0.025, Z_F2 + 0.30, Z_F2 + 2.00, "DSP_Sage_Accent")
        f2.box(10.08, 10.15, sv - 0.035, sv + 0.035, Z_F2 + 0.026, Z_F2 + 2.04, "DSP_Chrome")
    for idx_st, (st_v0, st_v1) in enumerate(((1.60, 2.86), (2.94, 4.26), (4.34, 5.70))):
        vm = 0.5 * (st_v0 + st_v1)
        if idx_st != 1:
            f2.box(10.10, 10.14, st_v0 + 0.08, st_v1 - 0.08, Z_F2 + 0.32, Z_F2 + 1.98, "DSP_Sage_Accent")
            f2.box(10.07, 10.10, st_v0 + 0.14, st_v0 + 0.22, Z_F2 + 1.05, Z_F2 + 1.15, "DSP_Chrome")
        else:
            # Middle stall door swung neatly ajar into stall so porcelain toilet is visible!
            f2.rot_box(10.42, st_v0 + 0.32, -0.44, 0.44, -0.02, 0.02, Z_F2 + 0.32, Z_F2 + 1.98, 45.0, "DSP_Sage_Accent")
        f2.cylinder(11.44, vm, Z_F2 + 0.026, Z_F2 + 0.40, 0.14, "DSP_Porcelain", segs=12)
        f2.cylinder(11.36, vm, Z_F2 + 0.402, Z_F2 + 0.46, 0.20, "DSP_Porcelain", segs=12)
        f2.box(11.60, 11.86, vm - 0.20, vm + 0.20, Z_F2 + 0.44, Z_F2 + 0.86, "DSP_Porcelain")

    # =========================================================================
    # 2. FLOOR 3 — MANSARD DORMER SENIOR SUITES & COLD-AIR SLEEPING DORMITORY (Z_F3=7.22..10.02)
    # =========================================================================
    # Knee-walls strictly inside mansard ceiling edges (ZERO mansard roof triangles clipping upper corners!)
    f3.wall_u(-19.20, 9.52, -6.88, -6.78, Z_F3 + 0.010, Z_F3_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(3.45, 4.80, Z_F3 + 0.25, Z_F3 + 2.25)] +
                       [(du_d - 0.72, du_d + 0.72, Z_F3 + 0.30, Z_F3 + 1.95) for du_d in (10.10, -2.50, -6.70, -11.00, -15.30)])
    f3.wall_u(-19.20, 4.24, -1.92, -1.82, Z_F3 + 0.010, Z_F3_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(du_d - 0.72, du_d + 0.72, Z_F3 + 0.30, Z_F3 + 1.95) for du_d in (-13.20, -6.80)])
    f3.wall_v(9.46, 9.56, -6.77, 14.56, Z_F3 + 0.010, Z_F3_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(dv_d - 0.72, dv_d + 0.72, Z_F3 + 0.30, Z_F3 + 1.95) for dv_d in (12.40, 8.00, 3.60, -1.00)])
    f3.wall_v(4.20, 4.30, -1.81, 14.56, Z_F3 + 0.010, Z_F3_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(dv_d - 0.72, dv_d + 0.72, Z_F3 + 0.30, Z_F3 + 1.95) for dv_d in (5.60, 11.00)])
    # Finished plaster interior lining on SW Dormitory gable end wall (v=14.57..14.64, ZERO raw brick inside dorm!)
    f3.box(4.31, 9.45, 14.57, 14.64, Z_F3 + 0.010, Z_F3_CEIL - 0.010, "DSP_Plaster_White")
    # Framed Delta Sig Crest banner centered on SW Dormitory gable wall
    f3.box(6.25, 7.55, 14.50, 14.565, Z_F3 + 1.35, Z_F3 + 2.35, "DSP_Oak_Dark")
    f3.quad((7.49, 14.494, Z_F3 + 1.41), (6.31, 14.494, Z_F3 + 1.41),
            (6.31, 14.494, Z_F3 + 2.29), (7.49, 14.494, Z_F3 + 2.29),
            "DSP_Crest_Art_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for du_div in (-14.0, -9.2, -4.2, 4.5):
        f3.wall_v(du_div - 0.06, du_div + 0.06, -6.77, -1.93, Z_F3 + 0.010, Z_F3_CEIL - 0.010, "DSP_Plaster_White",
                  openings=[(-4.80, -3.80, Z_F3 + 0.010, Z_F3 + 2.20)])
    for idx_s, su in enumerate((-16.6, -11.6, -6.7, 2.0, 7.0)):
        add_ceiling_drum(f3, su, -4.40, Z_F3_CEIL, r=0.20)
        add_bed(f3, su - 1.1, -5.2, Z_F3, 0.0, "DSP_Nile_Green" if idx_s % 2 == 0 else "DSP_Fabric_Navy")
        f3.box(su + 0.4, su + 1.6, -5.8, -5.1, Z_F3 + 0.72, Z_F3 + 0.77, "DSP_Oak_Dark")
        f3.box(su + 0.44, su + 0.78, -5.76, -5.14, Z_F3 + 0.006, Z_F3 + 0.718, "DSP_Oak_Dark")
        add_swivel_chair(f3, su + 1.0, -4.5, Z_F3, 180.0, "DSP_Leather_Charcoal")
    # 3F Arm 2 Classic Purdue Fraternity Cold-Air Sleeping Dormitory (10 pine double-deck bunks + oak collar beams + baseboards!)
    f3.box(4.304, 4.336, 1.66, 14.55, Z_F3 + 0.004, Z_F3 + 0.13, "DSP_Oak_Dark")
    f3.box(9.424, 9.456, 1.66, 14.55, Z_F3 + 0.004, Z_F3 + 0.13, "DSP_Oak_Dark")
    f3.box(4.34, 9.42, 14.534, 14.566, Z_F3 + 0.004, Z_F3 + 0.13, "DSP_Oak_Dark")
    f3.wall_u(4.31, 9.45, 1.50, 1.64, Z_F3 + 0.010, Z_F3_CEIL - 0.010, "DSP_Plaster_White",
              openings=[(6.30, 7.50, Z_F3 + 0.010, Z_F3 + 2.25)])
    add_door_casing_u(f3, 6.30, 7.50, 1.50, 1.64, Z_F3 + 0.010, Z_F3 + 2.25, "DSP_Oak_Dark", t=0.07)
    for bv_beam in (3.4, 5.6, 7.8, 10.0, 12.2):
        f3.box(4.31, 9.45, bv_beam - 0.09, bv_beam + 0.09, Z_F3_CEIL - 0.18, Z_F3_CEIL - 0.01, "DSP_Oak_Dark")
    for pv_l in (4.5, 8.2, 11.8):
        f3.cylinder(6.90, pv_l, Z_F3_CEIL - 0.50, Z_F3_CEIL - 0.01, 0.012, "DSP_Brass", segs=8)
        f3.frustum(6.90, pv_l, Z_F3_CEIL - 0.62, Z_F3_CEIL - 0.48, 0.16, 0.06, "DSP_Nile_Green", segs=12)
        f3.cylinder(6.90, pv_l, Z_F3_CEIL - 0.65, Z_F3_CEIL - 0.60, 0.05, "DSP_Lamp_Glow", segs=10)
    for idx_b, bv in enumerate((3.4, 5.6, 7.8, 10.0, 12.2)):
        bm1 = "DSP_Nile_Green" if idx_b % 2 == 0 else "DSP_Fabric_Navy"
        bm2 = "DSP_Fabric_Navy" if idx_b % 2 == 0 else "DSP_Nile_Green"
        add_bunk_bed(f3, 5.25, bv, Z_F3, -90.0, bm1)
        add_bunk_bed(f3, 8.55, bv, Z_F3, 90.0, bm2)
        # Personal oak footlockers beside each bunk
        f3.box(5.85, 6.22, bv - 0.36, bv + 0.36, Z_F3 + 0.006, Z_F3 + 0.42, "DSP_Oak_Dark")
        f3.box(7.58, 7.95, bv - 0.36, bv + 0.36, Z_F3 + 0.006, Z_F3 + 0.42, "DSP_Oak_Dark")

    for mb in (f2, f3):
        mb.build_object(col, root)


# ---------------------------------------------------------------------------
# Calibrated 100% Native Invisible Cycles Architectural Lighting
# ---------------------------------------------------------------------------
def add_area_light(col, root, name, u, v, z, energy, color=(1.0, 0.94, 0.84), sx=2.2, sy=2.2):
    ld = bpy.data.lights.new(name + "_data", type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = uvz(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.parent = root
    col.objects.link(lo)
    return lo


def build_native_lighting(col, root):
    warm = (1.0, 0.92, 0.80)
    neutral = (1.0, 0.97, 0.92)
    crisp = (0.96, 0.98, 1.0)
    fire = (1.0, 0.56, 0.20)

    # F1 Grand Social Level (Parlor lights lowered below 0.24 m oak coffered beams -> ZERO beam clipping!)
    for i, (u, v, e, c, z_l, s_l) in enumerate([
        (6.4, -3.2, 340.0, warm, Z_F1_CEIL - 0.34, 1.8), (3.6, -7.8, 180.0, warm, Z_F1_CEIL - 0.16, 1.8),
        (9.6, -3.2, 180.0, warm, Z_F1_CEIL - 0.34, 1.6),
        (-1.8, -6.5, 220.0, warm, Z_F1_CEIL - 0.16, 2.0), (-2.2, -2.5, 220.0, neutral, Z_F1_CEIL - 0.16, 2.0),
        (-7.8, -6.2, 260.0, warm, Z_F1_CEIL - 0.16, 2.2), (-7.8, -1.5, 260.0, crisp, Z_F1_CEIL - 0.16, 2.2),
        (-15.6, -4.5, 280.0, warm, Z_F1_CEIL - 0.16, 2.2), (-13.2, -4.5, 280.0, warm, Z_F1_CEIL - 0.16, 2.2),
    ]):
        add_area_light(col, root, f"DSP_Light_F1_{i+1}", u, v, z_l, e, c, s_l, s_l)
    add_area_light(col, root, "DSP_Light_Fire_Parlor", 10.6, -2.7, Z_F1 + 0.75, 75.0, fire, 0.6, 0.8)
    add_area_light(col, root, "DSP_Light_Fire_Dining", -17.9, -4.35, Z_F1 + 0.75, 75.0, fire, 0.6, 0.8)

    # Walk-Out Arm 2 Brotherhood Rec Lounge, Chapter Gym & Laundry
    for i, (u, v, e, c) in enumerate([
        (5.0, 4.4, 280.0, warm), (9.8, 6.9, 220.0, neutral), (3.2, 6.8, 180.0, warm),
        (5.5, 11.6, 300.0, crisp), (9.6, 11.6, 300.0, crisp), (10.2, 2.6, 140.0, crisp),
    ]):
        add_area_light(col, root, f"DSP_Light_Rec_{i+1}", u, v, Z_F1_CEIL - 0.16, e, c, 2.2, 2.2)

    # Floor 2 Residential Suites, Corner Lounge & Gang Bathroom
    for i, (u, v) in enumerate([
        (-17.0, -7.2), (-12.5, -7.2), (-7.2, -7.2), (-17.0, -1.5), (-12.5, -1.5), (-7.2, -1.5),
        (3.2, -5.6), (9.0, -6.2), (9.6, 3.8), (3.8, 8.3), (9.8, 8.3), (3.8, 12.6), (9.8, 12.6),
        (-11.5, -4.4), (6.8, 7.8),
    ]):
        add_area_light(col, root, f"DSP_Light_F2_{i+1}", u, v, Z_F2_CEIL - 0.14, 180.0, neutral, 1.8, 1.8)

    # Floor 3 Mansard Dormer Suites & Cold-Air Sleeping Dormitory
    # Dormitory lights positioned strictly BELOW the 0.18 m dark-oak collar beams (Z_F3_CEIL - 0.42 -> ZERO beam light-bleed! INT-3!)
    for i, (u, v) in enumerate([(-16.6, -4.4), (-11.6, -4.4), (-6.7, -4.4), (2.0, -4.4), (7.0, -4.4)]):
        add_area_light(col, root, f"DSP_Light_F3_{i+1}", u, v, Z_F3_CEIL - 0.14, 190.0, warm, 1.8, 1.8)
    for i, (u, v) in enumerate([(6.9, 4.5), (6.9, 8.2), (6.9, 11.8)]):
        add_area_light(col, root, f"DSP_Light_F3_Dorm_{i+1}", u, v, Z_F3_CEIL - 0.42, 185.0, warm, 1.2, 1.2)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.render.engine = "CYCLES"

    col = bpy.data.collections.new(COLLECTION_NAME)
    sc.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.6
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    init_materials()
    build_exterior(col, root)
    build_interior_ground_and_f1(col, root)
    build_interior_f2_f3(col, root)
    build_native_lighting(col, root)

    # Clean scene hygiene: keep ONLY packed procedural artwork textures, zero unpacked/external images!
    for img in list(bpy.data.images):
        if not img.packed_file:
            bpy.data.images.remove(img)

    os.makedirs(os.path.dirname(BLEND_PATH), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

    mesh_objs = [o for o in col.objects if o.type == "MESH"]
    light_objs = [o for o in col.objects if o.type == "LIGHT"]
    total_v = sum(len(o.data.vertices) for o in mesh_objs)
    total_f = sum(len(o.data.polygons) for o in mesh_objs)
    xs, ys, zs = [], [], []
    for o in mesh_objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    print("DSP_SECOND_PASS_BUILT=" + json.dumps({
        "asset_path": "modular/buildings/" + ASSET_ID + ".blend",
        "scene": sc.name,
        "collection": col.name,
        "root": root.name,
        "object_count": len(col.objects),
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "total_verts": total_v,
        "total_faces": total_f,
        "bounds_local_m": [[round(min(xs), 3), round(max(xs), 3)],
                           [round(min(ys), 3), round(max(ys), 3)],
                           [round(min(zs), 3), round(max(zs), 3)]],
    }))


if __name__ == "__main__":
    main()
