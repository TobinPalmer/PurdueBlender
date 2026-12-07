"""Second-Pass Exterior + Full 3-Story Walkable Interior Builder for Pi Kappa Phi (Omega Chapter).

Stable Asset ID  : massing_pi_kappa_phi_50e4645
Export Collection: Asset_massing_pi_kappa_phi_50e4645
Scene Name       : Building_massing_pi_kappa_phi_50e4645
Address          : 330 N. Grant Street, West Lafayette, IN (Purdue GIS FID 799)
Coordinate Frame : Campus world space (identity placement per modular/manifest.json);
                   exact 9-vertex GIS FID 799 footprint rotated +0.553 deg CCW around SW origin (301.1946, -89.0919).

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python modular/buildings/build_massing_pi_kappa_phi_50e4645_second_pass.py < /dev/null
"""
import math
import os
import bpy
import numpy as np
from mathutils import Vector

ASSET_ID = 'massing_pi_kappa_phi_50e4645'
COLL_NAME = f'Asset_{ASSET_ID}'
SCENE_NAME = f'Building_{ASSET_ID}'
OUTPUT_BLEND = os.path.join('modular', 'buildings', f'{ASSET_ID}.blend')

# Exact orthogonal UV frame derived from Purdue GIS FID 799 (campus world meters, identity placement!)
# SW corner v06 = (301.1946, -89.0919); +U = East (0.0 .. 16.30 m), +V = North along Grant St (0.0 .. 23.103 m)
OX, OY = 301.1946, -89.0919
UX, UY = 0.999953, 0.009645
VX, VY = -0.009645, 0.999953
ANG_U = math.atan2(UY, UX)

# Exact GIS Footprint Dimensions
U_WEST = 0.000
U_STEP = 10.755
U_EAST = 16.300
V_SOUTH = 0.000
V_STEP_S = 3.124
V_STEP_N = 19.990
V_NORTH = 23.103
V_MID = 0.5 * (V_SOUTH + V_NORTH)  # 11.5515

# Verified Tudor Architectural Vertical Datums (meters above grade Z = 0.0)
Z_L1 = 0.14
Z_CEIL_L1 = 3.35
Z_L2 = 3.60
Z_CEIL_L2 = 6.42
Z_L3 = 6.68
Z_CEIL_L3 = 9.48
Z_EAVE = 6.50
Z_RIDGE = 11.45
Z_FLAT_ROOF = 9.82
Z_FLAT_PARAPET = 10.22
WALL_T = 0.42


def uvz_to_world(u, v, z):
    return (OX + u * UX + v * VX, OY + u * UY + v * VY, z)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.render.engine = 'CYCLES'
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    return coll


# ---------------------------------------------------------------------------
# Portable Procedural PBR Materials (Zero External Dependencies!)
# ---------------------------------------------------------------------------
def build_materials():
    M = {}

    def simple_mat(name, col, rough=0.65, metal=0.0, coat=0.0, emit=None, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bs = m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value = (*col, 1.0)
        bs.inputs['Roughness'].default_value = rough
        bs.inputs['Metallic'].default_value = metal
        if 'Coat Weight' in bs.inputs:
            bs.inputs['Coat Weight'].default_value = coat
        if emit is not None:
            bs.inputs['Emission Color'].default_value = (*emit, 1.0)
            bs.inputs['Emission Strength'].default_value = emit_str
        m.diffuse_color = (*col, 1.0)
        M[name] = m
        return m

    def add_uv_coord_nodes(nt):
        ns, lk = nt.nodes, nt.links
        geom = ns.new('ShaderNodeNewGeometry')
        sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], sep.inputs['Vector'])
        mx = ns.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = UX + VX
        my = ns.new('ShaderNodeMath'); my.operation = 'MULTIPLY'; my.inputs[1].default_value = UY + VY
        lk.new(sep.outputs['X'], mx.inputs[0]); lk.new(sep.outputs['Y'], my.inputs[0])
        auv = ns.new('ShaderNodeMath'); auv.operation = 'ADD'
        lk.new(mx.outputs['Value'], auv.inputs[0]); lk.new(my.outputs['Value'], auv.inputs[1])
        cvec = ns.new('ShaderNodeCombineXYZ')
        lk.new(auv.outputs['Value'], cvec.inputs['X']); lk.new(sep.outputs['Z'], cvec.inputs['Y'])
        return geom, cvec, sep

    # 1. Signature Irregular Coursed Warm-Buff/Gray Indiana Limestone Ashlar (V2: chapter_house_front_undated_2021-copy.jpg!)
    stone = simple_mat('PKP_AshlarStone', (0.56, 0.51, 0.44), rough=0.84)
    nt = stone.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom, cvec, _ = add_uv_coord_nodes(nt)
    btex = ns.new('ShaderNodeTexBrick')
    btex.offset = 0.45; btex.inputs['Scale'].default_value = 1.65
    btex.inputs['Mortar Size'].default_value = 0.028; btex.inputs['Mortar Smooth'].default_value = 0.06
    btex.inputs['Brick Width'].default_value = 0.85; btex.inputs['Row Height'].default_value = 0.36
    btex.inputs['Color1'].default_value = (0.64, 0.58, 0.49, 1.0)  # warm buff limestone blocks
    btex.inputs['Color2'].default_value = (0.43, 0.39, 0.34, 1.0)  # weathered warm-gray blocks
    btex.inputs['Mortar'].default_value = (0.28, 0.26, 0.23, 1.0)  # shadowed recessed stone joints
    lk.new(cvec.outputs['Vector'], btex.inputs['Vector'])
    n2 = ns.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 3.5; n2.inputs['Detail'].default_value = 8.0
    lk.new(geom.outputs['Position'], n2.inputs['Vector'])
    nrp = ns.new('ShaderNodeValToRGB')
    nrp.color_ramp.elements[0].position = 0.25; nrp.color_ramp.elements[0].color = (0.82, 0.80, 0.78, 1.0)
    nrp.color_ramp.elements[1].position = 0.80; nrp.color_ramp.elements[1].color = (1.0, 0.99, 0.96, 1.0)
    lk.new(n2.outputs['Fac'], nrp.inputs['Fac'])
    cmix = ns.new('ShaderNodeMix'); cmix.data_type = 'RGBA'; cmix.blend_type = 'MULTIPLY'; cmix.inputs['Factor'].default_value = 0.55
    lk.new(btex.outputs['Color'], cmix.inputs[6]); lk.new(nrp.outputs['Color'], cmix.inputs[7])
    lk.new(cmix.outputs[2], bs.inputs['Base Color'])
    bmp = ns.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.42; bmp.inputs['Distance'].default_value = 0.022
    lk.new(btex.outputs['Fac'], bmp.inputs['Height']); lk.new(bmp.outputs['Normal'], bs.inputs['Normal'])

    # 2. Smooth Cut Indiana Limestone Trim (arches, piers, belt courses, crest, parapet coping)
    trim = simple_mat('PKP_LimestoneTrim', (0.72, 0.67, 0.58), rough=0.74)
    nt = trim.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    tn = ns.new('ShaderNodeTexNoise'); tn.inputs['Scale'].default_value = 4.5; tn.inputs['Detail'].default_value = 6.0
    trp = ns.new('ShaderNodeValToRGB')
    trp.color_ramp.elements[0].position = 0.25; trp.color_ramp.elements[0].color = (0.66, 0.61, 0.53, 1.0)
    trp.color_ramp.elements[1].position = 0.78; trp.color_ramp.elements[1].color = (0.78, 0.73, 0.64, 1.0)
    lk.new(geom.outputs['Position'], tn.inputs['Vector']); lk.new(tn.outputs['Fac'], trp.inputs['Fac'])
    lk.new(trp.outputs['Color'], bs.inputs['Base Color'])
    tbmp = ns.new('ShaderNodeBump'); tbmp.inputs['Strength'].default_value = 0.10; tbmp.inputs['Distance'].default_value = 0.008
    lk.new(tn.outputs['Fac'], tbmp.inputs['Height']); lk.new(tbmp.outputs['Normal'], bs.inputs['Normal'])

    # 3. Dark Brown-Charcoal Architectural Roof Shingles (V2/V4!)
    shing = simple_mat('PKP_RoofShingle', (0.12, 0.10, 0.09), rough=0.88)
    nt = shing.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom, cvec, sep = add_uv_coord_nodes(nt)
    stex = ns.new('ShaderNodeTexBrick')
    stex.offset = 0.5; stex.inputs['Scale'].default_value = 3.2
    stex.inputs['Brick Width'].default_value = 0.75; stex.inputs['Row Height'].default_value = 0.22
    stex.inputs['Mortar Size'].default_value = 0.025; stex.inputs['Mortar Smooth'].default_value = 0.04
    stex.inputs['Color1'].default_value = (0.145, 0.118, 0.102, 1.0)
    stex.inputs['Color2'].default_value = (0.088, 0.072, 0.064, 1.0)
    stex.inputs['Mortar'].default_value = (0.045, 0.038, 0.034, 1.0)
    lk.new(cvec.outputs['Vector'], stex.inputs['Vector'])
    lk.new(stex.outputs['Color'], bs.inputs['Base Color'])
    sbmp = ns.new('ShaderNodeBump'); sbmp.inputs['Strength'].default_value = 0.35; sbmp.inputs['Distance'].default_value = 0.014
    lk.new(stex.outputs['Fac'], sbmp.inputs['Height']); lk.new(sbmp.outputs['Normal'], bs.inputs['Normal'])

    # 4. Light-Gray Flat EPDM Rear Roof Membrane (A1: esri_aerial_z19_330_n_grant.jpg!)
    simple_mat('PKP_FlatRoofEPDM', (0.52, 0.53, 0.52), rough=0.86)
    simple_mat('PKP_DarkTrim', (0.075, 0.055, 0.045), rough=0.38, metal=0.25)   # Dark espresso Tudor frames/bargeboards/soffits
    simple_mat('PKP_DarkBronze', (0.055, 0.048, 0.042), rough=0.32, metal=0.65)
    simple_mat('PKP_SilverMetal', (0.68, 0.70, 0.72), rough=0.30, metal=0.80)
    simple_mat('PKP_Stainless', (0.78, 0.80, 0.82), rough=0.20, metal=0.92)
    simple_mat('PKP_BrassGold', (0.76, 0.60, 0.22), rough=0.26, metal=0.82)
    simple_mat('PKP_Concrete', (0.56, 0.55, 0.52), rough=0.80)

    # 5. Crystal-Clear Exterior Window Glazing (capped Fresnel -> bright daylight inside & realistic reflection outside!)
    glass = bpy.data.materials.new('PKP_Glass')
    glass.use_nodes = True
    nt = glass.node_tree; ns = nt.nodes; lk = nt.links
    for n in list(ns):
        if n.type != 'OUTPUT_MATERIAL':
            ns.remove(n)
    out = ns['Material Output']
    tr = ns.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.74, 0.82, 0.86, 1.0)
    gl = ns.new('ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value = (0.76, 0.85, 0.92, 1.0); gl.inputs['Roughness'].default_value = 0.04
    fr = ns.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.48
    mf = ns.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = 0.34
    lk.new(fr.outputs['Fac'], mf.inputs[0])
    mix = ns.new('ShaderNodeMixShader'); lk.new(mf.outputs['Value'], mix.inputs['Fac']); lk.new(tr.outputs['BSDF'], mix.inputs[1]); lk.new(gl.outputs['BSDF'], mix.inputs[2])
    lp = ns.new('ShaderNodeLightPath')
    mix2 = ns.new('ShaderNodeMixShader')
    tr_sh = ns.new('ShaderNodeBsdfTransparent'); tr_sh.inputs['Color'].default_value = (0.94, 0.96, 0.98, 1.0)
    lk.new(lp.outputs['Is Shadow Ray'], mix2.inputs['Fac']); lk.new(mix.outputs['Shader'], mix2.inputs[1]); lk.new(tr_sh.outputs['BSDF'], mix2.inputs[2])
    lk.new(mix2.outputs['Shader'], out.inputs['Surface'])
    glass.diffuse_color = (0.14, 0.24, 0.30, 0.35)
    M['PKP_Glass'] = glass

    # Interior clear glass (mirrors/shower doors/casework)
    ig = bpy.data.materials.new('PKP_IntGlass')
    ig.use_nodes = True
    nt = ig.node_tree; ns = nt.nodes; lk = nt.links
    for n in list(ns):
        if n.type != 'OUTPUT_MATERIAL':
            ns.remove(n)
    out = ns['Material Output']
    tr = ns.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.95, 0.98, 0.99, 1.0)
    gl = ns.new('ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value = (0.92, 0.96, 1.0, 1.0); gl.inputs['Roughness'].default_value = 0.025
    fr = ns.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.45
    mf = ns.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = 0.20
    lk.new(fr.outputs['Fac'], mf.inputs[0])
    mix = ns.new('ShaderNodeMixShader'); lk.new(mf.outputs['Value'], mix.inputs['Fac']); lk.new(tr.outputs['BSDF'], mix.inputs[1]); lk.new(gl.outputs['BSDF'], mix.inputs[2])
    lp = ns.new('ShaderNodeLightPath')
    mix2 = ns.new('ShaderNodeMixShader')
    lk.new(lp.outputs['Is Shadow Ray'], mix2.inputs['Fac']); lk.new(mix.outputs['Shader'], mix2.inputs[1]); lk.new(tr.outputs['BSDF'], mix2.inputs[2])
    lk.new(mix2.outputs['Shader'], out.inputs['Surface'])
    ig.diffuse_color = (0.85, 0.95, 0.98, 0.14)
    M['PKP_IntGlass'] = ig

    # 6. Warm Residential Interior Materials (Tudor Oak, Plaster, Hardwood, Marble Foyer, Carpet, Tile, Leather)
    simple_mat('PKP_Plaster', (0.91, 0.88, 0.82), rough=0.76)
    simple_mat('PKP_CeilingWhite', (0.95, 0.94, 0.92), rough=0.80)
    # Warm Honey-Oak Plank Hardwood Floor (Chapter Room, Library, Dining Room!)
    wood = simple_mat('PKP_Hardwood', (0.42, 0.25, 0.11), rough=0.34, coat=0.35)
    nt = wood.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], sep.inputs['Vector'])
    pvec = ns.new('ShaderNodeCombineXYZ'); lk.new(sep.outputs['X'], pvec.inputs['X']); lk.new(sep.outputs['Y'], pvec.inputs['Y'])
    wtex = ns.new('ShaderNodeTexBrick'); wtex.offset = 0.35; wtex.inputs['Scale'].default_value = 2.0
    wtex.inputs['Brick Width'].default_value = 2.4; wtex.inputs['Row Height'].default_value = 0.24
    wtex.inputs['Mortar Size'].default_value = 0.008; wtex.inputs['Mortar Smooth'].default_value = 0.05
    wtex.inputs['Color1'].default_value = (0.46, 0.27, 0.12, 1.0)
    wtex.inputs['Color2'].default_value = (0.31, 0.18, 0.08, 1.0)
    wtex.inputs['Mortar'].default_value = (0.16, 0.09, 0.04, 1.0)
    lk.new(pvec.outputs['Vector'], wtex.inputs['Vector']); lk.new(wtex.outputs['Color'], bs.inputs['Base Color'])

    # Classic Checkerboard Cream & Charcoal Marble Foyer Floor
    foy = simple_mat('PKP_FoyerTile', (0.78, 0.76, 0.72), rough=0.18, coat=0.65)
    nt = foy.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    chk = ns.new('ShaderNodeTexChecker'); chk.inputs['Scale'].default_value = 2.0
    chk.inputs['Color1'].default_value = (0.86, 0.83, 0.77, 1.0)
    chk.inputs['Color2'].default_value = (0.14, 0.15, 0.16, 1.0)
    lk.new(geom.outputs['Position'], chk.inputs['Vector']); lk.new(chk.outputs['Color'], bs.inputs['Base Color'])

    # Linear Striated Residential Corridor & Dorm Carpet Tile
    carp = simple_mat('PKP_Carpet', (0.28, 0.25, 0.22), rough=0.92)
    nt = carp.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], sep.inputs['Vector'])
    sx = ns.new('ShaderNodeMath'); sx.operation = 'MULTIPLY'; sx.inputs[1].default_value = 10.0; lk.new(sep.outputs['X'], sx.inputs[0])
    sy = ns.new('ShaderNodeMath'); sy.operation = 'MULTIPLY'; sy.inputs[1].default_value = 2.0; lk.new(sep.outputs['Y'], sy.inputs[0])
    sv = ns.new('ShaderNodeCombineXYZ'); lk.new(sx.outputs['Value'], sv.inputs['X']); lk.new(sy.outputs['Value'], sv.inputs['Y'])
    cn = ns.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 3.0; cn.inputs['Detail'].default_value = 8.0
    lk.new(sv.outputs['Vector'], cn.inputs['Vector'])
    crp = ns.new('ShaderNodeValToRGB')
    crp.color_ramp.elements[0].position = 0.25; crp.color_ramp.elements[0].color = (0.20, 0.18, 0.16, 1.0)
    crp.color_ramp.elements[1].position = 0.75; crp.color_ramp.elements[1].color = (0.36, 0.33, 0.29, 1.0)
    lk.new(cn.outputs['Fac'], crp.inputs['Fac']); lk.new(crp.outputs['Color'], bs.inputs['Base Color'])

    # Ceramic Bathroom & Commercial Kitchen Quarry Tile
    simple_mat('PKP_BathTile', (0.85, 0.84, 0.81), rough=0.22, coat=0.55)
    simple_mat('PKP_KitchenTile', (0.44, 0.22, 0.16), rough=0.35, coat=0.25)
    simple_mat('PKP_Granite', (0.24, 0.23, 0.22), rough=0.18, coat=0.70)
    simple_mat('PKP_Oak', (0.46, 0.28, 0.13), rough=0.38, coat=0.20)
    simple_mat('PKP_Walnut', (0.22, 0.12, 0.06), rough=0.36, coat=0.25)
    simple_mat('PKP_DarkWood', (0.14, 0.08, 0.045), rough=0.40)
    simple_mat('PKP_LeatherBrown', (0.24, 0.11, 0.055), rough=0.44, coat=0.20)
    simple_mat('PKP_PiKappBlue', (0.04, 0.14, 0.44), rough=0.65)        # Pi Kappa Phi Royal Blue
    simple_mat('PKP_PiKappGold', (0.82, 0.64, 0.12), rough=0.42, metal=0.25)  # Pi Kappa Phi Gold
    simple_mat('PKP_CrimsonRug', (0.42, 0.08, 0.07), rough=0.88)
    simple_mat('PKP_PoolFelt', (0.06, 0.36, 0.14), rough=0.85)          # Classic green billiards felt
    simple_mat('PKP_WhiteLinen', (0.94, 0.93, 0.90), rough=0.72)
    simple_mat('PKP_Charcoal', (0.14, 0.14, 0.15), rough=0.48, metal=0.40)
    simple_mat('PKP_WhitePorcelain', (0.95, 0.95, 0.94), rough=0.16, coat=0.65)
    simple_mat('PKP_Screen', (0.10, 0.18, 0.30), rough=0.16, emit=(0.18, 0.34, 0.56), emit_str=1.2)
    simple_mat('PKP_WarmGlow', (1.0, 0.93, 0.80), rough=0.15, emit=(1.0, 0.92, 0.76), emit_str=8.5)
    simple_mat('PKP_FireGlow', (1.0, 0.42, 0.06), rough=0.2, emit=(1.0, 0.38, 0.04), emit_str=6.5)
    simple_mat('PKP_ExitGreen', (0.10, 0.96, 0.32), rough=0.2, emit=(0.12, 1.0, 0.36), emit_str=4.5)
    return M


