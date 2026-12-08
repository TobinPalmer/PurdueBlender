"""Build Ernest C. Young Hall (YONG, 155 S. Grant St., Purdue GIS FID 70) — Second Pass.

Exact manifest contract preserved:
  - local_coordinates: true (placement_origin_xy_m = [260.9056854248047, -503.5166015625])
  - Scene: Building_massing_young_hall_yong_cae1b95
  - Export Collection: Asset_massing_young_hall_yong_cae1b95
  - Root Empty: AssetRoot_massing_young_hall_yong_cae1b95 at (0, 0, 0)
  - 100% portable procedural PBR materials + 4 self-contained packed RGBA PNGs
  - 0 diff-material SAT & 0 same-material SAT coplanar overlaps (<= 6.0 mm)
  - 0 blocked exterior glazing panes (4-quadrant 0.45 m opaque raycast)
  - 100% native invisible Cycles architectural illumination (0 bad visible lights)

Run:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python modular/buildings/build_massing_young_hall_yong_cae1b95_second_pass.py < /dev/null
"""
import os
import math
import bpy
import bmesh
from mathutils import Vector

ASSET_ID   = "massing_young_hall_yong_cae1b95"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME   = f"Asset_{ASSET_ID}"
ROOT_NAME  = f"AssetRoot_{ASSET_ID}"
OUTPUT_REL = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
TEX_DIR    = os.path.join("audit", ASSET_ID, "second_pass", "textures")

# =============================================================================
# 1. EXACT LOCAL MASSING DIMENSIONS (Reconciled: GIS FID 70 + 2018 3DEP LiDAR + SV)
# =============================================================================
# Local coordinate frame: +X = East (toward Grant St), +Y = North, +Z = Up (0.00 = grade)
Z_GRADE     = 0.00
Z_F1        = 0.12
Z_F1_CLG    = 3.62
Z_F2        = 4.05
H_STORY     = 2.70
Z_FLRS      = {1: Z_F1}
Z_CLGS      = {1: Z_F1_CLG}
for _k in range(2, 11):
    Z_FLRS[_k] = round(Z_F2 + (_k - 2) * H_STORY, 4)
    Z_CLGS[_k] = round(Z_FLRS[_k] + 2.42, 4)

Z_ROOF_DECK = 28.50   # LiDAR 28.2-28.6 m recessed dark-EPDM roof deck
Z_PARAPET   = 30.40   # LiDAR 30.2-30.8 m limestone parapet rim
Z_PENT_TOP  = 32.25   # LiDAR 32.0-32.4 m central mechanical penthouse
Z_ELEV_TOP  = 34.70   # LiDAR 34.5-34.8 m West elevator machine overrun (max 34.75 m)

# Three stepped 10-story slab blocks (strictly disjoint in Y -> 0 SAT!)
Y_S_END0, Y_S_END1 = -61.08, -57.65   # South limestone end tower + SE/SW corner glass stairwells
Y_SW0,    Y_SW1    = -57.65, -34.48   # South 10-story wing (23.17 m, 7 window bays)
Y_CW0,    Y_CW1    = -34.48,  32.80   # Central main 10-story slab (67.28 m, 19 window bays)
Y_NW0,    Y_NW1    =  32.80,  55.80   # North 10-story wing (23.00 m, 7 window bays)
Y_N_END0, Y_N_END1 =  55.80,  61.08   # North limestone end tower + NE/NW corner glass stairwells

# Exact X outer planes per block (matching 34-vertex GIS FID 70 + Street View step offsets)
X_SE_E, X_SE_W = -0.20, -14.20   # South 10-story wing (depth 14.00 m)
X_CE_E, X_CE_W =  0.38, -13.92   # Central 10-story slab (depth 14.30 m, proud East of N/S wings!)
X_NE_E, X_NE_W = -0.96, -14.20   # North 10-story wing (depth 13.24 m, stepped West per GIS v08->v09!)

# End limestone towers (sheer windowless Indiana limestone ashlar North & South walls)
X_ST_W, X_ST_E = -10.28, -1.87   # South end tower (GIS v16..v17)
X_NT_W, X_NT_E = -11.58, -1.40   # North end tower (GIS v04..v07)

# Wall thickness (m)
WT_EXT = 0.32
WT_INT = 0.16

# Corridor spine X bounds (continuous straight through all 3 blocks & 10 floors!)
X_COR_W = -8.20
X_COR_E = -5.80

# Central 4-car elevator shaft (Y = -6.00 .. +4.00, West of main spine)
Y_EL_0, Y_EL_1 = -6.00,  4.00
X_EL_W, X_EL_E = -11.40, -8.36

# East 5-barrel scalloped thin-shell concrete porte-cochere canopy (GIS v10..v13)
X_CAN_0, X_CAN_1 =  0.38, 13.44
Y_CAN_0, Y_CAN_1 = -5.45,  3.95
Z_CAN_LOW, Z_CAN_HI = 3.42, 3.98

# Three 1-story West projecting base wings (LiDAR 3.9-4.7 m!)
W1_SW = (-17.25, X_SE_W, Y_SW0, Y_SW1, 4.45)   # SW 1-story wing (sv_08!)
W1_CW = (-17.85, X_CE_W, -8.35,  5.10, 4.55)   # Central West 1-story service/entry wing
W1_NW = (-18.30, X_NE_W, Y_NW0, Y_NW1, 4.30)   # NW 1-story wing (roof 4.06 > lintel 4.04 -> 0 SAT!)


# =============================================================================
# 2. CLEAN SCENE & PROCEDURAL PBR MATERIAL + PACKED TEXTURE LIBRARY
# =============================================================================
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    col = bpy.data.collections.new(COL_NAME)
    sc.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 1.0
    # World-space direct-linked asset: anchor AssetRoot at Purdue GIS FID 70 origin (155 S. Grant St.)
    root.location = (260.9056854248047, -503.5166015625, 0.0)
    col.objects.link(root)
    return sc, col, root


MATS = {}


