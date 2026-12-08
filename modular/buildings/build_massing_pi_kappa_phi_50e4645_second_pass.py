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

# Verified Tudor Architectural Vertical Datums (meters above grade Z = 0.0, matched to V2 & V4!)
Z_L1 = 0.14
Z_CEIL_L1 = 3.35
Z_L2 = 3.60
Z_CEIL_L2 = 6.42
Z_L3 = 6.68
Z_CEIL_L3 = 9.18
Z_EAVE = 6.50
Z_RIDGE = 10.45
Z_FLAT_ROOF = 9.40
Z_FLAT_PARAPET = 9.80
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

    # 1. Signature Irregular Random-Coursed Warm Indiana Limestone Ashlar (calibrated for neutral Nishita daylight!)
    stone = simple_mat('PKP_AshlarStone', (0.36, 0.30, 0.24), rough=0.88)
    nt = stone.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    if 'Specular IOR Level' in bs.inputs:
        bs.inputs['Specular IOR Level'].default_value = 0.22
    geom, cvec, _ = add_uv_coord_nodes(nt)
    btex = ns.new('ShaderNodeTexBrick')
    btex.offset = 0.42; btex.inputs['Scale'].default_value = 1.45
    btex.inputs['Mortar Size'].default_value = 0.022; btex.inputs['Mortar Smooth'].default_value = 0.05
    btex.inputs['Brick Width'].default_value = 0.78; btex.inputs['Row Height'].default_value = 0.34
    btex.inputs['Color1'].default_value = (0.42, 0.35, 0.27, 1.0)  # warm buff-tan Indiana limestone
    btex.inputs['Color2'].default_value = (0.24, 0.20, 0.16, 1.0)  # weathered warm taupe-brown blocks
    btex.inputs['Mortar'].default_value = (0.14, 0.12, 0.095, 1.0) # crisp shadowed mortar joints
    lk.new(cvec.outputs['Vector'], btex.inputs['Vector'])
    btex2 = ns.new('ShaderNodeTexBrick')
    btex2.offset = 0.63; btex2.inputs['Scale'].default_value = 2.15
    btex2.inputs['Mortar Size'].default_value = 0.018; btex2.inputs['Mortar Smooth'].default_value = 0.05
    btex2.inputs['Brick Width'].default_value = 0.92; btex2.inputs['Row Height'].default_value = 0.42
    btex2.inputs['Color1'].default_value = (0.48, 0.41, 0.32, 1.0)  # honey-cream limestone blocks
    btex2.inputs['Color2'].default_value = (0.30, 0.25, 0.19, 1.0)  # medium warm sandstone blocks
    btex2.inputs['Mortar'].default_value = (0.15, 0.13, 0.10, 1.0)
    lk.new(cvec.outputs['Vector'], btex2.inputs['Vector'])
    nmask = ns.new('ShaderNodeTexNoise'); nmask.inputs['Scale'].default_value = 1.1; nmask.inputs['Detail'].default_value = 4.0
    lk.new(geom.outputs['Position'], nmask.inputs['Vector'])
    bmix = ns.new('ShaderNodeMix'); bmix.data_type = 'RGBA'; bmix.blend_type = 'MIX'
    lk.new(nmask.outputs['Fac'], bmix.inputs['Factor']); lk.new(btex.outputs['Color'], bmix.inputs[6]); lk.new(btex2.outputs['Color'], bmix.inputs[7])
    n2 = ns.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 2.8; n2.inputs['Detail'].default_value = 8.0
    lk.new(geom.outputs['Position'], n2.inputs['Vector'])
    nrp = ns.new('ShaderNodeValToRGB')
    nrp.color_ramp.elements[0].position = 0.22; nrp.color_ramp.elements[0].color = (0.72, 0.68, 0.64, 1.0)
    nrp.color_ramp.elements[1].position = 0.80; nrp.color_ramp.elements[1].color = (1.02, 0.99, 0.94, 1.0)
    lk.new(n2.outputs['Fac'], nrp.inputs['Fac'])
    cmix = ns.new('ShaderNodeMix'); cmix.data_type = 'RGBA'; cmix.blend_type = 'MULTIPLY'; cmix.inputs['Factor'].default_value = 0.65
    lk.new(bmix.outputs[2], cmix.inputs[6]); lk.new(nrp.outputs['Color'], cmix.inputs[7])
    lk.new(cmix.outputs[2], bs.inputs['Base Color'])
    bmp = ns.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.48; bmp.inputs['Distance'].default_value = 0.022
    lk.new(btex.outputs['Fac'], bmp.inputs['Height']); lk.new(bmp.outputs['Normal'], bs.inputs['Normal'])

    # 2. Smooth Cut Indiana Limestone Trim (crisp pale dressed cream-buff contrasting cleanly against variegated ashlar!)
    trim = simple_mat('PKP_LimestoneTrim', (0.58, 0.53, 0.45), rough=0.80)
    nt = trim.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    if 'Specular IOR Level' in bs.inputs:
        bs.inputs['Specular IOR Level'].default_value = 0.24
    geom = ns.new('ShaderNodeNewGeometry')
    tn = ns.new('ShaderNodeTexNoise'); tn.inputs['Scale'].default_value = 4.5; tn.inputs['Detail'].default_value = 6.0
    trp = ns.new('ShaderNodeValToRGB')
    trp.color_ramp.elements[0].position = 0.25; trp.color_ramp.elements[0].color = (0.52, 0.47, 0.40, 1.0)
    trp.color_ramp.elements[1].position = 0.78; trp.color_ramp.elements[1].color = (0.64, 0.59, 0.50, 1.0)
    lk.new(geom.outputs['Position'], tn.inputs['Vector']); lk.new(tn.outputs['Fac'], trp.inputs['Fac'])
    lk.new(trp.outputs['Color'], bs.inputs['Base Color'])
    tbmp = ns.new('ShaderNodeBump'); tbmp.inputs['Strength'].default_value = 0.14; tbmp.inputs['Distance'].default_value = 0.008
    lk.new(tn.outputs['Fac'], tbmp.inputs['Height']); lk.new(tbmp.outputs['Normal'], bs.inputs['Normal'])

    # 3. Deep Weathered Dark Charcoal-Brown Architectural Roof Shingles — Calibrated for Neutral Physical Daylight!
    # Low Specular IOR Level (0.16) + Roughness 0.94 prevents sky washout under Nishita MULTIPLE_SCATTERING daylight!
    shing = simple_mat('PKP_RoofShingle', (0.034, 0.028, 0.024), rough=0.94)
    nt = shing.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    if 'Specular IOR Level' in bs.inputs:
        bs.inputs['Specular IOR Level'].default_value = 0.16
    geom = ns.new('ShaderNodeNewGeometry')
    p_sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], p_sep.inputs['Vector'])
    n_sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Normal'], n_sep.inputs['Vector'])
    ax = ns.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; lk.new(n_sep.outputs['X'], ax.inputs[0])
    ay = ns.new('ShaderNodeMath'); ay.operation = 'ABSOLUTE'; lk.new(n_sep.outputs['Y'], ay.inputs[0])
    is_ew = ns.new('ShaderNodeMath'); is_ew.operation = 'GREATER_THAN'
    lk.new(ax.outputs['Value'], is_ew.inputs[0]); lk.new(ay.outputs['Value'], is_ew.inputs[1])
    # E/W-facing slopes (West roof, East back roof, Cross-Gables, Dormers): courses run N-S along Y, step up-slope along X!
    mx_ew = ns.new('ShaderNodeMath'); mx_ew.operation = 'MULTIPLY'; mx_ew.inputs[1].default_value = 1.25
    lk.new(p_sep.outputs['X'], mx_ew.inputs[0])
    v_ew = ns.new('ShaderNodeCombineXYZ')
    lk.new(p_sep.outputs['Y'], v_ew.inputs['X']); lk.new(mx_ew.outputs['Value'], v_ew.inputs['Y'])
    # N/S-facing slopes (Front Gable slopes & Hip-Returns): courses run E-W along X, step up-slope along Y!
    my_ns = ns.new('ShaderNodeMath'); my_ns.operation = 'MULTIPLY'; my_ns.inputs[1].default_value = 1.25
    lk.new(p_sep.outputs['Y'], my_ns.inputs[0])
    v_ns = ns.new('ShaderNodeCombineXYZ')
    lk.new(p_sep.outputs['X'], v_ns.inputs['X']); lk.new(my_ns.outputs['Value'], v_ns.inputs['Y'])
    def make_shingle_brick(vec_out):
        bt = ns.new('ShaderNodeTexBrick')
        bt.offset = 0.5; bt.inputs['Scale'].default_value = 3.0
        bt.inputs['Brick Width'].default_value = 0.72; bt.inputs['Row Height'].default_value = 0.24
        bt.inputs['Mortar Size'].default_value = 0.024; bt.inputs['Mortar Smooth'].default_value = 0.04
        bt.inputs['Color1'].default_value = (0.044, 0.036, 0.031, 1.0)
        bt.inputs['Color2'].default_value = (0.024, 0.020, 0.017, 1.0)
        bt.inputs['Mortar'].default_value = (0.010, 0.008, 0.007, 1.0)
        lk.new(vec_out, bt.inputs['Vector'])
        return bt
    st_ns = make_shingle_brick(v_ns.outputs['Vector'])
    st_ew = make_shingle_brick(v_ew.outputs['Vector'])
    smix_c = ns.new('ShaderNodeMix'); smix_c.data_type = 'RGBA'
    lk.new(is_ew.outputs['Value'], smix_c.inputs['Factor'])
    lk.new(st_ns.outputs['Color'], smix_c.inputs[6]); lk.new(st_ew.outputs['Color'], smix_c.inputs[7])
    lk.new(smix_c.outputs[2], bs.inputs['Base Color'])
    smix_f = ns.new('ShaderNodeMix'); smix_f.data_type = 'FLOAT'
    lk.new(is_ew.outputs['Value'], smix_f.inputs['Factor'])
    lk.new(st_ns.outputs['Fac'], smix_f.inputs[2]); lk.new(st_ew.outputs['Fac'], smix_f.inputs[3])
    sbmp = ns.new('ShaderNodeBump'); sbmp.inputs['Strength'].default_value = 0.52; sbmp.inputs['Distance'].default_value = 0.015
    lk.new(smix_f.outputs[0], sbmp.inputs['Height']); lk.new(sbmp.outputs['Normal'], bs.inputs['Normal'])

    # 4. Light-Gray Flat EPDM Rear Roof Membrane (A1: esri_aerial_z19_330_n_grant.jpg!)
    simple_mat('PKP_FlatRoofEPDM', (0.52, 0.53, 0.52), rough=0.86)
    dt_mat = simple_mat('PKP_DarkTrim', (0.042, 0.032, 0.026), rough=0.58, metal=0.20)   # Rich dark espresso-bronze Tudor frames/bargeboards/dormer cheeks
    if 'Specular IOR Level' in dt_mat.node_tree.nodes['Principled BSDF'].inputs:
        dt_mat.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.25
    simple_mat('PKP_DarkBronze', (0.042, 0.036, 0.031), rough=0.36, metal=0.65)
    simple_mat('PKP_SilverMetal', (0.68, 0.70, 0.72), rough=0.30, metal=0.80)
    simple_mat('PKP_Stainless', (0.78, 0.80, 0.82), rough=0.20, metal=0.92)
    simple_mat('PKP_BrassGold', (0.76, 0.60, 0.22), rough=0.26, metal=0.82)
    simple_mat('PKP_Concrete', (0.56, 0.55, 0.52), rough=0.80)

    # 5. Architectural Anti-Reflective Window Glazing (crisp clear interior sky view + subtle oblique exterior Fresnel tint!)
    glass = bpy.data.materials.new('PKP_Glass')
    glass.use_nodes = True
    nt = glass.node_tree; ns = nt.nodes; lk = nt.links
    for n in list(ns):
        if n.type != 'OUTPUT_MATERIAL':
            ns.remove(n)
    out = ns['Material Output']
    tr = ns.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.84, 0.90, 0.94, 1.0)
    gl = ns.new('ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value = (0.76, 0.86, 0.96, 1.0); gl.inputs['Roughness'].default_value = 0.03
    lw = ns.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    pw = ns.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0
    lk.new(lw.outputs['Facing'], pw.inputs[0])
    mf = ns.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = 0.16
    lk.new(pw.outputs['Value'], mf.inputs[0])
    af = ns.new('ShaderNodeMath'); af.operation = 'ADD'; af.use_clamp = True; af.inputs[1].default_value = 0.03
    lk.new(mf.outputs['Value'], af.inputs[0])
    mix = ns.new('ShaderNodeMixShader'); lk.new(af.outputs['Value'], mix.inputs['Fac']); lk.new(tr.outputs['BSDF'], mix.inputs[1]); lk.new(gl.outputs['BSDF'], mix.inputs[2])
    lp = ns.new('ShaderNodeLightPath')
    mix2 = ns.new('ShaderNodeMixShader')
    tr_sh = ns.new('ShaderNodeBsdfTransparent'); tr_sh.inputs['Color'].default_value = (0.96, 0.98, 1.00, 1.0)
    lk.new(lp.outputs['Is Shadow Ray'], mix2.inputs['Fac']); lk.new(mix.outputs['Shader'], mix2.inputs[1]); lk.new(tr_sh.outputs['BSDF'], mix2.inputs[2])
    lk.new(mix2.outputs['Shader'], out.inputs['Surface'])
    glass.diffuse_color = (0.14, 0.24, 0.30, 0.35)
    M['PKP_Glass'] = glass

    # Subtle dark leaded glass for Gothic lancets so left & right match cleanly
    lglass = bpy.data.materials.new('PKP_LeadedGlass')
    lglass.use_nodes = True
    nt = lglass.node_tree; ns = nt.nodes; lk = nt.links
    for n in list(ns):
        if n.type != 'OUTPUT_MATERIAL':
            ns.remove(n)
    out = ns['Material Output']
    tr = ns.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.28, 0.32, 0.36, 1.0)
    gl = ns.new('ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value = (0.52, 0.58, 0.64, 1.0); gl.inputs['Roughness'].default_value = 0.12
    mix = ns.new('ShaderNodeMixShader'); mix.inputs['Fac'].default_value = 0.24
    lk.new(tr.outputs['BSDF'], mix.inputs[1]); lk.new(gl.outputs['BSDF'], mix.inputs[2])
    lp = ns.new('ShaderNodeLightPath')
    mix2 = ns.new('ShaderNodeMixShader')
    tr_sh = ns.new('ShaderNodeBsdfTransparent'); tr_sh.inputs['Color'].default_value = (0.90, 0.92, 0.95, 1.0)
    lk.new(lp.outputs['Is Shadow Ray'], mix2.inputs['Fac']); lk.new(mix.outputs['Shader'], mix2.inputs[1]); lk.new(tr_sh.outputs['BSDF'], mix2.inputs[2])
    lk.new(mix2.outputs['Shader'], out.inputs['Surface'])
    M['PKP_LeadedGlass'] = lglass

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

    # Ceramic Bathroom Tile Grid & Commercial Kitchen Quarry Tile Grid (no flat matte blobs!)
    btile = simple_mat('PKP_BathTile', (0.78, 0.77, 0.74), rough=0.26, coat=0.45)
    nt = btile.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    g = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(g.outputs['Position'], sep.inputs['Vector'])
    pv = ns.new('ShaderNodeCombineXYZ'); lk.new(sep.outputs['X'], pv.inputs['X']); lk.new(sep.outputs['Y'], pv.inputs['Y'])
    bt = ns.new('ShaderNodeTexBrick'); bt.offset = 0.0; bt.inputs['Scale'].default_value = 3.0
    bt.inputs['Brick Width'].default_value = 0.60; bt.inputs['Row Height'].default_value = 0.60
    bt.inputs['Mortar Size'].default_value = 0.015; bt.inputs['Mortar Smooth'].default_value = 0.04
    bt.inputs['Color1'].default_value = (0.82, 0.81, 0.78, 1.0); bt.inputs['Color2'].default_value = (0.74, 0.73, 0.70, 1.0)
    bt.inputs['Mortar'].default_value = (0.48, 0.48, 0.46, 1.0)
    lk.new(pv.outputs['Vector'], bt.inputs['Vector']); lk.new(bt.outputs['Color'], bs.inputs['Base Color'])

    ktile = simple_mat('PKP_KitchenTile', (0.19, 0.058, 0.038), rough=0.38, coat=0.22)
    nt = ktile.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    g = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(g.outputs['Position'], sep.inputs['Vector'])
    pv = ns.new('ShaderNodeCombineXYZ'); lk.new(sep.outputs['X'], pv.inputs['X']); lk.new(sep.outputs['Y'], pv.inputs['Y'])
    kt = ns.new('ShaderNodeTexBrick'); kt.offset = 0.0; kt.inputs['Scale'].default_value = 4.0
    kt.inputs['Brick Width'].default_value = 0.60; kt.inputs['Row Height'].default_value = 0.60
    kt.inputs['Mortar Size'].default_value = 0.022; kt.inputs['Mortar Smooth'].default_value = 0.04
    kt.inputs['Color1'].default_value = (0.21, 0.065, 0.042, 1.0); kt.inputs['Color2'].default_value = (0.16, 0.048, 0.030, 1.0)
    kt.inputs['Mortar'].default_value = (0.10, 0.09, 0.08, 1.0)
    lk.new(pv.outputs['Vector'], kt.inputs['Vector']); lk.new(kt.outputs['Color'], bs.inputs['Base Color'])

    # Glazed White Ceramic Subway-Tile Bathroom Wall Wainscot (3D running-bond ceramic grout bump!)
    st = simple_mat('PKP_SubwayTile', (0.90, 0.91, 0.90), rough=0.14, coat=0.75)
    nt = st.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    _, cvec_st, _ = add_uv_coord_nodes(nt)
    sbt = ns.new('ShaderNodeTexBrick'); sbt.offset = 0.5; sbt.inputs['Scale'].default_value = 5.2
    sbt.inputs['Brick Width'].default_value = 0.95; sbt.inputs['Row Height'].default_value = 0.42
    sbt.inputs['Mortar Size'].default_value = 0.024; sbt.inputs['Mortar Smooth'].default_value = 0.04
    sbt.inputs['Color1'].default_value = (0.92, 0.93, 0.92, 1.0); sbt.inputs['Color2'].default_value = (0.87, 0.89, 0.88, 1.0)
    sbt.inputs['Mortar'].default_value = (0.62, 0.63, 0.62, 1.0)
    lk.new(cvec_st.outputs['Vector'], sbt.inputs['Vector']); lk.new(sbt.outputs['Color'], bs.inputs['Base Color'])
    sbmp_st = ns.new('ShaderNodeBump'); sbmp_st.inputs['Strength'].default_value = 0.22; sbmp_st.inputs['Distance'].default_value = 0.004
    lk.new(sbt.outputs['Fac'], sbmp_st.inputs['Height']); lk.new(sbmp_st.outputs['Normal'], bs.inputs['Normal'])

    simple_mat('PKP_Granite', (0.20, 0.19, 0.18), rough=0.18, coat=0.70)
    simple_mat('PKP_Mirror', (0.94, 0.96, 0.98), rough=0.02, metal=0.98)

    # Refined Silky Procedural Wood Grain on Oak & Walnut (zero zebra stripes!)
    oak = simple_mat('PKP_Oak', (0.42, 0.25, 0.11), rough=0.36, coat=0.24)
    nt = oak.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    g = ns.new('ShaderNodeNewGeometry')
    wv = ns.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 6.5; wv.inputs['Detail'].default_value = 8.0; wv.inputs['Distortion'].default_value = 0.8
    lk.new(g.outputs['Position'], wv.inputs['Vector'])
    rp = ns.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = 0.28; rp.color_ramp.elements[0].color = (0.35, 0.20, 0.09, 1.0)
    rp.color_ramp.elements[1].position = 0.78; rp.color_ramp.elements[1].color = (0.48, 0.29, 0.13, 1.0)
    lk.new(wv.outputs['Fac'], rp.inputs['Fac']); lk.new(rp.outputs['Color'], bs.inputs['Base Color'])

    wal = simple_mat('PKP_Walnut', (0.16, 0.085, 0.040), rough=0.34, coat=0.28)
    nt = wal.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    g = ns.new('ShaderNodeNewGeometry')
    wv = ns.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 7.0; wv.inputs['Detail'].default_value = 8.0; wv.inputs['Distortion'].default_value = 0.7
    lk.new(g.outputs['Position'], wv.inputs['Vector'])
    rp = ns.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = 0.28; rp.color_ramp.elements[0].color = (0.11, 0.056, 0.026, 1.0)
    rp.color_ramp.elements[1].position = 0.78; rp.color_ramp.elements[1].color = (0.20, 0.108, 0.052, 1.0)
    lk.new(wv.outputs['Fac'], rp.inputs['Fac']); lk.new(rp.outputs['Color'], bs.inputs['Base Color'])

    def add_woven_rug_nodes(mat, col_lo, col_hi):
        nt = mat.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
        g = ns.new('ShaderNodeNewGeometry')
        wv = ns.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
        wv.inputs['Scale'].default_value = 28.0; wv.inputs['Distortion'].default_value = 2.2; wv.inputs['Detail'].default_value = 4.0
        lk.new(g.outputs['Position'], wv.inputs['Vector'])
        n_r = ns.new('ShaderNodeTexNoise'); n_r.inputs['Scale'].default_value = 9.0; n_r.inputs['Detail'].default_value = 8.0
        lk.new(g.outputs['Position'], n_r.inputs['Vector'])
        mx = ns.new('ShaderNodeMix'); mx.data_type = 'FLOAT'; mx.inputs['Factor'].default_value = 0.55
        lk.new(wv.outputs['Fac'], mx.inputs[2]); lk.new(n_r.outputs['Fac'], mx.inputs[3])
        rp = ns.new('ShaderNodeValToRGB')
        rp.color_ramp.elements[0].position = 0.22; rp.color_ramp.elements[0].color = (*col_lo, 1.0)
        rp.color_ramp.elements[1].position = 0.78; rp.color_ramp.elements[1].color = (*col_hi, 1.0)
        lk.new(mx.outputs[0], rp.inputs['Fac']); lk.new(rp.outputs['Color'], bs.inputs['Base Color'])
        rb = ns.new('ShaderNodeBump'); rb.inputs['Strength'].default_value = 0.18; rb.inputs['Distance'].default_value = 0.005
        lk.new(mx.outputs[0], rb.inputs['Height']); lk.new(rb.outputs['Normal'], bs.inputs['Normal'])

    simple_mat('PKP_DarkWood', (0.095, 0.052, 0.026), rough=0.36)
    simple_mat('PKP_LeatherBrown', (0.085, 0.032, 0.014), rough=0.40, coat=0.25)  # Rich dark saddle-espresso Chesterfield leather!
    m_blue = simple_mat('PKP_PiKappBlue', (0.015, 0.045, 0.19), rough=0.84)       # Woven regal Pi Kappa Phi Royal Navy!
    add_woven_rug_nodes(m_blue, (0.011, 0.034, 0.145), (0.024, 0.068, 0.245))
    simple_mat('PKP_PiKappGold', (0.74, 0.56, 0.10), rough=0.40, metal=0.25)      # Rich antique Pi Kappa Phi Gold!
    m_crim = simple_mat('PKP_CrimsonRug', (0.14, 0.015, 0.015), rough=0.90)       # Woven Persian Burgundy Crimson rug!
    add_woven_rug_nodes(m_crim, (0.095, 0.010, 0.012), (0.195, 0.025, 0.022))
    simple_mat('PKP_PoolFelt', (0.014, 0.145, 0.038), rough=0.86)                 # Classic deep tournament billiards green!
    simple_mat('PKP_EmeraldGlass', (0.02, 0.24, 0.08), rough=0.12, coat=0.85, emit=(0.04, 0.35, 0.12), emit_str=0.85)  # Banker's lamp shade!
    simple_mat('PKP_WhiteLinen', (0.94, 0.93, 0.90), rough=0.72)
    simple_mat('PKP_Charcoal', (0.14, 0.14, 0.15), rough=0.48, metal=0.40)
    simple_mat('PKP_WhitePorcelain', (0.95, 0.95, 0.94), rough=0.14, coat=0.72)
    # Detailed desktop monitor UI screen (dark IDE/document layout bands instead of blank pale blue!)
    scr = simple_mat('PKP_Screen', (0.05, 0.09, 0.16), rough=0.14, emit=(0.14, 0.26, 0.44), emit_str=1.0)
    nt = scr.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    gs = ns.new('ShaderNodeNewGeometry')
    sb = ns.new('ShaderNodeTexBrick'); sb.offset = 0.0; sb.inputs['Scale'].default_value = 9.0
    sb.inputs['Brick Width'].default_value = 1.4; sb.inputs['Row Height'].default_value = 0.18
    sb.inputs['Mortar Size'].default_value = 0.035
    sb.inputs['Color1'].default_value = (0.12, 0.22, 0.38, 1.0); sb.inputs['Color2'].default_value = (0.06, 0.10, 0.18, 1.0)
    sb.inputs['Mortar'].default_value = (0.03, 0.05, 0.09, 1.0)
    lk.new(gs.outputs['Position'], sb.inputs['Vector']); lk.new(sb.outputs['Color'], bs.inputs['Emission Color'])
    simple_mat('PKP_WarmGlow', (1.0, 0.93, 0.80), rough=0.15, emit=(1.0, 0.92, 0.76), emit_str=8.5)
    simple_mat('PKP_FireGlow', (1.0, 0.28, 0.02), rough=0.35, emit=(1.0, 0.26, 0.02), emit_str=4.2)  # Deep glowing amber fireplace embers!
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
        """Cylinder with WELDED curved side ring vertices (true silk-smooth shading!) and crisp separate end caps."""
        bot = [uvz_to_world(cu + r * math.cos(2 * math.pi * i / segs),
                            cv + r * math.sin(2 * math.pi * i / segs), z0) for i in range(segs)]
        top = [uvz_to_world(cu + r * math.cos(2 * math.pi * i / segs),
                            cv + r * math.sin(2 * math.pi * i / segs), z1) for i in range(segs)]
        b0 = len(self.verts)
        self.verts.extend(bot)
        t0 = len(self.verts)
        self.verts.extend(top)
        for i in range(segs):
            j = (i + 1) % segs
            self.faces.append((b0 + i, b0 + j, t0 + j, t0 + i))
            self.smooth_flags.append(smooth)
        self.add_poly(list(reversed(bot)), smooth=False)
        self.add_poly(top, smooth=False)

    def add_uv_sphere_uvz(self, cu, cv, cz, r, rings=10, segs=16, smooth=True):
        """True 3D welded smooth UV-sphere centered at (cu, cv, cz) in UVZ space."""
        top_i = len(self.verts)
        self.verts.append(uvz_to_world(cu, cv, cz + r))
        ring_starts = []
        for ri in range(1, rings):
            phi = math.pi * ri / rings
            zr = cz + r * math.cos(phi)
            rr = r * math.sin(phi)
            r0 = len(self.verts)
            ring_starts.append(r0)
            for si in range(segs):
                th = 2.0 * math.pi * si / segs
                self.verts.append(uvz_to_world(cu + rr * math.cos(th), cv + rr * math.sin(th), zr))
        bot_i = len(self.verts)
        self.verts.append(uvz_to_world(cu, cv, cz - r))
        # Top cap triangles
        r_first = ring_starts[0]
        for si in range(segs):
            sj = (si + 1) % segs
            self.faces.append((top_i, r_first + si, r_first + sj))
            self.smooth_flags.append(smooth)
        # Mid latitude quad strips
        for k in range(len(ring_starts) - 1):
            ra, rb = ring_starts[k], ring_starts[k + 1]
            for si in range(segs):
                sj = (si + 1) % segs
                self.faces.append((ra + si, rb + si, rb + sj, ra + sj))
                self.smooth_flags.append(smooth)
        # Bottom cap triangles
        r_last = ring_starts[-1]
        for si in range(segs):
            sj = (si + 1) % segs
            self.faces.append((r_last + si, bot_i, r_last + sj))
            self.smooth_flags.append(smooth)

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

    def sphere(self, group, mat_name, cu, cv, cz, r, rings=10, segs=16, smooth=True):
        self.get(group, mat_name).add_uv_sphere_uvz(cu, cv, cz, r, rings=rings, segs=segs, smooth=smooth)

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
        b0 = len(b.verts)
        b.verts.extend(r_0)
        b1 = len(b.verts)
        b.verts.extend(r_1)
        for i in range(segs):
            j = (i + 1) % segs
            b.faces.append((b0 + i, b0 + j, b1 + j, b1 + i))
            b.smooth_flags.append(True)
        b.add_poly(list(reversed(r_0)), smooth=False)
        b.add_poly(r_1, smooth=False)

    def add_greek_pkp(self, group, mat_name, u_front, vc, zc, h=0.22, depth=0.014):
        """Crisp 100% portable 3D Greek letters Π Κ Φ facing -U (west) centered at (vc, zc)."""
        u0, u1 = u_front - depth, u_front
        t = h * 0.14  # stroke thickness
        hh = h * 0.50
        hw = h * 0.36
        sp = h * 0.96  # letter spacing along V (left=+V/North to right=-V/South when facing East!)
        # Facing -U (looking East from Grant St), left-to-right is +V -> -V: Π at vc+sp, Κ at vc, Φ at vc-sp!
        # 1. Π (Pi) at v_pi = vc + sp
        vp = vc + sp
        self.box(group, mat_name, u0, u1, vp + hw - t, vp + hw, zc - hh, zc + hh)        # left vertical leg
        self.box(group, mat_name, u0, u1, vp - hw, vp - hw + t, zc - hh, zc + hh)        # right vertical leg
        self.box(group, mat_name, u0, u1, vp - hw - t * 0.35, vp + hw + t * 0.35, zc + hh - t, zc + hh)  # top bar
        # 2. Κ (Kappa) at v_k = vc
        vk = vc
        self.box(group, mat_name, u0, u1, vk + hw - t, vk + hw, zc - hh, zc + hh)        # left vertical stem
        self.rod(group, mat_name, (u0 + depth * 0.5, vk + hw - t, zc - 0.01 * h), (u0 + depth * 0.5, vk - hw + t * 0.4, zc + hh - t * 0.3), t * 0.52, t * 0.52, segs=8)
        self.rod(group, mat_name, (u0 + depth * 0.5, vk + hw * 0.35, zc + 0.04 * h), (u0 + depth * 0.5, vk - hw + t * 0.3, zc - hh + t * 0.3), t * 0.52, t * 0.52, segs=8)
        # 3. Φ (Phi) at v_ph = vc - sp
        vf = vc - sp
        self.box(group, mat_name, u0, u1, vf - t * 0.5, vf + t * 0.5, zc - hh, zc + hh)  # center vertical stem
        self.box(group, mat_name, u0, u1, vf - t * 1.1, vf + t * 1.1, zc + hh - t * 0.7, zc + hh)
        self.box(group, mat_name, u0, u1, vf - t * 1.1, vf + t * 1.1, zc - hh, zc - hh + t * 0.7)
        # Smooth oval ring for Φ
        r_v, r_z = hw * 1.05, hh * 0.62
        n_s = 14
        for k in range(n_s):
            a0 = 2.0 * math.pi * k / n_s
            a1 = 2.0 * math.pi * (k + 1) / n_s
            self.rod(group, mat_name,
                     (u0 + depth * 0.5, vf + r_v * math.cos(a0), zc + r_z * math.sin(a0)),
                     (u0 + depth * 0.5, vf + r_v * math.cos(a1), zc + r_z * math.sin(a1)),
                     t * 0.46, t * 0.46, segs=8)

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

    def sloped_tri(self, group, mat_name, tri_top_uvz, thick=0.22):
        """Emit a closed sloped triangular roof slab from 3 CCW top-surface (u, v, z) corners."""
        top = [uvz_to_world(*p) for p in tri_top_uvz]
        bot = [uvz_to_world(p[0], p[1], p[2] - thick) for p in tri_top_uvz]
        b = self.get(group, mat_name)
        b.add_poly(top)
        b.add_poly(list(reversed(bot)))
        for i in range(3):
            j = (i + 1) % 3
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
                     openings, group='ExtWall', mat='PKP_AshlarStone', interior_plaster=True,
                     plaster_inset_lo=0.37, plaster_inset_hi=0.37):
    """Build true punched ashlar stone wall with strictly disjoint plaster liner & 4-sided window reveals (0 tile cracks!)."""
    c_stone_in = outer_coord - outward_sign * (thickness - 0.068)
    c_dry_out = outer_coord - outward_sign * (thickness - 0.052)
    c_dry_in = outer_coord - outward_sign * thickness
    c0, c1 = min(outer_coord, c_stone_in), max(outer_coord, c_stone_in)
    ci0, ci1 = min(c_dry_out, c_dry_in), max(c_dry_out, c_dry_in)

    def emit(sa, sb, za, zb):
        if sb - sa < 0.01 or zb - za < 0.01:
            return
        sa_dw = max(sa, s0 + plaster_inset_lo)
        sb_dw = min(sb, s1 - plaster_inset_hi)
        za_dw = max(za, Z_L1 + 0.012)
        zb_dw = min(zb, Z_CEIL_L3 - 0.012)
        if axis == 'V':
            B.box(group, mat, c0, c1, sa, sb, za, zb)
            if interior_plaster and zb_dw - za_dw > 0.02 and sb_dw - sa_dw > 0.02:
                B.box('IntWall', 'PKP_Plaster', ci0, ci1, sa_dw, sb_dw, za_dw, zb_dw)
        else:
            B.box(group, mat, sa, sb, c0, c1, za, zb)
            if interior_plaster and zb_dw - za_dw > 0.02 and sb_dw - sa_dw > 0.02:
                B.box('IntWall', 'PKP_Plaster', sa_dw, sb_dw, ci0, ci1, za_dw, zb_dw)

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
                r_in = c_dry_in + outward_sign * 0.006
                r0, r1 = min(r_out, r_in), max(r_out, r_in)
                rt = 0.022
                zl_r = max(za2 + 0.008, Z_L1 + 0.010)
                zh_r = zb2 - 0.008
                is_true_bot = abs(za2 - min(za, zb)) < 0.005 and za2 > 0.30
                is_true_top = abs(zb2 - max(za, zb)) < 0.005
                if axis == 'V':
                    B.box('IntWall', 'PKP_Plaster', r0, r1, oa2 + 0.008, oa2 + rt, zl_r, zh_r)
                    B.box('IntWall', 'PKP_Plaster', r0, r1, ob2 - rt, ob2 - 0.008, zl_r, zh_r)
                    if is_true_top:
                        B.box('IntWall', 'PKP_Plaster', r0, r1, oa2 + rt + 0.002, ob2 - rt - 0.002, zh_r - 0.016, zh_r)
                    if is_true_bot:
                        B.box('IntWall', 'PKP_Plaster', r0, r1, oa2 + rt + 0.002, ob2 - rt - 0.002, zl_r, zl_r + 0.016)
                else:
                    B.box('IntWall', 'PKP_Plaster', oa2 + 0.008, oa2 + rt, r0, r1, zl_r, zh_r)
                    B.box('IntWall', 'PKP_Plaster', ob2 - rt, ob2 - 0.008, r0, r1, zl_r, zh_r)
                    if is_true_top:
                        B.box('IntWall', 'PKP_Plaster', oa2 + rt + 0.002, ob2 - rt - 0.002, r0, r1, zh_r - 0.016, zh_r)
                    if is_true_bot:
                        B.box('IntWall', 'PKP_Plaster', oa2 + rt + 0.002, ob2 - rt - 0.002, r0, r1, zl_r, zl_r + 0.016)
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


