import bpy, os
from mathutils import Vector
s=bpy.context.scene
for x in [-9,0,7]:
 for y in [-8,3,12]:
  data=bpy.data.lights.new('review interior fill','AREA'); data.energy=250; data.shape='DISK'; data.size=3
  obj=bpy.data.objects.new('review interior fill',data); s.collection.objects.link(obj); obj.location=(x,y,3.3)
c=s.camera; c.location=(-10,-12,2.0); c.rotation_euler=(Vector((-2,5,1.7))-c.location).to_track_quat('-Z','Y').to_euler(); c.data.lens=20
s.cycles.samples=16; s.render.resolution_x=1000; s.render.resolution_y=700
s.render.filepath=os.path.join(os.path.dirname(bpy.data.filepath),'../../audit/massing_university_book_store_717bf2c/second_pass/revision_r01/interior_lit.png')
bpy.ops.render.render(write_still=True)
