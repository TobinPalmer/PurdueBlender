"""Second-Pass Full Exterior + Walkable Multi-Floor Interior Builder
for Phi Delta Theta (Indiana Theta Chapter House, 503 Mitch Daniels Blvd / 503 W. State St.).

Building ID : massing_phi_delta_theta_258cddd
GIS FID     : 796 (SOFDH, OWNER=GREEK)
Scene       : Building_massing_phi_delta_theta_258cddd
Collection  : Asset_massing_phi_delta_theta_258cddd
Placement   : Identity campus world space (X=[67.58, 110.58], Y=[-417.52, -392.97], Z_min=0.000)

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python modular/buildings/build_massing_phi_delta_theta_258cddd_second_pass.py < /dev/null
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import struct
import zlib
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
BUILDING_ID = "massing_phi_delta_theta_258cddd"
ASSET_PATH = ROOT / "modular" / "buildings" / f"{BUILDING_ID}.blend"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_EMPTY_NAME = f"AssetRoot_{BUILDING_ID}"

# Principal campus world coordinate frame (GIS FID 796 walls aligned +0.80 deg CCW)
OX = 90.20
OY = -403.00
ANG_RAD = math.radians(0.80)
CA = math.cos(ANG_RAD)
SA = math.sin(ANG_RAD)

# Footprint envelopes in local (u=East, v=North, z=Up) meters
U_MAIN_W = 0.02
U_MAIN_E = 20.32
V_MAIN_S = -5.28
V_MAIN_N = 7.54

U_PORT_W = 5.21
U_PORT_E = 15.39
V_PORT_N = 9.82
U_PORT_C = 0.5 * (U_PORT_W + U_PORT_E)  # 10.30

U_STAIR_W = 5.26
U_STAIR_E = 15.58
V_STAIR_S = -7.28

U_REAR_W = 7.69
U_REAR_E = 13.14
V_REAR_S = -11.35

U_PORCH_W = 8.41
U_PORCH_E = 12.43
V_PORCH_S = -14.65

U_WEST_W = -22.57
U_WEST_E = 0.72
V_WEST_S = -9.34
V_WEST_N = 2.68

U_TOW_W = -19.84
U_TOW_E = -14.63
V_TOW_N = 4.88
U_TOW_C = 0.5 * (U_TOW_W + U_TOW_E)  # -17.235

# Floor / ceiling / roof elevations (Z_min = 0.000 m exact)
T_EXT = 0.36
T_INT = 0.14

ZM_F1 = 0.55
ZM_C1 = 3.80
ZM_F2 = 3.95
ZM_C2 = 7.10
ZM_F3 = 7.25
ZM_C3 = 10.40
ZM_EAVE = 10.55
ZM_RIDGE = 13.85

ZW_F1 = 0.22
ZW_C1 = 3.45
ZW_F2 = 3.60
ZW_C2 = 6.85
ZW_F3 = 7.00
ZW_C3 = 10.00
ZW_EAVE = 10.15
ZW_RIDGE = 13.15


def to_world(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * CA - v * SA, OY + u * SA + v * CA, z))


def to_world_dir(du: float, dv: float, dz: float = 0.0) -> Vector:
    return Vector((du * CA - dv * SA, du * SA + dv * CA, dz))


# ---------------------------------------------------------------------------
# Pure-Python PNG encoder for self-contained packed graphic textures (0 external deps)
# ---------------------------------------------------------------------------
def _write_png_bytes(w: int, h: int, rgb_bytes: bytes) -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")


# Simple 5x7 pixel bitmap font for crisp packed heritage plaques/banners
_FONT5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    "#": ["01010", "11111", "01010", "01010", "11111", "01010", "00000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def _make_packed_banner_image(name: str, w: int, h: int, bg_rgb, border_rgb, lines, accent_style="crest"):
    buf = bytearray(w * h * 3)
    for i in range(0, len(buf), 3):
        buf[i:i + 3] = bytes(bg_rgb)

    def fill_rect(x0, y0, x1, y1, rgb):
        x0, x1 = max(0, int(x0)), min(w, int(x1))
        y0, y1 = max(0, int(y0)), min(h, int(y1))
        b = bytes(rgb)
        for yy in range(y0, y1):
            row = yy * w * 3
            for xx in range(x0, x1):
                buf[row + xx * 3:row + xx * 3 + 3] = b

    # Double classic border
    fill_rect(0, 0, w, 12, border_rgb)
    fill_rect(0, h - 12, w, h, border_rgb)
    fill_rect(0, 0, 12, h, border_rgb)
    fill_rect(w - 12, 0, w, h, border_rgb)
    fill_rect(22, 22, w - 22, 26, border_rgb)
    fill_rect(22, h - 26, w - 22, h - 22, border_rgb)
    fill_rect(22, 22, 26, h - 22, border_rgb)
    fill_rect(w - 26, 22, w - 22, h - 22, border_rgb)

    if accent_style == "crest":
        # Center heraldic shield motif at top
        cx, cy = w // 2, int(h * 0.24)
        fill_rect(cx - 46, cy - 42, cx + 46, cy + 24, border_rgb)
        fill_rect(cx - 38, cy - 34, cx + 38, cy + 16, (25, 78, 158))
        fill_rect(cx - 38, cy - 12, cx + 38, cy - 4, (238, 240, 244))
        fill_rect(cx - 4, cy - 34, cx + 4, cy + 16, (238, 240, 244))
    elif accent_style == "composite":
        # Classic fraternity composite photo grid
        cols, rows = 8, 4
        gx0, gy0, gx1, gy1 = 44, 96, w - 44, h - 42
        cw = (gx1 - gx0) // cols
        ch = (gy1 - gy0) // rows
        for r in range(rows):
            for c in range(cols):
                px = gx0 + c * cw + 6
                py = gy0 + r * ch + 6
                pw, ph = cw - 12, ch - 14
                fill_rect(px, py, px + pw, py + ph, (226, 220, 206))
                fill_rect(px + 3, py + 3, px + pw - 3, py + ph - 3, (56, 62, 74))
                # Subtle portrait silhouette
                hx, hy = px + pw // 2, py + int(ph * 0.36)
                fill_rect(hx - 6, hy - 7, hx + 6, hy + 5, (192, 165, 144))
                fill_rect(hx - 11, hy + 6, hx + 11, py + ph - 4, (28, 36, 52))
    elif accent_style == "armstrong":
        # Gold emblem badge
        cx, cy = w // 2, int(h * 0.23)
        fill_rect(cx - 44, cy - 36, cx + 44, cy + 36, (195, 160, 72))
        fill_rect(cx - 34, cy - 26, cx + 34, cy + 26, (22, 48, 92))
        fill_rect(cx - 18, cy - 10, cx + 18, cy + 10, (230, 206, 130))

    # Draw text lines
    for text, y_frac, scale, rgb in lines:
        text = text.upper()
        tw = len(text) * 6 * scale - scale
        sx = (w - tw) // 2
        sy = int(h * y_frac)
        for idx, ch in enumerate(text):
            glyph = _FONT5X7.get(ch, _FONT5X7[" "])
            gx = sx + idx * 6 * scale
            for r_i, row_str in enumerate(glyph):
                for c_i, bit in enumerate(row_str):
                    if bit == "1":
                        fill_rect(gx + c_i * scale, sy + r_i * scale,
                                  gx + (c_i + 1) * scale, sy + (r_i + 1) * scale, rgb)

    png_bytes = _write_png_bytes(w, h, bytes(buf))
    tmp_path = ROOT / "audit" / BUILDING_ID / "second_pass" / f"_tmp_{name}.png"
    tmp_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path.write_bytes(png_bytes)
    img = bpy.data.images.load(str(tmp_path), check_existing=False)
    img.name = name
    img.pack()
    try:
        tmp_path.unlink()
    except OSError:
        pass
    return img


# ---------------------------------------------------------------------------
# Procedural PBR Material Library (calibrated for neutral Cycles physical sky)
# ---------------------------------------------------------------------------
def build_materials() -> dict[str, bpy.types.Material]:
    mats: dict[str, bpy.types.Material] = {}

    def new_mat(name: str):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[name] = m
        return m, nt, bsdf

    # Helper for triplanar (H, V) coordinates on vertical walls & sloped roofs (zero vertical striping!)
    def make_triplanar_hv(nt, tc, z_scale: float = 1.0):
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep_p.inputs["Vector"])
        sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep_n.inputs["Vector"])
        abs_nx = nt.nodes.new("ShaderNodeMath")
        abs_nx.operation = "ABSOLUTE"
        nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
        abs_ny = nt.nodes.new("ShaderNodeMath")
        abs_ny.operation = "ABSOLUTE"
        nt.links.new(sep_n.outputs["Y"], abs_ny.inputs[0])
        abs_nz = nt.nodes.new("ShaderNodeMath")
        abs_nz.operation = "ABSOLUTE"
        nt.links.new(sep_n.outputs["Z"], abs_nz.inputs[0])
        # Pick Y as horizontal axis on E/W faces (|Nx| > |Ny|), else X on N/S faces
        gt_xy = nt.nodes.new("ShaderNodeMath")
        gt_xy.operation = "GREATER_THAN"
        nt.links.new(abs_nx.outputs["Value"], gt_xy.inputs[0])
        nt.links.new(abs_ny.outputs["Value"], gt_xy.inputs[1])
        mix_h = nt.nodes.new("ShaderNodeMix")
        mix_h.data_type = "FLOAT"
        nt.links.new(gt_xy.outputs["Value"], mix_h.inputs[0])
        nt.links.new(sep_p.outputs["X"], mix_h.inputs[2])
        nt.links.new(sep_p.outputs["Y"], mix_h.inputs[3])
        # Scale Z for sloped roof courses; on flat horizontal faces (|Nz|>0.96) fall back to Y
        z_scaled = nt.nodes.new("ShaderNodeMath")
        z_scaled.operation = "MULTIPLY"
        nt.links.new(sep_p.outputs["Z"], z_scaled.inputs[0])
        z_scaled.inputs[1].default_value = z_scale
        gt_z = nt.nodes.new("ShaderNodeMath")
        gt_z.operation = "GREATER_THAN"
        nt.links.new(abs_nz.outputs["Value"], gt_z.inputs[0])
        gt_z.inputs[1].default_value = 0.96
        mix_v = nt.nodes.new("ShaderNodeMix")
        mix_v.data_type = "FLOAT"
        nt.links.new(gt_z.outputs["Value"], mix_v.inputs[0])
        nt.links.new(z_scaled.outputs["Value"], mix_v.inputs[2])
        nt.links.new(sep_p.outputs["Y"], mix_v.inputs[3])
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(mix_h.outputs[0], comb.inputs["X"])
        nt.links.new(mix_v.outputs[0], comb.inputs["Y"])
        return comb.outputs["Vector"]

    # 1. Purdue Dark Reddish-Brown Chapter Brick (true horizontal running-bond triplanar!)
    m, nt, bsdf = new_mat("PDT_Brick_Red")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick_vec = make_triplanar_hv(nt, tc, z_scale=1.0)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.offset_frequency = 2
    brick.inputs["Color1"].default_value = (0.132, 0.032, 0.019, 1.0)
    brick.inputs["Color2"].default_value = (0.064, 0.017, 0.011, 1.0)
    brick.inputs["Mortar"].default_value = (0.25, 0.23, 0.20, 1.0)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.009
    brick.inputs["Mortar Smooth"].default_value = 0.16
    brick.inputs["Bias"].default_value = -0.05
    brick.inputs["Brick Width"].default_value = 0.22
    brick.inputs["Row Height"].default_value = 0.072
    nt.links.new(brick_vec, brick.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.24
    nt.links.new(brick.outputs["Color"], mix.inputs[6])
    nt.links.new(noise.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.24
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.30
    bump.inputs["Distance"].default_value = 0.010
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. White Painted Horizontal Clapboard Siding (3rd floor & end gables)
    m, nt, bsdf = new_mat("PDT_Siding_White")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.wave_profile = "SAW"
    wave.inputs["Scale"].default_value = 1.85
    wave.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.58, 0.58, 0.57, 1.0)
    ramp.color_ramp.elements[1].position = 0.22
    ramp.color_ramp.elements[1].color = (0.76, 0.76, 0.75, 1.0)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Crisp Classical White Painted Wood Trim (columns, entablature, balustrades, sash)
    m, nt, bsdf = new_mat("PDT_Trim_White")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.78, 0.76, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.42

    # 4. Warm Indiana Limestone (foundation plinth, window sills/lintels, steps)
    m, nt, bsdf = new_mat("PDT_Limestone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 6.5
    n.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.44, 0.41, 0.36, 1.0)
    cr.color_ramp.elements[1].color = (0.58, 0.55, 0.49, 1.0)
    nt.links.new(n.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 5. Architectural Charcoal Slate Roof (deep matte low-IOR charcoal slate — zero oblique grazing washout!)
    m, nt, bsdf = new_mat("PDT_Roof_Slate")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    slate_vec = make_triplanar_hv(nt, tc, z_scale=1.65)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Color1"].default_value = (0.024, 0.028, 0.036, 1.0)
    br.inputs["Color2"].default_value = (0.011, 0.014, 0.020, 1.0)
    br.inputs["Mortar"].default_value = (0.004, 0.005, 0.008, 1.0)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Mortar Smooth"].default_value = 0.22
    br.inputs["Brick Width"].default_value = 0.30
    br.inputs["Row Height"].default_value = 0.24
    nt.links.new(slate_vec, br.inputs["Vector"])
    sn = nt.nodes.new("ShaderNodeTexNoise")
    sn.inputs["Scale"].default_value = 3.2
    sn.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], sn.inputs["Vector"])
    smix = nt.nodes.new("ShaderNodeMix")
    smix.data_type = "RGBA"
    smix.blend_type = "MULTIPLY"
    smix.inputs["Factor"].default_value = 0.28
    nt.links.new(br.outputs["Color"], smix.inputs[6])
    nt.links.new(sn.outputs["Color"], smix.inputs[7])
    nt.links.new(smix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.96
    bsdf.inputs["IOR"].default_value = 1.12
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.02
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.022
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 6. Flat Dark EPDM Roof (NW stair tower)
    m, nt, bsdf = new_mat("PDT_Roof_Flat")
    bsdf.inputs["Base Color"].default_value = (0.055, 0.058, 0.062, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85

    # 7. Dark Navy-Black Louvered Shutters & Entablature Lettering
    m, nt, bsdf = new_mat("PDT_Shutter_Dark")
    bsdf.inputs["Base Color"].default_value = (0.018, 0.022, 0.032, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.45

    # 8. Phi Delta Theta Deep Azure/Royal Blue Entry Door
    m, nt, bsdf = new_mat("PDT_Door_Blue")
    bsdf.inputs["Base Color"].default_value = (0.025, 0.095, 0.285, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.34

    # 9. Transparent Architectural Glass (clear into real interior!)
    m, nt, bsdf = new_mat("PDT_Glass_Clear")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.92, 0.95, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.48
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.88
    bsdf.inputs["Alpha"].default_value = 0.28

    # 10. Interior Materials (1910 Scroll Authentic Palette)
    def make_wood(name: str, c1, c2, rough=0.36, scale=3.2):
        m, nt, bsdf = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale * 0.22, scale)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 3.2
        noise.inputs["Detail"].default_value = 7.0
        noise.inputs["Distortion"].default_value = 0.85
        nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25
        cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.75
        cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(noise.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.11
        bump.inputs["Distance"].default_value = 0.005
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Dark Mission Oak Woodwork & Furniture
    make_wood("PDT_Oak_Dark", (0.062, 0.032, 0.015), (0.145, 0.080, 0.038), rough=0.36, scale=3.2)
    # Warm Hardwood Floor Planks (real staggered oak boards with plank seams + grain!)
    m, nt, bsdf = new_mat("PDT_Floor_Hardwood")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    pl = nt.nodes.new("ShaderNodeTexBrick")
    pl.offset = 0.42
    pl.inputs["Color1"].default_value = (0.115, 0.062, 0.028, 1.0)
    pl.inputs["Color2"].default_value = (0.185, 0.105, 0.050, 1.0)
    pl.inputs["Mortar"].default_value = (0.042, 0.022, 0.010, 1.0)
    pl.inputs["Scale"].default_value = 1.0
    pl.inputs["Mortar Size"].default_value = 0.004
    pl.inputs["Mortar Smooth"].default_value = 0.25
    pl.inputs["Brick Width"].default_value = 1.45
    pl.inputs["Row Height"].default_value = 0.115
    nt.links.new(tc.outputs["Object"], pl.inputs["Vector"])
    mp_f = nt.nodes.new("ShaderNodeMapping")
    mp_f.inputs["Scale"].default_value = (1.6, 12.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp_f.inputs["Vector"])
    gn = nt.nodes.new("ShaderNodeTexNoise")
    gn.inputs["Scale"].default_value = 2.8
    gn.inputs["Detail"].default_value = 6.0
    gn.inputs["Distortion"].default_value = 0.65
    nt.links.new(mp_f.outputs["Vector"], gn.inputs["Vector"])
    fmix = nt.nodes.new("ShaderNodeMix")
    fmix.data_type = "RGBA"
    fmix.blend_type = "MULTIPLY"
    fmix.inputs["Factor"].default_value = 0.24
    nt.links.new(pl.outputs["Color"], fmix.inputs[6])
    nt.links.new(gn.outputs["Color"], fmix.inputs[7])
    nt.links.new(fmix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34
    fbump = nt.nodes.new("ShaderNodeBump")
    fbump.inputs["Strength"].default_value = 0.10
    fbump.inputs["Distance"].default_value = 0.004
    nt.links.new(pl.outputs["Fac"], fbump.inputs["Height"])
    nt.links.new(fbump.outputs["Normal"], bsdf.inputs["Normal"])
    # Medium Honey Oak (Student Beds & Desks)
    make_wood("PDT_Oak_Medium", (0.20, 0.118, 0.056), (0.34, 0.215, 0.108), rough=0.38, scale=3.2)

    # Tinted Rough Plaster (F1 main rooms per 1910 Scroll)
    m, nt, bsdf = new_mat("PDT_Plaster_Warm")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 18.0
    n.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    bsdf.inputs["Base Color"].default_value = (0.64, 0.58, 0.48, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.82
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Rich Dark Red Upper Dining Room Wall (1910 Scroll exact spec!)
    m, nt, bsdf = new_mat("PDT_Dining_Crimson")
    bsdf.inputs["Base Color"].default_value = (0.22, 0.035, 0.032, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.72

    # Upper Floor Cream Plaster & White Enamel Woodwork (1910 Scroll exact spec!)
    m, nt, bsdf = new_mat("PDT_Plaster_Cream")
    bsdf.inputs["Base Color"].default_value = (0.74, 0.72, 0.67, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.78

    m, nt, bsdf = new_mat("PDT_Enamel_White")
    bsdf.inputs["Base Color"].default_value = (0.82, 0.82, 0.80, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.28

    m, nt, bsdf = new_mat("PDT_Ceiling_White")
    bsdf.inputs["Base Color"].default_value = (0.80, 0.79, 0.76, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85

    # Veined White Carrara Bathroom Marble (isotropic 3D organic veining — zero vertical stretching!)
    m, nt, bsdf = new_mat("PDT_Marble_White")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp_m = nt.nodes.new("ShaderNodeMapping")
    mp_m.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    mp_m.inputs["Rotation"].default_value = (0.45, 0.35, 0.60)
    nt.links.new(tc.outputs["Object"], mp_m.inputs["Vector"])
    mn1 = nt.nodes.new("ShaderNodeTexNoise")
    mn1.inputs["Scale"].default_value = 2.4
    mn1.inputs["Detail"].default_value = 8.0
    mn1.inputs["Distortion"].default_value = 2.6
    nt.links.new(mp_m.outputs["Vector"], mn1.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22
    cr.color_ramp.elements[0].color = (0.64, 0.66, 0.70, 1.0)
    e_m = cr.color_ramp.elements.new(0.42)
    e_m.color = (0.83, 0.84, 0.85, 1.0)
    cr.color_ramp.elements[2].position = 0.72
    cr.color_ramp.elements[2].color = (0.91, 0.91, 0.89, 1.0)
    nt.links.new(mn1.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.18

    # Bathroom Ceramic Floor Tile
    m, nt, bsdf = new_mat("PDT_Tile_Bath")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = 24.0
    ch.inputs["Color1"].default_value = (0.76, 0.78, 0.80, 1.0)
    ch.inputs["Color2"].default_value = (0.64, 0.68, 0.72, 1.0)
    nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.28

    # Commercial Kitchen Quarry Tile & Stainless Steel
    m, nt, bsdf = new_mat("PDT_Tile_Kitchen")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = 18.0
    ch.inputs["Color1"].default_value = (0.28, 0.12, 0.08, 1.0)
    ch.inputs["Color2"].default_value = (0.24, 0.10, 0.07, 1.0)
    nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42

    m, nt, bsdf = new_mat("PDT_Stainless")
    bsdf.inputs["Base Color"].default_value = (0.68, 0.70, 0.72, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Roughness"].default_value = 0.24

    m, nt, bsdf = new_mat("PDT_Brass")
    bsdf.inputs["Base Color"].default_value = (0.72, 0.54, 0.22, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.88
    bsdf.inputs["Roughness"].default_value = 0.26

    m, nt, bsdf = new_mat("PDT_Metal_Dark")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.045, 0.052, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.65
    bsdf.inputs["Roughness"].default_value = 0.36

    # Mission Leather, Fabrics, Rugs, Billiards Felt, Bedding, Books
    m, nt, bsdf = new_mat("PDT_Leather_Brown")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeTexNoise")
    ln.inputs["Scale"].default_value = 38.0
    ln.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ln.inputs["Vector"])
    lcr = nt.nodes.new("ShaderNodeValToRGB")
    lcr.color_ramp.elements[0].color = (0.115, 0.048, 0.022, 1.0)
    lcr.color_ramp.elements[1].color = (0.168, 0.074, 0.036, 1.0)
    nt.links.new(ln.outputs["Fac"], lcr.inputs["Fac"])
    nt.links.new(lcr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.40
    lb = nt.nodes.new("ShaderNodeBump")
    lb.inputs["Strength"].default_value = 0.09
    lb.inputs["Distance"].default_value = 0.003
    nt.links.new(ln.outputs["Fac"], lb.inputs["Height"])
    nt.links.new(lb.outputs["Normal"], bsdf.inputs["Normal"])

    m, nt, bsdf = new_mat("PDT_Fabric_Azure")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.165, 0.38, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.78

    m, nt, bsdf = new_mat("PDT_Fabric_Gold")
    bsdf.inputs["Base Color"].default_value = (0.54, 0.41, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.76

    m, nt, bsdf = new_mat("PDT_Bedding_White")
    bsdf.inputs["Base Color"].default_value = (0.82, 0.81, 0.78, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85

    m, nt, bsdf = new_mat("PDT_Felt_Green")
    bsdf.inputs["Base Color"].default_value = (0.032, 0.24, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.88

    # Emerald Green Glass Banker's Lamp Shade (deep classic Tiffany emerald green glass!)
    m, nt, bsdf = new_mat("PDT_Banker_Green")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.16, 0.042, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Emission Color"].default_value = (0.035, 0.30, 0.075, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.55

    # Rich Woven Deep Burgundy-Crimson Oriental / Mission Wool Rug (crisp geometric pattern & woven wool relief!)
    m, nt, bsdf = new_mat("PDT_Rug_Heritage")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Diamond / lattice woven pattern using rotated checker + fine wool weave
    mp_r = nt.nodes.new("ShaderNodeMapping")
    mp_r.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    nt.links.new(tc.outputs["Object"], mp_r.inputs["Vector"])
    pat = nt.nodes.new("ShaderNodeTexBrick")
    pat.offset = 0.5
    pat.inputs["Scale"].default_value = 3.6
    pat.inputs["Brick Width"].default_value = 0.45
    pat.inputs["Row Height"].default_value = 0.45
    pat.inputs["Mortar Size"].default_value = 0.045
    pat.inputs["Mortar Smooth"].default_value = 0.20
    pat.inputs["Color1"].default_value = (0.145, 0.018, 0.022, 1.0)
    pat.inputs["Color2"].default_value = (0.095, 0.012, 0.016, 1.0)
    pat.inputs["Mortar"].default_value = (0.24, 0.165, 0.055, 1.0)
    nt.links.new(mp_r.outputs["Vector"], pat.inputs["Vector"])
    weave = nt.nodes.new("ShaderNodeTexNoise")
    weave.inputs["Scale"].default_value = 65.0
    weave.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], weave.inputs["Vector"])
    rmix = nt.nodes.new("ShaderNodeMix")
    rmix.data_type = "RGBA"
    rmix.blend_type = "MULTIPLY"
    rmix.inputs["Factor"].default_value = 0.25
    nt.links.new(pat.outputs["Color"], rmix.inputs[6])
    nt.links.new(weave.outputs["Color"], rmix.inputs[7])
    nt.links.new(rmix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.04
    rb = nt.nodes.new("ShaderNodeBump")
    rb.inputs["Strength"].default_value = 0.22
    rb.inputs["Distance"].default_value = 0.005
    nt.links.new(weave.outputs["Fac"], rb.inputs["Height"])
    nt.links.new(rb.outputs["Normal"], bsdf.inputs["Normal"])

    # Classic Woven Navy-Gold Rug Border
    m, nt, bsdf = new_mat("PDT_Rug_Border")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bw = nt.nodes.new("ShaderNodeTexNoise")
    bw.inputs["Scale"].default_value = 60.0
    bw.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], bw.inputs["Vector"])
    bcr = nt.nodes.new("ShaderNodeValToRGB")
    bcr.color_ramp.elements[0].color = (0.024, 0.042, 0.095, 1.0)
    bcr.color_ramp.elements[1].color = (0.045, 0.070, 0.145, 1.0)
    nt.links.new(bw.outputs["Fac"], bcr.inputs["Fac"])
    nt.links.new(bcr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.04
    bb = nt.nodes.new("ShaderNodeBump")
    bb.inputs["Strength"].default_value = 0.18
    bb.inputs["Distance"].default_value = 0.004
    nt.links.new(bw.outputs["Fac"], bb.inputs["Height"])
    nt.links.new(bb.outputs["Normal"], bsdf.inputs["Normal"])

    # Commercial Range Red Control Knob & Matte Black Rubber Cove Base
    m, nt, bsdf = new_mat("PDT_Knob_Red")
    bsdf.inputs["Base Color"].default_value = (0.58, 0.035, 0.025, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25

    m, nt, bsdf = new_mat("PDT_Cove_Dark")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.048, 0.052, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.65

    # Mirror
    m, nt, bsdf = new_mat("PDT_Mirror")
    bsdf.inputs["Base Color"].default_value = (0.90, 0.92, 0.94, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.98
    bsdf.inputs["Roughness"].default_value = 0.03

    # Fireplace Brick & Glowing Embers
    m, nt, bsdf = new_mat("PDT_Fire_Glow")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.42, 0.08, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.36, 0.06, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.5

    # Warm Architectural Luminaire Diffuser
    m, nt, bsdf = new_mat("PDT_Light_Warm")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.93, 0.78, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.88, 0.68, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 8.0

    m, nt, bsdf = new_mat("PDT_Light_Cool")
    bsdf.inputs["Base Color"].default_value = (0.96, 0.98, 1.0, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.95, 0.97, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.5

    # Multi-color book spine materials
    for idx, rgb in enumerate([
        (0.28, 0.05, 0.05), (0.05, 0.14, 0.28), (0.08, 0.22, 0.10),
        (0.42, 0.30, 0.10), (0.20, 0.12, 0.08)
    ]):
        m, nt, bsdf = new_mat(f"PDT_Book_{idx}")
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.65

    # Packed Graphic Materials (self-contained inside .blend!)
    def make_image_mat(mat_name: str, img):
        m, nt, bsdf = new_mat(mat_name)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.35

    img_banner = _make_packed_banner_image(
        "PDT_Banner_Crest_Img", 512, 384,
        bg_rgb=(18, 52, 118), border_rgb=(228, 232, 238),
        lines=[
            ("PHI DELTA THETA", 0.44, 4, (242, 245, 250)),
            ("INDIANA THETA", 0.60, 3, (218, 192, 118)),
            ("PURDUE EST. 1893", 0.74, 3, (230, 235, 242)),
        ],
        accent_style="crest",
    )
    make_image_mat("PDT_Graphic_Banner", img_banner)

    img_armstrong = _make_packed_banner_image(
        "PDT_Plaque_Armstrong_Img", 512, 384,
        bg_rgb=(22, 30, 48), border_rgb=(205, 170, 78),
        lines=[
            ("NEIL A. ARMSTRONG", 0.43, 3, (244, 224, 152)),
            ("PURDUE '55 - BOND #851", 0.58, 2, (235, 238, 244)),
            ("APOLLO 11 FOUNDERS BADGE", 0.71, 2, (195, 212, 235)),
            ("INDIANA THETA CHAPTER", 0.82, 2, (205, 170, 78)),
        ],
        accent_style="armstrong",
    )
    make_image_mat("PDT_Graphic_Armstrong", img_armstrong)

    img_comp = _make_packed_banner_image(
        "PDT_Composite_Img", 512, 384,
        bg_rgb=(30, 24, 20), border_rgb=(196, 162, 86),
        lines=[
            ("PHI DELTA THETA - INDIANA THETA", 0.09, 2, (235, 212, 146)),
            ("PURDUE UNIVERSITY CHAPTER", 0.16, 2, (220, 216, 206)),
        ],
        accent_style="composite",
    )
    make_image_mat("PDT_Graphic_Composite", img_comp)

    return mats


# ---------------------------------------------------------------------------
# Fast BMesh Builder with Explicit Material Slots & Zero-Overlap Helpers
# ---------------------------------------------------------------------------
class UVBuilder:
    def __init__(self, name: str, mats: dict[str, bpy.types.Material]):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}

    def midx(self, mat_name: str) -> int:
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(self.mats[mat_name])
        return self.mat_idx[mat_name]

    def add_box(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float, mat_name: str,
                face_mats: dict[int, str] | None = None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self.midx(mat_name)
        pts = [
            to_world(u0, v0, z0), to_world(u1, v0, z0), to_world(u1, v1, z0), to_world(u0, v1, z0),
            to_world(u0, v0, z1), to_world(u1, v0, z1), to_world(u1, v1, z1), to_world(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        # Outward-wound quads: 0=-z, 1=+z, 2=-v (S), 3=+v (N), 4=-u (W), 5=+u (E)
        quads = [
            (0, 3, 2, 1),  # 0: bottom (-z)
            (4, 5, 6, 7),  # 1: top (+z)
            (0, 1, 5, 4),  # 2: south (-v)
            (2, 3, 7, 6),  # 3: north (+v)
            (3, 0, 4, 7),  # 4: west (-u)
            (1, 2, 6, 5),  # 5: east (+u)
        ]
        for qi, q in enumerate(quads):
            f = self.bm.faces.new([vs[i] for i in q])
            if face_mats and qi in face_mats:
                f.material_index = self.midx(face_mats[qi])
            else:
                f.material_index = mi

    def add_ring_u(self, uc: float, v0: float, v1: float, zc: float, r_in: float, r_out: float,
                   segs: int, mat_name: str, a_start: float = 0.0, a_end: float = 2.0 * math.pi):
        """Smooth extruded circular or semicircular arch ring in the (u, z) plane across thickness v0..v1."""
        mi = self.midx(mat_name)
        closed = abs((a_end - a_start) - 2.0 * math.pi) < 1e-4
        for i in range(segs):
            a0 = a_start + (a_end - a_start) * (i / segs)
            a1 = a_start + (a_end - a_start) * ((i + 1) / segs)
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            pts = [
                to_world(uc + r_in * c0, v0, zc + r_in * s0),
                to_world(uc + r_out * c0, v0, zc + r_out * s0),
                to_world(uc + r_out * c1, v0, zc + r_out * s1),
                to_world(uc + r_in * c1, v0, zc + r_in * s1),
                to_world(uc + r_in * c0, v1, zc + r_in * s0),
                to_world(uc + r_out * c0, v1, zc + r_out * s0),
                to_world(uc + r_out * c1, v1, zc + r_out * s1),
                to_world(uc + r_in * c1, v1, zc + r_in * s1),
            ]
            vs = [self.bm.verts.new(p) for p in pts]
            quads = [
                (0, 3, 2, 1),  # -v face
                (4, 5, 6, 7),  # +v face
                (1, 2, 6, 5),  # outer rim
                (3, 0, 4, 7),  # inner rim
            ]
            if not closed and i == 0:
                quads.append((0, 1, 5, 4))
            if not closed and i == segs - 1:
                quads.append((2, 3, 7, 6))
            for q in quads:
                f = self.bm.faces.new([vs[k] for k in q])
                f.material_index = mi

    def add_bar_uz(self, u0: float, z0: float, u1: float, z1: float, v0: float, v1: float,
                   half_w: float, mat_name: str):
        """Crisp angled architectural spoke/muntin bar in the (u, z) plane across thickness v0..v1."""
        du, dz = u1 - u0, z1 - z0
        L = math.hypot(du, dz)
        if L < 1e-5:
            return
        pu, pz = -dz / L * half_w, du / L * half_w
        mi = self.midx(mat_name)
        pts = [
            to_world(u0 - pu, v0, z0 - pz), to_world(u0 + pu, v0, z0 + pz),
            to_world(u1 + pu, v0, z1 + pz), to_world(u1 - pu, v0, z1 - pz),
            to_world(u0 - pu, v1, z0 - pz), to_world(u0 + pu, v1, z0 + pz),
            to_world(u1 + pu, v1, z1 + pz), to_world(u1 - pu, v1, z1 - pz),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
            f = self.bm.faces.new([vs[k] for k in q])
            f.material_index = mi

    def add_roof_slope_u(self, u0: float, u1: float, v_eave: float, v_ridge: float,
                         z_eave: float, z_ridge: float, thick: float, mat_name: str):
        """Single thick sloped roof plane running along U from (v_eave, z_eave) to (v_ridge, z_ridge)."""
        mi = self.midx(mat_name)
        p_w0 = to_world(u0, v_eave, z_eave)
        p_e0 = to_world(u1, v_eave, z_eave)
        p_er = to_world(u1, v_ridge, z_ridge)
        p_wr = to_world(u0, v_ridge, z_ridge)
        t_w0 = p_w0 + Vector((0, 0, thick))
        t_e0 = p_e0 + Vector((0, 0, thick))
        t_er = p_er + Vector((0, 0, thick))
        t_wr = p_wr + Vector((0, 0, thick))
        vs = [self.bm.verts.new(p) for p in (p_w0, p_e0, p_er, p_wr, t_w0, t_e0, t_er, t_wr)]
        if v_eave < v_ridge:
            quads = [
                (4, 5, 6, 7), (0, 3, 2, 1),
                (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5),
            ]
        else:
            quads = [
                (7, 6, 5, 4), (1, 2, 3, 0),
                (1, 0, 4, 5), (3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6),
            ]
        for q in quads:
            f = self.bm.faces.new([vs[i] for i in q])
            f.material_index = mi

    def add_quad_uv(self, p0, p1, p2, p3, mat_name: str, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        """Add an upright UV-mapped quad (points in local (u,v,z))."""
        mi = self.midx(mat_name)
        vs = [self.bm.verts.new(to_world(*p)) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def add_cyl(self, uc: float, vc: float, z0: float, z1: float, r0: float, r1: float, segs: int, mat_name: str, fluted: bool = False):
        if z1 <= z0 + 1e-5:
            return
        mi = self.midx(mat_name)
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            fl = 1.0 - (0.045 * (i % 2)) if fluted else 1.0
            ca, sa = math.cos(a), math.sin(a)
            bot.append(self.bm.verts.new(to_world(uc + r0 * fl * ca, vc + r0 * fl * sa, z0)))
            top.append(self.bm.verts.new(to_world(uc + r1 * fl * ca, vc + r1 * fl * sa, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mi
        ft = self.bm.faces.new(top)
        ft.material_index = mi

    def add_sphere(self, uc: float, vc: float, zc: float, radius: float, mat_name: str, u_segs: int = 16, v_rings: int = 10):
        """True smooth UV sphere (for billiards balls, finials, lamp globes, etc.)."""
        mi = self.midx(mat_name)
        ret = bmesh.ops.create_uvsphere(
            self.bm, u_segments=u_segs, v_segments=v_rings, radius=radius,
            matrix=Matrix.Translation(to_world(uc, vc, zc)),
        )
        verts_set = set(ret["verts"])
        for v in ret["verts"]:
            for f in v.link_faces:
                if all(fv in verts_set for fv in f.verts):
                    f.material_index = mi
                    f.smooth = True

    def add_ellipsoid(self, uc: float, vc: float, zc: float, ru: float, rv: float, rz: float,
                      mat_name: str, u_segs: int = 16, v_rings: int = 10):
        """True smooth scaled UV ellipsoid (for soft plump bed pillows & cushions!)."""
        mi = self.midx(mat_name)
        ret = bmesh.ops.create_uvsphere(
            self.bm, u_segments=u_segs, v_segments=v_rings, radius=1.0,
        )
        verts_set = set(ret["verts"])
        for v in ret["verts"]:
            v.co = to_world(uc + v.co.x * ru, vc + v.co.y * rv, zc + v.co.z * rz)
        for v in ret["verts"]:
            for f in v.link_faces:
                if all(fv in verts_set for fv in f.verts):
                    f.material_index = mi
                    f.smooth = True

    def add_sloped_prism_v(self, u0: float, u1: float, v0: float, z0_bot: float, z0_top: float,
                           v1: float, z1_bot: float, z1_top: float, mat_name: str):
        """True continuous sloped architectural beam/handrail/soffit running along V from (v0, z0) to (v1, z1)."""
        mi = self.midx(mat_name)
        pts = [
            to_world(u0, v0, z0_bot), to_world(u1, v0, z0_bot),
            to_world(u1, v1, z1_bot), to_world(u0, v1, z1_bot),
            to_world(u0, v0, z0_top), to_world(u1, v0, z0_top),
            to_world(u1, v1, z1_top), to_world(u0, v1, z1_top),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        quads = [
            (0, 3, 2, 1),  # bottom soffit
            (4, 5, 6, 7),  # top rail
            (0, 1, 5, 4),  # v0 end
            (2, 3, 7, 6),  # v1 end
            (3, 0, 4, 7),  # west (-u)
            (1, 2, 6, 5),  # east (+u)
        ]
        for q in quads:
            f = self.bm.faces.new([vs[i] for i in q])
            f.material_index = mi

    def add_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat_name: str):
        """Extrude a CCW 2D polygon in (u,v) from z0 to z1."""
        mi = self.midx(mat_name)
        bot = [self.bm.verts.new(to_world(u, v, z0)) for u, v in poly_uv]
        top = [self.bm.verts.new(to_world(u, v, z1)) for u, v in poly_uv]
        n = len(poly_uv)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
        fb = self.bm.faces.new(list(reversed(bot)))
        fb.material_index = mi
        ft = self.bm.faces.new(top)
        ft.material_index = mi

    def add_sphere(self, uc: float, vc: float, zc: float, radius: float, mat_name: str, u_segs: int = 16, v_rings: int = 10):
        """True smooth UV sphere (for billiards balls, finials, lamp globes, etc.)."""
        mi = self.midx(mat_name)
        ret = bmesh.ops.create_uvsphere(
            self.bm, u_segments=u_segs, v_segments=v_rings, radius=radius,
            matrix=Matrix.Translation(to_world(uc, vc, zc)),
        )
        verts_set = set(ret["verts"])
        for v in ret["verts"]:
            for f in v.link_faces:
                if all(fv in verts_set for fv in f.verts):
                    f.material_index = mi
                    f.smooth = True

    def add_ellipsoid(self, uc: float, vc: float, zc: float, ru: float, rv: float, rz: float,
                      mat_name: str, u_segs: int = 16, v_rings: int = 10):
        """True smooth scaled UV ellipsoid (for soft plump bed pillows & cushions!)."""
        mi = self.midx(mat_name)
        ret = bmesh.ops.create_uvsphere(
            self.bm, u_segments=u_segs, v_segments=v_rings, radius=1.0,
        )
        verts_set = set(ret["verts"])
        for v in ret["verts"]:
            v.co = to_world(uc + v.co.x * ru, vc + v.co.y * rv, zc + v.co.z * rz)
        for v in ret["verts"]:
            for f in v.link_faces:
                if all(fv in verts_set for fv in f.verts):
                    f.material_index = mi
                    f.smooth = True

    def add_sloped_prism_v(self, u0: float, u1: float, v0: float, z0_bot: float, z0_top: float,
                           v1: float, z1_bot: float, z1_top: float, mat_name: str):
        """True continuous sloped architectural beam/handrail/soffit running along V from (v0, z0) to (v1, z1)."""
        mi = self.midx(mat_name)
        pts = [
            to_world(u0, v0, z0_bot), to_world(u1, v0, z0_bot),
            to_world(u1, v1, z1_bot), to_world(u0, v1, z1_bot),
            to_world(u0, v0, z0_top), to_world(u1, v0, z0_top),
            to_world(u1, v1, z1_top), to_world(u0, v1, z1_top),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        quads = [
            (0, 3, 2, 1),  # bottom soffit
            (4, 5, 6, 7),  # top rail
            (0, 1, 5, 4),  # v0 end
            (2, 3, 7, 6),  # v1 end
            (3, 0, 4, 7),  # west (-u)
            (1, 2, 6, 5),  # east (+u)
        ]
        for q in quads:
            f = self.bm.faces.new([vs[i] for i in q])
            f.material_index = mi

    def add_gable_prism_u(self, u0: float, u1: float, v_s: float, v_n: float, z_eave: float, z_ridge: float, mat_name: str):
        """Solid triangular gable prism along u (ridge runs E-W at v_mid)."""
        mi = self.midx(mat_name)
        vm = 0.5 * (v_s + v_n)
        w0 = self.bm.verts.new(to_world(u0, v_s, z_eave))
        w1 = self.bm.verts.new(to_world(u0, v_n, z_eave))
        w2 = self.bm.verts.new(to_world(u0, vm, z_ridge))
        e0 = self.bm.verts.new(to_world(u1, v_s, z_eave))
        e1 = self.bm.verts.new(to_world(u1, v_n, z_eave))
        e2 = self.bm.verts.new(to_world(u1, vm, z_ridge))
        faces = [
            [w0, w2, w1],        # west (-u)
            [e0, e1, e2],        # east (+u)
            [w0, e0, e2, w2],    # south slope
            [w1, w2, e2, e1],    # north slope
            [w0, w1, e1, e0],    # bottom
        ]
        for fv in faces:
            f = self.bm.faces.new(fv)
            f.material_index = mi

    def add_gable_prism_v(self, u_w: float, u_e: float, v0: float, v1: float, z_eave: float, z_ridge: float, mat_name: str):
        """Solid triangular gable prism along v (ridge runs N-S at u_mid)."""
        mi = self.midx(mat_name)
        um = 0.5 * (u_w + u_e)
        s0 = self.bm.verts.new(to_world(u_w, v0, z_eave))
        s1 = self.bm.verts.new(to_world(u_e, v0, z_eave))
        s2 = self.bm.verts.new(to_world(um, v0, z_ridge))
        n0 = self.bm.verts.new(to_world(u_w, v1, z_eave))
        n1 = self.bm.verts.new(to_world(u_e, v1, z_eave))
        n2 = self.bm.verts.new(to_world(um, v1, z_ridge))
        faces = [
            [s0, s1, s2],        # south (-v)
            [n0, n2, n1],        # north (+v)
            [s0, s2, n2, n0],    # west slope
            [s1, n1, n2, s2],    # east slope
            [s0, n0, n1, s1],    # bottom
        ]
        for fv in faces:
            f = self.bm.faces.new(fv)
            f.material_index = mi

    def add_roof_slab_u(self, u0: float, u1: float, v_s: float, v_n: float, z_eave: float, z_ridge: float, thick: float, mat_name: str):
        """Two sloped thick roof planes along E-W ridge (zero coplanar overlap with gable walls)."""
        mi = self.midx(mat_name)
        vm = 0.5 * (v_s + v_n)
        for sign, ve in ((-1.0, v_s), (1.0, v_n)):
            # Bottom corners (at z_eave..z_ridge), top corners offset +thick in Z
            p_w0 = to_world(u0, ve, z_eave)
            p_e0 = to_world(u1, ve, z_eave)
            p_er = to_world(u1, vm, z_ridge)
            p_wr = to_world(u0, vm, z_ridge)
            t_w0 = p_w0 + Vector((0, 0, thick))
            t_e0 = p_e0 + Vector((0, 0, thick))
            t_er = p_er + Vector((0, 0, thick))
            t_wr = p_wr + Vector((0, 0, thick))
            vs = [self.bm.verts.new(p) for p in (p_w0, p_e0, p_er, p_wr, t_w0, t_e0, t_er, t_wr)]
            if sign < 0:  # south slope: ve < vm
                quads = [
                    (4, 5, 6, 7), (0, 3, 2, 1),
                    (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5),
                ]
            else:  # north slope: ve > vm
                quads = [
                    (7, 6, 5, 4), (1, 2, 3, 0),
                    (1, 0, 4, 5), (3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6),
                ]
            for q in quads:
                f = self.bm.faces.new([vs[i] for i in q])
                f.material_index = mi

    def add_roof_slab_v(self, u_w: float, u_e: float, v0: float, v1: float, z_eave: float, z_ridge: float, thick: float, mat_name: str):
        """Two sloped thick roof planes along N-S ridge (cross-gable)."""
        mi = self.midx(mat_name)
        um = 0.5 * (u_w + u_e)
        for sign, ue in ((-1.0, u_w), (1.0, u_e)):
            p_s0 = to_world(ue, v0, z_eave)
            p_n0 = to_world(ue, v1, z_eave)
            p_nr = to_world(um, v1, z_ridge)
            p_sr = to_world(um, v0, z_ridge)
            t_s0 = p_s0 + Vector((0, 0, thick))
            t_n0 = p_n0 + Vector((0, 0, thick))
            t_nr = p_nr + Vector((0, 0, thick))
            t_sr = p_sr + Vector((0, 0, thick))
            vs = [self.bm.verts.new(p) for p in (p_s0, p_n0, p_nr, p_sr, t_s0, t_n0, t_nr, t_sr)]
            if sign < 0:  # west slope: ue < um
                quads = [
                    (7, 6, 5, 4), (1, 2, 3, 0),
                    (1, 0, 4, 5), (3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6),
                ]
            else:  # east slope: ue > um
                quads = [
                    (4, 5, 6, 7), (0, 3, 2, 1),
                    (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5),
                ]
            for q in quads:
                f = self.bm.faces.new([vs[i] for i in q])
                f.material_index = mi

    def add_wall_u_punched(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                           openings: list[tuple[float, float, float, float]], mat_name: str,
                           inner_mat: str | None = None, normal_sign: float = 0.0):
        """Wall running along U (thickness v0..v1) punched cleanly by rectangular openings (ou0, ou1, oz0, oz1).
        When inner_mat and normal_sign (+1 North / -1 South) are provided, assigns inner_mat strictly to the
        inward-facing wall face with zero extra geometry and zero coplanar overlaps!
        """
        fm = None
        if inner_mat and normal_sign != 0.0:
            fm = {2: inner_mat} if normal_sign > 0 else {3: inner_mat}
        if not openings:
            self.add_box(u0, u1, v0, v1, z0, z1, mat_name, face_mats=fm)
            return
        us = sorted({u0, u1} | {c for o in openings for c in (o[0], o[1]) if u0 < c < u1})
        zs = sorted({z0, z1} | {c for o in openings for c in (o[2], o[3]) if z0 < c < z1})
        for i in range(len(us) - 1):
            cu0, cu1 = us[i], us[i + 1]
            um = 0.5 * (cu0 + cu1)
            for j in range(len(zs) - 1):
                cz0, cz1 = zs[j], zs[j + 1]
                zm = 0.5 * (cz0 + cz1)
                inside = any(ou0 < um < ou1 and oz0 < zm < oz1 for ou0, ou1, oz0, oz1 in openings)
                if not inside:
                    self.add_box(cu0, cu1, v0, v1, cz0, cz1, mat_name, face_mats=fm)

    def add_wall_v_punched(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                           openings: list[tuple[float, float, float, float]], mat_name: str,
                           inner_mat: str | None = None, normal_sign: float = 0.0):
        """Wall running along V (thickness u0..u1) punched cleanly by rectangular openings (ov0, ov1, oz0, oz1)."""
        fm = None
        if inner_mat and normal_sign != 0.0:
            fm = {4: inner_mat} if normal_sign > 0 else {5: inner_mat}
        if not openings:
            self.add_box(u0, u1, v0, v1, z0, z1, mat_name, face_mats=fm)
            return
        vs = sorted({v0, v1} | {c for o in openings for c in (o[0], o[1]) if v0 < c < v1})
        zs = sorted({z0, z1} | {c for o in openings for c in (o[2], o[3]) if z0 < c < z1})
        for i in range(len(vs) - 1):
            cv0, cv1 = vs[i], vs[i + 1]
            vm = 0.5 * (cv0 + cv1)
            for j in range(len(zs) - 1):
                cz0, cz1 = zs[j], zs[j + 1]
                zm = 0.5 * (cz0 + cz1)
                inside = any(ov0 < vm < ov1 and oz0 < zm < oz1 for ov0, ov1, oz0, oz1 in openings)
                if not inside:
                    self.add_box(u0, u1, cv0, cv1, cz0, cz1, mat_name, face_mats=fm)

    def to_object(self, coll: bpy.types.Collection, parent: bpy.types.Object | None = None, recalc: bool = True):
        if recalc:
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        if parent is not None:
            obj.parent = parent
        return obj


# ---------------------------------------------------------------------------
# Architectural Window, Shutter, Door, Column & Balustrade Assembly Helpers
# ---------------------------------------------------------------------------
def add_window_u(b: UVBuilder, u_c: float, w: float, v_out: float, normal_sign: float,
                 z0: float, z1: float, panes_u: int = 1, shutters: bool = False,
                 stone_lintel: bool = True, interior_trim: str = "PDT_Trim_White"):
    """Recessed architectural window on a U-running wall (normal_sign = +1 North, -1 South).
    Zero coplanar overlaps: frame inset slightly inside punched opening; interior reveal liner covers brick!
    """
    u0, u1 = u_c - 0.5 * w, u_c + 0.5 * w
    # Wall runs from v_in to v_out along normal_sign
    v_in = v_out - normal_sign * T_EXT
    v_min, v_max = (v_in, v_out) if normal_sign > 0 else (v_out, v_in)
    # Recessed outer jambs/head/sill frame (inset 4mm from punched wall edges to eliminate coplanar touch!)
    eps = 0.004
    fw = 0.065
    # Interior painted reveal liner covering inner 0.24 m of wall depth so raw brick NEVER shows inside
    if normal_sign > 0:
        rv0, rv1 = v_in + 0.006, v_out - 0.10
        gv0, gv1 = v_out - 0.14, v_out - 0.12
        sv0, sv1 = v_out - 0.08, v_out + 0.065
        lv0, lv1 = v_out - 0.04, v_out + 0.035
        shv0, shv1 = v_out + 0.012, v_out + 0.052
    else:
        rv0, rv1 = v_out + 0.10, v_in - 0.006
        gv0, gv1 = v_out + 0.12, v_out + 0.14
        sv0, sv1 = v_out - 0.065, v_out + 0.08
        lv0, lv1 = v_out - 0.035, v_out + 0.04
        shv0, shv1 = v_out - 0.052, v_out - 0.012

    # Clean uniform full-depth sash jambs (offset 4mm inside punched opening)
    jv0, jv1 = v_min + 0.012, v_max - 0.012
    b.add_box(u0 + eps, u0 + fw, jv0, jv1, z0 + eps, z1 - eps, interior_trim)
    b.add_box(u1 - fw, u1 - eps, jv0, jv1, z0 + eps, z1 - eps, interior_trim)
    b.add_box(u0 + fw + 0.002, u1 - fw - 0.002, jv0, jv1, z1 - fw, z1 - eps, interior_trim)
    b.add_box(u0 + fw + 0.002, u1 - fw - 0.002, jv0, jv1, z0 + eps, z0 + fw, interior_trim)

    # Interior stool/casing (protrudes slightly into room)
    if normal_sign > 0:
        b.add_box(u0 - 0.05, u1 + 0.05, v_in - 0.035, v_in - 0.006, z0 - 0.04, z0 + 0.02, interior_trim)
    else:
        b.add_box(u0 - 0.05, u1 + 0.05, v_in + 0.006, v_in + 0.035, z0 - 0.04, z0 + 0.02, interior_trim)

    # Exterior projecting stone sill & lintel (strictly outside wall plane +4mm!)
    sill_mat = "PDT_Limestone" if stone_lintel else "PDT_Trim_White"
    b.add_box(u0 - 0.08, u1 + 0.08, sv0, sv1, z0 - 0.10, z0 - 0.006, sill_mat)
    if stone_lintel:
        b.add_box(u0 - 0.06, u1 + 0.06, lv0, lv1, z1 + 0.006, z1 + 0.14, "PDT_Limestone")
    else:
        b.add_box(u0 - 0.05, u1 + 0.05, lv0, lv1, z1 + 0.006, z1 + 0.09, "PDT_Trim_White")

    # Mullions (vertical pane dividers + horizontal meeting rail + muntins)
    iu0, iu1 = u0 + fw + 0.008, u1 - fw - 0.008
    iz0, iz1 = z0 + fw + 0.008, z1 - fw - 0.008
    mv0, mv1 = gv0 - 0.032, gv1 + 0.032
    zm = 0.5 * (iz0 + iz1)
    # Horizontal meeting rail
    b.add_box(iu0, iu1, mv0, mv1, zm - 0.022, zm + 0.022, "PDT_Trim_White")
    # Vertical mullions (all offset cleanly >= 18 mm clear of glass pane faces!)
    if panes_u == 1:
        b.add_box(u_c - 0.015, u_c + 0.015, mv0 + 0.004, mv1 - 0.004, iz0, iz1, "PDT_Trim_White")
        for zf in (0.25, 0.75):
            zz = iz0 + zf * (iz1 - iz0)
            b.add_box(iu0, iu1, mv0 + 0.010, mv1 - 0.010, zz - 0.010, zz + 0.010, "PDT_Trim_White")
    elif panes_u == 2:
        b.add_box(u_c - 0.042, u_c + 0.042, mv0 - 0.006, mv1 + 0.006, iz0, iz1, "PDT_Trim_White")
        for pu in (u_c - 0.25 * (iu1 - iu0), u_c + 0.25 * (iu1 - iu0)):
            b.add_box(pu - 0.012, pu + 0.012, mv0 + 0.010, mv1 - 0.010, iz0, iz1, "PDT_Trim_White")
    else:  # 3-pane wide triple-mullioned 1909 Main House window!
        span = iu1 - iu0
        d1 = iu0 + 0.28 * span
        d2 = iu1 - 0.28 * span
        for du in (d1, d2):
            b.add_box(du - 0.045, du + 0.045, mv0 - 0.008, mv1 + 0.008, iz0, iz1, "PDT_Trim_White")
        b.add_box(u_c - 0.014, u_c + 0.014, mv0 + 0.010, mv1 - 0.010, iz0, iz1, "PDT_Trim_White")

    # Clear transparent glazing pane (single unobstructed sheet, >=14mm clear of frame edges!)
    b.add_box(iu0 + 0.014, iu1 - 0.014, gv0, gv1, iz0 + 0.014, iz1 - 0.014, "PDT_Glass_Clear")

    # Dark navy-black architectural louvered shutters (outer frame stiles/rails + recessed horizontal louvers!)
    if shutters:
        sh_w = 0.36
        st_w = 0.045
        for side in (-1, 1):
            su0 = (u0 - sh_w - 0.025) if side < 0 else (u1 + 0.025)
            su1 = su0 + sh_w
            sz0, sz1 = z0 + 0.02, z1 - 0.02
            szm = 0.5 * (sz0 + sz1)
            # Outer stiles, top/bottom/mid rails (full shutter depth)
            b.add_box(su0, su0 + st_w, shv0, shv1, sz0, sz1, "PDT_Shutter_Dark")
            b.add_box(su1 - st_w, su1, shv0, shv1, sz0, sz1, "PDT_Shutter_Dark")
            b.add_box(su0 + st_w + 0.002, su1 - st_w - 0.002, shv0, shv1, sz0, sz0 + 0.055, "PDT_Shutter_Dark")
            b.add_box(su0 + st_w + 0.002, su1 - st_w - 0.002, shv0, shv1, sz1 - 0.055, sz1, "PDT_Shutter_Dark")
            b.add_box(su0 + st_w + 0.002, su1 - st_w - 0.002, shv0, shv1, szm - 0.028, szm + 0.028, "PDT_Shutter_Dark")
            # Recessed back panel + 10 horizontal louvered slats creating crisp architectural shadow relief!
            if normal_sign > 0:
                bv0, bv1 = shv0, shv0 + 0.014
                lv0, lv1 = shv0 + 0.015, shv1 - 0.004
            else:
                bv0, bv1 = shv1 - 0.014, shv1
                lv0, lv1 = shv0 + 0.004, shv1 - 0.015
            b.add_box(su0 + st_w + 0.002, su1 - st_w - 0.002, bv0, bv1, sz0 + 0.058, szm - 0.030, "PDT_Shutter_Dark")
            b.add_box(su0 + st_w + 0.002, su1 - st_w - 0.002, bv0, bv1, szm + 0.030, sz1 - 0.058, "PDT_Shutter_Dark")
            for p_z0, p_z1 in ((sz0 + 0.075, szm - 0.045), (szm + 0.045, sz1 - 0.075)):
                n_sl = 6
                for si in range(n_sl):
                    slz = p_z0 + (si + 0.5) * (p_z1 - p_z0) / n_sl
                    b.add_box(su0 + st_w + 0.004, su1 - st_w - 0.004, lv0, lv1, slz - 0.016, slz + 0.016, "PDT_Shutter_Dark")


def add_window_v(b: UVBuilder, u_out: float, normal_sign: float, v_c: float, w: float,
                 z0: float, z1: float, panes_v: int = 1, shutters: bool = False,
                 stone_lintel: bool = True, interior_trim: str = "PDT_Trim_White"):
    """Recessed architectural window on a V-running wall (normal_sign = +1 East, -1 West)."""
    v0, v1 = v_c - 0.5 * w, v_c + 0.5 * w
    u_in = u_out - normal_sign * T_EXT
    u_min, u_max = (u_in, u_out) if normal_sign > 0 else (u_out, u_in)
    eps = 0.004
    fw = 0.065
    if normal_sign > 0:
        gu0, gu1 = u_out - 0.14, u_out - 0.12
        su0, su1 = u_out - 0.08, u_out + 0.065
        lu0, lu1 = u_out - 0.04, u_out + 0.035
        shu0, shu1 = u_out + 0.012, u_out + 0.052
    else:
        gu0, gu1 = u_out + 0.12, u_out + 0.14
        su0, su1 = u_out - 0.065, u_out + 0.08
        lu0, lu1 = u_out - 0.035, u_out + 0.04
        shu0, shu1 = u_out - 0.052, u_out - 0.012

    ju0, ju1 = u_min + 0.012, u_max - 0.012
    b.add_box(ju0, ju1, v0 + eps, v0 + fw, z0 + eps, z1 - eps, interior_trim)
    b.add_box(ju0, ju1, v1 - fw, v1 - eps, z0 + eps, z1 - eps, interior_trim)
    b.add_box(ju0, ju1, v0 + fw + 0.002, v1 - fw - 0.002, z1 - fw, z1 - eps, interior_trim)
    b.add_box(ju0, ju1, v0 + fw + 0.002, v1 - fw - 0.002, z0 + eps, z0 + fw, interior_trim)

    sill_mat = "PDT_Limestone" if stone_lintel else "PDT_Trim_White"
    b.add_box(su0, su1, v0 - 0.08, v1 + 0.08, z0 - 0.10, z0 - 0.006, sill_mat)
    if stone_lintel:
        b.add_box(lu0, lu1, v0 - 0.06, v1 + 0.06, z1 + 0.006, z1 + 0.14, "PDT_Limestone")
    else:
        b.add_box(lu0, lu1, v0 - 0.05, v1 + 0.05, z1 + 0.006, z1 + 0.09, "PDT_Trim_White")

    iv0, iv1 = v0 + fw + 0.008, v1 - fw - 0.008
    iz0, iz1 = z0 + fw + 0.008, z1 - fw - 0.008
    mu0, mu1 = gu0 - 0.026, gu1 + 0.026
    zm = 0.5 * (iz0 + iz1)
    b.add_box(mu0, mu1, iv0, iv1, zm - 0.022, zm + 0.022, "PDT_Trim_White")
    if panes_v == 1:
        b.add_box(mu0, mu1, v_c - 0.015, v_c + 0.015, iz0, iz1, "PDT_Trim_White")
    else:
        b.add_box(mu0 - 0.008, mu1 + 0.008, v_c - 0.042, v_c + 0.042, iz0, iz1, "PDT_Trim_White")
    b.add_box(gu0, gu1, iv0 + 0.012, iv1 - 0.012, iz0 + 0.012, iz1 - 0.012, "PDT_Glass_Clear")

    if shutters:
        sh_w = 0.34
        st_w = 0.045
        for side in (-1, 1):
            sv0 = (v0 - sh_w - 0.025) if side < 0 else (v1 + 0.025)
            sv1 = sv0 + sh_w
            sz0, sz1 = z0 + 0.02, z1 - 0.02
            szm = 0.5 * (sz0 + sz1)
            b.add_box(shu0, shu1, sv0, sv0 + st_w, sz0, sz1, "PDT_Shutter_Dark")
            b.add_box(shu0, shu1, sv1 - st_w, sv1, sz0, sz1, "PDT_Shutter_Dark")
            b.add_box(shu0, shu1, sv0 + st_w + 0.002, sv1 - st_w - 0.002, sz0, sz0 + 0.055, "PDT_Shutter_Dark")
            b.add_box(shu0, shu1, sv0 + st_w + 0.002, sv1 - st_w - 0.002, sz1 - 0.055, sz1, "PDT_Shutter_Dark")
            b.add_box(shu0, shu1, sv0 + st_w + 0.002, sv1 - st_w - 0.002, szm - 0.028, szm + 0.028, "PDT_Shutter_Dark")
            if normal_sign > 0:
                bu0, bu1 = shu0, shu0 + 0.014
                lu0, lu1 = shu0 + 0.015, shu1 - 0.004
            else:
                bu0, bu1 = shu1 - 0.014, shu1
                lu0, lu1 = shu0 + 0.004, shu1 - 0.015
            b.add_box(bu0, bu1, sv0 + st_w + 0.002, sv1 - st_w - 0.002, sz0 + 0.058, szm - 0.030, "PDT_Shutter_Dark")
            b.add_box(bu0, bu1, sv0 + st_w + 0.002, sv1 - st_w - 0.002, szm + 0.030, sz1 - 0.058, "PDT_Shutter_Dark")
            for p_z0, p_z1 in ((sz0 + 0.075, szm - 0.045), (szm + 0.045, sz1 - 0.075)):
                n_sl = 6
                for si in range(n_sl):
                    slz = p_z0 + (si + 0.5) * (p_z1 - p_z0) / n_sl
                    b.add_box(lu0, lu1, sv0 + st_w + 0.004, sv1 - st_w - 0.004, slz - 0.016, slz + 0.016, "PDT_Shutter_Dark")


def add_balustrade_u(b: UVBuilder, u0: float, u1: float, vc: float, z0: float, z1: float, posts: list[float]):
    """Classical turned white balustrade along U with square paneled pedestal posts."""
    b.add_box(u0, u1, vc - 0.075, vc + 0.075, z0 + 0.006, z0 + 0.11, "PDT_Trim_White")
    b.add_box(u0, u1, vc - 0.085, vc + 0.085, z1 - 0.11, z1, "PDT_Trim_White")
    for pu in posts:
        b.add_box(pu - 0.14, pu + 0.14, vc - 0.14, vc + 0.14, z0 + 0.006, z1 + 0.04, "PDT_Trim_White")
        b.add_box(pu - 0.17, pu + 0.17, vc - 0.17, vc + 0.17, z1 + 0.04, z1 + 0.09, "PDT_Trim_White")
    # Spindles between posts
    span = u1 - u0
    n_sp = max(4, int(span / 0.18))
    for i in range(1, n_sp):
        su = u0 + i * span / n_sp
        if any(abs(su - pu) < 0.20 for pu in posts):
            continue
        b.add_cyl(su, vc, z0 + 0.112, z1 - 0.112, 0.026, 0.024, 10, "PDT_Trim_White")


def add_balustrade_v(b: UVBuilder, uc: float, v0: float, v1: float, z0: float, z1: float):
    b.add_box(uc - 0.075, uc + 0.075, v0, v1, z0 + 0.006, z0 + 0.11, "PDT_Trim_White")
    b.add_box(uc - 0.085, uc + 0.085, v0, v1, z1 - 0.11, z1, "PDT_Trim_White")
    span = v1 - v0
    n_sp = max(3, int(span / 0.18))
    for i in range(1, n_sp):
        sv = v0 + i * span / n_sp
        b.add_cyl(uc, sv, z0 + 0.112, z1 - 0.112, 0.026, 0.024, 10, "PDT_Trim_White")


def add_3d_text(coll: bpy.types.Collection, parent: bpy.types.Object, name: str, body: str,
                u: float, v: float, z: float, size: float, mat: bpy.types.Material,
                extrude: float = 0.022, facing: str = "N"):
    cu = bpy.data.curves.new(name + "_Curve", "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = extrude
    cu.bevel_depth = 0.004
    cu.space_character = 1.12
    obj = bpy.data.objects.new(name, cu)
    obj.location = to_world(u, v, z)
    if facing == "N":
        obj.rotation_euler = (math.pi / 2.0, 0.0, math.pi + ANG_RAD)
    elif facing == "S":
        obj.rotation_euler = (math.pi / 2.0, 0.0, ANG_RAD)
    elif facing == "E":
        obj.rotation_euler = (math.pi / 2.0, 0.0, math.pi / 2.0 + ANG_RAD)
    obj.data.materials.append(mat)
    coll.objects.link(obj)
    obj.parent = parent
    return obj


# ---------------------------------------------------------------------------
# Exterior Architecture Builder (100% grounded in 2017 photo, 1910 photo, z20 aerial, GIS FID 796)
# ---------------------------------------------------------------------------
def build_exterior(b: UVBuilder, coll: bpy.types.Collection, root_empty: bpy.types.Object, mats: dict):
    # =========================================================================
    # 1. 1909 MAIN HOUSE SHELL (u=0.02..20.32, v=-5.28..7.54)
    # =========================================================================
    # Foundation limestone plinth (Z=0.00..0.55)
    b.add_box(U_MAIN_W, U_MAIN_E, V_MAIN_S, V_MAIN_N, 0.00, ZM_F1, "PDT_Limestone")
    # South staircase bay plinth
    b.add_box(U_STAIR_W, U_STAIR_E, V_STAIR_S, V_MAIN_S - 0.004, 0.00, ZM_F1, "PDT_Limestone")
    # Rear 2-story service wing plinth
    b.add_box(U_REAR_W, U_REAR_E, V_REAR_S, V_STAIR_S - 0.004, 0.00, 0.30, "PDT_Limestone")

    # Define ALL exterior punched openings on Main House North wall (v = V_MAIN_N = 7.54)
    # Center entry (F1 blue double door + semicircular fanlight transom)
    # Flanking inner portico bays (u=7.45, 13.15) on F1 & F2
    # Flanking wide triple-pane bays (East u=17.85, West u=2.62) on F1 & F2
    # F3 flanking shuttered windows (u=2.62, 17.85) + 3 center pediment windows (u=7.70, 10.30, 12.90)
    main_n_brick_ops = [
        # F1 center grand entry (door + sidelights + arched transom)
        (U_PORT_C - 1.28, U_PORT_C + 1.28, ZM_F1 + 0.02, ZM_F1 + 2.92),
        # F1 inner portico windows
        (7.45 - 0.62, 7.45 + 0.62, ZM_F1 + 0.85, ZM_F1 + 2.75),
        (13.15 - 0.62, 13.15 + 0.62, ZM_F1 + 0.85, ZM_F1 + 2.75),
        # F1 wide flanking triple-pane windows (East & West bays)
        (2.62 - 1.18, 2.62 + 1.18, ZM_F1 + 0.85, ZM_F1 + 2.75),
        (17.85 - 1.18, 17.85 + 1.18, ZM_F1 + 0.85, ZM_F1 + 2.75),
        # F2 center French door + sidelights onto cantilevered Juliet balcony
        (U_PORT_C - 1.05, U_PORT_C + 1.05, ZM_F2 + 0.04, ZM_F2 + 2.55),
        # F2 inner portico windows
        (7.45 - 0.62, 7.45 + 0.62, ZM_F2 + 0.80, ZM_F2 + 2.55),
        (13.15 - 0.62, 13.15 + 0.62, ZM_F2 + 0.80, ZM_F2 + 2.55),
        # F2 wide flanking triple-pane windows
        (2.62 - 1.18, 2.62 + 1.18, ZM_F2 + 0.80, ZM_F2 + 2.55),
        (17.85 - 1.18, 17.85 + 1.18, ZM_F2 + 0.80, ZM_F2 + 2.55),
    ]
    # North brick wall F1 (warm interior plaster) + F2 (cream interior plaster)
    b.add_wall_u_punched(U_MAIN_W, U_MAIN_E, V_MAIN_N - T_EXT, V_MAIN_N, ZM_F1, ZM_C1, main_n_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=+1.0)
    b.add_wall_u_punched(U_MAIN_W, U_MAIN_E, V_MAIN_N - T_EXT, V_MAIN_N, ZM_C1, ZM_C2, main_n_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)

    # F3 North wall: White horizontal clapboard siding on flanking bays; dark red brick behind central pediment!
    f3_n_west_ops = [(2.62 - 0.64, 2.62 + 0.64, ZM_F3 + 0.78, ZM_F3 + 2.38)]
    f3_n_east_ops = [(17.85 - 0.64, 17.85 + 0.64, ZM_F3 + 0.78, ZM_F3 + 2.38)]
    f3_n_cent_ops = [
        (7.70 - 0.58, 7.70 + 0.58, ZM_F3 + 0.78, ZM_F3 + 2.38),
        (U_PORT_C - 0.76, U_PORT_C + 0.76, ZM_F3 + 0.08, ZM_F3 + 2.42),  # French door/window to portico roof terrace
        (12.90 - 0.58, 12.90 + 0.58, ZM_F3 + 0.78, ZM_F3 + 2.38),
    ]
    b.add_wall_u_punched(U_MAIN_W, U_PORT_W - 0.004, V_MAIN_N - T_EXT, V_MAIN_N, ZM_C2 + 0.004, ZM_EAVE, f3_n_west_ops, "PDT_Siding_White", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)
    b.add_wall_u_punched(U_PORT_W, U_PORT_E, V_MAIN_N - T_EXT, V_MAIN_N, ZM_C2 + 0.004, ZM_EAVE, f3_n_cent_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)
    b.add_wall_u_punched(U_PORT_E + 0.004, U_MAIN_E, V_MAIN_N - T_EXT, V_MAIN_N, ZM_C2 + 0.004, ZM_EAVE, f3_n_east_ops, "PDT_Siding_White", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)

    # Populate all Main House North windows
    for uc, w, panes in [(7.45, 1.24, 1), (13.15, 1.24, 1), (2.62, 2.36, 3), (17.85, 2.36, 3)]:
        add_window_u(b, uc, w, V_MAIN_N, +1.0, ZM_F1 + 0.85, ZM_F1 + 2.75, panes_u=panes, shutters=False, stone_lintel=True)
        add_window_u(b, uc, w, V_MAIN_N, +1.0, ZM_F2 + 0.80, ZM_F2 + 2.55, panes_u=panes, shutters=False, stone_lintel=True)
    # F3 flanking shuttered windows + F3 center brick windows
    add_window_u(b, 2.62, 1.28, V_MAIN_N, +1.0, ZM_F3 + 0.78, ZM_F3 + 2.38, panes_u=1, shutters=True, stone_lintel=False)
    add_window_u(b, 17.85, 1.28, V_MAIN_N, +1.0, ZM_F3 + 0.78, ZM_F3 + 2.38, panes_u=1, shutters=True, stone_lintel=False)
    add_window_u(b, 7.70, 1.16, V_MAIN_N, +1.0, ZM_F3 + 0.78, ZM_F3 + 2.38, panes_u=1, shutters=False, stone_lintel=True)
    add_window_u(b, 12.90, 1.16, V_MAIN_N, +1.0, ZM_F3 + 0.78, ZM_F3 + 2.38, panes_u=1, shutters=False, stone_lintel=True)
    # F3 center portico terrace glazed French door
    add_window_u(b, U_PORT_C, 1.52, V_MAIN_N, +1.0, ZM_F3 + 0.08, ZM_F3 + 2.42, panes_u=2, shutters=False, stone_lintel=True)

    # Grand F1 Main Entry: Deep Phi Delta Theta Blue Double Doors + Semicircular Arched Spoked Fanlight + Sidelights!
    ed_u0, ed_u1 = U_PORT_C - 1.28, U_PORT_C + 1.28
    ed_z0, ed_z1 = ZM_F1 + 0.02, ZM_F1 + 2.92
    door_top = ZM_F1 + 2.22
    # Classical white surround jambs & pilasters
    b.add_box(ed_u0 + 0.004, ed_u0 + 0.14, V_MAIN_N - T_EXT + 0.01, V_MAIN_N + 0.05, ed_z0, ed_z1 - 0.004, "PDT_Trim_White")
    b.add_box(ed_u1 - 0.14, ed_u1 - 0.004, V_MAIN_N - T_EXT + 0.01, V_MAIN_N + 0.05, ed_z0, ed_z1 - 0.004, "PDT_Trim_White")
    # Transom bar separating doors from semicircular fanlight
    b.add_box(ed_u0 + 0.14, ed_u1 - 0.14, V_MAIN_N - 0.22, V_MAIN_N + 0.03, door_top, door_top + 0.09, "PDT_Trim_White")
    # Head entablature above fanlight
    b.add_box(ed_u0 - 0.10, ed_u1 + 0.10, V_MAIN_N + 0.008, V_MAIN_N + 0.10, ed_z1 + 0.012, ed_z1 + 0.19, "PDT_Trim_White")
    # Sidelights (left & right of double doors)
    sl_w = 0.34
    for s_u0, s_u1 in ((ed_u0 + 0.14, ed_u0 + 0.14 + sl_w), (ed_u1 - 0.14 - sl_w, ed_u1 - 0.14)):
        b.add_box(s_u0, s_u1, V_MAIN_N - 0.18, V_MAIN_N - 0.15, ed_z0 + 0.45, door_top - 0.01, "PDT_Glass_Clear")
        b.add_box(s_u0, s_u1, V_MAIN_N - 0.21, V_MAIN_N - 0.11, ed_z0, ed_z0 + 0.45, "PDT_Trim_White")
        b.add_box(s_u0, s_u1, V_MAIN_N - 0.20, V_MAIN_N - 0.12, ed_z0 + 1.05, ed_z0 + 1.09, "PDT_Trim_White")
        b.add_box(s_u0, s_u1, V_MAIN_N - 0.20, V_MAIN_N - 0.12, ed_z0 + 1.62, ed_z0 + 1.66, "PDT_Trim_White")
    # Mullion posts flanking the blue double doors
    dl0 = ed_u0 + 0.14 + sl_w
    dr1 = ed_u1 - 0.14 - sl_w
    b.add_box(dl0, dl0 + 0.07, V_MAIN_N - 0.24, V_MAIN_N - 0.08, ed_z0, door_top, "PDT_Trim_White")
    b.add_box(dr1 - 0.07, dr1, V_MAIN_N - 0.24, V_MAIN_N - 0.08, ed_z0, door_top, "PDT_Trim_White")
    # Deep Royal/Azure Blue Double Doors with raised moldings & brass hardware!
    du0, du1 = dl0 + 0.075, dr1 - 0.075
    b.add_box(du0, U_PORT_C - 0.012, V_MAIN_N - 0.20, V_MAIN_N - 0.12, ed_z0 + 0.01, door_top - 0.01, "PDT_Door_Blue")
    b.add_box(U_PORT_C + 0.012, du1, V_MAIN_N - 0.20, V_MAIN_N - 0.12, ed_z0 + 0.01, door_top - 0.01, "PDT_Door_Blue")
    # Upper glazed door panels & brass pulls
    for leaf_c in (0.5 * (du0 + U_PORT_C - 0.012), 0.5 * (U_PORT_C + 0.012 + du1)):
        b.add_box(leaf_c - 0.22, leaf_c + 0.22, V_MAIN_N - 0.115, V_MAIN_N - 0.095, ed_z0 + 1.18, door_top - 0.18, "PDT_Trim_White")
        b.add_box(leaf_c - 0.18, leaf_c + 0.18, V_MAIN_N - 0.092, V_MAIN_N - 0.078, ed_z0 + 1.22, door_top - 0.22, "PDT_Glass_Clear")
    b.add_box(U_PORT_C - 0.085, U_PORT_C - 0.055, V_MAIN_N - 0.11, V_MAIN_N - 0.06, ed_z0 + 0.92, ed_z0 + 1.12, "PDT_Brass")
    b.add_box(U_PORT_C + 0.055, U_PORT_C + 0.085, V_MAIN_N - 0.11, V_MAIN_N - 0.06, ed_z0 + 0.92, ed_z0 + 1.12, "PDT_Brass")
    # Semicircular Arched Spoked Fanlight Transom (smooth extruded arch ring + continuous radial spokes!)
    fl_z0 = door_top + 0.092
    fl_z1 = ed_z1 - 0.008
    b.add_box(ed_u0 + 0.15, ed_u1 - 0.15, V_MAIN_N - 0.18, V_MAIN_N - 0.15, fl_z0, fl_z1, "PDT_Glass_Clear")
    # Smooth white semicircular arch molding + central semicircular hub + crisp radial muntin spokes
    arch_r_in, arch_r_out = 0.50, 0.59
    b.add_ring_u(U_PORT_C, V_MAIN_N - 0.145, V_MAIN_N - 0.075, fl_z0 + 0.01, arch_r_in, arch_r_out, 20, "PDT_Trim_White", 0.0, math.pi)
    b.add_ring_u(U_PORT_C, V_MAIN_N - 0.145, V_MAIN_N - 0.095, fl_z0 + 0.01, 0.01, 0.13, 12, "PDT_Trim_White", 0.0, math.pi)
    for k in range(1, 6):
        ang = math.pi * k / 6.0
        u_a = U_PORT_C + 0.12 * math.cos(ang)
        z_a = fl_z0 + 0.01 + 0.12 * math.sin(ang)
        u_b = U_PORT_C + (arch_r_in + 0.01) * math.cos(ang)
        z_b = fl_z0 + 0.01 + (arch_r_in + 0.01) * math.sin(ang)
        b.add_bar_uz(u_a, z_a, u_b, z_b, V_MAIN_N - 0.142, V_MAIN_N - 0.098, 0.016, "PDT_Trim_White")

    # F2 Center Juliet Balcony French Door + Sidelights
    add_window_u(b, U_PORT_C, 2.10, V_MAIN_N, +1.0, ZM_F2 + 0.04, ZM_F2 + 2.55, panes_u=3, shutters=False, stone_lintel=True)

    # =========================================================================
    # 2. GRAND 2-STORY CLASSICAL WHITE PORTICO, BALCONIES, PEDIMENT & STEPS
    # =========================================================================
    # Raised porch terrace deck & brick cheek foundation (Z=0.00..0.55)
    b.add_box(U_PORT_W - 0.18, U_PORT_E + 0.18, V_MAIN_N + 0.006, V_PORT_N, 0.00, ZM_F1 - 0.08, "PDT_Brick_Red")
    b.add_box(U_PORT_W - 0.24, U_PORT_E + 0.24, V_MAIN_N + 0.006, V_PORT_N + 0.08, ZM_F1 - 0.08, ZM_F1, "PDT_Limestone")
    # Low porch terrace balustrades flanking central entry steps
    add_balustrade_u(b, U_PORT_W - 0.10, U_PORT_C - 1.95, V_PORT_N - 0.06, ZM_F1, ZM_F1 + 0.76, [U_PORT_W - 0.02, U_PORT_C - 2.02])
    add_balustrade_u(b, U_PORT_C + 1.95, U_PORT_E + 0.10, V_PORT_N - 0.06, ZM_F1, ZM_F1 + 0.76, [U_PORT_C + 2.02, U_PORT_E + 0.02])
    add_balustrade_v(b, U_PORT_W - 0.08, V_MAIN_N + 0.08, V_PORT_N - 0.14, ZM_F1, ZM_F1 + 0.76)
    add_balustrade_v(b, U_PORT_E + 0.08, V_MAIN_N + 0.08, V_PORT_N - 0.14, ZM_F1, ZM_F1 + 0.76)
    # Broad central front stone steps (4 risers down to Z=0.00) + brick cheek walls w/ limestone coping!
    for s in range(4):
        sz1 = ZM_F1 - s * 0.135
        sv0 = V_PORT_N + 0.08 + s * 0.34
        b.add_box(U_PORT_C - 1.85, U_PORT_C + 1.85, sv0, sv0 + 0.34, 0.00, sz1, "PDT_Limestone")
    for side in (-1, 1):
        cu0 = U_PORT_C + side * 1.85 if side > 0 else U_PORT_C - 2.28
        cu1 = cu0 + 0.43
        b.add_box(cu0, cu1, V_PORT_N + 0.08, V_PORT_N + 1.52, 0.00, 0.62, "PDT_Brick_Red")
        b.add_box(cu0 - 0.04, cu1 + 0.04, V_PORT_N + 0.04, V_PORT_N + 1.56, 0.62, 0.72, "PDT_Limestone")

    # EXACTLY 4 Monumental Fluted Classical White Columns (2 left, 2 right of wide center bay!)
    col_us = [U_PORT_W + 0.42, U_PORT_C - 1.82, U_PORT_C + 1.82, U_PORT_E - 0.42]
    col_v = V_PORT_N - 0.42
    col_z0, col_z1 = ZM_F1 + 0.004, 7.05
    for cu in col_us:
        # Square plinth & molded base
        b.add_box(cu - 0.42, cu + 0.42, col_v - 0.42, col_v + 0.42, col_z0, col_z0 + 0.24, "PDT_Trim_White")
        b.add_cyl(cu, col_v, col_z0 + 0.24, col_z0 + 0.40, 0.38, 0.33, 24, "PDT_Trim_White")
        # Fluted tapering column shaft
        b.add_cyl(cu, col_v, col_z0 + 0.40, col_z1 - 0.46, 0.31, 0.27, 28, "PDT_Trim_White", fluted=True)
        # Necking astragal, Ionic/Classical echinus capital, volute scrolls, and square abacus
        b.add_cyl(cu, col_v, col_z1 - 0.46, col_z1 - 0.36, 0.32, 0.36, 24, "PDT_Trim_White")
        b.add_box(cu - 0.44, cu + 0.44, col_v - 0.32, col_v + 0.32, col_z1 - 0.36, col_z1 - 0.16, "PDT_Trim_White")
        b.add_box(cu - 0.46, cu + 0.46, col_v - 0.46, col_v + 0.46, col_z1 - 0.16, col_z1, "PDT_Trim_White")

    # 2 Engaged Fluted Wall Pilasters behind outer columns
    for pu in (U_PORT_W + 0.42, U_PORT_E - 0.42):
        b.add_box(pu - 0.34, pu + 0.34, V_MAIN_N + 0.008, V_MAIN_N + 0.24, col_z0, col_z1, "PDT_Trim_White")
        b.add_box(pu - 0.40, pu + 0.40, V_MAIN_N + 0.008, V_MAIN_N + 0.30, col_z1 - 0.28, col_z1, "PDT_Trim_White")

    # Cantilevered 2nd-Floor Juliet Balcony (centered over main blue entry!)
    jb_u0, jb_u1 = U_PORT_C - 1.48, U_PORT_C + 1.48
    jb_v0, jb_v1 = V_MAIN_N + 0.008, V_MAIN_N + 1.08
    b.add_box(jb_u0, jb_u1, jb_v0, jb_v1, ZM_F2 - 0.22, ZM_F2 - 0.02, "PDT_Trim_White")
    # Carved supporting brackets under Juliet balcony
    for bu in (jb_u0 + 0.22, U_PORT_C - 0.55, U_PORT_C + 0.55, jb_u1 - 0.22):
        b.add_box(bu - 0.08, bu + 0.08, jb_v0, jb_v1 - 0.14, ZM_F2 - 0.56, ZM_F2 - 0.22, "PDT_Trim_White")
    add_balustrade_u(b, jb_u0 + 0.06, jb_u1 - 0.06, jb_v1 - 0.08, ZM_F2 - 0.02, ZM_F2 + 0.90, [jb_u0 + 0.12, jb_u1 - 0.12])
    add_balustrade_v(b, jb_u0 + 0.08, jb_v0 + 0.08, jb_v1 - 0.16, ZM_F2 - 0.02, ZM_F2 + 0.90)
    add_balustrade_v(b, jb_u1 - 0.08, jb_v0 + 0.08, jb_v1 - 0.16, ZM_F2 - 0.02, ZM_F2 + 0.90)

    # Full Classical Portico Entablature (architrave + frieze + dentils + cornice + roof deck)
    b.add_box(U_PORT_W - 0.18, U_PORT_E + 0.18, V_MAIN_N + 0.008, V_PORT_N + 0.04, 7.05, 7.22, "PDT_Trim_White")
    b.add_box(U_PORT_W - 0.22, U_PORT_E + 0.22, V_MAIN_N + 0.008, V_PORT_N + 0.08, 7.22, 7.66, "PDT_Trim_White")
    b.add_box(U_PORT_W - 0.36, U_PORT_E + 0.36, V_MAIN_N + 0.008, V_PORT_N + 0.26, 7.66, 7.86, "PDT_Trim_White")
    # Dentil blocks along portico entablature cornice
    n_dent = 44
    for i in range(n_dent):
        du = (U_PORT_W - 0.16) + i * ((U_PORT_E - U_PORT_W + 0.32) / (n_dent - 1))
        b.add_box(du - 0.055, du + 0.055, V_PORT_N + 0.082, V_PORT_N + 0.18, 7.56, 7.66, "PDT_Trim_White")
    # Bold 3D lettering "PHI DELTA THETA" centered on frieze!
    add_3d_text(coll, root_empty, "Portico_PHI_DELTA_THETA_Text", "PHI DELTA THETA",
                U_PORT_C, V_PORT_N + 0.10, 7.42, 0.34, mats["PDT_Shutter_Dark"], extrude=0.024, facing="N")

    # Full-width 3rd-Floor Portico Roof Balustrade (turned white spindles + 4 pedestal posts!)
    add_balustrade_u(b, U_PORT_W - 0.18, U_PORT_E + 0.18, V_PORT_N + 0.02, 7.86, 8.86, col_us)
    add_balustrade_v(b, U_PORT_W - 0.14, V_MAIN_N + 0.10, V_PORT_N - 0.08, 7.86, 8.86)
    add_balustrade_v(b, U_PORT_E + 0.14, V_MAIN_N + 0.10, V_PORT_N - 0.08, 7.86, 8.86)

    # Projecting White Dentil Cornice separating F2 brick from F3 white clapboard on Main House flanking bays
    for u0, u1 in ((U_MAIN_W - 0.26, U_PORT_W - 0.24), (U_PORT_E + 0.24, U_MAIN_E + 0.26)):
        b.add_box(u0, u1, V_MAIN_N + 0.008, V_MAIN_N + 0.28, 7.06, 7.36, "PDT_Trim_White")
    # Main House F3 Eave Cornice & Dentils
    b.add_box(U_MAIN_W - 0.28, U_MAIN_E + 0.28, V_MAIN_N + 0.008, V_MAIN_N + 0.34, ZM_EAVE - 0.22, ZM_EAVE + 0.06, "PDT_Trim_White")
    for i in range(62):
        du = U_MAIN_W + 0.15 + i * ((U_MAIN_E - U_MAIN_W - 0.30) / 61)
        b.add_box(du - 0.05, du + 0.05, V_MAIN_N + 0.01, V_MAIN_N + 0.22, ZM_EAVE - 0.32, ZM_EAVE - 0.22, "PDT_Trim_White")

    # =========================================================================
    # 3. MAIN HOUSE EAST, WEST, AND SOUTH EXTERIOR WALLS
    # =========================================================================
    # EAST WALL (facing Marsteller St, u = U_MAIN_E = 20.32): 3 neat window bays on F1, F2, F3
    east_vs = [-2.90, 1.15, 5.10]
    east_brick_ops = []
    east_f3_ops = []
    for ev in east_vs:
        east_brick_ops.append((ev - 0.65, ev + 0.65, ZM_F1 + 0.85, ZM_F1 + 2.65))
        east_brick_ops.append((ev - 0.65, ev + 0.65, ZM_F2 + 0.80, ZM_F2 + 2.50))
        east_f3_ops.append((ev - 0.60, ev + 0.60, ZM_F3 + 0.78, ZM_F3 + 2.35))
    b.add_wall_v_punched(U_MAIN_E - T_EXT, U_MAIN_E, V_MAIN_S, V_MAIN_N - T_EXT - 0.002, ZM_F1, ZM_C1, east_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=+1.0)
    b.add_wall_v_punched(U_MAIN_E - T_EXT, U_MAIN_E, V_MAIN_S, V_MAIN_N - T_EXT - 0.002, ZM_C1, ZM_C2, east_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)
    b.add_wall_v_punched(U_MAIN_E - T_EXT, U_MAIN_E, V_MAIN_S, V_MAIN_N - T_EXT - 0.002, ZM_C2 + 0.004, ZM_EAVE, east_f3_ops, "PDT_Siding_White", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)
    b.add_box(U_MAIN_E + 0.008, U_MAIN_E + 0.24, V_MAIN_S - 0.18, V_MAIN_N + 0.26, 7.06, 7.36, "PDT_Trim_White")
    for ev in east_vs:
        add_window_v(b, U_MAIN_E, +1.0, ev, 1.30, ZM_F1 + 0.85, ZM_F1 + 2.65, panes_v=1, shutters=False, stone_lintel=True)
        add_window_v(b, U_MAIN_E, +1.0, ev, 1.30, ZM_F2 + 0.80, ZM_F2 + 2.50, panes_v=1, shutters=False, stone_lintel=True)
        add_window_v(b, U_MAIN_E, +1.0, ev, 1.20, ZM_F3 + 0.78, ZM_F3 + 2.35, panes_v=1, shutters=True, stone_lintel=False)

    # EXPOSED NORTH PORTION OF MAIN HOUSE WEST WALL (u = U_MAIN_W = 0.02, v = V_WEST_N..V_MAIN_N)
    west_exp_ops_b = [
        (5.15 - 0.62, 5.15 + 0.62, ZM_F1 + 0.85, ZM_F1 + 2.65),
        (5.15 - 0.62, 5.15 + 0.62, ZM_F2 + 0.80, ZM_F2 + 2.50),
    ]
    west_exp_ops_f3 = [(5.15 - 0.58, 5.15 + 0.58, ZM_F3 + 0.78, ZM_F3 + 2.35)]
    b.add_wall_v_punched(U_MAIN_W, U_MAIN_W + T_EXT, V_WEST_N + 0.004, V_MAIN_N - T_EXT - 0.002, ZM_F1, ZM_C1, west_exp_ops_b, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=-1.0)
    b.add_wall_v_punched(U_MAIN_W, U_MAIN_W + T_EXT, V_WEST_N + 0.004, V_MAIN_N - T_EXT - 0.002, ZM_C1, ZM_C2, west_exp_ops_b, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    b.add_wall_v_punched(U_MAIN_W, U_MAIN_W + T_EXT, V_WEST_N + 0.004, V_MAIN_N - T_EXT - 0.002, ZM_C2 + 0.004, ZM_EAVE, west_exp_ops_f3, "PDT_Siding_White", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    b.add_box(U_MAIN_W - 0.24, U_MAIN_W - 0.008, V_WEST_N + 0.012, V_MAIN_N + 0.26, 7.06, 7.36, "PDT_Trim_White")
    add_window_v(b, U_MAIN_W, -1.0, 5.15, 1.24, ZM_F1 + 0.85, ZM_F1 + 2.65, panes_v=1, shutters=False, stone_lintel=True)
    add_window_v(b, U_MAIN_W, -1.0, 5.15, 1.24, ZM_F2 + 0.80, ZM_F2 + 2.50, panes_v=1, shutters=False, stone_lintel=True)
    add_window_v(b, U_MAIN_W, -1.0, 5.15, 1.16, ZM_F3 + 0.78, ZM_F3 + 2.35, panes_v=1, shutters=True, stone_lintel=False)

    # SOUTH WALL OF MAIN HOUSE (flanking South Staircase bay: u=0.36..5.26 and u=15.58..20.32 — sealing SW corner!)
    s_west_ops_b = [
        (3.10 - 0.62, 3.10 + 0.62, ZM_F1 + 0.85, ZM_F1 + 2.65),
        (3.10 - 0.62, 3.10 + 0.62, ZM_F2 + 0.80, ZM_F2 + 2.50),
    ]
    s_west_ops_f3 = [(3.10 - 0.58, 3.10 + 0.58, ZM_F3 + 0.78, ZM_F3 + 2.35)]
    # Seal SW corner stub (u=0.365..U_WEST_E, v=V_MAIN_S..V_MAIN_S+T_EXT) cleanly so Marble Bath & Library have zero gap!
    b.add_box(U_MAIN_W + T_EXT + 0.004, U_WEST_E, V_MAIN_S, V_MAIN_S + T_EXT, ZM_F1, ZM_C1, "PDT_Plaster_Warm")
    b.add_box(U_MAIN_W + T_EXT + 0.004, U_WEST_E, V_MAIN_S, V_MAIN_S + T_EXT, ZM_C1, ZM_C2, "PDT_Plaster_Cream")
    b.add_box(U_MAIN_W + T_EXT + 0.004, U_WEST_E, V_MAIN_S, V_MAIN_S + T_EXT, ZM_C2 + 0.004, ZM_EAVE, "PDT_Plaster_Cream")
    b.add_wall_u_punched(U_WEST_E + 0.004, U_STAIR_W, V_MAIN_S, V_MAIN_S + T_EXT, ZM_F1, ZM_C1, s_west_ops_b, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=-1.0)
    b.add_wall_u_punched(U_WEST_E + 0.004, U_STAIR_W, V_MAIN_S, V_MAIN_S + T_EXT, ZM_C1, ZM_C2, s_west_ops_b, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    b.add_wall_u_punched(U_WEST_E + 0.004, U_STAIR_W, V_MAIN_S, V_MAIN_S + T_EXT, ZM_C2 + 0.004, ZM_EAVE, s_west_ops_f3, "PDT_Siding_White", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    # Interior plaster end-cap wrapping East end of SW South wall (eliminates raw brick corner in Stairwell!)
    b.add_box(U_STAIR_W + 0.004, U_STAIR_W + T_EXT - 0.004, V_MAIN_S + 0.004, V_MAIN_S + T_EXT, ZM_F1, ZM_C1, "PDT_Plaster_Warm")
    b.add_box(U_STAIR_W + 0.004, U_STAIR_W + T_EXT - 0.004, V_MAIN_S + 0.004, V_MAIN_S + T_EXT, ZM_C1, ZM_EAVE, "PDT_Plaster_Cream")
    add_window_u(b, 3.10, 1.24, V_MAIN_S, -1.0, ZM_F1 + 0.85, ZM_F1 + 2.65, panes_u=1, shutters=False, stone_lintel=True)
    add_window_u(b, 3.10, 1.24, V_MAIN_S, -1.0, ZM_F2 + 0.80, ZM_F2 + 2.50, panes_u=1, shutters=False, stone_lintel=True)
    add_window_u(b, 3.10, 1.16, V_MAIN_S, -1.0, ZM_F3 + 0.78, ZM_F3 + 2.35, panes_u=1, shutters=True, stone_lintel=False)

    s_east_ops_b = [
        (17.90 - 0.62, 17.90 + 0.62, ZM_F1 + 0.85, ZM_F1 + 2.65),
        (17.90 - 0.62, 17.90 + 0.62, ZM_F2 + 0.80, ZM_F2 + 2.50),
    ]
    s_east_ops_f3 = [(17.90 - 0.58, 17.90 + 0.58, ZM_F3 + 0.78, ZM_F3 + 2.35)]
    b.add_wall_u_punched(U_STAIR_E, U_MAIN_E - T_EXT - 0.002, V_MAIN_S, V_MAIN_S + T_EXT, ZM_F1, ZM_C1, s_east_ops_b, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=-1.0)
    b.add_wall_u_punched(U_STAIR_E, U_MAIN_E - T_EXT - 0.002, V_MAIN_S, V_MAIN_S + T_EXT, ZM_C1, ZM_C2, s_east_ops_b, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    b.add_wall_u_punched(U_STAIR_E, U_MAIN_E - T_EXT - 0.002, V_MAIN_S, V_MAIN_S + T_EXT, ZM_C2 + 0.004, ZM_EAVE, s_east_ops_f3, "PDT_Siding_White", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    # Interior plaster end-cap wrapping West end of SE South wall (eliminates raw brick corner in Great Room / Stairwell!)
    b.add_box(U_STAIR_E - T_EXT + 0.004, U_STAIR_E - 0.004, V_MAIN_S + 0.004, V_MAIN_S + T_EXT, ZM_F1, ZM_C1, "PDT_Plaster_Warm")
    b.add_box(U_STAIR_E - T_EXT + 0.004, U_STAIR_E - 0.004, V_MAIN_S + 0.004, V_MAIN_S + T_EXT, ZM_C1, ZM_EAVE, "PDT_Plaster_Cream")
    add_window_u(b, 17.90, 1.24, V_MAIN_S, -1.0, ZM_F1 + 0.85, ZM_F1 + 2.65, panes_u=1, shutters=False, stone_lintel=True)
    add_window_u(b, 17.90, 1.24, V_MAIN_S, -1.0, ZM_F2 + 0.80, ZM_F2 + 2.50, panes_u=1, shutters=False, stone_lintel=True)
    add_window_u(b, 17.90, 1.16, V_MAIN_S, -1.0, ZM_F3 + 0.78, ZM_F3 + 2.35, panes_u=1, shutters=True, stone_lintel=False)

    # SOUTH GRAND STAIRCASE PROJECTION (u=5.26..15.58, v=-7.28..-5.28)
    b.add_box(U_STAIR_W, U_STAIR_W + T_EXT, V_STAIR_S, V_MAIN_S - 0.004, ZM_F1, ZM_C1, "PDT_Brick_Red", face_mats={5: "PDT_Plaster_Warm"})
    b.add_box(U_STAIR_W, U_STAIR_W + T_EXT, V_STAIR_S, V_MAIN_S - 0.004, ZM_C1, ZM_C2, "PDT_Brick_Red", face_mats={5: "PDT_Plaster_Cream"})
    b.add_box(U_STAIR_W, U_STAIR_W + T_EXT, V_STAIR_S, V_MAIN_S - 0.004, ZM_C2 + 0.004, ZM_EAVE, "PDT_Siding_White", face_mats={5: "PDT_Plaster_Cream"})
    b.add_box(U_STAIR_E - T_EXT, U_STAIR_E, V_STAIR_S, V_MAIN_S - 0.004, ZM_F1, ZM_C1, "PDT_Brick_Red", face_mats={4: "PDT_Plaster_Warm"})
    b.add_box(U_STAIR_E - T_EXT, U_STAIR_E, V_STAIR_S, V_MAIN_S - 0.004, ZM_C1, ZM_C2, "PDT_Brick_Red", face_mats={4: "PDT_Plaster_Cream"})
    b.add_box(U_STAIR_E - T_EXT, U_STAIR_E, V_STAIR_S, V_MAIN_S - 0.004, ZM_C2 + 0.004, ZM_EAVE, "PDT_Siding_White", face_mats={4: "PDT_Plaster_Cream"})
    # South wall of staircase bay: center opens into 2-story rear service wing on F1 & F2; flanking windows & tall F3 stair windows!
    st_s_brick_ops = [
        (U_REAR_W + 0.45, U_REAR_E - 0.45, ZM_F1 + 0.02, ZM_C1 - 0.35),  # passage to Rear Wing F1
        (U_REAR_W + 0.45, U_REAR_E - 0.45, ZM_F2 + 0.02, ZM_C2 - 0.35),  # passage to Rear Wing F2
        (6.48 - 0.50, 6.48 + 0.50, ZM_F1 + 0.85, ZM_F1 + 2.55),
        (6.48 - 0.50, 6.48 + 0.50, ZM_F2 + 0.85, ZM_F2 + 2.50),
        (14.35 - 0.50, 14.35 + 0.50, ZM_F1 + 0.85, ZM_F1 + 2.55),
        (14.35 - 0.50, 14.35 + 0.50, ZM_F2 + 0.85, ZM_F2 + 2.50),
    ]
    st_s_f3_ops = [
        (7.70 - 0.56, 7.70 + 0.56, ZM_F3 + 0.78, ZM_F3 + 2.38),
        (10.42 - 0.72, 10.42 + 0.72, ZM_F3 + 0.65, ZM_F3 + 2.48),
        (13.15 - 0.56, 13.15 + 0.56, ZM_F3 + 0.78, ZM_F3 + 2.38),
    ]
    b.add_wall_u_punched(U_STAIR_W + T_EXT + 0.002, U_STAIR_E - T_EXT - 0.002, V_STAIR_S, V_STAIR_S + T_EXT, ZM_F1, ZM_C1, st_s_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=-1.0)
    b.add_wall_u_punched(U_STAIR_W + T_EXT + 0.002, U_STAIR_E - T_EXT - 0.002, V_STAIR_S, V_STAIR_S + T_EXT, ZM_C1, ZM_C2, st_s_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    b.add_wall_u_punched(U_STAIR_W + T_EXT + 0.002, U_STAIR_E - T_EXT - 0.002, V_STAIR_S, V_STAIR_S + T_EXT, ZM_C2 + 0.004, ZM_EAVE, st_s_f3_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    for uc in (6.48, 14.35):
        add_window_u(b, uc, 1.00, V_STAIR_S, -1.0, ZM_F1 + 0.85, ZM_F1 + 2.55, panes_u=1, shutters=False, stone_lintel=True)
        add_window_u(b, uc, 1.00, V_STAIR_S, -1.0, ZM_F2 + 0.85, ZM_F2 + 2.50, panes_u=1, shutters=False, stone_lintel=True)
    for uc, w in ((7.70, 1.12), (10.42, 1.44), (13.15, 1.12)):
        add_window_u(b, uc, w, V_STAIR_S, -1.0, ZM_F3 + 0.78 if w < 1.2 else ZM_F3 + 0.65, ZM_F3 + 2.38 if w < 1.2 else ZM_F3 + 2.48, panes_u=1 if w < 1.2 else 2, shutters=False, stone_lintel=True)

    # =========================================================================
    # 4. SOUTH 2-STORY REAR SERVICE WING & 1-STORY COVERED REAR ENTRY PORCH
    # =========================================================================
    rw_eave = 7.05
    rw_ridge = 8.65
    rw_ops_w = [(-9.35 - 0.55, -9.35 + 0.55, 1.25, 2.85), (-9.35 - 0.55, -9.35 + 0.55, 4.65, 6.20)]
    rw_ops_e = [(-9.35 - 0.55, -9.35 + 0.55, 1.25, 2.85), (-9.35 - 0.55, -9.35 + 0.55, 4.65, 6.20)]
    rw_ops_s = [
        (10.42 - 0.90, 10.42 + 0.90, 0.34, 2.60),  # rear double entry door
        (9.20 - 0.52, 9.20 + 0.52, 4.65, 6.20),
        (11.65 - 0.52, 11.65 + 0.52, 4.65, 6.20),
    ]
    b.add_wall_v_punched(U_REAR_W, U_REAR_W + T_EXT, V_REAR_S, V_STAIR_S - 0.004, 0.30, ZM_C1, rw_ops_w, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=-1.0)
    b.add_wall_v_punched(U_REAR_W, U_REAR_W + T_EXT, V_REAR_S, V_STAIR_S - 0.004, ZM_C1, rw_eave, rw_ops_w, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    b.add_wall_v_punched(U_REAR_E - T_EXT, U_REAR_E, V_REAR_S, V_STAIR_S - 0.004, 0.30, ZM_C1, rw_ops_e, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=+1.0)
    b.add_wall_v_punched(U_REAR_E - T_EXT, U_REAR_E, V_REAR_S, V_STAIR_S - 0.004, ZM_C1, rw_eave, rw_ops_e, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)
    b.add_wall_u_punched(U_REAR_W + T_EXT + 0.002, U_REAR_E - T_EXT - 0.002, V_REAR_S, V_REAR_S + T_EXT, 0.30, ZM_C1, rw_ops_s, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=-1.0)
    b.add_wall_u_punched(U_REAR_W + T_EXT + 0.002, U_REAR_E - T_EXT - 0.002, V_REAR_S, V_REAR_S + T_EXT, ZM_C1, rw_eave, rw_ops_s, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    for z0, z1 in ((1.25, 2.85), (4.65, 6.20)):
        add_window_v(b, U_REAR_W, -1.0, -9.35, 1.10, z0, z1, panes_v=1, stone_lintel=True)
        add_window_v(b, U_REAR_E, +1.0, -9.35, 1.10, z0, z1, panes_v=1, stone_lintel=True)
    for uc in (9.20, 11.65):
        add_window_u(b, uc, 1.04, V_REAR_S, -1.0, 4.65, 6.20, panes_u=1, stone_lintel=True)
    # Rear glazed double entry door
    add_window_u(b, 10.42, 1.80, V_REAR_S, -1.0, 0.34, 2.60, panes_u=2, stone_lintel=True)
    # Rear 2-story slate pitched roof + white eave fascia
    b.add_box(U_REAR_W - 0.20, U_REAR_E + 0.20, V_REAR_S - 0.20, V_STAIR_S, rw_eave - 0.16, rw_eave + 0.04, "PDT_Trim_White")
    b.add_gable_prism_v(U_REAR_W, U_REAR_E, V_REAR_S, V_STAIR_S - 0.02, rw_eave + 0.04, rw_ridge - 0.04, "PDT_Siding_White")
    b.add_roof_slab_v(U_REAR_W - 0.24, U_REAR_E + 0.24, V_REAR_S - 0.24, V_STAIR_S + 0.20, rw_eave + 0.02, rw_ridge, 0.18, "PDT_Roof_Slate")

    # 1-Story Covered South Rear Entry Porch (u=8.41..12.43, v=-14.65..-11.35)
    b.add_box(U_PORCH_W, U_PORCH_E, V_PORCH_S, V_REAR_S - 0.004, 0.00, 0.30, "PDT_Limestone")
    # South porch steps to parking lot
    b.add_box(9.55, 11.30, V_PORCH_S - 0.55, V_PORCH_S - 0.004, 0.00, 0.16, "PDT_Limestone")
    # 4 white square porch columns + entablature + gable slate roof
    for pu in (U_PORCH_W + 0.22, U_PORCH_E - 0.22):
        for pv in (V_PORCH_S + 0.22, V_REAR_S - 0.26):
            b.add_box(pu - 0.14, pu + 0.14, pv - 0.14, pv + 0.14, 0.304, 3.35, "PDT_Trim_White")
    b.add_box(U_PORCH_W - 0.12, U_PORCH_E + 0.12, V_PORCH_S - 0.12, V_REAR_S - 0.006, 3.35, 3.65, "PDT_Trim_White")
    b.add_gable_prism_v(U_PORCH_W - 0.06, U_PORCH_E + 0.06, V_PORCH_S - 0.06, V_REAR_S - 0.02, 3.65, 4.68, "PDT_Siding_White")
    b.add_roof_slab_v(U_PORCH_W - 0.24, U_PORCH_E + 0.24, V_PORCH_S - 0.24, V_REAR_S + 0.10, 3.63, 4.72, 0.16, "PDT_Roof_Slate")

    # =========================================================================
    # 5. MAIN HOUSE CROSS-GABLE CHARCOAL SLATE ROOF, PEDIMENT OCULUS,
    #    CLAPBOARD END GABLES WITH STEPPED WHITE PARAPETS & TWIN BRICK CHIMNEYS
    # =========================================================================
    v_mid_main = 0.5 * (V_MAIN_S + V_MAIN_N)
    ped_w, ped_e = U_PORT_W - 0.10, U_PORT_E + 0.10
    ped_z0 = ZM_EAVE + 0.02
    ped_peak = ZM_RIDGE - 0.04

    # Main E-W charcoal-slate gable roof: continuous South slope (clean flush at West Wing junction U_MAIN_W, zero protruding wedge!)
    v_n_eave = V_MAIN_N + 0.38
    z_n_eave = ZM_EAVE - 0.02
    v_ped_stop = V_MAIN_N - 0.22
    frac_stop = (v_n_eave - v_ped_stop) / (v_n_eave - v_mid_main)
    z_ped_stop = z_n_eave + frac_stop * (ZM_RIDGE - z_n_eave)
    b.add_roof_slope_u(U_MAIN_W - 0.025, U_MAIN_E + 0.20, V_MAIN_S - 0.38, v_mid_main, ZM_EAVE - 0.02, ZM_RIDGE, 0.22, "PDT_Roof_Slate")
    b.add_roof_slope_u(U_MAIN_W - 0.20, ped_w + 0.15, v_n_eave, v_mid_main, z_n_eave, ZM_RIDGE, 0.22, "PDT_Roof_Slate")
    b.add_roof_slope_u(ped_w + 0.15, ped_e - 0.15, v_ped_stop, v_mid_main, z_ped_stop, ZM_RIDGE, 0.22, "PDT_Roof_Slate")
    b.add_roof_slope_u(ped_e - 0.15, U_MAIN_E + 0.20, v_n_eave, v_mid_main, z_n_eave, ZM_RIDGE, 0.22, "PDT_Roof_Slate")

    # East & West white horizontal clapboard gable walls (flush with F3 siding so clapboard shows cleanly!)
    b.add_gable_prism_u(U_MAIN_W, U_MAIN_W + 0.36, V_MAIN_S, V_MAIN_N, ZM_EAVE + 0.004, ZM_RIDGE + 0.04, "PDT_Siding_White")
    b.add_gable_prism_u(U_MAIN_E - 0.36, U_MAIN_E, V_MAIN_S, V_MAIN_N, ZM_EAVE + 0.004, ZM_RIDGE + 0.04, "PDT_Siding_White")

    # Stepped White End-Gable Parapet Rake Coping + Eave Kneelers + Square Peak Chimney Finials (matching 2017 photo!)
    for side_k, (pu0, pu1) in (("W", (U_MAIN_W - 0.26, U_MAIN_W + 0.12)), ("E", (U_MAIN_E - 0.12, U_MAIN_E + 0.26))):
        # South rake stops cleanly at V_MAIN_S on West side (meets West Wing roof cleanly without protruding wedge!)
        s_eave_v = (V_MAIN_S + 0.06) if side_k == "W" else (V_MAIN_S - 0.26)
        b.add_roof_slope_u(pu0, pu1, s_eave_v, v_mid_main - 0.03, ZM_EAVE + 0.06, ZM_RIDGE + 0.09, 0.36, "PDT_Trim_White")
        b.add_roof_slope_u(pu0, pu1, V_MAIN_N + 0.26, v_mid_main + 0.03, ZM_EAVE + 0.06, ZM_RIDGE + 0.09, 0.36, "PDT_Trim_White")
        # Kneeler pedestals at eaves (omit South-West protruding kneeler over West Wing roof!)
        if side_k == "E":
            b.add_box(pu0 - 0.04, pu1 + 0.04, V_MAIN_S - 0.34, V_MAIN_S + 0.24, ZM_EAVE - 0.18, ZM_EAVE + 0.50, "PDT_Trim_White")
        b.add_box(pu0 - 0.04, pu1 + 0.04, V_MAIN_N - 0.24, V_MAIN_N + 0.34, ZM_EAVE - 0.18, ZM_EAVE + 0.50, "PDT_Trim_White")
        # Iconic vertical white peak cap/finial seen at far-left & mid-right of 2017 photo!
        b.add_box(pu0 - 0.03, pu1 + 0.03, v_mid_main - 0.46, v_mid_main + 0.46, ZM_RIDGE + 0.22, ZM_RIDGE + 0.88, "PDT_Trim_White")
        b.add_box(pu0 - 0.07, pu1 + 0.07, v_mid_main - 0.52, v_mid_main + 0.52, ZM_RIDGE + 0.88, ZM_RIDGE + 0.98, "PDT_Trim_White")

    # North Cross-Gable Pediment (RED BRICK infill + smooth circular louvered white oculus + white raking dentil cornice!)
    # Red brick pediment wall plane at V_MAIN_N (flush with center F3 brick wall!)
    b.add_gable_prism_v(ped_w + 0.12, ped_e - 0.12, V_MAIN_N - 0.32, V_MAIN_N + 0.02, ped_z0, ped_peak - 0.10, "PDT_Brick_Red")
    # Sloped cross-gable slate roof extending back to intersect main E-W ridge cleanly
    b.add_roof_slab_v(ped_w - 0.24, ped_e + 0.24, v_mid_main, V_MAIN_N + 0.04, ped_z0 - 0.04, ped_peak + 0.12, 0.20, "PDT_Roof_Slate")
    # Bold white raking cornice molding framing the red-brick triangular pediment!
    b.add_roof_slab_v(ped_w - 0.30, ped_e + 0.30, V_MAIN_N + 0.04, V_MAIN_N + 0.46, ped_z0 - 0.10, ped_peak + 0.06, 0.22, "PDT_Trim_White")
    # Raking white dentils under both pediment slopes (matching 2017 photo!)
    half_ped = 0.5 * (ped_e - ped_w)
    for side in (-1.0, 1.0):
        for k in range(1, 16):
            frac = k / 16.0
            du = U_PORT_C + side * frac * (half_ped - 0.18)
            dz = (ped_peak + 0.02) - frac * ((ped_peak + 0.02) - (ped_z0 - 0.06))
            b.add_box(du - 0.045, du + 0.045, V_MAIN_N + 0.045, V_MAIN_N + 0.24, dz - 0.20, dz - 0.09, "PDT_Trim_White")
    # Smooth white circular louvered oculus + 4 classical keystones centered inside red-brick pediment!
    oc_z = ped_z0 + 1.32
    oc_r_in, oc_r_out = 0.50, 0.68
    b.add_ring_u(U_PORT_C, V_MAIN_N + 0.025, V_MAIN_N + 0.15, oc_z, oc_r_in, oc_r_out, 28, "PDT_Trim_White")
    for ka in (0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi):
        ku = U_PORT_C + 0.59 * math.cos(ka)
        kz = oc_z + 0.59 * math.sin(ka)
        b.add_box(ku - 0.09, ku + 0.09, V_MAIN_N + 0.028, V_MAIN_N + 0.185, kz - 0.09, kz + 0.09, "PDT_Trim_White")
    # Dark circular louvered core inside oculus (inset cleanly clear of white ring!)
    for k in range(-4, 5):
        lz = oc_z + k * 0.102
        half_w = math.sqrt(max(0.01, (oc_r_in - 0.03) ** 2 - (k * 0.102) ** 2))
        b.add_box(U_PORT_C - half_w, U_PORT_C + half_w, V_MAIN_N + 0.040, V_MAIN_N + 0.090, lz - 0.032, lz + 0.032, "PDT_Shutter_Dark")

    # South Cross-Gable Roof (over South Grand Staircase projection, matching Esri z20 aerial!)
    b.add_gable_prism_v(U_STAIR_W + 0.04, U_STAIR_E - 0.04, V_STAIR_S, V_STAIR_S + 0.34, ZM_EAVE + 0.02, ZM_RIDGE - 0.08, "PDT_Brick_Red")
    b.add_roof_slab_v(U_STAIR_W - 0.24, U_STAIR_E + 0.24, V_STAIR_S - 0.32, v_mid_main, ZM_EAVE - 0.04, ZM_RIDGE + 0.08, 0.20, "PDT_Roof_Slate")

    # Twin Tall Brick Chimneys on South Roof Slope (verified in Esri z20 aerial!)
    for ch_u in (1.75, 18.65):
        b.add_box(ch_u - 0.48, ch_u + 0.48, -4.15, -3.15, ZM_EAVE - 0.40, ZM_RIDGE + 1.15, "PDT_Brick_Red")
        b.add_box(ch_u - 0.56, ch_u + 0.56, -4.23, -3.07, ZM_RIDGE + 1.15, ZM_RIDGE + 1.32, "PDT_Limestone")
        # Chimney flues
        b.add_box(ch_u - 0.26, ch_u - 0.06, -3.76, -3.54, ZM_RIDGE + 1.32, ZM_RIDGE + 1.56, "PDT_Roof_Slate")
        b.add_box(ch_u + 0.06, ch_u + 0.26, -3.76, -3.54, ZM_RIDGE + 1.32, ZM_RIDGE + 1.56, "PDT_Roof_Slate")

    # =========================================================================
    # 6. WEST ADDITION WING (u=-22.57..0.72, v=-9.34..2.68) + NW BRICK STAIR TOWER
    # =========================================================================
    # Low stone foundation base (Z=0.00..ZW_F1 = 0.22)
    b.add_box(U_WEST_W, U_WEST_E, V_WEST_S, V_WEST_N, 0.00, ZW_F1, "PDT_Limestone")
    b.add_box(U_TOW_W, U_TOW_E, V_WEST_N + 0.004, V_TOW_N, 0.00, ZW_F1, "PDT_Limestone")

    # West Wing NORTH Wall East of Tower (u = U_TOW_E..-0.004, v = V_WEST_N = 2.68): 4 EVENLY SPACED BAYS!
    ww_n_us = [-12.75, -9.15, -5.55, -1.95]
    ww_n_brick_ops = []
    ww_n_f3_ops = []
    for wu in ww_n_us:
        ww_n_brick_ops.append((wu - 0.60, wu + 0.60, ZW_F1 + 0.85, ZW_F1 + 2.55))
        ww_n_brick_ops.append((wu - 0.60, wu + 0.60, ZW_F2 + 0.80, ZW_F2 + 2.45))
        ww_n_f3_ops.append((wu - 0.56, wu + 0.56, ZW_F3 + 0.72, ZW_F3 + 2.25))
    # Continuous dark red brick F1+F2 (NO white belt between F1 and F2!) with proper interior plaster faces!
    b.add_wall_u_punched(U_TOW_E, U_MAIN_W - 0.004, V_WEST_N - T_EXT, V_WEST_N, ZW_F1, ZW_C1, ww_n_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=+1.0)
    b.add_wall_u_punched(U_TOW_E, U_MAIN_W - 0.004, V_WEST_N - T_EXT, V_WEST_N, ZW_C1, ZW_C2 + 0.10, ww_n_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)
    # Crisp white horizontal molding separating F2 brick from F3 white clapboard
    b.add_box(U_TOW_E + 0.006, U_MAIN_W - 0.004, V_WEST_N + 0.006, V_WEST_N + 0.16, ZW_C2 + 0.08, ZW_F3 + 0.12, "PDT_Trim_White")
    # F3 white horizontal clapboard siding
    b.add_wall_u_punched(U_TOW_E, U_MAIN_W - 0.004, V_WEST_N - T_EXT, V_WEST_N, ZW_C2 + 0.104, ZW_EAVE, ww_n_f3_ops, "PDT_Siding_White", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)
    # F3 North white eave cornice
    b.add_box(U_TOW_E + 0.006, U_MAIN_W - 0.004, V_WEST_N + 0.006, V_WEST_N + 0.28, ZW_EAVE - 0.18, ZW_EAVE + 0.06, "PDT_Trim_White")
    for wu in ww_n_us:
        add_window_u(b, wu, 1.20, V_WEST_N, +1.0, ZW_F1 + 0.85, ZW_F1 + 2.55, panes_u=1, shutters=False, stone_lintel=True)
        add_window_u(b, wu, 1.20, V_WEST_N, +1.0, ZW_F2 + 0.80, ZW_F2 + 2.45, panes_u=1, shutters=False, stone_lintel=True)
        add_window_u(b, wu, 1.12, V_WEST_N, +1.0, ZW_F3 + 0.72, ZW_F3 + 2.25, panes_u=1, shutters=True, stone_lintel=False)

    # Short North wall segment WEST of NW Tower (u = U_WEST_W..U_TOW_W)
    b.add_box(U_WEST_W, U_TOW_W - 0.004, V_WEST_N - T_EXT, V_WEST_N, ZW_F1, ZW_C1, "PDT_Brick_Red", face_mats={2: "PDT_Plaster_Warm"})
    b.add_box(U_WEST_W, U_TOW_W - 0.004, V_WEST_N - T_EXT, V_WEST_N, ZW_C1, ZW_C2 + 0.10, "PDT_Brick_Red", face_mats={2: "PDT_Plaster_Cream"})
    b.add_box(U_WEST_W, U_TOW_W - 0.004, V_WEST_N - T_EXT, V_WEST_N, ZW_C2 + 0.104, ZW_EAVE, "PDT_Siding_White", face_mats={2: "PDT_Plaster_Cream"})
    b.add_box(U_WEST_W - 0.10, U_TOW_W - 0.006, V_WEST_N + 0.006, V_WEST_N + 0.16, ZW_C2 + 0.08, ZW_F3 + 0.12, "PDT_Trim_White")
    b.add_box(U_WEST_W - 0.16, U_TOW_W - 0.006, V_WEST_N + 0.006, V_WEST_N + 0.28, ZW_EAVE - 0.18, ZW_EAVE + 0.06, "PDT_Trim_White")

    # West Wing SOUTH Wall (v = V_WEST_S = -9.34): 6 SUNLIT BAYS verified in Esri z20 aerial!
    ww_s_us = [-20.10, -16.45, -12.80, -9.15, -5.50, -1.85]
    ww_s_brick_ops = []
    ww_s_f3_ops = []
    for wu in ww_s_us:
        ww_s_brick_ops.append((wu - 0.62, wu + 0.62, ZW_F1 + 0.85, ZW_F1 + 2.55))
        ww_s_brick_ops.append((wu - 0.62, wu + 0.62, ZW_F2 + 0.80, ZW_F2 + 2.45))
        ww_s_f3_ops.append((wu - 0.56, wu + 0.56, ZW_F3 + 0.72, ZW_F3 + 2.25))
    # F1 South wall: West Rec Lounge gets Warm Plaster; East Dining Hall (u=-10.22..U_WEST_E) gets Dark Oak Wainscot + Dining Crimson!
    b.add_wall_u_punched(U_WEST_W, -10.22, V_WEST_S, V_WEST_S + T_EXT, ZW_F1, ZW_C1, ww_s_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=-1.0)
    b.add_wall_u_punched(-10.22, U_WEST_E, V_WEST_S, V_WEST_S + T_EXT, ZW_F1, ZW_F1 + 1.37, ww_s_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Oak_Dark", normal_sign=-1.0)
    b.add_wall_u_punched(-10.22, U_WEST_E, V_WEST_S, V_WEST_S + T_EXT, ZW_F1 + 1.37, ZW_C1, ww_s_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Dining_Crimson", normal_sign=-1.0)
    b.add_wall_u_punched(U_WEST_W, U_WEST_E, V_WEST_S, V_WEST_S + T_EXT, ZW_C1, ZW_C2 + 0.10, ww_s_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    b.add_box(U_WEST_W - 0.10, U_WEST_E + 0.10, V_WEST_S - 0.16, V_WEST_S - 0.006, ZW_C2 + 0.08, ZW_F3 + 0.12, "PDT_Trim_White")
    b.add_wall_u_punched(U_WEST_W, U_WEST_E, V_WEST_S, V_WEST_S + T_EXT, ZW_C2 + 0.104, ZW_EAVE, ww_s_f3_ops, "PDT_Siding_White", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    b.add_box(U_WEST_W - 0.16, U_WEST_E + 0.16, V_WEST_S - 0.28, V_WEST_S - 0.006, ZW_EAVE - 0.18, ZW_EAVE + 0.06, "PDT_Trim_White")
    for wu in ww_s_us:
        add_window_u(b, wu, 1.24, V_WEST_S, -1.0, ZW_F1 + 0.85, ZW_F1 + 2.55, panes_u=1, shutters=False, stone_lintel=True)
        add_window_u(b, wu, 1.24, V_WEST_S, -1.0, ZW_F2 + 0.80, ZW_F2 + 2.45, panes_u=1, shutters=False, stone_lintel=True)
        add_window_u(b, wu, 1.12, V_WEST_S, -1.0, ZW_F3 + 0.72, ZW_F3 + 2.25, panes_u=1, shutters=True, stone_lintel=False)

    # Short East return wall of West Wing (u = U_WEST_E = 0.72, v = V_WEST_S..V_MAIN_S) — Dining Hall East wall on F1!
    b.add_box(U_WEST_E - T_EXT, U_WEST_E, V_WEST_S + T_EXT + 0.002, V_MAIN_S - 0.004, ZW_F1, ZW_F1 + 1.37, "PDT_Brick_Red", face_mats={4: "PDT_Oak_Dark"})
    b.add_box(U_WEST_E - T_EXT, U_WEST_E, V_WEST_S + T_EXT + 0.002, V_MAIN_S - 0.004, ZW_F1 + 1.37, ZW_C1 + 0.06, "PDT_Brick_Red", face_mats={4: "PDT_Dining_Crimson"})
    b.add_box(U_WEST_E - T_EXT, U_WEST_E, V_WEST_S + T_EXT + 0.002, V_MAIN_S - 0.004, ZW_C1 + 0.06, ZW_C2 + 0.10, "PDT_Brick_Red", face_mats={4: "PDT_Plaster_Cream"})
    b.add_box(U_WEST_E - T_EXT, U_WEST_E, V_WEST_S + T_EXT + 0.002, V_MAIN_S - 0.004, ZW_C2 + 0.104, ZW_EAVE, "PDT_Siding_White", face_mats={4: "PDT_Plaster_Cream"})

    # West Wing WEST End Wall (u = U_WEST_W = -22.57): 2 balanced window bays on F1, F2, F3
    ww_w_vs = [-6.20, -0.45]
    ww_w_brick_ops = []
    ww_w_f3_ops = []
    for wv in ww_w_vs:
        ww_w_brick_ops.append((wv - 0.60, wv + 0.60, ZW_F1 + 0.85, ZW_F1 + 2.55))
        ww_w_brick_ops.append((wv - 0.60, wv + 0.60, ZW_F2 + 0.80, ZW_F2 + 2.45))
        ww_w_f3_ops.append((wv - 0.56, wv + 0.56, ZW_F3 + 0.72, ZW_F3 + 2.25))
    b.add_wall_v_punched(U_WEST_W, U_WEST_W + T_EXT, V_WEST_S + T_EXT + 0.002, V_WEST_N - T_EXT - 0.002, ZW_F1, ZW_C1, ww_w_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=-1.0)
    b.add_wall_v_punched(U_WEST_W, U_WEST_W + T_EXT, V_WEST_S + T_EXT + 0.002, V_WEST_N - T_EXT - 0.002, ZW_C1, ZW_C2 + 0.10, ww_w_brick_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    b.add_wall_v_punched(U_WEST_W, U_WEST_W + T_EXT, V_WEST_S + T_EXT + 0.002, V_WEST_N - T_EXT - 0.002, ZW_C2 + 0.104, ZW_EAVE, ww_w_f3_ops, "PDT_Siding_White", inner_mat="PDT_Plaster_Cream", normal_sign=-1.0)
    b.add_box(U_WEST_W - 0.16, U_WEST_W - 0.006, V_WEST_S - 0.10, V_WEST_N + 0.10, ZW_C2 + 0.08, ZW_F3 + 0.12, "PDT_Trim_White")
    for wv in ww_w_vs:
        add_window_v(b, U_WEST_W, -1.0, wv, 1.20, ZW_F1 + 0.85, ZW_F1 + 2.55, panes_v=1, shutters=False, stone_lintel=True)
        add_window_v(b, U_WEST_W, -1.0, wv, 1.20, ZW_F2 + 0.80, ZW_F2 + 2.45, panes_v=1, shutters=False, stone_lintel=True)
        add_window_v(b, U_WEST_W, -1.0, wv, 1.12, ZW_F3 + 0.72, ZW_F3 + 2.25, panes_v=1, shutters=True, stone_lintel=False)

    # West Wing Charcoal-Slate E-W Gable Roof + White Clapboard West Gable & Stepped White Parapet Coping!
    vm_w = 0.5 * (V_WEST_S + V_WEST_N)
    b.add_roof_slab_u(U_WEST_W - 0.16, U_MAIN_W + 0.04, V_WEST_S - 0.34, V_WEST_N + 0.34, ZW_EAVE - 0.02, ZW_RIDGE, 0.20, "PDT_Roof_Slate")
    b.add_gable_prism_u(U_WEST_W, U_WEST_W + 0.36, V_WEST_S, V_WEST_N, ZW_EAVE + 0.004, ZW_RIDGE + 0.04, "PDT_Siding_White")
    # Stepped White West End-Gable Parapet Rake Coping + Eave Kneelers + Peak Cap (strictly outside roof U edge!)
    b.add_roof_slope_u(U_WEST_W - 0.24, U_WEST_W + 0.12, V_WEST_S - 0.24, vm_w - 0.03, ZW_EAVE + 0.04, ZW_RIDGE + 0.07, 0.32, "PDT_Trim_White")
    b.add_roof_slope_u(U_WEST_W - 0.24, U_WEST_W + 0.12, V_WEST_N + 0.24, vm_w + 0.03, ZW_EAVE + 0.04, ZW_RIDGE + 0.07, 0.32, "PDT_Trim_White")
    b.add_box(U_WEST_W - 0.28, U_WEST_W + 0.16, V_WEST_S - 0.30, V_WEST_S + 0.22, ZW_EAVE - 0.16, ZW_EAVE + 0.44, "PDT_Trim_White")
    b.add_box(U_WEST_W - 0.28, U_WEST_W + 0.16, V_WEST_N - 0.22, V_WEST_N + 0.30, ZW_EAVE - 0.16, ZW_EAVE + 0.44, "PDT_Trim_White")
    b.add_box(U_WEST_W - 0.27, U_WEST_W + 0.15, vm_w - 0.42, vm_w + 0.42, ZW_RIDGE + 0.18, ZW_RIDGE + 0.78, "PDT_Trim_White")
    b.add_box(U_WEST_W - 0.31, U_WEST_W + 0.19, vm_w - 0.48, vm_w + 0.48, ZW_RIDGE + 0.78, ZW_RIDGE + 0.88, "PDT_Trim_White")

    # =========================================================================
    # 7. PROJECTING NW BRICK STAIR TOWER (Full 3-Story Red Brick + White Cornice
    #    Parapet + Flat Roof + Recessed East Window Slot + Vertical White Φ Δ Θ!)
    # =========================================================================
    tow_z1 = ZW_EAVE
    # North & West brick walls split cleanly by floor so F1/F2/F3 bisected cutaways show crisp solid walls!
    for z_a, z_b, imat in ((ZW_F1, ZW_C1, "PDT_Plaster_Warm"), (ZW_C1, ZW_C2 + 0.10, "PDT_Plaster_Cream"), (ZW_C2 + 0.10, tow_z1, "PDT_Plaster_Cream")):
        b.add_box(U_TOW_W, U_TOW_E, V_TOW_N - T_EXT, V_TOW_N, z_a, z_b, "PDT_Brick_Red", face_mats={2: imat})
        b.add_box(U_TOW_W, U_TOW_W + T_EXT, V_WEST_N - T_EXT, V_TOW_N - T_EXT - 0.002, z_a, z_b, "PDT_Brick_Red", face_mats={5: imat, 2: imat})
    # East brick return wall with iconic vertical recessed stair-landing window slot + plaster interior faces!
    tow_e_ops = [
        (3.78 - 0.44, 3.78 + 0.44, 1.55, 3.30),
        (3.78 - 0.44, 3.78 + 0.44, 4.30, 6.25),
        (3.78 - 0.44, 3.78 + 0.44, 7.15, 9.25),
    ]
    b.add_wall_v_punched(U_TOW_E - T_EXT, U_TOW_E, V_WEST_N + 0.002, V_TOW_N - T_EXT - 0.002, ZW_F1, ZW_C1, tow_e_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Warm", normal_sign=+1.0)
    b.add_wall_v_punched(U_TOW_E - T_EXT, U_TOW_E, V_WEST_N + 0.002, V_TOW_N - T_EXT - 0.002, ZW_C1, ZW_C2 + 0.10, tow_e_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)
    b.add_wall_v_punched(U_TOW_E - T_EXT, U_TOW_E, V_WEST_N + 0.002, V_TOW_N - T_EXT - 0.002, ZW_C2 + 0.10, tow_z1, tow_e_ops, "PDT_Brick_Red", inner_mat="PDT_Plaster_Cream", normal_sign=+1.0)
    # Interior plaster corner wrap at NW Stair Tower East junction (eliminates exposed red brick & light slit in Chapter Room!)
    b.add_box(U_TOW_E - T_EXT, U_TOW_E - 0.004, V_WEST_N - T_EXT, V_WEST_N - 0.002, ZW_F1, ZW_C1, "PDT_Plaster_Warm")
    b.add_box(U_TOW_E - T_EXT, U_TOW_E - 0.004, V_WEST_N - T_EXT, V_WEST_N - 0.002, ZW_C1, tow_z1, "PDT_Plaster_Cream")
    for z0, z1 in ((1.55, 3.30), (4.30, 6.25), (7.15, 9.25)):
        add_window_v(b, U_TOW_E, +1.0, 3.78, 0.88, z0, z1, panes_v=1, shutters=False, stone_lintel=False)
    # Crisp White Classical Entablature + Parapet Cornice enclosing Flat Dark Roof!
    b.add_box(U_TOW_W - 0.16, U_TOW_E + 0.16, V_TOW_N - 0.22, V_TOW_N + 0.18, tow_z1, tow_z1 + 0.46, "PDT_Trim_White")
    b.add_box(U_TOW_W - 0.16, U_TOW_W + 0.22, V_WEST_N + 0.004, V_TOW_N - 0.222, tow_z1, tow_z1 + 0.46, "PDT_Trim_White")
    b.add_box(U_TOW_E - 0.22, U_TOW_E + 0.16, V_WEST_N + 0.004, V_TOW_N - 0.222, tow_z1, tow_z1 + 0.46, "PDT_Trim_White")
    # Flat dark EPDM membrane roof deck cleanly inside white parapet & brick walls
    b.add_box(U_TOW_W + T_EXT + 0.012, U_TOW_E - T_EXT - 0.012, V_WEST_N + 0.024, V_TOW_N - T_EXT - 0.012, tow_z1 - 0.06, tow_z1 + 0.12, "PDT_Roof_Flat")
    # Bold Vertical White 3D Greek Letters Φ / Δ / Θ centered on North brick tower face!
    # Constructed as crisp extruded vector font + clean geometry fallback (Blender default font supports ASCII; build crisp 3D architectural Greek Φ Δ Θ!)
    _add_greek_phi_delta_theta(b, U_TOW_C, V_TOW_N + 0.025, [8.45, 6.75, 5.05], 0.56)


def _add_greek_phi_delta_theta(b: UVBuilder, uc: float, v0: float, zs: list[float], h: float):
    """Crisp 3D white architectural Greek letters Φ, Δ, Θ mounted on the NW brick stair tower."""
    v1 = v0 + 0.065
    t = 0.085
    r = 0.40 * h

    # 1. PHI (Φ) at zs[0]
    zp = zs[0]
    b.add_box(uc - 0.5 * t, uc + 0.5 * t, v0, v1, zp - 0.56 * h, zp + 0.56 * h, "PDT_Trim_White")
    b.add_box(uc - 1.3 * t, uc + 1.3 * t, v0, v1, zp + 0.50 * h, zp + 0.56 * h, "PDT_Trim_White")
    b.add_box(uc - 1.3 * t, uc + 1.3 * t, v0, v1, zp - 0.56 * h, zp - 0.50 * h, "PDT_Trim_White")
    for i in range(20):
        a = 2.0 * math.pi * i / 20
        b.add_box(uc + r * math.cos(a) - 0.055, uc + r * math.cos(a) + 0.055, v0, v1,
                  zp + 0.82 * r * math.sin(a) - 0.055, zp + 0.82 * r * math.sin(a) + 0.055, "PDT_Trim_White")

    # 2. DELTA (Δ) at zs[1]
    zd = zs[1]
    hw = 0.44 * h
    hh = 0.46 * h
    b.add_box(uc - hw, uc + hw, v0, v1, zd - hh, zd - hh + t, "PDT_Trim_White")
    steps = 12
    for i in range(steps):
        f = i / (steps - 1)
        lz = (zd - hh) + f * (2.0 * hh)
        dx = hw * (1.0 - f)
        b.add_box(uc - dx - 0.05, uc - dx + 0.05, v0, v1, lz - 0.045, lz + 0.045, "PDT_Trim_White")
        b.add_box(uc + dx - 0.05, uc + dx + 0.05, v0, v1, lz - 0.045, lz + 0.045, "PDT_Trim_White")

    # 3. THETA (Θ) at zs[2]
    zt = zs[2]
    for i in range(22):
        a = 2.0 * math.pi * i / 22
        b.add_box(uc + 0.92 * r * math.cos(a) - 0.055, uc + 0.92 * r * math.cos(a) + 0.055, v0, v1,
                  zt + 1.08 * r * math.sin(a) - 0.055, zt + 1.08 * r * math.sin(a) + 0.055, "PDT_Trim_White")
    b.add_box(uc - 0.65 * r, uc + 0.65 * r, v0, v1, zt - 0.5 * t, zt + 0.5 * t, "PDT_Trim_White")


# ---------------------------------------------------------------------------
# Sculpted Multi-Part Interior Furniture & Architectural Fixture Helpers
# ---------------------------------------------------------------------------
def add_mission_chair(b: UVBuilder, uc: float, vc: float, z0: float, yaw_deg: float,
                      wood_mat="PDT_Oak_Dark", seat_mat="PDT_Leather_Brown"):
    """Multi-part Mission oak dining/study chair (4 legs, stretchers, apron, cushioned seat, slatted backrest)."""
    rad = math.radians(yaw_deg)
    c, s = math.cos(rad), math.sin(rad)

    def rot_box(lu0, lu1, lv0, lv1, lz0, lz1, mat_name):
        # Axis-aligned when yaw is multiple of 90 deg; otherwise general oriented prism
        pts = [
            (lu0, lv0), (lu1, lv0), (lu1, lv1), (lu0, lv1)
        ]
        poly = [(uc + x * c - y * s, vc + x * s + y * c) for x, y in pts]
        b.add_prism(poly, z0 + lz0, z0 + lz1, mat_name)

    # 4 sturdy square Mission legs
    for sx in (-0.20, 0.16):
        for sy in (-0.20, 0.16):
            h_top = 0.94 if sy < 0 else 0.44
            rot_box(sx, sx + 0.04, sy, sy + 0.04, 0.004, h_top, wood_mat)
    # Side & front stretchers + seat frame apron
    rot_box(-0.18, 0.18, -0.18, 0.18, 0.40, 0.44, wood_mat)
    rot_box(-0.20, -0.16, -0.16, 0.16, 0.16, 0.19, wood_mat)
    rot_box(0.16, 0.20, -0.16, 0.16, 0.16, 0.19, wood_mat)
    # Padded leather/fabric seat cushion (cleanly clear of oak back posts!)
    rot_box(-0.18, 0.18, -0.14, 0.19, 0.448, 0.495, seat_mat)
    # Backrest top crest rail + lower rail + 3 vertical Mission slats
    rot_box(-0.16, 0.16, -0.20, -0.16, 0.85, 0.92, wood_mat)
    rot_box(-0.16, 0.16, -0.20, -0.16, 0.56, 0.60, wood_mat)
    for sl_x in (-0.10, -0.02, 0.06):
        rot_box(sl_x, sl_x + 0.04, -0.195, -0.165, 0.602, 0.848, wood_mat)


def add_mission_sofa(b: UVBuilder, uc: float, vc: float, z0: float, length: float, facing: str = "N"):
    """Sculpted Gustav Stickley Mission oak & tufted leather sofa/armchair with open slatted oak sides,
    chamfered plush cushions, and accent throw pillows (zero blocky crate geometry!)."""
    yaw = {"N": 0.0, "S": 180.0, "E": -90.0, "W": 90.0}[facing]
    rad = math.radians(yaw)
    c, s = math.cos(rad), math.sin(rad)

    def rbox(lx0, lx1, ly0, ly1, lz0, lz1, mat_name):
        poly = [(uc + x * c - y * s, vc + x * s + y * c)
                for x, y in ((lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1))]
        b.add_prism(poly, z0 + lz0, z0 + lz1, mat_name)

    hl = 0.5 * length
    # Open Mission oak side frames: 4 corner posts + bottom/top side rails + 3 open vertical slats + beveled wide armrest!
    for side in (-1, 1):
        ax0 = side * (hl - 0.085) - 0.045
        ax1 = ax0 + 0.09
        # Front & rear square oak corner posts (legs extending up to armrest & backrest!)
        rbox(ax0, ax1, 0.34, 0.43, 0.004, 0.62, "PDT_Oak_Dark")
        rbox(ax0, ax1, -0.44, -0.35, 0.004, 0.84, "PDT_Oak_Dark")
        # Side bottom rail & under-arm rail + 3 open vertical Mission oak slats
        rbox(ax0 + 0.015, ax1 - 0.015, -0.35, 0.34, 0.16, 0.24, "PDT_Oak_Dark")
        rbox(ax0 + 0.015, ax1 - 0.015, -0.35, 0.34, 0.54, 0.60, "PDT_Oak_Dark")
        for sy in (-0.21, -0.02, 0.17):
            rbox(ax0 + 0.025, ax1 - 0.025, sy - 0.028, sy + 0.028, 0.242, 0.538, "PDT_Oak_Dark")
        # Wide overhanging sculpted Mission armrest cap (2-tier chamfer)
        rbox(ax0 - 0.025, ax1 + 0.025, -0.45, 0.46, 0.622, 0.662, "PDT_Oak_Dark")
        rbox(ax0 - 0.012, ax1 + 0.012, -0.43, 0.44, 0.664, 0.680, "PDT_Oak_Dark")
    # Recessed lower front oak stretcher & slatted Mission oak backrest frame!
    rbox(-hl + 0.09, hl - 0.09, 0.32, 0.39, 0.16, 0.26, "PDT_Oak_Dark")
    rbox(-hl + 0.09, hl - 0.09, -0.43, -0.35, 0.18, 0.28, "PDT_Oak_Dark")
    rbox(-hl + 0.09, hl - 0.09, -0.43, -0.35, 0.74, 0.83, "PDT_Oak_Dark")
    # Open vertical Mission oak backrest spindles (visible cleanly from rear camera angle!)
    n_sp = max(4, int((length - 0.30) / 0.16))
    for i in range(n_sp):
        sx = (-hl + 0.16) + (i + 0.5) * ((length - 0.32) / n_sp)
        rbox(sx - 0.026, sx + 0.026, -0.415, -0.365, 0.282, 0.738, "PDT_Oak_Dark")
    # Upholstered seat deck & multi-tiered softened plush leather seat/back cushions!
    rbox(-hl + 0.11, hl - 0.11, -0.34, 0.34, 0.24, 0.295, "PDT_Oak_Dark")
    n_cush = 1 if length < 1.15 else (2 if length < 1.95 else 3)
    inner_l = length - 0.22
    cw = inner_l / n_cush
    for i in range(n_cush):
        cx0 = -0.5 * inner_l + i * cw + 0.018
        cx1 = cx0 + cw - 0.036
        # Plush 3-tier rounded seat cushion (beveled top & front edge!)
        rbox(cx0 + 0.012, cx1 - 0.012, -0.26, 0.39, 0.300, 0.335, "PDT_Leather_Brown")
        rbox(cx0, cx1, -0.27, 0.41, 0.337, 0.435, "PDT_Leather_Brown")
        rbox(cx0 + 0.022, cx1 - 0.022, -0.24, 0.38, 0.437, 0.468, "PDT_Leather_Brown")
        # Plush reclined back cushion (stepped backward with soft crown — >=14mm clear of armrest Z!)
        rbox(cx0 + 0.008, cx1 - 0.008, -0.34, -0.14, 0.472, 0.642, "PDT_Leather_Brown")
        rbox(cx0 + 0.014, cx1 - 0.014, -0.355, -0.17, 0.644, 0.84, "PDT_Leather_Brown")
        rbox(cx0 + 0.035, cx1 - 0.035, -0.335, -0.20, 0.842, 0.882, "PDT_Leather_Brown")
    # Accent throw pillows in Phi Delta Theta Azure & Gold at sofa ends (10mm clear of back cushion Z!)
    if length >= 1.80:
        for side, pmat in ((-1, "PDT_Fabric_Azure"), (1, "PDT_Fabric_Gold")):
            px = side * (hl - 0.26)
            rbox(px - 0.14, px + 0.14, -0.15, 0.05, 0.482, 0.72, pmat)
            rbox(px - 0.11, px + 0.11, -0.12, 0.03, 0.722, 0.76, pmat)


def add_bookcase(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                 open_face: str = "S", wood_mat="PDT_Oak_Dark"):
    """Floor-to-ceiling or waist-height stocked wood bookcase with multicolored books."""
    # Backboard + side panels + shelves + crown molding
    t = 0.035
    b.add_box(u0, u1, v0, v1, z0 + 0.004, z0 + 0.08, wood_mat)  # plinth
    b.add_box(u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, z1 - 0.07, z1, wood_mat)  # crown
    n_shelves = max(3, int((z1 - z0 - 0.20) / 0.36))
    sh_step = (z1 - z0 - 0.16) / n_shelves

    if open_face in ("N", "S"):
        vb0, vb1 = (v0, v0 + t) if open_face == "N" else (v1 - t, v1)
        b.add_box(u0, u1, vb0, vb1, z0 + 0.08, z1 - 0.07, wood_mat)
        b.add_box(u0, u0 + t, v0, v1, z0 + 0.08, z1 - 0.07, wood_mat)
        b.add_box(u1 - t, u1, v0, v1, z0 + 0.08, z1 - 0.07, wood_mat)
        bv0, bv1 = (v0 + t + 0.02, v1 - 0.04) if open_face == "N" else (v0 + 0.04, v1 - t - 0.02)
        for s_i in range(n_shelves):
            sz = z0 + 0.08 + s_i * sh_step
            if s_i > 0:
                b.add_box(u0 + t + 0.002, u1 - t - 0.002, v0 + 0.01, v1 - 0.01, sz, sz + 0.028, wood_mat)
            # Populate books along shelf
            bu = u0 + t + 0.04
            k = s_i * 7
            while bu + 0.09 < u1 - t - 0.04:
                bw = 0.045 + (k % 3) * 0.018
                bh = min(sh_step - 0.07, 0.20 + (k % 4) * 0.028)
                b.add_box(bu, bu + bw, bv0, bv1, sz + 0.030, sz + 0.030 + bh, f"PDT_Book_{k % 5}")
                bu += bw + 0.012
                k += 1
    else:
        ub0, ub1 = (u0, u0 + t) if open_face == "E" else (u1 - t, u1)
        b.add_box(ub0, ub1, v0, v1, z0 + 0.08, z1 - 0.07, wood_mat)
        b.add_box(u0, u1, v0, v0 + t, z0 + 0.08, z1 - 0.07, wood_mat)
        b.add_box(u0, u1, v1 - t, v1, z0 + 0.08, z1 - 0.07, wood_mat)
        bu0, bu1 = (u0 + t + 0.02, u1 - 0.04) if open_face == "E" else (u0 + 0.04, u1 - t - 0.02)
        for s_i in range(n_shelves):
            sz = z0 + 0.08 + s_i * sh_step
            if s_i > 0:
                b.add_box(u0 + 0.01, u1 - 0.01, v0 + t + 0.002, v1 - t - 0.002, sz, sz + 0.028, wood_mat)
            bv = v0 + t + 0.04
            k = s_i * 11
            while bv + 0.09 < v1 - t - 0.04:
                bw = 0.045 + (k % 3) * 0.018
                bh = min(sh_step - 0.07, 0.20 + (k % 4) * 0.028)
                b.add_box(bu0, bu1, bv, bv + bw, sz + 0.030, sz + 0.030 + bh, f"PDT_Book_{k % 5}")
                bv += bw + 0.012
                k += 1


def add_chandelier(b: UVBuilder, uc: float, vc: float, z_ceil: float, drop: float = 0.72, arms: int = 4):
    """Mission oak & brass chandelier with warm amber glowing shade diffusers."""
    # Canopy + stem (stops cleanly above oak cross frame!)
    zh = z_ceil - drop
    b.add_cyl(uc, vc, z_ceil - 0.06, z_ceil - 0.008, 0.14, 0.14, 14, "PDT_Brass")
    b.add_cyl(uc, vc, zh + 0.056, z_ceil - 0.064, 0.022, 0.022, 10, "PDT_Brass")
    # Square Mission oak frame ring + hanging shades
    r = 0.38 if arms >= 4 else 0.24
    b.add_box(uc - r, uc + r, vc - 0.035, vc + 0.035, zh, zh + 0.05, "PDT_Oak_Dark")
    b.add_box(uc - 0.035, uc + 0.035, vc - r, vc + r, zh, zh + 0.05, "PDT_Oak_Dark")
    for i in range(arms):
        a = 2.0 * math.pi * i / arms + math.pi / 4.0
        su = uc + r * 0.85 * math.cos(a)
        sv = vc + r * 0.85 * math.sin(a)
        b.add_box(su - 0.085, su + 0.085, sv - 0.085, sv + 0.085, zh - 0.16, zh - 0.038, "PDT_Light_Warm")
        b.add_box(su - 0.095, su + 0.095, sv - 0.095, sv + 0.095, zh - 0.032, zh - 0.006, "PDT_Brass")


def add_ceiling_dome(b: UVBuilder, uc: float, vc: float, z_ceil: float, mat_glow: str = "PDT_Light_Warm"):
    """Architectural brass & frosted-glass semi-flush ceiling dome luminaire."""
    b.add_cyl(uc, vc, z_ceil - 0.045, z_ceil - 0.006, 0.24, 0.24, 16, "PDT_Brass")
    b.add_cyl(uc, vc, z_ceil - 0.145, z_ceil - 0.048, 0.16, 0.21, 16, mat_glow)


def add_bankers_lamp(b: UVBuilder, uc: float, vc: float, z0: float):
    """Classic brass & glowing emerald-green glass Library banker's lamp."""
    b.add_cyl(uc, vc, z0 + 0.002, z0 + 0.026, 0.085, 0.072, 16, "PDT_Brass")
    b.add_cyl(uc, vc, z0 + 0.028, z0 + 0.30, 0.014, 0.012, 10, "PDT_Brass")
    b.add_box(uc - 0.125, uc + 0.125, vc - 0.055, vc + 0.055, z0 + 0.302, z0 + 0.325, "PDT_Brass")
    # Classic emerald-green glass curved/beveled hood + warm bulb underneath
    b.add_box(uc - 0.145, uc + 0.145, vc - 0.085, vc + 0.085, z0 + 0.285, z0 + 0.345, "PDT_Banker_Green")
    b.add_box(uc - 0.115, uc + 0.115, vc - 0.060, vc + 0.060, z0 + 0.347, z0 + 0.375, "PDT_Banker_Green")
    b.add_box(uc - 0.09, uc + 0.09, vc - 0.04, vc + 0.04, z0 + 0.268, z0 + 0.283, "PDT_Light_Warm")