def add_punched_gable_wall(B, axis, outer_coord, s_center, half_base, z_eave, z_ridge, thickness, outward_sign,
                           openings, group='ExtWall', mat='PKP_AshlarStone'):
    """Smooth angled triangular ashlar gable wall punched cleanly for attic windows — ZERO stair-step sawtooths!"""
    c_in = outer_coord - outward_sign * (thickness - 0.068)
    c0, c1 = min(outer_coord, c_in), max(outer_coord, c_in)

    def hw_at(z):
        f = max(0.0, min(1.0, (z - z_eave) / (z_ridge - z_eave)))
        return max(0.02, half_base * (1.0 - f))

    def emit_trapezoid(s_bl, s_br, s_tl, s_tr, za, zb):
        if zb - za < 0.01 or (s_br - s_bl < 0.01 and s_tr - s_tl < 0.01):
            return
        b = B.get(group, mat)
        if axis == 'V':
            # (c0, s, z) -> (c1, s, z) prism
            f0 = [uvz_to_world(c0, s_bl, za), uvz_to_world(c0, s_br, za),
                  uvz_to_world(c0, s_tr, zb), uvz_to_world(c0, s_tl, zb)]
            f1 = [uvz_to_world(c1, s_bl, za), uvz_to_world(c1, s_br, za),
                  uvz_to_world(c1, s_tr, zb), uvz_to_world(c1, s_tl, zb)]
            b.add_quad(f0[1], f0[0], f0[3], f0[2])  # -U outward face
            b.add_quad(f1[0], f1[1], f1[2], f1[3])  # +U inner face
            b.add_quad(f0[0], f0[1], f1[1], f1[0])  # bottom
            b.add_quad(f0[2], f0[3], f1[3], f1[2])  # top
            b.add_quad(f0[3], f0[0], f1[0], f1[3])  # left sloped edge
            b.add_quad(f0[1], f0[2], f1[2], f1[1])  # right sloped edge
        else:
            f0 = [uvz_to_world(s_bl, c0, za), uvz_to_world(s_br, c0, za),
                  uvz_to_world(s_tr, c0, zb), uvz_to_world(s_tl, c0, zb)]
            f1 = [uvz_to_world(s_bl, c1, za), uvz_to_world(s_br, c1, za),
                  uvz_to_world(s_tr, c1, zb), uvz_to_world(s_tl, c1, zb)]
            b.add_quad(f0[0], f0[1], f0[2], f0[3])  # -V outward face
            b.add_quad(f1[1], f1[0], f1[3], f1[2])  # +V inner face
            b.add_quad(f0[1], f0[0], f1[0], f1[1])  # bottom
            b.add_quad(f0[3], f0[2], f1[2], f1[3])  # top
            b.add_quad(f0[0], f0[3], f1[3], f1[0])  # left sloped edge
            b.add_quad(f0[2], f0[1], f1[1], f1[2])  # right sloped edge

    z_top = z_ridge - 0.08
    zs = {round(z_eave, 4), round(z_top, 4)}
    valid = []
    for oa, ob, za, zb in openings:
        valid.append((min(oa, ob), max(oa, ob), max(z_eave, min(za, zb)), min(z_top, max(za, zb))))
        zs.add(round(valid[-1][2], 4))
        zs.add(round(valid[-1][3], 4))
    z_sorted = sorted(zs)
    for i in range(len(z_sorted) - 1):
        za, zb = z_sorted[i], z_sorted[i + 1]
        zmid = 0.5 * (za + zb)
        lb, rb = s_center - hw_at(za), s_center + hw_at(za)
        lt, rt = s_center - hw_at(zb), s_center + hw_at(zb)
        spans = sorted((oa, ob) for oa, ob, oza, ozb in valid if oza < zmid < ozb)
        if not spans:
            emit_trapezoid(lb, rb, lt, rt, za, zb)
        else:
            # Left sloped cheek
            emit_trapezoid(lb, spans[0][0], lt, spans[0][0], za, zb)
            # Middle piers between multiple openings (e.g. twin South Cross-Gable windows!)
            for k in range(len(spans) - 1):
                emit_trapezoid(spans[k][1], spans[k + 1][0], spans[k][1], spans[k + 1][0], za, zb)
            # Right sloped cheek
            emit_trapezoid(spans[-1][1], rb, spans[-1][1], rt, za, zb)


def add_gothic_diamond_window(B, outer_u, vc, za, zb, ops_list):
    """Genuine pointed-arch Gothic masonry lancet window w/ arched dark-bronze frame & uniform dark leaded diamond grille (V2!)."""
    w = 0.66
    sa, sb = vc - w / 2.0, vc + w / 2.0
    ops_list.append((sa, sb, za, zb))
    c_fr = outer_u + 0.14
    z_arch = zb - 0.30
    hw = w / 2.0

    def z_lancet(v):
        t = max(0.0, min(1.0, 1.0 - abs(v - vc) / hw))
        return z_arch + (zb - z_arch) * math.sin(math.pi * 0.5 * t)

    # Cut Indiana limestone sill
    B.box('ExtTrim', 'PKP_LimestoneTrim', outer_u - 0.055, outer_u + 0.12, sa - 0.05, sb + 0.05, za - 0.12, za - 0.014)
    # 1. SOLID ASHLAR STONE POINTED-ARCH SPANDREL WEDGES (fills upper corners so masonry opening is a true Gothic pointed arch!)
    st_b = B.get('ExtWall', 'PKP_AshlarStone')
    pl_b = B.get('IntWall', 'PKP_Plaster')
    n_sp = 6
    for side in (-1, 1):
        vs_sp = np.linspace(vc, vc + side * hw, n_sp + 1)
        for i in range(n_sp):
            va, vb = min(vs_sp[i], vs_sp[i + 1]), max(vs_sp[i], vs_sp[i + 1])
            z_lo_a, z_lo_b = z_lancet(va), z_lancet(vb)
            for bkt, u0_w, u1_w in [(st_b, outer_u, outer_u + WALL_T - 0.068), (pl_b, outer_u + WALL_T - 0.052, outer_u + WALL_T)]:
                f0 = [uvz_to_world(u0_w, va, z_lo_a), uvz_to_world(u0_w, vb, z_lo_b),
                      uvz_to_world(u0_w, vb, zb), uvz_to_world(u0_w, va, zb)]
                f1 = [uvz_to_world(u1_w, va, z_lo_a), uvz_to_world(u1_w, vb, z_lo_b),
                      uvz_to_world(u1_w, vb, zb), uvz_to_world(u1_w, va, zb)]
                bkt.add_quad(f0[1], f0[0], f0[3], f0[2])
                bkt.add_quad(f1[0], f1[1], f1[2], f1[3])
                bkt.add_quad(f0[0], f0[1], f1[1], f1[0])
                bkt.add_quad(f0[2], f0[3], f1[3], f1[2])
    # 2. Continuous Dark-Bronze Pointed Gothic Arch Frame (strictly 14mm inset from stone arch curve!)
    B.box('ExtTrim', 'PKP_DarkTrim', c_fr - 0.046, c_fr + 0.046, sa + 0.014, sa + 0.068, za + 0.014, z_arch)
    B.box('ExtTrim', 'PKP_DarkTrim', c_fr - 0.046, c_fr + 0.046, sb - 0.068, sb - 0.014, za + 0.014, z_arch)
    B.box('ExtTrim', 'PKP_DarkTrim', c_fr - 0.046, c_fr + 0.046, sa + 0.072, sb - 0.072, za + 0.014, za + 0.068)
    for side in (-1, 1):
        vs_ar = np.linspace(vc + side * (hw - 0.036), vc, 7)
        for i in range(6):
            p0 = (c_fr, vs_ar[i], z_lancet(vs_ar[i]) - 0.032)
            p1 = (c_fr, vs_ar[i + 1], z_lancet(vs_ar[i + 1]) - 0.032)
            B.rod('ExtTrim', 'PKP_DarkTrim', p0, p1, 0.036, 0.036, segs=8)
    # 3. Uniform Dark Leaded Glass + Crisp Dark-Bronze Diamond Latticework (both left & right read uniformly dark!)
    B.box('ExtTrim', 'PKP_LeadedGlass', c_fr + 0.016, c_fr + 0.026, sa + 0.072, sb - 0.072, za + 0.072, z_arch + 0.06)
    for z_step in np.linspace(za + 0.14, z_arch - 0.12, 5):
        B.rod('ExtTrim', 'PKP_DarkTrim', (c_fr - 0.006, sa + 0.078, z_step), (c_fr - 0.006, sb - 0.078, z_step + 0.28), 0.012, 0.012, segs=6)
        B.rod('ExtTrim', 'PKP_DarkTrim', (c_fr - 0.006, sb - 0.078, z_step), (c_fr - 0.006, sa + 0.078, z_step + 0.28), 0.012, 0.012, segs=6)
    B.rod('ExtTrim', 'PKP_DarkTrim', (c_fr - 0.006, vc, za + 0.075), (c_fr - 0.006, vc, zb - 0.075), 0.011, 0.011, segs=6)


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
    # Corner & front vertical mullions (rear jamb mullions shifted cleanly 10mm outside U=0.00 & clear of stone opening!)
    for mu, mv in [(u_proj, v_f0), (u_proj, v_f1), (u_proj, vc - 0.42), (u_proj, vc + 0.42), (-0.065, v_lo + 0.055), (-0.065, v_hi - 0.055)]:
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


