import bpy
from mathutils import Vector
for x,y in ((4,0),(9,-5),(-3,1),(0,0),(7,-3),(-8,-4)):
 print(x,y)
 for ob in bpy.data.collections["Asset_hicks_library"].all_objects:
  if ob.type!="MESH" or ob.hide_render or not ob.visible_get(): continue
  m=ob.matrix_world
  inv=m.inverted()
  hit,p,*_=ob.ray_cast(inv@Vector((x,y,-8.7)),inv.to_3x3()@Vector((0,0,-1)),distance=1.65)
  if hit:
    print(ob.name,round((m@p).z,5))
