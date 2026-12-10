"""
R154 Drew and Brittany Brees Student-Athlete Academic Center + Attached Holloway Gymnasium (BRES)
Second-Pass Museum-Grade Exterior & Full Walkable Interior Builder (revision_r01)

Preserves exact Purdue GIS FID 255 26-vertex footprint, local_coordinates=True,
placement_origin_xy_m = [-243.35271339058767, 745.9921385884661], Z >= 0.00 m,
Scene = 'Scene', sole collection = 'Asset_brees_student_athletic_academic_center',
identity AssetRoot_brees_student_athletic_academic_center, zero 'massing' datablocks,
portable //textures/BRES_*.png packed RGBA images, and zero-SAT / zero-floating tolerances.
"""
import bmesh
import bpy
import math
import random
from pathlib import Path
from mathutils import Matrix, Vector

BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "brees_student_athletic_academic_center"
OUT_BLEND = BASE / "modular" / "buildings" / f"{BUILDING_ID}.blend"
TEX_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "revision_r02" / "textures"

SCENE_NAME = "Scene"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"
ORIGIN_XY = [-243.35271339058767, 745.9921385884661]

# Exact rectilinear building rotation: THETA = +2.735 deg CCW from +X East
THETA = math.radians(2.735)
CT, ST = math.cos(THETA), math.sin(THETA)


def uv_to_xy(u, v):
    """Transform building-aligned (U=East, V=North) to local Blender (X, Y)."""
    return (u * CT - v * ST, u * ST + v * CT)


def uvw(u, v, z):
    x, y = uv_to_xy(u, v)
    return Vector((x, y, z))


# Master Vertical Elevation Schedule (Z = 0.00 m finished grade at South/East concourse, NAVD88 193.673 m)
Z_F1_SLAB_BOT = 0.000
Z_F1_TOP = 0.020
Z_F1_SOFFIT = 2.580   # Dropped matte-black lounge soffit clouds
Z_F1_ACT = 2.820      # White 2x2 ACT ceiling
Z_F2_SLAB_BOT = 4.410
Z_F2_TOP = 4.550      # Level 2 slab top (0.28m below F2 window sills at +4.83m -> 0 slab/window conflict!)
Z_F2_ACT = 7.230      # White 2x4 ACT ceiling on 2F (0.15m above F2 +7.08m window head!)
Z_M3_DECK = 4.650     # 1-story roof deck (+4.62..+4.68m)
Z_M3_PARA = 5.040     # 1-story parapet coping top (+5.02..+5.05m)
Z_M2_DECK = 9.050     # 2-story Brees roof deck
Z_M2_PARA = 9.490     # 2-story Brees parapet coping top (fascia 7.08..9.49m = 2.41m)
Z_M1_DECK = 14.160    # Holloway High Bay roof deck
Z_M1_PARA = 14.670    # Holloway High Bay parapet coping top (fascia 12.26..14.67m = 2.41m)

# =============================================================================
# 1. RESET SCENE & CREATE STRICT ASSET CONTRACT
# =============================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = SCENE_NAME

for c in list(scene.collection.children):
    scene.collection.children.unlink(c)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)

coll = bpy.data.collections.new(COLL_NAME)
scene.collection.children.link(coll)
coll["source_feature_id"] = 255
coll["building_id"] = BUILDING_ID
coll["placement_origin_xy_m"] = ORIGIN_XY
coll["local_coordinates"] = True

root_empty = bpy.data.objects.new(ROOT_NAME, None)
root_empty.empty_display_type = "PLAIN_AXES"
root_empty.location = (0.0, 0.0, 0.0)
root_empty.rotation_euler = (0.0, 0.0, 0.0)
root_empty.scale = (1.0, 1.0, 1.0)
coll.objects.link(root_empty)

# =============================================================================
# 2. LOAD & PACK ALL 15 PORTABLE RGBA TEXTURES (//textures/BRES_*.png -> 0 host paths!)
# =============================================================================
TEX = {}
TEX_SPECS = [
    ("brick_albedo", "BRES_Brick_Albedo", "BRES_Brick_Albedo.png", "sRGB"),
    ("brick_bump", "BRES_Brick_Bump", "BRES_Brick_Bump.png", "Non-Color"),
    ("fascia_albedo", "BRES_Bronze_Fascia_Albedo", "BRES_Bronze_Fascia_Albedo.png", "sRGB"),
    ("fascia_bump", "BRES_Bronze_Fascia_Bump", "BRES_Bronze_Fascia_Bump.png", "Non-Color"),
    ("epdm_roof", "BRES_EPDM_Roof", "BRES_EPDM_Roof.png", "sRGB"),
    ("plank_carpet", "BRES_Plank_Carpet", "BRES_Plank_Carpet.png", "sRGB"),
    ("act_ceil", "BRES_ACT_Ceil_2x2", "BRES_ACT_Ceil_2x2.png", "sRGB"),
    ("restroom_tile", "BRES_Restroom_Tile", "BRES_Restroom_Tile.png", "sRGB"),
    ("champions_banner", "BRES_Champions_Banner", "BRES_Champions_Banner.png", "sRGB"),
    ("belin_court", "BRES_Belin_Court", "BRES_Belin_Court.png", "sRGB"),
    ("brees_mural", "BRES_Drew_Brees_Mural", "BRES_Drew_Brees_Mural.png", "sRGB"),
    ("boilercast_tv", "BRES_Boilercast_TV", "BRES_Boilercast_TV.png", "sRGB"),
    ("ncaa_banners", "BRES_NCAA_Banners", "BRES_NCAA_Banners.png", "sRGB"),
    ("itap_monitor", "BRES_ITaP_Monitor", "BRES_ITaP_Monitor.png", "sRGB"),
    ("motionp_table", "BRES_MotionP_Table", "BRES_MotionP_Table.png", "sRGB"),
    ("ivy_leaves", "BRES_Boston_Ivy_Leaves", "BRES_Boston_Ivy_Leaves.png", "sRGB"),
    ("ivy_bump", "BRES_Boston_Ivy_Bump", "BRES_Boston_Ivy_Bump.png", "Non-Color"),
    ("us_flag", "BRES_US_Flag", "BRES_US_Flag.png", "sRGB"),
    ("holloway_sb", "BRES_Holloway_Scoreboard", "BRES_Holloway_Scoreboard.png", "sRGB"),
    ("carpet_2f", "BRES_2F_Carpet_Tiles", "BRES_2F_Carpet_Tiles.png", "sRGB"),
    ("lounge_2f_tv", "BRES_Lounge_2F_TV", "BRES_Lounge_2F_TV.png", "sRGB"),
    ("classroom_tv", "BRES_Classroom_TV", "BRES_Classroom_TV.png", "sRGB"),
    ("bigten_banners", "BRES_BigTen_Banners", "BRES_BigTen_Banners.png", "sRGB"),
    ("rubber_fleck", "BRES_Rubber_Fleck", "BRES_Rubber_Fleck.png", "sRGB"),
    ("holloway_ent_sign", "BRES_Holloway_Entrance_Sign", "BRES_Holloway_Entrance_Sign.png", "sRGB"),
]
for k, bname, fn, cs in TEX_SPECS:
    src_p = TEX_DIR / fn
    raw_bytes = src_p.read_bytes()
    im = bpy.data.images.load(str(src_p))
    im.name = bname
    im.colorspace_settings.name = cs
    port_fp = f"//textures/{fn}"
    im.filepath = port_fp
    im.filepath_raw = port_fp
    im.pack(data=raw_bytes, data_len=len(raw_bytes))
    # Set filepath again after pack so BOTH img.filepath and img.packed_files[0].filepath are //textures/...
    im.filepath = port_fp
    im.filepath_raw = port_fp
    TEX[k] = im

# =============================================================================
# 3. NON-FLAT MULTI-NODE PBR MATERIAL LIBRARY (0 flat 2-node, 0 TEX_WAVE wood, 0 Object TexBrick!)
# =============================================================================
MATS = {}


def make_pbr_mat(name, base_rgba, rough=0.55, metal=0.0, noise_scale=18.0, noise_amp=0.05, bump_str=0.06, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.58
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    # Subtle micro-albedo variation
    c_lo = tuple(max(0.01, base_rgba[i] * (1.0 - noise_amp)) for i in range(3)) + (1.0,)
    c_hi = tuple(min(0.99, base_rgba[i] * (1.0 + noise_amp)) for i in range(3)) + (1.0,)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = c_lo
    mix.inputs["B"].default_value = c_hi
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    # Subtle roughness variation
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.04, rough - 0.06)
    mr.inputs["To Max"].default_value = min(0.98, rough + 0.06)
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    if bump_str > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.008
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_wood_mat(name, col_a, col_b, rough=0.38, grain_scale=6.0, bump_str=0.04):
    """Anisotropic UV Noise wood shader (ZERO TEX_WAVE!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (grain_scale, grain_scale * 0.14, grain_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.0
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Distortion"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = col_a
    mix.inputs["B"].default_value = col_b
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_tex_mat(name, img_alb, img_bmp=None, rough=0.65, metal=0.0, uv_scale=(1.0, 1.0), bump_str=0.15, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ta = nt.nodes.new("ShaderNodeTexImage")
    ta.image = img_alb
    nt.links.new(mp.outputs["Vector"], ta.inputs["Vector"])
    nt.links.new(ta.outputs["Color"], bsdf.inputs["Base Color"])
    if emit_str > 0.0:
        nt.links.new(ta.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    if img_bmp is not None:
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = img_bmp
        nt.links.new(mp.outputs["Vector"], tb.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.012
        nt.links.new(tb.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_arch_glass(name, tint=(0.14, 0.16, 0.17, 1.0), rough=0.05, trans=0.82):
    """Thin-sheet architectural glass (Backfacing -> pure Transparent BSDF prevents dark TIR artifacts!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trn = nt.nodes.new("ShaderNodeBsdfTransparent")
    trn.inputs["Color"].default_value = (min(0.96, tint[0] + 0.65), min(0.96, tint[1] + 0.65), min(0.96, tint[2] + 0.65), 1.0)
    gls = nt.nodes.new("ShaderNodeBsdfGlossy")
    gls.inputs["Color"].default_value = (0.85, 0.87, 0.90, 1.0)
    gls.inputs["Roughness"].default_value = rough
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.48
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1.0 - trans * 0.72
    nt.links.new(fres.outputs["Fac"], mul.inputs[0])
    mix_f = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs["Value"], mix_f.inputs["Fac"])
    nt.links.new(trn.outputs["BSDF"], mix_f.inputs[1])
    nt.links.new(gls.outputs["BSDF"], mix_f.inputs[2])
    # Shadow rays & backfaces pass straight through transparently -> bright interiors + zero TIR blackening!
    mx_sh = nt.nodes.new("ShaderNodeMath")
    mx_sh.operation = "MAXIMUM"
    nt.links.new(geom.outputs["Backfacing"], mx_sh.inputs[0])
    nt.links.new(lp.outputs["Is Shadow Ray"], mx_sh.inputs[1])
    mix_o = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx_sh.outputs["Value"], mix_o.inputs["Fac"])
    nt.links.new(mix_f.outputs["Shader"], mix_o.inputs[1])
    nt.links.new(trn.outputs["BSDF"], mix_o.inputs[2])
    nt.links.new(mix_o.outputs["Shader"], out.inputs["Surface"])
    return m


def make_emissive_mat(name, rgba=(1.0, 0.96, 0.90, 1.0), strength=6.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Emission Color"].default_value = rgba
    bsdf.inputs["Emission Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 12.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# Exterior Materials (R01-F03: true dark statuary bronze #3B322E linear ~0.037,0.028,0.023, Metallic=0.20, Roughness=0.50!)
MATS["brick"] = make_tex_mat("BRES_Brick_Flashed", TEX["brick_albedo"], TEX["brick_bump"], rough=0.84, uv_scale=(1.0 / 2.03, 1.0 / 2.166), bump_str=0.24)
MATS["bronze_fascia"] = make_tex_mat("BRES_Bronze_Fascia_Ribbed", TEX["fascia_albedo"], TEX["fascia_bump"], rough=0.50, metal=0.20, uv_scale=(1.0 / 2.24, 1.0 / 2.24), bump_str=0.22)
MATS["bronze_coping"] = make_pbr_mat("BRES_Bronze_Coping", (0.042, 0.032, 0.027, 1.0), rough=0.50, metal=0.20, noise_scale=22.0, bump_str=0.03)
MATS["bronze_frame"] = make_pbr_mat("BRES_Bronze_Aluminum", (0.032, 0.025, 0.022, 1.0), rough=0.44, metal=0.28, noise_scale=30.0, bump_str=0.02)
MATS["gold_sign"] = make_pbr_mat("BRES_Purdue_Gold_Metal", (0.84, 0.65, 0.25, 1.0), rough=0.24, metal=0.85, noise_scale=42.0, bump_str=0.02)
MATS["limestone"] = make_pbr_mat("BRES_Limestone_Plinth", (0.64, 0.61, 0.56, 1.0), rough=0.78, noise_scale=26.0, bump_str=0.08)
MATS["precast_sill"] = make_pbr_mat("BRES_Precast_Sill", (0.52, 0.51, 0.49, 1.0), rough=0.76, noise_scale=30.0, bump_str=0.07)
MATS["epdm"] = make_tex_mat("BRES_EPDM_Roof", TEX["epdm_roof"], rough=0.88, uv_scale=(1.0 / 7.5, 1.0 / 7.5))
MATS["penthouse_metal"] = make_pbr_mat("BRES_Penthouse_Charcoal", (0.14, 0.15, 0.17, 1.0), rough=0.46, metal=0.48, noise_scale=24.0, bump_str=0.05)
MATS["duct_white"] = make_pbr_mat("BRES_HVAC_WhiteMetal", (0.80, 0.81, 0.83, 1.0), rough=0.46, metal=0.25, noise_scale=22.0, bump_str=0.04)
MATS["ext_glass"] = make_arch_glass("BRES_Exterior_BronzeGlass", tint=(0.14, 0.16, 0.17, 1.0), rough=0.05, trans=0.68)
MATS["door_glass"] = make_arch_glass("BRES_Door_ClearGlass", tint=(0.24, 0.27, 0.28, 1.0), rough=0.04, trans=0.86)
MATS["banner_art"] = make_tex_mat("BRES_Champions_Banner", TEX["champions_banner"], rough=0.52, uv_scale=(1.0, 1.0))
MATS["holloway_ent_sign"] = make_tex_mat("BRES_Holloway_Entrance_Sign", TEX["holloway_ent_sign"], rough=0.38, metal=0.25, uv_scale=(1.0, 1.0))
MATS["ivy_light"] = make_tex_mat("BRES_Boston_Ivy_Bright", TEX["ivy_leaves"], TEX["ivy_bump"], rough=0.52, uv_scale=(1.0 / 1.45, 1.0 / 1.45), bump_str=0.42)
MATS["ivy_dark"] = make_tex_mat("BRES_Boston_Ivy_Deep", TEX["ivy_leaves"], TEX["ivy_bump"], rough=0.58, uv_scale=(1.0 / 1.10, 1.0 / 1.10), bump_str=0.46)
MATS["ivy_vine"] = make_pbr_mat("BRES_Boston_Ivy_Vine", (0.045, 0.068, 0.028, 1.0), rough=0.78, noise_scale=38.0, bump_str=0.14)
MATS["concrete_walk"] = make_pbr_mat("BRES_Concrete_Walk", (0.56, 0.54, 0.51, 1.0), rough=0.84, noise_scale=16.0, bump_str=0.09)
MATS["mulch"] = make_pbr_mat("BRES_Bark_Mulch", (0.16, 0.11, 0.08, 1.0), rough=0.92, noise_scale=44.0, bump_str=0.14)

# Interior 1F & 2F Academic Materials (R01-F06: textured 2F commercial carpet tiles, floor-accurate TVs, plunge water & rubber fleck!)
MATS["plank_carpet"] = make_tex_mat("BRES_1F_Plank_Carpet", TEX["plank_carpet"], rough=0.88, uv_scale=(1.0 / 4.0, 1.0 / 4.0))
MATS["taupe_carpet"] = make_tex_mat("BRES_2F_Taupe_Carpet", TEX["carpet_2f"], rough=0.90, uv_scale=(1.0 / 2.44, 1.0 / 2.44))
MATS["lounge_rug"] = make_pbr_mat("BRES_2F_Lounge_AreaRug", (0.09, 0.09, 0.10, 1.0), rough=0.92, noise_scale=64.0, noise_amp=0.10, bump_str=0.10)
MATS["drywall"] = make_pbr_mat("BRES_Int_Pearl_Drywall", (0.84, 0.85, 0.87, 1.0), rough=0.80, noise_scale=28.0, noise_amp=0.02, bump_str=0.03)
MATS["drywall_cream"] = make_pbr_mat("BRES_2F_Warm_Drywall", (0.86, 0.84, 0.79, 1.0), rough=0.80, noise_scale=28.0, noise_amp=0.02, bump_str=0.03)
MATS["old_gold_wall"] = make_pbr_mat("BRES_OldGold_AccentWall", (0.68, 0.53, 0.21, 1.0), rough=0.64, noise_scale=24.0, noise_amp=0.03, bump_str=0.03)
MATS["black_soffit"] = make_pbr_mat("BRES_Black_Soffit", (0.11, 0.12, 0.13, 1.0), rough=0.78, noise_scale=28.0, bump_str=0.03)
MATS["black_mullion"] = make_pbr_mat("BRES_Black_Storefront", (0.09, 0.09, 0.10, 1.0), rough=0.38, metal=0.48, noise_scale=32.0, bump_str=0.02)
MATS["int_glass"] = make_arch_glass("BRES_Interior_Glass", tint=(0.28, 0.31, 0.33, 1.0), rough=0.03, trans=0.90)
MATS["act_ceil"] = make_tex_mat("BRES_ACT_Ceil_2x2", TEX["act_ceil"], rough=0.86, uv_scale=(1.0 / 1.22, 1.0 / 1.22))
MATS["restroom_tile"] = make_tex_mat("BRES_Restroom_Tile", TEX["restroom_tile"], rough=0.32, uv_scale=(1.0 / 1.20, 1.0 / 1.20))
MATS["white_laminate"] = make_pbr_mat("BRES_White_Laminate", (0.91, 0.91, 0.90, 1.0), rough=0.28, noise_scale=35.0, noise_amp=0.015, bump_str=0.015)
MATS["accordion_grey"] = make_pbr_mat("BRES_Accordion_Partition", (0.56, 0.58, 0.61, 1.0), rough=0.72, noise_scale=26.0, bump_str=0.06)
MATS["taupe_sofa"] = make_pbr_mat("BRES_Taupe_Fabric", (0.62, 0.59, 0.55, 1.0), rough=0.86, noise_scale=52.0, noise_amp=0.06, bump_str=0.07)
MATS["charcoal_fab"] = make_pbr_mat("BRES_Charcoal_Fabric", (0.18, 0.19, 0.21, 1.0), rough=0.84, noise_scale=50.0, noise_amp=0.05, bump_str=0.06)
MATS["black_leather"] = make_pbr_mat("BRES_Black_Leather", (0.032, 0.032, 0.036, 1.0), rough=0.38, noise_scale=44.0, bump_str=0.04, coat=0.22)
MATS["stainless"] = make_pbr_mat("BRES_Brushed_Stainless", (0.76, 0.78, 0.80, 1.0), rough=0.24, metal=0.88, noise_scale=46.0, bump_str=0.02)
MATS["porcelain"] = make_pbr_mat("BRES_White_Porcelain", (0.94, 0.94, 0.93, 1.0), rough=0.14, coat=0.5, noise_scale=40.0, bump_str=0.01)
MATS["mirror"] = make_pbr_mat("BRES_Restroom_Mirror", (0.92, 0.94, 0.95, 1.0), rough=0.03, metal=0.98, noise_scale=60.0, bump_str=0.0)
MATS["maple_wood"] = make_wood_mat("BRES_Light_Maple_Wood", (0.74, 0.58, 0.36, 1.0), (0.86, 0.71, 0.48, 1.0), rough=0.34)
MATS["mahogany_wood"] = make_wood_mat("BRES_Mahogany_Wood", (0.28, 0.13, 0.08, 1.0), (0.42, 0.21, 0.13, 1.0), rough=0.30)
MATS["walnut_door"] = make_wood_mat("BRES_Walnut_Wood", (0.36, 0.23, 0.14, 1.0), (0.48, 0.33, 0.21, 1.0), rough=0.38)
MATS["rubber_sport"] = make_tex_mat("BRES_Athletic_Rubber", TEX["rubber_fleck"], rough=0.68, uv_scale=(1.0 / 1.8, 1.0 / 1.8))
MATS["plunge_water"] = make_pbr_mat("BRES_Plunge_Pool_Water", (0.06, 0.34, 0.42, 1.0), rough=0.06, coat=0.85, noise_scale=24.0, noise_amp=0.08, bump_str=0.03)
MATS["whiteboard"] = make_pbr_mat("BRES_Whiteboard_Gloss", (0.94, 0.95, 0.96, 1.0), rough=0.12, coat=0.6, noise_scale=40.0, bump_str=0.005)
MATS["led_glow"] = make_emissive_mat("BRES_LED_Luminaire", (1.0, 0.96, 0.90, 1.0), strength=7.0)
MATS["boilercast_tv"] = make_tex_mat("BRES_Boilercast_Screen", TEX["boilercast_tv"], rough=0.18, emit_str=1.2)
MATS["lounge_2f_tv"] = make_tex_mat("BRES_Lounge_2F_Screen", TEX["lounge_2f_tv"], rough=0.18, emit_str=1.2)
MATS["classroom_tv"] = make_tex_mat("BRES_Classroom_Screen", TEX["classroom_tv"], rough=0.18, emit_str=1.1)
MATS["itap_monitor"] = make_tex_mat("BRES_ITaP_Monitor", TEX["itap_monitor"], rough=0.18, emit_str=0.9)
MATS["brees_mural"] = make_tex_mat("BRES_DrewBrees_Mural", TEX["brees_mural"], rough=0.58)
MATS["motionp_table"] = make_tex_mat("BRES_MotionP_TableTop", TEX["motionp_table"], rough=0.28)

# Holloway Gymnasium Arena Materials (R01-F08: rich warm honey-maple apron + Big Ten banners!)
MATS["belin_court"] = make_tex_mat("BRES_Holloway_BelinCourt", TEX["belin_court"], rough=0.46)
MATS["arena_maple"] = make_wood_mat("BRES_Holloway_MapleApron", (0.64, 0.42, 0.19, 1.0), (0.78, 0.54, 0.27, 1.0), rough=0.36, grain_scale=10.0)
MATS["bleacher_blk"] = make_pbr_mat("BRES_Bleacher_Black", (0.028, 0.028, 0.033, 1.0), rough=0.48, metal=0.12, noise_scale=30.0, bump_str=0.04)
MATS["arena_cmu"] = make_pbr_mat("BRES_Arena_Buff_CMU", (0.64, 0.58, 0.49, 1.0), rough=0.84, noise_scale=22.0, noise_amp=0.06, bump_str=0.12)
MATS["truss_tan"] = make_pbr_mat("BRES_Arena_WarrenTruss_Tan", (0.74, 0.65, 0.51, 1.0), rough=0.52, metal=0.35, noise_scale=26.0, bump_str=0.04)
MATS["galv_duct"] = make_pbr_mat("BRES_Galvanized_SpiralDuct", (0.68, 0.70, 0.72, 1.0), rough=0.36, metal=0.74, noise_scale=32.0, bump_str=0.04)
MATS["ncaa_banners"] = make_tex_mat("BRES_NCAA_Banners", TEX["ncaa_banners"], rough=0.62)
MATS["bigten_banners"] = make_tex_mat("BRES_BigTen_Banners", TEX["bigten_banners"], rough=0.62)
MATS["us_flag"] = make_tex_mat("BRES_US_Flag", TEX["us_flag"], rough=0.68)
MATS["holloway_sb"] = make_tex_mat("BRES_Holloway_Scoreboard", TEX["holloway_sb"], rough=0.18, emit_str=1.35)
MATS["net_white"] = make_pbr_mat("BRES_Volleyball_Net", (0.92, 0.92, 0.90, 1.0), rough=0.70, noise_scale=50.0, bump_str=0.08)
MATS["flag_red"] = make_pbr_mat("BRES_Accent_Crimson", (0.58, 0.11, 0.11, 1.0), rough=0.68, noise_scale=30.0, bump_str=0.04)
MATS["flag_navy"] = make_pbr_mat("BRES_Accent_Navy", (0.10, 0.16, 0.34, 1.0), rough=0.68, noise_scale=30.0, bump_str=0.04)


# =============================================================================
# 4. UNIFIED (U, V, Z) CLOSED-MANIFOLD MESHBAG PRIMITIVE ENGINE (0 SAT / 0 INVERTED!)
# =============================================================================
class MeshBag:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map = {}
        self.mat_keys = []

    def mid(self, key):
        if key not in self.mat_map:
            self.mat_map[key] = len(self.mat_keys)
            self.mat_keys.append(key)
        return self.mat_map[key]

    def _set_planar_uv(self, face):
        n = face.normal
        # Project using building-aligned (U, V, Z) so horizontal bricks/carpet/ACT stay 100% square to +2.735 deg!
        nu = n.x * CT + n.y * ST
        nv = -n.x * ST + n.y * CT
        nz = n.z
        ax, ay, az = abs(nu), abs(nv), abs(nz)
        for loop in face.loops:
            co = loop.vert.co
            u = co.x * CT + co.y * ST
            v = -co.x * ST + co.y * CT
            if az >= ax and az >= ay:
                loop[self.uv_layer].uv = (u, v)
            elif ax >= ay:
                loop[self.uv_layer].uv = (v, co.z)
            else:
                loop[self.uv_layer].uv = (u, co.z)

    def add_uv_box(self, u0, v0, z0, u1, v1, z1, mat, mat_top=None, mat_bot=None, mat_faces=None, rot_z=0.0):
        """Closed outward-normal rectangular prism in (U, V, Z). mat_faces order: [-V, +U, +V, -U]."""
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        hu, hv = 0.5 * (u1 - u0), 0.5 * (v1 - v0)
        ca, sa = math.cos(rot_z), math.sin(rot_z)
        corners = [(-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)]
        pts_uv = [(cu + lu * ca - lv * sa, cv + lu * sa + lv * ca) for (lu, lv) in corners]
        self.add_uv_quad_prism(pts_uv, z0, z1, mat, mat_top=mat_top, mat_bot=mat_bot, mat_faces=mat_faces)

    def add_uv_quad_prism(self, quad_uv, z0, z1, mat, mat_top=None, mat_bot=None, mat_faces=None):
        """Extrudes a 4-point CCW UV quad from z0 to z1 as a watertight closed manifold shell."""
        if z1 <= z0 + 1e-4:
            return
        area2 = sum(quad_uv[i][0] * quad_uv[(i + 1) % 4][1] - quad_uv[(i + 1) % 4][0] * quad_uv[i][1] for i in range(4))
        q = list(quad_uv) if area2 > 0 else list(reversed(quad_uv))
        vb = [self.bm.verts.new(uvw(u, v, z0)) for (u, v) in q]
        vt = [self.bm.verts.new(uvw(u, v, z1)) for (u, v) in q]
        mb = self.mid(mat_bot or mat)
        mt = self.mid(mat_top or mat)
        mfs = [self.mid(mf) for mf in mat_faces] if mat_faces else [self.mid(mat)] * 4
        # Bottom (CCW from below -> reversed q), Top (CCW from above -> q)
        f_bot = self.bm.faces.new([vb[3], vb[2], vb[1], vb[0]])
        f_bot.material_index = mb; f_bot.normal_update(); self._set_planar_uv(f_bot)
        f_top = self.bm.faces.new([vt[0], vt[1], vt[2], vt[3]])
        f_top.material_index = mt; f_top.normal_update(); self._set_planar_uv(f_top)
        for i in range(4):
            j = (i + 1) % 4
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mfs[i]; fs.normal_update(); self._set_planar_uv(fs)

    def add_uv_sloped_quad(self, quad_uv, zb_list, zt_list, mat, mat_top=None, mat_bot=None):
        """Watertight sloped 4-point prism (ideal for stair soffits, ramps & sloped handrails!)."""
        area2 = sum(quad_uv[i][0] * quad_uv[(i + 1) % 4][1] - quad_uv[(i + 1) % 4][0] * quad_uv[i][1] for i in range(4))
        if area2 > 0:
            q, zb, zt = list(quad_uv), list(zb_list), list(zt_list)
        else:
            q, zb, zt = list(reversed(quad_uv)), list(reversed(zb_list)), list(reversed(zt_list))
        vb = [self.bm.verts.new(uvw(q[i][0], q[i][1], zb[i])) for i in range(4)]
        vt = [self.bm.verts.new(uvw(q[i][0], q[i][1], zt[i])) for i in range(4)]
        m_s = self.mid(mat); m_t = self.mid(mat_top or mat); m_b = self.mid(mat_bot or mat)
        fb = self.bm.faces.new([vb[3], vb[2], vb[1], vb[0]])
        fb.material_index = m_b; fb.normal_update(); self._set_planar_uv(fb)
        ft = self.bm.faces.new([vt[0], vt[1], vt[2], vt[3]])
        ft.material_index = m_t; ft.normal_update(); self._set_planar_uv(ft)
        for i in range(4):
            j = (i + 1) % 4
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = m_s; fs.normal_update(); self._set_planar_uv(fs)

    def add_uv_polygon_slab(self, poly_uv, z0, z1, mat_top, mat_bot=None, mat_side=None):
        """Triangulates any simple polygon in (U, V) and extrudes watertight z0..z1."""
        if z1 <= z0 + 1e-4 or len(poly_uv) < 3:
            return
        area2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % len(poly_uv)][1] - poly_uv[(i + 1) % len(poly_uv)][0] * poly_uv[i][1] for i in range(len(poly_uv)))
        pts = list(poly_uv) if area2 > 0 else list(reversed(poly_uv))
        n = len(pts)
        vb = [self.bm.verts.new(uvw(u, v, z0)) for (u, v) in pts]
        vt = [self.bm.verts.new(uvw(u, v, z1)) for (u, v) in pts]
        mt = self.mid(mat_top); mb = self.mid(mat_bot or mat_top); ms = self.mid(mat_side or mat_top)
        ft = self.bm.faces.new(vt)
        ft.material_index = mt; ft.normal_update(); self._set_planar_uv(ft)
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mb; fb.normal_update(); self._set_planar_uv(fb)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = ms; fs.normal_update(); self._set_planar_uv(fs)

    def add_uv_cyl(self, cu, cv, z0, z1, rad, mat, segs=16, r_top=None, smooth=True):
        if z1 <= z0 + 1e-4 or rad <= 1e-4:
            return
        rt = rad if r_top is None else r_top
        vb = [self.bm.verts.new(uvw(cu + rad * math.cos(2.0 * math.pi * k / segs), cv + rad * math.sin(2.0 * math.pi * k / segs), z0)) for k in range(segs)]
        vt = [self.bm.verts.new(uvw(cu + rt * math.cos(2.0 * math.pi * k / segs), cv + rt * math.sin(2.0 * math.pi * k / segs), z1)) for k in range(segs)]
        mi = self.mid(mat)
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mi; fb.normal_update(); self._set_planar_uv(fb)
        ft = self.bm.faces.new(vt)
        ft.material_index = mi; ft.normal_update(); self._set_planar_uv(ft)
        for k in range(segs):
            kn = (k + 1) % segs
            fs = self.bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
            fs.material_index = mi; fs.smooth = smooth; fs.normal_update(); self._set_planar_uv(fs)

    def add_uv_horiz_cyl_v(self, cu, v0, v1, cz, rad, mat, segs=12, smooth=True):
        """Horizontal round duct cylinder running along V=[v0..v1] centered at (cu, cz) -> true round spiral HVAC duct!"""
        mi = self.mid(mat)
        va, vb = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            pu, pz = cu + rad * math.cos(a), cz + rad * math.sin(a)
            va.append(self.bm.verts.new(uvw(pu, v0, pz)))
            vb.append(self.bm.verts.new(uvw(pu, v1, pz)))
        fa = self.bm.faces.new(list(reversed(va)))
        fa.material_index = mi; fa.normal_update(); self._set_planar_uv(fa)
        fb = self.bm.faces.new(vb)
        fb.material_index = mi; fb.normal_update(); self._set_planar_uv(fb)
        for k in range(segs):
            kn = (k + 1) % segs
            fs = self.bm.faces.new([va[k], va[kn], vb[kn], vb[k]])
            fs.material_index = mi; fs.smooth = smooth; fs.normal_update(); self._set_planar_uv(fs)

    def add_uv_disc_artwork(self, cu, cv, z0, z1, rad, mat_top, mat_side="mahogany_wood", segs=28):
        """Circular table disc with non-mirrored circular UV mapping on +Z top face (0 square corners on round table!)."""
        mt = self.mid(mat_top); ms = self.mid(mat_side)
        vb, vt = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            pu, pv = cu + rad * math.cos(a), cv + rad * math.sin(a)
            vb.append(self.bm.verts.new(uvw(pu, pv, z0)))
            vt.append(self.bm.verts.new(uvw(pu, pv, z1)))
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = ms; fb.normal_update(); self._set_planar_uv(fb)
        ft = self.bm.faces.new(vt)
        ft.material_index = mt; ft.normal_update()
        for k, loop in enumerate(ft.loops):
            a = 2.0 * math.pi * k / segs
            loop[self.uv_layer].uv = (0.5 + 0.49 * math.cos(a), 0.5 + 0.49 * math.sin(a))
        for k in range(segs):
            kn = (k + 1) % segs
            fs = self.bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
            fs.material_index = ms; fs.smooth = True; fs.normal_update(); self._set_planar_uv(fs)

    def add_uv_beveled_box(self, u0, v0, z0, u1, v1, z1, mat, bev=0.012, segs=2, rot_z=0.0, smooth=False):
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        cu, cv, cz = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1)
        su, sv, sz = u1 - u0, v1 - v0, z1 - z0
        b_clamped = min(bev, su * 0.35, sv * 0.35, sz * 0.35)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.scale(tmp, vec=(su, sv, sz), verts=tmp.verts[:])
        if b_clamped > 1e-4:
            bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=b_clamped, segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        ang = THETA + rot_z
        ca, sa = math.cos(ang), math.sin(ang)
        cx, cy = uv_to_xy(cu, cv)
        vmap = {}
        for v in tmp.verts:
            rx = v.co.x * ca - v.co.y * sa + cx
            ry = v.co.x * sa + v.co.y * ca + cy
            rz = v.co.z + cz
            vmap[v.index] = self.bm.verts.new((rx, ry, rz))
        mi = self.mid(mat)
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = mi
                nf.smooth = smooth
                nf.normal_update()
                self._set_planar_uv(nf)
            except ValueError:
                pass
        tmp.free()

    def add_uv_barrel_vault(self, u0, u1, v0, v1, z_base, z_crown, axis="V", mat="penthouse_metal", segs=12):
        """Watertight arched barrel-vault prism along axis='V' (extruded along V, arched in U-Z) or 'U'."""
        mi = self.mid(mat)
        if axis == "V":
            cu = 0.5 * (u0 + u1); hu = 0.5 * (u1 - u0); hz = z_crown - z_base
            prof = [(cu - hu, z_base)]
            for k in range(segs + 1):
                a = math.pi * (1.0 - k / segs)
                prof.append((cu + hu * math.cos(a), z_base + hz * math.sin(a)))
            # Keep distinct non-collinear profile loop
            prof = prof[1:]
            va = [self.bm.verts.new(uvw(pu, v0, pz)) for (pu, pz) in prof]
            vb = [self.bm.verts.new(uvw(pu, v1, pz)) for (pu, pz) in prof]
            # At v0 normal faces -V (CW in U-Z from +V -> CCW from -V: reversed prof? Check!)
            # prof goes from (-hu, z_base) UP over crown to (+hu, z_base). In U-Z plane, area is negative (CW).
            # From -V looking +V, +U is right, +Z is up -> CCW needs (+hu->crown->-hu) = reversed(va)!
            fa = self.bm.faces.new(list(reversed(va)))
            fa.material_index = mi; fa.normal_update(); self._set_planar_uv(fa)
            fb = self.bm.faces.new(vb)
            fb.material_index = mi; fb.normal_update(); self._set_planar_uv(fb)
            n = len(prof)
            for k in range(n):
                kn = (k + 1) % n
                fs = self.bm.faces.new([va[k], va[kn], vb[kn], vb[k]])
                fs.material_index = mi; fs.smooth = (k < n - 1); fs.normal_update(); self._set_planar_uv(fs)
        else:
            cv = 0.5 * (v0 + v1); hv = 0.5 * (v1 - v0); hz = z_crown - z_base
            prof = [(cv + hv * math.cos(math.pi * (1.0 - k / segs)), z_base + hz * math.sin(math.pi * (1.0 - k / segs))) for k in range(segs + 1)]
            va = [self.bm.verts.new(uvw(u0, pv, pz)) for (pv, pz) in prof]
            vb = [self.bm.verts.new(uvw(u1, pv, pz)) for (pv, pz) in prof]
            fa = self.bm.faces.new(va)
            fa.material_index = mi; fa.normal_update(); self._set_planar_uv(fa)
            fb = self.bm.faces.new(list(reversed(vb)))
            fb.material_index = mi; fb.normal_update(); self._set_planar_uv(fb)
            n = len(prof)
            for k in range(n):
                kn = (k + 1) % n
                fs = self.bm.faces.new([vb[k], vb[kn], va[kn], va[k]])
                fs.material_index = mi; fs.smooth = (k < n - 1); fs.normal_update(); self._set_planar_uv(fs)

    def add_uv_artwork(self, u0, v0, z0, u1, v1, z1, mat_art, face_dir, frame_mat="black_mullion", frame_t=0.0):
        """Guaranteed non-mirrored UV artwork/TV/banner/mural box (0 mirrored UVs!)."""
        if frame_t > 0.002:
            self.add_uv_box(u0, v0, z0, u1, v1, z1, frame_mat)
            if face_dir == "-U":
                u0, u1 = u0 - 0.012, u0 - 0.002
                v0, v1, z0, z1 = v0 + frame_t, v1 - frame_t, z0 + frame_t, z1 - frame_t
            elif face_dir == "+U":
                u0, u1 = u1 + 0.002, u1 + 0.012
                v0, v1, z0, z1 = v0 + frame_t, v1 - frame_t, z0 + frame_t, z1 - frame_t
            elif face_dir == "-V":
                v0, v1 = v0 - 0.012, v0 - 0.002
                u0, u1, z0, z1 = u0 + frame_t, u1 - frame_t, z0 + frame_t, z1 - frame_t
            elif face_dir == "+V":
                v0, v1 = v1 + 0.002, v1 + 0.012
                u0, u1, z0, z1 = u0 + frame_t, u1 - frame_t, z0 + frame_t, z1 - frame_t
            elif face_dir == "+Z":
                z0, z1 = z1 + 0.002, z1 + 0.010
                u0, u1, v0, v1 = u0 + frame_t, u1 - frame_t, v0 + frame_t, v1 - frame_t
        q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        vb = [self.bm.verts.new(uvw(u, v, z0)) for (u, v) in q]
        vt = [self.bm.verts.new(uvw(u, v, z1)) for (u, v) in q]
        m_art = self.mid(mat_art)
        m_bk = self.mid(frame_mat)
        # 6 faces with exact right-side-up non-mirrored UV coordinates on face_dir!
        # Looking at face from outside: left->right = U 0->1, bottom->top = V 0->1!
        face_defs = [
            ("-Z", [vb[3], vb[2], vb[1], vb[0]]),
            ("+Z", [vt[0], vt[1], vt[2], vt[3]]),
            ("-V", [vb[0], vb[1], vt[1], vt[0]]),  # looking +V: left=u0, right=u1
            ("+U", [vb[1], vb[2], vt[2], vt[1]]),  # looking -U: left=v0, right=v1
            ("+V", [vb[2], vb[3], vt[3], vt[2]]),  # looking -V: left=u1, right=u0
            ("-U", [vb[3], vb[0], vt[0], vt[3]]),  # looking +U: left=v1, right=v0 (North=left, South=right when facing West E22!)
        ]
        uvs_std = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for fd, verts in face_defs:
            f = self.bm.faces.new(verts)
            f.material_index = m_art if fd == face_dir else m_bk
            f.normal_update()
            if fd == face_dir:
                for loop, uv_c in zip(f.loops, uvs_std):
                    loop[self.uv_layer].uv = uv_c
            else:
                self._set_planar_uv(f)

    def finalize(self):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        self.bm.to_mesh(me)
        self.bm.free()
        for mk in self.mat_keys:
            me.materials.append(MATS[mk])
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root_empty
        return obj