def add_barrel_dormer(B, vc, u_front=-0.04, u_back=3.52, z_base=7.372, z_eave=8.68, z_crown=9.12):
    """Photo-matched segmental limestone-faced barrel-topped West roof dormer (exact V2 proportions & stone surround!)."""
    hw = 0.80
    v0, v1 = vc - hw, vc + hw
    # Cut Indiana Limestone Front Cheek Surround + Lower Sill Apron (matches V2 solid stone dormer face!)
    w_pad = 0.17
    z_win0 = z_base + 0.18
    z_win1 = z_eave - 0.10
    # Lower limestone apron below window
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_front - 0.02, u_front + 0.16, v0, v1, z_base + 0.008, z_win0 - 0.010)
    # Left & Right limestone front pilasters
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_front - 0.02, u_front + 0.16, v0, v0 + w_pad, z_win0, z_eave)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_front - 0.02, u_front + 0.16, v1 - w_pad, v1, z_win0, z_eave)
    # Tapered dark-trim exterior dormer side cheeks dipping cleanly into West roof slope (ZERO white triangle under cheeks!)
    B.sloped_u('ExtTrim', 'PKP_DarkTrim', u_front + 0.168, 2.92, v0, v0 + 0.055, 6.82, z_eave, z_eave - 0.08, z_eave)
    B.sloped_u('ExtTrim', 'PKP_DarkTrim', u_front + 0.168, 2.92, v1 - 0.055, v1, 6.82, z_eave, z_eave - 0.08, z_eave)
    # Compact landscape 2-pane dark-espresso dormer window recessed cleanly inside stone surround!
    wa, wb = v0 + w_pad + 0.012, v1 - w_pad - 0.012
    B.box('ExtTrim', 'PKP_DarkTrim', u_front + 0.03, u_front + 0.12, wa, wa + 0.055, z_win0 + 0.008, z_win1)
    B.box('ExtTrim', 'PKP_DarkTrim', u_front + 0.03, u_front + 0.12, wb - 0.055, wb, z_win0 + 0.008, z_win1)
    B.box('ExtTrim', 'PKP_DarkTrim', u_front + 0.03, u_front + 0.12, wa + 0.060, wb - 0.060, z_win0 + 0.008, z_win0 + 0.062)
    B.box('ExtTrim', 'PKP_DarkTrim', u_front + 0.03, u_front + 0.12, wa + 0.060, wb - 0.060, z_win1 - 0.055, z_win1)
    B.box('ExtTrim', 'PKP_DarkTrim', u_front + 0.03, u_front + 0.12, vc - 0.024, vc + 0.024, z_win0 + 0.066, z_win1 - 0.059)
    B.box('ExtTrim', 'PKP_Glass', u_front + 0.072, u_front + 0.082, wa + 0.062, wb - 0.062, z_win0 + 0.068, z_win1 - 0.062)
    # Welded smooth 14-segment curved barrel roof shell trimmed along EXACT West roof saddle intersection + dark drip-edge rim + 100% sealed interior white plaster vault!
    segs = 14
    vs = np.linspace(v0 - 0.04, v1 + 0.04, segs + 1)
    zs = [z_eave + (z_crown - z_eave) * math.cos(math.pi * 0.5 * (v - vc) / (hw + 0.04)) for v in vs]
    vs_in = np.linspace(vc - 0.652, vc + 0.652, segs + 1)
    zs_in = [z_eave + (z_crown - z_eave) * math.cos(math.pi * 0.5 * (v - vc) / (hw + 0.04)) - 0.10 for v in vs_in]
    sh = B.get('ExtRoof', 'PKP_RoofShingle')
    pl = B.get('IntWall', 'PKP_Plaster')
    st = B.get('ExtTrim', 'PKP_LimestoneTrim')
    # Exact West main roof intersection curve: z_west_roof(u) = (Z_EAVE-0.05) + ((u+0.36)/5.81)*(Z_RIDGE-(Z_EAVE-0.05))
    z_wr0 = Z_EAVE - 0.05
    dz_wr = Z_RIDGE - z_wr0
    u_hits = [-0.36 + ((z - z_wr0) / dz_wr) * 5.81 for z in zs]
    # Welded outer barrel shingle strip stopping cleanly 5cm inside West roof slab (NEVER pokes into L3 ceiling!)
    pf = [uvz_to_world(u_front - 0.04, vs[i], zs[i]) for i in range(segs + 1)]
    pb = [uvz_to_world(u_hits[i] + 0.05, vs[i], zs[i]) for i in range(segs + 1)]
    o_pf = len(sh.verts); sh.verts.extend(pf)
    o_pb = len(sh.verts); sh.verts.extend(pb)
    # Matching West main roof shingle saddle-fill strips directly behind the barrel curve up to u_dm_back=3.80 (thick=0.06 strictly above vault!)
    u_dm_join = 3.82
    z_dm_join = z_wr0 + ((u_dm_join + 0.36) / 5.81) * dz_wr
    for i in range(segs):
        u_a = min(u_hits[i], u_dm_join - 0.01)
        u_b = min(u_hits[i + 1], u_dm_join - 0.01)
        z_a = z_wr0 + ((u_a + 0.36) / 5.81) * dz_wr
        z_b = z_wr0 + ((u_b + 0.36) / 5.81) * dz_wr
        B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
            (u_a, vs[i], z_a), (u_dm_join, vs[i], z_dm_join),
            (u_dm_join, vs[i + 1], z_dm_join), (u_b, vs[i + 1], z_b)
        ], thick=0.06)
    # Exact interior sloped bedroom ceiling intersection: Z_sloped(u) = 7.86 + (Z_CEIL_L3 - 7.86) * (u - 2.15) / (4.12 - 2.15)
    slope_int = (Z_CEIL_L3 - 7.86) / (4.12 - 2.15)
    u_ints = [2.15 + (z - 7.86) / slope_int for z in zs_in]
    # Welded interior curved white plaster barrel-vault ceiling + seamless curved rear sloped ceiling bridge!
    qf = [uvz_to_world(u_front + 0.14, vs_in[i], zs_in[i]) for i in range(segs + 1)]
    qb = [uvz_to_world(u_ints[i], vs_in[i], zs_in[i]) for i in range(segs + 1)]
    qr = [uvz_to_world(4.12, vs_in[i], Z_CEIL_L3) for i in range(segs + 1)]
    o_qf = len(pl.verts); pl.verts.extend(qf)
    o_qb = len(pl.verts); pl.verts.extend(qb)
    o_qr = len(pl.verts); pl.verts.extend(qr)
    for i in range(segs):
        sh.faces.append((o_pf + i, o_pb + i, o_pb + i + 1, o_pf + i + 1))
        sh.smooth_flags.append(True)
        pl.faces.append((o_qf + i + 1, o_qb + i + 1, o_qb + i, o_qf + i))
        pl.smooth_flags.append(True)
        pl.faces.append((o_qb + i + 1, o_qr + i + 1, o_qr + i, o_qb + i))
        pl.smooth_flags.append(False)
        # Smooth interior white plaster lunette arch above the dormer window!
        ia0 = uvz_to_world(u_front + 0.14, vs_in[i], z_win1 - 0.010)
        ia1 = uvz_to_world(u_front + 0.14, vs_in[i + 1], z_win1 - 0.010)
        ib0 = uvz_to_world(u_front + 0.14, vs_in[i], zs_in[i] + 0.010)
        ib1 = uvz_to_world(u_front + 0.14, vs_in[i + 1], zs_in[i + 1] + 0.010)
        pl.add_quad(ia0, ia1, ib1, ib0)
        # Cut Indiana limestone segmental lunette front face matching V2!
        a0 = uvz_to_world(u_front - 0.02, vs[i], z_win1 + 0.010)
        a1 = uvz_to_world(u_front - 0.02, vs[i + 1], z_win1 + 0.010)
        b0 = uvz_to_world(u_front - 0.02, vs[i], zs[i] - 0.015)
        b1 = uvz_to_world(u_front - 0.02, vs[i + 1], zs[i + 1] - 0.015)
        st.add_quad(a1, a0, b0, b1)
        # Crisp curved dark-bronze drip-edge fascia rim crowning the front barrel arch (exact V2 detail!)
        B.rod('ExtTrim', 'PKP_DarkTrim', (u_front - 0.045, vs[i], zs[i] + 0.022), (u_front - 0.045, vs[i + 1], zs[i + 1] + 0.022), 0.026, 0.026, segs=8)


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
    z_imp = 2.42  # Segmental Tudor arch springline (matching V2 wider gentler 3-centered arches!)
    z_belt = 3.26  # Continuous horizontal pale limestone belt ledge above arches!
    # Stone entry porch floor slab & low granite front step (10mm inset from flanking main ashlar walls!)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.05, 1.44, v0 + 0.012, v1 - 0.012, 0.000, Z_L1)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.55, u_proj - 0.06, 10.45, 12.65, 0.000, 0.09)
    # 4 Smooth Dressed Indiana Limestone Piers + Solid Continuous Spandrels (exact V2 unified pale stone arcade!)
    for pa, pb in piers:
        B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.025, u_inner - 0.008, pa + 0.006, pb - 0.006, Z_L1 + 0.006, 0.36)
        B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj, u_inner - 0.008, pa + 0.010, pb - 0.010, 0.364, z_imp - 0.096)
        B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.025, u_inner - 0.008, pa - 0.015, pb + 0.015, z_imp - 0.092, z_imp)
        # Solid continuous limestone spandrel above each pier connecting seamlessly to the 3 arches & belt course!
        B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj, u_inner, pa, pb, z_imp + 0.002, z_belt)
    # Side return ashlar cheeks closing porch sides behind the front stone piers (U=0.010..1.44, strictly disjoint!)
    B.box('ExtWall', 'PKP_AshlarStone', 0.010, 1.44, v0 + 0.022, v0 + 0.34, Z_L1 + 0.012, z_belt - 0.01)
    B.box('ExtWall', 'PKP_AshlarStone', 0.010, 1.44, v1 - 0.34, v1 - 0.022, Z_L1 + 0.012, z_belt - 0.01)
    # 3 Smooth 16-Segment Flattened Tudor Segmental Stone Archivolts + Spandrel Masonry (exact V2 curve!)
    st = B.get('ExtTrim', 'PKP_LimestoneTrim')
    segs = 16
    for aa, ab in arch_spans:
        am = 0.5 * (aa + ab)
        rad = 0.5 * (ab - aa)
        rise = 0.44  # Gently flattened segmental Tudor arch rise matching V2!
        for i in range(segs):
            th0 = math.pi - math.pi * i / segs
            th1 = math.pi - math.pi * (i + 1) / segs
            vy0, vz0 = am + rad * math.cos(th0), z_imp + rise * math.sin(th0)
            vy1, vz1 = am + rad * math.cos(th1), z_imp + rise * math.sin(th1)
            p0 = uvz_to_world(u_proj, vy0, vz0); p1 = uvz_to_world(u_proj, vy1, vz1)
            p2 = uvz_to_world(u_proj, vy1, z_belt); p3 = uvz_to_world(u_proj, vy0, z_belt)
            q0 = uvz_to_world(u_inner, vy0, vz0); q1 = uvz_to_world(u_inner, vy1, vz1)
            q2 = uvz_to_world(u_inner, vy1, z_belt); q3 = uvz_to_world(u_inner, vy0, z_belt)
            st.add_quad(p1, p0, p3, p2)
            st.add_quad(q0, q1, q2, q3)
            st.add_quad(p0, p1, q1, q0, smooth=True)
    # Continuous horizontal pale limestone belt course ledge above the 3 arches (Z=3.265..3.46)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.12, u_inner + 0.02, v0 - 0.08, v1 + 0.08, z_belt + 0.005, 3.46)
    # Recessed Porch Ceiling Soffit (strictly behind limestone arches U=0.012..1.44!) + Dark Wood Porch Benches!
    B.box('ExtTrim', 'PKP_CeilingWhite', u_inner + 0.012, 1.44, v0 + 0.35, v1 - 0.35, 3.16, 3.21)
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
    # Dark paneled oak main entrance door w/ brass handle, brass kickplate & authentic gold Greek letters Π Κ Φ!
    B.box('ExtTrim', 'PKP_DarkWood', 1.54, 1.66, 10.98, 12.12, Z_L1 + 0.012, 2.49)
    B.box('ExtTrim', 'PKP_BrassGold', 1.515, 1.530, 11.04, 12.06, Z_L1 + 0.04, Z_L1 + 0.24)
    B.cyl('ExtTrim', 'PKP_BrassGold', 1.505, 11.12, 1.05, 1.18, 0.025, segs=12)
    B.add_greek_pkp('ExtTrim', 'PKP_BrassGold', 1.532, 11.55, 1.65, h=0.20, depth=0.014)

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
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.075, u_proj - 0.008, 11.10, 12.00, 4.78, 5.84)
    B.box('ExtTrim', 'PKP_AshlarStone', u_proj - 0.100, u_proj - 0.082, 11.20, 11.90, 4.88, 5.74)
    # Sculpted 5-sided carved Indiana limestone Tudor heraldic shield + scroll motto ribbon + antique emblem
    sh_b = B.get('ExtTrim', 'PKP_LimestoneTrim')
    sh_pts = [
        (11.30, 5.62), (11.80, 5.62), (11.80, 5.26), (11.55, 5.04), (11.30, 5.26)
    ]
    u_sh0, u_sh1 = u_proj - 0.142, u_proj - 0.106
    sh_front = [uvz_to_world(u_sh0, vp, zp) for vp, zp in sh_pts]
    sh_back = [uvz_to_world(u_sh1, vp, zp) for vp, zp in sh_pts]
    sh_b.add_poly(list(reversed(sh_front)))
    sh_b.add_poly(sh_back)
    for k in range(len(sh_pts)):
        kn = (k + 1) % len(sh_pts)
        sh_b.add_quad(sh_front[k], sh_front[kn], sh_back[kn], sh_back[k])
    # Carved limestone scroll ribbon below shield + sculpted cross/star relief on shield face
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.132, u_proj - 0.106, 11.26, 11.84, 4.92, 5.02)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.160, u_proj - 0.146, 11.36, 11.74, 5.34, 5.42)
    B.box('ExtTrim', 'PKP_LimestoneTrim', u_proj - 0.160, u_proj - 0.146, 11.51, 11.59, 5.14, 5.56)
    B.cyl('ExtTrim', 'PKP_BrassGold', u_proj - 0.172, 11.55, 5.348, 5.412, 0.048, segs=12)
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
    add_punched_wall(B, 'V', U_WEST, V_SOUTH, 8.35, 0.00, Z_EAVE, WALL_T, -1, west_s_ops, plaster_inset_hi=0.014)

    west_n_ops = []
    add_projecting_bay_window(B, 19.78, west_n_ops)
    add_gothic_diamond_window(B, U_WEST, 15.60, 0.96, 2.42, west_n_ops)
    add_tudor_window(B, 'V', U_WEST, -1, 14.98, 16.22, 4.42, 6.08, west_n_ops, panes=2)
    add_tudor_window(B, 'V', U_WEST, -1, 17.75, 19.15, 4.42, 6.08, west_n_ops, panes=2)
    add_tudor_window(B, 'V', U_WEST, -1, 20.45, 21.85, 4.42, 6.08, west_n_ops, panes=2)
    add_punched_wall(B, 'V', U_WEST, 14.75, V_NORTH, 0.00, Z_EAVE, WALL_T, -1, west_n_ops, plaster_inset_lo=0.014)

    # Central Raised 3-Arch Stone Entry Porch & Heraldic Crest Block (V=8.35..14.75)
    add_three_arch_entry_porch(B, u_proj=-0.52)

    # 1. WEST GRANT STREET FRONT FACADE + SOUTH/NORTH FLANKS (watertight solid stone corners, 0 diff-mat overlap!)
    # Smooth Angled Triangular Stone Front Gables (South V=0.00..6.65 & North V=16.45..23.103) — ZERO sawtooth steps!
    for vg0, vg1, vgc in [(V_SOUTH, 6.65, 3.325), (16.45, V_NORTH, 19.775)]:
        g_ops = []
        add_tudor_window(B, 'V', U_WEST, -1, vgc - 0.72, vgc + 0.72, 7.32, 8.38, g_ops, panes=2)
        add_punched_gable_wall(B, 'V', U_WEST, vgc, 3.24, Z_EAVE, Z_RIDGE - 0.14, WALL_T, -1, g_ops)

    # =========================================================================
    # 2. SOUTH & NORTH FLANK WALLS + CROSS-GABLES (V4: recruitment_wide_view_2023.jpg & A1!)
    # =========================================================================
    # South Main Wall (V = 0.00, U = 0.00 .. 10.755 — starts at U_WEST+0.352 to seal SW stone corner watertight!)
    south_ops = []
    add_tudor_window(B, 'U', V_SOUTH, -1, 1.55, 3.15, 0.96, 2.58, south_ops, panes=2, horizontal_bar=True)
    add_tudor_window(B, 'U', V_SOUTH, -1, 1.55, 3.15, 4.42, 6.08, south_ops, panes=2)
    add_tudor_window(B, 'U', V_SOUTH, -1, 6.20, 8.75, 0.96, 2.58, south_ops, panes=3, horizontal_bar=True)
    add_tudor_window(B, 'U', V_SOUTH, -1, 6.20, 8.75, 4.42, 6.08, south_ops, panes=2)
    add_punched_wall(B, 'U', V_SOUTH, U_WEST + 0.352, U_STEP, 0.00, Z_EAVE, WALL_T, -1, south_ops)
    # South Cross-Gable (U = 4.20 .. 10.755, peak U = 7.48, Z_CG_RIDGE = 9.90) w/ TWIN TALL ATTIC WINDOWS (exact V4!)
    Z_CG_RIDGE = 9.90
    sg_ops = []
    add_tudor_window(B, 'U', V_SOUTH, -1, 6.45, 7.28, 7.22, 8.40, sg_ops, panes=1, horizontal_bar=True)
    add_tudor_window(B, 'U', V_SOUTH, -1, 7.68, 8.51, 7.22, 8.40, sg_ops, panes=1, horizontal_bar=True)
    add_punched_gable_wall(B, 'U', V_SOUTH, 7.48, 3.16, Z_EAVE, Z_CG_RIDGE - 0.14, WALL_T, -1, sg_ops)

    # North Main Wall (V = 23.103, U = 0.00 .. 10.755 — starts at U_WEST+0.352 to seal NW stone corner watertight!)
    north_ops = []
    add_tudor_window(B, 'U', V_NORTH, +1, 1.55, 3.15, 0.96, 2.58, north_ops, panes=2, horizontal_bar=True)
    add_tudor_window(B, 'U', V_NORTH, +1, 1.55, 3.15, 4.42, 6.08, north_ops, panes=2)
    add_tudor_window(B, 'U', V_NORTH, +1, 6.20, 8.75, 0.96, 2.58, north_ops, panes=3, horizontal_bar=True)
    add_tudor_window(B, 'U', V_NORTH, +1, 6.20, 8.75, 4.42, 6.08, north_ops, panes=2)
    add_punched_wall(B, 'U', V_NORTH, U_WEST + 0.352, U_STEP, 0.00, Z_EAVE, WALL_T, +1, north_ops)
    ng_ops = []
    add_tudor_window(B, 'U', V_NORTH, +1, 6.72, 8.24, 7.26, 8.40, ng_ops, panes=2)
    add_punched_gable_wall(B, 'U', V_NORTH, 7.48, 3.16, Z_EAVE, Z_CG_RIDGE - 0.14, WALL_T, +1, ng_ops)

    # =========================================================================
    # 3. STEPPED EAST RESIDENTIAL WING (U = 10.755 .. 16.300, V = 3.124 .. 19.990, Z = 0..9.80 m!)
    # Matches exact 9-vertex GIS FID 799 stepped corners (v00-v01-v02 & v03-v04-v05) & Esri aerial!
    # =========================================================================
    add_punched_wall(B, 'V', U_STEP, V_SOUTH + 0.354, V_STEP_S + 0.08, 0.00, Z_EAVE - 0.02, WALL_T, +1, [], plaster_inset_hi=0.45)
    add_punched_wall(B, 'V', U_STEP, V_STEP_N - 0.08, V_NORTH - 0.354, 0.00, Z_EAVE - 0.02, WALL_T, +1, [], plaster_inset_lo=0.45)
    # South flank of East Wing (V = 3.124, U = 10.755 .. 16.300)
    es_ops = []
    for z_lo, z_hi in [(0.96, 2.58), (4.42, 6.08), (7.28, 8.76)]:
        add_tudor_window(B, 'U', V_STEP_S, -1, 12.20, 14.80, z_lo, z_hi, es_ops, panes=2)
    add_punched_wall(B, 'U', V_STEP_S, U_STEP + 0.010, U_EAST, 0.00, Z_FLAT_PARAPET - 0.14, WALL_T, -1, es_ops, plaster_inset_lo=0.0)
    # North flank of East Wing (V = 19.990, U = 10.755 .. 16.300)
    en_ops = []
    for z_lo, z_hi in [(0.96, 2.58), (4.42, 6.08), (7.28, 8.76)]:
        add_tudor_window(B, 'U', V_STEP_N, +1, 12.20, 14.80, z_lo, z_hi, en_ops, panes=2)
    add_punched_wall(B, 'U', V_STEP_N, U_STEP + 0.010, U_EAST, 0.00, Z_FLAT_PARAPET - 0.14, WALL_T, +1, en_ops, plaster_inset_lo=0.0)
    # Smooth interior white plaster corner returns sealing the U=10.34..10.76 step pocket inside Rec Room, Kitchen & East Suites!
    for z_fl, z_cl in [(Z_L1, Z_CEIL_L1), (Z_L2, Z_CEIL_L2), (Z_L3, Z_CEIL_L3)]:
        B.box('IntWall', 'PKP_Plaster', 10.42, 10.76, V_STEP_S + 0.368, V_STEP_S + 0.420, z_fl + 0.012, z_cl - 0.024)
        B.box('IntWall', 'PKP_Plaster', 10.42, 10.76, V_STEP_N - 0.420, V_STEP_N - 0.368, z_fl + 0.012, z_cl - 0.024)
    # East Rear Alley Facade (U = 16.300, V = 3.124 .. 19.990 — starts/ends at +0.352/-0.352 to seal SE/NE corners watertight!)
    east_ops = [(11.05, 12.35, Z_L1, 2.48)]  # Rear alley entry double/service door
    for vc in (5.60, 8.80, 14.30, 17.50):
        add_tudor_window(B, 'V', U_EAST, +1, vc - 0.85, vc + 0.85, 0.96, 2.58, east_ops, panes=2)
        add_tudor_window(B, 'V', U_EAST, +1, vc - 0.85, vc + 0.85, 4.42, 6.08, east_ops, panes=2)
        add_tudor_window(B, 'V', U_EAST, +1, vc - 0.85, vc + 0.85, 7.28, 8.76, east_ops, panes=2)
    # Center 2F/3F bathroom frosted/high windows above rear door
    add_tudor_window(B, 'V', U_EAST, +1, 10.95, 12.45, 4.85, 6.05, east_ops, panes=2)
    add_tudor_window(B, 'V', U_EAST, +1, 10.95, 12.45, 7.62, 8.72, east_ops, panes=2)
    add_punched_wall(B, 'V', U_EAST, V_STEP_S + 0.352, V_STEP_N - 0.352, 0.00, Z_FLAT_PARAPET - 0.14, WALL_T, +1, east_ops, plaster_inset_lo=0.06, plaster_inset_hi=0.06)
    # Rear Alley Entry Door w/ Dark-Bronze Frame (strictly 20mm clear of 11.05..12.35 plaster jambs!), Upper Vision Glass & Canopy!
    B.box('ExtTrim', 'PKP_DarkTrim', U_EAST - 0.22, U_EAST - 0.06, 11.07, 11.14, Z_L1 + 0.012, 2.45)
    B.box('ExtTrim', 'PKP_DarkTrim', U_EAST - 0.22, U_EAST - 0.06, 12.26, 12.33, Z_L1 + 0.012, 2.45)
    B.box('ExtTrim', 'PKP_DarkTrim', U_EAST - 0.22, U_EAST - 0.06, 11.145, 12.255, 2.38, 2.45)
    # Paneled oak rear door leaf punched cleanly for upper vision glass lite (Z = 1.48..2.22, 8mm clear of frame!)
    B.box('ExtTrim', 'PKP_DarkWood', U_EAST - 0.20, U_EAST - 0.11, 11.148, 12.252, Z_L1 + 0.012, 1.48)
    B.box('ExtTrim', 'PKP_DarkWood', U_EAST - 0.20, U_EAST - 0.11, 11.148, 12.252, 2.22, 2.374)
    B.box('ExtTrim', 'PKP_DarkWood', U_EAST - 0.20, U_EAST - 0.11, 11.148, 11.34, 1.485, 2.215)
    B.box('ExtTrim', 'PKP_DarkWood', U_EAST - 0.20, U_EAST - 0.11, 12.06, 12.252, 1.485, 2.215)
    B.box('ExtTrim', 'PKP_Glass', U_EAST - 0.16, U_EAST - 0.15, 11.348, 12.052, 1.490, 2.210)
    B.box('ExtTrim', 'PKP_BrassGold', U_EAST - 0.105, U_EAST - 0.092, 11.20, 12.20, Z_L1 + 0.04, Z_L1 + 0.22)
    B.rod('ExtTrim', 'PKP_BrassGold', (U_EAST - 0.06, 11.26, 1.08), (U_EAST - 0.06, 11.26, 1.32), 0.016, 0.016, segs=8)
    # Warm exterior bronze sconce lantern flanking rear alley exit + limestone stoop + canopy
    B.box('ExtTrim', 'PKP_DarkBronze', U_EAST + 0.01, U_EAST + 0.14, 12.50, 12.64, 1.88, 2.20)
    B.box('ExtTrim', 'PKP_WarmGlow', U_EAST + 0.145, U_EAST + 0.20, 12.52, 12.62, 1.94, 2.14)
    B.box('ExtTrim', 'PKP_LimestoneTrim', U_EAST + 0.01, U_EAST + 1.10, 10.85, 12.55, 0.000, Z_L1)
    B.box('ExtTrim', 'PKP_DarkTrim', U_EAST + 0.01, U_EAST + 1.15, 10.75, 12.65, 2.56, 2.74)

    # South & North 3F Ashlar Roof-Junction Cheek Walls closing the triangular pocket between Cross-Gable roof & Flat EPDM Deck!
    B.box('ExtWall', 'PKP_AshlarStone', 8.56, U_STEP, V_STEP_S, V_STEP_S + 0.35, Z_EAVE, Z_FLAT_PARAPET - 0.14)
    B.box('ExtWall', 'PKP_AshlarStone', 8.56, U_STEP, V_STEP_N - 0.35, V_STEP_N, Z_EAVE, Z_FLAT_PARAPET - 0.14)
    # Continuous Pale Indiana Limestone Parapet Coping wrapping the stepped East flat-roof wing seamlessly!
    B.box('ExtTrim', 'PKP_LimestoneTrim', 8.56, U_EAST + 0.08, V_STEP_S - 0.08, V_STEP_S + 0.44, Z_FLAT_PARAPET - 0.13, Z_FLAT_PARAPET)
    B.box('ExtTrim', 'PKP_LimestoneTrim', 8.56, U_EAST + 0.08, V_STEP_N - 0.44, V_STEP_N + 0.08, Z_FLAT_PARAPET - 0.13, Z_FLAT_PARAPET)
    B.box('ExtTrim', 'PKP_LimestoneTrim', U_EAST - 0.44, U_EAST + 0.08, V_STEP_S + 0.45, V_STEP_N - 0.45, Z_FLAT_PARAPET - 0.13, Z_FLAT_PARAPET)

    # =========================================================================
    # 4. WATERTIGHT MITERED TUDOR SHINGLE ROOF + 3 BARREL DORMERS + FLAT EPDM REAR DECK!
    # Verified directly from A1 (esri_aerial_z19_330_n_grant.jpg), V2 & V4!
    # =========================================================================
    u_eave = -0.36
    u_ridge = 5.45
    def z_west_roof(u):
        return (Z_EAVE - 0.05) + ((u - u_eave) / (u_ridge - u_eave)) * (Z_RIDGE - (Z_EAVE - 0.05))
    # 4a. Central Main West Roof Slope (V = 6.65 .. 16.45) — PUNCHED CLEANLY around 3 Barrel Dormers (ZERO interior roof intrusion!)
    u_dm_back = 3.80
    z_dm_back = z_west_roof(u_dm_back)
    # Upper continuous slope above the 3 dormers (U = 3.44 .. 5.45)
    B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
        (u_dm_back, 6.65, z_dm_back), (u_ridge, 6.65, Z_RIDGE),
        (u_ridge, 16.45, Z_RIDGE), (u_dm_back, 16.45, z_dm_back)
    ], thick=0.22)
    # Lower slope strips overlapping cleanly 5cm underneath barrel dormer outer eave overhangs (ZERO white corner tabs!)
    for vs0, vs1 in [(6.65, 8.70), (10.20, 10.80), (12.30, 12.90), (14.40, 16.45)]:
        B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
            (u_eave, vs0, Z_EAVE - 0.05), (u_dm_back, vs0, z_dm_back),
            (u_dm_back, vs1, z_dm_back), (u_eave, vs1, Z_EAVE - 0.05)
        ], thick=0.22)
    # Dark espresso eave fascia & underside soffit framing the 2 transition bays (10mm clear of roof slab & stone wall!)
    B.box('ExtTrim', 'PKP_DarkTrim', u_eave + 0.012, -0.010, 6.662, 8.338, Z_EAVE - 0.24, Z_EAVE - 0.12)
    B.box('ExtTrim', 'PKP_DarkTrim', u_eave + 0.012, -0.010, 14.762, 16.438, Z_EAVE - 0.24, Z_EAVE - 0.12)

    # 4b. Twin Steep Front Gables (clean triangular West silhouettes matching V2/V3 — ZERO protruding cross-gable tips!)
    v_out_s, v_out_n = V_SOUTH - 0.24, V_NORTH + 0.24
    v_cg_pk_s = v_out_s + ((Z_CG_RIDGE - (Z_EAVE - 0.05)) / (Z_RIDGE - (Z_EAVE - 0.05))) * (3.325 - v_out_s)  # 2.835
    v_cg_pk_n = v_out_n - ((Z_CG_RIDGE - (Z_EAVE - 0.05)) / (Z_RIDGE - (Z_EAVE - 0.05))) * (v_out_n - 19.775)  # 20.266
    # South Front Gable: planar outer slope (Quad + exact coplanar Valley Tri) & planar inner slope
    B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
        (u_eave, v_out_s, Z_EAVE - 0.05), (4.20, v_out_s, Z_EAVE - 0.05),
        (u_ridge, 3.325, Z_RIDGE), (u_eave, 3.325, Z_RIDGE)
    ], thick=0.22)
    B.sloped_tri('ExtRoof', 'PKP_RoofShingle', [
        (4.20, v_out_s, Z_EAVE - 0.05), (7.48, v_cg_pk_s, Z_CG_RIDGE), (u_ridge, 3.325, Z_RIDGE)
    ], thick=0.22)
    B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
        (u_eave, 3.325, Z_RIDGE), (u_ridge, 3.325, Z_RIDGE),
        (u_ridge, 6.65, Z_RIDGE), (u_eave, 6.65, Z_EAVE - 0.05)
    ], thick=0.22)
    # North Front Gable: planar outer slope (Quad + exact coplanar Valley Tri) & planar inner slope
    B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
        (u_eave, 19.775, Z_RIDGE), (u_ridge, 19.775, Z_RIDGE),
        (4.20, v_out_n, Z_EAVE - 0.05), (u_eave, v_out_n, Z_EAVE - 0.05)
    ], thick=0.22)
    B.sloped_tri('ExtRoof', 'PKP_RoofShingle', [
        (u_ridge, 19.775, Z_RIDGE), (7.48, v_cg_pk_n, Z_CG_RIDGE), (4.20, v_out_n, Z_EAVE - 0.05)
    ], thick=0.22)
    B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
        (u_eave, 16.45, Z_EAVE - 0.05), (u_ridge, 16.45, Z_RIDGE),
        (u_ridge, 19.775, Z_RIDGE), (u_eave, 19.775, Z_RIDGE)
    ], thick=0.22)
    # Crisp mitered dark-espresso rake bargeboards & front-gable ridge caps strictly clear of roof planes!
    for v_out, v_in, v_pk in [(v_out_s, 6.65, 3.325), (v_out_n, 16.45, 19.775)]:
        B.rod('ExtTrim', 'PKP_DarkTrim', (u_eave - 0.035, v_out, Z_EAVE - 0.08), (u_eave - 0.035, v_pk, Z_RIDGE + 0.02), 0.085, 0.085, segs=8)
        B.rod('ExtTrim', 'PKP_DarkTrim', (u_eave - 0.035, v_in, Z_EAVE - 0.08), (u_eave - 0.035, v_pk, Z_RIDGE + 0.02), 0.085, 0.085, segs=8)
        B.rod('ExtRoof', 'PKP_DarkTrim', (u_eave + 0.02, v_pk, Z_RIDGE + 0.045), (u_ridge - 0.02, v_pk, Z_RIDGE + 0.045), 0.055, 0.055, segs=8)

    # 4c. South & North Cross-Gable Shingle Roofs (Z_CG_RIDGE = 9.90 — tucked cleanly behind Front Gables, 100% planar valleys!)
    # South Cross-Gable
    B.sloped_tri('ExtRoof', 'PKP_RoofShingle', [
        (4.20, v_out_s, Z_EAVE - 0.05), (7.48, v_out_s, Z_CG_RIDGE), (7.48, v_cg_pk_s, Z_CG_RIDGE)
    ], thick=0.22)
    B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
        (7.48, v_out_s, Z_CG_RIDGE), (10.95, v_out_s, Z_EAVE - 0.05),
        (10.95, V_STEP_S + 0.18, Z_EAVE - 0.05), (7.48, v_cg_pk_s, Z_CG_RIDGE)
    ], thick=0.22)
    # Planar South Rear Hip-Return Crickets sealing ridge (5.45,3.325,10.45) & (7.48,2.835,9.90) to East slope & flat roof!
    B.sloped_tri('ExtRoof', 'PKP_RoofShingle', [
        (u_ridge, 3.325, Z_RIDGE), (7.48, v_cg_pk_s, Z_CG_RIDGE), (8.55, 5.20, Z_FLAT_ROOF + 0.08)
    ], thick=0.22)
    B.sloped_tri('ExtRoof', 'PKP_RoofShingle', [
        (7.48, v_cg_pk_s, Z_CG_RIDGE), (8.55, V_STEP_S, Z_FLAT_ROOF + 0.08), (8.55, 5.20, Z_FLAT_ROOF + 0.08)
    ], thick=0.22)
    B.rod('ExtTrim', 'PKP_DarkTrim', (4.20, v_out_s, Z_EAVE - 0.08), (7.48, v_out_s, Z_CG_RIDGE + 0.01), 0.09, 0.09, segs=6)
    B.rod('ExtTrim', 'PKP_DarkTrim', (10.95, v_out_s, Z_EAVE - 0.08), (7.48, v_out_s, Z_CG_RIDGE + 0.01), 0.09, 0.09, segs=6)
    B.rod('ExtRoof', 'PKP_DarkTrim', (7.48, v_out_s + 0.015, Z_CG_RIDGE + 0.02), (7.48, v_cg_pk_s - 0.03, Z_CG_RIDGE + 0.02), 0.075, 0.075, segs=6)

    # North Cross-Gable
    B.sloped_tri('ExtRoof', 'PKP_RoofShingle', [
        (4.20, v_out_n, Z_EAVE - 0.05), (7.48, v_cg_pk_n, Z_CG_RIDGE), (7.48, v_out_n, Z_CG_RIDGE)
    ], thick=0.22)
    B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
        (7.48, v_cg_pk_n, Z_CG_RIDGE), (10.95, V_STEP_N - 0.18, Z_EAVE - 0.05),
        (10.95, v_out_n, Z_EAVE - 0.05), (7.48, v_out_n, Z_CG_RIDGE)
    ], thick=0.22)
    # Planar North Rear Hip-Return Crickets sealing ridge (5.45,19.775,10.45) & (7.48,20.266,9.90) to East slope & flat roof!
    B.sloped_tri('ExtRoof', 'PKP_RoofShingle', [
        (u_ridge, 19.775, Z_RIDGE), (8.55, 17.90, Z_FLAT_ROOF + 0.08), (7.48, v_cg_pk_n, Z_CG_RIDGE)
    ], thick=0.22)
    B.sloped_tri('ExtRoof', 'PKP_RoofShingle', [
        (7.48, v_cg_pk_n, Z_CG_RIDGE), (8.55, 17.90, Z_FLAT_ROOF + 0.08), (8.55, V_STEP_N, Z_FLAT_ROOF + 0.08)
    ], thick=0.22)
    B.rod('ExtTrim', 'PKP_DarkTrim', (4.20, v_out_n, Z_EAVE - 0.08), (7.48, v_out_n, Z_CG_RIDGE + 0.01), 0.09, 0.09, segs=6)
    B.rod('ExtTrim', 'PKP_DarkTrim', (10.95, v_out_n, Z_EAVE - 0.08), (7.48, v_out_n, Z_CG_RIDGE + 0.01), 0.09, 0.09, segs=6)
    B.rod('ExtRoof', 'PKP_DarkTrim', (7.48, v_cg_pk_n + 0.03, Z_CG_RIDGE + 0.02), (7.48, v_out_n - 0.015, Z_CG_RIDGE + 0.02), 0.075, 0.075, segs=6)

    # 4d. East Sloped Shingle Back Transition (U = 5.45 -> 8.55, Z = 10.45 -> 9.48) + Flat Light-Gray EPDM Rear Roof Deck!
    B.sloped_slab('ExtRoof', 'PKP_RoofShingle', [
        (u_ridge, V_STEP_S, Z_RIDGE), (8.55, V_STEP_S, Z_FLAT_ROOF + 0.08),
        (8.55, V_STEP_N, Z_FLAT_ROOF + 0.08), (u_ridge, V_STEP_N, Z_RIDGE)
    ], thick=0.22)
    # Continuous dark ridge cap along Main N-S Ridge (15mm inset from front-gable V-planes & 10mm above roof peak!)
    B.box('ExtRoof', 'PKP_DarkTrim', u_ridge - 0.14, u_ridge + 0.14, 3.340, 19.760, Z_RIDGE + 0.010, Z_RIDGE + 0.10)
    # Flat Light-Gray EPDM Rear Roof Deck (12mm clear of sloped back shingle edge & sealed cleanly to stone parapets!)
    B.box('ExtRoof', 'PKP_FlatRoofEPDM', 8.562, U_EAST - 0.36, V_STEP_S + 0.36, V_STEP_N - 0.36, Z_CEIL_L3 + 0.08, Z_FLAT_ROOF)
    # Exact Rooftop Mechanical Units (w/ top fan grilles!) & White Vent Stacks visible on Esri aerial (A1)!
    for rv in (10.6, 12.5):
        B.box('ExtRoof', 'PKP_Charcoal', 9.4, 11.3, rv - 0.65, rv + 0.65, Z_FLAT_ROOF + 0.008, Z_FLAT_ROOF + 0.72)
        B.box('ExtRoof', 'PKP_SilverMetal', 9.5, 11.2, rv - 0.55, rv + 0.55, Z_FLAT_ROOF + 0.728, Z_FLAT_ROOF + 0.78)
        B.cyl('ExtRoof', 'PKP_Charcoal', 10.35, rv, Z_FLAT_ROOF + 0.786, Z_FLAT_ROOF + 0.84, 0.38, segs=18)
    for su, sv in [(11.4, 15.2), (12.2, 15.6), (11.6, 16.5), (12.8, 16.2), (13.4, 15.5)]:
        B.cyl('ExtRoof', 'PKP_WhitePorcelain', su, sv, Z_FLAT_ROOF + 0.008, Z_FLAT_ROOF + 0.92, 0.11, segs=14)
    B.box('ExtRoof', 'PKP_SilverMetal', 13.6, 14.9, 8.6, 9.9, Z_FLAT_ROOF + 0.008, Z_FLAT_ROOF + 0.34)  # Roof access hatch!

    # 4e. THREE Iconic Limestone-Faced Barrel-Topped Central West Roof Dormers (merging cleanly at u_back=3.64!)
    for dvc in (9.45, 11.55, 13.65):
        add_barrel_dormer(B, dvc, u_front=-0.04, u_back=3.64, z_base=7.372, z_eave=8.68, z_crown=9.12)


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
    """Cleanly disjoint residential warm ceiling fixture or sculpted open-ring forged-brass Tudor chandelier."""
    if style == 'chandelier':
        B.cyl('IntLight', 'PKP_BrassGold', cu, cv, z_ceil - 0.052, z_ceil - 0.024, 0.085, segs=12)
        B.cyl('IntLight', 'PKP_BrassGold', cu, cv, z_ceil - 0.56, z_ceil - 0.056, 0.014, segs=8)
        B.cyl('IntLight', 'PKP_BrassGold', cu, cv, z_ceil - 0.62, z_ceil - 0.52, 0.052, segs=12)
        rad = 0.34
        z_ring = z_ceil - 0.56
        n_seg = 12
        for k in range(n_seg):
            a0 = 2.0 * math.pi * k / n_seg
            a1 = 2.0 * math.pi * (k + 1) / n_seg
            B.rod('IntLight', 'PKP_BrassGold',
                  (cu + rad * math.cos(a0), cv + rad * math.sin(a0), z_ring),
                  (cu + rad * math.cos(a1), cv + rad * math.sin(a1), z_ring), 0.015, 0.015, segs=8)
        for k in range(6):
            ang = 2.0 * math.pi * k / 6.0
            bu = cu + rad * math.cos(ang)
            bv = cv + rad * math.sin(ang)
            B.rod('IntLight', 'PKP_BrassGold', (cu, cv, z_ring - 0.01), (bu, bv, z_ring), 0.011, 0.011, segs=6)
            B.cyl('IntLight', 'PKP_BrassGold', bu, bv, z_ring + 0.012, z_ring + 0.042, 0.036, segs=10)
            B.cyl('IntLight', 'PKP_WarmGlow', bu, bv, z_ring + 0.048, z_ring + 0.165, 0.038, segs=10)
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


