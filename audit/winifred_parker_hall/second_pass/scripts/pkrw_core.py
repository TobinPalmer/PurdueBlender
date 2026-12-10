"""Core LOCAL-coordinate geometry, surveyed 2018 3DEP LiDAR datums & PBR materials for Rank 110:
Purdue Winifred Parker Residence Hall (`winifred_parker_hall`, `PKRW`, 1196 W. Third St., FID 879).
NOTE: `kind = detailed` -> ALL geometry is in LOCAL coordinates around (0, 0, 0) matching manifest
`placement_origin_xy_m = [-544.25, 42.42499923706055]`!
"""
import os
import bpy

ASSET_ID = "winifred_parker_hall"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Exact manifest placement origin (WORLD = LOCAL + (OX, OY, 0.0))
OX, OY = -544.25, 42.42499923706055

# Surveyed 2018 Indiana 5-ft 3DEP LiDAR NDHM & reconciled GIS (B=-16 ft) floor datums!
Z_L1_TOP  = 0.20
Z_L1_CEIL = 4.46
Z_L2      = 4.54
Z_L2_TOP  = 4.66
Z_L2_CEIL = 7.72
Z_L3      = 7.80
Z_L3_TOP  = 7.92
Z_L3_CEIL = 10.98
Z_L4      = 11.06
Z_L4_TOP  = 11.18
Z_L4_CEIL = 14.24
Z_L5      = 14.32
Z_L5_TOP  = 14.44
Z_L5_CEIL = 17.64

Z_ROOF    = 17.88   # 2018 3DEP LiDAR p50 = 17.88 m (reconciles GIS R=74.1-16=58.1 ft = 17.71 m!)
Z_PARAPET = 18.40   # 2018 3DEP LiDAR p95 = 18.38 m, p98 = 18.40 m

# Exact 23-vertex TRUE CCW architectural footprint tracing Purdue GIS FID 879 1:1 in LOCAL (x, y) coords!
# Bounds: X=[-45.30, +6.19] (51.49 m), Y=[-32.06, +47.17] (79.23 m) -> 2.61 m clear of Frieda Parker Hall!
FOOTPRINT_XY = list(reversed([
    (-41.86, -30.01),  # SW Starbucks corner
    (-41.85, -21.47),  # SW West step-out start (4-story glass lounge slot)
    (-45.30, -21.47),  # West projecting pavilion SW
    (-45.29, -14.15),  # West projecting pavilion NW
    ( -3.50, -14.23),  # South wing courtyard inner corner
    ( -3.47,   0.61),  # South courtyard East wall N end
    (-20.79,   0.64),  # Middle West wing SW
    (-20.76,  16.49),  # Middle West wing NW
    ( -3.44,  16.46),  # North courtyard inner S corner
    ( -3.42,  31.29),  # North courtyard inner N corner
    (-20.73,  31.32),  # North West wing SW
    (-20.70,  47.17),  # North West wing NW
    (  2.05,  47.13),  # North wing NE corner
    (  1.95,  37.27),  # NE step-out inner corner
    (  6.19,  37.27),  # East spine N corner
    (  6.12,  -1.14),  # East mid-facade entry recess N
    (  3.18,  -1.13),  # East mid-facade entry recess NW
    (  3.15, -12.41),  # East mid-facade entry recess SW
    (  6.10, -12.42),  # East mid-facade entry recess S
    (  6.07, -27.35),  # SE East spine corner (5-story glass tower E)
    (  2.06, -27.35),  # SE glass tower step-in
    (  2.05, -32.06),  # SE chamfered glass tower apex (Third St!)
    ( -5.30, -30.07),  # SE chamfered glass tower W end (Third St!)
]))


def _load_packed(tex_dir, fname, colorspace="sRGB"):
    path = os.path.join(tex_dir, fname)
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    try:
        img.pack()
    except Exception:
        pass
    return img