def add_rug(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float):
    """Tailored heritage burgundy woven wool rug with crisp dark-navy perimeter border (zero overlap)."""
    bw = min(0.22, 0.12 * min(u1 - u0, v1 - v0))
    # 4 outer border strips + inset burgundy woven field (all disjoint at identical z0..z0+0.012!)
    b.add_box(u0, u1, v0, v0 + bw, z0, z0 + 0.012, "PDT_Rug_Border")
    b.add_box(u0, u1, v1 - bw, v1, z0, z0 + 0.012, "PDT_Rug_Border")
    b.add_box(u0, u0 + bw, v0 + bw + 0.002, v1 - bw - 0.002, z0, z0 + 0.012, "PDT_Rug_Border")
    b.add_box(u1 - bw, u1, v0 + bw + 0.002, v1 - bw - 0.002, z0, z0 + 0.012, "PDT_Rug_Border")
    b.add_box(u0 + bw + 0.002, u1 - bw - 0.002, v0 + bw + 0.002, v1 - bw - 0.002, z0, z0 + 0.012, "PDT_Rug_Heritage")


def add_switchback_stair(b: UVBuilder, u0: float, u1: float, v0: float, v1: float,
                         z_bot: float, z_top: float, wood_tread="PDT_Oak_Dark", rail_mat="PDT_Oak_Dark",
                         soffit_mat="PDT_Plaster_Cream"):
    """Walkable 2-flight switchback staircase with TRUE continuous sloped handrails, continuous sloped stringers,
    smooth sloped ceiling soffit underneath the upper flight, and square vertical balusters (zero broken T-posts!)."""
    um = 0.5 * (u0 + u1)
    zm = 0.5 * (z_bot + z_top)
    land_v = v0 + 1.20
    # Mid-landing slab (oak top + smooth cream plaster soffit underside, cleanly inset 15mm clear of oak edges!)
    b.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, land_v, zm - 0.14, zm, wood_tread)
    b.add_box(u0 + 0.035, u1 - 0.035, v0 + 0.035, land_v - 0.015, zm - 0.175, zm - 0.146, soffit_mat)
    # West flight: North (v1) -> South (land_v), going UP z_bot -> zm
    n_steps = 8
    run_len = (v1 - land_v)
    dv = run_len / n_steps
    dz = (zm - z_bot) / n_steps
    for i in range(n_steps):
        sv1 = v1 - i * dv
        sv0 = sv1 - dv
        sz1 = z_bot + (i + 1) * dz
        b.add_box(u0 + 0.08, um - 0.08, sv0, sv1, max(z_bot, sz1 - dz - 0.04), sz1, wood_tread)
    # East flight: South (land_v) -> North (v1), going UP zm -> z_top
    for i in range(n_steps):
        sv0 = land_v + i * dv
        sv1 = sv0 + dv
        sz1 = zm + (i + 1) * dz
        b.add_box(um + 0.08, u1 - 0.08, sv0, sv1, max(zm, sz1 - dz - 0.015), sz1, wood_tread)
    # Smooth continuous sloped carriage soffit fully enclosing East upper flight underside (15mm inset clear of stringers/steps!)
    b.add_sloped_prism_v(um + 0.095, u1 - 0.095, land_v + 0.025, zm - 0.32, zm - 0.08, v1 - 0.025, z_top - 0.32, z_top - 0.08, soffit_mat)
    # Continuous sloped oak outer & center stringer skirts
    b.add_sloped_prism_v(u0 + 0.02, u0 + 0.08, v1, z_bot + 0.01, z_bot + 0.24, land_v, zm - 0.12, zm + 0.14, rail_mat)
    b.add_sloped_prism_v(um - 0.08, um - 0.02, v1, z_bot + 0.01, z_bot + 0.24, land_v, zm - 0.12, zm + 0.14, rail_mat)
    b.add_sloped_prism_v(um + 0.02, um + 0.08, land_v, zm - 0.12, zm + 0.14, v1, z_top - 0.18, z_top + 0.10, rail_mat)
    # Square oak newel posts w/ pyramid-stepped caps (offset 10mm clear of floor/landing!)
    for nu, nv, nz in (
        (um, v1 - 0.08, z_bot), (u0 + 0.06, v1 - 0.08, z_bot),
        (u0 + 0.06, land_v, zm), (um, land_v, zm), (um, v1 - 0.08, z_top),
    ):
        b.add_box(nu - 0.065, nu + 0.065, nv - 0.065, nv + 0.065, nz + 0.010, nz + 1.04, rail_mat)
        b.add_box(nu - 0.080, nu + 0.080, nv - 0.080, nv + 0.080, nz + 1.042, nz + 1.09, rail_mat)
    # TRUE CONTINUOUS SLOPED OAK HANDRAILS (zero broken horizontal T-pieces!)
    b.add_sloped_prism_v(um - 0.075, um - 0.015, v1 - 0.08, z_bot + 0.90, z_bot + 0.97, land_v, zm + 0.90, zm + 0.97, rail_mat)
    b.add_sloped_prism_v(u0 + 0.025, u0 + 0.085, v1 - 0.08, z_bot + 0.90, z_bot + 0.97, land_v, zm + 0.90, zm + 0.97, rail_mat)
    b.add_sloped_prism_v(um + 0.015, um + 0.075, land_v, zm + 0.90, zm + 0.97, v1 - 0.08, z_top + 0.90, z_top + 0.97, rail_mat)
    # Slim vertical square oak balusters rising cleanly from treads into the underside of the continuous sloped handrail!
    n_bal = 14
    for i in range(1, n_bal):
        f = i / n_bal
        sv_w = (v1 - 0.08) + f * (land_v - (v1 - 0.08))
        sz_w = z_bot + f * (zm - z_bot)
        b.add_box(um - 0.062, um - 0.028, sv_w - 0.017, sv_w + 0.017, sz_w + 0.06, sz_w + 0.902, rail_mat)
        b.add_box(u0 + 0.038, u0 + 0.072, sv_w - 0.017, sv_w + 0.017, sz_w + 0.06, sz_w + 0.902, rail_mat)
        sv_e = land_v + f * ((v1 - 0.08) - land_v)
        sz_e = zm + f * (z_top - zm)
        b.add_box(um + 0.028, um + 0.062, sv_e - 0.017, sv_e + 0.017, sz_e + 0.06, sz_e + 0.902, rail_mat)