def add_bankers_lamp(B, cu, cv, z_base, yaw_deg=0.0):
    """Classic brass banker's lamp w/ stepped round base, curved brass gooseneck & horizontal emerald-glass shade."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, z_base + lz)
    B.cyl('IntLight', 'PKP_BrassGold', cu, cv, z_base + 0.008, z_base + 0.030, 0.072, segs=16)
    B.cyl('IntLight', 'PKP_BrassGold', cu, cv, z_base + 0.032, z_base + 0.048, 0.048, segs=14)
    B.rod('IntLight', 'PKP_BrassGold', pt(0.0, 0.0, 0.048), pt(0.0, -0.02, 0.25), 0.011, 0.010, segs=10)
    B.rod('IntLight', 'PKP_BrassGold', pt(0.0, -0.02, 0.25), pt(0.0, 0.02, 0.30), 0.010, 0.009, segs=10)
    # Classic horizontal emerald-glass banker's shade + glowing bulb underneath
    B.rod('IntLight', 'PKP_EmeraldGlass', pt(-0.105, 0.02, 0.295), pt(0.105, 0.02, 0.295), 0.056, 0.056, segs=14)
    B.rod('IntLight', 'PKP_WarmGlow', pt(-0.075, 0.02, 0.268), pt(0.075, 0.02, 0.268), 0.022, 0.022, segs=10)


def add_wooden_chair(B, cu, cv, zf, yaw_deg=0.0, mat='PKP_Oak', pad_mat='PKP_LeatherBrown'):
    """Contoured dining / study chair w/ tapered legs, apron rails, plush seat pad & gently reclined slatted backrest."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    # 4 subtly splayed tapered legs
    for lu in (-0.19, 0.19):
        for lv in (-0.19, 0.19):
            B.rod('IntFurn', mat, pt(lu * 1.06, lv * 1.06, 0.018), pt(lu, lv, 0.44), 0.017, 0.021, segs=10)
    # Under-seat apron rails
    for lv in (-0.18, 0.18):
        B.rod('IntFurn', mat, pt(-0.18, lv, 0.41), pt(0.18, lv, 0.41), 0.015, 0.015, segs=8)
    for lu in (-0.18, 0.18):
        B.rod('IntFurn', mat, pt(lu, -0.18, 0.41), pt(lu, 0.18, 0.41), 0.015, 0.015, segs=8)
    # Beveled seat frame + softly rounded upholstered seat cushion
    B.rbox('IntFurn', mat, cu, cv, zf + 0.455, 0.44, 0.44, 0.032, yaw_deg)
    pcx, pcy, _ = pt(0.0, 0.015, 0.0)
    B.rbox('IntFurn', pad_mat, pcx, pcy, zf + 0.498, 0.38, 0.34, 0.034, yaw_deg)
    B.rod('IntFurn', pad_mat, pt(-0.185, 0.185, 0.498), pt(0.185, 0.185, 0.498), 0.017, 0.017, segs=10)
    # Gently reclined tapered backrest stiles (10 deg tilt) + 3 contoured horizontal lumbar/crest rails
    for lu in (-0.18, 0.18):
        B.rod('IntFurn', mat, pt(lu, -0.19, 0.472), pt(lu, -0.265, 0.89), 0.020, 0.016, segs=10)
    for lz, l_back, rad_r in [(0.60, -0.215, 0.024), (0.72, -0.236, 0.024), (0.85, -0.258, 0.030)]:
        B.rod('IntFurn', mat, pt(-0.17, l_back, lz), pt(0.17, l_back, lz), rad_r, rad_r, segs=10)


