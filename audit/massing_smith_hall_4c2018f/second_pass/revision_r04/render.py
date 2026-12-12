import bpy, os, math
from mathutils import Vector
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=12
scene.render.resolution_x=1100;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.world.use_nodes=True
world=scene.world.node_tree
world.nodes.clear()
bg=world.nodes.new('ShaderNodeBackground');bg.inputs['Color'].default_value=(.55,.62,.72,1);bg.inputs['Strength'].default_value=.55
outnode=world.nodes.new('ShaderNodeOutputWorld');world.links.new(bg.outputs['Background'],outnode.inputs['Surface'])
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
scene.render.image_settings.file_format='PNG'
out=os.path.dirname(os.path.abspath(__file__))
def point(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(loc,power,size):
 data=bpy.data.lights.new('review illumination','AREA');data.energy=power;data.shape='DISK';data.size=size
 o=bpy.data.objects.new('review illumination',data);scene.collection.objects.link(o);o.location=loc;point(o,(-267,-430,1));return o
sun=bpy.data.lights.new('sun','SUN');sun.energy=1.2;o=bpy.data.objects.new('sun',sun);scene.collection.objects.link(o);o.rotation_euler=(.45,-.55,-.4)
cam=bpy.data.cameras.new('review camera');ob=bpy.data.objects.new('review camera',cam);scene.collection.objects.link(ob);scene.camera=ob
views=[('north_oblique',(-200,-340,60),(-268,-430,4),'ORTHO',115),('south_oblique',(-195,-515,55),(-270,-438,3),'ORTHO',115),('north',(-267,-335,25),(-267,-429,5),'ORTHO',100),('east',(-160,-430,20),(-267,-430,4),'ORTHO',100),('west',(-375,-430,20),(-267,-430,4),'ORTHO',100),('south',(-267,-535,20),(-267,-430,4),'ORTHO',100),('roof',(-267,-430,145),(-267,-430,0),'ORTHO',100)]
for name,loc,target,kind,scale in views:
 ob.location=loc;point(ob,target);cam.type=kind;cam.ortho_scale=scale;scene.render.filepath=os.path.join(out,name+'.png');bpy.ops.render.render(write_still=True)
# Area lights stay outside the saved file; positions correspond to room snapshots.
for name,loc,target in [('auditorium',(-294,-421,3.0),(-304,-421,2)),('lab',(-290,-472,2.8),(-305,-465,1.7)),('classroom',(-272,-426,2.8),(-263,-430,1.8))]:
 lamp=light((loc[0]-3,loc[1],4.6),200,5);point(lamp,(loc[0]-3,loc[1],1.0));ob.location=loc;point(ob,target);cam.type='PERSP';cam.lens=18;scene.render.filepath=os.path.join(out,name+'.png');bpy.ops.render.render(write_still=True);bpy.data.objects.remove(lamp,do_unlink=True)
# Close principal entrance and overhead cutaway, changes made in memory only.
ob.location=(-267,-391,3.2);point(ob,(-267,-412,3.3));cam.type='PERSP';cam.lens=35;scene.render.filepath=os.path.join(out,'entrance.png');bpy.ops.render.render(write_still=True)
# Hide upper surfaces for a diagnostic view into first-floor partitions.
for obj in bpy.data.objects:
 if obj.type=='MESH' and ('roof' in obj.name.lower() or 'ceiling' in obj.name.lower()): obj.hide_render=True
ob.location=(-213,-365,95);point(ob,(-270,-438,0));cam.type='ORTHO';cam.ortho_scale=110;scene.render.filepath=os.path.join(out,'cutaway.png');bpy.ops.render.render(write_still=True)
# Clear camera-specific views of the creamery and auditorium; all diagnostic only.
for obj in bpy.data.objects:
 if obj.type=='MESH' and ('roof' in obj.name.lower() or 'ceiling' in obj.name.lower()): obj.hide_render=False
for name,loc,target,lens in [('creamery_south',(-267.5,-478,4.3),(-267.5,-451,3.0),35),('auditorium_clear',(-296,-421,3.3),(-304,-421,2.0),20),('creamery_interior',(-264,-444,2.7),(-276,-441,1.8),20)]:
 lamp=light((loc[0],loc[1],4.4),180,5) if name!='creamery_south' else None
 ob.location=loc;point(ob,target);cam.type='PERSP';cam.lens=lens;scene.render.filepath=os.path.join(out,name+'.png');bpy.ops.render.render(write_still=True)
 if lamp:bpy.data.objects.remove(lamp,do_unlink=True)
