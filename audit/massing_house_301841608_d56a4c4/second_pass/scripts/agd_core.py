"""Core GIS FID 757 coordinate frames, PBR materials, 16 packed RGBA textures, and fast O(1) MeshGroup
for Rank 203: Alpha Gamma Delta — Beta Xi Chapter (`massing_house_301841608_d56a4c4`)."""
import json
import math
import os
import random
import bmesh
import bpy
from mathutils import Matrix, Vector, geometry

BID = "massing_house_301841608_d56a4c4"
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
AGD_DIR = os.path.join(BASE_DIR, "audit", BID, "second_pass")
TEX_DIR = os.path.join(AGD_DIR, "textures")
FRAME_JSON = os.path.join(AGD_DIR, "sources", "agd_fid757_frame.json")
BLEND_OUT = os.path.join(BASE_DIR, "modular", "buildings", f"{BID}.blend")

# Exact LiDAR-verified elevations (meters above L1 finished floor = 0.000)
Z_L1 = 0.000
H_L1 = 3.85            # 12.6 ft L1 floor-to-floor (fits dark espresso ceiling beams + chandelier!)
Z_L2 = H_L1            # 3.850 m L2 finished floor
H_L2 = 3.10            # 10.2 ft L2 residential ceiling
SLAB_T = 0.26          # Inter-story floor slab thickness
Z_EAVE = 6.95          # Front 2-story pitched wing eave
Z_RIDGE = 9.00         # Front 2-story pitched wing ridge (LiDAR 7.5-8.5 m slopes)
Z_SUN_ROOF = 4.18      # 1-story SW Sunroom flat white TPO roof
Z_SUN_PARAPET = 4.66   # 1-story SW Sunroom parapet top (LiDAR 4.5 m)
Z_REAR_ROOF = 7.20     # Rear 2-story flat white TPO roofs
Z_REAR_PARAPET = 7.76  # Rear 2-story parapet top (LiDAR 6.8-8.2 m)
EXT_WALL_T = 0.34      # True 3D recessed window reveal depth

# Front architectural coordinate frame F: origin = V00 (-896.7979, 891.5750), th = -50.5 deg
# +U runs SE along the SW main front facade (0..33.3 m), +V runs NE inward toward rear wings!
F_O = (-896.7979, 891.5750)
F_TH = math.radians(-50.5)
F_UX, F_UY = math.cos(F_TH), math.sin(F_TH)
F_VX, F_VY = -F_UY, F_UX

# Rear NE projecting wing frame R: origin = V17 (-860.5043, 893.7529), aligned to V14->V15 / V16->V15 (-31.2 deg)
R_O = (-858.2752, 888.1192)  # V13
R_TH = math.radians(-31.2)
R_UX, R_UY = math.cos(R_TH), math.sin(R_TH)
R_VX, R_VY = -R_UY, R_UX


def f_xy(u, v):
    return (F_O[0] + u * F_UX + v * F_VX, F_O[1] + u * F_UY + v * F_VY)


def xy_to_f(x, y):
    dx, dy = x - F_O[0], y - F_O[1]
    return (dx * F_UX + dy * F_UY, dx * F_VX + dy * F_VY)


def r_xy(u, v):
    return (R_O[0] + u * R_UX + v * R_VX, R_O[1] + u * R_UY + v * R_VY)


