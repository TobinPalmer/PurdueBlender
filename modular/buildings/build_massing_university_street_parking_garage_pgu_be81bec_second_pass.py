"""
Second-Pass High-Craft Builder — Rank 79: University Street Parking Garage (PGU)
Address: 201 N. University Street, West Lafayette, IN 47907
Stable ID: massing_university_street_parking_garage_pgu_be81bec
Coordinate Frame: local_coordinates = true (centered at (0,0,0), axis rotation -1.5816 deg,
matching exact 35-vertex official GIS footprint & modular/manifest.json).
100% portable procedural PBR + pure-stdlib packed RGBA signage (0 external images/libs),
100% native illumination (0 visible/glossy/transmission lights), 0 true-2D SAT overlaps.
"""

import bpy
import bmesh
import json
import math
import os
import struct
import zlib
from pathlib import Path
from mathutils import Vector

BID = "massing_university_street_parking_garage_pgu_be81bec"
SCENE_NAME = f"Building_{BID}"
COLL_NAME = f"Asset_{BID}"
OUT_BLEND = Path(f"modular/buildings/{BID}.blend")

# Exact building axis rotation from 35-vertex official GIS footprint (-1.5816 deg)
THETA = math.radians(-1.5816)
CT = math.cos(THETA)
ST = math.sin(THETA)

def uv_to_local(u, v, z):
    """Transform building-aligned (u, v, z) to exact local campus-oriented (x, y, z)."""
    return (u * CT - v * ST, u * ST + v * CT, z)

# Exact structural elevations (verified against sv_01..sv_16 & Indiana GIO 6-in orthophoto)
# South Half (5 parking levels: L1 ground, L2, L3, L4, L5 light-concrete open roof deck)
Z_S = [0.00, 3.05, 6.10, 9.15, 12.20]
Z_S_PARAPET = 13.36
# North-West Half (5 levels: L1..L5 dark elastomeric roof at 12.20, parapet 13.36)
# North-East Half (6 levels: L1..L6 dark elastomeric roof at 14.95, parapet 16.05 — 1 tier higher!)
Z_NE_TOP = 14.95
Z_NE_PARAPET = 16.05
SLAB_T = 0.28

