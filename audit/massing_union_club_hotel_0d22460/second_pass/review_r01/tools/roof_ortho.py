"""Reviewer top-down orthographic roof render aligned to the Esri z20 aerial crop
(475 x 1183 px, 8.9 px/m, local x0 at px 57, local y0 at px 1108; north up).
Never saves any .blend.

python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_union_club_hotel_0d22460 --
   <ABS copy.blend> --python <this file> -- <ABS out.png> [scale=2] [samples=24]
"""
import importlib.util
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
COL = 'Asset_massing_union_club_hotel_0d22460'
OFF = (235.802, -284.826, 0.0)
i = sys.argv.index('--')
args = sys.argv[i + 1:]
out = args[0]
scale = int(args[1]) if len(args) > 1 else 2
samples = int(args[2]) if len(args) > 2 else 24

spec = importlib.util.spec_from_file_location('sp_render_mod', os.path.join(REPO, 'scripts', 'second_pass', 'sp_render.py'))
sp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sp)

col = bpy.data.collections.get(COL)
mn, mx = sp.world_bounds(list(col.all_objects))
sp.setup_scene(1100)
sp.add_ground(mn, mx)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.type == 'CAMERA':
        bpy.data.objects.remove(o, do_unlink=True)
cd = bpy.data.cameras.new('RV_Ortho')
cd.type = 'ORTHO'
cd.sensor_fit = 'VERTICAL'
cd.ortho_scale = 1183 / 8.9          # metres across the image height
cd.clip_start = 1.0
cd.clip_end = 1000.0
cam = bpy.data.objects.new('RV_Ortho', cd)
sc.collection.objects.link(cam)
sc.camera = cam
cx = (475 / 2.0 - 57) / 8.9
cy = (1108 - 1183 / 2.0) / 8.9
cam.location = (cx + OFF[0], cy + OFF[1], 200.0)
cam.rotation_euler = (0.0, 0.0, 0.0)
sc.render.resolution_x = 475 * scale
sc.render.resolution_y = 1183 * scale
sc.render.resolution_percentage = 100
sc.cycles.samples = samples
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('ROOF_ORTHO DONE', out, cx, cy)
