"""Second-pass architectural builder for Islamic Society of Greater Lafayette (ISGL).

Rank 87 | 1022 First Street (NE corner of N. Russell St. & First St.), West Lafayette, IN
Asset ID   : massing_islamic_societyof_greater_lafayette_0130012
Collection : Asset_massing_islamic_societyof_greater_lafayette_0130012
Scene      : Building_massing_islamic_societyof_greater_lafayette_0130012
Placement  : Identity in campus world space (exact 11-vertex Purdue GIS FID 771 footprint)

Verified against April 2026 leaf-off Street View (6 angles), Esri z20/z19 aerials,
Indiana orthophoto, Home of Purdue archival photo, and masjidisgl.org facility records.
100% portable procedural PBR + 2 packed self-contained PNG graphics, zero external links,
100% native Cycles interior illumination (invisible camera/glossy/transmission lights),
and zero exact 2D-clipped diff-material SAT coplanar overlaps.
"""
import math
import os
import bpy
import numpy as np
from mathutils import Vector

ASSET_ID = 'massing_islamic_societyof_greater_lafayette_0130012'
COLL_NAME = f'Asset_{ASSET_ID}'
SCENE_NAME = f'Building_{ASSET_ID}'
OUTPUT_BLEND = os.path.join('modular', 'buildings', f'{ASSET_ID}.blend')
TEX_DIR = os.path.join('audit', ASSET_ID, 'second_pass', 'textures')

# Exact orthogonal UV frame anchored at SW corner v01 of Purdue GIS FID 771 (campus world meters)
# +U = East along First St South facade (0.00..22.25m); +V = North along Russell St West facade (0.00..21.10m)
OX, OY = -441.815911, -224.345195
UX, UY = 0.999556, -0.029810
VX, VY = 0.029810, 0.999556
ANG_U = math.atan2(UY, UX)

# Exact GIS FID 771 Footprint Datums (UV meters)
U_W, U_E = 0.000, 22.245
V_S, V_N = 0.000, 21.120
U_N_END = 11.120   # v03 North wall east end -> start of 45-deg Qibla diagonal
V_E_END = 10.043   # v10 East wall north end -> start of 45-deg Qibla diagonal
QIBLA_SUM = 32.265 # Exact 45-deg NE Qibla wall line: U + V = 32.265 (facing 51 deg NE toward Mecca)

# Vertical Datums (meters above grade Z = 0.000)
Z_L1 = 0.14
Z_CEIL_L1 = 3.35
Z_L2 = 3.60
Z_CEIL_L2 = 6.45
Z_EAVE_MAIN = 6.55
Z_PEAK_MAIN = 9.45
Z_EAVE_ANNEX = 4.35
Z_RIDGE_ANNEX = 6.75
WALL_T = 0.36


def uvz_to_world(u, v, z):
    return (OX + u * UX + v * VX, OY + u * UY + v * VY, z)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    return coll


