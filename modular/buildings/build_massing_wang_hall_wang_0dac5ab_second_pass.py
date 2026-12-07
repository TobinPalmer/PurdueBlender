"""Second-Pass Exterior + Full 4-Floor Walkable Interior Builder for Seng-Liang Wang Hall (WANG).

Stable Asset ID : massing_wang_hall_wang_0dac5ab
Export Collection: Asset_massing_wang_hall_wang_0dac5ab
Scene Name      : Building_massing_wang_hall_wang_0dac5ab
Address         : 516 Northwestern Avenue, West Lafayette, IN (Purdue GIS FID 895 / OSM way 301932787)
Coordinate Frame: Local meters centered on manifest placement_origin_xy_m = [98.295490, 339.910096],
                  X=east, Y=north, Z=up (grade Z=0.0). Preserves exact OSM footprint orientation (-50.43 deg).

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python modular/buildings/build_massing_wang_hall_wang_0dac5ab_second_pass.py < /dev/null
"""
import math
import os
import bpy
import numpy as np
from mathutils import Vector

ASSET_ID = 'massing_wang_hall_wang_0dac5ab'
COLL_NAME = f'Asset_{ASSET_ID}'
SCENE_NAME = f'Building_{ASSET_ID}'
OUTPUT_BLEND = os.path.join('modular', 'buildings', f'{ASSET_ID}.blend')

# Exact orthogonal UV frame derived from OSM way 301932787 centered on manifest placement anchor
UX, UY = 0.637036, -0.770834   # +U: NW -> SE along Northwestern Ave (0.0 .. 106.97 m)
VX, VY = 0.770834, 0.637036    # +V: SW (Northwestern Ave) -> NE (rear parking lot) (0.0 .. 35.88 m)
UMIN = -52.8330
VMIN = -19.0670
ANG_U = math.atan2(UY, UX)

# Verified 4-Story Architectural Vertical Datums (meters above grade Z = 0.0)
Z_L1 = 0.14
Z_CEIL_L1 = 4.20
Z_L2 = 4.50
Z_CEIL_L2 = 8.05
Z_L3 = 8.35
Z_CEIL_L3 = 11.85
Z_L4 = 12.15
Z_CEIL_L4 = 15.55
Z_ROOF = 15.85
Z_PARAPET = 16.35
Z_ATRIUM_WALL = 17.85
Z_ATRIUM_APEX = 19.45
Z_PENTHOUSE = 19.10
Z_SE_TOWER = 20.40
WALL_T = 0.44


def uvz_to_local(u, v, z):
    ru = u + UMIN
    rv = v + VMIN
    return (ru * UX + rv * VX, ru * UY + rv * VY, z)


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
# Packed Architectural Graphics (Mondrian Tile Backsplash & Frosted Wall Art)
# ---------------------------------------------------------------------------
def make_packed_image(name, arr_rgba):
    h, w, _ = arr_rgba.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(arr_rgba.astype(np.float32).ravel())
    img.pack()
    return img


def build_mondrian_backsplash_image():
    """Glossy vibrant primary-color rectangular tile backsplash in Wang Hall Graduate Commons (cso_wang_photo_05.jpg)."""
    W, H = 512, 256
    img = np.ones((H, W, 4), dtype=np.float32)
    img[:, :, :3] = (0.90, 0.90, 0.89)  # crisp bright white grout
    palette = [
        (0.82, 0.03, 0.03),  # vibrant crimson red
        (0.02, 0.34, 0.78),  # deep cobalt blue
        (0.32, 0.68, 0.04),  # vivid lime green
        (0.95, 0.68, 0.02),  # rich sunflower gold
        (0.92, 0.28, 0.02),  # vivid burnt orange
        (0.02, 0.54, 0.56),  # deep teal
        (0.96, 0.96, 0.95),  # bright glossy white
    ]
    rng = np.random.default_rng(516)
    xs = [0, 54, 118, 170, 238, 304, 368, 434, 512]
    ys = [0, 52, 108, 162, 210, 256]
    for r in range(len(ys) - 1):
        for c in range(len(xs) - 1):
            col = palette[(r * 3 + c * 2 + int(rng.integers(0, 3))) % len(palette)]
            y0, y1 = ys[r] + 3, ys[r + 1] - 3
            x0, x1 = xs[c] + 3, xs[c + 1] - 3
            img[y0:y1, x0:x1, :3] = col
    return make_packed_image('WANG_Mondrian_Tile_Tex', img)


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

    # 1. Wang Hall Warm Medium-Dark Purdue Brown/Red-Tan Brick (cso_wang_photo_01.jpg & purdue_wang_dedication_2014.jpg!)
    brick = simple_mat('WANG_Brick', (0.24, 0.125, 0.075), rough=0.84)
    nt = brick.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], sep.inputs['Vector'])
    mx = ns.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = UX + VX
    my = ns.new('ShaderNodeMath'); my.operation = 'MULTIPLY'; my.inputs[1].default_value = UY + VY
    lk.new(sep.outputs['X'], mx.inputs[0]); lk.new(sep.outputs['Y'], my.inputs[0])
    auv = ns.new('ShaderNodeMath'); auv.operation = 'ADD'
    lk.new(mx.outputs['Value'], auv.inputs[0]); lk.new(my.outputs['Value'], auv.inputs[1])
    cvec = ns.new('ShaderNodeCombineXYZ')
    lk.new(auv.outputs['Value'], cvec.inputs['X']); lk.new(sep.outputs['Z'], cvec.inputs['Y'])
    btex = ns.new('ShaderNodeTexBrick')
    btex.offset = 0.5; btex.inputs['Scale'].default_value = 2.60
    btex.inputs['Mortar Size'].default_value = 0.025; btex.inputs['Mortar Smooth'].default_value = 0.03
    btex.inputs['Brick Width'].default_value = 0.68; btex.inputs['Row Height'].default_value = 0.25
    btex.inputs['Color1'].default_value = (0.28, 0.145, 0.085, 1.0)  # warm medium-dark Purdue brown/red-tan brick
    btex.inputs['Color2'].default_value = (0.135, 0.068, 0.042, 1.0)  # deep variegated brown-ironspot brick
    btex.inputs['Mortar'].default_value = (0.40, 0.37, 0.32, 1.0)   # soft warm-taupe mortar (zero chalky pink wash!)
    lk.new(cvec.outputs['Vector'], btex.inputs['Vector'])
    lk.new(btex.outputs['Color'], bs.inputs['Base Color'])
    bmp = ns.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.38; bmp.inputs['Distance'].default_value = 0.015
    lk.new(btex.outputs['Fac'], bmp.inputs['Height']); lk.new(bmp.outputs['Normal'], bs.inputs['Normal'])

    # 2. Pale Indiana Limestone (warm cream-buff with fine stone variation + subtle ashlar joints)
    lime = simple_mat('WANG_Limestone', (0.76, 0.72, 0.64), rough=0.76)
    nt = lime.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    noise = ns.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 3.0; noise.inputs['Detail'].default_value = 6.0
    rp = ns.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = 0.25; rp.color_ramp.elements[0].color = (0.70, 0.66, 0.58, 1.0)
    rp.color_ramp.elements[1].position = 0.78; rp.color_ramp.elements[1].color = (0.81, 0.77, 0.69, 1.0)
    lk.new(geom.outputs['Position'], noise.inputs['Vector']); lk.new(noise.outputs['Fac'], rp.inputs['Fac'])
    lk.new(rp.outputs['Color'], bs.inputs['Base Color'])
    bmp = ns.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.09; bmp.inputs['Distance'].default_value = 0.008
    lk.new(noise.outputs['Fac'], bmp.inputs['Height']); lk.new(bmp.outputs['Normal'], bs.inputs['Normal'])

    # 3. Architectural Metals (Champagne Silver Canopy/Crown, Sleek Brushed Horizontal Panel SE Tower, Dark Bronze Mullions)
    simple_mat('WANG_ChampagneMetal', (0.64, 0.62, 0.58), rough=0.30, metal=0.72)
    # Sleek brushed silver-grey horizontal metal composite panels (cso_wang_photo_08.jpg — fine subtle seams, NOT heavy black grid!)
    mtow = simple_mat('WANG_SilverTower', (0.50, 0.52, 0.55), rough=0.28, metal=0.78)
    nt = mtow.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], sep.inputs['Vector'])
    mx = ns.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = UX + VX
    my = ns.new('ShaderNodeMath'); my.operation = 'MULTIPLY'; my.inputs[1].default_value = UY + VY
    lk.new(sep.outputs['X'], mx.inputs[0]); lk.new(sep.outputs['Y'], my.inputs[0])
    auv = ns.new('ShaderNodeMath'); auv.operation = 'ADD'
    lk.new(mx.outputs['Value'], auv.inputs[0]); lk.new(my.outputs['Value'], auv.inputs[1])
    pvec = ns.new('ShaderNodeCombineXYZ')
    lk.new(auv.outputs['Value'], pvec.inputs['X']); lk.new(sep.outputs['Z'], pvec.inputs['Y'])
    ptex = ns.new('ShaderNodeTexBrick'); ptex.offset = 0.0; ptex.inputs['Scale'].default_value = 0.90
    ptex.inputs['Brick Width'].default_value = 3.40; ptex.inputs['Row Height'].default_value = 0.68
    ptex.inputs['Mortar Size'].default_value = 0.008; ptex.inputs['Mortar Smooth'].default_value = 0.12
    ptex.inputs['Color1'].default_value = (0.52, 0.54, 0.57, 1.0)
    ptex.inputs['Color2'].default_value = (0.48, 0.50, 0.53, 1.0)
    ptex.inputs['Mortar'].default_value = (0.34, 0.36, 0.39, 1.0)
    lk.new(pvec.outputs['Vector'], ptex.inputs['Vector'])
    lk.new(ptex.outputs['Color'], bs.inputs['Base Color'])
    pbmp = ns.new('ShaderNodeBump'); pbmp.inputs['Strength'].default_value = 0.08; pbmp.inputs['Distance'].default_value = 0.006
    lk.new(ptex.outputs['Fac'], pbmp.inputs['Height']); lk.new(pbmp.outputs['Normal'], bs.inputs['Normal'])

    simple_mat('WANG_DarkBronze', (0.06, 0.06, 0.065), rough=0.34, metal=0.68)
    simple_mat('WANG_SpandrelDark', (0.05, 0.075, 0.09), rough=0.18, metal=0.25, coat=0.7)
    simple_mat('WANG_RadomeWhite', (0.93, 0.94, 0.95), rough=0.35, coat=0.35)
    simple_mat('WANG_WhiteRoof', (0.78, 0.79, 0.78), rough=0.84)
    simple_mat('WANG_Concrete', (0.58, 0.57, 0.54), rough=0.78)

    # 4. Transparent Blue-Green Architectural Exterior Glazing (crystal-clear interior visibility + sky reflection!)
    glass = bpy.data.materials.new('WANG_Glass')
    glass.use_nodes = True
    nt = glass.node_tree; ns = nt.nodes; lk = nt.links
    for n in list(ns):
        if n.type != 'OUTPUT_MATERIAL':
            ns.remove(n)
    out = ns['Material Output']
    tr = ns.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.64, 0.78, 0.82, 1.0)
    gl = ns.new('ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value = (0.72, 0.86, 0.94, 1.0); gl.inputs['Roughness'].default_value = 0.04
    fr = ns.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.52
    mfac = ns.new('ShaderNodeMath'); mfac.operation = 'MULTIPLY'; mfac.inputs[1].default_value = 0.42
    lk.new(fr.outputs['Fac'], mfac.inputs[0])
    mix = ns.new('ShaderNodeMixShader')
    lk.new(mfac.outputs['Value'], mix.inputs['Fac']); lk.new(tr.outputs['BSDF'], mix.inputs[1]); lk.new(gl.outputs['BSDF'], mix.inputs[2])
    lp = ns.new('ShaderNodeLightPath')
    mix2 = ns.new('ShaderNodeMixShader')
    tr_sh = ns.new('ShaderNodeBsdfTransparent'); tr_sh.inputs['Color'].default_value = (0.92, 0.96, 0.98, 1.0)
    lk.new(lp.outputs['Is Shadow Ray'], mix2.inputs['Fac']); lk.new(mix.outputs['Shader'], mix2.inputs[1]); lk.new(tr_sh.outputs['BSDF'], mix2.inputs[2])
    lk.new(mix2.outputs['Shader'], out.inputs['Surface'])
    glass.diffuse_color = (0.14, 0.28, 0.34, 0.40)
    M['WANG_Glass'] = glass

    # 5. Crystal-Clear Interior Partition & Balustrade Glass (ZERO milky fog!)
    iglass = bpy.data.materials.new('WANG_IntGlass')
    iglass.use_nodes = True
    nt = iglass.node_tree; ns = nt.nodes; lk = nt.links
    for n in list(ns):
        if n.type != 'OUTPUT_MATERIAL':
            ns.remove(n)
    out = ns['Material Output']
    tr = ns.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.95, 0.98, 0.99, 1.0)
    gl = ns.new('ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value = (0.92, 0.96, 1.0, 1.0); gl.inputs['Roughness'].default_value = 0.025
    fr = ns.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.45
    mf = ns.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = 0.20
    lk.new(fr.outputs['Fac'], mf.inputs[0])
    mix = ns.new('ShaderNodeMixShader')
    lk.new(mf.outputs['Value'], mix.inputs['Fac']); lk.new(tr.outputs['BSDF'], mix.inputs[1]); lk.new(gl.outputs['BSDF'], mix.inputs[2])
    lp = ns.new('ShaderNodeLightPath')
    mix2 = ns.new('ShaderNodeMixShader')
    lk.new(lp.outputs['Is Shadow Ray'], mix2.inputs['Fac']); lk.new(mix.outputs['Shader'], mix2.inputs[1]); lk.new(tr.outputs['BSDF'], mix2.inputs[2])
    lk.new(mix2.outputs['Shader'], out.inputs['Surface'])
    iglass.diffuse_color = (0.85, 0.95, 0.98, 0.14)
    M['WANG_IntGlass'] = iglass

    # 5b. Frosted Mint-Green Desk Privacy Glass (cso_wang_photo_02.jpg!)
    simple_mat('WANG_FrostedMint', (0.72, 0.85, 0.82), rough=0.35, coat=0.3)

    # 6. Interior Architectural & Signature CSO Finishes
    simple_mat('WANG_WhiteWall', (0.92, 0.92, 0.90), rough=0.72)
    simple_mat('WANG_WarmPlaster', (0.86, 0.83, 0.77), rough=0.74)
    # 2x2 Acoustic Drop Ceiling Grid (cso_wang_photo_02/03/05/07.jpg!)
    ctile = simple_mat('WANG_CeilingTile', (0.93, 0.93, 0.92), rough=0.80)
    nt = ctile.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], sep.inputs['Vector'])
    # Project onto local U and V for orthogonal 0.61m x 0.61m acoustic ceiling tile grid!
    mu1 = ns.new('ShaderNodeMath'); mu1.operation = 'MULTIPLY'; mu1.inputs[1].default_value = UX
    mu2 = ns.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = UY
    lk.new(sep.outputs['X'], mu1.inputs[0]); lk.new(sep.outputs['Y'], mu2.inputs[0])
    uco = ns.new('ShaderNodeMath'); uco.operation = 'ADD'; lk.new(mu1.outputs['Value'], uco.inputs[0]); lk.new(mu2.outputs['Value'], uco.inputs[1])
    mv1 = ns.new('ShaderNodeMath'); mv1.operation = 'MULTIPLY'; mv1.inputs[1].default_value = VX
    mv2 = ns.new('ShaderNodeMath'); mv2.operation = 'MULTIPLY'; mv2.inputs[1].default_value = VY
    lk.new(sep.outputs['X'], mv1.inputs[0]); lk.new(sep.outputs['Y'], mv2.inputs[0])
    vco = ns.new('ShaderNodeMath'); vco.operation = 'ADD'; lk.new(mv1.outputs['Value'], vco.inputs[0]); lk.new(mv2.outputs['Value'], vco.inputs[1])
    tvec = ns.new('ShaderNodeCombineXYZ'); lk.new(uco.outputs['Value'], tvec.inputs['X']); lk.new(vco.outputs['Value'], tvec.inputs['Y'])
    gt = ns.new('ShaderNodeTexBrick'); gt.offset = 0.0; gt.inputs['Scale'].default_value = 1.64
    gt.inputs['Brick Width'].default_value = 1.0; gt.inputs['Row Height'].default_value = 1.0
    gt.inputs['Mortar Size'].default_value = 0.025; gt.inputs['Mortar Smooth'].default_value = 0.02
    gt.inputs['Color1'].default_value = (0.94, 0.94, 0.93, 1.0)
    gt.inputs['Color2'].default_value = (0.91, 0.91, 0.90, 1.0)
    gt.inputs['Mortar'].default_value = (0.68, 0.69, 0.70, 1.0)
    lk.new(tvec.outputs['Vector'], gt.inputs['Vector']); lk.new(gt.outputs['Color'], bs.inputs['Base Color'])

    # Crisp Linear Striated Dark-Charcoal/Taupe Architectural Carpet Tile (cso_wang_photo_02/03/05/06/07.jpg!)
    carp = simple_mat('WANG_Carpet', (0.22, 0.21, 0.19), rough=0.92)
    nt = carp.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], sep.inputs['Vector'])
    mu1 = ns.new('ShaderNodeMath'); mu1.operation = 'MULTIPLY'; mu1.inputs[1].default_value = UX
    mu2 = ns.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = UY
    lk.new(sep.outputs['X'], mu1.inputs[0]); lk.new(sep.outputs['Y'], mu2.inputs[0])
    uco = ns.new('ShaderNodeMath'); uco.operation = 'ADD'; lk.new(mu1.outputs['Value'], uco.inputs[0]); lk.new(mu2.outputs['Value'], uco.inputs[1])
    mv1 = ns.new('ShaderNodeMath'); mv1.operation = 'MULTIPLY'; mv1.inputs[1].default_value = VX
    mv2 = ns.new('ShaderNodeMath'); mv2.operation = 'MULTIPLY'; mv2.inputs[1].default_value = VY
    lk.new(sep.outputs['X'], mv1.inputs[0]); lk.new(sep.outputs['Y'], mv2.inputs[0])
    vco = ns.new('ShaderNodeMath'); vco.operation = 'ADD'; lk.new(mv1.outputs['Value'], vco.inputs[0]); lk.new(mv2.outputs['Value'], vco.inputs[1])
    # Stretch along U & fine cross-striation + 0.60m carpet tile seam grid!
    us = ns.new('ShaderNodeMath'); us.operation = 'MULTIPLY'; us.inputs[1].default_value = 12.0; lk.new(uco.outputs['Value'], us.inputs[0])
    vs = ns.new('ShaderNodeMath'); vs.operation = 'MULTIPLY'; vs.inputs[1].default_value = 1.6; lk.new(vco.outputs['Value'], vs.inputs[0])
    svec = ns.new('ShaderNodeCombineXYZ'); lk.new(us.outputs['Value'], svec.inputs['X']); lk.new(vs.outputs['Value'], svec.inputs['Y'])
    cn = ns.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 3.2; cn.inputs['Detail'].default_value = 10.0; cn.inputs['Roughness'].default_value = 0.72
    lk.new(svec.outputs['Vector'], cn.inputs['Vector'])
    tvec = ns.new('ShaderNodeCombineXYZ'); lk.new(uco.outputs['Value'], tvec.inputs['X']); lk.new(vco.outputs['Value'], tvec.inputs['Y'])
    ctex = ns.new('ShaderNodeTexBrick'); ctex.offset = 0.0; ctex.inputs['Scale'].default_value = 1.67
    ctex.inputs['Brick Width'].default_value = 1.0; ctex.inputs['Row Height'].default_value = 1.0
    ctex.inputs['Mortar Size'].default_value = 0.014; ctex.inputs['Mortar Smooth'].default_value = 0.08
    ctex.inputs['Color1'].default_value = (0.25, 0.24, 0.22, 1.0)
    ctex.inputs['Color2'].default_value = (0.19, 0.18, 0.17, 1.0)
    ctex.inputs['Mortar'].default_value = (0.12, 0.115, 0.11, 1.0)
    lk.new(tvec.outputs['Vector'], ctex.inputs['Vector'])
    crp = ns.new('ShaderNodeValToRGB')
    crp.color_ramp.elements[0].position = 0.28; crp.color_ramp.elements[0].color = (0.11, 0.105, 0.098, 1.0)
    crp.color_ramp.elements[1].position = 0.74; crp.color_ramp.elements[1].color = (0.34, 0.32, 0.29, 1.0)
    lk.new(cn.outputs['Fac'], crp.inputs['Fac'])
    cmix = ns.new('ShaderNodeMix'); cmix.data_type = 'RGBA'; cmix.blend_type = 'MULTIPLY'; cmix.inputs['Factor'].default_value = 0.55
    lk.new(crp.outputs['Color'], cmix.inputs[6]); lk.new(ctex.outputs['Color'], cmix.inputs[7])
    lk.new(cmix.outputs[2], bs.inputs['Base Color'])
    cbmp = ns.new('ShaderNodeBump'); cbmp.inputs['Strength'].default_value = 0.14; cbmp.inputs['Distance'].default_value = 0.005
    lk.new(cn.outputs['Fac'], cbmp.inputs['Height']); lk.new(cbmp.outputs['Normal'], bs.inputs['Normal'])

    # Speckled Granite Countertop (cso_wang_photo_05.jpg!)
    gran = simple_mat('WANG_Granite', (0.65, 0.62, 0.56), rough=0.18, coat=0.7)
    nt = gran.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    gn = ns.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 18.0; gn.inputs['Detail'].default_value = 10.0
    grp = ns.new('ShaderNodeValToRGB')
    grp.color_ramp.elements[0].position = 0.35; grp.color_ramp.elements[0].color = (0.24, 0.22, 0.19, 1.0)
    grp.color_ramp.elements[1].position = 0.68; grp.color_ramp.elements[1].color = (0.82, 0.79, 0.73, 1.0)
    lk.new(geom.outputs['Position'], gn.inputs['Vector']); lk.new(gn.outputs['Fac'], grp.inputs['Fac'])
    lk.new(grp.outputs['Color'], bs.inputs['Base Color'])

    # Glossy Vibrant Mondrian Mosaic Backsplash Material (packed PNG!)
    mond = simple_mat('WANG_MondrianTile', (0.8, 0.4, 0.2), rough=0.08, coat=0.92)
    nt = mond.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    tex = ns.new('ShaderNodeTexImage'); tex.image = build_mondrian_backsplash_image()
    lk.new(tex.outputs['Color'], bs.inputs['Base Color'])

    # Procedural Vertical Oak Wood-Grain Shader (cso_wang_photo_06.jpg Prof Ed plaque & doors!)
    ograin = simple_mat('WANG_OakGrain', (0.48, 0.28, 0.11), rough=0.34, coat=0.25)
    nt = ograin.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], sep.inputs['Vector'])
    gx = ns.new('ShaderNodeMath'); gx.operation = 'MULTIPLY'; gx.inputs[1].default_value = 9.0; lk.new(sep.outputs['X'], gx.inputs[0])
    gy = ns.new('ShaderNodeMath'); gy.operation = 'MULTIPLY'; gy.inputs[1].default_value = 9.0; lk.new(sep.outputs['Y'], gy.inputs[0])
    gz = ns.new('ShaderNodeMath'); gz.operation = 'MULTIPLY'; gz.inputs[1].default_value = 1.4; lk.new(sep.outputs['Z'], gz.inputs[0])
    gvec = ns.new('ShaderNodeCombineXYZ'); lk.new(gx.outputs['Value'], gvec.inputs['X']); lk.new(gy.outputs['Value'], gvec.inputs['Y']); lk.new(gz.outputs['Value'], gvec.inputs['Z'])
    wn = ns.new('ShaderNodeTexWave'); wn.wave_type = 'RINGS'; wn.inputs['Scale'].default_value = 2.6; wn.inputs['Distortion'].default_value = 5.5; wn.inputs['Detail'].default_value = 5.0
    lk.new(gvec.outputs['Vector'], wn.inputs['Vector'])
    wrp = ns.new('ShaderNodeValToRGB')
    wrp.color_ramp.elements[0].position = 0.18; wrp.color_ramp.elements[0].color = (0.28, 0.15, 0.055, 1.0)
    wrp.color_ramp.elements[1].position = 0.82; wrp.color_ramp.elements[1].color = (0.58, 0.36, 0.15, 1.0)
    lk.new(wn.outputs['Fac'], wrp.inputs['Fac']); lk.new(wrp.outputs['Color'], bs.inputs['Base Color'])
    wbmp = ns.new('ShaderNodeBump'); wbmp.inputs['Strength'].default_value = 0.12; wbmp.inputs['Distance'].default_value = 0.005
    lk.new(wn.outputs['Fac'], wbmp.inputs['Height']); lk.new(wbmp.outputs['Normal'], bs.inputs['Normal'])

    simple_mat('WANG_Terrazzo', (0.84, 0.82, 0.77), rough=0.22, coat=0.45)
    simple_mat('WANG_BeigeTile', (0.76, 0.72, 0.65), rough=0.28, coat=0.40)
    simple_mat('WANG_LabFloor', (0.56, 0.57, 0.56), rough=0.42, coat=0.20)
    simple_mat('WANG_Oak', (0.58, 0.37, 0.17), rough=0.38)
    simple_mat('WANG_Walnut', (0.26, 0.15, 0.08), rough=0.42)
    simple_mat('WANG_Pegboard', (0.44, 0.31, 0.18), rough=0.72)
    simple_mat('WANG_SilverAlum', (0.72, 0.74, 0.76), rough=0.28, metal=0.82)
    simple_mat('WANG_Stainless', (0.78, 0.80, 0.82), rough=0.20, metal=0.92)
    simple_mat('WANG_CharcoalSteel', (0.14, 0.15, 0.16), rough=0.42, metal=0.55)
    simple_mat('WANG_EpoxyBlack', (0.07, 0.075, 0.08), rough=0.26, coat=0.35)
    simple_mat('WANG_WhiteDesk', (0.93, 0.93, 0.92), rough=0.32)
    simple_mat('WANG_PureWhite', (0.98, 0.98, 0.97), rough=0.22, coat=0.20)
    # CSO Signature Accent Colors!
    simple_mat('WANG_RedSoffit', (0.56, 0.042, 0.030), rough=0.44)        # rich crimson red soffit (cso_wang_photo_05.jpg!) & cubby red
    simple_mat('WANG_BurntOrange', (0.76, 0.24, 0.03), rough=0.55)        # burnt-orange wall behind kitchenette fridge (cso_wang_photo_05.jpg!)
    simple_mat('WANG_LimeWall', (0.36, 0.49, 0.11), rough=0.66)           # cso_wang_photo_04 IDEAS makerspace lime wall
    simple_mat('WANG_OrangeAccent', (0.88, 0.27, 0.03), rough=0.40)       # cso_wang_photo_03 orange stools & photo_04 cord reels
    simple_mat('WANG_RoyalBlue', (0.07, 0.16, 0.56), rough=0.68)          # cso_wang_photo_02 royal-blue ergonomic chairs & power pad
    simple_mat('WANG_Chartreuse', (0.62, 0.66, 0.14), rough=0.80)         # cso_wang_photo_02 chartreuse window armchairs
    simple_mat('WANG_DeepNavy', (0.04, 0.065, 0.19), rough=0.58)          # cso_wang_photo_06 Prof Ed navy feature wall
    simple_mat('WANG_PurdueGold', (0.74, 0.58, 0.22), rough=0.32, metal=0.65)
    simple_mat('WANG_RF_Foam', (0.10, 0.11, 0.14), rough=0.95)            # L3 Anechoic Chamber RF absorber wedges
    simple_mat('WANG_BlackMesh', (0.08, 0.08, 0.09), rough=0.62)
    simple_mat('WANG_Whiteboard', (0.95, 0.96, 0.97), rough=0.14, coat=0.6)
    simple_mat('WANG_MonitorScreen', (0.12, 0.22, 0.34), rough=0.16, emit=(0.20, 0.36, 0.56), emit_str=1.1)
    simple_mat('WANG_TrofferLED', (1.0, 0.98, 0.94), rough=0.15, emit=(1.0, 0.98, 0.94), emit_str=8.0)
    simple_mat('WANG_ExitGreen', (0.10, 0.96, 0.32), rough=0.2, emit=(0.12, 1.0, 0.36), emit_str=4.5)
    simple_mat('WANG_SkylightGlow', (0.92, 0.96, 1.0), rough=0.15, emit=(0.90, 0.95, 1.0), emit_str=2.2)
    return M