def _new_pbr(name, color, rough=0.55, metal=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def _new_tex_mat(name, tex_dir, fname, uv_scale=(1.0, 1.0), rough=0.65, metal=0.0, bump_fname=None, bump_str=0.22, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = _load_packed(tex_dir, fname, "sRGB")
    nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    if bump_fname:
        tb = nt.nodes.new("ShaderNodeTexImage")
        tb.image = _load_packed(tex_dir, bump_fname, "Non-Color")
        nt.links.new(mp.outputs["Vector"], tb.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.015
        nt.links.new(tb.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _new_sign_mat(name, tex_dir, fname, emit_str=0.0, rough=0.35):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = _load_packed(tex_dir, fname, "sRGB")
    ti.extension = "CLIP"
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    if emit_str > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return mat


def _new_emit_mat(name, color, strength=4.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def _new_single_sheet_glass(name, tint=(0.68, 0.78, 0.84), trans_weight=0.84, rough=0.06):
    """True Cycles single-sheet Backfacing glazing: crisp outdoor reflections + crystal-clear interiors!"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr_clear = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_clear.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (*tint, 1.0)
    gl.inputs["Roughness"].default_value = rough
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.48
    mx_ext = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fac"], mx_ext.inputs["Fac"])
    nt.links.new(tr_clear.outputs["BSDF"], mx_ext.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx_ext.inputs[2])
    mx_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mx_bf.inputs["Fac"])
    nt.links.new(mx_ext.outputs["Shader"], mx_bf.inputs[1])
    nt.links.new(tr_clear.outputs["BSDF"], mx_bf.inputs[2])
    mx_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mx_sh.inputs["Fac"])
    nt.links.new(mx_bf.outputs["Shader"], mx_sh.inputs[1])
    nt.links.new(tr_clear.outputs["BSDF"], mx_sh.inputs[2])
    nt.links.new(mx_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def _new_frosted_glass(name):
    """Double-sided milky frosted privacy glass for 1F ADA restroom windows."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.91, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.42
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.25
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.82, 0.86, 0.88, 1.0)
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mx.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return mat


def create_materials(tex_dir: str) -> dict:
    """Build complete packed PBR material dictionary for Winifred Parker Hall (20 packed RGBA images)."""
    m = {}
    m["brick_purdue"]    = _new_tex_mat("PKRW_Brick", tex_dir, "pkrw_brick_albedo.png", (0.55, 0.55), 0.78, 0.0, "pkrw_brick_bump.png", 0.34)
    m["limestone"]       = _new_tex_mat("PKRW_Limestone", tex_dir, "pkrw_limestone.png", (0.45, 0.45), 0.72)
    m["tpo_roof"]        = _new_tex_mat("PKRW_TPO_Roof", tex_dir, "pkrw_tpo_roof.png", (0.35, 0.35), 0.85)
    m["paver_charcoal"]  = _new_tex_mat("PKRW_Paver_Charcoal", tex_dir, "pkrw_paver_charcoal.png", (0.65, 0.65), 0.82)
    m["terrazzo"]        = _new_tex_mat("PKRW_Terrazzo", tex_dir, "pkrw_terrazzo.png", (0.45, 0.45), 0.32)
    m["walnut"]          = _new_tex_mat("PKRW_Walnut", tex_dir, "pkrw_walnut.png", (0.55, 0.55), 0.38, coat=0.18)
    m["oak_floor"]       = _new_tex_mat("PKRW_Oak_Floor", tex_dir, "pkrw_oak_floor.png", (0.55, 0.55), 0.42, coat=0.12)
    m["corridor_carpet"] = _new_tex_mat("PKRW_Corridor_Carpet", tex_dir, "pkrw_corridor_carpet.png", (0.50, 0.50), 0.90)
    m["lounge_rug"]      = _new_tex_mat("PKRW_Lounge_Rug", tex_dir, "pkrw_lounge_rug.png", (0.60, 0.60), 0.92)
    m["subway_tile"]     = _new_tex_mat("PKRW_Subway_Tile", tex_dir, "pkrw_subway_tile.png", (0.95, 0.95), 0.25, coat=0.20)
    m["ceramic_floor"]   = _new_tex_mat("PKRW_Ceramic_Floor", tex_dir, "pkrw_ceramic_floor.png", (0.55, 0.55), 0.30)
    m["acoustic_ceil"]   = _new_tex_mat("PKRW_Acoustic_Ceil", tex_dir, "pkrw_acoustic_ceil.png", (0.65, 0.65), 0.86)

    # Architectural Metals, Finishes, Landscaping & Furniture PBRs
    m["alum_silver"]     = _new_pbr("PKRW_Alum_Silver",    (0.74, 0.76, 0.78), 0.30, 0.82)
    m["bronze_dark"]     = _new_pbr("PKRW_Bronze_Dark",    (0.14, 0.13, 0.12), 0.36, 0.72)
    m["panel_zinc"]      = _new_pbr("PKRW_Panel_Zinc",     (0.60, 0.63, 0.66), 0.42, 0.62)
    m["spandrel_light"]  = _new_pbr("PKRW_Spandrel_Light", (0.76, 0.78, 0.77), 0.38, 0.35)
    m["chrome"]          = _new_pbr("PKRW_Chrome",         (0.85, 0.86, 0.88), 0.14, 0.96)
    m["stainless"]       = _new_pbr("PKRW_Stainless",      (0.72, 0.74, 0.76), 0.28, 0.90)
    m["gold_brass"]      = _new_pbr("PKRW_Gold_Brass",     (0.76, 0.62, 0.34), 0.26, 0.88)
    m["wall_white"]      = _new_pbr("PKRW_Wall_White",     (0.86, 0.85, 0.82), 0.84)
    m["wall_warm"]       = _new_pbr("PKRW_Wall_Warm",      (0.80, 0.77, 0.71), 0.82)
    m["quartz_white"]    = _new_pbr("PKRW_Quartz_White",   (0.88, 0.88, 0.86), 0.24, coat=0.25)
    m["porcelain"]       = _new_pbr("PKRW_Porcelain",      (0.92, 0.93, 0.92), 0.18, coat=0.35)
    m["basin_dark"]      = _new_pbr("PKRW_Basin_Dark",     (0.10, 0.10, 0.11), 0.38, 0.35)
    m["door_charcoal"]   = _new_pbr("PKRW_Door_Charcoal",  (0.24, 0.25, 0.27), 0.52)
    m["starbucks_green"] = _new_pbr("PKRW_Starbucks_Green",(0.02, 0.28, 0.18), 0.44)
    m["patio_orange"]    = _new_pbr("PKRW_Patio_Orange",   (0.78, 0.32, 0.12), 0.42)
    m["sofa_charcoal"]   = _new_pbr("PKRW_Sofa_Charcoal",  (0.20, 0.22, 0.25), 0.86)
    m["sofa_slate"]      = _new_pbr("PKRW_Sofa_Slate",     (0.32, 0.36, 0.42), 0.86)
    m["chair_gold"]      = _new_pbr("PKRW_Chair_Gold",     (0.68, 0.54, 0.24), 0.78)
    m["chair_navy"]      = _new_pbr("PKRW_Chair_Navy",     (0.14, 0.22, 0.36), 0.80)
    m["chair_teal"]      = _new_pbr("PKRW_Chair_Teal",     (0.14, 0.38, 0.38), 0.80)
    m["bed_cream"]       = _new_pbr("PKRW_Bed_Cream",      (0.90, 0.88, 0.82), 0.88)
    m["concrete"]        = _new_pbr("PKRW_Concrete",       (0.66, 0.65, 0.62), 0.88)
    m["lawn"]            = _new_pbr("PKRW_Lawn",           (0.17, 0.31, 0.12), 0.94)
    m["mulch"]           = _new_pbr("PKRW_Mulch",          (0.16, 0.11, 0.08), 0.96)
    m["bark"]            = _new_pbr("PKRW_Bark",           (0.22, 0.16, 0.12), 0.92)
    m["leaf_a"]          = _new_pbr("PKRW_Leaf_A",         (0.16, 0.36, 0.13), 0.66)
    m["leaf_b"]          = _new_pbr("PKRW_Leaf_B",         (0.24, 0.44, 0.16), 0.66)
    m["shrub_leaf"]      = _new_pbr("PKRW_Shrub_Leaf",     (0.14, 0.32, 0.14), 0.72)

    # Glazing & Emissives
    m["glass_ext"]       = _new_single_sheet_glass("PKRW_Glass_Ext")
    m["glass_frosted"]   = _new_frosted_glass("PKRW_Glass_Frosted")
    m["mirror_glass"]    = _new_pbr("PKRW_Mirror",         (0.86, 0.88, 0.90), 0.04, 0.98)
    m["emit_warm"]       = _new_emit_mat("PKRW_Emit_Warm", (1.00, 0.92, 0.76), 5.5)
    m["emit_cool"]       = _new_emit_mat("PKRW_Emit_Cool", (0.96, 0.98, 1.00), 6.0)

    # Packed 2x-Supersampled Signage & Art Textures
    m["PKRW_Sign_Monument"]  = _new_sign_mat("PKRW_Sign_Monument",  tex_dir, "pkrw_sign_monument.png",  0.0, 0.42)
    m["PKRW_Sign_Starbucks"] = _new_sign_mat("PKRW_Sign_Starbucks", tex_dir, "pkrw_sign_starbucks.png", 0.35, 0.30)
    m["PKRW_Menu_Starbucks"] = _new_sign_mat("PKRW_Menu_Starbucks", tex_dir, "pkrw_menu_starbucks.png", 0.65, 0.30)
    m["PKRW_Sign_Market"]    = _new_sign_mat("PKRW_Sign_Market",    tex_dir, "pkrw_sign_market.png",    0.30, 0.32)
    m["PKRW_Sign_Lobby"]     = _new_sign_mat("PKRW_Sign_Lobby",     tex_dir, "pkrw_sign_lobby.png",     0.12, 0.35)
    m["PKRW_Sign_Exit"]      = _new_sign_mat("PKRW_Sign_Exit",      tex_dir, "pkrw_sign_exit.png",      2.80, 0.25)
    m["PKRW_Art_Parker"]     = _new_sign_mat("PKRW_Art_Parker",     tex_dir, "pkrw_art_parker.png",     0.0, 0.42)
    m["PKRW_Display_Screen"] = _new_sign_mat("PKRW_Display_Screen", tex_dir, "pkrw_display_screen.png", 1.15, 0.22)
    return m
