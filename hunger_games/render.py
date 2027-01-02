"""Render named cameras: python render.py arena.blend outdir cam[,cam...] [width] [samples]"""
import bpy, sys, os, time
blend, out, cams = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
sc = bpy.context.scene
w = int(sys.argv[4]) if len(sys.argv) > 4 else 1280
sc.cycles.samples = int(sys.argv[5]) if len(sys.argv) > 5 else 24
for n in cams:
    sc.camera = bpy.data.objects[n]
    # hazards only on the clock views; the girder lattice only from outside
    bpy.data.collections['Sector hazards'].hide_render = n not in ('clock', 'top')
    bpy.data.collections['Dome girders'].hide_render = n != 'exterior'
    bpy.data.collections['Mist'].hide_render = n in ('top', 'clock', 'exterior')
    sc.render.resolution_x, sc.render.resolution_y = (w, w) if n in ('top', 'clock') else (w, w * 9 // 16)
    sc.render.filepath = os.path.join(os.path.abspath(out), n + '.png')
    t = time.time(); bpy.ops.render.render(write_still=True); print('RENDERED', n, round(time.time() - t, 1), 's', flush=True)