# ---------------------------------------------------------------------------
# Strict Outward-Winding MeshBucket & Builder
# ---------------------------------------------------------------------------
class MeshBucket:
    def __init__(self, obj_name, mat):
        self.obj_name = obj_name
        self.mat = mat
        self.verts = []
        self.faces = []
        self.smooth_flags = []

    def add_quad(self, p0, p1, p2, p3, smooth=False):
        o = len(self.verts)
        self.verts.extend([p0, p1, p2, p3])
        self.faces.append((o, o + 1, o + 2, o + 3))
        self.smooth_flags.append(smooth)

    def add_poly(self, pts, smooth=False):
        if len(pts) < 3:
            return
        o = len(self.verts)
        self.verts.extend(pts)
        self.faces.append(tuple(range(o, o + len(pts))))
        self.smooth_flags.append(smooth)

    def add_box_uvz(self, u0, u1, v0, v1, z0, z1):
        if abs(u1 - u0) < 1e-5 or abs(v1 - v0) < 1e-5 or abs(z1 - z0) < 1e-5:
            return
        u0, u1 = min(u0, u1), max(u0, u1)
        v0, v1 = min(v0, v1), max(v0, v1)
        z0, z1 = min(z0, z1), max(z0, z1)
        c = [
            uvz_to_world(u0, v0, z0), uvz_to_world(u1, v0, z0),
            uvz_to_world(u1, v1, z0), uvz_to_world(u0, v1, z0),
            uvz_to_world(u0, v0, z1), uvz_to_world(u1, v0, z1),
            uvz_to_world(u1, v1, z1), uvz_to_world(u0, v1, z1),
        ]
        self.add_quad(c[0], c[3], c[2], c[1])
        self.add_quad(c[4], c[5], c[6], c[7])
        self.add_quad(c[0], c[1], c[5], c[4])
        self.add_quad(c[2], c[3], c[7], c[6])
        self.add_quad(c[3], c[0], c[4], c[7])
        self.add_quad(c[1], c[2], c[6], c[5])

    def add_prism_uv(self, poly_uv, z0, z1):
        """Extrude a CCW 2D (u, v) polygon vertically from z0 to z1 with strict outward CCW winding."""
        n = len(poly_uv)
        if n < 3 or abs(z1 - z0) < 1e-5:
            return
        bot = [uvz_to_world(u, v, z0) for u, v in poly_uv]
        top = [uvz_to_world(u, v, z1) for u, v in poly_uv]
        self.add_poly(list(reversed(bot)))
        self.add_poly(top)
        for i in range(n):
            j = (i + 1) % n
            self.add_quad(bot[i], bot[j], top[j], top[i])

    def add_rot_box_uvz(self, cu, cv, cz, du, dv, dz, yaw_deg=0.0):
        a = math.radians(yaw_deg)
        ca, sa = math.cos(a), math.sin(a)
        hu, hv, hz = du / 2.0, dv / 2.0, dz / 2.0
        local = [(-hu, -hv, -hz), (hu, -hv, -hz), (hu, hv, -hz), (-hu, hv, -hz),
                 (-hu, -hv, hz), (hu, -hv, hz), (hu, hv, hz), (-hu, hv, hz)]
        c = [uvz_to_world(cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, cz + lz) for lu, lv, lz in local]
        self.add_quad(c[0], c[3], c[2], c[1])
        self.add_quad(c[4], c[5], c[6], c[7])
        self.add_quad(c[0], c[1], c[5], c[4])
        self.add_quad(c[2], c[3], c[7], c[6])
        self.add_quad(c[3], c[0], c[4], c[7])
        self.add_quad(c[1], c[2], c[6], c[5])

    def add_cyl_uvz(self, cu, cv, z0, z1, r, segs=18, smooth=True):
        bot = [uvz_to_world(cu + r * math.cos(2 * math.pi * i / segs),
                            cv + r * math.sin(2 * math.pi * i / segs), z0) for i in range(segs)]
        top = [uvz_to_world(cu + r * math.cos(2 * math.pi * i / segs),
                            cv + r * math.sin(2 * math.pi * i / segs), z1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self.add_quad(bot[i], bot[j], top[j], top[i], smooth=smooth)
        self.add_poly(list(reversed(bot)))
        self.add_poly(top)

    def build(self, coll):
        if not self.faces:
            return None
        me = bpy.data.meshes.new(self.obj_name + '_Mesh')
        me.from_pydata(self.verts, [], self.faces)
        me.materials.append(self.mat)
        if any(self.smooth_flags):
            for fi, poly in enumerate(me.polygons):
                if fi < len(self.smooth_flags) and self.smooth_flags[fi]:
                    poly.use_smooth = True
        me.update()
        ob = bpy.data.objects.new(self.obj_name, me)
        coll.objects.link(ob)
        return ob


class Builder:
    def __init__(self, coll, mats):
        self.coll = coll
        self.mats = mats
        self.buckets = {}

    def get(self, group, mat_name):
        key = (group, mat_name)
        if key not in self.buckets:
            self.buckets[key] = MeshBucket(f'PKP_{group}_{mat_name.replace("PKP_", "")}', self.mats[mat_name])
        return self.buckets[key]

    def box(self, group, mat_name, u0, u1, v0, v1, z0, z1):
        self.get(group, mat_name).add_box_uvz(u0, u1, v0, v1, z0, z1)

    def prism(self, group, mat_name, poly_uv, z0, z1):
        self.get(group, mat_name).add_prism_uv(poly_uv, z0, z1)

    def rbox(self, group, mat_name, cu, cv, cz, du, dv, dz, yaw_deg=0.0):
        self.get(group, mat_name).add_rot_box_uvz(cu, cv, cz, du, dv, dz, yaw_deg)

    def cyl(self, group, mat_name, cu, cv, z0, z1, r, segs=18, smooth=True):
        self.get(group, mat_name).add_cyl_uvz(cu, cv, z0, z1, r, segs, smooth=smooth)

    def rod(self, group, mat_name, p0_uvz, p1_uvz, r0, r1=None, segs=10):
        if r1 is None:
            r1 = r0
        w0 = Vector(uvz_to_world(*p0_uvz))
        w1 = Vector(uvz_to_world(*p1_uvz))
        axis = w1 - w0
        L = axis.length
        if L < 1e-5:
            return
        ez = axis / L
        ref = Vector((0.0, 0.0, 1.0)) if abs(ez.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        ex = ez.cross(ref).normalized()
        ey = ez.cross(ex).normalized()
        r_0 = [tuple(w0 + (ex * math.cos(2 * math.pi * i / segs) + ey * math.sin(2 * math.pi * i / segs)) * r0) for i in range(segs)]
        r_1 = [tuple(w1 + (ex * math.cos(2 * math.pi * i / segs) + ey * math.sin(2 * math.pi * i / segs)) * r1) for i in range(segs)]
        b = self.get(group, mat_name)
        for i in range(segs):
            j = (i + 1) % segs
            b.add_quad(r_0[i], r_0[j], r_1[j], r_1[i], smooth=True)
        b.add_poly(list(reversed(r_0)))
        b.add_poly(r_1)

    def sloped_slab(self, group, mat_name, quad_top_uvz, thick=0.22):
        """Emit a closed sloped roof/soffit slab from 4 CCW top-surface (u, v, z) corners."""
        top = [uvz_to_world(*p) for p in quad_top_uvz]
        bot = [uvz_to_world(p[0], p[1], p[2] - thick) for p in quad_top_uvz]
        b = self.get(group, mat_name)
        b.add_quad(top[0], top[1], top[2], top[3])
        b.add_quad(bot[3], bot[2], bot[1], bot[0])
        for i in range(4):
            j = (i + 1) % 4
            b.add_quad(bot[i], bot[j], top[j], top[i])

    def sloped_u(self, group, mat_name, u0, u1, v0, v1, z0_lo, z0_hi, z1_lo, z1_hi):
        c = [
            uvz_to_world(u0, v0, z0_lo), uvz_to_world(u1, v0, z1_lo),
            uvz_to_world(u1, v1, z1_lo), uvz_to_world(u0, v1, z0_lo),
            uvz_to_world(u0, v0, z0_hi), uvz_to_world(u1, v0, z1_hi),
            uvz_to_world(u1, v1, z1_hi), uvz_to_world(u0, v1, z0_hi),
        ]
        b = self.get(group, mat_name)
        b.add_quad(c[0], c[3], c[2], c[1])
        b.add_quad(c[4], c[5], c[6], c[7])
        b.add_quad(c[0], c[1], c[5], c[4])
        b.add_quad(c[2], c[3], c[7], c[6])
        b.add_quad(c[3], c[0], c[4], c[7])
        b.add_quad(c[1], c[2], c[6], c[5])

    def add_3d_text(self, name, body, u, v, z, facing, size, extrude, mat_name):
        fc = bpy.data.curves.new(name + '_Curve', type='FONT')
        fc.body = body
        fc.size = size
        fc.extrude = extrude
        fc.align_x = 'CENTER'
        fc.align_y = 'CENTER'
        fc.space_line = 1.15
        fc.resolution_u = 4
        ob = bpy.data.objects.new(name, fc)
        self.coll.objects.link(ob)
        ob.location = uvz_to_world(u, v, z)
        if facing == '-U':
            ob.rotation_euler = (math.pi / 2.0, 0.0, ANG_U - math.pi / 2.0)
        elif facing == '+U':
            ob.rotation_euler = (math.pi / 2.0, 0.0, ANG_U + math.pi / 2.0)
        elif facing == '-V':
            ob.rotation_euler = (math.pi / 2.0, 0.0, ANG_U)
        elif facing == '+V':
            ob.rotation_euler = (math.pi / 2.0, 0.0, ANG_U + math.pi)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        me.materials.append(self.mats[mat_name])
        mob = bpy.data.objects.new(name, me)
        mob.matrix_world = ob.matrix_world.copy()
        self.coll.objects.link(mob)
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.curves.remove(fc, do_unlink=True)
        return mob

    def commit_all(self):
        return [ob for b in self.buckets.values() if (ob := b.build(self.coll))]


# ---------------------------------------------------------------------------
# True Punched Ashlar Stone Wall + Tudor Window / Bay / Arch / Dormer Helpers
# ---------------------------------------------------------------------------
def add_punched_wall(B, axis, outer_coord, s0, s1, z0, z1, thickness, outward_sign,
                     openings, group='ExtWall', mat='PKP_AshlarStone', interior_plaster=True):
    """Build true punched ashlar stone wall with strictly disjoint (>=10mm) plaster liner & 4-sided window reveals."""
    c_stone_in = outer_coord - outward_sign * (thickness - 0.068)
    c_dry_out = outer_coord - outward_sign * (thickness - 0.052)
    c_dry_in = outer_coord - outward_sign * thickness
    c0, c1 = min(outer_coord, c_stone_in), max(outer_coord, c_stone_in)
    ci0, ci1 = min(c_dry_out, c_dry_in), max(c_dry_out, c_dry_in)

    def emit(sa, sb, za, zb):
        if sb - sa < 0.01 or zb - za < 0.01:
            return
        za_dw = max(za + 0.012, Z_L1 + 0.012)
        zb_dw = min(zb - 0.012, Z_CEIL_L3 - 0.012)
        if axis == 'V':
            B.box(group, mat, c0, c1, sa, sb, za, zb)
            if interior_plaster and zb_dw - za_dw > 0.02:
                B.box('IntWall', 'PKP_Plaster', ci0, ci1, sa + 0.012, sb - 0.012, za_dw, zb_dw)
        else:
            B.box(group, mat, sa, sb, c0, c1, za, zb)
            if interior_plaster and zb_dw - za_dw > 0.02:
                B.box('IntWall', 'PKP_Plaster', sa + 0.012, sb - 0.012, ci0, ci1, za_dw, zb_dw)

    zs = {round(z0, 4), round(z1, 4)}
    valid = []
    for oa, ob, za, zb in openings:
        oa2, ob2 = max(s0, min(oa, ob)), min(s1, max(oa, ob))
        za2, zb2 = max(z0, min(za, zb)), min(z1, max(za, zb))
        if ob2 - oa2 > 0.02 and zb2 - za2 > 0.02:
            valid.append((oa2, ob2, za2, zb2))
            zs.add(round(za2, 4))
            zs.add(round(zb2, 4))
            if interior_plaster and zb2 <= Z_CEIL_L3 + 0.05:
                r_out = outer_coord - outward_sign * 0.21
                r_in = c_dry_in + outward_sign * 0.008
                r0, r1 = min(r_out, r_in), max(r_out, r_in)
                rt = 0.022
                zl_r = max(za2 + 0.010, Z_L1 + 0.010)
                zh_r = zb2 - 0.010
                is_true_bot = abs(za2 - min(za, zb)) < 0.005 and za2 > 0.30
                is_true_top = abs(zb2 - max(za, zb)) < 0.005
                if axis == 'V':
                    B.box('IntWall', 'PKP_Plaster', r0, r1, oa2 + 0.010, oa2 + rt, zl_r, zh_r)
                    B.box('IntWall', 'PKP_Plaster', r0, r1, ob2 - rt, ob2 - 0.010, zl_r, zh_r)
                    if is_true_top:
                        B.box('IntWall', 'PKP_Plaster', r0, r1, oa2 + rt + 0.004, ob2 - rt - 0.004, zh_r - 0.016, zh_r)
                    if is_true_bot:
                        B.box('IntWall', 'PKP_Plaster', r0, r1, oa2 + rt + 0.004, ob2 - rt - 0.004, zl_r, zl_r + 0.016)
                else:
                    B.box('IntWall', 'PKP_Plaster', oa2 + 0.010, oa2 + rt, r0, r1, zl_r, zh_r)
                    B.box('IntWall', 'PKP_Plaster', ob2 - rt, ob2 - 0.010, r0, r1, zl_r, zh_r)
                    if is_true_top:
                        B.box('IntWall', 'PKP_Plaster', oa2 + rt + 0.004, ob2 - rt - 0.004, r0, r1, zh_r - 0.016, zh_r)
                    if is_true_bot:
                        B.box('IntWall', 'PKP_Plaster', oa2 + rt + 0.004, ob2 - rt - 0.004, r0, r1, zl_r, zl_r + 0.016)
    z_sorted = sorted(zs)
    for zi in range(len(z_sorted) - 1):
        za, zb = z_sorted[zi], z_sorted[zi + 1]
        zmid = 0.5 * (za + zb)
        spans = sorted((oa, ob) for oa, ob, oza, ozb in valid if oza < zmid < ozb)
        cur = s0
        for oa, ob in spans:
            if oa > cur + 0.005:
                emit(cur, oa, za, zb)
            cur = max(cur, ob)
        if s1 > cur + 0.005:
            emit(cur, s1, za, zb)


def add_tudor_window(B, axis, outer_coord, outward_sign, sa, sb, za, zb, ops_list,
                     panes=2, horizontal_bar=False, sill_stone=True):
    """Dark-espresso framed recessed Tudor window w/ pale Indiana limestone sill & crystal-clear glass (0 coplanar!)."""
    ops_list.append((sa, sb, za, zb))
    c_fr = outer_coord - outward_sign * 0.14
    c_gl = outer_coord - outward_sign * 0.16
    f0, f1 = c_fr - 0.048, c_fr + 0.048
    g0, g1 = c_gl - 0.005, c_gl + 0.005

    def wbox(mat, s_lo, s_hi, z_lo, z_hi, x_lo, x_hi):
        if axis == 'V':
            B.box('ExtTrim', mat, min(x_lo, x_hi), max(x_lo, x_hi), s_lo, s_hi, z_lo, z_hi)
        else:
            B.box('ExtTrim', mat, s_lo, s_hi, min(x_lo, x_hi), max(x_lo, x_hi), z_lo, z_hi)

    if sill_stone:
        wbox('PKP_LimestoneTrim', sa - 0.06, sb + 0.06, za - 0.12, za - 0.014,
             outer_coord - outward_sign * 0.12, outer_coord + outward_sign * 0.055)
    # Outer dark-espresso perimeter frame (strictly 14mm inset from stone opening edges!)
    ft = 0.058
    wbox('PKP_DarkTrim', sa + 0.014, sa + 0.014 + ft, za + 0.014, zb - 0.014, f0, f1)
    wbox('PKP_DarkTrim', sb - 0.014 - ft, sb - 0.014, za + 0.014, zb - 0.014, f0, f1)
    wbox('PKP_DarkTrim', sa + 0.014 + ft + 0.004, sb - 0.014 - ft - 0.004, za + 0.014, za + 0.014 + ft, f0, f1)
    wbox('PKP_DarkTrim', sa + 0.014 + ft + 0.004, sb - 0.014 - ft - 0.004, zb - 0.014 - ft, zb - 0.014, f0, f1)
    if panes >= 2:
        for k in range(1, panes):
            sm = sa + (sb - sa) * (k / panes)
            wbox('PKP_DarkTrim', sm - 0.024, sm + 0.024, za + 0.076, zb - 0.076, f0 + 0.004, f1 - 0.004)
    if horizontal_bar:
        zm = 0.5 * (za + zb)
        wbox('PKP_DarkTrim', sa + 0.076, sb - 0.076, zm - 0.020, zm + 0.020, f0 + 0.004, f1 - 0.004)
    # Single clean clear glass pane inset 6mm from mullions (0 coplanar!)
    wbox('PKP_Glass', sa + 0.078, sb - 0.078, za + 0.078, zb - 0.078, g0, g1)


def add_gothic_diamond_window(B, outer_u, vc, za, zb, ops_list):
    """Narrow dark-framed pointed-arch leaded diamond-mullion window flanking 3-arch porch (V2!)."""
    w = 0.68
    sa, sb = vc - w / 2, vc + w / 2
    ops_list.append((sa, sb, za, zb))
    c_fr = outer_u + 0.14
    B.box('ExtTrim', 'PKP_LimestoneTrim', outer_u - 0.055, outer_u + 0.12, sa - 0.05, sb + 0.05, za - 0.12, za - 0.014)
    B.box('ExtTrim', 'PKP_DarkTrim', c_fr - 0.045, c_fr + 0.045, sa + 0.014, sa + 0.068, za + 0.014, zb - 0.014)
    B.box('ExtTrim', 'PKP_DarkTrim', c_fr - 0.045, c_fr + 0.045, sb - 0.068, sb - 0.014, za + 0.014, zb - 0.014)
    B.box('ExtTrim', 'PKP_DarkTrim', c_fr - 0.045, c_fr + 0.045, sa + 0.072, sb - 0.072, za + 0.014, za + 0.068)
    B.box('ExtTrim', 'PKP_DarkTrim', c_fr - 0.045, c_fr + 0.045, sa + 0.072, sb - 0.072, zb - 0.068, zb - 0.014)
    B.box('ExtTrim', 'PKP_Glass', c_fr + 0.015, c_fr + 0.025, sa + 0.074, sb - 0.074, za + 0.074, zb - 0.074)
    # Leaded diagonal diamond mullions (rod lattice cleanly in front of glass!)
    for z_step in np.linspace(za + 0.18, zb - 0.38, 4):
        B.rod('ExtTrim', 'PKP_DarkTrim', (c_fr - 0.012, sa + 0.08, z_step), (c_fr - 0.012, sb - 0.08, z_step + 0.34), 0.011, 0.011, segs=6)
        B.rod('ExtTrim', 'PKP_DarkTrim', (c_fr - 0.012, sb - 0.08, z_step), (c_fr - 0.012, sa + 0.08, z_step + 0.34), 0.011, 0.011, segs=6)


def add_projecting_bay_window(B, vc, ops_list):
    """Broad 3-sided trapezoidal projecting ground-floor Tudor bay window w/ hipped shingle roof cap (V2!).
    Spans V = vc - 1.92 .. vc + 1.92, projects 0.85m west to U = -0.85.
    """
    v_lo, v_hi = vc - 1.92, vc + 1.92
    v_f0, v_f1 = vc - 1.24, vc + 1.24
    u_proj = -0.84
    # Punch wide clear opening in West stone wall so interior Great Room & Library open directly into the bay window!
    ops_list.append((v_lo + 0.12, v_hi - 0.12, 0.72, 2.76))
    # 1. Trapezoidal coursed ashlar limestone plinth base (Z = 0.00 .. 0.77) + stone water-table sill (0.78..0.88)
    poly_base = [(u_proj, v_f0), (-0.010, v_lo), (-0.010, v_hi), (u_proj, v_f1)]
    B.prism('ExtWall', 'PKP_AshlarStone', poly_base, 0.000, 0.77)
    poly_sill = [(u_proj - 0.05, v_f0 - 0.03), (-0.010, v_lo - 0.04), (-0.010, v_hi + 0.04), (u_proj - 0.05, v_f1 + 0.03)]
    B.prism('ExtTrim', 'PKP_LimestoneTrim', poly_sill, 0.780, 0.88)
    # Interior oak window seat bench inside the bay alcove!
    poly_seat = [(u_proj + 0.16, v_f0 + 0.10), (0.40, v_lo + 0.16), (0.40, v_hi - 0.16), (u_proj + 0.16, v_f1 - 0.10)]
    B.prism('IntFurn', 'PKP_Oak', poly_seat, 0.74, 0.81)
    # 2. Dark-espresso 3-sided bay frame + mullions + clear glass!
    z0_b, z1_b = 0.89, 2.74
    # Corner & front vertical mullions
    for mu, mv in [(u_proj, v_f0), (u_proj, v_f1), (u_proj, vc - 0.42), (u_proj, vc + 0.42), (-0.04, v_lo + 0.06), (-0.04, v_hi - 0.06)]:
        B.box('ExtTrim', 'PKP_DarkTrim', mu - 0.055, mu + 0.055, mv - 0.055, mv + 0.055, z0_b, z1_b)
    # Front horizontal sill & head fascia + clear glass
    B.box('ExtTrim', 'PKP_DarkTrim', u_proj - 0.06, u_proj + 0.06, v_f0, v_f1, z0_b, z0_b + 0.08)
    B.box('ExtTrim', 'PKP_DarkTrim', u_proj - 0.06, u_proj + 0.06, v_f0, v_f1, z1_b - 0.14, z1_b)
    B.box('ExtTrim', 'PKP_Glass', u_proj + 0.02, u_proj + 0.03, v_f0 + 0.06, v_f1 - 0.06, z0_b + 0.085, z1_b - 0.145)
    # Angled side casement frames & glass panels
    for (p0, p1) in [((u_proj, v_f0), (0.0, v_lo)), ((0.0, v_hi), (u_proj, v_f1))]:
        B.rod('ExtTrim', 'PKP_DarkTrim', (p0[0], p0[1], z0_b + 0.04), (p1[0], p1[1], z0_b + 0.04), 0.042, 0.042, segs=6)
        B.rod('ExtTrim', 'PKP_DarkTrim', (p0[0], p0[1], z1_b - 0.07), (p1[0], p1[1], z1_b - 0.07), 0.068, 0.068, segs=6)
        # Clear angled glass quad
        bg = B.get('ExtTrim', 'PKP_Glass')
        q0 = uvz_to_world(p0[0] + 0.02, p0[1], z0_b + 0.085)
        q1 = uvz_to_world(p1[0] + 0.02, p1[1], z0_b + 0.085)
        q2 = uvz_to_world(p1[0] + 0.02, p1[1], z1_b - 0.145)
        q3 = uvz_to_world(p0[0] + 0.02, p0[1], z1_b - 0.145)
        bg.add_quad(q0, q1, q2, q3)
    # 3. Shallow 3-sided hipped dark-brown shingle roof cap + espresso fascia cornice (Z = 2.75 .. 3.42)
    poly_cap_eave = [(u_proj - 0.14, v_f0 - 0.08), (-0.010, v_lo - 0.12), (-0.010, v_hi + 0.12), (u_proj - 0.14, v_f1 + 0.08)]
    B.prism('ExtTrim', 'PKP_DarkTrim', poly_cap_eave, 2.752, 2.86)
    # Hipped shingle roof planes rising cleanly from eave (Z=2.87) to wall line (U=0.0, Z=3.42)
    sh = B.get('ExtRoof', 'PKP_RoofShingle')
    e0 = uvz_to_world(u_proj - 0.14, v_f0 - 0.08, 2.87)
    e1 = uvz_to_world(0.00, v_lo - 0.12, 2.87)
    e2 = uvz_to_world(0.00, v_hi + 0.12, 2.87)
    e3 = uvz_to_world(u_proj - 0.14, v_f1 + 0.08, 2.87)
    r0 = uvz_to_world(0.00, v_f0 + 0.05, 3.42)
    r1 = uvz_to_world(0.00, v_f1 - 0.05, 3.42)
    sh.add_quad(e3, e0, r0, r1)  # Front west hipped slope
    sh.add_poly([e0, e1, r0])    # South hip triangle
    sh.add_poly([e2, e3, r1])    # North hip triangle


def add_barrel_dormer(B, vc, u_front=-0.05, u_back=2.95, z_base=7.30, z_eave=8.92, z_crown=9.36):
    """Compact segmental barrel-topped West roof dormer w/ dark shingle cheeks & 2-pane window (V2!)."""
    hw = 0.80
    v0, v1 = vc - hw, vc + hw
    # Side cheeks (recessed cleanly above limestone sill, ending cleanly at main West roof slope!)
    B.box('ExtTrim', 'PKP_DarkTrim', u_front, u_back, v0, v0 + 0.08, z_base + 0.128, z_eave)
    B.box('ExtTrim', 'PKP_DarkTrim', u_front, u_back, v1 - 0.08, v1, z_base + 0.128, z_eave)
    # Front sill & header framing 2-pane dormer window
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_front - 0.04, u_front + 0.14, v0 - 0.04, v1 + 0.04, z_base + 0.008, z_base + 0.12)
    B.box('ExtTrim', 'PKP_DarkTrim', u_front, u_front + 0.10, v0 + 0.085, v1 - 0.085, z_eave - 0.12, z_eave)
    B.box('ExtTrim', 'PKP_DarkTrim', u_front, u_front + 0.10, vc - 0.025, vc + 0.025, z_base + 0.128, z_eave - 0.125)
    B.box('ExtTrim', 'PKP_Glass', u_front + 0.045, u_front + 0.055, v0 + 0.09, v1 - 0.09, z_base + 0.132, z_eave - 0.13)
    # Smooth 12-segment curved barrel roof cap (dark espresso trim face + dark shingle roof shell!)
    segs = 12
    vs = np.linspace(v0 - 0.06, v1 + 0.06, segs + 1)
    zs = [z_eave + (z_crown - z_eave) * math.cos(math.pi * 0.5 * (v - vc) / (hw + 0.06)) for v in vs]
    sh = B.get('ExtRoof', 'PKP_RoofShingle')
    tr = B.get('ExtTrim', 'PKP_DarkTrim')
    for i in range(segs):
        p0 = uvz_to_world(u_front - 0.12, vs[i], zs[i])
        p1 = uvz_to_world(u_front - 0.12, vs[i + 1], zs[i + 1])
        p2 = uvz_to_world(u_back, vs[i + 1], zs[i + 1])
        p3 = uvz_to_world(u_back, vs[i], zs[i])
        q0 = uvz_to_world(u_front - 0.12, vs[i], zs[i] - 0.09)
        q1 = uvz_to_world(u_front - 0.12, vs[i + 1], zs[i + 1] - 0.09)
        q2 = uvz_to_world(u_back, vs[i + 1], zs[i + 1] - 0.09)
        q3 = uvz_to_world(u_back, vs[i], zs[i] - 0.09)
        sh.add_quad(p0, p3, p2, p1, smooth=True)
        tr.add_quad(q1, q2, q3, q0, smooth=True)
        # Front curved segmental lunette tympanum
        a0 = uvz_to_world(u_front - 0.02, vs[i], z_eave)
        a1 = uvz_to_world(u_front - 0.02, vs[i + 1], z_eave)
        tr.add_quad(a1, a0, p0, p1)


def add_three_arch_entry_porch(B, u_proj=-0.52):
    """ICONIC Pi Kappa Phi 3-Arch Stone Entry Porch + Raised Stone Parapet Block + Carved Heraldic Crest (V1/V2/V3!).
    Spans V = 8.35 .. 14.75, projecting west to U = -0.52, with deep recessed porch U = -0.52 .. 1.45!
    """
    v0, v1 = 8.35, 14.75
    u_inner = 0.00
    # 1. Three Contiguous Semicircular Stone Arches on Smooth Indiana Limestone Piers (V centers: 9.65, 11.55, 13.45!)
    # Clear arch widths = 1.42m each; 4 smooth limestone piers at 8.35..8.94, 10.36..10.84, 12.26..12.74, 14.16..14.75
    piers = [(8.35, 8.94), (10.36, 10.84), (12.26, 12.74), (14.16, 14.75)]
    arch_spans = [(8.94, 10.36), (10.84, 12.26), (12.74, 14.16)]
    z_imp = 2.28  # Arch springline / molded stone impost capital
    z_belt = 3.26  # Continuous horizontal pale limestone belt ledge above arches!
    # Stone entry porch floor slab & low granite front step (10mm inset from flanking main ashlar walls!)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.05, 1.44, v0 + 0.012, v1 - 0.012, 0.000, Z_L1)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.55, u_proj - 0.06, 10.45, 12.65, 0.000, 0.09)
    # 4 Solid Limestone Piers + Base Plinths + Molded Impost Capitals
    for pa, pb in piers:
        B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.02, u_inner - 0.010, pa + 0.010, pb - 0.010, Z_L1 + 0.008, 0.42)
        B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj, u_inner - 0.010, pa + 0.02, pb - 0.02, 0.428, z_imp - 0.12)
        B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.03, u_inner + 0.02, pa - 0.02, pb + 0.02, z_imp - 0.112, z_imp)
    # Side return ashlar cheeks closing porch sides behind the front stone piers (U=0.010..1.44, strictly disjoint!)
    B.box('ExtWall', 'PKP_AshlarStone', 0.010, 1.44, v0 + 0.022, v0 + 0.34, Z_L1 + 0.012, z_belt - 0.01)
    B.box('ExtWall', 'PKP_AshlarStone', 0.010, 1.44, v1 - 0.34, v1 - 0.022, Z_L1 + 0.012, z_belt - 0.01)
    # 3 Smooth 16-Segment Semicircular Stone Archivolts + Spandrel Masonry (ZERO polygon gaps!)
    st = B.get('ExtTrim', 'PKP_LimestoneTrim')
    segs = 16
    for aa, ab in arch_spans:
        am = 0.5 * (aa + ab)
        rad = 0.5 * (ab - aa)
        for i in range(segs):
            th0 = math.pi - math.pi * i / segs
            th1 = math.pi - math.pi * (i + 1) / segs
            vy0, vz0 = am + rad * math.cos(th0), z_imp + rad * math.sin(th0)
            vy1, vz1 = am + rad * math.cos(th1), z_imp + rad * math.sin(th1)
            # Spandrel trapezoid from curved intrados up to z_belt
            p0 = uvz_to_world(u_proj, vy0, vz0); p1 = uvz_to_world(u_proj, vy1, vz1)
            p2 = uvz_to_world(u_proj, vy1, z_belt); p3 = uvz_to_world(u_proj, vy0, z_belt)
            q0 = uvz_to_world(u_inner, vy0, vz0); q1 = uvz_to_world(u_inner, vy1, vz1)
            q2 = uvz_to_world(u_inner, vy1, z_belt); q3 = uvz_to_world(u_inner, vy0, z_belt)
            st.add_quad(p1, p0, p3, p2)                # West front spandrel face (-U)
            st.add_quad(q0, q1, q2, q3)                # East inner spandrel face (+U)
            st.add_quad(p0, p1, q1, q0, smooth=True)   # Smooth curved arch soffit!
    # Continuous horizontal pale limestone belt course ledge above the 3 arches (Z=3.265..3.46)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.12, u_inner + 0.02, v0 - 0.08, v1 + 0.08, z_belt + 0.005, 3.46)
    # Recessed Porch Ceiling Soffit (Z=3.20..3.25) + Dark Wood Porch Benches inside Left & Right Arches!
    B.box('ExtTrim', 'PKP_CeilingWhite', u_proj + 0.02, 1.44, v0 + 0.35, v1 - 0.35, 3.20, 3.25)
    for bv0, bv1 in [(8.78, 10.30), (12.80, 14.32)]:
        B.box('ExtTrim', 'PKP_DarkWood', 0.85, 1.38, bv0, bv1, Z_L1 + 0.42, Z_L1 + 0.48)
        B.box('ExtTrim', 'PKP_DarkWood', 1.28, 1.38, bv0, bv1, Z_L1 + 0.488, Z_L1 + 0.96)
        B.box('ExtTrim', 'PKP_DarkWood', 0.92, 1.32, bv0 + 0.08, bv0 + 0.16, Z_L1 + 0.012, Z_L1 + 0.412)
        B.box('ExtTrim', 'PKP_DarkWood', 0.92, 1.32, bv1 - 0.16, bv1 - 0.08, Z_L1 + 0.012, Z_L1 + 0.412)
    # Recessed Main Entry Wall at U = 1.45 (Dark Oak Entry Door w/ Gold Pi Kappa Phi Letters + Flanking Sidelight Windows!)
    porch_ops = [(10.95, 12.15, Z_L1, 2.52)]
    add_tudor_window(B, 'V', 1.45, -1, 9.10, 10.25, 0.95, 2.48, porch_ops, panes=2, horizontal_bar=True)
    add_tudor_window(B, 'V', 1.45, -1, 12.85, 14.00, 0.95, 2.48, porch_ops, panes=2, horizontal_bar=True)
    add_punched_wall(B, 'V', 1.45, v0 + 0.35, v1 - 0.35, Z_L1 + 0.010, 3.25, 0.34, -1, porch_ops, mat='PKP_AshlarStone')
    # Dark paneled oak main entrance door w/ brass handle, brass kickplate & gold Greek letters!
    B.box('ExtTrim', 'PKP_DarkWood', 1.54, 1.66, 10.98, 12.12, Z_L1 + 0.012, 2.49)
    B.box('ExtTrim', 'PKP_BrassGold', 1.515, 1.530, 11.04, 12.06, Z_L1 + 0.04, Z_L1 + 0.24)
    B.cyl('ExtTrim', 'PKP_BrassGold', 1.505, 11.12, 1.05, 1.18, 0.025, segs=10)
    B.add_3d_text('PKP_Door_Letters', 'PKP', 1.515, 11.55, 1.65, '-U', 0.18, 0.010, 'PKP_BrassGold')

    # 2. Upper Raised Central Stone Block (Z = 3.47 .. 7.35, projecting west to U = -0.52!)
    # Punched cleanly for 2 large 2F windows flanking the centered carved Pi Kappa Phi Heraldic Crest Panel!
    c2_ops = []
    add_tudor_window(B, 'V', u_proj, -1, 9.10, 10.55, 4.42, 6.08, c2_ops, panes=2)
    add_tudor_window(B, 'V', u_proj, -1, 12.55, 14.00, 4.42, 6.08, c2_ops, panes=2)
    add_punched_wall(B, 'V', u_proj, v0, v1, 3.47, 6.72, 0.44, -1, c2_ops, mat='PKP_AshlarStone')
    # Side stone cheeks connecting projecting central block back to main West wall U = 0.00!
    B.box('ExtWall', 'PKP_AshlarStone', u_proj + 0.02, -0.01, v0, v0 + 0.36, 3.47, 6.72)
    B.box('ExtWall', 'PKP_AshlarStone', u_proj + 0.02, -0.01, v1 - 0.36, v1, 3.47, 6.72)
    # Carved Square Indiana Limestone Pi Kappa Phi Heraldic Crest Panel centered between 2F windows (V2!)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.075, u_proj - 0.010, 11.12, 11.98, 4.82, 5.82)
    B.box('ExtTrim', 'PKP_AshlarStone', u_proj - 0.105, u_proj - 0.085, 11.24, 11.86, 4.94, 5.70)
    # Raised shield + star/crest sculptural relief in the panel center
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.138, u_proj - 0.115, 11.34, 11.76, 5.10, 5.56)
    B.cyl('ExtTrim', 'PKP_BrassGold', u_proj - 0.148, 11.55, 5.26, 5.42, 0.08, segs=8)
    # Upper limestone frieze band + projecting parapet coping cap (Z = 6.73 .. 7.36)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.08, -0.01, v0 - 0.06, v1 + 0.06, 6.73, 6.86)
    B.box('ExtWall', 'PKP_AshlarStone', u_proj, -0.01, v0, v1, 6.868, 7.22)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.10, 0.04, v0 - 0.08, v1 + 0.08, 7.228, 7.36)
    # Interior white plaster liner closing the central block side cheeks inside L2 Front Study Alcove
    B.box('IntWall', 'PKP_Plaster', u_proj + 0.45, 0.00, v0 + 0.37, v0 + 0.43, Z_L2 + 0.012, Z_CEIL_L2 - 0.012)
    B.box('IntWall', 'PKP_Plaster', u_proj + 0.45, 0.00, v1 - 0.43, v1 - 0.37, Z_L2 + 0.012, Z_CEIL_L2 - 0.012)