# ---------------------------------------------------------------------------
# Neutral-Daylight Calibrated Procedural PBR Materials + 2 Packed Graphics
# ---------------------------------------------------------------------------
def build_materials():
    M = {}

    def simple_mat(name, col, rough=0.75, metal=0.0, spec=0.30, emit=None, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bs = m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value = (*col, 1.0)
        bs.inputs['Roughness'].default_value = rough
        bs.inputs['Metallic'].default_value = metal
        if 'Specular IOR Level' in bs.inputs:
            bs.inputs['Specular IOR Level'].default_value = spec
        if emit is not None:
            bs.inputs['Emission Color'].default_value = (*emit, 1.0)
            bs.inputs['Emission Strength'].default_value = emit_str
        m.diffuse_color = (*col, 1.0)
        M[name] = m
        return m

    def add_wall_uv_nodes(nt):
        ns, lk = nt.nodes, nt.links
        geom = ns.new('ShaderNodeNewGeometry')
        sep = ns.new('ShaderNodeSeparateXYZ')
        lk.new(geom.outputs['Position'], sep.inputs['Vector'])
        nsep = ns.new('ShaderNodeSeparateXYZ')
        lk.new(geom.outputs['Normal'], nsep.inputs['Vector'])
        # Project X/Y onto U+V for orthogonal walls, and U-V for 45-deg NE/SW diagonal walls (where Nx*Ny > 0.25)!
        prod = ns.new('ShaderNodeMath'); prod.operation = 'MULTIPLY'
        lk.new(nsep.outputs['X'], prod.inputs[0]); lk.new(nsep.outputs['Y'], prod.inputs[1])
        is_diag = ns.new('ShaderNodeMath'); is_diag.operation = 'GREATER_THAN'
        lk.new(prod.outputs['Value'], is_diag.inputs[0]); is_diag.inputs[1].default_value = 0.25
        # Orthogonal horizontal coord: X*(UX+VX) + Y*(UY+VY)
        mx1 = ns.new('ShaderNodeMath'); mx1.operation = 'MULTIPLY'; mx1.inputs[1].default_value = UX + VX
        my1 = ns.new('ShaderNodeMath'); my1.operation = 'MULTIPLY'; my1.inputs[1].default_value = UY + VY
        lk.new(sep.outputs['X'], mx1.inputs[0]); lk.new(sep.outputs['Y'], my1.inputs[0])
        h_orth = ns.new('ShaderNodeMath'); h_orth.operation = 'ADD'
        lk.new(mx1.outputs['Value'], h_orth.inputs[0]); lk.new(my1.outputs['Value'], h_orth.inputs[1])
        # 45-deg diagonal horizontal coord: X*(UX-VX) + Y*(UY-VY)
        mx2 = ns.new('ShaderNodeMath'); mx2.operation = 'MULTIPLY'; mx2.inputs[1].default_value = UX - VX
        my2 = ns.new('ShaderNodeMath'); my2.operation = 'MULTIPLY'; my2.inputs[1].default_value = UY - VY
        lk.new(sep.outputs['X'], mx2.inputs[0]); lk.new(sep.outputs['Y'], my2.inputs[0])
        h_diag = ns.new('ShaderNodeMath'); h_diag.operation = 'ADD'
        lk.new(mx2.outputs['Value'], h_diag.inputs[0]); lk.new(my2.outputs['Value'], h_diag.inputs[1])
        hmix = ns.new('ShaderNodeMix'); hmix.data_type = 'FLOAT'
        lk.new(is_diag.outputs['Value'], hmix.inputs['Factor'])
        lk.new(h_orth.outputs['Value'], hmix.inputs[2]); lk.new(h_diag.outputs['Value'], hmix.inputs[3])
        cvec = ns.new('ShaderNodeCombineXYZ')
        lk.new(hmix.outputs[0], cvec.inputs['X']); lk.new(sep.outputs['Z'], cvec.inputs['Y'])
        return geom, cvec

    # 1. Rich Burnt-Orange Terracotta Running-Bond Brick (calibrated under Nishita neutral daylight to April 2026 SV!)
    brick = simple_mat('ISGL_Brick', (0.22, 0.068, 0.032), rough=0.90, spec=0.14)
    nt = brick.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom, cvec = add_wall_uv_nodes(nt)
    bt = ns.new('ShaderNodeTexBrick')
    bt.offset = 0.5; bt.inputs['Scale'].default_value = 3.8
    bt.inputs['Brick Width'].default_value = 0.80; bt.inputs['Row Height'].default_value = 0.25
    bt.inputs['Mortar Size'].default_value = 0.022; bt.inputs['Mortar Smooth'].default_value = 0.05
    bt.inputs['Color1'].default_value = (0.25, 0.076, 0.034, 1.0)
    bt.inputs['Color2'].default_value = (0.155, 0.048, 0.022, 1.0)
    bt.inputs['Mortar'].default_value = (0.18, 0.155, 0.13, 1.0)
    lk.new(cvec.outputs['Vector'], bt.inputs['Vector'])
    n2 = ns.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 3.2; n2.inputs['Detail'].default_value = 6.0
    lk.new(geom.outputs['Position'], n2.inputs['Vector'])
    nrp = ns.new('ShaderNodeValToRGB')
    nrp.color_ramp.elements[0].position = 0.20; nrp.color_ramp.elements[0].color = (0.76, 0.72, 0.68, 1.0)
    nrp.color_ramp.elements[1].position = 0.82; nrp.color_ramp.elements[1].color = (1.04, 1.00, 0.96, 1.0)
    lk.new(n2.outputs['Fac'], nrp.inputs['Fac'])
    cmix = ns.new('ShaderNodeMix'); cmix.data_type = 'RGBA'; cmix.blend_type = 'MULTIPLY'; cmix.inputs['Factor'].default_value = 0.55
    lk.new(bt.outputs['Color'], cmix.inputs[6]); lk.new(nrp.outputs['Color'], cmix.inputs[7])
    lk.new(cmix.outputs[2], bs.inputs['Base Color'])
    bmp = ns.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.42; bmp.inputs['Distance'].default_value = 0.012
    lk.new(bt.outputs['Fac'], bmp.inputs['Height']); lk.new(bmp.outputs['Normal'], bs.inputs['Normal'])

    # 2. Warm Golden Sandstone-Tan Split-Face Masonry Block (plinth, pilasters, SW 3-stepped ziggurat, cupola!)
    buff = simple_mat('ISGL_BuffBlock', (0.42, 0.30, 0.165), rough=0.88, spec=0.16)
    nt = buff.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom, cvec = add_wall_uv_nodes(nt)
    bbt = ns.new('ShaderNodeTexBrick')
    bbt.offset = 0.5; bbt.inputs['Scale'].default_value = 2.4
    bbt.inputs['Brick Width'].default_value = 0.95; bbt.inputs['Row Height'].default_value = 0.44
    bbt.inputs['Mortar Size'].default_value = 0.020; bbt.inputs['Mortar Smooth'].default_value = 0.04
    bbt.inputs['Color1'].default_value = (0.44, 0.315, 0.175, 1.0)
    bbt.inputs['Color2'].default_value = (0.34, 0.240, 0.132, 1.0)
    bbt.inputs['Mortar'].default_value = (0.21, 0.160, 0.100, 1.0)
    lk.new(cvec.outputs['Vector'], bbt.inputs['Vector'])
    lk.new(bbt.outputs['Color'], bs.inputs['Base Color'])
    bbmp = ns.new('ShaderNodeBump'); bbmp.inputs['Strength'].default_value = 0.38; bbmp.inputs['Distance'].default_value = 0.014
    lk.new(bbt.outputs['Fac'], bbmp.inputs['Height']); lk.new(bbmp.outputs['Normal'], bs.inputs['Normal'])

    # 3. Smooth Warm Sandstone-Tan Eave Fascia, Gable Rake Trim, Downspouts & Gazebo Columns
    simple_mat('ISGL_CreamTrim', (0.46, 0.34, 0.195), rough=0.72, spec=0.20)
    simple_mat('ISGL_DarkBronze', (0.042, 0.036, 0.032), rough=0.45, metal=0.35, spec=0.25)
    simple_mat('ISGL_DoorRed', (0.20, 0.042, 0.035), rough=0.52, spec=0.24)
    simple_mat('ISGL_WhiteSteel', (0.76, 0.76, 0.74), rough=0.45, spec=0.30)
    simple_mat('ISGL_Concrete', (0.52, 0.50, 0.46), rough=0.88, spec=0.20)
    simple_mat('ISGL_SilverMetal', (0.72, 0.75, 0.78), rough=0.26, metal=0.88)
    simple_mat('ISGL_Stainless', (0.80, 0.82, 0.84), rough=0.20, metal=0.92)
    simple_mat('ISGL_BrassGold', (0.76, 0.60, 0.22), rough=0.26, metal=0.84)
    simple_mat('ISGL_Charcoal', (0.055, 0.058, 0.062), rough=0.72, spec=0.20)

    # 4. Weathered Dark Charcoal-Gray Architectural Roof Shingles (Triplanar slope-aligned horizontal courses, Nishita-calibrated!)
    shing = simple_mat('ISGL_RoofShingle', (0.038, 0.038, 0.040), rough=0.94, spec=0.16)
    nt = shing.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    p_sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], p_sep.inputs['Vector'])
    n_sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Normal'], n_sep.inputs['Vector'])
    ax = ns.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; lk.new(n_sep.outputs['X'], ax.inputs[0])
    ay = ns.new('ShaderNodeMath'); ay.operation = 'ABSOLUTE'; lk.new(n_sep.outputs['Y'], ay.inputs[0])
    is_ew = ns.new('ShaderNodeMath'); is_ew.operation = 'GREATER_THAN'
    lk.new(ax.outputs['Value'], is_ew.inputs[0]); lk.new(ay.outputs['Value'], is_ew.inputs[1])
    mx_ew = ns.new('ShaderNodeMath'); mx_ew.operation = 'MULTIPLY'; mx_ew.inputs[1].default_value = 1.25
    lk.new(p_sep.outputs['X'], mx_ew.inputs[0])
    v_ew = ns.new('ShaderNodeCombineXYZ'); lk.new(p_sep.outputs['Y'], v_ew.inputs['X']); lk.new(mx_ew.outputs['Value'], v_ew.inputs['Y'])
    my_ns = ns.new('ShaderNodeMath'); my_ns.operation = 'MULTIPLY'; my_ns.inputs[1].default_value = 1.25
    lk.new(p_sep.outputs['Y'], my_ns.inputs[0])
    v_ns = ns.new('ShaderNodeCombineXYZ'); lk.new(p_sep.outputs['X'], v_ns.inputs['X']); lk.new(my_ns.outputs['Value'], v_ns.inputs['Y'])
    def make_shing(vec_out):
        sb = ns.new('ShaderNodeTexBrick')
        sb.offset = 0.5; sb.inputs['Scale'].default_value = 3.1
        sb.inputs['Brick Width'].default_value = 0.72; sb.inputs['Row Height'].default_value = 0.24
        sb.inputs['Mortar Size'].default_value = 0.024; sb.inputs['Mortar Smooth'].default_value = 0.04
        sb.inputs['Color1'].default_value = (0.048, 0.048, 0.050, 1.0)
        sb.inputs['Color2'].default_value = (0.026, 0.027, 0.029, 1.0)
        sb.inputs['Mortar'].default_value = (0.011, 0.011, 0.012, 1.0)
        lk.new(vec_out, sb.inputs['Vector'])
        return sb
    st_ns = make_shing(v_ns.outputs['Vector'])
    st_ew = make_shing(v_ew.outputs['Vector'])
    smc = ns.new('ShaderNodeMix'); smc.data_type = 'RGBA'
    lk.new(is_ew.outputs['Value'], smc.inputs['Factor'])
    lk.new(st_ns.outputs['Color'], smc.inputs[6]); lk.new(st_ew.outputs['Color'], smc.inputs[7])
    lk.new(smc.outputs[2], bs.inputs['Base Color'])
    smf = ns.new('ShaderNodeMix'); smf.data_type = 'FLOAT'
    lk.new(is_ew.outputs['Value'], smf.inputs['Factor'])
    lk.new(st_ns.outputs['Fac'], smf.inputs[2]); lk.new(st_ew.outputs['Fac'], smf.inputs[3])
    sbmp = ns.new('ShaderNodeBump'); sbmp.inputs['Strength'].default_value = 0.50; sbmp.inputs['Distance'].default_value = 0.015
    lk.new(smf.outputs[0], sbmp.inputs['Height']); lk.new(sbmp.outputs['Normal'], bs.inputs['Normal'])

    # 5. Deep Patinated Forest-Verdigris Green Gazebo Dome (matched to April 2026 sv_sw_corner_gazebo.jpg!)
    dome_m = simple_mat('ISGL_VerdigrisDome', (0.052, 0.135, 0.075), rough=0.48, metal=0.22, spec=0.30)
    nt = dome_m.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    dn = ns.new('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 6.0; dn.inputs['Detail'].default_value = 5.0
    drp = ns.new('ShaderNodeValToRGB')
    drp.color_ramp.elements[0].position = 0.25; drp.color_ramp.elements[0].color = (0.032, 0.098, 0.052, 1.0)
    drp.color_ramp.elements[1].position = 0.78; drp.color_ramp.elements[1].color = (0.078, 0.172, 0.102, 1.0)
    lk.new(dn.outputs['Fac'], drp.inputs['Fac']); lk.new(drp.outputs['Color'], bs.inputs['Base Color'])

    # 6. Anti-Reflective Architectural Exterior Glazing (crystal clear inside + subtle oblique exterior sky reflection!)
    glass = bpy.data.materials.new('ISGL_Glass')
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
    M['ISGL_Glass'] = glass

    # 7. Interior Architectural & Mosque-Specific Procedural Materials
    simple_mat('ISGL_Plaster', (0.86, 0.83, 0.77), rough=0.84, spec=0.20)
    simple_mat('ISGL_CeilingWhite', (0.91, 0.90, 0.87), rough=0.88, spec=0.18)
    simple_mat('ISGL_LimestoneInterior', (0.76, 0.70, 0.59), rough=0.68, spec=0.26)
    # Rich variegated dark arborvitae pine foliage (matte natural pine clusters!)
    evg = simple_mat('ISGL_Evergreen', (0.022, 0.062, 0.020), rough=0.92, spec=0.12)
    nt = evg.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    egn = ns.new('ShaderNodeNewGeometry')
    en = ns.new('ShaderNodeTexNoise'); en.inputs['Scale'].default_value = 14.0; en.inputs['Detail'].default_value = 7.0
    lk.new(egn.outputs['Position'], en.inputs['Vector'])
    erp = ns.new('ShaderNodeValToRGB')
    erp.color_ramp.elements[0].position = 0.22; erp.color_ramp.elements[0].color = (0.014, 0.042, 0.014, 1.0)
    erp.color_ramp.elements[1].position = 0.78; erp.color_ramp.elements[1].color = (0.036, 0.088, 0.028, 1.0)
    lk.new(en.outputs['Fac'], erp.inputs['Fac']); lk.new(erp.outputs['Color'], bs.inputs['Base Color'])
    ebmp = ns.new('ShaderNodeBump'); ebmp.inputs['Strength'].default_value = 0.45; ebmp.inputs['Distance'].default_value = 0.02
    lk.new(en.outputs['Fac'], ebmp.inputs['Height']); lk.new(ebmp.outputs['Normal'], bs.inputs['Normal'])
    simple_mat('ISGL_WhitePorcelain', (0.91, 0.91, 0.90), rough=0.14, spec=0.45)
    simple_mat('ISGL_Granite', (0.34, 0.35, 0.36), rough=0.22, spec=0.45)
    simple_mat('ISGL_Mirror', (0.92, 0.94, 0.95), rough=0.02, metal=0.98)
    simple_mat('ISGL_WarmGlow', (1.0, 0.92, 0.78), rough=0.25, emit=(1.0, 0.92, 0.76), emit_str=6.5)
    simple_mat('ISGL_ExitGreen', (0.08, 0.65, 0.24), rough=0.25, emit=(0.12, 0.85, 0.30), emit_str=5.0)
    simple_mat('ISGL_EmeraldGlass', (0.04, 0.36, 0.16), rough=0.18, emit=(0.06, 0.45, 0.18), emit_str=1.2)
    simple_mat('ISGL_LeatherBrown', (0.18, 0.085, 0.042), rough=0.44, spec=0.30)
    simple_mat('ISGL_TealAccent', (0.045, 0.24, 0.26), rough=0.78, spec=0.20)
    simple_mat('ISGL_BurgundyAccent', (0.34, 0.065, 0.075), rough=0.82, spec=0.20)
    simple_mat('ISGL_NavyFabric', (0.06, 0.13, 0.28), rough=0.82, spec=0.18)
    simple_mat('ISGL_Whiteboard', (0.93, 0.94, 0.94), rough=0.12, spec=0.50)

    # Anisotropic straight-grain Walnut, Oak & Dark Wood (zero zebra wave rings!)
    for wname, c1, c2, rg in [
        ('ISGL_Walnut', (0.16, 0.095, 0.052), (0.10, 0.058, 0.032), 0.42),
        ('ISGL_DarkWood', (0.11, 0.068, 0.040), (0.065, 0.038, 0.022), 0.46),
        ('ISGL_Oak', (0.44, 0.30, 0.17), (0.33, 0.21, 0.115), 0.46),
    ]:
        wm = simple_mat(wname, c1, rough=rg, spec=0.32)
        nt = wm.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
        gn = ns.new('ShaderNodeNewGeometry')
        mp = ns.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 12.0, 2.5)
        lk.new(gn.outputs['Position'], mp.inputs['Vector'])
        wn = ns.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 3.5; wn.inputs['Detail'].default_value = 6.0
        lk.new(mp.outputs['Vector'], wn.inputs['Vector'])
        wrp = ns.new('ShaderNodeValToRGB')
        wrp.color_ramp.elements[0].position = 0.25; wrp.color_ramp.elements[0].color = (*c2, 1.0)
        wrp.color_ramp.elements[1].position = 0.78; wrp.color_ramp.elements[1].color = (*c1, 1.0)
        lk.new(wn.outputs['Fac'], wrp.inputs['Fac']); lk.new(wrp.outputs['Color'], bs.inputs['Base Color'])

    # Authentic Qibla-Aligned Parallel `Saff` Prayer-Row Mosque Wool Carpet (ZERO perpendicular tile grid, ZERO neon-mint GI cast!)
    pcarp = simple_mat('ISGL_PrayerCarpet', (0.020, 0.066, 0.044), rough=0.95, spec=0.10)
    nt = pcarp.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    gn = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(gn.outputs['Position'], sep.inputs['Vector'])
    # Project world position onto Qibla normal direction (U + V)/sqrt(2) -> authentic 1.22m parallel horizontal saff rows!
    qx = ns.new('ShaderNodeMath'); qx.operation = 'MULTIPLY'; qx.inputs[1].default_value = (UX + VX) * 0.7071
    qy = ns.new('ShaderNodeMath'); qy.operation = 'MULTIPLY'; qy.inputs[1].default_value = (UY + VY) * 0.7071
    lk.new(sep.outputs['X'], qx.inputs[0]); lk.new(sep.outputs['Y'], qy.inputs[0])
    q_add = ns.new('ShaderNodeMath'); q_add.operation = 'ADD'
    lk.new(qx.outputs['Value'], q_add.inputs[0]); lk.new(qy.outputs['Value'], q_add.inputs[1])
    # Divide by 1.22m row spacing -> FRACT gives 0..1 phase across each parallel prayer row!
    q_div = ns.new('ShaderNodeMath'); q_div.operation = 'DIVIDE'; q_div.inputs[1].default_value = 1.22
    lk.new(q_add.outputs['Value'], q_div.inputs[0])
    q_frac = ns.new('ShaderNodeMath'); q_frac.operation = 'FRACT'
    lk.new(q_div.outputs['Value'], q_frac.inputs[0])
    # Color ramp: delicate antique-gold saff divider border at 0.00..0.032 + thin twin accent thread at 0.055..0.070, deep refined hunter-sage wool body!
    srp = ns.new('ShaderNodeValToRGB')
    srp.color_ramp.interpolation = 'CONSTANT'
    e0 = srp.color_ramp.elements[0]; e0.position = 0.000; e0.color = (0.34, 0.25, 0.10, 1.0)   # warm antique-gold saff line
    e1 = srp.color_ramp.elements[1]; e1.position = 0.028; e1.color = (0.016, 0.054, 0.036, 1.0) # dark border trim
    e2 = srp.color_ramp.elements.new(0.055); e2.color = (0.26, 0.19, 0.08, 1.0)                 # delicate gold pin-stripe
    e3 = srp.color_ramp.elements.new(0.068); e3.color = (0.022, 0.068, 0.046, 1.0)              # refined muted mosque hunter-sage wool
    e4 = srp.color_ramp.elements.new(0.960); e4.color = (0.016, 0.052, 0.035, 1.0)              # subtle row-edge band
    lk.new(q_frac.outputs['Value'], srp.inputs['Fac'])
    # Blend fine woven wool pile noise into carpet color + subtle bump
    cn = ns.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 32.0; cn.inputs['Detail'].default_value = 8.0
    lk.new(gn.outputs['Position'], cn.inputs['Vector'])
    cnrp = ns.new('ShaderNodeValToRGB')
    cnrp.color_ramp.elements[0].position = 0.25; cnrp.color_ramp.elements[0].color = (0.82, 0.82, 0.82, 1.0)
    cnrp.color_ramp.elements[1].position = 0.78; cnrp.color_ramp.elements[1].color = (1.12, 1.12, 1.12, 1.0)
    lk.new(cn.outputs['Fac'], cnrp.inputs['Fac'])
    cmix = ns.new('ShaderNodeMix'); cmix.data_type = 'RGBA'; cmix.blend_type = 'MULTIPLY'; cmix.inputs['Factor'].default_value = 0.65
    lk.new(srp.outputs['Color'], cmix.inputs[6]); lk.new(cnrp.outputs['Color'], cmix.inputs[7])
    lk.new(cmix.outputs[2], bs.inputs['Base Color'])
    cbmp = ns.new('ShaderNodeBump'); cbmp.inputs['Strength'].default_value = 0.22; cbmp.inputs['Distance'].default_value = 0.005
    lk.new(cn.outputs['Fac'], cbmp.inputs['Height']); lk.new(cbmp.outputs['Normal'], bs.inputs['Normal'])

    # Warm Hardwood Floor Planks (Foyer, Library, Classrooms, Offices)
    hw = simple_mat('ISGL_Hardwood', (0.42, 0.28, 0.155), rough=0.38, spec=0.34)
    nt = hw.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    gn = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(gn.outputs['Position'], sep.inputs['Vector'])
    cxy = ns.new('ShaderNodeCombineXYZ'); lk.new(sep.outputs['X'], cxy.inputs['X']); lk.new(sep.outputs['Y'], cxy.inputs['Y'])
    hbt = ns.new('ShaderNodeTexBrick')
    hbt.offset = 0.5; hbt.inputs['Scale'].default_value = 2.6
    hbt.inputs['Brick Width'].default_value = 1.65; hbt.inputs['Row Height'].default_value = 0.24
    hbt.inputs['Mortar Size'].default_value = 0.010
    hbt.inputs['Color1'].default_value = (0.45, 0.30, 0.17, 1.0)
    hbt.inputs['Color2'].default_value = (0.34, 0.22, 0.12, 1.0)
    hbt.inputs['Mortar'].default_value = (0.16, 0.10, 0.06, 1.0)
    lk.new(cxy.outputs['Vector'], hbt.inputs['Vector']); lk.new(hbt.outputs['Color'], bs.inputs['Base Color'])

    # Warm Cream Sandstone & Speckled Slate Ceramic Tile (Foyer, Multipurpose Hall, Kitchen, Wudu & Restrooms)
    for tname, c1, c2, mort, sc_v, rg in [
        ('ISGL_FoyerTile', (0.72, 0.67, 0.58), (0.62, 0.57, 0.49), (0.38, 0.35, 0.30), 2.2, 0.28),
        ('ISGL_WuduTile', (0.26, 0.27, 0.29), (0.21, 0.22, 0.24), (0.14, 0.15, 0.16), 3.0, 0.26),
        ('ISGL_KitchenTile', (0.58, 0.44, 0.36), (0.50, 0.37, 0.30), (0.30, 0.25, 0.22), 3.2, 0.36),
    ]:
        tm = simple_mat(tname, c1, rough=rg, spec=0.36)
        nt = tm.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
        gn = ns.new('ShaderNodeNewGeometry')
        sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(gn.outputs['Position'], sep.inputs['Vector'])
        cxy = ns.new('ShaderNodeCombineXYZ'); lk.new(sep.outputs['X'], cxy.inputs['X']); lk.new(sep.outputs['Y'], cxy.inputs['Y'])
        tbt = ns.new('ShaderNodeTexBrick')
        tbt.offset = 0.0; tbt.inputs['Scale'].default_value = sc_v
        tbt.inputs['Brick Width'].default_value = 0.8; tbt.inputs['Row Height'].default_value = 0.8
        tbt.inputs['Mortar Size'].default_value = 0.020
        tbt.inputs['Color1'].default_value = (*c1, 1.0); tbt.inputs['Color2'].default_value = (*c2, 1.0)
        tbt.inputs['Mortar'].default_value = (*mort, 1.0)
        lk.new(cxy.outputs['Vector'], tbt.inputs['Vector']); lk.new(tbt.outputs['Color'], bs.inputs['Base Color'])

    # Glazed White Subway-Tile Wall Wainscot (Wudu Room, Restrooms & Kitchen Backsplash)
    sub = simple_mat('ISGL_SubwayTile', (0.90, 0.91, 0.91), rough=0.16, spec=0.45)
    nt = sub.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    _, cvec = add_wall_uv_nodes(nt)
    sbt = ns.new('ShaderNodeTexBrick')
    sbt.offset = 0.5; sbt.inputs['Scale'].default_value = 4.6
    sbt.inputs['Brick Width'].default_value = 0.92; sbt.inputs['Row Height'].default_value = 0.42
    sbt.inputs['Mortar Size'].default_value = 0.025
    sbt.inputs['Color1'].default_value = (0.92, 0.93, 0.93, 1.0)
    sbt.inputs['Color2'].default_value = (0.87, 0.89, 0.90, 1.0)
    sbt.inputs['Mortar'].default_value = (0.58, 0.60, 0.62, 1.0)
    lk.new(cvec.outputs['Vector'], sbt.inputs['Vector']); lk.new(sbt.outputs['Color'], bs.inputs['Base Color'])

    # Warm Woven Oatmeal-Taupe Commercial Carpet (2F Classrooms, Hallways & Offices — procedural weave!)
    bcarp = simple_mat('ISGL_BeigeCarpet', (0.36, 0.30, 0.23), rough=0.95, spec=0.12)
    nt = bcarp.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    gn = ns.new('ShaderNodeNewGeometry')
    bn = ns.new('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value = 28.0; bn.inputs['Detail'].default_value = 8.0
    lk.new(gn.outputs['Position'], bn.inputs['Vector'])
    brp = ns.new('ShaderNodeValToRGB')
    brp.color_ramp.elements[0].position = 0.22; brp.color_ramp.elements[0].color = (0.30, 0.25, 0.19, 1.0)
    brp.color_ramp.elements[1].position = 0.78; brp.color_ramp.elements[1].color = (0.42, 0.36, 0.28, 1.0)
    lk.new(bn.outputs['Fac'], brp.inputs['Fac']); lk.new(brp.outputs['Color'], bs.inputs['Base Color'])
    bbp = ns.new('ShaderNodeBump'); bbp.inputs['Strength'].default_value = 0.18; bbp.inputs['Distance'].default_value = 0.004
    lk.new(bn.outputs['Fac'], bbp.inputs['Height']); lk.new(bbp.outputs['Normal'], bs.inputs['Normal'])

    # Monitor UI Screen
    scr = simple_mat('ISGL_Screen', (0.14, 0.24, 0.36), rough=0.12, emit=(0.24, 0.42, 0.62), emit_str=0.85)

    # 8. Two Self-Contained Packed Graphic Materials (Sign Plaque + Islamic Geometric Medallion)
    def packed_img_mat(name, fname, rough=0.42):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
        bs.inputs['Roughness'].default_value = rough
        if 'Specular IOR Level' in bs.inputs:
            bs.inputs['Specular IOR Level'].default_value = 0.25
        img_path = os.path.abspath(os.path.join(TEX_DIR, fname))
        img = bpy.data.images.load(img_path, check_existing=True)
        img.pack()
        tex = ns.new('ShaderNodeTexImage')
        tex.image = img
        tex.extension = 'CLIP'
        lk.new(tex.outputs['Color'], bs.inputs['Base Color'])
        M[name] = m
        return m

    packed_img_mat('ISGL_SignPlaque', 'isgl_sign_plaque.png', rough=0.45)
    packed_img_mat('ISGL_IslamicMedallion', 'isgl_islamic_medallion.png', rough=0.38)
    return M


# ---------------------------------------------------------------------------
# Fast Welded Mesh Bucket & Architectural Geometry Builder
# ---------------------------------------------------------------------------
class MeshBucket:
    def __init__(self, obj_name, mat):
        self.obj_name = obj_name
        self.mat = mat
        self.verts = []
        self.faces = []
        self.smooth_flags = []
        self.uvs = []  # optional per-face list of (u,v) tuples if UV-mapped

    def add_poly(self, pts_world, smooth=False, face_uvs=None):
        o = len(self.verts)
        self.verts.extend(pts_world)
        self.faces.append(tuple(range(o, o + len(pts_world))))
        self.smooth_flags.append(smooth)
        self.uvs.append(face_uvs)

    def add_quad(self, p0, p1, p2, p3, smooth=False, face_uvs=None):
        self.add_poly((p0, p1, p2, p3), smooth=smooth, face_uvs=face_uvs)

    def add_box_uvz(self, u0, u1, v0, v1, z0, z1):
        if u1 < u0: u0, u1 = u1, u0
        if v1 < v0: v0, v1 = v1, v0
        if z1 < z0: z0, z1 = z1, z0
        if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (z1 - z0) < 1e-4:
            return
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
        if z1 - z0 < 1e-4 or len(poly_uv) < 3:
            return
        area = sum(poly_uv[i][0] * poly_uv[(i + 1) % len(poly_uv)][1] -
                   poly_uv[(i + 1) % len(poly_uv)][0] * poly_uv[i][1] for i in range(len(poly_uv)))
        pts = list(poly_uv) if area > 0 else list(reversed(poly_uv))
        bot = [uvz_to_world(u, v, z0) for u, v in pts]
        top = [uvz_to_world(u, v, z1) for u, v in pts]
        self.add_poly(list(reversed(bot)))
        self.add_poly(top)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            self.add_quad(bot[i], bot[j], top[j], top[i])

    def add_rot_box_uvz(self, cu, cv, cz, du, dv, dz, yaw_deg=0.0):
        a = math.radians(yaw_deg)
        ca, sa = math.cos(a), math.sin(a)
        hu, hv, hz = du / 2.0, dv / 2.0, dz / 2.0
        loc = [(-hu, -hv, -hz), (hu, -hv, -hz), (hu, hv, -hz), (-hu, hv, -hz),
               (-hu, -hv, hz), (hu, -hv, hz), (hu, hv, hz), (-hu, hv, hz)]
        c = [uvz_to_world(cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, cz + lz) for lu, lv, lz in loc]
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
        b0 = len(self.verts); self.verts.extend(bot)
        t0 = len(self.verts); self.verts.extend(top)
        for i in range(segs):
            j = (i + 1) % segs
            self.faces.append((b0 + i, b0 + j, t0 + j, t0 + i))
            self.smooth_flags.append(smooth)
            self.uvs.append(None)
        self.add_poly(list(reversed(bot)), smooth=False)
        self.add_poly(top, smooth=False)

    def add_uv_sphere_uvz(self, cu, cv, cz, r, rings=10, segs=16, smooth=True):
        top_i = len(self.verts); self.verts.append(uvz_to_world(cu, cv, cz + r))
        ring_starts = []
        for ri in range(1, rings):
            phi = math.pi * ri / rings
            zr = cz + r * math.cos(phi); rr = r * math.sin(phi)
            r0 = len(self.verts); ring_starts.append(r0)
            for si in range(segs):
                th = 2.0 * math.pi * si / segs
                self.verts.append(uvz_to_world(cu + rr * math.cos(th), cv + rr * math.sin(th), zr))
        bot_i = len(self.verts); self.verts.append(uvz_to_world(cu, cv, cz - r))
        r_first = ring_starts[0]
        for si in range(segs):
            sj = (si + 1) % segs
            self.faces.append((top_i, r_first + si, r_first + sj))
            self.smooth_flags.append(smooth); self.uvs.append(None)
        for k in range(len(ring_starts) - 1):
            ra, rb = ring_starts[k], ring_starts[k + 1]
            for si in range(segs):
                sj = (si + 1) % segs
                self.faces.append((ra + si, rb + si, rb + sj, ra + sj))
                self.smooth_flags.append(smooth); self.uvs.append(None)
        r_last = ring_starts[-1]
        for si in range(segs):
            sj = (si + 1) % segs
            self.faces.append((r_last + si, bot_i, r_last + sj))
            self.smooth_flags.append(smooth); self.uvs.append(None)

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
        if any(u is not None for u in self.uvs):
            uv_layer = me.uv_layers.new(name='UVMap')
            for fi, poly in enumerate(me.polygons):
                fuv = self.uvs[fi]
                if fuv and len(fuv) == len(poly.loop_indices):
                    for li, uv_pt in zip(poly.loop_indices, fuv):
                        uv_layer.data[li].uv = uv_pt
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
            self.buckets[key] = MeshBucket(f'ISGL_{group}_{mat_name.replace("ISGL_", "")}', self.mats[mat_name])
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
        w0 = Vector(uvz_to_world(*p0_uvz)); w1 = Vector(uvz_to_world(*p1_uvz))
        axis = w1 - w0; L = axis.length
        if L < 1e-5:
            return
        ez = axis / L
        ref = Vector((0.0, 0.0, 1.0)) if abs(ez.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        ex = ez.cross(ref).normalized(); ey = ez.cross(ex).normalized()
        r_0 = [tuple(w0 + (ex * math.cos(2 * math.pi * i / segs) + ey * math.sin(2 * math.pi * i / segs)) * r0) for i in range(segs)]
        r_1 = [tuple(w1 + (ex * math.cos(2 * math.pi * i / segs) + ey * math.sin(2 * math.pi * i / segs)) * r1) for i in range(segs)]
        b = self.get(group, mat_name)
        b0 = len(b.verts); b.verts.extend(r_0)
        b1 = len(b.verts); b.verts.extend(r_1)
        for i in range(segs):
            j = (i + 1) % segs
            b.faces.append((b0 + i, b0 + j, b1 + j, b1 + i))
            b.smooth_flags.append(True); b.uvs.append(None)
        b.add_poly(list(reversed(r_0)), smooth=False)
        b.add_poly(r_1, smooth=False)

    def sloped_poly(self, group, mat_name, pts_top_uvz, thick=0.20):
        """Closed sloped roof slab from CCW top-surface (u, v, z) polygon."""
        top = [uvz_to_world(*p) for p in pts_top_uvz]
        bot = [uvz_to_world(p[0], p[1], p[2] - thick) for p in pts_top_uvz]
        b = self.get(group, mat_name)
        b.add_poly(top)
        b.add_poly(list(reversed(bot)))
        n = len(pts_top_uvz)
        for i in range(n):
            j = (i + 1) % n
            b.add_quad(bot[i], bot[j], top[j], top[i])

    def uv_panel(self, group, mat_name, p0_uvz, p1_uvz, p2_uvz, p3_uvz):
        """Single UV-mapped graphic panel (p0=BL, p1=BR, p2=TR, p3=TL)."""
        self.get(group, mat_name).add_quad(
            uvz_to_world(*p0_uvz), uvz_to_world(*p1_uvz),
            uvz_to_world(*p2_uvz), uvz_to_world(*p3_uvz),
            smooth=False, face_uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        )

    def commit_all(self):
        for bucket in self.buckets.values():
            bucket.build(self.coll)


# ---------------------------------------------------------------------------
# Exterior Wall, Punched Window, Door, Gable, Cupola & Gazebo Helpers
# ---------------------------------------------------------------------------
def add_punched_wall(B, axis, outer_c, s0, s1, z0, z1, thick, normal_sign, ops,
                     mat='ISGL_Brick', int_mat='ISGL_Plaster', pl_lo=0.38, pl_hi=0.38):
    """Punched exterior wall with clean interior white plaster lining & finished window/door reveals (ZERO raw brick indoors!)."""
    ext_t = thick - 0.068
    c0, c1 = (outer_c, outer_c + ext_t) if normal_sign < 0 else (outer_c - ext_t, outer_c)
    p0, p1 = (outer_c + ext_t + 0.016, outer_c + thick) if normal_sign < 0 else (outer_c - thick, outer_c - ext_t - 0.016)

    def emit(grp, mt, sa, sb, za, zb, ca, cb):
        if sb - sa < 0.01 or zb - za < 0.01:
            return
        if axis == 'U':
            B.box(grp, mt, sa, sb, ca, cb, za, zb)
        else:
            B.box(grp, mt, ca, cb, sa, sb, za, zb)

    def emit_rect(sa, sb, za, zb):
        emit('ExtWall', mat, sa, sb, za, zb, c0, c1)
        if int_mat:
            psa = max(s0 + pl_lo, sa)
            psb = min(s1 - pl_hi, sb)
            pza = max(Z_L1 + 0.016, za)
            pzb = min(zb, z1 - 0.016)
            if pzb - pza > 0.02 and psb - psa > 0.02:
                emit('IntWall', int_mat, psa, psb, pza, pzb, p0, p1)

    zs = sorted(set([z0, z1] + [v for op in ops for v in (op[2], op[3]) if z0 < v < z1]))
    for i in range(len(zs) - 1):
        za, zb = zs[i], zs[i + 1]
        zm = 0.5 * (za + zb)
        cuts = sorted((max(s0, op[0]), min(s1, op[1])) for op in ops if op[2] < zm < op[3] and op[1] > s0 and op[0] < s1)
        cur = s0
        for ca_s, cb_s in cuts:
            if ca_s > cur + 0.008:
                emit_rect(cur, ca_s, za, zb)
            cur = max(cur, cb_s)
        if s1 > cur + 0.008:
            emit_rect(cur, s1, za, zb)


def add_wall_window(B, axis, outer_c, normal_sign, sa, sb, za, zb, ops_list, sill_mat='ISGL_BuffBlock', panes=1):
    """Punched square/rectangular dark-bronze architectural window with buff sill, clear glass & interior plaster reveal."""
    ops_list.append((sa, sb, za, zb))
    c_fr = outer_c + 0.14 if normal_sign < 0 else outer_c - 0.14
    s0_out, s1_out = (outer_c - 0.065, outer_c - 0.010) if normal_sign < 0 else (outer_c + 0.010, outer_c + 0.065)
    # Interior white plaster sill & reveal liner wrapping the opening cleanly (ZERO raw brick visible indoors!)
    r0, r1 = (outer_c + 0.195, outer_c + WALL_T - 0.008) if normal_sign < 0 else (outer_c - WALL_T + 0.008, outer_c - 0.195)

    def bx(grp, mt, xa, xb, ca, cb, z_a, z_b):
        if axis == 'U':
            B.box(grp, mt, xa, xb, ca, cb, z_a, z_b)
        else:
            B.box(grp, mt, ca, cb, xa, xb, z_a, z_b)

    # Exterior buff-tan stone sill (strictly disjoint 10mm below opening!)
    bx('ExtTrim', sill_mat, sa - 0.04, sb + 0.04, s0_out, s1_out, za - 0.10, za - 0.012)
    # Dark-bronze perimeter frame (10mm clear of stone opening!)
    ft = 0.050
    bx('ExtTrim', 'ISGL_DarkBronze', sa + 0.010, sa + 0.010 + ft, c_fr - 0.045, c_fr + 0.045, za + 0.010, zb - 0.010)
    bx('ExtTrim', 'ISGL_DarkBronze', sb - 0.010 - ft, sb - 0.010, c_fr - 0.045, c_fr + 0.045, za + 0.010, zb - 0.010)
    bx('ExtTrim', 'ISGL_DarkBronze', sa + 0.014 + ft, sb - 0.014 - ft, c_fr - 0.045, c_fr + 0.045, za + 0.010, za + 0.010 + ft)
    bx('ExtTrim', 'ISGL_DarkBronze', sa + 0.014 + ft, sb - 0.014 - ft, c_fr - 0.045, c_fr + 0.045, zb - 0.010 - ft, zb - 0.010)
    if panes == 2:
        sm = 0.5 * (sa + sb)
        bx('ExtTrim', 'ISGL_DarkBronze', sm - 0.022, sm + 0.022, c_fr - 0.036, c_fr + 0.036, za + 0.014 + ft, zb - 0.014 - ft)
    # Anti-reflective clear glazing pane
    bx('ExtTrim', 'ISGL_Glass', sa + 0.016 + ft, sb - 0.016 - ft, c_fr - 0.005, c_fr + 0.005, za + 0.016 + ft, zb - 0.016 - ft)
    # Finished 4-sided interior plaster window reveal liner!
    bx('IntWall', 'ISGL_Plaster', sa + 0.008, sb - 0.008, r0, r1, za + 0.008, za + 0.026)
    bx('IntWall', 'ISGL_Plaster', sa + 0.008, sb - 0.008, r0, r1, zb - 0.026, zb - 0.008)
    bx('IntWall', 'ISGL_Plaster', sa + 0.008, sa + 0.026, r0, r1, za + 0.030, zb - 0.030)
    bx('IntWall', 'ISGL_Plaster', sb - 0.026, sb - 0.008, r0, r1, za + 0.030, zb - 0.030)


def add_ext_door(B, axis, outer_c, normal_sign, sa, sb, za, zb, ops_list, door_mat='ISGL_DoorRed', has_glass=False):
    """Punched exterior service/entry door with dark bronze frame, leaf, handle, kickplate & stoop."""
    ops_list.append((sa, sb, za, zb))
    c_fr = outer_c + 0.14 if normal_sign < 0 else outer_c - 0.14
    d_out = outer_c - 0.015 if normal_sign < 0 else outer_c + 0.015

    def bx(grp, mt, xa, xb, ca, cb, z_a, z_b):
        if axis == 'U':
            B.box(grp, mt, xa, xb, ca, cb, z_a, z_b)
        else:
            B.box(grp, mt, ca, cb, xa, xb, z_a, z_b)

    bx('ExtTrim', 'ISGL_DarkBronze', sa + 0.012, sa + 0.068, c_fr - 0.06, c_fr + 0.06, za + 0.010, zb - 0.010)
    bx('ExtTrim', 'ISGL_DarkBronze', sb - 0.068, sb - 0.012, c_fr - 0.06, c_fr + 0.06, za + 0.010, zb - 0.010)
    bx('ExtTrim', 'ISGL_DarkBronze', sa + 0.072, sb - 0.072, c_fr - 0.06, c_fr + 0.06, zb - 0.068, zb - 0.010)
    if has_glass:
        bx('ExtTrim', door_mat, sa + 0.074, sb - 0.074, c_fr - 0.035, c_fr + 0.035, za + 0.012, za + 1.05)
        bx('ExtTrim', door_mat, sa + 0.074, sb - 0.074, c_fr - 0.035, c_fr + 0.035, zb - 0.24, zb - 0.074)
        bx('ExtTrim', door_mat, sa + 0.074, sa + 0.20, c_fr - 0.035, c_fr + 0.035, za + 1.055, zb - 0.245)
        bx('ExtTrim', door_mat, sb - 0.20, sb - 0.074, c_fr - 0.035, c_fr + 0.035, za + 1.055, zb - 0.245)
        bx('ExtTrim', 'ISGL_Glass', sa + 0.206, sb - 0.206, c_fr - 0.005, c_fr + 0.005, za + 1.06, zb - 0.25)
    else:
        # Articulated architectural hollow-metal service door w/ recessed upper & lower molded panels, kickplate & lever!
        bx('ExtTrim', door_mat, sa + 0.074, sb - 0.074, c_fr - 0.028, c_fr + 0.028, za + 0.012, zb - 0.074)
        # Raised perimeter stiles & rails creating crisp architectural shadow-line panel relief on exterior face
        po_a, po_b = (c_fr - 0.044, c_fr - 0.034) if normal_sign < 0 else (c_fr + 0.034, c_fr + 0.044)
        bx('ExtTrim', door_mat, sa + 0.082, sa + 0.20, po_a, po_b, za + 0.24, zb - 0.14)
        bx('ExtTrim', door_mat, sb - 0.20, sb - 0.082, po_a, po_b, za + 0.24, zb - 0.14)
        bx('ExtTrim', door_mat, sa + 0.206, sb - 0.206, po_a, po_b, za + 0.24, za + 0.36)
        bx('ExtTrim', door_mat, sa + 0.206, sb - 0.206, po_a, po_b, za + 1.02, za + 1.16)
        bx('ExtTrim', door_mat, sa + 0.206, sb - 0.206, po_a, po_b, zb - 0.24, zb - 0.14)
        # Brushed stainless bottom kickplate & overhead weather drip cap
        bx('ExtTrim', 'ISGL_Stainless', sa + 0.09, sb - 0.09, po_a, po_b, za + 0.024, za + 0.22)
        dp_a, dp_b = (outer_c - 0.055, outer_c - 0.010) if normal_sign < 0 else (outer_c + 0.010, outer_c + 0.055)
        bx('ExtTrim', 'ISGL_DarkBronze', sa - 0.03, sb + 0.03, dp_a, dp_b, zb + 0.012, zb + 0.052)
    # Stainless pull bar / lever handle & exterior concrete threshold stoop
    hc = c_fr - 0.062 if normal_sign < 0 else c_fr + 0.062
    p0 = (sb - 0.16, hc, za + 0.94) if axis == 'U' else (hc, sb - 0.16, za + 0.94)
    p1 = (sb - 0.16, hc, za + 1.18) if axis == 'U' else (hc, sb - 0.16, za + 1.18)
    B.rod('ExtTrim', 'ISGL_Stainless', p0, p1, 0.014, 0.014, segs=8)
    if normal_sign < 0:
        bx('ExtTrim', 'ISGL_Concrete', sa - 0.12, sb + 0.12, outer_c - 0.85, outer_c - 0.058, 0.008, Z_L1 - 0.008)
    else:
        bx('ExtTrim', 'ISGL_Concrete', sa - 0.12, sb + 0.12, outer_c + 0.058, outer_c + 0.85, 0.008, Z_L1 - 0.008)


def add_gable_triangle(B, axis, outer_c, sc, half_w, z_base, z_peak, thick, normal_sign, mat='ISGL_Brick'):
    """Clean triangular masonry gable end above eave line."""
    c0, c1 = (outer_c, outer_c + thick) if normal_sign < 0 else (outer_c - thick, outer_c)
    b = B.get('ExtWall', mat)
    def pt(s, c, z):
        return uvz_to_world(s, c, z) if axis == 'U' else uvz_to_world(c, s, z)
    f0, f1, f2 = pt(sc - half_w, c0, z_base), pt(sc + half_w, c0, z_base), pt(sc, c0, z_peak)
    b0, b1, b2 = pt(sc - half_w, c1, z_base), pt(sc + half_w, c1, z_base), pt(sc, c1, z_peak)
    if normal_sign < 0:
        b.add_poly((f0, f1, f2)); b.add_poly((b1, b0, b2))
        b.add_quad(f0, f2, b2, b0); b.add_quad(f2, f1, b1, b2); b.add_quad(b0, b1, f1, f0)
    else:
        b.add_poly((f1, f0, f2)); b.add_poly((b0, b1, b2))
        b.add_quad(b0, b2, f2, f0); b.add_quad(b2, b1, f1, f2); b.add_quad(f0, f1, b1, b0)


def add_sw_domed_gazebo(B, cu=-1.75, cv=-1.65):
    """Iconic ISGL SW corner forest-verdigris domed pavilion/gazebo w/ silver crescent & hanging ISGL sign (sv_sw_corner_gazebo.jpg!)."""
    hw = 1.24
    # Low square concrete terrace base + warm tan stone plinth + 4 sandstone-tan columns + dark oak slatted railings!
    B.box('ExtTrim', 'ISGL_Concrete', cu - hw - 0.10, cu + hw + 0.10, cv - hw - 0.10, cv + hw + 0.10, 0.000, 0.14)
    B.box('ExtTrim', 'ISGL_BuffBlock', cu - hw, cu + hw, cv - hw, cv + hw, 0.148, 0.34)
    for du in (-hw + 0.08, hw - 0.08):
        for dv in (-hw + 0.08, hw - 0.08):
            B.box('ExtTrim', 'ISGL_CreamTrim', cu + du - 0.085, cu + du + 0.085, cv + dv - 0.085, cv + dv + 0.085, 0.348, 2.52)
    # Warm natural oak/walnut slatted railings on S, W, and N sides (East side open toward South entry plaza!)
    for v_rail in (cv - hw + 0.08, cv + hw - 0.08):
        B.box('ExtTrim', 'ISGL_Walnut', cu - hw + 0.18, cu + hw - 0.18, v_rail - 0.035, v_rail + 0.035, 1.08, 1.15)
        B.box('ExtTrim', 'ISGL_Walnut', cu - hw + 0.18, cu + hw - 0.18, v_rail - 0.030, v_rail + 0.030, 0.42, 0.48)
        for bu in np.linspace(cu - hw + 0.28, cu + hw - 0.28, 10):
            B.box('ExtTrim', 'ISGL_Oak', bu - 0.018, bu + 0.018, v_rail - 0.018, v_rail + 0.018, 0.488, 1.072)
    u_rail = cu - hw + 0.08
    B.box('ExtTrim', 'ISGL_Walnut', u_rail - 0.035, u_rail + 0.035, cv - hw + 0.18, cv + hw - 0.18, 1.08, 1.15)
    B.box('ExtTrim', 'ISGL_Walnut', u_rail - 0.030, u_rail + 0.030, cv - hw + 0.18, cv + hw - 0.18, 0.42, 0.48)
    for bv in np.linspace(cv - hw + 0.28, cv + hw - 0.28, 10):
        B.box('ExtTrim', 'ISGL_Oak', u_rail - 0.018, u_rail + 0.018, bv - 0.018, bv + 0.018, 0.488, 1.072)
    # Warm sandstone-tan square gazebo entablature fascia + ceiling soffit
    B.box('ExtTrim', 'ISGL_CreamTrim', cu - hw - 0.10, cu + hw + 0.10, cv - hw - 0.10, cv + hw + 0.10, 2.528, 2.90)
    # Hanging GREATER LAFAYETTE ISLAMIC CENTER sign board mounted cleanly under SW front entablature (exact sv_sw_corner_gazebo.jpg!)
    B.box('ExtTrim', 'ISGL_DarkBronze', cu - 0.96, cu + 0.96, cv - hw + 0.04, cv - hw + 0.08, 2.02, 2.48)
    B.uv_panel('ExtTrim', 'ISGL_SignPlaque',
               (cu - 0.92, cv - hw + 0.030, 2.06), (cu + 0.92, cv - hw + 0.030, 2.06),
               (cu + 0.92, cv - hw + 0.030, 2.44), (cu - 0.92, cv - hw + 0.030, 2.44))
    # Smooth welded 24-segment patinated forest-verdigris ogee/hemisphere dome (Z = 2.91 .. 4.09)!
    dm = B.get('ExtRoof', 'ISGL_VerdigrisDome')
    n_seg, n_ring = 24, 12
    r_base, h_dome, z_d0 = 1.28, 1.18, 2.91
    ring_idx = []
    for ri in range(n_ring):
        phi = (math.pi * 0.5) * ri / n_ring
        rr = r_base * math.cos(phi)
        zr = z_d0 + h_dome * math.sin(phi)
        r0 = len(dm.verts); ring_idx.append(r0)
        for si in range(n_seg):
            th = 2.0 * math.pi * si / n_seg
            dm.verts.append(uvz_to_world(cu + rr * math.cos(th), cv + rr * math.sin(th), zr))
    apex_i = len(dm.verts); dm.verts.append(uvz_to_world(cu, cv, z_d0 + h_dome))
    for k in range(n_ring - 1):
        ra, rb = ring_idx[k], ring_idx[k + 1]
        for si in range(n_seg):
            sj = (si + 1) % n_seg
            dm.faces.append((ra + si, ra + sj, rb + sj, rb + si))
            dm.smooth_flags.append(True); dm.uvs.append(None)
    rl = ring_idx[-1]
    for si in range(n_seg):
        sj = (si + 1) % n_seg
        dm.faces.append((rl + si, rl + sj, apex_i))
        dm.smooth_flags.append(True); dm.uvs.append(None)
    # 8 subtle standing-seam ribs on the forest-verdigris dome
    for si in range(8):
        th = 2.0 * math.pi * si / 8.0
        for ri in range(n_ring - 1):
            p0 = (math.pi * 0.5) * ri / n_ring; p1 = (math.pi * 0.5) * (ri + 1) / n_ring
            r0_m = (r_base + 0.015) * math.cos(p0); r1_m = (r_base + 0.015) * math.cos(p1)
            B.rod('ExtTrim', 'ISGL_CreamTrim',
                  (cu + r0_m * math.cos(th), cv + r0_m * math.sin(th), z_d0 + h_dome * math.sin(p0)),
                  (cu + r1_m * math.cos(th), cv + r1_m * math.sin(th), z_d0 + h_dome * math.sin(p1)),
                  0.014, 0.012, segs=6)
    # Bold Gleaming Silver-Chrome Islamic Finial & Crescent Moon (Hilal) crowning the dome!
    B.cyl('ExtTrim', 'ISGL_SilverMetal', cu, cv, z_d0 + h_dome + 0.008, z_d0 + h_dome + 0.38, 0.028, segs=12)
    B.sphere('ExtTrim', 'ISGL_SilverMetal', cu, cv, z_d0 + h_dome + 0.18, 0.068, rings=8, segs=12)
    cr_zc = z_d0 + h_dome + 0.50
    cr_r = 0.17
    for k in range(12):
        a0 = math.radians(-145.0 + k * 24.0); a1 = math.radians(-145.0 + (k + 1) * 24.0)
        c45 = 0.7071
        B.rod('ExtTrim', 'ISGL_SilverMetal',
              (cu + cr_r * math.cos(a0) * c45, cv - cr_r * math.cos(a0) * c45, cr_zc + cr_r * math.sin(a0)),
              (cu + cr_r * math.cos(a1) * c45, cv - cr_r * math.cos(a1) * c45, cr_zc + cr_r * math.sin(a1)),
              0.024, 0.024, segs=8)


def add_islamic_cupola_tower(B, cu=17.45, cv=18.05, z_base=5.20, z_eave=8.85, z_peak=9.65):
    """Warm buff-tan square Islamic rooftop cupola/lantern tower w/ paired pointed-arch windows (sv_se_oblique_first_st.jpg!)."""
    hw = 1.36
    # Solid buff-tan square lantern core rising proudly above the NE annex/Qibla roof junction!
    B.box('ExtTrim', 'ISGL_BuffBlock', cu - hw, cu + hw, cv - hw, cv + hw, z_base, z_eave)
    # Upper cornice belt + shallow 4-plane dark shingle hipped cap
    B.box('ExtTrim', 'ISGL_CreamTrim', cu - hw - 0.10, cu + hw + 0.10, cv - hw - 0.10, cv + hw + 0.10, z_eave + 0.008, z_eave + 0.14)
    ov = hw + 0.16
    z_c0 = z_eave + 0.148
    for p0, p1 in [
        ((cu - ov, cv - ov, z_c0), (cu + ov, cv - ov, z_c0)),
        ((cu + ov, cv - ov, z_c0), (cu + ov, cv + ov, z_c0)),
        ((cu + ov, cv + ov, z_c0), (cu - ov, cv + ov, z_c0)),
        ((cu - ov, cv + ov, z_c0), (cu - ov, cv - ov, z_c0)),
    ]:
        B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [p0, p1, (cu, cv, z_peak)], thick=0.10)
    # Paired dark pointed-arch (ogival) Islamic windows on all 4 lantern faces!
    z_w0, z_w1, z_wp = z_eave - 1.05, z_eave - 0.50, z_eave - 0.18
    for face in ('E', 'S', 'W', 'N'):
        for off in (-0.52, 0.52):
            w_h = 0.30
            if face in ('E', 'W'):
                u_f = cu + (hw + 0.018 if face == 'E' else -hw - 0.018)
                u_b = u_f + (0.025 if face == 'E' else -0.025)
                B.box('ExtTrim', 'ISGL_DarkBronze', min(u_f, u_b), max(u_f, u_b), cv + off - w_h, cv + off + w_h, z_w0, z_w1)
                b = B.get('ExtTrim', 'ISGL_DarkBronze')
                pts_a = [(u_f, cv + off - w_h, z_w1), (u_f, cv + off + w_h, z_w1), (u_f, cv + off, z_wp)]
                pts_b = [(u_b, cv + off - w_h, z_w1), (u_b, cv + off + w_h, z_w1), (u_b, cv + off, z_wp)]
                wa = [uvz_to_world(*p) for p in pts_a]; wb = [uvz_to_world(*p) for p in pts_b]
                b.add_poly(wa); b.add_poly(list(reversed(wb)))
                for k in range(3):
                    kn = (k + 1) % 3
                    b.add_quad(wa[k], wa[kn], wb[kn], wb[k])
            else:
                v_f = cv + (hw + 0.018 if face == 'N' else -hw - 0.018)
                v_b = v_f + (0.025 if face == 'N' else -0.025)
                B.box('ExtTrim', 'ISGL_DarkBronze', cu + off - w_h, cu + off + w_h, min(v_f, v_b), max(v_f, v_b), z_w0, z_w1)
                b = B.get('ExtTrim', 'ISGL_DarkBronze')
                pts_a = [(cu + off - w_h, v_f, z_w1), (cu + off + w_h, v_f, z_w1), (cu + off, v_f, z_wp)]
                pts_b = [(cu + off - w_h, v_b, z_w1), (cu + off + w_h, v_b, z_w1), (cu + off, v_b, z_wp)]
                wa = [uvz_to_world(*p) for p in pts_a]; wb = [uvz_to_world(*p) for p in pts_b]
                b.add_poly(wa); b.add_poly(list(reversed(wb)))
                for k in range(3):
                    kn = (k + 1) % 3
                    b.add_quad(wa[k], wa[kn], wb[kn], wb[k])


def build_exterior(B):
    """Photo-faithful exterior matching April 2026 Street View (6 angles) & Esri z20 orthophoto on exact GIS FID 771!"""
    # =========================================================================
    # 1. SOUTH FACADE — 1022 FIRST ST (V = 0.00, U = 0.00 .. 22.245, sv_south_front_first_st.jpg!)
    # =========================================================================
    s_ops = [
        (0.00, 3.85, 0.00, 3.22),  # SW Open-Through Recessed Entry Loggia opening (pier is pure BuffBlock)!
    ]
    # SW 2F small transom + right 2F/1F square windows flanking loggia
    add_wall_window(B, 'U', V_S, -1, 2.35, 3.05, 5.42, 5.96, s_ops)
    add_wall_window(B, 'U', V_S, -1, 4.95, 5.85, 1.15, 2.15, s_ops)
    add_wall_window(B, 'U', V_S, -1, 4.95, 5.85, 4.88, 5.88, s_ops)
    # Center-West Steep Gable Bay (U = 6.90 .. 13.50): symmetric 2x2 square dark windows!
    for uw in (8.25, 11.25):
        add_wall_window(B, 'U', V_S, -1, uw, uw + 0.96, 1.15, 2.15, s_ops)
        add_wall_window(B, 'U', V_S, -1, uw, uw + 0.96, 4.88, 5.88, s_ops)
    # East Main Section (U = 13.50 .. 22.245): 2 vertical buff-block window bands (2x2 square windows!)
    for uw in (15.05, 18.65):
        add_wall_window(B, 'U', V_S, -1, uw, uw + 1.05, 1.15, 2.15, s_ops)
        add_wall_window(B, 'U', V_S, -1, uw, uw + 1.05, 4.88, 5.88, s_ops)
    add_punched_wall(B, 'U', V_S, U_W, U_E, 0.00, Z_EAVE_MAIN, WALL_T, -1, s_ops)
    # Center South Steep Triangular Brick Gable (tucked >= 25mm clear below roof shingle underside -> ZERO SAT overlap!)
    add_gable_triangle(B, 'U', V_S, 10.20, 2.98, Z_EAVE_MAIN, Z_PEAK_MAIN - 0.34, 0.22, -1)
    # Small buff-tan rectangular date tablet centered near South gable apex (sv_south_front_first_st.jpg!)
    B.box('ExtTrim', 'ISGL_BuffBlock', 9.75, 10.65, V_S - 0.045, V_S - 0.010, 7.95, 8.32)

    # Signature South Buff-Tan Plinth Base + Vertical Architectural Pilasters + SW 3-Stepped Ziggurat Surround!
    # Continuous plinth base east of SW loggia (U=3.88..22.28, Z=0.008..0.78, proud 35mm off brick!)
    B.box('ExtTrim', 'ISGL_BuffBlock', 3.88, U_E + 0.04, V_S - 0.045, V_S - 0.010, 0.008, 0.78)
    # SW Corner Buff-Tan Square Pier supporting open-through entry loggia (strictly disjoint from brick!)
    B.box('ExtTrim', 'ISGL_BuffBlock', -0.05, 0.56, -0.05, 0.56, 0.000, 3.208)
    # 3-Stepped Ziggurat Buff-Tan Entry Surround rising East -> West above SW loggia (exact sv_south_front_first_st.jpg!)
    B.box('ExtTrim', 'ISGL_BuffBlock', -0.04, 1.75, V_S - 0.055, V_S - 0.012, 3.22, 5.35)
    B.box('ExtTrim', 'ISGL_BuffBlock', 1.75, 2.95, V_S - 0.055, V_S - 0.012, 3.22, 4.65)
    B.box('ExtTrim', 'ISGL_BuffBlock', 2.95, 4.18, V_S - 0.055, V_S - 0.012, 3.22, 3.92)
    B.box('ExtTrim', 'ISGL_BuffBlock', 3.86, 4.18, V_S - 0.055, V_S - 0.012, 0.788, 3.208)
    # Vertical Buff-Tan Pilaster Strips along South facade (flanking gable & framing East 2-window columns!)
    for pa, pb in [(4.82, 5.98), (6.52, 7.12), (13.28, 13.88), (14.92, 16.22), (18.52, 19.82), (21.55, 22.30)]:
        # Split cleanly around windows where window columns align inside the buff stripe!
        if pa in (4.82, 14.92, 18.52):
            B.box('ExtTrim', 'ISGL_BuffBlock', pa, pb, V_S - 0.036, V_S - 0.010, 0.788, 1.04)
            B.box('ExtTrim', 'ISGL_BuffBlock', pa, pb, V_S - 0.036, V_S - 0.010, 2.18, 4.76)
            B.box('ExtTrim', 'ISGL_BuffBlock', pa, pb, V_S - 0.036, V_S - 0.010, 5.92, Z_EAVE_MAIN - 0.02)
        else:
            B.box('ExtTrim', 'ISGL_BuffBlock', pa, pb, V_S - 0.042, V_S - 0.010, 0.788, Z_EAVE_MAIN - 0.02)
    # Matching sandstone-tan vertical downspouts flanking South gable (sv_south_front_first_st.jpg!)
    for dsu in (6.82, 13.58):
        B.box('ExtTrim', 'ISGL_CreamTrim', dsu - 0.045, dsu + 0.045, V_S - 0.11, V_S - 0.052, 0.08, Z_EAVE_MAIN - 0.06)
    # Black LED exterior wall-pack sconces along South facade
    for su in (7.45, 14.25):
        B.box('ExtTrim', 'ISGL_DarkBronze', su - 0.14, su + 0.14, V_S - 0.12, V_S - 0.012, 3.65, 3.86)
    # Row of 5 authentic organic tapered pyramidal dark-pine arborvitae evergreen shrubs along First St (sv_south_front_first_st.jpg!)
    for idx_e, eu in enumerate((12.0, 14.0, 14.9, 16.5, 21.7)):
        h_sc = 1.0 + 0.08 * ((idx_e * 3) % 3 - 1)
        B.cyl('ExtTrim', 'ISGL_Walnut', eu, V_S - 0.56, 0.008, 0.24, 0.052, segs=8)
        # Sleek dense pyramidal arborvitae foliage spire: layered tapered foliage cones + subtle organic side sprigs
        for tier in range(6):
            zt0 = (0.20 + tier * 0.22) * h_sc
            zt1 = (0.56 + tier * 0.22) * h_sc
            t_frac = tier / 5.0
            r_bot = (0.33 * (1.0 - 0.72 * t_frac)) * h_sc
            r_top = (0.16 * (1.0 - 0.85 * t_frac)) * h_sc
            B.rod('ExtTrim', 'ISGL_Evergreen', (eu, V_S - 0.56, zt0), (eu, V_S - 0.56, zt1), r_bot, r_top, segs=9)
            n_sp = max(4, 7 - tier)
            for k in range(n_sp):
                ang = (2.0 * math.pi * k / n_sp) + tier * 0.72 + idx_e * 1.1
                rad_o = r_bot * 0.52
                du = math.cos(ang) * rad_o
                dv = math.sin(ang) * rad_o
                B.rod('ExtTrim', 'ISGL_Evergreen',
                      (eu + du * 0.65, V_S - 0.56 + dv * 0.65, zt0 + 0.02),
                      (eu + du * 1.05, V_S - 0.56 + dv * 1.05, zt0 + 0.24 * h_sc),
                      r_bot * 0.42, r_bot * 0.14, segs=6)
        B.rod('ExtTrim', 'ISGL_Evergreen', (eu, V_S - 0.56, 1.48 * h_sc), (eu, V_S - 0.56, 1.78 * h_sc), 0.11 * h_sc, 0.015, segs=7)

    # =========================================================================
    # 2. WEST FACADE — N. RUSSELL ST (U = 0.00, V = 0.00 .. 21.12, sv_west_russell_st.jpg!)
    # =========================================================================
    w_ops = [
        (0.37, 3.85, 0.00, 3.22),  # SW Open-Through Recessed Entry Loggia West opening!
    ]
    # Small 2F square transom above West SW ziggurat step (exact sv_sw_corner_gazebo.jpg!)
    add_wall_window(B, 'V', U_W, -1, 2.35, 3.05, 5.42, 5.96, w_ops)
    # Center-West Steep Gable Bay (V = 7.20 .. 14.00): 2x2 square dark windows!
    for vw in (8.35, 11.45):
        add_wall_window(B, 'V', U_W, -1, vw, vw + 0.96, 1.15, 2.15, w_ops)
        add_wall_window(B, 'V', U_W, -1, vw, vw + 0.96, 4.88, 5.88, w_ops)
    # North-West Brick Bay (V = 14.00 .. 21.12): red metal side door + low NW basement window + upper NW 2F window!
    add_ext_door(B, 'V', U_W, -1, 14.65, 15.72, Z_L1, 2.38, w_ops, door_mat='ISGL_DoorRed', has_glass=False)
    add_wall_window(B, 'V', U_W, -1, 19.15, 20.15, 0.42, 1.05, w_ops)
    add_wall_window(B, 'V', U_W, -1, 19.15, 20.15, 4.88, 5.88, w_ops)
    add_punched_wall(B, 'V', U_W, V_S + 0.372, V_N, 0.00, Z_EAVE_MAIN, WALL_T, -1, w_ops, pl_lo=0.02, pl_hi=0.38)
    # Center West Steep Triangular Brick Gable (tucked >= 25mm below roof shingle underside -> ZERO SAT overlap!)
    add_gable_triangle(B, 'V', U_W, 10.60, 3.08, Z_EAVE_MAIN, Z_PEAK_MAIN - 0.34, 0.22, -1)
    B.box('ExtTrim', 'ISGL_CreamTrim', U_W - 0.11, U_W - 0.052, 14.04, 14.13, 0.08, Z_EAVE_MAIN - 0.06)
    # West Buff-Tan Plinth, Vertical Pilasters & SW Stepped Ziggurat Return
    B.box('ExtTrim', 'ISGL_BuffBlock', U_W - 0.045, U_W - 0.010, 3.88, 14.60, 0.008, 0.78)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_W - 0.045, U_W - 0.010, 15.76, 19.10, 0.008, 0.78)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_W - 0.045, U_W - 0.010, 20.20, V_N + 0.04, 0.008, 0.78)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_W - 0.055, U_W - 0.012, -0.04, 1.75, 3.22, 5.35)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_W - 0.055, U_W - 0.012, 1.75, 2.95, 3.22, 4.65)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_W - 0.055, U_W - 0.012, 2.95, 4.18, 3.22, 3.92)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_W - 0.055, U_W - 0.012, 3.86, 4.18, 0.788, 3.208)
    for pa, pb in [(6.82, 7.42), (13.78, 14.38), (20.45, V_N + 0.04)]:
        B.box('ExtTrim', 'ISGL_BuffBlock', U_W - 0.042, U_W - 0.010, pa, pb, 0.788, Z_EAVE_MAIN - 0.02)

    # =========================================================================
    # 3. SW RECESSED CORNER ENTRY LOGGIA INTERIOR WALLS, DOORS & PACKED SIGN PLAQUE!
    # =========================================================================
    # Paved concrete loggia floor (strictly disjoint from SW corner pier & outer walls!) + ceiling soffit
    B.box('ExtTrim', 'ISGL_Concrete', 0.572, 3.838, 0.012, 3.838, 0.008, Z_L1 - 0.008)
    B.box('ExtTrim', 'ISGL_Concrete', 0.012, 0.558, 0.572, 3.838, 0.008, Z_L1 - 0.008)
    B.box('ExtTrim', 'ISGL_CeilingWhite', 0.57, 3.84, 0.57, 3.84, 3.16, 3.21)
    # Recessed North-facing back wall of SW loggia (V = 3.85, U = 0.38..4.122 — strictly behind East Foyer plaster!) w/ MAIN GLAZED DOUBLE ENTRANCE DOORS!
    log_n_ops = []
    add_ext_door(B, 'U', 3.85, -1, 1.15, 2.75, Z_L1, 2.52, log_n_ops, door_mat='ISGL_DarkBronze', has_glass=True)
    add_punched_wall(B, 'U', 3.85, 0.38, 4.122, Z_L1 + 0.008, 3.21, 0.34, -1, log_n_ops, mat='ISGL_BuffBlock', pl_lo=0.02, pl_hi=0.0)
    # Recessed West-facing side wall of SW loggia (U = 3.85, V = 0.38..3.83)
    add_punched_wall(B, 'V', 3.85, 0.38, 3.83, Z_L1 + 0.008, 3.21, 0.34, -1, [], mat='ISGL_BuffBlock', pl_lo=0.02, pl_hi=0.02)
    # Seamless continuous white interior plaster sheet wrapping East face of SW loggia (U=4.138..4.190, V=3.814..4.190) -> ZERO raw sandstone indoors!
    B.box('IntWall', 'ISGL_Plaster', 4.138, 4.190, 3.814, 4.190, Z_L1 + 0.016, 3.194)
    # Finished dark-wood interior doorway casing & threshold sill wrapping inside jambs of SW glazed entrance doors!
    B.box('IntTrim', 'ISGL_DarkWood', 1.160, 1.204, 4.060, 4.198, Z_L1 + 0.028, 2.512)
    B.box('IntTrim', 'ISGL_DarkWood', 2.696, 2.740, 4.060, 4.198, Z_L1 + 0.028, 2.512)
    B.box('IntTrim', 'ISGL_DarkWood', 1.210, 2.690, 4.060, 4.198, 2.464, 2.512)
    B.box('ExtTrim', 'ISGL_DarkBronze', 1.160, 2.740, 4.058, 4.196, Z_L1 + 0.008, Z_L1 + 0.022)
    # Continuous dark-walnut baseboards wrapping SW Foyer corner cleanly (10mm proud of U=4.190 / V=4.190 plaster!)
    B.box('IntTrim', 'ISGL_DarkWood', 2.76, 4.225, 4.200, 4.225, Z_L1 + 0.014, Z_L1 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 4.200, 4.225, 0.42, 4.192, Z_L1 + 0.014, Z_L1 + 0.12)
    # Crisp UV-mapped GREATER LAFAYETTE ISLAMIC CENTER sign plaque mounted inside SW entry loggia above main glass doors!
    B.box('ExtTrim', 'ISGL_DarkBronze', 0.85, 3.35, 3.79, 3.83, 2.58, 3.10)
    B.uv_panel('ExtTrim', 'ISGL_SignPlaque', (0.89, 3.782, 2.62), (3.31, 3.782, 2.62), (3.31, 3.782, 3.06), (0.89, 3.782, 3.06))

    # =========================================================================
    # 4. EAST MAIN FACADE (U = 22.245, V = 0.00..10.043, sv_se_oblique_first_st.jpg!)
    # =========================================================================
    e_ops = []
    add_ext_door(B, 'V', U_E, +1, 0.92, 1.98, Z_L1, 2.38, e_ops, door_mat='ISGL_WhiteSteel', has_glass=False)
    add_punched_wall(B, 'V', U_E, V_S + 0.372, V_E_END, 0.00, Z_EAVE_MAIN, WALL_T, +1, e_ops, pl_lo=0.02, pl_hi=0.02)
    # East Buff-Tan Plinth, Corner Pilasters & 2x3 Detailed Louvered Mechanical Grilles (exact sv_se_oblique_first_st.jpg!)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_E + 0.010, U_E + 0.045, 2.02, V_E_END, 0.008, 0.78)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_E + 0.010, U_E + 0.045, -0.04, 0.76, 0.008, Z_EAVE_MAIN - 0.02)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_E + 0.010, U_E + 0.045, V_E_END - 0.72, V_E_END + 0.02, 0.788, Z_EAVE_MAIN - 0.02)
    for lv_v in (7.85, 8.65):
        for lv_z in (2.05, 2.55, 3.05):
            # Sandstone-tan louvered vent frame w/ recessed dark-bronze back + 4 horizontal louver blades!
            B.box('ExtTrim', 'ISGL_DarkBronze', U_E + 0.012, U_E + 0.032, lv_v + 0.03, lv_v + 0.59, lv_z + 0.03, lv_z + 0.35)
            B.box('ExtTrim', 'ISGL_CreamTrim', U_E + 0.012, U_E + 0.056, lv_v, lv_v + 0.024, lv_z, lv_z + 0.38)
            B.box('ExtTrim', 'ISGL_CreamTrim', U_E + 0.012, U_E + 0.056, lv_v + 0.596, lv_v + 0.62, lv_z, lv_z + 0.38)
            B.box('ExtTrim', 'ISGL_CreamTrim', U_E + 0.012, U_E + 0.056, lv_v + 0.028, lv_v + 0.592, lv_z, lv_z + 0.024)
            B.box('ExtTrim', 'ISGL_CreamTrim', U_E + 0.012, U_E + 0.056, lv_v + 0.028, lv_v + 0.592, lv_z + 0.356, lv_z + 0.38)
            for bl in range(4):
                zb_l = lv_z + 0.068 + bl * 0.072
                B.box('ExtTrim', 'ISGL_CreamTrim', U_E + 0.038, U_E + 0.058, lv_v + 0.032, lv_v + 0.588, zb_l, zb_l + 0.028)

    # =========================================================================
    # 5. NORTH MAIN FACADE (V = 21.12, U = 0.00..11.12, sv_nw_oblique_russell_st.jpg!)
    # =========================================================================
    n_ops = []
    add_ext_door(B, 'U', V_N, +1, 7.65, 8.70, Z_L1, 2.38, n_ops, door_mat='ISGL_DoorRed', has_glass=False)
    add_wall_window(B, 'U', V_N, +1, 2.40, 3.40, 1.15, 2.15, n_ops)
    add_wall_window(B, 'U', V_N, +1, 2.40, 3.40, 4.88, 5.88, n_ops)
    add_punched_wall(B, 'U', V_N, U_W + 0.372, U_N_END, 0.00, Z_EAVE_MAIN, WALL_T, +1, n_ops, pl_lo=0.02, pl_hi=0.02)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_W + 0.36, 7.60, V_N + 0.010, V_N + 0.045, 0.008, 0.78)
    B.box('ExtTrim', 'ISGL_BuffBlock', 8.74, U_N_END, V_N + 0.010, V_N + 0.045, 0.008, 0.78)
    B.box('ExtTrim', 'ISGL_BuffBlock', -0.04, 0.72, V_N + 0.010, V_N + 0.045, 0.788, Z_EAVE_MAIN - 0.02)
    B.box('ExtTrim', 'ISGL_BuffBlock', U_N_END - 0.68, U_N_END, V_N + 0.010, V_N + 0.045, 0.788, Z_EAVE_MAIN - 0.02)

    # =========================================================================
    # 6. MAIN 45-DEG NE QIBLA DIAGONAL WALL (v03=(11.12,21.12) -> v10=(22.245,10.043))
    # =========================================================================
    # Thick solid brick exterior + white plaster interior Qibla wall rising full 2 stories (Z=0..6.55)!
    # Punched cleanly at Z=0.14..2.50 on the lower SE-NE side for doorway connecting Main Hall into NE Annex!
    def qibla_prism(u_a, v_a, u_b, v_b, t_in, z0, z1, grp, mat, off_out=0.0):
        # Unit normal pointing NE (+0.7071, +0.7071)
        nx, ny = 0.7071, 0.7071
        p0 = (u_a + nx * off_out, v_a + ny * off_out)
        p1 = (u_b + nx * off_out, v_b + ny * off_out)
        p2 = (u_b + nx * (off_out - t_in), v_b + ny * (off_out - t_in))
        p3 = (u_a + nx * (off_out - t_in), v_a + ny * (off_out - t_in))
        B.prism(grp, mat, [p0, p1, p2, p3], z0, z1)

    # Exterior brick layer (0.29m thick) + Interior SW plaster (Prayer Hall, full corner-to-corner!) + Interior NE plaster (Annex!)
    qibla_prism(11.12, 21.145, 14.00, 18.265, 0.29, 0.00, Z_EAVE_MAIN, 'ExtWall', 'ISGL_Brick')
    qibla_prism(16.20, 16.065, 22.245, 10.020, 0.29, 0.00, Z_EAVE_MAIN, 'ExtWall', 'ISGL_Brick')
    qibla_prism(14.00, 18.265, 16.20, 16.065, 0.29, 2.55, Z_EAVE_MAIN, 'ExtWall', 'ISGL_Brick')
    # SW Prayer Hall & 2F Women's Gallery full corner-to-corner plaster strictly ON U+V=32.265 (flush behind Mihrab, ZERO raw brick!)
    qibla_prism(11.260, 21.005, 14.000, 18.265, 0.055, Z_L1 + 0.008, Z_EAVE_MAIN - 0.04, 'IntWall', 'ISGL_Plaster', off_out=-0.305)
    qibla_prism(16.200, 16.065, 22.135, 10.130, 0.055, Z_L1 + 0.008, Z_EAVE_MAIN - 0.04, 'IntWall', 'ISGL_Plaster', off_out=-0.305)
    qibla_prism(14.000, 18.265, 16.200, 16.065, 0.055, 2.55, Z_EAVE_MAIN - 0.04, 'IntWall', 'ISGL_Plaster', off_out=-0.305)
    # NE Annex back-of-Qibla white plaster lining (strictly clear of Annex notch brick, ZERO raw brick indoors!)
    qibla_prism(12.78, 19.485, 14.00, 18.265, 0.050, Z_L1 + 0.008, Z_EAVE_ANNEX - 0.16, 'IntWall', 'ISGL_Plaster', off_out=0.072)
    qibla_prism(16.20, 16.065, 20.82, 11.445, 0.050, Z_L1 + 0.008, Z_EAVE_ANNEX - 0.16, 'IntWall', 'ISGL_Plaster', off_out=0.072)
    qibla_prism(14.00, 18.265, 16.20, 16.065, 0.050, 2.55, Z_EAVE_ANNEX - 0.16, 'IntWall', 'ISGL_Plaster', off_out=0.072)
    # Finished 3-sided dark-walnut portal jambs & header framing Prayer Hall <-> NE Annex wide archway (20mm clear of Z=2.55!)
    B.rbox('IntTrim', 'ISGL_Walnut', 13.94, 18.14, 1.34, 0.075, 0.46, 2.36, yaw_deg=135.0)
    B.rbox('IntTrim', 'ISGL_Walnut', 16.06, 16.02, 1.34, 0.075, 0.46, 2.36, yaw_deg=135.0)
    B.rbox('IntTrim', 'ISGL_Walnut', 15.00, 17.08, 2.49, 3.06, 0.46, 0.07, yaw_deg=135.0)

    # =========================================================================
    # 7. LOWER STEPPED-DOWN NE ANNEX (exact GIS v04-v05-v06-v07-v08-v09, sv_se_oblique_first_st.jpg!)
    # =========================================================================
    # North Annex Wall (V = 20.98, U = 13.44 .. 20.32) — full corner-to-corner interior plaster!
    na_ops = []
    add_wall_window(B, 'U', 20.98, +1, 15.80, 16.90, 1.15, 2.25, na_ops)
    add_punched_wall(B, 'U', 20.98, 13.44, 20.32, 0.00, Z_EAVE_ANNEX, WALL_T, +1, na_ops, pl_lo=0.02, pl_hi=0.02)
    # East Annex Wall (U = 22.08, V = 12.23 .. 19.41) w/ 1F windows + pitched East gable & upper attic gable window!
    ea_ops = []
    add_wall_window(B, 'V', 22.08, +1, 16.40, 17.35, 1.15, 2.25, ea_ops)
    add_wall_window(B, 'V', 22.08, +1, 14.20, 15.05, 1.15, 2.25, ea_ops)
    add_punched_wall(B, 'V', 22.08, 12.23, 19.41, 0.00, Z_EAVE_ANNEX, WALL_T, +1, ea_ops, pl_lo=0.02, pl_hi=0.02)
    add_gable_triangle(B, 'V', 22.08, 15.82, 3.45, Z_EAVE_ANNEX, Z_RIDGE_ANNEX - 0.18, 0.22, +1)
    # Upper recessed dark-framed East Annex gable window matching sv_se_oblique_first_st.jpg!
    B.box('ExtTrim', 'ISGL_DarkBronze', 22.09, 22.14, 15.42, 16.22, 4.65, 5.55)
    B.box('ExtTrim', 'ISGL_BuffBlock', 22.09, 22.15, 15.38, 16.26, 4.55, 4.64)
    # NE 45-deg Corner Chamfer Wall (v06=(20.32,20.98) -> v07=(22.08,19.41)) + full interior plaster!
    qibla_prism(20.32, 20.98, 22.08, 19.41, 0.29, 0.00, Z_EAVE_ANNEX, 'ExtWall', 'ISGL_Brick')
    qibla_prism(20.08, 20.96, 22.06, 19.16, 0.055, Z_L1 + 0.016, Z_EAVE_ANNEX - 0.16, 'IntWall', 'ISGL_Plaster', off_out=-0.305)
    # Two 45-deg Recessed Annex Return Walls + full white interior plaster liners (>= 25mm clear of brick + sealed NW corner!)
    B.prism('ExtWall', 'ISGL_Brick', [(12.40, 19.96), (13.44, 20.98), (13.66, 20.76), (12.62, 19.74)], 0.00, Z_EAVE_ANNEX)
    B.prism('IntWall', 'ISGL_Plaster', [(12.74, 19.68), (13.74, 20.68), (13.80, 20.62), (12.80, 19.62)], Z_L1 + 0.008, Z_EAVE_ANNEX - 0.16)
    # Airtight NW Annex corner plaster post bridging Qibla back-plaster & NW notch plaster (eliminates dark vertical slit left of fridge!)
    B.box('IntWall', 'ISGL_Plaster', 12.70, 12.86, 19.46, 19.66, Z_L1 + 0.008, Z_EAVE_ANNEX - 0.16)
    B.prism('ExtWall', 'ISGL_Brick', [(21.17, 11.05), (22.08, 12.23), (21.84, 12.42), (20.93, 11.24)], 0.00, Z_EAVE_ANNEX)
    B.prism('IntWall', 'ISGL_Plaster', [(20.80, 11.35), (21.70, 12.53), (21.64, 12.58), (20.74, 11.40)], Z_L1 + 0.008, Z_EAVE_ANNEX - 0.16)
    B.rbox('ExtTrim', 'ISGL_DoorRed', 21.66, 11.61, 1.26, 0.92, 0.06, 2.22, yaw_deg=52.0)
    # Continuous Buff-Tan Plinth around NE Annex
    B.box('ExtTrim', 'ISGL_BuffBlock', 13.44, 20.32, 20.99, 21.025, 0.008, 0.78)
    B.box('ExtTrim', 'ISGL_BuffBlock', 22.09, 22.125, 12.23, 19.41, 0.008, 0.78)

    # =========================================================================
    # 8. WATERTIGHT PLANAR MAIN HIP ROOF + SOUTH/WEST CROSS-GABLES + NE ANNEX ROOF + CUPOLA!
    # =========================================================================
    ov = 0.28
    u0_r, u1_r = U_W - ov, U_E + ov
    v0_r, v1_r = V_S - ov, V_N + ov
    # Central pyramidal hip apex (matches exact ridge intersection in esri_aerial_z20_isgl.jpg!)
    u_pk, v_pk = 10.20, 10.60
    # 45-deg Qibla eave line shifted outward by ov along (+0.707, +0.707) -> U + V = 32.265 + 0.40 = 32.665
    q_eave = QIBLA_SUM + 0.40
    u_q_n = q_eave - v1_r   # 11.265
    v_q_e = q_eave - u1_r   # 10.140
    # South & West Cross-Gable eave corners
    sg_a, sg_b = 6.90, 13.50   # South gable base U=6.90..13.50 (peak U=10.20)
    wg_a, wg_b = 7.20, 14.00   # West gable base V=7.20..14.00 (peak V=10.60)
    ze, zp = Z_EAVE_MAIN - 0.04, Z_PEAK_MAIN

    # 8a. Main 5-Edge Hip Roof Slopes (punched cleanly around South & West Cross-Gables!)
    # South-West Hip Slope: (u0_r, v0_r) -> (sg_a, v0_r) -> (u_pk, v_pk)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(u0_r, v0_r, ze), (sg_a, v0_r, ze), (u_pk, v_pk, zp)], thick=0.20)
    # South-East Hip Slope: (sg_b, v0_r) -> (u1_r, v0_r) -> (u_pk, v_pk)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(sg_b, v0_r, ze), (u1_r, v0_r, ze), (u_pk, v_pk, zp)], thick=0.20)
    # East Hip Slope: (u1_r, v0_r) -> (u1_r, v_q_e) -> (u_pk, v_pk)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(u1_r, v0_r, ze), (u1_r, v_q_e, ze), (u_pk, v_pk, zp)], thick=0.20)
    # 45-deg NE Qibla Hip Slope: (u1_r, v_q_e) -> (u_q_n, v1_r) -> (u_pk, v_pk)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(u1_r, v_q_e, ze), (u_q_n, v1_r, ze), (u_pk, v_pk, zp)], thick=0.20)
    # North Hip Slope: (u_q_n, v1_r) -> (u0_r, v1_r) -> (u_pk, v_pk)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(u_q_n, v1_r, ze), (u0_r, v1_r, ze), (u_pk, v_pk, zp)], thick=0.20)
    # West-North Hip Slope: (u0_r, v1_r) -> (u0_r, wg_b) -> (u_pk, v_pk)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(u0_r, v1_r, ze), (u0_r, wg_b, ze), (u_pk, v_pk, zp)], thick=0.20)
    # West-South Hip Slope: (u0_r, wg_a) -> (u0_r, v0_r) -> (u_pk, v_pk)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(u0_r, wg_a, ze), (u0_r, v0_r, ze), (u_pk, v_pk, zp)], thick=0.20)

    # 8b. South Cross-Gable Roof Slopes (planar triangles offset 10mm above hip valley edges -> ZERO same-mat roof SAT overlap!)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(sg_a + 0.012, v0_r, ze + 0.012), (u_pk, v_pk - 0.012, zp + 0.012), (u_pk, v0_r, zp + 0.012)], thick=0.18)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(u_pk + 0.008, v0_r, zp + 0.012), (u_pk + 0.008, v_pk - 0.012, zp + 0.012), (sg_b - 0.012, v0_r, ze + 0.012)], thick=0.18)
    # West Cross-Gable Roof Slopes (planar triangles offset 10mm above hip valley edges -> ZERO same-mat roof SAT overlap!)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(u0_r, wg_a + 0.012, ze + 0.012), (u0_r, v_pk, zp + 0.012), (u_pk - 0.012, v_pk, zp + 0.012)], thick=0.18)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [(u_pk - 0.012, v_pk + 0.008, zp + 0.012), (u0_r, v_pk + 0.008, zp + 0.012), (u0_r, wg_b - 0.012, ze + 0.012)], thick=0.18)

    # Clean Warm Sandstone-Tan Eave Fascia + Dark-Bronze Drip Edge (proud OUTSIDE shingle edge -> ZERO checkerboard!)
    for fa, fb in [(u0_r - 0.04, sg_a - 0.01), (sg_b + 0.01, u1_r + 0.04)]:
        B.box('ExtTrim', 'ISGL_CreamTrim', fa, fb, v0_r - 0.045, v0_r - 0.010, Z_EAVE_MAIN - 0.25, Z_EAVE_MAIN - 0.03)
        B.box('ExtTrim', 'ISGL_DarkBronze', fa, fb, v0_r - 0.052, v0_r - 0.010, Z_EAVE_MAIN - 0.022, Z_EAVE_MAIN + 0.025)
    for fa, fb in [(v0_r - 0.01, wg_a - 0.01), (wg_b + 0.01, v1_r + 0.04)]:
        B.box('ExtTrim', 'ISGL_CreamTrim', u0_r - 0.045, u0_r - 0.010, fa, fb, Z_EAVE_MAIN - 0.25, Z_EAVE_MAIN - 0.03)
        B.box('ExtTrim', 'ISGL_DarkBronze', u0_r - 0.052, u0_r - 0.010, fa, fb, Z_EAVE_MAIN - 0.022, Z_EAVE_MAIN + 0.025)
    B.box('ExtTrim', 'ISGL_CreamTrim', u1_r + 0.010, u1_r + 0.045, v0_r - 0.01, v_q_e - 0.01, Z_EAVE_MAIN - 0.25, Z_EAVE_MAIN - 0.03)
    B.box('ExtTrim', 'ISGL_DarkBronze', u1_r + 0.010, u1_r + 0.052, v0_r - 0.01, v_q_e - 0.01, Z_EAVE_MAIN - 0.022, Z_EAVE_MAIN + 0.025)
    B.box('ExtTrim', 'ISGL_CreamTrim', u0_r - 0.01, u_q_n - 0.01, v1_r + 0.010, v1_r + 0.045, Z_EAVE_MAIN - 0.25, Z_EAVE_MAIN - 0.03)
    B.box('ExtTrim', 'ISGL_DarkBronze', u0_r - 0.01, u_q_n - 0.01, v1_r + 0.010, v1_r + 0.052, Z_EAVE_MAIN - 0.022, Z_EAVE_MAIN + 0.025)
    # Mitered sandstone-tan rake bargeboards crowning South & West Gables!
    B.rod('ExtTrim', 'ISGL_CreamTrim', (sg_a, v0_r - 0.04, ze - 0.04), (u_pk, v0_r - 0.04, zp + 0.03), 0.088, 0.088, segs=8)
    B.rod('ExtTrim', 'ISGL_CreamTrim', (sg_b, v0_r - 0.04, ze - 0.04), (u_pk, v0_r - 0.04, zp + 0.03), 0.088, 0.088, segs=8)
    B.rod('ExtTrim', 'ISGL_CreamTrim', (u0_r - 0.04, wg_a, ze - 0.04), (u0_r - 0.04, v_pk, zp + 0.03), 0.088, 0.088, segs=8)
    B.rod('ExtTrim', 'ISGL_CreamTrim', (u0_r - 0.04, wg_b, ze - 0.04), (u0_r - 0.04, v_pk, zp + 0.03), 0.088, 0.088, segs=8)
    # Subtle silver rooftop exhaust vents near central apex (exact esri_aerial_z20_isgl.jpg!)
    B.box('ExtRoof', 'ISGL_SilverMetal', 10.65, 11.15, 10.25, 10.85, 9.15, 9.48)
    B.cyl('ExtRoof', 'ISGL_SilverMetal', 19.60, 8.20, 7.25, 7.95, 0.08, segs=12)

    # 8c. Lower NE Annex Pitched Gable/Hip Shingle Roof (eave Z=4.39 -> ridge Z=6.75, clean overhang + North fascia!)
    za_e, za_r = Z_EAVE_ANNEX + 0.04, Z_RIDGE_ANNEX
    # Ridge runs West-East from (15.65, 16.55, za_r) to East gable apex (22.36, 15.82, za_r)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [
        (21.15, 11.00, za_e), (22.36, 12.05, za_e), (22.36, 15.82, za_r), (15.65, 16.55, za_r)
    ], thick=0.18)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [
        (22.36, 15.82, za_r), (22.36, 19.65, za_e), (20.45, 21.22, za_e), (15.65, 16.55, za_r)
    ], thick=0.18)
    B.sloped_poly('ExtRoof', 'ISGL_RoofShingle', [
        (20.45, 21.22, za_e), (13.30, 21.22, za_e), (12.30, 19.95, za_e), (15.65, 16.55, za_r)
    ], thick=0.18)
    # North Annex eave sandstone-tan fascia + dark drip edge (clean eave line!)
    B.box('ExtTrim', 'ISGL_CreamTrim', 13.30, 20.45, 21.23, 21.265, za_e - 0.20, za_e - 0.01)
    B.box('ExtTrim', 'ISGL_DarkBronze', 13.30, 20.45, 21.23, 21.272, za_e - 0.002, za_e + 0.035)
    # East Annex Gable sandstone-tan bargeboards
    B.rod('ExtTrim', 'ISGL_CreamTrim', (22.39, 12.05, za_e - 0.03), (22.39, 15.82, za_r + 0.02), 0.072, 0.072, segs=8)
    B.rod('ExtTrim', 'ISGL_CreamTrim', (22.39, 19.65, za_e - 0.03), (22.39, 15.82, za_r + 0.02), 0.072, 0.072, segs=8)

    # 8d. Signature Buff-Tan Islamic Pointed-Arch Rooftop Cupola/Lantern Tower (matched to sv_se_oblique & esri_aerial_z20!)
    add_islamic_cupola_tower(B, cu=17.45, cv=18.05, z_base=5.20, z_eave=8.85, z_peak=9.65)

    # 8e. Iconic SW Corner Patinated Forest-Verdigris Domed Gazebo w/ Silver Crescent Finial & Hanging ISGL Sign!
    add_sw_domed_gazebo(B, cu=-1.75, cv=-1.65)


