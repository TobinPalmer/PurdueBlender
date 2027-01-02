"""Beering Hall: ground-floor plan partitions ran across both west-wing entrance
recesses, in front of the doors. Cut them out of the two vestibules only.
Run: blender -b modular/buildings/beering_hall.blend --python audit/beering_hall/fix_blocked_entrances.py"""
import bpy, bmesh
o = bpy.data.objects['BRNG_L1_Partitions']
sc = bpy.context.scene
before = len(o.data.polygons)
# x range of the recess, y from outside the facade back to the face of the doors
for name, lo, hi in (('south', (-18.32, -34.2, -0.05), (-14.86, -32.892, 4.05)),
                     ('north', (-18.32, 40.35, -0.05), (-14.86, 41.6, 4.05))):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        for i in range(3):
            v.co[i] = lo[i] if v.co[i] < 0 else hi[i]
    bm.to_mesh(me); bm.free()
    for m in o.data.materials:
        me.materials.append(m)
    cut = bpy.data.objects.new('cut_' + name, me); sc.collection.objects.link(cut)
    mod = o.modifiers.new(name, 'BOOLEAN')
    mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = cut
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    o.modifiers.remove(mod)
    old = o.data; o.data = new; new.name = old.name
    bpy.data.objects.remove(cut); bpy.data.meshes.remove(me)
    if old.users == 0:
        bpy.data.meshes.remove(old)
print('faces', before, '->', len(o.data.polygons), 'materials', [m and m.name for m in o.data.materials])
bpy.ops.wm.save_mainfile(compress=True)