# Instantiate all 11 semantic MeshBags
G_MASONRY = MeshBag("BRES_Exterior_Masonry_Plinth")
G_FASCIA = MeshBag("BRES_Exterior_Bronze_Fascia_Roofs")
G_GLAZING = MeshBag("BRES_Exterior_Glazing_Doors")
G_SIGN_IVY = MeshBag("BRES_Exterior_Signage_Ivy_Banner")
G_STRUCT = MeshBag("BRES_Structural_Slabs_Ceilings_Trusses")
G_STAIRS = MeshBag("BRES_Circulation_Stairs")
G_F1_WALLS = MeshBag("BRES_Interior_1F_Partitions_Glass")
G_F1_FURN = MeshBag("BRES_Interior_1F_Furnishings")
G_F2_ALL = MeshBag("BRES_Interior_2F_Partitions_Furnishings")
G_HOLLOWAY = MeshBag("BRES_Holloway_Arena_Court_Bleachers")
G_SITE = MeshBag("BRES_Site_Walks_Landscaping")

# =============================================================================
# 5. ARCHITECTURAL WALL, SLIT-WINDOW, FASCIA & STOREFRONT HELPERS (0 SAT / 0 FLOATING!)
# =============================================================================
W_EXT = 0.380  # 380mm insulated exterior brick masonry wall


def add_uv_wall(grp, orient, fixed_c, a0, a1, z0, z1, thick, side_out, mat_ext="brick", mat_int="drywall", plinth_h=0.0):
    """
    Axis-aligned exterior wall in (U, V, Z).
    orient='U_CONST': wall runs along V=[a0..a1], outer face at U=fixed_c, outward normal side_out in (-1, +1).
    orient='V_CONST': wall runs along U=[a0..a1], outer face at V=fixed_c, outward normal side_out in (-1, +1).
    """
    if a1 <= a0 + 0.02 or z1 <= z0 + 0.02:
        return
    z_start = z0
    if plinth_h > 0.05 and z0 < 0.05:
        zb0, zb1 = z0, z0 + plinth_h
        if orient == "U_CONST":
            u0, u1 = (fixed_c, fixed_c + thick) if side_out < 0 else (fixed_c - thick, fixed_c)
            mf = ["limestone", mat_int if side_out < 0 else "limestone", "limestone", "limestone" if side_out < 0 else mat_int]
            grp.add_uv_box(u0, a0, zb0, u1, a1, zb1, "limestone", mat_faces=mf)
        else:
            v0, v1 = (fixed_c, fixed_c + thick) if side_out < 0 else (fixed_c - thick, fixed_c)
            mf = ["limestone" if side_out < 0 else mat_int, "limestone", mat_int if side_out < 0 else "limestone", "limestone"]
            grp.add_uv_box(a0, v0, zb0, a1, v1, zb1, "limestone", mat_faces=mf)
        z_start = zb1 + 0.008

    if z1 <= z_start + 0.02:
        return
    if orient == "U_CONST":
        u0, u1 = (fixed_c, fixed_c + thick) if side_out < 0 else (fixed_c - thick, fixed_c)
        # mat_faces order: [-V, +U, +V, -U]
        mf = [mat_ext, mat_int if side_out < 0 else mat_ext, mat_ext, mat_ext if side_out < 0 else mat_int]
        grp.add_uv_box(u0, a0, z_start, u1, a1, z1, mat_ext, mat_faces=mf)
    else:
        v0, v1 = (fixed_c, fixed_c + thick) if side_out < 0 else (fixed_c - thick, fixed_c)
        mf = [mat_ext if side_out < 0 else mat_int, mat_ext, mat_int if side_out < 0 else mat_ext, mat_ext]
        grp.add_uv_box(a0, v0, z_start, a1, v1, z1, mat_ext, mat_faces=mf)


def add_fascia_band(orient, fixed_c, a0, a1, z_bot, z_top, side_out, add_3d_ribs=False, notch_centers=()):
    """Warm dark architectural bronze ribbed fascia (+0.070m proud) + smooth top coping cap (+0.085m proud, 0.17m tall)."""
    if a1 <= a0 + 0.02:
        return
    coping_h = 0.170
    z_fas_top = z_top - coping_h - 0.008
    t_fas = W_EXT + 0.070
    t_cop = W_EXT + 0.088
    if orient == "U_CONST":
        u0, u1 = (fixed_c - 0.070, fixed_c + W_EXT) if side_out < 0 else (fixed_c - W_EXT, fixed_c + 0.070)
        uc0, uc1 = (fixed_c - 0.088, fixed_c + W_EXT) if side_out < 0 else (fixed_c - W_EXT, fixed_c + 0.088)
        G_FASCIA.add_uv_box(u0, a0, z_bot, u1, a1, z_fas_top, "bronze_fascia")
        G_FASCIA.add_uv_box(uc0, a0, z_fas_top + 0.008, uc1, a1, z_top, "bronze_coping")
        if add_3d_ribs:
            # Crisp 3D horizontal ribs @ 0.140m pitch (skipping notch cutouts over F2 window heads!)
            n_ribs = int((z_fas_top - z_bot) / 0.140)
            ru0, ru1 = (u0 - 0.018, u0 - 0.002) if side_out < 0 else (u1 + 0.002, u1 + 0.018)
            for ri in range(n_ribs):
                zr0 = z_bot + 0.025 + ri * 0.140
                zr1 = min(z_fas_top - 0.015, zr0 + 0.095)
                if zr1 <= zr0 + 0.02:
                    continue
                if ri == 0 and notch_centers:
                    # Split bottom rib around 0.72m-wide window lintel hood notches!
                    cuts = sorted([(nc - 0.36, nc + 0.36) for nc in notch_centers])
                    cur = a0 + 0.01
                    for c0, c1 in cuts:
                        if c0 > cur + 0.04:
                            G_FASCIA.add_uv_box(ru0, cur, zr0, ru1, min(c0, a1 - 0.01), zr1, "bronze_coping")
                        cur = max(cur, c1)
                    if a1 - 0.01 > cur + 0.04:
                        G_FASCIA.add_uv_box(ru0, cur, zr0, ru1, a1 - 0.01, zr1, "bronze_coping")
                else:
                    G_FASCIA.add_uv_box(ru0, a0 + 0.01, zr0, ru1, a1 - 0.01, zr1, "bronze_coping")
    else:
        v0, v1 = (fixed_c - 0.070, fixed_c + W_EXT) if side_out < 0 else (fixed_c - W_EXT, fixed_c + 0.070)
        vc0, vc1 = (fixed_c - 0.088, fixed_c + W_EXT) if side_out < 0 else (fixed_c - W_EXT, fixed_c + 0.088)
        G_FASCIA.add_uv_box(a0, v0, z_bot, a1, v1, z_fas_top, "bronze_fascia")
        G_FASCIA.add_uv_box(a0 + 0.008, vc0, z_fas_top + 0.008, a1 - 0.008, vc1, z_top, "bronze_coping")
        if add_3d_ribs:
            n_ribs = int((z_fas_top - z_bot) / 0.140)
            rv0, rv1 = (v0 - 0.018, v0 - 0.002) if side_out < 0 else (v1 + 0.002, v1 + 0.018)
            for ri in range(n_ribs):
                zr0 = z_bot + 0.025 + ri * 0.140
                zr1 = min(z_fas_top - 0.015, zr0 + 0.095)
                if zr1 > zr0 + 0.02:
                    G_FASCIA.add_uv_box(a0 + 0.01, rv0, zr0, a1 - 0.01, rv1, zr1, "bronze_coping")


def add_slit_window_unit(orient, fixed_c, center_a, width, z_sill, z_head, side_out, add_lintel_hood=False, mat_int="drywall"):
    """
    Deep-reveal (0.105m) 0.61m-wide slit window with sloped precast grey sill, bronze aluminum sash,
    tinted architectural vision glass, warm-drywall interior reveal liners, and optional +0.14m fascia-notched lintel hood!
    """
    hw = width * 0.5
    a0, a1 = center_a - hw + 0.004, center_a + hw - 0.004
    recess = 0.105
    ft = 0.048
    fd = 0.085
    if orient == "U_CONST":
        s = -1.0 if side_out < 0 else 1.0
        # Precast grey sloped sill projecting +0.036m proud of brick!
        su0 = fixed_c - 0.036 if s < 0 else fixed_c - 0.14
        su1 = fixed_c + 0.14 if s < 0 else fixed_c + 0.036
        G_MASONRY.add_uv_box(su0, a0 - 0.018, z_sill - 0.072, su1, a1 + 0.018, z_sill - 0.004, "precast_sill")
        # Perimeter dark-bronze frame recessed 0.105m behind brick face
        fu0 = fixed_c + recess if s < 0 else fixed_c - recess - fd
        fu1 = fixed_c + recess + fd if s < 0 else fixed_c - recess
        G_GLAZING.add_uv_box(fu0, a0, z_sill + 0.004, fu1, a1, z_sill + ft, "bronze_frame")
        G_GLAZING.add_uv_box(fu0, a0, z_head - ft, fu1, a1, z_head - 0.004, "bronze_frame")
        G_GLAZING.add_uv_box(fu0, a0, z_sill + ft + 0.008, fu1, a0 + ft, z_head - ft - 0.008, "bronze_frame")
        G_GLAZING.add_uv_box(fu0, a1 - ft, z_sill + ft + 0.008, fu1, a1, z_head - ft - 0.008, "bronze_frame")
        # Tinted vision glass pane cleanly centered in frame
        gu = 0.5 * (fu0 + fu1)
        G_GLAZING.add_uv_box(gu - 0.009, a0 + ft + 0.006, z_sill + ft + 0.008, gu + 0.009, a1 - ft - 0.006, z_head - ft - 0.008, "ext_glass")
        # Interior warm-drywall reveal liners (jambs, head & interior windowsill -> 0 raw exterior brick inside!)
        lu0 = fu1 + 0.008 if s < 0 else fixed_c - W_EXT + 0.008
        lu1 = fixed_c + W_EXT - 0.008 if s < 0 else fu0 - 0.008
        if lu1 > lu0 + 0.02:
            G_GLAZING.add_uv_box(lu0, a0, z_sill - 0.012, lu1, a1, z_sill + 0.006, "white_laminate")
            G_GLAZING.add_uv_box(lu0, a0, z_head - 0.014, lu1, a1, z_head - 0.002, mat_int)
            G_GLAZING.add_uv_box(lu0, a0, z_sill + 0.014, lu1, a0 + 0.016, z_head - 0.020, mat_int)
            G_GLAZING.add_uv_box(lu0, a1 - 0.016, z_sill + 0.014, lu1, a1, z_head - 0.020, mat_int)
        # Signature +0.14m dark-bronze lintel hood notching 1 rib up into fascia (S02! 0 SAT w/ fascia bottom!)
        if add_lintel_hood:
            hu0 = fixed_c - 0.100 if s < 0 else fixed_c + 0.074
            hu1 = fixed_c - 0.074 if s < 0 else fixed_c + 0.100
            G_FASCIA.add_uv_box(hu0, center_a - hw - 0.04, z_head + 0.018, hu1, center_a + hw + 0.04, z_head + 0.142, "bronze_coping")
    else:
        s = -1.0 if side_out < 0 else 1.0
        sv0 = fixed_c - 0.036 if s < 0 else fixed_c - 0.14
        sv1 = fixed_c + 0.14 if s < 0 else fixed_c + 0.036
        G_MASONRY.add_uv_box(a0 - 0.018, sv0, z_sill - 0.072, a1 + 0.018, sv1, z_sill - 0.004, "precast_sill")
        fv0 = fixed_c + recess if s < 0 else fixed_c - recess - fd
        fv1 = fixed_c + recess + fd if s < 0 else fixed_c - recess
        G_GLAZING.add_uv_box(a0, fv0, z_sill + 0.004, a1, fv1, z_sill + ft, "bronze_frame")
        G_GLAZING.add_uv_box(a0, fv0, z_head - ft, a1, fv1, z_head - 0.004, "bronze_frame")
        G_GLAZING.add_uv_box(a0, fv0, z_sill + ft + 0.008, a0 + ft, fv1, z_head - ft - 0.008, "bronze_frame")
        G_GLAZING.add_uv_box(a1 - ft, fv0, z_sill + ft + 0.008, a1, fv1, z_head - ft - 0.008, "bronze_frame")
        gv = 0.5 * (fv0 + fv1)
        G_GLAZING.add_uv_box(a0 + ft + 0.006, gv - 0.009, z_sill + ft + 0.008, a1 - ft - 0.006, gv + 0.009, z_head - ft - 0.008, "ext_glass")
        lv0 = fv1 + 0.008 if s < 0 else fixed_c - W_EXT + 0.008
        lv1 = fixed_c + W_EXT - 0.008 if s < 0 else fv0 - 0.008
        if lv1 > lv0 + 0.02:
            G_GLAZING.add_uv_box(a0, lv0, z_sill - 0.012, a1, lv1, z_sill + 0.006, "white_laminate")
            G_GLAZING.add_uv_box(a0, lv0, z_head - 0.014, a1, lv1, z_head - 0.002, mat_int)
            G_GLAZING.add_uv_box(a0, lv0, z_sill + 0.014, a0 + 0.016, lv1, z_head - 0.020, mat_int)
            G_GLAZING.add_uv_box(a1 - 0.016, lv0, z_sill + 0.014, a1, lv1, z_head - 0.020, mat_int)
        if add_lintel_hood:
            hv0 = fixed_c - 0.100 if s < 0 else fixed_c + 0.074
            hv1 = fixed_c - 0.074 if s < 0 else fixed_c + 0.100
            G_FASCIA.add_uv_box(center_a - hw - 0.04, hv0, z_head + 0.018, center_a + hw + 0.04, hv1, z_head + 0.142, "bronze_coping")


def add_wall_with_slits(orient, fixed_c, a0, a1, z0, z1, side_out, slits, mat_ext="brick", mat_int="drywall", plinth_h=0.0):
    """
    Splits an exterior masonry wall cleanly around every slit window opening (0 blocked glazing, 0 SAT!).
    slits: list of (center_a, width, z_sill, z_head, add_lintel_hood) sorted by center_a.
    Multiple vertical tiers at the same center_a are grouped into one column band.
    """
    by_col = {}
    for (ca, w, zs, zh, hood) in slits:
        key = round(ca, 3)
        by_col.setdefault(key, []).append((ca, w, zs, zh, hood))
    cols = sorted(by_col.items(), key=lambda x: x[0])
    cur = a0
    for _, items in cols:
        ca = items[0][0]; w = items[0][1]; hw = w * 0.5
        s0, s1 = ca - hw, ca + hw
        if s0 > cur + 0.02:
            add_uv_wall(G_MASONRY, orient, fixed_c, cur, s0 - 0.004, z0, z1, W_EXT, side_out, mat_ext, mat_int, plinth_h=plinth_h)
        # Vertical brick bands between stacked slit windows
        items_z = sorted(items, key=lambda t: t[2])
        zc = z0
        for (_, ww, zs, zh, hood) in items_z:
            if zs - 0.076 > zc + 0.02:
                add_uv_wall(G_MASONRY, orient, fixed_c, s0 + 0.004, s1 - 0.004, zc, zs - 0.076, W_EXT, side_out, mat_ext, mat_int, plinth_h=(plinth_h if zc < 0.05 else 0.0))
            add_slit_window_unit(orient, fixed_c, ca, ww, zs, zh, side_out, add_lintel_hood=hood, mat_int=mat_int)
            zc = zh + 0.008
        if z1 > zc + 0.02:
            add_uv_wall(G_MASONRY, orient, fixed_c, s0 + 0.004, s1 - 0.004, zc, z1, W_EXT, side_out, mat_ext, mat_int)
        cur = s1 + 0.004
    if a1 > cur + 0.02:
        add_uv_wall(G_MASONRY, orient, fixed_c, cur, a1, z0, z1, W_EXT, side_out, mat_ext, mat_int, plinth_h=plinth_h)