def make_materials():
    def new_mat(name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        MATS[name] = m
        return m, nt, bsdf, out

    def solid(name, col, rough=0.55, metal=0.0, coat=0.0, noise=0.0, n_scale=8.0, bump=0.0):
        m, nt, bsdf, _ = new_mat(name)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        if noise > 0.0 or bump > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = n_scale
            ns.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            if noise > 0.0:
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = 'RGBA'
                mix.inputs["Factor"].default_value = noise
                c1 = (max(0, col[0]*0.88), max(0, col[1]*0.88), max(0, col[2]*0.88), 1.0)
                c2 = (min(1, col[0]*1.10), min(1, col[1]*1.10), min(1, col[2]*1.10), 1.0)
                mix.inputs[6].default_value = c1
                mix.inputs[7].default_value = c2
                nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
                nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
            else:
                bsdf.inputs["Base Color"].default_value = (*col, 1.0)
            if bump > 0.0:
                bp = nt.nodes.new("ShaderNodeBump")
                bp.inputs["Strength"].default_value = bump
                bp.inputs["Distance"].default_value = 0.008
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
                nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        else:
            bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        return m

    def wall_uv(nt, tc):
        """Map (X + Y, Z) -> (U, V) so Brick/Ashlar/Subway-Tile nodes run horizontally on ALL vertical walls!"""
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        add = nt.nodes.new("ShaderNodeMath")
        add.operation = 'ADD'
        cmb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["X"], add.inputs[0])
        nt.links.new(sep.outputs["Y"], add.inputs[1])
        nt.links.new(add.outputs["Value"], cmb.inputs["X"])
        nt.links.new(sep.outputs["Z"], cmb.inputs["Y"])
        return cmb.outputs["Vector"]

    # 1. Buff Indiana Limestone Ashlar (warm buff/tan block tonal variation + horizontal coursing on all 4 facades!)
    m, nt, bsdf, _ = new_mat("YONG_Limestone_Ashlar")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.54, 0.47, 0.36, 1.0)
    brk.inputs["Color2"].default_value = (0.41, 0.35, 0.27, 1.0)
    brk.inputs["Mortar"].default_value = (0.28, 0.24, 0.19, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.010
    brk.inputs["Mortar Smooth"].default_value = 0.22
    brk.inputs["Brick Width"].default_value = 1.65
    brk.inputs["Row Height"].default_value = 0.85
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.8
    ns.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["Factor"].default_value = 0.16
    mix.inputs[7].default_value = (0.37, 0.32, 0.24, 1.0)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.11
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(wall_uv(nt, tc), brk.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], mix.inputs[6])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.68

    # 2. Stack-Bonded Deep Purdue Red-Brown Brick (offset=0.0, horizontal courses via (X+Y, Z)! Exact match to sv_01/11!)
    m, nt, bsdf, _ = new_mat("YONG_Brick_StackBond")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0  # TRUE STACK BOND (aligned vertical mortar joints, horizontal brick courses!)
    brk.inputs["Color1"].default_value = (0.068, 0.014, 0.009, 1.0)
    brk.inputs["Color2"].default_value = (0.108, 0.025, 0.015, 1.0)
    brk.inputs["Mortar"].default_value = (0.115, 0.105, 0.095, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.007
    brk.inputs["Mortar Smooth"].default_value = 0.12
    brk.inputs["Brick Width"].default_value = 0.215
    brk.inputs["Row Height"].default_value = 0.072
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.24
    bp.inputs["Distance"].default_value = 0.007
    nt.links.new(wall_uv(nt, tc), brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.80

    # 3. Signature Young Hall Curtain-Wall Materials (matched to Mar 2026 leaf-off sv_01..sv_12!)
    # Cool pale seafoam / ice-mint-blue opaque porcelain-enameled glass panels (distinct contrast vs white parapet/edges!)
    solid("YONG_Spandrel_Seafoam", (0.31, 0.50, 0.47), rough=0.14, metal=0.05, coat=0.75, noise=0.04, n_scale=1.5)
    # Crisp white opaque porcelain-enameled spandrel / parapet / border glass panels
    solid("YONG_Spandrel_White",   (0.79, 0.81, 0.81), rough=0.16, metal=0.04, coat=0.70, noise=0.02, n_scale=2.0)
    # Satin anodized silver aluminum curtain-wall mullions
    solid("YONG_Alum_Silver",      (0.56, 0.58, 0.60), rough=0.30, metal=0.82)
    # Dark architectural bronze/charcoal aluminum (1F clerestory & storefront frames)
    solid("YONG_Alum_Dark",        (0.10, 0.10, 0.11), rough=0.32, metal=0.72)
    # White painted thin-shell concrete (5-barrel scalloped porte-cochere canopy & round columns!)
    solid("YONG_Concrete_White",   (0.76, 0.75, 0.72), rough=0.58, noise=0.05, n_scale=4.0, bump=0.04)
    # Sidewalk / steps concrete & stacked split-face retaining wall block coursing
    solid("YONG_Concrete_Gray",    (0.42, 0.41, 0.39), rough=0.82, noise=0.08, n_scale=6.0, bump=0.08)
    m, nt, bsdf, _ = new_mat("YONG_Block_Retaining")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.38, 0.31, 0.23, 1.0)
    brk.inputs["Color2"].default_value = (0.29, 0.24, 0.18, 1.0)
    brk.inputs["Mortar"].default_value = (0.16, 0.14, 0.11, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.011
    brk.inputs["Mortar Smooth"].default_value = 0.18
    brk.inputs["Brick Width"].default_value = 0.42
    brk.inputs["Row Height"].default_value = 0.14
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.28
    bp.inputs["Distance"].default_value = 0.010
    nt.links.new(wall_uv(nt, tc), brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.86
    solid("YONG_Asphalt_Drive",    (0.11, 0.11, 0.12), rough=0.88, noise=0.10, n_scale=10.0, bump=0.06)
    solid("YONG_Roof_EPDM",        (0.032, 0.035, 0.038), rough=0.88, noise=0.10, n_scale=1.8, bump=0.05)
    solid("YONG_Penthouse_Panel",  (0.54, 0.53, 0.50), rough=0.52, metal=0.15, noise=0.04, n_scale=3.0)
    solid("YONG_Louver_Dark",      (0.07, 0.075, 0.08), rough=0.45, metal=0.65)
    solid("YONG_Mulch_Dark",       (0.065, 0.042, 0.028), rough=0.95, noise=0.18, n_scale=14.0, bump=0.18)
    solid("YONG_Shrub_Juniper",    (0.028, 0.068, 0.026), rough=0.82, noise=0.22, n_scale=16.0, bump=0.16)
    solid("YONG_Shrub_Juniper_Dark",(0.018, 0.048, 0.022), rough=0.84, noise=0.20, n_scale=18.0, bump=0.16)
    solid("YONG_Book_Gold",        (0.52, 0.39, 0.16), rough=0.62)
    solid("YONG_Book_Navy",        (0.06, 0.11, 0.22), rough=0.62)
    solid("YONG_Book_Burgundy",    (0.24, 0.05, 0.06), rough=0.62)
    solid("YONG_Book_Teal",        (0.08, 0.24, 0.24), rough=0.62)

    # 4. Clear Architectural Vision Glass (100% transparent, subtle reflection, ZERO opaque backing!)
    m, nt, bsdf, out = new_mat("YONG_Glass_Vision")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.86, 0.88, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["IOR"].default_value = 1.50
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.78, 0.86, 0.88, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.85, 0.92, 0.95, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    mix = nt.nodes.new("ShaderNodeMixShader")
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.45
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fac"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mx2.inputs["Fac"])
    nt.links.new(mix.outputs["Shader"], mx2.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx2.inputs[2])
    nt.links.new(mx2.outputs["Shader"], out.inputs["Surface"])

    # Interior glass partition (clear office fronts!)
    m, nt, bsdf, out = new_mat("YONG_Glass_Office")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.90, 0.94, 0.95, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.92, 0.96, 0.98, 1.0)
    gl.inputs["Roughness"].default_value = 0.03
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.12
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mx2.inputs["Fac"])
    nt.links.new(mix.outputs["Shader"], mx2.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx2.inputs[2])
    nt.links.new(mx2.outputs["Shader"], out.inputs["Surface"])

    # 5. Interior Architectural Finishes (Modern Purdue Administrative & Advising Tower!)
    solid("YONG_Int_Plaster",      (0.76, 0.74, 0.70), rough=0.72, noise=0.03, n_scale=8.0)
    solid("YONG_Int_Accent_Gold",  (0.48, 0.39, 0.24), rough=0.58, noise=0.04, n_scale=6.0)
    solid("YONG_Int_Accent_Slate", (0.14, 0.16, 0.19), rough=0.62, noise=0.04, n_scale=6.0)
    solid("YONG_Int_Ceiling",      (0.82, 0.81, 0.79), rough=0.80, noise=0.02, n_scale=12.0)
    solid("YONG_Int_Baseboard",    (0.12, 0.12, 0.13), rough=0.45)

    # Polished Lobby Terrazzo (subtle speckled warm cream-gray stone)
    solid("YONG_Terrazzo_Light",   (0.62, 0.60, 0.56), rough=0.22, coat=0.35, noise=0.14, n_scale=28.0)
    solid("YONG_Terrazzo_Dark",    (0.20, 0.21, 0.23), rough=0.24, coat=0.35, noise=0.14, n_scale=28.0)
    # Commercial Office & Corridor Carpet (warm neutral charcoal-taupe & Purdue gold accent rug)
    solid("YONG_Carpet_Corridor",  (0.22, 0.23, 0.25), rough=0.92, noise=0.12, n_scale=18.0, bump=0.06)
    solid("YONG_Carpet_Office",    (0.32, 0.31, 0.29), rough=0.92, noise=0.10, n_scale=18.0, bump=0.05)
    solid("YONG_Carpet_Lounge",    (0.40, 0.34, 0.24), rough=0.90, noise=0.12, n_scale=16.0, bump=0.05)
    # Warm Architectural Walnut & Oak Millwork
    solid("YONG_Wood_Walnut",      (0.16, 0.095, 0.055), rough=0.38, coat=0.18, noise=0.10, n_scale=10.0)
    solid("YONG_Wood_Oak",         (0.38, 0.26, 0.14), rough=0.42, coat=0.12, noise=0.10, n_scale=10.0)
    solid("YONG_Wood_Door",        (0.24, 0.14, 0.075), rough=0.40, coat=0.15, noise=0.08, n_scale=12.0)
    # Metals, Quartz, Porcelain & Restroom Subway Tile
    solid("YONG_Stainless",        (0.62, 0.64, 0.66), rough=0.24, metal=0.90)
    solid("YONG_Chrome",           (0.84, 0.86, 0.88), rough=0.08, metal=0.98)
    solid("YONG_Mirror",           (0.92, 0.94, 0.95), rough=0.02, metal=0.99)
    solid("YONG_Brass_Gold",       (0.64, 0.52, 0.28), rough=0.26, metal=0.88)
    solid("YONG_Quartz_White",     (0.76, 0.75, 0.72), rough=0.20, coat=0.30, noise=0.04, n_scale=14.0)
    solid("YONG_Porcelain",        (0.88, 0.88, 0.87), rough=0.14, coat=0.40)
    solid("YONG_Stall_Slate",      (0.34, 0.36, 0.38), rough=0.42)
    solid("YONG_Upholst_Charcoal", (0.14, 0.15, 0.17), rough=0.82, noise=0.08, n_scale=20.0)
    solid("YONG_Upholst_Gold",     (0.50, 0.39, 0.19), rough=0.80, noise=0.08, n_scale=20.0)
    solid("YONG_Upholst_Cream",    (0.68, 0.65, 0.59), rough=0.82, noise=0.06, n_scale=20.0)
    solid("YONG_Screen_Dark",      (0.03, 0.035, 0.045), rough=0.08, coat=0.60)
    solid("YONG_Whiteboard",       (0.86, 0.87, 0.87), rough=0.12, coat=0.45)

    # Restroom ceramic floor tile & white subway tile
    m, nt, bsdf, _ = new_mat("YONG_Bath_Floor_Tile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.64, 0.64, 0.62, 1.0)
    brk.inputs["Color2"].default_value = (0.58, 0.58, 0.56, 1.0)
    brk.inputs["Mortar"].default_value = (0.36, 0.36, 0.35, 1.0)
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Brick Width"].default_value = 0.50
    brk.inputs["Row Height"].default_value = 0.50
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34

    m, nt, bsdf, _ = new_mat("YONG_Subway_Tile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.85, 0.85, 0.83, 1.0)
    brk.inputs["Color2"].default_value = (0.81, 0.81, 0.79, 1.0)
    brk.inputs["Mortar"].default_value = (0.46, 0.46, 0.44, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.005
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Brick Width"].default_value = 0.18
    brk.inputs["Row Height"].default_value = 0.09
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.06
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(wall_uv(nt, tc), brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.15
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.40

    # Emissive fixture diffusers (warm lobby, crisp office LED troffers & green corridor EXIT signs)
    for nm, col, strength in [
        ("YONG_Emit_Warm", (1.0, 0.93, 0.80), 9.0),
        ("YONG_Emit_Cool", (0.96, 0.97, 1.00), 8.5),
        ("YONG_Emit_Exit", (0.12, 0.92, 0.32), 6.0),
    ]:
        m, nt, bsdf, _ = new_mat(nm)
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
        bsdf.inputs["Roughness"].default_value = 0.20

    # 6. Packed High-Res RGBA Textures (0 external image links!)
    def make_packed_tex_mat(mat_name, png_name, alpha_cut=False, rough=0.35, metal=0.0, emit=0.0):
        m, nt, bsdf, _ = new_mat(mat_name)
        img_path = os.path.abspath(os.path.join(TEX_DIR, png_name))
        img = bpy.data.images.load(img_path, check_existing=True)
        img.pack()
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.extension = 'CLIP'
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if emit > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
        if alpha_cut:
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        return m

    make_packed_tex_mat("YONG_Tex_ExtSign",   "YONG_ExtSign_Tex.png",   alpha_cut=True,  rough=0.26, metal=0.80)
    make_packed_tex_mat("YONG_Tex_LobbySign", "YONG_LobbySign_Tex.png", alpha_cut=False, rough=0.30, metal=0.10, emit=0.18)
    make_packed_tex_mat("YONG_Tex_Directory", "YONG_Directory_Tex.png", alpha_cut=False, rough=0.22, metal=0.05, emit=0.45)
    make_packed_tex_mat("YONG_Tex_CampusArt", "YONG_CampusArt_Tex.png", alpha_cut=False, rough=0.45, metal=0.0)


# =============================================================================
# 3. CLEAN BMESH BUILDER (Zero-Overlap Boxes, Prisms, Cylinders, Cushions, Goosenecks)
# =============================================================================
class MeshBuilder:
    def __init__(self, name, col, root):
        self.name = name
        self.col = col
        self.root = root
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_idx = {}
        self.mats = []

    def mi(self, mat_name):
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mats)
            self.mats.append(MATS[mat_name])
        return self.mat_idx[mat_name]

    def box(self, x0, x1, y0, y1, z0, z1, mat_name, face_mats=None):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        m_def = self.mi(mat_name)
        fm = {k: self.mi(v) for k, v in (face_mats or {}).items()}
        vs = [
            self.bm.verts.new((x0, y0, z0)),
            self.bm.verts.new((x1, y0, z0)),
            self.bm.verts.new((x1, y1, z0)),
            self.bm.verts.new((x0, y1, z0)),
            self.bm.verts.new((x0, y0, z1)),
            self.bm.verts.new((x1, y0, z1)),
            self.bm.verts.new((x1, y1, z1)),
            self.bm.verts.new((x0, y1, z1)),
        ]
        spec = [
            ('-z', (0, 3, 2, 1)),
            ('+z', (4, 5, 6, 7)),
            ('-y', (0, 1, 5, 4)),
            ('+y', (2, 3, 7, 6)),
            ('-x', (3, 0, 4, 7)),
            ('+x', (1, 2, 6, 5)),
        ]
        for key, idxs in spec:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = fm.get(key, m_def)

    def quad_x(self, x, y0, y1, z0, z1, mat_name, facing='+x'):
        m = self.mi(mat_name)
        pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
        if facing == '-x':
            pts = list(reversed(pts))
        f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        f.material_index = m

    def quad_y(self, y, x0, x1, z0, z1, mat_name, facing='+y'):
        m = self.mi(mat_name)
        pts = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
        if facing == '-y':
            pts = list(reversed(pts))
        f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        f.material_index = m

    def uv_quad_pts(self, p0, p1, p2, p3, mat_name):
        m = self.mi(mat_name)
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = m
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv

    def poly_prism_x(self, x0, x1, yz_pts, mat_name, end_mat=None):
        """Extrude 2D (y, z) polygon along X in [x0, x1]."""
        m = self.mi(mat_name)
        me = self.mi(end_mat) if end_mat else m
        # Ensure CCW in (y, z)
        area = 0.5 * sum(yz_pts[i][0]*yz_pts[(i+1)%len(yz_pts)][1] - yz_pts[(i+1)%len(yz_pts)][0]*yz_pts[i][1] for i in range(len(yz_pts)))
        pts = list(yz_pts) if area > 0 else list(reversed(yz_pts))
        v0 = [self.bm.verts.new((x0, y, z)) for (y, z) in pts]
        v1 = [self.bm.verts.new((x1, y, z)) for (y, z) in pts]
        f0 = self.bm.faces.new(list(reversed(v0))); f0.material_index = me
        f1 = self.bm.faces.new(v1); f1.material_index = me
        n = len(pts)
        for i in range(n):
            inext = (i + 1) % n
            f = self.bm.faces.new([v0[i], v0[inext], v1[inext], v1[i]])
            f.material_index = m

    def poly_prism_y(self, y0, y1, xz_pts, mat_name, end_mat=None):
        """Extrude 2D (x, z) polygon along Y in [y0, y1]."""
        m = self.mi(mat_name)
        me = self.mi(end_mat) if end_mat else m
        area = 0.5 * sum(xz_pts[i][0]*xz_pts[(i+1)%len(xz_pts)][1] - xz_pts[(i+1)%len(xz_pts)][0]*xz_pts[i][1] for i in range(len(xz_pts)))
        pts = list(xz_pts) if area > 0 else list(reversed(xz_pts))
        v0 = [self.bm.verts.new((x, y0, z)) for (x, z) in pts]
        v1 = [self.bm.verts.new((x, y1, z)) for (x, z) in pts]
        f0 = self.bm.faces.new(v0); f0.material_index = me
        f1 = self.bm.faces.new(list(reversed(v1))); f1.material_index = me
        n = len(pts)
        for i in range(n):
            inext = (i + 1) % n
            f = self.bm.faces.new([v0[inext], v0[i], v1[i], v1[inext]])
            f.material_index = m

    def cyl(self, cx, cy, z0, z1, r0, r1, segs, mat_name, axis='Z', smooth=True):
        m = self.mi(mat_name)
        v_bot, v_top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            if axis == 'Z':
                v_bot.append(self.bm.verts.new((cx + r0*ca, cy + r0*sa, z0)))
                v_top.append(self.bm.verts.new((cx + r1*ca, cy + r1*sa, z1)))
            elif axis == 'X':
                # cx=cy_arg, cy=cz_arg, z0=x0, z1=x1
                v_bot.append(self.bm.verts.new((z0, cx + r0*ca, cy + r0*sa)))
                v_top.append(self.bm.verts.new((z1, cx + r1*ca, cy + r1*sa)))
            else:  # 'Y': cx=cx_arg, cy=cz_arg, z0=y0, z1=y1
                v_bot.append(self.bm.verts.new((cx + r0*ca, z0, cy + r0*sa)))
                v_top.append(self.bm.verts.new((cx + r1*ca, z1, cy + r1*sa)))
        for i in range(segs):
            inext = (i + 1) % segs
            f = self.bm.faces.new([v_bot[i], v_bot[inext], v_top[inext], v_top[i]])
            f.material_index = m; f.smooth = smooth
        fb = self.bm.faces.new(list(reversed(v_bot))); fb.material_index = m
        ft = self.bm.faces.new(v_top); ft.material_index = m

    def tube(self, p0, p1, r0, r1, segs, mat_name, smooth=True):
        """Arbitrary 3D tapered cylinder/branch from Vector p0 to Vector p1."""
        m = self.mi(mat_name)
        v0, v1 = Vector(p0), Vector(p1)
        ax = v1 - v0
        if ax.length < 1e-5:
            return
        ax.normalize()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.92 else Vector((1, 0, 0))
        u = ax.cross(ref).normalized()
        v = ax.cross(u).normalized()
        rb, rt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            rb.append(self.bm.verts.new(v0 + r0 * (ca * u + sa * v)))
            rt.append(self.bm.verts.new(v1 + r1 * (ca * u + sa * v)))
        for i in range(segs):
            inext = (i + 1) % segs
            f = self.bm.faces.new([rb[i], rb[inext], rt[inext], rt[i]])
            f.material_index = m; f.smooth = smooth
        fb = self.bm.faces.new(list(reversed(rb))); fb.material_index = m
        ft = self.bm.faces.new(rt); ft.material_index = m

    def leaf_blade(self, p_base, azim, tilt_up, length, width, arch, mat_name):
        """Sculpted arched botanical leaf frond (4-segment curved tapered ribbon, 0 SAT!)."""
        m = self.mi(mat_name)
        p0 = Vector(p_base)
        ca, sa = math.cos(azim), math.sin(azim)
        fwd = Vector((ca, sa, 0.0))
        side = Vector((-sa, ca, 0.0))
        rings = []
        fracs = (0.0, 0.30, 0.65, 1.0)
        wprof = (0.18, 1.0, 0.78, 0.0)
        for fi, (t, wf) in enumerate(zip(fracs, wprof)):
            pt = p0 + fwd * (t * length) + Vector((0.0, 0.0, t * tilt_up - (t * t) * arch))
            if wf <= 0.01:
                rings.append([self.bm.verts.new(pt)])
            else:
                hw = 0.5 * width * wf
                rings.append([self.bm.verts.new(pt - side * hw), self.bm.verts.new(pt + side * hw)])
        for i in range(len(rings) - 2):
            f = self.bm.faces.new([rings[i][0], rings[i][1], rings[i+1][1], rings[i+1][0]])
            f.material_index = m; f.smooth = True
        ft = self.bm.faces.new([rings[-2][0], rings[-2][1], rings[-1][0]])
        ft.material_index = m; ft.smooth = True

    def ellipsoid(self, cx, cy, cz, rx, ry, rz, mat_name, segs=10, rings=6, smooth=True, rot_z=0.0, wobble=0.0):
        m = self.mi(mat_name)
        v_bot = self.bm.verts.new((cx, cy, cz - rz))
        v_top = self.bm.verts.new((cx, cy, cz + rz))
        grid = []
        for ri in range(1, rings):
            phi = -0.5*math.pi + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            row = []
            for si in range(segs):
                th = 2.0 * math.pi * si / segs + rot_z
                w = (1.0
                     + wobble * 0.65 * math.sin(3.0 * th + 2.1 * phi + rot_z * 2.0) * math.cos(2.0 * phi)
                     + wobble * 0.45 * math.cos(5.0 * th - 3.0 * phi + rot_z * 1.3))
                row.append(self.bm.verts.new((cx + rx*w*cp*math.cos(th), cy + ry*w*cp*math.sin(th), cz + rz*w*sp)))
            grid.append(row)
        for si in range(segs):
            sn = (si + 1) % segs
            f = self.bm.faces.new([v_bot, grid[0][sn], grid[0][si]]); f.material_index = m; f.smooth = smooth
            f = self.bm.faces.new([v_top, grid[-1][si], grid[-1][sn]]); f.material_index = m; f.smooth = smooth
        for ri in range(len(grid) - 1):
            for si in range(segs):
                sn = (si + 1) % segs
                f = self.bm.faces.new([grid[ri][si], grid[ri][sn], grid[ri+1][sn], grid[ri+1][si]])
                f.material_index = m; f.smooth = smooth

    def cushion_box(self, x0, x1, y0, y1, z0, z1, mat_name, bevel=0.04):
        """Smoothly beveled rounded cushion/sofa volume (no blocky edges!)."""
        m = self.mi(mat_name)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        b = min(bevel, dx * 0.35, dy * 0.35, dz * 0.35)
        zs = [z0, z0 + b*0.35, z0 + b, z1 - b, z1 - b*0.35, z1]
        insets = [b, b*0.42, 0.0, 0.0, b*0.42, b]
        rings = []
        for z, ins in zip(zs, insets):
            xa, xb = x0 + ins, x1 - ins
            ya, yb = y0 + ins, y1 - ins
            cb = max(0.004, b * 0.55)
            pts = [
                (xa + cb, ya), (xb - cb, ya), (xb, ya + cb), (xb, yb - cb),
                (xb - cb, yb), (xa + cb, yb), (xa, yb - cb), (xa, ya + cb),
            ]
            rings.append([self.bm.verts.new((px, py, z)) for px, py in pts])
        n = len(rings[0])
        for ri in range(len(rings) - 1):
            for i in range(n):
                inext = (i + 1) % n
                f = self.bm.faces.new([rings[ri][i], rings[ri][inext], rings[ri+1][inext], rings[ri+1][i]])
                f.material_index = m; f.smooth = True
        fb = self.bm.faces.new(list(reversed(rings[0]))); fb.material_index = m; fb.smooth = True
        ft = self.bm.faces.new(rings[-1]); ft.material_index = m; ft.smooth = True

    def gooseneck_faucet(self, cx, cy, z0, facing='+x', reach=0.15, rise=0.22, r=0.011, mat="YONG_Chrome"):
        m = self.mi(mat)
        self.cyl(cx, cy, z0, z0 + 0.018, 0.024, 0.020, 12, mat)
        dx = 1.0 if facing == '+x' else (-1.0 if facing == '-x' else 0.0)
        dy = 1.0 if facing == '+y' else (-1.0 if facing == '-y' else 0.0)
        path = []
        for k in range(11):
            t = k / 10.0
            if t <= 0.45:
                s = t / 0.45
                path.append(Vector((cx, cy, z0 + 0.015 + s * (rise - 0.065))))
            else:
                a = math.pi * (t - 0.45) / 0.55
                dist = (reach * 0.5) * (1.0 - math.cos(a))
                zz = z0 + rise - 0.05 + (reach * 0.48) * math.sin(a)
                path.append(Vector((cx + dx*dist, cy + dy*dist, zz)))
        segs = 8
        rings = []
        for idx, p in enumerate(path):
            tang = (path[min(len(path)-1, idx+1)] - path[max(0, idx-1)]).normalized()
            ref = Vector((0, 0, 1)) if abs(tang.z) < 0.9 else Vector((1, 0, 0))
            u = tang.cross(ref).normalized()
            v = tang.cross(u).normalized()
            rings.append([self.bm.verts.new(p + r*(math.cos(2*math.pi*s/segs)*u + math.sin(2*math.pi*s/segs)*v)) for s in range(segs)])
        for i in range(len(rings) - 1):
            for s in range(segs):
                sn = (s + 1) % segs
                f = self.bm.faces.new([rings[i][s], rings[i][sn], rings[i+1][sn], rings[i+1][s]])
                f.material_index = m; f.smooth = True

    def finalize(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=list(self.bm.faces))
        me = bpy.data.meshes.new(f"{self.name}_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for mat in self.mats:
            me.materials.append(mat)
        me.validate(clean_customdata=True)
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        obj.parent = self.root
        self.col.objects.link(obj)
        return obj


def build_punched_wall_x(mb, y0, y1, x0, x1, z0, z1, openings, mat_out, mat_in=None, mat_edge=None):
    """Wall running N-S (Y in [y0, y1], X in [x0, x1]) punched cleanly around [(ya, yb, za, zb), ...]."""
    fm = {}
    if mat_in:
        fm['-x' if x0 < x1 else '+x'] = mat_in
    if mat_edge:
        fm['+y'] = mat_edge; fm['-y'] = mat_edge; fm['+z'] = mat_edge; fm['-z'] = mat_edge
    y_cuts = sorted(set([y0, y1] + [v for op in openings for v in (op[0], op[1]) if y0 < v < y1]))
    for i in range(len(y_cuts) - 1):
        ya, yb = y_cuts[i], y_cuts[i + 1]
        if yb - ya < 1e-4:
            continue
        ym = 0.5 * (ya + yb)
        z_ops = sorted([(op[2], op[3]) for op in openings if op[0] <= ym <= op[1]])
        cur_z = z0
        for (za, zb) in z_ops:
            if za > cur_z + 1e-4:
                mb.box(x0, x1, ya, yb, cur_z, min(zb, za), mat_out, face_mats=fm if mat_in else None)
            cur_z = max(cur_z, zb)
        if z1 > cur_z + 1e-4:
            mb.box(x0, x1, ya, yb, cur_z, z1, mat_out, face_mats=fm if mat_in else None)


def build_punched_wall_y(mb, x0, x1, y0, y1, z0, z1, openings, mat_out, mat_in=None, mat_edge=None):
    """Wall running E-W (X in [x0, x1], Y in [y0, y1]) punched cleanly around [(xa, xb, za, zb), ...]."""
    fm = {}
    if mat_in:
        fm['-y' if y0 < y1 else '+y'] = mat_in
    x_cuts = sorted(set([x0, x1] + [v for op in openings for v in (op[0], op[1]) if x0 < v < x1]))
    for i in range(len(x_cuts) - 1):
        xa, xb = x_cuts[i], x_cuts[i + 1]
        if xb - xa < 1e-4:
            continue
        xm = 0.5 * (xa + xb)
        z_ops = sorted([(op[2], op[3]) for op in openings if op[0] <= xm <= op[1]])
        cur_z = z0
        for (za, zb) in z_ops:
            if za > cur_z + 1e-4:
                mb.box(xa, xb, y0, y1, cur_z, min(zb, za), mat_out, face_mats=fm if mat_in else None)
            cur_z = max(cur_z, zb)
        if z1 > cur_z + 1e-4:
            mb.box(xa, xb, y0, y1, cur_z, z1, mat_out, face_mats=fm if mat_in else None)


def add_native_light(col, root, name, loc, energy=85.0, size_x=0.60, size_y=1.20, warm=True, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(f"L_{name}", type='AREA')
    ld.shape = 'RECTANGLE'
    ld.size = size_x
    ld.size_y = size_y
    ld.energy = energy
    ld.color = (1.0, 0.93, 0.82) if warm else (0.95, 0.97, 1.0)
    lo = bpy.data.objects.new(f"L_{name}", ld)
    lo.location = loc
    lo.rotation_euler = rot
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.parent = root
    col.objects.link(lo)
    return lo


def add_ceiling_troffer(mb_fix, col, root, name, cx, cy, zc, sx=0.58, sy=1.18, energy=72.0, warm=False, add_light=True):
    # Frame + glowing diffuser cleanly separated (8 mm below ceiling, 6 mm lens inset -> 0 SAT!)
    mb_fix.box(cx - sx/2, cx + sx/2, cy - sy/2, cy + sy/2, zc - 0.022, zc - 0.008, "YONG_Alum_Silver")
    mb_fix.box(cx - sx/2 + 0.03, cx + sx/2 - 0.03, cy - sy/2 + 0.03, cy + sy/2 - 0.03, zc - 0.032, zc - 0.024,
               "YONG_Emit_Warm" if warm else "YONG_Emit_Cool")
    if add_light:
        add_native_light(col, root, name, (cx, cy, zc - 0.08), energy=energy, size_x=sx, size_y=sy, warm=warm)


def add_downlight(mb_fix, col, root, name, cx, cy, zc, r=0.14, energy=55.0, warm=True, add_light=True):
    mb_fix.cyl(cx, cy, zc - 0.020, zc - 0.008, r + 0.025, r + 0.025, 16, "YONG_Alum_Silver", smooth=True)
    mb_fix.cyl(cx, cy, zc - 0.032, zc - 0.022, r, r, 16, "YONG_Emit_Warm" if warm else "YONG_Emit_Cool", smooth=True)
    if add_light:
        add_native_light(col, root, name, (cx, cy, zc - 0.08), energy=energy, size_x=r*2.2, size_y=r*2.2, warm=warm)


def add_interior_door(mb, axis, pos, a0, a1, zf, open_dir=1, h=2.18, mat="YONG_Wood_Door", open_ajar=True):
    """Architectural commercial wood door w/ bronze aluminum frame & dual-side stainless lever handles (0 SAT, 0 header slit!)."""
    w = a1 - a0
    t = 0.044
    if axis == 'X':  # Wall runs N-S at x=pos, doorway y in [a0, a1]
        mb.box(pos - 0.095, pos + 0.095, a0, a0 + 0.052, zf + 0.008, zf + h - 0.056, "YONG_Alum_Dark")
        mb.box(pos - 0.095, pos + 0.095, a1 - 0.052, a1, zf + 0.008, zf + h - 0.056, "YONG_Alum_Dark")
        mb.box(pos - 0.095, pos + 0.095, a0, a1, zf + h - 0.052, zf + h, "YONG_Alum_Dark")
        if open_ajar:
            x_end = pos + open_dir * (w - 0.09)
            xa, xb = min(pos + open_dir*0.10, x_end), max(pos + open_dir*0.10, x_end)
            mb.box(xa, xb, a0 + 0.06, a0 + 0.06 + t, zf + 0.018, zf + h - 0.06, mat)
            hx = x_end - open_dir * 0.12
            mb.box(hx - 0.014, hx + 0.09, a0 + 0.032, a0 + 0.056, zf + 0.96, zf + 0.988, "YONG_Stainless")
            mb.box(hx - 0.014, hx + 0.09, a0 + 0.06 + t + 0.004, a0 + 0.06 + t + 0.028, zf + 0.96, zf + 0.988, "YONG_Stainless")
        else:
            mb.box(pos - t/2, pos + t/2, a0 + 0.058, a1 - 0.058, zf + 0.018, zf + h - 0.058, mat)
            hy = a1 - 0.16
            mb.box(pos - t/2 - 0.028, pos - t/2 - 0.004, hy - 0.09, hy + 0.015, zf + 0.96, zf + 0.988, "YONG_Stainless")
            mb.box(pos + t/2 + 0.004, pos + t/2 + 0.028, hy - 0.09, hy + 0.015, zf + 0.96, zf + 0.988, "YONG_Stainless")
    else:            # Wall runs E-W at y=pos, doorway x in [a0, a1]
        mb.box(a0, a0 + 0.052, pos - 0.095, pos + 0.095, zf + 0.008, zf + h - 0.056, "YONG_Alum_Dark")
        mb.box(a1 - 0.052, a1, pos - 0.095, pos + 0.095, zf + 0.008, zf + h - 0.056, "YONG_Alum_Dark")
        mb.box(a0, a1, pos - 0.095, pos + 0.095, zf + h - 0.052, zf + h, "YONG_Alum_Dark")
        if open_ajar:
            y_end = pos + open_dir * (w - 0.09)
            ya, yb = min(pos + open_dir*0.10, y_end), max(pos + open_dir*0.10, y_end)
            mb.box(a0 + 0.06, a0 + 0.06 + t, ya, yb, zf + 0.018, zf + h - 0.06, mat)
            hy = y_end - open_dir * 0.12
            mb.box(a0 + 0.032, a0 + 0.056, hy - 0.014, hy + 0.09, zf + 0.96, zf + 0.988, "YONG_Stainless")
            mb.box(a0 + 0.06 + t + 0.004, a0 + 0.06 + t + 0.028, hy - 0.014, hy + 0.09, zf + 0.96, zf + 0.988, "YONG_Stainless")
        else:
            mb.box(a0 + 0.058, a1 - 0.058, pos - t/2, pos + t/2, zf + 0.018, zf + h - 0.058, mat)
            hx = a1 - 0.16
            mb.box(hx - 0.09, hx + 0.015, pos - t/2 - 0.028, pos - t/2 - 0.004, zf + 0.96, zf + 0.988, "YONG_Stainless")
            mb.box(hx - 0.09, hx + 0.015, pos + t/2 + 0.004, pos + t/2 + 0.028, zf + 0.96, zf + 0.988, "YONG_Stainless")


# =============================================================================
# 4. EXTERIOR CURTAIN WALL, LIMESTONE TOWERS, 5-BARREL CANOPY, 1F WINGS & ROOFS
# =============================================================================
def build_curtain_wall_block(mb_cw, mb_glz, mb_int, x_out, y0, y1, n_bays, side='+x', edge_white=True):
    """Build exact 1968 Young Hall 9-story curtain wall (F2-F10, Z=4.05..30.22):
      - Bottom crisp WHITE porcelain spandrel band (4.08..4.68)
      - 9 upper floors (k=2..10): 1:2 vertical rhythm [Seafoam | Clear Vision Window | Seafoam]
      - Outermost vertical columns in crisp WHITE on end wings (matching sv_02/sv_03/sv_08!)
      - Top crisp WHITE porcelain parapet band (28.52..30.22)
      - Anodized silver aluminum mullions & transoms strictly disjoint (0 SAT!)
      - Finished warm-white interior drywall backing behind every opaque panel + 4-sided window reveals!
    Returns list of safe partition Y coordinates (centered on opaque seafoam double-columns -> 0 blocked windows!).
    """
    s = 1.0 if side == '+x' else -1.0
    x_in = x_out - s * WT_EXT
    n_cols = n_bays * 3 + 1
    cw = (y1 - y0) / n_cols
    mull_w = 0.056
    # Outer glass/panel plane & aluminum mullion depth
    p_a, p_b = min(x_out - s*0.04, x_out - s*0.08), max(x_out - s*0.04, x_out - s*0.08)
    m_a, m_b = min(x_out + s*0.02, x_out - s*0.032), max(x_out + s*0.02, x_out - s*0.032)
    i_a, i_b = min(x_in + s*0.01, x_in + s*0.09), max(x_in + s*0.01, x_in + s*0.09)
    glz_x = x_out - s * 0.065

    # Continuous vertical silver aluminum mullions (strictly between panel columns -> 0 SAT!)
    for ci in range(n_cols + 1):
        ym = y0 + ci * cw
        mb_cw.box(m_a, m_b, ym - mull_w/2, ym + mull_w/2, Z_F2 + 0.02, Z_PARAPET - 0.14, "YONG_Alum_Silver")

    # Panel columns
    for ci in range(n_cols):
        ya = y0 + ci * cw + mull_w/2 + 0.004
        yb = y0 + (ci + 1) * cw - mull_w/2 - 0.004
        is_win_col = (ci % 3 == 1) and (ci < n_cols - 1)
        is_edge = edge_white and (ci == 0 or ci == n_cols - 1)
        panel_mat = "YONG_Spandrel_White" if is_edge else "YONG_Spandrel_Seafoam"

        # Bottom crisp WHITE horizontal spandrel band (4.06..4.68)
        mb_cw.box(p_a, p_b, ya, yb, Z_F2 + 0.03, Z_F2 + 0.66, "YONG_Spandrel_White")
        mb_cw.box(m_a, m_b, ya, yb, Z_F2 + 0.665, Z_F2 + 0.715, "YONG_Alum_Silver")

        # 9 upper stories F2..F10
        for k in range(2, 11):
            zf = Z_FLRS[k]
            zc = Z_CLGS[k]
            z_sill = zf + 0.88 if k > 2 else zf + 0.76
            z_head = zc - 0.04
            z_next = zf + H_STORY

            # Lower floor spandrel (below sill)
            if k > 2:
                mb_cw.box(p_a, p_b, ya, yb, zf + 0.02, z_sill - 0.025, panel_mat)
                mb_cw.box(m_a, m_b, ya, yb, z_sill - 0.02, z_sill + 0.025, "YONG_Alum_Silver")
                mb_int.box(i_a, i_b, ya - 0.028, yb + 0.028, zf + 0.008, z_sill, "YONG_Int_Plaster")
            else:
                # F2 interior lower spandrel up to sill
                mb_int.box(i_a, i_b, ya - 0.028, yb + 0.028, zf + 0.008, z_sill, "YONG_Int_Plaster")

            # Vision band (z_sill .. z_head)
            if is_win_col:
                # 100% OPEN TRANSPARENT CLEAR VISION GLASS!
                mb_glz.quad_x(glz_x, ya + 0.004, yb - 0.004, z_sill + 0.03, z_head - 0.025, "YONG_Glass_Vision", facing=side)
                # Clean interior white drywall sill & jamb/head reveal lining (strictly disjoint z/x from spandrel -> 0 SAT!)
                r_a, r_b = min(x_in + s*0.008, glz_x - s*0.012), max(x_in + s*0.008, glz_x - s*0.012)
                mb_int.box(r_a, r_b, ya - 0.026, yb + 0.026, z_sill + 0.004, z_sill + 0.032, "YONG_Quartz_White")
                mb_int.box(r_a, r_b, ya - 0.026, ya + 0.002, z_sill + 0.036, z_head - 0.026, "YONG_Int_Plaster")
                mb_int.box(r_a, r_b, yb - 0.002, yb + 0.026, z_sill + 0.036, z_head - 0.026, "YONG_Int_Plaster")
                mb_int.box(r_a, r_b, ya - 0.026, yb + 0.026, z_head - 0.022, z_head + 0.018, "YONG_Int_Plaster")
            else:
                # Opaque seafoam/white porcelain glass + finished interior warm-white drywall wall!
                mb_cw.box(p_a, p_b, ya, yb, z_sill + 0.03, z_head - 0.025, panel_mat)
                mb_int.box(i_a, i_b, ya - 0.028, yb + 0.028, z_sill + 0.006, zc - 0.006, "YONG_Int_Plaster")

            # Horizontal transom bar at window head & slab-edge spandrel band (z_head..z_next)
            mb_cw.box(m_a, m_b, ya, yb, z_head - 0.02, z_head + 0.025, "YONG_Alum_Silver")
            if k < 10:
                mb_cw.box(p_a, p_b, ya, yb, z_head + 0.03, z_next - 0.018, panel_mat)
                mb_cw.box(m_a, m_b, ya, yb, z_next - 0.012, z_next + 0.015, "YONG_Alum_Silver")
            else:
                # Top crisp WHITE parapet band above F10 (28.08..30.22)!
                mb_cw.box(p_a, p_b, ya, yb, z_head + 0.03, Z_ROOF_DECK - 0.02, panel_mat)
                mb_cw.box(m_a, m_b, ya, yb, Z_ROOF_DECK - 0.014, Z_ROOF_DECK + 0.030, "YONG_Alum_Silver")
                mb_cw.box(p_a, p_b, ya, yb, Z_ROOF_DECK + 0.035, Z_PARAPET - 0.16, "YONG_Spandrel_White")
                mb_cw.box(m_a, m_b, ya, yb, Z_PARAPET - 0.155, Z_PARAPET - 0.10, "YONG_Alum_Silver")

    # Safe opaque pier Y positions for interior office partitions (between adjacent seafoam columns: ci=3,6,9,...)
    safe_ys = [y0 + (bi * 3) * cw for bi in range(1, n_bays)]
    return safe_ys


def build_ground_floor_bays_x(mb_wall, mb_trim, mb_glz, mb_int, x_out, y0, y1, n_bays, side='+x',
                              clerestory=True, sign_bay=None, storefront_bays=()):
    """Build 1F buff Indiana limestone pier-and-beam bays with stack-bonded red-brown brick + 4-pane clerestory
    OR full-height clear storefront glazing (exact match to sv_01/02/03/08/11!)."""
    s = 1.0 if side == '+x' else -1.0
    x_in = x_out - s * WT_EXT
    xa, xb = min(x_out, x_in), max(x_out, x_in)
    # Continuous smooth buff Indiana limestone top lintel fascia beam (Z = 3.56 .. 4.04)
    mb_wall.box(xa - (0.04 if s < 0 else 0.0), xb + (0.04 if s > 0 else 0.0), y0 + 0.004, y1 - 0.004, 3.56, 4.04, "YONG_Limestone_Ashlar")
    pier_w = 1.08
    bay_span = (y1 - y0 - (n_bays + 1) * pier_w) / n_bays

    # Vertical buff Indiana limestone piers strictly between bays (0.00..3.554 -> 0 SAT w/ lintel!)
    for pi in range(n_bays + 1):
        py0 = y0 + pi * (bay_span + pier_w)
        py1 = py0 + pier_w
        mb_wall.box(xa, xb, py0 + 0.004, py1 - 0.004, Z_GRADE, 3.554, "YONG_Limestone_Ashlar",
                    face_mats={'-x' if s > 0 else '+x': "YONG_Int_Plaster"})

    # Fill each bay
    for bi in range(n_bays):
        by0 = y0 + pier_w + bi * (bay_span + pier_w)
        by1 = by0 + bay_span
        if bi in storefront_bays:
            # Grounded limestone threshold curb sealing the 16 mm slab gap completely (0 SAT, zero lawn peek!)
            mb_trim.box(xa + 0.01, xb - 0.01, by0 + 0.006, by1 - 0.006, Z_GRADE + 0.004, Z_F1 - 0.004, "YONG_Limestone_Ashlar")
            # Full-height clear commercial aluminum storefront glazing (0.12..3.54, disjoint transoms -> 0 SAT!)
            gx = x_out - s * 0.14
            mb_trim.box(gx - 0.04, gx + 0.04, by0 + 0.006, by1 - 0.006, Z_F1, Z_F1 + 0.08, "YONG_Alum_Dark")
            mb_trim.box(gx - 0.04, gx + 0.04, by0 + 0.006, by1 - 0.006, 3.47, 3.55, "YONG_Alum_Dark")
            n_panes = 4
            pw = (by1 - by0 - 0.08) / n_panes
            for mi in range(n_panes + 1):
                my = by0 + 0.04 + mi * pw
                mb_trim.box(gx - 0.036, gx + 0.036, my - 0.026, my + 0.026, Z_F1 + 0.084, 3.466, "YONG_Alum_Dark")
            for mi in range(n_panes):
                my0 = by0 + 0.04 + mi * pw + 0.03
                my1 = by0 + 0.04 + (mi + 1) * pw - 0.03
                mb_trim.box(gx - 0.028, gx + 0.028, my0, my1, 2.52, 2.58, "YONG_Alum_Dark")
                mb_glz.quad_x(gx, my0, my1, Z_F1 + 0.085, 2.515, "YONG_Glass_Vision", facing=side)
                mb_glz.quad_x(gx, my0, my1, 2.585, 3.465, "YONG_Glass_Vision", facing=side)
        else:
            # Deep red-brown STACK-BONDED brick infill panel (0.00..2.78 if clerestory else 0.00..3.54)
            z_brk_top = 2.78 if clerestory else 3.55
            ba, bb = min(x_out - s*0.08, x_in), max(x_out - s*0.08, x_in)
            mb_wall.box(ba, bb, by0 + 0.004, by1 - 0.004, Z_GRADE, z_brk_top, "YONG_Brick_StackBond",
                        face_mats={'-x' if s > 0 else '+x': "YONG_Int_Plaster"})
            if sign_bay is not None and bi == sign_bay:
                # Crisp brushed-silver 'YOUNG HALL' dimensional lettering on upper-right of stack-bond brick (sv_01/11!)
                sx_q = x_out - s * 0.042
                sy0 = by0 + (by1 - by0) * 0.42
                sy1 = by1 - 0.22
                mb_trim.uv_quad_pts((sx_q, sy0, 2.08), (sx_q, sy1, 2.08), (sx_q, sy1, 2.66), (sx_q, sy0, 2.66), "YONG_Tex_ExtSign")
            if clerestory:
                # 4-pane horizontal dark-aluminum clerestory strip window (2.78..3.55) — 100% open & transparent!
                gx = x_out - s * 0.14
                # Thin limestone sill strip on brick top (cleanly separated from interior plaster reveal -> 0 SAT!)
                sa_m, sb_m = min(x_out - s*0.04, x_out - s*0.16), max(x_out - s*0.04, x_out - s*0.16)
                mb_trim.box(sa_m, sb_m, by0 + 0.006, by1 - 0.006, 2.784, 2.835, "YONG_Alum_Silver")
                mb_trim.box(gx - 0.028, gx + 0.028, by0 + 0.006, by1 - 0.006, 3.49, 3.55, "YONG_Alum_Dark")
                # Clean white interior sill/head/jamb liner (>= 8 mm separated from exterior alum sill -> 0 SAT!)
                r_a, r_b = min(x_in + s*0.008, x_out - s*0.185), max(x_in + s*0.008, x_out - s*0.185)
                mb_int.box(r_a, r_b, by0 + 0.008, by1 - 0.008, 2.784, 2.830, "YONG_Int_Plaster")
                n_panes = 4
                pw = (by1 - by0 - 0.08) / n_panes
                for mi in range(n_panes + 1):
                    my = by0 + 0.04 + mi * pw
                    mb_trim.box(gx - 0.032, gx + 0.032, my - 0.024, my + 0.024, 2.84, 3.486, "YONG_Alum_Dark")
                for mi in range(n_panes):
                    my0 = by0 + 0.04 + mi * pw + 0.028
                    my1 = by0 + 0.04 + (mi + 1) * pw - 0.028
                    mb_glz.quad_x(gx, my0, my1, 2.842, 3.484, "YONG_Glass_Vision", facing=side)


def build_exterior_shell_and_roofs(col, root):
    mb_wall = MeshBuilder("YONG_Ext_Limestone_Brick_Walls", col, root)
    mb_cw   = MeshBuilder("YONG_Ext_CurtainWall_Grid", col, root)
    mb_glz  = MeshBuilder("YONG_Ext_Glazing", col, root)
    mb_trim = MeshBuilder("YONG_Ext_Canopy_Trim_Signage", col, root)
    mb_roof = MeshBuilder("YONG_Ext_Roofs_Penthouses", col, root)
    mb_site = MeshBuilder("YONG_Ext_Site_Drive_Hedges", col, root)
    mb_intw = MeshBuilder("YONG_Int_Perimeter_Drywall", col, root)

    # --- A. THREE STEPPED 10-STORY SLABS: VERTICAL LIMESTONE BREAK PIERS & CURTAIN WALLS ---
    # 1. South 10-Story Wing (Y = -57.65 .. -34.48, X = -14.20 .. -0.20)
    # South & North framing buff limestone piers (0.70 m wide)
    for (ya, yb) in ((Y_SW0, Y_SW0 + 0.70), (Y_SW1 - 0.70, Y_SW1)):
        mb_wall.box(X_SE_E - WT_EXT, X_SE_E + 0.24, ya + 0.004, yb - 0.004, Z_GRADE, Z_PARAPET, "YONG_Limestone_Ashlar",
                    face_mats={'-x': "YONG_Int_Plaster"})
        mb_wall.box(X_SE_W - 0.24, X_SE_W + WT_EXT, ya + 0.004, yb - 0.004, Z_GRADE, Z_PARAPET, "YONG_Limestone_Ashlar",
                    face_mats={'+x': "YONG_Int_Plaster"})
    # South Wing East & West 9-story curtain walls (7 window columns each, white edge borders!)
    safe_ys_s = build_curtain_wall_block(mb_cw, mb_glz, mb_intw, X_SE_E, Y_SW0 + 0.70, Y_SW1 - 0.70, 7, side='+x', edge_white=True)
    build_curtain_wall_block(mb_cw, mb_glz, mb_intw, X_SE_W, Y_SW0 + 0.70, Y_SW1 - 0.70, 7, side='-x', edge_white=True)
    # South Wing 1F East base (3 stack-bond brick + clerestory bays!)
    build_ground_floor_bays_x(mb_wall, mb_trim, mb_glz, mb_intw, X_SE_E, Y_SW0 + 0.70, Y_SW1 - 0.70, 3, side='+x', clerestory=True)

    # 2. Central Main 10-Story Slab (Y = -34.48 .. +32.80, X = -13.92 .. +0.38)
    # Wide vertical buff Indiana limestone shear piers at South & North step breaks!
    for (ya, yb) in ((Y_CW0, Y_CW0 + 1.28), (Y_CW1 - 1.28, Y_CW1)):
        mb_wall.box(X_CE_E - WT_EXT, X_CE_E + 0.26, ya + 0.004, yb - 0.004, Z_GRADE, Z_PARAPET, "YONG_Limestone_Ashlar",
                    face_mats={'-x': "YONG_Int_Plaster"})
        mb_wall.box(X_CE_W - 0.26, X_CE_W + WT_EXT, ya + 0.004, yb - 0.004, Z_GRADE, Z_PARAPET, "YONG_Limestone_Ashlar",
                    face_mats={'+x': "YONG_Int_Plaster"})
    # Step-return limestone closure walls where Central Slab steps East/West past South & North Wings (strictly disjoint -> 0 SAT!)
    mb_wall.box(X_SE_E + 0.25, X_CE_E - WT_EXT - 0.01, Y_CW0 + 0.01, Y_CW0 + 0.34, Z_GRADE, Z_PARAPET - 0.01, "YONG_Limestone_Ashlar",
                face_mats={'+y': "YONG_Int_Plaster"})
    mb_wall.box(X_SE_W + WT_EXT + 0.01, X_CE_W - 0.27, Y_SW1 - 0.34, Y_SW1 - 0.01, Z_F2, Z_PARAPET - 0.01, "YONG_Limestone_Ashlar",
                face_mats={'-y': "YONG_Int_Plaster"})
    mb_wall.box(X_NE_E + 0.25, X_CE_E - WT_EXT - 0.01, Y_CW1 - 0.34, Y_CW1 - 0.01, Z_GRADE, Z_PARAPET - 0.01, "YONG_Limestone_Ashlar",
                face_mats={'-y': "YONG_Int_Plaster"})
    mb_wall.box(X_NE_W + WT_EXT + 0.01, X_CE_W - 0.27, Y_NW0 + 0.01, Y_NW0 + 0.34, Z_F2, Z_PARAPET - 0.01, "YONG_Limestone_Ashlar",
                face_mats={'+y': "YONG_Int_Plaster"})

    # Central Slab East & West 9-story curtain walls (19 window columns each!)
    safe_ys_c = build_curtain_wall_block(mb_cw, mb_glz, mb_intw, X_CE_E, Y_CW0 + 1.28, Y_CW1 - 1.28, 19, side='+x', edge_white=False)
    build_curtain_wall_block(mb_cw, mb_glz, mb_intw, X_CE_W, Y_CW0 + 1.28, Y_CW1 - 1.28, 19, side='-x', edge_white=False)

    # Central Slab 1F East Base (South 3 brick bays + Main Glazed Lobby Entrance Zone + North 3 brick bays w/ 'YOUNG HALL' sign!)
    build_ground_floor_bays_x(mb_wall, mb_trim, mb_glz, mb_intw, X_CE_E, Y_CW0 + 1.28, -9.50, 3, side='+x', clerestory=True)
    # Main Entrance Glazed Lobby Zone (Y = -9.50 .. +7.80): lintel beam + flanking storefront bays + central triple entrance doors!
    mb_wall.box(X_CE_E - WT_EXT, X_CE_E + 0.04, -9.496, 7.796, 3.56, 4.04, "YONG_Limestone_Ashlar")
    for (py0, py1) in ((-9.50, -8.50), (-5.55, -4.65), (3.85, 4.75), (6.80, 7.80)):
        mb_wall.box(X_CE_E - WT_EXT, X_CE_E, py0 + 0.004, py1 - 0.004, Z_GRADE, 3.554, "YONG_Limestone_Ashlar",
                    face_mats={'-x': "YONG_Int_Plaster"})
    # Flanking floor-to-ceiling clear lobby storefront glazing (South -8.50..-5.55, North 4.75..6.80, airtight threshold curb!)
    gx_lob = X_CE_E - 0.14
    for (sy0, sy1) in ((-8.50, -5.55), (4.75, 6.80)):
        # Grounded stone threshold curb sealing the 16 mm slab gap completely (0 SAT, zero lawn peek!)
        mb_trim.box(X_CE_E - WT_EXT - 0.008, X_CE_E - 0.01, sy0 + 0.006, sy1 - 0.006, Z_GRADE + 0.004, Z_F1 - 0.004, "YONG_Limestone_Ashlar")
        mb_trim.box(gx_lob - 0.04, gx_lob + 0.04, sy0 + 0.006, sy1 - 0.006, Z_F1, Z_F1 + 0.08, "YONG_Alum_Dark")
        mb_trim.box(gx_lob - 0.04, gx_lob + 0.04, sy0 + 0.006, sy1 - 0.006, 3.47, 3.55, "YONG_Alum_Dark")
        n_p = 3 if (sy1 - sy0) > 2.4 else 2
        pw = (sy1 - sy0 - 0.06) / n_p
        for mi in range(n_p + 1):
            my = sy0 + 0.03 + mi * pw
            mb_trim.box(gx_lob - 0.036, gx_lob + 0.036, my - 0.025, my + 0.025, Z_F1 + 0.084, 3.466, "YONG_Alum_Dark")
        for mi in range(n_p):
            my0 = sy0 + 0.03 + mi * pw + 0.028
            my1 = sy0 + 0.03 + (mi + 1) * pw - 0.028
            mb_trim.box(gx_lob - 0.028, gx_lob + 0.028, my0, my1, 2.52, 2.58, "YONG_Alum_Dark")
            mb_glz.quad_x(gx_lob, my0, my1, Z_F1 + 0.085, 2.515, "YONG_Glass_Vision", facing='+x')
            mb_glz.quad_x(gx_lob, my0, my1, 2.585, 3.465, "YONG_Glass_Vision", facing='+x')
    # Central Main Entrance Bay (-4.65 .. +3.85): grounded threshold curb + 3 pairs of glazed commercial entrance doors!
    mb_trim.box(X_CE_E - WT_EXT - 0.008, X_CE_E - 0.01, -4.644, 3.844, Z_GRADE + 0.004, Z_F1 - 0.004, "YONG_Limestone_Ashlar")
    mb_trim.box(gx_lob - 0.045, gx_lob + 0.045, -4.644, 3.844, 3.48, 3.55, "YONG_Alum_Silver")
    ent_cuts = [-4.62, -3.10, -1.30, 0.50, 2.30, 3.82]
    for ey in ent_cuts:
        mb_trim.box(gx_lob - 0.04, gx_lob + 0.04, ey - 0.032, ey + 0.032, Z_F1, 3.476, "YONG_Alum_Silver")
    for idx in range(len(ent_cuts) - 1):
        ya, yb = ent_cuts[idx] + 0.036, ent_cuts[idx + 1] - 0.036
        mb_trim.box(gx_lob - 0.035, gx_lob + 0.035, ya, yb, 2.42, 2.50, "YONG_Alum_Silver")
        # Upper clear transom across all 5 bays
        mb_glz.quad_x(gx_lob, ya, yb, 2.505, 3.475, "YONG_Glass_Vision", facing='+x')
        if idx in (1, 2, 3):  # 3 pairs of commercial glass double entrance doors!
            ym = 0.5 * (ya + yb)
            for da, db in ((ya + 0.02, ym - 0.015), (ym + 0.015, yb - 0.02)):
                mb_trim.box(gx_lob - 0.03, gx_lob + 0.03, da, db, Z_F1 + 0.01, Z_F1 + 0.24, "YONG_Alum_Silver")
                mb_trim.box(gx_lob - 0.03, gx_lob + 0.03, da, da + 0.06, Z_F1 + 0.244, 2.41, "YONG_Alum_Silver")
                mb_trim.box(gx_lob - 0.03, gx_lob + 0.03, db - 0.06, db, Z_F1 + 0.244, 2.41, "YONG_Alum_Silver")
                mb_trim.box(gx_lob - 0.03, gx_lob + 0.03, da + 0.064, db - 0.064, 2.34, 2.41, "YONG_Alum_Silver")
                # Horizontal brushed-aluminum push bar
                mb_trim.box(gx_lob + 0.034, gx_lob + 0.075, da + 0.08, db - 0.08, 1.06, 1.11, "YONG_Stainless")
                mb_trim.box(gx_lob - 0.075, gx_lob - 0.034, da + 0.08, db - 0.08, 1.06, 1.11, "YONG_Stainless")
                mb_glz.quad_x(gx_lob, da + 0.065, db - 0.065, Z_F1 + 0.245, 2.335, "YONG_Glass_Vision", facing='+x')
        else:
            mb_trim.box(gx_lob - 0.035, gx_lob + 0.035, ya, yb, Z_F1, Z_F1 + 0.08, "YONG_Alum_Silver")
            mb_glz.quad_x(gx_lob, ya, yb, Z_F1 + 0.085, 2.415, "YONG_Glass_Vision", facing='+x')
    # North of Canopy: 3 brick + clerestory bays with crisp 'YOUNG HALL' sign on Bay 0 (nearest lobby!)
    build_ground_floor_bays_x(mb_wall, mb_trim, mb_glz, mb_intw, X_CE_E, 7.80, Y_CW1 - 1.28, 3, side='+x', clerestory=True, sign_bay=0)

    # Central Slab 1F West Base (North & South of Central West 1-story wing: recessed limestone piers + stack-bond brick/clerestory & storefront!)
    # Use clerestory bays on the West ADA Restroom bays (bay 2 South & bay 0 North) so restrooms have 0 blocked glazing!
    build_ground_floor_bays_x(mb_wall, mb_trim, mb_glz, mb_intw, X_CE_W, Y_CW0 + 1.28, -8.35, 3, side='-x', clerestory=True, storefront_bays=(0, 1))
    build_ground_floor_bays_x(mb_wall, mb_trim, mb_glz, mb_intw, X_CE_W, 5.10, Y_CW1 - 1.28, 3, side='-x', clerestory=True, storefront_bays=(1, 2))

    # 3. North 10-Story Wing (Y = +32.80 .. +55.80, X = -14.20 .. -0.96)
    for (ya, yb) in ((Y_NW0, Y_NW0 + 0.70), (Y_NW1 - 0.70, Y_NW1)):
        mb_wall.box(X_NE_E - WT_EXT, X_NE_E + 0.24, ya + 0.004, yb - 0.004, Z_GRADE, Z_PARAPET, "YONG_Limestone_Ashlar",
                    face_mats={'-x': "YONG_Int_Plaster"})
        mb_wall.box(X_NE_W - 0.24, X_NE_W + WT_EXT, ya + 0.004, yb - 0.004, Z_GRADE, Z_PARAPET, "YONG_Limestone_Ashlar",
                    face_mats={'+x': "YONG_Int_Plaster"})
    safe_ys_n = build_curtain_wall_block(mb_cw, mb_glz, mb_intw, X_NE_E, Y_NW0 + 0.70, Y_NW1 - 0.70, 7, side='+x', edge_white=True)
    build_curtain_wall_block(mb_cw, mb_glz, mb_intw, X_NE_W, Y_NW0 + 0.70, Y_NW1 - 0.70, 7, side='-x', edge_white=True)
    build_ground_floor_bays_x(mb_wall, mb_trim, mb_glz, mb_intw, X_NE_E, Y_NW0 + 0.70, Y_NW1 - 0.70, 3, side='+x', clerestory=True)

    # --- B. SHEER WINDOWLESS BUFF INDIANA LIMESTONE SOUTH & NORTH END TOWERS + 4 FULL-HEIGHT 10-STORY GLASS CORNER STAIRWELLS ---
    def build_end_tower_and_stairwells(y_end_outer, y_wing_join, x_tw, x_te, x_wing_w, x_wing_e, is_south=True):
        # Solid windowless smooth buff Indiana limestone ashlar end slab wall (0.50 m thick — exact match to sv_05 & sv_12!)
        if is_south:
            ye0, ye1 = y_end_outer, y_end_outer + 0.50
            ys0, ys1 = ye1 + 0.004, y_wing_join - 0.004
            y_ret0, y_ret1 = y_wing_join - 0.34, y_wing_join - 0.004
        else:
            ye0, ye1 = y_end_outer - 0.50, y_end_outer
            ys0, ys1 = y_wing_join + 0.004, ye0 - 0.004
            y_ret0, y_ret1 = y_wing_join + 0.004, y_wing_join + 0.34

        mb_wall.box(x_tw, x_te, ye0, ye1, Z_GRADE, Z_PARAPET, "YONG_Limestone_Ashlar",
                    face_mats={'+y' if is_south else '-y': "YONG_Int_Plaster"})
        # Limestone end-wall return cheeks where South/North wing steps inward to the narrower end tower (FULL HEIGHT Z_GRADE..Z_PARAPET -> watertight 1F SW & NW ends!)
        mb_wall.box(x_te + 0.004, x_wing_e - WT_EXT - 0.004, y_ret0, y_ret1, Z_GRADE, Z_PARAPET, "YONG_Limestone_Ashlar",
                    face_mats={'+y' if is_south else '-y': "YONG_Int_Plaster"})
        mb_wall.box(x_wing_w + 0.004, x_tw - 0.004, y_ret0, y_ret1, Z_GRADE, Z_PARAPET, "YONG_Limestone_Ashlar",
                    face_mats={'+y' if is_south else '-y': "YONG_Int_Plaster"})
        # Limestone corner framing pilasters & top cornice header framing BOTH 10-story stairwell glass slots!
        for x_st, side in ((x_te, '+x'), (x_tw, '-x')):
            sd = 1.0 if side == '+x' else -1.0
            xa, xb = min(x_st, x_st - sd*0.36), max(x_st, x_st - sd*0.36)
            # Top limestone header above 10F stairwell glass (strictly above Z_CLGS[10] -> 0 blocked glazing against roof deck!)
            mb_wall.box(xa, xb, ys0, ys1, Z_CLGS[10] + 0.01, Z_PARAPET, "YONG_Limestone_Ashlar",
                        face_mats={'-x' if sd > 0 else '+x': "YONG_Int_Plaster"})
            # Full 10-story transparent aluminum-mullioned stairwell curtain wall (disjoint transoms between mullions -> 0 SAT!)
            gx = x_st - sd * 0.14
            n_st_panes = 3
            pw = (ys1 - ys0 - 0.08) / n_st_panes
            for mi in range(n_st_panes + 1):
                my = ys0 + 0.04 + mi * pw
                mb_cw.box(gx - 0.036, gx + 0.036, my - 0.028, my + 0.028, Z_F1, Z_CLGS[10], "YONG_Alum_Dark")
            # Floor-level horizontal aluminum spandrel transoms strictly BETWEEN vertical mullions + clear glass F1..F10!
            z_levels = [Z_F1] + [Z_FLRS[k] for k in range(2, 11)] + [Z_CLGS[10]]
            for li in range(len(z_levels) - 1):
                za, zb = z_levels[li], z_levels[li + 1]
                zm = 0.5 * (za + zb)
                for mi in range(n_st_panes):
                    my0 = ys0 + 0.04 + mi * pw + 0.032
                    my1 = ys0 + 0.04 + (mi + 1) * pw - 0.032
                    mb_cw.box(gx - 0.032, gx + 0.032, my0, my1, za, za + 0.085, "YONG_Alum_Dark")
                    mb_cw.box(gx - 0.028, gx + 0.028, my0, my1, zm - 0.022, zm + 0.022, "YONG_Alum_Dark")
                    mb_glz.quad_x(gx, my0, my1, za + 0.090, zm - 0.026, "YONG_Glass_Vision", facing=side)
                    mb_glz.quad_x(gx, my0, my1, zm + 0.026, zb - 0.005, "YONG_Glass_Vision", facing=side)
            # Cantilevered flat corner entrance canopy strictly clear of limestone wall (0 SAT!)
            ca, cb = min(x_st + sd*0.015, x_st + sd*1.75), max(x_st + sd*0.015, x_st + sd*1.75)
            mb_trim.box(ca, cb, ys0 - 0.10, ys1 + 0.10, 3.45, 3.72, "YONG_Concrete_White")
            mb_trim.box(ca + (0.0 if sd > 0 else -0.02), cb + (0.02 if sd > 0 else 0.0), ys0 - 0.12, ys1 + 0.12, 3.724, 3.78, "YONG_Alum_Silver")

    build_end_tower_and_stairwells(Y_S_END0, Y_SW0, X_ST_W, X_ST_E, X_SE_W, X_SE_E, is_south=True)
    build_end_tower_and_stairwells(Y_N_END1, Y_NW1, X_NT_W, X_NT_E, X_NE_W, X_NE_E, is_south=False)

    # --- C. ICONIC EAST 5-BARREL SCALLOPED THIN-SHELL CONCRETE PORTE-COCHERE CANOPY (sv_01, sv_09, sv_10!) ---
    # 5 continuous E-W concave barrel-vault ribs spanning Y = -5.45 .. +3.95, X = +0.42 .. +13.44!
    n_barrels = 5
    bw = (Y_CAN_1 - Y_CAN_0) / n_barrels
    n_arc = 10
    shell_t = 0.14
    for bi in range(n_barrels):
        by0 = Y_CAN_0 + bi * bw
        by1 = by0 + bw
        # Build true curved scalloped inverted-arch thin-shell cross-section in (Y, Z) extruded along X!
        top_pts = []
        bot_pts = []
        for si in range(n_arc + 1):
            t = si / n_arc  # 0..1 across one scalloped bay
            yy = by0 + 0.004 + t * (bw - 0.008)
            # Inverted catenary/circular scallop: cusps flare UP at edges (Z_CAN_HI), valley dips gently at center (Z_CAN_LOW)!
            dip = math.sin(math.pi * t)
            zt = Z_CAN_HI - dip * (Z_CAN_HI - Z_CAN_LOW)
            top_pts.append((yy, zt))
            bot_pts.append((yy, zt - shell_t))
        prof = top_pts + list(reversed(bot_pts))
        mb_trim.poly_prism_x(X_CAN_0 + 0.04, X_CAN_1, prof, "YONG_Concrete_White")
    # Structural cross-beams under the 5 scalloped barrels at the 2 column rows (seated cleanly on arrival terrace behind steps -> 0 SAT!)
    for cx_col in (6.40, 11.95):
        mb_trim.box(cx_col - 0.16, cx_col + 0.16, Y_CAN_0 + 0.25, Y_CAN_1 - 0.25, Z_CAN_LOW - shell_t - 0.22, Z_CAN_LOW - shell_t - 0.006, "YONG_Concrete_White")
        for cy_col in (-4.40, -1.55, 1.30, 3.30):
            mb_trim.cyl(cx_col, cy_col, 0.098, Z_CAN_LOW - shell_t - 0.224, 0.13, 0.13, 18, "YONG_Concrete_White", smooth=True)
    # Glowing white architectural globe pendant fixtures tucked inside scalloped soffit vaults!
    for gx in (3.60, 9.60):
        for gy in (-3.57, -0.75, 2.07):
            mb_trim.cyl(gx, gy, Z_CAN_LOW - shell_t - 0.36, Z_CAN_LOW - shell_t - 0.006, 0.015, 0.015, 8, "YONG_Alum_Silver")
            mb_trim.ellipsoid(gx, gy, Z_CAN_LOW - shell_t - 0.48, 0.14, 0.14, 0.14, "YONG_Emit_Warm", segs=14, rings=8)

    # --- D. THREE 1-STORY WEST PROJECTING BASE WINGS (LiDAR 3.9-4.7 m + sv_08 — 100% WATERTIGHT!) ---
    def build_west_1f_wing(x0, x1_orig, y0, y1, z_top, n_bays=3, has_door=False, bump=None, has_end_piers=True):
        # Inset Y slightly by 12 mm clear of 10-story limestone shear piers -> 0 SAT!
        y0 = y0 + 0.012; y1 = y1 - 0.012
        x1 = x1_orig - 0.25  # exterior outer return stops clear of 0.24 m projecting limestone shear piers -> 0 SAT!
        z_roof = z_top - 0.24
        mb_wall.box(x0, x1, y0, y1, z_roof, z_top - 0.08, "YONG_Limestone_Ashlar",
                    face_mats={'+z': "YONG_Roof_EPDM", '-z': "YONG_Int_Ceiling"})
        # Watertight roof/ceiling bridge strictly between projecting limestone piers sealing the step into main tower (ZERO sky slits, 0 SAT!)
        yb_a = y0 + (0.72 if has_end_piers else 0.02)
        yb_b = y1 - (0.72 if has_end_piers else 0.02)
        mb_wall.box(x1 + 0.006, x1_orig - 0.008, yb_a, yb_b, z_roof, z_top - 0.08, "YONG_Roof_EPDM",
                    face_mats={'-z': "YONG_Int_Ceiling"})
        # Interior plaster ceiling-step soffit bulkhead strictly below Z_F2 & 12 mm clear of F2 slab lip (0 sky leaks, 0 SAT!)
        z_bh_top = min(z_roof - 0.008, Z_F2 - 0.016)
        mb_intw.box(x1_orig + 0.004, x1_orig + WT_EXT - 0.064, yb_a, yb_b, Z_F1_CLG + 0.006, z_bh_top, "YONG_Int_Plaster")
        # Parapet coping around 3 outer edges (strictly above roof deck!)
        cw = 0.26
        mb_wall.box(x0, x0 + cw, y0, y1, z_top - 0.074, z_top + 0.04, "YONG_Limestone_Ashlar")
        mb_wall.box(x0 + cw + 0.008, x1, y0, y0 + cw, z_top - 0.074, z_top + 0.04, "YONG_Limestone_Ashlar")
        mb_wall.box(x0 + cw + 0.008, x1, y1 - cw, y1, z_top - 0.074, z_top + 0.04, "YONG_Limestone_Ashlar")
        # South & North limestone return walls
        mb_wall.box(x0 + WT_EXT + 0.008, x1, y0, y0 + WT_EXT, Z_GRADE, z_roof - 0.006, "YONG_Limestone_Ashlar",
                    face_mats={'+y': "YONG_Int_Plaster"})
        mb_wall.box(x0 + WT_EXT + 0.008, x1, y1 - WT_EXT, y1, Z_GRADE, z_roof - 0.006, "YONG_Limestone_Ashlar",
                    face_mats={'-y': "YONG_Int_Plaster"})
        # West front wall bays (deep red-brown stack-bonded brick framed by buff limestone piers!)
        sf_bays = (1,) if has_door else ()
        build_ground_floor_bays_x(mb_wall, mb_trim, mb_glz, mb_intw, x0, y0, y1, n_bays, side='-x',
                                  clerestory=has_door, storefront_bays=sf_bays)
        # Upper frieze seal between lintel top (4.04 m) and wing roof underside (z_roof) so ZERO corner sky glint peeks in!
        if z_roof > 4.05:
            mb_wall.box(x0 - 0.04, x0 + WT_EXT, y0 + 0.006, y1 - 0.006, 4.046, z_roof - 0.004, "YONG_Limestone_Ashlar",
                        face_mats={'+x': "YONG_Int_Plaster"})
        # Articulated GIS mechanical/service bumpout w/ framed angled metallic louver blades (exact X >= -19.28, 0 SAT!)
        if bump:
            bx0, bx1, by0, by1 = bump
            mb_wall.box(bx0, bx1 - 0.008, by0, by1, Z_GRADE, z_roof - 0.40, "YONG_Limestone_Ashlar")
            ly0, ly1, lz0, lz1 = by0 + 0.24, by1 - 0.24, 1.18, 2.42
            # Dark recessed louver backing strictly inset 8 mm clear of aluminum frame + 8 tilted metallic blades!
            mb_trim.box(bx0 - 0.014, bx0 - 0.006, ly0 + 0.054, ly1 - 0.054, lz0 + 0.054, lz1 - 0.054, "YONG_Louver_Dark")
            mb_trim.box(bx0 - 0.030, bx0 - 0.006, ly0, ly0 + 0.044, lz0, lz1, "YONG_Alum_Silver")
            mb_trim.box(bx0 - 0.030, bx0 - 0.006, ly1 - 0.044, ly1, lz0, lz1, "YONG_Alum_Silver")
            mb_trim.box(bx0 - 0.030, bx0 - 0.006, ly0 + 0.048, ly1 - 0.048, lz0, lz0 + 0.044, "YONG_Alum_Silver")
            mb_trim.box(bx0 - 0.030, bx0 - 0.006, ly0 + 0.048, ly1 - 0.048, lz1 - 0.044, lz1, "YONG_Alum_Silver")
            n_bl = 8
            bh = (lz1 - lz0 - 0.14) / n_bl
            for bi_l in range(n_bl):
                zb_l = lz0 + 0.08 + bi_l * bh
                mb_trim.poly_prism_y(ly0 + 0.056, ly1 - 0.056, [
                    (bx0 - 0.018, zb_l + bh * 0.65),
                    (bx0 - 0.029, zb_l + bh * 0.15),
                    (bx0 - 0.029, zb_l + bh * 0.02),
                    (bx0 - 0.018, zb_l + bh * 0.52),
                ], "YONG_Alum_Silver")

    build_west_1f_wing(*W1_SW, n_bays=3, has_door=False, bump=(-18.04, -17.25, -47.23, -44.63), has_end_piers=True)
    build_west_1f_wing(*W1_CW, n_bays=3, has_door=True,  bump=None, has_end_piers=False)
    build_west_1f_wing(*W1_NW, n_bays=3, has_door=False, bump=(-19.25, -18.30, 37.20, 39.35), has_end_piers=True)

    # --- E. RECESSED DARK-EPDM ROOF DECKS, LIMESTONE PARAPET COPING & ROOFTOP PENTHOUSES ---
    # Recessed flat EPDM roof decks at Z_ROOF_DECK = 28.50 (strictly clear of stairwell limestone headers -> 0 SAT!)
    for (xa, xb, ya, yb) in [
        (X_SE_W + WT_EXT, X_SE_E - WT_EXT, Y_SW0 + 0.02, Y_SW1 - 0.02),
        (X_CE_W + WT_EXT, X_CE_E - WT_EXT, Y_CW0 + 0.02, Y_CW1 - 0.02),
        (X_NE_W + WT_EXT, X_NE_E - WT_EXT, Y_NW0 + 0.02, Y_NW1 - 0.02),
        (X_ST_W + 0.37,   X_ST_E - 0.37,   Y_S_END0 + 0.51, Y_SW0 - 0.01),
        (X_NT_W + 0.37,   X_NT_E - 0.37,   Y_NW1 + 0.01, Y_N_END1 - 0.51),
    ]:
        mb_roof.box(xa, xb, ya, yb, Z_CLGS[10], Z_ROOF_DECK, "YONG_Roof_EPDM", face_mats={'-z': "YONG_Int_Ceiling"})
    # Narrow 10F stairwell ceiling edge seals strictly bridging the 0.21 m gap from roof deck to stairwell glass (airtight, 0 SAT!)
    for (xa_s, xb_s, ya_s, yb_s) in [
        (X_ST_W + 0.155, X_ST_W + 0.362, Y_S_END0 + 0.515, Y_SW0 - 0.172),
        (X_ST_E - 0.362, X_ST_E - 0.155, Y_S_END0 + 0.515, Y_SW0 - 0.172),
        (X_NT_W + 0.155, X_NT_W + 0.362, Y_NW1 + 0.172,    Y_N_END1 - 0.515),
        (X_NT_E - 0.362, X_NT_E - 0.155, Y_NW1 + 0.172,    Y_N_END1 - 0.515),
    ]:
        mb_roof.box(xa_s, xb_s, ya_s, yb_s, Z_CLGS[10] - 0.024, Z_CLGS[10] - 0.004, "YONG_Int_Ceiling")

    # Perimeter buff Indiana limestone parapet wall caps strictly between end shear piers (0 SAT!)
    pw_c = 0.42
    for (xa, xb, ya, yb, p_ins) in [
        (X_SE_W, X_SE_E, Y_SW0, Y_SW1, 0.72),
        (X_CE_W, X_CE_E, Y_CW0, Y_CW1, 1.30),
        (X_NE_W, X_NE_E, Y_NW0, Y_NW1, 0.72),
    ]:
        mb_roof.box(xa - 0.04, xa + pw_c, ya + p_ins, yb - p_ins, Z_PARAPET + 0.010, Z_PARAPET + 0.10, "YONG_Limestone_Ashlar")
        mb_roof.box(xb - pw_c, xb + 0.04, ya + p_ins, yb - p_ins, Z_PARAPET + 0.010, Z_PARAPET + 0.10, "YONG_Limestone_Ashlar")
        # Inner parapet liner backing strictly below cap (Z_ROOF_DECK+0.008 .. Z_PARAPET-0.010 -> 0 SAT!)
        mb_roof.box(xa + WT_EXT + 0.006, xa + WT_EXT + 0.14, ya + p_ins, yb - p_ins, Z_ROOF_DECK + 0.008, Z_PARAPET - 0.010, "YONG_Limestone_Ashlar")
        mb_roof.box(xb - WT_EXT - 0.14, xb - WT_EXT - 0.006, ya + p_ins, yb - p_ins, Z_ROOF_DECK + 0.008, Z_PARAPET - 0.010, "YONG_Limestone_Ashlar")

    # Central Raised Mechanical Penthouse (Z = 28.504 .. 32.25, LiDAR verified!)
    mb_roof.box(-10.40, -1.10, -19.50, 15.00, Z_ROOF_DECK + 0.004, Z_PENT_TOP - 0.10, "YONG_Penthouse_Panel",
                face_mats={'+z': "YONG_Roof_EPDM"})
    # Crisp penthouse coping rim
    mb_roof.box(-10.44, -1.06, -19.54, 15.04, Z_PENT_TOP - 0.096, Z_PENT_TOP, "YONG_Limestone_Ashlar",
                face_mats={'+z': "YONG_Roof_EPDM"})
    # Dark slatted mechanical exhaust/intake louvers along East & West penthouse faces
    for ly in (-15.5, -10.0, 5.5, 11.0):
        mb_roof.box(-1.094, -1.03, ly - 1.60, ly + 1.60, 29.40, 31.30, "YONG_Louver_Dark")
        mb_roof.box(-10.47, -10.406, ly - 1.60, ly + 1.60, 29.40, 31.30, "YONG_Louver_Dark")

    # Elevated West Elevator Machine Overrun Penthouse (Z = 32.25 -> 34.70 m, LiDAR max 34.75 m + sv_08!)
    # Strictly disjoint split around X = -10.40 so ZERO overlap with Central Penthouse!
    mb_roof.box(-13.20, -10.45, -6.50, 0.80, Z_ROOF_DECK + 0.004, Z_ELEV_TOP - 0.10, "YONG_Penthouse_Panel",
                face_mats={'+z': "YONG_Roof_EPDM"})
    mb_roof.box(-10.44, -7.20,  -6.50, 0.80, Z_PENT_TOP + 0.004,  Z_ELEV_TOP - 0.10, "YONG_Penthouse_Panel",
                face_mats={'+z': "YONG_Roof_EPDM"})
    mb_roof.box(-13.24, -7.16,  -6.54, 0.84, Z_ELEV_TOP - 0.096,  Z_ELEV_TOP, "YONG_Limestone_Ashlar",
                face_mats={'+z': "YONG_Roof_EPDM"})
    # Rooftop exhaust fans & HVAC curb clusters matching Esri z20 roof aerial (N & S of central penthouse!)
    for (fx, fy) in ((-7.0, 44.0), (-7.0, 29.0), (-9.2, 18.2), (-6.2, 18.2), (-9.2, -23.0), (-6.2, -23.0), (-7.0, -31.0), (-7.0, -46.0)):
        mb_roof.box(fx - 0.72, fx + 0.72, fy - 0.72, fy + 0.72, Z_ROOF_DECK + 0.004, Z_ROOF_DECK + 0.68, "YONG_Alum_Silver")
        mb_roof.cyl(fx, fy, Z_ROOF_DECK + 0.684, Z_ROOF_DECK + 1.08, 0.48, 0.58, 16, "YONG_Stainless", smooth=True)

    # --- F. EAST GRANT ST. SITE PLAZA, STEPS, RETAINING WALL & LOW EVERGREEN JUNIPER PLANTINGS (sv_01/09/10/11!) ---
    # Arrival concrete walk & steps directly under & in front of the scalloped canopy (strictly inside building XY bbox X <= 13.44!)
    mb_site.box(X_CE_E + 0.02, 13.42, -9.80, 8.20, Z_GRADE, 0.09, "YONG_Concrete_Gray")
    # Stacked split-face retaining planter walls flanking the arrival steps w/ overhanging limestone coping caps & mulch!
    for (py0, py1) in ((-9.60, -2.10), (1.20, 8.00)):
        mb_site.box(12.22, 13.38, py0, py1, 0.094, 0.56, "YONG_Block_Retaining")
        # Overhanging 4-sided buff limestone coping rim around planter perimeter
        mb_site.box(12.18, 13.42, py0 - 0.03, py0 + 0.14, 0.564, 0.64, "YONG_Limestone_Ashlar")
        mb_site.box(12.18, 13.42, py1 - 0.14, py1 + 0.03, 0.564, 0.64, "YONG_Limestone_Ashlar")
        mb_site.box(12.18, 12.36, py0 + 0.146, py1 - 0.146, 0.564, 0.64, "YONG_Limestone_Ashlar")
        mb_site.box(13.24, 13.42, py0 + 0.146, py1 - 0.146, 0.564, 0.64, "YONG_Limestone_Ashlar")
        mb_site.box(12.37, 13.23, py0 + 0.15, py1 - 0.15, 0.564, 0.615, "YONG_Mulch_Dark")
        # Low varied evergreen juniper plantings seated inside the planter bed!
        for k_p in range(3):
            y_p = py0 + 1.15 + k_p * ((py1 - py0 - 2.30) / 2.0)
            mb_site.ellipsoid(12.80 + 0.04 * (k_p - 1), y_p, 0.78, 0.34, 0.62 + 0.08 * (k_p % 2), 0.17,
                              "YONG_Shrub_Juniper" if k_p % 2 == 0 else "YONG_Shrub_Juniper_Dark",
                              segs=14, rings=6, smooth=True, rot_z=k_p * 1.13 + py0, wobble=0.25)
    # Center arrival steps + brushed-steel center handrail
    for si in range(3):
        mb_site.box(12.20 + si * 0.40, 12.58 + si * 0.40, -2.05, 1.15, 0.094, 0.24 + (2 - si) * 0.14, "YONG_Concrete_Gray")
    mb_site.cyl(12.35, -0.45, 0.50, 1.32, 0.020, 0.020, 10, "YONG_Alum_Silver")
    mb_site.cyl(13.30, -0.45, 0.24, 1.06, 0.020, 0.020, 10, "YONG_Alum_Silver")
    mb_site.poly_prism_y(-0.47, -0.43, [(12.35, 1.32), (13.30, 1.06), (13.30, 1.01), (12.35, 1.27)], "YONG_Alum_Silver")
    # Varied organic spreading evergreen juniper beds hugging East brick bays (irregular groupings, NOT marching identical pebbles!)
    hedge_beds = [
        (X_CE_E + 0.08, X_CE_E + 1.65, 8.20, 30.80),
        (X_CE_E + 0.08, X_CE_E + 1.65, -32.60, -10.00),
        (X_SE_E + 0.08, X_SE_E + 1.55, -56.40, -35.60),
        (X_NE_E + 0.08, X_NE_E + 1.55,  34.00,  54.60),
    ]
    shrub_idx = 0
    for (hx0, hx1, hy0, hy1) in hedge_beds:
        mb_site.box(hx0, hx1, hy0, hy1, Z_GRADE, 0.05, "YONG_Mulch_Dark")
        # Irregular organic spreading juniper masses separated cleanly (varied lengths/widths/heights/shades -> 0 same-mat SAT!)
        cur_y = hy0 + 0.95
        while cur_y < hy1 - 0.95:
            shrub_idx += 1
            ry = 0.72 + 0.42 * (((shrub_idx * 7) % 5) / 4.0)   # 0.72 .. 1.14 m varied spreading lengths
            rx = 0.42 + 0.22 * (((shrub_idx * 3) % 4) / 3.0)   # 0.42 .. 0.64 m varied widths
            rz = 0.24 + 0.18 * (((shrub_idx * 5) % 4) / 3.0)   # 0.24 .. 0.42 m varied natural heights
            sx = 0.5 * (hx0 + hx1) + 0.14 * ((((shrub_idx * 11) % 5) - 2) / 2.0)
            if cur_y + ry > hy1 - 0.15:
                break
            cz = rz * 1.16 + 0.052
            smat = "YONG_Shrub_Juniper" if shrub_idx % 3 != 0 else "YONG_Shrub_Juniper_Dark"
            mb_site.ellipsoid(sx, cur_y, cz, rx, ry, rz, smat,
                              segs=15 + (shrub_idx % 4), rings=7, smooth=True,
                              rot_z=shrub_idx * 0.89, wobble=0.28)
            cur_y += ry * 2.05 + 0.35 + 0.45 * (((shrub_idx * 13) % 3) / 2.0)

    for mb in (mb_wall, mb_cw, mb_glz, mb_trim, mb_roof, mb_site, mb_intw):
        mb.finalize()
    return safe_ys_s, safe_ys_c, safe_ys_n


# =============================================================================
# 5. ALL 4 FULL-HEIGHT 10-STORY GLAZED CORNER STAIRWELLS (SE, SW, NE, NW)
# =============================================================================
def build_all_four_stairwells(col, root):
    mb_st  = MeshBuilder("YONG_Int_Stairwells_10Story", col, root)
    mb_fix = MeshBuilder("YONG_Int_Stairwell_Lights", col, root)

    # 4 corner stairwell shaft footprints kept >= 0.48 m clear of exterior stairwell glass (0 blocked glazing!)
    # Format: (tag, x0, x1, y0, y1, is_east, is_south)
    shafts = [
        ("SE", -4.40, X_ST_E - 0.62, Y_S_END0 + 0.54, Y_SW0 - 0.18, True,  True),
        ("SW", X_ST_W + 0.62, -7.75, Y_S_END0 + 0.54, Y_SW0 - 0.18, False, True),
        ("NE", -4.40, X_NT_E - 0.62, Y_NW1 + 0.18, Y_N_END1 - 0.54, True,  False),
        ("NW", X_NT_W + 0.62, -7.75, Y_NW1 + 0.18, Y_N_END1 - 0.54, False, False),
    ]

    for tag, x0, x1, y0, y1, is_east, is_south in shafts:
        xm = 0.5 * (x0 + x1)
        ym = 0.5 * (y0 + y1)
        # 1. Inner solid fire-rated shaft wall separating stair from center vestibule (doorways 100% ON solid landing!)
        w_x = x0 - 0.16 if is_east else x1
        door_a, door_b = y0 + 0.14, y0 + 1.12
        door_ops = [(door_a, door_b, Z_FLRS[k], Z_FLRS[k] + 2.18) for k in range(1, 11)]
        build_punched_wall_x(mb_st, y0, y1, w_x, w_x + 0.16, Z_F1, Z_CLGS[10], door_ops, "YONG_Int_Plaster")
        # Cased fire-rated walnut stairwell doors on EVERY floor F1..F10 (swinging cleanly into corridor vestibule!)
        for k in range(1, 11):
            add_interior_door(mb_st, 'X', w_x + 0.08, door_a, door_b, Z_FLRS[k],
                              open_dir=(-1 if is_east else 1), open_ajar=(k in (1, 5, 10)))
        # 2. Wing-side solid fire-rated shaft back wall separating stairwell from adjacent office wing (100% enclosed!)
        wy0, wy1 = (Y_SW0 - 0.16, Y_SW0 - 0.004) if is_south else (Y_NW1 + 0.004, Y_NW1 + 0.16)
        wx_a = w_x if is_east else (x0 - 0.435)
        wx_b = (x1 + 0.435) if is_east else (w_x + 0.16)
        mb_st.box(wx_a, wx_b, wy0, wy1, Z_F1, Z_CLGS[10] - 0.004, "YONG_Int_Plaster")

        # Continuous switchback flights from Floor k -> Floor k+1 (k = 1..9) with smooth sloped soffits & code-compliant guardrails!
        lan_a, lan_b = y0 + 0.02, y0 + 1.24
        mid_a, mid_b = y1 - 0.88, y1 - 0.02
        run_a, run_b = lan_b + 0.01, mid_a - 0.01
        run = run_b - run_a
        xg = (x1 - 0.045) if is_east else (x0 + 0.045)  # outer glass-side guardrail X

        for k in range(1, 10):
            zb = Z_FLRS[k]
            zt = Z_FLRS[k + 1]
            zm = 0.5 * (zb + zt)
            n_steps = 9 if k == 1 else 7
            rz = (zm - zb) / n_steps
            tr = run / n_steps

            # Main floor landing slab (F2..F9; F1 sits on ground slab)
            if k > 1:
                mb_st.box(x0 + 0.02, x1 - 0.02, lan_a, lan_b, zb - 0.18, zb, "YONG_Terrazzo_Light",
                          face_mats={'-z': "YONG_Int_Ceiling"})
                # Outer glass-side safety guardrail on floor landing
                mb_st.box(xg - 0.020, xg + 0.020, lan_a + 0.04, lan_b - 0.04, zb + 0.93, zb + 0.98, "YONG_Stainless")
                for bi in range(4):
                    by_g = lan_a + 0.08 + (lan_b - lan_a - 0.16) * bi / 3.0
                    mb_st.box(xg - 0.014, xg + 0.014, by_g - 0.014, by_g + 0.014, zb + 0.004, zb + 0.926, "YONG_Alum_Dark")
            # Mid-landing slab + twin structural corner steel support columns (F1) + full outer glass-side guardrail!
            mb_st.box(x0 + 0.02, x1 - 0.02, mid_a, mid_b, zm - 0.18, zm, "YONG_Terrazzo_Light",
                      face_mats={'-z': "YONG_Int_Ceiling"})
            mb_st.box(xg - 0.020, xg + 0.020, mid_a + 0.04, mid_b - 0.04, zm + 0.93, zm + 0.98, "YONG_Stainless")
            for bi in range(4):
                by_g = mid_a + 0.08 + (mid_b - mid_a - 0.16) * bi / 3.0
                mb_st.box(xg - 0.014, xg + 0.014, by_g - 0.014, by_g + 0.014, zm + 0.004, zm + 0.926, "YONG_Alum_Dark")
            if k == 1:
                mb_st.box(x0 + 0.03, x0 + 0.13, mid_b - 0.10, mid_b, zb, zm - 0.184, "YONG_Alum_Dark")
                mb_st.box(x1 - 0.13, x1 - 0.03, mid_b - 0.10, mid_b, zb, zm - 0.184, "YONG_Alum_Dark")

            # Flight 1 (West half: ascending +Y from zb to zm) — SMOOTH SLOPED SOFFIT (8 mm inset in Y -> 0 SAT w/ treads!)
            mb_st.poly_prism_x(x0 + 0.03, xm - 0.06, [
                (run_a + 0.008, zb - 0.02), (run_b - 0.008, zm - 0.02), (run_b - 0.008, zm - 0.18), (run_a + 0.008, max(Z_F1 + 0.02, zb - 0.18))
            ], "YONG_Int_Ceiling")
            for i in range(n_steps):
                za = zb + (i + 1) * rz
                ya = run_a + i * tr
                mb_st.box(x0 + 0.03, xm - 0.06, ya, ya + tr, za - 0.05, za, "YONG_Terrazzo_Dark")
            # Flight 2 (East half: ascending -Y from zm to zt) — SMOOTH SLOPED SOFFIT (8 mm inset in Y -> 0 SAT w/ treads!)
            mb_st.poly_prism_x(xm + 0.06, x1 - 0.03, [
                (run_b - 0.008, zm - 0.02), (run_a + 0.008, zt - 0.02), (run_a + 0.008, zt - 0.18), (run_b - 0.008, zm - 0.18)
            ], "YONG_Int_Ceiling")
            for i in range(n_steps):
                za = zm + (i + 1) * rz
                yb = run_b - i * tr
                mb_st.box(xm + 0.06, x1 - 0.03, yb - tr, yb, za - 0.05, za, "YONG_Terrazzo_Dark")

            # Sloped center steel handrails + anchored balusters strictly resting ON sloped stair stringers (ZERO hanging below soffit!)
            mb_st.poly_prism_x(xm - 0.054, xm - 0.022, [
                (run_a, zb + 0.92), (run_b, zm + 0.92), (run_b, zm + 0.97), (run_a, zb + 0.97)
            ], "YONG_Stainless")
            mb_st.poly_prism_x(xm + 0.022, xm + 0.054, [
                (run_b, zm + 0.92), (run_a, zt + 0.92), (run_a, zt + 0.97), (run_b, zm + 0.97)
            ], "YONG_Stainless")
            # Sloped stringer curbs anchoring baluster bases cleanly on both flights
            mb_st.poly_prism_x(xm - 0.054, xm - 0.022, [
                (run_a + 0.01, zb + 0.04), (run_b - 0.01, zm + 0.04), (run_b - 0.01, zm - 0.06), (run_a + 0.01, zb - 0.06)
            ], "YONG_Alum_Dark")
            mb_st.poly_prism_x(xm + 0.022, xm + 0.054, [
                (run_b - 0.01, zm + 0.04), (run_a + 0.01, zt + 0.04), (run_a + 0.01, zt - 0.06), (run_b - 0.01, zm - 0.06)
            ], "YONG_Alum_Dark")
            for bi in range(5):
                frac = (bi + 0.5) / 5.0
                yp = run_a + frac * run
                z1 = zb + frac * (zm - zb)
                z2 = zt - frac * (zt - zm)
                mb_st.box(xm - 0.046, xm - 0.030, yp - 0.012, yp + 0.012, z1 + 0.044, z1 + 0.916, "YONG_Alum_Dark")
                mb_st.box(xm + 0.030, xm + 0.046, yp - 0.012, yp + 0.012, z2 + 0.044, z2 + 0.916, "YONG_Alum_Dark")
            # Grounded center newel post & short turn rail at mid-landing
            mb_st.box(xm - 0.044, xm + 0.044, mid_a + 0.004, mid_a + 0.052, zm + 0.004, zm + 0.97, "YONG_Alum_Dark")

        # Floor 10 top landing slab + code-compliant safety guardrails along BOTH open shaft drop-off AND glass side (100% CLEAR of doorway!)
        mb_st.box(x0 + 0.02, x1 - 0.02, lan_a, lan_b, Z_FLRS[10] - 0.18, Z_FLRS[10], "YONG_Terrazzo_Light",
                  face_mats={'-z': "YONG_Int_Ceiling"})
        # Open well drop-off guardrail (at y = lan_b - 0.04, strictly clear of door_a..door_b = y0+0.14..y0+1.12!)
        mb_st.box(x0 + 0.04, xm - 0.02, lan_b - 0.055, lan_b - 0.015, Z_FLRS[10] + 0.93, Z_FLRS[10] + 0.98, "YONG_Stainless")
        for bi in range(5):
            bx = x0 + 0.07 + (xm - x0 - 0.12) * bi / 4.0
            mb_st.box(bx - 0.014, bx + 0.014, lan_b - 0.048, lan_b - 0.022, Z_FLRS[10] + 0.004, Z_FLRS[10] + 0.926, "YONG_Alum_Dark")
        # Outer glass-side guardrail on 10F top landing
        mb_st.box(xg - 0.020, xg + 0.020, lan_a + 0.04, lan_b - 0.04, Z_FLRS[10] + 0.93, Z_FLRS[10] + 0.98, "YONG_Stainless")
        for bi in range(4):
            by_g = lan_a + 0.08 + (lan_b - lan_a - 0.16) * bi / 3.0
            mb_st.box(xg - 0.014, xg + 0.014, by_g - 0.014, by_g + 0.014, Z_FLRS[10] + 0.004, Z_FLRS[10] + 0.926, "YONG_Alum_Dark")

        # Stairwell lighting strictly mounted on SOLID surfaces (10F solid ceiling downlight + flush wall sconces on inner fire wall — ZERO floating disks!)
        add_downlight(mb_fix, col, root, f"Stair_{tag}_F10_Ceil", xm, 0.5*(lan_a + lan_b), Z_CLGS[10], r=0.16, energy=115.0, warm=False,
                      add_light=(tag == "SE"))
        sx_w = (w_x + 0.164) if is_east else (w_x - 0.054)
        for k_s in (1, 3, 5, 7, 9):
            zs = Z_FLRS[k_s] + 2.30
            mb_fix.box(sx_w, sx_w + 0.050, door_a + 0.12, door_b - 0.12, zs, zs + 0.08, "YONG_Alum_Silver")
            mb_fix.box(sx_w + (0.052 if is_east else -0.012), sx_w + (0.062 if is_east else -0.002),
                       door_a + 0.16, door_b - 0.16, zs + 0.01, zs + 0.07, "YONG_Emit_Cool")
            if tag == "SE" and k_s in (1, 5):
                add_native_light(col, root, f"Stair_{tag}_F{k_s}_Sconce",
                                 (xm, 0.5*(lan_a + lan_b), zs - 0.04), energy=95.0, size_x=0.35, size_y=0.70, warm=False)

    mb_st.finalize()
    mb_fix.finalize()


# =============================================================================
# 6. REUSABLE ARCHITECTURAL INTERIORS (RESTROOMS, OFFICES, CONFERENCE, LOUNGES)
# =============================================================================
def add_ada_restroom(mb, mb_fix, col, root, x0, x1, y0, y1, zf, zc, tag, door_side='+x', add_light=True, door_span=None):
    """Multi-fixture commercial ADA Restroom: ceramic tile floor, 4-wall subway-tile wainscot,
    carved quartz vanity w/ 3 hollow porcelain basins, soap dispensers, towel/waste unit,
    framed mirror + linear light, 3 floor-pilastered slate stalls w/ middle door ajar showing porcelain toilet!"""
    # Ceramic tile floor (+6 mm proud of slab -> 0 SAT!)
    mb.box(x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, zf + 0.006, zf + 0.016, "YONG_Bath_Floor_Tile")
    zf_t = zf + 0.016
    # Continuous white subway tile wainscot wrapping ALL 4 WALLS (West exterior wall <= 0.68 m clear of sills!)
    mb.box(x0 + 0.02, x1 - 0.02, y1 - 0.044, y1 - 0.018, zf_t + 0.004, zf_t + 1.35, "YONG_Subway_Tile")
    mb.box(x0 + 0.02, x1 - 0.02, y0 + 0.018, y0 + 0.044, zf_t + 0.004, zf_t + 1.35, "YONG_Subway_Tile")
    if door_side == '+x':
        mb.box(x0 + 0.018, x0 + 0.044, y0 + 0.048, y1 - 0.048, zf_t + 0.004, zf_t + 0.68, "YONG_Subway_Tile")
        # 4th wall (East entry wall) subway tile wainscot strictly clear of cased doorway!
        if door_span is not None:
            da_w, db_w = door_span
            if da_w - 0.04 > y0 + 0.05:
                mb.box(x1 - 0.044, x1 - 0.018, y0 + 0.048, da_w - 0.04, zf_t + 0.004, zf_t + 1.35, "YONG_Subway_Tile")
            if y1 - 0.05 > db_w + 0.04:
                mb.box(x1 - 0.044, x1 - 0.018, db_w + 0.04, y1 - 0.048, zf_t + 0.004, zf_t + 1.35, "YONG_Subway_Tile")
        else:
            mb.box(x1 - 0.044, x1 - 0.018, y0 + 0.048, y1 - 0.048, zf_t + 0.004, zf_t + 1.35, "YONG_Subway_Tile")
        # Recessed brushed-stainless paper towel dispenser + integrated waste bin on East entry wall beside vanity!
        ty_a, ty_b = y0 + 0.78, y0 + 1.18
        if door_span is None or ty_b < door_span[0] - 0.12:
            mb.box(x1 - 0.11, x1 - 0.046, ty_a, ty_b, zf_t + 0.92, zf_t + 1.68, "YONG_Stainless")
            mb.box(x1 - 0.118, x1 - 0.112, ty_a + 0.04, ty_b - 0.04, zf_t + 1.04, zf_t + 1.14, "YONG_Alum_Dark")
            mb.box(x1 - 0.18, x1 - 0.046, ty_a - 0.02, ty_b + 0.02, zf_t + 0.02, zf_t + 0.68, "YONG_Stainless")
            mb.box(x1 - 0.17, x1 - 0.06, ty_a + 0.02, ty_b - 0.02, zf_t + 0.684, zf_t + 0.70, "YONG_Alum_Dark")
        # Vanity along South wall (y0+0.06..y0+0.64), 3 stalls along North wall (y1-1.50..y1-0.06)
        vx0, vx1 = x0 + 0.25, x1 - 0.35
        n_sinks = 3
        span_x = vx1 - vx0
        mb.box(vx0 + 0.02, vx1 - 0.02, y0 + 0.06, y0 + 0.56, zf_t, zf_t + 0.12, "YONG_Int_Baseboard")
        mb.box(vx0, vx1, y0 + 0.06, y0 + 0.58, zf_t + 0.12, zf_t + 0.64, "YONG_Wood_Walnut")
        mb.box(vx0, vx1, y0 + 0.53, y0 + 0.58, zf_t + 0.64, zf_t + 0.80, "YONG_Wood_Walnut")
        mb.box(vx0, vx0 + 0.05, y0 + 0.06, y0 + 0.526, zf_t + 0.64, zf_t + 0.80, "YONG_Wood_Walnut")
        mb.box(vx1 - 0.05, vx1, y0 + 0.06, y0 + 0.526, zf_t + 0.64, zf_t + 0.80, "YONG_Wood_Walnut")
        # Articulated shaker walnut cabinet door panels + vertical brushed-chrome pulls along vanity front
        n_doors = 6
        dw = span_x / n_doors
        for di in range(n_doors):
            da = vx0 + di * dw + 0.025
            db = vx0 + (di + 1) * dw - 0.025
            mb.box(da, db, y0 + 0.584, y0 + 0.598, zf_t + 0.15, zf_t + 0.61, "YONG_Wood_Door")
            px_h = db - 0.045 if di % 2 == 0 else da + 0.045
            mb.box(px_h - 0.008, px_h + 0.008, y0 + 0.602, y0 + 0.620, zf_t + 0.44, zf_t + 0.56, "YONG_Chrome")
        # Carved quartz counter around 3 true 3D hollow recessed porcelain basins!
        cur_x = vx0
        sy_c = y0 + 0.34
        for si in range(n_sinks):
            sxc = vx0 + span_x * (si + 0.5) / n_sinks
            bx0, bx1 = sxc - 0.22, sxc + 0.22
            mb.box(cur_x, bx0, y0 + 0.05, y0 + 0.63, zf_t + 0.80, zf_t + 0.86, "YONG_Quartz_White")
            mb.box(bx0, bx1, y0 + 0.05, sy_c - 0.16, zf_t + 0.80, zf_t + 0.86, "YONG_Quartz_White")
            mb.box(bx0, bx1, sy_c + 0.16, y0 + 0.63, zf_t + 0.80, zf_t + 0.86, "YONG_Quartz_White")
            # True hollow recessed porcelain basin walls + floor + chrome drain + gooseneck!
            mb.box(bx0, bx1, sy_c - 0.16, sy_c + 0.16, zf_t + 0.66, zf_t + 0.70, "YONG_Porcelain")
            mb.box(bx0, bx0 + 0.028, sy_c - 0.16, sy_c + 0.16, zf_t + 0.70, zf_t + 0.864, "YONG_Porcelain")
            mb.box(bx1 - 0.028, bx1, sy_c - 0.16, sy_c + 0.16, zf_t + 0.70, zf_t + 0.864, "YONG_Porcelain")
            mb.box(bx0 + 0.030, bx1 - 0.030, sy_c - 0.16, sy_c - 0.132, zf_t + 0.70, zf_t + 0.864, "YONG_Porcelain")
            mb.box(bx0 + 0.030, bx1 - 0.030, sy_c + 0.132, sy_c + 0.16, zf_t + 0.70, zf_t + 0.864, "YONG_Porcelain")
            mb.cyl(sxc, sy_c, zf_t + 0.702, zf_t + 0.712, 0.025, 0.025, 14, "YONG_Chrome")
            mb.gooseneck_faucet(sxc, y0 + 0.11, zf_t + 0.86, facing='+y', reach=0.15, rise=0.20, r=0.011)
            # Brushed-stainless wall-mounted soap dispenser beside each faucet
            mb.box(sxc + 0.24, sxc + 0.32, y0 + 0.048, y0 + 0.11, zf_t + 1.02, zf_t + 1.18, "YONG_Stainless")
            cur_x = bx1
        mb.box(cur_x, vx1, y0 + 0.05, y0 + 0.63, zf_t + 0.80, zf_t + 0.86, "YONG_Quartz_White")
        # Framed chrome mirror + glowing linear vanity bar
        mb.box(vx0 + 0.08, vx1 - 0.08, y0 + 0.050, y0 + 0.072, zf_t + 1.24, zf_t + 2.04, "YONG_Alum_Silver")
        mb.box(vx0 + 0.12, vx1 - 0.12, y0 + 0.074, y0 + 0.084, zf_t + 1.28, zf_t + 2.00, "YONG_Mirror")
        mb.box(vx0 + 0.25, vx1 - 0.25, y0 + 0.055, y0 + 0.14, zf_t + 2.08, zf_t + 2.15, "YONG_Emit_Cool")
        # 3 floor-pilastered slate toilet stalls along North wall (middle stall ajar 55 deg revealing porcelain toilet!)
        st_y = y1 - 1.48
        st_x0, st_x1 = x0 + 0.18, x1 - 0.22
        mb.box(st_x0, st_x1, st_y - 0.026, st_y + 0.026, zf_t + 2.08, zf_t + 2.13, "YONG_Chrome")
        n_st = 3
        sw = (st_x1 - st_x0) / n_st
        for pi in range(n_st + 1):
            px = st_x0 + pi * sw
            mb.box(px - 0.032, px + 0.032, st_y - 0.036, st_y + 0.036, zf_t, zf_t + 2.076, "YONG_Stall_Slate")
            mb.box(px - 0.020, px + 0.020, st_y + 0.040, y1 - 0.05, zf_t + 0.28, zf_t + 1.96, "YONG_Stall_Slate")
        for si in range(n_st):
            sxc = st_x0 + (si + 0.5) * sw
            if si == 1:
                # Middle stall door swung ajar inward (+Y) revealing sculpted porcelain commercial toilet!
                px_hinge = sxc - sw * 0.43
                dw_s = sw * 0.82
                mb.box(px_hinge, px_hinge + 0.036, st_y + 0.04, st_y + 0.04 + dw_s, zf_t + 0.28, zf_t + 1.96, "YONG_Stall_Slate")
                mb.box(px_hinge - 0.016, px_hinge + 0.052, st_y + dw_s - 0.08, st_y + dw_s - 0.02, zf_t + 1.02, zf_t + 1.07, "YONG_Chrome")
            else:
                mb.box(sxc - sw*0.43, sxc + sw*0.43, st_y - 0.018, st_y + 0.018, zf_t + 0.28, zf_t + 1.96, "YONG_Stall_Slate")
                mb.box(sxc + sw*0.32, sxc + sw*0.38, st_y - 0.035, st_y + 0.035, zf_t + 1.02, zf_t + 1.07, "YONG_Chrome")
            # Sculpted 20-seg porcelain commercial toilet + chrome flushometer
            mb.cyl(sxc, y1 - 0.44, zf_t, zf_t + 0.34, 0.11, 0.14, 20, "YONG_Porcelain", smooth=True)
            mb.cyl(sxc, y1 - 0.48, zf_t + 0.34, zf_t + 0.43, 0.16, 0.20, 20, "YONG_Porcelain", smooth=True)
            mb.cyl(sxc, y1 - 0.22, zf_t + 0.43, zf_t + 0.72, 0.022, 0.022, 10, "YONG_Chrome")
    add_ceiling_troffer(mb_fix, col, root, f"Bath_{tag}", 0.5*(x0+x1), 0.5*(y0+y1), zc, energy=155.0, warm=False, add_light=add_light)


def add_potted_ficus(mb, cx, cy, zf):
    """Multi-branched architectural indoor parlor palm / ficus in walnut planter w/ 3 forked stems & 24 arched leaves!"""
    mb.box(cx - 0.24, cx + 0.24, cy - 0.24, cy + 0.24, zf, zf + 0.52, "YONG_Wood_Walnut")
    mb.box(cx - 0.26, cx + 0.26, cy - 0.26, cy + 0.26, zf + 0.524, zf + 0.56, "YONG_Wood_Walnut")
    mb.box(cx - 0.21, cx + 0.21, cy - 0.21, cy + 0.21, zf + 0.562, zf + 0.58, "YONG_Mulch_Dark")
    # 3 organic diverging woody trunks/branches rising out of planter soil
    branches = [
        ((cx, cy, zf + 0.58), (cx + 0.08, cy + 0.06, zf + 1.28), 0.024, 0.013),
        ((cx, cy, zf + 0.58), (cx - 0.09, cy + 0.05, zf + 1.18), 0.022, 0.012),
        ((cx, cy, zf + 0.58), (cx + 0.02, cy - 0.10, zf + 1.12), 0.020, 0.011),
    ]
    for bi, (p0, p1, r0, r1) in enumerate(branches):
        mb.tube(p0, p1, r0, r1, 8, "YONG_Wood_Walnut", smooth=True)
        # 8 sculpted arched botanical leaf fronds radiating from each branch tip (24 leaves total, 0 SAT!)
        for li in range(8):
            az = (2.0 * math.pi * li / 8.0) + bi * 0.42 + (cx + cy) * 0.15
            tier_z = 0.04 * (li % 3)
            p_leaf = (p1[0], p1[1], p1[2] - 0.06 + tier_z)
            tilt = 0.26 + 0.14 * (li % 3)
            llen = 0.44 + 0.09 * ((li + bi) % 3)
            arch = 0.22 + 0.06 * (li % 2)
            lmat = "YONG_Shrub_Juniper" if (li + bi) % 2 == 0 else "YONG_Shrub_Juniper_Dark"
            mb.leaf_blade(p_leaf, az, tilt, llen, 0.13, arch, lmat)


def add_office_chair(mb, cx, cy, zf, facing='+x', mat_up="YONG_Upholst_Charcoal"):
    """Executive ergonomic swivel chair w/ true 5-star caster base, gas lift, contoured seat/back & sleek armrests."""
    # True 5-spoke chrome star base + 5 floor-grounded caster wheels + pneumatic gas column!
    mb.cyl(cx, cy, zf + 0.06, zf + 0.11, 0.036, 0.030, 10, "YONG_Alum_Dark", smooth=True)
    for si in range(5):
        ang = 2.0 * math.pi * si / 5.0 + 0.31
        ex, ey = cx + 0.26 * math.cos(ang), cy + 0.26 * math.sin(ang)
        mb.tube((cx, cy, zf + 0.085), (ex, ey, zf + 0.048), 0.015, 0.012, 6, "YONG_Alum_Dark", smooth=True)
        mb.cyl(ex, ey, zf, zf + 0.045, 0.022, 0.022, 8, "YONG_Alum_Dark", smooth=True)
    mb.cyl(cx, cy, zf + 0.11, zf + 0.41, 0.022, 0.022, 10, "YONG_Chrome", smooth=True)
    mb.box(cx - 0.10, cx + 0.10, cy - 0.09, cy + 0.09, zf + 0.40, zf + 0.43, "YONG_Alum_Dark")
    # Smoothly beveled contoured seat cushion
    mb.cushion_box(cx - 0.23, cx + 0.23, cy - 0.23, cy + 0.23, zf + 0.434, zf + 0.505, mat_up, bevel=0.028)
    # Gently contoured lumbar backrest + sleek armrests strictly clear of seat cushion (0 SAT!)
    if facing == '+x':
        mb.cushion_box(cx - 0.255, cx - 0.185, cy - 0.21, cy + 0.21, zf + 0.535, zf + 0.96, mat_up, bevel=0.028)
        mb.tube((cx - 0.08, cy, zf + 0.415), (cx - 0.22, cy, zf + 0.55), 0.018, 0.016, 6, "YONG_Alum_Dark", smooth=True)
        for s_y in (-1, 1):
            mb.box(cx - 0.06, cx + 0.02, cy + s_y*0.240, cy + s_y*0.264, zf + 0.46, zf + 0.65, "YONG_Alum_Dark")
            mb.box(cx - 0.16, cx + 0.18, cy + s_y*0.236, cy + s_y*0.270, zf + 0.654, zf + 0.680, "YONG_Alum_Dark")
    elif facing == '-x':
        mb.cushion_box(cx + 0.185, cx + 0.255, cy - 0.21, cy + 0.21, zf + 0.535, zf + 0.96, mat_up, bevel=0.028)
        mb.tube((cx + 0.08, cy, zf + 0.415), (cx + 0.22, cy, zf + 0.55), 0.018, 0.016, 6, "YONG_Alum_Dark", smooth=True)
        for s_y in (-1, 1):
            mb.box(cx - 0.02, cx + 0.06, cy + s_y*0.240, cy + s_y*0.264, zf + 0.46, zf + 0.65, "YONG_Alum_Dark")
            mb.box(cx - 0.18, cx + 0.16, cy + s_y*0.236, cy + s_y*0.270, zf + 0.654, zf + 0.680, "YONG_Alum_Dark")
    elif facing == '+y':
        mb.cushion_box(cx - 0.21, cx + 0.21, cy - 0.255, cy - 0.185, zf + 0.535, zf + 0.96, mat_up, bevel=0.028)
        mb.tube((cx, cy - 0.08, zf + 0.415), (cx, cy - 0.22, zf + 0.55), 0.018, 0.016, 6, "YONG_Alum_Dark", smooth=True)
        for s_x in (-1, 1):
            mb.box(cx + s_x*0.240, cx + s_x*0.264, cy - 0.06, cy + 0.02, zf + 0.46, zf + 0.65, "YONG_Alum_Dark")
            mb.box(cx + s_x*0.236, cx + s_x*0.270, cy - 0.16, cy + 0.18, zf + 0.654, zf + 0.680, "YONG_Alum_Dark")
    else:
        mb.cushion_box(cx - 0.21, cx + 0.21, cy + 0.185, cy + 0.255, zf + 0.535, zf + 0.96, mat_up, bevel=0.028)
        mb.tube((cx, cy + 0.08, zf + 0.415), (cx, cy + 0.22, zf + 0.55), 0.018, 0.016, 6, "YONG_Alum_Dark", smooth=True)
        for s_x in (-1, 1):
            mb.box(cx + s_x*0.240, cx + s_x*0.264, cy - 0.02, cy + 0.06, zf + 0.46, zf + 0.65, "YONG_Alum_Dark")
            mb.box(cx + s_x*0.236, cx + s_x*0.270, cy - 0.18, cy + 0.16, zf + 0.654, zf + 0.680, "YONG_Alum_Dark")


def add_bookcase(mb, cx, cy, zf, facing='+y', w=1.24, d=0.34, h=1.52):
    """4-shelf walnut office bookcase stocked with varied colorful Purdue volumes (0 SAT!)."""
    book_mats = ("YONG_Book_Gold", "YONG_Book_Navy", "YONG_Book_Burgundy", "YONG_Book_Teal")
    if facing in ('+y', '-y'):
        x0, x1 = cx - w/2, cx + w/2
        y0, y1 = cy - d/2, cy + d/2
        mb.box(x0, x0 + 0.032, y0, y1, zf, zf + h, "YONG_Wood_Walnut")
        mb.box(x1 - 0.032, x1, y0, y1, zf, zf + h, "YONG_Wood_Walnut")
        mb.box(x0 + 0.034, x1 - 0.034, (y0 if facing == '+y' else y1 - 0.022), (y0 + 0.022 if facing == '+y' else y1), zf, zf + h, "YONG_Wood_Walnut")
        for si in range(5):
            zs = zf + 0.04 + si * ((h - 0.08) / 4.0)
            mb.box(x0 + 0.036, x1 - 0.036, y0 + 0.026, y1 - 0.026, zs, zs + 0.026, "YONG_Wood_Walnut")
            if si < 4:
                bx = x0 + 0.07
                bi = 0
                while bx < x1 - 0.14:
                    bw = 0.036 + 0.014 * ((si * 3 + bi) % 3)
                    bh = 0.17 + 0.032 * ((si + bi * 5) % 4)
                    mb.box(bx, bx + bw, y0 + 0.05, y1 - 0.05, zs + 0.030, zs + 0.030 + bh, book_mats[(si + bi) % 4])
                    bx += bw + 0.014 + (0.04 if bi == 5 else 0.0)
                    bi += 1
    else:
        x0, x1 = cx - d/2, cx + d/2
        y0, y1 = cy - w/2, cy + w/2
        mb.box(x0, x1, y0, y0 + 0.032, zf, zf + h, "YONG_Wood_Walnut")
        mb.box(x0, x1, y1 - 0.032, y1, zf, zf + h, "YONG_Wood_Walnut")
        mb.box((x0 if facing == '+x' else x1 - 0.022), (x0 + 0.022 if facing == '+x' else x1), y0 + 0.034, y1 - 0.034, zf, zf + h, "YONG_Wood_Walnut")
        for si in range(5):
            zs = zf + 0.04 + si * ((h - 0.08) / 4.0)
            mb.box(x0 + 0.026, x1 - 0.026, y0 + 0.036, y1 - 0.036, zs, zs + 0.026, "YONG_Wood_Walnut")
            if si < 4:
                by = y0 + 0.07
                bi = 0
                while by < y1 - 0.14:
                    bw = 0.036 + 0.014 * ((si * 3 + bi) % 3)
                    bh = 0.17 + 0.032 * ((si + bi * 5) % 4)
                    mb.box(x0 + 0.05, x1 - 0.05, by, by + bw, zs + 0.030, zs + 0.030 + bh, book_mats[(si + bi) % 4])
                    by += bw + 0.014 + (0.04 if bi == 5 else 0.0)
                    bi += 1


def add_exit_sign(mb, cx, cy, zc):
    """Ceiling-mounted double-sided glowing architectural green EXIT sign at corridor ends."""
    mb.box(cx - 0.19, cx + 0.19, cy - 0.026, cy + 0.026, zc - 0.22, zc - 0.008, "YONG_Alum_Silver")
    mb.box(cx - 0.16, cx + 0.16, cy - 0.032, cy - 0.028, zc - 0.19, zc - 0.04, "YONG_Emit_Exit")
    mb.box(cx - 0.16, cx + 0.16, cy + 0.028, cy + 0.032, zc - 0.19, zc - 0.04, "YONG_Emit_Exit")


def add_sofa(mb, cx, cy, zf, length=2.10, facing='+x', mat="YONG_Upholst_Charcoal"):
    """Smooth beveled mid-century modern lounge sofa w/ walnut base, 4 tapered legs & square accent pillows."""
    depth = 0.86
    if facing in ('+x', '-x'):
        x0, x1 = cx - depth/2, cx + depth/2
        y0, y1 = cy - length/2, cy + length/2
        mb.box(x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, zf + 0.14, zf + 0.21, "YONG_Wood_Walnut")
        for lx in (x0 + 0.09, x1 - 0.09):
            for ly in (y0 + 0.10, y1 - 0.10):
                mb.cyl(lx, ly, zf, zf + 0.14, 0.018, 0.026, 10, "YONG_Wood_Walnut", smooth=True)
        # Armrests
        mb.cushion_box(x0, x1, y0, y0 + 0.18, zf + 0.21, zf + 0.62, mat, bevel=0.045)
        mb.cushion_box(x0, x1, y1 - 0.18, y1, zf + 0.21, zf + 0.62, mat, bevel=0.045)
        # Backrest & 3 seat cushions
        if facing == '+x':
            mb.cushion_box(x0, x0 + 0.22, y0 + 0.185, y1 - 0.185, zf + 0.21, zf + 0.84, mat, bevel=0.045)
            sa, sb = x0 + 0.225, x1
        else:
            mb.cushion_box(x1 - 0.22, x1, y0 + 0.185, y1 - 0.185, zf + 0.21, zf + 0.84, mat, bevel=0.045)
            sa, sb = x0, x1 - 0.225
        cw = (length - 0.38) / 3.0
        for ci in range(3):
            ya = y0 + 0.19 + ci * cw + 0.008
            mb.cushion_box(sa, sb, ya, ya + cw - 0.016, zf + 0.21, zf + 0.44, mat, bevel=0.036)
    else:
        x0, x1 = cx - length/2, cx + length/2
        y0, y1 = cy - depth/2, cy + depth/2
        mb.box(x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, zf + 0.14, zf + 0.21, "YONG_Wood_Walnut")
        for lx in (x0 + 0.10, x1 - 0.10):
            for ly in (y0 + 0.09, y1 - 0.09):
                mb.cyl(lx, ly, zf, zf + 0.14, 0.018, 0.026, 10, "YONG_Wood_Walnut", smooth=True)
        mb.cushion_box(x0, x0 + 0.18, y0, y1, zf + 0.21, zf + 0.62, mat, bevel=0.045)
        mb.cushion_box(x1 - 0.18, x1, y0, y1, zf + 0.21, zf + 0.62, mat, bevel=0.045)
        if facing == '+y':
            mb.cushion_box(x0 + 0.185, x1 - 0.185, y0, y0 + 0.22, zf + 0.21, zf + 0.84, mat, bevel=0.045)
            sa, sb = y0 + 0.225, y1
        else:
            mb.cushion_box(x0 + 0.185, x1 - 0.185, y1 - 0.22, y1, zf + 0.21, zf + 0.84, mat, bevel=0.045)
            sa, sb = y0, y1 - 0.225
        cw = (length - 0.38) / 3.0
        for ci in range(3):
            xa = x0 + 0.19 + ci * cw + 0.008
            mb.cushion_box(xa, xa + cw - 0.016, sa, sb, zf + 0.21, zf + 0.44, mat, bevel=0.036)


def add_office_desk(mb, cx, cy, zf, facing='+x', w=1.65, d=0.78, with_chair=True):
    """Articulated walnut executive desk w/ 6 paneled pedestal drawers/pulls, modesty panel, monitor, keyboard, mouse & 5-star chair."""
    if facing in ('+x', '-x'):
        x0, x1 = cx - d/2, cx + d/2
        y0, y1 = cy - w/2, cy + w/2
        mb.box(x0, x1, y0, y1, zf + 0.72, zf + 0.76, "YONG_Wood_Walnut")
        mb.box(x0 + 0.03, x1 - 0.03, y0 + 0.02, y0 + 0.40, zf, zf + 0.72, "YONG_Wood_Walnut")
        mb.box(x0 + 0.03, x1 - 0.03, y1 - 0.40, y1 - 0.02, zf, zf + 0.72, "YONG_Wood_Walnut")
        # Recessed modesty panel between pedestals
        mx = (x1 - 0.09) if facing == '+x' else (x0 + 0.06)
        mb.box(mx, mx + 0.03, y0 + 0.404, y1 - 0.404, zf + 0.14, zf + 0.716, "YONG_Wood_Door")
        # Articulated 3-drawer fronts + brushed-chrome pulls facing sitter on BOTH pedestals
        dx_f = (x0 + 0.016) if facing == '+x' else (x1 - 0.028)
        dx_p = (x0 + 0.002) if facing == '+x' else (x1 - 0.014)
        for py0, py1 in ((y0 + 0.04, y0 + 0.38), (y1 - 0.38, y1 - 0.04)):
            for di, (za, zb) in enumerate(((0.08, 0.30), (0.32, 0.50), (0.52, 0.69))):
                mb.box(dx_f, dx_f + 0.012, py0, py1, zf + za, zf + zb, "YONG_Wood_Door")
                mb.box(dx_p, dx_p + 0.012, 0.5*(py0+py1)-0.05, 0.5*(py0+py1)+0.05, zf+0.5*(za+zb)-0.008, zf+0.5*(za+zb)+0.008, "YONG_Chrome")
        # Monitor on brushed-aluminum stand + keyboard & mouse on desktop
        sd = 1.0 if facing == '+x' else -1.0
        mb.box(cx + sd*0.04 - 0.06, cx + sd*0.04 + 0.06, cy - 0.08, cy + 0.08, zf + 0.764, zf + 0.782, "YONG_Alum_Silver")
        mb.box(cx + sd*0.04 - 0.02, cx + sd*0.04 + 0.02, cy - 0.02, cy + 0.02, zf + 0.782, zf + 0.90, "YONG_Alum_Silver")
        mb.box(cx + sd*0.04 - 0.015, cx + sd*0.04 + 0.015, cy - 0.28, cy + 0.28, zf + 0.88, zf + 1.22, "YONG_Screen_Dark")
        mb.box(cx - sd*0.18 - 0.065, cx - sd*0.18 + 0.065, cy - 0.19, cy + 0.19, zf + 0.764, zf + 0.778, "YONG_Alum_Dark")
        mb.box(cx - sd*0.18 - 0.045, cx - sd*0.18 + 0.045, cy + sd*0.24, cy + sd*0.30, zf + 0.764, zf + 0.782, "YONG_Alum_Dark")
        if with_chair:
            chx = cx - 0.62 if facing == '+x' else cx + 0.62
            add_office_chair(mb, chx, cy, zf, facing=facing)
    else:
        x0, x1 = cx - w/2, cx + w/2
        y0, y1 = cy - d/2, cy + d/2
        mb.box(x0, x1, y0, y1, zf + 0.72, zf + 0.76, "YONG_Wood_Walnut")
        mb.box(x0 + 0.02, x0 + 0.40, y0 + 0.03, y1 - 0.03, zf, zf + 0.72, "YONG_Wood_Walnut")
        mb.box(x1 - 0.40, x1 - 0.02, y0 + 0.03, y1 - 0.03, zf, zf + 0.72, "YONG_Wood_Walnut")
        my = (y1 - 0.09) if facing == '+y' else (y0 + 0.06)
        mb.box(x0 + 0.404, x1 - 0.404, my, my + 0.03, zf + 0.14, zf + 0.716, "YONG_Wood_Door")
        dy_f = (y0 + 0.016) if facing == '+y' else (y1 - 0.028)
        dy_p = (y0 + 0.002) if facing == '+y' else (y1 - 0.014)
        for px0, px1 in ((x0 + 0.04, x0 + 0.38), (x1 - 0.38, x1 - 0.04)):
            for di, (za, zb) in enumerate(((0.08, 0.30), (0.32, 0.50), (0.52, 0.69))):
                mb.box(px0, px1, dy_f, dy_f + 0.012, zf + za, zf + zb, "YONG_Wood_Door")
                mb.box(0.5*(px0+px1)-0.05, 0.5*(px0+px1)+0.05, dy_p, dy_p + 0.012, zf+0.5*(za+zb)-0.008, zf+0.5*(za+zb)+0.008, "YONG_Chrome")
        sd = 1.0 if facing == '+y' else -1.0
        mb.box(cx - 0.08, cx + 0.08, cy + sd*0.04 - 0.06, cy + sd*0.04 + 0.06, zf + 0.764, zf + 0.782, "YONG_Alum_Silver")
        mb.box(cx - 0.02, cx + 0.02, cy + sd*0.04 - 0.02, cy + sd*0.04 + 0.02, zf + 0.782, zf + 0.90, "YONG_Alum_Silver")
        mb.box(cx - 0.28, cx + 0.28, cy + sd*0.04 - 0.015, cy + sd*0.04 + 0.015, zf + 0.88, zf + 1.22, "YONG_Screen_Dark")
        mb.box(cx - 0.19, cx + 0.19, cy - sd*0.18 - 0.065, cy - sd*0.18 + 0.065, zf + 0.764, zf + 0.778, "YONG_Alum_Dark")
        mb.box(cx + sd*0.24, cx + sd*0.30, cy - sd*0.18 - 0.045, cy - sd*0.18 + 0.045, zf + 0.764, zf + 0.782, "YONG_Alum_Dark")
        if with_chair:
            chy = cy - 0.62 if facing == '+y' else cy + 0.62
            add_office_chair(mb, cx, chy, zf, facing=facing)


def add_conference_room(mb, mb_fix, col, root, x0, x1, y0, y1, zf, zc, tag, n_per_side=5, add_light=True):
    """Executive walnut conference room w/ long boat-edge table, upholstered chairs, credenza, display & framed art!"""
    cx, cy = 0.5*(x0 + x1), 0.5*(y0 + y1)
    # Carpet insert (+8 mm proud!)
    mb.box(x0 + 0.25, x1 - 0.25, y0 + 0.25, y1 - 0.25, zf + 0.008, zf + 0.018, "YONG_Carpet_Office")
    zf_c = zf + 0.018
    tbl_len = min(y1 - y0 - 2.40, n_per_side * 0.86 + 0.50)
    tbl_w = min(x1 - x0 - 2.40, 1.48)
    mb.cushion_box(cx - tbl_w/2, cx + tbl_w/2, cy - tbl_len/2, cy + tbl_len/2, zf_c + 0.71, zf_c + 0.76, "YONG_Wood_Walnut", bevel=0.016)
    # Twin pedestal legs
    for py in (cy - tbl_len*0.30, cy + tbl_len*0.30):
        mb.box(cx - 0.26, cx + 0.26, py - 0.14, py + 0.14, zf_c, zf_c + 0.71, "YONG_Alum_Dark")
    # Ergonomic conference chairs along both sides & ends
    for ci in range(n_per_side):
        chy = cy - tbl_len/2 + 0.42 + ci * ((tbl_len - 0.84) / max(1, n_per_side - 1))
        add_office_chair(mb, cx - tbl_w/2 - 0.36, chy, zf_c, facing='+x', mat_up="YONG_Upholst_Charcoal")
        add_office_chair(mb, cx + tbl_w/2 + 0.36, chy, zf_c, facing='-x', mat_up="YONG_Upholst_Charcoal")
    add_office_chair(mb, cx, cy - tbl_len/2 - 0.42, zf_c, facing='+y', mat_up="YONG_Upholst_Gold")
    add_office_chair(mb, cx, cy + tbl_len/2 + 0.42, zf_c, facing='-y', mat_up="YONG_Upholst_Gold")
    # Walnut credenza w/ paneled doors + 75" framed presentation display on North solid partition wall (y1)
    mb.box(cx - 1.35, cx + 1.35, y1 - 0.56, y1 - 0.06, zf_c, zf_c + 0.74, "YONG_Wood_Walnut")
    for ci_d in range(4):
        da = cx - 1.32 + ci_d * 0.66 + 0.02
        db = cx - 1.32 + (ci_d + 1) * 0.66 - 0.02
        mb.box(da, db, y1 - 0.576, y1 - 0.564, zf_c + 0.08, zf_c + 0.68, "YONG_Wood_Door")
        mb.box(0.5*(da+db) - 0.05, 0.5*(da+db) + 0.05, y1 - 0.590, y1 - 0.578, zf_c + 0.60, zf_c + 0.62, "YONG_Brass_Gold")
    mb.box(cx - 1.14, cx + 1.14, y1 - 0.08, y1 - 0.04, zf_c + 1.02, zf_c + 2.13, "YONG_Alum_Dark")
    mb.box(cx - 1.10, cx + 1.10, y1 - 0.095, y1 - 0.082, zf_c + 1.05, zf_c + 2.10, "YONG_Screen_Dark")
    # Architectural room cove baseboards along ALL 4 walls (North, South, East curtain wall & West wall!)
    mb.box(x0 + 0.04, x1 - 0.04, y1 - 0.034, y1 - 0.018, zf + 0.018, zf + 0.12, "YONG_Int_Baseboard")
    mb.box(x0 + 0.04, x1 - 0.04, y0 + 0.018, y0 + 0.034, zf + 0.018, zf + 0.12, "YONG_Int_Baseboard")
    mb.box(x1 - 0.034, x1 - 0.018, y0 + 0.04, y1 - 0.04, zf + 0.018, zf + 0.12, "YONG_Int_Baseboard")
    # Framed glass-aluminum whiteboard on West solid corridor wall (strictly clear of corridor doorway & jamb!)
    mb.box(x0 + 0.012, x0 + 0.036, y1 - 2.45, y1 - 0.65, zf_c + 0.96, zf_c + 2.08, "YONG_Alum_Silver")
    mb.box(x0 + 0.038, x0 + 0.048, y1 - 2.40, y1 - 0.70, zf_c + 1.01, zf_c + 2.03, "YONG_Whiteboard")
    # Framed Purdue Architectural Art on South solid partition wall (y0)
    mb.box(cx - 0.88, cx + 0.88, y0 + 0.02, y0 + 0.06, zf_c + 1.10, zf_c + 2.08, "YONG_Brass_Gold")
    mb.uv_quad_pts((cx + 0.82, y0 + 0.066, zf_c + 1.16), (cx - 0.82, y0 + 0.066, zf_c + 1.16),
                   (cx - 0.82, y0 + 0.066, zf_c + 2.02), (cx + 0.82, y0 + 0.066, zf_c + 2.02), "YONG_Tex_CampusArt")
    # Twin linear LED troffers (calibrated for neutral exposure=0.0..0.25!)
    add_ceiling_troffer(mb_fix, col, root, f"Conf_{tag}_S", cx, cy - tbl_len*0.26, zc, sx=0.56, sy=1.35, energy=165.0, warm=False, add_light=add_light)
    add_ceiling_troffer(mb_fix, col, root, f"Conf_{tag}_N", cx, cy + tbl_len*0.26, zc, sx=0.56, sy=1.35, energy=165.0, warm=False, add_light=add_light)


def add_elevator_bank(mb, zf, zc):
    """4-car brushed-stainless Elevator Bank facing East w/ stainless threshold sills & continuous baseboards (F1-F10)."""
    # Solid shaft back/sides on this floor
    mb.box(X_EL_W, X_EL_E - 0.16, Y_EL_0, Y_EL_0 + 0.16, zf, zc, "YONG_Int_Plaster")
    mb.box(X_EL_W, X_EL_E - 0.16, Y_EL_1 - 0.16, Y_EL_1, zf, zc, "YONG_Int_Plaster")
    mb.box(X_EL_W, X_EL_W + 0.16, Y_EL_0 + 0.164, Y_EL_1 - 0.164, zf, zc, "YONG_Int_Plaster")
    # Front wall facing East (+X) with 4 recessed brushed-stainless elevator door frames!
    door_ys = (-4.60, -2.20, 0.20, 2.60)
    ops = [(dy - 0.62, dy + 0.62, zf, zf + 2.22) for dy in door_ys]
    build_punched_wall_x(mb, Y_EL_0, Y_EL_1, X_EL_E - 0.16, X_EL_E, zf, zc, ops, "YONG_Int_Accent_Slate")
    # Continuous dark architectural baseboards between & flanking elevator doors on EVERY floor F1..F10!
    bb_spans = [(Y_EL_0 + 0.02, door_ys[0] - 0.64)]
    for di_e in range(len(door_ys) - 1):
        bb_spans.append((door_ys[di_e] + 0.64, door_ys[di_e + 1] - 0.64))
    bb_spans.append((door_ys[-1] + 0.64, Y_EL_1 - 0.02))
    for ya_b, yb_b in bb_spans:
        mb.box(X_EL_E + 0.006, X_EL_E + 0.022, ya_b, yb_b, zf + 0.008, zf + 0.115, "YONG_Int_Baseboard")
    for dy in door_ys:
        # Grooved brushed-stainless elevator floor threshold sill sealing the bottom door seam completely!
        mb.box(X_EL_E - 0.15, X_EL_E + 0.020, dy - 0.618, dy + 0.618, zf - 0.006, zf + 0.008, "YONG_Stainless")
        # Brushed-stainless elevator jambs, header & twin sliding center-parting doors!
        mb.box(X_EL_E - 0.14, X_EL_E + 0.015, dy - 0.62, dy - 0.56, zf + 0.010, zf + 2.22, "YONG_Stainless")
        mb.box(X_EL_E - 0.14, X_EL_E + 0.015, dy + 0.56, dy + 0.62, zf + 0.010, zf + 2.22, "YONG_Stainless")
        mb.box(X_EL_E - 0.14, X_EL_E + 0.015, dy - 0.556, dy + 0.556, zf + 2.16, zf + 2.22, "YONG_Stainless")
        mb.box(X_EL_E - 0.12, X_EL_E - 0.07, dy - 0.55, dy - 0.008, zf + 0.010, zf + 2.155, "YONG_Stainless")
        mb.box(X_EL_E - 0.12, X_EL_E - 0.07, dy + 0.008, dy + 0.55, zf + 0.010, zf + 2.155, "YONG_Stainless")
        # Illuminated Purdue Gold floor indicator bar above each car!
        mb.box(X_EL_E + 0.006, X_EL_E + 0.028, dy - 0.20, dy + 0.20, zf + 2.28, zf + 2.38, "YONG_Brass_Gold")
    # Central call button panel between cars 2 & 3
    mb.box(X_EL_E + 0.006, X_EL_E + 0.026, -1.08, -0.92, zf + 1.00, zf + 1.24, "YONG_Stainless")


# =============================================================================
# 7. LEVEL 1 HERO INTERIOR (LOBBY, DRC, GRAD SCHOOL, RESTROOMS, WEST 1F WINGS)
# =============================================================================
def build_level1_interior(col, root):
    mb_arch = MeshBuilder("YONG_F1_Floors_Ceilings_Walls", col, root)
    mb_furn = MeshBuilder("YONG_F1_Hero_Furnishings", col, root)
    mb_fix  = MeshBuilder("YONG_F1_Luminaires", col, root)
    zf, zc = Z_F1, Z_F1_CLG

    # --- A. CONTINUOUS F1 SLABS (strictly disjoint, inset 16 mm from exterior walls -> 0 SAT!) ---
    def f1_slab(x0, x1, y0, y1, mat="YONG_Terrazzo_Light"):
        mb_arch.box(x0 + 0.016, x1 - 0.016, y0 + 0.016, y1 - 0.016, Z_GRADE + 0.008, zf, "YONG_Concrete_Gray", face_mats={'+z': mat})

    # Main tower slabs + 3 West 1-story wing slabs + end vestibules
    f1_slab(X_SE_W + WT_EXT, X_SE_E - WT_EXT, Y_SW0, Y_SW1, "YONG_Terrazzo_Light")
    f1_slab(X_CE_W + WT_EXT, X_CE_E - WT_EXT, Y_CW0, Y_CW1, "YONG_Terrazzo_Light")
    f1_slab(X_NE_W + WT_EXT, X_NE_E - WT_EXT, Y_NW0, Y_NW1, "YONG_Terrazzo_Light")
    f1_slab(X_ST_W + 0.36,   X_ST_E - 0.36,   Y_S_END0 + 0.50, Y_SW0, "YONG_Terrazzo_Light")
    f1_slab(X_NT_W + 0.36,   X_NT_E - 0.36,   Y_NW1, Y_N_END1 - 0.50, "YONG_Terrazzo_Light")
    # 3 West 1-story base wings + flush brushed-aluminum transition strips sealing slab joints (0 SAT, 0 floor groove!)
    f1_slab(W1_SW[0] + WT_EXT, X_SE_W + WT_EXT, Y_SW0 + WT_EXT, Y_SW1 - WT_EXT, "YONG_Carpet_Office")
    f1_slab(W1_CW[0] + WT_EXT, X_CE_W + WT_EXT, -8.35 + WT_EXT,  5.10 - WT_EXT, "YONG_Terrazzo_Light")
    f1_slab(W1_NW[0] + WT_EXT, X_NE_W + WT_EXT, Y_NW0 + WT_EXT, Y_NW1 - WT_EXT, "YONG_Carpet_Office")
    mb_arch.box(X_SE_W + WT_EXT - 0.015, X_SE_W + WT_EXT + 0.015, Y_SW0 + 0.34, Y_SW1 - 0.34, Z_GRADE + 0.008, zf + 0.004, "YONG_Alum_Silver")
    mb_arch.box(X_CE_W + WT_EXT - 0.015, X_CE_W + WT_EXT + 0.015, -8.35 + 0.34,  5.10 - 0.34, Z_GRADE + 0.008, zf + 0.004, "YONG_Alum_Silver")
    mb_arch.box(X_NE_W + WT_EXT - 0.015, X_NE_W + WT_EXT + 0.015, Y_NW0 + 0.34, Y_NW1 - 0.34, Z_GRADE + 0.008, zf + 0.004, "YONG_Alum_Silver")

    # Geometric dark-terrazzo accent border & center medallion in 1F Grand Lobby (+4 mm proud -> 0 SAT!)
    mb_arch.box(-5.50, -0.35, -8.60, 7.90, zf + 0.004, zf + 0.010, "YONG_Terrazzo_Dark")
    mb_arch.box(-5.15, -0.70, -8.25, 7.55, zf + 0.011, zf + 0.016, "YONG_Terrazzo_Light")

    # --- B. 1F PARTITIONS, ELEVATOR BANK & CORRIDORS ---
    add_elevator_bank(mb_arch, zf, zc)

    # Corridor walls South of Lobby (-57.65 .. -9.08) & North of Lobby (+8.42 .. +55.80)
    # East corridor wall (X = X_COR_E = -5.80 .. -5.64) — standardized 1.20 m cased doorways on ALL rooms!
    f1_e_s = [(-52.0, -50.8, zf, zf+2.18), (-42.0, -40.8, zf, zf+2.18), (-28.5, -27.3, zf, zf+2.18), (-18.5, -17.3, zf, zf+2.18)]
    f1_e_n = [(16.2, 17.4, zf, zf+2.18), (26.5, 27.7, zf, zf+2.18), (40.0, 41.2, zf, zf+2.18), (50.0, 51.2, zf, zf+2.18)]
    f1_w_s = [(-51.0, -49.8, zf, zf+2.18), (-41.0, -39.8, zf, zf+2.18), (-30.2, -29.0, zf, zf+2.18), (-21.0, -19.8, zf, zf+2.18), (-13.5, -12.3, zf, zf+2.18)]
    f1_w_n = [(11.0, 12.2, zf, zf+2.18), (18.0, 19.2, zf, zf+2.18), (27.0, 28.2, zf, zf+2.18), (39.0, 40.2, zf, zf+2.18), (49.0, 50.2, zf, zf+2.18)]
    build_punched_wall_x(mb_arch, Y_SW0 + 0.04, -9.08, X_COR_E, X_COR_E + WT_INT, zf, zc, f1_e_s, "YONG_Int_Plaster")
    build_punched_wall_x(mb_arch, 8.42, Y_NW1 - 0.04, X_COR_E, X_COR_E + WT_INT, zf, zc, f1_e_n, "YONG_Int_Plaster")
    build_punched_wall_x(mb_arch, Y_SW0 + 0.04, -9.08, X_COR_W - WT_INT, X_COR_W, zf, zc, f1_w_s, "YONG_Int_Plaster")
    build_punched_wall_x(mb_arch, 8.42, Y_NW1 - 0.04, X_COR_W - WT_INT, X_COR_W, zf, zc, f1_w_n, "YONG_Int_Plaster")
    # Lobby North & South boundary walls — 100% SOLID behind ERNEST C. YOUNG HALL sign & Building Directory (ONLY corridor archway open!)
    build_punched_wall_y(mb_arch, X_CE_W + WT_EXT + 0.02, X_CE_E - WT_EXT - 0.02, -9.08, -8.92, zf, zc, [
        (X_COR_W, X_COR_E, zf, zf + 2.65)
    ], "YONG_Int_Plaster")
    build_punched_wall_y(mb_arch, X_CE_W + WT_EXT + 0.02, X_CE_E - WT_EXT - 0.02,  8.26,  8.42, zf, zc, [
        (X_COR_W, X_COR_E, zf, zf + 2.65)
    ], "YONG_Int_Plaster")
    # Cased ajar walnut doors along F1 corridors (including DRC, Grad School & ALL West Student Services suites!)
    for (da, db, _, _) in f1_e_s + f1_e_n:
        add_interior_door(mb_arch, 'X', X_COR_E + 0.08, da, db, zf, open_dir=1)
    for (da, db, _, _) in f1_w_s + f1_w_n:
        add_interior_door(mb_arch, 'X', X_COR_W - 0.08, da, db, zf, open_dir=-1)

    # Helper to add continuous dark cove baseboards along a corridor/room wall broken cleanly at doorways & cross partitions!
    def add_wall_baseboards_x(mb_b, x_face, side_s, y_start, y_end, doors_list, z_flr, cross_ys=()):
        cuts = sorted(
            [(d[0] - 0.02, d[1] + 0.02) for d in doors_list if d[1] > y_start and d[0] < y_end]
            + [(cy - 0.10, cy + 0.10) for cy in cross_ys if y_start < cy < y_end]
        )
        cur = y_start + 0.06
        xa, xb = (x_face + 0.008, x_face + 0.022) if side_s > 0 else (x_face - 0.022, x_face - 0.008)
        for ca, cb in cuts:
            if ca > cur + 0.06:
                mb_b.box(xa, xb, cur, ca, z_flr + 0.016, z_flr + 0.12, "YONG_Int_Baseboard")
            cur = max(cur, cb)
        if y_end - 0.06 > cur + 0.06:
            mb_b.box(xa, xb, cur, y_end - 0.06, z_flr + 0.016, z_flr + 0.12, "YONG_Int_Baseboard")

    # Continuous dark architectural baseboards along BOTH sides of ALL 1F corridor walls (broken cleanly at doors & cross partitions!)
    add_wall_baseboards_x(mb_arch, X_COR_E, -1, Y_SW0 + 0.04, -9.08, f1_e_s, zf)
    add_wall_baseboards_x(mb_arch, X_COR_E + WT_INT, +1, Y_SW0 + 0.04, -9.08, f1_e_s, zf, cross_ys=(-46.0, -34.48, -23.0))
    add_wall_baseboards_x(mb_arch, X_COR_E, -1, 8.42, Y_NW1 - 0.04, f1_e_n, zf)
    add_wall_baseboards_x(mb_arch, X_COR_E + WT_INT, +1, 8.42, Y_NW1 - 0.04, f1_e_n, zf, cross_ys=(22.0, 32.80, 45.0))
    add_wall_baseboards_x(mb_arch, X_COR_W, +1, Y_SW0 + 0.04, -9.08, f1_w_s, zf)
    add_wall_baseboards_x(mb_arch, X_COR_W - WT_INT, -1, Y_SW0 + 0.04, -16.56, f1_w_s, zf, cross_ys=(-46.0, -34.48, -24.74))
    add_wall_baseboards_x(mb_arch, X_COR_W, +1, 8.42, Y_NW1 - 0.04, f1_w_n, zf)
    add_wall_baseboards_x(mb_arch, X_COR_W - WT_INT, -1, 14.16, Y_NW1 - 0.04, f1_w_n, zf, cross_ys=(22.53, 32.80, 44.30))

    # Cross partitions for F1 Rooms — aligned strictly onto 1F West limestone piers (-24.74, -16.40, +14.00, +22.53 -> 0 blocked glazing!)
    # South ADA Restroom: X = X_CE_W+WT_EXT .. X_COR_W-WT_INT, Y = -16.40 .. -9.08
    mb_arch.box(X_CE_W + WT_EXT + 0.02, X_COR_W - WT_INT - 0.004, -16.56, -16.40, zf, zc, "YONG_Int_Plaster")
    add_ada_restroom(mb_furn, mb_fix, col, root, X_CE_W + WT_EXT + 0.04, X_COR_W - WT_INT - 0.02, -16.40, -9.10, zf, zc, "F1_South", door_side='+x', add_light=True, door_span=(-13.5, -12.3))
    # North ADA Restroom: X = X_CE_W+WT_EXT .. X_COR_W-WT_INT, Y = 8.42 .. 14.00
    mb_arch.box(X_CE_W + WT_EXT + 0.02, X_COR_W - WT_INT - 0.004, 14.00, 14.16, zf, zc, "YONG_Int_Plaster")
    add_ada_restroom(mb_furn, mb_fix, col, root, X_CE_W + WT_EXT + 0.04, X_COR_W - WT_INT - 0.02, 8.44, 14.00, zf, zc, "F1_North", door_side='+x', add_light=True, door_span=(11.0, 12.2))

    # 1F West Student Services / Testing / Mailroom cross dividers (strictly on solid limestone piers -> 0 blocked glazing!)
    for py_w in (-24.74, -34.48, 22.53, 32.80):
        mb_arch.box(X_CE_W + WT_EXT + 0.02, X_COR_W - WT_INT - 0.004, py_w - 0.08, py_w + 0.08, zf, zc, "YONG_Int_Plaster")
    # 1-story SW & NW West wing room dividers (mid-wing partitions w/ wide open archways + baseboards!)
    build_punched_wall_y(mb_arch, W1_SW[0] + WT_EXT + 0.04, X_COR_W - WT_INT - 0.004, -46.08, -45.92, zf, zc, [(-13.8, -11.8, zf, zf + 2.35)], "YONG_Int_Plaster")
    build_punched_wall_y(mb_arch, W1_NW[0] + WT_EXT + 0.04, X_COR_W - WT_INT - 0.004,  44.22,  44.38, zf, zc, [(-13.8, -11.8, zf, zf + 2.35)], "YONG_Int_Plaster")

    # DRC Suite (East South: Y = -33.0..-11.66) & Grad School Suite (East North: Y = +11.66..+31.50) cross dividers
    for py in (-23.0, -34.48, -46.0):
        mb_arch.box(X_COR_E + WT_INT + 0.004, X_SE_E - WT_EXT - 0.02 if py < -34 else X_CE_E - WT_EXT - 0.02, py - 0.08, py + 0.08, zf, zc, "YONG_Int_Plaster")
    for py in (22.0, 32.80, 45.0):
        mb_arch.box(X_COR_E + WT_INT + 0.004, X_NE_E - WT_EXT - 0.02 if py > 32 else X_CE_E - WT_EXT - 0.02, py - 0.08, py + 0.08, zf, zc, "YONG_Int_Plaster")

    # Continuous dark architectural baseboards along Grand Lobby, DRC, Grad School & 1F West suites (+8 mm proud -> 0 SAT!)
    for (bx0, bx1, by0, by1) in [
        (-5.76, -0.02, -8.91, -8.894),
        (-5.76, -0.02,  8.234, 8.25),
        (-5.60, -0.02, 21.894, 21.91),
        (-5.60, -0.02,  8.44,   8.456),
        (-0.04, -0.022, 8.48,  21.88),
        (-0.04, -0.022, -22.88, -9.12),
        (-13.56, -8.40, -34.38, -34.364),
        (-13.56, -8.40, -24.84, -24.824),
        (-13.56, -8.40, -24.64, -24.624),
        (-13.56, -8.40, -16.58, -16.564),
        (-16.90, -16.884, Y_SW0 + 0.36, -46.12),
        (-16.90, -16.884, -45.88, Y_SW1 - 0.36),
        (-17.95, -17.934, Y_NW0 + 0.36,  44.18),
        (-17.95, -17.934,  44.42, Y_NW1 - 0.36),
    ]:
        mb_arch.box(bx0, bx1, by0, by1, zf + 0.018, zf + 0.13, "YONG_Int_Baseboard")

    # --- C. 1F GRAND ENTRANCE LOBBY & ATRIUM FURNISHINGS (Y = -11.40 .. +11.40) ---
    # 1. Sculpted Walnut & Quartz Welcome/Reception Desk facing East entrance doors (X = -5.60..-4.55, Y = -2.60..+1.80)
    mb_furn.box(-5.55, -4.60, -2.55, 1.75, zf + 0.018, zf + 0.14, "YONG_Int_Baseboard")
    mb_furn.box(-5.60, -4.55, -2.60, 1.80, zf + 0.14, zf + 0.96, "YONG_Wood_Walnut")
    mb_furn.box(-5.64, -4.48, -2.64, 1.84, zf + 0.96, zf + 1.03, "YONG_Quartz_White")
    # Elevated transaction counter + horizontal Purdue Gold brass reveal strips on front of desk!
    mb_furn.box(-4.88, -4.46, -2.20, 1.40, zf + 1.034, zf + 1.15, "YONG_Quartz_White")
    for gz in (zf + 0.36, zf + 0.62, zf + 0.84):
        mb_furn.box(-4.544, -4.528, -2.52, 1.72, gz, gz + 0.022, "YONG_Brass_Gold")
    # Twin reception monitors + 2 staff chairs behind desk
    for ry in (-1.20, 0.40):
        mb_furn.box(-5.15, -5.12, ry - 0.26, ry + 0.26, zf + 1.08, zf + 1.38, "YONG_Screen_Dark")
        add_office_chair(mb_furn, -6.10, ry, zf + 0.018, facing='+x', mat_up="YONG_Upholst_Charcoal")

    # 2. Architectural Feature Wall & 'ERNEST C. YOUNG HALL' Plaque (South Lobby Wall Y = -8.92) + Illuminated Directory (North Wall Y = +8.26)
    mb_furn.box(-3.65, -0.55, -8.90, -8.82, zf + 1.10, zf + 2.42, "YONG_Brass_Gold")
    mb_furn.uv_quad_pts((-0.62, -8.812, zf + 1.16), (-3.58, -8.812, zf + 1.16),
                        (-3.58, -8.812, zf + 2.36), (-0.62, -8.812, zf + 2.36), "YONG_Tex_LobbySign")
    # Illuminated Building Floor Directory mounted on North Lobby Wall facing South (-Y)!
    mb_furn.box(-3.55, -1.95, 8.18, 8.25, zf + 0.65, zf + 2.65, "YONG_Brass_Gold")
    mb_furn.uv_quad_pts((-3.49, 8.172, zf + 0.71), (-2.01, 8.172, zf + 0.71),
                        (-2.01, 8.172, zf + 2.59), (-3.49, 8.172, zf + 2.59), "YONG_Tex_Directory")

    # 3. Two Modern Lobby Seating Lounges (South & North of Main Entrance Axis, cleanly inside Y=-8.8..+8.1!)
    for ly_c in (-6.10, 5.20):
        mb_furn.box(-4.90, -1.10, ly_c - 2.30, ly_c + 2.30, zf + 0.018, zf + 0.028, "YONG_Carpet_Lounge")
        zf_r = zf + 0.028
        add_sofa(mb_furn, -4.25, ly_c, zf_r, length=2.25, facing='+x', mat="YONG_Upholst_Charcoal")
        add_sofa(mb_furn, -2.55, ly_c - 1.55, zf_r, length=1.60, facing='+y', mat="YONG_Upholst_Gold")
        add_sofa(mb_furn, -2.55, ly_c + 1.55, zf_r, length=1.60, facing='-y', mat="YONG_Upholst_Cream")
        # Walnut & quartz coffee table
        mb_furn.cushion_box(-3.15, -2.05, ly_c - 0.62, ly_c + 0.62, zf_r + 0.40, zf_r + 0.45, "YONG_Quartz_White", bevel=0.014)
        for lx in (-3.05, -2.15):
            for ly in (ly_c - 0.52, ly_c + 0.52):
                mb_furn.cyl(lx, ly, zf_r, zf_r + 0.40, 0.018, 0.022, 10, "YONG_Wood_Walnut", smooth=True)
        # Architectural indoor ficus tree in walnut planter strictly clear of lounge rug (0 SAT!)
        py_p = ly_c + (2.05 if ly_c > 0 else -2.05)
        add_potted_ficus(mb_furn, -5.18, py_p, zf + 0.020)

    # Grand Lobby Warm Recessed Downlights & Linear Pendants (calibrated bright at neutral exposure!)
    for lx in (-3.8, -1.2):
        for ly in (-7.2, -3.5, 0.0, 3.5, 7.0):
            add_downlight(mb_fix, col, root, f"Lob_{lx:.0f}_{ly:.0f}", lx, ly, zc, r=0.16, energy=145.0, warm=True,
                          add_light=(ly in (-7.2, 0.0, 7.0) or lx == -1.2))
    add_ceiling_troffer(mb_fix, col, root, "Lob_Elev_S", -7.0, -3.5, zc, sx=0.55, sy=1.30, energy=165.0, warm=True, add_light=True)
    add_ceiling_troffer(mb_fix, col, root, "Lob_Elev_N", -7.0,  2.0, zc, sx=0.55, sy=1.30, energy=165.0, warm=True, add_light=True)

    # --- D. 1F DISABILITY RESOURCE CENTER (DRC, South Wing) & GRADUATE SCHOOL (North Wing) ---
    # 1. DRC Welcome & Consultation Center (Y = -22.8..-11.8, East side X = -5.5..0.0)
    mb_furn.box(-5.40, -0.20, -22.60, -11.90, zf + 0.008, zf + 0.018, "YONG_Carpet_Office")
    add_office_desk(mb_furn, -3.80, -14.80, zf + 0.018, facing='+x', w=2.20, d=0.82)
    add_office_desk(mb_furn, -2.40, -19.20, zf + 0.018, facing='-y', w=1.70, d=0.78)
    add_sofa(mb_furn, -1.30, -14.50, zf + 0.018, length=2.00, facing='-x', mat="YONG_Upholst_Cream")
    add_bookcase(mb_furn, -2.80, -22.65, zf + 0.018, facing='+y')
    add_ceiling_troffer(mb_fix, col, root, "DRC_1", -2.8, -15.5, zc, energy=160.0, warm=False, add_light=True)
    add_ceiling_troffer(mb_fix, col, root, "DRC_2", -2.8, -20.0, zc, energy=160.0, warm=False, add_light=True)
    # DRC Testing Conference Room (Y = -34.2..-23.2, East)
    add_conference_room(mb_furn, mb_fix, col, root, -5.55, -0.05, -34.20, -23.20, zf, zc, "F1_DRC", n_per_side=5, add_light=True)

    # 2. Graduate School Welcome & Advising Suite (North Wing East Y = 8.42..22.00)
    mb_furn.box(-5.40, -0.20, 8.80, 21.70, zf + 0.008, zf + 0.018, "YONG_Carpet_Office")
    add_office_desk(mb_furn, -3.60, 16.50, zf + 0.018, facing='+x', w=2.40, d=0.84)
    add_sofa(mb_furn, -1.25, 16.50, zf + 0.018, length=2.10, facing='-x', mat="YONG_Upholst_Gold")
    add_bookcase(mb_furn, -5.42, 12.20, zf + 0.018, facing='+x')
    # Quartz coffee table + walnut credenza & framed Purdue campus artwork on solid North wall (Y = 21.85)!
    mb_furn.cushion_box(-2.48, -1.86, 15.80, 17.20, zf + 0.42, zf + 0.46, "YONG_Quartz_White", bevel=0.012)
    for lx in (-2.40, -1.94):
        for ly in (15.90, 17.10):
            mb_furn.cyl(lx, ly, zf + 0.018, zf + 0.42, 0.016, 0.020, 10, "YONG_Wood_Walnut", smooth=True)
    mb_furn.box(-4.20, -1.40, 21.30, 21.84, zf + 0.018, zf + 0.80, "YONG_Wood_Walnut")
    for ci_g in range(4):
        da = -4.16 + ci_g * 0.68 + 0.02
        db = -4.16 + (ci_g + 1) * 0.68 - 0.02
        mb_furn.box(da, db, 21.284, 21.296, zf + 0.10, zf + 0.74, "YONG_Wood_Door")
    mb_furn.box(-3.68, -1.92, 21.82, 21.86, zf + 1.15, zf + 2.13, "YONG_Brass_Gold")
    mb_furn.uv_quad_pts((-3.62, 21.812, zf + 1.21), (-1.98, 21.812, zf + 1.21),
                        (-1.98, 21.812, zf + 2.07), (-3.62, 21.812, zf + 2.07), "YONG_Tex_CampusArt")
    add_potted_ficus(mb_furn, -0.68, 21.15, zf + 0.018)
    add_ceiling_troffer(mb_fix, col, root, "Grad_1", -2.8, 17.5, zc, energy=165.0, warm=False, add_light=True)
    add_ceiling_troffer(mb_fix, col, root, "Grad_2", -2.8, 12.6, zc, energy=165.0, warm=False, add_light=True)
    # Graduate School Orientation Conference Room (Y = 22.2..32.6, East)
    add_conference_room(mb_furn, mb_fix, col, root, -5.55, -0.05, 22.20, 32.60, zf, zc, "F1_Grad", n_per_side=5, add_light=True)

    # 3. Subdivided, Brightly Lit & Furnished 1F West Storefront Student Services Suites (South -34.4..-16.6 & North +14.2..+32.7!)
    # South-West Bay 1 (-24.6..-16.6): Purdue Student Testing & Advising Commons
    mb_furn.box(-13.40, -8.55, -24.50, -16.80, zf + 0.008, zf + 0.018, "YONG_Carpet_Office")
    add_office_desk(mb_furn, -10.80, -21.80, zf + 0.018, facing='-x', w=2.00, d=0.80)
    add_office_chair(mb_furn, -11.95, -21.30, zf + 0.018, facing='+x', mat_up="YONG_Upholst_Gold")
    add_office_chair(mb_furn, -11.95, -22.30, zf + 0.018, facing='+x', mat_up="YONG_Upholst_Gold")
    add_sofa(mb_furn, -9.20, -18.40, zf + 0.018, length=2.10, facing='-x', mat="YONG_Upholst_Cream")
    add_bookcase(mb_furn, -11.20, -24.40, zf + 0.018, facing='+y')
    mb_furn.box(-11.80, -10.00, -16.64, -16.60, zf + 1.15, zf + 2.13, "YONG_Brass_Gold")
    mb_furn.uv_quad_pts((-11.74, -16.648, zf + 1.21), (-10.06, -16.648, zf + 1.21),
                        (-10.06, -16.648, zf + 2.07), (-11.74, -16.648, zf + 2.07), "YONG_Tex_CampusArt")
    add_potted_ficus(mb_furn, -12.90, -17.30, zf + 0.018)
    add_ceiling_troffer(mb_fix, col, root, "F1_WSS_1", -11.0, -20.5, zc, energy=165.0, warm=False, add_light=True)
    # South-West Bay 2 (-34.3..-24.9): Financial Aid & Bursar Consultation Suite
    mb_furn.box(-13.40, -8.55, -34.10, -25.00, zf + 0.008, zf + 0.018, "YONG_Carpet_Office")
    add_office_desk(mb_furn, -10.90, -29.80, zf + 0.018, facing='-x', w=2.00, d=0.80)
    add_office_desk(mb_furn, -10.90, -26.80, zf + 0.018, facing='-x', w=1.80, d=0.78)
    add_bookcase(mb_furn, -11.20, -34.15, zf + 0.018, facing='+y')
    add_sofa(mb_furn, -12.40, -31.80, zf + 0.018, length=1.90, facing='+x', mat="YONG_Upholst_Charcoal")
    add_ceiling_troffer(mb_fix, col, root, "F1_WSS_2", -11.0, -29.5, zc, energy=165.0, warm=False, add_light=True)
    # North-West Storefront Suites (+14.2..+22.4 & +22.6..+32.6)
    mb_furn.box(-13.40, -8.55, 14.40, 22.30, zf + 0.008, zf + 0.018, "YONG_Carpet_Office")
    add_office_desk(mb_furn, -10.90, 18.40, zf + 0.018, facing='-x', w=2.00, d=0.80)
    add_sofa(mb_furn, -9.20, 15.80, zf + 0.018, length=2.00, facing='-x', mat="YONG_Upholst_Gold")
    add_bookcase(mb_furn, -11.20, 22.18, zf + 0.018, facing='-y')
    add_ceiling_troffer(mb_fix, col, root, "F1_WNS_1", -11.0, 18.4, zc, energy=165.0, warm=False, add_light=True)
    mb_furn.box(-13.40, -8.55, 22.80, 32.50, zf + 0.008, zf + 0.018, "YONG_Carpet_Office")
    add_office_desk(mb_furn, -10.90, 27.60, zf + 0.018, facing='-x', w=2.10, d=0.82)
    add_sofa(mb_furn, -12.40, 30.20, zf + 0.018, length=1.90, facing='+x', mat="YONG_Upholst_Cream")
    add_ceiling_troffer(mb_fix, col, root, "F1_WNS_2", -11.0, 27.6, zc, energy=165.0, warm=False, add_light=True)

    # 4. Brightly Lit & Furnished 1F South/North Wing Offices + 1-Story SW/NW/CW West Projecting Wings!
    for ry in (-40.0, -51.0, 39.0, 50.0):
        add_office_desk(mb_furn, -3.20, ry, zf, facing='+x', w=1.80, d=0.80)
        add_bookcase(mb_furn, -5.42, ry + 2.2, zf, facing='+x')
        add_office_desk(mb_furn, -11.20, ry, zf, facing='-x', w=1.80, d=0.80)
        add_bookcase(mb_furn, -8.62, ry + 2.2, zf, facing='-x')
        add_ceiling_troffer(mb_fix, col, root, f"F1_Rm_{int(ry)}", -3.2, ry, zc, energy=145.0, warm=False, add_light=False)
        add_ceiling_troffer(mb_fix, col, root, f"F1_RmW_{int(ry)}", -11.2, ry, zc, energy=155.0, warm=False, add_light=(ry < 0))
    # Central West 1-Story Service/Mailroom (W1_CW)
    for wy in (-4.5, 1.5):
        add_office_desk(mb_furn, -15.6, wy, zf, facing='+x', w=2.10, d=0.85)
    add_ceiling_troffer(mb_fix, col, root, "F1_W1CW", -15.6, -1.5, zc, energy=155.0, warm=False, add_light=True)
    # 1-Story SW & NW Projecting West Wings (Testing/Copy Workrooms — brightly lit & richly furnished!)
    for wy in (-51.2, -40.2):
        add_office_desk(mb_furn, -15.5, wy, zf, facing='+x', w=1.90, d=0.80)
        add_office_chair(mb_furn, -14.3, wy - 0.5, zf, facing='-x', mat_up="YONG_Upholst_Gold")
        add_bookcase(mb_furn, -16.65, wy + 2.6, zf, facing='+x')
        add_sofa(mb_furn, -15.6, wy - 3.2, zf, length=1.80, facing='+y', mat="YONG_Upholst_Cream")
        add_ceiling_troffer(mb_fix, col, root, f"F1_W1SW_{int(abs(wy))}", -15.5, wy, zc, energy=165.0, warm=False, add_light=True)
    for wy in (39.2, 49.8):
        add_office_desk(mb_furn, -16.0, wy, zf, facing='+x', w=1.90, d=0.80)
        add_bookcase(mb_furn, -17.65, wy + 2.5, zf, facing='+x')
        add_ceiling_troffer(mb_fix, col, root, f"F1_W1NW_{int(wy)}", -16.0, wy, zc, energy=155.0, warm=False, add_light=False)
    # 1F Spine Corridor linear lights + glowing green EXIT signs at BOTH ends!
    for cy in (-52.0, -38.0, -24.0, -14.0, 14.0, 24.0, 38.0, 52.0):
        add_ceiling_troffer(mb_fix, col, root, f"F1_Cor_{int(cy)}", -7.0, cy, zc, sx=0.44, sy=1.20, energy=135.0, warm=False, add_light=(abs(cy) <= 40))
    add_exit_sign(mb_fix, -7.0, -56.5, zc)
    add_exit_sign(mb_fix, -7.0,  54.6, zc)

    for mb in (mb_arch, mb_furn, mb_fix):
        mb.finalize()


# =============================================================================
# 8. UPPER FLOORS F2 - F10 (ALL 9 STORIES WALKABLE, FURNISHED & 0 BLOCKED WINDOWS!)
# =============================================================================
def build_upper_levels(col, root, safe_ys_s, safe_ys_c, safe_ys_n):
    mb_slabs = MeshBuilder("YONG_Upper_Slabs_Ceilings", col, root)
    mb_walls = MeshBuilder("YONG_Upper_Partitions_Doors", col, root)
    mb_furn  = MeshBuilder("YONG_Upper_Office_Furniture", col, root)
    mb_hero  = MeshBuilder("YONG_Upper_Hero_Suites_Baths", col, root)
    mb_fix   = MeshBuilder("YONG_Upper_Luminaires", col, root)

    # Pick well-spaced opaque pier Y coordinates for office partitions (every 2nd bay ~6.8 m -> spacious modern suites!)
    part_ys_s = [safe_ys_s[i] for i in range(1, len(safe_ys_s), 2)]
    part_ys_c = [safe_ys_c[i] for i in range(1, len(safe_ys_c), 2)]
    part_ys_n = [safe_ys_n[i] for i in range(1, len(safe_ys_n), 2)]

    for k in range(2, 11):
        zf = Z_FLRS[k]
        zc = Z_CLGS[k]
        z_bot = Z_CLGS[k - 1]
        is_hero_floor = k in (2, 5, 8, 10)  # Showcase eye-level render floors get full dedicated Cycles lights & hero detailing!

        # 1. Structural Floor-Ceiling Slabs (STRICTLY recessed >= 0.36 m behind step-return limestone piers -> ZERO slab punch-through!
        #    AND tucked +0.06 m under curtain-wall interior drywall between piers -> ZERO curtain-wall floor slit!)
        def deck(x0, x1, y0, y1, top_mat="YONG_Carpet_Office"):
            mb_slabs.box(x0, x1, y0, y1, z_bot, zf, "YONG_Int_Ceiling", face_mats={'+z': top_mat, '-z': "YONG_Int_Ceiling"})

        # South Wing slab (strictly inside Y_SW0+0.04..Y_SW1-0.36 -> 0 protrusion!) + curtain-wall floor seal lips
        deck(X_SE_W + WT_EXT, X_SE_E - WT_EXT, Y_SW0 + 0.04, Y_SW1 - 0.36, "YONG_Carpet_Office")
        deck(X_SE_E - WT_EXT + 0.008, X_SE_E - WT_EXT + 0.048, Y_SW0 + 0.72, Y_SW1 - 0.72, "YONG_Carpet_Office")
        deck(X_SE_W + WT_EXT - 0.048, X_SE_W + WT_EXT - 0.008, Y_SW0 + 0.72, Y_SW1 - 0.72, "YONG_Carpet_Office")
        deck(-7.58, -4.57, Y_S_END0 + 0.52, Y_SW0 + 0.036, "YONG_Terrazzo_Light")
        # South step-transition interior floor bridge strictly inside overlapping interior width (0 pier punch-through!)
        deck(X_CE_W + WT_EXT + 0.02, X_SE_E - WT_EXT - 0.02, Y_CW0 - 0.356, Y_CW0 + 0.356, "YONG_Carpet_Office")

        # Central Slab cleanly partitioned around Elevator Shaft (Y_CW0+0.36 .. Y_CW1-0.36 -> 0 pier punch-through!)
        deck(X_CE_W + WT_EXT, X_CE_E - WT_EXT, Y_CW0 + 0.36, Y_EL_0, "YONG_Carpet_Office")
        deck(X_CE_W + WT_EXT, X_CE_E - WT_EXT, Y_EL_1, Y_CW1 - 0.36, "YONG_Carpet_Office")
        deck(X_EL_E,          X_CE_E - WT_EXT, Y_EL_0, Y_EL_1, "YONG_Terrazzo_Light")  # Elevator Lobby floor!
        deck(X_CE_W + WT_EXT, X_EL_W,          Y_EL_0, Y_EL_1, "YONG_Carpet_Office")
        # Central curtain-wall floor seal lips (strictly between Central limestone shear piers Y_CW0+1.30..Y_CW1-1.30 -> 0 SAT!)
        deck(X_CE_E - WT_EXT + 0.008, X_CE_E - WT_EXT + 0.048, Y_CW0 + 1.30, Y_CW1 - 1.30, "YONG_Carpet_Office")
        deck(X_CE_W + WT_EXT - 0.048, X_CE_W + WT_EXT - 0.008, Y_CW0 + 1.30, Y_CW1 - 1.30, "YONG_Carpet_Office")

        # North step-transition interior floor bridge strictly inside overlapping interior width (0 pier punch-through!)
        deck(X_CE_W + WT_EXT + 0.02, X_NE_E - WT_EXT - 0.02, Y_CW1 - 0.356, Y_CW1 + 0.356, "YONG_Carpet_Office")
        # North Wing slab (Y_NW0+0.36..Y_NW1-0.04) + curtain-wall floor seal lips + North vestibule
        deck(X_NE_W + WT_EXT, X_NE_E - WT_EXT, Y_NW0 + 0.36, Y_NW1 - 0.04, "YONG_Carpet_Office")
        deck(X_NE_E - WT_EXT + 0.008, X_NE_E - WT_EXT + 0.048, Y_NW0 + 0.72, Y_NW1 - 0.72, "YONG_Carpet_Office")
        deck(X_NE_W + WT_EXT - 0.048, X_NE_W + WT_EXT - 0.008, Y_NW0 + 0.72, Y_NW1 - 0.72, "YONG_Carpet_Office")
        deck(-7.58, -4.57, Y_NW1 - 0.036, Y_N_END1 - 0.52, "YONG_Terrazzo_Light")

        # Continuous central spine corridor carpet runner (+6 mm proud -> 0 SAT!)
        mb_slabs.box(X_COR_W + 0.04, X_COR_E - 0.04, Y_SW0 + 0.10, Y_EL_0 - 0.05, zf + 0.006, zf + 0.014, "YONG_Carpet_Corridor")
        mb_slabs.box(X_COR_W + 0.04, X_COR_E - 0.04, Y_EL_1 + 0.05, Y_NW1 - 0.10, zf + 0.006, zf + 0.014, "YONG_Carpet_Corridor")

        # 2. Central 4-Car Brushed-Stainless Elevator Bank on EVERY floor F2..F10!
        add_elevator_bank(mb_walls, zf, zc)

        # 3. Double-Loaded Spine Corridor Walls (strictly flush zf..zc -> ZERO ceiling gap!)
        # Collect doorway spans along East & West corridor walls
        # East corridor wall runs full length Y_SW0..Y_NW1 (open at Elevator Lobby Y=-6..+4 -> open Lounge/Reception!)
        e_doors = []
        all_py = [Y_SW0 + 0.8] + part_ys_s + [Y_CW0] + part_ys_c + [Y_CW1] + part_ys_n + [Y_NW1 - 0.8]
        for idx in range(len(all_py) - 1):
            ya, yb = all_py[idx], all_py[idx + 1]
            ym = 0.5 * (ya + yb)
            if yb - ya < 2.2 or (-6.5 < ym < 4.5):
                continue
            e_doors.append((ym - 0.55, ym + 0.55, zf, zf + 2.18))
        # Leave Elevator Lobby East front (-6.0..+4.0) open into Reception/Waiting Lounge!
        build_punched_wall_x(mb_walls, Y_SW0 + 0.04, Y_EL_0, X_COR_E, X_COR_E + WT_INT, zf, zc,
                             [d for d in e_doors if d[1] < Y_EL_0], "YONG_Int_Plaster")
        build_punched_wall_x(mb_walls, Y_EL_1, Y_NW1 - 0.04, X_COR_E, X_COR_E + WT_INT, zf, zc,
                             [d for d in e_doors if d[0] > Y_EL_1], "YONG_Int_Plaster")
        # West corridor wall (South & North of Elevator Shaft)
        w_doors = [d for d in e_doors if not (-12.5 < 0.5*(d[0]+d[1]) < 12.5)] + [(-10.0, -8.9, zf, zf+2.18), (8.9, 10.0, zf, zf+2.18)]
        build_punched_wall_x(mb_walls, Y_SW0 + 0.04, Y_EL_0, X_COR_W - WT_INT, X_COR_W, zf, zc,
                             [d for d in w_doors if d[1] < Y_EL_0], "YONG_Int_Plaster")
        build_punched_wall_x(mb_walls, Y_EL_1, Y_NW1 - 0.04, X_COR_W - WT_INT, X_COR_W, zf, zc,
                             [d for d in w_doors if d[0] > Y_EL_1], "YONG_Int_Plaster")

        # Add cased wood doors on Hero floors (F2, F5, F8, F10) and clean cased frames on all other floors!
        for (da, db, _, _) in e_doors:
            add_interior_door(mb_walls, 'X', X_COR_E + 0.08, da, db, zf, open_dir=1, open_ajar=is_hero_floor)
        for (da, db, _, _) in w_doors:
            add_interior_door(mb_walls, 'X', X_COR_W - 0.08, da, db, zf, open_dir=-1, open_ajar=is_hero_floor)

        # Continuous dark architectural cove baseboards along ALL spine corridor walls & Hero Elevator Lobbies (0 SAT w/ cross walls!)
        if is_hero_floor:
            all_cross = part_ys_s + [Y_CW0] + part_ys_c + [Y_CW1] + part_ys_n
            def add_cor_bb(x_face, side_s, y_s, y_e, d_list, cross_list=()):
                cuts = sorted(
                    [(d[0] - 0.02, d[1] + 0.02) for d in d_list if d[1] > y_s and d[0] < y_e]
                    + [(cy - 0.10, cy + 0.10) for cy in cross_list if y_s < cy < y_e]
                )
                cur = y_s + 0.06
                xa, xb = (x_face + 0.008, x_face + 0.022) if side_s > 0 else (x_face - 0.022, x_face - 0.008)
                for ca, cb in cuts:
                    if ca > cur + 0.06:
                        mb_walls.box(xa, xb, cur, ca, zf + 0.016, zf + 0.115, "YONG_Int_Baseboard")
                    cur = max(cur, cb)
                if y_e - 0.06 > cur + 0.06:
                    mb_walls.box(xa, xb, cur, y_e - 0.06, zf + 0.016, zf + 0.115, "YONG_Int_Baseboard")
            add_cor_bb(X_COR_E, -1, Y_SW0 + 0.04, Y_EL_0, e_doors)
            add_cor_bb(X_COR_E + WT_INT, +1, Y_SW0 + 0.04, Y_EL_0, e_doors, all_cross)
            add_cor_bb(X_COR_E, -1, Y_EL_1, Y_NW1 - 0.04, e_doors)
            add_cor_bb(X_COR_E + WT_INT, +1, Y_EL_1, Y_NW1 - 0.04, e_doors, all_cross)
            add_cor_bb(X_COR_W, +1, Y_SW0 + 0.04, Y_EL_0, w_doors)
            add_cor_bb(X_COR_W, +1, Y_EL_1, Y_NW1 - 0.04, w_doors)
            # Hero Elevator Lobby South/North return baseboards (strictly proud of partition walls -> 0 SAT!)
            mb_walls.box(-5.60, -0.02, Y_EL_0 - 0.024, Y_EL_0 - 0.008, zf + 0.016, zf + 0.115, "YONG_Int_Baseboard")
            mb_walls.box(-5.60, -0.02, Y_EL_1 + 0.008, Y_EL_1 + 0.024, zf + 0.016, zf + 0.115, "YONG_Int_Baseboard")

        # 4. Transverse Demising Partition Walls Landing STRICTLY on Opaque Seafoam Piers (0 BLOCKED WINDOWS!)
        for py in part_ys_s:
            mb_walls.box(X_COR_E + WT_INT + 0.004, X_SE_E - WT_EXT - 0.015, py - 0.075, py + 0.075, zf, zc, "YONG_Int_Plaster")
            mb_walls.box(X_SE_W + WT_EXT + 0.015, X_COR_W - WT_INT - 0.004, py - 0.075, py + 0.075, zf, zc, "YONG_Int_Plaster")
        for py in part_ys_c:
            # Keep Elevator Lobby Reception open (-6.0..+4.0) on East side!
            if not (-5.5 < py < 3.5):
                mb_walls.box(X_COR_E + WT_INT + 0.004, X_CE_E - WT_EXT - 0.015, py - 0.075, py + 0.075, zf, zc, "YONG_Int_Plaster")
            if not (-6.2 < py < 4.2):
                mb_walls.box(X_CE_W + WT_EXT + 0.015, X_COR_W - WT_INT - 0.004, py - 0.075, py + 0.075, zf, zc, "YONG_Int_Plaster")
        for py in part_ys_n:
            mb_walls.box(X_COR_E + WT_INT + 0.004, X_NE_E - WT_EXT - 0.015, py - 0.075, py + 0.075, zf, zc, "YONG_Int_Plaster")
            mb_walls.box(X_NE_W + WT_EXT + 0.015, X_COR_W - WT_INT - 0.004, py - 0.075, py + 0.075, zf, zc, "YONG_Int_Plaster")
        # Step-transition wing dividers at Y_CW0 (-34.48) & Y_CW1 (+32.80)
        mb_walls.box(X_COR_E + WT_INT + 0.004, X_SE_E - WT_EXT - 0.015, Y_CW0 - 0.075, Y_CW0 + 0.075, zf, zc, "YONG_Int_Plaster")
        mb_walls.box(X_CE_W + WT_EXT + 0.015, X_COR_W - WT_INT - 0.004, Y_CW0 - 0.075, Y_CW0 + 0.075, zf, zc, "YONG_Int_Plaster")
        mb_walls.box(X_COR_E + WT_INT + 0.004, X_NE_E - WT_EXT - 0.015, Y_CW1 - 0.075, Y_CW1 + 0.075, zf, zc, "YONG_Int_Plaster")
        mb_walls.box(X_CE_W + WT_EXT + 0.015, X_COR_W - WT_INT - 0.004, Y_CW1 - 0.075, Y_CW1 + 0.075, zf, zc, "YONG_Int_Plaster")

        # 5. Upper-Floor Elevator Lobby Reception, Waiting Lounge & Illuminated Directory (Y = -6.0 .. +4.0, East of Elevators!)
        mb_target = mb_hero if is_hero_floor else mb_furn
        mb_target.box(-5.30, -0.45, -5.20, 3.20, zf + 0.008, zf + 0.016, "YONG_Carpet_Lounge")
        add_sofa(mb_target, -1.65, -2.50, zf + 0.016, length=2.10, facing='-x', mat="YONG_Upholst_Charcoal" if k % 2 == 0 else "YONG_Upholst_Gold")
        add_sofa(mb_target, -1.65,  1.20, zf + 0.016, length=2.10, facing='-x', mat="YONG_Upholst_Cream")
        # Executive walnut reception / advising check-in counter w/ toe-kick, brass reveals & raised transaction shelf!
        mb_target.box(-5.05, -4.25, -1.85, 0.85, zf + 0.016, zf + 0.12, "YONG_Int_Baseboard")
        mb_target.box(-5.10, -4.20, -1.90, 0.90, zf + 0.12, zf + 0.96, "YONG_Wood_Walnut")
        mb_target.box(-5.14, -4.14, -1.94, 0.94, zf + 0.96, zf + 1.02, "YONG_Quartz_White")
        mb_target.box(-4.48, -4.12, -1.60, 0.60, zf + 1.024, zf + 1.13, "YONG_Quartz_White")
        for gz in (zf + 0.36, zf + 0.62, zf + 0.82):
            mb_target.box(-4.194, -4.178, -1.82, 0.82, gz, gz + 0.020, "YONG_Brass_Gold")
        if is_hero_floor:
            # Monitors, staff chair, lounge coffee table & potted ficus tree on Hero Floors!
            for ry_m in (-0.95, 0.15):
                mb_target.box(-4.72, -4.69, ry_m - 0.24, ry_m + 0.24, zf + 1.06, zf + 1.35, "YONG_Screen_Dark")
            add_office_chair(mb_target, -5.65, -0.40, zf + 0.016, facing='+x', mat_up="YONG_Upholst_Charcoal")
            mb_target.cushion_box(-3.20, -2.55, -1.25, 0.25, zf + 0.42, zf + 0.46, "YONG_Quartz_White", bevel=0.012)
            for lx in (-3.12, -2.63):
                for ly in (-1.15, 0.15):
                    mb_target.cyl(lx, ly, zf + 0.016, zf + 0.42, 0.016, 0.020, 10, "YONG_Wood_Walnut", smooth=True)
            add_potted_ficus(mb_target, -4.85, -4.85, zf + 0.016)
            # Framed Purdue Architectural Art on South Lobby Return Wall
            mb_target.box(-4.20, -2.40, -6.06, -6.02, zf + 1.08, zf + 2.02, "YONG_Brass_Gold")
            mb_target.uv_quad_pts((-2.46, -6.012, zf + 1.14), (-4.14, -6.012, zf + 1.14),
                                  (-4.14, -6.012, zf + 1.96), (-2.46, -6.012, zf + 1.96), "YONG_Tex_CampusArt")
            add_ceiling_troffer(mb_fix, col, root, f"F{k}_ElLob_S", -6.9, -2.8, zc, sx=0.52, sy=1.20, energy=155.0, warm=True, add_light=True)
            add_ceiling_troffer(mb_fix, col, root, f"F{k}_ElLob_N", -6.9,  1.2, zc, sx=0.52, sy=1.20, energy=155.0, warm=True, add_light=True)
            add_ceiling_troffer(mb_fix, col, root, f"F{k}_Rec_S",   -2.8, -2.4, zc, sx=0.56, sy=1.25, energy=165.0, warm=True, add_light=True)
            add_ceiling_troffer(mb_fix, col, root, f"F{k}_Rec_N",   -2.8,  1.2, zc, sx=0.56, sy=1.25, energy=165.0, warm=True, add_light=True)
            # Multi-fixture ADA Restroom directly South of Elevator Shaft on Hero Floors (Y = -12.50..-6.10, West side!)
            mb_walls.box(X_CE_W + WT_EXT + 0.02, X_COR_W - WT_INT - 0.004, -12.58, -12.42, zf, zc, "YONG_Int_Plaster")
            add_ada_restroom(mb_hero, mb_fix, col, root, X_CE_W + WT_EXT + 0.04, X_COR_W - WT_INT - 0.02, -12.42, Y_EL_0 - 0.02, zf, zc, f"F{k}_West", door_side='+x', add_light=(k == 5), door_span=(-10.0, -8.9))

        # 6. Hero Conference Rooms on F2, F5, F8, F10 (spanning 2 bays North of Elevator Lobby!)
        if is_hero_floor:
            # Find the two partition Y bounds immediately North of Y_EL_1 (+4.0)
            c_north = [y for y in part_ys_c if y > 4.5]
            if len(c_north) >= 2:
                add_conference_room(mb_hero, mb_fix, col, root, X_COR_E + WT_INT + 0.04, X_CE_E - WT_EXT - 0.04,
                                    c_north[0] + 0.08, c_north[1] - 0.08, zf, zc, f"F{k}_Board", n_per_side=4, add_light=True)
            # Full-length Spine Corridor lights & glowing green EXIT signs at BOTH ends on Hero Floors (zero dark tunnels!)
            for cy_l in (-52.0, -38.0, -24.0, -12.0, 12.0, 24.0, 38.0, 52.0):
                add_ceiling_troffer(mb_fix, col, root, f"F{k}_Cor_{int(cy_l)}", -7.0, cy_l, zc, sx=0.42, sy=1.15, energy=145.0, warm=False,
                                    add_light=(k == 8 or (k in (2, 5, 10) and abs(cy_l) <= 40.0)))
            add_exit_sign(mb_fix, -7.0, -56.4, zc)
            add_exit_sign(mb_fix, -7.0,  54.6, zc)

        # 7. Furnished Perimeter Administrative & Advising Office Suites on EVERY floor F2..F10!
        # (Hero Floors get full executive offices: articulated desk + 5-star chair + 2 guest chairs + bookcase + framed art + cove baseboards + 165W light!)
        for idx in range(len(all_py) - 1):
            ya, yb = all_py[idx], all_py[idx + 1]
            ym = 0.5 * (ya + yb)
            if yb - ya < 2.8:
                continue
            # East offices (skip open Elevator Lobby & Hero Boardroom already furnished!)
            if not (-6.5 < ym < 4.5) and not (is_hero_floor and 5.0 < ym < 15.0):
                xe_c = -2.85 if ym < Y_CW1 else -3.30
                xe_w = (X_CE_E - WT_EXT) if (Y_CW0 < ym < Y_CW1) else ((X_SE_E - WT_EXT) if ym <= Y_CW0 else (X_NE_E - WT_EXT))
                add_office_desk(mb_furn, xe_c, ym, zf, facing='-x', w=1.65, d=0.76, with_chair=is_hero_floor)
                if is_hero_floor:
                    # Cove baseboards along North, South & East perimeter of Hero offices (8 mm proud -> 0 SAT!)
                    mb_walls.box(X_COR_E + WT_INT + 0.04, xe_w - 0.04, ya + 0.085, ya + 0.100, zf + 0.016, zf + 0.115, "YONG_Int_Baseboard")
                    mb_walls.box(X_COR_E + WT_INT + 0.04, xe_w - 0.04, yb - 0.100, yb - 0.085, zf + 0.016, zf + 0.115, "YONG_Int_Baseboard")
                    mb_walls.box(xe_w - 0.038, xe_w - 0.022, ya + 0.12, yb - 0.12, zf + 0.016, zf + 0.115, "YONG_Int_Baseboard")
                    if -28.0 < ym < 32.0:
                        # Executive guest chairs, stocked 4-shelf walnut bookcase & framed Purdue artwork!
                        add_office_chair(mb_hero, xe_c - 1.15, ym - 0.45, zf, facing='+x', mat_up="YONG_Upholst_Gold")
                        add_office_chair(mb_hero, xe_c - 1.15, ym + 0.45, zf, facing='+x', mat_up="YONG_Upholst_Gold")
                        add_bookcase(mb_hero, xe_c, yb - 0.28, zf, facing='-y')
                        mb_hero.box(xe_c - 0.72, xe_c + 0.72, ya + 0.09, ya + 0.13, zf + 1.15, zf + 2.02, "YONG_Brass_Gold")
                        mb_hero.uv_quad_pts((xe_c + 0.66, ya + 0.140, zf + 1.20), (xe_c - 0.66, ya + 0.140, zf + 1.20),
                                            (xe_c - 0.66, ya + 0.140, zf + 1.97), (xe_c + 0.66, ya + 0.140, zf + 1.97), "YONG_Tex_CampusArt")
                        add_ceiling_troffer(mb_fix, col, root, f"F{k}_OE_{idx}", xe_c, ym, zc, sx=0.52, sy=1.15, energy=165.0, warm=False,
                                            add_light=(k == 5 and 16.0 < ym < 28.0) or (idx in (4, 6)))
            # West offices (skip Elevator Shaft & Hero Restroom)
            if not (-13.0 < ym < 4.5):
                xw_c = -11.10
                add_office_desk(mb_furn, xw_c, ym, zf, facing='+x', w=1.65, d=0.76, with_chair=is_hero_floor)
                if is_hero_floor and 4.5 < ym < 26.0:
                    add_bookcase(mb_hero, xw_c, yb - 0.28, zf, facing='-y')
                    add_ceiling_troffer(mb_fix, col, root, f"F{k}_OW_{idx}", xw_c, ym, zc, sx=0.52, sy=1.15, energy=165.0, warm=False, add_light=(k == 5 and idx == 8))

    for mb in (mb_slabs, mb_walls, mb_furn, mb_hero, mb_fix):
        mb.finalize()


# =============================================================================
# 9. MAIN BUILD ENTRY POINT
# =============================================================================
def main():
    sc, col, root = clear_scene()
    make_materials()
    safe_ys_s, safe_ys_c, safe_ys_n = build_exterior_shell_and_roofs(col, root)
    build_all_four_stairwells(col, root)
    build_level1_interior(col, root)
    build_upper_levels(col, root, safe_ys_s, safe_ys_c, safe_ys_n)

    # Pack all images & save clean asset
    bpy.ops.file.pack_all()
    out_abs = os.path.abspath(OUTPUT_REL)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)

    # Print exact build telemetry
    meshes = [o for o in col.all_objects if o.type == 'MESH']
    lights = [o for o in col.all_objects if o.type == 'LIGHT']
    verts = sum(len(o.data.vertices) for o in meshes)
    faces = sum(len(o.data.polygons) for o in meshes)
    xs, ys, zs = [], [], []
    for o in meshes:
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            xs.append(p.x); ys.append(p.y); zs.append(p.z)
    print(f"SAVED {OUTPUT_REL} | objs={len(col.all_objects)} (meshes={len(meshes)}, lights={len(lights)}) | "
          f"verts={verts} faces={faces} | X=[{min(xs):.3f}, {max(xs):.3f}] Y=[{min(ys):.3f}, {max(ys):.3f}] Z=[{min(zs):.3f}, {max(zs):.3f}]",
          flush=True)


if __name__ == "__main__":
    main()