# ---------------------------------------------------------------------------
# Interior Architectural Partitions, Stairs, Mosque & Community Furnishings
# ---------------------------------------------------------------------------
def add_int_wall_u(B, u_c, v0, v1, z0, z1, doors=(), windows=(), thick=0.14):
    if v1 - v0 < 0.04:
        return
    u0, u1 = u_c - thick / 2.0, u_c + thick / 2.0
    za, zb = z0 + 0.014, z1 - 0.032
    # Combine full-height doors & raised interior windows/niches cleanly
    ops = []
    for da, db, dh in doors:
        if db > da + 0.25:
            ops.append(('door', max(v0 + 0.06, da), min(v1 - 0.06, db), za, min(zb - 0.12, z0 + dh)))
    for wa, wb, wz0, wz1 in windows:
        if wb > wa + 0.25:
            ops.append(('win', max(v0 + 0.06, wa), min(v1 - 0.06, wb), max(za + 0.06, z0 + wz0), min(zb - 0.06, z0 + wz1)))
    ops.sort(key=lambda x: x[1])
    cur = v0
    for kind, da, db, oa, ob in ops:
        if da > cur + 0.02:
            B.box('IntWall', 'ISGL_Plaster', u0, u1, cur, da, za, zb)
        if oa > za + 0.04:
            B.box('IntWall', 'ISGL_Plaster', u0, u1, da, db, za, oa)
        if zb - ob > 0.04:
            B.box('IntWall', 'ISGL_Plaster', u0, u1, da, db, ob, zb)
        B.box('IntTrim', 'ISGL_DarkWood', u0 - 0.012, u1 + 0.012, da + 0.008, da + 0.052, oa + 0.008, ob - 0.008)
        B.box('IntTrim', 'ISGL_DarkWood', u0 - 0.012, u1 + 0.012, db - 0.052, db - 0.008, oa + 0.008, ob - 0.008)
        B.box('IntTrim', 'ISGL_DarkWood', u0 - 0.012, u1 + 0.012, da + 0.058, db - 0.058, ob - 0.052, ob - 0.008)
        if kind == 'win':
            B.box('IntTrim', 'ISGL_DarkWood', u0 - 0.024, u1 + 0.024, da + 0.008, db - 0.008, oa + 0.008, oa + 0.050)
        elif db - da < 1.25:
            B.box('IntTrim', 'ISGL_Oak', u1 + 0.018, u1 + 0.056, da + 0.066, da + 0.62, za + 0.008, ob - 0.064)
            # Dual-side brushed-brass lever handles & escutcheons on every interior wooden door!
            for su_h in (u1 + 0.006, u1 + 0.068):
                B.cyl('IntTrim', 'ISGL_BrassGold', su_h, da + 0.54, za + 0.94, za + 1.04, 0.014, segs=8)
                B.rod('IntTrim', 'ISGL_BrassGold', (su_h, da + 0.54, za + 0.99), (su_h, da + 0.43, za + 0.99), 0.010, 0.009, segs=8)
        cur = db
    if v1 > cur + 0.02:
        B.box('IntWall', 'ISGL_Plaster', u0, u1, cur, v1, za, zb)