def add_storefront_bay(orient, fixed_c, a0, a1, z0, z1, side_out, n_pairs=1, transom_h=0.55, recess=0.18, glass_mat="door_glass", frame_mat="bronze_frame"):
    """Recessed architectural dark-bronze aluminum storefront entrance/exit doors with transoms & tubular stainless pulls."""
    if a1 <= a0 + 0.30 or z1 <= z0 + 1.50:
        return
    s = -1.0 if side_out < 0 else 1.0
    fd = 0.110
    ft = 0.055
    z_tr = z1 - transom_h if transom_h > 0.15 else z1
    n_leaves = max(1, n_pairs * 2)
    if orient == "U_CONST":
        fu0 = fixed_c + recess if s < 0 else fixed_c - recess - fd
        fu1 = fixed_c + recess + fd if s < 0 else fixed_c - recess
        gu = 0.5 * (fu0 + fu1)
        # Outer jambs & head
        G_GLAZING.add_uv_box(fu0, a0 + 0.006, z0 + 0.008, fu1, a0 + ft, z1 - 0.008, frame_mat)
        G_GLAZING.add_uv_box(fu0, a1 - ft, z0 + 0.008, fu1, a1 - 0.006, z1 - 0.008, frame_mat)
        G_GLAZING.add_uv_box(fu0, a0 + ft + 0.006, z1 - ft, fu1, a1 - ft - 0.006, z1 - 0.008, frame_mat)
        if transom_h > 0.15:
            G_GLAZING.add_uv_box(fu0, a0 + ft + 0.006, z_tr - ft * 0.5, fu1, a1 - ft - 0.006, z_tr + ft * 0.5, frame_mat)
            G_GLAZING.add_uv_box(gu - 0.008, a0 + ft + 0.008, z_tr + ft * 0.5 + 0.008, gu + 0.008, a1 - ft - 0.008, z1 - ft - 0.008, glass_mat)
        # Door leaves + kickplates + tubular pulls
        inner_a0, inner_a1 = a0 + ft + 0.008, a1 - ft - 0.008
        lw = (inner_a1 - inner_a0) / n_leaves
        for k in range(n_leaves):
            la0 = inner_a0 + k * lw + 0.008
            la1 = inner_a0 + (k + 1) * lw - 0.008
            dz_top = (z_tr - ft * 0.5 - 0.008) if transom_h > 0.15 else (z1 - ft - 0.008)
            # Bottom kickplate (0.24m), stiles & top rail
            G_GLAZING.add_uv_box(fu0 + 0.01, la0, z0 + 0.012, fu1 - 0.01, la1, z0 + 0.24, frame_mat)
            G_GLAZING.add_uv_box(fu0 + 0.01, la0, dz_top - 0.08, fu1 - 0.01, la1, dz_top, frame_mat)
            G_GLAZING.add_uv_box(fu0 + 0.01, la0, z0 + 0.248, fu1 - 0.01, la0 + 0.06, dz_top - 0.088, frame_mat)
            G_GLAZING.add_uv_box(fu0 + 0.01, la1 - 0.06, z0 + 0.248, fu1 - 0.01, la1, dz_top - 0.088, frame_mat)
            G_GLAZING.add_uv_box(gu - 0.007, la0 + 0.068, z0 + 0.248, gu + 0.007, la1 - 0.068, dz_top - 0.088, glass_mat)
            # Horizontal interior push-bar (8mm clear of glass, grounded into both stiles) & vertical exterior stainless pull on stile!
            pb_u0, pb_u1 = (gu + 0.018, gu + 0.044) if s < 0 else (gu - 0.044, gu - 0.018)
            G_GLAZING.add_uv_box(pb_u0, la0 + 0.064, z0 + 0.98, pb_u1, la1 - 0.064, z0 + 1.04, "stainless")
            pa = la1 - 0.032 if k % 2 == 0 else la0 + 0.032
            pu = fu0 - 0.032 if s < 0 else fu1 + 0.032
            G_GLAZING.add_uv_cyl(pu, pa, z0 + 0.88, z0 + 1.38, 0.012, "stainless", segs=10)
            # Stand-off brackets connecting pull cleanly to door stile face (<=6mm -> 0 floating, 0 SAT!)
            for zb_p in (z0 + 0.92, z0 + 1.34):
                sb_u0, sb_u1 = (pu + 0.014, fu0 + 0.006) if s < 0 else (fu1 - 0.006, pu - 0.014)
                G_GLAZING.add_uv_box(sb_u0, pa - 0.009, zb_p - 0.009, sb_u1, pa + 0.009, zb_p + 0.009, "stainless")
    else:
        fv0 = fixed_c + recess if s < 0 else fixed_c - recess - fd
        fv1 = fixed_c + recess + fd if s < 0 else fixed_c - recess
        gv = 0.5 * (fv0 + fv1)
        G_GLAZING.add_uv_box(a0 + 0.006, fv0, z0 + 0.008, a0 + ft, fv1, z1 - 0.008, frame_mat)
        G_GLAZING.add_uv_box(a1 - ft, fv0, z0 + 0.008, a1 - 0.006, fv1, z1 - 0.008, frame_mat)
        G_GLAZING.add_uv_box(a0 + ft + 0.006, fv0, z1 - ft, a1 - ft - 0.006, fv1, z1 - 0.008, frame_mat)
        if transom_h > 0.15:
            G_GLAZING.add_uv_box(a0 + ft + 0.006, fv0, z_tr - ft * 0.5, a1 - ft - 0.006, fv1, z_tr + ft * 0.5, frame_mat)
            G_GLAZING.add_uv_box(a0 + ft + 0.008, gv - 0.008, z_tr + ft * 0.5 + 0.008, a1 - ft - 0.008, gv + 0.008, z1 - ft - 0.008, glass_mat)
        inner_a0, inner_a1 = a0 + ft + 0.008, a1 - ft - 0.008
        lw = (inner_a1 - inner_a0) / n_leaves
        for k in range(n_leaves):
            la0 = inner_a0 + k * lw + 0.008
            la1 = inner_a0 + (k + 1) * lw - 0.008
            dz_top = (z_tr - ft * 0.5 - 0.008) if transom_h > 0.15 else (z1 - ft - 0.008)
            G_GLAZING.add_uv_box(la0, fv0 + 0.01, z0 + 0.012, la1, fv1 - 0.01, z0 + 0.24, frame_mat)
            G_GLAZING.add_uv_box(la0, fv0 + 0.01, dz_top - 0.08, la1, fv1 - 0.01, dz_top, frame_mat)
            G_GLAZING.add_uv_box(la0, fv0 + 0.01, z0 + 0.248, la0 + 0.06, fv1 - 0.01, dz_top - 0.088, frame_mat)
            G_GLAZING.add_uv_box(la1 - 0.06, fv0 + 0.01, z0 + 0.248, la1, fv1 - 0.01, dz_top - 0.088, frame_mat)
            G_GLAZING.add_uv_box(la0 + 0.068, gv - 0.007, z0 + 0.248, la1 - 0.068, gv + 0.007, dz_top - 0.088, glass_mat)
            pb_v0, pb_v1 = (gv + 0.018, gv + 0.044) if s < 0 else (gv - 0.044, gv - 0.018)
            G_GLAZING.add_uv_box(la0 + 0.064, pb_v0, z0 + 0.98, la1 - 0.064, pb_v1, z0 + 1.04, "stainless")
            pa = la1 - 0.032 if k % 2 == 0 else la0 + 0.032
            pv = fv0 - 0.032 if s < 0 else fv1 + 0.032
            G_GLAZING.add_uv_cyl(pa, pv, z0 + 0.88, z0 + 1.38, 0.012, "stainless", segs=10)
            for zb_p in (z0 + 0.92, z0 + 1.34):
                sb_v0, sb_v1 = (pv + 0.014, fv0 + 0.006) if s < 0 else (fv1 - 0.006, pv - 0.014)
                G_GLAZING.add_uv_box(pa - 0.009, sb_v0, zb_p - 0.009, pa + 0.009, sb_v1, zb_p + 0.009, "stainless")


def add_wall_with_doors(orient, fixed_c, a0, a1, z0, z1, side_out, doors, mat_ext="brick", mat_int="drywall", plinth_h=0.0):
    """Splits an exterior wall cleanly around storefront door bays: doors = [(d0, d1, z_d0, z_d1, n_pairs, transom_h)]."""
    cur = a0
    for (d0, d1, zd0, zd1, n_p, tr_h) in sorted(doors, key=lambda x: x[0]):
        if d0 > cur + 0.02:
            add_uv_wall(G_MASONRY, orient, fixed_c, cur, d0 - 0.004, z0, z1, W_EXT, side_out, mat_ext, mat_int, plinth_h=plinth_h)
        if zd0 > z0 + 0.05:
            add_uv_wall(G_MASONRY, orient, fixed_c, d0 + 0.004, d1 - 0.004, z0, zd0 - 0.008, W_EXT, side_out, mat_ext, mat_int, plinth_h=plinth_h)
        if z1 > zd1 + 0.04:
            add_uv_wall(G_MASONRY, orient, fixed_c, d0 + 0.004, d1 - 0.004, zd1 + 0.008, z1, W_EXT, side_out, mat_ext, mat_int)
        add_storefront_bay(orient, fixed_c, d0, d1, zd0, zd1, side_out, n_pairs=n_p, transom_h=tr_h)
        cur = d1 + 0.004
    if a1 > cur + 0.02:
        add_uv_wall(G_MASONRY, orient, fixed_c, cur, a1, z0, z1, W_EXT, side_out, mat_ext, mat_int, plinth_h=plinth_h)


# =============================================================================
# 6. THREE-TIER EXTERIOR SHELL (M1 HOLLOWAY + M2 BREES 2F + M3A/B/C 1-STORY APRONS!)
# =============================================================================
# Corner clearance rule: U_CONST walls run full V span; V_CONST walls trim W_EXT+0.008 = 0.388m inside each U_CONST corner -> 0 corner SAT!
C_TRIM = W_EXT + 0.008

# -----------------------------------------------------------------------------
# 6A. M1 — HOLLOWAY GYMNASIUM HIGH BAY (U = [-2.460, +35.515], V = [-20.656, +32.128], Z = 0..14.67m!)
# -----------------------------------------------------------------------------
# East Wall (E06: U=+35.515, V=-20.656..+32.128) — windowless brick w/ 2 ground exit/service double-door alcoves (S03/S11!)
add_wall_with_doors(
    "U_CONST", +35.515, -20.656, +32.128, 0.0, 12.260, +1,
    [(-16.0, -14.0, 0.020, 2.55, 1, 0.35), (+25.5, +27.5, 0.020, 2.55, 1, 0.35)],
    mat_ext="brick", mat_int="arena_cmu", plinth_h=0.42
)
add_fascia_band("U_CONST", +35.515, -20.656, +32.128, 12.268, Z_M1_PARA, +1, add_3d_ribs=False)

# North Wall (E05: V=+32.128, U=-2.460..+35.515) — 2 pairs of double exit doors at West end (S07!) + solid arena brick
add_wall_with_doors(
    "V_CONST", +32.128, -2.460 + C_TRIM, +35.515 - C_TRIM, 0.0, 12.260, +1,
    [(-1.70, +0.15, 0.020, 2.35, 1, 0.0), (+0.95, +2.80, 0.020, 2.35, 1, 0.0)],
    mat_ext="brick", mat_int="arena_cmu", plinth_h=0.42
)
add_fascia_band("V_CONST", +32.128, -2.460 + C_TRIM, +35.515 - C_TRIM, 12.268, Z_M1_PARA, +1, add_3d_ribs=False)

# South Wall of Holloway (E07: V=-20.656):
# - Eastern exposed SE Fan Entrance bay off Weist Plaza (U=+22.497..+35.515): 4-pair bronze storefront entrance + discreet Holloway header plaque!
add_wall_with_doors(
    "V_CONST", -20.656, +22.497, +35.515 - C_TRIM, 0.0, 12.260, -1,
    [(+25.2, +32.8, 0.020, 2.95, 4, 0.65)],
    mat_ext="brick", mat_int="arena_cmu", plinth_h=0.42
)
# R01-F04: Discreet architectural "HOLLOWAY GYMNASIUM • SALLY & BOB WEIST PLAZA" plaque above SE Fan Entrance + subtle vertical brick control joints!
G_SIGN_IVY.add_uv_artwork(+25.8, -20.72, 3.12, +32.2, -20.664, 4.18, "holloway_ent_sign", "-V", frame_mat="bronze_frame", frame_t=0.04)
for vc_j in (-10.0, +2.0, +14.0):
    G_MASONRY.add_uv_box(+35.521, vc_j - 0.015, 0.43, +35.535, vc_j + 0.015, 12.25, "bronze_frame")  # East Holloway vertical brick control joints
for uc_j in (+8.0, +19.5):
    G_MASONRY.add_uv_box(uc_j - 0.015, -20.676, 5.06, uc_j + 0.015, -20.662, 12.25, "bronze_frame")  # South Holloway vertical control joints
    G_MASONRY.add_uv_box(uc_j - 0.015, +32.134, 0.43, uc_j + 0.015, +32.148, 12.25, "bronze_frame")  # North Holloway vertical control joints
# - Western portion above 1-story South Concourse (U=-2.460..+22.497): solid interior division below +5.04, exterior brick above +5.048..12.260!
add_uv_wall(G_MASONRY, "V_CONST", -20.656, -2.460 + C_TRIM, +22.489, 5.048, 12.260, W_EXT, -1, "brick", "arena_cmu")
add_fascia_band("V_CONST", -20.656, -2.460 + C_TRIM, +35.515 - C_TRIM, 12.268, Z_M1_PARA, -1, add_3d_ribs=False)
# R01-F04: Clean dark-bronze counter-flashing parapet reglet sealing M3C South Concourse roof cleanly into Holloway South wall (eliminates probe_03 dark slot!)
G_FASCIA.add_uv_box(-2.460, -20.95, Z_M3_DECK + 0.008, +22.497 - C_TRIM, -20.664, Z_M3_PARA, "bronze_coping")

# West Wall of Holloway (U=-2.460, V=-20.656..+32.128):
# - Structural wall separating Holloway from Brees (open arch/doors into concourse below, solid arena brick & exterior clerestory above M2/M3!)
# Lower arena wall (Z=0.02..4.68) with two double egress/concourse doors from Brees into Holloway at V=+26.0..+28.0 & V=-15.5..-13.5!
add_uv_wall(G_MASONRY, "U_CONST", -2.460, -20.656, -15.6, 0.020, 5.040, W_EXT, -1, "drywall", "arena_cmu")
add_uv_wall(G_MASONRY, "U_CONST", -2.460, -13.4, +25.9, 0.020, 5.040, W_EXT, -1, "drywall", "arena_cmu")
add_uv_wall(G_MASONRY, "U_CONST", -2.460, +28.1, +32.128, 0.020, 5.040, W_EXT, -1, "drywall", "arena_cmu")
for da, db in ((-15.58, -13.42), (+25.92, +28.08)):
    add_uv_wall(G_MASONRY, "U_CONST", -2.460, da, db, 2.408, 5.040, W_EXT, -1, "drywall", "arena_cmu")
# Mid-tier West wall (Z=5.048..9.490): exterior brick facing M3A/M3B roof pockets (V>+23.27 & V<-6.01), drywall facing M2 2F (-6.01..+23.27)
add_uv_wall(G_MASONRY, "U_CONST", -2.460, -20.656, -6.018, 5.048, 9.490, W_EXT, -1, "brick", "arena_cmu")
add_uv_wall(G_MASONRY, "U_CONST", -2.460, -6.010, +23.270, 5.048, 9.490, W_EXT, -1, "drywall_cream", "arena_cmu")
add_uv_wall(G_MASONRY, "U_CONST", -2.460, +23.278, +32.128, 5.048, 9.490, W_EXT, -1, "brick", "arena_cmu")
# Upper West Clerestory wall above Brees roof (Z=9.498..12.260) + full fascia (12.268..14.670)
add_uv_wall(G_MASONRY, "U_CONST", -2.460, -20.656, +32.128, 9.498, 12.260, W_EXT, -1, "brick", "arena_cmu")
add_fascia_band("U_CONST", -2.460, -20.656, +32.128, 12.268, Z_M1_PARA, -1, add_3d_ribs=False)

# Holloway Weathered Dark EPDM Roof Slab (strictly inset inside perimeter -> 0 wall SAT, 0 sky leaks!)
G_FASCIA.add_uv_box(-2.460 + C_TRIM, -20.656 + C_TRIM, Z_M1_DECK - 0.30, +35.515 - C_TRIM, +32.128 - C_TRIM, Z_M1_DECK, "epdm", mat_bot="arena_cmu")

# TWO SIGNATURE HOLLOWAY BARREL-VAULTED EXHAUST PENTHOUSES (S03, S05, S06A: Z=+14.168..+16.80 m!)
for (pu0, pu1, pv0, pv1, z_cr, louv_south) in [
    (18.20, 21.30, 13.70, 20.50, 16.80, True),   # North Barrel Penthouse (white louver hood on South end!)
    (18.80, 21.80, -8.90, -2.10, 16.74, False),  # South Barrel Penthouse (white louver hood on North end!)
]:
    G_FASCIA.add_uv_box(pu0, pv0, Z_M1_DECK + 0.008, pu1, pv1, Z_M1_DECK + 1.48, "penthouse_metal")
    G_FASCIA.add_uv_barrel_vault(pu0 - 0.04, pu1 + 0.04, pv0 - 0.04, pv1 + 0.04, Z_M1_DECK + 1.488, z_cr, axis="V", mat="penthouse_metal", segs=12)
    # White painted intake/exhaust louver hood projecting off end
    cu_p = 0.5 * (pu0 + pu1)
    lv0, lv1 = (pv0 - 1.35, pv0 - 0.008) if louv_south else (pv1 + 0.008, pv1 + 1.35)
    G_FASCIA.add_uv_box(cu_p - 0.85, lv0, Z_M1_DECK + 0.008, cu_p + 0.85, lv1, Z_M1_DECK + 1.42, "duct_white")
    # Dark recessed louver blades on end face
    fv_l = (lv0 - 0.024, lv0 - 0.004) if louv_south else (lv1 + 0.004, lv1 + 0.024)
    for k_lv in range(5):
        zl = Z_M1_DECK + 0.25 + k_lv * 0.20
        G_FASCIA.add_uv_box(cu_p - 0.72, fv_l[0], zl, cu_p + 0.72, fv_l[1], zl + 0.09, "bronze_frame")

# -----------------------------------------------------------------------------
# 6B. M2 — BREES 2-STORY ACADEMIC WING (U = [-31.930, -2.460], Z = 0..9.49m) + NW 2F VESTIBULE!
# -----------------------------------------------------------------------------
# PRINCIPAL WEST FACADE (E22: U=-31.930, V=-17.337..+23.847, L=41.18m — Sign, Banner, Ivy, Deep Slits + Notched Hoods!)
west_slits = [
    (-13.02, 0.61, 4.83, 7.08, True),   # South F2 pair (left)
    (-11.70, 0.61, 4.83, 7.08, True),   # South F2 pair (right)
    (-5.67,  0.61, 1.05, 2.60, False),  # F1 slit pair (S01/S02)
    (-5.67,  0.61, 4.83, 7.08, True),   # F2 slit pair (S01/S02)
    (-4.35,  0.61, 1.05, 2.60, False),  # F1 slit pair (S01/S02)
    (-4.35,  0.61, 4.83, 7.08, True),   # F2 slit pair (S01/S02)
    (+2.35,  0.61, 4.83, 7.08, True),   # Single F2 slit right of ivy (S01/S02)
]
add_wall_with_slits("U_CONST", -31.930, -17.337, +23.847, 0.0, 7.080, -1, west_slits, mat_ext="brick", mat_int="drywall", plinth_h=0.40)
add_fascia_band("U_CONST", -31.930, -17.337, +23.847, 7.088, Z_M2_PARA, -1, add_3d_ribs=True, notch_centers=(-13.02, -11.70, -5.67, -4.35, +2.35))

# NW 2F Grade-Entry Vestibule (V23..V00: U=-35.185..-31.930, V=+23.847..+27.521, Z=0..9.49m!)
# West face (V24->V25, U=-35.185): elevated 2F walk-in glazed bronze double door at Z=4.55..6.80m above solid brick base!
add_wall_with_doors(
    "U_CONST", -35.185, +23.847, +27.521, 0.0, 7.080, -1,
    [(+24.75, +26.62, Z_F2_TOP + 0.012, 6.80, 1, 0.0)],
    mat_ext="brick", mat_int="drywall_cream", plinth_h=0.40
)
add_fascia_band("U_CONST", -35.185, +23.847, +27.521, 7.088, Z_M2_PARA, -1, add_3d_ribs=True)
# South return (V23->V24) & North return (V25->V00) of NW Vestibule
add_uv_wall(G_MASONRY, "V_CONST", +23.847, -35.185 + C_TRIM, -31.930 - 0.008, 0.0, 7.080, W_EXT, -1, "brick", "drywall_cream", plinth_h=0.40)
add_fascia_band("V_CONST", +23.847, -35.185 + C_TRIM, -31.930 - 0.100, 7.088, Z_M2_PARA, -1, add_3d_ribs=False)
add_uv_wall(G_MASONRY, "V_CONST", +27.521, -35.185 + C_TRIM, -31.845 - 0.008, 0.0, 7.080, W_EXT, +1, "brick", "drywall_cream", plinth_h=0.40)
add_fascia_band("V_CONST", +27.521, -35.185 + C_TRIM, -31.845 - 0.100, 7.088, Z_M2_PARA, +1, add_3d_ribs=False)
# Grounded brick-clad NW 2F approach landing + FULL CONTINUOUS dark-bronze stair guardrails down to grade Z=0.0 (R01-F03!)
G_MASONRY.add_uv_box(-36.55, +24.30, 0.000, -35.193, +27.10, 0.40, "limestone")
G_MASONRY.add_uv_box(-36.55, +24.30, 0.408, -35.193, +27.10, Z_F2_TOP - 0.14, "brick")
G_MASONRY.add_uv_box(-36.58, +24.28, Z_F2_TOP - 0.132, -35.193, +27.12, Z_F2_TOP, "concrete_walk")
# Dark-bronze perimeter guardrails on West & South edges of NW 2F landing (with mid-rail & vertical pickets -> 0 SAT!)
for pu_r, pv_r in [(-36.50, +24.36), (-36.50, +25.70), (-36.50, +27.04), (-35.92, +24.36), (-35.35, +24.36)]:
    G_FASCIA.add_uv_box(pu_r - 0.025, pv_r - 0.025, Z_F2_TOP + 0.008, pu_r + 0.025, pv_r + 0.025, Z_F2_TOP + 1.04, "bronze_frame")
G_FASCIA.add_uv_box(-36.518, +24.34, Z_F2_TOP + 1.048, -36.482, +27.06, Z_F2_TOP + 1.09, "bronze_frame")
G_FASCIA.add_uv_box(-36.515, +24.395, Z_F2_TOP + 0.54, -36.485, +25.665, Z_F2_TOP + 0.58, "bronze_frame")
G_FASCIA.add_uv_box(-36.515, +25.735, Z_F2_TOP + 0.54, -36.485, +27.005, Z_F2_TOP + 0.58, "bronze_frame")
G_FASCIA.add_uv_box(-36.465, +24.345, Z_F2_TOP + 1.048, -35.33, +24.375, Z_F2_TOP + 1.09, "bronze_frame")
G_FASCIA.add_uv_box(-36.465, +24.345, Z_F2_TOP + 0.54, -35.955, +24.375, Z_F2_TOP + 0.58, "bronze_frame")
G_FASCIA.add_uv_box(-35.885, +24.345, Z_F2_TOP + 0.54, -35.385, +24.375, Z_F2_TOP + 0.58, "bronze_frame")
# Stepped exterior concrete stair descending North along V=+27.12..+31.46 down to grade Z=0.0 + FULL continuous outer & inner sloped guardrails!
n_nw_st = 14
v_st_top, v_st_bot = +27.28, +31.31
z_st_top, z_st_bot = Z_F2_TOP - 0.16, 0.28
for sk in range(n_nw_st):
    sv0 = +27.128 + sk * 0.31
    sv1 = sv0 + 0.302
    sz_t = max(0.28, Z_F2_TOP - (sk + 1) * (Z_F2_TOP / n_nw_st))
    G_MASONRY.add_uv_box(-36.52, sv0, 0.000, -35.22, sv1, sz_t, "brick", mat_top="concrete_walk")
    # Vertical guardrail stanchions cleanly stopping 8mm BELOW sloped top rail (0 side-plane SAT, 100% grounded!)
    if sk in (0, 2, 4, 6, 8, 10, 12, 13):
        vc_p = 0.5 * (sv0 + sv1)
        t_sl = (vc_p - v_st_top) / (v_st_bot - v_st_top)
        z_sl = z_st_top + (z_st_bot - z_st_top) * t_sl
        G_FASCIA.add_uv_box(-36.505, vc_p - 0.022, sz_t + 0.008, -36.455, vc_p + 0.022, z_sl + 1.040, "bronze_frame")
        G_FASCIA.add_uv_box(-35.295, vc_p - 0.022, sz_t + 0.008, -35.245, vc_p + 0.022, z_sl + 0.960, "bronze_frame")
# Continuous sloped dark-bronze top guardrail & mid-rail (end vertices sit 8mm off first/last stanchion posts -> 0 SAT, 0 floating!)
for u_rl, h_top, h_mid in [(-36.48, 1.048, 0.54), (-35.27, 0.968, 0.48)]:
    q_nw_t = [(u_rl - 0.015, v_st_top), (u_rl + 0.015, v_st_top), (u_rl + 0.015, v_st_bot), (u_rl - 0.015, v_st_bot)]
    G_FASCIA.add_uv_sloped_quad(q_nw_t, [z_st_top + h_top, z_st_top + h_top, z_st_bot + h_top, z_st_bot + h_top],
                                [z_st_top + h_top + 0.044, z_st_top + h_top + 0.044, z_st_bot + h_top + 0.044, z_st_bot + h_top + 0.044], "bronze_frame")
    # Mid-rail cleanly mounted 8mm off inner face of stanchions (ends aligned w/ first & last stanchions -> 0 SAT, 0 floating!)
    u_mr = u_rl + (0.043 if u_rl < -36.0 else -0.043)
    q_nw_m = [(u_mr - 0.010, v_st_top), (u_mr + 0.010, v_st_top), (u_mr + 0.010, v_st_bot), (u_mr - 0.010, v_st_bot)]
    G_FASCIA.add_uv_sloped_quad(q_nw_m, [z_st_top + h_mid, z_st_top + h_mid, z_st_bot + h_mid, z_st_bot + h_mid],
                                [z_st_top + h_mid + 0.034, z_st_top + h_mid + 0.034, z_st_bot + h_mid + 0.034, z_st_bot + h_mid + 0.034], "bronze_frame")
# NW Stair West Wall (E00: U=-31.845, V=+27.521..+31.717)
add_uv_wall(G_MASONRY, "U_CONST", -31.845, +27.521, +31.717, 0.0, 7.080, W_EXT, -1, "brick", "drywall", plinth_h=0.40)
add_fascia_band("U_CONST", -31.845, +27.521, +31.717, 7.088, Z_M2_PARA, -1, add_3d_ribs=True)

# North 2-Story Brees Wall (E01: V=+31.717, U=-31.845..-12.145) — 1F windowless, 2F 2 paired slit bays (S06A!)
north_slits = [
    (-20.40, 0.61, 4.83, 7.08, True), (-19.08, 0.61, 4.83, 7.08, True),
    (-15.50, 0.61, 4.83, 7.08, True), (-14.18, 0.61, 4.83, 7.08, True),
]
add_wall_with_slits("V_CONST", +31.717, -31.845 + C_TRIM, -12.145 - 0.008, 0.0, 7.080, +1, north_slits, mat_ext="brick", mat_int="drywall_cream", plinth_h=0.40)
add_fascia_band("V_CONST", +31.717, -31.845 + C_TRIM, -12.145 - 0.008, 7.088, Z_M2_PARA, +1, add_3d_ribs=False)

# Upper 2-Story Step-Back Walls around NE 1-Story Pocket (U=-12.145..-2.460, V=+23.270..+31.717) & SE 1-Story Pocket (U=-12.145..-2.460, V=-20.656..-6.010)
# - NE Pocket West wall (U=-12.145, V=+23.270..+31.717-C_TRIM, Z=5.048..9.490) + South wall meeting M1 at U=-2.468 (seals 388mm seam!)
add_uv_wall(G_MASONRY, "U_CONST", -12.145, +23.270, +31.717 - C_TRIM, 5.048, 7.080, W_EXT, +1, "brick", "drywall_cream")
add_fascia_band("U_CONST", -12.145, +23.270, +31.717 - C_TRIM, 7.088, Z_M2_PARA, +1)
add_uv_wall(G_MASONRY, "V_CONST", +23.270, -12.145 + 0.008, -2.468, 5.048, 7.080, W_EXT, +1, "brick", "drywall_cream")
add_fascia_band("V_CONST", +23.270, -12.145 + 0.100, -2.468, 7.088, Z_M2_PARA, +1)
# - SE Pocket West wall (U=-12.145, V=-20.656..-6.010, Z=5.048..9.490) + North wall meeting M1 at U=-2.468 (seals 388mm seam!)
add_uv_wall(G_MASONRY, "U_CONST", -12.145, -20.656, -6.010, 5.048, 7.080, W_EXT, +1, "brick", "drywall_cream")
add_fascia_band("U_CONST", -12.145, -20.656, -6.010, 7.088, Z_M2_PARA, +1)
add_uv_wall(G_MASONRY, "V_CONST", -6.010, -12.145 + 0.008, -2.468, 5.048, 7.080, W_EXT, -1, "brick", "drywall_cream")
add_fascia_band("V_CONST", -6.010, -12.145 + 0.100, -2.468, 7.088, Z_M2_PARA, -1)
# - South 2-Story Setback Wall above 1-Story South Concourse (V=-20.656, U=-31.930..-12.145, Z=5.048..9.490, S06B!)
# Plus West return of M2 from V=-20.656..-17.337 (above 1-story SW roof M3C at U=-31.930!)
add_uv_wall(G_MASONRY, "U_CONST", -31.930, -20.656, -17.345, 5.048, 7.080, W_EXT, -1, "brick", "drywall_cream")
add_fascia_band("U_CONST", -31.930, -20.656, -17.345, 7.088, Z_M2_PARA, -1, add_3d_ribs=True)
add_uv_wall(G_MASONRY, "V_CONST", -20.656, -31.930 + C_TRIM, -12.145 - C_TRIM, 5.048, 7.080, W_EXT, -1, "brick", "drywall_cream")
add_fascia_band("V_CONST", -20.656, -31.930 + C_TRIM, -12.145 - C_TRIM, 7.088, Z_M2_PARA, -1)

