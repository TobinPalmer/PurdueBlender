# API probe for the r01 builder (read-only, factory-startup scene, never saves).
# Checks the Blender calls the builder relies on that sp_kit itself does not exercise.
import bpy, bmesh, sys, json
from mathutils import Matrix, Vector

out = {'blender': bpy.app.version_string}
# 1) text curve -> evaluated mesh
cu = bpy.data.curves.new('probe_txt', type='FONT')
cu.body = 'BAILEY HALL'
cu.extrude = 0.02
cu.align_x = 'CENTER'
cu.resolution_u = 3
ob = bpy.data.objects.new('probe_txt', cu)
bpy.context.scene.collection.objects.link(ob)
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
out['text'] = {'font': cu.font.name if cu.font else None, 'verts': len(me.vertices), 'faces': len(me.polygons),
               'bbox': [min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)]}
# 2) bmesh from_mesh + transform + material index + polygon centre
bm = bmesh.new(); bm.from_mesh(me)
bm.transform(Matrix.Translation((1.0, 2.0, 3.0)))
for f in bm.faces:
    f.material_index = 0
bmesh.ops.delete(bm, geom=[f for f in bm.faces][:5], context='FACES')
me2 = bpy.data.meshes.new('probe_me2'); bm.to_mesh(me2); bm.free()
out['bmesh'] = {'faces_after_delete': len(me2.polygons), 'centre0': list(me2.polygons[0].center)}
me2.polygons[0].material_index = 0
# 3) empty object
e = bpy.data.objects.new('probe_root', None)
e.empty_display_type = 'PLAIN_AXES'; e.empty_display_size = 1.0
bpy.context.scene.collection.objects.link(e)
out['empty'] = {'type': e.type, 'identity': e.matrix_world == Matrix.Identity(4)}
# 4) libraries / images API
out['libraries'] = [l.filepath for l in bpy.data.libraries]
out['images'] = [(i.name, i.source, i.packed_file is not None) for i in bpy.data.images]
# 5) cleanup temp curve
bpy.data.objects.remove(ob, do_unlink=True); bpy.data.curves.remove(cu)
out['ok'] = True
print('PROBE_RESULT ' + json.dumps(out))