# ---------------------------------------------------------------------------
# Exterior Shell + Watertight Mitered Tudor Roof + Cross-Gables + Flat Rear Deck
# ---------------------------------------------------------------------------
def build_exterior(B):
    # =========================================================================
    # 1. WEST GRANT STREET FRONT FACADE (U = 0.00, V = 0.00 .. 23.103 — V1/V2/V3!)
    # =========================================================================
    # South Gable Pavilion (V=0.00..6.65) + South Transition (6.65..8.35)
    # Central Raised 3-Arch Block (8.35..14.75, built separately projecting to U=-0.52!)
    # North Transition (14.75..16.45) + North Gable Pavilion (16.45..23.103)
    west_s_ops = []
    add_projecting_bay_window(B, 3.32, west_s_ops)
    add_gothic_diamond_window(B, U_WEST, 7.50, 0.96, 2.42, west_s_ops)
    add_tudor_window(B, 'V', U_WEST, -1, 1.25, 2.65, 4.42, 6.08, west_s_ops, panes=2)
    add_tudor_window(B, 'V', U_WEST, -1, 3.95, 5.35, 4.42, 6.08, west_s_ops, panes=2)
    add_tudor_window(B, 'V', U_WEST, -1, 6.88, 8.12, 4.42, 6.08, west_s_ops, panes=2)
    add_punched_wall(B, 'V', U_WEST, V_SOUTH, 8.35, 0.00, Z_EAVE, WALL_T, -1, west_s_ops)

    west_n_ops = []
    add_projecting_bay_window(B, 19.78, west_n_ops)
    add_gothic_diamond_window(B, U_WEST, 15.60, 0.96, 2.42, west_n_ops)
    add_tudor_window(B, 'V', U_WEST, -1, 14.98, 16.22, 4.42, 6.08, west_n_ops, panes=2)
    add_tudor_window(B, 'V', U_WEST, -1, 17.75, 19.15, 4.42, 6.08, west_n_ops, panes=2)
    add_tudor_window(B, 'V', U_WEST, -1, 20.45, 21.85, 4.42, 6.08, west_n_ops, panes=2)
    add_punched_wall(B, 'V', U_WEST, 14.75, V_NORTH, 0.00, Z_EAVE, WALL_T, -1, west_n_ops)

    # Central Raised 3-Arch Stone Entry Porch & Heraldic Crest Block (V=8.35..14.75)
    add_three_arch_entry_porch(B, u_proj=-0.52)

    # Triangular Stone Front Gables (South V=0.00..6.65 & North V=16.45..23.103) punched cleanly for Attic Windows!
    for vg0, vg1, vgc in [(V_SOUTH, 6.65, 3.325), (16.45, V_NORTH, 19.775)]:
        g_ops = []
        add_tudor_window(B, 'V', U_WEST, -1, vgc - 0.72, vgc + 0.72, 7.62, 8.92, g_ops, panes=2)
        n_strips = 18
        zs_g = np.linspace(Z_EAVE, Z_RIDGE - 0.16, n_strips + 1)
        for i in range(n_strips):
            za, zb = zs_g[i], zs_g[i + 1]
            frac = (zb - Z_EAVE) / (Z_RIDGE - Z_EAVE)
            hw = max(0.18, 3.30 * (1.0 - frac))
            add_punched_wall(B, 'V', U_WEST, vgc - hw, vgc + hw, za, zb, WALL_T, -1, g_ops, interior_plaster=(za < Z_CEIL_L3 - 0.05))

    # =========================================================================
    # 2. SOUTH & NORTH FLANK WALLS + CROSS-GABLES (V4: recruitment_wide_view_2023.jpg & A1!)
    # =========================================================================
    # South Main Wall (V = 0.00, U = 0.00 .. 10.755)
    south_ops = []
    add_tudor_window(B, 'U', V_SOUTH, -1, 1.55, 3.15, 0.96, 2.58, south_ops, panes=2, horizontal_bar=True)
    add_tudor_window(B, 'U', V_SOUTH, -1, 1.55, 3.15, 4.42, 6.08, south_ops, panes=2)
    add_tudor_window(B, 'U', V_SOUTH, -1, 6.20, 8.75, 0.96, 2.58, south_ops, panes=3, horizontal_bar=True)
    add_tudor_window(B, 'U', V_SOUTH, -1, 6.20, 8.75, 4.42, 6.08, south_ops, panes=2)
    add_punched_wall(B, 'U', V_SOUTH, U_WEST + 0.432, U_STEP - 0.010, 0.00, Z_EAVE, WALL_T, -1, south_ops)
    # South Cross-Gable (U = 4.20 .. 10.755, peak U = 7.48, Z = 6.50 .. 11.45) w/ TWIN TALL ATTIC WINDOWS (exact match to V4!)
    sg_ops = []
    add_tudor_window(B, 'U', V_SOUTH, -1, 6.45, 7.28, 7.56, 9.16, sg_ops, panes=1, horizontal_bar=True)
    add_tudor_window(B, 'U', V_SOUTH, -1, 7.68, 8.51, 7.56, 9.16, sg_ops, panes=1, horizontal_bar=True)
    n_strips = 18
    zs_g = np.linspace(Z_EAVE, Z_RIDGE - 0.16, n_strips + 1)
    for i in range(n_strips):
        za, zb = zs_g[i], zs_g[i + 1]
        frac = (zb - Z_EAVE) / (Z_RIDGE - Z_EAVE)
        hw = max(0.18, 3.25 * (1.0 - frac))
        add_punched_wall(B, 'U', V_SOUTH, 7.48 - hw, 7.48 + hw, za, zb, WALL_T, -1, sg_ops, interior_plaster=(za < Z_CEIL_L3 - 0.05))

    # North Main Wall (V = 23.103, U = 0.00 .. 10.755) + North Cross-Gable (A1 aerial!)
    north_ops = []
    add_tudor_window(B, 'U', V_NORTH, +1, 1.55, 3.15, 0.96, 2.58, north_ops, panes=2, horizontal_bar=True)
    add_tudor_window(B, 'U', V_NORTH, +1, 1.55, 3.15, 4.42, 6.08, north_ops, panes=2)
    add_tudor_window(B, 'U', V_NORTH, +1, 6.20, 8.75, 0.96, 2.58, north_ops, panes=3, horizontal_bar=True)
    add_tudor_window(B, 'U', V_NORTH, +1, 6.20, 8.75, 4.42, 6.08, north_ops, panes=2)
    add_punched_wall(B, 'U', V_NORTH, U_WEST + 0.432, U_STEP - 0.010, 0.00, Z_EAVE, WALL_T, +1, north_ops)
    ng_ops = []
    add_tudor_window(B, 'U', V_NORTH, +1, 6.72, 8.24, 7.60, 9.02, ng_ops, panes=2)
    for i in range(n_strips):
        za, zb = zs_g[i], zs_g[i + 1]
        frac = (zb - Z_EAVE) / (Z_RIDGE - Z_EAVE)
        hw = max(0.18, 3.25 * (1.0 - frac))
        add_punched_wall(B, 'U', V_NORTH, 7.48 - hw, 7.48 + hw, za, zb, WALL_T, +1, ng_ops, interior_plaster=(za < Z_CEIL_L3 - 0.05))

    # =========================================================================
    # 3. STEPPED EAST RESIDENTIAL WING (U = 10.755 .. 16.300, V = 3.124 .. 19.990, Z = 0..10.22 m!)
    # Matches exact 9-vertex GIS FID 799 stepped corners (v00-v01-v02 & v03-v04-v05) & Esri aerial!
    # =========================================================================
    # Short East-facing return walls at U = 10.755 closing the S & N step-ins (stopping cleanly at Z_EAVE under Cross-Gable!)
    add_punched_wall(B, 'V', U_STEP, V_SOUTH + 0.432, V_STEP_S - 0.010, 0.00, Z_EAVE - 0.02, WALL_T, +1, [])
    add_punched_wall(B, 'V', U_STEP, V_STEP_N + 0.010, V_NORTH - 0.432, 0.00, Z_EAVE - 0.02, WALL_T, +1, [])
    # South flank of East Wing (V = 3.124, U = 10.755 .. 16.300)
    es_ops = []
    for z_lo, z_hi in [(0.96, 2.58), (4.42, 6.08), (7.48, 8.98)]:
        add_tudor_window(B, 'U', V_STEP_S, -1, 12.20, 14.80, z_lo, z_hi, es_ops, panes=2)
    add_punched_wall(B, 'U', V_STEP_S, U_STEP + 0.010, U_EAST, 0.00, Z_FLAT_PARAPET - 0.14, WALL_T, -1, es_ops)
    # North flank of East Wing (V = 19.990, U = 10.755 .. 16.300)
    en_ops = []
    for z_lo, z_hi in [(0.96, 2.58), (4.42, 6.08), (7.48, 8.98)]:
        add_tudor_window(B, 'U', V_STEP_N, +1, 12.20, 14.80, z_lo, z_hi, en_ops, panes=2)
    add_punched_wall(B, 'U', V_STEP_N, U_STEP + 0.010, U_EAST, 0.00, Z_FLAT_PARAPET - 0.14, WALL_T, +1, en_ops)
    # East Rear Alley Facade (U = 16.300, V = 3.124 .. 19.990) — 3 stories + rear alley service/entry door w/ canopy!
    east_ops = [(11.05, 12.35, Z_L1, 2.48)]  # Rear alley entry double/service door
    for vc in (5.60, 8.80, 14.30, 17.50):
        add_tudor_window(B, 'V', U_EAST, +1, vc - 0.85, vc + 0.85, 0.96, 2.58, east_ops, panes=2)
        add_tudor_window(B, 'V', U_EAST, +1, vc - 0.85, vc + 0.85, 4.42, 6.08, east_ops, panes=2)
        add_tudor_window(B, 'V', U_EAST, +1, vc - 0.85, vc + 0.85, 7.48, 8.98, east_ops, panes=2)
    # Center 2F/3F bathroom frosted/high windows above rear door
    add_tudor_window(B, 'V', U_EAST, +1, 10.95, 12.45, 4.85, 6.05, east_ops, panes=2)
    add_tudor_window(B, 'V', U_EAST, +1, 10.95, 12.45, 7.85, 8.95, east_ops, panes=2)
    add_punched_wall(B, 'V', U_EAST, V_STEP_S + 0.432, V_STEP_N - 0.432, 0.00, Z_FLAT_PARAPET - 0.14, WALL_T, +1, east_ops)
    # Rear Alley Entry Door + Limestone Stoop + Dark-Trim Metal Canopy
    B.box('ExtTrim', 'PKP_DarkWood', U_EAST - 0.24, U_EAST - 0.12, 11.08, 12.32, Z_L1 + 0.012, 2.435)
    B.box('ExtTrim', 'PKP_LimestoneTrim', U_EAST + 0.01, U_EAST + 1.10, 10.85, 12.55, 0.000, Z_L1)
    B.box('ExtTrim', 'PKP_DarkTrim', U_EAST + 0.01, U_EAST + 1.15, 10.75, 12.65, 2.56, 2.74)

    # Pale Indiana Limestone Parapet Coping wrapping the stepped East flat-roof wing!
    B.box('ExtTrim', 'PKP_LimestoneTrim', U_STEP, U_EAST + 0.08, V_STEP_S - 0.08, V_STEP_S + 0.44, Z_FLAT_PARAPET - 0.13, Z_FLAT_PARAPET)
    B.box('ExtTrim', 'PKP_LimestoneTrim', U_STEP, U_EAST + 0.08, V_STEP_N - 0.44, V_STEP_N + 0.08, Z_FLAT_PARAPET - 0.13, Z_FLAT_PARAPET)
    B.box('ExtTrim', 'PKP_LimestoneTrim', U_EAST - 0.44, U_EAST + 0.08, V_STEP_S + 0.45, V_STEP_N - 0.45, Z_FLAT_PARAPET - 0.13, Z_FLAT_PARAPET)

    # =========================================================================
    # 4. WATERTIGHT MITERED TUDOR SHINGLE ROOF + 3 BARREL DORMERS + FLAT EPDM REAR DECK!
    # Verified directly from A1 (esri_aerial_z19_330_n_grant.jpg), V2 & V4!
    # =========================================================================
    u_eave = -0.36
    u_ridge = 5.45
    def z_west_roof(u):
        return (Z_EAVE - 0.05) + ((u - u_eave) / (u_ridge - u_eave)) * (Z_RIDGE - (Z_EAVE - 0.05))
    # 4a. Central Main West Roof Slope (V = 6.65 .. 16.45) — PUNCHED CLEANLY around the 3 Barrel Dormers so daylight enters L3!
    u_dm_back = 2.90
    z_dm_back = z_west_roof(u_dm_back)
    # Upper continuous slope above the 3 dormers (U = 2.90 .. 5.45)
    B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
        (u_dm_back, 6.65, z_dm_back), (u_ridge, 6.65, Z_RIDGE),
        (u_ridge, 16.45, Z_RIDGE), (u_dm_back, 16.45, z_dm_back)
    ], thick=0.22)
    # Lower slope strips strictly between the 3 barrel dormers (12mm clear of dormer cheeks!)
    for vs0, vs1 in [(6.65, 8.638), (10.262, 10.738), (12.362, 12.838), (14.462, 16.45)]:
        B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
            (u_eave, vs0, Z_EAVE - 0.05), (u_dm_back, vs0, z_dm_back),
            (u_dm_back, vs1, z_dm_back), (u_eave, vs1, Z_EAVE - 0.05)
        ], thick=0.22)
    # Dark espresso eave fascia & underside soffit framing the 2 transition bays (10mm clear of roof slab & stone wall!)
    B.box('ExtTrim', 'PKP_DarkTrim', u_eave + 0.012, -0.010, 6.662, 8.338, Z_EAVE - 0.24, Z_EAVE - 0.12)
    B.box('ExtTrim', 'PKP_DarkTrim', u_eave + 0.012, -0.010, 14.762, 16.438, Z_EAVE - 0.24, Z_EAVE - 0.12)

    # 4b. Twin Steep Front Gables (South: V=-0.32..6.65, North: V=16.45..23.42) mitered seamlessly onto main ridge!
    for v_out, v_in, v_pk in [(V_SOUTH - 0.32, 6.65, 3.325), (V_NORTH + 0.32, 16.45, 19.775)]:
        if v_out < v_pk:
            B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
                (u_eave, v_out, Z_EAVE - 0.05), (u_ridge - 0.012, v_out, Z_EAVE - 0.05),
                (u_ridge - 0.012, v_pk, Z_RIDGE), (u_eave, v_pk, Z_RIDGE)
            ], thick=0.22)
            B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
                (u_eave, v_pk, Z_RIDGE), (u_ridge - 0.012, v_pk, Z_RIDGE),
                (u_ridge - 0.012, v_in, Z_RIDGE), (u_eave, v_in, Z_EAVE - 0.05)
            ], thick=0.22)
        else:
            B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
                (u_eave, v_pk, Z_RIDGE), (u_ridge - 0.012, v_pk, Z_RIDGE),
                (u_ridge - 0.012, v_out, Z_EAVE - 0.05), (u_eave, v_out, Z_EAVE - 0.05)
            ], thick=0.22)
            B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
                (u_eave, v_in, Z_EAVE - 0.05), (u_ridge - 0.012, v_in, Z_RIDGE),
                (u_ridge - 0.012, v_pk, Z_RIDGE), (u_eave, v_pk, Z_RIDGE)
            ], thick=0.22)
        B.rod('ExtTrim', 'PKP_DarkTrim', (u_eave + 0.02, v_out, Z_EAVE - 0.08), (u_eave + 0.02, v_pk, Z_RIDGE + 0.04), 0.11, 0.11, segs=6)
        B.rod('ExtTrim', 'PKP_DarkTrim', (u_eave + 0.02, v_in, Z_EAVE - 0.08), (u_eave + 0.02, v_pk, Z_RIDGE + 0.04), 0.11, 0.11, segs=6)

    # 4c. South & North Cross-Gable Shingle Roofs (U = 4.20 .. 10.95, ridge U = 7.48, Z = 11.45 -> Z_EAVE!)
    for v_face, v_back, sgn in [(V_SOUTH - 0.30, V_STEP_S + 0.06, -1), (V_NORTH + 0.30, V_STEP_N - 0.06, +1)]:
        v_lo, v_hi = min(v_face, v_back), max(v_face, v_back)
        B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
            (4.20, v_lo, Z_EAVE - 0.05), (7.48, v_lo, Z_RIDGE),
            (7.48, v_hi, Z_RIDGE), (4.20, v_hi, Z_EAVE - 0.05)
        ], thick=0.22)
        B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
            (7.48, v_lo, Z_RIDGE), (10.95, v_lo, Z_EAVE - 0.05),
            (10.95, v_hi, Z_EAVE - 0.05), (7.48, v_hi, Z_RIDGE)
        ], thick=0.22)
        B.rod('ExtTrim', 'PKP_DarkTrim', (4.20, v_face, Z_EAVE - 0.08), (7.48, v_face, Z_RIDGE + 0.04), 0.10, 0.10, segs=6)
        B.rod('ExtTrim', 'PKP_DarkTrim', (10.95, v_face, Z_EAVE - 0.08), (7.48, v_face, Z_RIDGE + 0.04), 0.10, 0.10, segs=6)

    # 4d. East Sloped Shingle Back Transition (U = 5.45 -> 8.55, Z = 11.45 -> 9.85) + Flat Light-Gray EPDM Rear Roof Deck!
    B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
        (u_ridge, V_STEP_S, Z_RIDGE), (8.55, V_STEP_S, Z_FLAT_ROOF + 0.08),
        (8.55, V_STEP_N, Z_FLAT_ROOF + 0.08), (u_ridge, V_STEP_N, Z_RIDGE)
    ], thick=0.22)
    # Continuous dark ridge cap along Main N-S Ridge (12mm inset from roof ends!)
    B.box('ExtRoof', 'PKP_DarkTrim', u_ridge - 0.14, u_ridge + 0.14, V_STEP_S + 0.012, V_STEP_N - 0.012, Z_RIDGE - 0.015, Z_RIDGE + 0.12)
    # Flat Light-Gray EPDM Rear Roof Deck (12mm clear of sloped back shingle edge at U=8.55!)
    B.box('ExtRoof', 'PKP_FlatRoofEPDM', 8.562, U_EAST - 0.42, V_STEP_S + 0.42, V_STEP_N - 0.42, Z_CEIL_L3 + 0.08, Z_FLAT_ROOF)
    # Exact Rooftop Mechanical Units & White Vent Stacks visible on Esri aerial (A1)!
    for rv in (10.6, 12.5):
        B.box('ExtRoof', 'PKP_Charcoal', 9.4, 11.3, rv - 0.65, rv + 0.65, Z_FLAT_ROOF + 0.008, Z_FLAT_ROOF + 0.72)
        B.box('ExtRoof', 'PKP_SilverMetal', 9.5, 11.2, rv - 0.55, rv + 0.55, Z_FLAT_ROOF + 0.725, Z_FLAT_ROOF + 0.78)
    for su, sv in [(11.4, 15.2), (12.2, 15.6), (11.6, 16.5), (12.8, 16.2), (13.4, 15.5)]:
        B.cyl('ExtRoof', 'PKP_WhitePorcelain', su, sv, Z_FLAT_ROOF + 0.008, Z_FLAT_ROOF + 0.92, 0.11, segs=12)
    B.box('ExtRoof', 'PKP_SilverMetal', 13.6, 14.9, 8.6, 9.9, Z_FLAT_ROOF + 0.008, Z_FLAT_ROOF + 0.34)  # Roof access hatch!

    # 4e. THREE Iconic Barrel-Topped Central West Roof Dormers (V = 9.45, 11.55, 13.65 — exact V2 count & profile!)
    for dvc in (9.45, 11.55, 13.65):
        add_barrel_dormer(B, dvc, u_front=-0.04, u_back=2.95, z_base=7.365, z_eave=8.92, z_crown=9.36)