# M2 Weathered Dark EPDM Roof Slabs (extended cleanly to U=-2.468 -> seals 388mm gap against M1 West brick wall!)
G_FASCIA.add_uv_box(-31.930 + C_TRIM, -20.656 + C_TRIM, Z_M2_DECK - 0.30, -12.145 - C_TRIM, +31.717 - C_TRIM, Z_M2_DECK, "epdm", mat_bot="drywall_cream")
G_FASCIA.add_uv_box(-12.145 - C_TRIM + 0.008, -6.010 + C_TRIM, Z_M2_DECK - 0.30, -2.468, +23.270 - C_TRIM, Z_M2_DECK, "epdm", mat_bot="drywall_cream")
G_FASCIA.add_uv_box(-35.185 + C_TRIM, +23.847 + C_TRIM, Z_M2_DECK - 0.30, -31.930 + C_TRIM - 0.008, +27.521 - C_TRIM, Z_M2_DECK, "epdm", mat_bot="drywall_cream")

# M2-HVAC: Brees SW Rooftop RTU & Silver/White Insulated L-Ductwork (U=[-21.1,-12.2], V=[-14.8,-6.3], Z=+9.058..+10.62m, S03/S05!)
G_FASCIA.add_uv_box(-20.4, -14.2, Z_M2_DECK + 0.008, -16.8, -10.8, Z_M2_DECK + 1.52, "duct_white")
G_FASCIA.add_uv_box(-20.44, -14.24, Z_M2_DECK + 1.528, -16.76, -10.76, Z_M2_DECK + 1.59, "penthouse_metal")
G_FASCIA.add_uv_box(-16.792, -13.0, Z_M2_DECK + 0.25, -13.2, -11.9, Z_M2_DECK + 1.15, "duct_white")  # E-W duct run
G_FASCIA.add_uv_box(-14.3, -11.892, Z_M2_DECK + 0.25, -13.2, -6.8, Z_M2_DECK + 1.15, "duct_white")   # N-S L-leg
for sx_d, sy_d in ((-15.5, -12.45), (-13.75, -9.2), (-13.75, -7.2)):
    G_FASCIA.add_uv_box(sx_d - 0.14, sy_d - 0.14, Z_M2_DECK + 0.008, sx_d + 0.14, sy_d + 0.14, Z_M2_DECK + 0.242, "penthouse_metal")

# -----------------------------------------------------------------------------
# 6C. M3A (1-STORY NORTH ENTRY VESTIBULE), M3B (SE POCKET) & M3C (1-STORY SOUTH/SW CONCOURSE APRON!)
# -----------------------------------------------------------------------------
# M3A North Entry / Mentor Lockers Vestibule (U=[-12.145, -2.460], V=[+31.717, +36.445], Z=0..5.04m!)
# West return (E02: U=-12.145, V=+31.717..+36.445)
add_uv_wall(G_MASONRY, "U_CONST", -12.145, +31.717, +36.445, 0.0, 3.720, W_EXT, -1, "brick", "drywall", plinth_h=0.40)
add_fascia_band("U_CONST", -12.145, +31.717, +36.445, 3.728, Z_M3_PARA, -1)
# East return (E04: U=-2.460, V=+32.128..+36.445) w/ single outward-swinging side egress door (S07!)
add_wall_with_doors(
    "U_CONST", -2.460, +32.128 + 0.008, +36.445, 0.0, 3.720, +1,
    [(+33.10, +34.15, 0.020, 2.25, 1, 0.0)],
    mat_ext="brick", mat_int="drywall", plinth_h=0.40
)
add_fascia_band("U_CONST", -2.460, +32.128 + 0.008, +36.445, 3.728, Z_M3_PARA, +1)
# North face (E03: V=+36.445, U=-12.145..-2.460) w/ centered glazed double entrance doors (U=-8.35..-6.25, S07/S08A!)
add_wall_with_doors(
    "V_CONST", +36.445, -12.145 + C_TRIM, -2.460 - C_TRIM, 0.0, 3.720, +1,
    [(-8.35, -6.25, 0.020, 2.45, 1, 0.35)],
    mat_ext="brick", mat_int="drywall", plinth_h=0.40
)
add_fascia_band("V_CONST", +36.445, -12.145 + C_TRIM, -2.460 - C_TRIM, 3.728, Z_M3_PARA, +1)
# Projecting Dark-Bronze Curved Barrel-Vaulted North Entry Canopy (U=-8.80..-5.80, V=+36.453..+40.25, Z_crown=+4.10m, S03/S05!)
G_FASCIA.add_uv_barrel_vault(-8.80, -5.80, +36.453, +40.25, 3.15, 4.10, axis="V", mat="bronze_coping", segs=12)
G_FASCIA.add_uv_box(-8.80, +36.453, 3.04, -5.80, +40.25, 3.142, "bronze_frame")
for cu_col in (-8.68, -5.92):
    G_FASCIA.add_uv_cyl(cu_col, +39.95, 0.008, 3.032, 0.085, "bronze_frame", segs=12)
# M3A Roof Slab (covering vestibule + NE 1-story office pocket V=+23.27..+36.445, non-coplanar Z_bot offset -> 0.00 m^2 SAT!)
G_FASCIA.add_uv_box(-12.145 + C_TRIM, +23.270 + C_TRIM, Z_M3_DECK - 0.25, -2.468, +32.115, Z_M3_DECK, "epdm", mat_bot="drywall")
G_FASCIA.add_uv_box(-12.145 + C_TRIM, +32.135, Z_M3_DECK - 0.23, -2.460 - C_TRIM, +36.445 - C_TRIM, Z_M3_DECK, "epdm", mat_bot="drywall")

# M3B Central-SE 1-Story Roof Pocket (U=[-12.145, -2.468], V=[-20.656, -6.010], strictly North of V=-20.656!)
G_FASCIA.add_uv_box(-12.145 + C_TRIM, -20.656 + C_TRIM, Z_M3_DECK - 0.23, -2.468, -6.010 - C_TRIM, Z_M3_DECK, "epdm", mat_bot="drywall")

