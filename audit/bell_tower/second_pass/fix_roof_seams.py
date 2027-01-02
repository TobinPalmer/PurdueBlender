"""Bell Tower roof: standing seams run parallel up each face and stop at the hips
(they fanned to the apex). Also drops the horizontal lock seam, absent in photos.
Run: blender -b modular/buildings/bell_tower.blend --python audit/bell_tower/second_pass/fix_roof_seams.py"""
import bpy
from mathutils import Vector
roof=bpy.data.objects['Roof_Pyramid_Exterior_Metal']
V=[roof.matrix_world@v.co for v in roof.data.vertices]
A=max(V,key=lambda p:p.z); B=[p for p in V if p!=A]
cen=sum(B,Vector())/4
import math
B.sort(key=lambda p:math.atan2(p.y-cen.y,p.x-cen.x))
edges=[(B[i],B[(i+1)%4]) for i in range(4)]
def dist(p,e):
    a,b=e; t=(p-a).dot(b-a)/(b-a).length_squared
    return (p-a-(b-a)*max(0,min(1,t))).length
seams=sorted((o for o in bpy.data.objects if o.name.startswith('Roof_StandingSeam_')),key=lambda o:o.name)
assert len(seams)==20, len(seams)
for o in seams:
    M=o.matrix_world; W=[M@v.co for v in o.data.vertices]
    order=sorted(range(16),key=lambda i:W[i].z); lo,hi=order[:8],order[8:]
    p0=sum((W[i] for i in lo),Vector())/8; p1=sum((W[i] for i in hi),Vector())/8
    a,b=min(edges,key=lambda e:dist(p0,e)); mid=(a+b)/2
    u=(p0-mid).dot(b-a)/(b-a).length_squared*2
    t=1-abs(u)
    new=p0+(A-mid)*t
    for i in hi: o.data.vertices[i].co=M.inverted()@(W[i]+new-p1)
    o.data.update()
    print(o.name,'u=%.3f'%u,'len %.2f -> %.2f'%((p1-p0).length,(new-p0).length))
for o in [o for o in bpy.data.objects if o.name.startswith('Roof_HorizontalLockSeam')]:
    bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.wm.save_mainfile(compress=True)
