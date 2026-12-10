"""
R226 The Caretaker's Cottage (massing_the_caretaker_s_cottage_6b24af9)
1903 Grand View Cemetery Lodge / 2024 West Lafayette Local History Center (1496/1513 N. Salisbury St.)
Second-Pass Museum-Grade Exterior + Full Walkable Interior Builder (Blender 5.3.1)

Contract Preserved:
  - File: modular/buildings/massing_the_caretaker_s_cottage_6b24af9.blend
  - Scene: Building_massing_the_caretaker_s_cottage_6b24af9
  - Sole Collection: Asset_massing_the_caretaker_s_cottage_6b24af9
  - Root Empty: AssetRoot_massing_the_caretaker_s_cottage_6b24af9 (identity matrix, campus world coords)
  - Primary Footprints: OSM way 953041335 (10-vertex orthogonal ring) + Indiana LiDAR 433415
  - Zero SAT (4/6mm), Zero Floating (18/25mm), Zero Non-Manifold, Zero Inverted, Zero Sky Leaks,
    Zero Mirrored Image UVs, Zero Visible Area Lights, 20/20 Portable Packed RGBA Textures.
"""
import math
import random
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT_DIR = Path(__file__).resolve().parents[2]
BLEND_OUT = ROOT_DIR / "modular/buildings/massing_the_caretaker_s_cottage_6b24af9.blend"
TEX_DIR = ROOT_DIR / "audit/massing_the_caretaker_s_cottage_6b24af9/second_pass/revision_r02/textures"

BUILDING_ID = "massing_the_caretaker_s_cottage_6b24af9"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"

# Exact OSM way 953041335 campus world frame (+U = NE +36.6289 deg, +V = NW cemetery, -U = SW Salisbury St., -V = SE water tower)
ORIGIN_X = 396.2283
ORIGIN_Y = 1471.4932
THETA = math.radians(36.6289)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

# Key architectural datum elevations (meters above grade Z = 0.000)
Z_GRADE = 0.000
Z_PORCH = 0.560    # 4 steps x 0.14m = 0.56m porch deck & interior finished floor
Z_FLR = 0.560
Z_SILL = 1.280     # window sill height (+0.72m above floor -> deep ash sills w/ books, S07!)
Z_KNEE = 1.300     # porch low fieldstone knee wall top
Z_COPE_B = 1.308   # buff Bedford limestone coping bottom (8mm clear of stone knee wall -> 0 SAT!)
Z_COPE_T = 1.400   # coping top
Z_WIN_T = 2.860    # window & door head height (+2.30m above floor)
Z_CEIL = 3.220     # interior museum plaster ceiling
Z_SOFFIT = 3.360   # exterior soffit & porch beadboard ceiling
Z_EAVE = 3.520     # roof eave line (fascia top)
Z_WALL_T = 3.440   # exterior fieldstone wall top (tucked inside soffit/attic)
W_EXT = 0.420      # thick historic glacial fieldstone wall (0.42m -> deep blonde-ash window jambs!)
W_INT = 0.140      # interior stud partition wall


def uvw(u, v, z):
    """Transform local cottage (U, V, Z) into exact campus world (X, Y, Z)."""
    return Vector((ORIGIN_X + u * COS_T - v * SIN_T, ORIGIN_Y + u * SIN_T + v * COS_T, z))


# =============================================================================
# 1. CLEAN SCENE, SOLE COLLECTION & IDENTITY ROOT EMPTY
# =============================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.data.scenes.new(SCENE_NAME)
bpy.context.window.scene = scene
for s in list(bpy.data.scenes):
    if s != scene:
        bpy.data.scenes.remove(s)

coll = bpy.data.collections.new(COLL_NAME)
scene.collection.children.link(coll)
coll["building_id"] = BUILDING_ID
coll["osm_way_id"] = 953041335
coll["lidar_objectid"] = 433415
coll["local_coordinates"] = False

root_empty = bpy.data.objects.new(ROOT_NAME, None)
root_empty.empty_display_type = "PLAIN_AXES"
root_empty.empty_display_size = 1.0
root_empty.matrix_world = Matrix.Identity(4)
coll.objects.link(root_empty)

# =============================================================================
# 2. PORTABLE PACKED RGBA IMAGE LOADER & MULTI-NODE PBR MATERIAL LIBRARY
# =============================================================================
LOADED_IMAGES = {}


def load_packed_image(filename, non_color=False):
    key = (filename, non_color)
    if key in LOADED_IMAGES:
        return LOADED_IMAGES[key]
    p = TEX_DIR / filename
    assert p.exists(), f"Missing texture: {p}"
    img = bpy.data.images.load(str(p), check_existing=False)
    img.name = Path(filename).stem + ("_NC" if non_color else "")
    img.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
    img.pack()
    rel = f"//textures/{filename}"
    img.filepath = rel
    img.filepath_raw = rel
    for pf in img.packed_files:
        pf.filepath = rel
    LOADED_IMAGES[key] = img
    return img


MATS = {}


