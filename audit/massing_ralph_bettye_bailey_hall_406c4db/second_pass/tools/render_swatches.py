"""Colour calibration swatches under the official sp_render lighting. Never saves a .blend.

usage (driver step, or run_blender ... --python render_swatches.py -- <spec.json> <out_dir> [--dry]):
  spec = {"res": 1200, "samples": 16,
          "panels": [{"name": "grey18_s0", "kind": "plain", "rgb": [0.18, 0.18, 0.18], "rough": 0.85, "spec": 0.0},
                     {"name": "red_r02", "kind": "brick", "rgb": [...], "mortar": [...], "var": 0.14,
                      "brick_w": 0.2032, "course": 0.0677, "rough": 0.85, "spec": 0.5}, ...]}
The scene is rebuilt from an empty factory scene (in memory only), with the lighting copied from
scripts/second_pass/sp_render.py setup_scene()/add_ground(): uniform world (0.62, 0.72, 0.85) x 0.6,
sun 2.6 at rotation (50, 0, 35) deg with 2 deg angle, ground plane (0.32, 0.33, 0.30), Standard view,
exposure -0.4, Cycles CPU, OIDN, 4 bounces.
Two rows of free-standing 1.6 x 1.6 m panels (0.05 m thick, bottom 0.30 m above the ground):
  row 'north': faces +Y, so it is in shade like the north and west walls in the official views;
  row 'south': faces -Y and gets direct sun (sun direction cosine 0.627).
Each row is rendered head-on with an orthographic camera. Brick panels use sp_kit.mat_brick with the
UV convention of the builders (u = metres along the panel, v = metres up); 'spec' sets the Principled
'Specular IOR Level' input (Blender default 0.5).
Outputs: <out>/swatch_north.png, <out>/swatch_south.png, <out>/swatches.json (per panel: material
parameters and the inner pixel box of the panel in each image). Measure the PNGs afterwards with
tools/swatch_measure.py (CPython + PIL), the same inverse-sRGB maths as tools/colour_compare.py.
--dry builds the scene and writes swatches.json without rendering (for an express-lane probe).
"""
import bpy
import bmesh
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'scripts', 'second_pass'))
import sp_kit as K  # noqa: E402

PANEL = 1.6
GAP = 0.6
Z0 = 0.30
THICK = 0.05
ROW_Y = {'north': 25.0, 'south': -25.0}
NORMAL_Y = {'north': 1.0, 'south': -1.0}


def make_material(p):
    if p['kind'] == 'brick':
        m = K.mat_brick('SW_' + p['name'], tuple(p['rgb']), tuple(p['mortar']), p.get('var', 0.14),
                        p.get('brick_w', 0.2032), p.get('course', 0.0677), p.get('rough', 0.85))
    elif p['kind'] == 'glass':
        m = K.mat_glass('SW_' + p['name'], tuple(p['rgb']), p.get('rough', 0.05))
    elif p['kind'] == 'plain':
        m = K.mat_plain('SW_' + p['name'], tuple(p['rgb']), p.get('rough', 0.6), p.get('metal', 0.0))
    else:
        raise ValueError('unknown panel kind %r' % p['kind'])
    if 'spec' in p:
        m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = float(p['spec'])
    return m


def panel_mesh(name, x0, row, mat):
    """Box x0..x0+PANEL, z Z0..Z0+PANEL; front face normal along NORMAL_Y[row]; UV u along x, v = z."""
    ny = NORMAL_Y[row]
    yf = ROW_Y[row]                      # front face plane
    yb = yf - ny * THICK                 # back face plane
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    x1, z1 = x0 + PANEL, Z0 + PANEL
    v = {}
    for xi, xx in enumerate((x0, x1)):
        for yi, yy in enumerate((yf, yb)):
            for zi, zz in enumerate((Z0, z1)):
                v[xi, yi, zi] = bm.verts.new((xx, yy, zz))
    # face windings are arbitrary here: recalc_face_normals below points every normal outwards
    front = [v[0, 0, 0], v[1, 0, 0], v[1, 0, 1], v[0, 0, 1]]
    back = [v[0, 1, 0], v[1, 1, 0], v[1, 1, 1], v[0, 1, 1]]
    faces = [front, back,
             [v[0, 0, 0], v[0, 1, 0], v[0, 1, 1], v[0, 0, 1]],
             [v[1, 0, 0], v[1, 1, 0], v[1, 1, 1], v[1, 0, 1]],
             [v[0, 0, 1], v[0, 1, 1], v[1, 1, 1], v[1, 0, 1]],
             [v[0, 0, 0], v[1, 0, 0], v[1, 1, 0], v[0, 1, 0]]]
    for f in faces:
        bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        for lp in f.loops:
            co = lp.vert.co
            lp[uv].uv = (co.x - x0, co.z)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    # sanity: the front face normal must point along ny
    fn = max(me.polygons, key=lambda pg: pg.normal.y * ny)
    if fn.normal.y * ny < 0.99:
        raise RuntimeError('panel %s front normal wrong: %s' % (name, tuple(fn.normal)))
    return ob