def add_int_wall_v(B, v_c, u0, u1, z0, z1, doors=(), thick=0.14):
    if u1 - u0 < 0.04:
        return
    v0, v1 = v_c - thick / 2.0, v_c + thick / 2.0
    za, zb = z0 + 0.014, z1 - 0.032
    ds = sorted((max(u0 + 0.06, da), min(u1 - 0.06, db), min(zb - 0.12, z0 + dh)) for da, db, dh in doors if db > da + 0.25)
    cur = u0
    for da, db, dh in ds:
        if da > cur + 0.02:
            B.box('IntWall', 'ISGL_Plaster', cur, da, v0, v1, za, zb)
        if zb - dh > 0.04:
            B.box('IntWall', 'ISGL_Plaster', da, db, v0, v1, dh, zb)
        B.box('IntTrim', 'ISGL_DarkWood', da + 0.008, da + 0.052, v0 - 0.012, v1 + 0.012, za, dh - 0.008)
        B.box('IntTrim', 'ISGL_DarkWood', db - 0.052, db - 0.008, v0 - 0.012, v1 + 0.012, za, dh - 0.008)
        B.box('IntTrim', 'ISGL_DarkWood', da + 0.058, db - 0.058, v0 - 0.012, v1 + 0.012, dh - 0.052, dh - 0.008)
        if db - da < 1.25:
            B.box('IntTrim', 'ISGL_Oak', da + 0.066, da + 0.62, v1 + 0.018, v1 + 0.056, za + 0.008, dh - 0.064)
            # Dual-side brushed-brass lever handles & escutcheons!
            for sv_h in (v1 + 0.006, v1 + 0.068):
                B.cyl('IntTrim', 'ISGL_BrassGold', da + 0.54, sv_h, za + 0.94, za + 1.04, 0.014, segs=8)
                B.rod('IntTrim', 'ISGL_BrassGold', (da + 0.54, sv_h, za + 0.99), (da + 0.43, sv_h, za + 0.99), 0.010, 0.009, segs=8)
        cur = db
    if u1 > cur + 0.02:
        B.box('IntWall', 'ISGL_Plaster', cur, u1, v0, v1, za, zb)


