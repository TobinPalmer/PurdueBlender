"""Core geometry, polygon loader, PBR materials, packed textures, and MeshGroup for South Hall (Rank 191)."""
import json
import math
import os
import random
import bmesh
import bpy
from mathutils import Matrix, Vector, geometry

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
SH_DIR = os.path.join(BASE_DIR, "audit", "south_hall", "second_pass")
TEX_DIR = os.path.join(SH_DIR, "textures")
POLY_JSON = os.path.join(SH_DIR, "sources", "baseline_footprint_local_xy.json")
BLEND_OUT = os.path.join(BASE_DIR, "modular", "buildings", "south_hall.blend")

# Exact GIS FID 528 floor elevations (meters above L1 finished floor = 0.000)
Z_L1 = 0.000
H_L1 = 4.2672       # 14.0 ft L1 Podium floor-to-floor
H_TYP = 3.0480      # 10.0 ft residential floor-to-floor (L2..L8)
FLOOR_Z = [0.000] + [H_L1 + i * H_TYP for i in range(7)]  # L1..L8 finished floors
Z_ROOF = H_L1 + 7 * H_TYP     # 25.6032 m main roof deck
Z_PARAPET = 26.320            # Parapet coping top
SLAB_T = 0.28                 # Floor slab thickness
EXT_WALL_T = 0.36             # Exterior wall thickness (true 3D window reveal depth!)
WIN_DEPTH = 0.18              # Recessed window reveal

# Angled SW Wing orthonormal basis (45 deg SW bend)
SQ2 = math.sqrt(0.5)
SW_O = (-48.90, -28.40)       # Hinge origin inside SW wing
SW_U = (-SQ2, -SQ2)           # Along SW wing toward apex (~u = 0..24.6 m)
SW_V = (-SQ2, SQ2)            # Across SW wing (v = -9.1..+9.1 m)


def sw_xy(u, v):
    return (SW_O[0] + u * SW_U[0] + v * SW_V[0], SW_O[1] + u * SW_U[1] + v * SW_V[1])