# ---------------------------------------------------------------------------
# Interior Architectural Partitions, Doors, Stairs & Sculpted Residential Furniture
# ---------------------------------------------------------------------------
def add_int_wall_u(B, u_center, v0, v1, z0, z1, doors=(), thick=0.14, mat='PKP_Plaster'):
    """Interior partition wall along V at u=u_center with true punched doors + dark-oak door casings."""
    if v1 - v0 < 0.04:
        return
    u0, u1 = u_center - thick / 2.0, u_center + thick / 2.0
    za, zb = z0 + 0.012, z1 - 0.024
    ds = sorted((max(v0 + 0.05, da), min(v1 - 0.05, db), min(zb - 0.12, z0 + dh)) for da, db, dh in doors if db > da + 0.20)
    cur = v0
    for da, db, dh in ds:
        if da > cur + 0.02:
            B.box('IntWall', mat, u0, u1, cur, da, za, zb)
        if zb - dh > 0.04:
            B.box('IntWall', mat, u0, u1, da, db, dh, zb)
        B.box('IntTrim', 'PKP_DarkWood', u0 - 0.012, u1 + 0.012, da + 0.008, da + 0.052, za, dh - 0.008)
        B.box('IntTrim', 'PKP_DarkWood', u0 - 0.012, u1 + 0.012, db - 0.052, db - 0.008, za, dh - 0.008)
        B.box('IntTrim', 'PKP_DarkWood', u0 - 0.012, u1 + 0.012, da + 0.056, db - 0.056, dh - 0.052, dh - 0.008)
        if db - da < 1.25:
            B.box('IntTrim', 'PKP_Oak', u1 + 0.012, u1 + 0.052, da + 0.064, da + 0.62, za + 0.008, dh - 0.064)
        cur = db
    if v1 > cur + 0.02:
        B.box('IntWall', mat, u0, u1, cur, v1, za, zb)