def add_ceiling_fixture(B, cu, cv, z_ceil, style='flush', radius=0.18):
    """Physical ceiling luminaire: ornate Islamic brass chandelier or warm recessed/semi-flush drum."""
    if style == 'islamic_chandelier':
        B.cyl('IntLight', 'ISGL_BrassGold', cu, cv, z_ceil - 0.062, z_ceil - 0.028, 0.11, segs=16)
        B.cyl('IntLight', 'ISGL_BrassGold', cu, cv, z_ceil - 0.72, z_ceil - 0.062, 0.018, segs=10)
        # Two concentric brass rings (8-sided outer tier + 6-sided lower tier) w/ warm glowing glass globes!
        for r_ring, z_r, n_gl in [(0.56, z_ceil - 0.54, 8), (0.30, z_ceil - 0.70, 6)]:
            for k in range(n_gl):
                a0 = 2.0 * math.pi * k / n_gl; a1 = 2.0 * math.pi * (k + 1) / n_gl
                B.rod('IntLight', 'ISGL_BrassGold',
                      (cu + r_ring * math.cos(a0), cv + r_ring * math.sin(a0), z_r),
                      (cu + r_ring * math.cos(a1), cv + r_ring * math.sin(a1), z_r), 0.015, 0.015, segs=8)
                B.rod('IntLight', 'ISGL_BrassGold', (cu, cv, z_r + 0.06),
                      (cu + r_ring * math.cos(a0), cv + r_ring * math.sin(a0), z_r), 0.011, 0.011, segs=8)
                B.cyl('IntLight', 'ISGL_WarmGlow', cu + r_ring * math.cos(a0), cv + r_ring * math.sin(a0),
                      z_r + 0.022, z_r + 0.15, 0.036, segs=12)
        B.sphere('IntLight', 'ISGL_BrassGold', cu, cv, z_ceil - 0.78, 0.055, rings=8, segs=12)
    else:
        B.cyl('IntLight', 'ISGL_BrassGold', cu, cv, z_ceil - 0.066, z_ceil - 0.028, radius + 0.025, segs=18)
        B.cyl('IntLight', 'ISGL_WarmGlow', cu, cv, z_ceil - 0.104, z_ceil - 0.074, radius, segs=18)


def add_wooden_chair(B, cu, cv, zf, yaw_deg=0.0, mat='ISGL_Oak', pad_mat='ISGL_TealAccent'):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    for lu in (-0.19, 0.19):
        for lv in (-0.19, 0.19):
            B.rod('IntFurn', mat, pt(lu * 1.05, lv * 1.05, 0.018), pt(lu, lv, 0.44), 0.017, 0.021, segs=10)
    for lv in (-0.18, 0.18):
        B.rod('IntFurn', mat, pt(-0.18, lv, 0.41), pt(0.18, lv, 0.41), 0.014, 0.014, segs=8)
    for lu in (-0.18, 0.18):
        B.rod('IntFurn', mat, pt(lu, -0.18, 0.41), pt(lu, 0.18, 0.41), 0.014, 0.014, segs=8)
    B.rbox('IntFurn', mat, cu, cv, zf + 0.455, 0.44, 0.44, 0.032, yaw_deg)
    pcx, pcy, _ = pt(0.0, 0.015, 0.0)
    B.rbox('IntFurn', pad_mat, pcx, pcy, zf + 0.498, 0.38, 0.34, 0.034, yaw_deg)
    B.rod('IntFurn', pad_mat, pt(-0.185, 0.185, 0.498), pt(0.185, 0.185, 0.498), 0.016, 0.016, segs=10)
    for lu in (-0.18, 0.18):
        B.rod('IntFurn', mat, pt(lu, -0.19, 0.472), pt(lu, -0.265, 0.89), 0.020, 0.016, segs=10)
    for lz, l_back, rad_r in [(0.60, -0.215, 0.022), (0.72, -0.236, 0.022), (0.85, -0.258, 0.028)]:
        B.rod('IntFurn', mat, pt(-0.17, l_back, lz), pt(0.17, l_back, lz), rad_r, rad_r, segs=10)


def add_bookcase(B, cu, cv, zf, length=2.10, height=2.25, yaw_deg=0.0):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    hl = length / 2.0
    bx, by, bz = loc(0.0, -0.16, height / 2.0 + 0.016)
    B.rbox('IntFurn', 'ISGL_Walnut', bx, by, bz, length, 0.032, height, yaw_deg)
    for sgn in (-1, 1):
        sx, sy, sz = loc(sgn * (hl - 0.02), 0.0, height / 2.0 + 0.016)
        B.rbox('IntFurn', 'ISGL_Walnut', sx, sy, sz, 0.04, 0.34, height, yaw_deg)
    book_mats = ['ISGL_TealAccent', 'ISGL_BurgundyAccent', 'ISGL_NavyFabric', 'ISGL_Walnut', 'ISGL_BrassGold', 'ISGL_LeatherBrown']
    for si in range(6):
        sz = 0.09 + si * ((height - 0.15) / 5.0)
        px, py, pz = loc(0.0, 0.01, sz)
        B.rbox('IntFurn', 'ISGL_Walnut', px, py, pz, length - 0.05, 0.32, 0.028, yaw_deg)
        if si < 5:
            cur_u = -hl + 0.08; bi = 0
            while cur_u < hl - 0.14:
                if bi > 0 and (bi + si * 3) % 7 == 0:
                    cur_u += 0.09; bi += 1; continue
                bw = 0.042 + 0.020 * ((bi * 5 + si * 7) % 3) / 2.0
                if cur_u + bw > hl - 0.08:
                    break
                bh = 0.19 + 0.10 * ((bi * 11 + si * 5) % 5) / 4.0
                kx, ky, kz = loc(cur_u + bw / 2.0, 0.02, sz + 0.022 + bh / 2.0)
                B.rbox('IntFurn', book_mats[(bi * 3 + si * 5) % len(book_mats)], kx, ky, kz, bw - 0.008, 0.19, bh, yaw_deg)
                cur_u += bw + 0.005; bi += 1


def add_bankers_lamp(B, cu, cv, z_top, yaw_deg=0.0):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def pt(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, z_top + lz)
    B.cyl('IntLight', 'ISGL_BrassGold', cu, cv, z_top + 0.008, z_top + 0.036, 0.078, segs=16)
    B.rod('IntLight', 'ISGL_BrassGold', pt(0.0, 0.0, 0.036), pt(0.0, -0.02, 0.24), 0.013, 0.011, segs=10)
    B.rod('IntLight', 'ISGL_BrassGold', pt(0.0, -0.02, 0.24), pt(0.0, 0.02, 0.31), 0.011, 0.010, segs=10)
    B.rod('IntLight', 'ISGL_EmeraldGlass', pt(-0.10, 0.02, 0.298), pt(0.10, 0.02, 0.298), 0.050, 0.050, segs=14)
    B.rod('IntLight', 'ISGL_WarmGlow', pt(-0.07, 0.02, 0.256), pt(0.07, 0.02, 0.256), 0.018, 0.018, segs=10)


def add_study_desk(B, cu, cv, zf, yaw_deg=0.0, has_monitor=True):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    dx, dy, dz = loc(0.36, 0.0, 0.365)
    B.rbox('IntFurn', 'ISGL_Oak', dx, dy, dz, 0.42, 0.56, 0.69, yaw_deg)
    for pz in (0.20, 0.40, 0.58):
        B.rod('IntFurn', 'ISGL_BrassGold', loc(0.28, 0.292, pz), loc(0.44, 0.292, pz), 0.009, 0.009, segs=8)
    lx, ly, lz = loc(-0.52, 0.0, 0.365)
    B.rbox('IntFurn', 'ISGL_Oak', lx, ly, lz, 0.055, 0.56, 0.69, yaw_deg)
    B.rbox('IntFurn', 'ISGL_Oak', cu, cv, zf + 0.735, 1.24, 0.64, 0.038, yaw_deg)
    if has_monitor:
        bsx, bsy, bsz = loc(-0.08, -0.15, 0.770)
        B.rbox('IntFurn', 'ISGL_Charcoal', bsx, bsy, bsz, 0.20, 0.14, 0.014, yaw_deg)
        B.rod('IntFurn', 'ISGL_Charcoal', loc(-0.08, -0.17, 0.782), loc(-0.08, -0.15, 0.94), 0.016, 0.015, segs=10)
        mx, my, mz = loc(-0.08, -0.14, 0.99)
        B.rbox('IntFurn', 'ISGL_Charcoal', mx, my, mz, 0.54, 0.028, 0.32, yaw_deg)
        sx, sy, sz = loc(-0.08, -0.114, 0.99)
        B.rbox('IntFurn', 'ISGL_Screen', sx, sy, sz, 0.50, 0.008, 0.28, yaw_deg)
        kx, ky, kz = loc(-0.10, 0.09, 0.770)
        B.rbox('IntFurn', 'ISGL_Charcoal', kx, ky, kz, 0.36, 0.13, 0.014, yaw_deg)
        msx, msy, msz = loc(0.20, 0.10, 0.774)
        B.rbox('IntFurn', 'ISGL_Charcoal', msx, msy, msz, 0.06, 0.10, 0.020, yaw_deg)
    bx, by, _ = loc(0.42, -0.15, 0.0)
    add_bankers_lamp(B, bx, by, zf + 0.754, yaw_deg=yaw_deg)
    cx, cy, _ = loc(-0.08, 0.48, 0.0)
    add_wooden_chair(B, cx, cy, zf, yaw_deg=yaw_deg + 180.0)


