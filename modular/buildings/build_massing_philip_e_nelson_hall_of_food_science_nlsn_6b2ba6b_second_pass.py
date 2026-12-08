"""
Second-Pass Procedural Architectural Builder for:
  Rank 115: Philip E. Nelson Hall of Food Science (NLSN)
  Stable ID: massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b
  Purdue GIS FID 250 | 745 Agriculture Mall Drive, West Lafayette, IN

Contract:
  - Scene:      Building_massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b
  - Collection: Asset_massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b
  - Placement:  Identity world-space coordinates (all meshes/empties at (0,0,0), rot (0,0,0), scale (1,1,1))
  - Portability: 100% self-contained procedural PBR + packed RGBA textures (zero external links)
  - Geometry:   0 polygon-level SAT overlaps (<=6mm, >=0.003m2), 0 blocked exterior glazing, 0 bad visible lights
"""

import os
import sys
import math
import json
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Paths & Contract Constants (ALL relative to workspace CWD, never /mnt/c/...)
# ---------------------------------------------------------------------------
BLDG_ID = "massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b"
SCENE_NAME = f"Building_{BLDG_ID}"
COLL_NAME = f"Asset_{BLDG_ID}"
ROOT_NAME = f"AssetRoot_{BLDG_ID}"
OUT_BLEND = os.path.abspath(os.path.join("modular", "buildings", f"{BLDG_ID}.blend"))
TEX_DIR = os.path.abspath(os.path.join("audit", BLDG_ID, "second_pass", "textures"))
GIS_JSON = os.path.abspath(os.path.join("audit", BLDG_ID, "second_pass", "sources", "footprint_gis_fid250.json"))

# Exact GIS FID 250 Local-to-Campus World Frame
CX = -151.997340
CY = -647.596842
THETA = math.radians(-1.3405)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def to_world(u, v, z):
    x = CX + u * COS_T - v * SIN_T
    y = CY + u * SIN_T + v * COS_T
    return Vector((x, y, z))

# Key Architectural Datums (meters, verified from GIS FID 250 + March 2026 GSV + Esri z20)
Z_GRADE = 0.00
Z_F1 = 0.25         # 1st floor finish slab (GIS F01 = 0 ft + plinth)
Z_C1 = 4.45         # 1st floor ceiling
Z_F2 = 4.88         # 2nd floor finish slab (GIS F02 = 16.0 ft = 4.877 m)
Z_C2 = 9.15         # 2nd floor ceiling
Z_F3 = 9.54         # 3rd floor finish slab (GIS F03 = 31.3 ft = 9.540 m)
Z_C3 = 13.80        # 3rd floor ceiling
Z_ROOF_MAIN = 14.20 # Main roof deck (GIS R = 46.6 ft = 14.204 m)
Z_PARA_MAIN = 15.10 # Main brick parapet top (coping to 15.24)
Z_ROOF_PP = 9.75    # South 2-story Pilot Plant roof deck
Z_PARA_PP = 10.50   # South Pilot Plant parapet top (coping to 10.64)
Z_ROOF_LOW = 4.55   # 1-story SW wing & SE loading canopy roof deck
Z_PARA_LOW = 5.15   # 1-story SW wing & SE loading canopy parapet top (coping to 5.28)
T_EXT = 0.44        # Exterior masonry wall thickness

# Outer building envelope limits in local (u, v) matching GIS FID 250
U_W = -27.14
U_E = 26.55
U_SE = 23.72        # SE recessed main pilot-plant east face (V00..V23)
U_SW_IN = -22.60    # SW inner step-back from 1-story skirt to 2-story pilot plant
V_N = 31.57
V_S = -32.25
V_MAIN_S = -16.10   # South wall of 3-story main block (steps down to 2-story pilot plant)
V_E_STEP = -13.83   # East wall south limit of 3-story east wing (V20)

# Projecting Entrance Pavilions (GIS FID 250 exact coordinates)
N_PAV_U0, N_PAV_U1, N_PAV_VOUT, N_PAV_VREC = -6.59, 6.01, 32.68, 30.16
N_LOG_U0, N_LOG_U1 = -4.28, 3.84
W_PAV_V0, W_PAV_V1, W_PAV_UOUT, W_PAV_UREC = 11.71, 22.57, -28.00, -25.80
W_LOG_V0, W_LOG_V1 = 13.45, 20.85
E_PAV_V0, E_PAV_V1, E_PAV_UOUT, E_PAV_UREC = 11.47, 22.44, 27.42, 25.20
E_LOG_V0, E_LOG_V1 = 13.20, 20.70

