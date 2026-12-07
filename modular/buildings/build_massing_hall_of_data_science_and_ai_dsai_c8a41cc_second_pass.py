"""Second-pass exterior + full walkable interior builder for:
Hall of Data Science and AI (DSAI) — formerly Helen B. Schleman Hall of Student Services
Stable ID: massing_hall_of_data_science_and_ai_dsai_c8a41cc
Asset: modular/buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend
Collection: Asset_massing_hall_of_data_science_and_ai_dsai_c8a41cc

Coordinate frame: Campus world meters (X=east, Y=north, Z=up, Z>=0.0 grade).
Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python modular/buildings/build_massing_hall_of_data_science_and_ai_dsai_c8a41cc_second_pass.py < /dev/null
"""
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector, Matrix

ASSET_ID = 'massing_hall_of_data_science_and_ai_dsai_c8a41cc'
COLL_NAME = 'Asset_' + ASSET_ID

# Exact GIS FID 196 building-aligned local orthogonal frame (rectilinear to 0.01 m)
P0_X, P0_Y = -105.10555549211085, 139.66237598145653
UX, UY = 0.7648482493860583, 0.6442105514590712   # +U = Northeast (40.107 deg)
VX, VY = -0.6442105514590712, 0.7648482493860583  # +V = Northwest (130.107 deg)
ANG_U = math.atan2(UY, UX)

# Verified floor & roof elevations (meters above Z=0.0 exterior grade)
# Cross-checked with GIS F01=0, F02=15.875ft(4.84m), F03=28.875ft(8.80m), R=40.875ft(12.46m) + 0.45m plinth
Z_GRADE = 0.00
Z_L1 = 0.45
Z_L2 = 5.15
Z_L3 = 9.10
Z_EAVE = 12.65
Z_CEIL_L1 = 4.92
Z_CEIL_L2 = 8.88
Z_CEIL_L3 = 12.40
SLAB_T = 0.23
WALL_T = 0.38


def uvz_to_world(u, v, z):
    return (P0_X + UX * u + VX * v, P0_Y + UY * u + VY * v, z)


# ---------------------------------------------------------------------------
# Scene reset & collection setup
# ---------------------------------------------------------------------------
def reset_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me, do_unlink=True)
    for ma in list(bpy.data.materials):
        bpy.data.materials.remove(ma, do_unlink=True)
    for im in list(bpy.data.images):
        bpy.data.images.remove(im, do_unlink=True)
    for lt in list(bpy.data.lights):
        bpy.data.lights.remove(lt, do_unlink=True)
    for co in list(bpy.data.collections):
        bpy.data.collections.remove(co, do_unlink=True)

    coll = bpy.data.collections.new(COLL_NAME)
    bpy.context.scene.collection.children.link(coll)
    return coll


# ---------------------------------------------------------------------------
# Procedural packed textures (zero external dependencies, 100% portable)
# ---------------------------------------------------------------------------
def make_packed_image(name, arr_rgba):
    h, w, _ = arr_rgba.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=True)
    # Flip vertically for Blender bottom-up image buffer
    flat = np.flipud(arr_rgba).astype(np.float32).ravel()
    img.pixels.foreach_set(flat)
    img.pack()
    return img