def add_int_wall_v(B, v_center, u0, u1, z0, z1, doors=(), thick=0.14, mat='PKP_Plaster'):
    """Interior partition wall along U at v=v_center with true punched doors + dark-oak door casings."""
    if u1 - u0 < 0.04:
        return
    v0, v1 = v_center - thick / 2.0, v_center + thick / 2.0
    za, zb = z0 + 0.012, z1 - 0.024
    ds = sorted((max(u0 + 0.05, da), min(u1 - 0.05, db), min(zb - 0.12, z0 + dh)) for da, db, dh in doors if db > da + 0.20)
    cur = u0
    for da, db, dh in ds:
        if da > cur + 0.02:
            B.box('IntWall', mat, cur, da, v0, v1, za, zb)
        if zb - dh > 0.04:
            B.box('IntWall', mat, da, db, v0, v1, dh, zb)
        B.box('IntTrim', 'PKP_DarkWood', da + 0.008, da + 0.052, v0 - 0.012, v1 + 0.012, za, dh - 0.008)
        B.box('IntTrim', 'PKP_DarkWood', db - 0.052, db - 0.008, v0 - 0.012, v1 + 0.012, za, dh - 0.008)
        B.box('IntTrim', 'PKP_DarkWood', da + 0.056, db - 0.056, v0 - 0.012, v1 + 0.012, dh - 0.052, dh - 0.008)
        if db - da < 1.25:
            B.box('IntTrim', 'PKP_Oak', da + 0.064, da + 0.62, v1 + 0.012, v1 + 0.052, za + 0.008, dh - 0.064)
        cur = db
    if u1 > cur + 0.02:
        B.box('IntWall', mat, cur, u1, v0, v1, za, zb)


def add_ceiling_light(B, cu, cv, z_ceil, radius=0.16, style='flush'):
    """Cleanly disjoint residential warm ceiling fixture or brass Tudor chandelier."""
    if style == 'chandelier':
        B.cyl('IntLight', 'PKP_BrassGold', cu, cv, z_ceil - 0.052, z_ceil - 0.024, 0.08, segs=12)
        B.cyl('IntLight', 'PKP_BrassGold', cu, cv, z_ceil - 0.56, z_ceil - 0.056, 0.016, segs=8)
        B.cyl('IntLight', 'PKP_BrassGold', cu, cv, z_ceil - 0.60, z_ceil - 0.54, 0.34, segs=18)
        for k in range(6):
            ang = 2.0 * math.pi * k / 6.0
            bu = cu + 0.32 * math.cos(ang)
            bv = cv + 0.32 * math.sin(ang)
            B.cyl('IntLight', 'PKP_WarmGlow', bu, bv, z_ceil - 0.53, z_ceil - 0.41, 0.045, segs=10)
    elif style == 'billiards':
        B.cyl('IntLight', 'PKP_BrassGold', cu - 0.55, cv, z_ceil - 0.72, z_ceil - 0.024, 0.014, segs=8)
        B.cyl('IntLight', 'PKP_BrassGold', cu + 0.55, cv, z_ceil - 0.72, z_ceil - 0.024, 0.014, segs=8)
        B.box('IntLight', 'PKP_BrassGold', cu - 0.72, cu + 0.72, cv - 0.025, cv + 0.025, z_ceil - 0.76, z_ceil - 0.726)
        for du in (-0.56, 0.0, 0.56):
            B.cyl('IntLight', 'PKP_PoolFelt', cu + du, cv, z_ceil - 0.90, z_ceil - 0.770, 0.16, segs=14)
            B.cyl('IntLight', 'PKP_WarmGlow', cu + du, cv, z_ceil - 0.955, z_ceil - 0.910, 0.06, segs=10)
    else:
        B.cyl('IntLight', 'PKP_BrassGold', cu, cv, z_ceil - 0.050, z_ceil - 0.024, radius + 0.025, segs=14)
        B.cyl('IntLight', 'PKP_WarmGlow', cu, cv, z_ceil - 0.088, z_ceil - 0.058, radius, segs=14)


def add_wooden_chair(B, cu, cv, zf, yaw_deg=0.0, mat='PKP_Oak', pad_mat='PKP_LeatherBrown'):
    """Sculpted dining / study chair with 4 tapered legs, seat pad, connected side stiles & contoured backrest."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    for lu in (-0.19, 0.19):
        for lv in (-0.19, 0.19):
            B.rod('IntFurn', mat, pt(lu, lv, 0.018), pt(lu, lv, 0.44), 0.020, 0.018, segs=8)
    B.rbox('IntFurn', mat, cu, cv, zf + 0.455, 0.44, 0.44, 0.032, yaw_deg)
    B.rbox('IntFurn', pad_mat, cu, cv, zf + 0.494, 0.40, 0.40, 0.028, yaw_deg)
    for lu in (-0.18, 0.18):
        B.rod('IntFurn', mat, pt(lu, -0.19, 0.472), pt(lu, -0.22, 0.88), 0.019, 0.016, segs=8)
    for lz in (0.64, 0.82):
        bu, bv, bz = pt(0.0, -0.21, lz)
        B.rbox('IntFurn', mat, bu, bv, bz, 0.36, 0.034, 0.095, yaw_deg)


def add_chesterfield_sofa(B, cu, cv, zf, length=2.05, yaw_deg=0.0, mat='PKP_LeatherBrown'):
    """Tufted leather Tudor club sofa (or wingback armchair when length <= 0.95) with turned wood feet."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    hl = length / 2.0
    for lu in (-hl + 0.10, hl - 0.10):
        for lv in (-0.34, 0.34):
            fx, fy, _ = loc(lu, lv, 0.0)
            B.cyl('IntFurn', 'PKP_Walnut', fx, fy, zf + 0.018, zf + 0.11, 0.036, segs=10)
    B.rbox('IntFurn', mat, cu, cv, zf + 0.21, length, 0.84, 0.18, yaw_deg)
    n_cush = 3 if length > 1.5 else 1
    cw = (length - 0.32) / n_cush
    for k in range(n_cush):
        lu = -hl + 0.16 + cw * (k + 0.5)
        cx, cy, cz = loc(lu, 0.06, 0.37)
        B.rbox('IntFurn', mat, cx, cy, cz, cw - 0.025, 0.62, 0.125, yaw_deg)
    bx, by, bz = loc(0.0, -0.31, 0.58)
    B.rbox('IntFurn', mat, bx, by, bz, length - 0.04, 0.22, 0.52, yaw_deg)
    for sgn in (-1, 1):
        ax, ay, az = loc(sgn * (hl - 0.085), 0.04, 0.48)
        B.rbox('IntFurn', mat, ax, ay, az, 0.17, 0.74, 0.34, yaw_deg)


def add_fireplace(B, u_back, vc, zf):
    """Carved Indiana Limestone Tudor Chapter Fireplace w/ hearth, firebox, glowing logs, oak mantel & Pi Kappa Phi crest."""
    B.box('IntFurn', 'PKP_LimestoneTrim', u_back - 1.05, u_back - 0.02, vc - 1.28, vc + 1.28, zf + 0.018, zf + 0.14)
    B.box('IntFurn', 'PKP_AshlarStone', u_back - 0.68, u_back - 0.02, vc - 1.15, vc - 0.58, zf + 0.148, zf + 1.07)
    B.box('IntFurn', 'PKP_AshlarStone', u_back - 0.68, u_back - 0.02, vc + 0.58, vc + 1.15, zf + 0.148, zf + 1.07)
    B.box('IntFurn', 'PKP_LimestoneTrim', u_back - 0.72, u_back - 0.02, vc - 1.18, vc + 1.18, zf + 1.08, zf + 1.48)
    B.box('IntFurn', 'PKP_Charcoal', u_back - 0.16, u_back - 0.02, vc - 0.56, vc + 0.56, zf + 0.148, zf + 1.06)
    B.box('IntFurn', 'PKP_DarkBronze', u_back - 0.52, u_back - 0.20, vc - 0.42, vc + 0.42, zf + 0.158, zf + 0.22)
    B.rod('IntFurn', 'PKP_DarkWood', (u_back - 0.36, vc - 0.36, zf + 0.27), (u_back - 0.34, vc + 0.34, zf + 0.29), 0.055, 0.050, segs=10)
    B.rod('IntFurn', 'PKP_DarkWood', (u_back - 0.32, vc - 0.28, zf + 0.36), (u_back - 0.40, vc + 0.28, zf + 0.34), 0.048, 0.044, segs=10)
    B.box('IntFurn', 'PKP_FireGlow', u_back - 0.40, u_back - 0.26, vc - 0.26, vc + 0.26, zf + 0.28, zf + 0.52)
    B.box('IntFurn', 'PKP_Walnut', u_back - 0.82, u_back - 0.02, vc - 1.26, vc + 1.26, zf + 1.49, zf + 1.62)
    B.box('IntFurn', 'PKP_Walnut', u_back - 0.52, u_back - 0.02, vc - 1.08, vc + 1.08, zf + 1.63, zf + 3.16)
    B.box('IntFurn', 'PKP_PiKappBlue', u_back - 0.565, u_back - 0.532, vc - 0.44, vc + 0.44, zf + 1.98, zf + 2.86)
    B.box('IntFurn', 'PKP_BrassGold', u_back - 0.595, u_back - 0.574, vc - 0.36, vc + 0.36, zf + 2.08, zf + 2.76)
    B.box('IntFurn', 'PKP_PiKappBlue', u_back - 0.620, u_back - 0.604, vc - 0.28, vc + 0.28, zf + 2.16, zf + 2.68)
    for sv in (vc - 0.85, vc + 0.85):
        B.cyl('IntLight', 'PKP_BrassGold', u_back - 0.58, sv, zf + 2.15, zf + 2.34, 0.04, segs=10)
        B.cyl('IntLight', 'PKP_WarmGlow', u_back - 0.58, sv, zf + 2.35, zf + 2.50, 0.055, segs=10)


def add_bookcase(B, cu, cv, zf, length=1.80, height=2.35, yaw_deg=0.0):
    """Floor-to-ceiling Tudor walnut bookcase stocked with multi-colored bound volumes."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    hl = length / 2.0
    # Backboard & vertical sides
    bx, by, bz = loc(0.0, -0.16, height / 2.0 + 0.01)
    B.rbox('IntFurn', 'PKP_Walnut', bx, by, bz, length, 0.032, height, yaw_deg)
    for sgn in (-1, 1):
        sx, sy, sz = loc(sgn * (hl - 0.02), 0.0, height / 2.0 + 0.01)
        B.rbox('IntFurn', 'PKP_Walnut', sx, sy, sz, 0.04, 0.34, height, yaw_deg)
    # 6 shelves + multi-colored hardcover book rows
    book_mats = ['PKP_PiKappBlue', 'PKP_CrimsonRug', 'PKP_DarkWood', 'PKP_PiKappGold', 'PKP_PoolFelt', 'PKP_LeatherBrown']
    for si in range(6):
        sz = 0.08 + si * ((height - 0.14) / 5.0)
        px, py, pz = loc(0.0, 0.01, sz)
        B.rbox('IntFurn', 'PKP_Walnut', px, py, pz, length - 0.05, 0.32, 0.030, yaw_deg)
        if si < 5:
            n_bk = max(3, int(length * 3.8))
            bw = (length - 0.18) / n_bk
            for bi in range(n_bk):
                lu = -hl + 0.09 + bw * (bi + 0.5)
                bh = 0.24 + 0.06 * ((bi * 7 + si * 3) % 3) / 2.0
                kx, ky, kz = loc(lu, 0.02, sz + 0.022 + bh / 2.0)
                B.rbox('IntFurn', book_mats[(bi + si * 2) % len(book_mats)], kx, ky, kz, bw - 0.014, 0.21, bh, yaw_deg)


def add_pool_table(B, cu, cv, zf):
    """Regulation 8-ft walnut & green-felt billiards table with brass pockets, balls, cue rack & overhead light."""
    L, W = 2.54, 1.38
    # 4 heavy turned walnut legs
    for lu in (-L / 2 + 0.22, L / 2 - 0.22):
        for lv in (-W / 2 + 0.20, W / 2 - 0.20):
            B.cyl('IntFurn', 'PKP_Walnut', cu + lu, cv + lv, zf + 0.008, zf + 0.66, 0.072, segs=12)
    # Apron frame + slate bed + green felt playing surface + perimeter walnut bumper rails
    B.box('IntFurn', 'PKP_Walnut', cu - L / 2, cu + L / 2, cv - W / 2, cv + W / 2, zf + 0.665, zf + 0.785)
    B.box('IntFurn', 'PKP_PoolFelt', cu - L / 2 + 0.11, cu + L / 2 - 0.11, cv - W / 2 + 0.11, cv + W / 2 - 0.11, zf + 0.790, zf + 0.806)
    B.box('IntFurn', 'PKP_Walnut', cu - L / 2, cu + L / 2, cv - W / 2, cv - W / 2 + 0.102, zf + 0.790, zf + 0.845)
    B.box('IntFurn', 'PKP_Walnut', cu - L / 2, cu + L / 2, cv + W / 2 - 0.102, cv + W / 2, zf + 0.790, zf + 0.845)
    B.box('IntFurn', 'PKP_Walnut', cu - L / 2, cu - L / 2 + 0.102, cv - W / 2 + 0.106, cv + W / 2 - 0.106, zf + 0.790, zf + 0.845)
    B.box('IntFurn', 'PKP_Walnut', cu + L / 2 - 0.102, cu + L / 2, cv - W / 2 + 0.106, cv + W / 2 - 0.106, zf + 0.790, zf + 0.845)
    # 6 brass corner/side pockets
    for pu in (-L / 2 + 0.08, 0.0, L / 2 - 0.08):
        for pv in (-W / 2 + 0.08, W / 2 - 0.08):
            B.cyl('IntFurn', 'PKP_BrassGold', cu + pu, cv + pv, zf + 0.816, zf + 0.858, 0.055, segs=12)
    # Triangle of billiard balls + cue ball + 2 resting oak pool cues
    b_mats = ['PKP_PiKappGold', 'PKP_PiKappBlue', 'PKP_CrimsonRug', 'PKP_Charcoal', 'PKP_PiKappGold', 'PKP_CrimsonRug']
    idx = 0
    for row in range(4):
        for col in range(row + 1):
            bu = cu + 0.42 + row * 0.058
            bv = cv + (col - row * 0.5) * 0.062
            B.cyl('IntFurn', b_mats[idx % len(b_mats)], bu, bv, zf + 0.812, zf + 0.864, 0.028, segs=10)
            idx += 1
    B.cyl('IntFurn', 'PKP_WhiteLinen', cu - 0.56, cv, zf + 0.812, zf + 0.864, 0.028, segs=10)
    B.rod('IntFurn', 'PKP_Oak', (cu - 1.15, cv - 0.42, zf + 0.865), (cu + 0.18, cv - 0.36, zf + 0.865), 0.015, 0.008, segs=8)
    B.rod('IntFurn', 'PKP_Oak', (cu - 0.95, cv + 0.48, zf + 0.865), (cu + 0.38, cv + 0.42, zf + 0.865), 0.015, 0.008, segs=8)


def add_dorm_bed(B, cu, cv, zf, yaw_deg=0.0, bunk=False, blanket_mat='PKP_PiKappBlue'):
    """Solid-oak collegiate fraternity dorm bed (single or double bunk) with mattress, white pillow & navy/gold blanket."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    L, W = 1.98, 0.98
    hl, hw = L / 2.0, W / 2.0
    h_post = 1.78 if bunk else 0.92
    # 4 solid-oak corner posts
    for lu in (-hl + 0.04, hl - 0.04):
        for lv in (-hw + 0.04, hw - 0.04):
            px, py, _ = loc(lu, lv, 0.0)
            B.box('IntFurn', 'PKP_Oak', px - 0.036, px + 0.036, py - 0.036, py + 0.036, zf + 0.018, zf + h_post)
    levels = [0.42, 1.34] if bunk else [0.42]
    for zb in levels:
        B.rbox('IntFurn', 'PKP_Oak', cu, cv, zf + zb, L - 0.04, W - 0.04, 0.09, yaw_deg)
        B.rbox('IntFurn', 'PKP_WhiteLinen', cu, cv, zf + zb + 0.125, L - 0.10, W - 0.10, 0.135, yaw_deg)
        bx, by, bz = loc(0.24, 0.0, zb + 0.222)
        B.rbox('IntFurn', blanket_mat, bx, by, bz, L * 0.62, W - 0.10, 0.032, yaw_deg)
        px, py, pz = loc(-hl + 0.26, 0.0, zb + 0.248)
        B.rbox('IntFurn', 'PKP_WhiteLinen', px, py, pz, 0.36, W - 0.26, 0.088, yaw_deg)
    if bunk:
        # Integrated vertical bunk access ladder on front side
        for du in (-0.20, 0.20):
            B.rod('IntFurn', 'PKP_Oak', loc(du, hw + 0.02, 0.02), loc(du, hw + 0.02, 1.65), 0.018, 0.018, segs=8)
        for rz in (0.38, 0.72, 1.06, 1.40):
            B.rod('IntFurn', 'PKP_Oak', loc(-0.19, hw + 0.02, rz), loc(0.19, hw + 0.02, rz), 0.014, 0.014, segs=8)


def add_study_desk(B, cu, cv, zf, yaw_deg=0.0):
    """Collegiate oak study desk w/ drawer pedestal, widescreen monitor, brass banker's lamp & chair."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    # Drawer pedestal (right side) + left slab leg + desktop
    dx, dy, dz = loc(0.36, 0.0, 0.365)
    B.rbox('IntFurn', 'PKP_Oak', dx, dy, dz, 0.42, 0.56, 0.69, yaw_deg)
    lx, ly, lz = loc(-0.52, 0.0, 0.365)
    B.rbox('IntFurn', 'PKP_Oak', lx, ly, lz, 0.055, 0.56, 0.69, yaw_deg)
    B.rbox('IntFurn', 'PKP_Oak', cu, cv, zf + 0.735, 1.18, 0.62, 0.038, yaw_deg)
    # Monitor stand & luminous screen (strictly 10mm clear of bezel!)
    mx, my, mz = loc(-0.08, -0.14, 0.96)
    B.rbox('IntFurn', 'PKP_Charcoal', mx, my, mz, 0.52, 0.034, 0.31, yaw_deg)
    sx, sy, sz = loc(-0.08, -0.105, 0.96)
    B.rbox('IntFurn', 'PKP_Screen', sx, sy, sz, 0.48, 0.012, 0.27, yaw_deg)
    # Brass banker's desk lamp (strictly 10mm above desktop!)
    bx, by, _ = loc(0.36, -0.16, 0.0)
    B.cyl('IntLight', 'PKP_BrassGold', bx, by, zf + 0.764, zf + 0.96, 0.018, segs=8)
    B.cyl('IntLight', 'PKP_PoolFelt', bx, by, zf + 0.968, zf + 1.03, 0.085, segs=12)
    # Paired wooden study chair tucked cleanly in front
    cx, cy, _ = loc(-0.08, 0.46, 0.0)
    add_wooden_chair(B, cx, cy, zf, yaw_deg=yaw_deg + 180.0, mat='PKP_Oak', pad_mat='PKP_PiKappBlue')


def add_wardrobe(B, cu, cv, zf, yaw_deg=0.0):
    """Built-in solid-oak brothers' wardrobe closet with twin brass pulls (strictly 20mm above floor/rug!)."""
    B.rbox('IntFurn', 'PKP_Oak', cu, cv, zf + 0.99, 0.92, 0.56, 1.94, yaw_deg)
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    for du in (-0.06, 0.06):
        px = cu + ca * du - sa * 0.295
        py = cv + sa * du + ca * 0.295
        B.cyl('IntFurn', 'PKP_BrassGold', px, py, zf + 0.92, zf + 1.08, 0.014, segs=8)