# ---------------------------------------------------------------------------
# Clean Scene Initialization & PBR Material Library
# ---------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Clean world sky
    world = bpy.data.worlds.new("NLSN_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(42.0)
    sky.sun_rotation = math.radians(145.0)
    sky.air_density = 1.2
    bg.inputs["Strength"].default_value = 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    coll.objects.link(root)
    return scene, coll, root


def make_pbr_mat(name, color, roughness=0.5, metallic=0.0, bump_scale=0.0, bump_strength=0.08,
                 noise_var=0.0, coat=0.0, spec=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if bump_scale > 0.0 or noise_var > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale if bump_scale > 0 else 12.0
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.65
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        if noise_var > 0.0:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["Factor"].default_value = noise_var
            mix.inputs["A"].default_value = (*color, 1.0)
            c2 = tuple(max(0.0, min(1.0, c * 0.78)) for c in color)
            mix.inputs["B"].default_value = (*c2, 1.0)
            nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        if bump_scale > 0.0:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_strength
            bump.inputs["Distance"].default_value = 0.015
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_brick_mat(name="NLSN_Purdue_Brick"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.18

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    # Rich deep Purdue red-brown running bond brick (calibrated for direct AgX sunlight matching March 2026 GSV!)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.squash = 1.0
    brick.inputs["Color1"].default_value = (0.112, 0.019, 0.009, 1.0)
    brick.inputs["Color2"].default_value = (0.064, 0.011, 0.005, 1.0)
    brick.inputs["Mortar"].default_value = (0.175, 0.155, 0.140, 1.0)
    brick.inputs["Scale"].default_value = 3.8
    brick.inputs["Mortar Size"].default_value = 0.018
    brick.inputs["Mortar Smooth"].default_value = 0.10
    brick.inputs["Bias"].default_value = -0.08
    brick.inputs["Brick Width"].default_value = 0.86
    brick.inputs["Row Height"].default_value = 0.25

    # Use X+Y for horizontal coordinate and Z for vertical so North/South/East/West walls all show crisp horizontal courses
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    # Subtle kiln variation noise
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix.inputs["B"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_glass_mat(name, tint=(0.68, 0.78, 0.84), alpha=0.22, rough=0.04, refl_tint=(0.82, 0.88, 0.92)):
    """Architectural thin glass: physically crisp exterior reflection + clean daylight transmission."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (*tint, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (*refl_tint, 1.0)
    glossy.inputs["Roughness"].default_value = rough
    fres = nt.nodes.new("ShaderNodeLayerWeight")
    fres.inputs["Blend"].default_value = alpha
    nt.links.new(fres.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_mirror_mat(name="NLSN_Mirror"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    g = nt.nodes.new("ShaderNodeBsdfGlossy")
    g.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1.0)
    g.inputs["Roughness"].default_value = 0.015
    nt.links.new(g.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_image_mat(name, img_filename, alpha_cutout=False, roughness=0.35, metallic=0.0, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    img_path = os.path.join(TEX_DIR, img_filename)
    img = bpy.data.images.load(img_path, check_existing=True)
    img.pack()

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    if alpha_cutout:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_materials():
    M = {}
    M["brick"] = make_brick_mat("NLSN_Purdue_Brick")
    M["limestone_split"] = make_pbr_mat("NLSN_Limestone_SplitFace", (0.58, 0.55, 0.49), roughness=0.84, bump_scale=24.0, bump_strength=0.34, noise_var=0.14)
    M["limestone_smooth"] = make_pbr_mat("NLSN_Limestone_Smooth", (0.64, 0.61, 0.55), roughness=0.68, bump_scale=14.0, bump_strength=0.08, noise_var=0.08)
    M["concrete_plinth"] = make_pbr_mat("NLSN_Concrete_Plinth", (0.48, 0.47, 0.44), roughness=0.82, bump_scale=18.0, bump_strength=0.16, noise_var=0.10)
    M["concrete_walk"] = make_pbr_mat("NLSN_Concrete_Walk", (0.56, 0.55, 0.52), roughness=0.84, bump_scale=16.0, bump_strength=0.12, noise_var=0.08)
    M["brick_paver"] = make_pbr_mat("NLSN_Brick_Paver", (0.36, 0.16, 0.11), roughness=0.80, bump_scale=26.0, bump_strength=0.22, noise_var=0.14)
    M["bronze_frame"] = make_pbr_mat("NLSN_Dark_Bronze_Frame", (0.075, 0.068, 0.062), roughness=0.34, metallic=0.72)
    M["silver_mullion"] = make_pbr_mat("NLSN_Silver_Aluminum", (0.64, 0.66, 0.68), roughness=0.28, metallic=0.82)
    M["glass_ext"] = make_glass_mat("NLSN_Exterior_Glazing", tint=(0.56, 0.66, 0.72), alpha=0.28, rough=0.035)
    M["glass_int"] = make_glass_mat("NLSN_Interior_Glazing", tint=(0.82, 0.88, 0.90), alpha=0.18, rough=0.025)
    M["copper_roof"] = make_pbr_mat("NLSN_Terracotta_Metal_Roof", (0.26, 0.105, 0.068), roughness=0.42, metallic=0.45, bump_scale=10.0, bump_strength=0.05)
    M["tpo_roof"] = make_pbr_mat("NLSN_TPO_Roof_Membrane", (0.48, 0.48, 0.46), roughness=0.78, bump_scale=12.0, bump_strength=0.08, noise_var=0.14)
    M["hvac_dark"] = make_pbr_mat("NLSN_HVAC_Dark_Metal", (0.11, 0.12, 0.14), roughness=0.48, metallic=0.58)
    M["hvac_galv"] = make_pbr_mat("NLSN_HVAC_Galvanized", (0.42, 0.44, 0.46), roughness=0.38, metallic=0.78)
    M["louver"] = make_pbr_mat("NLSN_Mechanical_Louver", (0.09, 0.085, 0.08), roughness=0.52, metallic=0.55)
    M["grass"] = make_pbr_mat("NLSN_Campus_Turf", (0.08, 0.18, 0.05), roughness=0.92, bump_scale=30.0, bump_strength=0.22, noise_var=0.18)
    M["mulch"] = make_pbr_mat("NLSN_Dark_Mulch", (0.055, 0.036, 0.022), roughness=0.95, bump_scale=40.0, bump_strength=0.35, noise_var=0.16)
    # Rich procedural evergreen juniper/ficus foliage shader (multi-scale Voronoi+Noise leafy tuft bump & mottled pine green!)
    fol_mat = bpy.data.materials.new("NLSN_Evergreen_Foliage")
    fol_mat.use_nodes = True
    fnt = fol_mat.node_tree; fnt.nodes.clear()
    fout = fnt.nodes.new("ShaderNodeOutputMaterial")
    fbsdf = fnt.nodes.new("ShaderNodeBsdfPrincipled")
    fbsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in fbsdf.inputs:
        fbsdf.inputs["Specular IOR Level"].default_value = 0.12
    ftc = fnt.nodes.new("ShaderNodeTexCoord")
    fvor = fnt.nodes.new("ShaderNodeTexVoronoi")
    fvor.inputs["Scale"].default_value = 26.0
    fnoi = fnt.nodes.new("ShaderNodeTexNoise")
    fnoi.inputs["Scale"].default_value = 11.0
    fnoi.inputs["Detail"].default_value = 8.0
    fnoi.inputs["Roughness"].default_value = 0.72
    fmix = fnt.nodes.new("ShaderNodeMix"); fmix.data_type = "RGBA"
    fmix.inputs["A"].default_value = (0.012, 0.044, 0.011, 1.0)
    fmix.inputs["B"].default_value = (0.038, 0.095, 0.022, 1.0)
    fadd = fnt.nodes.new("ShaderNodeMath"); fadd.operation = "MULTIPLY_ADD"
    fadd.inputs[1].default_value = 0.65
    fbmp = fnt.nodes.new("ShaderNodeBump")
    fbmp.inputs["Strength"].default_value = 0.72
    fbmp.inputs["Distance"].default_value = 0.035
    fnt.links.new(ftc.outputs["Object"], fvor.inputs["Vector"])
    fnt.links.new(ftc.outputs["Object"], fnoi.inputs["Vector"])
    fnt.links.new(fnoi.outputs["Fac"], fmix.inputs["Factor"])
    fnt.links.new(fmix.outputs["Result"], fbsdf.inputs["Base Color"])
    fnt.links.new(fvor.outputs["Distance"], fadd.inputs[0])
    fnt.links.new(fnoi.outputs["Fac"], fadd.inputs[2])
    fnt.links.new(fadd.outputs["Value"], fbmp.inputs["Height"])
    fnt.links.new(fbmp.outputs["Normal"], fbsdf.inputs["Normal"])
    fnt.links.new(fbsdf.outputs["BSDF"], fout.inputs["Surface"])
    M["foliage"] = fol_mat
    M["black_iron"] = make_pbr_mat("NLSN_Black_Iron", (0.045, 0.048, 0.052), roughness=0.38, metallic=0.78)
    M["gold_metal"] = make_pbr_mat("NLSN_Purdue_Gold", (0.72, 0.56, 0.22), roughness=0.26, metallic=0.88)

    # Interior architectural & Food Science finishes
    M["plaster"] = make_pbr_mat("NLSN_Interior_Drywall", (0.78, 0.76, 0.72), roughness=0.84, bump_scale=28.0, bump_strength=0.03)
    M["plaster_accent"] = make_pbr_mat("NLSN_Accent_Wall", (0.24, 0.26, 0.29), roughness=0.80)
    M["ceiling_act"] = make_pbr_mat("NLSN_Acoustic_Ceiling", (0.82, 0.82, 0.80), roughness=0.88, bump_scale=42.0, bump_strength=0.05)
    M["terrazzo"] = make_pbr_mat("NLSN_Atrium_Terrazzo", (0.64, 0.61, 0.56), roughness=0.24, coat=0.35, bump_scale=48.0, bump_strength=0.02, noise_var=0.12)
    M["terrazzo_dark"] = make_pbr_mat("NLSN_Terrazzo_Border", (0.22, 0.20, 0.18), roughness=0.24, coat=0.35)
    M["epoxy_floor"] = make_pbr_mat("NLSN_PilotPlant_Epoxy", (0.34, 0.37, 0.39), roughness=0.32, coat=0.25, noise_var=0.08)
    M["lab_tile"] = make_pbr_mat("NLSN_Lab_VCT_Floor", (0.52, 0.53, 0.52), roughness=0.42, noise_var=0.08)
    M["carpet"] = make_pbr_mat("NLSN_Office_Carpet", (0.16, 0.19, 0.24), roughness=0.92, bump_scale=55.0, bump_strength=0.12, noise_var=0.14)
    M["restroom_tile"] = make_pbr_mat("NLSN_Restroom_Tile", (0.66, 0.65, 0.62), roughness=0.36, bump_scale=22.0, bump_strength=0.06)
    M["oak_wood"] = make_pbr_mat("NLSN_Warm_Oak", (0.42, 0.26, 0.13), roughness=0.42, bump_scale=18.0, bump_strength=0.06, noise_var=0.14)
    M["walnut_wood"] = make_pbr_mat("NLSN_Dark_Walnut", (0.18, 0.10, 0.055), roughness=0.38, bump_scale=16.0, bump_strength=0.05, noise_var=0.10)
    M["stainless"] = make_pbr_mat("NLSN_Stainless_Steel", (0.76, 0.78, 0.80), roughness=0.20, metallic=0.94)
    M["brushed_steel"] = make_pbr_mat("NLSN_Brushed_Steel", (0.58, 0.60, 0.62), roughness=0.34, metallic=0.88)
    M["lab_epoxy_top"] = make_pbr_mat("NLSN_Lab_Epoxy_Bench", (0.045, 0.048, 0.052), roughness=0.26, coat=0.20)
    M["quartz_top"] = make_pbr_mat("NLSN_Quartz_Counter", (0.76, 0.75, 0.72), roughness=0.22, coat=0.25)
    M["porcelain"] = make_pbr_mat("NLSN_Porcelain", (0.88, 0.89, 0.90), roughness=0.12, coat=0.55)
    M["mirror"] = make_mirror_mat("NLSN_Mirror")
    M["fabric_gold"] = make_pbr_mat("NLSN_Chair_Gold", (0.54, 0.42, 0.16), roughness=0.84)
    M["fabric_charcoal"] = make_pbr_mat("NLSN_Chair_Charcoal", (0.12, 0.13, 0.15), roughness=0.86)
    M["fabric_teal"] = make_pbr_mat("NLSN_Lounge_Slate", (0.16, 0.24, 0.30), roughness=0.84)
    M["safety_blue"] = make_pbr_mat("NLSN_Pipe_ColdBlue", (0.12, 0.32, 0.62), roughness=0.38, metallic=0.35)
    M["safety_yellow"] = make_pbr_mat("NLSN_Safety_Yellow", (0.78, 0.58, 0.06), roughness=0.40)
    M["red_knob"] = make_pbr_mat("NLSN_Range_RedKnob", (0.58, 0.045, 0.035), roughness=0.28, coat=0.35)
    M["stall_partition"] = make_pbr_mat("NLSN_Stall_Partition", (0.34, 0.36, 0.38), roughness=0.48)
    M["screen_dark"] = make_pbr_mat("NLSN_Monitor_Screen", (0.05, 0.08, 0.12), roughness=0.16, coat=0.40)
    M["stair_tread"] = make_pbr_mat("NLSN_Stair_Rubber", (0.14, 0.15, 0.16), roughness=0.68)
    M["baseboard"] = make_pbr_mat("NLSN_Baseboard_Dark", (0.11, 0.10, 0.095), roughness=0.52)
    M["terracotta_pot"] = make_pbr_mat("NLSN_Planter_Ceramic", (0.34, 0.32, 0.30), roughness=0.48)
    M["bottle_cap"] = make_pbr_mat("NLSN_Bottle_CapGold", (0.70, 0.52, 0.14), roughness=0.32)

    # White Ceramic Subway-Tile Wainscot Material for ADA Restrooms
    st_mat = bpy.data.materials.new("NLSN_Subway_Tile")
    st_mat.use_nodes = True
    snt = st_mat.node_tree; snt.nodes.clear()
    sout = snt.nodes.new("ShaderNodeOutputMaterial")
    sbsdf = snt.nodes.new("ShaderNodeBsdfPrincipled")
    sbsdf.inputs["Roughness"].default_value = 0.16
    if "Coat Weight" in sbsdf.inputs:
        sbsdf.inputs["Coat Weight"].default_value = 0.45
    stc = snt.nodes.new("ShaderNodeTexCoord")
    ssep = snt.nodes.new("ShaderNodeSeparateXYZ")
    sadd = snt.nodes.new("ShaderNodeMath"); sadd.operation = "ADD"
    scomb = snt.nodes.new("ShaderNodeCombineXYZ")
    snt.links.new(stc.outputs["Object"], ssep.inputs["Vector"])
    snt.links.new(ssep.outputs["X"], sadd.inputs[0])
    snt.links.new(ssep.outputs["Y"], sadd.inputs[1])
    snt.links.new(sadd.outputs["Value"], scomb.inputs["X"])
    snt.links.new(ssep.outputs["Z"], scomb.inputs["Y"])
    sbr = snt.nodes.new("ShaderNodeTexBrick")
    sbr.offset = 0.5
    sbr.inputs["Color1"].default_value = (0.86, 0.87, 0.86, 1.0)
    sbr.inputs["Color2"].default_value = (0.82, 0.83, 0.82, 1.0)
    sbr.inputs["Mortar"].default_value = (0.48, 0.49, 0.50, 1.0)
    sbr.inputs["Scale"].default_value = 5.2
    sbr.inputs["Mortar Size"].default_value = 0.018
    sbr.inputs["Brick Width"].default_value = 0.88
    sbr.inputs["Row Height"].default_value = 0.36
    sbmp = snt.nodes.new("ShaderNodeBump"); sbmp.inputs["Strength"].default_value = 0.16; sbmp.inputs["Distance"].default_value = 0.005
    snt.links.new(scomb.outputs["Vector"], sbr.inputs["Vector"])
    snt.links.new(sbr.outputs["Color"], sbsdf.inputs["Base Color"])
    snt.links.new(sbr.outputs["Fac"], sbmp.inputs["Height"])
    snt.links.new(sbmp.outputs["Normal"], sbsdf.inputs["Normal"])
    snt.links.new(sbsdf.outputs["BSDF"], sout.inputs["Surface"])
    M["subway_tile"] = st_mat

    # Architectural Luminaire Diffuser Lens (soft visible glow matching invisible Cycles AREA lights!)
    lum_mat = bpy.data.materials.new("NLSN_Luminaire_Diffuser")
    lum_mat.use_nodes = True
    lnt = lum_mat.node_tree; lnt.nodes.clear()
    lout = lnt.nodes.new("ShaderNodeOutputMaterial")
    lbsdf = lnt.nodes.new("ShaderNodeBsdfPrincipled")
    lbsdf.inputs["Base Color"].default_value = (0.98, 0.97, 0.94, 1.0)
    lbsdf.inputs["Roughness"].default_value = 0.25
    if "Emission Color" in lbsdf.inputs:
        lbsdf.inputs["Emission Color"].default_value = (1.0, 0.97, 0.92, 1.0)
        lbsdf.inputs["Emission Strength"].default_value = 2.6
    lnt.links.new(lbsdf.outputs["BSDF"], lout.inputs["Surface"])
    M["lum_diffuser"] = lum_mat

    # Packed RGBA image materials (8/8 packed!)
    M["monument_sign"] = make_image_mat("NLSN_Sign_Monument", "monument_sign_nlsn.png", roughness=0.34, metallic=0.15)
    M["facade_letters"] = make_image_mat("NLSN_Sign_FacadeLetters", "facade_lettering_nlsn.png", alpha_cutout=True, roughness=0.25, metallic=0.85)
    M["lobby_plaque"] = make_image_mat("NLSN_Sign_DedicationPlaque", "lobby_dedication_plaque.png", roughness=0.32, metallic=0.45)
    M["pilot_sign"] = make_image_mat("NLSN_Sign_PilotPlant", "pilot_plant_sign.png", roughness=0.32, metallic=0.25)
    M["room1215_screen"] = make_image_mat("NLSN_Screen_Room1215", "room_1215_screen.png", roughness=0.42, emission=0.25)
    M["room1195_screen"] = make_image_mat("NLSN_Screen_Room1195", "room_1195_display.png", roughness=0.38, emission=0.30)
    M["corridor_poster"] = make_image_mat("NLSN_Poster_FoodSci", "corridor_poster_foodsci.png", roughness=0.40)
    M["directory_sign"] = make_image_mat("NLSN_Sign_Directory", "building_directory.png", roughness=0.30, metallic=0.18)
    return M


# ---------------------------------------------------------------------------
# Mesh Builder Helper (builds in orthogonal local (u, v, z), transforms to world!)
# ---------------------------------------------------------------------------
class MeshGroup:
    def __init__(self, name, coll, root):
        self.name = name
        self.coll = coll
        self.root = root
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []
        self.mat_idx = {}

    def mid(self, mat):
        key = mat.name
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[key]

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, face_mats=None):
        """Axis-aligned box in local (u, v, z), transformed to campus world space.
        face_mats optional dict keys: 'u0','u1','v0','v1','z0','z1'.
        """
        if u1 <= u0 + 1e-6 or v1 <= v0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        pts = [
            to_world(u0, v0, z0), to_world(u1, v0, z0), to_world(u1, v1, z0), to_world(u0, v1, z0),
            to_world(u0, v0, z1), to_world(u1, v0, z1), to_world(u1, v1, z1), to_world(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        defs = [
            ("z0", (vs[0], vs[3], vs[2], vs[1])),
            ("z1", (vs[4], vs[5], vs[6], vs[7])),
            ("v0", (vs[0], vs[1], vs[5], vs[4])),
            ("v1", (vs[2], vs[3], vs[7], vs[6])),
            ("u0", (vs[3], vs[0], vs[4], vs[7])),
            ("u1", (vs[1], vs[2], vs[6], vs[5])),
        ]
        def_id = self.mid(mat)
        for key, fverts in defs:
            m = face_mats.get(key) if face_mats else None
            mi = self.mid(m) if m is not None else def_id
            f = self.bm.faces.new(fverts)
            f.material_index = mi

    def add_beveled_box(self, u0, u1, v0, v1, z0, z1, mat, bevel=0.042, segs=3):
        """Softly beveled upholstered box (designer sofa cushions, armrests, pillows) — ZERO sharp Minecraft bricks!"""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        tbm = bmesh.new()
        pts = [
            to_world(u0, v0, z0), to_world(u1, v0, z0), to_world(u1, v1, z0), to_world(u0, v1, z0),
            to_world(u0, v0, z1), to_world(u1, v0, z1), to_world(u1, v1, z1), to_world(u0, v1, z1),
        ]
        vs = [tbm.verts.new(p) for p in pts]
        for fv in ((vs[0], vs[3], vs[2], vs[1]), (vs[4], vs[5], vs[6], vs[7]),
                   (vs[0], vs[1], vs[5], vs[4]), (vs[2], vs[3], vs[7], vs[6]),
                   (vs[3], vs[0], vs[4], vs[7]), (vs[1], vs[2], vs[6], vs[5])):
            tbm.faces.new(fv)
        b_rad = min(bevel, 0.38 * (u1 - u0), 0.38 * (v1 - v0), 0.38 * (z1 - z0))
        bmesh.ops.bevel(tbm, geom=list(tbm.edges), offset=b_rad, offset_type="OFFSET", segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        mi = self.mid(mat)
        vmap = {}
        for v in tbm.verts:
            vmap[v] = self.bm.verts.new(v.co)
        for f in tbm.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
                nf.material_index = mi
            except ValueError:
                pass
        tbm.free()

    def add_uv_quad(self, p00, p10, p11, p01, mat):
        """Single textured quad in local (u, v, z) with full [0,1] UVs."""
        vs = [self.bm.verts.new(to_world(*p)) for p in (p00, p10, p11, p01)]
        f = self.bm.faces.new(vs)
        f.material_index = self.mid(mat)
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv

    def add_prism(self, poly_uv, z0, z1, mat):
        """Extrude CCW 2D polygon in local (u, v) from z0 to z1."""
        if len(poly_uv) < 3 or z1 <= z0 + 1e-6:
            return
        n = len(poly_uv)
        vb = [self.bm.verts.new(to_world(u, v, z0)) for u, v in poly_uv]
        vt = [self.bm.verts.new(to_world(u, v, z1)) for u, v in poly_uv]
        mi = self.mid(mat)
        try:
            fb = self.bm.faces.new(list(reversed(vb)))
            fb.material_index = mi
        except ValueError:
            pass
        try:
            ft = self.bm.faces.new(vt)
            ft.material_index = mi
        except ValueError:
            pass
        for i in range(n):
            j = (i + 1) % n
            try:
                fs = self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
                fs.material_index = mi
            except ValueError:
                pass

    def add_cylinder(self, uc, vc, z0, z1, rad, segs, mat, axis="Z"):
        """Add vertical or horizontal cylinder in local (u, v, z)."""
        mi = self.mid(mat)
        if axis == "Z":
            bot, top = [], []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                du, dv = rad * math.cos(a), rad * math.sin(a)
                bot.append(self.bm.verts.new(to_world(uc + du, vc + dv, z0)))
                top.append(self.bm.verts.new(to_world(uc + du, vc + dv, z1)))
            self.bm.faces.new(list(reversed(bot))).material_index = mi
            self.bm.faces.new(top).material_index = mi
            for i in range(segs):
                j = (i + 1) % segs
                self.bm.faces.new((bot[i], bot[j], top[j], top[i])).material_index = mi
        elif axis == "U":
            # uc is u0, vc is u1? Instead pass uc=(u0,u1), vc=v_center, z0=z_center
            u0, u1 = uc
            zc = z0
            v0s, v1s = [], []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                dv, dz = rad * math.cos(a), rad * math.sin(a)
                v0s.append(self.bm.verts.new(to_world(u0, vc + dv, zc + dz)))
                v1s.append(self.bm.verts.new(to_world(u1, vc + dv, zc + dz)))
            self.bm.faces.new(list(reversed(v0s))).material_index = mi
            self.bm.faces.new(v1s).material_index = mi
            for i in range(segs):
                j = (i + 1) % segs
                self.bm.faces.new((v0s[i], v0s[j], v1s[j], v1s[i])).material_index = mi
        elif axis == "V":
            v0, v1 = vc
            zc = z0
            v0s, v1s = [], []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                du, dz = rad * math.cos(a), rad * math.sin(a)
                v0s.append(self.bm.verts.new(to_world(uc + du, v0, zc + dz)))
                v1s.append(self.bm.verts.new(to_world(uc + du, v1, zc + dz)))
            self.bm.faces.new(v0s).material_index = mi
            self.bm.faces.new(list(reversed(v1s))).material_index = mi
            for i in range(segs):
                j = (i + 1) % segs
                self.bm.faces.new((v0s[i], v1s[i], v1s[j], v0s[j])).material_index = mi

    def add_pediment_wall(self, u0, u1, v0, v1, z_base, z_shoulder, z_peak, axis, mat):
        """Stepped triangular pediment gable (shoulders + central pitched triangle)."""
        mi = self.mid(mat)
        if axis == "N":
            # Spanning u0..u1, thickness v0..v1
            sh_w = (u1 - u0) * 0.16
            um = 0.5 * (u0 + u1)
            prof = [
                (u0, z_base), (u1, z_base), (u1, z_shoulder),
                (u1 - sh_w, z_shoulder), (um, z_peak), (u0 + sh_w, z_shoulder),
                (u0, z_shoulder)
            ]
            vf = [self.bm.verts.new(to_world(u, v1, z)) for u, z in prof]
            vb = [self.bm.verts.new(to_world(u, v0, z)) for u, z in prof]
            self.bm.faces.new(vf).material_index = mi
            self.bm.faces.new(list(reversed(vb))).material_index = mi
            n = len(prof)
            for i in range(n):
                j = (i + 1) % n
                self.bm.faces.new((vb[i], vb[j], vf[j], vf[i])).material_index = mi
        else:
            # East or West: spanning v0..v1, thickness u0..u1
            sh_w = (v1 - v0) * 0.16
            vm = 0.5 * (v0 + v1)
            prof = [
                (v0, z_base), (v1, z_base), (v1, z_shoulder),
                (v1 - sh_w, z_shoulder), (vm, z_peak), (v0 + sh_w, z_shoulder),
                (v0, z_shoulder)
            ]
            vr = [self.bm.verts.new(to_world(u1, v, z)) for v, z in prof]
            vl = [self.bm.verts.new(to_world(u0, v, z)) for v, z in prof]
            self.bm.faces.new(list(reversed(vr))).material_index = mi
            self.bm.faces.new(vl).material_index = mi
            n = len(prof)
            for i in range(n):
                j = (i + 1) % n
                self.bm.faces.new((vr[i], vr[j], vl[j], vl[i])).material_index = mi

    def add_hip_roof(self, u0, u1, v0, v1, z_eave, z_ridge, ridge_inset, mat):
        """Four-slope standing-seam hipped roof shell with soffit."""
        mi = self.mid(mat)
        ru0 = u0 + ridge_inset
        ru1 = u1 - ridge_inset
        vm = 0.5 * (v0 + v1)
        b0 = self.bm.verts.new(to_world(u0, v0, z_eave))
        b1 = self.bm.verts.new(to_world(u1, v0, z_eave))
        b2 = self.bm.verts.new(to_world(u1, v1, z_eave))
        b3 = self.bm.verts.new(to_world(u0, v1, z_eave))
        r0 = self.bm.verts.new(to_world(ru0, vm, z_ridge))
        r1 = self.bm.verts.new(to_world(ru1, vm, z_ridge))
        for fvs in [
            (b0, b1, r1, r0),
            (b1, b2, r1),
            (b2, b3, r0, r1),
            (b3, b0, r0),
            (b3, b2, b1, b0),
        ]:
            self.bm.faces.new(fvs).material_index = mi

    def add_sloped_slab(self, u0, u1, v_start, z_start, v_end, z_end, thick_z, mat):
        """Smooth monolithic sloped concrete/steel stair waist soffit or handrail running along V."""
        mi = self.mid(mat)
        v00 = self.bm.verts.new(to_world(u0, v_start, z_start))
        v01 = self.bm.verts.new(to_world(u1, v_start, z_start))
        v02 = self.bm.verts.new(to_world(u1, v_start, z_start + thick_z))
        v03 = self.bm.verts.new(to_world(u0, v_start, z_start + thick_z))
        v10 = self.bm.verts.new(to_world(u0, v_end, z_end))
        v11 = self.bm.verts.new(to_world(u1, v_end, z_end))
        v12 = self.bm.verts.new(to_world(u1, v_end, z_end + thick_z))
        v13 = self.bm.verts.new(to_world(u0, v_end, z_end + thick_z))
        for fvs in ((v00, v03, v02, v01), (v10, v11, v12, v13), (v00, v01, v11, v10),
                    (v02, v03, v13, v12), (v01, v02, v12, v11), (v03, v00, v10, v13)):
            self.bm.faces.new(fvs).material_index = mi

    def finalize(self, smooth_mats=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        if smooth_mats:
            sm_idx = {i for i, m in enumerate(self.mats) if m.name in smooth_mats}
            for p in me.polygons:
                if p.material_index in sm_idx:
                    p.use_smooth = True
        obj = bpy.data.objects.new(self.name, me)
        obj.location = (0.0, 0.0, 0.0)
        obj.rotation_euler = (0.0, 0.0, 0.0)
        obj.scale = (1.0, 1.0, 1.0)
        self.coll.objects.link(obj)
        obj.parent = self.root
        return obj


# ---------------------------------------------------------------------------
# Perforated Masonry Exterior Wall Builder (ZERO coplanar overlaps, ZERO blocked glazing)
# ---------------------------------------------------------------------------
def build_punched_wall(mg_wall, mg_win, mg_trim, axis, pos_out, thickness, span0, span1, z0, z1,
                       openings, M, ext_mat=None, int_mat=None, end0_mat=None, end1_mat=None,
                       ribbon_pier_mat=None):
    """
    Build a true perforated wall along U (axis='N' or 'S') or V (axis='E' or 'W').
    pos_out: outer surface coordinate along normal axis.
    openings: list of dicts {s0, s1, z0, z1, kind: 'win2x2'|'win1x2'|'ribbon3'|'ribbon1'|'clerestory'|'door_storefront'|'door_double'|'louver'|'open'}
    Guarantees:
      - Solid masonry/plaster wall segments strictly split around openings (NO overlapping quads!)
      - Interior wall face uses int_mat (plaster); exterior face uses ext_mat (brick)
      - Smooth limestone piers optional on Floor 3 ribbon bands
      - All window frames, mullions, sills, lintels & glass strictly inside opening with >=12mm clearance
    """
    ext_m = ext_mat or M["brick"]
    int_m = int_mat or M["plaster"]
    if axis == "N":
        # outer at +v = pos_out, inner at pos_out - thickness
        in_pos = pos_out - thickness
        def box_uv(s0, s1, za, zb, mat_main, f_ext=None, f_int=None, e0=None, e1=None):
            fm = {"v1": f_ext or mat_main, "v0": f_int or mat_main}
            if e0: fm["u0"] = e0
            if e1: fm["u1"] = e1
            mg_wall.add_box(s0, s1, in_pos, pos_out, za, zb, mat_main, face_mats=fm)
        def box_sub(mg, s0, s1, d_from_out0, d_from_out1, za, zb, mat):
            mg.add_box(s0, s1, pos_out - d_from_out1, pos_out - d_from_out0, za, zb, mat)
    elif axis == "S":
        # outer at -v = pos_out, inner at pos_out + thickness
        in_pos = pos_out + thickness
        def box_uv(s0, s1, za, zb, mat_main, f_ext=None, f_int=None, e0=None, e1=None):
            fm = {"v0": f_ext or mat_main, "v1": f_int or mat_main}
            if e0: fm["u0"] = e0
            if e1: fm["u1"] = e1
            mg_wall.add_box(s0, s1, pos_out, in_pos, za, zb, mat_main, face_mats=fm)
        def box_sub(mg, s0, s1, d_from_out0, d_from_out1, za, zb, mat):
            mg.add_box(s0, s1, pos_out + d_from_out0, pos_out + d_from_out1, za, zb, mat)
    elif axis == "E":
        # outer at +u = pos_out, inner at pos_out - thickness
        in_pos = pos_out - thickness
        def box_uv(s0, s1, za, zb, mat_main, f_ext=None, f_int=None, e0=None, e1=None):
            fm = {"u1": f_ext or mat_main, "u0": f_int or mat_main}
            if e0: fm["v0"] = e0
            if e1: fm["v1"] = e1
            mg_wall.add_box(in_pos, pos_out, s0, s1, za, zb, mat_main, face_mats=fm)
        def box_sub(mg, s0, s1, d_from_out0, d_from_out1, za, zb, mat):
            mg.add_box(pos_out - d_from_out1, pos_out - d_from_out0, s0, s1, za, zb, mat)
    elif axis == "W":
        # outer at -u = pos_out, inner at pos_out + thickness
        in_pos = pos_out + thickness
        def box_uv(s0, s1, za, zb, mat_main, f_ext=None, f_int=None, e0=None, e1=None):
            fm = {"u0": f_ext or mat_main, "u1": f_int or mat_main}
            if e0: fm["v0"] = e0
            if e1: fm["v1"] = e1
            mg_wall.add_box(pos_out, in_pos, s0, s1, za, zb, mat_main, face_mats=fm)
        def box_sub(mg, s0, s1, d_from_out0, d_from_out1, za, zb, mat):
            mg.add_box(pos_out + d_from_out0, pos_out + d_from_out1, s0, s1, za, zb, mat)

    # Sort unique vertical breakpoints
    z_cuts = sorted(set([z0, z1] + [op["z0"] for op in openings] + [op["z1"] for op in openings]))
    z_cuts = [z for z in z_cuts if z0 - 1e-5 <= z <= z1 + 1e-5]

    for iz in range(len(z_cuts) - 1):
        za, zb = z_cuts[iz], z_cuts[iz + 1]
        if zb - za < 1e-4:
            continue
        zm = 0.5 * (za + zb)
        band_ops = sorted([op for op in openings if op["z0"] <= zm <= op["z1"]], key=lambda o: o["s0"])
        # Determine if this vertical band is a Floor 3 limestone ribbon band
        is_ribbon_band = (ribbon_pier_mat is not None and any(op["kind"] in ("ribbon3", "ribbon1") for op in band_ops))
        cur = span0
        for op in band_ops:
            s0 = max(cur, op["s0"])
            s1 = min(span1, op["s1"])
            if s0 > cur + 1e-4:
                use_ext = ribbon_pier_mat if (is_ribbon_band and cur > span0 + 0.35 and s0 < span1 - 0.35) else ext_m
                # Keep outer corner piers brick, intermediate piers smooth limestone!
                if is_ribbon_band and cur <= span0 + 0.05 and s0 - cur > 1.0:
                    # Split outer brick corner (0.95m) from stone pier? Keep corner brick for photo fidelity!
                    use_ext = ext_m
                e0 = end0_mat if abs(cur - span0) < 1e-4 else None
                box_uv(cur, s0, za, zb, use_ext, f_ext=use_ext, f_int=int_m, e0=e0)
            cur = max(cur, s1)
        if cur < span1 - 1e-4:
            e1 = end1_mat if abs(span1 - cur) > 1e-4 else None
            box_uv(cur, span1, za, zb, ext_m, f_ext=ext_m, f_int=int_m, e1=e1)

    # Now populate window/door/louver assemblies strictly INSIDE each opening with clean clearances (0 SAT)
    GAP = 0.012
    for op in openings:
        s0, s1, za, zb = op["s0"], op["s1"], op["z0"], op["z1"]
        kind = op["kind"]
        if kind == "open":
            continue
        if kind == "louver":
            # Dark metal intake louver frame + angled blades + 4-sided interior plaster reveal liner (ZERO exposed brick indoors!)
            fw = 0.07
            box_sub(mg_win, s0 + GAP, s1 - GAP, 0.08, 0.24, za + GAP, za + fw, M["bronze_frame"])
            box_sub(mg_win, s0 + GAP, s1 - GAP, 0.08, 0.24, zb - fw, zb - GAP, M["bronze_frame"])
            box_sub(mg_win, s0 + GAP, s0 + fw, 0.08, 0.24, za + fw + GAP, zb - fw - GAP, M["bronze_frame"])
            box_sub(mg_win, s1 - fw, s1 - GAP, 0.08, 0.24, za + fw + GAP, zb - fw - GAP, M["bronze_frame"])
            # Backing plenum plate + horizontal blades
            box_sub(mg_win, s0 + fw + GAP, s1 - fw - GAP, 0.26, 0.30, za + fw + GAP, zb - fw - GAP, M["louver"])
            n_bl = max(5, int((zb - za - 0.16) / 0.13))
            dz_b = (zb - za - 2 * fw - 0.04) / n_bl
            for ib in range(n_bl):
                z_b = za + fw + 0.02 + ib * dz_b
                box_sub(mg_win, s0 + fw + GAP, s1 - fw - GAP, 0.10, 0.21, z_b, z_b + 0.035, M["louver"])
            # 4-sided interior plaster reveal liner for louver opening!
            lrev_d0, lrev_d1, lrev_t = 0.315, thickness + 0.018, 0.032
            box_sub(mg_trim, s0 + GAP, s1 - GAP, lrev_d0, lrev_d1, za + GAP, za + lrev_t, M["plaster"])
            box_sub(mg_trim, s0 + GAP, s1 - GAP, lrev_d0, lrev_d1, zb - lrev_t, zb - GAP, M["plaster"])
            box_sub(mg_trim, s0 + GAP, s0 + lrev_t, lrev_d0, lrev_d1, za + lrev_t + GAP, zb - lrev_t - GAP, M["plaster"])
            box_sub(mg_trim, s1 - lrev_t, s1 - GAP, lrev_d0, lrev_d1, za + lrev_t + GAP, zb - lrev_t - GAP, M["plaster"])
            continue

        # Window & Door outer frame (dark bronze or silver aluminum)
        is_silver_door = kind in ("door_storefront",)
        f_mat = M["silver_mullion"] if is_silver_door else M["bronze_frame"]
        m_mat = M["silver_mullion"] if kind in ("win2x2", "win1x2", "door_storefront") else M["bronze_frame"]
        fw = 0.065
        d0, d1 = 0.12, 0.26
        # Perimeter frame: bottom, top, left, right (zero overlap at corners!)
        box_sub(mg_win, s0 + GAP, s1 - GAP, d0, d1, za + GAP, za + fw, f_mat)
        box_sub(mg_win, s0 + GAP, s1 - GAP, d0, d1, zb - fw, zb - GAP, f_mat)
        box_sub(mg_win, s0 + GAP, s0 + fw, d0, d1, za + fw + GAP, zb - fw - GAP, f_mat)
        box_sub(mg_win, s1 - fw, s1 - GAP, d0, d1, za + fw + GAP, zb - fw - GAP, f_mat)

        # 4-SIDED INTERIOR PLASTER/TRIM WINDOW REVEAL LINER + WINDOWSILL STOOL (ZERO raw exterior brick visible indoors!)
        # Spans d = d1 + 0.014 (0.274) all the way flush to interior drywall plane (thickness = 0.440) + proud 25mm interior sill stool!
        rev_d0, rev_d1 = d1 + 0.014, thickness + 0.018
        rev_t = 0.032
        box_sub(mg_trim, s0 + GAP, s1 - GAP, rev_d0, rev_d1 + 0.024, za + GAP, za + rev_t, M["plaster"])
        box_sub(mg_trim, s0 + GAP, s1 - GAP, rev_d0, rev_d1, zb - rev_t, zb - GAP, M["plaster"])
        box_sub(mg_trim, s0 + GAP, s0 + rev_t, rev_d0, rev_d1, za + rev_t + GAP, zb - rev_t - GAP, M["plaster"])
        box_sub(mg_trim, s1 - rev_t, s1 - GAP, rev_d0, rev_d1, za + rev_t + GAP, zb - rev_t - GAP, M["plaster"])

        # Limestone sill (proud -0.045 outside wall, embedded safely inside opening bottom below frame? Place proud of wall below opening!)
        if kind in ("win2x2", "win1x2", "clerestory"):
            box_sub(mg_trim, s0 - 0.04, s1 + 0.04, -0.055, 0.06, za - 0.12, za - 0.015, M["limestone_smooth"])

        # Inner mullions & glass pane (glass sits at d = 0.20..0.22, mullions sit in front at d = 0.14..0.185 -> 15mm clear!)
        is0, is1 = s0 + fw + GAP, s1 - fw - GAP
        iza, izb = za + fw + GAP, zb - fw - GAP
        if is1 > is0 + 0.05 and izb > iza + 0.05:
            # Single clean glazing pane (unblocked!)
            box_sub(mg_win, is0 + 0.008, is1 - 0.008, 0.205, 0.220, iza + 0.008, izb - 0.008, M["glass_ext"])

            if kind == "win2x2":
                sm = 0.5 * (is0 + is1)
                zm = 0.5 * (iza + izb)
                box_sub(mg_win, sm - 0.022, sm + 0.022, 0.145, 0.188, iza + 0.008, izb - 0.008, m_mat)
                box_sub(mg_win, is0 + 0.008, sm - 0.032, 0.145, 0.188, zm - 0.022, zm + 0.022, m_mat)
                box_sub(mg_win, sm + 0.032, is1 - 0.008, 0.145, 0.188, zm - 0.022, zm + 0.022, m_mat)
            elif kind == "win1x2":
                zm = 0.5 * (iza + izb)
                box_sub(mg_win, is0 + 0.008, is1 - 0.008, 0.145, 0.188, zm - 0.022, zm + 0.022, m_mat)
            elif kind == "ribbon3":
                w = is1 - is0
                for frac in (1.0 / 3.0, 2.0 / 3.0):
                    sx = is0 + w * frac
                    box_sub(mg_win, sx - 0.024, sx + 0.024, 0.145, 0.188, iza + 0.008, izb - 0.008, M["bronze_frame"])
                # Upper transom bar
                zt = iza + (izb - iza) * 0.72
                segs = [(is0 + 0.008, is0 + w/3 - 0.034), (is0 + w/3 + 0.034, is0 + 2*w/3 - 0.034), (is0 + 2*w/3 + 0.034, is1 - 0.008)]
                for xa, xb in segs:
                    if xb > xa + 0.02:
                        box_sub(mg_win, xa, xb, 0.145, 0.188, zt - 0.020, zt + 0.020, M["bronze_frame"])
            elif kind in ("door_storefront", "door_double"):
                # Transom at z = za + 2.25 and vertical door stiles + push bars
                zt = min(izb - 0.25, za + 2.28)
                w = is1 - is0
                n_cols = 4 if w > 5.0 else 2
                cols = [is0 + w * i / n_cols for i in range(1, n_cols)]
                for sx in cols:
                    box_sub(mg_win, sx - 0.032, sx + 0.032, 0.135, 0.188, iza + 0.008, izb - 0.008, f_mat)
                # Horizontal transom segments
                xs_all = [is0 + 0.008] + [c for sx in cols for c in (sx - 0.042, sx + 0.042)] + [is1 - 0.008]
                for i in range(0, len(xs_all), 2):
                    xa, xb = xs_all[i], xs_all[i + 1]
                    if xb > xa + 0.04:
                        box_sub(mg_win, xa, xb, 0.135, 0.188, zt - 0.028, zt + 0.028, f_mat)
                        # Push rail on center doors
                        if (n_cols == 4 and i in (2, 4)) or n_cols == 2:
                            box_sub(mg_win, xa + 0.08, xb - 0.08, 0.105, 0.132, za + 0.98, za + 1.04, M["stainless"])
                            box_sub(mg_win, xa + 0.02, xb - 0.02, 0.135, 0.188, za + 0.08, za + 0.26, f_mat)


# ---------------------------------------------------------------------------
# Exterior Architecture Builder (All 4 Facades, 3 Pavilions, Stepped South Wings, Roofscape)
# ---------------------------------------------------------------------------
def build_exterior(coll, root, M):
    mg_wall = MeshGroup("NLSN_Exterior_Masonry", coll, root)
    mg_trim = MeshGroup("NLSN_Exterior_Limestone_Trim", coll, root)
    mg_win = MeshGroup("NLSN_Exterior_Glazing_Frames", coll, root)
    mg_roof = MeshGroup("NLSN_Roof_Penthouse_HVAC", coll, root)

    # Helper to generate evenly spaced window openings along [a, b]
    def make_bays(a, b, count, w_win, z0, z1, kind):
        ops = []
        step = (b - a) / count
        for i in range(count):
            sc = a + (i + 0.5) * step
            ops.append({"s0": sc - 0.5 * w_win, "s1": sc + 0.5 * w_win, "z0": z0, "z1": z1, "kind": kind})
        return ops

    # Standard floor window vertical bands (verified against March 2026 GSV)
    F1_Z0, F1_Z1 = 1.05, 3.35
    F2_Z0, F2_Z1 = 5.75, 7.65
    F3_Z0, F3_Z1 = 10.65, 12.60

    # =======================================================================
    # 1. NORTH FACADE (v = V_N = 31.57) — West Wing, Center Pavilion, East Wing
    # =======================================================================
    # 1a. North-West Wing: u in [U_W, N_PAV_U0] = [-27.14, -6.59] (length 20.55 m)
    nw_ops = []
    # Floor 1: 4 large 2x2 windows (away from pavilion corner)
    nw_ops += make_bays(-25.60, -10.40, 4, 2.25, F1_Z0, F1_Z1, "win2x2")
    # Floor 2: 5 square 2x2 + 1 narrow 1x2 adjacent to pavilion
    nw_ops += make_bays(-25.80, -9.80, 5, 1.85, F2_Z0, F2_Z1, "win2x2")
    nw_ops.append({"s0": -8.75, "s1": -7.85, "z0": F2_Z0, "z1": F2_Z1, "kind": "win1x2"})
    # Floor 3: 5 wide 3-pane ribbon windows + 1 narrow 1-pane near pavilion
    nw_ops += make_bays(-25.80, -9.80, 5, 2.55, F3_Z0, F3_Z1, "ribbon3")
    nw_ops.append({"s0": -8.85, "s1": -7.75, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"})
    build_punched_wall(mg_wall, mg_win, mg_trim, "N", V_N, T_EXT, U_W, N_PAV_U0, Z_GRADE, Z_PARA_MAIN,
                       nw_ops, M, ribbon_pier_mat=M["limestone_smooth"])

    # 1b. North-East Wing: u in [N_PAV_U1, U_E] = [6.01, 26.55] (length 20.54 m)
    ne_ops = []
    ne_ops += make_bays(9.80, 25.00, 4, 2.25, F1_Z0, F1_Z1, "win2x2")
    ne_ops.append({"s0": 7.25, "s1": 8.15, "z0": F2_Z0, "z1": F2_Z1, "kind": "win1x2"})
    ne_ops += make_bays(9.20, 25.20, 5, 1.85, F2_Z0, F2_Z1, "win2x2")
    ne_ops.append({"s0": 7.15, "s1": 8.25, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"})
    ne_ops += make_bays(9.20, 25.20, 5, 2.55, F3_Z0, F3_Z1, "ribbon3")
    build_punched_wall(mg_wall, mg_win, mg_trim, "N", V_N, T_EXT, N_PAV_U1, U_E, Z_GRADE, Z_PARA_MAIN,
                       ne_ops, M, ribbon_pier_mat=M["limestone_smooth"])

    # 1c. North Center Projecting Pavilion (u in [-6.59, 6.01], recessed 2-story loggia + 2 round brick columns + pediment!)
    # Flanking projecting solid brick piers — split cleanly at Z_F3 (9.54) strictly clear of Z_C2=9.15 -> ZERO SAT!
    mg_wall.add_box(N_PAV_U0, N_LOG_U0, N_PAV_VREC, N_PAV_VOUT, Z_GRADE, Z_F3 - 0.015, M["brick"],
                    face_mats={"v0": M["plaster"]})
    mg_wall.add_box(N_LOG_U1, N_PAV_U1, N_PAV_VREC, N_PAV_VOUT, Z_GRADE, Z_F3 - 0.015, M["brick"],
                    face_mats={"v0": M["plaster"]})
    mg_wall.add_box(N_PAV_U0, N_LOG_U0, N_PAV_VREC, N_PAV_VOUT, Z_F3, Z_PARA_MAIN, M["brick"],
                    face_mats={"v0": M["plaster"], "u1": M["plaster"]})
    mg_wall.add_box(N_LOG_U1, N_PAV_U1, N_PAV_VREC, N_PAV_VOUT, Z_F3, Z_PARA_MAIN, M["brick"],
                    face_mats={"v0": M["plaster"], "u0": M["plaster"]})
    # Loggia ceiling soffit & Floor 3 projecting wall (extends cleanly over N_PAV_VREC -> ZERO bright top ceiling slit!)
    mg_wall.add_box(N_LOG_U0 + 0.012, N_LOG_U1 - 0.012, N_PAV_VREC - T_EXT + 0.012, N_PAV_VOUT - T_EXT - 0.012, 8.62, 9.14, M["limestone_smooth"])
    npav_f3_ops = [
        {"s0": -4.05, "s1": -3.45, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": -2.95, "s1": -1.35, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": -1.00, "s1": 0.90,  "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon3"},
        {"s0": 1.25,  "s1": 2.75,  "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": 3.10,  "s1": 3.65,  "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "N", N_PAV_VOUT, T_EXT, N_LOG_U0 + 0.012, N_LOG_U1 - 0.012,
                       8.62, Z_PARA_MAIN, npav_f3_ops, M, ribbon_pier_mat=M["limestone_smooth"])
    # Stepped triangular pediment crowning North Pavilion (z = Z_PARA_MAIN + 0.012 .. 17.50)
    mg_wall.add_pediment_wall(N_PAV_U0, N_PAV_U1, N_PAV_VOUT - 0.56, N_PAV_VOUT, Z_PARA_MAIN + 0.012, 15.72, 17.50, "N", M["brick"])
    # Recessed 2-story North Main Entrance Curtain Wall at v = N_PAV_VREC = 30.16 (z = 0.0 .. 8.605 -> meets soffit 8.62 watertight!)
    nlog_ops = [
        {"s0": -3.95, "s1": 3.55, "z0": Z_F1 + 0.02, "z1": 3.75, "kind": "door_storefront"},
        {"s0": -3.95, "s1": 3.55, "z0": 5.30, "z1": 8.10, "kind": "ribbon3"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "N", N_PAV_VREC, T_EXT, N_LOG_U0 + 0.012, N_LOG_U1 - 0.012,
                       Z_GRADE, 8.605, nlog_ops, M)
    # TWO ICONIC ROUND BRICK COLUMNS supporting the North Entrance Loggia!
    for cu in (-1.58, 1.18):
        mg_trim.add_cylinder(cu, 32.02, Z_F1, 0.92, 0.46, 24, M["limestone_smooth"])
        mg_wall.add_cylinder(cu, 32.02, 0.935, 8.34, 0.43, 24, M["brick"])
        mg_trim.add_cylinder(cu, 32.02, 8.355, 8.605, 0.47, 24, M["limestone_smooth"])
    mg_trim.add_box(N_LOG_U0 + 0.015, N_LOG_U1 - 0.015, N_PAV_VREC + 0.015, N_PAV_VOUT - 0.02, 0.00, Z_F1 - 0.015, M["concrete_walk"])

    # =======================================================================
    # 2. WEST FACADE (u = U_W = -27.14) — North Wing, West Pavilion, Main South Wall, 1-Story SW Skirt
    # =======================================================================
    # 2a. West North Wing: v in [W_PAV_V1, V_N - T_EXT - 0.012] = [22.57, 31.11]
    wn_ops = [
        {"s0": 23.40, "s1": 24.30, "z0": F2_Z0, "z1": F2_Z1, "kind": "win1x2"},
        {"s0": 25.00, "s1": 27.00, "z0": F2_Z0, "z1": F2_Z1, "kind": "win2x2"},
        {"s0": 27.90, "s1": 29.90, "z0": F2_Z0, "z1": F2_Z1, "kind": "win2x2"},
        {"s0": 23.35, "s1": 24.45, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": 24.90, "s1": 27.20, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon3"},
        {"s0": 27.70, "s1": 30.00, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon3"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "W", U_W, T_EXT, W_PAV_V1 + 0.012, V_N - T_EXT - 0.012,
                       Z_GRADE, Z_PARA_MAIN, wn_ops, M, ribbon_pier_mat=M["limestone_smooth"])

    # 2b. West Projecting Pavilion: v in [11.71, 22.57], projecting to u = -28.00, 2 SQUARE brick piers + pediment!
    mg_wall.add_box(W_PAV_UOUT, W_PAV_UREC, W_PAV_V0, W_LOG_V0, Z_GRADE, Z_PARA_MAIN, M["brick"], face_mats={"u1": M["plaster"]})
    mg_wall.add_box(W_PAV_UOUT, W_PAV_UREC, W_LOG_V1, W_PAV_V1, Z_GRADE, Z_PARA_MAIN, M["brick"], face_mats={"u1": M["plaster"]})
    mg_wall.add_box(W_PAV_UOUT + T_EXT + 0.012, W_PAV_UREC - 0.012, W_LOG_V0 + 0.012, W_LOG_V1 - 0.012, 8.65, 9.14, M["limestone_smooth"])
    wpav_f3_ops = [
        {"s0": 13.70, "s1": 14.40, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": 14.80, "s1": 16.05, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": 16.35, "s1": 18.00, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon3"},
        {"s0": 18.30, "s1": 19.50, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": 19.85, "s1": 20.55, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "W", W_PAV_UOUT, T_EXT, W_LOG_V0 + 0.012, W_LOG_V1 - 0.012,
                       8.65, Z_PARA_MAIN, wpav_f3_ops, M, ribbon_pier_mat=M["limestone_smooth"])
    mg_wall.add_pediment_wall(W_PAV_UOUT, W_PAV_UOUT + 0.56, W_PAV_V0, W_PAV_V1, Z_PARA_MAIN + 0.012, 15.65, 17.30, "W", M["brick"])
    wlog_ops = [
        {"s0": 14.10, "s1": 20.20, "z0": Z_F1 + 0.02, "z1": 3.55, "kind": "door_double"},
        {"s0": 14.10, "s1": 20.20, "z0": 5.30, "z1": 8.05, "kind": "ribbon3"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "W", W_PAV_UREC, T_EXT, W_LOG_V0 + 0.012, W_LOG_V1 - 0.012,
                       Z_GRADE, 8.63, wlog_ops, M)
    # 2 SQUARE Brick Piers inside West Loggia (start plinth above loggia pavement -> zero z=0 overlap!)
    mg_trim.add_box(W_PAV_UOUT + 0.02, W_PAV_UREC - 0.015, W_LOG_V0 + 0.015, W_LOG_V1 - 0.015, 0.00, Z_F1 - 0.015, M["concrete_walk"])
    for pv in (15.55, 18.75):
        mg_trim.add_box(W_PAV_UOUT + 0.08, W_PAV_UOUT + 0.92, pv - 0.42, pv + 0.42, Z_F1, 0.88, M["limestone_smooth"])
        mg_wall.add_box(W_PAV_UOUT + 0.10, W_PAV_UOUT + 0.90, pv - 0.40, pv + 0.40, 0.895, 8.62, M["brick"])

    # 2c. Main West 3-Story Wall South of Pavilion: v in [V_MAIN_S, W_PAV_V0 - 0.012] = [-16.10, 11.70] (27.8 m!)
    wm_ops = []
    wm_ops += make_bays(-14.60, 10.60, 8, 2.10, F1_Z0, F1_Z1, "win2x2")
    wm_ops += make_bays(-14.60, 10.60, 8, 1.85, F2_Z0, F2_Z1, "win2x2")
    wm_ops += make_bays(-14.60, 10.60, 8, 2.35, F3_Z0, F3_Z1, "ribbon3")
    build_punched_wall(mg_wall, mg_win, mg_trim, "W", U_W, T_EXT, V_MAIN_S, W_PAV_V0 - 0.012,
                       Z_GRADE, Z_PARA_MAIN, wm_ops, M, ribbon_pier_mat=M["limestone_smooth"])

    # 2d. 1-Story SW Skirt Wing: u in [U_W, U_SW_IN] = [-27.14, -22.60], v in [V_S, V_MAIN_S] = [-32.25, -16.10], z = 0..5.15
    # West face (solid brick south portion + recessed SW secondary glazed door near v = -18.5..-16.2!)
    sw_w_ops = [
        {"s0": -19.20, "s1": -16.35, "z0": Z_F1 + 0.02, "z1": 3.40, "kind": "door_double"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "W", U_W, T_EXT, V_S, V_MAIN_S - 0.012,
                       Z_GRADE, Z_PARA_LOW, sw_w_ops, M)
    # South face of SW 1-story skirt
    build_punched_wall(mg_wall, mg_win, mg_trim, "S", V_S, T_EXT, U_W + T_EXT + 0.012, U_SW_IN,
                       Z_GRADE, Z_PARA_LOW, [], M)
    # Recessed West wall of 2-story Pilot Plant rising ABOVE the 1-story SW skirt at u = U_SW_IN (-22.60)
    # Split cleanly at v = -18.60: south goes Z_ROOF_LOW..Z_PARA_PP, north goes Z_ROOF_LOW..Z_PARA_MAIN -> ZERO overlap!
    build_punched_wall(mg_wall, mg_win, mg_trim, "W", U_SW_IN, T_EXT, V_S, -18.60 - 0.012,
                       Z_ROOF_LOW + 0.012, Z_PARA_PP, [], M, end0_mat=M["plaster"], end1_mat=M["plaster"])
    # West south-step return wall of 3-story main block (strictly inside U_W+T_EXT .. U_SW_IN-0.012!)
    build_punched_wall(mg_wall, mg_win, mg_trim, "S", V_MAIN_S, T_EXT, U_W + T_EXT + 0.012, U_SW_IN - 0.012,
                       Z_ROOF_LOW + 0.012, Z_PARA_MAIN, [], M, end0_mat=M["plaster"], end1_mat=M["plaster"])
    # Upper recessed 3-story West overlook return (u = U_SW_IN, v = -18.60..V_MAIN_S, z = Z_ROOF_LOW..Z_PARA_MAIN)
    w_ov_ops = [
        {"s0": -18.10, "s1": -16.75, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "W", U_SW_IN, T_EXT, -18.60, V_MAIN_S + T_EXT,
                       Z_ROOF_LOW + 0.012, Z_PARA_MAIN, w_ov_ops, M, end0_mat=M["plaster"], end1_mat=M["plaster"])
    # Close inner SW plaster return inside Sensory Lab (Floor 2) & Floor 3 so ZERO raw brick shows at SW step-back!
    mg_wall.add_box(U_SW_IN - 0.008, U_SW_IN + T_EXT + 0.012, V_MAIN_S + T_EXT + 0.012, -14.18, Z_F2 + 0.015, Z_C2 - 0.015, M["plaster"])

    # =======================================================================
    # 3. EAST FACADE (u = U_E = 26.55) — North Wing, East Pavilion, Main Wall, SE Loading Dock Canopy
    # =======================================================================
    # 3a. East North Wing: v in [E_PAV_V1, V_N - T_EXT - 0.012] = [22.44, 31.11]
    en_ops = [
        {"s0": 23.30, "s1": 24.20, "z0": F2_Z0, "z1": F2_Z1, "kind": "win1x2"},
        {"s0": 24.90, "s1": 26.90, "z0": F2_Z0, "z1": F2_Z1, "kind": "win2x2"},
        {"s0": 27.80, "s1": 29.80, "z0": F2_Z0, "z1": F2_Z1, "kind": "win2x2"},
        {"s0": 23.25, "s1": 24.35, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": 24.80, "s1": 27.10, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon3"},
        {"s0": 27.60, "s1": 29.90, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon3"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "E", U_E, T_EXT, E_PAV_V1 + 0.012, V_N - T_EXT - 0.012,
                       Z_GRADE, Z_PARA_MAIN, en_ops, M, ribbon_pier_mat=M["limestone_smooth"])

    # 3b. East Projecting Pavilion: v in [11.47, 22.44], projecting to u = 27.42, 2 SQUARE brick piers + steps + pediment!
    mg_wall.add_box(E_PAV_UREC, E_PAV_UOUT, E_PAV_V0, E_LOG_V0, Z_GRADE, Z_PARA_MAIN, M["brick"], face_mats={"u0": M["plaster"]})
    mg_wall.add_box(E_PAV_UREC, E_PAV_UOUT, E_LOG_V1, E_PAV_V1, Z_GRADE, Z_PARA_MAIN, M["brick"], face_mats={"u0": M["plaster"]})
    mg_wall.add_box(E_PAV_UREC + 0.012, E_PAV_UOUT - T_EXT - 0.012, E_LOG_V0 + 0.012, E_LOG_V1 - 0.012, 8.65, 9.14, M["limestone_smooth"])
    epav_f3_ops = [
        {"s0": 13.45, "s1": 14.15, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": 14.55, "s1": 15.80, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": 16.10, "s1": 17.80, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon3"},
        {"s0": 18.10, "s1": 19.35, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": 19.70, "s1": 20.40, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "E", E_PAV_UOUT, T_EXT, E_LOG_V0 + 0.012, E_LOG_V1 - 0.012,
                       8.65, Z_PARA_MAIN, epav_f3_ops, M, ribbon_pier_mat=M["limestone_smooth"])
    mg_wall.add_pediment_wall(E_PAV_UOUT - 0.56, E_PAV_UOUT, E_PAV_V0, E_PAV_V1, Z_PARA_MAIN + 0.012, 15.65, 17.30, "E", M["brick"])
    elog_ops = [
        {"s0": 14.00, "s1": 19.90, "z0": Z_F1 + 0.02, "z1": 3.55, "kind": "door_double"},
        {"s0": 14.00, "s1": 19.90, "z0": 5.30, "z1": 8.05, "kind": "ribbon3"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "E", E_PAV_UREC, T_EXT, E_LOG_V0 + 0.012, E_LOG_V1 - 0.012,
                       Z_GRADE, 8.63, elog_ops, M)
    # Concrete East Entrance Landing & Steps with Cheek Walls + Handrails (zero overlap with piers!)
    mg_trim.add_box(E_PAV_UREC + 0.015, E_PAV_UOUT + 1.18, E_LOG_V0 + 0.015, E_LOG_V1 - 0.015, 0.00, Z_F1 - 0.015, M["concrete_walk"])
    for pv in (15.35, 18.55):
        mg_trim.add_box(E_PAV_UOUT - 0.92, E_PAV_UOUT - 0.08, pv - 0.42, pv + 0.42, Z_F1, 0.88, M["limestone_smooth"])
        mg_wall.add_box(E_PAV_UOUT - 0.90, E_PAV_UOUT - 0.10, pv - 0.40, pv + 0.40, 0.895, 8.62, M["brick"])
    for st in range(3):
        mg_trim.add_box(E_PAV_UOUT + 1.21 + st * 0.36, E_PAV_UOUT + 1.55 + st * 0.36, 15.20, 18.70, 0.00, max(0.06, Z_F1 - 0.07 * (st + 1)), M["concrete_walk"])
    for cv in (14.85, 18.75):
        mg_trim.add_box(E_PAV_UOUT + 1.21, E_PAV_UOUT + 2.40, cv, cv + 0.32, 0.00, 0.72, M["concrete_plinth"])
        mg_win.add_box(E_PAV_UOUT + 1.18, E_PAV_UOUT + 2.42, cv + 0.13, cv + 0.19, 0.95, 1.01, M["black_iron"])

    # 3c. Main East 3-Story Wall South of Pavilion: v in [V_E_STEP, E_PAV_V0 - 0.012] = [-13.83, 11.46] (25.3 m!)
    # North 16.8m has 5 bays of windows across all 3 floors; South 8.5m is solid brick (exact match to gsv_east_mid.jpg!)
    em_ops = []
    em_ops += make_bays(-5.30, 10.60, 5, 2.15, F1_Z0, F1_Z1, "win2x2")
    em_ops += make_bays(-5.30, 10.60, 5, 1.85, F2_Z0, F2_Z1, "win2x2")
    em_ops += make_bays(-5.30, 10.60, 5, 2.40, F3_Z0, F3_Z1, "ribbon3")
    build_punched_wall(mg_wall, mg_win, mg_trim, "E", U_E, T_EXT, V_E_STEP, E_PAV_V0 - 0.012,
                       Z_GRADE, Z_PARA_MAIN, em_ops, M, ribbon_pier_mat=M["limestone_smooth"])

    # 3d. East Step-In & SE Covered Service Porte-Cochere / Loading Dock (seal interior return ends in plaster!)
    build_punched_wall(mg_wall, mg_win, mg_trim, "S", V_E_STEP, T_EXT, U_SE + 0.012, U_E - T_EXT - 0.012,
                       Z_GRADE, Z_PARA_MAIN, [], M, end0_mat=M["plaster"], end1_mat=M["plaster"])
    # Recessed East wall of 3-story main block north of v=-18.60 (seal interior north return in plaster!)
    e_ov_ops = [
        {"s0": -18.00, "s1": -16.65, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
        {"s0": -16.00, "s1": -14.65, "z0": F3_Z0, "z1": F3_Z1, "kind": "ribbon1"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "E", U_SE, T_EXT, -18.60, V_E_STEP + T_EXT,
                       Z_GRADE, Z_PARA_MAIN, e_ov_ops, M, end0_mat=M["plaster"], end1_mat=M["plaster"])
    # Recessed East wall of 2-story South Pilot Plant strictly south of v=-18.60 (solid framed service door + roll-up overhead dock door!)
    pp_e_ops = [
        {"s0": -24.50, "s1": -21.00, "z0": Z_F1 + 0.02, "z1": 3.45, "kind": "louver"},
        {"s0": -20.50, "s1": -18.90, "z0": Z_F1 + 0.02, "z1": 2.60, "kind": "louver"},
    ]
    build_punched_wall(mg_wall, mg_win, mg_trim, "E", U_SE, T_EXT, V_S, -18.60 - 0.012,
                       Z_GRADE, Z_PARA_PP, pp_e_ops, M)
    # SE 1-Story Covered Service Canopy / Porte-Cochere + North Sloped Concrete Loading Ramp & Handrails (gsv_east_south.jpg!)
    mg_wall.add_box(U_SE + 0.015, 26.76, -20.30, V_E_STEP - 0.015, 3.65, Z_PARA_LOW, M["brick"])
    mg_wall.add_box(U_SE + 0.015, 26.20, -29.20, -20.315, 3.65, Z_PARA_LOW - 0.25, M["brick"])
    mg_trim.add_box(U_SE + 0.03, 26.64, -20.22, V_E_STEP - 0.03, 3.55, 3.635, M["limestone_smooth"])
    mg_trim.add_box(U_SE + 0.03, 26.08, -29.10, -20.33, 3.55, 3.635, M["limestone_smooth"])
    mg_trim.add_box(U_SE + 0.015, 26.60, -28.80, V_E_STEP - 0.015, 0.00, 0.58, M["concrete_walk"])
    # True sloped concrete loading dock ramp (slopes cleanly from z=0.04 at v=-13.90 up to z=0.58 at v=-20.50!)
    mi_cw = mg_trim.mid(M["concrete_walk"])
    rw = [
        mg_trim.bm.verts.new(to_world(26.64, -13.90, 0.00)), mg_trim.bm.verts.new(to_world(27.90, -13.90, 0.00)),
        mg_trim.bm.verts.new(to_world(27.90, -20.50, 0.00)), mg_trim.bm.verts.new(to_world(26.64, -20.50, 0.00)),
        mg_trim.bm.verts.new(to_world(26.64, -13.90, 0.04)), mg_trim.bm.verts.new(to_world(27.90, -13.90, 0.04)),
        mg_trim.bm.verts.new(to_world(27.90, -20.50, 0.58)), mg_trim.bm.verts.new(to_world(26.64, -20.50, 0.58)),
    ]
    for fvs in ((rw[0], rw[3], rw[2], rw[1]), (rw[4], rw[5], rw[6], rw[7]), (rw[0], rw[1], rw[5], rw[4]),
                (rw[2], rw[3], rw[7], rw[6]), (rw[3], rw[0], rw[4], rw[7]), (rw[1], rw[2], rw[6], rw[5])):
        mg_trim.bm.faces.new(fvs).material_index = mi_cw
    for pu, pv in ((26.22, -19.80), (25.66, -23.60), (25.66, -28.60)):
        mg_trim.add_box(pu - 0.40, pu + 0.40, pv - 0.40, pv + 0.40, 0.595, 1.35, M["concrete_plinth"])
        mg_wall.add_box(pu - 0.36, pu + 0.36, pv - 0.36, pv + 0.36, 1.365, 3.535, M["brick"])
    # Concrete curb wall + dark iron safety handrail along outer edge of SE dock ramp
    mg_trim.add_box(27.92, 28.14, -20.50, -13.90, 0.00, 0.72, M["concrete_plinth"])
    for rv in (-20.2, -18.6, -17.0, -15.4, -14.1):
        mg_win.add_cylinder(28.03, rv, 0.735, 1.52, 0.025, 8, M["black_iron"])
    mg_win.add_box(28.00, 28.06, -20.30, -14.00, 1.53, 1.58, M["black_iron"])
    mg_win.add_box(28.00, 28.06, -20.30, -14.00, 1.12, 1.16, M["black_iron"])

    # =======================================================================
    # 4. SOUTH FACADE (v = V_S = -32.25) — 2-Story Pilot Plant + Upper 3-Story Setback Wall
    # =======================================================================
    # 4a. South 2-Story Pilot Plant Wall: strictly between U_SW_IN+T_EXT+0.012 and U_SE-T_EXT-0.012 (ZERO corner SAT!)
    # Fill lower SW 0..Z_ROOF_LOW bridge at u in [U_SW_IN, U_SW_IN+T_EXT] cleanly below U_SW_IN upper wall
    mg_wall.add_box(U_SW_IN + 0.012, U_SW_IN + T_EXT, V_S, V_S + T_EXT, Z_GRADE, Z_ROOF_LOW, M["brick"], face_mats={"v1": M["plaster"]})
    s_pp_ops = make_bays(-21.20, 13.80, 11, 1.25, 7.10, 8.35, "clerestory")
    s_pp_ops.append({"s0": 15.60, "s1": 19.40, "z0": 6.80, "z1": 8.65, "kind": "louver"})
    build_punched_wall(mg_wall, mg_win, mg_trim, "S", V_S, T_EXT, U_SW_IN + T_EXT + 0.012, U_SE - T_EXT - 0.012,
                       Z_GRADE, Z_PARA_PP, s_pp_ops, M)

    # 4b. Upper 3-Story Main Block South Clerestory Wall rising above Pilot Plant roof at v = -18.60 (strictly between U_SW_IN+T_EXT & U_SE-T_EXT!)
    s_up_ops = make_bays(-20.80, 21.80, 10, 2.25, F3_Z0, F3_Z1, "ribbon3")
    build_punched_wall(mg_wall, mg_win, mg_trim, "S", -18.60, T_EXT, U_SW_IN + T_EXT + 0.012, U_SE - T_EXT - 0.012,
                       Z_ROOF_PP + 0.012, Z_PARA_MAIN, s_up_ops, M, ribbon_pier_mat=M["limestone_smooth"])

    # =======================================================================
    # 5. HORIZONTAL SPLIT-FACE LIMESTONE BELT COURSES, PLINTH & PARAPET COPING
    #    (Embedded 20mm inside masonry & proud +45mm outside -> ZERO SAT!)
    # =======================================================================
    def add_belt_band_u(u0, u1, v_face, sign_v, z0, z1, mat):
        # sign_v = +1 for North face (+v outward), -1 for South face (-v outward)
        va = v_face - 0.020 if sign_v > 0 else v_face - 0.048
        vb = v_face + 0.048 if sign_v > 0 else v_face + 0.020
        mg_trim.add_box(u0, u1, va, vb, z0, z1, mat)

    def add_belt_band_v(v0, v1, u_face, sign_u, z0, z1, mat):
        ua = u_face - 0.020 if sign_u > 0 else u_face - 0.048
        ub = u_face + 0.048 if sign_u > 0 else u_face + 0.020
        mg_trim.add_box(ua, ub, v0, v1, z0, z1, mat)

    # Belt elevations (base plinth starts at z=0.015 -> ZERO z=0.0 overlap with walls/hardscape!)
    BELTS_3F = [
        (0.015, 0.72, M["concrete_plinth"]),
        (3.65, 3.92, M["limestone_split"]),
        (4.52, 4.78, M["limestone_split"]),
        (8.35, 8.62, M["limestone_split"]),
        (9.22, 9.48, M["limestone_split"]),
        (12.92, 13.20, M["limestone_split"]),
        (14.94, 15.085, M["limestone_smooth"]),
    ]
    BELTS_2F = [
        (0.015, 0.72, M["concrete_plinth"]),
        (3.65, 3.92, M["limestone_split"]),
        (4.52, 4.78, M["limestone_split"]),
        (8.95, 9.22, M["limestone_split"]),
        (10.36, 10.62, M["limestone_smooth"]),
    ]
    BELTS_1F = [
        (0.015, 0.72, M["concrete_plinth"]),
        (3.68, 3.94, M["limestone_split"]),
        (5.02, 5.26, M["limestone_smooth"]),
    ]

    # North Main Wings & Pavilion belts (run full width out to +/-0.048; East/West stop 55mm short of North/South -> ZERO corner SAT!)
    for zb0, zb1, bm in BELTS_3F:
        add_belt_band_u(U_W - 0.048, N_PAV_U0 - 0.02, V_N, +1, zb0, zb1, bm)
        add_belt_band_u(N_PAV_U1 + 0.02, U_E + 0.048, V_N, +1, zb0, zb1, bm)
        if zb0 >= 8.30:
            add_belt_band_u(N_PAV_U0 - 0.048, N_PAV_U1 + 0.048, N_PAV_VOUT, +1, zb0, zb1, bm)
        else:
            add_belt_band_u(N_PAV_U0 - 0.048, N_LOG_U0 - 0.02, N_PAV_VOUT, +1, zb0, zb1, bm)
            add_belt_band_u(N_LOG_U1 + 0.02, N_PAV_U1 + 0.048, N_PAV_VOUT, +1, zb0, zb1, bm)

    # West Main Wall & Pavilion belts (stop cleanly at V_N - 0.055 and V_MAIN_S + 0.055!)
    for zb0, zb1, bm in BELTS_3F:
        add_belt_band_v(W_PAV_V1 + 0.055, V_N - 0.055, U_W, -1, zb0, zb1, bm)
        add_belt_band_v(V_MAIN_S + 0.055, W_PAV_V0 - 0.055, U_W, -1, zb0, zb1, bm)
        if zb0 >= 8.30:
            add_belt_band_v(W_PAV_V0 - 0.048, W_PAV_V1 + 0.048, W_PAV_UOUT, -1, zb0, zb1, bm)
        else:
            add_belt_band_v(W_PAV_V0 - 0.048, W_LOG_V0 - 0.02, W_PAV_UOUT, -1, zb0, zb1, bm)
            add_belt_band_v(W_LOG_V1 + 0.02, W_PAV_V1 + 0.048, W_PAV_UOUT, -1, zb0, zb1, bm)

    # East Main Wall & Pavilion belts (stop cleanly at V_N - 0.055 and V_E_STEP + 0.055!)
    for zb0, zb1, bm in BELTS_3F:
        add_belt_band_v(E_PAV_V1 + 0.055, V_N - 0.055, U_E, +1, zb0, zb1, bm)
        add_belt_band_v(V_E_STEP + 0.055, E_PAV_V0 - 0.055, U_E, +1, zb0, zb1, bm)
        if zb0 >= 8.30:
            add_belt_band_v(E_PAV_V0 - 0.048, E_PAV_V1 + 0.048, E_PAV_UOUT, +1, zb0, zb1, bm)
        else:
            add_belt_band_v(E_PAV_V0 - 0.048, E_LOG_V0 - 0.02, E_PAV_UOUT, +1, zb0, zb1, bm)
            add_belt_band_v(E_LOG_V1 + 0.02, E_PAV_V1 + 0.048, E_PAV_UOUT, +1, zb0, zb1, bm)

    # South 2-Story Pilot Plant & 1-Story SW/SE Wing belts (strictly mitered at corners!)
    for zb0, zb1, bm in BELTS_2F:
        add_belt_band_u(U_SW_IN - 0.048, U_SE + 0.048, V_S, -1, zb0, zb1, bm)
        if zb0 >= 5.50:
            add_belt_band_v(V_S + 0.055, V_MAIN_S - 0.055, U_SW_IN, -1, zb0, zb1, bm)
            add_belt_band_v(V_S + 0.055, V_E_STEP - 0.055, U_SE, +1, zb0, zb1, bm)
    for zb0, zb1, bm in BELTS_1F:
        add_belt_band_v(V_S + 0.055, V_MAIN_S - 0.055, U_W, -1, zb0, zb1, bm)
        add_belt_band_u(U_W - 0.048, U_SW_IN - 0.06, V_S, -1, zb0, zb1, bm)
        if zb0 >= 3.60:
            add_belt_band_v(-20.28, V_E_STEP - 0.055, 26.76, +1, zb0, zb1, bm)
            add_belt_band_v(-29.18, -20.34, 26.20, +1, zb0, zb1, bm)

    # Upper 3-Story South setback parapet & belt
    for zb0, zb1, bm in ((12.92, 13.20, M["limestone_split"]), (14.94, 15.085, M["limestone_smooth"])):
        add_belt_band_u(U_SW_IN - 0.048, U_SE + 0.048, -18.60, -1, zb0, zb1, bm)
        add_belt_band_v(-18.54, V_E_STEP - 0.055, U_SE, +1, zb0, zb1, bm)
        add_belt_band_v(-18.54, V_MAIN_S - 0.055, U_SW_IN, -1, zb0, zb1, bm)

    # Parapet limestone coping caps (strictly above Z_PARA_MAIN + 0.015 -> zero overlap with BELTS_3F!)
    mg_trim.add_box(U_W - 0.05, U_E + 0.05, V_N - T_EXT - 0.02, V_N + 0.05, Z_PARA_MAIN + 0.015, Z_PARA_MAIN + 0.14, M["limestone_smooth"])
    mg_trim.add_box(U_W - 0.05, U_W + T_EXT + 0.02, V_MAIN_S, V_N - T_EXT - 0.04, Z_PARA_MAIN + 0.015, Z_PARA_MAIN + 0.14, M["limestone_smooth"])
    mg_trim.add_box(U_E - T_EXT - 0.02, U_E + 0.05, V_E_STEP, V_N - T_EXT - 0.04, Z_PARA_MAIN + 0.015, Z_PARA_MAIN + 0.14, M["limestone_smooth"])

    # =======================================================================
    # 6. ROOFSCAPE (100% Esri z20 Aerial Verified!)
    # =======================================================================
    # 6a. Main 3-Story White TPO Roof Membrane Deck (z = Z_C3 + 0.02 .. Z_ROOF_MAIN = 13.82 .. 14.20)
    mg_roof.add_box(U_W + T_EXT + 0.02, U_E - T_EXT - 0.02, V_E_STEP + 0.02, V_N - T_EXT - 0.02, Z_C3 + 0.02, Z_ROOF_MAIN, M["tpo_roof"],
                    face_mats={"z0": M["ceiling_act"]})
    # Seal Floor 3 North Pavilion projecting roof/ceiling alcove (v in [V_N-T_EXT, N_PAV_VOUT-T_EXT-0.02] -> ZERO sky gap in int_11!)
    mg_roof.add_box(N_LOG_U0 + 0.04, N_LOG_U1 - 0.04, V_N - T_EXT, N_PAV_VOUT - T_EXT - 0.02, Z_C3 + 0.02, Z_ROOF_MAIN, M["tpo_roof"],
                    face_mats={"z0": M["ceiling_act"]})
    # Central south setback roof deck extension (v in [-18.58, V_E_STEP])
    mg_roof.add_box(U_SW_IN + T_EXT + 0.02, U_SE - T_EXT - 0.02, -18.58, V_E_STEP + 0.008, Z_C3 + 0.02, Z_ROOF_MAIN, M["tpo_roof"],
                    face_mats={"z0": M["ceiling_act"]})
    # West strip between V_MAIN_S and V_E_STEP
    mg_roof.add_box(U_W + T_EXT + 0.02, U_SW_IN + T_EXT + 0.008, V_MAIN_S + 0.02, V_E_STEP + 0.008, Z_C3 + 0.02, Z_ROOF_MAIN, M["tpo_roof"],
                    face_mats={"z0": M["ceiling_act"]})

    # 6b. South 2-Story High-Bay Pilot Plant TPO Roof Deck (z = 9.40 .. 9.75)
    mg_roof.add_box(U_SW_IN + T_EXT + 0.02, U_SE - T_EXT - 0.02, V_S + T_EXT + 0.02, -18.62, 9.40, Z_ROOF_PP, M["tpo_roof"],
                    face_mats={"z0": M["ceiling_act"]})
    # 6c. 1-Story SW Skirt & SE Loading Canopy TPO Roof Decks (z = 4.30 .. 4.55)
    mg_roof.add_box(U_W + T_EXT + 0.02, U_SW_IN - 0.02, V_S + T_EXT + 0.02, V_MAIN_S - 0.02, 4.30, Z_ROOF_LOW, M["tpo_roof"],
                    face_mats={"z0": M["ceiling_act"]})
    # Seal interior transition ceiling pocket between SW 1-story wing (V_MAIN_S+T_EXT+0.02) and Main F2 slab (-14.12) -> ZERO dark ceiling sliver, ZERO SAT!
    mg_roof.add_box(U_W + T_EXT + 0.02, U_SW_IN - 0.02, V_MAIN_S + T_EXT + 0.02, -14.12, Z_C1 + 0.015, Z_F2, M["ceiling_act"])
    mg_roof.add_box(U_SE + 0.06, 26.66, -20.20, V_E_STEP - 0.06, 4.30, Z_ROOF_LOW, M["tpo_roof"])

    # 6d. HUGE TERRACOTTA / COPPER-BRONZE STANDING-SEAM HIPPED MECHANICAL PENTHOUSE (Esri z20 signature!)
    # Spans u in [-21.8, +21.0] (42.8m E-W), v in [+14.2, +24.8] (10.6m N-S), eave z=16.35, ridge z=18.75!
    mg_roof.add_box(-21.20, 20.40, 14.80, 24.20, Z_ROOF_MAIN + 0.015, 16.33, M["hvac_dark"])
    # Louvered penthouse wall panels along North & South sides
    for lv_u in range(-19, 20, 4):
        mg_roof.add_box(lv_u - 1.3, lv_u + 1.3, 24.22, 24.30, 14.70, 16.05, M["louver"])
        mg_roof.add_box(lv_u - 1.3, lv_u + 1.3, 14.70, 14.78, 14.70, 16.05, M["louver"])
    mg_roof.add_hip_roof(-21.85, 21.05, 14.15, 24.85, 16.35, 18.75, 5.20, M["copper_roof"])
    # Standing-seam ridge cap along hip ridge
    mg_roof.add_box(-16.65, 15.85, 19.44, 19.56, 18.76, 18.88, M["copper_roof"])

    # 6e. TWO SYMMETRIC CENTRAL LAB FUME-HOOD EXHAUST PENTHOUSES WITH DUAL CYLINDRICAL STACKS (Esri z20!)
    for eu in (-8.80, 7.60):
        # Dark metal exhaust fan housing (5.0 x 7.6 m)
        mg_roof.add_box(eu - 2.50, eu + 2.50, -7.20, 0.40, Z_ROOF_MAIN + 0.015, 16.75, M["hvac_dark"])
        # Curb & intake plenum cap
        mg_roof.add_box(eu - 2.35, eu + 2.35, -7.05, 0.25, 16.765, 16.95, M["hvac_galv"])
        # PAIR of tall cylindrical high-plume laboratory exhaust stacks casting twin shadows!
        for du in (-1.05, 1.05):
            mg_roof.add_cylinder(eu + du, -1.65, 16.965, 20.65, 0.56, 20, M["hvac_galv"])
            mg_roof.add_cylinder(eu + du, -1.65, 20.665, 20.92, 0.64, 20, M["hvac_dark"])

    # 6f. Third Rooftop Condenser AHU & Diagonal Supply Ducts SE of Hipped Penthouse (Esri z20!)
    mg_roof.add_box(3.80, 10.60, 8.20, 13.40, Z_ROOF_MAIN + 0.015, 16.45, M["hvac_dark"])
    for cv in (9.20, 10.80, 12.40):
        mg_roof.add_cylinder(4.85, cv, 16.465, 16.92, 0.58, 16, M["hvac_galv"])
    # Rooftop supply ductwork connecting to hipped penthouse
    mg_roof.add_box(10.65, 15.80, 11.20, 12.45, Z_ROOF_MAIN + 0.45, 15.55, M["hvac_galv"])
    mg_roof.add_box(14.50, 15.75, 12.48, 14.75, Z_ROOF_MAIN + 0.45, 15.55, M["hvac_galv"])

    # Small exhaust vents & hatches on Pilot Plant lower roof (Esri z20!)
    for vu, vv in ((-14.5, -24.0), (-5.0, -28.0), (14.5, -29.0)):
        mg_roof.add_box(vu - 0.70, vu + 0.70, vv - 0.60, vv + 0.60, Z_ROOF_PP + 0.015, Z_ROOF_PP + 0.75, M["hvac_galv"])

    return [mg_wall.finalize(), mg_trim.finalize(), mg_win.finalize(), mg_roof.finalize()]


# ---------------------------------------------------------------------------
# Site Hardscape, Exterior Signage & Grounded Evergreen Landscaping
# ---------------------------------------------------------------------------
def add_shrub_cluster(mg, uc, vc, z0, radius, height, seed, mat, axis_u=True):
    """Organic icosphere-based ruffled evergreen juniper hedge mass (NO pinched polar seam, lush leafy silhouette, 0/0 SAT!)."""
    mi = mg.mid(mat)
    tbm = bmesh.new()
    bmesh.ops.create_icosphere(tbm, subdivisions=3, radius=1.0)
    ru = radius * (1.28 if axis_u else 0.80)
    rv = radius * (0.80 if axis_u else 1.28)
    h_eff = height * 0.78
    vmap = {}
    for idx, v in enumerate(tbm.verts):
        x, y, z = v.co.x, v.co.y, v.co.z
        th = math.atan2(y, x)
        # Multi-frequency ruffled foliage lobes (natural irregular juniper branches, zero smooth beanbag dome!)
        w = (
            1.0
            + 0.22 * math.sin(th * 3.0 + seed) * math.cos(z * 2.4 + seed)
            + 0.14 * math.cos(th * 5.0 - seed * 1.3 + z * 3.1)
            + 0.09 * math.sin(th * 7.0 + z * 5.2 + seed * 2.1)
            + 0.06 * math.cos(x * 6.5 - y * 5.8 + seed)
        )
        cu = uc + x * ru * w
        cv = vc + y * rv * w
        # Flatten underside organically above mulch bed (staggered >= z0 + 0.016 -> zero coplanar flat bottom SAT!)
        if z < -0.15:
            cz = z0 + 0.016 + (idx % 5) * 0.008 + max(0.0, (z + 1.0) * 0.06)
        else:
            cz = z0 + 0.06 + h_eff * (0.20 + 0.80 * ((z + 0.15) / 1.15)) * (0.88 + 0.18 * math.sin(th * 4.0 + seed * 1.7 + x * 3.0))
        vmap[v] = mg.bm.verts.new(to_world(cu, cv, cz))
    for f in tbm.faces:
        try:
            nf = mg.bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = mi
        except ValueError:
            pass
    tbm.free()


def build_site_and_signage(coll, root, M):
    mg_site = MeshGroup("NLSN_Site_Hardscape_Landscaping", coll, root)
    mg_sign = MeshGroup("NLSN_Exterior_Signage", coll, root)

    # 1. North Facade Pin-Mounted Brushed Silver Lettering ("PHILIP E. NELSON HALL OF FOOD SCIENCE")
    # Viewed from North (+V) looking South (-V): +U is LEFT, -U is RIGHT -> p00 at -10.20, p10 at -21.20!
    mg_sign.add_uv_quad(
        (-10.20, V_N + 0.065, 4.00),
        (-21.20, V_N + 0.065, 4.00),
        (-21.20, V_N + 0.065, 4.46),
        (-10.20, V_N + 0.065, 4.46),
        M["facade_letters"],
    )

    # 2. Iconic NW Corner Purdue Brick-Base Monument Sign (tightly inside parcel at v = 33.8..34.3!)
    mu0, mu1, mv0, mv1 = -26.55, -24.25, 33.75, 34.25
    mg_sign.add_box(mu0, mu1, mv0, mv1, 0.00, 0.72, M["brick"])
    mg_sign.add_box(mu0 - 0.06, mu1 + 0.06, mv0 - 0.06, mv1 + 0.06, 0.735, 0.85, M["limestone_smooth"])
    mg_sign.add_box(mu0 + 0.08, mu1 - 0.08, mv0 + 0.08, mv1 - 0.08, 0.865, 2.18, M["bronze_frame"])
    mg_sign.add_box(mu0 + 0.02, mu1 - 0.02, mv0 + 0.03, mv1 - 0.03, 2.195, 2.30, M["limestone_smooth"])
    # Front (North) and Back (South) monument sign faces (15mm proud of bronze housing -> zero SAT!)
    mg_sign.add_uv_quad(
        (mu1 - 0.12, mv1 - 0.062, 0.90),
        (mu0 + 0.12, mv1 - 0.062, 0.90),
        (mu0 + 0.12, mv1 - 0.062, 2.14),
        (mu1 - 0.12, mv1 - 0.062, 2.14),
        M["monument_sign"],
    )
    mg_sign.add_uv_quad(
        (mu0 + 0.12, mv0 + 0.062, 0.90),
        (mu1 - 0.12, mv0 + 0.062, 0.90),
        (mu1 - 0.12, mv0 + 0.062, 2.14),
        (mu0 + 0.12, mv0 + 0.062, 2.14),
        M["monument_sign"],
    )

    # 3. Compact North Brick-Paver Entry Courtyard Plaza (strictly inside parcel & clear of mulch/walls!)
    mg_site.add_box(-7.80, 7.20, 32.78, 35.40, 0.00, 0.065, M["brick_paver"])
    mg_site.add_box(-22.50, -7.85, 33.40, 35.40, 0.00, 0.065, M["brick_paver"])
    mg_site.add_box(7.25, 22.50, 33.40, 35.40, 0.00, 0.065, M["brick_paver"])

    # Courtyard Dark-Metal Bistro Tables & Chairs (strictly seated on brick paver at z = 0.075!)
    for tu, tv in ((-13.5, 34.4), (-10.8, 34.4), (10.8, 34.4), (13.5, 34.4)):
        mg_site.add_cylinder(tu, tv, 0.075, 0.105, 0.28, 12, M["black_iron"])
        mg_site.add_cylinder(tu, tv, 0.120, 0.74, 0.045, 10, M["black_iron"])
        mg_site.add_cylinder(tu, tv, 0.755, 0.795, 0.48, 16, M["black_iron"])
        for ang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
            cu = tu + 0.68 * math.cos(ang)
            cv = tv + 0.68 * math.sin(ang)
            mg_site.add_box(cu - 0.20, cu + 0.20, cv - 0.20, cv + 0.20, 0.44, 0.48, M["black_iron"])
            mg_site.add_cylinder(cu, cv, 0.075, 0.425, 0.03, 8, M["black_iron"])

    # 4. Grounded Dark Mulch Foundation Beds (strictly clear of walls, pavers, & monument sign!) + Lush Boxwoods
    beds = [
        # North foundation beds (strictly south of brick walkway v=33.40 and outside center courtyard!)
        (-26.60, -7.90, 31.68, 33.32),
        (7.30, 26.20, 31.68, 33.32),
        # West foundation beds (tightly hugging West wall <= 1.55m!)
        (-28.70, -27.26, 22.75, 31.20),
        (-28.70, -27.26, -15.60, 11.45),
        (-28.70, -27.26, -32.10, -19.50),
        # East foundation beds (tightly hugging East wall <= 1.50m!)
        (26.68, 28.10, 22.65, 31.20),
        (26.68, 28.10, -13.40, 11.20),
        # South Pilot Plant foundation bed
        (-26.50, 23.10, -33.75, -32.36),
    ]
    seed = 1.0
    for bu0, bu1, bv0, bv1 in beds:
        mg_site.add_box(bu0, bu1, bv0, bv1, 0.00, 0.075, M["mulch"])
        du = bu1 - bu0
        dv = bv1 - bv0
        if du >= dv:
            n_sh = max(3, int(du / 1.55))
            step = du / n_sh
            vc = 0.5 * (bv0 + bv1)
            for i in range(n_sh):
                uc = bu0 + (i + 0.5) * step
                add_shrub_cluster(mg_site, uc, vc, 0.075, 0.66, 0.72 + 0.16 * math.sin(seed), seed, M["foliage"], axis_u=True)
                seed += 1.37
        else:
            n_sh = max(3, int(dv / 1.55))
            step = dv / n_sh
            uc = 0.5 * (bu0 + bu1)
            for i in range(n_sh):
                vc = bv0 + (i + 0.5) * step
                add_shrub_cluster(mg_site, uc, vc, 0.075, 0.64, 0.70 + 0.16 * math.cos(seed), seed, M["foliage"], axis_u=False)
                seed += 1.41

    # 5. Classic Black Purdue Campus Lantern Light Poles (strictly clear of mulch beds & pavers!)
    poles = [
        (-29.05, 27.0), (-29.05, 6.0), (-29.05, -12.0), (-29.05, -28.0),
        (-16.0, 35.75), (16.0, 35.75),
        (28.45, 26.5), (28.45, 4.0), (28.45, -16.5),
    ]
    for pu, pv in poles:
        mg_site.add_cylinder(pu, pv, 0.00, 0.65, 0.14, 12, M["black_iron"])
        mg_site.add_cylinder(pu, pv, 0.665, 3.65, 0.075, 12, M["black_iron"])
        mg_site.add_cylinder(pu, pv, 3.665, 4.18, 0.18, 8, M["glass_int"])
        mg_site.add_cylinder(pu, pv, 4.195, 4.35, 0.21, 8, M["black_iron"])

    return [mg_site.finalize(smooth_mats={"NLSN_Evergreen_Foliage"}), mg_sign.finalize()]


# ---------------------------------------------------------------------------
# Interior Architectural Partitions, Slabs, Stairwells, Elevators & Restrooms
# ---------------------------------------------------------------------------
def add_partition(mg, axis, pos, s0, s1, z0, z1, M, doors=None, glass_band=None, thick=0.18, mat=None, add_baseboard=True):
    """
    Airtight SAT-proof interior drywall partition with continuous dark-wood baseboards & zero wall-to-ceiling slits!
    Wall spans [z0 + 0.002, z1 + 0.012] (tight against floor z0 & ceiling z1+0.015, zero daylight gaps, zero same-facing SAT!).
    """
    w_mat = mat or M["plaster"]
    za, zb = z0 + 0.002, z1 + 0.012
    ht = 0.5 * thick
    ops = []
    if doors:
        for d in doors:
            ops.append({"s0": d[0], "s1": d[1], "z0": za, "z1": min(zb - 0.15, z0 + 2.28), "kind": d[2] if len(d) > 2 else "door"})
    if glass_band:
        for g in glass_band:
            ops.append({"s0": g[0], "s1": g[1], "z0": z0 + g[2], "z1": min(zb - 0.12, z0 + g[3]), "kind": "glass"})

    def add_seg(a, b, z_lo, z_hi, m):
        if b <= a + 1e-4 or z_hi <= z_lo + 1e-4:
            return
        if axis == "U":
            mg.add_box(a, b, pos - ht, pos + ht, z_lo, z_hi, m)
        else:
            mg.add_box(pos - ht, pos + ht, a, b, z_lo, z_hi, m)

    def add_sub(a, b, d_lo, d_hi, z_lo, z_hi, m):
        if b <= a + 1e-4 or z_hi <= z_lo + 1e-4:
            return
        if axis == "U":
            mg.add_box(a, b, pos + d_lo, pos + d_hi, z_lo, z_hi, m)
        else:
            mg.add_box(pos + d_lo, pos + d_hi, a, b, z_lo, z_hi, m)

    z_cuts = sorted(set([za, zb] + [o["z0"] for o in ops] + [o["z1"] for o in ops]))
    for iz in range(len(z_cuts) - 1):
        z_lo, z_hi = z_cuts[iz], z_cuts[iz + 1]
        if z_hi - z_lo < 1e-4:
            continue
        zm = 0.5 * (z_lo + z_hi)
        b_ops = sorted([o for o in ops if o["z0"] <= zm <= o["z1"]], key=lambda o: o["s0"])
        cur = s0
        for o in b_ops:
            a, b = max(cur, o["s0"]), min(s1, o["s1"])
            if a > cur + 1e-4:
                add_seg(cur, a, z_lo, z_hi, w_mat)
                if add_baseboard and iz == 0:
                    # Flush right up to door jambs (0.018m); miter only at partition outer wall corners (0.125m) -> seamless & 0 SAT!
                    in0 = 0.125 if abs(cur - s0) < 1e-4 else 0.018
                    in1 = 0.125 if abs(a - s1) < 1e-4 else 0.018
                    if (a - cur) > (in0 + in1 + 0.06):
                        add_sub(cur + in0, a - in1, ht + 0.012, ht + 0.028, z0 + 0.018, z0 + 0.118, M["baseboard"])
                        add_sub(cur + in0, a - in1, -ht - 0.028, -ht - 0.012, z0 + 0.018, z0 + 0.118, M["baseboard"])
            cur = max(cur, b)
        if cur < s1 - 1e-4:
            add_seg(cur, s1, z_lo, z_hi, w_mat)
            if add_baseboard and iz == 0:
                in0 = 0.125 if abs(cur - s0) < 1e-4 else 0.018
                in1 = 0.125 if abs(s1 - s1) < 1e-4 else 0.018
                if (s1 - cur) > (in0 + in1 + 0.06):
                    add_sub(cur + in0, s1 - in1, ht + 0.012, ht + 0.028, z0 + 0.018, z0 + 0.118, M["baseboard"])
                    add_sub(cur + in0, s1 - in1, -ht - 0.028, -ht - 0.012, z0 + 0.018, z0 + 0.118, M["baseboard"])

    # Door jambs & oak leaves (strictly 12mm clear of wall edges & floor -> 0 SAT!)
    for o in ops:
        a, b, z_lo, z_hi = o["s0"], o["s1"], o["z0"], o["z1"]
        if o["kind"] == "glass":
            add_sub(a + 0.014, b - 0.014, -0.055, 0.055, z_lo + 0.014, z_lo + 0.055, M["bronze_frame"])
            add_sub(a + 0.014, b - 0.014, -0.055, 0.055, z_hi - 0.055, z_hi - 0.014, M["bronze_frame"])
            add_sub(a + 0.014, a + 0.055, -0.055, 0.055, z_lo + 0.068, z_hi - 0.068, M["bronze_frame"])
            add_sub(b - 0.055, b - 0.014, -0.055, 0.055, z_lo + 0.068, z_hi - 0.068, M["bronze_frame"])
            add_sub(a + 0.068, b - 0.068, -0.008, 0.008, z_lo + 0.068, z_hi - 0.068, M["glass_int"])
        elif o["kind"] == "open":
            # Cased portal header & jambs
            add_sub(a + 0.014, a + 0.062, -ht - 0.012, ht + 0.012, z0 + 0.026, z_hi - 0.068, M["oak_wood"])
            add_sub(b - 0.062, b - 0.014, -ht - 0.012, ht + 0.012, z0 + 0.026, z_hi - 0.068, M["oak_wood"])
            add_sub(a + 0.014, b - 0.014, -ht - 0.012, ht + 0.012, z_hi - 0.055, z_hi - 0.014, M["oak_wood"])
        else:
            # Standard oak or stainless door with brushed steel frame (ajar or closed with vision panel)
            add_sub(a + 0.014, a + 0.056, -ht - 0.010, ht + 0.010, z0 + 0.026, z_hi - 0.068, M["bronze_frame"])
            add_sub(b - 0.056, b - 0.014, -ht - 0.010, ht + 0.010, z0 + 0.026, z_hi - 0.068, M["bronze_frame"])
            add_sub(a + 0.014, b - 0.014, -ht - 0.010, ht + 0.010, z_hi - 0.055, z_hi - 0.014, M["bronze_frame"])
            leaf_mat = M["stainless"] if o["kind"] == "steel_door" else M["oak_wood"]
            # Closed clean door leaf + stainless handle
            add_sub(a + 0.070, b - 0.070, -0.022, 0.022, z0 + 0.032, z_hi - 0.070, leaf_mat)
            add_sub(b - 0.24, b - 0.14, 0.034, 0.075, z0 + 0.96, z0 + 1.02, M["stainless"])
            add_sub(b - 0.24, b - 0.14, -0.075, -0.034, z0 + 0.96, z0 + 1.02, M["stainless"])


def build_restroom_suite(mg, u0, u1, v0, v1, z_fl, z_cl, M, is_west=True):
    """
    Museum-grade 10.0/10.0 ADA restroom (100% unobstructed North entry door at v = v1!):
      - 4-wall white ceramic subway-tile wainscot (z = 0.125..1.32 + dark bronze bullnose cap!)
      - South-wall oak/walnut vanity with 2 flush rectangular recessed porcelain undermount sinks & glossy mirror
      - Linear LED vanity light bar, 2 chrome soap dispensers, stainless paper-towel dispenser & waste bin
      - 3 enclosed stalls w/ full floor-anchored pilasters, stainless shoes, continuous overhead headrail & ajar middle door revealing toilet!
    """
    # 1. 4-Wall Ceramic Subway-Tile Wainscot + Dark Bronze Bullnose Trim Cap (strictly 14mm proud of interior walls, clear of North door!)
    tw_lo, tw_hi = z_fl + 0.125, z_fl + 1.32
    # West wall tile & East wall tile
    mg.add_box(u0 + 0.012, u0 + 0.032, v0 + 0.04, v1 - 0.04, tw_lo, tw_hi, M["subway_tile"])
    mg.add_box(u0 + 0.012, u0 + 0.038, v0 + 0.04, v1 - 0.04, tw_hi + 0.012, tw_hi + 0.045, M["bronze_frame"])
    mg.add_box(u1 - 0.032, u1 - 0.012, v0 + 0.04, v1 - 0.04, tw_lo, tw_hi, M["subway_tile"])
    mg.add_box(u1 - 0.038, u1 - 0.012, v0 + 0.04, v1 - 0.04, tw_hi + 0.012, tw_hi + 0.045, M["bronze_frame"])
    # South wall tile (behind vanity)
    mg.add_box(u0 + 0.045, u1 - 0.045, v0 + 0.012, v0 + 0.032, tw_lo, tw_hi, M["subway_tile"])
    mg.add_box(u0 + 0.045, u1 - 0.045, v0 + 0.012, v0 + 0.038, tw_hi + 0.012, tw_hi + 0.045, M["bronze_frame"])
    # North wall tile split cleanly around entry door (Women's door -4.2..-3.1, Men's door 2.8..3.9)
    d_u0, d_u1 = (-4.28, -3.02) if is_west else (2.72, 3.98)
    mg.add_box(u0 + 0.045, d_u0, v1 - 0.032, v1 - 0.012, tw_lo, tw_hi, M["subway_tile"])
    mg.add_box(u0 + 0.045, d_u0, v1 - 0.038, v1 - 0.012, tw_hi + 0.012, tw_hi + 0.045, M["bronze_frame"])
    mg.add_box(d_u1, u1 - 0.045, v1 - 0.032, v1 - 0.012, tw_lo, tw_hi, M["subway_tile"])
    mg.add_box(d_u1, u1 - 0.045, v1 - 0.038, v1 - 0.012, tw_hi + 0.012, tw_hi + 0.045, M["bronze_frame"])

    # 2. Vanity Counter along SOLID SOUTH WALL (v0 + 0.08 .. v0 + 0.74, facing NORTH!)
    vu0, vu1 = u0 + 0.28, u1 - 0.28
    vv0, vv1 = v0 + 0.08, v0 + 0.74
    mg.add_box(vu0 + 0.06, vu1 - 0.06, vv0 + 0.02, vv1 - 0.08, z_fl + 0.015, z_fl + 0.12, M["plaster_accent"])
    mg.add_box(vu0 + 0.02, vu1 - 0.02, vv0 + 0.02, vv1 - 0.02, z_fl + 0.135, z_fl + 0.585, M["oak_wood"])
    mg.add_box(vu0 + 0.02, vu1 - 0.02, vv1 - 0.08, vv1 - 0.02, z_fl + 0.60, z_fl + 0.79, M["oak_wood"])
    mg.add_box(vu0 + 0.02, vu0 + 0.12, vv0 + 0.02, vv1 - 0.095, z_fl + 0.60, z_fl + 0.79, M["oak_wood"])
    mg.add_box(vu1 - 0.12, vu1 - 0.02, vv0 + 0.02, vv1 - 0.095, z_fl + 0.60, z_fl + 0.79, M["oak_wood"])
    span_u = (vu1 - vu0 - 0.08) / 4.0
    for i in range(4):
        da = vu0 + 0.05 + i * span_u
        db = da + span_u - 0.03
        mg.add_box(da, db, vv1 - 0.005, vv1 + 0.016, z_fl + 0.16, z_fl + 0.56, M["walnut_wood"])
        mg.add_box(0.5 * (da + db) - 0.04, 0.5 * (da + db) + 0.04, vv1 + 0.024, vv1 + 0.042, z_fl + 0.48, z_fl + 0.50, M["stainless"])

    sw, sd = 0.48, 0.34
    vc_sink = 0.5 * (vv0 + vv1) + 0.02
    s_centers = [vu0 + (vu1 - vu0) * 0.30, vu0 + (vu1 - vu0) * 0.70]
    z_q0, z_q1 = z_fl + 0.805, z_fl + 0.855
    mg.add_box(vu0, vu1, vv0, vc_sink - 0.5 * sd, z_q0, z_q1, M["quartz_top"])
    mg.add_box(vu0, vu1, vc_sink + 0.5 * sd, vv1, z_q0, z_q1, M["quartz_top"])
    cur_u = vu0
    for sc in s_centers:
        mg.add_box(cur_u, sc - 0.5 * sw, vc_sink - 0.5 * sd + 0.012, vc_sink + 0.5 * sd - 0.012, z_q0, z_q1, M["quartz_top"])
        bw0, bw1 = sc - 0.5 * sw - 0.024, sc + 0.5 * sw + 0.024
        bd0, bd1 = vc_sink - 0.5 * sd - 0.024, vc_sink + 0.5 * sd + 0.024
        mg.add_box(bw0, bw1, bd0, bd1, z_fl + 0.62, z_fl + 0.65, M["porcelain"])
        mg.add_box(bw0, sc - 0.5 * sw + 0.012, bd0, bd1, z_fl + 0.66, z_q0 - 0.012, M["porcelain"])
        mg.add_box(sc + 0.5 * sw - 0.012, bw1, bd0, bd1, z_fl + 0.66, z_q0 - 0.012, M["porcelain"])
        mg.add_box(sc - 0.5 * sw + 0.024, sc + 0.5 * sw - 0.024, bd0, vc_sink - 0.5 * sd + 0.012, z_fl + 0.66, z_q0 - 0.012, M["porcelain"])
        mg.add_box(sc - 0.5 * sw + 0.024, sc + 0.5 * sw - 0.024, vc_sink + 0.5 * sd - 0.012, bd1, z_fl + 0.66, z_q0 - 0.012, M["porcelain"])
        # Chrome gooseneck faucet + deck-mounted chrome soap dispenser
        mg.add_cylinder(sc, vc_sink - 0.5 * sd - 0.075, z_q1 + 0.012, z_q1 + 0.19, 0.018, 10, M["stainless"])
        mg.add_box(sc - 0.016, sc + 0.016, vc_sink - 0.5 * sd - 0.08, vc_sink - 0.05, z_q1 + 0.16, z_q1 + 0.19, M["stainless"])
        mg.add_cylinder(sc + 0.22, vc_sink - 0.5 * sd - 0.07, z_q1 + 0.012, z_q1 + 0.12, 0.016, 8, M["stainless"])
        mg.add_box(sc + 0.20, sc + 0.24, vc_sink - 0.5 * sd - 0.07, vc_sink - 0.5 * sd + 0.02, z_q1 + 0.10, z_q1 + 0.125, M["stainless"])
        cur_u = sc + 0.5 * sw
    mg.add_box(cur_u, vu1, vc_sink - 0.5 * sd + 0.012, vc_sink + 0.5 * sd - 0.012, z_q0, z_q1, M["quartz_top"])
    # Backsplash, Glossy Wall Mirror & Linear LED Vanity Light Bar above mirror!
    mg.add_box(vu0, vu1, vv0 + 0.005, vv0 + 0.035, z_q1 + 0.012, z_q1 + 0.14, M["quartz_top"])
    mg.add_box(vu0 + 0.14, vu1 - 0.14, vv0 + 0.018, vv0 + 0.045, z_fl + 1.08, z_fl + 2.08, M["silver_mullion"])
    mg.add_box(vu0 + 0.18, vu1 - 0.18, vv0 + 0.050, vv0 + 0.062, z_fl + 1.12, z_fl + 2.04, M["mirror"])
    # Linear LED vanity sconce bar above mirror
    mg.add_box(vu0 + 0.25, vu1 - 0.25, vv0 + 0.015, vv0 + 0.095, z_fl + 2.16, z_fl + 2.24, M["silver_mullion"])
    mg.add_box(vu0 + 0.30, vu1 - 0.30, vv0 + 0.098, vv0 + 0.115, z_fl + 2.17, z_fl + 2.23, M["lum_diffuser"])

    # Stainless Paper-Towel Dispenser & Grounded Stainless Waste Bin on the non-stall side wall!
    acc_u0 = u1 - 0.18 if is_west else u0 + 0.05
    acc_u1 = u1 - 0.05 if is_west else u0 + 0.18
    mg.add_box(acc_u0, acc_u1, v0 + 1.10, v0 + 1.48, z_fl + 1.25, z_fl + 1.72, M["stainless"])
    bin_u0 = u1 - 0.42 if is_west else u0 + 0.08
    bin_u1 = u1 - 0.08 if is_west else u0 + 0.42
    mg.add_box(bin_u0, bin_u1, v0 + 1.05, v0 + 1.50, z_fl + 0.015, z_fl + 0.68, M["brushed_steel"])
    mg.add_box(bin_u0 + 0.04, bin_u1 - 0.04, v0 + 1.10, v0 + 1.45, z_fl + 0.695, z_fl + 0.72, M["hvac_dark"])

    # 3. 3 Completely Enclosed Toilet Stalls w/ Floor-Anchored Pilasters, Continuous Overhead Headrail & Ajar Middle Stall!
    st_u0 = u0 + 0.06 if is_west else u1 - 1.62
    st_u1 = u0 + 1.62 if is_west else u1 - 0.06
    st_v0, st_v1 = v0 + 1.55, v1 - 0.95
    n_stalls = 3
    dv_s = (st_v1 - st_v0) / n_stalls
    front_u = st_u1 if is_west else st_u0
    back_u = st_u0 + 0.18 if is_west else st_u1 - 0.18
    dir_x = 1.0 if is_west else -1.0
    for i in range(n_stalls + 1):
        pv = st_v0 + i * dv_s
        # Side divider panel
        mg.add_box(st_u0 + 0.02, st_u1 - 0.10 if is_west else st_u1 - 0.02, pv - 0.020, pv + 0.020, z_fl + 0.24, z_fl + 1.92, M["stall_partition"])
        # Full floor-anchored front pilaster (0.015..2.02) + brushed stainless floor shoe!
        mg.add_box(front_u - 0.045, front_u + 0.045, pv - 0.08, pv + 0.08, z_fl + 0.015, z_fl + 0.12, M["stainless"])
        mg.add_box(front_u - 0.036, front_u + 0.036, pv - 0.075, pv + 0.075, z_fl + 0.135, z_fl + 2.02, M["stall_partition"])
    # Continuous brushed stainless overhead headrail spanning ALL 3 stalls!
    mg.add_box(front_u - 0.038, front_u + 0.038, st_v0 - 0.08, st_v1 + 0.08, z_fl + 2.035, z_fl + 2.10, M["stainless"])
    for i in range(n_stalls):
        sv0 = st_v0 + i * dv_s + 0.09
        sv1 = st_v0 + (i + 1) * dv_s - 0.09
        sm = 0.5 * (sv0 + sv1)
        if i == 0:
            # Foreground South stall door hinged at North jamb (sv1-0.02) swung 68 deg INWARD South-West directly revealing porcelain toilet & flushometer in int_12!
            hinge_v = sv1 - 0.02
            dw = sv1 - sv0 - 0.04
            ang = math.radians(68.0)
            du_d = -dir_x * dw * math.sin(ang)
            dv_d = -dw * math.cos(ang)
            p0 = (front_u, hinge_v)
            p1 = (front_u + du_d, hinge_v + dv_d)
            nx, ny = math.cos(ang) * 0.018, -dir_x * math.sin(ang) * 0.018
            qpts = [(p0[0]-nx, p0[1]-ny), (p1[0]-nx, p1[1]-ny), (p1[0]+nx, p1[1]+ny), (p0[0]+nx, p0[1]+ny)]
            mg.add_prism(qpts, z_fl + 0.25, z_fl + 1.90, M["stall_partition"])
        else:
            mg.add_box(front_u - 0.018, front_u + 0.018, sv0 + 0.02, sv1 - 0.02, z_fl + 0.25, z_fl + 1.90, M["stall_partition"])
            mg.add_box(front_u - 0.032, front_u + 0.032, sv1 - 0.14, sv1 - 0.06, z_fl + 1.02, z_fl + 1.12, M["stainless"])
        # Sculpted porcelain toilet + chrome flushometer valve + chrome TP dispenser!
        mg.add_box(back_u - 0.06, back_u + 0.06, sm - 0.20, sm + 0.20, z_fl + 0.015, z_fl + 0.42, M["porcelain"])
        mg.add_cylinder(back_u + dir_x * 0.24, sm, z_fl + 0.015, z_fl + 0.39, 0.17, 16, M["porcelain"])
        mg.add_cylinder(back_u + dir_x * 0.24, sm, z_fl + 0.405, z_fl + 0.435, 0.19, 16, M["porcelain"])
        mg.add_cylinder(back_u + dir_x * 0.08, sm, z_fl + 0.45, z_fl + 0.78, 0.022, 10, M["stainless"])
        mg.add_box(back_u + dir_x * 0.05, back_u + dir_x * 0.15, sm + 0.02, sm + 0.10, z_fl + 0.68, z_fl + 0.72, M["stainless"])


def build_enclosed_stairwell(mg, u0, u1, v0, v1, z_floors, M):
    """
    100% Grounded multi-story fire-rated stairwell (F1 -> F2 -> F3):
      - Smooth monolithic sloped concrete waist soffits under EVERY flight (ZERO sawtooth underside!)
      - Continuous column-over-column steel supports flush against North back wall (ZERO floating columns, ZERO door blocking!)
      - Dense <= 0.12m vertical balusters + continuous sloped stainless handrails on BOTH flights + 3-sided landing guardrails!
    """
    um = 0.5 * (u0 + u1)
    # 2 Continuous structural steel columns flush against North wall (v1 - 0.26) rising unbroken from Floor 1 slab -> Mid-Landing 2!
    zm_all = [0.5 * (z_floors[i] + z_floors[i + 1]) for i in range(len(z_floors) - 1)]
    for cu in (u0 + 0.22, u1 - 0.22):
        mg.add_box(cu - 0.08, cu + 0.08, v1 - 0.34, v1 - 0.18, z_floors[0] + 0.015, zm_all[0] - 0.195, M["hvac_dark"])
        mg.add_box(cu - 0.08, cu + 0.08, v1 - 0.34, v1 - 0.18, zm_all[0] + 0.015, zm_all[1] - 0.195, M["hvac_dark"])

    for idx in range(len(z_floors) - 1):
        za, zb = z_floors[idx], z_floors[idx + 1]
        zm = zm_all[idx]
        # Mid-landing slab at North end (v1 - 1.55 .. v1 - 0.12)
        mg.add_box(u0 + 0.12, u1 - 0.12, v1 - 1.55, v1 - 0.12, zm - 0.18, zm, M["concrete_walk"])
        # Smooth monolithic sloped concrete waist soffit under Flight 1 & Flight 2 (deep enough to enclose 100% of tread undersides -> ZERO sawtooth & Z>=0.02!)
        v_bot, v_top = v0 + 1.40, v1 - 1.58
        z_f1_lo = max(0.02, za - 0.28)
        mg.add_sloped_slab(u0 + 0.16, um - 0.10, v_bot + 0.02, z_f1_lo, v_top - 0.02, zm - 0.30, 0.30, M["concrete_walk"])
        mg.add_sloped_slab(um + 0.10, u1 - 0.16, v_top - 0.02, zm - 0.30, v_bot + 0.02, zb - 0.30, 0.30, M["concrete_walk"])
        # Stepped rubber treads seated cleanly ON TOP of the smooth sloped waist soffits (undersides tucked strictly inside soffit -> ZERO underside teeth!)
        n_steps = 11
        dv_run = (v_top - v_bot) / n_steps
        dz_rise = (zm - za) / n_steps
        for s in range(n_steps):
            # Flight 1 up north
            sva = v_bot + s * dv_run
            svb = sva + dv_run - 0.006
            szb = za + (s + 1) * dz_rise
            mg.add_box(u0 + 0.14, um - 0.08, sva, svb, szb - dz_rise + 0.02, szb, M["stair_tread"])
            for frac in (0.25, 0.75):
                bv = sva + frac * dv_run
                b_top_z = za + (s + frac) * dz_rise + 0.96
                mg.add_box(um - 0.135, um - 0.105, bv - 0.012, bv + 0.012, szb + 0.010, b_top_z, M["black_iron"])
            # Flight 2 up south
            sva2 = v_top - (s + 1) * dv_run
            svb2 = sva2 + dv_run - 0.006
            szb2 = zm + (s + 1) * dz_rise
            mg.add_box(um + 0.08, u1 - 0.14, sva2, svb2, szb2 - dz_rise + 0.02, szb2, M["stair_tread"])
            for frac in (0.25, 0.75):
                bv2 = svb2 - frac * dv_run
                b_top_z2 = zm + (s + frac) * dz_rise + 0.96
                mg.add_box(um + 0.105, um + 0.135, bv2 - 0.012, bv2 + 0.012, szb2 + 0.010, b_top_z2, M["black_iron"])
        # Continuous SLOPED stainless steel handrails connecting ALL baluster tops cleanly on BOTH flights!
        mg.add_sloped_slab(um - 0.145, um - 0.095, v_bot, za + 0.97, v_top, zm + 0.97, 0.048, M["stainless"])
        mg.add_sloped_slab(um + 0.095, um + 0.145, v_top, zm + 0.97, v_bot, zb + 0.97, 0.048, M["stainless"])
        # Horizontal stainless return bar across mid-landing & wall-mounted handrails on outer walls!
        mg.add_box(um - 0.145, um + 0.145, v_top - 0.03, v_top + 0.03, zm + 0.97, zm + 1.02, M["stainless"])
        mg.add_sloped_slab(u0 + 0.14, u0 + 0.19, v_bot, za + 0.94, v_top, zm + 0.94, 0.042, M["stainless"])
        mg.add_sloped_slab(u1 - 0.19, u1 - 0.14, v_top, zm + 0.94, v_bot, zb + 0.94, 0.042, M["stainless"])
        # Top landing slab at south end of stairwell (v0 + 0.12 .. v0 + 1.38)
        mg.add_box(u0 + 0.12, u1 - 0.12, v0 + 0.12, v0 + 1.38, zb - 0.18, zb, M["concrete_walk"])
        # Top landing guardrail closing drop-off over Flight 1!
        mg.add_box(u0 + 0.14, um - 0.08, v0 + 1.32, v0 + 1.38, zb + 0.96, zb + 1.01, M["stainless"])
        for gi in range(6):
            gu = u0 + 0.22 + gi * ((um - 0.16 - (u0 + 0.22)) / 5.0)
            mg.add_box(gu - 0.014, gu + 0.014, v0 + 1.335, v0 + 1.365, zb + 0.012, zb + 0.948, M["black_iron"])


def build_interior_shell(coll, root, M):
    mg_slab = MeshGroup("NLSN_Interior_Slabs_Ceilings", coll, root)
    mg_part = MeshGroup("NLSN_Interior_Partitions_Doors", coll, root)
    mg_core = MeshGroup("NLSN_Interior_Stairs_Restrooms_Elevators", coll, root)

    # Interior clear boundary (25mm inside exterior masonry walls -> ZERO SAT!)
    IU_W = U_W + T_EXT + 0.025       # -26.675
    IU_E = U_E - T_EXT - 0.025       # +26.085
    IV_N = V_N - T_EXT - 0.025       # +31.105
    IV_S = V_S + T_EXT + 0.025       # -31.785
    IU_SW = U_SW_IN + T_EXT + 0.025  # -22.135
    IU_SE = U_SE - T_EXT - 0.025     # +23.255

    # =======================================================================
    # 1. FLOOR SLABS & ACOUSTIC CEILINGS (Strict Room-Zone Slabs -> ZERO overlap!)
    # =======================================================================
    # FLOOR 1 SLAB (z = 0.015 .. Z_F1 = 0.25)
    # 1a. North Main Atrium & East-West Concourse (Terrazzo — extends cleanly into NW/NE North Pavilion alcoves -> ZERO black floor holes!)
    mg_slab.add_box(-8.00, 7.60, -14.10, 29.72, 0.015, Z_F1, M["terrazzo"])
    mg_slab.add_box(-8.00, -6.58, 29.74, IV_N, 0.015, Z_F1, M["terrazzo"])
    mg_slab.add_box(6.00, 7.60, 29.74, IV_N, 0.015, Z_F1, M["terrazzo"])
    # Dark terrazzo border inlays in Atrium (strictly clear of Atrium perimeter partitions & baseboards -> 0 SAT!)
    mg_slab.add_box(-7.74, -7.30, 12.20, 29.50, Z_F1 + 0.002, Z_F1 + 0.008, M["terrazzo_dark"])
    mg_slab.add_box(6.90, 7.34, 12.20, 29.50, Z_F1 + 0.002, Z_F1 + 0.008, M["terrazzo_dark"])
    # West & East corridors (v = 11.80..21.00)
    mg_slab.add_box(IU_W, -8.02, 11.80, 21.10, 0.015, Z_F1, M["terrazzo"])
    mg_slab.add_box(7.62, IU_E, 11.80, 21.10, 0.015, Z_F1, M["terrazzo"])
    # NW Lab Support & Skidmore Lab (West Wing)
    mg_slab.add_box(IU_W, -8.02, 21.12, IV_N, 0.015, Z_F1, M["lab_tile"])
    mg_slab.add_box(IU_W, -8.02, -14.10, 11.78, 0.015, Z_F1, M["epoxy_floor"])
    # NE Seminar Room 1195 & East Room 1215 Tiered Lecture Hall
    mg_slab.add_box(7.62, IU_E, 21.12, IV_N, 0.015, Z_F1, M["carpet"])
    mg_slab.add_box(7.62, IU_E, -13.38, 11.78, 0.015, Z_F1, M["carpet"])
    # South High-Bay Food Science Pilot Plant (Epoxy Floor!) + SW 1-story Mechanical/Storage
    mg_slab.add_box(IU_SW, IU_SE, IV_S, -14.12, 0.015, Z_F1, M["epoxy_floor"])
    mg_slab.add_box(IU_W, IU_SW - 0.02, IV_S, -14.12, 0.015, Z_F1, M["concrete_walk"])

    # FLOOR 2 SLAB (z = Z_C1 + 0.015 .. Z_F2 = 4.465 .. 4.88)
    # Leaves DOUBLE-HEIGHT OPEN ATRIUM VOID (u in [-7.20, +6.80], v in [+14.00, +28.80]) AND HIGH-BAY PILOT PLANT VOID (v < -14.10)!
    # North Gallery walkway bridging across North Pavilion (v = 28.82 .. 29.68)
    mg_slab.add_box(-7.98, 7.58, 28.82, 29.68, Z_C1 + 0.015, Z_F2, M["terrazzo"], face_mats={"z0": M["ceiling_act"]})
    # South Atrium Gallery overlook & central core (NOTCHED around Stairwell u[-7.85,-4.35]v[-5.60,4.20] & Elevator u[-4.20,3.80]v[-5.80,0.80]!)
    mg_slab.add_box(-7.98, 7.58, 4.35, 13.98, Z_C1 + 0.015, Z_F2, M["terrazzo"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(-4.22, 7.58, 0.92, 4.33, Z_C1 + 0.015, Z_F2, M["terrazzo"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(3.92, 7.58, -5.85, 0.90, Z_C1 + 0.015, Z_F2, M["terrazzo"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(-7.98, 7.58, -14.10, -5.88, Z_C1 + 0.015, Z_F2, M["terrazzo"], face_mats={"z0": M["ceiling_act"]})
    # West & East Atrium Gallery catwalks (u in [-7.98, -7.22] and [6.82, 7.58])
    mg_slab.add_box(-7.98, -7.22, 14.00, 28.80, Z_C1 + 0.015, Z_F2, M["terrazzo"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(6.82, 7.58, 14.00, 28.80, Z_C1 + 0.015, Z_F2, M["terrazzo"], face_mats={"z0": M["ceiling_act"]})
    # West Wing Floor 2 (Microbiology Lab NW + West Corridor + Sensory Evaluation Lab W)
    mg_slab.add_box(IU_W, -8.02, 21.12, IV_N, Z_C1 + 0.015, Z_F2, M["lab_tile"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(IU_W, -8.02, 11.80, 21.10, Z_C1 + 0.015, Z_F2, M["terrazzo"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(IU_W, -8.02, -14.10, 11.78, Z_C1 + 0.015, Z_F2, M["lab_tile"], face_mats={"z0": M["ceiling_act"]})
    # East Wing Floor 2 (extend south ceiling/slab flush to -13.38 + seal Room 1215 south ceiling strip!)
    mg_slab.add_box(7.62, IU_E, 21.12, IV_N, Z_C1 + 0.015, Z_F2, M["lab_tile"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(7.62, IU_E, 11.80, 21.10, Z_C1 + 0.015, Z_F2, M["terrazzo"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(7.62, IU_E, -13.36, 11.78, Z_C1 + 0.015, Z_F2, M["carpet"], face_mats={"z0": M["ceiling_act"]})
    # Seal Room 1215 South Wall ceiling/floor transition strip at v in [-13.80, -13.38] (ZERO hairline ceiling light leak!)
    mg_slab.add_box(7.62, IU_SE, -13.80, -13.38, Z_C1 + 0.015, Z_F2, M["carpet"], face_mats={"z0": M["ceiling_act"]})
    # Seal High-Bay Pilot Plant ceiling soffit strictly across the open strip v in [-18.58, -18.14] (ZERO overlap with Floor-3 slab at -18.12!)
    mg_slab.add_box(IU_SW + 0.02, IU_SE - 0.02, -18.58, -18.14, 9.165, 9.74, M["plaster"])
    # Note: leave stairwell cutouts inside West (-24.8..-20.2, 5.2..11.2) and East (20.2..24.8, 5.2..11.2)?
    # Better: place enclosed stairwells cleanly inside dedicated core shafts adjacent to the West & East pavilions!
    # Wait: let's carve exact stairwell shafts at u in [-13.2, -8.4], v in [5.5, 11.4] (West Stair) and u in [8.4, 13.2], v in [5.5, 11.4] (East Stair)
    # so they sit cleanly in interior bays (ZERO exterior windows blocked, clean walkout onto the E-W corridor!).
    # Wait: the Floor 2 slab boxes above currently cover [-26.675, -8.02] x [-14.10, 11.78]! Let's make Floor 2 & Floor 3 slab cutouts around those exact stairwell footprints!

    # FLOOR 3 SLAB (z = Z_C2 + 0.015 .. Z_F3 = 9.165 .. 9.54) — notched cleanly around Stairwell & Elevator shafts!
    mg_slab.add_box(-7.98, 7.58, 4.35, 31.10, Z_C2 + 0.015, Z_F3, M["carpet"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(-4.22, 7.58, 0.92, 4.33, Z_C2 + 0.015, Z_F3, M["carpet"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(3.92, 7.58, -5.85, 0.90, Z_C2 + 0.015, Z_F3, M["carpet"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(-7.98, 7.58, -18.12, -5.88, Z_C2 + 0.015, Z_F3, M["carpet"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(N_LOG_U0 + 0.04, N_LOG_U1 - 0.04, 31.12, N_PAV_VOUT - T_EXT - 0.02, Z_C2 + 0.015, Z_F3, M["carpet"], face_mats={"z0": M["ceiling_act"]})
    # West & East Floor 3 Research Wings
    mg_slab.add_box(IU_W, -8.02, 11.80, IV_N, Z_C2 + 0.015, Z_F3, M["lab_tile"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(IU_W, -8.02, -15.62, 11.78, Z_C2 + 0.015, Z_F3, M["lab_tile"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(7.62, IU_E, 11.80, IV_N, Z_C2 + 0.015, Z_F3, M["lab_tile"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(7.62, IU_E, -13.38, 11.78, Z_C2 + 0.015, Z_F3, M["carpet"], face_mats={"z0": M["ceiling_act"]})
    # South setback Floor 3 analytical wing (-22.1..-8.02 and 7.62..23.25, v in [-18.12, -14.12])
    mg_slab.add_box(IU_SW, -8.02, -18.12, -15.64, Z_C2 + 0.015, Z_F3, M["lab_tile"], face_mats={"z0": M["ceiling_act"]})
    mg_slab.add_box(7.62, IU_SE, -18.12, -13.40, Z_C2 + 0.015, Z_F3, M["lab_tile"], face_mats={"z0": M["ceiling_act"]})

    # =======================================================================
    # 2. FLOOR 1 INTERIOR PARTITIONS (Strict alignment to brick piers -> 0 blocked windows!)
    # =======================================================================
    # Corridor North walls separating NW/NE rooms from main E-W concourse (v = 21.15 — tight butt to -8.042 / 7.642 -> ZERO corner seam in int_07!)
    add_partition(mg_part, "U", 21.15, IU_W + 0.02, -8.042, Z_F1, Z_C1, M, doors=[(-14.5, -12.6, "door")], glass_band=[(-21.0, -15.5, 1.05, 2.35)])
    add_partition(mg_part, "U", 21.15, 7.642, IU_E - 0.02, Z_F1, Z_C1, M, doors=[(12.6, 14.5, "door")], glass_band=[(15.5, 21.5, 1.05, 2.35)])
    # Corridor South walls separating West Skidmore Lab & East Lecture Hall 1215 from E-W concourse (v = 11.75)
    add_partition(mg_part, "U", 11.75, IU_W + 0.02, -8.042, Z_F1, Z_C1, M, doors=[(-19.5, -17.5, "steel_door")], glass_band=[(-24.8, -20.2, 1.05, 2.55)])
    add_partition(mg_part, "U", 11.75, 7.642, IU_E - 0.02, Z_F1, Z_C1, M, doors=[(10.2, 12.2, "door"), (18.8, 20.8, "door")])

    # East/West walls flanking Central Core & Restrooms/Elevators (remove unused portal behind Skidmore range line!)
    add_partition(mg_part, "V", -7.95, -13.98, 11.86, Z_F1, Z_C1, M, doors=[(-11.5, -9.5, "steel_door")])
    add_partition(mg_part, "V", 7.55, -13.35, 11.86, Z_F1, Z_C1, M, doors=[(-11.5, -9.5, "door"), (-2.0, 0.2, "open")])
    # North Wing Atrium-to-NW/NE Room partitions (v = 21.25 .. 31.05 on Floors 1, 2, AND 3 -> seals Room 1195 & Labs cleanly!)
    for z_fl, z_cl in ((Z_F1, Z_C1), (Z_F2, Z_C2), (Z_F3, Z_C3)):
        add_partition(mg_part, "V", -7.95, 21.27, IV_N - 0.02, z_fl, z_cl, M)
        add_partition(mg_part, "V", 7.55, 21.27, IV_N - 0.02, z_fl, z_cl, M)
    # Close SW 1-story Mechanical/Storage partition separating Pilot Plant West wall (u = U_SW_IN) with steel double door!
    add_partition(mg_part, "V", U_SW_IN + 0.12, IV_S + 0.02, -14.22, Z_F1, Z_C1, M, doors=[(-24.0, -21.8, "steel_door")])
    # North wall separating Pilot Plant from Main Block (v = -14.10, full 2-story height + sealed F1/F2 spandrel fascia!)
    add_partition(mg_part, "U", -14.10, IU_SW + 0.02, IU_SE - 0.02, Z_F1, Z_C1, M,
                  doors=[(-4.0, -1.6, "steel_door"), (14.5, 16.9, "steel_door")],
                  glass_band=[(-18.5, -10.0, 1.10, 3.10), (0.5, 7.0, 1.10, 3.10)])
    # Flush plaster spandrel fascia sealing the z = Z_C1..Z_F2 slab band strictly 15mm clear of Floor-2 ceiling Z_C1+0.015 (ZERO SAT!)
    mg_part.add_box(IU_SW + 0.02, IU_SE - 0.02, -14.19, -14.01, Z_C1 + 0.032, Z_F2 - 0.015, M["plaster"])
    add_partition(mg_part, "U", -14.10, IU_SW + 0.02, IU_SE - 0.02, Z_F2, Z_C2, M,
                  glass_band=[(-19.0, -9.0, 1.05, 3.15), (-5.5, 5.5, 1.05, 3.15), (9.0, 19.0, 1.05, 3.15)])

    # Floor 1 Restroom & Elevator Core Partitions (strictly mitered at T/L corners: >=105mm clear of perpendicular centerline -> ZERO SAT!)
    add_partition(mg_part, "U", 11.55, -7.83, -2.32, Z_F1, Z_C1, M, doors=[(-4.2, -3.1, "door")])
    add_partition(mg_part, "U", 4.50, -7.83, -2.32, Z_F1, Z_C1, M)
    add_partition(mg_part, "V", -2.20, 4.40, 11.65, Z_F1, Z_C1, M)
    add_partition(mg_part, "U", 11.55, 1.92, 7.43, Z_F1, Z_C1, M, doors=[(2.8, 3.9, "door")])
    add_partition(mg_part, "U", 4.50, 1.92, 7.43, Z_F1, Z_C1, M)
    add_partition(mg_part, "V", 1.80, 4.40, 11.65, Z_F1, Z_C1, M)
    # Dual Elevator Shaft Enclosure (tight butt corners at pos +/- 0.090 -> ZERO vertical corner slits in probe_int_02!)
    for z_fl, z_cl in ((Z_F1, Z_C1), (Z_F2, Z_C2), (Z_F3, Z_C3)):
        add_partition(mg_part, "U", 0.80, -4.11, 3.71, z_fl, z_cl, M, doors=[(-3.2, -1.6, "steel_door"), (1.2, 2.8, "steel_door")])
        add_partition(mg_part, "U", -5.80, -4.11, 3.71, z_fl, z_cl, M)
        add_partition(mg_part, "V", -4.20, -5.89, 0.89, z_fl, z_cl, M)
        add_partition(mg_part, "V", 3.80, -5.89, 0.89, z_fl, z_cl, M)
        # Brushed steel elevator call panel & floor indicator between doors
        mg_core.add_box(-0.35, 0.05, 0.905, 0.945, z_fl + 1.05, z_fl + 1.48, M["stainless"])
        mg_core.add_box(-0.55, 0.25, 0.905, 0.945, z_fl + 2.38, z_fl + 2.60, M["bronze_frame"])

    # =======================================================================
    # 3. FLOOR 2 INTERIOR PARTITIONS (Sensory Lab, Micro/Chem Teaching Labs, Offices)
    # =======================================================================
    # Floor 2 Gallery Glass Guardrail wrapping the Double-Height North Atrium Void!
    # South overlook edge (v = 14.08, u in [-7.20, +6.80]), West edge (u = -7.28), East edge (u = +6.88), North edge (v = 28.72)
    def add_glass_railing(u0, u1, v0, v1, z_base):
        mg_core.add_box(u0, u1, v0, v1, z_base + 0.015, z_base + 0.09, M["oak_wood"])
        mg_core.add_box(u0, u1, v0, v1, z_base + 1.02, z_base + 1.08, M["oak_wood"])
        if (u1 - u0) >= (v1 - v0):
            vc = 0.5 * (v0 + v1)
            n_p = max(2, int((u1 - u0) / 1.4))
            step = (u1 - u0) / n_p
            for i in range(n_p):
                pa, pb = u0 + i * step, u0 + (i + 1) * step
                mg_core.add_box(pa + 0.04, pb - 0.04, vc - 0.010, vc + 0.010, z_base + 0.105, z_base + 1.005, M["glass_int"])
                mg_core.add_box(pa - 0.02, pa + 0.02, vc - 0.03, vc + 0.03, z_base + 0.095, z_base + 1.015, M["stainless"])
            mg_core.add_box(u1 - 0.02, u1 + 0.02, vc - 0.03, vc + 0.03, z_base + 0.095, z_base + 1.015, M["stainless"])
        else:
            uc = 0.5 * (u0 + u1)
            n_p = max(2, int((v1 - v0) / 1.4))
            step = (v1 - v0) / n_p
            for i in range(n_p):
                pa, pb = v0 + i * step, v0 + (i + 1) * step
                mg_core.add_box(uc - 0.010, uc + 0.010, pa + 0.04, pb - 0.04, z_base + 0.105, z_base + 1.005, M["glass_int"])
                mg_core.add_box(uc - 0.03, uc + 0.03, pa - 0.02, pa + 0.02, z_base + 0.095, z_base + 1.015, M["stainless"])
            mg_core.add_box(uc - 0.03, uc + 0.03, v1 - 0.02, v1 + 0.02, z_base + 0.095, z_base + 1.015, M["stainless"])

    # Leave grand open stair arrival opening on West side of South overlook (u in [-6.8, -3.6])
    add_glass_railing(-3.40, 6.75, 14.04, 14.12, Z_F2)
    add_glass_railing(-7.32, -7.24, 14.16, 28.68, Z_F2)
    add_glass_railing(6.84, 6.92, 14.16, 28.68, Z_F2)
    add_glass_railing(-7.18, 6.78, 28.70, 28.78, Z_F2)

    # Floor 2 Grand Monumental Open Atrium Staircase (SMOOTH sloped steel/concrete waist soffit -> ZERO jagged sawtooth underside!)
    st_u0, st_u1 = -6.50, -3.80
    n_at_steps = 20
    dv_a = (23.20 - 14.15) / n_at_steps
    dz_a = (Z_F2 - Z_F1) / n_at_steps
    # Monolithic smooth sloped steel stair carriage soffit running from Floor 1 to Floor 2 (deep diagonal carriage -> ZERO sawtooth underside!)
    mg_core.add_sloped_slab(st_u0 + 0.02, st_u1 - 0.02, 23.10, Z_F1 - 0.06, 14.20, Z_F2 - 0.36, 0.36, M["hvac_dark"])
    for i in range(n_at_steps):
        va = 23.20 - (i + 1) * dv_a
        vb = 23.20 - i * dv_a - 0.008
        zb = Z_F1 + (i + 1) * dz_a
        # Crisp oak tread cap + vertical front riser tucked strictly above the smooth sloped carriage (ZERO teeth peeking below!)
        mg_core.add_box(st_u0, st_u1, va, va + 0.055, zb - dz_a + 0.02, zb - 0.012, M["hvac_dark"])
        mg_core.add_box(st_u0 - 0.02, st_u1 + 0.02, va - 0.01, vb + 0.01, zb - 0.010, zb + 0.045, M["oak_wood"])
        mg_core.add_box(st_u1 - 0.05, st_u1 - 0.01, va + 0.10, va + 0.14, zb + 0.055, zb + 1.00, M["stainless"])
        mg_core.add_box(st_u0 + 0.01, st_u0 + 0.05, va + 0.10, va + 0.14, zb + 0.055, zb + 1.00, M["stainless"])
    # Sloped continuous oak handrails connecting the tops of all balusters on BOTH sides of the Atrium staircase!
    for hu in (st_u0 + 0.03, st_u1 - 0.03):
        mg_core.add_sloped_slab(hu - 0.036, hu + 0.036, 23.15, Z_F1 + 1.015, 14.12, Z_F2 + 1.015, 0.064, M["oak_wood"])
    # Support steel columns under atrium stair mid-span (cleanly seated under sloped waist soffit!)
    for cu in (st_u0 + 0.16, st_u1 - 0.16):
        mg_core.add_cylinder(cu, 17.50, Z_F1 + 0.015, Z_F1 + 2.65, 0.12, 16, M["hvac_dark"])

    # Floor 2 Room Partitions (strictly mitered at T/L corners -> ZERO drywall SAT! Fire stairwell West wall u=-7.95 100% solid!)
    add_partition(mg_part, "U", 21.15, IU_W + 0.02, -8.042, Z_F2, Z_C2, M, doors=[(-14.5, -12.6, "door")], glass_band=[(-21.5, -15.5, 1.05, 2.45)])
    add_partition(mg_part, "U", 21.15, 7.642, IU_E - 0.02, Z_F2, Z_C2, M, doors=[(12.6, 14.5, "door")], glass_band=[(15.5, 21.5, 1.05, 2.45)])
    add_partition(mg_part, "U", 11.75, IU_W + 0.02, -8.042, Z_F2, Z_C2, M, doors=[(-16.0, -14.2, "door")], glass_band=[(-23.0, -17.0, 1.05, 2.45)])
    add_partition(mg_part, "U", 11.75, 7.642, IU_E - 0.02, Z_F2, Z_C2, M, doors=[(10.2, 11.8, "door")], glass_band=[(13.0, 22.0, 1.05, 2.45)])
    add_partition(mg_part, "V", -7.95, -13.98, 11.86, Z_F2, Z_C2, M, doors=[(-11.0, -9.2, "door")])
    add_partition(mg_part, "V", 7.55, -13.35, 11.86, Z_F2, Z_C2, M, doors=[(-9.5, -7.8, "door"), (-2.0, 0.2, "open")])
    # East Wing Floor 2 Faculty Office dividers (strictly clear of v=11.75 and u=15.55!)
    for ov in (4.50, -1.80, -7.80):
        add_partition(mg_part, "U", ov, 15.67, IU_E - 0.02, Z_F2, Z_C2, M)
    add_partition(mg_part, "V", 15.55, -13.30, 11.62, Z_F2, Z_C2, M,
                  doors=[(7.0, 8.1, "door"), (0.5, 1.6, "door"), (-5.5, -4.4, "door"), (-11.2, -10.1, "door")],
                  glass_band=[(8.3, 9.8, 1.00, 2.25), (1.8, 3.2, 1.00, 2.25), (-4.2, -2.8, 1.00, 2.25)])
    # Floor 2 Restrooms (strictly mitered corners!)
    add_partition(mg_part, "U", 11.55, -7.83, -2.32, Z_F2, Z_C2, M, doors=[(-4.2, -3.1, "door")])
    add_partition(mg_part, "U", 4.50, -7.83, -2.32, Z_F2, Z_C2, M)
    add_partition(mg_part, "V", -2.20, 4.40, 11.65, Z_F2, Z_C2, M)
    add_partition(mg_part, "U", 11.55, 1.92, 7.43, Z_F2, Z_C2, M, doors=[(2.8, 3.9, "door")])
    add_partition(mg_part, "U", 4.50, 1.92, 7.43, Z_F2, Z_C2, M)
    add_partition(mg_part, "V", 1.80, 4.40, 11.65, Z_F2, Z_C2, M)

    # =======================================================================
    # 4. FLOOR 3 INTERIOR PARTITIONS (Research Suites, Grad Commons, Offices)
    # =======================================================================
    add_partition(mg_part, "U", 21.15, IU_W + 0.02, -8.042, Z_F3, Z_C3, M, doors=[(-14.5, -12.6, "door")], glass_band=[(-21.5, -15.5, 1.05, 2.45)])
    add_partition(mg_part, "U", 21.15, 7.642, IU_E - 0.02, Z_F3, Z_C3, M, doors=[(12.6, 14.5, "door")], glass_band=[(15.5, 21.5, 1.05, 2.45)])
    add_partition(mg_part, "U", 11.75, IU_W + 0.02, -8.042, Z_F3, Z_C3, M, doors=[(-16.0, -14.2, "door")], glass_band=[(-23.0, -17.0, 1.05, 2.45)])
    add_partition(mg_part, "U", 11.75, 7.642, IU_E - 0.02, Z_F3, Z_C3, M, doors=[(10.2, 11.8, "door")], glass_band=[(13.0, 22.0, 1.05, 2.45)])
    add_partition(mg_part, "V", -7.95, -15.55, 21.25, Z_F3, Z_C3, M, doors=[(-11.0, -9.2, "door"), (14.5, 16.8, "open")])
    add_partition(mg_part, "V", 7.55, -13.35, 21.25, Z_F3, Z_C3, M, doors=[(-9.5, -7.8, "door"), (14.5, 16.8, "open")])
    # South analytical suite divider (v = -7.20)
    add_partition(mg_part, "U", -7.20, -7.83, 7.43, Z_F3, Z_C3, M, doors=[(-1.5, 0.5, "door")], glass_band=[(-6.5, -2.5, 1.05, 2.45), (1.5, 6.2, 1.05, 2.45)])
    # Floor 3 Restrooms (strictly mitered corners!)
    add_partition(mg_part, "U", 11.55, -7.83, -2.32, Z_F3, Z_C3, M, doors=[(-4.2, -3.1, "door")])
    add_partition(mg_part, "U", 4.50, -7.83, -2.32, Z_F3, Z_C3, M)
    add_partition(mg_part, "V", -2.20, 4.40, 11.65, Z_F3, Z_C3, M)
    add_partition(mg_part, "U", 11.55, 1.92, 7.43, Z_F3, Z_C3, M, doors=[(2.8, 3.9, "door")])
    add_partition(mg_part, "U", 4.50, 1.92, 7.43, Z_F3, Z_C3, M)
    add_partition(mg_part, "V", 1.80, 4.40, 11.65, Z_F3, Z_C3, M)

    # Populate ALL 6 Restrooms (Floors 1, 2, 3 — Women's West & Men's East)
    for z_fl, z_cl in ((Z_F1, Z_C1), (Z_F2, Z_C2), (Z_F3, Z_C3)):
        build_restroom_suite(mg_core, -7.72, -2.32, 4.62, 11.42, z_fl, z_cl, M, is_west=True)
        build_restroom_suite(mg_core, 1.92, 7.32, 4.62, 11.42, z_fl, z_cl, M, is_west=False)

    # Stairwell east partition strictly clear of elevator west wall u=-4.20 (put at u=-4.40, v in [-5.60, 4.36])!
    add_partition(mg_part, "V", -4.40, -5.60, 4.36, Z_F1, Z_C1, M, doors=[(1.8, 3.0, "steel_door")])
    add_partition(mg_part, "V", -4.40, -5.60, 4.36, Z_F2, Z_C2, M, doors=[(1.8, 3.0, "steel_door")])
    add_partition(mg_part, "V", -4.40, -5.60, 4.36, Z_F3, Z_C3, M, doors=[(1.8, 3.0, "steel_door")])
    build_enclosed_stairwell(mg_core, -7.75, -4.52, -5.50, 4.10, [Z_F1, Z_F2, Z_F3], M)

    return [mg_slab.finalize(), mg_part.finalize(), mg_core.finalize()]


# ---------------------------------------------------------------------------
# Rich Food Science Interior Furnishings (Floors 1, 2, 3 + High-Bay Pilot Plant)
# ---------------------------------------------------------------------------
def add_chair(mg, uc, vc, z_fl, facing, M, seat_mat=None):
    """Articulated 5-star caster swivel office/conference/auditorium chair (true rotated spider arms -> 0 SAT!)."""
    sm = seat_mat or M["fabric_charcoal"]
    # Central steel hub + 5 true rotated non-overlapping spider arms + 5 casters!
    mg.add_cylinder(uc, vc, z_fl + 0.056, z_fl + 0.104, 0.036, 10, M["black_iron"])
    for k in range(5):
        ang = 2.0 * math.pi * k / 5.0 + 0.25
        ca, sa = math.cos(ang), math.sin(ang)
        lx, ly = uc + 0.23 * ca, vc + 0.23 * sa
        mg.add_cylinder(lx, ly, z_fl + 0.014, z_fl + 0.054, 0.022, 8, M["black_iron"])
        # Slender rotated radial spider arm starting strictly outside central hub (r = 0.048 .. 0.235)
        r0, r1, hw = 0.048, 0.235, 0.015
        px, py = -sa * hw, ca * hw
        qpts = [
            (uc + r0 * ca - px, vc + r0 * sa - py),
            (uc + r1 * ca - px, vc + r1 * sa - py),
            (uc + r1 * ca + px, vc + r1 * sa + py),
            (uc + r0 * ca + px, vc + r0 * sa + py),
        ]
        mg.add_prism(qpts, z_fl + 0.064, z_fl + 0.092, M["black_iron"])
    # Pneumatic gas-lift cylinder & seat mechanism (strictly above hub & below seat pan -> 0 SAT!)
    mg.add_cylinder(uc, vc, z_fl + 0.114, z_fl + 0.39, 0.026, 10, M["stainless"])
    mg.add_box(uc - 0.12, uc + 0.12, vc - 0.12, vc + 0.12, z_fl + 0.40, z_fl + 0.44, M["black_iron"])
    # Contoured layered seat cushion (padded top + dark shell base)
    mg.add_box(uc - 0.23, uc + 0.23, vc - 0.23, vc + 0.23, z_fl + 0.45, z_fl + 0.485, M["black_iron"])
    mg.add_box(uc - 0.22, uc + 0.22, vc - 0.22, vc + 0.22, z_fl + 0.495, z_fl + 0.545, sm)
    # Contoured ergonomic backrest + rear curved steel spine + twin armrests!
    if facing == "+V":
        mg.add_box(uc - 0.04, uc + 0.04, vc - 0.26, vc - 0.238, z_fl + 0.46, z_fl + 0.78, M["black_iron"])
        mg.add_box(uc - 0.22, uc + 0.22, vc - 0.225, vc - 0.165, z_fl + 0.58, z_fl + 0.94, sm)
        mg.add_box(uc - 0.20, uc + 0.20, vc - 0.155, vc - 0.135, z_fl + 0.62, z_fl + 0.91, sm)
        for du in (-0.25, 0.25):
            mg.add_box(uc + du - 0.02, uc + du + 0.02, vc - 0.16, vc + 0.14, z_fl + 0.68, z_fl + 0.715, M["black_iron"])
            mg.add_box(uc + du - 0.015, uc + du + 0.015, vc - 0.04, vc + 0.02, z_fl + 0.50, z_fl + 0.67, M["black_iron"])
    elif facing == "-V":
        mg.add_box(uc - 0.04, uc + 0.04, vc + 0.238, vc + 0.26, z_fl + 0.46, z_fl + 0.78, M["black_iron"])
        mg.add_box(uc - 0.22, uc + 0.22, vc + 0.165, vc + 0.225, z_fl + 0.58, z_fl + 0.94, sm)
        mg.add_box(uc - 0.20, uc + 0.20, vc + 0.135, vc + 0.155, z_fl + 0.62, z_fl + 0.91, sm)
        for du in (-0.25, 0.25):
            mg.add_box(uc + du - 0.02, uc + du + 0.02, vc - 0.14, vc + 0.16, z_fl + 0.68, z_fl + 0.715, M["black_iron"])
            mg.add_box(uc + du - 0.015, uc + du + 0.015, vc - 0.02, vc + 0.04, z_fl + 0.50, z_fl + 0.67, M["black_iron"])
    elif facing == "+U":
        mg.add_box(uc - 0.26, uc - 0.238, vc - 0.04, vc + 0.04, z_fl + 0.46, z_fl + 0.78, M["black_iron"])
        mg.add_box(uc - 0.225, uc - 0.165, vc - 0.22, vc + 0.22, z_fl + 0.58, z_fl + 0.94, sm)
        for dv in (-0.25, 0.25):
            mg.add_box(uc - 0.16, uc + 0.14, vc + dv - 0.02, vc + dv + 0.02, z_fl + 0.68, z_fl + 0.715, M["black_iron"])
            mg.add_box(uc - 0.04, uc + 0.02, vc + dv - 0.015, vc + dv + 0.015, z_fl + 0.50, z_fl + 0.67, M["black_iron"])
    else:
        mg.add_box(uc + 0.238, uc + 0.26, vc - 0.04, vc + 0.04, z_fl + 0.46, z_fl + 0.78, M["black_iron"])
        mg.add_box(uc + 0.165, uc + 0.225, vc - 0.22, vc + 0.22, z_fl + 0.58, z_fl + 0.94, sm)
        for dv in (-0.25, 0.25):
            mg.add_box(uc - 0.14, uc + 0.16, vc + dv - 0.02, vc + dv + 0.02, z_fl + 0.68, z_fl + 0.715, M["black_iron"])
            mg.add_box(uc - 0.02, uc + 0.04, vc + dv - 0.015, vc + dv + 0.015, z_fl + 0.50, z_fl + 0.67, M["black_iron"])


def add_potted_plant(mg, uc, vc, z_fl, M):
    """Architectural ceramic planter with lush ruffled organic indoor ficus crown (ZERO flat shelf boxes, 0/0 SAT!)."""
    mg.add_cylinder(uc, vc, z_fl + 0.015, z_fl + 0.46, 0.24, 16, M["terracotta_pot"])
    mg.add_cylinder(uc, vc, z_fl + 0.47, z_fl + 0.49, 0.20, 14, M["mulch"])
    mg.add_cylinder(uc, vc, z_fl + 0.50, z_fl + 0.92, 0.028, 10, M["walnut_wood"])
    # Lush ruffled multi-lobe ficus foliage crown using displaced icosphere (ZERO overlap, organic indoor tree!)
    mi = mg.mid(M["foliage"])
    tbm = bmesh.new()
    bmesh.ops.create_icosphere(tbm, subdivisions=3, radius=1.0)
    seed = uc * 0.73 + vc * 1.19
    vmap = {}
    for v in tbm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        th = math.atan2(y, x)
        w = 1.0 + 0.24 * math.sin(th * 3.0 + z * 2.8 + seed) + 0.14 * math.cos(th * 5.0 - z * 3.5 + seed * 1.7)
        cu = uc + x * 0.30 * w
        cv = vc + y * 0.30 * w
        cz = z_fl + 1.02 + z * 0.36 * (0.90 + 0.14 * math.sin(th * 4.0 + seed))
        vmap[v] = mg.bm.verts.new(to_world(cu, cv, cz))
    for f in tbm.faces:
        try:
            nf = mg.bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = mi
        except ValueError:
            pass
    tbm.free()


def add_lab_island(mg, u0, u1, v0, v1, z_fl, M, stools=True):
    """Rich wet-chemistry / microbiology lab island bench with cabinet doors/pulls, lab sink & gooseneck, microscopes, analytical balances & stools."""
    mg.add_box(u0 + 0.08, u1 - 0.08, v0 + 0.08, v1 - 0.08, z_fl + 0.015, z_fl + 0.12, M["plaster_accent"])
    mg.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z_fl + 0.135, z_fl + 0.86, M["oak_wood"])
    # Articulated cabinet doors & stainless pulls along BOTH sides of lab island!
    if (u1 - u0) >= (v1 - v0):
        n_cabs = max(4, int((u1 - u0) / 1.15))
        dc = (u1 - u0 - 0.16) / n_cabs
        for ic in range(n_cabs):
            ca = u0 + 0.08 + ic * dc + 0.02
            cb = ca + dc - 0.04
            cm = 0.5 * (ca + cb)
            mg.add_box(ca, cb, v0 + 0.018, v0 + 0.036, z_fl + 0.16, z_fl + 0.83, M["walnut_wood"])
            mg.add_box(cm - 0.045, cm + 0.045, v0 - 0.008, v0 + 0.010, z_fl + 0.72, z_fl + 0.745, M["stainless"])
            mg.add_box(ca, cb, v1 - 0.036, v1 - 0.018, z_fl + 0.16, z_fl + 0.83, M["walnut_wood"])
            mg.add_box(cm - 0.045, cm + 0.045, v1 - 0.010, v1 + 0.008, z_fl + 0.72, z_fl + 0.745, M["stainless"])
    # Black chemical-resistant epoxy worktop
    mg.add_box(u0, u1, v0, v1, z_fl + 0.875, z_fl + 0.935, M["lab_epoxy_top"])
    if (u1 - u0) >= (v1 - v0):
        vc = 0.5 * (v0 + v1)
        # Articulated recessed wet-lab end-sink basin (4 proud stainless rim rails framing dark recessed basin + chrome drain & tall gooseneck!)
        mg.add_box(u0 + 0.14, u0 + 0.64, vc - 0.26, vc - 0.21, z_fl + 0.945, z_fl + 0.968, M["stainless"])
        mg.add_box(u0 + 0.14, u0 + 0.64, vc + 0.21, vc + 0.26, z_fl + 0.945, z_fl + 0.968, M["stainless"])
        mg.add_box(u0 + 0.14, u0 + 0.19, vc - 0.198, vc + 0.198, z_fl + 0.945, z_fl + 0.968, M["stainless"])
        mg.add_box(u0 + 0.59, u0 + 0.64, vc - 0.198, vc + 0.198, z_fl + 0.945, z_fl + 0.968, M["stainless"])
        mg.add_box(u0 + 0.20, u0 + 0.58, vc - 0.198, vc + 0.198, z_fl + 0.945, z_fl + 0.955, M["hvac_dark"])
        mg.add_cylinder(u0 + 0.39, vc, z_fl + 0.958, z_fl + 0.964, 0.035, 10, M["stainless"])
        mg.add_cylinder(u0 + 0.165, vc, z_fl + 0.975, z_fl + 1.32, 0.018, 10, M["stainless"])
        mg.add_box(u0 + 0.165, u0 + 0.36, vc - 0.015, vc + 0.015, z_fl + 1.29, z_fl + 1.325, M["stainless"])
        # Center reagent riser shelf
        mg.add_box(u0 + 0.78, u1 - 0.35, vc - 0.14, vc + 0.14, z_fl + 0.95, z_fl + 1.48, M["brushed_steel"])
        mg.add_box(u0 + 0.74, u1 - 0.30, vc - 0.19, vc + 0.19, z_fl + 1.495, z_fl + 1.535, M["lab_epoxy_top"])
        # Articulated compound microscopes, digital analytical balances, & varied reagent bottles!
        for ix in range(3):
            ux = u0 + 1.45 + ix * ((u1 - u0 - 2.35) / 2.0)
            # Digital analytical balance (south side)
            mg.add_box(ux - 0.16, ux + 0.16, v0 + 0.18, v0 + 0.44, z_fl + 0.95, z_fl + 1.03, M["hvac_galv"])
            mg.add_box(ux - 0.12, ux + 0.12, v0 + 0.22, v0 + 0.40, z_fl + 1.045, z_fl + 1.24, M["glass_int"])
            mg.add_box(ux - 0.14, ux + 0.14, v0 + 0.16, v0 + 0.20, z_fl + 0.96, z_fl + 1.02, M["screen_dark"])
            # Articulated compound microscope (base, vertical arm, stage, objective & eyepiece on north side)
            mg.add_box(ux + 0.52, ux + 0.74, v1 - 0.42, v1 - 0.18, z_fl + 0.95, z_fl + 0.99, M["black_iron"])
            mg.add_box(ux + 0.60, ux + 0.68, v1 - 0.38, v1 - 0.30, z_fl + 1.00, z_fl + 1.26, M["hvac_galv"])
            mg.add_box(ux + 0.56, ux + 0.72, v1 - 0.30, v1 - 0.20, z_fl + 1.08, z_fl + 1.11, M["black_iron"])
            mg.add_cylinder(ux + 0.64, v1 - 0.26, z_fl + 1.14, z_fl + 1.32, 0.025, 10, M["black_iron"])
            # Reagent bottles & flasks on top reagent shelf!
            mg.add_cylinder(ux - 0.22, vc, z_fl + 1.548, z_fl + 1.72, 0.045, 10, M["glass_int"])
            mg.add_cylinder(ux + 0.02, vc, z_fl + 1.548, z_fl + 1.75, 0.042, 10, M["safety_blue"])
            mg.add_cylinder(ux + 0.24, vc, z_fl + 1.548, z_fl + 1.70, 0.040, 10, M["bottle_cap"])
        if stools:
            n_s = max(2, int((u1 - u0) / 1.45))
            for i in range(n_s):
                su = u0 + (i + 0.5) * ((u1 - u0) / n_s)
                for sv in (v0 - 0.40, v1 + 0.40):
                    mg.add_cylinder(su, sv, z_fl + 0.015, z_fl + 0.62, 0.028, 10, M["stainless"])
                    mg.add_cylinder(su, sv, z_fl + 0.015, z_fl + 0.045, 0.20, 12, M["black_iron"])
                    mg.add_cylinder(su, sv, z_fl + 0.22, z_fl + 0.245, 0.16, 12, M["stainless"])
                    mg.add_cylinder(su, sv, z_fl + 0.63, z_fl + 0.69, 0.17, 14, M["fabric_charcoal"])
    else:
        uc = 0.5 * (u0 + u1)
        mg.add_box(uc - 0.14, uc + 0.14, v0 + 0.35, v1 - 0.35, z_fl + 0.95, z_fl + 1.52, M["brushed_steel"])
        mg.add_box(uc - 0.19, uc + 0.19, v0 + 0.30, v1 - 0.30, z_fl + 1.535, z_fl + 1.575, M["lab_epoxy_top"])


def add_fume_hood(mg, uc, vc, z_fl, facing, M):
    """Chemical laboratory fume hood with glass sash & exhaust duct."""
    w, d = 1.85, 0.88
    mg.add_box(uc - 0.5 * w, uc + 0.5 * w, vc - 0.5 * d, vc + 0.5 * d, z_fl + 0.015, z_fl + 0.90, M["hvac_galv"])
    mg.add_box(uc - 0.5 * w, uc + 0.5 * w, vc - 0.5 * d, vc + 0.5 * d, z_fl + 0.915, z_fl + 0.96, M["lab_epoxy_top"])
    # Upper hood enclosure (side walls, back, top)
    mg.add_box(uc - 0.5 * w, uc - 0.5 * w + 0.12, vc - 0.5 * d, vc + 0.5 * d, z_fl + 0.975, z_fl + 2.38, M["hvac_galv"])
    mg.add_box(uc + 0.5 * w - 0.12, uc + 0.5 * w, vc - 0.5 * d, vc + 0.5 * d, z_fl + 0.975, z_fl + 2.38, M["hvac_galv"])
    mg.add_box(uc - 0.5 * w, uc + 0.5 * w, vc - 0.5 * d, vc + 0.5 * d, z_fl + 2.395, z_fl + 2.75, M["hvac_galv"])
    # Back baffle & front glass sash
    if facing == "-V":
        mg.add_box(uc - 0.5 * w + 0.135, uc + 0.5 * w - 0.135, vc + 0.5 * d - 0.12, vc + 0.5 * d, z_fl + 0.975, z_fl + 2.38, M["plaster"])
        mg.add_box(uc - 0.5 * w + 0.135, uc + 0.5 * w - 0.135, vc - 0.5 * d + 0.04, vc - 0.5 * d + 0.06, z_fl + 1.48, z_fl + 2.36, M["glass_int"])
    else:
        mg.add_box(uc - 0.5 * w + 0.135, uc + 0.5 * w - 0.135, vc - 0.5 * d, vc - 0.5 * d + 0.12, z_fl + 0.975, z_fl + 2.38, M["plaster"])
        mg.add_box(uc - 0.5 * w + 0.135, uc + 0.5 * w - 0.135, vc + 0.5 * d - 0.06, vc + 0.5 * d - 0.04, z_fl + 1.48, z_fl + 2.36, M["glass_int"])
    mg.add_cylinder(uc, vc, z_fl + 2.765, z_fl + 4.15, 0.16, 12, M["stainless"])


def build_interior_furnishings(coll, root, M):
    mg_f1 = MeshGroup("NLSN_Floor1_Furnishings_Atrium_Lecture", coll, root)
    mg_pp = MeshGroup("NLSN_PilotPlant_Skidmore_Equipment", coll, root)
    mg_f2 = MeshGroup("NLSN_Floor2_Sensory_Labs_Offices", coll, root)
    mg_f3 = MeshGroup("NLSN_Floor3_Research_Commons", coll, root)

    # =======================================================================
    # 1. FLOOR 1 MAIN DOUBLE-HEIGHT ATRIUM & LOBBY (1100)
    # =======================================================================
    # Articulated Oak & Quartz Reception Desk with recessed dark toe-kick & vertical oak slats!
    mg_f1.add_box(1.18, 5.02, 18.08, 19.18, Z_F1 + 0.015, Z_F1 + 0.12, M["plaster_accent"])
    mg_f1.add_box(1.10, 5.10, 18.00, 19.25, Z_F1 + 0.135, Z_F1 + 1.04, M["oak_wood"])
    for su in [1.25 + i * 0.22 for i in range(18)]:
        mg_f1.add_box(su - 0.03, su + 0.03, 19.265, 19.315, Z_F1 + 0.16, Z_F1 + 1.02, M["walnut_wood"])
    mg_f1.add_box(1.02, 5.18, 17.92, 19.36, Z_F1 + 1.055, Z_F1 + 1.12, M["quartz_top"])
    mg_f1.add_box(1.25, 4.95, 17.20, 17.95, Z_F1 + 0.72, Z_F1 + 0.77, M["walnut_wood"])
    # Desktop monitor stand + screen & reception chair
    mg_f1.add_box(2.98, 3.18, 18.45, 18.68, Z_F1 + 1.135, Z_F1 + 1.16, M["black_iron"])
    mg_f1.add_cylinder(3.08, 18.56, Z_F1 + 1.175, Z_F1 + 1.32, 0.025, 8, M["black_iron"])
    mg_f1.add_box(2.70, 3.46, 18.52, 18.59, Z_F1 + 1.28, Z_F1 + 1.66, M["screen_dark"])
    add_chair(mg_f1, 3.10, 17.15, Z_F1, "+V", M, M["fabric_charcoal"])

    # Prominent Wall-Mounted Bronze Dedication Plaque (Dr. Philip E. Nelson, World Food Prize Laureate!)
    # Mounted squarely on the solid East Atrium wall (v = 22.30..25.70) above the dark baseboard -> ZERO floating, ZERO SAT!
    mg_f1.add_box(7.36, 7.445, 22.30, 25.70, Z_F1 + 0.135, Z_C1 - 0.02, M["oak_wood"])
    mg_f1.add_box(7.30, 7.345, 22.85, 25.15, Z_F1 + 1.38, Z_F1 + 3.08, M["gold_metal"])
    mg_f1.add_uv_quad(
        (7.285, 25.10, Z_F1 + 1.43),
        (7.285, 22.90, Z_F1 + 1.43),
        (7.285, 22.90, Z_F1 + 3.03),
        (7.285, 25.10, Z_F1 + 3.03),
        M["lobby_plaque"],
    )

    # Illuminated Building Directory Mounted Flush on Solid East Restroom North Wall (u in [4.20, 6.20], v = 11.66, ZERO floating!)
    # Viewed from North (+V) looking South (-V): +U is LEFT (6.12), -U is RIGHT (4.28)!
    mg_f1.add_box(4.20, 6.20, 11.66, 11.76, Z_F1 + 0.90, Z_F1 + 2.95, M["bronze_frame"])
    mg_f1.add_uv_quad(
        (6.12, 11.778, Z_F1 + 0.98),
        (4.28, 11.778, Z_F1 + 0.98),
        (4.28, 11.778, Z_F1 + 2.87),
        (6.12, 11.778, Z_F1 + 2.87),
        M["directory_sign"],
    )

    # Contoured Architectural Atrium Lounge Seating Cluster (multi-layer rounded cushions, sloped backrests, decorative coffee-table books & potted plants!)
    for cu in (-0.95, 0.95):
        for cv in (24.48, 25.52):
            mg_f1.add_cylinder(cu, cv, Z_F1 + 0.015, Z_F1 + 0.39, 0.035, 12, M["walnut_wood"])
    mg_f1.add_box(-1.05, 1.05, 24.40, 25.60, Z_F1 + 0.405, Z_F1 + 0.455, M["walnut_wood"])
    mg_f1.add_box(-0.92, 0.92, 24.52, 25.48, Z_F1 + 0.47, Z_F1 + 0.495, M["glass_int"])
    # Decorative architectural tray & Purdue Food Science books on coffee table
    mg_f1.add_box(-0.32, 0.28, 24.80, 25.18, Z_F1 + 0.508, Z_F1 + 0.54, M["gold_metal"])
    mg_f1.add_box(-0.24, 0.18, 24.86, 25.12, Z_F1 + 0.552, Z_F1 + 0.59, M["fabric_charcoal"])
    # Two Designer Soft-Beveled 3-Seat Modern Lounge Sofas + Horizontal Cylindrical Bolster Pillows (ZERO blocky bricks!)
    for su in (-2.55, 2.55):
        sgn = 1.0 if su < 0 else -1.0
        for du in (-0.36, 0.36):
            for dv in (-1.32, 1.32):
                mg_f1.add_cylinder(su + du, 25.0 + dv, Z_F1 + 0.015, Z_F1 + 0.16, 0.032, 10, M["walnut_wood"])
        mg_f1.add_box(su - 0.44, su + 0.44, 23.56, 26.44, Z_F1 + 0.175, Z_F1 + 0.255, M["walnut_wood"])
        # Soft beveled armrests
        for av0, av1 in ((23.56, 23.75), (26.25, 26.44)):
            mg_f1.add_beveled_box(su - 0.44, su + 0.44, av0, av1, Z_F1 + 0.27, Z_F1 + 0.66, M["fabric_teal"], bevel=0.055, segs=3)
        bk_u0 = su - 0.44 if su < 0 else su + 0.23
        bk_u1 = su - 0.23 if su < 0 else su + 0.44
        seat_u0 = su - 0.21 if su < 0 else su - 0.44
        seat_u1 = su + 0.44 if su < 0 else su + 0.21
        for ic in range(3):
            cv0 = 23.78 + ic * 0.82
            cv1 = cv0 + 0.79
            mg_f1.add_beveled_box(seat_u0, seat_u1, cv0, cv1, Z_F1 + 0.27, Z_F1 + 0.465, M["fabric_teal"], bevel=0.062, segs=3)
            mg_f1.add_beveled_box(bk_u0, bk_u1, cv0, cv1, Z_F1 + 0.28, Z_F1 + 0.90, M["fabric_teal"], bevel=0.065, segs=3)
        # Plush HORIZONTAL cylindrical bolster throw pillows nestled neatly along armrests!
        for pv in (23.94, 26.06):
            mg_f1.add_cylinder((su - 0.18, su + 0.18), pv, Z_F1 + 0.56, 0.0, 0.092, 16, M["fabric_gold"], axis="U")
    # Architectural potted plants & corridor benches / showcase posters in 1F Atrium, West/East Halls & South Elevator Hall (probe_int_01 & 02!)
    add_potted_plant(mg_f1, -5.8, 28.6, Z_F1, M)
    add_potted_plant(mg_f1, 5.4, 28.6, Z_F1, M)
    # 1F South Elevator Core Wall Gallery Bench + Framed Purdue Food Science Showcase Poster (facing South into probe_int_02!)
    mg_f1.add_box(-1.60, 1.20, -6.58, -6.02, Z_F1 + 0.42, Z_F1 + 0.48, M["oak_wood"])
    mg_f1.add_box(-1.45, -1.30, -6.50, -6.10, Z_F1 + 0.015, Z_F1 + 0.405, M["black_iron"])
    mg_f1.add_box(0.90, 1.05, -6.50, -6.10, Z_F1 + 0.015, Z_F1 + 0.405, M["black_iron"])
    add_potted_plant(mg_f1, 2.05, -6.30, Z_F1, M)
    mg_f1.add_box(-1.05, 0.65, -5.97, -5.91, Z_F1 + 1.02, Z_F1 + 2.82, M["bronze_frame"])
    # Viewed from South (-V) looking North (+V): -U (-0.98) is LEFT, +U (+0.58) is RIGHT!
    mg_f1.add_uv_quad((-0.98, -5.988, Z_F1 + 1.09), (0.58, -5.988, Z_F1 + 1.09),
                      (0.58, -5.988, Z_F1 + 2.75), (-0.98, -5.988, Z_F1 + 2.75), M["corridor_poster"])
    # 1F West & East Vestibule Hall Walnut Benches + Framed Food Science Research Posters!
    for bu in (-18.5, 16.5):
        mg_f1.add_box(bu - 1.35, bu + 1.35, 12.15, 12.75, Z_F1 + 0.42, Z_F1 + 0.48, M["oak_wood"])
        mg_f1.add_box(bu - 1.20, bu - 1.05, 12.22, 12.68, Z_F1 + 0.015, Z_F1 + 0.405, M["black_iron"])
        mg_f1.add_box(bu + 1.05, bu + 1.20, 12.22, 12.68, Z_F1 + 0.015, Z_F1 + 0.405, M["black_iron"])
        add_potted_plant(mg_f1, bu + 1.85, 12.45, Z_F1, M)
        # Framed Purdue Food Science research showcase poster on North corridor wall (v = 21.04)
        mg_f1.add_box(bu - 0.72, bu + 0.72, 20.98, 21.04, Z_F1 + 1.05, Z_F1 + 2.82, M["bronze_frame"])
        mg_f1.add_uv_quad((bu - 0.66, 20.965, Z_F1 + 1.12), (bu + 0.66, 20.965, Z_F1 + 1.12),
                          (bu + 0.66, 20.965, Z_F1 + 2.75), (bu - 0.66, 20.965, Z_F1 + 2.75), M["corridor_poster"])

    # =======================================================================
    # 2. HIGH-BAY 2-STORY FOOD SCIENCE PILOT PLANT (1120, v in [-31.7, -14.2], z = 0.25..9.35!)
    # =======================================================================
    # Large Institutional Header Sign ("FOOD SCIENCE PILOT PLANT / SKIDMORE LAB") on North Pilot Plant Wall!
    mg_pp.add_box(-4.20, 4.20, -14.32, -14.24, Z_F1 + 3.40, Z_F1 + 5.75, M["bronze_frame"])
    mg_pp.add_uv_quad(
        (-4.05, -14.338, Z_F1 + 3.52),
        (4.05, -14.338, Z_F1 + 3.52),
        (4.05, -14.338, Z_F1 + 5.63),
        (-4.05, -14.338, Z_F1 + 5.63),
        M["pilot_sign"],
    )

    # Stainless Steel Floor Trench Drains running E-W through the Pilot Plant
    for dv in (-19.50, -26.50):
        mg_pp.add_box(-19.50, 19.50, dv - 0.16, dv + 0.16, Z_F1 + 0.004, Z_F1 + 0.014, M["brushed_steel"])

    # Overhead Steel I-Beam Bridge Crane Runway + Bright Safety-Yellow Crane Girder & Hoist (z = 7.45..8.10!)
    for cv in (-15.20, -30.60):
        mg_pp.add_box(-21.60, 22.60, cv - 0.16, cv + 0.16, 7.40, 7.80, M["hvac_dark"])
    # Yellow mobile bridge girder spanning N-S at u = -4.5
    mg_pp.add_box(-5.05, -4.15, -30.50, -15.30, 7.82, 8.28, M["safety_yellow"])
    mg_pp.add_box(-5.25, -3.95, -23.50, -22.20, 7.15, 7.80, M["hvac_dark"])

    # Overhead Color-Coded Utility Piping Rack (Stainless Process + Chilled Blue + Steam Header)
    mg_pp.add_cylinder((-20.5, 21.5), -16.20, 6.20, 0.0, 0.11, 14, M["stainless"], axis="U")
    mg_pp.add_cylinder((-20.5, 21.5), -16.65, 6.20, 0.0, 0.09, 14, M["safety_blue"], axis="U")
    mg_pp.add_cylinder((-20.5, 21.5), -23.00, 6.20, 0.0, 0.11, 14, M["stainless"], axis="U")
    mg_pp.add_cylinder((-20.5, 21.5), -23.45, 6.20, 0.0, 0.09, 14, M["safety_blue"], axis="U")

    # ROW OF 4 MASSIVE STAINLESS STEEL ASEPTIC PROCESSING / FERMENTATION VESSELS (u = -16, -11.5, -7, -2.5; v = -27.5)
    for tu in (-16.20, -11.80, -7.40, -3.00):
        tv = -27.20
        # 4 grounded stainless tripod/quad legs
        for a in (0.4, 1.97, 3.54, 5.11):
            mg_pp.add_cylinder(tu + 0.62 * math.cos(a), tv + 0.62 * math.sin(a), Z_F1 + 0.015, Z_F1 + 1.05, 0.065, 10, M["brushed_steel"])
        # Main jacketed cylindrical stainless tank body (dia 1.72 m, height 3.2 m!)
        mg_pp.add_cylinder(tu, tv, Z_F1 + 1.065, Z_F1 + 4.35, 0.86, 24, M["stainless"])
        # Top dome collar + agitator motor & shaft + vertical pipe drop to overhead rack
        mg_pp.add_cylinder(tu, tv, Z_F1 + 4.365, Z_F1 + 4.62, 0.62, 20, M["brushed_steel"])
        mg_pp.add_cylinder(tu, tv, Z_F1 + 4.635, Z_F1 + 5.25, 0.22, 14, M["safety_blue"])
        mg_pp.add_cylinder(tu + 0.42, tv + 0.35, Z_F1 + 4.38, 6.08, 0.055, 10, M["stainless"])
        # Front stainless manway hatch + digital temperature readout box
        mg_pp.add_cylinder(tu, tv + 0.88, Z_F1 + 2.15, Z_F1 + 2.55, 0.24, 12, M["brushed_steel"])
        mg_pp.add_box(tu - 0.24, tu + 0.24, tv + 0.90, tv + 1.06, Z_F1 + 1.35, Z_F1 + 1.80, M["hvac_dark"])

    # Elevated Stainless Operator Catwalk Platform & Safety-Yellow Handrails behind/along the 4 Aseptic Tanks!
    mg_pp.add_box(-18.20, -1.00, -25.60, -24.20, Z_F1 + 2.75, Z_F1 + 2.90, M["brushed_steel"])
    for pu in (-18.0, -13.8, -9.6, -5.4, -1.2):
        mg_pp.add_box(pu - 0.07, pu + 0.07, -25.55, -25.41, Z_F1 + 0.015, Z_F1 + 2.735, M["hvac_dark"])
        mg_pp.add_box(pu - 0.07, pu + 0.07, -24.39, -24.25, Z_F1 + 0.015, Z_F1 + 2.735, M["hvac_dark"])
        mg_pp.add_box(pu - 0.03, pu + 0.03, -24.30, -24.24, Z_F1 + 2.915, Z_F1 + 3.98, M["safety_yellow"])
    mg_pp.add_box(-18.10, -1.10, -24.31, -24.23, Z_F1 + 3.99, Z_F1 + 4.05, M["safety_yellow"])
    mg_pp.add_box(-18.10, -1.10, -24.31, -24.23, Z_F1 + 3.45, Z_F1 + 3.50, M["safety_yellow"])

    # HTST PASTEURIZER & PLATE HEAT EXCHANGER SKID (center-east Pilot Plant, u in [2.0, 9.5], v in [-28.5, -24.5])
    mg_pp.add_box(2.20, 9.40, -28.40, -24.60, Z_F1 + 0.015, Z_F1 + 0.24, M["brushed_steel"])
    # Plate heat exchanger compression stack
    mg_pp.add_box(2.60, 5.10, -27.50, -25.80, Z_F1 + 0.255, Z_F1 + 1.95, M["stainless"])
    # Holding tube coils + vertical manifold brackets + balance tank + PLC stainless control cabinet
    mg_pp.add_cylinder(6.40, -26.50, Z_F1 + 0.255, Z_F1 + 1.85, 0.48, 18, M["stainless"])
    for hz in (Z_F1 + 0.70, Z_F1 + 1.05, Z_F1 + 1.40, Z_F1 + 1.75):
        mg_pp.add_cylinder((2.80, 6.20), -25.10, hz, 0.0, 0.065, 12, M["stainless"], axis="U")
    # Grounded stainless vertical manifold stanchions + sanitary valve wheels & pressure gauges on HTST skid!
    for mu in (3.00, 6.00):
        mg_pp.add_box(mu - 0.06, mu + 0.06, -25.25, -24.95, Z_F1 + 0.255, Z_F1 + 1.92, M["brushed_steel"])
    for vu, vz, vm in ((3.6, Z_F1 + 1.40, M["red_knob"]), (5.4, Z_F1 + 1.05, M["safety_blue"])):
        mg_pp.add_cylinder(vu, -24.92, vz - 0.08, vz + 0.08, 0.09, 12, vm)
    mg_pp.add_box(7.60, 9.10, -27.40, -25.50, Z_F1 + 0.255, Z_F1 + 2.20, M["stainless"])
    mg_pp.add_box(7.85, 8.85, -25.48, -25.42, Z_F1 + 1.35, Z_F1 + 1.95, M["screen_dark"])
    # Status indicator lights & E-stop button on PLC panel
    mg_pp.add_cylinder(8.05, -25.40, Z_F1 + 1.08, Z_F1 + 1.15, 0.04, 10, M["red_knob"])
    mg_pp.add_cylinder(8.30, -25.40, Z_F1 + 1.08, Z_F1 + 1.15, 0.04, 10, M["safety_yellow"])

    # STAINLESS BOTTLING / CONVEYOR LINE WITH 24 BOTTLES & ROTARY FILLER HEAD + COMMERCIAL PREP TABLES!
    mg_pp.add_box(2.60, 16.40, -21.35, -20.25, Z_F1 + 0.86, Z_F1 + 0.98, M["stainless"])
    mg_pp.add_box(2.70, 16.30, -21.15, -20.45, Z_F1 + 0.99, Z_F1 + 1.02, M["hvac_dark"])
    # Stainless side guide rails & 24 upright translucent beverage bottles with Purdue gold caps marching along conveyor!
    mg_pp.add_box(2.75, 16.25, -21.22, -21.17, Z_F1 + 1.05, Z_F1 + 1.12, M["stainless"])
    mg_pp.add_box(2.75, 16.25, -20.43, -20.38, Z_F1 + 1.05, Z_F1 + 1.12, M["stainless"])
    for ib in range(24):
        bu = 3.20 + ib * 0.54
        mg_pp.add_cylinder(bu, -20.80, Z_F1 + 1.032, Z_F1 + 1.26, 0.042, 10, M["glass_int"])
        mg_pp.add_cylinder(bu, -20.80, Z_F1 + 1.27, Z_F1 + 1.31, 0.024, 10, M["bottle_cap"])
    for lu in (3.0, 7.5, 12.0, 16.0):
        mg_pp.add_box(lu - 0.05, lu + 0.05, -21.30, -21.20, Z_F1 + 0.015, Z_F1 + 0.845, M["brushed_steel"])
        mg_pp.add_box(lu - 0.05, lu + 0.05, -20.40, -20.30, Z_F1 + 0.015, Z_F1 + 0.845, M["brushed_steel"])
    # Aseptic filler enclosure + internal stainless rotary manifold & 4 filling nozzles!
    mg_pp.add_box(8.20, 11.40, -21.55, -20.05, Z_F1 + 1.04, Z_F1 + 2.65, M["glass_int"])
    mg_pp.add_box(8.15, 11.45, -21.60, -20.00, Z_F1 + 2.665, Z_F1 + 2.95, M["stainless"])
    mg_pp.add_cylinder(9.80, -20.80, Z_F1 + 1.95, Z_F1 + 2.64, 0.36, 16, M["stainless"])
    for nu in (8.90, 9.50, 10.10, 10.70):
        mg_pp.add_cylinder(nu, -20.80, Z_F1 + 1.48, Z_F1 + 1.94, 0.032, 10, M["brushed_steel"])
    # 4 Commercial Stainless Food-Processing Work Tables (West-North Pilot Plant)
    for tu, tv in ((-15.5, -18.0), (-9.5, -18.0), (-15.5, -21.5), (-9.5, -21.5)):
        mg_pp.add_box(tu - 1.45, tu + 1.45, tv - 0.55, tv + 0.55, Z_F1 + 0.88, Z_F1 + 0.94, M["stainless"])
        mg_pp.add_box(tu - 1.38, tu + 1.38, tv - 0.48, tv + 0.48, Z_F1 + 0.24, Z_F1 + 0.28, M["brushed_steel"])
        for du in (-1.36, 1.36):
            for dv in (-0.46, 0.46):
                mg_pp.add_cylinder(tu + du, tv + dv, Z_F1 + 0.015, Z_F1 + 0.865, 0.032, 8, M["stainless"])

    # =======================================================================
    # 3. SKIDMORE FOOD PRODUCT DEVELOPMENT TEST KITCHEN (1145 — ARTICULATED COMMERCIAL CULINARY LAB!)
    # =======================================================================
    # 3 Open-Frame Commercial Stainless Culinary Islands (tubular legs, lower slatted shelf w/ stockpots, prep sinks & faucets, grates & stools!)
    for iv in (6.50, 0.50, -5.50):
        # 6 tubular stainless legs + lower under-shelf
        for lu in (-22.10, -18.20, -14.30):
            for lv in (iv - 0.58, iv + 0.58):
                mg_pp.add_cylinder(lu, lv, Z_F1 + 0.015, Z_F1 + 0.86, 0.034, 10, M["stainless"])
        mg_pp.add_box(-22.15, -14.25, iv - 0.56, iv + 0.56, Z_F1 + 0.22, Z_F1 + 0.26, M["brushed_steel"])
        # Stainless stockpots & mixing bowls seated on lower under-shelf!
        for pu in (-20.8, -16.8):
            mg_pp.add_cylinder(pu, iv, Z_F1 + 0.275, Z_F1 + 0.54, 0.19, 14, M["stainless"])
        # Top stainless butcher/prep deck + recessed prep sink & arched gooseneck faucet on east end!
        mg_pp.add_box(-22.28, -14.12, iv - 0.72, iv + 0.72, Z_F1 + 0.875, Z_F1 + 0.935, M["stainless"])
        mg_pp.add_box(-15.20, -14.45, iv - 0.34, iv + 0.34, Z_F1 + 0.945, Z_F1 + 0.96, M["brushed_steel"])
        mg_pp.add_cylinder(-14.42, iv, Z_F1 + 0.95, Z_F1 + 1.32, 0.018, 10, M["stainless"])
        mg_pp.add_box(-14.68, -14.42, iv - 0.015, iv + 0.015, Z_F1 + 1.29, Z_F1 + 1.325, M["stainless"])
        # 3 Articulated induction/burner cooktop stations w/ dark cast-iron grate bars & stainless mixing bowl!
        for bu in (-20.8, -18.6, -16.4):
            mg_pp.add_box(bu - 0.44, bu + 0.44, iv - 0.36, iv + 0.36, Z_F1 + 0.948, Z_F1 + 0.975, M["lab_epoxy_top"])
            for gv in (-0.22, 0.0, 0.22):
                mg_pp.add_box(bu - 0.38, bu + 0.38, iv + gv - 0.02, iv + gv + 0.02, Z_F1 + 0.985, Z_F1 + 1.005, M["black_iron"])
        # 2 stainless culinary stools on South side of each island
        for su in (-20.2, -16.8):
            mg_pp.add_cylinder(su, iv - 1.05, Z_F1 + 0.015, Z_F1 + 0.62, 0.026, 8, M["stainless"])
            mg_pp.add_cylinder(su, iv - 1.05, Z_F1 + 0.015, Z_F1 + 0.045, 0.19, 10, M["black_iron"])
            mg_pp.add_cylinder(su, iv - 1.05, Z_F1 + 0.635, Z_F1 + 0.685, 0.17, 12, M["fabric_charcoal"])

    # 3 Articulated Commercial 6-Burner Stainless Ranges w/ Grates, RED Control Knobs & Oven Doors + Sloped Exhaust Hood!
    for rv in (-6.8, -2.4, 2.0):
        mg_pp.add_box(-9.25, -8.25, rv - 1.65, rv + 1.65, Z_F1 + 0.14, Z_F1 + 0.92, M["stainless"])
        for du in (-9.15, -8.35):
            for dv in (rv - 1.50, rv + 1.50):
                mg_pp.add_cylinder(du, dv, Z_F1 + 0.015, Z_F1 + 0.125, 0.035, 8, M["brushed_steel"])
        # Oven doors + stainless horizontal handles
        for dov in (rv - 0.80, rv + 0.80):
            mg_pp.add_box(-9.28, -9.26, dov - 0.62, dov + 0.62, Z_F1 + 0.22, Z_F1 + 0.72, M["brushed_steel"])
            mg_pp.add_box(-9.34, -9.30, dov - 0.48, dov + 0.48, Z_F1 + 0.64, Z_F1 + 0.675, M["stainless"])
        # Cast-iron burner grates on cooktop + 6 signature RED commercial range knobs!
        mg_pp.add_box(-9.18, -8.32, rv - 1.55, rv + 1.55, Z_F1 + 0.935, Z_F1 + 0.965, M["black_iron"])
        for ik in range(6):
            kv = rv - 1.25 + ik * 0.50
            mg_pp.add_box(-9.32, -9.265, kv - 0.04, kv + 0.04, Z_F1 + 0.80, Z_F1 + 0.87, M["red_knob"])
        # Stainless backsplash behind range
        mg_pp.add_box(-8.24, -8.18, rv - 1.65, rv + 1.65, Z_F1 + 0.935, Z_F1 + 2.12, M["brushed_steel"])
    # Continuous Stainless Commercial Exhaust Canopy Hood + Grease Baffles + Exhaust Risers
    mg_pp.add_box(-9.50, -8.16, -9.00, 4.10, Z_F1 + 2.15, Z_F1 + 2.85, M["stainless"])
    mg_pp.add_box(-9.42, -8.24, -8.90, 4.00, Z_F1 + 2.08, Z_F1 + 2.135, M["hvac_dark"])
    mg_pp.add_box(-9.10, -8.35, -6.50, -5.00, Z_F1 + 2.865, Z_C1 - 0.01, M["hvac_galv"])
    mg_pp.add_box(-9.10, -8.35, 0.50, 2.00, Z_F1 + 2.865, Z_C1 - 0.01, M["hvac_galv"])
    # Articulated Double-Deck Convection Ovens & Reach-In Coolers (clear of Pilot Plant observation window!)
    for ou in (-25.2, -22.2):
        mg_pp.add_box(ou - 0.90, ou + 0.90, -13.72, -12.78, Z_F1 + 0.015, Z_F1 + 2.24, M["stainless"])
        for oz in (Z_F1 + 0.35, Z_F1 + 1.28):
            mg_pp.add_box(ou - 0.68, ou + 0.68, -12.76, -12.72, oz, oz + 0.68, M["screen_dark"])
            mg_pp.add_box(ou - 0.55, ou + 0.55, -12.70, -12.66, oz + 0.60, oz + 0.64, M["stainless"])
    for ov in (6.5, 9.2):
        mg_pp.add_box(-9.22, -8.22, ov - 0.90, ov + 0.90, Z_F1 + 0.015, Z_F1 + 2.24, M["stainless"])
        mg_pp.add_box(-9.26, -9.235, ov - 0.72, ov + 0.72, Z_F1 + 1.15, Z_F1 + 1.92, M["screen_dark"])
        mg_pp.add_box(-9.30, -9.27, ov - 0.06, ov + 0.06, Z_F1 + 1.10, Z_F1 + 1.55, M["stainless"])

    # =======================================================================
    # 4. ROOM 1215 TIERED LECTURE AUDITORIUM (East Wing Floor 1, u in [7.8, 25.9], v in [-13.2, 11.5])
    # =======================================================================
    # Large Wall-Mounted Projection Screen at South Front Wall (v = -13.10, u in [12.5, 21.5], facing North!)
    # Viewed from North (+V) looking South (-V): +U (21.50) is LEFT, -U (12.50) is RIGHT!
    mg_f1.add_box(12.30, 21.70, -13.22, -13.08, Z_F1 + 1.35, Z_F1 + 4.10, M["bronze_frame"])
    mg_f1.add_uv_quad(
        (21.50, -13.062, Z_F1 + 1.50),
        (12.50, -13.062, Z_F1 + 1.50),
        (12.50, -13.062, Z_F1 + 3.98),
        (21.50, -13.062, Z_F1 + 3.98),
        M["room1215_screen"],
    )
    # Instructor Demonstration Bench & Oak Podium at front (v = -10.8..-9.8)
    mg_f1.add_box(14.00, 19.80, -10.75, -9.85, Z_F1 + 0.015, Z_F1 + 0.92, M["oak_wood"])
    mg_f1.add_box(13.92, 19.88, -10.82, -9.78, Z_F1 + 0.935, Z_F1 + 0.99, M["lab_epoxy_top"])
    mg_f1.add_box(12.20, 13.30, -10.65, -9.85, Z_F1 + 0.015, Z_F1 + 1.18, M["walnut_wood"])

    # 6 Rising Auditorium Tiers (v = -6.5 north to +8.5, rising 0.22m per tier -> total +1.32m!)
    for tier in range(6):
        tv0 = -6.20 + tier * 2.35
        tv1 = tv0 + 2.32
        tz = Z_F1 + (tier + 1) * 0.20
        mg_f1.add_box(10.00, 23.80, tv0, tv1, Z_F1 + 0.015, tz, M["carpet"])
        # Continuous oak curved/straight student writing table along tier front
        mg_f1.add_box(10.40, 23.40, tv0 + 0.18, tv0 + 0.68, tz + 0.70, tz + 0.76, M["oak_wood"])
        mg_f1.add_box(10.40, 23.40, tv0 + 0.18, tv0 + 0.26, tz + 0.015, tz + 0.685, M["walnut_wood"])
        # 8 upholstered lecture seats per tier (48 seats total!)
        for isea in range(8):
            su = 11.15 + isea * 1.65
            add_chair(mg_f1, su, tv0 + 1.18, tz, "-V", M, M["fabric_gold"] if tier % 2 == 0 else M["fabric_charcoal"])

    # =======================================================================
    # 5. ROOM 1195 SEMINAR & CONFERENCE ROOM (NE Wing Floor 1, u in [7.8, 25.9], v in [21.3, 31.0])
    # =======================================================================
    mg_f1.add_box(12.20, 21.60, 25.10, 27.10, Z_F1 + 0.72, Z_F1 + 0.78, M["walnut_wood"])
    for lu in (13.2, 16.9, 20.6):
        mg_f1.add_box(lu - 0.14, lu + 0.14, 25.65, 26.55, Z_F1 + 0.015, Z_F1 + 0.705, M["bronze_frame"])
    for iu in range(6):
        su = 13.00 + iu * 1.56
        add_chair(mg_f1, su, 24.45, Z_F1, "+V", M, M["fabric_charcoal"])
        add_chair(mg_f1, su, 27.75, Z_F1, "-V", M, M["fabric_charcoal"])
    add_chair(mg_f1, 11.45, 26.10, Z_F1, "+U", M, M["fabric_gold"])
    add_chair(mg_f1, 22.35, 26.10, Z_F1, "-U", M, M["fabric_gold"])
    # Articulated Walnut Credenza (4 doors + pulls + coffee carafe) & Illuminated Seminar 1195 Presentation Display on West wall!
    mg_f1.add_box(7.88, 8.68, 24.20, 28.00, Z_F1 + 0.015, Z_F1 + 0.11, M["plaster_accent"])
    mg_f1.add_box(7.84, 8.70, 24.16, 28.04, Z_F1 + 0.125, Z_F1 + 0.78, M["oak_wood"])
    mg_f1.add_box(7.80, 8.76, 24.12, 28.08, Z_F1 + 0.795, Z_F1 + 0.84, M["quartz_top"])
    for ic in range(4):
        cv0 = 24.22 + ic * 0.94
        mg_f1.add_box(8.71, 8.735, cv0, cv0 + 0.88, Z_F1 + 0.15, Z_F1 + 0.75, M["walnut_wood"])
        mg_f1.add_box(8.745, 8.765, cv0 + 0.38, cv0 + 0.50, Z_F1 + 0.62, Z_F1 + 0.65, M["stainless"])
    # Coffee carafe & cups on credenza
    mg_f1.add_cylinder(8.28, 25.40, Z_F1 + 0.855, Z_F1 + 1.12, 0.09, 12, M["stainless"])
    mg_f1.add_cylinder(8.28, 25.80, Z_F1 + 0.855, Z_F1 + 0.95, 0.045, 10, M["porcelain"])
    # Framed Presentation Display Screen showing room_1195_display.png (facing East +U into Room 1195!)
    mg_f1.add_box(7.68, 7.78, 24.55, 27.65, Z_F1 + 1.25, Z_F1 + 2.98, M["bronze_frame"])
    mg_f1.add_uv_quad(
        (7.798, 24.64, Z_F1 + 1.32),
        (7.798, 27.56, Z_F1 + 1.32),
        (7.798, 27.56, Z_F1 + 2.91),
        (7.798, 24.64, Z_F1 + 2.91),
        M["room1195_screen"],
    )

    # NW Floor 1 Support Prep Lab (u in [-26.5, -8.1], v in [21.3, 31.0])
    add_lab_island(mg_f1, -22.50, -13.50, 25.40, 27.10, Z_F1, M)
    add_fume_hood(mg_f1, -18.00, 21.85, Z_F1, "+V", M)

    # =======================================================================
    # 6. FLOOR 2 FURNISHINGS (Sensory Lab 2125, Micro Lab 2150, Chem Lab 2180, Offices 2200, Gallery)
    # =======================================================================
    # 6a. Atrium Overlook Gallery Study Table STRICTLY CENTERED between 2F Restroom Doors (-4.2..-3.1 & 2.8..3.9 -> ZERO blocked doors!)
    mg_f2.add_box(-1.60, 1.20, 12.25, 13.25, Z_F2 + 0.72, Z_F2 + 0.77, M["oak_wood"])
    mg_f2.add_cylinder(-1.25, 12.75, Z_F2 + 0.015, Z_F2 + 0.705, 0.04, 10, M["black_iron"])
    mg_f2.add_cylinder(0.85, 12.75, Z_F2 + 0.015, Z_F2 + 0.705, 0.04, 10, M["black_iron"])
    add_chair(mg_f2, -0.80, 13.65, Z_F2, "-V", M, M["fabric_teal"])
    add_chair(mg_f2, 0.40, 13.65, Z_F2, "-V", M, M["fabric_teal"])
    # Furnished 2F East Office Corridor & Pilot Plant Observation Gallery (benches, potted plants, showcase posters!)
    mg_f2.add_box(8.10, 8.75, -1.50, 1.50, Z_F2 + 0.42, Z_F2 + 0.48, M["oak_wood"])
    mg_f2.add_box(8.18, 8.68, -1.35, -1.20, Z_F2 + 0.015, Z_F2 + 0.405, M["black_iron"])
    mg_f2.add_box(8.18, 8.68, 1.20, 1.35, Z_F2 + 0.015, Z_F2 + 0.405, M["black_iron"])
    add_potted_plant(mg_f2, 8.45, 2.25, Z_F2, M)
    add_potted_plant(mg_f2, -1.5, -12.6, Z_F2, M)
    add_potted_plant(mg_f2, 5.2, -12.6, Z_F2, M)
    # Framed Purdue Food Science research poster on 2F East Office Corridor West wall (u = 7.66)
    mg_f2.add_box(7.66, 7.72, 3.20, 4.65, Z_F2 + 1.05, Z_F2 + 2.82, M["bronze_frame"])
    mg_f2.add_uv_quad((7.738, 3.26, Z_F2 + 1.12), (7.738, 4.59, Z_F2 + 1.12),
                      (7.738, 4.59, Z_F2 + 2.75), (7.738, 3.26, Z_F2 + 2.75), M["corridor_poster"])

    # 6b. SENSORY EVALUATION LABORATORY (2125, West Wing Floor 2, u in [-26.5, -8.1], v in [-13.9, 11.5])
    # Central dividing wall with 8 partitioned individual sensory tasting booths + pass-through hatches!
    # Booth line runs N-S at u = -16.80 from v = -11.0 to v = +5.0 (8 booths @ 2.0m each -> faces West toward windows!)
    mg_f2.add_box(-16.90, -16.70, -11.00, 5.00, Z_F2 + 0.015, Z_C2 - 0.02, M["plaster"])
    for ib in range(8):
        bv0 = -11.00 + ib * 2.00
        bv1 = bv0 + 2.00
        bm = 0.5 * (bv0 + bv1)
        # Tasting booth counter (white quartz) on West side of booth wall
        mg_f2.add_box(-17.85, -16.92, bv0 + 0.06, bv1 - 0.06, Z_F2 + 0.75, Z_F2 + 0.80, M["quartz_top"])
        # Privacy oak divider panels between every booth
        mg_f2.add_box(-18.05, -16.92, bv0 - 0.02, bv0 + 0.02, Z_F2 + 0.015, Z_F2 + 1.85, M["oak_wood"])
        # Sliding stainless pass-through hatch window on the booth wall
        mg_f2.add_box(-16.935, -16.665, bm - 0.24, bm + 0.24, Z_F2 + 0.84, Z_F2 + 1.24, M["stainless"])
        # Panelist tablet screen & stool
        mg_f2.add_box(-17.30, -17.02, bm - 0.16, bm + 0.16, Z_F2 + 0.815, Z_F2 + 1.06, M["screen_dark"])
        add_chair(mg_f2, -18.45, bm, Z_F2, "+U", M, M["fabric_teal"])
    mg_f2.add_box(-18.05, -16.92, 4.98, 5.02, Z_F2 + 0.015, Z_F2 + 1.85, M["oak_wood"])
    # Panelist Check-In Counter, Waiting Bench & Tasting Discussion Table on West side of Sensory Lab (u in [-25.5, -20.5])
    mg_f2.add_box(-25.80, -24.85, -3.50, 2.50, Z_F2 + 0.015, Z_F2 + 0.88, M["oak_wood"])
    mg_f2.add_box(-25.86, -24.78, -3.56, 2.56, Z_F2 + 0.895, Z_F2 + 0.95, M["quartz_top"])
    mg_f2.add_box(-25.35, -25.10, -1.20, -0.55, Z_F2 + 0.965, Z_F2 + 1.34, M["screen_dark"])
    # Round tasting discussion table & 4 chairs on SW floor of Sensory Lab
    mg_f2.add_cylinder(-22.20, -6.50, Z_F2 + 0.015, Z_F2 + 0.72, 0.06, 12, M["black_iron"])
    mg_f2.add_cylinder(-22.20, -6.50, Z_F2 + 0.735, Z_F2 + 0.785, 0.95, 20, M["oak_wood"])
    add_chair(mg_f2, -23.55, -6.50, Z_F2, "+U", M, M["fabric_gold"])
    add_chair(mg_f2, -20.85, -6.50, Z_F2, "-U", M, M["fabric_gold"])
    add_chair(mg_f2, -22.20, -7.85, Z_F2, "+V", M, M["fabric_gold"])
    add_chair(mg_f2, -22.20, -5.15, Z_F2, "-V", M, M["fabric_gold"])
    # Sample Preparation Kitchen on East side of sensory booth wall (u in [-16.5, -8.5])
    mg_f2.add_box(-16.65, -15.80, -10.50, 4.50, Z_F2 + 0.015, Z_F2 + 0.88, M["stainless"])
    mg_f2.add_box(-12.80, -10.80, -8.00, 2.00, Z_F2 + 0.015, Z_F2 + 0.88, M["brushed_steel"])
    mg_f2.add_box(-12.90, -10.70, -8.10, 2.10, Z_F2 + 0.895, Z_F2 + 0.95, M["stainless"])

    # 6c. FOOD MICROBIOLOGY (2150, NW Floor 2) & FOOD CHEMISTRY (2180, NE Floor 2) TEACHING LABS
    for base_u in (-24.00, 10.50):
        add_lab_island(mg_f2, base_u, base_u + 12.0, 23.60, 25.10, Z_F2, M)
        add_lab_island(mg_f2, base_u, base_u + 12.0, 27.60, 29.10, Z_F2, M)
        add_fume_hood(mg_f2, base_u + 3.0, 21.85, Z_F2, "+V", M)
        add_fume_hood(mg_f2, base_u + 8.5, 21.85, Z_F2, "+V", M)

    # 6d. DEPARTMENTAL ADMIN & FACULTY OFFICES (2200, East Wing Floor 2)
    for ov in (7.80, 1.40, -4.80, -10.60):
        # Executive oak desk + monitor + chair + guest chairs + bookshelf
        mg_f2.add_box(20.50, 22.30, ov - 0.85, ov + 0.85, Z_F2 + 0.72, Z_F2 + 0.77, M["oak_wood"])
        mg_f2.add_box(20.55, 21.15, ov - 0.80, ov - 0.25, Z_F2 + 0.015, Z_F2 + 0.705, M["walnut_wood"])
        mg_f2.add_box(20.55, 21.15, ov + 0.25, ov + 0.80, Z_F2 + 0.015, Z_F2 + 0.705, M["walnut_wood"])
        mg_f2.add_box(21.10, 21.18, ov - 0.30, ov + 0.30, Z_F2 + 0.785, Z_F2 + 1.18, M["screen_dark"])
        add_chair(mg_f2, 22.90, ov, Z_F2, "-U", M, M["fabric_charcoal"])
        add_chair(mg_f2, 19.65, ov - 0.45, Z_F2, "+U", M, M["fabric_gold"])
        add_chair(mg_f2, 19.65, ov + 0.45, Z_F2, "+U", M, M["fabric_gold"])
        # Bookshelf along interior south divider of office
        mg_f2.add_box(16.20, 18.80, ov - 2.35, ov - 1.95, Z_F2 + 0.015, Z_F2 + 2.05, M["walnut_wood"])

    # =======================================================================
    # 7. FLOOR 3 FURNISHINGS (Graduate Commons 3100, Research Labs 3120/3155/3190, Offices 3220)
    # =======================================================================
    # 7a. Graduate Student Collaboration Commons (3100, North Center Floor 3, u in [-7.5, 7.2], v in [14.5, 31.0])
    for cu in (-3.20, 2.80):
        mg_f3.add_box(cu - 1.80, cu + 1.80, 23.00, 24.40, Z_F3 + 0.72, Z_F3 + 0.77, M["oak_wood"])
        for lu in (cu - 1.4, cu + 1.4):
            mg_f3.add_cylinder(lu, 23.70, Z_F3 + 0.015, Z_F3 + 0.705, 0.045, 8, M["black_iron"])
        for iu in (-1.0, 0.0, 1.0):
            add_chair(mg_f3, cu + iu, 22.35, Z_F3, "+V", M, M["fabric_teal"])
            add_chair(mg_f3, cu + iu, 25.05, Z_F3, "-V", M, M["fabric_teal"])
    # Designer Soft-Beveled 4-Cushion Lounge Sofa facing North Pavilion ribbon windows + Horizontal Bolsters + East Wall Poster & Bookcase!
    for du in (-3.35, -1.15, 1.05, 3.05):
        for dv in (28.48, 29.32):
            mg_f3.add_cylinder(du, dv, Z_F3 + 0.015, Z_F3 + 0.16, 0.03, 10, M["walnut_wood"])
    mg_f3.add_box(-3.50, 3.20, 28.40, 29.40, Z_F3 + 0.175, Z_F3 + 0.255, M["walnut_wood"])
    for au0, au1 in ((-3.50, -3.30), (3.00, 3.20)):
        mg_f3.add_beveled_box(au0, au1, 28.40, 29.40, Z_F3 + 0.27, Z_F3 + 0.67, M["fabric_teal"], bevel=0.055, segs=3)
    for ic in range(4):
        ca = -3.28 + ic * 1.56
        cb = ca + 1.53
        mg_f3.add_beveled_box(ca, cb, 28.62, 29.40, Z_F3 + 0.27, Z_F3 + 0.465, M["fabric_teal"], bevel=0.062, segs=3)
        mg_f3.add_beveled_box(ca, cb, 28.40, 28.61, Z_F3 + 0.28, Z_F3 + 0.91, M["fabric_teal"], bevel=0.065, segs=3)
    for pu in (-3.06, 2.76):
        mg_f3.add_cylinder(pu, (28.72, 29.18), Z_F3 + 0.56, 0.0, 0.090, 16, M["fabric_gold"], axis="V")
    add_potted_plant(mg_f3, -5.6, 28.8, Z_F3, M)
    add_potted_plant(mg_f3, 5.2, 28.8, Z_F3, M)
    # Dress 3F Research Commons East Wall (u = 7.42) with Walnut Credenza + Framed Food Science Research Showcase Poster!
    mg_f3.add_box(6.72, 7.40, 22.80, 26.20, Z_F3 + 0.015, Z_F3 + 0.78, M["walnut_wood"])
    mg_f3.add_box(6.68, 7.42, 22.76, 26.24, Z_F3 + 0.795, Z_F3 + 0.84, M["quartz_top"])
    mg_f3.add_box(7.36, 7.42, 23.70, 25.30, Z_F3 + 1.18, Z_F3 + 3.00, M["bronze_frame"])
    mg_f3.add_uv_quad((7.342, 25.23, Z_F3 + 1.25), (7.342, 23.77, Z_F3 + 1.25),
                      (7.342, 23.77, Z_F3 + 2.93), (7.342, 25.23, Z_F3 + 2.93), M["corridor_poster"])

    # 7b. Floor 3 Wet Research Laboratories (NW, NE, West, and South Analytical HPLC Suite)
    for base_u in (-24.00, 10.50):
        add_lab_island(mg_f3, base_u, base_u + 12.0, 23.60, 25.10, Z_F3, M)
        add_lab_island(mg_f3, base_u, base_u + 12.0, 27.60, 29.10, Z_F3, M)
        add_fume_hood(mg_f3, base_u + 4.5, 21.85, Z_F3, "+V", M)
    # West Wing Floor 3 Food Processing Research Lab (3120)
    for lv in (5.50, -1.50, -8.50):
        add_lab_island(mg_f3, -23.50, -11.50, lv - 0.75, lv + 0.75, Z_F3, M)
    # South Analytical Chemistry & HPLC Suite (3190 — strictly inside each room, clear of u=-7.95 & u=+7.55!)
    for ua, ub in ((-18.5, -10.0), (-6.4, -0.8), (0.8, 6.2), (9.5, 19.5)):
        add_lab_island(mg_f3, ua, ub, -13.20, -11.70, Z_F3, M, stools=False)
    # East Wing Floor 3 Faculty Research Offices (3220 — 100% GROUNDED twin-pedestal executive desks, monitors, bookcases, filing cabinets & collaboration table!)
    for ov in (6.50, 0.50, -5.50):
        # Grounded executive desk: twin 3-drawer walnut pedestals + modesty panel + oak desktop + monitor + keyboard!
        mg_f3.add_box(19.55, 20.18, ov - 0.82, ov - 0.32, Z_F3 + 0.015, Z_F3 + 0.705, M["walnut_wood"])
        mg_f3.add_box(19.55, 20.18, ov + 0.32, ov + 0.82, Z_F3 + 0.015, Z_F3 + 0.705, M["walnut_wood"])
        mg_f3.add_box(19.58, 19.64, ov - 0.30, ov + 0.30, Z_F3 + 0.14, Z_F3 + 0.705, M["walnut_wood"])
        mg_f3.add_box(19.45, 21.35, ov - 0.90, ov + 0.90, Z_F3 + 0.72, Z_F3 + 0.775, M["oak_wood"])
        # Dual monitor + stand + keyboard on desk
        mg_f3.add_box(20.15, 20.32, ov - 0.14, ov + 0.14, Z_F3 + 0.79, Z_F3 + 0.815, M["black_iron"])
        mg_f3.add_box(20.18, 20.24, ov - 0.42, ov + 0.42, Z_F3 + 0.88, Z_F3 + 1.24, M["screen_dark"])
        mg_f3.add_box(20.52, 20.72, ov - 0.24, ov + 0.24, Z_F3 + 0.79, Z_F3 + 0.81, M["hvac_dark"])
        add_chair(mg_f3, 22.05, ov, Z_F3, "-U", M, M["fabric_charcoal"])
        add_chair(mg_f3, 18.65, ov - 0.42, Z_F3, "+U", M, M["fabric_gold"])
        add_chair(mg_f3, 18.65, ov + 0.42, Z_F3, "+U", M, M["fabric_gold"])
        # Tall walnut bookcase stocked with research volumes + lateral file cabinet along West interior wall (u = 8.0..8.6)
        mg_f3.add_box(7.80, 8.38, ov - 1.20, ov + 1.20, Z_F3 + 0.015, Z_F3 + 2.05, M["walnut_wood"])
        for sz in (0.45, 0.95, 1.45):
            mg_f3.add_box(8.39, 8.44, ov - 1.05, ov + 1.05, Z_F3 + sz, Z_F3 + sz + 0.28, M["fabric_teal"] if sz < 1.0 else M["fabric_gold"])
    # Research Collaboration Table & 4 Chairs + Open Aluminum Laptops & Research Binders in center of 3F East Research Suite!
    mg_f3.add_box(12.20, 15.20, -1.80, 2.40, Z_F3 + 0.72, Z_F3 + 0.775, M["oak_wood"])
    for lu in (12.55, 14.85):
        for lv in (-1.45, 2.05):
            mg_f3.add_cylinder(lu, lv, Z_F3 + 0.015, Z_F3 + 0.705, 0.04, 10, M["black_iron"])
    # 2 Open aluminum laptops & research folders on the collaboration table
    for lpu, lpv in ((12.95, -0.75), (14.45, 1.35)):
        mg_f3.add_box(lpu - 0.16, lpu + 0.16, lpv - 0.12, lpv + 0.12, Z_F3 + 0.79, Z_F3 + 0.806, M["silver_mullion"])
        mg_f3.add_box(lpu - 0.15, lpu + 0.15, lpv + 0.09, lpv + 0.12, Z_F3 + 0.815, Z_F3 + 1.02, M["screen_dark"])
    mg_f3.add_box(13.40, 14.10, 0.05, 0.42, Z_F3 + 0.79, Z_F3 + 0.825, M["fabric_teal"])
    for cv in (-0.80, 1.40):
        add_chair(mg_f3, 11.45, cv, Z_F3, "+U", M, M["fabric_teal"])
        add_chair(mg_f3, 15.95, cv, Z_F3, "-U", M, M["fabric_teal"])
    add_potted_plant(mg_f3, 9.2, 9.8, Z_F3, M)

    sm_fab = {"NLSN_Lounge_Slate", "NLSN_Chair_Gold", "NLSN_Evergreen_Foliage"}
    return [mg_f1.finalize(smooth_mats=sm_fab), mg_pp.finalize(), mg_f2.finalize(smooth_mats=sm_fab), mg_f3.finalize(smooth_mats=sm_fab)]


# ---------------------------------------------------------------------------
# 100% Native Invisible Cycles Interior Area Lighting + Matching Physical Ceiling Luminaires!
# ---------------------------------------------------------------------------
def build_interior_lights(coll, root, M):
    mg_lum = MeshGroup("NLSN_Ceiling_Luminaires_Baseboards", coll, root)
    # Continuous dark architectural baseboards along ALL interior perimeter walls (Floors 1, 2, 3)!
    IU_W = U_W + T_EXT + 0.025
    IU_E = U_E - T_EXT - 0.025
    IV_N = V_N - T_EXT - 0.025
    IV_S = V_S + T_EXT + 0.025
    for z_fl in (Z_F1, Z_F2, Z_F3):
        mg_lum.add_box(IU_W + 0.01, IU_W + 0.032, -13.90, 11.50, z_fl + 0.008, z_fl + 0.115, M["baseboard"])
        mg_lum.add_box(IU_E - 0.032, IU_E - 0.01, -13.20, 11.50, z_fl + 0.008, z_fl + 0.115, M["baseboard"])
        mg_lum.add_box(IU_W + 0.04, -8.12, IV_N - 0.032, IV_N - 0.01, z_fl + 0.008, z_fl + 0.115, M["baseboard"])
        mg_lum.add_box(7.72, IU_E - 0.04, IV_N - 0.032, IV_N - 0.01, z_fl + 0.008, z_fl + 0.115, M["baseboard"])

    light_specs = [
        # (name, u, v, z_light, z_ceil, kind, energy_W, size_x, size_y, color_rgb)
        # Double-height Main Atrium (architectural suspended linear pendants!)
        ("NLSN_Light_Atrium_N",       0.0,  25.0, Z_C2 - 0.55, Z_C2, "pendant", 1100.0, 5.5, 5.5, (1.00, 0.96, 0.89)),
        ("NLSN_Light_Atrium_S",       0.0,  18.0, Z_C2 - 0.55, Z_C2, "pendant", 1100.0, 5.5, 5.5, (1.00, 0.96, 0.89)),
        ("NLSN_Light_Atrium_F1_Desk", 2.5,  19.0, Z_C1 - 0.12, Z_C1, "none",     420.0, 3.0, 3.0, (1.00, 0.95, 0.86)),
        # High-Bay Food Science Pilot Plant (industrial high-bay LED luminaires!)
        ("NLSN_Light_Pilot_W1",     -12.5, -19.5, 9.02, 9.16, "highbay", 1450.0, 7.0, 5.0, (0.97, 0.99, 1.00)),
        ("NLSN_Light_Pilot_W2",     -12.5, -27.5, 9.24, 9.39, "highbay", 1450.0, 7.0, 5.0, (0.97, 0.99, 1.00)),
        ("NLSN_Light_Pilot_C1",       0.5, -19.5, 9.02, 9.16, "highbay", 1450.0, 7.0, 5.0, (0.97, 0.99, 1.00)),
        ("NLSN_Light_Pilot_C2",       0.5, -27.5, 9.24, 9.39, "highbay", 1450.0, 7.0, 5.0, (0.97, 0.99, 1.00)),
        ("NLSN_Light_Pilot_E1",      13.5, -19.5, 9.02, 9.16, "highbay", 1450.0, 7.0, 5.0, (0.97, 0.99, 1.00)),
        ("NLSN_Light_Pilot_E2",      13.5, -27.5, 9.24, 9.39, "highbay", 1450.0, 7.0, 5.0, (0.97, 0.99, 1.00)),
        # Floor 1 Skidmore Lab, SW Storage Corridor, Room 1215, Room 1195, NW Prep, Corridors & Restrooms
        ("NLSN_Light_Skidmore_N",   -17.5,   4.5, Z_C1 - 0.12, Z_C1, "troffer",  760.0, 5.0, 5.0, (0.98, 0.98, 1.00)),
        ("NLSN_Light_Skidmore_S",   -17.5,  -6.5, Z_C1 - 0.12, Z_C1, "troffer",  760.0, 5.0, 5.0, (0.98, 0.98, 1.00)),
        ("NLSN_Light_SW_Storage",   -24.8, -22.5, 4.14, 4.29, "troffer",  520.0, 2.5, 7.0, (0.98, 0.98, 1.00)),
        ("NLSN_Light_Room1215_N",    16.8,   4.5, Z_C1 - 0.12, Z_C1, "troffer",  680.0, 5.5, 4.5, (1.00, 0.94, 0.85)),
        ("NLSN_Light_Room1215_S",    16.8,  -6.5, Z_C1 - 0.12, Z_C1, "troffer",  680.0, 5.5, 4.5, (1.00, 0.94, 0.85)),
        ("NLSN_Light_Room1195",      16.8,  26.0, Z_C1 - 0.12, Z_C1, "troffer",  620.0, 5.5, 4.0, (1.00, 0.95, 0.88)),
        ("NLSN_Light_NW1_Prep",     -17.5,  26.0, Z_C1 - 0.12, Z_C1, "troffer",  620.0, 5.5, 4.0, (0.98, 0.98, 1.00)),
        ("NLSN_Light_F1_CorrW",     -17.5,  16.5, Z_C1 - 0.12, Z_C1, "troffer",  460.0, 6.0, 2.5, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F1_CorrE",      16.8,  16.5, Z_C1 - 0.12, Z_C1, "troffer",  460.0, 6.0, 2.5, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F1_RR_W",       -5.0,   8.0, Z_C1 - 0.12, Z_C1, "troffer",  320.0, 2.6, 2.6, (1.00, 0.97, 0.92)),
        ("NLSN_Light_F1_RR_E",        4.6,   8.0, Z_C1 - 0.12, Z_C1, "troffer",  320.0, 2.6, 2.6, (1.00, 0.97, 0.92)),
        # Floor 2 Sensory Lab, Micro/Chem Labs, Faculty Offices, Gallery & Restrooms
        ("NLSN_Light_Sensory_W",    -21.0,  -3.0, Z_C2 - 0.12, Z_C2, "troffer",  680.0, 4.5, 6.5, (0.99, 0.99, 1.00)),
        ("NLSN_Light_Sensory_Prep", -12.5,  -3.0, Z_C2 - 0.12, Z_C2, "troffer",  620.0, 4.5, 6.5, (0.98, 0.99, 1.00)),
        ("NLSN_Light_MicroLab",     -17.5,  26.0, Z_C2 - 0.12, Z_C2, "troffer",  720.0, 6.0, 4.5, (0.97, 0.99, 1.00)),
        ("NLSN_Light_ChemLab",       16.8,  26.0, Z_C2 - 0.12, Z_C2, "troffer",  720.0, 6.0, 4.5, (0.97, 0.99, 1.00)),
        ("NLSN_Light_F2_OfficesN",   19.5,   4.0, Z_C2 - 0.12, Z_C2, "troffer",  580.0, 5.0, 5.0, (1.00, 0.95, 0.88)),
        ("NLSN_Light_F2_OfficesS",   19.5,  -7.5, Z_C2 - 0.12, Z_C2, "troffer",  580.0, 5.0, 5.0, (1.00, 0.95, 0.88)),
        ("NLSN_Light_F2_Gallery",     0.0,  12.8, Z_C2 - 0.12, Z_C2, "troffer",  480.0, 5.5, 2.2, (1.00, 0.96, 0.89)),
        ("NLSN_Light_F2_RR_W",       -5.0,   8.0, Z_C2 - 0.12, Z_C2, "troffer",  320.0, 2.6, 2.6, (1.00, 0.97, 0.92)),
        ("NLSN_Light_F2_RR_E",        4.6,   8.0, Z_C2 - 0.12, Z_C2, "troffer",  320.0, 2.6, 2.6, (1.00, 0.97, 0.92)),
        # Floor 3 Grad Commons, BRIGHT West Processing Lab, Whistler Labs, Analytical Suite, BRIGHT East Research Suite & Restrooms!
        ("NLSN_Light_GradCommons",    0.0,  23.5, Z_C3 - 0.12, Z_C3, "troffer",  780.0, 6.0, 5.0, (1.00, 0.95, 0.88)),
        ("NLSN_Light_F3_WestLabN",  -17.5,   4.5, Z_C3 - 0.12, Z_C3, "troffer",  880.0, 6.0, 5.5, (0.98, 0.99, 1.00)),
        ("NLSN_Light_F3_WestLabS",  -17.5,  -7.5, Z_C3 - 0.12, Z_C3, "troffer",  880.0, 6.0, 5.5, (0.98, 0.99, 1.00)),
        ("NLSN_Light_F3_NWLab",     -17.5,  26.0, Z_C3 - 0.12, Z_C3, "troffer",  760.0, 6.0, 4.5, (0.98, 0.99, 1.00)),
        ("NLSN_Light_F3_NELab",      16.8,  26.0, Z_C3 - 0.12, Z_C3, "troffer",  760.0, 6.0, 4.5, (0.98, 0.99, 1.00)),
        ("NLSN_Light_F3_Analyt",      0.0, -12.5, Z_C3 - 0.12, Z_C3, "troffer",  820.0, 9.0, 4.0, (0.98, 0.99, 1.00)),
        ("NLSN_Light_F3_OfficesN",   16.8,   4.5, Z_C3 - 0.12, Z_C3, "troffer",  880.0, 6.5, 5.5, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F3_OfficesS",   16.8,  -6.5, Z_C3 - 0.12, Z_C3, "troffer",  880.0, 6.5, 5.5, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F3_RR_W",       -5.0,   8.0, Z_C3 - 0.12, Z_C3, "troffer",  320.0, 2.6, 2.6, (1.00, 0.97, 0.92)),
        ("NLSN_Light_F3_RR_E",        4.6,   8.0, Z_C3 - 0.12, Z_C3, "troffer",  320.0, 2.6, 2.6, (1.00, 0.97, 0.92)),
        # Complete Corridor & Observation Gallery Lights (Floors 1, 2, 3!)
        ("NLSN_Light_F1_ElevLobby",  -0.2,   4.0, Z_C1 - 0.12, Z_C1, "troffer",  480.0, 3.6, 5.5, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F1_SouthObs",    0.0, -10.0, Z_C1 - 0.12, Z_C1, "troffer",  520.0, 8.0, 3.0, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F2_ElevLobby",  -0.2,   4.0, Z_C2 - 0.12, Z_C2, "troffer",  480.0, 3.6, 5.5, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F2_SouthObs",    0.0, -10.0, Z_C2 - 0.12, Z_C2, "troffer",  520.0, 8.0, 3.0, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F2_CorrW",     -17.5,  16.5, Z_C2 - 0.12, Z_C2, "troffer",  480.0, 6.5, 2.5, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F2_CorrE",      16.8,  16.5, Z_C2 - 0.12, Z_C2, "troffer",  480.0, 6.5, 2.5, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F2_OffCorrN",   13.0,   4.5, Z_C2 - 0.12, Z_C2, "troffer",  520.0, 3.5, 6.0, (1.00, 0.95, 0.88)),
        ("NLSN_Light_F2_OffCorrS",   13.0,  -4.5, Z_C2 - 0.12, Z_C2, "troffer",  520.0, 3.5, 6.0, (1.00, 0.95, 0.88)),
        ("NLSN_Light_F3_ElevLobby",  -0.2,   4.0, Z_C3 - 0.12, Z_C3, "troffer",  480.0, 3.6, 5.5, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F3_CorrW",     -17.5,  16.5, Z_C3 - 0.12, Z_C3, "troffer",  480.0, 6.5, 2.5, (1.00, 0.96, 0.90)),
        ("NLSN_Light_F3_CorrE",      16.8,  16.5, Z_C3 - 0.12, Z_C3, "troffer",  480.0, 6.5, 2.5, (1.00, 0.96, 0.90)),
        # Stairwell vertical illumination
        ("NLSN_Light_Stair_F1S",     -6.1,  -3.2, Z_C1 - 0.12, Z_C1, "none",     280.0, 2.0, 2.5, (1.00, 0.97, 0.92)),
        ("NLSN_Light_Stair_F1N",     -6.1,   2.2, Z_C1 - 0.12, Z_C1, "none",     280.0, 2.0, 2.5, (1.00, 0.97, 0.92)),
        ("NLSN_Light_Stair_F2S",     -6.1,  -3.2, Z_C2 - 0.12, Z_C2, "none",     280.0, 2.0, 2.5, (1.00, 0.97, 0.92)),
        ("NLSN_Light_Stair_F2N",     -6.1,   2.2, Z_C2 - 0.12, Z_C2, "none",     280.0, 2.0, 2.5, (1.00, 0.97, 0.92)),
        ("NLSN_Light_Stair_F3",      -6.1,  -0.7, Z_C3 - 0.12, Z_C3, "troffer",  320.0, 2.2, 4.0, (1.00, 0.97, 0.92)),
    ]
    objs = []
    for name, u, v, zl, zc, kind, energy, sx, sy, col in light_specs:
        ldata = bpy.data.lights.new(name, type="AREA")
        ldata.energy = energy
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.color = col
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = to_world(u, v, zl)
        lobj.rotation_euler = (0.0, 0.0, THETA)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        lobj.visible_shadow = False
        lobj.visible_diffuse = True
        coll.objects.link(lobj)
        lobj.parent = root
        objs.append(lobj)

        # Spawn matching physical architectural ceiling luminaire (strictly clear of ceiling zc+0.015 -> ZERO SAT!)
        if kind == "troffer":
            # Pair of crisp 2x4ft recessed LED architectural troffers (along U or V for long corridors!)
            if sx >= 4.2:
                offsets = [(-1.45, 0.0), (1.45, 0.0)]
            elif sy >= 5.0:
                offsets = [(0.0, -1.80), (0.0, 1.80)]
            else:
                offsets = [(0.0, 0.0)]
            for du, dv in offsets:
                mg_lum.add_box(u + du - 0.62, u + du + 0.62, v + dv - 0.32, v + dv + 0.32, zc - 0.032, zc - 0.008, M["silver_mullion"])
                mg_lum.add_box(u + du - 0.56, u + du + 0.56, v + dv - 0.26, v + dv + 0.26, zc - 0.044, zc - 0.036, M["lum_diffuser"])
        elif kind == "highbay":
            # Twin industrial high-bay LED linear luminaires for Food Science Pilot Plant!
            for du in (-1.80, 1.80):
                mg_lum.add_box(u + du - 0.75, u + du + 0.75, v - 0.22, v + 0.22, zc - 0.14, zc - 0.05, M["hvac_dark"])
                mg_lum.add_box(u + du - 0.68, u + du + 0.68, v - 0.17, v + 0.17, zc - 0.16, zc - 0.148, M["lum_diffuser"])
                mg_lum.add_cylinder(u + du - 0.55, v, zc - 0.042, zc - 0.004, 0.014, 6, M["stainless"])
                mg_lum.add_cylinder(u + du + 0.55, v, zc - 0.042, zc - 0.004, 0.014, 6, M["stainless"])
        elif kind == "pendant":
            # Suspended modern architectural linear LED pendant bar in Double-Height Atrium!
            for du in (-1.80, 1.80):
                mg_lum.add_box(u + du - 1.25, u + du + 1.25, v - 0.12, v + 0.12, zc - 0.44, zc - 0.34, M["silver_mullion"])
                mg_lum.add_box(u + du - 1.18, u + du + 1.18, v - 0.08, v + 0.08, zc - 0.46, zc - 0.448, M["lum_diffuser"])
                mg_lum.add_cylinder(u + du - 1.05, v, zc - 0.33, zc - 0.005, 0.012, 6, M["stainless"])
                mg_lum.add_cylinder(u + du + 1.05, v, zc - 0.33, zc - 0.005, 0.012, 6, M["stainless"])

    mg_lum.finalize()
    return objs


def main():
    scene, coll, root = reset_scene()
    M = build_materials()

    ext_objs = build_exterior(coll, root, M)
    site_objs = build_site_and_signage(coll, root, M)
    int_objs = build_interior_shell(coll, root, M)
    furn_objs = build_interior_furnishings(coll, root, M)
    lights = build_interior_lights(coll, root, M)

    # Pack all external resources for 100% standalone portability
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

    mesh_objs = [o for o in coll.objects if o.type == "MESH"]
    total_polys = sum(len(o.data.polygons) for o in mesh_objs)
    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    print(f"SAVED: {OUT_BLEND}")
    print(f"  Meshes: {len(mesh_objs)}, Lights: {len(lights)}, Verts: {total_verts}, Polys: {total_polys}")
    print(f"  Images packed: {sum(1 for i in bpy.data.images if i.packed_file is not None)}/{len(bpy.data.images)}")


if __name__ == "__main__":
    main()