def add_mihrab_and_minbar(B, cu, cv, zf, z_ceil, full_minbar=True):
    """Sculpted 45-deg Qibla Mihrab niche (pointed limestone arch, recessed Islamic medallion) + stepped walnut Minbar."""
    # Wall normal pointing SW into Prayer Hall is (-0.7071, -0.7071); yaw = +135 deg aligns local +V with SW, +U with NW!
    yaw = 135.0
    a = math.radians(yaw); ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, zf + lz)
    # 1. Sculpted Carved Limestone Mihrab Frame (recessed niche depth = 0.26m, width = 1.90m, adaptive height clear of ceiling beams!)
    mh_h = min(2.72, (z_ceil - zf) - 0.42)
    for sgn in (-1, 1):
        px, py, pz = loc(sgn * 0.84, 0.14, mh_h * 0.5 + 0.02)
        B.rbox('IntFurn', 'ISGL_LimestoneInterior', px, py, pz, 0.24, 0.26, mh_h, yaw)
        # Fluted walnut colonnette inside Mihrab jamb
        cx, cy, _ = loc(sgn * 0.68, 0.16, 0.0)
        B.cyl('IntFurn', 'ISGL_Walnut', cx, cy, zf + 0.02, zf + mh_h - 0.67, 0.055, segs=14)
        B.cyl('IntFurn', 'ISGL_BrassGold', cx, cy, zf + mh_h - 0.662, zf + mh_h - 0.59, 0.072, segs=14)
    # Top cornice header + pointed-arch carved walnut & limestone spandrel frame
    hx, hy, hz = loc(0.0, 0.14, mh_h + 0.08)
    B.rbox('IntFurn', 'ISGL_LimestoneInterior', hx, hy, hz, 2.06, 0.28, 0.16, yaw)
    B.rbox('IntFurn', 'ISGL_BrassGold', *loc(0.0, 0.302, mh_h + 0.08), 1.98, 0.020, 0.05, yaw)
    # Recessed emerald/walnut niche back panel + packed UV-mapped 8-pointed Islamic star medallion!
    B.rbox('IntFurn', 'ISGL_Walnut', *loc(0.0, 0.04, mh_h * 0.5 + 0.02), 1.32, 0.036, mh_h - 0.12, yaw)
    # Packed 1024x1024 Islamic Medallion mounted cleanly 12mm proud of back panel (normal facing SW into Prayer Hall!)
    med_top = mh_h - 0.45
    med_bot = med_top - 1.12
    p0 = loc(0.56, 0.078, med_bot); p1 = loc(-0.56, 0.078, med_bot)
    p2 = loc(-0.56, 0.078, med_top); p3 = loc(0.56, 0.078, med_top)
    B.uv_panel('IntFurn', 'ISGL_IslamicMedallion', p0, p1, p2, p3)
    # Pointed Islamic arch brow rods framing the medallion
    for sgn in (-1, 1):
        B.rod('IntFurn', 'ISGL_BrassGold', loc(sgn * 0.66, 0.22, mh_h - 0.58), loc(0.0, 0.22, mh_h - 0.06), 0.032, 0.032, segs=10)
    # Flanking warm brass mosque wall sconces
    for sgn in (-1, 1):
        B.cyl('IntLight', 'ISGL_BrassGold', *loc(sgn * 1.30, 0.14, 0.0)[:2], zf + 1.85, zf + 2.05, 0.045, segs=12)
        B.cyl('IntLight', 'ISGL_WarmGlow', *loc(sgn * 1.30, 0.14, 0.0)[:2], zf + 2.06, zf + 2.26, 0.068, segs=14)
    # 2. Stepped Carved Walnut Minbar Pulpit (right of Mihrab: local lu = -2.05 -> SE along Qibla wall!)
    if full_minbar:
        # 4 stepped walnut risers descending into the prayer hall (local +V from 0.20 out to 1.55)
        for st in range(4):
            z_top = 0.22 + (3 - st) * 0.22
            lv_c = 0.36 + st * 0.30
            B.rbox('IntFurn', 'ISGL_Walnut', *loc(-2.05, lv_c, z_top / 2.0 + 0.01), 0.86, 0.28, z_top, yaw)
        # Side walnut balustrades + upper khutbah canopy posts & pointed brass finial
        for sgn_m in (-1, 1):
            B.rbox('IntFurn', 'ISGL_DarkWood', *loc(-2.05 + sgn_m * 0.45, 0.80, 0.56), 0.055, 1.25, 1.08, yaw)
            B.cyl('IntFurn', 'ISGL_Walnut', *loc(-2.05 + sgn_m * 0.42, 0.24, 0.0)[:2], zf + 0.90, zf + 2.45, 0.035, segs=10)
            B.cyl('IntFurn', 'ISGL_Walnut', *loc(-2.05 + sgn_m * 0.42, 0.62, 0.0)[:2], zf + 0.90, zf + 2.45, 0.035, segs=10)
        B.rbox('IntFurn', 'ISGL_Walnut', *loc(-2.05, 0.43, 2.52), 0.96, 0.52, 0.12, yaw)
        B.cyl('IntFurn', 'ISGL_BrassGold', *loc(-2.05, 0.43, 0.0)[:2], zf + 2.59, zf + 2.86, 0.025, segs=10)
        B.sphere('IntFurn', 'ISGL_BrassGold', *loc(-2.05, 0.43, 2.88), 0.055, rings=8, segs=12)
        # Carved X-frame walnut Qur'an lectern (Rehal) w/ open gold-trimmed Qur'an in front of Mihrab!
        B.rbox('IntFurn', 'ISGL_Walnut', *loc(1.35, 1.05, 0.28), 0.42, 0.36, 0.032, yaw)
        B.rbox('IntFurn', 'ISGL_Walnut', *loc(1.35, 1.18, 0.44), 0.42, 0.28, 0.026, yaw)
        B.rbox('IntFurn', 'ISGL_Walnut', *loc(1.35, 0.92, 0.44), 0.42, 0.28, 0.026, yaw)
        B.cyl('IntFurn', 'ISGL_Walnut', *loc(1.16, 1.05, 0.0)[:2], zf + 0.016, zf + 0.46, 0.024, segs=10)
        B.cyl('IntFurn', 'ISGL_Walnut', *loc(1.54, 1.05, 0.0)[:2], zf + 0.016, zf + 0.46, 0.024, segs=10)
        B.rbox('IntFurn', 'ISGL_BrassGold', *loc(1.35, 1.05, 0.480), 0.36, 0.26, 0.018, yaw)
        B.rbox('IntFurn', 'ISGL_WhitePorcelain', *loc(1.35, 1.05, 0.506), 0.33, 0.23, 0.012, yaw)


def add_wudu_and_restroom(B, u0, u1, v0, v1, zf, z_ceil, is_wudu=True, east_door=None):
    """Dedicated tiled Wudu (ablution) room OR tiled ADA restroom w/ subway tile clear of ALL doorways!"""
    B.box('IntFloor', 'ISGL_WuduTile', u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, zf - 0.006, zf)
    add_ceiling_fixture(B, 0.5 * (u0 + u1), 0.5 * (v0 + v1), z_ceil, radius=0.18)
    # Glazed white subway-tile wainscot + limestone bullnose cap rail (split around South doorway in Wudu & East doorway in both!)
    s_segs = [(u0 + 0.06, 1.78), (3.04, u1 - 0.06)] if is_wudu else [(u0 + 0.06, u1 - 0.06)]
    for ta, tb in s_segs:
        B.box('IntTrim', 'ISGL_SubwayTile', ta, tb, v0 + 0.042, v0 + 0.062, zf + 0.014, zf + 1.24)
        B.box('IntTrim', 'ISGL_LimestoneInterior', ta, tb, v0 + 0.042, v0 + 0.072, zf + 1.248, zf + 1.288)
    B.box('IntTrim', 'ISGL_SubwayTile', u0 + 0.06, u1 - 0.06, v1 - 0.062, v1 - 0.042, zf + 0.014, zf + 1.24)
    B.box('IntTrim', 'ISGL_LimestoneInterior', u0 + 0.06, u1 - 0.06, v1 - 0.072, v1 - 0.042, zf + 1.248, zf + 1.288)
    if east_door:
        da, db = east_door
        e_segs = [(v0 + 0.072, da - 0.06), (db + 0.06, v1 - 0.072)]
    else:
        e_segs = [(v0 + 0.072, v1 - 0.072)]
    for va, vb in e_segs:
        if vb - va > 0.12:
            B.box('IntTrim', 'ISGL_SubwayTile', u1 - 0.062, u1 - 0.042, va, vb, zf + 0.014, zf + 1.24)
            B.box('IntTrim', 'ISGL_LimestoneInterior', u1 - 0.072, u1 - 0.042, va, vb, zf + 1.248, zf + 1.288)

    if is_wudu:
        # Continue glazed white subway-tile wainscot along West exterior window wall strictly below sill (Z = 0.154 .. 1.06)!
        B.box('IntTrim', 'ISGL_SubwayTile', u0 + 0.012, u0 + 0.032, v0 + 0.072, v1 - 0.072, zf + 0.014, zf + 0.90)
        B.box('IntTrim', 'ISGL_LimestoneInterior', u0 + 0.012, u0 + 0.042, v0 + 0.072, v1 - 0.072, zf + 0.908, zf + 0.948)
        # Authentic 4-Station Mosque Wudu Wet-Zone along SOLID NORTH WALL:
        # Prominent recessed foot-wash ablution trough + raised splash curb + linear stainless drain grate + 4 arched chrome spigots + 4 individual seated granite/oak stools!
        us_w = list(np.linspace(u0 + 1.10, u1 - 1.15, 4))
        t_u0, t_u1 = u0 + 0.56, u1 - 0.66
        # Raised limestone/granite splash curb enclosing the open recessed wet foot-wash trough (V = v1 - 0.80 .. v1 - 0.10!)
        B.box('IntFurn', 'ISGL_LimestoneInterior', t_u0, t_u1, v1 - 0.80, v1 - 0.70, zf + 0.016, zf + 0.22)
        B.box('IntFurn', 'ISGL_LimestoneInterior', t_u0, t_u0 + 0.10, v1 - 0.692, v1 - 0.08, zf + 0.016, zf + 0.22)
        B.box('IntFurn', 'ISGL_LimestoneInterior', t_u1 - 0.10, t_u1, v1 - 0.692, v1 - 0.08, zf + 0.016, zf + 0.22)
        # Sloped recessed stainless trough floor + central dark-charcoal slatted linear floor drain grate!
        B.box('IntFurn', 'ISGL_Stainless', t_u0 + 0.11, t_u1 - 0.11, v1 - 0.69, v1 - 0.09, zf + 0.016, zf + 0.060)
        B.box('IntFurn', 'ISGL_Charcoal', t_u0 + 0.18, t_u1 - 0.18, v1 - 0.48, v1 - 0.30, zf + 0.068, zf + 0.080)
        for dg_u in np.linspace(t_u0 + 0.24, t_u1 - 0.24, 24):
            B.box('IntFurn', 'ISGL_Stainless', dg_u - 0.012, dg_u + 0.012, v1 - 0.47, v1 - 0.31, zf + 0.086, zf + 0.094)
        # 4 individual curved chrome foot-wash spigots + cross handles projecting cleanly OUT OVER the recessed trough + 4 individual seated granite/oak Wudu stools facing the trough!
        for wu in us_w:
            # Wall-mounted chrome mixing plate + curved spigot directly over the recessed drain grate!
            B.box('IntFurn', 'ISGL_Stainless', wu - 0.14, wu + 0.14, v1 - 0.092, v1 - 0.072, zf + 0.56, zf + 0.68)
            B.rod('IntFurn', 'ISGL_Stainless', (wu, v1 - 0.094, zf + 0.62), (wu, v1 - 0.34, zf + 0.62), 0.018, 0.015, segs=10)
            B.rod('IntFurn', 'ISGL_Stainless', (wu, v1 - 0.34, zf + 0.62), (wu, v1 - 0.39, zf + 0.51), 0.015, 0.012, segs=10)
            B.cyl('IntFurn', 'ISGL_Stainless', wu - 0.09, v1 - 0.13, zf + 0.62, zf + 0.67, 0.020, segs=10)
            B.cyl('IntFurn', 'ISGL_Stainless', wu + 0.09, v1 - 0.13, zf + 0.62, zf + 0.67, 0.020, segs=10)
            # Individual seated oak/granite Wudu stool spaced cleanly in front of the splash curb (open gaps reveal the trough & drain!)
            B.box('IntFurn', 'ISGL_Oak', wu - 0.24, wu + 0.24, v1 - 1.54, v1 - 1.14, zf + 0.016, zf + 0.41)
            B.box('IntFurn', 'ISGL_Granite', wu - 0.27, wu + 0.27, v1 - 1.57, v1 - 1.11, zf + 0.418, zf + 0.47)
        # Framed mirror above North Wudu wet wall
        B.box('IntFurn', 'ISGL_Stainless', u0 + 0.85, u1 - 0.95, v1 - 0.094, v1 - 0.078, zf + 1.32, zf + 2.12)
        B.box('IntFurn', 'ISGL_Mirror', u0 + 0.89, u1 - 0.99, v1 - 0.112, v1 - 0.102, zf + 1.36, zf + 2.08)
    else:
        # West wall subway tile strictly clear of West exterior door & low NW window
        B.box('IntTrim', 'ISGL_SubwayTile', u0 + 0.012, u0 + 0.032, 15.82, 19.05, zf + 0.014, zf + 1.24)
        B.box('IntTrim', 'ISGL_LimestoneInterior', u0 + 0.012, u0 + 0.042, 15.82, 19.05, zf + 1.248, zf + 1.288)
        # 2-Sink Punched Granite Vanity strictly EAST of West zone (U = 3.22 .. 6.38) w/ solid enclosed oak end panels (ZERO countertop gap!)
        vu0, vu1 = 3.22, u1 - 0.34
        B.box('IntFurn', 'ISGL_DarkWood', vu0 + 0.02, vu1 - 0.02, v0 + 0.078, v0 + 0.52, zf + 0.014, zf + 0.11)
        B.box('IntFurn', 'ISGL_Oak', vu0, vu1, v0 + 0.078, v0 + 0.60, zf + 0.118, zf + 0.70)
        B.box('IntFurn', 'ISGL_Oak', vu0, vu1, v0 + 0.56, v0 + 0.60, zf + 0.706, zf + 0.80)
        # Solid oak left & right upper end panels sealing the vanity cleanly up to the underside of the granite countertop!
        B.box('IntFurn', 'ISGL_Oak', vu0, vu0 + 0.038, v0 + 0.078, v0 + 0.554, zf + 0.706, zf + 0.80)
        B.box('IntFurn', 'ISGL_Oak', vu1 - 0.038, vu1, v0 + 0.078, v0 + 0.554, zf + 0.706, zf + 0.80)
        dw = (vu1 - vu0 - 0.08) / 4.0
        for k in range(4):
            da = vu0 + 0.04 + k * dw + 0.012; db = vu0 + 0.04 + (k + 1) * dw - 0.012
            B.box('IntFurn', 'ISGL_Oak', da, db, v0 + 0.608, v0 + 0.626, zf + 0.14, zf + 0.68)
            pu = db - 0.045 if k % 2 == 0 else da + 0.045
            B.rod('IntFurn', 'ISGL_Stainless', (pu, v0 + 0.642, zf + 0.54), (pu, v0 + 0.642, zf + 0.64), 0.008, 0.008, segs=8)
        n_sinks = 2
        sink_us = list(np.linspace(vu0 + 0.72, vu1 - 0.72, n_sinks))
        bw_h = 0.21
        B.box('IntFurn', 'ISGL_Granite', vu0 - 0.03, vu1 + 0.03, v0 + 0.078, v0 + 0.18, zf + 0.808, zf + 0.855)
        B.box('IntFurn', 'ISGL_Granite', vu0 - 0.03, vu1 + 0.03, v0 + 0.55, v0 + 0.65, zf + 0.808, zf + 0.855)
        cur_g = vu0 - 0.03
        for su in sink_us:
            if su - bw_h > cur_g + 0.02:
                B.box('IntFurn', 'ISGL_Granite', cur_g, su - bw_h, v0 + 0.184, v0 + 0.546, zf + 0.808, zf + 0.855)
            cur_g = su + bw_h
        if vu1 + 0.03 > cur_g + 0.02:
            B.box('IntFurn', 'ISGL_Granite', cur_g, vu1 + 0.03, v0 + 0.184, v0 + 0.546, zf + 0.808, zf + 0.855)
        B.box('IntFurn', 'ISGL_Stainless', vu0 - 0.01, vu1 + 0.01, v0 + 0.078, v0 + 0.094, zf + 1.32, zf + 2.16)
        B.box('IntFurn', 'ISGL_Mirror', vu0 + 0.03, vu1 - 0.03, v0 + 0.102, v0 + 0.112, zf + 1.36, zf + 2.12)
        for su in sink_us:
            B.box('IntFurn', 'ISGL_WhitePorcelain', su - bw_h + 0.008, su + bw_h - 0.008, v0 + 0.190, v0 + 0.540, zf + 0.710, zf + 0.735)
            B.box('IntFurn', 'ISGL_WhitePorcelain', su - bw_h + 0.008, su - bw_h + 0.032, v0 + 0.190, v0 + 0.540, zf + 0.738, zf + 0.852)
            B.box('IntFurn', 'ISGL_WhitePorcelain', su + bw_h - 0.032, su + bw_h - 0.008, v0 + 0.190, v0 + 0.540, zf + 0.738, zf + 0.852)
            B.box('IntFurn', 'ISGL_WhitePorcelain', su - bw_h + 0.036, su + bw_h - 0.036, v0 + 0.190, v0 + 0.214, zf + 0.738, zf + 0.852)
            B.box('IntFurn', 'ISGL_WhitePorcelain', su - bw_h + 0.036, su + bw_h - 0.036, v0 + 0.516, v0 + 0.540, zf + 0.738, zf + 0.852)
            B.cyl('IntFurn', 'ISGL_Stainless', su, v0 + 0.365, zf + 0.742, zf + 0.747, 0.042, segs=14)
            B.cyl('IntFurn', 'ISGL_Charcoal', su, v0 + 0.365, zf + 0.754, zf + 0.758, 0.025, segs=14)
            B.cyl('IntFurn', 'ISGL_Stainless', su, v0 + 0.13, zf + 0.862, zf + 1.00, 0.015, segs=12)
            B.rod('IntFurn', 'ISGL_Stainless', (su, v0 + 0.13, zf + 1.00), (su, v0 + 0.19, zf + 1.055), 0.012, 0.011, segs=10)
            B.rod('IntFurn', 'ISGL_Stainless', (su, v0 + 0.19, zf + 1.055), (su, v0 + 0.26, zf + 1.045), 0.011, 0.010, segs=10)
            B.rod('IntFurn', 'ISGL_Stainless', (su, v0 + 0.26, zf + 1.045), (su, v0 + 0.29, zf + 0.995), 0.010, 0.009, segs=10)
        # North Wall: 2 Floor-Anchored Toilet Stalls w/ Pilasters, Overhead Headrail & Hinged Doors (strictly clear of windows!)
        u_st0, u_st1, u_st2 = u1 - 2.45, u1 - 1.35, u1 - 0.25
        for div_u in (u_st0, u_st1, u_st2):
            B.box('IntWall', 'ISGL_Charcoal', div_u - 0.022, div_u + 0.022, v1 - 1.12, v1 - 0.084, zf + 0.22, zf + 1.98)
            B.box('IntWall', 'ISGL_Charcoal', div_u - 0.065, div_u + 0.065, v1 - 1.18, v1 - 1.128, zf + 0.014, zf + 2.08)
        B.box('IntFurn', 'ISGL_Stainless', u_st0 - 0.07, u_st2 + 0.07, v1 - 1.18, v1 - 1.13, zf + 2.088, zf + 2.13)
        B.box('IntWall', 'ISGL_Charcoal', u_st0 + 0.08, u_st1 - 0.08, v1 - 1.165, v1 - 1.135, zf + 0.24, zf + 1.96)
        B.rbox('IntWall', 'ISGL_Charcoal', u_st1 + 0.48, v1 - 0.98, zf + 1.10, 0.78, 0.030, 1.72, yaw_deg=26.0)
        for tu in (0.5 * (u_st0 + u_st1), 0.5 * (u_st1 + u_st2)):
            B.cyl('IntFurn', 'ISGL_WhitePorcelain', tu, v1 - 0.46, zf + 0.014, zf + 0.42, 0.18, segs=16)
            B.box('IntFurn', 'ISGL_WhitePorcelain', tu - 0.20, tu + 0.20, v1 - 0.26, v1 - 0.088, zf + 0.428, zf + 0.84)


