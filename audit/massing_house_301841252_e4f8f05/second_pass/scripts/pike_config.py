"""Shared Constants, Exact Purdue GIS FID 790 Geometry, LiDAR-Measured Levels, PBR Materials & BMesh Helpers
for Rank 108: Pi Kappa Alpha — Beta Phi Chapter (massing_house_301841252_e4f8f05, 629 N. University St.).
"""
import math
import os
from pathlib import Path
import bmesh
import bpy

ROOT = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap") if os.name == "nt" else Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
TEX_DIR = ROOT / "audit" / "massing_house_301841252_e4f8f05" / "second_pass" / "textures"
BLEND_OUT = ROOT / "modular" / "buildings" / "massing_house_301841252_e4f8f05.blend"

ASSET_ID = "massing_house_301841252_e4f8f05"
SCENE_NAME = "Building_massing_house_301841252_e4f8f05"
COLL_NAME = "Asset_massing_house_301841252_e4f8f05"
ROOT_NAME = "AssetRoot_massing_house_301841252_e4f8f05"

# Exact Purdue GIS FID 790 Stepped Envelope (World Campus Meters, axis-aligned within 0.19 deg!)
# West wall: straight flat rear elevation facing parking lot (X = -285.80)
# Outer North & South wings: X_east = -274.18 (Y = 382.38..391.61 and Y = 415.63..424.90)
# Central + Intermediate flat continuous brick wall behind portico: X_east = -272.95 (Y = 391.61..415.63)
# Projecting 4-Column White Tuscan Portico: Y = 398.35..408.95, projecting +1.35 m East to X = -271.58 (V4..V5!)
X_WEST = -285.80
X_OUTER_E = -274.18
X_MID_E = -272.95
X_PORTICO_E = -271.58

Y_S0 = 382.38   # South outer gable wall (V9..V10)
Y_S1 = 391.61   # South step-out to intermediate wing (V7..V8)
Y_P0 = 398.35   # South edge of central portico (V5..V6)
Y_P1 = 408.95   # North edge of central portico (V3..V4)
Y_N1 = 415.63   # North step-back to outer wing (V1..V2)
Y_N0 = 424.90   # North outer gable wall (V0..V11)
Y_CTR = 0.5 * (Y_P0 + Y_P1)  # 403.65 m (exact center of portico & front entry!)

EXT_T = 0.34    # Exterior brick masonry + drywall furring thickness

# Exact 2018 5-ft 3DEP LiDAR NDHM Measured Elevations (in2018_29951885_12_ndhm.tif)
Z_BASE = 0.00
Z_F1 = 0.45           # Raised brick foundation & porch deck level
Z_F1_CEIL = 3.45      # 3.00 m formal 1F clear ceiling height
Z_F2 = 3.65           # 2F residential finished floor
Z_F2_CEIL = 6.45      # 2.80 m 2F clear ceiling height
Z_F3 = 6.65           # 3F residential finished floor
Z_F3_CEIL = 9.40      # 2.75 m 3F clear ceiling height
Z_EAVE = 9.65         # LiDAR-measured wall eave (9.55-9.85 m)
Z_RIDGE_MAIN = 12.25  # LiDAR-measured main central ridge (12.1-12.3 m)
Z_RIDGE_WING = 11.85  # LiDAR-measured outer wing gable ridge (11.6-11.9 m)
Z_PORTICO_PEAK = 11.70  # LiDAR-measured central portico pediment peak (11.6-11.7 m)
Z_CHIMNEY_TOP = 13.05   # LiDAR-measured West rooftop brick exhaust chimney (12.9-13.1 m)

# Window Centers across ALL 11 East Bays (exact match to pike_chapter_house_2023.jpg!)
# Outer South (2): 384.85, 389.10 | Interm South (2): 393.55, 396.55 | Portico (3): 400.35, 403.65, 406.95
# Interm North (2): 410.75, 413.75 | Outer North (2): 418.15, 422.40
EAST_OUTER_S_YS = [384.85, 389.10]
EAST_MID_YS = [393.55, 396.55, 400.35, 403.65, 406.95, 410.75, 413.75]
EAST_OUTER_N_YS = [418.15, 422.40]