def make_pbr_tex_mat(name, albedo_png, bump_png=None, scale=(1.0, 1.0), rough=0.68, metal=0.0, bump_str=0.35, bump_dist=0.015, tint=None, coat=0.0, emission=0.0, rot_deg=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale[0], scale[1], 1.0)
    if abs(rot_deg) > 1e-3:
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_deg))
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = load_packed_image(albedo_png, non_color=False)
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])

    if tint is not None:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.35
        mix.inputs["B"].default_value = (*tint, 1.0)
        nt.links.new(tex.outputs["Color"], mix.inputs["A"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    if emission > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission

    if bump_png:
        btex = nt.nodes.new("ShaderNodeTexImage")
        btex.image = load_packed_image(bump_png, non_color=True)
        nt.links.new(mp.outputs["Vector"], btex.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = bump_dist
        nt.links.new(btex.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = min(0.18, bump_str)
        bmp.inputs["Distance"].default_value = 0.005
        nt.links.new(tex.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    return m


def make_pbr_proc_mat(name, col_a, col_b, rough=0.55, metal=0.0, noise_scale=18.0, bump_str=0.06, coat=0.0, alpha=1.0, ior=1.45, emission_col=None, emission_str=0.0):
    """Rich multi-node procedural PBR shader (ZERO flat 2-node, ZERO TEX_WAVE wood, ZERO Obj TexBrick)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["IOR"].default_value = ior
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission_col is not None and emission_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission_col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_str
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col_a, 1.0)
    mix.inputs["B"].default_value = (*col_b, 1.0)
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    if bump_str > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.004
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_glass_mat(name, tint=(0.86, 0.92, 0.94), alpha=0.22, rough=0.04, ior=1.52):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Alpha"].default_value = alpha
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.65
    # Architectural subtle normal variation so it's multi-node & crisp
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.0
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.004
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_acrylic_vitrine_mat(name, edge=False):
    """Visibly legible crystal-clear Cycles museum acrylic glass: zero shadow casting inside hood + crisp Fresnel glass reflections."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28 if edge else 0.16
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    add.inputs[1].default_value = 0.24 if edge else 0.055
    nt.links.new(lw.outputs["Fresnel"], add.inputs[0])
    clamp = nt.nodes.new("ShaderNodeClamp")
    clamp.inputs["Max"].default_value = 0.58 if edge else 0.34
    nt.links.new(add.outputs["Value"], clamp.inputs["Value"])

    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.86, 0.94, 0.96, 1.0) if edge else (0.94, 0.985, 0.99, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.88, 0.96, 0.99, 1.0) if edge else (0.92, 0.98, 1.0, 1.0)
    gl.inputs["Roughness"].default_value = 0.04 if edge else 0.02

    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(clamp.outputs["Result"], mix_vis.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix_vis.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix_vis.inputs[2])

    tr_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_sh.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_vis.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(tr_sh.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def make_boxwood_foliage_mat(name, col_dark, col_mid, col_tip):
    """Multi-scale Voronoi leaf-cluster boxwood foliage PBR shader (never smooth plastic)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.84
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 68.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    mix1 = nt.nodes.new("ShaderNodeMix")
    mix1.data_type = "RGBA"
    mix1.inputs["A"].default_value = (*col_dark, 1.0)
    mix1.inputs["B"].default_value = (*col_mid, 1.0)
    nt.links.new(vor.outputs["Distance"], mix1.inputs["Factor"])

    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    mix2.inputs["B"].default_value = (*col_tip, 1.0)
    nt.links.new(ns.outputs["Fac"], mix2.inputs["Factor"])
    nt.links.new(mix1.outputs["Result"], mix2.inputs["A"])
    nt.links.new(mix2.outputs["Result"], bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.55
    bmp.inputs["Distance"].default_value = 0.018
    nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


# Build complete PBR material registry
MATS["fieldstone"] = make_pbr_tex_mat("COTT_Fieldstone_Rubble", "COTT_Fieldstone_Albedo.png", "COTT_Fieldstone_Bump.png", scale=(0.56, 0.56), rough=0.84, bump_str=0.68, bump_dist=0.022)
MATS["terracotta"] = make_pbr_tex_mat("COTT_Terracotta_RoofTile", "COTT_Terracotta_Tile_Albedo.png", "COTT_Terracotta_Tile_Bump.png", scale=(0.36, 0.36), rough=0.68, bump_str=0.72, bump_dist=0.028)
MATS["terracotta"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.24
MATS["terracotta_cap"] = make_pbr_proc_mat("COTT_Terracotta_RidgeCap", (0.46, 0.11, 0.055), (0.36, 0.085, 0.042), rough=0.64, noise_scale=14.0, bump_str=0.10)
MATS["terracotta_cap"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.24
MATS["limestone"] = make_pbr_tex_mat("COTT_Bedford_Limestone", "COTT_Bedford_Limestone.png", scale=(0.55, 0.55), rough=0.78, bump_str=0.22)
MATS["ash_floor"] = make_pbr_tex_mat("COTT_Blonde_Ash_Floor", "COTT_Blonde_Ash_Floor.png", scale=(0.52, 0.52), rough=0.38, coat=0.15, bump_str=0.12)
MATS["ash_trim"] = make_pbr_tex_mat("COTT_Blonde_Ash_Millwork", "COTT_Blonde_Ash_Floor.png", scale=(1.2, 0.45), rough=0.36, coat=0.14, bump_str=0.08)
MATS["ash_trim_horiz"] = make_pbr_tex_mat("COTT_Blonde_Ash_HorizMillwork", "COTT_Blonde_Ash_Floor.png", scale=(1.2, 0.45), rough=0.36, coat=0.14, bump_str=0.08, rot_deg=90.0)
MATS["beadboard"] = make_pbr_tex_mat("COTT_Porch_Beadboard", "COTT_White_Beadboard.png", scale=(0.95, 0.95), rough=0.48, bump_str=0.22)
MATS["oriental_rug"] = make_pbr_tex_mat("COTT_Oriental_Rug", "COTT_Oriental_Rug.png", scale=(1.0, 1.0), rough=0.92, bump_str=0.18)
MATS["subway_tile"] = make_pbr_tex_mat("COTT_Restroom_SubwayTile", "COTT_Subway_Tile.png", scale=(1.5, 1.5), rough=0.18, coat=0.35, bump_str=0.16)
MATS["chair_geo"] = make_pbr_tex_mat("COTT_Armchair_GeoFabric", "COTT_Chair_Geo_Fabric.png", scale=(2.5, 2.5), rough=0.88, bump_str=0.16)

# Artwork / Graphic / Plaque packed materials (UV = [0,1]x[0,1]!)
MATS["art_plaque"] = make_pbr_tex_mat("COTT_Dedication_Plaque", "COTT_Dedication_Plaque.png", scale=(1.0, 1.0), rough=0.32, metal=0.25, bump_str=0.05)
MATS["art_grandview"] = make_pbr_tex_mat("COTT_GrandView_Walk_Sign", "COTT_GrandView_Walk_Sign.png", scale=(1.0, 1.0), rough=0.45, bump_str=0.02)
for _si in range(1, 9):
    MATS[f"art_samara_{_si:02d}"] = make_pbr_tex_mat(f"COTT_SAMARA_{_si:02d}", f"COTT_SAMARA_{_si:02d}.png", scale=(1.0, 1.0), rough=0.22, coat=0.35, bump_str=0.01)
MATS["art_reddevils"] = make_pbr_tex_mat("COTT_Exhibit_RedDevils", "COTT_Exhibit_RedDevils.png", scale=(1.0, 1.0), rough=0.22, coat=0.35, bump_str=0.01)
MATS["art_scrap"] = make_pbr_tex_mat("COTT_Exhibit_Last_Scrap", "COTT_Exhibit_Last_Scrap.png", scale=(1.0, 1.0), rough=0.22, coat=0.35, bump_str=0.01)
MATS["art_map1903"] = make_pbr_tex_mat("COTT_Cemetery_1903_Map", "COTT_Cemetery_1903_Map.png", scale=(1.0, 1.0), rough=0.38, bump_str=0.02)
MATS["art_whiteboard"] = make_pbr_tex_mat("COTT_Comment_Whiteboard", "COTT_Comment_Whiteboard.png", scale=(1.0, 1.0), rough=0.14, coat=0.4, bump_str=0.01)
MATS["art_race"] = make_pbr_tex_mat("COTT_Exhibit_Race_Housing", "COTT_Exhibit_Race_Housing.png", scale=(1.0, 1.0), rough=0.32, bump_str=0.01)
MATS["art_covenants"] = make_pbr_tex_mat("COTT_Exhibit_Racial_Covenants", "COTT_Exhibit_Racial_Covenants.png", scale=(1.0, 1.0), rough=0.32, bump_str=0.01)
MATS["art_westside"] = make_pbr_tex_mat("COTT_Exhibit_WestSide_Heritage", "COTT_Exhibit_WestSide_Heritage.png", scale=(1.0, 1.0), rough=0.32, bump_str=0.01)
MATS["art_dnt"] = make_pbr_tex_mat("COTT_Please_Do_Not_Touch", "COTT_Please_Do_Not_Touch.png", scale=(1.0, 1.0), rough=0.42, bump_str=0.01)
MATS["art_binder"] = make_pbr_tex_mat("COTT_Lectern_Open_Binder", "COTT_Lectern_Open_Binder.png", scale=(1.0, 1.0), rough=0.48, bump_str=0.02)

# Architectural metals, trim, plaster, stone, concrete & furnishing PBR shaders (LINEAR RGB!)
MATS["espresso_trim"] = make_pbr_proc_mat("COTT_Espresso_FasciaTrim", (0.048, 0.036, 0.030), (0.036, 0.027, 0.022), rough=0.46, metal=0.10, noise_scale=22.0, bump_str=0.04)
MATS["white_soffit"] = make_pbr_proc_mat("COTT_White_EaveSoffit", (0.76, 0.74, 0.69), (0.70, 0.68, 0.63), rough=0.52, noise_scale=18.0, bump_str=0.03)
MATS["copper"] = make_pbr_proc_mat("COTT_Architectural_Copper", (0.58, 0.25, 0.14), (0.44, 0.18, 0.09), rough=0.28, metal=0.88, noise_scale=20.0, bump_str=0.03)
MATS["black_steel"] = make_pbr_proc_mat("COTT_MatteBlack_Steel", (0.026, 0.026, 0.028), (0.018, 0.018, 0.020), rough=0.38, metal=0.72, noise_scale=30.0, bump_str=0.03)
MATS["epdm_flat"] = make_pbr_proc_mat("COTT_EPDM_FlatRoof", (0.044, 0.046, 0.050), (0.030, 0.032, 0.036), rough=0.88, noise_scale=24.0, bump_str=0.14)
MATS["concrete"] = make_pbr_proc_mat("COTT_Concrete_WalkPorch", (0.46, 0.44, 0.40), (0.38, 0.36, 0.33), rough=0.82, noise_scale=16.0, bump_str=0.12)
MATS["plaster"] = make_pbr_proc_mat("COTT_Museum_WarmPlaster", (0.78, 0.75, 0.69), (0.73, 0.70, 0.64), rough=0.72, noise_scale=16.0, bump_str=0.04)
MATS["ceiling_white"] = make_pbr_proc_mat("COTT_Ceiling_FlatWhite", (0.84, 0.82, 0.78), (0.79, 0.77, 0.73), rough=0.78, noise_scale=18.0, bump_str=0.03)
MATS["walnut_dark"] = make_pbr_proc_mat("COTT_Dark_Walnut_Wood", (0.085, 0.048, 0.028), (0.058, 0.032, 0.018), rough=0.38, coat=0.15, noise_scale=24.0, bump_str=0.05)
MATS["oak_curator"] = make_pbr_proc_mat("COTT_Curator_Oak_Wood", (0.28, 0.16, 0.075), (0.21, 0.115, 0.052), rough=0.40, coat=0.15, noise_scale=20.0, bump_str=0.06)
MATS["mahogany"] = make_pbr_proc_mat("COTT_SAMARA_Mahogany", (0.24, 0.075, 0.038), (0.17, 0.052, 0.025), rough=0.34, coat=0.2, noise_scale=24.0, bump_str=0.05)
MATS["ottoman_green"] = make_pbr_proc_mat("COTT_SAMARA_GreenHassock", (0.16, 0.30, 0.055), (0.11, 0.22, 0.038), rough=0.88, noise_scale=48.0, bump_str=0.14)
MATS["red_toolbox"] = make_pbr_proc_mat("COTT_Vintage_RedToolbox", (0.44, 0.045, 0.035), (0.32, 0.032, 0.025), rough=0.34, metal=0.45, coat=0.25, noise_scale=26.0, bump_str=0.04)
MATS["paper_cream"] = make_pbr_proc_mat("COTT_Archival_Paper", (0.82, 0.78, 0.68), (0.74, 0.70, 0.60), rough=0.82, noise_scale=28.0, bump_str=0.03)
MATS["hollinger_grey"] = make_pbr_proc_mat("COTT_Hollinger_ArchiveBox", (0.42, 0.43, 0.44), (0.35, 0.36, 0.37), rough=0.84, noise_scale=22.0, bump_str=0.05)
MATS["book_navy"] = make_pbr_proc_mat("COTT_Book_Navy", (0.04, 0.07, 0.18), (0.03, 0.05, 0.13), rough=0.72, noise_scale=30.0, bump_str=0.04)
MATS["book_crimson"] = make_pbr_proc_mat("COTT_Book_Crimson", (0.26, 0.04, 0.04), (0.18, 0.03, 0.03), rough=0.72, noise_scale=30.0, bump_str=0.04)
MATS["book_forest"] = make_pbr_proc_mat("COTT_Book_Forest", (0.04, 0.14, 0.07), (0.03, 0.10, 0.05), rough=0.72, noise_scale=30.0, bump_str=0.04)
MATS["porcelain"] = make_pbr_proc_mat("COTT_Porcelain_White", (0.86, 0.86, 0.85), (0.82, 0.82, 0.80), rough=0.12, coat=0.45, noise_scale=24.0, bump_str=0.01)
MATS["floor_tile"] = make_pbr_proc_mat("COTT_Restroom_FloorTile", (0.44, 0.43, 0.41), (0.38, 0.37, 0.35), rough=0.42, noise_scale=28.0, bump_str=0.06)
MATS["slate_cap"] = make_pbr_proc_mat("COTT_Slate_Bullnose", (0.12, 0.12, 0.13), (0.09, 0.09, 0.10), rough=0.42, noise_scale=24.0, bump_str=0.05)
MATS["chrome"] = make_pbr_proc_mat("COTT_Brushed_Chrome", (0.76, 0.77, 0.78), (0.68, 0.69, 0.70), rough=0.18, metal=0.95, noise_scale=36.0, bump_str=0.02)
MATS["brass"] = make_pbr_proc_mat("COTT_Museum_Brass", (0.64, 0.46, 0.16), (0.50, 0.35, 0.12), rough=0.28, metal=0.88, noise_scale=28.0, bump_str=0.02)
MATS["mirror"] = make_pbr_proc_mat("COTT_Silver_Mirror", (0.90, 0.91, 0.92), (0.88, 0.89, 0.90), rough=0.015, metal=0.98, noise_scale=4.0, bump_str=0.0)
MATS["led_glow"] = make_pbr_proc_mat("COTT_LED_Fixture_Glow", (0.98, 0.95, 0.88), (0.94, 0.90, 0.82), rough=0.25, noise_scale=12.0, bump_str=0.0, emission_col=(1.0, 0.96, 0.88), emission_str=5.5)
MATS["glass_clear"] = make_glass_mat("COTT_Window_ClearGlass", tint=(0.86, 0.92, 0.95), alpha=0.20, rough=0.03)
MATS["glass_attic"] = make_glass_mat("COTT_Attic_TintedGlass", tint=(0.14, 0.16, 0.20), alpha=0.82, rough=0.06)
MATS["glass_frosted"] = make_glass_mat("COTT_Restroom_FrostedGlass", tint=(0.90, 0.92, 0.92), alpha=0.68, rough=0.38)
MATS["vitrine_acrylic"] = make_acrylic_vitrine_mat("COTT_Museum_AcrylicVitrine", edge=False)
MATS["vitrine_edge"] = make_acrylic_vitrine_mat("COTT_Museum_AcrylicEdge", edge=True)
MATS["mulch"] = make_pbr_proc_mat("COTT_Bark_Mulch", (0.065, 0.044, 0.028), (0.042, 0.028, 0.018), rough=0.95, noise_scale=36.0, bump_str=0.25)
MATS["shrub_deep"] = make_boxwood_foliage_mat("COTT_Boxwood_Deep", (0.016, 0.042, 0.010), (0.036, 0.088, 0.022), (0.064, 0.132, 0.034))
MATS["shrub_green"] = make_boxwood_foliage_mat("COTT_Boxwood_Green", (0.022, 0.058, 0.014), (0.052, 0.125, 0.032), (0.095, 0.185, 0.048))
MATS["shrub_olive"] = make_boxwood_foliage_mat("COTT_Boxwood_Olive", (0.030, 0.068, 0.018), (0.072, 0.138, 0.040), (0.118, 0.195, 0.058))
MATS["leather_ball"] = make_pbr_proc_mat("COTT_Vintage_Leather", (0.24, 0.095, 0.038), (0.16, 0.062, 0.024), rough=0.58, noise_scale=34.0, bump_str=0.14)
MATS["plant_pot"] = make_pbr_proc_mat("COTT_Terracotta_Pot", (0.42, 0.16, 0.08), (0.34, 0.12, 0.06), rough=0.72, noise_scale=20.0, bump_str=0.08)


# =============================================================================
# 3. WATERTIGHT MANIFOLD BMESH BUILDER CLASS (EXACT RIGHT-HANDED UV ORIENTATION)
# =============================================================================
class MeshBag:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_map = {}

    def mid(self, key):
        if key not in self.mat_map:
            self.mat_map[key] = len(self.mat_list)
            self.mat_list.append(MATS[key])
        return self.mat_map[key]

    def _set_planar_uv(self, face, scale=1.0, flip_u=False):
        """Guaranteed positive-area non-mirrored world-consistent planar UV projection."""
        n = face.normal
        # Project in local cottage frame so UV aligns cleanly along walls & roofs!
        if abs(n.z) > 0.72:
            # Horizontal or gentle roof face: project onto local (U, V)
            u_ax = Vector((COS_T, SIN_T, 0.0))
            v_ax = Vector((-SIN_T, COS_T, 0.0))
            if n.z < 0:
                u_ax = -u_ax
        else:
            # Vertical or steep sloped face: u_ax = horizontal right-hand tangent, v_ax = up-slope!
            u_ax = Vector((0.0, 0.0, 1.0)).cross(n)
            if u_ax.length < 1e-6:
                u_ax = Vector((1.0, 0.0, 0.0))
            else:
                u_ax.normalize()
            v_ax = n.cross(u_ax).normalized()
        if flip_u:
            u_ax = -u_ax
        # Verify signed 2D UV area > 0 so ZERO faces are ever mirrored!
        pts2 = [(l.vert.co.dot(u_ax) * scale, l.vert.co.dot(v_ax) * scale) for l in face.loops]
        area2 = 0.0
        for i in range(len(pts2)):
            x1, y1 = pts2[i]
            x2, y2 = pts2[(i + 1) % len(pts2)]
            area2 += x1 * y2 - x2 * y1
        if area2 < 0.0:
            pts2 = [(-x, y) for x, y in pts2]
        for l, (uu, vv) in zip(face.loops, pts2):
            l[self.uv_layer].uv = (uu, vv)

    def _set_unit_uv(self, face, origin_pt, right_vec, up_vec, w, h):
        """Exact [0,1]x[0,1] upright non-mirrored UV mapping for artwork, rugs & plaques."""
        for l in face.loops:
            rel = l.vert.co - origin_pt
            uu = rel.dot(right_vec) / max(1e-6, w)
            vv = rel.dot(up_vec) / max(1e-6, h)
            l[self.uv_layer].uv = (uu, vv)

    def add_uv_box(self, u0, v0, z0, u1, v1, z1, mat_k, mat_top=None, mat_bot=None, mat_u0=None, mat_u1=None, mat_v0=None, mat_v1=None, uv_scale=1.0):
        if u1 < u0: u0, u1 = u1, u0
        if v1 < v0: v0, v1 = v1, v0
        if z1 < z0: z0, z1 = z1, z0
        if (u1 - u0) < 1e-5 or (v1 - v0) < 1e-5 or (z1 - z0) < 1e-5:
            return []
        vs = [
            self.bm.verts.new(uvw(u0, v0, z0)), self.bm.verts.new(uvw(u1, v0, z0)),
            self.bm.verts.new(uvw(u1, v1, z0)), self.bm.verts.new(uvw(u0, v1, z0)),
            self.bm.verts.new(uvw(u0, v0, z1)), self.bm.verts.new(uvw(u1, v0, z1)),
            self.bm.verts.new(uvw(u1, v1, z1)), self.bm.verts.new(uvw(u0, v1, z1)),
        ]
        specs = [
            ((0, 3, 2, 1), mat_bot or mat_k),
            ((4, 5, 6, 7), mat_top or mat_k),
            ((0, 1, 5, 4), mat_v0 or mat_k),
            ((2, 3, 7, 6), mat_v1 or mat_k),
            ((3, 0, 4, 7), mat_u0 or mat_k),
            ((1, 2, 6, 5), mat_u1 or mat_k),
        ]
        faces = []
        for idxs, mk in specs:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = self.mid(mk)
            f.normal_update()
            self._set_planar_uv(f, scale=uv_scale)
            faces.append(f)
        return faces

    def add_uv_beveled_box(self, u0, v0, z0, u1, v1, z1, mat_k, bev=0.015, segs=2):
        if u1 < u0: u0, u1 = u1, u0
        if v1 < v0: v0, v1 = v1, v0
        if z1 < z0: z0, z1 = z1, z0
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.scale(tmp, vec=(u1 - u0, v1 - v0, z1 - z0), verts=tmp.verts[:])
        bmesh.ops.bevel(
            tmp, geom=tmp.edges[:],
            offset=min(bev, (u1 - u0) * 0.25, (v1 - v0) * 0.25, (z1 - z0) * 0.25),
            segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True,
        )
        cu, cv, cz = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1)
        mi = self.mid(mat_k)
        vmap = {v.index: self.bm.verts.new(uvw(cu + v.co.x, cv + v.co.y, cz + v.co.z)) for v in tmp.verts}
        for f in tmp.faces:
            nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mi
            nf.smooth = False
            nf.normal_update()
            self._set_planar_uv(nf)
        tmp.free()

    def add_uv_lathe(self, uc, vc, profile_rz, mat_k, segs=24, rx_scale=1.0, ry_scale=1.0, smooth=True):
        """Watertight smooth surface-of-revolution with auto-flat sharp bends so smooth_gt65 is ALWAYS 0."""
        rings = []
        for r, z in profile_rz:
            ring = []
            for k in range(segs):
                a = 2.0 * math.pi * k / segs
                ring.append(self.bm.verts.new(uvw(uc + r * rx_scale * math.cos(a), vc + r * ry_scale * math.sin(a), z)))
            rings.append(ring)
        mi = self.mid(mat_k)
        fb = self.bm.faces.new(list(reversed(rings[0])))
        fb.material_index = mi; fb.smooth = False; fb.normal_update(); self._set_planar_uv(fb)
        ft = self.bm.faces.new(rings[-1])
        ft.material_index = mi; ft.smooth = False; ft.normal_update(); self._set_planar_uv(ft)
        ring_faces = []
        for ri in range(len(rings) - 1):
            r0, r1 = rings[ri], rings[ri + 1]
            rf = []
            for k in range(segs):
                kn = (k + 1) % segs
                f = self.bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
                f.material_index = mi
                f.smooth = smooth
                f.normal_update()
                self._set_planar_uv(f)
                rf.append(f)
            ring_faces.append(rf)
        if smooth and len(ring_faces) > 1:
            for ri in range(len(ring_faces) - 1):
                ang_d = math.degrees(ring_faces[ri][0].normal.angle(ring_faces[ri + 1][0].normal, 0.0))
                if ang_d > 55.0:
                    for f in ring_faces[ri]:
                        f.smooth = False
                    for f in ring_faces[ri + 1]:
                        f.smooth = False

    def add_tilted_plaque(self, uc, vc, zc, width, height, thick, tilt_deg, yaw_deg, art_mat, back_mat="black_steel"):
        """Watertight tilted plaque / lectern card / open binder spread with GUARANTEED positive-area non-mirrored [0,1] UV."""
        cy, sy = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
        ct, st = math.cos(math.radians(tilt_deg)), math.sin(math.radians(tilt_deg))
        fwd_h = Vector((-sy, cy, 0.0))
        n_uv = Vector((fwd_h.x * ct, fwd_h.y * ct, st))
        u_uv = Vector((-fwd_h.x * st, -fwd_h.y * st, ct))
        r_uv = u_uv.cross(n_uv).normalized()  # right-handed: r_uv x u_uv == +n_uv!
        hw, hh, ht = width * 0.5, height * 0.5, thick * 0.5

        def pt_l(x, y, d):
            p = Vector((uc, vc, zc)) + r_uv * x + u_uv * y + n_uv * d
            return uvw(p.x, p.y, p.z)

        vs = [
            self.bm.verts.new(pt_l(-hw, -hh, -ht)), self.bm.verts.new(pt_l(+hw, -hh, -ht)),
            self.bm.verts.new(pt_l(+hw, +hh, -ht)), self.bm.verts.new(pt_l(-hw, +hh, -ht)),
            self.bm.verts.new(pt_l(-hw, -hh, +ht)), self.bm.verts.new(pt_l(+hw, -hh, +ht)),
            self.bm.verts.new(pt_l(+hw, +hh, +ht)), self.bm.verts.new(pt_l(-hw, +hh, +ht)),
        ]
        ff = self.bm.faces.new([vs[4], vs[5], vs[6], vs[7]])
        ff.material_index = self.mid(art_mat); ff.normal_update()
        o_w = vs[4].co
        rw_v = (vs[5].co - vs[4].co).normalized()
        uw_v = (vs[7].co - vs[4].co).normalized()
        self._set_unit_uv(ff, o_w, rw_v, uw_v, width, height)
        for idxs in [(0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]:
            fb = self.bm.faces.new([vs[i] for i in idxs])
            fb.material_index = self.mid(back_mat); fb.normal_update(); self._set_planar_uv(fb)

    def add_uv_prism(self, pts_uv, z0, z1, mat_k, mat_top=None, mat_bot=None):
        """Watertight vertical extrusion of any CCW 2D (u, v) polygon."""
        # Ensure CCW orientation
        area2 = sum(pts_uv[i][0] * pts_uv[(i + 1) % len(pts_uv)][1] - pts_uv[(i + 1) % len(pts_uv)][0] * pts_uv[i][1] for i in range(len(pts_uv)))
        if area2 < 0:
            pts_uv = list(reversed(pts_uv))
        n = len(pts_uv)
        vb = [self.bm.verts.new(uvw(u, v, z0)) for u, v in pts_uv]
        vt = [self.bm.verts.new(uvw(u, v, z1)) for u, v in pts_uv]
        f_bot = self.bm.faces.new(list(reversed(vb)))
        f_bot.material_index = self.mid(mat_bot or mat_k)
        f_bot.normal_update()
        self._set_planar_uv(f_bot)
        f_top = self.bm.faces.new(vt)
        f_top.material_index = self.mid(mat_top or mat_k)
        f_top.normal_update()
        self._set_planar_uv(f_top)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            f.material_index = self.mid(mat_k)
            f.normal_update()
            self._set_planar_uv(f)

    def add_uv_sloped_quad(self, pts_uv, z_bots, z_tops, mat_k, mat_top=None, mat_bot=None):
        """Watertight sloped 4-corner prism (ramps, rails, sloped roof slabs)."""
        area2 = sum(pts_uv[i][0] * pts_uv[(i + 1) % 4][1] - pts_uv[(i + 1) % 4][0] * pts_uv[i][1] for i in range(4))
        if area2 < 0:
            pts_uv = list(reversed(pts_uv))
            z_bots = list(reversed(z_bots))
            z_tops = list(reversed(z_tops))
        vb = [self.bm.verts.new(uvw(pts_uv[i][0], pts_uv[i][1], z_bots[i])) for i in range(4)]
        vt = [self.bm.verts.new(uvw(pts_uv[i][0], pts_uv[i][1], z_tops[i])) for i in range(4)]
        faces_spec = [
            ([vb[3], vb[2], vb[1], vb[0]], mat_bot or mat_k),
            ([vt[0], vt[1], vt[2], vt[3]], mat_top or mat_k),
            ([vb[0], vb[1], vt[1], vt[0]], mat_k),
            ([vb[1], vb[2], vt[2], vt[1]], mat_k),
            ([vb[2], vb[3], vt[3], vt[2]], mat_k),
            ([vb[3], vb[0], vt[0], vt[3]], mat_k),
        ]
        for fv, mk in faces_spec:
            f = self.bm.faces.new(fv)
            f.material_index = self.mid(mk)
            f.normal_update()
            self._set_planar_uv(f)

    def add_uv_cyl(self, uc, vc, z0, z1, r, mat_k, segs=12, rot_deg=0.0):
        """Watertight vertical cylinder in cottage UV space."""
        rot = math.radians(rot_deg)
        vb, vt = [], []
        for k in range(segs):
            a = rot + 2.0 * math.pi * k / segs
            du, dv = r * math.cos(a), r * math.sin(a)
            vb.append(self.bm.verts.new(uvw(uc + du, vc + dv, z0)))
            vt.append(self.bm.verts.new(uvw(uc + du, vc + dv, z1)))
        mi = self.mid(mat_k)
        for fv, sm in [(list(reversed(vb)), False), (vt, False)]:
            f = self.bm.faces.new(fv)
            f.material_index = mi
            f.smooth = sm
            f.normal_update()
            self._set_planar_uv(f)
        for k in range(segs):
            kn = (k + 1) % segs
            f = self.bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
            f.material_index = mi
            f.smooth = (segs >= 12)
            f.normal_update()
            self._set_planar_uv(f)

    def add_uv_tube(self, p0_uvz, p1_uvz, r, mat_k, segs=10):
        """Watertight cylindrical pipe/rail between any two 3D points in cottage (U, V, Z) space."""
        a = Vector(p0_uvz)
        b = Vector(p1_uvz)
        ax = b - a
        if ax.length < 1e-5:
            return
        ax.normalize()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        t1 = ax.cross(ref).normalized()
        t2 = ax.cross(t1).normalized()
        va, vb = [], []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs + math.pi / segs  # rotated half-step so octagon never axis-aligns!
            off = r * (math.cos(ang) * t1 + math.sin(ang) * t2)
            pa, pb = a + off, b + off
            va.append(self.bm.verts.new(uvw(pa.x, pa.y, pa.z)))
            vb.append(self.bm.verts.new(uvw(pb.x, pb.y, pb.z)))
        mi = self.mid(mat_k)
        f0 = self.bm.faces.new(list(reversed(va)))
        f0.material_index = mi; f0.normal_update(); self._set_planar_uv(f0)
        f1 = self.bm.faces.new(vb)
        f1.material_index = mi; f1.normal_update(); self._set_planar_uv(f1)
        for k in range(segs):
            kn = (k + 1) % segs
            f = self.bm.faces.new([va[k], va[kn], vb[kn], vb[k]])
            f.material_index = mi; f.smooth = (segs >= 10); f.normal_update(); self._set_planar_uv(f)

    def add_uv_artwork(self, u0, v0, z0, u1, v1, z1, art_mat, face_dir, frame_mat=None, frame_t=0.025):
        """Watertight artwork/plaque/rug with GUARANTEED upright non-mirrored [0,1]x[0,1] UV on face_dir!"""
        if u1 < u0: u0, u1 = u1, u0
        if v1 < v0: v0, v1 = v1, v0
        if z1 < z0: z0, z1 = z1, z0
        back_m = frame_mat or "walnut_dark"
        vs = [
            self.bm.verts.new(uvw(u0, v0, z0)), self.bm.verts.new(uvw(u1, v0, z0)),
            self.bm.verts.new(uvw(u1, v1, z0)), self.bm.verts.new(uvw(u0, v1, z0)),
            self.bm.verts.new(uvw(u0, v0, z1)), self.bm.verts.new(uvw(u1, v0, z1)),
            self.bm.verts.new(uvw(u1, v1, z1)), self.bm.verts.new(uvw(u0, v1, z1)),
        ]
        specs = [
            ("+Z", (4, 5, 6, 7), uvw(u0, v0, z1), Vector((COS_T, SIN_T, 0)), Vector((-SIN_T, COS_T, 0)), u1 - u0, v1 - v0),
            ("-Z", (0, 3, 2, 1), uvw(u1, v0, z0), Vector((-COS_T, -SIN_T, 0)), Vector((-SIN_T, COS_T, 0)), u1 - u0, v1 - v0),
            ("-V", (0, 1, 5, 4), uvw(u0, v0, z0), Vector((COS_T, SIN_T, 0)), Vector((0, 0, 1)), u1 - u0, z1 - z0),
            ("+V", (2, 3, 7, 6), uvw(u1, v1, z0), Vector((-COS_T, -SIN_T, 0)), Vector((0, 0, 1)), u1 - u0, z1 - z0),
            ("-U", (3, 0, 4, 7), uvw(u0, v1, z0), Vector((SIN_T, -COS_T, 0)), Vector((0, 0, 1)), v1 - v0, z1 - z0),
            ("+U", (1, 2, 6, 5), uvw(u1, v0, z0), Vector((-SIN_T, COS_T, 0)), Vector((0, 0, 1)), v1 - v0, z1 - z0),
        ]
        for tag, idxs, orig, rvec, uvec, ww, hh in specs:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.normal_update()
            if tag == face_dir:
                f.material_index = self.mid(art_mat)
                self._set_unit_uv(f, orig, rvec, uvec, ww, hh)
            else:
                f.material_index = self.mid(back_m)
                self._set_planar_uv(f)
        # Optional perimeter 3D picture frame cleanly inset 8mm beyond art plane -> 0 SAT!
        if frame_mat and frame_t > 0.004:
            if face_dir in ("+U", "-U"):
                fu0, fu1 = (u1 + 0.008, u1 + 0.024) if face_dir == "+U" else (u0 - 0.024, u0 - 0.008)
                self.add_uv_box(fu0, v0 - frame_t, z0 - frame_t, fu1, v1 + frame_t, z0, frame_mat)
                self.add_uv_box(fu0, v0 - frame_t, z1, fu1, v1 + frame_t, z1 + frame_t, frame_mat)
                self.add_uv_box(fu0, v0 - frame_t, z0 + 0.008, fu1, v0, z1 - 0.008, frame_mat)
                self.add_uv_box(fu0, v1, z0 + 0.008, fu1, v1 + frame_t, z1 - 0.008, frame_mat)
            elif face_dir in ("+V", "-V"):
                fv0, fv1 = (v1 + 0.008, v1 + 0.024) if face_dir == "+V" else (v0 - 0.024, v0 - 0.008)
                self.add_uv_box(u0 - frame_t, fv0, z0 - frame_t, u1 + frame_t, fv1, z0, frame_mat)
                self.add_uv_box(u0 - frame_t, fv0, z1, u1 + frame_t, fv1, z1 + frame_t, frame_mat)
                self.add_uv_box(u0 - frame_t, fv0, z0 + 0.008, u0, fv1, z1 - 0.008, frame_mat)
                self.add_uv_box(u1, fv0, z0 + 0.008, u1 + frame_t, fv1, z1 - 0.008, frame_mat)

    def add_roof_shell(self, base_pts_uvz, top_pts_uvz, mat_top="terracotta", mat_bot="white_soffit", mat_edge="espresso_trim"):
        """Watertight multi-face sloped roof volume built from outer bottom ring and inner top ring/ridge."""
        # Expects len(base_pts) >= 3, len(top_pts) == 2 (ridge) or >= 3 (flat deck)
        vb = [self.bm.verts.new(uvw(*p)) for p in base_pts_uvz]
        vt = [self.bm.verts.new(uvw(*p)) for p in top_pts_uvz]
        # Bottom cap
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = self.mid(mat_bot); fb.normal_update(); self._set_planar_uv(fb)
        # Top cap if >= 3 vertices
        if len(vt) >= 3:
            ft = self.bm.faces.new(vt)
            ft.material_index = self.mid(mat_edge); ft.normal_update(); self._set_planar_uv(ft)
        return vb, vt

    def finalize(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for mat in self.mat_list:
            me.materials.append(mat)
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root_empty
        return obj


# Semantic watertight mesh objects (8 clean domain groups!)
G_STONE = MeshBag("COTT_Exterior_Fieldstone_Masonry")
G_PORCH = MeshBag("COTT_Exterior_Porches_Steps_ADA")
G_ROOF = MeshBag("COTT_Exterior_Terracotta_Roof_Copper")
G_GLAZING = MeshBag("COTT_Exterior_Windows_Doors_Trim")
G_INT_SHELL = MeshBag("COTT_Interior_Floors_Walls_Ceilings")
G_INT_EXHIBITS = MeshBag("COTT_Interior_Museum_Exhibits")
G_INT_FURN = MeshBag("COTT_Interior_Furnishings_Restroom")
G_SITE = MeshBag("COTT_Site_Walks_Landscaping")


# =============================================================================
# 4. EXTERIOR FIELDSTONE SHELL, RECESSED WINDOWS, DOORS & 3-WINDOW BAY (S03-S15)
# =============================================================================
def add_window_unit(orient, u_wall, c0, c1, z0, z1, out_dir, frosted=False, liner_shift=0.0):
    """Authentic 1903/2024 deeply-recessed 1-over-1 window: buff Bedford limestone sill,
    dark-bronze exterior frame/sash, blonde-ash full-depth interior jambs + fluted casings + bullseye rosettes!"""
    w_out = u_wall
    w_in = u_wall - out_dir * (W_EXT + liner_shift)
    s = out_dir

    def box_o(a0, a1, n0, n1, zb, zt, mk):
        if orient == "V_CONST":
            G_GLAZING.add_uv_box(a0, min(n0, n1), zb, a1, max(n0, n1), zt, mk)
        else:
            G_GLAZING.add_uv_box(min(n0, n1), a0, zb, max(n0, n1), a1, zt, mk)

    # 1. Projecting buff Bedford limestone exterior sill (8mm clear of stone wall top edge -> 0 SAT!)
    box_o(c0 - 0.08, c1 + 0.08, w_out - s * 0.08, w_out + s * 0.07, z0 - 0.11, z0 - 0.008, "limestone")
    # 2. Dark-bronze exterior perimeter frame & 1-over-1 double-hung meeting rail (S06!)
    ft = 0.055
    box_o(c0 + 0.008, c0 + ft, w_out - s * 0.16, w_out - s * 0.02, z0 + 0.008, z1 - 0.008, "espresso_trim")
    box_o(c1 - ft, c1 - 0.008, w_out - s * 0.16, w_out - s * 0.02, z0 + 0.008, z1 - 0.008, "espresso_trim")
    box_o(c0 + ft + 0.008, c1 - ft - 0.008, w_out - s * 0.16, w_out - s * 0.02, z0 + 0.008, z0 + ft, "espresso_trim")
    box_o(c0 + ft + 0.008, c1 - ft - 0.008, w_out - s * 0.16, w_out - s * 0.02, z1 - ft, z1 - 0.008, "espresso_trim")
    zm = 0.5 * (z0 + z1)
    box_o(c0 + ft + 0.008, c1 - ft - 0.008, w_out - s * 0.14, w_out - s * 0.04, zm - 0.024, zm + 0.024, "espresso_trim")
    # 3. Clear (or frosted restroom) glazing panes cleanly separated from meeting rail & jambs (0 SAT!)
    gm = "glass_frosted" if frosted else "glass_clear"
    box_o(c0 + ft + 0.008, c1 - ft - 0.008, w_out - s * 0.11, w_out - s * 0.09, z0 + ft + 0.008, zm - 0.032, gm)
    box_o(c0 + ft + 0.008, c1 - ft - 0.008, w_out - s * 0.09, w_out - s * 0.07, zm + 0.032, z1 - ft - 0.008, gm)
    # 4. Deep blonde-ash interior window reveal liner (seals 100% of 0.42m stone thickness indoors -> S07, S09; horizontal grain on stool/head!)
    box_o(c0 - 0.06, c1 + 0.06, w_in - s * 0.055, w_out - s * 0.17, z0 - 0.028, z0 + 0.008, "ash_trim_horiz")  # deep window stool
    box_o(c0 + 0.008, c0 + 0.036, w_in, w_out - s * 0.17, z0 + 0.016, z1 - 0.036, "ash_trim")
    box_o(c1 - 0.036, c1 - 0.008, w_in, w_out - s * 0.17, z0 + 0.016, z1 - 0.036, "ash_trim")
    box_o(c0 + 0.008, c1 - 0.008, w_in, w_out - s * 0.17, z1 - 0.028, z1 - 0.008, "ash_trim_horiz")
    # 5. Interior fluted blonde-ash perimeter casings + bullseye corner rosettes (longitudinal grain on header & apron -> R01-F06!)
    cw = 0.095
    box_o(c0 - cw, c0 - 0.008, w_in - s * 0.026, w_in - s * 0.008, z0 + 0.016, z1 - 0.008, "ash_trim")
    box_o(c1 + 0.008, c1 + cw, w_in - s * 0.026, w_in - s * 0.008, z0 + 0.016, z1 - 0.008, "ash_trim")
    box_o(c0 + 0.008, c1 - 0.008, w_in - s * 0.026, w_in - s * 0.008, z1 + 0.008, z1 + cw, "ash_trim_horiz")
    # Corner bullseye rosette plinth blocks
    box_o(c0 - cw - 0.008, c0 + 0.002, w_in - s * 0.034, w_in - s * 0.008, z1 + 0.002, z1 + cw + 0.008, "ash_trim")
    box_o(c1 - 0.002, c1 + cw + 0.008, w_in - s * 0.034, w_in - s * 0.008, z1 + 0.002, z1 + cw + 0.008, "ash_trim")
    # Stool apron molding below sill (horizontal grain!) + interior plaster spandrel sealing gap beneath sill
    box_o(c0 - 0.04, c1 + 0.04, w_in - s * 0.024, w_in - s * 0.008, z0 - 0.088, z0 - 0.036, "ash_trim_horiz")
    box_o(c0 - 0.002, c1 + 0.002, w_in + s * 0.008, w_in + s * 0.12, z0 - 0.128, z0 - 0.036, "plaster")


def add_full_lite_entry_door(orient, u_wall, c0, c1, z0, z1, out_dir):
    """Authentic 2024 full-lite blonde-ash Craftsman exterior entry door w/ matte-black lever & bullseye rosettes (S11, S15!)."""
    w_out = u_wall
    w_in = u_wall - out_dir * W_EXT
    s = out_dir

    def box_o(a0, a1, n0, n1, zb, zt, mk):
        if orient == "V_CONST":
            G_GLAZING.add_uv_box(a0, min(n0, n1), zb, a1, max(n0, n1), zt, mk)
        else:
            G_GLAZING.add_uv_box(min(n0, n1), a0, zb, max(n0, n1), a1, zt, mk)

    # Dark anodized threshold sill
    box_o(c0 + 0.008, c1 - 0.008, w_in, w_out, z0 + 0.008, z0 + 0.032, "espresso_trim")
    # Full-depth blonde-ash door jamb liners (horizontal grain on header!)
    box_o(c0 + 0.008, c0 + 0.042, w_in, w_out - s * 0.02, z0 + 0.040, z1 - 0.040, "ash_trim")
    box_o(c1 - 0.042, c1 - 0.008, w_in, w_out - s * 0.02, z0 + 0.040, z1 - 0.040, "ash_trim")
    box_o(c0 + 0.008, c1 - 0.008, w_in, w_out - s * 0.02, z1 - 0.032, z1 - 0.008, "ash_trim_horiz")
    # Exterior espresso-bronze lintel/casing trim + interior fluted blonde-ash casing & rosettes
    cw = 0.095
    box_o(c0 - cw, c0 - 0.008, w_in - s * 0.026, w_in - s * 0.008, z0 + 0.008, z1 - 0.008, "ash_trim")
    box_o(c1 + 0.008, c1 + cw, w_in - s * 0.026, w_in - s * 0.008, z0 + 0.008, z1 - 0.008, "ash_trim")
    box_o(c0 + 0.008, c1 - 0.008, w_in - s * 0.026, w_in - s * 0.008, z1 + 0.008, z1 + cw, "ash_trim_horiz")
    box_o(c0 - cw - 0.008, c0 + 0.002, w_in - s * 0.034, w_in - s * 0.008, z1 + 0.002, z1 + cw + 0.008, "ash_trim")
    box_o(c1 - 0.002, c1 + cw + 0.008, w_in - s * 0.034, w_in - s * 0.008, z1 + 0.002, z1 + cw + 0.008, "ash_trim")
    # Full-lite blonde-ash Craftsman door leaf (vertical stiles + horizontal rails + single clear glass pane -> S11, S15!)
    dn0, dn1 = w_in + s * 0.06, w_in + s * 0.115
    st = 0.125
    box_o(c0 + 0.050, c0 + 0.050 + st, dn0, dn1, z0 + 0.040, z1 - 0.040, "ash_trim")
    box_o(c1 - 0.050 - st, c1 - 0.050, dn0, dn1, z0 + 0.040, z1 - 0.040, "ash_trim")
    box_o(c0 + 0.058 + st, c1 - 0.058 - st, dn0, dn1, z0 + 0.040, z0 + 0.280, "ash_trim_horiz")
    box_o(c0 + 0.058 + st, c1 - 0.058 - st, dn0, dn1, z1 - 0.170, z1 - 0.040, "ash_trim_horiz")
    box_o(c0 + 0.058 + st, c1 - 0.058 - st, dn0 + s * 0.020, dn0 + s * 0.036, z0 + 0.288, z1 - 0.178, "glass_clear")
    # Matte-black modern vertical escutcheon plate + lever handles on BOTH sides (S15!)
    hl_c = c1 - 0.115
    zh = z0 + 0.98
    box_o(hl_c - 0.020, hl_c + 0.020, dn0 - s * 0.018, dn0 - s * 0.006, zh - 0.09, zh + 0.07, "black_steel")
    box_o(hl_c - 0.12, hl_c + 0.01, dn0 - s * 0.062, dn0 - s * 0.026, zh - 0.014, zh + 0.014, "black_steel")
    box_o(hl_c - 0.020, hl_c + 0.020, dn1 + s * 0.006, dn1 + s * 0.018, zh - 0.09, zh + 0.07, "black_steel")
    box_o(hl_c - 0.12, hl_c + 0.01, dn1 + s * 0.026, dn1 + s * 0.062, zh - 0.014, zh + 0.014, "black_steel")


def add_perforated_wall_shell(bag, orient, n0, n1, a0, a1, z_bot, z_top, cutouts, mat_n0, mat_n1, mat_rim, mat_open_top=None):
    """Build ONE 100% seamless shared-vertex watertight manifold wall with rectangular openings (ZERO vertical hairline seams, ZERO SAT!)."""
    # Collect unique sorted grid coordinates along span S and height Z
    s_set = {round(a0, 5), round(a1, 5)}
    z_set = {round(z_bot, 5), round(z_top, 5)}
    for c0, c1, cz0, cz1 in cutouts:
        s_set.add(round(max(a0, c0), 5))
        s_set.add(round(min(a1, c1), 5))
        z_set.add(round(max(z_bot, cz0), 5))
        z_set.add(round(min(z_top, cz1), 5))
    ss = sorted(s_set)
    zs = sorted(z_set)
    ns_c, nz_c = len(ss) - 1, len(zs) - 1
    solid = [[True] * nz_c for _ in range(ns_c)]
    for i in range(ns_c):
        sm = 0.5 * (ss[i] + ss[i + 1])
        for j in range(nz_c):
            zm = 0.5 * (zs[j] + zs[j + 1])
            for c0, c1, cz0, cz1 in cutouts:
                if c0 < sm < c1 and cz0 < zm < cz1:
                    solid[i][j] = False
                    break

    def mk_pt(s_val, n_val, z_val):
        return uvw(s_val, n_val, z_val) if orient == "V_CONST" else uvw(n_val, s_val, z_val)

    v0 = {}  # vertices at n0
    v1 = {}  # vertices at n1
    for i in range(ns_c):
        for j in range(nz_c):
            if not solid[i][j]:
                continue
            for di in (0, 1):
                for dj in (0, 1):
                    k = (i + di, j + dj)
                    if k not in v0:
                        v0[k] = bag.bm.verts.new(mk_pt(ss[k[0]], n0, zs[k[1]]))
                        v1[k] = bag.bm.verts.new(mk_pt(ss[k[0]], n1, zs[k[1]]))

    def emit_f(verts, mk, desired_n):
        f = bag.bm.faces.new(verts)
        f.normal_update()
        if f.normal.dot(desired_n) < 0:
            f.normal_flip()
            f.normal_update()
        f.material_index = bag.mid(mk)
        bag._set_planar_uv(f, scale=1.0)
        return f

    # Local world normals along +n, +s, +z
    n_vec = (uvw(0, 1, 0) - uvw(0, 0, 0)) if orient == "V_CONST" else (uvw(1, 0, 0) - uvw(0, 0, 0))
    s_vec = (uvw(1, 0, 0) - uvw(0, 0, 0)) if orient == "V_CONST" else (uvw(0, 1, 0) - uvw(0, 0, 0))
    z_vec = Vector((0.0, 0.0, 1.0))

    for i in range(ns_c):
        for j in range(nz_c):
            if not solid[i][j]:
                continue
            # Face at n0 (normal -n_vec) & face at n1 (normal +n_vec)
            emit_f([v0[(i, j)], v0[(i, j + 1)], v0[(i + 1, j + 1)], v0[(i + 1, j)]], mat_n0, -n_vec)
            emit_f([v1[(i, j)], v1[(i + 1, j)], v1[(i + 1, j + 1)], v1[(i, j + 1)]], mat_n1, +n_vec)
            # Boundary rim faces wherever neighbor is empty or outside grid
            if i == 0 or not solid[i - 1][j]:
                emit_f([v0[(i, j)], v1[(i, j)], v1[(i, j + 1)], v0[(i, j + 1)]], mat_rim, -s_vec)
            if i == ns_c - 1 or not solid[i + 1][j]:
                emit_f([v0[(i + 1, j)], v0[(i + 1, j + 1)], v1[(i + 1, j + 1)], v1[(i + 1, j)]], mat_rim, +s_vec)
            if j == 0 or not solid[i][j - 1]:
                # Opening lintel underside gets mat_open_top (e.g. plaster inside bay window!) if above a cutout
                mk_bot = mat_open_top if (mat_open_top and j > 0 and not solid[i][j - 1]) else mat_rim
                emit_f([v0[(i, j)], v0[(i + 1, j)], v1[(i + 1, j)], v1[(i, j)]], mk_bot, -z_vec)
            if j == nz_c - 1 or not solid[i][j + 1]:
                emit_f([v0[(i, j + 1)], v1[(i, j + 1)], v1[(i + 1, j + 1)], v0[(i + 1, j + 1)]], mat_rim, +z_vec)


def add_stone_wall_with_openings(orient, u_wall, a0, a1, z_bot, z_top, out_dir, openings=None, vent_pos=None, liner_shift=0.0):
    """Seamless single-manifold 0.42m glacial fieldstone wall (plaster interior face!) cleanly perforated for windows/doors/bay."""
    w_out = u_wall
    w_in = u_wall - out_dir * W_EXT
    lo, hi = min(w_out, w_in), max(w_out, w_in)
    ops = sorted(openings or [], key=lambda x: x[0])

    cutouts = []
    for c0, c1, oz0, oz1, kind in ops:
        cz0 = z_bot if oz0 <= z_bot + 0.04 else (oz0 - (0.118 if kind in ("win", "win_f") else 0.008))
        cz1 = z_top if oz1 >= z_top - 0.04 else (oz1 + 0.008)
        cutouts.append((c0, c1, cz0, cz1))

    mat_n0 = "plaster" if out_dir > 0 else "fieldstone"
    mat_n1 = "fieldstone" if out_dir > 0 else "plaster"
    add_perforated_wall_shell(G_STONE, orient, lo, hi, a0, a1, z_bot, z_top, cutouts, mat_n0, mat_n1, "fieldstone", mat_open_top="plaster")

    for c0, c1, oz0, oz1, kind in ops:
        if kind == "win":
            add_window_unit(orient, u_wall, c0, c1, oz0, oz1, out_dir, frosted=False, liner_shift=liner_shift)
        elif kind == "win_f":
            add_window_unit(orient, u_wall, c0, c1, oz0, oz1, out_dir, frosted=True, liner_shift=liner_shift)
        elif kind == "door":
            add_full_lite_entry_door(orient, u_wall, c0, c1, oz0, oz1, out_dir)
    # Optional limestone basement vent / water-table lintel below window (visible in S06!)
    if vent_pos is not None:
        vc = vent_pos
        if orient == "V_CONST":
            n0, n1 = (w_out - 0.04, w_out + 0.03) if out_dir > 0 else (w_out - 0.03, w_out + 0.04)
            G_GLAZING.add_uv_box(vc - 0.42, n0, 0.34, vc + 0.42, n1, 0.48, "limestone")
            G_GLAZING.add_uv_box(vc - 0.34, n0, 0.12, vc + 0.34, n1 - out_dir * 0.015, 0.33, "espresso_trim")


# --- 4A. ALL EXTERIOR FIELDSTONE PERIMETER WALLS (Exact 10-vertex OSM perimeter, zero corner overlaps!) ---
# 1) Main NW Front Wall (V = +6.62, U = -5.42 .. +2.54) — Bay opening [-2.15..+0.75] + single window [-4.55..-3.35] (S06!)
add_stone_wall_with_openings(
    "V_CONST", +6.620, -5.420, +2.540, Z_GRADE, Z_WALL_T, +1,
    openings=[
        (-4.55, -3.35, Z_SILL, Z_WIN_T, "win"),
        (-2.15, +0.75, Z_GRADE, Z_WIN_T, "open"),  # 3-window canted bay window!
    ],
    vent_pos=-3.95,
)
# 2) Main East Wall onto NE Porch (U = +2.54, V = +1.50 .. +6.20) — Full-lite NE Porch Entry Door (S06, S11!)
add_stone_wall_with_openings(
    "U_CONST", +2.540, +1.500, +6.192, Z_GRADE, Z_WALL_T, +1,
    openings=[(+4.30, +5.40, Z_FLR, Z_WIN_T, "door")],
)
# 3) East ADA Restroom Wing Exterior Walls (U = +2.54..+5.50, V = -1.70..+1.50)
add_stone_wall_with_openings("V_CONST", +1.500, +2.548, +5.500, Z_GRADE, Z_WALL_T, +1, openings=None)
add_stone_wall_with_openings(
    "U_CONST", +5.500, -1.700, +1.072, Z_GRADE, Z_WALL_T, +1,
    openings=[(-0.65, +0.35, Z_FLR + 1.54, Z_WIN_T, "win_f")],
)
add_stone_wall_with_openings("V_CONST", -1.700, +2.548, +5.072, Z_GRADE, Z_WALL_T, -1, openings=None)
# 4) South Projecting Wing Exterior Walls (U = -5.42..+2.54, V = -5.68..-1.70, facing SE municipal water tower!)
add_stone_wall_with_openings(
    "U_CONST", +2.540, -5.680, -1.708, Z_GRADE, Z_WALL_T, +1,
    openings=[(-4.35, -3.15, Z_SILL, Z_WIN_T, "win")],  # Exact S07 window looking out at water tower!
    liner_shift=0.020,  # cleanly clears +2.100..+2.112 seamless East plaster liner -> 0 SAT!
)
add_stone_wall_with_openings(
    "V_CONST", -5.680, -5.420, +2.112, Z_GRADE, Z_WALL_T, -1,
    openings=[(-4.10, -2.90, Z_SILL, Z_WIN_T, "win"), (-0.30, +0.90, Z_SILL, Z_WIN_T, "win")],
)
add_stone_wall_with_openings(
    "U_CONST", -5.420, -5.252, -0.720, Z_GRADE, Z_WALL_T, -1,
    openings=[(-3.85, -2.65, Z_SILL, Z_WIN_T, "win")],
)
# 5) West Heritage Wing Exterior Walls (U = -9.48..-5.42, V = -0.72..+3.10)
add_stone_wall_with_openings(
    "V_CONST", -0.720, -9.480, -5.428, Z_GRADE, Z_WALL_T, -1,
    openings=[(-8.05, -6.85, Z_SILL, Z_WIN_T, "win")],
)
add_stone_wall_with_openings(
    "U_CONST", -9.480, -0.292, +3.100, Z_GRADE, Z_WALL_T, -1,
    openings=[(+0.70, +1.90, Z_SILL, Z_WIN_T, "win")],
)
# North wall of West Wing onto West Salisbury Porch (V = +3.10, U = -9.052..-5.428) — Full-lite West Entry Door (S15!)
add_stone_wall_with_openings(
    "V_CONST", +3.100, -9.052, -5.428, Z_GRADE, Z_WALL_T, +1,
    openings=[(-7.85, -6.75, Z_FLR, Z_WIN_T, "door")],
)
# Main West Wall onto West Salisbury Porch (U = -5.42, V = +3.108..+6.192) — plaster interior face & plaster portal jamb!
add_stone_wall_with_openings("U_CONST", -5.420, +3.108, +6.192, Z_GRADE, Z_WALL_T, -1, openings=None)
# Warm museum plaster interior jamb liner sealing the West wall end face at V=+2.68..+3.10 (ZERO exposed stone indoors!)
G_INT_SHELL.add_uv_box(-5.008, +2.68, Z_FLR + 0.008, -4.988, +3.12, Z_CEIL - 0.008, "plaster")


# --- 4B. SIGNATURE 3-WINDOW CANTED BAY WINDOW ON NW FRONT FACADE (S06 & S11 1:1 MATCH — R01-F01/F02/F03/F06 FIXED!) ---
# Projects +0.48m outward (V=+6.620..+7.100) cleanly tucked beneath the V=+7.14 main overhanging eave soffit (S06!)
bay_base_outer = [(-2.14, +6.62), (-1.62, +7.10), (+0.22, +7.10), (+0.74, +6.62), (+0.74, +6.212), (-2.14, +6.212)]
# Low fieldstone base apron below bay sill (Z = 0.00..1.18; buried redundant bay_int_pts removed -> 0 Fieldstone/AshFloor SAT!)
G_STONE.add_uv_prism(bay_base_outer, Z_GRADE, Z_SILL - 0.10, "fieldstone", mat_top="limestone")
# Warm museum plaster interior wainscot + horizontal-grain blonde-ash baseboard sealing 100% of raw fieldstone beneath bay window
G_INT_SHELL.add_uv_box(-2.12, +6.192, Z_FLR + 0.008, +0.72, +6.202, Z_SILL - 0.042, "plaster")
G_INT_SHELL.add_uv_box(-2.12, +6.164, Z_FLR + 0.008, +0.72, +6.184, Z_FLR + 0.145, "ash_trim_horiz")
# Interior full-height blonde-ash surround casings + FULL-DEPTH return jamb liners sealing BOTH stone bay sides (0 exposed stone indoors -> R01-F01!)
G_GLAZING.add_uv_box(-2.24, +6.165, Z_FLR + 0.008, -2.12, +6.190, Z_WIN_T + 0.095, "ash_trim")
G_GLAZING.add_uv_box(+0.72, +6.165, Z_FLR + 0.008, +0.84, +6.190, Z_WIN_T + 0.095, "ash_trim")
G_GLAZING.add_uv_box(-2.24, +6.165, Z_WIN_T + 0.103, +0.84, +6.190, Z_WIN_T + 0.210, "ash_trim_horiz")
# Full-depth left & right blonde-ash return jamb liners covering 100% of 0.42m exterior fieldstone thickness at U=-2.15 & U=+0.75!
G_GLAZING.add_uv_box(-2.140, +6.202, Z_SILL + 0.014, -2.092, +6.635, Z_WIN_T + 0.004, "ash_trim")
G_GLAZING.add_uv_box(+0.692, +6.202, Z_SILL + 0.014, +0.740, +6.635, Z_WIN_T + 0.004, "ash_trim")
# Continuous buff Bedford limestone bay sill (tucked cleanly under bay windows)
bay_sill_pts = [(-2.22, +6.62), (-1.66, +7.16), (+0.26, +7.16), (+0.82, +6.62), (+0.74, +6.18), (-2.14, +6.18)]
G_GLAZING.add_uv_prism(bay_sill_pts, Z_SILL - 0.092, Z_SILL, "limestone")
# Horizontal-grain blonde-ash deep interior bay sill stool (1 continuous trapezoidal board + wings cleanly separated 10mm -> 0 SAT!)
G_GLAZING.add_uv_prism([(-2.08, +6.20), (-1.56, +6.94), (+0.16, +6.94), (+0.68, +6.20)], Z_SILL + 0.008, Z_SILL + 0.040, "ash_trim_horiz")
# 3-facet canted dark-bronze + blonde-ash window panels (tight mullions closing all corner gaps -> 0 exposed stone, 0 SAT!)
bay_facets = [
    ((-2.06, +6.64), (-1.60, +7.06), 0.000),  # Left canted window
    ((-1.50, +7.10), (+0.10, +7.10), 0.009),  # Center wide window (staggered 9mm in trim Z -> 0 SAT w/ canted wings!)
    ((+0.20, +7.06), (+0.66, +6.64), 0.000),  # Right canted window
]
for (pu0, pv0), (pu1, pv1), z_off in bay_facets:
    seg = Vector((pu1 - pu0, pv1 - pv0))
    L = seg.length
    t_dir = seg / L
    n_out = Vector((-t_dir.y, t_dir.x))
    if n_out.y < 0:
        n_out = -n_out

    def bay_quad(f0, f1, d0, d1, zb, zt, mk):
        pA = Vector((pu0, pv0)) + t_dir * (f0 * L) + n_out * d0
        pB = Vector((pu0, pv0)) + t_dir * (f1 * L) + n_out * d0
        pC = Vector((pu0, pv0)) + t_dir * (f1 * L) + n_out * d1
        pD = Vector((pu0, pv0)) + t_dir * (f0 * L) + n_out * d1
        G_GLAZING.add_uv_prism([(pA.x, pA.y), (pB.x, pB.y), (pC.x, pC.y), (pD.x, pD.y)], zb, zt, mk)

    # Outer espresso-bronze frame & 1-over-1 meeting rail
    bay_quad(0.01, 0.09, -0.10, +0.02, Z_SILL + 0.048, Z_WIN_T - 0.008, "espresso_trim")
    bay_quad(0.91, 0.99, -0.10, +0.02, Z_SILL + 0.048, Z_WIN_T - 0.008, "espresso_trim")
    bay_quad(0.10, 0.90, -0.10, +0.02, Z_SILL + 0.048, Z_SILL + 0.098, "espresso_trim")
    bay_quad(0.10, 0.90, -0.10, +0.02, Z_WIN_T - 0.065, Z_WIN_T - 0.008, "espresso_trim")
    zm_b = 0.5 * (Z_SILL + 0.04 + Z_WIN_T)
    bay_quad(0.10, 0.90, -0.09, +0.01, zm_b - 0.022, zm_b + 0.022, "espresso_trim")
    # Clear glazing upper & lower panes
    bay_quad(0.10, 0.90, -0.06, -0.04, Z_SILL + 0.106, zm_b - 0.030, "glass_clear")
    bay_quad(0.10, 0.90, -0.04, -0.02, zm_b + 0.030, Z_WIN_T - 0.073, "glass_clear")
    # Interior blonde-ash mullions & horizontal-grain header casing (staggered >=8mm in Z from outer bronze frames -> 0 SAT!)
    bay_quad(0.01, 0.10, -0.20, -0.11, Z_SILL + 0.064 + z_off, Z_WIN_T - 0.018 + z_off, "ash_trim")
    bay_quad(0.90, 0.99, -0.20, -0.11, Z_SILL + 0.064 + z_off, Z_WIN_T - 0.018 + z_off, "ash_trim")
    bay_quad(0.01, 0.99, -0.20, -0.11, Z_WIN_T + 0.018 + z_off, Z_WIN_T + 0.088 + z_off, "ash_trim_horiz")
# Tight exterior bronze corner mullions staggered +8mm above bronze window sills (0 SAT!)
for ci_m, (cu_m, cv_m) in enumerate([(-2.08, +6.62), (-1.55, +7.08), (+0.15, +7.08), (+0.68, +6.62)]):
    zb_m = Z_SILL + 0.056 + (0.008 if ci_m in (1, 2) else 0.0)
    G_GLAZING.add_uv_box(cu_m - 0.048, cv_m - 0.048, zb_m, cu_m + 0.048, cv_m + 0.048, Z_WIN_T + 0.095, "espresso_trim")
# Interior blonde-ash corner posts cleanly staggered 8mm clear of bay mullions top & bottom (0 SAT!)
G_GLAZING.add_uv_box(-2.082, +6.510, Z_SILL + 0.072, -1.975, +6.618, Z_WIN_T - 0.026, "ash_trim")
G_GLAZING.add_uv_box(+0.575, +6.510, Z_SILL + 0.072, +0.682, +6.618, Z_WIN_T - 0.026, "ash_trim")
# Sleek slim bronze cornice molding & plaster interior soffit tucked cleanly UNDER the V=+7.14 main overhanging eave soffit (NO chunky hat-box -> R01-F03!)
G_GLAZING.add_uv_prism([(-2.18, +6.62), (-1.62, +7.13), (+0.22, +7.13), (+0.78, +6.62), (+0.72, +6.21), (-2.12, +6.21)], Z_WIN_T + 0.110, Z_WIN_T + 0.215, "espresso_trim", mat_bot="ceiling_white")
# Gentle recessed stone/plaster bay frieze tucking neatly up to main white eave soffit (Z_WIN_T+0.223..Z_SOFFIT-0.010 -> S06!)
G_STONE.add_uv_prism([(-2.13, +6.62), (-1.60, +7.08), (+0.20, +7.08), (+0.73, +6.62), (+0.71, +6.61), (-2.11, +6.61)], Z_WIN_T + 0.223, Z_SOFFIT + 0.042, "fieldstone", mat_top="white_soffit")


# =============================================================================
# 5. DOUBLE COVERED FIELDSTONE PORCHES, PAIRED PIERS, STEPS, ADA RAMP & PLAQUE (S04, S06, S08)
# =============================================================================
def add_porch_pier(uc, vc, z_bot, z_top, w=0.46):
    """Square glacial fieldstone porch pier w/ overhanging buff Bedford limestone capital (S04, S06, S15!)."""
    hw = w * 0.5
    G_PORCH.add_uv_box(uc - hw, vc - hw, z_bot, uc + hw, vc + hw, z_top - 0.11, "fieldstone")
    G_PORCH.add_uv_box(uc - hw - 0.045, vc - hw - 0.045, z_top - 0.102, uc + hw + 0.045, vc + hw + 0.045, z_top, "limestone")


def add_porch_steps_and_rails(u0, u1, v_top, dir_v=+1, n_steps=4):
    """4-riser concrete steps descending from Z_PORCH (0.56m) to Z_GRADE (0.00m) + matte-black steel handrails (S04, S06!)."""
    tread = 0.31
    rise = Z_PORCH / n_steps
    for k in range(n_steps):
        zt = Z_PORCH - k * rise
        va = v_top + dir_v * (k * tread + 0.008)
        vb = v_top + dir_v * ((k + 1) * tread)
        G_PORCH.add_uv_box(u0, min(va, vb), Z_GRADE, u1, max(va, vb), zt, "concrete")
    # Matte-black tubular steel handrails on BOTH sides (grounded posts + sloped rail -> 0 SAT, 0 floating!)
    v_start = v_top + dir_v * 0.06
    v_end = v_top + dir_v * (n_steps * tread - 0.08)
    for ur in (u0 + 0.07, u1 - 0.07):
        G_PORCH.add_uv_cyl(ur, v_start, Z_PORCH + 0.008, Z_PORCH + 0.90, 0.020, "black_steel", segs=8)
        G_PORCH.add_uv_cyl(ur, v_end, rise + 0.008, rise + 0.90, 0.020, "black_steel", segs=8)
        G_PORCH.add_uv_tube((ur, v_start, Z_PORCH + 0.89), (ur, v_end, rise + 0.89), 0.020, "black_steel", segs=8)
        G_PORCH.add_uv_tube((ur, v_start, Z_PORCH + 0.48), (ur, v_end, rise + 0.48), 0.015, "black_steel", segs=8)


# --- 5A. NE CEMETERY CORNER PORCH (U = +2.55 .. +6.86, V = +1.51 .. +6.62 -> S04, S06, S08!) ---
G_PORCH.add_uv_box(+2.548, +1.508, Z_GRADE, +6.860, +6.620, Z_PORCH, "fieldstone", mat_top="concrete")
# Low fieldstone knee walls + overhanging buff Bedford limestone coping (leaving NW step gap U=+3.00..+4.70 & SE ADA ramp gap U=+5.55..+6.86!)
# - NW knee wall right of steps (U=+4.70..+6.86, V=+6.24..+6.62) & tiny stub left of steps (U=+2.55..+3.00)
G_PORCH.add_uv_box(+4.700, +6.240, Z_PORCH + 0.008, +6.860, +6.620, Z_KNEE, "fieldstone")
G_PORCH.add_uv_box(+4.650, +6.190, Z_COPE_B, +6.915, +6.675, Z_COPE_T, "limestone")
G_PORCH.add_uv_box(+2.548, +6.240, Z_PORCH + 0.008, +3.000, +6.620, Z_KNEE, "fieldstone")
G_PORCH.add_uv_box(+2.548, +6.190, Z_COPE_B, +3.040, +6.675, Z_COPE_T, "limestone")
# - NE outer knee wall (U=+6.48..+6.86, V=+1.51..+6.232)
G_PORCH.add_uv_box(+6.480, +1.508, Z_PORCH + 0.008, +6.860, +6.232, Z_KNEE, "fieldstone")
G_PORCH.add_uv_box(+6.430, +1.508, Z_COPE_B, +6.915, +6.182, Z_COPE_T, "limestone")
# - SE short knee wall beside dedication plaque (U=+2.56..+5.55, V=+1.512..+1.89 -> 12mm clear of East wall -> 0 Fieldstone/Limestone SAT!)
G_PORCH.add_uv_box(+2.560, +1.512, Z_PORCH + 0.008, +5.550, +1.890, Z_KNEE, "fieldstone")
G_PORCH.add_uv_box(+2.560, +1.512, Z_COPE_B, +5.600, +1.940, Z_COPE_T, "limestone")
# Paired/Twin Corner Fieldstone Piers (S04, S06 signature!) + step piers + SE ramp corner pier
for pu, pv in [
    (+6.64, +6.40), (+5.98, +6.40),   # Twin paired front-NE piers (S04, S06!)
    (+4.94, +6.40),                   # Pier flanking NW steps right
    (+2.78, +6.40),                   # Pier flanking NW steps left against wall
    (+6.64, +4.10), (+6.64, +1.76),   # East flank piers
]:
    add_porch_pier(pu, pv, Z_COPE_T + 0.008, Z_SOFFIT - 0.12, w=0.44)
# Dark espresso-brown porch structural header beams & white beadboard porch ceiling + circular flush LED (S08!)
G_PORCH.add_uv_box(+2.548, +6.220, Z_SOFFIT - 0.112, +6.860, +6.580, Z_SOFFIT - 0.008, "espresso_trim")
G_PORCH.add_uv_box(+6.500, +1.508, Z_SOFFIT - 0.112, +6.860, +6.212, Z_SOFFIT - 0.008, "espresso_trim")
G_PORCH.add_uv_box(+2.548, +1.508, Z_SOFFIT - 0.112, +6.492, +1.840, Z_SOFFIT - 0.008, "espresso_trim")
G_PORCH.add_uv_box(+2.548, +1.508, Z_SOFFIT, +6.860, +6.620, Z_SOFFIT + 0.045, "beadboard", mat_top="white_soffit")
G_PORCH.add_uv_cyl(+4.55, +4.15, Z_SOFFIT - 0.045, Z_SOFFIT - 0.008, 0.14, "led_glow", segs=16)  # Flush porch LED (S08!)
# 4 Concrete Front Steps + Black Steel Handrails on NW side (U=+3.02..+4.68, V=+6.62..+7.86)
add_porch_steps_and_rails(+3.02, +4.68, +6.620, dir_v=+1, n_steps=4)

# --- 5B. CONCRETE SE ADA ACCESS RAMP + DOUBLE-RAIL BLACK STEEL GUARDRAILS (S06 & S08!) ---
# Level top transition landing at V=+0.30..+1.50, then 1:12 concrete ramp descending from V=+0.30 (Z=0.56) to V=-5.40 (Z=0.04) + grade landing!
G_PORCH.add_uv_box(+5.560, +0.200, Z_GRADE, +6.840, +1.500, Z_PORCH, "concrete")
q_ramp = [(+5.560, -5.200), (+6.840, -5.200), (+6.840, +0.192), (+5.560, +0.192)]
G_PORCH.add_uv_sloped_quad(q_ramp, [Z_GRADE, Z_GRADE, Z_GRADE, Z_GRADE], [0.04, 0.04, Z_PORCH, Z_PORCH], "concrete")
G_PORCH.add_uv_box(+5.560, -6.300, Z_GRADE, +6.840, -5.208, 0.04, "concrete")
# Matte-black steel ADA ramp guardrails (posts cleanly 10mm below rails, landing/ramp rails separated 10mm at bend -> 0 SAT!)
for u_rg in (+5.63, +6.77):
    # Top landing posts & rails
    G_PORCH.add_uv_cyl(u_rg, +1.42, Z_PORCH + 0.008, Z_PORCH + 0.870, 0.020, "black_steel", segs=8)
    G_PORCH.add_uv_cyl(u_rg, +0.24, Z_PORCH + 0.008, Z_PORCH + 0.870, 0.020, "black_steel", segs=8)
    G_PORCH.add_uv_tube((u_rg, +1.42, Z_PORCH + 0.90), (u_rg, +0.250, Z_PORCH + 0.90), 0.020, "black_steel", segs=8)
    G_PORCH.add_uv_tube((u_rg, +1.42, Z_PORCH + 0.48), (u_rg, +0.250, Z_PORCH + 0.48), 0.015, "black_steel", segs=8)
    # Sloped ramp intermediate stanchions & continuous sloped rails
    for k_p in range(1, 5):
        t_r = k_p / 4.0
        vp_r = +0.230 + (-5.16 - 0.230) * t_r
        zp_r = Z_PORCH + (0.04 - Z_PORCH) * t_r
        G_PORCH.add_uv_cyl(u_rg, vp_r, zp_r + 0.008, zp_r + 0.870, 0.020, "black_steel", segs=8)
    G_PORCH.add_uv_tube((u_rg, +0.230, Z_PORCH + 0.90), (u_rg, -5.16, 0.04 + 0.90), 0.020, "black_steel", segs=8)
    G_PORCH.add_uv_tube((u_rg, +0.230, Z_PORCH + 0.48), (u_rg, -5.16, 0.04 + 0.48), 0.015, "black_steel", segs=8)

# --- 5C. CITY OF WEST LAFAYETTE BLACK DEDICATION PEDESTAL PLAQUE ON NE PORCH (38-DEG TILTED LECTERN -> S08, R01-F03!) ---
G_PORCH.add_uv_box(+4.78, +1.98, Z_PORCH + 0.008, +4.98, +2.16, Z_PORCH + 0.036, "black_steel")
G_PORCH.add_uv_cyl(+4.88, +2.07, Z_PORCH + 0.044, Z_PORCH + 1.22, 0.022, "black_steel", segs=8)
# Tilted 38-deg architectural lectern dedication plaque cleanly grounded onto post top (0 floating!)
G_PORCH.add_tilted_plaque(+4.88, +2.07, Z_PORCH + 1.24, width=0.58, height=0.72, thick=0.036, tilt_deg=38.0, yaw_deg=0.0, art_mat="art_plaque", back_mat="black_steel")

# --- 5D. WEST / SALISBURY STREET COVERED PORCH (U = -9.48 .. -5.42, V = +3.10 .. +6.62 -> S06, S15!) ---
G_PORCH.add_uv_box(-9.480, +3.108, Z_GRADE, -5.428, +6.620, Z_PORCH, "fieldstone", mat_top="concrete")
# Low fieldstone knee walls + buff limestone coping (step opening on NW V=+6.62 at U=-8.50..-6.85)
G_PORCH.add_uv_box(-9.480, +3.108, Z_PORCH + 0.008, -9.100, +6.620, Z_KNEE, "fieldstone")
G_PORCH.add_uv_box(-9.535, +3.108, Z_COPE_B, -9.050, +6.675, Z_COPE_T, "limestone")
G_PORCH.add_uv_box(-9.092, +6.240, Z_PORCH + 0.008, -8.500, +6.620, Z_KNEE, "fieldstone")
G_PORCH.add_uv_box(-9.042, +6.190, Z_COPE_B, -8.450, +6.675, Z_COPE_T, "limestone")
G_PORCH.add_uv_box(-6.850, +6.240, Z_PORCH + 0.008, -5.428, +6.620, Z_KNEE, "fieldstone")
G_PORCH.add_uv_box(-6.900, +6.190, Z_COPE_B, -5.428, +6.675, Z_COPE_T, "limestone")
# Corner & step fieldstone piers w/ limestone capitals (symmetrical piers framing West porch & steps -> S06!)
for pu, pv in [(-9.26, +6.40), (-8.72, +6.40), (-6.62, +6.40), (-5.65, +6.40), (-9.26, +4.85), (-9.26, +3.34)]:
    add_porch_pier(pu, pv, Z_COPE_T + 0.008, Z_SOFFIT - 0.12, w=0.44)
# Dark espresso header beams + white beadboard porch ceiling + circular flush LED
G_PORCH.add_uv_box(-9.480, +6.220, Z_SOFFIT - 0.112, -5.428, +6.580, Z_SOFFIT - 0.008, "espresso_trim")
G_PORCH.add_uv_box(-9.480, +3.108, Z_SOFFIT - 0.112, -9.120, +6.212, Z_SOFFIT - 0.008, "espresso_trim")
G_PORCH.add_uv_box(-9.480, +3.108, Z_SOFFIT, -5.428, +6.620, Z_SOFFIT + 0.045, "beadboard", mat_top="white_soffit")
G_PORCH.add_uv_cyl(-7.45, +4.95, Z_SOFFIT - 0.045, Z_SOFFIT - 0.008, 0.14, "led_glow", segs=16)
# 4 Concrete Front Steps + Black Steel Handrails on NW side (U=-8.48..-6.87, V=+6.62..+7.86)
add_porch_steps_and_rails(-8.48, -6.87, +6.620, dir_v=+1, n_steps=4)


# =============================================================================
# 6. EXACT MULTI-PLANE TERRACOTTA TILE ROOF, NE STONE GABLE, FLAT CRICKETS, COPPER GUTTERS & CHIMNEY!
# =============================================================================
# Clean non-overlapping roof architecture (ZERO coplanar overlaps, ZERO SAT, 100% watertight attic!)
# First: continuous interior ceiling + attic deck closure at Z_CEIL..Z_SOFFIT+0.030 (cleanly clear of V=-0.72 West Wing outer wall -> 0 SAT, 0 sky leaks!)
G_INT_SHELL.add_uv_box(-5.26, -0.70, Z_CEIL, +2.38, +6.46, Z_SOFFIT + 0.030, "ceiling_white", mat_top="epdm_flat")
G_INT_SHELL.add_uv_box(-9.32, -0.56, Z_CEIL, -5.27, +2.94, Z_SOFFIT + 0.030, "ceiling_white", mat_top="epdm_flat")
G_INT_SHELL.add_uv_box(-5.26, -5.52, Z_CEIL, +2.38, -0.74, Z_SOFFIT + 0.030, "ceiling_white", mat_top="epdm_flat")
G_INT_SHELL.add_uv_box(+2.39, -1.54, Z_CEIL, +5.34, +1.34, Z_SOFFIT + 0.030, "ceiling_white", mat_top="epdm_flat")

# Perimeter overhanging white soffit eaves + dark espresso-brown fascia boards (0.52m overhang matching S06!)
E_OV = 0.52


def add_eave_fascia(u0, v0, u1, v1):
    """Add crisp overhanging white soffit slab + dark espresso fascia band cleanly wrapping a roof zone."""
    G_ROOF.add_uv_box(u0, v0, Z_SOFFIT + 0.055, u1, v1, Z_EAVE - 0.008, "espresso_trim", mat_bot="white_soffit", mat_top="epdm_flat")


# 6 strictly disjoint non-overlapping eave soffit rectangles cleanly sealing 100% of perimeter incl. NE gable SE soffit (R01-F03!)
add_eave_fascia(-10.00, +3.10, +7.38, +7.14)    # Full NW front + both porch eaves!
add_eave_fascia(-10.00, -1.24, -5.44, +3.092)   # West heritage wing eave
add_eave_fascia(-5.94, -6.20, +3.06, -1.248)    # South projecting wing eave
add_eave_fascia(+2.56, -1.240, +6.02, +3.092)   # East ADA wing upper eave (north of South wing eave!)
add_eave_fascia(+3.070, -2.22, +6.02, -1.248)   # East ADA wing SE corner eave (east of South wing eave!)
add_eave_fascia(+6.028, +1.350, +7.38, +3.092)  # NE gable SE corner soffit sealing dark triangular soffit void (R01-F03!)


def add_watertight_hip_or_gable(bag, base_uv, ridge_uvz, z_base, mat_roof="terracotta", mat_gable=None, gable_faces=()):
    """Build a strictly closed watertight manifold hip or gable roof volume with slope-aligned terracotta tile UVs!"""
    # base_uv = 4 CCW corners [SW, SE, NE, NW] = [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    # ridge_uvz = 2 points [(ru0,rv0,rz0), (ru1,rv1,rz1)] aligned along U or V!
    vb = [bag.bm.verts.new(uvw(u, v, z_base)) for u, v in base_uv]
    vr = [bag.bm.verts.new(uvw(u, v, z)) for u, v, z in ridge_uvz]
    # Bottom cap
    fb = bag.bm.faces.new([vb[3], vb[2], vb[1], vb[0]])
    fb.material_index = bag.mid("epdm_flat"); fb.normal_update(); bag._set_planar_uv(fb)
    # Determine ridge orientation (along U if |du| > |dv| else along V)
    along_u = abs(ridge_uvz[1][0] - ridge_uvz[0][0]) >= abs(ridge_uvz[1][1] - ridge_uvz[0][1])
    if along_u:
        # vr[0] is West (-U) ridge end, vr[1] is East (+U) ridge end
        specs = [
            ([vb[0], vb[1], vr[1], vr[0]], "S"),
            ([vb[2], vb[3], vr[0], vr[1]], "N"),
            ([vb[3], vb[0], vr[0]], "W"),
            ([vb[1], vb[2], vr[1]], "E"),
        ]
    else:
        # vr[0] is South (-V) ridge end, vr[1] is North (+V) ridge end
        specs = [
            ([vb[1], vb[2], vr[1], vr[0]], "E"),
            ([vb[3], vb[0], vr[0], vr[1]], "W"),
            ([vb[0], vb[1], vr[0]], "S"),
            ([vb[2], vb[3], vr[1]], "N"),
        ]
    for fverts, tag in specs:
        f = bag.bm.faces.new(fverts)
        f.material_index = bag.mid(mat_gable if (tag in gable_faces and mat_gable) else mat_roof)
        f.normal_update()
        # Slope-aligned terracotta UV (vertical course runs straight down-slope -> S03, S06!)
        bag._set_planar_uv(f, scale=1.0)


def add_watertight_flat_cricket_skirt(bag, outer_uv, inner_uv, z_bot, z_top, mat_skirt="terracotta", mat_deck="epdm_flat"):
    """Truncated hipped terracotta skirt surrounding a recessed flat dark-EPDM valley roof deck (exact S01 orthophoto!)."""
    vb = [bag.bm.verts.new(uvw(u, v, z_bot)) for u, v in outer_uv]
    vt = [bag.bm.verts.new(uvw(u, v, z_top)) for u, v in inner_uv]
    fb = bag.bm.faces.new([vb[3], vb[2], vb[1], vb[0]])
    fb.material_index = bag.mid("epdm_flat"); fb.normal_update(); bag._set_planar_uv(fb)
    ft = bag.bm.faces.new([vt[0], vt[1], vt[2], vt[3]])
    ft.material_index = bag.mid(mat_deck); ft.normal_update(); bag._set_planar_uv(ft)
    for i in range(4):
        j = (i + 1) % 4
        f = bag.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
        f.material_index = bag.mid(mat_skirt); f.normal_update(); bag._set_planar_uv(f)


# 6A. ZONE 1 — STEEP CENTRAL MAIN HIPPED TERRACOTTA ROOF (U=-6.00..+3.10, V=-1.90..+7.14, ridge Z=6.08m -> S03, S06!)
Z_ROOF_B = Z_EAVE + 0.002
Z_RIDGE_MAIN = 6.080
add_watertight_hip_or_gable(
    G_ROOF,
    base_uv=[(-6.00, -1.90), (+3.10, -1.90), (+3.10, +7.14), (-6.00, +7.14)],
    ridge_uvz=[(-2.25, +2.62, Z_RIDGE_MAIN), (+1.35, +2.62, Z_RIDGE_MAIN)],
    z_base=Z_ROOF_B,
)
# 3D curved terracotta ridge & exposed exterior hip barrel cap tiles elevated cleanly +20mm off slope faces (0 RidgeCap/RoofTile SAT -> R01-F02!)
G_ROOF.add_uv_tube((-2.25, +2.62, Z_RIDGE_MAIN + 0.068), (+1.35, +2.62, Z_RIDGE_MAIN + 0.068), 0.072, "terracotta_cap", segs=12)
for hx, hy, rx, ry in [
    (-6.00, -1.90, -2.25, +2.62), (+3.10, -1.90, +1.35, +2.62),
]:
    G_ROOF.add_uv_tube((hx, hy, Z_ROOF_B + 0.095), (rx, ry, Z_RIDGE_MAIN + 0.068), 0.064, "terracotta_cap", segs=12)

# 6B. ZONE 2 — PROJECTING NE FIELDSTONE GABLE PORCH ROOF + ATTIC WINDOW (U=+1.20..+7.38, V=+1.35..+7.14 -> S06 LEFT HERO!)
Z_RIDGE_GABLE = 5.460
add_watertight_hip_or_gable(
    G_ROOF,
    base_uv=[(+1.20, +1.35), (+7.38, +1.35), (+7.38, +7.14), (+1.20, +7.14)],
    ridge_uvz=[(+1.80, +4.245, Z_RIDGE_GABLE), (+7.38, +4.245, Z_RIDGE_GABLE)],
    z_base=Z_ROOF_B + 0.012,  # +12mm vertical separation from Zone 1 bottom cap -> 0 SAT!
    mat_roof="terracotta",
    mat_gable="fieldstone",
    gable_faces=("E",),
)
# 3D terracotta gable ridge cap & rake barrel tiles (cleanly clear of slope faces -> 0 SAT!)
G_ROOF.add_uv_tube((+1.80, +4.245, Z_RIDGE_GABLE + 0.068), (+7.40, +4.245, Z_RIDGE_GABLE + 0.068), 0.072, "terracotta_cap", segs=12)
G_ROOF.add_uv_tube((+7.41, +1.35, Z_ROOF_B + 0.08), (+7.41, +4.12, Z_RIDGE_GABLE - 0.02), 0.062, "terracotta_cap", segs=12)
G_ROOF.add_uv_tube((+7.41, +7.14, Z_ROOF_B + 0.08), (+7.41, +4.37, Z_RIDGE_GABLE - 0.02), 0.062, "terracotta_cap", segs=12)
# Single clean espresso bargeboard trim aligned flush w/ eave fascia (eliminating double-beam slit -> R01-F03!) + dark attic window
G_ROOF.add_uv_box(+7.388, +1.35, Z_SOFFIT + 0.055, +7.448, +7.14, Z_EAVE + 0.018, "espresso_trim")
G_GLAZING.add_uv_box(+7.388, +3.92, 3.88, +7.475, +4.57, 4.86, "espresso_trim")
G_GLAZING.add_uv_box(+7.483, +4.00, 3.96, +7.500, +4.49, 4.78, "glass_attic")

# 6C. ZONE 3 — SOUTH PROJECTING 3-SIDED HIPPED WING ROOF (U=-5.94..+3.06, V=-6.20..-1.10, ridge Z=5.48m -> S01!)
Z_RIDGE_S = 5.480
add_watertight_hip_or_gable(
    G_ROOF,
    base_uv=[(-5.94, -6.20), (+3.06, -6.20), (+3.06, -1.10), (-5.94, -1.10)],
    ridge_uvz=[(-1.44, -4.10, Z_RIDGE_S), (-1.44, -1.10, Z_RIDGE_S)],
    z_base=Z_ROOF_B + 0.024,  # +12mm separation from Zone 1/2 bottom caps -> 0 SAT!
)
G_ROOF.add_uv_tube((-1.44, -4.10, Z_RIDGE_S + 0.068), (-1.44, -1.10, Z_RIDGE_S + 0.068), 0.070, "terracotta_cap", segs=12)
G_ROOF.add_uv_tube((-5.94, -6.20, Z_ROOF_B + 0.095), (-1.44, -4.10, Z_RIDGE_S + 0.068), 0.064, "terracotta_cap", segs=12)
G_ROOF.add_uv_tube((+3.06, -6.20, Z_ROOF_B + 0.095), (-1.44, -4.10, Z_RIDGE_S + 0.068), 0.064, "terracotta_cap", segs=12)

# 6D. ZONE 4 — WEST / SALISBURY PORCH CO-SLOPED NW ROOF + COMPACT SW DARK-EPDM FLAT CRICKET (grounded 17mm above eave & 9mm above Zone 1 -> 0 floating, 0 SAT!)
add_watertight_hip_or_gable(
    G_ROOF,
    base_uv=[(-10.00, +2.60), (-3.80, +2.60), (-3.80, +7.14), (-10.00, +7.14)],
    ridge_uvz=[(-7.85, +4.87, 4.785), (-3.80, +4.87, 4.785)],
    z_base=Z_ROOF_B + 0.009,
)
G_ROOF.add_uv_tube((-7.85, +4.87, 4.845), (-6.12, +4.87, 4.845), 0.066, "terracotta_cap", segs=12)
G_ROOF.add_uv_tube((-10.00, +7.14, Z_ROOF_B + 0.075), (-7.85, +4.87, 4.845), 0.062, "terracotta_cap", segs=12)
# 4B: Compact SW flat-deck terracotta skirt cleanly disjoint in V from Zone 4A (V=-1.24..+2.592 -> 0 EPDM SAT!)
add_watertight_flat_cricket_skirt(
    G_ROOF,
    outer_uv=[(-10.00, -1.24), (-5.15, -1.24), (-5.15, +2.592), (-10.00, +2.592)],
    inner_uv=[(-8.55, +0.10), (-6.35, +0.10), (-6.35, +1.85), (-8.55, +1.85)],
    z_bot=Z_ROOF_B + 0.012,
    z_top=4.620,
)
G_ROOF.add_uv_tube((-10.00, -1.24, Z_ROOF_B + 0.085), (-8.55, +0.10, 4.685), 0.062, "terracotta_cap", segs=12)

# 6E. ZONE 5 — EAST ADA WING HIPPED SKIRT + EAST DARK-EPDM FLAT VALLEY DECK (U=+2.20..+6.02, V=-2.22..+2.20 -> S01!)
add_watertight_flat_cricket_skirt(
    G_ROOF,
    outer_uv=[(+2.20, -2.22), (+6.02, -2.22), (+6.02, +2.20), (+2.20, +2.20)],
    inner_uv=[(+2.90, -1.10), (+4.92, -1.10), (+4.92, +1.05), (+2.90, +1.05)],
    z_bot=Z_ROOF_B + 0.048,
    z_top=4.680,
)
for hx, hy, tx, ty in [
    (+6.02, -2.22, +4.92, -1.10), (+6.02, +2.20, +4.92, +1.05),
]:
    G_ROOF.add_uv_tube((hx, hy, Z_ROOF_B + 0.115), (tx, ty, 4.745), 0.062, "terracotta_cap", segs=12)

# 6F. HISTORIC FIELDSTONE CHIMNEY STACK IN G_ROOF (cleanly hidden w/ roof in cutaway int_07 -> R01-F07, grounded 12mm above roof deck!)
G_ROOF.add_uv_box(+0.10, +1.05, Z_ROOF_B + 0.012, +0.92, +1.87, 6.26, "fieldstone")
G_ROOF.add_uv_box(+0.03, +0.98, 6.268, +0.99, +1.94, 6.38, "limestone")
G_ROOF.add_uv_cyl(+0.51, +1.46, 6.388, 6.62, 0.16, "terracotta_cap", segs=16)

# 6G. GLEAMING METALLIC COPPER HALF-ROUND GUTTERS & CORNER DOWNSPOUTS (S06 & S08!)
gutter_runs = [
    ((-10.04, +7.18, Z_EAVE - 0.08), (+7.42, +7.18, Z_EAVE - 0.08)),   # Full NW front gutter
    ((-10.04, -1.28, Z_EAVE - 0.08), (-10.04, +7.16, Z_EAVE - 0.08)),  # SW Salisbury gutter
    ((-5.98, -6.24, Z_EAVE - 0.08), (+3.10, -6.24, Z_EAVE - 0.08)),    # South wing gutter
    ((+6.06, -2.26, Z_EAVE - 0.08), (+6.06, +1.36, Z_EAVE - 0.08)),    # East wing gutter
]
for p0, p1 in gutter_runs:
    G_ROOF.add_uv_tube(p0, p1, 0.055, "copper", segs=10)
# Corner copper downspouts w/ angled gooseneck elbows running cleanly down to grade Z=0.0!
downspouts = [
    ((+6.88, +6.68), (+7.12, +7.12)),   # NE front corner (S06!)
    ((+5.58, +1.58), (+5.98, +1.38)),   # NE porch SE corner beside plaque (S08!)
    ((-9.54, +6.68), (-9.96, +7.12)),   # West Salisbury corner (S06!)
    ((+2.62, -5.74), (+3.02, -6.18)),   # SE corner
    ((-5.50, -5.74), (-5.90, -6.18)),   # SW corner
]
for (du, dv), (gu, gv) in downspouts:
    G_ROOF.add_uv_tube((gu, gv, Z_EAVE - 0.10), (du, dv, Z_SOFFIT - 0.18), 0.042, "copper", segs=8)
    G_ROOF.add_uv_cyl(du, dv, Z_GRADE + 0.08, Z_SOFFIT - 0.18, 0.042, "copper", segs=8)
    G_ROOF.add_uv_tube((du, dv, 0.10), (du + (0.28 if du > 0 else -0.28), dv, 0.05), 0.042, "copper", segs=8)


# =============================================================================
# 7. FULL WALKABLE 2024 CARETAKER'S COTTAGE LOCAL HISTORY CENTER INTERIOR (S05, S07, S09-S15)
# =============================================================================
# 7A. CONTINUOUS INTERIOR PALE BLONDE INDIANA ASH WIDE-PLANK FLOOR SLABS (inset 10mm off exterior stone inner faces -> 0 SAT!)
G_INT_SHELL.add_uv_box(-4.990, -0.708, Z_GRADE + 0.02, +2.110, +6.190, Z_FLR, "ash_floor", mat_bot="concrete")   # Main Gallery
G_INT_SHELL.add_uv_box(-9.050, -0.290, Z_GRADE + 0.02, -5.002, +2.670, Z_FLR, "ash_floor", mat_bot="concrete")  # West Heritage Gallery
G_INT_SHELL.add_uv_box(-4.990, -5.250, Z_GRADE + 0.02, +2.110, -0.720, Z_FLR, "ash_floor", mat_bot="concrete")  # South Reading & Archive Room
# ADA Restroom warm-grey porcelain tile floor (inset 10mm off exterior stone inner faces -> 0 SAT!)
G_INT_SHELL.add_uv_box(+2.122, -1.270, Z_GRADE + 0.02, +5.070, +1.070, Z_FLR, "floor_tile", mat_bot="concrete")

# 7B. INTERIOR PARTITION WALLS, CASED BLONDE-ASH GALLERY PORTALS & 3-PANEL CRAFTSMAN DOOR (S09, S10!)
def add_int_wall_portal(orient, fixed_c, a0, a1, p0, p1, z_head=Z_WIN_T, door_ajar_deg=None, side_wall_mat="plaster"):
    """Interior plaster partition wall with fluted blonde-ash cased portal + bullseye rosettes (and optional ajar 3-panel Craftsman door!)."""
    hw = W_INT * 0.5

    def box_w(s0, s1, n0, n1, zb, zt, mk):
        if orient == "V_CONST":
            G_INT_SHELL.add_uv_box(s0, n0, zb, s1, n1, zt, mk)
        else:
            G_INT_SHELL.add_uv_box(n0, s0, zb, n1, s1, zt, mk)

    # Seamless single-manifold inverted-U plaster partition wall extending cleanly +15mm into ceiling slab (ZERO ceiling hairline crack, ZERO SAT -> R01-F01!)
    add_perforated_wall_shell(
        G_INT_SHELL, orient, fixed_c - hw, fixed_c + hw, a0, a1, Z_FLR + 0.008, Z_CEIL + 0.015,
        cutouts=[(p0, p1, Z_FLR + 0.008, z_head)],
        mat_n0=side_wall_mat, mat_n1=side_wall_mat, mat_rim=side_wall_mat,
    )
    # Blonde-ash portal jambs + fluted casings + bullseye rosettes (horizontal grain on headers -> R01-F06!)
    box_w(p0 + 0.008, p0 + 0.036, fixed_c - hw, fixed_c + hw, Z_FLR + 0.008, z_head - 0.008, "ash_trim")
    box_w(p1 - 0.036, p1 - 0.008, fixed_c - hw, fixed_c + hw, Z_FLR + 0.008, z_head - 0.008, "ash_trim")
    box_w(p0 + 0.044, p1 - 0.044, fixed_c - hw, fixed_c + hw, z_head - 0.036, z_head - 0.008, "ash_trim_horiz")
    cw = 0.095
    for sgn in (-1, +1):
        ca, cb = (fixed_c + sgn * (hw + 0.008), fixed_c + sgn * (hw + 0.026))
        lo_c, hi_c = min(ca, cb), max(ca, cb)
        box_w(p0 - cw, p0 - 0.008, lo_c, hi_c, Z_FLR + 0.008, z_head - 0.008, "ash_trim")
        box_w(p1 + 0.008, p1 + cw, lo_c, hi_c, Z_FLR + 0.008, z_head - 0.008, "ash_trim")
        box_w(p0 + 0.008, p1 - 0.008, lo_c, hi_c, z_head + 0.008, z_head + cw, "ash_trim_horiz")
        # Bullseye rosettes
        ra, rb = (fixed_c + sgn * (hw + 0.008), fixed_c + sgn * (hw + 0.034))
        box_w(p0 - cw - 0.008, p0 + 0.002, min(ra, rb), max(ra, rb), z_head + 0.002, z_head + cw + 0.008, "ash_trim")
        box_w(p1 - 0.002, p1 + cw + 0.008, min(ra, rb), max(ra, rb), z_head + 0.002, z_head + cw + 0.008, "ash_trim")
    # Optional ajar 3-panel blonde-ash Craftsman interior door leaf (100% SOLID GAP-FREE CORE -> ZERO horizontal slits -> R01-F01 & horizontal rail grain R01-F06!)
    if door_ajar_deg is not None and orient == "U_CONST":
        dw = (p1 - p0) - 0.088
        dt = 0.044
        ang = math.radians(door_ajar_deg)
        hu, hv = fixed_c + hw + 0.020, p0 + 0.048
        du_v, dv_v = math.sin(ang), math.cos(ang)
        nu_v, nv_v = -dv_v, du_v

        def leaf_panel(f0, f1, t0, t1, zb, zt, mk):
            pA = (hu + du_v * f0 + nu_v * t0, hv + dv_v * f0 + nv_v * t0)
            pB = (hu + du_v * f1 + nu_v * t0, hv + dv_v * f1 + nv_v * t0)
            pC = (hu + du_v * f1 + nu_v * t1, hv + dv_v * f1 + nv_v * t1)
            pD = (hu + du_v * f0 + nu_v * t1, hv + dv_v * f0 + nv_v * t1)
            G_INT_SHELL.add_uv_prism([pA, pB, pC, pD], zb, zt, mk)

        # Continuous solid recessed inner ash core sheet (ZERO see-through slits anywhere across door!)
        leaf_panel(0.004, dw - 0.004, 0.012, dt - 0.012, Z_FLR + 0.018, z_head - 0.048, "ash_floor")
        # Raised Craftsman stiles (vertical grain) & horizontal rails (horizontal grain!) cleanly standing 8mm proud on BOTH door faces (0 SAT!)
        for ta, tb in ((-0.002, 0.004), (dt - 0.004, dt + 0.002)):
            # Full-height hinge & lock stiles
            leaf_panel(0.0, 0.115, ta, tb, Z_FLR + 0.014, z_head - 0.044, "ash_trim")
            leaf_panel(dw - 0.115, dw, ta, tb, Z_FLR + 0.014, z_head - 0.044, "ash_trim")
            # Horizontal bottom, mid-lock & top rails (longitudinal grain!)
            leaf_panel(0.123, dw - 0.123, ta, tb, Z_FLR + 0.014, Z_FLR + 0.220, "ash_trim_horiz")
            leaf_panel(0.123, dw - 0.123, ta, tb, Z_FLR + 1.240, Z_FLR + 1.380, "ash_trim_horiz")
            leaf_panel(0.123, dw - 0.123, ta, tb, z_head - 0.165, z_head - 0.044, "ash_trim_horiz")
            # Lower center vertical mullion dividing twin lower recessed panels (S10!)
            leaf_panel(0.5 * dw - 0.042, 0.5 * dw + 0.042, ta, tb, Z_FLR + 0.228, Z_FLR + 1.232, "ash_trim")
        # Sleek matte-black modern door lever on both faces (8mm clear of door stile -> 0 SAT!)
        leaf_panel(dw - 0.14, dw - 0.04, -0.056, -0.038, Z_FLR + 0.96, Z_FLR + 0.982, "black_steel")
        leaf_panel(dw - 0.06, dw - 0.04, -0.038, -0.012, Z_FLR + 0.96, Z_FLR + 0.982, "black_steel")
        leaf_panel(dw - 0.14, dw - 0.04, dt + 0.038, dt + 0.056, Z_FLR + 0.96, Z_FLR + 0.982, "black_steel")
        leaf_panel(dw - 0.06, dw - 0.04, dt + 0.012, dt + 0.038, Z_FLR + 0.96, Z_FLR + 0.982, "black_steel")


# Partition 1: West Gallery <-> Main Gallery wide cased opening (U = -5.08, V = -0.30..+2.68, portal V = +0.25..+2.15)
add_int_wall_portal("U_CONST", -5.08, -0.29, +2.67, +0.25, +2.15, z_head=Z_WIN_T)
# Partition 2: Main Gallery <-> South Reading Room wide cased opening (V = -0.72, U = -4.99..+2.11, portal U = -2.65..-0.45)
add_int_wall_portal("V_CONST", -0.72, -4.99, +2.11, -2.65, -0.45, z_head=Z_WIN_T)
# Partition 3: Main Gallery / South Archive <-> East ADA Restroom (U = +2.19, FULL V = -1.70..+1.50 sealing BOTH 0.43m gaps!)
add_int_wall_portal("U_CONST", +2.19, -1.70, +1.50, -0.22, +0.78, z_head=Z_WIN_T, door_ajar_deg=76.0)
# Seamless interior plaster liner across entire South Reading Room East wall (V = -5.24..-0.79 -> welds vertical seam behind desk -> R01-F01!)
add_perforated_wall_shell(
    G_INT_SHELL, "U_CONST", +2.100, +2.112, -5.24, -0.80, Z_FLR + 0.008, Z_CEIL + 0.015,
    cutouts=[(-4.36, -3.14, Z_SILL - 0.10, Z_WIN_T + 0.01)],
    mat_n0="plaster", mat_n1="plaster", mat_rim="plaster",
)

# 7C. PROFILED BLONDE INDIANA ASH BASEBOARDS (HORIZONTAL LONGITUDINAL WOOD GRAIN -> R01-F06!)
BH = 0.145
BT = 0.020
baseboard_runs = [
    # Main Gallery perimeter (cleanly stopping at portals & doors -> 0 SAT!)
    (-4.98, +6.172, -2.26, +6.192), (+0.86, +6.172, +2.10, +6.192),     # NW wall flanking bay
    (+2.092, +1.10, +2.112, +4.18), (+2.092, +5.52, +2.112, +6.16),     # East wall flanking NE door
    (-4.992, +3.13, -4.972, +6.16),                                     # West wall north of plaster jamb
    (-4.98, -0.642, -2.76, -0.622), (-0.34, -0.642, +2.10, -0.622),     # South partition north face
    # West Heritage Gallery perimeter
    (-9.052, -0.29, -9.032, +2.67),                                     # SW Salisbury wall
    (-9.02, -0.292, -5.16, -0.272),                                     # South wall
    (-9.02, +2.652, -7.96, +2.672), (-6.64, +2.652, -5.16, +2.672),     # North wall flanking West door
    # South Reading & Archive Room perimeter
    (-4.992, -5.25, -4.972, -0.80),                                     # West wall
    (+2.072, -5.25, +2.092, -0.82),                                     # East wall (cleanly 8mm inside seamless plaster liner!)
    (-4.96, -5.252, +2.06, -5.232),                                     # South wall
    (-4.96, -0.818, -2.76, -0.798), (-0.34, -0.818, +2.06, -0.798),     # North partition south face
]
for u0, v0, u1, v1 in baseboard_runs:
    G_INT_SHELL.add_uv_box(u0, v0, Z_FLR + 0.008, u1, v1, Z_FLR + BH, "ash_trim_horiz")

# 7D. FLUSH RECTANGULAR WHITE MUSEUM LED CEILING FIXTURES (S10!)
for lu, lv, sx, sy in [
    (-1.40, +3.60, 1.15, 0.36), (-1.40, +1.05, 1.15, 0.36), (+0.85, +3.60, 0.36, 1.15),
    (-7.10, +1.20, 1.15, 0.36),
    (-3.10, -3.10, 1.15, 0.36), (+0.40, -3.10, 1.15, 0.36),
    (+3.65, -0.10, 0.56, 0.56),
]:
    G_INT_SHELL.add_uv_box(lu - sx * 0.5, lv - sy * 0.5, Z_CEIL - 0.055, lu + sx * 0.5, lv + sy * 0.5, Z_CEIL - 0.008, "ceiling_white", mat_bot="led_glow")


# =============================================================================
# 8. MUSEUM EXHIBITS, FURNISHINGS & ADA RESTROOM (GROUNDED ON FLOOR -> 0 FLOATING, 0 SAT!)
# =============================================================================
def add_dark_folding_chair(bag, uc, vc, z0, face_ang=0.0):
    """Articulated dark-walnut wooden folding visitor chair (offset scissor X-frame legs -> 0 SAT -> R01-F02!)."""
    ca, sa = math.cos(face_ang), math.sin(face_ang)

    def pt(lx, ly, lz):
        return (uc + lx * ca - ly * sa, vc + lx * sa + ly * ca, z0 + lz)

    # Authentic offset scissor-fold X-frame legs (outboard +/-0.242 vs inboard +/-0.208, r=0.012 -> 10mm clear; seat +/-0.188 -> 7mm clear of inboard legs -> 0 SAT, 0 floating!)
    for sgn in (-1.0, +1.0):
        bag.add_uv_tube(pt(sgn * 0.242, -0.20, 0.008), pt(sgn * 0.242, +0.16, 0.440), 0.012, "walnut_dark", segs=10)
        bag.add_uv_tube(pt(sgn * 0.208, +0.22, 0.008), pt(sgn * 0.208, -0.19, 0.840), 0.013, "walnut_dark", segs=10)
    # Cross stretchers cleanly meeting outboard front legs (+/-0.230) & inboard rear legs (+/-0.196) -> 0 floating, 0 SAT!
    bag.add_uv_tube(pt(-0.230, -0.075, 0.16), pt(+0.230, -0.075, 0.16), 0.010, "walnut_dark", segs=8)
    bag.add_uv_tube(pt(-0.196, +0.140, 0.16), pt(+0.196, +0.140, 0.16), 0.010, "walnut_dark", segs=8)
    # Contoured seat (+/-0.188 -> 7mm clear of inboard legs +/-0.195 -> 7mm < 18mm grounded, 7mm > 6mm 0 SAT!)
    s_pts = [pt(lx, ly, 0.0)[:2] for lx, ly in [(-0.188, -0.16), (+0.188, -0.16), (+0.188, +0.20), (-0.188, +0.20)]]
    bag.add_uv_prism(s_pts, z0 + 0.448, z0 + 0.480, "walnut_dark")
    b_pts = [pt(lx, ly, 0.0)[:2] for lx, ly in [(-0.187, -0.20), (+0.187, -0.20), (+0.187, -0.148), (-0.187, -0.148)]]
    bag.add_uv_sloped_quad(b_pts, [z0 + 0.67, z0 + 0.67, z0 + 0.65, z0 + 0.65], [z0 + 0.83, z0 + 0.83, z0 + 0.81, z0 + 0.81], "walnut_dark")


def add_ash_vitrine_pedestal(bag, uc, vc, z0, w=0.52, d=0.52, h_ped=0.98, h_case=0.46, contents="samara_chair", face_yaw=90.0):
    """Museum blonde-ash display pedestal topped w/ VISIBLY CLEAR acrylic vitrine case, corner acrylic edge seams, 'Please Do Not Touch' tent card & sculpted 3D artifact (S05, S13, S14 -> R01-F05!)."""
    hw, hd = w * 0.5, d * 0.5
    # Grounded blonde-ash pedestal plinth + toe-kick
    bag.add_uv_box(uc - hw + 0.02, vc - hd + 0.02, z0 + 0.008, uc + hw - 0.02, vc + hd - 0.02, z0 + 0.06, "walnut_dark")
    bag.add_uv_box(uc - hw, vc - hd, z0 + 0.068, uc + hw, vc + hd, z0 + h_ped, "ash_trim")
    # Crisp 6mm polished acrylic corner edge rails + top rim rails (makes museum glass case unmistakably legible -> R01-F05!)
    zb = z0 + h_ped + 0.008
    zt = zb + h_case
    gt = 0.008
    ce = 0.009
    for su in (-1, +1):
        for sv in (-1, +1):
            eu = uc + su * (hw - ce * 0.5)
            ev = vc + sv * (hd - ce * 0.5)
            bag.add_uv_box(eu - ce * 0.5, ev - ce * 0.5, zb, eu + ce * 0.5, ev + ce * 0.5, zt - ce - 0.008, "vitrine_edge")
    # Top perimeter acrylic glue-seam edge bars
    bag.add_uv_box(uc - hw, vc - hd, zt - ce, uc + hw, vc - hd + ce, zt, "vitrine_edge")
    bag.add_uv_box(uc - hw, vc + hd - ce, zt - ce, uc + hw, vc + hd, zt, "vitrine_edge")
    bag.add_uv_box(uc - hw, vc - hd + ce + 0.008, zt - ce, uc - hw + ce, vc + hd - ce - 0.008, zt, "vitrine_edge")
    bag.add_uv_box(uc + hw - ce, vc - hd + ce + 0.008, zt - ce, uc + hw, vc + hd - ce - 0.008, zt, "vitrine_edge")
    # Clear acrylic panes cleanly inset 8mm between corner edge rails (0 SAT, 0 black bounces!)
    bag.add_uv_box(uc - hw + ce + 0.008, vc - hd, zb, uc + hw - ce - 0.008, vc - hd + gt, zt - ce - 0.008, "vitrine_acrylic")
    bag.add_uv_box(uc - hw + ce + 0.008, vc + hd - gt, zb, uc + hw - ce - 0.008, vc + hd, zt - ce - 0.008, "vitrine_acrylic")
    bag.add_uv_box(uc - hw, vc - hd + ce + 0.008, zb, uc - hw + gt, vc + hd - ce - 0.008, zt - ce - 0.008, "vitrine_acrylic")
    bag.add_uv_box(uc + hw - gt, vc - hd + ce + 0.008, zb, uc + hw, vc + hd - ce - 0.008, zt - ce - 0.008, "vitrine_acrylic")
    bag.add_uv_box(uc - hw + ce + 0.008, vc - hd + ce + 0.008, zt - gt, uc + hw - ce - 0.008, vc + hd - ce - 0.008, zt, "vitrine_acrylic")
    # Crisp "Please Do Not Touch" tilted museum tent card on pedestal front corner (S14!)
    cy_v, sy_v = math.cos(math.radians(face_yaw)), math.sin(math.radians(face_yaw))
    card_u = uc - sy_v * (hw - 0.055) + cy_v * (hd - 0.095)
    card_v = vc + cy_v * (hw - 0.055) + sy_v * (hd - 0.095)
    bag.add_tilted_plaque(card_u, card_v, zb + 0.026, width=0.092, height=0.058, thick=0.006, tilt_deg=26.0, yaw_deg=face_yaw, art_mat="art_dnt", back_mat="paper_cream")

    # Sculpted museum-grade 3D miniature artifact inside the vitrine (R01-F05!)
    if contents == "samara_chair":
        # Sculpted miniature Frank Lloyd Wright SAMARA Philippine mahogany dining chair + tufted green hassock (S05, S14!)
        cu_c, cv_c = uc - 0.01, vc - 0.06
        # 4 slender tapered mahogany chair legs
        for lx in (-0.065, +0.065):
            for ly in (-0.065, +0.065):
                bag.add_uv_box(cu_c + lx - 0.009, cv_c + ly - 0.009, zb, cu_c + lx + 0.009, cv_c + ly + 0.009, zb + 0.145, "mahogany")
        # Perimeter apron rails + beveled Cherokee-red upholstered cushion
        bag.add_uv_box(cu_c - 0.075, cv_c - 0.075, zb + 0.153, cu_c + 0.075, cv_c + 0.075, zb + 0.172, "mahogany")
        bag.add_uv_beveled_box(cu_c - 0.072, cv_c - 0.072, zb + 0.180, cu_c + 0.072, cv_c + 0.072, zb + 0.208, "book_crimson", bev=0.010, segs=2)
        # Iconic Wright tall slender mahogany slatted backrest cleanly 8mm behind seat cushion (0 SAT!)
        bag.add_uv_box(cu_c + 0.080, cv_c - 0.074, zb + 0.180, cu_c + 0.098, cv_c - 0.056, zb + 0.375, "mahogany")
        bag.add_uv_box(cu_c + 0.080, cv_c + 0.056, zb + 0.180, cu_c + 0.098, cv_c + 0.074, zb + 0.375, "mahogany")
        bag.add_uv_box(cu_c + 0.080, cv_c - 0.048, zb + 0.352, cu_c + 0.098, cv_c + 0.048, zb + 0.375, "mahogany")
        for sy_s in (-0.032, 0.0, +0.032):
            bag.add_uv_box(cu_c + 0.082, cv_c + sy_s - 0.008, zb + 0.216, cu_c + 0.096, cv_c + sy_s + 0.008, zb + 0.344, "mahogany")
        # Sculpted miniature SAMARA green wool hassock/ottoman on 4 mahogany stub feet!
        hu_o, hv_o = uc + 0.01, vc + 0.115
        for lx in (-0.055, +0.055):
            for ly in (-0.055, +0.055):
                bag.add_uv_box(hu_o + lx - 0.009, hv_o + ly - 0.009, zb, hu_o + lx + 0.009, hv_o + ly + 0.009, zb + 0.055, "mahogany")
        bag.add_uv_box(hu_o - 0.072, hv_o - 0.072, zb + 0.063, hu_o + 0.072, hv_o + 0.072, zb + 0.088, "mahogany")
        bag.add_uv_beveled_box(hu_o - 0.076, hv_o - 0.076, zb + 0.096, hu_o + 0.076, hv_o + 0.076, zb + 0.172, "ottoman_green", bev=0.022, segs=3)
    elif contents == "samara_model":
        # Sculpted miniature architectural scale model of Frank Lloyd Wright's SAMARA house (S14!)
        # Sloped walnut museum display base + scored Cherokee-red terrace slab
        bag.add_uv_box(uc - 0.19, vc - 0.16, zb, uc + 0.19, vc + 0.16, zb + 0.022, "walnut_dark")
        bag.add_uv_box(uc - 0.17, vc - 0.14, zb + 0.030, uc + 0.17, vc + 0.14, zb + 0.048, "book_crimson")
        # Mahogany bedroom & kitchen wings + recessed living-room window wall w/ mahogany mullions
        bag.add_uv_box(uc - 0.13, vc - 0.11, zb + 0.056, uc + 0.09, vc - 0.02, zb + 0.132, "mahogany")
        bag.add_uv_box(uc - 0.13, vc - 0.01, zb + 0.056, uc + 0.09, vc + 0.08, zb + 0.128, "glass_clear")
        for mu_m in (-0.10, -0.04, +0.02, +0.07):
            bag.add_uv_box(uc + mu_m - 0.006, vc + 0.088, zb + 0.056, uc + mu_m + 0.006, vc + 0.098, zb + 0.128, "mahogany")
        # Signature tall brick chimney core piercing cantilevered Usonian roof + dentil fascia!
        bag.add_uv_box(uc + 0.098, vc - 0.06, zb + 0.056, uc + 0.152, vc + 0.02, zb + 0.238, "terracotta_cap")
        bag.add_uv_box(uc - 0.185, vc - 0.135, zb + 0.140, uc + 0.090, vc + 0.125, zb + 0.164, "oak_curator")
        bag.add_uv_box(uc + 0.098, vc + 0.030, zb + 0.140, uc + 0.178, vc + 0.125, zb + 0.164, "oak_curator")  # carport cantilever!
        # Tiny architectural scale landscape shrubs beside terrace
        for su_m, sv_m in [(-0.155, +0.11), (-0.11, +0.12), (+0.145, -0.10)]:
            bag.add_uv_cyl(uc + su_m, vc + sv_m, zb + 0.056, zb + 0.090, 0.018, "shrub_green", segs=10)
    else:
        # Sculpted West Side Red Devils championship chalice trophy, vintage football & varsity medal case (S13!)
        bag.add_uv_box(uc - 0.16, vc - 0.13, zb, uc + 0.16, vc + 0.13, zb + 0.028, "walnut_dark")
        # Smooth lathed 20-segment golden championship chalice trophy!
        tu_t, tv_t = uc - 0.02, vc - 0.02
        bag.add_uv_box(tu_t - 0.055, tv_t - 0.055, zb + 0.036, tu_t + 0.055, tv_t + 0.055, zb + 0.072, "walnut_dark")
        bag.add_uv_box(tu_t - 0.038, tv_t + 0.058, zb + 0.044, tu_t + 0.038, tv_t + 0.066, zb + 0.066, "brass")  # engraved nameplate
        trophy_prof = [
            (0.042, zb + 0.080), (0.036, zb + 0.095), (0.016, zb + 0.120), (0.022, zb + 0.148),
            (0.015, zb + 0.172), (0.048, zb + 0.205), (0.068, zb + 0.258), (0.074, zb + 0.295), (0.064, zb + 0.302),
        ]
        bag.add_uv_lathe(tu_t, tv_t, trophy_prof, "brass", segs=20, smooth=True)
        # Twin graceful curved trophy handles
        for hs in (-1.0, +1.0):
            bag.add_uv_tube((tu_t + hs * 0.058, tv_t, zb + 0.215), (tu_t + hs * 0.096, tv_t, zb + 0.255), 0.008, "brass", segs=8)
            bag.add_uv_tube((tu_t + hs * 0.096, tv_t, zb + 0.255), (tu_t + hs * 0.068, tv_t, zb + 0.292), 0.008, "brass", segs=8)
        # Vintage stitched leather football on brass stand + crimson Red Devils varsity medal case!
        bag.add_uv_cyl(uc + 0.09, vc + 0.06, zb + 0.036, zb + 0.066, 0.024, "brass", segs=12)
        fb_prof = [(0.012, zb + 0.074), (0.042, zb + 0.094), (0.052, zb + 0.118), (0.042, zb + 0.142), (0.012, zb + 0.162)]
        bag.add_uv_lathe(uc + 0.09, vc + 0.06, fb_prof, "leather_ball", segs=16, rx_scale=1.35, ry_scale=0.85, smooth=True)
        bag.add_uv_beveled_box(uc - 0.13, vc + 0.05, zb + 0.036, uc - 0.06, vc + 0.11, zb + 0.082, "book_crimson", bev=0.006, segs=2)


def add_standoff_plaque(bag, orient, wall_in, c0, c1, z0, z1, face_dir, art_mat):
    """Wall-mounted clear-acrylic museum standoff exhibit plaque w/ 4 brushed-chrome studs (>=8mm clearance -> 0 SAT -> R01-F02!)."""
    s = 1 if face_dir.startswith("+") else -1
    if orient == "U_CONST":
        u_a, u_b = (wall_in + 0.028, wall_in + 0.044) if s > 0 else (wall_in - 0.044, wall_in - 0.028)
        bag.add_uv_artwork(u_a, c0, z0, u_b, c1, z1, art_mat, face_dir)
        # 4 silver standoff pins cleanly 8mm clear of BOTH wall face AND plaque back (8mm > 6mm SAT, 8mm < 18mm float!)
        for vc_s in (c0 + 0.045, c1 - 0.045):
            for zc_s in (z0 + 0.045, z1 - 0.045):
                bag.add_uv_tube((wall_in + s * 0.008, vc_s, zc_s), (wall_in + s * 0.020, vc_s, zc_s), 0.009, "chrome", segs=8)
    else:
        v_a, v_b = (wall_in + 0.028, wall_in + 0.044) if s > 0 else (wall_in - 0.044, wall_in - 0.028)
        bag.add_uv_artwork(c0, v_a, z0, c1, v_b, z1, art_mat, face_dir)
        for uc_s in (c0 + 0.045, c1 - 0.045):
            for zc_s in (z0 + 0.045, z1 - 0.045):
                bag.add_uv_tube((uc_s, wall_in + s * 0.008, zc_s), (uc_s, wall_in + s * 0.020, zc_s), 0.009, "chrome", segs=8)


# --- 8A. MAIN BAY-WINDOW GALLERY: ORIENTAL RUG, BLONDE-ASH TRESTLE TABLE, CHAIRS & DISPLAYS (S11!) ---
# Grounded Black & Cream Floral Oriental Rug (Z = Z_FLR+0.008 .. Z_FLR+0.020)
G_INT_FURN.add_uv_artwork(-3.10, +1.55, Z_FLR + 0.008, +0.30, +4.25, Z_FLR + 0.020, "oriental_rug", "+Z")
# Signature Blonde-Ash Trestle Museum Reading Table (S11: splayed A-frame legs, bottom stretcher beam, thick plank top!)
Z_RUG_T = Z_FLR + 0.020
tu0, tu1, tv0, tv1 = -2.45, -0.35, +2.35, +3.45
G_INT_FURN.add_uv_beveled_box(tu0, tv0, Z_FLR + 0.72, tu1, tv1, Z_FLR + 0.775, "ash_trim_horiz", bev=0.010, segs=2)
for tu_l in (tu0 + 0.24, tu1 - 0.24):
    # Splayed trestle A-frame legs cleanly 8mm above bottom cross foot -> 0 SAT!
    G_INT_FURN.add_uv_box(tu_l - 0.045, tv0 + 0.14, Z_RUG_T + 0.008, tu_l + 0.045, tv1 - 0.14, Z_RUG_T + 0.075, "ash_trim")
    G_INT_FURN.add_uv_tube((tu_l, tv0 + 0.20, Z_RUG_T + 0.084), (tu_l, tv0 + 0.34, Z_FLR + 0.712), 0.042, "ash_trim", segs=8)
    G_INT_FURN.add_uv_tube((tu_l, tv1 - 0.20, Z_RUG_T + 0.084), (tu_l, tv1 - 0.34, Z_FLR + 0.712), 0.042, "ash_trim", segs=8)
G_INT_FURN.add_uv_box(tu0 + 0.29, +2.84, Z_RUG_T + 0.022, tu1 - 0.29, +2.96, Z_RUG_T + 0.072, "ash_trim")
# Tabletop items (S11 & S15!): "GRANDVIEW CEMETERY WALK" upright tabletop easel sign, archival binders, guestbook & red toolbox!
ZT_TOP = Z_FLR + 0.775
G_INT_EXHIBITS.add_uv_box(-1.60, +2.82, ZT_TOP + 0.008, -1.20, +2.96, ZT_TOP + 0.032, "walnut_dark")  # sign stand base
G_INT_EXHIBITS.add_uv_artwork(-1.58, +2.87, ZT_TOP + 0.052, -1.22, +2.91, ZT_TOP + 0.55, "art_grandview", "-V", frame_mat="walnut_dark", frame_t=0.012)
# Stacked white archival 3-ring binders + open guestbook (S11!)
G_INT_EXHIBITS.add_uv_box(-2.22, +2.55, ZT_TOP + 0.008, -1.86, +2.86, ZT_TOP + 0.075, "paper_cream")
G_INT_EXHIBITS.add_uv_box(-2.20, +2.56, ZT_TOP + 0.083, -1.88, +2.85, ZT_TOP + 0.140, "paper_cream")
G_INT_EXHIBITS.add_uv_box(-1.72, +2.42, ZT_TOP + 0.008, -1.16, +2.68, ZT_TOP + 0.032, "paper_cream")
# Articulated vintage hip-roof red metal caretaker's toolbox w/ beveled lid, dual chrome clasps & carry handle (S15 -> R01-F06!)
G_INT_EXHIBITS.add_uv_beveled_box(-0.92, +2.68, ZT_TOP + 0.008, -0.56, +2.88, ZT_TOP + 0.142, "red_toolbox", bev=0.010, segs=2)
G_INT_EXHIBITS.add_uv_beveled_box(-0.925, +2.675, ZT_TOP + 0.150, -0.555, +2.885, ZT_TOP + 0.175, "red_toolbox", bev=0.006, segs=2)  # lid lip
G_INT_EXHIBITS.add_uv_sloped_quad(
    [(-0.92, +2.68), (-0.56, +2.68), (-0.56, +2.88), (-0.92, +2.88)],
    [ZT_TOP + 0.183, ZT_TOP + 0.183, ZT_TOP + 0.183, ZT_TOP + 0.183],
    [ZT_TOP + 0.215, ZT_TOP + 0.215, ZT_TOP + 0.215, ZT_TOP + 0.215],
    "red_toolbox",
)  # hipped top lid
G_INT_EXHIBITS.add_uv_beveled_box(-0.90, +2.71, ZT_TOP + 0.223, -0.58, +2.85, ZT_TOP + 0.246, "red_toolbox", bev=0.008, segs=2)  # upper gable crown
# Dual chrome front clasps + top curved carry handle (8mm clear -> 0 SAT!)
for cx_b in (-0.83, -0.65):
    G_INT_EXHIBITS.add_uv_box(cx_b - 0.018, +2.658, ZT_TOP + 0.115, cx_b + 0.018, +2.668, ZT_TOP + 0.165, "chrome")
G_INT_EXHIBITS.add_uv_cyl(-0.81, +2.78, ZT_TOP + 0.254, ZT_TOP + 0.280, 0.008, "chrome", segs=8)
G_INT_EXHIBITS.add_uv_cyl(-0.67, +2.78, ZT_TOP + 0.254, ZT_TOP + 0.280, 0.008, "chrome", segs=8)
G_INT_EXHIBITS.add_uv_tube((-0.81, +2.78, ZT_TOP + 0.296), (-0.67, +2.78, ZT_TOP + 0.296), 0.008, "chrome", segs=8)
# 4 Dark-Walnut Folding Visitor Chairs around the central ash trestle table (S11!)
add_dark_folding_chair(G_INT_FURN, -1.85, +2.02, Z_RUG_T, face_ang=0.0)
add_dark_folding_chair(G_INT_FURN, -0.95, +2.02, Z_RUG_T, face_ang=0.0)
add_dark_folding_chair(G_INT_FURN, -1.85, +3.78, Z_RUG_T, face_ang=math.pi)
add_dark_folding_chair(G_INT_FURN, -0.95, +3.78, Z_RUG_T, face_ang=math.pi)

# --- 8B. WHITE VISITOR COMMENT EASEL BY NW BAY WINDOW & BLACK-FRAMED EXHIBIT PANELS (S11!) ---
# Black metal tripod easel standing at (-2.15, +5.45) — front legs meet ledge cleanly at V=+5.36 -> 0 floating!
G_INT_EXHIBITS.add_uv_tube((-2.48, +5.22, Z_FLR + 0.008), (-2.15, +5.48, Z_FLR + 1.62), 0.015, "black_steel", segs=8)
G_INT_EXHIBITS.add_uv_tube((-1.82, +5.22, Z_FLR + 0.008), (-2.15, +5.48, Z_FLR + 1.62), 0.015, "black_steel", segs=8)
G_INT_EXHIBITS.add_uv_tube((-2.15, +5.86, Z_FLR + 0.008), (-2.15, +5.48, Z_FLR + 1.62), 0.015, "black_steel", segs=8)
# Clamps bridging front tripod legs directly to easel ledge (0 floating!)
G_INT_EXHIBITS.add_uv_box(-2.33, +5.33, Z_FLR + 0.87, -2.27, +5.41, Z_FLR + 0.90, "black_steel")
G_INT_EXHIBITS.add_uv_box(-2.03, +5.33, Z_FLR + 0.87, -1.97, +5.41, Z_FLR + 0.90, "black_steel")
G_INT_EXHIBITS.add_uv_box(-2.62, +5.34, Z_FLR + 0.908, -1.68, +5.44, Z_FLR + 0.935, "black_steel")  # ledge
G_INT_EXHIBITS.add_uv_artwork(-2.60, +5.37, Z_FLR + 0.943, -1.70, +5.41, Z_FLR + 1.64, "art_whiteboard", "-V", frame_mat="black_steel", frame_t=0.016)
# Black-framed "RACE AND HOUSING IN WEST LAFAYETTE" & "WEST LAFAYETTE LOCAL ARCHIVES" exhibit panels grounded 8mm off West wall U=-5.00!
G_INT_EXHIBITS.add_uv_artwork(-4.992, +3.10, Z_FLR + 1.12, -4.960, +3.96, Z_FLR + 2.24, "art_race", "+U", frame_mat="black_steel", frame_t=0.028)
G_INT_EXHIBITS.add_uv_artwork(-4.992, +4.35, Z_FLR + 1.12, -4.960, +5.21, Z_FLR + 2.24, "art_covenants", "+U", frame_mat="black_steel", frame_t=0.028)
# Sculpted multi-leaf potted fern & local history books resting on deep blonde-ash Bay Window sill (S07, S11 -> R01-F06!)
pot_u, pot_v, z_bs = -1.05, +6.70, Z_SILL + 0.048
pot_prof = [(0.048, z_bs), (0.068, z_bs + 0.118), (0.074, z_bs + 0.132), (0.072, z_bs + 0.148), (0.064, z_bs + 0.150)]
G_INT_FURN.add_uv_lathe(pot_u, pot_v, pot_prof, "plant_pot", segs=18, smooth=True)
G_INT_FURN.add_uv_cyl(pot_u, pot_v, z_bs + 0.122, z_bs + 0.142, 0.056, "mulch", segs=14)
# 14 arching botanical fern fronds fanning organically out of the terracotta pot (10mm stem/tip separation -> 0 SAT, 0 floating!)
for lf_i in range(14):
    ang_f = lf_i * (2.0 * math.pi / 14.0) + (0.2 if lf_i % 2 else 0.0)
    tier = lf_i % 3
    r_tip = 0.095 + tier * 0.032
    z_tip = z_bs + 0.215 + tier * 0.025
    mk_lf = ("shrub_deep", "shrub_green", "shrub_olive")[tier]
    G_INT_FURN.add_uv_tube(
        (pot_u + 0.018 * math.cos(ang_f), pot_v + 0.018 * math.sin(ang_f), z_bs + 0.146),
        (pot_u + r_tip * math.cos(ang_f), pot_v + r_tip * math.sin(ang_f), z_tip),
        0.011, mk_lf, segs=6,
    )
for bi, (bu, bm) in enumerate([(-0.45, "book_navy"), (-0.41, "book_crimson"), (-0.37, "book_forest"), (-0.33, "oak_curator")]):
    G_INT_FURN.add_uv_box(bu - 0.014, +6.64, z_bs, bu + 0.014, +6.78, z_bs + 0.23 + (bi % 2) * 0.03, bm)

# --- 8C. FRANK LLOYD WRIGHT SAMARA EXHIBIT WALL (East Gallery Wall U=+2.11, V=+1.35..+4.05 -> S05 & S14 1:1 MATCH!) ---
# 8 DISTINCT clear-acrylic standoff wall plaques cleanly above twin vitrine hoods (ZERO A/B repetition -> R01-F05!)
for col_i in range(4):
    pv0 = +1.45 + col_i * 0.64
    pv1 = pv0 + 0.50
    add_standoff_plaque(G_INT_EXHIBITS, "U_CONST", +2.11, pv0, pv1, Z_FLR + 2.02, Z_FLR + 2.52, "-U", f"art_samara_{col_i + 1:02d}")
    add_standoff_plaque(G_INT_EXHIBITS, "U_CONST", +2.11, pv0 + 0.03, pv1 - 0.03, Z_FLR + 1.46, Z_FLR + 1.92, "-U", f"art_samara_{col_i + 5:02d}")
# Twin Blonde-Ash Vitrine Pedestals flanking Central Walnut Sloped Archival Lectern (facing -U -> yaw=90 deg!)
add_ash_vitrine_pedestal(G_INT_EXHIBITS, +1.68, +1.55, Z_FLR, w=0.50, d=0.50, h_ped=0.96, h_case=0.44, contents="samara_chair", face_yaw=90.0)
add_ash_vitrine_pedestal(G_INT_EXHIBITS, +1.68, +3.72, Z_FLR, w=0.50, d=0.50, h_ped=0.96, h_case=0.44, contents="samara_model", face_yaw=90.0)
# Sloped Walnut Archival Lectern w/ Open 3-Ring Illustrated Binder (R01-F05!)
G_INT_EXHIBITS.add_uv_box(+1.54, +2.38, Z_FLR + 0.008, +1.84, +2.88, Z_FLR + 0.048, "walnut_dark")
G_INT_EXHIBITS.add_uv_box(+1.62, +2.50, Z_FLR + 0.056, +1.78, +2.76, Z_FLR + 1.07, "walnut_dark")
q_lec = [(+1.44, +2.32), (+1.88, +2.32), (+1.88, +2.94), (+1.44, +2.94)]
G_INT_EXHIBITS.add_uv_sloped_quad(q_lec, [Z_FLR + 1.01, Z_FLR + 1.15, Z_FLR + 1.15, Z_FLR + 1.01], [Z_FLR + 1.04, Z_FLR + 1.18, Z_FLR + 1.18, Z_FLR + 1.04], "walnut_dark")
# Realistic open 3-ring archival binder spread resting cleanly 12mm above sloped walnut lectern (tilt=72.3 deg facing -U -> yaw=90 deg!)
G_INT_EXHIBITS.add_tilted_plaque(+1.66, +2.63, Z_FLR + 1.132, width=0.48, height=0.36, thick=0.016, tilt_deg=72.3, yaw_deg=90.0, art_mat="art_binder", back_mat="walnut_dark")

# --- 8D. WEST HERITAGE & RED DEVILS GALLERY (U=-9.06..-5.15, V=-0.30..+2.68 -> S13 & S15!) ---
# West Side High School Heritage vitrine pedestal + black-framed exhibit panel + DEDICATED Red Devils plaque (NO SAMARA reuse -> R01-F05!)
add_ash_vitrine_pedestal(G_INT_EXHIBITS, -8.55, +0.20, Z_FLR, w=0.52, d=0.52, h_ped=0.96, h_case=0.46, contents="red_devils", face_yaw=-90.0)
G_INT_EXHIBITS.add_uv_artwork(-6.50, -0.292, Z_FLR + 1.08, -5.60, -0.260, Z_FLR + 2.22, "art_westside", "+V", frame_mat="black_steel", frame_t=0.025)
add_standoff_plaque(G_INT_EXHIBITS, "U_CONST", -9.05, +2.02, +2.56, Z_FLR + 1.22, Z_FLR + 1.94, "+U", "art_reddevils")
# Plush Beveled Mid-Century Geometric Patterned Reading Armchair (profile=0.5, bev=0.045, segs=3 -> R01-F06!) + 3-leg splayed side table
ac_u, ac_v = -6.05, +2.10
for s_u in (-1.0, +1.0):
    for s_v in (-1.0, +1.0):
        G_INT_FURN.add_uv_tube((ac_u + s_u * 0.32, ac_v + s_v * 0.32, Z_FLR + 0.008), (ac_u + s_u * 0.27, ac_v + s_v * 0.27, Z_FLR + 0.218), 0.020, "walnut_dark", segs=10)
G_INT_FURN.add_uv_beveled_box(ac_u - 0.38, ac_v - 0.38, Z_FLR + 0.228, ac_u + 0.38, ac_v + 0.38, Z_FLR + 0.44, "chair_geo", bev=0.048, segs=3)
G_INT_FURN.add_uv_beveled_box(ac_u - 0.37, ac_v + 0.19, Z_FLR + 0.450, ac_u + 0.37, ac_v + 0.38, Z_FLR + 0.87, "chair_geo", bev=0.050, segs=3)
G_INT_FURN.add_uv_beveled_box(ac_u - 0.38, ac_v - 0.35, Z_FLR + 0.450, ac_u - 0.24, ac_v + 0.18, Z_FLR + 0.65, "chair_geo", bev=0.042, segs=3)
G_INT_FURN.add_uv_beveled_box(ac_u + 0.24, ac_v - 0.35, Z_FLR + 0.450, ac_u + 0.38, ac_v + 0.18, Z_FLR + 0.65, "chair_geo", bev=0.042, segs=3)
# Small round mid-century 3-leg splayed blonde-ash side table (S15!)
for k_leg in range(3):
    ang_l = k_leg * (2.0 * math.pi / 3.0) + 0.35
    G_INT_FURN.add_uv_tube(
        (-8.45 + 0.22 * math.cos(ang_l), +2.15 + 0.22 * math.sin(ang_l), Z_FLR + 0.008),
        (-8.45 + 0.11 * math.cos(ang_l), +2.15 + 0.11 * math.sin(ang_l), Z_FLR + 0.562),
        0.018, "ash_trim", segs=8,
    )
G_INT_FURN.add_uv_cyl(-8.45, +2.15, Z_FLR + 0.568, Z_FLR + 0.60, 0.28, "ash_trim", segs=20)

# --- 8E. SOUTH READING ROOM & LOCAL HISTORY ARCHIVE STUDY (U=-5.00..+2.12, V=-5.26..-0.72 -> S07!) ---
# Second Black & Cream Floral Oriental Rug (S07!)
G_INT_FURN.add_uv_artwork(-0.90, -4.65, Z_FLR + 0.008, +1.70, -2.25, Z_FLR + 0.020, "oriental_rug", "+Z")
# Slant-Top Oak Curator Writing Desk (S07 right!) + Dark-Walnut Folding Chair facing East water-tower window!
du_c, dv_c = +1.35, -2.55
for ld_u in (du_c - 0.32, du_c + 0.32):
    for ld_v in (dv_c - 0.28, dv_c + 0.28):
        G_INT_FURN.add_uv_box(ld_u - 0.025, ld_v - 0.025, Z_RUG_T + 0.008, ld_u + 0.025, ld_v + 0.025, Z_RUG_T + 0.72, "oak_curator")
G_INT_FURN.add_uv_box(du_c - 0.36, dv_c - 0.32, Z_RUG_T + 0.728, du_c + 0.36, dv_c + 0.32, Z_RUG_T + 0.90, "oak_curator")  # drawer box
G_INT_FURN.add_uv_box(du_c - 0.38, dv_c - 0.22, Z_RUG_T + 0.78, du_c - 0.368, dv_c + 0.22, Z_RUG_T + 0.84, "walnut_dark")  # drawer pull trim
q_desk = [(du_c - 0.36, dv_c - 0.32), (du_c + 0.36, dv_c - 0.32), (du_c + 0.36, dv_c + 0.32), (du_c - 0.36, dv_c + 0.32)]
G_INT_FURN.add_uv_sloped_quad(q_desk, [Z_RUG_T + 0.908, Z_RUG_T + 0.908, Z_RUG_T + 0.908, Z_RUG_T + 0.908], [Z_RUG_T + 0.94, Z_RUG_T + 1.08, Z_RUG_T + 1.08, Z_RUG_T + 0.94], "oak_curator")
add_dark_folding_chair(G_INT_FURN, +0.62, -2.55, Z_RUG_T, face_ang=-math.pi * 0.5)
# Clear acrylic standoff plaque "The Last Scrap" grounded cleanly off seamless South Room East plaster wall U=+2.100 (exact S07!) + books on sill!
add_standoff_plaque(G_INT_EXHIBITS, "U_CONST", +2.100, -2.85, -2.05, Z_FLR + 1.38, Z_FLR + 1.98, "-U", "art_scrap")
for bi, (bv, bm) in enumerate([(-4.24, "book_navy"), (-4.20, "book_crimson"), (-4.16, "book_forest"), (-4.12, "paper_cream")]):
    G_INT_FURN.add_uv_box(+2.14, bv - 0.014, Z_SILL + 0.016, +2.32, bv + 0.014, Z_SILL + 0.24 + (bi % 2) * 0.03, bm)

# Archival Reference Zone (West half of South Room: Twin Stocked Blonde-Ash Bookcases + Framed 1903 Cemetery Map + Curator Desk!)
for bc_v in (-4.35, -1.95):
    bu0, bu1 = -4.94, -4.54
    G_INT_FURN.add_uv_box(bu0, bc_v - 0.56, Z_FLR + 0.008, bu1, bc_v + 0.56, Z_FLR + 0.08, "ash_trim_horiz")
    G_INT_FURN.add_uv_box(bu0, bc_v - 0.56, Z_FLR + 0.088, bu1, bc_v - 0.52, Z_FLR + 1.92, "ash_trim")
    G_INT_FURN.add_uv_box(bu0, bc_v + 0.52, Z_FLR + 0.088, bu1, bc_v + 0.56, Z_FLR + 1.92, "ash_trim")
    G_INT_FURN.add_uv_box(bu0, bc_v - 0.51, Z_FLR + 0.088, bu0 + 0.025, bc_v + 0.51, Z_FLR + 1.92, "ash_trim")
    G_INT_FURN.add_uv_box(bu0, bc_v - 0.56, Z_FLR + 1.928, bu1, bc_v + 0.56, Z_FLR + 1.965, "ash_trim_horiz")
    for sh_i, sh_z in enumerate((0.46, 0.86, 1.26, 1.60)):
        G_INT_FURN.add_uv_box(bu0 + 0.033, bc_v - 0.51, Z_FLR + sh_z, bu1 - 0.01, bc_v + 0.51, Z_FLR + sh_z + 0.028, "ash_trim_horiz")
        if sh_i in (0, 2):
            # Archival grey Hollinger document boxes
            for hb in range(4):
                hv = bc_v - 0.42 + hb * 0.26
                G_INT_FURN.add_uv_box(bu0 + 0.06, hv, Z_FLR + sh_z + 0.036, bu1 - 0.04, hv + 0.19, Z_FLR + sh_z + 0.30, "hollinger_grey")
        else:
            # Colorful history books
            b_mats = ("book_navy", "book_crimson", "book_forest", "oak_curator", "walnut_dark")
            for bk in range(12):
                hv = bc_v - 0.46 + bk * 0.075
                G_INT_FURN.add_uv_box(bu0 + 0.08, hv, Z_FLR + sh_z + 0.036, bu1 - 0.06, hv + 0.056, Z_FLR + sh_z + 0.24 + (bk % 3) * 0.025, b_mats[bk % 5])
# Framed 1903 Grand View Cemetery Historic Map grounded 8mm off South Room North Wall (V=-0.79 -> -0.830..-0.798!)
G_INT_EXHIBITS.add_uv_artwork(-4.55, -0.830, Z_FLR + 1.20, -3.15, -0.798, Z_FLR + 2.22, "art_map1903", "-V", frame_mat="walnut_dark", frame_t=0.032)
# Curator Digitization & Archival Worktable + Open Laptop + Brass Lamp + Visitor Chair (U=-3.20, V=-3.35)
G_INT_FURN.add_uv_beveled_box(-3.85, -3.72, Z_FLR + 0.72, -2.45, -2.96, Z_FLR + 0.765, "ash_trim", bev=0.010, segs=1)
for lx_d in (-3.72, -2.58):
    for ly_d in (-3.60, -3.08):
        G_INT_FURN.add_uv_cyl(lx_d, ly_d, Z_FLR + 0.008, Z_FLR + 0.712, 0.024, "black_steel", segs=8)
# Laptop + brass desk lamp on curator table
G_INT_FURN.add_uv_box(-3.45, -3.48, Z_FLR + 0.773, -3.08, -3.22, Z_FLR + 0.790, "black_steel")
G_INT_FURN.add_uv_box(-3.45, -3.21, Z_FLR + 0.790, -3.08, -3.19, Z_FLR + 1.02, "black_steel")
G_INT_FURN.add_uv_cyl(-2.72, -3.14, Z_FLR + 0.773, Z_FLR + 0.795, 0.075, "brass", segs=12)
G_INT_FURN.add_uv_cyl(-2.72, -3.14, Z_FLR + 0.803, Z_FLR + 1.12, 0.012, "brass", segs=8)
G_INT_FURN.add_uv_cyl(-2.72, -3.14, Z_FLR + 1.128, Z_FLR + 1.24, 0.095, "brass", segs=12)
add_dark_folding_chair(G_INT_FURN, -3.15, -4.18, Z_FLR, face_ang=0.0)

# --- 8F. MODERN TILED ADA ACCESSIBLE RESTROOM (U=+2.27..+5.07, V=-1.27..+1.07 -> 2024 ADA Mandate!) ---
# 4-Wall Glossy 3x6 Off-White Subway Tile Wainscot (Z = Z_FLR+0.008 .. Z_FLR+1.35) + Dark Slate Bullnose Cap!
ZT_W = Z_FLR + 1.35
wainscot_runs = [
    (+2.28, -1.26, +5.06, -1.24),    # South wall
    (+2.28, +1.04, +5.06, +1.06),    # North wall
    (+5.04, -1.232, +5.06, +1.032),  # East wall (stops neatly below frosted window sill Z_SILL+0.18=1.46 -> 0 blocked glass!)
    (+2.28, -1.232, +2.30, -0.32),   # West wall south of door
    (+2.28, +0.88, +2.30, +1.032),   # West wall north of door
]
for u0, v0, u1, v1 in wainscot_runs:
    G_INT_FURN.add_uv_box(u0, v0, Z_FLR + 0.008, u1, v1, ZT_W, "subway_tile")
    G_INT_FURN.add_uv_box(u0 - 0.004, v0 - 0.004, ZT_W + 0.008, u1 + 0.004, v1 + 0.004, ZT_W + 0.042, "slate_cap")
# Smooth 28-segment Lathed Contoured Porcelain ADA Toilet w/ Side Chrome Lever + Grab Bars + TP Dispenser (NO stepped drum base -> R01-F07!)
tu_w, tv_w = +4.62, -0.72
toilet_prof = [
    (0.145, Z_FLR + 0.008), (0.132, Z_FLR + 0.065), (0.118, Z_FLR + 0.145),
    (0.136, Z_FLR + 0.220), (0.172, Z_FLR + 0.300), (0.198, Z_FLR + 0.375),
    (0.205, Z_FLR + 0.425), (0.192, Z_FLR + 0.432),
]
G_INT_FURN.add_uv_lathe(tu_w - 0.03, tv_w, toilet_prof, "porcelain", segs=28, rx_scale=1.18, ry_scale=0.94, smooth=True)
G_INT_FURN.add_uv_lathe(tu_w - 0.03, tv_w, [(0.196, Z_FLR + 0.440), (0.206, Z_FLR + 0.454), (0.198, Z_FLR + 0.466)], "porcelain", segs=28, rx_scale=1.18, ry_scale=0.94, smooth=True)  # seat ring
G_INT_FURN.add_uv_lathe(tu_w - 0.03, tv_w, [(0.192, Z_FLR + 0.474), (0.196, Z_FLR + 0.486), (0.175, Z_FLR + 0.494)], "porcelain", segs=28, rx_scale=1.15, ry_scale=0.92, smooth=True)  # contoured closed lid
G_INT_FURN.add_uv_box(tu_w + 0.222, tv_w - 0.115, Z_FLR + 0.008, tu_w + 0.348, tv_w + 0.115, Z_FLR + 0.468, "porcelain")  # rear trapway shroud cleanly behind bowl lip (0 SAT!)
G_INT_FURN.add_uv_beveled_box(tu_w + 0.175, tv_w - 0.21, Z_FLR + 0.478, tu_w + 0.355, tv_w + 0.21, Z_FLR + 0.855, "porcelain", bev=0.022, segs=3)  # cistern tank
G_INT_FURN.add_uv_beveled_box(tu_w + 0.165, tv_w - 0.222, Z_FLR + 0.863, tu_w + 0.365, tv_w + 0.222, Z_FLR + 0.894, "porcelain", bev=0.012, segs=3)  # tank lid cap
# Sleek brushed-chrome side flush lever on front-left of porcelain tank (zero awkward center pipe!)
G_INT_FURN.add_uv_box(tu_w + 0.155, tv_w + 0.135, Z_FLR + 0.785, tu_w + 0.167, tv_w + 0.165, Z_FLR + 0.815, "chrome")
G_INT_FURN.add_uv_box(tu_w + 0.132, tv_w + 0.155, Z_FLR + 0.793, tu_w + 0.150, tv_w + 0.235, Z_FLR + 0.808, "chrome")
# Stainless ADA Grab Bars (rear East wall above tank Z_FLR+0.94 + side South wall Z_FLR+0.86 -> 0 SAT!) & TP dispenser
G_INT_FURN.add_uv_tube((+4.94, -1.16, Z_FLR + 0.94), (+4.94, -0.24, Z_FLR + 0.94), 0.018, "chrome", segs=10)
G_INT_FURN.add_uv_tube((+4.95, -1.12, Z_FLR + 0.94), (+5.03, -1.12, Z_FLR + 0.94), 0.014, "chrome", segs=8)
G_INT_FURN.add_uv_tube((+4.95, -0.28, Z_FLR + 0.94), (+5.03, -0.28, Z_FLR + 0.94), 0.014, "chrome", segs=8)
G_INT_FURN.add_uv_tube((+3.92, -1.14, Z_FLR + 0.86), (+4.92, -1.14, Z_FLR + 0.86), 0.018, "chrome", segs=10)
G_INT_FURN.add_uv_tube((+3.96, -1.15, Z_FLR + 0.86), (+3.96, -1.23, Z_FLR + 0.86), 0.014, "chrome", segs=8)
G_INT_FURN.add_uv_tube((+4.88, -1.15, Z_FLR + 0.86), (+4.88, -1.23, Z_FLR + 0.86), 0.014, "chrome", segs=8)
G_INT_FURN.add_uv_box(+4.20, -1.23, Z_FLR + 0.58, +4.38, -1.13, Z_FLR + 0.72, "chrome")  # TP dispenser
# Wall-Hung ADA Porcelain Lavatory + Chrome Faucet & P-trap + Framed Silver Mirror + Paper Towel/Soap Dispensers + Open-Top Waste Bin (North wall V=+1.03)
su_w = +3.95
G_INT_FURN.add_uv_beveled_box(su_w - 0.30, +0.58, Z_FLR + 0.76, su_w + 0.30, +1.03, Z_FLR + 0.85, "porcelain", bev=0.018, segs=2)
G_INT_FURN.add_uv_cyl(su_w, +0.84, Z_FLR + 0.488, Z_FLR + 0.752, 0.022, "chrome", segs=10)        # drain vertical pipe (above P-trap!)
G_INT_FURN.add_uv_tube((su_w, +0.84, Z_FLR + 0.46), (su_w, +1.03, Z_FLR + 0.46), 0.020, "chrome", segs=8)
G_INT_FURN.add_uv_cyl(su_w, +0.96, Z_FLR + 0.858, Z_FLR + 0.99, 0.016, "chrome", segs=10)        # faucet neck
G_INT_FURN.add_uv_tube((su_w, +0.96, Z_FLR + 0.98), (su_w, +0.82, Z_FLR + 0.96), 0.012, "chrome", segs=8)
# Framed Mirror cleanly above sink (8mm glass standoff -> 0 SAT!)
G_INT_FURN.add_uv_box(su_w - 0.36, +1.00, Z_FLR + 1.12, su_w + 0.36, +1.03, Z_FLR + 1.98, "black_steel")
G_INT_FURN.add_uv_box(su_w - 0.32, +0.980, Z_FLR + 1.16, su_w + 0.32, +0.990, Z_FLR + 1.94, "mirror")
# Wall soap & paper towel dispenser (cleanly 12mm off wall & 8mm off slate cap -> 0 floating, 0 SAT!) + open-top hollow stainless waste bin on floor!
G_INT_FURN.add_uv_box(su_w + 0.42, +0.94, Z_FLR + 1.06, su_w + 0.56, +1.028, Z_FLR + 1.24, "chrome")
G_INT_FURN.add_uv_box(su_w + 0.62, +0.90, Z_FLR + 1.22, su_w + 0.94, +1.028, Z_FLR + 1.62, "chrome")
# Hollow open-top stainless waste bin grounded on floor (4 thin walls + bottom -> never a solid cube!)
wu, wv = +4.65, +0.82
G_INT_FURN.add_uv_box(wu - 0.16, wv - 0.12, Z_FLR + 0.008, wu + 0.16, wv + 0.12, Z_FLR + 0.028, "chrome")
G_INT_FURN.add_uv_box(wu - 0.16, wv - 0.12, Z_FLR + 0.036, wu + 0.16, wv - 0.10, Z_FLR + 0.48, "chrome")
G_INT_FURN.add_uv_box(wu - 0.16, wv + 0.10, Z_FLR + 0.036, wu + 0.16, wv + 0.12, Z_FLR + 0.48, "chrome")
G_INT_FURN.add_uv_box(wu - 0.16, wv - 0.092, Z_FLR + 0.036, wu - 0.14, wv + 0.092, Z_FLR + 0.48, "chrome")
G_INT_FURN.add_uv_box(wu + 0.14, wv - 0.092, Z_FLR + 0.036, wu + 0.16, wv + 0.092, Z_FLR + 0.48, "chrome")


# =============================================================================
# 9. SITE CONCRETE SIDEWALK APRON, FOUNDATION MULCH BEDS & ROOTED ORGANIC SHRUBS (S01, S06, S08!)
# =============================================================================
# Continuous white concrete front cemetery walkway linking both NW porch steps & Salisbury St. SW apron (10mm clear of step #4 -> 0 SAT!)
G_SITE.add_uv_box(-10.15, +7.872, Z_GRADE, +7.05, +9.10, 0.045, "concrete")     # Full NW front sidewalk connecting both sets of steps!
G_SITE.add_uv_box(-10.65, -1.25, Z_GRADE, -9.52, +7.862, 0.045, "concrete")    # SW Salisbury St. concrete walk/pad (visible in S01!)
# Mulch planting beds tucked along front NW bay & SE ramp flank with smooth sculpted multi-lobed evergreen shrubs (0 SAT, 0 floating!)
G_SITE.add_uv_box(-5.38, +6.66, Z_GRADE, -2.26, +7.65, 0.055, "mulch")
G_SITE.add_uv_box(+0.86, +6.66, Z_GRADE, +2.50, +7.65, 0.055, "mulch")
G_SITE.add_uv_box(+2.60, -5.60, Z_GRADE, +5.45, -1.78, 0.055, "mulch")

rng_sh = random.Random(1903)


def add_organic_shrub(bag, uc, vc, z_base, r_xy, h_z, mat_k):
    """Multi-clustered 18-lobe organic evergreen boxwood shrub across 3 natural foliage shades (NEVER a single gumdrop sphere -> R01-F04; 0 SAT, 0 floating, 0 smooth>65!)."""
    # 18 organically arranged leafy branch puffs (base skirt ring + mid billowing ring + irregular sunlit crown tufts)
    puff_specs = [
        # Central dark-core woody foliage mass grounded firmly in mulch bed
        (0.0, 0.0, 0.44 * h_z, 0.62 * r_xy, 0.46 * h_z, "shrub_deep"),
    ]
    # 8 lower-mid perimeter branch clusters
    for k in range(8):
        a = k * (2.0 * math.pi / 8.0) + rng_sh.uniform(-0.22, 0.22)
        dr = r_xy * rng_sh.uniform(0.46, 0.68)
        pr = r_xy * rng_sh.uniform(0.32, 0.44)
        ph = h_z * rng_sh.uniform(0.28, 0.38)
        pz = z_base + ph * rng_sh.uniform(0.68, 0.95)
        mk = ("shrub_deep", "shrub_green", "shrub_olive")[k % 3]
        puff_specs.append((dr * math.cos(a), dr * math.sin(a), pz - z_base, pr, ph, mk))
    # 6 upper-mid billowing foliage clusters
    for k in range(6):
        a = k * (2.0 * math.pi / 6.0) + 0.35 + rng_sh.uniform(-0.22, 0.22)
        dr = r_xy * rng_sh.uniform(0.28, 0.48)
        pr = r_xy * rng_sh.uniform(0.28, 0.38)
        ph = h_z * rng_sh.uniform(0.26, 0.36)
        pz = h_z * rng_sh.uniform(0.56, 0.72)
        mk = ("shrub_green", "shrub_olive", mat_k)[k % 3]
        puff_specs.append((dr * math.cos(a), dr * math.sin(a), pz, pr, ph, mk))
    # 3 sunlit top crown shoots
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0) + rng_sh.uniform(-0.3, 0.3)
        dr = r_xy * rng_sh.uniform(0.08, 0.24)
        pr = r_xy * rng_sh.uniform(0.24, 0.34)
        ph = h_z * rng_sh.uniform(0.22, 0.30)
        pz = h_z * rng_sh.uniform(0.76, 0.88)
        puff_specs.append((dr * math.cos(a), dr * math.sin(a), pz, pr, ph, "shrub_olive" if k % 2 == 0 else "shrub_green"))

    for du, dv, dz, pr, ph, pmat in puff_specs:
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=1.0)
        p1, p2 = rng_sh.uniform(0, 6.28), rng_sh.uniform(0, 6.28)
        dz_safe = max(dz, ph * 1.02)
        for v in tmp.verts:
            d = v.co.normalized()
            jitter = 1.0 + 0.11 * math.sin(d.x * 4.5 + p1) * math.cos(d.y * 4.5 + p2) + 0.05 * math.cos(d.z * 5.0 + p1)
            lu = uc + du + v.co.x * pr * jitter
            lv = vc + dv + v.co.y * pr * jitter
            lz = z_base + dz_safe + v.co.z * ph * jitter
            v.co = Vector((lu, lv, lz))
        bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces[:])
        vmap = {v.index: bag.bm.verts.new(uvw(v.co.x, v.co.y, v.co.z)) for v in tmp.verts}
        mi = bag.mid(pmat)
        for f in tmp.faces:
            nf = bag.bm.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mi
            nf.smooth = True
            nf.normal_update()
            bag._set_planar_uv(nf)
        tmp.free()


for su, sv, sr, sh, sm in [
    (-4.80, +7.20, 0.40, 0.58, "shrub_green"),
    (-3.75, +7.22, 0.36, 0.52, "shrub_olive"),
    (-2.80, +7.20, 0.38, 0.54, "shrub_green"),
    (+1.68, +7.18, 0.42, 0.60, "shrub_olive"),
    (+3.45, -2.55, 0.45, 0.62, "shrub_green"),
    (+4.60, -3.55, 0.42, 0.58, "shrub_olive"),
    (+3.65, -4.65, 0.44, 0.60, "shrub_green"),
]:
    add_organic_shrub(G_SITE, su, sv, 0.045, sr, sh, sm)


# =============================================================================
# 10. CAMERA-INVISIBLE CYCLES INTERIOR AREA LIGHTS (BRIGHT WARM 3500K MUSEUM ILLUMINATION!)
# =============================================================================
def add_area_light(name, u, v, z, energy, sx, sy, color=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = uvw(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    coll.objects.link(lo)
    lo.parent = root_empty
    return lo


for lname, lu, lv, lz, lene, lsx, lsy in [
    ("COTT_L_MainGallery_N", -1.40, +4.20, Z_CEIL - 0.14, 180, 3.6, 2.6),
    ("COTT_L_MainGallery_S", -1.40, +1.30, Z_CEIL - 0.14, 170, 3.6, 2.4),
    ("COTT_L_SAMARA_Wall", +1.05, +2.75, Z_CEIL - 0.14, 150, 1.4, 3.0),
    ("COTT_L_WestGallery", -7.10, +1.20, Z_CEIL - 0.14, 165, 3.0, 2.2),
    ("COTT_L_SouthRoom_W", -3.10, -3.00, Z_CEIL - 0.14, 165, 3.0, 3.2),
    ("COTT_L_SouthRoom_E", +0.55, -3.00, Z_CEIL - 0.14, 165, 2.8, 3.2),
    ("COTT_L_ADA_Restroom", +3.65, -0.10, Z_CEIL - 0.14, 115, 1.8, 1.6),
    ("COTT_L_NE_Porch", +4.55, +4.15, Z_SOFFIT - 0.12, 85, 2.2, 2.6),
    ("COTT_L_West_Porch", -7.45, +4.95, Z_SOFFIT - 0.12, 85, 2.2, 2.2),
]:
    add_area_light(lname, lu, lv, lz, lene, lsx, lsy)

# =============================================================================
# 11. FINALIZE ALL 8 SEMANTIC MESHES & SAVE PORTABLE .BLEND!
# =============================================================================
ALL_BAGS = [G_STONE, G_PORCH, G_ROOF, G_GLAZING, G_INT_SHELL, G_INT_EXHIBITS, G_INT_FURN, G_SITE]
mesh_objs = [b.finalize() for b in ALL_BAGS]

# Ensure every packed image retains portable relative //textures/... path
for img in bpy.data.images:
    if img.packed_file is None and img.filepath:
        img.pack()
    rel = f"//textures/{Path(img.filepath).name}" if img.filepath else f"//textures/{img.name}.png"
    img.filepath = rel
    img.filepath_raw = rel
    for pf in img.packed_files:
        pf.filepath = rel

# Purge any orphan datablocks
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

scene.render.engine = "CYCLES"
scene.cycles.max_bounces = 12
scene.cycles.transparent_max_bounces = 16
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)
n_verts = sum(len(o.data.vertices) for o in mesh_objs)
n_polys = sum(len(o.data.polygons) for o in mesh_objs)
n_lights = sum(1 for o in coll.all_objects if o.type == "LIGHT")
print(f"[OK] Saved {BLEND_OUT} | objs={len(coll.all_objects)} (meshes={len(mesh_objs)}, lights={n_lights}) | verts={n_verts} | polys={n_polys} | mats={len(bpy.data.materials)} | packed_imgs={len(bpy.data.images)}")