def add_dorm_suite_furniture(B, u0, u1, v0, v1, zf, z_ceil, door_side='E', bunk=True):
    """Complete furnished 2-man Pi Kappa Phi residential suite: loft/bunk bed, 2 study desks, wardrobe, rug & warm light."""
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    du, dv = u1 - u0, v1 - v0
    # Warm rug inset in room center (strictly 6mm above floor & 7mm below furniture legs!)
    B.box('IntFloor', 'PKP_CrimsonRug', cu - min(0.85, du * 0.24), cu + min(0.85, du * 0.24),
          cv - min(0.75, dv * 0.22), cv + min(0.75, dv * 0.22), zf + 0.006, zf + 0.011)
    add_ceiling_light(B, cu, cv, z_ceil, radius=0.16, style='flush')
    if du >= dv:
        bed_v = v0 + 0.62 if door_side != 'S' else v1 - 0.62
        add_dorm_bed(B, u0 + 1.24, bed_v, zf, yaw_deg=0.0, bunk=bunk, blanket_mat='PKP_PiKappBlue')
        desk_v = v1 - 0.44 if door_side != 'S' else v0 + 0.44
        desk_yaw = 0.0 if door_side != 'S' else 180.0
        add_study_desk(B, u0 + 1.28, desk_v, zf, yaw_deg=desk_yaw)
        if du > 3.85:
            add_study_desk(B, u0 + 2.75, desk_v, zf, yaw_deg=desk_yaw)
        add_wardrobe(B, u1 - 0.62, bed_v, zf, yaw_deg=180.0 if door_side != 'S' else 0.0)
    else:
        bed_u = u0 + 0.62 if door_side != 'W' else u1 - 0.62
        add_dorm_bed(B, bed_u, v0 + 1.18, zf, yaw_deg=90.0, bunk=bunk, blanket_mat='PKP_PiKappGold')
        desk_u = u1 - 0.44 if door_side != 'W' else u0 + 0.44
        desk_yaw = -90.0 if door_side != 'W' else 90.0
        add_study_desk(B, desk_u, v0 + 1.15, zf, yaw_deg=desk_yaw)
        if dv > 3.2:
            add_wardrobe(B, bed_u, v1 - 0.65, zf, yaw_deg=-90.0 if door_side != 'W' else 90.0)


def add_gang_bathroom(B, u0, u1, v0, v1, zf, z_ceil):
    """Full tiled residential brothers' gang bathroom: 4-sink granite vanity + mirror, 2 toilet stalls & 2 tiled glass showers."""
    # Ceramic tile floor (disjoint 8mm above structural slab & 12mm below vanity!)
    B.box('IntFloor', 'PKP_BathTile', u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, zf - 0.008, zf)
    add_ceiling_light(B, 0.5 * (u0 + u1), 0.5 * (v0 + v1), z_ceil, radius=0.18, style='flush')
    # South Wall: 4-Sink Granite Vanity Counter + Wall Mirror + Porcelain Sinks
    B.box('IntFurn', 'PKP_Oak', u0 + 0.25, u1 - 0.35, v0 + 0.06, v0 + 0.60, zf + 0.016, zf + 0.80)
    B.box('IntFurn', 'PKP_Granite', u0 + 0.22, u1 - 0.32, v0 + 0.05, v0 + 0.64, zf + 0.806, zf + 0.855)
    B.box('IntFurn', 'PKP_SilverMetal', u0 + 0.26, u1 - 0.36, v0 + 0.04, v0 + 0.065, zf + 1.05, zf + 2.02)
    for su in np.linspace(u0 + 0.65, u1 - 0.72, 3):
        B.cyl('IntFurn', 'PKP_WhitePorcelain', su, v0 + 0.36, zf + 0.86, zf + 0.885, 0.19, segs=14)
        B.cyl('IntFurn', 'PKP_Stainless', su, v0 + 0.16, zf + 0.86, zf + 1.00, 0.018, segs=8)
    # North Wall: 2 Private Toilet Stalls (West half) + 2 Tiled Walk-in Glass Shower Stalls (East half)
    for div_u in (u0 + 0.20, u0 + 1.15, u0 + 2.10, u1 - 0.12):
        B.box('IntWall', 'PKP_Charcoal', div_u - 0.025, div_u + 0.025, v1 - 1.15, v1 - 0.06, zf + 0.18, zf + 2.05)
    for tu in (u0 + 0.68, u0 + 1.62):
        B.cyl('IntFurn', 'PKP_WhitePorcelain', tu, v1 - 0.45, zf + 0.012, zf + 0.42, 0.18, segs=12)
        B.box('IntFurn', 'PKP_WhitePorcelain', tu - 0.20, tu + 0.20, v1 - 0.24, v1 - 0.06, zf + 0.425, zf + 0.84)
    # Walk-in Shower Curb, Glass Door & Stainless Showerhead
    B.box('IntFurn', 'PKP_WhitePorcelain', u0 + 2.14, u1 - 0.16, v1 - 1.18, v1 - 1.06, zf + 0.012, zf + 0.14)
    B.box('IntFurn', 'PKP_IntGlass', u0 + 2.16, u1 - 0.18, v1 - 1.14, v1 - 1.12, zf + 0.148, zf + 2.08)
    B.cyl('IntFurn', 'PKP_Stainless', 0.5 * (u0 + 2.14 + u1 - 0.16), v1 - 0.16, zf + 1.98, zf + 2.04, 0.075, segs=10)


def add_stair_flight(B, u0, u1, v0, v1, z0, z1, n_steps=16, rise_dir='+U', open_side='-V'):
    """Walkable solid-oak architectural staircase with clean treads, sloped soffit, stringers & balusters."""
    du = (u1 - u0) / n_steps
    dz = (z1 - z0) / n_steps
    for i in range(n_steps):
        if rise_dir == '+U':
            sa, sb = u0 + i * du, u0 + (i + 1) * du
            zt = z0 + (i + 1) * dz
            zb = max(z0 + 0.008, zt - 0.24)
            B.box('IntStair', 'PKP_Oak', sa, sb - 0.004, v0 + 0.02, v1 - 0.02, max(z0 + 0.018, zt - 0.24), zt)
            if i % 2 == 0 and open_side:
                bv = v0 + 0.06 if open_side == '-V' else v1 - 0.06
                B.cyl('IntStair', 'PKP_DarkWood', 0.5 * (sa + sb), bv, zt + 0.008, zt + 0.92, 0.018, segs=8)
        else:
            sa, sb = u1 - (i + 1) * du, u1 - i * du
            zt = z0 + (i + 1) * dz
            B.box('IntStair', 'PKP_Oak', sa + 0.004, sb, v0 + 0.02, v1 - 0.02, max(z0 + 0.018, zt - 0.24), zt)
            if i % 2 == 0 and open_side:
                bv = v0 + 0.06 if open_side == '-V' else v1 - 0.06
                B.cyl('IntStair', 'PKP_DarkWood', 0.5 * (sa + sb), bv, zt + 0.008, zt + 0.92, 0.018, segs=8)
    # Smooth sloped handrail + solid oak newel posts at bottom & top (strictly 12mm clear of bottom tread!)
    if open_side:
        bv = v0 + 0.06 if open_side == '-V' else v1 - 0.06
        if rise_dir == '+U':
            B.rod('IntStair', 'PKP_Walnut', (u0, bv, z0 + 0.94), (u1, bv, z1 + 0.94), 0.032, 0.032, segs=10)
            B.box('IntStair', 'PKP_Walnut', u0 - 0.14, u0 - 0.02, bv - 0.06, bv + 0.06, z0 + 0.018, z0 + 1.06)
            B.box('IntStair', 'PKP_Walnut', u1 + 0.02, u1 + 0.14, bv - 0.06, bv + 0.06, z1 + 0.018, z1 + 1.06)
        else:
            B.rod('IntStair', 'PKP_Walnut', (u1, bv, z0 + 0.94), (u0, bv, z1 + 0.94), 0.032, 0.032, segs=10)
            B.box('IntStair', 'PKP_Walnut', u1 + 0.02, u1 + 0.14, bv - 0.06, bv + 0.06, z0 + 0.018, z0 + 1.06)
            B.box('IntStair', 'PKP_Walnut', u0 - 0.14, u0 - 0.02, bv - 0.06, bv + 0.06, z1 + 0.018, z1 + 1.06)