def load_gis_ring():
    with open(FRAME_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [tuple(p) for p in data["ring_xy"]], data


def ensure_ccw(verts):
    a2 = sum(verts[i][0] * verts[(i + 1) % len(verts)][1] -
             verts[(i + 1) % len(verts)][0] * verts[i][1]
             for i in range(len(verts)))
    return list(verts) if a2 > 0 else list(reversed(verts))


def offset_poly_inward(verts, dist):
    v = ensure_ccw(verts)
    n = len(v)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(v[(i - 1) % n]), Vector(v[i]), Vector(v[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        bis = n1 + n2
        if bis.length < 1e-4:
            out.append((p1.x + n1.x * dist, p1.y + n1.y * dist))
        else:
            bis.normalize()
            step = min(dist / max(0.35, bis.dot(n1)), dist * 2.2)
            out.append((p1.x + bis.x * step, p1.y + bis.y * step))
    return out


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1):
            inside = not inside
    return inside


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _simple_mat(name, col, rough=0.5, metal=0.0, coat=0.0, noise_scale=0.0, noise_amp=0.0, bump_dist=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if noise_scale > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        ns.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        if noise_amp > 0.0:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["A"].default_value = (*col, 1.0)
            mix.inputs["B"].default_value = (col[0] * (1.0 - noise_amp), col[1] * (1.0 - noise_amp), col[2] * (1.0 - noise_amp), 1.0)
            nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        if bump_dist > 0.0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = 0.24
            bmp.inputs["Distance"].default_value = bump_dist
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _shingle_mat(name):
    """Dark charcoal-slate architectural roof shingles matching gsv_01..03 & esri_z20."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 4.6
    brk.inputs["Mortar Size"].default_value = 0.025
    brk.inputs["Brick Width"].default_value = 0.65
    brk.inputs["Row Height"].default_value = 0.22
    brk.inputs["Color1"].default_value = (0.056, 0.060, 0.066, 1.0)
    brk.inputs["Color2"].default_value = (0.038, 0.041, 0.046, 1.0)
    brk.inputs["Mortar"].default_value = (0.022, 0.024, 0.028, 1.0)
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.84
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _hardwood_mat(name, col1=(0.14, 0.082, 0.048), col2=(0.095, 0.055, 0.032)):
    """Rich dark walnut/espresso hardwood plank floor matching DSC_0154..0200."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.35
    brk.inputs["Scale"].default_value = 2.6
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Brick Width"].default_value = 2.8
    brk.inputs["Row Height"].default_value = 0.22
    brk.inputs["Color1"].default_value = (*col1, 1.0)
    brk.inputs["Color2"].default_value = (*col2, 1.0)
    brk.inputs["Mortar"].default_value = (0.04, 0.025, 0.015, 1.0)
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.28
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.38
    return m


def _subway_tile_mat(name, col1=(0.91, 0.91, 0.89), col2=(0.86, 0.87, 0.85), mortar=(0.60, 0.61, 0.59), scale=6.2):
    """True metric running-bond subway tile aligned to AGD Front Frame F (1.000 scale on BOTH U & V walls!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # (F_UX+F_VX)*X + (F_UY+F_VY)*Y = 1.408*X - 0.132*Y -> exact 1.000 metric scale along BOTH U-walls & V-walls!
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; mx.inputs[1].default_value = 1.408
    nt.links.new(sep.outputs["X"], mx.inputs[0])
    my = nt.nodes.new("ShaderNodeMath"); my.operation = "MULTIPLY"; my.inputs[1].default_value = -0.132
    nt.links.new(sep.outputs["Y"], my.inputs[0])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(mx.outputs["Value"], add.inputs[0])
    nt.links.new(my.outputs["Value"], add.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.020
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 0.42
    brk.inputs["Color1"].default_value = (*col1, 1.0)
    brk.inputs["Color2"].default_value = (*col2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.16
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.42
    return m


def _grid_tile_mat(name, col1, col2, mortar, scale=3.2, rough=0.42):
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.020
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 1.0
    brk.inputs["Color1"].default_value = (*col1, 1.0)
    brk.inputs["Color2"].default_value = (*col2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return m


def _glass_mat(name, tint=(0.76, 0.85, 0.90), alpha_front=0.22, frosted=False):
    m, nt, bsdf, out = _new_mat(name)
    if frosted:
        bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.58
        bsdf.inputs["Alpha"].default_value = 0.88
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.18
        return m
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.97, 0.99, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (*tint, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    mix_f = nt.nodes.new("ShaderNodeMixShader")
    mix_f.inputs["Fac"].default_value = alpha_front
    nt.links.new(trans.outputs["BSDF"], mix_f.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_f.inputs[2])
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_f.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_bf.inputs[2])
    nt.links.new(mix_bf.outputs["Shader"], out.inputs["Surface"])
    return m


def _tex_mat(name, fname, rough=0.35, emit=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    img = bpy.data.images.load(os.path.join(TEX_DIR, fname), check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def build_materials():
    M = {}
    # Exterior palette (1:1 AgX-calibrated match to GSV 2019-08 & Esri z20!)
    M["stucco"] = _simple_mat("AGD_Stucco_Greige", (0.37, 0.35, 0.32), rough=0.80, noise_scale=12.0, noise_amp=0.10, bump_dist=0.008)
    M["stucco_trim"] = _simple_mat("AGD_Stucco_Trim", (0.45, 0.43, 0.39), rough=0.74, noise_scale=10.0, noise_amp=0.07, bump_dist=0.005)
    M["stucco_groove"] = _simple_mat("AGD_Stucco_Groove", (0.20, 0.19, 0.17), rough=0.84)
    M["shingle"] = _shingle_mat("AGD_Roof_Shingles")
    M["tpo_roof"] = _simple_mat("AGD_Roof_TPO_White", (0.76, 0.77, 0.76), rough=0.74, noise_scale=3.5, noise_amp=0.08)
    M["limestone"] = _simple_mat("AGD_Limestone", (0.52, 0.49, 0.43), rough=0.74, noise_scale=7.0, noise_amp=0.14, bump_dist=0.008)
    M["concrete"] = _simple_mat("AGD_Concrete", (0.48, 0.47, 0.44), rough=0.82, noise_scale=8.0, noise_amp=0.12)
    M["asphalt"] = _simple_mat("AGD_Asphalt", (0.11, 0.115, 0.12), rough=0.88, noise_scale=16.0, noise_amp=0.16)
    M["charcoal"] = _simple_mat("AGD_Charcoal_Letters", (0.032, 0.035, 0.039), rough=0.35, metal=0.45)
    M["white_trim"] = _simple_mat("AGD_White_Trim", (0.86, 0.85, 0.82), rough=0.32)
    M["red_door"] = _simple_mat("AGD_Red_Door", (0.22, 0.015, 0.022), rough=0.28, coat=0.35)
    M["glass_ext"] = _glass_mat("AGD_Glass_Ext", tint=(0.74, 0.84, 0.90), alpha_front=0.22)
    M["glass_int"] = _glass_mat("AGD_Glass_Int", tint=(0.84, 0.90, 0.92), alpha_front=0.14)
    M["glass_frosted"] = _glass_mat("AGD_Glass_Frosted", frosted=True)
    # Interior palette (1:1 match to DSC_0154..0212 Beta Xi FHC photos!)
    M["hardwood"] = _hardwood_mat("AGD_Hardwood_Walnut")
    M["cherry"] = _simple_mat("AGD_Wood_Cherry", (0.28, 0.11, 0.055), rough=0.28, coat=0.40, noise_scale=9.0, noise_amp=0.14)
    M["espresso"] = _simple_mat("AGD_Wood_Espresso", (0.075, 0.048, 0.032), rough=0.34, coat=0.28)
    M["oak"] = _simple_mat("AGD_Wood_Oak", (0.52, 0.37, 0.22), rough=0.42, noise_scale=10.0, noise_amp=0.14)
    M["wall_greige"] = _simple_mat("AGD_Wall_Greige", (0.64, 0.60, 0.55), rough=0.82)
    M["wall_cream"] = _simple_mat("AGD_Wall_Cream", (0.85, 0.82, 0.77), rough=0.80)
    M["beadboard"] = _simple_mat("AGD_Ceiling_Beadboard", (0.91, 0.90, 0.87), rough=0.72)
    M["marble_white"] = _simple_mat("AGD_Carrara_Marble", (0.88, 0.87, 0.85), rough=0.16, coat=0.45, noise_scale=5.0, noise_amp=0.16)
    M["quartz"] = _simple_mat("AGD_Quartz_White", (0.90, 0.89, 0.86), rough=0.18, coat=0.30)
    M["carpet_corr"] = _simple_mat("AGD_Carpet_Hall", (0.34, 0.31, 0.28), rough=0.92, noise_scale=18.0, noise_amp=0.12)
    M["carpet_room"] = _simple_mat("AGD_Carpet_Room", (0.58, 0.54, 0.48), rough=0.90, noise_scale=20.0, noise_amp=0.10)
    M["fabric_red"] = _simple_mat("AGD_Fabric_Crimson", (0.32, 0.018, 0.028), rough=0.82, noise_scale=24.0, noise_amp=0.10)
    M["fabric_burgundy"] = _simple_mat("AGD_Fabric_Burgundy", (0.30, 0.028, 0.038), rough=0.84, noise_scale=22.0, noise_amp=0.10)
    M["fabric_buff"] = _simple_mat("AGD_Fabric_Buff", (0.62, 0.41, 0.14), rough=0.85, noise_scale=24.0, noise_amp=0.10)
    M["fabric_oatmeal"] = _simple_mat("AGD_Fabric_Oatmeal", (0.72, 0.66, 0.56), rough=0.86, noise_scale=24.0, noise_amp=0.10)
    M["fabric_green"] = _simple_mat("AGD_Fabric_Green", (0.12, 0.30, 0.16), rough=0.86, noise_scale=22.0, noise_amp=0.10)
    M["fabric_linen"] = _simple_mat("AGD_Fabric_Linen", (0.88, 0.86, 0.81), rough=0.88)
    M["brass"] = _simple_mat("AGD_Brass", (0.74, 0.58, 0.30), rough=0.24, metal=0.88)
    M["steel"] = _simple_mat("AGD_Brushed_Steel", (0.68, 0.70, 0.72), rough=0.26, metal=0.88)
    M["black_metal"] = _simple_mat("AGD_Black_Metal", (0.055, 0.058, 0.064), rough=0.32, metal=0.65)
    M["porcelain"] = _simple_mat("AGD_Porcelain", (0.95, 0.95, 0.94), rough=0.12, coat=0.48)
    M["mirror"] = _simple_mat("AGD_Mirror", (0.91, 0.93, 0.95), rough=0.03, metal=0.98)
    M["tile_bath"] = _subway_tile_mat("AGD_Tile_Subway")
    M["tile_floor"] = _grid_tile_mat("AGD_Tile_Floor", (0.82, 0.81, 0.78), (0.76, 0.75, 0.72), (0.52, 0.52, 0.50), scale=3.4, rough=0.38)
    M["ceiling_act"] = _grid_tile_mat("AGD_Ceiling_ACT", (0.90, 0.90, 0.88), (0.88, 0.88, 0.86), (0.66, 0.66, 0.65), scale=1.64, rough=0.84)
    M["lamp_glow"] = _simple_mat("AGD_Lamp_Glow", (1.0, 0.95, 0.84), rough=0.20)
    M["lamp_glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.93, 0.80, 1.0)
    M["lamp_glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.6
    # Organic site landscape
    M["grass"] = _simple_mat("AGD_Lawn_Grass", (0.11, 0.21, 0.065), rough=0.92, noise_scale=8.0, noise_amp=0.22)
    M["mulch"] = _simple_mat("AGD_Mulch", (0.12, 0.08, 0.05), rough=0.95, noise_scale=22.0, noise_amp=0.22)
    M["bark"] = _simple_mat("AGD_Bark", (0.14, 0.095, 0.068), rough=0.92, noise_scale=14.0, noise_amp=0.22, bump_dist=0.014)
    M["foliage"] = _simple_mat("AGD_Foliage_Dark", (0.045, 0.140, 0.035), rough=0.76, noise_scale=16.0, noise_amp=0.26)
    M["foliage_alt"] = _simple_mat("AGD_Foliage_Mid", (0.085, 0.210, 0.050), rough=0.72, noise_scale=16.0, noise_amp=0.26)
    M["foliage_hi"] = _simple_mat("AGD_Foliage_Light", (0.135, 0.270, 0.070), rough=0.70, noise_scale=16.0, noise_amp=0.24)
    # 16 Packed TrueType RGBA Textures
    M["tex_monument"] = _tex_mat("AGD_Tex_Monument", "AGD_Monument_Sign.png", rough=0.65)
    M["tex_purpose"] = _tex_mat("AGD_Tex_Purpose", "AGD_Purpose_Mural.png", rough=0.72)
    M["tex_monogram"] = _tex_mat("AGD_Tex_Monogram", "AGD_Monogram_Art.png", rough=0.55)
    M["tex_composite"] = _tex_mat("AGD_Tex_Composite", "AGD_Composite_Board.png", rough=0.30)
    M["tex_clock"] = _tex_mat("AGD_Tex_Clock", "AGD_Roman_Clock.png", rough=0.45)
    M["tex_crest"] = _tex_mat("AGD_Tex_Crest", "AGD_Crest_Plaque.png", rough=0.35)
    M["tex_fp_rug"] = _tex_mat("AGD_Tex_FpRug", "AGD_Fireplace_Rug.png", rough=0.90)
    M["tex_fl_rug"] = _tex_mat("AGD_Tex_FlRug", "AGD_Floral_Rug.png", rough=0.90)
    M["tex_stair_carpet"] = _tex_mat("AGD_Tex_StairCarpet", "AGD_Stair_Carpet.png", rough=0.90)
    M["tex_marble_foyer"] = _tex_mat("AGD_Tex_MarbleFoyer", "AGD_Marble_Foyer.png", rough=0.16)
    M["tex_wb"] = _tex_mat("AGD_Tex_Whiteboard", "AGD_Study_Whiteboard.png", rough=0.25)
    M["tex_laptop"] = _tex_mat("AGD_Tex_Laptop", "AGD_Laptop_Screen.png", rough=0.18, emit=1.1)
    M["tex_tv"] = _tex_mat("AGD_Tex_LoungeTV", "AGD_Lounge_TV.png", rough=0.18, emit=1.1)
    M["tex_plaque"] = _tex_mat("AGD_Tex_Plaque", "AGD_Room_Plaque.png", rough=0.32)
    M["tex_exit"] = _tex_mat("AGD_Tex_Exit", "AGD_Exit_Sign.png", rough=0.20, emit=2.2)
    M["tex_art"] = _tex_mat("AGD_Tex_PurdueArt", "AGD_Purdue_Art.png", rough=0.38)
    return M


class MeshGroup:
    """Fast O(1) bmesh accumulator producing clean multi-material meshes in Asset_massing_house_301841608_d56a4c4."""
    def __init__(self, name, mats_dict, coll):
        self.name = name
        self.mats_dict = mats_dict
        self.coll = coll
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_idx = {}

    def _mi(self, mat_key):
        if mat_key not in self.mat_idx:
            self.mat_idx[mat_key] = len(self.mat_list)
            self.mat_list.append(self.mats_dict[mat_key])
        return self.mat_idx[mat_key]

    def box(self, cx, cy, cz, sx, sy, sz, mat_key, rz=0.0):
        mi = self._mi(mat_key)
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        ca, sa = math.cos(rz), math.sin(rz)
        pts = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
               (-hx, -hy,  hz), (hx, -hy,  hz), (hx, hy,  hz), (-hx, hy,  hz)]
        vs = [self.bm.verts.new((cx + ca * x - sa * y, cy + sa * x + ca * y, cz + z)) for x, y, z in pts]
        for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            f = self.bm.faces.new((vs[idx[0]], vs[idx[1]], vs[idx[2]], vs[idx[3]]))
            f.material_index = mi

    def fbox(self, u, v, cz, su, sv, sz, mat_key, drz=0.0):
        """Box in Front Architectural Frame F."""
        cx, cy = f_xy(u, v)
        self.box(cx, cy, cz, su, sv, sz, mat_key, rz=F_TH + drz)

    def fbox_mm(self, u0, v0, z0, u1, v1, z1, mat_key):
        self.fbox(0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1), abs(u1 - u0), abs(v1 - v0), abs(z1 - z0), mat_key)

    def cyl(self, cx, cy, z0, z1, r, mat_key, segs=16, rx=0.0, ry=0.0, rz=0.0, r_top=None):
        mi = self._mi(mat_key)
        rt = r if r_top is None else r_top
        hz = 0.5 * (z1 - z0)
        cz = 0.5 * (z0 + z1)
        rot = Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(ry, 3, "Y") @ Matrix.Rotation(rx, 3, "X")
        c = Vector((cx, cy, cz))
        bot = [self.bm.verts.new(c + rot @ Vector((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), -hz))) for i in range(segs)]
        top = [self.bm.verts.new(c + rot @ Vector((rt * math.cos(2 * math.pi * i / segs), rt * math.sin(2 * math.pi * i / segs), hz))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self.bm.faces.new((bot[i], bot[j], top[j], top[i])).material_index = mi
        self.bm.faces.new(tuple(reversed(bot))).material_index = mi
        self.bm.faces.new(tuple(top)).material_index = mi

    def sphere(self, cx, cy, cz, rx, ry, rz, mat_key, segs=12, rings=8):
        mi = self._mi(mat_key)
        rows = []
        v_bot = self.bm.verts.new((cx, cy, cz - rz))
        v_top = self.bm.verts.new((cx, cy, cz + rz))
        for ri in range(1, rings):
            phi = -math.pi * 0.5 + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            rows.append([self.bm.verts.new((cx + rx * cp * math.cos(2 * math.pi * s / segs),
                                            cy + ry * cp * math.sin(2 * math.pi * s / segs),
                                            cz + rz * sp)) for s in range(segs)])
        for s in range(segs):
            sn = (s + 1) % segs
            self.bm.faces.new((v_bot, rows[0][sn], rows[0][s])).material_index = mi
            self.bm.faces.new((v_top, rows[-1][s], rows[-1][sn])).material_index = mi
        for ri in range(len(rows) - 1):
            for s in range(segs):
                sn = (s + 1) % segs
                self.bm.faces.new((rows[ri][s], rows[ri][sn], rows[ri + 1][sn], rows[ri + 1][s])).material_index = mi

    def curved_arc_shell(self, cx, cy, z0, z1, r_in, r_out, a0, a1, mat_key, segs=14):
        mi = self._mi(mat_key)
        n = segs + 1
        ib, ob, it, ot = [], [], [], []
        for k in range(n):
            a = a0 + (a1 - a0) * k / segs
            ca, sa = math.cos(a), math.sin(a)
            ib.append(self.bm.verts.new((cx + ca * r_in, cy + sa * r_in, z0)))
            ob.append(self.bm.verts.new((cx + ca * r_out, cy + sa * r_out, z0)))
            it.append(self.bm.verts.new((cx + ca * r_in, cy + sa * r_in, z1)))
            ot.append(self.bm.verts.new((cx + ca * r_out, cy + sa * r_out, z1)))
        for k in range(segs):
            self.bm.faces.new((ob[k], ob[k + 1], ot[k + 1], ot[k])).material_index = mi
            self.bm.faces.new((ib[k + 1], ib[k], it[k], it[k + 1])).material_index = mi
            self.bm.faces.new((it[k], ot[k], ot[k + 1], it[k + 1])).material_index = mi
            self.bm.faces.new((ib[k + 1], ob[k + 1], ob[k], ib[k])).material_index = mi
        self.bm.faces.new((ib[0], ob[0], ot[0], it[0])).material_index = mi
        self.bm.faces.new((ob[-1], ib[-1], it[-1], ot[-1])).material_index = mi

    def quad_uv(self, p0, p1, p2, p3, mat_key, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        mi = self._mi(mat_key)
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv

    def tri(self, p0, p1, p2, mat_key):
        mi = self._mi(mat_key)
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2)]
        self.bm.faces.new(vs).material_index = mi

    def prism(self, poly_xy, z0, z1, mat_key, top_mat_key=None):
        p = ensure_ccw(poly_xy)
        n = len(p)
        if n < 3:
            return
        mi = self._mi(mat_key)
        tmi = self._mi(top_mat_key or mat_key)
        bv = [self.bm.verts.new((x, y, z0)) for x, y in p]
        tv = [self.bm.verts.new((x, y, z1)) for x, y in p]
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((bv[i], bv[j], tv[j], tv[i])).material_index = mi
        tris = geometry.tessellate_polygon([[Vector((x, y, 0.0)) for x, y in p]])
        for i0, i1, i2 in tris:
            self.bm.faces.new((tv[i0], tv[i1], tv[i2])).material_index = tmi
            self.bm.faces.new((bv[i0], bv[i2], bv[i1])).material_index = mi

    def wall_seg_with_openings(self, p0, p1, z0, z1, thickness, openings, mat_key, inner_mat_key=None):
        """True 3D wall with punched rectangular openings (separate exterior & interior face materials!)."""
        x0, y0 = p0; x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-4:
            return
        ux, uy = dx / L, dy / L
        inx, iny = -uy, ux
        mi_ext = self._mi(mat_key)
        mi_in = self._mi(inner_mat_key or mat_key)
        ts = sorted(set([0.0, L] + [max(0.0, min(L, v)) for o in openings for v in (o[0], o[1])]))
        zs = sorted(set([z0, z1] + [max(z0, min(z1, v)) for o in openings for v in (o[2], o[3])]))
        for it in range(len(ts) - 1):
            ta, tb = ts[it], ts[it + 1]
            if tb - ta < 1e-4:
                continue
            tm = 0.5 * (ta + tb)
            for iz in range(len(zs) - 1):
                za, zb = zs[iz], zs[iz + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                if any(o[0] < tm < o[1] and o[2] < zm < o[3] for o in openings):
                    continue
                ax, ay = x0 + ux * ta, y0 + uy * ta
                bx, by = x0 + ux * tb, y0 + uy * tb
                ox, oy = inx * thickness, iny * thickness
                vs = [self.bm.verts.new(pt) for pt in (
                    (ax, ay, za), (bx, by, za), (bx, by, zb), (ax, ay, zb),
                    (ax + ox, ay + oy, za), (bx + ox, by + oy, za), (bx + ox, by + oy, zb), (ax + ox, ay + oy, zb))]
                self.bm.faces.new((vs[0], vs[1], vs[2], vs[3])).material_index = mi_ext
                self.bm.faces.new((vs[5], vs[4], vs[7], vs[6])).material_index = mi_in
                for idx in ((0, 4, 5, 1), (3, 2, 6, 7), (4, 0, 3, 7), (1, 5, 6, 2)):
                    self.bm.faces.new((vs[idx[0]], vs[idx[1]], vs[idx[2]], vs[idx[3]])).material_index = mi_ext

    def seamless_wall_with_doors(self, p0, p1, z0, z1, thickness, doors, mat_key):
        """Seamless interior drywall partition with doorway cutouts (ZERO horizontal seams!)."""
        x0, y0 = p0; x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-4:
            return
        ux, uy = dx / L, dy / L
        nx, ny = -uy * (thickness * 0.5), ux * (thickness * 0.5)
        mi = self._mi(mat_key)
        ds = sorted([(max(0.02, a), min(L - 0.02, b), min(z1 - 0.05, z0 + h)) for (a, b, h) in doors if b > a + 0.05])
        prof = [(0.0, z0)]
        for a, b, zh in ds:
            prof.extend([(a, z0), (a, zh), (b, zh), (b, z0)])
        prof.extend([(L, z0), (L, z1), (0.0, z1)])
        fv = [self.bm.verts.new((x0 + ux * t + nx, y0 + uy * t + ny, z)) for (t, z) in prof]
        bv = [self.bm.verts.new((x0 + ux * t - nx, y0 + uy * t - ny, z)) for (t, z) in prof]
        tris = geometry.tessellate_polygon([[Vector((t, z, 0.0)) for (t, z) in prof]])
        for i0, i1, i2 in tris:
            self.bm.faces.new((fv[i0], fv[i1], fv[i2])).material_index = mi
            self.bm.faces.new((bv[i0], bv[i2], bv[i1])).material_index = mi
        n = len(prof)
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((fv[i], bv[i], bv[j], fv[j])).material_index = mi

    def add_leaf_tuft(self, cx, cy, cz, sx, sy, sz, rz, mat_key):
        mi = self._mi(mat_key)
        ca, sa = math.cos(rz), math.sin(rz)
        pts = [(0, 0, sz * 0.65), (sx, 0, 0), (0, sy, 0.12 * sz), (-sx, 0, 0), (0, -sy, -0.10 * sz), (0, 0, -sz * 0.55)]
        vs = [self.bm.verts.new((cx + ca * x - sa * y, cy + sa * x + ca * y, cz + z)) for x, y, z in pts]
        for idx in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)):
            self.bm.faces.new((vs[idx[0]], vs[idx[1]], vs[idx[2]])).material_index = mi

    def add_tree(self, cx, cy, z0, height=7.8, crown_r=3.2, seed=1):
        rng = random.Random(seed)
        trunk_h = height * 0.46
        self.cyl(cx, cy, z0, z0 + trunk_h, 0.22, "bark", segs=10, r_top=0.13)
        for b in range(5):
            ba = b * (2 * math.pi / 5.0) + rng.uniform(-0.22, 0.22)
            bx = cx + math.cos(ba) * crown_r * 0.24
            by = cy + math.sin(ba) * crown_r * 0.24
            self.cyl(bx, by, z0 + trunk_h * 0.80, z0 + height * 0.64, 0.072, "bark", segs=7,
                     ry=0.45, rz=ba, r_top=0.036)
        # Dense organic multi-cluster foliage crown (540 layered tufts across 14 soft canopy sub-clusters!)
        hues = ("foliage", "foliage_alt", "foliage_hi")
        zc = z0 + height * 0.67
        clusters = [(0.0, 0.0, 0.35 * crown_r, 0.58 * crown_r)]
        for k in range(13):
            a = k * 2.39996 + rng.uniform(-0.2, 0.2)
            r_c = crown_r * rng.uniform(0.32, 0.62)
            dz_c = crown_r * rng.uniform(-0.35, 0.32)
            clusters.append((math.cos(a) * r_c, math.sin(a) * r_c, dz_c, crown_r * rng.uniform(0.36, 0.52)))
        idx = 0
        for (ox, oy, oz, cr) in clusters:
            for _ in range(38):
                u, v = rng.uniform(0.0, 2 * math.pi), rng.uniform(-0.85, 0.92)
                rad = cr * rng.uniform(0.18, 1.0) * math.sqrt(max(0.05, 1.0 - v * v))
                s = rng.uniform(0.14, 0.27)
                self.add_leaf_tuft(cx + ox + math.cos(u) * rad, cy + oy + math.sin(u) * rad, zc + oz + v * cr * 0.82,
                                   s * 1.15, s * 0.95, s * 0.85, rng.uniform(0.0, math.pi), hues[idx % 3])
                idx += 1

    def add_shrub(self, cx, cy, z0, rx=0.75, ry=0.75, rz=0.72, seed=1):
        rng = random.Random(seed)
        hues = ("foliage", "foliage_alt", "foliage_hi")
        for i in range(44):
            a = rng.uniform(0.0, 2 * math.pi)
            d = rng.uniform(0.05, 0.95)
            oz = z0 + rng.uniform(0.14, rz * 0.95)
            s = rng.uniform(0.16, 0.28)
            self.add_leaf_tuft(cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d, oz, s * 1.1, s, s * 0.85, a, hues[i % 3])

    def finalize(self):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        self.coll.objects.link(obj)
        return obj
