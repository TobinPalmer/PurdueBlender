"""Second-pass architectural rebuild of Frieda Parker Hall (PKRF, GIS FID 409).

Preserves exact modular asset contract:
  Scene:      Building_frieda_parker_hall
  Collection: Asset_frieda_parker_hall
  AssetRoot:  AssetRoot_frieda_parker_hall at (0, 0, 0), local_coordinates=True

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python modular/buildings/build_frieda_parker_hall_second_pass.py < /dev/null
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

ASSET_REL = "modular/buildings/frieda_parker_hall.blend"
TEX_DIR_REL = "audit/frieda_parker_hall/second_pass/textures"
SCENE_NAME = "Building_frieda_parker_hall"
COL_NAME = "Asset_frieda_parker_hall"
ROOT_NAME = "AssetRoot_frieda_parker_hall"

# Story elevations (6 stories: 1F = 4.20 m, 2F..6F = 3.60 m each)
Z_FLOORS = [0.0, 4.20, 7.80, 11.40, 15.00, 18.60]
Z_ROOF = 22.20
Z_PARAPET = 23.00
SLAB_T = 0.24   # structural slab thickness (below floor level)
FINISH_T = 0.015  # interior finish thickness separated cleanly above slab

# Angled 6-story glass sky-lounge tower frame (exact GIS FID 409 v27..v30)
# Corner SW = (15.91, 6.14), rotated by -12.10 deg from +X
TOWER_O = Vector((15.91, 6.14, 0.0))
TOWER_ANG = math.radians(-12.10)
TOWER_U = Vector((math.cos(TOWER_ANG), math.sin(TOWER_ANG), 0.0))   # ESE (+depth, 0..7.06)
TOWER_V = Vector((-math.sin(TOWER_ANG), math.cos(TOWER_ANG), 0.0))  # NNE (+width, 0..7.88)
TOWER_D = 7.06
TOWER_W = 7.88

def tw_pt(u, v, z=0.0):
    return TOWER_O + TOWER_U * u + TOWER_V * v + Vector((0.0, 0.0, z))


# ---------------------------------------------------------------------------
# Scene Reset & Modular Contract Setup
# ---------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)
    return scene, col, root


# ---------------------------------------------------------------------------
# Procedural & Packed-Texture Materials (Neutral Daylight Calibrated)
# ---------------------------------------------------------------------------
MATS = {}

def _bsdf(name, color, roughness=0.5, metallic=0.0, spec=0.45, emission=None, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color[:3], 1.0)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = spec
    if emission is not None and emit_str > 0.0:
        bs.inputs["Emission Color"].default_value = (*emission[:3], 1.0)
        bs.inputs["Emission Strength"].default_value = emit_str
    return m

def _add_noise_bump(mat, scale=18.0, detail=6.0, strength=0.08, dist=0.008, color2=None):
    nt = mat.node_tree
    bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = detail
    ns.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    if color2 is not None:
        c1 = tuple(bs.inputs["Base Color"].default_value)
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        mx.inputs["A"].default_value = c1
        mx.inputs["B"].default_value = (*color2, 1.0)
        nt.links.new(ns.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])

def _make_brick_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (0.14, 0.042, 0.025, 1.0)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.14

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = 'ADD'
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.offset_frequency = 2
    br.inputs["Scale"].default_value = 2.15
    br.inputs["Mortar Size"].default_value = 0.013
    br.inputs["Mortar Smooth"].default_value = 0.12
    br.inputs["Bias"].default_value = -0.14
    br.inputs["Brick Width"].default_value = 0.46
    br.inputs["Row Height"].default_value = 0.145
    # Deep rich Purdue red-brown running-bond brick (matches sv_01..05 under neutral sky)
    br.inputs["Color1"].default_value = (0.148, 0.025, 0.012, 1.0)
    br.inputs["Color2"].default_value = (0.040, 0.008, 0.004, 1.0)
    br.inputs["Mortar"].default_value = (0.145, 0.128, 0.110, 1.0)
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Subtle macro variegation in warm dark umber (never washes out saturation)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.55
    ns.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.72, 0.68, 0.65, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (1.0, 0.98, 0.96, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = 'RGBA'
    mx.blend_type = 'MULTIPLY'
    mx.inputs["Factor"].default_value = 0.65
    nt.links.new(br.outputs["Color"], mx.inputs["A"])
    nt.links.new(cr.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])

    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.36
    bp.inputs["Distance"].default_value = 0.012
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m

def _make_glass_mat(name, tint=(0.56, 0.72, 0.78), alpha=0.22, rough=0.04):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*tint, alpha)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.88 + 0.12 * tint[0], 0.90 + 0.10 * tint[1], 0.92 + 0.08 * tint[2], 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (*tint, 1.0)
    gl.inputs["Roughness"].default_value = rough
    fr = nt.nodes.new("ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = alpha
    nt.links.new(fr.outputs["Fresnel"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def _make_mirror_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (0.85, 0.88, 0.90, 1.0)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1.0)
    gl.inputs["Roughness"].default_value = 0.015
    nt.links.new(gl.outputs["BSDF"], out.inputs["Surface"])
    return m

def _make_tex_mat(name, png_name, roughness=0.35, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = roughness
    rel = os.path.abspath(os.path.join(TEX_DIR_REL, png_name))
    img = bpy.data.images.load(rel, check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = 'CLIP'
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    if emit_str > 0.0:
        nt.links.new(tex.outputs["Color"], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = emit_str
    return m

def _make_tile_tex_mat(name, png_name, repeat=(2.5, 1.5)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.25
    rel = os.path.abspath(os.path.join(TEX_DIR_REL, png_name))
    img = bpy.data.images.load(rel, check_existing=True)
    img.pack()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (repeat[0], repeat[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = 'REPEAT'
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    return m

def build_materials():
    MATS["brick"] = _make_brick_mat("FPH_Brick_Purdue")
    MATS["limestone"] = _bsdf("FPH_Limestone", (0.56, 0.51, 0.43), 0.78, 0.0, 0.20)
    _add_noise_bump(MATS["limestone"], scale=9.0, strength=0.07, color2=(0.48, 0.43, 0.36))
    MATS["precast"] = _bsdf("FPH_Precast_Concrete", (0.45, 0.43, 0.39), 0.72, 0.0, 0.22)
    _add_noise_bump(MATS["precast"], scale=5.0, strength=0.08, color2=(0.38, 0.36, 0.33))
    MATS["champagne"] = _bsdf("FPH_Champagne_Metal", (0.54, 0.51, 0.46), 0.34, 0.65, 0.50)
    MATS["spandrel"] = _bsdf("FPH_Spandrel_Metal", (0.44, 0.42, 0.38), 0.38, 0.55, 0.45)
    MATS["dark_metal"] = _bsdf("FPH_Dark_Metal", (0.06, 0.062, 0.068), 0.34, 0.80, 0.50)
    MATS["chrome"] = _bsdf("FPH_Chrome", (0.85, 0.87, 0.89), 0.10, 0.96, 0.60)
    MATS["glass"] = _make_glass_mat("FPH_Glass_Arch", (0.52, 0.68, 0.74), alpha=0.22, rough=0.04)
    MATS["glass_clear"] = _make_glass_mat("FPH_Glass_Clear", (0.82, 0.88, 0.90), alpha=0.14, rough=0.03)
    MATS["mirror"] = _make_mirror_mat("FPH_Mirror")
    MATS["roof_tpo"] = _bsdf("FPH_Roof_TPO", (0.64, 0.64, 0.63), 0.78, 0.0, 0.16)
    _add_noise_bump(MATS["roof_tpo"], scale=3.0, strength=0.05, color2=(0.56, 0.56, 0.55))
    MATS["hvac_metal"] = _bsdf("FPH_HVAC_Metal", (0.46, 0.48, 0.50), 0.42, 0.62, 0.45)
    MATS["hvac_louver"] = _bsdf("FPH_HVAC_Louver", (0.28, 0.29, 0.30), 0.48, 0.50, 0.40)
    MATS["paver_brick"] = _bsdf("FPH_Paver_Brick", (0.24, 0.11, 0.07), 0.84, 0.0, 0.15)
    _add_noise_bump(MATS["paver_brick"], scale=24.0, strength=0.14, color2=(0.14, 0.06, 0.04))
    MATS["sidewalk"] = _bsdf("FPH_Concrete_Sidewalk", (0.48, 0.47, 0.44), 0.82, 0.0, 0.18)
    _add_noise_bump(MATS["sidewalk"], scale=12.0, strength=0.07, color2=(0.40, 0.39, 0.37))
    MATS["lobby_conc"] = _bsdf("FPH_Lobby_Polished_Concrete", (0.34, 0.33, 0.30), 0.32, 0.0, 0.42)
    _add_noise_bump(MATS["lobby_conc"], scale=6.0, strength=0.04, color2=(0.27, 0.26, 0.24))
    MATS["drywall"] = _bsdf("FPH_Drywall_Warm", (0.76, 0.74, 0.70), 0.78, 0.0, 0.15)
    MATS["ceiling"] = _bsdf("FPH_Ceiling_White", (0.84, 0.84, 0.82), 0.82, 0.0, 0.12)
    MATS["act"] = _bsdf("FPH_ACT_Ceiling", (0.78, 0.78, 0.76), 0.84, 0.0, 0.12)
    _add_noise_bump(MATS["act"], scale=40.0, strength=0.04, color2=(0.72, 0.72, 0.70))
    MATS["terracotta"] = _bsdf("FPH_Terracotta_Accent", (0.42, 0.10, 0.04), 0.68, 0.0, 0.18)
    MATS["teal"] = _bsdf("FPH_Teal_Accent", (0.14, 0.34, 0.32), 0.68, 0.0, 0.18)
    MATS["sage"] = _bsdf("FPH_Sage_Accent", (0.28, 0.33, 0.24), 0.72, 0.0, 0.18)
    MATS["coral"] = _bsdf("FPH_Coral_Accent", (0.50, 0.22, 0.14), 0.68, 0.0, 0.18)
    MATS["baseboard"] = _bsdf("FPH_Baseboard_Dark", (0.14, 0.14, 0.15), 0.55, 0.0, 0.25)
    MATS["carpet_dark"] = _bsdf("FPH_Carpet_Dark", (0.055, 0.058, 0.066), 0.92, 0.0, 0.08)
    _add_noise_bump(MATS["carpet_dark"], scale=35.0, strength=0.08, color2=(0.035, 0.038, 0.045))
    MATS["carpet_corr"] = _bsdf("FPH_Carpet_Corridor", (0.14, 0.15, 0.16), 0.90, 0.0, 0.08)
    _add_noise_bump(MATS["carpet_corr"], scale=28.0, strength=0.08, color2=(0.09, 0.10, 0.11))
    MATS["carpet_room"] = _bsdf("FPH_Carpet_Room", (0.19, 0.18, 0.16), 0.90, 0.0, 0.08)
    _add_noise_bump(MATS["carpet_room"], scale=32.0, strength=0.06, color2=(0.14, 0.13, 0.12))
    MATS["bath_tile"] = _bsdf("FPH_Bath_Tile", (0.64, 0.63, 0.60), 0.34, 0.0, 0.35)
    MATS["bath_wall"] = _bsdf("FPH_Bath_Wall_Tile", (0.80, 0.80, 0.78), 0.28, 0.0, 0.40)
    MATS["wood_oak"] = _bsdf("FPH_Wood_Oak", (0.44, 0.29, 0.14), 0.44, 0.0, 0.28)
    _add_noise_bump(MATS["wood_oak"], scale=16.0, strength=0.05, color2=(0.33, 0.20, 0.09))
    MATS["wood_walnut"] = _bsdf("FPH_Wood_Walnut", (0.16, 0.08, 0.04), 0.42, 0.0, 0.30)
    _add_noise_bump(MATS["wood_walnut"], scale=16.0, strength=0.05, color2=(0.10, 0.05, 0.025))
    MATS["stone_counter"] = _bsdf("FPH_Stone_Counter", (0.78, 0.76, 0.72), 0.22, 0.0, 0.45)
    MATS["porcelain"] = _bsdf("FPH_Porcelain", (0.90, 0.90, 0.89), 0.14, 0.0, 0.50)
    MATS["navy_fabric"] = _bsdf("FPH_Fabric_Navy", (0.032, 0.068, 0.165), 0.86, 0.0, 0.10)
    MATS["orange_fabric"] = _bsdf("FPH_Fabric_Orange", (0.58, 0.13, 0.03), 0.82, 0.0, 0.12)
    MATS["charcoal_leather"] = _bsdf("FPH_Leather_Charcoal", (0.038, 0.040, 0.046), 0.40, 0.0, 0.35)
    MATS["bed_navy"] = _bsdf("FPH_Bedding_Navy", (0.038, 0.075, 0.175), 0.88, 0.0, 0.08)
    MATS["bed_gold"] = _bsdf("FPH_Bedding_Gold", (0.52, 0.38, 0.12), 0.88, 0.0, 0.08)
    MATS["pillow"] = _bsdf("FPH_Pillow_White", (0.86, 0.85, 0.82), 0.85, 0.0, 0.08)
    MATS["pool_felt"] = _bsdf("FPH_Pool_Felt", (0.06, 0.22, 0.16), 0.90, 0.0, 0.08)
    MATS["cfa_red"] = _bsdf("FPH_CFA_Red", (0.56, 0.03, 0.05), 0.38, 0.0, 0.38)
    MATS["jm_navy"] = _bsdf("FPH_JM_Navy", (0.04, 0.10, 0.26), 0.40, 0.0, 0.35)
    MATS["stair_nosing"] = _bsdf("FPH_Stair_Nosing", (0.05, 0.05, 0.055), 0.65, 0.1, 0.20)
    MATS["led_emit"] = _bsdf("FPH_LED_Emit", (1.0, 0.96, 0.88), 0.2, 0.0, 0.2, (1.0, 0.95, 0.86), 8.5)
    MATS["drum_emit"] = _bsdf("FPH_Drum_Emit", (1.0, 0.95, 0.84), 0.4, 0.0, 0.2, (1.0, 0.93, 0.80), 6.5)
    MATS["gold_trim"] = _bsdf("FPH_Purdue_Gold", (0.72, 0.56, 0.24), 0.28, 0.85, 0.55)
    MATS["foliage"] = _bsdf("FPH_Shrub_Foliage", (0.07, 0.16, 0.05), 0.84, 0.0, 0.12)
    MATS["mulch"] = _bsdf("FPH_Mulch_Bed", (0.10, 0.06, 0.035), 0.92, 0.0, 0.08)
    MATS["grass"] = _bsdf("FPH_Lawn_Grass", (0.11, 0.22, 0.06), 0.90, 0.0, 0.08)

    # Packed RGBA signage, menu, tile & TV textures
    MATS["tex_monument"] = _make_tex_mat("FPH_Tex_Monument_Sign", "tex_monument_sign.png", 0.30, 0.0)
    MATS["tex_cfa_sign"] = _make_tex_mat("FPH_Tex_CFA_Sign", "tex_cfa_sign.png", 0.28, 0.35)
    MATS["tex_cfa_menu"] = _make_tex_mat("FPH_Tex_CFA_Menu", "tex_cfa_menu.png", 0.20, 2.2)
    MATS["tex_jm_sign"] = _make_tex_mat("FPH_Tex_JM_Sign", "tex_jm_sign.png", 0.28, 0.35)
    MATS["tex_jm_menu"] = _make_tex_mat("FPH_Tex_JM_Menu", "tex_jm_menu.png", 0.20, 2.2)
    MATS["tex_lobby_tile"] = _make_tile_tex_mat("FPH_Tex_Lobby_Tile", "tex_lobby_tile.png", repeat=(3.0, 1.8))
    MATS["tex_desk_sign"] = _make_tex_mat("FPH_Tex_Desk_Sign", "tex_lobby_desk_sign.png", 0.30, 0.35)
    MATS["tex_tv_arch"] = _make_tex_mat("FPH_Tex_TV_Purdue_Arch", "tex_tv_purdue_arch.png", 0.18, 2.6)
    MATS["tex_dir"] = _make_tex_mat("FPH_Tex_Floor_Directory", "tex_floor_directory.png", 0.28, 0.5)


# ---------------------------------------------------------------------------
# Fast Non-Overlapping BMesh Collector
# ---------------------------------------------------------------------------
class MeshGroup:
    """Accumulates clean geometry per (group_name, mat_key) and flushes to Blender objects."""
    def __init__(self, col, root):
        self.col = col
        self.root = root
        self.bms = {}

    def _get(self, grp, mat_key):
        # Coarsen per-room group tags into clean semantic floor/zone buckets (~180 crisp objects total!)
        parts = grp.split("_")
        cgrp = "_".join(parts[:2]) if len(parts) >= 2 else grp
        key = (cgrp, mat_key)
        bm = self.bms.get(key)
        if bm is None:
            bm = bmesh.new()
            bm.loops.layers.uv.verify()
            self.bms[key] = bm
        return bm

    def box(self, grp, mat_key, x0, x1, y0, y1, z0, z1):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        bm = self._get(grp, mat_key)
        vs = [
            bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)),
            bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
            bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)),
            bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1)),
        ]
        faces = [
            (vs[0], vs[3], vs[2], vs[1]),
            (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]),
            (vs[1], vs[2], vs[6], vs[5]),
            (vs[2], vs[3], vs[7], vs[6]),
            (vs[3], vs[0], vs[4], vs[7]),
        ]
        for f in faces:
            bm.faces.new(f)

    def rbox(self, grp, mat_key, origin, u_vec, v_vec, u0, u1, v0, v1, z0, z1):
        """Axis-rotated rectangular box in local (u_vec, v_vec, +Z) basis."""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        bm = self._get(grp, mat_key)
        def p(u, v, z):
            return origin + u_vec * u + v_vec * v + Vector((0.0, 0.0, z))
        vs = [
            bm.verts.new(p(u0, v0, z0)), bm.verts.new(p(u1, v0, z0)),
            bm.verts.new(p(u1, v1, z0)), bm.verts.new(p(u0, v1, z0)),
            bm.verts.new(p(u0, v0, z1)), bm.verts.new(p(u1, v0, z1)),
            bm.verts.new(p(u1, v1, z1)), bm.verts.new(p(u0, v1, z1)),
        ]
        for f in [
            (vs[0], vs[3], vs[2], vs[1]),
            (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]),
            (vs[1], vs[2], vs[6], vs[5]),
            (vs[2], vs[3], vs[7], vs[6]),
            (vs[3], vs[0], vs[4], vs[7]),
        ]:
            bm.faces.new(f)

    def prism_z(self, grp, mat_key, pts_2d, z0, z1):
        """Extrude a clean 2D CCW polygon from z0 to z1."""
        if z1 <= z0 + 1e-5 or len(pts_2d) < 3:
            return
        bm = self._get(grp, mat_key)
        # Ensure CCW orientation
        area2 = sum(pts_2d[i][0] * pts_2d[(i + 1) % len(pts_2d)][1] -
                    pts_2d[(i + 1) % len(pts_2d)][0] * pts_2d[i][1] for i in range(len(pts_2d)))
        pts = list(pts_2d) if area2 > 0 else list(reversed(pts_2d))
        bot = [bm.verts.new((x, y, z0)) for x, y in pts]
        top = [bm.verts.new((x, y, z1)) for x, y in pts]
        bm.faces.new(list(reversed(bot)))
        bm.faces.new(top)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((bot[i], bot[j], top[j], top[i]))

    def cyl(self, grp, mat_key, cx, cy, z0, z1, r, segs=20, r_top=None):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        bm = self._get(grp, mat_key)
        bot = []
        top = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            bot.append(bm.verts.new((cx + r * ca, cy + r * sa, z0)))
            top.append(bm.verts.new((cx + rt * ca, cy + rt * sa, z1)))
        bm.faces.new(list(reversed(bot)))
        bm.faces.new(top)
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((bot[i], bot[j], top[j], top[i]))
            f.smooth = True

    def quad_uv(self, grp, mat_key, p0, p1, p2, p3):
        """Single textured quad with exact (0,0)-(1,0)-(1,1)-(0,1) UVs (normal = (p1-p0)x(p3-p0))."""
        bm = self._get(grp, mat_key)
        uv_lay = bm.loops.layers.uv.verify()
        vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = bm.faces.new(vs)
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for lp, uv in zip(f.loops, uvs):
            lp[uv_lay].uv = uv

    def quad_3d(self, grp, mat_key, pts8):
        """Arbitrary hexahedron from 8 corners: 4 bottom CCW + 4 top CCW."""
        bm = self._get(grp, mat_key)
        vs = [bm.verts.new(p) for p in pts8]
        for f in [
            (vs[0], vs[3], vs[2], vs[1]),
            (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]),
            (vs[1], vs[2], vs[6], vs[5]),
            (vs[2], vs[3], vs[7], vs[6]),
            (vs[3], vs[0], vs[4], vs[7]),
        ]:
            bm.faces.new(f)

    def flush(self):
        created = []
        for (grp, mat_key), bm in sorted(self.bms.items()):
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            name = f"FPH_{grp}_{mat_key}"
            mesh = bpy.data.meshes.new(name + "_Mesh")
            bm.to_mesh(mesh)
            bm.free()
            mesh.materials.append(MATS[mat_key])
            obj = bpy.data.objects.new(name, mesh)
            obj.parent = self.root
            self.col.objects.link(obj)
            created.append(obj)
        return created


# ---------------------------------------------------------------------------
# True Punched Exterior Masonry Wall + Recessed 2-Part Window + Interior Drywall Liner
# ---------------------------------------------------------------------------
def build_punched_wall_y(mg, grp, y_out, y_in, x_min, x_max, z_bot, z_top, openings, add_liner=True):
    """Build a wall running along X (facing +Y if y_out > y_in, or -Y if y_out < y_in).
    Guarantees ZERO overlapping faces between brick, sill, frame, glass, and drywall liner!
    """
    sgn = 1.0 if y_out > y_in else -1.0
    brick_t = 0.24
    y_brk_in = y_out - sgn * brick_t
    y_min_b, y_max_b = min(y_out, y_brk_in), max(y_out, y_brk_in)
    y_dry_out = y_brk_in - sgn * 0.012
    y_min_d, y_max_d = min(y_in, y_dry_out), max(y_in, y_dry_out)
    z_top_d = min(z_top, Z_ROOF - 0.25)  # drywall liner strictly stays indoors below roof deck!

    ops = sorted(openings, key=lambda o: (o[0] - o[1] / 2.0, o[2]))
    xs = [x_min, x_max]
    for xc, w, z0, z1, kind in ops:
        a = max(x_min, xc - w / 2.0)
        b = min(x_max, xc + w / 2.0)
        if b > a + 0.02:
            xs.extend([a, b])
    xs = sorted(set(round(v, 4) for v in xs))

    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        if xb - xa < 0.01:
            continue
        xm = 0.5 * (xa + xb)
        col_ops = sorted([(z0, z1, kind) for xc, w, z0, z1, kind in ops if (xc - w / 2.0) <= xm <= (xc + w / 2.0)])
        zc = z_bot
        for z0, z1, kind in col_ops:
            sill_drop = 0.095 if kind == "win" else 0.0
            z0c = max(z_bot, z0 - sill_drop)
            z1c = min(z_top, z1)
            if z0c > zc + 0.01:
                mg.box(grp, "brick", xa, xb, y_min_b, y_max_b, zc, z0c)
                if add_liner and abs(y_max_d - y_min_d) > 0.02 and min(z0c, z_top_d) > zc + 0.01:
                    dxa, dxb = max(xa, x_min + 0.285), min(xb, x_max - 0.285)
                    if dxb > dxa + 0.01:
                        mg.box(grp + "_Int", "drywall", dxa, dxb, y_min_d, y_max_d, zc, min(z0c, z_top_d))
            zc = max(zc, z1c)
        if z_top > zc + 0.01:
            mg.box(grp, "brick", xa, xb, y_min_b, y_max_b, zc, z_top)
            if add_liner and abs(y_max_d - y_min_d) > 0.02 and z_top_d > zc + 0.01:
                dxa, dxb = max(xa, x_min + 0.285), min(xb, x_max - 0.285)
                if dxb > dxa + 0.01:
                    mg.box(grp + "_Int", "drywall", dxa, dxb, y_min_d, y_max_d, zc, z_top_d)
    for xc, w, z0, z1, kind in ops:
        xa = max(x_min, xc - w / 2.0)
        xb = min(x_max, xc + w / 2.0)
        z0c = max(z_bot, z0)
        z1c = min(z_top, z1)
        if xb > xa + 0.05 and z1c > z0c + 0.05:
            _add_window_unit_y(mg, grp, xa, xb, z0c, z1c, y_out, y_in, sgn, kind, add_liner)


def _add_window_unit_y(mg, grp, xa, xb, z0, z1, y_out, y_in, sgn, kind, add_liner):
    # Cast-stone projecting sill sits cleanly in its dedicated pocket [z0-0.095..z0-0.008]
    sill_h = 0.095 if kind == "win" else 0.0
    if sill_h > 0.0:
        ys0 = y_out + sgn * 0.055
        ys1 = y_out - sgn * 0.22
        mg.box(grp + "_Trim", "limestone", xa - 0.04, xb + 0.04, min(ys0, ys1), max(ys0, ys1), z0 - sill_h + 0.008, z0 - 0.008)
    # Recessed champagne-silver window frame
    yf_o = y_out - sgn * 0.11
    yf_i = y_out - sgn * 0.20
    y0f, y1f = min(yf_o, yf_i), max(yf_o, yf_i)
    ft = 0.055
    # Perimeter frame members (non-overlapping corners)
    mg.box(grp + "_Frame", "champagne", xa + 0.008, xb - 0.008, y0f, y1f, z0 + 0.008, z0 + ft)
    mg.box(grp + "_Frame", "champagne", xa + 0.008, xb - 0.008, y0f, y1f, z1 - ft, z1 - 0.008)
    mg.box(grp + "_Frame", "champagne", xa + 0.008, xa + ft, y0f, y1f, z0 + ft + 0.004, z1 - ft - 0.004)
    mg.box(grp + "_Frame", "champagne", xb - ft, xb - 0.008, y0f, y1f, z0 + ft + 0.004, z1 - ft - 0.004)
    # Asymmetric vertical mullion (62% main sash + 38% operable vent matching sv_01..03)
    if kind == "win" and (xb - xa) > 1.05:
        xm = xa + (xb - xa) * 0.62
        mw = 0.022
        mg.box(grp + "_Frame", "champagne", xm - mw, xm + mw, y0f + 0.005, y1f - 0.005, z0 + ft + 0.004, z1 - ft - 0.004)
        # Two clean glass panes (no overlap with mullion)
        yg = 0.5 * (y0f + y1f)
        mg.box(grp + "_Glass", "glass", xa + ft + 0.004, xm - mw - 0.004, yg - 0.009, yg + 0.009, z0 + ft + 0.004, z1 - ft - 0.004)
        mg.box(grp + "_Glass", "glass", xm + mw + 0.004, xb - ft - 0.004, yg - 0.009, yg + 0.009, z0 + ft + 0.004, z1 - ft - 0.004)
    else:
        yg = 0.5 * (y0f + y1f)
        mg.box(grp + "_Glass", "glass", xa + ft + 0.004, xb - ft - 0.004, yg - 0.009, yg + 0.009, z0 + ft + 0.004, z1 - ft - 0.004)
    # Finished smooth interior drywall jamb cheeks & deep sill (zero raw brick visible indoors!)
    if add_liner:
        yc_o = y_out - sgn * 0.21
        yc_i = y_in
        y0c, y1c = min(yc_o, yc_i), max(yc_o, yc_i)
        if y1c - y0c > 0.02:
            # Interior drywall sill & head & side returns
            mg.box(grp + "_Int", "drywall", xa + 0.008, xb - 0.008, y0c, y1c, z0 + 0.008, z0 + 0.032)
            mg.box(grp + "_Int", "drywall", xa + 0.008, xb - 0.008, y0c, y1c, z1 - 0.032, z1 - 0.008)
            mg.box(grp + "_Int", "drywall", xa + 0.008, xa + 0.032, y0c, y1c, z0 + 0.036, z1 - 0.036)
            mg.box(grp + "_Int", "drywall", xb - 0.032, xb - 0.008, y0c, y1c, z0 + 0.036, z1 - 0.036)


def build_punched_wall_x(mg, grp, x_out, x_in, y_min, y_max, z_bot, z_top, openings, add_liner=True):
    """Build a wall running along Y (facing +X if x_out > x_in, or -X if x_out < x_in)."""
    sgn = 1.0 if x_out > x_in else -1.0
    brick_t = 0.24
    x_brk_in = x_out - sgn * brick_t
    x_min_b, x_max_b = min(x_out, x_brk_in), max(x_out, x_brk_in)
    x_dry_out = x_brk_in - sgn * 0.012
    x_min_d, x_max_d = min(x_in, x_dry_out), max(x_in, x_dry_out)
    z_top_d = min(z_top, Z_ROOF - 0.25)

    ops = sorted(openings, key=lambda o: (o[0] - o[1] / 2.0, o[2]))
    ys = [y_min, y_max]
    for yc, w, z0, z1, kind in ops:
        a = max(y_min, yc - w / 2.0)
        b = min(y_max, yc + w / 2.0)
        if b > a + 0.02:
            ys.extend([a, b])
    ys = sorted(set(round(v, 4) for v in ys))

    for i in range(len(ys) - 1):
        ya, yb = ys[i], ys[i + 1]
        if yb - ya < 0.01:
            continue
        ym = 0.5 * (ya + yb)
        col_ops = sorted([(z0, z1, kind) for yc, w, z0, z1, kind in ops if (yc - w / 2.0) <= ym <= (yc + w / 2.0)])
        zc = z_bot
        for z0, z1, kind in col_ops:
            sill_drop = 0.095 if kind == "win" else 0.0
            z0c = max(z_bot, z0 - sill_drop)
            z1c = min(z_top, z1)
            if z0c > zc + 0.01:
                mg.box(grp, "brick", x_min_b, x_max_b, ya, yb, zc, z0c)
                if add_liner and abs(x_max_d - x_min_d) > 0.02 and min(z0c, z_top_d) > zc + 0.01:
                    mg.box(grp + "_Int", "drywall", x_min_d, x_max_d, ya, yb, zc, min(z0c, z_top_d))
            zc = max(zc, z1c)
        if z_top > zc + 0.01:
            mg.box(grp, "brick", x_min_b, x_max_b, ya, yb, zc, z_top)
            if add_liner and abs(x_max_d - x_min_d) > 0.02 and z_top_d > zc + 0.01:
                mg.box(grp + "_Int", "drywall", x_min_d, x_max_d, ya, yb, zc, z_top_d)
    for yc, w, z0, z1, kind in ops:
        ya = max(y_min, yc - w / 2.0)
        yb = min(y_max, yc + w / 2.0)
        z0c = max(z_bot, z0)
        z1c = min(z_top, z1)
        if yb > ya + 0.05 and z1c > z0c + 0.05:
            _add_window_unit_x(mg, grp, ya, yb, z0c, z1c, x_out, x_in, sgn, kind, add_liner)


def _add_window_unit_x(mg, grp, ya, yb, z0, z1, x_out, x_in, sgn, kind, add_liner):
    sill_h = 0.095 if kind == "win" else 0.0
    if sill_h > 0.0:
        xs0 = x_out + sgn * 0.055
        xs1 = x_out - sgn * 0.22
        mg.box(grp + "_Trim", "limestone", min(xs0, xs1), max(xs0, xs1), ya - 0.04, yb + 0.04, z0 - sill_h + 0.008, z0 - 0.008)
    xf_o = x_out - sgn * 0.11
    xf_i = x_out - sgn * 0.20
    x0f, x1f = min(xf_o, xf_i), max(xf_o, xf_i)
    ft = 0.055
    mg.box(grp + "_Frame", "champagne", x0f, x1f, ya + 0.008, yb - 0.008, z0 + 0.008, z0 + ft)
    mg.box(grp + "_Frame", "champagne", x0f, x1f, ya + 0.008, yb - 0.008, z1 - ft, z1 - 0.008)
    mg.box(grp + "_Frame", "champagne", x0f, x1f, ya + 0.008, ya + ft, z0 + ft + 0.004, z1 - ft - 0.004)
    mg.box(grp + "_Frame", "champagne", x0f, x1f, yb - ft, yb - 0.008, z0 + ft + 0.004, z1 - ft - 0.004)
    if kind == "win" and (yb - ya) > 1.05:
        ym = ya + (yb - ya) * 0.62
        mw = 0.022
        mg.box(grp + "_Frame", "champagne", x0f + 0.005, x1f - 0.005, ym - mw, ym + mw, z0 + ft + 0.004, z1 - ft - 0.004)
        xg = 0.5 * (x0f + x1f)
        mg.box(grp + "_Glass", "glass", xg - 0.009, xg + 0.009, ya + ft + 0.004, ym - mw - 0.004, z0 + ft + 0.004, z1 - ft - 0.004)
        mg.box(grp + "_Glass", "glass", xg - 0.009, xg + 0.009, ym + mw + 0.004, yb - ft - 0.004, z0 + ft + 0.004, z1 - ft - 0.004)
    else:
        xg = 0.5 * (x0f + x1f)
        mg.box(grp + "_Glass", "glass", xg - 0.009, xg + 0.009, ya + ft + 0.004, yb - ft - 0.004, z0 + ft + 0.004, z1 - ft - 0.004)
    if add_liner:
        xc_o = x_out - sgn * 0.21
        xc_i = x_in
        x0c, x1c = min(xc_o, xc_i), max(xc_o, xc_i)
        if x1c - x0c > 0.02:
            mg.box(grp + "_Int", "drywall", x0c, x1c, ya + 0.008, yb - 0.008, z0 + 0.008, z0 + 0.032)
            mg.box(grp + "_Int", "drywall", x0c, x1c, ya + 0.008, yb - 0.008, z1 - 0.032, z1 - 0.008)
            mg.box(grp + "_Int", "drywall", x0c, x1c, ya + 0.008, ya + 0.032, z0 + 0.036, z1 - 0.036)
            mg.box(grp + "_Int", "drywall", x0c, x1c, yb - 0.032, yb - 0.008, z0 + 0.036, z1 - 0.036)


def add_curtainwall_x(mg, grp, x_c, y0, y1, z0, z1, n_bays, floor_zs=None, door_bay=None, spandrel_h=0.42):
    """Clean non-overlapping champagne curtainwall along Y at X=x_c."""
    mt = 0.042  # half-width of mullions
    md = 0.075  # half-depth of mullions
    # Vertical mullions (full height)
    dy = (y1 - y0) / n_bays
    xs0, xs1 = x_c - md, x_c + md
    for i in range(n_bays + 1):
        ym = y0 + i * dy
        mg.box(grp + "_Mull", "champagne", xs0, xs1, ym - mt, ym + mt, z0, z1)
    # Horizontal floor-line spandrels & top/bottom rails
    bands = sorted(set([z0, z1] + ([z for z in (floor_zs or []) if z0 + 0.3 < z < z1 - 0.3])))
    for bi in range(len(bands) - 1):
        za, zb = bands[bi], bands[bi + 1]
        # bottom rail / spandrel at za, top rail at zb
        z_g0 = za + (0.08 if bi == 0 else spandrel_h * 0.5)
        z_g1 = zb - (0.09 if bi == len(bands) - 2 else spandrel_h * 0.5)
        for i in range(n_bays):
            ya = y0 + i * dy + mt + 0.004
            yb = y0 + (i + 1) * dy - mt - 0.004
            # bottom rail / spandrel
            if bi == 0:
                if door_bay is not None and i in door_bay:
                    # doorway threshold + transom bar at z0+2.35
                    mg.box(grp + "_Mull", "champagne", xs0, xs1, ya, yb, z0 + 2.32, z0 + 2.40)
                    mg.box(grp + "_Glass", "glass", x_c - 0.01, x_c + 0.01, ya + 0.04, yb - 0.04, z0 + 0.14, z0 + 2.28)
                    mg.box(grp + "_Mull", "champagne", xs0 + 0.02, xs1 - 0.02, ya, yb, z0 + 0.01, z0 + 0.13)
                    mg.box(grp + "_Mull", "champagne", xs0 + 0.02, xs1 - 0.02, ya, ya + 0.04, z0 + 0.13, z0 + 2.31)
                    mg.box(grp + "_Mull", "champagne", xs0 + 0.02, xs1 - 0.02, yb - 0.04, yb, z0 + 0.13, z0 + 2.31)
                    mg.box(grp + "_Chrome", "chrome", x_c + md + 0.01, x_c + md + 0.05, ya + 0.14, ya + 0.18, z0 + 0.90, z0 + 1.30)
                    mg.box(grp + "_Glass", "glass", x_c - 0.01, x_c + 0.01, ya, yb, z0 + 2.41, z_g1 - 0.004)
                else:
                    mg.box(grp + "_Mull", "champagne", xs0, xs1, ya, yb, za, z_g0)
                    mg.box(grp + "_Glass", "glass", x_c - 0.01, x_c + 0.01, ya, yb, z_g0 + 0.004, z_g1 - 0.004)
            else:
                mg.box(grp + "_Spandrel", "spandrel", xs0 + 0.008, xs1 - 0.008, ya, yb, za - spandrel_h * 0.5, z_g0)
                mg.box(grp + "_Glass", "glass", x_c - 0.01, x_c + 0.01, ya, yb, z_g0 + 0.004, z_g1 - 0.004)
            if bi == len(bands) - 2:
                mg.box(grp + "_Mull", "champagne", xs0, xs1, ya, yb, z_g1, zb)


def add_curtainwall_y(mg, grp, y_c, x0, x1, z0, z1, n_bays, floor_zs=None, door_bay=None, spandrel_h=0.42):
    """Clean non-overlapping champagne curtainwall along X at Y=y_c."""
    mt = 0.042
    md = 0.075
    dx = (x1 - x0) / n_bays
    ys0, ys1 = y_c - md, y_c + md
    for i in range(n_bays + 1):
        xm = x0 + i * dx
        mg.box(grp + "_Mull", "champagne", xm - mt, xm + mt, ys0, ys1, z0, z1)
    bands = sorted(set([z0, z1] + ([z for z in (floor_zs or []) if z0 + 0.3 < z < z1 - 0.3])))
    for bi in range(len(bands) - 1):
        za, zb = bands[bi], bands[bi + 1]
        z_g0 = za + (0.08 if bi == 0 else spandrel_h * 0.5)
        z_g1 = zb - (0.09 if bi == len(bands) - 2 else spandrel_h * 0.5)
        for i in range(n_bays):
            xa = x0 + i * dx + mt + 0.004
            xb = x0 + (i + 1) * dx - mt - 0.004
            if bi == 0:
                if door_bay is not None and i in door_bay:
                    mg.box(grp + "_Mull", "champagne", xa, xb, ys0, ys1, z0 + 2.32, z0 + 2.40)
                    mg.box(grp + "_Glass", "glass", xa + 0.04, xb - 0.04, y_c - 0.01, y_c + 0.01, z0 + 0.14, z0 + 2.28)
                    mg.box(grp + "_Mull", "champagne", xa, xb, ys0 + 0.02, ys1 - 0.02, z0 + 0.01, z0 + 0.13)
                    mg.box(grp + "_Mull", "champagne", xa, xa + 0.04, ys0 + 0.02, ys1 - 0.02, z0 + 0.13, z0 + 2.31)
                    mg.box(grp + "_Mull", "champagne", xb - 0.04, xb, ys0 + 0.02, ys1 - 0.02, z0 + 0.13, z0 + 2.31)
                    mg.box(grp + "_Chrome", "chrome", xa + 0.14, xa + 0.18, y_c - md - 0.05, y_c - md - 0.01, z0 + 0.90, z0 + 1.30)
                    mg.box(grp + "_Glass", "glass", xa, xb, y_c - 0.01, y_c + 0.01, z0 + 2.41, z_g1 - 0.004)
                else:
                    mg.box(grp + "_Mull", "champagne", xa, xb, ys0, ys1, za, z_g0)
                    mg.box(grp + "_Glass", "glass", xa, xb, y_c - 0.01, y_c + 0.01, z_g0 + 0.004, z_g1 - 0.004)
            else:
                mg.box(grp + "_Spandrel", "spandrel", xa, xb, ys0 + 0.008, ys1 - 0.008, za - spandrel_h * 0.5, z_g0)
                mg.box(grp + "_Glass", "glass", xa, xb, y_c - 0.01, y_c + 0.01, z_g0 + 0.004, z_g1 - 0.004)
            if bi == len(bands) - 2:
                mg.box(grp + "_Mull", "champagne", xa, xb, ys0, ys1, z_g1, zb)


# ---------------------------------------------------------------------------
# PART 2: Structural Slabs, Exterior Masonry & Curtainwall, Angled Tower,
#         Skybridge, Precast Core, Rooftop HVAC Wells, and Site Apron
# ---------------------------------------------------------------------------
# Shared exact notched floor polygons (strictly inset 0.28 m inside exterior brick walls!)
POLY_NW = [
    (-34.72,  3.83), (-25.53,  3.83), (-25.53,  5.78),
    (  5.48,  5.78), ( 15.80,  5.78), ( 15.80, 13.86),
    ( 22.22, 13.86), ( 22.22, 48.87), (  3.52, 48.87),
    (  3.52, 39.48), (  5.48, 39.48), (  5.48, 22.52),
    (-34.72, 22.52),
]
POLY_S = [
    ( 5.38, -46.32), (11.43, -46.32), (11.43, -48.57),
    (22.12, -48.57), (22.12,  -4.83), (10.35,  -4.83),
    (10.35, -15.30), ( 5.38, -15.30),
]

def build_slabs_and_roofs(mg):
    """Single clean non-self-intersecting 2D floor polygons per wing (0 overlapping slabs!)."""
    poly_nw = POLY_NW
    poly_s = POLY_S
    # Structural floor slabs for 1F..6F + Roof deck
    for fi, zf in enumerate(Z_FLOORS):
        z0 = -0.14 if fi == 0 else zf - SLAB_T
        z1 = -0.02 if fi == 0 else zf - 0.022
        mg.prism_z(f"Slab_NW_F{fi+1}", "precast", poly_nw, z0, z1)
        mg.prism_z(f"Slab_S_F{fi+1}", "precast", poly_s, z0, z1)
        # Note: Stairwell A landing/floor corridor slab (east strip of stair tower, leaving stair opening clear)
        if fi == 0:
            mg.box("Slab_Core_F1", "precast", 4.70, 10.34, -10.10, -4.70, -0.14, -0.02)
        else:
            # Elevator lobby landing beside stair flights (X = 8.45..10.28, cleanly clear of Breezeway header!)
            mg.box(f"Slab_Core_F{fi+1}", "precast", 8.45, 10.28, -10.10, -4.70, zf - SLAB_T, zf - 0.022)

    # White TPO Roof Membrane Decks (strictly inset inside parapet walls at Z = 22.20..22.36)
    mg.prism_z("Roof_NW", "roof_tpo", poly_nw, Z_ROOF - 0.24, Z_ROOF)
    mg.prism_z("Roof_S", "roof_tpo", poly_s, Z_ROOF - 0.24, Z_ROOF)
    # Skybridge roof (2F..6F)
    mg.box("Roof_Bridge", "roof_tpo", 10.38, 15.77, -4.45, 5.40, Z_ROOF - 0.20, Z_ROOF)


def _add_vert_glass_bay_x(mg, grp, x_out, x_in, y0, y1, z_bot, z_top, sgn, has_spandrel_side=True):
    """5-story vertical glazed architectural bay on an X-facing brick facade (NE/SE corners, matching G2/sv_01/sv_04)."""
    # Surround champagne frame border
    ft = 0.14
    xf0 = min(x_out + sgn * 0.04, x_out - sgn * 0.20)
    xf1 = max(x_out + sgn * 0.04, x_out - sgn * 0.20)
    mg.box(grp + "_VBayF", "champagne", xf0, xf1, y0, y0 + ft, z_bot, z_top)
    mg.box(grp + "_VBayF", "champagne", xf0, xf1, y1 - ft, y1, z_bot, z_top)
    mg.box(grp + "_VBayF", "champagne", xf0, xf1, y0 + ft + 0.005, y1 - ft - 0.005, z_bot, z_bot + ft)
    mg.box(grp + "_VBayF", "champagne", xf0, xf1, y0 + ft + 0.005, y1 - ft - 0.005, z_top - ft, z_top)
    # Horizontal floor-line spandrels at 3F..6F
    for zf in Z_FLOORS[2:]:
        mg.box(grp + "_VBayS", "champagne", xf0, xf1, y0 + ft + 0.005, y1 - ft - 0.005, zf - 0.22, zf + 0.22)
    # Split into wide glazed section (68%) + narrow champagne spandrel/sidelite (32%)
    ym = y0 + (y1 - y0) * 0.68
    xg = x_out - sgn * 0.10
    for fi in range(1, 6):
        za = Z_FLOORS[fi] + (ft + 0.006 if fi == 1 else 0.226)
        zb = (z_top - ft - 0.006) if fi == 5 else (Z_FLOORS[fi + 1] - 0.226)
        # Vertical mullion divider
        mg.box(grp + "_VBayF", "champagne", xf0 + 0.01, xf1 - 0.01, ym - 0.04, ym + 0.04, za, zb)
        # Main clear glass pane
        mg.box(grp + "_VBayG", "glass", xg - 0.01, xg + 0.01, y0 + ft + 0.008, ym - 0.046, za, zb)
        if has_spandrel_side:
            # Narrow opaque champagne accent panel (matches sv_01/G2 right strip!)
            mg.box(grp + "_VBayP", "spandrel", xg - 0.025, xg + 0.025, ym + 0.046, y1 - ft - 0.008, za, zb)
        else:
            mg.box(grp + "_VBayG", "glass", xg - 0.01, xg + 0.01, ym + 0.046, y1 - ft - 0.008, za, zb)


def _add_proj_end_glass_bay_y(mg, grp, y_wall, y_proj, x0, x1, z_bot, z_top):
    """Projecting central 5-story vertical glazed bay on North End facade (G2/sv_05, GIS v19..v20)."""
    # Side champagne cheeks projecting outward from y_wall to y_proj
    y0, y1 = min(y_wall, y_proj), max(y_wall, y_proj)
    mg.box(grp + "_PBayF", "champagne", x0, x0 + 0.14, y0, y1, z_bot, z_top)
    mg.box(grp + "_PBayF", "champagne", x1 - 0.14, x1, y0, y1, z_bot, z_top)
    # Bottom soffit & top cap
    mg.box(grp + "_PBayF", "champagne", x0 + 0.145, x1 - 0.145, y0, y1, z_bot, z_bot + 0.16)
    mg.box(grp + "_PBayF", "champagne", x0 + 0.145, x1 - 0.145, y0, y1, z_top - 0.18, z_top)
    # Floor-line spandrels & center mullion + glass on front plane
    yf = y_proj - 0.08 if y_proj > y_wall else y_proj + 0.08
    xm = 0.5 * (x0 + x1)
    for zf in Z_FLOORS[2:]:
        mg.box(grp + "_PBayS", "champagne", x0 + 0.145, x1 - 0.145, yf - 0.07, yf + 0.07, zf - 0.22, zf + 0.22)
    for fi in range(1, 6):
        za = Z_FLOORS[fi] + (0.166 if fi == 1 else 0.226)
        zb = (z_top - 0.186) if fi == 5 else (Z_FLOORS[fi + 1] - 0.226)
        mg.box(grp + "_PBayF", "champagne", xm - 0.035, xm + 0.035, yf - 0.06, yf + 0.06, za, zb)
        mg.box(grp + "_PBayG", "glass", x0 + 0.15, xm - 0.04, yf - 0.01, yf + 0.01, za, zb)
        mg.box(grp + "_PBayG", "glass", xm + 0.04, x1 - 0.15, yf - 0.01, yf + 0.01, za, zb)


def _add_proj_end_glass_bay_x(mg, grp, x_wall, x_proj, y0, y1, z_bot, z_top):
    """Projecting central 5-story vertical glazed bay on West End facade (sv_08, GIS v06..v07)."""
    x0, x1 = min(x_wall, x_proj), max(x_wall, x_proj)
    mg.box(grp + "_PBayF", "champagne", x0, x1, y0, y0 + 0.14, z_bot, z_top)
    mg.box(grp + "_PBayF", "champagne", x0, x1, y1 - 0.14, y1, z_bot, z_top)
    mg.box(grp + "_PBayF", "champagne", x0, x1, y0 + 0.145, y1 - 0.145, z_bot, z_bot + 0.16)
    mg.box(grp + "_PBayF", "champagne", x0, x1, y0 + 0.145, y1 - 0.145, z_top - 0.18, z_top)
    xf = x_proj + 0.08 if x_proj < x_wall else x_proj - 0.08
    ym = 0.5 * (y0 + y1)
    for zf in Z_FLOORS[2:]:
        mg.box(grp + "_PBayS", "champagne", xf - 0.07, xf + 0.07, y0 + 0.145, y1 - 0.145, zf - 0.22, zf + 0.22)
    for fi in range(1, 6):
        za = Z_FLOORS[fi] + (0.166 if fi == 1 else 0.226)
        zb = (z_top - 0.186) if fi == 5 else (Z_FLOORS[fi + 1] - 0.226)
        mg.box(grp + "_PBayF", "champagne", xf - 0.06, xf + 0.06, ym - 0.035, ym + 0.035, za, zb)
        mg.box(grp + "_PBayG", "glass", xf - 0.01, xf + 0.01, y0 + 0.15, ym - 0.04, za, zb)
        mg.box(grp + "_PBayG", "glass", xf - 0.01, xf + 0.01, ym + 0.04, y1 - 0.15, za, zb)


def build_exterior_walls(mg):
    """Build all true-punched brick walls, vertical glazed corner/end bays, 1F storefronts & canopies, and stone trim."""
    res_win_w = 1.44
    res_z_off = (0.86, 2.74)  # sill +0.86 m, head +2.74 m on every residential floor (1.88 m tall!)

    # =========================================================================
    # 1. EASTWING_NORTH — EAST FACADE (N. Russell Street, X = 22.50, Y = 12.82..49.15)
    # =========================================================================
    # Upper 2F..6F + parapet: Y = 12.82..43.80 (8 punched bays) + Y = 47.40..49.15 (corner brick pier)
    # Vertical NE glazed bay occupies Y = 43.80..47.40 on 2F..6F (Z = 4.20..22.20)
    ops_en_e = []
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for yc in [16.0, 19.6, 23.2, 26.8, 30.4, 34.0, 37.6, 41.2]:
            ops_en_e.append((yc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_x(mg, "Ext_EN_East_Up", 22.50, 22.22, 12.82, 43.80, 4.20, Z_PARAPET, ops_en_e)
    build_punched_wall_x(mg, "Ext_EN_East_NEPier", 22.50, 22.22, 47.40, 48.905, 4.20, Z_PARAPET, [])
    # Parapet brick above NE vertical glazed bay
    build_punched_wall_x(mg, "Ext_EN_East_NEPar", 22.50, 22.22, 43.80, 47.40, 22.20, Z_PARAPET, [], add_liner=False)
    _add_vert_glass_bay_x(mg, "Ext_EN_NEBay", 22.50, 22.22, 43.80, 47.40, 4.20, 22.20, +1.0, has_spandrel_side=True)

    # 1F EastWing_North East: brick pier Y[12.82..16.50] + Storefront Y[16.50..41.20] + brick w/ 2 tall windows Y[41.20..48.905]
    build_punched_wall_x(mg, "Ext_EN_East_1F_S", 22.50, 22.22, 12.82, 16.50, 0.0, 4.18, [])
    add_curtainwall_x(mg, "Ext_EN_East_1F_Store", 22.36, 16.52, 41.18, 0.04, 3.72, 12, door_bay={10})
    # Projecting champagne metal canopy fascia proudly outside brick face (0 SAT!)
    mg.box("Ext_EN_East_Canopy", "champagne", 22.51, 23.15, 16.45, 41.25, 3.73, 4.18)
    ops_en_e1n = [(44.0, 1.35, 0.35, 3.55, "tall1f"), (46.8, 1.35, 0.35, 3.55, "tall1f")]
    build_punched_wall_x(mg, "Ext_EN_East_1F_N", 22.50, 22.22, 41.20, 48.905, 0.0, 4.18, ops_en_e1n)

    # =========================================================================
    # 2. EASTWING_NORTH — NORTH END FACADE (Y = 49.15, X = 3.24..22.50, G2/sv_05)
    # =========================================================================
    # West of central bay: X = 3.24..11.35 (2 bays on 2F..6F + 1 tall 1F window near NW corner)
    ops_en_nw = [(5.60, 1.35, 0.35, 3.55, "tall1f")]
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for xc in [5.60, 8.90]:
            ops_en_nw.append((xc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_y(mg, "Ext_EN_North_W", 49.15, 48.87, 3.24, 11.35, 0.0, Z_PARAPET, ops_en_nw)

    # East of central bay: X = 14.45..22.50 (2 bays on 2F..6F, solid 1F brick w/ bike racks in front)
    ops_en_ne = []
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for xc in [16.80, 20.10]:
            ops_en_ne.append((xc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_y(mg, "Ext_EN_North_E", 49.15, 48.87, 14.45, 22.50, 0.0, Z_PARAPET, ops_en_ne)

    # Central North Bay X = 11.35..14.45: 1F glazed double-door exit vestibule (y_c=48.97 -> 25 mm clear of drywall!)
    add_curtainwall_y(mg, "Ext_EN_North_1FVest", 48.97, 11.37, 14.43, 0.04, 3.72, 3, door_bay={1})
    mg.box("Ext_EN_North_Canopy", "champagne", 11.25, 14.55, 49.16, 49.62, 3.73, 4.18)
    _add_proj_end_glass_bay_y(mg, "Ext_EN_North_PBay", 49.15, 49.57, 11.35, 14.45, 4.20, 22.20)
    build_punched_wall_y(mg, "Ext_EN_North_Par", 49.15, 48.87, 11.35, 14.45, 22.20, Z_PARAPET, [], add_liner=False)

    # =========================================================================
    # 3. EASTWING_NORTH — WEST FACADE & NW STEP-OUT (trimmed cleanly at Y-wall corners!)
    # =========================================================================
    ops_en_wnw = [(44.2, 1.40, 0.80, 3.45, "tall1f")]
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for yc in [42.2, 45.8]:
            ops_en_wnw.append((yc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_x(mg, "Ext_EN_West_NW", 3.24, 3.52, 39.445, 48.905, 0.0, Z_PARAPET, ops_en_wnw)
    # South return cheek of NW step-out (Y = 39.20, X = 3.24..5.48)
    build_punched_wall_y(mg, "Ext_EN_West_Step", 39.20, 39.48, 3.24, 5.48, 0.0, Z_PARAPET, [])

    ops_en_wm = [(28.0, 1.40, 0.80, 3.45, "tall1f"), (34.0, 1.40, 0.80, 3.45, "tall1f")]
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for yc in [26.4, 30.0, 33.6, 37.2]:
            ops_en_wm.append((yc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_x(mg, "Ext_EN_West_Mid", 5.20, 5.48, 22.805, 39.195, 0.0, Z_PARAPET, ops_en_wm)

    # =========================================================================
    # 4. WESTWING — NORTH, WEST END, AND SOUTH COURTYARD FACADES (G4, sv_08)
    # =========================================================================
    ops_ww_n = [(-28.4, 1.40, 1.10, 3.30, "tall1f"), (-17.0, 1.40, 1.10, 3.30, "tall1f"),
                (-5.6, 1.40, 1.10, 3.30, "tall1f"), (1.8, 1.40, 1.10, 3.30, "tall1f")]
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for xc in [-32.2, -28.4, -24.6, -20.8, -17.0, -13.2, -9.4, -5.6, -1.8, 2.0]:
            ops_ww_n.append((xc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_y(mg, "Ext_WW_North", 22.80, 22.52, -35.00, 5.48, 0.0, Z_PARAPET, ops_ww_n)

    # WestWing West End (watertight 2 mm behind Y-wall masonry backs -> 0 corner seam & 0 SAT!)
    ops_ww_ws = [(6.2, 1.35, 0.35, 3.55, "tall1f")]
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for yc in [5.90, 9.20]:
            ops_ww_ws.append((yc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_x(mg, "Ext_WW_West_S", -35.00, -34.72, 3.795, 11.65, 0.0, Z_PARAPET, ops_ww_ws)

    ops_ww_wn = [(20.2, 1.35, 0.35, 3.55, "tall1f")]
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for yc in [17.20, 20.50]:
            ops_ww_wn.append((yc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_x(mg, "Ext_WW_West_N", -35.00, -34.72, 14.75, 22.555, 0.0, Z_PARAPET, ops_ww_wn)

    # Central West projecting 5-story glazed bay (x_c=-34.82 -> 25 mm clear of drywall!)
    add_curtainwall_x(mg, "Ext_WW_West_1FVest", -34.82, 11.67, 14.73, 0.04, 3.72, 3, door_bay={1})
    mg.box("Ext_WW_West_Canopy", "champagne", -35.46, -35.01, 11.55, 14.85, 3.73, 4.18)
    _add_proj_end_glass_bay_x(mg, "Ext_WW_West_PBay", -35.00, -35.41, 11.65, 14.75, 4.20, 22.20)
    build_punched_wall_x(mg, "Ext_WW_West_Par", -35.00, -34.72, 11.65, 14.75, 22.20, Z_PARAPET, [], add_liner=False)

    # WestWing South Courtyard Facade (SW step-out Y=3.55 on X[-35.00..-25.25], main Y=5.50 on X[-25.25..10.25])
    ops_ww_sw = []
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for xc in [-32.0, -28.2]:
            ops_ww_sw.append((xc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_y(mg, "Ext_WW_SW_Up", 3.55, 3.83, -35.00, -25.25, 4.20, Z_PARAPET, ops_ww_sw)
    build_punched_wall_y(mg, "Ext_WW_SW_1FW", 3.55, 3.83, -35.00, -32.80, 0.0, 4.18, [])
    add_curtainwall_y(mg, "Ext_WW_SW_1FStore", 3.69, -32.78, -25.54, 0.04, 3.72, 4)
    mg.box("Ext_WW_SW_Canopy", "champagne", -32.85, -25.26, 2.95, 3.54, 3.73, 4.18)
    # East return cheek of SW step-out (trimmed cleanly Y=3.84..5.49 -> 0 corner overlap!)
    build_punched_wall_x(mg, "Ext_WW_SW_Cheek", -25.25, -25.53, 3.84, 5.49, 0.0, Z_PARAPET, [])

    # Main WestWing South Courtyard Wall (Y = 5.50, X = -25.53..10.25)
    ops_ww_s = []
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for xc in [-22.2, -18.6, -15.0, -11.4, -7.8, -4.2, -0.6, 3.0, 7.2]:
            ops_ww_s.append((xc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_y(mg, "Ext_WW_South_Up", 5.50, 5.78, -25.53, 10.25, 4.20, Z_PARAPET, ops_ww_s)
    add_curtainwall_y(mg, "Ext_WW_South_1FStore", 5.64, -25.22, 10.18, 0.04, 3.72, 18, door_bay={4, 11, 16})
    mg.box("Ext_WW_South_Canopy", "champagne", -25.24, 10.22, 4.85, 5.49, 3.73, 4.18)

    # Breezeway north soffit wall at 1F (cleanly separated from WW storefront at X=10.26..15.86!)
    add_curtainwall_y(mg, "Ext_Breeze_N_1F", 5.64, 10.32, 15.84, 0.04, 3.72, 3, door_bay={1})
    mg.box("Ext_Breeze_N_Header", "champagne", 10.30, 15.86, 5.52, 5.76, 3.73, 4.18)

    # =========================================================================
    # 5. EASTWING_SOUTH — EAST, SOUTH END, WEST COURTYARD, & PRECAST CORE
    # =========================================================================
    ops_es_e = []
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for yc in [-8.0, -11.6, -15.2, -18.8, -22.4, -26.0, -29.6, -33.2, -36.8, -40.4]:
            ops_es_e.append((yc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_x(mg, "Ext_ES_East_Up", 22.40, 22.12, -43.20, -4.795, 4.20, Z_PARAPET, ops_es_e)
    build_punched_wall_x(mg, "Ext_ES_East_SEPier", 22.40, 22.12, -48.605, -46.80, 4.20, Z_PARAPET, [])
    build_punched_wall_x(mg, "Ext_ES_East_SEPar", 22.40, 22.12, -46.80, -43.20, 22.20, Z_PARAPET, [], add_liner=False)
    _add_vert_glass_bay_x(mg, "Ext_ES_SEBay", 22.40, 22.12, -46.80, -43.20, 4.20, 22.20, +1.0, has_spandrel_side=True)

    build_punched_wall_x(mg, "Ext_ES_East_1FN", 22.40, 22.12, -5.80, -4.795, 0.0, 4.18, [])
    add_curtainwall_x(mg, "Ext_ES_East_1FStore", 22.26, -26.48, -5.82, 0.04, 3.72, 10, door_bay={2})
    mg.box("Ext_ES_East_Canopy", "champagne", 22.41, 23.05, -26.55, -5.75, 3.73, 4.18)
    ops_es_e1s = [(-29.5, 1.35, 0.35, 3.55, "tall1f"), (-33.0, 1.35, 0.35, 3.55, "tall1f"), (-36.5, 1.35, 0.35, 3.55, "tall1f")]
    build_punched_wall_x(mg, "Ext_ES_East_1FS", 22.40, 22.12, -48.605, -26.50, 0.0, 4.18, ops_es_e1s)

    # EastWing_South North Return facing Breezeway (Y = -4.55, X = 15.90..22.40)
    ops_es_n = []
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        ops_es_n.append((19.2, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_y(mg, "Ext_ES_North_Up", -4.55, -4.83, 15.90, 22.40, 4.20, Z_PARAPET, ops_es_n)
    add_curtainwall_y(mg, "Ext_ES_North_1F", -4.69, 15.96, 22.10, 0.04, 3.72, 3, door_bay={1})
    mg.box("Ext_ES_North_Canopy", "champagne", 15.92, 22.38, -4.54, -4.18, 3.73, 4.18)
    add_curtainwall_y(mg, "Ext_Breeze_S_1F", -4.69, 10.32, 15.84, 0.04, 3.72, 3, door_bay={1})
    mg.box("Ext_Breeze_S_Header", "champagne", 10.30, 15.86, -4.81, -4.57, 3.73, 4.18)

    # EastWing_South South End (Y = -48.85 on X[11.15..22.40] + recessed SW vertical glass corner at Y = -46.60)
    ops_es_se = []
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for xc in [14.50, 18.60]:
            ops_es_se.append((xc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_y(mg, "Ext_ES_South_E", -48.85, -48.57, 11.15, 22.40, 0.0, Z_PARAPET, ops_es_se)
    # Cheek connecting Y=-48.56 to recessed Y=-46.61 (trimmed cleanly at both Y walls!)
    build_punched_wall_x(mg, "Ext_ES_South_Cheek", 11.15, 11.43, -48.56, -46.61, 0.0, Z_PARAPET, [])
    build_punched_wall_y(mg, "Ext_ES_SW_Brick1F", -46.60, -46.32, 8.60, 11.43, 0.0, 4.18, [])
    add_curtainwall_y(mg, "Ext_ES_SW_1FVest", -46.46, 5.40, 8.56, 0.04, 3.72, 2, door_bay={0})
    mg.box("Ext_ES_SW_Canopy", "champagne", 5.10, 8.65, -46.78, -46.61, 3.73, 4.18)
    add_curtainwall_y(mg, "Ext_ES_SW_UpGlass", -46.50, 5.40, 11.08, 4.20, 22.20, 3, floor_zs=Z_FLOORS[2:])
    build_punched_wall_y(mg, "Ext_ES_SW_Par", -46.60, -46.32, 5.10, 11.43, 22.20, Z_PARAPET, [], add_liner=False)

    # EastWing_South West Courtyard Wall (trimmed cleanly at Y=-46.31..-15.32!)
    ops_es_w = []
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        for yc in [-18.8, -22.4, -26.0, -29.6, -33.2, -36.8, -40.4, -44.0]:
            ops_es_w.append((yc, res_win_w, zf + res_z_off[0], zf + res_z_off[1], "win"))
    build_punched_wall_x(mg, "Ext_ES_West_Up", 5.10, 5.38, -46.31, -15.32, 4.20, Z_PARAPET, ops_es_w)
    build_punched_wall_x(mg, "Ext_ES_West_1FS", 5.10, 5.38, -46.31, -25.50, 0.0, 4.18, [(-31.5, 1.4, 0.8, 3.4, "tall1f")])
    add_curtainwall_x(mg, "Ext_ES_West_1FStore", 5.24, -25.48, -16.22, 0.04, 3.72, 5, door_bay={2})
    mg.box("Ext_ES_West_Canopy", "champagne", 4.55, 5.09, -25.55, -16.15, 3.73, 4.18)
    build_punched_wall_x(mg, "Ext_ES_West_1FN", 5.10, 5.38, -16.20, -15.32, 0.0, 4.18, [])

    # =========================================================================
    # 6. SIGNATURE 6-STORY PRECAST CONCRETE CORE & EXPOSED GLAZED STAIR TOWER (G4!)
    # =========================================================================
    # Hollow shaft stops cleanly at Z = 24.19 below Core_Roof_Cap (24.20..24.60) -> 0 SAT!
    mg.box("Core_Precast_W", "precast", 4.55, 4.95, -15.30, -10.10, 0.0, 24.19)
    mg.box("Core_Precast_S", "precast", 4.96, 10.25, -15.30, -14.90, 0.0, 24.19)
    mg.box("Core_Precast_E", "precast", 9.85, 10.25, -14.89, -10.10, 0.0, 24.19)
    # Architectural precast horizontal reveal grooves on west exterior face (G4)
    for zr in [4.20, 7.80, 11.40, 15.00, 18.60, 22.20]:
        mg.box("Core_Precast_Trim", "limestone", 4.50, 4.54, -15.32, -10.08, zr - 0.06, zr + 0.06)
    # North elevator wall (Y = -10.10, with 2 elevator door openings per floor into the glazed lobby!)
    for fi, zf in enumerate(Z_FLOORS):
        zt = Z_FLOORS[fi + 1] if fi < 5 else 24.20
        # Solid wall left, center mullion, right, and header above 2.25 m elevator doors
        mg.box(f"Core_ElevWall_F{fi+1}", "precast", 4.96, 5.65, -10.45, -10.10, zf, zt)
        mg.box(f"Core_ElevWall_F{fi+1}", "precast", 6.85, 7.65, -10.45, -10.10, zf, zt)
        mg.box(f"Core_ElevWall_F{fi+1}", "precast", 8.85, 9.84, -10.45, -10.10, zf, zt)
        mg.box(f"Core_ElevWall_F{fi+1}", "precast", 5.66, 6.84, -10.45, -10.10, zf + 2.25, zt)
        mg.box(f"Core_ElevWall_F{fi+1}", "precast", 7.66, 8.84, -10.45, -10.10, zf + 2.25, zt)
        # Brushed steel elevator doors & frames
        for ex0, ex1 in [(5.68, 6.82), (7.68, 8.82)]:
            mg.box(f"Core_ElevDoor_F{fi+1}", "hvac_metal", ex0, 0.5*(ex0+ex1)-0.008, -10.22, -10.14, zf + 0.01, zf + 2.22)
            mg.box(f"Core_ElevDoor_F{fi+1}", "hvac_metal", 0.5*(ex0+ex1)+0.008, ex1, -10.22, -10.14, zf + 0.01, zf + 2.22)
            mg.box(f"Core_ElevFrame_F{fi+1}", "dark_metal", ex0 - 0.04, ex0, -10.46, -10.08, zf, zf + 2.24)
            mg.box(f"Core_ElevFrame_F{fi+1}", "dark_metal", ex1, ex1 + 0.04, -10.46, -10.08, zf, zf + 2.24)
    # Precast core roof & exposed stair tower roof cap (Z = 24.20..24.60)
    mg.box("Core_Roof_Cap", "precast", 4.55, 10.25, -15.30, -4.55, 24.20, 24.60)
    # Exposed Glazed Switchback Stairwell Curtainwall (cleanly separated from Precast Core at Y=-10.10!)
    add_curtainwall_x(mg, "Core_Stair_GlassW", 4.63, -10.02, -4.64, 0.04, 24.18, 3, floor_zs=Z_FLOORS[1:], spandrel_h=0.28)
    add_curtainwall_y(mg, "Core_Stair_GlassN", -4.63, 4.74, 10.22, 0.04, 24.18, 3, floor_zs=Z_FLOORS[1:], spandrel_h=0.28)

    # =========================================================================
    # 7. CONTINUOUS LIMESTONE BELT COURSES, WATERTABLE & PARAPET COPING
    # =========================================================================
    # Helper to place clean exterior limestone bands proudly (+0.05 m) outside brick faces without coplanar overlap!
    def band_x(tag, x_face, sgn, y0, y1, z0, z1, th=0.055):
        xa = x_face + sgn * 0.008
        xb = x_face + sgn * (0.008 + th)
        mg.box("Trim_" + tag, "limestone", min(xa, xb), max(xa, xb), y0, y1, z0, z1)
    def band_y(tag, y_face, sgn, x0, x1, z0, z1, th=0.055):
        ya = y_face + sgn * 0.008
        yb = y_face + sgn * (0.008 + th)
        mg.box("Trim_" + tag, "limestone", x0, x1, min(ya, yb), max(ya, yb), z0, z1)

    # Belt between 5F and 6F (Z = 18.44..18.66) + Roof Coping (Z = 22.96..23.14) + 1F-2F Limestone Band (Z = 3.82..4.24)
    # EastWing_North East
    band_x("EN_E_56", 22.50, +1, 12.82, 43.78, 18.44, 18.66)
    band_x("EN_E_56b", 22.50, +1, 47.42, 49.18, 18.44, 18.66)
    band_x("EN_E_12", 22.50, +1, 41.26, 49.18, 3.82, 4.18)
    band_x("EN_E_12s", 22.50, +1, 13.85, 16.44, 3.82, 4.18)
    # EastWing_North North
    band_y("EN_N_56w", 49.15, +1, 3.20, 11.33, 18.44, 18.66)
    band_y("EN_N_56e", 49.15, +1, 14.47, 22.54, 18.44, 18.66)
    band_y("EN_N_12w", 49.15, +1, 3.20, 11.24, 3.82, 4.24)
    band_y("EN_N_12e", 49.15, +1, 14.56, 22.54, 3.82, 4.24)
    # WestWing North & West & South
    band_y("WW_N_56", 22.80, +1, -35.04, 5.20, 18.44, 18.66)
    band_y("WW_N_12", 22.80, +1, -35.04, 5.20, 3.82, 4.24)
    band_x("WW_W_56s", -35.00, -1, 3.52, 11.63, 18.44, 18.66)
    band_x("WW_W_56n", -35.00, -1, 14.77, 22.84, 18.44, 18.66)
    band_x("WW_W_12s", -35.00, -1, 3.52, 11.54, 3.82, 4.24)
    band_x("WW_W_12n", -35.00, -1, 14.86, 22.84, 3.82, 4.24)
    band_y("WW_S_56", 5.50, -1, -25.25, 10.25, 18.44, 18.66)
    band_y("WW_SW_56", 3.55, -1, -35.04, -25.22, 18.44, 18.66)
    # EastWing_South East, South, West
    band_x("ES_E_56", 22.40, +1, -43.18, -4.52, 18.44, 18.66)
    band_x("ES_E_56s", 22.40, +1, -48.88, -46.82, 18.44, 18.66)
    band_x("ES_E_12", 22.40, +1, -48.88, -26.56, 3.82, 4.24)
    band_y("ES_S_56", -48.85, -1, 11.12, 22.44, 18.44, 18.66)
    band_y("ES_S_12", -48.85, -1, 11.12, 22.44, 3.82, 4.24)
    band_x("ES_W_56", 5.10, -1, -46.60, -15.30, 18.44, 18.66)
    band_x("ES_W_12", 5.10, -1, -46.60, -25.56, 3.82, 4.24)
    band_x("EN_W_56", 5.20, -1, 22.80, 39.20, 18.44, 18.66)
    band_x("EN_W_12", 5.20, -1, 22.80, 39.20, 3.82, 4.24)
    band_x("EN_WNW_56", 3.24, -1, 39.18, 49.18, 18.44, 18.66)
    band_x("EN_WNW_12", 3.24, -1, 39.18, 49.18, 3.82, 4.24)
    band_y("EN_Step_56", 39.20, -1, 3.20, 5.20, 18.44, 18.66)
    band_y("EN_Step_12", 39.20, -1, 3.20, 5.20, 3.82, 4.24)

    # Crisp Perimeter Roof Parapet Coping Caps (sits cleanly on top of Z_PARAPET = 23.00..23.16!)
    # North-West L-wing coping strips
    mg.box("Coping_EN_E", "limestone", 22.16, 22.58, 12.80, 49.23, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_EN_N", "limestone", 3.16, 22.15, 48.81, 49.23, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_EN_WNW", "limestone", 3.16, 3.58, 39.12, 48.80, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_EN_Step", "limestone", 3.59, 5.54, 39.12, 39.54, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_EN_W", "limestone", 5.12, 5.54, 22.89, 39.11, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_WW_N", "limestone", -35.08, 5.54, 22.46, 22.88, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_WW_W", "limestone", -35.08, -34.66, 3.47, 22.45, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_WW_SW", "limestone", -34.65, -25.17, 3.47, 3.89, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_WW_Chk", "limestone", -25.59, -25.17, 3.90, 5.84, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_WW_S", "limestone", -25.16, 10.25, 5.42, 5.84, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    # EastWing_South coping strips
    mg.box("Coping_ES_E", "limestone", 22.06, 22.48, -48.93, -4.47, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_ES_N", "limestone", 15.90, 22.05, -4.89, -4.47, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_ES_S", "limestone", 11.07, 22.05, -48.93, -48.51, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_ES_Chk", "limestone", 11.07, 11.49, -48.50, -46.26, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_ES_SW", "limestone", 5.02, 11.06, -46.68, -46.26, Z_PARAPET + 0.005, Z_PARAPET + 0.16)
    mg.box("Coping_ES_W", "limestone", 5.02, 5.44, -46.25, -15.30, Z_PARAPET + 0.005, Z_PARAPET + 0.16)


def build_skybridge_and_angled_tower(mg):
    """Build the Open 1F Breezeway + 5-Story Glazed Skybridge + Angled 6-Story Glass Sky-Lounge Tower (sv_02, sv_12, 18220_00_N59)."""
    # -------------------------------------------------------------------------
    # A. OPEN 1F BREEZEWAY COLUMNS & 5-STORY GLAZED SKY-BRIDGE (X=10.25..15.90, Y=-4.55..5.50)
    # -------------------------------------------------------------------------
    # 4 Round Concrete Breezeway Columns (r = 0.36 m, matching sv_02 & 18220_00_N59!)
    for cx, cy in [(10.78, -3.95), (15.38, -3.95), (10.78, 4.92), (15.38, 4.92)]:
        mg.cyl("Breeze_Cols", "precast", cx, cy, 0.0, 3.88, 0.36, segs=24)
    # 2F Bridge Soffit Fascia & Underside Ceiling (strictly inset X=10.30..15.86 -> 0 SAT!)
    mg.box("Bridge_Soffit", "champagne", 10.30, 15.86, -4.53, 5.48, 3.88, 4.14)
    # 2F Slightly Recessed Glazed Bridge (slab sits cleanly below F2 carpet 4.185..4.20 -> 0 SAT!)
    mg.box("Bridge_Slab_2F", "precast", 10.52, 15.63, -4.53, 5.48, 4.15, 4.175)
    add_curtainwall_x(mg, "Bridge_2F_E", 15.55, -4.52, 5.47, 4.20, 7.50, 5)
    add_curtainwall_x(mg, "Bridge_2F_W", 10.60, -4.52, 5.47, 4.20, 7.50, 5)
    # Bold champagne horizontal transfer beam between 2F and 3F (Z = 7.50..7.92, sv_02!)
    mg.box("Bridge_Beam_23", "champagne", 10.22, 15.93, -4.55, 5.50, 7.51, 7.88)
    # 3F..6F Full-Width Glazed Skybridge (X = 10.25..15.90, Z = 7.88..22.20)
    for fi in range(2, 6):
        zf = Z_FLOORS[fi]
        if fi > 2:
            mg.box(f"Bridge_Slab_F{fi+1}", "precast", 10.38, 15.77, -4.55, 5.50, zf - 0.22, zf - 0.022)
    add_curtainwall_x(mg, "Bridge_Up_E", 15.82, -4.52, 5.47, 7.89, 22.18, 5, floor_zs=Z_FLOORS[3:], spandrel_h=0.40)
    add_curtainwall_x(mg, "Bridge_Up_W", 10.33, -4.52, 5.47, 7.89, 22.18, 5, floor_zs=Z_FLOORS[3:], spandrel_h=0.40)
    # Skybridge roof parapet fascia (Z = 22.19..22.68)
    mg.box("Bridge_Parapet_E", "champagne", 15.76, 15.92, -4.55, 5.50, 22.19, 22.68)
    mg.box("Bridge_Parapet_W", "champagne", 10.23, 10.39, -4.55, 5.50, 22.19, 22.68)

    # -------------------------------------------------------------------------
    # B. ANGLED 6-STORY PROJECTING GLASS SKY-LOUNGE TOWER (GIS v27..v30, sv_02, sv_12, G9)
    # -------------------------------------------------------------------------
    # Local basis: TOWER_O = (15.91, 6.14), u in [0..7.06] (ESE), v in [0..7.88] (NNE)
    # 1F Main Entry Porch: 2 massive round concrete columns near SE & NE corners (sv_12!)
    for cu, cv in [(6.45, 0.58), (6.45, 7.30)]:
        p = tw_pt(cu, cv, 0.0)
        mg.cyl("Tower_1F_Cols", "precast", p.x, p.y, 0.0, 3.68, 0.38, segs=24)
    # Deep champagne composite metal canopy fascia above 1F entry (Z = 3.69..4.21, cantilevered +0.35 m!)
    mg.rbox("Tower_1F_Canopy", "champagne", TOWER_O, TOWER_U, TOWER_V, 0.0, TOWER_D + 0.35, -0.25, TOWER_W + 0.25, 3.69, 4.21)
    # Recessed 1F Main Entry Glass Vestibule (2 pairs of wide glass double doors + center sidelite, sv_12!)
    u_ent = 4.65
    v_divs = [0.35, 1.35, 3.35, 4.53, 6.53, 7.53]
    for vm in v_divs:
        mg.rbox("Tower_1F_EntMull", "champagne", TOWER_O, TOWER_U, TOWER_V, u_ent - 0.07, u_ent + 0.07, vm - 0.045, vm + 0.045, 0.04, 3.68)
    for bi in range(len(v_divs) - 1):
        va = v_divs[bi] + 0.05
        vb = v_divs[bi + 1] - 0.05
        # Transom bar split cleanly per bay between vertical mullions (0 SAT!)
        mg.rbox("Tower_1F_EntTrans", "champagne", TOWER_O, TOWER_U, TOWER_V, u_ent - 0.06, u_ent + 0.06, va, vb, 2.34, 2.42)
        # Upper transom glass
        mg.rbox("Tower_1F_EntGlass", "glass", TOWER_O, TOWER_U, TOWER_V, u_ent - 0.01, u_ent + 0.01, va, vb, 2.43, 3.67)
        if bi in (1, 3):  # Pair of wide double aluminum glass doors
            vm = 0.5 * (va + vb)
            for da, db in [(va, vm - 0.015), (vm + 0.015, vb)]:
                mg.rbox("Tower_1F_DoorF", "champagne", TOWER_O, TOWER_U, TOWER_V, u_ent - 0.04, u_ent + 0.04, da, db, 0.04, 0.18)
                mg.rbox("Tower_1F_DoorF", "champagne", TOWER_O, TOWER_U, TOWER_V, u_ent - 0.04, u_ent + 0.04, da, db, 2.24, 2.33)
                mg.rbox("Tower_1F_DoorF", "champagne", TOWER_O, TOWER_U, TOWER_V, u_ent - 0.04, u_ent + 0.04, da, da + 0.05, 0.19, 2.23)
                mg.rbox("Tower_1F_DoorF", "champagne", TOWER_O, TOWER_U, TOWER_V, u_ent - 0.04, u_ent + 0.04, db - 0.05, db, 0.19, 2.23)
                mg.rbox("Tower_1F_EntGlass", "glass", TOWER_O, TOWER_U, TOWER_V, u_ent - 0.01, u_ent + 0.01, da + 0.055, db - 0.055, 0.19, 2.23)
            # Chrome pull handles
            mg.rbox("Tower_1F_Handles", "chrome", TOWER_O, TOWER_U, TOWER_V, u_ent + 0.05, u_ent + 0.10, vm - 0.12, vm - 0.08, 0.90, 1.32)
            mg.rbox("Tower_1F_Handles", "chrome", TOWER_O, TOWER_U, TOWER_V, u_ent + 0.05, u_ent + 0.10, vm + 0.08, vm + 0.12, 0.90, 1.32)
        else:
            mg.rbox("Tower_1F_EntMull", "champagne", TOWER_O, TOWER_U, TOWER_V, u_ent - 0.06, u_ent + 0.06, va, vb, 0.04, 0.16)
            mg.rbox("Tower_1F_EntGlass", "glass", TOWER_O, TOWER_U, TOWER_V, u_ent - 0.01, u_ent + 0.01, va, vb, 0.17, 2.33)
    # 1F South glazed return under angled tower (facing breezeway, u=0..4.65, v=0.35)
    mg.rbox("Tower_1F_SGlass", "glass", TOWER_O, TOWER_U, TOWER_V, 0.10, u_ent - 0.08, 0.34, 0.36, 0.16, 3.67)
    mg.rbox("Tower_1F_SMull", "champagne", TOWER_O, TOWER_U, TOWER_V, 0.02, u_ent - 0.08, 0.28, 0.42, 0.04, 0.15)
    for um in [1.55, 3.10]:
        mg.rbox("Tower_1F_SMull", "champagne", TOWER_O, TOWER_U, TOWER_V, um - 0.04, um + 0.04, 0.28, 0.42, 0.16, 3.67)

    # 2F..6F Angled Glass Sky-Lounge Tower (2F..5F = 3.60 m, taller 6F clerestory Z = 18.60..24.15 m!)
    z_tw_top = 24.15
    z_tw_floors = [4.20, 7.80, 11.40, 15.00, 18.60]
    # Floor slabs inside angled tower (inset cleanly inside curtainwall u=[0.12..6.90], v=[0.14..7.74])
    for fi, zf in enumerate(z_tw_floors):
        z0s = 4.25 if fi == 0 else zf - 0.24
        z1s = 4.30 if fi == 0 else zf - 0.022
        mg.rbox(f"Tower_Slab_F{fi+2}", "precast", TOWER_O, TOWER_U, TOWER_V, 0.12, TOWER_D - 0.16, 0.14, TOWER_W - 0.14, z0s, z1s)
    # Tower roof deck (white TPO) + cantilevered champagne roof cornice overhang (Z = 24.16..24.82, 18220_00_N59!)
    mg.rbox("Tower_Roof_TPO", "roof_tpo", TOWER_O, TOWER_U, TOWER_V, 0.15, TOWER_D - 0.15, 0.15, TOWER_W - 0.15, z_tw_top - 0.22, z_tw_top)
    mg.rbox("Tower_Cornice", "champagne", TOWER_O, TOWER_U, TOWER_V, -0.10, TOWER_D + 0.42, -0.22, TOWER_W + 0.22, z_tw_top + 0.01, z_tw_top + 0.65)
    # 4 corner structural pilasters inside tower glass (strictly between F2 slab top 4.30 & Roof bottom 23.93 -> 0 SAT!)
    for cu, cv in [(0.18, 0.18), (TOWER_D - 0.18, 0.18), (TOWER_D - 0.18, TOWER_W - 0.18), (0.18, TOWER_W - 0.18)]:
        mg.rbox("Tower_CornerCols", "champagne", TOWER_O, TOWER_U, TOWER_V, cu - 0.14, cu + 0.14, cv - 0.14, cv + 0.14, 4.31, z_tw_top - 0.23)

    # Curtainwall Helper on rotated tower faces
    # East panoramic face (u = TOWER_D - 0.06, v = 0.34..TOWER_W-0.34, 6 crisp bays matching sv_12!)
    def tower_cw_east(n_bays=6):
        u_c = TOWER_D - 0.06
        v0, v1 = 0.34, TOWER_W - 0.34
        dv = (v1 - v0) / n_bays
        for i in range(n_bays + 1):
            vm = v0 + i * dv
            mg.rbox("Tower_Mull_E", "champagne", TOWER_O, TOWER_U, TOWER_V, u_c - 0.07, u_c + 0.07, vm - 0.04, vm + 0.04, 4.25, z_tw_top)
        bands = [4.25, 7.80, 11.40, 15.00, 18.60, z_tw_top]
        for bi in range(len(bands) - 1):
            za, zb = bands[bi], bands[bi + 1]
            zg0 = za + (0.10 if bi == 0 else 0.22)
            zg1 = zb - (0.10 if bi == len(bands) - 2 else 0.22)
            for i in range(n_bays):
                va = v0 + i * dv + 0.045
                vb = v0 + (i + 1) * dv - 0.045
                if bi > 0:
                    mg.rbox("Tower_Span_E", "spandrel", TOWER_O, TOWER_U, TOWER_V, u_c - 0.06, u_c + 0.06, va, vb, za - 0.22, zg0)
                else:
                    mg.rbox("Tower_Mull_E", "champagne", TOWER_O, TOWER_U, TOWER_V, u_c - 0.06, u_c + 0.06, va, vb, za, zg0)
                if bi == len(bands) - 2:
                    # 6F taller clerestory transom bar at Z = 22.10 (matches 18220_00_N59!)
                    mg.rbox("Tower_Mull_E", "champagne", TOWER_O, TOWER_U, TOWER_V, u_c - 0.06, u_c + 0.06, va, vb, 22.02, 22.14)
                    mg.rbox("Tower_Glass_E", "glass", TOWER_O, TOWER_U, TOWER_V, u_c - 0.01, u_c + 0.01, va, vb, zg0 + 0.005, 22.01)
                    mg.rbox("Tower_Glass_E", "glass", TOWER_O, TOWER_U, TOWER_V, u_c - 0.01, u_c + 0.01, va, vb, 22.15, zg1 - 0.005)
                    mg.rbox("Tower_Mull_E", "champagne", TOWER_O, TOWER_U, TOWER_V, u_c - 0.06, u_c + 0.06, va, vb, zg1, zb)
                else:
                    mg.rbox("Tower_Glass_E", "glass", TOWER_O, TOWER_U, TOWER_V, u_c - 0.01, u_c + 0.01, va, vb, zg0 + 0.005, zg1 - 0.005)

    def tower_cw_side(v_c, u0, u1, n_bays, tag):
        du = (u1 - u0) / n_bays
        for i in range(n_bays + 1):
            um = u0 + i * du
            mg.rbox(f"Tower_Mull_{tag}", "champagne", TOWER_O, TOWER_U, TOWER_V, um - 0.04, um + 0.04, v_c - 0.07, v_c + 0.07, 4.25, z_tw_top)
        bands = [4.25, 7.80, 11.40, 15.00, 18.60, z_tw_top]
        for bi in range(len(bands) - 1):
            za, zb = bands[bi], bands[bi + 1]
            zg0 = za + (0.10 if bi == 0 else 0.22)
            zg1 = zb - (0.10 if bi == len(bands) - 2 else 0.22)
            for i in range(n_bays):
                ua = u0 + i * du + 0.045
                ub = u0 + (i + 1) * du - 0.045
                if bi > 0:
                    mg.rbox(f"Tower_Span_{tag}", "spandrel", TOWER_O, TOWER_U, TOWER_V, ua, ub, v_c - 0.06, v_c + 0.06, za - 0.22, zg0)
                else:
                    mg.rbox(f"Tower_Mull_{tag}", "champagne", TOWER_O, TOWER_U, TOWER_V, ua, ub, v_c - 0.06, v_c + 0.06, za, zg0)
                if bi == len(bands) - 2:
                    mg.rbox(f"Tower_Mull_{tag}", "champagne", TOWER_O, TOWER_U, TOWER_V, ua, ub, v_c - 0.06, v_c + 0.06, 22.02, 22.14)
                    mg.rbox(f"Tower_Glass_{tag}", "glass", TOWER_O, TOWER_U, TOWER_V, ua, ub, v_c - 0.01, v_c + 0.01, zg0 + 0.005, 22.01)
                    mg.rbox(f"Tower_Glass_{tag}", "glass", TOWER_O, TOWER_U, TOWER_V, ua, ub, v_c - 0.01, v_c + 0.01, 22.15, zg1 - 0.005)
                    mg.rbox(f"Tower_Mull_{tag}", "champagne", TOWER_O, TOWER_U, TOWER_V, ua, ub, v_c - 0.06, v_c + 0.06, zg1, zb)
                else:
                    mg.rbox(f"Tower_Glass_{tag}", "glass", TOWER_O, TOWER_U, TOWER_V, ua, ub, v_c - 0.01, v_c + 0.01, zg0 + 0.005, zg1 - 0.005)

    tower_cw_east(6)
    tower_cw_side(0.08, 0.34, TOWER_D - 0.34, 4, "S")           # South face overlooking breezeway
    tower_cw_side(TOWER_W - 0.08, 5.18, TOWER_D - 0.34, 2, "N") # Projecting North cheek cleanly east of X=22.50 brick!


def build_rooftop_hvac_wells(mg):
    """Build 3 open-top screened mechanical wells with twin AHUs & silver ductwork matching esri_z19_aerial_clean.png!"""
    def mech_well(tag, x0, x1, y0, y1, orient="NS"):
        z0 = Z_ROOF + 0.01
        z_top = 25.20
        wt = 0.16
        # Open-top perimeter louvered acoustic screen wall (4 sides, non-overlapping corners)
        mg.box(f"HVAC_{tag}_WallW", "champagne", x0, x0 + wt, y0, y1, z0, z_top)
        mg.box(f"HVAC_{tag}_WallE", "champagne", x1 - wt, x1, y0, y1, z0, z_top)
        mg.box(f"HVAC_{tag}_WallS", "champagne", x0 + wt + 0.005, x1 - wt - 0.005, y0, y0 + wt, z0, z_top)
        mg.box(f"HVAC_{tag}_WallN", "champagne", x0 + wt + 0.005, x1 - wt - 0.005, y1 - wt, y1, z0, z_top)
        # Top coping rail on screen
        mg.box(f"HVAC_{tag}_CapW", "dark_metal", x0 - 0.03, x0 + wt + 0.03, y0 - 0.03, y1 + 0.03, z_top + 0.005, z_top + 0.08)
        mg.box(f"HVAC_{tag}_CapE", "dark_metal", x1 - wt - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, z_top + 0.005, z_top + 0.08)
        mg.box(f"HVAC_{tag}_CapS", "dark_metal", x0 + wt + 0.035, x1 - wt - 0.035, y0 - 0.03, y0 + wt + 0.03, z_top + 0.005, z_top + 0.08)
        mg.box(f"HVAC_{tag}_CapN", "dark_metal", x0 + wt + 0.035, x1 - wt - 0.035, y1 - wt - 0.03, y1 + 0.03, z_top + 0.005, z_top + 0.08)
        # Twin parallel HVAC Air-Handling Units (AHUs) + silver exhaust/supply ductwork inside open well!
        if orient == "NS":
            xm = 0.5 * (x0 + x1)
            for ax0, ax1 in [(x0 + 0.65, xm - 0.45), (xm + 0.45, x1 - 0.65)]:
                mg.box(f"HVAC_{tag}_AHU", "hvac_metal", ax0, ax1, y0 + 1.0, y1 - 1.0, z0 + 0.15, z_top - 0.45)
                mg.box(f"HVAC_{tag}_Curb", "dark_metal", ax0 + 0.08, ax1 - 0.08, y0 + 1.08, y1 - 1.08, z0, z0 + 0.145)
                # Rooftop fan hoods
                for fy in [y0 + 2.6, 0.5 * (y0 + y1), y1 - 2.6]:
                    mg.cyl(f"HVAC_{tag}_Fan", "hvac_louver", 0.5 * (ax0 + ax1), fy, z_top - 0.44, z_top - 0.12, 0.52, segs=16)
            # Supply plenum duct connecting units
            mg.box(f"HVAC_{tag}_Duct", "hvac_metal", xm - 0.44, xm + 0.44, y0 + 2.2, y1 - 2.2, z0 + 0.40, z0 + 1.15)
        else:
            ym = 0.5 * (y0 + y1)
            mg.box(f"HVAC_{tag}_AHU", "hvac_metal", x0 + 1.0, x1 - 1.0, y0 + 0.65, y1 - 0.65, z0 + 0.15, z_top - 0.45)
            mg.box(f"HVAC_{tag}_Curb", "dark_metal", x0 + 1.08, x1 - 1.08, y0 + 0.72, y1 - 0.72, z0, z0 + 0.145)
            for fx in [x0 + 3.0, 0.5 * (x0 + x1), x1 - 3.0]:
                mg.cyl(f"HVAC_{tag}_Fan", "hvac_louver", fx, ym, z_top - 0.44, z_top - 0.12, 0.55, segs=16)

    # Exact locations from esri_z19_aerial_clean.png
    mech_well("North", 10.6, 18.8, 22.8, 37.8, orient="NS")
    mech_well("South", 10.6, 18.8, -18.0, -7.2, orient="NS")
    mech_well("West", -25.0, -9.8, 15.2, 20.6, orient="EW")


def build_site_apron_and_signage(mg):
    """Grounded site apron, brick breezeway plaza, monument sign, bike racks, lamp posts & outdoor café tables."""
    # Brick-paved central breezeway plaza extending cleanly OUTSIDE building walls (0 SAT!)
    mg.box("Site_Breeze_Brick", "paver_brick", 4.55, 27.40, -4.53, 5.48, -0.06, 0.005)
    mg.box("Site_Entry_Brick", "paver_brick", 22.52, 27.40, 5.51, 13.50, -0.06, 0.005)
    # Concrete perimeter sidewalks strictly outside exterior brick walls & inside manifest Y[-49.6..49.6]
    mg.box("Site_Walk_EN", "sidewalk", 22.52, 27.40, 13.51, 49.55, -0.06, 0.005)
    mg.box("Site_Walk_ES", "sidewalk", 22.42, 27.40, -49.55, -4.56, -0.06, 0.005)
    mg.box("Site_Walk_N", "sidewalk", 3.20, 22.51, 49.18, 49.68, -0.06, 0.005)
    mg.box("Site_Walk_S", "sidewalk", 5.05, 22.41, -49.68, -48.87, -0.06, 0.005)
    mg.box("Site_Patio_WW1", "sidewalk", -34.98, 4.54, -1.20, 3.53, -0.06, 0.005)
    mg.box("Site_Patio_WW2", "sidewalk", -25.23, 4.54, 3.54, 5.48, -0.06, 0.005)
    mg.box("Site_Patio_ESW", "sidewalk", 1.60, 5.08, -46.60, -15.30, -0.06, 0.005)

    # Purdue University Monument Sign ("FRIEDA PARKER HALL") right at Russell St main entry plaza (18220_00_N59!)
    sx, sy = 25.80, 14.80
    mg.box("Sign_Base", "brick", sx - 0.28, sx + 0.28, sy - 1.35, sy + 1.35, 0.008, 0.48)
    mg.box("Sign_Plinth", "limestone", sx - 0.32, sx + 0.32, sy - 1.40, sy + 1.40, 0.485, 0.58)
    mg.box("Sign_Body", "dark_metal", sx - 0.16, sx + 0.16, sy - 1.24, sy + 1.24, 0.585, 1.82)
    mg.box("Sign_Cap", "limestone", sx - 0.24, sx + 0.24, sy - 1.32, sy + 1.32, 1.825, 1.94)
    # Crisp packed RGBA plaques on both East (+X) and West (-X) faces
    mg.quad_uv("Sign_FaceE", "tex_monument",
               (sx + 0.168, sy - 1.18, 0.64), (sx + 0.168, sy + 1.18, 0.64),
               (sx + 0.168, sy + 1.18, 1.78), (sx + 0.168, sy - 1.18, 1.78))
    mg.quad_uv("Sign_FaceW", "tex_monument",
               (sx - 0.168, sy + 1.18, 0.64), (sx - 0.168, sy - 1.18, 0.64),
               (sx - 0.168, sy - 1.18, 1.78), (sx - 0.168, sy + 1.18, 1.78))

    # Historic Purdue Campus Black Lamp Posts along Russell St & Courtyard (18220_00_N59, G2, G4!)
    lamp_locs = [
        (26.1, -38.0), (26.1, -18.0), (26.1, -6.5), (26.1, 16.5), (26.1, 36.0),
        (-22.0, 1.2), (-6.0, 1.2), (3.0, -24.0),
    ]
    for lx, ly in lamp_locs:
        mg.cyl("Site_Lamps", "dark_metal", lx, ly, 0.01, 0.55, 0.12, segs=12, r_top=0.07)
        mg.cyl("Site_Lamps", "dark_metal", lx, ly, 0.55, 3.65, 0.055, segs=12, r_top=0.04)
        mg.box("Site_LampHead", "dark_metal", lx - 0.16, lx + 0.16, ly - 0.16, ly + 0.16, 3.66, 3.74)
        mg.box("Site_LampCap", "dark_metal", lx - 0.20, lx + 0.20, ly - 0.20, ly + 0.20, 4.18, 4.30)
        mg.box("Site_LampGlow", "led_emit", lx - 0.12, lx + 0.12, ly - 0.12, ly + 0.12, 3.75, 4.17)

    # Bike Racks at NE (North end) & SE (South end & Russell St) matching G2, sv_03, sv_04, sv_05!
    def bike_rack_row(x0, y0, dx, dy, count):
        for i in range(count):
            bx, by = x0 + i * dx, y0 + i * dy
            if abs(dx) > abs(dy):
                mg.cyl("Site_Bikes", "dark_metal", bx, by - 0.32, 0.01, 0.80, 0.022, segs=8)
                mg.cyl("Site_Bikes", "dark_metal", bx, by + 0.32, 0.01, 0.80, 0.022, segs=8)
                mg.box("Site_Bikes", "dark_metal", bx - 0.022, bx + 0.022, by - 0.34, by + 0.34, 0.78, 0.83)
            else:
                mg.cyl("Site_Bikes", "dark_metal", bx - 0.32, by, 0.01, 0.80, 0.022, segs=8)
                mg.cyl("Site_Bikes", "dark_metal", bx + 0.32, by, 0.01, 0.80, 0.022, segs=8)
                mg.box("Site_Bikes", "dark_metal", bx - 0.34, bx + 0.34, by - 0.022, by + 0.022, 0.78, 0.83)

    bike_rack_row(15.2, 49.36, 0.85, 0.0, 8)    # North end east of entry (inside manifest Y<=49.73!)
    bike_rack_row(12.2, -49.35, 0.85, 0.0, 9)   # South end (sv_04)
    bike_rack_row(23.7, -39.5, 0.0, 0.90, 8)    # EastWing_South Russell St (sv_03)

    # Outdoor Café Bistro Tables & Chairs along Chick-fil-A / Jersey Mike's Courtyard & Breezeway (sv_02, G4!)
    patio_tables = [
        (-21.0, 2.8), (-17.5, 2.8), (-14.0, 2.8), (-8.5, 2.8), (-5.0, 2.8), (-1.5, 2.8),
        (13.0, -3.2), (13.0, 3.8),
    ]
    for tx, ty in patio_tables:
        mg.cyl("Site_Cafe", "dark_metal", tx, ty, 0.01, 0.04, 0.28, segs=12)
        mg.cyl("Site_Cafe", "dark_metal", tx, ty, 0.04, 0.74, 0.035, segs=10)
        mg.cyl("Site_Cafe", "champagne", tx, ty, 0.74, 0.78, 0.48, segs=16)
        for ang in (0.0, math.pi):
            cx, cy = tx + 0.72 * math.cos(ang), ty + 0.72 * math.sin(ang)
            for dx, dy in [(-0.18, -0.18), (0.18, -0.18), (0.18, 0.18), (-0.18, 0.18)]:
                mg.cyl("Site_Cafe", "dark_metal", cx + dx, cy + dy, 0.01, 0.44, 0.015, segs=6)
            mg.box("Site_Cafe", "dark_metal", cx - 0.21, cx + 0.21, cy - 0.21, cy + 0.21, 0.44, 0.47)
            bx = cx + 0.20 * math.cos(ang)
            mg.box("Site_Cafe", "dark_metal", bx - 0.02, bx + 0.02, cy - 0.20, cy + 0.20, 0.47, 0.84)

    # Exterior Retail Storefront Signs Mounted Proudly on Courtyard Canopy Fascia (12 mm clear -> 0 SAT!)
    mg.box("Ext_SignBox_CFA", "dark_metal", -22.2, -16.8, 4.78, 4.84, 3.74, 4.18)
    mg.quad_uv("Ext_Sign_CFA", "tex_cfa_sign",
               (-22.15, 4.768, 3.76), (-16.85, 4.768, 3.76),
               (-16.85, 4.768, 4.16), (-22.15, 4.768, 4.16))
    mg.box("Ext_SignBox_JM", "dark_metal", -8.8, -3.4, 4.78, 4.84, 3.74, 4.18)
    mg.quad_uv("Ext_Sign_JM", "tex_jm_sign",
               (-8.75, 4.768, 3.76), (-3.45, 4.768, 3.76),
               (-3.45, 4.768, 4.16), (-8.75, 4.768, 4.16))


# ---------------------------------------------------------------------------
# Reusable Interior Furniture, Fixtures & Hollow-Basin Vanity Primitives
# ---------------------------------------------------------------------------
def add_lounge_chair(mg, grp, cx, cy, z0, yaw_deg, mat_key="navy_fabric"):
    """Sculpted grounded modern lounge armchair (matching G7 / G9!)."""
    a = math.radians(yaw_deg)
    u = Vector((math.cos(a), math.sin(a), 0.0))   # chair forward
    v = Vector((-math.sin(a), math.cos(a), 0.0))  # chair left
    o = Vector((cx, cy, z0))
    # 4 short dark legs grounded at z0
    for lu, lv in [(-0.30, -0.32), (0.30, -0.32), (0.30, 0.32), (-0.30, 0.32)]:
        p = o + u * lu + v * lv
        mg.cyl(grp + "_Legs", "dark_metal", p.x, p.y, z0 + 0.002, z0 + 0.14, 0.025, segs=8)
    # Seat cushion
    mg.rbox(grp + "_Chair", mat_key, o, u, v, -0.36, 0.36, -0.38, 0.38, 0.14, 0.42)
    # Backrest (thick tapered feel via 2 clean stacked tiers)
    mg.rbox(grp + "_Chair", mat_key, o, u, v, -0.38, -0.20, -0.38, 0.38, 0.425, 0.84)
    # Side armrests
    mg.rbox(grp + "_Chair", mat_key, o, u, v, -0.19, 0.34, -0.40, -0.28, 0.425, 0.62)
    mg.rbox(grp + "_Chair", mat_key, o, u, v, -0.19, 0.34, 0.28, 0.40, 0.425, 0.62)


def add_dining_set(mg, grp, cx, cy, z0, table_w=1.40, table_d=0.80, chair_mat="navy_fabric", top_mat="wood_oak", high_top=False):
    """Grounded dining/study table with 4 curved-feel chairs or barstools."""
    th = 1.04 if high_top else 0.74
    sh = 0.74 if high_top else 0.44
    # Table base & top
    mg.box(grp + "_TblBase", "dark_metal", cx - table_w * 0.36, cx - table_w * 0.28, cy - 0.22, cy + 0.22, z0 + 0.005, z0 + 0.03)
    mg.box(grp + "_TblBase", "dark_metal", cx + table_w * 0.28, cx + table_w * 0.36, cy - 0.22, cy + 0.22, z0 + 0.005, z0 + 0.03)
    mg.cyl(grp + "_TblLeg", "dark_metal", cx - table_w * 0.32, cy, z0 + 0.03, z0 + th - 0.04, 0.035, segs=10)
    mg.cyl(grp + "_TblLeg", "dark_metal", cx + table_w * 0.32, cy, z0 + 0.03, z0 + th - 0.04, 0.035, segs=10)
    mg.box(grp + "_TblTop", top_mat, cx - table_w * 0.5, cx + table_w * 0.5, cy - table_d * 0.5, cy + table_d * 0.5, z0 + th - 0.038, z0 + th)
    # 4 chairs (2 per long side)
    for sx in (-table_w * 0.28, table_w * 0.28):
        for sy_sgn in (-1.0, 1.0):
            chx = cx + sx
            chy = cy + sy_sgn * (table_d * 0.5 + 0.32)
            for dx, dy in [(-0.17, -0.17), (0.17, -0.17), (0.17, 0.17), (-0.17, 0.17)]:
                mg.cyl(grp + "_ChLeg", "dark_metal", chx + dx, chy + dy, z0 + 0.005, z0 + sh, 0.015, segs=6)
            mg.box(grp + "_ChSeat", chair_mat, chx - 0.21, chx + 0.21, chy - 0.20, chy + 0.20, z0 + sh, z0 + sh + 0.045)
            by = chy + sy_sgn * 0.19
            mg.box(grp + "_ChBack", chair_mat, chx - 0.20, chx + 0.20, min(by - 0.02, by + 0.02), max(by - 0.02, by + 0.02), z0 + sh + 0.05, z0 + sh + 0.38)


def add_recessed_vanity(mg, grp, cx, cy, z0, width, depth, wall_dir="+Y", n_sinks=1):
    """TRUE 3D recessed hollow porcelain sink basin(s) punched into a stone countertop,
    with curved chrome gooseneck faucet, cabinet base, and pure glossy mirror!
    wall_dir: which direction the back wall is ('+Y', '-Y', '+X', '-X').
    """
    ang_map = {"+Y": 0.0, "-Y": 180.0, "-X": 90.0, "+X": -90.0}
    a = math.radians(ang_map[wall_dir])
    # Local basis: u = along vanity width, v = from front edge (-depth/2) toward back wall (+depth/2)
    u = Vector((math.cos(a), math.sin(a), 0.0))
    v = Vector((-math.sin(a), math.cos(a), 0.0))
    o = Vector((cx, cy, z0))

    # Cabinet base stops cleanly at Z=0.672 BELOW hollow porcelain basin floor (Z=0.680) -> pure white hollow basin!
    mg.rbox(grp + "_VanCab", "wood_walnut", o, u, v, -width * 0.5, width * 0.5, -depth * 0.44, depth * 0.48, 0.005, 0.672)
    # Front apron & side cheeks framing the basin pocket (0.676..0.800) without filling inside the sink!
    mg.rbox(grp + "_VanCab", "wood_walnut", o, u, v, -width * 0.5, width * 0.5, -depth * 0.44, -depth * 0.34, 0.676, 0.800)
    mg.rbox(grp + "_VanCab", "wood_walnut", o, u, v, -width * 0.5, -width * 0.5 + 0.05, -depth * 0.335, depth * 0.48, 0.676, 0.800)
    mg.rbox(grp + "_VanCab", "wood_walnut", o, u, v, width * 0.5 - 0.05, width * 0.5, -depth * 0.335, depth * 0.48, 0.676, 0.800)
    # Cabinet front door reveals
    n_doors = max(2, n_sinks * 2)
    dw = width / n_doors
    for di in range(n_doors):
        da = -width * 0.5 + di * dw + 0.02
        db = -width * 0.5 + (di + 1) * dw - 0.02
        mg.rbox(grp + "_VanDoor", "wood_oak", o, u, v, da, db, -depth * 0.465, -depth * 0.445, 0.12, 0.76)
        mg.rbox(grp + "_VanPull", "chrome", o, u, v, 0.5 * (da + db) - 0.01, 0.5 * (da + db) + 0.01, -depth * 0.49, -depth * 0.47, 0.62, 0.72)

    # Punched stone countertop (Z = 0.805..0.850) built in non-overlapping strips around hollow sink cutout(s)!
    sw = 0.44   # sink basin opening width
    sd = 0.34   # sink basin opening depth
    v_s0, v_s1 = -0.17, 0.17
    sink_us = [0.0] if n_sinks == 1 else [-width * 0.25, width * 0.25]
    # Front and rear continuous strips across full width
    mg.rbox(grp + "_VanTop", "stone_counter", o, u, v, -width * 0.5, width * 0.5, -depth * 0.50, v_s0, 0.805, 0.850)
    mg.rbox(grp + "_VanTop", "stone_counter", o, u, v, -width * 0.5, width * 0.5, v_s1, depth * 0.50, 0.805, 0.850)
    # Backsplash against back wall
    mg.rbox(grp + "_VanTop", "stone_counter", o, u, v, -width * 0.5, width * 0.5, depth * 0.46, depth * 0.50, 0.855, 0.96)
    # Fill strips between sinks in the middle band (v_s0..v_s1)
    u_cur = -width * 0.5
    for su in sink_us:
        sa, sb = su - sw * 0.5, su + sw * 0.5
        if sa > u_cur + 0.01:
            mg.rbox(grp + "_VanTop", "stone_counter", o, u, v, u_cur, sa, v_s0 + 0.004, v_s1 - 0.004, 0.805, 0.850)
        # TRUE 3D RECESSED HOLLOW PORCELAIN SINK BASIN (bottom + 4 tapered/clean inner walls + chrome drain!)
        bt = 0.025
        mg.rbox(grp + "_Sink", "porcelain", o, u, v, sa, sb, v_s0, v_s1, 0.68, 0.705)           # basin floor
        mg.rbox(grp + "_Sink", "porcelain", o, u, v, sa, sa + bt, v_s0, v_s1, 0.706, 0.848)     # left wall
        mg.rbox(grp + "_Sink", "porcelain", o, u, v, sb - bt, sb, v_s0, v_s1, 0.706, 0.848)     # right wall
        mg.rbox(grp + "_Sink", "porcelain", o, u, v, sa + bt + 0.002, sb - bt - 0.002, v_s0, v_s0 + bt, 0.706, 0.848) # front wall
        mg.rbox(grp + "_Sink", "porcelain", o, u, v, sa + bt + 0.002, sb - bt - 0.002, v_s1 - bt, v_s1, 0.706, 0.848) # back wall
        # Chrome drain ring inside recessed basin floor (strictly at z0 + height!)
        p_dr = o + u * su
        mg.cyl(grp + "_Faucet", "chrome", p_dr.x, p_dr.y, z0 + 0.706, z0 + 0.712, 0.028, segs=12)
        # Curved chrome gooseneck faucet mounted behind basin
        p_fb = o + u * su + v * (v_s1 + 0.06)
        mg.cyl(grp + "_Faucet", "chrome", p_fb.x, p_fb.y, z0 + 0.851, z0 + 1.04, 0.016, segs=10)
        mg.rbox(grp + "_Faucet", "chrome", o, u, v, su - 0.014, su + 0.014, v_s1 - 0.06, v_s1 + 0.06, 1.03, 1.055)
        p_sp = o + u * su + v * (v_s1 - 0.05)
        mg.cyl(grp + "_Faucet", "chrome", p_sp.x, p_sp.y, z0 + 0.98, z0 + 1.03, 0.012, segs=10)
        u_cur = sb
    if width * 0.5 > u_cur + 0.01:
        mg.rbox(grp + "_VanTop", "stone_counter", o, u, v, u_cur, width * 0.5, v_s0 + 0.004, v_s1 - 0.004, 0.805, 0.850)

    # Pure Glossy Mirror mounted cleanly above vanity on back wall (Z = 1.08..2.02)
    mg.rbox(grp + "_MirFrame", "dark_metal", o, u, v, -width * 0.46, width * 0.46, depth * 0.46, depth * 0.495, 1.08, 2.02)
    mg.rbox(grp + "_Mirror", "mirror", o, u, v, -width * 0.44, width * 0.44, depth * 0.445, depth * 0.456, 1.10, 2.00)


def add_toilet_fixture(mg, grp, cx, cy, z0, face_dir="+Y"):
    """Grounded sculptural porcelain toilet with tank, seat & chrome flush handle."""
    ang_map = {"+Y": 0.0, "-Y": 180.0, "-X": 90.0, "+X": -90.0}
    a = math.radians(ang_map[face_dir])
    u = Vector((math.cos(a), math.sin(a), 0.0))   # side-to-side
    v = Vector((-math.sin(a), math.cos(a), 0.0))  # forward (+v = facing out from wall)
    o = Vector((cx, cy, z0))
    # Tank against wall (-v)
    mg.rbox(grp + "_WC", "porcelain", o, u, v, -0.21, 0.21, -0.34, -0.14, 0.36, 0.78)
    mg.rbox(grp + "_WC", "porcelain", o, u, v, -0.22, 0.22, -0.35, -0.13, 0.785, 0.82)
    mg.rbox(grp + "_WCChr", "chrome", o, u, v, -0.18, -0.10, -0.135, -0.115, 0.71, 0.735)
    # Pedestal & oval bowl (strictly at z0 + height!)
    p_b = o + v * 0.06
    mg.cyl(grp + "_WC", "porcelain", p_b.x, p_b.y, z0 + 0.005, z0 + 0.258, 0.13, segs=14, r_top=0.16)
    mg.cyl(grp + "_WC", "porcelain", p_b.x, p_b.y, z0 + 0.262, z0 + 0.408, 0.16, segs=16, r_top=0.19)
    mg.cyl(grp + "_WC", "porcelain", p_b.x, p_b.y, z0 + 0.415, z0 + 0.440, 0.185, segs=16)


# ---------------------------------------------------------------------------
# PART 3: Complete Ground Floor (1F) Walkable Interiors (Z = 0.0..4.20 m)
# ---------------------------------------------------------------------------
def build_floor1_interiors(mg):
    # =========================================================================
    # 1. 1F FINISH FLOORS & CEILINGS (strictly separated >= 7 mm from slabs -> 0 SAT!)
    # =========================================================================
    # Main Lobby & Community Lounge polished concrete floor (EastWing_North)
    mg.box("F1_Lobby_Floor", "lobby_conc", 5.52, 22.18, 5.82, 39.20, -0.015, 0.000)
    mg.box("F1_Mail_Floor", "lobby_conc", 3.56, 22.18, 39.22, 48.83, -0.015, 0.000)
    # Chick-fil-A & Jersey Mike's floors (WestWing)
    mg.box("F1_CFA_Floor", "bath_tile", -34.68, -12.06, 5.82, 22.48, -0.015, 0.000)
    mg.box("F1_CFA_SWFloor", "bath_tile", -34.68, -25.56, 3.86, 5.80, -0.015, 0.000)
    mg.box("F1_JM_Floor", "lobby_conc", -11.86, 5.44, 5.82, 22.48, -0.015, 0.000)
    # EastWing_South Commons & Restrooms floors (non-overlapping with F1_Core_Floor!)
    mg.box("F1_South_FloorS", "lobby_conc", 5.42, 22.08, -27.20, -15.32, -0.015, 0.000)
    mg.box("F1_South_FloorN", "lobby_conc", 10.34, 22.08, -15.30, -4.88, -0.015, 0.000)
    mg.box("F1_South_StudyFl", "carpet_corr", 11.45, 22.08, -48.52, -27.22, -0.015, 0.000)
    mg.box("F1_South_BathFl", "bath_tile", 5.42, 11.40, -46.28, -27.22, -0.015, 0.000)
    # Exposed Stair/Elevator Lobby 1F Floor
    mg.box("F1_Core_Floor", "lobby_conc", 4.72, 10.30, -10.06, -4.72, -0.015, 0.000)

    # 1F Ceilings strictly clipped to exact POLY_NW & POLY_S polygons (0 protruding wedges, Stairwell A open!)
    mg.prism_z("F1_NW_Ceil", "ceiling", POLY_NW, 3.76, 3.88)
    mg.prism_z("F1_ES_Ceil", "ceiling", POLY_S, 3.76, 3.88)
    # Suspended architectural drywall ceiling clouds in Main Lobby & EastWing_South Commons!
    mg.box("F1_Lobby_Cloud1", "drywall", 11.8, 20.6, 8.2, 23.0, 3.46, 3.64)
    mg.box("F1_Lobby_Cloud2", "drywall", 11.8, 20.6, 25.0, 37.0, 3.46, 3.64)
    mg.box("F1_ES_Cloud1", "drywall", 11.6, 20.4, -24.5, -7.2, 3.46, 3.64)
    # Recessed LED downlight trims in clouds + dining/commons troffers
    for lx in [13.5, 16.5, 19.5]:
        for ly in [10.5, 14.5, 18.5, 21.5, 27.5, 31.5, 35.5, -9.5, -13.5, -17.5, -21.5]:
            mg.cyl("F1_Downlights", "led_emit", lx, ly, 3.44, 3.458, 0.11, segs=12)
    # Retail dining (Chick-fil-A & Jersey Mike's) recessed ceiling LED troffers + counter pendant lamps!
    for tx in [-27.5, -23.5, -19.5, -15.5, -9.5, -5.5, -1.5, 2.5]:
        for ty in [8.5, 11.8]:
            mg.box("F1_Ret_Troff", "led_emit", tx - 0.55, tx + 0.55, ty - 0.22, ty + 0.22, 3.742, 3.758)
    for px_c in [-26.0, -21.0, -16.0, -8.0, -3.5, 1.0]:
        mg.cyl("F1_Ret_PCord", "dark_metal", px_c, 14.4, 2.45, 2.94, 0.012, segs=8)
        mg.cyl("F1_Ret_PShade", "dark_metal", px_c, 14.4, 2.24, 2.45, 0.18, segs=14, r_top=0.06)
        mg.cyl("F1_Ret_PBulb", "led_emit", px_c, 14.4, 2.22, 2.26, 0.08, segs=10)

    # =========================================================================
    # 2. MAIN RESIDENCE LOBBY, TERRACOTTA FRONT DESK & GAME LOUNGE (G7!)
    # =========================================================================
    # Round interior concrete columns in Main Lobby (placed cleanly outside rugs -> 0 SAT!)
    for cx, cy in [(12.4, 11.5), (12.4, 21.5), (12.4, 31.5), (18.4, 11.2), (18.4, 22.2)]:
        mg.cyl("F1_Lobby_Cols", "precast", cx, cy, 0.005, 3.75, 0.30, segs=20)

    # Signature Terracotta Reception Alcove & Teal Surround Wall (X=5.55..11.2, Y=12.5..20.5, G7!)
    # Teal feature wall running along X=11.0 (north & south of open desk bay Y=14.2..19.2)
    mg.box("F1_Lobby_TealW", "teal", 10.85, 11.08, 20.40, 34.00, 0.005, 3.74)
    mg.box("F1_Lobby_TealH", "teal", 10.65, 11.12, 13.60, 20.40, 2.95, 3.48)  # dropped teal header over desk!
    mg.box("F1_Lobby_TealS", "teal", 10.85, 11.08, 10.80, 13.60, 0.005, 3.74)
    # Bold terracotta alcove walls behind front desk (X=6.2..10.85, Y=13.6..20.4)
    mg.box("F1_Desk_Back", "terracotta", 6.20, 6.42, 13.60, 20.40, 0.005, 3.74)
    mg.box("F1_Desk_SideS", "terracotta", 6.43, 10.84, 13.50, 13.72, 0.005, 3.74)
    mg.box("F1_Desk_SideN", "terracotta", 6.43, 10.84, 20.28, 20.50, 0.005, 3.74)
    # Wood-slat Front Desk Counter with White Stone Wrap Top (G7!)
    mg.box("F1_Desk_Body", "wood_walnut", 9.60, 10.35, 14.30, 19.70, 0.005, 1.02)
    mg.box("F1_Desk_StoneTop", "stone_counter", 9.50, 10.48, 14.22, 19.78, 1.025, 1.09)
    mg.box("F1_Desk_StoneEndS", "stone_counter", 9.50, 10.48, 14.12, 14.21, 0.005, 1.09)
    mg.box("F1_Desk_StoneEndN", "stone_counter", 9.50, 10.48, 19.79, 19.88, 0.005, 1.09)
    # Dual front-desk monitor screens & receptionist chairs
    for my in [15.8, 18.2]:
        mg.box("F1_Desk_Mon", "dark_metal", 9.75, 9.82, my - 0.28, my + 0.28, 1.15, 1.50)
        mg.cyl("F1_Desk_MonSt", "dark_metal", 9.78, my, 1.095, 1.15, 0.04, segs=8)
    # Crisp packed RGBA "FRIEDA PARKER HALL | FRONT DESK" plaque (12 mm proud of frame -> 0 SAT!)
    mg.box("F1_Desk_SignB", "dark_metal", 6.43, 6.47, 15.60, 18.40, 1.85, 2.72)
    mg.quad_uv("F1_Desk_SignF", "tex_desk_sign",
               (6.482, 15.64, 1.88), (6.482, 18.36, 1.88),
               (6.482, 18.36, 2.69), (6.482, 15.64, 2.69))

    # Lobby Lounge Seating Group 1 (G7 foreground: Charcoal Rug + Navy & Burnt-Orange Armchairs + Blond Drum Table!)
    mg.box("F1_Lobby_Rug1", "carpet_dark", 13.8, 20.6, 12.2, 20.8, 0.005, 0.018)
    # Blond-wood cylindrical coffee table + white cube tables (cleanly clear of chairs!)
    mg.cyl("F1_Lobby_DrumTbl", "wood_oak", 17.2, 16.5, 0.02, 0.44, 0.56, segs=24)
    mg.box("F1_Lobby_Cube1", "ceiling", 14.9, 15.6, 19.3, 20.0, 0.02, 0.44)
    mg.box("F1_Lobby_Cube2", "ceiling", 18.8, 19.5, 13.0, 13.7, 0.02, 0.44)
    add_lounge_chair(mg, "F1_LobCh1", 15.6, 15.4, 0.019, 30, "navy_fabric")
    add_lounge_chair(mg, "F1_LobCh2", 18.8, 15.4, 0.019, 150, "navy_fabric")
    add_lounge_chair(mg, "F1_LobCh3", 17.2, 14.3, 0.019, 90, "navy_fabric")
    add_lounge_chair(mg, "F1_LobCh4", 15.6, 17.8, 0.019, -35, "orange_fabric")
    add_lounge_chair(mg, "F1_LobCh5", 18.8, 18.0, 0.019, -145, "orange_fabric")
    add_lounge_chair(mg, "F1_LobCh6", 17.2, 19.4, 0.019, -90, "navy_fabric")

    # Community Game & Kitchen Lounge (G7 background: Y = 26.0..38.8!)
    mg.box("F1_Lobby_Rug2", "carpet_dark", 14.0, 20.5, 26.2, 33.6, 0.005, 0.018)
    # Pool / Billiards Table (centered at X=17.2, Y=30.0)
    px, py = 17.2, 30.0
    for dx, dy in [(-0.62, -1.15), (0.62, -1.15), (0.62, 1.15), (-0.62, 1.15)]:
        mg.box("F1_Pool_Legs", "wood_walnut", px + dx - 0.07, px + dx + 0.07, py + dy - 0.07, py + dy + 0.07, 0.02, 0.72)
    mg.box("F1_Pool_Body", "wood_walnut", px - 0.76, px + 0.76, py - 1.32, py + 1.32, 0.68, 0.84)
    mg.box("F1_Pool_Felt", "pool_felt", px - 0.64, px + 0.64, py - 1.20, py + 1.20, 0.842, 0.865)
    # Cushion rails around felt
    mg.box("F1_Pool_Rail", "wood_walnut", px - 0.76, px - 0.645, py - 1.32, py + 1.32, 0.842, 0.895)
    mg.box("F1_Pool_Rail", "wood_walnut", px + 0.645, px + 0.76, py - 1.32, py + 1.32, 0.842, 0.895)
    mg.box("F1_Pool_Rail", "wood_walnut", px - 0.64, px + 0.64, py - 1.32, py - 1.205, 0.842, 0.895)
    mg.box("F1_Pool_Rail", "wood_walnut", px - 0.64, px + 0.64, py + 1.205, py + 1.32, 0.842, 0.895)
    # Pool pockets & billiard balls + cue sticks resting on rail
    for pkx in (px - 0.62, px + 0.62):
        for pky in (py - 1.18, py, py + 1.18):
            mg.cyl("F1_Pool_Pkt", "dark_metal", pkx, pky, 0.866, 0.876, 0.055, segs=10)
    for bx, by, bm in [(px, py - 0.45, "pillow"), (px - 0.06, py + 0.35, "cfa_red"), (px + 0.06, py + 0.35, "jm_navy"), (px, py + 0.45, "bed_gold")]:
        mg.cyl("F1_Pool_Balls", bm, bx, by, 0.866, 0.916, 0.028, segs=10)
    mg.box("F1_Pool_Cue", "wood_oak", px + 0.66, px + 0.70, py - 0.75, py + 0.65, 0.896, 0.914)
    add_lounge_chair(mg, "F1_GameCh1", 15.1, 27.6, 0.019, 45, "orange_fabric")
    add_lounge_chair(mg, "F1_GameCh2", 19.3, 27.6, 0.019, 135, "navy_fabric")

    # Signature Blue-and-White Patterned Ceramic Tile Kitchen Wall (Y = 38.65, X = 13.6..20.8, G7 back wall!)
    mg.box("F1_Kit_BackWall", "drywall", 11.10, 22.15, 38.70, 38.92, 0.005, 3.74)
    mg.quad_uv("F1_Kit_BlueTile", "tex_lobby_tile",
               (13.60, 38.685, 0.96), (20.80, 38.685, 0.96),
               (20.80, 38.685, 3.55), (13.60, 38.685, 3.55))
    # Back counter + Kitchen Bar Island + 3 Warm Dome Pendant Lamps (G7!)
    mg.box("F1_Kit_BackCab", "wood_walnut", 13.60, 20.80, 37.95, 38.68, 0.005, 0.90)
    mg.box("F1_Kit_BackTop", "stone_counter", 13.55, 20.85, 37.90, 38.68, 0.905, 0.955)
    mg.box("F1_Kit_IslCab", "wood_walnut", 14.50, 19.90, 35.60, 36.50, 0.005, 0.92)
    mg.box("F1_Kit_IslTop", "stone_counter", 14.40, 20.00, 35.48, 36.62, 0.925, 0.975)
    for px_p in [15.6, 17.2, 18.8]:
        mg.cyl("F1_Kit_PendCord", "dark_metal", px_p, 36.05, 2.55, 3.74, 0.012, segs=8)
        mg.cyl("F1_Kit_PendShade", "ceiling", px_p, 36.05, 2.30, 2.55, 0.22, segs=16, r_top=0.07)
        mg.cyl("F1_Kit_PendBulb", "led_emit", px_p, 36.05, 2.28, 2.34, 0.09, segs=12)

    # 1F Mailroom & Laundry Room (Y = 39.20..48.80, west of North Stairwell B)
    mg.box("F1_Mail_WallE", "drywall", 10.15, 10.35, 39.20, 48.80, 0.005, 3.74)
    # Resident mailbox bank along X=10.10
    mg.box("F1_Mailboxes", "hvac_metal", 9.65, 10.12, 40.50, 46.80, 0.45, 2.15)
    # Washers & dryers along West wall X=3.65..4.45
    for wy in [40.4, 41.4, 42.4, 43.4, 45.4, 46.4, 47.4]:
        mg.box("F1_Laundry", "ceiling", 3.65, 4.45, wy - 0.38, wy + 0.38, 0.005, 1.05)
        mg.box("F1_LaundryDr", "dark_metal", 4.46, 4.50, wy - 0.22, wy + 0.22, 0.30, 0.76)

    # =========================================================================
    # 3. GROUND-FLOOR RETAIL DINING: CHICK-FIL-A & JERSEY MIKE'S (WestWing 1F, G4!)
    # =========================================================================
    # Demising wall separating Chick-fil-A (west) & Jersey Mike's (east) at X = -12.00
    # Stops cleanly at Y = 5.95 (0.30 m behind storefront glass -> 0 blocked glazing!)
    mg.box("F1_Retail_Demise", "drywall", -12.06, -11.86, 5.95, 22.46, 0.005, 3.74)
    # Demising wall separating Jersey Mike's from Main Lobby at X = 5.38 (with wide corridor doorway at Y=8.0..10.5)
    mg.box("F1_JM_LobbyWallS", "drywall", 5.30, 5.50, 5.95, 7.80, 0.005, 3.74)
    mg.box("F1_JM_LobbyWallN", "drywall", 5.30, 5.50, 10.60, 22.46, 0.005, 3.74)
    mg.box("F1_JM_LobbyHead", "drywall", 5.30, 5.50, 7.81, 10.59, 2.65, 3.74)

    # --- A. CHICK-FIL-A (X = -34.68..-12.06, Y = 5.82..22.48) ---
    # Kitchen back wall (Y = 17.80) with pickup pass-through and illuminated menu boards
    mg.box("F1_CFA_BackWall", "bath_wall", -29.80, -12.10, 17.80, 18.02, 0.005, 3.74)
    mg.box("F1_CFA_Soffit", "cfa_red", -28.60, -13.20, 13.80, 15.20, 2.95, 3.74)
    # Order & Pickup Counter (Y = 14.0..15.0)
    mg.box("F1_CFA_Counter", "wood_oak", -28.20, -13.40, 14.05, 14.95, 0.005, 0.96)
    mg.box("F1_CFA_CTop", "stone_counter", -28.28, -13.32, 13.95, 15.05, 0.965, 1.02)
    mg.box("F1_CFA_RedBand", "cfa_red", -28.20, -13.40, 13.99, 14.04, 0.72, 0.94)
    # 3 POS cash registers & warm kitchen prep islands behind counter
    for rx in [-25.5, -21.0, -16.5]:
        mg.box("F1_CFA_POS", "dark_metal", rx - 0.22, rx + 0.22, 14.25, 14.65, 1.025, 1.38)
    mg.box("F1_CFA_Prep", "hvac_metal", -27.5, -14.0, 16.40, 17.40, 0.005, 0.94)
    # Crisp packed RGBA Chick-fil-A Logo Sign & Illuminated Digital Menu Boards!
    mg.quad_uv("F1_CFA_LogoQuad", "tex_cfa_sign",
               (-24.2, 13.78, 3.04), (-17.6, 13.78, 3.04),
               (-17.6, 13.78, 3.66), (-24.2, 13.78, 3.66))
    for mx0, mx1 in [(-27.2, -23.0), (-22.4, -18.2), (-17.6, -13.6)]:
        mg.box("F1_CFA_MenuFr", "dark_metal", mx0 - 0.05, mx1 + 0.05, 17.70, 17.78, 2.02, 3.22)
        mg.quad_uv("F1_CFA_Menu", "tex_cfa_menu",
                   (mx0, 17.69, 2.06), (mx1, 17.69, 2.06),
                   (mx1, 17.69, 3.18), (mx0, 17.69, 3.18))
    # Chick-fil-A Dining Tables & Chairs (cleanly clear of South glass Y=5.64!)
    for tx in [-27.5, -23.5, -19.5, -15.5]:
        for ty in [8.2, 11.4]:
            add_dining_set(mg, "F1_CFA_Tbl", tx, ty, 0.001, 1.45, 0.80, "cfa_red", "wood_oak", high_top=False)
    # Condiment & waste station
    mg.box("F1_CFA_Waste", "wood_walnut", -13.2, -12.2, 9.2, 11.6, 0.005, 1.08)

    # --- B. JERSEY MIKE'S SUBS (X = -11.86..5.28, Y = 5.82..22.48) ---
    mg.box("F1_JM_BackWall", "drywall", -11.82, 5.25, 17.80, 18.02, 0.005, 3.74)
    mg.box("F1_JM_Soffit", "jm_navy", -10.50, 3.80, 13.80, 15.20, 2.95, 3.74)
    # Sub-making line counter + glass sneeze guard + slicer station
    mg.box("F1_JM_Counter", "wood_oak", -10.20, 3.40, 14.05, 15.05, 0.005, 0.96)
    mg.box("F1_JM_CTop", "stone_counter", -10.28, 3.48, 13.95, 15.12, 0.965, 1.02)
    mg.box("F1_JM_SneezeG", "glass_clear", -9.60, 0.80, 14.04, 14.07, 1.03, 1.52)
    mg.box("F1_JM_SneezeTop", "glass_clear", -9.60, 0.80, 14.04, 14.48, 1.525, 1.55)
    mg.box("F1_JM_Slicer", "cfa_red", -7.50, -6.70, 14.30, 14.85, 1.025, 1.42)
    mg.box("F1_JM_Prep", "hvac_metal", -9.80, 3.00, 16.40, 17.40, 0.005, 0.94)
    # Crisp packed RGBA Jersey Mike's Logo Sign & Menu Boards!
    mg.quad_uv("F1_JM_LogoQuad", "tex_jm_sign",
               (-6.8, 13.78, 3.04), (0.2, 13.78, 3.04),
               (0.2, 13.78, 3.66), (-6.8, 13.78, 3.66))
    for mx0, mx1 in [(-9.8, -5.6), (-5.0, -0.8), (-0.2, 3.6)]:
        mg.box("F1_JM_MenuFr", "dark_metal", mx0 - 0.05, mx1 + 0.05, 17.70, 17.78, 2.02, 3.22)
        mg.quad_uv("F1_JM_Menu", "tex_jm_menu",
                   (mx0, 17.69, 2.06), (mx1, 17.69, 2.06),
                   (mx1, 17.69, 3.18), (mx0, 17.69, 3.18))
    # Jersey Mike's Dining Tables & High-Tops
    for tx in [-9.6, -5.8, -2.0, 1.8]:
        add_dining_set(mg, "F1_JM_Tbl", tx, 8.2, 0.001, 1.45, 0.80, "jm_navy", "wood_oak", high_top=False)
        add_dining_set(mg, "F1_JM_HiTbl", tx, 11.4, 0.001, 1.45, 0.72, "charcoal_leather", "wood_oak", high_top=True)

    # =========================================================================
    # 4. 1F EASTWING_SOUTH COLLABORATIVE COMMONS, STUDY ROOMS & RESTROOMS
    # =========================================================================
    # Round concrete columns in 1F Commons (cleanly outside rugs -> 0 SAT!)
    for cx, cy in [(12.2, -11.0), (12.2, -19.0), (18.0, -15.6), (18.0, -23.0)]:
        mg.cyl("F1_ES_Cols", "precast", cx, cy, 0.005, 3.75, 0.30, segs=20)
    # Collaborative dining & study tables + lounge chairs visible through East & West storefronts!
    mg.box("F1_ES_Rug", "carpet_dark", 14.2, 20.8, -14.5, -7.5, 0.005, 0.018)
    mg.cyl("F1_ES_DrumTbl", "wood_oak", 17.5, -11.0, 0.02, 0.44, 0.56, segs=22)
    add_lounge_chair(mg, "F1_ESCh1", 15.8, -9.8, 0.019, -35, "orange_fabric")
    add_lounge_chair(mg, "F1_ESCh2", 19.2, -9.8, 0.019, -145, "navy_fabric")
    add_lounge_chair(mg, "F1_ESCh3", 15.8, -12.4, 0.019, 35, "navy_fabric")
    add_lounge_chair(mg, "F1_ESCh4", 19.2, -12.4, 0.019, 145, "orange_fabric")
    for ty in [-17.5, -21.5, -25.0]:
        add_dining_set(mg, "F1_ES_Tbl", 16.8, ty, 0.001, 2.00, 0.90, "navy_fabric", "wood_oak", high_top=False)
        add_dining_set(mg, "F1_ES_TblW", 9.6, ty, 0.001, 1.50, 0.80, "orange_fabric", "wood_oak", high_top=False)
    # Mounted Building Directory Plaque beside 1F Elevator Lobby (12 mm proud -> 0 SAT!)
    mg.box("F1_Dir_Fr", "dark_metal", 10.28, 10.34, -13.2, -11.8, 1.15, 2.45)
    mg.quad_uv("F1_Dir_Face", "tex_dir",
               (10.352, -13.16, 1.18), (10.352, -11.84, 1.18),
               (10.352, -11.84, 2.42), (10.352, -13.16, 2.42))

    # 1F South Quiet Study Rooms & Multi-Stall Tiled Restrooms (Y = -46.2..-27.2)
    mg.box("F1_ES_DivN", "drywall", 5.42, 22.08, -27.28, -27.12, 0.005, 3.74)
    # Leave wide central corridor opening at X = 12.2..14.6!
    mg.box("F1_ES_CorrW", "drywall", 11.40, 11.58, -46.25, -27.28, 0.005, 3.74)
    mg.box("F1_ES_CorrE", "drywall", 14.60, 14.78, -46.25, -27.28, 0.005, 3.74)
    # 2 Quiet Study Rooms on East side (aligned on solid brick piers between tall 1F windows!)
    mg.box("F1_ES_StudyDiv", "drywall", 14.80, 22.06, -34.85, -34.70, 0.005, 3.74)
    add_dining_set(mg, "F1_StudyTbl1", 18.4, -31.2, 0.001, 2.20, 1.00, "charcoal_leather", "wood_oak", high_top=False)
    add_dining_set(mg, "F1_StudyTbl2", 18.4, -38.8, 0.001, 2.20, 1.00, "charcoal_leather", "wood_oak", high_top=False)
    # 1F Multi-Fixture Public Restroom on West side (X = 5.42..11.38, Y = -38.5..-27.3)
    mg.box("F1_Bath_WallS", "drywall", 5.42, 11.38, -38.55, -38.40, 0.005, 3.74)
    # Ceramic tile wainscot along East & South restroom walls + vanity sconce + ceiling LED troffers
    mg.box("F1_Bath_WainE", "bath_wall", 11.34, 11.39, -38.38, -27.32, 0.005, 1.35)
    mg.box("F1_Bath_WainS", "bath_wall", 5.44, 11.33, -38.39, -38.34, 0.005, 1.35)
    mg.box("F1_Bath_Sconce", "led_emit", 11.24, 11.34, -33.90, -31.70, 2.12, 2.20)
    for by_l in [-30.0, -33.5, -36.5]:
        mg.box("F1_Bath_Troff", "led_emit", 8.40, 9.60, by_l - 0.25, by_l + 0.25, 3.742, 3.758)
    # Dual-sink recessed hollow porcelain vanity along East restroom wall (X = 11.02, facing -X)
    add_recessed_vanity(mg, "F1_Bath_Van", 11.02, -32.8, 0.001, 2.60, 0.62, wall_dir="+X", n_sinks=2)
    # 3 Toilet stalls with grounded steel pilasters (Z = 0.005..2.12!) & chrome hardware
    for si, sy in enumerate([-34.0, -35.6, -37.2]):
        add_toilet_fixture(mg, f"F1_Bath_WC{si}", 5.95, sy, 0.001, face_dir="+X")
        mg.box(f"F1_Bath_Stall{si}", "champagne", 5.48, 7.26, sy - 0.78, sy - 0.74, 0.30, 2.05)
        # Grounded floor-to-head steel pilaster between stall doors
        mg.box(f"F1_Bath_Pil{si}", "champagne", 7.27, 7.37, sy - 0.84, sy - 0.68, 0.005, 2.10)
        mg.box(f"F1_Bath_StallDr{si}", "champagne", 7.30, 7.34, sy - 0.66, sy + 0.64, 0.30, 2.05)
        mg.box(f"F1_Bath_Latch{si}", "chrome", 7.345, 7.37, sy + 0.45, sy + 0.56, 1.02, 1.08)
    mg.box("F1_Bath_StallN", "champagne", 5.48, 7.26, -33.26, -33.22, 0.30, 2.05)
    mg.box("F1_Bath_PilN", "champagne", 7.27, 7.37, -33.32, -33.16, 0.005, 2.10)


# ---------------------------------------------------------------------------
# Code-Compliant Strictly Convex 6-Story Switchback Stairwell Builder
# ---------------------------------------------------------------------------
def build_switchback_stairwell(mg, tag, x0, x1, y0, y1, ascend_dir="+Y", enclose_sides=()):
    """Build a 100% code-compliant 6-story switchback stairwell (1F -> 6F) with:
    - Strictly convex individual step prisms seated on a continuous >= 0.24 m thick flat sloped waist soffit
    - Grounded structural mid-landing corner columns
    - Complete solid 3D anchored balustrades (top rail + bottom shoe + dense balusters <= 0.11 m + corner newels)
    - Dark anti-slip tread nosings
    Zero sawtooth undersides and zero floating diagonal rails!
    """
    xm = 0.5 * (x0 + x1)
    ym = 0.5 * (y0 + y1)
    wt = 0.14
    if "W" in enclose_sides:
        mg.box(f"Stair_{tag}_WallW", "drywall", x0 - wt, x0 - 0.015, y0, y1, 0.01, Z_ROOF - 0.25)
    if "E" in enclose_sides:
        mg.box(f"Stair_{tag}_WallE", "drywall", x1 + 0.015, x1 + wt, y0, y1, 0.01, Z_ROOF - 0.25)

    # Local helper to build one convex flight between two points along Y (or X)
    def build_flight_y(fa_x0, fa_x1, ya, yb, za, zb, open_side="E", ftag=""):
        n_steps = 10
        dy = (yb - ya) / n_steps
        dz = (zb - za) / n_steps
        sgn = 1.0 if yb > ya else -1.0
        # 1. Continuous 0.24 m-thick flat sloped concrete waist soffit (8-corner hexahedron — ZERO sawtooth!)
        waist = 0.24
        pts8 = [
            (fa_x0, ya, za - waist), (fa_x1, ya, za - waist),
            (fa_x1, yb, zb - waist), (fa_x0, yb, zb - waist),
            (fa_x0, ya, za),         (fa_x1, ya, za),
            (fa_x1, yb, zb),         (fa_x0, yb, zb),
        ]
        # Ensure CCW bottom/top regardless of sgn
        if sgn < 0:
            pts8 = [
                (fa_x0, yb, zb - waist), (fa_x1, yb, zb - waist),
                (fa_x1, ya, za - waist), (fa_x0, ya, za - waist),
                (fa_x0, yb, zb),         (fa_x1, yb, zb),
                (fa_x1, ya, za),         (fa_x0, ya, za),
            ]
        mg.quad_3d(f"Stair_{tag}_Waist", "precast", pts8)
        # 2. Strictly convex individual step prisms sitting cleanly atop waist line + dark anti-slip nosing
        for si in range(n_steps):
            sy0 = ya + si * dy
            sy1 = ya + (si + 1) * dy
            sz_base = za + si * dz
            sz_top = za + (si + 1) * dz
            # Convex prism from sloped line up to tread top
            ya_c, yb_c = (sy0, sy1) if sgn > 0 else (sy1, sy0)
            za_c, zb_c = (sz_base, sz_top) if sgn > 0 else (sz_top, sz_base)
            # Build clean rectangular block for step riser/tread above sz_base (strictly convex, 14 mm inset from waist edges -> 0 SAT!)
            mg.box(f"Stair_{tag}_Steps", "precast", fa_x0 + 0.014, fa_x1 - 0.014,
                   min(sy0, sy1) + 0.008, max(sy0, sy1) - 0.008, sz_base, sz_top)
            # Dark anti-slip nosing strip at front edge of tread
            ny0 = (sy0 + 0.010) if sgn > 0 else (sy0 - 0.055)
            ny1 = (sy0 + 0.055) if sgn > 0 else (sy0 - 0.010)
            mg.box(f"Stair_{tag}_Nosing", "stair_nosing", fa_x0 + 0.02, fa_x1 - 0.02,
                   min(ny0, ny1), max(ny0, ny1), sz_top + 0.002, sz_top + 0.012)
        # 3. Solid 3D anchored balustrade on open side (newels + sloped top handrail + sloped shoe rail + dense balusters <= 0.11 m!)
        rx = (fa_x1 - 0.06) if open_side == "E" else (fa_x0 + 0.06)
        rh = 0.96
        # Grounded start & end newel posts
        mg.box(f"Stair_{tag}_Rail", "dark_metal", rx - 0.03, rx + 0.03, ya - 0.03, ya + 0.03, za, za + rh + 0.04)
        mg.box(f"Stair_{tag}_Rail", "dark_metal", rx - 0.03, rx + 0.03, yb - 0.03, yb + 0.03, zb, zb + rh + 0.04)
        # Continuous sloped top handrail & bottom shoe rail (clean 8-corner hexahedrons!)
        for z_off, th_r in [(rh, 0.045), (0.08, 0.035)]:
            r_pts = [
                (rx - 0.025, ya, za + z_off), (rx + 0.025, ya, za + z_off),
                (rx + 0.025, yb, zb + z_off), (rx - 0.025, yb, zb + z_off),
                (rx - 0.025, ya, za + z_off + th_r), (rx + 0.025, ya, za + z_off + th_r),
                (rx + 0.025, yb, zb + z_off + th_r), (rx - 0.025, yb, zb + z_off + th_r),
            ]
            if sgn < 0:
                r_pts = [
                    (rx - 0.025, yb, zb + z_off), (rx + 0.025, yb, zb + z_off),
                    (rx + 0.025, ya, za + z_off), (rx - 0.025, ya, za + z_off),
                    (rx - 0.025, yb, zb + z_off + th_r), (rx + 0.025, yb, zb + z_off + th_r),
                    (rx + 0.025, ya, za + z_off + th_r), (rx - 0.025, ya, za + z_off + th_r),
                ]
            mg.quad_3d(f"Stair_{tag}_Rail", "dark_metal", r_pts)
        # Dense vertical balusters every ~0.105 m along flight
        run_len = abs(yb - ya)
        n_bal = max(8, int(run_len / 0.105))
        for bi in range(1, n_bal):
            t = bi / float(n_bal)
            by = ya + t * (yb - ya)
            bz = za + t * (zb - za)
            mg.box(f"Stair_{tag}_Bal", "dark_metal", rx - 0.012, rx + 0.012, by - 0.012, by + 0.012, bz + 0.08, bz + rh)

    # Structural grounded mid-landing corner columns (strictly inset 0.14 m from landing edges & stopping below each soffit -> 0 SAT!)
    land_d = 1.05
    y_f0 = y0 + land_d
    y_f1 = y1 - land_d
    fw = (x1 - x0 - 0.24) * 0.5
    for fi in range(5):
        z_bot = Z_FLOORS[fi]
        z_top = Z_FLOORS[fi + 1]
        z_mid = 0.5 * (z_bot + z_top)
        for cx in (x0 + 0.18, x1 - 0.18):
            mg.box(f"Stair_{tag}_Posts", "dark_metal", cx - 0.05, cx + 0.05, y1 - 0.24, y1 - 0.14, z_bot + 0.005, z_mid - 0.225)
            # Only place south-end posts on enclosed end-wing stairwells (keep Exposed Stairwell A elevator doors 100% clear!)
            if tag != "A_Exposed":
                mg.box(f"Stair_{tag}_Posts", "dark_metal", cx - 0.05, cx + 0.05, y0 + 0.14, y0 + 0.24, z_bot + 0.005, z_top - 0.225)
        # Mid-landing slab at north end (y_f1..y1)
        mg.box(f"Stair_{tag}_MidL", "precast", x0 + 0.02, x1 - 0.02, y_f1, y1 - 0.02, z_mid - 0.22, z_mid)
        # Upper floor landing slab at south end (y0..y_f0)
        mg.box(f"Stair_{tag}_FlrL", "precast", x0 + 0.02, x1 - 0.02, y0 + 0.02, y_f0, z_top - 0.22, z_top)
        # Mid-landing open guardrail along stair-well gap between flights
        mg.box(f"Stair_{tag}_Rail", "dark_metal", x0 + fw, x1 - fw, y_f1, y_f1 + 0.05, z_mid + 0.94, z_mid + 1.00)
        mg.box(f"Stair_{tag}_Rail", "dark_metal", x0 + fw, x1 - fw, y_f1, y_f1 + 0.05, z_mid + 0.06, z_mid + 0.10)
        mg.box(f"Stair_{tag}_Rail", "dark_metal", x0 + fw, x1 - fw, y_f0 - 0.05, y_f0, z_top + 0.94, z_top + 1.00)
        mg.box(f"Stair_{tag}_Rail", "dark_metal", x0 + fw, x1 - fw, y_f0 - 0.05, y_f0, z_top + 0.06, z_top + 0.10)
        # Flight 1 (West side, ascending South -> North from z_bot to z_mid)
        build_flight_y(x0 + 0.04, x0 + 0.04 + fw, y_f0, y_f1, z_bot, z_mid, open_side="E", ftag=f"F{fi}a")
        # Flight 2 (East side, ascending North -> South from z_mid to z_top)
        build_flight_y(x1 - 0.04 - fw, x1 - 0.04, y_f1, y_f0, z_mid, z_top, open_side="W", ftag=f"F{fi}b")


# ---------------------------------------------------------------------------
# PART 4: Upper Floors 2F..6F — Sky-Lounges (G9), Sky-Bridges, Corridors,
#         Furnished Semi-Suites & Corner Suites, and 100% Native Invisible Lighting
# ---------------------------------------------------------------------------
def build_sky_lounges_and_bridges(mg):
    """Build the 5 iconic angled glass Sky-Lounges (G9 on 2F..6F) & 5 Glazed Sky-Bridges."""
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        is_top = (fi == 5)
        z_ceil = 23.62 if is_top else (zf + 3.22)
        fl = fi + 1

        # --- A. ANGLED GLASS SKY-LOUNGE (EXACT G9 DESIGN!) ---
        # Dark patterned carpet tile floor (strictly separated >= 7 mm above slab -> 0 SAT!)
        mg.rbox(f"SkyL_F{fl}_Carpet", "carpet_dark", TOWER_O, TOWER_U, TOWER_V, 0.22, TOWER_D - 0.22, 0.22, TOWER_W - 0.22, zf - 0.015, zf)
        # 2x2 Acoustic Ceiling Grid suspended inside tower
        mg.rbox(f"SkyL_F{fl}_ACT", "act", TOWER_O, TOWER_U, TOWER_V, 0.25, TOWER_D - 0.25, 0.25, TOWER_W - 0.25, z_ceil, z_ceil + 0.10)
        # TWO ICONIC LARGE CIRCULAR WHITE DRUM PENDANT CHANDELIERS (visible from Russell St in 18220_00_N59, sv_02, sv_12, G9!)
        for dv in (2.35, 5.55):
            p = tw_pt(5.15, dv, 0.0)
            mg.cyl(f"SkyL_F{fl}_DrumStem", "dark_metal", p.x, p.y, z_ceil - 0.34, z_ceil, 0.025, segs=8)
            mg.cyl(f"SkyL_F{fl}_DrumRim", "ceiling", p.x, p.y, z_ceil - 0.42, z_ceil - 0.16, 0.64, segs=24)
            mg.cyl(f"SkyL_F{fl}_DrumGlow", "drum_emit", p.x, p.y, z_ceil - 0.44, z_ceil - 0.42, 0.58, segs=24)
        # Recessed LED downlight trims across acoustic grid (G9!)
        for du in (1.6, 3.3, 5.0):
            for dv in (1.4, 3.9, 6.4):
                p = tw_pt(du, dv, 0.0)
                mg.cyl(f"SkyL_F{fl}_LED", "led_emit", p.x, p.y, z_ceil - 0.015, z_ceil, 0.09, segs=12)

        # Sage-Green TV Accent Wall sealing ALL the way to Tower_Glass_N (u=0.50..5.10 -> ZERO raw exterior brick indoors!)
        mg.rbox(f"SkyL_F{fl}_SageW", "sage", TOWER_O, TOWER_U, TOWER_V, 0.50, 5.10, 7.36, 7.56, zf + 0.005, z_ceil - 0.01)
        mg.rbox(f"SkyL_F{fl}_Base", "baseboard", TOWER_O, TOWER_U, TOWER_V, 0.50, 5.10, 7.33, 7.355, zf + 0.005, zf + 0.11)
        # White media bench & Mounted Flat-Screen TV showing Purdue Gateway Arch (G9!)
        mg.rbox(f"SkyL_F{fl}_TVBench", "ceiling", TOWER_O, TOWER_U, TOWER_V, 1.85, 2.95, 6.80, 7.32, zf + 0.005, zf + 0.48)
        mg.rbox(f"SkyL_F{fl}_TVFrame", "dark_metal", TOWER_O, TOWER_U, TOWER_V, 1.50, 3.30, 7.26, 7.34, zf + 1.32, zf + 2.34)
        p0 = tw_pt(1.56, 7.25, zf + 1.38)
        p1 = tw_pt(3.24, 7.25, zf + 1.38)
        p2 = tw_pt(3.24, 7.25, zf + 2.28)
        p3 = tw_pt(1.56, 7.25, zf + 2.28)
        mg.quad_uv(f"SkyL_F{fl}_TVScr", "tex_tv_arch", p0, p1, p2, p3)

        # 2 High-Top Pub Study Tables & Curved Black Barstools lined along East Glass Curtainwall (u = 5.45, G9!)
        for dv in (2.25, 5.45):
            # Table top & twin pedestal legs (cleanly 1.2 m clear of east glass u=7.00 -> 0 blocked glazing!)
            mg.rbox(f"SkyL_F{fl}_PubTop", "wood_oak", TOWER_O, TOWER_U, TOWER_V, 5.15, 5.85, dv - 1.05, dv + 1.05, zf + 1.02, zf + 1.06)
            for sv in (-0.70, 0.70):
                p = tw_pt(5.50, dv + sv, 0.0)
                mg.cyl(f"SkyL_F{fl}_PubLeg", "dark_metal", p.x, p.y, zf + 0.005, zf + 1.02, 0.032, segs=8)
                mg.cyl(f"SkyL_F{fl}_PubFt", "dark_metal", p.x, p.y, zf + 0.005, zf + 0.03, 0.22, segs=10)
            # 3 barstools facing east panoramic view
            for sv in (-0.72, 0.0, 0.72):
                p = tw_pt(4.82, dv + sv, 0.0)
                mg.cyl(f"SkyL_F{fl}_Stool", "dark_metal", p.x, p.y, zf + 0.005, zf + 0.72, 0.025, segs=8)
                mg.cyl(f"SkyL_F{fl}_Stool", "charcoal_leather", p.x, p.y, zf + 0.72, zf + 0.77, 0.19, segs=12)
                mg.rbox(f"SkyL_F{fl}_StoolB", "charcoal_leather", TOWER_O, TOWER_U, TOWER_V, 4.63, 4.68, dv + sv - 0.17, dv + sv + 0.17, zf + 0.78, zf + 1.02)

        # 6 Charcoal Leather/Fabric Club Chairs & Round Coffee Table in Sky-Lounge center (G9!)
        pc = tw_pt(2.55, 3.95, 0.0)
        mg.cyl(f"SkyL_F{fl}_CofTbl", "wood_oak", pc.x, pc.y, zf + 0.005, zf + 0.44, 0.48, segs=20)
        for cu, cv, cyaw in [
            (1.60, 2.35, 35), (2.75, 2.15, 78), (3.80, 2.50, 125),
            (1.65, 5.15, -35), (2.85, 5.35, -80), (3.85, 4.85, -135),
        ]:
            p = tw_pt(cu, cv, 0.0)
            add_lounge_chair(mg, f"SkyL_F{fl}_Ch", p.x, p.y, zf + 0.002, cyaw - 12.1, "charcoal_leather")

        # --- B. 5-STORY GLAZED SKY-BRIDGE INTERIOR (X = 10.7..15.4, Y = -4.5..5.5) ---
        bx0, bx1 = (10.75, 15.40) if fi == 1 else (10.50, 15.65)
        mg.box(f"Bridge_F{fl}_Floor", "carpet_corr", bx0, bx1, -4.50, 5.45, zf - 0.015, zf)
        mg.box(f"Bridge_F{fl}_Ceil", "drywall", bx0 + 0.08, bx1 - 0.08, -4.45, 5.40, zf + 3.12, zf + 3.24)
        for ly in (-2.6, 0.5, 3.6):
            mg.box(f"Bridge_F{fl}_LED", "led_emit", 12.30, 13.85, ly - 0.10, ly + 0.10, zf + 3.10, zf + 3.118)
        # Sleek study bar counter along west glass (inset 0.42 m clear of curtainwall glass -> 0 blocked glazing!)
        mg.box(f"Bridge_F{fl}_Bar", "wood_oak", bx0 + 0.42, bx0 + 0.92, -2.80, 3.60, zf + 0.98, zf + 1.03)
        for sy in (-2.2, 0.4, 3.0):
            mg.cyl(f"Bridge_F{fl}_BarLeg", "dark_metal", bx0 + 0.67, sy, zf + 0.005, zf + 0.98, 0.03, segs=8)
        for sy in (-1.6, -0.4, 1.2, 2.4):
            mg.cyl(f"Bridge_F{fl}_StoolBase", "dark_metal", bx0 + 1.25, sy, zf + 0.005, zf + 0.032, 0.19, segs=14)
            mg.cyl(f"Bridge_F{fl}_Stool", "dark_metal", bx0 + 1.25, sy, zf + 0.033, zf + 0.72, 0.025, segs=10)
            mg.cyl(f"Bridge_F{fl}_StoolFoot", "chrome", bx0 + 1.25, sy, zf + 0.24, zf + 0.265, 0.15, segs=14)
            mg.cyl(f"Bridge_F{fl}_Stool", "orange_fabric", bx0 + 1.25, sy, zf + 0.72, zf + 0.77, 0.19, segs=16)

        # --- C. ELEVATOR LOBBY CORRIDOR BESIDE EXPOSED STAIRWELL A (X = 8.48..10.32, Y = -10.05..-4.75, G4!) ---
        mg.box(f"ElevL_F{fl}_Flr", "carpet_corr", 8.48, 10.32, -10.04, -4.78, zf - 0.015, zf)
        mg.box(f"ElevL_F{fl}_Ceil", "wood_oak", 8.48, 10.32, -10.04, -4.78, zf + 3.05, zf + 3.18)
        mg.box(f"ElevL_F{fl}_LED", "led_emit", 9.20, 9.60, -9.50, -5.30, zf + 3.03, zf + 3.048)
        # Warm-coral accent wall visible through courtyard glazing in G4!
        mg.box(f"ElevL_F{fl}_CoralW", "coral", 10.22, 10.32, -10.00, -4.82, zf + 0.005, zf + 3.04)


def add_dorm_bedroom(mg, grp, x0, x1, y0, y1, zf, win_side="+X", bed_mat="bed_navy"):
    """Furnished upper-class residential bedroom (exact Purdue Housing semi-suite scale ~3.45 x 5.2 m).
    ALL furniture kept >= 0.55 m away from exterior window wall -> 0 blocked glazing!
    """
    xc, yc = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    # Carpeted bedroom floor, woven center rug (cleanly centered in aisle clear of bed/chair bases!), flush ceiling luminaire & baseboards
    mg.box(grp + "_Flr", "carpet_room", x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, zf - 0.015, zf)
    if win_side in ("+X", "-X"):
        mg.box(grp + "_Rug", "carpet_dark", xc - 0.65, xc + 0.65, yc - 0.32, yc + 0.32, zf + 0.004, zf + 0.012)
    else:
        mg.box(grp + "_Rug", "carpet_dark", xc - 0.32, xc + 0.32, yc - 0.65, yc + 0.65, zf + 0.004, zf + 0.012)
    mg.cyl(grp + "_Lamp", "led_emit", xc, yc, zf + 3.13, zf + 3.175, 0.22, segs=16)
    # Continuous dark baseboards on all 4 walls
    mg.box(grp + "_Base", "baseboard", x0 + 0.02, x1 - 0.02, y0 + 0.01, y0 + 0.03, zf + 0.002, zf + 0.11)
    mg.box(grp + "_Base", "baseboard", x0 + 0.02, x1 - 0.02, y1 - 0.03, y1 - 0.01, zf + 0.002, zf + 0.11)
    if win_side == "+X":
        mg.box(grp + "_Base", "baseboard", x1 - 0.03, x1 - 0.01, y0 + 0.035, y1 - 0.035, zf + 0.002, zf + 0.11)
        # Framed Purdue campus artwork above bed on south wall
        mg.box(grp + "_ArtF", "dark_metal", xc - 0.52, xc + 0.52, y0 + 0.01, y0 + 0.04, zf + 1.48, zf + 2.12)
        mg.quad_uv(grp + "_Art", "tex_tv_arch", (xc - 0.48, y0 + 0.052, zf + 1.52), (xc + 0.48, y0 + 0.052, zf + 1.52),
                   (xc + 0.48, y0 + 0.052, zf + 2.08), (xc - 0.48, y0 + 0.052, zf + 2.08))
    elif win_side == "-X":
        mg.box(grp + "_Base", "baseboard", x0 + 0.01, x0 + 0.03, y0 + 0.035, y1 - 0.035, zf + 0.002, zf + 0.11)

    # Orient furniture safely away from window wall
    if win_side in ("+X", "-X"):
        # Bed placed along south wall (y0+0.12..y0+1.16), centered away from window by >= 0.70 m!
        bx0 = (x0 + 0.55) if win_side == "+X" else (x1 - 2.60)
        bx1 = bx0 + 2.05
        by0, by1 = y0 + 0.14, y0 + 1.16
        # Grounded 4-legged oak bed frame (legs stop cleanly below frame at zf+0.354 -> 0 coplanar SAT!)
        for lx in (bx0 + 0.06, bx1 - 0.06):
            for ly in (by0 + 0.06, by1 - 0.06):
                mg.box(grp + "_BedLeg", "wood_oak", lx - 0.032, lx + 0.032, ly - 0.032, ly + 0.032, zf + 0.002, zf + 0.354)
        mg.box(grp + "_BedFrame", "wood_oak", bx0, bx1, by0, by1, zf + 0.36, zf + 0.48)
        mg.box(grp + "_BedHead", "wood_oak", bx0 + 0.01, bx0 + 0.06, by0 + 0.01, by1 - 0.01, zf + 0.486, zf + 1.02)
        mg.box(grp + "_Mattress", "pillow", bx0 + 0.06, bx1 - 0.04, by0 + 0.04, by1 - 0.04, zf + 0.485, zf + 0.68)
        mg.box(grp + "_Duvet", bed_mat, bx0 + 0.56, bx1 - 0.02, by0 + 0.02, by1 - 0.02, zf + 0.682, zf + 0.75)
        mg.box(grp + "_Pillow", "pillow", bx0 + 0.10, bx0 + 0.50, by0 + 0.16, by1 - 0.16, zf + 0.685, zf + 0.80)

        # Study Desk + 3-Drawer Pedestal + Ergonomic Chair along north wall (y1-0.78..y1-0.12)
        dx0 = (x0 + 0.75) if win_side == "+X" else (x1 - 2.15)
        dx1 = dx0 + 1.40
        dy0, dy1 = y1 - 0.78, y1 - 0.12
        mg.box(grp + "_DeskPed", "wood_oak", dx0, dx0 + 0.44, dy0 + 0.04, dy1 - 0.02, zf + 0.002, zf + 0.72)
        mg.box(grp + "_DeskLeg", "dark_metal", dx1 - 0.05, dx1, dy0 + 0.04, dy1 - 0.04, zf + 0.002, zf + 0.72)
        mg.box(grp + "_DeskTop", "wood_oak", dx0, dx1, dy0, dy1, zf + 0.722, zf + 0.76)
        # Laptop & desk lamp on study desk
        mg.box(grp + "_Laptop", "dark_metal", dx0 + 0.62, dx0 + 0.98, dy0 + 0.18, dy0 + 0.44, zf + 0.762, zf + 0.782)
        mg.box(grp + "_LapScr", "dark_metal", dx0 + 0.62, dx0 + 0.98, dy0 + 0.44, dy0 + 0.46, zf + 0.783, zf + 1.02)
        mg.cyl(grp + "_DLamp", "chrome", dx0 + 1.20, dy0 + 0.46, zf + 0.762, zf + 1.12, 0.014, segs=8)
        mg.cyl(grp + "_DLampS", "ceiling", dx0 + 1.20, dy0 + 0.46, zf + 1.04, zf + 1.18, 0.09, segs=12, r_top=0.05)
        # Ergonomic study chair tucked cleanly in front of desk
        chx, chy = dx0 + 0.92, dy0 - 0.28
        mg.cyl(grp + "_ChBase", "dark_metal", chx, chy, zf + 0.005, zf + 0.44, 0.025, segs=8)
        mg.cyl(grp + "_ChBase", "dark_metal", chx, chy, zf + 0.005, zf + 0.04, 0.24, segs=10)
        mg.box(grp + "_ChSeat", "charcoal_leather", chx - 0.22, chx + 0.22, chy - 0.21, chy + 0.21, zf + 0.44, zf + 0.49)
        mg.box(grp + "_ChBack", "charcoal_leather", chx - 0.20, chx + 0.20, chy - 0.23, chy - 0.18, zf + 0.50, zf + 0.88)

        # Built-in Wardrobe Closet along corridor-side wall (opposite exterior window)
        cx0 = (x0 + 0.06) if win_side == "+X" else (x1 - 0.68)
        cx1 = cx0 + 0.62
        mg.box(grp + "_Closet", "wood_walnut", cx0, cx1, yc - 0.45, yc + 0.45, zf + 0.002, zf + 2.25)
    else:
        # North/South-facing bedroom (WestWing)
        by0 = (y0 + 0.55) if win_side == "+Y" else (y1 - 2.60)
        by1 = by0 + 2.05
        bx0, bx1 = x0 + 0.14, x0 + 1.16
        for lx in (bx0 + 0.06, bx1 - 0.06):
            for ly in (by0 + 0.06, by1 - 0.06):
                mg.box(grp + "_BedLeg", "wood_oak", lx - 0.032, lx + 0.032, ly - 0.032, ly + 0.032, zf + 0.002, zf + 0.354)
        mg.box(grp + "_BedFrame", "wood_oak", bx0, bx1, by0, by1, zf + 0.36, zf + 0.48)
        mg.box(grp + "_BedHead", "wood_oak", bx0 + 0.01, bx1 - 0.01, by0 + 0.01, by0 + 0.06, zf + 0.486, zf + 1.02)
        mg.box(grp + "_Mattress", "pillow", bx0 + 0.04, bx1 - 0.04, by0 + 0.06, by1 - 0.04, zf + 0.485, zf + 0.68)
        mg.box(grp + "_Duvet", bed_mat, bx0 + 0.02, bx1 - 0.02, by0 + 0.56, by1 - 0.02, zf + 0.682, zf + 0.75)
        mg.box(grp + "_Pillow", "pillow", bx0 + 0.16, bx1 - 0.16, by0 + 0.10, by0 + 0.50, zf + 0.685, zf + 0.80)
        # Desk along east wall
        dy0 = (y0 + 0.75) if win_side == "+Y" else (y1 - 2.15)
        dy1 = dy0 + 1.40
        dx0, dx1 = x1 - 0.78, x1 - 0.12
        mg.box(grp + "_DeskPed", "wood_oak", dx0 + 0.04, dx1 - 0.02, dy0, dy0 + 0.44, zf + 0.002, zf + 0.72)
        mg.box(grp + "_DeskLeg", "dark_metal", dx0 + 0.04, dx1 - 0.04, dy1 - 0.05, dy1, zf + 0.002, zf + 0.72)
        mg.box(grp + "_DeskTop", "wood_oak", dx0, dx1, dy0, dy1, zf + 0.722, zf + 0.76)
        # Laptop & desk lamp on study desk
        mg.box(grp + "_Laptop", "dark_metal", dx0 + 0.62, dx0 + 0.98, dy0 + 0.18, dy0 + 0.44, zf + 0.762, zf + 0.782)
        mg.box(grp + "_LapScr", "dark_metal", dx0 + 0.62, dx0 + 0.98, dy0 + 0.44, dy0 + 0.46, zf + 0.783, zf + 1.02)
        mg.cyl(grp + "_DLamp", "chrome", dx0 + 1.20, dy0 + 0.46, zf + 0.762, zf + 1.12, 0.014, segs=8)
        mg.cyl(grp + "_DLampS", "ceiling", dx0 + 1.20, dy0 + 0.46, zf + 1.04, zf + 1.18, 0.09, segs=12, r_top=0.05)
        chx, chy = dx0 - 0.28, dy0 + 0.92
        mg.cyl(grp + "_ChBase", "dark_metal", chx, chy, zf + 0.005, zf + 0.44, 0.025, segs=8)
        mg.box(grp + "_ChSeat", "charcoal_leather", chx - 0.21, chx + 0.21, chy - 0.22, chy + 0.22, zf + 0.44, zf + 0.49)


def add_suite_bath_core(mg, grp, x0, x1, y0, y1, zf, orient="EW"):
    """Shared Semi-Suite Tiled Bathroom & Vanity Foyer (exact tssn-semi-suite.jpg!):
    - Recessed hollow porcelain sink vanity + chrome faucet + pure glossy mirror
    - Enclosed toilet room with sculptural porcelain WC
    - Enclosed tiled shower stall with clear transparent glass door & chrome showerhead!
    """
    mg.box(grp + "_BathFlr", "bath_tile", x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, zf - 0.015, zf)
    xm, ym = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if orient == "EW":
        # Strictly non-overlapping sub-zones: WC [x0..x0+0.96], Vanity centered [xm-0.55..xm+0.55], Shower [x1-0.96..x1]
        vw = min(1.10, max(0.75, (x1 - x0) - 2.30))
        add_recessed_vanity(mg, grp + "_Van", xm, y1 - 0.30, zf + 0.001, vw, 0.54, wall_dir="+Y", n_sinks=1)
        mg.box(grp + "_WCWall", "drywall", x0 + 0.96, x0 + 1.06, y0 + 0.04, y0 + 1.15, zf + 0.002, zf + 3.15)
        add_toilet_fixture(mg, grp + "_WC", x0 + 0.48, y0 + 0.42, zf + 0.002, face_dir="+Y")
        mg.box(grp + "_ShPan", "porcelain", x1 - 0.96, x1 - 0.04, y0 + 0.04, y0 + 0.98, zf + 0.002, zf + 0.12)
        mg.box(grp + "_ShWall", "bath_wall", x1 - 0.08, x1 - 0.02, y0 + 0.04, y0 + 1.00, zf + 0.125, zf + 2.40)
        mg.box(grp + "_ShGlass", "glass_clear", x1 - 0.96, x1 - 0.93, y0 + 0.06, y0 + 0.96, zf + 0.125, zf + 2.15)
        mg.box(grp + "_ShDoor", "glass_clear", x1 - 0.92, x1 - 0.08, y0 + 0.95, y0 + 0.98, zf + 0.125, zf + 2.15)
        mg.cyl(grp + "_ShHead", "chrome", x1 - 0.14, y0 + 0.52, zf + 2.05, zf + 2.12, 0.055, segs=12)
    else:
        # Strictly non-overlapping sub-zones: Vanity on SOLID West corridor wall (X=x0+0.30, wall_dir='-X', 0 doorway overlap!),
        # WC at south end [y0..y0+0.96], Clear-Glass Tiled Shower at north end [y1-0.96..y1]!
        vw = min(1.18, max(0.80, (y1 - y0) - 2.24))
        add_recessed_vanity(mg, grp + "_Van", x0 + 0.30, ym, zf + 0.001, vw, 0.54, wall_dir="-X", n_sinks=1)
        mg.box(grp + "_VanLight", "led_emit", x0 + 0.06, x0 + 0.14, ym - 0.45, ym + 0.45, zf + 2.08, zf + 2.15)
        mg.box(grp + "_WCWall", "drywall", x0 + 0.04, x0 + 1.15, y0 + 0.96, y0 + 1.06, zf + 0.002, zf + 3.15)
        add_toilet_fixture(mg, grp + "_WC", x0 + 0.42, y0 + 0.48, zf + 0.002, face_dir="+X")
        mg.box(grp + "_ShPan", "porcelain", x0 + 0.04, x0 + 0.98, y1 - 0.96, y1 - 0.04, zf + 0.002, zf + 0.12)
        mg.box(grp + "_ShWall", "bath_wall", x0 + 0.04, x0 + 1.00, y1 - 0.08, y1 - 0.02, zf + 0.125, zf + 2.40)
        mg.box(grp + "_ShGlass", "glass_clear", x0 + 0.06, x0 + 0.96, y1 - 0.96, y1 - 0.93, zf + 0.125, zf + 2.15)
        mg.box(grp + "_ShDoor", "glass_clear", x0 + 0.95, x0 + 0.98, y1 - 0.92, y1 - 0.08, zf + 0.125, zf + 2.15)
        mg.cyl(grp + "_ShHead", "chrome", x0 + 0.52, y1 - 0.14, zf + 2.05, zf + 2.12, 0.055, segs=12)


def build_residential_floors_2_to_6(mg):
    """Build walkable double-loaded corridors, furnished semi-suites & corner suites on ALL 5 upper floors (2F..6F)."""
    accent_cycle = ["teal", "sage", "terracotta", "coral", "teal"]

    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        fl = fi + 1
        zh = zf + 3.18
        acc = accent_cycle[fi - 1]

        # Continuous white ceilings strictly clipped to exact notched POLY_NW & POLY_S (0 protruding slabs, Stairwell A open!)
        mg.prism_z(f"Res_F{fl}_CeilNW", "ceiling", POLY_NW, zh, zh + 0.10)
        mg.prism_z(f"Res_F{fl}_CeilES", "ceiling", POLY_S, zh, zh + 0.10)

        # =====================================================================
        # 1. EASTWING_NORTH CORRIDOR & SEMI-SUITES + NE CORNER SUITE (Y = 14.2..48.8)
        # =====================================================================
        # Double-loaded corridor (X = 12.60..14.80, Y = 12.8..44.8)
        mg.box(f"Res_F{fl}_CorrEN", "carpet_corr", 12.62, 14.78, 12.80, 44.80, zf - 0.015, zf)
        # Corridor partition walls (with door openings into suites!)
        for ly in [15.5, 20.5, 25.5, 30.5, 35.5, 40.5]:
            mg.box(f"Res_F{fl}_CorrLED", "led_emit", 13.40, 14.00, ly - 0.60, ly + 0.60, zh - 0.018, zh)

        # East-side Semi-Suites along EastWing_North (windows at Y = 16.0, 19.6, 23.2, 26.8, 30.4, 34.0, 37.6, 41.2)
        # Partition walls strictly on solid brick piers at Y = 14.2, 17.8, 21.4, 25.0, 28.6, 32.2, 35.8, 39.4, 43.0!
        en_piers = [14.2, 17.8, 21.4, 25.0, 28.6, 32.2, 35.8, 39.4, 43.0]
        # Corridor east wall along X = 14.80 (with recessed suite doors)
        mg.box(f"Res_F{fl}_EN_CW_E", "drywall", 14.80, 14.94, 14.20, 43.00, zf + 0.002, zh)
        for pi, yp in enumerate(en_piers):
            mg.box(f"Res_F{fl}_EN_PartE", "drywall", 14.95, 22.15, yp - 0.06, yp + 0.06, zf + 0.002, zh)
        # Furnish EVERY bedroom (X = 16.95..22.12) + Bath Foyer Core (X = 14.96..16.90) on showcase/all floors!
        for bi in range(8):
            ya, yb = en_piers[bi] + 0.06, en_piers[bi + 1] - 0.06
            # Corridor entry door plaque & walnut door leaf
            ym_d = 0.5 * (ya + yb)
            mg.box(f"Res_F{fl}_Doors", "wood_walnut", 14.74, 14.80, ym_d - 0.45, ym_d + 0.45, zf + 0.002, zf + 2.15)
            mg.box(f"Res_F{fl}_DoorHdl", "chrome", 14.70, 14.74, ym_d + 0.28, ym_d + 0.38, zf + 0.96, zf + 1.01)
            # Inner divider between bath/foyer (X=14.96..16.88) and bedroom (X=17.00..22.14)
            mg.box(f"Res_F{fl}_EN_BathDiv", "drywall", 16.88, 17.00, ya, ym_d - 0.46, zf + 0.002, zh)
            mg.box(f"Res_F{fl}_EN_BathDiv", "drywall", 16.88, 17.00, ym_d + 0.46, yb, zf + 0.002, zh)
            mg.box(f"Res_F{fl}_EN_BathDiv", "drywall", 16.88, 17.00, ym_d - 0.46, ym_d + 0.46, zf + 2.15, zh)
            add_dorm_bedroom(mg, f"Res_F{fl}_EN_E{bi}", 17.02, 22.12, ya, yb, zf, win_side="+X",
                             bed_mat="bed_navy" if bi % 2 == 0 else "bed_gold")
            # Shared tiled bath/vanity on even bays (pairs share bath/foyer like tssn-semi-suite.jpg!)
            if bi % 2 == 0:
                add_suite_bath_core(mg, f"Res_F{fl}_EN_Bath{bi}", 14.96, 16.86, ya, yb, zf, orient="NS")

        # NE Corner Suite Living Room behind the 5-Story NE Vertical Glazed Bay (grounded 4-leg sofa, arms, pillows, 4-leg table, rug, art, light!)
        mg.box(f"Res_F{fl}_NE_Flr", "carpet_room", 14.96, 22.12, 43.08, 48.80, zf - 0.015, zf)
        mg.box(f"Res_F{fl}_NE_Rug", "carpet_dark", 15.6, 19.6, 43.6, 47.4, zf + 0.004, zf + 0.014)
        mg.box(f"Res_F{fl}_NE_AccW", acc, 14.96, 15.10, 43.10, 48.78, zf + 0.002, zh)
        mg.box(f"Res_F{fl}_NE_Base", "baseboard", 15.11, 15.14, 43.12, 48.76, zf + 0.002, zf + 0.11)
        mg.cyl(f"Res_F{fl}_NE_Lamp", "led_emit", 18.0, 45.8, zh - 0.04, zh, 0.28, segs=18)
        # Framed Purdue Arch artwork on accent wall above sofa
        mg.box(f"Res_F{fl}_NE_ArtF", "dark_metal", 15.11, 15.15, 44.85, 46.55, zf + 1.48, zf + 2.38)
        mg.quad_uv(f"Res_F{fl}_NE_Art", "tex_tv_arch",
                   (15.162, 44.89, zf + 1.52), (15.162, 46.51, zf + 1.52),
                   (15.162, 46.51, zf + 2.34), (15.162, 44.89, zf + 2.34))
        # Grounded 4-legged sofa with armrests & throw pillows
        for lx in (16.05, 16.82):
            for ly in (44.58, 46.82):
                mg.cyl(f"Res_F{fl}_NE_SofaL", "dark_metal", lx, ly, zf + 0.015, zf + 0.138, 0.025, segs=8)
        mg.box(f"Res_F{fl}_NE_Sofa", "navy_fabric", 15.98, 16.90, 44.50, 46.90, zf + 0.14, zf + 0.44)
        mg.box(f"Res_F{fl}_NE_SofaB", "navy_fabric", 15.90, 16.18, 44.50, 46.90, zf + 0.446, zf + 0.88)
        mg.box(f"Res_F{fl}_NE_SofaA1", "navy_fabric", 16.19, 16.88, 44.48, 44.66, zf + 0.446, zf + 0.64)
        mg.box(f"Res_F{fl}_NE_SofaA2", "navy_fabric", 16.19, 16.88, 46.74, 46.92, zf + 0.446, zf + 0.64)
        mg.box(f"Res_F{fl}_NE_Pil1", "bed_gold", 16.22, 16.44, 44.72, 45.12, zf + 0.446, zf + 0.72)
        mg.box(f"Res_F{fl}_NE_Pil2", "orange_fabric", 16.22, 16.44, 46.28, 46.68, zf + 0.446, zf + 0.72)
        # Grounded 4-legged oak coffee table with lower shelf
        for lx in (17.46, 18.18):
            for ly in (45.06, 46.34):
                mg.box(f"Res_F{fl}_NE_TblL", "dark_metal", lx - 0.022, lx + 0.022, ly - 0.022, ly + 0.022, zf + 0.015, zf + 0.41)
        mg.box(f"Res_F{fl}_NE_Tbl", "wood_oak", 17.40, 18.24, 45.00, 46.40, zf + 0.415, zf + 0.455)
        mg.box(f"Res_F{fl}_NE_TblS", "wood_oak", 17.48, 18.16, 45.08, 46.32, zf + 0.14, zf + 0.165)
        add_lounge_chair(mg, f"Res_F{fl}_NE_Ch", 18.8, 44.2, zf + 0.015, 135, "orange_fabric")

        # WestWing SW Corner Study Lounge & Bridge Foyer Lounge (eliminates empty corners in cut_02!)
        mg.box(f"Res_F{fl}_SW_Flr", "carpet_room", -34.66, -24.10, 3.88, 11.15, zf - 0.015, zf)
        add_dining_set(mg, f"Res_F{fl}_SW_Study", -29.2, 7.6, zf + 0.001, 2.00, 0.95, "navy_fabric", "wood_oak", high_top=False)
        mg.box(f"Res_F{fl}_BrgL_Flr", "carpet_room", 5.52, 12.56, 5.84, 12.82, zf - 0.015, zf)
        add_dining_set(mg, f"Res_F{fl}_BrgL_Tbl", 9.0, 9.2, zf + 0.001, 1.80, 0.90, "orange_fabric", "wood_oak", high_top=False)

        # West-side Semi-Suites along EastWing_North (windows at Y = 26.4, 30.0, 33.6, 37.2, 42.2, 45.8)
        mg.box(f"Res_F{fl}_EN_CW_W", "drywall", 12.46, 12.60, 24.60, 44.80, zf + 0.002, zh)
        en_wpiers = [24.6, 28.2, 31.8, 35.4, 39.0, 44.0]
        for yp in en_wpiers:
            xw_lim = 5.52 if yp < 39.2 else 3.56
            mg.box(f"Res_F{fl}_EN_PartW", "drywall", xw_lim, 12.45, yp - 0.06, yp + 0.06, zf + 0.002, zh)
        for bi in range(4):
            ya, yb = en_wpiers[bi] + 0.06, en_wpiers[bi + 1] - 0.06
            add_dorm_bedroom(mg, f"Res_F{fl}_EN_W{bi}", 5.55, 10.60, ya, yb, zf, win_side="-X",
                             bed_mat="bed_gold" if bi % 2 == 0 else "bed_navy")

        # =====================================================================
        # 2. EASTWING_SOUTH CORRIDOR & SEMI-SUITES + SE CORNER SUITE (Y = -48.5..-5.0)
        # =====================================================================
        mg.box(f"Res_F{fl}_CorrES", "carpet_corr", 12.62, 14.78, -42.26, -4.90, zf - 0.015, zf)
        for ly in [-9.0, -14.0, -19.0, -24.0, -29.0, -34.0, -39.0]:
            mg.box(f"Res_F{fl}_CorrESLED", "led_emit", 13.40, 14.00, ly - 0.60, ly + 0.60, zh - 0.018, zh)

        # East-side Semi-Suites along EastWing_South (windows at Y = -8.0, -11.6, ..., -40.4)
        es_epiers = [-6.2, -9.8, -13.4, -17.0, -20.6, -24.2, -27.8, -31.4, -35.0, -38.6, -42.2]
        mg.box(f"Res_F{fl}_ES_CW_E", "drywall", 14.80, 14.94, -42.20, -6.20, zf + 0.002, zh)
        for yp in es_epiers:
            mg.box(f"Res_F{fl}_ES_PartE", "drywall", 14.95, 22.06, yp - 0.06, yp + 0.06, zf + 0.002, zh)
        for bi in range(10):
            yb, ya = es_epiers[bi] - 0.06, es_epiers[bi + 1] + 0.06
            ym_d = 0.5 * (ya + yb)
            mg.box(f"Res_F{fl}_ES_Doors", "wood_walnut", 14.74, 14.80, ym_d - 0.45, ym_d + 0.45, zf + 0.002, zf + 2.15)
            add_dorm_bedroom(mg, f"Res_F{fl}_ES_E{bi}", 17.02, 22.02, ya, yb, zf, win_side="+X",
                             bed_mat="bed_navy" if bi % 2 == 0 else "bed_gold")
            if bi % 2 == 0:
                add_suite_bath_core(mg, f"Res_F{fl}_ES_Bath{bi}", 14.96, 16.86, ya, yb, zf, orient="NS")

        # SE Corner Suite behind SE Vertical Glazed Bay (X = 11.45..22.02, Y = -48.50..-42.26)
        mg.box(f"Res_F{fl}_SE_Flr", "carpet_room", 11.45, 22.02, -48.50, -42.28, zf - 0.015, zf)
        mg.box(f"Res_F{fl}_SE_Sofa", "navy_fabric", 15.8, 16.7, -46.8, -44.4, zf + 0.14, zf + 0.44)
        mg.box(f"Res_F{fl}_SE_SofaB", "navy_fabric", 15.7, 16.0, -46.8, -44.4, zf + 0.445, zf + 0.86)
        mg.box(f"Res_F{fl}_SE_Tbl", "wood_oak", 17.2, 18.0, -46.2, -45.0, zf + 0.005, zf + 0.44)

        # West-side Semi-Suites along EastWing_South (windows at Y = -18.8, -22.4, ..., -40.4)
        es_wpiers = [-17.0, -20.6, -24.2, -27.8, -31.4, -35.0, -38.6, -42.2]
        mg.box(f"Res_F{fl}_ES_CW_W", "drywall", 12.46, 12.60, -42.20, -17.00, zf + 0.002, zh)
        for yp in es_wpiers:
            mg.box(f"Res_F{fl}_ES_PartW", "drywall", 5.42, 12.45, yp - 0.06, yp + 0.06, zf + 0.002, zh)
        for bi in range(7):
            yb, ya = es_wpiers[bi] - 0.06, es_wpiers[bi + 1] + 0.06
            add_dorm_bedroom(mg, f"Res_F{fl}_ES_W{bi}", 5.46, 10.60, ya, yb, zf, win_side="-X",
                             bed_mat="bed_gold" if bi % 2 == 0 else "bed_navy")

        # =====================================================================
        # 3. WESTWING CORRIDOR & SEMI-SUITES (X = -30.2..12.6, Y = 13.0..15.2)
        # =====================================================================
        mg.box(f"Res_F{fl}_CorrWW", "carpet_corr", -30.20, 12.60, 13.00, 15.20, zf - 0.015, zf)
        for lx in [-27.0, -21.0, -15.0, -9.0, -3.0, 3.0, 9.0]:
            mg.box(f"Res_F{fl}_CorrWWLED", "led_emit", lx - 0.60, lx + 0.60, 13.80, 14.40, zh - 0.018, zh)

        # South-side Semi-Suites along WestWing (windows at X = -22.2, -18.6, -15.0, -11.4, -7.8, -4.2, -0.6, 3.0)
        ww_spiers = [-24.0, -20.4, -16.8, -13.2, -9.6, -6.0, -2.4, 1.2, 4.8]
        mg.box(f"Res_F{fl}_WW_CW_S", "drywall", -24.00, 4.80, 12.86, 13.00, zf + 0.002, zh)
        for xp in ww_spiers:
            mg.box(f"Res_F{fl}_WW_PartS", "drywall", xp - 0.06, xp + 0.06, 5.82, 12.85, zf + 0.002, zh)
        for bi in range(8):
            xa, xb = ww_spiers[bi] + 0.06, ww_spiers[bi + 1] - 0.06
            add_dorm_bedroom(mg, f"Res_F{fl}_WW_S{bi}", xa, xb, 5.86, 11.20, zf, win_side="-Y",
                             bed_mat="bed_navy" if bi % 2 == 0 else "bed_gold")
            if bi % 2 == 0:
                add_suite_bath_core(mg, f"Res_F{fl}_WW_SBath{bi}", xa, xb, 11.24, 12.82, zf, orient="EW")

        # North-side Semi-Suites along WestWing (windows at X = -28.4, -24.6, -20.8, -17.0, -13.2, -9.4, -5.6, -1.8, 2.0)
        ww_npiers = [-30.3, -26.5, -22.7, -18.9, -15.1, -11.3, -7.5, -3.7, 0.1, 3.9]
        mg.box(f"Res_F{fl}_WW_CW_N", "drywall", -30.30, 3.90, 15.20, 15.34, zf + 0.002, zh)
        for xp in ww_npiers:
            mg.box(f"Res_F{fl}_WW_PartN", "drywall", xp - 0.06, xp + 0.06, 15.35, 22.48, zf + 0.002, zh)
        for bi in range(9):
            xa, xb = ww_npiers[bi] + 0.06, ww_npiers[bi + 1] - 0.06
            add_dorm_bedroom(mg, f"Res_F{fl}_WW_N{bi}", xa, xb, 17.10, 22.44, zf, win_side="+Y",
                             bed_mat="bed_gold" if bi % 2 == 0 else "bed_navy")


def build_native_lighting(col, root):
    """100% Native Invisible Cycles AREA Lights paired with physical luminaires across all major interiors."""
    def add_area(name, loc, sx, sy, energy, color=(1.0, 0.94, 0.86)):
        ld = bpy.data.lights.new(name + "_Data", type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        # CRITICAL: 100% invisible to camera, glossy & transmission rays!
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.parent = root
        col.objects.link(lo)

    # 1F Main Lobby, Terracotta Front Desk, Billiards & Blue-Tile Community Kitchen (G7!)
    add_area("L_F1_Lobby_Entry",  (17.2, 11.5, 3.40), 3.6, 3.6, 520)
    add_area("L_F1_Lobby_Seating",(17.2, 16.8, 3.40), 4.0, 4.0, 620)
    add_area("L_F1_Lobby_Desk",   (9.2,  17.0, 3.35), 2.8, 4.2, 480)
    add_area("L_F1_Lobby_Game",   (17.2, 29.8, 3.40), 3.8, 4.4, 580)
    add_area("L_F1_Lobby_Kitchen",(17.2, 36.6, 3.40), 4.2, 2.4, 520)
    add_area("L_F1_Mail_Laundry", (7.2,  44.0, 3.55), 3.5, 5.0, 420)

    # 1F Chick-fil-A & Jersey Mike's Retail Dining
    add_area("L_F1_CFA_DiningW",  (-25.5, 10.2, 3.55), 5.5, 4.0, 680)
    add_area("L_F1_CFA_DiningE",  (-17.5, 10.2, 3.55), 5.5, 4.0, 680)
    add_area("L_F1_CFA_Counter",  (-21.0, 15.2, 3.55), 7.5, 2.4, 620)
    add_area("L_F1_JM_DiningW",   (-7.5,  10.2, 3.55), 5.0, 4.0, 620)
    add_area("L_F1_JM_DiningE",   (0.5,   10.2, 3.55), 5.0, 4.0, 620)
    add_area("L_F1_JM_Counter",   (-3.5,  15.2, 3.55), 7.5, 2.4, 580)

    # 1F EastWing_South Commons, Study Rooms & Restrooms
    add_area("L_F1_ES_Lounge",    (17.0, -11.5, 3.55), 4.2, 4.2, 580)
    add_area("L_F1_ES_DiningS",   (16.5, -21.0, 3.55), 4.5, 5.5, 620)
    add_area("L_F1_ES_WestCom",   (9.5,  -20.5, 3.55), 3.2, 4.8, 460)
    add_area("L_F1_ES_Study1",    (18.4, -31.2, 3.55), 3.2, 3.2, 380)
    add_area("L_F1_ES_Bath",      (8.8,  -33.5, 3.55), 2.8, 4.0, 440)

    # 2F..6F Angled Glass Sky-Lounges (G9!), Glazed Sky-Bridges, Exposed Stairwell A & Elevator Lobbies (G4!)
    for fi in range(1, 6):
        zf = Z_FLOORS[fi]
        fl = fi + 1
        zc_tw = 23.10 if fi == 5 else (zf + 2.75)
        # Sky-Lounge twin drum pendant area lights + lounge fill
        for idx, dv in enumerate((2.35, 5.55)):
            p = tw_pt(4.80, dv, zc_tw)
            add_area(f"L_SkyL_F{fl}_Drum{idx}", (p.x, p.y, p.z), 1.6, 1.6, 420)
        pc = tw_pt(2.55, 3.95, zf + 3.05)
        add_area(f"L_SkyL_F{fl}_Core", (pc.x, pc.y, pc.z), 2.4, 3.2, 420)
        # Sky-bridge linear lighting
        add_area(f"L_Bridge_F{fl}", (13.1, 0.5, zf + 3.00), 2.4, 6.5, 420)
        # Exposed Stairwell A & Coral Elevator Lobby (makes courtyard dusk/day glass glow warmly!)
        add_area(f"L_StairA_F{fl}", (6.7, -7.3, zf + 3.15), 2.4, 3.2, 420)
        add_area(f"L_ElevL_F{fl}",  (9.4, -7.4, zf + 2.95), 1.4, 3.6, 360)
        # Corridors
        add_area(f"L_CorrEN_F{fl}", (13.7, 28.0, zf + 3.05), 1.6, 12.0, 440)
        add_area(f"L_CorrES_F{fl}", (13.7, -24.0, zf + 3.05), 1.6, 12.0, 440)
        add_area(f"L_CorrWW_F{fl}", (-12.0, 14.1, zf + 3.05), 12.0, 1.6, 440)

    # 1F Stairwell A base light + Showcase Semi-Suite Bedrooms, Shared Bathrooms & Corner Suites (2F, 4F, 6F!)
    add_area("L_StairA_F1", (6.7, -7.3, 3.45), 2.4, 3.2, 420)
    for fl, zf in [(2, 4.20), (4, 11.40), (6, 18.60)]:
        # EastWing_North showcase bedrooms + shared bath + NE corner suite
        add_area(f"L_Room_F{fl}_EN0", (19.5, 16.0, zf + 3.05), 2.4, 2.2, 260)
        add_area(f"L_Room_F{fl}_EN1", (19.5, 19.6, zf + 3.05), 2.4, 2.2, 260)
        add_area(f"L_Bath_F{fl}_EN0", (15.9, 16.0, zf + 3.05), 1.4, 2.2, 240)
        add_area(f"L_Suite_F{fl}_NE", (18.4, 45.8, zf + 3.05), 3.4, 3.4, 380)
        # EastWing_South showcase bedroom + shared bath + SE corner suite
        add_area(f"L_Room_F{fl}_ES0", (19.5, -8.0, zf + 3.05), 2.4, 2.2, 260)
        add_area(f"L_Bath_F{fl}_ES0", (15.9, -8.0, zf + 3.05), 1.4, 2.2, 240)
        add_area(f"L_Suite_F{fl}_SE", (17.5, -45.5, zf + 3.05), 3.4, 3.4, 380)
        # WestWing showcase bedroom + shared bath
        add_area(f"L_Room_F{fl}_WWS", (-18.6, 8.6, zf + 3.05), 2.2, 2.6, 260)
        add_area(f"L_Bath_F{fl}_WWS", (-18.6, 12.0, zf + 3.05), 2.2, 1.2, 220)


def main():
    scene, col, root = reset_scene()
    build_materials()
    mg = MeshGroup(col, root)

    # 1. Structural slabs & white TPO roofs
    build_slabs_and_roofs(mg)
    # 2. True punched brick walls, vertical glazed corner/end bays, 1F storefronts, canopies & limestone trim
    build_exterior_walls(mg)
    # 3. Open 1F breezeway, 5-story glazed skybridge & angled 6-story glass sky-lounge tower
    build_skybridge_and_angled_tower(mg)
    # 4. 3 open-top screened rooftop mechanical wells with twin AHUs & ductwork
    build_rooftop_hvac_wells(mg)
    # 5. Grounded site apron, brick breezeway plaza, monument sign, lamp posts, bike racks & outdoor café
    build_site_apron_and_signage(mg)
    # 6. Complete Ground Floor 1F interiors (Lobby G7, Chick-fil-A, Jersey Mike's, South Commons & Restrooms)
    build_floor1_interiors(mg)
    # 7. Four full 6-story code-compliant convex switchback stairwells (including exposed courtyard Stairwell A!)
    build_switchback_stairwell(mg, "A_Exposed", 4.95, 8.35, -9.90, -4.85, enclose_sides=())
    build_switchback_stairwell(mg, "B_North",  10.85, 14.85, 44.85, 48.65, enclose_sides=("W", "E"))
    build_switchback_stairwell(mg, "C_West",  -34.55, -30.55, 11.20, 15.20, enclose_sides=("E",))
    build_switchback_stairwell(mg, "D_SW",      5.65,  9.65, -46.10, -42.30, enclose_sides=("E",))
    # 8. Upper Floors 2F..6F: 5 Angled Sky-Lounges (G9), 5 Sky-Bridges, Corridors, Semi-Suites & Corner Suites
    build_sky_lounges_and_bridges(mg)
    build_residential_floors_2_to_6(mg)

    objs = mg.flush()
    build_native_lighting(col, root)

    # Clean save (remove stale .blend1 backup if present)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(ASSET_REL))
    b1 = os.path.abspath(ASSET_REL + "1")
    if os.path.exists(b1):
        os.remove(b1)

    total_v = sum(len(o.data.vertices) for o in objs)
    total_f = sum(len(o.data.polygons) for o in objs)
    n_lights = sum(1 for o in col.objects if o.type == 'LIGHT')
    print(f"SAVED {ASSET_REL}: {len(objs)} meshes ({total_v:,} verts, {total_f:,} faces), {n_lights} invisible native lights, {len(bpy.data.materials)} materials, {len(bpy.data.images)} packed images")


if __name__ == "__main__":
    main()