# ---------------------------------------------------------------------------
# Full 3-Story Walkable Interior Builder (L1 Chapter/Dining + L2 Dorms + L3 Attic Dormers)
# ---------------------------------------------------------------------------
def build_interior(B):
    # =========================================================================
    # 0. STRUCTURAL FLOOR SLABS & CEILINGS (Strict Disjoint Gaps, Stairwells Cut Open!)
    # =========================================================================
    # L1 Ground Structural Concrete Slab (Z = 0.000 .. 0.126 — cleanly notched around recessed front entry stone porch U<=1.45, V=8.34..14.76!)
    B.box('IntSlab', 'PKP_Concrete', U_WEST + 0.43, U_STEP - 0.43, V_SOUTH + 0.43, 8.33, 0.000, 0.126)
    B.box('IntSlab', 'PKP_Concrete', U_WEST + 0.43, U_STEP - 0.43, 14.77, V_NORTH - 0.43, 0.000, 0.126)
    B.box('IntSlab', 'PKP_Concrete', 1.46, U_STEP - 0.43, 8.34, 14.76, 0.000, 0.126)
    B.box('IntSlab', 'PKP_Concrete', U_STEP - 0.43, U_EAST - 0.43, V_STEP_S + 0.43, V_STEP_N - 0.43, 0.000, 0.126)

    # L2 Floor Structural Slab (Z = 3.362 .. 3.588) + L1 Ceiling Plaster (3.340 .. 3.356), cut cleanly around Grand Stair (U=5.55..8.85, V=12.40..14.62) & Rear Stair (U=8.95..12.25, V=10.34..12.92)!
    def emit_slab_pair(u0, u1, v0, v1, z_ceil_below, z_slab0, z_slab1, floor_mat=None, z_fl=None):
        if u1 - u0 < 0.04 or v1 - v0 < 0.04:
            return
        B.box('IntCeil', 'PKP_CeilingWhite', u0 + 0.006, u1 - 0.006, v0 + 0.006, v1 - 0.006, z_ceil_below - 0.014, z_ceil_below)
        B.box('IntSlab', 'PKP_Concrete', u0, u1, v0, v1, z_slab0 + 0.008, z_slab1 - 0.008)
        if floor_mat and z_fl is not None:
            B.box('IntFloor', floor_mat, u0 + 0.008, u1 - 0.008, v0 + 0.008, v1 - 0.008, z_fl - 0.008, z_fl)

    # L2 Main Block pieces (avoiding Grand Stair U=5.55..8.85, V=12.40..14.62 and Rear Stair U=8.95..12.25, V=10.34..12.92)
    # West projecting central study alcove floor (U=-0.06..0.42, V=8.78..14.32)
    emit_slab_pair(-0.06, 0.42, 8.78, 14.32, Z_CEIL_L1, 3.362, 3.588, 'PKP_Hardwood', Z_L2)
    # West strip U=0.43..5.54 full V
    emit_slab_pair(0.43, 5.54, V_SOUTH + 0.43, V_NORTH - 0.43, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    # Mid strip U=5.55..8.94 split cleanly around Grand Stair (V=12.40..14.62)
    emit_slab_pair(5.55, 8.94, V_SOUTH + 0.43, 12.39, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    emit_slab_pair(5.55, 8.94, 14.63, V_NORTH - 0.43, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    # East step strip U=8.95..10.32 split cleanly around Rear Stair (V=10.34..12.92)
    emit_slab_pair(8.95, 10.32, V_SOUTH + 0.43, 10.33, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    emit_slab_pair(8.95, 10.32, 12.93, V_NORTH - 0.43, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    # East Wing U=10.33..15.87 split cleanly around Rear Stair (U=10.33..12.25, V=10.34..12.92)
    emit_slab_pair(10.33, 15.87, V_STEP_S + 0.43, 10.33, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    emit_slab_pair(10.33, 15.87, 12.93, V_STEP_N - 0.43, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    emit_slab_pair(12.26, 15.87, 10.34, 12.92, Z_CEIL_L1, 3.362, 3.588, None, None)  # 2F Gang Bath gets ceramic tile!

    # L3 Floor Structural Slab (Z = 6.432 .. 6.668) + L2 Ceiling Plaster (6.410 .. 6.426), cut cleanly around Rear Stair (U=8.95..12.25, V=10.34..12.92)!
    emit_slab_pair(-0.06, 0.42, 8.78, 14.32, Z_CEIL_L2, 6.432, 6.668, None, None)  # Closes ceiling over L2 Front Alcove!
    emit_slab_pair(0.43, 8.94, V_SOUTH + 0.43, V_NORTH - 0.43, Z_CEIL_L2, 6.432, 6.668, 'PKP_Carpet', Z_L3)
    emit_slab_pair(8.95, 10.32, V_SOUTH + 0.43, 10.33, Z_CEIL_L2, 6.432, 6.668, 'PKP_Carpet', Z_L3)
    emit_slab_pair(8.95, 10.32, 12.93, V_NORTH - 0.43, Z_CEIL_L2, 6.432, 6.668, 'PKP_Carpet', Z_L3)
    emit_slab_pair(10.33, 15.87, V_STEP_S + 0.43, 10.33, Z_CEIL_L2, 6.432, 6.668, 'PKP_Carpet', Z_L3)
    emit_slab_pair(10.33, 15.87, 12.93, V_STEP_N - 0.43, Z_CEIL_L2, 6.432, 6.668, 'PKP_Carpet', Z_L3)
    emit_slab_pair(12.26, 15.87, 10.34, 12.92, Z_CEIL_L2, 6.432, 6.668, None, None)  # 3F Gang Bath gets ceramic tile!

    # L3 Flat Ceiling Plaster (East Wing + Center Spine + Dormer & Gable Ceilings tucked strictly inside roof envelope!)
    B.box('IntCeil', 'PKP_CeilingWhite', 8.60, U_EAST - 0.44, V_STEP_S + 0.44, V_STEP_N - 0.44, Z_CEIL_L3 - 0.015, Z_CEIL_L3)
    B.box('IntCeil', 'PKP_CeilingWhite', 3.45, 8.58, V_STEP_S + 0.44, V_STEP_N - 0.44, Z_CEIL_L3 - 0.015, Z_CEIL_L3)
    # South & North Front Gable Attic flat ceilings (strictly inside gable roof triangle, stopping 10mm west of ridge U=5.45!)
    B.box('IntCeil', 'PKP_CeilingWhite', 0.44, 5.36, 1.80, 4.85, 8.98, 9.00)
    B.box('IntCeil', 'PKP_CeilingWhite', 0.44, 5.36, 18.25, 21.30, 8.98, 9.00)
    # South & North Cross-Gable Attic flat ceilings (strictly inside cross-gable triangle: U=5.75..9.20!)
    B.box('IntCeil', 'PKP_CeilingWhite', 5.75, 9.20, 0.44, V_STEP_S + 0.44, 9.18, 9.20)
    B.box('IntCeil', 'PKP_CeilingWhite', 5.75, 9.20, V_STEP_N - 0.44, V_NORTH - 0.44, 9.18, 9.20)

    # =========================================================================
    # 1. LEVEL 1 — FOYER, GREAT CHAPTER ROOM, LIBRARY, REC ROOM, DINING & COMMERCIAL KITCHEN
    # =========================================================================
    # Finished Room Floor Finishes (Z = 0.134 .. 0.140, strictly disjoint from concrete slab & stone porch!)
    B.box('IntFloor', 'PKP_FoyerTile', 1.80, 8.85, 8.52, 14.58, 0.134, Z_L1)              # Checkerboard Marble Entry Foyer
    B.box('IntFloor', 'PKP_Hardwood', 0.44, 10.30, 0.44, 8.32, 0.134, Z_L1)              # Formal Chapter / Great Room
    B.box('IntFloor', 'PKP_Hardwood', 0.44, 10.30, 14.78, 22.66, 0.134, Z_L1)            # North Study / Library Lounge
    B.box('IntFloor', 'PKP_Hardwood', 10.36, 15.86, 3.56, 10.28, 0.134, Z_L1)            # Chapter Rec / Billiards Room
    # Rear Egress Hall & Stair Lobby split cleanly around L1 Guest Powder Room (U=12.38..14.28, V=10.34..11.98)!
    B.box('IntFloor', 'PKP_FoyerTile', 8.88, 12.28, 10.32, 12.94, 0.134, Z_L1)
    B.box('IntFloor', 'PKP_FoyerTile', 12.32, 14.32, 12.02, 12.94, 0.134, Z_L1)
    B.box('IntFloor', 'PKP_FoyerTile', 14.34, 15.86, 10.32, 12.94, 0.134, Z_L1)
    B.box('IntFloor', 'PKP_BathTile', 12.38, 14.26, 10.34, 11.94, 0.134, Z_L1)           # L1 Guest Powder Room
    B.box('IntFloor', 'PKP_Hardwood', 10.36, 15.86, 12.98, 16.20, 0.134, Z_L1)           # Chapter Banquet Dining Room
    B.box('IntFloor', 'PKP_KitchenTile', 10.36, 15.86, 16.24, 19.55, 0.134, Z_L1)        # Commercial House Kitchen

    # L1 Pier-Aligned Interior Partition Walls (ZERO blocked exterior glazing!)
    add_int_wall_v(B, 8.50, 1.80, 10.32, Z_L1, Z_CEIL_L1, doors=[(3.20, 5.40, 2.65)])          # Foyer -> Great Room wide portal!
    add_int_wall_v(B, 14.60, 1.80, 10.32, Z_L1, Z_CEIL_L1, doors=[(3.20, 5.40, 2.65)])         # Foyer -> Library wide portal!
    add_int_wall_u(B, 10.34, 3.56, 10.30, Z_L1, Z_CEIL_L1, doors=[(7.60, 9.95, 2.65)])         # Great Room -> Rec Room wide portal!
    add_int_wall_u(B, 10.34, 12.96, 19.55, Z_L1, Z_CEIL_L1, doors=[(13.50, 15.60, 2.65)])      # Library/Foyer -> Dining Room wide portal!
    # Rear Egress Stairwell enclosure (U=8.92..12.28, V=10.30..12.96) + Powder Room (U=12.32..14.32, V=10.30..12.00)
    add_int_wall_v(B, 10.30, 8.92, 15.86, Z_L1, Z_CEIL_L1, doors=[(10.60, 11.65, 2.22)])       # Rear Hall <-> Rec Room
    add_int_wall_v(B, 12.96, 8.92, 15.86, Z_L1, Z_CEIL_L1, doors=[(13.50, 15.00, 2.38)])       # Rear Hall <-> Dining Room
    add_int_wall_u(B, 8.92, 10.30, 12.96, Z_L1, Z_CEIL_L1, doors=[(11.05, 12.15, 2.28)])       # Foyer -> Rear Egress Stair
    add_int_wall_u(B, 12.30, 10.30, 12.00, Z_L1, Z_CEIL_L1, doors=[])
    add_int_wall_u(B, 14.32, 10.30, 12.00, Z_L1, Z_CEIL_L1, doors=[])
    add_int_wall_v(B, 12.00, 12.30, 14.32, Z_L1, Z_CEIL_L1, doors=[(12.80, 13.70, 2.18)])      # L1 Powder Room door
    # Dining Room <-> Commercial Kitchen partition w/ wide stainless serving pass-through counter!
    add_int_wall_v(B, 16.22, 10.34, 15.86, Z_L1, Z_CEIL_L1, doors=[(14.40, 15.40, 2.28)])
    B.box('IntFurn', 'PKP_Stainless', 11.40, 14.10, 16.02, 16.42, Z_L1 + 0.90, Z_L1 + 0.96)    # Serving counter shelf

    # --- L1 GRAND ENTRY FOYER & OPEN OAK STAIRCASE ---
    add_ceiling_light(B, 4.30, 11.55, Z_CEIL_L1, style='chandelier')
    add_stair_flight(B, 5.75, 8.75, 12.50, 14.52, Z_L1, Z_L2, n_steps=16, rise_dir='+U', open_side='-V')
    # Dark oak Foyer reception console table + brass table lamp + framed Pi Kappa Phi heritage crest
    B.box('IntFurn', 'PKP_Walnut', 2.40, 3.80, 8.68, 9.22, Z_L1 + 0.72, Z_L1 + 0.78)
    for lu in (2.50, 3.70):
        for lv in (8.76, 9.14):
            B.cyl('IntFurn', 'PKP_Walnut', lu, lv, Z_L1 + 0.008, Z_L1 + 0.715, 0.028, segs=8)
    B.cyl('IntLight', 'PKP_BrassGold', 3.10, 8.95, Z_L1 + 0.786, Z_L1 + 1.18, 0.032, segs=10)
    B.cyl('IntLight', 'PKP_WarmGlow', 3.10, 8.95, Z_L1 + 1.19, Z_L1 + 1.38, 0.14, segs=14)
    B.box('IntFurn', 'PKP_PiKappBlue', 2.45, 3.75, 8.62, 8.66, Z_L1 + 1.55, Z_L1 + 2.45)
    B.box('IntFurn', 'PKP_BrassGold', 2.55, 3.65, 8.67, 8.69, Z_L1 + 1.65, Z_L1 + 2.35)
    # Framed Chapter Composite Wall on North Foyer wall
    B.box('IntFurn', 'PKP_Walnut', 2.40, 4.90, 14.44, 14.50, Z_L1 + 1.25, Z_L1 + 2.42)
    B.box('IntFurn', 'PKP_WhiteLinen', 2.52, 4.78, 14.41, 14.435, Z_L1 + 1.36, Z_L1 + 2.31)
    # Entry foyer welcome rug (strictly 6mm above floor & 7mm below furniture legs!)
    B.box('IntFloor', 'PKP_PiKappBlue', 2.40, 4.80, 10.65, 12.45, Z_L1 + 0.006, Z_L1 + 0.011)

    # --- L1 SOUTH FORMAL CHAPTER / GREAT ROOM (U=0.44..10.30, V=0.44..8.48) ---
    # Exposed Dark-Oak Tudor Coffered Ceiling Beams!
    for bu in (2.60, 5.45, 7.80):
        B.box('IntTrim', 'PKP_Walnut', bu - 0.10, bu + 0.10, 0.50, 8.40, Z_CEIL_L1 - 0.24, Z_CEIL_L1 - 0.024)
    add_ceiling_light(B, 3.90, 4.45, Z_CEIL_L1, style='chandelier')
    add_ceiling_light(B, 7.60, 4.45, Z_CEIL_L1, style='chandelier')
    # Focal Carved Limestone Fireplace centered on East Wall (U=10.28, V=4.45)!
    add_fireplace(B, 10.26, 4.45, Z_L1)
    # Large Woven Crimson & Gold Chapter Area Rug
    B.box('IntFloor', 'PKP_CrimsonRug', 2.40, 8.30, 1.85, 7.05, Z_L1 + 0.006, Z_L1 + 0.011)
    # Twin Tufted Leather Chesterfield Sofas + 3 Leather Wingback Club Chairs around Walnut Coffee Table
    add_chesterfield_sofa(B, 5.55, 6.25, Z_L1, length=2.25, yaw_deg=0.0)
    add_chesterfield_sofa(B, 5.55, 2.65, Z_L1, length=2.25, yaw_deg=180.0)
    add_chesterfield_sofa(B, 3.25, 4.45, Z_L1, length=0.92, yaw_deg=-90.0)
    add_chesterfield_sofa(B, 7.45, 6.60, Z_L1, length=0.92, yaw_deg=35.0)
    add_chesterfield_sofa(B, 7.45, 2.30, Z_L1, length=0.92, yaw_deg=145.0)
    # Solid Walnut Coffee Table w/ brass tray
    B.box('IntFurn', 'PKP_Walnut', 4.75, 6.35, 4.00, 4.90, Z_L1 + 0.42, Z_L1 + 0.47)
    for lu in (4.86, 6.24):
        for lv in (4.10, 4.80):
            B.cyl('IntFurn', 'PKP_Walnut', lu, lv, Z_L1 + 0.018, Z_L1 + 0.415, 0.032, segs=8)
    # Upright Chapter Piano & Bench near SE wall (U=7.6..9.1, V=0.65..1.45)
    B.box('IntFurn', 'PKP_DarkWood', 7.75, 9.15, 0.62, 1.24, Z_L1 + 0.018, Z_L1 + 1.26)
    B.box('IntFurn', 'PKP_WhiteLinen', 7.86, 9.04, 1.25, 1.44, Z_L1 + 0.72, Z_L1 + 0.78)
    B.box('IntFurn', 'PKP_DarkWood', 8.05, 8.85, 1.56, 1.92, Z_L1 + 0.44, Z_L1 + 0.49)
    for lu in (8.12, 8.78):
        for lv in (1.62, 1.86):
            B.cyl('IntFurn', 'PKP_DarkWood', lu, lv, Z_L1 + 0.018, Z_L1 + 0.435, 0.022, segs=8)

    # --- L1 NORTH STUDY / LIBRARY LOUNGE (U=0.44..10.30, V=14.62..22.66) ---
    for bu in (2.60, 5.45, 7.80):
        B.box('IntTrim', 'PKP_Walnut', bu - 0.10, bu + 0.10, 14.70, 22.60, Z_CEIL_L1 - 0.24, Z_CEIL_L1 - 0.024)
    add_ceiling_light(B, 3.90, 18.65, Z_CEIL_L1, style='chandelier')
    add_ceiling_light(B, 7.60, 18.65, Z_CEIL_L1, style='chandelier')
    B.box('IntFloor', 'PKP_PiKappBlue', 2.40, 8.60, 16.40, 21.10, Z_L1 + 0.006, Z_L1 + 0.011)
    # Floor-to-ceiling stocked Walnut Bookcases along East wall & South wall!
    add_bookcase(B, 10.02, 17.50, Z_L1, length=2.60, height=2.55, yaw_deg=90.0)
    add_bookcase(B, 10.02, 20.60, Z_L1, length=2.40, height=2.55, yaw_deg=90.0)
    add_bookcase(B, 7.20, 14.92, Z_L1, length=2.50, height=2.55, yaw_deg=0.0)
    # Grand Executive Oak Library Study Table (U=3.8..8.0, V=18.0..19.3) + 8 Contoured Oak Chairs + Brass Banker's Lamps
    B.box('IntFurn', 'PKP_Oak', 3.80, 8.00, 18.00, 19.30, Z_L1 + 0.72, Z_L1 + 0.78)
    for lu in (4.05, 5.90, 7.75):
        for lv in (18.18, 19.12):
            B.cyl('IntFurn', 'PKP_Oak', lu, lv, Z_L1 + 0.018, Z_L1 + 0.715, 0.042, segs=10)
    for cu_c in (4.50, 5.50, 6.50, 7.50):
        add_wooden_chair(B, cu_c, 17.65, Z_L1, yaw_deg=0.0, mat='PKP_Oak', pad_mat='PKP_LeatherBrown')
        add_wooden_chair(B, cu_c, 19.65, Z_L1, yaw_deg=180.0, mat='PKP_Oak', pad_mat='PKP_LeatherBrown')
    for lu in (4.90, 6.90):
        B.cyl('IntLight', 'PKP_BrassGold', lu, 18.65, Z_L1 + 0.786, Z_L1 + 1.05, 0.022, segs=8)
        B.cyl('IntLight', 'PKP_PoolFelt', lu, 18.65, Z_L1 + 1.055, Z_L1 + 1.13, 0.11, segs=12)
    # Reading Lounge Corner near NW Bay Window (2 leather armchairs + round oak side table)
    add_chesterfield_sofa(B, 2.05, 20.65, Z_L1, length=0.92, yaw_deg=-135.0)
    add_chesterfield_sofa(B, 2.05, 17.20, Z_L1, length=0.92, yaw_deg=-45.0)
    B.cyl('IntFurn', 'PKP_Walnut', 2.05, 18.92, Z_L1 + 0.56, Z_L1 + 0.60, 0.38, segs=16)
    B.cyl('IntFurn', 'PKP_Walnut', 2.05, 18.92, Z_L1 + 0.008, Z_L1 + 0.555, 0.055, segs=12)

    # --- L1 CHAPTER REC / BILLIARDS ROOM (U=10.36..15.86, V=3.56..10.28) ---
    add_pool_table(B, 13.25, 6.55, Z_L1)
    add_ceiling_light(B, 13.25, 6.55, Z_CEIL_L1, style='billiards')
    add_ceiling_light(B, 13.25, 9.20, Z_CEIL_L1, style='flush')
    add_chesterfield_sofa(B, 13.25, 4.35, Z_L1, length=2.40, yaw_deg=0.0)
    # Wall-mounted chapter wide TV screen on North wall of Rec Room (V=10.12)
    B.box('IntFurn', 'PKP_Charcoal', 12.40, 14.35, 10.10, 10.18, Z_L1 + 1.32, Z_L1 + 2.38)
    B.box('IntFurn', 'PKP_Screen', 12.48, 14.27, 10.075, 10.095, Z_L1 + 1.40, Z_L1 + 2.30)
    # Walnut Snack Bar Counter + 3 Bar Stools along West Rec wall (U=10.50..11.20, V=4.5..7.2)
    B.box('IntFurn', 'PKP_Walnut', 10.48, 11.12, 4.60, 7.10, Z_L1 + 0.01, Z_L1 + 1.02)
    B.box('IntFurn', 'PKP_Granite', 10.46, 11.24, 4.56, 7.14, Z_L1 + 1.026, Z_L1 + 1.08)
    for sv in (5.05, 5.85, 6.65):
        B.cyl('IntFurn', 'PKP_Charcoal', 11.58, sv, Z_L1 + 0.008, Z_L1 + 0.72, 0.028, segs=8)
        B.cyl('IntFurn', 'PKP_LeatherBrown', 11.58, sv, Z_L1 + 0.725, Z_L1 + 0.79, 0.19, segs=14)

    # --- L1 GUEST POWDER ROOM & REAR EGRESS STAIR ---
    B.cyl('IntFurn', 'PKP_WhitePorcelain', 12.90, 10.85, Z_L1 + 0.012, Z_L1 + 0.42, 0.18, segs=12)
    B.box('IntFurn', 'PKP_WhitePorcelain', 12.70, 13.10, 10.42, 10.60, Z_L1 + 0.425, Z_L1 + 0.84)
    B.box('IntFurn', 'PKP_Oak', 13.55, 14.20, 10.42, 10.95, Z_L1 + 0.012, Z_L1 + 0.80)
    B.box('IntFurn', 'PKP_Granite', 13.52, 14.22, 10.40, 10.98, Z_L1 + 0.806, Z_L1 + 0.85)
    add_ceiling_light(B, 13.30, 11.15, Z_CEIL_L1, radius=0.14)
    # Rear Enclosed Egress Staircase (L1 -> L2 & L2 -> L3 — 20cm clear of stairwell door leaf!)
    add_stair_flight(B, 9.22, 12.14, 10.42, 11.58, Z_L1, Z_L2, n_steps=16, rise_dir='+U', open_side='+V')
    add_stair_flight(B, 9.22, 12.14, 11.68, 12.86, Z_L2, Z_L3, n_steps=16, rise_dir='-U', open_side='-V')
    # Illuminated green EXIT sign above Rear Alley Exit Door!
    B.box('IntLight', 'PKP_ExitGreen', 15.66, 15.74, 11.45, 11.95, 2.66, 2.86)

    # --- L1 CHAPTER BANQUET DINING ROOM (U=10.36..15.86, V=12.98..16.20) ---
    add_ceiling_light(B, 12.20, 14.60, Z_CEIL_L1, style='chandelier')
    add_ceiling_light(B, 14.60, 14.60, Z_CEIL_L1, style='chandelier')
    # Two Long Solid-Oak Chapter Banquet Tables seating 12 brothers!
    for tc_u in (12.15, 14.55):
        B.box('IntFurn', 'PKP_Oak', tc_u - 0.56, tc_u + 0.56, 13.45, 15.55, Z_L1 + 0.72, Z_L1 + 0.78)
        for lu in (tc_u - 0.44, tc_u + 0.44):
            for lv in (13.60, 15.40):
                B.cyl('IntFurn', 'PKP_Oak', lu, lv, Z_L1 + 0.008, Z_L1 + 0.715, 0.036, segs=10)
        for cv_c in (13.85, 14.50, 15.15):
            add_wooden_chair(B, tc_u - 0.84, cv_c, Z_L1, yaw_deg=-90.0, mat='PKP_Oak', pad_mat='PKP_PiKappBlue')
            add_wooden_chair(B, tc_u + 0.84, cv_c, Z_L1, yaw_deg=90.0, mat='PKP_Oak', pad_mat='PKP_PiKappBlue')

    # --- L1 COMMERCIAL HOUSE KITCHEN (U=10.36..15.86, V=16.24..19.55) ---
    add_ceiling_light(B, 12.20, 17.90, Z_CEIL_L1, radius=0.22)
    add_ceiling_light(B, 14.50, 17.90, Z_CEIL_L1, radius=0.22)
    # Commercial Stainless 6-Burner Range + Exhaust Hood along West Kitchen wall (U=10.46..11.40, V=17.0..19.3)
    B.box('IntFurn', 'PKP_Stainless', 10.46, 11.38, 17.10, 19.25, Z_L1 + 0.01, Z_L1 + 0.90)
    B.box('IntFurn', 'PKP_Charcoal', 10.56, 11.28, 17.22, 19.12, Z_L1 + 0.906, Z_L1 + 0.95)
    B.box('IntFurn', 'PKP_Stainless', 10.46, 11.55, 17.00, 19.35, Z_L1 + 2.08, Z_L1 + 2.68)
    # Stainless Walk-In Commercial Refrigerator/Cooler (SW corner of Kitchen)
    B.box('IntFurn', 'PKP_Stainless', 10.46, 11.55, 16.32, 17.02, Z_L1 + 0.01, Z_L1 + 2.28)
    # Center Stainless Steel Prep Island Table
    B.box('IntFurn', 'PKP_Stainless', 12.45, 14.35, 17.50, 18.45, Z_L1 + 0.86, Z_L1 + 0.92)
    B.box('IntFurn', 'PKP_Stainless', 12.55, 14.25, 17.60, 18.35, Z_L1 + 0.24, Z_L1 + 0.28)
    for lu in (12.56, 14.24):
        for lv in (17.60, 18.35):
            B.cyl('IntFurn', 'PKP_Stainless', lu, lv, Z_L1 + 0.008, Z_L1 + 0.855, 0.025, segs=8)
    # Commercial Triple-Basin Stainless Sink Counter along East Wall (below window sill Z=0.96!)
    B.box('IntFurn', 'PKP_Stainless', 15.05, 15.80, 16.50, 19.35, Z_L1 + 0.01, Z_L1 + 0.88)

    # =========================================================================
    # 2. LEVEL 2 — BROTHERS' DORMITORY SUITES, FRONT STUDY ALCOVE & 2F GANG BATHROOM
    # =========================================================================
    # Pier-Aligned L2 Spine Corridor Walls (U=5.18 & U=7.18, V=3.30..19.80) + East Spine (U=11.96, V=3.56..19.55)
    add_int_wall_u(B, 5.18, 0.44, 22.66, Z_L2, Z_CEIL_L2, doors=[
        (2.05, 2.95, 2.22), (4.25, 5.15, 2.22), (6.90, 7.80, 2.22),
        (10.50, 12.60, 2.50),  # Wide open portal into West Front Study Alcove!
        (15.35, 16.25, 2.22), (17.95, 18.85, 2.22), (20.20, 21.10, 2.22),
    ])
    # West Suite Cross-Partitions (strictly on solid exterior masonry piers!)
    for pv in (3.30, 6.10, 8.52, 14.58, 17.00, 19.80):
        add_int_wall_v(B, pv, 0.44, 5.16, Z_L2, Z_CEIL_L2)
    # South & North Center Suites (207 & 208) walls at V=3.30 & V=19.80 (doors cleanly on East side away from desks!)
    add_int_wall_v(B, 3.30, 5.20, 10.32, Z_L2, Z_CEIL_L2, doors=[(8.70, 9.60, 2.22)])
    add_int_wall_v(B, 19.80, 5.20, 10.32, Z_L2, Z_CEIL_L2, doors=[(8.70, 9.60, 2.22)])
    # East Corridor Wall (U=7.18) separating Corridor from 2F Study Lounge (V=3.56..10.28) & Quiet Computer Room (V=14.62..19.55)
    add_int_wall_u(B, 7.18, 3.56, 10.28, Z_L2, Z_CEIL_L2, doors=[(7.90, 9.40, 2.40)])
    add_int_wall_u(B, 7.18, 14.62, 19.55, Z_L2, Z_CEIL_L2, doors=[(15.50, 17.00, 2.40)])
    # Grand Stairwell Oak Balustrade Guardrail around open floor hole (U=5.55..8.90, V=12.38..14.62)
    B.box('IntStair', 'PKP_Walnut', 5.56, 8.92, 12.36, 12.44, Z_L2 + 0.94, Z_L2 + 1.00)
    B.box('IntStair', 'PKP_Walnut', 5.56, 5.64, 12.36, 14.60, Z_L2 + 0.94, Z_L2 + 1.00)
    for bu in np.linspace(5.68, 8.84, 11):
        B.cyl('IntStair', 'PKP_DarkWood', bu, 12.40, Z_L2 + 0.012, Z_L2 + 0.930, 0.018, segs=8)
    for bv in np.linspace(12.56, 14.48, 7):
        B.cyl('IntStair', 'PKP_DarkWood', 5.60, bv, Z_L2 + 0.012, Z_L2 + 0.930, 0.018, segs=8)
    # Rear Egress Stairwell enclosure on L2 + East Wing Suite Spine (U=11.96, V=3.56..19.55)
    add_int_wall_v(B, 10.30, 8.92, 12.32, Z_L2, Z_CEIL_L2)
    add_int_wall_v(B, 12.94, 8.92, 12.32, Z_L2, Z_CEIL_L2)
    add_int_wall_u(B, 8.92, 10.30, 12.94, Z_L2, Z_CEIL_L2, doors=[(11.10, 12.10, 2.22)])
    add_int_wall_u(B, 12.32, 10.30, 12.94, Z_L2, Z_CEIL_L2, doors=[(11.10, 12.10, 2.22)])  # Entrance to 2F Gang Bath!
    add_int_wall_u(B, 11.96, 3.56, 10.28, Z_L2, Z_CEIL_L2, doors=[(5.40, 6.30, 2.22), (8.20, 9.10, 2.22)])
    add_int_wall_u(B, 11.96, 12.96, 19.55, Z_L2, Z_CEIL_L2, doors=[(14.10, 15.00, 2.22), (17.10, 18.00, 2.22)])
    # East Wing Suite & Gang Bathroom Cross-Partitions (strictly on solid East exterior masonry piers!)
    for pv in (7.20, 10.30, 12.94, 15.90):
        add_int_wall_v(B, pv, 11.98, 15.86, Z_L2, Z_CEIL_L2)

    # Corridor Lights along L2 Spine
    for lv in (5.0, 8.5, 11.55, 15.5, 18.8):
        add_ceiling_light(B, 6.18, lv, Z_CEIL_L2, radius=0.14)
    for lv in (6.5, 15.5):
        add_ceiling_light(B, 11.15, lv, Z_CEIL_L2, radius=0.14)

    # Furnish L2 Front Study / Crest Alcove (U=-0.04..5.16, V=8.54..14.56)
    add_ceiling_light(B, 2.40, 11.55, Z_CEIL_L2, style='chandelier')
    B.box('IntFloor', 'PKP_PiKappBlue', 1.20, 3.90, 9.90, 13.20, Z_L2 + 0.006, Z_L2 + 0.011)
    B.box('IntFurn', 'PKP_Oak', 1.75, 3.25, 10.85, 12.25, Z_L2 + 0.72, Z_L2 + 0.78)
    for lu in (1.90, 3.10):
        for lv in (11.00, 12.10):
            B.cyl('IntFurn', 'PKP_Oak', lu, lv, Z_L2 + 0.018, Z_L2 + 0.715, 0.036, segs=10)
    for cv_c in (11.20, 11.90):
        add_wooden_chair(B, 1.42, cv_c, Z_L2, yaw_deg=-90.0)
        add_wooden_chair(B, 3.58, cv_c, Z_L2, yaw_deg=90.0)
    add_chesterfield_sofa(B, 2.50, 9.25, Z_L2, length=1.85, yaw_deg=0.0)
    add_bookcase(B, 2.50, 14.30, Z_L2, length=2.10, height=2.25, yaw_deg=180.0)

    # Furnish all 12 L2 Residential Dormitory Suites!
    add_dorm_suite_furniture(B, 0.44, 5.14, 0.44, 3.26, Z_L2, Z_CEIL_L2, door_side='E', bunk=True)
    add_dorm_suite_furniture(B, 0.44, 5.14, 3.34, 6.06, Z_L2, Z_CEIL_L2, door_side='E', bunk=True)
    add_dorm_suite_furniture(B, 0.44, 5.14, 6.14, 8.48, Z_L2, Z_CEIL_L2, door_side='E', bunk=False)
    add_dorm_suite_furniture(B, 0.44, 5.14, 14.62, 16.96, Z_L2, Z_CEIL_L2, door_side='E', bunk=False)
    add_dorm_suite_furniture(B, 0.44, 5.14, 17.04, 19.76, Z_L2, Z_CEIL_L2, door_side='E', bunk=True)
    add_dorm_suite_furniture(B, 0.44, 5.14, 19.84, 22.66, Z_L2, Z_CEIL_L2, door_side='E', bunk=True)
    add_dorm_suite_furniture(B, 5.22, 10.30, 0.44, 3.26, Z_L2, Z_CEIL_L2, door_side='N', bunk=True)
    add_dorm_suite_furniture(B, 5.22, 10.30, 19.84, 22.66, Z_L2, Z_CEIL_L2, door_side='S', bunk=True)
    add_dorm_suite_furniture(B, 12.00, 15.86, 3.56, 7.16, Z_L2, Z_CEIL_L2, door_side='W', bunk=True)
    add_dorm_suite_furniture(B, 12.00, 15.86, 7.24, 10.26, Z_L2, Z_CEIL_L2, door_side='W', bunk=True)
    add_dorm_suite_furniture(B, 12.00, 15.86, 12.98, 15.86, Z_L2, Z_CEIL_L2, door_side='W', bunk=True)
    add_dorm_suite_furniture(B, 12.00, 15.86, 15.94, 19.55, Z_L2, Z_CEIL_L2, door_side='W', bunk=True)

    # Furnish 2F Shared Tiled Gang Bathroom (U=12.36..15.86, V=10.34..12.90)
    add_gang_bathroom(B, 12.36, 15.86, 10.34, 12.90, Z_L2, Z_CEIL_L2)

    # Furnish 2F Interior Brothers' Study Lounge (U=7.22..10.30, V=3.56..10.26) & Computer Study Room (U=7.22..10.30, V=14.64..19.55)
    add_ceiling_light(B, 8.75, 6.80, Z_CEIL_L2, radius=0.18)
    add_chesterfield_sofa(B, 8.75, 4.60, Z_L2, length=2.05, yaw_deg=0.0)
    add_study_desk(B, 8.75, 7.50, Z_L2, yaw_deg=180.0)
    add_bookcase(B, 9.95, 6.80, Z_L2, length=2.20, height=2.25, yaw_deg=90.0)
    add_ceiling_light(B, 8.75, 17.10, Z_CEIL_L2, radius=0.18)
    add_study_desk(B, 8.75, 15.60, Z_L2, yaw_deg=0.0)
    add_study_desk(B, 8.75, 18.20, Z_L2, yaw_deg=180.0)
    add_bookcase(B, 9.95, 17.10, Z_L2, length=2.20, height=2.25, yaw_deg=90.0)

    # =========================================================================
    # 3. LEVEL 3 — TUDOR ATTIC BARREL-DORMER SUITES, GABLE SUITES & EAST WING DORMS
    # =========================================================================
    # L3 West Knee-Walls tucked strictly inside roof slopes (15mm clear of dormer cheeks & front gable walls!)
    add_int_wall_u(B, 1.65, 5.06, 8.60, Z_L3, 8.15)
    add_int_wall_u(B, 1.65, 14.50, 18.04, Z_L3, 8.15)
    # South & North Front Gable knee-walls (stopping 10mm west of ridge U=5.45!)
    for kv in (1.76, 4.92, 18.18, 21.34):
        add_int_wall_v(B, kv, 0.44, 5.36, Z_L3, 8.98)
    # South & North Cross-Gable knee-walls (U=5.75 & U=9.20)
    for ku in (5.75, 9.20):
        add_int_wall_u(B, ku, 0.44, 3.54, Z_L3, 9.18)
        add_int_wall_u(B, ku, 19.56, 22.66, Z_L3, 9.18)

    # L3 Main Spine Corridor Walls (U=5.45 & U=11.96) + Barrel Dormer Suite Partitions (V=8.42, 10.50, 12.60, 14.68!)
    add_int_wall_u(B, 5.45, 1.80, 21.30, Z_L3, Z_CEIL_L3, doors=[
        (2.85, 3.75, 2.22),  # Suite 304 (South Front Gable)
        (9.00, 9.90, 2.22),  # Suite 301 (South Barrel Dormer)
        (11.10, 12.00, 2.22),  # Suite 302 (Center Barrel Dormer)
        (13.20, 14.10, 2.22),  # Suite 303 (North Barrel Dormer)
        (19.35, 20.25, 2.22),  # Suite 305 (North Front Gable)
    ])
    # Partitions between the 3 Barrel Dormer Suites (aligning cleanly with piers between dormers!)
    for pv in (8.42, 10.50, 12.60, 14.68):
        add_int_wall_v(B, pv, 1.65, 5.42, Z_L3, Z_CEIL_L3)
    # Interior Barrel Dormer Window Alcove Cheeks (12mm inset from exterior dark trim & 10mm below alcove ceiling!)
    for dvc in (9.45, 11.55, 13.65):
        B.box('IntWall', 'PKP_Plaster', 0.14, 1.65, dvc - 0.706, dvc - 0.652, Z_L3 + 0.012, 8.768)
        B.box('IntWall', 'PKP_Plaster', 0.14, 1.65, dvc + 0.652, dvc + 0.706, Z_L3 + 0.012, 8.768)
        B.box('IntCeil', 'PKP_CeilingWhite', 0.14, 1.65, dvc - 0.648, dvc + 0.648, 8.780, 8.820)
        # Built-in Dormer Window Study Desk facing Grant Street!
        B.box('IntFurn', 'PKP_Oak', 0.18, 0.88, dvc - 0.64, dvc + 0.64, Z_L3 + 0.72, Z_L3 + 0.77)
        add_wooden_chair(B, 1.25, dvc, Z_L3, yaw_deg=-90.0, mat='PKP_Oak', pad_mat='PKP_PiKappBlue')
    # Cross-Gable Suite Doors (V=3.54 & V=19.56)
    add_int_wall_v(B, 3.54, 5.75, 9.20, Z_L3, 9.18, doors=[(7.00, 7.90, 2.22)])
    add_int_wall_v(B, 19.56, 5.75, 9.20, Z_L3, 9.18, doors=[(7.00, 7.90, 2.22)])
    # Rear Egress Stairwell Top Landing Enclosure on L3 + East Wing Spine & Gang Bathroom
    add_int_wall_v(B, 10.30, 8.92, 12.32, Z_L3, Z_CEIL_L3)
    add_int_wall_v(B, 12.94, 8.92, 12.32, Z_L3, Z_CEIL_L3)
    add_int_wall_u(B, 8.92, 10.30, 12.94, Z_L3, Z_CEIL_L3, doors=[(11.10, 12.10, 2.22)])
    add_int_wall_u(B, 12.32, 10.30, 12.94, Z_L3, Z_CEIL_L3, doors=[(11.10, 12.10, 2.22)])
    add_int_wall_u(B, 11.96, 3.56, 10.28, Z_L3, Z_CEIL_L3, doors=[(5.40, 6.30, 2.22), (8.20, 9.10, 2.22)])
    add_int_wall_u(B, 11.96, 12.96, 19.55, Z_L3, Z_CEIL_L3, doors=[(14.10, 15.00, 2.22), (17.10, 18.00, 2.22)])
    for pv in (7.20, 10.30, 12.94, 15.90):
        add_int_wall_v(B, pv, 11.98, 15.86, Z_L3, Z_CEIL_L3)

    # L3 Corridor Lights
    for lv in (5.0, 9.5, 13.5, 18.0):
        add_ceiling_light(B, 7.00, lv, Z_CEIL_L3, radius=0.14)
    for lv in (6.5, 15.5):
        add_ceiling_light(B, 11.15, lv, Z_CEIL_L3, radius=0.14)

    # Furnish 3 West Barrel-Dormer Suites (301, 302, 303) — single oak bed + wardrobe + dormer desk (above!) + rug + warm light!
    for sv0, sv1 in [(8.46, 10.46), (10.54, 12.56), (12.64, 14.64)]:
        svc = 0.5 * (sv0 + sv1)
        B.box('IntFloor', 'PKP_CrimsonRug', 2.40, 4.18, svc - 0.52, svc + 0.52, Z_L3 + 0.006, Z_L3 + 0.011)
        add_ceiling_light(B, 3.80, svc, Z_CEIL_L3, radius=0.15)
        add_dorm_bed(B, 3.65, sv0 + 0.74, Z_L3, yaw_deg=0.0, bunk=False, blanket_mat='PKP_PiKappBlue')
        add_wardrobe(B, 4.75, sv1 - 0.36, Z_L3, yaw_deg=180.0)

    # Furnish Twin Front Gable Attic Suites (304 & 305) & Twin Cross-Gable Attic Suites (306 & 307)!
    add_dorm_suite_furniture(B, 0.50, 5.32, 1.90, 4.62, Z_L3, 8.98, door_side='E', bunk=False)
    add_dorm_suite_furniture(B, 0.50, 5.32, 18.48, 21.20, Z_L3, 8.98, door_side='E', bunk=False)
    add_dorm_suite_furniture(B, 5.82, 9.14, 0.48, 3.48, Z_L3, 9.18, door_side='N', bunk=False)
    add_dorm_suite_furniture(B, 5.82, 9.14, 19.62, 22.62, Z_L3, 9.18, door_side='S', bunk=False)

    # Furnish 4 Full-Height East Wing Dorm Suites (308..311) + 3F Gang Bathroom + Upper Study Commons!
    add_dorm_suite_furniture(B, 12.00, 15.86, 3.56, 7.16, Z_L3, Z_CEIL_L3, door_side='W', bunk=True)
    add_dorm_suite_furniture(B, 12.00, 15.86, 7.24, 10.26, Z_L3, Z_CEIL_L3, door_side='W', bunk=True)
    add_dorm_suite_furniture(B, 12.00, 15.86, 12.98, 15.86, Z_L3, Z_CEIL_L3, door_side='W', bunk=True)
    add_dorm_suite_furniture(B, 12.00, 15.86, 15.94, 19.55, Z_L3, Z_CEIL_L3, door_side='W', bunk=True)
    add_gang_bathroom(B, 12.36, 15.86, 10.34, 12.90, Z_L3, Z_CEIL_L3)
    # 3F Upper Study Lounge Commons (U=7.60..10.50, V=5.50..9.80 & 13.50..17.80)
    add_chesterfield_sofa(B, 9.20, 7.40, Z_L3, length=1.85, yaw_deg=90.0)
    add_study_desk(B, 9.20, 15.80, Z_L3, yaw_deg=90.0)


# ---------------------------------------------------------------------------
# Calibrated Native Cycles Interior Area Lights (100% Native, Invisible to Camera/Glossy!)
# ---------------------------------------------------------------------------
def add_native_lights(coll):
    light_specs = [
        # Level 1 Warm Residential & Chapter Lights (3000K-3400K warm architectural glow!)
        ('L1_Foyer',        4.50, 11.55, 3.16, 2.2, 2.8, 220, (1.0, 0.94, 0.84)),
        ('L1_GreatRoom_W',  3.90,  4.45, 3.16, 3.0, 3.6, 360, (1.0, 0.92, 0.80)),
        ('L1_GreatRoom_E',  7.50,  4.45, 3.16, 2.6, 3.6, 320, (1.0, 0.92, 0.80)),
        ('L1_FireGlow',     9.75,  4.45, 0.85, 0.5, 0.8,  85, (1.0, 0.52, 0.16)),
        ('L1_Library_W',    3.90, 18.65, 3.16, 3.0, 3.6, 340, (1.0, 0.93, 0.82)),
        ('L1_Library_E',    7.50, 18.65, 3.16, 2.6, 3.6, 300, (1.0, 0.93, 0.82)),
        ('L1_RecRoom',     13.25,  6.70, 3.16, 3.2, 3.8, 340, (1.0, 0.94, 0.84)),
        ('L1_Dining',      13.35, 14.60, 3.16, 3.2, 2.2, 300, (1.0, 0.92, 0.80)),
        ('L1_Kitchen',     13.20, 17.90, 3.16, 3.2, 2.2, 340, (0.98, 0.98, 0.96)),
        ('L1_RearHall',    13.20, 11.65, 3.16, 2.4, 1.2, 120, (1.0, 0.95, 0.88)),
        # Level 2 Dormitory Suites, Alcove, Corridor & Gang Bathroom
        ('L2_FrontAlcove',  2.50, 11.55, 6.22, 2.6, 3.2, 240, (1.0, 0.94, 0.84)),
        ('L2_Corr_S',       6.18,  6.80, 6.22, 1.2, 4.5, 160, (1.0, 0.95, 0.86)),
        ('L2_Corr_N',       6.18, 16.50, 6.22, 1.2, 4.5, 160, (1.0, 0.95, 0.86)),
        ('L2_SW_Suites',    2.80,  3.20, 6.22, 2.8, 4.2, 240, (1.0, 0.94, 0.85)),
        ('L2_WMid_S',       2.80,  7.30, 6.22, 2.4, 1.8, 140, (1.0, 0.94, 0.85)),
        ('L2_NW_Suites',    2.80, 19.80, 6.22, 2.8, 4.2, 240, (1.0, 0.94, 0.85)),
        ('L2_SE_Suites',   13.90,  6.80, 6.22, 2.4, 4.8, 260, (1.0, 0.94, 0.85)),
        ('L2_NE_Suites',   13.90, 16.20, 6.22, 2.4, 4.8, 260, (1.0, 0.94, 0.85)),
        ('L2_GangBath',    14.10, 11.62, 6.22, 2.4, 1.8, 220, (0.98, 0.99, 1.00)),
        ('L2_StudyLge',     8.75,  6.80, 6.22, 2.2, 3.8, 180, (1.0, 0.94, 0.85)),
        ('L2_StudyComp',    8.75, 17.10, 6.22, 2.2, 3.4, 180, (1.0, 0.94, 0.85)),
        # Level 3 Barrel-Dormer Suites, Gable Suites & East Wing Dorms
        ('L3_Dormer_S',     3.40,  9.45, 9.22, 2.2, 1.4, 150, (1.0, 0.94, 0.84)),
        ('L3_Dormer_C',     3.40, 11.55, 9.22, 2.2, 1.4, 150, (1.0, 0.94, 0.84)),
        ('L3_Dormer_N',     3.40, 13.65, 9.22, 2.2, 1.4, 150, (1.0, 0.94, 0.84)),
        ('L3_Gable_S',      3.00,  3.32, 8.78, 2.8, 2.0, 180, (1.0, 0.94, 0.84)),
        ('L3_Gable_N',      3.00, 19.78, 8.78, 2.8, 2.0, 180, (1.0, 0.94, 0.84)),
        ('L3_Cross_S',      7.48,  2.00, 8.95, 2.2, 2.0, 160, (1.0, 0.94, 0.84)),
        ('L3_Cross_N',      7.48, 21.10, 8.95, 2.2, 2.0, 160, (1.0, 0.94, 0.84)),
        ('L3_Corr',         7.80, 11.55, 9.22, 2.2, 6.0, 220, (1.0, 0.94, 0.85)),
        ('L3_SE_Suites',   13.90,  6.80, 9.22, 2.4, 4.8, 250, (1.0, 0.94, 0.85)),
        ('L3_NE_Suites',   13.90, 16.20, 9.22, 2.4, 4.8, 250, (1.0, 0.94, 0.85)),
        ('L3_GangBath',    14.10, 11.62, 9.22, 2.4, 1.8, 210, (0.98, 0.99, 1.00)),
    ]
    for name, u, v, z, su, sv, energy, col in light_specs:
        ld = bpy.data.lights.new(f'PKP_Light_{name}', type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = su
        ld.size_y = sv
        ld.energy = energy
        ld.color = col
        ld.spread = math.radians(125.0)
        lo = bpy.data.objects.new(f'PKP_Light_{name}', ld)
        lo.location = uvz_to_world(u, v, z)
        lo.rotation_euler = (0.0, 0.0, ANG_U)
        lo.visible_camera = False
        lo.visible_glossy = False
        coll.objects.link(lo)


# ---------------------------------------------------------------------------
# Build, Tag Metadata, Verify Zero Leaks & Save
# ---------------------------------------------------------------------------
def main():
    coll = reset_scene()
    mats = build_materials()
    B = Builder(coll, mats)

    build_exterior(B)
    build_interior(B)
    B.commit_all()
    add_native_lights(coll)

    coll['asset_id'] = ASSET_ID
    coll['building_name'] = 'Pi Kappa Phi (Omega Chapter)'
    coll['address'] = '330 N. Grant Street, West Lafayette, IN'
    coll['gis_fid'] = 799
    coll['second_pass_revision'] = 'r01'
    coll['placement_transform'] = 'identity; object coordinates retained in campus world space'

    # Clean out any unused data blocks & verify zero objects outside export collection
    sc = bpy.context.scene
    for ob in list(sc.collection.objects):
        if ob.name not in coll.objects:
            sc.collection.objects.unlink(ob)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()

    out_abs = os.path.abspath(OUTPUT_BLEND)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)
    print(f'[PKP SECOND PASS] Saved {out_abs} | objects={len(coll.objects)} | materials={len(bpy.data.materials)}')


if __name__ == '__main__':
    main()
