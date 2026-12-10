#!/usr/bin/env python3
"""
Second-Pass Museum-Grade Builder — R132 Purdue Drug Discovery Facility
Asset ID: massing_purdue_drug_discovery_facility_fc72a4a
Address:  720 Clinic Drive, West Lafayette, IN 47907 (Purdue GIS BLDG_ABBR='DRUG', 65,400 GSF)
Architect: BSA LifeStructures (2014)

Local centered coordinates (placement_origin_xy_m = [-325.611282, -622.813446], Z >= 0.00 m).
All geometry is constructed in exact orthogonal building axes (U, V) rotated +1.3917 deg from
cardinal so every wall, pier, window bay, butterfly slope, rooftop penthouse, and interior
lab module lands to +-0.02 m on Purdue GIS DRUG with ZERO clipping, ZERO SAT, and ZERO floating.
"""
import bpy
import bmesh
import hashlib
import math
import os
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[2]
BUILDING_ID = "massing_purdue_drug_discovery_facility_fc72a4a"
ASSET_PATH = ROOT / "modular" / "buildings" / f"{BUILDING_ID}.blend"
TEX_DIR = ROOT / "audit" / BUILDING_ID / "second_pass" / "revision_r01" / "textures"

SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"

# Exact orthogonal building rotation (+1.3917 deg CCW of building +V from cardinal +Y)
THETA = math.radians(1.3916923482822878)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uv_xy(u, v):
    """Transform orthogonal building (u, v) to local centered campus (x, y)."""
    return (u * COS_T + v * SIN_T, -u * SIN_T + v * COS_T)


def uv_pt(u, v, z=0.0):
    x, y = uv_xy(u, v)
    return Vector((x, y, z))


# Basis vectors in local campus space
UX = Vector((COS_T, -SIN_T, 0.0))   # Building +U (East)
VX = Vector((SIN_T, COS_T, 0.0))    # Building +V (North)
UZ = Vector((0.0, 0.0, 1.0))        # Building +Z (Up)

# Reconciled LiDAR + Shift-Lens Vertical Datums (m above local grade Z = 0.00 m)
Z_F1_FLOOR = 0.18
Z_F1_CEIL  = 3.20
Z_F2_SLAB  = 4.88
Z_F2_FLOOR = 5.10
Z_F2_CEIL  = 8.15
Z_F3_SLAB  = 9.75
Z_F3_FLOOR = 9.97
Z_F3_CEIL  = 13.15
Z_ROOF_DECK = 15.13
Z_PARAPET   = 16.46
Z_SE_DECK   = 4.75
Z_SE_PARA   = 5.09
Z_COMM_TOP  = 10.30
Z_PENT_TOP  = 18.76
Z_STACK_TOP = 20.20

# Exact L-Shaped V-Butterfly Canopy Profile (L01 3DEP LiDAR D1)
V_VALLEY = -18.50
Z_VALLEY_TOP = 18.38
Z_VALLEY_SOF = 17.85
SLOPE_S = math.tan(math.radians(12.1))   # South wing rises 12.1 deg southward (-V)
SLOPE_N = math.tan(math.radians(6.6))    # North wing rises 6.6 deg northward (+V)


def butterfly_top_z(v):
    if v < V_VALLEY:
        return Z_VALLEY_TOP + (V_VALLEY - v) * SLOPE_S
    return Z_VALLEY_TOP + (v - V_VALLEY) * SLOPE_N


def butterfly_sof_z(v):
    return butterfly_top_z(v) - 0.53


# Standard per-floor window datums (matching P01/P02/P08 shift-lens rulers!)
WIN_BANDS = [
    # (z_sill, z_vis_top, z_tr1_top, z_head, z_lintel_top)
    (1.15, 2.98, 3.46, 3.97, 4.18),      # F1
    (6.07, 8.05, 8.53, 9.04, 9.25),      # F2
    (11.14, 13.09, 13.57, 14.08, 14.29), # F3
]


# ---------------------------------------------------------------------------
# MATERIAL LIBRARY (~48 non-flat procedural PBR + 4 packed RGBA image mats)
# ---------------------------------------------------------------------------
MATS = {}


def _new_mat(name):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m, nt, bsdf, out