def add_stair_flight_v(B, u0, u1, v0, v1, z0, z1, n_steps=16):
    """Walkable solid-oak staircase rising +V (North) along East Foyer wall w/ smooth sloped soffit & open West balustrade!"""
    dv = (v1 - v0) / n_steps; dz = (z1 - z0) / n_steps
    for i in range(n_steps):
        sa, sb = v0 + i * dv, v0 + (i + 1) * dv
        zt = z0 + (i + 1) * dz
        zb = max(z0 + 0.014, zt - dz - 0.02)
        B.box('IntStair', 'ISGL_Oak', u0 + 0.04, u1 - 0.04, sa + 0.010, sb - 0.004, zb, zt)
        B.box('IntStair', 'ISGL_DarkWood', u0 + 0.03, u1 - 0.03, sa - 0.014, sa + 0.002, zt - 0.030, zt + 0.008)
    # Smooth continuous sloped plaster waist soffit closing jagged stepped underside (12mm inset clear of oak treads!)
    B.sloped_poly('IntStair', 'ISGL_Plaster', [
        (u0 + 0.054, v0 + 0.14, z0 + 0.016),
        (u1 - 0.054, v0 + 0.14, z0 + 0.016),
        (u1 - 0.054, v1 + 0.02, z1 - 0.18),
        (u0 + 0.054, v1 + 0.02, z1 - 0.18),
    ], thick=0.14)
    # Continuous sloped dark-walnut stringer skirt along open -U (West) side + handrail & balusters!
    B.sloped_poly('IntStair', 'ISGL_Walnut', [
        (u0 + 0.008, v0 + 0.02, z0 + 0.24),
        (u0 + 0.030, v0 + 0.02, z0 + 0.24),
        (u0 + 0.030, v1 + 0.02, z1 + 0.06),
        (u0 + 0.008, v1 + 0.02, z1 + 0.06),
    ], thick=0.22)
    B.rod('IntStair', 'ISGL_Walnut', (u0 + 0.05, v0, z0 + 0.96), (u0 + 0.05, v1, z1 + 0.96), 0.032, 0.032, segs=10)
    for k in range(14):
        t = (k + 0.5) / 14.0
        B.cyl('IntStair', 'ISGL_DarkWood', u0 + 0.05, v0 + t * (v1 - v0), z0 + t * (z1 - z0) + 0.06, z0 + t * (z1 - z0) + 0.94, 0.016, segs=8)
    B.box('IntStair', 'ISGL_Walnut', u0, u0 + 0.09, v0 - 0.09, v0 - 0.02, z0 + 0.014, z0 + 1.06)


def build_interior(B):
    """Complete walkable 2-level ISGL interior: Foyer/Shoe Cubbies, Qibla Main Prayer Hall, Wudu/Restrooms,
    Multipurpose/Iftar Hall + Serving Kitchen, 2F Women's Gallery, 2 Sunday School Classrooms, Library & Imam Office!"""
    # =========================================================================
    # 0. STRUCTURAL FLOOR SLABS & CEILINGS (strictly inside exact GIS FID 771 footprint!)
    # =========================================================================
    main_poly_l1 = [(0.38, 4.20), (4.20, 4.20), (4.20, 0.38), (21.86, 0.38), (21.86, 9.95), (11.05, 20.74), (0.38, 20.74)]
    annex_poly = [(12.60, 19.70), (13.60, 20.60), (20.15, 20.60), (21.70, 19.20), (21.70, 12.40), (20.95, 11.40)]
    B.prism('IntStruct', 'ISGL_Concrete', main_poly_l1, 0.008, Z_L1 - 0.018)
    B.prism('IntStruct', 'ISGL_Concrete', annex_poly, 0.008, Z_L1 - 0.018)

    # L2 Structural Floor Slab + L1 Ceiling Plaster (punched cleanly around Grand Stairwell U=4.84..6.68, V=7.22..10.30!)
    def emit_l2_slab(u0, u1, v0, v1):
        B.box('IntCeil', 'ISGL_CeilingWhite', u0, u1, v0, v1, Z_CEIL_L1 - 0.016, Z_CEIL_L1)
        B.box('IntStruct', 'ISGL_Concrete', u0, u1, v0, v1, Z_CEIL_L1 + 0.014, Z_L2 - 0.018)

    emit_l2_slab(0.38, 4.82, 0.38, 20.74)
    emit_l2_slab(4.84, 6.70, 0.38, 7.20)
    emit_l2_slab(4.84, 6.70, 10.32, 20.74)
    emit_l2_slab(6.72, 10.22, 0.38, 20.74)
    # SEAMLESS room-aligned L2 carpets (ZERO floor-strip seams cutting across ANY room!)
    B.box('IntFloor', 'ISGL_BeigeCarpet', 0.39, 10.14, 0.39, 7.05, Z_L2 - 0.008, Z_L2)   # Classroom 1
    B.box('IntFloor', 'ISGL_BeigeCarpet', 0.39, 6.73, 10.49, 17.33, Z_L2 - 0.008, Z_L2) # Classroom 2
    B.box('IntFloor', 'ISGL_BeigeCarpet', 0.39, 6.73, 17.47, 20.70, Z_L2 - 0.008, Z_L2) # Library
    B.box('IntFloor', 'ISGL_BeigeCarpet', 0.39, 4.81, 7.19, 10.35, Z_L2 - 0.008, Z_L2)  # West Stair Landing
    B.box('IntFloor', 'ISGL_BeigeCarpet', 6.87, 10.14, 7.19, 14.27, Z_L2 - 0.008, Z_L2) # East Corridor
    B.box('IntFloor', 'ISGL_BeigeCarpet', 6.87, 10.14, 14.43, 20.70, Z_L2 - 0.008, Z_L2)# Enclosed Imam's Office!
    # East/NE Qibla Pentagon L2 Slab (U=10.24..21.86, clipped along U+V <= 31.72 so strictly clear of Qibla plaster!)
    q_l2_poly = [(10.24, 0.38), (21.82, 0.38), (21.82, 9.90), (11.00, 20.70), (10.24, 20.70)]
    B.prism('IntCeil', 'ISGL_CeilingWhite', q_l2_poly, Z_CEIL_L1 - 0.016, Z_CEIL_L1)
    B.prism('IntStruct', 'ISGL_Concrete', q_l2_poly, Z_CEIL_L1 + 0.014, Z_L2 - 0.018)
    B.prism('IntFloor', 'ISGL_PrayerCarpet', [(10.28, 0.42), (21.78, 0.42), (21.78, 9.86), (10.98, 20.66), (10.28, 20.66)], Z_L2 - 0.008, Z_L2)

    # L1 NE Annex Ceiling Plaster (Z = 4.10 .. 4.14, strictly below NE Annex roof eave 4.35!)
    B.prism('IntCeil', 'ISGL_CeilingWhite', annex_poly, Z_EAVE_ANNEX - 0.24, Z_EAVE_ANNEX - 0.20)
    # L2 Main Ceiling Plaster (Z = 6.43 .. 6.45, strictly below Main Hip Roof eave 6.55!)
    main_poly_l2 = [(0.38, 0.38), (21.82, 0.38), (21.82, 9.90), (11.00, 20.70), (0.38, 20.70)]
    B.prism('IntCeil', 'ISGL_CeilingWhite', main_poly_l2, Z_CEIL_L2 - 0.020, Z_CEIL_L2)

    # =========================================================================
    # 1. LEVEL 1 — FOYER, QIBLA MAIN PRAYER HALL, WUDU ROOM, RESTROOMS & NE MULTIPURPOSE/KITCHEN
    # =========================================================================
    # Finished L1 Room Floors (Z = 0.134 .. 0.140, 12mm clear above structural slab top 0.122!)
    B.box('IntFloor', 'ISGL_FoyerTile', 0.38, 6.72, 4.21, 10.36, 0.134, Z_L1)
    B.box('IntFloor', 'ISGL_Hardwood', 4.21, 6.72, 0.38, 4.18, 0.134, Z_L1)
    # Qibla-Aligned Emerald-Gold Prayer Carpet covering ENTIRE Main Prayer Hall!
    prayer_l1_poly = [(6.86, 0.40), (21.80, 0.40), (21.80, 9.88), (10.98, 20.68), (6.86, 20.68)]
    B.prism('IntFloor', 'ISGL_PrayerCarpet', prayer_l1_poly, 0.134, Z_L1)
    # NE Annex Community Multipurpose / Iftar Hall Tile + Kitchen Tile
    B.prism('IntFloor', 'ISGL_FoyerTile', annex_poly, 0.134, Z_L1)

    # L1 Pier-Aligned Interior Partitions (strictly on solid exterior piers: U=6.80, V=10.42, V=14.62!)
    add_int_wall_u(B, 6.80, 0.38, 20.74, Z_L1, Z_CEIL_L1, doors=[
        (4.80, 6.80, 2.55),   # Grand double-portal Foyer -> Main Prayer Hall!
        (11.60, 12.75, 2.25), # Wudu Room -> Prayer Hall access!
        (17.20, 18.25, 2.25), # Restroom Hall -> North Prayer Hall!
    ])
    add_int_wall_v(B, 10.42, 0.38, 6.74, Z_L1, Z_CEIL_L1, doors=[(1.85, 2.95, 2.25)])  # Foyer -> Wudu Room
    add_int_wall_v(B, 14.62, 0.38, 6.74, Z_L1, Z_CEIL_L1, doors=[])                    # Solid shared Wudu/Restroom wet wall!

    # --- 1a. SW ENTRY VESTIBULE, WALNUT SHOE CUBBIES (STRICTLY CLEAR OF WEST WINDOW!) & GRAND OAK STAIRCASE ---
    add_ceiling_fixture(B, 2.55, 7.10, Z_CEIL_L1, style='islamic_chandelier')
    add_stair_flight_v(B, 4.92, 6.62, 7.25, 10.25, Z_L1, Z_L2, n_steps=16)
    # Built-in dark walnut 4-tier Masjid Shoe Cubby Rack strictly on solid West wall South of West gable window (V=4.50..7.65 < 8.35!)
    B.box('IntFurn', 'ISGL_Walnut', 0.45, 0.92, 4.50, 7.65, Z_L1 + 0.016, Z_L1 + 1.24)
    for sz in (0.34, 0.62, 0.90):
        B.box('IntFurn', 'ISGL_Oak', 0.48, 0.94, 4.54, 7.61, Z_L1 + sz, Z_L1 + sz + 0.025)
    # Cushioned leather shoe-changing bench in foyer
    B.box('IntFurn', 'ISGL_Walnut', 1.65, 3.35, 6.30, 6.80, Z_L1 + 0.018, Z_L1 + 0.40)
    B.box('IntFurn', 'ISGL_LeatherBrown', 1.68, 3.32, 6.33, 6.77, Z_L1 + 0.408, Z_L1 + 0.48)
    # Framed Islamic geometric medallion welcome plaque on Foyer wall (U=6.71, V=4.10..4.70)
    B.box('IntFurn', 'ISGL_Walnut', 6.66, 6.71, 4.10, 4.70, Z_L1 + 1.35, Z_L1 + 2.25)
    # Continuous dark-walnut baseboards in Foyer + SW Hardwood Welcome & Islamic Literature Nook!
    B.box('IntTrim', 'ISGL_DarkWood', 0.42, 1.78, 10.312, 10.338, Z_L1 + 0.014, Z_L1 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 3.04, 6.66, 10.312, 10.338, Z_L1 + 0.014, Z_L1 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 6.69, 6.715, 6.86, 10.30, Z_L1 + 0.014, Z_L1 + 0.12)
    # SW Hardwood Welcome Console Table + 2 Leather Guest Chairs + Brass Lamp (zero bare empty corner!)
    B.box('IntFurn', 'ISGL_Walnut', 4.45, 6.45, 0.56, 1.06, Z_L1 + 0.72, Z_L1 + 0.77)
    for lu in (4.55, 6.35):
        for lv in (0.64, 0.98):
            B.cyl('IntFurn', 'ISGL_Walnut', lu, lv, Z_L1 + 0.016, Z_L1 + 0.712, 0.028, segs=10)
    add_bankers_lamp(B, 5.45, 0.80, Z_L1 + 0.77, yaw_deg=0.0)
    add_wooden_chair(B, 4.95, 2.50, Z_L1, yaw_deg=-20.0, mat='ISGL_Walnut', pad_mat='ISGL_LeatherBrown')
    add_wooden_chair(B, 5.95, 2.50, Z_L1, yaw_deg=20.0, mat='ISGL_Walnut', pad_mat='ISGL_LeatherBrown')

    # --- 1b. GRAND MAIN PRAYER HALL (MUSALLA) — QIBLA MIHRAB, MINBAR, CHANDELIERS & QUR'AN SHELVES ---
    # Wall-to-wall exposed dark-walnut ceiling beams running South wall (V=0.37) -> 45-deg mitered cleanly onto Qibla wall (U+V=31.744)!
    for bu in (10.20, 13.60, 17.40):
        u_a, u_b = bu - 0.10, bu + 0.10
        v_qa = min(20.74, 31.744 - u_a)
        v_qb = min(20.74, 31.744 - u_b)
        B.prism('IntTrim', 'ISGL_Walnut', [(u_a, 0.370), (u_b, 0.370), (u_b, v_qb), (u_a, v_qa)], Z_CEIL_L1 - 0.21, Z_CEIL_L1 - 0.024)
    add_ceiling_fixture(B, 11.80, 6.80, Z_CEIL_L1, style='islamic_chandelier')
    add_ceiling_fixture(B, 16.20, 9.20, Z_CEIL_L1, style='islamic_chandelier')
    add_ceiling_fixture(B, 11.20, 14.50, Z_CEIL_L1, style='islamic_chandelier')
    # Focal 45-deg NE Qibla Mihrab Niche & Stepped Carved Walnut Minbar!
    add_mihrab_and_minbar(B, 17.60, 14.14, Z_L1, Z_CEIL_L1, full_minbar=True)
    # Stocked Walnut Qur'an & Islamic Book Shelves along solid Prayer Hall walls (clear of windows!)
    add_bookcase(B, 7.12, 2.60, Z_L1, length=2.40, height=2.15, yaw_deg=-90.0)
    add_bookcase(B, 7.12, 9.20, Z_L1, length=2.40, height=2.15, yaw_deg=-90.0)
    add_bookcase(B, 21.56, 5.20, Z_L1, length=3.20, height=2.15, yaw_deg=90.0)
    # Continuous dark-walnut baseboards along Prayer Hall South, East & 45-deg Qibla walls
    B.box('IntTrim', 'ISGL_DarkWood', 6.92, 21.80, 0.41, 0.435, Z_L1 + 0.014, Z_L1 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 21.81, 21.835, 2.05, 9.85, Z_L1 + 0.014, Z_L1 + 0.12)

    # --- 1c. DEDICATED WUDU (ABLUTION) ROOM & TILED ADA RESTROOMS (ALL DOORWAYS 100% UNOBSTRUCTED!) ---
    add_wudu_and_restroom(B, 0.40, 6.72, 10.50, 14.54, Z_L1, Z_CEIL_L1, is_wudu=True, east_door=(11.60, 12.75))
    add_wudu_and_restroom(B, 0.40, 6.72, 14.70, 20.70, Z_L1, Z_CEIL_L1, is_wudu=False, east_door=(17.20, 18.25))

    # --- 1d. NE ANNEX COMMUNITY MULTIPURPOSE / IFTAR DINING HALL & SERVING KITCHEN ---
    add_ceiling_fixture(B, 18.40, 16.40, Z_EAVE_ANNEX - 0.24, style='islamic_chandelier')
    add_ceiling_fixture(B, 16.20, 19.20, Z_EAVE_ANNEX - 0.24, radius=0.20)
    # Two Solid-Oak Community Iftar Banquet Tables (strictly clear of 45-deg Qibla wall!) w/ Emerald Runners, Plates & 12 Chairs!
    for tu_b in (18.45, 20.45):
        B.box('IntFurn', 'ISGL_Oak', tu_b - 0.46, tu_b + 0.46, 15.10, 17.70, Z_L1 + 0.72, Z_L1 + 0.78)
        B.box('IntFurn', 'ISGL_TealAccent', tu_b - 0.15, tu_b + 0.15, 15.18, 17.62, Z_L1 + 0.788, Z_L1 + 0.796)
        B.cyl('IntFurn', 'ISGL_BrassGold', tu_b, 16.40, Z_L1 + 0.804, Z_L1 + 0.88, 0.085, segs=14)
        for lu in (tu_b - 0.34, tu_b + 0.34):
            for lv in (15.24, 17.56):
                B.cyl('IntFurn', 'ISGL_Oak', lu, lv, Z_L1 + 0.014, Z_L1 + 0.712, 0.032, segs=12)
        for cv_c in (15.55, 16.40, 17.25):
            add_wooden_chair(B, tu_b - 0.74, cv_c, Z_L1, yaw_deg=-90.0)
            add_wooden_chair(B, tu_b + 0.74, cv_c, Z_L1, yaw_deg=90.0)
            for sgn_p in (-1, 1):
                pu_p = tu_b + sgn_p * 0.29
                B.cyl('IntFurn', 'ISGL_WhitePorcelain', pu_p, cv_c, Z_L1 + 0.788, Z_L1 + 0.802, 0.110, segs=16)
    # Community Serving Kitchen along North Annex wall (U=13.95..19.20, V=19.70..20.52 — double-door fridge, raised-panel oak base & upper cabinets, subway backsplash, punched sink & warmers!)
    B.box('IntFurn', 'ISGL_Stainless', 13.95, 14.95, 19.74, 20.52, Z_L1 + 0.016, Z_L1 + 2.08)
    # Articulated twin brushed-stainless refrigerator doors + bottom compressor grille + vertical chrome handles
    B.box('IntFurn', 'ISGL_Stainless', 13.97, 14.44, 19.706, 19.730, Z_L1 + 0.36, Z_L1 + 2.04)
    B.box('IntFurn', 'ISGL_Stainless', 14.46, 14.93, 19.706, 19.730, Z_L1 + 0.36, Z_L1 + 2.04)
    B.box('IntFurn', 'ISGL_Charcoal', 14.00, 14.90, 19.704, 19.726, Z_L1 + 0.08, Z_L1 + 0.33)
    B.rod('IntFurn', 'ISGL_Stainless', (14.40, 19.680, Z_L1 + 1.05), (14.40, 19.680, Z_L1 + 1.65), 0.012, 0.012, segs=8)
    B.rod('IntFurn', 'ISGL_Stainless', (14.50, 19.680, Z_L1 + 1.05), (14.50, 19.680, Z_L1 + 1.65), 0.012, 0.012, segs=8)
    # Glazed white subway-tile kitchen backsplash cleanly clear of North kitchen window (U=15.80..16.90, Z=1.15..2.25)!
    B.box('IntTrim', 'ISGL_SubwayTile', 15.05, 15.76, 20.556, 20.576, Z_L1 + 0.94, Z_L1 + 1.60)
    B.box('IntTrim', 'ISGL_SubwayTile', 16.94, 19.20, 20.556, 20.576, Z_L1 + 0.94, Z_L1 + 1.60)
    # Raised-panel Oak Base Cabinets w/ Dark-Wood Toe-Kick, Recessed Paneled Doors & Stainless Pulls + Punched Granite Counter!
    B.box('IntFurn', 'ISGL_DarkWood', 15.08, 19.18, 19.82, 20.52, Z_L1 + 0.014, Z_L1 + 0.11)
    B.box('IntFurn', 'ISGL_Oak', 15.05, 19.20, 19.74, 20.52, Z_L1 + 0.118, Z_L1 + 0.76)
    B.box('IntFurn', 'ISGL_Oak', 15.05, 19.20, 19.74, 19.82, Z_L1 + 0.768, Z_L1 + 0.88)
    B.box('IntFurn', 'ISGL_Oak', 15.05, 15.09, 19.828, 20.52, Z_L1 + 0.768, Z_L1 + 0.88)
    B.box('IntFurn', 'ISGL_Oak', 19.16, 19.20, 19.828, 20.52, Z_L1 + 0.768, Z_L1 + 0.88)
    for kb in range(8):
        ba = 15.09 + kb * 0.506 + 0.012; bb = 15.09 + (kb + 1) * 0.506 - 0.012
        B.box('IntFurn', 'ISGL_Oak', ba, bb, 19.712, 19.730, Z_L1 + 0.14, Z_L1 + 0.72)
        B.box('IntFurn', 'ISGL_DarkWood', ba + 0.04, bb - 0.04, 19.696, 19.704, Z_L1 + 0.18, Z_L1 + 0.68)
        B.box('IntFurn', 'ISGL_Oak', ba, bb, 19.712, 19.730, Z_L1 + 0.74, Z_L1 + 0.86)
        pu_b = bb - 0.045 if kb % 2 == 0 else ba + 0.045
        B.rod('IntFurn', 'ISGL_Stainless', (pu_b, 19.680, Z_L1 + 0.54), (pu_b, 19.680, Z_L1 + 0.66), 0.008, 0.008, segs=8)
        B.rod('IntFurn', 'ISGL_Stainless', (0.5 * (ba + bb) - 0.05, 19.680, Z_L1 + 0.80), (0.5 * (ba + bb) + 0.05, 19.680, Z_L1 + 0.80), 0.008, 0.008, segs=8)
    B.box('IntFurn', 'ISGL_Granite', 15.05, 16.06, 19.70, 20.54, Z_L1 + 0.888, Z_L1 + 0.93)
    B.box('IntFurn', 'ISGL_Granite', 16.74, 19.20, 19.70, 20.54, Z_L1 + 0.888, Z_L1 + 0.93)
    B.box('IntFurn', 'ISGL_Granite', 16.07, 16.73, 19.70, 19.86, Z_L1 + 0.888, Z_L1 + 0.93)
    B.box('IntFurn', 'ISGL_Granite', 16.07, 16.73, 20.38, 20.54, Z_L1 + 0.888, Z_L1 + 0.93)
    # Recessed stainless commercial sink basin & drain
    B.box('IntFurn', 'ISGL_Stainless', 16.08, 16.72, 19.87, 20.37, Z_L1 + 0.770, Z_L1 + 0.790)
    B.box('IntFurn', 'ISGL_Stainless', 16.08, 16.10, 19.87, 20.37, Z_L1 + 0.796, Z_L1 + 0.922)
    B.box('IntFurn', 'ISGL_Stainless', 16.70, 16.72, 19.87, 20.37, Z_L1 + 0.796, Z_L1 + 0.922)
    B.box('IntFurn', 'ISGL_Stainless', 16.11, 16.69, 19.87, 19.89, Z_L1 + 0.796, Z_L1 + 0.922)
    B.box('IntFurn', 'ISGL_Stainless', 16.11, 16.69, 20.35, 20.37, Z_L1 + 0.796, Z_L1 + 0.922)
    B.cyl('IntFurn', 'ISGL_Charcoal', 16.40, 20.12, Z_L1 + 0.798, Z_L1 + 0.804, 0.036, segs=12)
    B.cyl('IntFurn', 'ISGL_Stainless', 16.40, 20.44, Z_L1 + 0.938, Z_L1 + 1.25, 0.016, segs=12)
    B.rod('IntFurn', 'ISGL_Stainless', (16.40, 20.44, Z_L1 + 1.25), (16.40, 20.20, Z_L1 + 1.18), 0.012, 0.011, segs=10)
    for wu in (17.55, 18.45):
        B.box('IntFurn', 'ISGL_Stainless', wu - 0.28, wu + 0.28, 19.86, 20.36, Z_L1 + 0.938, Z_L1 + 1.12)
        B.cyl('IntFurn', 'ISGL_BrassGold', wu, 20.11, Z_L1 + 1.128, Z_L1 + 1.16, 0.032, segs=12)
    # Raised-panel oak upper kitchen cabinets w/ recessed dark-wood frame relief & crown trim (U=17.15..19.20)!
    B.box('IntFurn', 'ISGL_Oak', 17.15, 19.20, 20.16, 20.54, Z_L1 + 1.62, Z_L1 + 2.42)
    B.box('IntFurn', 'ISGL_Walnut', 17.13, 19.22, 20.12, 20.54, Z_L1 + 2.428, Z_L1 + 2.48)
    for kc in range(4):
        ca = 17.18 + kc * 0.50 + 0.012; cb = 17.18 + (kc + 1) * 0.50 - 0.012
        B.box('IntFurn', 'ISGL_Oak', ca, cb, 20.132, 20.152, Z_L1 + 1.65, Z_L1 + 2.39)
        B.box('IntFurn', 'ISGL_DarkWood', ca + 0.04, cb - 0.04, 20.114, 20.122, Z_L1 + 1.71, Z_L1 + 2.33)
        pu_k = cb - 0.045 if kc % 2 == 0 else ca + 0.045
        B.rod('IntFurn', 'ISGL_Stainless', (pu_k, 20.098, Z_L1 + 1.72), (pu_k, 20.098, Z_L1 + 1.84), 0.008, 0.008, segs=8)

    # =========================================================================
    # 2. LEVEL 2 — WOMEN'S PRAYER GALLERY, 2 SUNDAY SCHOOL CLASSROOMS, LIBRARY & ENCLOSED IMAM OFFICE
    # =========================================================================
    # L2 Pier-Aligned Partitions w/ PUNCHED OPEN MASHRABIYA GALLERY WINDOW NICHE (V=5.10..7.30, Z=0.90..2.35)!
    add_int_wall_u(B, 10.22, 0.38, 20.74, Z_L2, Z_CEIL_L2, doors=[
        (7.80, 9.60, 2.45),   # Grand portal into 2F Women's Prayer Gallery!
        (15.20, 16.20, 2.22), # Imam's Office -> 2F Women's Gallery access
    ], windows=[
        (5.10, 7.30, 0.90, 2.35),  # Open carved walnut Islamic Mashrabiya lattice window niche!
    ])
    add_int_wall_u(B, 6.80, 10.42, 20.74, Z_L2, Z_CEIL_L2, doors=[
        (12.20, 13.20, 2.22), # Hall -> Classroom 2
        (18.30, 19.30, 2.22), # Hall -> 2F Library
    ])
    add_int_wall_v(B, 7.12, 0.38, 10.12, Z_L2, Z_CEIL_L2, doors=[(7.60, 8.60, 2.22)])  # Hall -> Classroom 1
    add_int_wall_v(B, 10.42, 0.38, 6.72, Z_L2, Z_CEIL_L2)
    add_int_wall_v(B, 17.40, 0.38, 6.72, Z_L2, Z_CEIL_L2)
    # Partition enclosing the Imam's Study & Counseling Office (V = 14.35, U = 6.88..10.14, open doorway U = 7.95..9.05)!
    add_int_wall_v(B, 14.35, 6.88, 10.14, Z_L2, Z_CEIL_L2, doors=[(7.95, 9.05, 2.22)])

    # Full 3-Sided Wrap-Around Walnut Safety Balustrade around L2 Grand Stairwell Opening (U=4.84..6.68, V=7.22..10.30)!
    B.box('IntStair', 'ISGL_Walnut', 4.84, 4.92, 7.22, 10.30, Z_L2 + 0.94, Z_L2 + 1.00)
    B.box('IntStair', 'ISGL_Walnut', 4.92, 6.68, 7.22, 7.30, Z_L2 + 0.94, Z_L2 + 1.00)
    B.box('IntStair', 'ISGL_Walnut', 6.60, 6.68, 7.30, 10.30, Z_L2 + 0.94, Z_L2 + 1.00)
    for nu, nv in [(4.88, 7.26), (6.64, 7.26), (4.88, 10.26), (6.64, 10.26)]:
        B.box('IntStair', 'ISGL_Walnut', nu - 0.055, nu + 0.055, nv - 0.055, nv + 0.055, Z_L2 + 0.014, Z_L2 + 1.06)
    for bv in np.linspace(7.50, 10.02, 11):
        B.cyl('IntStair', 'ISGL_DarkWood', 4.88, bv, Z_L2 + 0.014, Z_L2 + 0.932, 0.016, segs=8)
        B.cyl('IntStair', 'ISGL_DarkWood', 6.64, bv, Z_L2 + 0.014, Z_L2 + 0.932, 0.016, segs=8)
    for bu in np.linspace(5.12, 6.40, 6):
        B.cyl('IntStair', 'ISGL_DarkWood', bu, 7.26, Z_L2 + 0.014, Z_L2 + 0.932, 0.016, segs=8)
    # Dark-wood stairwell ceiling fascia skirt trimming open L2 cutout (10mm clear inside stairwell!)
    B.box('IntTrim', 'ISGL_DarkWood', 4.830, 4.856, 7.22, 10.30, Z_CEIL_L1 + 0.014, Z_L2 - 0.018)
    B.box('IntTrim', 'ISGL_DarkWood', 6.664, 6.690, 7.22, 10.30, Z_CEIL_L1 + 0.014, Z_L2 - 0.018)
    B.box('IntTrim', 'ISGL_DarkWood', 4.860, 6.660, 7.210, 7.236, Z_CEIL_L1 + 0.014, Z_L2 - 0.018)

    # --- 2a. WOMEN'S PRAYER GALLERY (UPPER MUSALLA, U=10.30..21.86) ---
    # Wall-to-wall 45-deg mitered walnut ceiling beams (South wall V=0.37 -> Qibla plaster U+V=31.744, ZERO floating ends!)
    for bu in (13.60, 17.40):
        u_a, u_b = bu - 0.10, bu + 0.10
        v_qa = min(20.68, 31.744 - u_a)
        v_qb = min(20.68, 31.744 - u_b)
        B.prism('IntTrim', 'ISGL_Walnut', [(u_a, 0.370), (u_b, 0.370), (u_b, v_qb), (u_a, v_qa)], Z_CEIL_L2 - 0.19, Z_CEIL_L2 - 0.030)
    add_ceiling_fixture(B, 14.50, 5.50, Z_CEIL_L2, style='islamic_chandelier')
    add_ceiling_fixture(B, 15.20, 11.40, Z_CEIL_L2, style='islamic_chandelier')
    add_ceiling_fixture(B, 11.80, 15.60, Z_CEIL_L2, style='islamic_chandelier')
    add_mihrab_and_minbar(B, 17.60, 14.14, Z_L2, Z_CEIL_L2, full_minbar=False)
    add_bookcase(B, 21.56, 5.20, Z_L2, length=3.00, height=2.15, yaw_deg=90.0)
    B.box('IntTrim', 'ISGL_DarkWood', 10.32, 21.78, 0.41, 0.435, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 21.78, 21.805, 0.44, 9.85, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 10.30, 10.325, 0.44, 7.76, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 10.30, 10.325, 9.64, 15.16, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 10.30, 10.325, 16.24, 20.65, Z_L2 + 0.014, Z_L2 + 0.12)
    # True 3D Carved Walnut Islamic Geometric Mashrabiya Diamond-Lattice Screen inside the punched open gallery window (V=5.16..7.24, Z=0.95..2.30)!
    B.box('IntFurn', 'ISGL_Walnut', 10.30, 10.52, 5.10, 7.30, Z_L2 + 0.86, Z_L2 + 0.90)  # Deep Qur'an display sill!
    for mv in np.linspace(5.40, 7.00, 5):
        B.box('IntTrim', 'ISGL_Walnut', 10.19, 10.25, mv - 0.018, mv + 0.018, Z_L2 + 0.956, Z_L2 + 2.292)
    for mz in (1.30, 1.64, 1.98):
        B.box('IntTrim', 'ISGL_Walnut', 10.19, 10.25, 5.16, 7.24, Z_L2 + mz - 0.018, Z_L2 + mz + 0.018)
    # Diagonal Islamic diamond latticework rods inside each bay of the open Mashrabiya screen!
    vs_m = [5.16, 5.40, 5.80, 6.20, 6.60, 7.00, 7.24]
    zs_m = [0.96, 1.30, 1.64, 1.98, 2.29]
    for iv in range(len(vs_m) - 1):
        for iz in range(len(zs_m) - 1):
            va_m, vb_m = vs_m[iv], vs_m[iv + 1]
            za_m, zb_m = Z_L2 + zs_m[iz], Z_L2 + zs_m[iz + 1]
            B.rod('IntTrim', 'ISGL_BrassGold', (10.22, va_m + 0.02, za_m + 0.02), (10.22, vb_m - 0.02, zb_m - 0.02), 0.010, 0.010, segs=6)
            B.rod('IntTrim', 'ISGL_BrassGold', (10.22, va_m + 0.02, zb_m - 0.02), (10.22, vb_m - 0.02, za_m + 0.02), 0.010, 0.010, segs=6)

    # --- 2b. ISLAMIC SUNDAY SCHOOL CLASSROOM 1 (SW, U=0.40..10.14, V=0.40..7.02) ---
    add_ceiling_fixture(B, 3.50, 3.70, Z_CEIL_L2, radius=0.22)
    add_ceiling_fixture(B, 7.20, 3.70, Z_CEIL_L2, radius=0.22)
    # Framed classroom whiteboard on North solid wall (V=7.02, U=3.20..6.40) + Teacher's Desk!
    B.box('IntFurn', 'ISGL_DarkWood', 3.20, 6.40, 6.96, 7.01, Z_L2 + 1.05, Z_L2 + 2.25)
    B.box('IntFurn', 'ISGL_Whiteboard', 3.28, 6.32, 6.935, 6.952, Z_L2 + 1.12, Z_L2 + 2.18)
    add_study_desk(B, 2.10, 5.80, Z_L2, yaw_deg=0.0, has_monitor=True)
    # 2 Rows of Student Classroom Study Tables + 8 Contoured Chairs + Stocked Bookcase!
    for sv_t in (2.30, 4.30):
        for su_t in (3.20, 6.20):
            B.box('IntFurn', 'ISGL_Oak', su_t - 0.90, su_t + 0.90, sv_t - 0.36, sv_t + 0.36, Z_L2 + 0.72, Z_L2 + 0.77)
            for lu in (su_t - 0.80, su_t + 0.80):
                for lv in (sv_t - 0.28, sv_t + 0.28):
                    B.cyl('IntFurn', 'ISGL_Charcoal', lu, lv, Z_L2 + 0.014, Z_L2 + 0.712, 0.022, segs=10)
            add_wooden_chair(B, su_t - 0.45, sv_t - 0.62, Z_L2, yaw_deg=0.0)
            add_wooden_chair(B, su_t + 0.45, sv_t - 0.62, Z_L2, yaw_deg=0.0)
    add_bookcase(B, 9.85, 3.60, Z_L2, length=2.40, height=2.15, yaw_deg=90.0)

    # --- 2c. ISLAMIC SUNDAY SCHOOL CLASSROOM 2 (Mid-West, U=0.40..6.72, V=10.50..17.30) ---
    add_ceiling_fixture(B, 3.55, 13.90, Z_CEIL_L2, radius=0.22)
    B.box('IntFurn', 'ISGL_DarkWood', 2.00, 4.90, 17.24, 17.29, Z_L2 + 1.05, Z_L2 + 2.25)
    B.box('IntFurn', 'ISGL_Whiteboard', 2.08, 4.82, 17.215, 17.232, Z_L2 + 1.12, Z_L2 + 2.18)
    for sv_t in (12.40, 14.60):
        B.box('IntFurn', 'ISGL_Oak', 2.10, 4.90, sv_t - 0.38, sv_t + 0.38, Z_L2 + 0.72, Z_L2 + 0.77)
        for lu in (2.25, 4.75):
            for lv in (sv_t - 0.30, sv_t + 0.30):
                B.cyl('IntFurn', 'ISGL_Charcoal', lu, lv, Z_L2 + 0.014, Z_L2 + 0.712, 0.022, segs=10)
        for cu_c in (2.70, 3.50, 4.30):
            add_wooden_chair(B, cu_c, sv_t - 0.62, Z_L2, yaw_deg=0.0)

    # --- 2d. 2F ISLAMIC LIBRARY & READING LOUNGE (NW, U=0.40..6.72, V=17.48..20.70) ---
    add_ceiling_fixture(B, 3.55, 19.10, Z_CEIL_L2, style='islamic_chandelier')
    add_bookcase(B, 4.80, 20.42, Z_L2, length=2.40, height=2.25, yaw_deg=180.0)
    add_bookcase(B, 3.50, 17.74, Z_L2, length=2.60, height=2.25, yaw_deg=0.0)
    B.box('IntFurn', 'ISGL_Oak', 2.00, 4.80, 18.65, 19.65, Z_L2 + 0.72, Z_L2 + 0.78)
    for lu in (2.15, 4.65):
        for lv in (18.78, 19.52):
            B.cyl('IntFurn', 'ISGL_Oak', lu, lv, Z_L2 + 0.014, Z_L2 + 0.712, 0.036, segs=12)
    for cu_c in (2.65, 3.40, 4.15):
        add_wooden_chair(B, cu_c, 18.30, Z_L2, yaw_deg=0.0, pad_mat='ISGL_BurgundyAccent')
        add_wooden_chair(B, cu_c, 20.00, Z_L2, yaw_deg=180.0, pad_mat='ISGL_BurgundyAccent')
    add_bankers_lamp(B, 3.40, 19.15, Z_L2 + 0.78, yaw_deg=0.0)

    # --- 2e. ENCLOSED IMAM'S STUDY & COUNSELING OFFICE, WEST STAIR LANDING & CONTINUOUS L2 BASEBOARDS ---
    add_ceiling_fixture(B, 8.50, 17.50, Z_CEIL_L2, style='islamic_chandelier')
    add_ceiling_fixture(B, 8.50, 11.40, Z_CEIL_L2, radius=0.18)
    add_ceiling_fixture(B, 2.35, 8.65, Z_CEIL_L2, radius=0.18)
    # West Stairwell Landing reading bench
    B.box('IntFurn', 'ISGL_Walnut', 0.65, 2.25, 9.65, 10.15, Z_L2 + 0.016, Z_L2 + 0.40)
    B.box('IntFurn', 'ISGL_LeatherBrown', 0.68, 2.22, 9.68, 10.12, Z_L2 + 0.408, Z_L2 + 0.48)
    # Imam's Enclosed Office (U=6.88..10.14, V=14.43..20.70): Persian burgundy/gold rug (clear of desk!), Imam desk, 2 guest chairs, bookcase & framed Islamic medallion art!
    B.box('IntFloor', 'ISGL_BurgundyAccent', 7.35, 9.65, 15.10, 17.55, Z_L2 + 0.008, Z_L2 + 0.016)
    B.box('IntFloor', 'ISGL_BrassGold', 7.45, 9.55, 15.20, 17.45, Z_L2 + 0.024, Z_L2 + 0.028)
    B.box('IntFloor', 'ISGL_BurgundyAccent', 7.53, 9.47, 15.28, 17.37, Z_L2 + 0.036, Z_L2 + 0.040)
    add_study_desk(B, 8.55, 18.45, Z_L2, yaw_deg=180.0, has_monitor=True)
    add_wooden_chair(B, 7.95, 16.55, Z_L2 + 0.040, yaw_deg=15.0, mat='ISGL_Walnut', pad_mat='ISGL_LeatherBrown')
    add_wooden_chair(B, 9.15, 16.55, Z_L2 + 0.040, yaw_deg=-15.0, mat='ISGL_Walnut', pad_mat='ISGL_LeatherBrown')
    add_bookcase(B, 7.12, 16.40, Z_L2, length=2.20, height=2.15, yaw_deg=-90.0)
    # Framed Islamic geometric calligraphy art on North wall behind Imam's desk (V=20.72)!
    B.box('IntFurn', 'ISGL_Walnut', 7.95, 9.15, 20.68, 20.72, Z_L2 + 1.25, Z_L2 + 2.45)
    B.uv_panel('IntFurn', 'ISGL_IslamicMedallion', (9.10, 20.670, Z_L2 + 1.30), (8.00, 20.670, Z_L2 + 1.30),
               (8.00, 20.670, Z_L2 + 2.40), (9.10, 20.670, Z_L2 + 2.40))
    # Continuous dark-walnut baseboards across ALL L2 rooms (Corridor, Imam's Office, Classrooms 1 & 2, Library)!
    B.box('IntTrim', 'ISGL_DarkWood', 0.42, 7.52, 7.01, 7.035, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 8.68, 10.10, 7.01, 7.035, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 0.42, 6.68, 10.50, 10.525, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 0.42, 6.68, 17.28, 17.305, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 0.40, 0.425, 10.54, 17.26, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 0.40, 0.425, 17.50, 20.66, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 6.88, 6.905, 10.50, 12.14, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 6.88, 6.905, 13.26, 14.26, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 10.10, 10.125, 9.66, 14.26, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 6.88, 6.905, 14.44, 18.24, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 6.88, 6.905, 19.36, 20.66, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 10.10, 10.125, 16.26, 20.66, Z_L2 + 0.014, Z_L2 + 0.12)
    B.box('IntTrim', 'ISGL_DarkWood', 6.92, 10.08, 20.70, 20.725, Z_L2 + 0.014, Z_L2 + 0.12)