def add_chesterfield_sofa(B, cu, cv, zf, length=2.05, yaw_deg=0.0, mat='PKP_LeatherBrown'):
    """Plush smooth-rolled leather Tudor Chesterfield sofa / club armchair w/ welded cylindrical bolsters & walnut bun feet."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    hl = length / 2.0
    for lu in (-hl + 0.12, hl - 0.12):
        for lv in (-0.34, 0.34):
            fx, fy, _ = loc(lu, lv, 0.0)
            B.cyl('IntFurn', 'PKP_Walnut', fx, fy, zf + 0.018, zf + 0.11, 0.042, segs=14)
    # Exposed dark-walnut base plinth + leather seat deck
    B.rbox('IntFurn', 'PKP_Walnut', cu, cv, zf + 0.135, length - 0.08, 0.80, 0.045, yaw_deg)
    B.rbox('IntFurn', mat, cu, cv, zf + 0.235, length - 0.06, 0.80, 0.145, yaw_deg)
    n_cush = 3 if length > 1.5 else 1
    cw = (length - 0.38) / n_cush
    for k in range(n_cush):
        lu = -hl + 0.19 + cw * (k + 0.5)
        cx, cy, cz = loc(lu, 0.06, 0.375)
        B.rbox('IntFurn', mat, cx, cy, cz, cw - 0.032, 0.58, 0.115, yaw_deg)
        # Plush smooth bullnose front cushion roll!
        B.rod('IntFurn', mat, loc(lu - cw * 0.44, 0.35, 0.375), loc(lu + cw * 0.44, 0.35, 0.375), 0.062, 0.062, segs=16)
    # Plush leather backrest + large smooth welded rolled top bolster (20 segs!)
    bx, by, bz = loc(0.0, -0.31, 0.53)
    B.rbox('IntFurn', mat, bx, by, bz, length - 0.14, 0.18, 0.40, yaw_deg)
    B.rod('IntFurn', mat, loc(-hl + 0.07, -0.31, 0.74), loc(hl - 0.07, -0.31, 0.74), 0.115, 0.115, segs=20)
    # Smooth scrolled rolled-arm bolsters (20 segs, seamlessly blending into backrest!)
    for sgn in (-1, 1):
        ax, ay, az = loc(sgn * (hl - 0.10), 0.04, 0.42)
        B.rbox('IntFurn', mat, ax, ay, az, 0.16, 0.70, 0.24, yaw_deg)
        B.rod('IntFurn', mat, loc(sgn * (hl - 0.10), -0.32, 0.58), loc(sgn * (hl - 0.10), 0.38, 0.58), 0.105, 0.105, segs=20)


def add_fireplace(B, u_back, vc, zf):
    """Carved Indiana Limestone Tudor Chapter Fireplace w/ wrought-iron grate, brass andirons, glowing amber logs & Π Κ Φ crest."""
    B.box('IntFurn', 'PKP_LimestoneTrim', u_back - 1.05, u_back - 0.02, vc - 1.28, vc + 1.28, zf + 0.018, zf + 0.14)
    B.box('IntFurn', 'PKP_AshlarStone', u_back - 0.68, u_back - 0.02, vc - 1.15, vc - 0.58, zf + 0.148, zf + 1.07)
    B.box('IntFurn', 'PKP_AshlarStone', u_back - 0.68, u_back - 0.02, vc + 0.58, vc + 1.15, zf + 0.148, zf + 1.07)
    B.box('IntFurn', 'PKP_LimestoneTrim', u_back - 0.72, u_back - 0.02, vc - 1.18, vc + 1.18, zf + 1.08, zf + 1.48)
    B.box('IntFurn', 'PKP_Charcoal', u_back - 0.16, u_back - 0.02, vc - 0.56, vc + 0.56, zf + 0.148, zf + 1.06)
    # Wrought-iron fireplace grate w/ raised front fire-bars & twin brass ball-top andirons!
    B.box('IntFurn', 'PKP_DarkBronze', u_back - 0.52, u_back - 0.20, vc - 0.44, vc + 0.44, zf + 0.160, zf + 0.21)
    for gv in np.linspace(vc - 0.38, vc + 0.38, 7):
        B.rod('IntFurn', 'PKP_DarkBronze', (u_back - 0.52, gv, zf + 0.21), (u_back - 0.54, gv, zf + 0.36), 0.012, 0.010, segs=8)
    for av in (vc - 0.48, vc + 0.48):
        B.cyl('IntFurn', 'PKP_BrassGold', u_back - 0.60, av, zf + 0.148, zf + 0.44, 0.024, segs=12)
        B.cyl('IntFurn', 'PKP_BrassGold', u_back - 0.60, av, zf + 0.445, zf + 0.52, 0.046, segs=14)
    # Deep glowing amber ember bed + realistic stacked charred split walnut logs (zero white cones!)
    B.box('IntFurn', 'PKP_FireGlow', u_back - 0.46, u_back - 0.22, vc - 0.34, vc + 0.34, zf + 0.218, zf + 0.275)
    B.rod('IntFurn', 'PKP_DarkWood', (u_back - 0.38, vc - 0.36, zf + 0.29), (u_back - 0.34, vc + 0.36, zf + 0.31), 0.062, 0.054, segs=12)
    B.rod('IntFurn', 'PKP_DarkWood', (u_back - 0.28, vc - 0.32, zf + 0.35), (u_back - 0.40, vc + 0.30, zf + 0.33), 0.056, 0.050, segs=12)
    B.rod('IntFurn', 'PKP_DarkWood', (u_back - 0.36, vc - 0.22, zf + 0.41), (u_back - 0.30, vc + 0.24, zf + 0.44), 0.048, 0.042, segs=12)
    # Subtle low glowing ember coal nuggets nestled between the logs
    for ev, ez in [(vc - 0.16, 0.34), (vc + 0.02, 0.36), (vc + 0.18, 0.33)]:
        B.cyl('IntFurn', 'PKP_FireGlow', u_back - 0.34, ev, zf + ez - 0.03, zf + ez + 0.03, 0.045, segs=10)
    B.box('IntFurn', 'PKP_Walnut', u_back - 0.82, u_back - 0.02, vc - 1.26, vc + 1.26, zf + 1.49, zf + 1.62)
    B.box('IntFurn', 'PKP_Walnut', u_back - 0.52, u_back - 0.02, vc - 1.08, vc + 1.08, zf + 1.63, zf + 3.16)
    B.box('IntFurn', 'PKP_PiKappBlue', u_back - 0.565, u_back - 0.532, vc - 0.48, vc + 0.48, zf + 1.98, zf + 2.86)
    B.box('IntFurn', 'PKP_BrassGold', u_back - 0.595, u_back - 0.574, vc - 0.40, vc + 0.40, zf + 2.08, zf + 2.76)
    B.box('IntFurn', 'PKP_PiKappBlue', u_back - 0.620, u_back - 0.604, vc - 0.32, vc + 0.32, zf + 2.16, zf + 2.68)
    B.add_greek_pkp('IntFurn', 'PKP_BrassGold', u_back - 0.628, vc, zf + 2.42, h=0.20, depth=0.014)
    for sv in (vc - 0.85, vc + 0.85):
        B.cyl('IntLight', 'PKP_BrassGold', u_back - 0.58, sv, zf + 2.15, zf + 2.34, 0.04, segs=12)
        B.cyl('IntLight', 'PKP_WarmGlow', u_back - 0.58, sv, zf + 2.35, zf + 2.50, 0.055, segs=14)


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
    # 6 shelves + natural slim varied-width leather-bound library volumes (zero chunky repeating blocks!)
    book_mats = ['PKP_PiKappBlue', 'PKP_CrimsonRug', 'PKP_Walnut', 'PKP_PoolFelt', 'PKP_DarkWood', 'PKP_PiKappGold', 'PKP_LeatherBrown', 'PKP_Charcoal']
    for si in range(6):
        sz = 0.08 + si * ((height - 0.14) / 5.0)
        px, py, pz = loc(0.0, 0.01, sz)
        B.rbox('IntFurn', 'PKP_Walnut', px, py, pz, length - 0.05, 0.32, 0.030, yaw_deg)
        if si < 5:
            cur_u = -hl + 0.08
            bi = 0
            while cur_u < hl - 0.14:
                # Natural slight shelf gap every ~7 books for authentic library look
                if bi > 0 and (bi + si * 3) % 8 == 0:
                    cur_u += 0.09
                    bi += 1
                    continue
                bw = 0.042 + 0.022 * ((bi * 5 + si * 7) % 3) / 2.0
                if cur_u + bw > hl - 0.08:
                    break
                bh = 0.20 + 0.11 * ((bi * 11 + si * 5) % 5) / 4.0
                bd = 0.18 + 0.04 * ((bi + si) % 2)
                kx, ky, kz = loc(cur_u + bw / 2.0, 0.02, sz + 0.022 + bh / 2.0)
                B.rbox('IntFurn', book_mats[(bi * 3 + si * 5) % len(book_mats)], kx, ky, kz, bw - 0.008, bd, bh, yaw_deg)
                cur_u += bw + 0.004
                bi += 1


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
    # 6 Authentic Dark-Recessed Corner & Side Billiard Pockets (matte charcoal drop holes + dark-bronze corner castings!)
    for pu_s, pu_d in [(-L / 2 + 0.048, -L / 2 + 0.160), (0.0, 0.0), (L / 2 - 0.048, L / 2 - 0.160)]:
        for pv_s, pv_d in [(-W / 2 + 0.048, -W / 2 + 0.160), (W / 2 - 0.048, W / 2 - 0.160)]:
            # Outer curved dark-bronze leather pocket corner casting sitting cleanly on walnut rail corner
            B.cyl('IntFurn', 'PKP_DarkBronze', cu + pu_s, cv + pv_s, zf + 0.851, zf + 0.862, 0.056, segs=14)
            # Deep dark matte-charcoal recessed pocket drop opening inside rail mouth (strictly clear of walnut rails!)
            B.cyl('IntFurn', 'PKP_Charcoal', cu + pu_d, cv + pv_d, zf + 0.812, zf + 0.818, 0.048, segs=16)
    # Full 15-Ball Regulation Racked Triangle + White Cue Ball (TRUE 3D Smooth UV-Spheres!) + 2 Resting Oak Cues
    b_mats = ['PKP_PiKappGold', 'PKP_PiKappBlue', 'PKP_CrimsonRug', 'PKP_Charcoal', 'PKP_PiKappGold', 'PKP_CrimsonRug', 'PKP_PiKappBlue']
    idx = 0
    r_ball = 0.0285
    cz_ball = zf + 0.808 + r_ball
    for row in range(5):
        for col in range(row + 1):
            bu = cu + 0.36 + row * 0.053
            bv = cv + (col - row * 0.5) * 0.060
            mat_b = 'PKP_Charcoal' if (row == 2 and col == 1) else b_mats[idx % len(b_mats)]
            B.sphere('IntFurn', mat_b, bu, bv, cz_ball, r_ball, rings=10, segs=16)
            idx += 1
    B.sphere('IntFurn', 'PKP_WhiteLinen', cu - 0.56, cv, cz_ball, r_ball, rings=10, segs=16)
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
        B.rbox('IntFurn', 'PKP_WhiteLinen', cu, cv, zf + zb + 0.125, L - 0.10, W - 0.10, 0.132, yaw_deg)
        bx, by, bz = loc(0.22, 0.0, zb + 0.216)
        B.rbox('IntFurn', blanket_mat, bx, by, bz, L * 0.64, W - 0.09, 0.036, yaw_deg)
        # Folded crisp gold/cream accent throw blanket at foot of bed (7mm clear of blanket!)
        fx, fy, fz = loc(hl - 0.24, 0.0, zb + 0.251)
        B.rbox('IntFurn', 'PKP_PiKappGold', fx, fy, fz, 0.26, W - 0.08, 0.020, yaw_deg)
        # Softly sculpted plump rounded pillow (twin welded smooth bolster rolls strictly clear of mattress!)
        B.rod('IntFurn', 'PKP_WhiteLinen', loc(-hl + 0.26, -W * 0.32, zb + 0.270), loc(-hl + 0.26, W * 0.32, zb + 0.270), 0.070, 0.070, segs=16)
        B.rod('IntFurn', 'PKP_WhiteLinen', loc(-hl + 0.35, -W * 0.30, zb + 0.258), loc(-hl + 0.35, W * 0.30, zb + 0.258), 0.056, 0.056, segs=14)
    if bunk:
        # Integrated vertical bunk access ladder on front side
        for du in (-0.20, 0.20):
            B.rod('IntFurn', 'PKP_Oak', loc(du, hw + 0.02, 0.02), loc(du, hw + 0.02, 1.65), 0.018, 0.018, segs=10)
        for rz in (0.38, 0.72, 1.06, 1.40):
            B.rod('IntFurn', 'PKP_Oak', loc(-0.19, hw + 0.02, rz), loc(0.19, hw + 0.02, rz), 0.014, 0.014, segs=10)


def add_study_desk(B, cu, cv, zf, yaw_deg=0.0):
    """Collegiate oak study desk w/ drawer pulls, stand-mounted dark-bezel monitor, keyboard, mouse, banker's lamp & chair."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    # Drawer pedestal (right side) w/ 3 brass drawer pulls + left slab leg + desktop
    dx, dy, dz = loc(0.36, 0.0, 0.365)
    B.rbox('IntFurn', 'PKP_Oak', dx, dy, dz, 0.42, 0.56, 0.69, yaw_deg)
    for pz in (0.20, 0.40, 0.58):
        B.rod('IntFurn', 'PKP_BrassGold', loc(0.28, 0.292, pz), loc(0.44, 0.292, pz), 0.010, 0.010, segs=8)
    lx, ly, lz = loc(-0.52, 0.0, 0.365)
    B.rbox('IntFurn', 'PKP_Oak', lx, ly, lz, 0.055, 0.56, 0.69, yaw_deg)
    B.rbox('IntFurn', 'PKP_Oak', cu, cv, zf + 0.735, 1.18, 0.62, 0.038, yaw_deg)
    # Monitor oval stand base, neck, dark bezel & detailed UI screen (strictly disjoint >=8mm!)
    bsx, bsy, bsz = loc(-0.08, -0.15, 0.770)
    B.rbox('IntFurn', 'PKP_Charcoal', bsx, bsy, bsz, 0.20, 0.14, 0.014, yaw_deg)
    B.rod('IntFurn', 'PKP_Charcoal', loc(-0.08, -0.17, 0.780), loc(-0.08, -0.15, 0.94), 0.018, 0.016, segs=10)
    mx, my, mz = loc(-0.08, -0.14, 0.99)
    B.rbox('IntFurn', 'PKP_Charcoal', mx, my, mz, 0.54, 0.028, 0.32, yaw_deg)
    sx, sy, sz = loc(-0.08, -0.114, 0.99)
    B.rbox('IntFurn', 'PKP_Screen', sx, sy, sz, 0.50, 0.008, 0.28, yaw_deg)
    # Slim mechanical keyboard + mouse pad + ergonomic mouse in front of monitor!
    kx, ky, kz = loc(-0.10, 0.09, 0.770)
    B.rbox('IntFurn', 'PKP_Charcoal', kx, ky, kz, 0.36, 0.13, 0.014, yaw_deg)
    mpx, mpy, mpz = loc(0.20, 0.10, 0.764)
    B.rbox('IntFurn', 'PKP_PiKappBlue', mpx, mpy, mpz, 0.16, 0.18, 0.004, yaw_deg)
    msx, msy, msz = loc(0.20, 0.10, 0.782)
    B.rbox('IntFurn', 'PKP_Charcoal', msx, msy, msz, 0.06, 0.10, 0.020, yaw_deg)
    # Classic brass & emerald-glass banker's desk lamp!
    bx, by, _ = loc(0.38, -0.15, 0.0)
    add_bankers_lamp(B, bx, by, zf + 0.754, yaw_deg=yaw_deg)
    # Paired contoured wooden study chair tucked cleanly in front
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
    # Continuous dark-wood baseboards along the 3 solid non-door walls of every residential suite (strictly clear of spine doors!)
    if door_side != 'W':
        if abs(u0 - 5.22) < 0.05 and v0 < 1.0:
            B.box('IntTrim', 'PKP_DarkWood', u0 + 0.048, u0 + 0.068, v0 + 0.08, 1.98, zf + 0.014, zf + 0.12)
        elif abs(u0 - 5.22) < 0.05 and v0 > 19.0:
            B.box('IntTrim', 'PKP_DarkWood', u0 + 0.048, u0 + 0.068, 21.18, v1 - 0.08, zf + 0.014, zf + 0.12)
        else:
            B.box('IntTrim', 'PKP_DarkWood', u0 + 0.048, u0 + 0.068, v0 + 0.08, v1 - 0.08, zf + 0.014, zf + 0.12)
    if door_side != 'E':
        B.box('IntTrim', 'PKP_DarkWood', u1 - 0.068, u1 - 0.048, v0 + 0.08, v1 - 0.08, zf + 0.014, zf + 0.12)
    if door_side != 'S':
        B.box('IntTrim', 'PKP_DarkWood', u0 + 0.08, u1 - 0.08, v0 + 0.048, v0 + 0.068, zf + 0.014, zf + 0.12)
    if door_side != 'N':
        B.box('IntTrim', 'PKP_DarkWood', u0 + 0.08, u1 - 0.08, v1 - 0.068, v1 - 0.048, zf + 0.014, zf + 0.12)
    add_ceiling_light(B, cu, cv, z_ceil, radius=0.16, style='flush')
    if du >= dv:
        bed_v = v0 + 0.56 if door_side != 'S' else v1 - 0.56
        add_dorm_bed(B, u0 + 1.20, bed_v, zf, yaw_deg=0.0, bunk=bunk, blanket_mat='PKP_PiKappBlue')
        desk_v = v1 - 0.36 if door_side != 'S' else v0 + 0.36
        desk_yaw = 180.0 if door_side != 'S' else 0.0
        if dv < 2.25:
            add_study_desk(B, u0 + 3.05, desk_v, zf, yaw_deg=desk_yaw)
        else:
            add_study_desk(B, u0 + 1.28, desk_v, zf, yaw_deg=desk_yaw)
            if du > 3.85:
                add_study_desk(B, u0 + 2.75, desk_v, zf, yaw_deg=desk_yaw)
        add_wardrobe(B, u1 - 0.62, bed_v, zf, yaw_deg=180.0 if door_side != 'S' else 0.0)
    else:
        bed_u = u0 + 0.59 if door_side != 'W' else u1 - 0.59
        add_dorm_bed(B, bed_u, v0 + 1.00, zf, yaw_deg=90.0, bunk=bunk, blanket_mat='PKP_PiKappGold')
        desk_u = u1 - 0.36 if door_side != 'W' else u0 + 0.36
        desk_yaw = 90.0 if door_side != 'W' else -90.0
        desk_v = v1 - 0.56 if du < 2.15 else v0 + 1.15
        add_study_desk(B, desk_u, desk_v, zf, yaw_deg=desk_yaw)
        if dv > 3.2:
            add_wardrobe(B, bed_u, v1 - 0.65, zf, yaw_deg=-90.0 if door_side != 'W' else 90.0)


