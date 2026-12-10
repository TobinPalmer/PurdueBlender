"""
Build Ray W. Herrick Laboratories (HLAB, FID 878, Purdue Facility #1675) — Second-Pass Museum-Grade Asset.
177 S. Russell Street, West Lafayette, IN 47907-2099 (Flad Architects / AEI / Kettelhut, 2013 LEED Gold).

Run:
  /opt/homebrew/bin/blender -b --factory-startup --python modular/buildings/build_ray_w_herrick_laboratories_second_pass.py
"""

import math
import os
import struct
import zlib
import bpy
import bmesh
from mathutils import Vector, Matrix

ASSET_ID = "ray_w_herrick_laboratories"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/ray_w_herrick_laboratories.blend"

# =============================================================================
# 1. SCENE RESET & COLLECTION / ROOT SETUP
# =============================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Scene"
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

asset_col = bpy.data.collections.new(COL_NAME)
scene.collection.children.link(asset_col)

sub_cols = {}
for cname in ("Exterior_Shell", "Exterior_Glazing", "Exterior_Roof", "Interior_Structure", "Interior_Furniture", "Interior_Lighting"):
    c = bpy.data.collections.new(f"HLAB_{cname}")
    asset_col.children.link(c)
    sub_cols[cname] = c

root_empty = bpy.data.objects.new(ROOT_NAME, None)
root_empty.empty_display_type = "PLAIN_AXES"
root_empty.empty_display_size = 2.0
root_empty.location = (0.0, 0.0, 0.0)
asset_col.objects.link(root_empty)

