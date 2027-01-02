"""Move the connector's courtyard face out so it is ~22 m deep (EE-1/2 sheets; aerial imagery shows ~21 m)."""
import bpy, mathutils
B = mathutils.Vector((0.774, 0.634, 0)).normalized(); C = mathutils.Vector((-0.8, 12.35, 0))
n = 0
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.name.startswith('BHEE_Ext_Conn'): continue
    if o.get('conn_widened'): continue
    M = o.matrix_world; Mi = M.inverted()
    for v in o.data.vertices:
        p = M @ v.co
        if (p - C).dot(B) > -15.0: v.co = Mi @ (p + B * 8.4); n += 1
    o.data.update(); o['conn_widened'] = True
bpy.ops.wm.save_mainfile(compress=True); print('moved', n)