def add_stairwell_balustrade(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, mat_name="PDT_Oak_Dark"):
    """Continuous horizontal oak safety balustrade with bottom rail, top handrail & balusters."""
    if abs(u1 - u0) >= abs(v1 - v0):  # runs along U
        vc = 0.5 * (v0 + v1)
        b.add_box(u0, u1, vc - 0.045, vc + 0.045, z0 + 0.010, z0 + 0.09, mat_name)
        b.add_box(u0, u1, vc - 0.055, vc + 0.055, z0 + 0.94, z0 + 1.01, mat_name)
        b.add_box(u0 - 0.05, u0 + 0.06, vc - 0.06, vc + 0.06, z0 + 0.010, z0 + 1.05, mat_name)
        b.add_box(u1 - 0.06, u1 + 0.05, vc - 0.06, vc + 0.06, z0 + 0.010, z0 + 1.05, mat_name)
        n_b = max(3, int(abs(u1 - u0) / 0.16))
        for i in range(1, n_b):
            bu = u0 + i * (u1 - u0) / n_b
            b.add_box(bu - 0.017, bu + 0.017, vc - 0.017, vc + 0.017, z0 + 0.092, z0 + 0.938, mat_name)
    else:  # runs along V
        uc = 0.5 * (u0 + u1)
        b.add_box(uc - 0.045, uc + 0.045, v0, v1, z0 + 0.010, z0 + 0.09, mat_name)
        b.add_box(uc - 0.055, uc + 0.055, v0, v1, z0 + 0.94, z0 + 1.01, mat_name)
        b.add_box(uc - 0.06, uc + 0.06, v0 - 0.05, v0 + 0.06, z0 + 0.010, z0 + 1.05, mat_name)
        b.add_box(uc - 0.06, uc + 0.06, v1 - 0.06, v1 + 0.05, z0 + 0.010, z0 + 1.05, mat_name)
        n_b = max(3, int(abs(v1 - v0) / 0.16))
        for i in range(1, n_b):
            bv = v0 + i * (v1 - v0) / n_b
            b.add_box(uc - 0.017, uc + 0.017, bv - 0.017, bv + 0.017, z0 + 0.092, z0 + 0.938, mat_name)


