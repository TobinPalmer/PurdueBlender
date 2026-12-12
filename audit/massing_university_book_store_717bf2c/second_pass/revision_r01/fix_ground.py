import bpy
bpy.context.preferences.filepaths.save_version=0
for name in ('south glass.001','south mullion.003','south mullion.004','south mullion.005','south rail.002','south rail.003'):
 o=bpy.data.objects.get(name)
 assert o,name
 o.location.z += .1
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
