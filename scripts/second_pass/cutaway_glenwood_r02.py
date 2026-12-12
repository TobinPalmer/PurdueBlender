from pathlib import Path as _Path
import os as _os
_repo = _Path(__file__).resolve().parents[1]
import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(_repo / 'modular/buildings/massing_house_301841249_f827941.blend'))
s=bpy.context.scene;c=bpy.data.collections['Asset_massing_house_301841249_f827941']
for ob in list(c.objects):
 if any(k in ob.name for k in ('roof','Roof','dormer','Dormer','Second floor','Attic floor','South siding','West siding')): ob.hide_render=True
bpy.ops.object.camera_add(location=(-300,209,40));camera=bpy.context.object;camera.rotation_euler=(Vector((-285,226,0))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=37;s.camera=camera
bpy.ops.object.light_add(type='SUN');bpy.context.object.data.energy=2;bpy.context.object.rotation_euler=(.4,-.4,-.3)
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.render.resolution_x=900;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.filepath=str(_repo / 'audit/massing_house_301841249_f827941/second_pass/r02/after_interior_cutaway.png');bpy.ops.render.render(write_still=True)