def add_cased_door_u(b: UVBuilder, du0: float, du1: float, v0: float, v1: float, z0: float, z1: float,
                     swing_dir: float = 1.0, casing_mat="PDT_Enamel_White", door_mat="PDT_Oak_Medium"):
    """White enamel cased corridor doorway with projecting architrave trim + slightly ajar paneled oak door & brass handle."""
    # Inset jambs & head strictly inside punched opening (6mm clear of plaster faces)
    b.add_box(du0 + 0.006, du0 + 0.052, v0 - 0.012, v1 + 0.012, z0 + 0.006, z1 - 0.006, casing_mat)
    b.add_box(du1 - 0.052, du1 - 0.006, v0 - 0.012, v1 + 0.012, z0 + 0.006, z1 - 0.006, casing_mat)
    b.add_box(du0 + 0.006, du1 - 0.006, v0 - 0.012, v1 + 0.012, z1 - 0.052, z1 - 0.006, casing_mat)
    # Projecting corridor-side architrave casing trim
    vc_face = (v0 - 0.022, v0 - 0.004) if swing_dir > 0 else (v1 + 0.004, v1 + 0.022)
    b.add_box(du0 - 0.055, du0 + 0.050, vc_face[0], vc_face[1], z0 + 0.006, z1 + 0.055, casing_mat)
    b.add_box(du1 - 0.050, du1 + 0.055, vc_face[0], vc_face[1], z0 + 0.006, z1 + 0.055, casing_mat)
    b.add_box(du0 - 0.055, du1 + 0.055, vc_face[0], vc_face[1], z1 - 0.045, z1 + 0.055, casing_mat)
    # Paneled oak bedroom door standing cleanly ajar (~55 deg into suite so rooms stay visibly open!)
    dw = (du1 - du0) - 0.12
    dh = (z1 - z0) - 0.07
    hinge_u = du0 + 0.06
    hinge_v = v1 if swing_dir > 0 else v0
    ang = math.radians(58.0 * swing_dir)
    ca, sa = math.cos(ang), math.sin(ang)
    t_d = 0.042
    pts = [
        (hinge_u, hinge_v),
        (hinge_u + dw * ca, hinge_v + dw * sa),
        (hinge_u + dw * ca - t_d * sa, hinge_v + dw * sa + t_d * ca),
        (hinge_u - t_d * sa, hinge_v + t_d * ca),
    ]
    b.add_prism(pts, z0 + 0.012, z0 + 0.012 + dh, door_mat)
    # Brass lever handle near latch edge
    hu = hinge_u + (dw - 0.10) * ca
    hv = hinge_v + (dw - 0.10) * sa
    b.add_cyl(hu, hv, z0 + 0.94, z0 + 1.00, 0.032, 0.032, 10, "PDT_Brass")