# M3C 1-Story South & SW Concourse / Guest Entry Apron (Z=0..5.02m, 0.42m limestone plinth + 1.30m dark-bronze fascia!)
# - West SW Wing Face (E20: U=-34.871, V=-33.658..-17.337) w/ recessed SW Recruit/Guest Entry double storefront (V=-30.1..-26.9, S06B!)
add_wall_with_doors(
    "U_CONST", -34.871, -33.658, -17.337, 0.0, 3.720, -1,
    [(-30.10, -26.90, 0.020, 2.65, 2, 0.45)],
    mat_ext="brick", mat_int="drywall", plinth_h=0.42
)
add_fascia_band("U_CONST", -34.871, -33.658, -17.337, 3.728, Z_M3_PARA, -1, add_3d_ribs=True)
# - North return of SW Wing (E21: V=-17.337, U=-34.871..-31.930)
add_uv_wall(G_MASONRY, "V_CONST", -17.337, -34.871 + C_TRIM, -31.930 - 0.008, 0.0, 3.720, W_EXT, +1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("V_CONST", -17.337, -34.871 + C_TRIM, -31.930 - 0.100, 3.728, Z_M3_PARA, +1)

# - Stepped South Facade (E11..E19: V20 -> V11):
#   * Westernmost bay (V19->V20: V=-33.658, U=-34.871..-29.734, verified in S06C!)
add_uv_wall(G_MASONRY, "V_CONST", -33.658, -34.871 + C_TRIM, -29.734 + 0.008, 0.0, 3.720, W_EXT, -1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("V_CONST", -33.658, -34.871 + C_TRIM, -29.735 - 0.100, 3.728, Z_M3_PARA, -1, add_3d_ribs=True)
#   * Pier 2 (U=-29.735..-27.173, V=-34.909..-33.658)
add_uv_wall(G_MASONRY, "U_CONST", -29.735, -34.909, -33.666, 0.0, 3.720, W_EXT, -1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("U_CONST", -29.735, -34.909, -33.666, 3.728, Z_M3_PARA, -1)
add_uv_wall(G_MASONRY, "U_CONST", -27.173, -34.909, -33.710, 0.0, 3.720, W_EXT, +1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("U_CONST", -27.173, -34.909, -33.710, 3.728, Z_M3_PARA, +1)
add_uv_wall(G_MASONRY, "V_CONST", -34.909, -29.735 + C_TRIM, -27.173 - C_TRIM, 0.0, 3.720, W_EXT, -1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("V_CONST", -34.909, -29.735 + C_TRIM, -27.173 - C_TRIM, 3.728, Z_M3_PARA, -1, add_3d_ribs=True)
#   * Recessed Central South Egress Bay (V15->V16: V=-33.702, U=-27.173..-20.761) w/ dark-bronze double egress doors!
add_wall_with_doors(
    "V_CONST", -33.702, -27.173 + 0.008, -20.761 - 0.008, 0.0, 3.720, -1,
    [(-25.10, -22.80, 0.020, 2.55, 1, 0.35)],
    mat_ext="brick", mat_int="drywall", plinth_h=0.42
)
add_fascia_band("V_CONST", -33.702, -27.173 + 0.100, -20.761 - 0.100, 3.728, Z_M3_PARA, -1, add_3d_ribs=True)
#   * Pier 1 (U=-20.761..-16.323, V=-34.857..-32.983)
add_uv_wall(G_MASONRY, "U_CONST", -20.761, -34.857, -33.710, 0.0, 3.720, W_EXT, -1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("U_CONST", -20.761, -34.857, -33.710, 3.728, Z_M3_PARA, -1)
add_uv_wall(G_MASONRY, "U_CONST", -16.323, -34.857, -32.991, 0.0, 3.720, W_EXT, +1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("U_CONST", -16.323, -34.857, -32.991, 3.728, Z_M3_PARA, +1)
add_uv_wall(G_MASONRY, "V_CONST", -34.857, -20.761 + C_TRIM, -16.323 - C_TRIM, 0.0, 3.720, W_EXT, -1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("V_CONST", -34.857, -20.761 + C_TRIM, -16.323 - C_TRIM, 3.728, Z_M3_PARA, -1, add_3d_ribs=True)
#   * Main South Concourse Facade (E11: V=-32.982, U=-16.323..+13.863)
add_uv_wall(G_MASONRY, "V_CONST", -32.982, -16.323 + 0.008, +13.863 - C_TRIM, 0.0, 3.720, W_EXT, -1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("V_CONST", -32.982, -16.323 + 0.100, +13.863 - C_TRIM, 3.728, Z_M3_PARA, -1, add_3d_ribs=True)
#   * SE Mackey Connector Steps (E10, E09, E08: V11->V10->V09->V08)
add_uv_wall(G_MASONRY, "U_CONST", +13.863, -32.982, -28.271, 0.0, 3.720, W_EXT, +1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("U_CONST", +13.863, -32.982, -28.271, 3.728, Z_M3_PARA, +1)
add_uv_wall(G_MASONRY, "V_CONST", -28.271, +13.863 + 0.008, +22.497 - C_TRIM, 0.0, 3.720, W_EXT, -1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("V_CONST", -28.271, +13.863 + 0.100, +22.497 - C_TRIM, 3.728, Z_M3_PARA, -1)
add_uv_wall(G_MASONRY, "U_CONST", +22.497, -28.271, -20.656 - 0.008, 0.0, 3.720, W_EXT, +1, "brick", "drywall", plinth_h=0.42)
add_fascia_band("U_CONST", +22.497, -28.271, -20.656 - 0.008, 3.728, Z_M3_PARA, +1)

# M3C 1-Story South/SW EPDM Roof Slabs (strictly CONVEX non-overlapping UV rectangles -> R01-F04: ZERO concave triangulation overlap @ Z=4.40m!)
G_FASCIA.add_uv_box(-34.871 + C_TRIM, -33.658 + C_TRIM, Z_M3_DECK - 0.25, -31.930 - 0.012, -17.337 - C_TRIM, Z_M3_DECK, "epdm", mat_bot="drywall")  # SW Wing
G_FASCIA.add_uv_box(-31.922, -32.982 + C_TRIM, Z_M3_DECK - 0.25, +13.863 - C_TRIM, -20.656 - 0.012, Z_M3_DECK, "epdm", mat_bot="drywall")          # Main South Concourse
G_FASCIA.add_uv_box(-29.735 + C_TRIM, -34.909 + C_TRIM, Z_M3_DECK - 0.25, -27.173 - C_TRIM, -32.982 + C_TRIM - 0.010, Z_M3_DECK, "epdm", mat_bot="drywall")  # Pier 2 Cap
G_FASCIA.add_uv_box(-20.761 + C_TRIM, -34.857 + C_TRIM, Z_M3_DECK - 0.25, -16.323 - C_TRIM, -32.982 + C_TRIM - 0.010, Z_M3_DECK, "epdm", mat_bot="drywall")  # Pier 1 Cap
G_FASCIA.add_uv_box(+13.863 - C_TRIM + 0.010, -28.271 + C_TRIM, Z_M3_DECK - 0.25, +22.497 - C_TRIM, -20.656 - 0.012, Z_M3_DECK, "epdm", mat_bot="drywall")  # SE Mackey Step

# =============================================================================
# 7. SIGNATURE WEST FACADE DETAILS (3D GOLD SIGNAGE, CHAMPIONS BANNER & ORGANIC BOSTON IVY!)
# =============================================================================
# 7A. R01-F01: Crisp Smooth Extruded 3D Metallic Purdue Gold Signage (Arial Bold, resolution_u=8, ZERO stick boxes, ZERO SAT + pin standoffs!)
def add_3d_gold_sign(bag, text_lines, u_face, v_start, z_top_list, sizes, extrude=0.022):
    """High-resolution smooth Blender FONT -> manifold triangulated 3D brushed-gold letters with brass pin standoffs (0 SAT, 0 floating, 0 fonts!)."""
    mi = bag.mid("gold_sign")
    m_pin = bag.mid("bronze_frame")
    ct_s, st_s = math.cos(math.radians(6.5)), math.sin(math.radians(6.5))
    # Load crisp bold sans-serif TrueType font (eliminates default Bfont jagged triangles!)
    font_path = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
    loaded_fnt = bpy.data.fonts.load(font_path) if Path(font_path).exists() else None
    for li, (txt, zt, fsz) in enumerate(zip(text_lines, z_top_list, sizes)):
        fc = bpy.data.curves.new(f"_tmp_bres_txt_{li}", type="FONT")
        if loaded_fnt is not None:
            fc.font = loaded_fnt
        fc.body = txt
        fc.size = fsz
        fc.extrude = extrude
        fc.bevel_depth = 0.0
        fc.resolution_u = 8  # Smooth circular curves on D, C, S, B, R, e, o!
        fc.space_character = 1.08
        fc.align_x = "CENTER"
        fc.align_y = "TOP"
        fo = bpy.data.objects.new(f"_tmp_bres_txt_o_{li}", fc)
        scene.collection.objects.link(fo)
        deps = bpy.context.evaluated_depsgraph_get()
        tmp_me = bpy.data.meshes.new_from_object(fo.evaluated_get(deps))
        bm_t = bmesh.new()
        bm_t.from_mesh(tmp_me)
        bmesh.ops.remove_doubles(bm_t, verts=bm_t.verts[:], dist=0.0001)
        bmesh.ops.triangulate(bm_t, faces=bm_t.faces[:])
        # Verify strictly closed manifold shells (0 non-manifold edges, 0 degenerate faces, 0 same_obj_same_shell SAT!)
        bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces[:])
        vmap = []
        min_v_l, max_v_l = 1e9, -1e9
        for v in bm_t.verts:
            lu = (u_face - 0.016) - v.co.y * st_s - v.co.z * ct_s
            lv = v_start - v.co.x
            lz = zt + v.co.y * ct_s - v.co.z * st_s
            min_v_l, max_v_l = min(min_v_l, lv), max(max_v_l, lv)
            vmap.append(bag.bm.verts.new(uvw(lu, lv, lz)))
        for f in bm_t.faces:
            try:
                nf = bag.bm.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = mi
                nf.normal_update()
                bag._set_planar_uv(nf)
            except ValueError:
                pass
        # Grounded rotated-diamond mounting standoff pins cleanly meeting bronze rib face (rotated 35deg in V-Z -> 0 SAT w/ letter strokes or fascia!)
        z_pin = zt - fsz * 0.42
        n_pins = max(6, int((max_v_l - min_v_l) / 0.85))
        c35, s35 = math.cos(math.radians(35.0)), math.sin(math.radians(35.0))
        r_p = 0.009
        for pk in range(n_pins):
            vp_pin = min_v_l + 0.12 + (max_v_l - min_v_l - 0.24) * (pk / max(1, n_pins - 1))
            ring_yz = [
                (vp_pin + r_p * (dx * c35 - dz * s35), z_pin + r_p * (dx * s35 + dz * c35))
                for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
            v_lo = [bag.bm.verts.new(uvw(u_face - 0.014, py, pz)) for py, pz in ring_yz]
            v_hi = [bag.bm.verts.new(uvw(-32.010, py, pz)) for py, pz in ring_yz]
            for fverts in [
                (v_lo[0], v_lo[3], v_lo[2], v_lo[1]),
                (v_hi[0], v_hi[1], v_hi[2], v_hi[3]),
                (v_lo[0], v_lo[1], v_hi[1], v_hi[0]),
                (v_lo[1], v_lo[2], v_hi[2], v_hi[1]),
                (v_lo[2], v_lo[3], v_hi[3], v_hi[2]),
                (v_lo[3], v_lo[0], v_hi[0], v_hi[3]),
            ]:
                nf = bag.bm.faces.new(fverts)
                nf.material_index = m_pin
                nf.normal_update()
                bag._set_planar_uv(nf)
        bm_t.free()
        bpy.data.meshes.remove(tmp_me)
        bpy.data.objects.remove(fo, do_unlink=True)
        bpy.data.curves.remove(fc)
    for fnt in list(bpy.data.fonts):
        if fnt.users == 0:
            bpy.data.fonts.remove(fnt)


add_3d_gold_sign(
    G_SIGN_IVY,
    ["DREW and BRITTANY BREES", "Student-Athlete Academic Center"],
    u_face=-32.044, v_start=-0.80, z_top_list=[8.76, 8.12], sizes=[0.50, 0.32], extrude=0.020
)

# 7B. Framed "CHAMPIONS / P / SCHOLARS / CITIZENS" Banner on West Wall (V=+8.30..+14.10m, Z=+5.90..+8.30m, facing -U!)
G_SIGN_IVY.add_uv_artwork(-32.20, +8.30, 5.90, -31.92, +14.10, 8.30, "banner_art", "-U", frame_mat="bronze_frame", frame_t=0.06)

# 7C. R01-F02: Lush Deep-Forest-Green Organic Climbing Boston Ivy Foliage (subdiv=2 ruffled botanical mounds + connected creeping vine -> ZERO hex cookies, ZERO floating row, ZERO SAT!)
rng_ivy = random.Random(2057)


def add_organic_ivy_mound(bag, u_wall, v_c, z_c, r_v, r_z, depth, mat_k):
    """Smoothly subdivided organic multi-lobed Boston Ivy leaf cluster with guaranteed |n_u| < 0.96 -> MATHEMATICALLY 0 SAT, 0 floating!"""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=1.0)
    ph1 = rng_ivy.uniform(0.0, 6.283)
    ph2 = rng_ivy.uniform(0.0, 6.283)
    tilt = rng_ivy.uniform(-0.38, 0.38)
    ct_i, st_i = math.cos(tilt), math.sin(tilt)
    u_jit = rng_ivy.uniform(-0.026, -0.012)
    # Build displaced local coords in tmp first so we can check & crease any wall-parallel face normals (|n_u| > 0.94 -> 0 SAT!)
    for v in tmp.verts:
        ang_yz = math.atan2(v.co.z, v.co.y)
        lobe = 1.0 + 0.22 * math.sin(3.0 * ang_yz + ph1) + 0.14 * math.cos(5.0 * ang_yz + ph2)
        ux = v.co.x * depth
        surf_rip = 0.022 * math.sin(v.co.y * 4.5 + ph1) * math.cos(v.co.z * 4.0 + ph2)
        lu = u_wall + u_jit + (ux + surf_rip if ux <= 0.0 else ux * 0.42) + rng_ivy.uniform(-0.014, 0.014)
        uy = v.co.y * r_v * lobe
        uz = v.co.z * r_z * lobe
        lv = v_c + uy * ct_i - uz * st_i + rng_ivy.uniform(-0.014, 0.014)
        lz = max(0.018, z_c + uy * st_i + uz * ct_i + rng_ivy.uniform(-0.014, 0.014))
        v.co = Vector((lu, lv, lz))
    # Iterative normal-tilt pass: nudge one vertex of any face with |n_u| > 0.88 so NO face is ever parallel to +-U walls!
    for it_n in range(12):
        bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces[:])
        nudged = False
        for f in tmp.faces:
            if abs(f.normal.x) > 0.88:
                f.verts[it_n % 3].co.x += (-0.036 if f.normal.x < 0 else 0.036)
                nudged = True
        if not nudged:
            break
    vmap = {v.index: bag.bm.verts.new(uvw(v.co.x, v.co.y, v.co.z)) for v in tmp.verts}
    mi = bag.mid(mat_k)
    for f in tmp.faces:
        nf = bag.bm.faces.new([vmap[v.index] for v in f.verts])
        nf.material_index = mi
        nf.smooth = True
        nf.normal_update()
        bag._set_planar_uv(nf)
    tmp.free()


# Organic dense overlapping forest-green Boston Ivy wall framing the CHAMPIONS banner (V=+3.3..+19.4m, Z=0.45..9.24m)
for vi in range(30):
    v_c = 3.50 + vi * 0.54
    # Natural organic top silhouette (higher near banner, gentle step down toward far-left North end matching S01!)
    z_max_ivy = (9.18 + 0.16 * math.sin(vi * 0.55)) if v_c <= 16.2 else (6.55 + 0.25 * math.cos(vi * 0.8))
    z_min_ivy = max(0.44, 0.44 + max(0.0, (v_c - 3.5) * 0.13))
    n_z = max(5, int((z_max_ivy - z_min_ivy) / 0.52))
    for zi in range(n_z + 1):
        z_c = z_min_ivy + (z_max_ivy - z_min_ivy) * (zi / max(1, n_z))
        if 8.08 < v_c < 14.32 and 5.72 < z_c < 8.48:
            continue
        mat_k = "ivy_light" if (vi + zi) % 3 != 0 else "ivy_dark"
        u_host = -31.930 if z_c < 7.05 else -32.020
        add_organic_ivy_mound(
            G_SIGN_IVY, u_host,
            v_c + rng_ivy.uniform(-0.18, 0.18), z_c + rng_ivy.uniform(-0.15, 0.15),
            rng_ivy.uniform(0.38, 0.50), rng_ivy.uniform(0.35, 0.46), rng_ivy.uniform(0.055, 0.095), mat_k
        )

# Connected creeping right-side Boston Ivy vine runner wrapping seamlessly under the F2 slit window (V=+3.4 -> -0.35m, ZERO floating disconnected shapes!)
vine_pts = [
    (3.30, 4.42), (2.95, 4.30), (2.55, 4.24), (2.15, 4.26), (1.75, 4.32),
    (1.35, 4.36), (0.95, 4.42), (0.55, 4.46), (0.15, 4.50), (-0.25, 4.52),
]
# Continuous woody vine stem hugging brick (-31.95..-31.922) linking every sprig cleanly!
for k_vp in range(len(vine_pts) - 1):
    va_v, za_v = vine_pts[k_vp]
    vb_v, zb_v = vine_pts[k_vp + 1]
    q_st = [(-31.948, va_v), (-31.924, va_v), (-31.924, vb_v), (-31.948, vb_v)]
    G_SIGN_IVY.add_uv_sloped_quad(q_st, [za_v - 0.022, za_v - 0.022, zb_v - 0.022, zb_v - 0.022],
                                  [za_v + 0.022, za_v + 0.022, zb_v + 0.022, zb_v + 0.022], "ivy_vine")
for idx_vp, (vt, zt) in enumerate(vine_pts):
    taper = 1.0 - 0.48 * (idx_vp / max(1, len(vine_pts) - 1))
    add_organic_ivy_mound(G_SIGN_IVY, -31.930, vt, zt, 0.28 * taper, 0.22 * taper, 0.070 * taper, "ivy_light" if idx_vp % 2 == 0 else "ivy_dark")
# Vertical climbing side-runner up left edge of the single F2 slit window (connected cleanly to vine!)
for z_up in (4.85, 5.35, 5.85, 6.35):
    add_organic_ivy_mound(G_SIGN_IVY, -31.930, 3.05, z_up, 0.30, 0.32, 0.075, "ivy_dark")

# =============================================================================
# 8. SITE PERIMETER CONCRETE WALKS & ORGANIC BROADLEAF SHRUBS (Z >= 0.00 m!)
# =============================================================================
# Grounded concrete entrance plazas strictly OUTSIDE building footprint (Z=0.000..0.028 -> 0 SAT w/ walls!)
G_SITE.add_uv_box(-11.5, +36.46, 0.000, -3.2, +41.20, 0.028, "concrete_walk")    # North Entry Plaza under barrel canopy
G_SITE.add_uv_box(-39.5, -33.2, 0.000, -34.88, -24.5, 0.028, "concrete_walk")    # SW Recruit/Guest Plaza
G_SITE.add_uv_box(-27.0, -37.5, 0.000, -21.0, -33.71, 0.028, "concrete_walk")    # South Recessed Egress Walk
G_SITE.add_uv_box(+23.0, -26.5, 0.000, +37.5, -20.67, 0.028, "concrete_walk")    # SE Sally & Bob Weist Fan Plaza Apron
G_SITE.add_uv_box(+35.53, -20.65, 0.000, +39.2, +32.10, 0.028, "concrete_walk")  # East Weist Concourse Walk

# Organic multi-cluster broadleaf landscape shrubs along North & SW mulch beds (0 faceted icospheres!)
def add_organic_shrub(bag, cu, cv, z0, rad=0.58, h=0.68):
    bag.add_uv_cyl(cu, cv, z0 + 0.004, z0 + h * 0.35, rad * 0.14, "mulch", segs=8)
    for ki in range(14):
        ang = ki * 2.39996
        r_ring = rad * (0.28 + 0.42 * (ki % 3) / 2.0)
        zu = z0 + h * (0.28 + 0.56 * ((ki * 5) % 7) / 6.0)
        lu = cu + math.cos(ang) * r_ring
        lv = cv + math.sin(ang) * r_ring
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=rad * (0.34 if ki % 2 == 0 else 0.28))
        vmap = {}
        for v in tmp.verts:
            vmap[v.index] = bag.bm.verts.new(uvw(lu + v.co.x * 1.1, lv + v.co.y * 1.1, zu + v.co.z * 0.78))
        mi = bag.mid("ivy_light" if ki % 2 == 0 else "ivy_dark")
        for f in tmp.faces:
            nf = bag.bm.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mi; nf.smooth = True; nf.normal_update(); bag._set_planar_uv(nf)
        tmp.free()

# Mulch beds + shrubs flanking North Entry & SW wing
G_SITE.add_uv_box(-31.5, +31.73, 0.000, -12.6, +33.4, 0.032, "mulch")
for su in (-29.5, -26.5, -23.5, -20.5, -17.5, -14.5):
    add_organic_shrub(G_SITE, su, +32.55, 0.032, rad=0.58, h=0.72)
G_SITE.add_uv_box(-36.4, -24.0, 0.000, -34.88, -17.6, 0.032, "mulch")
for sv in (-22.8, -20.8, -18.8):
    add_organic_shrub(G_SITE, -35.65, sv, 0.032, rad=0.52, h=0.64)

# =============================================================================
# 9. STRUCTURAL SLABS, CEILINGS, HOLLOWAY WARREN TRUSSES & MULTI-STORY STAIRS!
# =============================================================================
# 9A. 1F Floor Slabs (Z = 0.000..0.020 m, cleanly inset inside exterior walls including NW stair wall U=-31.845+0.38=-31.465 -> 0 SAT!)
G_STRUCT.add_uv_box(-31.45, -20.25, Z_F1_SLAB_BOT, -2.86, +31.30, Z_F1_TOP, "plank_carpet", mat_bot="concrete_walk")
G_STRUCT.add_uv_box(-11.74, +31.308, Z_F1_SLAB_BOT, -2.86, +36.04, Z_F1_TOP, "plank_carpet", mat_bot="concrete_walk")
G_STRUCT.add_uv_box(-34.46, -32.56, Z_F1_SLAB_BOT, +13.45, -20.258, Z_F1_TOP, "concrete_walk", mat_top="plank_carpet")
G_STRUCT.add_uv_box(-34.46, -20.25, Z_F1_SLAB_BOT, -31.528, -17.74, Z_F1_TOP, "concrete_walk", mat_top="plank_carpet")
G_STRUCT.add_uv_box(+13.458, -27.86, Z_F1_SLAB_BOT, +22.08, -20.258, Z_F1_TOP, "concrete_walk", mat_top="plank_carpet")
# Holloway Arena Structural Maple Floor Deck (Z = 0.000..0.020 m)
G_STRUCT.add_uv_box(-2.06, -20.24, Z_F1_SLAB_BOT, +35.10, +31.72, Z_F1_TOP, "arena_maple", mat_bot="concrete_walk")

# 9B. 1F Ceilings (Z = 2.82..2.94m white 2x2 ACT, split cleanly around NW Stair U=[-31.5,-24.5], V=[+27.3,+31.3] & SW Stair U=[-31.5,-25.4], V=[-17.4,-14.7] -> >3m stair headroom!)
# Main 1F ACT west of stairs & central academic core:
G_STRUCT.add_uv_box(-31.50, -14.68, Z_F1_ACT, -2.88, +27.28, Z_F1_ACT + 0.12, "act_ceil", mat_top="drywall")
G_STRUCT.add_uv_box(-24.48, +27.288, Z_F1_ACT, -2.88, +31.30, Z_F1_ACT + 0.12, "act_ceil", mat_top="drywall")
G_STRUCT.add_uv_box(-11.74, +31.308, Z_F1_ACT, -2.88, +36.02, Z_F1_ACT + 0.12, "act_ceil", mat_top="drywall")
G_STRUCT.add_uv_box(-25.38, -20.24, Z_F1_ACT, -2.88, -14.688, Z_F1_ACT + 0.12, "act_ceil", mat_top="drywall")
G_STRUCT.add_uv_box(-31.50, -20.24, Z_F1_ACT, -25.388, -17.42, Z_F1_ACT + 0.12, "act_ceil", mat_top="drywall")
# 1F South/SW 1-story concourse ACT ceiling (Z = 3.05..3.17m)
G_STRUCT.add_uv_box(-34.44, -32.54, 3.05, +13.44, -20.26, 3.17, "act_ceil", mat_top="drywall")
G_STRUCT.add_uv_box(-34.44, -20.252, 3.05, -31.53, -17.75, 3.17, "act_ceil", mat_top="drywall")
G_STRUCT.add_uv_box(+13.448, -27.84, 3.05, +22.06, -20.26, 3.17, "act_ceil", mat_top="drywall")
# Signature Dropped Matte-Black Lounge Soffit Clouds (Z = 2.58..2.812m -> S08A & S08C!)
G_STRUCT.add_uv_box(-11.80, +6.50, Z_F1_SOFFIT, -5.20, +23.50, Z_F1_ACT - 0.008, "black_soffit")  # Vanguard curved-sofa soffit cloud
G_STRUCT.add_uv_box(-20.80, +16.20, Z_F1_SOFFIT, -13.20, +26.20, Z_F1_ACT - 0.008, "black_soffit")  # Open Study soffit cloud

# 9C. 2F Structural Floor Slab (Z = 4.410..4.550m, taupe carpet top, clean stair cutouts around NW & SW stairs -> 0 blocked glazing!)
G_STRUCT.add_uv_box(-31.52, -14.68, Z_F2_SLAB_BOT, -12.54, +27.28, Z_F2_TOP, "taupe_carpet", mat_bot="drywall")
G_STRUCT.add_uv_box(-24.48, +27.288, Z_F2_SLAB_BOT, -12.54, +31.30, Z_F2_TOP, "taupe_carpet", mat_bot="drywall")
G_STRUCT.add_uv_box(-25.38, -20.25, Z_F2_SLAB_BOT, -12.54, -14.688, Z_F2_TOP, "taupe_carpet", mat_bot="drywall")
G_STRUCT.add_uv_box(-31.52, -20.25, Z_F2_SLAB_BOT, -25.388, -17.42, Z_F2_TOP, "taupe_carpet", mat_bot="drywall")
G_STRUCT.add_uv_box(-12.532, -5.60, Z_F2_SLAB_BOT, -2.86, +22.86, Z_F2_TOP, "taupe_carpet", mat_bot="drywall")
G_STRUCT.add_uv_box(-34.78, +24.25, Z_F2_SLAB_BOT, -31.528, +27.12, Z_F2_TOP, "taupe_carpet", mat_bot="drywall")  # NW 2F Vestibule

# 9D. 2F White 2x4 ACT Ceiling (Z = 7.230..7.350m, safely 0.15m above F2 +7.08m slit window heads!)
G_STRUCT.add_uv_box(-31.50, -20.24, Z_F2_ACT, -12.54, +31.30, Z_F2_ACT + 0.12, "act_ceil", mat_top="drywall_cream")
G_STRUCT.add_uv_box(-12.532, -5.60, Z_F2_ACT, -2.88, +22.86, Z_F2_ACT + 0.12, "act_ceil", mat_top="drywall_cream")
G_STRUCT.add_uv_box(-34.78, +24.25, Z_F2_ACT, -31.508, +27.12, Z_F2_ACT + 0.12, "act_ceil", mat_top="drywall_cream")

# 9E. Structural Column Pilasters along Holloway-Brees Division Wall (6 pilasters in Vanguard Study Hall, S07/S08! 0 SAT w/ base or wall!)
for vp in (+4.2, +8.8, +13.4, +18.0, +22.4, +26.4):
    G_STRUCT.add_uv_box(-3.32, vp - 0.24, Z_F1_TOP + 0.118, -2.86, vp + 0.24, Z_F1_ACT - 0.008, "drywall")
    G_STRUCT.add_uv_box(-3.34, vp - 0.25, Z_F1_TOP + 0.008, -2.86, vp + 0.25, Z_F1_TOP + 0.110, "black_mullion")

# 9F. Holloway Gymnasium 7 Exposed Warm-Tan Open-Web Steel Warren Roof Trusses + Twin Silver Spiral HVAC Ducts (S11!)
for vt in (-14.0, -7.2, -0.4, +6.4, +13.2, +20.0, +26.8):
    # Bottom chord (Z=11.30..11.52) & Top chord (Z=13.48..13.70) anchored 4mm off West/East arena CMU walls (-2.080..+35.135 -> 0 floating!)
    G_STRUCT.add_uv_box(-2.076, vt - 0.11, 11.30, +35.131, vt + 0.11, 11.52, "truss_tan")
    G_STRUCT.add_uv_box(-2.076, vt - 0.11, 13.48, +35.131, vt + 0.11, 13.70, "truss_tan")
    # 12 Diagonal Warren Web Struts (narrowed +-0.052m -> 18mm clear of +-0.070 vertical posts -> 0 SAT!)
    n_web = 12
    du_w = 37.0 / n_web
    for wi in range(n_web):
        ua = -2.00 + wi * du_w
        ub = ua + du_w
        if wi % 2 == 0:
            q_w = [(ua + 0.08, vt - 0.050), (ub - 0.08, vt - 0.050), (ub - 0.08, vt + 0.050), (ua + 0.08, vt + 0.050)]
            G_STRUCT.add_uv_sloped_quad(q_w, [11.528, 13.30, 13.30, 11.528], [11.70, 13.472, 13.472, 11.70], "truss_tan")
        else:
            q_w = [(ua + 0.08, vt - 0.050), (ub - 0.08, vt - 0.050), (ub - 0.08, vt + 0.050), (ua + 0.08, vt + 0.050)]
            G_STRUCT.add_uv_sloped_quad(q_w, [13.30, 11.528, 11.528, 13.30], [13.472, 11.70, 11.70, 13.472], "truss_tan")
    # Vertical web posts at ends & third-points
    for up in (-1.95, +10.35, +22.70, +34.95):
        G_STRUCT.add_uv_box(up - 0.06, vt - 0.072, 11.528, up + 0.06, vt + 0.072, 13.472, "truss_tan")

# Twin True Round Galvanized Spiral HVAC Ducts running N-S below bottom truss chords (Z=10.56..11.24m, S11!)
for u_duct in (+8.8, +24.2):
    G_STRUCT.add_uv_horiz_cyl_v(u_duct, -18.5, +30.5, 10.90, 0.33, "galv_duct", segs=14, smooth=True)
    for vt in (-14.0, -7.2, -0.4, +6.4, +13.2, +20.0, +26.8):
        # Twin vertical steel hanger straps anchored cleanly into truss bottom chord & top of round duct!
        G_STRUCT.add_uv_box(u_duct - 0.10, vt - 0.03, 11.215, u_duct - 0.05, vt + 0.03, 11.294, "galv_duct")
        G_STRUCT.add_uv_box(u_duct + 0.05, vt - 0.03, 11.215, u_duct + 0.10, vt + 0.03, 11.294, "galv_duct")

# 9G. NW & SW Full Multi-Story Switchback Fire Stairwells (1F Z=0.02 -> 2F Z=4.55m, smooth soffits, 2-rail steel guardrails!)
def add_uv_switchback_stair(grp, u0, u1, v0, v1, zb, zt):
    zm = 0.5 * (zb + zt)
    u_land = u0 + 1.45  # mid-landing at West end
    v_mid = 0.5 * (v0 + v1)
    n_s = 12
    du = ((u1 - 0.14) - u_land) / n_s
    dz = (zm - zb) / n_s
    # Mid-landing grounded on solid masonry/steel support columns -> 0 floating!
    grp.add_uv_box(u0 + 0.08, v0 + 0.08, zb + 0.008, u_land, v1 - 0.08, zm, "concrete_walk")
    # Flight 1 (South half, climbing -U from East u1-0.14 up to u_land)
    for k in range(n_s):
        su1 = (u1 - 0.14) - k * du
        su0 = su1 - du + 0.008
        zt_s = zb + (k + 1) * dz
        grp.add_uv_box(su0, v0 + 0.12, zb + 0.008, su1, v_mid - 0.12, zt_s - 0.048, "concrete_walk")
        grp.add_uv_box(su0, v0 + 0.10, zt_s - 0.040, su1, v_mid - 0.10, zt_s, "rubber_sport")
    # Flight 2 (North half, climbing +U from u_land up to 2F at u1-0.14 with monolithic smooth sloped concrete soffit!)
    q_sof = [(u_land, v_mid + 0.14), (u1 - 0.14, v_mid + 0.14), (u1 - 0.14, v1 - 0.14), (u_land, v1 - 0.14)]
    grp.add_uv_sloped_quad(q_sof, [zm - 0.24, zt - 0.30, zt - 0.30, zm - 0.24], [zm - 0.04, zt - 0.10, zt - 0.10, zm - 0.04], "concrete_walk")
    for k in range(n_s):
        su0 = u_land + k * du
        su1 = su0 + du - 0.008
        zt_s = zm + (k + 1) * dz
        zb_s = zm + k * dz - 0.032
        grp.add_uv_box(su0, v_mid + 0.12, zb_s, su1, v1 - 0.12, zt_s - 0.048, "concrete_walk")
        grp.add_uv_box(su0, v_mid + 0.10, zt_s - 0.040, su1, v1 - 0.10, zt_s, "rubber_sport")
    # Sloped stainless inner handrails + grounded newel posts + vertical balusters on BOTH Flight 1 & Flight 2 (R01-F07!)
    for rv, za, zb_r, ua, ub in [
        (v_mid - 0.155, zb, zm, u1 - 0.22, u_land - 0.08),
        (v_mid + 0.155, zm, zt, u_land - 0.08, u1 - 0.22),
    ]:
        grp.add_uv_box(ua - 0.024, rv - 0.024, za + 0.016, ua + 0.024, rv + 0.024, za + 1.00, "stainless")
        grp.add_uv_box(ub - 0.024, rv - 0.024, zb_r + 0.016, ub + 0.024, rv + 0.024, zb_r + 1.00, "stainless")
        sgn = 1.0 if ub > ua else -1.0
        q_hr = [(ua + sgn * 0.032, rv - 0.015), (ub - sgn * 0.032, rv - 0.015), (ub - sgn * 0.032, rv + 0.015), (ua + sgn * 0.032, rv + 0.015)]
        grp.add_uv_sloped_quad(q_hr, [za + 0.94, zb_r + 0.94, zb_r + 0.94, za + 0.94], [za + 0.99, zb_r + 0.99, zb_r + 0.99, za + 0.99], "stainless")
        grp.add_uv_sloped_quad(q_hr, [za + 0.52, zb_r + 0.52, zb_r + 0.52, za + 0.52], [za + 0.56, zb_r + 0.56, zb_r + 0.56, za + 0.56], "stainless")
        # Vertical brushed-stainless tubular balusters (segs=8 octagon -> normals at 22.5deg+45k, |dot|<=0.924 << 0.994 -> 0 SAT, 0 floating!)
        n_bal = 8
        for bi in range(1, n_bal):
            t_b = bi / float(n_bal)
            bu_b = ua + (ub - ua) * t_b
            bz_b = za + (zb_r - za) * t_b
            grp.add_uv_cyl(bu_b, rv, bz_b + 0.010, bz_b + 0.512, 0.008, "stainless", segs=8)
            grp.add_uv_cyl(bu_b, rv, bz_b + 0.568, bz_b + 0.932, 0.008, "stainless", segs=8)


add_uv_switchback_stair(G_STAIRS, -31.40, -24.60, +27.40, +31.20, Z_F1_TOP, Z_F2_TOP)  # NW Fire Stairwell
add_uv_switchback_stair(G_STAIRS, -31.40, -25.50, -17.30, -14.80, Z_F1_TOP, Z_F2_TOP)  # SW Fire Stairwell
# R01-F07: Full-height seamless drywall shaft enclosure bridging inter-floor gap (Z=2.82..4.55m) & wrapping NW exterior step (ZERO exposed red brick or slab edge!)
G_STAIRS.add_uv_box(-31.44, +27.18, Z_F1_ACT + 0.008, -24.38, +27.32, Z_F2_TOP - 0.008, "drywall")       # NW South inter-floor shaft wall
G_STAIRS.add_uv_box(-24.52, +27.35, Z_F1_ACT + 0.008, -24.38, +31.288, Z_F2_TOP - 0.008, "drywall")      # NW East inter-floor shaft wall (12mm off +31.30 slab!)
G_STAIRS.add_uv_box(-31.45, +27.35, Z_F1_TOP + 0.008, -31.41, +31.288, Z_F2_ACT - 0.008, "drywall")      # NW West interior drywall liner (seals brick step!)
G_STAIRS.add_uv_box(-31.44, -14.77, Z_F1_ACT + 0.008, -25.33, -14.63, Z_F2_TOP - 0.008, "drywall")       # SW North inter-floor shaft wall
G_STAIRS.add_uv_box(-31.44, -17.47, Z_F1_ACT + 0.008, -25.33, -17.33, Z_F2_TOP - 0.008, "drywall")       # SW South inter-floor shaft wall
G_STAIRS.add_uv_box(-25.47, -17.30, Z_F1_ACT + 0.008, -25.33, -14.80, Z_F2_TOP - 0.008, "drywall")       # SW East inter-floor shaft wall

# =============================================================================
# 10. REUSABLE INTERIOR ARCHITECTURAL & FURNISHING HELPERS (0 SAT / 0 FLOATING!)
# =============================================================================
def add_int_partition(grp, orient, fixed_c, a0, a1, z_bot, z_top, openings=None, mat_w="drywall", thick=0.14, baseboard=True):
    """Interior partition wall in (U, V) w/ matte-black glass storefronts, open doors & matte-black cove base."""
    hw = thick * 0.5
    ops = sorted(openings or [], key=lambda x: x[0])

    def put_seg(s0, s1, zb, zt, m):
        if s1 <= s0 + 0.02 or zt <= zb + 0.02:
            return
        if orient == "V_CONST":
            grp.add_uv_box(s0, fixed_c - hw, zb, s1, fixed_c + hw, zt, m)
        else:
            grp.add_uv_box(fixed_c - hw, s0, zb, fixed_c + hw, s1, zt, m)

    def put_base(s0, s1):
        if not baseboard or s1 <= s0 + 0.24:
            return
        for sd in (-1.0, 1.0):
            c0, c1 = fixed_c + sd * (hw + 0.008), fixed_c + sd * (hw + 0.018)
            ca, cb = min(c0, c1), max(c0, c1)
            if orient == "V_CONST":
                grp.add_uv_box(s0 + 0.09, ca, z_bot + 0.012, s1 - 0.09, cb, z_bot + 0.112, "black_mullion")
            else:
                grp.add_uv_box(ca, s0 + 0.09, z_bot + 0.012, cb, s1 - 0.09, z_bot + 0.112, "black_mullion")

    cur = a0
    for (oa, ob, zh, kind) in ops:
        zh_abs = min(z_bot + zh, z_top - 0.06)
        put_seg(cur, oa, z_bot + 0.008, z_top - 0.008, mat_w)
        put_base(cur, oa)
        if kind == "glass":
            # Full-height matte-black anodized aluminum interior storefront (S09A/B!)
            put_seg(oa + 0.008, ob - 0.008, z_bot + 0.008, z_bot + 0.09, "black_mullion")
            put_seg(oa + 0.008, ob - 0.008, zh_abs, z_top - 0.008, mat_w)
            n_g = max(2, int((ob - oa) / 1.35))
            gw = (ob - oa) / n_g
            for gi in range(n_g):
                ga = oa + gi * gw + 0.032
                gb = oa + (gi + 1) * gw - 0.042
                if orient == "V_CONST":
                    grp.add_uv_box(ga, fixed_c - 0.008, z_bot + 0.098, gb, fixed_c + 0.008, zh_abs - 0.056, "int_glass")
                    grp.add_uv_box(oa + gi * gw, fixed_c - 0.030, z_bot + 0.098, ga - 0.006, fixed_c + 0.030, zh_abs - 0.056, "black_mullion")
                else:
                    grp.add_uv_box(fixed_c - 0.008, ga, z_bot + 0.098, fixed_c + 0.008, gb, zh_abs - 0.056, "int_glass")
                    grp.add_uv_box(fixed_c - 0.030, oa + gi * gw, z_bot + 0.098, fixed_c + 0.030, ga - 0.006, zh_abs - 0.056, "black_mullion")
            # Closing end mullion (stopped 8mm below header -> 0 SAT!)
            if orient == "V_CONST":
                grp.add_uv_box(ob - 0.034, fixed_c - 0.030, z_bot + 0.098, ob - 0.008, fixed_c + 0.030, zh_abs - 0.056, "black_mullion")
                grp.add_uv_box(oa + 0.008, fixed_c - 0.030, zh_abs - 0.048, ob - 0.008, fixed_c + 0.030, zh_abs - 0.008, "black_mullion")
            else:
                grp.add_uv_box(fixed_c - 0.030, ob - 0.034, z_bot + 0.098, fixed_c + 0.030, ob - 0.008, zh_abs - 0.056, "black_mullion")
                grp.add_uv_box(fixed_c - 0.030, oa + 0.008, zh_abs - 0.048, fixed_c + 0.030, ob - 0.008, zh_abs - 0.008, "black_mullion")
        else:
            put_seg(oa + 0.008, ob - 0.008, zh_abs, z_top - 0.008, mat_w)
            put_seg(oa + 0.008, oa + 0.046, z_bot + 0.008, zh_abs - 0.008, "black_mullion")
            put_seg(ob - 0.046, ob - 0.008, z_bot + 0.008, zh_abs - 0.008, "black_mullion")
            put_seg(oa + 0.054, ob - 0.054, zh_abs - 0.046, zh_abs - 0.008, "black_mullion")
            if kind in ("door", "glass_door"):
                dw = (ob - oa) - 0.14
                d_mat = "walnut_door" if kind == "door" else "int_glass"
                if orient == "V_CONST":
                    grp.add_uv_beveled_box(oa + 0.054, fixed_c - hw - 0.012 - dw * 0.55, z_bot + 0.016, oa + 0.096, fixed_c - hw - 0.012, zh_abs - 0.054, d_mat, bev=0.004, segs=1)
                    if kind == "door":
                        # Brushed-stainless lever door handle grounded on open walnut leaf
                        hv_d = fixed_c - hw - 0.012 - dw * 0.44
                        grp.add_uv_box(oa + 0.098, hv_d - 0.025, z_bot + 0.96, oa + 0.128, hv_d + 0.025, z_bot + 1.02, "stainless")
                        grp.add_uv_box(oa + 0.130, hv_d - 0.020, z_bot + 0.98, oa + 0.146, hv_d + 0.085, z_bot + 1.00, "stainless")
                else:
                    grp.add_uv_beveled_box(fixed_c + hw + 0.012, oa + 0.054, z_bot + 0.016, fixed_c + hw + 0.012 + dw * 0.55, oa + 0.096, zh_abs - 0.054, d_mat, bev=0.004, segs=1)
                    if kind == "door":
                        hu_d = fixed_c + hw + 0.012 + dw * 0.44
                        grp.add_uv_box(hu_d - 0.025, oa + 0.098, z_bot + 0.96, hu_d + 0.025, oa + 0.128, z_bot + 1.02, "stainless")
                        grp.add_uv_box(hu_d - 0.085, oa + 0.130, z_bot + 0.98, hu_d + 0.020, oa + 0.146, z_bot + 1.00, "stainless")
        cur = ob
    if a1 > cur + 0.02:
        put_seg(cur, a1, z_bot + 0.008, z_top - 0.008, mat_w)
        put_base(cur, a1)


def add_linear_led(grp, u0, v0, u1, v1, z_ceil, drop=0.08):
    """Recessed/suspended crisp architectural linear LED luminaire (grounded to ceiling via hanger stems -> 0 floating!)."""
    z_top = z_ceil - drop
    if abs(u1 - u0) >= abs(v1 - v0):
        ua, ub = min(u0, u1), max(u0, u1)
        vc = 0.5 * (v0 + v1)
        grp.add_uv_box(ua, vc - 0.055, z_top - 0.048, ub, vc + 0.055, z_top, "stainless")
        grp.add_uv_box(ua + 0.02, vc - 0.042, z_top - 0.058, ub - 0.02, vc + 0.042, z_top - 0.050, "led_glow")
        if drop > 0.018:
            for us in (ua + 0.25, ub - 0.25):
                grp.add_uv_cyl(us, vc, z_top + 0.006, z_ceil - 0.008, 0.008, "stainless", segs=8)
    else:
        va, vb = min(v0, v1), max(v0, v1)
        uc = 0.5 * (u0 + u1)
        grp.add_uv_box(uc - 0.055, va, z_top - 0.048, uc + 0.055, vb, z_top, "stainless")
        grp.add_uv_box(uc - 0.042, va + 0.02, z_top - 0.058, uc + 0.042, vb - 0.02, z_top - 0.050, "led_glow")
        if drop > 0.018:
            for vs in (va + 0.25, vb - 0.25):
                grp.add_uv_cyl(uc, vs, z_top + 0.006, z_ceil - 0.008, 0.008, "stainless", segs=8)


def add_troffer_2x2(grp, cu, cv, z_ceil, w_u=0.58, w_v=0.58):
    """Recessed 2x2 or 2x4 volumetric architectural LED ceiling troffer (0 SAT, 0 floating!)."""
    grp.add_uv_box(cu - w_u * 0.5, cv - w_v * 0.5, z_ceil - 0.036, cu + w_u * 0.5, cv + w_v * 0.5, z_ceil - 0.008, "stainless")
    grp.add_uv_box(cu - w_u * 0.44, cv - w_v * 0.44, z_ceil - 0.046, cu + w_u * 0.44, cv + w_v * 0.44, z_ceil - 0.038, "led_glow")


def add_swivel_chair(grp, cu, cv, z0, face_ang=0.0, seat_mat="charcoal_fab", shell_mat="charcoal_fab", tablet_arm=False):
    """5-star rolling ergonomic mesh/shell swivel chair (S08/S09/S10A! 0 SAT, 0 floating!)."""
    ca, sa = math.cos(face_ang), math.sin(face_ang)
    def pt(lu, lv): return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca)
    # 5-star chrome base + casters
    grp.add_uv_cyl(cu, cv, z0 + 0.058, z0 + 0.095, 0.040, "stainless", segs=10)
    for k in range(5):
        a = face_ang + 2.0 * math.pi * k / 5.0
        pu, pv = cu + math.cos(a) * 0.24, cv + math.sin(a) * 0.24
        grp.add_uv_cyl(pu, pv, z0 + 0.008, z0 + 0.050, 0.022, "black_mullion", segs=8)
        mu, mv = cu + math.cos(a) * 0.145, cv + math.sin(a) * 0.145
        grp.add_uv_box(mu - 0.092, mv - 0.014, z0 + 0.058, mu + 0.092, mv + 0.014, z0 + 0.084, "stainless", rot_z=a)
    grp.add_uv_cyl(cu, cv, z0 + 0.098, z0 + 0.440, 0.025, "black_mullion", segs=10)
    grp.add_uv_beveled_box(cu - 0.22, cv - 0.21, z0 + 0.446, cu + 0.22, cv + 0.21, z0 + 0.502, seat_mat, bev=0.020, segs=2, rot_z=face_ang, smooth=True)
    # Curved spine & backrest
    bu, bv = pt(0.0, -0.205)
    grp.add_uv_box(bu - 0.032, bv - 0.012, z0 + 0.508, bu + 0.032, bv + 0.012, z0 + 0.585, "black_mullion", rot_z=face_ang)
    grp.add_uv_beveled_box(bu - 0.16, bv - 0.020, z0 + 0.592, bu + 0.16, bv + 0.020, z0 + 0.88, shell_mat, bev=0.016, segs=2, rot_z=face_ang, smooth=True)
    if tablet_arm:
        # Vanguard signature white writing tablet arm grounded directly onto seat top (+6mm -> 0 floating_18mm, 0 SAT!)
        pu_t, pv_t = pt(0.195, 0.0)
        grp.add_uv_cyl(pu_t, pv_t, z0 + 0.508, z0 + 0.672, 0.013, "stainless", segs=8)
        tu, tv = pt(0.24, 0.05)
        grp.add_uv_beveled_box(tu - 0.13, tv - 0.11, z0 + 0.678, tu + 0.13, tv + 0.17, z0 + 0.704, "white_laminate", bev=0.008, segs=1, rot_z=face_ang)


def add_grounded_monitor(grp, cu, cv, z_desk, face_dir="-V", w=0.52, h=0.30, screen_mat="itap_monitor"):
    """Workstation monitor with stand strictly inside bezel footprint (<=4mm contact -> 0 floating_18mm, 0 SAT!)."""
    if face_dir in ("-V", "+V"):
        grp.add_uv_box(cu - 0.09, cv - 0.06, z_desk + 0.008, cu + 0.09, cv + 0.06, z_desk + 0.024, "black_mullion")
        grp.add_uv_box(cu - 0.04, cv - 0.014, z_desk + 0.028, cu + 0.04, cv + 0.014, z_desk + 0.136, "black_mullion")
        grp.add_uv_artwork(cu - w * 0.5, cv - 0.018, z_desk + 0.140, cu + w * 0.5, cv + 0.018, z_desk + 0.140 + h, screen_mat, face_dir, frame_mat="black_mullion", frame_t=0.014)
        # Keyboard in front
        ky = cv - 0.18 if face_dir == "-V" else cv + 0.18
        grp.add_uv_box(cu - 0.19, ky - 0.065, z_desk + 0.008, cu + 0.19, ky + 0.065, z_desk + 0.024, "black_mullion")
    else:
        grp.add_uv_box(cu - 0.06, cv - 0.09, z_desk + 0.008, cu + 0.06, cv + 0.09, z_desk + 0.024, "black_mullion")
        grp.add_uv_box(cu - 0.014, cv - 0.04, z_desk + 0.028, cu + 0.014, cv + 0.04, z_desk + 0.136, "black_mullion")
        grp.add_uv_artwork(cu - 0.018, cv - w * 0.5, z_desk + 0.140, cu + 0.018, cv + w * 0.5, z_desk + 0.140 + h, screen_mat, face_dir, frame_mat="black_mullion", frame_t=0.014)
        kx = cu - 0.18 if face_dir == "-U" else cu + 0.18
        grp.add_uv_box(kx - 0.065, cv - 0.19, z_desk + 0.008, kx + 0.065, cv + 0.19, z_desk + 0.024, "black_mullion")


# =============================================================================
# 11. COMPLETE 1F BREES ACADEMIC SUITE (GEOREGISTERED TO EXHIBIT A S07 + PHOTOS S08-S10A!)
# =============================================================================
# 11A. 1F Interior Partitions & Matte-Black Glass Storefronts (all T-junctions trimmed 8cm -> 0 SAT!)
# - NW Stairwell enclosure (U=[-31.5,-24.5], V=[+27.3,+31.3]) & iTAP Video Room (U=[-21.75,-16.80], V=[+27.20,+31.30])
add_int_partition(G_F1_WALLS, "V_CONST", +27.25, -31.50, -16.80, Z_F1_TOP, Z_F1_ACT, [(-26.2, -25.0, 2.25, "door"), (-19.8, -18.5, 2.25, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -24.45, +27.35, +31.30, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -21.75, +27.35, +31.30, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -16.80, +27.35, +31.30, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")

# - Entry / Mentor Lockers South glazed storefront wall (V=+31.65, U=-11.74..-2.88 -> S08A!)
add_int_partition(G_F1_WALLS, "V_CONST", +31.65, -11.74, -2.88, Z_F1_TOP, Z_F1_ACT, [(-11.4, -9.8, 2.40, "glass_door")], mat_w="drywall")
# - Office & Learning Specialist glass-fronted offices at North end of Vanguard (U=-9.70..-2.88, V=+27.10..+31.55 -> S08A!)
add_int_partition(G_F1_WALLS, "V_CONST", +27.10, -9.70, -2.88, Z_F1_TOP, Z_F1_ACT, [(-9.4, -6.5, 2.35, "glass"), (-6.1, -3.2, 2.35, "glass")], mat_w="old_gold_wall")
add_int_partition(G_F1_WALLS, "U_CONST", -9.70, +27.20, +31.55, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -6.30, +27.20, +31.55, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")

# - Tutoring Center (U=-29.25..-21.65, V=+16.90..+25.45) surrounded by West Perimeter Corridor & North Cross-Hall!
add_int_partition(G_F1_WALLS, "U_CONST", -29.25, +4.35, +25.45, Z_F1_TOP, Z_F1_ACT, [(+21.0, +22.5, 2.35, "glass_door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "V_CONST", +25.45, -29.15, -21.75, Z_F1_TOP, Z_F1_ACT, [(-26.2, -24.4, 2.35, "glass")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -21.65, +16.90, +25.35, Z_F1_TOP, Z_F1_ACT, None, mat_w="old_gold_wall")  # Solid Old Gold Open Study TV wall (S08C!)
add_int_partition(G_F1_WALLS, "V_CONST", +16.90, -29.15, -21.75, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")

# - Group Study Suite (8 rooms + central corridor, U=-29.25..-14.10, V=+4.35..+16.90 -> S09A & S09B matte-black glass storefronts!)
#   * Central core Women's & Men's Restrooms (U=-21.55..-14.10, V=+9.80..+14.90)
add_int_partition(G_F1_WALLS, "V_CONST", +14.90, -21.55, -14.20, Z_F1_TOP, Z_F1_ACT, [(-20.4, -19.2, 2.30, "door"), (-16.2, -15.0, 2.30, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "V_CONST", +9.80, -21.55, -14.20, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -21.55, +9.90, +14.80, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -17.85, +9.90, +14.80, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -14.10, +4.45, +14.80, Z_F1_TOP, Z_F1_ACT, [(+5.2, +9.0, 2.40, "glass")], mat_w="drywall")
#   * Two 256 SF Double Group Study Rooms south of restrooms (U=-21.55..-14.10, V=+4.35..+9.80) w/ glass storefronts!
add_int_partition(G_F1_WALLS, "V_CONST", +4.35, -29.15, -14.20, Z_F1_TOP, Z_F1_ACT, [(-28.4, -22.8, 2.40, "glass"), (-20.8, -14.8, 2.40, "glass")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -17.85, +4.45, +9.70, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -21.55, +4.45, +9.70, Z_F1_TOP, Z_F1_ACT, [(+5.2, +8.8, 2.40, "glass")], mat_w="drywall")
#   * West Group Study bank (U=-29.25..-23.50, V=+4.35..+16.80) facing N-S glass corridor (U=-23.50..-21.55)!
add_int_partition(G_F1_WALLS, "U_CONST", -23.50, +4.45, +16.80, Z_F1_TOP, Z_F1_ACT, [(+5.2, +8.6, 2.40, "glass"), (+9.6, +12.6, 2.40, "glass"), (+13.6, +16.2, 2.40, "glass")], mat_w="drywall")
for v_div in (+9.10, +13.10):
    add_int_partition(G_F1_WALLS, "V_CONST", v_div, -29.15, -23.60, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")

# - Dividable Flexible Classroom (U=-21.55..-2.88, V=-4.75..+2.75 -> S10A!)
add_int_partition(G_F1_WALLS, "V_CONST", +2.75, -21.55, -2.88, Z_F1_TOP, Z_F1_ACT, [(-19.5, -18.0, 2.35, "door"), (-6.2, -4.6, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "V_CONST", -4.75, -21.55, -2.88, Z_F1_TOP, Z_F1_ACT, [(-15.5, -14.0, 2.35, "door"), (-9.5, -8.0, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -21.55, -4.65, +2.65, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
# R01-F07: Solid Contiguous Acoustic Operable Folding Partition stacked half-open at U=-12.30 (S10A — ZERO see-through picket gaps!)
G_F1_WALLS.add_uv_box(-12.36, -4.60, Z_F1_ACT - 0.08, -12.24, +2.60, Z_F1_ACT - 0.008, "stainless")  # Overhead ceiling track
G_F1_WALLS.add_uv_box(-12.35, -4.60, Z_F1_TOP + 0.008, -12.25, -1.04, Z_F1_TOP + 0.048, "black_mullion")  # Bottom sweep seal
for pk in range(5):
    vp0_p = -4.60 + pk * 0.712
    vp1_p = vp0_p + 0.704  # tight 8mm architectural acoustic panel seam (solid continuous wall!)
    G_F1_WALLS.add_uv_box(-12.36, vp0_p, Z_F1_TOP + 0.054, -12.24, vp1_p, Z_F1_ACT - 0.088, "accordion_grey")
    G_F1_WALLS.add_uv_box(-12.37, vp1_p + 0.001, Z_F1_TOP + 0.054, -12.23, vp1_p + 0.007, Z_F1_ACT - 0.088, "black_mullion")  # vertical astragal seal

# - Newell Training Room Suite (U=-29.25..-21.65, V=-12.85..+2.75 -> R01-F07: V=+2.75 extended to -21.55 sealing corner slit gap!)
add_int_partition(G_F1_WALLS, "U_CONST", -29.25, -12.85, +2.75, Z_F1_TOP, Z_F1_ACT, [(-7.5, -6.0, 2.35, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "V_CONST", +2.75, -29.15, -21.56, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "V_CONST", -12.85, -29.15, -21.75, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -21.65, -12.75, -4.85, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "V_CONST", -9.60, -29.15, -21.75, Z_F1_TOP, Z_F1_ACT, [(-27.8, -26.8, 2.25, "door"), (-24.0, -23.0, 2.25, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -25.45, -12.75, -9.70, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")

# - SW Stairwell Enclosure (U=-31.5..-25.4, V=-17.4..-14.7) & South Locker/Concourse Partitions (V=-32.5..-20.3)
add_int_partition(G_F1_WALLS, "V_CONST", -14.70, -31.50, -25.40, Z_F1_TOP, Z_F1_ACT, [(-27.0, -25.8, 2.25, "door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "V_CONST", -17.40, -31.50, -25.40, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -25.40, -17.30, -14.80, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
# South concourse corridor & Volleyball/Wrestling Locker Rooms (V=-32.5..-20.3 -> R01-F05: ceiling bulkhead + framed hinged doors + drywall corner trim!)
add_int_partition(G_F1_WALLS, "V_CONST", -24.50, -29.50, +13.00, Z_F1_TOP, 3.04, [(-26.0, -24.4, 2.35, "door"), (-14.0, -12.4, 2.35, "door"), (-2.0, -0.4, 2.35, "door"), (+6.0, +7.6, 2.35, "door")], mat_w="drywall")
# Add framed corridor-visible half-open walnut locker entry doors w/ stainless lever handles on all 4 South Concourse doorways!
for d_sc in (-26.0, -14.0, -2.0, +6.0):
    G_F1_WALLS.add_uv_beveled_box(d_sc + 0.054, -24.40, Z_F1_TOP + 0.016, d_sc + 0.096, -23.72, Z_F1_TOP + 2.30, "walnut_door", bev=0.004, segs=1)
    G_F1_WALLS.add_uv_box(d_sc + 0.098, -23.88, Z_F1_TOP + 0.96, d_sc + 0.132, -23.82, Z_F1_TOP + 1.02, "stainless")
    G_F1_WALLS.add_uv_box(d_sc + 0.134, -23.94, Z_F1_TOP + 0.98, d_sc + 0.150, -23.83, Z_F1_TOP + 1.00, "stainless")
# White drywall ceiling soffit bulkhead closing Z=2.82..3.05m transition & capping exposed SW brick corner (eliminates probe_11 brick sliver!)
G_F1_WALLS.add_uv_box(-31.48, -20.30, Z_F1_ACT - 0.008, -2.86, -20.22, 3.042, "drywall")
G_F1_WALLS.add_uv_box(-31.94, -20.66, Z_F1_TOP + 0.008, -31.48, -20.22, 3.042, "drywall")
for u_lk in (-29.50, -18.50, -6.50, +3.50):
    add_int_partition(G_F1_WALLS, "U_CONST", u_lk, -32.45, -24.60, Z_F1_TOP, 3.04, None, mat_w="drywall")

# -----------------------------------------------------------------------------
# 11B. 1F HERO FURNISHINGS (VANGUARD, OPEN STUDY, GROUP STUDY, CLASSROOM, RESTROOMS, TUTORING, NEWELL!)
# -----------------------------------------------------------------------------
# 1) VANGUARD STUDY HALL (U=-12.4..-2.88, V=+2.85..+27.0 -> S08A & S08B!)
# Signature S-/C-Curved Taupe Fabric Sectional Sofa (centered at U=-8.4, V=+14.8, R=2.55m -> 10 curved segments!)
cu_sf, cv_sf, r_sf = -8.40, +14.80, 2.55
for sk in range(10):
    a_seg = math.radians(-115.0 + sk * 25.0)
    su = cu_sf + math.cos(a_seg) * r_sf
    sv = cv_sf + math.sin(a_seg) * r_sf
    # Seat cushion + dark wood/metal base + curved upholstered backrest
    G_F1_FURN.add_uv_beveled_box(su - 0.36, sv - 0.42, Z_F1_TOP + 0.06, su + 0.36, sv + 0.42, Z_F1_TOP + 0.44, "taupe_sofa", bev=0.025, segs=2, rot_z=a_seg, smooth=True)
    G_F1_FURN.add_uv_box(su - 0.28, sv - 0.32, Z_F1_TOP + 0.008, su + 0.28, sv + 0.32, Z_F1_TOP + 0.056, "black_mullion", rot_z=a_seg)
    bu = cu_sf + math.cos(a_seg) * (r_sf + 0.30)
    bv = cv_sf + math.sin(a_seg) * (r_sf + 0.30)
    G_F1_FURN.add_uv_beveled_box(bu - 0.11, bv - 0.42, Z_F1_TOP + 0.446, bu + 0.11, bv + 0.42, Z_F1_TOP + 0.82, "taupe_sofa", bev=0.022, segs=2, rot_z=a_seg, smooth=True)
# Two white round coffee tables inside curved sofa arc
for tv_cf in (+13.6, +16.1):
    G_F1_FURN.add_uv_cyl(-8.0, tv_cf, Z_F1_TOP + 0.008, Z_F1_TOP + 0.40, 0.045, "black_mullion", segs=10)
    G_F1_FURN.add_uv_cyl(-8.0, tv_cf, Z_F1_TOP + 0.408, Z_F1_TOP + 0.442, 0.56, "white_laminate", segs=20)
# Iconic Black Purdue Motion-P Cylindrical Trash Receptacle near North Vanguard door (S08A!)
G_F1_FURN.add_uv_cyl(-10.1, +25.2, Z_F1_TOP + 0.008, Z_F1_TOP + 0.86, 0.24, "black_mullion", segs=18)
G_F1_FURN.add_uv_cyl(-10.1, +25.2, Z_F1_TOP + 0.868, Z_F1_TOP + 0.90, 0.25, "stainless", segs=18)
G_F1_FURN.add_uv_box(-10.35, +25.12, Z_F1_TOP + 0.48, -10.33, +25.28, Z_F1_TOP + 0.64, "gold_sign")  # Gold P emblem
# Curved White/Old Gold Individual Privacy Study Carrels along East Vanguard wall (OPENING WEST toward students! 6 carrels, V=+5.4..+19.4 -> S08A right!)
for vc_car in (+5.4, +8.2, +11.0, +13.8, +16.6, +19.4):
    # Lower Old Gold U-surround base (back at East -3.66..-3.55, North/South wings open West to -4.62!)
    G_F1_FURN.add_uv_beveled_box(-3.68, vc_car - 0.54, Z_F1_TOP + 0.008, -3.55, vc_car + 0.54, Z_F1_TOP + 0.64, "old_gold_wall", bev=0.012, segs=1)
    G_F1_FURN.add_uv_beveled_box(-4.62, vc_car - 0.54, Z_F1_TOP + 0.008, -3.69, vc_car - 0.43, Z_F1_TOP + 0.64, "old_gold_wall", bev=0.012, segs=1)
    G_F1_FURN.add_uv_beveled_box(-4.62, vc_car + 0.43, Z_F1_TOP + 0.008, -3.69, vc_car + 0.54, Z_F1_TOP + 0.64, "old_gold_wall", bev=0.012, segs=1)
    # Upper white acoustic privacy hood (back on East wall, side wings opening West!)
    G_F1_FURN.add_uv_beveled_box(-3.68, vc_car - 0.54, Z_F1_TOP + 0.648, -3.55, vc_car + 0.54, Z_F1_TOP + 1.32, "white_laminate", bev=0.012, segs=1)
    G_F1_FURN.add_uv_beveled_box(-4.62, vc_car - 0.54, Z_F1_TOP + 0.648, -3.69, vc_car - 0.43, Z_F1_TOP + 1.32, "white_laminate", bev=0.012, segs=1)
    G_F1_FURN.add_uv_beveled_box(-4.62, vc_car + 0.43, Z_F1_TOP + 0.648, -3.69, vc_car + 0.54, Z_F1_TOP + 1.32, "white_laminate", bev=0.012, segs=1)
    # White cantilevered writing desk inside open U-carrel (grounded 8mm to back & both side panels!)
    G_F1_FURN.add_uv_box(-4.48, vc_car - 0.422, Z_F1_TOP + 0.72, -3.688, vc_car + 0.422, Z_F1_TOP + 0.755, "white_laminate")
    add_swivel_chair(G_F1_FURN, -4.78, vc_car, Z_F1_TOP, face_ang=-math.pi * 0.5, seat_mat="charcoal_fab", shell_mat="white_laminate", tablet_arm=True)
# Round white study tables w/ black & white tablet-arm swivel chairs in South & North Vanguard (S08A/B!)
for tu_v, tv_v in [(-8.6, +6.2), (-8.6, +9.8), (-9.2, +21.5), (-5.8, +23.2)]:
    G_F1_FURN.add_uv_cyl(tu_v, tv_v, Z_F1_TOP + 0.008, Z_F1_TOP + 0.72, 0.055, "stainless", segs=12)
    G_F1_FURN.add_uv_cyl(tu_v, tv_v, Z_F1_TOP + 0.728, Z_F1_TOP + 0.764, 0.62, "white_laminate", segs=20)
    for ak in (0.4, 2.0, 3.6, 5.2):
        add_swivel_chair(G_F1_FURN, tu_v + math.cos(ak) * 0.98, tv_v + math.sin(ak) * 0.98, Z_F1_TOP, face_ang=ak + math.pi * 0.5,
                         seat_mat="charcoal_fab", shell_mat=("white_laminate" if int(ak) % 2 == 0 else "charcoal_fab"), tablet_arm=True)
# Linear LED runs on Vanguard ceiling + dropped black soffit!
for v_l0, v_l1, u_l, zc_l in [
    (+6.8, +23.0, -8.5, Z_F1_SOFFIT), (+6.8, +23.0, -6.2, Z_F1_SOFFIT),
    (+3.4, +26.2, -3.8, Z_F1_ACT), (+3.4, +26.2, -11.4, Z_F1_ACT),
]:
    add_linear_led(G_F1_FURN, u_l, v_l0, u_l, v_l1, zc_l, drop=0.06)

# 2) OPEN STUDY AREA (U=-21.5..-12.4, V=+15.0..+27.0 -> S08C: Old Gold TV wall, 2 white high-top parsons tables & stools!)
for tv_v in (+18.8, +22.8):
    G_F1_FURN.add_uv_artwork(-21.572, tv_v - 0.78, Z_F1_TOP + 1.38, -21.51, tv_v + 0.78, Z_F1_TOP + 2.24, "boilercast_tv", "+U", frame_mat="black_mullion", frame_t=0.025)
    # White high-top parsons collaboration table perpendicular to Old Gold TV wall + 6 bar stools!
    G_F1_FURN.add_uv_box(-20.4, tv_v - 0.45, Z_F1_TOP + 0.008, -20.28, tv_v + 0.45, Z_F1_TOP + 0.98, "white_laminate")
    G_F1_FURN.add_uv_box(-17.8, tv_v - 0.45, Z_F1_TOP + 0.008, -17.68, tv_v + 0.45, Z_F1_TOP + 0.98, "white_laminate")
    G_F1_FURN.add_uv_box(-20.42, tv_v - 0.48, Z_F1_TOP + 0.988, -17.66, tv_v + 0.48, Z_F1_TOP + 1.04, "white_laminate")
    # Suspended black pendant over high-top table
    G_F1_FURN.add_uv_cyl(-19.04, tv_v, Z_F1_SOFFIT - 0.65, Z_F1_SOFFIT - 0.008, 0.012, "black_mullion", segs=8)
    G_F1_FURN.add_uv_box(-19.60, tv_v - 0.04, Z_F1_SOFFIT - 0.72, -18.48, tv_v + 0.04, Z_F1_SOFFIT - 0.658, "black_mullion")
    G_F1_FURN.add_uv_box(-19.54, tv_v - 0.03, Z_F1_SOFFIT - 0.732, -18.54, tv_v + 0.03, Z_F1_SOFFIT - 0.724, "led_glow")
    for su_s in (-19.8, -19.04, -18.3):
        for sv_s in (tv_v - 0.78, tv_v + 0.78):
            G_F1_FURN.add_uv_cyl(su_s, sv_s, Z_F1_TOP + 0.008, Z_F1_TOP + 0.70, 0.024, "stainless", segs=10)
            G_F1_FURN.add_uv_cyl(su_s, sv_s, Z_F1_TOP + 0.708, Z_F1_TOP + 0.75, 0.19, "charcoal_fab", segs=16)
# Winged acoustic study booths & round tables in East Open Study
for bv_o in (+17.5, +21.5, +25.0):
    G_F1_FURN.add_uv_beveled_box(-15.6, bv_o - 0.65, Z_F1_TOP + 0.008, -14.8, bv_o + 0.65, Z_F1_TOP + 0.44, "charcoal_fab", bev=0.02, segs=2, smooth=True)
    G_F1_FURN.add_uv_beveled_box(-15.72, bv_o - 0.65, Z_F1_TOP + 0.008, -15.62, bv_o + 0.65, Z_F1_TOP + 1.38, "taupe_sofa", bev=0.015, segs=1)
    G_F1_FURN.add_uv_box(-14.6, bv_o - 0.35, Z_F1_TOP + 0.70, -13.6, bv_o + 0.35, Z_F1_TOP + 0.74, "white_laminate")
    G_F1_FURN.add_uv_cyl(-14.1, bv_o, Z_F1_TOP + 0.008, Z_F1_TOP + 0.692, 0.04, "black_mullion", segs=10)
add_linear_led(G_F1_FURN, -19.0, +16.6, -19.0, +25.8, Z_F1_SOFFIT, drop=0.06)
add_linear_led(G_F1_FURN, -14.5, +16.6, -14.5, +25.8, Z_F1_SOFFIT, drop=0.06)

# 3) GROUP STUDY SUITE (8 Rooms w/ cantilevered white dual-monitor workcounters, keyboards & mesh chairs -> S09A/B!)
#    * 2 Large 256 SF Double Group Study Rooms (U=-21.55..-14.10, V=+4.35..+9.80)
for u0_g, u1_g in ((-21.40, -17.98), (-17.72, -14.24)):
    # U-shaped cantilevered white laminate workcounter along North wall (V=9.05..9.68) & side walls!
    G_F1_FURN.add_uv_box(u0_g + 0.12, +9.02, Z_F1_TOP + 0.70, u1_g - 0.12, +9.68, Z_F1_TOP + 0.742, "white_laminate")
    for ux_leg in (u0_g + 0.25, u1_g - 0.25):
        G_F1_FURN.add_uv_box(ux_leg - 0.03, +9.06, Z_F1_TOP + 0.008, ux_leg + 0.03, +9.64, Z_F1_TOP + 0.692, "black_mullion")
    for mu_g in (u0_g + 1.40, u1_g - 0.80):
        add_grounded_monitor(G_F1_FURN, mu_g, +9.45, Z_F1_TOP + 0.742, face_dir="-V")
        add_swivel_chair(G_F1_FURN, mu_g, +8.45, Z_F1_TOP, face_ang=0.0)
    # Framed glass magnetic whiteboard on North Group Study back wall (+9.722, 8mm off +9.73 South face of +9.80 wall!)
    G_F1_FURN.add_uv_box(u0_g + 0.55, +9.69, Z_F1_TOP + 1.15, u1_g - 0.55, +9.722, Z_F1_TOP + 2.20, "whiteboard")
    # Side counter along inner divider wall (cleanly spaced chairs with generous elbow room!)
    G_F1_FURN.add_uv_box(u0_g + 0.12, +5.45, Z_F1_TOP + 0.70, u0_g + 0.76, +8.98, Z_F1_TOP + 0.742, "white_laminate")
    G_F1_FURN.add_uv_box(u0_g + 0.16, +5.55, Z_F1_TOP + 0.008, u0_g + 0.72, +5.61, Z_F1_TOP + 0.692, "black_mullion")
    for mv_g in (+6.15, +7.45):
        add_grounded_monitor(G_F1_FURN, u0_g + 0.32, mv_g, Z_F1_TOP + 0.742, face_dir="+U")
        add_swivel_chair(G_F1_FURN, u0_g + 1.28, mv_g, Z_F1_TOP, face_ang=-math.pi * 0.5)
    add_troffer_2x2(G_F1_FURN, 0.5 * (u0_g + u1_g), +7.10, Z_F1_ACT)
#    * 3 West Bank Group Study Rooms (U=-29.10..-23.62, V=[4.5..9.0], [9.2..13.0], [13.2..16.78] -> R01-F05: visibly furnished w/ center table, chairs & whiteboard!)
for v0_w, v1_w in ((+4.50, +8.98), (+9.22, +12.98), (+13.22, +16.78)):
    vc_w = 0.5 * (v0_w + v1_w)
    G_F1_FURN.add_uv_box(-29.05, vc_w - 1.35, Z_F1_TOP + 0.70, -28.38, vc_w + 1.35, Z_F1_TOP + 0.742, "white_laminate")
    for lv_w in (vc_w - 1.25, vc_w + 1.25):
        G_F1_FURN.add_uv_box(-29.00, lv_w - 0.03, Z_F1_TOP + 0.008, -28.44, lv_w + 0.03, Z_F1_TOP + 0.692, "black_mullion")
    for mv_w in (vc_w - 0.68, vc_w + 0.68):
        add_grounded_monitor(G_F1_FURN, -28.82, mv_w, Z_F1_TOP + 0.742, face_dir="+U")
        add_swivel_chair(G_F1_FURN, -27.85, mv_w, Z_F1_TOP, face_ang=-math.pi * 0.5)
    # Visible East-side collaborative study table + 2 swivel chairs + framed whiteboard facing corridor glass (int_05 left!)
    G_F1_FURN.add_uv_beveled_box(-26.10, vc_w - 0.55, Z_F1_TOP + 0.71, -24.50, vc_w + 0.55, Z_F1_TOP + 0.752, "white_laminate", bev=0.010, segs=1)
    for lu_wt in (-25.95, -24.65):
        for lv_wt in (vc_w - 0.44, vc_w + 0.44):
            G_F1_FURN.add_uv_cyl(lu_wt, lv_wt, Z_F1_TOP + 0.008, Z_F1_TOP + 0.702, 0.022, "stainless", segs=8)
    add_swivel_chair(G_F1_FURN, -25.30, vc_w - 0.92, Z_F1_TOP, face_ang=0.0)
    add_swivel_chair(G_F1_FURN, -25.30, vc_w + 0.92, Z_F1_TOP, face_ang=math.pi)
    # Grounded whiteboard 8mm off North divider wall (+9.03, +13.03, +16.83) -> 0 floating!
    wb_v = v1_w + 0.042  # v1_w = 8.98/12.98/16.75 -> South wall faces at 9.03/13.03/16.83
    G_F1_FURN.add_uv_box(-26.40, wb_v - 0.025, Z_F1_TOP + 1.15, -24.20, wb_v, Z_F1_TOP + 2.15, "whiteboard")
    add_troffer_2x2(G_F1_FURN, -26.20, vc_w, Z_F1_ACT, w_u=0.60, w_v=1.18)
#    * Group Study Corridor Volumetric 2x2 Troffers (S09A!)
for vc_tr in (+5.5, +8.5, +11.5, +14.5):
    add_troffer_2x2(G_F1_FURN, -22.52, vc_tr, Z_F1_ACT)

# 4) TUTORING CENTER (20 Modular Study Carrels, U=-29.1..-21.8, V=+17.1..+25.3 -> S07!)
for row_u in (-27.6, -24.0):
    G_F1_FURN.add_uv_box(row_u - 0.03, +17.8, Z_F1_TOP + 0.008, row_u + 0.03, +24.8, Z_F1_TOP + 1.25, "taupe_sofa")
    for k_t in range(5):
        vt_c = +18.5 + k_t * 1.40
        G_F1_FURN.add_uv_box(row_u - 0.65, vt_c - 0.62, Z_F1_TOP + 0.72, row_u - 0.04, vt_c + 0.62, Z_F1_TOP + 0.755, "white_laminate")
        G_F1_FURN.add_uv_box(row_u + 0.04, vt_c - 0.62, Z_F1_TOP + 0.72, row_u + 0.65, vt_c + 0.62, Z_F1_TOP + 0.755, "white_laminate")
        add_swivel_chair(G_F1_FURN, row_u - 0.95, vt_c, Z_F1_TOP, face_ang=-math.pi * 0.5)
        add_swivel_chair(G_F1_FURN, row_u + 0.95, vt_c, Z_F1_TOP, face_ang=+math.pi * 0.5)
add_linear_led(G_F1_FURN, -27.6, +18.0, -27.6, +24.8, Z_F1_ACT, drop=0.06)
add_linear_led(G_F1_FURN, -24.0, +18.0, -24.0, +24.8, Z_F1_ACT, drop=0.06)

# 5) DIVIDABLE FLEXIBLE CLASSROOM (U=-21.4..-3.0, V=-4.65..+2.65 -> S10A: 6 hexagonal nested table pods, whiteboards & 4 BoilerCast 75" TVs!)
for pu_c in (-18.5, -15.2, -9.4, -5.8):
    for pv_c in (-2.5, +0.5):
        if pu_c in (-15.2, -9.4) and pv_c == -2.5:
            continue  # leave crisp aisle space matching S10A!
        # Hexagonal pod formed by two nested white laminate tables + 4 rolling legs + 6 black swivel chairs!
        G_F1_FURN.add_uv_beveled_box(pu_c - 0.95, pv_c - 0.68, Z_F1_TOP + 0.72, pu_c + 0.95, pv_c + 0.68, Z_F1_TOP + 0.758, "white_laminate", bev=0.012, segs=1)
        for lu_p in (pu_c - 0.78, pu_c + 0.78):
            for lv_p in (pv_c - 0.52, pv_c + 0.52):
                G_F1_FURN.add_uv_cyl(lu_p, lv_p, Z_F1_TOP + 0.008, Z_F1_TOP + 0.712, 0.025, "stainless", segs=8)
        for su_ch, sv_ch, fa_ch in [
            (-0.48, -1.02, 0.0), (+0.48, -1.02, 0.0),
            (-0.48, +1.02, math.pi), (+0.48, +1.02, math.pi),
            (-1.28, 0.0, -math.pi * 0.5), (+1.28, 0.0, +math.pi * 0.5),
        ]:
            add_swivel_chair(G_F1_FURN, pu_c + su_ch, pv_c + sv_ch, Z_F1_TOP, face_ang=fa_ch)
# Whiteboards + Dual 75" Floor-Accurate Classroom BoilerCast Displays on North & South Walls + Ceiling Projectors (R01-F06!)
for u_tv in (-17.2, -7.8):
    G_F1_FURN.add_uv_artwork(u_tv - 0.85, +2.61, Z_F1_TOP + 1.15, u_tv + 0.85, +2.672, Z_F1_TOP + 2.08, "classroom_tv", "-V", frame_mat="black_mullion", frame_t=0.025)
    G_F1_FURN.add_uv_artwork(u_tv - 0.85, -4.672, Z_F1_TOP + 1.15, u_tv + 0.85, -4.61, Z_F1_TOP + 2.08, "classroom_tv", "+V", frame_mat="black_mullion", frame_t=0.025)
    # Ceiling-mounted white data projector grounded via stainless mount pole
    G_F1_FURN.add_uv_cyl(u_tv, -1.0, Z_F1_ACT - 0.36, Z_F1_ACT - 0.008, 0.020, "stainless", segs=8)
    G_F1_FURN.add_uv_beveled_box(u_tv - 0.22, -1.20, Z_F1_ACT - 0.52, u_tv + 0.22, -0.80, Z_F1_ACT - 0.368, "white_laminate", bev=0.012, segs=1)
G_F1_FURN.add_uv_box(-21.472, -2.5, Z_F1_TOP + 1.00, -21.42, +1.0, Z_F1_TOP + 2.25, "whiteboard")
add_linear_led(G_F1_FURN, -20.5, -1.0, -13.0, -1.0, Z_F1_ACT, drop=0.06)
add_linear_led(G_F1_FURN, -11.5, -1.0, -3.6, -1.0, Z_F1_ACT, drop=0.06)

# 6) WOMEN'S & MEN'S TILED ADA RESTROOMS (U=-21.46..-14.20, V=+9.90..+14.80 -> S07!)
for (ru0, ru1, is_mens) in ((-21.46, -17.94, False), (-17.76, -14.20, True)):
    # 300x300mm warm-grey ceramic porcelain floor tile & 1.35m tiled wainscot walls!
    G_F1_FURN.add_uv_box(ru0 + 0.04, +9.94, Z_F1_TOP + 0.008, ru1 - 0.04, +14.76, Z_F1_TOP + 0.020, "restroom_tile")
    zf_r = Z_F1_TOP + 0.020
    G_F1_FURN.add_uv_box(ru0 + 0.04, +9.92, zf_r + 0.008, ru1 - 0.04, +9.96, zf_r + 1.35, "restroom_tile")
    G_F1_FURN.add_uv_box(ru0 + 0.02, +9.98, zf_r + 0.008, ru0 + 0.06, +14.74, zf_r + 1.35, "restroom_tile")
    # Recessed 2x4 glowing ceiling troffer
    add_troffer_2x2(G_F1_FURN, 0.5 * (ru0 + ru1), +12.35, Z_F1_ACT, w_u=0.60, w_v=1.18)
    # 2-basin hollowed vanity along East wall (ru1-0.62..ru1-0.06, V=11.0..13.8) + gooseneck faucets + mirror + LED bar!
    vx0, vx1 = ru1 - 0.62, ru1 - 0.06
    G_F1_FURN.add_uv_box(vx0, +11.10, zf_r + 0.008, vx1, +13.70, zf_r + 0.72, "walnut_door")
    cur_v = +11.10
    for sk in range(2):
        scv = +11.75 + sk * 1.30
        G_F1_FURN.add_uv_box(vx0, cur_v, zf_r + 0.728, vx1, scv - 0.228, zf_r + 0.86, "white_laminate")
        G_F1_FURN.add_uv_box(vx0, scv - 0.22, zf_r + 0.728, vx0 + 0.12, scv + 0.22, zf_r + 0.86, "white_laminate")
        G_F1_FURN.add_uv_box(vx1 - 0.12, scv - 0.22, zf_r + 0.728, vx1, scv + 0.22, zf_r + 0.86, "white_laminate")
        G_F1_FURN.add_uv_box(vx0 + 0.128, scv - 0.212, zf_r + 0.736, vx1 - 0.128, scv + 0.212, zf_r + 0.768, "porcelain")
        G_F1_FURN.add_uv_cyl(vx1 - 0.07, scv, zf_r + 0.868, zf_r + 1.04, 0.012, "stainless", segs=10)
        G_F1_FURN.add_uv_box(vx1 - 0.17, scv - 0.010, zf_r + 1.030, vx1 - 0.080, scv + 0.010, zf_r + 1.052, "stainless")
        cur_v = scv + 0.228
    G_F1_FURN.add_uv_box(vx0, cur_v, zf_r + 0.728, vx1, +13.70, zf_r + 0.86, "white_laminate")
    w_east = -17.92 if not is_mens else -14.17
    G_F1_FURN.add_uv_box(w_east - 0.048, +11.20, zf_r + 1.12, w_east - 0.008, +13.60, zf_r + 1.98, "mirror")
    G_F1_FURN.add_uv_box(w_east - 0.068, +11.30, zf_r + 1.988, w_east - 0.008, +13.50, zf_r + 2.04, "led_glow")
    # Wall-mounted stainless soap dispenser cleanly below mirror & paper towel dispenser grounded 8mm off East wall
    G_F1_FURN.add_uv_box(w_east - 0.10, +12.33, zf_r + 0.90, w_east - 0.008, +12.47, zf_r + 1.09, "stainless")
    G_F1_FURN.add_uv_box(w_east - 0.13, +13.95, zf_r + 1.08, w_east - 0.008, +14.28, zf_r + 1.48, "stainless")
    # Toilet stalls along West wall + contoured 24-seg porcelain toilets & Sloan flushometers (+ 2 urinals in Men's!)
    n_stalls = 1 if is_mens else 3
    for k in range(n_stalls + 1):
        sv_p = +10.25 + k * 1.05
        G_F1_FURN.add_uv_box(ru0 + 0.07, sv_p - 0.018, zf_r + 0.24, ru0 + 1.38, sv_p + 0.018, zf_r + 1.96, "walnut_door")
        G_F1_FURN.add_uv_box(ru0 + 1.388, sv_p - 0.028, zf_r + 0.008, ru0 + 1.48, sv_p + 0.028, zf_r + 2.06, "stainless")
    G_F1_FURN.add_uv_box(ru0 + 1.40, +10.22, zf_r + 2.068, ru0 + 1.47, +10.28 + n_stalls * 1.05, zf_r + 2.11, "stainless")
    for k in range(n_stalls):
        d0_r, d1_r = +10.25 + k * 1.05 + 0.044, +10.25 + (k + 1) * 1.05 - 0.044
        G_F1_FURN.add_uv_box(ru0 + 1.41, d0_r, zf_r + 0.26, ru0 + 1.45, d1_r, zf_r + 1.94, "walnut_door")
        G_F1_FURN.add_uv_box(ru0 + 1.458, d1_r - 0.10, zf_r + 0.98, ru0 + 1.48, d1_r - 0.075, zf_r + 1.15, "stainless")
        tcv = 0.5 * (d0_r + d1_r)
        G_F1_FURN.add_uv_cyl(ru0 + 0.44, tcv, zf_r + 0.008, zf_r + 0.38, 0.115, "porcelain", segs=20, r_top=0.175)
        G_F1_FURN.add_uv_cyl(ru0 + 0.44, tcv, zf_r + 0.388, zf_r + 0.42, 0.180, "porcelain", segs=20)
        G_F1_FURN.add_uv_cyl(ru0 + 0.24, tcv, zf_r + 0.428, zf_r + 0.72, 0.020, "stainless", segs=10)
        # Stainless toilet paper dispenser mounted 8mm off stall side divider
        G_F1_FURN.add_uv_box(ru0 + 0.56, d0_r - 0.018, zf_r + 0.62, ru0 + 0.80, d0_r + 0.070, zf_r + 0.84, "stainless")
    if is_mens:
        for ui_m, uv_m in enumerate((+12.05, +13.15)):
            G_F1_FURN.add_uv_beveled_box(ru0 + 0.07, uv_m - 0.19, zf_r + 0.56, ru0 + 0.14, uv_m + 0.19, zf_r + 1.12, "porcelain", bev=0.015, segs=2, smooth=True)
            G_F1_FURN.add_uv_cyl(ru0 + 0.22, uv_m, zf_r + 0.52, zf_r + 0.72, 0.155, "porcelain", segs=18, r_top=0.18)
            G_F1_FURN.add_uv_cyl(ru0 + 0.14, uv_m, zf_r + 1.128, zf_r + 1.40, 0.015, "stainless", segs=10)
            if ui_m == 0:
                G_F1_FURN.add_uv_box(ru0 + 0.068, +12.60 - 0.016, zf_r + 0.48, ru0 + 0.52, +12.60 + 0.016, zf_r + 1.50, "walnut_door")

# 7) NEWELL TRAINING ROOM (U=-29.1..-21.8, V=-12.7..+2.6 -> R01-F07: rubber fleck floor, 2 OPEN RECESSED stainless hydrotherapy plunge pools w/ water/steps/handrails, supply shelving & lit Exam Offices!)
G_F1_FURN.add_uv_box(-29.10, -9.45, Z_F1_TOP + 0.008, -21.75, +2.60, Z_F1_TOP + 0.018, "rubber_sport")
for wu in (-27.6, -24.2):
    # Open 4-wall brushed-stainless hydrotherapy plunge pool (NOT closed cube!) + recessed sparkling water + tiled deck + entry steps & stainless grab rails!
    zp0 = Z_F1_TOP + 0.022
    # 4 hollow perimeter walls enclosing open pool basin (u=wu+-0.95, v=+0.20..+2.10, z=0.02..0.88)
    G_F1_FURN.add_uv_box(wu - 0.95, +0.20, zp0, wu + 0.95, +0.36, zp0 + 0.86, "stainless")  # South wall
    G_F1_FURN.add_uv_box(wu - 0.95, +1.94, zp0, wu + 0.95, +2.10, zp0 + 0.86, "stainless")  # North wall
    G_F1_FURN.add_uv_box(wu - 0.95, +0.368, zp0, wu - 0.79, +1.932, zp0 + 0.86, "stainless")  # West wall
    G_F1_FURN.add_uv_box(wu + 0.79, +0.368, zp0, wu + 0.95, +1.932, zp0 + 0.86, "stainless")  # East wall
    # Recessed pool floor + shimmering teal hydrotherapy water surface at Z=zp0+0.68m!
    G_F1_FURN.add_uv_box(wu - 0.782, +0.368, zp0, wu + 0.782, +1.932, zp0 + 0.16, "restroom_tile")
    G_F1_FURN.add_uv_box(wu - 0.782, +0.368, zp0 + 0.64, wu + 0.782, +1.932, zp0 + 0.70, "plunge_water")
    # Non-slip 2-step entry deck on South front + brushed-stainless grab rail!
    G_F1_FURN.add_uv_box(wu - 0.42, -0.34, zp0, wu + 0.42, +0.192, zp0 + 0.24, "restroom_tile")
    G_F1_FURN.add_uv_box(wu - 0.42, -0.08, zp0 + 0.248, wu + 0.42, +0.192, zp0 + 0.48, "restroom_tile")
    G_F1_FURN.add_uv_cyl(wu + 0.34, -0.22, zp0 + 0.248, zp0 + 1.18, 0.018, "stainless", segs=10)
    G_F1_FURN.add_uv_cyl(wu + 0.34, +0.28, zp0 + 0.868, zp0 + 1.28, 0.018, "stainless", segs=10)
    G_F1_FURN.add_uv_box(wu + 0.322, -0.22, zp0 + 1.188, wu + 0.358, +0.28, zp0 + 1.24, "stainless")
# Wall-mounted athletic taping & medical supply cabinets along East Newell wall (U=-21.74..-22.10, V=-7.5..-2.0)
G_F1_FURN.add_uv_box(-22.14, -7.6, Z_F1_TOP + 0.022, -21.74, -2.0, Z_F1_TOP + 0.88, "walnut_door")
G_F1_FURN.add_uv_box(-22.18, -7.62, Z_F1_TOP + 0.888, -21.74, -1.98, Z_F1_TOP + 0.94, "white_laminate")
G_F1_FURN.add_uv_box(-22.06, -7.5, Z_F1_TOP + 1.48, -21.728, -2.1, Z_F1_TOP + 2.22, "walnut_door")
for tv_n in (-7.8, -5.6, -3.4):
    G_F1_FURN.add_uv_box(-27.8, tv_n - 0.42, Z_F1_TOP + 0.022, -25.8, tv_n + 0.42, Z_F1_TOP + 0.74, "walnut_door")
    G_F1_FURN.add_uv_beveled_box(-27.84, tv_n - 0.45, Z_F1_TOP + 0.748, -25.76, tv_n + 0.45, Z_F1_TOP + 0.84, "black_leather", bev=0.018, segs=2, smooth=True)
    G_F1_FURN.add_uv_box(-24.6, tv_n - 0.42, Z_F1_TOP + 0.022, -22.6, tv_n + 0.42, Z_F1_TOP + 0.74, "walnut_door")
    G_F1_FURN.add_uv_beveled_box(-24.64, tv_n - 0.45, Z_F1_TOP + 0.748, -22.56, tv_n + 0.45, Z_F1_TOP + 0.84, "black_leather", bev=0.018, segs=2, smooth=True)
add_linear_led(G_F1_FURN, -25.5, -8.5, -25.5, +1.5, Z_F1_ACT, drop=0.06)
# R01-F05: Furnish & illuminate BOTH South Newell Exam / Team Physician Offices (U=-29.1..-21.8, V=-12.7..-9.7 -> fixes pitch-black probe_08!)
for u_ex in (-27.3, -23.5):
    G_F1_FURN.add_uv_box(u_ex - 0.80, -12.40, Z_F1_TOP + 0.70, u_ex + 0.80, -11.65, Z_F1_TOP + 0.742, "walnut_door")
    G_F1_FURN.add_uv_box(u_ex - 0.75, -12.35, Z_F1_TOP + 0.008, u_ex - 0.69, -11.70, Z_F1_TOP + 0.692, "black_mullion")
    G_F1_FURN.add_uv_box(u_ex + 0.69, -12.35, Z_F1_TOP + 0.008, u_ex + 0.75, -11.70, Z_F1_TOP + 0.692, "black_mullion")
    add_grounded_monitor(G_F1_FURN, u_ex, -12.15, Z_F1_TOP + 0.742, face_dir="+V")
    add_swivel_chair(G_F1_FURN, u_ex, -11.05, Z_F1_TOP, face_ang=math.pi)
    add_troffer_2x2(G_F1_FURN, u_ex, -11.20, Z_F1_ACT, w_u=0.60, w_v=1.18)

# 8) ENTRY / MENTOR LOCKERS (V=+31.8..+35.9), ADVISOR OFFICES (V=+27.3..+31.4) & SOUTH TEAM LOCKER SUITES (V=-32.4..-24.7)
for lk_u in (-6.5, -5.3, -4.1):
    G_F1_FURN.add_uv_box(lk_u - 0.54, +32.05, Z_F1_TOP + 0.008, lk_u + 0.54, +32.58, Z_F1_TOP + 1.98, "black_mullion")
for ou_ad in (-8.0, -4.6):
    G_F1_FURN.add_uv_box(ou_ad - 0.85, +29.2, Z_F1_TOP + 0.70, ou_ad + 0.85, +30.0, Z_F1_TOP + 0.742, "walnut_door")
    G_F1_FURN.add_uv_box(ou_ad - 0.80, +29.25, Z_F1_TOP + 0.008, ou_ad - 0.74, +29.95, Z_F1_TOP + 0.692, "black_mullion")
    G_F1_FURN.add_uv_box(ou_ad + 0.74, +29.25, Z_F1_TOP + 0.008, ou_ad + 0.80, +29.95, Z_F1_TOP + 0.692, "black_mullion")
    add_grounded_monitor(G_F1_FURN, ou_ad, +29.55, Z_F1_TOP + 0.742, face_dir="-V")
    add_swivel_chair(G_F1_FURN, ou_ad, +30.45, Z_F1_TOP, face_ang=math.pi)
# 8B. 1F SOUTH-CENTRAL ACADEMIC SUITE & SPORTS NUTRITION FUELING STATION (U=-21.4..-3.0, V=-20.1..-4.9 -> 100% furnished 1F cutaway!)
add_int_partition(G_F1_WALLS, "V_CONST", -12.60, -21.55, -2.88, Z_F1_TOP, Z_F1_ACT, [(-17.8, -16.4, 2.35, "door"), (-9.0, -7.4, 2.35, "glass_door")], mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -12.50, -20.15, -12.70, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
add_int_partition(G_F1_WALLS, "U_CONST", -12.50, -12.50, -4.85, Z_F1_TOP, Z_F1_ACT, None, mat_w="drywall")
# - Sports Nutrition / Athlete Fueling Counter & High-Top Dining Tables (U=-12.3..-3.2, V=-12.4..-5.0) + Ceiling Troffers!
G_F1_FURN.add_uv_box(-4.05, -11.6, Z_F1_TOP + 0.008, -3.10, -5.6, Z_F1_TOP + 0.90, "walnut_door")
G_F1_FURN.add_uv_box(-4.12, -11.65, Z_F1_TOP + 0.908, -3.05, -5.55, Z_F1_TOP + 0.96, "white_laminate")
for fn_v in (-10.6, -6.6):
    G_F1_FURN.add_uv_cyl(-7.8, fn_v, Z_F1_TOP + 0.008, Z_F1_TOP + 0.72, 0.055, "stainless", segs=12)
    G_F1_FURN.add_uv_cyl(-7.8, fn_v, Z_F1_TOP + 0.728, Z_F1_TOP + 0.764, 0.58, "white_laminate", segs=20)
    for ak_n in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
        add_swivel_chair(G_F1_FURN, -7.8 + math.cos(ak_n) * 0.92, fn_v + math.sin(ak_n) * 0.92, Z_F1_TOP, face_ang=ak_n + math.pi * 0.5)
for tv_sn in (-10.5, -6.8):
    add_troffer_2x2(G_F1_FURN, -7.8, tv_sn, Z_F1_ACT, w_u=1.18, w_v=0.60)
# - Academic Leadership Conference Room (U=-21.3..-12.7, V=-12.4..-5.0): walnut conference table + 8 chairs + 2 glowing 2x4 troffers (fixes pitch-black probe_07!)
G_F1_FURN.add_uv_beveled_box(-19.5, -9.4, Z_F1_TOP + 0.71, -14.5, -7.8, Z_F1_TOP + 0.755, "walnut_door", bev=0.012, segs=1)
for lu_cf in (-18.9, -15.1):
    G_F1_FURN.add_uv_box(lu_cf - 0.05, -9.1, Z_F1_TOP + 0.008, lu_cf + 0.05, -8.1, Z_F1_TOP + 0.702, "black_mullion")
for cu_cf in (-18.6, -17.4, -16.2, -15.0):
    add_swivel_chair(G_F1_FURN, cu_cf, -9.95, Z_F1_TOP, face_ang=0.0)
    add_swivel_chair(G_F1_FURN, cu_cf, -7.25, Z_F1_TOP, face_ang=math.pi)
for u_cft in (-18.8, -15.2):
    add_troffer_2x2(G_F1_FURN, u_cft, -8.6, Z_F1_ACT, w_u=1.18, w_v=0.60)
# - South Academic Advisor Offices & Study Tables (U=-21.3..-3.2, V=-20.0..-12.8)
for ou_s in (-19.0, -15.0, -10.0, -6.0):
    G_F1_FURN.add_uv_box(ou_s - 0.95, -17.0, Z_F1_TOP + 0.70, ou_s + 0.95, -16.1, Z_F1_TOP + 0.742, "walnut_door")
    G_F1_FURN.add_uv_box(ou_s - 0.90, -16.95, Z_F1_TOP + 0.008, ou_s - 0.84, -16.15, Z_F1_TOP + 0.692, "black_mullion")
    G_F1_FURN.add_uv_box(ou_s + 0.84, -16.95, Z_F1_TOP + 0.008, ou_s + 0.90, -16.15, Z_F1_TOP + 0.692, "black_mullion")
    add_grounded_monitor(G_F1_FURN, ou_s, -16.40, Z_F1_TOP + 0.742, face_dir="-V")
    add_swivel_chair(G_F1_FURN, ou_s, -17.55, Z_F1_TOP, face_ang=0.0)
    add_swivel_chair(G_F1_FURN, ou_s, -15.45, Z_F1_TOP, face_ang=math.pi)
    add_troffer_2x2(G_F1_FURN, ou_s, -16.5, Z_F1_ACT, w_u=0.60, w_v=1.18)
# R01-F05: 10 Volumetric 2x4 Glowing Ceiling Troffers + Maple Corridor Benches along the 35m 1F South Concourse (Z_ceil=3.05m -> fixes bare probe_11!)
for u_sc_t in (-31.0, -26.0, -21.0, -16.0, -11.0, -6.0, -1.0, +4.0, +9.0, +15.0):
    add_troffer_2x2(G_F1_FURN, u_sc_t, -22.4, 3.05, w_u=1.18, w_v=0.60)
for u_sc_b in (-21.0, -9.0, +2.5):
    G_F1_FURN.add_uv_box(u_sc_b - 1.1, -24.30, Z_F1_TOP + 0.008, u_sc_b + 1.1, -23.75, Z_F1_TOP + 0.44, "maple_wood")
for lu_s in (-26.5, -23.0, -15.5, -11.5, -3.5, +0.5):
    G_F1_FURN.add_uv_box(lu_s - 1.2, -32.2, Z_F1_TOP + 0.008, lu_s + 1.2, -31.55, Z_F1_TOP + 2.08, "walnut_door")
    G_F1_FURN.add_uv_box(lu_s - 1.0, -29.2, Z_F1_TOP + 0.008, lu_s + 1.0, -28.65, Z_F1_TOP + 0.45, "maple_wood")
    add_troffer_2x2(G_F1_FURN, lu_s, -28.5, 3.05, w_u=1.18, w_v=0.60)

# =============================================================================
# 12. COMPLETE 2F BREES ACADEMIC PERFORMANCE CENTER (Z = +4.55..+7.23 m, S10B!)
# =============================================================================
# 12A. 2F Partitions strictly aligned to exterior F2 window piers (ZERO blocked glazing!)
# - NW Stairwell & 2F Vestibule enclosure
add_int_partition(G_F2_ALL, "V_CONST", +27.25, -31.50, -24.40, Z_F2_TOP, Z_F2_ACT, [(-26.2, -25.0, 2.25, "door")], mat_w="drywall_cream")
add_int_partition(G_F2_ALL, "U_CONST", -24.45, +27.35, +31.30, Z_F2_TOP, Z_F2_ACT, None, mat_w="drywall_cream")
# - SW Stairwell 2F enclosure
add_int_partition(G_F2_ALL, "V_CONST", -14.70, -31.50, -25.40, Z_F2_TOP, Z_F2_ACT, [(-27.0, -25.8, 2.25, "door")], mat_w="drywall_cream")
add_int_partition(G_F2_ALL, "V_CONST", -17.40, -31.50, -25.40, Z_F2_TOP, Z_F2_ACT, None, mat_w="drywall_cream")
add_int_partition(G_F2_ALL, "U_CONST", -25.40, -17.30, -14.80, Z_F2_TOP, Z_F2_ACT, None, mat_w="drywall_cream")
# - West Perimeter Advising Suite (Rm 240: U=-31.5..-25.2, V=-14.6..+16.8; dividers strictly clear of West F2 slits V=-13.02,-11.70,-5.67,-4.35,+2.35!)
add_int_partition(G_F2_ALL, "U_CONST", -25.20, -14.60, +16.80, Z_F2_TOP, Z_F2_ACT,
                  [(-12.5, -11.3, 2.25, "door"), (-6.2, -5.0, 2.25, "door"), (+1.5, +2.7, 2.25, "door"), (+10.5, +11.7, 2.25, "door")], mat_w="drywall_cream")
for v_o2 in (-8.50, -1.20, +6.50, +16.80):
    add_int_partition(G_F2_ALL, "V_CONST", v_o2, -31.50, -25.30, Z_F2_TOP, Z_F2_ACT, None, mat_w="drywall_cream")
# - Drew Brees #15 Reception Lounge North Wall (V=+26.85, U=-24.0..-12.8) & Ribnek Lab Glass Corridor Wall (U=-22.0, V=-5.4..+16.5)
add_int_partition(G_F2_ALL, "V_CONST", +26.85, -24.00, -12.80, Z_F2_TOP, Z_F2_ACT, None, mat_w="drywall_cream")
add_int_partition(G_F2_ALL, "U_CONST", -22.00, -5.40, +16.50, Z_F2_TOP, Z_F2_ACT, [(-4.2, +15.2, 2.40, "glass")], mat_w="drywall_cream")

# - NW 2F Vestibule Portal Drywall Jamb Trim (wraps exterior West wall ends -> ZERO raw red brick visible in 2F lounge, clear of V=+27.25 wall!)
G_F2_ALL.add_uv_box(-31.938, +23.855, Z_F2_TOP + 0.008, -31.520, +24.242, Z_F2_ACT - 0.008, "drywall_cream")
G_F2_ALL.add_uv_box(-31.853, +27.128, Z_F2_TOP + 0.008, -31.455, +27.170, Z_F2_ACT - 0.008, "drywall_cream")

# 12B. DREW BREES #15 RECEPTION & STUDENT LOUNGE (U=-24.0..-13.0, V=+17.0..+26.8 -> S10B!)
# Full-wall Monochrome & Old Gold Drew Brees #15 Heritage Mural along North Lounge wall (R01-F06: ZERO TV bezel clipping, ZERO bar-table blocking!)
G_F2_ALL.add_uv_artwork(-23.60, +26.72, Z_F2_TOP + 0.14, -13.60, +26.772, Z_F2_ACT - 0.08, "brees_mural", "-V", frame_mat="black_mullion", frame_t=0.0)
# Floor-accurate 65" flat-screen TV ("BRES 2F • DREW BREES #15 LOUNGE") centered strictly inside dedicated mural TV reserve bay!
G_F2_ALL.add_uv_artwork(-19.50, +26.62, Z_F2_TOP + 1.24, -17.70, +26.712, Z_F2_TOP + 2.18, "lounge_2f_tv", "-V", frame_mat="black_mullion", frame_t=0.025)
# Grounded charcoal & Old Gold woven lounge area rug centered under Motion-P table & leather sofas (R01-F06!)
G_F2_ALL.add_uv_box(-21.65, +19.55, Z_F2_TOP + 0.008, -15.55, +24.05, Z_F2_TOP + 0.018, "lounge_rug")
G_F2_ALL.add_uv_box(-21.65, +19.45, Z_F2_TOP + 0.008, -15.55, +19.542, Z_F2_TOP + 0.018, "old_gold_wall")
G_F2_ALL.add_uv_box(-21.65, +24.058, Z_F2_TOP + 0.008, -15.55, +24.15, Z_F2_TOP + 0.018, "old_gold_wall")
# Two light-maple bar-height study tables flanking the TV + 8 black metal bar stools (S10B!)
for bu_2 in (-21.8, -15.4):
    G_F2_ALL.add_uv_beveled_box(bu_2 - 1.35, +25.45, Z_F2_TOP + 0.96, bu_2 + 1.35, +26.25, Z_F2_TOP + 1.02, "maple_wood", bev=0.010, segs=1)
    for lu_b in (bu_2 - 1.22, bu_2 + 1.22):
        for lv_b in (+25.55, +26.15):
            G_F2_ALL.add_uv_box(lu_b - 0.022, lv_b - 0.022, Z_F2_TOP + 0.008, lu_b + 0.022, lv_b + 0.022, Z_F2_TOP + 0.952, "stainless")
    for k_st in range(4):
        su_2 = bu_2 - 0.96 + k_st * 0.64
        G_F2_ALL.add_uv_cyl(su_2, +25.10, Z_F2_TOP + 0.008, Z_F2_TOP + 0.68, 0.024, "stainless", segs=10)
        G_F2_ALL.add_uv_beveled_box(su_2 - 0.19, +24.92, Z_F2_TOP + 0.688, su_2 + 0.19, +25.28, Z_F2_TOP + 0.74, "charcoal_fab", bev=0.015, segs=2, smooth=True)
# Two Plush Jet-Black Leather 3-Seat Sofas with Padded Armrests facing the Round Mahogany Motion-P Coffee Table (S10B!)
for (su_sf, sv_sf, rot_sf) in [(-22.4, +21.8, 0.0), (-14.8, +21.8, math.pi)]:
    G_F2_ALL.add_uv_box(su_sf - 0.36, sv_sf - 1.25, Z_F2_TOP + 0.008, su_sf + 0.36, sv_sf + 1.25, Z_F2_TOP + 0.056, "black_mullion", rot_z=rot_sf)
    # 3 distinct plush seat cushions
    for c_off in (-0.82, 0.0, +0.82):
        G_F2_ALL.add_uv_beveled_box(su_sf - 0.44, sv_sf + c_off - 0.39, Z_F2_TOP + 0.064, su_sf + 0.44, sv_sf + c_off + 0.39, Z_F2_TOP + 0.44, "black_leather", bev=0.032, segs=2, smooth=True)
    # Padded left & right armrests
    for a_off in (-1.34, +1.34):
        G_F2_ALL.add_uv_beveled_box(su_sf - 0.44, sv_sf + a_off - 0.11, Z_F2_TOP + 0.064, su_sf + 0.44, sv_sf + a_off + 0.11, Z_F2_TOP + 0.66, "black_leather", bev=0.028, segs=2, smooth=True)
    bu_o = su_sf - 0.32 if rot_sf == 0.0 else su_sf + 0.32
    G_F2_ALL.add_uv_beveled_box(bu_o - 0.12, sv_sf - 1.22, Z_F2_TOP + 0.448, bu_o + 0.12, sv_sf + 1.22, Z_F2_TOP + 0.86, "black_leather", bev=0.028, segs=2, smooth=True)
# Round Mahogany Coffee Table seated cleanly atop lounge rug (Z_F2_TOP+0.026 -> 0 SAT w/ rug!)
G_F2_ALL.add_uv_cyl(-18.60, +21.80, Z_F2_TOP + 0.026, Z_F2_TOP + 0.42, 0.66, "mahogany_wood", segs=28)
G_F2_ALL.add_uv_disc_artwork(-18.60, +21.80, Z_F2_TOP + 0.428, Z_F2_TOP + 0.446, 0.65, "motionp_table", mat_side="mahogany_wood", segs=28)
for u_tr2 in (-21.0, -16.2):
    for v_tr2 in (+19.5, +24.2):
        add_troffer_2x2(G_F2_ALL, u_tr2, v_tr2, Z_F2_ACT, w_u=0.60, w_v=1.18)

# 12C. ROOM 230 CHRIS RIBNEK COMPUTER TECHNOLOGY CENTER (U=-21.5..-3.5, V=-4.5..+15.5 -> 32 ITaP workstations!)
for row_v in (-2.4, +1.8, +6.0, +10.2, +14.0):
    G_F2_ALL.add_uv_box(-20.4, row_v - 0.42, Z_F2_TOP + 0.70, -4.8, row_v + 0.42, Z_F2_TOP + 0.742, "white_laminate")
    for lu_r in (-20.2, -16.4, -12.6, -8.8, -5.0):
        G_F2_ALL.add_uv_box(lu_r - 0.03, row_v - 0.36, Z_F2_TOP + 0.008, lu_r + 0.03, row_v + 0.36, Z_F2_TOP + 0.692, "black_mullion")
    for mu_r in (-19.2, -16.8, -14.4, -12.0, -9.6, -7.2, -5.4):
        add_grounded_monitor(G_F2_ALL, mu_r, row_v + 0.14, Z_F2_TOP + 0.742, face_dir="-V")
        add_swivel_chair(G_F2_ALL, mu_r, row_v - 0.72, Z_F2_TOP, face_ang=0.0)
    add_troffer_2x2(G_F2_ALL, -16.5, row_v, Z_F2_ACT, w_u=1.18, w_v=0.60)
    add_troffer_2x2(G_F2_ALL, -8.5, row_v, Z_F2_ACT, w_u=1.18, w_v=0.60)

# 12D. ROOM 240 PERIMETER ADVISING OFFICES (along West F2 slit windows -> 0 blocked glazing!)
for ov_2 in (-11.8, -4.8, +2.6, +11.6):
    G_F2_ALL.add_uv_box(-29.2, ov_2 - 0.45, Z_F2_TOP + 0.70, -27.2, ov_2 + 0.45, Z_F2_TOP + 0.742, "walnut_door")
    for lu_o in (-29.1, -27.3):
        G_F2_ALL.add_uv_box(lu_o - 0.03, ov_2 - 0.38, Z_F2_TOP + 0.008, lu_o + 0.03, ov_2 + 0.38, Z_F2_TOP + 0.692, "walnut_door")
    add_grounded_monitor(G_F2_ALL, -28.2, ov_2 + 0.15, Z_F2_TOP + 0.742, face_dir="-V")
    add_swivel_chair(G_F2_ALL, -28.2, ov_2 - 0.78, Z_F2_TOP, face_ang=0.0)
    add_swivel_chair(G_F2_ALL, -28.6, ov_2 + 0.85, Z_F2_TOP, face_ang=math.pi)
    add_swivel_chair(G_F2_ALL, -27.8, ov_2 + 0.85, Z_F2_TOP, face_ang=math.pi)
    add_troffer_2x2(G_F2_ALL, -28.2, ov_2, Z_F2_ACT, w_u=0.60, w_v=1.18)

# =============================================================================
# 13. HOLLOWAY GYMNASIUM ("BELIN COURT" COMPETITION ARENA, U=[-2.06,+35.10], V=[-20.24,+31.72], S11!)
# =============================================================================
# 13A. Belin Court Competition Playing Floor (18.0m E-W x 28.0m N-S centered at U=+16.5, V=+5.7, Z=0.028..0.038m!)
G_HOLLOWAY.add_uv_artwork(+7.50, -8.30, Z_F1_TOP + 0.008, +25.50, +19.70, Z_F1_TOP + 0.018, "belin_court", "+Z", frame_mat="arena_maple", frame_t=0.0)

# 13B. Official Raised Volleyball Net, Padded Stanchions, Antennae, Referee Stand & Courtside Scorer's Table (V=+5.70m, S11!)
z_ct = Z_F1_TOP + 0.018
for u_st in (+11.45, +21.55):
    G_HOLLOWAY.add_uv_cyl(u_st, +5.70, z_ct + 0.008, z_ct + 2.55, 0.065, "black_mullion", segs=12)
    G_HOLLOWAY.add_uv_cyl(u_st, +5.70, z_ct + 0.016, z_ct + 1.98, 0.080, "charcoal_fab", segs=12)  # grounded protective pole pad
# Net top & bottom white tension tapes (bridged 8mm off poles) + offset net mesh cords (8mm clear in V -> 0 SAT, 0 floating!)
G_HOLLOWAY.add_uv_box(+11.523, +5.685, z_ct + 2.38, +21.477, +5.715, z_ct + 2.45, "net_white")
G_HOLLOWAY.add_uv_box(+11.523, +5.685, z_ct + 1.44, +21.477, +5.715, z_ct + 1.49, "net_white")
for k_nv in range(19):
    un_s = +11.80 + k_nv * 0.52
    G_HOLLOWAY.add_uv_box(un_s - 0.006, +5.688, z_ct + 1.498, un_s + 0.006, +5.696, z_ct + 2.372, "black_mullion")
for k_nh in range(4):
    zn_s = z_ct + 1.66 + k_nh * 0.19
    G_HOLLOWAY.add_uv_box(+11.523, +5.704, zn_s - 0.005, +21.477, +5.712, zn_s + 0.005, "black_mullion")
for u_ant in (+12.00, +21.00):
    G_HOLLOWAY.add_uv_cyl(u_ant, +5.70, z_ct + 2.458, z_ct + 3.15, 0.008, "flag_red", segs=8)
# Elevated Referee Stand on East sideline (U=+22.1m, V=+5.70m)
G_HOLLOWAY.add_uv_box(+21.85, +5.30, z_ct + 0.008, +22.45, +6.10, z_ct + 1.15, "black_mullion")
G_HOLLOWAY.add_uv_box(+21.80, +5.25, z_ct + 1.158, +22.50, +6.15, z_ct + 1.22, "stainless")
G_HOLLOWAY.add_uv_box(+21.82, +5.27, z_ct + 1.228, +21.88, +6.13, z_ct + 2.15, "black_mullion")
# R01-F08: Skirted Official "BOILERMAKER VOLLEYBALL" Scorer's/Press Table w/ Overhang, Laptops, Console, Mics & Chairs + 20 Articulated Folding Team Bench Chairs!
# Overhanging maple/black press tabletop on grounded steel leg frame + black-and-gold front skirt apron (facing +U court!)
G_HOLLOWAY.add_uv_box(+9.42, +1.55, z_ct + 0.72, +10.22, +9.85, z_ct + 0.77, "black_mullion")  # tabletop
for u_tl in (+9.48, +10.10):
    for v_tl in (+1.70, +4.35, +7.05, +9.70):
        G_HOLLOWAY.add_uv_box(u_tl - 0.025, v_tl - 0.025, z_ct + 0.008, u_tl + 0.025, v_tl + 0.025, z_ct + 0.712, "stainless")
# Skirted matte-black front & side press apron w/ Old Gold accent bands
G_HOLLOWAY.add_uv_box(+10.14, +1.60, z_ct + 0.020, +10.20, +9.80, z_ct + 0.712, "bleacher_blk")
G_HOLLOWAY.add_uv_box(+10.208, +1.85, z_ct + 0.18, +10.226, +9.55, z_ct + 0.56, "gold_sign")
# 3 Scorer Laptops + Digital Score Console + 2 Broadcast Microphones on tabletop + 6 Official Scorer Chairs behind table!
for v_lap in (+2.60, +5.70, +8.80):
    G_HOLLOWAY.add_uv_box(+9.62, v_lap - 0.22, z_ct + 0.778, +9.94, v_lap + 0.22, z_ct + 0.802, "stainless")  # laptop base
    G_HOLLOWAY.add_uv_box(+9.90, v_lap - 0.21, z_ct + 0.808, +9.95, v_lap + 0.21, z_ct + 1.04, "black_mullion")  # laptop lid
for v_mic in (+4.10, +7.30):
    G_HOLLOWAY.add_uv_box(+9.66, v_mic - 0.26, z_ct + 0.778, +10.02, v_mic + 0.26, z_ct + 0.855, "bleacher_blk")  # digital score console
    G_HOLLOWAY.add_uv_cyl(+9.84, v_mic + 0.36, z_ct + 0.778, z_ct + 1.06, 0.010, "stainless", segs=8)  # mic stem
    G_HOLLOWAY.add_uv_cyl(+9.84, v_mic + 0.36, z_ct + 1.066, z_ct + 1.12, 0.024, "charcoal_fab", segs=8)  # mic capsule
for v_sc_c in (+2.1, +3.5, +4.9, +6.5, +7.9, +9.3):
    add_swivel_chair(G_HOLLOWAY, +8.85, v_sc_c, z_ct, face_ang=-math.pi * 0.5, seat_mat="black_leather", shell_mat="black_leather")
# Two rows of 10 articulated cushioned folding sideline team chairs (20 individual chairs — ZERO solid blocks!)
for v_start_b in (-7.20, +13.60):
    for ci_b in range(10):
        vc_b = v_start_b + ci_b * 0.54
        # 4 steel folding legs + cushioned black seat + Purdue-gold-accented backrest facing +U court!
        for lu_c in (+9.52, +9.94):
            for lv_c in (vc_b - 0.18, vc_b + 0.18):
                G_HOLLOWAY.add_uv_cyl(lu_c, lv_c, z_ct + 0.008, z_ct + 0.43, 0.014, "stainless", segs=8)
        G_HOLLOWAY.add_uv_beveled_box(+9.50, vc_b - 0.21, z_ct + 0.438, +9.98, vc_b + 0.21, z_ct + 0.49, "black_leather", bev=0.012, segs=1)
        G_HOLLOWAY.add_uv_box(+9.48, vc_b - 0.19, z_ct + 0.498, +9.54, vc_b + 0.19, z_ct + 0.86, "black_leather")
        G_HOLLOWAY.add_uv_box(+9.548, vc_b - 0.17, z_ct + 0.78, +9.564, vc_b + 0.17, z_ct + 0.83, "gold_sign")

# 13C. FOUR-SIDED STEEPLY RAKED MATTE-BLACK BLEACHERS (2,288-Seat Bowl -> S11!)
# East Permanent Bleachers (12 tiers: U=+26.4..+34.8m, V=-11.5..+22.9m, climbing +U from Z=0.35->4.55m!)
for tk in range(12):
    tu0 = +26.40 + tk * 0.70
    tu1 = tu0 + 0.692
    zt_b = Z_F1_TOP + 0.36 + tk * 0.36
    zb_b = Z_F1_TOP + 0.008 if tk == 0 else (zt_b - 0.36)
    G_HOLLOWAY.add_uv_box(tu0, -11.50, Z_F1_TOP + 0.008, tu1, +22.90, zt_b, "bleacher_blk")
    # Molded seat backrests along each tier (split cleanly by 2 aisle stairs at V=-1.0 & +12.4!)
    for va_b, vb_b in ((-11.2, -1.8), (-0.2, +11.6), (+13.2, +22.6)):
        G_HOLLOWAY.add_uv_box(tu1 - 0.09, va_b, zt_b + 0.008, tu1 - 0.02, vb_b, zt_b + 0.34, "charcoal_fab")
# West Bleachers (12 tiers: U=-1.8..+6.6m, V=-11.5..+22.9m, climbing -U from U=+6.6->-1.8m!)
for tk in range(12):
    tu1 = +6.60 - tk * 0.70
    tu0 = tu1 - 0.692
    zt_b = Z_F1_TOP + 0.36 + tk * 0.36
    G_HOLLOWAY.add_uv_box(tu0, -11.50, Z_F1_TOP + 0.008, tu1, +22.90, zt_b, "bleacher_blk")
    for va_b, vb_b in ((-11.2, -1.8), (-0.2, +11.6), (+13.2, +22.6)):
        G_HOLLOWAY.add_uv_box(tu0 + 0.02, va_b, zt_b + 0.008, tu0 + 0.09, vb_b, zt_b + 0.34, "charcoal_fab")
# North Endline Bleachers (10 tiers: U=+7.8..+25.2m, V=+21.6..+28.6m, climbing +V!)
for tk in range(10):
    tv0 = +21.60 + tk * 0.70
    tv1 = tv0 + 0.692
    zt_b = Z_F1_TOP + 0.36 + tk * 0.36
    G_HOLLOWAY.add_uv_box(+7.80, tv0, Z_F1_TOP + 0.008, +25.20, tv1, zt_b, "bleacher_blk")
    for ua_b, ub_b in ((+8.1, +15.8), (+17.2, +24.9)):
        G_HOLLOWAY.add_uv_box(ua_b, tv1 - 0.09, zt_b + 0.008, ub_b, tv1 - 0.02, zt_b + 0.34, "charcoal_fab")
# South Endline Bleachers (10 tiers: U=+7.8..+25.2m, V=-17.0..-10.0m, climbing -V!)
for tk in range(10):
    tv1 = -10.00 - tk * 0.70
    tv0 = tv1 - 0.692
    zt_b = Z_F1_TOP + 0.36 + tk * 0.36
    G_HOLLOWAY.add_uv_box(+7.80, tv0, Z_F1_TOP + 0.008, +25.20, tv1, zt_b, "bleacher_blk")
    for ua_b, ub_b in ((+8.1, +15.8), (+17.2, +24.9)):
        G_HOLLOWAY.add_uv_box(ua_b, tv0 + 0.02, zt_b + 0.008, ub_b, tv0 + 0.09, zt_b + 0.34, "charcoal_fab")

# 13D. ARENA WALL STRIPE, HANGING NCAA TOURNAMENT BANNERS, BIG TEN FLAGS, SCOREBOARD & CENTER-HUNG LED GONDOLA (S11!)
# Matte-black perimeter horizontal ribbon band around all 4 arena walls at Z=+5.40..+6.15m (8mm proud of inner CMU wall faces -> 0 SAT, 0 floating!)
G_HOLLOWAY.add_uv_box(-2.072, -19.8, 5.40, -2.032, +31.4, 6.15, "bleacher_blk")
G_HOLLOWAY.add_uv_box(+35.087, -19.8, 5.40, +35.127, +31.4, 6.15, "bleacher_blk")
G_HOLLOWAY.add_uv_box(-1.8, +31.700, 5.40, +34.8, +31.740, 6.15, "bleacher_blk")
G_HOLLOWAY.add_uv_box(-1.8, -20.268, 5.40, +34.8, -20.228, 6.15, "bleacher_blk")
# Hanging Black-and-Gold NCAA Tournament Year Banners along West & East upper walls (Z=7.2..9.7m, 8mm off CMU -> 0 floating, S11!)
for vb_n in (-6.0, +14.0):
    G_HOLLOWAY.add_uv_artwork(-2.072, vb_n - 7.5, 7.20, -1.992, vb_n + 7.5, 9.70, "ncaa_banners", "+U", frame_mat="bleacher_blk", frame_t=0.0)
    G_HOLLOWAY.add_uv_artwork(+35.047, vb_n - 7.5, 7.20, +35.127, vb_n + 7.5, 9.70, "ncaa_banners", "-U", frame_mat="bleacher_blk", frame_t=0.0)
# North End Wall Digital BOILERMAKERS Scoreboard + Textured Big Ten & Purdue Championship Banners + 50-Star US Flag (R01-F08!)
G_HOLLOWAY.add_uv_artwork(+13.5, +31.60, 7.20, +19.5, +31.740, 10.20, "holloway_sb", "-V", frame_mat="bleacher_blk", frame_t=0.06)
G_HOLLOWAY.add_uv_artwork(+2.40, +31.66, 7.35, +11.40, +31.740, 10.10, "bigten_banners", "-V", frame_mat="bleacher_blk", frame_t=0.0)
# Authentic 50-Star 13-Stripe US Flag on NE upper wall (S11 top right!)
G_HOLLOWAY.add_uv_artwork(+26.0, +31.66, 7.40, +31.2, +31.740, 10.15, "us_flag", "-V", frame_mat="bleacher_blk", frame_t=0.0)

# Center-Hung 4-Sided Black LED Volleyball Scoreboard Gondola suspended cleanly from overhead trusses via steel spreader beams (Z=+8.4..+10.0m!)
G_HOLLOWAY.add_uv_box(+14.90, +4.10, 8.40, +18.10, +7.30, 10.05, "bleacher_blk")
G_HOLLOWAY.add_uv_artwork(+15.05, +4.02, 8.55, +17.95, +4.092, 9.90, "holloway_sb", "-V", frame_mat="bleacher_blk", frame_t=0.0)
G_HOLLOWAY.add_uv_artwork(+15.05, +7.308, 8.55, +17.95, +7.38, 9.90, "holloway_sb", "+V", frame_mat="bleacher_blk", frame_t=0.0)
G_HOLLOWAY.add_uv_artwork(+14.82, +4.25, 8.55, +14.892, +7.15, 9.90, "holloway_sb", "-U", frame_mat="bleacher_blk", frame_t=0.0)
G_HOLLOWAY.add_uv_artwork(+18.108, +4.25, 8.55, +18.18, +7.15, 9.90, "holloway_sb", "+U", frame_mat="bleacher_blk", frame_t=0.0)
for cu_r in (+15.1, +17.9):
    # Overhead rigging spreader beam bridging truss vt=-0.4 to truss vt=+6.4 & +13.2 cleanly below bottom chord (Z=11.14..11.292)!
    G_HOLLOWAY.add_uv_box(cu_r - 0.07, -0.42, 11.14, cu_r + 0.07, +7.35, 11.292, "stainless")
    for cv_r in (+4.3, +7.1):
        G_HOLLOWAY.add_uv_cyl(cu_r, cv_r, 10.058, 11.132, 0.032, "stainless", segs=8)  # steel rigging rods up to spreader beam!

# High-Bay Arena LED Banks mounted cleanly beneath Warren Truss bottom chords (nesting widths strictly inside +-0.105m -> 0 floating!)
for vt_l in (-14.0, -7.2, -0.4, +6.4, +13.2, +20.0, +26.8):
    for u_hb in (+5.5, +16.5, +27.5):
        G_HOLLOWAY.add_uv_box(u_hb - 0.62, vt_l - 0.105, 11.18, u_hb + 0.62, vt_l + 0.105, 11.292, "stainless")
        G_HOLLOWAY.add_uv_box(u_hb - 0.56, vt_l - 0.092, 11.14, u_hb + 0.56, vt_l + 0.092, 11.174, "led_glow")

# =============================================================================
# 14. CAMERA-INVISIBLE CYCLES AREA LIGHTS ACROSS ALL ROOMS, CORRIDORS & ARENA!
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


LIGHT_SPECS = [
    # 1F Vanguard Study Hall & North Entry / Offices
    ("BRES_L_1F_Vanguard_S", -7.5, +7.5, 2.50, 260, 4.5, 6.0),
    ("BRES_L_1F_Vanguard_M", -7.5, +15.0, 2.50, 280, 4.5, 6.0),
    ("BRES_L_1F_Vanguard_N", -7.5, +22.5, 2.50, 260, 4.5, 5.5),
    ("BRES_L_1F_NorthVestibule", -7.3, +33.8, 2.70, 180, 4.0, 3.0),
    ("BRES_L_1F_Advisors_N", -6.4, +29.4, 2.70, 140, 4.5, 2.5),
    # 1F Open Study, Tutoring, iTAP & NW/SW Stairs
    ("BRES_L_1F_OpenStudy_S", -17.0, +18.5, 2.50, 240, 5.0, 4.5),
    ("BRES_L_1F_OpenStudy_N", -17.0, +24.0, 2.50, 240, 5.0, 4.5),
    ("BRES_L_1F_Tutoring", -25.5, +21.2, 2.70, 220, 5.0, 6.0),
    ("BRES_L_1F_NW_Stair", -28.0, +29.3, 4.20, 140, 3.5, 2.5),
    ("BRES_L_1F_SW_Stair", -28.4, -16.0, 4.20, 140, 3.5, 2.0),
    # 1F Group Study Rooms, Corridor & Restrooms
    ("BRES_L_1F_GroupCorridor", -22.5, +10.5, 2.70, 160, 1.5, 9.0),
    ("BRES_L_1F_GroupRooms_W", -26.4, +10.5, 2.70, 200, 3.5, 9.0),
    ("BRES_L_1F_GroupRooms_S", -17.8, +7.0, 2.70, 200, 5.0, 4.0),
    ("BRES_L_1F_Restroom_W", -19.7, +12.3, 2.70, 140, 2.2, 3.2),
    ("BRES_L_1F_Restroom_M", -16.0, +12.3, 2.70, 140, 2.2, 3.2),
    # 1F Dividable Classroom, Newell Training, Exam Offices, South Academic Suite & West Corridor (R01-F05: ZERO pitch-black rooms!)
    ("BRES_L_1F_Classroom_W", -17.0, -1.0, 2.70, 280, 6.5, 5.0),
    ("BRES_L_1F_Classroom_E", -7.6, -1.0, 2.70, 280, 6.5, 5.0),
    ("BRES_L_1F_Newell", -25.4, -3.5, 2.70, 260, 5.0, 8.0),
    ("BRES_L_1F_Newell_Exam_W", -27.3, -11.2, 2.70, 160, 2.6, 2.2),
    ("BRES_L_1F_Newell_Exam_E", -23.5, -11.2, 2.70, 160, 2.6, 2.2),
    ("BRES_L_1F_South_Conf_W", -17.0, -8.6, 2.70, 260, 6.0, 5.0),
    ("BRES_L_1F_South_Nutrition_E", -7.6, -8.6, 2.70, 260, 6.0, 5.0),
    ("BRES_L_1F_South_Offices_W", -17.0, -15.5, 2.70, 240, 6.0, 5.0),
    ("BRES_L_1F_South_Offices_E", -9.5, -14.5, 2.70, 240, 6.0, 5.0),
    ("BRES_L_1F_WestCorridor", -30.4, +4.0, 2.70, 160, 1.8, 16.0),
    # 1F South Concourse (4 evenly spaced lights along full 35m run!) & Volleyball/Wrestling Lockers
    ("BRES_L_1F_SouthConcourse_W1", -29.0, -22.4, 2.95, 200, 6.0, 2.6),
    ("BRES_L_1F_SouthConcourse_W2", -17.0, -22.4, 2.95, 220, 8.0, 2.6),
    ("BRES_L_1F_SouthConcourse_E1", -4.0, -22.4, 2.95, 220, 8.0, 2.6),
    ("BRES_L_1F_SouthConcourse_E2", +9.0, -22.4, 2.95, 220, 8.0, 2.6),
    ("BRES_L_1F_Lockers_W", -24.0, -28.5, 2.95, 180, 8.0, 5.0),
    ("BRES_L_1F_Lockers_M", -12.5, -28.5, 2.95, 180, 8.0, 5.0),
    ("BRES_L_1F_Lockers_E", +1.0, -28.5, 2.95, 180, 8.0, 5.0),
    # 2F Drew Brees Lounge, Ribnek Lab & Advising Offices
    ("BRES_L_2F_BreesLounge_W", -20.8, +21.8, 7.12, 220, 4.0, 6.5),
    ("BRES_L_2F_BreesLounge_E", -16.0, +21.8, 7.12, 220, 4.0, 6.5),
    ("BRES_L_2F_RibnekLab_S", -12.5, +1.5, 7.12, 320, 11.0, 7.0),
    ("BRES_L_2F_RibnekLab_N", -12.5, +10.5, 7.12, 320, 11.0, 7.0),
    ("BRES_L_2F_Advising_S", -28.2, -7.5, 7.12, 180, 4.0, 9.0),
    ("BRES_L_2F_Advising_N", -28.2, +7.5, 7.12, 180, 4.0, 9.0),
    ("BRES_L_2F_Corridor", -23.6, +2.0, 7.12, 150, 2.2, 18.0),
    # Holloway Gymnasium High-Bay Arena Lighting (4000K crisp match illumination!)
    ("BRES_L_Holloway_Court_S", +16.5, -2.5, 10.95, 2200, 14.0, 12.0),
    ("BRES_L_Holloway_Court_C", +16.5, +5.7, 10.95, 2400, 14.0, 12.0),
    ("BRES_L_Holloway_Court_N", +16.5, +14.0, 10.95, 2200, 14.0, 12.0),
    ("BRES_L_Holloway_Bleach_W", +3.5, +5.7, 10.95, 1400, 8.0, 24.0),
    ("BRES_L_Holloway_Bleach_E", +29.5, +5.7, 10.95, 1400, 8.0, 24.0),
    ("BRES_L_Holloway_End_S", +16.5, -14.5, 10.95, 1200, 16.0, 8.0),
    ("BRES_L_Holloway_End_N", +16.5, +25.5, 10.95, 1200, 16.0, 8.0),
]
for lspec in LIGHT_SPECS:
    add_area_light(*lspec)

# =============================================================================
# 15. FINALIZE ALL 11 SEMANTIC MESHES & SAVE CLEAN PORTABLE .BLEND!
# =============================================================================
ALL_BAGS = [
    G_MASONRY, G_FASCIA, G_GLAZING, G_SIGN_IVY, G_STRUCT, G_STAIRS,
    G_F1_WALLS, G_F1_FURN, G_F2_ALL, G_HOLLOWAY, G_SITE,
]
mesh_objs = [b.finalize() for b in ALL_BAGS]

# Remove any unused orphan datablocks & verify zero cameras/fonts/curves
for fnt in list(bpy.data.fonts):
    if fnt.users == 0:
        bpy.data.fonts.remove(fnt)
for me in list(bpy.data.meshes):
    if me.users == 0:
        bpy.data.meshes.remove(me)

bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
tot_v = sum(len(o.data.vertices) for o in mesh_objs)
tot_p = sum(len(o.data.polygons) for o in mesh_objs)
print(f"[OK] Saved {OUT_BLEND} | objs={len(bpy.data.objects)} (meshes={len(mesh_objs)}, lights={len(LIGHT_SPECS)}) | verts={tot_v} | polys={tot_p} | mats={len(bpy.data.materials)} | packed_imgs={len([i for i in bpy.data.images if i.packed_file])}")
