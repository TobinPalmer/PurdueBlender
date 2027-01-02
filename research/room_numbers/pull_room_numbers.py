"""Remove the RoomNo_ labels from one building file. The label data stays in labels.csv.
usage: blender -b --factory-startup --disable-autoexec <bld>.blend --python pull_room_numbers.py -- out.blend"""
import bpy,sys
out=sys.argv[sys.argv.index('--')+1]
head=open(bpy.data.filepath,'rb').read(4)
objs=[o for o in bpy.data.objects if o.name.startswith('RoomNo_')]
for o in objs:
    cu=o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=head!=b'BLEN',copy=True,relative_remap=False)
print('REMOVED',len(objs))