def add_student_bedroom(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float,
                        head_side: str = "E", desk_side: str = "W", z_ceil: float | None = None,
                        g_b: UVBuilder | None = None):
    """Richly furnished brotherhood study/bedroom suite (collision-free, baseboards, area rug, soft pillows & draped bedding,
    4-drawer dresser w/ brass pulls, study desk w/ lamp & books, wall art, and ceiling dome luminaire!)."""
    uc = 0.5 * (u0 + u1)
    vc = 0.5 * (v0 + v1)
    v_span = v1 - v0
    if z_ceil is not None:
        add_ceiling_dome(b, uc, vc, z_ceil, "PDT_Light_Warm")
        # Decorative brass finial cap below dome
        b.add_cyl(uc, vc, z_ceil - 0.17, z_ceil - 0.146, 0.025, 0.015, 10, "PDT_Brass")

    # Crisp white enamel baseboards along East & West interior walls (1910 Scroll exact spec!)
    b.add_box(u0 + 0.004, u0 + 0.026, v0 + 0.04, v1 - 0.04, z0 + 0.004, z0 + 0.135, "PDT_Enamel_White")
    b.add_box(u1 - 0.026, u1 - 0.004, v0 + 0.04, v1 - 0.04, z0 + 0.004, z0 + 0.135, "PDT_Enamel_White")

    if v_span >= 3.60:
        # Deep room (Main North suites & West Wing suites): bed N-S along one side wall, desk opposite + dresser + rug!
        bv0, bv1 = vc - 1.08, vc + 0.98
        if head_side == "E":
            bu0, bu1 = u1 - 1.14, u1 - 0.08
            # Bedside oak nightstand w/ glowing brass lamp south of bed
            b.add_box(u1 - 0.62, u1 - 0.08, bv0 - 0.58, bv0 - 0.08, z0 + 0.004, z0 + 0.58, "PDT_Oak_Medium")
            b.add_box(u1 - 0.635, u1 - 0.622, bv0 - 0.52, bv0 - 0.14, z0 + 0.34, z0 + 0.52, "PDT_Oak_Dark")
            b.add_cyl(u1 - 0.35, bv0 - 0.33, z0 + 0.584, z0 + 0.78, 0.06, 0.025, 12, "PDT_Brass")
            b.add_cyl(u1 - 0.35, bv0 - 0.33, z0 + 0.782, z0 + 0.96, 0.135, 0.095, 14, "PDT_Light_Warm")
            # 4-Drawer Oak Dresser w/ brass pulls cleanly north of bed (away from window!)
            if v1 - bv1 >= 1.15:
                dr_v0, dr_v1 = bv1 + 0.22, min(v1 - 0.22, bv1 + 1.08)
                b.add_box(u1 - 0.56, u1 - 0.06, dr_v0, dr_v1, z0 + 0.004, z0 + 0.96, "PDT_Oak_Medium")
                for dz in (0.14, 0.34, 0.54, 0.74):
                    b.add_box(u1 - 0.578, u1 - 0.562, dr_v0 + 0.06, dr_v1 - 0.06, z0 + dz, z0 + dz + 0.16, "PDT_Oak_Dark")
                    b.add_cyl(u1 - 0.59, 0.5 * (dr_v0 + dr_v1), z0 + dz + 0.06, z0 + dz + 0.10, 0.016, 0.016, 8, "PDT_Brass")
            # Woven bedside area rug cleanly in open aisle clear of desk & chair!
            rg_u0 = max(u0 + 1.28, bu0 - 0.82)
            if bu0 - rg_u0 >= 0.48:
                add_rug(b, rg_u0, bu0 - 0.06, bv0 + 0.12, bv1 - 0.12, z0 + 0.002)
            # Framed heritage artwork mounted cleanly on East wall above bed!
            if g_b is not None:
                add_framed_graphic(g_b, u1 - 0.07, u1 - 0.03, vc - 0.55, vc + 0.45, z0 + 1.48, z0 + 2.18, "W", "PDT_Graphic_Composite", "PDT_Oak_Dark")
        else:
            bu0, bu1 = u0 + 0.08, u0 + 1.14
            b.add_box(u0 + 0.08, u0 + 0.62, bv0 - 0.58, bv0 - 0.08, z0 + 0.004, z0 + 0.58, "PDT_Oak_Medium")
            b.add_box(u0 + 0.622, u0 + 0.635, bv0 - 0.52, bv0 - 0.14, z0 + 0.34, z0 + 0.52, "PDT_Oak_Dark")
            b.add_cyl(u0 + 0.35, bv0 - 0.33, z0 + 0.584, z0 + 0.78, 0.06, 0.025, 12, "PDT_Brass")
            b.add_cyl(u0 + 0.35, bv0 - 0.33, z0 + 0.782, z0 + 0.96, 0.135, 0.095, 14, "PDT_Light_Warm")
            if v1 - bv1 >= 1.15:
                dr_v0, dr_v1 = bv1 + 0.22, min(v1 - 0.22, bv1 + 1.08)
                b.add_box(u0 + 0.06, u0 + 0.56, dr_v0, dr_v1, z0 + 0.004, z0 + 0.96, "PDT_Oak_Medium")
                for dz in (0.14, 0.34, 0.54, 0.74):
                    b.add_box(u0 + 0.562, u0 + 0.578, dr_v0 + 0.06, dr_v1 - 0.06, z0 + dz, z0 + dz + 0.16, "PDT_Oak_Dark")
                    b.add_cyl(u0 + 0.59, 0.5 * (dr_v0 + dr_v1), z0 + dz + 0.06, z0 + dz + 0.10, 0.016, 0.016, 8, "PDT_Brass")
            rg_u1 = min(u1 - 1.28, bu1 + 0.82)
            if rg_u1 - bu1 >= 0.48:
                add_rug(b, bu1 + 0.06, rg_u1, bv0 + 0.12, bv1 - 0.12, z0 + 0.002)
            if g_b is not None:
                add_framed_graphic(g_b, u0 + 0.03, u0 + 0.07, vc - 0.55, vc + 0.45, z0 + 1.48, z0 + 2.18, "E", "PDT_Graphic_Composite", "PDT_Oak_Dark")
        # Headboard at South end (bv0), footboard at North end (bv1)
        b.add_box(bu0, bu1, bv0, bv0 + 0.07, z0 + 0.004, z0 + 1.05, "PDT_Oak_Medium")
        b.add_box(bu0, bu1, bv1 - 0.06, bv1, z0 + 0.004, z0 + 0.64, "PDT_Oak_Medium")
        b.add_box(bu0 + 0.02, bu1 - 0.02, bv0 + 0.07, bv1 - 0.06, z0 + 0.18, z0 + 0.34, "PDT_Oak_Medium")
        # Mattress + draped azure duvet wrapping cleanly over side edges (>=12mm clear of oak frame & footboard!) + soft pillows!
        b.add_box(bu0 + 0.04, bu1 - 0.04, bv0 + 0.08, bv1 - 0.07, z0 + 0.345, z0 + 0.54, "PDT_Bedding_White")
        b.add_box(bu0 + 0.006, bu1 - 0.006, bv0 + 0.60, bv1 - 0.076, z0 + 0.455, z0 + 0.575, "PDT_Fabric_Azure")
        b.add_box(bu0 + 0.028, bu1 - 0.028, bv0 + 0.54, bv0 + 0.72, z0 + 0.577, z0 + 0.602, "PDT_Bedding_White")
        # Smooth curved plump pillows (soft ellipsoids — zero stepped bricks!)
        for pi_uc in (bu0 + 0.30, bu1 - 0.30):
            b.add_ellipsoid(pi_uc, bv0 + 0.30, z0 + 0.605, 0.22, 0.17, 0.072, "PDT_Bedding_White", 16, 10)
    else:
        # Wide shallow room (Main SE suite, 6.82m x 2.52m): bed E-W at one end, desk at far opposite end!
        if head_side == "E":
            bu0, bu1 = u1 - 2.10, u1 - 0.12
            bv0, bv1 = vc - 0.52, vc + 0.52
            b.add_box(bu1 - 0.07, bu1, bv0, bv1, z0 + 0.004, z0 + 1.05, "PDT_Oak_Medium")
            b.add_box(bu0, bu0 + 0.06, bv0, bv1, z0 + 0.004, z0 + 0.65, "PDT_Oak_Medium")
            b.add_box(bu0 + 0.06, bu1 - 0.07, bv0 + 0.02, bv1 - 0.02, z0 + 0.18, z0 + 0.34, "PDT_Oak_Medium")
            b.add_box(bu0 + 0.07, bu1 - 0.08, bv0 + 0.04, bv1 - 0.04, z0 + 0.345, z0 + 0.54, "PDT_Bedding_White")
            b.add_box(bu0 + 0.076, bu0 + 1.42, bv0 + 0.006, bv1 - 0.006, z0 + 0.455, z0 + 0.575, "PDT_Fabric_Azure")
            b.add_ellipsoid(bu1 - 0.30, vc, z0 + 0.605, 0.17, 0.34, 0.072, "PDT_Bedding_White", 16, 10)
        else:
            bu0, bu1 = u0 + 0.12, u0 + 2.10
            bv0, bv1 = vc - 0.52, vc + 0.52
            b.add_box(bu0, bu0 + 0.07, bv0, bv1, z0 + 0.004, z0 + 1.05, "PDT_Oak_Medium")
            b.add_box(bu1 - 0.06, bu1, bv0, bv1, z0 + 0.004, z0 + 0.65, "PDT_Oak_Medium")
            b.add_box(bu0 + 0.07, bu1 - 0.06, bv0 + 0.02, bv1 - 0.02, z0 + 0.18, z0 + 0.34, "PDT_Oak_Medium")
            b.add_box(bu0 + 0.08, bu1 - 0.07, bv0 + 0.04, bv1 - 0.04, z0 + 0.345, z0 + 0.54, "PDT_Bedding_White")
            b.add_box(bu1 - 1.42, bu1 - 0.076, bv0 + 0.006, bv1 - 0.006, z0 + 0.455, z0 + 0.575, "PDT_Fabric_Azure")
            b.add_ellipsoid(bu0 + 0.30, vc, z0 + 0.605, 0.17, 0.34, 0.072, "PDT_Bedding_White", 16, 10)

    # Study desk + chair + brass desk lamp + stacked textbooks on opposite wall!
    desk_vc = vc + (0.25 if v_span >= 3.60 else 0.0)
    if desk_side == "W":
        du0, du1 = u0 + 0.08, u0 + 0.70
        dv0, dv1 = desk_vc - 0.65, desk_vc + 0.65
        b.add_box(du0, du1, dv0, dv1, z0 + 0.72, z0 + 0.76, "PDT_Oak_Medium")
        b.add_box(du0 + 0.02, du1 - 0.02, dv0 + 0.02, dv0 + 0.36, z0 + 0.004, z0 + 0.718, "PDT_Oak_Medium")
        b.add_box(du0 + 0.02, du1 - 0.02, dv1 - 0.07, dv1 - 0.02, z0 + 0.004, z0 + 0.718, "PDT_Oak_Medium")
        # Laptop, glowing brass desk lamp & stacked study books
        b.add_box(du0 + 0.16, du0 + 0.44, desk_vc - 0.18, desk_vc + 0.18, z0 + 0.764, z0 + 0.785, "PDT_Metal_Dark")
        b.add_box(du0 + 0.14, du0 + 0.17, desk_vc - 0.18, desk_vc + 0.18, z0 + 0.785, z0 + 1.02, "PDT_Metal_Dark")
        b.add_cyl(du0 + 0.22, dv1 - 0.20, z0 + 0.764, z0 + 0.786, 0.065, 0.055, 12, "PDT_Brass")
        b.add_cyl(du0 + 0.22, dv1 - 0.20, z0 + 0.788, z0 + 1.04, 0.012, 0.010, 8, "PDT_Brass")
        b.add_cyl(du0 + 0.22, dv1 - 0.20, z0 + 1.042, z0 + 1.15, 0.095, 0.060, 12, "PDT_Banker_Green")
        b.add_box(du0 + 0.14, du0 + 0.42, dv0 + 0.10, dv0 + 0.34, z0 + 0.764, z0 + 0.805, "PDT_Book_1")
        b.add_box(du0 + 0.16, du0 + 0.40, dv0 + 0.12, dv0 + 0.32, z0 + 0.807, z0 + 0.840, "PDT_Book_0")
        add_mission_chair(b, du1 + 0.32, desk_vc, z0, 90.0, wood_mat="PDT_Oak_Medium", seat_mat="PDT_Fabric_Azure")
    else:
        du0, du1 = u1 - 0.70, u1 - 0.08
        dv0, dv1 = desk_vc - 0.65, desk_vc + 0.65
        b.add_box(du0, du1, dv0, dv1, z0 + 0.72, z0 + 0.76, "PDT_Oak_Medium")
        b.add_box(du0 + 0.02, du1 - 0.02, dv0 + 0.02, dv0 + 0.36, z0 + 0.004, z0 + 0.718, "PDT_Oak_Medium")
        b.add_box(du0 + 0.02, du1 - 0.02, dv1 - 0.07, dv1 - 0.02, z0 + 0.004, z0 + 0.718, "PDT_Oak_Medium")
        b.add_box(du1 - 0.44, du1 - 0.16, desk_vc - 0.18, desk_vc + 0.18, z0 + 0.764, z0 + 0.785, "PDT_Metal_Dark")
        b.add_box(du1 - 0.17, du1 - 0.14, desk_vc - 0.18, desk_vc + 0.18, z0 + 0.785, z0 + 1.02, "PDT_Metal_Dark")
        b.add_cyl(du1 - 0.22, dv1 - 0.20, z0 + 0.764, z0 + 0.786, 0.065, 0.055, 12, "PDT_Brass")
        b.add_cyl(du1 - 0.22, dv1 - 0.20, z0 + 0.788, z0 + 1.04, 0.012, 0.010, 8, "PDT_Brass")
        b.add_cyl(du1 - 0.22, dv1 - 0.20, z0 + 1.042, z0 + 1.15, 0.095, 0.060, 12, "PDT_Banker_Green")
        b.add_box(du1 - 0.42, du1 - 0.14, dv0 + 0.10, dv0 + 0.34, z0 + 0.764, z0 + 0.805, "PDT_Book_1")
        b.add_box(du1 - 0.40, du1 - 0.16, dv0 + 0.12, dv0 + 0.32, z0 + 0.807, z0 + 0.840, "PDT_Book_0")
        add_mission_chair(b, du0 - 0.32, desk_vc, z0, -90.0, wood_mat="PDT_Oak_Medium", seat_mat="PDT_Fabric_Azure")


