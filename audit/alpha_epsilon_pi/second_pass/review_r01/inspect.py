import bpy, math, json, hashlib
from pathlib import Path
from mathutils import Vector
out=Path('/tmp/purdue-five/210/review_r01'); s=bpy.context.scene; asset=bpy.data.collections['Asset_alpha_epsilon_pi']; pres=bpy.data.collections.get('Presentation_alpha_epsilon_pi')
info={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scene':s.name,'collection':asset.name,'objects':len(asset.all_objects),'images':[{'name':i.name,'path':i.filepath,'packed':bool(i.packed_file)} for i in bpy.data.images if i.source=='FILE'],'libraries':[l.filepath for l in bpy.data.libraries], 'hidden_render':[o.name for o in asset.all_objects if o.hide_render], 'root_matrix':[list(r) for r in bpy.data.objects['AssetRoot_alpha_epsilon_pi'].matrix_world], 'counts':{}}
for prefix in ['AEPi_Facade_07_Bay_', 'AEPi_Interior_', 'AEPi_Ground_Partition_', 'AEPi_SecondPass_Interior_']:
 info['counts'][prefix]=sum(o.name.startswith(prefix) for o in asset.all_objects)
info['bay_bodies']=[o.name for o in asset.all_objects if o.name.startswith('AEPi_Facade_07_Bay_') and o.name.endswith('BayBody')]
(out/'probe.json').write_text(json.dumps(info,indent=2))
if pres:
 for o in pres.objects: o.hide_render=True
s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.render.resolution_x=1000;s.render.resolution_y=800;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
cam_data=bpy.data.cameras.new('ReviewCamera'); cam=bpy.data.objects.new('ReviewCamera',cam_data);s.collection.objects.link(cam);s.camera=cam;cam_data.type='ORTHO';cam_data.ortho_scale=52
for name,pos in {'south':(0,-70,18),'north':(0,70,18),'east':(70,0,18),'west':(-70,0,18),'roof':(0,0,85),'oblique':(-55,-55,40)}.items():
 cam.location=pos; cam.rotation_euler=(Vector((0,0,4))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
# Isolate interior objects; this cutaway intentionally hides envelope and roof.
for o in asset.all_objects:
 o.hide_render=not any(t in o.name for t in ('Interior','Partition','Lounge','Lobby','Dining','Kitchen','Bedroom','Stair','SecondPass_Interior'))
cam.location=(35,-45,55);cam.rotation_euler=(Vector((0,0,2))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(out/'interior_cutaway.png');bpy.ops.render.render(write_still=True)
