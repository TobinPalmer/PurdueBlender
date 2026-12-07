"""Orthographic top render of the saved asset on the local comparison extent (x -60..70, y -40..65, 0.1 m/px).
    blender -b <asset.blend> --python ortho_top.py -- <out.png>"""
import bpy, sys, math
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
for c in bpy.data.collections:
    for o in c.objects:
        if all(cc.name != 'Asset_mechanical_engineering' for cc in o.users_collection):
            o.hide_render = True
for o in sc.objects:
    if o.type == 'LIGHT':
        o.hide_render = True
try:
    sc.render.engine = 'BLENDER_EEVEE'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
w = bpy.data.worlds.new('ME_Top_World'); w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (0.6, 0.65, 0.7, 1); bg.inputs[1].default_value = 0.8
sc.world = w
ld = bpy.data.lights.new('ME_Top_Sun', 'SUN'); ld.energy = 2.4
s = bpy.data.objects.new('ME_Top_Sun', ld); sc.collection.objects.link(s); s.rotation_euler = (math.radians(35), 0, math.radians(150))
cd = bpy.data.cameras.new('ME_Top_Cam'); cd.type = 'ORTHO'; cd.ortho_scale = 130; cd.clip_end = 1000
cam = bpy.data.objects.new('ME_Top_Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (5, 12.5, 300); cam.rotation_euler = (0, 0, 0)
sc.render.resolution_x, sc.render.resolution_y = 1300, 1050
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
