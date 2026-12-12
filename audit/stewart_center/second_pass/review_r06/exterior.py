import bpy,hashlib
from pathlib import Path
from mathutils import Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='0cf83733d9967f7b9e1a31aa07c1c46c62153898bb365fd29784026485b7594d'
out=Path('/tmp/stewart_r06/audit/stewart_center/second_pass/review_r06');s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.render.resolution_x=900;s.render.resolution_y=500;s.render.resolution_percentage=100
for name,loc,target,scale in [('north',(-5,165,12),(-5,-8,10),155),('south',(-5,-170,12),(-5,-8,10),155),('east',(175,-8,12),(-5,-8,10),155),('west',(-180,-8,12),(-5,-8,10),155),('roof',(-5,-8,180),(-5,-8,0),155),('southwest',(-170,-170,90),(-5,-8,8),170)]:
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=scale;s.camera=o;s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);bpy.data.objects.remove(o,do_unlink=True)
