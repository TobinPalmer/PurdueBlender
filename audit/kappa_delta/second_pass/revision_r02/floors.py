"""Horizontal diagnostic cuts. Hide ceiling meshes and clip the shell at the camera."""
import bpy, math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH'
s.display.shading.color_type='MATERIAL'
s.display.shading.light='STUDIO'
s.display.shading.show_cavity=True
s.render.resolution_x=1100
s.render.resolution_y=760
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('Plan',bpy.data.cameras.new('Plan'))
s.collection.objects.link(cam)
cam.data.type='ORTHO'
cam.data.ortho_scale=44
cam.rotation_euler.z=math.atan2(-.77350129,.63379473)
s.camera=cam
for ob in bpy.data.objects:
 if 'Ceiling' in ob.name:ob.hide_render=True
for j,f in enumerate((1.01,5.61,9.11),1):
 cam.location=(0,0,f+2.15)
 cam.data.clip_start=.01
 cam.data.clip_end=2.38
 s.render.filepath=str(Path(__file__).with_name('plan%d.png'%j))
 bpy.ops.render.render(write_still=True)