def load_polygons():
    with open(POLY_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["l1_podium"]["verts"], data["upper_brick"]["verts"]


def ensure_ccw(verts):
    area2 = sum(verts[i][0] * verts[(i + 1) % len(verts)][1] -
                verts[(i + 1) % len(verts)][0] * verts[i][1]
                for i in range(len(verts)))
    return list(verts) if area2 > 0 else list(reversed(verts))


def offset_poly_inward(verts, dist):
    """Miter-offset a CCW 2D polygon inward by dist meters (clamped for sharp corners)."""
    v = ensure_ccw(verts)
    n = len(v)
    out = []
    for i in range(n):
        p0 = Vector(v[(i - 1) % n])
        p1 = Vector(v[i])
        p2 = Vector(v[(i + 1) % n])
        e1 = (p1 - p0).normalized()
        e2 = (p2 - p1).normalized()
        n1 = Vector((-e1.y, e1.x))  # inward left normal for CCW
        n2 = Vector((-e2.y, e2.x))
        bis = n1 + n2
        if bis.length < 1e-4:
            out.append((p1.x + n1.x * dist, p1.y + n1.y * dist))
        else:
            bis.normalize()
            denom = max(0.35, bis.dot(n1))
            step = min(dist / denom, dist * 2.2)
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
            mix.inputs["Factor"].default_value = noise_amp
            mix.inputs["A"].default_value = (*col, 1.0)
            mix.inputs["B"].default_value = (col[0] * 0.72, col[1] * 0.72, col[2] * 0.72, 1.0)
            nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        if bump_dist > 0.0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = 0.25
            bmp.inputs["Distance"].default_value = bump_dist
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _brick_mat(name):
    """Variegated Purdue russet-brown running-bond brick matching 2026 South Hall exterior."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    # Combine X+Y into horizontal brick coordinate so E-W, N-S, and 45-deg walls all show running bond!
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 3.6
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Brick Width"].default_value = 0.78
    brk.inputs["Row Height"].default_value = 0.24
    brk.inputs["Color1"].default_value = (0.165, 0.048, 0.028, 1.0)  # deep rich russet Purdue brick
    brk.inputs["Color2"].default_value = (0.088, 0.026, 0.017, 1.0)  # dark ironspot brick
    brk.inputs["Mortar"].default_value = (0.35, 0.32, 0.29, 1.0)     # warm tan mortar
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.4
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.25
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.84
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.36
    bmp.inputs["Distance"].default_value = 0.014
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _terrazzo_mat(name):
    """Warm speckled multi-tone beige terrazzo matching purdue_southhall_mainfloor_2026.jpg."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 58.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.34, 0.29, 0.23, 1.0)
    el_mid = ramp.color_ramp.elements.new(0.22)
    el_mid.color = (0.58, 0.52, 0.44, 1.0)
    ramp.color_ramp.elements[2].position = 0.42
    ramp.color_ramp.elements[2].color = (0.74, 0.69, 0.60, 1.0)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.20
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.45
    return m


def _marble_mat(name):
    """Deep obsidian-charcoal marble w/ ultra-delicate hairline white veins (ZERO cow-spot blotches!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wav = nt.nodes.new("ShaderNodeTexWave")
    wav.wave_type = "BANDS"
    wav.bands_direction = "DIAGONAL"
    wav.inputs["Scale"].default_value = 5.2
    wav.inputs["Distortion"].default_value = 7.5
    wav.inputs["Detail"].default_value = 8.0
    wav.inputs["Detail Scale"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], wav.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.024, 0.027, 0.032, 1.0)
    el_dk = ramp.color_ramp.elements.new(0.94)
    el_dk.color = (0.036, 0.039, 0.045, 1.0)
    ramp.color_ramp.elements[2].position = 0.988
    ramp.color_ramp.elements[2].color = (0.66, 0.65, 0.62, 1.0)
    nt.links.new(wav.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.14
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.55
    return m


def _subway_tile_mat(name, col1=(0.88, 0.89, 0.87), col2=(0.82, 0.84, 0.82), mortar=(0.56, 0.58, 0.56), scale=6.2):
    """Glossy running-bond ceramic subway tile (restroom wainscot & kitchen backsplash)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.022
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 0.42
    brk.inputs["Color1"].default_value = (*col1, 1.0)
    brk.inputs["Color2"].default_value = (*col2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.16
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.45
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _grid_tile_mat(name, col1, col2, mortar, scale=3.2, rough=0.45):
    """Square 12-inch ceramic floor tile or 2x2 ACT acoustic ceiling tile grid."""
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
    """Single-sheet Backfacing architectural glazing (or translucent frosted privacy glass)."""
    m, nt, bsdf, out = _new_mat(name)
    if frosted:
        bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.42
        bsdf.inputs["Alpha"].default_value = 0.72
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.35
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


def _tex_mat(name, fname, rough=0.35, emit=0.0, use_alpha=False):
    m, nt, bsdf, _ = _new_mat(name)
    img_path = os.path.join(TEX_DIR, fname)
    img = bpy.data.images.load(img_path, check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP" if use_alpha else "EXTEND"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    if use_alpha:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    return m


def build_materials():
    M = {}
    M["brick"] = _brick_mat("SH_Brick_Russet")
    M["limestone"] = _simple_mat("SH_Limestone", (0.76, 0.72, 0.64), rough=0.68, noise_scale=5.0, noise_amp=0.14, bump_dist=0.008)
    M["bronze"] = _simple_mat("SH_Bronze_Anodized", (0.11, 0.10, 0.095), rough=0.30, metal=0.72)
    M["black_metal"] = _simple_mat("SH_Black_Metal", (0.055, 0.058, 0.064), rough=0.32, metal=0.65)
    M["steel"] = _simple_mat("SH_Brushed_Steel", (0.64, 0.66, 0.68), rough=0.28, metal=0.88)
    M["gold"] = _simple_mat("SH_Purdue_Gold", (0.72, 0.58, 0.34), rough=0.28, metal=0.78)
    M["glass_ext"] = _glass_mat("SH_Glass_Exterior", tint=(0.74, 0.84, 0.90), alpha_front=0.22)
    M["glass_int"] = _glass_mat("SH_Glass_Interior", tint=(0.82, 0.90, 0.92), alpha_front=0.14)
    M["glass_frosted"] = _glass_mat("SH_Glass_Frosted", frosted=True)
    M["tpo_roof"] = _simple_mat("SH_Roof_TPO", (0.74, 0.75, 0.76), rough=0.72, noise_scale=3.0, noise_amp=0.08)
    M["concrete"] = _simple_mat("SH_Concrete", (0.62, 0.60, 0.57), rough=0.80, noise_scale=7.0, noise_amp=0.12, bump_dist=0.006)
    M["terrazzo"] = _terrazzo_mat("SH_Terrazzo_Lobby")
    M["marble_dark"] = _marble_mat("SH_Marble_Dark")
    M["plinth_stone"] = _simple_mat("SH_Plinth_DarkStone", (0.048, 0.052, 0.058), rough=0.34, coat=0.25, noise_scale=28.0, noise_amp=0.08)
    M["quartz_white"] = _simple_mat("SH_Quartz_White", (0.88, 0.87, 0.84), rough=0.18, coat=0.25)
    M["oak"] = _simple_mat("SH_Oak_Natural", (0.56, 0.40, 0.24), rough=0.44, noise_scale=10.0, noise_amp=0.16, bump_dist=0.004)
    M["oak_dark"] = _simple_mat("SH_Oak_Coffered", (0.36, 0.24, 0.14), rough=0.46, noise_scale=9.0, noise_amp=0.14, bump_dist=0.004)
    M["drywall"] = _simple_mat("SH_Drywall_Warm", (0.85, 0.83, 0.79), rough=0.82)
    M["ceiling"] = _grid_tile_mat("SH_Ceiling_ACT", (0.89, 0.89, 0.88), (0.87, 0.87, 0.86), (0.64, 0.65, 0.64), scale=1.64, rough=0.84)
    M["carpet_corr"] = _simple_mat("SH_Carpet_Corridor", (0.28, 0.30, 0.32), rough=0.92, noise_scale=18.0, noise_amp=0.14)
    M["carpet_room"] = _simple_mat("SH_Carpet_Room", (0.38, 0.37, 0.35), rough=0.90, noise_scale=20.0, noise_amp=0.12)
    M["rug_gold"] = _simple_mat("SH_Rug_PurdueGold", (0.58, 0.47, 0.28), rough=0.92, noise_scale=22.0, noise_amp=0.12)
    M["fabric_sage"] = _simple_mat("SH_Fabric_Sage", (0.42, 0.56, 0.48), rough=0.86, noise_scale=24.0, noise_amp=0.10)
    M["fabric_char"] = _simple_mat("SH_Fabric_Charcoal", (0.17, 0.19, 0.21), rough=0.88, noise_scale=22.0, noise_amp=0.10)
    M["fabric_linen"] = _simple_mat("SH_Fabric_Linen", (0.82, 0.80, 0.75), rough=0.88)
    M["fabric_navy"] = _simple_mat("SH_Fabric_Navy", (0.14, 0.20, 0.32), rough=0.88)
    M["tile_forest"] = _subway_tile_mat("SH_Tile_Forest", (0.06, 0.22, 0.13), (0.045, 0.18, 0.11), (0.025, 0.08, 0.05), scale=5.2)
    M["tile_bath"] = _subway_tile_mat("SH_Tile_Bath", (0.90, 0.91, 0.89), (0.85, 0.87, 0.85), (0.58, 0.60, 0.59), scale=6.4)
    M["tile_floor"] = _grid_tile_mat("SH_Tile_BathFloor", (0.34, 0.36, 0.38), (0.31, 0.33, 0.35), (0.20, 0.22, 0.24), scale=3.28, rough=0.42)
    M["porcelain"] = _simple_mat("SH_Porcelain", (0.94, 0.94, 0.93), rough=0.14, coat=0.45)
    M["mirror"] = _simple_mat("SH_Mirror", (0.90, 0.92, 0.94), rough=0.03, metal=0.98)
    M["felt_green"] = _simple_mat("SH_Felt_Billiards", (0.11, 0.38, 0.21), rough=0.88)
    M["pingpong_blue"] = _simple_mat("SH_PingPong_Blue", (0.10, 0.26, 0.48), rough=0.38)
    M["white_gloss"] = _simple_mat("SH_White_Gloss", (0.92, 0.92, 0.91), rough=0.20)
    M["bark"] = _simple_mat("SH_Tree_Bark", (0.14, 0.095, 0.068), rough=0.92, noise_scale=14.0, noise_amp=0.22, bump_dist=0.015)
    M["foliage"] = _simple_mat("SH_Foliage_Dark", (0.048, 0.145, 0.036), rough=0.76, noise_scale=18.0, noise_amp=0.28)
    M["foliage_alt"] = _simple_mat("SH_Foliage_Mid", (0.088, 0.215, 0.052), rough=0.72, noise_scale=18.0, noise_amp=0.28)
    M["foliage_hi"] = _simple_mat("SH_Foliage_Light", (0.135, 0.275, 0.072), rough=0.70, noise_scale=18.0, noise_amp=0.25)
    M["mulch"] = _simple_mat("SH_Mulch", (0.13, 0.085, 0.055), rough=0.95, noise_scale=24.0, noise_amp=0.22)
    M["lamp_glow"] = _simple_mat("SH_Lamp_Glow", (1.0, 0.95, 0.85), rough=0.25)
    M["lamp_glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.94, 0.82, 1.0)
    M["lamp_glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.2
    M["sushi_orange"] = _simple_mat("SH_Sushi_Salmon", (0.85, 0.36, 0.18), rough=0.35)
    M["sushi_green"] = _simple_mat("SH_Sushi_Avocado", (0.34, 0.58, 0.22), rough=0.45)
    M["sushi_red"] = _simple_mat("SH_Sushi_Tuna", (0.68, 0.12, 0.10), rough=0.32)

    # 19 Packed TrueType RGBA textures
    M["tex_ext_main"] = _tex_mat("SH_Tex_ExtMain", "SH_Ext_Main_Sign.png", rough=0.25, use_alpha=True)
    M["tex_ext_dm"] = _tex_mat("SH_Tex_ExtDM", "SH_Ext_DataMine_Sign.png", rough=0.25, use_alpha=True)
    M["tex_sage_tile"] = _tex_mat("SH_Tex_SageTile", "SH_FrontDesk_SageTile.png", rough=0.22)
    M["tex_lobby_tv"] = _tex_mat("SH_Tex_LobbyTV", "SH_Lobby_TV_Welcome.png", rough=0.18, emit=1.1)
    M["tex_sushi_sign"] = _tex_mat("SH_Tex_SushiSign", "SH_SushiBoss_Sign.png", rough=0.22)
    M["tex_sushi_menu"] = _tex_mat("SH_Tex_SushiMenu", "SH_SushiBoss_Menu.png", rough=0.20, emit=0.9)
    M["tex_sushi_wall"] = _tex_mat("SH_Tex_SushiWall", "SH_SushiBoss_TileWall.png", rough=0.18)
    M["tex_dm_banner"] = _tex_mat("SH_Tex_DMBanner", "SH_DataMine_Banner.png", rough=0.35)
    M["tex_dm_wb"] = _tex_mat("SH_Tex_DMWB", "SH_DataMine_Whiteboard.png", rough=0.25)
    M["tex_dm_screen"] = _tex_mat("SH_Tex_DMScreen", "SH_DataMine_Screen.png", rough=0.18, emit=1.1)
    M["tex_parcel"] = _tex_mat("SH_Tex_Parcel", "SH_Parcel_Locker_Screen.png", rough=0.20, emit=1.0)
    M["tex_laundry"] = _tex_mat("SH_Tex_Laundry", "SH_Laundry_Sign.png", rough=0.28)
    M["tex_esports"] = _tex_mat("SH_Tex_Esports", "SH_Esports_Screen.png", rough=0.18, emit=1.2)
    M["tex_hlink"] = _tex_mat("SH_Tex_HLink", "SH_Hillenbrand_Link_Sign.png", rough=0.25, emit=0.7)
    M["tex_art"] = _tex_mat("SH_Tex_Art", "SH_Heritage_Art.png", rough=0.35)
    M["tex_exit"] = _tex_mat("SH_Tex_Exit", "SH_Exit_Sign.png", rough=0.20, emit=2.2)
    M["tex_plaque"] = _tex_mat("SH_Tex_Plaque", "SH_Room_Plaque.png", rough=0.30)
    M["tex_lounge_tv"] = _tex_mat("SH_Tex_LoungeTV", "SH_Lounge_Screen.png", rough=0.18, emit=1.1)
    M["tex_sheet_music"] = _tex_mat("SH_Tex_SheetMusic", "SH_SheetMusic.png", rough=0.55)
    M["tex_sushi_pos"] = _tex_mat("SH_Tex_SushiPOS", "SH_SushiBoss_POS.png", rough=0.18, emit=1.0)
    return M


class MeshGroup:
    """Fast bmesh accumulator producing clean multi-material meshes under Asset_south_hall."""
    def __init__(self, name, mats_dict, coll, root):
        self.name = name
        self.mats_dict = mats_dict
        self.coll = coll
        self.root = root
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
        """O(1) oriented box builder (zero bmesh.ops overhead)."""
        mi = self._mi(mat_key)
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        ca, sa = math.cos(rz), math.sin(rz)
        pts = [
            (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
            (-hx, -hy,  hz), (hx, -hy,  hz), (hx, hy,  hz), (-hx, hy,  hz),
        ]
        vs = [self.bm.verts.new((cx + ca * x - sa * y, cy + sa * x + ca * y, cz + z)) for x, y, z in pts]
        for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            f = self.bm.faces.new((vs[idx[0]], vs[idx[1]], vs[idx[2]], vs[idx[3]]))
            f.material_index = mi

    def box_mm(self, x0, y0, z0, x1, y1, z1, mat_key):
        self.box((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5,
                 abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), mat_key)

    def quad_uv(self, p0, p1, p2, p3, mat_key):
        """Add an explicitly UV-mapped quad (p0=BL, p1=BR, p2=TR, p3=TL) facing outward normal."""
        mi = self._mi(mat_key)
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv

    def cyl(self, cx, cy, z0, z1, r, mat_key, segs=16, rx=0.0, ry=0.0, rz=0.0):
        """O(1) oriented cylinder builder."""
        mi = self._mi(mat_key)
        hh = abs(z1 - z0) * 0.5
        cz = (z0 + z1) * 0.5
        rot = Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(ry, 3, "Y") @ Matrix.Rotation(rx, 3, "X")
        cvec = Vector((cx, cy, cz))
        bot, top = [], []
        for k in range(segs):
            a = 2.0 * math.pi * (k / segs)
            lx, ly = r * math.cos(a), r * math.sin(a)
            bot.append(self.bm.verts.new(cvec + rot @ Vector((lx, ly, -hh))))
            top.append(self.bm.verts.new(cvec + rot @ Vector((lx, ly,  hh))))
        for k in range(segs):
            nk = (k + 1) % segs
            f = self.bm.faces.new((bot[k], bot[nk], top[nk], top[k]))
            f.material_index = mi
            f.smooth = True
        f_t = self.bm.faces.new(top)
        f_t.material_index = mi
        f_b = self.bm.faces.new(list(reversed(bot)))
        f_b.material_index = mi

    def sphere(self, cx, cy, cz, rx, ry, rz, mat_key, segs=12, rings=8):
        """O(1) smooth-shaded ellipsoid builder."""
        mi = self._mi(mat_key)
        v_bot = self.bm.verts.new((cx, cy, cz - rz))
        v_top = self.bm.verts.new((cx, cy, cz + rz))
        grid = []
        for r in range(1, rings):
            phi = -math.pi * 0.5 + math.pi * (r / rings)
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for s in range(segs):
                th = 2.0 * math.pi * (s / segs)
                ring.append(self.bm.verts.new((cx + rx * cp * math.cos(th),
                                               cy + ry * cp * math.sin(th),
                                               cz + rz * sp)))
            grid.append(ring)
        for s in range(segs):
            ns = (s + 1) % segs
            f = self.bm.faces.new((v_bot, grid[0][ns], grid[0][s]))
            f.material_index = mi
            f.smooth = True
            f2 = self.bm.faces.new((v_top, grid[-1][s], grid[-1][ns]))
            f2.material_index = mi
            f2.smooth = True
        for r in range(len(grid) - 1):
            for s in range(segs):
                ns = (s + 1) % segs
                f = self.bm.faces.new((grid[r][s], grid[r][ns], grid[r + 1][ns], grid[r + 1][s]))
                f.material_index = mi
                f.smooth = True

    def prism(self, poly_xy, z0, z1, mat_key):
        """O(1) concave polygon extrusion using mathutils.geometry.tessellate_polygon."""
        mi = self._mi(mat_key)
        pts = ensure_ccw(poly_xy)
        bot = [self.bm.verts.new((x, y, z0)) for x, y in pts]
        top = [self.bm.verts.new((x, y, z1)) for x, y in pts]
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((bot[i], bot[j], top[j], top[i]))
            f.material_index = mi
        tris = geometry.tessellate_polygon([[Vector((x, y, 0.0)) for x, y in pts]])
        for a, b, c in tris:
            f1 = self.bm.faces.new((top[a], top[b], top[c]))
            f1.material_index = mi
            f2 = self.bm.faces.new((bot[c], bot[b], bot[a]))
            f2.material_index = mi

    def wall_seg_with_openings(self, p0, p1, z0, z1, thickness, openings, mat_key):
        """Build a seamless wall segment from p0->p1 with rectangular door/window openings (0 horizontal seams!)."""
        # openings: list of (t0, t1, oz0, oz1) in meters along segment
        x0, y0 = p0
        x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-4:
            return
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux  # inward normal for CCW
        ops = sorted(openings, key=lambda o: o[0])
        # Build clean non-overlapping solid bands in (t, z)
        cur_t = 0.0
        for (t0, t1, oz0, oz1) in ops:
            t0 = max(0.0, min(L, t0))
            t1 = max(t0, min(L, t1))
            if t0 > cur_t + 1e-3:
                self._wall_box_uv(x0, y0, ux, uy, nx, ny, cur_t, t0, z0, z1, thickness, mat_key)
            if oz0 > z0 + 1e-3:
                self._wall_box_uv(x0, y0, ux, uy, nx, ny, t0, t1, z0, oz0, thickness, mat_key)
            if oz1 < z1 - 1e-3:
                self._wall_box_uv(x0, y0, ux, uy, nx, ny, t0, t1, oz1, z1, thickness, mat_key)
            cur_t = max(cur_t, t1)
        if L > cur_t + 1e-3:
            self._wall_box_uv(x0, y0, ux, uy, nx, ny, cur_t, L, z0, z1, thickness, mat_key)

    def _wall_box_uv(self, x0, y0, ux, uy, nx, ny, t0, t1, z0, z1, thk, mat_key):
        tc = (t0 + t1) * 0.5
        cx = x0 + ux * tc + nx * (thk * 0.5)
        cy = y0 + uy * tc + ny * (thk * 0.5)
        rz = math.atan2(uy, ux)
        self.box(cx, cy, (z0 + z1) * 0.5, t1 - t0, thk, z1 - z0, mat_key, rz=rz)

    def seamless_wall_with_doors(self, p0, p1, z0, z1, thickness, doors, mat_key):
        """Single concave polygon extrusion per partition wall so ZERO drywall seams appear above doorways!"""
        mi = self._mi(mat_key)
        x0, y0 = p0
        x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-4:
            return
        ux, uy = dx / L, dy / L
        nx, ny = -uy * (thickness * 0.5), ux * (thickness * 0.5)
        # Construct 2D (t, z) concave outline along bottom, jumping up around each door (h is door height ABOVE z0!)
        doors = sorted([(max(0.05, a), min(L - 0.05, b), min(z1 - 0.08, z0 + h)) for a, b, h in doors if b > a + 0.05])
        prof = [(0.0, z0)]
        for a, b, zh in doors:
            prof.extend([(a, z0), (a, zh), (b, zh), (b, z0)])
        prof.extend([(L, z0), (L, z1), (0.0, z1)])
        front = [self.bm.verts.new((x0 + ux * t - nx, y0 + uy * t - ny, z)) for t, z in prof]
        back = [self.bm.verts.new((x0 + ux * t + nx, y0 + uy * t + ny, z)) for t, z in prof]
        n = len(prof)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((front[i], front[j], back[j], back[i]))
            f.material_index = mi
        tris = geometry.tessellate_polygon([[Vector((t, z, 0.0)) for t, z in prof]])
        for a, b, c in tris:
            f1 = self.bm.faces.new((front[a], front[b], front[c]))
            f1.material_index = mi
            f2 = self.bm.faces.new((back[c], back[b], back[a]))
            f2.material_index = mi

    def curved_arc_shell(self, cx, cy, z0, z1, r_in, r_out, ang0, ang1, mat_key, segs=10):
        """Curved ergonomic shell for swivel chairs, club chairs, and modular curved sofas."""
        mi = self._mi(mat_key)
        rings = []
        for k in range(segs + 1):
            a = ang0 + (ang1 - ang0) * (k / segs)
            ca, sa = math.cos(a), math.sin(a)
            rings.append([
                self.bm.verts.new((cx + r_in * ca, cy + r_in * sa, z0)),
                self.bm.verts.new((cx + r_out * ca, cy + r_out * sa, z0)),
                self.bm.verts.new((cx + r_out * ca, cy + r_out * sa, z1)),
                self.bm.verts.new((cx + r_in * ca, cy + r_in * sa, z1)),
            ])
        for k in range(segs):
            a, b = rings[k], rings[k + 1]
            for i in range(4):
                j = (i + 1) % 4
                f = self.bm.faces.new((a[i], a[j], b[j], b[i]))
                f.material_index = mi
                if i in (1, 3):
                    f.smooth = True
        for end, rev in ((rings[0], True), (rings[-1], False)):
            f = self.bm.faces.new(list(reversed(end)) if rev else end)
            f.material_index = mi

    def _leaf_tuft(self, cx, cy, cz, rx, ry, rz, yaw, mat_key):
        """Crisp 8-face jagged organic leaf tuft (zero smooth balloon spheres!)."""
        mi = self._mi(mat_key)
        ca, sa = math.cos(yaw), math.sin(yaw)
        pts = [
            (0, 0, -rz), (0, 0, rz),
            (rx, 0, 0.12 * rz), (0, ry, -0.10 * rz), (-rx, 0, 0.10 * rz), (0, -ry, -0.12 * rz),
        ]
        vs = [self.bm.verts.new((cx + ca * x - sa * y, cy + sa * x + ca * y, cz + z)) for x, y, z in pts]
        for a, b, c in ((0, 3, 2), (0, 4, 3), (0, 5, 4), (0, 2, 5), (1, 2, 3), (1, 3, 4), (1, 4, 5), (1, 5, 2)):
            f = self.bm.faces.new((vs[a], vs[b], vs[c]))
            f.material_index = mi

    def organic_tree(self, cx, cy, z0, height=7.0, seed=1):
        """Multi-branch deciduous tree w/ 260 varied-scale 3-hue leaf tufts inside a limestone-curbed mulch planter."""
        rng = random.Random(seed)
        # Limestone-curbed square mulch planter (1.60 x 1.60 m, 0.22 m curb)
        self.box(cx, cy, z0 + 0.08, 1.48, 1.48, 0.16, "mulch")
        for sx, sy, wx, wy in ((0, -0.76, 1.64, 0.12), (0, 0.76, 1.64, 0.12),
                               (-0.76, 0, 0.12, 1.40), (0.76, 0, 0.12, 1.40)):
            self.box(cx + sx, cy + sy, z0 + 0.11, wx, wy, 0.22, "limestone")
        # Continuous dark-bark trunk rising into upper crown (never stops abruptly!)
        trunk_h = height * 0.62
        self.cyl(cx, cy, z0 + 0.08, z0 + 0.65, 0.22, "bark", segs=10)
        self.cyl(cx, cy, z0 + 0.55, z0 + height * 0.42, 0.16, "bark", segs=10)
        self.cyl(cx, cy, z0 + height * 0.40, z0 + trunk_h, 0.11, "bark", segs=8)
        hues = ("foliage", "foliage_alt", "foliage_hi")
        # 6 upward-reaching boughs starting strictly inside lower crown (zero sticks poking below canopy!)
        crown_base = z0 + height * 0.42
        crown_top = z0 + height * 0.96
        crown_mid = 0.5 * (crown_base + crown_top)
        crown_r = height * 0.30
        for bi in range(6):
            ang = bi * (2.0 * math.pi / 6.0) + rng.uniform(-0.18, 0.18)
            blen = height * 0.28
            bx = cx + math.cos(ang) * blen * 0.40
            by = cy + math.sin(ang) * blen * 0.40
            bz = z0 + height * 0.48 + blen * 0.38
            self.cyl(bx, by, bz - blen * 0.42, bz + blen * 0.42, 0.055, "bark", segs=6,
                     rx=math.sin(ang) * 0.48, ry=-math.cos(ang) * 0.48)
        # Dense layered botanical crown: 260 overlapping irregular angular leaf tufts (zero floating spheres!)
        for i in range(260):
            # Sample inside continuous organic ovoid envelope around crown center
            u = rng.uniform(0.0, 2.0 * math.pi)
            nz = rng.uniform(-1.0, 1.0)
            rad_shell = (rng.uniform(0.32, 1.0) ** 0.55) * math.sqrt(max(0.0, 1.0 - nz * nz))
            ox = cx + math.cos(u) * crown_r * rad_shell * rng.uniform(0.85, 1.15)
            oy = cy + math.sin(u) * crown_r * rad_shell * rng.uniform(0.85, 1.15)
            oz = crown_mid + nz * (crown_top - crown_base) * 0.48 + rng.uniform(-0.15, 0.15)
            s = rng.uniform(0.24, 0.46)
            mk = hues[2] if oz > crown_mid + 0.5 else (hues[0] if oz < crown_mid - 0.5 else hues[i % 3])
            self._leaf_tuft(ox, oy, oz, s * rng.uniform(0.9, 1.3), s * rng.uniform(0.8, 1.2),
                            s * rng.uniform(0.6, 0.9), rng.uniform(0, math.pi), mk)

    def botanical_hedge(self, x0, y0, x1, y1, z0, h=0.72, w=0.65, seed=1):
        """Dense multi-frond botanical shrub hedge inside a limestone-edged mulch bed."""
        rng = random.Random(seed)
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        ux, uy = (dx / max(L, 1e-4)), (dy / max(L, 1e-4))
        nx, ny = -uy, ux
        # Limestone planter curb + mulch bed
        self.box((x0 + x1) * 0.5, (y0 + y1) * 0.5, z0 + 0.07, L + 0.44, w + 0.40, 0.14, "limestone", rz=ang)
        self.box((x0 + x1) * 0.5, (y0 + y1) * 0.5, z0 + 0.11, L + 0.30, w + 0.26, 0.09, "mulch", rz=ang)
        hues = ("foliage", "foliage_alt", "foliage_hi")
        n_tufts = max(48, int(L * 24))
        for i in range(n_tufts):
            t = rng.uniform(0.0, L)
            lat = rng.uniform(-w * 0.36, w * 0.36)
            vz = rng.uniform(0.18, h * 0.92)
            px = x0 + ux * t + nx * lat
            py = y0 + uy * t + ny * lat
            s = rng.uniform(0.15, 0.28)
            mk = hues[2] if vz > h * 0.65 else hues[i % 2]
            self._leaf_tuft(px, py, z0 + vz, s * 1.2, s * 1.0, s * 0.85, rng.uniform(0, math.pi), mk)

    def finalize(self):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        self.coll.objects.link(obj)
        obj.parent = self.root
        return obj