# ---------------------------------------------------------------------------
# Strict Outward-Winding MeshBucket & Architectural Geometry Builder
# ---------------------------------------------------------------------------
class MeshBucket:
    def __init__(self, obj_name, mat):
        self.obj_name = obj_name
        self.mat = mat
        self.verts = []
        self.faces = []
        self.uvs = []
        self.smooth_flags = []

    def add_quad(self, p0, p1, p2, p3, uv=None, smooth=False):
        o = len(self.verts)
        self.verts.extend([p0, p1, p2, p3])
        self.faces.append((o, o + 1, o + 2, o + 3))
        self.uvs.append(uv)
        self.smooth_flags.append(smooth)

    def add_poly(self, pts, smooth=False):
        if len(pts) < 3:
            return
        o = len(self.verts)
        self.verts.extend(pts)
        self.faces.append(tuple(range(o, o + len(pts))))
        self.uvs.append(None)
        self.smooth_flags.append(smooth)

    def add_box_uvz(self, u0, u1, v0, v1, z0, z1, top_uv=False, front_uv=None):
        if abs(u1 - u0) < 1e-5 or abs(v1 - v0) < 1e-5 or abs(z1 - z0) < 1e-5:
            return
        u0, u1 = min(u0, u1), max(u0, u1)
        v0, v1 = min(v0, v1), max(v0, v1)
        z0, z1 = min(z0, z1), max(z0, z1)
        c = [
            uvz_to_local(u0, v0, z0), uvz_to_local(u1, v0, z0),
            uvz_to_local(u1, v1, z0), uvz_to_local(u0, v1, z0),
            uvz_to_local(u0, v0, z1), uvz_to_local(u1, v0, z1),
            uvz_to_local(u1, v1, z1), uvz_to_local(u0, v1, z1),
        ]
        # det(U, V) = UX*VY - UY*VX = +1.0 -> exact right-handed outward CCW winding!
        self.add_quad(c[0], c[3], c[2], c[1])  # -Z
        self.add_quad(c[4], c[5], c[6], c[7], uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if top_uv else None)  # +Z
        self.add_quad(c[0], c[1], c[5], c[4], uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if front_uv == '-V' else None)  # -V
        self.add_quad(c[2], c[3], c[7], c[6], uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if front_uv == '+V' else None)  # +V
        self.add_quad(c[3], c[0], c[4], c[7], uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if front_uv == '-U' else None)  # -U
        self.add_quad(c[1], c[2], c[6], c[5], uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if front_uv == '+U' else None)  # +U

    def add_rot_box_uvz(self, cu, cv, cz, du, dv, dz, yaw_deg=0.0):
        a = math.radians(yaw_deg)
        ca, sa = math.cos(a), math.sin(a)
        hu, hv, hz = du / 2.0, dv / 2.0, dz / 2.0
        local = [(-hu, -hv, -hz), (hu, -hv, -hz), (hu, hv, -hz), (-hu, hv, -hz),
                 (-hu, -hv, hz), (hu, -hv, hz), (hu, hv, hz), (-hu, hv, hz)]
        c = [uvz_to_local(cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, cz + lz) for lu, lv, lz in local]
        self.add_quad(c[0], c[3], c[2], c[1])
        self.add_quad(c[4], c[5], c[6], c[7])
        self.add_quad(c[0], c[1], c[5], c[4])
        self.add_quad(c[2], c[3], c[7], c[6])
        self.add_quad(c[3], c[0], c[4], c[7])
        self.add_quad(c[1], c[2], c[6], c[5])

    def add_cyl_uvz(self, cu, cv, z0, z1, r, segs=16, smooth=True):
        bot = [uvz_to_local(cu + r * math.cos(2 * math.pi * i / segs),
                            cv + r * math.sin(2 * math.pi * i / segs), z0) for i in range(segs)]
        top = [uvz_to_local(cu + r * math.cos(2 * math.pi * i / segs),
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
        if any(u is not None for u in self.uvs):
            uv_layer = me.uv_layers.new(name='UVMap')
            for fi, poly in enumerate(me.polygons):
                fuv = self.uvs[fi]
                if fuv and len(fuv) == len(poly.loop_indices):
                    for li, uv in zip(poly.loop_indices, fuv):
                        uv_layer.data[li].uv = uv
        if any(self.smooth_flags):
            # Weld vertices ONLY on pure smooth curved solids (radome sphere, barrel vault) so smooth normals interpolate seamlessly!
            if all(self.smooth_flags):
                import bmesh
                bm = bmesh.new()
                bm.from_mesh(me)
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
                for f in bm.faces:
                    f.smooth = True
                bm.to_mesh(me)
                bm.free()
            else:
                for fi, poly in enumerate(me.polygons):
                    if fi < len(self.smooth_flags) and self.smooth_flags[fi]:
                        poly.use_smooth = True
        # Strict outward CCW winding preserved directly — NEVER recalc_face_normals on unshared quads!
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
            self.buckets[key] = MeshBucket(f'WANG_{group}_{mat_name.replace("WANG_", "")}', self.mats[mat_name])
        return self.buckets[key]

    def box(self, group, mat_name, u0, u1, v0, v1, z0, z1, top_uv=False, front_uv=None):
        self.get(group, mat_name).add_box_uvz(u0, u1, v0, v1, z0, z1, top_uv=top_uv, front_uv=front_uv)

    def rbox(self, group, mat_name, cu, cv, cz, du, dv, dz, yaw_deg=0.0):
        self.get(group, mat_name).add_rot_box_uvz(cu, cv, cz, du, dv, dz, yaw_deg)

    def cyl(self, group, mat_name, cu, cv, z0, z1, r, segs=16, smooth=True):
        self.get(group, mat_name).add_cyl_uvz(cu, cv, z0, z1, r, segs, smooth=smooth)

    def rod(self, group, mat_name, p0_uvz, p1_uvz, r0, r1=None, segs=10):
        """Arbitrary-axis tapered cylinder (slender splayed legs, stair handrails, footrings, cord reels)."""
        if r1 is None:
            r1 = r0
        w0 = Vector(uvz_to_local(*p0_uvz))
        w1 = Vector(uvz_to_local(*p1_uvz))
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

    def sphere(self, group, mat_name, cu, cv, cz, r, segs=24, rings=16):
        """Smooth geodesic sphere (Purdue XTRRA rooftop weather radar dome!)."""
        b = self.get(group, mat_name)
        lats = []
        for ri in range(1, rings):
            phi = -math.pi / 2.0 + math.pi * (ri / rings)
            cp, sp = math.cos(phi), math.sin(phi)
            ring = [uvz_to_local(cu + r * cp * math.cos(2 * math.pi * s / segs),
                                 cv + r * cp * math.sin(2 * math.pi * s / segs),
                                 cz + r * sp) for s in range(segs)]
            lats.append(ring)
        bot = uvz_to_local(cu, cv, cz - r)
        top = uvz_to_local(cu, cv, cz + r)
        for s in range(segs):
            sn = (s + 1) % segs
            b.add_poly([bot, lats[0][sn], lats[0][s]], smooth=True)
            b.add_poly([lats[-1][s], lats[-1][sn], top], smooth=True)
        for ri in range(len(lats) - 1):
            for s in range(segs):
                sn = (s + 1) % segs
                b.add_quad(lats[ri][s], lats[ri][sn], lats[ri + 1][sn], lats[ri + 1][s], smooth=True)

    def barrel_vault(self, group, mat_name, u0, u1, v0, v1, z_base, z_apex, segs=20, thick=0.22):
        """Curved silver-aluminum barrel vault crown spanning V0..V1 across U0..U1 (Wang Hall Atrium!)."""
        b = self.get(group, mat_name)
        um = 0.5 * (u0 + u1)
        hu = 0.5 * (u1 - u0)
        h = z_apex - z_base
        us = np.linspace(u0, u1, segs + 1)
        zs_out = [z_base + h * math.cos(math.pi * 0.5 * (u - um) / hu) for u in us]
        zs_in = [z - thick for z in zs_out]
        for i in range(segs):
            # Top curved roof skin (+Z outward)
            p0 = uvz_to_local(us[i], v0, zs_out[i]); p1 = uvz_to_local(us[i + 1], v0, zs_out[i + 1])
            p2 = uvz_to_local(us[i + 1], v1, zs_out[i + 1]); p3 = uvz_to_local(us[i], v1, zs_out[i])
            b.add_quad(p0, p1, p2, p3, smooth=True)
            # Underside ceiling vault skin (-Z inward)
            q0 = uvz_to_local(us[i], v0, zs_in[i]); q1 = uvz_to_local(us[i + 1], v0, zs_in[i + 1])
            q2 = uvz_to_local(us[i + 1], v1, zs_in[i + 1]); q3 = uvz_to_local(us[i], v1, zs_in[i])
            b.add_quad(q3, q2, q1, q0, smooth=True)
            # SW (-V) arched lunette gable panel (z_base -> zs_out)
            a0 = uvz_to_local(us[i], v0, z_base); a1 = uvz_to_local(us[i + 1], v0, z_base)
            b.add_quad(a0, a1, p1, p0)
            # NE (+V) arched lunette gable panel
            c0 = uvz_to_local(us[i], v1, z_base); c1 = uvz_to_local(us[i + 1], v1, z_base)
            b.add_quad(c1, c0, p3, p2)

    def sloped_u(self, group, mat_name, u0, u1, v0, v1, z0_lo, z0_hi, z1_lo, z1_hi):
        c = [
            uvz_to_local(u0, v0, z0_lo), uvz_to_local(u1, v0, z1_lo),
            uvz_to_local(u1, v1, z1_lo), uvz_to_local(u0, v1, z0_lo),
            uvz_to_local(u0, v0, z0_hi), uvz_to_local(u1, v0, z1_hi),
            uvz_to_local(u1, v1, z1_hi), uvz_to_local(u0, v1, z0_hi),
        ]
        b = self.get(group, mat_name)
        b.add_quad(c[0], c[3], c[2], c[1])
        b.add_quad(c[4], c[5], c[6], c[7])
        b.add_quad(c[0], c[1], c[5], c[4])
        b.add_quad(c[2], c[3], c[7], c[6])
        b.add_quad(c[3], c[0], c[4], c[7])
        b.add_quad(c[1], c[2], c[6], c[5])

    def sloped_v(self, group, mat_name, u0, u1, v0, v1, z0_lo, z0_hi, z1_lo, z1_hi):
        c = [
            uvz_to_local(u0, v0, z0_lo), uvz_to_local(u1, v0, z0_lo),
            uvz_to_local(u1, v1, z1_lo), uvz_to_local(u0, v1, z1_lo),
            uvz_to_local(u0, v0, z0_hi), uvz_to_local(u1, v0, z0_hi),
            uvz_to_local(u1, v1, z1_hi), uvz_to_local(u0, v1, z1_hi),
        ]
        b = self.get(group, mat_name)
        b.add_quad(c[0], c[3], c[2], c[1])
        b.add_quad(c[4], c[5], c[6], c[7])
        b.add_quad(c[0], c[1], c[5], c[4])
        b.add_quad(c[2], c[3], c[7], c[6])
        b.add_quad(c[3], c[0], c[4], c[7])
        b.add_quad(c[1], c[2], c[6], c[5])

    def add_3d_text(self, name, body, u, v, z, facing, size, extrude, mat_name):
        """Crisp true 3D extruded architectural lettering converted to static mesh (0 font dependencies!)."""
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
        ob.location = uvz_to_local(u, v, z)
        if facing == '-V':
            ob.rotation_euler = (math.pi / 2.0, 0.0, ANG_U)
        elif facing == '+V':
            ob.rotation_euler = (math.pi / 2.0, 0.0, ANG_U + math.pi)
        elif facing == '-U':
            ob.rotation_euler = (math.pi / 2.0, 0.0, ANG_U - math.pi / 2.0)
        elif facing == '+U':
            ob.rotation_euler = (math.pi / 2.0, 0.0, ANG_U + math.pi / 2.0)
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
# True Punched Masonry Wall + Signature Wang Hall Bay Builders
# ---------------------------------------------------------------------------
def add_punched_wall(B, axis, fixed_coord, s0, s1, z0, z1, thickness, outward_sign,
                     openings, group='ExtWall', mat='WANG_Brick', interior_white=True):
    """Build true 3D punched wall with 14mm cavity to interior white drywall & 4-sided white interior window reveals."""
    c_brick_in = fixed_coord - outward_sign * (thickness - 0.068)
    c_dry_out = fixed_coord - outward_sign * (thickness - 0.052)
    c_dry_in = fixed_coord - outward_sign * thickness
    c_min, c_max = min(fixed_coord, c_brick_in), max(fixed_coord, c_brick_in)
    ci_min, ci_max = min(c_dry_out, c_dry_in), max(c_dry_out, c_dry_in)

    def emit(sa, sb, za, zb):
        if sb - sa < 0.01 or zb - za < 0.01:
            return
        za_dw = max(za + 0.010, Z_L1 + 0.010)
        zb_dw = min(zb - 0.010, Z_CEIL_L4 - 0.010)
        if axis == 'V':
            B.box(group, mat, c_min, c_max, sa, sb, za, zb)
            if interior_white and zb_dw - za_dw > 0.015:
                B.box('IntWall', 'WANG_WhiteWall', ci_min, ci_max, sa + 0.012, sb - 0.012, za_dw, zb_dw)
        else:
            B.box(group, mat, sa, sb, c_min, c_max, za, zb)
            if interior_white and zb_dw - za_dw > 0.015:
                B.box('IntWall', 'WANG_WhiteWall', sa + 0.012, sb - 0.012, ci_min, ci_max, za_dw, zb_dw)

    zs = {round(z0, 4), round(z1, 4)}
    valid_ops = []
    for oa, ob, za, zb in openings:
        oa2, ob2 = max(s0, min(oa, ob)), min(s1, max(oa, ob))
        za2, zb2 = max(z0, min(za, zb)), min(z1, max(za, zb))
        if ob2 - oa2 > 0.02 and zb2 - za2 > 0.02:
            valid_ops.append((oa2, ob2, za2, zb2))
            zs.add(round(za2, 4))
            zs.add(round(zb2, 4))
            if interior_white and zb2 <= Z_CEIL_L4 + 0.10:
                r_out = fixed_coord - outward_sign * 0.225
                r_in = c_dry_in + outward_sign * 0.008
                r0, r1 = min(r_out, r_in), max(r_out, r_in)
                rt = 0.024
                z_lo_r = max(za2 + 0.009, Z_L1 + 0.009)
                z_hi_r = zb2 - 0.009
                if axis == 'V':
                    B.box('IntWall', 'WANG_WhiteWall', r0, r1, oa2 + 0.009, oa2 + rt, z_lo_r, z_hi_r)
                    B.box('IntWall', 'WANG_WhiteWall', r0, r1, ob2 - rt, ob2 - 0.009, z_lo_r, z_hi_r)
                    B.box('IntWall', 'WANG_WhiteWall', r0, r1, oa2 + rt + 0.002, ob2 - rt - 0.002, z_hi_r - 0.018, z_hi_r)
                    if za2 > 0.30:
                        B.box('IntWall', 'WANG_WhiteWall', r0, r1, oa2 + rt + 0.002, ob2 - rt - 0.002, z_lo_r, z_lo_r + 0.018)
                else:
                    B.box('IntWall', 'WANG_WhiteWall', oa2 + 0.009, oa2 + rt, r0, r1, z_lo_r, z_hi_r)
                    B.box('IntWall', 'WANG_WhiteWall', ob2 - rt, ob2 - 0.009, r0, r1, z_lo_r, z_hi_r)
                    B.box('IntWall', 'WANG_WhiteWall', oa2 + rt + 0.002, ob2 - rt - 0.002, r0, r1, z_hi_r - 0.018, z_hi_r)
                    if za2 > 0.30:
                        B.box('IntWall', 'WANG_WhiteWall', oa2 + rt + 0.002, ob2 - rt - 0.002, r0, r1, z_lo_r, z_lo_r + 0.018)
    z_sorted = sorted(zs)
    for zi in range(len(z_sorted) - 1):
        za, zb = z_sorted[zi], z_sorted[zi + 1]
        zmid = 0.5 * (za + zb)
        spans = sorted((oa, ob) for oa, ob, oza, ozb in valid_ops if oza < zmid < ozb)
        cur = s0
        for oa, ob in spans:
            if oa > cur + 0.005:
                emit(cur, oa, za, zb)
            cur = max(cur, ob)
        if s1 > cur + 0.005:
            emit(cur, s1, za, zb)


def add_wang_bay_windows(B, axis, outer_coord, outward_sign, sa, sb, ops_list,
                         include_l1_storefront=True, l1_recess=0.65):
    """Build ONE signature Wang Hall 4-story architectural bay (cso_wang_photo_01.jpg & purdue_wang_dedication_2014.jpg!):
    - L1 (0.0..4.20): Pale limestone piers framing recessed dark storefront glazing + champagne-silver horizontal fascia beam
    - L2+L3 (5.20..11.15): Iconic DOUBLE-HEIGHT 2-story window split by prominent pale limestone center mullion + L3 floor spandrel
    - L4 (12.60..14.85): Paired horizontal window split by pale limestone center mullion + limestone sill & head
    """
    sm = 0.5 * (sa + sb)
    c_fr = outer_coord - outward_sign * 0.16
    c_gl = outer_coord - outward_sign * 0.18
    f0, f1 = c_fr - 0.05, c_fr + 0.05
    g0, g1 = c_gl - 0.005, c_gl + 0.005

    def box_s(group, mat, s_lo, s_hi, z_lo, z_hi, c_lo, c_hi):
        if axis == 'V':
            B.box(group, mat, min(c_lo, c_hi), max(c_lo, c_hi), s_lo, s_hi, z_lo, z_hi)
        else:
            B.box(group, mat, s_lo, s_hi, min(c_lo, c_hi), max(c_lo, c_hi), z_lo, z_hi)

    # --- LEVEL 1: Recessed Storefront Arcade + Champagne-Silver Fascia Beam (strictly disjoint >=12mm!) ---
    if include_l1_storefront:
        ops_list.append((sa, sb, 0.0, 4.18))
        c_sf = outer_coord - outward_sign * l1_recess
        # Recessed champagne-silver horizontal canopy/transom fascia beam cleanly clear of dark mullions!
        box_s('ExtTrim', 'WANG_ChampagneMetal', sa + 0.025, sb - 0.025, 3.38, 3.92,
              outer_coord - outward_sign * 0.08, outer_coord - outward_sign * (l1_recess - 0.068))
        # Dark storefront mullions + clear glazing + side cheek walls
        for mx in np.linspace(sa + 0.07, sb - 0.07, 5):
            box_s('ExtTrim', 'WANG_DarkBronze', mx - 0.032, mx + 0.032, 0.02, 4.14, c_sf - 0.048, c_sf + 0.048)
        box_s('ExtTrim', 'WANG_DarkBronze', sa + 0.07, sb - 0.07, 2.52, 2.60, c_sf - 0.040, c_sf + 0.040)
        box_s('ExtTrim', 'WANG_Glass', sa + 0.085, sb - 0.085, 0.08, 3.36, c_sf - 0.005, c_sf + 0.005)
        box_s('ExtTrim', 'WANG_Glass', sa + 0.085, sb - 0.085, 3.94, 4.12, c_sf - 0.005, c_sf + 0.005)
        # Limestone side cheek reveals into recessed storefront (disjoint from mullions & brick!)
        box_s('ExtTrim', 'WANG_Limestone', sa - 0.015, sa + 0.045, 0.005, 4.162, outer_coord - outward_sign * 0.02, c_sf + outward_sign * 0.065)
        box_s('ExtTrim', 'WANG_Limestone', sb - 0.045, sb + 0.015, 0.005, 4.162, outer_coord - outward_sign * 0.02, c_sf + outward_sign * 0.065)
        # Champagne underside soffit (16mm below brick bottom 4.18 & clear of mullions!)
        box_s('ExtTrim', 'WANG_ChampagneMetal', sa + 0.055, sb - 0.055, 4.08, 4.162, outer_coord - outward_sign * 0.04, c_sf + outward_sign * 0.068)

    # --- LEVELS 2 + 3: Signature Double-Height Combined Window (Z = 5.20 .. 11.15) ---
    za, zb = 5.20, 11.15
    ops_list.append((sa, sb, za, zb))
    # Pale Indiana limestone sill (cleanly 14mm below opening) & lintel (14mm above opening) & prominent center limestone mullion!
    lc0, lc1 = outer_coord - outward_sign * 0.14, outer_coord + outward_sign * 0.055
    box_s('ExtTrim', 'WANG_Limestone', sa - 0.06, sb + 0.06, za - 0.18, za - 0.014, lc0, lc1)
    box_s('ExtTrim', 'WANG_Limestone', sa - 0.06, sb + 0.06, zb + 0.014, zb + 0.28, lc0, lc1)
    box_s('ExtTrim', 'WANG_Limestone', sm - 0.16, sm + 0.16, za + 0.022, zb - 0.022, outer_coord - outward_sign * 0.24, outer_coord - outward_sign * 0.02)
    # Perimeter dark frames & 2x6 muntin grid in each half + L3 floor-slab spandrel strip (Z=8.02..8.42, cleanly behind outer glass!)
    for ha, hb in [(sa + 0.015, sm - 0.175), (sm + 0.175, sb - 0.015)]:
        hm = 0.5 * (ha + hb)
        box_s('ExtTrim', 'WANG_DarkBronze', ha, ha + 0.055, za + 0.016, zb - 0.016, f0, f1)
        box_s('ExtTrim', 'WANG_DarkBronze', hb - 0.055, hb, za + 0.016, zb - 0.016, f0, f1)
        box_s('ExtTrim', 'WANG_DarkBronze', ha + 0.058, hb - 0.058, za + 0.016, za + 0.065, f0, f1)
        box_s('ExtTrim', 'WANG_DarkBronze', ha + 0.058, hb - 0.058, zb - 0.065, zb - 0.016, f0, f1)
        box_s('ExtTrim', 'WANG_DarkBronze', hm - 0.028, hm + 0.028, za + 0.068, zb - 0.068, f0 + 0.005, f1 - 0.005)
        for zm in (6.15, 7.12, 8.05, 8.42, 9.35, 10.25):
            box_s('ExtTrim', 'WANG_DarkBronze', ha + 0.058, hb - 0.058, zm - 0.024, zm + 0.024, f0 + 0.005, f1 - 0.005)
        # Concealed dark reflective spandrel band hiding the Level 3 floor slab thickness cleanly!
        box_s('ExtTrim', 'WANG_SpandrelDark', ha + 0.064, hb - 0.064, 8.05, 8.42,
              outer_coord - outward_sign * 0.24, outer_coord - outward_sign * 0.195)
        # Upper L3 & Lower L2 transparent vision glazing panes (inset 6mm from mullions -> ZERO coplanar overlap!)
        box_s('ExtTrim', 'WANG_Glass', ha + 0.064, hb - 0.064, za + 0.072, 8.018, g0, g1)
        box_s('ExtTrim', 'WANG_Glass', ha + 0.064, hb - 0.064, 8.452, zb - 0.072, g0, g1)

    # --- LEVEL 4: Paired Horizontal Window (Z = 12.60 .. 14.85) ---
    za4, zb4 = 12.60, 14.85
    ops_list.append((sa, sb, za4, zb4))
    box_s('ExtTrim', 'WANG_Limestone', sa - 0.06, sb + 0.06, za4 - 0.18, za4 - 0.014, lc0, lc1)
    box_s('ExtTrim', 'WANG_Limestone', sa - 0.06, sb + 0.06, zb4 + 0.014, zb4 + 0.26, lc0, lc1)
    box_s('ExtTrim', 'WANG_Limestone', sm - 0.16, sm + 0.16, za4 + 0.022, zb4 - 0.022, outer_coord - outward_sign * 0.24, outer_coord - outward_sign * 0.02)
    for ha, hb in [(sa + 0.015, sm - 0.175), (sm + 0.175, sb - 0.015)]:
        hm = 0.5 * (ha + hb)
        box_s('ExtTrim', 'WANG_DarkBronze', ha, ha + 0.055, za4 + 0.016, zb4 - 0.016, f0, f1)
        box_s('ExtTrim', 'WANG_DarkBronze', hb - 0.055, hb, za4 + 0.016, zb4 - 0.016, f0, f1)
        box_s('ExtTrim', 'WANG_DarkBronze', ha + 0.058, hb - 0.058, za4 + 0.016, za4 + 0.065, f0, f1)
        box_s('ExtTrim', 'WANG_DarkBronze', ha + 0.058, hb - 0.058, zb4 - 0.065, zb4 - 0.016, f0, f1)
        box_s('ExtTrim', 'WANG_DarkBronze', hm - 0.028, hm + 0.028, za4 + 0.068, zb4 - 0.068, f0 + 0.005, f1 - 0.005)
        box_s('ExtTrim', 'WANG_DarkBronze', ha + 0.058, hb - 0.058, 13.70, 13.75, f0 + 0.005, f1 - 0.005)
        box_s('ExtTrim', 'WANG_Glass', ha + 0.064, hb - 0.064, za4 + 0.072, zb4 - 0.072, g0, g1)


def add_ashlar_pier(B, axis, outer_coord, outward_sign, pa, pb, z0=0.004, z1=4.22, dark_collar_z=None):
    """Coursed ashlar Indiana limestone ground-floor pier w/ recessed base plinth & 5 crisp horizontal stone joints (cso_wang_photo_01.jpg!)."""
    def pbox(mat, s_lo, s_hi, za, zb, d_in, d_out):
        c0 = outer_coord + outward_sign * d_in
        c1 = outer_coord + outward_sign * d_out
        if axis == 'V':
            B.box('ExtTrim', mat, min(c0, c1), max(c0, c1), s_lo, s_hi, za, zb)
        else:
            B.box('ExtTrim', mat, s_lo, s_hi, min(c0, c1), max(c0, c1), za, zb)

    z_top_stone = dark_collar_z if dark_collar_z is not None else z1
    pbox('WANG_Limestone', pa + 0.012, pb - 0.012, z0, 0.355, 0.008, 0.040)
    n_courses = 5 if dark_collar_z is None else 4
    zs = np.linspace(0.37, z_top_stone, n_courses + 1)
    for i in range(n_courses):
        pbox('WANG_Limestone', pa, pb, zs[i] + 0.008, zs[i + 1] - 0.008, 0.008, 0.058)
        if i < n_courses - 1:
            pbox('WANG_Concrete', pa + 0.012, pb - 0.012, zs[i + 1] - 0.006, zs[i + 1] + 0.006, 0.008, 0.036)
    if dark_collar_z is not None:
        pbox('WANG_DarkBronze', pa + 0.04, pb - 0.04, dark_collar_z + 0.012, z1 - 0.010, 0.008, 0.038)


def add_canopy_column_pier(B, u0, u1, v0, v1, z_top=3.91):
    """Freestanding SW/NE canopy pier: coursed ashlar limestone lower 2/3 + recessed dark-bronze upper collar (purdue_wang_dedication_2014.jpg!)."""
    # Recessed stone base plinth
    B.box('ExtTrim', 'WANG_Limestone', u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, 0.004, 0.34)
    # 4 stacked ashlar stone courses with 14mm horizontal dark reveal joints up to Z=2.92
    zs = np.linspace(0.36, 2.92, 5)
    for i in range(4):
        B.box('ExtTrim', 'WANG_Limestone', u0, u1, v0, v1, zs[i] + 0.008, zs[i + 1] - 0.008)
        if i < 3:
            B.box('ExtTrim', 'WANG_Concrete', u0 + 0.025, u1 - 0.025, v0 + 0.025, v1 - 0.025, zs[i + 1] - 0.006, zs[i + 1] + 0.006)
    # Recessed dark-bronze structural collar tucked cleanly beneath champagne canopy soffit (Z=2.93..3.90)
    B.box('ExtTrim', 'WANG_DarkBronze', u0 + 0.07, u1 - 0.07, v0 + 0.07, v1 - 0.07, 2.93, z_top)


def add_arched_coping_lip(B, u0, u1, v_face, outward_sign, z_base, z_apex, segs=24, proj=0.14, thick=0.11):
    """Curved projecting metallic coping lip + standing-seam vertical lunette ribs on Atrium arched crown (purdue_wang_dedication_2014.jpg!)."""
    um = 0.5 * (u0 + u1)
    hu = 0.5 * (u1 - u0)
    h = z_apex - z_base
    us = np.linspace(u0, u1, segs + 1)
    zs = [z_base + h * math.cos(math.pi * 0.5 * (u - um) / hu) for u in us]
    vf0 = min(v_face, v_face + outward_sign * proj)
    vf1 = max(v_face, v_face + outward_sign * proj)
    b = B.get('ExtTrim', 'WANG_ChampagneMetal')
    for i in range(segs):
        p0 = uvz_to_local(us[i], vf0, zs[i]); p1 = uvz_to_local(us[i + 1], vf0, zs[i + 1])
        p2 = uvz_to_local(us[i + 1], vf1, zs[i + 1]); p3 = uvz_to_local(us[i], vf1, zs[i])
        q0 = uvz_to_local(us[i], vf0, zs[i] + thick); q1 = uvz_to_local(us[i + 1], vf0, zs[i + 1] + thick)
        q2 = uvz_to_local(us[i + 1], vf1, zs[i + 1] + thick); q3 = uvz_to_local(us[i], vf1, zs[i] + thick)
        b.add_quad(q0, q1, q2, q3, smooth=True)
        b.add_quad(p3, p2, p1, p0, smooth=True)
        b.add_quad(p0, p1, q1, q0, smooth=True)
        b.add_quad(p2, p3, q3, q2, smooth=True)
    # 9 Crisp vertical standing-seam ribs across the arched metallic lunette face
    vr0 = min(v_face + outward_sign * 0.008, v_face + outward_sign * 0.065)
    vr1 = max(v_face + outward_sign * 0.008, v_face + outward_sign * 0.065)
    for su in np.linspace(u0 + 1.1, u1 - 1.1, 9):
        za_rib = z_base + h * math.cos(math.pi * 0.5 * (su - um) / hu) - 0.03
        if za_rib > z_base + 0.08:
            B.box('ExtTrim', 'WANG_SilverAlum', su - 0.032, su + 0.032, vr0, vr1, z_base + 0.012, za_rib)


# ---------------------------------------------------------------------------
# Exterior Shell, Atrium Pavilion, Hyphens, SE Metal Tower & XTRRA Radome
# ---------------------------------------------------------------------------
def build_exterior(B):
    V_SW = 2.35
    V_NE = 33.45

    # Exact 6-bay horizontal intervals along NW Wing (U=0.0..40.6) & SE Wing (U=63.1..103.65)
    nw_bays = [(1.65 + i * 6.42, 1.65 + i * 6.42 + 4.95) for i in range(6)]
    se_bays = [(64.85 + i * 6.42, 64.85 + i * 6.42 + 4.95) for i in range(6)]
    nw_end_bays = [(4.10 + i * 7.20, 4.10 + i * 7.20 + 5.65) for i in range(4)]
    se_end_bays = [(4.05, 9.10), (10.35, 15.10)]

    # =========================================================================
    # 1. NW WING EXTERIOR SHELL (U = 0.00 .. 40.60, V = 2.35 .. 33.45)
    # =========================================================================
    sw_nw_ops = []
    for sa, sb in nw_bays:
        add_wang_bay_windows(B, 'U', V_SW, -1, sa, sb, sw_nw_ops)
    add_punched_wall(B, 'U', V_SW, 0.0, 40.60, 0.0, Z_PARAPET - 0.55, WALL_T, -1, sw_nw_ops)
    pier_u = [(0.0, 1.65)] + [(nw_bays[i][1], nw_bays[i + 1][0]) for i in range(5)] + [(nw_bays[5][1], 40.60)]
    for pa, pb in pier_u:
        add_ashlar_pier(B, 'U', V_SW, -1, pa, pb, 0.004, 4.22)
    B.add_3d_text('WANG_PEFCU_Sign_SW', 'PURDUE FEDERAL\nCREDIT UNION', 0.5 * (nw_bays[1][0] + nw_bays[1][1]),
                  V_SW + 0.06, 3.66, '-V', 0.22, 0.015, 'WANG_DarkBronze')

    nw_e_ops = []
    for sa, sb in nw_end_bays:
        add_wang_bay_windows(B, 'V', 0.0, -1, sa, sb, nw_e_ops)
    add_punched_wall(B, 'V', 0.0, V_SW, V_NE, 0.0, Z_PARAPET - 0.55, WALL_T, -1, nw_e_ops)
    pier_v = [(V_SW, nw_end_bays[0][0])] + [(nw_end_bays[i][1], nw_end_bays[i + 1][0]) for i in range(3)] + [(nw_end_bays[3][1], V_NE)]
    for pa, pb in pier_v:
        add_ashlar_pier(B, 'V', 0.0, -1, pa, pb, 0.004, 4.22)
    B.add_3d_text('WANG_PEFCU_Sign_NW', 'PURDUE FEDERAL', -0.06, 0.5 * (nw_end_bays[0][0] + nw_end_bays[0][1]),
                  3.66, '-U', 0.22, 0.015, 'WANG_DarkBronze')

    ne_nw_ops = []
    for sa, sb in nw_bays:
        add_wang_bay_windows(B, 'U', V_NE, +1, sa, sb, ne_nw_ops)
    add_punched_wall(B, 'U', V_NE, 0.0, 40.60, 0.0, Z_PARAPET - 0.55, WALL_T, +1, ne_nw_ops)
    for pa, pb in pier_u:
        add_ashlar_pier(B, 'U', V_NE, +1, pa, pb, 0.004, 4.22)

    B.box('ExtTrim', 'WANG_Limestone', -0.10, 40.68, V_SW - 0.10, V_SW + 0.44, Z_PARAPET - 0.54, Z_PARAPET)
    B.box('ExtTrim', 'WANG_Limestone', -0.10, 40.68, V_NE - 0.44, V_NE + 0.10, Z_PARAPET - 0.54, Z_PARAPET)
    B.box('ExtTrim', 'WANG_Limestone', -0.10, 0.44, V_SW + 0.45, V_NE - 0.45, Z_PARAPET - 0.54, Z_PARAPET)

    # =========================================================================
    # 2. SE WING EXTERIOR SHELL (U = 63.10 .. 103.65, V = 2.35 .. 33.45)
    # =========================================================================
    sw_se_ops = []
    for sa, sb in se_bays:
        add_wang_bay_windows(B, 'U', V_SW, -1, sa, sb, sw_se_ops)
    add_punched_wall(B, 'U', V_SW, 63.10, 103.65, 0.0, Z_PARAPET - 0.55, WALL_T, -1, sw_se_ops)
    pier_se_u = [(63.10, se_bays[0][0])] + [(se_bays[i][1], se_bays[i + 1][0]) for i in range(5)] + [(se_bays[5][1], 103.65)]
    for pa, pb in pier_se_u:
        add_ashlar_pier(B, 'U', V_SW, -1, pa, pb, 0.004, 4.22)

    ne_se_ops = []
    for bi, (sa, sb) in enumerate(se_bays[:5]):
        add_wang_bay_windows(B, 'U', V_NE, +1, sa, sb, ne_se_ops)
    sa6, sb6 = se_bays[5][0], 101.4
    add_wang_bay_windows(B, 'U', V_NE, +1, sa6, sb6, ne_se_ops, include_l1_storefront=False)
    ne_se_ops.append((sa6 + 0.8, sb6 - 0.8, 0.0, 3.25))
    B.box('ExtTrim', 'WANG_SilverTower', sa6 + 0.82, sb6 - 0.82, V_NE - 0.22, V_NE - 0.10, 0.02, 3.22)
    add_punched_wall(B, 'U', V_NE, 63.10, 102.30, 0.0, Z_PARAPET - 0.55, WALL_T, +1, ne_se_ops)
    for pa, pb in pier_se_u[:-1]:
        add_ashlar_pier(B, 'U', V_NE, +1, pa, pb, 0.004, 4.22)

    se_e_ops = []
    for sa, sb in se_end_bays:
        add_wang_bay_windows(B, 'V', 103.65, +1, sa, sb, se_e_ops)
    add_punched_wall(B, 'V', 103.65, V_SW, 16.00, 0.0, Z_PARAPET - 0.55, WALL_T, +1, se_e_ops)
    for pa, pb in [(V_SW, se_end_bays[0][0]), (se_end_bays[0][1], se_end_bays[1][0]), (se_end_bays[1][1], 16.00)]:
        add_ashlar_pier(B, 'V', 103.65, +1, pa, pb, 0.004, 4.22)

    B.box('ExtTrim', 'WANG_Limestone', 63.02, 103.75, V_SW - 0.10, V_SW + 0.44, Z_PARAPET - 0.54, Z_PARAPET)
    B.box('ExtTrim', 'WANG_Limestone', 63.02, 102.30, V_NE - 0.44, V_NE + 0.10, Z_PARAPET - 0.54, Z_PARAPET)
    B.box('ExtTrim', 'WANG_Limestone', 103.21, 103.75, V_SW + 0.45, 16.02, Z_PARAPET - 0.54, Z_PARAPET)

    # =========================================================================
    # 3. SE CORNER 4-STORY GLASS STAIRWELL + SLEEK BRUSHED SILVER METAL TOWER + WHITE XTRRA RADOME!
    # Verified directly against cso_wang_photo_08.jpg!
    # =========================================================================
    # 3a. Recessed 4-Story Clear Glass Stairwell Slot (U = 103.65 .. 106.86, V = 16.00 .. 19.85)
    B.box('ExtTower', 'WANG_SilverTower', 103.65, 106.92, 15.96, 16.16, 0.0, Z_SE_TOWER)
    for zm in np.linspace(0.05, 15.85, 13):
        B.box('ExtTrim', 'WANG_DarkBronze', 106.78, 106.88, 16.17, 19.84, zm - 0.032, zm + 0.032)
    for vm in (16.20, 17.40, 18.62, 19.80):
        B.box('ExtTrim', 'WANG_DarkBronze', 106.78, 106.88, vm - 0.038, vm + 0.038, 0.02, 15.88)
    B.box('ExtTrim', 'WANG_Glass', 106.83, 106.84, 16.24, 19.76, 0.08, 15.82)

    # 3b. Tall Sleek Panelized Silver-Grey Metal Tower (U = 102.28 .. 106.97, V = 19.85 .. 34.68, Z = 0..20.40 m)
    # Build around a TRUE PUNCHED RECESSED CLEAR-GLASS VERTICAL WINDOW SLOT (V = 28.15 .. 29.55, Z = 0.04 .. 18.85)!
    B.box('ExtTower', 'WANG_SilverTower', 102.28, 106.97, 19.85, 28.14, 3.12, Z_SE_TOWER)
    B.box('ExtTower', 'WANG_SilverTower', 102.28, 106.97, 29.56, 34.68, 3.12, Z_SE_TOWER)
    B.box('ExtTower', 'WANG_SilverTower', 102.28, 106.97, 28.15, 29.55, 18.86, Z_SE_TOWER)
    B.box('ExtTower', 'WANG_SilverTower', 102.28, 105.60, 28.15, 29.55, 0.004, 18.85)  # Rear backing wall of glazed slot
    B.box('ExtTower', 'WANG_SilverTower', 98.20, 102.27, 16.00, 33.45, Z_ROOF, Z_SE_TOWER)
    B.box('ExtTower', 'WANG_SilverTower', 102.28, 106.97, 16.00, 19.84, 15.92, Z_SE_TOWER)
    # Recessed clear-glass vertical slot curtain wall + internal horizontal floor landings & white interior framing!
    for zm in np.linspace(3.90, 18.60, 11):
        B.box('ExtTrim', 'WANG_DarkBronze', 106.64, 106.74, 28.16, 29.54, zm - 0.032, zm + 0.032)
    for vm in (28.18, 28.85, 29.52):
        B.box('ExtTrim', 'WANG_DarkBronze', 106.64, 106.74, vm - 0.035, vm + 0.035, 0.05, 18.84)
    # Ground-level double glazed entrance doors directly at base of the SE metal tower slot (cso_wang_photo_08.jpg!)
    B.box('ExtTrim', 'WANG_DarkBronze', 106.64, 106.74, 28.16, 29.54, 2.45, 2.53)
    B.box('ExtTrim', 'WANG_Glass', 106.68, 106.69, 28.22, 29.48, 0.08, 18.80)
    # Illuminated interior floor-slab edges & white drywall visible cleanly behind the clear vertical slot glass!
    for z_sl in (Z_L2, Z_L3, Z_L4, Z_ROOF):
        B.box('ExtTrim', 'WANG_WhiteWall', 105.62, 106.58, 28.18, 29.52, z_sl - 0.24, z_sl)
    B.box('ExtTrim', 'WANG_WhiteWall', 105.62, 105.72, 28.18, 29.52, 0.14, 18.70)
    # Ashlar pale limestone base band wrapping lower SE tower (disjoint cleanly around ground glazed door slot!)
    B.box('ExtTrim', 'WANG_Limestone', 102.26, 107.01, 19.84, 28.13, 0.004, 3.10)
    B.box('ExtTrim', 'WANG_Limestone', 102.26, 107.01, 29.57, 34.71, 0.004, 3.10)
    # Cantilevered metallic ground-level entrance canopy projecting right at the base of the SE vertical glass slot (cso_wang_photo_08.jpg!)
    B.box('ExtTrim', 'WANG_ChampagneMetal', 106.98, 109.15, 27.10, 30.65, 3.36, 3.82)
    B.box('ExtTrim', 'WANG_DarkBronze', 109.16, 109.22, 27.10, 30.65, 3.36, 3.82)
    # Interior white drywall liner covering SE metal tower inner face inside L1-L4 SE rooms (ZERO raw exterior metal inside!)
    B.box('IntWall', 'WANG_WhiteWall', 102.14, 102.24, 19.86, 32.96, Z_L1 + 0.010, Z_CEIL_L4 - 0.010)
    # 3c. ICONIC WHITE SPHERICAL PURDUE XTRRA WEATHER RADAR DOME ATOP SE SILVER TOWER!
    B.cyl('ExtTower', 'WANG_CharcoalSteel', 103.6, 26.8, Z_SE_TOWER + 0.006, Z_SE_TOWER + 0.72, 1.35, segs=24)
    B.sphere('ExtTower', 'WANG_RadomeWhite', 103.6, 26.8, Z_SE_TOWER + 2.55, 2.28, segs=32, rings=20)

    # =========================================================================
    # 4. RECESSED 4-STORY GLASS HYPHENS & TWO SEPARATE PROJECTING SW/NE ARCHED ATRIUM PAVILIONS!
    # Verified directly from wang_hall_esri_aerial_2026-10-26.jpg & purdue_wang_dedication_2014.jpg!
    # =========================================================================
    # 4a. Twin Recessed 4-Story Vertical Glass Hyphens (U = 40.60..43.40 & U = 60.30..63.10) — 100% unobstructed glazing!
    for hu0, hu1 in [(40.60, 43.40), (60.30, 63.10)]:
        for hv, sgn in [(V_SW + 0.72, -1), (V_NE - 0.72, +1)]:
            B.box('ExtTrim', 'WANG_ChampagneMetal', hu0 + 0.01, hu1 - 0.01, hv - 0.14, hv + 0.14, 14.36, 15.95)
            for mu in (hu0 + 0.055, 0.5 * (hu0 + hu1), hu1 - 0.055):
                B.box('ExtTrim', 'WANG_DarkBronze', mu - 0.036, mu + 0.036, hv - 0.055, hv + 0.055, 0.02, 14.34)
            for mz in np.linspace(0.10, 14.28, 12):
                B.box('ExtTrim', 'WANG_DarkBronze', hu0 + 0.06, hu1 - 0.06, hv - 0.055, hv + 0.055, mz - 0.028, mz + 0.028)
            B.box('ExtTrim', 'WANG_Glass', hu0 + 0.085, hu1 - 0.085, hv - 0.005, hv + 0.005, 0.08, 14.26)
            v_lo, v_hi = min(hv + sgn * 0.08, hv + sgn * 0.74), max(hv + sgn * 0.08, hv + sgn * 0.74)
            B.box('ExtWall', 'WANG_Brick', hu0 - 0.25, hu0 + 0.02, v_lo, v_hi, 0.0, Z_PARAPET - 0.55)
            B.box('ExtWall', 'WANG_Brick', hu1 - 0.02, hu1 + 0.25, v_lo, v_hi, 0.0, Z_PARAPET - 0.55)
            B.box('IntWall', 'WANG_WhiteWall', hu0 - 0.34, hu0 - 0.265, v_lo + 0.01, v_hi - 0.01, Z_L1 + 0.010, Z_CEIL_L4 - 0.010)
            B.box('IntWall', 'WANG_WhiteWall', hu1 + 0.265, hu1 + 0.34, v_lo + 0.01, v_hi - 0.01, Z_L1 + 0.010, Z_CEIL_L4 - 0.010)

    # 4b. TWO SEPARATE PROJECTING ARCHED ATRIUM PAVILIONS (SW: V=0.25..9.15 & NE: V=26.70..35.60)!
    for av, sgn, vp_in in [(0.25, -1, 9.15), (35.60, +1, 26.70)]:
        atr_ops = [(45.60, 58.10, 0.0, 4.10), (46.80, 56.90, 4.65, 15.65)]
        add_punched_wall(B, 'U', av, 43.40, 60.30, 0.0, Z_ATRIUM_WALL - 0.45, 0.52, sgn, atr_ops)
        lc0, lc1 = av - sgn * 0.14, av + sgn * 0.06
        B.box('ExtTrim', 'WANG_Limestone', 46.70, 57.00, min(lc0, lc1), max(lc0, lc1), 4.46, 4.64)
        B.box('ExtTrim', 'WANG_Limestone', 46.70, 57.00, min(lc0, lc1), max(lc0, lc1), 15.66, 15.98)
        for pu in (50.15, 53.55):
            B.box('ExtTrim', 'WANG_Limestone', pu - 0.24, pu + 0.24,
                  min(av - sgn * 0.28, av - sgn * 0.02), max(av - sgn * 0.28, av - sgn * 0.02), 4.675, 15.625)
        cg = av - sgn * 0.22
        for ba, bb in [(46.82, 49.90), (50.40, 53.30), (53.80, 56.88)]:
            bm = 0.5 * (ba + bb)
            B.box('ExtTrim', 'WANG_DarkBronze', bm - 0.03, bm + 0.03, cg - 0.04, cg + 0.04, 4.68, 15.62)
            for mz in np.linspace(4.70, 15.60, 8):
                B.box('ExtTrim', 'WANG_DarkBronze', ba, bb, cg - 0.04, cg + 0.04, mz - 0.028, mz + 0.028)
            B.box('ExtTrim', 'WANG_Glass', ba + 0.045, bb - 0.045, cg - 0.005, cg + 0.005, 4.72, 15.58)
        cd = av - sgn * 0.45
        for mu in np.linspace(45.74, 57.96, 7):
            B.box('ExtTrim', 'WANG_DarkBronze', mu - 0.040, mu + 0.040, cd - 0.048, cd + 0.048, 0.02, 4.08)
        B.box('ExtTrim', 'WANG_DarkBronze', 45.74, 57.96, cd - 0.048, cd + 0.048, 2.55, 2.64)
        B.box('ExtTrim', 'WANG_Glass', 45.80, 57.90, cd - 0.005, cd + 0.005, 0.06, 4.04)
        # Ashlar pale limestone base piers wrapping FRONT & SIDE returns of Atrium tower (ZERO bare brick sliver!)
        for pa, pb in [(43.40, 45.60), (58.10, 60.30)]:
            add_ashlar_pier(B, 'U', av, sgn, pa, pb, 0.004, 3.91, dark_collar_z=2.92)
        # Horizontal pale Indiana limestone cornice separating brick spandrel from arched metallic lunette (purdue_wang_dedication_2014.jpg!)
        B.box('ExtTrim', 'WANG_Limestone', 43.28, 60.42, min(av + sgn * 0.16, av - sgn * 0.52),
              max(av + sgn * 0.16, av - sgn * 0.52), Z_ATRIUM_WALL - 0.44, Z_ATRIUM_WALL)
        # Inner back wall of each separate projecting pavilion above main roof (closes pavilion cleanly at V=9.15 & V=26.70!)
        v_bk0, v_bk1 = min(vp_in, vp_in + sgn * 0.42), max(vp_in, vp_in + sgn * 0.42)
        B.box('ExtWall', 'WANG_Brick', 43.40, 60.30, v_bk0, v_bk1, Z_ROOF + 0.01, Z_ATRIUM_WALL - 0.45)
        B.box('ExtTrim', 'WANG_Limestone', 43.28, 60.42, v_bk0 - 0.04, v_bk1 + 0.04, Z_ATRIUM_WALL - 0.44, Z_ATRIUM_WALL)
        # Side brick return walls + ashlar limestone lower wraps (0..3.91 -> ZERO protruding bare brick sliver beside canopy piers!)
        v_side_lo, v_side_hi = min(av, vp_in), max(av, vp_in)
        v_proj_lo, v_proj_hi = (0.25, 3.10) if sgn < 0 else (32.75, 35.60)
        for au, usgn in [(43.40, -1), (60.30, +1)]:
            u_lo, u_hi = (au, au + 0.48) if usgn < 0 else (au - 0.48, au)
            B.box('ExtWall', 'WANG_Brick', u_lo, u_hi, v_proj_lo, v_proj_hi, 3.94, Z_ATRIUM_WALL - 0.45)
            B.box('ExtWall', 'WANG_Brick', u_lo, u_hi, v_side_lo, v_side_hi, Z_ROOF + 0.01, Z_ATRIUM_WALL - 0.45)
            add_ashlar_pier(B, 'V', au, usgn, v_proj_lo + 0.02, v_proj_hi - 0.02, 0.004, 3.90, dark_collar_z=2.92)
            B.box('ExtTrim', 'WANG_Limestone', u_lo - (0.12 if usgn < 0 else 0.02), u_hi + (0.02 if usgn < 0 else 0.12),
                  v_side_lo - 0.04, v_side_hi + 0.04, Z_ATRIUM_WALL - 0.44, Z_ATRIUM_WALL)
        # Separate curved silver-aluminum barrel vault crown + standing-seam lunette ribs + curved projecting coping lip!
        vv0, vv1 = min(av - sgn * 0.10, vp_in + sgn * 0.08), max(av - sgn * 0.10, vp_in + sgn * 0.08)
        B.barrel_vault('ExtRoof', 'WANG_ChampagneMetal', 43.55, 60.15, vv0, vv1, Z_ATRIUM_WALL + 0.008, Z_ATRIUM_APEX, segs=24, thick=0.24)
        add_arched_coping_lip(B, 43.55, 60.15, av - sgn * 0.10, sgn, Z_ATRIUM_WALL + 0.008, Z_ATRIUM_APEX, segs=24, proj=0.14, thick=0.12)

    # 4d. Projecting SW & NE Champagne-Silver Atrium Entrance Canopies + Coursed Ashlar/Dark-Collar Piers + Bold White 3D Signage!
    B.box('ExtTrim', 'WANG_ChampagneMetal', 38.46, 64.78, -0.12, 2.28, 3.92, 4.58)
    B.box('ExtTrim', 'WANG_DarkBronze', 38.46, 64.78, -0.15, -0.128, 4.52, 4.58)
    for pu in (40.35, 46.10, 57.60, 63.35):
        add_canopy_column_pier(B, pu - 0.38, pu + 0.38, 0.02, 0.78, z_top=3.905)
    B.add_3d_text('WANG_SW_Canopy_Sign', 'Seng-Liang Wang Hall', 51.85, -0.175, 4.24, '-V', 0.46, 0.028, 'WANG_PureWhite')
    B.box('ExtTrim', 'WANG_ChampagneMetal', 43.35, 60.35, 33.52, 36.15, 3.92, 4.58)
    for pu in (45.20, 58.50):
        add_canopy_column_pier(B, pu - 0.38, pu + 0.38, 35.30, 36.04, z_top=3.905)
    B.add_3d_text('WANG_NE_Canopy_Sign', 'Seng-Liang Wang Hall', 51.85, 36.205, 4.24, '+V', 0.42, 0.026, 'WANG_PureWhite')

    # =========================================================================
    # 5. CONTINUOUS WHITE TPO ROOF DECK + SINGLE LONGITUDINAL MECHANICAL PENTHOUSE SPINE!
    # Verified directly from wang_hall_esri_aerial_2026-10-26.jpg & cso_wang_photo_08.jpg!
    # =========================================================================
    B.box('ExtRoof', 'WANG_WhiteRoof', 0.42, 43.36, 2.78, 33.02, Z_CEIL_L4 + 0.09, Z_ROOF)
    B.box('ExtRoof', 'WANG_WhiteRoof', 43.38, 60.32, 9.18, 26.68, Z_CEIL_L4 + 0.09, Z_ROOF)  # Central roof between SW & NE vaults!
    B.box('ExtRoof', 'WANG_WhiteRoof', 60.34, 103.24, 2.78, 33.02, Z_CEIL_L4 + 0.09, Z_ROOF)

    # SINGLE Continuous Longitudinal Rooftop Mechanical Penthouse Screen Well (U = 22.8 .. 89.2, V = 16.5 .. 25.6, ~66 m long!)
    pu0, pu1, pv0, pv1, zp_top = 22.8, 89.2, 16.5, 25.6, 18.95
    pt = 0.34
    # Open-top 4-sided silver-panelized screen walls + metallic parapet cap + interior equipment deck (exact aerial match!)
    B.box('ExtRoof', 'WANG_SilverTower', pu0, pu1, pv0, pv0 + pt, Z_ROOF + 0.01, zp_top)
    B.box('ExtRoof', 'WANG_SilverTower', pu0, pu1, pv1 - pt, pv1, Z_ROOF + 0.01, zp_top)
    B.box('ExtRoof', 'WANG_SilverTower', pu0, pu0 + pt, pv0 + pt + 0.01, pv1 - pt - 0.01, Z_ROOF + 0.01, zp_top)
    B.box('ExtRoof', 'WANG_SilverTower', pu1 - pt, pu1, pv0 + pt + 0.01, pv1 - pt - 0.01, Z_ROOF + 0.01, zp_top)
    B.box('ExtRoof', 'WANG_ChampagneMetal', pu0 - 0.04, pu1 + 0.04, pv0 - 0.04, pv0 + pt + 0.04, zp_top + 0.008, zp_top + 0.14)
    B.box('ExtRoof', 'WANG_ChampagneMetal', pu0 - 0.04, pu1 + 0.04, pv1 - pt - 0.04, pv1 + 0.04, zp_top + 0.008, zp_top + 0.14)
    B.box('ExtRoof', 'WANG_Concrete', pu0 + pt + 0.02, pu1 - pt - 0.02, pv0 + pt + 0.02, pv1 - pt - 0.02, Z_ROOF + 0.01, Z_ROOF + 0.18)
    # NW Mechanical Bay (U=24..43): Twin Large Shrouded Circular Cooling-Tower Fans visible on Esri aerial!
    B.box('ExtRoof', 'WANG_SilverAlum', 24.5, 42.2, 17.6, 24.5, Z_ROOF + 0.19, Z_ROOF + 2.35)
    for fu in (29.2, 37.5):
        B.cyl('ExtRoof', 'WANG_CharcoalSteel', fu, 21.05, Z_ROOF + 2.36, Z_ROOF + 2.95, 2.35, segs=24)
        B.cyl('ExtRoof', 'WANG_SilverAlum', fu, 21.05, Z_ROOF + 2.55, Z_ROOF + 2.88, 0.58, segs=14)
        for ang in (0, 60, 120):
            B.rbox('ExtRoof', 'WANG_SilverAlum', fu, 21.05, Z_ROOF + 2.72, 4.10, 0.34, 0.06, ang)
    # Mid Mechanical Bay (U=44..62): White Rooftop AHU + 4 Vertical Stainless Lab Exhaust Stacks!
    B.box('ExtRoof', 'WANG_WhiteRoof', 44.2, 58.5, 17.8, 24.2, Z_ROOF + 0.19, Z_ROOF + 2.25)
    for su in (46.5, 49.5, 52.5, 55.5):
        B.cyl('ExtRoof', 'WANG_Stainless', su, 23.0, Z_ROOF + 2.26, Z_ROOF + 4.05, 0.38, segs=14)
    # SE Mechanical Bay (U=63..88): Twin Large Grey/Silver AHU Housings + Rooftop Ductwork & Stacks!
    B.box('ExtRoof', 'WANG_SilverAlum', 63.0, 74.5, 17.6, 24.4, Z_ROOF + 0.19, Z_ROOF + 2.55)
    B.box('ExtRoof', 'WANG_CharcoalSteel', 64.2, 73.2, 18.6, 23.4, Z_ROOF + 2.56, Z_ROOF + 2.88)
    B.box('ExtRoof', 'WANG_SilverAlum', 76.5, 87.5, 17.6, 24.4, Z_ROOF + 0.19, Z_ROOF + 2.55)
    B.box('ExtRoof', 'WANG_CharcoalSteel', 77.8, 86.2, 18.6, 23.4, Z_ROOF + 2.56, Z_ROOF + 2.88)
    for su in (75.2, 88.0):
        B.cyl('ExtRoof', 'WANG_Stainless', su, 23.2, Z_ROOF + 0.19, Z_ROOF + 3.65, 0.34, segs=12)

    # Clean L4 interior acoustic ceiling decks under NW & SE roof decks (disjoint 10mm from walls!)
    B.box('IntCeilDeck', 'WANG_CeilingTile', 0.48, 43.32, 2.84, 32.96, Z_CEIL_L4, Z_CEIL_L4 + 0.075)
    B.box('IntCeilDeck', 'WANG_CeilingTile', 60.38, 103.18, 2.84, 32.96, Z_CEIL_L4, Z_CEIL_L4 + 0.075)
    # Soaring Central Atrium Ceiling Deck cleanly closing the central atrium roof at Z_CEIL_L4+0.02..+0.08
    B.box('IntCeilDeck', 'WANG_WhiteWall', 43.46, 60.24, 9.16, 26.70, Z_CEIL_L4, Z_CEIL_L4 + 0.075)


# ---------------------------------------------------------------------------
# Sculpted Interior Furniture & Architectural Core Helpers (Zero Boxy Slabs!)
# ---------------------------------------------------------------------------
def add_ergonomic_chair(B, cu, cv, z, yaw_deg=0.0, seat_mat='WANG_RoyalBlue', frame_mat='WANG_CharcoalSteel', group='IntFurn'):
    """Contoured 5-star caster ergonomic mesh swivel chair w/ armrests (cso_wang_photo_02/07.jpg)."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    for k in range(5):
        ka = a + k * (2.0 * math.pi / 5.0)
        B.rod(group, 'WANG_SilverAlum', (cu, cv, z + 0.06),
              (cu + math.cos(ka) * 0.27, cv + math.sin(ka) * 0.27, z + 0.03), 0.015, 0.011, segs=6)
        B.cyl(group, 'WANG_CharcoalSteel', cu + math.cos(ka) * 0.26, cv + math.sin(ka) * 0.26, z + 0.002, z + 0.036, 0.020, segs=8)
    B.cyl(group, 'WANG_CharcoalSteel', cu, cv, z + 0.05, z + 0.43, 0.024, segs=10)
    B.rbox(group, frame_mat, cu, cv, z + 0.445, 0.46, 0.44, 0.035, yaw_deg)
    B.rbox(group, seat_mat, cu, cv, z + 0.478, 0.42, 0.40, 0.034, yaw_deg)
    bu, bv = cu - sa * 0.21, cv + ca * 0.21
    # Connected backrest spine bar linking seat pan cleanly to backrest (ZERO floating backrest!)
    B.rod(group, frame_mat, (cu - sa * 0.14, cv + ca * 0.14, z + 0.43), (bu, bv, z + 0.62), 0.022, 0.020, segs=8)
    B.rbox(group, frame_mat, bu, bv, z + 0.74, 0.43, 0.035, 0.48, yaw_deg)
    B.rbox(group, seat_mat, bu + sa * 0.016, bv - ca * 0.016, z + 0.75, 0.38, 0.022, 0.42, yaw_deg)
    for side in (-1, 1):
        au, av = cu + ca * (side * 0.24), cv + sa * (side * 0.24)
        B.rbox(group, frame_mat, au, av, z + 0.56, 0.026, 0.026, 0.19, yaw_deg)
        B.rbox(group, frame_mat, au, av, z + 0.66, 0.045, 0.25, 0.024, yaw_deg)


def add_mediascape_stool(B, cu, cv, z, yaw_deg=0.0, group='IntFurn'):
    """High-top orange-seated MediaScape swivel stool w/ smooth wide rounded ergonomic curved shell back, chrome footring & 5-star caster base (cso_wang_photo_03.jpg!)."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    for k in range(5):
        ka = a + k * (2.0 * math.pi / 5.0)
        B.rod(group, 'WANG_SilverAlum', (cu, cv, z + 0.06),
              (cu + math.cos(ka) * 0.27, cv + math.sin(ka) * 0.27, z + 0.028), 0.015, 0.011, segs=6)
        B.cyl(group, 'WANG_CharcoalSteel', cu + math.cos(ka) * 0.265, cv + math.sin(ka) * 0.265, z + 0.002, z + 0.032, 0.018, segs=8)
    B.cyl(group, 'WANG_SilverAlum', cu, cv, z + 0.05, z + 0.68, 0.024, segs=12)
    # Chrome circular footring + 3 radial spokes
    r_ring = 0.22
    for k in range(16):
        a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
        B.rod(group, 'WANG_Stainless', (cu + r_ring * math.cos(a0), cv + r_ring * math.sin(a0), z + 0.28),
              (cu + r_ring * math.cos(a1), cv + r_ring * math.sin(a1), z + 0.28), 0.010, 0.010, segs=6)
    for k in range(3):
        ak = a + k * 2.0 * math.pi / 3.0
        B.rod(group, 'WANG_Stainless', (cu, cv, z + 0.28), (cu + r_ring * math.cos(ak), cv + r_ring * math.sin(ak), z + 0.28), 0.009, 0.009, segs=6)
    B.rbox(group, 'WANG_SilverAlum', cu, cv, z + 0.695, 0.44, 0.42, 0.030, yaw_deg)
    B.rbox(group, 'WANG_OrangeAccent', cu, cv, z + 0.728, 0.41, 0.39, 0.036, yaw_deg)
    # Smooth wide rounded-top ergonomic backrest shell (flat/gently arched upper rim + lumbar wrap, ZERO pointy kite tip!)
    b_sh = B.get(group, 'WANG_SilverAlum')
    def spt(th_deg, r_off, z_h):
        th = math.radians(th_deg)
        lu = (0.215 + r_off) * math.sin(th)
        lv = (0.205 + r_off) * math.cos(th) + (z_h - 0.72) * 0.16
        return uvz_to_local(cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, z + z_h)
    th_l = np.linspace(-66.0, 66.0, 11)
    for i in range(10):
        t0, t1 = th_l[i], th_l[i + 1]
        # Broad smooth super-ellipse top contour (wide rounded shoulders like Steelcase Node/Cobi in cso_wang_photo_03.jpg!)
        u0n, u1n = abs(t0) / 66.0, abs(t1) / 66.0
        z0t = 0.79 + 0.33 * (1.0 - (u0n ** 4)) ** 0.35
        z1t = 0.79 + 0.33 * (1.0 - (u1n ** 4)) ** 0.35
        ob0, ob1, ot0, ot1 = spt(t0, 0.015, 0.715), spt(t1, 0.015, 0.715), spt(t0, 0.015, z0t), spt(t1, 0.015, z1t)
        ib0, ib1, it0, it1 = spt(t0, -0.013, 0.715), spt(t1, -0.013, 0.715), spt(t0, -0.013, z0t), spt(t1, -0.013, z1t)
        b_sh.add_quad(ob0, ob1, ot1, ot0, smooth=True)
        b_sh.add_quad(ib1, ib0, it0, it1, smooth=True)
        b_sh.add_quad(it0, it1, ot1, ot0, smooth=True)
        b_sh.add_quad(ob0, ob1, ib1, ib0, smooth=True)


def add_curved_cafe_chair(B, cu, cv, z, yaw_deg=0.0, shell_mat='WANG_WhiteDesk', leg_mat='WANG_Oak', group='IntFurn'):
    """Smooth 8-segment curved molded shell cafe chair on 4 slender tapered splayed legs."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    def cloc(lx, ly, lz):
        return (cu + ca * lx - sa * ly, cv + sa * lx + ca * ly, z + lz)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.rod(group, leg_mat, cloc(sx * 0.13, sy * 0.13, 0.425), cloc(sx * 0.20, sy * 0.20, 0.002), 0.018, 0.011, segs=8)
    B.cyl(group, shell_mat, cu, cv, z + 0.435, z + 0.465, 0.22, segs=16)
    b_sh = B.get(group, shell_mat)
    n_arc = 8
    def bpt(th_deg, r_off, z_h):
        th = math.radians(th_deg)
        rec = (z_h - 0.45) * 0.18
        return uvz_to_local(*cloc((0.21 + r_off) * math.cos(th) + rec, (0.22 + r_off) * math.sin(th), z_h))
    th_l = np.linspace(-82.0, 82.0, n_arc + 1)
    for i in range(n_arc):
        t0, t1 = th_l[i], th_l[i + 1]
        z0t = 0.49 + 0.34 * (0.5 * (1.0 + math.cos(math.pi * abs(t0) / 82.0)))
        z1t = 0.49 + 0.34 * (0.5 * (1.0 + math.cos(math.pi * abs(t1) / 82.0)))
        ob0, ob1 = bpt(t0, 0.015, 0.445), bpt(t1, 0.015, 0.445)
        ot0, ot1 = bpt(t0, 0.015, z0t), bpt(t1, 0.015, z1t)
        ib0, ib1 = bpt(t0, -0.014, 0.445), bpt(t1, -0.014, 0.445)
        it0, it1 = bpt(t0, -0.014, z0t), bpt(t1, -0.014, z1t)
        b_sh.add_quad(ob0, ob1, ot1, ot0, smooth=True)
        b_sh.add_quad(ib1, ib0, it0, it1, smooth=True)
        b_sh.add_quad(it0, it1, ot1, ot0, smooth=True)
        b_sh.add_quad(ob0, ob1, ib1, ib0, smooth=True)


def add_round_cafe_set(B, cu, cv, z, group='IntFurn'):
    B.cyl(group, 'WANG_Oak', cu, cv, z + 0.72, z + 0.76, 0.54, segs=28)
    B.cyl(group, 'WANG_Stainless', cu, cv, z + 0.035, z + 0.72, 0.04, segs=14)
    B.cyl(group, 'WANG_Stainless', cu, cv, z + 0.002, z + 0.035, 0.28, segs=20)
    for ang in (20, 110, 200, 290):
        r = math.radians(ang)
        add_curved_cafe_chair(B, cu + math.cos(r) * 0.80, cv + math.sin(r) * 0.80, z, ang, 'WANG_WhiteDesk', 'WANG_Oak', group)


def add_chartreuse_lounge_chair(B, cu, cv, z, yaw_deg=0.0, group='IntFurn'):
    """Chartreuse modern upholstered lounge chair on chrome legs by windows (cso_wang_photo_02.jpg!)."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, z + lz)
    for sx in (-0.28, 0.28):
        for sy in (-0.26, 0.26):
            B.rod(group, 'WANG_Stainless', loc(sx, sy, 0.002), loc(sx * 0.92, sy * 0.92, 0.26), 0.014, 0.014, segs=8)
    B.rbox(group, 'WANG_Chartreuse', cu, cv, z + 0.36, 0.68, 0.66, 0.16, yaw_deg)
    bu, bv = cu - sa * 0.26, cv + ca * 0.26
    B.rbox(group, 'WANG_Chartreuse', bu, bv, z + 0.64, 0.68, 0.12, 0.44, yaw_deg)
    for side in (-1, 1):
        au, av = cu + ca * (side * 0.31), cv + sa * (side * 0.31)
        B.rbox(group, 'WANG_Chartreuse', au, av, z + 0.52, 0.08, 0.60, 0.24, yaw_deg)


def add_research_bench_cluster(B, cu, cv, z, n_seats=4, along='U', group='IntFurn'):
    """CSO Wang Hall open research workstation bench w/ frosted-mint dividers, white/cobalt desktop power organizer trays & royal-blue 5-star chairs (cso_wang_photo_02.jpg!)."""
    seat_len = 1.48
    total_len = n_seats * seat_len
    depth = 1.54
    if along == 'U':
        u0, u1 = cu - total_len / 2, cu + total_len / 2
        v0, v1 = cv - depth / 2, cv + depth / 2
        B.box(group, 'WANG_WhiteDesk', u0, u1, v0, v1, z + 0.72, z + 0.76)
        # Frosted-mint divider cleanly raised 12mm above desk top on silver clamps (ZERO coplanar overlap!)
        B.box(group, 'WANG_FrostedMint', u0 + 0.06, u1 - 0.06, cv - 0.014, cv + 0.014, z + 0.774, z + 1.18)
        for i in range(n_seats + 1):
            lu = u0 + i * seat_len
            B.box(group, 'WANG_SilverAlum', lu - 0.025, lu + 0.025, v0 + 0.06, v0 + 0.12, z + 0.004, z + 0.714)
            B.box(group, 'WANG_SilverAlum', lu - 0.025, lu + 0.025, v1 - 0.12, v1 - 0.06, z + 0.004, z + 0.714)
            if 0 < i < n_seats:
                B.box(group, 'WANG_SilverAlum', lu - 0.022, lu + 0.022, cv - 0.026, cv + 0.026, z + 0.764, z + 0.81)
                # Signature CSO white-framed cobalt-blue desktop power/organizer trays between seats (cso_wang_photo_02.jpg!)
                for side in (-1, 1):
                    v_ta = cv + side * 0.16
                    v_tb = cv + side * 0.68
                    B.box(group, 'WANG_WhiteDesk', lu - 0.11, lu + 0.11, min(v_ta, v_tb), max(v_ta, v_tb), z + 0.766, z + 0.855)
                    B.box(group, 'WANG_RoyalBlue', lu - 0.085, lu + 0.085, min(v_ta, v_tb) + 0.03, max(v_ta, v_tb) - 0.03, z + 0.858, z + 0.872)
                    B.box(group, 'WANG_CharcoalSteel', lu - 0.12, lu - 0.112, min(v_ta, v_tb) + 0.12, max(v_ta, v_tb) - 0.12, z + 0.79, z + 0.83)
        for i in range(n_seats):
            su = u0 + (i + 0.5) * seat_len
            for side in (-1, 1):
                # Grounded monitor stand + dark bezel + illuminated screen
                B.box(group, 'WANG_CharcoalSteel', su - 0.04, su + 0.04, cv + side * 0.24, cv + side * 0.30, z + 0.764, z + 0.94)
                B.box(group, 'WANG_CharcoalSteel', su - 0.30, su + 0.30, cv + side * 0.26, cv + side * 0.30, z + 0.90, z + 1.24)
                B.box(group, 'WANG_MonitorScreen', su - 0.28, su + 0.28, cv + side * 0.305, cv + side * 0.318, z + 0.93, z + 1.21)
                add_ergonomic_chair(B, su, cv + side * 1.04, z, 0.0 if side > 0 else 180.0, 'WANG_RoyalBlue', 'WANG_CharcoalSteel', group)
    else:
        u0, u1 = cu - depth / 2, cu + depth / 2
        v0, v1 = cv - total_len / 2, cv + total_len / 2
        B.box(group, 'WANG_WhiteDesk', u0, u1, v0, v1, z + 0.72, z + 0.76)
        B.box(group, 'WANG_FrostedMint', cu - 0.014, cu + 0.014, v0 + 0.06, v1 - 0.06, z + 0.774, z + 1.18)
        for i in range(n_seats + 1):
            lv = v0 + i * seat_len
            B.box(group, 'WANG_SilverAlum', u0 + 0.06, u0 + 0.12, lv - 0.025, lv + 0.025, z + 0.004, z + 0.714)
            B.box(group, 'WANG_SilverAlum', u1 - 0.12, u1 - 0.06, lv - 0.025, lv + 0.025, z + 0.004, z + 0.714)
        for i in range(n_seats):
            sv = v0 + (i + 0.5) * seat_len
            for side in (-1, 1):
                B.box(group, 'WANG_CharcoalSteel', cu + side * 0.24, cu + side * 0.30, sv - 0.04, sv + 0.04, z + 0.764, z + 0.94)
                B.box(group, 'WANG_CharcoalSteel', cu + side * 0.26, cu + side * 0.30, sv - 0.30, sv + 0.30, z + 0.90, z + 1.24)
                B.box(group, 'WANG_MonitorScreen', cu + side * 0.305, cu + side * 0.318, sv - 0.28, sv + 0.28, z + 0.93, z + 1.21)
                add_ergonomic_chair(B, cu + side * 1.04, sv, z, -90.0 if side > 0 else 90.0, 'WANG_RoyalBlue', 'WANG_CharcoalSteel', group)


def add_glass_faculty_office(B, u0, u1, v0, v1, z, z_ceil, glass_side='+V', group='IntWall', emit_left=True, emit_right=True):
    """Silver-aluminum framed glass faculty office w/ horizontal frosted privacy stripes, oak desk, chair & stocked bookcase (cso_wang_photo_02.jpg!)."""
    t = 0.12
    z0_w, z1_w = z + 0.008, z_ceil - 0.010
    if glass_side == '+V':
        if emit_left:
            B.box(group, 'WANG_WhiteWall', u0, u0 + t, v0 + 0.01, v1 - 0.09, z0_w, z1_w)
        if emit_right:
            B.box(group, 'WANG_WhiteWall', u1 - t, u1, v0 + 0.01, v1 - 0.09, z0_w, z1_w)
        # Disjoint mullions + transoms + clear glass panes + horizontal frosted privacy stripes!
        for mu in (u0 + t + 0.03, u0 + 1.15, u1 - t - 0.03):
            B.box(group, 'WANG_SilverAlum', mu - 0.028, mu + 0.028, v1 - 0.08, v1, z0_w, z1_w)
        B.box(group, 'WANG_SilverAlum', u0 + t + 0.06, u1 - t - 0.06, v1 - 0.08, v1, z1_w - 0.06, z1_w)
        B.box(group, 'WANG_SilverAlum', u0 + t + 0.06, u1 - t - 0.06, v1 - 0.08, v1, z + 2.30, z + 2.35)
        for pa, pb in [(u0 + t + 0.062, u0 + 1.118), (u0 + 1.182, u1 - t - 0.062)]:
            B.box(group, 'WANG_IntGlass', pa, pb, v1 - 0.048, v1 - 0.032, z + 0.04, z + 2.29)
            B.box(group, 'WANG_IntGlass', pa, pb, v1 - 0.048, v1 - 0.032, z + 2.36, z1_w - 0.07)
            # Signature frosted privacy film stripes (cso_wang_photo_02.jpg!)
            for fz in (z + 0.92, z + 1.24, z + 1.56):
                B.box(group, 'WANG_FrostedMint', pa + 0.02, pb - 0.02, v1 - 0.028, v1 - 0.022, fz, fz + 0.16)
        B.rod(group, 'WANG_Stainless', (u0 + 0.34, v1 + 0.04, z + 0.88), (u0 + 0.34, v1 + 0.04, z + 1.48), 0.012, 0.012, segs=6)
    elif glass_side == '-V':
        if emit_left:
            B.box(group, 'WANG_WhiteWall', u0, u0 + t, v0 + 0.09, v1 - 0.01, z0_w, z1_w)
        if emit_right:
            B.box(group, 'WANG_WhiteWall', u1 - t, u1, v0 + 0.09, v1 - 0.01, z0_w, z1_w)
        for mu in (u0 + t + 0.03, u0 + 1.15, u1 - t - 0.03):
            B.box(group, 'WANG_SilverAlum', mu - 0.028, mu + 0.028, v0, v0 + 0.08, z0_w, z1_w)
        B.box(group, 'WANG_SilverAlum', u0 + t + 0.06, u1 - t - 0.06, v0, v0 + 0.08, z1_w - 0.06, z1_w)
        B.box(group, 'WANG_SilverAlum', u0 + t + 0.06, u1 - t - 0.06, v0, v0 + 0.08, z + 2.30, z + 2.35)
        for pa, pb in [(u0 + t + 0.062, u0 + 1.118), (u0 + 1.182, u1 - t - 0.062)]:
            B.box(group, 'WANG_IntGlass', pa, pb, v0 + 0.032, v0 + 0.048, z + 0.04, z + 2.29)
            B.box(group, 'WANG_IntGlass', pa, pb, v0 + 0.032, v0 + 0.048, z + 2.36, z1_w - 0.07)
            for fz in (z + 0.92, z + 1.24, z + 1.56):
                B.box(group, 'WANG_FrostedMint', pa + 0.02, pb - 0.02, v0 + 0.022, v0 + 0.028, fz, fz + 0.16)
        B.rod(group, 'WANG_Stainless', (u0 + 0.34, v0 - 0.04, z + 0.88), (u0 + 0.34, v0 - 0.04, z + 1.48), 0.012, 0.012, segs=6)
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    B.box('IntFurn', 'WANG_Oak', cu - 0.72, cu + 0.72, cv - 0.36, cv + 0.36, z + 0.72, z + 0.76)
    B.box('IntFurn', 'WANG_CharcoalSteel', cu - 0.66, cu - 0.60, cv - 0.30, cv + 0.30, z + 0.004, z + 0.714)
    B.box('IntFurn', 'WANG_CharcoalSteel', cu + 0.60, cu + 0.66, cv - 0.30, cv + 0.30, z + 0.004, z + 0.714)
    B.box('IntFurn', 'WANG_CharcoalSteel', cu - 0.04, cu + 0.04, cv - 0.14, cv - 0.09, z + 0.764, z + 0.90)
    B.box('IntFurn', 'WANG_CharcoalSteel', cu - 0.28, cu + 0.28, cv - 0.12, cv - 0.09, z + 0.86, z + 1.18)
    B.box('IntFurn', 'WANG_MonitorScreen', cu - 0.26, cu + 0.26, cv - 0.082, cv - 0.068, z + 0.88, z + 1.16)
    add_ergonomic_chair(B, cu, cv + 0.74, z, 0.0, 'WANG_RoyalBlue', 'WANG_CharcoalSteel', 'IntFurn')
    # Stocked oak faculty bookcase along right office wall (visible through glass in cso_wang_photo_02.jpg!)
    bu = u1 - t - 0.34
    B.box('IntFurn', 'WANG_Oak', bu, u1 - t - 0.02, cv - 0.75, cv + 0.75, z + 0.008, z + 1.88)
    book_mats = ('WANG_DeepNavy', 'WANG_RedSoffit', 'WANG_PurdueGold', 'WANG_RoyalBlue', 'WANG_WhiteDesk')
    for bi, bz in enumerate((z + 0.45, z + 0.88, z + 1.32, z + 1.65)):
        B.box('IntFurn', book_mats[bi % len(book_mats)], bu - 0.02, bu + 0.20, cv - 0.65, cv - 0.12, bz, bz + 0.28)
        B.box('IntFurn', book_mats[(bi + 2) % len(book_mats)], bu - 0.02, bu + 0.20, cv + 0.05, cv + 0.62, bz, bz + 0.26)


def add_conference_room_set(B, cu, cv, z, length=4.2, width=1.45, along='U', group='IntFurn'):
    if along == 'U':
        B.box(group, 'WANG_Oak', cu - length / 2, cu + length / 2, cv - width / 2, cv + width / 2, z + 0.72, z + 0.77)
        for du in (-length * 0.30, length * 0.30):
            B.box(group, 'WANG_SilverAlum', cu + du - 0.08, cu + du + 0.08, cv - 0.32, cv + 0.32, z + 0.004, z + 0.714)
        for du in np.linspace(-length * 0.38, length * 0.38, 4):
            for side in (-1, 1):
                add_ergonomic_chair(B, cu + du, cv + side * (width / 2 + 0.38), z, 0.0 if side > 0 else 180.0, 'WANG_BlackMesh', 'WANG_CharcoalSteel', group)
    else:
        B.box(group, 'WANG_Oak', cu - width / 2, cu + width / 2, cv - length / 2, cv + length / 2, z + 0.72, z + 0.77)
        for dv in (-length * 0.30, length * 0.30):
            B.box(group, 'WANG_SilverAlum', cu - 0.32, cu + 0.32, cv + dv - 0.08, cv + dv + 0.08, z + 0.004, z + 0.714)
        for dv in np.linspace(-length * 0.38, length * 0.38, 4):
            for side in (-1, 1):
                add_ergonomic_chair(B, cu + side * (width / 2 + 0.38), cv + dv, z, -90.0 if side > 0 else 90.0, 'WANG_BlackMesh', 'WANG_CharcoalSteel', group)


def add_chartreuse_lounge_pair(B, cu, cv, z, yaw_deg=0.0, group='IntFurn'):
    """Pair of chartreuse lounge armchairs flanking a round white/chrome side table (cso_wang_photo_02.jpg!)."""
    add_chartreuse_lounge_chair(B, cu - 0.72, cv, z, yaw_deg, group)
    add_chartreuse_lounge_chair(B, cu + 0.72, cv, z, yaw_deg, group)
    B.cyl(group, 'WANG_WhiteDesk', cu, cv, z + 0.48, z + 0.51, 0.28, segs=18)
    B.cyl(group, 'WANG_Stainless', cu, cv, z + 0.025, z + 0.48, 0.025, segs=10)
    B.cyl(group, 'WANG_Stainless', cu, cv, z + 0.003, z + 0.025, 0.18, segs=14)


def add_wood_vision_door(B, axis, fixed_coord, s0, s1, z, exit_side=-1, group='IntWall'):
    """Framed warm-oak commercial door w/ vertical glass vision lite, stainless panic push-bar & glowing green EXIT sign (cso_wang_photo_07.jpg!)."""
    sm = 0.5 * (s0 + s1)
    def dbox(mat, sa, sb, d_lo, d_hi, za, zb):
        if axis == 'U':
            B.box(group, mat, sa, sb, fixed_coord + d_lo, fixed_coord + d_hi, za, zb)
        else:
            B.box(group, mat, fixed_coord + d_lo, fixed_coord + d_hi, sa, sb, za, zb)
    # Dark charcoal door frame jambs + head
    dbox('WANG_CharcoalSteel', s0 - 0.05, s0, -0.09, 0.09, z + 0.008, z + 2.34)
    dbox('WANG_CharcoalSteel', s1, s1 + 0.05, -0.09, 0.09, z + 0.008, z + 2.34)
    dbox('WANG_CharcoalSteel', s0 - 0.05, s1 + 0.05, -0.09, 0.09, z + 2.28, z + 2.35)
    # Warm-oak grained door leaf split around vertical glass vision lite!
    v_lo, v_hi = s1 - 0.34, s1 - 0.14
    dbox('WANG_OakGrain', s0 + 0.01, v_lo - 0.01, -0.03, 0.03, z + 0.012, z + 2.27)
    dbox('WANG_OakGrain', v_hi + 0.01, s1 - 0.01, -0.03, 0.03, z + 0.012, z + 2.27)
    dbox('WANG_OakGrain', v_lo - 0.01, v_hi + 0.01, -0.03, 0.03, z + 0.012, z + 1.10)
    dbox('WANG_OakGrain', v_lo - 0.01, v_hi + 0.01, -0.03, 0.03, z + 2.02, z + 2.27)
    dbox('WANG_IntGlass', v_lo, v_hi, -0.012, 0.012, z + 1.11, z + 2.01)
    # Stainless panic push-bar across door face + glowing green EXIT sign centered above head!
    ex = exit_side * 0.055
    dbox('WANG_Stainless', s0 + 0.12, s1 - 0.12, min(ex, ex + exit_side * 0.03), max(ex, ex + exit_side * 0.03), z + 0.94, z + 1.02)
    ex_s = exit_side * 0.095
    dbox('WANG_CharcoalSteel', sm - 0.24, sm + 0.24, min(ex_s, ex_s + exit_side * 0.04), max(ex_s, ex_s + exit_side * 0.04), z + 2.42, z + 2.66)
    ex_g = ex_s + exit_side * 0.045
    dbox('WANG_ExitGreen', sm - 0.21, sm + 0.21, min(ex_g, ex_g + exit_side * 0.012), max(ex_g, ex_g + exit_side * 0.012), z + 2.45, z + 2.63)


def add_red_soffit_kitchenette(B, u0, v0, z, z_ceil, group='IntKitchen'):
    """MUSEUM-GRADE Wang Hall Red-Soffit Kitchenette Break Bar (cso_wang_photo_05.jpg!!):
    Deep crimson red soffit, burnt-orange fridge return wall, glossy vibrant Mondrian backsplash,
    detailed stainless fridge (split doors, handles, kickplate), sink & gooseneck faucet, 2 coffee brewers,
    toaster oven, lower cabinets w/ pulls, granite waterfall bar w/ 6 barstools, fire extinguisher cabinet & EXIT signs!
    """
    u1, v1 = u0 + 7.2, v0 + 5.6
    z0_w, z1_w = z + 0.008, z_ceil - 0.010
    B.box(group, 'WANG_BeigeTile', u0 + 0.2, u1 - 0.2, v0 + 0.2, v1 - 0.2, z + 0.003, z + 0.015)
    z_sof = z_ceil - 0.56
    # Deep crimson red dropped ceiling soffit (cleanly 12mm below ceiling deck!)
    B.box(group, 'WANG_RedSoffit', u0 + 0.1, u1 - 0.1, v0 + 0.6, v1 - 0.18, z_sof, z_ceil - 0.014)
    B.box(group, 'WANG_TrofferLED', u0 + 0.8, u1 - 0.8, v0 + 1.55, v0 + 1.68, z_sof - 0.014, z_sof - 0.004)
    B.box(group, 'WANG_TrofferLED', u0 + 0.8, u1 - 0.8, v0 + 3.65, v0 + 3.78, z_sof - 0.014, z_sof - 0.004)
    for pu in np.linspace(u0 + 1.2, u1 - 1.2, 4):
        B.rod(group, 'WANG_SilverAlum', (pu, v0 + 2.05, z_sof - 0.004), (pu, v0 + 2.05, z + 2.18), 0.008, 0.008, segs=8)
        B.cyl(group, 'WANG_TrofferLED', pu, v0 + 2.05, z + 1.98, z + 2.18, 0.068, segs=16)
    # Back kitchen wall + signature BURNT-ORANGE return wall behind fridge (cso_wang_photo_05.jpg!)
    B.box('IntWall', 'WANG_WhiteWall', u0 + 1.48, u1, v1 - 0.16, v1, z0_w, z1_w)
    B.box('IntWall', 'WANG_BurntOrange', u0 + 0.02, u0 + 1.47, v1 - 0.16, v1, z0_w, z1_w)
    B.box('IntWall', 'WANG_BurntOrange', u0 + 0.02, u0 + 0.16, v0 + 3.6, v1 - 0.17, z0_w, z1_w)
    B.box('IntWall', 'WANG_WhiteWall', u1 - 0.16, u1, v0 + 1.2, v1 - 0.17, z0_w, z1_w)
    # Recessed Fire Extinguisher Cabinet w/ bright red cylinder + red fire alarm strobe on right wall (cso_wang_photo_05.jpg!)
    B.box(group, 'WANG_WhiteDesk', u1 + 0.006, u1 + 0.06, v0 + 1.45, v0 + 1.85, z + 0.85, z + 1.60)
    B.cyl(group, 'WANG_RedSoffit', u1 + 0.075, v0 + 1.65, z + 0.94, z + 1.46, 0.065, segs=12)
    B.box(group, 'WANG_RedSoffit', u1 + 0.008, u1 + 0.04, v0 + 2.35, v0 + 2.48, z + 1.85, z + 2.02)
    # Glowing green EXIT signs flanking the red-soffit kitchenette corridor (cso_wang_photo_05.jpg!)
    B.box(group, 'WANG_CharcoalSteel', u0 - 0.35, u0 + 0.20, v0 + 0.55, v0 + 0.62, z_ceil - 0.36, z_ceil - 0.12)
    B.box(group, 'WANG_ExitGreen', u0 - 0.32, u0 + 0.17, v0 + 0.535, v0 + 0.548, z_ceil - 0.33, z_ceil - 0.15)
    B.box(group, 'WANG_CharcoalSteel', u1 + 0.45, u1 + 1.00, v0 + 0.40, v0 + 0.47, z_ceil - 0.36, z_ceil - 0.12)
    B.box(group, 'WANG_ExitGreen', u1 + 0.48, u1 + 0.97, v0 + 0.385, v0 + 0.398, z_ceil - 0.33, z_ceil - 0.15)
    # Glossy vibrant Mondrian mosaic tile backsplash (12mm proud of wall -> zero coplanar!)
    B.box(group, 'WANG_MondrianTile', u0 + 1.50, u1 - 0.20, v1 - 0.20, v1 - 0.172, z + 0.96, z_sof - 0.015, front_uv='-V')
    # Back lower white cabinets w/ crisp recessed door seams & silver pulls + granite counter
    B.box(group, 'WANG_WhiteDesk', u0 + 1.52, u1 - 0.22, v1 - 0.80, v1 - 0.18, z + 0.020, z + 0.875)
    for du in np.linspace(u0 + 1.75, u1 - 0.45, 7):
        B.box(group, 'WANG_SilverAlum', du - 0.012, du + 0.012, v1 - 0.83, v1 - 0.806, z + 0.58, z + 0.76)
    B.box(group, 'WANG_Granite', u0 + 1.48, u1 - 0.20, v1 - 0.86, v1 - 0.18, z + 0.882, z + 0.948)
    # Recessed Stainless Sink Basin & Gooseneck Faucet (cso_wang_photo_05.jpg!)
    B.box(group, 'WANG_Stainless', u0 + 2.45, u0 + 3.25, v1 - 0.74, v1 - 0.28, z + 0.950, z + 0.962)
    B.cyl(group, 'WANG_Stainless', u0 + 2.85, v1 - 0.24, z + 0.952, z + 1.24, 0.018, segs=10)
    B.rod(group, 'WANG_Stainless', (u0 + 2.85, v1 - 0.24, z + 1.24), (u0 + 2.85, v1 - 0.44, z + 1.26), 0.014, 0.014, segs=8)
    B.rod(group, 'WANG_Stainless', (u0 + 2.85, v1 - 0.44, z + 1.26), (u0 + 2.85, v1 - 0.46, z + 1.15), 0.012, 0.012, segs=8)
    # Detailed Stainless Refrigerator (dark recessed kickplate, split freezer/fridge doors, vertical handles!)
    B.box(group, 'WANG_CharcoalSteel', u0 + 0.34, u0 + 1.32, v1 - 0.92, v1 - 0.20, z + 0.018, z + 0.12)  # Dark kickplate
    B.box(group, 'WANG_Stainless', u0 + 0.32, u0 + 1.34, v1 - 0.95, v1 - 0.18, z + 0.125, z + 1.94)
    B.box(group, 'WANG_CharcoalSteel', u0 + 0.32, u0 + 1.34, v1 - 0.962, v1 - 0.952, z + 1.32, z + 1.34)  # Door split seam
    B.rod(group, 'WANG_SilverAlum', (u0 + 1.24, v1 - 0.985, z + 1.42), (u0 + 1.24, v1 - 0.985, z + 1.84), 0.014, 0.014, segs=8)
    B.rod(group, 'WANG_SilverAlum', (u0 + 1.24, v1 - 0.985, z + 0.65), (u0 + 1.24, v1 - 0.985, z + 1.24), 0.014, 0.014, segs=8)
    # Two Commercial Coffee/Espresso Brewers + Stainless Toaster Oven on back counter!
    B.box(group, 'WANG_CharcoalSteel', u0 + 1.58, u0 + 2.02, v1 - 0.72, v1 - 0.26, z + 0.952, z + 1.48)  # Espresso machine 1
    B.box(group, 'WANG_Stainless', u0 + 1.62, u0 + 1.98, v1 - 0.74, v1 - 0.722, z + 1.18, z + 1.42)
    B.box(group, 'WANG_CharcoalSteel', u1 - 2.15, u1 - 1.55, v1 - 0.72, v1 - 0.26, z + 0.952, z + 1.44)  # Coffee brewer 2
    B.box(group, 'WANG_Stainless', u1 - 2.05, u1 - 1.65, v1 - 0.74, v1 - 0.722, z + 0.98, z + 1.26)
    B.box(group, 'WANG_Stainless', u1 - 1.15, u1 - 0.42, v1 - 0.74, v1 - 0.26, z + 0.952, z + 1.32)     # Stainless toaster oven
    B.box(group, 'WANG_CharcoalSteel', u1 - 1.08, u1 - 0.56, v1 - 0.755, v1 - 0.742, z + 1.04, z + 1.24)
    # Front speckled granite waterfall island bar counter + 6 sleek white barstools!
    B.box(group, 'WANG_WhiteDesk', u0 + 0.96, u1 - 0.96, v0 + 1.95, v0 + 2.65, z + 0.020, z + 0.996)
    B.box(group, 'WANG_Granite', u0 + 0.82, u1 - 0.82, v0 + 1.78, v0 + 2.75, z + 1.004, z + 1.09)
    B.box(group, 'WANG_Granite', u0 + 0.82, u0 + 0.94, v0 + 1.78, v0 + 2.75, z + 0.020, z + 0.996)
    B.box(group, 'WANG_Granite', u1 - 0.94, u1 - 0.82, v0 + 1.78, v0 + 2.75, z + 0.020, z + 0.996)
    for su in np.linspace(u0 + 1.35, u1 - 1.35, 6):
        sv = v0 + 1.42
        for sx in (-0.17, 0.17):
            for sy in (-0.17, 0.17):
                B.rod(group, 'WANG_SilverAlum', (su + sx, sv + sy, z + 0.018), (su + sx * 0.85, sv + sy * 0.85, z + 0.74), 0.010, 0.010, segs=6)
        B.rod(group, 'WANG_SilverAlum', (su - 0.17, sv + 0.15, z + 0.28), (su + 0.17, sv + 0.15, z + 0.28), 0.008, 0.008, segs=6)
        B.box(group, 'WANG_WhiteDesk', su - 0.20, su + 0.20, sv - 0.18, sv + 0.18, z + 0.742, z + 0.775)
        B.box(group, 'WANG_CharcoalSteel', su - 0.18, su + 0.18, sv - 0.16, sv + 0.16, z + 0.778, z + 0.794)  # Dark seat pad!
        B.box(group, 'WANG_WhiteDesk', su - 0.19, su + 0.19, sv - 0.20, sv - 0.165, z + 0.78, z + 1.07)


def add_mediascape_alcove(B, cu, cv, z, z_ceil, group='IntFurn'):
    """MUSEUM-GRADE MediaScape Collaborative Huddle Alcove (cso_wang_photo_03.jpg!):
    Anodized-aluminum overhead portal frame, white demountable walls w/ clear glass clerestory transoms,
    stocked white/red cubby shelves w/ books & magazines, adjacent glass-fronted office corridor w/ green EXIT signs,
    teardrop table w/ power puck, grounded dual LCD screens, and 6 smooth-backed orange footring stools!
    """
    z0_w, z1_w = z + 0.008, z_ceil - 0.010
    z_cl = z + 2.48
    # White demountable back (+V) & west (-U) walls topped by clear glass clerestory transoms (cso_wang_photo_03.jpg!)
    B.box('IntWall', 'WANG_WhiteWall', cu - 2.35, cu + 2.35, cv + 1.65, cv + 1.79, z0_w, z_cl - 0.02)
    B.box('IntWall', 'WANG_SilverAlum', cu - 2.35, cu + 2.35, cv + 1.64, cv + 1.80, z_cl - 0.01, z_cl + 0.05)
    B.box('IntWall', 'WANG_SilverAlum', cu - 2.35, cu + 2.35, cv + 1.64, cv + 1.80, z1_w - 0.06, z1_w)
    B.box('IntWall', 'WANG_IntGlass', cu - 2.28, cu + 2.28, cv + 1.70, cv + 1.73, z_cl + 0.06, z1_w - 0.07)
    B.box('IntWall', 'WANG_WhiteWall', cu - 2.45, cu - 2.31, cv - 2.00, cv + 1.63, z0_w, z_cl - 0.02)
    B.box('IntWall', 'WANG_SilverAlum', cu - 2.46, cu - 2.30, cv - 2.00, cv + 1.63, z_cl - 0.01, z_cl + 0.05)
    B.box('IntWall', 'WANG_SilverAlum', cu - 2.46, cu - 2.30, cv - 2.00, cv + 1.63, z1_w - 0.06, z1_w)
    B.box('IntWall', 'WANG_IntGlass', cu - 2.39, cu - 2.36, cv - 1.92, cv + 1.56, z_cl + 0.06, z1_w - 0.07)
    # Dark rubber cove baseboards along demountable alcove walls
    B.box('IntWall', 'WANG_CharcoalSteel', cu - 2.30, cu + 2.30, cv + 1.625, cv + 1.645, z + 0.004, z + 0.11)
    B.box('IntWall', 'WANG_CharcoalSteel', cu - 2.305, cu - 2.285, cv - 1.98, cv + 1.62, z + 0.004, z + 0.11)
    # Anodized-aluminum overhead structural portal frame + side return beam (cso_wang_photo_03.jpg!)
    B.box(group, 'WANG_SilverAlum', cu - 2.30, cu - 2.20, cv - 2.02, cv - 1.92, z0_w, z1_w)
    B.box(group, 'WANG_SilverAlum', cu + 2.20, cu + 2.30, cv - 2.02, cv - 1.92, z0_w, z1_w)
    B.box(group, 'WANG_SilverAlum', cu + 0.50, cu + 0.60, cv - 2.02, cv - 1.92, z0_w, z1_w)  # Mid shelf vertical post!
    B.box(group, 'WANG_SilverAlum', cu - 2.20, cu + 2.20, cv - 2.02, cv - 1.92, z1_w - 0.15, z1_w - 0.01)
    B.box(group, 'WANG_SilverAlum', cu + 2.20, cu + 2.30, cv - 1.91, cv + 1.63, z1_w - 0.15, z1_w - 0.01)
    # White & Crimson-Red Modular Open Cubby Shelves stocked with colorful books & magazines!
    book_cols = ('WANG_DeepNavy', 'WANG_CharcoalSteel', 'WANG_RoyalBlue', 'WANG_PurdueGold', 'WANG_WhiteDesk')
    for si, sz in enumerate((z + 0.35, z + 0.98, z + 1.62)):
        B.box(group, 'WANG_WhiteDesk', cu + 0.62, cu + 2.18, cv - 2.15, cv - 1.75, sz, sz + 0.04)
        B.box(group, 'WANG_WhiteDesk', cu + 0.62, cu + 2.18, cv - 2.15, cv - 1.75, sz + 0.42, sz + 0.46)
        B.box(group, 'WANG_WhiteDesk', cu + 0.62, cu + 0.66, cv - 2.15, cv - 1.75, sz + 0.042, sz + 0.418)
        B.box(group, 'WANG_WhiteDesk', cu + 2.14, cu + 2.18, cv - 2.15, cv - 1.75, sz + 0.042, sz + 0.418)
        B.box(group, 'WANG_RedSoffit', cu + 1.18, cu + 1.68, cv - 2.10, cv - 1.80, sz + 0.046, sz + 0.414)
        # Books & magazines resting cleanly on the white shelves!
        B.box(group, book_cols[si % len(book_cols)], cu + 0.72, cu + 1.10, cv - 2.08, cv - 1.82, sz + 0.045, sz + 0.10)
        B.box(group, book_cols[(si + 2) % len(book_cols)], cu + 1.74, cu + 2.08, cv - 2.06, cv - 1.84, sz + 0.045, sz + 0.09)
    # Glowing green EXIT sign on adjacent glazed corridor frame (cso_wang_photo_03.jpg right!)
    B.box(group, 'WANG_CharcoalSteel', cu + 2.65, cu + 3.15, cv + 1.60, cv + 1.68, z_ceil - 0.36, z_ceil - 0.14)
    B.box(group, 'WANG_ExitGreen', cu + 2.68, cu + 3.12, cv + 1.585, cv + 1.598, z_ceil - 0.33, z_ceil - 0.17)
    # Teardrop/oval white high-top MediaScape table + power puck + floor-grounded MediaScape dual screen column!
    B.cyl(group, 'WANG_WhiteDesk', cu - 0.25, cv + 0.05, z + 0.96, z + 1.01, 1.06, segs=28)
    B.box(group, 'WANG_SilverAlum', cu - 0.45, cu - 0.05, cv + 0.45, cv + 0.75, z + 1.012, z + 1.028)  # MediaScape puck!
    B.cyl(group, 'WANG_SilverAlum', cu - 0.25, cv + 0.05, z + 0.006, z + 0.956, 0.09, segs=14)
    B.box(group, 'WANG_SilverAlum', cu - 0.85, cu + 0.35, cv + 1.32, cv + 1.52, z + 0.006, z + 1.12)
    B.box(group, 'WANG_SilverAlum', cu - 1.12, cu + 0.62, cv + 1.32, cv + 1.46, z + 1.125, z + 1.94)
    for du in (-0.42, 0.38):
        B.box(group, 'WANG_CharcoalSteel', cu + du - 0.36, cu + du + 0.36, cv + 1.25, cv + 1.31, z + 1.20, z + 1.84)
        B.box(group, 'WANG_MonitorScreen', cu + du - 0.33, cu + du + 0.33, cv + 1.23, cv + 1.246, z + 1.23, z + 1.81)
    for ang in (200, 235, 270, 305, 340, 165):
        r = math.radians(ang)
        add_mediascape_stool(B, cu - 0.25 + math.cos(r) * 1.38, cv + 0.05 + math.sin(r) * 1.38, z, ang - 90.0, group)


def add_restroom_and_elevator_core(B, z, z_ceil, side='NW', group='IntCore'):
    """Complete tiled M/W Restrooms + Framed Brushed-Metal Elevators w/ Floor Indicators & Call Buttons (Wang_plans4..8.jpg)."""
    z0_w, z1_w = z + 0.008, z_ceil - 0.010
    if side == 'NW':
        B.box(group, 'WANG_BeigeTile', 27.08, 34.42, 14.58, 21.92, z + 0.003, z + 0.015)
        B.box(group, 'WANG_WhiteWall', 27.0, 34.5, 14.5, 14.66, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 27.0, 34.5, 18.2, 18.36, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 27.0, 34.5, 21.84, 22.0, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 34.34, 34.5, 14.67, 21.83, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 27.0, 27.16, 15.8, 18.19, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 27.0, 27.16, 19.6, 21.83, z0_w, z1_w)
        B.box(group, 'WANG_Oak', 27.02, 27.12, 14.72, 15.72, z + 0.012, z + 2.25)
        B.box(group, 'WANG_Oak', 27.02, 27.12, 18.42, 19.52, z + 0.012, z + 2.25)
        for bv in (14.7, 18.4):
            B.box('IntFurn', 'WANG_Granite', 27.4, 28.1, bv + 0.8, bv + 3.0, z + 0.82, z + 0.88)
            B.box('IntFurn', 'WANG_Stainless', 27.20, 27.25, bv + 0.9, bv + 2.9, z + 1.15, z + 2.02)
            for su in (30.2, 31.6, 33.0):
                B.box('IntFurn', 'WANG_CharcoalSteel', su, su + 0.04, bv + 1.4, bv + 3.1, z + 0.25, z + 1.95)
                B.box('IntFurn', 'WANG_WhiteDesk', su + 0.45, su + 0.95, bv + 2.4, bv + 2.9, z + 0.018, z + 0.44)
        # Twin Passenger Elevators opening cleanly east (+U) into Central 4-Story Atrium w/ framed portals, floor displays & call plate!
        B.box(group, 'WANG_WhiteWall', 39.2, 43.3, 14.6, 14.76, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 39.2, 43.3, 21.34, 21.5, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 39.2, 39.36, 14.77, 21.33, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 39.37, 43.3, 17.95, 18.11, z0_w, z1_w)
        # Clean Atrium-facing elevator lobby front wall (with punched portals around the 2 doors!)
        B.box(group, 'WANG_WhiteWall', 43.18, 43.32, 14.77, 15.46, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 43.18, 43.32, 17.24, 18.76, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 43.18, 43.32, 20.54, 21.33, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 43.18, 43.32, 15.46, 17.24, z + 2.42, z1_w)
        B.box(group, 'WANG_WhiteWall', 43.18, 43.32, 18.76, 20.54, z + 2.42, z1_w)
        B.box(group, 'WANG_Terrazzo', 39.38, 43.16, 14.78, 17.93, z + 0.016, z + 0.08)
        B.box(group, 'WANG_Terrazzo', 39.38, 43.16, 18.13, 21.32, z + 0.016, z + 0.08)
        for ev0, ev1 in [(15.60, 17.10), (18.90, 20.40)]:
            evm = 0.5 * (ev0 + ev1)
            # Brushed charcoal jamb & transom portal frame
            B.box(group, 'WANG_CharcoalSteel', 43.22, 43.38, ev0 - 0.12, ev0 - 0.01, z0_w, z + 2.40)
            B.box(group, 'WANG_CharcoalSteel', 43.22, 43.38, ev1 + 0.01, ev1 + 0.12, z0_w, z + 2.40)
            B.box(group, 'WANG_CharcoalSteel', 43.22, 43.38, ev0 - 0.12, ev1 + 0.12, z + 2.30, z + 2.41)
            # Split sliding brushed-stainless elevator doors + glowing digital floor indicator above!
            B.box(group, 'WANG_Stainless', 43.24, 43.31, ev0, evm - 0.012, z + 0.02, z + 2.29)
            B.box(group, 'WANG_Stainless', 43.24, 43.31, evm + 0.012, ev1, z + 0.02, z + 2.29)
            B.box(group, 'WANG_CharcoalSteel', 43.33, 43.37, evm - 0.24, evm + 0.24, z + 2.52, z + 2.74)
            B.box(group, 'WANG_ExitGreen', 43.372, 43.382, evm - 0.14, evm + 0.14, z + 2.57, z + 2.69)
        # Center brushed-stainless elevator call-button station between doors!
        B.box(group, 'WANG_Stainless', 43.33, 43.36, 17.88, 18.12, z + 1.02, z + 1.34)
        B.box(group, 'WANG_TrofferLED', 43.362, 43.372, 17.97, 18.03, z + 1.14, z + 1.24)
    else:
        B.box(group, 'WANG_BeigeTile', 71.08, 76.42, 13.58, 21.92, z + 0.003, z + 0.015)
        B.box(group, 'WANG_WhiteWall', 71.0, 76.5, 13.5, 13.66, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 71.0, 76.5, 17.7, 17.86, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 71.0, 76.5, 21.84, 22.0, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 76.34, 76.5, 13.67, 21.83, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 71.0, 71.16, 14.8, 17.69, z0_w, z1_w)
        B.box(group, 'WANG_WhiteWall', 71.0, 71.16, 19.0, 21.83, z0_w, z1_w)
        B.box(group, 'WANG_Oak', 71.02, 71.12, 13.72, 14.72, z + 0.012, z + 2.25)
        B.box(group, 'WANG_Oak', 71.02, 71.12, 17.92, 18.92, z + 0.012, z + 2.25)
        for bv in (13.7, 17.9):
            B.box('IntFurn', 'WANG_Granite', 71.4, 72.1, bv + 1.0, bv + 3.4, z + 0.82, z + 0.88)
            B.box('IntFurn', 'WANG_Stainless', 71.20, 71.25, bv + 1.1, bv + 3.3, z + 1.15, z + 2.02)
            for su in (73.4, 74.8):
                B.box('IntFurn', 'WANG_CharcoalSteel', su, su + 0.04, bv + 1.4, bv + 3.5, z + 0.25, z + 1.95)
                B.box('IntFurn', 'WANG_WhiteDesk', su + 0.45, su + 0.95, bv + 2.5, bv + 3.0, z + 0.018, z + 0.44)


def add_ceiling_troffers(B, u0, u1, v0, v1, z_ceil, su=4.8, sv=4.6, skip_boxes=(), group='IntCeil'):
    """Recessed 2x4 LED ceiling troffers + 2x2 louvered HVAC supply diffusers strictly disjoint >=10mm from walls & ceilings!"""
    def in_skip(u, v):
        return any((a0 - 0.85) < u < (a1 + 0.85) and (b0 - 0.55) < v < (b1 + 0.55) for a0, a1, b0, b1 in skip_boxes)
    u = u0 + 2.2
    iu = 0
    while u < u1 - 1.6:
        v = v0 + 2.2
        iv = 0
        while v < v1 - 1.6:
            if not in_skip(u, v):
                # Troffer bezel z_ceil-0.028..z_ceil-0.018 (cleanly 8mm below wall top z_ceil-0.010 -> ZERO coplanar overlaps!)
                B.box(group, 'WANG_SilverAlum', u - 0.64, u + 0.64, v - 0.34, v + 0.34, z_ceil - 0.028, z_ceil - 0.018)
                B.box(group, 'WANG_TrofferLED', u - 0.58, u + 0.58, v - 0.28, v + 0.28, z_ceil - 0.036, z_ceil - 0.030)
                # Square 2x2 louvered HVAC ceiling supply diffuser offset midway between troffers!
                if (iu + iv) % 2 == 0 and (u + 0.5 * su) < u1 - 1.4 and not in_skip(u + 0.5 * su, v):
                    du = u + 0.5 * su
                    B.box(group, 'WANG_SilverAlum', du - 0.30, du + 0.30, v - 0.30, v + 0.30, z_ceil - 0.026, z_ceil - 0.018)
                    B.box(group, 'WANG_CharcoalSteel', du - 0.22, du + 0.22, v - 0.22, v + 0.22, z_ceil - 0.031, z_ceil - 0.027)
            v += sv
            iv += 1
        u += su
        iu += 1


def add_switchback_stair(B, u0, u1, v0, v1, levels, open_east_glass=False, group='IntStair'):
    """Clean multi-story switchback steel/terrazzo staircase strictly inset inside stairwell shafts (ZERO wall/step coplanar overlap!)."""
    vm = 0.5 * (v0 + v1)
    u_land = u1 - 1.35
    u_run0 = u0 + 1.25
    v_in0 = v0 + (0.08 if open_east_glass else 0.16)
    v_in1 = v1 - (0.08 if open_east_glass else 0.16)
    u_in1 = u1 - (0.08 if open_east_glass else 0.16)
    for idx in range(len(levels) - 1):
        za, zb = levels[idx], levels[idx + 1]
        zm = 0.5 * (za + zb)
        B.box(group, 'WANG_Terrazzo', u_land, u_in1, v_in0 + 0.015, v_in1 - 0.015, zm - 0.15, zm - 0.008)
        n_st = 11
        for s in range(n_st):
            t0, t1 = s / n_st, (s + 1) / n_st
            z_lo1 = max(0.016, za + t0 * (zm - za) - 0.125)
            z_hi1 = za + t1 * (zm - za) - 0.008
            if s == 0:
                z_lo1 = max(z_lo1, za + 0.012)
            B.box(group, 'WANG_Terrazzo', u_run0 + t0 * (u_land - u_run0), u_run0 + t1 * (u_land - u_run0),
                  v_in0 + 0.015, vm - 0.125, z_lo1, z_hi1)
            B.box(group, 'WANG_Terrazzo', u_land - t1 * (u_land - u_run0), u_land - t0 * (u_land - u_run0),
                  vm + 0.125, v_in1 - 0.015, max(0.016, zm + t0 * (zb - zm) - 0.114), zm + t1 * (zb - zm) - 0.012)
        # Monolithic smooth sloped white underside soffits inset cleanly inside flights (ZERO step/soffit coplanar overlap!)
        B.sloped_u(group, 'WANG_WhiteWall', u_run0 + 0.01, u_land - 0.01, v_in0 + 0.025, vm - 0.135, max(0.018, za - 0.22), max(0.026, za - 0.145), zm - 0.22, zm - 0.145)
        B.sloped_u(group, 'WANG_WhiteWall', u_run0 + 0.01, u_land - 0.01, vm + 0.135, v_in1 - 0.025, zb - 0.22, zb - 0.145, zm - 0.22, zm - 0.145)
        B.sloped_u(group, 'WANG_SilverAlum', u_run0, u_land, vm - 0.115, vm - 0.065, max(0.018, za - 0.19), za + 0.04, zm - 0.19, zm + 0.04)
        B.sloped_u(group, 'WANG_SilverAlum', u_run0, u_land, vm + 0.065, vm + 0.115, zb - 0.19, zb + 0.04, zm - 0.19, zm + 0.04)
        B.rod(group, 'WANG_Stainless', (u_run0, vm - 0.09, za + 0.94), (u_land, vm - 0.09, zm + 0.94), 0.018, 0.018, segs=8)
        B.rod(group, 'WANG_Stainless', (u_land, vm + 0.09, zm + 0.94), (u_run0, vm + 0.09, zb + 0.94), 0.018, 0.018, segs=8)
        if not open_east_glass:
            B.box(group, 'WANG_WhiteWall', u0, u1, v0, v0 + 0.14, za + 0.008, zb - 0.012)
            B.box(group, 'WANG_WhiteWall', u0, u1, v1 - 0.14, v1, za + 0.008, zb - 0.012)
            B.box(group, 'WANG_WhiteWall', u1 - 0.14, u1, v0 + 0.15, v1 - 0.15, za + 0.008, zb - 0.012)
            B.box(group, 'WANG_Oak', u0 + 0.02, u0 + 0.12, v0 + 0.25, v0 + 1.25, za + 0.012, za + 2.25)
    # Also enclose the top-floor (L4) arrival stairwell shaft cleanly so plan_L4_cutaway has full enclosed shafts!
    if not open_east_glass and levels[-1] >= Z_L4 - 0.05:
        zt0, zt1 = Z_L4 + 0.008, Z_CEIL_L4 - 0.010
        B.box(group, 'WANG_WhiteWall', u0, u1, v0, v0 + 0.14, zt0, zt1)
        B.box(group, 'WANG_WhiteWall', u0, u1, v1 - 0.14, v1, zt0, zt1)
        B.box(group, 'WANG_WhiteWall', u1 - 0.14, u1, v0 + 0.15, v1 - 0.15, zt0, zt1)
        B.box(group, 'WANG_Oak', u0 + 0.02, u0 + 0.12, v0 + 0.25, v0 + 1.25, Z_L4 + 0.012, Z_L4 + 2.25)


# ---------------------------------------------------------------------------
# Complete 4-Floor Walkable Interior & Monumental 4-Story Atrium Builder
# ---------------------------------------------------------------------------
def build_interior(B):
    V_IN_SW = 2.82
    V_IN_NE = 32.98

    # =========================================================================
    # 0. MONUMENTAL 4-STORY CENTRAL ATRIUM (U = 43.45 .. 60.25, V = 0.80 .. 35.05)
    # =========================================================================
    B.box('IntFloorL1', 'WANG_Terrazzo', 43.45, 60.25, 0.78, 35.08, 0.008, Z_L1)
    # Warm-oak vertical architectural slat accent panels strictly on interior Atrium piers (V=5.2..12.4 -> >=2.0m clear of glass hyphens!)
    for au in (43.54, 60.12):
        for sv in np.linspace(5.2, 12.4, 12):
            B.box('IntAtrium', 'WANG_Oak', au, au + 0.075, sv - 0.065, sv + 0.065, Z_L1 + 0.02, 15.40)
    # Clean Architectural Ceiling Ribs + Glowing Linear Pendant Bars across Atrium Ceiling (below Z_CEIL_L4!)
    for av in (6.5, 13.0, 19.5, 25.0):
        B.box('IntAtrium', 'WANG_SilverAlum', 43.65, 60.05, av - 0.12, av + 0.12, Z_CEIL_L4 - 0.28, Z_CEIL_L4 - 0.03)
        for k in range(16):
            a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
            B.rod('IntAtrium', 'WANG_TrofferLED',
                  (51.85 + 1.8 * math.cos(a0), av, 14.70), (51.85 + 1.8 * math.cos(a1), av, 14.70), 0.045, 0.045, segs=6)
    # Curved Oak & Granite Atrium Reception / Information Desk + Modern Atrium Lounge Cafe Clusters!
    B.cyl('IntAtrium', 'WANG_OakGrain', 55.2, 13.5, Z_L1 + 0.004, Z_L1 + 1.05, 1.45, segs=28)
    B.cyl('IntAtrium', 'WANG_Granite', 55.2, 13.5, Z_L1 + 1.055, Z_L1 + 1.12, 1.52, segs=28)
    for cu, cv in [(48.2, 10.5), (48.2, 16.5), (55.2, 20.5), (49.5, 23.5), (54.5, 8.0)]:
        add_round_cafe_set(B, cu, cv, Z_L1)
    # L1 Right Atrium Wall (U=60.18): Glazed Silver-Aluminum Retail/ECE Storefronts & Backlit Display Cases (ZERO blank drywall!)
    B.box('IntWall', 'WANG_WhiteWall', 60.18, 60.32, 12.80, 13.80, Z_L1 + 0.008, Z_CEIL_L1 - 0.010)
    B.box('IntWall', 'WANG_WhiteWall', 60.18, 60.32, 24.40, 25.48, Z_L1 + 0.008, Z_CEIL_L1 - 0.010)
    for mv in (13.84, 16.50, 19.10, 21.70, 24.36):
        B.box('IntAtrium', 'WANG_SilverAlum', 60.18, 60.28, mv - 0.035, mv + 0.035, Z_L1 + 0.008, Z_CEIL_L1 - 0.012)
    B.box('IntAtrium', 'WANG_SilverAlum', 60.18, 60.28, 13.88, 24.32, Z_CEIL_L1 - 0.12, Z_CEIL_L1 - 0.012)
    B.box('IntAtrium', 'WANG_SilverAlum', 60.18, 60.28, 13.88, 24.32, Z_L1 + 2.40, Z_L1 + 2.46)
    for pa, pb in [(13.88, 16.46), (16.54, 19.06), (19.14, 21.66), (21.74, 24.32)]:
        B.box('IntAtrium', 'WANG_IntGlass', 60.22, 60.245, pa, pb, Z_L1 + 0.05, Z_L1 + 2.39)
        B.box('IntAtrium', 'WANG_IntGlass', 60.22, 60.245, pa, pb, Z_L1 + 2.47, Z_CEIL_L1 - 0.13)
    B.rod('IntAtrium', 'WANG_Stainless', (60.14, 17.65, Z_L1 + 0.88), (60.14, 17.65, Z_L1 + 1.48), 0.014, 0.014, segs=6)
    B.rod('IntAtrium', 'WANG_Stainless', (60.14, 17.95, Z_L1 + 0.88), (60.14, 17.95, Z_L1 + 1.48), 0.014, 0.014, segs=6)
    B.box('IntAtrium', 'WANG_PurdueGold', 60.05, 60.16, 12.85, 13.75, Z_L1 + 1.05, Z_L1 + 2.15)  # Backlit ECE showcase on solid pier
    B.box('IntAtrium', 'WANG_DeepNavy', 60.02, 60.048, 12.95, 13.65, Z_L1 + 1.15, Z_L1 + 2.05)

    # 3 Dramatic Pedestrian Skybridges + Continuous Framed Atrium Balconies on Levels 2, 3 & 4!
    for zl, zc_below in [(Z_L2, Z_CEIL_L1), (Z_L3, Z_CEIL_L2), (Z_L4, Z_CEIL_L3)]:
        B.box('IntCeilDeck', 'WANG_CeilingTile', 43.48, 60.22, 25.54, 30.16, zc_below, zc_below + 0.075)
        B.box('IntAtrium', 'WANG_Terrazzo', 43.48, 60.22, 25.52, 30.18, zc_below + 0.090, zl - 0.008)
        # Structural charcoal-steel edge I-beams & fascia trim on BOTH sides of every NE skybridge!
        B.box('IntAtrium', 'WANG_CharcoalSteel', 43.46, 60.24, 25.36, 25.50, zc_below - 0.02, zl + 0.04)
        B.box('IntAtrium', 'WANG_CharcoalSteel', 43.46, 60.24, 30.20, 30.34, zc_below - 0.02, zl + 0.04)
        B.box('IntAtrium', 'WANG_SilverAlum', 43.47, 60.23, 25.33, 25.352, zc_below + 0.06, zl - 0.04)
        B.box('IntAtrium', 'WANG_SilverAlum', 43.47, 60.23, 30.348, 30.37, zc_below + 0.06, zl - 0.04)
        for bv in (25.43, 30.27):
            B.box('IntAtrium', 'WANG_IntGlass', 43.52, 60.18, bv - 0.007, bv + 0.007, zl + 0.048, zl + 1.072)
            B.box('IntAtrium', 'WANG_Stainless', 43.50, 60.20, bv - 0.035, bv + 0.035, zl + 1.08, zl + 1.13)
            for pu in np.linspace(43.8, 59.9, 8):
                B.box('IntAtrium', 'WANG_Stainless', pu - 0.025, pu + 0.025, bv - 0.03, bv + 0.03, zl + 0.045, zl + 1.075)
        # SE Atrium Overlook Continuous Glass Guardrail + Posts along U=60.22 (V=13.0..25.35)
        B.box('IntAtrium', 'WANG_CharcoalSteel', 60.14, 60.30, 13.00, 25.34, zc_below - 0.02, zl + 0.04)
        B.box('IntAtrium', 'WANG_IntGlass', 60.218, 60.232, 13.02, 25.34, zl + 0.048, zl + 1.072)
        B.box('IntAtrium', 'WANG_Stainless', 60.19, 60.26, 13.00, 25.36, zl + 1.08, zl + 1.13)
        for pv in np.linspace(13.2, 25.1, 6):
            B.box('IntAtrium', 'WANG_Stainless', 60.19, 60.26, pv - 0.025, pv + 0.025, zl + 0.045, zl + 1.075)
        # NW Atrium Elevator Lobby Balcony w/ Continuous Glass Guardrails + Handrails along East & South Return Edges!
        B.box('IntCeilDeck', 'WANG_CeilingTile', 43.48, 46.18, 13.02, 25.34, zc_below, zc_below + 0.075)
        B.box('IntAtrium', 'WANG_Terrazzo', 43.48, 46.18, 13.07, 25.34, zc_below + 0.090, zl - 0.008)
        B.box('IntAtrium', 'WANG_CharcoalSteel', 46.08, 46.22, 12.98, 25.36, zc_below - 0.02, zl + 0.04)
        B.box('IntAtrium', 'WANG_CharcoalSteel', 43.46, 46.07, 12.96, 13.06, zc_below - 0.02, zl + 0.04)
        B.box('IntAtrium', 'WANG_IntGlass', 46.143, 46.157, 13.04, 25.34, zl + 0.048, zl + 1.072)
        B.box('IntAtrium', 'WANG_Stainless', 46.115, 46.185, 13.00, 25.38, zl + 1.08, zl + 1.13)
        for pv in np.linspace(13.2, 25.1, 6):
            B.box('IntAtrium', 'WANG_Stainless', 46.115, 46.185, pv - 0.025, pv + 0.025, zl + 0.045, zl + 1.075)
        # South balcony return guardrail closing elevator lobby overhang cleanly!
        B.box('IntAtrium', 'WANG_IntGlass', 43.52, 46.12, 13.018, 13.032, zl + 0.048, zl + 1.072)
        B.box('IntAtrium', 'WANG_Stainless', 43.50, 46.14, 12.99, 13.06, zl + 1.08, zl + 1.13)

    # =========================================================================
    # 1. LEVEL 1 (Z = 0.14 .. 4.20 m, Wang_plans4.jpg)
    # =========================================================================
    B.box('IntFloorL1', 'WANG_Terrazzo', 0.48, 43.42, V_IN_SW, V_IN_NE, 0.008, Z_L1)
    B.box('IntFloorL1', 'WANG_LabFloor', 60.28, 103.20, V_IN_SW, V_IN_NE, 0.008, Z_L1)
    # 1a. NW Wing L1: Complete PEFCU Credit Union + Stocked Purdue Bookstore + Espresso Coffee Shop!
    B.box('IntWall', 'WANG_WhiteWall', 13.70, 13.86, V_IN_SW + 0.04, 22.0, Z_L1 + 0.008, Z_CEIL_L1 - 0.010)
    B.box('IntWall', 'WANG_WhiteWall', 13.90, 26.85, 22.05, 22.21, Z_L1 + 0.008, Z_CEIL_L1 - 0.010)
    # PEFCU Credit Union (U=0.8..13.6): Teller Counter w/ 3 POS monitors, 2 Glass Banking Offices, Waiting Lounge, ATM!
    B.box('IntFurn', 'WANG_OakGrain', 3.5, 11.8, 10.6, 11.4, Z_L1 + 0.004, Z_L1 + 1.05)
    B.box('IntFurn', 'WANG_Granite', 3.4, 11.9, 10.5, 11.5, Z_L1 + 1.055, Z_L1 + 1.12)
    for tu in (5.0, 7.6, 10.2):
        B.box('IntFurn', 'WANG_CharcoalSteel', tu - 0.24, tu + 0.24, 11.15, 11.20, Z_L1 + 1.15, Z_L1 + 1.48)
        B.box('IntFurn', 'WANG_MonitorScreen', tu - 0.22, tu + 0.22, 11.205, 11.215, Z_L1 + 1.17, Z_L1 + 1.46)
        add_ergonomic_chair(B, tu, 12.2, Z_L1, 0.0, 'WANG_BlackMesh', 'WANG_CharcoalSteel')
    add_chartreuse_lounge_pair(B, 5.2, 6.2, Z_L1, 180.0)
    add_chartreuse_lounge_pair(B, 10.0, 6.2, Z_L1, 180.0)
    add_glass_faculty_office(B, 1.0, 6.8, 22.8, 28.5, Z_L1, Z_CEIL_L1, glass_side='-V')
    add_glass_faculty_office(B, 6.9, 12.8, 22.8, 28.5, Z_L1, Z_CEIL_L1, glass_side='-V')
    add_conference_room_set(B, 6.8, 17.2, Z_L1, length=4.2, width=1.4, along='U')
    # Purdue Bookstore (U=14.2..42.0, V=3.5..20.5): 6 Stocked Walnut Book/Merchandise Aisles + Checkout w/ 3 POS + Display Tables!
    b_cols = ('WANG_PurdueGold', 'WANG_DeepNavy', 'WANG_RedSoffit', 'WANG_RoyalBlue', 'WANG_WhiteDesk')
    for bi, su in enumerate((16.5, 20.5, 24.5, 28.5, 32.5, 36.5)):
        B.box('IntFurn', 'WANG_Walnut', su - 0.36, su + 0.36, 5.2, 12.8, Z_L1 + 0.004, Z_L1 + 1.65)
        for sz in (Z_L1 + 0.42, Z_L1 + 0.84, Z_L1 + 1.26):
            B.box('IntFurn', b_cols[bi % len(b_cols)], su - 0.42, su - 0.37, 5.5, 12.5, sz, sz + 0.28)
            B.box('IntFurn', b_cols[(bi + 2) % len(b_cols)], su + 0.37, su + 0.42, 5.5, 12.5, sz, sz + 0.28)
    B.box('IntFurn', 'WANG_OakGrain', 18.0, 24.8, 16.0, 16.8, Z_L1 + 0.004, Z_L1 + 0.96)
    B.box('IntFurn', 'WANG_Granite', 17.9, 24.9, 15.9, 16.9, Z_L1 + 0.965, Z_L1 + 1.02)
    for pu in (19.5, 21.4, 23.3):
        B.box('IntFurn', 'WANG_CharcoalSteel', pu - 0.22, pu + 0.22, 16.3, 16.4, Z_L1 + 1.05, Z_L1 + 1.38)
    # Coffee Shop (U=15.0..42.0, V=22.0..32.5): Espresso Bar w/ Machine, Pastry Display Case, Menu Board & 7 Cafe Sets!
    B.box('IntFurn', 'WANG_Walnut', 20.0, 29.8, 22.8, 23.7, Z_L1 + 0.004, Z_L1 + 1.02)
    B.box('IntFurn', 'WANG_Granite', 19.9, 29.9, 22.7, 23.8, Z_L1 + 1.025, Z_L1 + 1.09)
    B.box('IntFurn', 'WANG_Stainless', 21.5, 23.0, 22.9, 23.5, Z_L1 + 1.095, Z_L1 + 1.62)  # Espresso machine
    B.box('IntFurn', 'WANG_IntGlass', 25.0, 27.6, 22.9, 23.6, Z_L1 + 1.095, Z_L1 + 1.58)   # Pastry display case
    B.box('IntFurn', 'WANG_CharcoalSteel', 21.0, 28.8, 21.02, 21.08, Z_L1 + 1.65, Z_L1 + 2.55)  # Menu board
    for cu, cv in [(17.0, 27.5), (21.5, 28.0), (26.0, 28.0), (30.5, 28.0), (35.0, 28.0), (39.5, 28.0), (34.5, 24.5)]:
        add_round_cafe_set(B, cu, cv, Z_L1)

    # 1b. SE Wing L1: Conference + Partitioned NE High-Speed Machines/Vehicle/Energy Labs + Detailed SE Power Electronics Labs + 5 Grad Bays!
    B.box('IntWall', 'WANG_WhiteWall', 60.4, 102.0, 22.8, 22.96, Z_L1 + 0.008, Z_CEIL_L1 - 0.010)
    B.box('IntWall', 'WANG_WhiteWall', 77.2, 77.36, 3.2, 22.7, Z_L1 + 0.008, Z_CEIL_L1 - 0.010)
    B.box('IntWall', 'WANG_WhiteWall', 95.5, 95.66, 3.2, 22.7, Z_L1 + 0.008, Z_CEIL_L1 - 0.010)
    # Partition walls dividing NE ECE Labs into 3 distinct specialized lab bays (aligned strictly to solid brick piers!)
    for pu in (70.54, 83.38, 96.22):
        B.box('IntWall', 'WANG_WhiteWall', pu - 0.07, pu + 0.07, 23.02, V_IN_NE - 0.04, Z_L1 + 0.008, Z_CEIL_L1 - 0.010)
    add_conference_room_set(B, 65.5, 16.5, Z_L1, length=5.2, width=1.6, along='V')
    # SE ECE Power Electronics Lab (U=77.5..95.4, V=3.2..22.7): 9 Detailed Oscilloscope Benches + Perimeter Test Racks + Whiteboards + Safety Cabinets!
    B.box('IntFurn', 'WANG_Whiteboard', 77.38, 77.42, 7.5, 16.5, Z_L1 + 1.05, Z_L1 + 2.25)
    B.box('IntFurn', 'WANG_Whiteboard', 81.5, 91.5, 22.74, 22.78, Z_L1 + 1.05, Z_L1 + 2.25)
    B.box('IntFurn', 'WANG_PurdueGold', 77.45, 78.55, 21.8, 22.72, Z_L1 + 0.008, Z_L1 + 1.85)  # Yellow flammables safety cabinet
    B.box('IntFurn', 'WANG_RedSoffit', 78.75, 79.85, 21.8, 22.72, Z_L1 + 0.008, Z_L1 + 1.85)   # Red safety cabinet
    for ru in (94.3,):
        for rv in (6.5, 11.5, 16.5):
            B.box('IntFurn', 'WANG_CharcoalSteel', ru, ru + 0.95, rv - 0.55, rv + 0.55, Z_L1 + 0.008, Z_L1 + 2.05)  # Tall instrument rack
            B.box('IntFurn', 'WANG_SilverAlum', ru - 0.02, ru, rv - 0.45, rv + 0.45, Z_L1 + 0.85, Z_L1 + 1.85)
    for lu in (80.5, 86.0, 91.2):
        for lv in (7.5, 14.0, 19.2):
            for dx in (-1.50, 1.50):
                for dy in (-0.56, 0.56):
                    B.box('IntFurn', 'WANG_CharcoalSteel', lu + dx - 0.04, lu + dx + 0.04, lv + dy - 0.04, lv + dy + 0.04, Z_L1 + 0.004, Z_L1 + 0.86)
            B.box('IntFurn', 'WANG_CharcoalSteel', lu - 1.52, lu + 1.52, lv - 0.54, lv + 0.54, Z_L1 + 0.22, Z_L1 + 0.26)
            B.box('IntFurn', 'WANG_EpoxyBlack', lu - 1.65, lu + 1.65, lv - 0.70, lv + 0.70, Z_L1 + 0.862, Z_L1 + 0.92)
            B.box('IntFurn', 'WANG_CharcoalSteel', lu - 1.30, lu - 0.35, lv - 0.25, lv + 0.28, Z_L1 + 0.925, Z_L1 + 1.46)
            B.box('IntFurn', 'WANG_SilverAlum', lu - 1.24, lu - 0.41, lv - 0.27, lv - 0.24, Z_L1 + 0.98, Z_L1 + 1.40)
            B.box('IntFurn', 'WANG_MonitorScreen', lu - 1.18, lu - 0.72, lv - 0.285, lv - 0.265, Z_L1 + 1.08, Z_L1 + 1.34)
            B.box('IntFurn', 'WANG_ExitGreen', lu - 0.62, lu - 0.50, lv - 0.285, lv - 0.265, Z_L1 + 1.24, Z_L1 + 1.32)
            B.box('IntFurn', 'WANG_CharcoalSteel', lu + 0.48, lu + 0.58, lv - 0.04, lv + 0.06, Z_L1 + 0.922, Z_L1 + 1.10)
            B.box('IntFurn', 'WANG_CharcoalSteel', lu + 0.16, lu + 0.92, lv - 0.04, lv + 0.02, Z_L1 + 1.06, Z_L1 + 1.44)
            B.box('IntFurn', 'WANG_MonitorScreen', lu + 0.20, lu + 0.88, lv - 0.055, lv - 0.038, Z_L1 + 1.09, Z_L1 + 1.41)
            add_ergonomic_chair(B, lu - 0.55, lv - 1.15, Z_L1, 180.0, 'WANG_BlackMesh', 'WANG_CharcoalSteel')
            add_ergonomic_chair(B, lu + 0.55, lv - 1.15, Z_L1, 180.0, 'WANG_BlackMesh', 'WANG_CharcoalSteel')
        B.box('IntCeil', 'WANG_SilverAlum', lu - 0.22, lu + 0.22, 6.0, 21.0, Z_CEIL_L1 - 0.36, Z_CEIL_L1 - 0.30)
    # NE High-Speed Machines / Vehicle / Energy Conversion Lab Benches & Dyno Rigs (V=24.0..31.5)
    for lu in (65.5, 76.8, 89.8):
        for lv in (26.2, 29.8):
            B.box('IntFurn', 'WANG_CharcoalSteel', lu - 2.4, lu + 2.4, lv - 0.65, lv + 0.65, Z_L1 + 0.008, Z_L1 + 0.83)
            B.box('IntFurn', 'WANG_EpoxyBlack', lu - 2.5, lu + 2.5, lv - 0.72, lv + 0.72, Z_L1 + 0.835, Z_L1 + 0.90)
            B.cyl('IntFurn', 'WANG_RoyalBlue', lu - 1.0, lv, Z_L1 + 0.905, Z_L1 + 1.42, 0.32, segs=14)  # Motor/dyno rig
            B.box('IntFurn', 'WANG_SilverAlum', lu + 0.4, lu + 1.6, lv - 0.30, lv + 0.30, Z_L1 + 0.905, Z_L1 + 1.45)
            add_ergonomic_chair(B, lu + 0.8, lv - 1.12, Z_L1, 180.0, 'WANG_BlackMesh', 'WANG_CharcoalSteel')
    for gv in (5.0, 9.0, 13.0, 17.0, 21.0):
        add_research_bench_cluster(B, 99.2, gv, Z_L1, n_seats=2, along='U')

    add_restroom_and_elevator_core(B, Z_L1, Z_CEIL_L1, 'NW')
    add_restroom_and_elevator_core(B, Z_L1, Z_CEIL_L1, 'SE')
    l1_skip_nw = [(13.5, 14.2, 2.8, 22.2), (13.8, 43.3, 20.5, 21.2), (26.8, 34.8, 14.2, 22.2), (38.8, 43.4, 14.2, 21.8)]
    l1_skip_se = [(60.2, 102.5, 22.5, 23.2), (70.8, 77.6, 3.0, 22.8), (95.2, 96.0, 3.0, 22.8)]
    add_ceiling_troffers(B, 0.8, 43.0, 3.2, 32.6, Z_CEIL_L1, 5.2, 5.0, skip_boxes=l1_skip_nw)
    add_ceiling_troffers(B, 60.8, 102.4, 3.2, 32.6, Z_CEIL_L1, 5.2, 5.0, skip_boxes=l1_skip_se)

    # =========================================================================
    # 2. UPPER FLOOR SLABS & ACOUSTIC CEILING DECKS (Levels 2, 3, 4 — Zero Coplanar!)
    # =========================================================================
    def add_upper_floor_slabs(z_ceil_below, z_floor, floor_mat='WANG_Carpet'):
        for u0, u1 in [(0.46, 43.40), (60.30, 103.22)]:
            B.box('IntCeilDeck', 'WANG_CeilingTile', u0 + 0.010, u1 - 0.010, V_IN_SW + 0.010, V_IN_NE - 0.010, z_ceil_below, z_ceil_below + 0.075)
            B.box('IntFloor', floor_mat, u0 + 0.002, u1 - 0.002, V_IN_SW + 0.002, V_IN_NE - 0.002, z_ceil_below + 0.092, z_floor)

    add_upper_floor_slabs(Z_CEIL_L1, Z_L2)
    add_upper_floor_slabs(Z_CEIL_L2, Z_L3)
    add_upper_floor_slabs(Z_CEIL_L3, Z_L4)

    # =========================================================================
    # 3. LEVEL 2 (Z = 4.50 .. 8.05 m, Wang_plans6.jpg + cso_wang_photo_02/03/05/06/07.jpg!)
    # =========================================================================
    # 3a. NW Wing L2 — MUSEUM-GRADE Active-Learning Seminar Room (cso_wang_photo_07.jpg!)
    # Aligned east wall cleanly to brick pier U=20.18 (zero window clipping!), with wood vision-lite doors + rear AV booth window!
    B.box('IntWall', 'WANG_WarmPlaster', 20.10, 20.26, V_IN_SW + 0.04, 4.95, Z_L2 + 0.008, Z_CEIL_L2 - 0.010)
    B.box('IntWall', 'WANG_WarmPlaster', 20.10, 20.26, 6.20, 13.40, Z_L2 + 0.008, Z_CEIL_L2 - 0.010)
    B.box('IntWall', 'WANG_WarmPlaster', 20.10, 20.26, 15.60, 17.50, Z_L2 + 0.008, Z_CEIL_L2 - 0.010)
    # Rear AV Control Booth Window opening (V=13.4..15.6, Z=Z_L2+1.08..2.22) w/ dark frame & interior AV equipment rack!
    B.box('IntWall', 'WANG_WarmPlaster', 20.10, 20.26, 13.40, 15.60, Z_L2 + 0.008, Z_L2 + 1.06)
    B.box('IntWall', 'WANG_WarmPlaster', 20.10, 20.26, 13.40, 15.60, Z_L2 + 2.24, Z_CEIL_L2 - 0.010)
    B.box('IntWall', 'WANG_CharcoalSteel', 20.08, 20.28, 13.40, 15.60, Z_L2 + 1.06, Z_L2 + 1.12)
    B.box('IntWall', 'WANG_CharcoalSteel', 20.08, 20.28, 13.40, 15.60, Z_L2 + 2.18, Z_L2 + 2.24)
    B.box('IntWall', 'WANG_IntGlass', 20.16, 20.19, 13.44, 15.56, Z_L2 + 1.13, Z_L2 + 2.17)
    B.box('IntFurn', 'WANG_CharcoalSteel', 20.45, 21.15, 13.80, 15.20, Z_L2 + 0.008, Z_L2 + 1.95)  # AV rack behind glass!
    B.box('IntWall', 'WANG_WarmPlaster', 20.10, 20.26, 4.95, 6.20, Z_L2 + 2.36, Z_CEIL_L2 - 0.010)
    add_wood_vision_door(B, 'V', 20.18, 5.00, 6.15, Z_L2, exit_side=-1)  # Front-right classroom door + EXIT sign!
    # North classroom wall (V=17.34..17.50) w/ punched entry door at U=17.6..18.75 + EXIT sign!
    B.box('IntWall', 'WANG_WarmPlaster', 0.56, 17.55, 17.34, 17.50, Z_L2 + 0.008, Z_CEIL_L2 - 0.010)
    B.box('IntWall', 'WANG_WarmPlaster', 18.80, 20.08, 17.34, 17.50, Z_L2 + 0.008, Z_CEIL_L2 - 0.010)
    B.box('IntWall', 'WANG_WarmPlaster', 17.55, 18.80, 17.34, 17.50, Z_L2 + 2.36, Z_CEIL_L2 - 0.010)
    add_wood_vision_door(B, 'U', 17.42, 17.60, 18.75, Z_L2, exit_side=-1)  # Back-left classroom door + EXIT sign!
    # Full-perimeter warm oak chair rail + dark baseboards + trash/recycling bins by door (cso_wang_photo_07.jpg!)
    B.box('IntFurn', 'WANG_Oak', 0.62, 17.50, 17.27, 17.33, Z_L2 + 0.92, Z_L2 + 1.03)
    B.box('IntFurn', 'WANG_Oak', 20.03, 20.09, 6.24, 13.36, Z_L2 + 0.92, Z_L2 + 1.03)
    B.box('IntFurn', 'WANG_CharcoalSteel', 0.62, 17.50, 17.30, 17.33, Z_L2 + 0.004, Z_L2 + 0.11)
    B.box('IntFurn', 'WANG_BeigeTile', 16.55, 17.10, 16.80, 17.24, Z_L2 + 0.004, Z_L2 + 0.72)    # Trash bin
    B.box('IntFurn', 'WANG_RoyalBlue', 15.95, 16.45, 16.80, 17.24, Z_L2 + 0.004, Z_L2 + 0.68)    # Recycling bin
    # Dual large wall-mounted LCD screens + Instructor AV Lectern + 4 Ceiling Confidence Monitors + 2 Ceiling Projectors!
    for su in (6.5, 13.2):
        B.box('IntFurn', 'WANG_CharcoalSteel', su - 1.25, su + 1.25, 17.23, 17.32, Z_L2 + 1.32, Z_L2 + 2.52)
        B.box('IntFurn', 'WANG_MonitorScreen', su - 1.18, su + 1.18, 17.20, 17.226, Z_L2 + 1.37, Z_L2 + 2.47)
    # Instructor AV Lectern at front center-west
    B.box('IntFurn', 'WANG_OakGrain', 2.0, 2.85, 14.5, 16.0, Z_L2 + 0.004, Z_L2 + 1.08)
    B.box('IntFurn', 'WANG_CharcoalSteel', 2.2, 2.6, 15.0, 15.5, Z_L2 + 1.09, Z_L2 + 1.36)
    # 4 Ceiling-Hung Confidence Monitors + 2 White Ceiling Data Projectors (cso_wang_photo_07.jpg!)
    for mu in (5.5, 9.5, 13.5, 17.0):
        B.rod('IntCeil', 'WANG_CharcoalSteel', (mu, 11.2, Z_CEIL_L2 - 0.02), (mu, 11.2, Z_CEIL_L2 - 0.52), 0.016, 0.016, segs=6)
        B.box('IntFurn', 'WANG_CharcoalSteel', mu - 0.52, mu + 0.52, 11.08, 11.24, Z_CEIL_L2 - 0.92, Z_CEIL_L2 - 0.36)
        B.box('IntFurn', 'WANG_MonitorScreen', mu - 0.48, mu + 0.48, 11.05, 11.075, Z_CEIL_L2 - 0.88, Z_CEIL_L2 - 0.40)
    for pu in (7.5, 14.8):
        B.rod('IntCeil', 'WANG_SilverAlum', (pu, 8.2, Z_CEIL_L2 - 0.02), (pu, 8.2, Z_CEIL_L2 - 0.42), 0.018, 0.018, segs=6)
        B.box('IntFurn', 'WANG_WhiteDesk', pu - 0.24, pu + 0.24, 8.0, 8.42, Z_CEIL_L2 - 0.56, Z_CEIL_L2 - 0.38)
    # 4 Long Active-Learning Seminar Table Rows + 36 Dense Sleek Black Mesh Swivel Chairs (cso_wang_photo_07.jpg!)
    for rv in (4.8, 7.6, 10.4, 13.2):
        B.box('IntFurn', 'WANG_WhiteDesk', 3.4, 18.0, rv - 0.38, rv + 0.38, Z_L2 + 0.72, Z_L2 + 0.76)
        for lu in (3.8, 8.4, 13.0, 17.6):
            B.box('IntFurn', 'WANG_CharcoalSteel', lu - 0.04, lu + 0.04, rv - 0.32, rv + 0.32, Z_L2 + 0.004, Z_L2 + 0.714)
        for cu in np.linspace(4.0, 17.4, 9):
            add_ergonomic_chair(B, cu, rv - 0.78, Z_L2, 180.0, 'WANG_BlackMesh', 'WANG_CharcoalSteel')

    # 3b. NW Wing L2 — MUSEUM-GRADE Purdue Engineering Professional Education Feature Corridor (cso_wang_photo_06.jpg!)
    B.box('IntWall', 'WANG_DeepNavy', 20.5, 36.8, 23.62, 23.78, Z_L2 + 0.008, Z_CEIL_L2 - 0.010)
    B.box('IntWall', 'WANG_CharcoalSteel', 20.5, 36.8, 23.59, 23.615, Z_L2 + 0.004, Z_L2 + 0.11)  # Cove baseboard
    # Smooth 32-Segment White Circular-Embossed Relief Wall + Grained Oak Plaque w/ Standoffs & Primary+Secondary 3D Silver Text!
    B.box('IntWall', 'WANG_WhiteWall', 29.8, 35.8, 23.54, 23.60, Z_L2 + 0.12, Z_CEIL_L2 - 0.12)
    for du in np.linspace(30.15, 35.45, 9):
        for dz in np.linspace(Z_L2 + 0.42, Z_CEIL_L2 - 0.42, 5):
            B.rod('IntWall', 'WANG_PureWhite', (du, 23.535, dz), (du, 23.495, dz), 0.21, 0.21, segs=32)
    B.box('IntWall', 'WANG_OakGrain', 30.8, 34.8, 23.43, 23.49, Z_L2 + 0.50, Z_L2 + 2.95)
    # 6 Brushed-stainless standoff bolts on corners/mids of oak plaque
    for su in (30.98, 34.62):
        for sz in (Z_L2 + 0.68, Z_L2 + 1.72, Z_L2 + 2.77):
            B.rod('IntWall', 'WANG_Stainless', (su, 23.49, sz), (su, 23.40, sz), 0.024, 0.024, segs=12)
    B.add_3d_text('WANG_ProfEd_Plaque', 'PURDUE ENGINEERING\nPROFESSIONAL EDUCATION',
                  32.80, 23.405, Z_L2 + 2.38, '-V', 0.20, 0.016, 'WANG_Stainless')
    B.add_3d_text('WANG_ProfEd_Body',
                  'WE PROVIDE TOP-RANKED GRADUATE\nENGINEERING PROGRAMS, DESIGNED FOR\nWORKING PROFESSIONALS AND THOSE\nENTERING PROFESSIONAL PRACTICE FOR\nTHE FIRST TIME. THESE PROGRAMS OFFER\nADVANCED DEGREE AND PROFESSIONAL\nEDUCATION OPPORTUNITIES BOTH ONLINE\nAND ON CAMPUS.',
                  32.80, 23.412, Z_L2 + 1.38, '-V', 0.105, 0.008, 'WANG_PureWhite')
    # 3 Crystal-Clear Acrylic Stand-Off Graphic Panels w/ Brushed Standoffs & Bold White Typography on Deep Navy Wall (cso_wang_photo_06.jpg!)
    for idx_p, (gu, label) in enumerate([(22.4, 'ENGINEER'), (25.4, 'COMPUTE'), (28.2, 'EDUCATION')]):
        B.box('IntWall', 'WANG_IntGlass', gu - 0.85, gu + 0.85, 23.51, 23.535, Z_L2 + 0.42, Z_L2 + 2.98)
        for su in (gu - 0.76, gu + 0.76):
            for sz in (Z_L2 + 0.55, Z_L2 + 1.70, Z_L2 + 2.85):
                B.rod('IntWall', 'WANG_Stainless', (su, 23.61, sz), (su, 23.485, sz), 0.020, 0.020, segs=10)
        B.add_3d_text(f'WANG_ProfEd_Acrylic_{idx_p}', '\n'.join(list(label[:6])),
                      gu, 23.50, Z_L2 + 1.72, '-V', 0.34, 0.006, 'WANG_PureWhite')
    # Direct overhead recessed LED troffers right down the Prof Ed corridor ceiling so it's BRIGHT like cso_wang_photo_06.jpg!
    for tu in (23.0, 26.8, 30.6, 34.4):
        B.box('IntCeil', 'WANG_SilverAlum', tu - 0.64, tu + 0.64, 22.46, 23.14, Z_CEIL_L2 - 0.028, Z_CEIL_L2 - 0.018)
        B.box('IntCeil', 'WANG_TrofferLED', tu - 0.58, tu + 0.58, 22.52, 23.08, Z_CEIL_L2 - 0.036, Z_CEIL_L2 - 0.030)

    # 3b2. NW Mid-South L2 Prof Ed Suite + Conference + Pier-Aligned SW Glass Offices (fills previously barren quadrant!)
    for ou0, ou1 in [(20.28, 23.40), (23.40, 26.60), (26.60, 29.80), (29.80, 33.02), (33.02, 36.20), (36.20, 39.44)]:
        add_glass_faculty_office(B, ou0, ou1, V_IN_SW, 7.6, Z_L2, Z_CEIL_L2, glass_side='+V', emit_left=(ou0 == 20.28))
    add_conference_room_set(B, 29.5, 11.2, Z_L2, length=4.8, width=1.45, along='U')
    add_research_bench_cluster(B, 10.5, 27.6, Z_L2, n_seats=5, along='U')
    add_research_bench_cluster(B, 25.0, 27.6, Z_L2, n_seats=5, along='U')
    add_research_bench_cluster(B, 36.5, 27.6, Z_L2, n_seats=3, along='U')
    add_chartreuse_lounge_pair(B, 6.5, 31.6, Z_L2, 0.0)
    add_chartreuse_lounge_pair(B, 18.5, 31.6, Z_L2, 0.0)

    # 3c. SE Wing L2 — SIGNATURE CRIMSON RED-SOFFIT KITCHENETTE + MEDIASCAPE + OPEN RESEARCH NEIGHBORHOOD!
    add_red_soffit_kitchenette(B, 68.2, 4.0, Z_L2, Z_CEIL_L2)
    add_mediascape_alcove(B, 65.5, 24.5, Z_L2, Z_CEIL_L2)
    # Adjacent glass-fronted office corridor extending east beside MediaScape (cso_wang_photo_03.jpg right!)
    for ou0, ou1 in [(70.54, 73.75), (73.75, 76.96), (76.96, 80.17), (80.17, 83.38)]:
        add_glass_faculty_office(B, ou0, ou1, 28.0, V_IN_NE, Z_L2, Z_CEIL_L2, glass_side='-V', emit_left=(ou0 == 70.54))
    # Pier-aligned SW Glass Faculty Offices along SE Wing L2 (strictly aligned to solid piers/center mullions -> 0 blocked glazing!)
    for ou0, ou1 in [(76.96, 80.17), (80.17, 83.38), (83.38, 86.59), (86.59, 89.80), (89.80, 93.01), (93.01, 96.22)]:
        add_glass_faculty_office(B, ou0, ou1, V_IN_SW, 7.8, Z_L2, Z_CEIL_L2, glass_side='+V', emit_left=(ou0 == 76.96))
    add_conference_room_set(B, 99.6, 6.2, Z_L2, length=4.2, width=1.45, along='U')
    # SE Wing L2 Complete Open Research Neighborhood & Microgrids/VLSI Lab Benches (BOTH left & right halves richly populated!)
    add_research_bench_cluster(B, 84.5, 14.2, Z_L2, n_seats=5, along='U')
    add_research_bench_cluster(B, 95.8, 14.2, Z_L2, n_seats=4, along='U')
    add_research_bench_cluster(B, 84.5, 19.6, Z_L2, n_seats=5, along='U')
    add_research_bench_cluster(B, 95.8, 19.6, Z_L2, n_seats=4, along='U')
    add_research_bench_cluster(B, 92.5, 26.8, Z_L2, n_seats=6, along='U')
    add_chartreuse_lounge_pair(B, 80.5, 10.4, Z_L2, 180.0)
    add_chartreuse_lounge_pair(B, 91.5, 10.4, Z_L2, 180.0)
    add_chartreuse_lounge_pair(B, 99.2, 23.2, Z_L2, -90.0)

    add_restroom_and_elevator_core(B, Z_L2, Z_CEIL_L2, 'NW')
    add_restroom_and_elevator_core(B, Z_L2, Z_CEIL_L2, 'SE')
    l2_skip_nw = [(19.5, 20.6, 2.8, 18.0), (0.5, 20.5, 17.0, 17.8), (20.2, 37.2, 21.8, 24.2), (26.8, 34.8, 14.2, 22.2), (38.8, 43.4, 14.2, 21.8)]
    l2_skip_se = [(67.8, 75.8, 3.8, 9.9), (62.8, 68.4, 22.2, 26.8), (70.8, 76.8, 13.2, 22.2)]
    add_ceiling_troffers(B, 0.8, 43.0, 3.2, 32.6, Z_CEIL_L2, 5.0, 4.8, skip_boxes=l2_skip_nw)
    add_ceiling_troffers(B, 60.8, 102.4, 3.2, 32.6, Z_CEIL_L2, 5.0, 4.8, skip_boxes=l2_skip_se)

    # =========================================================================
    # 4. LEVEL 3 (Z = 8.35 .. 11.85 m, Wang_plans7.jpg + cso_wang_photo_02/04.jpg!)
    # =========================================================================
    # 4a. NW Wing L3: Pier-Aligned SW Glass Faculty Offices + MEMS/Clean & Instruction Labs + NE Grad Neighborhood!
    nw_off_spans = [(0.92, 4.13), (4.13, 7.34), (7.34, 10.55), (10.55, 13.76), (13.76, 16.97), (16.97, 20.18),
                    (20.18, 23.39), (23.39, 26.60), (26.60, 29.81), (29.81, 33.02)]
    for idx_o, (ou0, ou1) in enumerate(nw_off_spans):
        add_glass_faculty_office(B, ou0, ou1, V_IN_SW, 7.6, Z_L3, Z_CEIL_L3, glass_side='+V', emit_left=(idx_o == 0))
    # MEMS / Clean & Instruction Lab Suites (U=1.0..13.8, V=11.0..22.5) + Conference Room
    B.box('IntWall', 'WANG_WhiteWall', 13.70, 13.86, 11.0, 22.5, Z_L3 + 0.008, Z_CEIL_L3 - 0.010)
    B.box('IntWall', 'WANG_WhiteWall', 1.0, 13.70, 22.34, 22.50, Z_L3 + 0.008, Z_CEIL_L3 - 0.010)
    for lu in (4.5, 9.8):
        for lv in (14.2, 18.8):
            B.box('IntFurn', 'WANG_WhiteDesk', lu - 1.8, lu + 1.8, lv - 0.65, lv + 0.65, Z_L3 + 0.008, Z_L3 + 0.86)
            B.box('IntFurn', 'WANG_EpoxyBlack', lu - 1.9, lu + 1.9, lv - 0.72, lv + 0.72, Z_L3 + 0.865, Z_L3 + 0.92)
            B.box('IntFurn', 'WANG_SilverAlum', lu - 0.9, lu + 0.9, lv - 0.3, lv + 0.3, Z_L3 + 0.925, Z_L3 + 1.72)  # Laminar clean hood
            add_ergonomic_chair(B, lu - 0.5, lv - 1.08, Z_L3, 180.0, 'WANG_RoyalBlue', 'WANG_CharcoalSteel')
            add_ergonomic_chair(B, lu + 0.5, lv - 1.08, Z_L3, 180.0, 'WANG_RoyalBlue', 'WANG_CharcoalSteel')
    add_conference_room_set(B, 23.2, 11.6, Z_L3, length=4.6, width=1.45, along='U')
    add_research_bench_cluster(B, 10.5, 27.2, Z_L3, n_seats=5, along='U')
    add_research_bench_cluster(B, 25.5, 27.2, Z_L3, n_seats=5, along='U')
    add_research_bench_cluster(B, 37.5, 27.2, Z_L3, n_seats=3, along='U')
    add_chartreuse_lounge_pair(B, 6.5, 31.4, Z_L3, 0.0)
    add_chartreuse_lounge_pair(B, 18.5, 31.4, Z_L3, 0.0)

    # 4b. SE Wing L3 — MUSEUM-GRADE IDEAS / FABRICATION MAKERSPACE LAB (cso_wang_photo_04.jpg!!)
    # Spans U = 86.0 .. 98.5, V = 11.5 .. 22.0
    B.box('IntFloor', 'WANG_LabFloor', 86.05, 98.45, 11.55, 21.95, Z_L3 + 0.003, Z_L3 + 0.015)
    # Vibrant lime-green accent wall (V=21.84..22.0) WITH PUNCHED DARK-FRAMED INTERIOR OBSERVATION WINDOW (U=94.8..97.6, Z_L3+1.05..2.38)!
    B.box('IntWall', 'WANG_LimeWall', 86.12, 94.76, 21.84, 22.0, Z_L3 + 0.008, Z_CEIL_L3 - 0.010)
    B.box('IntWall', 'WANG_LimeWall', 97.64, 98.50, 21.84, 22.0, Z_L3 + 0.008, Z_CEIL_L3 - 0.010)
    B.box('IntWall', 'WANG_LimeWall', 94.76, 97.64, 21.84, 22.0, Z_L3 + 0.008, Z_L3 + 1.04)
    B.box('IntWall', 'WANG_LimeWall', 94.76, 97.64, 21.84, 22.0, Z_L3 + 2.40, Z_CEIL_L3 - 0.010)
    B.box('IntWall', 'WANG_CharcoalSteel', 94.76, 97.64, 21.82, 22.02, Z_L3 + 1.04, Z_L3 + 1.11)
    B.box('IntWall', 'WANG_CharcoalSteel', 94.76, 97.64, 21.82, 22.02, Z_L3 + 2.33, Z_L3 + 2.40)
    B.box('IntWall', 'WANG_CharcoalSteel', 94.76, 94.83, 21.82, 22.02, Z_L3 + 1.11, Z_L3 + 2.33)
    B.box('IntWall', 'WANG_CharcoalSteel', 97.57, 97.64, 21.82, 22.02, Z_L3 + 1.11, Z_L3 + 2.33)
    B.box('IntWall', 'WANG_IntGlass', 94.84, 97.56, 21.91, 21.935, Z_L3 + 1.12, Z_L3 + 2.32)
    # Far east wall (U=98.34..98.50) w/ Brown Perforated Pegboard Wall Shelving & Storage Bins + Epoxy Counter + Lab Stools!
    B.box('IntWall', 'WANG_WhiteWall', 98.34, 98.50, 11.50, 21.83, Z_L3 + 0.008, Z_CEIL_L3 - 0.010)
    B.box('IntFurn', 'WANG_Pegboard', 98.28, 98.33, 12.2, 16.4, Z_L3 + 1.38, Z_L3 + 2.32)
    for sz in (Z_L3 + 1.56, Z_L3 + 1.92):
        B.box('IntFurn', 'WANG_SilverAlum', 97.94, 98.27, 12.2, 16.4, sz, sz + 0.03)
        for bi, bv in enumerate(np.linspace(12.5, 16.0, 6)):
            B.box('IntFurn', ('WANG_RoyalBlue', 'WANG_RedSoffit', 'WANG_PurdueGold', 'WANG_OrangeAccent')[bi % 4],
                  97.98, 98.24, bv - 0.18, bv + 0.18, sz + 0.035, sz + 0.24)
    B.box('IntFurn', 'WANG_EpoxyBlack', 97.55, 98.32, 12.0, 17.5, Z_L3 + 0.88, Z_L3 + 0.94)
    for sv in (12.8, 13.8, 14.8, 15.8):
        B.cyl('IntFurn', 'WANG_CharcoalSteel', 97.85, sv, Z_L3 + 0.62, Z_L3 + 0.66, 0.18, segs=12)
        B.cyl('IntFurn', 'WANG_SilverAlum', 97.85, sv, Z_L3 + 0.016, Z_L3 + 0.62, 0.025, segs=8)
    # Left Full-Height Glazed Aluminum Corridor Wall (U=86.0 — HOLLOW silver mullions + crystal-clear IntGlass, ZERO self-overlap!)
    for mv in (11.54, 13.5, 15.5, 17.5, 19.5, 21.80):
        B.box('IntWall', 'WANG_SilverAlum', 85.98, 86.08, mv - 0.035, mv + 0.035, Z_L3 + 0.008, Z_CEIL_L3 - 0.010)
    B.box('IntWall', 'WANG_SilverAlum', 85.98, 86.08, 11.58, 21.76, Z_CEIL_L3 - 0.09, Z_CEIL_L3 - 0.010)
    B.box('IntWall', 'WANG_SilverAlum', 85.98, 86.08, 11.58, 21.76, Z_L3 + 2.32, Z_L3 + 2.38)
    for pa, pb in [(11.58, 13.46), (13.54, 15.46), (15.54, 17.46), (17.54, 19.46), (19.54, 21.76)]:
        B.box('IntWall', 'WANG_IntGlass', 86.02, 86.045, pa, pb, Z_L3 + 0.04, Z_L3 + 2.31)
        B.box('IntWall', 'WANG_IntGlass', 86.02, 86.045, pa, pb, Z_L3 + 2.39, Z_CEIL_L3 - 0.10)
    B.box('IntFurn', 'WANG_ExitGreen', 85.92, 85.96, 13.9, 14.35, Z_L3 + 2.50, Z_L3 + 2.70)
    # Rolling white storage cart beside left glass wall (cso_wang_photo_04.jpg left!)
    B.box('IntFurn', 'WANG_WhiteDesk', 86.35, 87.20, 14.0, 15.1, Z_L3 + 0.09, Z_L3 + 1.05)
    # Back dark epoxy counter along lime wall + white lower/upper cabinets w/ silver pulls + 2 3D printers + dual CAD monitors + PC tower!
    B.box('IntFurn', 'WANG_WhiteDesk', 86.8, 94.6, 21.05, 21.82, Z_L3 + 0.018, Z_L3 + 0.875)
    for du in np.linspace(87.2, 94.2, 9):
        B.box('IntFurn', 'WANG_SilverAlum', du - 0.01, du + 0.01, 21.02, 21.045, Z_L3 + 0.56, Z_L3 + 0.74)
    B.box('IntFurn', 'WANG_EpoxyBlack', 86.75, 94.65, 21.00, 21.82, Z_L3 + 0.882, Z_L3 + 0.94)
    B.box('IntFurn', 'WANG_WhiteDesk', 91.6, 94.6, 21.35, 21.82, Z_L3 + 1.56, Z_L3 + 2.38)
    for du in (92.0, 92.8, 93.6, 94.2):
        B.box('IntFurn', 'WANG_SilverAlum', du - 0.01, du + 0.01, 21.32, 21.345, Z_L3 + 1.62, Z_L3 + 1.80)
    # 2 Detailed 3D Printers + Dual CAD Monitors + Desktop PC Tower!
    for pu in (91.0, 92.4):
        B.box('IntFurn', 'WANG_CharcoalSteel', pu - 0.34, pu + 0.34, 21.15, 21.70, Z_L3 + 0.945, Z_L3 + 1.48)
        B.box('IntFurn', 'WANG_IntGlass', pu - 0.26, pu + 0.26, 21.125, 21.148, Z_L3 + 1.04, Z_L3 + 1.40)
    for mu in (88.4, 89.3):
        B.box('IntFurn', 'WANG_CharcoalSteel', mu - 0.04, mu + 0.04, 21.38, 21.48, Z_L3 + 0.942, Z_L3 + 1.12)
        B.box('IntFurn', 'WANG_CharcoalSteel', mu - 0.36, mu + 0.36, 21.34, 21.40, Z_L3 + 1.06, Z_L3 + 1.44)
        B.box('IntFurn', 'WANG_MonitorScreen', mu - 0.33, mu + 0.33, 21.322, 21.338, Z_L3 + 1.09, Z_L3 + 1.41)
    B.box('IntFurn', 'WANG_CharcoalSteel', 87.3, 87.62, 21.22, 21.72, Z_L3 + 0.945, Z_L3 + 1.44)  # Desktop PC tower!
    # 3 Heavy Butcher-Block Oak Workbenches w/ Rolling Tool Chests, Project Mats/Kits, Pinboard & ROUND WHEEL-SHAPED Orange Cord Reels!
    for wi, (wu, wv) in enumerate([(89.4, 15.8), (94.4, 15.8), (91.8, 12.6)]):
        B.box('IntFurn', 'WANG_CharcoalSteel', wu - 1.35, wu + 1.35, wv - 0.65, wv + 0.65, Z_L3 + 0.08, Z_L3 + 0.86)
        for dz in np.linspace(Z_L3 + 0.18, Z_L3 + 0.74, 5):
            B.box('IntFurn', 'WANG_SilverAlum', wu - 1.15, wu - 0.12, wv - 0.68, wv - 0.655, dz, dz + 0.024)
            B.box('IntFurn', 'WANG_SilverAlum', wu + 0.12, wu + 1.15, wv - 0.68, wv - 0.655, dz, dz + 0.024)
        for wx in (wu - 1.22, wu + 1.22):
            for wy in (wv - 0.54, wv + 0.54):
                B.cyl('IntFurn', 'WANG_CharcoalSteel', wx, wy, Z_L3 + 0.020, Z_L3 + 0.078, 0.04, segs=8)
        B.box('IntFurn', 'WANG_OakGrain', wu - 1.45, wu + 1.45, wv - 0.78, wv + 0.78, Z_L3 + 0.865, Z_L3 + 0.94)
        # Colorful project mats, prototype kits & blue-framed pinboard on workbenches (cso_wang_photo_04.jpg!)
        B.box('IntFurn', 'WANG_PureWhite', wu - 0.95, wu - 0.15, wv - 0.45, wv + 0.35, Z_L3 + 0.944, Z_L3 + 0.956)
        B.box('IntFurn', 'WANG_OrangeAccent', wu + 0.15, wu + 0.85, wv - 0.35, wv + 0.25, Z_L3 + 0.944, Z_L3 + 1.02)
        if wi == 1:
            B.box('IntFurn', 'WANG_RoyalBlue', wu - 0.55, wu + 0.55, wv + 0.10, wv + 0.18, Z_L3 + 0.95, Z_L3 + 1.55)
            B.box('IntFurn', 'WANG_Pegboard', wu - 0.48, wu + 0.48, wv + 0.085, wv + 0.10, Z_L3 + 1.01, Z_L3 + 1.49)
        for su in (wu - 0.65, wu + 0.65):
            add_ergonomic_chair(B, su, wv - 1.25, Z_L3, 180.0, 'WANG_OrangeAccent' if wi == 0 else 'WANG_BlackMesh', 'WANG_CharcoalSteel')
        # Realistic ROUND WHEEL-SHAPED Retractable Overhead Orange Cord Reel (horizontal-axis drum on black bracket, cso_wang_photo_04.jpg!)
        zc_reel = Z_CEIL_L3 - 0.44
        B.box('IntFurn', 'WANG_CharcoalSteel', wu - 0.08, wu + 0.08, wv - 0.08, wv + 0.08, Z_CEIL_L3 - 0.08, Z_CEIL_L3 - 0.015)
        B.rod('IntFurn', 'WANG_CharcoalSteel', (wu, wv, Z_CEIL_L3 - 0.08), (wu, wv, zc_reel + 0.14), 0.022, 0.022, segs=8)
        B.rod('IntFurn', 'WANG_OrangeAccent', (wu - 0.075, wv, zc_reel), (wu + 0.075, wv, zc_reel), 0.17, 0.17, segs=20)
        B.rod('IntFurn', 'WANG_CharcoalSteel', (wu - 0.085, wv, zc_reel), (wu + 0.085, wv, zc_reel), 0.06, 0.06, segs=12)
        B.rod('IntFurn', 'WANG_OrangeAccent', (wu, wv + 0.14, zc_reel - 0.08), (wu, wv + 0.14, Z_L3 + 1.92), 0.010, 0.010, segs=6)
        B.box('IntFurn', 'WANG_CharcoalSteel', wu - 0.045, wu + 0.045, wv + 0.095, wv + 0.185, Z_L3 + 1.78, Z_L3 + 1.92)

    # 4c. SE Wing L3 — RF ANECHOIC CHAMBER w/ 3D Pyramidal Acoustic Absorber Wedges!
    B.box('IntWall', 'WANG_RF_Foam', 77.0, 85.2, 21.65, 21.98, Z_L3 + 0.008, Z_CEIL_L3 - 0.010)
    B.box('IntWall', 'WANG_RF_Foam', 77.0, 77.32, 13.5, 21.64, Z_L3 + 0.008, Z_CEIL_L3 - 0.010)
    B.box('IntWall', 'WANG_RF_Foam', 84.88, 85.2, 13.5, 21.64, Z_L3 + 0.008, Z_CEIL_L3 - 0.010)
    # Rows of 3D RF absorber wedges lining north wall of Anechoic Chamber
    for wu in np.linspace(77.7, 84.4, 11):
        for wz in (Z_L3 + 0.65, Z_L3 + 1.55, Z_L3 + 2.45):
            B.rod('IntWall', 'WANG_RF_Foam', (wu, 21.64, wz), (wu, 21.22, wz), 0.24, 0.02, segs=4)
    B.cyl('IntFurn', 'WANG_SilverAlum', 81.1, 17.8, Z_L3 + 0.006, Z_L3 + 1.65, 0.25, segs=16)
    # SE Wing L3 Pier-Aligned SW Glass Faculty Offices + NE Grad Labs + West-of-Restroom Research Suite!
    for ou0, ou1 in [(76.96, 80.17), (80.17, 83.38), (83.38, 86.59), (86.59, 89.80), (89.80, 93.01), (93.01, 96.22)]:
        add_glass_faculty_office(B, ou0, ou1, V_IN_SW, 7.6, Z_L3, Z_CEIL_L3, glass_side='+V', emit_left=(ou0 == 76.96))
    add_conference_room_set(B, 99.6, 6.2, Z_L3, length=4.2, width=1.45, along='U')
    add_research_bench_cluster(B, 65.5, 16.5, Z_L3, n_seats=4, along='V')
    add_research_bench_cluster(B, 78.0, 27.6, Z_L3, n_seats=6, along='U')
    add_research_bench_cluster(B, 93.0, 27.6, Z_L3, n_seats=5, along='U')
    add_chartreuse_lounge_pair(B, 65.5, 7.2, Z_L3, 180.0)

    add_restroom_and_elevator_core(B, Z_L3, Z_CEIL_L3, 'NW')
    add_restroom_and_elevator_core(B, Z_L3, Z_CEIL_L3, 'SE')
    l3_skip_nw = [(13.4, 14.2, 10.8, 22.8), (0.8, 14.0, 22.0, 22.8), (26.8, 34.8, 14.2, 22.2), (38.8, 43.4, 14.2, 21.8)]
    l3_skip_se = [(70.8, 85.4, 13.2, 22.2), (85.6, 86.4, 11.2, 22.2), (98.0, 98.8, 11.2, 22.2), (85.8, 98.6, 21.5, 22.2)]
    add_ceiling_troffers(B, 0.8, 43.0, 3.2, 32.6, Z_CEIL_L3, 5.0, 4.8, skip_boxes=l3_skip_nw)
    add_ceiling_troffers(B, 60.8, 102.4, 3.2, 32.6, Z_CEIL_L3, 5.0, 4.8, skip_boxes=l3_skip_se)
    # Dedicated bright ceiling troffers centered cleanly inside L3 IDEAS Makerspace!
    for tu in (89.4, 94.4):
        for tv in (14.2, 18.8):
            B.box('IntCeil', 'WANG_SilverAlum', tu - 0.64, tu + 0.64, tv - 0.34, tv + 0.34, Z_CEIL_L3 - 0.028, Z_CEIL_L3 - 0.018)
            B.box('IntCeil', 'WANG_TrofferLED', tu - 0.58, tu + 0.58, tv - 0.28, tv + 0.28, Z_CEIL_L3 - 0.036, Z_CEIL_L3 - 0.030)

    # =========================================================================
    # 5. LEVEL 4 (Z = 12.15 .. 15.55 m, Wang_plans8.jpg — Completely Programmed!)
    # =========================================================================
    for idx_o, (ou0, ou1) in enumerate(nw_off_spans):
        add_glass_faculty_office(B, ou0, ou1, V_IN_SW, 7.6, Z_L4, Z_CEIL_L4, glass_side='+V', emit_left=(idx_o == 0))
    for ou0, ou1 in [(76.96, 80.17), (80.17, 83.38), (83.38, 86.59), (86.59, 89.80), (89.80, 93.01), (93.01, 96.22)]:
        add_glass_faculty_office(B, ou0, ou1, V_IN_SW, 7.6, Z_L4, Z_CEIL_L4, glass_side='+V', emit_left=(ou0 == 76.96))
    add_red_soffit_kitchenette(B, 66.5, 4.0, Z_L4, Z_CEIL_L4)
    # NW Wing L4 Executive Conference Suite + Mid Research Clusters + NE Open Neighborhood + Lounges
    add_conference_room_set(B, 8.5, 17.5, Z_L4, length=5.2, width=1.6, along='U')
    add_conference_room_set(B, 36.5, 10.6, Z_L4, length=4.6, width=1.45, along='U')
    add_research_bench_cluster(B, 11.0, 11.6, Z_L4, n_seats=5, along='U')
    add_research_bench_cluster(B, 24.5, 11.6, Z_L4, n_seats=4, along='U')
    add_research_bench_cluster(B, 10.5, 26.8, Z_L4, n_seats=5, along='U')
    add_research_bench_cluster(B, 24.5, 26.8, Z_L4, n_seats=5, along='U')
    add_research_bench_cluster(B, 37.5, 26.8, Z_L4, n_seats=3, along='U')
    # SE Wing L4 Complete Research Suites, Conference Room, Glass Offices & Grad Neighborhoods!
    add_research_bench_cluster(B, 65.5, 17.5, Z_L4, n_seats=4, along='V')
    add_research_bench_cluster(B, 84.5, 14.5, Z_L4, n_seats=5, along='U')
    add_research_bench_cluster(B, 95.8, 14.5, Z_L4, n_seats=4, along='U')
    add_research_bench_cluster(B, 84.5, 20.5, Z_L4, n_seats=5, along='U')
    add_research_bench_cluster(B, 95.8, 20.5, Z_L4, n_seats=4, along='U')
    add_research_bench_cluster(B, 78.0, 27.5, Z_L4, n_seats=6, along='U')
    add_research_bench_cluster(B, 93.0, 27.5, Z_L4, n_seats=5, along='U')
    add_conference_room_set(B, 99.6, 6.2, Z_L4, length=4.2, width=1.45, along='U')
    add_chartreuse_lounge_pair(B, 6.5, 31.4, Z_L4, 0.0)
    add_chartreuse_lounge_pair(B, 18.5, 31.4, Z_L4, 0.0)
    add_chartreuse_lounge_pair(B, 78.5, 10.2, Z_L4, 180.0)
    add_chartreuse_lounge_pair(B, 90.5, 10.2, Z_L4, 180.0)

    add_restroom_and_elevator_core(B, Z_L4, Z_CEIL_L4, 'NW')
    add_restroom_and_elevator_core(B, Z_L4, Z_CEIL_L4, 'SE')
    l4_skip_nw = [(26.8, 34.8, 14.2, 22.2), (38.8, 43.4, 14.2, 21.8)]
    l4_skip_se = [(66.1, 74.1, 3.8, 9.9), (70.8, 76.8, 13.2, 22.2)]
    add_ceiling_troffers(B, 0.8, 43.0, 3.2, 32.6, Z_CEIL_L4, 5.0, 4.8, skip_boxes=l4_skip_nw)
    add_ceiling_troffers(B, 60.8, 102.4, 3.2, 32.6, Z_CEIL_L4, 5.0, 4.8, skip_boxes=l4_skip_se)

    # =========================================================================
    # 6. CONTINUOUS 4-STORY STAIRCASES + ENCLOSED SE GLASS STAIRWELL WEST WALL!
    # =========================================================================
    all_lvls = [Z_L1, Z_L2, Z_L3, Z_L4]
    add_switchback_stair(B, 14.2, 19.6, 17.65, 22.30, all_lvls, open_east_glass=False)
    add_switchback_stair(B, 34.8, 39.1, 14.8, 21.0, all_lvls, open_east_glass=False)
    add_switchback_stair(B, 71.0, 76.2, 9.8, 13.4, [Z_L1, Z_L2, Z_L3], open_east_glass=False)
    add_switchback_stair(B, 103.5, 106.7, 16.2, 19.7, all_lvls, open_east_glass=True)
    # Enclose the west side of the SE Corner Glass Stairwell (U=103.22..103.36, V=16.0..19.85) on L1-L4 w/ fire exit door + EXIT sign!
    # Completely eliminates the diagonal stair clipping into L2-L4 SE Open Neighborhood!
    for zf, zc in [(Z_L1, Z_CEIL_L1), (Z_L2, Z_CEIL_L2), (Z_L3, Z_CEIL_L3), (Z_L4, Z_CEIL_L4)]:
        B.box('IntWall', 'WANG_WhiteWall', 103.22, 103.36, 16.02, 17.25, zf + 0.008, zc - 0.010)
        B.box('IntWall', 'WANG_WhiteWall', 103.22, 103.36, 18.45, 19.84, zf + 0.008, zc - 0.010)
        B.box('IntWall', 'WANG_WhiteWall', 103.22, 103.36, 17.25, 18.45, zf + 2.36, zc - 0.010)
        add_wood_vision_door(B, 'V', 103.29, 17.30, 18.40, zf, exit_side=-1)


# ---------------------------------------------------------------------------
# Main Build & Portable Modular Save
# ---------------------------------------------------------------------------
def main():
    coll = reset_scene()
    mats = build_materials()
    B = Builder(coll, mats)
    build_exterior(B)
    build_interior(B)
    objs = B.commit_all()

    # Embed balanced invisible-to-camera native Cycles architectural area lights inside Asset_<id>!
    native_lights = [
        # Monumental 4-Story Atrium (daylight vault + lower lobby fill)
        ('WANG_Light_Atrium_High', (51.8, 16.0, 15.2), 1400, 8.0, (0.95, 0.98, 1.0)),
        ('WANG_Light_Atrium_Mid', (51.8, 15.0, 9.5), 680, 6.5, (1.0, 0.98, 0.95)),
        ('WANG_Light_Atrium_Low', (51.8, 14.5, 3.85), 480, 5.5, (1.0, 0.97, 0.93)),
        ('WANG_Light_Atrium_Bridge', (51.8, 27.8, 15.1), 540, 5.0, (0.98, 0.98, 0.97)),
        # Level 1
        ('WANG_Light_L1_PEFCU', (7.5, 10.0, 3.85), 340, 4.5, (1.0, 0.98, 0.94)),
        ('WANG_Light_L1_Bookstore', (26.0, 11.5, 3.85), 360, 5.0, (1.0, 0.98, 0.94)),
        ('WANG_Light_L1_Cafe', (28.0, 27.5, 3.85), 340, 4.5, (1.0, 0.97, 0.92)),
        ('WANG_Light_L1_SE_Labs', (84.0, 14.0, 3.85), 460, 6.0, (0.98, 0.99, 1.0)),
        ('WANG_Light_L1_SE_Grad', (99.0, 13.0, 3.85), 280, 4.0, (1.0, 0.98, 0.94)),
        # Level 2 (Seminar Room, BRIGHT Prof Ed Corridor x2, Open Neighborhood, Red-Soffit Kitchen, MediaScape)
        ('WANG_Light_L2_Seminar', (10.5, 10.5, 7.65), 480, 5.8, (1.0, 0.98, 0.95)),
        ('WANG_Light_L2_ProfEd_E', (32.8, 22.8, 7.65), 420, 2.2, (1.0, 0.99, 0.96)),
        ('WANG_Light_L2_ProfEd_W', (25.5, 22.8, 7.65), 360, 2.2, (1.0, 0.99, 0.96)),
        ('WANG_Light_L2_NW_Open', (18.0, 27.5, 7.65), 380, 5.0, (1.0, 0.98, 0.95)),
        ('WANG_Light_L2_RedKitchen', (71.8, 6.5, 7.25), 360, 3.8, (1.0, 0.96, 0.90)),
        ('WANG_Light_L2_MediaScape', (65.5, 24.5, 7.65), 340, 3.8, (1.0, 0.98, 0.95)),
        ('WANG_Light_L2_SE_Open', (88.0, 17.5, 7.65), 480, 6.5, (1.0, 0.98, 0.95)),
        # Level 3 (NW Open Research, SE IDEAS Makerspace + adjacent lit room behind observation window!)
        ('WANG_Light_L3_NW_Open', (18.0, 22.0, 11.45), 380, 5.5, (1.0, 0.98, 0.95)),
        ('WANG_Light_L3_IDEAS', (92.0, 16.8, 11.45), 480, 5.2, (0.98, 0.99, 1.0)),
        ('WANG_Light_L3_SE_North', (94.0, 26.5, 11.45), 420, 5.0, (1.0, 0.98, 0.95)),
        # Level 4
        ('WANG_Light_L4_NW', (18.0, 20.0, 15.15), 380, 5.5, (1.0, 0.98, 0.95)),
        ('WANG_Light_L4_SE', (84.0, 18.0, 15.15), 380, 5.5, (1.0, 0.98, 0.95)),
        # SE Corner Glass Stairwell & SE Metal Tower Vertical Slot Interior Fill
        ('WANG_Light_SE_Stair', (105.2, 18.0, 14.5), 240, 2.2, (1.0, 0.98, 0.94)),
        ('WANG_Light_SE_Slot', (106.1, 28.8, 12.0), 180, 1.2, (1.0, 0.98, 0.95)),
    ]
    for lname, (lu, lv, lz), pwr, sz, col_rgb in native_lights:
        ld = bpy.data.lights.new(lname, 'AREA')
        ld.energy = pwr
        ld.size = sz
        ld.color = col_rgb
        lo = bpy.data.objects.new(lname, ld)
        coll.objects.link(lo)
        lo.location = uvz_to_local(lu, lv, lz)
        lo.rotation_euler = (0.0, 0.0, ANG_U)
        lo.visible_camera = False
        lo.visible_glossy = False

    coll['building_id'] = ASSET_ID
    coll['building_name'] = 'Seng-Liang Wang Hall (WANG)'
    coll['osm_way'] = 301932787
    coll['gis_fid'] = 895
    coll['pass'] = 'second_pass_r02_exterior_and_interior'
    coll['coordinate_frame'] = 'local meters centered on manifest placement_origin_xy_m=[98.295490, 339.910096]; X east, Y north, Z up'

    # Ensure zero leaked objects outside exported collection
    for o in list(bpy.context.scene.objects):
        if o.name not in coll.all_objects:
            bpy.data.objects.remove(o, do_unlink=True)

    bpy.ops.file.pack_all()
    abs_out = os.path.abspath(OUTPUT_BLEND)
    os.makedirs(os.path.dirname(abs_out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=abs_out)
    print(f'Built {ASSET_ID}: {len(objs)} meshes + {len(native_lights)} native lights saved to {abs_out}')


if __name__ == '__main__':
    main()