def setup_lighting(sc, res_x, res_y, samples):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = -0.4
    w = bpy.data.worlds.new('SW_World')
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1)
    bg.inputs[1].default_value = 0.6
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    sun_d = bpy.data.lights.new('SW_Sun', 'SUN')
    sun_d.energy = 2.6
    sun_d.angle = math.radians(2)
    sun = bpy.data.objects.new('SW_Sun', sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    gm = bpy.data.meshes.new('SW_Ground')
    s = 200.0
    gm.from_pydata([(-s, -s, -0.02), (s, -s, -0.02), (s, s, -0.02), (-s, s, -0.02)], [], [(0, 1, 2, 3)])
    gmat = bpy.data.materials.new('SW_GroundMat')
    gmat.use_nodes = True
    gmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.33, 0.3, 1)
    gm.materials.append(gmat)
    g = bpy.data.objects.new('SW_Ground', gm)
    sc.collection.objects.link(g)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    dry = '--dry' in argv
    argv = [a for a in argv if a != '--dry']
    spec = json.load(open(argv[0], encoding='utf-8'))
    out_dir = os.path.abspath(argv[1])
    if not os.path.isabs(argv[1]):
        raise SystemExit('out_dir must be absolute: %s' % argv[1])
    os.makedirs(out_dir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    panels = spec['panels']
    n = len(panels)
    width = n * PANEL + (n - 1) * GAP
    res_x = int(spec.get('res', 1200))
    margin = 1.0
    ortho = width + 2 * margin
    res_y = int(round(res_x * (PANEL + 2 * 0.5) / ortho))
    setup_lighting(sc, res_x, res_y, int(spec.get('samples', 16)))
    x_start = -width / 2
    zc = Z0 + PANEL / 2
    px_per_m = res_x / ortho
    record = {'res': [res_x, res_y], 'ortho_scale': ortho, 'px_per_m': px_per_m, 'panels': [],
              'lighting': 'copied from sp_render.py setup_scene/add_ground', 'blender': bpy.app.version_string}
    for i, p in enumerate(panels):
        mat = make_material(p)
        x0 = x_start + i * (PANEL + GAP)
        boxes = {}
        for row in ('north', 'south'):
            panel_mesh('SW_%s_%s' % (row, p['name']), x0, row, mat)
            # camera looks along -ny; image x grows with world x for the south row (camera at -y looking +y)
            # and against world x for the north row (camera at +y looking -y)
            inner0, inner1 = x0 + 0.2 * PANEL, x0 + 0.8 * PANEL
            if row == 'north':
                xa, xb = -inner1, -inner0
            else:
                xa, xb = inner0, inner1
            px0 = int(round(res_x / 2 + xa * px_per_m))
            px1 = int(round(res_x / 2 + xb * px_per_m))
            za, zb = Z0 + 0.8 * PANEL, Z0 + 0.2 * PANEL
            py0 = int(round(res_y / 2 - (za - zc) * px_per_m))
            py1 = int(round(res_y / 2 - (zb - zc) * px_per_m))
            boxes[row] = [px0, py0, px1, py1]
        record['panels'].append(dict(p, boxes=boxes))
    cams = {}
    for row in ('north', 'south'):
        cd = bpy.data.cameras.new('SW_Cam_' + row)
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
        cd.clip_end = 500
        c = bpy.data.objects.new('SW_Cam_' + row, cd)
        sc.collection.objects.link(c)
        ny = NORMAL_Y[row]
        c.location = (0.0, ROW_Y[row] + ny * 30.0, zc)
        # camera looks along -ny: rotation x = 90 deg, z = 180 deg for the north row (looking -y), 0 for south
        c.rotation_euler = (math.radians(90), 0.0, math.radians(180) if ny > 0 else 0.0)
        cams[row] = c
    record['dry'] = dry
    json.dump(record, open(os.path.join(out_dir, 'swatches.json'), 'w'), indent=1)
    print('SWATCH_SCENE objects=%d panels=%d res=%dx%d ortho=%.2f' % (len(sc.objects), n, res_x, res_y, ortho))
    if dry:
        # check the camera direction vectors (after a view-layer update, so matrix_world is current) and that
        # every panel's inner box lies inside the image
        bpy.context.view_layer.update()
        for row, c in cams.items():
            d = c.matrix_world.to_3x3() @ __import__('mathutils').Vector((0, 0, -1))
            print('SWATCH_CAM %s dir=(%.3f, %.3f, %.3f)' % (row, d.x, d.y, d.z))
        for p in record['panels']:
            for row, b in p['boxes'].items():
                ok = 0 <= b[0] < b[2] <= res_x and 0 <= b[1] < b[3] <= res_y
                if not ok:
                    raise RuntimeError('box outside image: %s %s %s' % (p['name'], row, b))
        print('SWATCH_DRY_OK')
        return
    for row, c in cams.items():
        sc.camera = c
        sc.render.filepath = os.path.join(out_dir, 'swatch_%s.png' % row)
        bpy.ops.render.render(write_still=True)
        print('SWATCH_RENDERED', sc.render.filepath, flush=True)


main()