def add_marble_bathroom(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z_ceil: float):
    """White Enamel & Veined Carrara Marble Multi-Fixture Chapter Bathroom with REAL recessed porcelain sink basins,
    chrome drains, curved gooseneck faucets, recessed cabinet doors w/ brass pulls & toe-kick!"""
    # Ceramic tile floor overlay (+8mm above subfloor)
    b.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.004, z0 + 0.016, "PDT_Tile_Bath")
    # Veined white marble wainscot along West & East walls
    b.add_box(u0 + 0.01, u0 + 0.04, v0 + 0.04, v1 - 0.04, z0 + 0.02, z0 + 1.45, "PDT_Marble_White")
    b.add_box(u1 - 0.04, u1 - 0.01, v0 + 0.04, v1 - 0.04, z0 + 0.02, z0 + 1.45, "PDT_Marble_White")
    # Detailed Double Marble Vanity Cabinet along West wall (recessed toe-kick + 4 framed cabinet doors + brass pulls!)
    van_v0, van_v1 = v0 + 0.30, min(v1 - 0.30, v0 + 2.50)
    # Recessed dark toe-kick plinth
    b.add_box(u0 + 0.05, u0 + 0.54, van_v0 + 0.02, van_v1 - 0.02, z0 + 0.018, z0 + 0.11, "PDT_Cove_Dark")
    # Main white enamel vanity cabinet carcass (stops cleanly below recessed sink basin depth z0+0.68!)
    b.add_box(u0 + 0.05, u0 + 0.62, van_v0, van_v1, z0 + 0.112, z0 + 0.66, "PDT_Enamel_White")
    # Front/side upper apron framing around recessed sink basins (z0+0.662..z0+0.80)
    b.add_box(u0 + 0.56, u0 + 0.62, van_v0, van_v1, z0 + 0.662, z0 + 0.80, "PDT_Enamel_White")
    b.add_box(u0 + 0.05, u0 + 0.14, van_v0, van_v1, z0 + 0.662, z0 + 0.80, "PDT_Enamel_White")
    b.add_box(u0 + 0.142, u0 + 0.558, van_v0, van_v0 + 0.08, z0 + 0.662, z0 + 0.80, "PDT_Enamel_White")
    b.add_box(u0 + 0.142, u0 + 0.558, van_v1 - 0.08, van_v1, z0 + 0.662, z0 + 0.80, "PDT_Enamel_White")
    # 4 Articulated Raised-Panel Cabinet Doors + Brass Pulls on front face (+u)!
    door_span = (van_v1 - van_v0 - 0.12) / 4.0
    for di in range(4):
        dv0 = van_v0 + 0.06 + di * door_span + 0.015
        dv1 = dv0 + door_span - 0.030
        b.add_box(u0 + 0.622, u0 + 0.642, dv0, dv1, z0 + 0.15, z0 + 0.74, "PDT_Enamel_White")
        b.add_box(u0 + 0.644, u0 + 0.654, dv0 + 0.05, dv1 - 0.05, z0 + 0.21, z0 + 0.68, "PDT_Plaster_Cream")
        # Brass vertical handle pull
        pv = (dv1 - 0.05) if (di % 2 == 0) else (dv0 + 0.05)
        b.add_box(u0 + 0.644, u0 + 0.672, pv - 0.010, pv + 0.010, z0 + 0.54, z0 + 0.66, "PDT_Brass")
    # Carved Veined Marble Countertop with TWO REAL RECESSED PORCELAIN SINK CUTOUTS!
    s1, s2 = van_v0 + 0.55, van_v1 - 0.55
    sr_v = 0.23
    su0, su1 = u0 + 0.16, u0 + 0.52
    # Back & front continuous marble strips around sink openings
    b.add_box(u0 + 0.04, su0 - 0.002, van_v0 - 0.02, van_v1 + 0.02, z0 + 0.802, z0 + 0.86, "PDT_Marble_White")
    b.add_box(su1 + 0.002, u0 + 0.66, van_v0 - 0.02, van_v1 + 0.02, z0 + 0.802, z0 + 0.86, "PDT_Marble_White")
    # Left, center, and right marble bridges between & outside the two sink cutouts
    for mv0, mv1 in ((van_v0 - 0.02, s1 - sr_v), (s1 + sr_v, s2 - sr_v), (s2 + sr_v, van_v1 + 0.02)):
        b.add_box(su0, su1, mv0, mv1, z0 + 0.802, z0 + 0.86, "PDT_Marble_White")
    # Marble backsplash strip along West wall
    b.add_box(u0 + 0.042, u0 + 0.072, van_v0 - 0.02, van_v1 + 0.02, z0 + 0.862, z0 + 0.98, "PDT_Marble_White")
    for sv in (s1, s2):
        # True recessed porcelain sink basin walls & basin floor (0.14m deep!) + chrome drain disc!
        b.add_box(su0 + 0.004, su1 - 0.004, sv - sr_v + 0.004, sv + sr_v - 0.004, z0 + 0.68, z0 + 0.71, "PDT_Enamel_White")
        b.add_box(su0 + 0.004, su0 + 0.026, sv - sr_v + 0.004, sv + sr_v - 0.004, z0 + 0.712, z0 + 0.858, "PDT_Enamel_White")
        b.add_box(su1 - 0.026, su1 - 0.004, sv - sr_v + 0.004, sv + sr_v - 0.004, z0 + 0.712, z0 + 0.858, "PDT_Enamel_White")
        b.add_box(su0 + 0.028, su1 - 0.028, sv - sr_v + 0.004, sv - sr_v + 0.026, z0 + 0.712, z0 + 0.858, "PDT_Enamel_White")
        b.add_box(su0 + 0.028, su1 - 0.028, sv + sr_v - 0.026, sv + sr_v - 0.004, z0 + 0.712, z0 + 0.858, "PDT_Enamel_White")
        b.add_cyl(0.5 * (su0 + su1), sv, z0 + 0.712, z0 + 0.720, 0.032, 0.032, 16, "PDT_Metal_Dark")
        # Curved Gooseneck Chrome Faucet + Hot/Cold Lever Handles!
        b.add_cyl(u0 + 0.11, sv, z0 + 0.862, z0 + 1.03, 0.016, 0.014, 12, "PDT_Stainless")
        b.add_box(u0 + 0.10, u0 + 0.25, sv - 0.014, sv + 0.014, z0 + 1.02, z0 + 1.046, "PDT_Stainless")
        b.add_cyl(u0 + 0.24, sv, z0 + 0.96, z0 + 1.022, 0.012, 0.014, 12, "PDT_Stainless")
        for hv in (sv - 0.10, sv + 0.10):
            b.add_cyl(u0 + 0.11, hv, z0 + 0.862, z0 + 0.91, 0.018, 0.014, 10, "PDT_Stainless")
        # Framed mirror on West wall + warm brass vanity sconce above!
        b.add_box(u0 + 0.045, u0 + 0.075, sv - 0.36, sv + 0.36, z0 + 1.15, z0 + 2.02, "PDT_Enamel_White")
        b.add_box(u0 + 0.076, u0 + 0.088, sv - 0.31, sv + 0.31, z0 + 1.20, z0 + 1.97, "PDT_Mirror")
        b.add_box(u0 + 0.045, u0 + 0.10, sv - 0.24, sv + 0.24, z0 + 2.10, z0 + 2.18, "PDT_Brass")
        b.add_box(u0 + 0.102, u0 + 0.15, sv - 0.20, sv + 0.20, z0 + 2.10, z0 + 2.18, "PDT_Light_Warm")
    # 2 Marble Toilet Stalls & 1 Tiled Shower Enclosure along East wall
    st_span = (v1 - v0 - 0.40) / 3.0
    for idx in range(3):
        sv0 = v0 + 0.20 + idx * st_span
        sv1 = sv0 + st_span - 0.08
        if idx > 0:
            b.add_box(u1 - 1.28, u1 - 0.05, sv0 - 0.06, sv0 - 0.02, z0 + 0.22, z0 + 1.98, "PDT_Marble_White")
        if idx < 2:  # Toilet stall
            b.add_box(u1 - 1.28, u1 - 1.24, sv0, sv1 - 0.18, z0 + 0.22, z0 + 1.98, "PDT_Enamel_White")
            sm = 0.5 * (sv0 + sv1)
            b.add_box(u1 - 0.28, u1 - 0.06, sm - 0.22, sm + 0.22, z0 + 0.38, z0 + 0.86, "PDT_Enamel_White")
            b.add_cyl(u1 - 0.44, sm, z0 + 0.018, z0 + 0.42, 0.18, 0.20, 16, "PDT_Enamel_White")
        else:  # Shower stall with stainless showerhead
            b.add_box(u1 - 1.28, u1 - 1.24, sv0, sv1, z0 + 0.018, z0 + 0.16, "PDT_Marble_White")
            b.add_cyl(u1 - 0.12, 0.5 * (sv0 + sv1), z0 + 1.98, z0 + 2.08, 0.05, 0.07, 14, "PDT_Stainless")
    # Ceiling luminaire
    b.add_box(0.5 * (u0 + u1) - 0.30, 0.5 * (u0 + u1) + 0.30, 0.5 * (v0 + v1) - 0.30, 0.5 * (v0 + v1) + 0.30,
              z_ceil - 0.06, z_ceil - 0.005, "PDT_Light_Cool")


def add_framed_graphic(b: UVBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                       facing: str, img_mat: str, frame_mat="PDT_Oak_Dark"):
    """Wood-framed upright UV-mapped plaque/banner/composite mounted cleanly off wall (zero overlap!)."""
    b.add_box(u0, u1, v0, v1, z0, z1, frame_mat)
    pad = 0.055
    if facing == "N":
        q = [(u1 - pad, v1 + 0.010, z0 + pad), (u0 + pad, v1 + 0.010, z0 + pad),
             (u0 + pad, v1 + 0.010, z1 - pad), (u1 - pad, v1 + 0.010, z1 - pad)]
    elif facing == "S":
        q = [(u0 + pad, v0 - 0.010, z0 + pad), (u1 - pad, v0 - 0.010, z0 + pad),
             (u1 - pad, v0 - 0.010, z1 - pad), (u0 + pad, v0 - 0.010, z1 - pad)]
    elif facing == "W":
        q = [(u0 - 0.010, v1 - pad, z0 + pad), (u0 - 0.010, v0 + pad, z0 + pad),
             (u0 - 0.010, v0 + pad, z1 - pad), (u0 - 0.010, v1 - pad, z1 - pad)]
    else:  # "E"
        q = [(u1 + 0.010, v0 + pad, z0 + pad), (u1 + 0.010, v1 - pad, z0 + pad),
             (u1 + 0.010, v1 - pad, z1 - pad), (u1 + 0.010, v0 + pad, z1 - pad)]
    b.add_quad_uv(q[0], q[1], q[2], q[3], img_mat)


