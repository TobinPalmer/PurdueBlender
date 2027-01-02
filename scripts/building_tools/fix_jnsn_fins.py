# Widen the 50 upper-storey fins into concrete jambs so the windows read as separate punched openings.
# Run: blender -b massing_johnson_hall_of_nursing_jnsn_823fca7.blend --python fix_jnsn_fins.py -- out.blend
import bpy, mathutils, sys
WIDTH, EXTRA_DEPTH = 0.56, 0.06   # metres (was 0.178 wide)
fins=[o for o in bpy.data.objects if o.name.startswith('JNSN projecting fin')]
assert len(fins)==50
def world(o): return [o.matrix_world@v.co for v in o.data.vertices]
mid=sum((sum(world(o),mathutils.Vector())/8 for o in fins),mathutils.Vector())/len(fins)
for o in fins:
    P=world(o); c=sum(P,mathutils.Vector())/8
    ed=[P[e.vertices[1]]-P[e.vertices[0]] for e in o.data.edges]
    ed=[d for d in ed if abs(d.z)<0.01]
    t=min(ed,key=lambda d:d.length); n=max(ed,key=lambda d:d.length)
    if t.length>0.3: continue          # already widened
    w=t.length; t=t.normalized(); n=n.normalized()
    if (c-mid).dot(n)<0: n=-n
    inv=o.matrix_world.inverted()
    for v,p in zip(o.data.vertices,P):
        u=(p-c).dot(t); q=p+t*(u*(WIDTH/w-1))
        if (p-c).dot(n)>0: q+=n*EXTRA_DEPTH
        v.co=inv@q
    o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1], compress=True, copy=True)