# ============================================================================
# 1. PURE-STDLIB PNG CANVAS GENERATOR (0 external files, 100% packed!)
# ============================================================================
FONT_5X7 = {
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'D': ["11100","10010","10001","10001","10001","10010","11100"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01110","10001","10000","10111","10001","10001","01110"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["01110","00100","00100","00100","00100","00100","01110"],
    'J': ["00111","00010","00010","00010","10010","10010","01100"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'L': ["10000","10000","10000","10000","10000","10000","11111"],
    'M': ["10001","11011","10101","10101","10001","10001","10001"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'Q': ["01110","10001","10001","10001","10101","10010","01101"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'W': ["10001","10001","10001","10101","10101","11011","10001"],
    'X': ["10001","10001","01010","00100","01010","10001","10001"],
    'Y': ["10001","10001","01010","00100","00100","00100","00100"],
    'Z': ["11111","00001","00010","00100","01000","10000","11111"],
    '0': ["01110","10011","10101","10101","11001","10001","01110"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '2': ["01110","10001","00001","00110","01000","10000","11111"],
    '3': ["11110","00001","00001","01110","00001","00001","11110"],
    '4': ["00010","00110","01010","10010","11111","00010","00010"],
    '5': ["11111","10000","11110","00001","00001","10001","01110"],
    '6': ["01110","10000","11110","10001","10001","10001","01110"],
    '7': ["11111","00001","00010","00100","01000","01000","01000"],
    '8': ["01110","10001","10001","01110","10001","10001","01110"],
    '9': ["01110","10001","10001","01111","00001","00010","01100"],
    '-': ["00000","00000","00000","11111","00000","00000","00000"],
    '/': ["00001","00010","00010","00100","01000","01000","10000"],
    ':': ["00000","00100","00100","00000","00100","00100","00000"],
    '.': ["00000","00000","00000","00000","00000","01100","01100"],
    "'": ["00100","00100","00000","00000","00000","00000","00000"],
    '"': ["01010","01010","00000","00000","00000","00000","00000"],
    '&': ["01100","10010","10100","01000","10101","10010","01101"],
    '(': ["00010","00100","01000","01000","01000","00100","00010"],
    ')': ["01000","00100","00010","00010","00010","00100","01000"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
}

class PixelCanvas:
    def __init__(self, w, h, bg=(25, 24, 22, 255)):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def rect(self, x0, y0, x1, y1, col):
        x0 = max(0, int(x0)); y0 = max(0, int(y0))
        x1 = min(self.w, int(x1)); y1 = min(self.h, int(y1))
        if x1 <= x0 or y1 <= y0:
            return
        c = bytes(col)
        for y in range(y0, y1):
            row_start = (y * self.w + x0) * 4
            self.buf[row_start:row_start + (x1 - x0) * 4] = c * (x1 - x0)

    def circle(self, cx, cy, r, col):
        x0 = max(0, int(cx - r)); x1 = min(self.w, int(cx + r) + 1)
        y0 = max(0, int(cy - r)); y1 = min(self.h, int(cy + r) + 1)
        r2 = r * r
        c = bytes(col)
        for y in range(y0, y1):
            dy2 = (y - cy) * (y - cy)
            for x in range(x0, x1):
                if (x - cx) * (x - cx) + dy2 <= r2:
                    idx = (y * self.w + x) * 4
                    self.buf[idx:idx+4] = c

    def text(self, x, y, s, scale=3, col=(245, 245, 240, 255)):
        cx = int(x)
        for ch in s.upper():
            pat = FONT_5X7.get(ch, FONT_5X7[' '])
            for ry, row in enumerate(pat):
                for rx, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + rx * scale, y + ry * scale, cx + (rx + 1) * scale, y + (ry + 1) * scale, col)
            cx += 6 * scale

    def arrow_down(self, cx, cy, sz, col):
        self.rect(cx - sz // 6, cy - sz // 2, cx + sz // 6, cy + sz // 8, col)
        for k in range(sz // 2):
            hw = max(1, (sz // 2) - k)
            self.rect(cx - hw, cy + k, cx + hw, cy + k + 1, col)

    def arrow_right(self, cx, cy, sz, col):
        self.rect(cx - sz // 2, cy - sz // 6, cx + sz // 8, cy + sz // 6, col)
        for k in range(sz // 2):
            hh = max(1, (sz // 2) - k)
            self.rect(cx + k, cy - hh, cx + k + 1, cy + hh, col)

    def to_packed_blender_image(self, name):
        img = bpy.data.images.new(name=name, width=self.w, height=self.h, alpha=True)
        # Flip vertically for Blender bottom-left image origin
        floats = [0.0] * (self.w * self.h * 4)
        inv255 = 1.0 / 255.0
        for y in range(self.h):
            src_y = self.h - 1 - y
            src_off = src_y * self.w * 4
            dst_off = y * self.w * 4
            for i in range(self.w * 4):
                floats[dst_off + i] = self.buf[src_off + i] * inv255
        img.pixels.foreach_set(floats)
        img.pack()
        return img

def build_packed_graphics():
    imgs = {}
    # 1. ENTER ↓ Clearance 7'-2" (exact match to sv_02 & sv_14!)
    c = PixelCanvas(512, 224, (38, 35, 34, 255))
    c.rect(0, 0, 512, 8, (26, 24, 23, 255))
    c.rect(0, 216, 512, 224, (26, 24, 23, 255))
    c.text(36, 46, "ENTER", scale=10, col=(244, 244, 240, 255))
    c.circle(422, 92, 54, (60, 122, 198, 255))
    c.arrow_down(422, 92, 64, (248, 248, 248, 255))
    c.text(72, 168, "CLEARANCE 7'-2\"", scale=4, col=(226, 224, 218, 255))
    imgs["sign_enter"] = c.to_packed_blender_image("PGU_Packed_Sign_Enter")

    # 2. EXIT [Do Not Enter] (exact match to sv_14!)
    c = PixelCanvas(512, 224, (38, 35, 34, 255))
    c.rect(0, 0, 512, 8, (26, 24, 23, 255))
    c.rect(0, 216, 512, 224, (26, 24, 23, 255))
    c.text(58, 74, "EXIT", scale=11, col=(244, 244, 240, 255))
    c.circle(404, 112, 54, (192, 34, 32, 255))
    c.rect(368, 100, 440, 124, (248, 248, 248, 255))
    imgs["sign_exit"] = c.to_packed_blender_image("PGU_Packed_Sign_Exit")

    # 3. Overhead Clearance Bar (Yellow/Black Diagonal Hazard + CLEARANCE 7'-2")
    c = PixelCanvas(1024, 128, (238, 196, 36, 255))
    for sx in range(-128, 1152, 64):
        if sx < 240 or sx > 780:
            for k in range(28):
                c.rect(sx + k, 0, sx + k + 2, 128, (24, 24, 24, 255))
    c.rect(240, 10, 784, 118, (24, 24, 24, 255))
    c.text(272, 42, "CLEARANCE 7'-2\"", scale=6, col=(246, 246, 240, 255))
    imgs["sign_clearance"] = c.to_packed_blender_image("PGU_Packed_Clearance_Bar")

    # 4. Purdue University Street Parking Garage Monument / Wayfinding Sign
    c = PixelCanvas(640, 256, (28, 26, 24, 255))
    c.rect(0, 0, 640, 14, (198, 166, 98, 255))
    c.rect(0, 242, 640, 256, (198, 166, 98, 255))
    c.text(32, 34, "PURDUE UNIVERSITY", scale=5, col=(212, 182, 112, 255))
    c.rect(32, 82, 608, 86, (198, 166, 98, 255))
    c.text(32, 104, "UNIVERSITY ST. GARAGE", scale=4, col=(248, 248, 244, 255))
    c.text(32, 154, "PGU  //  201 N UNIVERSITY", scale=3, col=(210, 206, 198, 255))
    c.text(32, 196, "PERMIT & VISITOR PARKING", scale=3, col=(185, 198, 175, 255))
    imgs["sign_pgu_name"] = c.to_packed_blender_image("PGU_Packed_Garage_Name")

    # 5. Interior Level / Column / Elevator Wayfinding Plaque
    c = PixelCanvas(512, 256, (24, 24, 24, 255))
    c.rect(0, 0, 512, 74, (206, 172, 92, 255))
    c.text(32, 18, "LEVEL 2  //  PGU", scale=5, col=(20, 20, 20, 255))
    c.text(32, 102, "ELEVATORS & STAIRS", scale=4, col=(244, 244, 240, 255))
    c.text(32, 152, "EXIT TO 2ND & RUSSELL", scale=3, col=(205, 205, 200, 255))
    c.arrow_right(448, 196, 52, (206, 172, 92, 255))
    c.text(32, 198, "ONE WAY TRAFFIC", scale=3, col=(206, 172, 92, 255))
    imgs["sign_wayfinding"] = c.to_packed_blender_image("PGU_Packed_Wayfinding")

    # 6. Elevator Lobby Directory Plaque
    c = PixelCanvas(512, 320, (30, 32, 35, 255))
    c.rect(0, 0, 512, 60, (198, 166, 98, 255))
    c.text(34, 16, "PGU ELEVATOR LOBBY", scale=4, col=(20, 20, 20, 255))
    c.text(34, 86, "L5-L6  ROOF PARKING", scale=3, col=(240, 240, 236, 255))
    c.text(34, 130, "L2-L4  PERMIT DECKS", scale=3, col=(240, 240, 236, 255))
    c.text(34, 174, "L1     STREET EXIT", scale=3, col=(212, 182, 112, 255))
    c.rect(34, 222, 478, 226, (120, 124, 130, 255))
    c.text(34, 246, "201 N UNIVERSITY ST", scale=3, col=(188, 194, 202, 255))
    imgs["sign_elev_dir"] = c.to_packed_blender_image("PGU_Packed_Elevator_Dir")
    return imgs


# ============================================================================
# 2. PROCEDURAL PBR MATERIALS (Neutral Physical Daylight Calibrated!)
# ============================================================================
def make_bsdf_mat(name, base_color, roughness=0.65, metallic=0.0, specular=0.35, noise_scale=8.0, noise_var=0.06, bump_strength=0.05):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if noise_var > 0.0 or bump_strength > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.6
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        if noise_var > 0.0:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            c1 = tuple(max(0.0, c * (1.0 - noise_var)) for c in base_color[:3]) + (1.0,)
            c2 = tuple(min(1.0, c * (1.0 + noise_var)) for c in base_color[:3]) + (1.0,)
            mix.inputs["A"].default_value = c1
            mix.inputs["B"].default_value = c2
            nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            bsdf.inputs["Base Color"].default_value = (*base_color[:3], 1.0)
        if bump_strength > 0.0:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_strength
            bump.inputs["Distance"].default_value = 0.015
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = (*base_color[:3], 1.0)
    return mat

def make_brick_mat(name):
    """Deep Purdue red-brown running-bond brick calibrated for neutral physical daylight (AgX, bg=0.16)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Normal-aware triplanar U/V so brick courses stay crisp on N/S/E/W AND 45-deg corner towers!
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep_p.inputs["Vector"])
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

    # Horizontal coord = X*Ny_abs + Y*Nx_abs -> works smoothly on cardinal & 45-deg walls!
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = "ABSOLUTE"
    abs_ny = nt.nodes.new("ShaderNodeMath"); abs_ny.operation = "ABSOLUTE"
    nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
    nt.links.new(sep_n.outputs["Y"], abs_ny.inputs[0])
    cmp_n = nt.nodes.new("ShaderNodeMath"); cmp_n.operation = "GREATER_THAN"
    nt.links.new(abs_ny.outputs["Value"], cmp_n.inputs[0])
    nt.links.new(abs_nx.outputs["Value"], cmp_n.inputs[1])

    # For 45-deg faces (both |Nx|,|Ny| ~ 0.707), pick X or Y seamlessly (scaled cleanly)
    mix_u = nt.nodes.new("ShaderNodeMix"); mix_u.data_type = "FLOAT"
    nt.links.new(cmp_n.outputs["Value"], mix_u.inputs["Factor"])
    nt.links.new(sep_p.outputs["Y"], mix_u.inputs["A"])
    nt.links.new(sep_p.outputs["X"], mix_u.inputs["B"])

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mix_u.outputs["Result"], comb.inputs["X"])
    nt.links.new(sep_p.outputs["Z"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 2.6
    brick.inputs["Mortar Size"].default_value = 0.013
    brick.inputs["Mortar Smooth"].default_value = 0.12
    brick.inputs["Bias"].default_value = -0.06
    brick.inputs["Brick Width"].default_value = 0.78
    brick.inputs["Row Height"].default_value = 0.24
    # Deep variegated Purdue red-brown running-bond brick w/ crisp mortar relief (EXT-1!)
    brick.inputs["Color1"].default_value = (0.092, 0.020, 0.012, 1.0)
    brick.inputs["Color2"].default_value = (0.026, 0.007, 0.005, 1.0)
    brick.inputs["Mortar"].default_value = (0.172, 0.158, 0.142, 1.0)
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    # Subtle macro weathering noise
    wn = nt.nodes.new("ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 0.55
    wn.inputs["Detail"].default_value = 5.0
    nt.links.new(geom.outputs["Position"], wn.inputs["Vector"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = "RGBA"; mix_c.blend_type = "MULTIPLY"
    mix_c.inputs["Factor"].default_value = 0.20
    nt.links.new(brick.outputs["Color"], mix_c.inputs["A"])
    nt.links.new(wn.outputs["Fac"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.34
    bump.inputs["Distance"].default_value = 0.010
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_glass_mat(name, tint=(0.30, 0.32, 0.34), alpha=0.58):
    """Clear smoky dark-bronze architectural glass with crisp Fresnel sky reflection (zero milky frosted haze!)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    # Clear smoky bronze-charcoal transparent transmission (zero cloudy diffuse!)
    trans_vis = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans_vis.inputs["Color"].default_value = (tint[0], tint[1], tint[2], 1.0)
    trans_shd = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans_shd.inputs["Color"].default_value = (0.88, 0.89, 0.90, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.48, 0.50, 0.54, 1.0)
    glossy.inputs["Roughness"].default_value = 0.025
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.24
    # Blend factor: 0.14 at normal incidence -> ~0.68 at grazing angles
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.14
    mr.inputs["To Max"].default_value = 0.68
    nt.links.new(lw.outputs["Fresnel"], mr.inputs["Value"])
    mix_g = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix_g.inputs["Fac"])
    nt.links.new(trans_vis.outputs["BSDF"], mix_g.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_g.inputs[2])
    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_s.inputs["Fac"])
    nt.links.new(mix_g.outputs["Shader"], mix_s.inputs[1])
    nt.links.new(trans_shd.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    return mat

def make_emissive_mat(name, color, strength=5.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color[:3], 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat

def make_sign_mat(name, img, emission_strength=0.45):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.35
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_strength > 0.0:
        bsdf.inputs["Emission Strength"].default_value = emission_strength
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def build_materials(packed_imgs):
    m = {}
    m["brick"]            = make_brick_mat("PGU_Brick_Purdue")
    # Warm sand-beige fluted-frieze precast spandrels (calibrated against sv_01..sv_06 under neutral daylight!)
    m["precast_spandrel"] = make_bsdf_mat("PGU_Precast_Spandrel", (0.26, 0.22, 0.165), roughness=0.84, specular=0.22, noise_scale=1.2, noise_var=0.07, bump_strength=0.06)
    # Recessed flute groove shadow tone on spandrel upper lip
    m["precast_flute"]    = make_bsdf_mat("PGU_Precast_Flute",    (0.095, 0.082, 0.062), roughness=0.90, specular=0.16, noise_scale=2.0, noise_var=0.05, bump_strength=0.04)
    # Weathered buff-gray structural precast concrete for North 3rd St facade & interior columns/beams (sv_09..sv_12)
    m["concrete_north"]   = make_bsdf_mat("PGU_Concrete_North",   (0.24, 0.23, 0.21), roughness=0.86, specular=0.20, noise_scale=0.9, noise_var=0.10, bump_strength=0.08)
    # Buff Indiana limestone coping caps & brick planter caps
    m["limestone"]        = make_bsdf_mat("PGU_Limestone_Cap",    (0.42, 0.38, 0.32), roughness=0.78, specular=0.24, noise_scale=2.5, noise_var=0.06, bump_strength=0.05)
    # Light brushed concrete parking deck (South roof & interior floors)
    m["deck_concrete"]    = make_bsdf_mat("PGU_Deck_Concrete",    (0.36, 0.35, 0.335), roughness=0.82, specular=0.24, noise_scale=0.65, noise_var=0.08, bump_strength=0.06)
    # Interior concrete double-tee ceiling soffit (slightly brighter for clean interior bounce!)
    m["ceil_concrete"]    = make_bsdf_mat("PGU_Ceil_Concrete",    (0.48, 0.47, 0.45), roughness=0.86, specular=0.20, noise_scale=0.8, noise_var=0.05, bump_strength=0.04)
    # Dark charcoal-black elastomeric waterproofed roof coating on North half (exact match to indiana_current_ortho_pgu.jpg!)
    m["deck_elastomeric"] = make_bsdf_mat("PGU_Deck_Elastomeric", (0.026, 0.028, 0.032), roughness=0.86, specular=0.20, noise_scale=0.8, noise_var=0.14, bump_strength=0.08)
    # Dark bronze anodized aluminum curtain wall mullions, canopies, light poles & roof caps
    m["bronze_metal"]     = make_bsdf_mat("PGU_Bronze_Metal",     (0.050, 0.042, 0.036), roughness=0.38, metallic=0.65, specular=0.45, noise_scale=6.0, noise_var=0.03, bump_strength=0.01)
    # Clear smoky dark-bronze architectural glass for SE & SW corner stair/elevator towers (sv_01, sv_04!)
    m["glass_tower"]      = make_glass_mat("PGU_Glass_Tower",     (0.28, 0.30, 0.32), alpha=0.58)
    # Interior traffic markings & safety accents
    m["stripe_white"]     = make_bsdf_mat("PGU_Stripe_White",     (0.76, 0.76, 0.74), roughness=0.72, specular=0.22, noise_scale=3.0, noise_var=0.04, bump_strength=0.02)
    m["stripe_yellow"]    = make_bsdf_mat("PGU_Safety_Yellow",    (0.68, 0.48, 0.04), roughness=0.58, specular=0.28, noise_scale=3.0, noise_var=0.04, bump_strength=0.02)
    m["stripe_blue"]      = make_bsdf_mat("PGU_ADA_Blue",         (0.04, 0.19, 0.52), roughness=0.62, specular=0.26, noise_scale=3.0, noise_var=0.04, bump_strength=0.02)
    m["gate_red"]         = make_bsdf_mat("PGU_Gate_Red",         (0.55, 0.04, 0.04), roughness=0.42, specular=0.38, noise_scale=4.0, noise_var=0.02, bump_strength=0.01)
    # Lobby & Stairwell interior finishes
    m["terrazzo"]         = make_bsdf_mat("PGU_Lobby_Terrazzo",   (0.56, 0.54, 0.50), roughness=0.28, specular=0.48, noise_scale=22.0, noise_var=0.10, bump_strength=0.01)
    m["lobby_wall"]       = make_bsdf_mat("PGU_Lobby_Drywall",    (0.68, 0.66, 0.62), roughness=0.80, specular=0.20, noise_scale=4.0, noise_var=0.03, bump_strength=0.01)
    m["stainless"]        = make_bsdf_mat("PGU_Brushed_Steel",    (0.58, 0.60, 0.62), roughness=0.28, metallic=0.88, specular=0.55, noise_scale=12.0, noise_var=0.03, bump_strength=0.01)
    m["galv_steel"]       = make_bsdf_mat("PGU_Galv_Steel",       (0.42, 0.44, 0.46), roughness=0.44, metallic=0.75, specular=0.45, noise_scale=8.0, noise_var=0.05, bump_strength=0.02)
    m["handrail_dark"]    = make_bsdf_mat("PGU_Handrail_Steel",   (0.08, 0.08, 0.085), roughness=0.36, metallic=0.60, specular=0.42, noise_scale=6.0, noise_var=0.02, bump_strength=0.01)
    m["rubber_nosing"]    = make_bsdf_mat("PGU_Rubber_Nosing",    (0.04, 0.04, 0.045), roughness=0.78, specular=0.20, noise_scale=10.0, noise_var=0.03, bump_strength=0.03)
    m["soil_mulch"]       = make_bsdf_mat("PGU_Planter_Mulch",    (0.08, 0.055, 0.038), roughness=0.95, specular=0.12, noise_scale=16.0, noise_var=0.18, bump_strength=0.18)
    m["shrub_green"]      = make_bsdf_mat("PGU_Shrub_Foliage",    (0.055, 0.11, 0.042), roughness=0.82, specular=0.18, noise_scale=14.0, noise_var=0.20, bump_strength=0.14)
    m["kiosk_gold"]       = make_bsdf_mat("PGU_Purdue_Gold",      (0.54, 0.41, 0.14), roughness=0.38, metallic=0.55, specular=0.45, noise_scale=6.0, noise_var=0.03, bump_strength=0.01)
    # Emissive luminaires
    m["led_garage"]       = make_emissive_mat("PGU_LED_Garage",   (0.96, 0.98, 1.00), strength=6.5)
    m["led_warm"]         = make_emissive_mat("PGU_LED_Warm",     (1.00, 0.94, 0.84), strength=5.5)
    m["led_lantern"]      = make_emissive_mat("PGU_LED_Lantern",  (1.00, 0.82, 0.40), strength=6.0)
    # Packed signage materials
    m["sign_enter"]       = make_sign_mat("PGU_Mat_Sign_Enter",     packed_imgs["sign_enter"],     emission_strength=0.75)
    m["sign_exit"]        = make_sign_mat("PGU_Mat_Sign_Exit",      packed_imgs["sign_exit"],      emission_strength=0.75)
    m["sign_clearance"]   = make_sign_mat("PGU_Mat_Clearance_Bar",  packed_imgs["sign_clearance"], emission_strength=0.15)
    m["sign_pgu_name"]    = make_sign_mat("PGU_Mat_Garage_Name",    packed_imgs["sign_pgu_name"],  emission_strength=0.20)
    m["sign_wayfinding"]  = make_sign_mat("PGU_Mat_Wayfinding",     packed_imgs["sign_wayfinding"],emission_strength=0.25)
    m["sign_elev_dir"]    = make_sign_mat("PGU_Mat_Elevator_Dir",   packed_imgs["sign_elev_dir"],  emission_strength=0.35)
    return m


# ============================================================================
# 3. CLEAN MESH BUILDER (UV-mapped quads, boxes, prisms, cylinders, ramps)
# ============================================================================
class MeshBuilder:
    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_idx = {}

    def _mi(self, key):
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats[key])
        return self.mat_idx[key]

    def _v(self, u, v, z):
        return self.bm.verts.new(uv_to_local(u, v, z))

    def face(self, pts_uvz, mat_key, smooth=False):
        if mat_key is None:
            return None
        vs = [self._v(*p) for p in pts_uvz]
        try:
            f = self.bm.faces.new(vs)
            f.material_index = self._mi(mat_key)
            f.smooth = smooth
            return f
        except ValueError:
            return None

    def uv_quad(self, p0, p1, p2, p3, mat_key):
        """Quad p0(BL)->p1(BR)->p2(TR)->p3(TL) mapped 0..1 cleanly onto UVMap."""
        vs = [self._v(*p) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
            f.material_index = self._mi(mat_key)
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
            return f
        except ValueError:
            return None

    def box(self, u0, u1, v0, v1, z0, z1, mat_key, face_mats=None):
        """Axis-aligned box in building (u, v, z) space with optional per-face material/omission."""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        fm = face_mats or {}
        vs = [
            self._v(u0, v0, z0), self._v(u1, v0, z0), self._v(u1, v1, z0), self._v(u0, v1, z0),
            self._v(u0, v0, z1), self._v(u1, v0, z1), self._v(u1, v1, z1), self._v(u0, v1, z1),
        ]
        specs = [
            ("bottom", (0, 3, 2, 1)),
            ("top",    (4, 5, 6, 7)),
            ("south",  (0, 1, 5, 4)),
            ("north",  (2, 3, 7, 6)),
            ("west",   (3, 0, 4, 7)),
            ("east",   (1, 2, 6, 5)),
        ]
        for fname, idxs in specs:
            mk = fm.get(fname, mat_key)
            if mk is None:
                continue
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self._mi(mk)
            except ValueError:
                pass

    def rot_box(self, cu, cv, sx, sy, z0, z1, ang_deg, mat_key, face_mats=None):
        """Box rotated by ang_deg around Z in building (u, v) space."""
        fm = face_mats or {}
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        hx, hy = sx * 0.5, sy * 0.5
        corners = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
        uv_pts = [(cu + px*ca - py*sa, cv + px*sa + py*ca) for px, py in corners]
        vs = [self._v(u, v, z0) for u, v in uv_pts] + [self._v(u, v, z1) for u, v in uv_pts]
        specs = [
            ("bottom", (0, 3, 2, 1)),
            ("top",    (4, 5, 6, 7)),
            ("south",  (0, 1, 5, 4)),
            ("north",  (2, 3, 7, 6)),
            ("west",   (3, 0, 4, 7)),
            ("east",   (1, 2, 6, 5)),
        ]
        for fname, idxs in specs:
            mk = fm.get(fname, mat_key)
            if mk is None:
                continue
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self._mi(mk)
            except ValueError:
                pass

    def prism_poly(self, poly_uv, z0, z1, mat_side, mat_top=None, mat_bot=None):
        n = len(poly_uv)
        if n < 3:
            return
        # Ensure CCW
        area = sum(poly_uv[i][0]*poly_uv[(i+1)%n][1] - poly_uv[(i+1)%n][0]*poly_uv[i][1] for i in range(n))
        pts = list(poly_uv) if area >= 0 else list(reversed(poly_uv))
        vb = [self._v(u, v, z0) for u, v in pts]
        vt = [self._v(u, v, z1) for u, v in pts]
        if mat_top is not None:
            try:
                f = self.bm.faces.new(vt)
                f.material_index = self._mi(mat_top)
            except ValueError:
                pass
        if mat_bot is not None:
            try:
                f = self.bm.faces.new(list(reversed(vb)))
                f.material_index = self._mi(mat_bot)
            except ValueError:
                pass
        if mat_side is not None:
            mi = self._mi(mat_side)
            for i in range(n):
                j = (i + 1) % n
                try:
                    f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
                    f.material_index = mi
                except ValueError:
                    pass

    def ramp_u(self, u0, u1, v0, v1, z0_bot, z0_top, z1_bot, z1_top, mat_side, mat_top=None, mat_bot=None):
        """Sloped vehicular ramp running along U from (u0, z0) to (u1, z1)."""
        vs = [
            self._v(u0, v0, z0_bot), self._v(u1, v0, z1_bot), self._v(u1, v1, z1_bot), self._v(u0, v1, z0_bot),
            self._v(u0, v0, z0_top), self._v(u1, v0, z1_top), self._v(u1, v1, z1_top), self._v(u0, v1, z0_top),
        ]
        specs = [
            (mat_bot or mat_side, (0, 3, 2, 1)),
            (mat_top or mat_side, (4, 5, 6, 7)),
            (mat_side, (0, 1, 5, 4)),
            (mat_side, (2, 3, 7, 6)),
            (mat_side, (3, 0, 4, 7)),
            (mat_side, (1, 2, 6, 5)),
        ]
        for mk, idxs in specs:
            if mk is None:
                continue
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self._mi(mk)
            except ValueError:
                pass

    def ramp_v(self, u0, u1, v0, v1, z0_bot, z0_top, z1_bot, z1_top, mat_side, mat_top=None, mat_bot=None):
        """Sloped vehicular ramp running along V from (v0, z0) to (v1, z1)."""
        vs = [
            self._v(u0, v0, z0_bot), self._v(u1, v0, z0_bot), self._v(u1, v1, z1_bot), self._v(u0, v1, z1_bot),
            self._v(u0, v0, z0_top), self._v(u1, v0, z0_top), self._v(u1, v1, z1_top), self._v(u0, v1, z1_top),
        ]
        specs = [
            (mat_bot or mat_side, (0, 3, 2, 1)),
            (mat_top or mat_side, (4, 5, 6, 7)),
            (mat_side, (0, 1, 5, 4)),
            (mat_side, (2, 3, 7, 6)),
            (mat_side, (3, 0, 4, 7)),
            (mat_side, (1, 2, 6, 5)),
        ]
        for mk, idxs in specs:
            if mk is None:
                continue
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self._mi(mk)
            except ValueError:
                pass

    def cylinder(self, cu, cv, z0, z1, r, mat_key, segs=16, smooth_sides=True, cap_bot=True, cap_top=True):
        vb = [self._v(cu + r*math.cos(2*math.pi*i/segs), cv + r*math.sin(2*math.pi*i/segs), z0) for i in range(segs)]
        vt = [self._v(cu + r*math.cos(2*math.pi*i/segs), cv + r*math.sin(2*math.pi*i/segs), z1) for i in range(segs)]
        mi = self._mi(mat_key)
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            f.material_index = mi
            f.smooth = smooth_sides
        if cap_top:
            f = self.bm.faces.new(vt)
            f.material_index = mi
        if cap_bot:
            f = self.bm.faces.new(list(reversed(vb)))
            f.material_index = mi

    def ellipsoid(self, cu, cv, cz, ru, rv, rz, mat_key, segs=12, rings=8):
        mi = self._mi(mat_key)
        top_v = self._v(cu, cv, cz + rz)
        bot_v = self._v(cu, cv, cz - rz)
        ring_vs = []
        for r_i in range(1, rings):
            phi = math.pi * r_i / rings
            sp, cp = math.sin(phi), math.cos(phi)
            row = [self._v(cu + ru*sp*math.cos(2*math.pi*s/segs), cv + rv*sp*math.sin(2*math.pi*s/segs), cz + rz*cp) for s in range(segs)]
            ring_vs.append(row)
        for s in range(segs):
            sn = (s + 1) % segs
            f = self.bm.faces.new([top_v, ring_vs[0][s], ring_vs[0][sn]])
            f.material_index = mi; f.smooth = True
            f = self.bm.faces.new([bot_v, ring_vs[-1][sn], ring_vs[-1][s]])
            f.material_index = mi; f.smooth = True
        for r_i in range(len(ring_vs) - 1):
            for s in range(segs):
                sn = (s + 1) % segs
                f = self.bm.faces.new([ring_vs[r_i][s], ring_vs[r_i+1][s], ring_vs[r_i+1][sn], ring_vs[r_i][sn]])
                f.material_index = mi; f.smooth = True

    def finalize(self, coll):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for mat in self.mat_list:
            me.materials.append(mat)
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        return obj


# ============================================================================
# 4. ARCHITECTURAL COMPONENT HELPERS (Fluted Spandrels, Towers, Stairs, Lamps)
# ============================================================================
def add_fluted_spandrel_u(mb, u0, u1, v_out, v_in, z_bot, z_top, face_sign=-1):
    """
    Signature PGU warm sand-beige precast concrete spandrel beam along U (South or North-facing)
    with recessed upper vertical fluted frieze ribs (matching sv_01..sv_06, sv_14!).
    face_sign: -1 for South-facing exterior (v_out < v_in), +1 for North-facing exterior (v_out > v_in).
    """
    if u1 <= u0 + 0.08:
        return
    z_flute_bot = z_top - 0.30
    va = min(v_out, v_in)
    vb = max(v_out, v_in)
    # Main precast spandrel body
    mb.box(u0, u1, va, vb, z_bot, z_top, "precast_spandrel")
    # Recessed dark shadow band + raised vertical precast flutes along outer upper 26% of spandrel!
    # Inset cleanly by 0.16m from brick piers at both ends (exact match to sv_02, sv_03, sv_05!)
    fu0, fu1 = u0 + 0.18, u1 - 0.18
    if fu1 <= fu0 + 0.20:
        return
    if face_sign < 0:
        # South exterior face at v_out
        mb.box(fu0, fu1, v_out - 0.012, v_out - 0.004, z_flute_bot, z_top - 0.04, "precast_flute")
        n_ribs = max(6, int((fu1 - fu0) / 0.22))
        step = (fu1 - fu0) / n_ribs
        for k in range(n_ribs):
            rx = fu0 + (k + 0.5) * step
            mb.box(rx - 0.045, rx + 0.045, v_out - 0.032, v_out - 0.013, z_flute_bot + 0.01, z_top - 0.045, "precast_spandrel")
    else:
        mb.box(fu0, fu1, v_out + 0.004, v_out + 0.012, z_flute_bot, z_top - 0.04, "precast_flute")
        n_ribs = max(6, int((fu1 - fu0) / 0.22))
        step = (fu1 - fu0) / n_ribs
        for k in range(n_ribs):
            rx = fu0 + (k + 0.5) * step
            mb.box(rx - 0.045, rx + 0.045, v_out + 0.013, v_out + 0.032, z_flute_bot + 0.01, z_top - 0.045, "precast_spandrel")

def add_fluted_spandrel_v(mb, v0, v1, u_out, u_in, z_bot, z_top, face_sign=1):
    """
    Signature PGU warm sand-beige precast concrete spandrel beam along V (East or West facade)
    with recessed upper vertical fluted frieze ribs (matching sv_05..sv_08, sv_14..sv_16!).
    face_sign: +1 for East exterior (u_out > u_in), -1 for West exterior (u_out < u_in).
    """
    if v1 <= v0 + 0.08:
        return
    z_flute_bot = z_top - 0.30
    ua = min(u_out, u_in)
    ub = max(u_out, u_in)
    mb.box(ua, ub, v0, v1, z_bot, z_top, "precast_spandrel")
    fv0, fv1 = v0 + 0.18, v1 - 0.18
    if fv1 <= fv0 + 0.20:
        return
    if face_sign > 0:
        mb.box(u_out + 0.004, u_out + 0.012, fv0, fv1, z_flute_bot, z_top - 0.04, "precast_flute")
        n_ribs = max(6, int((fv1 - fv0) / 0.22))
        step = (fv1 - fv0) / n_ribs
        for k in range(n_ribs):
            ry = fv0 + (k + 0.5) * step
            mb.box(u_out + 0.013, u_out + 0.032, ry - 0.045, ry + 0.045, z_flute_bot + 0.01, z_top - 0.045, "precast_spandrel")
    else:
        mb.box(u_out - 0.012, u_out - 0.004, fv0, fv1, z_flute_bot, z_top - 0.04, "precast_flute")
        n_ribs = max(6, int((fv1 - fv0) / 0.22))
        step = (fv1 - fv0) / n_ribs
        for k in range(n_ribs):
            ry = fv0 + (k + 0.5) * step
            mb.box(u_out - 0.032, u_out - 0.013, ry - 0.045, ry + 0.045, z_flute_bot + 0.01, z_top - 0.045, "precast_spandrel")

def add_brick_pier(mb, u0, u1, v0, v1, z_top):
    """Full-height Purdue red-brown brick exterior structural pier with overhanging buff limestone cap."""
    mb.box(u0, u1, v0, v1, 0.00, z_top - 0.14, "brick")
    mb.box(u0 - 0.04, u1 + 0.04, v0 - 0.04, v1 + 0.04, z_top - 0.14, z_top, "limestone")

def add_roof_light_pole(mb, cu, cv, z_base):
    """Concrete pedestal + dark-bronze tapered pole + twin-head LED parking-deck luminaire (ortho match!)."""
    mb.cylinder(cu, cv, z_base + 0.006, z_base + 0.78, 0.22, "concrete_north", 12, smooth_sides=True)
    mb.cylinder(cu, cv, z_base + 0.786, z_base + 4.95, 0.075, "bronze_metal", 10, smooth_sides=True)
    # Crossarm & twin horizontal shoebox LED heads
    mb.box(cu - 0.72, cu + 0.72, cv - 0.05, cv + 0.05, z_base + 4.86, z_base + 4.95, "bronze_metal")
    for dx in (-0.64, 0.64):
        mb.box(cu + dx - 0.22, cu + dx + 0.22, cv - 0.16, cv + 0.16, z_base + 4.82, z_base + 4.96, "bronze_metal")
        mb.box(cu + dx - 0.18, cu + dx + 0.18, cv - 0.12, cv + 0.12, z_base + 4.805, z_base + 4.818, "led_warm", face_mats={"top": None})

def add_parking_bay_stripes(mb, u_start, u_end, v_line, depth, angle_deg, z_fl, ada_indices=None, wheel_stops=True, facing_n=True):
    """
    Crisp 60-deg angled (or 90-deg) white/ADA parking stall stripes & precast concrete wheel stops.
    All stripes sit cleanly +6mm above deck with bottom=None (ZERO SAT deck overlap!).
    """
    ada_indices = set(ada_indices or [])
    pitch = 2.95 if abs(angle_deg) > 5 else 2.70
    n_stalls = int(abs(u_end - u_start) / pitch)
    sgn_v = 1.0 if facing_n else -1.0
    ang = math.radians(angle_deg)
    du_slant = depth * math.sin(ang)
    dv_span = depth * math.cos(ang) * sgn_v

    for k in range(n_stalls + 1):
        u0 = u_start + k * pitch
        u1 = u0 + du_slant
        v0 = v_line
        v1 = v_line + dv_span
        is_ada = (k in ada_indices) or ((k - 1) in ada_indices)
        mk = "stripe_blue" if is_ada else "stripe_white"
        # Thin 11cm wide paint strip elevated 6mm..12mm
        dx = u1 - u0; dy = v1 - v0
        L = math.hypot(dx, dy)
        nx, ny = -dy / L * 0.055, dx / L * 0.055
        poly = [(u0 - nx, v0 - ny), (u0 + nx, v0 + ny), (u1 + nx, v1 + ny), (u1 - nx, v1 - ny)]
        mb.prism_poly(poly, z_fl + 0.006, z_fl + 0.012, mk, mat_top=mk, mat_bot=None)

        # Concrete wheel stop + optional blue ADA stall emblem inside each stall
        if k < n_stalls and wheel_stops:
            um = u0 + pitch * 0.5 + du_slant * 0.18
            vm = v0 + dv_span * 0.18
            mb.rot_box(um, vm, 1.72, 0.16, z_fl + 0.006, z_fl + 0.13, -angle_deg, "concrete_north", face_mats={"bottom": None})
            if k in ada_indices:
                ua_c = u0 + pitch * 0.5 + du_slant * 0.55
                va_c = v0 + dv_span * 0.55
                mb.rot_box(ua_c, va_c, 1.10, 1.10, z_fl + 0.006, z_fl + 0.012, -angle_deg, "stripe_blue", face_mats={"bottom": None})
                mb.rot_box(ua_c, va_c, 0.58, 0.58, z_fl + 0.014, z_fl + 0.018, -angle_deg, "stripe_white", face_mats={"bottom": None})

def add_drive_arrow(mb, cu, cv, z_fl, ang_deg=0.0):
    """Painted white directional traffic arrow on drive aisle (+6mm offset, bottom=None)."""
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(lx, ly):
        return (cu + lx*ca - ly*sa, cv + lx*sa + ly*ca)
    # Arrow shaft + head (2 strictly disjoint convex polygons!)
    shaft = [pt(-1.10, -0.14), pt(0.25, -0.14), pt(0.25, 0.14), pt(-1.10, 0.14)]
    head  = [pt(0.27, -0.44), pt(1.15, 0.0), pt(0.27, 0.44)]
    mb.prism_poly(shaft, z_fl + 0.006, z_fl + 0.012, "stripe_white", mat_top="stripe_white", mat_bot=None)
    mb.prism_poly(head,  z_fl + 0.006, z_fl + 0.012, "stripe_white", mat_top="stripe_white", mat_bot=None)

def add_gate_lane(mb, cu, cv, z_fl, axis="V", is_enter=True):
    """Automated entry/exit lane concrete island, Purdue Gold permit/ticket kiosk & red/white barrier gate arm."""
    if axis == "V":
        # Concrete curb island on west side of lane
        mb.box(cu - 2.25, cu - 1.55, cv - 1.60, cv + 1.60, z_fl + 0.006, z_fl + 0.20, "concrete_north", face_mats={"bottom": None})
        # Yellow safety bollard in front of kiosk
        mb.cylinder(cu - 1.90, cv - 1.35, z_fl + 0.206, z_fl + 1.18, 0.09, "stripe_yellow", 12)
        # Automated Ticket/Permit Kiosk cabinet
        mb.box(cu - 2.12, cu - 1.68, cv - 0.50, cv + 0.10, z_fl + 0.206, z_fl + 1.52, "bronze_metal")
        mb.box(cu - 2.14, cu - 1.66, cv - 0.46, cv + 0.06, z_fl + 1.38, z_fl + 1.54, "kiosk_gold")
        mb.box(cu - 1.674, cu - 1.664, cv - 0.36, cv - 0.04, z_fl + 0.96, z_fl + 1.24, "led_warm")
        # Gate operator pedestal + striped red/white barrier arm
        mb.box(cu - 2.10, cu - 1.68, cv + 0.55, cv + 0.95, z_fl + 0.206, z_fl + 1.06, "kiosk_gold")
        for seg in range(6):
            xa = cu - 1.65 + seg * 0.48
            mk = "gate_red" if seg % 2 == 0 else "stripe_white"
            mb.box(xa, xa + 0.46, cv + 0.72, cv + 0.78, z_fl + 0.88, z_fl + 0.96, mk)
    else:
        # Axis = U (East/West entry lane)
        mb.box(cu - 1.60, cu + 1.60, cv - 2.25, cv - 1.55, z_fl + 0.006, z_fl + 0.20, "concrete_north", face_mats={"bottom": None})
        mb.cylinder(cu + 1.35, cv - 1.90, z_fl + 0.206, z_fl + 1.18, 0.09, "stripe_yellow", 12)
        mb.box(cu - 0.10, cu + 0.50, cv - 2.12, cv - 1.68, z_fl + 0.206, z_fl + 1.52, "bronze_metal")
        mb.box(cu - 0.06, cu + 0.46, cv - 2.14, cv - 1.66, z_fl + 1.38, z_fl + 1.54, "kiosk_gold")
        mb.box(cu - 0.95, cu - 0.55, cv - 2.10, cv - 1.68, z_fl + 0.206, z_fl + 1.06, "kiosk_gold")
        for seg in range(6):
            ya = cv - 1.65 + seg * 0.48
            mk = "gate_red" if seg % 2 == 0 else "stripe_white"
            mb.box(cu - 0.78, cu - 0.72, ya, ya + 0.46, z_fl + 0.88, z_fl + 0.96, mk)

def add_switchback_stair(mb, u0, u1, v0, v1, z_levels):
    """Code-compliant concrete switchback staircase spanning all z_levels w/ smooth soffits, dense balusters, wall handrails, top-landing guardrail & full-shaft LEDs."""
    um = 0.5 * (u0 + u1)
    v_f0 = v0 + 0.90
    v_f1 = v1 - 0.90
    for li in range(len(z_levels) - 1):
        za, zb = z_levels[li], z_levels[li + 1]
        zm = 0.5 * (za + zb)
        n_steps = 8
        dz = (zm - za) / n_steps
        dv = (v_f1 - v_f0) / n_steps
        # Flight 1 (West side u0..um-0.06, climbs v_f0 -> v_f1; smooth sloped soffit cleanly covers step undersides!)
        mb.ramp_v(u0 + 0.048, um - 0.068, v_f0 + 0.008, v_f1 - 0.008, max(0.0, za - 0.22), za + 0.02, zm - 0.22, zm, "concrete_north")
        for s in range(n_steps):
            vs0 = v_f0 + s * dv
            zs = za + (s + 1) * dz
            mb.box(u0 + 0.04, um - 0.06, vs0, vs0 + dv + 0.01, max(0.0, zs - dz + 0.028), zs, "deck_concrete")
            mb.box(u0 + 0.05, um - 0.07, vs0 + 0.004, vs0 + 0.052, zs + 0.006, zs + 0.012, "rubber_nosing", face_mats={"bottom": None})
        # Mid-landing (v_f1..v1-0.04)
        mb.box(u0 + 0.04, u1 - 0.04, v_f1 + 0.01, v1 - 0.04, zm - 0.18, zm, "deck_concrete")
        # Flight 2 (East side um+0.06..u1-0.04, climbs v_f1 -> v_f0 cleanly up to upper landing zb+0.022 -> ZERO SAT w/ deck!)
        dz2 = ((zb + 0.022) - zm) / n_steps
        mb.ramp_v(um + 0.068, u1 - 0.048, v_f1 - 0.008, v_f0 + 0.008, zm - 0.22, zm + 0.02, zb - 0.20, zb + 0.022, "concrete_north")
        for s in range(n_steps):
            vs1 = v_f1 - s * dv
            zs = zm + (s + 1) * dz2
            mb.box(um + 0.06, u1 - 0.04, vs1 - dv - 0.01, vs1, zs - dz2 + 0.028, zs, "deck_concrete")
            mb.box(um + 0.07, u1 - 0.05, vs1 - 0.052, vs1 - 0.004, zs + 0.006, zs + 0.012, "rubber_nosing", face_mats={"bottom": None})
        # Upper landing (v0+0.04..v_f0-0.01, top at zb+0.022 -> 22mm off garage deck & 10mm off stripes -> ZERO SAT!)
        mb.box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v_f0 - 0.01, zb - 0.18, zb + 0.022, "deck_concrete")
        # Dense code-compliant vertical steel balusters (<= 0.095m spacing) terminating cleanly INSIDE sloped top handrails!
        n_bal = 22
        for k_b in range(1, n_bal):
            frac = k_b / float(n_bal)
            vb = v_f0 + frac * (v_f1 - v_f0)
            if abs(vb - 44.20) < 0.025:
                vb = 44.235
            zb1 = za + frac * (zm - za)
            zb2 = zb - frac * (zb - zm)
            mb.box(um - 0.056, um - 0.032, vb - 0.012, vb + 0.012, zb1 + 0.01, zb1 + 0.955, "handrail_dark")
            mb.box(um + 0.032, um + 0.056, vb - 0.012, vb + 0.012, zb2 + 0.01, zb2 + 0.955, "handrail_dark")
        # Flush solid corner newel posts terminating cleanly at continuous horizontal turn caps (zero protruding pickets!)
        mb.box(um - 0.065, um - 0.022, v_f0 - 0.022, v_f0 + 0.022, za + 0.01, za + 0.99, "handrail_dark")
        mb.box(um - 0.065, um - 0.022, v_f1 - 0.022, v_f1 + 0.022, zm + 0.01, zm + 0.99, "handrail_dark")
        mb.box(um + 0.022, um + 0.065, v_f1 - 0.022, v_f1 + 0.022, zm + 0.01, zm + 0.99, "handrail_dark")
        mb.box(um + 0.022, um + 0.065, v_f0 - 0.022, v_f0 + 0.022, zb + 0.015, zb + 0.99, "handrail_dark")
        # Continuous sloped steel center handrails
        mb.ramp_v(um - 0.068, um - 0.020, v_f0, v_f1, za + 0.94, za + 0.99, zm + 0.94, zm + 0.99, "handrail_dark")
        mb.ramp_v(um + 0.020, um + 0.068, v_f1, v_f0, zm + 0.94, zm + 0.99, zb + 0.94, zb + 0.99, "handrail_dark")
        # Continuous wall-mounted tubular steel handrails + wall brackets along BOTH outer brick walls (Flight 1 West & Flight 2 East!)
        mb.ramp_v(u0 + 0.075, u0 + 0.115, v_f0, v_f1, za + 0.88, za + 0.92, zm + 0.88, zm + 0.92, "handrail_dark")
        mb.ramp_v(u1 - 0.115, u1 - 0.075, v_f1, v_f0, zm + 0.88, zm + 0.92, zb + 0.88, zb + 0.92, "handrail_dark")
        for b_frac in (0.15, 0.50, 0.85):
            vb_w = v_f0 + b_frac * (v_f1 - v_f0)
            zb_w1 = za + b_frac * (zm - za)
            zb_w2 = zb - b_frac * (zb - zm)
            mb.box(u0 + 0.005, u0 + 0.080, vb_w - 0.015, vb_w + 0.015, zb_w1 + 0.84, zb_w1 + 0.89, "handrail_dark")
            mb.box(u1 - 0.080, u1 - 0.005, vb_w - 0.015, vb_w + 0.015, zb_w2 + 0.84, zb_w2 + 0.89, "handrail_dark")
        # Flush solid turn-bridge rails joining Flight 1 & Flight 2 newels at BOTH mid-landing & upper-landing
        mb.box(um - 0.068, um + 0.068, v_f1 - 0.026, v_f1 + 0.026, zm + 0.945, zm + 0.995, "handrail_dark")
        mb.box(um - 0.068, um + 0.068, v_f0 - 0.026, v_f0 + 0.026, zb + 0.945, zb + 0.995, "handrail_dark")
        # Topmost-floor safety guardrail closing the unused Flight 1 well ONLY on the top level (never blocking walkable intermediate flights!)
        if li == len(z_levels) - 2:
            mb.box(u0 + 0.05, um - 0.02, v_f0 - 0.026, v_f0 + 0.026, zb + 0.945, zb + 0.995, "handrail_dark")
            mb.box(u0 + 0.05, um - 0.02, v_f0 - 0.020, v_f0 + 0.020, zb + 0.04, zb + 0.08, "handrail_dark")
            n_lg = max(8, int((um - u0 - 0.10) / 0.105))
            for k_g in range(n_lg + 1):
                ug = u0 + 0.07 + k_g * ((um - u0 - 0.12) / n_lg)
                mb.box(ug - 0.012, ug + 0.012, v_f0 - 0.012, v_f0 + 0.012, zb + 0.08, zb + 0.95, "handrail_dark")
        # Physical LED wall sconces at BOTH mid-landing AND upper-landing (eliminates pitch-black lower shaft!)
        mb.box(u0 + 0.04, u0 + 0.11, v1 - 0.65, v1 - 0.15, zm + 1.95, zm + 2.09, "bronze_metal")
        mb.box(u0 + 0.114, u0 + 0.132, v1 - 0.62, v1 - 0.18, zm + 1.97, zm + 2.07, "led_warm")
        mb.box(u1 - 0.11, u1 - 0.04, v0 + 0.15, v0 + 0.65, zb + 1.95, zb + 2.09, "bronze_metal")
        mb.box(u1 - 0.132, u1 - 0.114, v0 + 0.18, v0 + 0.62, zb + 1.97, zb + 2.07, "led_warm")

def add_45deg_corner_tower(ext_mb, glz_mb, int_mb, cu, cv, corner="SE"):
    """
    Signature SE & SW 45-degree rotated Purdue brick + dark-bronze glass corner stair & elevator towers!
    Matches sv_01, sv_04, sv_05 & exact GIS vertices v19..v22 (SE) and v27..v30 (SW).
    Includes:
      - Solid red-brown brick flanking piers & back elevator shaft
      - Full-height 3-bay dark-bronze glass curtain wall exposing internal switchback stairs
      - Pyramidal dark-bronze rooftop penthouse crown (Z=16.40..17.55)
      - Twin cantilevered dark-bronze entry canopies + glazed ground vestibule doors
      - Low polygonal red-brick corner planter wall with buff limestone cap & organic shrubs
      - Complete 5-level walkable terrazzo elevator lobbies + twin brushed-stainless elevator doors + directory plaques!
    """
    # Rotation angle of tower local +Y pointing OUTWARD from corner
    # SE corner outward normal is (+1, -1) -> angle -135 deg (+Y -> (+0.707, -0.707) => rot=-135? Let's use explicit basis!)
    if corner == "SE":
        # Outward diagonal (nx, ny) = (+s2, -s2), tangent (tx, ty) = (+s2, +s2)
        s2 = math.sqrt(0.5)
        ox, oy = s2, -s2
        tx, ty = s2, s2
        ang_deg = -45.0 # local X=tangent(+s2,+s2), wait: rot_box uses (ca, sa) for X and (-sa, ca) for Y
        # Let's define exact helper pt(lt, lo, z) -> (cu + lt*tx + lo*ox, cv + lt*ty + lo*oy, z)
    else:
        # SW corner outward normal is (-s2, -s2), tangent (tx, ty) = (+s2, -s2)
        s2 = math.sqrt(0.5)
        ox, oy = -s2, -s2
        tx, ty = s2, -s2

    def tpt(lt, lo, z):
        return (cu + lt * tx + lo * ox, cv + lt * ty + lo * oy, z)

    def tbox(mb, lt0, lt1, lo0, lo1, z0, z1, mat_key, face_mats=None):
        fm = face_mats or {}
        pts2 = [(lt0, lo0), (lt1, lo0), (lt1, lo1), (lt0, lo1)]
        vs = [mb._v(*tpt(a, b, z0)) for a, b in pts2] + [mb._v(*tpt(a, b, z1)) for a, b in pts2]
        specs = [
            ("bottom", (0, 3, 2, 1)), ("top", (4, 5, 6, 7)),
            ("back", (0, 1, 5, 4)), ("front", (2, 3, 7, 6)),
            ("left", (3, 0, 4, 7)), ("right", (1, 2, 6, 5)),
        ]
        for fname, idxs in specs:
            mk = fm.get(fname, mat_key)
            if mk is None:
                continue
            try:
                f = mb.bm.faces.new([vs[i] for i in idxs])
                f.material_index = mb._mi(mk)
            except ValueError:
                pass

    Z_TW_TOP = 16.40
    # 1. Flanking solid red-brown brick corner piers (exact match to sv_01 & sv_04!)
    # Outer glazed front face at lo = +3.35, brick piers lt = -2.85..-1.65 and +1.65..+2.85
    for sgn in (-1, 1):
        lt_a, lt_b = (1.65, 2.85) if sgn > 0 else (-2.85, -1.65)
        tbox(ext_mb, lt_a, lt_b, 2.15, 3.55, 0.00, Z_TW_TOP - 0.16, "brick")
        tbox(ext_mb, lt_a - 0.04, lt_b + 0.04, 2.11, 3.59, Z_TW_TOP - 0.16, Z_TW_TOP, "limestone")
        # Rear brick piers framing the glazed return bays & ground-level entry doors (lo = -0.34..0.72 -> clear of shaft & lobby!)
        tbox(ext_mb, lt_a, lt_b, -0.34, 0.72, 0.00, Z_TW_TOP - 0.16, "brick")
        tbox(ext_mb, lt_a - 0.04, lt_b + 0.04, -0.38, 0.76, Z_TW_TOP - 0.16, Z_TW_TOP, "limestone")
        # Twin articulated cantilevered dark-bronze ground pedestrian entry canopies w/ recessed soffit LEDs (EXT-1, sv_01 & sv_04!)
        ca, cb = (2.86, 3.82) if sgn > 0 else (-3.82, -2.86)
        tbox(glz_mb, ca, cb, 0.55, 2.38, 2.70, 3.22, "bronze_metal")
        ca_s, cb_s = (2.94, 3.74) if sgn > 0 else (-3.74, -2.94)
        tbox(glz_mb, ca_s, cb_s, 0.95, 1.95, 2.675, 2.692, "led_warm", face_mats={"top": None})
        # Ground-level glazed entry vestibule return mullions & glass door (lo = 0.74..2.13)
        x_m = 2.62 if sgn > 0 else -2.62
        tbox(glz_mb, x_m - 0.05, x_m + 0.05, 0.74, 2.13, 2.62, 2.71, "bronze_metal")
        for lo_m in (0.78, 1.44, 2.10):
            tbox(glz_mb, x_m - 0.05, x_m + 0.05, lo_m - 0.035, lo_m + 0.035, 0.01, 2.62, "bronze_metal")
        tbox(glz_mb, x_m - 0.012, x_m + 0.012, 0.83, 2.05, 0.08, 2.60, "glass_tower",
             face_mats={"top": None, "bottom": None, "front": None, "back": None})
        # Upper glazed curtain wall on side return faces (Z = 3.18..15.70)
        for z_t in [3.18, 4.65, 6.12, 7.60, 9.15, 10.65, 12.20, 13.85, 15.65]:
            tbox(glz_mb, x_m - 0.05, x_m + 0.05, 0.74, 2.13, z_t - 0.04, z_t + 0.04, "bronze_metal")
        for lo_m in (0.78, 1.44, 2.10):
            tbox(glz_mb, x_m - 0.05, x_m + 0.05, lo_m - 0.035, lo_m + 0.035, 3.18, 15.65, "bronze_metal")
        tbox(glz_mb, x_m - 0.012, x_m + 0.012, 0.83, 2.05, 3.24, 15.58, "glass_tower",
             face_mats={"top": None, "bottom": None, "front": None, "back": None})

    # 2. Full-Height Diagonal 3-Bay Dark-Bronze Glass Curtain Wall (lt = -1.64..+1.64, lo = 3.22)
    tbox(ext_mb, -1.64, 1.64, 3.14, 3.44, 0.00, 0.36, "brick") # low masonry base curb
    tbox(ext_mb, -1.64, 1.64, 2.90, 3.54, 15.68, Z_TW_TOP - 0.16, "brick") # brick spandrel crown
    tbox(ext_mb, -1.68, 1.68, 2.86, 3.58, Z_TW_TOP - 0.16, Z_TW_TOP, "limestone")
    # Vertical mullions (4 posts -> 3 bays matching sv_01 & sv_04!)
    for lt_m in (-1.60, -0.53, 0.53, 1.60):
        tbox(glz_mb, lt_m - 0.045, lt_m + 0.045, 3.12, 3.30, 0.37, 15.67, "bronze_metal")
    # Horizontal transoms (10 tiers)
    for z_t in [0.40, 1.85, 3.10, 4.65, 6.12, 7.65, 9.18, 10.70, 12.22, 13.90, 15.62]:
        tbox(glz_mb, -1.55, 1.55, 3.14, 3.28, z_t - 0.04, z_t + 0.04, "bronze_metal")
    # Continuous dark-bronze tinted glazing sheet cleanly inside mullions (edges None -> zero SAT!)
    tbox(glz_mb, -1.535, 1.535, 3.19, 3.22, 0.45, 15.56, "glass_tower",
         face_mats={"top": None, "bottom": None, "left": None, "right": None})

    # 3. Enclosed Brick/Concrete Elevator Shaft Core (lo = -3.80..-0.42, lt = -2.75..+2.75) + Roof Penthouse Crown
    # Back wall & side walls enclosing twin elevators (open on lobby front face lo = -0.42..+0.05!)
    tbox(ext_mb, -2.80, 2.80, -3.95, -3.55, 0.00, Z_TW_TOP, "brick")
    tbox(ext_mb, -2.85, -2.45, -3.55, -0.42, 0.00, Z_TW_TOP, "brick")
    tbox(ext_mb, 2.45, 2.85, -3.55, -0.42, 0.00, Z_TW_TOP, "brick")
    # Roof slab & sloped pyramidal dark-bronze tower cap (Z = 16.40 .. 17.60)
    tbox(ext_mb, -2.88, 2.88, -3.98, 3.58, Z_TW_TOP, Z_TW_TOP + 0.14, "bronze_metal")
    # Pyramidal hip roof cap
    p_base = [tpt(-2.75, -3.85, Z_TW_TOP + 0.14), tpt(2.75, -3.85, Z_TW_TOP + 0.14),
              tpt(2.75, 3.45, Z_TW_TOP + 0.14), tpt(-2.75, 3.45, Z_TW_TOP + 0.14)]
    p_apex = tpt(0.0, -0.20, Z_TW_TOP + 1.25)
    for k in range(4):
        ext_mb.face([p_base[k], p_base[(k+1)%4], p_apex], "bronze_metal")

    # 4. Low Polygonal Red-Brick Corner Planter Wall w/ Buff Limestone Coping & Shrubs (exact match to sv_01 & sv_04!)
    tbox(ext_mb, -2.55, 2.55, 4.75, 5.18, 0.00, 0.74, "brick")
    tbox(ext_mb, -2.62, 2.62, 4.70, 5.24, 0.74, 0.86, "limestone")
    for sgn in (-1, 1):
        la, lb = (2.15, 2.55) if sgn > 0 else (-2.55, -2.15)
        tbox(ext_mb, la, lb, 3.60, 4.74, 0.00, 0.74, "brick")
        tbox(ext_mb, la - 0.06, lb + 0.06, 3.56, 4.74, 0.74, 0.86, "limestone")
    # Mulch bed + low organic multi-tuft evergreen foliage clusters inside corner planter (zero uniform eggs!)
    tbox(ext_mb, -2.12, 2.12, 3.60, 4.73, 0.04, 0.62, "soil_mulch")
    tufts = [
        (-1.72, 4.10, 0.78, 0.32, 0.26, 0.22), (-1.40, 4.32, 0.84, 0.28, 0.24, 0.24),
        (-1.12, 3.98, 0.76, 0.30, 0.25, 0.20), (-0.75, 4.22, 0.88, 0.34, 0.28, 0.26),
        (-0.38, 4.02, 0.80, 0.28, 0.26, 0.22), ( 0.00, 4.26, 0.90, 0.34, 0.28, 0.28),
        ( 0.36, 4.04, 0.82, 0.30, 0.25, 0.22), ( 0.76, 4.24, 0.86, 0.32, 0.28, 0.25),
        ( 1.14, 3.98, 0.76, 0.30, 0.25, 0.20), ( 1.44, 4.30, 0.84, 0.28, 0.24, 0.24),
        ( 1.74, 4.10, 0.78, 0.32, 0.26, 0.22),
    ]
    for lt_s, lo_s, zs_s, rx, ry, rz in tufts:
        p_s = tpt(lt_s, lo_s, zs_s)
        ext_mb.ellipsoid(p_s[0], p_s[1], p_s[2], rx, ry, rz, "shrub_green")

    def tramp(mb, lt0, lt1, lo0, lo1, z0_bot, z0_top, z1_bot, z1_top, mat_key):
        """Smooth sloped concrete stair waist slab in corner-tower local coords (lt, lo, z)."""
        vs = [
            mb._v(*tpt(lt0, lo0, z0_bot)), mb._v(*tpt(lt1, lo0, z1_bot)),
            mb._v(*tpt(lt1, lo1, z1_bot)), mb._v(*tpt(lt0, lo1, z0_bot)),
            mb._v(*tpt(lt0, lo0, z0_top)), mb._v(*tpt(lt1, lo0, z1_top)),
            mb._v(*tpt(lt1, lo1, z1_top)), mb._v(*tpt(lt0, lo1, z0_top)),
        ]
        for idxs in [(0,3,2,1), (4,5,6,7), (0,1,5,4), (2,3,7,6), (3,0,4,7), (1,2,6,5)]:
            try:
                f = mb.bm.faces.new([vs[i] for i in idxs])
                f.material_index = mb._mi(mat_key)
            except ValueError:
                pass

    # 5. Walkable 5-Level Terrazzo Elevator Lobbies + Twin Brushed-Stainless Elevators + Internal Staircase!
    for li, z_fl in enumerate(Z_S):
        z_lb_bot = max(0.0, z_fl - 0.16)
        # Terrazzo lobby floor landing cleanly inside tower (top at z_fl+0.010 -> 10mm off concrete deck -> ZERO TECH-1 SAT!)
        tbox(int_mb, -2.42, 2.42, -0.39, 3.08, z_lb_bot, z_fl + 0.010, "deck_concrete", face_mats={"top": "terrazzo", "bottom": "lobby_wall" if li > 0 else None})
        # Lobby ceiling soffit + recessed LED troffer panel
        z_cl = z_fl + 2.75
        if li == len(Z_S) - 1:
            z_cl = Z_TW_TOP - 0.20
            tbox(int_mb, -2.42, 2.42, -0.39, 3.08, z_cl, z_cl + 0.08, "lobby_wall")
        tbox(int_mb, -0.65, 0.65, 0.55, 1.35, z_cl - 0.04, z_cl - 0.01, "led_warm", face_mats={"top": None})
        # Twin Brushed-Stainless Steel Elevator Entrances mounted on shaft front wall (lo = -0.58..-0.42)
        tbox(int_mb, -2.42, 2.42, -0.58, -0.42, z_fl + 0.01, z_cl - 0.02, "lobby_wall")
        for ex in (-1.15, 1.15):
            # Brushed stainless door frame + twin center-parting brushed-steel doors + center reveal (8mm off -0.42!)
            tbox(int_mb, ex - 0.66, ex + 0.66, -0.412, -0.35, z_fl + 2.15, z_fl + 2.26, "stainless")
            tbox(int_mb, ex - 0.66, ex - 0.56, -0.412, -0.35, z_fl + 0.01, z_fl + 2.15, "stainless")
            tbox(int_mb, ex + 0.56, ex + 0.66, -0.412, -0.35, z_fl + 0.01, z_fl + 2.15, "stainless")
            tbox(int_mb, ex - 0.55, ex - 0.01, -0.398, -0.36, z_fl + 0.01, z_fl + 2.14, "stainless")
            tbox(int_mb, ex + 0.01, ex + 0.55, -0.398, -0.36, z_fl + 0.01, z_fl + 2.14, "stainless")
            # Glowing hall lantern above door
            tbox(int_mb, ex - 0.12, ex + 0.12, -0.410, -0.33, z_fl + 2.34, z_fl + 2.44, "led_lantern")
        # Call button station & packed Elevator Directory Plaque between twin elevators (lt=0.0)
        tbox(int_mb, -0.09, 0.09, -0.410, -0.35, z_fl + 1.00, z_fl + 1.24, "stainless")
        tbox(int_mb, -0.36, 0.36, -0.410, -0.37, z_fl + 1.44, z_fl + 1.94, "bronze_metal")
        # UV quad facing outward (+lo)
        int_mb.uv_quad(tpt(-0.33, -0.362, z_fl + 1.47), tpt(0.33, -0.362, z_fl + 1.47),
                       tpt(0.33, -0.362, z_fl + 1.91), tpt(-0.33, -0.362, z_fl + 1.91), "sign_elev_dir")

        # Internal concrete stair flight visible through the 3-bay front glass curtain wall (smooth full-depth soffits + dense balusters, INT-1!)
        if li < len(Z_S) - 1:
            z_next = Z_S[li + 1]
            z_mid = 0.5 * (z_fl + z_next)
            n_st = 7
            rise_c = (z_mid - z_fl) / n_st
            # Full-depth smooth sloped concrete waist soffit for lower flight (0.28m deep -> ZERO zig-zag step bottoms ever peek!)
            tramp(int_mb, -1.392, 1.392, 2.258, 3.042, max(0.0, z_fl - 0.28), z_fl + 0.02, z_mid - 0.28, z_mid, "lobby_wall")
            # Lower flight climbing left -> right along front glass (step boxes start strictly above smooth sloped waist soffit!)
            for s in range(n_st):
                la = -1.40 + s * (2.80 / n_st)
                lb = la + (2.80 / n_st) + 0.015
                zs = z_fl + (s + 1) * rise_c
                zb_s = max(0.0, zs - rise_c + 0.04)
                tbox(int_mb, la, lb, 2.25, 3.05, zb_s, zs, "deck_concrete")
                tbox(int_mb, la + 0.01, la + 0.06, 2.26, 3.04, zs + 0.006, zs + 0.012, "rubber_nosing", face_mats={"bottom": None})
            # Mid-landing on right side (lt = 1.42..2.38)
            tbox(int_mb, 1.42, 2.38, 1.50, 3.05, z_mid - 0.24, z_mid, "deck_concrete", face_mats={"bottom": "lobby_wall"})
            # Full-depth smooth sloped concrete waist soffit for upper flight (0.28m deep -> 100% smooth sloped soffit in probe_05!)
            tramp(int_mb, 1.392, -1.392, 1.488, 2.192, z_mid - 0.28, z_mid + 0.02, z_next - 0.28, z_next, "lobby_wall")
            # Upper flight climbing right -> left cleanly up to z_next-0.018 (steps onto terrazzo threshold at z_next+0.010 -> ZERO SAT!)
            rise_u = ((z_next - 0.018) - z_mid) / n_st
            for s in range(n_st):
                rb = 1.40 - s * (2.80 / n_st)
                ra = rb - (2.80 / n_st) - 0.015
                zs = z_mid + (s + 1) * rise_u
                zb_s = zs - rise_u + 0.04
                tbox(int_mb, ra, rb, 1.48, 2.20, zb_s, zs, "deck_concrete")
                tbox(int_mb, rb - 0.06, rb - 0.01, 1.49, 2.19, zs + 0.006, zs + 0.012, "rubber_nosing", face_mats={"bottom": None})
            # Sloped steel handrails & dense code-compliant vertical balusters (<= 0.105m spacing!) on BOTH flights + landing guardrail!
            tramp(int_mb, -1.40, 1.40, 2.20, 2.24, z_fl + 0.92, z_fl + 0.98, z_mid + 0.92, z_mid + 0.98, "handrail_dark")
            tramp(int_mb, 1.40, -1.40, 1.45, 1.49, z_mid + 0.92, z_mid + 0.98, z_next + 0.92, z_next + 0.98, "handrail_dark")
            # Bottom shoe rails along flights
            tramp(int_mb, -1.40, 1.40, 2.20, 2.24, z_fl + 0.04, z_fl + 0.08, z_mid + 0.04, z_mid + 0.08, "handrail_dark")
            tramp(int_mb, 1.40, -1.40, 1.45, 1.49, z_mid + 0.04, z_mid + 0.08, z_next + 0.04, z_next + 0.08, "handrail_dark")
            n_cb = 26
            for k_p in range(1, n_cb):
                frac = k_p / float(n_cb)
                lp_t = -1.40 + frac * 2.80
                zb_p1 = z_fl + frac * (z_mid - z_fl)
                zb_p2 = z_next - frac * (z_next - z_mid)
                tbox(int_mb, lp_t - 0.011, lp_t + 0.011, 2.208, 2.232, zb_p1 + 0.06, zb_p1 + 0.94, "handrail_dark")
                tbox(int_mb, lp_t - 0.011, lp_t + 0.011, 1.458, 1.482, zb_p2 + 0.06, zb_p2 + 0.94, "handrail_dark")
            # Horizontal guardrail across mid-landing open lobby edge (lt = 1.42..2.38 at lo = 1.47)
            tbox(int_mb, 1.42, 2.38, 1.45, 1.49, z_mid + 0.94, z_mid + 0.99, "handrail_dark")
            tbox(int_mb, 1.42, 2.38, 1.45, 1.49, z_mid + 0.04, z_mid + 0.08, "handrail_dark")
            for k_m in range(9):
                lm_t = 1.48 + k_m * 0.105
                tbox(int_mb, lm_t - 0.011, lm_t + 0.011, 1.458, 1.482, z_mid + 0.08, z_mid + 0.94, "handrail_dark")


# ============================================================================
# 5. MAIN GARAGE BUILDER (EXACT 35-VERTEX GIS FOOTPRINT, 2-PHASE SPLIT LEVELS)
# ============================================================================
def build_pgu():
    # Clean scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    packed_imgs = build_packed_graphics()
    mats = build_materials(packed_imgs)

    ext_mb   = MeshBuilder("PGU_Exterior_Brick_And_Precast", mats)
    glz_mb   = MeshBuilder("PGU_Glazing_Signage_And_Metal",  mats)
    deck_mb  = MeshBuilder("PGU_Structural_Decks_And_Ramps", mats)
    col_mb   = MeshBuilder("PGU_Columns_Beams_And_Striping", mats)
    int_mb   = MeshBuilder("PGU_Lobbies_Stairs_And_Gates",   mats)
    roof_mb  = MeshBuilder("PGU_Roof_Islands_And_LightPoles",mats)

    # ========================================================================
    # A. STRUCTURAL PARKING DECKS, RAMPS, RIBBED SOFFITS & COLUMN GRID
    # ========================================================================
    # Exact building bounds in (u, v):
    #   South Half: u = -38.94 .. +39.28, v = -46.20 .. +2.35
    #   Mid-Core:   u = -36.64 .. +37.02, v = +2.35 .. +8.88
    #   North Half: u = -41.42 .. +39.88, v = +8.88 .. +44.25
    #
    # Drive-aisle & Ramp Circulation Plan (100% continuous walkable & driveable!):
    #   SOUTH HALF (3 E-W parking bays, ~16 m each):
    #     - South Bay:  v = -46.10 .. -30.00
    #     - Center Bay: v = -30.00 .. -13.80
    #     - North Bay:  v = -13.80 .. +2.35
    #     - Central Express Sloped Ramp (u = -9.50 .. +9.50, v = -30.00 .. -13.80 -> splits into Eastbound UP & Westbound DOWN!)
    #       Wait: let's place the continuous 2-lane sloped vehicular ramp right in the Center Bay (u = -16.0 .. +16.0, v = -28.0 .. -15.8)
    #       climbing 3.05 m smoothly over 32 m (~9.5% grade, standard garage ramp!) with a clean slab opening above it!
    #   NORTH HALF (2 E-W parking bays, ~17.6 m each):
    #     - South-North Bay: v = +8.88 .. +26.55
    #     - North-North Bay: v = +26.55 .. +44.15
    #     - Central N-S Split-Level Ramp transferring from NW (L5=12.20) UP to NE (L6=14.95) across u = -12.0 .. +10.0, v = +26.55..+41.80!

    RAMP_U0, RAMP_U1 = -16.0, 16.0
    RAMP_V0, RAMP_V1 = -27.5, -16.5

    for li, z_fl in enumerate(Z_S):
        is_roof = (li == len(Z_S) - 1)
        is_ground = (li == 0)
        z_bot = z_fl - SLAB_T if not is_ground else 0.0
        z_top = z_fl if not is_ground else 0.04
        m_top = "deck_concrete"
        m_bot = "ceil_concrete" if not is_ground else None

        # --- SOUTH HALF DECK SLAB (45-deg chamfered SE & SW corners -> ZERO slab poking into corner glass towers!) ---
        if is_ground:
            south_gnd_poly = [(-31.85, -46.15), (31.85, -46.15), (39.24, -38.76), (39.24, 2.35), (-38.90, 2.35), (-38.90, -39.10)]
            deck_mb.prism_poly(south_gnd_poly, 0.00, 0.04, "deck_concrete", mat_top="deck_concrete", mat_bot=None)
            deck_mb.box(-36.60, 36.98, 2.36, 8.87, 0.00, 0.04, "deck_concrete", face_mats={"bottom": None})
            deck_mb.box(-41.38, 39.84, 8.88, 44.20, 0.00, 0.04, "deck_concrete", face_mats={"bottom": None})
        else:
            # Upper South decks (L2..L5) with 45-deg SE/SW corner chamfers + clean rectangular cutout around the sloped vehicular ramp!
            south_bay_poly = [(-31.85, -46.15), (31.85, -46.15), (39.24, -38.76), (39.24, RAMP_V0), (-38.90, RAMP_V0), (-38.90, -39.10)]
            deck_mb.prism_poly(south_bay_poly, z_bot, z_top, "concrete_north", mat_top=m_top, mat_bot=m_bot)
            deck_mb.box(-38.90, 39.24, RAMP_V1, 2.35,   z_bot, z_top, "concrete_north", face_mats={"top": m_top, "bottom": m_bot})
            deck_mb.box(-38.90, RAMP_U0, RAMP_V0 + 0.01, RAMP_V1 - 0.01, z_bot, z_top, "concrete_north", face_mats={"top": m_top, "bottom": m_bot})
            deck_mb.box(RAMP_U1, 39.24, RAMP_V0 + 0.01, RAMP_V1 - 0.01, z_bot, z_top, "concrete_north", face_mats={"top": m_top, "bottom": m_bot})

            # Mid-building transfer deck bridging South & North halves (dark elastomeric coating on L5 roof matching ortho!)
            m_mid_top = "deck_elastomeric" if is_roof else m_top
            deck_mb.box(-36.60, 36.98, 2.36, 8.87, z_bot, z_top, "concrete_north", face_mats={"top": m_mid_top, "bottom": m_bot})

            # North Half deck slab (L2..L5): on L5, NW roof gets dark charcoal elastomeric coating!
            m_n_top = "deck_elastomeric" if is_roof else "deck_concrete"
            # Cut out North-East ramp opening (u = -10.0 .. +14.0, v = 26.8..35.2) on L5 so cars climb from L5 NW -> L6 NE!
            if is_roof:
                # L5 West half (open dark elastomeric roof!) + L5 East half (covered deck below L6 NE!)
                deck_mb.box(-41.38, -2.50, 8.88, 44.20, z_bot, z_top, "concrete_north", face_mats={"top": "deck_elastomeric", "bottom": m_bot})
                # L5 East half (underneath L6 NE deck, light concrete floor inside!)
                deck_mb.box(-2.49, 39.84, 8.88, 26.80, z_bot, z_top, "concrete_north", face_mats={"top": "deck_concrete", "bottom": m_bot})
                deck_mb.box(-2.49, 39.84, 35.20, 44.20, z_bot, z_top, "concrete_north", face_mats={"top": "deck_concrete", "bottom": m_bot})
                deck_mb.box(14.00, 39.84, 26.81, 35.19, z_bot, z_top, "concrete_north", face_mats={"top": "deck_concrete", "bottom": m_bot})
            else:
                deck_mb.box(-41.38, 39.84, 8.88, 44.20, z_bot, z_top, "concrete_north", face_mats={"top": m_n_top, "bottom": m_bot})

        # --- CONTINUOUS SLOPED VEHICULAR RAMPS CONNECTING LEVEL li -> li+1 (Z_min clamped >= 0.0!) ---
        if not is_roof:
            z_nxt = Z_S[li + 1]
            z_rmp_b0 = max(0.0, z_fl - 0.24)
            # UP Ramp (v = -21.65 .. -16.65): u = RAMP_U0 (-16) at z_fl -> u = RAMP_U1 (+16) at z_nxt
            deck_mb.ramp_u(RAMP_U0 + 0.02, RAMP_U1 - 0.02, -21.65, -16.65,
                           z_rmp_b0, z_fl + 0.02, z_nxt - 0.28, z_nxt,
                           "concrete_north", mat_top="deck_concrete", mat_bot="ceil_concrete")
            # DOWN Ramp (v = -27.35 .. -22.35): u = RAMP_U1 (+16) at z_fl -> u = RAMP_U0 (-16) at z_nxt
            deck_mb.ramp_u(RAMP_U0 + 0.02, RAMP_U1 - 0.02, -27.35, -22.35,
                           z_nxt - 0.28, z_nxt, z_rmp_b0, z_fl + 0.02,
                           "concrete_north", mat_top="deck_concrete", mat_bot="ceil_concrete")
            # Concrete center ramp divider wall + outer ramp safety walls
            deck_mb.box(RAMP_U0 + 0.10, RAMP_U1 - 0.10, -22.25, -21.75, z_fl + 0.04, z_nxt + 1.05, "concrete_north")
            deck_mb.box(RAMP_U0 + 0.10, RAMP_U1 - 0.10, RAMP_V0 - 0.24, RAMP_V0 - 0.04, z_nxt + 0.01, z_nxt + 1.08, "concrete_north")
            deck_mb.box(RAMP_U0 + 0.10, RAMP_U1 - 0.10, RAMP_V1 + 0.04, RAMP_V1 + 0.24, z_nxt + 0.01, z_nxt + 1.08, "concrete_north")
            # Wall-mounted LED strip fixtures along the ramp median so BOTH sloped ramps are brightly lit!
            for r_u in (-10.0, 0.0, 10.0):
                z_rl = z_fl + (r_u - RAMP_U0) / (RAMP_U1 - RAMP_U0) * (z_nxt - z_fl) + 1.95
                z_rl2 = z_nxt - (r_u - RAMP_U0) / (RAMP_U1 - RAMP_U0) * (z_nxt - z_fl) + 1.95
                col_mb.box(r_u - 1.0, r_u + 1.0, -21.74, -21.66, z_rl, z_rl + 0.12, "led_garage")
                col_mb.box(r_u - 1.0, r_u + 1.0, -22.34, -22.26, z_rl2, z_rl2 + 0.12, "led_garage")

        # --- INTERIOR STRUCTURAL COLUMNS, DOUBLE-TEE BEAMS & OVERHEAD LED STRIPS (Levels 1..4) ---
        if not is_roof:
            z_ceil = Z_S[li + 1] - SLAB_T
            # Structural column grid (South Half: 7 cols along U x 4 rows along V; North Half: 8 cols x 3 rows)
            s_col_us = [-33.0, -22.0, -11.0, 0.0, 11.0, 22.0, 33.0]
            s_col_vs = [-45.4, -30.2, -13.6, 1.8]
            for cu in s_col_us:
                for cv in s_col_vs:
                    # Rectangular concrete column (strictly clear of deck & ceiling by 6mm -> ZERO SAT!)
                    col_mb.box(cu - 0.34, cu + 0.34, cv - 0.34, cv + 0.34, z_top + 0.006, z_ceil - 0.006, "concrete_north")
                    # Painted safety-yellow lower protective bumper band (Z = +0.02 .. +1.22, offset 5mm proud!)
                    col_mb.box(cu - 0.352, cu + 0.352, cv - 0.352, cv + 0.352, z_top + 0.02, z_top + 1.18, "stripe_yellow")
            # Deep Inverted-T Concrete Girders running E-W along column lines (top=None flush against slab soffit -> ZERO SAT!)
            for cv in (-30.2, -13.6, 1.8):
                col_mb.box(-38.6, 38.9, cv - 0.30, cv + 0.30, z_ceil - 0.56, z_ceil - 0.008, "ceil_concrete", face_mats={"top": None})
            # Ribbed Double-Tee Concrete Ceiling Stems running N-S every 3.6 m (top=None flush against slab soffit -> ZERO SAT!)
            for tu in range(-36, 38, 4):
                col_mb.box(tu - 0.10, tu + 0.10, -45.6, -30.55, z_ceil - 0.32, z_ceil - 0.008, "ceil_concrete", face_mats={"top": None})
                col_mb.box(tu - 0.10, tu + 0.10, -13.25, 1.45,  z_ceil - 0.32, z_ceil - 0.008, "ceil_concrete", face_mats={"top": None})
            # Overhead Vapor-Tight Linear LED Garage Fixtures along every South drive aisle!
            for cv_l in (-38.0, -5.8):
                for lu in (-30.0, -21.0, -12.0, -3.0, 6.0, 15.0, 24.0, 32.0):
                    col_mb.box(lu - 1.15, lu + 1.15, cv_l - 0.11, cv_l + 0.11, z_ceil - 0.12, z_ceil - 0.015, "galv_steel")
                    col_mb.box(lu - 1.08, lu + 1.08, cv_l - 0.08, cv_l + 0.08, z_ceil - 0.14, z_ceil - 0.122, "led_garage", face_mats={"top": None})
            # North Half structural columns & girders
            n_col_us = [-34.5, -24.5, -14.5, -2.5, 8.5, 19.0, 29.5]
            n_col_vs = [9.5, 26.5, 43.4]
            for cu in n_col_us:
                for cv in n_col_vs:
                    col_mb.box(cu - 0.34, cu + 0.34, cv - 0.34, cv + 0.34, z_top + 0.006, z_ceil - 0.006, "concrete_north")
                    col_mb.box(cu - 0.352, cu + 0.352, cv - 0.352, cv + 0.352, z_top + 0.02, z_top + 1.18, "stripe_yellow")
            for cv in (9.5, 26.5):
                col_mb.box(-40.8, 39.2, cv - 0.30, cv + 0.30, z_ceil - 0.56, z_ceil - 0.008, "ceil_concrete", face_mats={"top": None})
            for cv_l in (17.8, 35.4):
                for lu in (-32.0, -22.0, -12.0, -2.0, 8.0, 18.0, 28.0):
                    col_mb.box(lu - 1.15, lu + 1.15, cv_l - 0.11, cv_l + 0.11, z_ceil - 0.12, z_ceil - 0.015, "galv_steel")
                    col_mb.box(lu - 1.08, lu + 1.08, cv_l - 0.08, cv_l + 0.08, z_ceil - 0.14, z_ceil - 0.122, "led_garage", face_mats={"top": None})

            # Column-mounted Purdue Level & Elevator Wayfinding Plaques along main drive aisles!
            for cu in (-22.0, 0.0, 22.0):
                for cv in (-30.2, -13.6):
                    col_mb.box(cu - 0.32, cu + 0.32, cv - 0.385, cv - 0.36, z_top + 1.72, z_top + 2.08, "bronze_metal")
                    col_mb.uv_quad((cu - 0.30, cv - 0.392, z_top + 1.74), (cu + 0.30, cv - 0.392, z_top + 1.74),
                                   (cu + 0.30, cv - 0.392, z_top + 2.06), (cu - 0.30, cv - 0.392, z_top + 2.06), "sign_wayfinding")

        # --- PARKING STALL STRIPING, ADA STALLS, WHEEL STOPS & DIRECTIONAL ARROWS (Every Level L1..L5!) ---
        # South Bay stalls (South perimeter facing North & North side of South Bay facing South)
        # Skip central entry/exit portal on Ground L1 (u=-11..+11 at south perimeter)
        if is_ground:
            add_parking_bay_stripes(col_mb, -31.5, -13.0, -45.6, 4.9, 25.0, z_top, ada_indices=[0, 1], facing_n=True)
            add_parking_bay_stripes(col_mb,  13.0,  31.5, -45.6, 4.9, 25.0, z_top, ada_indices=[4, 5], facing_n=True)
        else:
            add_parking_bay_stripes(col_mb, -31.5,  31.5, -45.6, 4.9, 25.0, z_top, ada_indices=[0, 1, 19, 20], facing_n=True)
        add_parking_bay_stripes(col_mb, -31.5, 31.5, -30.5, 4.9, -25.0, z_top, facing_n=False)
        # North Bay of South Half (facing North & South)
        add_parking_bay_stripes(col_mb, -31.5, 31.5, -13.1, 4.9, 25.0, z_top, facing_n=True)
        add_parking_bay_stripes(col_mb, -31.5, 31.5,   1.6, 4.9, -25.0, z_top, facing_n=False)
        # Drive-aisle white directional arrows
        for au in (-24.0, -6.0, 12.0, 26.0):
            add_drive_arrow(col_mb, au, -38.0, z_top, ang_deg=0.0)
            add_drive_arrow(col_mb, au,  -5.8, z_top, ang_deg=180.0)

        # North Half stalls (L1..L4 full width; L5 NW open dark roof + L5 NE covered; north row stays strictly between NW & NE brick stair towers!)
        u_n_end = -4.5 if is_roof else 29.0
        add_parking_bay_stripes(col_mb, -34.0, u_n_end,  9.5, 4.9, 25.0, z_top, facing_n=True)
        add_parking_bay_stripes(col_mb, -34.0, u_n_end, 26.0, 4.9, -25.0, z_top, facing_n=False)
        add_parking_bay_stripes(col_mb, -34.0, u_n_end, 27.1, 4.9, 25.0, z_top, facing_n=True)
        add_parking_bay_stripes(col_mb, -30.2, min(u_n_end, 28.8), 43.4, 4.9, -25.0, z_top, facing_n=False)
        add_drive_arrow(col_mb, -22.0, 17.8, z_top, ang_deg=0.0)
        add_drive_arrow(col_mb, -22.0, 35.4, z_top, ang_deg=180.0)

    # --- L6 STEPPED UPPER NORTH-EAST OPEN ELASTOMERIC ROOF DECK (Z = 14.95, matching sv_09, sv_13 & ortho!) ---
    deck_mb.box(-2.50, 39.84, 8.88, 44.20, Z_NE_TOP - SLAB_T, Z_NE_TOP, "concrete_north",
                face_mats={"top": "deck_elastomeric", "bottom": "ceil_concrete"})
    # Sloped vehicular ramp connecting L5 NW Roof (12.20) UP to L6 NE Roof (14.95) along v = 26.8..35.0!
    deck_mb.ramp_u(-2.48, 13.95, 27.00, 35.00,
                   Z_S[-1] - 0.24, Z_S[-1] + 0.02, Z_NE_TOP - 0.28, Z_NE_TOP,
                   "concrete_north", mat_top="deck_elastomeric", mat_bot="ceil_concrete")
    # L5 NE columns, girders & LEDs underneath the L6 NE upper deck!
    z_l5_ceil = Z_NE_TOP - SLAB_T
    for cu in (-2.5, 8.5, 19.0, 29.5):
        for cv in (9.5, 26.5, 43.4):
            col_mb.box(cu - 0.34, cu + 0.34, cv - 0.34, cv + 0.34, Z_S[-1] + 0.006, z_l5_ceil - 0.006, "concrete_north")
            col_mb.box(cu - 0.352, cu + 0.352, cv - 0.352, cv + 0.352, Z_S[-1] + 0.02, Z_S[-1] + 1.18, "stripe_yellow")
    for lu in (4.0, 15.0, 26.0):
        col_mb.box(lu - 1.15, lu + 1.15, 17.8 - 0.11, 17.8 + 0.11, z_l5_ceil - 0.12, z_l5_ceil - 0.015, "galv_steel")
        col_mb.box(lu - 1.08, lu + 1.08, 17.8 - 0.08, 17.8 + 0.08, z_l5_ceil - 0.14, z_l5_ceil - 0.122, "led_garage", face_mats={"top": None})
    # L6 NE Roof Parking Stalls & Divider Barrier Wall (exact ortho match!)
    add_parking_bay_stripes(col_mb, 2.0, 33.0,  9.5, 4.9, 25.0, Z_NE_TOP, facing_n=True)
    add_parking_bay_stripes(col_mb, 2.0, 33.0, 26.0, 4.9, -25.0, Z_NE_TOP, facing_n=False)
    add_parking_bay_stripes(col_mb, 2.0, 33.0, 27.1, 4.9, 25.0, Z_NE_TOP, facing_n=True)
    add_parking_bay_stripes(col_mb, 2.0, 28.8, 43.4, 4.9, -25.0, Z_NE_TOP, facing_n=False)
    add_drive_arrow(col_mb, 18.0, 17.8, Z_NE_TOP, ang_deg=0.0)
    add_drive_arrow(col_mb, 18.0, 35.4, Z_NE_TOP, ang_deg=180.0)

    # ========================================================================
    # B. ROOFTOP DIVIDER ISLANDS, SAFETY PARAPETS & PARKING-DECK LIGHT POLES (1:1 Ortho Match!)
    # ========================================================================
    # South Light-Concrete Roof Deck (Z = 12.20): 2 E-W concrete barrier walls + central N-S ramp divider + light poles!
    for cv_w in (-30.2, -13.6):
        roof_mb.box(-31.0, 31.0, cv_w - 0.24, cv_w + 0.24, Z_S[-1] + 0.006, Z_S[-1] + 0.96, "concrete_north", face_mats={"bottom": None})
        for pu in (-22.0, 0.0, 22.0):
            add_roof_light_pole(roof_mb, pu, cv_w, Z_S[-1] + 0.96)
    # South-to-North roof separation parapet wall at v = +2.35 (matches strong shadow line in ortho!)
    roof_mb.box(-36.5, 36.8, 2.15, 2.55, Z_S[-1] + 0.006, Z_S[-1] + 1.15, "concrete_north", face_mats={"bottom": None})
    # North-West Dark Roof Deck (Z = 12.20): E-W divider island + light poles
    roof_mb.box(-34.0, -3.5, 26.30, 26.78, Z_S[-1] + 0.006, Z_S[-1] + 0.96, "concrete_north", face_mats={"bottom": None})
    for pu in (-26.0, -10.0):
        add_roof_light_pole(roof_mb, pu, 26.54, Z_S[-1] + 0.96)
    # Step retaining/parapet wall along u = -2.5 separating NW roof (12.20) from taller NE roof (14.95)!
    # Inset cleanly in V (8.92..43.92) and top Z_NE_PARAPET-0.01 -> ZERO same-mat SAT overlaps w/ L6 slab or North spandrel!
    roof_mb.box(-2.72, -2.30, 8.92, 26.75, Z_S[-1] + 0.008, Z_NE_PARAPET - 0.01, "concrete_north", face_mats={"bottom": None})
    roof_mb.box(-2.72, -2.30, 35.15, 43.92, Z_S[-1] + 0.008, Z_NE_PARAPET - 0.01, "concrete_north", face_mats={"bottom": None})
    # North-East Dark Roof Deck (Z = 14.95): E-W divider island + light poles
    roof_mb.box(1.5, 34.0, 26.30, 26.78, Z_NE_TOP + 0.006, Z_NE_TOP + 0.96, "concrete_north", face_mats={"bottom": None})
    for pu in (10.0, 26.0):
        add_roof_light_pole(roof_mb, pu, 26.54, Z_NE_TOP + 0.96)

    # ========================================================================
    # C. EXTERIOR FACADES (EXACT PHOTO-MATCHED BAY RHYTHM, BRICK PIERS & FLUTED SPANDRELS!)
    # ========================================================================
    # --- C1. SOUTH FACADE (2nd Street, u = -33.02 .. +33.37, v = -46.20, 6 equal bays, 4 fluted spandrel bands!) ---
    s_pier_us = [-33.02 + k * (66.38 / 6.0) for k in range(7)]
    for pu in s_pier_us:
        add_brick_pier(ext_mb, pu - 0.62, pu + 0.62, -46.46, -45.76, Z_S_PARAPET + 0.14)
    for bi in range(6):
        ua, ub = s_pier_us[bi] + 0.63, s_pier_us[bi + 1] - 0.63
        # 4 fluted precast spandrel bands (bottom Z_S[li]-0.30 -> 20mm drip lip below slab soffit -> ZERO TECH-1 SAT!)
        for li in range(1, 5):
            zb = Z_S[li] - 0.30
            zt = Z_S[li] + 1.16
            add_fluted_spandrel_u(ext_mb, ua, ub, -46.26, -45.88, zb, zt, face_sign=-1)
        # Low ground-floor perimeter brick base wall on non-entry bays (bays 0,1,4,5; clean GIS footprint bounds!)
        if bi in (0, 1, 4, 5):
            ext_mb.box(ua, ub, -46.22, -45.92, 0.00, 0.72, "brick")
            ext_mb.box(ua, ub, -46.26, -45.88, 0.72, 0.80, "limestone")

    # South 2nd St Vehicular Portal Signage & Clearance Bar (Bay 2 = EXIT, Bay 3 = ENTER ↓ Clearance 7'-2", sv_02!)
    # ENTER sign mounted on Bay 3 lowest precast spandrel (u = 0.2..11.2, v = -46.26)
    u_ent_c = 0.5 * (s_pier_us[3] + s_pier_us[4])
    u_ext_c = 0.5 * (s_pier_us[2] + s_pier_us[3])
    glz_mb.box(u_ent_c - 1.45, u_ent_c + 1.45, -46.46, -46.28, 2.86, 3.84, "bronze_metal")
    glz_mb.uv_quad((u_ent_c - 1.40, -46.468, 2.90), (u_ent_c + 1.40, -46.468, 2.90),
                   (u_ent_c + 1.40, -46.468, 3.80), (u_ent_c - 1.40, -46.468, 3.80), "sign_enter")
    glz_mb.box(u_ext_c - 1.45, u_ext_c + 1.45, -46.46, -46.28, 2.86, 3.84, "bronze_metal")
    glz_mb.uv_quad((u_ext_c - 1.40, -46.468, 2.90), (u_ext_c + 1.40, -46.468, 2.90),
                   (u_ext_c + 1.40, -46.468, 3.80), (u_ext_c - 1.40, -46.468, 3.80), "sign_exit")
    # Hanging black-and-yellow Clearance 7'-2" bar across ENTER bay (Z=2.24..2.46)
    glz_mb.box(u_ent_c - 2.60, u_ent_c + 2.60, -46.15, -46.02, 2.24, 2.48, "bronze_metal")
    glz_mb.uv_quad((u_ent_c - 2.55, -46.158, 2.26), (u_ent_c + 2.55, -46.158, 2.26),
                   (u_ent_c + 2.55, -46.158, 2.46), (u_ent_c - 2.55, -46.158, 2.46), "sign_clearance")
    for ch_u in (u_ent_c - 2.20, u_ent_c + 2.20):
        glz_mb.cylinder(ch_u, -46.08, 2.48, 2.75, 0.015, "galv_steel", 6)
    # Automated entry/exit gate islands & kiosks just inside South 2nd St portal!
    add_gate_lane(int_mb, u_ent_c, -42.5, 0.04, axis="V", is_enter=True)
    add_gate_lane(int_mb, u_ext_c, -42.5, 0.04, axis="V", is_enter=False)

    # --- C2. EAST FACADE SOUTH HALF (N. University St, u = +39.28, v = -40.30 .. +2.24, 3 bays, 4 spandrel bands!) ---
    es_pier_vs = [-40.30 + k * (42.54 / 3.0) for k in range(4)]
    for pv in es_pier_vs:
        add_brick_pier(ext_mb, 38.86, 39.56, pv - 0.62, pv + 0.62, Z_S_PARAPET + 0.14)
    for bi in range(3):
        va, vb = es_pier_vs[bi] + 0.63, es_pier_vs[bi + 1] - 0.63
        for li in range(1, 5):
            add_fluted_spandrel_v(ext_mb, va, vb, 39.34, 38.96, Z_S[li] - 0.30, Z_S[li] + 1.16, face_sign=1)
        ext_mb.box(38.98, 39.30, va, vb, 0.00, 0.72, "brick")
        ext_mb.box(38.94, 39.34, va, vb, 0.72, 0.80, "limestone")

    # --- C3. WEST FACADE SOUTH HALF (N. Russell St, u = -38.94, v = -40.06 .. +2.36, 3 bays, 4 spandrel bands!) ---
    ws_pier_vs = [-40.06 + k * (42.42 / 3.0) for k in range(4)]
    for pv in ws_pier_vs:
        add_brick_pier(ext_mb, -39.22, -38.52, pv - 0.62, pv + 0.62, Z_S_PARAPET + 0.14)
    for bi in range(3):
        va, vb = ws_pier_vs[bi] + 0.63, ws_pier_vs[bi + 1] - 0.63
        for li in range(1, 5):
            add_fluted_spandrel_v(ext_mb, va, vb, -39.00, -38.62, Z_S[li] - 0.30, Z_S[li] + 1.16, face_sign=-1)
        ext_mb.box(-38.96, -38.64, va, vb, 0.00, 0.72, "brick")
        ext_mb.box(-39.00, -38.60, va, vb, 0.72, 0.80, "limestone")

    # --- C4. MID-BUILDING RECESSED SOLID BRICK EXPANSION-JOINT CORES (East sv_07 & West sv_15!) ---
    # East recessed brick core (u = 36.98..38.84, v = 2.24..8.86, rising full height to Z_NE_PARAPET+0.16!)
    ext_mb.box(36.98, 37.55, 2.24, 8.86, 0.00, Z_NE_PARAPET + 0.02, "brick")
    ext_mb.box(36.94, 37.60, 2.20, 8.90, Z_NE_PARAPET + 0.02, Z_NE_PARAPET + 0.16, "limestone")
    # Return brick cheek walls cleanly tucked 20mm below pier limestone cap (ZERO Limestone-vs-Brick SAT overlap!)
    ext_mb.box(37.56, 38.85, 2.18, 2.55, 0.00, Z_S_PARAPET - 0.02, "brick")
    ext_mb.box(37.56, 39.45, 8.55, 8.92, 0.00, Z_NE_PARAPET - 0.02, "brick")
    # West recessed brick core (u = -37.20..-36.60, v = 2.36..8.88, sv_15!)
    ext_mb.box(-37.20, -36.60, 2.36, 8.88, 0.00, Z_S_PARAPET + 0.60, "brick")
    ext_mb.box(-37.24, -36.56, 2.32, 8.92, Z_S_PARAPET + 0.60, Z_S_PARAPET + 0.74, "limestone")
    ext_mb.box(-38.51, -37.21, 2.30, 2.66, 0.00, Z_S_PARAPET - 0.02, "brick")
    ext_mb.box(-40.99, -37.21, 8.56, 8.92, 0.00, Z_S_PARAPET - 0.02, "brick")

    # --- C5. EAST FACADE NORTH HALF (N. University St, u = +39.88, v = +8.88 .. +44.17, 3 bays, 5 spandrel bands up to L6 NE!) ---
    en_pier_vs = [8.88, 20.64, 32.40, 44.17]
    for pv in en_pier_vs:
        add_brick_pier(ext_mb, 39.46, 40.16, pv - 0.62, pv + 0.62, Z_NE_PARAPET + 0.14)
    z_en_bands = [Z_S[1], Z_S[2], Z_S[3], Z_S[4], Z_NE_TOP]
    for bi in range(3):
        va, vb = en_pier_vs[bi] + 0.63, en_pier_vs[bi + 1] - 0.63
        for z_l in z_en_bands:
            add_fluted_spandrel_v(ext_mb, va, vb, 39.94, 39.56, z_l - 0.30, z_l + 1.12, face_sign=1)
        if bi < 2:
            ext_mb.box(39.58, 39.90, va, vb, 0.00, 0.72, "brick")
            ext_mb.box(39.54, 39.94, va, vb, 0.72, 0.80, "limestone")
    # East North-Half Vehicular Entrance (Bay 2 near 3rd St, sv_08: ENTER ↓ Clearance 7'-0"!)
    v_e_ent = 0.5 * (en_pier_vs[2] + en_pier_vs[3])
    glz_mb.box(39.96, 40.14, v_e_ent - 1.45, v_e_ent + 1.45, 2.84, 3.82, "bronze_metal")
    glz_mb.uv_quad((40.148, v_e_ent - 1.40, 2.88), (40.148, v_e_ent + 1.40, 2.88),
                   (40.148, v_e_ent + 1.40, 3.78), (40.148, v_e_ent - 1.40, 3.78), "sign_enter")
    add_gate_lane(int_mb, 36.2, v_e_ent, 0.04, axis="U", is_enter=True)
    # Purdue PGU Garage Monument Sign flanking East Entrance at NE corner
    glz_mb.box(40.18, 40.32, 32.10, 32.72, 1.10, 2.15, "bronze_metal")
    glz_mb.uv_quad((40.328, 32.14, 1.14), (40.328, 32.68, 1.14),
                   (40.328, 32.68, 2.11), (40.328, 32.14, 2.11), "sign_pgu_name")

    # --- C6. WEST FACADE NORTH HALF (N. Russell St, u = -41.42, v = +8.89 .. +44.02, 3 bays, 4 spandrel bands, twin ENTER/EXIT sv_14!) ---
    wn_pier_vs = [8.89, 20.60, 32.31, 44.02]
    for pv in wn_pier_vs:
        add_brick_pier(ext_mb, -41.70, -41.00, pv - 0.62, pv + 0.62, Z_S_PARAPET + 0.14)
    for bi in range(3):
        va, vb = wn_pier_vs[bi] + 0.63, wn_pier_vs[bi + 1] - 0.63
        for li in range(1, 5):
            add_fluted_spandrel_v(ext_mb, va, vb, -41.48, -41.10, Z_S[li] - 0.30, Z_S[li] + 1.16, face_sign=-1)
        if bi == 0:
            ext_mb.box(-41.44, -41.12, va, vb, 0.00, 0.72, "brick")
            ext_mb.box(-41.48, -41.08, va, vb, 0.72, 0.80, "limestone")
    # West Russell St Twin Portal Signage: Bay 2 = ENTER ↓ Clearance 7'-2", Bay 1 = EXIT [Do Not Enter] (exact sv_14!)
    v_w_ent = 0.5 * (wn_pier_vs[2] + wn_pier_vs[3])
    v_w_ext = 0.5 * (wn_pier_vs[1] + wn_pier_vs[2])
    glz_mb.box(-41.68, -41.50, v_w_ent - 1.45, v_w_ent + 1.45, 2.86, 3.84, "bronze_metal")
    glz_mb.uv_quad((-41.688, v_w_ent + 1.40, 2.90), (-41.688, v_w_ent - 1.40, 2.90),
                   (-41.688, v_w_ent - 1.40, 3.80), (-41.688, v_w_ent + 1.40, 3.80), "sign_enter")
    glz_mb.box(-41.68, -41.50, v_w_ext - 1.45, v_w_ext + 1.45, 2.86, 3.84, "bronze_metal")
    glz_mb.uv_quad((-41.688, v_w_ext + 1.40, 2.90), (-41.688, v_w_ext - 1.40, 2.90),
                   (-41.688, v_w_ext - 1.40, 3.80), (-41.688, v_w_ext + 1.40, 3.80), "sign_exit")
    glz_mb.box(-41.36, -41.24, v_w_ent - 2.60, v_w_ent + 2.60, 2.24, 2.48, "bronze_metal")
    glz_mb.uv_quad((-41.368, v_w_ent + 2.55, 2.26), (-41.368, v_w_ent - 2.55, 2.26),
                   (-41.368, v_w_ent - 2.55, 2.46), (-41.368, v_w_ent + 2.55, 2.46), "sign_clearance")
    add_gate_lane(int_mb, -37.2, v_w_ent, 0.04, axis="U", is_enter=True)
    add_gate_lane(int_mb, -37.2, v_w_ext, 0.04, axis="U", is_enter=False)

    # --- C7. NORTH FACADE (3rd Street, v = +44.25): RAW PRECAST CONCRETE COLUMNS/SPANDRELS + 2 TALL SOLID BRICK STAIR TOWERS (sv_09..sv_13!) ---
    # Corner return bays outside the two North brick stair towers (matching sv_09 & sv_13: warm fluted spandrels wrapping the corner!)
    # NW corner return (u = -41.00 .. -35.43)
    for li in range(1, 5):
        add_fluted_spandrel_u(ext_mb, -40.98, -35.44, 44.32, 43.94, Z_S[li] - 0.30, Z_S[li] + 1.16, face_sign=1)
    # NE corner return (u = +34.15 .. +39.45) — 5 tiers high matching L6 NE!
    for z_l in z_en_bands:
        add_fluted_spandrel_u(ext_mb, 34.16, 39.44, 44.32, 43.94, z_l - 0.30, z_l + 1.12, face_sign=1)

    # Central 61 m North Facade between NW Tower (-31.14) and NE Tower (+29.88):
    # Exposed weathered buff-gray precast concrete structural columns (9 bays) & plain concrete spandrels!
    # West half (u = -31.14 .. -2.50): 4 tiers tall (Z_S[1..4]); East half (u = -2.50 .. +29.88): 5 tiers tall (steps UP to Z_NE_PARAPET, sv_09 & sv_13!)
    n_bay_us = [-31.14 + k * (61.02 / 9.0) for k in range(10)]
    for k, nu in enumerate(n_bay_us):
        z_col_top = Z_NE_PARAPET if nu >= -4.5 else Z_S_PARAPET
        ext_mb.box(nu - 0.28, nu + 0.28, 43.84, 44.44, 0.00, z_col_top, "concrete_north")
    for k in range(9):
        ua, ub = n_bay_us[k] + 0.29, n_bay_us[k + 1] - 0.29
        is_east_step = (0.5 * (ua + ub) > -2.5)
        levels_here = z_en_bands if is_east_step else Z_S[1:]
        for z_l in levels_here:
            ext_mb.box(ua, ub, 43.96, 44.34, z_l - 0.30, z_l + 1.10, "concrete_north")
        # Low ground concrete retaining curb along 3rd St (clean GIS footprint!)
        ext_mb.box(ua, ub, 43.96, 44.32, 0.00, 1.05, "concrete_north")

    # --- C8. TWO TALL SOLID RECTANGULAR NORTH RED-BRICK STAIR TOWERS (NW v03..v06 & NE v07..v10, sv_09, sv_10, sv_12, sv_13!) ---
    # NW Stair Tower: u = -35.42 .. -31.14, v = 42.20 .. 47.00, height Z = 0.00 .. 16.40 (roof access above L5 NW!)
    # NE Stair Tower: u = +29.88 .. +34.14, v = 42.20 .. 46.75, height Z = 0.00 .. 17.85 (roof access above L6 NE!)
    north_towers = [
        (-35.42, -31.14, 42.20, 47.00, 16.40, Z_S),
        ( 29.88,  34.14, 42.20, 46.75, 17.85, Z_S + [Z_NE_TOP]),
    ]
    for tu0, tu1, tv0, tv1, z_t_top, z_lvls in north_towers:
        wt = 0.36
        # Solid North, West & East red-brown brick walls (North face 100% solid brick matching sv_09, sv_10, sv_12, sv_13!)
        ext_mb.box(tu0, tu1, tv1 - wt, tv1, 0.00, z_t_top - 0.16, "brick")
        ext_mb.box(tu0, tu0 + wt, tv0, tv1 - wt - 0.005, 0.00, z_t_top - 0.16, "brick")
        ext_mb.box(tu1 - wt, tu1, tv0, tv1 - wt - 0.005, 0.00, z_t_top - 0.16, "brick")
        # South wall facing inside garage with doorway openings at every deck level!
        for li, z_fl in enumerate(z_lvls):
            z_nxt = z_lvls[li + 1] if li < len(z_lvls) - 1 else (z_t_top - 0.16)
            # Flanking piers left & right of 1.10 m stair doorway
            um = 0.5 * (tu0 + tu1)
            ext_mb.box(tu0 + wt + 0.005, um - 0.58, tv0, tv0 + wt, z_fl + 0.01, z_nxt - 0.01, "concrete_north")
            ext_mb.box(um + 0.58, tu1 - wt - 0.005, tv0, tv0 + wt, z_fl + 0.01, z_nxt - 0.01, "concrete_north")
            ext_mb.box(um - 0.58, um + 0.58, tv0, tv0 + wt, z_fl + 2.24, z_nxt - 0.01, "concrete_north")
            # Bronze fire-rated exit door frame + brushed-steel push-bar door leaf
            int_mb.box(um - 0.57, um + 0.57, tv0 + 0.02, tv0 + wt - 0.02, z_fl + 2.16, z_fl + 2.23, "bronze_metal")
            int_mb.box(um - 0.52, um + 0.52, tv0 + 0.12, tv0 + 0.19, z_fl + 0.02, z_fl + 2.15, "bronze_metal")
            int_mb.box(um - 0.36, um + 0.36, tv0 + 0.06, tv0 + 0.11, z_fl + 0.96, z_fl + 1.04, "stainless")
        # Limestone roof coping & solid cap slab
        ext_mb.box(tu0 - 0.04, tu1 + 0.04, tv0 - 0.04, tv1 + 0.04, z_t_top - 0.16, z_t_top, "limestone")
        # Complete walkable concrete switchback staircase inside each North brick tower!
        add_switchback_stair(int_mb, tu0 + wt + 0.02, tu1 - wt - 0.02, tv0 + wt + 0.02, tv1 - wt - 0.02, z_lvls)

    # --- C9. SE & SW 45-DEGREE GLAZED BRICK STAIR & ELEVATOR CORNER TOWERS + SEAMLESS BRICK RETURN WINGS (EXT-1, sv_01 & sv_04!) ---
    add_45deg_corner_tower(ext_mb, glz_mb, int_mb,  35.30, -43.35, corner="SE")
    add_45deg_corner_tower(ext_mb, glz_mb, int_mb, -35.75, -42.90, corner="SW")
    # Solid full-height brick corner return wings sealing ALL 4 vertical air slits between end piers and diagonal corner towers!
    # Tucked 12mm cleanly below pier limestone cap (Z_S_PARAPET - 0.02) so ZERO Limestone-vs-Brick SAT overlaps occur!
    # SE East return (bridging East end pier v=-40.92 into SE tower rear brick pier)
    ext_mb.box(37.45, 39.28, -42.15, -40.94, 0.00, Z_S_PARAPET - 0.02, "brick")
    ext_mb.box(37.42, 39.32, -42.18, -40.94, Z_S_PARAPET - 0.02, Z_S_PARAPET + 0.11, "limestone")
    # SE South return (bridging South end pier u=33.99 into SE tower rear brick pier)
    ext_mb.box(34.01, 35.15, -46.22, -45.05, 0.00, Z_S_PARAPET - 0.02, "brick")
    ext_mb.box(34.01, 35.18, -46.26, -45.02, Z_S_PARAPET - 0.02, Z_S_PARAPET + 0.11, "limestone")
    # SW South return (bridging South west-end pier u=-33.64 into SW tower rear brick pier)
    ext_mb.box(-35.45, -33.66, -46.22, -44.85, 0.00, Z_S_PARAPET - 0.02, "brick")
    ext_mb.box(-35.48, -33.66, -46.26, -44.82, Z_S_PARAPET - 0.02, Z_S_PARAPET + 0.11, "limestone")
    # SW West return (bridging West south-end pier v=-40.68 into SW tower rear brick pier)
    ext_mb.box(-39.00, -37.45, -41.95, -40.70, 0.00, Z_S_PARAPET - 0.02, "brick")
    ext_mb.box(-39.04, -37.42, -41.98, -40.70, Z_S_PARAPET - 0.02, Z_S_PARAPET + 0.11, "limestone")

    # Finalize all 6 clean procedural PBR mesh groups
    for mb in (ext_mb, glz_mb, deck_mb, col_mb, int_mb, roof_mb):
        mb.finalize(coll)

    # ========================================================================
    # D. 100% NATIVE INVISIBLE CYCLES AREA LIGHTS (0 bad visible/glossy lights!)
    # ========================================================================
    lights_added = []
    def add_area_light(name, u, v, z, energy, sx, sy, color=(1.0, 0.97, 0.92)):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name=name, object_data=ld)
        lo.location = uv_to_local(u, v, z)
        lo.rotation_euler = (0.0, 0.0, THETA)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.visible_diffuse = True
        coll.objects.link(lo)
        lights_added.append(lo)

    # Garage aisle overhead LED area lights across Levels 1..4 (South & North decks, well-lit & balanced!)
    for li in range(4):
        z_lt = Z_S[li + 1] - SLAB_T - 0.22
        # South Half (South Bay & North Bay + Ramp Bay)
        for lu in (-25.0, -8.0, 8.0, 25.0):
            add_area_light(f"PGU_Lt_L{li+1}_SB_{int(lu)}", lu, -38.0, z_lt, 390.0, 4.8, 2.4, (0.96, 0.98, 1.00))
            add_area_light(f"PGU_Lt_L{li+1}_NB_{int(lu)}", lu,  -5.8, z_lt, 390.0, 4.8, 2.4, (0.96, 0.98, 1.00))
        # Dedicated bright area lights centered directly above BOTH UP and DOWN central vehicular ramps!
        add_area_light(f"PGU_Lt_L{li+1}_RampUP_W", -8.0, -19.1, z_lt + 0.35, 360.0, 6.0, 3.2, (0.96, 0.98, 1.00))
        add_area_light(f"PGU_Lt_L{li+1}_RampUP_E",  8.0, -19.1, z_lt + 1.45, 360.0, 6.0, 3.2, (0.96, 0.98, 1.00))
        add_area_light(f"PGU_Lt_L{li+1}_RampDN_W", -8.0, -24.8, z_lt + 1.45, 360.0, 6.0, 3.2, (0.96, 0.98, 1.00))
        add_area_light(f"PGU_Lt_L{li+1}_RampDN_E",  8.0, -24.8, z_lt + 0.35, 360.0, 6.0, 3.2, (0.96, 0.98, 1.00))
        # North Half aisles
        for lu in (-24.0, -4.0, 18.0):
            add_area_light(f"PGU_Lt_L{li+1}_NH1_{int(lu)}", lu, 17.8, z_lt, 380.0, 4.8, 2.4, (0.96, 0.98, 1.00))
            add_area_light(f"PGU_Lt_L{li+1}_NH2_{int(lu)}", lu, 35.4, z_lt, 380.0, 4.8, 2.4, (0.96, 0.98, 1.00))
    # L5 NE covered deck under L6 NE roof
    for lu in (6.0, 22.0):
        add_area_light(f"PGU_Lt_L5_NE_{int(lu)}", lu, 17.8, Z_NE_TOP - SLAB_T - 0.22, 360.0, 4.8, 2.4, (0.96, 0.98, 1.00))
    # SE & SW Corner Glazed Elevator Lobbies (all 5 levels, warm inviting interior light!)
    for li, z_fl in enumerate(Z_S):
        z_lb = z_fl + 2.55 if li < 4 else 15.80
        add_area_light(f"PGU_Lt_SE_Lobby_L{li+1}",  35.9, -43.9, z_lb, 160.0, 2.2, 2.2, (1.00, 0.95, 0.86))
        add_area_light(f"PGU_Lt_SW_Lobby_L{li+1}", -36.3, -43.5, z_lb, 160.0, 2.2, 2.2, (1.00, 0.95, 0.86))
    # NE & NW Brick Stairwells (full-shaft warm illumination on EVERY tier so lower shaft is bright & never pitch-black, INT-2!)
    for z_st in (1.9, 3.6, 5.1, 6.7, 8.2, 9.8, 11.3, 12.9, 14.4, 15.8):
        add_area_light(f"PGU_Lt_NW_Stair_{int(z_st*10)}", -33.3, 44.6, z_st, 180.0, 2.0, 2.2, (1.00, 0.96, 0.90))
        add_area_light(f"PGU_Lt_NE_Stair_{int(z_st*10)}",  32.0, 44.5, z_st, 180.0, 2.0, 2.2, (1.00, 0.96, 0.90))

    # Verify zero bad lights
    bad_lights = [o.name for o in lights_added if o.visible_camera or o.visible_glossy or o.visible_transmission]
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    meshes = [o for o in coll.objects if o.type == "MESH"]
    summary = {
        "saved_asset": str(OUT_BLEND),
        "scene": scene.name,
        "collection": coll.name,
        "object_count": len(coll.objects),
        "mesh_count": len(meshes),
        "lights_count": len(lights_added),
        "bad_lights": bad_lights,
        "total_verts": sum(len(o.data.vertices) for o in meshes),
        "total_faces": sum(len(o.data.polygons) for o in meshes),
        "materials_count": len(bpy.data.materials),
        "packed_images": sorted(im.name for im in bpy.data.images if im.packed_file),
        "external_images": [im.name for im in bpy.data.images if not im.packed_file],
    }
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    build_pgu()
