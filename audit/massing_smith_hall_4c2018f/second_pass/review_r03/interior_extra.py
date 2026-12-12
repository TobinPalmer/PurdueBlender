import bpy, os
from mathutils import Vector
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=16;s.render.resolution_x=1100;s.render.resolution_y=800;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.6
c=bpy.data.cameras.new('temporary camera');o=bpy.data.objects.new('temporary camera',c);s.collection.objects.link(o);s.camera=o;c.type='PERSP';c.lens=20
for name,loc,target in [('auditorium_clear',(-296,-421,3.3),(-304,-421,2.0)),('creamery',(-264,-444,2.7),(-276,-441,1.8))]:
 l=bpy.data.lights.new('temporary light','AREA');l.energy=600;l.size=5;lo=bpy.data.objects.new('temporary light',l);s.collection.objects.link(lo);lo.location=(loc[0],loc[1],4.0)
 o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),name+'.png');bpy.ops.render.render(write_still=True);bpy.data.objects.remove(lo,do_unlink=True)
