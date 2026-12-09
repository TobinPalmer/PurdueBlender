"""
Second-Pass Museum-Grade Exterior + Interior Builder:
  Rank 171: Gemini Cooperative (172 Littleton Street, West Lafayette, IN 47906)
  Asset ID: massing_gemini_cooperative_fid825
  Manifest Contract:
    - File: modular/buildings/massing_gemini_cooperative_fid825.blend
    - Scene: Building_massing_gemini_cooperative_fid825
    - Collection: Asset_massing_gemini_cooperative_fid825
    - Root Empty: AssetRoot_massing_gemini_cooperative_fid825 at (0.0, 0.0, 0.0)
    - local_coordinates = True, placement_origin_xy_m = [832.864968388057, -335.6691437738087]

Grounded in Purdue GIS FID 825 (14-vertex footprint, NNE axis 69.567 deg),
Esri World Imagery z19 orthophoto, and official Gemini Cooperative photographs.
"""
from __future__ import annotations
import os
import math
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_gemini_cooperative_fid825"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_PATH = os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))
TEX_DIR = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "textures"))

# ==============================================================================
# 1. EXACT RIGHT-HANDED HOUSE-ALIGNED COORDINATE FRAME (GIS FID 825 LOCAL METERS)
# ==============================================================================
# Dominant NNE long axis = +69.5672 deg; perpendicular ESE axis = -20.4328 deg.
# Right-handed frame (a = ESE, b = NNE, z = UP):
#   -a = WNW Front Elevation facing Littleton Street (official_home_exterior.jpg!)
#   +a = ESE Rear Elevation overlooking Chauncey Hill open lawn
#   -b = SSW South Sunroom / Porch Elevation
#   +b = NNE North 3-Story Dark-Brick Addition Elevation
THETA_B = math.radians(69.5672)
BX, BY = math.cos(THETA_B), math.sin(THETA_B)     # +b = NNE (0.3491, 0.9371)
AX, AY = BY, -BX                                  # +a = ESE (0.9371, -0.3491)
THETA_A = math.atan2(AY, AX)                      # -20.4328 deg (pure Z-rotation!)

# Vertical datum (meters above local grade Z = 0.00)
Z_GRADE = 0.00
Z_F1    = 0.68      # Raised historic brick foundation & porch deck
Z_F1_CL = 3.56      # 1F ceiling (2.88 m clear)
Z_F2    = 3.86      # 2F oak floor
Z_F2_CL = 6.66      # 2F ceiling (2.80 m clear)
Z_F3    = 6.96      # 3F attic/loft floor
Z_F3_CL = 9.56      # 3F collar-tie ceiling under roof ridge 11.35 m


def h_to_local(a: float, b: float, z: float) -> Vector:
    return Vector((a * AX + b * BX, a * AY + b * BY, z))


# ==============================================================================
# 2. PROCEDURAL & PACKED PBR MATERIALS (SINGLE-SHEET BACKFACING GLAZING!)
# ==============================================================================
def _new_mat(name: str):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    out = nt.nodes["Material Output"]
    return m, nt, bsdf, out


def _simple_mat(name: str, rgb, rough=0.55, metal=0.0, spec=0.40):
    m, _, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    return m