def gen_purdue_seal_image():
    """Generate high-res 1024x1024 Purdue University gold & black inlaid terrazzo seal with Griffin crest & curved lettering."""
    s = 1024
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    nx = (x - s / 2.0) / (s / 2.0)
    ny = (y - s / 2.0) / (s / 2.0)
    r = np.hypot(nx, ny)
    ang = np.arctan2(ny, nx)  # -pi..pi

    rng = np.random.default_rng(42)
    speck = rng.uniform(-0.035, 0.035, (s, s, 1))
    img = np.zeros((s, s, 4), dtype=np.float32)
    # Warm Purdue Old Gold terrazzo background
    img[:, :, 0] = 0.82 + speck[:, :, 0]
    img[:, :, 1] = 0.64 + speck[:, :, 0] * 0.8
    img[:, :, 2] = 0.24 + speck[:, :, 0] * 0.4
    img[:, :, 3] = 1.0

    # Black heraldic shield (tripartite Purdue shield in lower-left/center) + stylized Griffin head & 3 sweeping wings!
    # Shield outline: centered around (nx=-0.05, ny=0.14), pointed base at ny=0.46
    sh_y = (ny - 0.12) / 0.34
    sh_halfw = np.clip(0.36 * (1.0 - np.maximum(0.0, sh_y) ** 1.6), 0.0, 0.38)
    in_shield = (ny > -0.14) & (ny < 0.46) & (np.abs(nx + 0.04) < sh_halfw)
    shield_border = in_shield & ((np.abs(nx + 0.04) > sh_halfw - 0.038) | (ny < -0.10))
    # Tripartite divisions inside shield (Purdue's iconic 3-part shield: Education, Research, Service)
    shield_div = in_shield & (
        ((ny < 0.12) & (np.abs(nx + 0.04) < 0.022)) |
        ((ny >= 0.08) & (np.abs((ny - 0.12) - 0.55 * np.abs(nx + 0.04)) < 0.026))
    )
    # Stylized Griffin head & curved beak in upper-center (ny=-0.38..-0.14, nx=-0.28..0.12)
    head_r = np.hypot((nx + 0.08) / 0.18, (ny + 0.26) / 0.12)
    griffin_head = (head_r < 1.0) & (head_r > 0.68)
    griffin_beak = (nx > -0.34) & (nx < -0.16) & (np.abs(ny + 0.24 - 0.22 * (nx + 0.25)) < 0.032)
    griffin_eye = np.hypot(nx + 0.12, ny + 0.27) < 0.028
    # Three bold sweeping Griffin wing feathers extending right (+nx, ny=-0.36..0.18)
    wing1 = (nx > 0.04) & (nx < 0.52) & (np.abs(ny + 0.26 - 0.18 * (nx - 0.04) ** 1.3) < 0.032)
    wing2 = (nx > 0.08) & (nx < 0.50) & (np.abs(ny + 0.12 - 0.22 * (nx - 0.08) ** 1.3) < 0.030)
    wing3 = (nx > 0.12) & (nx < 0.45) & (np.abs(ny - 0.02 - 0.24 * (nx - 0.12) ** 1.3) < 0.028)

    # Outer & inner concentric rings framing curved "PURDUE UNIVERSITY" text band
    rings = ((r > 0.80) & (r < 0.84)) | ((r > 0.56) & (r < 0.59))

    black = rings | shield_border | shield_div | griffin_head | griffin_beak | griffin_eye | wing1 | wing2 | wing3
    img[black, 0:3] = [0.05, 0.05, 0.05]

    # Render crisp curved "PURDUE" (top arc) and "UNIVERSITY" (bottom arc) using vector bitmap glyphs
    FONT = {
        'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
        'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
        'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
        'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
        'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
        'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
        'I': ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
        'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
        'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
        'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
        'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    }
    def stamp_arc_text(word, ang_start_deg, ang_step_deg, rad_center, invert=False):
        for ci, ch in enumerate(word):
            g = FONT.get(ch)
            if not g:
                continue
            a0 = math.radians(ang_start_deg + ci * ang_step_deg)
            for gy in range(7):
                for gx in range(5):
                    if g[gy][gx] == '1':
                        # Sub-sample 4x4 around each glyph cell for smooth curved strokes
                        for sy in (-0.25, 0.25):
                            for sx in (-0.25, 0.25):
                                u_ch = (gx + sx - 2.0) / 5.0
                                v_ch = (gy + sy - 3.0) / 7.0
                                if invert:
                                    a = a0 - u_ch * math.radians(ang_step_deg * 0.72)
                                    rr = rad_center + v_ch * 0.145
                                else:
                                    a = a0 + u_ch * math.radians(ang_step_deg * 0.72)
                                    rr = rad_center - v_ch * 0.145
                                px = int((math.cos(a) * rr * 0.5 + 0.5) * s)
                                py = int((math.sin(a) * rr * 0.5 + 0.5) * s)
                                img[max(0, py - 5):min(s, py + 6), max(0, px - 5):min(s, px + 6), 0:3] = [0.05, 0.05, 0.05]

    stamp_arc_text("PURDUE", -132.0, 17.0, 0.695, invert=False)
    stamp_arc_text("UNIVERSITY", 150.0, -13.5, 0.695, invert=True)

    # Brass inlay border
    border = (x < 10) | (x >= s - 10) | (y < 10) | (y >= s - 10)
    img[border, 0:3] = [0.46, 0.36, 0.14]
    return make_packed_image('DSAI_Purdue_Seal_Tex', img)


def gen_neural_net_image():
    """Generate glowing blue-purple neural-network graphic wall texture (512x256)."""
    w, h = 512, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = x / w
    v = y / h
    img = np.zeros((h, w, 4), dtype=np.float32)
    # Deep indigo-to-violet-to-cyan gradient
    img[:, :, 0] = 0.14 + 0.22 * np.sin(u * 3.14) + 0.12 * (1.0 - v)
    img[:, :, 1] = 0.16 + 0.28 * np.sin((u + 0.3) * 3.14) * (1.0 - 0.3 * v)
    img[:, :, 2] = 0.48 + 0.35 * (1.0 - 0.4 * v)
    img[:, :, 3] = 1.0

    rng = np.random.default_rng(2024)
    nodes = rng.uniform([0.05, 0.08], [0.95, 0.92], (34, 2))
    # Draw glowing network connections
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            d = math.hypot(nodes[i, 0] - nodes[j, 0], nodes[i, 1] - nodes[j, 1])
            if d < 0.26:
                x0, y0 = nodes[i, 0] * w, nodes[i, 1] * h
                x1, y1 = nodes[j, 0] * w, nodes[j, 1] * h
                dx, dy = x1 - x0, y1 - y0
                l2 = dx * dx + dy * dy + 1e-6
                t = np.clip(((x - x0) * dx + (y - y0) * dy) / l2, 0.0, 1.0)
                dist = np.hypot(x - (x0 + t * dx), y - (y0 + t * dy))
                glow = np.exp(-(dist * dist) / 3.5) * 0.32
                img[:, :, 0] += glow * 0.65
                img[:, :, 1] += glow * 0.85
                img[:, :, 2] += glow * 1.0
    # Draw bokeh / node orbs
    for i, (nu, nv) in enumerate(nodes):
        dist = np.hypot(x - nu * w, y - nv * h)
        rad = 6.0 if i % 3 else 14.0
        g = np.exp(-(dist * dist) / (rad * rad))
        if i % 4 == 0:
            col = (0.95, 0.65, 0.45)  # warm peach bokeh like photo
        elif i % 3 == 0:
            col = (0.45, 0.92, 1.0)   # cyan node
        else:
            col = (0.85, 0.78, 1.0)   # bright white-violet node
        for c in range(3):
            img[:, :, c] += g * col[c] * 0.75
    # Subtle vertical glass panel seams
    for px in [128, 256, 384]:
        img[:, px - 1:px + 1, 0:3] *= 0.65
    np.clip(img, 0.0, 1.0, out=img)
    return make_packed_image('DSAI_NeuralNet_Wall_Tex', img)


def gen_donor_wall_image():
    """Generate pale geometric tile Donor Recognition Wall texture (512x256)."""
    w, h = 512, 256
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    img = np.zeros((h, w, 4), dtype=np.float32)
    # Pale cream geometric patchwork background
    bx = (x // 32).astype(np.int32)
    by = (y // 32).astype(np.int32)
    pat = ((bx * 7 + by * 13) % 5) * 0.018
    img[:, :, 0] = 0.84 + pat
    img[:, :, 1] = 0.82 + pat * 0.9
    img[:, :, 2] = 0.76 + pat * 0.8
    img[:, :, 3] = 1.0
    # Vertical panel joints
    for px in [128, 256, 384]:
        img[:, px - 1:px + 1, 0:3] *= 0.85
    # Three white acrylic donor plaques in center
    for px0, px1 in [(162, 218), (228, 284), (294, 350)]:
        img[90:200, px0:px1, 0:3] = [0.95, 0.95, 0.94]
        # simulated text lines
        for row in range(104, 192, 8):
            img[row:row + 2, px0 + 8:px1 - 8, 0:3] = [0.28, 0.28, 0.30]
    # Header bar "IN GRATITUDE TO OUR DONORS"
    img[66:82, 162:350, 0:3] = [0.96, 0.96, 0.95]
    img[72:76, 185:327, 0:3] = [0.20, 0.20, 0.22]
    return make_packed_image('DSAI_Donor_Wall_Tex', img)


def gen_sign_image(name, text_lines, bg=(0.76, 0.72, 0.63), fg=(0.14, 0.13, 0.12)):
    """Generate crisp bitmap text plaque using a compact 5x7 pixel font."""
    FONT = {
        'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
        'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
        'C': ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
        'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
        'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
        'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
        'G': ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
        'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
        'I': ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
        'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
        'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
        'M': ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
        'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
        'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
        'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
        'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
        'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
        'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
        'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
        'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
        'W': ["10001", "10001", "10001", "10001", "10101", "11011", "10001"],
        'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
        'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
        '0': ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
        '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
        '3': ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
        '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
        ' ': ["00000"] * 7,
    }
    w, h = 512, 128
    img = np.zeros((h, w, 4), dtype=np.float32)
    img[:, :, 0:3] = bg
    img[:, :, 3] = 1.0
    scale = 3 if len(text_lines) == 1 else 2
    nlines = len(text_lines)
    line_h = 7 * scale + 6
    y_start = max(4, (h - nlines * line_h) // 2)
    for li, line in enumerate(text_lines):
        line = line.upper()
        tw = len(line) * 6 * scale
        x_start = max(4, (w - tw) // 2)
        for ci, ch in enumerate(line):
            glyph = FONT.get(ch, FONT[' '])
            for gy in range(7):
                for gx in range(5):
                    if glyph[gy][gx] == '1':
                        yy = y_start + li * line_h + gy * scale
                        xx = x_start + ci * 6 * scale + gx * scale
                        if yy + scale <= h and xx + scale <= w:
                            img[yy:yy + scale, xx:xx + scale, 0:3] = fg
    return make_packed_image(name, img)


# ---------------------------------------------------------------------------
# PBR Material Library
# ---------------------------------------------------------------------------
def build_materials():
    M = {}

    def simple_mat(name, col, rough=0.7, metal=0.0, coat=0.0, emit=None, emit_str=0.0):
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

    # 1. Purdue Warm Red Running-Bond Brick (building-aligned U+V, Z metric mapping -> identical crisp bricks on ALL 4 faces!)
    # U + V = X*(UX+VX) + Y*(UY+VY) = 0.120638*X + 1.409059*Y -> changes at exact rate 1.000 m/m along BOTH U and V!
    brick = simple_mat('DSAI_Brick', (0.31, 0.088, 0.056), rough=0.84)
    nt = brick.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    comb = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], comb.inputs['Vector'])
    mul_x = ns.new('ShaderNodeMath'); mul_x.operation = 'MULTIPLY'; mul_x.inputs[1].default_value = UX + VX
    mul_y = ns.new('ShaderNodeMath'); mul_y.operation = 'MULTIPLY'; mul_y.inputs[1].default_value = UY + VY
    lk.new(comb.outputs['X'], mul_x.inputs[0]); lk.new(comb.outputs['Y'], mul_y.inputs[0])
    add_uv = ns.new('ShaderNodeMath'); add_uv.operation = 'ADD'
    lk.new(mul_x.outputs['Value'], add_uv.inputs[0]); lk.new(mul_y.outputs['Value'], add_uv.inputs[1])
    cvec = ns.new('ShaderNodeCombineXYZ')
    lk.new(add_uv.outputs['Value'], cvec.inputs['X'])
    lk.new(comb.outputs['Z'], cvec.inputs['Y'])
    btex = ns.new('ShaderNodeTexBrick')
    btex.offset = 0.5; btex.inputs['Scale'].default_value = 2.35
    btex.inputs['Mortar Size'].default_value = 0.036; btex.inputs['Mortar Smooth'].default_value = 0.02
    btex.inputs['Brick Width'].default_value = 0.68; btex.inputs['Row Height'].default_value = 0.25
    btex.inputs['Color1'].default_value = (0.44, 0.108, 0.056, 1.0)
    btex.inputs['Color2'].default_value = (0.19, 0.048, 0.028, 1.0)
    btex.inputs['Mortar'].default_value = (0.64, 0.60, 0.52, 1.0)
    lk.new(cvec.outputs['Vector'], btex.inputs['Vector'])
    lk.new(btex.outputs['Color'], bs.inputs['Base Color'])
    bmp = ns.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.44; bmp.inputs['Distance'].default_value = 0.018
    lk.new(btex.outputs['Fac'], bmp.inputs['Height']); lk.new(bmp.outputs['Normal'], bs.inputs['Normal'])

    # 2. Dark Accent Brick (grid-bond architectural brick for spandrel frames & canopy frieze, UV+Z aligned!)
    dbrick = simple_mat('DSAI_BrickDark', (0.20, 0.060, 0.042), rough=0.86)
    nt = dbrick.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    comb = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], comb.inputs['Vector'])
    mx2 = ns.new('ShaderNodeMath'); mx2.operation = 'MULTIPLY'; mx2.inputs[1].default_value = UX + VX
    my2 = ns.new('ShaderNodeMath'); my2.operation = 'MULTIPLY'; my2.inputs[1].default_value = UY + VY
    lk.new(comb.outputs['X'], mx2.inputs[0]); lk.new(comb.outputs['Y'], my2.inputs[0])
    auv2 = ns.new('ShaderNodeMath'); auv2.operation = 'ADD'
    lk.new(mx2.outputs['Value'], auv2.inputs[0]); lk.new(my2.outputs['Value'], auv2.inputs[1])
    cv2 = ns.new('ShaderNodeCombineXYZ')
    lk.new(auv2.outputs['Value'], cv2.inputs['X']); lk.new(comb.outputs['Z'], cv2.inputs['Y'])
    btex = ns.new('ShaderNodeTexBrick'); btex.offset = 0.0; btex.inputs['Scale'].default_value = 4.2
    btex.inputs['Brick Width'].default_value = 0.50; btex.inputs['Row Height'].default_value = 0.25
    btex.inputs['Mortar Size'].default_value = 0.025
    btex.inputs['Color1'].default_value = (0.24, 0.072, 0.048, 1.0)
    btex.inputs['Color2'].default_value = (0.17, 0.050, 0.036, 1.0)
    btex.inputs['Mortar'].default_value = (0.44, 0.40, 0.35, 1.0)
    lk.new(cv2.outputs['Vector'], btex.inputs['Vector'])
    lk.new(btex.outputs['Color'], bs.inputs['Base Color'])

    # 3. Pale Indiana Limestone (warm buff/cream with subtle stone noise)
    lime = simple_mat('DSAI_Limestone', (0.76, 0.72, 0.63), rough=0.76)
    nt = lime.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    noise = ns.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 2.8; noise.inputs['Detail'].default_value = 6.0
    ramp = ns.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = (0.71, 0.67, 0.58, 1.0)
    ramp.color_ramp.elements[1].position = 0.78; ramp.color_ramp.elements[1].color = (0.81, 0.77, 0.69, 1.0)
    lk.new(geom.outputs['Position'], noise.inputs['Vector'])
    lk.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    lk.new(ramp.outputs['Color'], bs.inputs['Base Color'])
    bmp = ns.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.08; bmp.inputs['Distance'].default_value = 0.008
    lk.new(noise.outputs['Fac'], bmp.inputs['Height']); lk.new(bmp.outputs['Normal'], bs.inputs['Normal'])

    # 4. Green-Glazed Ceramic Accent Tile (signature 1980s Schleman/DSAI detail!)
    simple_mat('DSAI_GreenTile', (0.11, 0.24, 0.16), rough=0.22, coat=0.6)

    # 5. Dark Bronze Architectural Aluminum (window frames, mullions, eaves, soffits)
    simple_mat('DSAI_DarkBronze', (0.055, 0.048, 0.044), rough=0.34, metal=0.68)
    simple_mat('DSAI_CopperGutter', (0.16, 0.27, 0.22), rough=0.45, metal=0.55)

    # 6. Realistic Transparent Architectural Glazing (lets daylight & interior show cleanly!)
    glass = bpy.data.materials.new('DSAI_Glass')
    glass.use_nodes = True
    nt = glass.node_tree; ns = nt.nodes; lk = nt.links
    bs = ns['Principled BSDF']
    bs.inputs['Base Color'].default_value = (0.14, 0.22, 0.27, 1.0)
    bs.inputs['Roughness'].default_value = 0.05
    bs.inputs['IOR'].default_value = 1.52
    if 'Transmission Weight' in bs.inputs:
        bs.inputs['Transmission Weight'].default_value = 0.82
    bs.inputs['Alpha'].default_value = 0.34
    # Mix with Transparent BSDF for clean Cycles light passage without noisy caustics
    out = ns['Material Output']
    tr = ns.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.72, 0.80, 0.84, 1.0)
    lp = ns.new('ShaderNodeLightPath')
    mix = ns.new('ShaderNodeMixShader')
    mix2 = ns.new('ShaderNodeMixShader')
    # Camera sees subtle reflective architectural glass (65% transparent, 35% glossy/bsdf); shadow rays pass straight through
    mix.inputs['Fac'].default_value = 0.62
    lk.new(bs.outputs['BSDF'], mix.inputs[1])
    lk.new(tr.outputs['BSDF'], mix.inputs[2])
    lk.new(lp.outputs['Is Shadow Ray'], mix2.inputs['Fac'])
    lk.new(mix.outputs['Shader'], mix2.inputs[1])
    lk.new(tr.outputs['BSDF'], mix2.inputs[2])
    lk.new(mix2.outputs['Shader'], out.inputs['Surface'])
    glass.diffuse_color = (0.12, 0.22, 0.28, 0.45)
    M['DSAI_Glass'] = glass

    # 7. Interior Crystal-Clear Architectural Glass (ZERO frosted milky fog! Fresnel glossy + pure transparent!)
    iglass = bpy.data.materials.new('DSAI_IntGlass')
    iglass.use_nodes = True
    nt = iglass.node_tree; ns = nt.nodes; lk = nt.links
    for n in list(ns):
        if n.type != 'OUTPUT_MATERIAL':
            ns.remove(n)
    out = ns['Material Output']
    tr = ns.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.95, 0.98, 0.99, 1.0)
    gl = ns.new('ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value = (0.92, 0.96, 1.0, 1.0); gl.inputs['Roughness'].default_value = 0.025
    fr = ns.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.45
    mul_f = ns.new('ShaderNodeMath'); mul_f.operation = 'MULTIPLY'; mul_f.inputs[1].default_value = 0.22
    lk.new(fr.outputs['Fac'], mul_f.inputs[0])
    mix = ns.new('ShaderNodeMixShader')
    lk.new(mul_f.outputs['Value'], mix.inputs['Fac'])
    lk.new(tr.outputs['BSDF'], mix.inputs[1]); lk.new(gl.outputs['BSDF'], mix.inputs[2])
    lp = ns.new('ShaderNodeLightPath')
    mix2 = ns.new('ShaderNodeMixShader')
    lk.new(lp.outputs['Is Shadow Ray'], mix2.inputs['Fac'])
    lk.new(mix.outputs['Shader'], mix2.inputs[1]); lk.new(tr.outputs['BSDF'], mix2.inputs[2])
    lk.new(mix2.outputs['Shader'], out.inputs['Surface'])
    iglass.diffuse_color = (0.85, 0.94, 0.98, 0.15)
    M['DSAI_IntGlass'] = iglass

    # 7b. Bright Daylight Skylight Glazing (passes 100% sky/sun daylight & diffuse rays cleanly into East Stairwell!)
    sglass = bpy.data.materials.new('DSAI_SkylightGlass')
    sglass.use_nodes = True
    nt = sglass.node_tree; ns = nt.nodes; lk = nt.links
    for n in list(ns):
        if n.type != 'OUTPUT_MATERIAL':
            ns.remove(n)
    out = ns['Material Output']
    tr_sky = ns.new('ShaderNodeBsdfTransparent'); tr_sky.inputs['Color'].default_value = (1.0, 1.0, 1.0, 1.0)
    em_sky = ns.new('ShaderNodeEmission'); em_sky.inputs['Color'].default_value = (0.88, 0.94, 1.0, 1.0); em_sky.inputs['Strength'].default_value = 2.4
    lp = ns.new('ShaderNodeLightPath')
    mix_cam = ns.new('ShaderNodeMixShader')
    # Camera looking up sees bright natural sky-lit glass; shadow/diffuse rays pass 100% unobstructed daylight!
    lk.new(lp.outputs['Is Camera Ray'], mix_cam.inputs['Fac'])
    lk.new(tr_sky.outputs['BSDF'], mix_cam.inputs[1]); lk.new(em_sky.outputs['Emission'], mix_cam.inputs[2])
    lk.new(mix_cam.outputs['Shader'], out.inputs['Surface'])
    sglass.diffuse_color = (0.88, 0.95, 1.0, 0.25)
    M['DSAI_SkylightGlass'] = sglass

    # 8. Terracotta Clay Barrel-Tile Roof (corrugated scalloped barrel-tile waves + stepped course bump in building UV!)
    roof = simple_mat('DSAI_TileRoof', (0.44, 0.145, 0.082), rough=0.58)
    nt = roof.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    sep = ns.new('ShaderNodeSeparateXYZ'); lk.new(geom.outputs['Position'], sep.inputs['Vector'])
    # Project world XY onto building U and V axes so barrel ribs run cleanly up-slope & courses horizontally!
    mu1 = ns.new('ShaderNodeMath'); mu1.operation = 'MULTIPLY'; mu1.inputs[1].default_value = UX
    mu2 = ns.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = UY
    lk.new(sep.outputs['X'], mu1.inputs[0]); lk.new(sep.outputs['Y'], mu2.inputs[0])
    u_co = ns.new('ShaderNodeMath'); u_co.operation = 'ADD'; lk.new(mu1.outputs['Value'], u_co.inputs[0]); lk.new(mu2.outputs['Value'], u_co.inputs[1])
    mv1 = ns.new('ShaderNodeMath'); mv1.operation = 'MULTIPLY'; mv1.inputs[1].default_value = VX
    mv2 = ns.new('ShaderNodeMath'); mv2.operation = 'MULTIPLY'; mv2.inputs[1].default_value = VY
    lk.new(sep.outputs['X'], mv1.inputs[0]); lk.new(sep.outputs['Y'], mv2.inputs[0])
    v_co = ns.new('ShaderNodeMath'); v_co.operation = 'ADD'; lk.new(mv1.outputs['Value'], v_co.inputs[0]); lk.new(mv2.outputs['Value'], v_co.inputs[1])
    # Scalloped barrel ribs using sin wave along BOTH U+V and Z (visible from every roof slope & eye level!)
    uv_add = ns.new('ShaderNodeMath'); uv_add.operation = 'ADD'; lk.new(u_co.outputs['Value'], uv_add.inputs[0]); lk.new(v_co.outputs['Value'], uv_add.inputs[1])
    rvec = ns.new('ShaderNodeCombineXYZ')
    lk.new(uv_add.outputs['Value'], rvec.inputs['X'])
    lk.new(sep.outputs['Z'], rvec.inputs['Y'])
    # Corrugated vertical barrel-tile ribs (~0.24 m spacing)
    wave_rib = ns.new('ShaderNodeTexWave'); wave_rib.wave_type = 'BANDS'; wave_rib.bands_direction = 'X'
    wave_rib.wave_profile = 'SIN'; wave_rib.inputs['Scale'].default_value = 4.2; wave_rib.inputs['Distortion'].default_value = 0.0
    lk.new(rvec.outputs['Vector'], wave_rib.inputs['Vector'])
    # Horizontal overlapping clay-tile lap courses (~0.32 m vertical step)
    btex = ns.new('ShaderNodeTexBrick'); btex.offset = 0.5; btex.inputs['Scale'].default_value = 3.8
    btex.inputs['Brick Width'].default_value = 0.32; btex.inputs['Row Height'].default_value = 0.28
    btex.inputs['Mortar Size'].default_value = 0.045; btex.inputs['Mortar Smooth'].default_value = 0.15
    btex.inputs['Color1'].default_value = (0.48, 0.155, 0.088, 1.0)
    btex.inputs['Color2'].default_value = (0.33, 0.105, 0.062, 1.0)
    btex.inputs['Mortar'].default_value = (0.14, 0.048, 0.030, 1.0)
    lk.new(rvec.outputs['Vector'], btex.inputs['Vector'])
    # Combine wave barrel rib shading with clay tile color variation
    mix_col = ns.new('ShaderNodeMix'); mix_col.data_type = 'RGBA'; mix_col.blend_type = 'MULTIPLY'; mix_col.inputs['Factor'].default_value = 0.38
    lk.new(btex.outputs['Color'], mix_col.inputs['A']); lk.new(wave_rib.outputs['Color'], mix_col.inputs['B'])
    lk.new(mix_col.outputs['Result'], bs.inputs['Base Color'])
    # Combine barrel-rib height + course lap for crisp scalloped roof bump!
    h_add = ns.new('ShaderNodeMath'); h_add.operation = 'ADD'
    lk.new(wave_rib.outputs['Fac'], h_add.inputs[0]); lk.new(btex.outputs['Fac'], h_add.inputs[1])
    bmp = ns.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.72; bmp.inputs['Distance'].default_value = 0.055
    lk.new(h_add.outputs['Value'], bmp.inputs['Height']); lk.new(bmp.outputs['Normal'], bs.inputs['Normal'])

    # 9. Flat Membrane Roof, Concrete, Pavers, Green Roof
    simple_mat('DSAI_FlatRoof', (0.42, 0.42, 0.40), rough=0.88)
    simple_mat('DSAI_Concrete', (0.56, 0.55, 0.52), rough=0.78)
    # Modular square concrete paver grid for Green Roof Terrace
    pav = simple_mat('DSAI_Paver', (0.72, 0.71, 0.68), rough=0.80)
    nt = pav.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    ptex = ns.new('ShaderNodeTexBrick'); ptex.offset = 0.0; ptex.inputs['Scale'].default_value = 1.6
    ptex.inputs['Brick Width'].default_value = 1.0; ptex.inputs['Row Height'].default_value = 1.0
    ptex.inputs['Mortar Size'].default_value = 0.02; ptex.inputs['Mortar Smooth'].default_value = 0.05
    ptex.inputs['Color1'].default_value = (0.74, 0.73, 0.70, 1.0)
    ptex.inputs['Color2'].default_value = (0.67, 0.66, 0.63, 1.0)
    ptex.inputs['Mortar'].default_value = (0.36, 0.35, 0.33, 1.0)
    lk.new(geom.outputs['Position'], ptex.inputs['Vector'])
    lk.new(ptex.outputs['Color'], bs.inputs['Base Color'])
    pbmp = ns.new('ShaderNodeBump'); pbmp.inputs['Strength'].default_value = 0.14; pbmp.inputs['Distance'].default_value = 0.008
    lk.new(ptex.outputs['Fac'], pbmp.inputs['Height']); lk.new(pbmp.outputs['Normal'], bs.inputs['Normal'])
    simple_mat('DSAI_RedRail', (0.48, 0.17, 0.12), rough=0.45, metal=0.35)
    simple_mat('DSAI_WeatheredWood', (0.30, 0.26, 0.21), rough=0.85)
    simple_mat('DSAI_SedumSoil', (0.18, 0.14, 0.10), rough=0.95)
    # Lush green sedum with color variation
    sed = simple_mat('DSAI_Sedum', (0.20, 0.36, 0.10), rough=0.92)
    nt = sed.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    n = ns.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5.5; n.inputs['Detail'].default_value = 8.0
    rp = ns.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = 0.3; rp.color_ramp.elements[0].color = (0.11, 0.24, 0.06, 1.0)
    rp.color_ramp.elements[1].position = 0.72; rp.color_ramp.elements[1].color = (0.34, 0.48, 0.12, 1.0)
    lk.new(geom.outputs['Position'], n.inputs['Vector']); lk.new(n.outputs['Fac'], rp.inputs['Fac'])
    lk.new(rp.outputs['Color'], bs.inputs['Base Color'])
    bmp = ns.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.35; bmp.inputs['Distance'].default_value = 0.04
    lk.new(n.outputs['Fac'], bmp.inputs['Height']); lk.new(bmp.outputs['Normal'], bs.inputs['Normal'])

    # 10. Interior Architectural & Furniture Materials
    simple_mat('DSAI_Terrazzo', (0.86, 0.85, 0.82), rough=0.22, coat=0.45)
    simple_mat('DSAI_SlateTile', (0.20, 0.22, 0.24), rough=0.45)
    # Patterned grey commercial carpet tile
    carp = simple_mat('DSAI_Carpet', (0.48, 0.50, 0.52), rough=0.92)
    nt = carp.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
    geom = ns.new('ShaderNodeNewGeometry')
    n = ns.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 7.0
    rp = ns.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = 0.35; rp.color_ramp.elements[0].color = (0.36, 0.39, 0.43, 1.0)
    rp.color_ramp.elements[1].position = 0.70; rp.color_ramp.elements[1].color = (0.68, 0.69, 0.70, 1.0)
    lk.new(geom.outputs['Position'], n.inputs['Vector']); lk.new(n.outputs['Fac'], rp.inputs['Fac'])
    lk.new(rp.outputs['Color'], bs.inputs['Base Color'])

    simple_mat('DSAI_WhiteWall', (0.92, 0.92, 0.91), rough=0.72)
    simple_mat('DSAI_CeilingWhite', (0.93, 0.93, 0.92), rough=0.76)
    simple_mat('DSAI_Oak', (0.58, 0.37, 0.17), rough=0.42)
    simple_mat('DSAI_CharcoalSteel', (0.14, 0.15, 0.16), rough=0.42, metal=0.55)
    simple_mat('DSAI_Stainless', (0.76, 0.78, 0.80), rough=0.22, metal=0.92)
    simple_mat('DSAI_Marble', (0.88, 0.88, 0.87), rough=0.18, coat=0.5)
    simple_mat('DSAI_RoyalBlue', (0.06, 0.24, 0.62), rough=0.55)
    simple_mat('DSAI_NavyFabric', (0.08, 0.16, 0.34), rough=0.85)
    simple_mat('DSAI_TealFabric', (0.04, 0.36, 0.42), rough=0.82)
    simple_mat('DSAI_PurpleFabric', (0.32, 0.18, 0.42), rough=0.85)
    simple_mat('DSAI_CharcoalFabric', (0.18, 0.18, 0.19), rough=0.85)
    simple_mat('DSAI_WhiteShell', (0.92, 0.92, 0.91), rough=0.32)
    simple_mat('DSAI_GreenChair', (0.24, 0.38, 0.18), rough=0.55)
    simple_mat('DSAI_Whiteboard', (0.95, 0.96, 0.97), rough=0.15, coat=0.6)
    simple_mat('DSAI_ServerBlack', (0.05, 0.05, 0.06), rough=0.48, metal=0.6)
    simple_mat('DSAI_ServerLED', (0.10, 0.95, 0.42), rough=0.2, emit=(0.15, 1.0, 0.45), emit_str=3.5)
    simple_mat('DSAI_MonitorScreen', (0.10, 0.22, 0.36), rough=0.18, emit=(0.18, 0.38, 0.62), emit_str=1.2)
    simple_mat('DSAI_LinearLED', (1.0, 0.97, 0.92), rough=0.15, emit=(1.0, 0.97, 0.92), emit_str=8.5)
    simple_mat('DSAI_ExitSign', (0.15, 0.90, 0.35), rough=0.2, emit=(0.15, 0.95, 0.35), emit_str=3.0)

    # 11. Packed-Image Feature Materials
    def image_mat(name, img, rough=0.35, emit_str=0.0, coat=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree; ns = nt.nodes; lk = nt.links; bs = ns['Principled BSDF']
        tex = ns.new('ShaderNodeTexImage'); tex.image = img
        lk.new(tex.outputs['Color'], bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = rough
        if 'Coat Weight' in bs.inputs:
            bs.inputs['Coat Weight'].default_value = coat
        if emit_str > 0:
            lk.new(tex.outputs['Color'], bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value = emit_str
        M[name] = m
        return m

    image_mat('DSAI_PurdueSeal', gen_purdue_seal_image(), rough=0.20, coat=0.45)
    image_mat('DSAI_NeuralWall', gen_neural_net_image(), rough=0.28, emit_str=0.32, coat=0.22)
    image_mat('DSAI_DonorWall', gen_donor_wall_image(), rough=0.28, coat=0.2)
    return M


# ---------------------------------------------------------------------------
# Mesh Batcher (groups geometry by semantic object & material for fast clean asset)
# ---------------------------------------------------------------------------
class MeshBucket:
    def __init__(self, obj_name, mat):
        self.obj_name = obj_name
        self.mat = mat
        self.verts = []
        self.faces = []
        self.uvs = []  # per-face list of (u, v) tuples or None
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
            uvz_to_world(u0, v0, z0), uvz_to_world(u1, v0, z0),
            uvz_to_world(u1, v1, z0), uvz_to_world(u0, v1, z0),
            uvz_to_world(u0, v0, z1), uvz_to_world(u1, v0, z1),
            uvz_to_world(u1, v1, z1), uvz_to_world(u0, v1, z1),
        ]
        # Outward-facing quads (right-hand rule in (U, V, Z) since det(U, V) = +1!)
        self.add_quad(c[0], c[3], c[2], c[1])  # bottom (-Z)
        self.add_quad(c[4], c[5], c[6], c[7], uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if top_uv else None)  # top (+Z)
        self.add_quad(c[0], c[1], c[5], c[4], uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if front_uv == '-V' else None)  # -V (SE)
        self.add_quad(c[2], c[3], c[7], c[6], uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if front_uv == '+V' else None)  # +V (NW)
        self.add_quad(c[3], c[0], c[4], c[7], uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if front_uv == '-U' else None)  # -U (SW)
        self.add_quad(c[1], c[2], c[6], c[5], uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if front_uv == '+U' else None)  # +U (NE)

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

    def add_cyl_uvz(self, cu, cv, z0, z1, r, segs=12):
        bot = [uvz_to_world(cu + r * math.cos(2 * math.pi * i / segs),
                            cv + r * math.sin(2 * math.pi * i / segs), z0) for i in range(segs)]
        top = [uvz_to_world(cu + r * math.cos(2 * math.pi * i / segs),
                            cv + r * math.sin(2 * math.pi * i / segs), z1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self.add_quad(bot[i], bot[j], top[j], top[i])
        self.add_poly(list(reversed(bot)))
        self.add_poly(top)

    def add_prism_uvz(self, poly_uv, z0, z1):
        """Extrude a CCW 2D polygon in (U, V) from z0 to z1."""
        n = len(poly_uv)
        if n < 3:
            return
        # Ensure CCW orientation via signed area
        area = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        if area < 0:
            poly_uv = list(reversed(poly_uv))
        bot = [uvz_to_world(u, v, z0) for u, v in poly_uv]
        top = [uvz_to_world(u, v, z1) for u, v in poly_uv]
        for i in range(n):
            j = (i + 1) % n
            self.add_quad(bot[i], bot[j], top[j], top[i])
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
        # Apply per-face smooth shading for sculpted curved furniture & organic foliage
        if any(self.smooth_flags):
            for fi, poly in enumerate(me.polygons):
                if fi < len(self.smooth_flags) and self.smooth_flags[fi]:
                    poly.use_smooth = True
        # NOTE: Do NOT call bmesh.ops.recalc_face_normals on unshared quads (it randomly flips loose faces inward!)
        # All emitters produce exact outward-facing CCW winding!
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
            self.buckets[key] = MeshBucket(f'DSAI_{group}_{mat_name.replace("DSAI_", "")}', self.mats[mat_name])
        return self.buckets[key]

    def box(self, group, mat_name, u0, u1, v0, v1, z0, z1, top_uv=False, front_uv=None):
        self.get(group, mat_name).add_box_uvz(u0, u1, v0, v1, z0, z1, top_uv=top_uv, front_uv=front_uv)

    def rbox(self, group, mat_name, cu, cv, cz, du, dv, dz, yaw_deg=0.0):
        self.get(group, mat_name).add_rot_box_uvz(cu, cv, cz, du, dv, dz, yaw_deg)

    def cyl(self, group, mat_name, cu, cv, z0, z1, r, segs=12):
        self.get(group, mat_name).add_cyl_uvz(cu, cv, z0, z1, r, segs)

    def hcyl_u(self, group, mat_name, u0, u1, cv, cz, r, segs=16):
        """Horizontal cylinder running along U from u0..u1 centered at (cv, cz) with strict outward normals."""
        b = self.get(group, mat_name)
        p0 = [uvz_to_world(u0, cv + r * math.cos(2 * math.pi * i / segs),
                           cz + r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
        p1 = [uvz_to_world(u1, cv + r * math.cos(2 * math.pi * i / segs),
                           cz + r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            b.add_quad(p0[i], p0[j], p1[j], p1[i], smooth=True)
        b.add_poly(list(reversed(p0)))
        b.add_poly(p1)

    def rod(self, group, mat_name, p0_uvz, p1_uvz, r0, r1=None, segs=10):
        """True 3D arbitrary-axis tapered cylinder from p0_uvz to p1_uvz (slender splayed oak legs & chrome wireframes!)."""
        if r1 is None:
            r1 = r0
        w0 = Vector(uvz_to_world(*p0_uvz))
        w1 = Vector(uvz_to_world(*p1_uvz))
        axis = w1 - w0
        length = axis.length
        if length < 1e-5:
            return
        ez = axis / length
        ref = Vector((0.0, 0.0, 1.0)) if abs(ez.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        ex = ez.cross(ref).normalized()
        ey = ez.cross(ex).normalized()
        ring0 = [tuple(w0 + (ex * math.cos(2 * math.pi * i / segs) + ey * math.sin(2 * math.pi * i / segs)) * r0) for i in range(segs)]
        ring1 = [tuple(w1 + (ex * math.cos(2 * math.pi * i / segs) + ey * math.sin(2 * math.pi * i / segs)) * r1) for i in range(segs)]
        b = self.get(group, mat_name)
        for i in range(segs):
            j = (i + 1) % segs
            b.add_quad(ring0[i], ring0[j], ring1[j], ring1[i], smooth=True)
        b.add_poly(list(reversed(ring0)))
        b.add_poly(ring1)

    def dome(self, group, mat_name, cu, cv, z0, rx, ry, h, segs=10, rings=4):
        """Smooth organic rounded foliage mound/cushion (zero flat-topped cylinder drums!)."""
        b = self.get(group, mat_name)
        levels = []
        for r_i in range(rings):
            phi = (math.pi / 2.0) * (r_i / rings)
            cr = math.cos(phi)
            zs = z0 + h * math.sin(phi)
            ring = [uvz_to_world(cu + rx * cr * math.cos(2 * math.pi * s / segs),
                                 cv + ry * cr * math.sin(2 * math.pi * s / segs), zs) for s in range(segs)]
            levels.append(ring)
        apex = uvz_to_world(cu, cv, z0 + h)
        for r_i in range(rings - 1):
            for s in range(segs):
                sn = (s + 1) % segs
                b.add_quad(levels[r_i][s], levels[r_i][sn], levels[r_i + 1][sn], levels[r_i + 1][s], smooth=True)
        for s in range(segs):
            sn = (s + 1) % segs
            b.add_poly([levels[-1][s], levels[-1][sn], apex], smooth=True)

    def sloped_u(self, group, mat_name, u0, u1, v0, v1, z0_lo, z0_hi, z1_lo, z1_hi):
        """Smooth sloped 3D prism along U (for continuous stair stringers, sloped glass & handrails)."""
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

    def sloped_v(self, group, mat_name, u0, u1, v0, v1, z0_lo, z0_hi, z1_lo, z1_hi):
        """Smooth sloped 3D prism along V (for continuous stair stringers & sloped pipe handrails)."""
        c = [
            uvz_to_world(u0, v0, z0_lo), uvz_to_world(u1, v0, z0_lo),
            uvz_to_world(u1, v1, z1_lo), uvz_to_world(u0, v1, z1_lo),
            uvz_to_world(u0, v0, z0_hi), uvz_to_world(u1, v0, z0_hi),
            uvz_to_world(u1, v1, z1_hi), uvz_to_world(u0, v1, z1_hi),
        ]
        b = self.get(group, mat_name)
        b.add_quad(c[0], c[3], c[2], c[1])
        b.add_quad(c[4], c[5], c[6], c[7])
        b.add_quad(c[0], c[1], c[5], c[4])
        b.add_quad(c[2], c[3], c[7], c[6])
        b.add_quad(c[3], c[0], c[4], c[7])
        b.add_quad(c[1], c[2], c[6], c[5])

    def add_3d_text(self, name, body, u, v, z, facing, size, extrude, mat_name):
        """Create crisp true 3D extruded architectural lettering mesh (zero pixelated stickers!)."""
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
        # Orient text upright facing outward along -U (SW), +V (NW), +U (NE), or +V interior
        if facing == '-U':
            # Text local +X runs along -V (left-to-right when facing SW wall from outside!), +Y = +Z, +Z_normal = -U
            yaw = ANG_U - math.pi / 2.0
            ob.rotation_euler = (math.pi / 2.0, 0.0, yaw)
        elif facing == '+V':
            # Facing +V (NW exterior or interior wall facing north): local +X = -U (left-to-right when looking from +V toward -V)
            yaw = ANG_U + math.pi
            ob.rotation_euler = (math.pi / 2.0, 0.0, yaw)
        elif facing == '-V':
            # Facing -V (SE exterior): local +X = +U
            yaw = ANG_U
            ob.rotation_euler = (math.pi / 2.0, 0.0, yaw)
        elif facing == '+U':
            yaw = ANG_U + math.pi / 2.0
            ob.rotation_euler = (math.pi / 2.0, 0.0, yaw)
        bpy.context.view_layer.update()
        # Convert font curve to clean static mesh so asset has 0 font dependencies & exact bounds
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        me.materials.append(self.mats[mat_name])
        mob = bpy.data.objects.new(name, me)
        mob.matrix_world = ob.matrix_world.copy()
        self.coll.objects.link(mob)
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.curves.remove(fc, do_unlink=True)
        return mob

    def prism(self, group, mat_name, poly_uv, z0, z1):
        self.get(group, mat_name).add_prism_uvz(poly_uv, z0, z1)

    def quad(self, group, mat_name, p0, p1, p2, p3, uv=None):
        self.get(group, mat_name).add_quad(p0, p1, p2, p3, uv=uv)

    def commit_all(self):
        objs = []
        for b in self.buckets.values():
            ob = b.build(self.coll)
            if ob:
                objs.append(ob)
        return objs


# ---------------------------------------------------------------------------
# True Punched Masonry Wall + Window & Portal Builders
# ---------------------------------------------------------------------------
def add_punched_wall(B, axis, fixed_coord, s0, s1, z0, z1, thickness, outward_sign,
                     openings, group='ExtWall', mat='DSAI_Brick', interior_white=True):
    """Build a true 3D punched wall along axis ('U' or 'V') with real rectangular cutouts,
    clean 12mm air gap to interior white drywall finish (zero coplanar brick/drywall z-fighting!),
    and 4-sided white drywall interior window reveals (zero exposed exterior red brick inside rooms!).
    """
    c_brick_in = fixed_coord - outward_sign * (thickness - 0.065)
    c_dry_out = fixed_coord - outward_sign * (thickness - 0.052)  # 13mm cavity -> ZERO coplanar brick/drywall!
    c_dry_in = fixed_coord - outward_sign * thickness
    c_min, c_max = min(fixed_coord, c_brick_in), max(fixed_coord, c_brick_in)
    ci_min, ci_max = min(c_dry_out, c_dry_in), max(c_dry_out, c_dry_in)

    def emit(sa, sb, za, zb):
        if sb - sa < 0.01 or zb - za < 0.01:
            return
        if axis == 'V':
            B.box(group, mat, c_min, c_max, sa, sb, za, zb)
            if interior_white and zb > 0.455:
                B.box('IntWall', 'DSAI_WhiteWall', ci_min, ci_max, sa + 0.008, sb - 0.008, max(za, 0.45) + 0.004, zb - 0.008)
        else:
            B.box(group, mat, sa, sb, c_min, c_max, za, zb)
            if interior_white and zb > 0.455:
                B.box('IntWall', 'DSAI_WhiteWall', sa + 0.008, sb - 0.008, ci_min, ci_max, max(za, 0.45) + 0.004, zb - 0.008)

    # Collect horizontal Z break lines
    zs = {round(z0, 4), round(z1, 4)}
    valid_ops = []
    for oa, ob, za, zb in openings:
        oa2, ob2 = max(s0, min(oa, ob)), min(s1, max(oa, ob))
        za2, zb2 = max(z0, min(za, zb)), min(z1, max(za, zb))
        if ob2 - oa2 > 0.02 and zb2 - za2 > 0.02:
            valid_ops.append((oa2, ob2, za2, zb2))
            zs.add(round(za2, 4))
            zs.add(round(zb2, 4))
            # Crisp 4-sided interior white drywall window reveal liner (covers brick jambs/head/sill inside room!)
            if interior_white and za2 >= 0.44:
                r_out = fixed_coord - outward_sign * 0.21  # starts right behind dark bronze frame!
                r_in = c_dry_in
                r0, r1 = min(r_out, r_in), max(r_out, r_in)
                rt = 0.022
                if axis == 'V':
                    B.box('IntWall', 'DSAI_WhiteWall', r0, r1, oa2 + 0.004, oa2 + rt, za2 + 0.004, zb2 - 0.004)
                    B.box('IntWall', 'DSAI_WhiteWall', r0, r1, ob2 - rt, ob2 - 0.004, za2 + 0.004, zb2 - 0.004)
                    B.box('IntWall', 'DSAI_WhiteWall', r0, r1, oa2 + rt, ob2 - rt, zb2 - rt, zb2 - 0.004)
                    if za2 > 0.50:  # interior painted sill stool (skip for floor-to-ceiling doors!)
                        B.box('IntWall', 'DSAI_WhiteWall', r0, r1, oa2 + rt, ob2 - rt, za2 + 0.004, za2 + rt)
                else:
                    B.box('IntWall', 'DSAI_WhiteWall', oa2 + 0.004, oa2 + rt, r0, r1, za2 + 0.004, zb2 - 0.004)
                    B.box('IntWall', 'DSAI_WhiteWall', ob2 - rt, ob2 - 0.004, r0, r1, za2 + 0.004, zb2 - 0.004)
                    B.box('IntWall', 'DSAI_WhiteWall', oa2 + rt, ob2 - rt, r0, r1, zb2 - rt, zb2 - 0.004)
                    if za2 > 0.50:
                        B.box('IntWall', 'DSAI_WhiteWall', oa2 + rt, ob2 - rt, r0, r1, za2 + 0.004, za2 + rt)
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


def add_window_frame(B, axis, outer_coord, outward_sign, sa, sb, za, zb,
                     style='1980s_std', group='ExtTrim'):
    """Place recessed dark-bronze window frame (inset 8mm from masonry edges -> zero coplanar overlap!),
    mullions, transparent glazing, sill, and architectural trim.
    """
    c_frame = outer_coord - outward_sign * 0.16
    c_glass = outer_coord - outward_sign * 0.175
    f_thick = 0.095
    jamb = 0.062
    eps = 0.008  # eliminates coplanar DarkBronze vs Brick overlap at opening perimeter!

    def box_s(mat, s_lo, s_hi, z_lo, z_hi, c_lo, c_hi):
        if axis == 'V':
            B.box(group, mat, c_lo, c_hi, s_lo, s_hi, z_lo, z_hi)
        else:
            B.box(group, mat, s_lo, s_hi, c_lo, c_hi, z_lo, z_hi)

    c0, c1 = c_frame - f_thick / 2, c_frame + f_thick / 2
    sa_i, sb_i, za_i, zb_i = sa + eps, sb - eps, za + eps, zb - eps
    # Perimeter dark bronze frame (clean non-overlapping corners!)
    box_s('DSAI_DarkBronze', sa_i, sa_i + jamb, za_i, zb_i, c0, c1)
    box_s('DSAI_DarkBronze', sb_i - jamb, sb_i, za_i, zb_i, c0, c1)
    box_s('DSAI_DarkBronze', sa_i + jamb + 0.002, sb_i - jamb - 0.002, za_i, za_i + jamb, c0, c1)
    box_s('DSAI_DarkBronze', sa_i + jamb + 0.002, sb_i - jamb - 0.002, zb_i - jamb, zb_i, c0, c1)

    # Interior-visible transparent glazing pane
    box_s('DSAI_Glass', sa_i + jamb + 0.002, sb_i - jamb - 0.002, za_i + jamb + 0.002, zb_i - jamb - 0.002,
          c_glass - 0.012, c_glass + 0.012)

    if style in ('1980s_L1', '1980s_L2', '1980s_L3'):
        zt = za_i + (zb_i - za_i) * (0.74 if style != '1980s_L3' else 0.78)
        box_s('DSAI_DarkBronze', sa_i + jamb + 0.002, sb_i - jamb - 0.002, zt - 0.026, zt + 0.026, c0 + 0.004, c1 - 0.004)
        # Sill sits cleanly BELOW opening (za - 0.014 -> za - 0.098), never coplanar with brick or drywall!
        sc0 = outer_coord - outward_sign * 0.14
        sc1 = outer_coord + outward_sign * 0.065
        box_s('DSAI_Limestone' if style != '1980s_L3' else 'DSAI_DarkBronze',
              sa - 0.04, sb + 0.04, za - 0.098, za - 0.014, min(sc0, sc1), max(sc0, sc1))
    elif style == '1980s_transom':
        tc0 = outer_coord + outward_sign * 0.006
        tc1 = outer_coord + outward_sign * 0.032
        box_s('DSAI_BrickDark', sa - 0.05, sb + 0.05, zb + 0.006, zb + 0.14, min(tc0, tc1), max(tc0, tc1))
        box_s('DSAI_GreenTile', sa - 0.16, sa - 0.03, za - 0.24, za - 0.08, min(tc0, tc1), max(tc0, tc1))
        box_s('DSAI_GreenTile', sb + 0.03, sb + 0.16, za - 0.24, za - 0.08, min(tc0, tc1), max(tc0, tc1))
    elif style in ('1929_tripartite', '1929_tripartite_nokey'):
        w = sb_i - sa_i
        m1 = sa_i + w * 0.25
        m2 = sb_i - w * 0.25
        for mx in (m1, m2):
            box_s('DSAI_DarkBronze', mx - 0.042, mx + 0.042, za_i + jamb + 0.002, zb_i - jamb - 0.002, c0 + 0.004, c1 - 0.004)
        zt = za_i + (zb_i - za_i) * 0.72
        box_s('DSAI_DarkBronze', sa_i + jamb + 0.002, sb_i - jamb - 0.002, zt - 0.028, zt + 0.028, c0 + 0.006, c1 - 0.006)
        sc0 = outer_coord - outward_sign * 0.12
        sc1 = outer_coord + outward_sign * 0.08
        box_s('DSAI_Limestone', sa - 0.08, sb + 0.08, za - 0.125, za - 0.006, min(sc0, sc1), max(sc0, sc1))
        if style == '1929_tripartite':
            # Limestone lintel + raised keystone (L1 & L2 ONLY, per schleman_green_roof_north_2019.jpg!)
            box_s('DSAI_Limestone', sa - 0.10, sb + 0.10, zb + 0.006, zb + 0.26, min(sc0, sc1), max(sc0, sc1))
            sm = 0.5 * (sa + sb)
            kc1 = outer_coord + outward_sign * 0.115
            box_s('DSAI_Limestone', sm - 0.18, sm + 0.18, zb + 0.004, zb + 0.34, min(outer_coord + outward_sign * 0.01, kc1), max(outer_coord + outward_sign * 0.01, kc1))
        else:
            # L3 tripartite header: clean recessed dark-brick soldier course (NO keystone on L3!)
            tc0 = outer_coord + outward_sign * 0.006
            tc1 = outer_coord + outward_sign * 0.030
            box_s('DSAI_BrickDark', sa - 0.08, sb + 0.08, zb + 0.008, zb + 0.22, min(tc0, tc1), max(tc0, tc1))
    elif style == '1929_std':
        zt = za_i + (zb_i - za_i) * 0.62
        box_s('DSAI_DarkBronze', sa_i + jamb + 0.002, sb_i - jamb - 0.002, zt - 0.026, zt + 0.026, c0 + 0.004, c1 - 0.004)
        sc0 = outer_coord - outward_sign * 0.12
        sc1 = outer_coord + outward_sign * 0.075
        box_s('DSAI_Limestone', sa - 0.06, sb + 0.06, za - 0.115, za - 0.006, min(sc0, sc1), max(sc0, sc1))
        box_s('DSAI_Limestone', sa - 0.08, sb + 0.08, zb + 0.006, zb + 0.22, min(sc0, sc1), max(sc0, sc1))
    elif style == 'curtain_wall':
        # 4-bay floor-to-ceiling black-framed window wall (Level 2 Green Roof Lounge) + full dark-bronze floor threshold!
        n_panes = 4
        pw = (sb_i - sa_i) / n_panes
        for k in range(1, n_panes):
            mx = sa_i + k * pw
            box_s('DSAI_DarkBronze', mx - 0.04, mx + 0.04, za_i + jamb + 0.002, zb_i - jamb - 0.002, c0 + 0.004, c1 - 0.004)
        box_s('DSAI_DarkBronze', sb_i - pw + 0.04, sb_i - jamb, za_i + 2.25, za_i + 2.33, c0 + 0.004, c1 - 0.004)
        # Full-depth dark aluminum floor threshold covering brick wall sill cleanly inside & out!
        t0 = outer_coord - outward_sign * (WALL_T + 0.01)
        t1 = outer_coord + outward_sign * 0.03
        box_s('DSAI_DarkBronze', sa - 0.02, sb + 0.02, za - 0.015, za + 0.025, min(t0, t1), max(t0, t1))


def add_limestone_pier(B, u_center, v_center, du, dv, z0, z1, group='ExtTrim'):
    """Full-height rusticated pale Indiana limestone pilaster/corner pier (non-coplanar clean joints!)."""
    u0, u1 = u_center - du / 2, u_center + du / 2
    v0, v1 = v_center - dv / 2, v_center + dv / 2
    # Main stone shaft recessed slightly from water table & belt course (zero coplanar overlaps!)
    B.box(group, 'DSAI_Limestone', u0, u1, v0, v1, z0 + 0.925, 8.375)
    B.box(group, 'DSAI_Limestone', u0, u1, v0, v1, 9.385, z1 - 0.285)
    # Projecting plinth base at water table
    B.box(group, 'DSAI_Limestone', u0 - 0.06, u1 + 0.06, v0 - 0.06, v1 + 0.06, z0 + 0.004, z0 + 0.925)
    # Rustication ashlar courses (proud of shaft by 28mm, separated vertically by 60mm)
    z = z0 + 1.05
    while z < z1 - 0.45:
        if not (8.25 < z < 9.45):
            B.box(group, 'DSAI_Limestone', u0 - 0.028, u1 + 0.028, v0 - 0.028, v1 + 0.028, z, z + 0.50)
        z += 0.58
    # Belt-course capital block
    B.box(group, 'DSAI_Limestone', u0 - 0.055, u1 + 0.055, v0 - 0.055, v1 + 0.055, 8.375, 9.385)
    # Top capital under eave
    B.box(group, 'DSAI_Limestone', u0 - 0.045, u1 + 0.045, v0 - 0.045, v1 + 0.045, z1 - 0.285, z1 - 0.005)


def add_hip_roof(B, u0, u1, v0, v1, z_eave, z_ridge, ovh=0.92, skylight_uv=None, group='ExtRoof'):
    """Full hipped terracotta clay-tile roof with dark bronze soffit, hip/ridge cap ribs,
    and optional punched skylight opening skylight_uv=(su0, su1, sv0, sv1) on the -U slope!
    """
    eu0, eu1 = u0 - ovh, u1 + ovh
    ev0, ev1 = v0 - ovh, v1 + ovh
    du, dv = eu1 - eu0, ev1 - ev0
    # Dark bronze overhanging soffit + outer gutter rim (cut cleanly around skylight_uv if present -> ZERO blocked skylight!)
    if skylight_uv is None:
        B.box(group, 'DSAI_DarkBronze', eu0 + 0.14, eu1 - 0.14, ev0 + 0.14, ev1 - 0.14, z_eave - 0.24, z_eave - 0.01)
    else:
        su0, su1, sv0, sv1 = skylight_uv
        B.box(group, 'DSAI_DarkBronze', eu0 + 0.14, eu1 - 0.14, ev0 + 0.14, sv0 - 0.05, z_eave - 0.24, z_eave - 0.01)
        B.box(group, 'DSAI_DarkBronze', eu0 + 0.14, eu1 - 0.14, sv1 + 0.05, ev1 - 0.14, z_eave - 0.24, z_eave - 0.01)
        B.box(group, 'DSAI_DarkBronze', eu0 + 0.14, su0 - 0.05, sv0 - 0.04, sv1 + 0.04, z_eave - 0.24, z_eave - 0.01)
        B.box(group, 'DSAI_DarkBronze', su1 + 0.05, eu1 - 0.14, sv0 - 0.04, sv1 + 0.04, z_eave - 0.24, z_eave - 0.01)
    B.box(group, 'DSAI_DarkBronze', eu0, eu1, ev0, ev0 + 0.135, z_eave - 0.28, z_eave + 0.04)
    B.box(group, 'DSAI_DarkBronze', eu0, eu1, ev1 - 0.135, ev1, z_eave - 0.28, z_eave + 0.04)
    B.box(group, 'DSAI_DarkBronze', eu0, eu0 + 0.135, ev0 + 0.138, ev1 - 0.138, z_eave - 0.28, z_eave + 0.04)
    B.box(group, 'DSAI_DarkBronze', eu1 - 0.135, eu1, ev0 + 0.138, ev1 - 0.138, z_eave - 0.28, z_eave + 0.04)

    p0 = uvz_to_world(eu0, ev0, z_eave)
    p1 = uvz_to_world(eu1, ev0, z_eave)
    p2 = uvz_to_world(eu1, ev1, z_eave)
    p3 = uvz_to_world(eu0, ev1, z_eave)
    if du >= dv:
        inset = min(dv * 0.48, du * 0.42)
        r0 = uvz_to_world(eu0 + inset, 0.5 * (ev0 + ev1), z_ridge)
        r1 = uvz_to_world(eu1 - inset, 0.5 * (ev0 + ev1), z_ridge)
        B.quad(group, 'DSAI_TileRoof', p0, p1, r1, r0)
        B.quad(group, 'DSAI_TileRoof', p2, p3, r0, r1)
        B.get(group, 'DSAI_TileRoof').add_poly([p1, p2, r1])
        B.get(group, 'DSAI_TileRoof').add_poly([p3, p0, r0])
        B.box(group, 'DSAI_TileRoof', eu0 + inset - 0.08, eu1 - inset + 0.08,
              0.5 * (ev0 + ev1) - 0.15, 0.5 * (ev0 + ev1) + 0.15, z_ridge - 0.06, z_ridge + 0.14)
    else:
        inset = min(du * 0.48, dv * 0.42)
        um = 0.5 * (eu0 + eu1)
        r0 = uvz_to_world(um, ev0 + inset, z_ridge)
        r1 = uvz_to_world(um, ev1 - inset, z_ridge)
        # NE slope (+U), SE hip, NW hip
        B.quad(group, 'DSAI_TileRoof', p1, p2, r1, r0)
        B.get(group, 'DSAI_TileRoof').add_poly([p0, p1, r0])
        B.get(group, 'DSAI_TileRoof').add_poly([p2, p3, r1])
        # SW slope (-U): punch true skylight opening if requested!
        if skylight_uv is None:
            B.quad(group, 'DSAI_TileRoof', p3, p0, r0, r1)
        else:
            su0, su1, sv0, sv1 = skylight_uv
            def slope_z(u):
                t = max(0.0, min(1.0, (u - eu0) / (um - eu0)))
                return z_eave + t * (z_ridge - z_eave)
            # 4 sloped roof patches framing the exact skylight hole (su0..su1, sv0..sv1)!
            # South patch (ev0..sv0), North patch (sv1..ev1), Lower eave strip (eu0..su0), Upper ridge strip (su1..um)
            # Compute hip-line V bounds along the slope: at u, v goes from ev0 + (u-eu0)/(um-eu0)*inset to ev1 - (u-eu0)/(um-eu0)*inset
            def v_lo_at(u): return ev0 + ((u - eu0) / (um - eu0)) * inset
            def v_hi_at(u): return ev1 - ((u - eu0) / (um - eu0)) * inset
            # South trapezoid (ev0..sv0 along eave, r0..sv0 along ridge) — strict outward (+Z/-U) winding!
            B.quad(group, 'DSAI_TileRoof', uvz_to_world(eu0, sv0, z_eave), p0, r0, uvz_to_world(um, sv0, z_ridge))
            # North trapezoid (sv1..ev1 along eave, sv1..r1 along ridge)
            B.quad(group, 'DSAI_TileRoof', p3, uvz_to_world(eu0, sv1, z_eave), uvz_to_world(um, sv1, z_ridge), r1)
            # Lower strip below skylight (eu0..su0, sv0..sv1)
            B.quad(group, 'DSAI_TileRoof', uvz_to_world(eu0, sv1, z_eave), uvz_to_world(eu0, sv0, z_eave),
                   uvz_to_world(su0, sv0, slope_z(su0)), uvz_to_world(su0, sv1, slope_z(su0)))
            # Upper strip above skylight (su1..um, sv0..sv1)
            B.quad(group, 'DSAI_TileRoof', uvz_to_world(su1, sv1, slope_z(su1)), uvz_to_world(su1, sv0, slope_z(su1)),
                   uvz_to_world(um, sv0, z_ridge), uvz_to_world(um, sv1, z_ridge))
        # Prominent clay-tile ridge cap
        B.box(group, 'DSAI_TileRoof', um - 0.15, um + 0.15,
              ev0 + inset - 0.08, ev1 - inset + 0.08, z_ridge - 0.06, z_ridge + 0.14)


def add_roof_skirt_segment(B, u_e0, u_e1, v_e0, v_e1, u_r0, u_r1, v_r0, v_r1, z_eave, z_ridge, group='ExtRoof'):
    """Add one sloped quadrilateral clay-tile roof plane with strictly upward (+Z) top normal & downward underside."""
    p0 = uvz_to_world(u_e0, v_e0, z_eave)
    p1 = uvz_to_world(u_e1, v_e1, z_eave)
    p2 = uvz_to_world(u_r1, v_r1, z_ridge)
    p3 = uvz_to_world(u_r0, v_r0, z_ridge)
    n_test = (Vector(p1) - Vector(p0)).cross(Vector(p3) - Vector(p0))
    if n_test.z >= 0:
        B.quad(group, 'DSAI_TileRoof', p0, p1, p2, p3)
    else:
        B.quad(group, 'DSAI_TileRoof', p3, p2, p1, p0)
    p0b = uvz_to_world(u_e0, v_e0, z_eave - 0.12)
    p1b = uvz_to_world(u_e1, v_e1, z_eave - 0.12)
    p2b = uvz_to_world(u_r1, v_r1, z_ridge - 0.12)
    p3b = uvz_to_world(u_r0, v_r0, z_ridge - 0.12)
    if n_test.z >= 0:
        B.quad(group, 'DSAI_DarkBronze', p3b, p2b, p1b, p0b)
    else:
        B.quad(group, 'DSAI_DarkBronze', p0b, p1b, p2b, p3b)


# ---------------------------------------------------------------------------
# Exterior Shell, Windows, Entrances, Green Roof & Roof Silhouette
# ---------------------------------------------------------------------------
def build_exterior(B):
    # =========================================================================
    # 1. SW FACADE (U = 0.00, V = 0.00 .. 38.422) — 5 bays x 4 windows + Center Portal
    # Directly verified from msktd_exterior_design_article.jpg & DSC_7263.jpg
    # =========================================================================
    sw_ops = []
    # Exact 5 bay centers along V=0..38.422:
    # Pier 0 at V=0.00, Bay5(0.8..7.3), Pier4(7.7), Bay4(8.3..15.2), brick pier,
    # Bay3-Entry(15.8..22.6), brick pier, Bay2(23.2..30.1), Pier1(30.7), Bay1(31.2..37.6), Pier0(38.42)
    sw_bay_ranges = [
        (1.05, 7.25),   # Bay 5 (SE end pavilion)
        (8.45, 14.95),  # Bay 4
        (15.95, 22.45), # Bay 3 (Center Entry Bay)
        (23.45, 29.95), # Bay 2
        (31.15, 37.35), # Bay 1 (NW end pavilion)
    ]
    for bi, (va, vb) in enumerate(sw_bay_ranges):
        span = vb - va
        ww = 1.04
        gap = (span - 4 * ww) / 3.0
        for wi in range(4):
            wa = va + wi * (ww + gap)
            wb = wa + ww
            # L1 tall window + square transom (except Center Entry Bay 3 on L1!)
            if bi != 2:
                sw_ops.append((wa, wb, 0.95, 3.15))
                add_window_frame(B, 'V', 0.0, -1, wa, wb, 0.95, 3.15, '1980s_L1')
                sw_ops.append((wa, wb, 3.55, 4.18))
                add_window_frame(B, 'V', 0.0, -1, wa, wb, 3.55, 4.18, '1980s_transom')
            # L2 tall window
            sw_ops.append((wa, wb, 5.95, 8.02))
            add_window_frame(B, 'V', 0.0, -1, wa, wb, 5.95, 8.02, '1980s_L2')
            # L3 tall window ribbon
            sw_ops.append((wa, wb, 9.40, 11.88))
            add_window_frame(B, 'V', 0.0, -1, wa, wb, 9.40, 11.88, '1980s_L3')
        # Subtle dark brick panel frame + green corner tiles above L2 bay
        B.box('ExtTrim', 'DSAI_BrickDark', -0.025, 0.02, va - 0.12, vb + 0.12, 8.06, 8.28)
        for tx in (va - 0.08, vb - 0.08):
            B.box('ExtTrim', 'DSAI_GreenTile', -0.032, 0.01, tx, tx + 0.16, 8.08, 8.24)
        if bi != 2:
            B.box('ExtTrim', 'DSAI_BrickDark', -0.025, 0.02, va - 0.12, vb + 0.12, 3.18, 3.52)

    # Center SW Entrance Portal opening (Bay 3, V = 16.50 .. 21.90, Z = 0.45 .. 3.45)
    sw_ops.append((17.30, 21.10, 0.45, 3.40))
    add_punched_wall(B, 'V', 0.0, 0.0, 38.422, 0.0, Z_EAVE, WALL_T, -1, sw_ops)

    # SW Water table, continuous broad limestone belt course & top cornice (cleanly proud of brick -> zero coplanar!)
    B.box('ExtTrim', 'DSAI_Limestone', -0.095, -0.006, 0.0, 16.08, 0.004, 0.92)
    B.box('ExtTrim', 'DSAI_Limestone', -0.095, -0.006, 22.32, 38.422, 0.004, 0.92)
    B.box('ExtTrim', 'DSAI_Limestone', -0.105, -0.006, 0.0, 38.422, 8.38, 9.235)
    B.box('ExtTrim', 'DSAI_Limestone', -0.155, -0.006, 0.0, 38.422, 9.24, 9.39)

    # 4 Full-height rusticated limestone piers on SW facade (flush outside interior drywall!)
    for vp in (0.38, 7.82, 30.58, 38.04):
        add_limestone_pier(B, -0.02, vp, 0.72, 0.88, 0.0, Z_EAVE)

    # SW Centered Limestone Entrance Portal ("HALL OF DATA SCIENCE AND AI") — TRUE 3D BRONZE LETTERING!
    B.box('ExtTrim', 'DSAI_Limestone', -0.14, 0.36, 16.10, 17.28, 0.004, 3.34)   # South portal pier
    B.box('ExtTrim', 'DSAI_Limestone', -0.14, 0.36, 21.12, 22.30, 0.004, 3.34)   # North portal pier
    B.box('ExtTrim', 'DSAI_Limestone', -0.16, 0.36, 16.05, 22.35, 3.35, 4.55)    # Pale Indiana limestone entablature
    B.box('ExtTrim', 'DSAI_Limestone', -0.22, 0.36, 16.00, 22.40, 4.555, 4.74)   # Molded cornice crown
    # Crisp 3D extruded dark-bronze lettering mounted 2.5cm proud on pale limestone entablature!
    B.add_3d_text('DSAI_SW_Portal_Sign', 'HALL OF DATA SCIENCE AND AI', -0.185, 19.20, 3.96, '-U', 0.34, 0.022, 'DSAI_DarkBronze')
    # Recessed dark-bronze glazed double doors + sidelights + transom at U=1.15
    B.box('ExtTrim', 'DSAI_Limestone', 0.38, 1.30, 17.15, 17.35, 0.45, 3.40)  # Vestibule cheek S
    B.box('ExtTrim', 'DSAI_Limestone', 0.38, 1.30, 21.05, 21.25, 0.45, 3.40)  # Vestibule cheek N
    B.box('ExtTrim', 'DSAI_Limestone', 0.00, 1.30, 17.15, 21.25, 3.32, 3.52)  # Vestibule soffit
    for mv in (17.35, 18.25, 19.20, 20.15, 21.05):
        B.box('ExtTrim', 'DSAI_DarkBronze', 1.10, 1.24, mv - 0.045, mv + 0.045, 0.45, 3.35)
    B.box('ExtTrim', 'DSAI_DarkBronze', 1.10, 1.24, 17.35, 21.05, 2.55, 2.66)
    B.box('ExtTrim', 'DSAI_DarkBronze', 1.10, 1.24, 17.35, 21.05, 3.26, 3.35)
    B.box('ExtTrim', 'DSAI_Glass', 1.15, 1.19, 17.40, 21.00, 0.48, 3.28)
    # 3 exterior granite/concrete approach steps landing cleanly at grade (offset 5mm above brick base -> zero z-fight!)
    for st in range(3):
        zt = 0.15 * (st + 1)
        u_out = -0.15 - (2 - st) * 0.36
        B.box('ExtTrim', 'DSAI_Concrete', u_out, 1.20, 16.50, 21.90, 0.005 + st * 0.15, zt)

    # =========================================================================
    # 2. NW FACADE (U = 0.00 .. 39.472, stepped V = 38.422 -> 37.514 -> 36.671 -> 37.527)
    # Verified from nw_facade_crop.jpg & purdue_dsai_photo_7235.jpg
    # =========================================================================
    # 2a. Outer NW Bay (U = 0.00 .. 10.995, V = 38.422) — EXACTLY 6 windows/floor!
    nw1_ops = []
    va_u, vb_u = 1.05, 9.95
    ww = 1.02
    gap = (vb_u - va_u - 6 * ww) / 5.0
    for wi in range(6):
        ua = va_u + wi * (ww + gap)
        ub = ua + ww
        nw1_ops.append((ua, ub, 0.95, 3.15))
        add_window_frame(B, 'U', 38.422, +1, ua, ub, 0.95, 3.15, '1980s_L1')
        nw1_ops.append((ua, ub, 3.55, 4.18))
        add_window_frame(B, 'U', 38.422, +1, ua, ub, 3.55, 4.18, '1980s_transom')
        nw1_ops.append((ua, ub, 5.95, 8.02))
        add_window_frame(B, 'U', 38.422, +1, ua, ub, 5.95, 8.02, '1980s_L2')
        nw1_ops.append((ua, ub, 9.40, 11.88))
        add_window_frame(B, 'U', 38.422, +1, ua, ub, 9.40, 11.88, '1980s_L3')
    add_punched_wall(B, 'U', 38.422, 0.0, 10.995, 0.0, Z_EAVE, WALL_T, +1, nw1_ops)
    B.box('ExtTrim', 'DSAI_Limestone', 0.0, 11.08, 38.428, 38.515, 0.004, 0.92)
    B.box('ExtTrim', 'DSAI_Limestone', 0.0, 11.08, 38.428, 38.525, 8.38, 9.235)
    B.box('ExtTrim', 'DSAI_Limestone', 0.0, 11.12, 38.428, 38.575, 9.24, 9.39)
    B.box('ExtTrim', 'DSAI_BrickDark', 0.95, 10.05, 38.428, 38.455, 3.18, 3.52)
    B.box('ExtTrim', 'DSAI_BrickDark', 0.95, 10.05, 38.428, 38.455, 8.06, 8.28)
    add_limestone_pier(B, 10.88, 38.34, 0.56, 0.58, 0.0, Z_EAVE)
    # Step-back return wall at U = 10.995 (V = 37.514 .. 38.422) + wide interior white drywall L-liner (ZERO brick or stone peeking inside!)
    B.box('ExtWall', 'DSAI_Brick', 10.68, 11.00, 37.51, 38.422, 0.0, Z_EAVE)
    B.box('IntWall', 'DSAI_WhiteWall', 10.22, 10.64, 37.05, 38.02, 0.468, Z_CEIL_L3 - 0.008)
    B.box('IntWall', 'DSAI_WhiteWall', 10.22, 11.06, 37.05, 37.49, 0.468, Z_CEIL_L3 - 0.008)
    B.box('ExtTrim', 'DSAI_Limestone', 11.006, 11.08, 37.51, 38.46, 0.004, 0.92)
    B.box('ExtTrim', 'DSAI_Limestone', 11.006, 11.08, 37.51, 38.46, 8.38, 9.38)

    # 2b. Mid NW Bay (U = 10.995 .. 26.570, V = 37.514) — 2 bays x 4 windows
    nw2_ops = []
    for bay_u0, bay_u1 in [(11.85, 18.25), (19.35, 25.75)]:
        ww = 1.02
        gap = (bay_u1 - bay_u0 - 4 * ww) / 3.0
        for wi in range(4):
            ua = bay_u0 + wi * (ww + gap)
            ub = ua + ww
            nw2_ops.append((ua, ub, 0.95, 3.15))
            add_window_frame(B, 'U', 37.514, +1, ua, ub, 0.95, 3.15, '1980s_L1')
            nw2_ops.append((ua, ub, 3.55, 4.18))
            add_window_frame(B, 'U', 37.514, +1, ua, ub, 3.55, 4.18, '1980s_transom')
            nw2_ops.append((ua, ub, 5.95, 8.02))
            add_window_frame(B, 'U', 37.514, +1, ua, ub, 5.95, 8.02, '1980s_L2')
            nw2_ops.append((ua, ub, 9.40, 11.88))
            add_window_frame(B, 'U', 37.514, +1, ua, ub, 9.40, 11.88, '1980s_L3')
    add_punched_wall(B, 'U', 37.514, 10.995, 26.570, 0.0, Z_EAVE, WALL_T, +1, nw2_ops)
    B.box('ExtTrim', 'DSAI_Limestone', 11.01, 26.64, 37.520, 37.605, 0.004, 0.92)
    B.box('ExtTrim', 'DSAI_Limestone', 11.01, 26.64, 37.520, 37.615, 8.38, 9.235)
    B.box('ExtTrim', 'DSAI_Limestone', 11.01, 26.66, 37.520, 37.665, 9.24, 9.39)
    # Step-back at U = 26.570 (V = 36.671 .. 37.514) + interior white drywall L-liner
    B.box('ExtWall', 'DSAI_Brick', 26.25, 26.57, 36.67, 37.52, 0.0, Z_EAVE)
    B.box('IntWall', 'DSAI_WhiteWall', 26.15, 26.23, 36.20, 37.14, 0.46, Z_CEIL_L3)
    B.box('IntWall', 'DSAI_WhiteWall', 26.15, 26.62, 36.20, 36.66, 0.46, Z_CEIL_L3)
    B.box('ExtTrim', 'DSAI_Limestone', 26.576, 26.64, 36.67, 37.56, 8.38, 9.38)

    # 2c. NW Recessed Accessible Entrance Bay (U = 26.570 .. 39.472, V = 36.671)
    # Directly verified from purdue_dsai_photo_7235.jpg!
    nw3_ops = []
    # L1: Recessed wide glazed entrance (U=28.0..33.6, Z=0.45..3.55) + recessed twin alcove (U=35.0..38.0, Z=0.45..3.55)
    nw3_ops.append((28.00, 33.60, 0.45, 3.55))
    nw3_ops.append((35.20, 38.20, 0.45, 3.55))
    # L2 & L3: 4 windows over main entrance + 2 paired windows near 1929 wing (matching photo_7235.jpg!)
    for ua, ub in [(27.8, 28.85), (29.25, 30.30), (30.70, 31.75), (32.15, 33.20),
                   (35.30, 36.25), (36.65, 37.60)]:
        nw3_ops.append((ua, ub, 5.95, 8.02))
        add_window_frame(B, 'U', 36.671, +1, ua, ub, 5.95, 8.02, '1980s_L2')
        nw3_ops.append((ua, ub, 9.40, 11.88))
        add_window_frame(B, 'U', 36.671, +1, ua, ub, 9.40, 11.88, '1980s_L3')
    add_punched_wall(B, 'U', 36.671, 26.570, 39.472, 0.0, Z_EAVE, WALL_T, +1, nw3_ops)
    # White limestone lintels over NW entrance and alcove + water table + belt course
    B.box('ExtTrim', 'DSAI_Limestone', 27.60, 34.00, 36.25, 36.82, 3.55, 4.10)  # Main NW entrance lintel
    B.box('ExtTrim', 'DSAI_Limestone', 34.90, 38.50, 36.25, 36.82, 3.55, 4.10)  # Alcove lintel
    B.box('ExtTrim', 'DSAI_Limestone', 26.57, 28.00, 36.62, 36.76, 0.0, 0.92)
    B.box('ExtTrim', 'DSAI_Limestone', 33.60, 35.20, 36.62, 36.76, 0.0, 0.92)
    B.box('ExtTrim', 'DSAI_Limestone', 38.20, 39.47, 36.62, 36.76, 0.0, 0.92)
    B.box('ExtTrim', 'DSAI_Limestone', 26.57, 39.47, 36.62, 36.78, 8.38, 9.38)
    B.box('ExtTrim', 'DSAI_Limestone', 26.57, 39.47, 36.64, 36.82, 9.24, 9.39)
    # Recessed NW Glazed Entrance Doors + 12 Crisp Horizontal Dark-Metal Louver Slats + 3D Lettering (purdue_dsai_photo_7235.jpg!)
    B.box('ExtTrim', 'DSAI_DarkBronze', 28.00, 33.60, 35.72, 35.82, 2.55, 3.55)  # Louver backing plenum
    for lz in np.linspace(2.62, 3.48, 12):
        B.box('ExtTrim', 'DSAI_CharcoalSteel', 28.04, 33.56, 35.82, 35.94, lz - 0.018, lz + 0.018)  # Crisp horizontal louver blades!
    for mu in (28.05, 29.35, 30.80, 32.25, 33.55):
        B.box('ExtTrim', 'DSAI_DarkBronze', mu - 0.05, mu + 0.05, 35.82, 35.96, 0.45, 3.55)
    B.box('ExtTrim', 'DSAI_DarkBronze', 28.05, 33.55, 35.82, 35.96, 2.52, 2.60)
    B.add_3d_text('DSAI_NW_Portal_Sign', 'HALL OF\nDATA SCIENCE AND AI', 30.80, 35.98, 2.98, '+V', 0.16, 0.015, 'DSAI_WhiteShell')
    B.box('ExtTrim', 'DSAI_Glass', 28.08, 33.52, 35.85, 35.89, 0.48, 2.52)
    # Subtle dark-brick & green-tile header accent above NW junction L2 windows (purdue_dsai_photo_7235.jpg!)
    B.box('ExtTrim', 'DSAI_BrickDark', 27.65, 33.35, 36.68, 36.71, 8.06, 8.28)
    B.box('ExtTrim', 'DSAI_BrickDark', 35.15, 37.75, 36.68, 36.71, 8.06, 8.28)
    for tx in (27.72, 33.15, 35.22, 37.55):
        B.box('ExtTrim', 'DSAI_GreenTile', tx, tx + 0.14, 36.69, 36.72, 8.08, 8.24)
    # Recessed alcove glass windows at U=35.2..38.2
    for mu in (35.25, 36.70, 38.15):
        B.box('ExtTrim', 'DSAI_DarkBronze', mu - 0.05, mu + 0.05, 35.85, 35.98, 0.45, 3.55)
    B.box('ExtTrim', 'DSAI_Glass', 35.28, 38.12, 35.90, 35.94, 0.50, 3.50)
    # Accessible Concrete Ramp & Low Cheek Bench Walls (photo_7235.jpg & board_floorplan-10.png)
    B.box('ExtTrim', 'DSAI_Concrete', 28.00, 33.80, 35.85, 38.60, 0.0, 0.45)  # Entry landing
    # Smooth sloped accessible concrete ramp descending from V=38.6 (Z=0.45) to V=44.0 (Z=0.0) along U=29.2..33.2
    rp0 = uvz_to_world(29.2, 38.6, 0.45); rp1 = uvz_to_world(33.2, 38.6, 0.45)
    rp2 = uvz_to_world(33.2, 44.0, 0.01); rp3 = uvz_to_world(29.2, 44.0, 0.01)
    rb0 = uvz_to_world(29.2, 38.6, 0.00); rb1 = uvz_to_world(33.2, 38.6, 0.00)
    B.quad('ExtTrim', 'DSAI_Concrete', rp0, rp1, rp2, rp3)
    B.get('ExtTrim', 'DSAI_Concrete').add_poly([rb0, rp0, rp3])
    B.get('ExtTrim', 'DSAI_Concrete').add_poly([rp1, rb1, rp2])
    # Low concrete planter/seat bench wall seen in foreground of photo_7235.jpg
    B.box('ExtTrim', 'DSAI_Limestone', 33.22, 33.85, 38.40, 44.00, 0.0, 0.72)
    B.box('ExtTrim', 'DSAI_Limestone', 33.85, 39.20, 43.45, 44.00, 0.0, 0.72)
    # Low curb along west edge of accessible ramp
    B.box('ExtTrim', 'DSAI_Concrete', 28.95, 29.22, 38.60, 44.00, 0.0, 0.52)

    # =========================================================================
    # 3. 1929 HISTORIC WING (U = 39.472 .. 55.330, V = 4.834 .. 46.583)
    # Verified from photo_7235.jpg, schleman_green_roof_north_2019.jpg, plans & aerial!
    # =========================================================================
    # 3a. 1929 SW Return Wall (NW end: U = 39.472, V = 36.671 .. 46.583) — L1/L2 keystone, L3 NO keystone!
    w29_sw_n = []
    for za, zb, st in [(1.15, 3.30, '1929_tripartite'), (5.80, 8.05, '1929_tripartite'), (9.45, 11.75, '1929_tripartite_nokey')]:
        w29_sw_n.append((39.45, 43.75, za, zb))
        add_window_frame(B, 'V', 39.472, -1, 39.45, 43.75, za, zb, st)
    add_punched_wall(B, 'V', 39.472, 36.671, 46.583, 0.0, Z_EAVE, WALL_T, -1, w29_sw_n)
    B.box('ExtTrim', 'DSAI_Limestone', 39.38, 39.465, 36.67, 46.58, 0.004, 0.96)
    B.box('ExtTrim', 'DSAI_Limestone', 39.38, 39.465, 36.67, 46.58, 8.38, 9.235)
    B.box('ExtTrim', 'DSAI_Limestone', 39.33, 39.465, 36.67, 46.58, 9.24, 9.39)
    # Verdigris copper downspout at 1929 NW junction corner (purdue_dsai_photo_7235.jpg!)
    B.cyl('ExtTrim', 'DSAI_CopperGutter', 39.36, 37.20, 0.15, Z_EAVE - 0.20, 0.065, segs=10)

    # 3b. 1929 NW End Wall (V = 46.583, U = 39.472 .. 55.330) — 4 windows/floor (photo_7235.jpg!)
    w29_nw = []
    u_wins = [(41.25, 42.45), (44.45, 45.65), (49.15, 50.35), (52.35, 53.55)]
    for ua, ub in u_wins:
        for za, zb in [(1.15, 3.30), (5.80, 8.05), (9.45, 11.75)]:
            w29_nw.append((ua, ub, za, zb))
            add_window_frame(B, 'U', 46.583, +1, ua, ub, za, zb, '1929_std')
    add_punched_wall(B, 'U', 46.583, 39.472, 55.330, 0.0, Z_EAVE, WALL_T, +1, w29_nw)
    B.box('ExtTrim', 'DSAI_Limestone', 39.47, 55.33, 46.589, 46.675, 0.004, 0.96)
    B.box('ExtTrim', 'DSAI_Limestone', 39.47, 55.33, 46.589, 46.685, 8.38, 9.235)
    B.box('ExtTrim', 'DSAI_Limestone', 39.47, 55.33, 46.589, 46.735, 9.24, 9.39)

    # 3c. 1929 NE Long Facade (U = 55.330, V = 4.834 .. 46.583, facing Engineering Fountain)
    # Verified from GIS FID196 vertices 11..18 + board_floorplan-09..12.png + aerial!
    w29_ne = []
    # Symmetric window bays on either side of center portal (V = 23.59 .. 28.21):
    ne_win_v = [
        # South end pavilion + south-mid (5 paired bays)
        (6.50, 7.65), (8.20, 9.35),
        (11.10, 12.25), (12.80, 13.95),
        (15.50, 16.65), (17.20, 18.35),
        (19.90, 21.05), (21.55, 22.70),
        # North-mid + north end pavilion (symmetric)
        (29.10, 30.25), (30.75, 31.90),
        (33.45, 34.60), (35.15, 36.30),
        (37.85, 39.00), (39.55, 40.70),
        (42.45, 43.60), (44.15, 45.30),
    ]
    for va, vb in ne_win_v:
        for za, zb in [(1.15, 3.30), (5.80, 8.05), (9.45, 11.75)]:
            w29_ne.append((va, vb, za, zb))
            add_window_frame(B, 'V', 55.330, +1, va, vb, za, zb, '1929_std')
    # Center 1929 Portal Opening (L1 doorway + L2 & L3 tall East Stairwell windows!)
    w29_ne.append((24.66, 27.14, 0.45, 3.55))
    w29_ne.append((24.66, 27.14, 5.65, 8.15))
    add_window_frame(B, 'V', 55.330, +1, 24.66, 27.14, 5.65, 8.15, '1929_tripartite')
    w29_ne.append((24.66, 27.14, 9.45, 11.85))
    add_window_frame(B, 'V', 55.330, +1, 24.66, 27.14, 9.45, 11.85, '1929_tripartite_nokey')
    add_punched_wall(B, 'V', 55.330, 4.834, 46.583, 0.0, Z_EAVE, WALL_T, +1, w29_ne)
    # 1929 NE limestone plinth, belt course, projecting rhythmic pilasters & Rich Neoclassical 1929 Limestone Portal!
    B.box('ExtTrim', 'DSAI_Limestone', 55.338, 55.43, 4.83, 23.58, 0.004, 0.96)
    B.box('ExtTrim', 'DSAI_Limestone', 55.338, 55.43, 28.22, 46.58, 0.004, 0.96)
    B.box('ExtTrim', 'DSAI_Limestone', 55.338, 55.44, 4.83, 46.58, 8.38, 9.235)
    B.box('ExtTrim', 'DSAI_Limestone', 55.338, 55.49, 4.83, 46.58, 9.24, 9.39)
    for vp in (10.22, 14.72, 19.12, 32.68, 37.08, 41.58):
        B.box('ExtWall', 'DSAI_Brick', 55.336, 55.52, vp - 0.36, vp + 0.36, 0.965, 8.375)
    # Enriched 1929 Walter Scholer Neoclassical Limestone Portal (fluted pilasters, architrave, dentil cornice & pedimented cap!)
    for pv0, pv1 in [(23.58, 24.64), (27.16, 28.22)]:
        pm = 0.5 * (pv0 + pv1)
        B.box('ExtTrim', 'DSAI_Limestone', 55.338, 55.66, pv0, pv1, 0.004, 0.96)          # Plinth base
        B.box('ExtTrim', 'DSAI_Limestone', 55.338, 55.62, pv0 + 0.06, pv1 - 0.06, 0.965, 3.54)  # Pilaster shaft
        # Fluted vertical pilaster ribs
        for dv in (-0.28, -0.09, 0.09, 0.28):
            B.box('ExtTrim', 'DSAI_Limestone', 55.62, 55.69, pm + dv - 0.04, pm + dv + 0.04, 1.05, 3.45)
        B.box('ExtTrim', 'DSAI_Limestone', 55.338, 55.72, pv0 - 0.04, pv1 + 0.04, 3.545, 3.78)  # Molded capital
    # Molded architrave, frieze, dentil course & stepped cornice crown
    B.box('ExtTrim', 'DSAI_Limestone', 55.338, 55.68, 23.52, 28.28, 3.785, 4.38)
    for dv in np.linspace(23.62, 28.18, 18):
        B.box('ExtTrim', 'DSAI_Limestone', 55.68, 55.76, dv - 0.055, dv + 0.055, 4.385, 4.50)  # Classical dentils
    B.box('ExtTrim', 'DSAI_Limestone', 55.338, 55.86, 23.38, 28.42, 4.505, 4.74)               # Projecting cornice
    B.box('ExtTrim', 'DSAI_Limestone', 55.338, 55.74, 24.30, 27.50, 4.745, 5.02)               # Stepped attic parapet cap
    # Inner molded limestone door surround
    B.box('ExtTrim', 'DSAI_Limestone', 55.15, 55.332, 24.55, 24.70, 0.45, 3.55)
    B.box('ExtTrim', 'DSAI_Limestone', 55.15, 55.332, 27.10, 27.25, 0.45, 3.55)
    for mv in (24.74, 25.90, 27.06):
        B.box('ExtTrim', 'DSAI_DarkBronze', 54.68, 54.82, mv - 0.045, mv + 0.045, 0.45, 3.52)
    B.box('ExtTrim', 'DSAI_DarkBronze', 54.68, 54.82, 24.78, 27.02, 2.55, 2.66)
    B.box('ExtTrim', 'DSAI_Glass', 54.73, 54.77, 24.78, 27.02, 0.48, 3.48)
    for st in range(3):
        B.box('ExtTrim', 'DSAI_Limestone', 55.34, 55.92 + (2 - st) * 0.34, 24.15, 27.65, 0.004 + st * 0.148, 0.15 * (st + 1))

    # 3d. 1929 SE End Wall (V = 4.834, U = 39.472 .. 55.330) — matches board_floorplan-10.png!
    w29_se = []
    # L1 center doorway (U=46.1..48.7) + flanking windows; L2 & L3 4 windows matching NW end!
    w29_se.append((46.10, 48.70, 0.45, 3.35))
    for ua, ub in [(41.25, 42.45), (43.55, 44.75), (50.05, 51.25), (52.35, 53.55)]:
        w29_se.append((ua, ub, 1.15, 3.30))
        add_window_frame(B, 'U', 4.834, -1, ua, ub, 1.15, 3.30, '1929_std')
    for ua, ub in u_wins:
        for za, zb in [(5.80, 8.05), (9.45, 11.75)]:
            w29_se.append((ua, ub, za, zb))
            add_window_frame(B, 'U', 4.834, -1, ua, ub, za, zb, '1929_std')
    add_punched_wall(B, 'U', 4.834, 39.472, 55.330, 0.0, Z_EAVE, WALL_T, -1, w29_se)
    B.box('ExtTrim', 'DSAI_Limestone', 39.47, 45.80, 4.74, 4.90, 0.0, 0.96)
    B.box('ExtTrim', 'DSAI_Limestone', 49.00, 55.33, 4.74, 4.90, 0.0, 0.96)
    B.box('ExtTrim', 'DSAI_Limestone', 39.47, 55.33, 4.73, 4.90, 8.38, 9.38)
    B.box('ExtTrim', 'DSAI_Limestone', 39.47, 55.33, 4.68, 4.88, 9.24, 9.39)
    # SE 1929 doorway frame & exterior steps (board_floorplan-10.png bottom-right)
    B.box('ExtTrim', 'DSAI_Limestone', 45.75, 49.05, 4.65, 5.05, 3.35, 3.95)
    for mu in (46.15, 47.40, 48.65):
        B.box('ExtTrim', 'DSAI_DarkBronze', mu - 0.05, mu + 0.05, 4.88, 5.00, 0.45, 3.35)
    B.box('ExtTrim', 'DSAI_Glass', 46.18, 48.62, 4.92, 4.96, 0.48, 3.30)
    for st in range(3):
        B.box('ExtTrim', 'DSAI_Concrete', 45.80, 49.00, 4.60 - (2 - st) * 0.34, 4.90, 0.0, 0.15 * (st + 1))

    # 3e. 1929 SW Courtyard Wall facing Green Roof (U = 39.472, V = 4.834 .. 15.235) — L2 keystone ONLY, L3 NO keystone!
    w29_sw_s = []
    for za, zb, st in [(1.15, 3.30, '1929_tripartite'), (5.80, 8.05, '1929_tripartite'), (9.45, 11.75, '1929_tripartite_nokey')]:
        w29_sw_s.append((7.85, 12.15, za, zb))
        add_window_frame(B, 'V', 39.472, -1, 7.85, 12.15, za, zb, st)
    add_punched_wall(B, 'V', 39.472, 4.834, 15.235, 0.0, Z_EAVE, WALL_T, -1, w29_sw_s)
    B.box('ExtTrim', 'DSAI_Limestone', 39.38, 39.465, 4.83, 15.24, 0.004, 0.96)
    B.box('ExtTrim', 'DSAI_Limestone', 39.38, 39.465, 4.83, 15.24, 8.38, 9.235)
    B.box('ExtTrim', 'DSAI_Limestone', 39.33, 39.465, 4.83, 15.24, 9.24, 9.39)
    # Patinated copper/bronze eave gutter + verdigris copper downspout seen in schleman_green_roof_north_2019.jpg!
    B.box('ExtTrim', 'DSAI_CopperGutter', 38.48, 38.66, 4.10, 15.40, Z_EAVE - 0.22, Z_EAVE + 0.02)
    B.cyl('ExtTrim', 'DSAI_CopperGutter', 39.35, 14.45, 5.20, Z_EAVE - 0.20, 0.06, segs=10)

    # Full-height rusticated limestone corner piers at all corners of the 1929 Historic Wing (strictly outside interior drywall!)
    for cu, cv in [(39.72, 46.34), (55.08, 46.34), (55.08, 5.08), (39.72, 5.08),
                   (39.72, 36.95), (39.72, 14.95)]:
        add_limestone_pier(B, cu, cv, 0.76, 0.76, 0.0, Z_EAVE)

    # =========================================================================
    # 4. SE FACADE, 2-STORY STEPPED BAY, 1-STORY PORTE-COCHERE & GREEN ROOF
    # Verified from schleman_hall_pre_renovation_events_exterior.jpg,
    # schleman_green_roof_north_2019.jpg, msktd_blog_11.jpg & esri_aerial_z19.png!
    # =========================================================================
    # 4a. SW Wing SE End Return (V = 0.00, U = 0.00 .. 10.995) — 6 windows/floor (matches pre-renov photo left!)
    se1_ops = []
    va_u, vb_u = 1.05, 9.95
    ww = 1.02
    gap = (vb_u - va_u - 6 * ww) / 5.0
    for wi in range(6):
        ua = va_u + wi * (ww + gap)
        ub = ua + ww
        se1_ops.append((ua, ub, 0.95, 3.15))
        add_window_frame(B, 'U', 0.0, -1, ua, ub, 0.95, 3.15, '1980s_L1')
        se1_ops.append((ua, ub, 3.55, 4.18))
        add_window_frame(B, 'U', 0.0, -1, ua, ub, 3.55, 4.18, '1980s_transom')
        se1_ops.append((ua, ub, 5.95, 8.02))
        add_window_frame(B, 'U', 0.0, -1, ua, ub, 5.95, 8.02, '1980s_L2')
        se1_ops.append((ua, ub, 9.40, 11.88))
        add_window_frame(B, 'U', 0.0, -1, ua, ub, 9.40, 11.88, '1980s_L3')
    add_punched_wall(B, 'U', 0.0, 0.0, 10.995, 0.0, Z_EAVE, WALL_T, -1, se1_ops)
    B.box('ExtTrim', 'DSAI_Limestone', 0.0, 11.08, -0.095, -0.006, 0.004, 0.92)
    B.box('ExtTrim', 'DSAI_Limestone', 0.0, 11.08, -0.105, -0.006, 8.38, 9.235)
    B.box('ExtTrim', 'DSAI_Limestone', 0.0, 11.12, -0.155, -0.006, 9.24, 9.39)
    add_limestone_pier(B, 10.76, 0.22, 0.72, 0.76, 0.0, Z_EAVE)

    # 4b. 3-Story Return Wall of SW Wing facing SE Courtyard (U = 10.995, V = 0.00 .. 15.235)
    # L1 & L2 are enclosed inside the 2-story bay (U=11..18.61), so only L3 (Z=9.10..Z_EAVE) is exterior above V=1.53..15.24!
    se_sw_l3_ops = []
    for va, vb in [(2.6, 3.65), (4.1, 5.15), (5.6, 6.65), (8.6, 9.65), (10.2, 11.25), (11.8, 12.85), (13.4, 14.45)]:
        se_sw_l3_ops.append((va, vb, 9.40, 11.88))
        add_window_frame(B, 'V', 10.995, +1, va, vb, 9.40, 11.88, '1980s_L3')
    # Walkable terrace door from L3 onto the Level 3 Stepped Terrace at V=8.4..9.6? Put door at V=7.0..8.1!
    se_sw_l3_ops.append((6.95, 8.15, 9.10, 11.65))
    add_window_frame(B, 'V', 10.995, +1, 6.95, 8.15, 9.10, 11.65, '1980s_L3')
    add_punched_wall(B, 'V', 10.995, 0.0, 15.235, 9.05, Z_EAVE, WALL_T, +1, se_sw_l3_ops)
    # Below Z=9.05: small exterior return between V=0.0 and V=1.53 + interior white drywall liner
    B.box('ExtWall', 'DSAI_Brick', 10.66, 11.00, 0.0, 1.54, 0.0, 9.05)
    B.box('IntWall', 'DSAI_WhiteWall', 10.56, 10.64, 0.42, 1.92, 0.46, Z_CEIL_L2)
    B.box('ExtTrim', 'DSAI_Limestone', 11.006, 11.08, 0.0, 15.24, 8.38, 9.38)

    # 4c. 2-Story Stepped Bay (U = 10.995 .. 18.613, V = 1.533 .. 15.235, Z = 0.0 .. 9.05)
    # Verified from schleman_hall_pre_renovation_events_exterior.jpg & esri_aerial_z19_gis_overlay.png!
    bay2_se_ops = []
    for ua, ub in [(11.85, 12.85), (13.25, 14.25), (14.65, 15.65), (16.05, 17.05)]:
        bay2_se_ops.append((ua, ub, 0.95, 3.15))
        add_window_frame(B, 'U', 1.533, -1, ua, ub, 0.95, 3.15, '1980s_L1')
        bay2_se_ops.append((ua, ub, 3.55, 4.18))
        add_window_frame(B, 'U', 1.533, -1, ua, ub, 3.55, 4.18, '1980s_transom')
        bay2_se_ops.append((ua, ub, 5.95, 7.65))
        add_window_frame(B, 'U', 1.533, -1, ua, ub, 5.95, 7.65, '1980s_L2')
        # Upper square transom window row right beneath the 2-story hipped tile roof (schleman_hall_pre_renovation_events_exterior.jpg!)
        bay2_se_ops.append((ua, ub, 7.98, 8.48))
        add_window_frame(B, 'U', 1.533, -1, ua, ub, 7.98, 8.48, '1980s_transom')
    add_punched_wall(B, 'U', 1.533, 10.995, 18.613, 0.0, 9.05, WALL_T, -1, bay2_se_ops)
    B.box('ExtTrim', 'DSAI_Limestone', 10.99, 18.65, 1.44, 1.525, 0.004, 0.92)
    B.box('ExtTrim', 'DSAI_Limestone', 10.99, 18.65, 1.44, 1.525, 8.62, 9.04)
    # NE side wall of 2-story bay overlooking Porte-Cochere (L1+L2 for V=1.533..7.65)
    # and overlooking Green Roof (L2 ONLY for V=7.65..15.235 so L1 Terrazzo Lobby stays wide open!)
    bay2_ne_front = []
    for va, vb in [(2.6, 3.6), (4.0, 5.0), (5.4, 6.4)]:
        bay2_ne_front.append((va, vb, 0.95, 3.15))
        add_window_frame(B, 'V', 18.613, +1, va, vb, 0.95, 3.15, '1980s_L1')
        bay2_ne_front.append((va, vb, 5.95, 7.65))
        add_window_frame(B, 'V', 18.613, +1, va, vb, 5.95, 7.65, '1980s_L2')
        bay2_ne_front.append((va, vb, 7.98, 8.48))
        add_window_frame(B, 'V', 18.613, +1, va, vb, 7.98, 8.48, '1980s_transom')
    add_punched_wall(B, 'V', 18.613, 1.533, 7.65, 0.0, 9.05, WALL_T, +1, bay2_ne_front)
    bay2_ne_l2 = []
    for va, vb in [(9.2, 10.2), (10.7, 11.7), (12.2, 13.2)]:
        bay2_ne_l2.append((va, vb, 5.95, 7.65))
        add_window_frame(B, 'V', 18.613, +1, va, vb, 5.95, 7.65, '1980s_L2')
        bay2_ne_l2.append((va, vb, 7.98, 8.48))
        add_window_frame(B, 'V', 18.613, +1, va, vb, 7.98, 8.48, '1980s_transom')
    add_punched_wall(B, 'V', 18.613, 7.65, 15.235, 5.10, 9.05, WALL_T, +1, bay2_ne_l2)
    B.box('ExtTrim', 'DSAI_Limestone', 18.62, 18.70, 1.53, 15.24, 8.62, 9.04)
    # Complete watertight Hipped Red Clay-Tile Roof covering the stepped 2-story bay (tucked cleanly into SW wing U=10.6!)
    add_hip_roof(B, 10.60, 18.61, 1.53, 8.10, 9.04, 11.05, ovh=0.72)
    # Level 3 Outdoor Stepped Terrace behind it (U = 11.00 .. 18.61, V = 8.10 .. 15.24, Z = 9.10) — sealed watertight!
    B.box('ExtRoof', 'DSAI_Paver', 11.00, 18.61, 8.10, 15.24, 8.90, 9.10)
    B.box('ExtTrim', 'DSAI_Brick', 18.25, 18.61, 8.10, 15.24, 9.10, 9.85)
    B.box('ExtTrim', 'DSAI_RedRail', 18.35, 18.50, 8.10, 15.24, 10.12, 10.22)
    # SEAL SE courtyard inner corner wall completely from Z=9.05 to Z_EAVE + interior L3 white drywall liner!
    B.box('ExtWall', 'DSAI_Brick', 10.62, 18.61, 14.86, 15.235, 9.05, Z_EAVE)
    B.box('IntWall', 'DSAI_WhiteWall', 11.00, 18.61, 15.248, 15.32, 9.10, Z_CEIL_L3)
    B.box('ExtTrim', 'DSAI_Limestone', 10.99, 18.61, 15.14, 15.228, 8.38, 9.38)

    # 4d. 1-Story Brick-Pier Hipped Clay-Tile Porte-Cochere Entry Canopy (U = 18.61 .. 26.23, V = 0.78 .. 7.65)
    # Directly verified from schleman_hall_pre_renovation_events_exterior.jpg & esri_aerial_z19.png!!
    # Two front brick piers with square pale limestone plinth bases (at V = 1.15, U = 19.15 & U = 25.68)
    for pu in (19.15, 25.68):
        B.box('ExtTrim', 'DSAI_Limestone', pu - 0.56, pu + 0.56, 0.78, 1.88, 0.0, 1.18)  # Square limestone base
        B.box('ExtTrim', 'DSAI_Limestone', pu - 0.52, pu + 0.52, 0.82, 1.84, 1.18, 1.32)  # Beveled plinth cap
        B.box('ExtWall', 'DSAI_Brick', pu - 0.45, pu + 0.45, 0.88, 1.78, 1.32, 3.65)      # Brick pier shaft
    # Mid-depth back piers at V = 7.20
    for pu in (19.15, 25.68):
        B.box('ExtTrim', 'DSAI_Limestone', pu - 0.50, pu + 0.50, 6.85, 7.65, 0.0, 1.18)
        B.box('ExtWall', 'DSAI_Brick', pu - 0.42, pu + 0.42, 6.92, 7.65, 1.18, 3.65)
    # Grid-textured brick canopy frieze with green-glazed corner tiles (Z = 3.55 .. 4.65)
    B.box('ExtWall', 'DSAI_BrickDark', 18.61, 26.23, 0.78, 1.72, 3.55, 4.68)
    B.box('ExtWall', 'DSAI_BrickDark', 25.35, 26.23, 0.78, 7.65, 3.55, 4.68)
    B.box('ExtWall', 'DSAI_BrickDark', 18.61, 19.45, 0.78, 7.65, 3.55, 4.68)
    B.box('ExtTrim', 'DSAI_WhiteWall', 18.70, 26.15, 0.85, 7.65, 3.52, 3.66)  # Canopy white underside ceiling
    # Green glazed square accent tiles at canopy pier capitals (exact detail from pre-renov photo!)
    for pu in (18.75, 19.55, 25.25, 26.05):
        B.box('ExtTrim', 'DSAI_GreenTile', pu - 0.08, pu + 0.08, 0.75, 0.82, 4.30, 4.46)
    # Canopy recessed glazed double entry wall at V = 7.65 (leading straight into Level 1 Terrazzo Lobby!)
    se_door_ops = [(19.50, 25.30, 0.45, 3.45)]
    add_punched_wall(B, 'U', 7.65, 18.61, 26.23, 0.0, 5.15, WALL_T, -1, se_door_ops)
    for mu in (19.55, 20.95, 22.40, 23.85, 25.25):
        B.box('ExtTrim', 'DSAI_DarkBronze', mu - 0.05, mu + 0.05, 7.42, 7.56, 0.45, 3.45)
    B.box('ExtTrim', 'DSAI_DarkBronze', 19.55, 25.25, 7.42, 7.56, 2.55, 2.66)
    B.box('ExtTrim', 'DSAI_Glass', 19.60, 25.20, 7.47, 7.51, 0.48, 3.40)
    # Smooth paved approach ramp under porte-cochere landing at Z=0.0
    B.box('ExtTrim', 'DSAI_Concrete', 18.65, 26.18, 0.75, 7.65, 0.0, 0.45)
    for st in range(3):
        B.box('ExtTrim', 'DSAI_Concrete', 19.60, 25.20, 0.75 - (2 - st) * 0.34, 0.80, 0.0, 0.15 * (st + 1))
    # 1-Story Hipped Red Clay-Tile Roof over Porte-Cochere
    add_hip_roof(B, 18.61, 26.23, 0.78, 7.65, 4.68, 6.18, ovh=0.72)

    # 4e. 1-Story Colloquium Box under Green Roof Terrace (U = 26.23 .. 39.47, V = 7.65 .. 15.235, Z = 0..5.15)
    # Exterior SE wall at V = 7.65 (U = 26.23 .. 33.85) + NE wall at U = 33.85 (V = 7.65 .. 15.235)
    col_se_ops = []
    for ua, ub in [(27.15, 28.20), (28.75, 29.80), (30.35, 31.40), (31.95, 33.00)]:
        col_se_ops.append((ua, ub, 0.95, 3.15))
        add_window_frame(B, 'U', 7.65, -1, ua, ub, 0.95, 3.15, '1980s_L1')
        col_se_ops.append((ua, ub, 3.55, 4.18))
        add_window_frame(B, 'U', 7.65, -1, ua, ub, 3.55, 4.18, '1980s_transom')
    add_punched_wall(B, 'U', 7.65, 26.23, 33.85, 0.0, 5.15, WALL_T, -1, col_se_ops)
    B.box('ExtTrim', 'DSAI_Limestone', 26.23, 33.92, 7.56, 7.70, 0.0, 0.92)
    col_ne_ops = []
    for va, vb in [(8.55, 9.60), (10.15, 11.20), (11.75, 12.80), (13.35, 14.40)]:
        col_ne_ops.append((va, vb, 0.95, 3.15))
        add_window_frame(B, 'V', 33.85, +1, va, vb, 0.95, 3.15, '1980s_L1')
        col_ne_ops.append((va, vb, 3.55, 4.18))
        add_window_frame(B, 'V', 33.85, +1, va, vb, 3.55, 4.18, '1980s_transom')
    add_punched_wall(B, 'V', 33.85, 7.65, 15.235, 0.0, 5.15, WALL_T, +1, col_ne_ops)
    B.box('ExtTrim', 'DSAI_Limestone', 33.79, 33.93, 7.65, 15.24, 0.0, 0.92)
    # Small recessed SE alcove wall at V = 15.235 (U = 33.85 .. 39.47, Z = 0 .. 5.15)
    alc_ops = [(35.0, 36.1, 0.95, 3.15), (36.8, 37.9, 0.95, 3.15)]
    for ua, ub, za, zb in alc_ops:
        add_window_frame(B, 'U', 15.235, -1, ua, ub, za, zb, '1980s_L1')
    add_punched_wall(B, 'U', 15.235, 33.85, 39.472, 0.0, 5.15, WALL_T, -1, alc_ops)
    B.box('ExtTrim', 'DSAI_Limestone', 33.85, 39.47, 15.15, 15.28, 0.0, 0.92)

    # 4f. Inner SE Courtyard Wall overlooking Green Roof at L2 & L3 (V = 15.235, U = 18.61 .. 39.47)
    # Directly verified from msktd_blog_11.jpg & schleman_green_roof_north_2019.jpg!!
    gr_wall_ops = []
    # L2 left/west half: 4-panel floor-to-ceiling black-framed window wall + glass patio door (U = 20.0 .. 26.8, Z = 5.15 .. 8.15)
    gr_wall_ops.append((20.00, 26.80, 5.15, 8.15))
    add_window_frame(B, 'U', 15.235, -1, 20.00, 26.80, 5.15, 8.15, 'curtain_wall')
    # L2 right/east half: 4 tall narrow vertical windows (exact match to schleman_green_roof_north_2019.jpg!)
    for ua, ub in [(28.60, 29.60), (30.25, 31.25), (31.90, 32.90), (33.55, 34.55), (36.20, 37.20), (37.65, 38.65)]:
        gr_wall_ops.append((ua, ub, 5.95, 8.05))
        add_window_frame(B, 'U', 15.235, -1, ua, ub, 5.95, 8.05, '1980s_L2')
    # L3 full run of tall vertical windows overlooking Green Roof
    for ua, ub in [(19.8, 20.8), (21.2, 22.2), (22.6, 23.6), (24.0, 25.0),
                   (26.4, 27.4), (27.8, 28.8), (29.2, 30.2), (30.6, 31.6),
                   (33.2, 34.2), (34.6, 35.6), (36.0, 37.0), (37.4, 38.4)]:
        gr_wall_ops.append((ua, ub, 9.40, 11.88))
        add_window_frame(B, 'U', 15.235, -1, ua, ub, 9.40, 11.88, '1980s_L3')
    add_punched_wall(B, 'U', 15.235, 18.613, 39.472, 5.10, Z_EAVE, WALL_T, -1, gr_wall_ops)
    B.box('ExtTrim', 'DSAI_Limestone', 18.61, 39.47, 15.14, 15.29, 8.38, 9.38)
    B.box('ExtTrim', 'DSAI_Limestone', 18.61, 39.47, 15.09, 15.27, 9.24, 9.39)
    # Continuous limestone sill under the narrow L2 courtyard windows
    B.box('ExtTrim', 'DSAI_Limestone', 28.20, 39.47, 15.14, 15.28, 5.83, 5.96)

    # 4g. KEVIN AND SUZANNE KAHN SUSTAINABLE GREEN ROOF & PATIO (Z = 5.15 m)
    # Directly verified from schleman_green_roof_north_2019.jpg, north2_2019.jpg & msktd_blog_11.jpg!
    # Terrace deck covers U = 18.61 .. 33.85, V = 7.65 .. 15.24 (plus L-extension U = 33.85 .. 39.47? No, GIS stops at U=33.85 for V=7.65..15.24!)
    # Wait: look at esri_aerial_z19.png! The green roof sits on U = 18.61 .. 33.85, V = 7.65 .. 15.24 AND extends slightly SE onto the canopy roof edge!
    B.box('GreenRoof', 'DSAI_Paver', 18.61, 33.85, 7.65, 15.24, 4.92, 5.15)
    # Brick parapet walls around outer edges (V = 7.65 and U = 33.85)
    B.box('GreenRoof', 'DSAI_Brick', 18.61, 33.85, 7.65, 8.08, 5.15, 5.82)
    B.box('GreenRoof', 'DSAI_Brick', 33.42, 33.85, 7.65, 15.24, 5.15, 5.82)
    # Dark bronze coping + terracotta-red painted steel safety rail on brackets!
    B.box('GreenRoof', 'DSAI_DarkBronze', 18.58, 33.88, 7.62, 8.12, 5.82, 5.90)
    B.box('GreenRoof', 'DSAI_DarkBronze', 33.39, 33.88, 7.62, 15.24, 5.82, 5.90)
    for rz in (6.05, 6.26):
        B.box('GreenRoof', 'DSAI_RedRail', 18.61, 33.85, 7.78, 7.88, rz, rz + 0.055)
        B.box('GreenRoof', 'DSAI_RedRail', 33.58, 33.68, 7.78, 15.24, rz, rz + 0.055)
    for pu in np.linspace(19.0, 33.6, 12):
        B.box('GreenRoof', 'DSAI_RedRail', pu - 0.03, pu + 0.03, 7.78, 7.88, 5.88, 6.30)
    for pv in np.linspace(8.2, 14.8, 6):
        B.box('GreenRoof', 'DSAI_RedRail', 33.58, 33.68, pv - 0.03, pv + 0.03, 5.88, 6.30)
    # Raised organic multi-height sedum green-roof planting beds flanking central modular square-paver walkway!
    sedum_beds = [
        (19.0, 22.8, 8.2, 10.6), (24.4, 29.0, 8.2, 10.6), (30.2, 33.2, 8.2, 11.4),
        (19.0, 21.8, 12.6, 14.8), (27.6, 31.8, 12.6, 14.8), (31.8, 33.2, 12.2, 14.8),
    ]
    rng_sed = np.random.default_rng(1929)
    for bu0, bu1, bv0, bv1 in sedum_beds:
        # Thin aluminum planter edging + dark soil tray
        B.box('GreenRoof', 'DSAI_CharcoalSteel', bu0, bu1, bv0, bv0 + 0.04, 5.155, 5.28)
        B.box('GreenRoof', 'DSAI_CharcoalSteel', bu0, bu1, bv1 - 0.04, bv1, 5.155, 5.28)
        B.box('GreenRoof', 'DSAI_CharcoalSteel', bu0, bu0 + 0.04, bv0 + 0.04, bv1 - 0.04, 5.155, 5.28)
        B.box('GreenRoof', 'DSAI_CharcoalSteel', bu1 - 0.04, bu1, bv0 + 0.04, bv1 - 0.04, 5.155, 5.28)
        B.box('GreenRoof', 'DSAI_SedumSoil', bu0 + 0.04, bu1 - 0.04, bv0 + 0.04, bv1 - 0.04, 5.155, 5.25)
        # Organic smooth-shaded rounded/mounded sedum foliage cushions (ZERO flat-topped cylinder drums!)
        nu = max(5, int((bu1 - bu0) / 0.36))
        nv = max(4, int((bv1 - bv0) / 0.36))
        for iu in range(nu):
            for iv in range(nv):
                tu = bu0 + 0.18 + (bu1 - bu0 - 0.36) * (iu + rng_sed.uniform(0.15, 0.85)) / nu
                tv = bv0 + 0.18 + (bv1 - bv0 - 0.36) * (iv + rng_sed.uniform(0.15, 0.85)) / nv
                rx = rng_sed.uniform(0.22, 0.38)
                ry = rng_sed.uniform(0.20, 0.36)
                ht = rng_sed.uniform(0.10, 0.22)
                B.dome('GreenRoof', 'DSAI_Sedum', tu, tv, 5.23, rx, ry, ht, segs=10, rings=4)
                if rng_sed.random() > 0.40:
                    B.dome('GreenRoof', 'DSAI_Sedum', tu + rng_sed.uniform(-0.08, 0.08),
                           tv + rng_sed.uniform(-0.08, 0.08), 5.24, rx * 0.72, ry * 0.72, ht * 1.18, segs=8, rings=3)
    # Slatted weathered timber plank picnic table & benches on angled steel legs (schleman_green_roof_north_2019.jpg!)
    # 5-plank picnic table at (U=23.5, V=11.6)
    for pv in np.linspace(11.20, 11.92, 5):
        B.box('GreenRoof', 'DSAI_WeatheredWood', 22.65, 24.55, pv, pv + 0.13, 5.86, 5.915)
    for bv in (10.68, 10.85, 12.22, 12.39):
        B.box('GreenRoof', 'DSAI_WeatheredWood', 22.65, 24.55, bv, bv + 0.13, 5.56, 5.61)
    for lu in (22.95, 24.25):
        B.box('GreenRoof', 'DSAI_CharcoalSteel', lu - 0.035, lu + 0.035, 10.72, 12.48, 5.50, 5.56)
        B.sloped_v('GreenRoof', 'DSAI_CharcoalSteel', lu - 0.03, lu + 0.03, 10.85, 11.35, 5.155, 5.21, 5.80, 5.86)
        B.sloped_v('GreenRoof', 'DSAI_CharcoalSteel', lu - 0.03, lu + 0.03, 12.35, 11.85, 5.155, 5.21, 5.80, 5.86)
    # Slatted park benches along walkway (3 individual timber planks per bench on steel frame legs!)
    for bu, bv in [(26.6, 11.4), (29.4, 11.8), (31.8, 11.6)]:
        for dv in (-0.17, 0.0, 0.17):
            B.box('GreenRoof', 'DSAI_WeatheredWood', bu - 0.68, bu + 0.68, bv + dv - 0.065, bv + dv + 0.065, 5.56, 5.61)
        for dx in (-0.50, 0.50):
            B.box('GreenRoof', 'DSAI_CharcoalSteel', bu + dx - 0.03, bu + dx + 0.03, bv - 0.20, bv + 0.20, 5.50, 5.56)
            B.box('GreenRoof', 'DSAI_CharcoalSteel', bu + dx - 0.03, bu + dx + 0.03, bv - 0.19, bv - 0.13, 5.155, 5.50)
            B.box('GreenRoof', 'DSAI_CharcoalSteel', bu + dx - 0.03, bu + dx + 0.03, bv + 0.13, bv + 0.19, 5.155, 5.50)
    # Tilted interpretive educational plaques mounted on terracotta-red guardrail (schleman_green_roof_north_2019.jpg!)
    for su, sv, yaw in [(26.2, 8.02, 0.0), (33.32, 11.2, 90.0)]:
        B.rbox('GreenRoof', 'DSAI_WhiteShell', su, sv, 6.08, 0.62, 0.04, 0.42, yaw)
        B.rbox('GreenRoof', 'DSAI_CharcoalSteel', su, sv, 6.08, 0.66, 0.02, 0.46, yaw)

    # =========================================================================
    # 5. ROOF SILHOUETTE (100% matched to esri_aerial_z19.png & msktd_exterior_design_article.jpg!)
    # =========================================================================
    # 5a. 1929 Historic Wing Full Hipped Clay-Tile Roof WITH PUNCHED SKYLIGHT HOLE over East Stairwell!
    add_hip_roof(B, 39.472, 55.330, 4.834, 46.583, Z_EAVE, 16.25, ovh=0.92,
                 skylight_uv=(43.20, 45.60, 24.50, 27.10))
    # Two detailed red-brick chimneys on 1929 wing (verified in photo_7235.jpg & esri_aerial_z19.png!)
    for cu, cv in [(44.2, 40.5), (49.4, 18.2)]:
        B.box('ExtRoof', 'DSAI_Brick', cu - 0.85, cu + 0.85, cv - 1.25, cv + 1.25, 13.4, 17.35)
        B.box('ExtRoof', 'DSAI_Limestone', cu - 0.96, cu + 0.96, cv - 1.36, cv + 1.36, 17.355, 17.55)
        B.box('ExtRoof', 'DSAI_DarkBronze', cu - 0.55, cu + 0.55, cv - 0.90, cv + 0.90, 17.555, 17.64)
        for dv in (-0.65, 0.0, 0.65):
            B.box('ExtRoof', 'DSAI_DarkBronze', cu - 0.89, cu - 0.855, cv + dv - 0.14, cv + dv + 0.14, 15.8, 17.05)
            B.box('ExtRoof', 'DSAI_DarkBronze', cu + 0.855, cu + 0.89, cv + dv - 0.14, cv + dv + 0.14, 15.8, 17.05)
    # East Stairwell Overhead Skylight Lantern curb on 1929 SW roof slope (hollow lightwell opens directly to sky!)
    B.box('ExtRoof', 'DSAI_DarkBronze', 42.95, 45.85, 24.25, 24.45, 13.6, 15.32)
    B.box('ExtRoof', 'DSAI_DarkBronze', 42.95, 45.85, 27.15, 27.35, 13.6, 15.32)
    B.box('ExtRoof', 'DSAI_DarkBronze', 42.95, 43.15, 24.46, 27.14, 13.6, 15.32)
    B.box('ExtRoof', 'DSAI_DarkBronze', 45.65, 45.85, 24.46, 27.14, 13.6, 15.32)
    for vu in [(50.2, 36.2), (50.2, 29.8), (50.2, 12.5)]:
        B.box('ExtRoof', 'DSAI_DarkBronze', vu[0] - 0.45, vu[0] + 0.45, vu[1] - 0.65, vu[1] + 0.65, 13.8, 15.05)

    # 5b. 1980s U-Wing Steeper Scalloped Hipped Clay-Tile Skirt (z_top=16.05 -> clearly visible from eye level!)
    # + Recessed Central Grey Flat Membrane Roof Well + Watertight L3 White Ceiling Deck underneath!
    ov = 0.92
    sk_w = 5.20
    z_top = 16.05
    z_flat = 14.35
    # Dark bronze perimeter soffit & fascia around 1980s wing (non-overlapping L-pieces!)
    B.box('ExtRoof', 'DSAI_DarkBronze', -ov, 11.0 + ov, -ov, 38.42 + ov, Z_EAVE - 0.26, Z_EAVE - 0.01)
    B.box('ExtRoof', 'DSAI_DarkBronze', 11.0 + ov + 0.01, 39.47, 15.235 - ov, 37.52 + ov, Z_EAVE - 0.26, Z_EAVE - 0.01)
    # Continuous solid white ceiling deck above L3 so ZERO roof light leaks or dark charcoal ceiling undersides exist!
    B.box('IntCeilDeck', 'DSAI_CeilingWhite', 0.36, 10.64, 0.36, 38.06, Z_CEIL_L3, Z_EAVE - 0.27)
    B.box('IntCeilDeck', 'DSAI_CeilingWhite', 10.66, 39.45, 15.26, 37.14, Z_CEIL_L3, Z_EAVE - 0.27)
    # 1929 Wing L3 white ceiling deck with TRUE OPEN SKYLIGHT CUTOUT around East Stairwell (U=43.2..45.6, V=24.5..27.1)!
    B.box('IntCeilDeck', 'DSAI_CeilingWhite', 39.85, 54.95, 5.22, 24.48, Z_CEIL_L3, Z_EAVE - 0.27)
    B.box('IntCeilDeck', 'DSAI_CeilingWhite', 39.85, 54.95, 27.12, 46.20, Z_CEIL_L3, Z_EAVE - 0.27)
    B.box('IntCeilDeck', 'DSAI_CeilingWhite', 39.85, 43.18, 24.48, 27.12, Z_CEIL_L3, Z_EAVE - 0.27)
    B.box('IntCeilDeck', 'DSAI_CeilingWhite', 45.62, 54.95, 24.48, 27.12, Z_CEIL_L3, Z_EAVE - 0.27)

    # SW long skirt (U = -ov -> sk_w, V = -ov .. 38.42+ov)
    add_roof_skirt_segment(B, -ov, -ov, -ov, 38.42 + ov,
                           sk_w, sk_w, sk_w, 38.42 - sk_w, Z_EAVE, z_top)
    # SE end of SW wing skirt (V = -ov -> sk_w, U = -ov .. 11.0+ov)
    add_roof_skirt_segment(B, 11.0 + ov, -ov, -ov, -ov,
                           11.0 - sk_w, sk_w, sk_w, sk_w, Z_EAVE, z_top)
    # Inner courtyard SW-wing skirt (U = 11.0+ov -> 11.0-sk_w, V = -ov .. 15.235-ov)
    add_roof_skirt_segment(B, 11.0 + ov, 11.0 + ov, 15.235 - ov, -ov,
                           11.0 - sk_w, 11.0 - sk_w, 15.235 + sk_w, sk_w, Z_EAVE, z_top)
    # NW long skirt (V = 38.42+ov -> 37.52-sk_w, U = -ov .. 39.47)
    add_roof_skirt_segment(B, -ov, 39.47, 38.42 + ov, 37.52 + ov,
                           sk_w, 39.47, 38.42 - sk_w, 37.52 - sk_w, Z_EAVE, z_top)
    # Inner SE courtyard skirt overlooking Green Roof (V = 15.235-ov -> 15.235+sk_w, U = 11.0+ov .. 39.47)
    add_roof_skirt_segment(B, 39.47, 11.0 + ov, 15.235 - ov, 15.235 - ov,
                           39.47, 11.0 - sk_w, 15.235 + sk_w, 15.235 + sk_w, Z_EAVE, z_top)
    # Flat roof well spans U = sk_w .. 39.47, V = 15.235 + sk_w .. 37.52 - sk_w (sits cleanly above IntCeilDeck!)
    u_w0, u_w1 = sk_w, 39.47
    v_w0, v_w1 = 15.235 + sk_w, 37.52 - sk_w
    B.box('ExtRoof', 'DSAI_FlatRoof', u_w0 - 0.2, u_w1 + 0.2, v_w0 - 0.2, v_w1 + 0.2, Z_EAVE, z_flat)
    B.box('ExtRoof', 'DSAI_FlatRoof', sk_w - 0.4, 11.0 - sk_w + 0.4, sk_w - 0.2, v_w0 - 0.21, Z_EAVE, z_flat)
    # Inner parapet walls rising from z_flat to z_top around the flat well
    B.box('ExtRoof', 'DSAI_DarkBronze', u_w0 - 0.22, u_w0 + 0.18, v_w0 + 0.20, v_w1 - 0.20, z_flat + 0.01, z_top + 0.06)
    B.box('ExtRoof', 'DSAI_DarkBronze', u_w0 - 0.22, u_w1, v_w0 - 0.18, v_w0 + 0.18, z_flat + 0.01, z_top + 0.06)
    B.box('ExtRoof', 'DSAI_DarkBronze', u_w0 - 0.22, u_w1, v_w1 - 0.18, v_w1 + 0.18, z_flat + 0.01, z_top + 0.06)
    # Low rooftop mechanical equipment / curbs in recessed flat roof well
    B.box('ExtRoof', 'DSAI_Concrete', 14.0, 21.0, 24.0, 28.0, z_flat + 0.01, z_flat + 0.72)
    B.box('ExtRoof', 'DSAI_DarkBronze', 25.0, 29.5, 25.0, 27.8, z_flat + 0.01, z_flat + 0.65)
    B.box('ExtRoof', 'DSAI_Concrete', 32.0, 36.0, 23.0, 26.5, z_flat + 0.01, z_flat + 0.60)
    B.box('ExtRoof', 'DSAI_DarkBronze', 20.5, 24.5, 21.5, 24.0, z_flat + 0.01, z_flat + 0.45)
    B.box('ExtRoof', 'DSAI_Glass', 20.7, 24.3, 21.7, 23.8, z_flat + 0.455, z_flat + 0.50)


# ---------------------------------------------------------------------------
# Interior Architectural Helpers (Furniture, Doors, Stairs, Restrooms, Ceiling)
# ---------------------------------------------------------------------------
def add_ergonomic_chair(B, cu, cv, z, yaw_deg=0.0, accent='DSAI_RoyalBlue', group='IntFurn'):
    """Contoured 5-star ergonomic mesh swivel chair (msktd_partII_image13.jpg) — zero blocky flat planks!"""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    # 5-spoke star caster base resting cleanly on floor z
    for k in range(5):
        ka = a + k * (2.0 * math.pi / 5.0)
        su, sv = cu + math.cos(ka) * 0.14, cv + math.sin(ka) * 0.14
        B.rbox(group, 'DSAI_WhiteShell', su, sv, z + 0.045, 0.28, 0.035, 0.025, math.degrees(ka))
        B.cyl(group, 'DSAI_CharcoalSteel', cu + math.cos(ka) * 0.26, cv + math.sin(ka) * 0.26, z, z + 0.038, 0.022, segs=8)
    # Pneumatic center cylinder
    B.cyl(group, 'DSAI_CharcoalSteel', cu, cv, z + 0.05, z + 0.43, 0.028, segs=10)
    # Contoured seat pan + upholstered blue cushion
    B.rbox(group, 'DSAI_WhiteShell', cu, cv, z + 0.445, 0.46, 0.45, 0.038, yaw_deg)
    B.rbox(group, accent, cu, cv, z + 0.478, 0.42, 0.41, 0.032, yaw_deg)
    # Curved reclined mesh backrest frame (slight recline back along local +V)
    bu, bv = cu - sa * 0.21, cv + ca * 0.21
    B.rbox(group, 'DSAI_WhiteShell', bu, bv, z + 0.72, 0.44, 0.04, 0.48, yaw_deg)
    B.rbox(group, 'DSAI_CeilingWhite', bu + sa * 0.015, bv - ca * 0.015, z + 0.73, 0.37, 0.02, 0.40, yaw_deg)
    # Twin ergonomic armrests
    for side in (-1, 1):
        au, av = cu + ca * (side * 0.24), cv + sa * (side * 0.24)
        B.rbox(group, 'DSAI_CharcoalSteel', au, av, z + 0.56, 0.03, 0.03, 0.20, yaw_deg)
        B.rbox(group, 'DSAI_CharcoalSteel', au, av, z + 0.66, 0.05, 0.26, 0.025, yaw_deg)


def add_sculpted_wingback(B, cu, cv, z, yaw_deg=0.0, mat='DSAI_NavyFabric', group='IntFurn'):
    """Continuous smooth curved Colloquium wingback swivel lounge chair (ZERO stepped horizontal wing notch!)."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, z + lz)
    # Tapered 4-star brushed stainless swivel base + sleek column
    for k in range(4):
        ka = k * (math.pi / 2.0) + math.pi / 4.0
        B.rod(group, 'DSAI_Stainless', loc(0.0, 0.0, 0.08), loc(math.cos(ka) * 0.30, math.sin(ka) * 0.30, 0.025), 0.020, 0.013, segs=8)
    B.rod(group, 'DSAI_Stainless', loc(0.0, 0.0, 0.06), loc(0.0, 0.0, 0.36), 0.028, 0.024, segs=12)
    # Rounded plush seat cushion (16-segment smooth oval cylinder)
    b = B.get(group, mat)
    n_arc = 12
    # Continuous smooth U-shaped wrap-around wingback shell flowing seamlessly from tall curved back down into sloped armrests!
    # Angle theta runs from -100 deg (left armrest front) through 0 deg (center back) to +100 deg (right armrest front)
    def shell_pt(th_deg, r_off, z_h):
        th = math.radians(th_deg)
        # Local +V is back, +U is right; smooth elliptic wrap (rx=0.32, ry=0.30)
        lu = (0.31 + r_off) * math.sin(th)
        lv = (0.29 + r_off) * math.cos(th)
        return uvz_to_world(*loc(lu, lv, z_h))
    def top_z(th_deg):
        # Smooth bell-curve profile: tall curved headrest/wings at back (1.14 m), sweeping gracefully down to armrest (0.64 m) with ZERO step!
        t = abs(th_deg) / 100.0
        return 0.64 + 0.50 * (0.5 * (1.0 + math.cos(math.pi * min(1.0, max(0.0, (t - 0.15) / 0.85)))))
    th_list = np.linspace(-100.0, 100.0, n_arc + 1)
    for i in range(n_arc):
        t0, t1 = th_list[i], th_list[i + 1]
        z0t, z1t = top_z(t0), top_z(t1)
        # Outer curved back, inner curved back, smooth top crest & bottom rim (thickness 0.075 m)
        o_b0, o_b1 = shell_pt(t0, 0.04, 0.35), shell_pt(t1, 0.04, 0.35)
        o_t0, o_t1 = shell_pt(t0, 0.055, z0t), shell_pt(t1, 0.055, z1t)
        i_b0, i_b1 = shell_pt(t0, -0.035, 0.35), shell_pt(t1, -0.035, 0.35)
        i_t0, i_t1 = shell_pt(t0, -0.025, z0t), shell_pt(t1, -0.025, z1t)
        b.add_quad(o_b0, o_b1, o_t1, o_t0, smooth=True)
        b.add_quad(i_b1, i_b0, i_t0, i_t1, smooth=True)
        b.add_quad(i_t0, i_t1, o_t1, o_t0, smooth=True)
        b.add_quad(o_b0, o_b1, i_b1, i_b0, smooth=True)
    # Close both front armrest end caps smoothly
    for side_th in (-100.0, 100.0):
        zt = top_z(side_th)
        ob, ot, ib, it = shell_pt(side_th, 0.04, 0.35), shell_pt(side_th, 0.055, zt), shell_pt(side_th, -0.035, 0.35), shell_pt(side_th, -0.025, zt)
        if side_th > 0:
            b.add_quad(ob, ib, it, ot)
        else:
            b.add_quad(ib, ob, ot, it)
    # Plush rounded seat cushion nestled cleanly inside the curved shell
    B.cyl(group, mat, cu, cv, z + 0.35, z + 0.47, 0.285, segs=18)


def add_lobby_teal_lounge_chair(B, cu, cv, z, yaw_deg=0.0, mat='DSAI_TealFabric', group='IntFurn'):
    """Curved high-back L1 Lobby teal lounge chair on slender chrome wireframe legs (msktd_exterior_wide.jpg — ZERO boxy cube!)."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    def loc(lu, lv, lz):
        return (cu + ca * lu - sa * lv, cv + sa * lu + ca * lv, z + lz)
    # Slender chrome tubular wireframe sled legs (r = 0.011 m)
    for side in (-1, 1):
        su = side * 0.24
        B.rod(group, 'DSAI_Stainless', loc(su, -0.22, 0.012), loc(su, 0.24, 0.012), 0.011, 0.011, segs=8)
        B.rod(group, 'DSAI_Stainless', loc(su, -0.22, 0.012), loc(su, -0.18, 0.37), 0.011, 0.011, segs=8)
        B.rod(group, 'DSAI_Stainless', loc(su, 0.24, 0.012), loc(su, 0.20, 0.37), 0.011, 0.011, segs=8)
    B.rod(group, 'DSAI_Stainless', loc(-0.24, 0.02, 0.012), loc(0.24, 0.02, 0.012), 0.010, 0.010, segs=8)
    # Smooth 12-segment curved wrap-around lounge shell (gently reclined organic curve, ZERO 90-deg box corners!)
    b = B.get(group, mat)
    n_arc = 12
    def shell_pt(th_deg, r_off, z_h):
        th = math.radians(th_deg)
        recline = max(0.0, (z_h - 0.36) * 0.14)
        lu = (0.31 + r_off) * math.sin(th)
        lv = (0.28 + r_off) * math.cos(th) + recline * math.cos(th)
        return uvz_to_world(*loc(lu, lv, z_h))
    def top_z(th_deg):
        t = abs(th_deg) / 96.0
        return 0.62 + 0.42 * (0.5 * (1.0 + math.cos(math.pi * min(1.0, t))))
    th_list = np.linspace(-96.0, 96.0, n_arc + 1)
    for i in range(n_arc):
        t0, t1 = th_list[i], th_list[i + 1]
        z0t, z1t = top_z(t0), top_z(t1)
        o_b0, o_b1 = shell_pt(t0, 0.035, 0.36), shell_pt(t1, 0.035, 0.36)
        o_t0, o_t1 = shell_pt(t0, 0.045, z0t), shell_pt(t1, 0.045, z1t)
        i_b0, i_b1 = shell_pt(t0, -0.030, 0.36), shell_pt(t1, -0.030, 0.36)
        i_t0, i_t1 = shell_pt(t0, -0.020, z0t), shell_pt(t1, -0.020, z1t)
        b.add_quad(o_b0, o_b1, o_t1, o_t0, smooth=True)
        b.add_quad(i_b1, i_b0, i_t0, i_t1, smooth=True)
        b.add_quad(i_t0, i_t1, o_t1, o_t0, smooth=True)
        b.add_quad(o_b0, o_b1, i_b1, i_b0, smooth=True)
    for side_th in (-96.0, 96.0):
        zt = top_z(side_th)
        ob, ot, ib, it = shell_pt(side_th, 0.035, 0.36), shell_pt(side_th, 0.045, zt), shell_pt(side_th, -0.030, 0.36), shell_pt(side_th, -0.020, zt)
        if side_th > 0:
            b.add_quad(ob, ib, it, ot)
        else:
            b.add_quad(ib, ob, ot, it)
    B.cyl(group, mat, cu, cv, z + 0.36, z + 0.47, 0.275, segs=18)


def add_round_cafe_set(B, cu, cv, z, group='IntFurn'):
    """Smooth 32-seg round oak cafe table + 4 sculpted curved molded-white shell chairs on slender tapered splayed oak legs!"""
    B.cyl(group, 'DSAI_Oak', cu, cv, z + 0.72, z + 0.76, 0.54, segs=32)
    B.cyl(group, 'DSAI_Stainless', cu, cv, z + 0.035, z + 0.72, 0.042, segs=16)
    B.cyl(group, 'DSAI_Stainless', cu, cv, z + 0.002, z + 0.035, 0.30, segs=24)
    b_sh = B.get(group, 'DSAI_WhiteShell')
    for ang in (0, 90, 180, 270):
        yaw = ang + 25.0
        rad = math.radians(yaw)
        ca, sa = math.cos(rad), math.sin(rad)
        xu, xv = cu + ca * 0.80, cv + sa * 0.80
        # Local frame: +lx points outward (toward chair back), +ly points sideways
        def cloc(lx, ly, lz):
            return (xu + ca * lx - sa * ly, xv + sa * lx + ca * ly, z + lz)
        # 4 slender tapered cylindrical splayed oak legs (r_top=0.019 m -> r_bot=0.012 m) + dark steel spider hub!
        for sx in (-1, 1):
            for sy in (-1, 1):
                B.rod(group, 'DSAI_Oak', cloc(sx * 0.13, sy * 0.13, 0.425), cloc(sx * 0.20, sy * 0.20, 0.002), 0.019, 0.012, segs=8)
        B.cyl(group, 'DSAI_CharcoalSteel', xu, xv, z + 0.40, z + 0.435, 0.09, segs=10)
        # Smooth contoured oval seat pan (discreet rounded edge, 16-seg smooth!)
        B.cyl(group, 'DSAI_WhiteShell', xu, xv, z + 0.435, z + 0.465, 0.225, segs=16)
        # Smooth 8-segment curved wrap-around molded shell backrest (curves gently around lumbar & tapers to seat — ZERO 90-deg boards or corner steps!)
        n_arc = 8
        def back_pt(th_deg, r_off, z_h):
            th = math.radians(th_deg)
            recline = (z_h - 0.45) * 0.18
            lx = (0.215 + r_off) * math.cos(th) + recline
            ly = (0.225 + r_off) * math.sin(th)
            return uvz_to_world(*cloc(lx, ly, z_h))
        def back_top_z(th_deg):
            t = abs(th_deg) / 82.0
            return 0.49 + 0.34 * (0.5 * (1.0 + math.cos(math.pi * min(1.0, t))))
        th_l = np.linspace(-82.0, 82.0, n_arc + 1)
        for i in range(n_arc):
            t0, t1 = th_l[i], th_l[i + 1]
            z0t, z1t = back_top_z(t0), back_top_z(t1)
            o_b0, o_b1 = back_pt(t0, 0.016, 0.445), back_pt(t1, 0.016, 0.445)
            o_t0, o_t1 = back_pt(t0, 0.016, z0t), back_pt(t1, 0.016, z1t)
            i_b0, i_b1 = back_pt(t0, -0.014, 0.445), back_pt(t1, -0.014, 0.445)
            i_t0, i_t1 = back_pt(t0, -0.014, z0t), back_pt(t1, -0.014, z1t)
            b_sh.add_quad(o_b0, o_b1, o_t1, o_t0, smooth=True)
            b_sh.add_quad(i_b1, i_b0, i_t0, i_t1, smooth=True)
            b_sh.add_quad(i_t0, i_t1, o_t1, o_t0, smooth=True)
            b_sh.add_quad(o_b0, o_b1, i_b1, i_b0, smooth=True)


def add_blue_bench_cluster(B, cu, cv, z, n_seats=4, along='U', group='IntFurn'):
    """Signature DSAI Research Neighborhood royal-blue benching desk cluster (msktd_partII_image13.jpg)."""
    seat_len = 1.45
    total_len = n_seats * seat_len
    depth = 1.50
    if along == 'U':
        u0, u1 = cu - total_len / 2, cu + total_len / 2
        v0, v1 = cv - depth / 2, cv + depth / 2
        B.box(group, 'DSAI_WhiteShell', u0, u1, v0, v1, z + 0.72, z + 0.76)
        B.box(group, 'DSAI_IntGlass', u0 + 0.05, u1 - 0.05, cv - 0.018, cv + 0.018, z + 0.762, z + 1.22)
        for i in range(n_seats + 1):
            lu = u0 + i * seat_len
            B.box(group, 'DSAI_RoyalBlue', lu - 0.028, lu + 0.028, v0 + 0.04, v0 + 0.10, z + 0.004, z + 0.715)
            B.box(group, 'DSAI_RoyalBlue', lu - 0.028, lu + 0.028, v1 - 0.10, v1 - 0.04, z + 0.004, z + 0.715)
            B.box(group, 'DSAI_RoyalBlue', lu - 0.022, lu + 0.022, v0 + 0.008, v1 - 0.008, z + 0.766, z + 1.18)
        for i in range(n_seats):
            su = u0 + (i + 0.5) * seat_len
            for side in (-1, 1):
                sv = cv + side * 0.45
                B.box(group, 'DSAI_CharcoalSteel', su - 0.34, su + 0.34, cv + side * 0.14, cv + side * 0.175, z + 0.90, z + 1.24)
                B.box(group, 'DSAI_MonitorScreen', su - 0.31, su + 0.31, cv + side * 0.18, cv + side * 0.192, z + 0.93, z + 1.21)
                B.box(group, 'DSAI_RoyalBlue', su + 0.32, su + 0.68, sv - 0.22, sv + 0.22, z, z + 0.66)
                add_ergonomic_chair(B, su, cv + side * 1.04, z, 0.0 if side > 0 else 180.0, 'DSAI_RoyalBlue', group)
    else:
        u0, u1 = cu - depth / 2, cu + depth / 2
        v0, v1 = cv - total_len / 2, cv + total_len / 2
        B.box(group, 'DSAI_WhiteShell', u0, u1, v0, v1, z + 0.72, z + 0.76)
        B.box(group, 'DSAI_IntGlass', cu - 0.018, cu + 0.018, v0 + 0.05, v1 - 0.05, z + 0.762, z + 1.22)
        for i in range(n_seats + 1):
            lv = v0 + i * seat_len
            B.box(group, 'DSAI_RoyalBlue', u0 + 0.04, u0 + 0.10, lv - 0.028, lv + 0.028, z + 0.004, z + 0.715)
            B.box(group, 'DSAI_RoyalBlue', u1 - 0.10, u1 - 0.04, lv - 0.028, lv + 0.028, z + 0.004, z + 0.715)
            B.box(group, 'DSAI_RoyalBlue', u0 + 0.008, u1 - 0.008, lv - 0.022, lv + 0.022, z + 0.766, z + 1.18)
        for i in range(n_seats):
            sv = v0 + (i + 0.5) * seat_len
            for side in (-1, 1):
                B.box(group, 'DSAI_CharcoalSteel', cu + side * 0.14, cu + side * 0.175, sv - 0.34, sv + 0.34, z + 0.90, z + 1.24)
                B.box(group, 'DSAI_MonitorScreen', cu + side * 0.18, cu + side * 0.192, sv - 0.31, sv + 0.31, z + 0.93, z + 1.21)
                B.box(group, 'DSAI_RoyalBlue', cu + side * 0.45 - 0.22, cu + side * 0.45 + 0.22, sv + 0.32, sv + 0.68, z, z + 0.66)
                add_ergonomic_chair(B, cu + side * 1.04, sv, z, -90.0 if side > 0 else 90.0, 'DSAI_RoyalBlue', group)


def add_conference_room_set(B, cu, cv, z, length=3.8, width=1.35, along='U', group='IntFurn'):
    """Conference table + contoured 5-star ergonomic chairs around it."""
    if along == 'U':
        B.box(group, 'DSAI_Oak', cu - length / 2, cu + length / 2, cv - width / 2, cv + width / 2, z + 0.72, z + 0.77)
        for du in (-length * 0.32, length * 0.32):
            B.box(group, 'DSAI_CharcoalSteel', cu + du - 0.08, cu + du + 0.08, cv - 0.35, cv + 0.35, z, z + 0.718)
        for du in np.linspace(-length * 0.38, length * 0.38, 4):
            for side in (-1, 1):
                add_ergonomic_chair(B, cu + du, cv + side * (width / 2 + 0.38), z, 0.0 if side > 0 else 180.0, 'DSAI_CharcoalFabric', group)
    else:
        B.box(group, 'DSAI_Oak', cu - width / 2, cu + width / 2, cv - length / 2, cv + length / 2, z + 0.72, z + 0.77)
        for dv in (-length * 0.32, length * 0.32):
            B.box(group, 'DSAI_CharcoalSteel', cu - 0.35, cu + 0.35, cv + dv - 0.08, cv + dv + 0.08, z, z + 0.718)
        for dv in np.linspace(-length * 0.38, length * 0.38, 4):
            for side in (-1, 1):
                add_ergonomic_chair(B, cu + side * (width / 2 + 0.38), cv + dv, z, -90.0 if side > 0 else 90.0, 'DSAI_CharcoalFabric', group)


def add_faculty_office(B, u0, u1, v0, v1, z, z_top, glass_side='+U', group='IntWall'):
    """Glass-fronted faculty/advising office with warm oak sliding door, desk & chair (msktd_partII_image13.jpg)."""
    t = 0.12
    # Solid gypsum side/back partitions (only on interior edges; caller avoids exterior window walls)
    if glass_side == '+U':
        # Glass front along u1, solid side walls along v0 & v1 (clean 6mm vertical/horizontal insets -> ZERO coplanar overlap!)
        B.box(group, 'DSAI_WhiteWall', u0, u1, v0, v0 + t, z + 0.006, z_top - 0.006)
        B.box(group, 'DSAI_WhiteWall', u0, u1, v1 - t, v1, z + 0.006, z_top - 0.006)
        B.box(group, 'DSAI_CharcoalSteel', u1 - 0.055, u1 + 0.015, v0 + t + 0.004, v1 - t - 0.004, z + 2.38, z + 2.454)
        B.box(group, 'DSAI_WhiteWall', u1 - 0.08, u1 + 0.04, v0 + t + 0.004, v1 - t - 0.004, z + 2.462, z_top - 0.006)
        vm = v0 + 1.15
        B.box(group, 'DSAI_Oak', u1 - 0.05, u1 + 0.01, v0 + 0.16, vm, z + 0.01, z + 2.374)
        B.box(group, 'DSAI_IntGlass', u1 - 0.03, u1 - 0.01, vm + 0.04, v1 - 0.14, z + 0.05, z + 2.374)
        B.box(group, 'DSAI_CharcoalSteel', u1 - 0.055, u1 + 0.015, vm + 0.004, vm + 0.048, z + 0.006, z + 2.374)
    elif glass_side == '-U':
        B.box(group, 'DSAI_WhiteWall', u0, u1, v0, v0 + t, z + 0.006, z_top - 0.006)
        B.box(group, 'DSAI_WhiteWall', u0, u1, v1 - t, v1, z + 0.006, z_top - 0.006)
        B.box(group, 'DSAI_WhiteWall', u0 - 0.04, u0 + 0.08, v0 + t + 0.004, v1 - t - 0.004, z + 2.462, z_top - 0.006)
        vm = v0 + 1.15
        B.box(group, 'DSAI_Oak', u0 - 0.01, u0 + 0.05, v0 + 0.16, vm, z + 0.01, z + 2.374)
        B.box(group, 'DSAI_IntGlass', u0 + 0.01, u0 + 0.03, vm + 0.04, v1 - 0.14, z + 0.05, z + 2.374)
        B.box(group, 'DSAI_CharcoalSteel', u0 - 0.015, u0 + 0.055, vm + 0.004, vm + 0.048, z + 0.006, z + 2.374)
    elif glass_side == '-V':
        B.box(group, 'DSAI_WhiteWall', u0, u0 + t, v0, v1, z + 0.006, z_top - 0.006)
        B.box(group, 'DSAI_WhiteWall', u1 - t, u1, v0, v1, z + 0.006, z_top - 0.006)
        B.box(group, 'DSAI_WhiteWall', u0 + t + 0.004, u1 - t - 0.004, v0 - 0.04, v0 + 0.08, z + 2.462, z_top - 0.006)
        um = u0 + 1.15
        B.box(group, 'DSAI_Oak', u0 + 0.16, um, v0 - 0.01, v0 + 0.05, z + 0.01, z + 2.374)
        B.box(group, 'DSAI_IntGlass', um + 0.04, u1 - 0.14, v0 + 0.01, v0 + 0.03, z + 0.05, z + 2.374)
        B.box(group, 'DSAI_CharcoalSteel', um + 0.004, um + 0.048, v0 - 0.015, v0 + 0.055, z + 0.006, z + 2.374)

    # Office desk + contoured ergonomic chair + monitor inside
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    B.box('IntFurn', 'DSAI_Oak', cu - 0.70, cu + 0.70, cv - 0.36, cv + 0.36, z + 0.72, z + 0.76)
    B.box('IntFurn', 'DSAI_CharcoalSteel', cu - 0.65, cu - 0.58, cv - 0.30, cv + 0.30, z, z + 0.718)
    B.box('IntFurn', 'DSAI_CharcoalSteel', cu + 0.58, cu + 0.65, cv - 0.30, cv + 0.30, z, z + 0.718)
    B.box('IntFurn', 'DSAI_MonitorScreen', cu - 0.25, cu + 0.25, cv - 0.15, cv - 0.11, z + 0.85, z + 1.16)
    add_ergonomic_chair(B, cu, cv + 0.76, z, 0.0, 'DSAI_RoyalBlue', 'IntFurn')


def add_exposed_ceiling_and_lights(B, u0, u1, v0, v1, z_ceil, spacing_u=4.5, spacing_v=4.5,
                                   skip_boxes=(), group='IntCeil'):
    """Exposed painted-white structural beam grid (ZERO coplanar beam crossing z-fighting!) + linear LED pendants."""
    def in_skip(u, v):
        return any(su0 < u < su1 and sv0 < v < sv1 for su0, su1, sv0, sv1 in skip_boxes)

    # Primary U-running structural girders (deeper: z_ceil-0.34 .. z_ceil-0.015)
    u = u0 + 1.5
    while u < u1 - 0.8:
        v_cur = v0
        while v_cur < v1 - 0.2:
            v_nxt = min(v1, v_cur + 1.2)
            if not in_skip(u, 0.5 * (v_cur + v_nxt)):
                B.box(group, 'DSAI_CeilingWhite', u - 0.14, u + 0.14, v_cur + 0.004, v_nxt - 0.004, z_ceil - 0.34, z_ceil - 0.015)
            v_cur = v_nxt
        u += spacing_u
    # Secondary V-running joists cleanly offset vertically (z_ceil-0.27 .. z_ceil-0.025) -> ZERO black crossing squares!
    v = v0 + 1.5
    while v < v1 - 0.8:
        u_cur = u0
        while u_cur < u1 - 0.2:
            u_nxt = min(u1, u_cur + 1.2)
            if not in_skip(0.5 * (u_cur + u_nxt), v):
                B.box(group, 'DSAI_CeilingWhite', u_cur + 0.004, u_nxt - 0.004, v - 0.11, v + 0.11, z_ceil - 0.27, z_ceil - 0.025)
            u_cur = u_nxt
        # Suspended white linear LED luminaire bars
        lu = u0 + 1.6
        while lu < u1 - 1.6:
            if not in_skip(lu, v):
                B.box(group, 'DSAI_WhiteShell', lu - 1.05, lu + 1.05, v - 0.055, v + 0.055, z_ceil - 0.58, z_ceil - 0.52)
                B.box(group, 'DSAI_LinearLED', lu - 1.00, lu + 1.00, v - 0.042, v + 0.042, z_ceil - 0.615, z_ceil - 0.584)
            lu += spacing_u
        v += spacing_v


def add_restroom_core(B, z, z_ceil, group='IntCore'):
    """Men's & Women's Restrooms + Elevators at U=31.5..39.2, V=17.5..32.5 (board_floorplan-10..12.png)."""
    z0_w, z1_w = z + 0.006, z_ceil - 0.006  # Clean 6mm vertical clearance from floor & ceiling deck -> zero coplanar overlap!
    # Twin Elevator Shafts (U = 31.6 .. 34.8, V = 22.4 .. 28.0) + clean interior cab floor decks
    B.box(group, 'DSAI_WhiteWall', 31.6, 34.8, 22.4, 22.6, z0_w, z1_w)
    B.box(group, 'DSAI_WhiteWall', 31.6, 34.8, 27.8, 28.0, z0_w, z1_w)
    B.box(group, 'DSAI_WhiteWall', 34.6, 34.8, 22.61, 27.79, z0_w, z1_w)
    B.box(group, 'DSAI_WhiteWall', 31.6, 34.59, 25.1, 25.3, z0_w, z1_w)
    B.box(group, 'DSAI_Terrazzo', 31.7, 34.58, 22.62, 25.08, z + 0.008, z + 0.08)
    B.box(group, 'DSAI_Terrazzo', 31.7, 34.58, 25.32, 27.78, z + 0.008, z + 0.08)
    # Brushed stainless elevator doors facing west (-U) into elevator lobby
    for ev0, ev1 in [(23.1, 24.5), (25.9, 27.3)]:
        B.box(group, 'DSAI_CharcoalSteel', 31.52, 31.68, ev0 - 0.12, ev1 + 0.12, z0_w, z + 2.38)
        B.box(group, 'DSAI_Stainless', 31.56, 31.64, ev0, 0.5 * (ev0 + ev1) - 0.015, z + 0.02, z + 2.28)
        B.box(group, 'DSAI_Stainless', 31.56, 31.64, 0.5 * (ev0 + ev1) + 0.015, ev1, z + 0.02, z + 2.28)
    # Restroom enclosure (U = 35.6 .. 39.2, V = 20.0 .. 31.5)
    B.box(group, 'DSAI_WhiteWall', 35.6, 39.2, 20.0, 20.16, z0_w, z1_w)
    B.box(group, 'DSAI_WhiteWall', 35.6, 39.03, 25.7, 25.86, z0_w, z1_w)
    B.box(group, 'DSAI_WhiteWall', 35.6, 39.2, 31.3, 31.46, z0_w, z1_w)
    B.box(group, 'DSAI_WhiteWall', 39.04, 39.2, 20.17, 31.29, z0_w, z1_w)
    # Restroom entrance doors (openings at V=20.6..21.6 and V=26.3..27.3)
    B.box(group, 'DSAI_WhiteWall', 35.6, 35.76, 21.6, 25.69, z0_w, z1_w)
    B.box(group, 'DSAI_WhiteWall', 35.6, 35.76, 27.3, 31.29, z0_w, z1_w)
    B.box(group, 'DSAI_Oak', 35.58, 35.70, 20.55, 21.55, z + 0.01, z + 2.25)
    B.box(group, 'DSAI_Oak', 35.58, 35.70, 26.25, 27.25, z + 0.01, z + 2.25)
    # Stalls, granite vanity counters & mirrors inside both restrooms
    for base_v in (20.2, 25.9):
        B.box('IntFurn', 'DSAI_Marble', 35.8, 36.4, base_v + 1.8, base_v + 4.8, z + 0.82, z + 0.88)
        B.box('IntFurn', 'DSAI_Stainless', 35.76, 35.80, base_v + 1.9, base_v + 4.7, z + 1.15, z + 2.05)
        for st_v in (base_v + 1.5, base_v + 2.7, base_v + 3.9):
            B.box('IntFurn', 'DSAI_CharcoalSteel', 37.6, 39.0, st_v, st_v + 0.05, z + 0.25, z + 1.95)
            B.box('IntFurn', 'DSAI_WhiteShell', 38.45, 38.92, st_v + 0.35, st_v + 0.78, z + 0.02, z + 0.44)


def add_historic_east_stairwell(B, group='IntStair'):
    """Historic 1929 Open-Well East Stairwell (3502) from L1 -> L2 -> L3 -> Roof Skylight!
    Directly matches msktd_sky_light.jpg & msktd_partII_image10.jpg!
    Footprint: U = 42.0 .. 46.8, V = 23.2 .. 28.4
    """
    u0, u1, v0, v1 = 42.0, 46.8, 23.2, 28.4
    # Open center light shaft (U = 43.3 .. 45.5, V = 24.6 .. 27.0) rising straight up to the skylight!
    # Build perimeter switchback stair flights L1->L2 and L2->L3
    for z_lo, z_hi in [(Z_L1, Z_L2), (Z_L2, Z_L3)]:
        z_mid = 0.5 * (z_lo + z_hi)
        # Half-landing on NE side (U = 45.5 .. 46.8, V = 23.2 .. 28.4)
        B.box(group, 'DSAI_Terrazzo', 45.5, u1, v0, v1, z_mid - 0.16, z_mid)
        # Flight 1 along South edge (V = 23.2 .. 24.6, U = 42.3 -> 45.5, rising z_lo -> z_mid)
        n1 = 12
        for s in range(n1):
            t0, t1 = s / n1, (s + 1) / n1
            B.box(group, 'DSAI_SlateTile', 42.3 + t0 * 3.2, 42.3 + t1 * 3.2, v0, 24.6,
                  z_lo + t0 * (z_mid - z_lo) - 0.14, z_lo + t1 * (z_mid - z_lo))
        # Flight 2 along North edge (V = 27.0 .. 28.4, U = 45.5 -> 42.3, rising z_mid -> z_hi)
        for s in range(n1):
            t0, t1 = s / n1, (s + 1) / n1
            B.box(group, 'DSAI_SlateTile', 45.5 - t1 * 3.2, 45.5 - t0 * 3.2, 27.0, v1,
                  z_mid + t0 * (z_hi - z_mid) - 0.14, z_mid + t1 * (z_hi - z_mid))
        # Iconic black steel vertical-bar balusters + warm oak top handrails around the open well!
        for z_rail in (z_lo, z_hi):
            for bu in np.linspace(43.35, 45.45, 11):
                B.box(group, 'DSAI_CharcoalSteel', bu - 0.015, bu + 0.015, 24.58, 24.62, z_rail, z_rail + 1.02)
                B.box(group, 'DSAI_CharcoalSteel', bu - 0.015, bu + 0.015, 26.98, 27.02, z_rail, z_rail + 1.02)
            for bv in np.linspace(24.65, 26.95, 11):
                B.box(group, 'DSAI_CharcoalSteel', 43.28, 43.32, bv - 0.015, bv + 0.015, z_rail, z_rail + 1.02)
                B.box(group, 'DSAI_CharcoalSteel', 45.48, 45.52, bv - 0.015, bv + 0.015, z_rail, z_rail + 1.02)
            # Warm oak top rail & black corner newel posts
            B.box(group, 'DSAI_Oak', 43.26, 45.54, 24.56, 24.64, z_rail + 1.00, z_rail + 1.06)
            B.box(group, 'DSAI_Oak', 43.26, 45.54, 26.96, 27.04, z_rail + 1.00, z_rail + 1.06)
            B.box(group, 'DSAI_Oak', 43.26, 43.34, 24.56, 27.04, z_rail + 1.00, z_rail + 1.06)
            B.box(group, 'DSAI_Oak', 45.46, 45.54, 24.56, 27.04, z_rail + 1.00, z_rail + 1.06)
            for nu in (43.30, 45.50):
                for nv in (24.60, 27.00):
                    B.box(group, 'DSAI_CharcoalSteel', nu - 0.055, nu + 0.055, nv - 0.055, nv + 0.055, z_rail, z_rail + 1.12)
    # Level 3 Full Framed Architectural Glass Storefront & Oak Door (ZERO floating freestanding tan slab!)
    for mv in (23.22, 24.55, 25.88, 27.20, 28.34):
        B.box(group, 'DSAI_CharcoalSteel', 41.94, 42.06, mv - 0.035, mv + 0.035, Z_L3 + 0.006, Z_CEIL_L3 - 0.01)
    B.box(group, 'DSAI_CharcoalSteel', 41.94, 42.06, 23.22, 28.34, Z_CEIL_L3 - 0.08, Z_CEIL_L3 - 0.01)
    B.box(group, 'DSAI_CharcoalSteel', 41.94, 42.06, 23.22, 27.20, Z_L3 + 0.006, Z_L3 + 0.075)
    B.box(group, 'DSAI_CharcoalSteel', 41.94, 42.06, 27.20, 28.34, Z_L3 + 2.38, Z_L3 + 2.45)  # Door transom header
    B.box(group, 'DSAI_IntGlass', 41.98, 42.02, 23.26, 27.16, Z_L3 + 0.08, Z_CEIL_L3 - 0.085)
    B.box(group, 'DSAI_IntGlass', 41.98, 42.02, 27.24, 28.30, Z_L3 + 2.455, Z_CEIL_L3 - 0.085)  # Glass transom above door
    B.box(group, 'DSAI_Oak', 41.96, 42.04, 27.24, 28.30, Z_L3 + 0.01, Z_L3 + 2.375)
    B.rod(group, 'DSAI_Stainless', (41.91, 27.36, Z_L3 + 0.85), (41.91, 27.36, Z_L3 + 1.45), 0.015, 0.015, segs=8)
    # Hollow bright white skylight lightwell shaft from L3 ceiling (12.40) straight up through cut soffit & roof to bright daylight glass!
    B.box('ExtRoof', 'DSAI_WhiteWall', 43.10, 45.70, 24.38, 24.54, Z_CEIL_L3 - 0.02, 15.18)
    B.box('ExtRoof', 'DSAI_WhiteWall', 43.10, 45.70, 27.06, 27.22, Z_CEIL_L3 - 0.02, 15.18)
    B.box('ExtRoof', 'DSAI_WhiteWall', 43.10, 43.26, 24.55, 27.05, Z_CEIL_L3 - 0.02, 15.18)
    B.box('ExtRoof', 'DSAI_WhiteWall', 45.54, 45.70, 24.55, 27.05, Z_CEIL_L3 - 0.02, 15.18)
    # Bright sky-lit overhead skylight glazing (100% transparent to sun/sky diffuse & shadow rays!)
    B.box('ExtRoof', 'DSAI_SkylightGlass', 43.26, 45.54, 24.55, 27.05, 15.14, 15.20)


def add_west_exit_stair(B, group='IntStair'):
    """West Exit Stairwell (U = 11.4 .. 16.2, V = 14.8 .. 17.8) connecting L1 -> L2 -> L3."""
    for z_lo, z_hi in [(Z_L1, Z_L2), (Z_L2, Z_L3)]:
        z_mid = 0.5 * (z_lo + z_hi)
        B.box(group, 'DSAI_Concrete', 15.0, 16.2, 14.8, 17.8, z_mid - 0.16, z_mid)
        for s in range(11):
            t0, t1 = s / 11.0, (s + 1) / 11.0
            B.box(group, 'DSAI_Concrete', 11.6 + t0 * 3.4, 11.6 + t1 * 3.4, 14.9, 16.2,
                  z_lo + t0 * (z_mid - z_lo) - 0.14, z_lo + t1 * (z_mid - z_lo))
            B.box(group, 'DSAI_Concrete', 15.0 - t1 * 3.4, 15.0 - t0 * 3.4, 16.4, 17.7,
                  z_mid + t0 * (z_hi - z_mid) - 0.14, z_mid + t1 * (z_hi - z_mid))
        # Enclosure walls with oak stair doors
        B.box(group, 'DSAI_WhiteWall', 11.3, 16.3, 14.7, 14.85, z_lo, z_hi - 0.15)
        B.box(group, 'DSAI_WhiteWall', 11.3, 16.3, 17.75, 17.9, z_lo, z_hi - 0.15)
        B.box(group, 'DSAI_WhiteWall', 16.15, 16.3, 14.7, 17.9, z_lo, z_hi - 0.15)
        B.box(group, 'DSAI_Oak', 11.32, 11.44, 16.5, 17.5, z_lo + 0.01, z_lo + 2.25)


# ---------------------------------------------------------------------------
# Complete Multi-Floor Walkable Interior Builder (Levels 1, 2, 3)
# ---------------------------------------------------------------------------
def build_interior(B):
    # =========================================================================
    # STRUCTURAL EXPOSED CONCRETE COLUMNS (strictly within enclosed story heights!)
    # =========================================================================
    col_coords_3story = [
        (11.2, 22.8), (11.2, 30.2), (17.8, 30.2), (24.8, 30.2),
        (25.2, 22.8), (29.8, 18.2),
        (40.2, 16.5), (40.2, 33.5), (47.4, 14.5), (47.4, 34.5),
    ]
    for cu, cv in col_coords_3story:
        B.box('IntStruct', 'DSAI_Concrete', cu - 0.28, cu + 0.28, cv - 0.28, cv + 0.28, Z_L1, Z_CEIL_L3)
    # 2-story SE bay column (stops at Z_CEIL_L2, never pierces L3 terrace!)
    B.box('IntStruct', 'DSAI_Concrete', 17.52, 18.08, 11.92, 12.48, Z_L1, Z_CEIL_L2)
    # 1-story Lobby/Green-Roof column (stops at Z_CEIL_L1, never pierces Green Roof!)
    B.box('IntStruct', 'DSAI_Concrete', 24.92, 25.48, 11.92, 12.48, Z_L1, Z_CEIL_L1)

    # =========================================================================
    # LEVEL 1 (Z = 0.45 .. 4.92) — Lobby, Purdue Seal, Amphitheater Stair,
    # Colloquium w/ Folding Glass Doors, SW Labs/Advising, NE Data Center & Classrooms
    # =========================================================================
    # Level 1 Ground Floor Slabs (seamless continuous floor w/ 3mm micro-seams -> ZERO floor trenches & ZERO brick overlap!)
    B.box('IntFloorL1', 'DSAI_Terrazzo', 0.48, 10.996, 0.48, 37.94, 0.008, Z_L1)         # SW Wing
    B.box('IntFloorL1', 'DSAI_Terrazzo', 11.00, 39.45, 15.244, 36.19, 0.008, Z_L1)       # Main Lobby & Core
    B.box('IntFloorL1', 'DSAI_Terrazzo', 11.00, 18.14, 2.02, 8.116, 0.008, Z_L1)         # 2-Story SE Bay L1 South
    B.box('IntFloorL1', 'DSAI_Terrazzo', 11.00, 26.224, 8.12, 15.24, 0.008, Z_L1)        # Continuous SE Entry Lobby (zero trench!)
    B.box('IntFloorL1', 'DSAI_Carpet', 26.23, 33.36, 8.12, 15.24, 0.008, Z_L1)           # Colloquium Carpet
    B.box('IntFloorL1', 'DSAI_Terrazzo', 39.95, 54.85, 5.32, 33.39, 0.008, Z_L1)         # 1929 Wing South/Mid
    B.box('IntFloorL1', 'DSAI_Concrete', 39.95, 54.85, 33.61, 46.10, 0.008, Z_L1)        # 1929 North Data Center
    # Dark Slate Tile Floor Zone around Base of Oak Amphitheater (matching msktd_stair_landing.jpg!)
    B.box('IntFloorL1', 'DSAI_SlateTile', 12.2, 25.0, 18.0, 29.0, Z_L1 - 0.01, Z_L1 + 0.012)

    # 1. GIANT PURDUE UNIVERSITY GOLD TERRAZZO SEAL (msktd_exterior_wide.jpg!)
    B.box('IntLobby', 'DSAI_PurdueSeal', 18.8, 22.8, 10.6, 14.6, Z_L1 - 0.005, Z_L1 + 0.012, top_uv=True)

    # 2. DONOR RECOGNITION WALL & DARK LOCKERS (msktd_exterior_wide.jpg!)
    B.box('IntLobby', 'DSAI_WhiteWall', 25.2, 31.2, 28.6, 28.85, Z_L1, Z_CEIL_L1)
    B.box('IntLobby', 'DSAI_DonorWall', 25.6, 30.8, 28.54, 28.60, Z_L1 + 0.15, Z_L1 + 3.40, front_uv='-V')
    # Dark charcoal student locker bank
    B.box('IntLobby', 'DSAI_CharcoalSteel', 23.0, 25.2, 28.55, 28.95, Z_L1, Z_L1 + 2.55)

    # 3. LOBBY LOUNGE FURNITURE (sculpted teal armchairs, smooth round oak cafe tables & splayed shell chairs)
    for cu, cv in [(15.2, 11.4), (15.2, 13.8), (22.4, 15.8), (26.2, 17.5), (27.5, 25.0), (14.5, 32.2), (20.5, 32.2)]:
        add_round_cafe_set(B, cu, cv, Z_L1)
    # Curved high-back teal lounge armchairs on slender chrome wireframe legs around smooth coffee tables (msktd_exterior_wide.jpg!)
    for cu, cv in [(17.4, 10.4), (24.0, 11.0)]:
        B.cyl('IntFurn', 'DSAI_Oak', cu, cv, Z_L1 + 0.52, Z_L1 + 0.56, 0.36, segs=24)
        B.cyl('IntFurn', 'DSAI_Stainless', cu, cv, Z_L1 + 0.03, Z_L1 + 0.52, 0.03, segs=12)
        B.cyl('IntFurn', 'DSAI_Stainless', cu, cv, Z_L1 + 0.002, Z_L1 + 0.03, 0.22, segs=16)
        add_lobby_teal_lounge_chair(B, cu - 0.90, cv, Z_L1, 90.0, 'DSAI_TealFabric', 'IntFurn')
        add_lobby_teal_lounge_chair(B, cu + 0.90, cv, Z_L1, -90.0, 'DSAI_TealFabric', 'IntFurn')

    # 4. SIGNATURE OAK AMPHITHEATER / SOCIAL STAIR (L1 -> L2 Atrium Void: U=14.5..24.5, V=18.2..27.6)
    # ZERO CLIPPING: Walking stair treads stay 0.30m clear of right neural wall + SMOOTH SLOPED stringers, glass & handrails!
    B.box('IntAtrium', 'DSAI_NeuralWall', 14.5, 24.42, 27.48, 27.62, Z_L1, Z_L2 + 0.35, front_uv='-V')
    B.box('IntAtrium', 'DSAI_NeuralWall', 24.42, 24.56, 18.2, 27.62, Z_L1, Z_L2 + 0.35, front_uv='-U')
    # 5 Broad White-Oak Amphitheater Seating Tiers (rising from Z_L1=0.45 to mid-landing Z=2.70 along V=18.8..24.6)
    cushion_mats = ['DSAI_TealFabric', 'DSAI_RoyalBlue', 'DSAI_PurpleFabric', 'DSAI_CharcoalFabric']
    for tier in range(5):
        zt0 = Z_L1 + tier * 0.45
        zt1 = zt0 + 0.45
        vt0 = 18.6 + tier * 1.05
        vt1 = 24.55
        ut0 = 15.2 + tier * 0.30
        ut1 = 22.35
        B.box('IntAtrium', 'DSAI_Oak', ut0, ut1, vt0, vt1, Z_L1, zt1)
        cm1 = cushion_mats[tier % 4]
        cm2 = cushion_mats[(tier + 2) % 4]
        B.box('IntAtrium', cm1, ut0 + 0.65, ut0 + 2.25, vt0 + 0.08, vt0 + 0.54, zt1 + 0.004, zt1 + 0.11)
        B.box('IntAtrium', cm2, ut0 + 3.55, ut0 + 5.15, vt0 + 0.08, vt0 + 0.54, zt1 + 0.004, zt1 + 0.11)
    # Walkable oak lower stair run (U = 22.40 .. 24.10 — pulled 0.32m CLEAR of neural wall at U=24.42!)
    for st in range(13):
        t0, t1 = st / 13.0, (st + 1) / 13.0
        B.box('IntAtrium', 'DSAI_Oak', 22.40, 24.10, 18.60 + t0 * 5.80, 18.60 + t1 * 5.80,
              Z_L1 + t0 * 2.25 - 0.14, Z_L1 + t1 * 2.25)
    # Twin SMOOTH SLOPED bent stainless-steel pipe handrails + vertical stanchions along walking stair (msktd_stair_landing.jpg!)
    for hu in (22.48, 24.02):
        B.sloped_v('IntAtrium', 'DSAI_Stainless', hu - 0.022, hu + 0.022, 18.55, 24.45,
                   Z_L1 + 0.90, Z_L1 + 0.945, 2.70 + 0.90, 2.70 + 0.945)
        for pv, pz in [(18.65, Z_L1), (20.55, Z_L1 + 0.74), (22.45, Z_L1 + 1.48), (24.35, 2.70)]:
            B.cyl('IntAtrium', 'DSAI_Stainless', hu, pv, pz, pz + 0.92, 0.018, segs=10)
    # Mid-landing platform at Z = 2.70 (pulled cleanly clear of neural walls!)
    B.box('IntAtrium', 'DSAI_Oak', 19.8, 24.35, 24.45, 27.42, 2.48, 2.70)
    # Upper communicating flight turning west (U = 19.90 -> 14.55, V = 24.90 .. 27.32, rising 2.70 -> Z_L2=5.15)
    for st in range(13):
        t0, t1 = st / 13.0, (st + 1) / 13.0
        B.box('IntAtrium', 'DSAI_Oak', 19.90 - t1 * 5.35, 19.90 - t0 * 5.35, 24.96, 27.32,
              2.70 + t0 * 2.45 - 0.15, 2.70 + t1 * 2.45)
    # SMOOTH SLOPED dark-charcoal steel stringer + SMOOTH SLOPED crystal-clear glass balustrade + stainless top rail!
    B.sloped_u('IntAtrium', 'DSAI_CharcoalSteel', 14.55, 19.95, 24.80, 24.95,
               Z_L2 - 0.36, Z_L2 + 0.04, 2.70 - 0.36, 2.70 + 0.04)
    B.sloped_u('IntAtrium', 'DSAI_IntGlass', 14.55, 19.95, 24.86, 24.89,
               Z_L2 + 0.04, Z_L2 + 1.04, 2.70 + 0.04, 2.70 + 1.04)
    B.sloped_u('IntAtrium', 'DSAI_Stainless', 14.55, 19.95, 24.84, 24.91,
               Z_L2 + 1.04, Z_L2 + 1.09, 2.70 + 1.04, 2.70 + 1.09)

    # 5. COLLOQUIUM / EVENT ROOM WITH OVERHEAD FOLDING GLASS GARAGE DOORS (U = 26.2 .. 33.4, V = 8.0 .. 15.2)
    for mu in (26.3, 27.4, 29.8, 30.6, 32.8, 33.4):
        B.box('IntWall', 'DSAI_CharcoalSteel', mu - 0.10, mu + 0.10, 15.00, 15.22, Z_L1, Z_CEIL_L1 - 0.01)
    B.box('IntWall', 'DSAI_CharcoalSteel', 26.2, 33.5, 15.00, 15.22, Z_L1 + 3.05, Z_CEIL_L1 - 0.01)
    for gu0, gu1 in [(27.5, 29.7), (30.7, 32.7)]:
        gm = 0.5 * (gu0 + gu1)
        B.box('IntWall', 'DSAI_CharcoalSteel', gu0, gu1, 13.00, 13.08, Z_L1 + 2.92, Z_L1 + 3.02)
        B.box('IntWall', 'DSAI_CharcoalSteel', gu0, gu1, 14.00, 14.08, Z_L1 + 2.92, Z_L1 + 3.02)
        B.box('IntWall', 'DSAI_CharcoalSteel', gu0, gu1, 15.02, 15.10, Z_L1 + 2.92, Z_L1 + 3.02)
        for rx in (gu0, gm, gu1 - 0.08):
            B.box('IntWall', 'DSAI_CharcoalSteel', rx, rx + 0.08, 13.08, 15.02, Z_L1 + 2.92, Z_L1 + 3.02)
        B.box('IntWall', 'DSAI_IntGlass', gu0 + 0.08, gu1 - 0.08, 13.08, 15.02, Z_L1 + 2.96, Z_L1 + 2.98)
    # Colloquium sculpted navy wingback swivel chairs + smooth round oak collab tables + grounded seminar table!
    for cu, cv in [(27.8, 11.2), (31.5, 10.8)]:
        B.cyl('IntFurn', 'DSAI_Oak', cu, cv, Z_L1 + 0.72, Z_L1 + 0.76, 0.55, segs=32)
        B.cyl('IntFurn', 'DSAI_Stainless', cu, cv, Z_L1 + 0.03, Z_L1 + 0.72, 0.045, segs=14)
        B.cyl('IntFurn', 'DSAI_Stainless', cu, cv, Z_L1, Z_L1 + 0.03, 0.30, segs=24)
        add_sculpted_wingback(B, cu - 0.94, cv, Z_L1, 90.0, 'DSAI_NavyFabric', 'IntFurn')
        add_sculpted_wingback(B, cu + 0.94, cv, Z_L1, -90.0, 'DSAI_NavyFabric', 'IntFurn')
    B.box('IntFurn', 'DSAI_WhiteShell', 28.0, 31.8, 8.8, 9.6, Z_L1 + 0.72, Z_L1 + 0.76)
    for lu in (28.3, 31.5):
        B.box('IntFurn', 'DSAI_CharcoalSteel', lu - 0.04, lu + 0.04, 8.92, 9.48, Z_L1, Z_L1 + 0.718)
    for du in (28.5, 29.5, 30.5, 31.3):
        add_ergonomic_chair(B, du, 9.95, Z_L1, 0.0, 'DSAI_GreenChair', 'IntFurn')

    # 6. SW WING LEVEL 1 — Entrance Vestibule (Center), Teaching Computer Lab (South) + Advising Offices & Seminar Room (North)
    # Corridor partition strictly aligned to solid brick piers (V=7.82 & V=15.6 & V=22.8 & V=30.58)
    B.box('IntWall', 'DSAI_WhiteWall', 0.40, 10.6, 15.35, 15.52, Z_L1, Z_CEIL_L1)   # South wall of SW vestibule
    B.box('IntWall', 'DSAI_WhiteWall', 0.40, 10.6, 22.90, 23.08, Z_L1, Z_CEIL_L1)   # North wall of SW vestibule
    # Furnished SW Entrance Vestibule (dark walk-off mat, oak welcome bench, wayfinding display)
    B.box('IntLobby', 'DSAI_SlateTile', 1.40, 4.40, 17.30, 21.10, Z_L1 + 0.002, Z_L1 + 0.014)
    B.box('IntFurn', 'DSAI_Oak', 5.20, 8.60, 22.18, 22.82, Z_L1 + 0.44, Z_L1 + 0.50)
    for blu in (5.55, 6.90, 8.25):
        B.box('IntFurn', 'DSAI_CharcoalSteel', blu - 0.04, blu + 0.04, 22.24, 22.76, Z_L1, Z_L1 + 0.44)
    B.box('IntFurn', 'DSAI_CharcoalSteel', 5.60, 8.20, 15.54, 15.62, Z_L1 + 1.05, Z_L1 + 2.35)
    B.box('IntFurn', 'DSAI_MonitorScreen', 5.75, 8.05, 15.62, 15.65, Z_L1 + 1.18, Z_L1 + 2.22)
    # Teaching Computer Lab (U = 0.6 .. 10.4, V = 0.6 .. 15.2): 3 rows of dual-monitor benches + whiteboard
    for rv in (3.6, 7.6, 11.6):
        add_blue_bench_cluster(B, 5.4, rv, Z_L1, n_seats=4, along='U')
    B.box('IntFurn', 'DSAI_Whiteboard', 10.45, 10.52, 4.0, 11.0, Z_L1 + 0.95, Z_L1 + 2.35)
    # Advising Suite & Seminar Room (U = 0.6 .. 10.6, V = 23.2 .. 37.8)
    for ov0, ov1 in [(23.2, 26.8), (26.8, 30.4), (30.4, 34.0), (34.0, 37.8)]:
        add_faculty_office(B, 0.42, 4.4, ov0, ov1, Z_L1, Z_CEIL_L1, glass_side='+U')
    add_conference_room_set(B, 8.0, 30.8, Z_L1, length=4.8, width=1.45, along='V')

    # 7. 1929 NE WING LEVEL 1 — Data Center (North, msktd_blog_03.jpg!) + Neighborhood 1A Classroom (South)
    B.box('IntWall', 'DSAI_WhiteWall', 40.0, 54.9, 33.4, 33.6, Z_L1, Z_CEIL_L1)     # Data Center separation wall
    # Data Center Server Racks (2 rows of 7 matte-black perforated server cabinets w/ silver rack rails & green UPS LEDs!)
    for row_u in (44.0, 49.5):
        for ri in range(7):
            rv = 35.4 + ri * 1.35
            B.box('IntFurn', 'DSAI_ServerBlack', row_u - 0.55, row_u + 0.55, rv - 0.60, rv + 0.60, Z_L1, Z_L1 + 2.25)
            # Horizontal silver server blade rack strips on front face (msktd_blog_03.jpg!)
            for rz in np.linspace(Z_L1 + 0.22, Z_L1 + 2.02, 10):
                B.box('IntFurn', 'DSAI_Stainless', row_u - 0.57, row_u - 0.54, rv - 0.48, rv + 0.48, rz, rz + 0.025)
                B.box('IntFurn', 'DSAI_Stainless', row_u + 0.54, row_u + 0.57, rv - 0.48, rv + 0.48, rz, rz + 0.025)
            B.box('IntFurn', 'DSAI_ServerLED', row_u - 0.58, row_u - 0.54, rv - 0.14, rv + 0.14, Z_L1 + 1.68, Z_L1 + 1.76)
            B.box('IntFurn', 'DSAI_ServerLED', row_u + 0.54, row_u + 0.58, rv - 0.14, rv + 0.14, Z_L1 + 1.68, Z_L1 + 1.76)
    # Grey NEMA electrical switchgear cabinets + vertical silver EMT conduits mounted STRICTLY ON SOLID WALL PIERS
    # (V = 34.4, 36.1, 37.8 -> leaves 0.90 m clear before exterior tripartite window at V=39.45..43.75! ZERO window blocking!)
    for sv in (34.45, 36.15, 37.85):
        B.box('IntFurn', 'DSAI_Concrete', 40.00, 40.48, sv - 0.64, sv + 0.64, Z_L1 + 0.18, Z_L1 + 2.34)
        # Detailed recessed door seam borders, dark ventilation louvers, rotary disconnect switch & status pilot LED (msktd_blog_03.jpg!)
        B.box('IntFurn', 'DSAI_CharcoalSteel', 40.48, 40.505, sv - 0.56, sv + 0.56, Z_L1 + 2.20, Z_L1 + 2.24)
        B.box('IntFurn', 'DSAI_CharcoalSteel', 40.48, 40.505, sv - 0.56, sv + 0.56, Z_L1 + 0.26, Z_L1 + 0.30)
        B.box('IntFurn', 'DSAI_CharcoalSteel', 40.48, 40.505, sv - 0.015, sv + 0.015, Z_L1 + 0.30, Z_L1 + 2.20)  # Center double-door seam
        for lz in (Z_L1 + 1.85, Z_L1 + 1.93, Z_L1 + 2.01):
            B.box('IntFurn', 'DSAI_CharcoalSteel', 40.48, 40.51, sv - 0.44, sv - 0.10, lz, lz + 0.03)
            B.box('IntFurn', 'DSAI_CharcoalSteel', 40.48, 40.51, sv + 0.10, sv + 0.44, lz, lz + 0.03)
        B.box('IntFurn', 'DSAI_CharcoalSteel', 40.48, 40.54, sv - 0.14, sv - 0.06, Z_L1 + 1.22, Z_L1 + 1.46)  # Rotary disconnect handle
        B.box('IntFurn', 'DSAI_ServerLED', 40.48, 40.52, sv + 0.16, sv + 0.22, Z_L1 + 1.56, Z_L1 + 1.62)      # Green pilot indicator
        B.box('IntFurn', 'DSAI_CharcoalSteel', 40.06, 40.44, sv - 0.56, sv + 0.56, Z_L1 + 2.345, Z_L1 + 2.52)  # Top conduit junction box
        for cv_off in (-0.34, 0.0, 0.34):
            B.cyl('IntFurn', 'DSAI_Stainless', 40.25, sv + cv_off, Z_L1 + 2.52, Z_CEIL_L1 - 0.08, 0.030, segs=8)
    # Additional electrical breaker panels on 100% solid interior South Data Center wall (V = 33.62)
    for su in (41.3, 42.9):
        B.box('IntFurn', 'DSAI_Concrete', su - 0.58, su + 0.58, 33.62, 34.04, Z_L1 + 0.25, Z_L1 + 2.30)
        B.box('IntFurn', 'DSAI_CharcoalSteel', su - 0.06, su + 0.06, 34.04, 34.09, Z_L1 + 1.24, Z_L1 + 1.46)
        for cu_off in (-0.28, 0.0, 0.28):
            B.cyl('IntFurn', 'DSAI_Stainless', su + cu_off, 33.83, Z_L1 + 2.30, Z_CEIL_L1 - 0.08, 0.028, segs=8)
    # Horizontal overhead conduit rack across Data Center ceiling (strictly north of switchgear!)
    for cz in (Z_CEIL_L1 - 0.28, Z_CEIL_L1 - 0.18):
        B.hcyl_u('IntFurn', 'DSAI_Stainless', 40.25, 49.5, 36.2, cz, 0.030, segs=8)
    # South 1929 Wing Classroom & Collaborative Neighborhood 1A + Study Booths (rich density per board_floorplan-10.png!)
    add_blue_bench_cluster(B, 44.8, 11.5, Z_L1, n_seats=4, along='V')
    add_blue_bench_cluster(B, 51.0, 11.5, Z_L1, n_seats=4, along='V')
    add_conference_room_set(B, 47.4, 19.5, Z_L1, length=4.2, width=1.4, along='U')
    for cu, cv in [(42.8, 30.2), (49.5, 30.2), (52.0, 25.8), (14.5, 6.2)]:
        add_round_cafe_set(B, cu, cv, Z_L1)

    # Level 1 Core (Restrooms & Elevators) + Strictly Enclosed Ceiling/Lights
    add_restroom_core(B, Z_L1, Z_CEIL_L1)
    add_exposed_ceiling_and_lights(B, 0.5, 10.6, 0.6, 37.8, Z_CEIL_L1, 4.8, 5.2)      # SW Wing L1
    add_exposed_ceiling_and_lights(B, 11.0, 26.0, 2.0, 15.2, Z_CEIL_L1, 4.8, 4.6)     # SE Lobby/Bay L1
    add_exposed_ceiling_and_lights(B, 26.4, 33.4, 8.2, 15.0, Z_CEIL_L1, 3.6, 3.6)     # Colloquium L1
    add_exposed_ceiling_and_lights(B, 11.0, 39.0, 15.8, 36.0, Z_CEIL_L1, 5.2, 5.0,
                                   skip_boxes=[(14.2, 24.8, 17.8, 28.2), (11.2, 16.4, 14.6, 18.0)])    # Main Core L1 (open atrium!)
    add_exposed_ceiling_and_lights(B, 40.0, 54.8, 5.4, 46.0, Z_CEIL_L1, 5.0, 5.4,
                                   skip_boxes=[(41.8, 47.0, 23.0, 28.6)])     # 1929 Wing L1 (open East Stair!)

    # =========================================================================
    # LEVEL 2 (Z = 5.15 .. 8.88) — Atrium Mezzanine, Green Roof Patio Lounge,
    # Communicating Stair (L2->L3), Research Neighborhoods 21-24
    # =========================================================================
    # Level 2 Floor Slabs: BRIGHT PAINTED-WHITE CEILING DECK underneath + tight Carpet top (3mm floor seam, 9mm deck offset -> ZERO cracks & ZERO coplanar overlap!)
    def add_l2_slab(u0, u1, v0, v1):
        B.box('IntCeilDeck', 'DSAI_CeilingWhite', u0 + 0.009, u1 - 0.009, v0 + 0.009, v1 - 0.009, Z_CEIL_L1, Z_CEIL_L1 + 0.08)
        B.box('IntFloorL2', 'DSAI_Carpet', u0 + 0.002, u1 - 0.002, v0 + 0.002, v1 - 0.002, Z_CEIL_L1 + 0.092, Z_L2)

    add_l2_slab(0.38, 11.0, 0.38, 38.04)
    add_l2_slab(11.0, 18.23, 1.90, 14.80)
    add_l2_slab(11.0, 14.50, 17.80, 37.12)
    add_l2_slab(14.50, 24.50, 28.00, 37.12)
    add_l2_slab(16.20, 39.47, 15.60, 18.00)
    add_l2_slab(24.50, 31.60, 18.00, 36.30)
    add_l2_slab(31.60, 39.47, 18.00, 22.40)
    add_l2_slab(34.80, 39.47, 22.40, 36.30)
    add_l2_slab(31.60, 34.80, 28.00, 36.30)
    # 1929 Wing Level 2 Slabs (leaving open well at U=42.0..46.8, V=23.2..28.4)
    add_l2_slab(39.85, 54.95, 5.22, 23.20)
    add_l2_slab(39.85, 54.95, 28.40, 46.20)
    add_l2_slab(39.85, 42.00, 23.20, 28.40)
    add_l2_slab(46.80, 54.95, 23.20, 28.40)
    # Also paint bright white L1 ceiling deck under the Green Roof Terrace (U=18.61..33.85, V=7.65..15.24)!
    B.box('IntCeilDeck', 'DSAI_CeilingWhite', 18.65, 33.45, 8.05, 15.20, Z_CEIL_L1 - 0.01, Z_CEIL_L1 + 0.04)

    # 1. CENTRAL ATRIUM MEZZANINE GUARDRAIL & DARK CHARCOAL SLAB FASCIA (purdue_dsai_study_area_6993.jpg!)
    # Fascia rim around void U=14.5..24.5, V=18.0..28.0 (open at upper stair arrival U=14.5..15.0, V=24.8..27.3)
    B.box('IntAtrium', 'DSAI_CharcoalSteel', 14.35, 24.65, 17.85, 18.08, Z_L2 - 0.35, Z_L2 + 0.04)
    B.box('IntAtrium', 'DSAI_CharcoalSteel', 14.35, 24.65, 27.92, 28.15, Z_L2 - 0.35, Z_L2 + 0.04)
    B.box('IntAtrium', 'DSAI_CharcoalSteel', 14.35, 14.58, 17.85, 24.85, Z_L2 - 0.35, Z_L2 + 0.04)
    B.box('IntAtrium', 'DSAI_CharcoalSteel', 24.42, 24.65, 17.85, 28.15, Z_L2 - 0.35, Z_L2 + 0.04)
    # Frameless glass balustrade + stainless top rail
    B.box('IntAtrium', 'DSAI_IntGlass', 14.48, 24.52, 17.94, 17.98, Z_L2 + 0.02, Z_L2 + 1.08)
    B.box('IntAtrium', 'DSAI_Stainless', 14.45, 24.55, 17.92, 18.00, Z_L2 + 1.07, Z_L2 + 1.12)
    B.box('IntAtrium', 'DSAI_IntGlass', 14.48, 24.52, 28.00, 28.04, Z_L2 + 0.02, Z_L2 + 1.08)
    B.box('IntAtrium', 'DSAI_Stainless', 14.45, 24.55, 27.98, 28.06, Z_L2 + 1.07, Z_L2 + 1.12)
    B.box('IntAtrium', 'DSAI_IntGlass', 14.44, 14.48, 17.95, 24.85, Z_L2 + 0.02, Z_L2 + 1.08)
    B.box('IntAtrium', 'DSAI_Stainless', 14.42, 14.50, 17.95, 24.85, Z_L2 + 1.07, Z_L2 + 1.12)
    B.box('IntAtrium', 'DSAI_IntGlass', 24.50, 24.54, 17.95, 28.02, Z_L2 + 0.02, Z_L2 + 1.08)
    B.box('IntAtrium', 'DSAI_Stainless', 24.48, 24.56, 17.95, 28.02, Z_L2 + 1.07, Z_L2 + 1.12)

    # 2. KEVIN & SUZANNE KAHN GREEN ROOF PATIO LOUNGE (U = 19.0 .. 31.0, V = 15.6 .. 21.8, msktd_blog_11.jpg!)
    for cu, cv in [(21.2, 16.8), (24.0, 16.8), (28.2, 17.0), (26.5, 20.0)]:
        add_round_cafe_set(B, cu, cv, Z_L2)
    # Crisp 3D brushed-aluminum wall lettering mounted directly on white drywall (100% centered on solid wall U=26.8..28.6!)
    B.add_3d_text('DSAI_GreenRoof_WallSign', 'Kevin and Suzanne Kahn\nSustainable Green Roof\nand Patio',
                  27.72, 15.635, Z_L2 + 2.15, '+V', 0.115, 0.012, 'DSAI_Stainless')
    # True Cylindrical Exposed White Spiral HVAC Duct running across L2 Green Roof Lounge ceiling (msktd_blog_11.jpg!)
    B.hcyl_u('IntCeil', 'DSAI_CeilingWhite', 18.8, 33.4, 16.35, Z_CEIL_L2 - 0.42, 0.25, segs=20)
    for hu in (20.5, 23.5, 26.5, 29.5, 32.2):
        B.box('IntCeil', 'DSAI_Stainless', hu - 0.02, hu + 0.02, 16.08, 16.62, Z_CEIL_L2 - 0.68, Z_CEIL_L2 - 0.02)
    B.box('IntFurn', 'DSAI_RoyalBlue', 29.8, 31.4, 15.8, 16.5, Z_L2, Z_L2 + 0.96)
    B.box('IntFurn', 'DSAI_Marble', 29.75, 31.45, 15.75, 16.55, Z_L2 + 0.962, Z_L2 + 1.02)

    # 3. COMMUNICATING OAK & GLASS STAIR (L2 -> L3, U = 25.4 .. 30.8, V = 18.4 .. 20.4)
    # Smooth sloped oak soffit, smooth sloped crystal-clear glass balustrade on open south edge (ZERO blocked glazing!)
    for st in range(18):
        t0, t1 = st / 18.0, (st + 1) / 18.0
        B.box('IntStair', 'DSAI_Oak', 25.4 + t0 * 5.2, 25.4 + t1 * 5.2, 18.44, 20.42,
              Z_L2 + t0 * (Z_L3 - Z_L2) - 0.16, Z_L2 + t1 * (Z_L3 - Z_L2))
    # Smooth sloped warm oak soffit + sloped charcoal stringer + sloped glass balustrade + stainless handrails!
    B.sloped_u('IntStair', 'DSAI_Oak', 25.4, 30.6, 18.42, 20.44,
               Z_L2 - 0.26, Z_L2 - 0.14, Z_L3 - 0.26, Z_L3 - 0.14)
    B.sloped_u('IntStair', 'DSAI_CharcoalSteel', 25.4, 30.6, 18.34, 18.42,
               Z_L2 - 0.24, Z_L2 + 0.06, Z_L3 - 0.24, Z_L3 + 0.06)
    B.sloped_u('IntStair', 'DSAI_IntGlass', 25.4, 30.6, 18.37, 18.40,
               Z_L2 + 0.06, Z_L2 + 1.06, Z_L3 + 0.06, Z_L3 + 1.06)
    B.sloped_u('IntStair', 'DSAI_Stainless', 25.4, 30.6, 18.35, 18.42,
               Z_L2 + 1.06, Z_L2 + 1.11, Z_L3 + 1.06, Z_L3 + 1.11)
    # Wall-mounted stainless handrail along north neural-network wall (no blocked north glass pane!)
    B.sloped_u('IntStair', 'DSAI_Stainless', 25.4, 30.6, 20.44, 20.50,
               Z_L2 + 0.90, Z_L2 + 0.95, Z_L3 + 0.90, Z_L3 + 0.95)
    B.box('IntStair', 'DSAI_NeuralWall', 25.2, 30.8, 20.55, 20.66, Z_L2, Z_CEIL_L3, front_uv='-V')

    # 4. RESEARCH NEIGHBORHOODS 21, 22, 23, 24 (msktd_partII_image13.jpg & board_floorplan-11.png!)
    # SW Wing Neighborhood 21 & 22: Perimeter glass-fronted faculty offices + royal-blue benching clusters!
    for ov0, ov1 in [(1.0, 4.6), (4.6, 8.2), (8.2, 11.8), (11.8, 15.4), (23.2, 26.8), (26.8, 30.4), (30.4, 34.0), (34.0, 37.6)]:
        add_faculty_office(B, 0.42, 4.3, ov0, ov1, Z_L2, Z_CEIL_L2, glass_side='+U')
    add_blue_bench_cluster(B, 8.0, 8.0, Z_L2, n_seats=4, along='V')
    add_blue_bench_cluster(B, 8.0, 29.8, Z_L2, n_seats=4, along='V')
    # NW Wing Research Neighborhood (U = 11.5 .. 31.0, V = 28.5 .. 36.8): NW perimeter offices + central blue benching
    for ou0, ou1 in [(11.8, 15.4), (15.4, 19.0), (19.0, 22.6), (22.6, 26.2)]:
        add_faculty_office(B, ou0, ou1, 33.2, 37.1, Z_L2, Z_CEIL_L2, glass_side='-V')
    add_blue_bench_cluster(B, 19.5, 30.6, Z_L2, n_seats=4, along='U')
    # 2-Story SE Bay Conference/Study Suite (U = 11.5 .. 17.8, V = 2.2 .. 14.0)
    add_conference_room_set(B, 14.6, 7.6, Z_L2, length=4.6, width=1.4, along='V')
    # 1929 NE Wing Research Neighborhoods 23 & 24 (U = 40.2 .. 54.8, V = 5.5 .. 45.8)
    for ov0, ov1 in [(6.0, 9.8), (9.8, 13.6), (13.6, 17.4), (17.4, 21.2), (30.4, 34.2), (34.2, 38.0), (38.0, 41.8)]:
        add_faculty_office(B, 50.8, 54.9, ov0, ov1, Z_L2, Z_CEIL_L2, glass_side='-U')
    add_blue_bench_cluster(B, 44.6, 13.5, Z_L2, n_seats=4, along='V')
    add_blue_bench_cluster(B, 44.6, 37.5, Z_L2, n_seats=4, along='V')
    # Dark charcoal locker & utility core wall (msktd_partII_image13.jpg)
    B.box('IntCore', 'DSAI_CharcoalSteel', 28.5, 31.5, 32.0, 32.5, Z_L2, Z_CEIL_L2)

    add_restroom_core(B, Z_L2, Z_CEIL_L2)
    add_exposed_ceiling_and_lights(B, 0.5, 10.6, 0.6, 37.8, Z_CEIL_L2, 4.8, 5.2)      # SW Wing L2
    add_exposed_ceiling_and_lights(B, 11.0, 18.2, 2.0, 14.8, Z_CEIL_L2, 3.8, 4.6)     # 2-Story SE Bay L2
    add_exposed_ceiling_and_lights(B, 11.0, 39.0, 15.8, 36.0, Z_CEIL_L2, 5.2, 5.0,
                                   skip_boxes=[(25.0, 31.0, 18.0, 20.8), (11.2, 16.4, 14.6, 18.0)])    # Main Core L2 (open comm stair!)
    add_exposed_ceiling_and_lights(B, 40.0, 54.8, 5.4, 23.0, Z_CEIL_L2, 5.0, 5.2)     # 1929 South L2
    add_exposed_ceiling_and_lights(B, 40.0, 54.8, 28.6, 46.0, Z_CEIL_L2, 5.0, 5.2)    # 1929 North L2

    # =========================================================================
    # LEVEL 3 (Z = 9.10 .. 12.40) — Work Cafe (3020), Communicating Stair Landing,
    # East Historic Skylight Stairwell (3502) & Marble Counter, Research Neighborhoods 31-34
    # =========================================================================
    # Level 3 Floor Slabs: BRIGHT PAINTED-WHITE CEILING DECK underneath + tight Carpet top (3mm floor seam, 9mm deck offset -> ZERO cracks & ZERO coplanar overlap!)
    def add_l3_slab(u0, u1, v0, v1):
        B.box('IntCeilDeck', 'DSAI_CeilingWhite', u0 + 0.009, u1 - 0.009, v0 + 0.009, v1 - 0.009, Z_CEIL_L2, Z_CEIL_L2 + 0.08)
        B.box('IntFloorL3', 'DSAI_Carpet', u0 + 0.002, u1 - 0.002, v0 + 0.002, v1 - 0.002, Z_CEIL_L2 + 0.092, Z_L3)

    add_l3_slab(0.38, 11.0, 0.38, 38.04)
    add_l3_slab(11.0, 25.2, 15.60, 37.12)
    add_l3_slab(25.2, 31.6, 15.60, 18.20)
    add_l3_slab(25.2, 31.6, 20.60, 36.30)
    add_l3_slab(30.8, 39.47, 15.60, 22.40)
    add_l3_slab(34.8, 39.47, 22.40, 36.30)
    add_l3_slab(31.6, 34.8, 28.00, 36.30)
    # 1929 Wing Level 3 Slabs (with open well for East Historic Skylight Stairwell!)
    add_l3_slab(39.85, 54.95, 5.22, 23.20)
    add_l3_slab(39.85, 54.95, 28.40, 46.20)
    add_l3_slab(39.85, 42.00, 23.20, 28.40)
    add_l3_slab(46.80, 54.95, 23.20, 28.40)
    # Bright painted-white ceiling deck over 2-story SE bay L2 (U=11.0..18.2, V=1.9..14.8)!
    B.box('IntCeilDeck', 'DSAI_CeilingWhite', 11.0, 18.2, 1.90, 14.80, Z_CEIL_L2, Z_CEIL_L2 + 0.08)

    # 1. WORK CAFE (3020 Work Cafe — U = 17.5 .. 26.5, V = 16.0 .. 25.0, msktd_partII_image12.jpg!)
    # Royal-blue & white kitchen counter island + warm oak upper & lower cabinetry!
    B.box('IntCafe', 'DSAI_WhiteWall', 17.6, 24.4, 24.8, 25.0, Z_L3, Z_CEIL_L3)         # Back kitchen wall
    B.box('IntCafe', 'DSAI_Oak', 18.0, 24.0, 24.2, 24.8, Z_L3, Z_L3 + 0.90)             # Oak base cabinets
    B.box('IntCafe', 'DSAI_Marble', 17.95, 24.05, 24.15, 24.82, Z_L3 + 0.90, Z_L3 + 0.96)
    B.box('IntCafe', 'DSAI_Oak', 18.0, 24.0, 24.35, 24.8, Z_L3 + 1.55, Z_L3 + 2.42)     # Oak upper cabinets
    # Royal-blue & white island counter
    B.box('IntCafe', 'DSAI_RoyalBlue', 18.4, 23.6, 21.8, 22.55, Z_L3, Z_L3 + 0.98)
    B.box('IntCafe', 'DSAI_WhiteShell', 18.3, 23.7, 21.72, 22.65, Z_L3 + 0.98, Z_L3 + 1.06)
    B.box('IntCafe', 'DSAI_WhiteShell', 18.3, 18.45, 21.72, 22.65, Z_L3, Z_L3 + 1.06)
    B.box('IntCafe', 'DSAI_WhiteShell', 23.55, 23.7, 21.72, 22.65, Z_L3, Z_L3 + 1.06)
    # Cafe round oak tables & white chairs
    for cu, cv in [(19.5, 19.8), (22.6, 19.6), (20.8, 17.4), (24.0, 17.4)]:
        add_round_cafe_set(B, cu, cv, Z_L3)
    # Communicating Stair opening frameless glass guardrail on L3
    B.box('IntStair', 'DSAI_IntGlass', 25.2, 30.8, 18.22, 18.26, Z_L3, Z_L3 + 1.08)
    B.box('IntStair', 'DSAI_Stainless', 25.2, 30.8, 18.20, 18.28, Z_L3 + 1.07, Z_L3 + 1.12)
    B.box('IntStair', 'DSAI_IntGlass', 25.20, 25.24, 18.22, 20.60, Z_L3, Z_L3 + 1.08)
    B.box('IntStair', 'DSAI_Stainless', 25.18, 25.26, 18.22, 20.60, Z_L3 + 1.07, Z_L3 + 1.12)

    # 2. EAST HISTORIC STAIR COLLABORATIVE COUNTER (3502 — ZERO marble z-fighting: legs stop cleanly under top slab!)
    B.box('IntFurn', 'DSAI_Marble', 39.2, 41.4, 25.0, 25.85, Z_L3 + 1.02, Z_L3 + 1.10)
    B.box('IntFurn', 'DSAI_Marble', 39.2, 39.32, 25.0, 25.85, Z_L3, Z_L3 + 1.015)
    B.box('IntFurn', 'DSAI_Marble', 41.28, 41.4, 25.0, 25.85, Z_L3, Z_L3 + 1.015)
    for su in (39.65, 40.30, 40.95):
        B.box('IntFurn', 'DSAI_WhiteShell', su - 0.19, su + 0.19, 24.44, 24.80, Z_L3 + 0.72, Z_L3 + 0.76)
        B.box('IntFurn', 'DSAI_WhiteShell', su - 0.18, su + 0.18, 24.41, 24.45, Z_L3 + 0.762, Z_L3 + 1.10)
        for dx in (-0.15, 0.15):
            for dy in (24.47, 24.77):
                B.box('IntFurn', 'DSAI_Oak', su + dx - 0.018, su + dx + 0.018, dy - 0.018, dy + 0.018, Z_L3, Z_L3 + 0.718)
    B.box('IntCore', 'DSAI_CharcoalSteel', 38.8, 41.4, 28.1, 28.5, Z_L3, Z_L3 + 2.45)     # Dark locker bank
    B.box('IntFurn', 'DSAI_Whiteboard', 38.8, 41.4, 23.05, 23.12, Z_L3 + 0.90, Z_L3 + 2.35)
    B.box('IntCeil', 'DSAI_Oak', 38.6, 41.9, 23.2, 28.4, Z_CEIL_L3 - 0.18, Z_CEIL_L3 - 0.08)

    # 3. LEVEL 3 RESEARCH NEIGHBORHOODS 31, 32, 33, 34 & CONFERENCE ROOMS
    for ov0, ov1 in [(1.0, 4.6), (4.6, 8.2), (8.2, 11.8), (11.8, 15.4), (23.2, 26.8), (26.8, 30.4), (30.4, 34.0), (34.0, 37.6)]:
        add_faculty_office(B, 0.42, 4.3, ov0, ov1, Z_L3, Z_CEIL_L3, glass_side='+U')
    add_blue_bench_cluster(B, 8.0, 8.0, Z_L3, n_seats=4, along='V')
    add_blue_bench_cluster(B, 8.0, 29.8, Z_L3, n_seats=4, along='V')
    for ou0, ou1 in [(11.8, 15.4), (15.4, 19.0), (19.0, 22.6), (22.6, 26.2)]:
        add_faculty_office(B, ou0, ou1, 33.2, 37.1, Z_L3, Z_CEIL_L3, glass_side='-V')
    add_blue_bench_cluster(B, 19.5, 30.0, Z_L3, n_seats=4, along='U')
    # 1929 Wing Level 3 Research Neighborhoods + Grand Tripartite-Window Corner Conference Rooms!
    for ov0, ov1 in [(11.2, 14.8), (14.8, 18.4), (18.4, 22.0), (29.8, 33.4), (33.4, 37.0)]:
        add_faculty_office(B, 50.8, 54.9, ov0, ov1, Z_L3, Z_CEIL_L3, glass_side='-U')
    add_blue_bench_cluster(B, 44.8, 16.5, Z_L3, n_seats=3, along='V')
    add_blue_bench_cluster(B, 44.8, 33.5, Z_L3, n_seats=3, along='V')
    # Corner Tripartite-Window Conference Rooms (NW end V=41.5 & SE end V=8.5 of 1929 wing)
    add_conference_room_set(B, 47.4, 41.8, Z_L3, length=5.2, width=1.5, along='U')
    add_conference_room_set(B, 47.4, 8.2, Z_L3, length=5.2, width=1.5, along='U')

    add_restroom_core(B, Z_L3, Z_CEIL_L3)
    add_exposed_ceiling_and_lights(B, 0.5, 10.6, 0.6, 37.8, Z_CEIL_L3, 4.8, 5.2)      # SW Wing L3
    add_exposed_ceiling_and_lights(B, 11.0, 39.0, 15.8, 36.0, Z_CEIL_L3, 5.2, 5.0)    # Main Core L3
    add_exposed_ceiling_and_lights(B, 40.0, 54.8, 5.4, 23.0, Z_CEIL_L3, 5.0, 5.2)     # 1929 South L3
    add_exposed_ceiling_and_lights(B, 40.0, 54.8, 28.6, 46.0, Z_CEIL_L3, 5.0, 5.2)    # 1929 North L3

    # Full-height continuous vertical staircases (L1 -> L2 -> L3)
    add_historic_east_stairwell(B)
    add_west_exit_stair(B)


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

    # Embed native warm-white architectural ceiling area lights inside Asset_<id> so native renders are naturally bright!
    native_lights = [
        # Level 1 Lobby, Atrium, Colloquium, SW Labs & Data Center
        ('DSAI_Light_L1_Lobby', (20.0, 13.5, 4.18), 320, 4.5),
        ('DSAI_Light_L1_Atrium', (19.5, 22.8, 8.18), 420, 5.5),
        ('DSAI_Light_L1_SW', (6.0, 10.0, 4.18), 260, 4.0),
        ('DSAI_Light_L1_NW', (16.0, 31.5, 4.18), 260, 4.0),
        ('DSAI_Light_L1_Colloq', (29.8, 11.8, 4.18), 260, 3.8),
        ('DSAI_Light_L1_DataCtr', (46.8, 39.5, 4.18), 320, 4.5),
        ('DSAI_Light_L1_NE', (47.4, 15.5, 4.18), 280, 4.5),
        # Level 2 Green Roof Lounge & Research Neighborhoods
        ('DSAI_Light_L2_GRLounge', (24.5, 17.5, 8.15), 280, 4.2),
        ('DSAI_Light_L2_SW', (7.8, 29.0, 8.15), 280, 4.2),
        ('DSAI_Light_L2_NW', (19.5, 31.0, 8.15), 280, 4.2),
        ('DSAI_Light_L2_NE', (45.5, 16.0, 8.15), 260, 4.2),
        # Level 3 Work Cafe, East Stairwell Skylight (bright open daylight shaft + well illumination!) & Neighborhoods
        ('DSAI_Light_L3_WorkCafe', (21.5, 20.5, 11.68), 300, 4.5),
        ('DSAI_Light_L3_EastStair', (44.4, 25.8, 14.55), 680, 2.2),
        ('DSAI_Light_L3_EastStairWell', (44.4, 25.8, 11.75), 320, 2.4),
        ('DSAI_Light_L3_EastLounge', (40.4, 25.5, 11.68), 260, 3.0),
        ('DSAI_Light_L3_SW', (7.8, 29.0, 11.68), 260, 4.2),
        ('DSAI_Light_L3_NE', (47.4, 41.0, 11.68), 260, 4.2),
    ]
    for lname, (lu, lv, lz), pwr, sz in native_lights:
        ld = bpy.data.lights.new(lname, 'AREA')
        ld.energy = pwr
        ld.size = sz
        ld.color = (0.94, 0.98, 1.0) if lname == 'DSAI_Light_L3_EastStair' else (1.0, 0.98, 0.94)
        lo = bpy.data.objects.new(lname, ld)
        coll.objects.link(lo)
        lo.location = uvz_to_world(lu, lv, lz)
        lo.rotation_euler = (0.0, 0.0, ANG_U)
        # Hide area light planes from direct camera & glossy glass reflections (zero floating white ceiling boxes!)
        lo.visible_camera = False
        lo.visible_glossy = False

    # Metadata & provenance properties on exported collection
    coll['building_id'] = ASSET_ID
    coll['building_name'] = 'Hall of Data Science and AI (DSAI)'
    coll['source_fid'] = 196
    coll['pass'] = 'second_pass_r03_exterior_and_interior'
    coll['coordinate_frame'] = 'campus world meters; X east, Y north, Z up (Z>=0.0 grade)'

    # Ensure zero leaked objects outside Asset_<id>
    for ob in list(bpy.data.objects):
        if coll not in ob.users_collection:
            bpy.data.objects.remove(ob, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')

    # Save directly to the canonical modular asset path using relative repo path
    out_path = os.path.abspath(os.path.join('modular', 'buildings', ASSET_ID + '.blend'))
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print(f'Built {ASSET_ID}: {len(objs)} mesh objects saved to {out_path}')


if __name__ == '__main__':
    main()