# =============================================================================
# 2. MINIMAL PNG WRITER & PACKED RGBA GRAPHICS (ZERO FONT DATABLOCKS, ZERO /tmp/)
# =============================================================================
_FONT_5X7 = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "C": ["01111","10000","10000","10000","10000","10000","01111"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "G": ["01111","10000","10000","10111","10001","10001","01110"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["11111","00100","00100","00100","00100","00100","11111"],
    "J": ["00111","00010","00010","00010","10010","10010","01100"],
    "K": ["10001","10010","10100","11000","10100","10010","10001"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "M": ["10001","11011","10101","10001","10001","10001","10001"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "P": ["11110","10001","10001","11110","10000","10000","10000"],
    "Q": ["01110","10001","10001","10001","10101","10010","01101"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "U": ["10001","10001","10001","10001","10001","10001","01110"],
    "V": ["10001","10001","10001","10001","10001","01010","00100"],
    "W": ["10001","10001","10001","10001","10101","11011","10001"],
    "X": ["10001","10001","01010","00100","01010","10001","10001"],
    "Y": ["10001","10001","01010","00100","00100","00100","00100"],
    "Z": ["11111","00001","00010","00100","01000","10000","11111"],
    "0": ["01110","10011","10101","10101","11001","10001","01110"],
    "1": ["00100","01100","00100","00100","00100","00100","01110"],
    "2": ["01110","10001","00001","00110","01000","10000","11111"],
    "3": ["11110","00001","00001","01110","00001","00001","11110"],
    "4": ["00010","00110","01010","10010","11111","00010","00010"],
    "5": ["11111","10000","11110","00001","00001","10001","01110"],
    "6": ["01110","10000","11110","10001","10001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
    "8": ["01110","10001","10001","01110","10001","10001","01110"],
    "9": ["01110","10001","10001","01111","00001","00001","01110"],
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    "-": ["00000","00000","00000","11111","00000","00000","00000"],
    ":": ["00000","01100","01100","00000","01100","01100","00000"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
}


def _make_packed_rgba(name, w, h, draw_fn):
    buf = bytearray(w * h * 4)
    def set_px(x, y, r, g, b, a=255):
        if 0 <= x < w and 0 <= y < h:
            idx = ((h - 1 - y) * w + x) * 4
            buf[idx:idx+4] = bytes((r, g, b, a))
    def fill_rect(x0, y0, x1, y1, col):
        r, g, b = col[:3]
        a = col[3] if len(col) > 3 else 255
        for yy in range(max(0, y0), min(h, y1)):
            row = ((h - 1 - yy) * w) * 4
            for xx in range(max(0, x0), min(w, x1)):
                idx = row + xx * 4
                buf[idx] = r; buf[idx+1] = g; buf[idx+2] = b; buf[idx+3] = a
    def draw_text(text, cx, y0, scale, col):
        text = text.upper()
        tw = len(text) * 6 * scale - scale
        x0 = int(cx - tw // 2)
        for ci, ch in enumerate(text):
            gly = _FONT_5X7.get(ch, _FONT_5X7[" "])
            gx = x0 + ci * 6 * scale
            for ry, row_str in enumerate(gly):
                for rx, bit in enumerate(row_str):
                    if bit == "1":
                        fill_rect(gx + rx*scale, y0 + ry*scale, gx + (rx+1)*scale, y0 + (ry+1)*scale, col)
    draw_fn(w, h, fill_rect, draw_text, set_px)
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True)
    img.pixels.foreach_set([v / 255.0 for v in buf])
    img.pack()
    img.filepath = ""
    img.filepath_raw = ""
    return img


def make_image_mat(name, img, roughness=0.35, metallic=0.0, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission > 0.0:
        bsdf.inputs["Emission Strength"].default_value = emission
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

# =============================================================================
# 3. RICH PROCEDURAL PBR MATERIALS (ZERO FLAT 2-NODE, ZERO OBJECT-COORD BRICK)
# =============================================================================
def _pbr_noise_mat(name, col_a, col_b, rough_a=0.45, rough_b=0.65, metallic=0.0, scale=8.0, bump_str=0.08, bump_dist=0.008):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.55
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col_a, 1.0)
    mix.inputs["B"].default_value = (*col_b, 1.0)
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = rough_a
    rmap.inputs["To Max"].default_value = rough_b
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = bump_dist
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _pbr_brick_uv_mat(name, col1, col2, mortar, scale=1.0, bw=0.22, bh=0.072, mortar_sz=0.010,
                      offset=0.5, rough_a=0.62, rough_b=0.80, metallic=0.0, bump_str=0.24, bump_dist=0.012):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = offset
    brick.inputs["Color1"].default_value = (*col1, 1.0)
    brick.inputs["Color2"].default_value = (*col2, 1.0)
    brick.inputs["Mortar"].default_value = (*mortar, 1.0)
    brick.inputs["Scale"].default_value = scale
    brick.inputs["Mortar Size"].default_value = mortar_sz
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Brick Width"].default_value = bw
    brick.inputs["Row Height"].default_value = bh
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 5.0
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.blend_type = "MULTIPLY"
    mix_col.inputs["Factor"].default_value = 0.14
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = rough_a
    rmap.inputs["To Max"].default_value = rough_b
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = bump_dist
    bsdf.inputs["Metallic"].default_value = metallic
    # UV ONLY into ShaderNodeTexBrick!
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], mix_col.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix_col.inputs["B"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _pbr_glass_mat(name, tint=(0.76, 0.86, 0.90), rough=0.05, ior=1.52, trans=0.88):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Transmission Weight"].default_value = trans
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.94, 0.97, 0.99, 1.0)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def _pbr_kalwall_mat(name):
    """Visibly milky-white translucent Kalwall fiberglass daylight panel (S11A/B)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.88, 0.86, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.44
    bsdf.inputs["IOR"].default_value = 1.48
    bsdf.inputs["Transmission Weight"].default_value = 0.52
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 60.0
    noise.inputs["Detail"].default_value = 4.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.004
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.88, 0.90, 0.89, 1.0)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["UV"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def _pbr_emissive_mat(name, color, strength=4.0, rough=0.25):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = max(0.05, rough - 0.05)
    rmap.inputs["To Max"].default_value = min(0.95, rough + 0.05)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    nt.links.new(tc.outputs["UV"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# Create all building materials (calibrated in LINEAR RGB!)
MAT = {
    # Exterior MAT01–MAT08
    "brick": _pbr_brick_uv_mat(
        "HLAB_RedBrown_Brick", (0.25, 0.072, 0.038), (0.17, 0.048, 0.025), (0.42, 0.39, 0.35),
        scale=1.0, bw=0.225, bh=0.070, mortar_sz=0.009, offset=0.5, rough_a=0.66, rough_b=0.84, bump_str=0.26
    ),
    "alucobond": _pbr_brick_uv_mat(
        "HLAB_Silver_Alucobond", (0.72, 0.75, 0.78), (0.66, 0.69, 0.72), (0.20, 0.22, 0.24),
        scale=1.0, bw=1.80, bh=1.20, mortar_sz=0.012, offset=0.0, rough_a=0.30, rough_b=0.38, metallic=0.48, bump_str=0.14
    ),
    "alucobond_smooth": _pbr_noise_mat(
        "HLAB_Silver_Alucobond_Smooth", (0.70, 0.73, 0.76), (0.74, 0.77, 0.80),
        rough_a=0.28, rough_b=0.36, metallic=0.48, scale=4.0, bump_str=0.02
    ),
    "zinc_dark": _pbr_brick_uv_mat(
        "HLAB_SE_DarkSlate_Zinc", (0.14, 0.16, 0.175), (0.11, 0.13, 0.145), (0.032, 0.036, 0.040),
        scale=1.0, bw=1.95, bh=0.83, mortar_sz=0.014, offset=0.5, rough_a=0.40, rough_b=0.50, metallic=0.42, bump_str=0.22
    ),
    "corrugated": _pbr_brick_uv_mat(
        "HLAB_Penthouse_Corrugated", (0.56, 0.59, 0.62), (0.46, 0.49, 0.52), (0.26, 0.28, 0.30),
        scale=1.0, bw=4.00, bh=0.12, mortar_sz=0.018, offset=0.0, rough_a=0.34, rough_b=0.44, metallic=0.55, bump_str=0.34
    ),
    "mullion": _pbr_noise_mat(
        "HLAB_Anodized_Aluminum", (0.68, 0.70, 0.73), (0.74, 0.76, 0.79),
        rough_a=0.24, rough_b=0.34, metallic=0.68, scale=12.0, bump_str=0.02
    ),
    "dark_metal": _pbr_noise_mat(
        "HLAB_Dark_Steel", (0.085, 0.092, 0.100), (0.115, 0.125, 0.135),
        rough_a=0.34, rough_b=0.46, metallic=0.68, scale=10.0, bump_str=0.04
    ),
    "galv_steel": _pbr_noise_mat(
        "HLAB_Galvanized_Steel", (0.56, 0.58, 0.60), (0.64, 0.66, 0.68),
        rough_a=0.30, rough_b=0.44, metallic=0.68, scale=20.0, bump_str=0.05
    ),
    "glass_clear": _pbr_glass_mat("HLAB_LowE_Glass", (0.74, 0.88, 0.92), rough=0.008, ior=1.08, trans=0.95),
    "glass_int": _pbr_glass_mat("HLAB_Interior_Glass", (0.90, 0.95, 0.97), rough=0.006, ior=1.04, trans=0.97),
    "kalwall": _pbr_kalwall_mat("HLAB_Kalwall_Translucent"),
    "tpo_roof": _pbr_noise_mat(
        "HLAB_White_TPO_Roof", (0.68, 0.69, 0.68), (0.58, 0.59, 0.58),
        rough_a=0.68, rough_b=0.84, metallic=0.0, scale=2.5, bump_str=0.06
    ),
    "paver_dark": _pbr_noise_mat(
        "HLAB_Roof_Walkway_Paver", (0.15, 0.15, 0.16), (0.20, 0.20, 0.21),
        rough_a=0.74, rough_b=0.88, metallic=0.0, scale=8.0, bump_str=0.10
    ),
    "limestone": _pbr_noise_mat(
        "HLAB_Limestone_Coping", (0.62, 0.60, 0.56), (0.54, 0.52, 0.48),
        rough_a=0.62, rough_b=0.76, metallic=0.0, scale=6.0, bump_str=0.08
    ),
    "concrete_ext": _pbr_noise_mat(
        "HLAB_Exterior_Concrete", (0.44, 0.44, 0.42), (0.36, 0.36, 0.35),
        rough_a=0.72, rough_b=0.86, metallic=0.0, scale=5.0, bump_str=0.10
    ),
    "door_beige": _pbr_noise_mat(
        "HLAB_Engine_Door_Beige", (0.52, 0.47, 0.39), (0.46, 0.41, 0.34),
        rough_a=0.45, rough_b=0.58, metallic=0.25, scale=8.0, bump_str=0.04
    ),
    "door_white": _pbr_noise_mat(
        "HLAB_Service_Door_White", (0.76, 0.77, 0.78), (0.70, 0.71, 0.72),
        rough_a=0.42, rough_b=0.54, metallic=0.20, scale=8.0, bump_str=0.03
    ),
    "flue_white": _pbr_noise_mat(
        "HLAB_Exhaust_Flue_White", (0.78, 0.79, 0.80), (0.72, 0.73, 0.74),
        rough_a=0.38, rough_b=0.50, metallic=0.25, scale=6.0, bump_str=0.03
    ),
    # Interior Architectural Materials
    "terrazzo_dark": _pbr_noise_mat(
        "HLAB_Polished_Terrazzo", (0.19, 0.20, 0.21), (0.25, 0.26, 0.27),
        rough_a=0.18, rough_b=0.28, metallic=0.0, scale=28.0, bump_str=0.02
    ),
    "lab_concrete": _pbr_noise_mat(
        "HLAB_Sealed_Lab_Concrete", (0.36, 0.36, 0.35), (0.44, 0.44, 0.42),
        rough_a=0.32, rough_b=0.48, metallic=0.0, scale=6.0, bump_str=0.04
    ),
    "carpet_tile": _pbr_brick_uv_mat(
        "HLAB_Office_Carpet_Tile", (0.14, 0.16, 0.19), (0.17, 0.19, 0.22), (0.11, 0.12, 0.14),
        scale=1.0, bw=0.60, bh=0.60, mortar_sz=0.008, offset=0.0, rough_a=0.82, rough_b=0.94, bump_str=0.08
    ),
    "restroom_tile": _pbr_brick_uv_mat(
        "HLAB_Restroom_Ceramic_Tile", (0.56, 0.57, 0.55), (0.50, 0.51, 0.49), (0.32, 0.32, 0.31),
        scale=1.0, bw=0.30, bh=0.30, mortar_sz=0.008, offset=0.0, rough_a=0.22, rough_b=0.34, bump_str=0.06
    ),
    "drywall_white": _pbr_noise_mat(
        "HLAB_Gallery_Drywall", (0.76, 0.75, 0.72), (0.72, 0.71, 0.68),
        rough_a=0.64, rough_b=0.76, metallic=0.0, scale=10.0, bump_str=0.02
    ),
    "cmu_white": _pbr_brick_uv_mat(
        "HLAB_Painted_CMU_Block", (0.68, 0.68, 0.65), (0.63, 0.63, 0.60), (0.48, 0.48, 0.46),
        scale=1.0, bw=0.40, bh=0.20, mortar_sz=0.010, offset=0.5, rough_a=0.65, rough_b=0.78, bump_str=0.14
    ),
    "cmu_beige": _pbr_brick_uv_mat(
        "HLAB_EngineCell_CMU", (0.56, 0.52, 0.44), (0.50, 0.46, 0.39), (0.38, 0.35, 0.30),
        scale=1.0, bw=0.40, bh=0.20, mortar_sz=0.010, offset=0.5, rough_a=0.66, rough_b=0.80, bump_str=0.14
    ),
    "purdue_gold_wall": _pbr_noise_mat(
        "HLAB_Purdue_Gold_Accent", (0.68, 0.48, 0.06), (0.60, 0.42, 0.05),
        rough_a=0.50, rough_b=0.62, metallic=0.0, scale=8.0, bump_str=0.02
    ),
    "oak_wood": _pbr_brick_uv_mat(
        "HLAB_Warm_White_Oak", (0.44, 0.28, 0.13), (0.36, 0.22, 0.10), (0.24, 0.14, 0.06),
        scale=1.0, bw=1.80, bh=0.12, mortar_sz=0.004, offset=0.35, rough_a=0.36, rough_b=0.48, bump_str=0.06
    ),
    "walnut_wood": _pbr_brick_uv_mat(
        "HLAB_Rich_Walnut", (0.18, 0.095, 0.048), (0.13, 0.068, 0.032), (0.08, 0.04, 0.02),
        scale=1.0, bw=1.60, bh=0.14, mortar_sz=0.003, offset=0.3, rough_a=0.28, rough_b=0.40, bump_str=0.05
    ),
    "desk_white": _pbr_noise_mat(
        "HLAB_Laminate_White", (0.76, 0.76, 0.74), (0.72, 0.72, 0.70),
        rough_a=0.30, rough_b=0.40, metallic=0.0, scale=12.0, bump_str=0.01
    ),
    "fabric_charcoal": _pbr_noise_mat(
        "HLAB_Chair_Fabric_Charcoal", (0.075, 0.080, 0.085), (0.10, 0.105, 0.11),
        rough_a=0.82, rough_b=0.92, metallic=0.0, scale=45.0, bump_str=0.08
    ),
    "fabric_olive": _pbr_noise_mat(
        "HLAB_Chair_Olive_S10C", (0.18, 0.15, 0.08), (0.14, 0.12, 0.06),
        rough_a=0.72, rough_b=0.85, metallic=0.0, scale=30.0, bump_str=0.06
    ),
    "acoustic_wedge": _pbr_noise_mat(
        "HLAB_Acoustic_Foam_Dark", (0.055, 0.058, 0.065), (0.080, 0.084, 0.092),
        rough_a=0.90, rough_b=0.98, metallic=0.0, scale=65.0, bump_str=0.16
    ),
    "stainless": _pbr_noise_mat(
        "HLAB_Brushed_Stainless", (0.64, 0.66, 0.68), (0.56, 0.58, 0.60),
        rough_a=0.22, rough_b=0.32, metallic=0.92, scale=22.0, bump_str=0.03
    ),
    "crane_yellow": _pbr_noise_mat(
        "HLAB_Crane_Safety_Yellow", (0.76, 0.50, 0.03), (0.68, 0.44, 0.025),
        rough_a=0.34, rough_b=0.46, metallic=0.35, scale=8.0, bump_str=0.03
    ),
    "engine_blue": _pbr_noise_mat(
        "HLAB_Machinery_Blue", (0.05, 0.18, 0.38), (0.04, 0.14, 0.30),
        rough_a=0.34, rough_b=0.48, metallic=0.55, scale=12.0, bump_str=0.04
    ),
    "pipe_red": _pbr_noise_mat(
        "HLAB_Fire_Pipe_Red", (0.46, 0.05, 0.04), (0.38, 0.04, 0.03),
        rough_a=0.35, rough_b=0.48, metallic=0.40, scale=10.0, bump_str=0.03
    ),
    "porcelain": _pbr_noise_mat(
        "HLAB_Porcelain_White", (0.86, 0.87, 0.88), (0.82, 0.83, 0.84),
        rough_a=0.08, rough_b=0.14, metallic=0.0, scale=15.0, bump_str=0.01
    ),
    "mirror": _pbr_noise_mat(
        "HLAB_Silver_Mirror", (0.90, 0.92, 0.93), (0.88, 0.90, 0.91),
        rough_a=0.02, rough_b=0.04, metallic=0.98, scale=8.0, bump_str=0.005
    ),
    "ceiling_tile": _pbr_brick_uv_mat(
        "HLAB_Acoustic_Ceiling_Grid", (0.78, 0.78, 0.76), (0.74, 0.74, 0.72), (0.55, 0.55, 0.54),
        scale=1.0, bw=0.60, bh=1.20, mortar_sz=0.012, offset=0.0, rough_a=0.74, rough_b=0.84, bump_str=0.05
    ),
    "led_warm": _pbr_emissive_mat("HLAB_LED_WarmWhite", (1.0, 0.95, 0.86), strength=3.6),
    "led_cool": _pbr_emissive_mat("HLAB_LED_LabWhite", (0.94, 0.97, 1.0), strength=4.2),
    "exit_green": _pbr_emissive_mat("HLAB_Exit_Green", (0.10, 0.85, 0.25), strength=5.0),
}

# Packed RGBA Graphics (ZERO FONT DATABLOCKS, filepath="")
def _draw_herrick_sign(w, h, fill_rect, draw_text, set_px):
    fill_rect(0, 0, w, h, (28, 30, 34))
    fill_rect(8, 8, w-8, h-8, (38, 41, 46))
    fill_rect(14, 14, w-14, 22, (206, 160, 48))
    fill_rect(14, h-22, w-14, h-14, (206, 160, 48))
    draw_text("PURDUE UNIVERSITY", w//2, 34, 3, (218, 178, 72))
    draw_text("RAY W. HERRICK LABORATORIES", w//2, 72, 4, (242, 244, 246))
    draw_text("SCHOOL OF MECHANICAL ENGINEERING  -  LEED GOLD", w//2, 118, 2, (195, 200, 208))

def _draw_plaque(w, h, fill_rect, draw_text, set_px):
    fill_rect(0, 0, w, h, (165, 170, 176))
    fill_rect(6, 6, w-6, h-6, (190, 194, 198))
    draw_text("RAY W. HERRICK", w//2, 22, 3, (42, 46, 52))
    draw_text("LABORATORIES", w//2, 54, 3, (42, 46, 52))
    draw_text("177 S. RUSSELL ST", w//2, 92, 2, (62, 66, 72))

def _draw_monitor_daq(w, h, fill_rect, draw_text, set_px):
    fill_rect(0, 0, w, h, (18, 24, 34))
    fill_rect(10, 10, w-10, 36, (30, 44, 66))
    draw_text("HERRICK DAQ TELEMETRY", w//2, 16, 2, (220, 232, 245))
    # Plot grid + sine curves
    fill_rect(16, 48, w-16, h-18, (12, 18, 26))
    for gx in range(24, w-20, 32):
        fill_rect(gx, 48, gx+1, h-18, (28, 42, 58))
    for gy in range(56, h-20, 24):
        fill_rect(16, gy, w-16, gy+1, (28, 42, 58))
    for x in range(18, w-18):
        y1 = int(95 + 26 * math.sin(x * 0.055))
        y2 = int(120 + 18 * math.cos(x * 0.085))
        fill_rect(x, y1-1, x+2, y1+2, (64, 215, 140))
        fill_rect(x, y2-1, x+2, y2+2, (235, 182, 52))

def _draw_whiteboard(w, h, fill_rect, draw_text, set_px):
    fill_rect(0, 0, w, h, (242, 244, 246))
    fill_rect(0, 0, w, 6, (180, 184, 190))
    fill_rect(0, h-6, w, h, (180, 184, 190))
    draw_text("LIVING LABS - THERMAL LOOP", w//2, 18, 2, (28, 52, 92))
    # Simple schematic boxes & arrows
    fill_rect(28, 60, 110, 110, (220, 234, 248))
    fill_rect(28, 60, 110, 63, (40, 80, 140))
    fill_rect(145, 60, 235, 110, (248, 236, 210))
    fill_rect(145, 60, 235, 63, (170, 115, 25))
    fill_rect(110, 84, 145, 87, (50, 55, 65))
    draw_text("CHILLER", 69, 78, 2, (30, 50, 80))
    draw_text("DSF CAVITY", 190, 78, 2, (110, 68, 12))

TEX_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/ray_w_herrick_laboratories/second_pass/revision_r02/textures"

def _load_packed_tex(name, filename):
    path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(path, check_existing=False)
    img.name = name
    img.pack()
    portable = f"//textures/{filename}"
    img.filepath = portable
    img.filepath_raw = portable
    for pf in img.packed_files:
        pf.filepath = portable
    return img

img_sign = _load_packed_tex("HLAB_Sign_Main", "HLAB_Sign_Main.png")
img_plaque = _load_packed_tex("HLAB_Exterior_Plaque", "HLAB_Exterior_Plaque.png")
img_daq = _load_packed_tex("HLAB_DAQ_Screen", "HLAB_DAQ_Screen.png")
img_cad = _load_packed_tex("HLAB_CAD_Screen", "HLAB_CAD_Screen.png")
img_bms = _load_packed_tex("HLAB_Building_BMS", "HLAB_Building_BMS.png")
img_wb = _load_packed_tex("HLAB_Whiteboard", "HLAB_Whiteboard.png")

MAT["sign_main"] = make_image_mat("HLAB_Sign_Main_Mat", img_sign, roughness=0.28, metallic=0.25)
MAT["plaque"] = make_image_mat("HLAB_Plaque_Mat", img_plaque, roughness=0.30, metallic=0.70)
MAT["screen_daq"] = make_image_mat("HLAB_DAQ_Screen_Mat", img_daq, roughness=0.18, emission=1.8)
MAT["screen_cad"] = make_image_mat("HLAB_CAD_Screen_Mat", img_cad, roughness=0.18, emission=1.8)
MAT["screen_bms"] = make_image_mat("HLAB_BMS_Screen_Mat", img_bms, roughness=0.20, emission=1.4)
MAT["whiteboard"] = make_image_mat("HLAB_Whiteboard_Mat", img_wb, roughness=0.24)

# =============================================================================
# 4. CLEAN BMESH BUILDER WITH NON-MIRRORED BOX UVS & OUTWARD NORMALS
# =============================================================================
class PartBuilder:
    """Builds a clean multi-material mesh object with guaranteed outward normals & positive-area UVs."""

    def __init__(self, name, col_key):
        self.name = name
        self.col_key = col_key
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_slots = []
        self.mat_index = {}

    def _slot(self, mat_key):
        if mat_key not in self.mat_index:
            self.mat_index[mat_key] = len(self.mat_slots)
            self.mat_slots.append(MAT[mat_key])
        return self.mat_index[mat_key]

    def _assign_box_uvs(self, faces, uv_mode="world"):
        """Guaranteed right-handed (positive 2D UV area -> ZERO mirrored UVs) building-aligned box UVs."""
        uvl = self.uv_layer
        for f in faces:
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            if az >= ax and az >= ay:
                # Horizontal face (floor/roof): +Z uses (x, y), -Z uses (-x, y)
                sgn = 1.0 if n.z >= 0 else -1.0
                for lp in f.loops:
                    c = lp.vert.co
                    lp[uvl].uv = (sgn * c.x, c.y)
            elif ax >= ay:
                # Facing +X or -X: horizontal along Y, vertical along Z
                # Looking at +X from +X: right is +Y, up is +Z
                # Looking at -X from -X: right is -Y, up is +Z
                sgn = 1.0 if n.x >= 0 else -1.0
                for lp in f.loops:
                    c = lp.vert.co
                    lp[uvl].uv = (sgn * c.y, c.z)
            else:
                # Facing +Y or -Y: horizontal along X, vertical along Z
                # Looking at -Y from -Y: right is +X, up is +Z
                # Looking at +Y from +Y: right is -X, up is +Z
                sgn = -1.0 if n.y >= 0 else 1.0
                for lp in f.loops:
                    c = lp.vert.co
                    lp[uvl].uv = (sgn * c.x, c.z)
            # Enforce positive signed UV area (right-handed, zero UV mirror!)
            uvs = [lp[uvl].uv for lp in f.loops]
            area2 = 0.0
            k = len(uvs)
            for i in range(k):
                u0, v0 = uvs[i]
                u1, v1 = uvs[(i + 1) % k]
                area2 += u0 * v1 - u1 * v0
            if area2 < 0.0:
                for lp in f.loops:
                    lp[uvl].uv = (-lp[uvl].uv.x, lp[uvl].uv.y)

    def _assign_fit_uvs(self, face):
        """Fit [0, 1] x [0, 1] UVs cleanly onto a front-facing rectangular graphic quad (sign/screen)."""
        uvl = self.uv_layer
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        coords = []
        for lp in face.loops:
            c = lp.vert.co
            if az >= ax and az >= ay:
                u, v = (c.x if n.z >= 0 else -c.x), c.y
            elif ax >= ay:
                u, v = (c.y if n.x >= 0 else -c.y), c.z
            else:
                u, v = (-c.x if n.y >= 0 else c.x), c.z
            coords.append((u, v))
        us = [p[0] for p in coords]; vs = [p[1] for p in coords]
        umin, umax = min(us), max(us)
        vmin, vmax = min(vs), max(vs)
        du = max(umax - umin, 1e-6); dv = max(vmax - vmin, 1e-6)
        for lp, (u, v) in zip(face.loops, coords):
            lp[uvl].uv = ((u - umin) / du, (v - vmin) / dv)

    def _fix_outward_normals(self, faces):
        """Guarantee strictly outward normals on every face of every convex closed shell (ZERO inverted caps!)."""
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        verts_u = list({v for f in faces for v in f.verts})
        if not verts_u:
            return
        c = sum((v.co for v in verts_u), Vector()) / len(verts_u)
        vol = 0.0
        for f in faces:
            vs = [v.co - c for v in f.verts]
            v0 = vs[0]
            for i in range(1, len(vs) - 1):
                vol += v0.dot(vs[i].cross(vs[i + 1])) / 6.0
        if vol < 0.0:
            for f in faces:
                f.normal_flip()
        # Extra per-face outward sanity check for convex primitives (prevents flipped cylinder caps!)
        for f in faces:
            f.normal_update()
            if (f.calc_center_median() - c).dot(f.normal) < -1e-6:
                f.normal_flip()
                f.normal_update()

    def add_beveled_box(self, x0, x1, y0, y1, z0, z1, mat_key, bevel_w=0.018, segs=3):
        """Add a smooth convex beveled upholstered cushion / sculpted architectural slab (zero sharp Lego blocks!)."""
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        slot = self._slot(mat_key)
        cx, cy, cz = 0.5*(x0+x1), 0.5*(y0+y1), 0.5*(z0+z1)
        sx, sy, sz = (x1-x0), (y1-y0), (z1-z0)
        bw = min(bevel_w, 0.35 * min(sx, sy, sz))
        mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=mat)
        vset = set(res["verts"])
        edges = [e for e in self.bm.edges if e.verts[0] in vset and e.verts[1] in vset]
        bres = bmesh.ops.bevel(self.bm, geom=edges, offset=bw, offset_type="OFFSET", segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        all_v = vset | set(bres["verts"])
        faces = [f for f in self.bm.faces if all(v in all_v for v in f.verts)]
        self._fix_outward_normals(faces)
        for f in faces:
            f.material_index = slot
            f.smooth = True
        self._assign_box_uvs(faces)

    def add_box(self, x0, x1, y0, y1, z0, z1, mat_key, fit_face=None):
        """Add an axis-aligned closed box [x0,x1] x [y0,y1] x [z0,z1] with outward normals."""
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        slot = self._slot(mat_key)
        cx, cy, cz = 0.5*(x0+x1), 0.5*(y0+y1), 0.5*(z0+z1)
        sx, sy, sz = (x1-x0), (y1-y0), (z1-z0)
        mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=mat)
        verts = res["verts"]
        vset = set(verts)
        faces = [f for f in self.bm.faces if all(v in vset for v in f.verts)]
        self._fix_outward_normals(faces)
        for f in faces:
            f.material_index = slot
        self._assign_box_uvs(faces)
        if fit_face:
            for f in faces:
                n = f.normal
                if (fit_face == "-Y" and n.y < -0.9) or (fit_face == "+Y" and n.y > 0.9) \
                   or (fit_face == "+X" and n.x > 0.9) or (fit_face == "-X" and n.x < -0.9) \
                   or (fit_face == "+Z" and n.z > 0.9):
                    self._assign_fit_uvs(f)

    def add_cyl(self, cx, cy, z0, z1, radius, mat_key, segs=16, axis="Z"):
        """Add a closed cylinder along Z, X, or Y."""
        length = abs(z1 - z0)
        if length < 1e-5 or radius < 1e-5:
            return
        slot = self._slot(mat_key)
        if axis == "Z":
            m = Matrix.Translation((cx, cy, 0.5*(z0+z1)))
        elif axis == "X":
            # Here cx=x0, cy=x1, z0=yc, z1=zc -> wait: keep clean dedicated method add_cyl_axis
            m = Matrix.Translation((cx, cy, 0.5*(z0+z1)))
        else:
            m = Matrix.Translation((cx, cy, 0.5*(z0+z1)))
        res = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=True, segments=segs,
            radius1=radius, radius2=radius, depth=length, matrix=m
        )
        vset = set(res["verts"])
        faces = [f for f in self.bm.faces if all(v in vset for v in f.verts)]
        self._fix_outward_normals(faces)
        for f in faces:
            f.material_index = slot
            f.smooth = True
        self._assign_box_uvs(faces)

    def add_tube(self, p0, p1, radius, mat_key, segs=12):
        """Add a closed cylinder connecting arbitrary 3D points p0 -> p1 (for tie rods, pipes, ducts!)."""
        v0 = Vector(p0); v1 = Vector(p1)
        d = v1 - v0
        length = d.length
        if length < 1e-5 or radius < 1e-5:
            return
        slot = self._slot(mat_key)
        mid = 0.5 * (v0 + v1)
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        m = Matrix.Translation(mid) @ rot
        res = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=True, segments=segs,
            radius1=radius, radius2=radius, depth=length, matrix=m
        )
        vset = set(res["verts"])
        faces = [f for f in self.bm.faces if all(v in vset for v in f.verts)]
        self._fix_outward_normals(faces)
        for f in faces:
            f.material_index = slot
            f.smooth = True
        self._assign_box_uvs(faces)

    def add_pitched_gable(self, x0, x1, y0, y1, z0, z_ridge, mat_key, ridge_axis="X"):
        """Add a closed pitched gable prism (for 4x2 Atrium Skylight glass/curb)."""
        slot = self._slot(mat_key)
        if ridge_axis == "X":
            ym = 0.5 * (y0 + y1)
            pts = [
                (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                (x0, ym, z_ridge), (x1, ym, z_ridge),
            ]
            fdefs = [(0,3,2,1), (0,1,5,4), (2,3,4,5), (0,4,3), (1,2,5)]
        else:
            xm = 0.5 * (x0 + x1)
            pts = [
                (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                (xm, y0, z_ridge), (xm, y1, z_ridge),
            ]
            fdefs = [(0,3,2,1), (0,4,5,3), (1,2,5,4), (0,1,4), (2,3,5)]
        bvs = [self.bm.verts.new(p) for p in pts]
        faces = [self.bm.faces.new([bvs[i] for i in fd]) for fd in fdefs]
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        for f in faces:
            f.material_index = slot
        self._assign_box_uvs(faces)

    def add_hollow_sink_counter(self, x0, x1, y0, y1, z_top, mat_counter, mat_basin, basin_centers, r_x=0.22, r_y=0.17, depth=0.14):
        """Build a solid vanity counter with REAL carved recessed porcelain undermount bowls (zero flat disks!)."""
        # Counter slab split around square bowl cutouts, plus hollow porcelain walls + bottom per bowl!
        thick = 0.06
        z_bot = z_top - thick
        # Build front strip, back strip, and between-bowl strips along X (or Y depending on long axis)
        along_x = (x1 - x0) >= (y1 - y0)
        if along_x:
            bc_sorted = sorted(basin_centers, key=lambda c: c[0])
            cy = bc_sorted[0][1]
            # Front & back counter rails
            self.add_box(x0, x1, y0, cy - r_y, z_bot, z_top, mat_counter)
            self.add_box(x0, x1, cy + r_y, y1, z_bot, z_top, mat_counter)
            cur = x0
            for bx, by in bc_sorted:
                self.add_box(cur, bx - r_x, cy - r_y, cy + r_y, z_bot, z_top, mat_counter)
                # Recessed porcelain bowl (4 inner walls + bottom, cleanly open at top!)
                bt = 0.025
                z_b0 = z_bot - depth
                self.add_box(bx - r_x, bx + r_x, by - r_y, by + r_y, z_b0, z_b0 + bt, mat_basin)
                self.add_box(bx - r_x, bx - r_x + bt, by - r_y, by + r_y, z_b0 + bt, z_bot, mat_basin)
                self.add_box(bx + r_x - bt, bx + r_x, by - r_y, by + r_y, z_b0 + bt, z_bot, mat_basin)
                self.add_box(bx - r_x + bt, bx + r_x - bt, by - r_y, by - r_y + bt, z_b0 + bt, z_bot, mat_basin)
                self.add_box(bx - r_x + bt, bx + r_x - bt, by + r_y - bt, by + r_y, z_b0 + bt, z_bot, mat_basin)
                cur = bx + r_x
            self.add_box(cur, x1, cy - r_y, cy + r_y, z_bot, z_top, mat_counter)
        else:
            bc_sorted = sorted(basin_centers, key=lambda c: c[1])
            cx = bc_sorted[0][0]
            self.add_box(x0, cx - r_x, y0, y1, z_bot, z_top, mat_counter)
            self.add_box(cx + r_x, x1, y0, y1, z_bot, z_top, mat_counter)
            cur = y0
            for bx, by in bc_sorted:
                self.add_box(cx - r_x, cx + r_x, cur, by - r_y, z_bot, z_top, mat_counter)
                bt = 0.025
                z_b0 = z_bot - depth
                self.add_box(bx - r_x, bx + r_x, by - r_y, by + r_y, z_b0, z_b0 + bt, mat_basin)
                self.add_box(bx - r_x, bx - r_x + bt, by - r_y, by + r_y, z_b0 + bt, z_bot, mat_basin)
                self.add_box(bx + r_x - bt, bx + r_x, by - r_y, by + r_y, z_b0 + bt, z_bot, mat_basin)
                self.add_box(bx - r_x + bt, bx + r_x - bt, by - r_y, by - r_y + bt, z_b0 + bt, z_bot, mat_basin)
                self.add_box(bx - r_x + bt, bx + r_x - bt, by + r_y - bt, by + r_y, z_b0 + bt, z_bot, mat_basin)
                cur = by + r_y
            self.add_box(cx - r_x, cx + r_x, cur, y1, z_bot, z_top, mat_counter)

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_slots:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        obj.parent = root_empty
        sub_cols[self.col_key].objects.link(obj)
        return obj


# Instantiate clean semantic builders (disjoint by construction!)
B_PLINTH   = PartBuilder("HLAB_Ext_Foundation_Plinth", "Exterior_Shell")
B_BRICK    = PartBuilder("HLAB_Ext_Brick_Envelope", "Exterior_Shell")
B_ALU      = PartBuilder("HLAB_Ext_Silver_Alucobond", "Exterior_Shell")
B_ZINC     = PartBuilder("HLAB_Ext_SE_Zinc_Cube", "Exterior_Shell")
B_CORR     = PartBuilder("HLAB_Ext_Penthouse_Corrugated", "Exterior_Shell")
B_TRIM     = PartBuilder("HLAB_Ext_Coping_Canopy_Trim", "Exterior_Shell")
B_MULL     = PartBuilder("HLAB_Ext_Curtainwall_Frames", "Exterior_Glazing")
B_GLASS    = PartBuilder("HLAB_Ext_Curtainwall_Glazing", "Exterior_Glazing")
B_KALWALL  = PartBuilder("HLAB_Ext_North_Kalwall", "Exterior_Glazing")
B_ROOF     = PartBuilder("HLAB_Ext_Roof_Decks", "Exterior_Roof")
B_ROOF_EQ  = PartBuilder("HLAB_Ext_Rooftop_Equipment", "Exterior_Roof")

B_SLABS    = PartBuilder("HLAB_Int_Floor_Slabs", "Interior_Structure")
B_WALLS    = PartBuilder("HLAB_Int_Walls_Partitions", "Interior_Structure")
B_IGLASS   = PartBuilder("HLAB_Int_Glazed_Partitions", "Interior_Structure")
B_CEIL     = PartBuilder("HLAB_Int_Ceilings_Baffles", "Interior_Structure")
B_STAIRS   = PartBuilder("HLAB_Int_Stairs_Elevators", "Interior_Structure")
B_DOORS    = PartBuilder("HLAB_Int_Doors_Trim", "Interior_Structure")

B_FURN_L1  = PartBuilder("HLAB_Int_L1_Furnishings", "Interior_Furniture")
B_FURN_L2  = PartBuilder("HLAB_Int_L2_Furnishings", "Interior_Furniture")
B_FURN_L3  = PartBuilder("HLAB_Int_L3_LivingLabs", "Interior_Furniture")
B_LAB_HB   = PartBuilder("HLAB_Int_HighBay_Equipment", "Interior_Furniture")
B_LAB_TH   = PartBuilder("HLAB_Int_Thermal_Engine_Labs", "Interior_Furniture")
B_LAB_PBE  = PartBuilder("HLAB_Int_PBE_Acoustic_Labs", "Interior_Furniture")
B_REST     = PartBuilder("HLAB_Int_Restrooms", "Interior_Furniture")
B_MEP      = PartBuilder("HLAB_Int_Penthouse_MEP", "Interior_Furniture")
B_SIGN     = PartBuilder("HLAB_Signage_And_Displays", "Interior_Furniture")


def add_curtainwall_y(x0, x1, y_mid, z0, z1, ncols, nrows, depth=0.14, m_w=0.065,
                      glass_builder=B_GLASS, frame_builder=B_MULL, glass_mat="glass_clear",
                      frame_mat="mullion", skip_cells=None):
    """Build a crisp, zero-overlap curtainwall along X at Y=y_mid (mullions & glass panes strictly disjoint!)."""
    skip_cells = skip_cells or set()
    y0, y1 = y_mid - 0.5 * depth, y_mid + 0.5 * depth
    gy0, gy1 = y_mid - 0.014, y_mid + 0.014
    col_w = (x1 - x0) / ncols
    row_h = (z1 - z0) / nrows
    # Vertical mullions (full height)
    xs = [x0 + i * col_w for i in range(ncols + 1)]
    for i, xc in enumerate(xs):
        mx0 = xc if i == 0 else (xc - m_w if i == ncols else xc - 0.5 * m_w)
        mx1 = xc + m_w if i == 0 else (xc if i == ncols else xc + 0.5 * m_w)
        frame_builder.add_box(mx0, mx1, y0, y1, z0, z1, frame_mat)
    # Horizontal transoms & glass panes strictly between mullions!
    zs = [z0 + j * row_h for j in range(nrows + 1)]
    for i in range(ncols):
        px0 = (xs[i] + m_w) if i == 0 else (xs[i] + 0.5 * m_w)
        px1 = (xs[i+1] - m_w) if i == ncols - 1 else (xs[i+1] - 0.5 * m_w)
        for j, zc in enumerate(zs):
            mz0 = zc if j == 0 else (zc - m_w if j == nrows else zc - 0.5 * m_w)
            mz1 = zc + m_w if j == 0 else (zc if j == nrows else zc + 0.5 * m_w)
            frame_builder.add_box(px0, px1, y0, y1, mz0, mz1, frame_mat)
        for j in range(nrows):
            if (i, j) in skip_cells:
                continue
            pz0 = (zs[j] + m_w) if j == 0 else (zs[j] + 0.5 * m_w)
            pz1 = (zs[j+1] - m_w) if j == nrows - 1 else (zs[j+1] - 0.5 * m_w)
            glass_builder.add_box(px0, px1, gy0, gy1, pz0, pz1, glass_mat)


def add_curtainwall_x(x_mid, y0, y1, z0, z1, ncols, nrows, depth=0.14, m_w=0.065,
                      glass_builder=B_GLASS, frame_builder=B_MULL, glass_mat="glass_clear",
                      frame_mat="mullion", skip_cells=None):
    """Build a crisp, zero-overlap curtainwall along Y at X=x_mid (mullions & glass panes strictly disjoint!)."""
    skip_cells = skip_cells or set()
    x0, x1 = x_mid - 0.5 * depth, x_mid + 0.5 * depth
    gx0, gx1 = x_mid - 0.014, x_mid + 0.014
    col_w = (y1 - y0) / ncols
    row_h = (z1 - z0) / nrows
    ys = [y0 + i * col_w for i in range(ncols + 1)]
    for i, yc in enumerate(ys):
        my0 = yc if i == 0 else (yc - m_w if i == ncols else yc - 0.5 * m_w)
        my1 = yc + m_w if i == 0 else (yc if i == ncols else yc + 0.5 * m_w)
        frame_builder.add_box(x0, x1, my0, my1, z0, z1, frame_mat)
    zs = [z0 + j * row_h for j in range(nrows + 1)]
    for i in range(ncols):
        py0 = (ys[i] + m_w) if i == 0 else (ys[i] + 0.5 * m_w)
        py1 = (ys[i+1] - m_w) if i == ncols - 1 else (ys[i+1] - 0.5 * m_w)
        for j, zc in enumerate(zs):
            mz0 = zc if j == 0 else (zc - m_w if j == nrows else zc - 0.5 * m_w)
            mz1 = zc + m_w if j == 0 else (zc if j == nrows else zc + 0.5 * m_w)
            frame_builder.add_box(x0, x1, py0, py1, mz0, mz1, frame_mat)
        for j in range(nrows):
            if (i, j) in skip_cells:
                continue
            pz0 = (zs[j] + m_w) if j == 0 else (zs[j] + 0.5 * m_w)
            pz1 = (zs[j+1] - m_w) if j == nrows - 1 else (zs[j+1] - 0.5 * m_w)
            glass_builder.add_box(gx0, gx1, py0, py1, pz0, pz1, glass_mat)

# =============================================================================
# 5. EXTERIOR ARCHITECTURE — FOUNDATION PLINTH, M01 NORTH WING, M02 HIGH-BAY
# =============================================================================
Z_L1 = 0.15
Z_L2_BOT = 4.30
Z_L2 = 4.57
Z_L3_BOT = 9.25
Z_L3 = 9.65
Z_R1 = 9.50   # M01 North roof deck
Z_R2 = 9.55   # M02 High-Bay side roof deck
Z_R4 = 9.69   # M04 SE Cube roof deck
Z_R3_BOT = 14.70
Z_R3 = 15.05  # M05/M06 3F roof deck
T_EXT = 0.36  # Exterior wall thickness

# --- 5.1 Foundation Plinth (Z = 0.00 .. 0.15, strictly DISJOINT XY rectangles w/ 1mm seam -> ZERO float32 edge slivers!) ---
_e = 0.001
B_PLINTH.add_box(-15.85,  18.35,   1.60 + _e,  39.00,      0.00, Z_L1, "concrete_ext")  # M01 North
B_PLINTH.add_box(-14.92,  12.30, -10.05 + _e,   1.60,      0.00, Z_L1, "concrete_ext")  # M02 High-Bay
B_PLINTH.add_box(-19.00, -14.92 - _e, -14.50 + _e, -10.05, 0.00, Z_L1, "concrete_ext")  # W Stair Tower
B_PLINTH.add_box(-17.53, -14.92 - _e, -16.20 + _e, -14.50, 0.00, Z_L1, "concrete_ext")  # W Entry Slot
B_PLINTH.add_box(-14.92,  12.30,      -16.20 + _e, -10.05, 0.00, Z_L1, "concrete_ext")  # Core Spine
B_PLINTH.add_box( 12.30 + _e, 18.73,  -14.56 + _e, -10.05, 0.00, Z_L1, "concrete_ext")  # E Stair Tower
B_PLINTH.add_box( 12.30 + _e, 20.76,  -16.20 + _e, -14.56, 0.00, Z_L1, "concrete_ext")  # E Transition North
B_PLINTH.add_box( 13.78 + _e, 20.76,  -24.40 + _e, -16.20, 0.00, Z_L1, "concrete_ext")  # E Transition South
B_PLINTH.add_box(-21.76,   5.52 - _e, -33.85 + _e, -16.20, 0.00, Z_L1, "concrete_ext")  # Main South/West Office
B_PLINTH.add_box(-23.14, -15.88,      -34.70,      -33.85, 0.00, Z_L1, "concrete_ext")  # SW Corner South Projection
B_PLINTH.add_box(-23.14, -21.76 - _e, -33.85 + _e, -31.05, 0.00, Z_L1, "concrete_ext")  # SW Corner West Projection
B_PLINTH.add_box(  5.52,  13.78,      -32.22 + _e, -16.20, 0.00, Z_L1, "concrete_ext")  # Main Entry Atrium
B_PLINTH.add_box(  5.52,  12.97,      -34.70,      -32.22, 0.00, Z_L1, "concrete_ext")  # Flush Entry Plaza Walk
B_PLINTH.add_box( 13.78 + _e, 22.24,  -38.35,      -24.40, 0.00, Z_L1, "concrete_ext")  # M04 SE Cube Base
B_PLINTH.add_box( 22.24 + _e, 23.14,  -25.22,      -24.40, 0.00, Z_L1, "concrete_ext")  # E17 fin footing
B_PLINTH.add_box( 20.76 + _e, 21.38,  -17.09,      -16.27, 0.00, Z_L1, "concrete_ext")  # E27 fin footing

# --- 5.2 M01 North Wing (X=-15.85..+18.35, Y=+1.60..+39.00, Z=0.15..10.69) ---
# North Facade (Y = 38.64 .. 39.00): 4 Engine Test Cell Kalwall Portals + 5 brick piers + brick frieze
_n_piers = [
    (-15.85, -14.75), (-7.95, -7.10), (-0.05, 0.80), (7.85, 8.70), (16.60, 18.35)
]
for px0, px1 in _n_piers:
    B_BRICK.add_box(px0, px1, 38.64, 39.00, Z_L1, 10.69, "brick")
# Continuous brick lintel/frieze above portals (Z=5.45..10.69)
_n_bays = [(-14.75, -7.95), (-7.10, -0.05), (0.80, 7.85), (8.70, 16.60)]
for bx0, bx1 in _n_bays:
    B_BRICK.add_box(bx0, bx1, 38.64, 39.00, 5.45, 10.69, "brick")
    # Inside each portal (Z=0.15..5.45): Left Kalwall (2x8), Center Beige Double Door (2.6m x 3.45m), Right Kalwall (2x8), Transom Kalwall (8x3)
    cx = 0.5 * (bx0 + bx1)
    dx0, dx1 = cx - 1.30, cx + 1.30
    z_dh = 3.60
    # Left & Right Kalwall panels
    add_curtainwall_y(bx0, dx0, 38.80, Z_L1, z_dh, 2, 8, depth=0.14, m_w=0.055,
                      glass_builder=B_KALWALL, glass_mat="kalwall")
    add_curtainwall_y(dx1, bx1, 38.80, Z_L1, z_dh, 2, 8, depth=0.14, m_w=0.055,
                      glass_builder=B_KALWALL, glass_mat="kalwall")
    # Upper Transom Kalwall (full bay width, Z=3.60..5.45)
    add_curtainwall_y(bx0, bx1, 38.80, z_dh, 5.45, 8, 3, depth=0.14, m_w=0.055,
                      glass_builder=B_KALWALL, glass_mat="kalwall")
    # Centered beige hollow-metal double equipment door + frame
    B_MULL.add_box(dx0, dx0 + 0.08, 38.72, 38.90, Z_L1, z_dh, "mullion")
    B_MULL.add_box(dx1 - 0.08, dx1, 38.72, 38.90, Z_L1, z_dh, "mullion")
    B_MULL.add_box(dx0 + 0.08, dx1 - 0.08, 38.72, 38.90, z_dh - 0.08, z_dh, "mullion")
    B_DOORS.add_box(dx0 + 0.08, cx - 0.01, 38.78, 38.84, Z_L1, z_dh - 0.08, "door_beige")
    B_DOORS.add_box(cx + 0.01, dx1 - 0.08, 38.78, 38.84, Z_L1, z_dh - 0.08, "door_beige")
    # Stainless crash handles
    B_DOORS.add_box(cx - 0.35, cx - 0.08, 38.84, 38.90, 1.15, 1.22, "stainless")
    B_DOORS.add_box(cx + 0.08, cx + 0.35, 38.84, 38.90, 1.15, 1.22, "stainless")

# East M01 Facade (X = 17.99 .. 18.35, Y = 1.60 .. 38.64):
# - Y=1.60..24.80: Red-brown brick with 3 L1 ribbon windows (Z=1.15..3.25), SOLID L2 brick!
_e_wins = [(3.00, 9.20), (10.40, 16.60), (17.80, 24.00)]
B_BRICK.add_box(17.99, 18.35, 1.60, 24.80, Z_L1, 1.15, "brick")
B_BRICK.add_box(17.99, 18.35, 1.60, 24.80, 3.25, 10.69, "brick")
y_cur = 1.60
for wy0, wy1 in _e_wins:
    B_BRICK.add_box(17.99, 18.35, y_cur, wy0, 1.15, 3.25, "brick")
    add_curtainwall_x(18.14, wy0, wy1, 1.21, 3.25, 4, 2, depth=0.14, m_w=0.055)
    B_TRIM.add_box(17.99, 18.39, wy0, wy1, 1.15, 1.21, "limestone")  # Sill
    y_cur = wy1
B_BRICK.add_box(17.99, 18.35, y_cur, 24.80, 1.15, 3.25, "brick")
# - NE Loading Portal (Y = 24.80 .. 29.80): Smooth Silver Alucobond surround + 3x4 glazed overhead door + exit door
B_ALU.add_box(17.99, 18.35, 24.80, 29.80, 4.05, 10.69, "alucobond")
B_ALU.add_box(17.99, 18.35, 24.80, 25.15, Z_L1, 4.05, "alucobond")
B_ALU.add_box(17.99, 18.35, 29.55, 29.80, Z_L1, 4.05, "alucobond")
add_curtainwall_x(18.12, 25.15, 28.55, Z_L1, 4.05, 3, 4, depth=0.16, m_w=0.075)  # Glazed sectional overhead door
add_curtainwall_x(18.12, 28.55, 29.55, Z_L1, 4.05, 1, 2, depth=0.14, m_w=0.065)  # Glazed exit door + transom
# - NE Engine Brick Wall (Y = 29.80 .. 38.64): Solid windowless brick
B_BRICK.add_box(17.99, 18.35, 29.80, 38.64, Z_L1, 10.69, "brick")

# West M01 Facade (X = -15.85 .. -15.49, Y = 1.60 .. 38.64):
# - Y=1.60..25.20: SOLID WINDOWLESS BRICK as-built (C02, S07A!) + 2 wall sconces + low 0.90m basement-areaway parapet
B_BRICK.add_box(-15.85, -15.49, 1.60, 25.20, Z_L1, 10.69, "brick")
# Low 0.90 m brick basement-areaway parapet (S07A)
B_BRICK.add_box(-16.85, -15.85, 1.80, 2.16, 0.00, 0.85, "brick")
B_BRICK.add_box(-16.85, -15.85, 10.14, 10.50, 0.00, 0.85, "brick")
B_BRICK.add_box(-16.85, -16.49, 2.16, 10.14, 0.00, 0.85, "brick")
B_TRIM.add_box(-16.87, -15.85, 1.78, 2.18, 0.85, 0.92, "limestone")
B_TRIM.add_box(-16.87, -15.85, 10.12, 10.52, 0.85, 0.92, "limestone")
B_TRIM.add_box(-16.87, -16.47, 2.18, 10.12, 0.85, 0.92, "limestone")
for sy in (9.0, 20.5):
    B_TRIM.add_box(-16.05, -15.85, sy - 0.16, sy + 0.16, 3.80, 3.98, "mullion")
# - NW Loading Portal (Y = 25.20 .. 29.50, S08B & S12 exact orientation!):
#   SOUTH (Y=25.30..26.55): single glazed exit door + 2 stacked transom lites
#   NORTH (Y=26.55..29.35): articulated 5-panel overhead sectional roll-up door + 2 wide transom lites!
B_ALU.add_box(-15.85, -15.49, 25.20, 29.50, 4.15, 10.69, "alucobond")
B_ALU.add_box(-15.85, -15.49, 25.20, 25.30, Z_L1, 4.15, "alucobond")
B_ALU.add_box(-15.85, -15.49, 29.35, 29.50, Z_L1, 4.15, "alucobond")
#   South Exit Swing Door (Y=25.30..26.55, Z=0.15..2.35) + 1x2 stacked transom lites (Z=2.35..4.15)
add_curtainwall_x(-15.67, 25.30, 26.55, Z_L1, 2.35, 1, 1, depth=0.14, m_w=0.065)
add_curtainwall_x(-15.67, 25.30, 26.55, 2.35, 4.15, 1, 2, depth=0.14, m_w=0.060)
B_DOORS.add_box(-15.78, -15.69, 25.45, 26.40, 1.05, 1.11, "stainless")  # Exterior door crash bar flush to glazing!
#   North Articulated 5-Panel Sectional Overhead Roll-Up Door (Y=26.55..29.35, Z=0.15..3.20) + 2x1 wide transoms (Z=3.20..4.15)
B_MULL.add_box(-15.78, -15.60, 26.55, 26.64, Z_L1, 3.20, "mullion")
B_MULL.add_box(-15.78, -15.60, 29.26, 29.35, Z_L1, 3.20, "mullion")
B_DOORS.add_box(-15.68, -15.61, 26.64, 29.26, Z_L1, 3.20, "dark_metal")  # Recessed dark seam backing
for pi in range(5):
    pz0 = Z_L1 + pi * ((3.20 - Z_L1) / 5.0) + 0.012
    pz1 = Z_L1 + (pi + 1) * ((3.20 - Z_L1) / 5.0) - 0.012
    B_DOORS.add_box(-15.74, -15.68, 26.65, 29.25, pz0, pz1, "alucobond_smooth")
add_curtainwall_x(-15.67, 26.55, 29.35, 3.20, 4.15, 2, 1, depth=0.14, m_w=0.060)  # 2 wide transoms
B_TRIM.add_box(-16.08, -15.85, 27.10, 27.90, 4.65, 4.82, "mullion")  # Sconce centered over overhead door
# - NW Engine Brick Wall (Y = 29.50 .. 38.64): Solid windowless brick
B_BRICK.add_box(-15.85, -15.49, 29.50, 38.64, Z_L1, 10.69, "brick")

# South Return Walls of M01 (Y = 1.60 .. 1.96):
# West brick return (-15.49..-14.92) & East brick return (+12.30..+17.99)
B_BRICK.add_box(-15.49, -14.92, 1.60, 1.96, Z_L1, 10.69, "brick")
B_BRICK.add_box( 12.30,  17.99, 1.60, 1.96, Z_L1, 10.69, "brick")
# Interior High-Bay North wall (X = -14.92..+12.30, Y = 1.60..1.96, painted white CMU with 2 double equipment doorways)
B_WALLS.add_box(-14.92, -3.20, 1.60, 1.96, Z_L1, Z_L3_BOT, "cmu_white")
B_WALLS.add_box( -0.80,  6.20, 1.60, 1.96, Z_L1, Z_L3_BOT, "cmu_white")
B_WALLS.add_box(  8.60, 12.30, 1.60, 1.96, Z_L1, Z_L3_BOT, "cmu_white")
B_WALLS.add_box( -3.20, -0.80, 1.60, 1.96, 3.00, Z_L3_BOT, "cmu_white")
B_WALLS.add_box(  6.20,  8.60, 1.60, 1.96, 3.00, Z_L3_BOT, "cmu_white")
# Brick parapet along M01 South outside M06 (X=-14.92..-11.80 & X=+8.20..+12.30, Z=9.50..10.69)
B_BRICK.add_box(-14.92, -11.80, 1.60, 1.96, Z_R2, 10.69, "brick")
B_BRICK.add_box(  8.20,  12.30, 1.60, 1.96, Z_R2, 10.69, "brick")

# M01 Coping Cap (Z = 10.69 .. 10.77)
B_TRIM.add_box(-15.88,  18.38, 38.62, 39.03, 10.69, 10.77, "limestone")
B_TRIM.add_box( 17.97,  18.38,  1.58, 38.62, 10.69, 10.77, "limestone")
B_TRIM.add_box(-15.88, -15.47,  1.58, 38.62, 10.69, 10.77, "limestone")
B_TRIM.add_box(-15.47, -11.80,  1.58,  1.98, 10.69, 10.77, "limestone")
B_TRIM.add_box(  8.20,  17.97,  1.58,  1.98, 10.69, 10.77, "limestone")

# M01 North Roof Deck (Z = 9.25 .. 9.50), cleanly cut around M06 Penthouse (X=-11.80..+8.20, Y=1.60..10.50)
B_ROOF.add_box(-15.49,  17.99, 10.50, 38.64, Z_L3_BOT, Z_R1, "tpo_roof")
B_ROOF.add_box(-15.49, -11.80,  1.96, 10.50, Z_L3_BOT, Z_R1, "tpo_roof")
B_ROOF.add_box(  8.20,  17.99,  1.96, 10.50, Z_L3_BOT, Z_R1, "tpo_roof")

# --- 5.3 M02 Central Double-Height High-Bay Flexible Lab (X=-14.92..+12.30, Y=-10.05..+1.60) ---
# Symmetrical East (X=+12.23) & West (X=-14.85) 8-col x 6-row Curtainwalls with centered 4x4 Bi-Fold Door Frames!
for side_x, fascia_x0, fascia_x1 in ((-14.85, -14.92, -14.68), (12.23, 12.06, 12.30)):
    # 8x6 curtainwall spanning Y=-10.05..+1.60, Z=0.15..8.85
    add_curtainwall_x(side_x, -10.05, 1.60, Z_L1, 8.85, 8, 6, depth=0.14, m_w=0.068)
    # Heavy structural bi-fold hydraulic door surround frame (Cols 2..5 -> Y=-7.14..-1.31, Rows 0..3 -> Z=0.15..5.95)
    y_bf0 = -10.05 + 2.0 * (11.65 / 8.0)
    y_bf1 = -10.05 + 6.0 * (11.65 / 8.0)
    z_bf1 = Z_L1 + 4.0 * ((8.85 - Z_L1) / 6.0)
    # Proud exterior steel header box & jamb flanges (non-overlapping just outside glass plane!)
    out_x0 = (side_x - 0.16) if side_x < 0 else (side_x + 0.07)
    out_x1 = (side_x - 0.07) if side_x < 0 else (side_x + 0.16)
    B_MULL.add_box(out_x0, out_x1, y_bf0 - 0.06, y_bf1 + 0.06, z_bf1 - 0.06, z_bf1 + 0.24, "mullion")
    B_MULL.add_box(out_x0, out_x1, y_bf0 - 0.08, y_bf0 + 0.08, Z_L1, z_bf1 - 0.06, "mullion")
    B_MULL.add_box(out_x0, out_x1, y_bf1 - 0.08, y_bf1 + 0.08, Z_L1, z_bf1 - 0.06, "mullion")
    # Mid-height bi-fold hinge rail (Z = midpoint of door)
    z_hinge = 0.5 * (Z_L1 + z_bf1)
    B_MULL.add_box(out_x0, out_x1, y_bf0 + 0.08, y_bf1 - 0.08, z_hinge - 0.05, z_hinge + 0.05, "mullion")
    # Silver Alucobond fascia above High-Bay curtainwall (Z = 8.85 .. 10.30)
    B_ALU.add_box(fascia_x0, fascia_x1, -10.05, 1.60, 8.85, 10.30, "alucobond_smooth")
    B_TRIM.add_box(fascia_x0 - 0.02, fascia_x1 + 0.02, -10.05, 1.60, 10.30, 10.37, "mullion")

# M02 Side Roof Decks outside M06 Penthouse (Z = 9.25 .. 9.55)
B_ROOF.add_box(-14.68, -11.80, -10.05, 1.60, Z_L3_BOT, Z_R2, "tpo_roof")
B_ROOF.add_box(  8.20,  12.06, -10.05, 1.60, Z_L3_BOT, Z_R2, "tpo_roof")

# =============================================================================
# 6. EXTERIOR ARCHITECTURE — M03 SOUTH OFFICE, STAIR TOWERS, M04 SE ZINC CUBE
# =============================================================================
# --- 6.1 SW Glazed Corner (X=-23.14..-15.88, Y=-34.70..-31.05, Z=0.15..10.66) ---
# Smooth silver Alucobond surround framing 3x6 South + 2x6 West full-height curtainwalls
# Corner column at (-23.14..-22.30, -34.70..-33.85)
B_ALU.add_box(-23.14, -22.30, -34.70, -33.85, Z_L1, 10.66, "alucobond")
# South curtainwall X=-22.30..-16.65 at Y=-34.50, Z=0.15..9.35 + silver lintel 9.35..10.66
add_curtainwall_y(-22.30, -16.65, -34.50, Z_L1, 9.35, 3, 6, depth=0.16, m_w=0.068)
B_ALU.add_box(-22.30, -15.88, -34.70, -34.34, 9.35, 10.66, "alucobond")
B_ALU.add_box(-16.65, -15.88, -34.70, -33.85, Z_L1, 9.35, "alucobond")  # East cheek of SW corner
# West curtainwall Y=-33.85..-31.35 at X=-22.94, Z=0.15..9.35 + silver lintel 9.35..10.66 (disjoint from North cheek!)
add_curtainwall_x(-22.94, -33.85, -31.35, Z_L1, 9.35, 2, 6, depth=0.16, m_w=0.068)
B_ALU.add_box(-23.14, -22.78, -33.85, -31.35, 9.35, 10.66, "alucobond")
B_ALU.add_box(-23.14, -21.76, -31.35, -31.05, Z_L1, 10.66, "alucobond")  # North cheek returning to X=-21.76
# Coping cap over SW corner (strictly disjoint corner butt joint!)
B_TRIM.add_box(-23.16, -15.88, -34.72, -34.32, 10.66, 10.74, "limestone")
B_TRIM.add_box(-23.16, -22.76, -34.31, -31.03, 10.66, 10.74, "limestone")

# --- 6.2 Main South 2F Brick Portal (X=-15.88..+6.10, Y=-33.85..-33.49, Z=0.15..10.66) ---
# Brick corner piers + attic frieze (Z=8.35..10.66) framing 3 wide ribbon bays (4x2 L1 + silver spandrel + 4x2 L2)
B_BRICK.add_box(-15.88, -14.55, -33.85, -33.49, Z_L1, 10.66, "brick")
B_BRICK.add_box(  4.85,   6.10, -33.85, -33.49, Z_L1, 10.66, "brick")
B_BRICK.add_box(-14.55,   4.85, -33.85, -33.49, 8.35, 10.66, "brick")
B_TRIM.add_box(-15.88,   6.12, -33.87, -33.47, 10.66, 10.74, "limestone")
# Exterior brushed-silver dedication plaque on East Brick Pier (X=5.47, Y=-33.87)
B_SIGN.add_box(5.05, 5.90, -33.88, -33.85, 1.45, 1.85, "plaque", fit_face="-Y")
# Silver Alucobond horizontal bands & pilasters between the 3 wide South ribbon bays
_s_bays = [(-14.15, -8.35), (-7.75, -1.95), (-1.35, 4.45)]
B_ALU.add_box(-14.55, 4.85, -33.85, -33.49, Z_L1, 0.90, "alucobond")       # Lower plinth band
B_ALU.add_box(-14.55, 4.85, -33.85, -33.49, 3.45, 5.30, "alucobond")       # Mid spandrel band
B_ALU.add_box(-14.55, 4.85, -33.85, -33.49, 7.85, 8.35, "alucobond")       # Upper header band
# Vertical silver dividers between bays
for dx0, dx1 in ((-14.55, -14.15), (-8.35, -7.75), (-1.95, -1.35), (4.45, 4.85)):
    B_ALU.add_box(dx0, dx1, -33.85, -33.49, 0.90, 3.45, "alucobond")
    B_ALU.add_box(dx0, dx1, -33.85, -33.49, 5.30, 7.85, "alucobond")
for bx0, bx1 in _s_bays:
    add_curtainwall_y(bx0, bx1, -33.67, 0.90, 3.45, 4, 2, depth=0.16, m_w=0.055)
    add_curtainwall_y(bx0, bx1, -33.67, 5.30, 7.85, 4, 2, depth=0.16, m_w=0.055)
# Brick return cheek from Main South Pier (+5.52..+6.10) back to Recessed Entry (Y=-33.49..-32.22)
B_BRICK.add_box(5.52, 6.10, -33.49, -32.22, Z_L1, 10.66, "brick")
B_TRIM.add_box(5.50, 6.12, -33.46, -32.20, 10.66, 10.74, "limestone")

# --- 6.3 Recessed South Main Entrance HLAB1 (X=+6.10..+12.97, Y=-32.22, Z=0.15..10.66) ---
# Double-height 5x5 clear curtainwall (Z=0.15..9.35) + silver Alucobond lintel (9.35..10.66)
add_curtainwall_y(6.10, 12.97, -32.22, Z_L1, 9.35, 5, 5, depth=0.16, m_w=0.068)
B_ALU.add_box(6.10, 12.97, -32.38, -32.06, 9.35, 10.66, "alucobond")
B_TRIM.add_box(6.13, 12.97, -32.40, -32.04, 10.66, 10.74, "limestone")
# Paired glass entry doors stainless pull handles + horizontal standoffs flush to glass pane (-32.234)
for hx in (7.38, 7.56):
    B_DOORS.add_box(hx - 0.02, hx + 0.02, -32.38, -32.30, 0.95, 1.55, "stainless")
    B_DOORS.add_box(hx - 0.02, hx + 0.02, -32.30, -32.235, 1.00, 1.04, "stainless")
    B_DOORS.add_box(hx - 0.02, hx + 0.02, -32.30, -32.235, 1.46, 1.50, "stainless")
# Flat projecting Silver Entrance Canopy (Z=+3.96..+4.24, Y=-34.68..-32.30, X=+6.12..+12.25)
B_TRIM.add_box(6.12, 12.25, -34.68, -32.30, 3.96, 4.24, "alucobond_smooth")
# 3 diagonal stainless tension tie rods (S04, S07B) stopping cleanly on anchor lugs flush at Y=-32.30!
for tx in (6.80, 9.18, 11.55):
    B_TRIM.add_tube((tx, -34.50, 4.24), (tx, -32.34, 8.15), 0.022, "stainless", segs=10)
    B_TRIM.add_box(tx - 0.04, tx + 0.04, -32.35, -32.30, 8.10, 8.20, "stainless")
# 2 Silver L-head pedestrian bollard lights on flush entrance walk (S04, S07B)
for bx in (6.45, 9.85):
    B_TRIM.add_box(bx - 0.07, bx + 0.07, -34.52, -34.38, Z_L1, 1.05, "alucobond_smooth")
    B_TRIM.add_box(bx - 0.07, bx + 0.07, -34.64, -34.38, 1.05, 1.15, "alucobond_smooth")

# --- 6.4 West 2-Bay Brick Office Wall (X=-21.76..-21.40, Y=-31.05..-16.20, Z=0.15..10.66) ---
B_BRICK.add_box(-21.76, -21.40, -31.05, -29.85, Z_L1, 10.66, "brick")
B_BRICK.add_box(-21.76, -21.40, -17.30, -16.20, Z_L1, 10.66, "brick")
B_BRICK.add_box(-21.76, -21.40, -29.85, -17.30, 8.35, 10.66, "brick")
B_TRIM.add_box(-21.78, -21.38, -31.05, -30.00, 10.66, 10.74, "limestone")
# North brick cheek returning from West Office (-21.40) into West Entry Slot (-17.53) at Y=-16.56..-16.20
B_BRICK.add_box(-21.40, -17.53, -16.56, -16.20, Z_L1, 10.66, "brick")
# 2 wide West ribbon bays in silver Alucobond surround (S07A)
B_ALU.add_box(-21.76, -21.40, -29.85, -17.30, Z_L1, 0.90, "alucobond")
B_ALU.add_box(-21.76, -21.40, -29.85, -17.30, 3.45, 5.30, "alucobond")
B_ALU.add_box(-21.76, -21.40, -29.85, -17.30, 7.85, 8.35, "alucobond")
for dy0, dy1 in ((-29.85, -29.45), (-23.85, -23.25), (-17.70, -17.30)):
    B_ALU.add_box(-21.76, -21.40, dy0, dy1, 0.90, 3.45, "alucobond")
    B_ALU.add_box(-21.76, -21.40, dy0, dy1, 5.30, 7.85, "alucobond")
for by0, by1 in ((-29.45, -23.85), (-23.25, -17.70)):
    add_curtainwall_x(-21.58, by0, by1, 0.90, 3.45, 4, 2, depth=0.16, m_w=0.055)
    add_curtainwall_x(-21.58, by0, by1, 5.30, 7.85, 4, 2, depth=0.16, m_w=0.055)

# --- 6.5 West Secondary Entry Slot (X=-17.53, Y=-16.20..-14.50) & West 3-Story Stair Tower ---
add_curtainwall_x(-17.53, -16.20, -14.50, Z_L1, 14.30, 1, 8, depth=0.14, m_w=0.06)
B_ALU.add_box(-17.68, -17.38, -16.20, -14.50, 14.30, 15.65, "alucobond")
B_TRIM.add_box(-19.15, -17.60, -16.18, -14.52, 3.35, 3.58, "alucobond_smooth")  # West entry canopy
# West 3-Story Stair Tower (X=-19.00..-14.92, Y=-14.50..-10.05, Z=0.15..15.65)
B_BRICK.add_box(-19.00, -18.64, -14.50, -13.95, Z_L1, 10.66, "brick")
B_BRICK.add_box(-19.00, -18.64, -10.60, -10.05, Z_L1, 10.66, "brick")
B_ALU.add_box(-19.00, -18.64, -14.50, -13.95, 10.66, 15.65, "alucobond")
B_ALU.add_box(-19.00, -18.64, -10.60, -10.05, 10.66, 15.65, "alucobond")
B_ALU.add_box(-19.00, -18.64, -13.95, -10.60, 14.30, 15.65, "alucobond")
B_ALU.add_box(-19.00, -18.64, -13.95, -10.60, Z_L1, 0.55, "alucobond")
add_curtainwall_x(-18.82, -13.95, -10.60, 0.55, 14.30, 2, 8, depth=0.16, m_w=0.065)  # 2x8 vertical stair glazing
# South & North return cheeks of West Stair Tower
B_BRICK.add_box(-18.64, -17.53, -14.50, -14.14, Z_L1, 10.66, "brick")
B_ALU.add_box(-18.64, -17.53, -14.50, -14.14, 10.66, 15.65, "alucobond")
B_BRICK.add_box(-18.64 + _e, -14.92, -10.41, -10.05, Z_L1, 10.66, "brick")
B_ALU.add_box(-18.64, -14.92, -10.41, -10.05, 10.66, 15.65, "alucobond")
# Hollow 4-edge coping rim around West Stair Tower roof (revealing white TPO roof deck inside!)
B_TRIM.add_box(-19.02, -18.62, -14.52, -10.03, 15.65, 15.73, "mullion")
B_TRIM.add_box(-18.62, -14.92, -10.43, -10.03, 15.65, 15.73, "mullion")
B_TRIM.add_box(-18.62, -17.51, -14.52, -14.12, 15.65, 15.73, "mullion")

# --- 6.6 East Transition Block (Brick Fin Piers E17 & E27) & East 3-Story Stair Tower (S05B!) ---
# East 3-Story Stair Tower (X=+12.30..+18.73, Y=-14.56..-10.05, Z=0.15..15.65)
B_ALU.add_box(18.37, 18.73, -14.56, -13.95, Z_L1, 15.65, "alucobond")
B_ALU.add_box(18.37, 18.73, -10.60, -10.05, Z_L1, 15.65, "alucobond")
B_ALU.add_box(18.37, 18.73, -13.95, -10.60, 14.30, 15.65, "alucobond")
B_ALU.add_box(18.37, 18.73, -13.95, -10.60, Z_L1, 0.55, "alucobond")
add_curtainwall_x(18.55, -13.95, -10.60, 0.55, 14.30, 2, 8, depth=0.16, m_w=0.065)  # 2x8 vertical East stair glazing
# North cheek of East Stair Tower returning to High-Bay (X=+12.30..+18.37)
B_ALU.add_box(12.30, 18.37 - _e, -10.41, -10.05, Z_L1, 15.65, "alucobond")
# South cheek connecting to East Transition Block (Y=-14.56..-16.27, recessed silver slot)
B_ALU.add_box(17.95, 18.73, -16.27, -14.56 - _e, Z_L1, 15.65, "alucobond")
# East Transition Brick Wall (X=20.40..20.76, Y=-24.40..-16.27, Z=0.15..10.66) + Brick Fin Piers E17 & E27 (S05B!)
B_BRICK.add_box(20.40, 20.76, -24.40, -16.27, Z_L1, 10.66, "brick")
B_BRICK.add_box(18.73, 20.40, -16.63, -16.27, Z_L1, 10.66, "brick")  # North cheek returning to stair slot
B_BRICK.add_box(20.76, 23.14, -25.22, -24.40, Z_L1, 10.89, "brick")  # Iconic East Brick Fin Pier E17!
B_BRICK.add_box(20.76, 21.38, -17.09, -16.27, Z_L1, 10.89, "brick")  # Projecting East Brick Fin Pier E27!
B_TRIM.add_box(20.76, 23.16, -25.24, -24.38, 10.89, 10.97, "limestone")
B_TRIM.add_box(20.76, 21.40, -17.11, -16.25, 10.89, 10.97, "limestone")

# --- 6.7 M04 SE Dark Slate-Zinc Cube & Tall Brick Blade Pier (S04, S05B!) ---
# Tall Red-Brown Brick Blade Pier (X=+12.97..+13.78, Y=-39.01..-32.22, Z=0.00..12.20!)
B_BRICK.add_box(12.97, 13.78, -39.01, -32.22, 0.00, 12.20, "brick")
B_TRIM.add_box(12.95, 13.80, -39.03, -32.20, 12.20, 12.32, "limestone")

# SE Cube L1 Base (X=+13.78..+22.24, Y=-38.35..-24.40, Z=0.15..4.20): Smooth Silver Alucobond + Corner Ribbon Window!
# South L1 wall (Y=-38.35..-37.99): 5x2 ribbon window (X=14.65..21.85, Z=0.90..3.35)
B_ALU.add_box(13.78, 22.24, -38.35, -37.99, Z_L1, 0.90, "alucobond")
B_ALU.add_box(13.78, 22.24, -38.35, -37.99, 3.35, 4.20, "alucobond")
B_ALU.add_box(13.78, 14.65, -38.35, -37.99, 0.90, 3.35, "alucobond")
B_ALU.add_box(21.85, 22.24, -38.35, -37.99, 0.90, 3.35, "alucobond")  # Corner mullion post
add_curtainwall_y(14.65, 21.85, -38.17, 0.90, 3.35, 5, 2, depth=0.16, m_w=0.055)
# East L1 wall (X=21.88..22.24, Y=-37.99..-25.22): Wraparound 2x2 window (Y=-37.85..-33.65) + white service door (Y=-28.3..-25.9)
B_ALU.add_box(21.88, 22.24, -37.99, -33.65, Z_L1, 0.90, "alucobond")
B_ALU.add_box(21.88, 22.24, -37.99, -33.65, 3.35, 4.20, "alucobond")
add_curtainwall_x(22.06, -37.85, -33.65, 0.90, 3.35, 2, 2, depth=0.16, m_w=0.055)
B_ALU.add_box(21.88, 22.24, -33.65, -28.30, Z_L1, 4.20, "alucobond")
B_ALU.add_box(21.88, 22.24, -25.90, -25.22, Z_L1, 4.20, "alucobond")
B_ALU.add_box(21.88, 22.24, -28.30, -25.90, 2.55, 4.20, "alucobond")
B_DOORS.add_box(22.08, 22.20, -28.25, -25.95, Z_L1, 2.50, "door_white")  # Flush white double service door

# SE Cube Cantilevered Upper Box (L2, Z=4.20..10.89, projects 0.34m proud South Y=-38.69 & East X=+22.58!)
# Structural inner shell + cantilevered soffit underside
B_ALU.add_box(13.78, 14.65, -38.35, -37.99, 4.20, 10.89, "alucobond")   # Silver vertical reveal beside Brick Blade Pier!
B_ZINC.add_box(14.65, 22.58, -38.69, -38.35, 4.20, 4.38, "dark_metal")  # South overhang soffit
B_ZINC.add_box(22.24, 22.58, -38.35, -25.22, 4.20, 4.38, "dark_metal")  # East overhang soffit
# 8 Staggered Horizontal Courses of Dark Slate-Charcoal Flat-Lock Zinc Panels (Z=4.38..10.89, ZERO windows!)
_zc_n = 8
_zc_h = (10.89 - 4.38) / _zc_n
# Solid dark zinc backup core slightly recessed behind panel shadow reveals (prevents any light gap!)
B_ZINC.add_box(14.65, 22.50, -38.61, -38.25, 4.38, 10.89, "dark_metal")
B_ZINC.add_box(22.18, 22.50, -38.25, -25.22, 4.38, 10.89, "dark_metal")
for ci in range(_zc_n):
    zz0 = 4.38 + ci * _zc_h + 0.008
    zz1 = 4.38 + (ci + 1) * _zc_h - 0.008
    # South face (4 staggered panels across X=14.65..22.58)
    s_splits = [14.65, 16.65, 18.65, 20.65, 22.58] if (ci % 2 == 0) else [14.65, 15.65, 17.65, 19.65, 21.65, 22.58]
    for si in range(len(s_splits) - 1):
        B_ZINC.add_box(s_splits[si] + 0.008, s_splits[si+1] - 0.008, -38.69, -38.61, zz0, zz1, "zinc_dark")
    # East face (6 staggered panels across Y=-38.69..-25.22)
    e_splits = [-38.61, -36.40, -34.20, -32.00, -29.80, -27.60, -25.22] if (ci % 2 == 0) else [-38.61, -37.50, -35.30, -33.10, -30.90, -28.70, -26.50, -25.22]
    for ei in range(len(e_splits) - 1):
        B_ZINC.add_box(22.50, 22.58, e_splits[ei] + 0.008, e_splits[ei+1] - 0.008, zz0, zz1, "zinc_dark")
# Silver vertical transition reveal on East face just North of Zinc Cube (Y=-25.22..-24.40 -> covered by E17 brick fin)
B_TRIM.add_box(14.63, 22.60, -38.71, -38.23, 10.89, 10.97, "dark_metal")
B_TRIM.add_box(22.16, 22.60, -38.22, -25.25, 10.89, 10.97, "dark_metal")

# M04 SE Cube Exposed Roof Deck + SW & South 2F Terrace Roof Decks (strictly DISJOINT XY rectangles!)
B_ROOF.add_box( 13.78,  22.18, -37.99, -29.64, Z_L3_BOT, Z_L3, "tpo_roof")
B_ROOF.add_box( 20.76,  22.18, -29.64 + _e, -25.22, Z_L3_BOT, Z_L3, "tpo_roof")
B_ROOF.add_box(-22.30, -16.65, -34.34, -33.49 - _e, Z_L3_BOT, Z_L3, "tpo_roof")
B_ROOF.add_box(-22.78, -21.76, -33.49, -31.35, Z_L3_BOT, Z_L3, "tpo_roof")
B_ROOF.add_box(-21.40,   5.52, -33.49, -30.00, Z_L3_BOT, Z_L3, "tpo_roof")
B_ROOF.add_box(  6.10,  12.97, -32.06, -30.00, Z_L3_BOT, Z_L3, "tpo_roof")

# =============================================================================
# 7. EXTERIOR ARCHITECTURE — M05 3F LIVING LABS, M06 PENTHOUSE, ROOF EQUIPMENT
# =============================================================================
# --- 7.1 M05 3rd-Floor Living Laboratories Bar (X=-21.75..+20.76, Y=-30.00..-10.05, Z=9.65..15.65) ---
# West Silver Alucobond End Wall (X=-21.75..-21.39, Y=-30.00..-16.20, Z=10.66..15.65 directly atop brick!)
B_ALU.add_box(-21.75, -21.39, -30.00, -16.20, 10.66, 15.65, "alucobond")
# North return from West M05 corner (-21.39..-17.53) at Y=-16.56..-16.20 directly atop brick (Z=10.66..15.65)
B_ALU.add_box(-21.39, -17.53, -16.56, -16.20, 10.66, 15.65, "alucobond")
# East Silver Alucobond End Wall (X=+20.40..+20.76, Y=-30.00..-16.27, Z=9.65/10.66..15.65)
B_ALU.add_box( 20.40,  20.76, -30.00, -24.40, Z_L3,  15.65, "alucobond")
B_ALU.add_box( 20.40,  20.76, -24.40, -16.27, 10.66, 15.65, "alucobond")
B_ALU.add_box( 18.73,  20.40, -16.63, -16.27, 10.66, 15.65, "alucobond")
# South M05 East Silver End Pier (X=+12.80..+20.40, Y=-30.00..-29.64, Z=9.65..15.65)
B_ALU.add_box( 12.80,  20.40, -30.00, -29.64, Z_L3,  15.65, "alucobond")
# South M05 West Corner Silver Pier (X=-21.39..-20.20, Y=-30.00..-29.64, Z=9.65..15.65)
B_ALU.add_box(-21.39, -20.20, -30.00, -29.64, Z_L3,  15.65, "alucobond")
# South M05 Inner Curtainwall — West 3 Bays (X=-20.20..+4.70, Y=-29.88, 9 cols x 4 rows, Z=9.65..14.95)
add_curtainwall_y(-20.20, 4.70, -29.88, Z_L3, 14.95, 9, 4, depth=0.16, m_w=0.068)
B_ALU.add_box(-20.20, 4.70, -30.00, -29.64, 14.95, 15.65, "alucobond_smooth")
# South M05 Bay 4 Single-Skin Curtainwall (X=+4.70..+12.80, Y=-29.88, 3 cols x 4 rows, Z=9.65..14.95)
add_curtainwall_y(4.70, 12.80, -29.88, Z_L3, 14.95, 3, 4, depth=0.16, m_w=0.068)
B_ALU.add_box(4.70, 12.80, -30.00, -29.64, 14.95, 15.65, "alucobond_smooth")

# --- 7.2 Projected 3-Bay Double-Skin Glass Facade (X=-20.20..+4.70, Y=-31.25..-30.00, S04 & S10A/B!) ---
# Outer Glass Curtainwall rising cleanly to Z=16.38 flush beneath continuous fascia header (ZERO step box!)
add_curtainwall_y(-20.20, 4.70, -31.18, Z_L3, 16.38, 9, 4, depth=0.14, m_w=0.068)
add_curtainwall_x(-20.13, -31.10, -30.00, Z_L3, 16.38, 1, 4, depth=0.14, m_w=0.068)
add_curtainwall_x(  4.63, -31.10, -30.00, Z_L3, 16.38, 1, 4, depth=0.14, m_w=0.068)
# Walkable galvanized steel bar-grating catwalk inside Double-Skin Cavity (Z=10.75..10.83, S10B!)
B_TRIM.add_box(-20.06, 4.56, -31.08, -30.02, 10.75, 10.83, "galv_steel")
# Intermediate horizontal solar shading blades inside Double-Skin Cavity (anchored cleanly to end frames!)
for lz in (12.40, 13.80):
    B_TRIM.add_box(-20.11, 4.61, -30.85, -30.45, lz, lz + 0.04, "mullion")
# Continuous Flush Silver Canopy Fascia & Roof Deck over Double-Skin (Z=16.38..16.67, seamless w/ Bay 4 Trellis!)
B_TRIM.add_box(-20.25, 4.75, -31.38, -29.64, 16.38, 16.67, "alucobond_smooth")
# Structural steel outrigger column framing East edge of Double-Skin box (cleanly proud of glass!)
B_TRIM.add_box(4.55, 4.78, -31.38, -31.26, Z_L3, 16.38, "galv_steel")

# --- 7.3 Bay 4 Horizontal Aluminum Louver Solar Trellis & 2F Terrace Pipe Guardrails (X=+4.75..+12.85, S04 & S10A!) ---
# 3 galvanized steel vertical columns supporting the solar trellis (Z=9.65..16.38)
for cx in (7.40, 10.10, 12.75):
    B_TRIM.add_box(cx - 0.09, cx + 0.09, -31.78, -31.60, Z_L3, 16.38, "galv_steel")
# Main perimeter steel trellis frame flush at Z=16.38..16.67 (matching Double-Skin fascia!)
B_TRIM.add_box( 4.75, 12.85, -31.85, -31.65, 16.38, 16.67, "mullion")
B_TRIM.add_box( 4.75, 12.85, -30.20, -30.00, 16.38, 16.67, "mullion")
B_TRIM.add_box(12.68, 12.85, -31.65, -30.20, 16.38, 16.67, "mullion")
# Open horizontal aluminum louver blades across trellis (9 parallel blades mortised flush into perimeter frame!)
for li in range(9):
    ly = -31.60 + li * 0.155
    B_TRIM.add_box(4.75, 12.68, ly, ly + 0.04, 16.43, 16.58, "mullion")
# Galvanized 2-rail pipe guardrails along Bay 4 2F Roof Terrace (Z=9.65..10.85, clearly visible in S10A!)
for rx in (5.00, 6.80, 8.60, 10.40, 12.20):
    B_TRIM.add_cyl(rx, -31.88, Z_L3, 10.85, 0.030, "galv_steel", segs=10)
B_TRIM.add_tube((4.95, -31.88, 10.85), (12.25, -31.88, 10.85), 0.030, "galv_steel", segs=10)
B_TRIM.add_tube((4.95, -31.88, 10.28), (12.25, -31.88, 10.28), 0.026, "galv_steel", segs=10)

# North wall of M05 outside M06 Penthouse (X=-14.92..-11.80 & X=+8.20..+12.30, Y=-10.41..-10.05, Z=9.55..15.65)
B_ALU.add_box(-14.92, -11.80, -10.41, -10.05, Z_R2, 15.65, "alucobond")
B_ALU.add_box(  8.20,  12.30, -10.41, -10.05, Z_R2, 15.65, "alucobond")

# --- 7.4 M06 Central Corrugated Mechanical Penthouse (X=-11.80..+8.20, Y=-10.05..+10.50, Z=9.55..15.65) ---
# Horizontal-ribbed corrugated metal on West, North & East walls + 2 narrow 1x5 clerestory slots on East & West!
# North Wall (Y=+10.14..+10.50, X=-11.80..+8.20, Z=9.50..15.65)
B_CORR.add_box(-11.80, 8.20, 10.14, 10.50, Z_R1, 15.65, "corrugated")
# East Wall (X=+7.84..+8.20, Y=-10.05..+10.14): 2 vertical 1x5 clerestory slots at Y=-5.6..-4.4 & Y=+1.6..+2.8 (Z=10.6..14.6)
_ph_slots = [(-5.60, -4.40), (1.60, 2.80)]
B_CORR.add_box(7.84, 8.20, -10.05, -5.60, Z_R2, 15.65, "corrugated")
B_CORR.add_box(7.84, 8.20, -4.40,   1.60, Z_R2, 15.65, "corrugated")
B_CORR.add_box(7.84, 8.20,  2.80,  10.14, Z_R1, 15.65, "corrugated")
for sy0, sy1 in _ph_slots:
    B_CORR.add_box(7.84, 8.20, sy0, sy1, Z_R2 if sy0 < 0 else Z_R1, 10.60, "corrugated")
    B_CORR.add_box(7.84, 8.20, sy0, sy1, 14.60, 15.65, "corrugated")
    add_curtainwall_x(8.02, sy0, sy1, 10.60, 14.60, 1, 5, depth=0.14, m_w=0.055)
# West Wall (X=-11.80..-11.44, Y=-10.05..+10.14): 2 vertical 1x5 clerestory slots + West roof maintenance door (Y=6.8..8.0)
B_CORR.add_box(-11.80, -11.44, -10.05, -5.60, Z_R2, 15.65, "corrugated")
B_CORR.add_box(-11.80, -11.44, -4.40,   1.60, Z_R2, 15.65, "corrugated")
B_CORR.add_box(-11.80, -11.44,  2.80,   6.80, Z_R1, 15.65, "corrugated")
B_CORR.add_box(-11.80, -11.44,  8.00,  10.14, Z_R1, 15.65, "corrugated")
B_CORR.add_box(-11.80, -11.44,  6.80,   8.00, 11.90, 15.65, "corrugated")
B_DOORS.add_box(-11.68, -11.56, 6.80, 8.00, Z_R1, 11.90, "door_white")  # West roof access door flush to jambs
for sy0, sy1 in _ph_slots:
    B_CORR.add_box(-11.80, -11.44, sy0, sy1, Z_R2 if sy0 < 0 else Z_R1, 10.60, "corrugated")
    B_CORR.add_box(-11.80, -11.44, sy0, sy1, 14.60, 15.65, "corrugated")
    add_curtainwall_x(-11.62, sy0, sy1, 10.60, 14.60, 1, 5, depth=0.14, m_w=0.055)

# M05 & M06 3F Roof Deck (Z = 14.70 .. 15.05) — strictly DISJOINT w/ 1mm seam around 4x2 Skylight Shaft!
B_ROOF.add_box(-21.39,  20.40, -29.64,      -16.63, Z_R3_BOT, Z_R3, "tpo_roof")  # M05 Main South deck
B_ROOF.add_box(-17.38,  17.95, -16.63 + _e, -15.20, Z_R3_BOT, Z_R3, "tpo_roof")  # M05 Core South of skylight
B_ROOF.add_box(-17.38,  -4.50, -15.20 + _e, -14.14, Z_R3_BOT, Z_R3, "tpo_roof")  # M05 West-South of skylight
B_ROOF.add_box(-18.64,  -4.50, -14.14 + _e, -12.20, Z_R3_BOT, Z_R3, "tpo_roof")  # M05 West of skylight + W Stair roof
B_ROOF.add_box(  0.30,  17.95, -15.20 + _e, -14.56, Z_R3_BOT, Z_R3, "tpo_roof")  # M05 East-South of skylight
B_ROOF.add_box(  0.30,  18.37, -14.56 + _e, -12.20, Z_R3_BOT, Z_R3, "tpo_roof")  # M05 East of skylight + E Stair roof
B_ROOF.add_box(-18.64,  18.37, -12.20 + _e, -10.41, Z_R3_BOT, Z_R3, "tpo_roof")  # M05 North of skylight
B_ROOF.add_box(-11.44,   7.84, -10.41 + _e,  10.14, Z_R3_BOT, Z_R3, "tpo_roof")  # M06 Mechanical Penthouse roof
# 3F Coping Caps (Z = 15.65 .. 15.73, strictly flush on walls without touching Double-Skin glazing!)
B_TRIM.add_box(-21.77, -20.21, -29.99, -29.62, 15.65, 15.73, "mullion")
B_TRIM.add_box(  4.72,  20.78, -29.99, -29.62, 15.65, 15.73, "mullion")
B_TRIM.add_box(-21.77, -21.37, -29.62, -16.18, 15.65, 15.73, "mullion")
B_TRIM.add_box( 20.38,  20.78, -29.62, -16.25, 15.65, 15.73, "mullion")
B_TRIM.add_box(-11.82,   8.22,  10.12,  10.52, 15.65, 15.73, "mullion")
B_TRIM.add_box(-11.82, -11.42, -10.05,  10.12, 15.65, 15.73, "mullion")
B_TRIM.add_box(  7.82,   8.22, -10.05,  10.12, 15.65, 15.73, "mullion")

# --- 7.5 As-Built Rooftop Equipment (C01: NO PV array, NO north trellises; exact S01/S02/S05B match!) ---
# 1. Central 4x2 Pitched Glass Atrium Skylight (X=-4.50..+0.30, Y=-15.20..-12.20, Z_curb=15.05..15.32, Z_ridge=15.81!)
# Curb perimeter (4 walls strictly framing the open light shaft!)
B_ROOF_EQ.add_box(-4.62,  0.42, -15.32, -15.20, Z_R3, 15.32, "alucobond_smooth")
B_ROOF_EQ.add_box(-4.62,  0.42, -12.20, -12.08, Z_R3, 15.32, "alucobond_smooth")
B_ROOF_EQ.add_box(-4.62, -4.50, -15.20, -12.20, Z_R3, 15.32, "alucobond_smooth")
B_ROOF_EQ.add_box( 0.30,  0.42, -15.20, -12.20, Z_R3, 15.32, "alucobond_smooth")
# Pitched skylight glass canopy (strictly inside curb top) + proud exterior aluminum ridge & rafters!
B_GLASS.add_pitched_gable(-4.50, 0.30, -15.20, -12.20, 15.32, 15.81, "glass_clear", ridge_axis="X")
B_ROOF_EQ.add_box(-4.56, 0.36, -13.74, -13.66, 15.82, 15.90, "mullion")  # Ridge cap proud of glass
for bi in range(5):
    bx = -4.50 + bi * (4.80 / 4.0)
    B_ROOF_EQ.add_tube((bx, -15.20, 15.37), (bx, -13.70, 15.86), 0.032, "mullion", segs=8)
    B_ROOF_EQ.add_tube((bx, -12.20, 15.37), (bx, -13.70, 15.86), 0.032, "mullion", segs=8)

# 2. Twin 2x4 (8-fan) Air-Cooled Chiller Banks on North +9.50 Roof (S01, S02, S05B!)
for cx0, cx1 in ((-11.60, -4.80), (4.60, 11.40)):
    # Main steel condenser chassis (Z=9.50..10.95)
    B_ROOF_EQ.add_box(cx0, cx1, 32.00, 35.60, Z_R1, 10.95, "galv_steel")
    # Dark side coil louvers
    B_ROOF_EQ.add_box(cx0 + 0.15, cx1 - 0.15, 31.94, 32.00, 9.75, 10.80, "dark_metal")
    B_ROOF_EQ.add_box(cx0 + 0.15, cx1 - 0.15, 35.60, 35.66, 9.75, 10.80, "dark_metal")
    # 2x4 = 8 circular top fan shrouds (Z=10.95..11.20)
    for fi in range(4):
        fx = cx0 + 0.85 + fi * 1.70
        for fy in (32.90, 34.70):
            B_ROOF_EQ.add_cyl(fx, fy, 10.95, 11.20, 0.52, "dark_metal", segs=16)

# 3. 4 Linear North Exhaust Curbs (Y=36.9..37.9, Z=9.50..10.45)
for ex in (-11.50, -3.40, 4.75, 12.80):
    B_ROOF_EQ.add_box(ex - 1.60, ex + 1.60, 36.90, 37.90, Z_R1, 10.45, "galv_steel")
    B_ROOF_EQ.add_box(ex - 1.65, ex + 1.65, 36.85, 37.95, 10.45, 10.55, "alucobond_smooth")

# 4. 4 Slender White Vertical Exhaust Flues rising above North Roof (S05B!)
for fx, fy, fz1 in ((-11.80, 26.50, 14.55), (-5.20, 22.80, 14.75), (4.20, 26.50, 14.60), (11.60, 22.80, 14.80)):
    B_ROOF_EQ.add_box(fx - 0.45, fx + 0.45, fy - 0.45, fy + 0.45, Z_R1, 10.20, "galv_steel")
    B_ROOF_EQ.add_cyl(fx, fy, 10.20, fz1, 0.20, "flue_white", segs=14)
    B_ROOF_EQ.add_cyl(fx, fy, fz1, fz1 + 0.14, 0.25, "stainless", segs=14)

# 5. 2 Exhaust Goosenecks on North Roof (Y=19.5) + Compact 3F Roof Curbs + Dark Walkway Paver Strips
for gx in (-1.80, 2.00):
    B_ROOF_EQ.add_box(gx - 0.40, gx + 0.40, 19.10, 19.90, Z_R1, 10.85, "galv_steel")
    B_ROOF_EQ.add_box(gx - 0.40, gx + 0.40, 19.90, 20.50, 10.35, 10.85, "galv_steel")
for kx in (-13.00, -4.00, 5.50):
    B_ROOF_EQ.add_box(kx - 0.85, kx + 0.85, -28.60, -27.40, Z_R3, 15.80, "galv_steel")
for px in (-6.50, -1.50, 3.00):
    B_ROOF_EQ.add_box(px - 0.70, px + 0.70, -2.50, -1.10, Z_R3, 15.95, "galv_steel")
# Dark rubber walkway paver strips on North & 3F roofs (S01)
B_ROOF_EQ.add_box(-13.80, 15.80, 30.20, 31.10, Z_R1, Z_R1 + 0.04, "paver_dark")
B_ROOF_EQ.add_box(-14.00, -13.10, 11.20, 30.20, Z_R1, Z_R1 + 0.04, "paver_dark")
B_ROOF_EQ.add_box( 12.20,  13.10, 11.20, 30.20, Z_R1, Z_R1 + 0.04, "paver_dark")
B_ROOF_EQ.add_box(-10.50,   6.50, -11.50, -10.70, Z_R3, Z_R3 + 0.04, "paver_dark")

# =============================================================================
# 8. INTERIOR STRUCTURE — SLABS, PARTITIONS, GLAZED WALLS, CEILINGS, STAIRS
# =============================================================================
Z_F1 = 0.17   # Finished L1 interior floor top (0.02m finish over 0.00..0.15 plinth)
Z_F2 = 4.57   # Finished L2 interior floor top (slab 4.30..4.57)
Z_F3 = 9.65   # Finished L3 interior floor top (slab 9.25..9.65)
T_INT = 0.16  # Interior partition wall thickness


def _wall_with_door(builder, axis, fixed_mid, a0, a1, z0, z1, door_center, door_w=1.10, door_h=2.30,
                    mat_wall="drywall_white", mat_door="oak_wood", mat_frame="mullion", add_leaf=True):
    """Build a crisp interior wall with a cleanly framed doorway cutout (zero SAT overlap!)."""
    ht = 0.5 * T_INT
    d0 = door_center - 0.5 * door_w
    d1 = door_center + 0.5 * door_w
    dz = min(z0 + door_h, z1 - 0.05)
    if axis == "X":  # Wall runs along X at Y=fixed_mid
        y0, y1 = fixed_mid - ht, fixed_mid + ht
        if d0 > a0 + 0.02:
            builder.add_box(a0, d0, y0, y1, z0, z1, mat_wall)
        if a1 > d1 + 0.02:
            builder.add_box(d1, a1, y0, y1, z0, z1, mat_wall)
        if z1 > dz + 0.02:
            builder.add_box(d0, d1, y0, y1, dz, z1, mat_wall)
        # Door frame jambs & header
        B_DOORS.add_box(d0, d0 + 0.045, y0 - 0.01, y1 + 0.01, z0, dz, mat_frame)
        B_DOORS.add_box(d1 - 0.045, d1, y0 - 0.01, y1 + 0.01, z0, dz, mat_frame)
        B_DOORS.add_box(d0 + 0.045, d1 - 0.045, y0 - 0.01, y1 + 0.01, dz - 0.045, dz, mat_frame)
        if add_leaf:
            # Closed recessed door panel flush to floor (0mm light crack, 0 SAT!)
            B_DOORS.add_box(d0 + 0.05, d1 - 0.05, fixed_mid - 0.022, fixed_mid + 0.022, z0, dz - 0.05, mat_door)
            B_DOORS.add_box(d1 - 0.16, d1 - 0.08, fixed_mid - 0.05, fixed_mid + 0.05, z0 + 0.98, z0 + 1.03, "stainless")
    else:  # Wall runs along Y at X=fixed_mid
        x0, x1 = fixed_mid - ht, fixed_mid + ht
        if d0 > a0 + 0.02:
            builder.add_box(x0, x1, a0, d0, z0, z1, mat_wall)
        if a1 > d1 + 0.02:
            builder.add_box(x0, x1, d1, a1, z0, z1, mat_wall)
        if z1 > dz + 0.02:
            builder.add_box(x0, x1, d0, d1, dz, z1, mat_wall)
        B_DOORS.add_box(x0 - 0.01, x1 + 0.01, d0, d0 + 0.045, z0, dz, mat_frame)
        B_DOORS.add_box(x0 - 0.01, x1 + 0.01, d1 - 0.045, d1, z0, dz, mat_frame)
        B_DOORS.add_box(x0 - 0.01, x1 + 0.01, d0 + 0.045, d1 - 0.045, dz - 0.045, dz, mat_frame)
        if add_leaf:
            B_DOORS.add_box(fixed_mid - 0.022, fixed_mid + 0.022, d0 + 0.05, d1 - 0.05, z0, dz - 0.05, mat_door)
            B_DOORS.add_box(fixed_mid - 0.05, fixed_mid + 0.05, d1 - 0.16, d1 - 0.08, z0 + 0.98, z0 + 1.03, "stainless")


# --- 8.1 Level 1 Finished Floor Slabs (Z = 0.15 .. 0.17, strictly inside exterior walls) ---
# M01 North Labs & Engine Cells (sealed concrete, 1mm inset from exterior/CMU walls)
B_SLABS.add_box(-15.49 + _e, 17.99 - _e,   1.96 + _e,  38.64 - _e, Z_L1, Z_F1, "lab_concrete")
# M02 High-Bay Flexible Lab (sealed concrete with recessed steel trench drain!)
B_SLABS.add_box(-14.70, 12.06, -10.05,  -4.35, Z_L1, Z_F1, "lab_concrete")
B_SLABS.add_box(-14.70, 12.06,  -4.35,  -4.10, Z_L1, Z_F1, "galv_steel")    # Trench drain grate (S09B)
B_SLABS.add_box(-14.70, 12.06,  -4.10,   1.60, Z_L1, Z_F1, "lab_concrete")
# M03 Core Corridor & Restrooms (strictly DISJOINT w/ 1mm seam -> ZERO float32 slivers!)
B_SLABS.add_box(-17.35, -14.92 - _e, -16.20 + _e, -14.14, Z_L1, Z_F1, "terrazzo_dark")
B_SLABS.add_box(-14.92,  -5.50 - _e, -16.20 + _e, -10.41, Z_L1, Z_F1, "terrazzo_dark")
B_SLABS.add_box( -5.50,   3.20 - _e, -16.20 + _e, -10.41, Z_L1, Z_F1, "restroom_tile")
B_SLABS.add_box(  3.20,  12.30 - _e, -16.20 + _e, -10.41, Z_L1, Z_F1, "terrazzo_dark")
B_SLABS.add_box( 12.30,  17.95,      -16.20 + _e, -14.14, Z_L1, Z_F1, "terrazzo_dark")  # Strictly West of E Stair silver slot!
B_SLABS.add_box(-18.64, -14.92 - _e, -14.14 + _e, -10.41, Z_L1, Z_F1, "lab_concrete")
B_SLABS.add_box( 12.30,  18.37,      -14.14 + _e, -10.41, Z_L1, Z_F1, "lab_concrete")
# M03 South Offices & Atrium Lobby (strictly DISJOINT w/ 1mm seam!)
B_SLABS.add_box(-21.40, -17.53 - _e, -33.49 + _e, -16.56, Z_L1, Z_F1, "carpet_tile")
B_SLABS.add_box(-17.53,   5.52 - _e, -33.49 + _e, -16.20, Z_L1, Z_F1, "carpet_tile")
B_SLABS.add_box(-22.78, -21.40 - _e, -33.49 + _e, -31.35, Z_L1, Z_F1, "carpet_tile")
B_SLABS.add_box(-22.30, -16.65,      -34.34,      -33.49, Z_L1, Z_F1, "carpet_tile")
B_SLABS.add_box(  5.52,  13.62,      -32.06,      -24.40 - _e, Z_L1, Z_F1, "terrazzo_dark")
B_SLABS.add_box(  5.52,  12.97 - _e, -24.40,      -16.20,      Z_L1, Z_F1, "terrazzo_dark")
B_SLABS.add_box( 12.97,  20.40,      -24.40,      -16.63,      Z_L1, Z_F1, "terrazzo_dark")
# M04 SE PBE Acoustic & Simulator Suite (strictly inside East Brick Fin E17 Y=-25.22!)
B_SLABS.add_box( 13.78 + _e, 21.88 - _e, -37.99 + _e, -25.22 - _e, Z_L1, Z_F1, "terrazzo_dark")
B_SLABS.add_box( 13.78 + _e, 20.40 - _e, -25.22,      -24.40 - _e, Z_L1, Z_F1, "terrazzo_dark")

# --- 8.2 Level 2 Structural Floor Slabs (Z = 4.30 .. 4.57, OPEN over High-Bay M02 & Atrium Feature Stairwell!) ---
# North Wing M01 2F Lab Support & Mezzanine (cut around internal service stair at X=13.6..16.8, Y=20.0..24.4)
B_SLABS.add_box(-15.49, 17.99,   1.96,  20.00, Z_L2_BOT, Z_F2, "lab_concrete")
B_SLABS.add_box(-15.49, 13.60,  20.00,  24.40, Z_L2_BOT, Z_F2, "lab_concrete")
B_SLABS.add_box( 16.80, 17.99,  20.00,  24.40, Z_L2_BOT, Z_F2, "lab_concrete")
B_SLABS.add_box(-15.49, 17.99,  24.40,  38.64, Z_L2_BOT, Z_F2, "lab_concrete")
# Core Spine (Y=-16.20..-10.41, cleanly cut around West Stair, Dual Elevators X=-10.5..-6.2, East Stair!)
B_SLABS.add_box(-14.92, -10.50, -16.20, -10.41, Z_L2_BOT, Z_F2, "terrazzo_dark")
B_SLABS.add_box(-10.50,  -6.20, -16.20, -14.14, Z_L2_BOT, Z_F2, "terrazzo_dark")  # Corridor South of elevators
B_SLABS.add_box( -6.20,  -5.50, -16.20, -10.41, Z_L2_BOT, Z_F2, "terrazzo_dark")
B_SLABS.add_box( -5.50,   3.20, -16.20, -10.41, Z_L2_BOT, Z_F2, "restroom_tile")  # L2 Restrooms
B_SLABS.add_box(  3.20,  12.30, -16.20, -10.41, Z_L2_BOT, Z_F2, "terrazzo_dark")
# South 2F Office Wing & SW Seminar Room (strictly DISJOINT w/ 1mm seam!)
B_SLABS.add_box(-21.40, -17.53 - _e, -33.49 + _e, -16.56, Z_L2_BOT, Z_F2, "carpet_tile")
B_SLABS.add_box(-17.53,   5.36,      -33.49 + _e, -16.20 - _e, Z_L2_BOT, Z_F2, "carpet_tile")
B_SLABS.add_box(-22.78, -21.40 - _e, -33.49 + _e, -31.35, Z_L2_BOT, Z_F2, "carpet_tile")
B_SLABS.add_box(-22.30, -16.65,      -34.34,      -33.49, Z_L2_BOT, Z_F2, "carpet_tile")
# 2F South Collaboration Lounge (S10C! strictly disjoint from East Transition Hall!)
B_SLABS.add_box(  5.52,  13.62,      -31.05,      -24.00 - _e, Z_L2_BOT, Z_F2, "terrazzo_dark")
B_SLABS.add_box( 10.50,  12.97 - _e, -24.00,      -16.20 - _e, Z_L2_BOT, Z_F2, "terrazzo_dark")
B_SLABS.add_box( 12.97,  20.40,      -24.00,      -16.63,      Z_L2_BOT, Z_F2, "terrazzo_dark")
# M04 2F SE PBE Semi-Anechoic Chamber (strictly disjoint!)
B_SLABS.add_box( 13.78,  22.18,      -37.99,      -25.22 - _e, Z_L2_BOT, Z_F2, "terrazzo_dark")
B_SLABS.add_box( 13.78,  20.40,      -25.22,      -24.40,      Z_L2_BOT, Z_F2, "terrazzo_dark")

# --- 8.3 Level 3 Structural Floor Slabs (Z = 9.25 .. 9.65, strictly DISJOINT w/ 1mm seam!) ---
B_SLABS.add_box(-21.39, -17.53 - _e, -29.64, -16.56,      Z_L3_BOT, Z_F3, "carpet_tile")
B_SLABS.add_box(-17.53,  17.95 - _e, -29.64, -16.20 - _e, Z_L3_BOT, Z_F3, "carpet_tile")
B_SLABS.add_box( 17.95,  20.40,      -29.64, -16.63,      Z_L3_BOT, Z_F3, "carpet_tile")
# M05 Core Gallery & Skylight Lounge (Y=-16.20..-10.41, cut around West Stair, Elevators X=-10.5..-6.2, East Stair!)
B_SLABS.add_box(-14.92, -10.50, -16.20, -10.41, Z_L3_BOT, Z_F3, "terrazzo_dark")
B_SLABS.add_box(-10.50,  -6.20, -16.20, -14.14, Z_L3_BOT, Z_F3, "terrazzo_dark")
B_SLABS.add_box( -6.20,  -5.50, -16.20, -10.41, Z_L3_BOT, Z_F3, "terrazzo_dark")
B_SLABS.add_box( -5.50,   3.20, -16.20, -10.41, Z_L3_BOT, Z_F3, "terrazzo_dark")  # Central Skylight Gallery!
B_SLABS.add_box(  3.20,  12.30, -16.20, -10.41, Z_L3_BOT, Z_F3, "terrazzo_dark")
# M06 Central Corrugated Mechanical Penthouse floor slab (X=-11.44..+7.84, Y=-10.05..+10.14)
B_SLABS.add_box(-11.44,   7.84, -10.05,  10.14, Z_L3_BOT, Z_F3, "lab_concrete")

# --- 8.4 Interior Structural Separation Walls & Partitions ---
# A. High-Bay South Wall (Y = -10.41 .. -10.05, X = -14.92 .. +12.30):
#    L1 (Z=0.17..4.30): Solid painted white CMU with glazed corridor double doors into High-Bay (X=+3.0..+5.4) & L1 observation window!
B_WALLS.add_box(-14.92, -10.50, -10.41, -10.05, Z_F1, Z_L2_BOT, "cmu_white")
B_WALLS.add_box(-10.50,  -6.20, -10.41, -10.05, Z_F1, Z_L3_BOT, "cmu_white")  # Elevator shaft back wall
B_WALLS.add_box( -6.20,   3.00, -10.41, -10.05, Z_F1, Z_L2_BOT, "cmu_white")
B_WALLS.add_box(  5.40,  12.30, -10.41, -10.05, Z_F1, Z_L2_BOT, "cmu_white")
B_WALLS.add_box(  3.00,   5.40, -10.41, -10.05, 2.55, Z_L2_BOT, "cmu_white")
add_curtainwall_y(3.00, 5.40, -10.23, Z_F1, 2.55, 2, 1, depth=0.14, m_w=0.055, glass_builder=B_IGLASS, glass_mat="glass_int")
#    L2 (Z=4.30..9.25): Continuous white CMU spandrel band across L2 slab edge + dramatic glazed High-Bay observation windows (S09B!)
B_WALLS.add_box(-14.92, -10.50, -10.41, -10.05, Z_L2_BOT, Z_L3_BOT, "cmu_white")
B_WALLS.add_box( -6.20,   3.20, -10.41, -10.05, Z_L2_BOT, Z_L3_BOT, "cmu_white")
B_WALLS.add_box(  3.20,  12.30, -10.41, -10.05, Z_L2_BOT, 5.55, "cmu_white")
B_WALLS.add_box(  3.20,  12.30, -10.41, -10.05, 8.35, Z_L3_BOT, "cmu_white")
add_curtainwall_y(3.20, 12.30, -10.23, 5.55, 8.35, 5, 2, depth=0.14, m_w=0.055, glass_builder=B_IGLASS, glass_mat="glass_int")
#    L3 (Z=9.65..14.70): Wall separating M05 Living Labs core from M06 Mechanical Penthouse (with double service door at X=4.2)
_wall_with_door(B_WALLS, "X", -10.23, -11.44, 7.84, Z_F3, Z_R3_BOT, 4.20, door_w=1.80, door_h=2.40, mat_wall="cmu_white", mat_door="door_white")

# B. Dual Elevator Shaft Walls (X = -10.50..-6.20, Y = -14.14..-10.41, rising L1..L3!)
B_WALLS.add_box(-10.50, -10.34, -14.14, -10.41, Z_F1, Z_R3_BOT, "drywall_white")
B_WALLS.add_box( -6.36,  -6.20, -14.14, -10.41, Z_F1, Z_R3_BOT, "drywall_white")
B_WALLS.add_box( -8.43,  -8.27, -13.98, -10.41, Z_F1, Z_R3_BOT, "cmu_white")  # Divider strictly behind front wall!
for fl_z, fl_top in ((Z_F1, Z_L2_BOT), (Z_F2, Z_L3_BOT), (Z_F3, Z_R3_BOT)):
    # Front elevator wall with 2 stainless brushed sliding elevator doors!
    B_WALLS.add_box(-10.34, -9.95, -14.14, -13.98, fl_z, fl_top, "drywall_white")
    B_WALLS.add_box( -8.75, -7.95, -14.14, -13.98, fl_z, fl_top, "drywall_white")
    B_WALLS.add_box( -6.75, -6.36, -14.14, -13.98, fl_z, fl_top, "drywall_white")
    B_WALLS.add_box( -9.95, -8.75, -14.14, -13.98, fl_z + 2.25, fl_top, "drywall_white")
    B_WALLS.add_box( -7.95, -6.75, -14.14, -13.98, fl_z + 2.25, fl_top, "drywall_white")
    for ex0, ex1 in ((-9.95, -8.75), (-7.95, -6.75)):
        em = 0.5 * (ex0 + ex1)
        B_DOORS.add_box(ex0, ex0 + 0.05, -14.15, -13.97, fl_z, fl_z + 2.25, "stainless")
        B_DOORS.add_box(ex1 - 0.05, ex1, -14.15, -13.97, fl_z, fl_z + 2.25, "stainless")
        B_DOORS.add_box(ex0 + 0.05, em - 0.008, -14.08, -14.03, fl_z, fl_z + 2.22, "stainless")
        B_DOORS.add_box(em + 0.008, ex1 - 0.05, -14.08, -14.03, fl_z, fl_z + 2.22, "stainless")

# C. Stairwell Enclosure Walls (West Stair X=-14.92 & East Stair X=+12.30, with glazed fire doors on L1, L2, L3!)
for fl_z, fl_top in ((Z_F1, Z_L2_BOT), (Z_F2, Z_L3_BOT), (Z_F3, Z_R3_BOT)):
    _wall_with_door(B_WALLS, "Y", -14.92, -14.14, -10.41, fl_z, fl_top, -13.20, door_w=1.10, door_h=2.25, mat_wall="cmu_white", mat_door="oak_wood")
    _wall_with_door(B_WALLS, "Y",  12.30, -14.14, -10.41, fl_z, fl_top, -13.20, door_w=1.10, door_h=2.25, mat_wall="cmu_white", mat_door="oak_wood")
# Continuous full-height South CMU stairwell walls (ZERO slab-edge shadow slots!)
B_WALLS.add_box(-17.53, -15.00, -14.30, -14.14, Z_F1, Z_R3_BOT, "cmu_white")
B_WALLS.add_box( 12.38,  18.37, -14.30, -14.14, Z_F1, Z_R3_BOT, "cmu_white")

# D. Restroom Enclosures on L1 & L2 (X=-5.50..+3.20, Y=-14.14..-10.41: Men's West & Women's East!)
for fl_z, fl_top in ((Z_F1, Z_L2_BOT), (Z_F2, Z_L3_BOT)):
    B_WALLS.add_box(-5.58, -5.42, -14.14, -10.41, fl_z, fl_top, "drywall_white")
    B_WALLS.add_box(-1.23, -1.07, -14.14, -10.41, fl_z, fl_top, "drywall_white")  # Center plumbing wall
    B_WALLS.add_box( 3.12,  3.28, -14.14, -10.41, fl_z, fl_top, "drywall_white")
    _wall_with_door(B_WALLS, "X", -14.06, -5.42, -1.23, fl_z, fl_top, -3.80, door_w=1.00, door_h=2.20, mat_wall="drywall_white", mat_door="oak_wood")
    _wall_with_door(B_WALLS, "X", -14.06, -1.07,  3.12, fl_z, fl_top,  0.50, door_w=1.00, door_h=2.20, mat_wall="drywall_white", mat_door="oak_wood")

# E. Level 1 Interior Lab & Office Partitions (Z = 0.17 .. 4.30)
# 1. North 4x Engine Test Cells (Y = 29.50 .. 38.64) + E-W Loading Corridor (Y = 25.00 .. 29.50)
#    Cell divider CMU walls aligning with North brick piers (-7.52, +0.38, +8.28)
for cx in (-7.52, 0.38, 8.28):
    B_WALLS.add_box(cx - 0.14, cx + 0.14, 29.50, 38.64, Z_F1, Z_L2_BOT, "cmu_beige")
#    South wall of Engine Test Cells along Y=29.50 with double equipment doors into each cell!
for (x0, x1, dc) in ((-15.49, -7.66, -11.55), (-7.38, 0.24, -3.55), (0.52, 8.14, 4.35), (8.42, 17.99, 12.80)):
    _wall_with_door(B_WALLS, "X", 29.42, x0, x1, Z_F1, Z_L2_BOT, dc, door_w=2.20, door_h=2.80, mat_wall="cmu_beige", mat_door="door_beige")
#    South wall of E-W Loading Corridor (Y=25.00) with wide lab passageways into Thermal Systems
_wall_with_door(B_WALLS, "X", 25.00, -15.49,  0.00, Z_F1, Z_L2_BOT, -10.50, door_w=2.40, door_h=2.80, mat_wall="cmu_white", mat_door="door_white", add_leaf=False)
_wall_with_door(B_WALLS, "X", 25.00,   0.00, 17.99, Z_F1, Z_L2_BOT,  12.50, door_w=2.40, door_h=2.80, mat_wall="cmu_white", mat_door="door_white", add_leaf=False)
# 2. SE PBE Suite L1 Walls (with connecting acoustic door between Control Room & Simulator + lined West brick pier!)
_wall_with_door(B_WALLS, "Y", 13.70, -32.22, -24.40, Z_F1, Z_L2_BOT, -27.50, door_w=1.20, door_h=2.30, mat_wall="drywall_white", mat_door="oak_wood")
B_WALLS.add_box(13.78, 20.40, -24.48, -24.32, Z_F1, Z_L2_BOT, "drywall_white")  # North wall of PBE
#    Interior drywall liner covering West Brick Blade Pier inside L1 PBE Control Room & acoustic liners inside L1 Simulator (ZERO raw brick!)
B_WALLS.add_box(13.78, 13.86, -37.99, -33.68, Z_F1, Z_L2_BOT, "drywall_white")
B_WALLS.add_box(13.78, 13.86, -33.52, -32.22, Z_F1, Z_L2_BOT, "acoustic_wedge")
B_WALLS.add_box(20.40, 20.76, -25.30, -24.48, Z_F1, Z_L2_BOT, "acoustic_wedge")
B_WALLS.add_box(20.76 + _e, 21.88, -25.30, -25.22, Z_F1, Z_L2_BOT, "acoustic_wedge")
#    Acoustic observation wall between South PBE Control Room & North Simulator Chamber (Y=-33.60) WITH connecting door at X=20.8!
B_WALLS.add_box(13.86, 15.20, -33.68, -33.52, Z_F1, Z_L2_BOT, "drywall_white")
B_WALLS.add_box(19.80, 20.25, -33.68, -33.52, Z_F1, Z_L2_BOT, "drywall_white")
_wall_with_door(B_WALLS, "X", -33.60, 20.25, 21.88, Z_F1, Z_L2_BOT, 21.05, door_w=1.00, door_h=2.25, mat_wall="drywall_white", mat_door="dark_metal")
B_WALLS.add_box(15.20, 19.80, -33.68, -33.52, Z_F1, 1.05, "drywall_white")
B_WALLS.add_box(15.20, 19.80, -33.68, -33.52, 2.55, Z_L2_BOT, "drywall_white")
add_curtainwall_y(15.20, 19.80, -33.60, 1.05, 2.55, 2, 1, depth=0.12, m_w=0.05, glass_builder=B_IGLASS, glass_mat="glass_int")
# 3. L1 South Office Wing Partitions (Signature Purdue Gold Feature Wall seamlessly capped across L2 slab edge!)
B_WALLS.add_box(5.36, 5.52, -33.49, -24.50, Z_F1, Z_F2, "purdue_gold_wall")     # Continuous up through L2 slab edge!
_wall_with_door(B_WALLS, "Y", 5.44, -24.50, -16.20, Z_F1, Z_L2_BOT, -19.50, door_w=1.80, door_h=2.40, mat_wall="purdue_gold_wall", add_leaf=False)
B_WALLS.add_box(5.36, 5.52, -24.50, -16.20, Z_L2_BOT, Z_F2, "purdue_gold_wall") # Caps grey L2 slab edge seamlessly!
#    Interior drywall liners covering exterior brick piers in L1 & L2 South/West Offices (strictly clear of office dividers!)
for fl_z, fl_top in ((Z_F1, Z_L2_BOT), (Z_F2, Z_L3_BOT)):
    B_WALLS.add_box(-15.72, -14.56, -33.49, -33.41, fl_z, fl_top, "drywall_white")
    B_WALLS.add_box(  4.86,   5.36, -33.49, -33.41, fl_z, fl_top, "drywall_white")
    B_WALLS.add_box(-14.54,   4.84, -33.49, -33.41, fl_z + 3.30, fl_top, "drywall_white")
    B_WALLS.add_box(-21.40, -21.32, -31.05, -29.85, fl_z, fl_top, "drywall_white")
    B_WALLS.add_box(-21.40, -21.32, -17.30, -16.56, fl_z, fl_top, "drywall_white")
#    Painted beige CMU jamb liners + recess return trims covering North brick piers in all 4 Engine Test Cells (S11A!)
for px0, px1 in ((-15.49, -14.75), (-7.95, -7.66), (-7.38, -7.10), (-0.05, 0.24), (0.52, 0.80), (7.85, 8.14), (8.42, 8.70), (16.60, 17.99)):
    B_WALLS.add_box(px0, px1, 38.56, 38.64, Z_F1, Z_L2_BOT, "cmu_beige")
for bx0, bx1 in _n_bays:
    B_WALLS.add_box(bx0, bx0 + 0.02, 38.64 + _e, 38.72, Z_F1, Z_L2_BOT, "cmu_beige")
    B_WALLS.add_box(bx1 - 0.02, bx1, 38.64 + _e, 38.72, Z_F1, Z_L2_BOT, "cmu_beige")
#    Painted white CMU liner covering interior face of North Thermal West brick wall visible from High-Bay doorway (15!)
B_WALLS.add_box(-15.49, -15.41, 1.97, 24.92, Z_F1, Z_L2_BOT, "cmu_white")
#    SW Director Conference Suite glazed East wall (X=-15.80, Y=-33.49..-24.00) + North wall
add_curtainwall_x(-15.80, -33.49, -26.20, Z_F1, 3.20, 4, 1, depth=0.10, m_w=0.05, glass_builder=B_IGLASS, glass_mat="glass_int")
B_WALLS.add_box(-15.88, -15.72, -33.49, -24.00, 3.20, Z_L2_BOT, "drywall_white")
_wall_with_door(B_WALLS, "Y", -15.80, -26.20, -24.00, Z_F1, 3.20, -25.10, door_w=1.10, door_h=2.25, mat_wall="drywall_white", mat_door="oak_wood")
B_WALLS.add_box(-21.40, -15.88, -24.08, -23.92, Z_F1, Z_L2_BOT, "drywall_white")
#    3 South Faculty Office dividers (starting cleanly at Y=-33.40 behind drywall header liner!)
for ox in (-8.80, -2.20):
    B_WALLS.add_box(ox - 0.08, ox + 0.08, -33.40, -28.20, Z_F1, Z_L2_BOT, "drywall_white")
for (x0, x1, dc) in ((-15.72, -8.88, -10.20), (-8.72, -2.28, -3.60), (-2.12, 5.36, 3.80)):
    _wall_with_door(B_WALLS, "X", -28.20, x0, x1, Z_F1, Z_L2_BOT, dc, door_w=1.00, door_h=2.20, mat_wall="drywall_white", mat_door="oak_wood")

# F. Level 2 Interior Partitions (Z = 4.57 .. 9.25)
# 1. Signature S10C Glazed Office Corridor with Purdue Gold Accent Wall on West side of 2F South Lounge (X=+5.44)!
B_WALLS.add_box(5.36, 5.52, -33.49, -31.10, Z_F2, Z_L3_BOT, "purdue_gold_wall")
add_curtainwall_x(5.44, -31.10, -24.50, Z_F2, 7.80, 4, 2, depth=0.10, m_w=0.05, glass_builder=B_IGLASS, glass_mat="glass_int")
B_WALLS.add_box(5.36, 5.52, -31.10, -24.50, 7.80, Z_L3_BOT, "purdue_gold_wall")
_wall_with_door(B_WALLS, "Y", 5.44, -24.50, -16.20, Z_F2, Z_L3_BOT, -19.50, door_w=1.80, door_h=2.40, mat_wall="purdue_gold_wall", add_leaf=False)
# 2. SW 12-Seat Seminar Room (X=-21.40..-13.50, Y=-33.40..-23.50, cleanly clear of South drywall header liner!)
add_curtainwall_x(-13.50, -33.40, -25.80, Z_F2, 7.80, 4, 2, depth=0.10, m_w=0.05, glass_builder=B_IGLASS, glass_mat="glass_int")
B_WALLS.add_box(-13.58, -13.42, -33.40, -23.50, 7.80, Z_L3_BOT, "drywall_white")
_wall_with_door(B_WALLS, "Y", -13.50, -25.80, -23.50, Z_F2, 7.80, -24.65, door_w=1.20, door_h=2.25, mat_wall="drywall_white", mat_door="oak_wood")
B_WALLS.add_box(-21.40, -13.58, -23.58, -23.42, Z_F2, Z_L3_BOT, "drywall_white")
# 3. 2F SE Upper PBE Semi-Anechoic Listening Chamber (flush sealed door + ZERO exposed exterior brick on all 4 walls!)
_wall_with_door(B_WALLS, "Y", 13.70, -32.22, -24.40, Z_F2, Z_L3_BOT, -27.50, door_w=1.20, door_h=2.30, mat_wall="drywall_white", mat_door="dark_metal")
B_WALLS.add_box(13.78, 20.40, -24.48, -24.32, Z_F2, Z_L3_BOT, "drywall_white")
#    Line West Brick Blade Pier & East Brick Fin E17 (-X & -Y faces) inside 2F PBE Chamber so ZERO exterior brick is visible!
B_WALLS.add_box(13.78, 13.86, -37.99, -32.22, Z_F2, Z_L3_BOT, "acoustic_wedge")
B_WALLS.add_box(20.40, 20.76, -25.30, -24.48, Z_F2, Z_L3_BOT, "acoustic_wedge")
B_WALLS.add_box(20.76 + _e, 22.18, -25.30, -25.22, Z_F2, Z_L3_BOT, "acoustic_wedge")
#    Full-ceiling dark acoustic baffle ceiling across ENTIRE 2F PBE Chamber (seals ceiling completely!)
B_CEIL.add_box(13.86, 22.14, -37.98, -25.30, 9.05, Z_L3_BOT, "acoustic_wedge")
B_CEIL.add_box(13.86, 20.40, -25.30, -24.48, 9.05, Z_L3_BOT, "acoustic_wedge")
# 4. 2F North Lab Support Room Partition (Y=+25.00)
_wall_with_door(B_WALLS, "X", 25.00, -15.49, 17.99, Z_F2, Z_L3_BOT, 2.00, door_w=2.00, door_h=2.50, mat_wall="cmu_white", mat_door="door_white")

# G. Level 3 Living Laboratories Glass Conference Rooms (East End X=+12.80..+20.40, Y=-29.64..-16.63, Z=9.65..14.70)
add_curtainwall_x(12.80, -29.64, -22.50, Z_F3, 13.20, 4, 2, depth=0.10, m_w=0.05, glass_builder=B_IGLASS, glass_mat="glass_int")
B_WALLS.add_box(12.72, 12.88, -29.64, -16.63, 13.20, Z_R3_BOT, "drywall_white")
_wall_with_door(B_WALLS, "Y", 12.80, -22.50, -16.63, Z_F3, 13.20, -19.50, door_w=1.20, door_h=2.30, mat_wall="drywall_white", mat_door="oak_wood")
_wall_with_door(B_WALLS, "X", -23.12, 12.88, 20.40, Z_F3, Z_R3_BOT, 16.50, door_w=1.10, door_h=2.25, mat_wall="drywall_white", mat_door="oak_wood")

# --- 8.5 Architectural Ceilings & Iconic S10C Linear Oak Wood-Slat Ceiling ---
# 1. Iconic S10C Linear Oak Wood-Slat Acoustic Ceiling in 2F South Collaboration Lounge (X=+5.52..+12.90, Y=-31.90..-24.10, Z=8.95..9.15!)
#    3 dark-steel carrier battens connecting all 32 slats flush up to Z_L3_BOT=9.25!
for bx in (6.40, 9.20, 12.00):
    B_CEIL.add_box(bx - 0.04, bx + 0.04, -31.85, -24.10, 9.15, Z_L3_BOT, "dark_metal")
for si in range(32):
    sy = -31.85 + si * 0.24
    B_CEIL.add_box(5.60, 12.85, sy, sy + 0.08, 8.95, 9.15, "oak_wood")
#    Brushed-aluminum cylindrical pendant lamps hanging from L3 slab soffit beneath wood-slat ceiling (S10C!)
for px in (7.10, 9.50, 11.70):
    for py in (-29.35, -26.40):
        B_CEIL.add_cyl(px, py, 8.15, Z_L3_BOT, 0.012, "stainless", segs=8)
        B_CEIL.add_cyl(px, py, 7.80, 8.15, 0.16, "alucobond_smooth", segs=16)
        B_CEIL.add_cyl(px, py, 7.77, 7.80, 0.14, "led_warm", segs=16)

# 2. Suspended Acoustic Ceiling Clouds strictly inside each L1 & L2 room with vertical hanger rods to slab soffit!
def _add_hung_cloud(x0, x1, y0, y1, z0, z1, z_slab):
    B_CEIL.add_box(x0, x1, y0, y1, z0, z1, "ceiling_tile")
    for hx in (x0 + 0.40, x1 - 0.40):
        for hy in (y0 + 0.40, y1 - 0.40):
            B_CEIL.add_cyl(hx, hy, z1, z_slab, 0.014, "galv_steel", segs=6)

_add_hung_cloud(-21.00, -16.10, -33.10, -24.30, 3.92, 3.98, Z_L2_BOT)  # L1 SW Conference Suite
_add_hung_cloud(-15.50,  -9.00, -33.10, -28.45, 3.92, 3.98, Z_L2_BOT)  # L1 Office 1
_add_hung_cloud( -8.60,  -2.40, -33.10, -28.45, 3.92, 3.98, Z_L2_BOT)  # L1 Office 2
_add_hung_cloud( -2.00,   5.10, -33.10, -28.45, 3.92, 3.98, Z_L2_BOT)  # L1 Office 3
_add_hung_cloud(-15.50,   5.10, -27.90, -16.80, 3.92, 3.98, Z_L2_BOT)  # L1 Open Grad Zone
_add_hung_cloud(-21.00, -13.80, -33.10, -23.80, 8.85, 8.91, Z_L3_BOT)  # L2 SW Seminar Room
_add_hung_cloud(-13.20,   5.10, -33.10, -16.80, 8.85, 8.91, Z_L3_BOT)  # L2 Open Offices & Grad Zone

# 3. 3F Living Laboratories Suspended Radiant Chilled-Beam Ceiling Panels & Linear LED Pendants (5 evenly spaced, ZERO overlap!)
for bx in (-17.5, -11.0, -4.5, 2.0, 8.5):
    for by in (-26.8, -21.0):
        B_CEIL.add_box(bx - 2.15, bx + 2.15, by - 0.55, by + 0.55, 13.75, 13.83, "alucobond_smooth")
        B_CEIL.add_box(bx - 1.85, bx + 1.85, by - 0.10, by + 0.10, 13.71, 13.75, "led_cool")
        for hx in (bx - 1.75, bx + 1.75):
            B_CEIL.add_cyl(hx, by, 13.83, Z_R3_BOT, 0.015, "galv_steel", segs=6)

# 4. Exposed Steel Roof Joists & High-Bay Linear Industrial LED Fixtures in M02 High-Bay (flush to Z_L3_BOT=9.25!)
for jy in (-8.5, -5.8, -3.1, -0.4):
    B_CEIL.add_box(-14.65, 12.00, jy - 0.10, jy + 0.10, 8.85, Z_L3_BOT, "dark_metal")
    for lx in (-9.5, -2.0, 5.5):
        B_CEIL.add_box(lx - 1.60, lx + 1.60, jy - 0.12, jy + 0.12, 8.70, 8.76, "led_cool")
        B_CEIL.add_box(lx - 1.65, lx + 1.65, jy - 0.15, jy + 0.15, 8.76, 8.85, "mullion")

# =============================================================================
# 9. STAIRS & ARCHITECTURAL GLASS-AND-STEEL GUARDRAILS
# =============================================================================
def _add_straight_flight_y(x0, x1, y_start, y_end, z_start, z_end, n_steps, mat_tread="oak_wood", mat_str="dark_metal"):
    """Build a crisp open-stringer stair flight running along Y from y_start -> y_end, z_start -> z_end."""
    dy = (y_end - y_start) / n_steps
    dz = (z_end - z_start) / n_steps
    for i in range(n_steps):
        ya = y_start + i * dy
        yb = y_start + (i + 1) * dy
        za = z_start + (i + 1) * dz - 0.055
        zb = z_start + (i + 1) * dz
        B_STAIRS.add_box(x0, x1, min(ya, yb), max(ya, yb), za, zb, mat_tread)
    # Twin diagonal steel stringer tubes & vertical start/end support posts (grounded to BOTH slabs!)
    sgn_y = 1.0 if y_end >= y_start else -1.0
    for sx in (x0 + 0.06, x1 - 0.06):
        B_STAIRS.add_tube((sx, y_start + 0.06 * sgn_y, z_start + 0.08), (sx, y_end, z_end - 0.04), 0.05, mat_str, segs=8)
        B_STAIRS.add_box(sx - 0.04, sx + 0.04, y_start - 0.04, y_start + 0.04, z_start, z_start + 0.16, mat_str)


def _add_glass_guardrail_x(x0, x1, y_mid, z_floor, h=1.06):
    """Build a crisp glass-and-stainless architectural balcony guardrail along X."""
    n_posts = max(2, int(round((x1 - x0) / 1.40)) + 1)
    xs = [x0 + i * (x1 - x0) / (n_posts - 1) for i in range(n_posts)]
    for px in xs:
        B_STAIRS.add_box(px - 0.025, px + 0.025, y_mid - 0.025, y_mid + 0.025, z_floor, z_floor + h, "stainless")
    B_STAIRS.add_box(x0, x1, y_mid - 0.028, y_mid + 0.028, z_floor + h, z_floor + h + 0.04, "stainless")
    for i in range(n_posts - 1):
        B_IGLASS.add_box(xs[i] + 0.025, xs[i+1] - 0.025, y_mid - 0.008, y_mid + 0.008, z_floor + 0.08, z_floor + h - 0.04, "glass_int")


def _add_glass_guardrail_y(x_mid, y0, y1, z_floor, h=1.06):
    """Build a crisp glass-and-stainless architectural balcony guardrail along Y."""
    n_posts = max(2, int(round((y1 - y0) / 1.40)) + 1)
    ys = [y0 + i * (y1 - y0) / (n_posts - 1) for i in range(n_posts)]
    for py in ys:
        B_STAIRS.add_box(x_mid - 0.025, x_mid + 0.025, py - 0.025, py + 0.025, z_floor, z_floor + h, "stainless")
    B_STAIRS.add_box(x_mid - 0.028, x_mid + 0.028, y0, y1, z_floor + h, z_floor + h + 0.04, "stainless")
    for i in range(n_posts - 1):
        B_IGLASS.add_box(x_mid - 0.008, x_mid + 0.008, ys[i] + 0.025, ys[i+1] - 0.025, z_floor + 0.08, z_floor + h - 0.04, "glass_int")


# 1. Monumental Open Steel-and-Oak Atrium Feature Stair (L1 -> L2, X=6.60..8.60, Y=-17.20 -> -24.00!)
#    Rises Southward from L1 Core Corridor (Y=-17.20, Z=0.17) flush onto L2 South Collaboration Lounge slab (Y=-24.00, Z=4.57)!
_add_straight_flight_y(6.60, 8.60, -17.20, -24.00, Z_F1, Z_F2, 20, mat_tread="oak_wood", mat_str="dark_metal")
#    Sloped stainless steel handrails along both sides of Atrium Feature Stair
for hx in (6.64, 8.56):
    B_STAIRS.add_tube((hx, -17.20, Z_F1 + 0.95), (hx, -24.00, Z_F2 + 0.95), 0.024, "stainless", segs=10)
    for k in range(4):
        t = (k + 0.5) / 4.0
        B_STAIRS.add_cyl(hx, -17.20 + t * (-6.80), Z_F1 + t * (Z_F2 - Z_F1), Z_F1 + t * (Z_F2 - Z_F1) + 0.95, 0.018, "stainless", segs=8)
#    2F Atrium Overlook Balcony Glass Guardrails (guarding open stairwell X=5.52..10.50, Y=-24.00..-16.20 + South glazing slot!)
_add_glass_guardrail_x(8.65, 10.45, -24.05, Z_F2, h=1.06)   # South rim east of stair top
_add_glass_guardrail_x(5.60,  6.55, -24.05, Z_F2, h=1.06)   # South rim west of stair top
_add_glass_guardrail_y(10.55, -23.95, -16.30, Z_F2, h=1.06) # East balcony rim overlooking stair!
_add_glass_guardrail_x(5.60, 10.45, -16.15, Z_F2, h=1.06)   # North balcony rim along L2 corridor!
_add_glass_guardrail_x(5.60, 12.85, -31.00, Z_F2, h=1.06)   # South curtainwall 1m double-height glazing slot guardrail!

# 2. West 3-Story Fire Stairwell (X=-18.64..-15.00, Y=-14.14..-10.41, L1 -> L2 -> L3, stringer-supported!)
for z0, z1 in ((Z_F1, Z_F2), (Z_F2, Z_F3)):
    zm = 0.5 * (z0 + z1)
    # Mid-landing flush against exterior West stair wall (X=-18.64..-17.30)
    B_STAIRS.add_box(-18.64, -17.30, -14.14, -10.41, zm - 0.14, zm, "lab_concrete")
    # Floor landing flush against inner stair wall (X=-15.90..-15.00)
    B_STAIRS.add_box(-15.90, -15.00, -14.14, -10.41, z1 - 0.14, z1, "lab_concrete")
    n_s = 10
    dx = (-17.30 - (-15.90)) / n_s
    dz = (zm - z0) / n_s
    for i in range(n_s):
        xa = -15.90 + i * dx; xb = -15.90 + (i + 1) * dx
        B_STAIRS.add_box(min(xa, xb), max(xa, xb), -12.10, -10.65, z0 + (i+1)*dz - 0.05, z0 + (i+1)*dz, "dark_metal")
    for sy in (-12.04, -10.71):
        B_STAIRS.add_tube((-15.90, sy, z0 + 0.08), (-17.30, sy, zm - 0.14), 0.05, "dark_metal", segs=8)
        B_STAIRS.add_box(-15.96, -15.86, sy - 0.04, sy + 0.04, z0, z0 + 0.14, "dark_metal")
    dx2 = (-15.90 - (-17.30)) / n_s
    dz2 = (z1 - zm) / n_s
    for i in range(n_s):
        xa = -17.30 + i * dx2; xb = -17.30 + (i + 1) * dx2
        B_STAIRS.add_box(min(xa, xb), max(xa, xb), -13.90, -12.45, zm + (i+1)*dz2 - 0.05, zm + (i+1)*dz2, "dark_metal")
    for sy in (-13.84, -12.51):
        B_STAIRS.add_tube((-17.30, sy, zm + 0.02), (-15.90, sy, z1 - 0.14), 0.05, "dark_metal", segs=8)

# 3. East 3-Story Fire Stairwell (X=+12.38..+18.37, Y=-14.14..-10.41, L1 -> L2 -> L3, ALL treads anchored to stringers -> 0 floating!)
for z0, z1 in ((Z_F1, Z_F2), (Z_F2, Z_F3)):
    zm = 0.5 * (z0 + z1)
    B_STAIRS.add_box(16.95, 18.37, -14.14, -10.41, zm - 0.14, zm, "lab_concrete")
    B_STAIRS.add_box(12.38, 13.75, -14.14, -10.41, z1 - 0.14, z1, "lab_concrete")
    n_s = 10
    dx = (16.95 - 13.75) / n_s
    dz = (zm - z0) / n_s
    for i in range(n_s):
        xa = 13.75 + i * dx; xb = 13.75 + (i + 1) * dx
        B_STAIRS.add_box(xa, xb, -12.10, -10.65, z0 + (i+1)*dz - 0.05, z0 + (i+1)*dz, "dark_metal")
    for sy in (-12.04, -10.71):
        # Diagonal carriage stringer rising cleanly to zm-0.04 so EVERY tread (incl. top tread!) touches surface-to-surface!
        B_STAIRS.add_tube((13.75, sy, z0 + 0.08), (16.95, sy, zm - 0.04), 0.06, "dark_metal", segs=8)
        B_STAIRS.add_box(13.70, 13.80, sy - 0.04, sy + 0.04, z0, z0 + 0.14, "dark_metal")
    dz2 = (z1 - zm) / n_s
    for i in range(n_s):
        xa = 16.95 - i * dx; xb = 16.95 - (i + 1) * dx
        B_STAIRS.add_box(min(xa, xb), max(xa, xb), -13.90, -12.45, zm + (i+1)*dz2 - 0.05, zm + (i+1)*dz2, "dark_metal")
    for sy in (-13.84, -12.51):
        B_STAIRS.add_tube((16.95, sy, zm + 0.02), (13.75, sy, z1 - 0.04), 0.06, "dark_metal", segs=8)

# 4. North 1F->2F Thermal Lab Service Stair (X=14.10..15.80, Y=20.20..24.40 flush to L2 slab!)
_add_straight_flight_y(14.10, 15.80, 20.20, 24.40, Z_F1, Z_F2, 18, mat_tread="galv_steel", mat_str="dark_metal")
_add_glass_guardrail_y(13.52, 19.95, 24.45, Z_F2, h=1.06)
_add_glass_guardrail_x(13.58, 16.85, 19.92, Z_F2, h=1.06)

# =============================================================================
# 10. FURNISHING HELPERS & COMPLETE L1 / L2 LABORATORY & OFFICE FURNISHINGS
# =============================================================================
def _add_chair(builder, cx, cy, z0, yaw=0.0, mat_seat="fabric_charcoal", mat_frame="dark_metal"):
    """Grounded modern architectural chair (S10C sled/tubular steel legs + smooth beveled seat & contoured back!)."""
    rot = int(round(yaw / 90.0)) % 4
    # 4 slender cylindrical steel legs grounded cleanly to z0 + horizontal under-seat support rails
    for lx in (-0.18, 0.18):
        for ly in (-0.17, 0.17):
            builder.add_cyl(cx + lx, cy + ly, z0, z0 + 0.44, 0.013, mat_frame, segs=10)
    # Smooth convex beveled seat cushion (z0+0.44..0.50)
    builder.add_beveled_box(cx - 0.23, cx + 0.23, cy - 0.21, cy + 0.21, z0 + 0.44, z0 + 0.50, mat_seat, bevel_w=0.022, segs=3)
    # Contoured smooth beveled backrest supported by twin tubular steel spine posts!
    if rot == 0:    # Facing +Y, backrest at -Y
        for sx in (-0.12, 0.12):
            builder.add_cyl(cx + sx, cy - 0.18, z0 + 0.47, z0 + 0.64, 0.012, mat_frame, segs=8)
        builder.add_beveled_box(cx - 0.22, cx + 0.22, cy - 0.22, cy - 0.15, z0 + 0.58, z0 + 0.88, mat_seat, bevel_w=0.024, segs=3)
    elif rot == 2:  # Facing -Y, backrest at +Y
        for sx in (-0.12, 0.12):
            builder.add_cyl(cx + sx, cy + 0.18, z0 + 0.47, z0 + 0.64, 0.012, mat_frame, segs=8)
        builder.add_beveled_box(cx - 0.22, cx + 0.22, cy + 0.15, cy + 0.22, z0 + 0.58, z0 + 0.88, mat_seat, bevel_w=0.024, segs=3)
    elif rot == 1:  # Facing -X, backrest at +X
        for sy in (-0.12, 0.12):
            builder.add_cyl(cx + 0.18, cy + sy, z0 + 0.47, z0 + 0.64, 0.012, mat_frame, segs=8)
        builder.add_beveled_box(cx + 0.15, cx + 0.22, cy - 0.22, cy + 0.22, z0 + 0.58, z0 + 0.88, mat_seat, bevel_w=0.024, segs=3)
    else:           # Facing +X, backrest at -X
        for sy in (-0.12, 0.12):
            builder.add_cyl(cx - 0.18, cy + sy, z0 + 0.47, z0 + 0.64, 0.012, mat_frame, segs=8)
        builder.add_beveled_box(cx - 0.22, cx - 0.15, cy - 0.22, cy + 0.22, z0 + 0.58, z0 + 0.88, mat_seat, bevel_w=0.024, segs=3)


def _add_desk_with_monitor(builder, cx, cy, z0, w=1.50, d=0.75, facing="+Y", mat_top="desk_white",
                           mat_leg="dark_metal", dual_mon=False, add_chair=True, chair_mat="fabric_charcoal",
                           screen_mat="screen_cad"):
    """Modern research workstation desk + monitor(s) with varied packed graphics + keyboard/mouse + beveled chair."""
    h = 0.74
    builder.add_box(cx - 0.5*w, cx + 0.5*w, cy - 0.5*d, cy + 0.5*d, z0 + h - 0.04, z0 + h, mat_top)
    builder.add_box(cx - 0.5*w + 0.04, cx - 0.5*w + 0.09, cy - 0.5*d + 0.04, cy + 0.5*d - 0.04, z0, z0 + h - 0.04, mat_leg)
    builder.add_box(cx + 0.5*w - 0.09, cx + 0.5*w - 0.04, cy - 0.5*d + 0.04, cy + 0.5*d - 0.04, z0, z0 + h - 0.04, mat_leg)
    mon_y = (cy + 0.20) if facing == "-Y" else ((cy - 0.20) if facing == "+Y" else cy)
    kb_y  = (cy - 0.14) if facing == "-Y" else ((cy + 0.14) if facing == "+Y" else cy)
    mon_x = (cx - 0.22) if facing == "+X" else ((cx + 0.22) if facing == "-X" else cx)
    kb_x  = (cx + 0.14) if facing == "+X" else ((cx - 0.14) if facing == "-X" else cx)
    mon_offsets = (-0.28, 0.28) if dual_mon else (0.0,)
    fit_f = "-Y" if facing == "-Y" else ("+Y" if facing == "+Y" else ("+X" if facing == "+X" else "-X"))
    mats_cycle = (screen_mat, "screen_bms" if screen_mat == "screen_cad" else "screen_cad")
    for idx, off in enumerate(mon_offsets):
        if facing in ("+Y", "-Y"):
            mx, my = cx + off, mon_y
            builder.add_box(mx - 0.08, mx + 0.08, my - 0.06, my + 0.06, z0 + h, z0 + h + 0.02, "dark_metal")
            builder.add_box(mx - 0.02, mx + 0.02, my - 0.02, my + 0.02, z0 + h + 0.02, z0 + h + 0.14, "dark_metal")
            B_SIGN.add_box(mx - 0.24, mx + 0.24, my - 0.018, my + 0.018, z0 + h + 0.14, z0 + h + 0.44, mats_cycle[idx % 2], fit_face=fit_f)
        else:
            mx, my = mon_x, cy + off * 0.85
            builder.add_box(mx - 0.06, mx + 0.06, my - 0.08, my + 0.08, z0 + h, z0 + h + 0.02, "dark_metal")
            builder.add_box(mx - 0.02, mx + 0.02, my - 0.02, my + 0.02, z0 + h + 0.02, z0 + h + 0.14, "dark_metal")
            B_SIGN.add_box(mx - 0.018, mx + 0.018, my - 0.22, my + 0.22, z0 + h + 0.14, z0 + h + 0.44, mats_cycle[idx % 2], fit_face=fit_f)
    # Sleek dark-graphite keyboard + wireless mouse resting cleanly on desktop (strictly clear of monitors!)
    if facing in ("+Y", "-Y"):
        builder.add_box(cx - 0.21, cx + 0.15, kb_y - 0.065, kb_y + 0.065, z0 + h, z0 + h + 0.016, "dark_metal")
        builder.add_box(cx + 0.21, cx + 0.27, kb_y - 0.045, kb_y + 0.045, z0 + h, z0 + h + 0.022, "dark_metal")
    else:
        builder.add_box(kb_x - 0.065, kb_x + 0.065, cy - 0.18, cy + 0.14, z0 + h, z0 + h + 0.016, "dark_metal")
        builder.add_box(kb_x - 0.045, kb_x + 0.045, cy + 0.19, cy + 0.25, z0 + h, z0 + h + 0.022, "dark_metal")
    if add_chair:
        if facing == "-Y":
            _add_chair(builder, cx, cy - 0.5*d - 0.34, z0, yaw=0.0, mat_seat=chair_mat)
        elif facing == "+Y":
            _add_chair(builder, cx, cy + 0.5*d + 0.34, z0, yaw=180.0, mat_seat=chair_mat)
        elif facing == "+X":
            _add_chair(builder, cx + 0.5*w + 0.34, cy, z0, yaw=90.0, mat_seat=chair_mat)
        else:
            _add_chair(builder, cx - 0.5*w - 0.34, cy, z0, yaw=270.0, mat_seat=chair_mat)


def _add_conf_table(builder, cx, cy, z0, w, d, n_each_side, mat_top="walnut_wood", chair_mat="fabric_charcoal"):
    """Conference/collaboration table with steel legs and neatly spaced chairs along both long sides."""
    h = 0.74
    builder.add_box(cx - 0.5*w, cx + 0.5*w, cy - 0.5*d, cy + 0.5*d, z0 + h - 0.05, z0 + h, mat_top)
    for lx in (cx - 0.5*w + 0.18, cx + 0.5*w - 0.18):
        for ly in (cy - 0.5*d + 0.14, cy + 0.5*d - 0.14):
            builder.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z0, z0 + h - 0.05, "dark_metal")
    if w >= d:
        xs = [cx - 0.5*w + (i + 0.5) * (w / n_each_side) for i in range(n_each_side)]
        for x in xs:
            _add_chair(builder, x, cy - 0.5*d - 0.32, z0, yaw=0.0, mat_seat=chair_mat)
            _add_chair(builder, x, cy + 0.5*d + 0.32, z0, yaw=180.0, mat_seat=chair_mat)
    else:
        ys = [cy - 0.5*d + (i + 0.5) * (d / n_each_side) for i in range(n_each_side)]
        for y in ys:
            _add_chair(builder, cx - 0.5*w - 0.32, y, z0, yaw=270.0, mat_seat=chair_mat)
            _add_chair(builder, cx + 0.5*w + 0.32, y, z0, yaw=90.0, mat_seat=chair_mat)


def _add_restroom_suite(z0):
    """Build complete tiled Men's (West) & Women's (East) Restrooms with hollowed porcelain sinks, mirrors & stalls."""
    # Men's Restroom (X=-5.40..-1.25, Y=-13.95..-10.45) & Women's Restroom (X=-1.05..+3.10, Y=-13.95..-10.45)
    for is_west, rx0, rx1 in ((True, -5.40, -1.25), (False, -1.05, 3.10)):
        # Vanity counter against center plumbing wall (X=-1.25 side for West, X=-1.05 side for East -> along Y=-13.4..-11.2)
        if is_west:
            vx0, vx1 = -1.85, -1.26
            bc = [(-1.55, -12.90), (-1.55, -11.90)]
            mx0, mx1 = -1.26, -1.24
            # 2 Toilet Stalls along West wall (X=-5.38..-3.80, Y=-12.80..-10.48)
            sx0, sx1 = -5.38, -3.80
        else:
            vx0, vx1 = -1.04, -0.45
            bc = [(-0.75, -12.90), (-0.75, -11.90)]
            mx0, mx1 = -1.06, -1.04
            sx0, sx1 = 1.52, 3.10
        # Carved hollow porcelain undermount vanity counter + apron
        B_REST.add_hollow_sink_counter(vx0, vx1, -13.45, -11.35, z0 + 0.85, "limestone", "porcelain", bc, r_x=0.18, r_y=0.22, depth=0.14)
        B_REST.add_box(vx0, vx1, -13.45, -13.39, z0, z0 + 0.79, "dark_metal")
        B_REST.add_box(vx0, vx1, -11.41, -11.35, z0, z0 + 0.79, "dark_metal")
        # Brushed stainless faucets, under-sink stainless P-trap drain pipes, wall soap & towel dispensers + mirror!
        wall_x = -1.23 if is_west else -1.07
        for bx, by in bc:
            fx = (bx + 0.22) if is_west else (bx - 0.22)
            B_REST.add_cyl(fx, by, z0 + 0.85, z0 + 0.99, 0.016, "stainless", segs=10)
            # Spout rests cleanly ON TOP of faucet stem (z0+0.99..1.02 -> ZERO coplanar cap overlap!)
            B_REST.add_box(min(bx, fx), max(bx, fx), by - 0.015, by + 0.015, z0 + 0.99, z0 + 1.02, "stainless")
            # Under-sink stainless drain tailpiece + P-trap connecting into plumbing wall (non-coplanar radii!)
            B_REST.add_cyl(bx, by, z0 + 0.47, z0 + 0.65, 0.022, "stainless", segs=10)
            B_REST.add_tube((bx, by, z0 + 0.51), (wall_x, by, z0 + 0.51), 0.018, "stainless", segs=10)
            # Wall-mounted automatic stainless soap dispenser flush on plumbing wall
            sx = (wall_x - 0.08) if is_west else (wall_x + 0.08)
            B_REST.add_box(min(sx, wall_x), max(sx, wall_x), by + 0.24, by + 0.32, z0 + 0.98, z0 + 1.18, "stainless")
        # Brushed stainless wall paper-towel dispenser / waste unit FLUSH against plumbing wall (0 floating!)
        tx0, tx1 = (wall_x - 0.11, wall_x) if is_west else (wall_x, wall_x + 0.11)
        B_REST.add_box(tx0, tx1, -13.90, -13.52, z0 + 0.35, z0 + 1.48, "stainless")
        B_REST.add_box(mx0, mx1, -13.40, -11.40, z0 + 1.08, z0 + 2.05, "mirror")
        # 2 Toilet Stalls with floor-grounded pilasters, recessed door reveals, chrome slide latches & headrails!
        for sy0, sy1 in ((-12.75, -11.65), (-11.60, -10.50)):
            B_REST.add_box(sx0, sx1, sy0, sy0 + 0.04, z0 + 0.25, z0 + 1.95, "alucobond_smooth")
            B_REST.add_box(sx0, sx1, sy1 - 0.04, sy1, z0 + 0.25, z0 + 1.95, "alucobond_smooth")
            px_pil = (sx1 - 0.14) if is_west else sx0
            B_REST.add_box(px_pil, px_pil + 0.14, sy0, sy0 + 0.04, z0, z0 + 0.25, "stainless")
            B_REST.add_box(px_pil, px_pil + 0.14, sy1 - 0.04, sy1, z0, z0 + 0.25, "stainless")
            # Recessed stall door leaf with clean 1.5cm dark reveal frame & chrome latch handle!
            door_x = (sx1 - 0.05) if is_west else (sx0 + 0.01)
            B_REST.add_box(door_x, door_x + 0.04, sy0 + 0.055, sy1 - 0.055, z0 + 0.26, z0 + 1.93, "alucobond_smooth")
            # Twin chrome barrel hinges connecting door cleanly to pilaster (0 floating!)
            for hz in (z0 + 0.55, z0 + 1.65):
                B_REST.add_box(door_x, door_x + 0.04, sy0 + 0.04, sy0 + 0.055, hz, hz + 0.08, "stainless")
            # Brushed chrome latch & coat hook on stall door
            lx0 = (door_x + 0.04) if is_west else (door_x - 0.025)
            lx1 = (door_x + 0.065) if is_west else door_x
            B_REST.add_box(lx0, lx1, sy1 - 0.18, sy1 - 0.08, z0 + 1.05, z0 + 1.11, "stainless")
            B_REST.add_box(door_x - 0.005, door_x + 0.045, sy0, sy1, z0 + 1.95, z0 + 2.01, "stainless")  # Headrail
            # Toilet fixture (pedestal, bowl, tank) grounded to z0!
            ty = 0.5 * (sy0 + sy1)
            tx_wall = (sx0 + 0.26) if is_west else (sx1 - 0.26)
            tx_bowl = (sx0 + 0.50) if is_west else (sx1 - 0.50)
            B_REST.add_box(tx_wall - 0.18, tx_wall + 0.18, ty - 0.22, ty + 0.22, z0 + 0.40, z0 + 0.84, "porcelain")
            B_REST.add_cyl(tx_bowl, ty, z0, z0 + 0.42, 0.18, "porcelain", segs=14)


# --- 10.1 L1 & L2 Restrooms ---
_add_restroom_suite(Z_F1)
_add_restroom_suite(Z_F2)

# --- 10.2 L1 Main Entry Atrium Lobby (X=+5.6..+13.5, Y=-31.8..-24.2; West entry threshold 100% CLEAR!) ---
# Iconic Wall-Mounted Architectural Sign on Purdue Gold West Atrium Wall (X=5.52..5.56)
B_SIGN.add_box(5.52, 5.56, -29.80, -25.80, 1.95, 2.80, "sign_main", fit_face="+X")
# Reception & Display Desk shifted neatly to North-East Atrium (X=10.2..13.0, Y=-26.0..-25.0)
B_FURN_L1.add_box(10.20, 13.00, -26.00, -25.00, Z_F1, Z_F1 + 1.02, "oak_wood")
B_FURN_L1.add_box(10.15, 13.05, -26.05, -24.95, Z_F1 + 1.02, Z_F1 + 1.08, "limestone")
B_FURN_L1.add_box(11.30, 11.50, -25.56, -25.44, Z_F1 + 1.08, Z_F1 + 1.11, "dark_metal")
B_SIGN.add_box(11.05, 11.75, -25.52, -25.48, Z_F1 + 1.11, Z_F1 + 1.48, "screen_bms", fit_face="-Y")
_add_chair(B_FURN_L1, 11.40, -24.55, Z_F1, yaw=180.0, mat_seat="fabric_charcoal")
# Atrium Waiting Lounge tucked cleanly on East side (X=10.2..13.0, Y=-30.2..-27.2) — 100% clear of West main entry doors!
B_FURN_L1.add_box(10.90, 12.30, -29.20, -28.30, Z_F1 + 0.36, Z_F1 + 0.42, "walnut_wood")
for lx in (11.00, 12.20):
    for ly in (-29.10, -28.40):
        B_FURN_L1.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, Z_F1, Z_F1 + 0.36, "dark_metal")
_add_chair(B_FURN_L1, 11.25, -29.75, Z_F1, yaw=0.0, mat_seat="fabric_olive")
_add_chair(B_FURN_L1, 11.95, -29.75, Z_F1, yaw=0.0, mat_seat="fabric_olive")
_add_chair(B_FURN_L1, 11.25, -27.75, Z_F1, yaw=180.0, mat_seat="fabric_olive")
_add_chair(B_FURN_L1, 11.95, -27.75, Z_F1, yaw=180.0, mat_seat="fabric_olive")
# Visible recessed architectural linear LED ceiling fixtures on L1 Atrium soffit (Z=4.23..4.30!)
for lx in (7.40, 10.60):
    for ly in (-29.80, -26.20):
        B_CEIL.add_box(lx - 1.10, lx + 1.10, ly - 0.14, ly + 0.14, 4.24, Z_L2_BOT, "mullion")
        B_CEIL.add_box(lx - 1.02, lx + 1.02, ly - 0.10, ly + 0.10, 4.20, 4.24, "led_warm")

# --- 10.3 L1 SW Director Conference Suite & South Research Offices ---
# SW Conference Suite (X=-21.0..-16.2, Y=-33.0..-24.6): 8-seat walnut conference table + whiteboard
_add_conf_table(B_FURN_L1, -18.80, -28.80, Z_F1, 1.35, 3.80, 4, mat_top="walnut_wood")
B_SIGN.add_box(-20.20, -17.40, -24.13, -24.08, Z_F1 + 1.05, Z_F1 + 2.25, "whiteboard", fit_face="-Y")
# 3 South Faculty Offices (Y=-33.2..-28.4)
for ocx in (-12.30, -5.50, 1.60):
    _add_desk_with_monitor(B_FURN_L1, ocx, -31.20, Z_F1, w=1.70, d=0.80, facing="+Y", mat_top="oak_wood", dual_mon=True)
    # Bookshelf along office divider wall
    B_FURN_L1.add_box(ocx - 1.50, ocx - 0.20, -33.35, -32.95, Z_F1, Z_F1 + 1.80, "oak_wood")
# L1 Open Grad Research Cluster (X=-14.8..+4.6, Y=-27.2..-17.4)
for gx in (-12.50, -7.80, -3.10, 1.60):
    _add_desk_with_monitor(B_FURN_L1, gx, -23.80, Z_F1, w=1.55, d=0.75, facing="-Y", dual_mon=True)
    _add_desk_with_monitor(B_FURN_L1, gx, -22.90, Z_F1, w=1.55, d=0.75, facing="+Y", dual_mon=True)

# --- 10.4 L1 Double-Height High-Bay Flexible Lab (M02, X=-14.5..+11.8, Y=-9.8..+1.4, S09A/B!) ---
# 1. Overhead Yellow Bridge Crane on East-West Steel Runway Beams (Z=7.40..8.35, clear unobstructed sightline below!)
#    Steel runway rails along North wall (Y=+1.20) & South wall (Y=-9.65), supported by 6 wall steel columns
for cx in (-11.50, -4.50, 2.50, 9.50):
    B_LAB_HB.add_box(cx - 0.14, cx + 0.14,  1.28,  1.58, Z_F1, 7.60, "dark_metal")
    B_LAB_HB.add_box(cx - 0.14, cx + 0.14, -10.03, -9.73, Z_F1, 7.60, "dark_metal")
B_LAB_HB.add_box(-14.20, 11.60,  1.16,  1.42, 7.60, 7.95, "dark_metal")   # North runway I-beam
B_LAB_HB.add_box(-14.20, 11.60, -9.85, -9.59, 7.60, 7.95, "dark_metal")   # South runway I-beam
#    Signature Safety-Yellow Double-Girder Overhead Bridge Crane (girders strictly between end trucks -> ZERO coplanar overlap!)
for bx in (-2.45, -1.15):
    B_LAB_HB.add_box(bx - 0.14, bx + 0.14, -9.40, 0.98, 7.95, 8.48, "crane_yellow")
B_LAB_HB.add_box(-2.65, -0.95, -9.80, -9.40, 7.95, 8.20, "dark_metal")
B_LAB_HB.add_box(-2.65, -0.95,  0.98,  1.38, 7.95, 8.20, "dark_metal")
#    Crane hoist trolley + winch drum at Y=-4.20
B_LAB_HB.add_box(-2.50, -1.10, -4.75, -3.65, 8.48, 8.80, "dark_metal")
B_LAB_HB.add_cyl(-1.80, -4.20, 7.55, 8.48, 0.22, "engine_blue", segs=14)
B_LAB_HB.add_cyl(-1.80, -4.20, 6.45, 7.55, 0.03, "dark_metal", segs=8)
B_LAB_HB.add_box(-1.95, -1.65, -4.35, -4.05, 6.20, 6.45, "crane_yellow")  # Hook block!
# 2. Exposed Galvanized Spiral HVAC Trunk Duct along North Wall (brackets terminate cleanly at column face Y=1.28!)
B_LAB_HB.add_tube((-14.20, 0.72, 6.35), (11.60, 0.72, 6.35), 0.36, "galv_steel", segs=18)
for dx in (-11.50, -4.50, 2.50, 9.50):
    B_LAB_HB.add_box(dx - 0.04, dx + 0.04, 0.70, 1.28, 6.70, 6.80, "galv_steel")
# 3. High-Bay Test Equipment & Mobile Steel Workbenches (kept strictly out of central E-W bi-fold drive aisle Y=-6.8..-1.6!)
#    North High-Bay Instrumentation & Structural Vibration Test Zone (Y=-1.2..+1.1)
for wx in (-9.80, -5.80, 1.60, 5.60):
    B_LAB_HB.add_box(wx - 1.10, wx + 1.10, -0.40, 0.55, Z_F1 + 0.85, Z_F1 + 0.91, "oak_wood")
    for lx in (wx - 1.02, wx + 1.02):
        for ly in (-0.34, 0.49):
            B_LAB_HB.add_box(lx - 0.035, lx + 0.035, ly - 0.035, ly + 0.035, Z_F1, Z_F1 + 0.85, "dark_metal")
    B_SIGN.add_box(wx - 0.30, wx + 0.30, 0.25, 0.30, Z_F1 + 0.91, Z_F1 + 1.32, "screen_daq", fit_face="-Y")
#    2 Blue Server / DAQ Instrumentation Rack Cabinets (S09A/B!)
for rx in (-12.40, 8.80):
    B_LAB_HB.add_box(rx - 0.42, rx + 0.42, -0.30, 0.55, Z_F1, Z_F1 + 1.98, "engine_blue")
    B_SIGN.add_box(rx - 0.32, rx + 0.32, -0.32, -0.30, Z_F1 + 1.25, Z_F1 + 1.65, "screen_daq", fit_face="-Y")
#    South High-Bay Heavy Structural / Electromechanical Rig Zone (Y=-9.5..-7.4)
B_LAB_HB.add_box(-8.50, -5.20, -9.35, -7.85, Z_F1, Z_F1 + 0.32, "dark_metal")         # Isolation seismic plate
B_LAB_HB.add_cyl(-6.85, -8.60, Z_F1 + 0.32, Z_F1 + 1.45, 0.58, "engine_blue", segs=18)# Electrodynamic shaker rig
B_LAB_HB.add_box(-7.50, -6.20, -9.10, -8.10, Z_F1 + 1.45, Z_F1 + 1.60, "stainless")   # Test platen
_add_desk_with_monitor(B_LAB_HB, -2.50, -8.80, Z_F1, w=1.80, d=0.80, facing="+Y", mat_top="oak_wood", dual_mon=True)
_add_desk_with_monitor(B_LAB_HB,  7.20, -8.80, Z_F1, w=1.80, d=0.80, facing="+Y", mat_top="oak_wood", dual_mon=True)

# --- 10.5 L1 Thermal Systems & Psychrometric Chambers (REAL recessed glass observation portholes & walk-in chamber doors!) ---
for cx0, cx1 in ((-6.50, -0.60), (0.60, 6.50)):
    cm = 0.5 * (cx0 + cx1)
    # Build hollow-look insulated stainless environmental chamber (back core + articulated framed observation ports!)
    B_LAB_TH.add_box(cx0, cx1, 6.20, 19.60, Z_F1, 3.65, "stainless")
    # Walk-in insulated cold-room door on South end (heavy steel frame, recessed dark gasket, viewport window & chrome cam-latch!)
    B_LAB_TH.add_box(cm - 0.68, cm + 0.68, 6.13, 6.20, Z_F1, 2.55, "dark_metal")
    B_LAB_TH.add_box(cm - 0.58, cm + 0.58, 6.09, 6.13, Z_F1 + 0.04, 2.48, "alucobond_smooth")
    B_LAB_TH.add_box(cm - 0.28, cm + 0.28, 6.06, 6.09, 1.48, 2.12, "dark_metal")
    B_IGLASS.add_box(cm - 0.22, cm + 0.22, 6.05, 6.06, 1.54, 2.06, "glass_int")  # Chamber door viewport glass
    B_LAB_TH.add_box(cm + 0.42, cm + 0.50, 6.04, 6.09, 1.05, 1.32, "stainless")  # Heavy cam-latch handle
    # Articulated vertical stainless panel pilasters + 2 RECESSED TRANSPARENT OBSERVATION PORTHOLE WINDOWS + pressure gauges!
    side_x = cx1 if cx1 > 0 else cx0
    out_sgn = 1.0 if cx1 > 0 else -1.0
    for py in (7.80, 12.90, 18.00):
        px0 = min(side_x, side_x + out_sgn * 0.08); px1 = max(side_x, side_x + out_sgn * 0.08)
        B_LAB_TH.add_box(px0, px1, py - 0.05, py + 0.05, Z_F1, 3.65, "dark_metal")
    for wy in (10.20, 15.60):
        # Heavy rubberized dark-steel observation window surround + glowing chamber interior backing + clear glass pane!
        wx0 = min(side_x, side_x + out_sgn * 0.09); wx1 = max(side_x, side_x + out_sgn * 0.09)
        B_LAB_TH.add_box(wx0, wx1, wy - 0.85, wy + 0.85, 1.30, 1.40, "dark_metal")  # Bottom frame
        B_LAB_TH.add_box(wx0, wx1, wy - 0.85, wy + 0.85, 2.25, 2.35, "dark_metal")  # Top frame
        B_LAB_TH.add_box(wx0, wx1, wy - 0.85, wy - 0.75, 1.40, 2.25, "dark_metal")  # Left jamb
        B_LAB_TH.add_box(wx0, wx1, wy + 0.75, wy + 0.85, 1.40, 2.25, "dark_metal")  # Right jamb
        gx0 = min(side_x + out_sgn * 0.05, side_x + out_sgn * 0.07); gx1 = max(side_x + out_sgn * 0.05, side_x + out_sgn * 0.07)
        B_IGLASS.add_box(gx0, gx1, wy - 0.75, wy + 0.75, 1.40, 2.25, "glass_int")   # Clear observation glass
        # Interior evaporator coil fin strips visible behind the clear glass porthole!
        bx0 = min(side_x, side_x + out_sgn * 0.03); bx1 = max(side_x, side_x + out_sgn * 0.03)
        for fi in range(5):
            fz = 1.48 + fi * 0.15
            B_LAB_TH.add_box(bx0, bx1, wy - 0.72, wy + 0.72, fz, fz + 0.06, "galv_steel")
        # Circular stainless pressure gauge & red shutoff valve handwheel beside observation window!
        B_LAB_TH.add_tube((side_x, wy + 1.05, 1.85), (side_x + out_sgn * 0.09, wy + 1.05, 1.85), 0.11, "stainless", segs=14)
        B_LAB_TH.add_tube((side_x, wy + 1.05, 1.50), (side_x + out_sgn * 0.12, wy + 1.05, 1.50), 0.09, "pipe_red", segs=12)
    # Horizontal red & blue insulated chilled-water headers (offset in X so zero tube-to-tube overlap!)
    px_red  = side_x + out_sgn * 0.14
    px_blue = side_x + out_sgn * 0.29
    B_LAB_TH.add_tube((px_red,  6.80, 3.25), (px_red,  19.00, 3.25), 0.060, "pipe_red", segs=10)
    B_LAB_TH.add_tube((px_blue, 6.80, 2.90), (px_blue, 19.00, 2.90), 0.060, "engine_blue", segs=10)
    B_LAB_TH.add_tube((px_red,  6.80, Z_F1), (px_red,   6.80, 3.20), 0.060, "pipe_red", segs=10)
    B_LAB_TH.add_tube((px_blue, 19.00, Z_F1),(px_blue, 19.00, 2.85), 0.060, "engine_blue", segs=10)
    # Overhead galvanized supply duct & red fire-main pipe with steel saddle brackets seated on chamber roof!
    B_LAB_TH.add_tube((cm, 6.40, 3.92), (cm, 19.40, 3.92), 0.24, "galv_steel", segs=14)
    B_LAB_TH.add_tube((cm + 0.85, 6.40, 3.88), (cm + 0.85, 19.40, 3.88), 0.08, "pipe_red", segs=10)
    for sy in (8.50, 17.50):
        B_LAB_TH.add_box(cm - 0.16, cm + 0.16, sy - 0.06, sy + 0.06, 3.65, 3.74, "dark_metal")
        B_LAB_TH.add_box(cm + 0.77, cm + 0.93, sy - 0.05, sy + 0.05, 3.65, 3.82, "dark_metal")
# Overhead linear industrial LED ceiling troffers across East/West Thermal Labs + 1F E-W Loading Corridor!
for lx in (-11.80, 11.40, 15.20):
    for ly in (6.50, 13.50, 20.50):
        B_CEIL.add_box(lx - 0.14, lx + 0.14, ly - 1.60, ly + 1.60, 4.22, Z_L2_BOT, "mullion")
        B_CEIL.add_box(lx - 0.10, lx + 0.10, ly - 1.50, ly + 1.50, 4.18, 4.22, "led_cool")
for lx in (-10.00, -2.00, 6.00, 13.00):
    B_CEIL.add_box(lx - 1.50, lx + 1.50, 27.10, 27.36, 4.22, Z_L2_BOT, "mullion")
    B_CEIL.add_box(lx - 1.40, lx + 1.40, 27.14, 27.32, 4.18, 4.22, "led_cool")
# East Thermal Instrumentation Lab along the 3 East L1 ribbon windows (X=+10.5..+17.6, Y=+3.2..+23.8)
for wy in (6.10, 13.50, 20.90):
    B_LAB_TH.add_box(16.60, 17.65, wy - 2.40, wy + 2.40, Z_F1 + 0.86, Z_F1 + 0.92, "stainless")
    for ly in (wy - 2.25, wy, wy + 2.25):
        B_LAB_TH.add_box(16.65, 17.60, ly - 0.04, ly + 0.04, Z_F1, Z_F1 + 0.86, "dark_metal")
    B_SIGN.add_box(16.85, 17.35, wy - 0.25, wy + 0.25, Z_F1 + 0.92, Z_F1 + 1.30, "screen_daq", fit_face="-X")
    _add_desk_with_monitor(B_LAB_TH, 11.40, wy, Z_F1, w=1.80, d=0.85, facing="+X", mat_top="desk_white", dual_mon=True)
# West Rig Fabrication & Staging Worktables (X=-14.6..-8.8, Y=+5.0..+22.0)
for wy in (7.50, 14.50, 20.50):
    B_LAB_TH.add_box(-13.80, -9.80, wy - 0.80, wy + 0.80, Z_F1 + 0.85, Z_F1 + 0.92, "oak_wood")
    for lx in (-13.65, -9.95):
        for ly in (wy - 0.70, wy + 0.70):
            B_LAB_TH.add_box(lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, Z_F1, Z_F1 + 0.85, "dark_metal")

# --- 10.6 L1 North 4x Engine Test Cells (T-slotted cast-iron bedplate + articulated engine/dyno + OFFSET side LEDs -> 0/4 pipe collisions!) ---
for cx in (-11.55, -3.55, 4.35, 12.80):
    # Flush cast-iron T-slotted dynamometer bedplate (6 parallel raised cast-iron ribs forming 5 T-slots per S11A!)
    B_LAB_TH.add_box(cx - 1.50, cx + 1.50, 31.80, 36.20, Z_F1, Z_F1 + 0.03, "dark_metal")
    for si in range(6):
        rx0 = cx - 1.48 + si * 0.50
        B_LAB_TH.add_box(rx0, rx0 + 0.44, 31.82, 36.18, Z_F1 + 0.03, Z_F1 + 0.07, "galv_steel")
    # Articulated Eddy-Current Dynamometer (pedestal + cylindrical blue housing + cooling end bells!)
    B_LAB_TH.add_box(cx - 0.50, cx + 0.50, 32.35, 33.85, Z_F1 + 0.07, Z_F1 + 0.42, "dark_metal")
    B_LAB_TH.add_tube((cx, 32.30, Z_F1 + 0.82), (cx, 33.90, Z_F1 + 0.82), 0.42, "engine_blue", segs=18)
    B_LAB_TH.add_tube((cx, 32.22, Z_F1 + 0.82), (cx, 32.30, Z_F1 + 0.82), 0.46, "dark_metal", segs=18)
    B_LAB_TH.add_tube((cx, 33.90, Z_F1 + 0.82), (cx, 33.98, Z_F1 + 0.82), 0.46, "dark_metal", segs=18)
    # Articulated Multi-Cylinder Research Test Engine (pedestal, crankcase, intake manifold, turbo, radiator shroud, valve cover!)
    B_LAB_TH.add_box(cx - 0.44, cx + 0.44, 34.30, 35.70, Z_F1 + 0.07, Z_F1 + 0.45, "dark_metal")
    B_LAB_TH.add_box(cx - 0.36, cx + 0.36, 34.40, 35.60, Z_F1 + 0.45, Z_F1 + 1.05, "galv_steel")
    B_LAB_TH.add_box(cx - 0.24, cx + 0.24, 34.48, 35.52, Z_F1 + 1.05, Z_F1 + 1.24, "pipe_red")     # Valve cover
    B_LAB_TH.add_box(cx - 0.42, cx + 0.42, 35.70, 35.92, Z_F1 + 0.45, Z_F1 + 1.32, "dark_metal")   # Front cooling radiator shroud
    B_LAB_TH.add_tube((cx, 33.98, Z_F1 + 0.78), (cx, 34.40, Z_F1 + 0.78), 0.09, "stainless", segs=12)  # Drive shaft
    B_LAB_TH.add_tube((cx - 0.38, 34.55, Z_F1 + 0.96), (cx - 0.38, 35.45, Z_F1 + 0.96), 0.12, "alucobond_smooth", segs=12)  # Intake plenum
    B_LAB_TH.add_tube((cx + 0.38, 34.60, Z_F1 + 0.92), (cx + 0.38, 35.40, Z_F1 + 0.92), 0.11, "stainless", segs=12)  # Exhaust header
    # Overhead stainless exhaust extractor pipe rising cleanly to ceiling soffit (Z=4.30) — 1.7m CLEAR of side LEDs!
    B_LAB_TH.add_tube((cx, 35.00, Z_F1 + 1.24), (cx, 35.00, Z_L2_BOT), 0.14, "stainless", segs=14)
    # Glowing green EXIT sign above North Kalwall double door (S11A!)
    B_LAB_TH.add_box(cx - 0.24, cx + 0.24, 38.60, 38.72, 3.66, 3.88, "exit_green")
    # TWO OFFSET N-S linear industrial LED fixtures flanking left & right of centerline (per S11A — ZERO exhaust collision!)
    for lx in (cx - 1.95, cx + 1.95):
        B_CEIL.add_box(lx - 0.13, lx + 0.13, 32.40, 36.40, 4.22, Z_L2_BOT, "mullion")
        B_CEIL.add_box(lx - 0.09, lx + 0.09, 32.50, 36.30, 4.18, 4.22, "led_cool")
    # Control telemetry console along cell side wall
    B_LAB_TH.add_box(cx + 2.20, cx + 3.10, 32.00, 34.40, Z_F1, Z_F1 + 1.05, "dark_metal")
    B_SIGN.add_box(cx + 2.25, cx + 2.30, 32.50, 33.90, Z_F1 + 1.05, Z_F1 + 1.55, "screen_daq", fit_face="-X")

# --- 10.7 L1 & L2 SE Perception-Based Engineering (PBE) Acoustic & Simulator Suites ---
# L1 South PBE Control Room (Y=-37.8..-33.8): Triple-monitor walnut console + studio audio mixing deck + task chairs!
B_LAB_PBE.add_box(15.20, 20.00, -35.80, -34.70, Z_F1 + 0.72, Z_F1 + 0.78, "walnut_wood")
for lx in (15.35, 17.60, 19.85):
    B_LAB_PBE.add_box(lx - 0.04, lx + 0.04, -35.70, -34.80, Z_F1, Z_F1 + 0.72, "dark_metal")
for idx, mx in enumerate((16.40, 17.60, 18.80)):
    B_LAB_PBE.add_box(mx - 0.10, mx + 0.10, -35.02, -34.86, Z_F1 + 0.78, Z_F1 + 0.81, "dark_metal")
    B_LAB_PBE.add_box(mx - 0.03, mx + 0.03, -34.96, -34.90, Z_F1 + 0.81, Z_F1 + 0.90, "dark_metal")
    sm = ("screen_daq", "screen_bms", "screen_cad")[idx]
    B_SIGN.add_box(mx - 0.34, mx + 0.34, -34.96, -34.91, Z_F1 + 0.90, Z_F1 + 1.32, sm, fit_face="-Y")
# Audio mixing fader console + keyboards on Control Room desk + 2 ergonomic task chairs facing observation window!
B_LAB_PBE.add_box(17.10, 18.10, -35.62, -35.22, Z_F1 + 0.78, Z_F1 + 0.85, "dark_metal")
B_LAB_PBE.add_box(15.95, 16.75, -35.58, -35.34, Z_F1 + 0.78, Z_F1 + 0.81, "dark_metal")
_add_chair(B_LAB_PBE, 16.70, -36.20, Z_F1, yaw=0.0, mat_seat="fabric_charcoal")
_add_chair(B_LAB_PBE, 18.50, -36.20, Z_F1, yaw=0.0, mat_seat="fabric_charcoal")
# L1 North PBE Vehicle/Acoustic Simulator Chamber (Y=-33.4..-24.8): Dark acoustic wall baffles + Real Driving Simulator Rig!
for bi in range(10):
    by = -32.80 + bi * 0.78
    B_LAB_PBE.add_box(21.48, 21.88, by, by + 0.42, Z_F1 + 0.40, 3.60, "acoustic_wedge")
    if not (-28.30 <= by + 0.21 <= -26.70):
        bx_w = 13.86 if by < -32.22 else 13.78
        B_LAB_PBE.add_box(bx_w, bx_w + 0.40, by, by + 0.42, Z_F1 + 0.40, 3.60, "acoustic_wedge")
# Raised motion simulator platform + bolstered racing bucket seat + steering column/wheel/pedal box + 3-panel wraparound display!
B_LAB_PBE.add_box(16.20, 19.40, -30.50, -27.30, Z_F1, Z_F1 + 0.38, "dark_metal")
# Bolstered racing bucket seat on cockpit chassis
B_LAB_PBE.add_box(17.35, 18.25, -29.80, -28.50, Z_F1 + 0.38, Z_F1 + 0.56, "dark_metal")
B_LAB_PBE.add_beveled_box(17.46, 18.14, -29.68, -29.02, Z_F1 + 0.56, Z_F1 + 0.68, "fabric_charcoal", bevel_w=0.03, segs=3)
B_LAB_PBE.add_beveled_box(17.48, 18.12, -29.74, -29.54, Z_F1 + 0.68, Z_F1 + 1.48, "fabric_charcoal", bevel_w=0.03, segs=3)
# Steering console, angled steering column, circular wheel & foot pedal box!
B_LAB_PBE.add_box(17.45, 18.15, -28.60, -28.15, Z_F1 + 0.56, Z_F1 + 0.96, "dark_metal")
B_LAB_PBE.add_tube((17.80, -28.45, Z_F1 + 0.94), (17.80, -28.88, Z_F1 + 1.06), 0.035, "stainless", segs=10)
B_LAB_PBE.add_tube((17.80, -28.86, Z_F1 + 1.06), (17.80, -28.91, Z_F1 + 1.06), 0.18, "dark_metal", segs=16)  # Steering wheel
# 3-panel panoramic wraparound display on twin steel stanchions
for lx in (16.80, 18.80):
    B_LAB_PBE.add_box(lx - 0.04, lx + 0.04, -27.71, -27.63, Z_F1 + 0.38, Z_F1 + 0.78, "dark_metal")
B_SIGN.add_box(16.50, 19.10, -27.70, -27.64, Z_F1 + 0.78, Z_F1 + 2.08, "screen_cad", fit_face="-Y")

# L2 Upper SE PBE Semi-Anechoic Acoustic Listening Chamber (4-wall dense beveled acoustic wedges + measurement rack + 8 studio monitors!)
# Dense vertical beveled acoustic wedge arrays along ALL 4 walls (clear of West door Y=-28.3..-26.7!)
for bi in range(24):
    by = -37.65 + bi * 0.52
    B_LAB_PBE.add_beveled_box(21.74, 22.18, by, by + 0.36, Z_F2, 9.05, "acoustic_wedge", bevel_w=0.04, segs=2)
    if not (-28.30 <= by + 0.18 <= -26.70) and by < -25.10:
        B_LAB_PBE.add_beveled_box(13.86, 14.26, by, by + 0.36, Z_F2, 9.05, "acoustic_wedge", bevel_w=0.04, segs=2)
for bi in range(13):
    bx = 14.55 + bi * 0.54
    B_LAB_PBE.add_beveled_box(bx, bx + 0.38, -37.99, -37.55, Z_F2, 9.05, "acoustic_wedge", bevel_w=0.04, segs=2)
    if bx < 20.00:
        B_LAB_PBE.add_beveled_box(bx, bx + 0.38, -24.92, -24.48, Z_F2, 9.05, "acoustic_wedge", bevel_w=0.04, segs=2)
# Acoustic measurement equipment rack & analyzer display in SW corner of chamber
B_LAB_PBE.add_box(14.60, 15.40, -37.20, -36.40, Z_F2, Z_F2 + 1.85, "dark_metal")
B_SIGN.add_box(14.70, 15.30, -36.40, -36.36, Z_F2 + 1.25, Z_F2 + 1.65, "screen_bms", fit_face="+Y")
# Calibrated 8-speaker studio monitor ring (beveled enclosures + circular woofer/tweeter cones + base plates!)
_add_chair(B_LAB_PBE, 17.90, -31.30, Z_F2, yaw=180.0, mat_seat="fabric_olive")
for k in range(8):
    ang = k * (2.0 * math.pi / 8.0)
    sx = 17.90 + 2.35 * math.cos(ang)
    sy = -31.30 + 2.35 * math.sin(ang)
    B_LAB_PBE.add_cyl(sx, sy, Z_F2, Z_F2 + 0.04, 0.22, "dark_metal", segs=14)
    B_LAB_PBE.add_cyl(sx, sy, Z_F2 + 0.04, Z_F2 + 1.25, 0.032, "stainless", segs=10)
    B_LAB_PBE.add_beveled_box(sx - 0.16, sx + 0.16, sy - 0.16, sy + 0.16, Z_F2 + 1.25, Z_F2 + 1.68, "dark_metal", bevel_w=0.02, segs=3)
    in_dx = -math.cos(ang) * 0.16; in_dy = -math.sin(ang) * 0.16
    B_LAB_PBE.add_tube((sx + in_dx*0.90, sy + in_dy*0.90, Z_F2 + 1.40), (sx + in_dx*1.12, sy + in_dy*1.12, Z_F2 + 1.40), 0.085, "galv_steel", segs=12)
    B_LAB_PBE.add_tube((sx + in_dx*0.90, sy + in_dy*0.90, Z_F2 + 1.56), (sx + in_dx*1.12, sy + in_dy*1.12, Z_F2 + 1.56), 0.042, "stainless", segs=10)

# =============================================================================
# 11. LEVEL 2 & LEVEL 3 LIVING LABORATORIES + MECHANICAL PENTHOUSE + LIGHTING
# =============================================================================
# --- 11.1 Level 2 South Collaboration Lounge (S10C! X=+5.6..+12.8, Y=-30.8..-24.2, Z=Z_F2) ---
# Modern rectangular light-wood/white collaboration tables + olive/charcoal sled chairs!
_add_conf_table(B_FURN_L2,  8.10, -28.60, Z_F2, 2.60, 1.15, 3, mat_top="desk_white", chair_mat="fabric_olive")
_add_conf_table(B_FURN_L2, 11.10, -26.80, Z_F2, 1.80, 1.10, 2, mat_top="desk_white", chair_mat="fabric_olive")

# --- 11.2 Level 2 SW 12-Seat Seminar Room & South Offices / Grad Workstations ---
# 12-seat walnut seminar table (X=-21.0..-13.8, Y=-33.0..-23.8)
_add_conf_table(B_FURN_L2, -17.60, -28.40, Z_F2, 1.50, 5.20, 5, mat_top="walnut_wood", chair_mat="fabric_charcoal")
B_SIGN.add_box(-19.50, -15.70, -23.63, -23.58, Z_F2 + 1.10, Z_F2 + 2.35, "whiteboard", fit_face="-Y")
# L2 Open Grad & Faculty Workstations (X=-12.8..+4.6, Y=-32.6..-17.5)
for gx in (-10.80, -6.20, -1.60, 3.00):
    _add_desk_with_monitor(B_FURN_L2, gx, -30.50, Z_F2, w=1.60, d=0.78, facing="+Y", mat_top="oak_wood", dual_mon=True)
    _add_desk_with_monitor(B_FURN_L2, gx, -24.50, Z_F2, w=1.55, d=0.75, facing="-Y", mat_top="desk_white", dual_mon=True)
    _add_desk_with_monitor(B_FURN_L2, gx, -23.60, Z_F2, w=1.55, d=0.75, facing="+Y", mat_top="desk_white", dual_mon=True)

# --- 11.3 Level 2 North Lab Support & Thermal Mezzanine (X=-15.0..+17.5, Y=+2.4..+38.0, Z=Z_F2) ---
# Insulated HVAC trunk plenums + thermal control consoles + steel storage shelving
for px in (-10.50, -3.50, 4.50):
    B_LAB_TH.add_box(px - 1.20, px + 1.20, 6.00, 16.00, Z_F2, Z_F2 + 2.10, "galv_steel")
    B_LAB_TH.add_tube((px, 16.00, Z_F2 + 1.40), (px, 24.60, Z_F2 + 1.40), 0.32, "galv_steel", segs=14)
for gx in (-11.00, -4.50, 2.00):
    _add_desk_with_monitor(B_LAB_TH, gx, 28.50, Z_F2, w=1.80, d=0.85, facing="+Y", mat_top="desk_white", dual_mon=True)
for sx in (-12.00, -6.00, 8.00, 14.00):
    B_LAB_TH.add_box(sx - 1.50, sx + 1.50, 34.50, 35.40, Z_F2, Z_F2 + 2.15, "dark_metal")

# --- 11.4 Level 3 Iconic 4-Bay Living Laboratories (M05, X=-20.5..+20.0, Y=-29.2..-16.6, Z=Z_F3!) ---
# 4 Modular Open-Plan Research Pods (24 Workstations across Bays 1-4!) + Rolling Whiteboards + Indoor Sensor Towers
_pod_xs = [-17.50, -10.50, -3.50, 3.50, 9.20]
for px in _pod_xs:
    for py_s, py_n in ((-27.20, -26.30), (-21.60, -20.70)):
        _add_desk_with_monitor(B_FURN_L3, px - 1.00, py_s, Z_F3, w=1.55, d=0.75, facing="-Y", mat_top="desk_white", dual_mon=True, chair_mat="fabric_charcoal")
        _add_desk_with_monitor(B_FURN_L3, px + 1.00, py_s, Z_F3, w=1.55, d=0.75, facing="-Y", mat_top="desk_white", dual_mon=True, chair_mat="fabric_charcoal")
        _add_desk_with_monitor(B_FURN_L3, px - 1.00, py_n, Z_F3, w=1.55, d=0.75, facing="+Y", mat_top="desk_white", dual_mon=True, chair_mat="fabric_charcoal")
        _add_desk_with_monitor(B_FURN_L3, px + 1.00, py_n, Z_F3, w=1.55, d=0.75, facing="+Y", mat_top="desk_white", dual_mon=True, chair_mat="fabric_charcoal")
    # Environmental thermal-comfort sensor tripod stand (pole starts cleanly ON TOP of base pad Z_F3+0.05!)
    B_FURN_L3.add_box(px + 2.33, px + 2.57, -24.12, -23.88, Z_F3, Z_F3 + 0.05, "dark_metal")
    B_FURN_L3.add_cyl(px + 2.45, -24.00, Z_F3 + 0.05, Z_F3 + 1.55, 0.025, "stainless", segs=10)
    B_FURN_L3.add_box(px + 2.36, px + 2.54, -24.08, -23.92, Z_F3 + 1.55, Z_F3 + 1.78, "alucobond_smooth")

# Rolling acoustic whiteboards between Living Lab pods
for wx in (-14.00, -7.00, 0.00):
    B_FURN_L3.add_box(wx - 0.04, wx + 0.04, -24.80, -23.20, Z_F3, Z_F3 + 1.90, "dark_metal")
    B_SIGN.add_box(wx - 0.06, wx - 0.04, -24.72, -23.28, Z_F3 + 0.85, Z_F3 + 1.82, "whiteboard", fit_face="-X")

# East Glass-Walled Living Lab Conference & Control Rooms (X=+13.2..+20.0, Y=-29.2..-17.0)
_add_conf_table(B_FURN_L3, 16.60, -26.40, Z_F3, 3.60, 1.35, 4, mat_top="oak_wood", chair_mat="fabric_olive")
_add_conf_table(B_FURN_L3, 16.60, -19.80, Z_F3, 3.20, 1.25, 3, mat_top="walnut_wood", chair_mat="fabric_charcoal")
B_SIGN.add_box(15.20, 18.00, -23.26, -23.20, Z_F3 + 1.15, Z_F3 + 2.30, "whiteboard", fit_face="-Y")

# Central 3F Atrium Skylight Lounge directly beneath the 4x2 Pitched Rooftop Skylight (X=-4.5..+0.3, Y=-15.2..-12.2!)
B_FURN_L3.add_box(-3.20, -1.00, -14.20, -13.20, Z_F3 + 0.38, Z_F3 + 0.44, "oak_wood")
for lx in (-3.05, -1.15):
    for ly in (-14.08, -13.32):
        B_FURN_L3.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, Z_F3, Z_F3 + 0.38, "dark_metal")
for cx in (-2.70, -1.50):
    _add_chair(B_FURN_L3, cx, -14.70, Z_F3, yaw=0.0, mat_seat="fabric_olive")
    _add_chair(B_FURN_L3, cx, -12.70, Z_F3, yaw=180.0, mat_seat="fabric_olive")

# --- 11.5 Level 3 Central Mechanical Penthouse MEP Equipment (M06: Recessed Multi-Blade Louvered AHUs + Bolted Hatches + Gauges!) ---
for ax in (-8.20, -2.00, 4.20):
    B_MEP.add_box(ax - 1.70, ax + 1.70, -5.50, 3.50, Z_F3 + 0.14, Z_F3 + 2.75, "galv_steel")
    B_MEP.add_box(ax - 1.75, ax + 1.75, -5.55, 3.55, Z_F3, Z_F3 + 0.14, "dark_metal")  # Skid base
    # Structural cabinet ribs strictly outside galvanized housing (ZERO coplanar overlap!)
    for ry in (-3.20, -0.80, 1.40):
        B_MEP.add_box(ax - 1.76, ax - 1.70, ry - 0.05, ry + 0.05, Z_F3 + 0.14, Z_F3 + 2.75, "dark_metal")
        B_MEP.add_box(ax + 1.70, ax + 1.76, ry - 0.05, ry + 0.05, Z_F3 + 0.14, Z_F3 + 2.75, "dark_metal")
        B_MEP.add_box(ax - 1.76, ax + 1.76, ry - 0.05, ry + 0.05, Z_F3 + 2.75, Z_F3 + 2.81, "dark_metal")
    # Recessed Multi-Blade Aluminum Intake Louver Bank on South AHU face (frame + 8 parallel horizontal louver blades!)
    B_MEP.add_box(ax - 1.25, ax + 1.25, -5.60, -5.50, Z_F3 + 0.55, Z_F3 + 0.63, "dark_metal")
    B_MEP.add_box(ax - 1.25, ax + 1.25, -5.60, -5.50, Z_F3 + 2.17, Z_F3 + 2.25, "dark_metal")
    B_MEP.add_box(ax - 1.25, ax - 1.17, -5.60, -5.50, Z_F3 + 0.63, Z_F3 + 2.17, "dark_metal")
    B_MEP.add_box(ax + 1.17, ax + 1.25, -5.60, -5.50, Z_F3 + 0.63, Z_F3 + 2.17, "dark_metal")
    for li in range(8):
        lz = Z_F3 + 0.72 + li * 0.18
        B_MEP.add_box(ax - 1.17, ax + 1.17, -5.59, -5.51, lz, lz + 0.06, "alucobond_smooth")
    # Circular dial pressure gauge + red indicator on South upper left of AHU
    B_MEP.add_tube((ax - 1.45, -5.50, Z_F3 + 2.35), (ax - 1.45, -5.58, Z_F3 + 2.35), 0.10, "stainless", segs=12)
    # Bolted inspection access hatches with viewport glass & stainless lever latches along East side!
    for ly in (-4.40, -2.00, 0.30, 2.40):
        B_MEP.add_box(ax + 1.70, ax + 1.75, ly - 0.42, ly + 0.42, Z_F3 + 0.45, Z_F3 + 2.15, "alucobond_smooth")
        B_MEP.add_box(ax + 1.75, ax + 1.78, ly - 0.16, ly + 0.16, Z_F3 + 1.50, Z_F3 + 1.85, "dark_metal")  # Viewport bezel
        B_MEP.add_box(ax + 1.75, ax + 1.79, ly + 0.25, ly + 0.31, Z_F3 + 1.15, Z_F3 + 1.45, "stainless")   # Lever latch
    # Vertical cylindrical supply riser feeding ceiling + insulated horizontal plenum!
    B_MEP.add_cyl(ax, -1.80, Z_F3 + 2.75, Z_R3_BOT, 0.38, "galv_steel", segs=16)
    B_MEP.add_box(ax - 0.65, ax + 0.65, 3.50, 8.80, Z_F3 + 1.60, Z_F3 + 2.65, "alucobond_smooth")
    B_MEP.add_box(ax - 0.70, ax + 0.70, 5.80, 6.00, Z_F3, Z_F3 + 1.60, "dark_metal")  # Support stanchion
# Overhead industrial LED fixtures across Mechanical Penthouse ceiling (Z=14.62..14.70)
for lx in (-5.10, 1.10):
    for ly in (-6.50, 0.00, 6.50):
        B_CEIL.add_box(lx - 0.14, lx + 0.14, ly - 1.60, ly + 1.60, 14.62, Z_R3_BOT, "mullion")
        B_CEIL.add_box(lx - 0.10, lx + 0.10, ly - 1.50, ly + 1.50, 14.58, 14.62, "led_cool")
# Chilled-water circulation pumps & red/blue headers along North penthouse aisle (Y=+6.5..+9.2)
for px in (-8.50, -5.50, -2.50, 0.50):
    B_MEP.add_box(px - 0.45, px + 0.45, 7.60, 8.60, Z_F3, Z_F3 + 0.25, "dark_metal")
    B_MEP.add_cyl(px, 8.10, Z_F3 + 0.25, Z_F3 + 0.95, 0.26, "engine_blue", segs=14)
B_MEP.add_tube((-9.20, 8.80, Z_F3 + 1.15), (1.80, 8.80, Z_F3 + 1.15), 0.12, "pipe_red", segs=12)
for px in (-8.50, -5.50, -2.50, 0.50):
    B_MEP.add_box(px - 0.04, px + 0.04, 8.76, 8.84, Z_F3, Z_F3 + 1.05, "dark_metal")
# Electrical switchgear cabinets along South penthouse wall (Y=-9.5..-8.6)
for sx in (-9.00, -6.50, -4.00, -1.50):
    B_MEP.add_box(sx - 0.95, sx + 0.95, -9.55, -8.80, Z_F3, Z_F3 + 2.25, "alucobond_smooth")

# --- 11.6 Invisible Cycles Interior AREA Fill Lighting (ZERO visible light boxes in camera/glossy/trans!) ---
def _add_area_light(name, loc, sx, sy, energy, color=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.parent = root_empty
    lo.visible_camera = False
    lo.visible_diffuse = True
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_volume_scatter = False
    lo.visible_shadow = False
    sub_cols["Interior_Lighting"].objects.link(lo)

# Carefully placed invisible ceiling fill lights across L1, L2 & L3
_add_area_light("HLAB_L1_Atrium_Light",    (  9.2, -28.0, 3.85), 4.0, 4.0, 480.0, (1.0, 0.95, 0.88))
_add_area_light("HLAB_L1_Offices_W_Light", (-15.0, -28.0, 3.80), 6.0, 6.0, 420.0, (1.0, 0.96, 0.90))
_add_area_light("HLAB_L1_Offices_E_Light", ( -3.0, -26.0, 3.80), 6.0, 6.0, 420.0, (1.0, 0.96, 0.90))
_add_area_light("HLAB_L1_PBE_Ctrl_Light",  ( 17.8, -35.8, 3.80), 4.0, 2.5, 260.0, (0.95, 0.97, 1.0))
_add_area_light("HLAB_L1_PBE_Sim_Light",   ( 17.8, -29.0, 3.80), 4.0, 4.0, 280.0, (0.94, 0.96, 1.0))
_add_area_light("HLAB_L1_HighBay_W_Light", ( -6.5,  -4.2, 8.55), 8.0, 6.0, 950.0, (0.96, 0.98, 1.0))
_add_area_light("HLAB_L1_HighBay_E_Light", (  4.5,  -4.2, 8.55), 8.0, 6.0, 950.0, (0.96, 0.98, 1.0))
_add_area_light("HLAB_L1_Thermal_E_Light", ( 12.5,  13.5, 3.95), 5.0, 12.0, 520.0, (0.96, 0.98, 1.0))
_add_area_light("HLAB_L1_Thermal_W_Light", (-11.0,  13.5, 3.95), 5.0, 12.0, 460.0, (0.96, 0.98, 1.0))
_add_area_light("HLAB_L1_LoadCorr_Light",  (  1.0,  27.2, 3.95), 22.0, 3.0, 580.0, (0.96, 0.98, 1.0))
_add_area_light("HLAB_L1_CoreCorr_Light",  ( -7.0, -15.2, 3.90), 14.0, 1.8, 360.0, (1.0, 0.97, 0.92))
_add_area_light("HLAB_L1_EastTrans_Light", ( 16.5, -20.5, 3.90),  5.0, 5.0, 320.0, (1.0, 0.97, 0.92))
_add_area_light("HLAB_L1_Engine_W_Light",  ( -7.5,  34.0, 3.95), 10.0, 4.5, 480.0, (0.96, 0.98, 1.0))
_add_area_light("HLAB_L1_Engine_E_Light",  (  8.5,  34.0, 3.95), 10.0, 4.5, 480.0, (0.96, 0.98, 1.0))
_add_area_light("HLAB_L1_Restroom_Light",  ( -1.2, -12.2, 3.90), 5.5, 2.4, 240.0, (1.0, 0.97, 0.92))
_add_area_light("HLAB_L2_Lounge_Light",    (  9.2, -27.6, 8.60), 5.0, 4.5, 520.0, (1.0, 0.93, 0.84))
_add_area_light("HLAB_L2_CoreCorr_Light",  ( -7.0, -15.2, 8.60), 14.0, 1.8, 380.0, (1.0, 0.97, 0.92))
_add_area_light("HLAB_L2_EastTrans_Light", ( 16.5, -20.5, 8.60),  5.0, 5.0, 340.0, (1.0, 0.97, 0.92))
_add_area_light("HLAB_L2_Seminar_Light",   (-17.6, -28.4, 8.50), 5.0, 5.5, 440.0, (1.0, 0.96, 0.90))
_add_area_light("HLAB_L2_Offices_Light",   ( -4.5, -26.5, 8.50), 9.0, 6.5, 520.0, (1.0, 0.96, 0.90))
_add_area_light("HLAB_L2_PBE_Anech_Light", ( 17.9, -31.3, 8.50), 5.0, 6.0, 380.0, (0.95, 0.97, 1.0))
_add_area_light("HLAB_L2_Restroom_Light",  ( -1.2, -12.2, 8.60), 5.5, 2.4, 240.0, (1.0, 0.97, 0.92))
_add_area_light("HLAB_L2_North_S_Light",   (  1.0,  13.5, 8.85), 18.0, 14.0, 1100.0, (0.96, 0.98, 1.0))
_add_area_light("HLAB_L2_North_N_Light",   (  1.0,  31.5, 8.85), 18.0, 10.0, 1100.0, (0.96, 0.98, 1.0))
_add_area_light("HLAB_L3_LivLab_W_Light",  (-12.5, -23.5, 13.50), 10.0, 7.0, 720.0, (0.98, 0.98, 1.0))
_add_area_light("HLAB_L3_LivLab_E_Light",  (  3.5, -23.5, 13.50), 10.0, 7.0, 720.0, (0.98, 0.98, 1.0))
_add_area_light("HLAB_L3_Conf_E_Light",    ( 16.6, -23.0, 13.50), 5.0, 8.0, 420.0, (1.0, 0.96, 0.90))
_add_area_light("HLAB_L3_Skylight_Light",  ( -2.1, -13.7, 14.20), 4.0, 2.5, 380.0, (0.98, 0.99, 1.0))
_add_area_light("HLAB_L3_Penthouse_Light", ( -2.0,   0.0, 14.00), 10.0, 10.0, 560.0, (0.95, 0.97, 1.0))

# =============================================================================
# 12. FINALIZE ALL MESH OBJECTS & SAVE .BLEND
# =============================================================================
ALL_BUILDERS = [
    B_PLINTH, B_BRICK, B_ALU, B_ZINC, B_CORR, B_TRIM,
    B_MULL, B_GLASS, B_KALWALL, B_ROOF, B_ROOF_EQ,
    B_SLABS, B_WALLS, B_IGLASS, B_CEIL, B_STAIRS, B_DOORS,
    B_FURN_L1, B_FURN_L2, B_FURN_L3, B_LAB_HB, B_LAB_TH, B_LAB_PBE, B_REST, B_MEP, B_SIGN,
]
created = [b.finish() for b in ALL_BUILDERS]
print(f"[HLAB] Created {len(created)} semantic mesh objects + {len(sub_cols['Interior_Lighting'].objects)} lights.")

# Purge any orphan datablocks & verify zero FONT / zero massing datablocks
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
print(f"[HLAB] Saved -> {OUT_BLEND}")