def add_gang_bathroom(B, u0, u1, v0, v1, zf, z_ceil):
    """Full tiled brothers' gang bathroom: subway-tile wainscot, 3 recessed porcelain sink basins w/ gooseneck faucets,
    vanity cabinet doors/pulls, floor-mounted toilet stalls w/ pilasters, headrail & hinged doors, and glass walk-in shower."""
    # Ceramic tile floor (disjoint 8mm above structural slab & 12mm below vanity!)
    B.box('IntFloor', 'PKP_BathTile', u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, zf - 0.008, zf)
    add_ceiling_light(B, 0.5 * (u0 + u1), 0.5 * (v0 + v1), z_ceil, radius=0.18, style='flush')
    # Glazed white ceramic subway-tile wall wainscot (Z = zf+0.014 .. zf+1.26) + marble bullnose cap rail (10mm clear of wall plaster!)
    B.box('IntTrim', 'PKP_SubwayTile', u0 + 0.055, u1 - 0.055, v0 + 0.042, v0 + 0.062, zf + 0.014, zf + 1.24)
    B.box('IntTrim', 'PKP_SubwayTile', u0 + 0.055, u1 - 0.055, v1 - 0.062, v1 - 0.042, zf + 0.014, zf + 1.24)
    B.box('IntTrim', 'PKP_SubwayTile', u1 - 0.045, u1 - 0.025, v0 + 0.068, v1 - 0.068, zf + 0.014, zf + 1.24)
    B.box('IntTrim', 'PKP_LimestoneTrim', u0 + 0.055, u1 - 0.055, v0 + 0.042, v0 + 0.072, zf + 1.248, zf + 1.288)
    B.box('IntTrim', 'PKP_LimestoneTrim', u0 + 0.055, u1 - 0.055, v1 - 0.072, v1 - 0.042, zf + 1.248, zf + 1.288)
    B.box('IntTrim', 'PKP_LimestoneTrim', u1 - 0.055, u1 - 0.025, v0 + 0.078, v1 - 0.078, zf + 1.248, zf + 1.288)

    # South Wall: 3-Sink Granite Vanity w/ recessed toe-kick, 6 oak cabinet doors & chrome pulls, PUNCHED granite top & REAL recessed porcelain bowls!
    vu0, vu1 = u0 + 0.25, u1 - 0.30
    # Recessed dark toe-kick + oak cabinet carcass (stops at zf+0.70 under bowls so recessed bowls dip cleanly down!)
    B.box('IntFurn', 'PKP_DarkWood', vu0 + 0.02, vu1 - 0.02, v0 + 0.072, v0 + 0.52, zf + 0.014, zf + 0.11)
    B.box('IntFurn', 'PKP_Oak', vu0, vu1, v0 + 0.072, v0 + 0.60, zf + 0.116, zf + 0.70)
    # Front oak apron skirt above doors & 6 framed cabinet doors + vertical brushed chrome pulls
    B.box('IntFurn', 'PKP_Oak', vu0, vu1, v0 + 0.56, v0 + 0.60, zf + 0.704, zf + 0.80)
    B.box('IntFurn', 'PKP_Oak', vu0, vu0 + 0.05, v0 + 0.072, v0 + 0.60, zf + 0.704, zf + 0.80)
    B.box('IntFurn', 'PKP_Oak', vu1 - 0.05, vu1, v0 + 0.072, v0 + 0.60, zf + 0.704, zf + 0.80)
    dw = (vu1 - vu0 - 0.08) / 6.0
    for k in range(6):
        da = vu0 + 0.04 + k * dw + 0.012
        db = vu0 + 0.04 + (k + 1) * dw - 0.012
        B.box('IntFurn', 'PKP_Oak', da, db, v0 + 0.608, v0 + 0.626, zf + 0.14, zf + 0.68)
        pu = db - 0.045 if k % 2 == 0 else da + 0.045
        B.rod('IntFurn', 'PKP_Stainless', (pu, v0 + 0.642, zf + 0.54), (pu, v0 + 0.642, zf + 0.64), 0.008, 0.008, segs=8)
    # Punched Granite Countertop (continuous back rail, front rail & piers strictly around 3 recessed basin openings!)
    sink_us = list(np.linspace(vu0 + 0.44, vu1 - 0.44, 3))
    bw_h = 0.21  # half-width of recessed porcelain basin cutout
    B.box('IntFurn', 'PKP_Granite', vu0 - 0.03, vu1 + 0.03, v0 + 0.072, v0 + 0.18, zf + 0.808, zf + 0.855)  # back granite rail
    B.box('IntFurn', 'PKP_Granite', vu0 - 0.03, vu1 + 0.03, v0 + 0.55, v0 + 0.65, zf + 0.808, zf + 0.855)  # front granite rail
    cur_g = vu0 - 0.03
    for su in sink_us:
        if su - bw_h > cur_g + 0.02:
            B.box('IntFurn', 'PKP_Granite', cur_g, su - bw_h, v0 + 0.182, v0 + 0.548, zf + 0.808, zf + 0.855)
        cur_g = su + bw_h
    if vu1 + 0.03 > cur_g + 0.02:
        B.box('IntFurn', 'PKP_Granite', cur_g, vu1 + 0.03, v0 + 0.182, v0 + 0.548, zf + 0.808, zf + 0.855)
    # Granite backsplash + chrome-framed reflective mirror (strictly clear of subway tile & cap!)
    B.box('IntFurn', 'PKP_Granite', vu0 - 0.03, vu1 + 0.03, v0 + 0.072, v0 + 0.094, zf + 0.860, zf + 0.96)
    B.box('IntFurn', 'PKP_Stainless', vu0 - 0.01, vu1 + 0.01, v0 + 0.076, v0 + 0.092, zf + 1.32, zf + 2.16)
    B.box('IntFurn', 'PKP_Mirror', vu0 + 0.03, vu1 - 0.03, v0 + 0.098, v0 + 0.108, zf + 1.36, zf + 2.12)
    # 3 REAL RECESSED PORCELAIN BASINS (bottom floor + 4 sloped/vertical inner bowl walls + rim lip + chrome drain + arched gooseneck faucet!)
    for su in sink_us:
        # Deep recessed basin floor (12cm BELOW countertop!) + 4 crisp white porcelain inner walls + raised rim lip
        B.box('IntFurn', 'PKP_WhitePorcelain', su - bw_h + 0.008, su + bw_h - 0.008, v0 + 0.190, v0 + 0.540, zf + 0.710, zf + 0.735)
        B.box('IntFurn', 'PKP_WhitePorcelain', su - bw_h + 0.008, su - bw_h + 0.032, v0 + 0.190, v0 + 0.540, zf + 0.738, zf + 0.852)
        B.box('IntFurn', 'PKP_WhitePorcelain', su + bw_h - 0.032, su + bw_h - 0.008, v0 + 0.190, v0 + 0.540, zf + 0.738, zf + 0.852)
        B.box('IntFurn', 'PKP_WhitePorcelain', su - bw_h + 0.036, su + bw_h - 0.036, v0 + 0.190, v0 + 0.214, zf + 0.738, zf + 0.852)
        B.box('IntFurn', 'PKP_WhitePorcelain', su - bw_h + 0.036, su + bw_h - 0.036, v0 + 0.516, v0 + 0.540, zf + 0.738, zf + 0.852)
        # Recessed chrome drain strainer inside the bottom of the bowl!
        B.cyl('IntFurn', 'PKP_Stainless', su, v0 + 0.365, zf + 0.741, zf + 0.746, 0.042, segs=14)
        B.cyl('IntFurn', 'PKP_Charcoal', su, v0 + 0.365, zf + 0.752, zf + 0.756, 0.026, segs=14)
        # Multi-segment curved chrome gooseneck faucet + hot/cold wrist levers on rear granite rail!
        B.cyl('IntFurn', 'PKP_Stainless', su, v0 + 0.13, zf + 0.862, zf + 1.00, 0.016, segs=12)
        B.rod('IntFurn', 'PKP_Stainless', (su, v0 + 0.13, zf + 1.00), (su, v0 + 0.19, zf + 1.055), 0.013, 0.012, segs=10)
        B.rod('IntFurn', 'PKP_Stainless', (su, v0 + 0.19, zf + 1.055), (su, v0 + 0.26, zf + 1.045), 0.012, 0.011, segs=10)
        B.rod('IntFurn', 'PKP_Stainless', (su, v0 + 0.26, zf + 1.045), (su, v0 + 0.29, zf + 0.995), 0.011, 0.010, segs=10)
        for du_h in (-0.085, 0.085):
            B.cyl('IntFurn', 'PKP_Stainless', su + du_h, v0 + 0.13, zf + 0.862, zf + 0.905, 0.015, segs=10)
            B.rod('IntFurn', 'PKP_Stainless', (su + du_h, v0 + 0.13, zf + 0.90), (su + du_h + (0.04 if du_h > 0 else -0.04), v0 + 0.15, zf + 0.90), 0.008, 0.007, segs=8)

    # North Wall: 2 Code-Proper Toilet Stalls (shifted clear of entry door & subway tile!) w/ floor-anchored pilasters, overhead headrail & hinged doors!
    u_st0, u_st1, u_st2 = u0 + 0.44, u0 + 1.34, u0 + 2.24
    for div_u in (u_st0, u_st1, u_st2, u1 - 0.14):
        # Side partition panel (strictly clear of North subway tile bullnose cap at v1-0.072!)
        B.box('IntWall', 'PKP_Charcoal', div_u - 0.022, div_u + 0.022, v1 - 1.12, v1 - 0.084, zf + 0.22, zf + 1.98)
        # Floor-anchored vertical pilaster post running cleanly from tile floor up to headrail!
        B.box('IntWall', 'PKP_Charcoal', div_u - 0.065, div_u + 0.065, v1 - 1.18, v1 - 1.128, zf + 0.012, zf + 2.08)
    # Continuous brushed-chrome overhead stall headrail tying all pilasters together!
    B.box('IntFurn', 'PKP_Stainless', u_st0 - 0.07, u1 - 0.07, v1 - 1.18, v1 - 1.13, zf + 2.088, zf + 2.13)
    # Hinged toilet stall doors w/ chrome latches (Stall 1 closed, Stall 2 slightly ajar revealing porcelain toilet!)
    B.box('IntWall', 'PKP_Charcoal', u_st0 + 0.08, u_st1 - 0.08, v1 - 1.165, v1 - 1.135, zf + 0.24, zf + 1.96)
    B.rbox('IntWall', 'PKP_Charcoal', u_st1 + 0.44, v1 - 1.00, zf + 1.10, 0.72, 0.030, 1.72, yaw_deg=26.0)
    for tu in (0.5 * (u_st0 + u_st1), 0.5 * (u_st1 + u_st2)):
        B.cyl('IntFurn', 'PKP_WhitePorcelain', tu, v1 - 0.46, zf + 0.012, zf + 0.42, 0.18, segs=16)
        B.box('IntFurn', 'PKP_WhitePorcelain', tu - 0.20, tu + 0.20, v1 - 0.26, v1 - 0.086, zf + 0.425, zf + 0.84)
    # Walk-in Shower Curb, Tempered Glass Enclosure Door & Chrome Showerhead (strictly clear of pilasters!)
    B.box('IntFurn', 'PKP_WhitePorcelain', u_st2 + 0.078, u1 - 0.218, v1 - 1.15, v1 - 1.03, zf + 0.012, zf + 0.14)
    B.box('IntFurn', 'PKP_IntGlass', u_st2 + 0.095, u1 - 0.230, v1 - 1.10, v1 - 1.08, zf + 0.148, zf + 2.06)
    B.rod('IntFurn', 'PKP_Stainless', (u_st2 + 0.22, v1 - 1.12, zf + 0.95), (u_st2 + 0.22, v1 - 1.12, zf + 1.25), 0.010, 0.010, segs=8)
    B.cyl('IntFurn', 'PKP_Stainless', 0.5 * (u_st2 + u1 - 0.14), v1 - 0.16, zf + 1.98, zf + 2.04, 0.075, segs=14)