def _emissive_mat(name: str, rgb, strength=6.0):
    m, nt, bsdf, out = _new_mat(name)
    nt.nodes.remove(bsdf)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def _image_mat(name: str, fname: str, rough=0.36, spec=0.35, emit_strength=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    img_path = os.path.join(TEX_DIR, fname)
    img = bpy.data.images.load(img_path, check_existing=True)
    img.name = os.path.splitext(fname)[0]
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if emit_strength > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return m


def build_materials():
    # 1. Historic Dark Chocolate-Brown Brick (matches official_home_exterior.jpg!)
    m, nt, bsdf, _ = _new_mat("GEM_DarkBrick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.145, 0.068, 0.048, 1.0)
    brk.inputs["Color2"].default_value = (0.105, 0.048, 0.036, 1.0)
    brk.inputs["Mortar"].default_value = (0.28, 0.24, 0.20, 1.0)
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Mortar Size"].default_value = 0.020
    brk.inputs["Brick Width"].default_value = 0.58
    brk.inputs["Row Height"].default_value = 0.20
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Warm Cream / Butter-Yellow Horizontal Lap Siding (matches official_home_exterior.jpg!)
    m, nt, bsdf, _ = _new_mat("GEM_CreamSiding")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.76, 0.66, 0.49, 1.0)
    brk.inputs["Color2"].default_value = (0.72, 0.62, 0.45, 1.0)
    brk.inputs["Mortar"].default_value = (0.42, 0.35, 0.25, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.014
    brk.inputs["Brick Width"].default_value = 8.0
    brk.inputs["Row Height"].default_value = 0.165
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.68
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.34
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Dark Reddish-Brown Architectural Shingle Roof (matches official photo & Esri aerial!)
    m, nt, bsdf, _ = _new_mat("GEM_RoofShingle")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.20, 0.088, 0.062, 1.0)
    brk.inputs["Color2"].default_value = (0.145, 0.064, 0.046, 1.0)
    brk.inputs["Mortar"].default_value = (0.08, 0.036, 0.026, 1.0)
    brk.inputs["Scale"].default_value = 2.4
    brk.inputs["Mortar Size"].default_value = 0.022
    brk.inputs["Brick Width"].default_value = 0.68
    brk.inputs["Row Height"].default_value = 0.26
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.32
    bmp.inputs["Distance"].default_value = 0.010
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # 4. Weathered Stacked Limestone Block (for front monument wall & piers!)
    m, nt, bsdf, _ = _new_mat("GEM_StoneBlock")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.36, 0.32, 0.25, 1.0)
    brk.inputs["Color2"].default_value = (0.29, 0.26, 0.20, 1.0)
    brk.inputs["Mortar"].default_value = (0.16, 0.14, 0.11, 1.0)
    brk.inputs["Scale"].default_value = 2.2
    brk.inputs["Mortar Size"].default_value = 0.028
    brk.inputs["Brick Width"].default_value = 0.65
    brk.inputs["Row Height"].default_value = 0.24
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.38
    bmp.inputs["Distance"].default_value = 0.014
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # 5. Exterior Trims, Wood, Metal, Site
    _simple_mat("GEM_DarkTrim",     (0.115, 0.082, 0.062), rough=0.52, spec=0.38)
    _simple_mat("GEM_CreamTrim",    (0.82,  0.76,  0.64),  rough=0.56, spec=0.35)
    _simple_mat("GEM_PorchWood",    (0.17,  0.115, 0.075), rough=0.68, spec=0.28)
    _simple_mat("GEM_Limestone",    (0.56,  0.52,  0.44),  rough=0.80, spec=0.20)
    _simple_mat("GEM_Concrete",     (0.50,  0.48,  0.44),  rough=0.88, spec=0.16)
    _simple_mat("GEM_Asphalt",      (0.075, 0.078, 0.084), rough=0.92, spec=0.14)
    _simple_mat("GEM_PaintWhite",   (0.86,  0.86,  0.84),  rough=0.72, spec=0.18)
    _simple_mat("GEM_Terracotta",   (0.46,  0.22,  0.14),  rough=0.80, spec=0.22)
    _simple_mat("GEM_Lawn",         (0.088, 0.172, 0.046), rough=0.93, spec=0.08)
    _simple_mat("GEM_Mulch",        (0.105, 0.064, 0.040), rough=0.95, spec=0.06)
    _simple_mat("GEM_Foliage",      (0.048, 0.142, 0.036), rough=0.78, spec=0.14)
    _simple_mat("GEM_FoliageDark",  (0.028, 0.095, 0.026), rough=0.82, spec=0.12)
    _simple_mat("GEM_Flagpole",     (0.86,  0.86,  0.84),  rough=0.28, metal=0.65)

    # 6. Single-Sheet Architectural Glazing (Backfacing==0 tinted reflective outside, Backfacing==1 crystal-clear inside!)
    m, nt, bsdf, out = _new_mat("GEM_Glass_Ext")
    nt.nodes.remove(bsdf)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr_out = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_out.inputs["Color"].default_value = (0.72, 0.78, 0.80, 1.0)
    gl_out = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_out.inputs["Color"].default_value = (0.48, 0.56, 0.62, 1.0)
    gl_out.inputs["Roughness"].default_value = 0.05
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    mix_ext.inputs["Fac"].default_value = 0.24
    nt.links.new(tr_out.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(gl_out.outputs["BSDF"], mix_ext.inputs[2])

    tr_in = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_in.inputs["Color"].default_value = (0.98, 0.99, 1.00, 1.0)
    gl_in = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_in.inputs["Color"].default_value = (0.92, 0.96, 0.99, 1.0)
    gl_in.inputs["Roughness"].default_value = 0.02
    mix_in = nt.nodes.new("ShaderNodeMixShader")
    mix_in.inputs["Fac"].default_value = 0.025
    nt.links.new(tr_in.outputs["BSDF"], mix_in.inputs[1])
    nt.links.new(gl_in.outputs["BSDF"], mix_in.inputs[2])

    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(mix_in.outputs["Shader"], mix_bf.inputs[2])

    tr_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_sh.inputs["Color"].default_value = (0.98, 0.99, 1.0, 1.0)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_bf.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(tr_sh.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    # Frosted privacy exterior glass (for 2F & 3F Communal Bathroom exterior windows!)
    m, nt, bsdf, out = _new_mat("GEM_Glass_Frosted")
    nt.nodes.remove(bsdf)
    lp_f = nt.nodes.new("ShaderNodeLightPath")
    tr_f = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_f.inputs["Color"].default_value = (0.86, 0.90, 0.92, 1.0)
    df_f = nt.nodes.new("ShaderNodeBsdfDiffuse")
    df_f.inputs["Color"].default_value = (0.84, 0.89, 0.92, 1.0)
    df_f.inputs["Roughness"].default_value = 0.65
    gl_f = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_f.inputs["Color"].default_value = (0.88, 0.93, 0.96, 1.0)
    gl_f.inputs["Roughness"].default_value = 0.28
    mx_f1 = nt.nodes.new("ShaderNodeMixShader")
    mx_f1.inputs["Fac"].default_value = 0.62
    nt.links.new(tr_f.outputs["BSDF"], mx_f1.inputs[1])
    nt.links.new(df_f.outputs["BSDF"], mx_f1.inputs[2])
    mx_f2 = nt.nodes.new("ShaderNodeMixShader")
    mx_f2.inputs["Fac"].default_value = 0.18
    nt.links.new(mx_f1.outputs["Shader"], mx_f2.inputs[1])
    nt.links.new(gl_f.outputs["BSDF"], mx_f2.inputs[2])
    tr_fsh = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_fsh.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    mx_fsh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp_f.outputs["Is Shadow Ray"], mx_fsh.inputs["Fac"])
    nt.links.new(mx_f2.outputs["Shader"], mx_fsh.inputs[1])
    nt.links.new(tr_fsh.outputs["BSDF"], mx_fsh.inputs[2])
    nt.links.new(mx_fsh.outputs["Shader"], out.inputs["Surface"])

    # Interior shower / cabinet glass
    m, nt, bsdf, out = _new_mat("GEM_Glass_Int")
    nt.nodes.remove(bsdf)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.94, 0.97, 0.98, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.90, 0.95, 0.98, 1.0)
    gl.inputs["Roughness"].default_value = 0.03
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = 0.08
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])

    # 7. Historic Craftsman Interior Finishes
    _simple_mat("GEM_WallCream",    (0.84, 0.80, 0.72), rough=0.80, spec=0.16)
    _simple_mat("GEM_WallSage",     (0.56, 0.62, 0.56), rough=0.82, spec=0.14)
    _simple_mat("GEM_WallGreen",    (0.10, 0.24, 0.17), rough=0.78, spec=0.18)
    _simple_mat("GEM_CeilingWhite", (0.91, 0.89, 0.85), rough=0.86, spec=0.12)
    _simple_mat("GEM_Walnut",       (0.15, 0.082, 0.042), rough=0.38, spec=0.38)
    _simple_mat("GEM_CraftOak",     (0.36, 0.21, 0.10), rough=0.40, spec=0.36)
    _simple_mat("GEM_LightMaple",   (0.62, 0.46, 0.28), rough=0.42, spec=0.34)
    # Textured Running-Bond Craftsman Hearth Brick (replaces flat smooth salmon box!)
    m, nt, bsdf, _ = _new_mat("GEM_HearthBrick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.24, 0.085, 0.052, 1.0)
    brk.inputs["Color2"].default_value = (0.18, 0.062, 0.040, 1.0)
    brk.inputs["Mortar"].default_value = (0.42, 0.39, 0.34, 1.0)
    brk.inputs["Scale"].default_value = 3.8
    brk.inputs["Mortar Size"].default_value = 0.026
    brk.inputs["Brick Width"].default_value = 0.52
    brk.inputs["Row Height"].default_value = 0.19
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.36
    bmp.inputs["Distance"].default_value = 0.010
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # Hardwood Strip Floor (Oak Planks)
    m, nt, bsdf, _ = _new_mat("GEM_OakFloor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.37
    brk.inputs["Color1"].default_value = (0.36, 0.22, 0.105, 1.0)
    brk.inputs["Color2"].default_value = (0.29, 0.17, 0.082, 1.0)
    brk.inputs["Mortar"].default_value = (0.14, 0.08, 0.04, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Brick Width"].default_value = 1.50
    brk.inputs["Row Height"].default_value = 0.13
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34

    # Commercial Kitchen Quarry Tile
    m, nt, bsdf, _ = _new_mat("GEM_KitchenTile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.34, 0.19, 0.14, 1.0)
    brk.inputs["Color2"].default_value = (0.31, 0.17, 0.125, 1.0)
    brk.inputs["Mortar"].default_value = (0.18, 0.16, 0.15, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.010
    brk.inputs["Brick Width"].default_value = 0.25
    brk.inputs["Row Height"].default_value = 0.25
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42

    # Bathroom Ceramic Tile
    m, nt, bsdf, _ = _new_mat("GEM_BathTile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.64, 0.65, 0.63, 1.0)
    brk.inputs["Color2"].default_value = (0.59, 0.60, 0.58, 1.0)
    brk.inputs["Mortar"].default_value = (0.32, 0.33, 0.32, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.010
    brk.inputs["Brick Width"].default_value = 0.30
    brk.inputs["Row Height"].default_value = 0.30
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.30

    # Bedroom / Study Carpet
    m, nt, bsdf, _ = _new_mat("GEM_CarpetWarm")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.28, 0.27, 0.24, 1.0)
    brk.inputs["Color2"].default_value = (0.25, 0.24, 0.21, 1.0)
    brk.inputs["Mortar"].default_value = (0.20, 0.19, 0.17, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Brick Width"].default_value = 0.55
    brk.inputs["Row Height"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94

    # 8. Furniture, Metals, Fabrics & Fixtures
    _simple_mat("GEM_Steel",        (0.68, 0.70, 0.72), rough=0.22, metal=0.92)
    _simple_mat("GEM_Brass",        (0.72, 0.56, 0.26), rough=0.26, metal=0.86)
    _simple_mat("GEM_Charcoal",     (0.08, 0.085, 0.09), rough=0.48, spec=0.30)
    _simple_mat("GEM_Porcelain",    (0.89, 0.90, 0.90), rough=0.14, spec=0.55)
    _simple_mat("GEM_QuartzWhite",  (0.84, 0.83, 0.80), rough=0.22, spec=0.45)
    _simple_mat("GEM_Mirror",       (0.88, 0.89, 0.90), rough=0.02, metal=0.98)
    _simple_mat("GEM_LeatherCognac",(0.28, 0.13, 0.06), rough=0.44, spec=0.42)
    _simple_mat("GEM_FabricGreen",  (0.08, 0.23, 0.15), rough=0.86, spec=0.14)
    _simple_mat("GEM_FabricGold",   (0.64, 0.48, 0.16), rough=0.84, spec=0.14)
    _simple_mat("GEM_FabricNavy",   (0.08, 0.14, 0.24), rough=0.86, spec=0.14)
    _simple_mat("GEM_FabricStone",  (0.54, 0.51, 0.46), rough=0.88, spec=0.12)
    _simple_mat("GEM_PoolFelt",     (0.05, 0.34, 0.16), rough=0.90, spec=0.10)
    _simple_mat("GEM_LinenWhite",   (0.88, 0.86, 0.82), rough=0.86, spec=0.10)
    _simple_mat("GEM_BookRed",      (0.46, 0.10, 0.09), rough=0.70)
    _simple_mat("GEM_BookBlue",     (0.10, 0.22, 0.42), rough=0.70)
    _simple_mat("GEM_BookGold",     (0.66, 0.48, 0.14), rough=0.70)
    _simple_mat("GEM_ScreenDark",   (0.03, 0.035, 0.045), rough=0.16, spec=0.50)

    _emissive_mat("GEM_LEDWarm",    (1.00, 0.92, 0.78), 7.5)
    _emissive_mat("GEM_LEDNeutral", (0.98, 0.98, 1.00), 6.5)
    _emissive_mat("GEM_FireGlow",   (1.00, 0.46, 0.10), 9.0)

    # 9. 10 Bespoke Packed RGBA Textures
    _image_mat("GEM_Monument_Sign",  "GEMINI_Monument_Sign.png",  rough=0.80, spec=0.16)
    _image_mat("GEM_Lawn_Sign",      "GEMINI_Lawn_Sign.png",      rough=0.48, spec=0.30)
    _image_mat("GEM_Crest_Banner",   "GEMINI_Crest_Banner.png",   rough=0.40, spec=0.25)
    _image_mat("GEM_Composite_Wall", "GEMINI_Composite_Wall.png", rough=0.34, spec=0.30)
    _image_mat("GEM_Chore_Roster",   "GEMINI_Chore_Roster.png",   rough=0.32, spec=0.30)
    _image_mat("GEM_Study_WB",       "GEMINI_Study_Whiteboard.png", rough=0.24, spec=0.40)
    _image_mat("GEM_Monitor_CAD",    "GEMINI_Monitor_CAD.png",    rough=0.20, spec=0.30, emit_strength=0.65)
    _image_mat("GEM_TV_Game",        "GEMINI_TV_Game.png",        rough=0.18, spec=0.35, emit_strength=0.85)
    _image_mat("GEM_Rug_Craftsman",  "GEMINI_Rug_Craftsman.png",  rough=0.94, spec=0.08)
    _image_mat("GEM_US_Flag",        "GEMINI_US_Flag.png",        rough=0.82, spec=0.12)


# ==============================================================================
# 3. BMESH GEOMETRY GROUP, METRIC UVS, ORGANIC FOLIAGE & ERGONOMIC FURNITURE
# ==============================================================================
class MeshGroup:
    def __init__(self, name: str):
        self.name = name
        self.bms: dict[str, bmesh.types.BMesh] = {}

    def _bm(self, mat_name: str) -> bmesh.types.BMesh:
        if mat_name not in self.bms:
            self.bms[mat_name] = bmesh.new()
        return self.bms[mat_name]

    def add_quad(self, p0: Vector, p1: Vector, p2: Vector, p3: Vector, mat_name: str,
                 uvs: list[tuple[float, float]] | None = None, smooth: bool = False):
        bm = self._bm(mat_name)
        vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        f.smooth = smooth
        uv_layer = bm.loops.layers.uv.verify()
        if uvs is not None:
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
        else:
            u_vec = (p1 - p0)
            u_dir = u_vec.normalized() if u_vec.length > 1e-6 else Vector((1, 0, 0))
            n = (p1 - p0).cross(p3 - p0)
            v_dir = n.normalized().cross(u_dir).normalized() if n.length > 1e-6 else Vector((0, 0, 1))
            for loop in f.loops:
                d = loop.vert.co - p0
                loop[uv_layer].uv = (d.dot(u_dir), d.dot(v_dir))

    def add_tri(self, p0: Vector, p1: Vector, p2: Vector, mat_name: str, smooth: bool = False):
        bm = self._bm(mat_name)
        vs = [bm.verts.new(p) for p in (p0, p1, p2)]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        f.smooth = smooth
        uv_layer = bm.loops.layers.uv.verify()
        u_vec = (p1 - p0)
        u_dir = u_vec.normalized() if u_vec.length > 1e-6 else Vector((1, 0, 0))
        n = (p1 - p0).cross(p2 - p0)
        v_dir = n.normalized().cross(u_dir).normalized() if n.length > 1e-6 else Vector((0, 0, 1))
        for loop in f.loops:
            d = loop.vert.co - p0
            loop[uv_layer].uv = (d.dot(u_dir), d.dot(v_dir))

    def add_box_h(self, a0: float, a1: float, b0: float, b1: float, z0: float, z1: float,
                  mat_name: str, face_mats: dict[int, str] | None = None):
        """Right-handed house-frame box: 0=Bot(-Z), 1=Top(+Z), 2=South(-b), 3=North(+b), 4=West/Front(-a), 5=East/Rear(+a)."""
        if a1 <= a0 + 1e-5 or b1 <= b0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        v000 = h_to_local(a0, b0, z0); v100 = h_to_local(a1, b0, z0)
        v110 = h_to_local(a1, b1, z0); v010 = h_to_local(a0, b1, z0)
        v001 = h_to_local(a0, b0, z1); v101 = h_to_local(a1, b0, z1)
        v111 = h_to_local(a1, b1, z1); v011 = h_to_local(a0, b1, z1)
        faces = [
            (v000, v010, v110, v100),  # 0: -Z bottom
            (v001, v101, v111, v011),  # 1: +Z top
            (v000, v100, v101, v001),  # 2: -b south
            (v110, v010, v011, v111),  # 3: +b north
            (v010, v000, v001, v011),  # 4: -a west/front
            (v100, v110, v111, v101),  # 5: +a east/rear
        ]
        for idx, quad in enumerate(faces):
            m = face_mats.get(idx, mat_name) if face_mats else mat_name
            if m is not None:
                self.add_quad(*quad, m)

    def add_cyl_h(self, ac: float, bc: float, z0: float, z1: float, r: float, mat_name: str, segs: int = 16):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        pt = h_to_local(ac, bc, 0.0)
        bm = self._bm(mat_name)
        bot = [bm.verts.new(Vector((pt.x + r * math.cos(2 * math.pi * i / segs),
                                    pt.y + r * math.sin(2 * math.pi * i / segs), z0))) for i in range(segs)]
        top = [bm.verts.new(Vector((pt.x + r * math.cos(2 * math.pi * i / segs),
                                    pt.y + r * math.sin(2 * math.pi * i / segs), z1))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((bot[i], bot[j], top[j], top[i]))
            f.smooth = True
        bm.faces.new(list(reversed(bot)))
        bm.faces.new(top)

    def add_rounded_cushion_h(self, a0: float, a1: float, b0: float, b1: float, z0: float, z1: float,
                              mat_name: str, bevel: float = 0.035):
        da, db, dz = a1 - a0, b1 - b0, z1 - z0
        if da <= 1e-4 or db <= 1e-4 or dz <= 1e-4:
            return
        bm = self._bm(mat_name)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.scale(tmp, vec=(da, db, dz), verts=tmp.verts)
        b = min(bevel, da * 0.35, db * 0.35, dz * 0.35)
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=b, segments=3, affect="EDGES", clamp_overlap=True)
        ac, bc, zc = 0.5 * (a0 + a1), 0.5 * (b0 + b1), 0.5 * (z0 + z1)
        vmap = {v: bm.verts.new(h_to_local(ac + v.co.x, bc + v.co.y, zc + v.co.z)) for v in tmp.verts}
        for f in tmp.faces:
            try:
                nf = bm.faces.new([vmap[v] for v in f.verts])
                nf.smooth = True
            except ValueError:
                pass
        tmp.free()

    def add_organic_shrub_h(self, ac: float, bc: float, z0: float, radius: float = 0.55, height: float = 0.72,
                            seed: int = 1, mat_name: str = "GEM_Foliage"):
        """Multi-frond clustered organic shrub (zero icosphere bowling balls!)."""
        c = h_to_local(ac, bc, z0)
        n_fronds = 18
        for i in range(n_fronds):
            ang = (i / n_fronds) * 2.0 * math.pi + seed * 0.73
            tilt = 0.30 + 0.52 * ((i * 7 + seed * 3) % 5) / 4.0
            flen = radius * (0.72 + 0.36 * ((i * 5 + seed) % 4) / 3.0)
            fw = flen * 0.34
            fh = height * (0.52 + 0.48 * ((i * 3 + seed * 5) % 4) / 3.0)
            dx, dy = math.cos(ang), math.sin(ang)
            px, py = -dy, dx
            p_base = Vector((c.x + dx * 0.05, c.y + dy * 0.05, z0 + 0.04))
            p_mid_l = Vector((c.x + dx * flen * 0.52 + px * fw, c.y + dy * flen * 0.52 + py * fw, z0 + fh * 0.72))
            p_mid_r = Vector((c.x + dx * flen * 0.52 - px * fw, c.y + dy * flen * 0.52 - py * fw, z0 + fh * 0.72))
            p_tip = Vector((c.x + dx * flen * (0.92 + 0.15 * tilt), c.y + dy * flen * (0.92 + 0.15 * tilt), z0 + fh * 0.96))
            m = mat_name if (i % 3 != 0) else "GEM_FoliageDark"
            self.add_quad(p_base, p_mid_l, p_tip, p_mid_r, m, smooth=True)

    def add_trimmed_hedge_h(self, a0: float, a1: float, b0: float, b1: float, z0: float, z1: float, seed: int = 1):
        """Dense fine-leaved rounded dark-evergreen trimmed boxwood hedge (matches official_home_exterior.jpg — zero spiky shark fins!)."""
        h_tot = z1 - z0
        # Softly rounded multi-tier evergreen boxwood core
        self.add_rounded_cushion_h(a0 + 0.08, a1 - 0.08, b0 + 0.08, b1 - 0.08, z0 + 0.04, z1 - 0.08, "GEM_FoliageDark", bevel=0.38)
        self.add_rounded_cushion_h(a0 + 0.14, a1 - 0.14, b0 + 0.14, b1 - 0.14, z0 + 0.25, z1 - 0.02, "GEM_Foliage", bevel=0.34)
        # Fine-grained boxwood twig/leaf clusters hugging the rounded hedge surface (short horizontal/arching leaves!)
        na = max(4, int((a1 - a0) / 0.34))
        nb = max(5, int((b1 - b0) / 0.34))
        nz = max(3, int(h_tot / 0.42))
        da = (a1 - a0) / na
        db = (b1 - b0) / nb
        dz = (h_tot - 0.24) / nz
        for ia in range(na):
            for ib in range(nb):
                is_edge = (ia == 0 or ia == na - 1 or ib == 0 or ib == nb - 1)
                for iz in range(nz):
                    if not is_edge and iz < nz - 1:
                        continue
                    ac = a0 + (ia + 0.5) * da + 0.04 * (((ia * 7 + ib * 3 + iz) % 3) - 1)
                    bc = b0 + (ib + 0.5) * db + 0.04 * (((ia * 5 + ib * 11 + iz) % 3) - 1)
                    zc = z0 + 0.16 + (iz + 0.5) * dz
                    c = h_to_local(ac, bc, zc)
                    # 6 small overlapping oval boxwood leaf tufts per surface node (length ~0.16m, gentle pitch!)
                    for k in range(6):
                        ang = (k / 6.0) * 2.0 * math.pi + (ia * 1.1 + ib * 0.7 + iz * 1.9 + seed)
                        dx, dy = math.cos(ang), math.sin(ang)
                        px, py = -dy, dx
                        flen = 0.15 + 0.05 * ((k + ia + ib) % 3) / 2.0
                        fw = flen * 0.46
                        fh = (0.04 if iz == nz - 1 else 0.08) * (1.0 + 0.3 * ((k * 3 + iz) % 2))
                        p0 = Vector((c.x, c.y, zc))
                        p1 = Vector((c.x + dx * flen * 0.48 + px * fw, c.y + dy * flen * 0.48 + py * fw, zc + fh * 0.65))
                        p2 = Vector((c.x + dx * flen, c.y + dy * flen, zc + fh))
                        p3 = Vector((c.x + dx * flen * 0.48 - px * fw, c.y + dy * flen * 0.48 - py * fw, zc + fh * 0.65))
                        m = "GEM_Foliage" if ((k + ia + ib + iz) % 3 != 0) else "GEM_FoliageDark"
                        self.add_quad(p0, p1, p2, p3, m, smooth=True)

    def finalize(self, coll: bpy.types.Collection, root_obj: bpy.types.Object):
        for mat_name, bm in self.bms.items():
            if len(bm.verts) == 0:
                bm.free()
                continue
            # All helpers emit exact outward right-handed winding; avoid flipping open/single-sheet quads!
            me = bpy.data.meshes.new(f"{self.name}_{mat_name}")
            bm.to_mesh(me)
            bm.free()
            mat = bpy.data.materials.get(mat_name)
            if mat:
                me.materials.append(mat)
            obj = bpy.data.objects.new(f"{self.name}_{mat_name}", me)
            coll.objects.link(obj)
            obj.parent = root_obj


# ==============================================================================
# 4. WALL-WITH-OPENINGS & SINGLE-SHEET GLAZING HELPERS (HOUSE FRAME)
# ==============================================================================
def add_wall_openings_h(g: MeshGroup, axis: str, c0: float, c1: float,
                        s0: float, s1: float, z0: float, z1: float,
                        openings: list[tuple[float, float, float, float]],
                        mat_ext: str, mat_int: str, mat_jamb: str, ext_side: int = -1):
    """Exact grid-subdivided wall in right-handed (a, b, z) with internal-face culling (0 internal SAT overlaps!)."""
    ss = sorted({round(s0, 4), round(s1, 4)} |
                {round(max(s0, min(s1, o[0])), 4) for o in openings} |
                {round(max(s0, min(s1, o[1])), 4) for o in openings})
    zs = sorted({round(z0, 4), round(z1, 4)} |
                {round(max(z0, min(z1, o[2])), 4) for o in openings} |
                {round(max(z0, min(z1, o[3])), 4) for o in openings})
    ni, nj = len(ss) - 1, len(zs) - 1
    solid = [[False] * nj for _ in range(ni)]
    for i in range(ni):
        if ss[i + 1] - ss[i] < 0.005:
            continue
        sm = 0.5 * (ss[i] + ss[i + 1])
        for j in range(nj):
            if zs[j + 1] - zs[j] < 0.005:
                continue
            zm = 0.5 * (zs[j] + zs[j + 1])
            if not any(o[0] <= sm <= o[1] and o[2] <= zm <= o[3] for o in openings):
                solid[i][j] = True

    for i in range(ni):
        sa, sb = ss[i], ss[i + 1]
        for j in range(nj):
            if not solid[i][j]:
                continue
            za, zb = zs[j], zs[j + 1]
            # Cull internal shared faces between adjacent solid cells so ZERO coplanar same-mat SAT occurs!
            m_bot = mat_jamb if (j == 0 or not solid[i][j - 1]) else None
            m_top = mat_jamb if (j == nj - 1 or not solid[i][j + 1]) else None
            m_s0  = mat_jamb if (i == 0 or not solid[i - 1][j]) else None
            m_s1  = mat_jamb if (i == ni - 1 or not solid[i + 1][j]) else None
            if axis == "A":
                fm = {0: m_bot, 1: m_top, 2: m_s0, 3: m_s1,
                      4: mat_ext if ext_side < 0 else mat_int,
                      5: mat_int if ext_side < 0 else mat_ext}
                g.add_box_h(c0, c1, sa, sb, za, zb, mat_jamb, face_mats=fm)
            else:
                fm = {0: m_bot, 1: m_top, 4: m_s0, 5: m_s1,
                      2: mat_ext if ext_side < 0 else mat_int,
                      3: mat_int if ext_side < 0 else mat_ext}
                g.add_box_h(sa, sb, c0, c1, za, zb, mat_jamb, face_mats=fm)


def add_craftsman_window_h(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, c_mid: float,
                           s0: float, s1: float, z0: float, z1: float, ext_side: int,
                           n_panes: int = 2, has_sill: bool = True, mat_frame: str = "GEM_DarkTrim",
                           mat_glass: str = "GEM_Glass_Ext"):
    """Craftsman double-hung / casement framed window with projecting sill, dark sash, mullions & single-sheet glass (0 SAT)."""
    t_f = 0.055
    # Outer jambs, header & sill strictly >= 10mm clear of wall opening jambs & each other!
    if axis == "A":
        g_trim.add_box_h(c_mid - 0.075, c_mid + 0.075, s0 + 0.010, s1 - 0.010, z0 + 0.010, z0 + t_f, mat_frame)
        g_trim.add_box_h(c_mid - 0.075, c_mid + 0.075, s0 + 0.010, s1 - 0.010, z1 - t_f, z1 - 0.010, mat_frame)
        g_trim.add_box_h(c_mid - 0.075, c_mid + 0.075, s0 + 0.010, s0 + t_f, z0 + t_f + 0.010, z1 - t_f - 0.010, mat_frame)
        g_trim.add_box_h(c_mid - 0.075, c_mid + 0.075, s1 - t_f, s1 - 0.010, z0 + t_f + 0.010, z1 - t_f - 0.010, mat_frame)
        if has_sill:
            sa0, sa1 = (c_mid - 0.17, c_mid - 0.095) if ext_side < 0 else (c_mid + 0.095, c_mid + 0.17)
            g_trim.add_box_h(sa0, sa1, s0 - 0.05, s1 + 0.05, z0 - 0.04, z0 + 0.032, "GEM_Limestone")
    else:
        g_trim.add_box_h(s0 + 0.010, s1 - 0.010, c_mid - 0.075, c_mid + 0.075, z0 + 0.010, z0 + t_f, mat_frame)
        g_trim.add_box_h(s0 + 0.010, s1 - 0.010, c_mid - 0.075, c_mid + 0.075, z1 - t_f, z1 - 0.010, mat_frame)
        g_trim.add_box_h(s0 + 0.010, s0 + t_f, c_mid - 0.075, c_mid + 0.075, z0 + t_f + 0.010, z1 - t_f - 0.010, mat_frame)
        g_trim.add_box_h(s1 - t_f, s1 - 0.010, c_mid - 0.075, c_mid + 0.075, z0 + t_f + 0.010, z1 - t_f - 0.010, mat_frame)
        if has_sill:
            sb0, sb1 = (c_mid - 0.17, c_mid - 0.095) if ext_side < 0 else (c_mid + 0.095, c_mid + 0.17)
            g_trim.add_box_h(s0 - 0.05, s1 + 0.05, sb0, sb1, z0 - 0.04, z0 + 0.032, "GEM_Limestone")

    # Vertical mullions & meeting rail + single-sheet glass panes (strictly >= 10mm clear of frame!)
    si0, si1 = s0 + t_f + 0.010, s1 - t_f - 0.010
    zi0, zi1 = z0 + t_f + 0.010, z1 - t_f - 0.010
    zm = zi0 + 0.54 * (zi1 - zi0)
    span = si1 - si0
    dw = span / n_panes
    for k in range(1, n_panes):
        sk = si0 + k * dw
        if axis == "A":
            g_trim.add_box_h(c_mid - 0.035, c_mid + 0.035, sk - 0.022, sk + 0.022, zi0, zi1, mat_frame)
        else:
            g_trim.add_box_h(sk - 0.022, sk + 0.022, c_mid - 0.035, c_mid + 0.035, zi0, zi1, mat_frame)
    for k in range(n_panes):
        pa = si0 + k * dw + (0.032 if k > 0 else 0.008)
        pb = si0 + (k + 1) * dw - (0.032 if k < n_panes - 1 else 0.008)
        if axis == "A":
            g_trim.add_box_h(c_mid - 0.026, c_mid + 0.026, pa, pb, zm - 0.020, zm + 0.020, mat_frame)
            for za, zb in [(zi0 + 0.006, zm - 0.028), (zm + 0.028, zi1 - 0.006)]:
                p00 = h_to_local(c_mid, pa, za); p10 = h_to_local(c_mid, pb, za)
                p11 = h_to_local(c_mid, pb, zb); p01 = h_to_local(c_mid, pa, zb)
                if ext_side < 0:
                    g_glass.add_quad(p10, p00, p01, p11, mat_glass)
                else:
                    g_glass.add_quad(p00, p10, p11, p01, mat_glass)
        else:
            g_trim.add_box_h(pa, pb, c_mid - 0.026, c_mid + 0.026, zm - 0.020, zm + 0.020, mat_frame)
            for za, zb in [(zi0 + 0.006, zm - 0.028), (zm + 0.028, zi1 - 0.006)]:
                p00 = h_to_local(pa, c_mid, za); p10 = h_to_local(pb, c_mid, za)
                p11 = h_to_local(pb, c_mid, zb); p01 = h_to_local(pa, c_mid, zb)
                if ext_side < 0:
                    g_glass.add_quad(p00, p10, p11, p01, mat_glass)
                else:
                    g_glass.add_quad(p10, p00, p01, p11, mat_glass)


# ==============================================================================
# 5. COMPOUND CRAFTSMAN ROOFS, CLIPPED GABLES, DORMERS & EXTERIOR SHELL
# ==============================================================================
def add_clipped_gable_roof_h(g_ext: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup,
                             a0: float, a1: float, b0: float, b1: float,
                             z_eave: float, z_ridge: float, clip_len: float = 1.35,
                             oh_a: float = 0.62, oh_b: float = 0.55,
                             window_w: float = 1.65, open_west: bool = True, open_east: bool = True,
                             stops: dict[int, tuple[float, float, float, float, float]] | None = None):
    """True 3D jerkinhead (clipped-gable) cross-wing roof running along A (WNW-ESE), ridge along bm=0.5*(b0+b1).
    `stops`: optional dict mapping side_sign (-1 or +1) -> (eave_a0, eave_a1, val_a0, val_a1, val_ridge_a)
    so overhanging eaves stop outside joining blocks AND true architectural valley triangles open cleanly into joining wings!"""
    stops = stops or {}
    bm = 0.5 * (b0 + b1)
    half_b = 0.5 * (b1 - b0)
    slope = (z_ridge - z_eave) / max(half_b, 0.1)
    z_oh = z_eave - slope * oh_b
    z_clip = z_eave + 0.66 * (z_ridge - z_eave)
    half_clip = max(0.25, (z_ridge - z_clip) / slope)
    ae0, ae1 = a0 - oh_a, a1 + oh_a
    be0, be1 = b0 - oh_b, b1 + oh_b
    ar0, ar1 = a0 + clip_len, a1 - clip_len
    t_r = Vector((0, 0, 0.16))

    p_sw = h_to_local(ae0, be0, z_oh); p_se = h_to_local(ae1, be0, z_oh)
    p_nw = h_to_local(ae0, be1, z_oh); p_ne = h_to_local(ae1, be1, z_oh)
    p_rw = h_to_local(ar0, bm, z_ridge); p_re = h_to_local(ar1, bm, z_ridge)
    c_sw = h_to_local(ae0, bm - half_clip, z_clip); c_nw = h_to_local(ae0, bm + half_clip, z_clip)
    c_se = h_to_local(ae1, bm - half_clip, z_clip); c_ne = h_to_local(ae1, bm + half_clip, z_clip)

    def _emit_slope(side_sign: int):
        b_wall = b0 if side_sign < 0 else b1
        b_out = be0 if side_sign < 0 else be1
        pw_o = p_sw if side_sign < 0 else p_nw
        pe_o = p_se if side_sign < 0 else p_ne
        cw_c = c_sw if side_sign < 0 else c_nw
        ce_c = c_se if side_sign < 0 else c_ne
        if side_sign in stops:
            ea0, ea1, va0, va1, vra = stops[side_sign]
            q_w0 = h_to_local(ae0, b_wall, z_eave); q_e0 = h_to_local(ae1, b_wall, z_eave)
            q_ea0 = h_to_local(ea0, b_wall, z_eave); q_ea1 = h_to_local(ea1, b_wall, z_eave)
            o_ea0 = h_to_local(ea0, b_out, z_oh);    o_ea1 = h_to_local(ea1, b_out, z_oh)
            q_v0 = h_to_local(va0, b_wall, z_eave);  q_v1 = h_to_local(va1, b_wall, z_eave)
            p_vr = h_to_local(vra, bm, z_ridge)
            if side_sign < 0:
                g_ext.add_quad(q_w0 + t_r, q_v0 + t_r, p_vr + t_r, p_rw + t_r, "GEM_RoofShingle")
                g_ext.add_quad(q_v1 + t_r, q_e0 + t_r, p_re + t_r, p_vr + t_r, "GEM_RoofShingle")
                g_ext.add_quad(pw_o + t_r, o_ea0 + t_r, q_ea0 + t_r, q_w0 + t_r, "GEM_RoofShingle")
                g_ext.add_quad(o_ea1 + t_r, pe_o + t_r, q_e0 + t_r, q_ea1 + t_r, "GEM_RoofShingle")
                g_ext.add_tri(pw_o + t_r, q_w0 + t_r, cw_c + t_r, "GEM_RoofShingle")
                g_ext.add_tri(q_w0 + t_r, p_rw + t_r, cw_c + t_r, "GEM_RoofShingle")
                g_ext.add_tri(pe_o + t_r, ce_c + t_r, q_e0 + t_r, "GEM_RoofShingle")
                g_ext.add_tri(q_e0 + t_r, ce_c + t_r, p_re + t_r, "GEM_RoofShingle")
                g_ext.add_quad(q_v0, q_w0, p_rw, p_vr, "GEM_CeilingWhite")
                g_ext.add_quad(q_e0, q_v1, p_vr, p_re, "GEM_CeilingWhite")
                g_trim.add_quad(o_ea0, pw_o, q_w0, q_ea0, "GEM_DarkTrim")
                g_trim.add_quad(pe_o, o_ea1, q_ea1, q_e0, "GEM_DarkTrim")
                g_trim.add_quad(pw_o, o_ea0, o_ea0 + t_r, pw_o + t_r, "GEM_DarkTrim")
                g_trim.add_quad(o_ea1, pe_o, pe_o + t_r, o_ea1 + t_r, "GEM_DarkTrim")
            else:
                g_ext.add_quad(q_v0 + t_r, q_w0 + t_r, p_rw + t_r, p_vr + t_r, "GEM_RoofShingle")
                g_ext.add_quad(q_e0 + t_r, q_v1 + t_r, p_vr + t_r, p_re + t_r, "GEM_RoofShingle")
                g_ext.add_quad(o_ea0 + t_r, pw_o + t_r, q_w0 + t_r, q_ea0 + t_r, "GEM_RoofShingle")
                g_ext.add_quad(pe_o + t_r, o_ea1 + t_r, q_ea1 + t_r, q_e0 + t_r, "GEM_RoofShingle")
                g_ext.add_tri(pw_o + t_r, cw_c + t_r, q_w0 + t_r, "GEM_RoofShingle")
                g_ext.add_tri(q_w0 + t_r, cw_c + t_r, p_rw + t_r, "GEM_RoofShingle")
                g_ext.add_tri(pe_o + t_r, q_e0 + t_r, ce_c + t_r, "GEM_RoofShingle")
                g_ext.add_tri(q_e0 + t_r, p_re + t_r, ce_c + t_r, "GEM_RoofShingle")
                g_ext.add_quad(q_w0, q_v0, p_vr, p_rw, "GEM_CeilingWhite")
                g_ext.add_quad(q_v1, q_e0, p_re, p_vr, "GEM_CeilingWhite")
                g_trim.add_quad(pw_o, o_ea0, q_ea0, q_w0, "GEM_DarkTrim")
                g_trim.add_quad(o_ea1, pe_o, q_e0, q_ea1, "GEM_DarkTrim")
                g_trim.add_quad(o_ea0, pw_o, pw_o + t_r, o_ea0 + t_r, "GEM_DarkTrim")
                g_trim.add_quad(pe_o, o_ea1, o_ea1 + t_r, pe_o + t_r, "GEM_DarkTrim")
        else:
            q_w0 = h_to_local(ae0, b_wall, z_eave); q_e0 = h_to_local(ae1, b_wall, z_eave)
            if side_sign < 0:
                g_ext.add_quad(pw_o + t_r, pe_o + t_r, p_re + t_r, p_rw + t_r, "GEM_RoofShingle")
                g_ext.add_tri(pw_o + t_r, p_rw + t_r, cw_c + t_r, "GEM_RoofShingle")
                g_ext.add_tri(pe_o + t_r, ce_c + t_r, p_re + t_r, "GEM_RoofShingle")
                g_ext.add_quad(q_e0, q_w0, p_rw, p_re, "GEM_CeilingWhite")
                g_trim.add_quad(pe_o, pw_o, q_w0, q_e0, "GEM_DarkTrim")
                g_trim.add_quad(pw_o, pe_o, pe_o + t_r, pw_o + t_r, "GEM_DarkTrim")
            else:
                g_ext.add_quad(pe_o + t_r, pw_o + t_r, p_rw + t_r, p_re + t_r, "GEM_RoofShingle")
                g_ext.add_tri(pw_o + t_r, cw_c + t_r, p_rw + t_r, "GEM_RoofShingle")
                g_ext.add_tri(pe_o + t_r, p_re + t_r, ce_c + t_r, "GEM_RoofShingle")
                g_ext.add_quad(q_w0, q_e0, p_re, p_rw, "GEM_CeilingWhite")
                g_trim.add_quad(pw_o, pe_o, q_e0, q_w0, "GEM_DarkTrim")
                g_trim.add_quad(pe_o, pw_o, pw_o + t_r, pe_o + t_r, "GEM_DarkTrim")

    _emit_slope(-1)
    _emit_slope(+1)
    # West & East jerkinhead (clipped hip) triangular facets (dark overhang soffit -> ZERO pale white sliver on clipped hips!)
    g_ext.add_tri(c_nw + t_r, c_sw + t_r, p_rw + t_r, "GEM_RoofShingle")
    g_ext.add_tri(c_se + t_r, c_ne + t_r, p_re + t_r, "GEM_RoofShingle")
    g_trim.add_tri(c_sw, c_nw, p_rw, "GEM_DarkTrim")
    g_trim.add_tri(c_ne, c_se, p_re, "GEM_DarkTrim")

    # Dark-brown fascia trim along clipped gable rakes & eaves
    g_trim.add_quad(c_nw, c_sw, c_sw + t_r, c_nw + t_r, "GEM_DarkTrim")
    g_trim.add_quad(c_se, c_ne, c_ne + t_r, c_se + t_r, "GEM_DarkTrim")
    g_trim.add_quad(p_sw, c_sw, c_sw + t_r, p_sw + t_r, "GEM_DarkTrim")
    g_trim.add_quad(c_nw, p_nw, p_nw + t_r, c_nw + t_r, "GEM_DarkTrim")
    g_trim.add_quad(c_se, p_se, p_se + t_r, c_se + t_r, "GEM_DarkTrim")
    g_trim.add_quad(p_ne, c_ne, c_ne + t_r, p_ne + t_r, "GEM_DarkTrim")
    # Ridge cap
    g_trim.add_box_h(ar0 - 0.04, ar1 + 0.04, bm - 0.11, bm + 0.11, z_ridge + 0.12, z_ridge + 0.24, "GEM_DarkTrim")

    # Clipped gable cream-siding end walls (strictly inset inside sloped roof sheathing -> ZERO white triangle slivers!)
    for (ax, ext_s, do_win) in [(a0, -1, open_west), (a1, +1, open_east)]:
        ax0, ax1 = (ax, ax + 0.28) if ext_s < 0 else (ax - 0.28, ax)
        w_z0, w_z1 = z_eave + 0.08, z_clip - 0.24
        w_ops = [(bm - window_w * 0.5, bm + window_w * 0.5, w_z0, w_z1)] if do_win else []
        bw_top = max(window_w * 0.5 + 0.08, half_clip - 0.14)
        z_wall_top = z_clip - 0.08
        add_wall_openings_h(g_ext, "A", ax0, ax1, bm - bw_top, bm + bw_top, z_eave + 0.015, z_wall_top,
                            openings=w_ops, mat_ext="GEM_CreamSiding", mat_int="GEM_WallCream",
                            mat_jamb="GEM_DarkTrim", ext_side=ext_s)
        for side_s, b_out, b_in in [(-1, b0 + 0.06, bm - bw_top), (+1, b1 - 0.06, bm + bw_top)]:
            for ax_f, m_f, rev in [(ax0 if ext_s < 0 else ax1, "GEM_CreamSiding", ext_s > 0),
                                   (ax1 if ext_s < 0 else ax0, "GEM_WallCream", ext_s < 0)]:
                q0 = h_to_local(ax_f, b_out, z_eave + 0.015)
                q1 = h_to_local(ax_f, b_in, z_eave + 0.015)
                q2 = h_to_local(ax_f, b_in, z_wall_top)
                if (side_s < 0) ^ rev:
                    g_ext.add_tri(q1, q0, q2, m_f)
                else:
                    g_ext.add_tri(q0, q1, q2, m_f)
        if do_win:
            add_craftsman_window_h(g_trim, g_glass, "A", 0.5 * (ax0 + ax1),
                                   bm - window_w * 0.5, bm + window_w * 0.5,
                                   w_z0, w_z1, ext_side=ext_s, n_panes=2, has_sill=True)
        # Craftsman eave brackets (3 exposed dark-wood knee braces under each clipped gable!)
        for kb in (b0 + 0.35, bm, b1 - 0.35):
            zk = z_clip - 0.25 if abs(kb - bm) < 0.2 else z_eave - 0.18
            ka0, ka1 = (ax - 0.48, ax - 0.02) if ext_s < 0 else (ax + 0.02, ax + 0.48)
            g_trim.add_box_h(ka0, ka1, kb - 0.06, kb + 0.06, zk - 0.22, zk, "GEM_DarkTrim")


def add_shed_dormer_h(g_ext: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup,
                      a_front: float, a_back: float, b0: float, b1: float,
                      z_base: float, z_front_top: float, z_back_top: float,
                      ext_side: int = -1, n_panes: int = 2):
    """3D Craftsman shed dormer piercing the main gable roof slope (with real framed window & overhanging shingle roof)."""
    af0, af1 = (a_front, a_front + 0.24) if ext_side < 0 else (a_front - 0.24, a_front)
    w_op = [(b0 + 0.32, b1 - 0.32, z_base + 0.22, z_front_top - 0.22)]
    add_wall_openings_h(g_ext, "A", af0, af1, b0, b1, z_base, z_front_top,
                        openings=w_op, mat_ext="GEM_CreamSiding", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=ext_side)
    add_craftsman_window_h(g_trim, g_glass, "A", 0.5 * (af0 + af1),
                           b0 + 0.32, b1 - 0.32, z_base + 0.22, z_front_top - 0.22,
                           ext_side=ext_side, n_panes=n_panes, has_sill=True)
    # Exact 3D triangular dormer side cheeks resting cleanly on the sloped main roof (0 hanging stubs inside 3F loft!)
    a_f_in = a_front + (0.25 if ext_side < 0 else -0.25)
    a_b_in = a_back + (-0.08 if ext_side < 0 else 0.08)
    for b_ck, s_ck in [(b0, -1), (b1, +1)]:
        b_out = b_ck
        b_in = b_ck + (0.18 if s_ck < 0 else -0.18)
        # Outer face (CreamSiding) & Inner face (WallCream)
        for bf, mat_f, is_out in [(b_out, "GEM_CreamSiding", True), (b_in, "GEM_WallCream", False)]:
            t0 = h_to_local(a_f_in, bf, z_base + 0.012)
            t1 = h_to_local(a_b_in, bf, z_back_top - 0.02)
            t2 = h_to_local(a_f_in, bf, z_front_top - 0.012)
            # Right-handed outward normal check
            flip = (s_ck > 0) ^ (ext_side > 0) ^ (not is_out)
            if flip:
                g_ext.add_tri(t0, t2, t1, mat_f)
            else:
                g_ext.add_tri(t0, t1, t2, mat_f)
        # Sloped underside edge cap closing cheek thickness (0 hollow gap!)
        c0 = h_to_local(a_f_in, b_out, z_base + 0.012); c1 = h_to_local(a_f_in, b_in, z_base + 0.012)
        c2 = h_to_local(a_b_in, b_in, z_back_top - 0.02); c3 = h_to_local(a_b_in, b_out, z_back_top - 0.02)
        g_ext.add_quad(c0, c1, c2, c3, "GEM_WallCream")
    # Sloped overhanging dark-shingle shed roof cap (interior underside = crisp white drywall; exterior eaves = dark trim!)
    oh = 0.34
    a_rf = a_front + oh * ext_side
    a_rb = a_back
    if ext_side < 0:
        p0 = h_to_local(a_rf, b0 - oh, z_front_top - 0.04)
        p1 = h_to_local(a_rb, b0 - oh, z_back_top)
        p2 = h_to_local(a_rb, b1 + oh, z_back_top)
        p3 = h_to_local(a_rf, b1 + oh, z_front_top - 0.04)
        qi0 = h_to_local(a_front + 0.24, b0 + 0.08, z_front_top - 0.02)
        qi1 = h_to_local(a_rb + 0.10, b0 + 0.08, z_back_top - 0.02)
        qi2 = h_to_local(a_rb + 0.10, b1 - 0.08, z_back_top - 0.02)
        qi3 = h_to_local(a_front + 0.24, b1 - 0.08, z_front_top - 0.02)
    else:
        p0 = h_to_local(a_rb, b0 - oh, z_back_top)
        p1 = h_to_local(a_rf, b0 - oh, z_front_top - 0.04)
        p2 = h_to_local(a_rf, b1 + oh, z_front_top - 0.04)
        p3 = h_to_local(a_rb, b1 + oh, z_back_top)
        qi0 = h_to_local(a_rb - 0.10, b0 + 0.08, z_back_top - 0.02)
        qi1 = h_to_local(a_front - 0.24, b0 + 0.08, z_front_top - 0.02)
        qi2 = h_to_local(a_front - 0.24, b1 - 0.08, z_front_top - 0.02)
        qi3 = h_to_local(a_rb - 0.10, b1 - 0.08, z_back_top - 0.02)
    tr = Vector((0, 0, 0.14))
    g_ext.add_quad(p0 + tr, p1 + tr, p2 + tr, p3 + tr, "GEM_RoofShingle")
    g_ext.add_quad(qi0, qi3, qi2, qi1, "GEM_CeilingWhite")
    g_trim.add_quad(p0, p1, p1 + tr, p0 + tr, "GEM_DarkTrim")
    g_trim.add_quad(p2, p3, p3 + tr, p2 + tr, "GEM_DarkTrim")
    g_trim.add_quad(p3, p0, p0 + tr, p3 + tr, "GEM_DarkTrim")
    g_trim.add_quad(p1, p2, p2 + tr, p1 + tr, "GEM_DarkTrim")


def build_exterior_shell(g_ext: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup, g_site: MeshGroup):
    # ==========================================================================
    # A. SITE HARDSCAPE, FLUSH LAWN PAD, MONUMENT SIGN, LAWN SIGN & FLAGPOLE
    # ==========================================================================
    # Flush parcel lawn pad (z=-0.055..-0.024 strictly >= 10mm clear of site hardscape z0=-0.014 & walls z0=0.00 -> 0 SAT!)
    g_site.add_box_h(-15.20, 14.80, -21.80, 21.80, -0.055, -0.024, "GEM_Lawn")
    # West NW parking apron w/ crisp white stall stripes, wheel stops & concrete perimeter curb (matches esri_aerial_gemini_crop.jpg!)
    g_site.add_box_h(-14.60, -6.40,  1.80, 19.60, -0.014, 0.030, "GEM_Asphalt")
    # Raised concrete perimeter curbs along East & North edges of parking lot
    g_site.add_box_h(-6.38, -6.22,  1.80, 19.60, -0.014, 0.125, "GEM_Concrete")
    g_site.add_box_h(-14.60, -6.22, 19.62, 19.78, -0.014, 0.125, "GEM_Concrete")
    # Painted white parking stall stripes (6 perpendicular stalls along East side + concrete wheel stops, 10mm above asphalt -> 0 SAT!)
    for ks in range(7):
        bs = 2.60 + ks * 2.65
        g_site.add_box_h(-11.40, -6.55, bs - 0.055, bs + 0.055, 0.040, 0.048, "GEM_PaintWhite")
        if ks < 6:
            bc_w = bs + 1.325
            g_site.add_box_h(-7.15, -6.92, bc_w - 0.85, bc_w + 0.85, 0.040, 0.135, "GEM_Concrete")
    g_site.add_box_h(-14.60, -7.12, -7.20, -3.50, -0.014, 0.032, "GEM_Concrete")
    g_site.add_box_h(-11.20, -6.96, -16.20, -15.00, -0.014, 0.032, "GEM_Concrete")
    # Rear North egress concrete walk (strictly north of steps!)
    g_site.add_box_h(-2.40, 0.60, 20.80, 21.60, -0.014, 0.032, "GEM_Concrete")
    # SE Concrete Patio w/ True Hollow Stacked-Stone Firepit Ring, Annular Limestone Coping, Ash Pit & Charred Logs (ext_07, ext_08!)
    g_site.add_box_h(8.92, 12.60, -18.50, -15.70, -0.014, 0.040, "GEM_Concrete")
    fp_a, fp_b = 11.15, -17.10
    n_seg = 14
    r_in, r_out = 0.50, 0.76
    r_cin, r_cout = 0.48, 0.80
    for i in range(n_seg):
        th0 = 2.0 * math.pi * i / n_seg
        th1 = 2.0 * math.pi * (i + 1) / n_seg
        c0, s0 = math.cos(th0), math.sin(th0)
        c1, s1 = math.cos(th1), math.sin(th1)
        # Stacked stone firepit wall segment (hollow ring!)
        p_i0 = h_to_local(fp_a + r_in * c0, fp_b + r_in * s0, 0.050)
        p_i1 = h_to_local(fp_a + r_in * c1, fp_b + r_in * s1, 0.050)
        p_o0 = h_to_local(fp_a + r_out * c0, fp_b + r_out * s0, 0.050)
        p_o1 = h_to_local(fp_a + r_out * c1, fp_b + r_out * s1, 0.050)
        dz_w = Vector((0, 0, 0.39))
        g_site.add_quad(p_o0, p_o1, p_o1 + dz_w, p_o0 + dz_w, "GEM_StoneBlock")
        g_site.add_quad(p_i1, p_i0, p_i0 + dz_w, p_i1 + dz_w, "GEM_StoneBlock")
        # Annular limestone coping ring (strictly hollow center!)
        q_i0 = h_to_local(fp_a + r_cin * c0, fp_b + r_cin * s0, 0.448)
        q_i1 = h_to_local(fp_a + r_cin * c1, fp_b + r_cin * s1, 0.448)
        q_o0 = h_to_local(fp_a + r_cout * c0, fp_b + r_cout * s0, 0.448)
        q_o1 = h_to_local(fp_a + r_cout * c1, fp_b + r_cout * s1, 0.448)
        dz_c = Vector((0, 0, 0.062))
        g_site.add_quad(q_o0, q_o1, q_o1 + dz_c, q_o0 + dz_c, "GEM_Limestone")
        g_site.add_quad(q_i1, q_i0, q_i0 + dz_c, q_i1 + dz_c, "GEM_Limestone")
        g_site.add_quad(q_i0 + dz_c, q_o0 + dz_c, q_o1 + dz_c, q_i1 + dz_c, "GEM_Limestone")
        g_site.add_quad(q_o0, q_i0, q_i1, q_o1, "GEM_Limestone")
    # Recessed dark ash bed + warm embers + crossed charred walnut logs cleanly stacked inside the hollow stone ring!
    g_site.add_cyl_h(fp_a, fp_b, 0.050, 0.14, 0.48, "GEM_Charcoal", segs=14)
    g_site.add_cyl_h(fp_a, fp_b, 0.148, 0.190, 0.24, "GEM_FireGlow", segs=10)
    g_site.add_box_h(fp_a - 0.32, fp_a + 0.32, fp_b - 0.055, fp_b + 0.055, 0.200, 0.285, "GEM_Walnut")
    g_site.add_box_h(fp_a - 0.055, fp_a + 0.055, fp_b - 0.32, fp_b + 0.32, 0.295, 0.375, "GEM_Walnut")

    # ICONIC STACKED LIMESTONE-BLOCK MONUMENT WALL ("EST. GEMINI 1972 / 172 LITTLETON" per official_home_exterior.jpg!)
    g_site.add_box_h(-13.45, -11.55, -17.20, -12.10, -0.014, 0.048, "GEM_Mulch")
    # Stone edging blocks around mulch bed
    for k in range(11):
        bk = -17.05 + k * 0.48
        g_site.add_box_h(-13.62, -13.46, bk, bk + 0.40, 0.00, 0.14, "GEM_StoneBlock")
    # Two flanking stacked stone piers w/ projecting limestone caps (z0=0.058 > 0.048 mulch top -> 0 SAT!)
    for bp0, bp1 in [(-16.85, -16.10), (-13.20, -12.45)]:
        g_trim.add_box_h(-12.75, -11.95, bp0, bp1, 0.058, 1.48, "GEM_StoneBlock")
        g_trim.add_box_h(-12.84, -11.86, bp0 - 0.06, bp1 + 0.06, 1.488, 1.62, "GEM_Limestone")
    # Lower stacked stone wall between piers + engraved limestone centerpiece slab
    g_trim.add_box_h(-12.62, -12.08, -16.09, -13.21, 0.058, 0.64, "GEM_StoneBlock")
    g_trim.add_box_h(-12.56, -12.14, -16.09, -13.21, 0.648, 1.44, "GEM_Limestone")
    # Engraved monument sign face facing WNW (-a): UV (0,0) at b_max (LEFT/North), (1,0) at b_min (RIGHT/South)!
    g_trim.add_quad(
        h_to_local(-12.572, -13.25, 0.68), h_to_local(-12.572, -16.05, 0.68),
        h_to_local(-12.572, -16.05, 1.41), h_to_local(-12.572, -13.25, 1.41),
        "GEM_Monument_Sign", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Back face plaque
    g_trim.add_quad(
        h_to_local(-12.128, -16.05, 0.68), h_to_local(-12.128, -13.25, 0.68),
        h_to_local(-12.128, -13.25, 1.41), h_to_local(-12.128, -16.05, 1.41),
        "GEM_Monument_Sign", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Landscape uplight fixture in front of monument sign
    g_trim.add_cyl_h(-13.05, -14.65, 0.058, 0.20, 0.06, "GEM_Charcoal", segs=12)

    # Secondary Dark-Wood "GEMINI / 172 LITTLETON" Lawn Sign right in front of ADA ramp (official_home_exterior.jpg!)
    g_trim.add_box_h(-7.62, -7.46, -12.40, -12.28, 0.00, 1.16, "GEM_PorchWood")
    g_trim.add_box_h(-7.62, -7.46, -10.82, -10.70, 0.00, 1.16, "GEM_PorchWood")
    g_trim.add_box_h(-7.60, -7.48, -12.27, -10.83, 0.36, 1.10, "GEM_PorchWood")
    g_trim.add_quad(
        h_to_local(-7.612, -10.86, 0.39), h_to_local(-7.612, -12.24, 0.39),
        h_to_local(-7.612, -12.24, 1.07), h_to_local(-7.612, -10.86, 1.07),
        "GEM_Lawn_Sign", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )

    # Iconic White Flagpole & U.S. Flag immediately north of lawn sign (official_home_exterior.jpg!)
    g_trim.add_cyl_h(-7.52, -9.20, 0.00, 0.22, 0.14, "GEM_Concrete", segs=14)
    g_trim.add_cyl_h(-7.52, -9.20, 0.225, 7.65, 0.048, "GEM_Flagpole", segs=16)
    g_trim.add_cyl_h(-7.52, -9.20, 7.66, 7.82, 0.095, "GEM_Brass", segs=14)
    # Gently waving double-sided U.S. flag hanging south-west from top of pole
    p_f0 = h_to_local(-7.52, -9.26, 6.62); p_f1 = h_to_local(-7.68, -10.62, 6.56)
    p_f2 = h_to_local(-7.68, -10.62, 7.46); p_f3 = h_to_local(-7.52, -9.26, 7.52)
    off_f = h_to_local(0.012, 0.0, 0.0)
    g_trim.add_quad(p_f0, p_f1, p_f2, p_f3, "GEM_US_Flag", [(0, 0), (1, 0), (1, 1), (0, 1)])
    g_trim.add_quad(p_f1 + off_f, p_f0 + off_f, p_f3 + off_f, p_f2 + off_f, "GEM_US_Flag", [(1, 0), (0, 0), (0, 1), (1, 1)])

    # Dense Trimmed Dark-Green Boxwood Hedge left (north) of Front Porch + foundation shrubs (official_home_exterior.jpg!)
    g_site.add_box_h(-5.45, -3.45, -2.50, 1.05, -0.014, 0.055, "GEM_Mulch")
    g_site.add_trimmed_hedge_h(-5.30, -3.55, -2.35, 0.95, 0.065, 1.85, seed=7)
    # Natural mottled limestone boulder beside front porch steps + front ramp mulch beds & shrubs
    g_site.add_rounded_cushion_h(-6.80, -6.20, -7.20, -6.58, 0.00, 0.42, "GEM_StoneBlock", bevel=0.14)
    g_site.add_rounded_cushion_h(-6.68, -6.26, -7.08, -6.68, 0.30, 0.50, "GEM_StoneBlock", bevel=0.10)
    g_site.add_box_h(-7.80, -7.02, -14.80, -8.20, -0.014, 0.055, "GEM_Mulch")
    for idx, sb in enumerate((-14.0, -12.9, -9.8, -8.5)):
        g_site.add_organic_shrub_h(-7.40, sb, 0.065, radius=0.46, height=0.62, seed=20 + idx)
    # Mulch beds & shrubs along East rear lawn
    g_site.add_box_h(7.55, 9.00, -11.00, -8.40, -0.014, 0.055, "GEM_Mulch")
    for idx, sb in enumerate((-10.4, -9.1)):
        g_site.add_organic_shrub_h(8.25, sb, 0.065, radius=0.52, height=0.72, seed=40 + idx)

    # ==========================================================================
    # B. HISTORIC MAIN HOUSE WALLS (DARK BRICK 1F + WARM CREAM LAP SIDING 2F/3F)
    # ==========================================================================
    # 1. SOUTH 1-STORY ENCLOSED SUNROOM / PORCH (b=-18.60..-15.57, strictly clear of b=-15.55 main wing -> 0 SAT!)
    sun_w_ops = [(-18.15, -16.05, 1.38, 3.12)]
    add_wall_openings_h(g_ext, "A", -5.62, -5.34, -18.60, -15.57, 0.00, 3.58,
                        openings=sun_w_ops, mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=-1)
    add_craftsman_window_h(g_trim, g_glass, "A", -5.48, -18.15, -16.05, 1.38, 3.12, -1, n_panes=2)

    sun_s_ops = [(-4.85, -1.85, 1.38, 3.12), (-1.15, 1.85, 1.38, 3.12),
                 (2.55, 5.55, 1.38, 3.12), (6.35, 8.15, 0.70, 3.05)]  # last opening = glazed patio door to SE firepit!
    add_wall_openings_h(g_ext, "B", -18.60, -18.32, -5.32, 8.60, 0.00, 3.58,
                        openings=sun_s_ops, mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=-1)
    for sa0, sa1, sz0, sz1 in sun_s_ops[:3]:
        add_craftsman_window_h(g_trim, g_glass, "B", -18.46, sa0, sa1, sz0, sz1, -1, n_panes=3)
    add_craftsman_window_h(g_trim, g_glass, "B", -18.46, 6.35, 8.15, 0.70, 3.05, -1, n_panes=2, has_sill=False)

    sun_e_ops = [(-18.15, -16.05, 1.38, 3.12)]
    add_wall_openings_h(g_ext, "A", 8.62, 8.90, -18.60, -15.57, 0.00, 3.58,
                        openings=sun_e_ops, mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=+1)
    add_craftsman_window_h(g_trim, g_glass, "A", 8.76, -18.15, -16.05, 1.38, 3.12, +1, n_panes=2)

    # Low-pitched dark-shingle hipped-shed roof over South Sunroom (Z=3.55 -> 4.95 against main south wall)
    # Exterior eave overhangs only; interior ceiling uses crisp white Z_F1_CL slab (NO dark trim blocking sunroom ceiling!)
    tr_s = Vector((0, 0, 0.14))
    sp0 = h_to_local(-6.12, -19.10, 3.48); sp1 = h_to_local(9.40, -19.10, 3.48)
    sp2 = h_to_local(9.40, -15.55, 3.48);  sp3 = h_to_local(-6.12, -15.55, 3.48)
    sr0 = h_to_local(-4.60, -15.55, 4.92); sr1 = h_to_local(7.88, -15.55, 4.92)
    g_ext.add_quad(sp0 + tr_s, sp1 + tr_s, sr1 + tr_s, sr0 + tr_s, "GEM_RoofShingle")
    g_ext.add_tri(sp3 + tr_s, sp0 + tr_s, sr0 + tr_s, "GEM_RoofShingle")
    g_ext.add_tri(sp1 + tr_s, sp2 + tr_s, sr1 + tr_s, "GEM_RoofShingle")
    g_trim.add_quad(sp0, sp1, sp1 + tr_s, sp0 + tr_s, "GEM_DarkTrim")
    g_trim.add_quad(sp3, sp0, sp0 + tr_s, sp3 + tr_s, "GEM_DarkTrim")
    g_trim.add_quad(sp1, sp2, sp2 + tr_s, sp1 + tr_s, "GEM_DarkTrim")
    # Perimeter eave soffit strips strictly OUTSIDE sunroom walls (-5.62..+8.90, -18.60..-15.55)!
    g_trim.add_quad(sp1, sp0, h_to_local(-5.62, -18.60, 3.48), h_to_local(8.90, -18.60, 3.48), "GEM_DarkTrim")
    g_trim.add_quad(sp0, sp3, h_to_local(-5.62, -15.55, 3.48), h_to_local(-5.62, -18.60, 3.48), "GEM_DarkTrim")
    g_trim.add_quad(sp2, sp1, h_to_local(8.90, -18.60, 3.48), h_to_local(8.90, -15.55, 3.48), "GEM_DarkTrim")

    # 2. SOUTH CLIPPED-GABLE MAIN WING (b=-15.55..-11.20, a=-5.65..+8.90)
    # West Front Wall (a=-5.65..-5.37)
    add_wall_openings_h(g_ext, "A", -5.65, -5.37, -15.55, -11.20, 0.00, 3.58,
                        openings=[(-14.75, -12.05, 1.48, 3.02)],
                        mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=-1)
    add_craftsman_window_h(g_trim, g_glass, "A", -5.51, -14.75, -12.05, 1.48, 3.02, -1, n_panes=3)
    # Belt trim strictly exterior to walls (zero overlap w/ interior WallCream or adjacent trim!)
    g_trim.add_box_h(-5.71, -5.66, -15.54, -11.21, 3.588, 3.68, "GEM_CreamTrim")
    add_wall_openings_h(g_ext, "A", -5.65, -5.37, -15.55, -11.20, 3.69, 8.42,
                        openings=[(-14.35, -12.45, 4.58, 6.08)],
                        mat_ext="GEM_CreamSiding", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=-1)
    add_craftsman_window_h(g_trim, g_glass, "A", -5.51, -14.35, -12.45, 4.58, 6.08, -1, n_panes=2)

    # South Wall of Main Wing above Sunroom (b=-15.55..-15.27, a=-5.36..+8.61)
    # 1F has wide open archway (-4.2..+6.8) connecting Living Room seamlessly to Sunroom!
    add_wall_openings_h(g_ext, "B", -15.55, -15.27, -5.36, 8.61, 0.00, 3.58,
                        openings=[(-3.60, 0.60, 0.70, 3.12), (2.40, 6.60, 0.70, 3.12)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_CraftOak", ext_side=-1)
    add_wall_openings_h(g_ext, "B", -15.55, -15.27, -5.36, 8.61, 3.69, 8.42,
                        openings=[(-3.80, -2.00, 5.10, 6.28), (0.60, 2.40, 5.10, 6.28), (5.00, 6.80, 5.10, 6.28)],
                        mat_ext="GEM_CreamSiding", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=-1)
    for wa0, wa1 in [(-3.80, -2.00), (0.60, 2.40), (5.00, 6.80)]:
        add_craftsman_window_h(g_trim, g_glass, "B", -15.41, wa0, wa1, 5.10, 6.28, -1, n_panes=2)

    # East Wall of South Wing (a=8.62..8.90, b=-15.55..-11.20)
    add_wall_openings_h(g_ext, "A", 8.62, 8.90, -15.55, -11.20, 0.00, 3.58,
                        openings=[(-14.35, -12.45, 1.48, 3.02)],
                        mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=+1)
    add_craftsman_window_h(g_trim, g_glass, "A", 8.76, -14.35, -12.45, 1.48, 3.02, +1, n_panes=2)
    g_trim.add_box_h(8.91, 8.96, -15.54, -11.21, 3.588, 3.68, "GEM_CreamTrim")
    add_wall_openings_h(g_ext, "A", 8.62, 8.90, -15.55, -11.20, 3.69, 8.42,
                        openings=[(-14.35, -12.45, 4.58, 6.08)],
                        mat_ext="GEM_CreamSiding", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=+1)
    add_craftsman_window_h(g_trim, g_glass, "A", 8.76, -14.35, -12.45, 4.58, 6.08, +1, n_panes=2)

    # North Return Walls of South Wing (West: a=-5.36..-3.36, East: a=+7.46..+8.61, at b=-11.48..-11.20)
    g_ext.add_box_h(-5.36, -3.36, -11.48, -11.20, 0.00, 3.58, "GEM_DarkBrick",
                    face_mats={3: "GEM_DarkBrick", 2: "GEM_WallCream", 0: "GEM_DarkTrim", 1: "GEM_DarkTrim", 4: "GEM_DarkBrick", 5: "GEM_WallCream"})
    g_trim.add_box_h(-5.35, -3.37, -11.19, -11.14, 3.588, 3.68, "GEM_CreamTrim")
    g_ext.add_box_h(-5.36, -3.36, -11.48, -11.20, 3.69, 8.42, "GEM_CreamSiding",
                    face_mats={3: "GEM_CreamSiding", 2: "GEM_WallCream", 0: "GEM_DarkTrim", 1: "GEM_DarkTrim", 4: "GEM_CreamSiding", 5: "GEM_WallCream"})
    g_ext.add_box_h(7.46, 8.61, -11.48, -11.20, 0.00, 3.58, "GEM_DarkBrick",
                    face_mats={3: "GEM_DarkBrick", 2: "GEM_WallCream", 0: "GEM_DarkTrim", 1: "GEM_DarkTrim", 4: "GEM_WallCream", 5: "GEM_DarkBrick"})
    g_trim.add_box_h(7.47, 8.60, -11.19, -11.14, 3.588, 3.68, "GEM_CreamTrim")
    g_ext.add_box_h(7.46, 8.61, -11.48, -11.20, 3.69, 8.42, "GEM_CreamSiding",
                    face_mats={3: "GEM_CreamSiding", 2: "GEM_WallCream", 0: "GEM_DarkTrim", 1: "GEM_DarkTrim", 4: "GEM_WallCream", 5: "GEM_CreamSiding"})

    # 3. CENTER RECESSED MAIN BLOCK (b=-11.20..+1.15, a=-3.35..+7.45)
    # West Front Wall (a=-3.35..-3.07) — Front Craftsman Double Door + flanking windows + 2F Cream Siding!
    c_w1_ops = [(-9.95, -8.35, 1.48, 3.02), (-6.55, -4.15, 0.70, 2.94), (-1.75, -0.15, 1.48, 3.02)]
    add_wall_openings_h(g_ext, "A", -3.35, -3.07, -11.19, 1.14, 0.00, 3.58,
                        openings=c_w1_ops, mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=-1)
    add_craftsman_window_h(g_trim, g_glass, "A", -3.21, -9.95, -8.35, 1.48, 3.02, -1, n_panes=2)
    add_craftsman_window_h(g_trim, g_glass, "A", -3.21, -1.75, -0.15, 1.48, 3.02, -1, n_panes=2)
    # Craftsman Front Double Entry Door w/ Sidelights, Brass Pulls & Transom (strictly >= 10mm SAT-clear!)
    g_trim.add_box_h(-3.31, -3.11, -6.54, -4.16, 2.86, 2.93, "GEM_CraftOak")
    g_trim.add_box_h(-3.31, -3.11, -6.54, -6.46, 0.71, 2.85, "GEM_CraftOak")
    g_trim.add_box_h(-3.31, -3.11, -4.24, -4.16, 0.71, 2.85, "GEM_CraftOak")
    g_trim.add_box_h(-3.29, -3.13, -5.98, -5.90, 0.71, 2.85, "GEM_CraftOak")
    g_trim.add_box_h(-3.29, -3.13, -4.80, -4.72, 0.71, 2.85, "GEM_CraftOak")
    g_trim.add_box_h(-3.27, -3.15, -5.89, -4.81, 0.71, 1.56, "GEM_CraftOak")
    g_trim.add_box_h(-3.27, -3.15, -5.38, -5.32, 1.57, 2.85, "GEM_CraftOak")
    g_trim.add_box_h(-3.36, -3.30, -5.50, -5.45, 1.42, 1.72, "GEM_Brass")
    g_trim.add_box_h(-3.36, -3.30, -5.25, -5.20, 1.42, 1.72, "GEM_Brass")
    for ba, bb, za, zb in [(-6.45, -5.99, 0.74, 2.84), (-4.71, -4.25, 0.74, 2.84),
                           (-5.88, -5.39, 1.58, 2.84), (-5.31, -4.82, 1.58, 2.84)]:
        g_glass.add_quad(h_to_local(-3.21, bb, za), h_to_local(-3.21, ba, za),
                         h_to_local(-3.21, ba, zb), h_to_local(-3.21, bb, zb), "GEM_Glass_Ext")
    g_trim.add_box_h(-3.41, -3.36, -11.13, -8.56, 3.588, 3.68, "GEM_CreamTrim")
    g_trim.add_box_h(-3.41, -3.36, -2.24,  1.10, 3.588, 3.68, "GEM_CreamTrim")
    c_w2_ops = [(-10.10, -8.30, 4.58, 6.08), (-6.75, -3.95, 4.58, 6.08), (-1.95, -0.15, 4.58, 6.08)]
    add_wall_openings_h(g_ext, "A", -3.35, -3.07, -11.19, 1.14, 3.69, 6.80,
                        openings=c_w2_ops, mat_ext="GEM_CreamSiding", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=-1)
    add_craftsman_window_h(g_trim, g_glass, "A", -3.21, -10.10, -8.30, 4.58, 6.08, -1, n_panes=2)
    add_craftsman_window_h(g_trim, g_glass, "A", -3.21, -6.75, -3.95, 4.58, 6.08, -1, n_panes=3)
    add_craftsman_window_h(g_trim, g_glass, "A", -3.21, -1.95, -0.15, 4.58, 6.08, -1, n_panes=2)

    # East Rear Wall of Center Block (a=+7.17..+7.45, b=-11.19..+1.14)
    c_e1_ops = [(-9.95, -8.15, 1.48, 3.02), (-6.10, -4.50, 0.70, 2.90), (-2.25, -0.45, 1.48, 3.02)]
    add_wall_openings_h(g_ext, "A", 7.17, 7.45, -11.19, 1.14, 0.00, 3.58,
                        openings=c_e1_ops, mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=+1)
    add_craftsman_window_h(g_trim, g_glass, "A", 7.31, -9.95, -8.15, 1.48, 3.02, +1, n_panes=2)
    add_craftsman_window_h(g_trim, g_glass, "A", 7.31, -2.25, -0.45, 1.48, 3.02, +1, n_panes=2)
    # Framed rear glazed door opening onto East rear deck
    add_craftsman_window_h(g_trim, g_glass, "A", 7.31, -6.10, -4.50, 0.70, 2.90, +1, n_panes=2, has_sill=False)
    g_trim.add_box_h(7.46, 7.51, -11.13, 1.10, 3.588, 3.68, "GEM_CreamTrim")
    c_e2_ops = [(-9.95, -8.15, 4.58, 6.08), (-6.15, -4.35, 4.58, 6.08), (-2.25, -0.45, 4.58, 6.08)]
    add_wall_openings_h(g_ext, "A", 7.17, 7.45, -11.19, 1.14, 3.69, 6.80,
                        openings=c_e2_ops, mat_ext="GEM_CreamSiding", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=+1)
    for wb0, wb1 in [(-9.95, -8.15), (-6.15, -4.35), (-2.25, -0.45)]:
        m_glz = "GEM_Glass_Frosted" if (wb0 == -6.15) else "GEM_Glass_Ext"
        add_craftsman_window_h(g_trim, g_glass, "A", 7.31, wb0, wb1, 4.58, 6.08, +1, n_panes=2, mat_glass=m_glz)

    # 4. NORTH CLIPPED-GABLE MAIN WING (b=+1.15..+6.35, a=-5.65..+10.45)
    # West Front Wall (a=-5.65..-5.37) — Twin Clipped Gable #1 (official_home_exterior.jpg center-left!)
    add_wall_openings_h(g_ext, "A", -5.65, -5.37, 1.15, 6.35, 0.00, 3.58,
                        openings=[(2.75, 4.65, 1.48, 3.02)],
                        mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=-1)
    add_craftsman_window_h(g_trim, g_glass, "A", -5.51, 2.75, 4.65, 1.48, 3.02, -1, n_panes=2)
    g_trim.add_box_h(-5.71, -5.66, 1.16, 6.34, 3.588, 3.68, "GEM_CreamTrim")
    add_wall_openings_h(g_ext, "A", -5.65, -5.37, 1.15, 6.35, 3.69, 8.42,
                        openings=[(2.75, 4.65, 4.58, 6.08)],
                        mat_ext="GEM_CreamSiding", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=-1)
    add_craftsman_window_h(g_trim, g_glass, "A", -5.51, 2.75, 4.65, 4.58, 6.08, -1, n_panes=2)

    # South Return Walls of North Wing (West: a=-5.36..-3.36, East: a=+7.46..+10.16, at b=+1.15..+1.43)
    g_ext.add_box_h(-5.36, -3.36, 1.15, 1.43, 0.00, 3.58, "GEM_DarkBrick",
                    face_mats={2: "GEM_DarkBrick", 3: "GEM_WallCream", 0: "GEM_DarkTrim", 1: "GEM_DarkTrim", 4: "GEM_DarkBrick", 5: "GEM_WallCream"})
    g_trim.add_box_h(-5.35, -3.37, 1.09, 1.14, 3.588, 3.68, "GEM_CreamTrim")
    g_ext.add_box_h(-5.36, -3.36, 1.15, 1.43, 3.69, 8.42, "GEM_CreamSiding",
                    face_mats={2: "GEM_CreamSiding", 3: "GEM_WallCream", 0: "GEM_DarkTrim", 1: "GEM_DarkTrim", 4: "GEM_CreamSiding", 5: "GEM_WallCream"})
    g_ext.add_box_h(7.46, 10.16, 1.15, 1.43, 0.00, 3.58, "GEM_DarkBrick",
                    face_mats={2: "GEM_DarkBrick", 3: "GEM_WallCream", 0: "GEM_DarkTrim", 1: "GEM_DarkTrim", 4: "GEM_WallCream", 5: "GEM_DarkBrick"})
    g_trim.add_box_h(7.47, 10.15, 1.09, 1.14, 3.588, 3.68, "GEM_CreamTrim")
    g_ext.add_box_h(7.46, 10.16, 1.15, 1.43, 3.69, 8.42, "GEM_CreamSiding",
                    face_mats={2: "GEM_CreamSiding", 3: "GEM_WallCream", 0: "GEM_DarkTrim", 1: "GEM_DarkTrim", 4: "GEM_WallCream", 5: "GEM_CreamSiding"})

    # East Projecting Dining Bay Wall (a=+10.17..+10.45, b=+1.15..+6.35)
    add_wall_openings_h(g_ext, "A", 10.17, 10.45, 1.15, 6.35, 0.00, 3.58,
                        openings=[(2.20, 5.30, 1.42, 3.05)],
                        mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=+1)
    add_craftsman_window_h(g_trim, g_glass, "A", 10.31, 2.20, 5.30, 1.42, 3.05, +1, n_panes=3)
    g_trim.add_box_h(10.46, 10.51, 1.16, 6.34, 3.588, 3.68, "GEM_CreamTrim")
    add_wall_openings_h(g_ext, "A", 10.17, 10.45, 1.15, 6.35, 3.69, 8.42,
                        openings=[(2.70, 4.80, 4.58, 6.08)],
                        mat_ext="GEM_CreamSiding", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=+1)
    add_craftsman_window_h(g_trim, g_glass, "A", 10.31, 2.70, 4.80, 4.58, 6.08, +1, n_panes=2)

    # North Return Walls of North Wing (West step to North Brick Wing: a=-5.36..-4.91; East: a=+3.06..+10.16 at b=+6.07..+6.35)
    g_ext.add_box_h(-5.36, -4.91, 6.07, 6.35, 0.00, 3.58, "GEM_DarkBrick",
                    face_mats={3: "GEM_DarkBrick", 2: "GEM_WallCream", 0: "GEM_DarkTrim", 1: "GEM_DarkTrim", 4: "GEM_DarkBrick", 5: "GEM_WallCream"})
    g_ext.add_box_h(-5.36, -4.91, 6.07, 6.35, 3.69, 8.42, "GEM_CreamSiding",
                    face_mats={3: "GEM_CreamSiding", 2: "GEM_WallCream", 0: "GEM_DarkTrim", 1: "GEM_DarkTrim", 4: "GEM_CreamSiding", 5: "GEM_WallCream"})
    add_wall_openings_h(g_ext, "B", 6.07, 6.35, 3.06, 10.16, 0.00, 3.58,
                        openings=[(5.20, 8.20, 1.48, 3.02)],
                        mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=+1)
    add_craftsman_window_h(g_trim, g_glass, "B", 6.21, 5.20, 8.20, 1.48, 3.02, +1, n_panes=3)
    g_trim.add_box_h(3.07, 10.15, 6.36, 6.41, 3.588, 3.68, "GEM_CreamTrim")
    add_wall_openings_h(g_ext, "B", 6.07, 6.35, 3.06, 10.16, 3.69, 8.42,
                        openings=[(5.60, 7.60, 4.58, 6.08)],
                        mat_ext="GEM_CreamSiding", mat_int="GEM_WallCream", mat_jamb="GEM_DarkTrim", ext_side=+1)
    add_craftsman_window_h(g_trim, g_glass, "B", 6.21, 5.60, 7.60, 4.58, 6.08, +1, n_panes=2)

    # ==========================================================================
    # C. NORTH 3-STORY DARK-BRICK ADDITION (b=+6.35..+18.45, a=-4.90..+3.05)
    # ==========================================================================
    # Full 3-story dark chocolate-brown brick w/ 3F continuous clerestory ribbon band split cleanly around interior walls!
    nw_ops = [
        (10.60, 12.20, 1.48, 3.02), (13.95, 14.95, 1.48, 3.02),
        ( 7.90,  9.70, 4.58, 6.08), (12.20, 14.00, 4.58, 6.08),
        ( 7.20, 11.15, 7.35, 8.22), (11.80, 17.60, 7.35, 8.22),
    ]
    add_wall_openings_h(g_ext, "A", -4.90, -4.62, 6.35, 18.45, 0.00, 8.55,
                        openings=nw_ops, mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=-1)
    for wb0, wb1, wz0, wz1 in nw_ops[:4]:
        add_craftsman_window_h(g_trim, g_glass, "A", -4.76, wb0, wb1, wz0, wz1, -1, n_panes=2)
    add_craftsman_window_h(g_trim, g_glass, "A", -4.76,  7.20, 11.15, 7.35, 8.22, -1, n_panes=3, has_sill=False)
    add_craftsman_window_h(g_trim, g_glass, "A", -4.76, 11.80, 17.60, 7.35, 8.22, -1, n_panes=4, has_sill=False)

    ne_ops = [
        ( 6.80,  8.30, 1.48, 3.02), (11.60, 13.20, 1.48, 3.02), (15.40, 17.00, 1.48, 3.02),
        ( 7.90,  9.70, 4.58, 6.08), (12.00, 13.80, 4.58, 6.08), (15.60, 17.20, 4.58, 6.08),
        ( 7.20, 11.15, 7.35, 8.22), (11.80, 17.60, 7.35, 8.22),
    ]
    add_wall_openings_h(g_ext, "A", 2.77, 3.05, 6.35, 18.45, 0.00, 8.55,
                        openings=ne_ops, mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=+1)
    for wb0, wb1, wz0, wz1 in ne_ops[:6]:
        add_craftsman_window_h(g_trim, g_glass, "A", 2.91, wb0, wb1, wz0, wz1, +1, n_panes=2)
    add_craftsman_window_h(g_trim, g_glass, "A", 2.91,  7.20, 11.15, 7.35, 8.22, +1, n_panes=3, has_sill=False)
    add_craftsman_window_h(g_trim, g_glass, "A", 2.91, 11.80, 17.60, 7.35, 8.22, +1, n_panes=4, has_sill=False)

    nn_ops = [
        (-1.45, -0.15, 0.70, 2.88), (0.60, 2.10, 1.48, 3.02),
        ( 0.60,  2.10, 4.58, 6.08),
        (-2.10,  2.10, 7.35, 8.22),
    ]
    add_wall_openings_h(g_ext, "B", 18.17, 18.45, -4.61, 2.76, 0.00, 8.55,
                        openings=nn_ops, mat_ext="GEM_DarkBrick", mat_int="GEM_WallCream",
                        mat_jamb="GEM_DarkTrim", ext_side=+1)
    for wa0, wa1, wz0, wz1 in [nn_ops[1], nn_ops[2]]:
        add_craftsman_window_h(g_trim, g_glass, "B", 18.31, wa0, wa1, wz0, wz1, +1, n_panes=2)
    add_craftsman_window_h(g_trim, g_glass, "B", 18.31, -1.45, -0.15, 0.70, 2.88, +1, n_panes=2, has_sill=False)
    add_craftsman_window_h(g_trim, g_glass, "B", 18.31, -2.10,  2.10, 7.35, 8.22, +1, n_panes=3, has_sill=False)
    # North egress concrete landing, 4 steps, dark tubular steel handrails & Craftsman bronze wall sconce (ext_04, ext_05!)
    g_site.add_box_h(-1.75, 0.15, 18.47, 19.65, 0.00, 0.66, "GEM_Concrete")
    for st in range(4):
        g_site.add_box_h(-1.60, 0.00, 19.66 + st * 0.28, 19.93 + st * 0.28, 0.00, 0.52 - st * 0.13, "GEM_Concrete")
    # Dark-bronze tubular steel handrails & vertical stanchion posts on both sides of North landing & steps
    for ha in (-1.54, -0.06):
        g_trim.add_cyl_h(ha, 18.60, 0.668, 1.58, 0.022, "GEM_Charcoal", 10)
        g_trim.add_cyl_h(ha, 19.56, 0.668, 1.58, 0.022, "GEM_Charcoal", 10)
        g_trim.add_cyl_h(ha, 20.66, 0.138, 1.02, 0.022, "GEM_Charcoal", 10)
        # Level landing top/mid rails
        g_trim.add_box_h(ha - 0.022, ha + 0.022, 18.58, 19.58, 1.54, 1.59, "GEM_Charcoal")
        g_trim.add_box_h(ha - 0.018, ha + 0.018, 18.58, 19.58, 1.12, 1.16, "GEM_Charcoal")
        # Sloped stair handrail from landing (19.56, z=1.56) down to bottom post (20.66, z=1.00)
        r0 = h_to_local(ha - 0.022, 19.56, 1.54); r1 = h_to_local(ha + 0.022, 19.56, 1.54)
        r2 = h_to_local(ha + 0.022, 20.68, 0.99); r3 = h_to_local(ha - 0.022, 20.68, 0.99)
        dz_r = Vector((0, 0, 0.048))
        g_trim.add_quad(r0 + dz_r, r1 + dz_r, r2 + dz_r, r3 + dz_r, "GEM_Charcoal")
        g_trim.add_quad(r3, r2, r1, r0, "GEM_Charcoal")
        g_trim.add_quad(r3, r0, r0 + dz_r, r3 + dz_r, "GEM_Charcoal")
        g_trim.add_quad(r1, r2, r2 + dz_r, r1 + dz_r, "GEM_Charcoal")
    # Exterior Craftsman bronze wall sconce beside North exit door (a=-1.68, b=18.46..18.62, z=2.30..2.66)
    g_trim.add_box_h(-1.76, -1.60, 18.46, 18.50, 2.34, 2.62, "GEM_Charcoal")
    g_trim.add_box_h(-1.75, -1.61, 18.51, 18.64, 2.58, 2.64, "GEM_Charcoal")
    g_trim.add_box_h(-1.73, -1.63, 18.52, 18.62, 2.36, 2.57, "GEM_LEDWarm")

    # ==========================================================================
    # D. COMPOUND CRAFTSMAN ROOFS, 3 FRONT DORMERS, 2 REAR DORMERS & 2 CHIMNEYS
    # ==========================================================================
    # 1. Main Center Steep Gable Roof strictly between b=-11.20..+1.15 (0 protrusion into 2F/3F cross-wings!)
    #    plus clean triangular valley gables strictly above z=8.42 meeting the South & North clipped-gable ridges!
    a_r_c = 2.05
    b_c0, b_c1 = -11.20, 1.15
    z_ce, z_cr = 6.72, 11.42
    oh_c = 0.65
    sl_c = (z_cr - z_ce) / (7.45 - a_r_c)
    tc = Vector((0, 0, 0.16))

    def _add_roof_strip(a_lo, a_hi, b_lo, b_hi, side_e: int, is_eave_only: bool = False):
        # Splits underside cleanly: exterior eaves (< -3.35 or > 7.45) get DarkTrim; interior sloped attic gets crisp CeilingWhite!
        z_a0 = z_cr - abs(a_r_c - a_lo) * sl_c
        z_a1 = z_cr - abs(a_r_c - a_hi) * sl_c
        p0 = h_to_local(a_lo, b_lo, z_a0); p1 = h_to_local(a_hi, b_lo, z_a1)
        p2 = h_to_local(a_hi, b_hi, z_a1); p3 = h_to_local(a_lo, b_hi, z_a0)
        if side_e < 0:
            g_ext.add_quad(p3 + tc, p0 + tc, p1 + tc, p2 + tc, "GEM_RoofShingle")
            if is_eave_only:
                g_trim.add_quad(p0, p3, p2, p1, "GEM_DarkTrim")
            else:
                g_ext.add_quad(p0, p3, p2, p1, "GEM_CeilingWhite")
        else:
            g_ext.add_quad(p0 + tc, p1 + tc, p2 + tc, p3 + tc, "GEM_RoofShingle")
            if is_eave_only:
                g_trim.add_quad(p1, p0, p3, p2, "GEM_DarkTrim")
            else:
                g_ext.add_quad(p1, p0, p3, p2, "GEM_CeilingWhite")

    # West Roof Slope (a = -4.00 .. +2.05) cleanly cut around 3 Front Dormers & split at wall a=-3.35 for white interior soffit!
    w_dorms = [(-10.35, -8.35), (-7.10, -2.45), (-1.55, 0.45)]
    w_bs = [b_c0] + [v for pair in w_dorms for v in pair] + [b_c1]
    for i in range(len(w_bs) - 1):
        ba, bb = w_bs[i], w_bs[i + 1]
        is_d = any(d0 - 0.01 <= 0.5 * (ba + bb) <= d1 + 0.01 for d0, d1 in w_dorms)
        _add_roof_strip(-3.35 - oh_c, -3.35, ba, bb, -1, is_eave_only=True)  # exterior overhang eave
        if is_d:
            _add_roof_strip(-3.35, -2.84, ba, bb, -1, is_eave_only=False)    # strip below dormer
            _add_roof_strip( 0.25, a_r_c, ba, bb, -1, is_eave_only=False)    # upper ridge strip above dormer
        else:
            _add_roof_strip(-3.35, a_r_c, ba, bb, -1, is_eave_only=False)
    # East Roof Slope (a = +2.05 .. +8.10) cleanly cut around 2 Rear Dormers & split at wall a=+7.45!
    e_dorms = [(-9.60, -6.20), (-3.60, -0.20)]
    e_bs = [b_c0] + [v for pair in e_dorms for v in pair] + [b_c1]
    for i in range(len(e_bs) - 1):
        ba, bb = e_bs[i], e_bs[i + 1]
        is_d = any(d0 - 0.01 <= 0.5 * (ba + bb) <= d1 + 0.01 for d0, d1 in e_dorms)
        _add_roof_strip(7.45, 7.45 + oh_c, ba, bb, +1, is_eave_only=True)
        if is_d:
            _add_roof_strip(a_r_c, 3.85, ba, bb, +1, is_eave_only=False)
            _add_roof_strip(6.84,  7.45, ba, bb, +1, is_eave_only=False)
        else:
            _add_roof_strip(a_r_c, 7.45, ba, bb, +1, is_eave_only=False)
    # Clean triangular cross-gable valley transitions ABOVE z=8.42 into South (-13.38) and North (+3.75) clipped-gable ridges!
    # Includes white interior attic underside triangles (so ZERO pitch-black attic void appears through 3F North doorway in int_10!)
    a_v_w = a_r_c - (z_cr - 8.42) / sl_c   # -1.40 m (exact height z=8.42!)
    a_v_e = a_r_c + (z_cr - 8.42) / sl_c   # +5.50 m (exact height z=8.42!)
    for b_wall, b_tip, is_south in [(-11.20, -13.375, True), (1.15, 3.75, False)]:
        vw = h_to_local(a_v_w, b_wall, 8.42)
        ve = h_to_local(a_v_e, b_wall, 8.42)
        vr_w = h_to_local(a_r_c, b_wall, z_cr)
        vr_t = h_to_local(a_r_c, b_tip, z_cr)
        if is_south:
            g_ext.add_tri(vw + tc, vr_t + tc, vr_w + tc, "GEM_RoofShingle")
            g_ext.add_tri(ve + tc, vr_w + tc, vr_t + tc, "GEM_RoofShingle")
            g_ext.add_tri(vw, vr_w, vr_t, "GEM_CeilingWhite")
            g_ext.add_tri(ve, vr_t, vr_w, "GEM_CeilingWhite")
        else:
            g_ext.add_tri(vw + tc, vr_w + tc, vr_t + tc, "GEM_RoofShingle")
            g_ext.add_tri(ve + tc, vr_t + tc, vr_w + tc, "GEM_RoofShingle")
            g_ext.add_tri(vw, vr_t, vr_w, "GEM_CeilingWhite")
            g_ext.add_tri(ve, vr_w, vr_t, "GEM_CeilingWhite")
    # Seal all 4 triangular exterior siding spandrels where the lower Center Roof meets the z=8.42 South & North cross-wings (EXT-R1-2!)
    for (b_ext, b_int, face_s) in [(-11.20, -11.46, +1), (1.15, 1.41, -1)]:
        for (a_out, a_in, is_west) in [(-3.35, a_v_w, True), (7.45, a_v_e, False)]:
            z_out = z_ce
            for bf, mat_f, rev in [(b_ext, "GEM_CreamSiding", face_s < 0), (b_int, "GEM_WallCream", face_s > 0)]:
                q0 = h_to_local(a_out, bf, z_out)
                q1 = h_to_local(a_out, bf, 8.42)
                q2 = h_to_local(a_in,  bf, 8.42)
                if is_west ^ rev:
                    g_ext.add_tri(q0, q2, q1, mat_f)
                else:
                    g_ext.add_tri(q0, q1, q2, mat_f)
    # Eave fascia boards (strictly between b=-11.20..+1.15!) & continuous main ridge cap
    z_coh = z_cr - abs(a_r_c - (-3.35 - oh_c)) * sl_c
    cw0 = h_to_local(-3.35 - oh_c, b_c0, z_coh); cw1 = h_to_local(-3.35 - oh_c, b_c1, z_coh)
    ce0 = h_to_local( 7.45 + oh_c, b_c0, z_coh); ce1 = h_to_local( 7.45 + oh_c, b_c1, z_coh)
    g_trim.add_quad(cw1, cw0, cw0 + tc, cw1 + tc, "GEM_DarkTrim")
    g_trim.add_quad(ce0, ce1, ce1 + tc, ce0 + tc, "GEM_DarkTrim")
    g_trim.add_box_h(a_r_c - 0.11, a_r_c + 0.11, -13.40, 3.78, z_cr + 0.12, z_cr + 0.24, "GEM_DarkTrim")

    # 2. Twin Clipped-Gable (Jerkinhead) Cross-Wing Roofs w/ true architectural valley cutouts (0 roof across 3F doorways!)
    add_clipped_gable_roof_h(g_ext, g_trim, g_glass, -5.65, 8.90, -15.55, -11.20,
                             z_eave=8.42, z_ridge=11.28, clip_len=1.35, window_w=1.70,
                             stops={+1: (-3.35, 7.45, a_v_w, a_v_e, a_r_c)})
    add_clipped_gable_roof_h(g_ext, g_trim, g_glass, -5.65, 10.45, 1.15, 6.35,
                             z_eave=8.42, z_ridge=11.28, clip_len=1.35, window_w=1.80,
                             stops={-1: (-3.35, 7.45, a_v_w, a_v_e, a_r_c),
                                    +1: (-4.90, 3.05, -4.90, 3.05, -0.925)})

    # 3. North 3-Story Brick Addition T-Junction Hipped Roof (hip on North, clean valley T-junction into North Clipped-Gable on South!)
    a_rn = -0.925
    oh_n = 0.62
    z_ne, z_nr = 8.48, 11.28
    sl_n = (z_nr - z_ne) / (3.05 - a_rn)
    z_noh = z_ne - sl_n * oh_n
    b_ns, b_nn = 6.35, 18.45 + oh_n
    b_rs, b_rn = 3.75, 16.45
    tn = Vector((0, 0, 0.16))
    nw_s = h_to_local(-4.90 - oh_n, b_ns, z_noh); nw_n = h_to_local(-4.90 - oh_n, b_nn, z_noh)
    ne_s = h_to_local( 3.05 + oh_n, b_ns, z_noh); ne_n = h_to_local( 3.05 + oh_n, b_nn, z_noh)
    nw_w = h_to_local(-4.90, b_ns, z_ne);         ne_w = h_to_local( 3.05, b_ns, z_ne)
    nr_s = h_to_local(a_rn, b_rs, z_nr);          nr_n = h_to_local(a_rn, b_rn, z_nr)
    # West & East slopes run continuously from North hip to South T-junction valley into North Clipped-Gable ridge!
    g_ext.add_quad(nw_n + tn, nw_s + tn, nr_s + tn, nr_n + tn, "GEM_RoofShingle")
    g_ext.add_quad(ne_s + tn, ne_n + tn, nr_n + tn, nr_s + tn, "GEM_RoofShingle")
    # North hip end only (NO backward South hip hanging into 3F room!)
    g_ext.add_tri(ne_n + tn, nw_n + tn, nr_n + tn, "GEM_RoofShingle")
    # Crisp white interior attic underside & dark exterior eaves/fascia
    g_ext.add_quad(nw_w, h_to_local(-4.90, 18.45, z_ne), nr_n, nr_s, "GEM_CeilingWhite")
    g_ext.add_quad(h_to_local(3.05, 18.45, z_ne), ne_w, nr_s, nr_n, "GEM_CeilingWhite")
    g_trim.add_quad(nw_s, nw_n, nw_n + tn, nw_s + tn, "GEM_DarkTrim")
    g_trim.add_quad(ne_n, ne_s, ne_s + tn, ne_n + tn, "GEM_DarkTrim")
    g_trim.add_quad(ne_n, nw_n, nw_n + tn, ne_n + tn, "GEM_DarkTrim")
    g_trim.add_quad(nw_s, nw_n, h_to_local(-4.90, 18.45, z_ne), nw_w, "GEM_DarkTrim")
    g_trim.add_quad(h_to_local(3.05, 18.45, z_ne), ne_n, ne_s, ne_w, "GEM_DarkTrim")
    g_trim.add_box_h(a_rn - 0.11, a_rn + 0.11, b_rs + 0.13, b_rn + 0.04, z_nr + 0.12, z_nr + 0.24, "GEM_DarkTrim")

    # 4. THREE Iconic WNW Front Shed Dormers + TWO East Rear Shed Dormers (strictly clear of 3F knee wall -> 0 SAT & 0 blocked glazing!)
    add_shed_dormer_h(g_ext, g_trim, g_glass, -2.84, 0.25, -10.35, -8.35, 7.28, 9.02, 9.85, ext_side=-1, n_panes=2)
    add_shed_dormer_h(g_ext, g_trim, g_glass, -2.84, 0.25,  -7.10, -2.45, 7.28, 9.10, 9.85, ext_side=-1, n_panes=3)
    add_shed_dormer_h(g_ext, g_trim, g_glass, -2.84, 0.25,  -1.55,  0.45, 7.28, 9.02, 9.85, ext_side=-1, n_panes=2)
    add_shed_dormer_h(g_ext, g_trim, g_glass,  6.84, 3.85,  -9.60, -6.20, 7.28, 9.02, 9.85, ext_side=+1, n_panes=3)
    add_shed_dormer_h(g_ext, g_trim, g_glass,  6.84, 3.85,  -3.60, -0.20, 7.28, 9.02, 9.85, ext_side=+1, n_panes=3)

    # 5. TWO Tall Dark-Brick Chimneys w/ Corbeled Brick Caps & Terracotta Flues (seated cleanly above 3F attic ceilings -> 0 floating stub!)
    for (ca0, ca1, cb0, cb1, cz0, cz1) in [
        ( 0.35,  1.35,  -2.25,  -1.25,  9.72, 12.95),
        (-2.25, -1.25, -13.85, -12.85, 10.26, 13.05),
    ]:
        g_ext.add_box_h(ca0, ca1, cb0, cb1, cz0, cz1, "GEM_DarkBrick")
        g_ext.add_box_h(ca0 - 0.08, ca1 + 0.08, cb0 - 0.08, cb1 + 0.08, cz1 + 0.010, cz1 + 0.22, "GEM_DarkBrick")
        g_trim.add_box_h(ca0 - 0.11, ca1 + 0.11, cb0 - 0.11, cb1 + 0.11, cz1 + 0.230, cz1 + 0.32, "GEM_Limestone")
        g_trim.add_cyl_h(0.5 * (ca0 + ca1), 0.5 * (cb0 + cb1), cz1 + 0.330, cz1 + 0.56, 0.18, "GEM_Terracotta", segs=14)

    # ==========================================================================
    # E. COVERED DARK-BRICK FRONT PORCH, ENTRY STEPS, ADA RAMP & REAR DECK
    # ==========================================================================
    # Raised Dark-Brick Front Porch Deck (a=-5.90..-3.36, b=-8.15..-2.65, Z=0.00..0.68)
    g_ext.add_box_h(-5.90, -3.36, -8.15, -2.65, 0.00, 0.60, "GEM_DarkBrick")
    g_trim.add_box_h(-5.96, -3.36, -8.20, -2.60, 0.608, 0.68, "GEM_Concrete")
    # 4 Stout Square Dark-Brick Porch Piers w/ Limestone Caps & Heavy Dark Wood Beam Roof
    for (pa0, pa1, pb0, pb1) in [
        (-5.88, -5.26, -8.12, -7.50),
        (-5.88, -5.26, -6.58, -6.02),
        (-5.88, -5.26, -4.68, -4.12),
        (-5.88, -5.26, -3.28, -2.66),
    ]:
        g_ext.add_box_h(pa0, pa1, pb0, pb1, 0.688, 3.22, "GEM_DarkBrick")
        g_trim.add_box_h(pa0 - 0.05, pa1 + 0.05, pb0 - 0.05, pb1 + 0.05, 3.228, 3.33, "GEM_Limestone")
    # Heavy Craftsman dark-brown overhanging porch roof beam & flat metal/shingle deck
    g_trim.add_box_h(-6.22, -3.36, -8.45, -2.35, 3.338, 3.68, "GEM_DarkTrim")
    g_ext.add_box_h(-6.32, -3.36, -8.55, -2.25, 3.688, 3.84, "GEM_RoofShingle")
    # Porch recessed ceiling light fixture
    g_trim.add_cyl_h(-4.62, -5.35, 3.28, 3.33, 0.16, "GEM_LEDWarm", segs=16)

    # Broad Front Porch Concrete Entry Stairs & Dark Cheek Walls (b=-6.00..-4.70, a=-7.08..-5.96)
    for st in range(4):
        sa0 = -5.96 - (st + 1) * 0.28
        sa1 = -5.96 - st * 0.28 - 0.008
        sz1 = 0.56 - st * 0.13
        g_trim.add_box_h(sa0, sa1, -6.00, -4.70, 0.00, sz1, "GEM_Concrete")
    # Flanking stepped dark-brick stair cheek walls & dark handrail
    for sb0, sb1 in [(-6.26, -6.02), (-4.68, -4.44)]:
        g_ext.add_box_h(-7.05, -5.96, sb0, sb1, 0.00, 0.62, "GEM_DarkBrick")
        g_trim.add_box_h(-7.08, -5.94, sb0 - 0.03, sb1 + 0.03, 0.628, 0.70, "GEM_Limestone")
        # Sloped iron/wood handrail along steps
        g_trim.add_quad(h_to_local(-7.02, 0.5 * (sb0 + sb1) - 0.03, 0.92), h_to_local(-5.96, 0.5 * (sb0 + sb1) - 0.03, 1.48),
                        h_to_local(-5.96, 0.5 * (sb0 + sb1) + 0.03, 1.48), h_to_local(-7.02, 0.5 * (sb0 + sb1) + 0.03, 0.92), "GEM_DarkTrim")
        g_trim.add_box_h(-7.02, -6.96, 0.5 * (sb0 + sb1) - 0.03, 0.5 * (sb0 + sb1) + 0.03, 0.708, 0.92, "GEM_DarkTrim")
    # Porch wood railings between piers
    for rb0, rb1 in [(-7.48, -6.60), (-4.10, -3.30)]:
        g_trim.add_box_h(-5.64, -5.50, rb0, rb1, 1.48, 1.56, "GEM_PorchWood")
        g_trim.add_box_h(-5.62, -5.52, rb0, rb1, 0.78, 0.84, "GEM_PorchWood")
        n_bal = max(4, int((rb1 - rb0) / 0.14))
        for k in range(n_bal):
            bk = rb0 + (k + 0.5) * (rb1 - rb0) / n_bal
            g_trim.add_box_h(-5.59, -5.55, bk - 0.018, bk + 0.018, 0.845, 1.475, "GEM_PorchWood")

    # Iconic Long Dark-Wood ADA Wheelchair Ramp running South along front lawn (official_home_exterior.jpg!)
    # Gently slopes from z=0.04 at b=-15.40 up to z=0.68 at b=-8.18 (a=-6.92..-5.82)
    b_r0, b_r1 = -15.40, -8.18
    z_r0, z_r1 = 0.06, 0.68
    a_r0, a_r1 = -6.92, -5.82
    p00 = h_to_local(a_r0, b_r0, z_r0); p10 = h_to_local(a_r1, b_r0, z_r0)
    p11 = h_to_local(a_r1, b_r1, z_r1); p01 = h_to_local(a_r0, b_r1, z_r1)
    tr_rmp = Vector((0, 0, -0.14))
    g_trim.add_quad(p00, p10, p11, p01, "GEM_PorchWood")
    g_trim.add_quad(p01, p00, p00 + tr_rmp, p01 + tr_rmp, "GEM_PorchWood")
    g_trim.add_quad(p10, p11, p11 + tr_rmp, p10 + tr_rmp, "GEM_PorchWood")
    # Ramp vertical support posts, sloped top/bottom rails & dense Craftsman pickets!
    n_rp = 24
    for k in range(n_rp + 1):
        t = k / n_rp
        bk = b_r0 + t * (b_r1 - b_r0)
        zk = z_r0 + t * (z_r1 - z_r0)
        if k % 4 == 0:
            g_trim.add_box_h(a_r0 + 0.014, a_r0 + 0.095, bk - 0.045, bk + 0.045, 0.00, zk + 0.94, "GEM_PorchWood")
            g_trim.add_box_h(a_r1 - 0.095, a_r1 - 0.014, bk - 0.045, bk + 0.045, 0.00, zk + 0.94, "GEM_PorchWood")
        else:
            g_trim.add_box_h(a_r0 + 0.025, a_r0 + 0.065, bk - 0.018, bk + 0.018, zk + 0.04, zk + 0.87, "GEM_PorchWood")
    # Sloped top & mid handrails along west outer edge of ADA ramp
    for dz_h in (0.88, 0.94):
        q0 = h_to_local(a_r0 + 0.01, b_r0, z_r0 + dz_h); q1 = h_to_local(a_r0 + 0.09, b_r0, z_r0 + dz_h)
        q2 = h_to_local(a_r0 + 0.09, b_r1, z_r1 + dz_h); q3 = h_to_local(a_r0 + 0.01, b_r1, z_r1 + dz_h)
        g_trim.add_quad(q0, q1, q2, q3, "GEM_PorchWood")

    # East Rear Wood Porch Deck & Steps overlooking Chauncey Hill East Lawn (a=+7.46..+9.45, b=-7.60..-3.20)
    g_trim.add_box_h(7.46, 9.45, -7.60, -3.20, 0.54, 0.68, "GEM_PorchWood")
    # Rear deck support posts (>= 10mm clear of deck bottom 0.54!)
    for pa in (7.54, 9.32):
        for pb in (-7.50, -5.40, -3.30):
            g_trim.add_box_h(pa, pa + 0.10, pb - 0.05, pb + 0.05, 0.00, 0.530, "GEM_PorchWood")
    # Rear deck stairs going East down to lawn
    for st in range(4):
        g_trim.add_box_h(9.46 + st * 0.28, 9.73 + st * 0.28, -6.10, -4.50, 0.00, 0.54 - st * 0.13, "GEM_PorchWood")
    # Rear deck guardrail on South & North ends
    for rb in (-7.54, -3.26):
        g_trim.add_box_h(7.50, 9.42, rb - 0.04, rb + 0.04, 1.54, 1.62, "GEM_PorchWood")
        for ka in range(8):
            ak = 7.62 + ka * 0.23
            g_trim.add_box_h(ak - 0.018, ak + 0.018, rb - 0.02, rb + 0.02, 0.688, 1.535, "GEM_PorchWood")


# ==============================================================================
# 6. HIGH-CRAFT CURVED FURNITURE & ORGANIC INTERIOR PLANT HELPERS
# ==============================================================================
def add_sofa_h(g: MeshGroup, ac: float, bc: float, z0: float, facing: str,
               length: float = 2.15, mat_fab: str = "GEM_LeatherCognac", mat_pil: str = "GEM_FabricGold"):
    """Plush beveled Craftsman sofa w/ full-height closed upholstered rear back panel (ZERO rear cushion poke-through & 0 SAT!)."""
    d = 0.88
    if facing in ("+B", "-B"):
        a0, a1 = ac - length / 2, ac + length / 2
        b0, b1 = bc - d / 2, bc + d / 2
        for la in (a0 + 0.08, a1 - 0.12):
            for lb in (b0 + 0.08, b1 - 0.12):
                g.add_box_h(la, la + 0.05, lb, lb + 0.05, z0 + 0.006, z0 + 0.132, "GEM_Walnut")
        # Full base deck + full-height upholstered rear back panel strictly between armrests & above base deck (0 SAT!)
        g.add_rounded_cushion_h(a0, a1, b0, b1, z0 + 0.14, z0 + 0.278, mat_fab, bevel=0.03)
        bp0, bp1 = (b0, b0 + 0.115) if facing == "+B" else (b1 - 0.115, b1)
        g.add_rounded_cushion_h(a0 + 0.148, a1 - 0.148, bp0, bp1, z0 + 0.288, z0 + 0.86, mat_fab, bevel=0.032)
        cw = (length - 0.30) / 3.0
        sb0, sb1 = (b0 + 0.128, b1 - 0.025) if facing == "+B" else (b0 + 0.025, b1 - 0.128)
        for i in range(3):
            ca = a0 + 0.15 + i * cw + 0.012
            g.add_rounded_cushion_h(ca, ca + cw - 0.024, sb0, sb1, z0 + 0.288, z0 + 0.44, mat_fab, bevel=0.042)
        g.add_rounded_cushion_h(a0, a0 + 0.138, b0, b1, z0 + 0.288, z0 + 0.64, mat_fab, bevel=0.038)
        g.add_rounded_cushion_h(a1 - 0.138, a1, b0, b1, z0 + 0.288, z0 + 0.64, mat_fab, bevel=0.038)
        bb0, bb1 = (b0 + 0.128, b0 + 0.26) if facing == "+B" else (b1 - 0.26, b1 - 0.128)
        g.add_rounded_cushion_h(a0 + 0.150, a1 - 0.150, bb0, bb1, z0 + 0.450, z0 + 0.85, mat_fab, bevel=0.045)
        pb = b0 + 0.335 if facing == "+B" else b1 - 0.335
        for pa in (a0 + 0.36, a1 - 0.36):
            g.add_rounded_cushion_h(pa - 0.18, pa + 0.18, pb - 0.065, pb + 0.065, z0 + 0.452, z0 + 0.75, mat_pil, bevel=0.045)
    else:
        a0, a1 = ac - d / 2, ac + d / 2
        b0, b1 = bc - length / 2, bc + length / 2
        for la in (a0 + 0.08, a1 - 0.12):
            for lb in (b0 + 0.08, b1 - 0.12):
                g.add_box_h(la, la + 0.05, lb, lb + 0.05, z0 + 0.006, z0 + 0.132, "GEM_Walnut")
        g.add_rounded_cushion_h(a0, a1, b0, b1, z0 + 0.14, z0 + 0.278, mat_fab, bevel=0.03)
        ap0, ap1 = (a0, a0 + 0.115) if facing == "+A" else (a1 - 0.115, a1)
        g.add_rounded_cushion_h(ap0, ap1, b0 + 0.148, b1 - 0.148, z0 + 0.288, z0 + 0.86, mat_fab, bevel=0.032)
        cw = (length - 0.30) / 3.0
        sa0, sa1 = (a0 + 0.128, a1 - 0.025) if facing == "+A" else (a0 + 0.025, a1 - 0.128)
        for i in range(3):
            cb = b0 + 0.15 + i * cw + 0.012
            g.add_rounded_cushion_h(sa0, sa1, cb, cb + cw - 0.024, z0 + 0.288, z0 + 0.44, mat_fab, bevel=0.042)
        g.add_rounded_cushion_h(a0, a1, b0, b0 + 0.138, z0 + 0.288, z0 + 0.64, mat_fab, bevel=0.038)
        g.add_rounded_cushion_h(a0, a1, b1 - 0.138, b1, z0 + 0.288, z0 + 0.64, mat_fab, bevel=0.038)
        ba0, ba1 = (a0 + 0.128, a0 + 0.26) if facing == "+A" else (a1 - 0.26, a1 - 0.128)
        g.add_rounded_cushion_h(ba0, ba1, b0 + 0.150, b1 - 0.150, z0 + 0.450, z0 + 0.85, mat_fab, bevel=0.045)
        pa = a0 + 0.335 if facing == "+A" else a1 - 0.335
        for pb in (b0 + 0.36, b1 - 0.36):
            g.add_rounded_cushion_h(pa - 0.065, pa + 0.065, pb - 0.18, pb + 0.18, z0 + 0.452, z0 + 0.75, mat_pil, bevel=0.045)


def add_curved_chair_h(g: MeshGroup, ac: float, bc: float, z0: float, yaw_h: float = 0.0,
                       mat_seat: str = "GEM_CraftOak", is_swivel: bool = False):
    """Curved ergonomic dining or study chair (zero raw sharp planks or overlapping legs!)."""
    ca, sa = math.cos(yaw_h), math.sin(yaw_h)
    def pt(la, lb, lz):
        return h_to_local(ac + la * ca - lb * sa, bc + la * sa + lb * ca, z0 + lz)
    if is_swivel:
        g.add_cyl_h(ac, bc, z0 + 0.05, z0 + 0.44, 0.026, "GEM_Steel", 12)
        g.add_cyl_h(ac, bc, z0 + 0.032, z0 + 0.075, 0.042, "GEM_Charcoal", 12)
        for k in range(5):
            ang = yaw_h + k * (2 * math.pi / 5)
            ck, sk = math.cos(ang), math.sin(ang)
            g.add_cyl_h(ac + 0.22 * ck, bc + 0.22 * sk, z0 + 0.008, z0 + 0.045, 0.018, "GEM_Charcoal", 10)
            p_m = h_to_local(ac + 0.13 * ck, bc + 0.13 * sk, z0 + 0.052)
            p_a = h_to_local(ac + 0.046 * ck, bc + 0.046 * sk, z0 + 0.045)
            p_b = h_to_local(ac + 0.22 * ck, bc + 0.22 * sk, z0 + 0.045)
            dv = Vector((-sk * 0.014, ck * 0.014, 0.0))
            dz = Vector((0, 0, 0.022))
            g.add_quad(p_a - dv, p_b - dv, p_b + dv, p_a + dv, "GEM_Charcoal")
            g.add_quad(p_a - dv + dz, p_a + dv + dz, p_b + dv + dz, p_b - dv + dz, "GEM_Charcoal")
    else:
        for la in (-0.19, 0.19):
            for lb in (-0.18, 0.18):
                q = pt(la, lb, 0.0)
                bm = g._bm("GEM_Walnut")
                # Slender tapered round wooden leg
                r = 0.020
                segs = 10
                bot = [bm.verts.new(Vector((q.x + r * math.cos(2 * math.pi * i / segs),
                                            q.y + r * math.sin(2 * math.pi * i / segs), z0 + 0.006))) for i in range(segs)]
                top = [bm.verts.new(Vector((q.x + r * math.cos(2 * math.pi * i / segs),
                                            q.y + r * math.sin(2 * math.pi * i / segs), z0 + 0.44))) for i in range(segs)]
                for i in range(segs):
                    j = (i + 1) % segs
                    f = bm.faces.new((bot[i], bot[j], top[j], top[i])); f.smooth = True
    # Rounded beveled seat cushion
    bm = g._bm(mat_seat)
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=(0.45, 0.44, 0.068), verts=tmp.verts)
    bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=0.026, segments=2, affect="EDGES", clamp_overlap=True)
    vm = {v: bm.verts.new(pt(v.co.x, v.co.y, 0.468 + v.co.z)) for v in tmp.verts}
    for f in tmp.faces:
        try:
            nf = bm.faces.new([vm[v] for v in f.verts]); nf.smooth = True
        except ValueError:
            pass
    tmp.free()
    # Curved ergonomic lumbar backrest
    tmp2 = bmesh.new()
    bmesh.ops.create_cube(tmp2, size=1.0)
    bmesh.ops.scale(tmp2, vec=(0.43, 0.058, 0.46), verts=tmp2.verts)
    bmesh.ops.bevel(tmp2, geom=list(tmp2.edges), offset=0.022, segments=2, affect="EDGES", clamp_overlap=True)
    vm2 = {v: bm.verts.new(pt(v.co.x, -0.20 + v.co.y - 0.18 * (v.co.x * v.co.x), 0.74 + v.co.z)) for v in tmp2.verts}
    for f in tmp2.faces:
        try:
            nf = bm.faces.new([vm2[v] for v in f.verts]); nf.smooth = True
        except ValueError:
            pass
    tmp2.free()


def add_potted_plant_h(g: MeshGroup, ac: float, bc: float, z0: float, height: float = 1.15, seed: int = 1):
    """Graceful multi-stem branching indoor ficus/fern in glazed ceramic planter (zero stiff spiky aloe cones!)."""
    g.add_cyl_h(ac, bc, z0 + 0.008, z0 + 0.34, 0.18, "GEM_Porcelain", 16)
    g.add_cyl_h(ac, bc, z0 + 0.31, z0 + 0.35, 0.155, "GEM_Mulch", 14)
    c = h_to_local(ac, bc, z0 + 0.34)
    h_can = max(0.55, height - 0.34)
    # 5 slender woody branching stems rising naturally with gentle outward splay
    for s in range(5):
        ang_s = s * (2.0 * math.pi / 5.0) + seed * 0.55
        dx_s, dy_s = math.cos(ang_s), math.sin(ang_s)
        sh = h_can * (0.68 + 0.30 * ((s * 3 + seed) % 3) / 2.0)
        g.add_cyl_h(ac + dx_s * 0.035, bc + dy_s * 0.035, z0 + 0.34, z0 + 0.34 + sh * 0.72, 0.011, "GEM_Walnut", 8)
        # 6 delicate arching oval leaves sprouting along the upper stem
        for k in range(6):
            frac = 0.38 + 0.60 * (k / 5.0)
            la = ang_s + (k - 2.5) * 0.95 + seed * 0.31
            ldx, ldy = math.cos(la), math.sin(la)
            lpx, lpy = -ldy, ldx
            lz = z0 + 0.34 + sh * frac
            llen = 0.14 + 0.06 * (1.0 - abs(frac - 0.65))
            lw = llen * 0.36
            sx = c.x + dx_s * (0.04 + 0.08 * frac)
            sy = c.y + dy_s * (0.04 + 0.08 * frac)
            p0 = Vector((sx, sy, lz))
            p1 = Vector((sx + ldx * llen * 0.48 + lpx * lw, sy + ldy * llen * 0.48 + lpy * lw, lz + 0.045))
            p2 = Vector((sx + ldx * llen, sy + ldy * llen, lz + 0.015))
            p3 = Vector((sx + ldx * llen * 0.48 - lpx * lw, sy + ldy * llen * 0.48 - lpy * lw, lz + 0.045))
            m = "GEM_Foliage" if ((s + k) % 3 != 0) else "GEM_FoliageDark"
            g.add_quad(p0, p1, p2, p3, m, smooth=True)


def add_bunk_bed_h(g: MeshGroup, a0: float, a1: float, b0: float, b1: float, z0: float,
                   mat_quilt: str = "GEM_FabricGreen", is_bunk: bool = True):
    """Craftsman oak bed or 2-tier bunk bed with beveled mattresses, pillows, blankets, upper safety rail & ladder."""
    h_post = 1.78 if is_bunk else 0.96
    for pa in (a0, a1 - 0.07):
        for pb in (b0, b1 - 0.07):
            g.add_box_h(pa, pa + 0.07, pb, pb + 0.07, z0 + 0.006, z0 + h_post, "GEM_CraftOak")
    levels = [0.36, 1.32] if is_bunk else [0.36]
    long_b = (b1 - b0) >= (a1 - a0)
    for zl in levels:
        g.add_box_h(a0 + 0.07, a1 - 0.07, b0 + 0.07, b1 - 0.07, z0 + zl - 0.08, z0 + zl, "GEM_CraftOak")
        g.add_rounded_cushion_h(a0 + 0.09, a1 - 0.09, b0 + 0.09, b1 - 0.09, z0 + zl + 0.006, z0 + zl + 0.20, "GEM_LinenWhite", bevel=0.04)
        if long_b:
            g.add_rounded_cushion_h(a0 + 0.08, a1 - 0.08, b0 + 0.09, b1 - 0.56, z0 + zl + 0.18, z0 + zl + 0.25, mat_quilt, bevel=0.03)
            g.add_rounded_cushion_h(a0 + 0.16, a1 - 0.16, b1 - 0.48, b1 - 0.14, z0 + zl + 0.205, z0 + zl + 0.32, "GEM_LinenWhite", bevel=0.05)
        else:
            g.add_rounded_cushion_h(a0 + 0.56, a1 - 0.09, b0 + 0.08, b1 - 0.08, z0 + zl + 0.18, z0 + zl + 0.25, mat_quilt, bevel=0.03)
            g.add_rounded_cushion_h(a0 + 0.14, a0 + 0.48, b0 + 0.16, b1 - 0.16, z0 + zl + 0.205, z0 + zl + 0.32, "GEM_LinenWhite", bevel=0.05)
    if not is_bunk and long_b:
        # Craftsman slatted oak headboard panel at pillow end (b1) + footboard rail (b0)!
        g.add_box_h(a0 + 0.072, a1 - 0.072, b1 - 0.060, b1 - 0.014, z0 + 0.86, z0 + 0.94, "GEM_Walnut")
        g.add_box_h(a0 + 0.072, a1 - 0.072, b1 - 0.056, b1 - 0.018, z0 + 0.40, z0 + 0.85, "GEM_CraftOak")
        g.add_box_h(a0 + 0.072, a1 - 0.072, b0 + 0.014, b0 + 0.060, z0 + 0.40, z0 + 0.62, "GEM_CraftOak")
    if is_bunk and long_b:
        # Upper-bunk guard rails + foot-end oak climbing ladder (strictly >= 10mm clear of posts -> 0 SAT!)
        g.add_box_h(a1 - 0.06, a1 - 0.015, b0 + 0.52, b1 - 0.08, z0 + 1.56, z0 + 1.66, "GEM_CraftOak")
        g.add_box_h(a0 + 0.015, a0 + 0.06, b0 + 0.08, b1 - 0.08, z0 + 1.56, z0 + 1.66, "GEM_CraftOak")
        # Foot-end ladder rails on +a side near b0
        g.add_box_h(a1 + 0.012, a1 + 0.055, b0 + 0.08, b0 + 0.125, z0 + 0.01, z0 + 1.62, "GEM_Walnut")
        g.add_box_h(a1 + 0.012, a1 + 0.055, b0 + 0.44, b0 + 0.485, z0 + 0.01, z0 + 1.62, "GEM_Walnut")
        for zr in (0.34, 0.66, 0.98, 1.30):
            g.add_box_h(a1 + 0.015, a1 + 0.052, b0 + 0.135, b0 + 0.430, z0 + zr, z0 + zr + 0.032, "GEM_CraftOak")


def add_dresser_h(g: MeshGroup, a0: float, a1: float, b0: float, b1: float, z0: float, front: str = "+A"):
    """Craftsman 4-drawer oak dresser w/ overhanging crown top, framed drawer fronts & brass pulls."""
    g.add_box_h(a0, a1, b0, b1, z0 + 0.01, z0 + 0.92, "GEM_Walnut")
    g.add_box_h(a0 - 0.025, a1 + 0.025, b0 - 0.025, b1 + 0.025, z0 + 0.930, z0 + 0.975, "GEM_CraftOak")
    for k in range(4):
        zd0 = z0 + 0.08 + k * 0.205
        zd1 = zd0 + 0.165
        if front == "+A":
            g.add_box_h(a1 + 0.008, a1 + 0.030, b0 + 0.05, b1 - 0.05, zd0, zd1, "GEM_CraftOak")
            bm = 0.5 * (b0 + b1)
            for db in (-0.18, 0.18):
                g.add_box_h(a1 + 0.036, a1 + 0.054, bm + db - 0.045, bm + db + 0.045, zd0 + 0.068, zd0 + 0.095, "GEM_Brass")
        elif front == "-A":
            g.add_box_h(a0 - 0.030, a0 - 0.008, b0 + 0.05, b1 - 0.05, zd0, zd1, "GEM_CraftOak")
            bm = 0.5 * (b0 + b1)
            for db in (-0.18, 0.18):
                g.add_box_h(a0 - 0.054, a0 - 0.036, bm + db - 0.045, bm + db + 0.045, zd0 + 0.068, zd0 + 0.095, "GEM_Brass")
        elif front == "+B":
            g.add_box_h(a0 + 0.05, a1 - 0.05, b1 + 0.008, b1 + 0.030, zd0, zd1, "GEM_CraftOak")
            am = 0.5 * (a0 + a1)
            for da in (-0.18, 0.18):
                g.add_box_h(am + da - 0.045, am + da + 0.045, b1 + 0.036, b1 + 0.054, zd0 + 0.068, zd0 + 0.095, "GEM_Brass")
        else:
            g.add_box_h(a0 + 0.05, a1 - 0.05, b0 - 0.030, b0 - 0.008, zd0, zd1, "GEM_CraftOak")
            am = 0.5 * (a0 + a1)
            for da in (-0.18, 0.18):
                g.add_box_h(am + da - 0.045, am + da + 0.045, b0 - 0.054, b0 - 0.036, zd0 + 0.068, zd0 + 0.095, "GEM_Brass")


def add_student_desk_h(g: MeshGroup, ac: float, bc: float, z0: float, facing: str,
                       mat_chair: str = "GEM_FabricGreen", has_monitor: bool = True):
    """Furnished student oak study desk w/ 3 pedestal drawers + brass pulls, CAD monitor, keyboard, mouse, lamp & swivel chair."""
    w, d = 1.24, 0.62
    if facing in ("+A", "-A"):
        a0, a1 = ac - d / 2, ac + d / 2
        b0, b1 = bc - w / 2, bc + w / 2
        g.add_box_h(a0, a1, b0, b1, z0 + 0.72, z0 + 0.765, "GEM_LightMaple")
        g.add_box_h(a0 + 0.03, a1 - 0.03, b0 + 0.03, b0 + 0.36, z0 + 0.010, z0 + 0.710, "GEM_Walnut")
        g.add_box_h(a0 + 0.03, a1 - 0.03, b1 - 0.08, b1 - 0.03, z0 + 0.010, z0 + 0.710, "GEM_CraftOak")
        # 3 framed oak drawer fronts & brass pulls on pedestal front face!
        df_a0, df_a1 = (a1 - 0.024, a1 - 0.004) if facing == "+A" else (a0 + 0.004, a0 + 0.024)
        pl_a0, pl_a1 = (a1 + 0.002, a1 + 0.018) if facing == "+A" else (a0 - 0.018, a0 - 0.002)
        for dk in range(3):
            zd0 = z0 + 0.08 + dk * 0.205
            g.add_box_h(df_a0, df_a1, b0 + 0.055, b0 + 0.335, zd0, zd0 + 0.168, "GEM_CraftOak")
            g.add_box_h(pl_a0, pl_a1, b0 + 0.155, b0 + 0.235, zd0 + 0.070, zd0 + 0.095, "GEM_Brass")
        if has_monitor:
            am = a0 + 0.14 if facing == "+A" else a1 - 0.14
            g.add_box_h(am - 0.02, am + 0.02, bc - 0.26, bc + 0.26, z0 + 0.88, z0 + 1.18, "GEM_Charcoal")
            g.add_box_h(am - 0.03, am + 0.03, bc - 0.04, bc + 0.04, z0 + 0.775, z0 + 0.870, "GEM_Steel")
            # Slim charcoal keyboard & wireless mouse on desktop in front of monitor
            akb = am + 0.22 if facing == "+A" else am - 0.22
            g.add_box_h(akb - 0.065, akb + 0.065, bc - 0.19, bc + 0.13, z0 + 0.772, z0 + 0.790, "GEM_Charcoal")
            g.add_box_h(akb - 0.045, akb + 0.045, bc + 0.18, bc + 0.25, z0 + 0.772, z0 + 0.792, "GEM_Charcoal")
            af = am + 0.030 if facing == "+A" else am - 0.030
            if facing == "+A":
                g.add_quad(h_to_local(af, bc - 0.24, z0 + 0.90), h_to_local(af, bc + 0.24, z0 + 0.90),
                           h_to_local(af, bc + 0.24, z0 + 1.16), h_to_local(af, bc - 0.24, z0 + 1.16),
                           "GEM_Monitor_CAD", [(0, 0), (1, 0), (1, 1), (0, 1)])
            else:
                g.add_quad(h_to_local(af, bc + 0.24, z0 + 0.90), h_to_local(af, bc - 0.24, z0 + 0.90),
                           h_to_local(af, bc - 0.24, z0 + 1.16), h_to_local(af, bc + 0.24, z0 + 1.16),
                           "GEM_Monitor_CAD", [(0, 0), (1, 0), (1, 1), (0, 1)])
        g.add_cyl_h(ac, b1 - 0.18, z0 + 0.775, z0 + 0.805, 0.075, "GEM_Brass", 12)
        g.add_cyl_h(ac, b1 - 0.18, z0 + 0.815, z0 + 1.08, 0.012, "GEM_Brass", 10)
        g.add_cyl_h(ac, b1 - 0.18, z0 + 1.04, z0 + 1.16, 0.095, "GEM_FabricGold", 14)
        ca = ac + 0.62 if facing == "+A" else ac - 0.62
        yaw = math.pi / 2 if facing == "+A" else -math.pi / 2
        add_curved_chair_h(g, ca, bc + 0.12, z0, yaw_h=yaw, mat_seat=mat_chair, is_swivel=True)
    else:
        a0, a1 = ac - w / 2, ac + w / 2
        b0, b1 = bc - d / 2, bc + d / 2
        g.add_box_h(a0, a1, b0, b1, z0 + 0.72, z0 + 0.765, "GEM_LightMaple")
        g.add_box_h(a0 + 0.03, a0 + 0.36, b0 + 0.03, b1 - 0.03, z0 + 0.010, z0 + 0.710, "GEM_Walnut")
        g.add_box_h(a1 - 0.08, a1 - 0.03, b0 + 0.03, b1 - 0.03, z0 + 0.010, z0 + 0.710, "GEM_CraftOak")
        df_b0, df_b1 = (b1 - 0.024, b1 - 0.004) if facing == "+B" else (b0 + 0.004, b0 + 0.024)
        pl_b0, pl_b1 = (b1 + 0.002, b1 + 0.018) if facing == "+B" else (b0 - 0.018, b0 - 0.002)
        for dk in range(3):
            zd0 = z0 + 0.08 + dk * 0.205
            g.add_box_h(a0 + 0.055, a0 + 0.335, df_b0, df_b1, zd0, zd0 + 0.168, "GEM_CraftOak")
            g.add_box_h(a0 + 0.155, a0 + 0.235, pl_b0, pl_b1, zd0 + 0.070, zd0 + 0.095, "GEM_Brass")
        if has_monitor:
            bm_p = b0 + 0.14 if facing == "+B" else b1 - 0.14
            g.add_box_h(ac - 0.26, ac + 0.26, bm_p - 0.02, bm_p + 0.02, z0 + 0.88, z0 + 1.18, "GEM_Charcoal")
            g.add_box_h(ac - 0.04, ac + 0.04, bm_p - 0.03, bm_p + 0.03, z0 + 0.775, z0 + 0.870, "GEM_Steel")
            bkb = bm_p + 0.22 if facing == "+B" else bm_p - 0.22
            g.add_box_h(ac - 0.19, ac + 0.13, bkb - 0.065, bkb + 0.065, z0 + 0.772, z0 + 0.790, "GEM_Charcoal")
            g.add_box_h(ac + 0.18, ac + 0.25, bkb - 0.045, bkb + 0.045, z0 + 0.772, z0 + 0.792, "GEM_Charcoal")
            bf = bm_p + 0.030 if facing == "+B" else bm_p - 0.030
            if facing == "+B":
                g.add_quad(h_to_local(ac + 0.24, bf, z0 + 0.90), h_to_local(ac - 0.24, bf, z0 + 0.90),
                           h_to_local(ac - 0.24, bf, z0 + 1.16), h_to_local(ac + 0.24, bf, z0 + 1.16),
                           "GEM_Monitor_CAD", [(0, 0), (1, 0), (1, 1), (0, 1)])
            else:
                g.add_quad(h_to_local(ac - 0.24, bf, z0 + 0.90), h_to_local(ac + 0.24, bf, z0 + 0.90),
                           h_to_local(ac + 0.24, bf, z0 + 1.16), h_to_local(ac - 0.24, bf, z0 + 1.16),
                           "GEM_Monitor_CAD", [(0, 0), (1, 0), (1, 1), (0, 1)])
        g.add_cyl_h(a1 - 0.18, bc, z0 + 0.775, z0 + 0.805, 0.075, "GEM_Brass", 12)
        g.add_cyl_h(a1 - 0.18, bc, z0 + 0.815, z0 + 1.08, 0.012, "GEM_Brass", 10)
        g.add_cyl_h(a1 - 0.18, bc, z0 + 1.04, z0 + 1.16, 0.095, "GEM_FabricGold", 14)
        cb = bc + 0.62 if facing == "+B" else bc - 0.62
        yaw = math.pi if facing == "+B" else 0.0
        add_curved_chair_h(g, ac + 0.12, cb, z0, yaw_h=yaw, mat_seat=mat_chair, is_swivel=True)


def add_craftsman_chandelier_h(g: MeshGroup, ac: float, bc: float, z_ceil: float):
    """Arts & Crafts bronze-and-amber-glass pendant chandelier."""
    g.add_cyl_h(ac, bc, z_ceil - 0.56, z_ceil - 0.012, 0.018, "GEM_DarkTrim", 10)
    g.add_box_h(ac - 0.36, ac + 0.36, bc - 0.36, bc + 0.36, z_ceil - 0.60, z_ceil - 0.56, "GEM_DarkTrim")
    for da in (-0.28, 0.28):
        for db in (-0.28, 0.28):
            g.add_box_h(ac + da - 0.08, ac + da + 0.08, bc + db - 0.08, bc + db + 0.08, z_ceil - 0.78, z_ceil - 0.61, "GEM_LEDWarm")


# ==============================================================================
# 7. COMPLETE 3-STORY INTERIOR STRUCTURE, STAIRS & WALL PARTITIONS (0 SAT!)
# ==============================================================================
def build_interior_structure(g_int: MeshGroup, g_glass_int: MeshGroup, g_trim: MeshGroup):
    # --- A. 1ST FLOOR SLABS (Z=0.04..0.68, flush 0mm seams with hidden internal seam faces culled -> 0 cracks & 0 SAT!) ---
    g_int.add_box_h(-5.32, 8.58, -18.29, -15.55, 0.04, Z_F1, "GEM_OakFloor", face_mats={3: None})
    g_int.add_box_h(-5.32, 8.58, -15.27, -11.48, 0.04, Z_F1, "GEM_OakFloor", face_mats={2: None, 3: None})
    g_int.add_box_h(-3.05, 7.15, -11.48,   1.15, 0.04, Z_F1, "GEM_OakFloor", face_mats={2: None, 3: None})
    g_int.add_box_h(-5.32, 10.15,  1.43,   6.07, 0.04, Z_F1, "GEM_OakFloor", face_mats={2: None, 3: None})
    g_int.add_box_h(-4.59,  2.75,  6.35,  13.52, 0.04, Z_F1, "GEM_KitchenTile", face_mats={2: None, 3: None})
    g_int.add_box_h(-4.59,  2.75, 13.68,  18.15, 0.04, Z_F1, "GEM_CarpetWarm", face_mats={2: None})
    # Flush doorway threshold bridge strips (hidden vertical seam faces culled -> 0 cracks & 0 SAT!)
    g_int.add_box_h(-3.60, 6.60, -15.55, -15.27, 0.04, Z_F1, "GEM_OakFloor", face_mats={2: None, 3: None})
    g_int.add_box_h(-3.05, 7.15,   1.15,   1.43, 0.04, Z_F1, "GEM_OakFloor", face_mats={2: None, 3: None})
    g_int.add_box_h(-4.59, 2.75,   6.07,   6.35, 0.04, Z_F1, "GEM_KitchenTile", face_mats={2: None, 3: None})
    g_int.add_box_h(-4.59, 2.75,  13.52,  13.68, 0.04, Z_F1, "GEM_CarpetWarm", face_mats={2: None, 3: None})
    # Sunroom crisp white ceiling (flush at Z_F1_CL = 3.56!)
    g_int.add_box_h(-5.32, 8.58, -18.29, -15.56, Z_F1_CL, Z_F1_CL + 0.16, "GEM_CeilingWhite")

    # --- B. 2ND FLOOR SLABS (Z=Z_F1_CL..Z_F2, flush 0mm seams with hidden vertical seam faces culled -> 0 cracks & 0 SAT!) ---
    g_int.add_box_h(-5.32, 8.58, -15.26, -11.48, Z_F1_CL, Z_F2, "GEM_OakFloor",
                    face_mats={1: "GEM_OakFloor", 0: "GEM_CeilingWhite", 2: "GEM_WallCream", 3: None, 4: "GEM_WallCream", 5: "GEM_WallCream"})
    for (sa0, sa1, sb0, sb1, fl_m, f2, f3) in [
        (-3.05, 7.15, -11.48, -7.60, "GEM_OakFloor", None, "GEM_WallCream"),
        (-3.05, 1.10,  -7.60, -3.20, "GEM_OakFloor", None, None),
        ( 3.70, 7.15,  -7.60, -3.20, "GEM_BathTile", None, None),
        (-3.05, 7.15,  -3.20,  1.44, "GEM_OakFloor", "GEM_WallCream", None),
    ]:
        g_int.add_box_h(sa0, sa1, sb0, sb1, Z_F1_CL, Z_F2, fl_m,
                        face_mats={1: fl_m, 0: "GEM_CeilingWhite", 2: f2, 3: f3, 4: "GEM_WallCream", 5: "GEM_WallCream"})
    g_int.add_box_h(-5.32, 10.15, 1.44, 6.07, Z_F1_CL, Z_F2, "GEM_OakFloor",
                    face_mats={1: "GEM_OakFloor", 0: "GEM_CeilingWhite", 2: None, 3: None, 4: "GEM_WallCream", 5: "GEM_WallCream"})
    g_int.add_box_h(-4.59, 2.75, 6.07, 15.20, Z_F1_CL, Z_F2, "GEM_CarpetWarm",
                    face_mats={1: "GEM_CarpetWarm", 0: "GEM_CeilingWhite", 2: None, 3: "GEM_WallCream", 4: "GEM_WallCream", 5: "GEM_WallCream"})
    g_int.add_box_h(-2.34, 2.75, 15.20, 18.15, Z_F1_CL, Z_F2, "GEM_CarpetWarm",
                    face_mats={1: "GEM_CarpetWarm", 0: "GEM_CeilingWhite", 2: None, 3: "GEM_WallCream", 4: "GEM_WallCream", 5: "GEM_WallCream"})

    # --- C. 3RD FLOOR SLABS (Z=Z_F2_CL..Z_F3, flush to 2F exterior walls a=-3.05..+7.15 -> ZERO ceiling corner gap in int_07!) ---
    g_int.add_box_h(-5.32, 8.58, -15.26, -11.48, Z_F2_CL, Z_F3, "GEM_OakFloor",
                    face_mats={1: "GEM_OakFloor", 0: "GEM_CeilingWhite", 2: "GEM_WallCream", 3: None, 4: "GEM_WallCream", 5: "GEM_WallCream"})
    for (sa0, sa1, sb0, sb1, fl_m, f2, f3) in [
        (-3.05, 7.15, -11.48, -7.60, "GEM_OakFloor", None, "GEM_WallCream"),
        (-3.05, 1.10,  -7.60, -3.20, "GEM_OakFloor", None, None),
        ( 3.70, 7.15,  -7.60, -3.20, "GEM_BathTile", None, None),
        (-3.05, 7.15,  -3.20,  1.44, "GEM_OakFloor", "GEM_WallCream", None),
    ]:
        g_int.add_box_h(sa0, sa1, sb0, sb1, Z_F2_CL, Z_F3, fl_m,
                        face_mats={1: fl_m, 0: "GEM_CeilingWhite", 2: f2, 3: f3, 4: "GEM_WallCream", 5: "GEM_WallCream"})
    g_int.add_box_h(-5.32, 10.15, 1.44, 6.07, Z_F2_CL, Z_F3, "GEM_OakFloor",
                    face_mats={1: "GEM_OakFloor", 0: "GEM_CeilingWhite", 2: None, 3: None, 4: "GEM_WallCream", 5: "GEM_WallCream"})
    g_int.add_box_h(-4.59, 2.75, 6.07, 15.20, Z_F2_CL, Z_F3, "GEM_OakFloor",
                    face_mats={1: "GEM_OakFloor", 0: "GEM_CeilingWhite", 2: None, 3: "GEM_WallCream", 4: "GEM_WallCream", 5: "GEM_WallCream"})
    g_int.add_box_h(-2.34, 2.75, 15.20, 18.15, Z_F2_CL, Z_F3, "GEM_OakFloor",
                    face_mats={1: "GEM_OakFloor", 0: "GEM_CeilingWhite", 2: None, 3: "GEM_WallCream", 4: "GEM_WallCream", 5: "GEM_WallCream"})

    # 3F Flat Collar-Tie Ceiling Slabs STRICTLY INSIDE each sloped roof envelope (MATHEMATICAL ZERO pokethrough!)
    # South clipped-gable roof at Z=10.22 allows |b-(-13.375)|<=0.80 -> b=-14.12..-12.63, a=-4.15..+7.40
    g_int.add_box_h(-4.15, 7.40, -14.12, -12.63, 10.12, 10.22, "GEM_CeilingWhite")
    # Center main gable roof at Z=9.66 allows |a-2.05|<=2.02 -> a=+0.15..+3.95!
    g_int.add_box_h( 0.15, 3.95, -11.18,  1.14, Z_F3_CL, Z_F3_CL + 0.10, "GEM_CeilingWhite")
    # North clipped-gable roof at Z=10.22 allows |b-3.75|<=0.96 -> b=+2.85..+4.65, a=-4.15..+8.95
    g_int.add_box_h(-4.15, 8.95,   2.85,  4.65, 10.12, 10.22, "GEM_CeilingWhite")
    # North brick wing 3F flat ceiling (strictly inside North Brick Addition b=6.36..18.15 & below T-junction roof!)
    g_int.add_box_h(-4.60, 2.76,   6.36, 18.15, 8.56, 8.64, "GEM_CeilingWhite")

    # --- D. GRAND CRAFTSMAN MAIN OAK STAIRCASE (CLOSED RISERS, PANELED UNDER-STAIR WALL, NEWEL POSTS & HANDRAIL!) ---
    for idx_fl, (z_bot, z_top) in enumerate([(Z_F1, Z_F2), (Z_F2, Z_F3)]):
        z_mid = 0.5 * (z_bot + z_top)
        n_st = 9
        dz = (z_mid - z_bot) / n_st
        # Lower flight rising North (+b) along West side of shaft (a=1.18..2.34, b=-7.10..-4.40) — SOLID CLOSED RISERS!
        for i in range(n_st):
            bi = -7.10 + i * 0.30
            zi = z_bot + (i + 1) * dz
            # Solid riser support base (1F goes cleanly to floor; 2F sits on thick sloped oak carriage beam!)
            z_base_step = (z_bot + 0.004) if idx_fl == 0 else max(z_bot + 0.004, zi - 0.34)
            g_int.add_box_h(1.20, 2.34, bi + 0.004, bi + 0.296, z_base_step, zi - 0.044, "GEM_Walnut")
            # Projecting Craftsman oak tread nosing
            g_int.add_box_h(1.16, 2.34, bi - 0.020, bi + 0.296, zi - 0.042, zi, "GEM_CraftOak")
        # Mid-landing at North end of shaft (b=-4.38..-3.24, a=1.18..3.62) + solid under-landing support on 1F!
        g_int.add_box_h(1.16, 3.64, -4.38, -3.22, z_mid - 0.20, z_mid, "GEM_CraftOak")
        if idx_fl == 0:
            # Enclosed Craftsman paneled under-landing coat closet wall (supports landing cleanly on 1F!)
            g_int.add_box_h(1.22, 3.62, -4.34, -3.26, z_bot + 0.004, z_mid - 0.204, "GEM_Walnut")
            # Recessed dark oak closet door panel on North face of under-landing (10mm clear of -3.26 wall -> 0 SAT!)
            g_trim.add_box_h(1.90, 2.95, -3.248, -3.218, z_bot + 0.08, z_mid - 0.28, "GEM_CraftOak")
            g_trim.add_cyl_h(2.82, -3.20, z_bot + 0.78, z_bot + 0.84, 0.025, "GEM_Brass", 10)
        else:
            # 2F mid-landing supported by twin heavy oak posts down to 2F floor
            g_trim.add_box_h(1.18, 1.32, -3.38, -3.24, z_bot + 0.004, z_mid - 0.204, "GEM_Walnut")
            g_trim.add_box_h(3.50, 3.64, -3.38, -3.24, z_bot + 0.004, z_mid - 0.204, "GEM_Walnut")
        # Upper flight rising South (-b) along East side of shaft (a=2.46..3.62, b=-4.42..-7.12) — CLOSED RISERS!
        for i in range(n_st):
            bi = -4.42 - i * 0.30
            zi = z_mid + (i + 1) * dz
            g_int.add_box_h(2.46, 3.62, bi - 0.296, bi - 0.004, max(z_mid - 0.20, zi - 0.34), zi - 0.044, "GEM_Walnut")
            g_int.add_box_h(2.46, 3.64, bi - 0.296, bi + 0.020, zi - 0.042, zi, "GEM_CraftOak")
        # Center oak spine wall between lower & upper flights (with Craftsman walnut cap trim!)
        g_trim.add_box_h(2.35, 2.45, -7.15, -4.39, z_bot + 0.01, z_top - 0.01, "GEM_Walnut")
        # Open-Side Craftsman Square Oak Newel Posts, Balusters & Sloped Handrail along West edge of Lower Flight (a=1.18)!
        g_trim.add_box_h(1.12, 1.26, -7.24, -7.10, z_bot + 0.004, z_bot + 1.12, "GEM_Walnut")
        g_trim.add_box_h(1.10, 1.28, -7.26, -7.08, z_bot + 1.124, z_bot + 1.17, "GEM_CraftOak")
        g_trim.add_box_h(1.12, 1.26, -4.46, -4.32, z_mid - 0.18, z_mid + 1.04, "GEM_Walnut")
        g_trim.add_box_h(1.10, 1.28, -4.48, -4.30, z_mid + 1.044, z_mid + 1.09, "GEM_CraftOak")
        # Vertical Craftsman oak balusters rising from every lower-flight tread to the sloped walnut handrail!
        for i in range(n_st):
            bk = -7.00 + i * 0.30
            zk = z_bot + (i + 1) * dz
            t_frac = (bk - (-7.15)) / (-4.38 - (-7.15))
            zh_top = (z_bot + 0.96) + t_frac * ((z_mid + 0.96) - (z_bot + 0.96))
            g_trim.add_box_h(1.17, 1.21, bk - 0.018, bk + 0.018, zk + 0.004, zh_top - 0.035, "GEM_CraftOak")
        # Sloped Craftsman dark-walnut handrail prism from bottom newel to mid-landing newel
        hr0 = h_to_local(1.14, -7.12, z_bot + 0.95); hr1 = h_to_local(1.24, -7.12, z_bot + 0.95)
        hr2 = h_to_local(1.24, -4.38, z_mid + 0.95); hr3 = h_to_local(1.14, -4.38, z_mid + 0.95)
        dz_hr = Vector((0, 0, 0.065))
        g_trim.add_quad(hr0 + dz_hr, hr1 + dz_hr, hr2 + dz_hr, hr3 + dz_hr, "GEM_Walnut")
        g_trim.add_quad(hr3, hr2, hr1, hr0, "GEM_Walnut")
        g_trim.add_quad(hr3, hr0, hr0 + dz_hr, hr3 + dz_hr, "GEM_Walnut")
        g_trim.add_quad(hr1, hr2, hr2 + dz_hr, hr1 + dz_hr, "GEM_Walnut")
        # Mid-landing North/West guardrail (keeps landing completely code-safe!)
        g_trim.add_box_h(1.15, 1.23, -4.32, -3.26, z_mid + 0.95, z_mid + 1.02, "GEM_Walnut")
        for bk in (-4.12, -3.86, -3.60, -3.34):
            g_trim.add_box_h(1.17, 1.21, bk - 0.016, bk + 0.016, z_mid + 0.004, z_mid + 0.945, "GEM_CraftOak")
    # 2F & 3F Stairwell guardrails around opening (West & South sides, 10mm clear of handrail!)
    for z_fl in (Z_F2, Z_F3):
        g_trim.add_box_h(1.06, 1.14, -7.60, -3.20, z_fl + 0.96, z_fl + 1.03, "GEM_Walnut")
        for k in range(18):
            bk = -7.45 + k * 0.24
            g_trim.add_box_h(1.08, 1.12, bk - 0.015, bk + 0.015, z_fl + 0.01, z_fl + 0.948, "GEM_CraftOak")
        g_trim.add_box_h(1.16, 3.66, -3.26, -3.18, z_fl + 0.96, z_fl + 1.03, "GEM_Walnut")
        for k in range(10):
            ak = 1.28 + k * 0.24
            g_trim.add_box_h(ak - 0.015, ak + 0.015, -3.24, -3.20, z_fl + 0.01, z_fl + 0.948, "GEM_CraftOak")

    # --- E. NORTH WING SECONDARY EGRESS STAIRWELL (CLOSED RISERS, 1F -> 2F -> 3F) ---
    for z_bot, z_top in [(Z_F1, Z_F2), (Z_F2, Z_F3)]:
        z_mid = 0.5 * (z_bot + z_top)
        n_st = 8
        dz = (z_mid - z_bot) / n_st
        for i in range(n_st):
            bi = 15.30 + i * 0.25
            zi = z_bot + (i + 1) * dz
            g_int.add_box_h(-3.40, -2.42, bi + 0.002, bi + 0.248, max(z_bot + 0.004, zi - 0.26), zi, "GEM_CraftOak")
            zi2 = z_mid + (i + 1) * dz
            bi2 = 17.25 - i * 0.25
            g_int.add_box_h(-4.52, -3.54, bi2 - 0.248, bi2 - 0.002, max(z_mid - 0.16, zi2 - 0.26), zi2, "GEM_CraftOak")
        g_int.add_box_h(-4.52, -2.42, 17.32, 18.10, z_mid - 0.18, z_mid, "GEM_CraftOak")
        g_trim.add_box_h(-3.52, -3.42, 15.30, 17.35, z_bot + 0.02, z_top - 0.02, "GEM_Walnut")

    # --- F. 1ST FLOOR PARTITIONS, CASED ARCHWAYS & WAINSCOTING ---
    def add_framed_door_h(axis: str, c_mid: float, s0: float, s1: float, z0: float, z_top: float, ajar: bool = False):
        # Strictly inset >= 10mm from wall opening jambs & between header/jambs (0 SAT!)
        if axis == "A":
            g_trim.add_box_h(c_mid - 0.09, c_mid + 0.09, s0 + 0.010, s0 + 0.06, z0 + 0.010, z_top - 0.010, "GEM_Walnut")
            g_trim.add_box_h(c_mid - 0.09, c_mid + 0.09, s1 - 0.06, s1 - 0.010, z0 + 0.010, z_top - 0.010, "GEM_Walnut")
            g_trim.add_box_h(c_mid - 0.09, c_mid + 0.09, s0 + 0.070, s1 - 0.070, z_top - 0.06, z_top - 0.010, "GEM_Walnut")
            if ajar:
                g_trim.add_box_h(c_mid + 0.06, c_mid + 0.78, s0 + 0.070, s0 + 0.120, z0 + 0.012, z_top - 0.072, "GEM_CraftOak")
            else:
                g_trim.add_box_h(c_mid - 0.025, c_mid + 0.025, s0 + 0.070, s1 - 0.070, z0 + 0.012, z_top - 0.072, "GEM_CraftOak")
                g_trim.add_box_h(c_mid - 0.06, c_mid + 0.06, s1 - 0.18, s1 - 0.13, z0 + 0.94, z0 + 1.00, "GEM_Brass")
        else:
            g_trim.add_box_h(s0 + 0.010, s0 + 0.06, c_mid - 0.09, c_mid + 0.09, z0 + 0.010, z_top - 0.010, "GEM_Walnut")
            g_trim.add_box_h(s1 - 0.06, s1 - 0.010, c_mid - 0.09, c_mid + 0.09, z0 + 0.010, z_top - 0.010, "GEM_Walnut")
            g_trim.add_box_h(s0 + 0.070, s1 - 0.070, c_mid - 0.09, c_mid + 0.09, z_top - 0.06, z_top - 0.010, "GEM_Walnut")
            if ajar:
                g_trim.add_box_h(s0 + 0.070, s0 + 0.120, c_mid + 0.06, c_mid + 0.78, z0 + 0.012, z_top - 0.072, "GEM_CraftOak")
            else:
                g_trim.add_box_h(s0 + 0.070, s1 - 0.070, c_mid - 0.025, c_mid + 0.025, z0 + 0.012, z_top - 0.072, "GEM_CraftOak")
                g_trim.add_box_h(s1 - 0.18, s1 - 0.13, c_mid - 0.06, c_mid + 0.06, z0 + 0.94, z0 + 1.00, "GEM_Brass")

    # 1F Foyer-to-Living Room cased Craftsman archway (b=-10.20..-10.04) — tight 2mm top/bot seam -> 0 black hairline!
    add_wall_openings_h(g_int, "B", -10.20, -10.04, -3.04, 7.14, Z_F1 + 0.002, Z_F1_CL - 0.002,
                        openings=[(-2.10, 0.90, Z_F1 + 0.002, Z_F1 + 2.48), (3.80, 6.20, Z_F1 + 0.002, Z_F1 + 2.48)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_CraftOak")
    # 1F Foyer-to-Dining Hall cased double archway (b=+1.15..+1.31)
    add_wall_openings_h(g_int, "B", 1.15, 1.31, -3.04, 7.14, Z_F1 + 0.002, Z_F1_CL - 0.002,
                        openings=[(-1.60, 1.40, Z_F1 + 0.002, Z_F1 + 2.52)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_CraftOak")
    # 1F Dining Hall to Commercial Kitchen wall w/ swinging door & wide buffet pass-through window (b=+6.08..+6.24)
    add_wall_openings_h(g_int, "B", 6.08, 6.24, -4.58, 2.74, Z_F1 + 0.002, Z_F1_CL - 0.002,
                        openings=[(-3.60, -2.40, Z_F1 + 0.002, Z_F1 + 2.30), (-1.20, 1.80, Z_F1 + 1.02, Z_F1 + 2.15)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_CraftOak")
    add_framed_door_h("B", 6.16, -3.60, -2.40, Z_F1 + 0.002, Z_F1 + 2.30, ajar=True)
    # 1F Kitchen-to-Study Hall wall (b=+13.52..+13.68)
    add_wall_openings_h(g_int, "B", 13.52, 13.68, -4.58, 2.74, Z_F1 + 0.002, Z_F1_CL - 0.002,
                        openings=[(-1.20, -0.10, Z_F1 + 0.002, Z_F1 + 2.30)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    add_framed_door_h("B", 13.60, -1.20, -0.10, Z_F1 + 0.002, Z_F1 + 2.30, ajar=True)
    # 1F North Egress Stairwell enclosure & 1F Powder Room (b=+15.05..+18.14)
    add_wall_openings_h(g_int, "A", -2.38, -2.24, 15.10, 18.14, Z_F1 + 0.002, Z_F1_CL - 0.002,
                        openings=[(15.40, 16.45, Z_F1 + 0.002, Z_F1 + 2.26)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    add_framed_door_h("A", -2.31, 15.40, 16.45, Z_F1 + 0.002, Z_F1 + 2.26, ajar=False)
    # 1F East Service/Coat Wall along Main Stairwell East side (a=+3.66..+3.80, b=-7.60..-3.20)
    add_wall_openings_h(g_int, "A", 3.66, 3.80, -7.60, -3.20, Z_F1 + 0.002, Z_F1_CL - 0.002,
                        openings=[(-5.90, -4.70, Z_F1 + 0.002, Z_F1 + 2.35)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    # Dark Walnut Wainscoting & Coffered Ceiling Beams in 1F Foyer, Living Room & Dining Hall!
    for ba, bb in [(-9.95, -6.65), (-4.05, 1.05)]:
        g_trim.add_box_h(-3.04, -2.99, ba, bb, Z_F1 + 0.01, Z_F1 + 1.08, "GEM_Walnut")
    # Dining Hall South wall walnut chair-rail wainscoting (strictly clear of archway -1.60..+1.40!)
    g_trim.add_box_h(1.50, 9.85, 1.32, 1.37, Z_F1 + 0.01, Z_F1 + 1.02, "GEM_Walnut")
    g_trim.add_box_h(1.50, 9.85, 1.32, 1.40, Z_F1 + 1.03, Z_F1 + 1.07, "GEM_CraftOak")
    for b_bm in (-14.0, -12.4, -7.8, -3.0, 2.4, 4.8):
        a_b0 = -5.20 if (b_bm < -11.3 or b_bm > 1.2) else -3.00
        a_b1 =  8.50 if b_bm < -11.3 else (10.05 if b_bm > 1.2 else 7.10)
        g_trim.add_box_h(a_b0, a_b1, b_bm - 0.11, b_bm + 0.11, Z_F1_CL - 0.20, Z_F1_CL - 0.004, "GEM_Walnut")

    # --- G. 2ND FLOOR PARTITIONS (CENTRAL HALLWAY, 6 STUDENT BEDROOMS, STUDY ALCOVE, 2F BATH!) ---
    add_wall_openings_h(g_int, "A", 3.66, 3.80, -11.00, -3.20, Z_F2 + 0.002, Z_F2_CL - 0.002,
                        openings=[(-9.60, -8.55, Z_F2 + 0.002, Z_F2 + 2.24), (-5.80, -4.75, Z_F2 + 0.002, Z_F2 + 2.24)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    add_framed_door_h("A", 3.73, -9.60, -8.55, Z_F2 + 0.002, Z_F2 + 2.24, ajar=True)
    # 2F Brotherhood Bath entry frame (open cased doorway so int_09 camera has crystal-clear unobstructed view!)
    g_trim.add_box_h(3.64, 3.82, -5.79, -5.74, Z_F2 + 0.008, Z_F2 + 2.23, "GEM_Walnut")
    g_trim.add_box_h(3.64, 3.82, -4.81, -4.76, Z_F2 + 0.008, Z_F2 + 2.23, "GEM_Walnut")
    g_trim.add_box_h(3.64, 3.82, -5.73, -4.82, Z_F2 + 2.18, Z_F2 + 2.23, "GEM_Walnut")
    # South Wing 2F Bedroom Suite Wall
    add_wall_openings_h(g_int, "B", -11.16, -11.02, -3.02, 7.12, Z_F2 + 0.002, Z_F2_CL - 0.002,
                        openings=[(-1.80, -0.75, Z_F2 + 0.002, Z_F2 + 2.24), (2.20, 3.25, Z_F2 + 0.002, Z_F2 + 2.24)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    add_framed_door_h("B", -11.09, -1.80, -0.75, Z_F2 + 0.002, Z_F2 + 2.24, ajar=True)
    add_framed_door_h("B", -11.09,  2.20,  3.25, Z_F2 + 0.002, Z_F2 + 2.24, ajar=True)
    g_int.add_box_h(1.18, 1.32, -15.22, -11.18, Z_F2 + 0.002, Z_F2_CL - 0.002, "GEM_WallCream")
    # 2F Communal Bathroom South & North Walls (b=-7.62..-7.48 and b=-3.20..-3.06, a=+3.80..+7.14)
    g_int.add_box_h(3.81, 7.14, -7.62, -7.48, Z_F2 + 0.002, Z_F2_CL - 0.002, "GEM_WallCream")
    g_int.add_box_h(3.81, 7.14, -3.20, -3.06, Z_F2 + 0.002, Z_F2_CL - 0.002, "GEM_WallCream")
    # 2F North Wing Bedrooms
    add_wall_openings_h(g_int, "B", 1.18, 1.32, -3.02, 7.12, Z_F2 + 0.002, Z_F2_CL - 0.002,
                        openings=[(-1.40, 0.20, Z_F2 + 0.002, Z_F2 + 2.38), (3.80, 4.85, Z_F2 + 0.002, Z_F2 + 2.24)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    add_framed_door_h("B", 1.25, 3.80, 4.85, Z_F2 + 0.002, Z_F2 + 2.24, ajar=True)
    g_int.add_box_h(2.70, 2.84, 1.34, 6.05, Z_F2 + 0.002, Z_F2_CL - 0.002, "GEM_WallCream")
    # 2F North Brick Wing Central Corridor (a=-1.55..-0.15)
    add_wall_openings_h(g_int, "A", -1.68, -1.54, 6.08, 15.18, Z_F2 + 0.002, Z_F2_CL - 0.002,
                        openings=[(7.80, 8.80, Z_F2 + 0.002, Z_F2 + 2.24), (12.40, 13.40, Z_F2 + 0.002, Z_F2 + 2.24)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    add_framed_door_h("A", -1.61,  7.80,  8.80, Z_F2 + 0.002, Z_F2 + 2.24, ajar=True)
    add_framed_door_h("A", -1.61, 12.40, 13.40, Z_F2 + 0.002, Z_F2 + 2.24, ajar=False)
    add_wall_openings_h(g_int, "A", -0.14, 0.00, 6.08, 18.14, Z_F2 + 0.002, Z_F2_CL - 0.002,
                        openings=[(7.80, 8.80, Z_F2 + 0.002, Z_F2 + 2.24), (12.40, 13.40, Z_F2 + 0.002, Z_F2 + 2.24),
                                  (15.80, 16.80, Z_F2 + 0.002, Z_F2 + 2.24)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    for bd0, bd1 in [(7.80, 8.80), (12.40, 13.40), (15.80, 16.80)]:
        add_framed_door_h("A", -0.07, bd0, bd1, Z_F2 + 0.002, Z_F2 + 2.24, ajar=False)
    g_int.add_box_h(-4.58, -1.69, 10.60, 10.74, Z_F2 + 0.002, Z_F2_CL - 0.002, "GEM_WallCream")
    g_int.add_box_h( 0.01,  2.74, 10.60, 10.74, Z_F2 + 0.002, Z_F2_CL - 0.002, "GEM_WallCream")
    g_int.add_box_h( 0.01,  2.74, 14.80, 14.94, Z_F2 + 0.002, Z_F2_CL - 0.002, "GEM_WallCream")
    add_wall_openings_h(g_int, "A", -2.38, -2.24, 15.10, 18.14, Z_F2 + 0.002, Z_F2_CL - 0.002,
                        openings=[(15.40, 16.45, Z_F2 + 0.002, Z_F2 + 2.24)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    add_framed_door_h("A", -2.31, 15.40, 16.45, Z_F2 + 0.002, Z_F2 + 2.24, ajar=False)

    # --- H. 3RD FLOOR PARTITIONS (STRICTLY BELOW SLOPED ROOF ENVELOPE -> MATHEMATICAL ZERO POKETHROUGH!) ---
    # Low perimeter knee walls at a=-2.56..-2.42 and a=6.42..6.56 capped at Z=7.34 (strictly below roof slope z=7.41!)
    g_int.add_box_h(-2.56, -2.42, -11.18, 1.14, Z_F3 + 0.002, 7.34, "GEM_WallCream")
    g_int.add_box_h( 6.42,  6.56, -11.18, 1.14, Z_F3 + 0.002, 7.34, "GEM_WallCream")
    # Sloped-top gable wall helper for 3F B-walls spanning across the Center Gable Roof (z_roof(a) = 11.42 - 0.87037*|a-2.05|)
    def add_roof_clipped_bwall_h(b0: float, b1: float, a_lo: float, a_hi: float,
                                 openings: list[tuple[float, float, float, float]]):
        # Center full-height zone (a=+0.20..+3.90) where roof >= Z_F3_CL; sloped side triangles stay 12cm below roof!
        ac0, ac1 = max(a_lo, 0.20), min(a_hi, 3.90)
        if ac1 > ac0 + 0.02:
            add_wall_openings_h(g_int, "B", b0, b1, ac0, ac1, Z_F3 + 0.002, Z_F3_CL - 0.002,
                                openings=openings, mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
        # West sloped wing (a_lo..0.19) & East sloped wing (3.91..a_hi): stepped clean drywall spandrels strictly under roof!
        for seg_a0, seg_a1 in [(a_lo, min(a_hi, 0.19)), (max(a_lo, 3.91), a_hi)]:
            if seg_a1 <= seg_a0 + 0.02:
                continue
            z_at0 = min(Z_F3_CL - 0.002, 11.42 - 0.87037 * abs(seg_a0 - 2.05) - 0.14)
            z_at1 = min(Z_F3_CL - 0.002, 11.42 - 0.87037 * abs(seg_a1 - 2.05) - 0.14)
            # Build clean trapezoidal prism strictly below sloped roof!
            for bf, rev in [(b0, False), (b1, True)]:
                q0 = h_to_local(seg_a0, bf, Z_F3 + 0.002); q1 = h_to_local(seg_a1, bf, Z_F3 + 0.002)
                q2 = h_to_local(seg_a1, bf, max(Z_F3 + 0.30, z_at1)); q3 = h_to_local(seg_a0, bf, max(Z_F3 + 0.30, z_at0))
                if rev:
                    g_int.add_quad(q1, q0, q3, q2, "GEM_WallCream")
                else:
                    g_int.add_quad(q0, q1, q2, q3, "GEM_WallCream")
            # Close outer end & top sloped edge
            t0 = h_to_local(seg_a0, b0, max(Z_F3 + 0.30, z_at0)); t1 = h_to_local(seg_a1, b0, max(Z_F3 + 0.30, z_at1))
            t2 = h_to_local(seg_a1, b1, max(Z_F3 + 0.30, z_at1)); t3 = h_to_local(seg_a0, b1, max(Z_F3 + 0.30, z_at0))
            g_int.add_quad(t0, t1, t2, t3, "GEM_WallCream")

    # 3F South Clipped-Gable Suite wall & North Clipped-Gable Suite wall (standard framed doorways strictly under vaulted ceilings!)
    add_roof_clipped_bwall_h(-11.16, -11.02, -2.40, 6.40, openings=[(0.45, 1.55, Z_F3 + 0.002, Z_F3 + 2.08)])
    add_framed_door_h("B", -11.09, 0.45, 1.55, Z_F3 + 0.002, Z_F3 + 2.08, ajar=True)
    add_roof_clipped_bwall_h(  1.18,   1.32, -2.40, 6.40, openings=[(0.45, 1.75, Z_F3 + 0.002, Z_F3 + 2.08)])
    # Framed oak casing around 3F North Suite doorway (b=1.18..1.32)
    g_trim.add_box_h(0.46, 0.51, 1.16, 1.34, Z_F3 + 0.008, Z_F3 + 2.07, "GEM_Walnut")
    g_trim.add_box_h(1.69, 1.74, 1.16, 1.34, Z_F3 + 0.008, Z_F3 + 2.07, "GEM_Walnut")
    g_trim.add_box_h(0.52, 1.68, 1.16, 1.34, Z_F3 + 2.02, Z_F3 + 2.07, "GEM_Walnut")
    # 3F Shared Bath enclosure (West wall a=3.66..3.80 strictly under full-height ceiling; South/North walls sloped under East roof!)
    add_wall_openings_h(g_int, "A", 3.66, 3.80, -7.60, -3.20, Z_F3 + 0.002, Z_F3_CL - 0.002,
                        openings=[(-5.80, -4.80, Z_F3 + 0.002, Z_F3 + 2.18)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    add_framed_door_h("A", 3.73, -5.80, -4.80, Z_F3 + 0.002, Z_F3 + 2.18, ajar=False)
    add_roof_clipped_bwall_h(-7.62, -7.48, 3.81, 6.40, openings=[])
    add_roof_clipped_bwall_h(-3.20, -3.06, 3.81, 6.40, openings=[])
    # Trapezoidal attic bulkhead sealing North Brick Wing attic cavity above Z=8.56 ceiling (strictly beneath roof -> ZERO black void in int_10!)
    for bf, rev in [(6.08, False), (6.34, True)]:
        q0 = h_to_local(-4.56, bf, 8.56); q1 = h_to_local( 2.72, bf, 8.56)
        q2 = h_to_local( 0.66, bf, 10.08); q3 = h_to_local(-2.51, bf, 10.08)
        if rev:
            g_int.add_quad(q1, q0, q3, q2, "GEM_WallCream")
        else:
            g_int.add_quad(q0, q1, q2, q3, "GEM_WallCream")
    # 3F North Wing Ribbon-Window Suites divider (b=11.40, flush to Z=8.58 ceiling!) & Exposed Attic Collar-Tie Beams (strictly a=0.20..3.90!)
    add_wall_openings_h(g_int, "B", 11.40, 11.54, -4.58, 2.74, Z_F3 + 0.002, 8.558,
                        openings=[(-1.40, -0.20, Z_F3 + 0.002, Z_F3 + 1.56)],
                        mat_ext="GEM_WallCream", mat_int="GEM_WallCream", mat_jamb="GEM_Walnut")
    for b_rft in (-9.6, -6.2, -2.8, 0.2):
        g_trim.add_box_h(0.22, 3.88, b_rft - 0.09, b_rft + 0.09, Z_F3_CL - 0.18, Z_F3_CL - 0.012, "GEM_CraftOak")


# ==============================================================================
# 8. COMPLETE 3-STORY COOPERATIVE HOUSE FURNISHINGS (10+ DISTINCT SHOWPIECE ROOMS)
# ==============================================================================
def build_interior_furnishings(g_furn: MeshGroup, g_trim: MeshGroup, g_glass_int: MeshGroup):
    # ==========================================================================
    # 1. 1F GRAND CRAFTSMAN FOYER (a=-3.0..+1.0, b=-9.8..+1.0)
    # ==========================================================================
    g_furn.add_quad(
        h_to_local(-2.55, -7.20, Z_F1 + 0.012), h_to_local(0.45, -7.20, Z_F1 + 0.012),
        h_to_local( 0.45, -3.60, Z_F1 + 0.012), h_to_local(-2.55, -3.60, Z_F1 + 0.012),
        "GEM_Rug_Craftsman", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Oak foyer coat bench & framed Gemini Crest Banner on North Foyer wall (b=+1.10 facing -b South!)
    g_furn.add_box_h(-2.65, -2.10, -2.80, -0.80, Z_F1 + 0.42, Z_F1 + 0.48, "GEM_CraftOak")
    for lb in (-2.70, -0.90):
        g_furn.add_box_h(-2.62, -2.13, lb, lb + 0.08, Z_F1 + 0.01, Z_F1 + 0.410, "GEM_Walnut")
    # Framed Gemini Heritage Crest Plaque flush on solid North Foyer wall (b=+1.08..+1.14, facing South -b -> ZERO floating sign!)
    g_furn.add_box_h(1.90, 3.30, 1.08, 1.14, Z_F1 + 1.18, Z_F1 + 2.94, "GEM_Walnut")
    g_furn.add_quad(
        h_to_local(1.97, 1.068, Z_F1 + 1.26), h_to_local(3.23, 1.068, Z_F1 + 1.26),
        h_to_local(3.23, 1.068, Z_F1 + 2.86), h_to_local(1.97, 1.068, Z_F1 + 2.86),
        "GEM_Crest_Banner", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Craftsman oak foyer credenza beneath Crest Banner + brass lamp + foyer East coat bench
    add_dresser_h(g_furn, 1.80, 3.40, 0.56, 1.06, Z_F1, front="-B")
    g_furn.add_cyl_h(2.15, 0.80, Z_F1 + 0.985, Z_F1 + 1.02, 0.08, "GEM_Brass", 12)
    g_furn.add_cyl_h(2.15, 0.80, Z_F1 + 1.025, Z_F1 + 1.32, 0.016, "GEM_Brass", 10)
    g_furn.add_cyl_h(2.15, 0.80, Z_F1 + 1.26, Z_F1 + 1.42, 0.13, "GEM_FabricGold", 14)
    add_dresser_h(g_furn, 6.50, 7.10, -2.10, 0.20, Z_F1, front="-A")
    add_potted_plant_h(g_furn, -2.40, -8.80, Z_F1, height=1.35, seed=60)
    add_potted_plant_h(g_furn, -2.40,  0.40, Z_F1, height=1.30, seed=61)
    add_craftsman_chandelier_h(g_trim, -1.00, -5.35, Z_F1_CL)

    # ==========================================================================
    # 2. 1F FORMAL CHAPTER LIVING / GREAT ROOM (b=-15.20..-10.25, a=-5.30..+8.50)
    # ==========================================================================
    # True 3D Recessed Craftsman Brick Hearth Fireplace (left/right brick piers + header around recessed firebox cavity!)
    g_furn.add_box_h(0.90, 3.80, -11.30, -10.22, Z_F1 + 0.006, Z_F1 + 0.16, "GEM_Limestone")   # raised stone hearth slab
    g_furn.add_box_h(1.10, 1.72, -10.96, -10.22, Z_F1 + 0.168, Z_F1 + 1.52, "GEM_HearthBrick") # left brick pier
    g_furn.add_box_h(2.98, 3.60, -10.96, -10.22, Z_F1 + 0.168, Z_F1 + 1.52, "GEM_HearthBrick") # right brick pier
    g_furn.add_box_h(1.73, 2.97, -10.96, -10.22, Z_F1 + 1.06,  Z_F1 + 1.52, "GEM_HearthBrick") # brick arch header
    g_furn.add_box_h(1.73, 2.97, -10.42, -10.22, Z_F1 + 0.168, Z_F1 + 1.05, "GEM_Charcoal")    # recessed dark firebrick back wall
    g_furn.add_box_h(1.73, 2.97, -10.94, -10.43, Z_F1 + 0.168, Z_F1 + 0.21, "GEM_Charcoal")    # firebox floor
    # Wrought-iron fire grate, stacked crossed charred firewood logs, glowing embers & 3-panel iron hearth screen!
    for ga in (1.92, 2.18, 2.44, 2.70):
        g_furn.add_box_h(ga, ga + 0.04, -10.86, -10.50, Z_F1 + 0.22, Z_F1 + 0.30, "GEM_Charcoal")
    g_furn.add_box_h(1.94, 2.76, -10.80, -10.56, Z_F1 + 0.308, Z_F1 + 0.40, "GEM_FireGlow")    # glowing ember bed
    g_furn.add_box_h(1.92, 2.78, -10.76, -10.64, Z_F1 + 0.408, Z_F1 + 0.52, "GEM_Walnut")      # horizontal charred log
    g_furn.add_box_h(2.12, 2.58, -10.84, -10.54, Z_F1 + 0.528, Z_F1 + 0.62, "GEM_Walnut")      # crossed upper log
    # Wrought-iron fireplace hearth screen frame & vertical iron bars in front of firebox opening (b=-11.02)
    g_furn.add_box_h(1.66, 3.04, -11.04, -11.00, Z_F1 + 0.96, Z_F1 + 1.00, "GEM_Charcoal")
    g_furn.add_box_h(1.66, 3.04, -11.04, -11.00, Z_F1 + 0.17, Z_F1 + 0.21, "GEM_Charcoal")
    for s_i in range(11):
        sa = 1.68 + s_i * 0.134
        g_furn.add_box_h(sa - 0.012, sa + 0.012, -11.035, -11.005, Z_F1 + 0.215, Z_F1 + 0.955, "GEM_Charcoal")
    # Stepped dark-walnut Craftsman mantel shelf + supporting corbels + detailed Craftsman mantel clock & chalice trophies!
    g_furn.add_box_h(1.00, 3.70, -11.10, -10.22, Z_F1 + 1.528, Z_F1 + 1.66, "GEM_Walnut")
    for ca in (1.28, 3.26):
        g_furn.add_box_h(ca, ca + 0.16, -11.08, -10.97, Z_F1 + 1.32, Z_F1 + 1.52, "GEM_Walnut")
    # Detailed Craftsman mantel clock (stepped base, walnut housing, brass bezel, cream dial & hands!)
    g_furn.add_box_h(2.14, 2.56, -10.98, -10.74, Z_F1 + 1.670, Z_F1 + 1.71, "GEM_Walnut")
    g_furn.add_box_h(2.18, 2.52, -10.96, -10.76, Z_F1 + 1.718, Z_F1 + 1.94, "GEM_Walnut")
    g_furn.add_box_h(2.22, 2.48, -10.96, -10.76, Z_F1 + 1.948, Z_F1 + 1.99, "GEM_Walnut")
    g_furn.add_box_h(2.26, 2.44, -10.985, -10.968, Z_F1 + 1.76, Z_F1 + 1.92, "GEM_Brass")
    g_furn.add_box_h(2.28, 2.42, -10.996, -10.988, Z_F1 + 1.78, Z_F1 + 1.90, "GEM_LinenWhite")
    g_furn.add_box_h(2.345, 2.358, -11.004, -10.999, Z_F1 + 1.84, Z_F1 + 1.89, "GEM_Charcoal")
    g_furn.add_box_h(2.348, 2.405, -11.004, -10.999, Z_F1 + 1.835, Z_F1 + 1.848, "GEM_Charcoal")
    # Twin tiered brass chalice trophy cups (walnut plinth + slender stem + flared brass bowl + handles!)
    for ta in (1.36, 3.34):
        g_furn.add_box_h(ta - 0.08, ta + 0.08, -10.94, -10.78, Z_F1 + 1.670, Z_F1 + 1.74, "GEM_Walnut")
        g_furn.add_cyl_h(ta, -10.86, Z_F1 + 1.748, Z_F1 + 1.84, 0.022, "GEM_Brass", 12)
        g_furn.add_cyl_h(ta, -10.86, Z_F1 + 1.848, Z_F1 + 1.98, 0.072, "GEM_Brass", 14)
        g_furn.add_box_h(ta - 0.11, ta - 0.076, -10.875, -10.845, Z_F1 + 1.88, Z_F1 + 1.96, "GEM_Brass")
        g_furn.add_box_h(ta + 0.076, ta + 0.11, -10.875, -10.845, Z_F1 + 1.88, Z_F1 + 1.96, "GEM_Brass")
    # Framed Gemini Crest over Fireplace Mantel (facing South -b into Living Room!)
    g_furn.add_box_h(1.72, 2.98, -10.30, -10.22, Z_F1 + 1.92, Z_F1 + 3.28, "GEM_Walnut")
    g_furn.add_quad(
        h_to_local(1.79, -10.312, Z_F1 + 1.99), h_to_local(2.91, -10.312, Z_F1 + 1.99),
        h_to_local(2.91, -10.312, Z_F1 + 3.21), h_to_local(1.79, -10.312, Z_F1 + 3.21),
        "GEM_Crest_Banner", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Woven Craftsman Area Rug & Chapter Seating Group in front of Fireplace
    g_furn.add_quad(
        h_to_local(-0.40, -14.85, Z_F1 + 0.012), h_to_local(5.10, -14.85, Z_F1 + 0.012),
        h_to_local( 5.10, -11.45, Z_F1 + 0.012), h_to_local(-0.40, -11.45, Z_F1 + 0.012),
        "GEM_Rug_Craftsman", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_sofa_h(g_furn, 2.35, -14.35, Z_F1 + 0.014, "+B", 2.35, "GEM_LeatherCognac", "GEM_FabricGold")
    add_sofa_h(g_furn, 0.15, -12.95, Z_F1 + 0.014, "+A", 2.15, "GEM_FabricGreen", "GEM_FabricGold")
    add_sofa_h(g_furn, 4.55, -12.95, Z_F1 + 0.014, "-A", 2.15, "GEM_FabricStone", "GEM_FabricGreen")
    # Oak Coffee Table w/ stacked books
    g_furn.add_box_h(1.65, 3.05, -13.30, -12.50, Z_F1 + 0.40, Z_F1 + 0.46, "GEM_Walnut")
    for la in (1.74, 2.92):
        for lb in (-13.22, -12.62):
            g_furn.add_box_h(la, la + 0.06, lb, lb + 0.06, Z_F1 + 0.016, Z_F1 + 0.390, "GEM_Walnut")
    g_furn.add_box_h(1.90, 2.28, -13.05, -12.75, Z_F1 + 0.470, Z_F1 + 0.50, "GEM_BookGold")
    g_furn.add_box_h(1.94, 2.24, -13.02, -12.78, Z_F1 + 0.510, Z_F1 + 0.538, "GEM_BookBlue")
    # Detailed Craftsman Upright Piano in SW Living Room (stepped keyboard bed, white+black keys, sheet music & bench!)
    g_furn.add_box_h(-4.42, -3.92, -14.12, -12.54, Z_F1 + 0.01, Z_F1 + 1.28, "GEM_Walnut")
    g_furn.add_box_h(-3.91, -3.60, -14.10, -12.56, Z_F1 + 0.66, Z_F1 + 0.76, "GEM_Walnut")
    g_furn.add_box_h(-3.88, -3.62, -14.02, -12.64, Z_F1 + 0.768, Z_F1 + 0.80, "GEM_LinenWhite")
    for bk in range(10):
        yb = -13.94 + bk * 0.13
        g_furn.add_box_h(-3.88, -3.72, yb, yb + 0.045, Z_F1 + 0.805, Z_F1 + 0.825, "GEM_Charcoal")
    g_furn.add_box_h(-3.90, -3.86, -13.65, -13.00, Z_F1 + 0.88, Z_F1 + 1.14, "GEM_LinenWhite")  # sheet music
    g_furn.add_box_h(-3.26, -2.82, -13.80, -12.88, Z_F1 + 0.46, Z_F1 + 0.52, "GEM_Walnut")      # piano bench
    for lb in (-13.74, -12.98):
        g_furn.add_box_h(-3.22, -2.86, lb, lb + 0.05, Z_F1 + 0.01, Z_F1 + 0.450, "GEM_Walnut")
    # Open-Front Craftsman Walnut Trophy & Bookcase on East Living Wall (strictly open toward -A -> displays trophies & books!)
    g_furn.add_box_h(7.04, 7.16, -11.98, -10.32, Z_F1 + 0.01, Z_F1 + 2.16, "GEM_Walnut")   # solid back panel
    g_furn.add_box_h(6.60, 7.03, -11.98, -11.90, Z_F1 + 0.01, Z_F1 + 2.16, "GEM_Walnut")   # south cheek
    g_furn.add_box_h(6.60, 7.03, -10.40, -10.32, Z_F1 + 0.01, Z_F1 + 2.16, "GEM_Walnut")   # north cheek
    g_furn.add_box_h(6.58, 7.16, -12.00, -10.30, Z_F1 + 2.168, Z_F1 + 2.24, "GEM_Walnut")  # crown cap
    g_furn.add_box_h(6.62, 7.02, -11.89, -10.41, Z_F1 + 0.01, Z_F1 + 0.54, "GEM_Walnut")   # closed lower cabinet base
    for zt in (0.56, 1.02, 1.48, 1.90):
        g_furn.add_box_h(6.62, 7.02, -11.89, -10.41, Z_F1 + zt, Z_F1 + zt + 0.032, "GEM_CraftOak")
        if zt in (0.56, 1.48):
            for tb in (-11.62, -11.15, -10.68):
                g_furn.add_cyl_h(6.82, tb, Z_F1 + zt + 0.040, Z_F1 + zt + 0.28, 0.062, "GEM_Brass", 12)
        else:
            for bi, bm_c in enumerate(["GEM_BookRed", "GEM_BookBlue", "GEM_BookGold", "GEM_FabricGreen", "GEM_BookRed"]):
                g_furn.add_box_h(6.70, 6.96, -11.80 + bi * 0.26, -11.58 + bi * 0.26, Z_F1 + zt + 0.040, Z_F1 + zt + 0.28, bm_c)
    add_craftsman_chandelier_h(g_trim, 2.35, -12.95, Z_F1_CL)
    add_craftsman_chandelier_h(g_trim, -2.50, -12.95, Z_F1_CL)

    # ==========================================================================
    # 3. 1F SOUTH SUNROOM & GAME LOUNGE (b=-18.28..-15.58, a=-5.30..+8.58)
    # ==========================================================================
    # Full-Size Craftsman Oak & Green-Felt Billiards Table w/ Raised Cushion Rails, 6 Pockets, 10-Ball Rack & Cues!
    g_furn.add_box_h(-2.55, 0.35, -17.62, -16.22, Z_F1 + 0.66, Z_F1 + 0.79, "GEM_Walnut")
    g_furn.add_box_h(-2.38, 0.18, -17.45, -16.39, Z_F1 + 0.798, Z_F1 + 0.835, "GEM_PoolFelt")
    # 4 raised walnut perimeter cushion rails framing the recessed green felt bed
    g_furn.add_box_h(-2.55, 0.35, -17.62, -17.46, Z_F1 + 0.798, Z_F1 + 0.875, "GEM_Walnut")
    g_furn.add_box_h(-2.55, 0.35, -16.38, -16.22, Z_F1 + 0.798, Z_F1 + 0.875, "GEM_Walnut")
    g_furn.add_box_h(-2.55, -2.39, -17.45, -16.39, Z_F1 + 0.798, Z_F1 + 0.875, "GEM_Walnut")
    g_furn.add_box_h( 0.19,  0.35, -17.45, -16.39, Z_F1 + 0.798, Z_F1 + 0.875, "GEM_Walnut")
    # 6 dark recessed corner & side pockets
    for pka in (-2.44, -1.10, 0.24):
        for pkb in (-17.50, -16.34):
            g_furn.add_cyl_h(pka, pkb, Z_F1 + 0.838, Z_F1 + 0.885, 0.062, "GEM_Charcoal", 12)
    for pa in (-2.42, 0.14):
        for pb in (-17.52, -16.40):
            g_furn.add_box_h(pa, pa + 0.12, pb, pb + 0.12, Z_F1 + 0.01, Z_F1 + 0.650, "GEM_Walnut")
    # Cue ball + 10-ball triangular rack of colored billiard balls + 2 tapered maple pool cues on rails!
    g_furn.add_rounded_cushion_h(-1.68, -1.61, -16.96, -16.89, Z_F1 + 0.842, Z_F1 + 0.910, "GEM_LinenWhite", bevel=0.032)
    rack_balls = [
        (-0.55, -16.92, "GEM_BookGold"),
        (-0.47, -16.88, "GEM_BookRed"),  (-0.47, -16.96, "GEM_BookBlue"),
        (-0.39, -16.84, "GEM_BookBlue"), (-0.39, -16.92, "GEM_Charcoal"), (-0.39, -17.00, "GEM_BookRed"),
        (-0.31, -16.80, "GEM_BookGold"), (-0.31, -16.88, "GEM_BookRed"),  (-0.31, -16.96, "GEM_BookGold"), (-0.31, -17.04, "GEM_BookBlue"),
    ]
    for (ba, bb, bcol) in rack_balls:
        g_furn.add_rounded_cushion_h(ba - 0.032, ba + 0.032, bb - 0.032, bb + 0.032, Z_F1 + 0.842, Z_F1 + 0.906, bcol, bevel=0.030)
    # 2 maple pool cue sticks resting along side rails
    g_furn.add_box_h(-2.20, -0.80, -17.55, -17.52, Z_F1 + 0.882, Z_F1 + 0.908, "GEM_LightMaple")
    g_furn.add_box_h(-1.90, -0.50, -16.32, -16.29, Z_F1 + 0.882, Z_F1 + 0.908, "GEM_LightMaple")
    # Overhead billiards green-shaded brass bar pendant
    g_trim.add_box_h(-2.15, -0.05, -16.95, -16.89, Z_F1_CL - 0.85, Z_F1_CL - 0.80, "GEM_Brass")
    for la in (-1.85, -1.10, -0.35):
        g_trim.add_cyl_h(la, -16.92, Z_F1_CL - 1.06, Z_F1_CL - 0.86, 0.16, "GEM_FabricGreen", 14)
        g_trim.add_cyl_h(la, -16.92, Z_F1_CL - 1.08, Z_F1_CL - 1.065, 0.11, "GEM_LEDWarm", 12)
    # East Sunroom Media Lounge: Sofa + Wall-Mounted Big-Screen TV ("PURDUE 78 - INDIANA 62")!
    add_sofa_h(g_furn, 3.60, -17.55, Z_F1 + 0.01, "+B", 2.25, "GEM_FabricNavy", "GEM_FabricGold")
    g_furn.add_box_h(2.55, 4.65, -15.65, -15.58, Z_F1 + 1.18, Z_F1 + 2.38, "GEM_Charcoal")
    g_furn.add_quad(
        h_to_local(2.62, -15.662, Z_F1 + 1.24), h_to_local(4.58, -15.662, Z_F1 + 1.24),
        h_to_local(4.58, -15.662, Z_F1 + 2.32), h_to_local(2.62, -15.662, Z_F1 + 2.32),
        "GEM_TV_Game", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_potted_plant_h(g_furn, -4.60, -17.60, Z_F1, height=1.28, seed=64)
    add_potted_plant_h(g_furn,  5.60, -17.60, Z_F1, height=1.22, seed=65)

    # ==========================================================================
    # 4. 1F GRAND CO-OP DINING HALL (b=+1.32..+6.05, a=-5.30..+10.12)
    # ==========================================================================
    # Three long communal oak banquet tables seating 36+ brothers, set with forest-green runners, plates & water pitchers!
    for (ta0, ta1, tb0, tb1) in [(-4.20, -0.60, 2.75, 4.15), (0.50, 4.30, 2.75, 4.15), (5.40, 8.95, 2.75, 4.15)]:
        g_furn.add_box_h(ta0, ta1, tb0, tb1, Z_F1 + 0.72, Z_F1 + 0.775, "GEM_CraftOak")
        g_furn.add_box_h(ta0 + 0.18, ta1 - 0.18, 3.28, 3.62, Z_F1 + 0.782, Z_F1 + 0.790, "GEM_FabricGreen")
        for la in (ta0 + 0.35, ta1 - 0.45):
            g_furn.add_box_h(la, la + 0.12, tb0 + 0.22, tb1 - 0.22, Z_F1 + 0.01, Z_F1 + 0.710, "GEM_Walnut")
        # Ceramic plates & water pitchers along each banquet table
        n_ch = 4
        for k in range(n_ch):
            ca = ta0 + (k + 0.5) * (ta1 - ta0) / n_ch
            add_curved_chair_h(g_furn, ca, tb0 - 0.38, Z_F1, yaw_h=0.0, mat_seat="GEM_CraftOak", is_swivel=False)
            add_curved_chair_h(g_furn, ca, tb1 + 0.38, Z_F1, yaw_h=math.pi, mat_seat="GEM_CraftOak", is_swivel=False)
            g_furn.add_cyl_h(ca, tb0 + 0.24, Z_F1 + 0.782, Z_F1 + 0.802, 0.125, "GEM_Porcelain", 14)
            g_furn.add_cyl_h(ca, tb1 - 0.24, Z_F1 + 0.782, Z_F1 + 0.802, 0.125, "GEM_Porcelain", 14)
        g_furn.add_cyl_h(0.5 * (ta0 + ta1), 3.45, Z_F1 + 0.798, Z_F1 + 1.04, 0.075, "GEM_Steel", 14)
    # Articulated Oak Buffet Serving Counter beneath kitchen pass-through window (recessed toe-kick, 6 oak cabinet doors & brass pulls!)
    g_furn.add_box_h(-1.32, 1.92, 5.52, 6.04, Z_F1 + 0.01, Z_F1 + 0.10, "GEM_Charcoal")        # recessed dark toe-kick
    g_furn.add_box_h(-1.35, 1.95, 5.45, 6.04, Z_F1 + 0.108, Z_F1 + 0.90, "GEM_Walnut")
    for k in range(6):
        da0 = -1.28 + k * 0.53
        g_furn.add_box_h(da0, da0 + 0.47, 5.424, 5.444, Z_F1 + 0.16, Z_F1 + 0.84, "GEM_CraftOak")
        px = da0 + (0.40 if k % 2 == 0 else 0.07)
        g_furn.add_box_h(px - 0.012, px + 0.012, 5.398, 5.418, Z_F1 + 0.62, Z_F1 + 0.74, "GEM_Brass")
    g_furn.add_box_h(-1.38, 1.98, 5.42, 6.05, Z_F1 + 0.908, Z_F1 + 0.96, "GEM_QuartzWhite")
    # Framed Gemini Class Composite Boards lining Dining Hall South wall (b=+1.34 facing +b North!)
    for ca0, ca1 in [(2.10, 4.30), (5.20, 7.40)]:
        g_furn.add_box_h(ca0, ca1, 1.38, 1.44, Z_F1 + 1.22, Z_F1 + 2.72, "GEM_Walnut")
        g_furn.add_quad(
            h_to_local(ca1 - 0.07, 1.452, Z_F1 + 1.29), h_to_local(ca0 + 0.07, 1.452, Z_F1 + 1.29),
            h_to_local(ca0 + 0.07, 1.452, Z_F1 + 2.65), h_to_local(ca1 - 0.07, 1.452, Z_F1 + 2.65),
            "GEM_Composite_Wall", [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    for da in (-2.40, 2.40, 7.15):
        add_craftsman_chandelier_h(g_trim, da, 3.45, Z_F1_CL)

    # ==========================================================================
    # 5. 1F COMMERCIAL CO-OP KITCHEN & PANTRY (b=+6.26..+13.50, a=-4.58..+2.74)
    # ==========================================================================
    # 6-Burner Commercial Stainless Steel Range & Exhaust Hood cleanly centered between East windows (b=+8.55..+11.05)!
    g_furn.add_box_h(1.75, 2.70, 8.60, 11.00, Z_F1 + 0.01, Z_F1 + 0.92, "GEM_Steel")
    g_furn.add_box_h(1.72, 2.68, 8.65, 10.95, Z_F1 + 0.928, Z_F1 + 0.97, "GEM_Charcoal")  # cast-iron grate top
    # Oven handles & control knobs along front (-A) face of range
    for ob0, ob1 in [(8.78, 9.66), (9.94, 10.82)]:
        g_furn.add_box_h(1.68, 1.73, ob0, ob1, Z_F1 + 0.68, Z_F1 + 0.72, "GEM_Charcoal")
    for kn in range(6):
        g_furn.add_cyl_h(1.72, 8.85 + kn * 0.38, Z_F1 + 0.80, Z_F1 + 0.86, 0.026, "GEM_Charcoal", 10)
    for rb in (8.95, 9.55, 10.15, 10.65):
        for ra in (1.98, 2.42):
            g_furn.add_cyl_h(ra, rb, Z_F1 + 0.975, Z_F1 + 1.00, 0.11, "GEM_Charcoal", 12)
    # Stainless wall backsplash, utensil rail w/ hanging ladles/spatulas & commercial exhaust hood (0 window overlap!)
    g_furn.add_box_h(2.70, 2.74, 8.55, 11.05, Z_F1 + 0.98, Z_F1 + 2.00, "GEM_Steel")
    g_furn.add_box_h(2.64, 2.68, 8.85, 10.75, Z_F1 + 1.64, Z_F1 + 1.67, "GEM_Charcoal")        # backsplash utensil rail
    for ub in (9.15, 9.55, 9.95, 10.35):
        g_furn.add_box_h(2.65, 2.67, ub - 0.012, ub + 0.012, Z_F1 + 1.38, Z_F1 + 1.63, "GEM_Steel")
        g_furn.add_box_h(2.645, 2.675, ub - 0.042, ub + 0.042, Z_F1 + 1.28, Z_F1 + 1.375, "GEM_Steel")
    g_furn.add_box_h(1.62, 2.72, 8.45, 11.15, Z_F1 + 2.02, Z_F1 + 2.55, "GEM_Steel")
    g_furn.add_box_h(1.90, 2.65, 9.45, 10.15, Z_F1 + 2.558, Z_F1_CL - 0.006, "GEM_Steel")
    # Double-Door Commercial Stainless Refrigerators along North Kitchen Wall (b=+12.55..+13.48, a=-4.45..-1.65)
    for rx0, rx1 in [(-4.45, -3.12), (-3.02, -1.68)]:
        g_furn.add_box_h(rx0, rx1, 12.55, 13.48, Z_F1 + 0.01, Z_F1 + 2.15, "GEM_Steel")
        g_furn.add_box_h(rx0 + 0.56, rx0 + 0.62, 12.48, 12.53, Z_F1 + 1.05, Z_F1 + 1.65, "GEM_Charcoal")
        g_furn.add_box_h(rx0 + 0.72, rx0 + 0.78, 12.48, 12.53, Z_F1 + 1.05, Z_F1 + 1.65, "GEM_Charcoal")
    # Central Stainless Steel Prep Island w/ under-shelf, cutting board, stockpots (clear of legs!) & detailed utensil crock!
    g_furn.add_box_h(-1.80, -0.20, 8.20, 11.60, Z_F1 + 0.88, Z_F1 + 0.94, "GEM_Steel")
    g_furn.add_box_h(-1.74, -0.26, 8.26, 11.54, Z_F1 + 0.24, Z_F1 + 0.28, "GEM_Steel")
    for la in (-1.75, -0.30):
        for lb in (8.25, 11.48):
            g_furn.add_cyl_h(la, lb, Z_F1 + 0.01, Z_F1 + 0.875, 0.028, "GEM_Steel", 10)
    g_furn.add_box_h(-1.45, -0.85, 9.20, 9.85, Z_F1 + 0.948, Z_F1 + 0.985, "GEM_LightMaple")  # butcher block
    g_furn.add_cyl_h(-0.75, 10.65, Z_F1 + 0.948, Z_F1 + 1.16, 0.16, "GEM_Steel", 16)          # commercial stockpot
    # Ceramic chef's utensil crock w/ wooden spoon & steel whisk handles (replaces plain beige cube!)
    g_furn.add_cyl_h(-1.32, 10.55, Z_F1 + 0.948, Z_F1 + 1.12, 0.085, "GEM_Porcelain", 14)
    for k, (ua, ub, um) in enumerate([(-1.35, 10.52, "GEM_Walnut"), (-1.29, 10.58, "GEM_CraftOak"), (-1.34, 10.58, "GEM_Steel"), (-1.29, 10.52, "GEM_Charcoal")]):
        g_furn.add_cyl_h(ua, ub, Z_F1 + 1.125, Z_F1 + 1.26 + 0.02 * (k % 2), 0.012, um, 8)
    # Lower-shelf stainless stockpot centered cleanly at (-1.00, 9.95) — >1.5 m clear of ALL 4 island legs!
    g_furn.add_cyl_h(-1.00, 9.95, Z_F1 + 0.288, Z_F1 + 0.56, 0.18, "GEM_Steel", 16)
    # Triple-Basin Commercial Dish Sink & Wire Metro Storage Racks along West Kitchen Wall (a=-4.55..-3.75)
    g_furn.add_box_h(-4.55, -3.75, 7.60, 10.40, Z_F1 + 0.84, Z_F1 + 0.92, "GEM_Steel")
    for lb in (7.65, 10.30):
        g_furn.add_cyl_h(-3.82, lb, Z_F1 + 0.01, Z_F1 + 0.835, 0.025, "GEM_Steel", 10)
    g_furn.add_cyl_h(-4.40, 9.00, Z_F1 + 0.925, Z_F1 + 1.38, 0.018, "GEM_Steel", 10)  # pre-rinse sprayer riser
    # Wall-Mounted Co-op Weekly Cook & Chore Roster Board on North Kitchen Wall (a=+0.20..+2.35, b=+13.45 facing -b!)
    g_furn.add_box_h(0.20, 2.35, 13.44, 13.50, Z_F1 + 1.18, Z_F1 + 2.52, "GEM_Walnut")
    g_furn.add_quad(
        h_to_local(0.26, 13.428, Z_F1 + 1.24), h_to_local(2.29, 13.428, Z_F1 + 1.24),
        h_to_local(2.29, 13.428, Z_F1 + 2.46), h_to_local(0.26, 13.428, Z_F1 + 2.46),
        "GEM_Chore_Roster", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    for kb in (8.5, 11.5):
        g_trim.add_box_h(-1.60, -0.20, kb - 0.30, kb + 0.30, Z_F1_CL - 0.04, Z_F1_CL - 0.008, "GEM_LEDNeutral")

    # ==========================================================================
    # 6. 1F ACADEMIC STUDY / COMPUTER ROOM (b=+13.70..+18.12, a=-2.20..+2.74)
    # ==========================================================================
    g_furn.add_quad(
        h_to_local(-1.35, 14.30, Z_F1 + 0.012), h_to_local(1.15, 14.30, Z_F1 + 0.012),
        h_to_local( 1.15, 17.50, Z_F1 + 0.012), h_to_local(-1.35, 17.50, Z_F1 + 0.012),
        "GEM_Rug_Craftsman", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_student_desk_h(g_furn, 2.20, 15.10, Z_F1, "-A", mat_chair="GEM_FabricGreen", has_monitor=True)
    add_student_desk_h(g_furn, 2.20, 16.95, Z_F1, "-A", mat_chair="GEM_FabricNavy",  has_monitor=True)
    # Dry-erase Gemini Study Whiteboard + marker tray on South Study Room wall (b=+13.72 facing +b North!)
    g_furn.add_box_h(-0.05, 2.15, 13.70, 13.76, Z_F1 + 1.05, Z_F1 + 2.42, "GEM_Steel")
    g_furn.add_box_h( 0.15, 1.95, 13.77, 13.86, Z_F1 + 1.01, Z_F1 + 1.04, "GEM_Steel")  # marker tray
    g_furn.add_quad(
        h_to_local(2.09, 13.772, Z_F1 + 1.11), h_to_local(0.01, 13.772, Z_F1 + 1.11),
        h_to_local(0.01, 13.772, Z_F1 + 2.36), h_to_local(2.09, 13.772, Z_F1 + 2.36),
        "GEM_Study_WB", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Open-Front Oak Bookcase stocked with engineering textbooks along West Study Wall (a=-2.22..-1.84, b=+16.6..+18.0)
    g_furn.add_box_h(-2.22, -2.14, 16.60, 18.02, Z_F1 + 0.01, Z_F1 + 2.12, "GEM_Walnut")
    g_furn.add_box_h(-2.13, -1.84, 16.60, 16.66, Z_F1 + 0.01, Z_F1 + 2.12, "GEM_Walnut")
    g_furn.add_box_h(-2.13, -1.84, 17.96, 18.02, Z_F1 + 0.01, Z_F1 + 2.12, "GEM_Walnut")
    for zs in (0.45, 0.90, 1.35, 1.80):
        g_furn.add_box_h(-2.13, -1.86, 16.67, 17.95, Z_F1 + zs, Z_F1 + zs + 0.03, "GEM_CraftOak")
        for bi, bc_m in enumerate(["GEM_BookRed", "GEM_BookBlue", "GEM_BookGold", "GEM_FabricGreen"]):
            g_furn.add_box_h(-2.10, -1.90, 16.74 + bi * 0.29, 16.96 + bi * 0.29, Z_F1 + zs + 0.040, Z_F1 + zs + 0.28, bc_m)
    g_trim.add_box_h(-0.50, 1.20, 15.60, 16.20, Z_F1_CL - 0.04, Z_F1_CL - 0.008, "GEM_LEDNeutral")

    # ==========================================================================
    # 7. 2ND FLOOR FURNISHED BROTHERHOOD BEDROOMS, FRONT STUDY ALCOVE & 2F BATH
    # ==========================================================================
    # A. 2F Front Study / Library Alcove (overlooking Littleton St above front porch: a=-3.0..+0.9, b=-10.8..-3.4)
    g_furn.add_box_h(-2.10, -0.70, -7.20, -4.40, Z_F2 + 0.72, Z_F2 + 0.77, "GEM_CraftOak")
    for lb in (-6.90, -4.75):
        g_furn.add_box_h(-1.90, -0.90, lb, lb + 0.12, Z_F2 + 0.01, Z_F2 + 0.710, "GEM_Walnut")
    # Open textbooks, brass library lamp & glowing CAD laptop w/ keyboard on 2F Study Table!
    g_furn.add_box_h(-1.72, -1.30, -6.55, -6.22, Z_F2 + 0.778, Z_F2 + 0.810, "GEM_BookBlue")
    g_furn.add_box_h(-1.68, -1.34, -6.52, -6.25, Z_F2 + 0.818, Z_F2 + 0.845, "GEM_BookGold")
    g_furn.add_box_h(-1.62, -1.24, -5.45, -5.05, Z_F2 + 0.778, Z_F2 + 0.796, "GEM_Steel")      # aluminum laptop chassis
    g_furn.add_box_h(-1.54, -1.34, -5.41, -5.09, Z_F2 + 0.800, Z_F2 + 0.806, "GEM_Charcoal")   # dark keyboard keybed
    g_furn.add_box_h(-1.62, -1.59, -5.45, -5.05, Z_F2 + 0.802, Z_F2 + 1.05, "GEM_Charcoal")    # screen lid
    g_furn.add_quad(
        h_to_local(-1.580, -5.42, Z_F2 + 0.82), h_to_local(-1.580, -5.08, Z_F2 + 0.82),
        h_to_local(-1.580, -5.08, Z_F2 + 1.03), h_to_local(-1.580, -5.42, Z_F2 + 1.03),
        "GEM_Monitor_CAD", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    g_furn.add_cyl_h(-1.40, -5.85, Z_F2 + 0.778, Z_F2 + 0.810, 0.075, "GEM_Brass", 12)
    g_furn.add_cyl_h(-1.40, -5.85, Z_F2 + 0.816, Z_F2 + 1.12, 0.014, "GEM_Brass", 10)
    g_furn.add_cyl_h(-1.40, -5.85, Z_F2 + 1.06, Z_F2 + 1.20, 0.11, "GEM_FabricGreen", 14)
    for cb in (-6.50, -5.10):
        add_curved_chair_h(g_furn, -2.52, cb, Z_F2, yaw_h=math.pi / 2, mat_seat="GEM_FabricGreen", is_swivel=True)
        add_curved_chair_h(g_furn, -0.28, cb, Z_F2, yaw_h=-math.pi / 2, mat_seat="GEM_FabricGreen", is_swivel=True)
    # 2F North Hallway lounge nook (sofa + rug in wide hallway b=-2.4..+0.8)
    g_furn.add_quad(
        h_to_local(1.40, -2.20, Z_F2 + 0.012), h_to_local(4.80, -2.20, Z_F2 + 0.012),
        h_to_local(4.80,  0.40, Z_F2 + 0.012), h_to_local(1.40,  0.40, Z_F2 + 0.012),
        "GEM_Rug_Craftsman", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_sofa_h(g_furn, 5.60, -0.90, Z_F2 + 0.014, "-A", 2.00, "GEM_LeatherCognac", "GEM_FabricGold")
    # 2F Study Whiteboard cleanly east of SW bedroom door (-1.80..-0.75) & 4cm clear of wall -> 0 SAT!
    g_furn.add_box_h(-0.55, 1.65, -10.98, -10.92, Z_F2 + 1.05, Z_F2 + 2.38, "GEM_Steel")
    g_furn.add_box_h(-0.35, 1.45, -10.91, -10.82, Z_F2 + 1.01, Z_F2 + 1.04, "GEM_Steel")
    g_furn.add_quad(
        h_to_local( 1.59, -10.908, Z_F2 + 1.11), h_to_local(-0.49, -10.908, Z_F2 + 1.11),
        h_to_local(-0.49, -10.908, Z_F2 + 2.32), h_to_local( 1.59, -10.908, Z_F2 + 2.32),
        "GEM_Study_WB", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_potted_plant_h(g_furn, -2.45, -8.80, Z_F2, height=1.18, seed=70)
    add_craftsman_chandelier_h(g_trim, -1.35, -5.80, Z_F2_CL)

    # B. 2F South Wing 2-Man Brotherhood Bedrooms (detailed 4-drawer dressers + rugs + bunk ladders!)
    g_furn.add_quad(
        h_to_local(-3.80, -14.40, Z_F2 + 0.012), h_to_local(-0.40, -14.40, Z_F2 + 0.012),
        h_to_local(-0.40, -12.00, Z_F2 + 0.012), h_to_local(-3.80, -12.00, Z_F2 + 0.012),
        "GEM_Rug_Craftsman", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_bunk_bed_h(g_furn, -5.10, -4.05, -15.05, -13.00, Z_F2, "GEM_FabricGreen", is_bunk=True)
    add_student_desk_h(g_furn, -0.40, -14.80, Z_F2, "+B", "GEM_FabricGreen", has_monitor=True)
    add_student_desk_h(g_furn,  0.72, -12.80, Z_F2, "-A", "GEM_FabricNavy",  has_monitor=True)
    add_dresser_h(g_furn, -4.98, -4.38, -12.40, -11.50, Z_F2, front="+A")
    # Framed Gemini Heritage Wall Art in 2F SW Bedroom (South wall b=-15.22 facing +b North!)
    g_furn.add_box_h(-2.05, -1.15, -15.24, -15.20, Z_F2 + 1.18, Z_F2 + 2.22, "GEM_Walnut")
    g_furn.add_quad(
        h_to_local(-1.20, -15.188, Z_F2 + 1.24), h_to_local(-2.00, -15.188, Z_F2 + 1.24),
        h_to_local(-2.00, -15.188, Z_F2 + 2.16), h_to_local(-1.20, -15.188, Z_F2 + 2.16),
        "GEM_Crest_Banner", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    g_furn.add_cyl_h(-4.68, -11.95, Z_F2 + 0.985, Z_F2 + 1.02, 0.07, "GEM_Brass", 12)
    g_furn.add_cyl_h(-4.68, -11.95, Z_F2 + 1.025, Z_F2 + 1.28, 0.014, "GEM_Brass", 10)
    g_furn.add_cyl_h(-4.68, -11.95, Z_F2 + 1.22, Z_F2 + 1.36, 0.11, "GEM_FabricGold", 14)
    g_trim.add_box_h(-2.60, -1.40, -13.40, -12.90, Z_F2_CL - 0.04, Z_F2_CL - 0.008, "GEM_LEDWarm")

    # SE Bedroom
    add_bunk_bed_h(g_furn, 7.35, 8.40, -15.05, -13.00, Z_F2, "GEM_FabricNavy", is_bunk=True)
    add_student_desk_h(g_furn, 3.80, -14.80, Z_F2, "+B", "GEM_FabricGold", has_monitor=True)
    add_student_desk_h(g_furn, 5.40, -14.80, Z_F2, "+B", "GEM_FabricGreen", has_monitor=True)
    add_dresser_h(g_furn, 1.55, 2.15, -14.80, -13.60, Z_F2, front="+A")
    g_trim.add_box_h(4.40, 5.60, -13.40, -12.90, Z_F2_CL - 0.04, Z_F2_CL - 0.008, "GEM_LEDWarm")

    # C. 2F North Wing Bedrooms
    add_bunk_bed_h(g_furn, 8.85, 9.90, 2.00, 4.10, Z_F2, "GEM_FabricGreen", is_bunk=True)
    add_student_desk_h(g_furn, 5.60, 5.65, Z_F2, "-B", "GEM_FabricGreen", has_monitor=True)
    add_student_desk_h(g_furn, 3.45, 3.60, Z_F2, "+A", "GEM_FabricNavy",  has_monitor=True)
    add_dresser_h(g_furn, 8.90, 9.85, 4.80, 5.85, Z_F2, front="-A")
    g_trim.add_box_h(5.80, 7.00, 3.40, 3.90, Z_F2_CL - 0.04, Z_F2_CL - 0.008, "GEM_LEDWarm")

    add_bunk_bed_h(g_furn, -5.15, -4.10, 1.65, 3.70, Z_F2, "GEM_FabricGold", is_bunk=True)
    add_student_desk_h(g_furn, -2.50, 5.55, Z_F2, "-B", "GEM_FabricGreen", has_monitor=True)

    # D. 2F North Brick Wing 4 Bedrooms (West: b=6.2..10.5, b=10.8..15.0; East: b=6.2..10.5, b=10.8..14.7, b=15.0..18.0)
    for (ba0, ba1, bb0, bb1, qm, da, db, df) in [
        (-4.45, -3.45,  6.45,  8.45, "GEM_FabricGreen", -3.95,  9.95, "-B"),
        (-4.45, -3.45, 11.05, 13.05, "GEM_FabricNavy",  -3.95, 14.45, "-B"),
        ( 1.60,  2.60,  6.45,  8.45, "GEM_FabricGold",   1.85,  9.95, "-B"),
        ( 1.60,  2.60, 11.05, 13.05, "GEM_FabricGreen",  1.85, 14.20, "-B"),
        ( 1.60,  2.60, 15.20, 17.20, "GEM_FabricNavy",   0.75, 17.60, "-B"),
    ]:
        add_bunk_bed_h(g_furn, ba0, ba1, bb0, bb1, Z_F2, qm, is_bunk=True)
        add_student_desk_h(g_furn, da, db, Z_F2, df, "GEM_FabricGreen", has_monitor=True)

    # E. 2F MULTI-FIXTURE COMMUNAL BROTHERHOOD BATHROOM (a=+3.82..+7.12, b=-7.46..-3.22)
    # Seamless Monolithic 3-Sink Quartz Vanity (hidden vertical internal seam faces culled -> ZERO dark cracks & 0 SAT!)
    sinks_a = (4.65, 5.55, 6.45)
    segs_a = [(4.05, 4.39), (4.91, 5.29), (5.81, 6.19), (6.71, 7.05)]
    for idx_s, (sa0, sa1) in enumerate(segs_a):
        fm_seg = {4: "GEM_QuartzWhite" if idx_s == 0 else None, 5: "GEM_QuartzWhite" if idx_s == len(segs_a) - 1 else None}
        g_furn.add_box_h(sa0, sa1, -7.42, -6.78, Z_F2 + 0.76, Z_F2 + 0.88, "GEM_QuartzWhite", face_mats=fm_seg)
    for sa in sinks_a:
        g_furn.add_box_h(sa - 0.260, sa + 0.260, -7.42, -7.26, Z_F2 + 0.76, Z_F2 + 0.88, "GEM_QuartzWhite", face_mats={4: None, 5: None})
        g_furn.add_box_h(sa - 0.260, sa + 0.260, -6.90, -6.78, Z_F2 + 0.76, Z_F2 + 0.88, "GEM_QuartzWhite", face_mats={4: None, 5: None})
        g_furn.add_box_h(sa - 0.254, sa + 0.254, -7.252, -6.908, Z_F2 + 0.70, Z_F2 + 0.75, "GEM_Porcelain")
        g_furn.add_cyl_h(sa, -7.08, Z_F2 + 0.758, Z_F2 + 0.765, 0.030, "GEM_Charcoal", 12)
        g_furn.add_cyl_h(sa, -7.31, Z_F2 + 0.890, Z_F2 + 1.05, 0.015, "GEM_Steel", 12)
        g_furn.add_box_h(sa - 0.014, sa + 0.014, -7.31, -7.15, Z_F2 + 1.058, Z_F2 + 1.084, "GEM_Steel")
        g_furn.add_cyl_h(sa, -7.16, Z_F2 + 1.01, Z_F2 + 1.052, 0.014, "GEM_Steel", 12)
        g_furn.add_cyl_h(sa + 0.22, -7.31, Z_F2 + 0.890, Z_F2 + 0.99, 0.025, "GEM_Steel", 12)
    # Wall-mounted brushed-steel paper-towel dispenser, stainless trash bin & chrome towel bar on East bath wall!
    g_furn.add_box_h(7.00, 7.12, -6.68, -6.34, Z_F2 + 1.24, Z_F2 + 1.66, "GEM_Steel")
    g_furn.add_box_h(7.01, 7.09, -6.62, -6.40, Z_F2 + 1.21, Z_F2 + 1.236, "GEM_LinenWhite")   # protruding paper towel
    g_furn.add_box_h(6.72, 7.10, -6.66, -6.36, Z_F2 + 0.01, Z_F2 + 0.56, "GEM_Steel")          # stainless trash bin
    g_furn.add_box_h(6.75, 7.07, -6.63, -6.39, Z_F2 + 0.565, Z_F2 + 0.58, "GEM_Charcoal")      # bin recessed liner top
    g_furn.add_box_h(3.82, 3.89, -6.68, -5.98, Z_F2 + 1.10, Z_F2 + 1.13, "GEM_Steel")          # towel bar on West wall
    g_furn.add_box_h(3.84, 3.90, -6.54, -6.12, Z_F2 + 0.72, Z_F2 + 1.095, "GEM_FabricGreen")   # folded hand towel
    # Oak vanity base w/ recessed cabinet doors & chrome pulls (strictly >= 10mm proud of front face -> 0 SAT!)
    g_furn.add_box_h(4.10, 7.00, -7.38, -6.86, Z_F2 + 0.01, Z_F2 + 0.690, "GEM_Walnut")
    for k in range(6):
        da0 = 4.16 + k * 0.47
        g_furn.add_box_h(da0, da0 + 0.42, -6.850, -6.826, Z_F2 + 0.08, Z_F2 + 0.64, "GEM_CraftOak")
        px = da0 + (0.36 if k % 2 == 0 else 0.06)
        g_furn.add_box_h(px - 0.012, px + 0.012, -6.818, -6.798, Z_F2 + 0.48, Z_F2 + 0.59, "GEM_Steel")
    # Continuous framed mirror above vanity (b=-7.44 facing +b North!)
    g_furn.add_box_h(4.08, 7.02, -7.45, -7.40, Z_F2 + 1.12, Z_F2 + 2.24, "GEM_Steel")
    g_furn.add_quad(
        h_to_local(6.96, -7.388, Z_F2 + 1.18), h_to_local(4.14, -7.388, Z_F2 + 1.18),
        h_to_local(4.14, -7.388, Z_F2 + 2.18), h_to_local(6.96, -7.388, Z_F2 + 2.18), "GEM_Mirror",
    )
    # 2 Tiled Privacy Toilet Stalls + 1 Glass-Enclosed Shower Stall along North Bathroom Wall (b=-4.45..-3.24)
    for k, ta in enumerate((4.35, 5.45)):
        g_furn.add_box_h(ta + 0.50, ta + 0.54, -4.45, -3.24, Z_F2 + 0.28, Z_F2 + 2.08, "GEM_WallSage")
        g_furn.add_cyl_h(ta, -3.65, Z_F2 + 0.01, Z_F2 + 0.40, 0.16, "GEM_Porcelain", 16)
        g_furn.add_cyl_h(ta, -3.72, Z_F2 + 0.36, Z_F2 + 0.44, 0.20, "GEM_Porcelain", 16)
        g_furn.add_box_h(ta - 0.22, ta + 0.22, -3.45, -3.28, Z_F2 + 0.42, Z_F2 + 0.86, "GEM_Porcelain")
        # Stall door (first stall slightly ajar showing clean toilet!)
        if k == 0:
            g_furn.add_box_h(ta - 0.45, ta - 0.41, -4.40, -3.75, Z_F2 + 0.28, Z_F2 + 2.08, "GEM_WallSage")
        else:
            g_furn.add_box_h(ta - 0.44, ta + 0.48, -4.45, -4.41, Z_F2 + 0.28, Z_F2 + 2.08, "GEM_WallSage")
    # Glass-enclosed tiled shower stall (a=6.00..7.08, b=-4.45..-3.24)
    g_furn.add_box_h(6.00, 7.08, -4.45, -3.24, Z_F2 + 0.01, Z_F2 + 0.14, "GEM_QuartzWhite")
    g_trim.add_box_h(6.02, 7.06, -4.44, -4.40, Z_F2 + 2.08, Z_F2 + 2.14, "GEM_Steel")
    g_glass_int.add_quad(
        h_to_local(6.04, -4.42, Z_F2 + 0.15), h_to_local(7.04, -4.42, Z_F2 + 0.15),
        h_to_local(7.04, -4.42, Z_F2 + 2.07), h_to_local(6.04, -4.42, Z_F2 + 2.07), "GEM_Glass_Int",
    )
    g_furn.add_cyl_h(6.54, -3.38, Z_F2 + 1.88, Z_F2 + 2.02, 0.06, "GEM_Steel", 12)
    g_trim.add_box_h(4.80, 6.20, -5.80, -5.30, Z_F2_CL - 0.04, Z_F2_CL - 0.012, "GEM_LEDNeutral")

    # ==========================================================================
    # 8. 3RD FLOOR ATTIC DORMER LOFT, CLIPPED-GABLE SUITES & NORTH-WING 3F ROOMS
    # ==========================================================================
    # A. 3F Dormer Common Study / Cold-Dorm Lounge (a=-2.40..+0.95, b=-10.8..-3.4)
    g_furn.add_quad(
        h_to_local(-2.10, -7.20, Z_F3 + 0.012), h_to_local(0.65, -7.20, Z_F3 + 0.012),
        h_to_local( 0.65, -3.60, Z_F3 + 0.012), h_to_local(-2.10, -3.60, Z_F3 + 0.012),
        "GEM_Rug_Craftsman", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_sofa_h(g_furn, -0.55, -7.05, Z_F3 + 0.014, "+B", 2.05, "GEM_FabricGreen", "GEM_FabricGold")
    add_sofa_h(g_furn, -1.75, -5.20, Z_F3 + 0.014, "+A", 1.95, "GEM_FabricStone", "GEM_FabricGreen")
    g_furn.add_box_h(-0.90, 0.10, -5.75, -4.85, Z_F3 + 0.38, Z_F3 + 0.43, "GEM_CraftOak")
    for la in (-0.82, 0.02):
        for lb in (-5.68, -4.92):
            g_furn.add_box_h(la, la + 0.05, lb, lb + 0.05, Z_F3 + 0.016, Z_F3 + 0.370, "GEM_Walnut")
    add_student_desk_h(g_furn, -1.35, -9.35, Z_F3, "+A", "GEM_FabricGold", has_monitor=True)
    add_student_desk_h(g_furn, -1.35, -0.55, Z_F3, "+A", "GEM_FabricGreen", has_monitor=True)
    add_craftsman_chandelier_h(g_trim, -0.55, -5.30, Z_F3_CL)

    # B. 3F South Clipped-Gable Suite (b=-15.1..-11.2), North Clipped-Gable Suite (b=+1.4..+6.0) & North Wing 3F Ribbon-Window Suites!
    g_furn.add_quad(
        h_to_local(-1.40, -14.50, Z_F3 + 0.012), h_to_local(3.80, -14.50, Z_F3 + 0.012),
        h_to_local( 3.80, -12.10, Z_F3 + 0.012), h_to_local(-1.40, -12.10, Z_F3 + 0.012),
        "GEM_Rug_Craftsman", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_bunk_bed_h(g_furn, -4.20, -3.15, -14.80, -12.75, Z_F3, "GEM_FabricGreen", is_bunk=False)
    add_bunk_bed_h(g_furn,  5.60,  6.65, -14.80, -12.75, Z_F3, "GEM_FabricNavy",  is_bunk=False)
    add_student_desk_h(g_furn, 1.20, -14.70, Z_F3, "+B", "GEM_FabricGreen", has_monitor=True)
    add_dresser_h(g_furn, 3.40, 4.45, -14.95, -14.35, Z_F3, front="+B")

    g_furn.add_quad(
        h_to_local(-0.60, 2.20, Z_F3 + 0.012), h_to_local(4.80, 2.20, Z_F3 + 0.012),
        h_to_local( 4.80, 4.80, Z_F3 + 0.012), h_to_local(-0.60, 4.80, Z_F3 + 0.012),
        "GEM_Rug_Craftsman", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_bunk_bed_h(g_furn, -4.20, -3.15, 2.20, 4.25, Z_F3, "GEM_FabricGold", is_bunk=False)
    add_bunk_bed_h(g_furn,  7.20,  8.25, 2.20, 4.25, Z_F3, "GEM_FabricGreen", is_bunk=False)
    add_student_desk_h(g_furn, 2.40, 5.45, Z_F3, "-B", "GEM_FabricNavy", has_monitor=True)
    add_dresser_h(g_furn, 4.80, 5.85, 5.25, 5.85, Z_F3, front="-B")

    # North Brick Wing 3F Ribbon-Window Suites (warm oak floor, Craftsman rugs, beds, 4-drawer dressers, desks & flush ceiling lights!)
    g_furn.add_quad(
        h_to_local(-2.50,  7.20, Z_F3 + 0.012), h_to_local(0.95,  7.20, Z_F3 + 0.012),
        h_to_local( 0.95, 10.60, Z_F3 + 0.012), h_to_local(-2.50, 10.60, Z_F3 + 0.012),
        "GEM_Rug_Craftsman", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    g_furn.add_quad(
        h_to_local(-2.20, 12.20, Z_F3 + 0.012), h_to_local(1.10, 12.20, Z_F3 + 0.012),
        h_to_local( 1.10, 15.60, Z_F3 + 0.012), h_to_local(-2.20, 15.60, Z_F3 + 0.012),
        "GEM_Rug_Craftsman", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_bunk_bed_h(g_furn, -4.35, -3.35,  7.20,  9.20, Z_F3, "GEM_FabricGreen", is_bunk=False)
    add_bunk_bed_h(g_furn,  1.55,  2.55,  7.20,  9.20, Z_F3, "GEM_FabricNavy",  is_bunk=False)
    add_bunk_bed_h(g_furn,  1.55,  2.55, 13.00, 15.00, Z_F3, "GEM_FabricGold",  is_bunk=False)
    add_student_desk_h(g_furn, -3.80, 12.80, Z_F3, "+A", "GEM_FabricGreen", has_monitor=True)
    add_student_desk_h(g_furn,  1.95, 16.55, Z_F3, "-A", "GEM_FabricNavy",  has_monitor=True)
    add_dresser_h(g_furn, -0.40, 0.70, 11.62, 12.18, Z_F3, front="+B")
    add_dresser_h(g_furn, -4.38, -3.78, 9.65, 10.80, Z_F3, front="+A")
    g_furn.add_cyl_h(0.15, 11.90, Z_F3 + 0.985, Z_F3 + 1.02, 0.07, "GEM_Brass", 12)
    g_furn.add_cyl_h(0.15, 11.90, Z_F3 + 1.025, Z_F3 + 1.24, 0.014, "GEM_Brass", 10)
    g_furn.add_cyl_h(0.15, 11.90, Z_F3 + 1.18, Z_F3 + 1.32, 0.11, "GEM_FabricGold", 14)
    add_potted_plant_h(g_furn, 2.10, 11.90, Z_F3, height=1.10, seed=82)
    # Framed Gemini Composite Wall Art in 3F North Suite (divider wall b=11.55 facing +b North!)
    g_furn.add_box_h(0.85, 1.95, 11.55, 11.59, Z_F3 + 0.62, Z_F3 + 1.38, "GEM_Walnut")
    g_furn.add_quad(
        h_to_local(1.90, 11.602, Z_F3 + 0.67), h_to_local(0.90, 11.602, Z_F3 + 0.67),
        h_to_local(0.90, 11.602, Z_F3 + 1.33), h_to_local(1.90, 11.602, Z_F3 + 1.33),
        "GEM_Composite_Wall", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    g_trim.add_box_h(-1.40, -0.20,  8.60,  9.20, 8.51, 8.548, "GEM_LEDWarm")
    g_trim.add_box_h(-1.40, -0.20, 13.80, 14.40, 8.51, 8.548, "GEM_LEDWarm")

    # 3F Shared Bath fixtures (a=3.82..6.35, b=-7.45..-3.25)
    g_furn.add_box_h(4.20, 6.20, -7.40, -6.80, Z_F3 + 0.01, Z_F3 + 0.84, "GEM_CraftOak")
    g_furn.add_box_h(4.18, 6.22, -7.42, -6.78, Z_F3 + 0.848, Z_F3 + 0.90, "GEM_QuartzWhite")
    g_furn.add_cyl_h(5.20, -3.65, Z_F3 + 0.01, Z_F3 + 0.42, 0.18, "GEM_Porcelain", 14)


# ==============================================================================
# 9. 100% NATIVE INVISIBLE CYCLES INTERIOR LIGHTING (ZERO BAD VISIBLE LIGHTS!)
# ==============================================================================
def add_native_lights(coll: bpy.types.Collection, root_obj: bpy.types.Object):
    def add_area(name: str, ac: float, bc: float, zc: float, energy: float, sx: float, sy: float,
                 rgb=(1.0, 0.94, 0.84)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.color = rgb
        lo = bpy.data.objects.new(name, ld)
        lo.location = h_to_local(ac, bc, zc)
        lo.rotation_euler = (0.0, 0.0, THETA_A)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.visible_diffuse = True
        coll.objects.link(lo)
        lo.parent = root_obj

    # 1F Lights (z = 3.25)
    add_area("L_1F_Foyer",    -1.0,  -5.4, 3.22, 320.0, 2.8, 3.2, (1.00, 0.93, 0.82))
    add_area("L_1F_Stair",     2.4,  -5.4, 3.22, 220.0, 2.2, 3.2, (1.00, 0.93, 0.82))
    add_area("L_1F_LivingW",  -2.2, -13.0, 3.22, 340.0, 3.4, 2.8, (1.00, 0.92, 0.80))
    add_area("L_1F_LivingE",   3.2, -13.0, 3.22, 380.0, 3.8, 2.8, (1.00, 0.92, 0.80))
    add_area("L_1F_SunroomW", -1.2, -16.9, 3.22, 300.0, 3.6, 2.0, (1.00, 0.95, 0.88))
    add_area("L_1F_SunroomE",  4.2, -16.9, 3.22, 280.0, 3.6, 2.0, (1.00, 0.95, 0.88))
    add_area("L_1F_DiningW",  -2.2,   3.5, 3.22, 340.0, 3.4, 3.0, (1.00, 0.93, 0.82))
    add_area("L_1F_DiningC",   2.4,   3.5, 3.22, 360.0, 3.6, 3.0, (1.00, 0.93, 0.82))
    add_area("L_1F_DiningE",   7.2,   3.5, 3.22, 320.0, 3.2, 3.0, (1.00, 0.93, 0.82))
    add_area("L_1F_KitchenS", -0.8,   8.6, 3.28, 360.0, 3.6, 2.8, (0.98, 0.98, 1.00))
    add_area("L_1F_KitchenN", -0.8,  11.6, 3.28, 360.0, 3.6, 2.8, (0.98, 0.98, 1.00))
    add_area("L_1F_Study",     0.2,  15.8, 3.28, 320.0, 3.2, 2.8, (0.98, 0.97, 0.95))

    # 2F Lights (z = 6.38)
    add_area("L_2F_Study",    -1.2,  -6.0, 6.38, 300.0, 2.6, 3.8, (1.00, 0.95, 0.86))
    add_area("L_2F_HallN",     0.4,  -1.0, 6.38, 220.0, 2.6, 2.6, (1.00, 0.94, 0.84))
    add_area("L_2F_Bath",      5.4,  -5.4, 6.38, 300.0, 2.4, 3.2, (0.98, 0.99, 1.00))
    add_area("L_2F_BedSW",    -2.2, -13.2, 6.38, 280.0, 3.2, 2.6, (1.00, 0.94, 0.84))
    add_area("L_2F_BedSE",     4.8, -13.2, 6.38, 280.0, 3.2, 2.6, (1.00, 0.94, 0.84))
    add_area("L_2F_BedNW",    -3.2,   3.6, 6.38, 240.0, 2.6, 2.6, (1.00, 0.94, 0.84))
    add_area("L_2F_BedNE",     6.4,   3.6, 6.38, 300.0, 3.4, 2.8, (1.00, 0.94, 0.84))
    add_area("L_2F_NorthS",   -0.8,   8.5, 6.38, 280.0, 3.8, 2.6, (0.98, 0.97, 0.94))
    add_area("L_2F_NorthM",   -0.8,  13.0, 6.38, 280.0, 3.8, 2.6, (0.98, 0.97, 0.94))
    add_area("L_2F_NorthN",    1.2,  16.5, 6.38, 220.0, 2.2, 2.4, (0.98, 0.97, 0.94))

    # 3F Lights (strictly inside sloped roof envelope -> ZERO exterior light spill on roof shingles!)
    add_area("L_3F_Loft",      1.15,  -5.6, 9.18, 320.0, 1.6, 3.6, (1.00, 0.93, 0.82))
    add_area("L_3F_South",     1.20, -13.2, 9.85, 340.0, 4.2, 1.4, (1.00, 0.93, 0.82))
    add_area("L_3F_NorthBay",  2.20,   3.6, 9.85, 380.0, 4.2, 1.4, (1.00, 0.93, 0.82))
    add_area("L_3F_Bath",      4.35,  -5.4, 8.15, 220.0, 1.1, 2.0, (0.98, 0.99, 1.00))
    add_area("L_3F_AddS",     -0.80,   8.8, 8.42, 260.0, 3.6, 2.8, (0.98, 0.97, 0.95))
    add_area("L_3F_AddN",     -0.80,  14.2, 8.42, 260.0, 3.6, 2.8, (0.98, 0.97, 0.95))


# ==============================================================================
# 10. MAIN BUILD & SAVE (EXACT MANIFEST CONTRACT, ZERO LEAKS, ALL PACKED!)
# ==============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes[0] if bpy.data.scenes else bpy.data.scenes.new(SCENE_NAME)
    scene.name = SCENE_NAME
    bpy.context.window.scene = scene

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    build_materials()

    g_ext = MeshGroup("GEM_Ext")
    g_trim = MeshGroup("GEM_Trim")
    g_glass = MeshGroup("GEM_Glass")
    g_site = MeshGroup("GEM_Site")
    g_int = MeshGroup("GEM_Int")
    g_glass_int = MeshGroup("GEM_GlassInt")
    g_furn = MeshGroup("GEM_Furn")

    build_exterior_shell(g_ext, g_trim, g_glass, g_site)
    build_interior_structure(g_int, g_glass_int, g_trim)
    build_interior_furnishings(g_furn, g_trim, g_glass_int)

    for grp in (g_ext, g_trim, g_glass, g_site, g_int, g_glass_int, g_furn):
        grp.finalize(coll, root)

    add_native_lights(coll, root)

    bpy.ops.file.pack_all()
    for obj in list(bpy.data.objects):
        if obj.type in ("CAMERA", "FONT"):
            bpy.data.objects.remove(obj, do_unlink=True)

    os.makedirs(os.path.dirname(BLEND_PATH), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    verts = sum(len(o.data.vertices) for o in meshes)
    faces = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {BLEND_PATH}: {len(meshes)} meshes, {verts} verts, {faces} faces, "
          f"{len(lights)} lights, {len(bpy.data.materials)} mats, {len(bpy.data.images)} packed images.")


if __name__ == "__main__":
    main()