# West Parking-Lot Facade Window Centers (9 clean bays x 3 floors, skipping rear door at Y=402.45 on 1F!)
WEST_YS = [385.00, 389.40, 394.10, 398.10, 402.45, 407.60, 411.60, 416.80, 421.80]
# North & South Gable End Window Centers (2 bays x 3 floors on each gable end!)
END_XS = [-282.40, -277.50]

# Story Window Vertical Spans (1.06 m wide x 1.62 m tall on 1F/2F, 1.48 m tall on 3F!)
WIN_W = 1.06
WIN_ZS = [
    (Z_F1 + 0.88, Z_F1 + 2.50),  # 1F: 1.33..2.95 m
    (Z_F2 + 0.85, Z_F2 + 2.47),  # 2F: 4.50..6.12 m
    (Z_F3 + 0.82, Z_F3 + 2.30),  # 3F: 7.47..8.95 m
]


def _load_packed(fname, colorspace="sRGB"):
    p = TEX_DIR / fname
    img = bpy.data.images.load(str(p), check_existing=True)
    img.colorspace_settings.name = colorspace
    try:
        img.pack()
    except Exception:
        pass
    return img


def _pbr_mat(name, color, rough=0.55, metal=0.0, coat=0.0, emit_col=None, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emit_col is not None and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit_col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


def _tex_mat(name, fname, rough=0.65, scale=(1.0, 1.0, 1.0), bump_fname=None, bump_str=0.22,
             use_uv=False, alpha_clip=False, emit_str=0.0, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = _load_packed(fname, "sRGB")
    if use_uv:
        tex.extension = "CLIP"
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    else:
        tex.projection = "BOX"
        tex.projection_blend = 0.08
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if alpha_clip:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if emit_str > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    if bump_fname:
        bt = nt.nodes.new("ShaderNodeTexImage")
        bt.image = _load_packed(bump_fname, "Non-Color")
        if not use_uv:
            bt.projection = "BOX"
            bt.projection_blend = 0.08
        nt.links.new(mp.outputs["Vector"], bt.inputs["Vector"])
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump_str
        bn.inputs["Distance"].default_value = 0.015
        nt.links.new(bt.outputs["Color"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _glass_mat(name, frosted=False):
    """Single-sheet Backfacing Clear Glazing or Double-Sided Milky Frosted Privacy Glazing."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    if frosted:
        # True double-sided frosted privacy glass (milky diffused light from BOTH inside & outside!)
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        df.inputs["Color"].default_value = (0.90, 0.93, 0.95, 1.0)
        df.inputs["Roughness"].default_value = 0.55
        mix_fr = nt.nodes.new("ShaderNodeMixShader")
        mix_fr.inputs["Fac"].default_value = 0.72
        nt.links.new(tr.outputs[0], mix_fr.inputs[1])
        nt.links.new(df.outputs[0], mix_fr.inputs[2])
        mix_sh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
        nt.links.new(mix_fr.outputs[0], mix_sh.inputs[1])
        nt.links.new(tr.outputs[0], mix_sh.inputs[2])
        nt.links.new(mix_sh.outputs[0], out.inputs["Surface"])
        return m
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.80, 0.88, 0.95, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    mix_ext.inputs["Fac"].default_value = 0.24
    nt.links.new(tr.outputs[0], mix_ext.inputs[1])
    nt.links.new(gl.outputs[0], mix_ext.inputs[2])
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs[0], mix_bf.inputs[1])
    nt.links.new(tr.outputs[0], mix_bf.inputs[2])
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_bf.outputs[0], mix_sh.inputs[1])
    nt.links.new(tr.outputs[0], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs[0], out.inputs["Surface"])
    return m


def build_materials():
    """Create and return complete packed material library for Pi Kappa Alpha."""
    M = {}
    # Exterior
    M["brick"] = _tex_mat("PKA_Brick", "pike_brick_albedo.png", rough=0.80, scale=(0.42, 0.42, 0.42),
                          bump_fname="pike_brick_bump.png", bump_str=0.28)
    M["brick_dark"] = _pbr_mat("PKA_Brick_Foundation", (0.28, 0.14, 0.11), rough=0.84)
    M["metal_roof"] = _tex_mat("PKA_Metal_Roof", "pike_metal_roof.png", rough=0.38, metal=0.45, scale=(0.35, 0.35, 0.35))
    M["trim_white"] = _pbr_mat("PKA_Trim_White", (0.91, 0.90, 0.87), rough=0.36)
    M["shutter_white"] = _pbr_mat("PKA_Shutter_White", (0.89, 0.88, 0.85), rough=0.40)
    M["siding_white"] = _tex_mat("PKA_Pediment_Siding", "pike_siding_white.png", rough=0.44, scale=(0.55, 0.55, 0.55))
    M["limestone"] = _pbr_mat("PKA_Limestone", (0.80, 0.77, 0.71), rough=0.72)
    M["concrete"] = _pbr_mat("PKA_Concrete", (0.68, 0.67, 0.64), rough=0.82)
    M["wrought_iron"] = _pbr_mat("PKA_Wrought_Iron", (0.06, 0.06, 0.07), rough=0.36, metal=0.82)
    M["gold_3d"] = _pbr_mat("PKA_Gold_Letters", (0.84, 0.66, 0.22), rough=0.24, metal=0.90)
    M["glass_ext"] = _glass_mat("PKA_Glass_Ext", frosted=False)
    M["glass_frosted"] = _glass_mat("PKA_Glass_Frosted", frosted=True)
    M["bench_wood"] = _pbr_mat("PKA_Bench_Wood", (0.34, 0.21, 0.13), rough=0.62)
    M["mulch"] = _pbr_mat("PKA_Mulch", (0.18, 0.12, 0.08), rough=0.92)
    M["bark"] = _pbr_mat("PKA_Bark", (0.20, 0.14, 0.10), rough=0.88)
    M["foliage_box"] = _pbr_mat("PKA_Foliage_Boxwood", (0.10, 0.24, 0.09), rough=0.68)
    M["foliage_pine"] = _pbr_mat("PKA_Foliage_Evergreen", (0.07, 0.18, 0.08), rough=0.72)
    M["foliage_red"] = _pbr_mat("PKA_Foliage_Crabapple", (0.28, 0.07, 0.07), rough=0.62)
    M["tex_frieze"] = _tex_mat("PKA_Frieze_Sign", "pike_frieze_sign.png", rough=0.36, use_uv=True)
    M["tex_crest"] = _tex_mat("PKA_Crest_Shield", "pike_crest_shield.png", rough=0.32, use_uv=True, alpha_clip=True)
    M["tex_patio"] = _tex_mat("PKA_Patio_PKA", "pike_patio_pka.png", rough=0.76, use_uv=True)

    # Interior Architecture
    M["plaster_cream"] = _pbr_mat("PKA_Plaster_Cream", (0.86, 0.83, 0.77), rough=0.78)
    M["plaster_warm"] = _pbr_mat("PKA_Plaster_Warm", (0.82, 0.78, 0.71), rough=0.78)
    M["wainscot_wh"] = _pbr_mat("PKA_Wainscot_White", (0.91, 0.90, 0.87), rough=0.38)
    M["ceil_white"] = _pbr_mat("PKA_Ceiling_White", (0.93, 0.92, 0.90), rough=0.84)
    M["foyer_tile"] = _tex_mat("PKA_Foyer_Marble", "pike_foyer_tile.png", rough=0.22, scale=(0.55, 0.55, 0.55))
    M["oak_floor"] = _tex_mat("PKA_Oak_Floor", "pike_oak_floor.png", rough=0.36, scale=(0.45, 0.45, 0.45))
    M["carpet_garnet"] = _pbr_mat("PKA_Carpet_Garnet", (0.12, 0.015, 0.020), rough=0.92)
    M["tile_kitchen"] = _pbr_mat("PKA_Tile_Kitchen", (0.24, 0.10, 0.07), rough=0.48)
    M["tile_bath"] = _pbr_mat("PKA_Tile_Bath", (0.82, 0.81, 0.78), rough=0.26)
    M["subway_tile"] = _pbr_mat("PKA_Subway_Tile", (0.92, 0.92, 0.90), rough=0.20, coat=0.25)
    M["stall_panel"] = _pbr_mat("PKA_Stall_Panel", (0.64, 0.63, 0.60), rough=0.38)

    # Furniture & Decor (deep AgX-calibrated Georgian Garnet, Cognac Leather & Polished Mahogany!)
    M["mahogany"] = _pbr_mat("PKA_Mahogany", (0.095, 0.028, 0.012), rough=0.28, coat=0.28)
    M["walnut"] = _pbr_mat("PKA_Walnut", (0.11, 0.062, 0.032), rough=0.32, coat=0.20)
    M["oak_furn"] = _pbr_mat("PKA_Oak_Furn", (0.34, 0.20, 0.095), rough=0.36)
    M["leather_cognac"] = _pbr_mat("PKA_Leather_Cognac", (0.16, 0.055, 0.022), rough=0.34, coat=0.18)
    M["fabric_garnet"] = _pbr_mat("PKA_Fabric_Garnet", (0.13, 0.014, 0.018), rough=0.84)
    M["fabric_gold"] = _pbr_mat("PKA_Fabric_Gold", (0.62, 0.44, 0.12), rough=0.76)
    M["fabric_cream"] = _pbr_mat("PKA_Fabric_Cream", (0.84, 0.80, 0.73), rough=0.82)
    M["linen_white"] = _pbr_mat("PKA_Linen_White", (0.92, 0.91, 0.88), rough=0.84)
    M["felt_garnet"] = _pbr_mat("PKA_Billiard_Felt", (0.15, 0.016, 0.022), rough=0.88)
    M["brass"] = _pbr_mat("PKA_Brass", (0.80, 0.63, 0.24), rough=0.24, metal=0.92)
    M["chrome"] = _pbr_mat("PKA_Chrome", (0.84, 0.86, 0.88), rough=0.14, metal=0.95)
    M["stainless"] = _pbr_mat("PKA_Stainless", (0.74, 0.76, 0.78), rough=0.26, metal=0.88)
    M["porcelain"] = _pbr_mat("PKA_Porcelain", (0.94, 0.94, 0.93), rough=0.12, coat=0.45)
    M["marble_wh"] = _pbr_mat("PKA_Marble_Counter", (0.89, 0.88, 0.86), rough=0.18, coat=0.25)
    M["mirror"] = _pbr_mat("PKA_Mirror", (0.90, 0.92, 0.94), rough=0.03, metal=0.98)
    M["charred_log"] = _pbr_mat("PKA_Charred_Log", (0.10, 0.07, 0.05), rough=0.92)
    M["hearth_fire"] = _pbr_mat("PKA_Hearth_Embers", (1.0, 0.38, 0.06), rough=0.5, emit_col=(1.0, 0.42, 0.08), emit_str=6.5)
    M["warm_glow"] = _pbr_mat("PKA_Warm_Glow", (1.0, 0.93, 0.78), rough=0.35, emit_col=(1.0, 0.92, 0.76), emit_str=4.5)
    M["emerald_lamp"] = _pbr_mat("PKA_Emerald_Lamp", (0.06, 0.42, 0.18), rough=0.22, emit_col=(0.12, 0.62, 0.26), emit_str=2.2)
    M["book_red"] = _pbr_mat("PKA_Book_Red", (0.46, 0.10, 0.10), rough=0.65)
    M["book_navy"] = _pbr_mat("PKA_Book_Navy", (0.10, 0.16, 0.34), rough=0.65)
    M["book_green"] = _pbr_mat("PKA_Book_Green", (0.10, 0.28, 0.16), rough=0.65)
    M["book_tan"] = _pbr_mat("PKA_Book_Tan", (0.58, 0.44, 0.26), rough=0.65)
    M["tex_rug_garnet"] = _tex_mat("PKA_Rug_Garnet", "pike_rug_garnet.png", rough=0.88, use_uv=True)
    M["tex_rug_suite"] = _tex_mat("PKA_Rug_Suite", "pike_rug_suite.png", rough=0.88, use_uv=True)
    M["tex_charter"] = _tex_mat("PKA_Charter_1922", "pike_charter_1922.png", rough=0.32, use_uv=True)
    M["tex_composite"] = _tex_mat("PKA_Composite", "pike_composite.png", rough=0.34, use_uv=True)
    M["tex_art_campus"] = _tex_mat("PKA_Art_Campus", "pike_art_campus.png", rough=0.40, use_uv=True)
    M["tex_art_house"] = _tex_mat("PKA_Art_House", "pike_art_house.png", rough=0.38, use_uv=True)
    M["tex_tv"] = _tex_mat("PKA_TV_Screen", "pike_tv_screen.png", rough=0.14, use_uv=True, emit_str=1.6)
    M["tex_whiteboard"] = _tex_mat("PKA_Whiteboard", "pike_whiteboard.png", rough=0.18, use_uv=True)
    M["tex_laptop"] = _tex_mat("PKA_Laptop_Screen", "pike_laptop_screen.png", rough=0.16, use_uv=True, emit_str=1.4)
    M["tex_exit"] = _tex_mat("PKA_Exit_Sign", "pike_exit_sign.png", rough=0.24, use_uv=True, emit_str=3.2)
    return M


def bm_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0):
    if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
        return []
    vs = [
        bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
        bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1)),
    ]
    faces = []
    for ids in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        f = bm.faces.new([vs[i] for i in ids])
        f.material_index = mat_idx
        faces.append(f)
    return faces


def bm_cyl(bm, cx, cy, z0, z1, r0, r1=None, segs=12, mat_idx=0):
    if r1 is None:
        r1 = r0
    bot = [bm.verts.new((cx + r0 * math.cos(2 * math.pi * i / segs),
                         cy + r0 * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
    top = [bm.verts.new((cx + r1 * math.cos(2 * math.pi * i / segs),
                         cy + r1 * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new([bot[i], bot[j], top[j], top[i]]).material_index = mat_idx
    if r0 > 1e-4:
        bm.faces.new(list(reversed(bot))).material_index = mat_idx
    if r1 > 1e-4:
        bm.faces.new(top).material_index = mat_idx


def bm_uv_quad(bm, p0, p1, p2, p3, mat_idx, uv_layer):
    vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
    f = bm.faces.new(vs)
    f.material_index = mat_idx
    for loop, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop[uv_layer].uv = uv
    return f


def bm_wall_with_openings(bm, axis, fixed, t0, t1, u_min, u_max, z_min, z_max, openings, mat_idx):
    """Punched wall slab along 'x' (fixed=Y, span=X) or 'y' (fixed=X, span=Y) with exact rectangular cutouts."""
    us = sorted(set([u_min, u_max] + [v for op in openings for v in (op[0], op[1]) if u_min < v < u_max]))
    zs = sorted(set([z_min, z_max] + [v for op in openings for v in (op[2], op[3]) if z_min < v < z_max]))
    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        um = 0.5 * (ua + ub)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zm = 0.5 * (za + zb)
            if any(op[0] <= um <= op[1] and op[2] <= zm <= op[3] for op in openings):
                continue
            if axis == "x":
                bm_box(bm, ua, ub, fixed + t0, fixed + t1, za, zb, mat_idx)
            else:
                bm_box(bm, fixed + t0, fixed + t1, ua, ub, za, zb, mat_idx)


def finish_mesh(bm, name, mats, coll, root):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    obj.parent = root
    return obj


def add_area_light(name, loc, sx, sy, energy, coll, root, color=(1.0, 0.94, 0.84)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    coll.objects.link(lo)
    lo.parent = root
    return lo