# ---------------------------------------------------------------------------
# Complete Walkable Multi-Floor Interior Builder (F1, F2, F3 across Main + West Wings)
# ---------------------------------------------------------------------------
def build_interior(b: UVBuilder, g_b: UVBuilder, lights_coll: bpy.types.Collection, root_empty: bpy.types.Object):
    """Build all 3 complete walkable floors with authentic 1910 Scroll + modern chapter-house spaces."""
    # Native fixture-matched architectural luminaire emitter (invisible to camera, glossy, and transmission!)
    def add_fixture_light(name: str, u: float, v: float, z: float, sx: float, sy: float, energy: float, color=(1.0, 0.90, 0.76)):
        ld = bpy.data.lights.new(name + "_Data", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = to_world(u, v, z)
        lo.rotation_euler = (0.0, 0.0, ANG_RAD)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lights_coll.objects.link(lo)
        lo.parent = root_empty

    # =========================================================================
    # FLOOR SLABS & CEILINGS (with clean stairwell cutouts!)
    # =========================================================================
    # Main House F1 hardwood floor deck (Z = ZM_F1..ZM_F1+0.015), F2 floor/F1 ceiling, F3 floor/F2 ceiling, Attic ceiling
    m_in_u0, m_in_u1 = U_MAIN_W + T_EXT + 0.006, U_MAIN_E - T_EXT - 0.006
    m_in_v0, m_in_v1 = V_MAIN_S + T_EXT + 0.006, V_MAIN_N - T_EXT - 0.006
    st_u0, st_u1 = U_STAIR_W + T_EXT + 0.006, U_STAIR_E - T_EXT - 0.006
    st_v0 = V_STAIR_S + T_EXT + 0.006

    # Grand Stairwell opening in F2 & F3 slabs: u=7.90..12.90, v=-6.90..-3.00
    sw_u0, sw_u1, sw_v0, sw_v1 = 7.90, 12.90, -6.90, -2.90

    # F1 Main House Floor & Staircase Bay Floor
    b.add_box(m_in_u0, m_in_u1, m_in_v0, m_in_v1, ZM_F1 + 0.004, ZM_F1 + 0.022, "PDT_Floor_Hardwood")
    b.add_box(st_u0, st_u1, st_v0, m_in_v0 - 0.002, ZM_F1 + 0.004, ZM_F1 + 0.022, "PDT_Floor_Hardwood")
    # F1 Rear 2-Story Wing Floor (service vestibule/pantry, cleanly clear of South staircase wall & door!)
    b.add_box(U_REAR_W + T_EXT + 0.012, U_REAR_E - T_EXT - 0.012, V_REAR_S + T_EXT + 0.012, V_STAIR_S - 0.012, 0.306, 0.318, "PDT_Tile_Kitchen")
    # 2 interior oak steps from Rear Wing (0.32) up to Main Staircase hall (0.55)
    b.add_box(9.20, 11.60, V_STAIR_S + 0.012, V_STAIR_S + 0.35, 0.324, 0.44, "PDT_Oak_Dark")

    # Main House F2 Floor/F1 Ceiling, F3 Floor/F2 Ceiling, Attic Ceiling (leaving Grand Stairwell clear!)
    for z_ceil, z_flr in ((ZM_C1, ZM_F2), (ZM_C2, ZM_F3)):
        # Ceiling plane (bottom) + Hardwood floor (top), split around stairwell opening (sw_u0..sw_u1, sw_v0..sw_v1)
        # North main strip (v = sw_v1..m_in_v1)
        b.add_box(m_in_u0, m_in_u1, sw_v1, m_in_v1, z_ceil, z_ceil + 0.04, "PDT_Ceiling_White")
        b.add_box(m_in_u0, m_in_u1, sw_v1, m_in_v1, z_ceil + 0.042, z_flr, "PDT_Floor_Hardwood")
        # South-West strip (u = m_in_u0..sw_u0, v = m_in_v0..sw_v1)
        b.add_box(m_in_u0, sw_u0, m_in_v0, sw_v1 - 0.002, z_ceil, z_ceil + 0.04, "PDT_Ceiling_White")
        b.add_box(m_in_u0, sw_u0, m_in_v0, sw_v1 - 0.002, z_ceil + 0.042, z_flr, "PDT_Floor_Hardwood")
        # South-East strip (u = sw_u1..m_in_u1, v = m_in_v0..sw_v1)
        b.add_box(sw_u1, m_in_u1, m_in_v0, sw_v1 - 0.002, z_ceil, z_ceil + 0.04, "PDT_Ceiling_White")
        b.add_box(sw_u1, m_in_u1, m_in_v0, sw_v1 - 0.002, z_ceil + 0.042, z_flr, "PDT_Floor_Hardwood")
        # Staircase bay side pockets flanking stairwell (u = st_u0..sw_u0 and sw_u1..st_u1, v = st_v0..m_in_v0)
        b.add_box(st_u0, sw_u0, st_v0, m_in_v0 - 0.002, z_ceil, z_ceil + 0.04, "PDT_Ceiling_White")
        b.add_box(st_u0, sw_u0, st_v0, m_in_v0 - 0.002, z_ceil + 0.042, z_flr, "PDT_Floor_Hardwood")
        b.add_box(sw_u1, st_u1, st_v0, m_in_v0 - 0.002, z_ceil, z_ceil + 0.04, "PDT_Ceiling_White")
        b.add_box(sw_u1, st_u1, st_v0, m_in_v0 - 0.002, z_ceil + 0.042, z_flr, "PDT_Floor_Hardwood")
    # F3 Ceiling (full solid ceiling under roof)
    b.add_box(m_in_u0, m_in_u1, m_in_v0, m_in_v1, ZM_C3, ZM_C3 + 0.10, "PDT_Ceiling_White")
    b.add_box(st_u0, st_u1, st_v0, m_in_v0 - 0.002, ZM_C3, ZM_C3 + 0.10, "PDT_Ceiling_White")
    # Rear Wing F2 slab & ceiling (cleanly bounded strictly inside Rear Wing interior!)
    b.add_box(U_REAR_W + T_EXT + 0.012, U_REAR_E - T_EXT - 0.012, V_REAR_S + T_EXT + 0.012, V_STAIR_S - 0.012, ZM_C1, ZM_F2, "PDT_Floor_Hardwood")
    b.add_box(U_REAR_W + T_EXT + 0.012, U_REAR_E - T_EXT - 0.012, V_REAR_S + T_EXT + 0.012, V_STAIR_S - 0.012, 6.85, 6.95, "PDT_Ceiling_White")

    # West Wing Floor Slabs & Ceilings (leaving NW Stair Tower shaft open!)
    w_in_u0, w_in_u1 = U_WEST_W + T_EXT + 0.006, U_MAIN_W + T_EXT - 0.006
    w_in_v0, w_in_v1 = V_WEST_S + T_EXT + 0.006, V_WEST_N - T_EXT - 0.006
    # West Wing F1 Floor: Dining/Chapter/Rec Hardwood + Commercial Kitchen Quarry Tile (u=-10.1..0.30, v=-1.75..2.30)
    b.add_box(w_in_u0, -10.15, w_in_v0, w_in_v1, ZW_F1 + 0.004, ZW_F1 + 0.022, "PDT_Floor_Hardwood")
    b.add_box(-10.14, w_in_u1, w_in_v0, -1.78, ZW_F1 + 0.004, ZW_F1 + 0.022, "PDT_Floor_Hardwood")
    b.add_box(-10.14, w_in_u1, -1.77, w_in_v1, ZW_F1 + 0.004, ZW_F1 + 0.022, "PDT_Tile_Kitchen")
    # NW Stair Tower F1 floor
    b.add_box(U_TOW_W + T_EXT + 0.006, U_TOW_E - T_EXT - 0.006, V_WEST_N - T_EXT, V_TOW_N - T_EXT - 0.006, ZW_F1 + 0.004, ZW_F1 + 0.022, "PDT_Floor_Hardwood")
    # West Wing F2 & F3 Floor Slabs + F3 Ceiling
    for z_ceil, z_flr in ((ZW_C1, ZW_F2), (ZW_C2, ZW_F3)):
        b.add_box(w_in_u0, w_in_u1, w_in_v0, w_in_v1, z_ceil, z_ceil + 0.04, "PDT_Ceiling_White")
        b.add_box(w_in_u0, w_in_u1, w_in_v0, w_in_v1, z_ceil + 0.042, z_flr, "PDT_Floor_Hardwood")
    b.add_box(w_in_u0, w_in_u1, w_in_v0, w_in_v1, ZW_C3, ZW_C3 + 0.10, "PDT_Ceiling_White")

    # =========================================================================
    # CONTINUOUS WALKABLE STAIRCASES (Grand Switchback Stair + NW Tower Stair!)
    # =========================================================================
    # 1. Monumental Grand Switchback Oak Staircase in Main House South Staircase Bay (F1 -> F2 -> F3)
    add_switchback_stair(b, sw_u0 + 0.10, sw_u1 - 0.10, st_v0 + 0.15, sw_v1 - 0.05, ZM_F1 + 0.022, ZM_F2, "PDT_Oak_Dark", "PDT_Oak_Dark", "PDT_Plaster_Cream")
    add_switchback_stair(b, sw_u0 + 0.10, sw_u1 - 0.10, st_v0 + 0.15, sw_v1 - 0.05, ZM_F2 + 0.004, ZM_F3, "PDT_Oak_Dark", "PDT_Oak_Dark", "PDT_Plaster_Cream")
    # Complete code-compliant F2 & F3 Grand Stairwell safety balustrades (West, East & exposed North edges!)
    for zf in (ZM_F2, ZM_F3):
        add_stairwell_balustrade(b, sw_u0 - 0.06, sw_u0 + 0.02, st_v0 + 0.12, sw_v1 + 0.02, zf, "PDT_Oak_Dark")
        add_stairwell_balustrade(b, sw_u1 - 0.02, sw_u1 + 0.06, st_v0 + 0.12, sw_v1 + 0.02, zf, "PDT_Oak_Dark")
    # F3 West half stairwell guard balustrade along North edge (East half receives arriving stair flight cleanly!)
    add_stairwell_balustrade(b, sw_u0 + 0.02, 0.5 * (sw_u0 + sw_u1) - 0.05, sw_v1 - 0.02, sw_v1 + 0.06, ZM_F3, "PDT_Oak_Dark")
    # F3 South stairwell floor landing gallery (frames South F3 windows cleanly above mid-landing, eliminating open black void in cutaway_f3!)
    b.add_box(sw_u0 + 0.02, sw_u1 - 0.02, st_v0 + 0.02, st_v0 + 1.15, ZM_C2 + 0.042, ZM_F3, "PDT_Floor_Hardwood")
    add_stairwell_balustrade(b, sw_u0 + 0.08, sw_u1 - 0.08, st_v0 + 1.10, st_v0 + 1.18, ZM_F3, "PDT_Oak_Dark")

    # 2. NW Brick Stair Tower Switchback Egress Staircase (strictly INSIDE tower shaft v >= V_WEST_N+0.04, F1 -> F2 -> F3) + F3 Top Landing Slab
    add_switchback_stair(b, U_TOW_W + T_EXT + 0.12, U_TOW_E - T_EXT - 0.12, V_WEST_N + 0.04, V_TOW_N - T_EXT - 0.15, ZW_F1 + 0.022, ZW_F2, "PDT_Oak_Dark", "PDT_Metal_Dark", "PDT_Plaster_Cream")
    add_switchback_stair(b, U_TOW_W + T_EXT + 0.12, U_TOW_E - T_EXT - 0.12, V_WEST_N + 0.04, V_TOW_N - T_EXT - 0.15, ZW_F2 + 0.004, ZW_F3, "PDT_Oak_Dark", "PDT_Metal_Dark", "PDT_Plaster_Cream")
    # Fire-rated F1 North partition wall enclosing Formal Chapter Room from NW Stair Tower w/ cased oak egress doorway!
    b.add_wall_u_punched(U_TOW_W + T_EXT + 0.006, U_TOW_E - T_EXT - 0.006, V_WEST_N - T_EXT, V_WEST_N - 0.06, ZW_F1 + 0.024, ZW_C1 - 0.006, [
        (U_TOW_C - 0.55, U_TOW_C + 0.55, ZW_F1 + 0.024, ZW_F1 + 2.26),
    ], "PDT_Plaster_Warm")
    add_cased_door_u(b, U_TOW_C - 0.55, U_TOW_C + 0.55, V_WEST_N - T_EXT, V_WEST_N - 0.06, ZW_F1 + 0.024, ZW_F1 + 2.26, swing_dir=+1.0, casing_mat="PDT_Oak_Dark", door_mat="PDT_Oak_Dark")
    # NW Stair Tower F3 arrival landing slab + safety balustrade overlooking shaft!
    b.add_box(U_TOW_W + T_EXT + 0.02, U_TOW_E - T_EXT - 0.02, V_WEST_N - 0.30, V_WEST_N + 0.35, ZW_C2 + 0.042, ZW_F3, "PDT_Floor_Hardwood")
    add_stairwell_balustrade(b, U_TOW_W + T_EXT + 0.10, U_TOW_C - 0.06, V_WEST_N + 0.30, V_WEST_N + 0.36, ZW_F3, "PDT_Metal_Dark")

    # =========================================================================
    # FLOOR 1 — MAIN HOUSE (Dark Oak + Warm Tinted Plaster + Mission Style!)
    # =========================================================================
    z0, z1 = ZM_F1 + 0.024, ZM_C1 - 0.006

    # Interior dark oak wainscoting + warm plaster lining along East, North, South Main walls (cleanly inset 22mm!)
    # Junction partition between Main House (u=0.02..0.38) and West Wing (with wide grand cased oak archway at v=-3.8..-1.6 & dining pass-through!)
    j_ops_f1 = [
        (-4.35, -2.05, z0, z0 + 2.55),  # Grand archway from Main Foyer/Corridor to Dining Hall & West Wing
        (0.25, 1.95, z0, z0 + 2.40),    # Service doorway to Commercial Kitchen
    ]
    b.add_wall_v_punched(U_MAIN_W + 0.04, U_MAIN_W + T_EXT - 0.02, V_MAIN_S + T_EXT + 0.01, V_WEST_N - T_EXT - 0.01, ZW_F1 + 0.028, ZW_C1 - 0.010, j_ops_f1, "PDT_Plaster_Warm")
    # 2 wide oak transition steps inside the grand archway (ZW_F1=0.22 -> ZM_F1=0.55)
    b.add_box(U_MAIN_W - 0.34, U_MAIN_W + 0.02, -4.32, -2.08, ZW_F1 + 0.040, 0.39, "PDT_Oak_Dark")
    b.add_box(U_MAIN_W + 0.05, U_MAIN_W + 0.35, -4.32, -2.08, ZW_F1 + 0.040, ZM_F1 + 0.010, "PDT_Oak_Dark")

    # 1A. GREAT / LIVING ROOM (East End of 1909 Main House: u = 14.30..19.95, v = -4.90..7.15)
    # Partition separating Great Room from Main Foyer/Parlor with wide Mission oak cased double-arch opening!
    b.add_wall_v_punched(14.16, 14.30, m_in_v0, m_in_v1, z0, z1, [
        (-1.85, 2.85, z0, z0 + 2.65),   # Grand open Mission oak cased portal from Main Corridor!
    ], "PDT_Plaster_Warm")
    # Dark oak cased portal piers & header (strictly inside opening clear of plaster faces!)
    b.add_box(14.12, 14.34, -1.84, -1.72, z0 + 0.008, z0 + 2.64, "PDT_Oak_Dark")
    b.add_box(14.12, 14.34, 2.72, 2.84, z0 + 0.008, z0 + 2.64, "PDT_Oak_Dark")
    b.add_box(14.12, 14.34, -1.84, 2.84, z0 + 2.50, z0 + 2.64, "PDT_Oak_Dark")
    # Dark oak wainscoting & coffered ceiling beams in Great Room!
    for bv in (-2.0, 1.15, 4.30):
        b.add_box(14.32, m_in_u1 - 0.02, bv - 0.11, bv + 0.11, z1 - 0.24, z1 - 0.008, "PDT_Oak_Dark")
    for bu in (16.10, 18.10):
        b.add_box(bu - 0.11, bu + 0.11, m_in_v0 + 0.02, m_in_v1 - 0.02, z1 - 0.22, z1 - 0.008, "PDT_Oak_Dark")
    # MASSIVE BRICK & MISSION OAK FIREPLACE WITH REAL RECESSED GLOWING HEARTH & BUILT-IN INGLENOOK BENCHES!
    fp_v0, fp_v1 = -1.85, -0.05
    # Left & right brick piers + upper brick breast leaving a true 3D recessed firebox cavity (v=-1.45..-0.45, z=0.12..0.96)!
    b.add_box(m_in_u1 - 0.85, m_in_u1 - 0.015, fp_v0, fp_v0 + 0.36, z0 + 0.008, z0 + 0.96, "PDT_Brick_Red")
    b.add_box(m_in_u1 - 0.85, m_in_u1 - 0.015, fp_v1 - 0.36, fp_v1, z0 + 0.008, z0 + 0.96, "PDT_Brick_Red")
    b.add_box(m_in_u1 - 0.40, m_in_u1 - 0.015, fp_v0 + 0.362, fp_v1 - 0.362, z0 + 0.008, z0 + 0.96, "PDT_Metal_Dark")
    b.add_box(m_in_u1 - 0.85, m_in_u1 - 0.015, fp_v0, fp_v1, z0 + 0.962, z1 - 0.010, "PDT_Brick_Red")
    # Raised limestone hearth + black wrought-iron log grate + glowing amber embers + firewood logs + sculpted flame tips!
    b.add_box(m_in_u1 - 1.32, m_in_u1 - 0.858, fp_v0 - 0.20, fp_v1 + 0.20, z0 + 0.008, z0 + 0.12, "PDT_Limestone")
    b.add_box(m_in_u1 - 0.856, m_in_u1 - 0.404, fp_v0 + 0.366, fp_v1 - 0.366, z0 + 0.008, z0 + 0.12, "PDT_Limestone")
    # Wrought-iron fireplace basket grate + brass-capped andirons
    for av in (fp_v0 + 0.54, fp_v1 - 0.54):
        b.add_box(m_in_u1 - 0.84, m_in_u1 - 0.78, av - 0.028, av + 0.028, z0 + 0.124, z0 + 0.44, "PDT_Metal_Dark")
        b.add_sphere(m_in_u1 - 0.81, av, z0 + 0.47, 0.042, "PDT_Brass", 12, 8)
    for gv in (fp_v0 + 0.50, fp_v0 + 0.66, fp_v0 + 0.82, fp_v0 + 0.98, fp_v0 + 1.14, fp_v0 + 1.30):
        b.add_box(m_in_u1 - 0.78, m_in_u1 - 0.46, gv - 0.015, gv + 0.015, z0 + 0.18, z0 + 0.21, "PDT_Metal_Dark")
    # Glowing ember bed (cleanly below wrought-iron grate!) + stacked oak firewood logs + sculpted glowing flame tongues!
    b.add_box(m_in_u1 - 0.72, m_in_u1 - 0.48, fp_v0 + 0.50, fp_v1 - 0.50, z0 + 0.125, z0 + 0.172, "PDT_Fire_Glow")
    b.add_box(m_in_u1 - 0.75, m_in_u1 - 0.61, fp_v0 + 0.48, fp_v1 - 0.48, z0 + 0.228, z0 + 0.320, "PDT_Oak_Dark")
    b.add_box(m_in_u1 - 0.65, m_in_u1 - 0.52, fp_v0 + 0.52, fp_v1 - 0.52, z0 + 0.285, z0 + 0.390, "PDT_Oak_Dark")
    for fu, fv, fh in ((-0.66, -0.95, 0.28), (-0.60, -0.78, 0.22), (-0.62, -1.12, 0.24)):
        b.add_cyl(m_in_u1 + fu, fv, z0 + 0.335, z0 + 0.335 + fh, 0.055, 0.008, 10, "PDT_Fire_Glow")
    # Heavy Mission dark oak mantel shelf, carved corbels & overmantel paneling!
    b.add_box(m_in_u1 - 1.08, m_in_u1 - 0.86, fp_v0 - 0.16, fp_v1 + 0.16, z0 + 1.38, z0 + 1.54, "PDT_Oak_Dark")
    for cv in (fp_v0 + 0.06, fp_v1 - 0.06):
        b.add_box(m_in_u1 - 1.02, m_in_u1 - 0.86, cv - 0.08, cv + 0.08, z0 + 1.14, z0 + 1.376, "PDT_Oak_Dark")
    b.add_box(m_in_u1 - 0.91, m_in_u1 - 0.86, fp_v0 + 0.08, fp_v1 - 0.08, z0 + 1.548, z1 - 0.25, "PDT_Oak_Dark")
    # Framed Indiana Theta chapter composite over fireplace mantel!
    add_framed_graphic(g_b, m_in_u1 - 0.97, m_in_u1 - 0.92, fp_v0 + 0.26, fp_v1 - 0.26, z0 + 1.72, z0 + 2.68, "W", "PDT_Graphic_Composite")
    # Dark oak baseboards along Great Room walls
    b.add_box(14.304, 14.34, m_in_v0 + 0.02, -1.86, z0, z0 + 0.16, "PDT_Oak_Dark")
    b.add_box(14.304, 14.34, 2.86, m_in_v1 - 0.02, z0, z0 + 0.16, "PDT_Oak_Dark")
    b.add_box(m_in_u1 - 0.04, m_in_u1 - 0.008, fp_v1 + 0.02, m_in_v1 - 0.02, z0, z0 + 0.16, "PDT_Oak_Dark")
    b.add_box(14.35, m_in_u1 - 0.04, m_in_v1 - 0.04, m_in_v1 - 0.008, z0, z0 + 0.16, "PDT_Oak_Dark")
    # Built-in Mission oak inglenook bench flanking fireplace (cleanly clear of hearth & East window!)
    b.add_box(m_in_u1 - 0.86, m_in_u1 - 0.04, fp_v0 - 0.72, fp_v0 - 0.24, z0 + 0.008, z0 + 0.44, "PDT_Oak_Dark")
    b.add_box(m_in_u1 - 0.84, m_in_u1 - 0.06, fp_v0 - 0.70, fp_v0 - 0.26, z0 + 0.448, z0 + 0.50, "PDT_Leather_Brown")
    # Large Heritage Bordered Oriental Rug + Mission Leather Sofas, Club Armchairs & Oak Coffee Table w/ Books!
    add_rug(b, 15.00, 18.60, -2.50, 4.40, z0)
    add_mission_sofa(b, 15.85, 0.95, z0 + 0.014, 2.35, facing="E")
    add_mission_sofa(b, 17.30, 3.35, z0 + 0.014, 1.95, facing="S")
    add_mission_sofa(b, 17.30, -1.65, z0 + 0.014, 1.05, facing="N")
    add_mission_sofa(b, 18.65, 2.55, z0 + 0.014, 1.05, facing="W")
    # Solid Mission oak coffee table + hardcover chapter books
    b.add_box(16.75, 17.85, 0.25, 1.65, z0 + 0.42, z0 + 0.47, "PDT_Oak_Dark")
    for lu in (16.82, 17.74):
        for lv in (0.32, 1.54):
            b.add_box(lu, lu + 0.06, lv, lv + 0.06, z0 + 0.014, z0 + 0.418, "PDT_Oak_Dark")
    b.add_box(17.10, 17.46, 0.72, 1.04, z0 + 0.474, z0 + 0.515, "PDT_Book_1")
    b.add_box(17.14, 17.42, 0.76, 1.00, z0 + 0.518, z0 + 0.548, "PDT_Book_0")
    # 2 Mission Chandeliers in Great Room + fixture-matched luminaire lights!
    add_chandelier(b, 17.15, 3.60, ZM_C1, drop=0.72, arms=4)
    add_chandelier(b, 17.15, -1.00, ZM_C1, drop=0.72, arms=4)
    add_fixture_light("L_F1_GreatRoom_N", 17.15, 3.60, ZM_C1 - 0.90, 0.76, 0.76, 175.0)
    add_fixture_light("L_F1_GreatRoom_S", 17.15, -1.00, ZM_C1 - 0.90, 0.76, 0.76, 175.0)

    # 1B. GRAND ENTRY FOYER, PARLOR, CARD ROOM & NEIL ARMSTRONG HERITAGE DISPLAY (u = 6.20..14.16)
    # Tailored bordered heritage rug runner from main blue doors toward Grand Switchback Staircase
    add_rug(b, 9.10, 11.50, -2.50, 6.60, z0)
    # Dark oak cased doorway frame around South Rear Wing archway (eliminates brick doorway jambs!)
    b.add_box(U_REAR_W + 0.454, U_REAR_W + 0.55, V_STAIR_S + 0.008, V_STAIR_S + T_EXT - 0.008, z0, ZM_C1 - 0.354, "PDT_Oak_Dark")
    b.add_box(U_REAR_E - 0.55, U_REAR_E - 0.454, V_STAIR_S + 0.008, V_STAIR_S + T_EXT - 0.008, z0, ZM_C1 - 0.354, "PDT_Oak_Dark")
    b.add_box(U_REAR_W + 0.454, U_REAR_E - 0.454, V_STAIR_S + 0.008, V_STAIR_S + T_EXT - 0.008, ZM_C1 - 0.44, ZM_C1 - 0.354, "PDT_Oak_Dark")
    # F1 Rear Service Vestibule mudroom bench, storage shelf & ceiling luminaire
    b.add_box(U_REAR_W + T_EXT + 0.04, U_REAR_W + T_EXT + 0.52, -10.80, -8.10, 0.322, 0.78, "PDT_Oak_Dark")
    b.add_box(U_REAR_E - T_EXT - 0.52, U_REAR_E - T_EXT - 0.04, -10.80, -8.10, 0.322, 2.25, "PDT_Oak_Dark")
    add_ceiling_dome(b, 10.42, -9.35, ZM_C1, "PDT_Light_Warm")
    add_fixture_light("L_F1_RearVest", 10.42, -9.35, ZM_C1 - 0.16, 0.44, 0.44, 110.0)
    # Dark oak baseboards & chair rail along Foyer solid partition walls
    b.add_box(14.115, 14.155, 2.86, m_in_v1 - 0.02, z0, z0 + 0.16, "PDT_Oak_Dark")
    b.add_box(14.115, 14.155, 2.86, m_in_v1 - 0.02, z0 + 1.05, z0 + 1.12, "PDT_Oak_Dark")
    b.add_box(6.285, 6.325, 3.68, m_in_v1 - 0.02, z0, z0 + 0.16, "PDT_Oak_Dark")
    b.add_box(6.285, 6.325, 3.68, m_in_v1 - 0.02, z0 + 1.05, z0 + 1.12, "PDT_Oak_Dark")
    # Parlor & Committee/Card Room dwarf oak columns framing Main Corridor (matching 1910 Dunlap plan!)
    for pu in (8.45, 12.15):
        b.add_box(pu - 0.15, pu + 0.15, 2.65, 2.95, z0, z1, "PDT_Oak_Dark")
        b.add_box(pu - 0.19, pu + 0.19, 2.61, 2.99, z0, z0 + 0.28, "PDT_Oak_Dark")
        b.add_box(pu - 0.19, pu + 0.19, 2.61, 2.99, z1 - 0.22, z1, "PDT_Oak_Dark")
    # NEIL ARMSTRONG (Purdue '55, Bond #851) Illuminated Museum Vitrine & Plaque on SOLID East Foyer Wall!
    ac_u0, ac_u1, ac_v0, ac_v1 = 13.28, 14.10, 3.30, 4.75
    b.add_box(ac_u0, ac_u1, ac_v0, ac_v1, z0, z0 + 0.90, "PDT_Oak_Dark")
    # Slim corner oak stiles + clear glass enclosure + crown top
    for su in (ac_u0, ac_u1 - 0.045):
        for sv in (ac_v0, ac_v1 - 0.045):
            b.add_box(su, su + 0.045, sv, sv + 0.045, z0 + 0.902, z0 + 1.84, "PDT_Oak_Dark")
    b.add_box(ac_u0 + 0.048, ac_u1 - 0.048, ac_v0 + 0.048, ac_v1 - 0.048, z0 + 0.904, z0 + 1.838, "PDT_Glass_Clear", face_mats={5: "PDT_Oak_Dark"})
    b.add_box(ac_u0 - 0.02, ac_u1 + 0.02, ac_v0 - 0.02, ac_v1 + 0.02, z0 + 1.842, z0 + 1.94, "PDT_Oak_Dark")
    # Azure velvet display riser + DETAILED Multi-Stage Saturn V Model + Gold Apollo Lunar Module + Tilted Brass Founders Badge!
    ac_um, ac_vm = 0.5 * (ac_u0 + ac_u1), 0.5 * (ac_v0 + ac_v1)
    b.add_box(ac_um - 0.24, ac_um + 0.24, ac_vm - 0.48, ac_vm + 0.48, z0 + 0.918, z0 + 1.04, "PDT_Fabric_Azure")
    # 1. Detailed Multi-Stage Saturn V Rocket (north side of riser)
    rv = ac_vm + 0.24
    # Launch pedestal + 4 engine fins (10mm clear of S-IC base Z!) + F-1 engine skirt
    b.add_cyl(ac_um, rv, z0 + 1.042, z0 + 1.072, 0.082, 0.075, 16, "PDT_Metal_Dark")
    b.add_box(ac_um - 0.078, ac_um + 0.078, rv - 0.008, rv + 0.008, z0 + 1.084, z0 + 1.15, "PDT_Metal_Dark")
    b.add_box(ac_um - 0.008, ac_um + 0.008, rv - 0.078, rv + 0.078, z0 + 1.084, z0 + 1.15, "PDT_Metal_Dark")
    # S-IC stage (white + black roll-pattern interstage ring)
    b.add_cyl(ac_um, rv, z0 + 1.074, z0 + 1.32, 0.044, 0.044, 20, "PDT_Bedding_White")
    b.add_cyl(ac_um, rv, z0 + 1.322, z0 + 1.365, 0.045, 0.045, 20, "PDT_Metal_Dark")
    # S-II stage + S-IVB tapered interstage + Apollo CSM + Launch Escape Tower needle!
    b.add_cyl(ac_um, rv, z0 + 1.367, z0 + 1.50, 0.042, 0.042, 20, "PDT_Bedding_White")
    b.add_cyl(ac_um, rv, z0 + 1.502, z0 + 1.545, 0.042, 0.028, 20, "PDT_Metal_Dark")
    b.add_cyl(ac_um, rv, z0 + 1.547, z0 + 1.635, 0.028, 0.028, 18, "PDT_Bedding_White")
    b.add_cyl(ac_um, rv, z0 + 1.637, z0 + 1.690, 0.026, 0.010, 16, "PDT_Stainless")
    b.add_cyl(ac_um, rv, z0 + 1.692, z0 + 1.775, 0.005, 0.002, 10, "PDT_Bedding_White")
    # 2. Gold-Foil Apollo 11 Lunar Module (center of riser: octagonal gold descent stage + 4 landing legs + ascent cabin!)
    b.add_cyl(ac_um, ac_vm - 0.04, z0 + 1.075, z0 + 1.155, 0.075, 0.075, 8, "PDT_Brass")
    b.add_box(ac_um - 0.055, ac_um + 0.055, ac_vm - 0.095, ac_vm + 0.015, z0 + 1.157, z0 + 1.245, "PDT_Stainless")
    for la in (0.25 * math.pi, 0.75 * math.pi, 1.25 * math.pi, 1.75 * math.pi):
        b.add_cyl(ac_um + 0.095 * math.cos(la), (ac_vm - 0.04) + 0.095 * math.sin(la), z0 + 1.044, z0 + 1.095, 0.014, 0.008, 8, "PDT_Brass")
    # 3. Brass Apollo 11 Founders Badge Display Easel Stand (south side of riser)
    bv = ac_vm - 0.28
    b.add_box(ac_um - 0.07, ac_um + 0.07, bv - 0.11, bv + 0.11, z0 + 1.044, z0 + 1.072, "PDT_Oak_Dark")
    b.add_box(ac_um - 0.03, ac_um + 0.04, bv - 0.09, bv + 0.09, z0 + 1.074, z0 + 1.24, "PDT_Brass")
    b.add_box(ac_um - 0.038, ac_um - 0.031, bv - 0.065, bv + 0.065, z0 + 1.095, z0 + 1.215, "PDT_Fabric_Azure")
    # Framed Neil Armstrong plaque cleanly mounted on the SOLID East Foyer wall above the vitrine!
    add_framed_graphic(g_b, 14.09, 14.15, 3.38, 4.68, z0 + 2.02, z0 + 2.86, "W", "PDT_Graphic_Armstrong")
    # Framed Indiana Theta chapter composite mounted on the SOLID West Foyer wall!
    add_framed_graphic(g_b, 6.29, 6.35, 4.10, 5.65, z0 + 1.42, z0 + 2.40, "E", "PDT_Graphic_Composite")
    # Parlor Round Oak Card Table + Mission Chairs (West entry parlor) + Welcome Console Table (NE Foyer)!
    b.add_cyl(7.40, 5.15, z0 + 0.72, z0 + 0.76, 0.62, 0.62, 18, "PDT_Oak_Dark")
    b.add_cyl(7.40, 5.15, z0 + 0.004, z0 + 0.718, 0.12, 0.10, 14, "PDT_Oak_Dark")
    add_mission_chair(b, 7.40 - 0.76, 5.15, z0, -90.0)
    add_mission_chair(b, 7.40 + 0.76, 5.15, z0, 90.0)
    b.add_box(13.48, 14.10, 5.35, 6.75, z0 + 0.76, z0 + 0.81, "PDT_Oak_Dark")
    for lu in (13.52, 14.00):
        for lv in (5.40, 6.64):
            b.add_box(lu, lu + 0.06, lv, lv + 0.06, z0 + 0.004, z0 + 0.758, "PDT_Oak_Dark")
    add_bankers_lamp(b, 13.78, 6.05, z0 + 0.812)
    # Main Foyer Chandeliers & Grand Stairwell Ceiling Dome + fixture-matched luminaire lights!
    add_chandelier(b, U_PORT_C, 4.40, ZM_C1, drop=0.72, arms=4)
    add_chandelier(b, U_PORT_C, 0.20, ZM_C1, drop=0.72, arms=4)
    add_ceiling_dome(b, U_PORT_C, -4.80, ZM_C1, "PDT_Light_Warm")
    add_fixture_light("L_F1_Foyer_N", U_PORT_C, 4.40, ZM_C1 - 0.90, 0.76, 0.76, 200.0)
    add_fixture_light("L_F1_Foyer_S", U_PORT_C, 0.20, ZM_C1 - 0.90, 0.76, 0.76, 190.0)
    add_fixture_light("L_F1_Stair", U_PORT_C, -4.80, ZM_C1 - 0.18, 0.48, 0.48, 120.0)

    # 1C. WOOD-PANELED STUDY / LIBRARY (West of Foyer: u = 0.40..6.20, v = 0.60..7.15)
    b.add_wall_v_punched(6.14, 6.28, 0.60, m_in_v1, z0, z1, [(1.65, 3.65, z0, z0 + 2.55)], "PDT_Plaster_Warm")
    b.add_wall_u_punched(m_in_u0, 6.28, 0.48, 0.62, z0, z1, [(2.30, 3.80, z0, z0 + 2.40)], "PDT_Plaster_Warm")
    # Floor-to-ceiling stocked dark oak bookcases on East & South Library walls (100% clear of North & West windows!)
    add_bookcase(b, 5.72, 6.12, 3.85, 6.90, z0, z1 - 0.15, open_face="W")
    add_bookcase(b, 0.55, 2.15, 0.64, 1.04, z0, z1 - 0.15, open_face="N")
    add_bookcase(b, 3.95, 5.95, 0.64, 1.04, z0, z1 - 0.15, open_face="N")
    # Library Heritage Bordered Rug + Large Mission Oak Reading Table + 4 Mission Chairs
    add_rug(b, 1.45, 5.10, 2.10, 5.90, z0)
    b.add_box(2.05, 4.55, 3.30, 4.50, z0 + 0.72, z0 + 0.77, "PDT_Oak_Dark")
    for lu in (2.15, 4.38):
        for lv in (3.40, 4.34):
            b.add_box(lu, lu + 0.08, lv, lv + 0.08, z0 + 0.014, z0 + 0.718, "PDT_Oak_Dark")
    for cu in (2.65, 3.95):
        add_mission_chair(b, cu, 3.05, z0 + 0.014, 0.0)
        add_mission_chair(b, cu, 4.75, z0 + 0.014, 180.0)
    # Classic emerald-green glass brass banker's lamps on Library reading table
    for lu in (2.80, 3.80):
        add_bankers_lamp(b, lu, 3.90, z0 + 0.772)
    add_chandelier(b, 3.30, 3.90, ZM_C1, drop=0.68, arms=4)
    add_fixture_light("L_F1_Library", 3.30, 3.90, ZM_C1 - 0.86, 0.76, 0.76, 175.0)

    # =========================================================================
    # FLOOR 1 — WEST ADDITION WING (Dining Hall, Commercial Kitchen, Chapter Room, Rec Lounge!)
    # =========================================================================
    wz0, wz1 = ZW_F1 + 0.024, ZW_C1 - 0.006

    # Main East-West spine partition dividing North rooms (Kitchen + Chapter Room) from South rooms (Dining + Rec)
    b.add_wall_u_punched(w_in_u0, w_in_u1, -1.90, -1.76, wz0, wz1, [
        (-13.80, -11.90, wz0, wz0 + 2.35),  # Rec Lounge <-> Chapter Room / NW Stair corridor
        (-5.60, -4.00, wz0, wz0 + 2.35),    # Dining Hall <-> Commercial Kitchen swinging pass-through!
    ], "PDT_Plaster_Warm")
    # North-South partition separating East half (Dining + Kitchen) from West half (Rec + Chapter Room) at u = -10.22
    b.add_wall_v_punched(-10.29, -10.15, w_in_v0, w_in_v1, wz0, wz1, [
        (-6.20, -4.40, wz0, wz0 + 2.40),    # Dining Hall <-> Rec Lounge doorway
    ], "PDT_Plaster_Warm")

    # 1D. GRAND CHAPTER DINING HALL (SE West Wing: u = -10.15..0.30, v = -8.98..-1.90)
    # 1910 Scroll EXACT finish: Dark Oak Wainscot (Z=0..1.35) + Rich Dark Red Crimson Upper Walls!
    # West wall lining split cleanly around Rec Lounge doorway (v = -6.20..-4.40) so doorway is 100% open & walkable!
    for v_a, v_b in ((w_in_v0 + 0.04, -6.22), (-4.38, -1.94)):
        b.add_box(-10.13, -10.10, v_a, v_b, wz0, wz0 + 1.35, "PDT_Oak_Dark")
        b.add_box(-10.13, -10.08, v_a, v_b, wz0 + 1.352, wz0 + 1.40, "PDT_Oak_Dark")
        b.add_box(-10.13, -10.10, v_a, v_b, wz0 + 1.402, wz1 - 0.04, "PDT_Dining_Crimson")
    b.add_box(-10.13, -10.10, -6.22, -4.38, wz0 + 2.41, wz1 - 0.04, "PDT_Dining_Crimson")
    # Framed Indiana Theta composite on West crimson wall (North of Rec doorway)
    add_framed_graphic(g_b, -10.09, -10.04, -4.05, -2.55, wz0 + 1.58, wz0 + 2.52, "E", "PDT_Graphic_Composite")
    # North Dining wall lining (with crimson header above kitchen doorway & oak door casing!)
    for u_a, u_b in ((-10.08, -5.62), (-3.98, -0.02)):
        b.add_box(u_a, u_b, -1.935, -1.905, wz0, wz0 + 1.35, "PDT_Oak_Dark")
        b.add_box(u_a, u_b, -1.955, -1.905, wz0 + 1.352, wz0 + 1.40, "PDT_Oak_Dark")
        b.add_box(u_a, u_b, -1.935, -1.905, wz0 + 1.402, wz1 - 0.04, "PDT_Dining_Crimson")
    b.add_box(-5.62, -3.98, -1.935, -1.905, wz0 + 2.36, wz1 - 0.04, "PDT_Dining_Crimson")
    # Dark oak cased frame around Kitchen pass-through doorway (inset 6mm strictly inside opening!)
    b.add_box(-5.594, -5.51, -1.94, -1.75, wz0 + 0.008, wz0 + 2.342, "PDT_Oak_Dark")
    b.add_box(-4.09, -4.006, -1.94, -1.75, wz0 + 0.008, wz0 + 2.342, "PDT_Oak_Dark")
    b.add_box(-5.594, -4.006, -1.94, -1.75, wz0 + 2.26, wz0 + 2.342, "PDT_Oak_Dark")
    # 2 Long Communal Dark-Oak Chapter Dining Tables + 16 Mission Chairs + Smooth Porcelain Plates, Silverware, Goblets & Candelabra!
    for dv in (-4.10, -6.95):
        b.add_box(-8.80, -1.60, dv - 0.56, dv + 0.56, wz0 + 0.74, wz0 + 0.79, "PDT_Oak_Dark")
        # Azure table runner + twin brass table centerpieces/candelabra
        b.add_box(-8.55, -1.85, dv - 0.14, dv + 0.14, wz0 + 0.792, wz0 + 0.798, "PDT_Fabric_Azure")
        for cbu in (-7.10, -3.50):
            b.add_cyl(cbu, dv, wz0 + 0.800, wz0 + 0.825, 0.065, 0.055, 18, "PDT_Brass")
            b.add_cyl(cbu, dv, wz0 + 0.827, wz0 + 0.98, 0.014, 0.012, 12, "PDT_Brass")
            b.add_cyl(cbu, dv, wz0 + 0.982, wz0 + 1.12, 0.018, 0.016, 12, "PDT_Bedding_White")
        for lu in (-8.50, -5.20, -1.90):
            b.add_box(lu - 0.07, lu + 0.07, dv - 0.42, dv + 0.42, wz0 + 0.004, wz0 + 0.738, "PDT_Oak_Dark")
        for cu in (-8.00, -6.20, -4.40, -2.60):
            add_mission_chair(b, cu, dv - 0.80, wz0, 0.0)
            add_mission_chair(b, cu, dv + 0.80, wz0, 180.0)
            for sgn, pv in ((-1, dv - 0.34), (1, dv + 0.34)):
                # Smooth 32-segment porcelain dinner plate + salad plate + stainless silverware + goblet!
                b.add_cyl(cu, pv, wz0 + 0.792, wz0 + 0.806, 0.125, 0.140, 32, "PDT_Enamel_White")
                b.add_cyl(cu, pv, wz0 + 0.808, wz0 + 0.818, 0.082, 0.092, 32, "PDT_Enamel_White")
                b.add_box(cu - 0.19, cu - 0.175, pv - 0.09, pv + 0.09, wz0 + 0.792, wz0 + 0.799, "PDT_Stainless")
                b.add_box(cu + 0.175, cu + 0.19, pv - 0.09, pv + 0.09, wz0 + 0.792, wz0 + 0.799, "PDT_Stainless")
                b.add_cyl(cu + 0.14, pv - sgn * 0.12, wz0 + 0.792, wz0 + 0.85, 0.024, 0.008, 16, "PDT_Brass")
                b.add_cyl(cu + 0.14, pv - sgn * 0.12, wz0 + 0.852, wz0 + 0.92, 0.022, 0.036, 16, "PDT_Glass_Clear")
    # Dark oak buffet sideboard along North Dining wall + brass chafing dishes
    b.add_box(-9.40, -6.20, -2.55, -1.96, wz0, wz0 + 0.88, "PDT_Oak_Dark")
    for bu in (-8.60, -7.80, -7.00):
        b.add_box(bu - 0.24, bu + 0.24, -2.42, -2.08, wz0 + 0.885, wz0 + 1.06, "PDT_Stainless")
    # 2 Warm Mission Dining Chandeliers + fixture-matched luminaire lights!
    add_chandelier(b, -7.20, -5.50, ZW_C1, drop=0.68, arms=4)
    add_chandelier(b, -3.20, -5.50, ZW_C1, drop=0.68, arms=4)
    add_fixture_light("L_F1_Dining_W", -7.20, -5.50, ZW_C1 - 0.86, 0.76, 0.76, 195.0)
    add_fixture_light("L_F1_Dining_E", -3.20, -5.50, ZW_C1 - 0.86, 0.76, 0.76, 195.0)

    # 1E. COMMERCIAL KITCHEN & PANTRY (NE West Wing: u = -10.15..0.00, v = -1.76..2.30)
    # Dark rubber cove baseboards along Kitchen South & North walls
    b.add_box(-9.15, -5.65, -1.755, -1.73, wz0, wz0 + 0.12, "PDT_Cove_Dark")
    b.add_box(-3.95, -2.90, -1.755, -1.73, wz0, wz0 + 0.12, "PDT_Cove_Dark")
    b.add_box(-4.55, -0.05, 2.27, 2.295, wz0, wz0 + 0.12, "PDT_Cove_Dark")
    # Commercial Stainless 6-Burner Range Line + Cast-Iron Grates, Red Knobs, Oven Doors & Ceiling-Ducted Exhaust Hood!
    b.add_box(-10.10, -9.18, -1.45, 1.85, wz0, wz0 + 0.90, "PDT_Stainless")
    b.add_box(-10.12, -10.08, -1.45, 1.85, wz0 + 0.902, wz0 + 2.04, "PDT_Tile_Bath")
    # 5 articulated burner grate grids + 6 red commercial range knobs along bullnose + 2 framed oven doors w/ heavy tubular handles!
    for bv in (-0.95, -0.35, 0.25, 0.85, 1.45):
        # Outer cast-iron burner ring + cross grate bars
        b.add_box(-10.00, -9.30, bv - 0.20, bv - 0.16, wz0 + 0.904, wz0 + 0.938, "PDT_Metal_Dark")
        b.add_box(-10.00, -9.30, bv + 0.16, bv + 0.20, wz0 + 0.904, wz0 + 0.938, "PDT_Metal_Dark")
        b.add_box(-10.00, -9.96, bv - 0.16, bv + 0.16, wz0 + 0.904, wz0 + 0.938, "PDT_Metal_Dark")
        b.add_box(-9.34, -9.30, bv - 0.16, bv + 0.16, wz0 + 0.904, wz0 + 0.938, "PDT_Metal_Dark")
        b.add_box(-9.96, -9.34, bv - 0.015, bv + 0.015, wz0 + 0.906, wz0 + 0.934, "PDT_Metal_Dark")
        b.add_box(-9.67, -9.63, bv - 0.16, bv + 0.16, wz0 + 0.906, wz0 + 0.934, "PDT_Metal_Dark")
        # Red commercial control knob on front bullnose
        b.add_box(-9.176, -9.12, bv - 0.032, bv + 0.032, wz0 + 0.78, wz0 + 0.84, "PDT_Knob_Red")
    for ov0, ov1 in ((-1.30, 0.05), (0.30, 1.70)):
        # Recessed stainless oven door panel + heavy chrome horizontal tubular handle
        b.add_box(-9.178, -9.152, ov0, ov1, wz0 + 0.14, wz0 + 0.68, "PDT_Stainless")
        b.add_box(-9.150, -9.095, ov0 + 0.14, ov1 - 0.14, wz0 + 0.60, wz0 + 0.64, "PDT_Metal_Dark")
    # Smooth 32-segment stainless stockpots with lids & handles on range
    b.add_cyl(-9.65, -0.35, wz0 + 0.940, wz0 + 1.18, 0.155, 0.155, 32, "PDT_Stainless")
    b.add_cyl(-9.65, -0.35, wz0 + 1.182, wz0 + 1.205, 0.162, 0.140, 32, "PDT_Stainless")
    b.add_cyl(-9.65, 0.85, wz0 + 0.940, wz0 + 1.12, 0.135, 0.135, 32, "PDT_Stainless")
    b.add_cyl(-9.65, 0.85, wz0 + 1.122, wz0 + 1.142, 0.142, 0.120, 32, "PDT_Stainless")
    # Overhead stainless commercial exhaust hood anchored solidly to ceiling via vertical exhaust duct!
    b.add_box(-10.10, -9.05, -1.55, 1.95, wz0 + 2.05, wz0 + 2.65, "PDT_Stainless")
    b.add_box(-10.06, -9.45, -0.45, 0.85, wz0 + 2.652, ZW_C1 - 0.006, "PDT_Stainless")
    # Upper Stainless Wall Prep Shelving on South Kitchen wall stocked w/ white plates & bowls!
    b.add_box(-8.60, -5.85, -1.75, -1.36, wz0 + 1.56, wz0 + 1.60, "PDT_Stainless")
    b.add_box(-8.60, -5.85, -1.75, -1.36, wz0 + 2.06, wz0 + 2.10, "PDT_Stainless")
    for su in (-8.45, -7.22, -6.00):
        b.add_box(su - 0.02, su + 0.02, -1.75, -1.71, wz0 + 1.38, wz0 + 2.12, "PDT_Metal_Dark")
    for pu in (-8.10, -7.60, -7.10, -6.40):
        b.add_cyl(pu, -1.55, wz0 + 1.602, wz0 + 1.72, 0.125, 0.130, 28, "PDT_Enamel_White")
        b.add_cyl(pu, -1.55, wz0 + 2.102, wz0 + 2.24, 0.11, 0.13, 28, "PDT_Stainless")
    # Central Stainless Prep Island + oak cutting board + smooth 32-segment flared stainless mixing bowl!
    b.add_box(-7.50, -3.80, -0.35, 0.65, wz0 + 0.86, wz0 + 0.92, "PDT_Stainless")
    b.add_box(-6.60, -5.85, -0.15, 0.45, wz0 + 0.924, wz0 + 0.96, "PDT_Oak_Medium")
    b.add_cyl(-4.85, 0.15, wz0 + 0.924, wz0 + 0.985, 0.115, 0.150, 32, "PDT_Stainless")
    b.add_cyl(-4.85, 0.15, wz0 + 0.987, wz0 + 1.065, 0.150, 0.178, 32, "PDT_Stainless")
    for lu in (-7.40, -5.65, -3.90):
        for lv in (-0.28, 0.56):
            b.add_cyl(lu, lv, wz0 + 0.004, wz0 + 0.858, 0.03, 0.03, 14, "PDT_Stainless")
    b.add_box(-7.42, -3.88, -0.28, 0.58, wz0 + 0.26, wz0 + 0.30, "PDT_Stainless")
    # Commercial Double-Door Stainless Reach-In Refrigerator w/ chrome pull handles & top louver grille!
    b.add_box(-2.85, -0.45, -1.70, -0.82, wz0, wz0 + 2.25, "PDT_Stainless")
    b.add_box(-2.82, -1.68, -0.815, -0.775, wz0 + 0.10, wz0 + 1.88, "PDT_Stainless")
    b.add_box(-1.60, -0.48, -0.815, -0.775, wz0 + 0.10, wz0 + 1.88, "PDT_Stainless")
    b.add_box(-1.76, -1.71, -0.773, -0.735, wz0 + 0.95, wz0 + 1.48, "PDT_Metal_Dark")
    b.add_box(-1.57, -1.52, -0.773, -0.735, wz0 + 0.95, wz0 + 1.48, "PDT_Metal_Dark")
    b.add_box(-2.76, -0.54, -0.815, -0.775, wz0 + 1.94, wz0 + 2.18, "PDT_Metal_Dark")
    # Commercial TRUE RECESSED Double-Basin Dishwashing Sink + Curved Gooseneck Pre-Rinse Sprayer along North wall!
    # Lower stainless cabinet carcass (stops below recessed basin floor wz0+0.70!)
    b.add_box(-8.10, -4.60, 1.55, 2.26, wz0, wz0 + 0.68, "PDT_Stainless")
    # Upper counter apron framing around TWO recessed sink basins (u=-6.95..-6.38 and u=-6.30..-5.73, v=1.68..2.12)!
    b.add_box(-8.10, -6.96, 1.55, 2.26, wz0 + 0.682, wz0 + 0.90, "PDT_Stainless")
    b.add_box(-5.72, -4.60, 1.55, 2.26, wz0 + 0.682, wz0 + 0.90, "PDT_Stainless")
    b.add_box(-6.958, -5.722, 1.55, 1.678, wz0 + 0.682, wz0 + 0.90, "PDT_Stainless")
    b.add_box(-6.958, -5.722, 2.122, 2.26, wz0 + 0.682, wz0 + 0.90, "PDT_Stainless")
    b.add_box(-6.378, -6.302, 1.68, 2.12, wz0 + 0.682, wz0 + 0.90, "PDT_Stainless")
    # Recessed double stainless basin floors + dark strainer drains + stainless backsplash
    b.add_box(-8.10, -4.60, 2.22, 2.26, wz0 + 0.902, wz0 + 1.04, "PDT_Stainless")
    for bu0, bu1 in ((-6.95, -6.38), (-6.30, -5.73)):
        b.add_box(bu0 + 0.004, bu1 - 0.004, 1.684, 2.116, wz0 + 0.684, wz0 + 0.715, "PDT_Stainless")
        b.add_cyl(0.5 * (bu0 + bu1), 1.90, wz0 + 0.717, wz0 + 0.726, 0.042, 0.042, 16, "PDT_Metal_Dark")
    # Curved Commercial Gooseneck Pre-Rinse Sprayer Faucet (segmented arc + downward nozzle + dual handles!)
    b.add_cyl(-6.34, 2.18, wz0 + 0.904, wz0 + 1.24, 0.018, 0.016, 14, "PDT_Stainless")
    b.add_cyl(-6.34, 2.14, wz0 + 1.22, wz0 + 1.29, 0.016, 0.015, 12, "PDT_Stainless")
    b.add_box(-6.356, -6.324, 1.92, 2.15, wz0 + 1.27, wz0 + 1.30, "PDT_Stainless")
    b.add_cyl(-6.34, 1.93, wz0 + 1.15, wz0 + 1.272, 0.024, 0.014, 14, "PDT_Metal_Dark")
    for hu in (-6.46, -6.22):
        b.add_cyl(hu, 2.18, wz0 + 0.904, wz0 + 0.96, 0.016, 0.014, 10, "PDT_Stainless")
    # Cool Kitchen LED troffer luminaires + fixture-matched luminaire lights!
    for idx_k, ku in enumerate((-7.50, -3.80)):
        b.add_box(ku - 0.65, ku + 0.65, -0.10, 0.40, ZW_C1 - 0.07, ZW_C1 - 0.006, "PDT_Light_Cool")
        add_fixture_light(f"L_F1_Kitchen_{idx_k}", ku, 0.15, ZW_C1 - 0.09, 1.24, 0.46, 115.0, color=(0.95, 0.98, 1.0))

    # 1F. FORMAL CHAPTER & RITUAL ROOM (NW West Wing: u = -22.20..-10.30, v = -1.76..2.30)
    # Raised East Officer Dais
    b.add_box(-12.60, -10.35, -1.40, 1.95, wz0, wz0 + 0.22, "PDT_Oak_Dark")
    b.add_box(-12.50, -10.45, -1.25, 1.80, wz0 + 0.222, wz0 + 0.236, "PDT_Fabric_Azure")
    # Carved Oak Officer Podium with brass emblem & angled reading ledge
    b.add_box(-12.25, -11.65, -0.05, 0.65, wz0 + 0.24, wz0 + 1.22, "PDT_Oak_Dark")
    b.add_box(-12.32, -11.60, -0.10, 0.70, wz0 + 1.222, wz0 + 1.28, "PDT_Oak_Dark")
    b.add_box(-12.28, -12.255, 0.18, 0.42, wz0 + 0.84, wz0 + 1.06, "PDT_Brass")
    # Framed PHI DELTA THETA Azure & Argent Heritage Crest Banner centered on East wall behind dais!
    add_framed_graphic(g_b, -10.37, -10.31, -0.85, 1.45, wz0 + 1.15, wz0 + 2.68, "W", "PDT_Graphic_Banner", "PDT_Oak_Dark")
    # Dark oak chair rail on South wall (NW Stair Tower cleanly separated behind enclosed North wall & cased oak egress door!)
    b.add_box(-21.80, -13.90, -1.755, -1.72, wz0 + 1.18, wz0 + 1.24, "PDT_Oak_Dark")
    # Stepped Perimeter Chapter Benches (North, South, and West walls — strictly below window sills Z=1.05!)
    b.add_box(-20.80, -13.90, -1.68, -1.05, wz0, wz0 + 0.46, "PDT_Oak_Dark")
    b.add_box(-20.76, -13.94, -1.56, -1.07, wz0 + 0.468, wz0 + 0.515, "PDT_Fabric_Azure")
    b.add_box(-20.80, -13.90, -1.70, -1.58, wz0 + 0.466, wz0 + 0.96, "PDT_Oak_Dark")
    b.add_box(-14.50, -12.85, 1.55, 2.22, wz0, wz0 + 0.46, "PDT_Oak_Dark")
    b.add_box(-14.46, -12.89, 1.58, 2.18, wz0 + 0.462, wz0 + 0.51, "PDT_Fabric_Azure")
    b.add_box(-22.12, -21.45, -1.55, 1.85, wz0, wz0 + 0.46, "PDT_Oak_Dark")
    b.add_box(-22.08, -21.48, -1.50, 1.80, wz0 + 0.462, wz0 + 0.51, "PDT_Fabric_Azure")
    # Center Chapter Tailored Bordered Carpet & Chandeliers + fixture-matched luminaire lights!
    add_rug(b, -20.40, -13.20, -0.80, 1.25, wz0)
    add_chandelier(b, -17.00, 0.25, ZW_C1, drop=0.68, arms=4)
    add_chandelier(b, -12.80, 0.25, ZW_C1, drop=0.68, arms=4)
    add_fixture_light("L_F1_Chapter_W", -17.00, 0.25, ZW_C1 - 0.86, 0.76, 0.76, 185.0)
    add_fixture_light("L_F1_Chapter_E", -12.80, 0.25, ZW_C1 - 0.86, 0.76, 0.76, 185.0)

    # 1G. RECREATION, BILLIARDS & BROTHERHOOD LOUNGE (SW West Wing: u = -22.20..-10.30, v = -8.98..-1.90)
    # Full-Size Dark Oak & Green-Felt Billiards / Pool Table w/ 6 Pocket Cutouts, True Spherical Racked Balls & Cue Sticks!
    pt_u0, pt_u1, pt_v0, pt_v1 = -16.80, -14.00, -6.20, -4.60
    b.add_box(pt_u0, pt_u1, pt_v0, pt_v1, wz0 + 0.66, wz0 + 0.80, "PDT_Oak_Dark")
    b.add_box(pt_u0 + 0.14, pt_u1 - 0.14, pt_v0 + 0.14, pt_v1 - 0.14, wz0 + 0.802, wz0 + 0.835, "PDT_Felt_Green")
    # Raised oak perimeter rails around green felt + 6 dark-leather/metal pocket cutouts (4 corners + 2 side pockets!)
    b.add_box(pt_u0, pt_u1, pt_v0, pt_v0 + 0.135, wz0 + 0.802, wz0 + 0.86, "PDT_Oak_Dark")
    b.add_box(pt_u0, pt_u1, pt_v1 - 0.135, pt_v1, wz0 + 0.802, wz0 + 0.86, "PDT_Oak_Dark")
    b.add_box(pt_u0, pt_u0 + 0.135, pt_v0 + 0.14, pt_v1 - 0.14, wz0 + 0.802, wz0 + 0.86, "PDT_Oak_Dark")
    b.add_box(pt_u1 - 0.135, pt_u1, pt_v0 + 0.14, pt_v1 - 0.14, wz0 + 0.802, wz0 + 0.86, "PDT_Oak_Dark")
    for pku, pkv in (
        (pt_u0 + 0.09, pt_v0 + 0.09), (pt_u1 - 0.09, pt_v0 + 0.09),
        (pt_u0 + 0.09, pt_v1 - 0.09), (pt_u1 - 0.09, pt_v1 - 0.09),
        (0.5 * (pt_u0 + pt_u1), pt_v0 + 0.08), (0.5 * (pt_u0 + pt_u1), pt_v1 - 0.08),
    ):
        b.add_cyl(pku, pkv, wz0 + 0.822, wz0 + 0.866, 0.068, 0.068, 16, "PDT_Metal_Dark")
    for lu in (pt_u0 + 0.16, pt_u1 - 0.28):
        for lv in (pt_v0 + 0.16, pt_v1 - 0.28):
            b.add_box(lu, lu + 0.12, lv, lv + 0.12, wz0 + 0.004, wz0 + 0.658, "PDT_Oak_Dark")
    # True Smooth Spherical Cue Ball + 10 Racked Colored Billiard Balls!
    br_r = 0.030
    b.add_sphere(-14.68, -5.40, wz0 + 0.836 + br_r, br_r, "PDT_Enamel_White", 14, 10)
    rack_balls = [
        (-15.90, -5.40, "PDT_Book_3"),
        (-15.96, -5.365, "PDT_Book_0"), (-15.96, -5.435, "PDT_Book_1"),
        (-16.02, -5.33, "PDT_Book_2"), (-16.02, -5.40, "PDT_Metal_Dark"), (-16.02, -5.47, "PDT_Book_3"),
        (-16.08, -5.295, "PDT_Book_1"), (-16.08, -5.365, "PDT_Book_0"), (-16.08, -5.435, "PDT_Book_2"), (-16.08, -5.505, "PDT_Book_3"),
    ]
    for du, dv, bm in rack_balls:
        b.add_sphere(du, dv, wz0 + 0.836 + br_r, br_r, bm, 14, 10)
    # 2 Detailed Cue Sticks resting on table + Mounted Dark Oak Wall Cue Rack holding 4 Cue Sticks on North Wall!
    b.add_box(-16.52, -15.85, -4.74, -4.71, wz0 + 0.862, wz0 + 0.884, "PDT_Oak_Dark")
    b.add_box(-15.84, -15.10, -4.736, -4.714, wz0 + 0.864, wz0 + 0.882, "PDT_Oak_Medium")
    b.add_box(-15.09, -15.05, -4.735, -4.715, wz0 + 0.865, wz0 + 0.881, "PDT_Enamel_White")
    # Wall cue rack at u = -13.95..-13.25 on North Rec wall (v = -1.96..-1.91)
    b.add_box(-13.95, -13.25, -1.96, -1.91, wz0 + 0.65, wz0 + 0.72, "PDT_Oak_Dark")
    b.add_box(-13.95, -13.25, -1.96, -1.91, wz0 + 1.82, wz0 + 1.89, "PDT_Oak_Dark")
    for qcu in (-13.84, -13.68, -13.52, -13.36):
        b.add_cyl(qcu, -1.99, wz0 + 0.722, wz0 + 1.38, 0.016, 0.012, 10, "PDT_Oak_Dark")
        b.add_cyl(qcu, -1.99, wz0 + 1.382, wz0 + 2.04, 0.012, 0.008, 10, "PDT_Oak_Medium")
    # Dark oak baseboards along Rec Room South & North walls
    b.add_box(-22.16, -10.34, -1.935, -1.905, wz0, wz0 + 0.14, "PDT_Oak_Dark")
    # Hanging brass & green-shade pool-table light bar SOLIDLY ANCHORED to ceiling via twin brass rods + canopies!
    b.add_box(-16.10, -14.70, -5.45, -5.35, ZW_C1 - 0.85, ZW_C1 - 0.80, "PDT_Brass")
    for ru in (-15.88, -14.92):
        b.add_cyl(ru, -5.40, ZW_C1 - 0.798, ZW_C1 - 0.048, 0.018, 0.018, 10, "PDT_Brass")
        b.add_cyl(ru, -5.40, ZW_C1 - 0.046, ZW_C1 - 0.006, 0.085, 0.085, 14, "PDT_Brass")
    for lu in (-15.90, -15.40, -14.90):
        b.add_cyl(lu, -5.40, ZW_C1 - 1.05, ZW_C1 - 0.85, 0.18, 0.07, 16, "PDT_Felt_Green")
        b.add_cyl(lu, -5.40, ZW_C1 - 1.06, ZW_C1 - 1.02, 0.14, 0.14, 14, "PDT_Light_Warm")
    # Leather Lounge Sectional + Big-Screen TV Console on West half of Rec Room (u = -21.8..-18.0)
    add_rug(b, -21.42, -18.20, -7.80, -3.20, wz0)
    add_mission_sofa(b, -18.80, -5.40, wz0 + 0.014, 2.60, facing="W")
    add_mission_sofa(b, -20.20, -3.55, wz0 + 0.014, 1.85, facing="S")
    # Oak media credenza & wall-mounted wide screen on West wall (clear of West window!)
    b.add_box(-22.15, -21.55, -5.10, -2.90, wz0, wz0 + 0.62, "PDT_Oak_Dark")
    b.add_box(-22.14, -22.04, -4.85, -3.15, wz0 + 0.95, wz0 + 2.00, "PDT_Metal_Dark")
    # Stocked trophy/game bookcase + framed chapter composite on North Rec wall + lounge ceiling dome & fixture lights!
    add_bookcase(b, -20.50, -17.20, -2.35, -1.94, wz0, wz0 + 2.25, open_face="S")
    add_framed_graphic(g_b, -16.60, -14.60, -1.95, -1.91, wz0 + 1.35, wz0 + 2.38, "S", "PDT_Graphic_Composite")
    add_ceiling_dome(b, -19.80, -5.40, ZW_C1, "PDT_Light_Warm")
    add_fixture_light("L_F1_Rec_PoolBar", -15.40, -5.40, ZW_C1 - 1.08, 1.35, 0.36, 185.0)
    add_fixture_light("L_F1_Rec_Lounge", -19.80, -5.40, ZW_C1 - 0.16, 0.46, 0.46, 165.0)

    # =========================================================================
    # FLOORS 2 & 3 — BROTHERHOOD STUDY/BEDROOM SUITES & VEINED MARBLE BATHROOMS
    # (Authentic 1910 Scroll: White Enamel Woodwork + Cream Rough Plaster + Hardwood!)
    # =========================================================================
    for fl_idx, (zm0, zm1, zw0, zw1) in enumerate([
        (ZM_F2 + 0.004, ZM_C2 - 0.006, ZW_F2 + 0.004, ZW_C2 - 0.006),
        (ZM_F3 + 0.004, ZM_C3 - 0.006, ZW_F3 + 0.004, ZW_C3 - 0.006),
    ], start=2):
        # ---------------------------------------------------------------------
        # MAIN HOUSE F2 / F3 (Exact 1910 Dunlap Plan Layout!)
        # ---------------------------------------------------------------------
        # Central E-W Corridor: v = -2.20 .. +0.60
        # North suite wall along v = +0.60 (doors into 3 front suites + East & West corner suites)
        b.add_wall_u_punched(m_in_u0, m_in_u1, 0.56, 0.70, zm0, zm1, [
            (2.10, 3.05, zm0, zm0 + 2.15),   # NW Corner Study/Bedroom
            (6.85, 7.80, zm0, zm0 + 2.15),   # North-West Front Study
            (9.85, 10.75, zm0, zm0 + 2.15),  # Center Front Suite (opens to Juliet Balcony on F2 / Portico Roof Terrace on F3!)
            (12.65, 13.60, zm0, zm0 + 2.15), # North-East Front Study
            (16.80, 17.75, zm0, zm0 + 2.15), # NE Corner Study/Bedroom
        ], "PDT_Plaster_Cream")
        # South corridor wall along v = -2.30 (flanking Grand Staircase opening at u=7.90..12.90, leaving L-turn vestibule open at u=0.40..1.82!)
        b.add_wall_u_punched(1.82, sw_u0 - 0.02, -2.35, -2.21, zm0, zm1, [
            (2.85, 3.75, zm0, zm0 + 2.15),   # SW Marble Bathroom door
            (5.55, 6.50, zm0, zm0 + 2.15),   # Linen / Study alcove
        ], "PDT_Plaster_Cream")
        b.add_wall_u_punched(sw_u1 + 0.02, m_in_u1, -2.35, -2.21, zm0, zm1, [
            (16.80, 17.75, zm0, zm0 + 2.15), # SE Corner Study/Bedroom
        ], "PDT_Plaster_Cream")
        # Cross partitions between North suites (cleanly aligned between exterior windows!)
        for pu in (5.20, 8.75, 11.85, 15.30):
            b.add_box(pu - 0.07, pu + 0.07, 0.702, m_in_v1 - 0.004, zm0, zm1, "PDT_Plaster_Cream")
        # Privacy wall separating L-turn Main<->West corridor vestibule (u=0.38..1.82) from SW Marble Bathroom (u=1.96..5.10)!
        b.add_box(1.82, 1.96, m_in_v0 + 0.004, -2.352, zm0, zm1, "PDT_Plaster_Cream")
        # Cross partition separating SW Marble Bathroom (u=1.96..5.15) from Staircase pocket
        b.add_box(5.15, 5.29, m_in_v0 + 0.004, -2.352, zm0, zm1, "PDT_Plaster_Cream")
        # Junction wall at u = 0.02 connecting Main House vestibule (v=-4.25..-2.21) cleanly to West Wing corridor (v=-4.25..-2.35)!
        b.add_wall_v_punched(U_MAIN_W + 0.04, U_MAIN_W + T_EXT - 0.02, V_MAIN_S + T_EXT + 0.024, V_WEST_N - T_EXT - 0.024, zw0 + 0.006, zm1, [
            (-4.20, -2.40, zw0 + 0.006, zm0 + 2.35),  # Wide cased corridor passage Main Vestibule <-> West Wing Corridor!
        ], "PDT_Plaster_Cream")
        # 2 crisp oak landing steps bridging West Wing (zw0) -> Main House vestibule (zm0) (inset clear of junction wall!)
        b.add_box(U_MAIN_W - 0.30, U_MAIN_W + 0.028, -4.18, -2.42, zw0 + 0.010, 0.5 * (zw0 + zm0), "PDT_Oak_Dark")
        b.add_box(U_MAIN_W + 0.056, U_MAIN_W + 0.345, -4.18, -2.42, zw0 + 0.010, zm0 - 0.010, "PDT_Oak_Dark")

        # White enamel cased corridor doorways & ajar oak bedroom doors along Main House F2/F3 corridors!
        for du0, du1 in ((2.10, 3.05), (6.85, 7.80), (9.85, 10.75), (12.65, 13.60), (16.80, 17.75)):
            add_cased_door_u(b, du0, du1, 0.56, 0.70, zm0, zm0 + 2.15, swing_dir=+1.0)
        for du0, du1 in ((2.85, 3.75), (5.55, 6.50), (16.80, 17.75)):
            add_cased_door_u(b, du0, du1, -2.35, -2.21, zm0, zm0 + 2.15, swing_dir=-1.0)

        # Populate Main House F2/F3 Suites (each richly furnished w/ dresser, rug, art, lamp & dome!) & SW Marble Bathroom!
        add_student_bedroom(b, m_in_u0 + 0.04, 5.12, 0.74, m_in_v1 - 0.04, zm0, head_side="E", desk_side="W", z_ceil=zm1, g_b=g_b)
        add_student_bedroom(b, 5.28, 8.67, 0.74, m_in_v1 - 0.04, zm0, head_side="W", desk_side="E", z_ceil=zm1, g_b=g_b)
        add_student_bedroom(b, 8.83, 11.77, 0.74, m_in_v1 - 0.04, zm0, head_side="E", desk_side="W", z_ceil=zm1, g_b=g_b)
        add_student_bedroom(b, 11.93, 15.22, 0.74, m_in_v1 - 0.04, zm0, head_side="W", desk_side="E", z_ceil=zm1, g_b=g_b)
        add_student_bedroom(b, 15.38, m_in_u1 - 0.04, 0.74, m_in_v1 - 0.04, zm0, head_side="W", desk_side="E", z_ceil=zm1, g_b=g_b)
        # Framed Phi Delta Theta Heritage Banner on NE Corner Suite solid East wall (between East windows v=1.80 & 4.45!)
        add_framed_graphic(g_b, m_in_u1 - 0.07, m_in_u1 - 0.03, 2.25, 3.65, zm0 + 1.38, zm0 + 2.24, "W", "PDT_Graphic_Banner", "PDT_Oak_Dark")
        # Framed Phi Delta Theta Heritage Banner anchoring Main House Corridor West end-wall vista!
        add_framed_graphic(g_b, m_in_u0 + 0.02, m_in_u0 + 0.06, -1.55, 0.05, zm0 + 1.20, zm0 + 2.32, "E", "PDT_Graphic_Banner", "PDT_Oak_Dark")
        add_student_bedroom(b, 13.10, m_in_u1 - 0.04, m_in_v0 + 0.04, -2.38, zm0, head_side="W", desk_side="E", z_ceil=zm1, g_b=g_b)
        # Main House White Enamel & Veined Marble Bathroom (100% private behind solid West wall: u=1.98..5.10, v=-4.90..-2.38!)
        add_marble_bathroom(b, 1.98, 5.10, m_in_v0 + 0.06, -2.38, zm0, zm1)
        # F2 Rear Service Wing Quiet Study Room (u=8.10..12.70, v=-10.95..-7.35) — zero bare rooms!
        if fl_idx == 2:
            add_rug(b, 8.95, 11.90, -10.45, -8.15, zm0)
            b.add_box(9.50, 11.35, -9.80, -8.80, zm0 + 0.72, zm0 + 0.77, "PDT_Oak_Medium")
            for lu in (9.58, 11.20):
                for lv in (-9.72, -8.90):
                    b.add_box(lu, lu + 0.07, lv, lv + 0.07, zm0 + 0.014, zm0 + 0.718, "PDT_Oak_Medium")
            add_mission_chair(b, 10.42, -10.05, zm0 + 0.014, 0.0, wood_mat="PDT_Oak_Medium", seat_mat="PDT_Fabric_Azure")
            add_mission_chair(b, 10.42, -8.55, zm0 + 0.014, 180.0, wood_mat="PDT_Oak_Medium", seat_mat="PDT_Fabric_Azure")
            add_bookcase(b, 8.15, 8.55, -10.50, -8.60, zm0, zm0 + 2.15, open_face="E", wood_mat="PDT_Oak_Medium")
            add_ceiling_dome(b, 10.42, -9.30, 6.84, "PDT_Light_Warm")
            add_fixture_light("L_F2_RearStudy", 10.42, -9.30, 6.68, 0.44, 0.44, 115.0)
        # Continuous white enamel corridor baseboards along North & South walls (strictly between door casings!)
        for bb_u0, bb_u1 in ((m_in_u0 + 0.02, 2.04), (3.11, 6.79), (7.86, 9.79), (10.81, 12.59), (13.66, 16.74), (17.81, m_in_u1 - 0.02)):
            b.add_box(bb_u0, bb_u1, 0.535, 0.556, zm0 + 0.004, zm0 + 0.14, "PDT_Enamel_White")
        for bb_u0, bb_u1 in ((1.84, 2.79), (3.81, 5.49), (6.56, sw_u0 - 0.04), (sw_u1 + 0.04, 16.74), (17.81, m_in_u1 - 0.02)):
            b.add_box(bb_u0, bb_u1, -2.206, -2.185, zm0 + 0.004, zm0 + 0.14, "PDT_Enamel_White")
        # Main House Corridor Luminaires & fixture-matched lights!
        for idx_c, cu in enumerate((4.5, 10.3, 16.0)):
            b.add_box(cu - 0.25, cu + 0.25, -1.05, -0.55, zm1 - 0.06, zm1 - 0.005, "PDT_Light_Warm")
            add_fixture_light(f"L_F{fl_idx}_Main_Corr_{idx_c}", cu, -0.80, zm1 - 0.08, 0.48, 0.48, 85.0)
        add_fixture_light(f"L_F{fl_idx}_Main_SuiteE", 17.65, 3.92, zm1 - 0.16, 0.42, 0.42, 130.0)
        add_fixture_light(f"L_F{fl_idx}_Main_SuiteC", 10.30, 3.92, zm1 - 0.16, 0.42, 0.42, 130.0)
        add_fixture_light(f"L_F{fl_idx}_Main_Bath", 3.54, -3.65, zm1 - 0.08, 0.56, 0.56, 135.0, color=(0.95, 0.98, 1.0))

        # ---------------------------------------------------------------------
        # WEST ADDITION WING F2 / F3 (Double-Loaded Corridor + 8 Suites + West Marble Bath!)
        # ---------------------------------------------------------------------
        # Central Corridor v = -4.25 .. -2.35
        b.add_wall_u_punched(w_in_u0, w_in_u1, -2.35, -2.21, zw0, zw1, [
            (-19.80, -18.85, zw0, zw0 + 2.15),  # NW Bath / Stair Vestibule
            (-16.90, -15.80, zw0, zw0 + 2.15),  # NW Stair Tower access hall
            (-13.20, -12.25, zw0, zw0 + 2.15),  # North Suite 1
            (-9.60, -8.65, zw0, zw0 + 2.15),    # North Suite 2
            (-6.00, -5.05, zw0, zw0 + 2.15),    # North Suite 3
            (-2.40, -1.45, zw0, zw0 + 2.15),    # North Suite 4
        ], "PDT_Plaster_Cream")
        b.add_wall_u_punched(w_in_u0, w_in_u1, -4.39, -4.25, zw0, zw1, [
            (-20.40, -19.45, zw0, zw0 + 2.15),  # South Suite 1
            (-16.80, -15.85, zw0, zw0 + 2.15),  # South Suite 2
            (-13.20, -12.25, zw0, zw0 + 2.15),  # South Suite 3
            (-9.60, -8.65, zw0, zw0 + 2.15),    # South Suite 4
            (-6.00, -5.05, zw0, zw0 + 2.15),    # South Suite 5
            (-2.40, -1.45, zw0, zw0 + 2.15),    # South Suite 6
        ], "PDT_Plaster_Cream")
        # North suite cross-partitions aligned cleanly between North windows (-12.75, -9.15, -5.55, -1.95)!
        for pu in (-18.20, -14.55, -10.95, -7.35, -3.75):
            b.add_box(pu - 0.07, pu + 0.07, -2.208, w_in_v1 - 0.004, zw0, zw1, "PDT_Plaster_Cream")
        # South suite cross-partitions aligned cleanly between South windows (-20.10, -16.45, -12.80, -9.15, -5.50, -1.85)!
        for pu in (-18.25, -14.60, -10.95, -7.35, -3.70):
            b.add_box(pu - 0.07, pu + 0.07, w_in_v0 + 0.004, -4.392, zw0, zw1, "PDT_Plaster_Cream")

        # White enamel cased doorways & ajar oak doors along West Wing F2/F3 corridor!
        for du0, du1 in ((-19.80, -18.85), (-13.20, -12.25), (-9.60, -8.65), (-6.00, -5.05), (-2.40, -1.45)):
            add_cased_door_u(b, du0, du1, -2.35, -2.21, zw0, zw0 + 2.15, swing_dir=+1.0)
        for du0, du1 in ((-20.40, -19.45), (-16.80, -15.85), (-13.20, -12.25), (-9.60, -8.65), (-6.00, -5.05), (-2.40, -1.45)):
            add_cased_door_u(b, du0, du1, -4.39, -4.25, zw0, zw0 + 2.15, swing_dir=-1.0)

        # Populate West Wing North Suites (4) + NW Marble Bath + NW Stair Vestibule Bench + South Suites (6)
        add_marble_bathroom(b, w_in_u0 + 0.06, -18.28, -2.18, w_in_v1 - 0.06, zw0, zw1)
        b.add_box(-18.10, -17.55, -1.10, 1.25, zw0, zw0 + 0.46, "PDT_Oak_Medium")
        add_ceiling_dome(b, -16.40, 0.05, zw1, "PDT_Light_Warm")
        for u_a, u_b in ((-14.48, -11.02), (-10.88, -7.42), (-7.28, -3.82), (-3.68, U_MAIN_W - 0.06)):
            add_student_bedroom(b, u_a, u_b, -2.18, w_in_v1 - 0.06, zw0, head_side="E", desk_side="W", z_ceil=zw1, g_b=g_b)
        for u_a, u_b in ((w_in_u0 + 0.06, -18.32), (-18.18, -14.68), (-14.52, -11.02),
                         (-10.88, -7.42), (-7.28, -3.78), (-3.62, U_MAIN_W - 0.06)):
            add_student_bedroom(b, u_a, u_b, w_in_v0 + 0.06, -4.42, zw0, head_side="W", desk_side="E", z_ceil=zw1, g_b=g_b)

        # West Wing Corridor Luminaires & fixture-matched lights!
        for idx_wc, cu in enumerate((-18.5, -13.0, -7.5, -2.5)):
            b.add_box(cu - 0.25, cu + 0.25, -3.55, -3.05, zw1 - 0.06, zw1 - 0.005, "PDT_Light_Warm")
            add_fixture_light(f"L_F{fl_idx}_West_Corr_{idx_wc}", cu, -3.30, zw1 - 0.08, 0.48, 0.48, 80.0)
        add_fixture_light(f"L_F{fl_idx}_West_Suite", -9.15, -6.68, zw1 - 0.16, 0.42, 0.42, 130.0)


# ---------------------------------------------------------------------------
# Main Assembly, Portability Verification & .blend Save
# ---------------------------------------------------------------------------
def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root_empty = bpy.data.objects.new(ROOT_EMPTY_NAME, None)
    root_empty.empty_display_type = "PLAIN_AXES"
    root_empty.location = (0.0, 0.0, 0.0)
    coll.objects.link(root_empty)

    mats = build_materials()

    ext_b = UVBuilder("PDT_Exterior", mats)
    int_b = UVBuilder("PDT_Interior", mats)
    gfx_b = UVBuilder("PDT_Graphics", mats)

    build_exterior(ext_b, coll, root_empty, mats)
    build_interior(int_b, gfx_b, coll, root_empty)

    ext_obj = ext_b.to_object(coll, root_empty, recalc=True)
    int_obj = int_b.to_object(coll, root_empty, recalc=True)
    # Graphics mesh preserves explicit outward winding & upright UVs (recalc=False!)
    gfx_obj = gfx_b.to_object(coll, root_empty, recalc=False)

    # Convert 3D FONT text object to clean mesh for 100% portable rendering across platforms
    bpy.context.view_layer.update()
    for ob in list(coll.objects):
        if ob.type == "FONT":
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.convert(target="MESH")

    # Pack all images & ensure clean zero-external portability
    bpy.ops.file.pack_all()
    bpy.ops.outliner.orphans_purge(do_recursive=True)

    ASSET_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH))

    # Compute world bounds & stats
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    mesh_objs = 0
    light_objs = 0
    for ob in coll.objects:
        if ob.type == "MESH":
            mesh_objs += 1
            total_verts += len(ob.data.vertices)
            total_faces += len(ob.data.polygons)
            for corner in ob.bound_box:
                wc = ob.matrix_world @ Vector(corner)
                for k in range(3):
                    mn[k] = min(mn[k], wc[k])
                    mx[k] = max(mx[k], wc[k])
        elif ob.type == "LIGHT":
            light_objs += 1

    h = hashlib.sha256()
    with open(ASSET_PATH, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    sha = h.hexdigest()

    print(json.dumps({
        "building_id": BUILDING_ID,
        "scene": scene.name,
        "collection": coll.name,
        "objects": len(coll.objects),
        "meshes": mesh_objs,
        "lights": light_objs,
        "verts": total_verts,
        "faces": total_faces,
        "bounds_min": [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        "bounds_max": [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        "size": [round(mx.x - mn.x, 4), round(mx.y - mn.y, 4), round(mx.z - mn.z, 4)],
        "packed_images": len(bpy.data.images),
        "external_libs": len(bpy.data.libraries),
        "sha256": sha,
    }, indent=2))


if __name__ == "__main__":
    build_all()
