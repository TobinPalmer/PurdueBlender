"""Express probe (read-only, no file is opened or saved): does Blender's camera lens shift have the same sign as
the projection used by overlay_preview.py / the research camera fits (u = k*x/d + shift_x, v = k*y/d + shift_y)?

For each fitted camera in research viewpoint_log.json it builds the camera in an empty factory scene, projects a few
world points with bpy_extras.object_utils.world_to_camera_view (Blender's own frame, shift included) and prints
the pixel positions next to the overlay formula with +shift and with -shift.

  run_blender.py --building agricultural_administration_building -- --python <abs>/probe_shift_sign.py [-- out.json]
"""
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
VIEWLOG = os.path.join(REPO, 'research', 'second_pass', 'buildings', 'agricultural_administration_building',
                       'viewpoint_log.json')
PTS = {'portal_axis_landing': (-1.98, 16.0, 1.67), 'pediment_apex': (-1.98, 15.2, 16.9),
       'ne_corner_eave': (29.26, 14.73, 14.66), 'east_portal_head': (28.75, 4.37, 4.22),
       'west_corner_eave': (-33.67, 16.57, 14.66)}


def overlay_px(p, f, sign):
    W, H = f['image_size']
    S = max(W, H)
    R = Euler([math.radians(a) for a in f['rotation_euler_xyz_deg']], 'XYZ').to_matrix()
    pc = R.transposed() @ (Vector(p) - Vector(f['location_xyz_m']))
    d = -pc.z
    k = f['focal_length_mm'] / f.get('sensor_width_mm', 36.0)
    u = k * pc.x / d + sign * f['shift_x']
    v = k * pc.y / d + sign * f['shift_y']
    return [round(W / 2 + u * S, 1), round(H / 2 - v * S, 1)]


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    sc = bpy.context.scene
    with open(VIEWLOG, encoding='utf-8') as fh:
        vps = json.load(fh)['viewpoints']
    out = {}
    for vp in vps:
        f = vp.get('blender_camera_fit')
        if not f:
            continue
        W, H = f['image_size']
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.resolution_percentage = 100
        sc.render.pixel_aspect_x = sc.render.pixel_aspect_y = 1.0
        cd = bpy.data.cameras.new('probe_cam')
        cd.lens = f['focal_length_mm']
        cd.sensor_width = f.get('sensor_width_mm', 36.0)
        cd.sensor_fit = 'AUTO'
        cd.shift_x, cd.shift_y = f['shift_x'], f['shift_y']
        cam = bpy.data.objects.new('probe_cam', cd)
        sc.collection.objects.link(cam)
        cam.location = f['location_xyz_m']
        cam.rotation_mode = 'XYZ'
        cam.rotation_euler = [math.radians(a) for a in f['rotation_euler_xyz_deg']]
        sc.camera = cam
        bpy.context.view_layer.update()
        rec = {}
        for nm, p in PTS.items():
            c = world_to_camera_view(sc, cam, Vector(p))
            rec[nm] = {'blender_px': [round(c.x * W, 1), round((1 - c.y) * H, 1)], 'depth': round(c.z, 2),
                       'overlay_plus_shift': overlay_px(p, f, 1), 'overlay_minus_shift': overlay_px(p, f, -1)}
        out[vp['view_id']] = rec
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.cameras.remove(cd)
    print('PROBE_SHIFT ' + json.dumps(out, sort_keys=True))
    if argv:
        with open(argv[0], 'w', encoding='utf-8') as fh:
            json.dump(out, fh, indent=1, sort_keys=True)


main()