def add_stair_flight(B, u0, u1, v0, v1, z0, z1, n_steps=16, rise_dir='+U', open_side='-V'):
    """Walkable solid-oak architectural staircase with clean treads, sloped soffit, stringers & balusters."""
    du = (u1 - u0) / n_steps
    dz = (z1 - z0) / n_steps
    for i in range(n_steps):
        if rise_dir == '+U':
            sa, sb = u0 + i * du, u0 + (i + 1) * du
            zt = z0 + (i + 1) * dz
            B.box('IntStair', 'PKP_Oak', sa, sb - 0.006, v0 + 0.04, v1 - 0.04, max(z0 + 0.018, zt - 0.24), zt - 0.036)
            B.box('IntStair', 'PKP_Walnut', sa - 0.016, sb - 0.010, v0 + 0.04, v1 - 0.04, zt - 0.028, zt)
            if i % 2 == 0 and open_side:
                bv = v0 + 0.06 if open_side == '-V' else v1 - 0.06
                B.cyl('IntStair', 'PKP_DarkWood', 0.5 * (sa + sb), bv, zt + 0.008, zt + 0.92, 0.018, segs=8)
        else:
            sa, sb = u1 - (i + 1) * du, u1 - i * du
            zt = z0 + (i + 1) * dz
            B.box('IntStair', 'PKP_Oak', sa + 0.006, sb, v0 + 0.04, v1 - 0.04, max(z0 + 0.018, zt - 0.24), zt - 0.036)
            B.box('IntStair', 'PKP_Walnut', sa + 0.010, sb + 0.016, v0 + 0.04, v1 - 0.04, zt - 0.028, zt)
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
        B.box('IntCeil', 'PKP_CeilingWhite', u0, u1, v0, v1, z_ceil_below - 0.014, z_ceil_below)
        B.box('IntSlab', 'PKP_Concrete', u0, u1, v0, v1, z_slab0 + 0.008, z_slab1 - 0.008)
        if floor_mat and z_fl is not None:
            B.box('IntFloor', floor_mat, u0, u1, v0, v1, z_fl - 0.008, z_fl)

    # L2 Main Block pieces (avoiding Grand Stair U=5.55..8.85, V=12.40..14.62 and Rear Stair U=8.95..12.25, V=10.34..12.92)
    # West projecting central study alcove floor (U=-0.06..0.42, V=8.78..14.32)
    emit_slab_pair(-0.06, 0.42, 8.78, 14.32, Z_CEIL_L1, 3.362, 3.588, 'PKP_Hardwood', Z_L2)
    # West strip U=0.43..5.55 full V (meets mid strip seamlessly at U=5.55!)
    emit_slab_pair(0.43, 5.55, V_SOUTH + 0.43, V_NORTH - 0.43, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    # Mid strip U=5.55..8.95 split cleanly around Grand Stair (V=12.40..14.62)
    emit_slab_pair(5.55, 8.95, V_SOUTH + 0.43, 12.40, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    emit_slab_pair(5.55, 8.95, 14.62, V_NORTH - 0.43, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    # East step strip U=8.95..10.33 split cleanly around Rear Stair (V=10.34..12.92)
    emit_slab_pair(8.95, 10.33, V_SOUTH + 0.43, 10.34, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    emit_slab_pair(8.95, 10.33, 12.92, V_NORTH - 0.43, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    # East Wing U=10.33..15.87 split cleanly around Rear Stair (U=10.33..12.25, V=10.34..12.92)
    emit_slab_pair(10.33, 15.87, V_STEP_S + 0.43, 10.34, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    emit_slab_pair(10.33, 15.87, 12.92, V_STEP_N - 0.43, Z_CEIL_L1, 3.362, 3.588, 'PKP_Carpet', Z_L2)
    emit_slab_pair(12.26, 15.87, 10.34, 12.92, Z_CEIL_L1, 3.362, 3.588, None, None)  # 2F Gang Bath gets ceramic tile!

    # L3 Floor Structural Slab (Z = 6.432 .. 6.668) + L2 Ceiling Plaster (6.410 .. 6.426), cut cleanly around Rear Stair (U=8.95..12.25, V=10.34..12.92)!
    emit_slab_pair(-0.06, 0.42, 8.78, 14.32, Z_CEIL_L2, 6.432, 6.668, None, None)  # Closes ceiling over L2 Front Alcove!
    emit_slab_pair(0.43, 8.95, V_SOUTH + 0.43, V_NORTH - 0.43, Z_CEIL_L2, 6.432, 6.668, 'PKP_Carpet', Z_L3)
    emit_slab_pair(8.95, 10.33, V_SOUTH + 0.43, 10.34, Z_CEIL_L2, 6.432, 6.668, 'PKP_Carpet', Z_L3)
    emit_slab_pair(8.95, 10.33, 12.92, V_NORTH - 0.43, Z_CEIL_L2, 6.432, 6.668, 'PKP_Carpet', Z_L3)
    emit_slab_pair(10.33, 15.87, V_STEP_S + 0.43, 10.34, Z_CEIL_L2, 6.432, 6.668, 'PKP_Carpet', Z_L3)
    emit_slab_pair(10.33, 15.87, 12.92, V_STEP_N - 0.43, Z_CEIL_L2, 6.432, 6.668, 'PKP_Carpet', Z_L3)
    emit_slab_pair(12.26, 15.87, 10.34, 12.92, Z_CEIL_L2, 6.432, 6.668, None, None)  # 3F Gang Bath gets ceramic tile!

    # L3 Flat Ceiling Plaster (East Wing + Center Spine starting strictly at U=4.12 BELOW West roof slope — ZERO roof comb!)
    B.box('IntCeil', 'PKP_CeilingWhite', 8.60, U_EAST - 0.44, V_STEP_S + 0.44, V_STEP_N - 0.44, Z_CEIL_L3 - 0.015, Z_CEIL_L3)
    B.box('IntCeil', 'PKP_CeilingWhite', 4.12, 8.58, V_STEP_S + 0.44, V_STEP_N - 0.44, Z_CEIL_L3 - 0.015, Z_CEIL_L3)
    # South & North Front Gable Attic flat ceilings (tucked strictly BELOW lowered Tudor gable roof envelope!)
    B.box('IntCeil', 'PKP_CeilingWhite', 0.44, 5.36, 2.04, 4.60, 8.50, 8.52)
    B.box('IntCeil', 'PKP_CeilingWhite', 0.44, 5.36, 18.50, 21.06, 8.50, 8.52)
    # South & North Cross-Gable Attic flat ceilings (tucked strictly 24cm BELOW Z_CG_RIDGE=9.90 roof slopes: U=6.36..8.60!)
    B.box('IntCeil', 'PKP_CeilingWhite', 6.36, 8.60, 0.44, V_STEP_S + 0.44, 8.42, 8.44)
    B.box('IntCeil', 'PKP_CeilingWhite', 6.36, 8.60, V_STEP_N - 0.44, V_NORTH - 0.44, 8.42, 8.44)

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
    # Seal East Great Room & Library return walls smoothly in white plaster (0 raw exterior stone visible indoors!)
    add_int_wall_u(B, 10.34, 0.44, 10.30, Z_L1, Z_CEIL_L1, doors=[(7.60, 9.95, 2.65)])         # Great Room -> Rec Room wide portal!
    add_int_wall_u(B, 10.34, 12.96, 22.66, Z_L1, Z_CEIL_L1, doors=[(13.50, 15.60, 2.65)])      # Library/Foyer -> Dining Room wide portal!
    # Rear Egress Stairwell enclosure (U=8.92..12.28, V=10.30..12.96) + Powder Room (U=12.32..14.32, V=10.30..12.00)
    add_int_wall_v(B, 10.30, 8.92, 15.86, Z_L1, Z_CEIL_L1, doors=[(10.60, 11.65, 2.22)])       # Rear Hall <-> Rec Room
    add_int_wall_v(B, 12.96, 8.92, 15.86, Z_L1, Z_CEIL_L1, doors=[(13.50, 15.00, 2.38)])       # Rear Hall <-> Dining Room
    add_int_wall_u(B, 8.92, 10.30, 12.96, Z_L1, Z_CEIL_L1, doors=[(11.05, 12.15, 2.28)])       # Foyer -> Rear Egress Stair
    add_int_wall_u(B, 12.30, 10.30, 12.00, Z_L1, Z_CEIL_L1, doors=[])
    add_int_wall_u(B, 14.32, 10.30, 12.00, Z_L1, Z_CEIL_L1, doors=[])
    add_int_wall_v(B, 12.00, 12.30, 14.32, Z_L1, Z_CEIL_L1, doors=[(12.80, 13.70, 2.18)])      # L1 Powder Room door
    # Dining Room <-> Commercial Kitchen partition w/ TRUE OPEN SERVING PASS-THROUGH WINDOW + Stainless Counter!
    add_int_wall_v(B, 16.22, 10.42, 11.40, Z_L1, Z_CEIL_L1)
    add_int_wall_v(B, 16.22, 14.10, 15.86, Z_L1, Z_CEIL_L1, doors=[(14.40, 15.40, 2.28)])
    B.box('IntWall', 'PKP_Plaster', 11.40, 14.10, 16.15, 16.29, Z_L1 + 0.012, Z_L1 + 0.88)      # Knee wall under pass-through!
    B.box('IntWall', 'PKP_Plaster', 11.40, 14.10, 16.15, 16.29, Z_L1 + 2.08, Z_CEIL_L1 - 0.024) # Header above pass-through!
    B.box('IntTrim', 'PKP_DarkWood', 11.410, 14.090, 16.13, 16.31, Z_L1 + 2.02, Z_L1 + 2.068)    # Pass-through trim header
    B.box('IntFurn', 'PKP_Stainless', 11.38, 14.12, 16.00, 16.44, Z_L1 + 0.892, Z_L1 + 0.955)   # Serving counter shelf!

    # --- L1 GRAND ENTRY FOYER & OPEN OAK STAIRCASE ---
    add_ceiling_light(B, 4.30, 11.55, Z_CEIL_L1, style='chandelier')
    add_stair_flight(B, 5.75, 8.75, 12.50, 14.52, Z_L1, Z_L2, n_steps=16, rise_dir='+U', open_side='-V')
    # Clean enclosed Tudor oak/plaster under-stair spandrel & closet wall closing gap beneath upper steps!
    B.sloped_u('IntWall', 'PKP_Plaster', 6.10, 8.75, 12.56, 12.66, Z_L1 + 0.012, Z_L1 + 0.36, Z_L1 + 0.012, Z_CEIL_L1 - 0.04)
    B.box('IntWall', 'PKP_Plaster', 8.66, 8.76, 12.66, 14.50, Z_L1 + 0.012, Z_CEIL_L1 - 0.04)
    # Dark oak Foyer reception console table + brass table lamp + framed Pi Kappa Phi heritage crest
    B.box('IntFurn', 'PKP_Walnut', 2.40, 3.80, 8.68, 9.22, Z_L1 + 0.72, Z_L1 + 0.78)
    for lu in (2.50, 3.70):
        for lv in (8.76, 9.14):
            B.cyl('IntFurn', 'PKP_Walnut', lu, lv, Z_L1 + 0.008, Z_L1 + 0.715, 0.028, segs=8)
    B.cyl('IntLight', 'PKP_BrassGold', 3.10, 8.95, Z_L1 + 0.786, Z_L1 + 1.18, 0.032, segs=10)
    B.cyl('IntLight', 'PKP_WarmGlow', 3.10, 8.95, Z_L1 + 1.19, Z_L1 + 1.38, 0.14, segs=14)
    B.box('IntFurn', 'PKP_PiKappBlue', 2.45, 3.75, 8.62, 8.66, Z_L1 + 1.55, Z_L1 + 2.45)
    B.box('IntFurn', 'PKP_BrassGold', 2.55, 3.65, 8.67, 8.69, Z_L1 + 1.65, Z_L1 + 2.35)
    # Framed Chapter Composite Portrait Wall on SOLID South Foyer wall (U=5.65..8.25, V=8.62 — 100% clear of doors!)
    B.box('IntFurn', 'PKP_Walnut', 5.65, 8.25, 8.60, 8.66, Z_L1 + 1.25, Z_L1 + 2.40)
    B.box('IntFurn', 'PKP_PiKappBlue', 5.75, 8.15, 8.67, 8.69, Z_L1 + 1.34, Z_L1 + 2.31)
    B.box('IntFurn', 'PKP_BrassGold', 6.25, 7.65, 8.70, 8.715, Z_L1 + 2.12, Z_L1 + 2.24)
    for row in range(3):
        for col in range(8):
            pu = 5.90 + col * 0.285
            pz = Z_L1 + 1.44 + row * 0.22
            B.box('IntFurn', 'PKP_WhiteLinen', pu, pu + 0.18, 8.70, 8.715, pz, pz + 0.16)
    # Dark-walnut baseboard trim along Foyer solid walls (strictly disjoint 10mm off plaster & floor!)
    B.box('IntTrim', 'PKP_DarkWood', 1.92, 3.16, 8.58, 8.61, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 5.44, 8.80, 8.58, 8.61, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 1.92, 3.16, 14.49, 14.52, Z_L1 + 0.014, Z_L1 + 0.13)
    # Entry foyer welcome rug (strictly 6mm above floor & 7mm below furniture legs!)
    B.box('IntFloor', 'PKP_PiKappBlue', 2.40, 4.80, 10.65, 12.45, Z_L1 + 0.006, Z_L1 + 0.011)

    # --- L1 SOUTH FORMAL CHAPTER / GREAT ROOM (U=0.44..10.30, V=0.44..8.48) ---
    # Exposed Dark-Oak Tudor Coffered Ceiling Beams (seated cleanly into flanking plaster walls!)
    for bu in (2.60, 5.45, 7.80):
        B.box('IntTrim', 'PKP_Walnut', bu - 0.10, bu + 0.10, 0.448, 8.422, Z_CEIL_L1 - 0.24, Z_CEIL_L1 - 0.024)
    add_ceiling_light(B, 3.90, 4.45, Z_CEIL_L1, style='chandelier')
    add_ceiling_light(B, 7.60, 4.45, Z_CEIL_L1, style='chandelier')
    # Focal Carved Limestone Fireplace centered on East Wall (U=10.28, V=4.45)!
    add_fireplace(B, 10.26, 4.45, Z_L1)
    # Large Woven Persian Crimson & Antique-Gold Bordered Chapter Area Rug (4 disjoint perimeter gold strips!)
    B.box('IntFloor', 'PKP_PiKappGold', 2.34, 8.36, 1.79, 1.92, Z_L1 + 0.008, Z_L1 + 0.013)
    B.box('IntFloor', 'PKP_PiKappGold', 2.34, 8.36, 6.98, 7.11, Z_L1 + 0.008, Z_L1 + 0.013)
    B.box('IntFloor', 'PKP_PiKappGold', 2.34, 2.47, 1.93, 6.97, Z_L1 + 0.008, Z_L1 + 0.013)
    B.box('IntFloor', 'PKP_PiKappGold', 8.23, 8.36, 1.93, 6.97, Z_L1 + 0.008, Z_L1 + 0.013)
    B.box('IntFloor', 'PKP_CrimsonRug', 2.48, 8.22, 1.93, 6.97, Z_L1 + 0.008, Z_L1 + 0.013)
    # Continuous dark-walnut baseboards wrapping Great Room solid walls (east of front porch cheek wall u=1.44)!
    B.box('IntTrim', 'PKP_DarkWood', 0.48, 10.22, 0.43, 0.46, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 1.48, 3.16, 8.39, 8.42, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 5.44, 10.22, 8.39, 8.42, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 10.23, 10.26, 0.48, 3.15, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 10.23, 10.26, 5.75, 7.56, Z_L1 + 0.014, Z_L1 + 0.13)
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
            B.cyl('IntFurn', 'PKP_Walnut', lu, lv, Z_L1 + 0.018, Z_L1 + 0.415, 0.032, segs=12)
    # Sculpted Classic Upright Chapter Piano & Cushioned Leather Bench (stepped upper/lower case, console legs, music desk, 88 keys & brass pedals!)
    B.box('IntFurn', 'PKP_DarkWood', 7.72, 9.18, 0.62, 1.04, Z_L1 + 0.018, Z_L1 + 1.24)   # Main upper/back soundboard cabinet
    B.box('IntFurn', 'PKP_DarkWood', 7.68, 9.22, 0.60, 1.08, Z_L1 + 1.246, Z_L1 + 1.28)  # Beveled piano top lid
    B.box('IntFurn', 'PKP_DarkWood', 7.74, 9.16, 1.045, 1.18, Z_L1 + 0.018, Z_L1 + 0.67) # Recessed lower toe/pedal box
    B.box('IntFurn', 'PKP_DarkWood', 7.72, 9.18, 1.045, 1.44, Z_L1 + 0.675, Z_L1 + 0.73) # Projecting keybed shelf
    # Twin carved side cheek blocks & front console support legs supporting keybed!
    for lu_p in (7.74, 9.10):
        B.box('IntFurn', 'PKP_DarkWood', lu_p, lu_p + 0.07, 1.045, 1.43, Z_L1 + 0.735, Z_L1 + 0.88)
        B.rod('IntFurn', 'PKP_DarkWood', (lu_p + 0.035, 1.38, Z_L1 + 0.02), (lu_p + 0.035, 1.38, Z_L1 + 0.67), 0.028, 0.024, segs=10)
    # Recessed decorative upper music panel, raised oak music desk rail & sheet music pages
    B.box('IntFurn', 'PKP_Walnut', 7.86, 9.04, 1.045, 1.068, Z_L1 + 0.90, Z_L1 + 1.20)
    B.box('IntFurn', 'PKP_DarkWood', 8.05, 8.85, 1.072, 1.16, Z_L1 + 0.89, Z_L1 + 0.92)
    B.box('IntFurn', 'PKP_WhiteLinen', 8.16, 8.44, 1.074, 1.092, Z_L1 + 0.925, Z_L1 + 1.18)
    B.box('IntFurn', 'PKP_WhiteLinen', 8.46, 8.74, 1.074, 1.092, Z_L1 + 0.925, Z_L1 + 1.18)
    # Crisp ivory & ebony keyboard bed + 3 gleaming brass pedals
    B.box('IntFurn', 'PKP_WhiteLinen', 7.83, 9.07, 1.16, 1.41, Z_L1 + 0.736, Z_L1 + 0.772)
    for ku in np.linspace(7.88, 9.02, 22):
        B.box('IntFurn', 'PKP_Charcoal', ku - 0.011, ku + 0.011, 1.17, 1.30, Z_L1 + 0.778, Z_L1 + 0.796)
    for pu in (8.34, 8.45, 8.56):
        B.box('IntFurn', 'PKP_BrassGold', pu - 0.018, pu + 0.018, 1.185, 1.29, Z_L1 + 0.04, Z_L1 + 0.07)
    # Upholstered leather-top piano bench
    B.box('IntFurn', 'PKP_DarkWood', 8.05, 8.85, 1.56, 1.92, Z_L1 + 0.41, Z_L1 + 0.46)
    B.box('IntFurn', 'PKP_LeatherBrown', 8.07, 8.83, 1.58, 1.90, Z_L1 + 0.466, Z_L1 + 0.505)
    for lu in (8.12, 8.78):
        for lv in (1.62, 1.86):
            B.cyl('IntFurn', 'PKP_DarkWood', lu, lv, Z_L1 + 0.018, Z_L1 + 0.405, 0.022, segs=10)

    # --- L1 NORTH STUDY / LIBRARY LOUNGE (U=0.44..10.30, V=14.62..22.66) ---
    for bu in (2.60, 5.45, 7.80):
        B.box('IntTrim', 'PKP_Walnut', bu - 0.10, bu + 0.10, 14.678, 22.655, Z_CEIL_L1 - 0.24, Z_CEIL_L1 - 0.024)
    add_ceiling_light(B, 3.90, 18.65, Z_CEIL_L1, style='chandelier')
    add_ceiling_light(B, 7.60, 18.65, Z_CEIL_L1, style='chandelier')
    # Bordered Woven Royal-Navy & Gold Library Rug (4 disjoint perimeter gold strips!) + Continuous Baseboards!
    B.box('IntFloor', 'PKP_PiKappGold', 2.34, 8.66, 16.34, 16.47, Z_L1 + 0.008, Z_L1 + 0.013)
    B.box('IntFloor', 'PKP_PiKappGold', 2.34, 8.66, 21.03, 21.16, Z_L1 + 0.008, Z_L1 + 0.013)
    B.box('IntFloor', 'PKP_PiKappGold', 2.34, 2.47, 16.48, 21.02, Z_L1 + 0.008, Z_L1 + 0.013)
    B.box('IntFloor', 'PKP_PiKappGold', 8.53, 8.66, 16.48, 21.02, Z_L1 + 0.008, Z_L1 + 0.013)
    B.box('IntFloor', 'PKP_PiKappBlue', 2.48, 8.52, 16.48, 21.02, Z_L1 + 0.008, Z_L1 + 0.013)
    B.box('IntTrim', 'PKP_DarkWood', 0.48, 10.22, 22.64, 22.67, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 1.48, 3.16, 14.68, 14.71, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 5.44, 10.22, 14.68, 14.71, Z_L1 + 0.014, Z_L1 + 0.13)
    # Floor-to-ceiling stocked Walnut Bookcases along East wall & South wall!
    add_bookcase(B, 10.02, 17.50, Z_L1, length=2.60, height=2.55, yaw_deg=90.0)
    add_bookcase(B, 10.02, 20.60, Z_L1, length=2.40, height=2.55, yaw_deg=90.0)
    add_bookcase(B, 7.20, 14.92, Z_L1, length=2.50, height=2.55, yaw_deg=0.0)
    # Grand Executive Oak Library Study Table (U=3.8..8.0, V=18.0..19.3) + 8 Contoured Oak Chairs + Classic Emerald Banker's Lamps!
    B.box('IntFurn', 'PKP_Oak', 3.80, 8.00, 18.00, 19.30, Z_L1 + 0.72, Z_L1 + 0.78)
    for lu in (4.05, 5.90, 7.75):
        for lv in (18.18, 19.12):
            B.cyl('IntFurn', 'PKP_Oak', lu, lv, Z_L1 + 0.018, Z_L1 + 0.715, 0.042, segs=12)
    for cu_c in (4.50, 5.50, 6.50, 7.50):
        add_wooden_chair(B, cu_c, 17.65, Z_L1, yaw_deg=0.0, mat='PKP_Oak', pad_mat='PKP_LeatherBrown')
        add_wooden_chair(B, cu_c, 19.65, Z_L1, yaw_deg=180.0, mat='PKP_Oak', pad_mat='PKP_LeatherBrown')
    for lu in (4.90, 6.90):
        add_bankers_lamp(B, lu, 18.65, Z_L1 + 0.78, yaw_deg=0.0)
    # Reading Lounge Corner near NW Bay Window (2 leather armchairs + round oak side table)
    add_chesterfield_sofa(B, 2.05, 20.65, Z_L1, length=0.92, yaw_deg=-135.0)
    add_chesterfield_sofa(B, 2.05, 17.20, Z_L1, length=0.92, yaw_deg=-45.0)
    B.cyl('IntFurn', 'PKP_Walnut', 2.05, 18.92, Z_L1 + 0.56, Z_L1 + 0.60, 0.38, segs=20)
    B.cyl('IntFurn', 'PKP_Walnut', 2.05, 18.92, Z_L1 + 0.008, Z_L1 + 0.555, 0.055, segs=14)

    # --- L1 CHAPTER REC / BILLIARDS ROOM (U=10.36..15.86, V=3.56..10.28) ---
    add_pool_table(B, 13.25, 6.55, Z_L1)
    add_ceiling_light(B, 13.25, 6.55, Z_CEIL_L1, style='billiards')
    add_ceiling_light(B, 13.25, 9.20, Z_CEIL_L1, style='flush')
    add_chesterfield_sofa(B, 13.25, 4.35, Z_L1, length=2.40, yaw_deg=0.0)
    # Continuous dark-wood baseboards wrapping Rec Room walls!
    B.box('IntTrim', 'PKP_DarkWood', 10.42, 15.82, 3.55, 3.58, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 11.70, 15.82, 10.19, 10.22, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 15.84, 15.87, 3.60, 10.16, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 10.42, 10.45, 3.60, 4.55, Z_L1 + 0.014, Z_L1 + 0.13)
    # Wall-mounted chapter wide TV screen on North wall of Rec Room (V=10.12)
    B.box('IntFurn', 'PKP_Charcoal', 12.40, 14.35, 10.10, 10.18, Z_L1 + 1.32, Z_L1 + 2.38)
    B.box('IntFurn', 'PKP_Screen', 12.48, 14.27, 10.075, 10.095, Z_L1 + 1.40, Z_L1 + 2.30)
    # Walnut Snack Bar Counter + 3 Bar Stools + Wall-Mounted Pool Cue Rack & Framed Pi Kappa Phi Banner on West Wall!
    B.box('IntFurn', 'PKP_Walnut', 10.48, 11.12, 4.60, 7.10, Z_L1 + 0.01, Z_L1 + 1.02)
    B.box('IntFurn', 'PKP_Granite', 10.46, 11.24, 4.56, 7.14, Z_L1 + 1.026, Z_L1 + 1.08)
    # Wall-mounted walnut cue rack holding 4 cues + triangle rack behind snack bar (U=10.43, V=4.85..5.65)
    B.box('IntFurn', 'PKP_Walnut', 10.42, 10.48, 4.82, 5.62, Z_L1 + 1.24, Z_L1 + 2.32)
    B.box('IntFurn', 'PKP_DarkWood', 10.485, 10.54, 4.84, 5.60, Z_L1 + 1.26, Z_L1 + 1.31)
    B.box('IntFurn', 'PKP_DarkWood', 10.485, 10.54, 4.84, 5.60, Z_L1 + 2.24, Z_L1 + 2.29)
    for cv_q in (4.96, 5.14, 5.32, 5.50):
        B.rod('IntFurn', 'PKP_Oak', (10.515, cv_q, Z_L1 + 1.32), (10.515, cv_q, Z_L1 + 2.24), 0.012, 0.008, segs=8)
    # Framed Royal-Navy & Gold Pi Kappa Phi Chapter Banner Artwork above snack bar (U=10.43, V=5.85..7.05)!
    B.box('IntFurn', 'PKP_Walnut', 10.42, 10.46, 5.85, 7.05, Z_L1 + 1.42, Z_L1 + 2.26)
    B.box('IntFurn', 'PKP_PiKappBlue', 10.466, 10.482, 5.93, 6.97, Z_L1 + 1.50, Z_L1 + 2.18)
    B.box('IntFurn', 'PKP_BrassGold', 10.488, 10.500, 6.02, 6.88, Z_L1 + 1.58, Z_L1 + 2.10)
    B.box('IntFurn', 'PKP_PiKappBlue', 10.506, 10.516, 6.10, 6.80, Z_L1 + 1.66, Z_L1 + 2.02)
    for sv in (5.05, 5.85, 6.65):
        B.cyl('IntFurn', 'PKP_Charcoal', 11.58, sv, Z_L1 + 0.008, Z_L1 + 0.72, 0.028, segs=10)
        B.cyl('IntFurn', 'PKP_LeatherBrown', 11.58, sv, Z_L1 + 0.725, Z_L1 + 0.79, 0.19, segs=18)

    # --- L1 GUEST POWDER ROOM & REAR EGRESS STAIR ---
    B.cyl('IntFurn', 'PKP_WhitePorcelain', 12.90, 10.85, Z_L1 + 0.012, Z_L1 + 0.42, 0.18, segs=14)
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
    # Continuous dark-wood baseboards wrapping Dining Room walls + framed heritage wall artwork!
    B.box('IntTrim', 'PKP_DarkWood', 10.42, 13.45, 13.04, 13.07, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 15.05, 15.82, 13.04, 13.07, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 10.42, 14.35, 16.11, 16.14, Z_L1 + 0.014, Z_L1 + 0.13)
    B.box('IntTrim', 'PKP_DarkWood', 15.84, 15.87, 13.08, 16.10, Z_L1 + 0.014, Z_L1 + 0.13)
    # Framed Purdue / Pi Kappa Phi chapter heritage painting on South Dining wall (V=13.08, U=11.40..12.95)
    B.box('IntFurn', 'PKP_Walnut', 11.40, 12.95, 13.05, 13.09, Z_L1 + 1.45, Z_L1 + 2.30)
    B.box('IntFurn', 'PKP_PiKappBlue', 11.49, 12.86, 13.096, 13.112, Z_L1 + 1.53, Z_L1 + 2.22)
    B.box('IntFurn', 'PKP_PiKappGold', 11.62, 12.73, 13.118, 13.130, Z_L1 + 1.65, Z_L1 + 2.10)
    # Two Long Solid-Oak Chapter Banquet Tables w/ Royal-Navy Runners, Porcelain Dinner Plates, Flatware & Glasses!
    for tc_u in (12.15, 14.55):
        B.box('IntFurn', 'PKP_Oak', tc_u - 0.56, tc_u + 0.56, 13.45, 15.55, Z_L1 + 0.72, Z_L1 + 0.78)
        B.box('IntFurn', 'PKP_PiKappBlue', tc_u - 0.16, tc_u + 0.16, 13.50, 15.50, Z_L1 + 0.786, Z_L1 + 0.794)  # Navy runner
        B.cyl('IntFurn', 'PKP_BrassGold', tc_u, 14.50, Z_L1 + 0.800, Z_L1 + 0.86, 0.08, segs=14)               # Centerpiece bowl
        for lu in (tc_u - 0.44, tc_u + 0.44):
            for lv in (13.60, 15.40):
                B.cyl('IntFurn', 'PKP_Oak', lu, lv, Z_L1 + 0.008, Z_L1 + 0.715, 0.036, segs=12)
        for cv_c in (13.85, 14.50, 15.15):
            add_wooden_chair(B, tc_u - 0.84, cv_c, Z_L1, yaw_deg=-90.0, mat='PKP_Oak', pad_mat='PKP_PiKappBlue')
            add_wooden_chair(B, tc_u + 0.84, cv_c, Z_L1, yaw_deg=90.0, mat='PKP_Oak', pad_mat='PKP_PiKappBlue')
            # Porcelain dinner plates + water goblets + stainless flatware at each of the 12 place settings!
            for sgn_p in (-1, 1):
                pu_p = tc_u + sgn_p * 0.36
                B.cyl('IntFurn', 'PKP_WhitePorcelain', pu_p, cv_c, Z_L1 + 0.786, Z_L1 + 0.802, 0.125, segs=16)
                B.cyl('IntFurn', 'PKP_IntGlass', pu_p - sgn_p * 0.10, cv_c + 0.175, Z_L1 + 0.786, Z_L1 + 0.895, 0.032, segs=12)
                B.box('IntFurn', 'PKP_Stainless', pu_p - 0.06, pu_p + 0.06, cv_c - 0.17, cv_c - 0.155, Z_L1 + 0.786, Z_L1 + 0.792)

    # --- L1 COMMERCIAL HOUSE KITCHEN (U=10.36..15.86, V=16.24..19.55) ---
    add_ceiling_light(B, 12.20, 17.90, Z_CEIL_L1, radius=0.22)
    add_ceiling_light(B, 14.50, 17.90, Z_CEIL_L1, radius=0.22)
    # Sanitary dark cove baseboards along Kitchen perimeter walls (clear of stainless cooler!)
    B.box('IntTrim', 'PKP_Charcoal', 11.58, 14.35, 16.30, 16.32, Z_L1 + 0.014, Z_L1 + 0.11)
    B.box('IntTrim', 'PKP_Charcoal', 10.42, 15.82, 19.53, 19.56, Z_L1 + 0.014, Z_L1 + 0.11)
    # Detailed 6-Burner Commercial Gas Range w/ Cast-Iron Spider Grates, Front Bullnose Rail, Oven Doors & Ducted Exhaust Hood!
    B.box('IntFurn', 'PKP_Stainless', 10.46, 11.38, 17.10, 19.25, Z_L1 + 0.018, Z_L1 + 0.90)
    B.box('IntFurn', 'PKP_Charcoal', 10.54, 11.30, 17.18, 19.16, Z_L1 + 0.906, Z_L1 + 0.935)
    B.rod('IntFurn', 'PKP_Stainless', (11.46, 17.12, Z_L1 + 0.89), (11.46, 19.23, Z_L1 + 0.89), 0.018, 0.018, segs=12)  # Front bullnose rail
    # 6 Authentic Square Cast-Iron Spider Grates (frame + crossed cast-iron bars over burner rings!)
    for bv in (17.52, 18.18, 18.84):
        for bu in (10.74, 11.10):
            B.cyl('IntFurn', 'PKP_DarkBronze', bu, bv, Z_L1 + 0.940, Z_L1 + 0.960, 0.082, segs=14)
            # Outer square grate rim + crossed spider bars
            B.box('IntFurn', 'PKP_Charcoal', bu - 0.145, bu + 0.145, bv - 0.145, bv - 0.125, Z_L1 + 0.942, Z_L1 + 0.978)
            B.box('IntFurn', 'PKP_Charcoal', bu - 0.145, bu + 0.145, bv + 0.125, bv + 0.145, Z_L1 + 0.942, Z_L1 + 0.978)
            B.box('IntFurn', 'PKP_Charcoal', bu - 0.145, bu - 0.125, bv - 0.120, bv + 0.120, Z_L1 + 0.942, Z_L1 + 0.978)
            B.box('IntFurn', 'PKP_Charcoal', bu + 0.125, bu + 0.145, bv - 0.120, bv + 0.120, Z_L1 + 0.942, Z_L1 + 0.978)
            B.box('IntFurn', 'PKP_Charcoal', bu - 0.120, bu + 0.120, bv - 0.014, bv + 0.014, Z_L1 + 0.966, Z_L1 + 0.982)
            B.box('IntFurn', 'PKP_Charcoal', bu - 0.014, bu + 0.014, bv - 0.120, bv + 0.120, Z_L1 + 0.966, Z_L1 + 0.982)
    for ov0, ov1 in [(17.20, 18.12), (18.22, 19.14)]:
        B.box('IntFurn', 'PKP_Charcoal', 11.39, 11.41, ov0, ov1, Z_L1 + 0.14, Z_L1 + 0.72)
        B.rod('IntFurn', 'PKP_Stainless', (11.46, ov0 + 0.12, Z_L1 + 0.64), (11.46, ov1 - 0.12, Z_L1 + 0.64), 0.016, 0.016, segs=10)
    for kv in np.linspace(17.28, 19.06, 8):
        B.cyl('IntFurn', 'PKP_CrimsonRug', 11.40, kv, Z_L1 + 0.78, Z_L1 + 0.84, 0.022, segs=12)
    # Stainless wall backsplash, commercial exhaust hood w/ angled baffle filters & FULL CEILING EXHAUST DUCT!
    B.box('IntFurn', 'PKP_Stainless', 10.44, 10.47, 17.06, 19.28, Z_L1 + 0.92, Z_L1 + 2.06)
    B.box('IntFurn', 'PKP_Stainless', 10.46, 11.55, 17.00, 19.35, Z_L1 + 2.08, Z_L1 + 2.68)
    B.box('IntFurn', 'PKP_SilverMetal', 10.52, 11.42, 17.10, 19.25, Z_L1 + 2.04, Z_L1 + 2.07)
    B.box('IntFurn', 'PKP_Stainless', 10.62, 11.36, 17.78, 18.58, Z_L1 + 2.688, Z_CEIL_L1 - 0.020)  # Ceiling exhaust duct!
    # Detailed Commercial Stainless Reach-In Refrigerator (dual door panels, rubber gasket grooves, temp readout, handles & compressor vent!)
    B.box('IntFurn', 'PKP_Stainless', 10.46, 11.52, 16.32, 17.02, Z_L1 + 0.018, Z_L1 + 2.28)
    B.box('IntFurn', 'PKP_Charcoal', 11.525, 11.545, 16.36, 16.98, Z_L1 + 0.06, Z_L1 + 0.34)       # Lower compressor louver vent
    B.box('IntFurn', 'PKP_Stainless', 11.526, 11.555, 16.36, 16.98, Z_L1 + 0.38, Z_L1 + 1.24)      # Lower freezer door panel
    B.box('IntFurn', 'PKP_Stainless', 11.526, 11.555, 16.36, 16.98, Z_L1 + 1.28, Z_L1 + 2.16)      # Upper cooler door panel
    B.box('IntFurn', 'PKP_Screen', 11.530, 11.545, 16.60, 16.74, Z_L1 + 2.19, Z_L1 + 2.24)         # Digital temp gauge
    B.rod('IntFurn', 'PKP_Charcoal', (11.59, 16.88, Z_L1 + 1.36), (11.59, 16.88, Z_L1 + 1.86), 0.018, 0.018, segs=10)
    B.rod('IntFurn', 'PKP_Charcoal', (11.59, 16.88, Z_L1 + 0.68), (11.59, 16.88, Z_L1 + 1.14), 0.018, 0.018, segs=10)
    # 2-Tier Stainless Upper Commercial Wall Shelving along North Kitchen Wall (U=11.75..12.85, V=19.22..19.54) w/ stacked plates & bowls!
    for sz_sh in (Z_L1 + 1.56, Z_L1 + 1.98):
        B.box('IntFurn', 'PKP_Stainless', 11.72, 12.68, 19.22, 19.54, sz_sh, sz_sh + 0.032)
        for bu_s in (11.82, 12.58):
            B.rod('IntFurn', 'PKP_Stainless', (bu_s, 19.52, sz_sh - 0.16), (bu_s, 19.26, sz_sh), 0.010, 0.010, segs=8)
    for pu_s in (11.94, 12.24, 12.50):
        B.cyl('IntFurn', 'PKP_WhitePorcelain', pu_s, 19.38, Z_L1 + 1.60, Z_L1 + 1.72, 0.115, segs=18)
    B.cyl('IntFurn', 'PKP_Stainless', 12.05, 19.38, Z_L1 + 2.02, Z_L1 + 2.18, 0.13, segs=20)
    B.cyl('IntFurn', 'PKP_Stainless', 12.42, 19.38, Z_L1 + 2.02, Z_L1 + 2.15, 0.11, segs=20)
    # Center Stainless Steel Prep Island Table + cutting board & MIRROR-SMOOTH Detailed Stock Pot w/ Lid & Handles!
    B.box('IntFurn', 'PKP_Stainless', 12.45, 14.35, 17.50, 18.45, Z_L1 + 0.86, Z_L1 + 0.92)
    B.box('IntFurn', 'PKP_Oak', 12.65, 13.35, 17.68, 18.26, Z_L1 + 0.928, Z_L1 + 0.955)
    # Mirror-smooth 36-segment welded stainless stock pot + rolled lip + domed lid + center knob + twin side loop handles!
    B.cyl('IntFurn', 'PKP_Stainless', 13.85, 17.98, Z_L1 + 0.928, Z_L1 + 1.22, 0.155, segs=36)
    B.cyl('IntFurn', 'PKP_Stainless', 13.85, 17.98, Z_L1 + 1.222, Z_L1 + 1.238, 0.164, segs=36)
    B.cyl('IntFurn', 'PKP_Stainless', 13.85, 17.98, Z_L1 + 1.240, Z_L1 + 1.258, 0.140, segs=32)
    B.rod('IntFurn', 'PKP_Stainless', (13.80, 17.98, Z_L1 + 1.288), (13.90, 17.98, Z_L1 + 1.288), 0.011, 0.011, segs=10)
    B.cyl('IntFurn', 'PKP_Stainless', 13.81, 17.98, Z_L1 + 1.258, Z_L1 + 1.288, 0.010, segs=8)
    B.cyl('IntFurn', 'PKP_Stainless', 13.89, 17.98, Z_L1 + 1.258, Z_L1 + 1.288, 0.010, segs=8)
    for sgn_h in (-1, 1):
        B.rod('IntFurn', 'PKP_Stainless', (13.85 + sgn_h * 0.155, 17.93, Z_L1 + 1.15), (13.85 + sgn_h * 0.195, 17.93, Z_L1 + 1.15), 0.010, 0.010, segs=8)
        B.rod('IntFurn', 'PKP_Stainless', (13.85 + sgn_h * 0.155, 18.03, Z_L1 + 1.15), (13.85 + sgn_h * 0.195, 18.03, Z_L1 + 1.15), 0.010, 0.010, segs=8)
        B.rod('IntFurn', 'PKP_Stainless', (13.85 + sgn_h * 0.195, 17.93, Z_L1 + 1.15), (13.85 + sgn_h * 0.195, 18.03, Z_L1 + 1.15), 0.010, 0.010, segs=8)
    B.box('IntFurn', 'PKP_Stainless', 12.55, 14.25, 17.60, 18.35, Z_L1 + 0.24, Z_L1 + 0.28)
    for lu in (12.56, 14.24):
        for lv in (17.60, 18.35):
            B.cyl('IntFurn', 'PKP_Stainless', lu, lv, Z_L1 + 0.018, Z_L1 + 0.855, 0.025, segs=12)
    # Commercial Triple-Basin Stainless Sink Counter along East Wall w/ Gooseneck Pre-Rinse Sprayer!
    B.box('IntFurn', 'PKP_Stainless', 15.05, 15.80, 16.50, 19.35, Z_L1 + 0.018, Z_L1 + 0.88)
    B.cyl('IntFurn', 'PKP_Stainless', 15.66, 17.92, Z_L1 + 0.89, Z_L1 + 1.56, 0.022, segs=12)
    B.rod('IntFurn', 'PKP_Stainless', (15.66, 17.92, Z_L1 + 1.56), (15.32, 17.92, Z_L1 + 1.44), 0.016, 0.014, segs=10)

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
    # East Corridor Wall (U=7.18) separating Corridor from 2F Study Lounge (V=3.32..10.28) & Quiet Computer Room (V=14.62..19.78)
    add_int_wall_u(B, 7.18, 3.38, 10.28, Z_L2, Z_CEIL_L2, doors=[(7.90, 9.40, 2.40)])
    add_int_wall_u(B, 7.18, 14.62, 19.72, Z_L2, Z_CEIL_L2, doors=[(15.50, 17.00, 2.40)])
    # Full 3-Sided Wrap-Around Grand Stairwell Oak/Walnut Safety Balustrade Guardrail (South, West & North open edges!)
    B.box('IntStair', 'PKP_Walnut', 5.56, 8.80, 12.36, 12.44, Z_L2 + 0.94, Z_L2 + 1.00)  # South handrail
    B.box('IntStair', 'PKP_Walnut', 5.56, 8.80, 14.56, 14.64, Z_L2 + 0.94, Z_L2 + 1.00)  # North handrail (visible from Foyer!)
    B.box('IntStair', 'PKP_Walnut', 5.56, 5.64, 12.44, 14.56, Z_L2 + 0.94, Z_L2 + 1.00)  # West handrail
    # Corner solid walnut newel posts at all 4 stairwell guardrail corners (strictly clear of U=8.85 stairwell wall!)
    for nu, nv in [(5.60, 12.40), (8.78, 12.40), (5.60, 14.60), (8.78, 14.60)]:
        B.box('IntStair', 'PKP_Walnut', nu - 0.055, nu + 0.055, nv - 0.055, nv + 0.055, Z_L2 + 0.014, Z_L2 + 1.05)
    for bu in np.linspace(5.78, 8.62, 12):
        B.cyl('IntStair', 'PKP_DarkWood', bu, 12.40, Z_L2 + 0.014, Z_L2 + 0.935, 0.018, segs=10)
        B.cyl('IntStair', 'PKP_DarkWood', bu, 14.60, Z_L2 + 0.014, Z_L2 + 0.935, 0.018, segs=10)
    for bv in np.linspace(12.60, 14.40, 8):
        B.cyl('IntStair', 'PKP_DarkWood', 5.60, bv, Z_L2 + 0.014, Z_L2 + 0.935, 0.018, segs=10)
    # Crisp dark-oak stairwell ceiling fascia skirt trimming the open L2 slab cutout (8mm clear of concrete slab!)
    B.box('IntTrim', 'PKP_DarkWood', 5.56, 8.84, 14.586, 14.612, 3.352, 3.588)
    B.box('IntTrim', 'PKP_DarkWood', 5.56, 8.84, 12.408, 12.434, 3.352, 3.588)
    B.box('IntTrim', 'PKP_DarkWood', 5.558, 5.584, 12.44, 14.58, 3.352, 3.588)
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
    # L3 West Knee-Walls tucked strictly BELOW lowered West roof slope (Z_roof(2.15)=8.17, underside=7.95 -> cap at 7.62!)
    add_int_wall_u(B, 2.15, 5.06, 8.55, Z_L3, 7.62)
    add_int_wall_u(B, 2.15, 14.55, 18.04, Z_L3, 7.62)
    # South & North Front Gable knee-walls (tucked strictly below gable roof slope!)
    for kv in (2.00, 4.64, 18.46, 21.10):
        add_int_wall_v(B, kv, 0.44, 5.36, Z_L3, 8.50)
    # South & North Cross-Gable knee-walls (U=6.36 & U=8.60, capped at 8.42 strictly below Z_CG_RIDGE=9.90 roof slopes!)
    for ku in (6.36, 8.60):
        add_int_wall_u(B, ku, 0.44, 3.54, Z_L3, 8.42)
        add_int_wall_u(B, ku, 19.56, 22.66, Z_L3, 8.42)

    # L3 Main Spine Corridor Walls (U=5.45 & U=11.96) — ends capped at 8.50 strictly BELOW Front Gable roof slopes!
    add_int_wall_u(B, 5.45, 2.00, 2.50, Z_L3, 8.50)
    add_int_wall_u(B, 5.45, 2.50, 20.60, Z_L3, Z_CEIL_L3, doors=[
        (2.85, 3.75, 1.72),  # Suite 304 (South Front Gable)
        (9.00, 9.90, 2.15),  # Suite 301 (South Barrel Dormer)
        (11.10, 12.00, 2.15),  # Suite 302 (Center Barrel Dormer)
        (13.20, 14.10, 2.15),  # Suite 303 (North Barrel Dormer)
        (19.35, 20.25, 1.72),  # Suite 305 (North Front Gable)
    ])
    add_int_wall_u(B, 5.45, 20.60, 21.10, Z_L3, 8.50)
    # Full-height sloped privacy partitions between the 3 Barrel Dormer Suites meeting flush sloped ceiling seamlessly!
    for pv in (8.42, 10.50, 12.60, 14.68):
        B.sloped_u('IntWall', 'PKP_Plaster', 2.15, 4.12, pv - 0.07, pv + 0.07, Z_L3 + 0.012, 7.86, Z_L3 + 0.012, Z_CEIL_L3 - 0.016)
        add_int_wall_v(B, pv, 4.12, 5.42, Z_L3, Z_CEIL_L3)
    # 100% SEALED Flush White-Plastered Barrel-Dormer Window Alcoves & Sloped Bedroom Ceilings (ZERO dark shingles or gaps!)
    for dvc, sv0, sv1 in ((9.45, 8.42, 10.50), (11.55, 10.50, 12.60), (13.65, 12.60, 14.68)):
        # Continuous white plaster alcove side cheeks rising past vault springline (8.731 -> 8.750, ZERO gap!)
        B.box('IntWall', 'PKP_Plaster', 0.14, 2.15, dvc - 0.708, dvc - 0.652, Z_L3 + 0.012, 8.750)
        B.box('IntWall', 'PKP_Plaster', 0.14, 2.15, dvc + 0.652, dvc + 0.708, Z_L3 + 0.012, 8.750)
        # White plaster under-window apron wall sealing raw exterior stone behind the dormer study desk!
        B.box('IntWall', 'PKP_Plaster', 0.14, 0.20, dvc - 0.650, dvc + 0.650, Z_L3 + 0.012, 7.55)
        # Continuous flush knee-walls closing left & right of dormer alcove up to exact sloped ceiling line (Z=7.86)!
        B.box('IntWall', 'PKP_Plaster', 2.10, 2.18, dvc - 0.980, dvc - 0.652, Z_L3 + 0.012, 7.86)
        B.box('IntWall', 'PKP_Plaster', 2.10, 2.18, dvc + 0.652, dvc + 0.980, Z_L3 + 0.012, 7.86)
        # Continuous upper cheek closures (u=2.15..3.47) sealing barrel vault edge (Z=8.731) seamlessly down to sloped ceiling!
        B.sloped_u('IntWall', 'PKP_Plaster', 2.15, 3.47, dvc - 0.708, dvc - 0.652, 7.86, 8.750, 8.730, 8.750)
        B.sloped_u('IntWall', 'PKP_Plaster', 2.15, 3.47, dvc + 0.652, dvc + 0.708, 7.86, 8.750, 8.730, 8.750)
        # 100% Flush PKP_Plaster sloped bedroom ceiling strictly BELOW West roof underside (7.86 @ u=2.15 -> 9.18 @ u=4.12)!
        # Uses SAME material as walls & barrel vault (PKP_Plaster) -> ZERO seam gaps, ZERO dark slivers, 0 SAT overlaps!
        for fv0, fv1 in [(dvc - 0.980, dvc - 0.650), (dvc + 0.650, dvc + 0.980)]:
            B.sloped_slab('IntWall', 'PKP_Plaster', [
                (2.15, fv0, 7.86), (4.12, fv0, Z_CEIL_L3),
                (4.12, fv1, Z_CEIL_L3), (2.15, fv1, 7.86)
            ], thick=0.04)
        # Continuous baseboards along L3 barrel-dormer suite side walls (strictly clear of U=2.22 knee walls & partition faces!)
        B.box('IntTrim', 'PKP_DarkWood', 2.25, 5.35, sv0 + 0.082, sv0 + 0.104, Z_L3 + 0.014, Z_L3 + 0.12)
        B.box('IntTrim', 'PKP_DarkWood', 2.25, 5.35, sv1 - 0.104, sv1 - 0.082, Z_L3 + 0.014, Z_L3 + 0.12)
        # Built-in Dormer Window Study Desk facing Grant Street + classic banker's lamp!
        B.box('IntFurn', 'PKP_Oak', 0.22, 0.88, dvc - 0.64, dvc + 0.64, Z_L3 + 0.72, Z_L3 + 0.77)
        add_bankers_lamp(B, 0.45, dvc + 0.42, Z_L3 + 0.77, yaw_deg=-90.0)
        add_wooden_chair(B, 1.25, dvc, Z_L3, yaw_deg=-90.0, mat='PKP_Oak', pad_mat='PKP_PiKappBlue')
    # Cross-Gable Suite Doors (V=3.54 & V=19.56)
    add_int_wall_v(B, 3.54, 6.36, 8.60, Z_L3, 8.42, doors=[(7.00, 7.90, 1.66)])
    add_int_wall_v(B, 19.56, 6.36, 8.60, Z_L3, 8.42, doors=[(7.00, 7.90, 1.66)])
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
        add_ceiling_light(B, 4.55, svc, Z_CEIL_L3, radius=0.15)
        add_dorm_bed(B, 3.65, sv0 + 0.74, Z_L3, yaw_deg=0.0, bunk=False, blanket_mat='PKP_PiKappBlue')
        add_wardrobe(B, 4.75, sv1 - 0.36, Z_L3, yaw_deg=180.0)

    # Furnish Twin Front Gable Attic Suites (304 & 305) & Twin Cross-Gable Attic Suites (306 & 307)!
    add_dorm_suite_furniture(B, 0.50, 5.32, 2.16, 4.16, Z_L3, 8.50, door_side='E', bunk=False)
    add_dorm_suite_furniture(B, 0.50, 5.32, 18.68, 20.62, Z_L3, 8.50, door_side='E', bunk=False)
    add_dorm_suite_furniture(B, 6.42, 8.18, 0.52, 3.38, Z_L3, 8.42, door_side='N', bunk=False)
    add_dorm_suite_furniture(B, 6.42, 8.18, 19.72, 22.58, Z_L3, 8.42, door_side='S', bunk=False)

    # Furnish 4 Full-Height East Wing Dorm Suites (308..311) + 3F Gang Bathroom + Upper Study Commons!
    add_dorm_suite_furniture(B, 12.00, 15.86, 3.56, 7.16, Z_L3, Z_CEIL_L3, door_side='W', bunk=True)
    add_dorm_suite_furniture(B, 12.00, 15.86, 7.24, 10.26, Z_L3, Z_CEIL_L3, door_side='W', bunk=True)
    add_dorm_suite_furniture(B, 12.00, 15.86, 12.98, 15.86, Z_L3, Z_CEIL_L3, door_side='W', bunk=True)
    add_dorm_suite_furniture(B, 12.00, 15.86, 15.94, 19.55, Z_L3, Z_CEIL_L3, door_side='W', bunk=True)
    add_gang_bathroom(B, 12.36, 15.86, 10.34, 12.90, Z_L3, Z_CEIL_L3)
    # 3F Upper Lounge (South Commons: crimson rug, leather sofa + 2 armchairs + walnut coffee table + bookcase!)
    B.box('IntFloor', 'PKP_CrimsonRug', 7.35, 10.35, 5.10, 9.40, Z_L3 + 0.006, Z_L3 + 0.011)
    add_chesterfield_sofa(B, 9.55, 7.25, Z_L3, length=2.15, yaw_deg=90.0)
    add_chesterfield_sofa(B, 8.40, 5.65, Z_L3, length=0.92, yaw_deg=0.0)
    add_chesterfield_sofa(B, 8.40, 8.85, Z_L3, length=0.92, yaw_deg=180.0)
    B.box('IntFurn', 'PKP_Walnut', 8.05, 8.85, 6.55, 7.95, Z_L3 + 0.42, Z_L3 + 0.47)
    for lu in (8.16, 8.74):
        for lv in (6.65, 7.85):
            B.cyl('IntFurn', 'PKP_Walnut', lu, lv, Z_L3 + 0.018, Z_L3 + 0.415, 0.028, segs=8)
    # 3F Chapter Archive & Group Study Commons (North Commons: navy rug, 6-chair oak study table + banker's lamps + twin bookcases!)
    B.box('IntFloor', 'PKP_PiKappBlue', 7.35, 10.45, 13.70, 18.40, Z_L3 + 0.006, Z_L3 + 0.011)
    B.box('IntFurn', 'PKP_Oak', 8.15, 9.45, 14.40, 17.60, Z_L3 + 0.72, Z_L3 + 0.78)
    for lu in (8.32, 9.28):
        for lv in (14.60, 17.40):
            B.cyl('IntFurn', 'PKP_Oak', lu, lv, Z_L3 + 0.018, Z_L3 + 0.715, 0.036, segs=10)
    for cv_c in (14.95, 16.00, 17.05):
        add_wooden_chair(B, 7.80, cv_c, Z_L3, yaw_deg=-90.0, mat='PKP_Oak', pad_mat='PKP_PiKappBlue')
        add_wooden_chair(B, 9.80, cv_c, Z_L3, yaw_deg=90.0, mat='PKP_Oak', pad_mat='PKP_PiKappBlue')
    add_bankers_lamp(B, 8.80, 16.00, Z_L3 + 0.78, yaw_deg=90.0)
    add_bookcase(B, 11.40, 17.40, Z_L3, length=1.80, height=2.20, yaw_deg=90.0)


# ---------------------------------------------------------------------------
# Calibrated Native Cycles Interior Area Lights (100% Native, Invisible to Camera/Glossy!)
# ---------------------------------------------------------------------------
def add_native_lights(coll):
    light_specs = [
        # Level 1 Warm Residential & Chapter Lights (Great Room & Library lights strictly BELOW walnut beams at Z=3.04!)
        ('L1_Foyer',        4.50, 11.55, 3.16, 2.2, 2.8, 220, (1.0, 0.94, 0.84)),
        ('L1_GreatRoom_W',  3.90,  4.45, 3.04, 3.0, 3.6, 360, (1.0, 0.92, 0.80)),
        ('L1_GreatRoom_E',  7.50,  4.45, 3.04, 2.6, 3.6, 320, (1.0, 0.92, 0.80)),
        ('L1_FireGlow',     9.75,  4.45, 0.85, 0.5, 0.8,  85, (1.0, 0.52, 0.16)),
        ('L1_Library_W',    3.90, 18.65, 3.04, 3.0, 3.6, 340, (1.0, 0.93, 0.82)),
        ('L1_Library_E',    7.50, 18.65, 3.04, 2.6, 3.6, 300, (1.0, 0.93, 0.82)),
        ('L1_RecRoom',     13.25,  6.70, 3.16, 3.2, 3.8, 340, (1.0, 0.94, 0.84)),
        ('L1_Dining',      13.35, 14.60, 3.16, 3.2, 2.2, 300, (1.0, 0.92, 0.80)),
        ('L1_Kitchen',     13.20, 17.90, 3.16, 3.2, 2.2, 340, (0.98, 0.98, 0.96)),
        ('L1_RearHall',    13.20, 11.65, 3.16, 2.4, 1.2, 120, (1.0, 0.95, 0.88)),
        # Level 2 Dormitory Suites, Alcove, Corridor & Gang Bathroom (incl. Room 203 L2_WMid_N!)
        ('L2_FrontAlcove',  2.50, 11.55, 6.22, 2.6, 3.2, 240, (1.0, 0.94, 0.84)),
        ('L2_Corr_S',       6.18,  6.80, 6.22, 1.2, 4.5, 160, (1.0, 0.95, 0.86)),
        ('L2_Corr_N',       6.18, 16.50, 6.22, 1.2, 4.5, 160, (1.0, 0.95, 0.86)),
        ('L2_SW_Suites',    2.80,  3.20, 6.22, 2.8, 4.2, 240, (1.0, 0.94, 0.85)),
        ('L2_South_Ctr',    7.75,  1.85, 6.22, 2.4, 1.8, 170, (1.0, 0.94, 0.85)),
        ('L2_WMid_S',       2.80,  7.30, 6.22, 2.4, 1.8, 160, (1.0, 0.94, 0.85)),
        ('L2_WMid_N',       2.80, 15.80, 6.22, 2.4, 1.8, 160, (1.0, 0.94, 0.85)),
        ('L2_NW_Suites',    2.80, 19.80, 6.22, 2.8, 4.2, 240, (1.0, 0.94, 0.85)),
        ('L2_North_Ctr',    7.75, 21.25, 6.22, 2.4, 1.8, 170, (1.0, 0.94, 0.85)),
        ('L2_SE_Suites',   13.90,  6.80, 6.22, 2.4, 4.8, 260, (1.0, 0.94, 0.85)),
        ('L2_NE_Suites',   13.90, 16.20, 6.22, 2.4, 4.8, 260, (1.0, 0.94, 0.85)),
        ('L2_GangBath',    14.10, 11.62, 6.22, 2.4, 1.8, 220, (0.98, 0.99, 1.00)),
        ('L2_StudyLge',     8.75,  6.80, 6.22, 2.2, 3.8, 180, (1.0, 0.94, 0.85)),
        ('L2_StudyComp',    8.75, 17.10, 6.22, 2.2, 3.4, 180, (1.0, 0.94, 0.85)),
        # Level 3 Barrel-Dormer Suites, Gable Suites & East Wing Dorms (strictly below roof & ceiling envelopes!)
        ('L3_Dormer_S',     4.45,  9.45, 8.96, 1.4, 1.4, 150, (1.0, 0.94, 0.84)),
        ('L3_Dormer_C',     4.45, 11.55, 8.96, 1.4, 1.4, 150, (1.0, 0.94, 0.84)),
        ('L3_Dormer_N',     4.45, 13.65, 8.96, 1.4, 1.4, 150, (1.0, 0.94, 0.84)),
        ('L3_Gable_S',      3.00,  3.32, 8.32, 2.6, 1.8, 170, (1.0, 0.94, 0.84)),
        ('L3_Gable_N',      3.00, 19.78, 8.32, 2.6, 1.8, 170, (1.0, 0.94, 0.84)),
        ('L3_Cross_S',      7.48,  2.00, 8.26, 1.8, 1.8, 150, (1.0, 0.94, 0.84)),
        ('L3_Cross_N',      7.48, 21.10, 8.26, 1.8, 1.8, 150, (1.0, 0.94, 0.84)),
        ('L3_Corr',         7.80, 11.55, 8.96, 2.2, 6.0, 220, (1.0, 0.94, 0.85)),
        ('L3_SE_Suites',   13.90,  6.80, 8.96, 2.4, 4.8, 250, (1.0, 0.94, 0.85)),
        ('L3_NE_Suites',   13.90, 16.20, 8.96, 2.4, 4.8, 250, (1.0, 0.94, 0.85)),
        ('L3_GangBath',    14.10, 11.62, 8.96, 2.4, 1.8, 210, (0.98, 0.99, 1.00)),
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
        lo.visible_transmission = False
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
    coll['second_pass_revision'] = 'r03'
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