def make_pbr_mat(name, col, rough=0.65, metal=0.0, spec=0.45, coat=0.0,
                 noise_scale=28.0, color_var=0.06, bump_str=0.08,
                 emit_col=None, emit_str=0.0, wave=False, wave_scale=12.0, wave_dir="X"):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.58
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    # Color variation mix so ZERO flat 2-node shaders exist
    c_lo = tuple(max(0.0, c * (1.0 - color_var)) for c in col) + (1.0,)
    c_hi = tuple(min(1.0, c * (1.0 + color_var)) for c in col) + (1.0,)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = c_lo
    mix.inputs["B"].default_value = c_hi
    if wave:
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = wave_dir
        wv.inputs["Scale"].default_value = wave_scale
        wv.inputs["Distortion"].default_value = 1.8
        wv.inputs["Detail"].default_value = 3.0
        nt.links.new(tc.outputs["UV"], wv.inputs["Vector"])
        nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
        bump_src = wv.outputs["Fac"]
    else:
        nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
        bump_src = noise.outputs["Fac"]
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    # Subtle roughness modulation
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = max(0.03, rough - 0.08)
    mr.inputs["To Max"].default_value = min(0.98, rough + 0.08)
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat

    if bump_str > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.012
        nt.links.new(bump_src, bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    if emit_col is not None and emit_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emit_col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


def make_uv_brick_mat(name, col1, col2, mortar, scale=2.2, bw=0.48, rh=0.16,
                      offset=0.5, msz=0.014, rough=0.80, bump_str=0.22):
    """UV-mapped horizontal running-bond brick / tile shader (NEVER Object coords!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = offset
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Color1"].default_value = (*col1, 1.0)
    brk.inputs["Color2"].default_value = (*col2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    brk.inputs["Mortar Size"].default_value = msz
    brk.inputs["Mortar Smooth"].default_value = 0.08
    brk.inputs["Bias"].default_value = 0.0
    brk.inputs["Brick Width"].default_value = bw
    brk.inputs["Row Height"].default_value = rh
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.blend_type = "MULTIPLY"
    mix_c.inputs["Factor"].default_value = 0.14
    nt.links.new(brk.outputs["Color"], mix_c.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_glass_mat(name, col, alpha=0.22, rough=0.06, ior=1.48, frosted=False):
    """Architectural glass using Transparent+Glossy+Principled light-path mix so sunlight enters cleanly."""
    m, nt, bsdf, out = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 60.0 if frosted else 14.0
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (min(1.0, col[0] + 0.25), min(1.0, col[1] + 0.25), min(1.0, col[2] + 0.25), 1.0)

    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = ior
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.20 if frosted else 0.78
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.06 if frosted else 0.01
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # Mix BSDF with transparent for shadow/transmission rays so bright daylight floods interior!
    mix1 = nt.nodes.new("ShaderNodeMixShader")
    mix1.inputs["Fac"].default_value = 1.0 - alpha
    nt.links.new(bsdf.outputs["BSDF"], mix1.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix1.inputs[2])

    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
    nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix2.inputs[2])
    nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
    return m


def make_image_mat(name, filename, rough=0.35, metal=0.0, emit_str=0.0, alpha_blend=False):
    m, nt, bsdf, out = _new_mat(name)
    img_path = TEX_DIR / filename
    img = bpy.data.images.load(str(img_path), check_existing=True)
    img.pack()
    img.filepath = ""  # Clear absolute filesystem path per verification standard!

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 40.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.02
    bmp.inputs["Distance"].default_value = 0.003
    nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    if emit_str > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str

    if alpha_blend:
        lp = nt.nodes.new("ShaderNodeLightPath")
        trans = nt.nodes.new("ShaderNodeBsdfTransparent")
        trans.inputs["Color"].default_value = (0.94, 0.97, 0.97, 1.0)
        mix1 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tex.outputs["Alpha"], mix1.inputs["Fac"])
        nt.links.new(trans.outputs["BSDF"], mix1.inputs[1])
        nt.links.new(bsdf.outputs["BSDF"], mix1.inputs[2])
        mix2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
        nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
        nt.links.new(trans.outputs["BSDF"], mix2.inputs[2])
        nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
    return m


def build_materials():
    # Exterior Masonry, Limestone Precast, Butterfly ACM, Roofing & Metals (calibrated from P01-P09!)
    make_uv_brick_mat("DRUG_Brick_Red", (0.15, 0.036, 0.020), (0.095, 0.022, 0.012),
                      (0.36, 0.31, 0.25), scale=1.9, bw=0.46, rh=0.14, offset=0.5, msz=0.015, rough=0.84, bump_str=0.26)
    make_pbr_mat("DRUG_Precast_Cream", (0.64, 0.58, 0.48), rough=0.68, noise_scale=18.0, color_var=0.035, bump_str=0.08)
    make_pbr_mat("DRUG_Precast_Reveal", (0.42, 0.38, 0.32), rough=0.72, noise_scale=22.0, color_var=0.04, bump_str=0.08)
    make_pbr_mat("DRUG_ACM_Champagne", (0.56, 0.52, 0.44), rough=0.32, metal=0.68, noise_scale=28.0, color_var=0.02, bump_str=0.03)
    make_pbr_mat("DRUG_ACM_Soffit", (0.70, 0.67, 0.60), rough=0.36, metal=0.42, noise_scale=24.0, color_var=0.02, bump_str=0.03)
    make_pbr_mat("DRUG_Alum_Silver", (0.56, 0.58, 0.60), rough=0.26, metal=0.82, noise_scale=44.0, color_var=0.015, bump_str=0.02)
    make_pbr_mat("DRUG_Bronze_Dark", (0.14, 0.12, 0.10), rough=0.36, metal=0.72, noise_scale=30.0, color_var=0.03, bump_str=0.03)
    make_pbr_mat("DRUG_Roof_TPO", (0.72, 0.72, 0.70), rough=0.84, noise_scale=14.0, color_var=0.03, bump_str=0.08)
    make_pbr_mat("DRUG_Penthouse_Rib", (0.76, 0.78, 0.79), rough=0.40, metal=0.38, noise_scale=30.0, color_var=0.03, bump_str=0.08)
    make_pbr_mat("DRUG_Stack_White", (0.82, 0.83, 0.83), rough=0.44, metal=0.25, noise_scale=20.0, color_var=0.03, bump_str=0.05)
    make_pbr_mat("DRUG_Areaway_Grate", (0.11, 0.12, 0.13), rough=0.52, metal=0.75, wave=True, wave_scale=42.0, wave_dir="Y", bump_str=0.24)
    make_pbr_mat("DRUG_Concrete_Walk", (0.56, 0.54, 0.50), rough=0.84, noise_scale=24.0, color_var=0.06, bump_str=0.14)
    make_pbr_mat("DRUG_Steel_Door", (0.34, 0.35, 0.36), rough=0.46, metal=0.55, noise_scale=26.0, color_var=0.04, bump_str=0.05)

    # Glazing & Spandrels
    make_glass_mat("DRUG_Glass_Clear", (0.58, 0.72, 0.74), alpha=0.20, rough=0.05, frosted=False)
    make_glass_mat("DRUG_Glass_Frosted", (0.68, 0.75, 0.76), alpha=0.68, rough=0.42, frosted=True)
    make_pbr_mat("DRUG_Spandrel_Seafoam", (0.30, 0.44, 0.44), rough=0.18, metal=0.12, coat=0.45, noise_scale=20.0, color_var=0.03, bump_str=0.02)
    make_glass_mat("DRUG_Glass_Rail", (0.62, 0.76, 0.78), alpha=0.28, rough=0.06, frosted=False)

    # Interior Architecture: Drywall, Floors, Ceilings, Millwork, Tile
    make_pbr_mat("DRUG_Drywall_Warm", (0.82, 0.80, 0.76), rough=0.76, noise_scale=32.0, color_var=0.03, bump_str=0.04)
    make_pbr_mat("DRUG_Drywall_White", (0.88, 0.88, 0.86), rough=0.74, noise_scale=34.0, color_var=0.02, bump_str=0.03)
    make_pbr_mat("DRUG_Accent_Charcoal", (0.14, 0.15, 0.16), rough=0.68, noise_scale=28.0, color_var=0.04, bump_str=0.05)
    make_pbr_mat("DRUG_Floor_LabConcrete", (0.44, 0.40, 0.34), rough=0.34, spec=0.55, coat=0.25, noise_scale=8.5, color_var=0.14, bump_str=0.08)
    make_uv_brick_mat("DRUG_Floor_Tile_Tan", (0.58, 0.53, 0.46), (0.54, 0.49, 0.42),
                      (0.36, 0.33, 0.29), scale=1.6, bw=0.50, rh=0.50, offset=0.0, msz=0.016, rough=0.38, bump_str=0.10)
    make_pbr_mat("DRUG_Carpet_Commons", (0.42, 0.41, 0.39), rough=0.90, wave=True, wave_scale=18.0, wave_dir="Y", color_var=0.10, bump_str=0.18)
    make_pbr_mat("DRUG_Carpet_Office", (0.28, 0.30, 0.34), rough=0.92, noise_scale=52.0, color_var=0.08, bump_str=0.16)
    make_uv_brick_mat("DRUG_Ceiling_ACT", (0.86, 0.86, 0.84), (0.84, 0.84, 0.82),
                      (0.62, 0.62, 0.60), scale=1.2, bw=0.60, rh=1.20, offset=0.0, msz=0.022, rough=0.82, bump_str=0.10)
    make_uv_brick_mat("DRUG_Restroom_Tile", (0.64, 0.63, 0.60), (0.60, 0.59, 0.56),
                      (0.38, 0.37, 0.35), scale=3.2, bw=0.50, rh=0.50, offset=0.0, msz=0.018, rough=0.36, bump_str=0.10)
    make_pbr_mat("DRUG_Wood_Walnut", (0.20, 0.10, 0.052), rough=0.38, coat=0.20, noise_scale=22.0, color_var=0.045, bump_str=0.05)
    make_pbr_mat("DRUG_Wood_Cherry", (0.34, 0.16, 0.075), rough=0.36, coat=0.22, noise_scale=24.0, color_var=0.045, bump_str=0.05)
    make_pbr_mat("DRUG_Wood_Oak", (0.46, 0.32, 0.18), rough=0.42, noise_scale=24.0, color_var=0.045, bump_str=0.05)
    make_pbr_mat("DRUG_Baseboard_Rubber", (0.18, 0.18, 0.19), rough=0.62, noise_scale=36.0, color_var=0.04, bump_str=0.04)

    # Laboratory Casework, Epoxy, Fume Hoods & Equipment (calibrated from P12, P13, P15!)
    make_pbr_mat("DRUG_Lab_Taupe", (0.56, 0.54, 0.47), rough=0.42, metal=0.18, noise_scale=30.0, color_var=0.04, bump_str=0.04)
    make_pbr_mat("DRUG_Lab_Shelf_White", (0.82, 0.81, 0.78), rough=0.44, metal=0.15, noise_scale=28.0, color_var=0.03, bump_str=0.04)
    make_pbr_mat("DRUG_Epoxy_Black", (0.045, 0.048, 0.052), rough=0.28, spec=0.55, coat=0.25, noise_scale=32.0, color_var=0.05, bump_str=0.03)
    make_pbr_mat("DRUG_Stainless", (0.68, 0.70, 0.72), rough=0.24, metal=0.88, noise_scale=42.0, color_var=0.03, bump_str=0.03)
    make_pbr_mat("DRUG_Chrome", (0.82, 0.84, 0.86), rough=0.12, metal=0.96, noise_scale=48.0, color_var=0.02, bump_str=0.02)
    make_pbr_mat("DRUG_Lab_Instrument", (0.76, 0.78, 0.80), rough=0.36, metal=0.22, noise_scale=26.0, color_var=0.04, bump_str=0.04)
    make_pbr_mat("DRUG_Valve_Green", (0.08, 0.52, 0.22), rough=0.38, noise_scale=30.0, color_var=0.05, bump_str=0.03)
    make_pbr_mat("DRUG_Valve_Orange", (0.82, 0.28, 0.06), rough=0.38, noise_scale=30.0, color_var=0.05, bump_str=0.03)
    make_pbr_mat("DRUG_Valve_Yellow", (0.84, 0.68, 0.08), rough=0.38, noise_scale=30.0, color_var=0.05, bump_str=0.03)
    make_pbr_mat("DRUG_Valve_Blue", (0.10, 0.34, 0.72), rough=0.38, noise_scale=30.0, color_var=0.05, bump_str=0.03)
    make_pbr_mat("DRUG_Reagent_Amber", (0.34, 0.14, 0.03), rough=0.14, coat=0.50, noise_scale=28.0, color_var=0.06, bump_str=0.02)
    make_pbr_mat("DRUG_Reagent_Cyan", (0.14, 0.52, 0.68), rough=0.16, coat=0.45, noise_scale=28.0, color_var=0.06, bump_str=0.02)

    # Furniture, Upholstery, Restroom & Emissive Fixtures (calibrated from P11, P14!)
    make_pbr_mat("DRUG_Lounge_Grey", (0.20, 0.21, 0.23), rough=0.88, noise_scale=68.0, color_var=0.05, bump_str=0.14)
    make_pbr_mat("DRUG_Lounge_Back", (0.44, 0.42, 0.39), rough=0.88, noise_scale=74.0, color_var=0.06, bump_str=0.16)
    make_pbr_mat("DRUG_Chair_OliveGold", (0.48, 0.42, 0.16), rough=0.80, noise_scale=58.0, color_var=0.08, bump_str=0.12)
    make_pbr_mat("DRUG_Chair_Navy", (0.10, 0.18, 0.34), rough=0.84, noise_scale=56.0, color_var=0.08, bump_str=0.12)
    make_pbr_mat("DRUG_Table_White", (0.90, 0.90, 0.88), rough=0.30, coat=0.20, noise_scale=34.0, color_var=0.02, bump_str=0.02)
    make_pbr_mat("DRUG_Porcelain", (0.92, 0.92, 0.91), rough=0.14, spec=0.60, coat=0.38, noise_scale=34.0, color_var=0.02, bump_str=0.02)
    make_pbr_mat("DRUG_Mirror", (0.88, 0.90, 0.92), rough=0.04, metal=0.96, noise_scale=48.0, color_var=0.02, bump_str=0.01)
    make_pbr_mat("DRUG_Stall_Partition", (0.74, 0.73, 0.70), rough=0.48, noise_scale=32.0, color_var=0.03, bump_str=0.04)
    make_pbr_mat("DRUG_Stair_Concrete", (0.52, 0.51, 0.49), rough=0.78, noise_scale=24.0, color_var=0.06, bump_str=0.12)
    make_pbr_mat("DRUG_Purdue_Gold", (0.74, 0.58, 0.24), rough=0.30, metal=0.75, noise_scale=32.0, color_var=0.04, bump_str=0.03)
    make_pbr_mat("DRUG_Screen_Dark", (0.025, 0.03, 0.04), rough=0.14, coat=0.35, noise_scale=38.0, color_var=0.03, bump_str=0.01)
    make_pbr_mat("DRUG_Whiteboard", (0.93, 0.94, 0.94), rough=0.16, coat=0.40, noise_scale=36.0, color_var=0.02, bump_str=0.01)
    make_pbr_mat("DRUG_Troffer_Glow", (0.97, 0.97, 0.94), rough=0.22, emit_col=(0.98, 0.97, 0.93), emit_str=2.6, noise_scale=38.0, color_var=0.02, bump_str=0.02)
    make_pbr_mat("DRUG_Warm_Glow", (0.98, 0.93, 0.82), rough=0.24, emit_col=(1.0, 0.92, 0.76), emit_str=3.0, noise_scale=38.0, color_var=0.02, bump_str=0.02)
    make_pbr_mat("DRUG_Exit_Green", (0.08, 0.72, 0.24), rough=0.22, emit_col=(0.14, 0.96, 0.32), emit_str=2.6, noise_scale=30.0, color_var=0.03, bump_str=0.02)

    # 4 Packed High-Resolution RGBA Image Materials
    make_image_mat("DRUG_Lobby_Sign", "drug_lobby_sign.png", rough=0.30, metal=0.25, emit_str=0.12)
    make_image_mat("DRUG_Conf_Screen", "drug_conference_screen.png", rough=0.16, emit_str=0.85)
    make_image_mat("DRUG_Poster_Atlas", "drug_posters_atlas.png", rough=0.34)
    make_image_mat("DRUG_Frosted_Stripes", "drug_frosted_stripes.png", rough=0.26, alpha_blend=True)


# ---------------------------------------------------------------------------
# ZERO-DEFECT BMESH BUILDER IN ORTHOGONAL (U, V, Z) BUILDING SPACE
# ---------------------------------------------------------------------------
class BMeshBag:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map = {}
        self.mats = []

    def mat_idx(self, mat_name):
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mats)
            self.mats.append(MATS[mat_name])
        return self.mat_map[mat_name]

    def _add_face(self, verts, mi, uvs=None):
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mi
        if uvs is not None:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        return f

    def add_box_uv(self, u0, u1, v0, v1, z0, z1, mat_name, face_mats=None, uv_scale=1.0):
        """Closed axis-aligned box in (u, v, z) space transformed to local campus (x, y, z)
        with verified outward normals and proper horizontal world-scale UVs!
        face_mats order: [bottom(-Z), top(+Z), south(-V), north(+V), west(-U), east(+U)]
        """
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        corners = [
            uv_pt(u0, v0, z0), uv_pt(u1, v0, z0), uv_pt(u1, v1, z0), uv_pt(u0, v1, z0),
            uv_pt(u0, v0, z1), uv_pt(u1, v0, z1), uv_pt(u1, v1, z1), uv_pt(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in corners]
        du, dv, dz = (u1 - u0) * uv_scale, (v1 - v0) * uv_scale, (z1 - z0) * uv_scale
        f_defs = [
            ((vs[0], vs[3], vs[2], vs[1]), ((0, 0), (0, dv), (du, dv), (du, 0))),       # -Z
            ((vs[4], vs[5], vs[6], vs[7]), ((0, 0), (du, 0), (du, dv), (0, dv))),       # +Z
            ((vs[0], vs[1], vs[5], vs[4]), ((0, 0), (du, 0), (du, dz), (0, dz))),       # -V (South)
            ((vs[2], vs[3], vs[7], vs[6]), ((0, 0), (du, 0), (du, dz), (0, dz))),       # +V (North)
            ((vs[3], vs[0], vs[4], vs[7]), ((0, 0), (dv, 0), (dv, dz), (0, dz))),       # -U (West)
            ((vs[1], vs[2], vs[6], vs[5]), ((0, 0), (dv, 0), (dv, dz), (0, dz))),       # +U (East)
        ]
        fm = face_mats if face_mats else [mat_name] * 6
        for (fv, uvs), mn in zip(f_defs, fm):
            self._add_face(fv, self.mat_idx(mn), uvs)

    def add_sloped_box_uv(self, u0, u1, v0, v1, z_bot_fn, z_top_fn, mat_name, face_mats=None, uv_scale=1.0):
        """Closed hexahedron in (u, v) whose bottom & top Z vary linearly with v (butterfly roof/clerestory!)."""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5:
            return
        zb0, zb1 = z_bot_fn(v0), z_bot_fn(v1)
        zt0, zt1 = z_top_fn(v0), z_top_fn(v1)
        corners = [
            uv_pt(u0, v0, zb0), uv_pt(u1, v0, zb0), uv_pt(u1, v1, zb1), uv_pt(u0, v1, zb1),
            uv_pt(u0, v0, zt0), uv_pt(u1, v0, zt0), uv_pt(u1, v1, zt1), uv_pt(u0, v1, zt1),
        ]
        vs = [self.bm.verts.new(p) for p in corners]
        du, dv = (u1 - u0) * uv_scale, (v1 - v0) * uv_scale
        dz0, dz1 = max(0.05, (zt0 - zb0) * uv_scale), max(0.05, (zt1 - zb1) * uv_scale)
        f_defs = [
            ((vs[0], vs[3], vs[2], vs[1]), ((0, 0), (0, dv), (du, dv), (du, 0))),
            ((vs[4], vs[5], vs[6], vs[7]), ((0, 0), (du, 0), (du, dv), (0, dv))),
            ((vs[0], vs[1], vs[5], vs[4]), ((0, 0), (du, 0), (du, dz0), (0, dz0))),
            ((vs[2], vs[3], vs[7], vs[6]), ((0, 0), (du, 0), (du, dz1), (0, dz1))),
            ((vs[3], vs[0], vs[4], vs[7]), ((0, 0), (dv, 0), (dv, dz0), (0, dz1))),
            ((vs[1], vs[2], vs[6], vs[5]), ((0, 0), (dv, 0), (dv, dz1), (0, dz0))),
        ]
        fm = face_mats if face_mats else [mat_name] * 6
        for (fv, uvs), mn in zip(f_defs, fm):
            self._add_face(fv, self.mat_idx(mn), uvs)

    def add_art_box_uv(self, u0, u1, v0, v1, z0, z1, mat_art, mat_frame, face_dir, uv_rect=(0, 0, 1, 1)):
        """Right-reading UV-mapped signage/poster/screen panel (ZERO mirrored UVs!).
        face_dir: '+U', '-U', '+V', '-V' (direction the front art face points).
        """
        corners = [
            uv_pt(u0, v0, z0), uv_pt(u1, v0, z0), uv_pt(u1, v1, z0), uv_pt(u0, v1, z0),
            uv_pt(u0, v0, z1), uv_pt(u1, v0, z1), uv_pt(u1, v1, z1), uv_pt(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in corners]
        ua, va, ub, vb = uv_rect
        art_uv = ((ua, va), (ub, va), (ub, vb), (ua, vb))
        mi_a = self.mat_idx(mat_art)
        mi_f = self.mat_idx(mat_frame)
        f_map = {
            "-Z": (vs[0], vs[3], vs[2], vs[1]),
            "+Z": (vs[4], vs[5], vs[6], vs[7]),
            "-V": (vs[0], vs[1], vs[5], vs[4]),  # viewer looking +V sees left=u0, right=u1 -> right-reading!
            "+V": (vs[2], vs[3], vs[7], vs[6]),  # viewer looking -V sees left=u1, right=u0 -> right-reading!
            "-U": (vs[3], vs[0], vs[4], vs[7]),  # viewer looking +U sees left=v1, right=v0 -> right-reading!
            "+U": (vs[1], vs[2], vs[6], vs[5]),  # viewer looking -U sees left=v0, right=v1 -> right-reading!
        }
        for key, fv in f_map.items():
            if key == face_dir:
                self._add_face(fv, mi_a, art_uv)
            else:
                self._add_face(fv, mi_f, ((0, 0), (1, 0), (1, 1), (0, 1)))

    def add_cyl_uv(self, p0_uvz, p1_uvz, r0, r1, segs, mat_name, cap0=True, cap1=True):
        """Closed or open cylinder between two (u, v, z) endpoints."""
        p0 = uv_pt(*p0_uvz)
        p1 = uv_pt(*p1_uvz)
        axis = p1 - p0
        L = axis.length
        if L < 1e-5:
            return
        ez = axis / L
        ref = Vector((1.0, 0.0, 0.0)) if abs(ez.x) < 0.85 else Vector((0.0, 1.0, 0.0))
        ex = ref.cross(ez).normalized()
        ey = ez.cross(ex).normalized()
        ring0, ring1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            d = ex * ca + ey * sa
            ring0.append(self.bm.verts.new(p0 + d * r0))
            ring1.append(self.bm.verts.new(p1 + d * r1))
        mi = self.mat_idx(mat_name)
        for i in range(segs):
            ni = (i + 1) % segs
            self._add_face((ring0[i], ring0[ni], ring1[ni], ring1[i]), mi,
                           ((i / segs, 0), ((i + 1) / segs, 0), ((i + 1) / segs, L), (i / segs, L)))
        if cap0:
            self._add_face(tuple(reversed(ring0)), mi, [(0.5 + 0.5 * math.cos(2 * math.pi * i / segs),
                                                         0.5 + 0.5 * math.sin(2 * math.pi * i / segs)) for i in range(segs)])
        if cap1:
            self._add_face(tuple(ring1), mi, [(0.5 + 0.5 * math.cos(2 * math.pi * i / segs),
                                               0.5 + 0.5 * math.sin(2 * math.pi * i / segs)) for i in range(segs)])

    def add_wall_openings_uv(self, axis, fixed0, fixed1, s0, s1, z0, z1, openings,
                             mat_ext, mat_int, mat_jamb=None, uv_scale=1.0):
        """Build a clean watertight orthogonal wall with rectangular openings (ZERO overlap, ZERO SAT!).
        axis == 'U': wall runs along U in [s0, s1], thickness along V in [fixed0, fixed1].
        axis == 'V': wall runs along V in [s0, s1], thickness along U in [fixed0, fixed1].
        openings: list of (oa, ob, za, zb) strictly inside [s0, s1] x [z0, z1].
        """
        mj = mat_jamb or mat_ext
        # Collect sorted unique split coordinates along S and Z
        ss = sorted({s0, s1} | {c for oa, ob, _, _ in openings for c in (max(s0, oa), min(s1, ob))})
        zs = sorted({z0, z1} | {c for _, _, za, zb in openings for c in (max(z0, za), min(z1, zb))})

        def is_open(sm, zm):
            for oa, ob, za, zb in openings:
                if oa < sm < ob and za < zm < zb:
                    return True
            return False

        # Merge contiguous horizontal solid strips per Z-band to minimize face count & eliminate internal seams
        for zi in range(len(zs) - 1):
            za, zb = zs[zi], zs[zi + 1]
            if zb - za < 1e-4:
                continue
            zm = 0.5 * (za + zb)
            run_a = None
            for si in range(len(ss) - 1):
                sa, sb = ss[si], ss[si + 1]
                if sb - sa < 1e-4:
                    continue
                if not is_open(0.5 * (sa + sb), zm):
                    if run_a is None:
                        run_a = sa
                    run_b = sb
                else:
                    if run_a is not None:
                        self._emit_wall_seg(axis, fixed0, fixed1, run_a, run_b, za, zb, mat_ext, mat_int, mj, uv_scale)
                        run_a = None
            if run_a is not None:
                self._emit_wall_seg(axis, fixed0, fixed1, run_a, run_b, za, zb, mat_ext, mat_int, mj, uv_scale)

    def _emit_wall_seg(self, axis, f0, f1, sa, sb, za, zb, mat_ext, mat_int, mat_jamb, uv_scale):
        if axis == "U":
            # faces: [-Z, +Z, -V, +V, -U, +U]
            fm = [mat_jamb, mat_jamb, mat_ext, mat_int, mat_jamb, mat_jamb]
            self.add_box_uv(sa, sb, f0, f1, za, zb, mat_ext, face_mats=fm, uv_scale=uv_scale)
        else:
            fm = [mat_jamb, mat_jamb, mat_jamb, mat_jamb, mat_ext, mat_int]
            self.add_box_uv(f0, f1, sa, sb, za, zb, mat_ext, face_mats=fm, uv_scale=uv_scale)

    def to_object(self, col, parent_empty):
        me = bpy.data.meshes.new(f"{self.name}_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        col.objects.link(obj)
        obj.parent = parent_empty
        return obj


# ---------------------------------------------------------------------------
# EXTERIOR WINDOW, CURTAINWALL, PIER, BUTTERFLY & ROOF HELPERS
# ---------------------------------------------------------------------------
WALL_T = 0.36  # 36 cm exterior masonry cavity wall (cleanly absorbs 15 cm exterior reveal + interior drywall!)


def add_oriented_wall(bag, axis, f0, f1, s0, s1, z0, z1, openings, ext_is_lo,
                      mat_ext="DRUG_Brick_Red", mat_int="DRUG_Drywall_Warm", mat_jamb=None):
    """Wrapper ensuring mat_ext ALWAYS faces outward regardless of side (-U/+U or -V/+V)."""
    m_lo = mat_ext if ext_is_lo else mat_int
    m_hi = mat_int if ext_is_lo else mat_ext
    bag.add_wall_openings_uv(axis, f0, f1, s0, s1, z0, z1, openings, m_lo, m_hi, mat_jamb or mat_ext)


def add_lab_window_unit(bag_glz, bag_ext, axis, wall_ext, ext_sign, s0, s1, z0, z1,
                        n_cols=4, has_transoms=True, add_sill=True, add_lintel=True,
                        z_vis_top=None, z_tr1_top=None):
    """Add recessed silver-anodized aluminum lab/office window (clear vision + 2 stacked frosted transoms)
    plus cream precast lintel & sill cleanly proud of exterior brick -> ZERO SAT!
    wall_ext: exterior brick coordinate along fixed axis; ext_sign: -1 if exterior is -axis, +1 if +axis.
    """
    # Frame sits recessed 14 cm inside the 36 cm wall, strictly 10 mm clear of brick jambs -> ZERO SAT!
    in_dir = -ext_sign
    f_front = wall_ext + in_dir * 0.14
    f_back  = wall_ext + in_dir * 0.26
    g_lo    = wall_ext + in_dir * 0.19
    g_hi    = wall_ext + in_dir * 0.21
    f0, f1 = min(f_front, f_back), max(f_front, f_back)
    gl0, gl1 = min(g_lo, g_hi), max(g_lo, g_hi)
    sa, sb = s0 + 0.010, s1 - 0.010
    za, zb = z0 + 0.010, z1 - 0.010
    mt = 0.065  # perimeter & mullion bar width

    def box(fa, fb, x0, x1, ha, hb, mat):
        if axis == "V":
            bag_glz.add_box_uv(fa, fb, x0, x1, ha, hb, mat)
        else:
            bag_glz.add_box_uv(x0, x1, fa, fb, ha, hb, mat)

    # Outer perimeter aluminum frame (strictly non-overlapping top/bot vs left/right!)
    box(f0, f1, sa, sb, za, za + mt, "DRUG_Alum_Silver")
    box(f0, f1, sa, sb, zb - mt, zb, "DRUG_Alum_Silver")
    box(f0, f1, sa, sa + mt, za + mt + 0.008, zb - mt - 0.008, "DRUG_Alum_Silver")
    box(f0, f1, sb - mt, sb, za + mt + 0.008, zb - mt - 0.008, "DRUG_Alum_Silver")

    # Interior horizontal wood/precast window stool + side casings flush on interior face (ZERO exposed brick indoors!)
    st_in = wall_ext + in_dir * 0.35
    st_mid = wall_ext + in_dir * 0.27
    s_lo, s_hi = min(st_in, st_mid), max(st_in, st_mid)
    if axis == "V":
        bag_ext.add_box_uv(s_lo, s_hi, sa, sb, za, za + 0.032, "DRUG_Precast_Cream")
    else:
        bag_ext.add_box_uv(sa, sb, s_lo, s_hi, za, za + 0.032, "DRUG_Precast_Cream")

    # Vertical mullions (center structural mullion wider on 4-lite bays, matching P01/D3!)
    inner_w = (sb - mt) - (sa + mt)
    col_edges = [sa + mt]
    for ci in range(1, n_cols):
        mc = sa + mt + inner_w * (ci / n_cols)
        mw = 0.048 if (n_cols == 4 and ci == 2) else 0.030
        box(f0, f1, mc - mw, mc + mw, za + mt + 0.008, zb - mt - 0.008, "DRUG_Alum_Silver")
        col_edges.append(mc - mw)
        col_edges.append(mc + mw)
    col_edges.append(sb - mt)

    # Horizontal transom bars & glass panes (clear lower vision + 2 stacked frosted upper rows!)
    if has_transoms and z_vis_top and z_tr1_top:
        z_rows = [
            (za + mt + 0.008, z_vis_top - 0.032, "DRUG_Glass_Clear"),
            (z_vis_top + 0.032, z_tr1_top - 0.028, "DRUG_Glass_Frosted"),
            (z_tr1_top + 0.028, zb - mt - 0.008, "DRUG_Glass_Frosted"),
        ]
        for zbar, bh in [(z_vis_top, 0.028), (z_tr1_top, 0.024)]:
            for ci in range(n_cols):
                ca_c, cb_c = col_edges[2 * ci] + 0.008, col_edges[2 * ci + 1] - 0.008
                box(f0, f1, ca_c, cb_c, zbar - bh, zbar + bh, "DRUG_Alum_Silver")
    else:
        z_rows = [(za + mt + 0.008, zb - mt - 0.008, "DRUG_Glass_Clear")]

    for ci in range(n_cols):
        ca_c, cb_c = col_edges[2 * ci] + 0.008, col_edges[2 * ci + 1] - 0.008
        for ha, hb, gmat in z_rows:
            if hb > ha + 0.02 and cb_c > ca_c + 0.02:
                box(gl0, gl1, ca_c, cb_c, ha, hb, gmat)

    # Projecting cream precast lintel & sill strictly 12 mm proud of exterior brick -> ZERO SAT!
    p_a = wall_ext + ext_sign * 0.012
    p_b = wall_ext + ext_sign * 0.068
    pa0, pa1 = min(p_a, p_b), max(p_a, p_b)
    if add_lintel:
        if axis == "V":
            bag_ext.add_box_uv(pa0, pa1, s0 - 0.08, s1 + 0.08, z1 + 0.010, z1 + 0.22, "DRUG_Precast_Cream")
        else:
            bag_ext.add_box_uv(s0 - 0.08, s1 + 0.08, pa0, pa1, z1 + 0.010, z1 + 0.22, "DRUG_Precast_Cream")
    if add_sill:
        if axis == "V":
            bag_ext.add_box_uv(pa0, pa1, s0 - 0.06, s1 + 0.06, z0 - 0.24, z0 - 0.010, "DRUG_Precast_Cream")
        else:
            bag_ext.add_box_uv(s0 - 0.06, s1 + 0.06, pa0, pa1, z0 - 0.24, z0 - 0.010, "DRUG_Precast_Cream")


def add_precast_band(bag, axis, wall_ext, ext_sign, s0, s1, z0, z1, proud=0.055, mat="DRUG_Precast_Cream"):
    """Continuous proud architectural precast band (plinth, belt course, coping) -> strictly 12 mm clear of brick!"""
    pa = wall_ext + ext_sign * 0.012
    pb = wall_ext + ext_sign * proud
    p0, p1 = min(pa, pb), max(pa, pb)
    if axis == "V":
        bag.add_box_uv(p0, p1, s0, s1, z0, z1, mat)
    else:
        bag.add_box_uv(s0, s1, p0, p1, z0, z1, mat)


def build_exterior(bag_ext, bag_roof, bag_glz):
    # Main 3-Story Footprint Bounds in Orthogonal (U, V):
    U_W, U_E = -16.62, 16.69
    V_S, V_N = -23.02, 20.22
    # NW Projecting Block: U = -14.52..+3.49, V = +20.22..+24.21
    U_NW_W, U_NW_E, V_NW_N = -14.52, 3.49, 24.21
    # SE 1-Story Wing: U = +16.69..+20.03, V = -23.02..-8.82, Z = 0..5.09
    U_SE_E, V_SE_N = 20.03, -8.82

    # --- 1. WEST 3-STORY MAIN WALL (U = -16.62..-16.26, V = -23.02..+20.22) ---
    # Bays W1..W4 on V = -4.2..+20.22 + Commons opening V = -17.6..-4.7 (F1-F2 open to Commons box!)
    # + F3 Terrace windows V = -17.0..-5.4 + West Main Entrance V = -22.2..-18.6!
    west_bays = [(14.40, 19.10), (8.12, 12.82), (1.84, 6.54), (-3.95, 0.26)]
    west_ops = []
    for va, vb in west_bays:
        for fl, (zs, zv, zt1, zh, _) in enumerate(WIN_BANDS):
            west_ops.append((va, vb, zs, zh))
            add_lab_window_unit(bag_glz, bag_ext, "V", U_W, -1, va, vb, zs, zh, n_cols=4,
                                has_transoms=True, add_sill=(fl > 0), add_lintel=True,
                                z_vis_top=zv, z_tr1_top=zt1)
    # Open 2-story portal into projecting Commons Box (V = -17.60..-5.00, Z = 0.00..9.75 -> flush floor, 0 SAT!)
    west_ops.append((-17.60, -5.00, 0.0, 9.75))
    # F3 Setback Terrace glazing bays (V = -16.90..-11.60 and -10.90..-5.60, Z = 10.30..14.08)
    for va, vb in [(-16.90, -11.60), (-10.90, -5.60)]:
        west_ops.append((va, vb, 10.35, 14.08))
        add_lab_window_unit(bag_glz, bag_ext, "V", U_W, -1, va, vb, 10.35, 14.08, n_cols=4,
                            has_transoms=True, add_sill=False, add_lintel=True,
                            z_vis_top=13.09, z_tr1_top=13.57)
    # West Main Entrance Bay (V = -22.00..-18.80: F1 double doors + F2/F3 2-lite vertical glazed slot!)
    west_ops.append((-22.00, -18.80, 0.18, 3.97))
    west_ops.append((-21.60, -19.20, 6.07, 9.04))
    west_ops.append((-21.60, -19.20, 11.14, 14.08))
    add_lab_window_unit(bag_glz, bag_ext, "V", U_W, -1, -21.60, -19.20, 6.07, 9.04, n_cols=2,
                        has_transoms=True, add_sill=True, add_lintel=True, z_vis_top=8.05, z_tr1_top=8.53)
    add_lab_window_unit(bag_glz, bag_ext, "V", U_W, -1, -21.60, -19.20, 11.14, 14.08, n_cols=2,
                        has_transoms=True, add_sill=True, add_lintel=True, z_vis_top=13.09, z_tr1_top=13.57)
    # Seafoam spandrel panels linking West Entry vertical slot (Z = 4.05..5.95 & 9.12..11.02)
    for za, zb in [(4.24, 5.76), (9.32, 10.82)]:
        bag_glz.add_box_uv(U_W - 0.04, U_W - 0.012, -21.60, -19.20, za, zb, "DRUG_Spandrel_Seafoam")
    # Recessed West Main Entrance double glass doors + sidelights + transom (0 SAT & grounded!)
    bag_glz.add_box_uv(U_W + 0.14, U_W + 0.26, -21.98, -18.82, 3.90, 3.96, "DRUG_Alum_Silver")
    for dv_m in (-21.95, -21.30, -20.40, -19.50, -18.85):
        bag_glz.add_box_uv(U_W + 0.14, U_W + 0.26, dv_m - 0.035, dv_m + 0.035, 0.16, 3.89, "DRUG_Alum_Silver")
    for da, db in [(-21.91, -21.34), (-21.26, -20.44), (-20.36, -19.54), (-19.46, -18.89)]:
        bag_glz.add_box_uv(U_W + 0.14, U_W + 0.26, da, db, 2.38, 2.46, "DRUG_Alum_Silver")
        bag_glz.add_box_uv(U_W + 0.19, U_W + 0.21, da - 0.015, db + 0.015, 0.22, 2.41, "DRUG_Glass_Clear")
        bag_glz.add_box_uv(U_W + 0.19, U_W + 0.21, da - 0.015, db + 0.015, 2.43, 3.93, "DRUG_Glass_Clear")
    # Vertical brushed-aluminum door pulls on double doors
    for py_h in (-20.49, -20.31):
        bag_glz.add_cyl_uv((U_W + 0.09, py_h, 0.96), (U_W + 0.09, py_h, 1.54), 0.015, 0.015, 10, "DRUG_Chrome")
        for pz_h in (1.02, 1.48):
            bag_glz.add_cyl_uv((U_W + 0.10, py_h, pz_h), (U_W + 0.20, py_h, pz_h), 0.012, 0.012, 8, "DRUG_Chrome")
    # Suspended Flat Glass & Steel Entrance Canopy (Z = +3.30..+3.48 m, projecting 2.3 m W on 2 diagonal tie-rods, P02/P05!)
    bag_roof.add_box_uv(U_W - 2.35, U_W + 0.02, -22.50, -18.30, 3.32, 3.44, "DRUG_Alum_Silver")
    bag_glz.add_box_uv(U_W - 2.25, U_W - 0.10, -22.38, -18.42, 3.435, 3.485, "DRUG_Glass_Clear")
    for vy_tr in (-21.85, -18.95):
        bag_roof.add_cyl_uv((U_W - 1.95, vy_tr, 3.43), (U_W + 0.02, vy_tr, 4.62), 0.022, 0.022, 8, "DRUG_Alum_Silver")
    # 2 Warm Vertical Entry Wall Sconces flanking doors + 3 F3 Terrace Wall-Wash Sconces (grounded to brick!)
    for vy_sc in (-22.35, -18.45):
        bag_ext.add_box_uv(U_W - 0.12, U_W + 0.01, vy_sc - 0.06, vy_sc + 0.06, 1.85, 2.35, "DRUG_Alum_Silver")
        bag_ext.add_box_uv(U_W - 0.145, U_W - 0.115, vy_sc - 0.04, vy_sc + 0.04, 1.90, 2.30, "DRUG_Warm_Glow")
    for vy_t3 in (-14.25, -11.25, -8.25):
        bag_ext.add_box_uv(U_W - 0.14, U_W + 0.01, vy_t3 - 0.03, vy_t3 + 0.03, 14.70, 14.80, "DRUG_Alum_Silver")
        bag_ext.add_cyl_uv((U_W - 0.14, vy_t3, 14.62), (U_W - 0.14, vy_t3, 14.88), 0.08, 0.08, 12, "DRUG_Alum_Silver")
        bag_ext.add_cyl_uv((U_W - 0.14, vy_t3, 14.59), (U_W - 0.14, vy_t3, 14.625), 0.07, 0.07, 12, "DRUG_Warm_Glow")

    add_oriented_wall(bag_ext, "V", U_W, U_W + WALL_T, V_S, V_N, 0.0, Z_PARAPET, west_ops, ext_is_lo=True)
    # West cream precast plinth, belts & stepped parapet coping (clean 20 mm clearance from Commons brick pier -> 0 SAT!)
    add_precast_band(bag_ext, "V", U_W, -1, -4.54, V_N - 0.01, 0.0, 1.14, proud=0.055)
    for zb0, zb1 in [(5.03, 5.15), (10.27, 10.39), (15.31, 15.43)]:
        add_precast_band(bag_ext, "V", U_W, -1, -4.54, V_N - 0.01, zb0, zb1, proud=0.045)
    add_precast_band(bag_ext, "V", U_W, -1, V_S + 0.01, V_N - 0.01, 15.91, 16.28, proud=0.055)
    add_precast_band(bag_ext, "V", U_W, -1, V_S + 0.01, V_N - 0.01, 16.29, 16.48, proud=0.095)

    # West Ground-Level Basement Mechanical Areaway Curb & Bar-Grating (Ring 1, Z = 0.00..+0.20 m — NEVER < 0!)
    bag_ext.add_box_uv(-19.12, -18.74, -2.42, 19.56, 0.0, 0.20, "DRUG_Precast_Cream")
    bag_ext.add_box_uv(-18.73, U_W - 0.08, -2.42, -2.04, 0.0, 0.20, "DRUG_Precast_Cream")
    bag_ext.add_box_uv(-18.73, U_W - 0.08, 19.18, 19.56, 0.0, 0.20, "DRUG_Precast_Cream")
    bag_ext.add_box_uv(-18.73, U_W - 0.08, -2.03, 19.17, 0.0, 0.055, "DRUG_Areaway_Grate")

    # --- 2. EAST 3-STORY MAIN WALL (U = +16.33..+16.69, V = -23.02..+20.22) ---
    # 4 wide 4-lite bays (E1-E4) + 1 half-width 2-lite NE bay (E5) + F2/F3 South Office & SE Conf above 1-story roof!
    east_4bays = [(-7.95, -3.25), (-1.67, 3.03), (4.61, 9.31), (10.89, 15.59)]
    east_ops = []
    for va, vb in east_4bays:
        for fl, (zs, zv, zt1, zh, _) in enumerate(WIN_BANDS):
            east_ops.append((va, vb, zs, zh))
            add_lab_window_unit(bag_glz, bag_ext, "V", U_E, +1, va, vb, zs, zh, n_cols=4,
                                has_transoms=True, add_sill=(fl > 0), add_lintel=True,
                                z_vis_top=zv, z_tr1_top=zt1)
    # Bay E5 (NE 2-lite PI window)
    for fl, (zs, zv, zt1, zh, _) in enumerate(WIN_BANDS):
        east_ops.append((17.05, 19.35, zs, zh))
        add_lab_window_unit(bag_glz, bag_ext, "V", U_E, +1, 17.05, 19.35, zs, zh, n_cols=2,
                            has_transoms=True, add_sill=(fl > 0), add_lintel=True,
                            z_vis_top=zv, z_tr1_top=zt1)
    # Above 1-story SE roof (F2 & F3 only: South Office 2-lite V=-13.8..-11.4 + SE Conference 3-lite V=-21.6..-18.0)
    for va, vb, nc in [(-13.80, -11.40, 2), (-21.60, -18.00, 3)]:
        for fl in (1, 2):
            zs, zv, zt1, zh, _ = WIN_BANDS[fl]
            east_ops.append((va, vb, zs, zh))
            add_lab_window_unit(bag_glz, bag_ext, "V", U_E, +1, va, vb, zs, zh, n_cols=nc,
                                has_transoms=True, add_sill=True, add_lintel=True,
                                z_vis_top=zv, z_tr1_top=zt1)
    # F1 internal passage doorways from main East corridor into 1-story SE Receiving/Mail/B.D. wing
    east_ops.append((-15.00, -13.60, 0.18, 2.40))
    east_ops.append((-20.40, -18.80, 0.18, 2.55))

    add_oriented_wall(bag_ext, "V", U_E - WALL_T, U_E, V_S, V_N, 0.0, Z_PARAPET, east_ops, ext_is_lo=False)
    add_precast_band(bag_ext, "V", U_E, +1, V_SE_N + 0.02, V_N - 0.01, 0.0, 1.14, proud=0.055)
    add_precast_band(bag_ext, "V", U_E, +1, V_SE_N + 0.02, V_N - 0.01, 5.03, 5.15, proud=0.045)
    for zb0, zb1 in [(10.27, 10.39), (15.31, 15.43)]:
        add_precast_band(bag_ext, "V", U_E, +1, V_S + 0.01, V_N - 0.01, zb0, zb1, proud=0.045)
    add_precast_band(bag_ext, "V", U_E, +1, V_S + 0.01, V_N - 0.01, 15.91, 16.28, proud=0.055)
    add_precast_band(bag_ext, "V", U_E, +1, V_S + 0.01, V_N - 0.01, 16.29, 16.48, proud=0.095)

    # --- 3. SE 1-STORY RECEIVING & B.D. SERVICE WING (U = +16.69..+20.03, V = -23.02..-8.82, Z = 0..+5.09 m) ---
    se_e_ops = [(-21.40, -19.00, 0.18, 2.75), (-16.20, -15.00, 0.18, 2.36), (-13.60, -11.20, 1.15, 3.97)]
    add_oriented_wall(bag_ext, "V", U_SE_E - WALL_T, U_SE_E, V_S, V_SE_N, 0.0, Z_SE_PARA, se_e_ops, ext_is_lo=False)
    add_oriented_wall(bag_ext, "U", V_SE_N - WALL_T, V_SE_N, U_E + 0.01, U_SE_E - WALL_T - 0.01, 0.0, Z_SE_PARA, [], ext_is_lo=False)
    add_oriented_wall(bag_ext, "U", V_S, V_S + WALL_T, U_E + 0.01, U_SE_E - WALL_T - 0.01, 0.0, Z_SE_PARA, [], ext_is_lo=True)
    # B.D. 2-lite window + Receiving double steel doors + corridor steel door (grounded cleanly at Z_F1_FLOOR!)
    add_lab_window_unit(bag_glz, bag_ext, "V", U_SE_E, +1, -13.60, -11.20, 1.15, 3.97, n_cols=2,
                        has_transoms=True, add_sill=False, add_lintel=True, z_vis_top=2.98, z_tr1_top=3.46)
    bag_glz.add_box_uv(U_SE_E - 0.20, U_SE_E - 0.10, -21.38, -20.22, 0.175, 2.74, "DRUG_Steel_Door")
    bag_glz.add_box_uv(U_SE_E - 0.20, U_SE_E - 0.10, -20.18, -19.02, 0.175, 2.74, "DRUG_Steel_Door")
    bag_glz.add_box_uv(U_SE_E - 0.20, U_SE_E - 0.10, -16.18, -15.02, 0.175, 2.35, "DRUG_Steel_Door")
    # SE 1-story precast plinth, coping & white TPO roof deck (+4.75 m, clean corner trims -> 0 corner SAT!)
    add_precast_band(bag_ext, "V", U_SE_E, +1, V_S + 0.01, V_SE_N - 0.01, 0.0, 1.14, proud=0.055)
    add_precast_band(bag_ext, "V", U_SE_E, +1, V_S + 0.01, V_SE_N - 0.01, 4.92, 5.10, proud=0.085)
    add_precast_band(bag_ext, "U", V_S, -1, U_E + 0.11, U_SE_E - 0.01, 0.0, 1.14, proud=0.055)
    add_precast_band(bag_ext, "U", V_S, -1, U_E + 0.11, U_SE_E - 0.01, 4.92, 5.10, proud=0.085)
    add_precast_band(bag_ext, "U", V_SE_N, +1, U_E + 0.11, U_SE_E - 0.01, 0.0, 1.14, proud=0.055)
    add_precast_band(bag_ext, "U", V_SE_N, +1, U_E + 0.11, U_SE_E - 0.01, 4.92, 5.10, proud=0.085)
    bag_roof.add_box_uv(U_E - 0.01, U_SE_E - WALL_T + 0.01, V_S + WALL_T - 0.01, V_SE_N - WALL_T + 0.01,
                        Z_SE_DECK - 0.25, Z_SE_DECK, "DRUG_Roof_TPO",
                        face_mats=["DRUG_Ceiling_ACT", "DRUG_Roof_TPO"] + ["DRUG_Roof_TPO"] * 4)

    # --- 4. NORTH ELEVATION (NE Recessed Wall U=+3.49..+16.69 @ V=+20.22 + NW Projecting Block V=+20.22..+24.21) ---
    ne_ops = []
    for fl, (zs, zv, zt1, zh, _) in enumerate(WIN_BANDS):
        # 4-lite North Corridor glazing band (U = +3.90..+10.00) + 2 x 2-lite NE PI windows
        for ua, ub, nc in [(3.95, 10.00, 4), (10.85, 13.05, 2), (13.85, 16.05, 2)]:
            ne_ops.append((ua, ub, zs, zh))
            add_lab_window_unit(bag_glz, bag_ext, "U", V_N, +1, ua, ub, zs, zh, n_cols=nc,
                                has_transoms=True, add_sill=(fl > 0), add_lintel=True,
                                z_vis_top=zv, z_tr1_top=zt1)
    add_oriented_wall(bag_ext, "U", V_N - WALL_T, V_N, U_NW_E, U_E - WALL_T - 0.01, 0.0, Z_PARAPET, ne_ops, ext_is_lo=False)
    # Short NW step between West wall U=-16.62 and NW Projection U=-14.52 at V=+20.22
    add_oriented_wall(bag_ext, "U", V_N - WALL_T, V_N, U_W + WALL_T + 0.01, U_NW_W, 0.0, Z_PARAPET, [], ext_is_lo=False)
    # NW Projecting Block: East return (U=+3.49), North wall (V=+24.21), West return w/ cream precast vertical slot (U=-14.52)!
    nw_n_ops = [(-2.20, -1.00, 0.18, 2.38)]  # North Stair egress door
    for fl, (zs, zv, zt1, zh, _) in enumerate(WIN_BANDS):
        nw_n_ops.append((-13.45, -10.25, zs, zh))
        add_lab_window_unit(bag_glz, bag_ext, "U", V_NW_N, +1, -13.45, -10.25, zs, zh, n_cols=3,
                            has_transoms=True, add_sill=(fl > 0), add_lintel=True,
                            z_vis_top=zv, z_tr1_top=zt1)
    bag_glz.add_box_uv(-2.18, -1.02, V_NW_N - 0.22, V_NW_N - 0.12, 0.175, 2.37, "DRUG_Steel_Door")
    add_oriented_wall(bag_ext, "U", V_NW_N - WALL_T, V_NW_N, U_NW_W, U_NW_E, 0.0, Z_PARAPET, nw_n_ops, ext_is_lo=False)
    add_oriented_wall(bag_ext, "V", U_NW_E - WALL_T, U_NW_E, V_N + 0.01, V_NW_N - WALL_T - 0.01, 0.0, Z_PARAPET, [], ext_is_lo=False)
    # NW West Return (e47): Full-height cream precast surround + 3-story vertical glazing slot (P01!)
    nw_w_ops = [(21.78, 22.66, 1.15, 14.29)]
    add_oriented_wall(bag_ext, "V", U_NW_W, U_NW_W + WALL_T, V_N + 0.01, V_NW_N - WALL_T - 0.01, 0.0, Z_PARAPET, nw_w_ops, ext_is_lo=True)
    # Precast frame piers & lintel flanking NW vertical slot (non-overlapping top/sides -> 0 SAT!)
    bag_ext.add_box_uv(U_NW_W - 0.08, U_NW_W - 0.012, 21.25, 21.74, 1.15, 14.31, "DRUG_Precast_Cream")
    bag_ext.add_box_uv(U_NW_W - 0.08, U_NW_W - 0.012, 22.70, 23.19, 1.15, 14.31, "DRUG_Precast_Cream")
    bag_ext.add_box_uv(U_NW_W - 0.08, U_NW_W - 0.012, 21.25, 23.19, 14.32, 15.29, "DRUG_Precast_Cream")
    # Vertical slot glazing w/ grounded continuous side aluminum jamb frames -> 0 floating!
    bag_glz.add_box_uv(U_NW_W + 0.16, U_NW_W + 0.24, 21.79, 21.84, 1.16, 14.28, "DRUG_Alum_Silver")
    bag_glz.add_box_uv(U_NW_W + 0.16, U_NW_W + 0.24, 22.60, 22.65, 1.16, 14.28, "DRUG_Alum_Silver")
    bag_glz.add_box_uv(U_NW_W + 0.16, U_NW_W + 0.24, 21.85, 22.59, 1.16, 1.22, "DRUG_Alum_Silver")
    bag_glz.add_box_uv(U_NW_W + 0.16, U_NW_W + 0.24, 21.85, 22.59, 14.22, 14.28, "DRUG_Alum_Silver")
    for zs_s, zh_s, gm_s in [
        (1.23, 3.97, "DRUG_Glass_Clear"), (4.03, 5.97, "DRUG_Spandrel_Seafoam"),
        (6.03, 9.04, "DRUG_Glass_Clear"), (9.10, 11.04, "DRUG_Spandrel_Seafoam"),
        (11.10, 14.21, "DRUG_Glass_Clear"),
    ]:
        bag_glz.add_box_uv(U_NW_W + 0.19, U_NW_W + 0.21, 21.815, 22.625, zs_s, zh_s, gm_s)
    # North precast plinths, belts & coping (strictly 15 mm clear of 0.095 m coping at re-entrant corners -> 0 SAT!)
    for ax_n, fix_n, s_n0, s_n1, sgn_n in [
        ("U", V_N, U_NW_E + 0.11, U_E - 0.01, +1),
        ("U", V_NW_N, U_NW_W + 0.01, U_NW_E - 0.01, +1),
        ("V", U_NW_E, V_N + 0.11, V_NW_N - 0.01, +1),
        ("V", U_NW_W, V_N + 0.11, V_NW_N - 0.01, -1),
    ]:
        add_precast_band(bag_ext, ax_n, fix_n, sgn_n, s_n0, s_n1, 0.0, 1.14, proud=0.055)
        for zb0, zb1 in [(5.03, 5.15), (10.27, 10.39), (15.31, 15.43)]:
            if ax_n == "V" and fix_n == U_NW_W and zb0 < 15.0:
                continue  # NW slot precast piers already cross 5.09 & 10.33!
            add_precast_band(bag_ext, ax_n, fix_n, sgn_n, s_n0, s_n1, zb0, zb1, proud=0.045)
        add_precast_band(bag_ext, ax_n, fix_n, sgn_n, s_n0, s_n1, 15.91, 16.28, proud=0.055)
        add_precast_band(bag_ext, ax_n, fix_n, sgn_n, s_n0, s_n1, 16.29, 16.48, proud=0.095)

    # --- 5. SOUTH ELEVATION (SW 3-Story Curtainwall + South Precast Stair Tower + South Core Clerestory + SE Conf) ---
    # 5a. South Brick Core & SE Conf (U = -2.40..+16.32 @ V = -23.02)
    south_ops = []
    # High horizontal 3-lite clerestory ribbon slots across South Core (P02, P03!)
    for ua, ub in [(-1.40, 3.20), (5.80, 10.40)]:
        for z_a, z_b in [(3.46, 3.97), (8.53, 9.04), (13.57, 14.08)]:
            south_ops.append((ua, ub, z_a, z_b))
            add_lab_window_unit(bag_glz, bag_ext, "U", V_S, -1, ua, ub, z_a, z_b, n_cols=3,
                                has_transoms=False, add_sill=True, add_lintel=True)
    # SE Conference windows on F2 & F3 (U = +13.10..+15.90, P03!)
    for fl in (1, 2):
        zs, zv, zt1, zh, _ = WIN_BANDS[fl]
        south_ops.append((13.10, 15.90, zs, zh))
        add_lab_window_unit(bag_glz, bag_ext, "U", V_S, -1, 13.10, 15.90, zs, zh, n_cols=2,
                            has_transoms=True, add_sill=True, add_lintel=True, z_vis_top=zv, z_tr1_top=zt1)
    add_oriented_wall(bag_ext, "U", V_S, V_S + WALL_T, -2.40, U_E - WALL_T - 0.01, 0.0, Z_PARAPET, south_ops, ext_is_lo=True)
    add_precast_band(bag_ext, "U", V_S, -1, -2.38, U_E - 0.01, 0.0, 1.14, proud=0.055)
    for zb0, zb1 in [(5.03, 5.15), (10.27, 10.39), (15.31, 15.43)]:
        add_precast_band(bag_ext, "U", V_S, -1, -2.38, U_E - 0.01, zb0, zb1, proud=0.045)
    add_precast_band(bag_ext, "U", V_S, -1, -2.38, U_E - 0.01, 15.91, 16.28, proud=0.055)
    add_precast_band(bag_ext, "U", V_S, -1, -2.38, U_E - 0.01, 16.29, 16.48, proud=0.095)

    # 5b. South Precast Stair Tower (U = -7.09..-2.40, V = -25.17..-22.66, Z = 0.00..+19.47 m, P02/P03!)
    st_ztop = butterfly_sof_z(-24.20) - 0.02
    add_oriented_wall(bag_ext, "U", -25.17, -25.17 + WALL_T, -7.09, -2.40, 0.0, st_ztop,
                      [(-5.12, -4.37, 1.15, 17.90)], ext_is_lo=True,
                      mat_ext="DRUG_Precast_Cream", mat_int="DRUG_Drywall_White", mat_jamb="DRUG_Precast_Cream")
    add_oriented_wall(bag_ext, "V", -7.09, -7.09 + WALL_T, -25.17 + WALL_T + 0.01, V_S + WALL_T, 0.0, st_ztop, [],
                      ext_is_lo=True, mat_ext="DRUG_Precast_Cream", mat_int="DRUG_Drywall_White", mat_jamb="DRUG_Precast_Cream")
    add_oriented_wall(bag_ext, "V", -2.40 - WALL_T, -2.40, -25.17 + WALL_T + 0.01, V_S + WALL_T, 0.0, st_ztop, [],
                      ext_is_lo=False, mat_ext="DRUG_Precast_Cream", mat_int="DRUG_Drywall_White", mat_jamb="DRUG_Precast_Cream")
    # Recessed centered 0.75 m full-height vertical glazing slot in South Stair Tower (continuous side jambs -> 0 floating!)
    bag_glz.add_box_uv(-5.11, -5.06, -25.17 + 0.16, -25.17 + 0.24, 1.16, 17.88, "DRUG_Alum_Silver")
    bag_glz.add_box_uv(-4.43, -4.38, -25.17 + 0.16, -25.17 + 0.24, 1.16, 17.88, "DRUG_Alum_Silver")
    bag_glz.add_box_uv(-5.05, -4.44, -25.17 + 0.16, -25.17 + 0.24, 1.16, 1.22, "DRUG_Alum_Silver")
    bag_glz.add_box_uv(-5.05, -4.44, -25.17 + 0.16, -25.17 + 0.24, 17.82, 17.88, "DRUG_Alum_Silver")
    for z_sl0, z_sl1 in [(1.23, 5.00), (5.11, 9.85), (9.96, 14.80), (14.91, 17.81)]:
        bag_glz.add_box_uv(-5.085, -4.405, -25.17 + 0.19, -25.17 + 0.21, z_sl0, z_sl1, "DRUG_Glass_Clear")
        if z_sl1 < 17.5:
            bag_glz.add_box_uv(-5.05, -4.44, -25.17 + 0.16, -25.17 + 0.24, z_sl1 + 0.008, z_sl1 + 0.10, "DRUG_Alum_Silver")
    # Crisp horizontal architectural reveal joints scoring South Stair Tower precast (embedded 5 mm -> 0 floating!)
    for zr in (1.15, 5.09, 10.33, 15.37):
        bag_ext.add_box_uv(-7.08, -2.41, -25.20, -25.165, zr - 0.025, zr + 0.025, "DRUG_Precast_Reveal")

    # 5c. SW Brick Corner Pier (U = -16.25..-13.68 @ V = -23.02) + SW 3-Story + Clerestory Curtainwall (U = -13.68..-7.10, P02/P03!)
    add_oriented_wall(bag_ext, "U", V_S, V_S + WALL_T, U_W + WALL_T + 0.01, -13.68, 0.0, Z_PARAPET, [], ext_is_lo=True)
    # 4-column full-height curtainwall rising from Z=0.00 to Butterfly soffit (~18.8 m!)
    z_sw_top = butterfly_sof_z(-23.02) - 0.03
    for mc_i in range(5):
        mu = -13.68 + mc_i * (6.58 / 4.0)
        bag_glz.add_box_uv(mu - 0.045, mu + 0.045, V_S + 0.06, V_S + 0.22, 0.02, z_sw_top, "DRUG_Alum_Silver")
    for zh_sw in (0.04, 2.98, 4.78, 6.02, 8.05, 9.68, 11.08, 13.09, 15.05, z_sw_top - 0.06):
        for ci in range(4):
            ua = -13.68 + ci * (6.58 / 4.0) + 0.055
            ub = -13.68 + (ci + 1) * (6.58 / 4.0) - 0.055
            bag_glz.add_box_uv(ua, ub, V_S + 0.06, V_S + 0.22, zh_sw - 0.04, zh_sw + 0.04, "DRUG_Alum_Silver")
    sw_glass_bands = [
        (0.10, 2.92, "DRUG_Glass_Clear"), (3.04, 4.72, "DRUG_Glass_Clear"),
        (4.84, 5.96, "DRUG_Spandrel_Seafoam"), (6.08, 7.99, "DRUG_Glass_Clear"),
        (8.11, 9.62, "DRUG_Glass_Clear"), (9.74, 11.02, "DRUG_Spandrel_Seafoam"),
        (11.14, 13.03, "DRUG_Glass_Clear"), (13.15, 14.99, "DRUG_Glass_Clear"),
        (15.11, z_sw_top - 0.12, "DRUG_Glass_Clear"),
    ]
    for ci in range(4):
        ua = -13.68 + ci * (6.58 / 4.0) + 0.055
        ub = -13.68 + (ci + 1) * (6.58 / 4.0) - 0.055
        for za, zb, gm in sw_glass_bands:
            bag_glz.add_box_uv(ua, ub, V_S + 0.13, V_S + 0.155, za, zb, gm)

    # --- 6. WEST 2-STORY PROJECTING COMMONS CURTAINWALL + 9-BLADE SUNSHADES + F3 TERRACE + F4 CLERESTORY ---
    U_COMM = -18.88
    # Commons North return (V = -4.70, U = -18.88..-16.62): 1x8 vertical glass slot + exposed brick pier (P11!)
    bag_ext.add_box_uv(-17.42, U_W - 0.01, -4.92, -4.56, 0.0, Z_COMM_TOP, "DRUG_Brick_Red")
    bag_glz.add_box_uv(U_COMM + 0.08, -17.44, -4.84, -4.64, 0.02, 0.10, "DRUG_Alum_Silver")
    bag_glz.add_box_uv(U_COMM + 0.08, -17.44, -4.84, -4.64, Z_COMM_TOP - 0.10, Z_COMM_TOP - 0.02, "DRUG_Alum_Silver")
    for r8 in range(8):
        za = 0.12 + r8 * ((Z_COMM_TOP - 0.24) / 8.0)
        zb = za + ((Z_COMM_TOP - 0.24) / 8.0) - 0.06
        bag_glz.add_box_uv(U_COMM + 0.10, -17.46, -4.75, -4.725, za, zb, "DRUG_Glass_Clear")
        if r8 < 7:
            bag_glz.add_box_uv(U_COMM + 0.08, -17.44, -4.84, -4.64, zb + 0.01, zb + 0.05, "DRUG_Alum_Silver")
    # Commons South return (V = -18.08): proper glazed curtainwall bay w/ narrow mullions & seafoam spandrels (0 solid slab!)
    for mu_s in (U_COMM + 0.14, U_W - 0.06):
        bag_glz.add_box_uv(mu_s - 0.04, mu_s + 0.04, -18.14, -18.02, 0.02, Z_COMM_TOP - 0.005, "DRUG_Alum_Silver")
    for zt_s in (0.06, 2.85, 4.78, 5.88, 7.80, 9.25, Z_COMM_TOP - 0.06):
        bag_glz.add_box_uv(U_COMM + 0.19, U_W - 0.11, -18.14, -18.02, zt_s - 0.035, zt_s + 0.035, "DRUG_Alum_Silver")
    for za_s, zb_s, gm_s in [
        (0.105, 2.80, "DRUG_Glass_Clear"), (2.90, 4.73, "DRUG_Glass_Clear"),
        (4.83, 5.83, "DRUG_Spandrel_Seafoam"), (5.93, 7.75, "DRUG_Glass_Clear"),
        (7.85, 9.20, "DRUG_Glass_Clear"), (9.30, Z_COMM_TOP - 0.11, "DRUG_Spandrel_Seafoam"),
    ]:
        bag_glz.add_box_uv(U_COMM + 0.19, U_W - 0.11, -18.09, -18.065, za_s, zb_s, gm_s)

    # Commons West Curtainwall (2 bays between Piers 1-3: C1 = -10.90..-5.20, C2 = -17.55..-11.85)
    for b_va, b_vb in [(-10.90, -5.20), (-17.55, -11.85)]:
        bw = b_vb - b_va
        for ci in range(5):
            mv = b_va + ci * (bw / 4.0)
            bag_glz.add_box_uv(U_COMM - 0.04, U_COMM + 0.14, mv - 0.04, mv + 0.04, 0.02, Z_COMM_TOP - 0.005, "DRUG_Alum_Silver")
        # 7 horizontal transoms & glass/seafoam spandrels (clean 15 mm clearance from slabs -> 0 SAT!)
        z_tr_c = [0.06, 2.85, 4.78, 5.88, 7.80, 9.25, Z_COMM_TOP - 0.06]
        for zt in z_tr_c:
            for ci in range(4):
                va_c = b_va + ci * (bw / 4.0) + 0.05
                vb_c = b_va + (ci + 1) * (bw / 4.0) - 0.05
                bag_glz.add_box_uv(U_COMM - 0.04, U_COMM + 0.14, va_c, vb_c, zt - 0.035, zt + 0.035, "DRUG_Alum_Silver")
        c_bands = [
            (0.105, 2.80, "DRUG_Glass_Clear"), (2.90, 4.73, "DRUG_Glass_Clear"),
            (4.83, 5.83, "DRUG_Spandrel_Seafoam"), (5.93, 7.75, "DRUG_Glass_Clear"),
            (7.85, 9.20, "DRUG_Glass_Clear"), (9.30, Z_COMM_TOP - 0.11, "DRUG_Spandrel_Seafoam"),
        ]
        for ci in range(4):
            va_c = b_va + ci * (bw / 4.0) + 0.05
            vb_c = b_va + (ci + 1) * (bw / 4.0) - 0.05
            for za, zb, gm in c_bands:
                bag_glz.add_box_uv(U_COMM + 0.035, U_COMM + 0.06, va_c, vb_c, za, zb, gm)
        # 9 Horizontal Silver Aluminum Sunshade Louver Blades projecting 0.44 m West (Z = +2.85..+9.10 m, P01/P05!)
        for ci in range(5):
            mv = b_va + ci * (bw / 4.0)
            bag_glz.add_box_uv(U_COMM - 0.46, U_COMM - 0.05, mv - 0.018, mv + 0.018, 2.82, 9.14, "DRUG_Alum_Silver")
        for li in range(9):
            zl = 2.95 + li * 0.76
            for ci in range(4):
                va_c = b_va + ci * (bw / 4.0) + 0.026
                vb_c = b_va + (ci + 1) * (bw / 4.0) - 0.026
                bag_glz.add_box_uv(U_COMM - 0.45, U_COMM - 0.06, va_c, vb_c, zl - 0.025, zl + 0.025, "DRUG_Alum_Silver")

    # F3 Outdoor Terrace Slab (Z = +9.97..+10.270 m, cleanly 25 mm clear of mullions & 30 mm below brick pier -> 0 SAT!)
    bag_roof.add_box_uv(-18.55, U_W - 0.02, -18.00, -4.95, 9.97, Z_COMM_TOP - 0.030, "DRUG_Concrete_Walk")
    for b_va, b_vb in [(-10.92, -5.18), (-17.58, -11.84)]:
        bag_roof.add_box_uv(U_COMM + 0.16, -18.56, b_va, b_vb, 9.97, Z_COMM_TOP - 0.030, "DRUG_Concrete_Walk")
    for b_va, b_vb in [(-10.90, -5.20), (-17.55, -11.85)]:
        bag_glz.add_box_uv(U_COMM + 0.17, U_COMM + 0.195, b_va + 0.06, b_vb - 0.06, Z_COMM_TOP - 0.030, 11.38, "DRUG_Glass_Rail")
        bag_glz.add_box_uv(U_COMM + 0.15, U_COMM + 0.215, b_va + 0.04, b_vb - 0.04, 11.39, 11.43, "DRUG_Alum_Silver")
    bag_glz.add_box_uv(-18.52, U_W - 0.04, -4.96, -4.935, Z_COMM_TOP - 0.030, 11.38, "DRUG_Glass_Rail")

    # F4 Glazed Clerestory Monitor rising from +16.46 m parapet straight up to Butterfly Canopy soffit (0 SAT!)
    cl_mulls = [-22.92, -21.82, -20.72, -19.62, V_VALLEY, -15.70, -12.95, -10.20, -7.45, -4.82]
    for mv in cl_mulls:
        zt_m = butterfly_sof_z(mv) - 0.015
        bag_glz.add_box_uv(U_W + 0.02, U_W + 0.16, mv - 0.04, mv + 0.04, Z_PARAPET + 0.015, zt_m, "DRUG_Alum_Silver")
    for ci in range(len(cl_mulls) - 1):
        va_g = cl_mulls[ci] + 0.048
        vb_g = cl_mulls[ci + 1] - 0.048
        if vb_g > va_g + 0.05:
            bag_glz.add_sloped_box_uv(U_W + 0.07, U_W + 0.095, va_g, vb_g,
                                      lambda v: Z_PARAPET + 0.035, lambda v: butterfly_sof_z(v) - 0.035, "DRUG_Glass_Clear")
    # North return of F4 Clerestory (white metal panel strictly East of glazing/mullions -> 0 SAT!)
    bag_roof.add_box_uv(U_W + 0.18, -8.30, -4.82, -4.64, Z_PARAPET + 0.005, butterfly_sof_z(-4.72) - 0.02, "DRUG_ACM_Soffit")

    # --- 7. FIVE MONUMENTAL CREAM PRECAST BUTTERFLY PIERS (Piers 1-5 + Twin-Blade Upper Capitals, P01-P05!) ---
    pier_centers = [
        (-19.00, -4.70),   # Pier 1 (NW Commons)
        (-19.00, -11.39),  # Pier 2 (Mid Commons)
        (-19.00, -18.08),  # Pier 3 (SW Commons)
        (-16.19, -23.46),  # Pier 4 (SW Entry corner)
        (-14.08, -24.10),  # Pier 5 (South outrigger, P02/P03!)
    ]
    for pu, pv in pier_centers:
        # Lower cream precast shaft (0.84 x 0.84 m, Z = 0.00..+15.80 m)
        bag_ext.add_box_uv(pu - 0.42, pu + 0.42, pv - 0.42, pv + 0.42, 0.0, 15.80, "DRUG_Precast_Cream")
        # Crisp horizontal reveal bands aligned with floor belts
        for zr in (1.15, 5.09, 10.33, 15.37):
            bag_ext.add_box_uv(pu - 0.435, pu + 0.435, pv - 0.435, pv + 0.435, zr - 0.022, zr + 0.022, "DRUG_Precast_Reveal")
        # Slotted twin-blade upper capital rising from Z = +15.81 m to exact sloped butterfly soffit (P03!)
        zt_p = butterfly_sof_z(pv) - 0.02
        bag_ext.add_box_uv(pu - 0.36, pu - 0.12, pv - 0.36, pv + 0.36, 15.81, zt_p, "DRUG_ACM_Champagne")
        bag_ext.add_box_uv(pu + 0.12, pu + 0.36, pv - 0.36, pv + 0.36, 15.81, zt_p, "DRUG_ACM_Champagne")

    # --- 8. ICONIC ASYMMETRIC L-SHAPED V-BUTTERFLY ROOF CANOPY (L01 D1 + P01-P04!) ---
    # Split cleanly into 3 non-overlapping rectangular sloped prisms:
    # (A) South leg (full width U=-21.80..-0.20, V=-26.10..V_VALLEY) -> rises 12.1 deg S (+18.38 -> +19.83 m!)
    # (B) Mid-South transition (U=-21.80..-0.20, V=V_VALLEY..-14.80) -> rises 6.6 deg N over South Stair!
    # (C) North leg (U=-21.80..-8.20, V=-14.80..-3.20) -> rises 6.6 deg N to +20.20 m!
    bf_fm = ["DRUG_ACM_Soffit", "DRUG_Roof_TPO"] + ["DRUG_ACM_Champagne"] * 4
    bag_roof.add_sloped_box_uv(-21.80, -0.20, -26.10, V_VALLEY - 0.005, butterfly_sof_z, butterfly_top_z,
                               "DRUG_ACM_Champagne", face_mats=bf_fm)
    bag_roof.add_sloped_box_uv(-21.80, -0.20, V_VALLEY + 0.005, -14.80, butterfly_sof_z, butterfly_top_z,
                               "DRUG_ACM_Champagne", face_mats=bf_fm)
    bag_roof.add_sloped_box_uv(-21.80, -8.20, -14.79, -3.20, butterfly_sof_z, butterfly_top_z,
                               "DRUG_ACM_Champagne", face_mats=bf_fm)
    # Stepped upper overhanging champagne fascia lip (+12 cm proud around outer perimeter, P03!)
    lip_bot = lambda v: butterfly_top_z(v) - 0.22
    lip_top = lambda v: butterfly_top_z(v) + 0.06
    bag_roof.add_sloped_box_uv(-21.94, -21.81, -26.22, V_VALLEY - 0.005, lip_bot, lip_top, "DRUG_ACM_Champagne")
    bag_roof.add_sloped_box_uv(-21.94, -21.81, V_VALLEY + 0.005, -3.08, lip_bot, lip_top, "DRUG_ACM_Champagne")
    bag_roof.add_box_uv(-21.80, -0.08, -26.24, -26.11, lip_bot(-26.10), lip_top(-26.10), "DRUG_ACM_Champagne")
    bag_roof.add_box_uv(-21.80, -8.08, -3.19, -3.06, lip_bot(-3.20), lip_top(-3.20), "DRUG_ACM_Champagne")

    # --- 9. MAIN WHITE TPO ROOF DECK (+15.13 m) + CENTRAL WHITE RIBBED MECHANICAL PENTHOUSE + 4 EXHAUST STACKS ---
    bag_roof.add_box_uv(U_W + WALL_T + 0.01, U_E - WALL_T - 0.01, V_S + WALL_T + 0.01, V_N - WALL_T - 0.01,
                        Z_ROOF_DECK - 0.28, Z_ROOF_DECK, "DRUG_Roof_TPO")
    bag_roof.add_box_uv(U_NW_W + WALL_T + 0.01, U_NW_E - WALL_T - 0.01, V_N - WALL_T, V_NW_N - WALL_T - 0.01,
                        Z_ROOF_DECK - 0.28, Z_ROOF_DECK, "DRUG_Roof_TPO")
    # Central Bright-White Vertically Corrugated Mechanical Penthouse Screen (U=-8.2..+4.8, V=-16.0..+11.2, Z=+15.13..+18.76 m!)
    pu0, pu1, pv0, pv1, pt = -8.20, 4.80, -16.00, 11.20, 0.28
    bag_roof.add_box_uv(pu0, pu0 + pt, pv0, pv1, Z_ROOF_DECK + 0.01, Z_PENT_TOP, "DRUG_Penthouse_Rib")
    bag_roof.add_box_uv(pu1 - pt, pu1, pv0, pv1, Z_ROOF_DECK + 0.01, Z_PENT_TOP, "DRUG_Penthouse_Rib")
    bag_roof.add_box_uv(pu0 + pt + 0.01, pu1 - pt - 0.01, pv0, pv0 + pt, Z_ROOF_DECK + 0.01, Z_PENT_TOP, "DRUG_Penthouse_Rib")
    bag_roof.add_box_uv(pu0 + pt + 0.01, pu1 - pt - 0.01, pv1 - pt, pv1, Z_ROOF_DECK + 0.01, Z_PENT_TOP, "DRUG_Penthouse_Rib")
    # Penthouse top metal coping cap + crisp vertical standing architectural ribs around screen exterior!
    bag_roof.add_box_uv(pu0 - 0.04, pu0 + pt + 0.04, pv0 - 0.04, pv1 + 0.04, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.12, "DRUG_Alum_Silver")
    bag_roof.add_box_uv(pu1 - pt - 0.04, pu1 + 0.04, pv0 - 0.04, pv1 + 0.04, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.12, "DRUG_Alum_Silver")
    for rv in [pv0 + 0.8 + i * 1.6 for i in range(16)]:
        bag_roof.add_box_uv(pu0 - 0.045, pu0 - 0.012, rv - 0.03, rv + 0.03, Z_ROOF_DECK + 0.05, Z_PENT_TOP - 0.05, "DRUG_Alum_Silver")
        bag_roof.add_box_uv(pu1 + 0.012, pu1 + 0.045, rv - 0.03, rv + 0.03, Z_ROOF_DECK + 0.05, Z_PENT_TOP - 0.05, "DRUG_Alum_Silver")
    for ru in [pu0 + 0.9 + i * 1.6 for i in range(8)]:
        bag_roof.add_box_uv(ru - 0.03, ru + 0.03, pv1 + 0.012, pv1 + 0.045, Z_ROOF_DECK + 0.05, Z_PENT_TOP - 0.05, "DRUG_Alum_Silver")
        bag_roof.add_box_uv(ru - 0.03, ru + 0.03, pv0 - 0.045, pv0 - 0.012, Z_ROOF_DECK + 0.05, Z_PENT_TOP - 0.05, "DRUG_Alum_Silver")
    # North & South White AHU Housings inside mechanical well (grounded flush into roof deck -> 0 floating!)
    bag_roof.add_box_uv(-6.80, 3.40, 4.50, 10.10, Z_ROOF_DECK - 0.005, 19.45, "DRUG_Stack_White")
    bag_roof.add_box_uv(-6.80, 3.40, -14.90, -9.50, Z_ROOF_DECK - 0.005, 19.45, "DRUG_Stack_White")
    # 4 Cylindrical White High-Plume Lab Exhaust Stacks w/ flared silver Strobic nozzles (0 parallel SAT!)
    for su in (-3.60, -0.40):
        for sv in (-5.40, 0.60):
            bag_roof.add_cyl_uv((su, sv, Z_ROOF_DECK - 0.015), (su, sv, 17.60), 0.78, 0.78, 18, "DRUG_Stack_White")
            bag_roof.add_cyl_uv((su, sv, 17.58), (su, sv, Z_STACK_TOP), 0.68, 0.62, 18, "DRUG_Stack_White")
            bag_roof.add_cyl_uv((su, sv, Z_STACK_TOP - 0.04), (su, sv, Z_STACK_TOP + 0.08), 0.62, 0.72, 18, "DRUG_Alum_Silver")

    # Perimeter concrete entry plaza pads (strictly clear of precast plinths & Piers 3-4 -> 0 SAT!)
    bag_ext.add_box_uv(-18.55, U_W - 0.075, -22.95, -18.55, 0.008, 0.16, "DRUG_Concrete_Walk")
    bag_ext.add_box_uv(-2.60, -0.60, V_NW_N + 0.075, V_NW_N + 1.05, 0.008, 0.16, "DRUG_Concrete_Walk")


# ---------------------------------------------------------------------------
# INTERIOR STRUCTURE, SLABS, ACT CEILINGS, STAIRWELLS, ELEVATORS & RESTROOMS
# ---------------------------------------------------------------------------
def add_int_partition(bag, axis, c_pos, s0, s1, z0, z1, thick=0.14, doors=None,
                      mat_a="DRUG_Drywall_Warm", mat_b="DRUG_Drywall_Warm",
                      add_bb=True, bag_doors=None):
    """Add clean interior drywall partition with doorway cutouts, walnut door leaves, frames & rubber baseboards."""
    ht = thick * 0.5
    ops = [(da, db, z0 - 0.015, z0 + 2.18) for (da, db) in (doors or [])]
    bag.add_wall_openings_uv(axis, c_pos - ht, c_pos + ht, s0, s1, z0 - 0.015, z1 + 0.015, ops, mat_a, mat_b, mat_a)
    # Walnut doors with vision lites & aluminum frames
    bd = bag_doors or bag
    for da, db in (doors or []):
        dw = db - da
        if axis == "V":
            bd.add_box_uv(c_pos - ht - 0.015, c_pos + ht + 0.015, da + 0.01, da + 0.06, z0 + 0.01, z0 + 2.17, "DRUG_Alum_Silver")
            bd.add_box_uv(c_pos - ht - 0.015, c_pos + ht + 0.015, db - 0.06, db - 0.01, z0 + 0.01, z0 + 2.17, "DRUG_Alum_Silver")
            bd.add_box_uv(c_pos - ht - 0.015, c_pos + ht + 0.015, da + 0.065, db - 0.065, z0 + 2.12, z0 + 2.17, "DRUG_Alum_Silver")
            bd.add_box_uv(c_pos - 0.022, c_pos + 0.022, da + 0.07, db - 0.07, z0 + 0.015, z0 + 2.11, "DRUG_Wood_Walnut")
            # Brushed aluminum lever handle (grounded directly on door leaf -> 0 floating!)
            bd.add_box_uv(c_pos - 0.065, c_pos + 0.065, db - 0.22, db - 0.11, z0 + 0.96, z0 + 1.00, "DRUG_Chrome")
        else:
            bd.add_box_uv(da + 0.01, da + 0.06, c_pos - ht - 0.015, c_pos + ht + 0.015, z0 + 0.01, z0 + 2.17, "DRUG_Alum_Silver")
            bd.add_box_uv(db - 0.06, db - 0.01, c_pos - ht - 0.015, c_pos + ht + 0.015, z0 + 0.01, z0 + 2.17, "DRUG_Alum_Silver")
            bd.add_box_uv(da + 0.065, db - 0.065, c_pos - ht - 0.015, c_pos + ht + 0.015, z0 + 2.12, z0 + 2.17, "DRUG_Alum_Silver")
            bd.add_box_uv(da + 0.07, db - 0.07, c_pos - 0.022, c_pos + 0.022, z0 + 0.015, z0 + 2.11, "DRUG_Wood_Walnut")
            bd.add_box_uv(db - 0.22, db - 0.11, c_pos - 0.065, c_pos + 0.065, z0 + 0.96, z0 + 1.00, "DRUG_Chrome")
    # Clean 10 cm dark charcoal commercial cove baseboards (skips door + cross-wall spans -> 0 T-junction SAT!)
    if add_bb:
        segs = [(s0 + 0.08, s1 - 0.08)]
        for da, db in (doors or []):
            nxt = []
            for a, b in segs:
                if db + 0.05 <= a or da - 0.05 >= b:
                    nxt.append((a, b))
                else:
                    if a < da - 0.05:
                        nxt.append((a, da - 0.05))
                    if b > db + 0.05:
                        nxt.append((db + 0.05, b))
            segs = nxt
        for a, b in segs:
            if b - a > 0.10:
                for side in (-1, +1):
                    lo = c_pos + side * (ht + 0.008)
                    hi = c_pos + side * (ht + 0.020)
                    f_a, f_b = min(lo, hi), max(lo, hi)
                    if axis == "V":
                        bag.add_box_uv(f_a, f_b, a, b, z0 + 0.020, z0 + 0.115, "DRUG_Baseboard_Rubber")
                    else:
                        bag.add_box_uv(a, b, f_a, f_b, z0 + 0.020, z0 + 0.115, "DRUG_Baseboard_Rubber")


def add_u_stairwell(bag_st, u0, u1, v0, v1, z_floors):
    """Build complete grounded concrete U-shaped fire stair across all 3 floors with continuous solid stringers & handrails."""
    uc = 0.5 * (u0 + u1)
    for fi in range(len(z_floors) - 1):
        za, zb = z_floors[fi], z_floors[fi + 1]
        zm = 0.5 * (za + zb)
        n_risers = 12
        v_s0, v_s1 = v0 + 1.15, v1 - 1.15
        dv = (v_s1 - v_s0) / (n_risers - 1)
        dz = (zm - za) / n_risers
        # Continuous solid sloped structural concrete waist/stringer strictly inset 25 mm from tread/landing ends -> 0 SAT!
        bag_st.add_sloped_box_uv(u0 + 0.08, uc - 0.12, v_s0 + 0.025, v_s1 - 0.025,
                                 lambda v, _za=za, _zm=zm: max(0.01, _za + ((v - v_s0) / (v_s1 - v_s0)) * (_zm - _za) - 0.18),
                                 lambda v, _za=za, _zm=zm: _za + ((v - v_s0) / (v_s1 - v_s0)) * (_zm - _za) - 0.025,
                                 "DRUG_Stair_Concrete")
        bag_st.add_sloped_box_uv(uc + 0.12, u1 - 0.08, v_s0 + 0.025, v_s1 - 0.025,
                                 lambda v, _zm=zm, _zb=zb: max(0.01, _zb - ((v - v_s0) / (v_s1 - v_s0)) * (_zb - _zm) - 0.18),
                                 lambda v, _zm=zm, _zb=zb: _zb - ((v - v_s0) / (v_s1 - v_s0)) * (_zb - _zm) - 0.025,
                                 "DRUG_Stair_Concrete")
        # 11 distinct treads (12th riser IS the landing -> 0 coplanar step/landing SAT!)
        for si in range(n_risers - 1):
            va = v_s0 + si * dv
            vb = va + dv - 0.012
            zt = za + (si + 1) * dz
            bag_st.add_box_uv(u0 + 0.05, uc - 0.09, va, vb, max(0.03, zt - dz - 0.04), zt, "DRUG_Stair_Concrete")
        # Mid-landing slab spanning full width (overlaps stringers cleanly -> grounded!)
        bag_st.add_box_uv(u0 + 0.04, u1 - 0.04, v1 - 1.15, v1 - 0.04, zm - 0.21, zm, "DRUG_Stair_Concrete")
        for si in range(n_risers - 1):
            vb = v_s1 - si * dv
            va = vb - dv + 0.012
            zt = zm + (si + 1) * dz
            bag_st.add_box_uv(uc + 0.09, u1 - 0.05, va, vb, max(0.03, zt - dz - 0.04), zt, "DRUG_Stair_Concrete")
        # Upper floor landing strip (overlaps upper stringer & floor slab -> grounded!)
        bag_st.add_box_uv(u0 + 0.04, u1 - 0.04, v0 + 0.04, v0 + 1.15, zb - 0.21, zb, "DRUG_Stair_Concrete")
        # Continuous steel pipe handrails & grounded newel posts anchored into concrete waist!
        for px_r, vz_a, vz_b in [
            (uc - 0.11, (v_s0, za), (v_s1, zm)),
            (uc + 0.11, (v_s1, zm), (v_s0, zb)),
        ]:
            bag_st.add_cyl_uv((px_r, vz_a[0], vz_a[1] + 0.96), (px_r, vz_b[0], vz_b[1] + 0.96), 0.022, 0.022, 8, "DRUG_Alum_Silver")
            for k in range(5):
                t = k / 4.0
                vy = vz_a[0] + t * (vz_b[0] - vz_a[0])
                zz = vz_a[1] + t * (vz_b[1] - vz_a[1])
                bag_st.add_cyl_uv((px_r, vy, zz - 0.06), (px_r, vy, zz + 0.96), 0.016, 0.016, 8, "DRUG_Alum_Silver")


def add_ada_restroom_pair(bag_int, bag_furn, z_fl, z_cl, lights, fl_idx):
    """Build bright, fully detailed Men's & Women's ADA Restrooms (U=+1.80..+8.20, V=-22.62..-19.80) on each floor!"""
    # Grouted ceramic tile floor pad (+12 mm above concrete slab, cleanly 20 mm clear of wall ends -> 0 SAT!)
    z_t = z_fl + 0.012
    bag_int.add_box_uv(1.89, 4.91, -22.58, -19.90, z_fl, z_t, "DRUG_Restroom_Tile", uv_scale=0.8)
    bag_int.add_box_uv(5.09, 8.11, -22.58, -19.90, z_fl, z_t, "DRUG_Restroom_Tile", uv_scale=0.8)

    for ri, (ua, ub, label) in enumerate([(1.86, 4.92, "Mens"), (5.08, 8.14, "Womens")]):
        # Vanity cabinet along East/West side wall with TRUE HOLLOW RECESSED PORCELAIN SINK!
        u_van = ua + 0.04 if ri == 0 else ub - 0.62
        u_face = u_van + 0.58 if ri == 0 else u_van
        dir_f = +1 if ri == 0 else -1
        vc = -20.85
        # Base cabinet + dark toe-kick + shaker doors
        bag_furn.add_box_uv(u_van, u_van + 0.58, vc - 0.72, vc + 0.72, z_t, z_t + 0.10, "DRUG_Baseboard_Rubber")
        bag_furn.add_box_uv(u_van, u_van + 0.58, vc - 0.72, vc + 0.72, z_t + 0.10, z_t + 0.66, "DRUG_Wood_Oak")
        # Hollow cutout cabinet upper sides around recessed basin (v = vc-0.22..vc+0.22)
        bag_furn.add_box_uv(u_van, u_van + 0.58, vc - 0.72, vc - 0.22, z_t + 0.66, z_t + 0.82, "DRUG_Wood_Oak")
        bag_furn.add_box_uv(u_van, u_van + 0.58, vc + 0.22, vc + 0.72, z_t + 0.66, z_t + 0.82, "DRUG_Wood_Oak")
        # Countertop cut around hollow basin
        bag_furn.add_box_uv(u_van - 0.01, u_van + 0.59, vc - 0.74, vc - 0.22, z_t + 0.82, z_t + 0.86, "DRUG_Precast_Cream")
        bag_furn.add_box_uv(u_van - 0.01, u_van + 0.59, vc + 0.22, vc + 0.74, z_t + 0.82, z_t + 0.86, "DRUG_Precast_Cream")
        bag_furn.add_box_uv(u_van - 0.01, u_van + 0.12, vc - 0.22, vc + 0.22, z_t + 0.82, z_t + 0.86, "DRUG_Precast_Cream")
        bag_furn.add_box_uv(u_van + 0.46, u_van + 0.59, vc - 0.22, vc + 0.22, z_t + 0.82, z_t + 0.86, "DRUG_Precast_Cream")
        # True carved hollow porcelain basin (strictly clear of cabinet -> 0 SAT!)
        b_u0, b_u1 = u_van + 0.135, u_van + 0.445
        bag_furn.add_box_uv(b_u0, b_u1, vc - 0.205, vc + 0.205, z_t + 0.675, z_t + 0.700, "DRUG_Porcelain")
        bag_furn.add_box_uv(b_u0, b_u0 + 0.022, vc - 0.205, vc + 0.205, z_t + 0.700, z_t + 0.86, "DRUG_Porcelain")
        bag_furn.add_box_uv(b_u1 - 0.022, b_u1, vc - 0.205, vc + 0.205, z_t + 0.700, z_t + 0.86, "DRUG_Porcelain")
        bag_furn.add_box_uv(b_u0 + 0.022, b_u1 - 0.022, vc - 0.205, vc - 0.183, z_t + 0.700, z_t + 0.86, "DRUG_Porcelain")
        bag_furn.add_box_uv(b_u0 + 0.022, b_u1 - 0.022, vc + 0.183, vc + 0.205, z_t + 0.700, z_t + 0.86, "DRUG_Porcelain")
        bag_furn.add_cyl_uv((0.5 * (b_u0 + b_u1), vc, z_t + 0.701), (0.5 * (b_u0 + b_u1), vc, z_t + 0.712), 0.028, 0.028, 10, "DRUG_Bronze_Dark", cap0=False)
        # Chrome faucet + soap dispenser
        u_fau = u_van + 0.08 if ri == 0 else u_van + 0.50
        bag_furn.add_cyl_uv((u_fau, vc, z_t + 0.86), (u_fau, vc, z_t + 1.00), 0.015, 0.013, 8, "DRUG_Chrome")
        bag_furn.add_cyl_uv((u_fau, vc, z_t + 0.99), (u_fau + dir_f * 0.14, vc, z_t + 0.94), 0.011, 0.010, 8, "DRUG_Chrome")
        # Framed mirror & chrome vanity light bar grounded on side wall
        u_mw = ua if ri == 0 else ub - 0.035
        bag_furn.add_box_uv(u_mw, u_mw + 0.035, vc - 0.64, vc + 0.64, z_t + 1.06, z_t + 1.88, "DRUG_Alum_Silver")
        bag_furn.add_box_uv(u_mw + (0.036 if ri == 0 else -0.012), u_mw + (0.048 if ri == 0 else -0.002),
                            vc - 0.58, vc + 0.58, z_t + 1.12, z_t + 1.82, "DRUG_Mirror")
        bag_furn.add_box_uv(u_mw, u_mw + 0.08, vc - 0.45, vc + 0.45, z_t + 1.96, z_t + 2.04, "DRUG_Troffer_Glow")
        # Grounded ADA Toilet Privacy Stall against South wall (V = -22.58..-21.15)
        u_st = ub - 1.25 if ri == 0 else ua + 0.04
        u_sp = u_st if ri == 0 else u_st + 1.21
        bag_furn.add_box_uv(u_sp - 0.025, u_sp + 0.025, -22.58, -21.15, z_t + 0.28, z_t + 1.86, "DRUG_Stall_Partition")
        # Grounded floor-anchored stainless pilaster + headrail
        bag_furn.add_box_uv(u_sp - 0.045, u_sp + 0.045, -21.14, -21.02, z_t, z_t + 2.06, "DRUG_Stainless")
        bag_furn.add_box_uv(u_st, u_st + 1.21, -21.11, -21.05, z_t + 2.06, z_t + 2.11, "DRUG_Stainless")
        # 2-Piece Porcelain Toilet + Brushed-Steel ADA Grab Bar (grounded cleanly into bowl & South wall!)
        ut = u_st + 0.60
        bag_furn.add_box_uv(ut - 0.22, ut + 0.22, -22.54, -22.30, z_t + 0.425, z_t + 0.86, "DRUG_Porcelain")
        bag_furn.add_cyl_uv((ut, -22.08, z_t), (ut, -22.08, z_t + 0.35), 0.12, 0.16, 12, "DRUG_Porcelain", cap1=False)
        bag_furn.add_cyl_uv((ut, -22.08, z_t + 0.35), (ut, -22.08, z_t + 0.43), 0.18, 0.19, 14, "DRUG_Porcelain", cap0=False)
        bag_furn.add_cyl_uv((ut, -22.36, z_t), (ut, -22.36, z_t + 0.43), 0.06, 0.06, 10, "DRUG_Porcelain")
        bag_furn.add_cyl_uv((ut - 0.45, -22.48, z_t + 0.82), (ut + 0.45, -22.48, z_t + 0.82), 0.018, 0.018, 8, "DRUG_Stainless")
        for gx in (ut - 0.40, ut + 0.40):
            bag_furn.add_cyl_uv((gx, -22.68, z_t + 0.82), (gx, -22.48, z_t + 0.82), 0.015, 0.015, 8, "DRUG_Stainless")
        # Dedicated recessed 2x2 LED troffer & bright invisible Cycles AREA light
        uc_r = 0.5 * (ua + ub)
        bag_int.add_box_uv(uc_r - 0.32, uc_r + 0.32, -21.55, -20.91, z_cl - 0.035, z_cl - 0.005, "DRUG_Troffer_Glow")
        lights.append((f"DRUG_LT_F{fl_idx}_{label}", uv_pt(uc_r, -21.25, z_cl - 0.22), 260, 1.1, (1.0, 0.97, 0.93)))


def build_interior_structure(bag_int, bag_st, bag_furn, lights):
    U_W, U_E = -16.25, 16.32
    V_S, V_N = -22.65, 19.85

    # --- 1. FLOOR SLABS (F1, F2 w/ Open-to-Below Commons & Stair Cutouts, F3 w/ Stair Cutouts) ---
    # F1 Slab (Z = 0.00..0.18): main rectangle + NW block + SW Commons box + SE 1-story wing + South Stair Tower floor!
    bag_int.add_box_uv(U_W, U_E, V_S, V_N, 0.0, Z_F1_FLOOR, "DRUG_Floor_LabConcrete")
    bag_int.add_box_uv(-6.72, -2.76, -24.80, V_S - 0.005, 0.0, Z_F1_FLOOR, "DRUG_Stair_Concrete")
    bag_int.add_box_uv(-14.15, 3.12, V_N + 0.005, 23.84, 0.0, Z_F1_FLOOR, "DRUG_Floor_Tile_Tan")
    bag_int.add_box_uv(-18.55, U_W - 0.02, -17.58, -5.02, 0.012, Z_F1_FLOOR, "DRUG_Floor_Tile_Tan")
    for b_va, b_vb in [(-10.90, -5.20), (-17.55, -11.85)]:
        bag_int.add_box_uv(-18.80, -18.56, b_va, b_vb, 0.012, Z_F1_FLOOR + 0.012, "DRUG_Floor_Tile_Tan", uv_scale=0.65)
    bag_int.add_box_uv(16.70, 19.66, V_S, -9.19, 0.0, Z_F1_FLOOR, "DRUG_Floor_LabConcrete")
    # F1 Commons Tan Porcelain Corridor Pad + Striped Lounge Carpet Pad (trimmed cleanly clear of radiator & glass track!)
    bag_int.add_box_uv(-16.24, -10.38, -22.60, -18.00, Z_F1_FLOOR, Z_F1_FLOOR + 0.012, "DRUG_Floor_Tile_Tan", uv_scale=0.65)
    bag_int.add_box_uv(-18.55, -10.38, -17.58, -5.02, Z_F1_FLOOR, Z_F1_FLOOR + 0.012, "DRUG_Floor_Tile_Tan", uv_scale=0.65)
    bag_int.add_box_uv(-18.38, -14.25, -17.50, -5.30, Z_F1_FLOOR + 0.012, Z_F1_FLOOR + 0.024, "DRUG_Carpet_Commons")
    # F1 Perimeter Office Carpet Pads (West & East, cleanly 25 mm clear of office cross-wall ends -> 0 SAT!)
    bag_int.add_box_uv(-16.23, -12.695, -4.15, 19.80, Z_F1_FLOOR, Z_F1_FLOOR + 0.012, "DRUG_Carpet_Office")
    bag_int.add_box_uv(12.695, 16.29, -8.75, 19.80, Z_F1_FLOOR, Z_F1_FLOOR + 0.012, "DRUG_Carpet_Office")

    # F2 Slab (Z = 4.88..5.10) & F3 Slab (Z = 9.75..9.97) — WITH clean cutouts for North & South Stairwells + F2 Commons Atrium!
    for fl_i, (zs, zf) in [(2, (Z_F2_SLAB, Z_F2_FLOOR)), (3, (Z_F3_SLAB, Z_F3_FLOOR))]:
        # Main central+east+north plate (cut cleanly around South Stair U=-7.1..-2.4, V=-22.65..-19.80)
        bag_int.add_box_uv(-14.15, U_E, -19.80, V_N, zs, zf, "DRUG_Floor_LabConcrete")
        bag_int.add_box_uv(-14.15, -7.12, V_S, -19.81, zs, zf, "DRUG_Floor_Tile_Tan")
        bag_int.add_box_uv(-2.38, U_E, V_S, -19.81, zs, zf, "DRUG_Floor_LabConcrete")
        # West perimeter office plate (V = -4.20..+19.85; south of -4.20 is Open-to-Below on F2, solid on F3!)
        bag_int.add_box_uv(U_W, -14.16, -4.20, V_N, zs, zf, "DRUG_Carpet_Office")
        if fl_i == 3:
            bag_int.add_box_uv(U_W, -14.16, V_S, -4.21, zs, zf, "DRUG_Floor_Tile_Tan")
        # NW Projection plate (cut cleanly around North Stairwell U = -8.25..-0.85, V = +19.86..+23.84!)
        bag_int.add_box_uv(-14.15, -8.28, V_N + 0.005, 23.84, zs, zf, "DRUG_Carpet_Office")
        bag_int.add_box_uv(-0.82, 3.12, V_N + 0.005, 23.84, zs, zf, "DRUG_Floor_LabConcrete")
        # F2 Mezzanine Overlook White Fascia & Frameless Glass Balustrade (U = -14.15, V = -17.90..-4.50, P11!)
        if fl_i == 2:
            bag_int.add_box_uv(-14.32, -14.14, -17.90, -4.50, Z_F1_CEIL, Z_F2_FLOOR + 0.14, "DRUG_Drywall_White")
            bag_int.add_box_uv(-14.26, -14.23, -17.85, -4.55, Z_F2_FLOOR + 0.15, Z_F2_FLOOR + 1.12, "DRUG_Glass_Rail")
            bag_int.add_box_uv(-14.28, -14.21, -17.85, -4.55, Z_F2_FLOOR + 1.13, Z_F2_FLOOR + 1.17, "DRUG_Stainless")
            # 4 White half-cylinder architectural wall sconces along F2 Mezzanine fascia (P11!)
            for vs_s in (-16.2, -13.0, -9.8, -6.6):
                bag_int.add_cyl_uv((-14.38, vs_s, Z_F1_CEIL + 0.55), (-14.38, vs_s, Z_F1_CEIL + 0.85), 0.10, 0.10, 10, "DRUG_Drywall_White")
                bag_int.add_cyl_uv((-14.38, vs_s, Z_F1_CEIL + 0.86), (-14.38, vs_s, Z_F1_CEIL + 0.88), 0.08, 0.08, 10, "DRUG_Warm_Glow")
            # Continuous White Gypsum Architectural Ceiling over Double-Height SW Commons Atrium (grounded 10 mm to F3 slab!)
            bag_int.add_box_uv(-18.54, -14.16, -17.95, -4.30, Z_F3_SLAB - 0.07, Z_F3_SLAB - 0.01, "DRUG_Drywall_White")
            # Full-Height Atrium North Fascia Closure Wall (V = -4.20, 10 mm clear of F2 partition bottom -> 0 SAT & 0 floating!)
            bag_int.add_box_uv(-16.22, -12.68, -4.27, -4.13, Z_F1_CEIL + 0.025, Z_F2_FLOOR - 0.025, "DRUG_Drywall_Warm")
            bag_int.add_box_uv(-16.22, -12.68, -4.27, -4.13, Z_F2_CEIL + 0.025, Z_F3_SLAB - 0.01, "DRUG_Drywall_Warm")
            # 3 Suspended Open Hollow Glowing LED Ring Halo Pendants (12-segment octagon ring + 3 aircraft wires, P11!)
            for vr_h in (-15.0, -11.4, -7.8):
                n_seg = 12
                r_halo = 0.56
                z_halo = 7.56
                for si_h in range(n_seg):
                    a0 = 2.0 * math.pi * si_h / n_seg
                    a1 = 2.0 * math.pi * (si_h + 1) / n_seg
                    p0 = (-16.45 + r_halo * math.cos(a0), vr_h + r_halo * math.sin(a0), z_halo)
                    p1 = (-16.45 + r_halo * math.cos(a1), vr_h + r_halo * math.sin(a1), z_halo)
                    bag_int.add_cyl_uv(p0, p1, 0.036, 0.036, 8, "DRUG_Warm_Glow")
                for wi in range(3):
                    aw = 2.0 * math.pi * wi / 3.0
                    wu, wv = -16.45 + r_halo * math.cos(aw), vr_h + r_halo * math.sin(aw)
                    bag_int.add_cyl_uv((wu, wv, z_halo + 0.03), (wu, wv, Z_F3_SLAB - 0.06), 0.008, 0.008, 6, "DRUG_Alum_Silver")

    # --- 2. ACT ACOUSTIC DROP CEILINGS (Z = 3.20, 8.15, 13.15) — CLEANLY CUT AROUND BOTH STAIRWELLS & SW ATRIUM! ---
    for fl_i, zc in [(1, Z_F1_CEIL), (2, Z_F2_CEIL), (3, Z_F3_CEIL)]:
        # Central + East + North ceiling (trimmed 8 cm clear of V=19.86 North partition -> 0 SAT!)
        bag_int.add_box_uv(-14.12, U_E - 0.01, -19.76, V_N - 0.08, zc, zc + 0.05, "DRUG_Ceiling_ACT")
        bag_int.add_box_uv(-2.36, U_E - 0.01, V_S + 0.01, -19.78, zc, zc + 0.05, "DRUG_Ceiling_ACT")
        bag_int.add_box_uv(U_W + 0.01, -14.14, -4.18, V_N - 0.08, zc, zc + 0.05, "DRUG_Ceiling_ACT")
        # NW Conference & Electrical ceilings (20 mm clear of stairwell partitions, 10 mm grounded to North wall -> 0 SAT & 0 float!)
        bag_int.add_box_uv(-14.14, -8.34, V_N + 0.11, 23.84, zc, zc + 0.05, "DRUG_Ceiling_ACT")
        bag_int.add_box_uv(-0.76, 3.10, V_N + 0.11, 23.84, zc, zc + 0.05, "DRUG_Ceiling_ACT")
        if fl_i == 1:
            bag_int.add_box_uv(-14.12, -7.10, V_S + 0.01, -19.78, zc, zc + 0.05, "DRUG_Ceiling_ACT")
        # Recessed 2x4 Linear LED Ceiling Troffers across Labs, Corridors & Offices (all >36 cm clear of partitions & hoods!)
        for tu in (-14.4, -11.4, -6.5, -1.5, 3.5, 8.0, 11.4, 14.4):
            for tv in (-14.0, -6.6, 0.0, 5.6, 12.0):
                if tu < -10.5 and tv < -4.5 and fl_i < 3:
                    continue
                bag_int.add_box_uv(tu - 0.30, tu + 0.30, tv - 0.62, tv + 0.62, zc - 0.025, zc - 0.004, "DRUG_Troffer_Glow")

    # --- 3. ENCLOSED GUARDED CONCRETE FIRE STAIRWELLS (NORTH & SOUTH) + SE ELEVATOR BANK ---
    add_u_stairwell(bag_st, -8.15, -0.95, 19.95, 23.75, [Z_F1_FLOOR, Z_F2_FLOOR, Z_F3_FLOOR])
    add_u_stairwell(bag_st, -6.68, -2.82, -24.75, -19.95, [Z_F1_FLOOR, Z_F2_FLOOR, Z_F3_FLOOR])
    # Stairwell interior lighting on every level
    for fl_i, zf in [(1, Z_F1_FLOOR), (2, Z_F2_FLOOR), (3, Z_F3_FLOOR)]:
        lights.append((f"DRUG_LT_NStair_F{fl_i}", uv_pt(-4.55, 21.85, zf + 2.75), 240, 1.3, (1.0, 0.97, 0.93)))
        lights.append((f"DRUG_LT_SStair_F{fl_i}", uv_pt(-4.75, -22.35, zf + 2.75), 240, 1.3, (1.0, 0.97, 0.93)))

    # SE Elevator Bank (U = +12.60..+16.25, V = -17.90..-15.20) w/ brushed-stainless split doors & call panels on F1-F3!
    for fl_i, zf, zc in [(1, Z_F1_FLOOR, Z_F1_CEIL), (2, Z_F2_FLOOR, Z_F2_CEIL), (3, Z_F3_FLOOR, Z_F3_CEIL)]:
        # Elevator shaft walls (North, South, East) & West front door wall facing East corridor (U=+12.60)
        add_int_partition(bag_int, "U", -17.90, 12.68, 16.24, zf, zc, add_bb=False)
        add_int_partition(bag_int, "U", -15.20, 12.68, 16.24, zf, zc, add_bb=False)
        bag_int.add_wall_openings_uv("V", 12.53, 12.67, -17.82, -15.28, zf - 0.015, zc + 0.015,
                                     [(-17.15, -15.90, zf - 0.015, zf + 2.29)], "DRUG_Drywall_Warm", "DRUG_Drywall_Warm", "DRUG_Drywall_Warm")
        # Brushed-stainless split elevator doors, jamb frame & hall call button panel (non-overlapping lintel -> 0 SAT!)
        bag_st.add_box_uv(12.48, 12.68, -17.14, -17.08, zf, zf + 2.21, "DRUG_Stainless")
        bag_st.add_box_uv(12.48, 12.68, -15.97, -15.91, zf, zf + 2.21, "DRUG_Stainless")
        bag_st.add_box_uv(12.48, 12.68, -17.14, -15.91, zf + 2.22, zf + 2.28, "DRUG_Stainless")
        bag_st.add_box_uv(12.58, 12.64, -17.07, -16.535, zf + 0.01, zf + 2.21, "DRUG_Stainless")
        bag_st.add_box_uv(12.58, 12.64, -16.515, -15.98, zf + 0.01, zf + 2.21, "DRUG_Stainless")
        bag_st.add_box_uv(12.50, 12.525, -15.72, -15.60, zf + 1.02, zf + 1.24, "DRUG_Alum_Silver")
        bag_st.add_box_uv(12.50, 12.525, -16.68, -16.36, zf + 2.34, zf + 2.48, "DRUG_Screen_Dark")

    # --- 4. ALL-FLOOR RACE-TRACK CORRIDOR & ROOM PARTITIONS + ADA RESTROOMS (F1, F2, F3) ---
    for fl_i, zf, zc in [(1, Z_F1_FLOOR, Z_F1_CEIL), (2, Z_F2_FLOOR, Z_F2_CEIL), (3, Z_F3_FLOOR, Z_F3_CEIL)]:
        # West Perimeter Office corridor wall (U = -12.60, V = -4.20..+16.60) + cross-walls strictly on West brick piers!
        add_int_partition(bag_int, "V", -12.60, -4.20, 16.60, zf, zc,
                          doors=[(-2.80, -1.80), (3.40, 4.40), (9.80, 10.80), (15.00, 16.00)], add_bb=False, bag_doors=bag_st)
        for vp in (-4.20, 1.05, 7.33, 13.61):
            add_int_partition(bag_int, "U", vp, -16.20, -12.675, zf, zc, bag_doors=bag_st)

        # East Perimeter Office corridor wall (U = +12.60, V = -8.80..+16.60) + cross-walls strictly on East brick piers!
        add_int_partition(bag_int, "V", 12.60, -8.80, 16.60, zf, zc,
                          doors=[(-6.20, -5.20), (0.20, 1.20), (6.50, 7.50), (12.80, 13.80)], add_bb=False, bag_doors=bag_st)
        for vp in (-8.80, -2.36, 3.92, 10.20, 16.32):
            add_int_partition(bag_int, "U", vp, 12.675, 16.26, zf, zc, bag_doors=bag_st)

        # North Projection dividers: NW Conference (U=-14.14..-8.25) | North Stairwell (-8.25..-0.85) | Electrical (-0.85..+3.10)
        add_int_partition(bag_int, "V", -8.25, 19.94, 23.80, zf, zc, bag_doors=bag_st)
        add_int_partition(bag_int, "V", -0.85, 19.94, 23.80, zf, zc, bag_doors=bag_st)
        add_int_partition(bag_int, "U", 19.86, -14.12, -8.32, zf, zc, doors=[(-10.20, -9.10)], bag_doors=bag_st)
        add_int_partition(bag_int, "U", 19.86, -8.18, -0.92, zf, zc, doors=[(-2.40, -1.30)], bag_doors=bag_st)
        add_int_partition(bag_int, "U", 19.86, -0.78, 3.08, zf, zc, doors=[(0.80, 1.80)], bag_doors=bag_st)

        # South Core dividers (V = -19.80): South Stair (-7.1..-2.4) | IDF/Jan (-2.4..+1.8) | Men's (+1.8..+5.0) | Women's (+5.0..+8.2) | Chem/SE Conf
        add_int_partition(bag_int, "U", -19.80, -6.93, -2.42, zf, zc, doors=[(-3.90, -2.90)], add_bb=False, bag_doors=bag_st)
        add_int_partition(bag_int, "U", -19.80, -2.35, 12.52, zf, zc,
                          doors=[(-0.60, 0.35), (2.90, 3.85), (6.10, 7.05), (9.80, 10.80)], add_bb=False, bag_doors=bag_st)
        add_int_partition(bag_int, "V", -7.02, -22.62, -19.73, zf, zc, bag_doors=bag_st)
        for up_s in (-2.38, 1.80, 5.00, 8.20, 12.55):
            add_int_partition(bag_int, "V", up_s, -22.62, -19.875, zf, zc, bag_doors=bag_st)
        # Close South Stairwell West plenum above F1/F2 ceilings (grounded within 10 mm -> 0 SAT & 0 floating!)
        if fl_i < 3:
            z_next_s = Z_F2_SLAB if fl_i == 1 else Z_F3_SLAB
            bag_int.add_box_uv(-7.09, -6.95, -22.62, -19.73, zc + 0.025, z_next_s - 0.01, "DRUG_Drywall_Warm")
        # Note: Elevator south wall at V=-17.90 already encloses SE Conference north side (zero duplicate wall!)

        # Men's & Women's ADA Restrooms on every floor (hollow sinks, stalls, toilets, grab bars, bright LED!)
        add_ada_restroom_pair(bag_int, bag_furn, zf, zc, lights, fl_i)

        # Central Open Wet Lab Enclosure (North wall V=+16.60, West/East glass-windowed lab walls U=+-10.30, South wall)
        v_lab_s = -9.60 if fl_i == 1 else -17.60
        add_int_partition(bag_int, "U", 16.60, -10.30, 10.30, zf, zc,
                          doors=[(-7.20, -5.80), (5.80, 7.20)], bag_doors=bag_st)
        add_int_partition(bag_int, "U", v_lab_s, -10.30, 10.30, zf, zc,
                          doors=[(-7.20, -5.80), (5.80, 7.20)], bag_doors=bag_st)
        add_int_partition(bag_int, "V", -10.30, v_lab_s + 0.08, 16.52, zf, zc,
                          doors=[(-2.00, -0.60), (9.50, 10.90)], bag_doors=bag_st)
        add_int_partition(bag_int, "V", 10.30, v_lab_s + 0.08, 16.52, zf, zc,
                          doors=[(-2.00, -0.60), (9.50, 10.90)], bag_doors=bag_st)
        # Central Cell Culture / Autoclave Glass Core Box (U = -2.40..+2.40, V = +1.50..+8.50)
        add_int_partition(bag_int, "U", 8.50, -2.40, 2.40, zf, zc, doors=[(-0.50, 0.50)], bag_doors=bag_st)
        add_int_partition(bag_int, "U", 1.50, -2.40, 2.40, zf, zc, doors=[(-0.50, 0.50)], bag_doors=bag_st)
        add_int_partition(bag_int, "V", -2.40, 1.58, 8.42, zf, zc, bag_doors=bag_st)
        add_int_partition(bag_int, "V", 2.40, 1.58, 8.42, zf, zc, bag_doors=bag_st)

        # F1 Main Conference Room (U = -10.30..-3.20, V = -17.80..-10.20) w/ Charcoal Front Wall & Frosted-Stripe Movable Glass Wall!
        if fl_i == 1:
            add_int_partition(bag_int, "U", -17.80, -10.30, -3.20, zf, zc,
                              mat_a="DRUG_Drywall_Warm", mat_b="DRUG_Accent_Charcoal", bag_doors=bag_st)
            add_int_partition(bag_int, "U", -10.20, -10.30, -3.20, zf, zc, bag_doors=bag_st)
            add_int_partition(bag_int, "V", -3.20, -17.72, -10.28, zf, zc,
                              mat_a="DRUG_Accent_Charcoal", mat_b="DRUG_Drywall_Warm", bag_doors=bag_st)
            # Signature Horizontal-Frosted-Stripe Movable Glass Wall facing Commons (U = -10.30, V = -17.72..-10.28, P11 & P14!)
            bag_int.add_box_uv(-10.36, -10.24, -17.72, -10.28, zf, zf + 0.04, "DRUG_Alum_Silver")
            bag_int.add_box_uv(-10.36, -10.24, -17.72, -10.28, zc - 0.05, zc, "DRUG_Alum_Silver")
            for gi in range(6):
                va_g = -17.68 + gi * 1.22
                vb_g = va_g + 1.19
                bag_int.add_art_box_uv(-10.315, -10.285, va_g, vb_g, zf + 0.05, zc - 0.06,
                                       "DRUG_Frosted_Stripes", "DRUG_Alum_Silver", "-U")
            # F1 SE Wet Lab Module (U = +1.80..+10.30, V = -17.80..-10.20)
            add_int_partition(bag_int, "U", -17.80, 1.80, 10.30, zf, zc, doors=[(5.40, 6.80)], bag_doors=bag_st)
            add_int_partition(bag_int, "V", 1.80, -17.72, -10.28, zf, zc, bag_doors=bag_st)
            add_int_partition(bag_int, "V", 10.30, -17.72, -10.28, zf, zc, bag_doors=bag_st)


# ---------------------------------------------------------------------------
# MUSEUM-GRADE LABORATORY, COMMONS, CONFERENCE & OFFICE FURNISHING HELPERS
# ---------------------------------------------------------------------------
def add_lab_island_bench(bag, uc, vc, zf, length=4.60, add_stools=True):
    """Double-sided taupe steel wet-chemistry island bench running along U (P12, P13, P15 match!):
    - Matte black epoxy worktop w/ TRUE CARVED HOLLOW RECESSED BLACK EPOXY LAB SINK on west end
    - Chrome gooseneck lab water faucet + upright black epoxy drying pegboard w/ angled drying pegs
    - Taupe steel under-bench drawer/door base cabinets w/ chrome wire pulls & dark toe-kick
    - Central white vertical utility chase + 2-tier overhead steel reagent shelving stocked w/ bottles & flasks
    - Wheeled chrome-ring charcoal laboratory stools!
    """
    hw = 0.72  # total width 1.44 m (V = vc-0.72..vc+0.72)
    hl = length * 0.5
    u0, u1 = uc - hl, uc + hl

    # 1. Recessed dark toe-kick & taupe steel base cabinet banks (split around hollow sink well at u0..u0+0.88!)
    bag.add_box_uv(u0 + 0.04, u1 - 0.04, vc - hw + 0.06, vc + hw - 0.06, zf, zf + 0.10, "DRUG_Baseboard_Rubber")
    bag.add_box_uv(u0 + 0.02, u1 - 0.02, vc - hw + 0.03, vc + hw - 0.03, zf + 0.10, zf + 0.66, "DRUG_Lab_Taupe")
    bag.add_box_uv(u0 + 0.86, u1 - 0.02, vc - hw + 0.03, vc + hw - 0.03, zf + 0.66, zf + 0.86, "DRUG_Lab_Taupe")
    # Crisp drawer fronts & chrome wire pulls along both sides of island (10 mm proud -> 0 SAT!)
    n_bays = max(3, int((length - 0.90) / 0.85))
    bay_w = (length - 0.96) / n_bays
    for bi in range(n_bays):
        ba = u0 + 0.90 + bi * bay_w + 0.03
        bb = u0 + 0.90 + (bi + 1) * bay_w - 0.03
        for side_v in (-1, +1):
            vy_d = vc + side_v * (hw - 0.015)
            for dr_i in range(3):
                za = zf + 0.16 + dr_i * 0.22
                zb = za + 0.18
                v_a, v_b = min(vy_d, vy_d + side_v * 0.018), max(vy_d, vy_d + side_v * 0.018)
                bag.add_box_uv(ba, bb, v_a, v_b, za, zb, "DRUG_Lab_Taupe")
                # Chrome pull handle
                vh_a, vh_b = min(vy_d + side_v * 0.022, vy_d + side_v * 0.038), max(vy_d + side_v * 0.022, vy_d + side_v * 0.038)
                bag.add_box_uv(0.5 * (ba + bb) - 0.07, 0.5 * (ba + bb) + 0.07, vh_a, vh_b, za + 0.08, za + 0.105, "DRUG_Chrome")

    # 2. Matte Black Epoxy Worktop CUT AROUND TRUE HOLLOW RECESSED LAB SINK (u0+0.14..u0+0.72, vc-0.28..vc+0.28)!
    bag.add_box_uv(u0 + 0.74, u1, vc - hw, vc + hw, zf + 0.86, zf + 0.905, "DRUG_Epoxy_Black")
    bag.add_box_uv(u0, u0 + 0.14, vc - hw, vc + hw, zf + 0.86, zf + 0.905, "DRUG_Epoxy_Black")
    bag.add_box_uv(u0 + 0.14, u0 + 0.74, vc - hw, vc - 0.28, zf + 0.86, zf + 0.905, "DRUG_Epoxy_Black")
    bag.add_box_uv(u0 + 0.14, u0 + 0.74, vc + 0.28, vc + hw, zf + 0.86, zf + 0.905, "DRUG_Epoxy_Black")
    # Carved hollow recessed black epoxy sink basin (4 walls + bottom + chrome drain!)
    su0, su1, sv0, sv1 = u0 + 0.155, u0 + 0.725, vc - 0.265, vc + 0.265
    bag.add_box_uv(su0, su1, sv0, sv1, zf + 0.675, zf + 0.705, "DRUG_Epoxy_Black")
    bag.add_box_uv(su0, su0 + 0.024, sv0, sv1, zf + 0.705, zf + 0.905, "DRUG_Epoxy_Black")
    bag.add_box_uv(su1 - 0.024, su1, sv0, sv1, zf + 0.705, zf + 0.905, "DRUG_Epoxy_Black")
    bag.add_box_uv(su0 + 0.024, su1 - 0.024, sv0, sv0 + 0.024, zf + 0.705, zf + 0.905, "DRUG_Epoxy_Black")
    bag.add_box_uv(su0 + 0.024, su1 - 0.024, sv1 - 0.024, sv1, zf + 0.705, zf + 0.905, "DRUG_Epoxy_Black")
    bag.add_cyl_uv((0.5 * (su0 + su1), vc, zf + 0.706), (0.5 * (su0 + su1), vc, zf + 0.718), 0.032, 0.032, 10, "DRUG_Chrome", cap0=False)
    # Chrome high-arc laboratory gooseneck water faucet + green cold-water valve (clean 0-SAT joint!)
    bag.add_cyl_uv((u0 + 0.79, vc, zf + 0.90), (u0 + 0.79, vc, zf + 1.24), 0.015, 0.013, 8, "DRUG_Chrome")
    bag.add_cyl_uv((u0 + 0.775, vc, zf + 1.22), (u0 + 0.56, vc, zf + 1.18), 0.012, 0.011, 8, "DRUG_Chrome")
    bag.add_cyl_uv((u0 + 0.79, vc + 0.09, zf + 0.90), (u0 + 0.79, vc + 0.09, zf + 0.98), 0.018, 0.018, 8, "DRUG_Valve_Green")

    # 3. Upright Black Epoxy Sink Divider Wall & Glassware Drying Pegboard (P13!)
    bag.add_box_uv(u0 + 0.85, u0 + 0.91, vc - hw + 0.04, vc + hw - 0.04, zf + 0.90, zf + 2.02, "DRUG_Epoxy_Black")
    # Stainless steel pegboard panel + angled drying pegs facing sink
    bag.add_box_uv(u0 + 0.83, u0 + 0.852, vc - 0.48, vc + 0.48, zf + 1.15, zf + 1.82, "DRUG_Stainless")
    for r_p in range(3):
        for c_p in range(5):
            vp_g = vc - 0.36 + c_p * 0.18
            zp_g = zf + 1.26 + r_p * 0.18
            bag.add_cyl_uv((u0 + 0.835, vp_g, zp_g), (u0 + 0.70, vp_g, zp_g + 0.09), 0.008, 0.007, 6, "DRUG_Lab_Shelf_White")

    # 4. Central Vertical White Utility Chase & 2-Tier Overhead Steel Reagent Shelving (anchored solidly into chase -> 0 floating!)
    for su_col in (u0 + 1.12, 0.5 * (u0 + 1.12 + u1 - 0.18), u1 - 0.18):
        bag.add_box_uv(su_col - 0.06, su_col + 0.06, vc - 0.08, vc + 0.08, zf + 0.90, zf + 2.25, "DRUG_Lab_Shelf_White")
    for zs_r in (zf + 1.38, zf + 1.80):
        bag.add_box_uv(u0 + 1.04, u1 - 0.08, vc - 0.36, vc - 0.05, zs_r, zs_r + 0.032, "DRUG_Lab_Shelf_White")
        bag.add_box_uv(u0 + 1.04, u1 - 0.08, vc + 0.05, vc + 0.36, zs_r, zs_r + 0.032, "DRUG_Lab_Shelf_White")
        # Stocked amber/cyan/clear chemical reagent bottles & Erlenmeyer flasks seated directly on shelves!
        for bi_r in range(5):
            bu = u0 + 1.28 + bi_r * ((length - 1.55) / 5.0)
            bm_r = ["DRUG_Reagent_Amber", "DRUG_Reagent_Cyan", "DRUG_Glass_Clear", "DRUG_Lab_Shelf_White"][(bi_r + int(zs_r * 10)) % 4]
            bag.add_cyl_uv((bu, vc - 0.22, zs_r + 0.030), (bu, vc - 0.22, zs_r + 0.21), 0.042, 0.038, 10, bm_r)
            bag.add_cyl_uv((bu + 0.16, vc + 0.22, zs_r + 0.030), (bu + 0.16, vc + 0.22, zs_r + 0.18), 0.038, 0.018, 10, "DRUG_Reagent_Amber")

    # 5. Wheeled Chrome-Ring Charcoal Lab Stools (legs start 22 mm radially off center post -> 0 Chrome SAT!)
    if add_stools:
        for us_t, vs_t in [(u0 + 1.65, vc - hw - 0.34), (u1 - 0.95, vc + hw + 0.34)]:
            bag.add_cyl_uv((us_t, vs_t, zf + 0.56), (us_t, vs_t, zf + 0.62), 0.175, 0.175, 14, "DRUG_Accent_Charcoal")
            bag.add_cyl_uv((us_t, vs_t, zf + 0.18), (us_t, vs_t, zf + 0.56), 0.025, 0.025, 10, "DRUG_Chrome")
            for li_s in range(4):
                ang = li_s * (math.pi * 0.5) + 0.4
                ca, sa = math.cos(ang), math.sin(ang)
                bag.add_cyl_uv((us_t + 0.022 * ca, vs_t + 0.022 * sa, zf + 0.24),
                               (us_t + 0.22 * ca, vs_t + 0.22 * sa, zf), 0.014, 0.013, 7, "DRUG_Chrome")


def add_chemical_fume_hood(bag, uc, vc, zf, zc, facing="+V"):
    """Detailed 6-ft Taupe Chemical Fume Hood (1.90 m W x 0.92 m D, P12 & P15 exact match!):
    - Under-hood FLAMMABLE / ACID vented base cabinets w/ chrome pulls & safety signage
    - Recessed black epoxy chemical deck, glass vertical-rising sash, interior fluorescent worklight & glassware
    - 5 color-coded utility control knobs (green/orange/yellow/blue/black) on left & right side posts
    - Top taupe exhaust plenum box rising flush to ACT ceiling!
    """
    hw, hd = 0.94, 0.45
    sgn = +1 if facing in ("+V", "+U") else -1
    if facing in ("+V", "-V"):
        # Runs along U (uc-0.94..uc+0.94), faces +-V
        v_back = vc - sgn * hd
        v_front = vc + sgn * hd
        va0, va1 = min(v_back, v_front), max(v_back, v_front)
        # Base FLAMMABLE/ACID cabinets + dark toe-kick
        bag.add_box_uv(uc - hw + 0.03, uc + hw - 0.03, va0 + 0.04, va1 - 0.04, zf, zf + 0.10, "DRUG_Baseboard_Rubber")
        bag.add_box_uv(uc - hw, uc + hw, va0, va1, zf + 0.10, zf + 0.88, "DRUG_Lab_Taupe")
        # Black epoxy chemical deck
        bag.add_box_uv(uc - hw, uc + hw, va0, va1, zf + 0.88, zf + 0.93, "DRUG_Epoxy_Black")
        # Back wall strictly BETWEEN jamb posts + Left/Right jamb posts enclosing bright white hood chamber -> ZERO SAT!
        vb_lo, vb_hi = min(v_back + sgn * 0.010, v_back + sgn * 0.14), max(v_back + sgn * 0.010, v_back + sgn * 0.14)
        bag.add_box_uv(uc - hw + 0.165, uc + hw - 0.165, vb_lo, vb_hi, zf + 0.935, zf + 2.375, "DRUG_Drywall_White")
        bag.add_box_uv(uc - hw, uc - hw + 0.16, va0, va1, zf + 0.93, zf + 2.38, "DRUG_Lab_Taupe")
        bag.add_box_uv(uc + hw - 0.16, uc + hw, va0, va1, zf + 0.93, zf + 2.38, "DRUG_Lab_Taupe")
        # Upper exhaust header & plenum rising flush to ACT ceiling zc
        bag_labs_zc = zc
        bag.add_box_uv(uc - hw, uc + hw, va0, va1, zf + 2.38, bag_labs_zc, "DRUG_Lab_Taupe")
        # Vertical-rising glass sash + wider aluminum handle (10 mm wider ends -> 0 coplanar Glass/Alum SAT!)
        vs_lo, vs_hi = min(v_front - sgn * 0.08, v_front - sgn * 0.055), max(v_front - sgn * 0.08, v_front - sgn * 0.055)
        bag.add_box_uv(uc - hw + 0.17, uc + hw - 0.17, vs_lo, vs_hi, zf + 1.47, zf + 2.35, "DRUG_Glass_Clear")
        bag.add_box_uv(uc - hw + 0.16, uc + hw - 0.16, vs_lo - 0.01, vs_hi + 0.01, zf + 1.44, zf + 1.495, "DRUG_Alum_Silver")
        # 5 Color-Coded Utility Knobs on left jamb post (Green/Yellow/Orange/Blue/Black, P12/P15!)
        for ki, km in enumerate(["DRUG_Valve_Green", "DRUG_Valve_Yellow", "DRUG_Valve_Orange", "DRUG_Valve_Blue", "DRUG_Epoxy_Black"]):
            zk = zf + 1.12 + ki * 0.18
            bag.add_cyl_uv((uc - hw + 0.08, v_front, zk), (uc - hw + 0.08, v_front + sgn * 0.045, zk), 0.024, 0.020, 8, km)
        # FLAMMABLE safety warning placard on lower cabinet face (UV quad from posters atlas Q2!)
        vp_a, vp_b = min(v_front + sgn * 0.008, v_front + sgn * 0.022), max(v_front + sgn * 0.008, v_front + sgn * 0.022)
        bag.add_art_box_uv(uc - 0.35, uc + 0.35, vp_a, vp_b, zf + 0.42, zf + 0.78,
                           "DRUG_Poster_Atlas", "DRUG_Lab_Taupe", "+V" if sgn > 0 else "-V", uv_rect=(0.0, 0.25, 0.5, 0.5))
        # Interior glassware on dark epoxy work deck
        bag.add_cyl_uv((uc - 0.32, vc, zf + 0.932), (uc - 0.32, vc, zf + 1.18), 0.055, 0.025, 10, "DRUG_Reagent_Amber")
        bag.add_cyl_uv((uc + 0.24, vc, zf + 0.932), (uc + 0.24, vc, zf + 1.14), 0.048, 0.048, 10, "DRUG_Reagent_Cyan")


def add_conference_room(bag, u0, u1, v0, v1, zf, screen_wall="+U", rows=False):
    """Furnish either F1 Main Seminar Conference Room (rows=True, P14 match!) or executive boardroom (rows=False)."""
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    if rows:
        # P14 exact match: 3 rows of cherry-wood seminar tables + olive-gold mesh rolling chairs + AV podium + 85" screen!
        for ri, rv in enumerate([v0 + 1.85, v0 + 3.45, v0 + 5.05]):
            bag.add_box_uv(u0 + 1.10, u1 - 1.25, rv - 0.34, rv + 0.34, zf + 0.72, zf + 0.76, "DRUG_Wood_Cherry")
            for lu in (u0 + 1.25, uc, u1 - 1.40):
                bag.add_cyl_uv((lu, rv - 0.24, zf), (lu, rv - 0.24, zf + 0.72), 0.024, 0.024, 8, "DRUG_Alum_Silver")
                bag.add_cyl_uv((lu, rv + 0.24, zf), (lu, rv + 0.24, zf + 0.72), 0.024, 0.024, 8, "DRUG_Alum_Silver")
            # 5 Olive-Gold ergonomic rolling chairs per row facing South/East screen
            for ci in range(5):
                cu = u0 + 1.50 + ci * 0.92
                bag.add_box_uv(cu - 0.22, cu + 0.22, rv + 0.42, rv + 0.84, zf + 0.44, zf + 0.49, "DRUG_Accent_Charcoal")
                bag.add_box_uv(cu - 0.22, cu + 0.22, rv + 0.79, rv + 0.85, zf + 0.49, zf + 0.92, "DRUG_Chair_OliveGold")
                bag.add_cyl_uv((cu, rv + 0.63, zf + 0.04), (cu, rv + 0.63, zf + 0.44), 0.028, 0.028, 8, "DRUG_Alum_Silver")
                bag.add_cyl_uv((cu, rv + 0.63, zf), (cu, rv + 0.63, zf + 0.04), 0.24, 0.24, 8, "DRUG_Accent_Charcoal")
        # Black AV Instructor Podium w/ monitor (P14!)
        bag.add_box_uv(u1 - 1.05, u1 - 0.45, vc - 0.55, vc + 0.55, zf, zf + 1.02, "DRUG_Accent_Charcoal")
        bag.add_box_uv(u1 - 0.85, u1 - 0.78, vc - 0.26, vc + 0.26, zf + 1.06, zf + 1.38, "DRUG_Screen_Dark")
        bag.add_box_uv(u1 - 0.84, u1 - 0.79, vc - 0.04, vc + 0.04, zf + 1.02, zf + 1.06, "DRUG_Alum_Silver")
    else:
        # Executive boardroom oval/rectangular cherry conference table + rolling chairs
        tw = min(2.80, (u1 - u0) - 1.80)
        td = min(1.30, (v1 - v0) - 1.80)
        bag.add_box_uv(uc - tw * 0.5, uc + tw * 0.5, vc - td * 0.5, vc + td * 0.5, zf + 0.72, zf + 0.76, "DRUG_Wood_Cherry")
        for lu in (uc - tw * 0.35, uc + tw * 0.35):
            bag.add_cyl_uv((lu, vc, zf), (lu, vc, zf + 0.72), 0.08, 0.08, 10, "DRUG_Alum_Silver")
        for ci in range(3):
            cu = uc - tw * 0.35 + ci * (tw * 0.35)
            for sv in (-1, +1):
                cv = vc + sv * (td * 0.5 + 0.34)
                bag.add_box_uv(cu - 0.22, cu + 0.22, cv - 0.20, cv + 0.20, zf + 0.44, zf + 0.49, "DRUG_Accent_Charcoal")
                bag.add_box_uv(cu - 0.22, cu + 0.22, cv + sv * 0.16, cv + sv * 0.22, zf + 0.49, zf + 0.90, "DRUG_Chair_OliveGold")
                bag.add_cyl_uv((cu, cv, zf), (cu, cv, zf + 0.44), 0.03, 0.03, 8, "DRUG_Alum_Silver")

    # 85-inch Wall-Mounted Molecular Docking Display (anchored solidly to wall -> 0 floating!)
    if screen_wall == "+U":
        bag.add_art_box_uv(u1 - 0.06, u1 + 0.05, vc - 1.05, vc + 1.05, zf + 1.25, zf + 2.42,
                           "DRUG_Conf_Screen", "DRUG_Screen_Dark", "-U")
    elif screen_wall == "-V":
        bag.add_art_box_uv(uc - 1.05, uc + 1.05, v0 - 0.05, v0 + 0.06, zf + 1.25, zf + 2.42,
                           "DRUG_Conf_Screen", "DRUG_Screen_Dark", "+V")
    elif screen_wall == "-U":
        bag.add_art_box_uv(u0 - 0.16, u0 + 0.06, vc - 1.05, vc + 1.05, zf + 1.25, zf + 2.42,
                           "DRUG_Conf_Screen", "DRUG_Screen_Dark", "+U")


def add_pi_office(bag, u0, u1, v0, v1, zf, desk_side="east"):
    """Furnished Faculty / PI Office or Paired Write-Up Pod cleanly clear of exterior windows!"""
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    # Executive oak/cherry desk (0.72 x 1.65 m) + monitor + task chair + guest chair + credenza
    du = u0 + 0.95 if desk_side == "east" else u1 - 0.95
    bag.add_box_uv(du - 0.36, du + 0.36, vc - 0.82, vc + 0.82, zf + 0.72, zf + 0.76, "DRUG_Wood_Oak")
    bag.add_box_uv(du - 0.34, du + 0.34, vc - 0.80, vc - 0.38, zf, zf + 0.72, "DRUG_Wood_Oak")
    bag.add_box_uv(du - 0.34, du + 0.34, vc + 0.38, vc + 0.80, zf, zf + 0.72, "DRUG_Wood_Oak")
    # Flat-panel monitor & keyboard
    bag.add_box_uv(du - 0.04, du + 0.02, vc - 0.30, vc + 0.30, zf + 0.84, zf + 1.18, "DRUG_Screen_Dark")
    bag.add_box_uv(du - 0.03, du + 0.03, vc - 0.05, vc + 0.05, zf + 0.76, zf + 0.84, "DRUG_Alum_Silver")
    # Rolling task chair behind desk
    cu_ch = du + (0.62 if desk_side == "east" else -0.62)
    bag.add_box_uv(cu_ch - 0.22, cu_ch + 0.22, vc - 0.22, vc + 0.22, zf + 0.44, zf + 0.49, "DRUG_Chair_Navy")
    bag.add_box_uv(cu_ch + (0.16 if desk_side == "east" else -0.22),
                   cu_ch + (0.22 if desk_side == "east" else -0.16), vc - 0.22, vc + 0.22, zf + 0.49, zf + 0.92, "DRUG_Chair_Navy")
    bag.add_cyl_uv((cu_ch, vc, zf), (cu_ch, vc, zf + 0.44), 0.03, 0.03, 8, "DRUG_Alum_Silver")


def _add_rot_box_uv(bag, uc, vc, ang, lx0, lx1, ly0, ly1, z0, z1, mat_name):
    """Closed oriented box rotated by `ang` around (uc, vc) in (U, V) space (zero SAT, crisp outward normals!)."""
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, z):
        return uv_pt(uc + lx * ca - ly * sa, vc + lx * sa + ly * ca, z)
    corners = [
        pt(lx0, ly0, z0), pt(lx1, ly0, z0), pt(lx1, ly1, z0), pt(lx0, ly1, z0),
        pt(lx0, ly0, z1), pt(lx1, ly0, z1), pt(lx1, ly1, z1), pt(lx0, ly1, z1),
    ]
    vs = [bag.bm.verts.new(p) for p in corners]
    mi = bag.mat_idx(mat_name)
    du, dv, dz = lx1 - lx0, ly1 - ly0, z1 - z0
    f_defs = [
        ((vs[0], vs[3], vs[2], vs[1]), ((0, 0), (0, dv), (du, dv), (du, 0))),
        ((vs[4], vs[5], vs[6], vs[7]), ((0, 0), (du, 0), (du, dv), (0, dv))),
        ((vs[0], vs[1], vs[5], vs[4]), ((0, 0), (du, 0), (du, dz), (0, dz))),
        ((vs[2], vs[3], vs[7], vs[6]), ((0, 0), (du, 0), (du, dz), (0, dz))),
        ((vs[3], vs[0], vs[4], vs[7]), ((0, 0), (dv, 0), (dv, dz), (0, dz))),
        ((vs[1], vs[2], vs[6], vs[5]), ((0, 0), (dv, 0), (dv, dz), (0, dz))),
    ]
    for fv, uvs in f_defs:
        bag._add_face(fv, mi, uvs)


def add_commons_lounge_cluster(bag, uc, vc, zf):
    """Signature SW Commons lounge grouping: crisp round white table + 4 rotated upholstered club armchairs (P11 match!)."""
    bag.add_cyl_uv((uc, vc, zf + 0.44), (uc, vc, zf + 0.48), 0.52, 0.52, 20, "DRUG_Table_White")
    bag.add_cyl_uv((uc, vc, zf + 0.018), (uc, vc, zf + 0.44), 0.045, 0.045, 10, "DRUG_Alum_Silver")
    bag.add_cyl_uv((uc, vc, zf), (uc, vc, zf + 0.025), 0.26, 0.26, 16, "DRUG_Alum_Silver")
    for ci in range(4):
        ang = ci * (math.pi * 0.5) + 0.45  # outward radial angle from table center -> chair local +X points outward!
        cu = uc + 1.08 * math.cos(ang)
        cv = vc + 1.08 * math.sin(ang)
        # Upholstered lower plinth + plush seat cushion
        _add_rot_box_uv(bag, cu, cv, ang, -0.32, 0.30, -0.34, 0.34, zf + 0.14, zf + 0.34, "DRUG_Lounge_Grey")
        _add_rot_box_uv(bag, cu, cv, ang, -0.30, 0.18, -0.26, 0.26, zf + 0.34, zf + 0.45, "DRUG_Lounge_Back")
        # Full-width upholstered backrest (strictly behind cushion -> 0 SAT!)
        _add_rot_box_uv(bag, cu, cv, ang, 0.19, 0.31, -0.34, 0.34, zf + 0.34, zf + 0.80, "DRUG_Lounge_Grey")
        # Left & right sculpted upholstered armrests (flush to backrest -> 0 SAT!)
        _add_rot_box_uv(bag, cu, cv, ang, -0.28, 0.18, -0.34, -0.265, zf + 0.34, zf + 0.62, "DRUG_Lounge_Grey")
        _add_rot_box_uv(bag, cu, cv, ang, -0.28, 0.18, 0.265, 0.34, zf + 0.34, zf + 0.62, "DRUG_Lounge_Grey")
        # 4 Tapered brushed-aluminum legs
        ca, sa = math.cos(ang), math.sin(ang)
        for lx in (-0.25, 0.24):
            for ly in (-0.26, 0.26):
                lu, lv = cu + lx * ca - ly * sa, cv + lx * sa + ly * ca
                bag.add_cyl_uv((lu, lv, zf), (lu, lv, zf + 0.14), 0.014, 0.020, 8, "DRUG_Alum_Silver")


def build_f1_interiors(bag_comm, bag_labs, lights):
    zf = Z_F1_FLOOR
    z_tile = zf + 0.012
    z_rug  = zf + 0.024

    # --- 1. SW DOUBLE-HEIGHT COMMONS ATRIUM & MAIN ENTRANCE LOBBY (P11 exact match!) ---
    # Warm stone & walnut Reception Desk inside Main Entrance (U = -13.6..-12.6, V = -21.8..-18.6)
    bag_comm.add_box_uv(-13.45, -12.65, -21.70, -18.70, z_tile, z_tile + 0.10, "DRUG_Baseboard_Rubber")
    bag_comm.add_box_uv(-13.50, -12.60, -21.75, -18.65, z_tile + 0.10, z_tile + 1.04, "DRUG_Wood_Walnut")
    bag_comm.add_box_uv(-13.56, -12.56, -21.80, -18.60, z_tile + 1.04, z_tile + 1.10, "DRUG_Precast_Cream")
    # Realistic 24-inch widescreen reception desktop monitor + slim silver stand + keyboard
    bag_comm.add_box_uv(-13.12, -13.08, -20.47, -19.93, z_tile + 1.19, z_tile + 1.50, "DRUG_Screen_Dark")
    bag_comm.add_box_uv(-13.11, -13.09, -20.23, -20.17, z_tile + 1.115, z_tile + 1.19, "DRUG_Alum_Silver")
    bag_comm.add_box_uv(-13.18, -13.02, -20.30, -20.10, z_tile + 1.10, z_tile + 1.115, "DRUG_Alum_Silver")
    bag_comm.add_box_uv(-12.96, -12.82, -20.42, -19.98, z_tile + 1.10, z_tile + 1.115, "DRUG_Accent_Charcoal")
    # Iconic "PURDUE UNIVERSITY INSTITUTE FOR DRUG DISCOVERY" Feature Plaque anchored solidly into South Stair West Wall!
    bag_comm.add_art_box_uv(-7.18, -7.09, -22.10, -19.95, z_tile + 1.35, z_tile + 2.55,
                            "DRUG_Lobby_Sign", "DRUG_Purdue_Gold", "-U")
    # Building Directory Plaque anchored into Commons North Wall (V = -4.27, facing -V)
    bag_comm.add_art_box_uv(-16.10, -14.80, -4.34, -4.24, z_tile + 1.25, z_tile + 2.25,
                            "DRUG_Poster_Atlas", "DRUG_Alum_Silver", "-V", uv_rect=(0.5, 0.0, 1.0, 0.5))
    # 3 Signature Commons Lounge Groupings along West Glass Curtainwall (P11!)
    for vc_l in (-15.20, -11.40, -7.60):
        add_commons_lounge_cluster(bag_comm, -16.40, vc_l, z_rug)
    # Linear architectural perimeter fin-tube radiator bench along West Commons glass (P11!)
    bag_comm.add_box_uv(-18.74, -18.42, -17.50, -5.20, z_tile, z_tile + 0.34, "DRUG_Alum_Silver")

    # --- 2. F1 MAIN CONFERENCE / SEMINAR ROOM (U=-10.2..-3.3, V=-17.7..-10.3, P14 exact match!) ---
    add_conference_room(bag_comm, -10.20, -3.30, -17.70, -10.30, zf, screen_wall="+U", rows=True)

    # --- 3. F1 CENTRAL OPEN WET CHEMISTRY & BIOLOGY LABS (U=-10.2..+10.2, V=-9.5..+16.5, P12/P13/P15!) ---
    # 6 Double-Sided Taupe Steel Island Benches w/ Carved Hollow Epoxy Sinks, Pegboards, 2-Tier Shelves & Stools!
    for uc_b in (-6.60, 6.60):
        for vc_b in (-6.20, -0.80, 12.20):
            add_lab_island_bench(bag_labs, uc_b, vc_b, zf, length=4.80, add_stools=True)
    # 8 Six-Foot Taupe Chemical Fume Hoods (along North lab wall V=+16.50 & South lab wall V=-9.50 + SE Wet Lab!)
    for uf_h in (-8.40, -4.20, 4.20, 8.40):
        add_chemical_fume_hood(bag_labs, uf_h, 16.05, zf, Z_F1_CEIL, facing="-V")
        add_chemical_fume_hood(bag_labs, uf_h, -9.05, zf, Z_F1_CEIL, facing="+V")
    # F1 SE Wet Lab Module (U = +1.90..+10.20, V = -17.70..-10.30): Island bench + 2 Fume Hoods!
    add_lab_island_bench(bag_labs, 6.20, -14.00, zf, length=4.40, add_stools=True)
    for uf_se in (4.20, 8.20):
        add_chemical_fume_hood(bag_labs, uf_se, -17.25, zf, Z_F1_CEIL, facing="+V")
    # Central Instrument Lab & Cell Culture Core Equipment (U = -2.30..+2.30, V = -7.0..+14.5)
    for vi_c in (-4.80, -1.80, 3.80, 6.40, 11.80):
        bag_labs.add_box_uv(-1.70, 1.70, vi_c - 0.42, vi_c + 0.42, zf, zf + 0.88, "DRUG_Lab_Taupe")
        bag_labs.add_box_uv(-1.72, 1.72, vi_c - 0.44, vi_c + 0.44, zf + 0.88, zf + 0.92, "DRUG_Epoxy_Black")
        # Benchtop HPLC / Mass-Spectrometer / Biosafety Analyzer units
        bag_labs.add_box_uv(-1.30, -0.25, vi_c - 0.28, vi_c + 0.28, zf + 0.92, zf + 1.54, "DRUG_Lab_Instrument")
        bag_labs.add_box_uv(0.25, 1.30, vi_c - 0.28, vi_c + 0.28, zf + 0.92, zf + 1.46, "DRUG_Lab_Instrument")
        bag_labs.add_box_uv(0.45, 1.10, vi_c - 0.30, vi_c - 0.28, zf + 1.12, zf + 1.38, "DRUG_Screen_Dark")
    # Emergency Deluge Safety Shower & Eyewash Station near North Lab entrance (P12 left!)
    bag_labs.add_cyl_uv((-9.80, 14.50, zf), (-9.80, 14.50, Z_F1_CEIL), 0.024, 0.024, 10, "DRUG_Chrome")
    bag_labs.add_cyl_uv((-9.80, 14.50, zf + 2.38), (-9.40, 14.50, zf + 2.38), 0.020, 0.020, 8, "DRUG_Chrome")
    bag_labs.add_cyl_uv((-9.40, 14.50, zf + 2.24), (-9.40, 14.50, zf + 2.38), 0.11, 0.03, 12, "DRUG_Chrome")
    bag_labs.add_cyl_uv((-9.80, 14.50, zf + 0.98), (-9.45, 14.50, zf + 0.98), 0.018, 0.018, 8, "DRUG_Chrome")
    bag_labs.add_cyl_uv((-9.45, 14.50, zf + 0.94), (-9.45, 14.50, zf + 1.02), 0.14, 0.16, 12, "DRUG_Stainless")

    # --- 4. F1 PERIMETER PI OFFICES, WRITE-UP SUITES, NW CONFERENCE, RECEIVING & CORRIDOR POSTERS ---
    for vp_w in (-1.60, 4.20, 10.50, 16.80):
        add_pi_office(bag_labs, -16.15, -12.75, vp_w - 2.40, vp_w + 2.40, zf + 0.012, desk_side="west")
    for vp_e in (-5.60, 0.80, 7.10, 13.30, 18.10):
        add_pi_office(bag_labs, 12.75, 16.20, vp_e - 2.30, vp_e + 2.30, zf + 0.012, desk_side="east")
    add_conference_room(bag_labs, -14.05, -8.38, 19.95, 23.75, zf, screen_wall="-V", rows=False)
    # Framed Scientific Research Posters along East & West Corridors!
    for pv_p, qr in [(-6.0, (0.0, 0.5, 0.5, 1.0)), (4.5, (0.5, 0.5, 1.0, 1.0)), (13.0, (0.0, 0.5, 0.5, 1.0))]:
        bag_comm.add_art_box_uv(-10.42, -10.37, pv_p - 0.72, pv_p + 0.72, zf + 1.25, zf + 2.25,
                                "DRUG_Poster_Atlas", "DRUG_Alum_Silver", "-U", uv_rect=qr)
        bag_comm.add_art_box_uv(10.37, 10.42, pv_p - 0.72, pv_p + 0.72, zf + 1.25, zf + 2.25,
                                "DRUG_Poster_Atlas", "DRUG_Alum_Silver", "+U", uv_rect=qr)
    # SE 1-Story Receiving & Mail Shelving + B.D. Desk
    bag_labs.add_box_uv(16.85, 17.55, -22.20, -18.80, zf, zf + 2.05, "DRUG_Alum_Silver")
    add_pi_office(bag_labs, 16.80, 19.55, -14.20, -9.40, zf, desk_side="east")
    # Chemical Storage Steel Cabinets (U = +8.30..+12.40, V = -22.50..-19.95)
    for uc_ch in (9.20, 10.80):
        bag_labs.add_box_uv(uc_ch - 0.55, uc_ch + 0.55, -22.45, -21.85, zf, zf + 1.85, "DRUG_Valve_Yellow")


# ---------------------------------------------------------------------------
# FLOOR 2 & FLOOR 3 INTERIORS (PLAN2 MATCH) + CYCLES LIGHTING + SAVE
# ---------------------------------------------------------------------------
def build_upper_floor_interiors(bag_f2, bag_f3, lights):
    for fl_i, bag, zf, zc in [
        (2, bag_f2, Z_F2_FLOOR, Z_F2_CEIL),
        (3, bag_f3, Z_F3_FLOOR, Z_F3_CEIL),
    ]:
        # 1. SW Commons Study Gallery (U=-13.8..-7.5, V=-22.4..-18.6; plus F3 terrace lounge!)
        add_commons_lounge_cluster(bag, -10.60, -20.80, zf)
        if fl_i == 3:
            add_commons_lounge_cluster(bag, -14.60, -14.80, zf)
            add_commons_lounge_cluster(bag, -14.60, -8.20, zf)
            # Outdoor West F3 Terrace Bistro Tables (resting directly on Z = +10.27 m terrace slab -> 0 floating!)
            for vt_o in (-14.50, -8.20):
                bag.add_cyl_uv((-17.75, vt_o, Z_COMM_TOP + 0.69), (-17.75, vt_o, Z_COMM_TOP + 0.73), 0.45, 0.45, 16, "DRUG_Alum_Silver")
                bag.add_cyl_uv((-17.75, vt_o, Z_COMM_TOP - 0.030), (-17.75, vt_o, Z_COMM_TOP + 0.69), 0.04, 0.04, 10, "DRUG_Bronze_Dark")

        # 2. Full 4-Bay Central Open Wet Labs (8 Double-Sided Island Benches + 8 Chemical Fume Hoods + Core Instruments!)
        for uc_b in (-6.60, 6.60):
            for vc_b in (-14.00, -6.20, -0.80, 12.20):
                add_lab_island_bench(bag, uc_b, vc_b, zf, length=4.80, add_stools=True)
        for uf_h in (-8.40, -4.20, 4.20, 8.40):
            add_chemical_fume_hood(bag, uf_h, 16.05, zf, zc, facing="-V")
            add_chemical_fume_hood(bag, uf_h, -17.05, zf, zc, facing="+V")
        # Central Cell Culture, Instrument Lab & Equipment Core
        for vi_c in (-12.50, -4.80, -1.80, 3.80, 6.40, 11.80):
            bag.add_box_uv(-1.70, 1.70, vi_c - 0.42, vi_c + 0.42, zf, zf + 0.88, "DRUG_Lab_Taupe")
            bag.add_box_uv(-1.72, 1.72, vi_c - 0.44, vi_c + 0.44, zf + 0.88, zf + 0.92, "DRUG_Epoxy_Black")
            bag.add_box_uv(-1.25, -0.20, vi_c - 0.28, vi_c + 0.28, zf + 0.92, zf + 1.50, "DRUG_Lab_Instrument")
            bag.add_box_uv(0.25, 1.25, vi_c - 0.28, vi_c + 0.28, zf + 0.92, zf + 1.44, "DRUG_Lab_Instrument")

        # 3. West & East Perimeter PI Offices & Graduate Write-Up Suites (all clear of 4-lite exterior windows!)
        for vp_w in (-1.60, 4.20, 10.50, 16.80):
            add_pi_office(bag, -16.15, -12.75, vp_w - 2.40, vp_w + 2.40, zf, desk_side="west")
        for vp_e in (-5.60, 0.80, 7.10, 13.30, 18.10):
            add_pi_office(bag, 12.75, 16.20, vp_e - 2.30, vp_e + 2.30, zf, desk_side="east")
        # Southern East Office above 1-story SE roof (U=+12.75..+16.20, V=-14.80..-9.00)
        add_pi_office(bag, 12.75, 16.20, -14.80, -9.20, zf, desk_side="east")

        # 4. NW & SE Conference Rooms (executive boardroom w/ 85" screen!)
        add_conference_room(bag, -14.05, -8.38, 19.95, 23.75, zf, screen_wall="-V", rows=False)
        add_conference_room(bag, 12.70, 16.22, -22.55, -18.10, zf, screen_wall="-U", rows=False)

        # 5. Corridor Scientific Research Posters
        for pv_p, qr in [(-6.0, (0.5, 0.5, 1.0, 1.0)), (6.5, (0.0, 0.5, 0.5, 1.0))]:
            bag.add_art_box_uv(-10.42, -10.37, pv_p - 0.72, pv_p + 0.72, zf + 1.25, zf + 2.25,
                               "DRUG_Poster_Atlas", "DRUG_Alum_Silver", "-U", uv_rect=qr)
            bag.add_art_box_uv(10.37, 10.42, pv_p - 0.72, pv_p + 0.72, zf + 1.25, zf + 2.25,
                               "DRUG_Poster_Atlas", "DRUG_Alum_Silver", "+U", uv_rect=qr)


def add_room_lights(lights):
    """Balanced invisible native Cycles AREA ceiling lights illuminating every room across F1, F2 & F3."""
    for fl_i, zc in [(1, Z_F1_CEIL), (2, Z_F2_CEIL), (3, Z_F3_CEIL)]:
        zl = zc - 0.24
        # Central Open Wet Labs (bright crisp laboratory 5000K-neutral lighting!)
        for lu in (-6.5, 0.0, 6.5):
            for lv in (-6.0, 4.0, 13.0):
                lights.append((f"DRUG_LT_F{fl_i}_Lab_{int(lu)}_{int(lv)}", uv_pt(lu, lv, zl), 520, 2.2, (0.98, 0.99, 1.0)))
        if fl_i >= 2:
            for lu in (-6.5, 6.5):
                lights.append((f"DRUG_LT_F{fl_i}_LabS_{int(lu)}", uv_pt(lu, -13.8, zl), 480, 2.0, (0.98, 0.99, 1.0)))
        # West & East Perimeter Offices + Corridors
        for lv in (-1.5, 7.5, 16.5):
            lights.append((f"DRUG_LT_F{fl_i}_WOff_{int(lv)}", uv_pt(-14.4, lv, zl), 320, 1.6, (1.0, 0.97, 0.92)))
            lights.append((f"DRUG_LT_F{fl_i}_EOff_{int(lv)}", uv_pt(14.4, lv, zl), 320, 1.6, (1.0, 0.97, 0.92)))
        # NW & SE Conference Rooms
        lights.append((f"DRUG_LT_F{fl_i}_NWConf", uv_pt(-11.2, 21.8, zl), 340, 1.8, (1.0, 0.97, 0.92)))
        if fl_i >= 2:
            lights.append((f"DRUG_LT_F{fl_i}_SEConf", uv_pt(14.5, -20.4, zl), 340, 1.8, (1.0, 0.97, 0.92)))
        # SW Commons Gallery
        lights.append((f"DRUG_LT_F{fl_i}_SWComm", uv_pt(-11.0, -20.8, zl), 380, 2.0, (1.0, 0.96, 0.90)))
    # F1 Hero Spaces: Double-Height SW Commons Atrium + Main Conference Room + SE Wet Lab + SE Receiving
    lights.append(("DRUG_LT_F1_Commons_N", uv_pt(-16.2, -8.5, 7.40), 750, 3.0, (1.0, 0.95, 0.88)))
    lights.append(("DRUG_LT_F1_Commons_S", uv_pt(-16.2, -14.8, 7.40), 750, 3.0, (1.0, 0.95, 0.88)))
    lights.append(("DRUG_LT_F1_MainConf",  uv_pt(-6.8, -14.0, Z_F1_CEIL - 0.24), 560, 2.6, (1.0, 0.96, 0.90)))
    lights.append(("DRUG_LT_F1_SELab",     uv_pt(6.2, -14.0, Z_F1_CEIL - 0.24), 500, 2.2, (0.98, 0.99, 1.0)))
    lights.append(("DRUG_LT_F1_Receiving", uv_pt(18.2, -16.0, Z_F1_CEIL - 0.24), 320, 1.8, (1.0, 0.97, 0.93)))


def main():
    # Clean factory reset
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    col = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    col.objects.link(root)

    build_materials()

    # 9 Logical Museum-Grade Mesh Buckets
    bag_ext   = BMeshBag("DRUG_Ext_Masonry_Precast")
    bag_roof  = BMeshBag("DRUG_Ext_Roof_Butterfly")
    bag_glz   = BMeshBag("DRUG_Ext_Glazing_Mullions")
    bag_int   = BMeshBag("DRUG_Int_Structure_Slabs")
    bag_st    = BMeshBag("DRUG_Int_Stairs_Elevators")
    bag_f1c   = BMeshBag("DRUG_Int_F1_Commons_Conf")
    bag_f1l   = BMeshBag("DRUG_Int_F1_Labs_Offices")
    bag_f2    = BMeshBag("DRUG_Int_F2_Interior")
    bag_f3    = BMeshBag("DRUG_Int_F3_Interior")

    lights = []
    build_exterior(bag_ext, bag_roof, bag_glz)
    build_interior_structure(bag_int, bag_st, bag_f1l, lights)
    build_f1_interiors(bag_f1c, bag_f1l, lights)
    build_upper_floor_interiors(bag_f2, bag_f3, lights)
    add_room_lights(lights)

    meshes = []
    for bag in (bag_ext, bag_roof, bag_glz, bag_int, bag_st, bag_f1c, bag_f1l, bag_f2, bag_f3):
        bmesh.ops.recalc_face_normals(bag.bm, faces=bag.bm.faces)
        ob = bag.to_object(col, root)
        meshes.append(ob)

    # Create strictly invisible native Cycles AREA ceiling lights parented to AssetRoot
    for lname, lpos, lwatts, lsize, lcol in lights:
        ld = bpy.data.lights.new(name=lname, type="AREA")
        ld.energy = lwatts
        ld.shape = "SQUARE"
        ld.size = lsize
        ld.color = lcol
        lo = bpy.data.objects.new(lname, ld)
        lo.location = lpos
        lo.rotation_euler = (0.0, 0.0, 0.0)  # Points straight down (-Z)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.visible_diffuse = True
        col.objects.link(lo)
        lo.parent = root

    # Pack all RGBA image textures & scrub absolute paths
    bpy.ops.file.pack_all()
    for img in bpy.data.images:
        img.filepath = ""

    # Purge any unused orphan datablocks
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves, bpy.data.fonts):
        for item in list(block):
            if item.users == 0:
                block.remove(item)

    bpy.context.preferences.filepaths.save_version = 0
    ASSET_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH))

    sha = hashlib.sha256(ASSET_PATH.read_bytes()).hexdigest()
    xs, ys, zs = [], [], []
    tot_v = tot_p = 0
    for ob in meshes:
        tot_v += len(ob.data.vertices)
        tot_p += len(ob.data.polygons)
        for v in ob.data.vertices:
            p = ob.matrix_world @ v.co
            xs.append(p.x); ys.append(p.y); zs.append(p.z)

    print(f"SAVED: {ASSET_PATH}")
    print(f"SHA256: {sha}")
    print(f"MESHES: {len(meshes)} | VERTS: {tot_v} | POLYS: {tot_p} | LIGHTS: {len(lights)} | MATS: {len(bpy.data.materials)} | PACKED_IMGS: {len(bpy.data.images)}")
    print(f"LOCAL BBOX: X=[{min(xs):.4f}, {max(xs):.4f}] Y=[{min(ys):.4f}, {max(ys):.4f}] Z=[{min(zs):.4f}, {max(zs):.4f}]")


if __name__ == "__main__":
    main()