# ---------------------------------------------------------------------------
# Calibrated Native Cycles Interior Area Lights (Invisible Camera/Glossy/Transmission!)
# ---------------------------------------------------------------------------
def add_native_lights(coll):
    specs = [
        # Level 1 (Prayer Hall lights at Z=3.02 strictly below walnut ceiling beams 3.14..3.326!)
        ('L1_Foyer',        2.60,  7.00, 3.14, 2.4, 2.8, 220, (1.0, 0.94, 0.84)),
        ('L1_Welcome',      5.45,  2.20, 3.14, 1.8, 2.2, 150, (1.0, 0.94, 0.84)),
        ('L1_Prayer_SW',   11.20,  5.50, 3.02, 3.6, 3.6, 360, (1.0, 0.94, 0.84)),
        ('L1_Prayer_SE',   17.40,  5.20, 3.02, 3.6, 3.6, 360, (1.0, 0.94, 0.84)),
        ('L1_Prayer_NE',   15.80, 11.40, 3.02, 3.4, 3.4, 360, (1.0, 0.94, 0.84)),
        ('L1_Prayer_NW',   10.80, 14.50, 3.02, 3.2, 3.6, 320, (1.0, 0.94, 0.84)),
        ('L1_Mihrab_Glow', 16.90, 13.60, 2.55, 1.2, 1.2,  95, (1.0, 0.88, 0.66)),
        ('L1_Wudu',         3.60, 12.50, 3.14, 2.6, 2.2, 240, (0.98, 0.99, 1.00)),
        ('L1_Restroom',     3.60, 17.70, 3.14, 2.8, 2.6, 250, (0.98, 0.99, 1.00)),
        ('L1_Annex_Hall',  18.80, 16.20, 3.92, 3.0, 3.2, 320, (1.0, 0.94, 0.84)),
        ('L1_Annex_Kit',   16.60, 19.20, 3.92, 3.0, 1.6, 280, (0.98, 0.98, 0.96)),
        # Level 2 (Women's Gallery lights at Z=6.08 strictly below walnut ceiling beams 6.16..6.32!)
        ('L2_Gallery_S',   15.80,  5.20, 6.08, 4.0, 3.6, 380, (1.0, 0.94, 0.84)),
        ('L2_Gallery_N',   15.20, 11.60, 6.08, 3.6, 3.6, 400, (1.0, 0.94, 0.84)),
        ('L2_Gallery_NW',  11.80, 16.00, 6.08, 2.6, 3.2, 300, (1.0, 0.94, 0.84)),
        ('L2_Mihrab_Glow', 16.90, 13.60, 5.95, 1.2, 1.2,  95, (1.0, 0.88, 0.66)),
        ('L2_Class1_W',     3.50,  3.70, 6.22, 2.8, 3.2, 260, (0.99, 0.97, 0.92)),
        ('L2_Class1_E',     7.40,  3.70, 6.22, 2.4, 3.2, 240, (0.99, 0.97, 0.92)),
        ('L2_Class2',       3.55, 13.90, 6.22, 3.0, 3.4, 280, (0.99, 0.97, 0.92)),
        ('L2_Library',      3.55, 19.10, 6.22, 2.8, 2.0, 240, (1.0, 0.94, 0.84)),
        ('L2_Stair_West',   2.35,  8.65, 6.22, 2.2, 2.2, 200, (1.0, 0.95, 0.86)),
        ('L2_Corridor',     8.50, 11.40, 6.22, 2.0, 3.4, 220, (1.0, 0.95, 0.86)),
        ('L2_Imam_Office',  8.50, 17.50, 6.22, 2.2, 3.8, 260, (1.0, 0.94, 0.84)),
    ]
    for name, u, v, z, su, sv, energy, col in specs:
        ld = bpy.data.lights.new(f'ISGL_Light_{name}', type='AREA')
        ld.shape = 'RECTANGLE'; ld.size = su; ld.size_y = sv
        ld.energy = energy; ld.color = col; ld.spread = math.radians(125.0)
        lo = bpy.data.objects.new(f'ISGL_Light_{name}', ld)
        lo.location = uvz_to_world(u, v, z)
        lo.rotation_euler = (0.0, 0.0, ANG_U)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        coll.objects.link(lo)


def main():
    coll = reset_scene()
    mats = build_materials()
    B = Builder(coll, mats)

    build_exterior(B)
    build_interior(B)
    B.commit_all()
    add_native_lights(coll)

    coll['asset_id'] = ASSET_ID
    coll['building_name'] = 'Islamic Society of Greater Lafayette (ISGL)'
    coll['address'] = '1022 First Street, West Lafayette, IN'
    coll['gis_fid'] = 771
    coll['second_pass_revision'] = 'r02'
    coll['placement_transform'] = 'identity; object coordinates retained in campus world space'

    sc = bpy.context.scene
    for ob in list(sc.collection.objects):
        if ob.name not in coll.objects:
            sc.collection.objects.unlink(ob)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()

    out_abs = os.path.abspath(OUTPUT_BLEND)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)
    print(f'[ISGL SECOND PASS] Saved {out_abs} | objects={len(coll.objects)} | materials={len(bpy.data.materials)}')


if __name__ == '__main__':
    main()
