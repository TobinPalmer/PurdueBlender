import bpy,sys,json,hashlib
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(parents=True,exist_ok=True);label=args[1]
s=bpy.context.scene;a=bpy.data.collections['Asset_alpha_epsilon_pi'];pres=bpy.data.collections['Presentation_alpha_epsilon_pi']
probe={'asset':bpy.data.filepath,'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scene':s.name,'asset_collection':a.name,'object_count':len(a.objects),'root_matrix':[list(row) for row in bpy.data.objects['AssetRoot_alpha_epsilon_pi'].matrix_world],'dependencies':[{'path':im.filepath,'packed':bool(im.packed_file)} for im in bpy.data.images if im.source=='FILE'],'hidden_asset_objects':[o.name for o in a.objects if o.hide_render]}
(out/(label+'_probe.json')).write_text(json.dumps(probe,indent=2))
s.render.engine='CYCLES';s.cycles.samples=8;s.render.resolution_x=800;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
for o in a.objects:o.hide_render=False
for o in pres.objects:o.hide_render=not (o.name.startswith('AEPi_Exterior_') or o.name=='AEPi_Preview_Ground')
# Additional side view aims directly at the long elevation modified in this pass.
from mathutils import Vector
import math
body=bpy.data.objects['AEPi_Facade_07_Bay_1_L2_BayBody']; glass=bpy.data.objects['AEPi_Facade_07_Bay_1_L2_FrontGlass']; n=(glass.location-body.location).normalized(); n.z=0
others=[o for o in a.objects if o.name.startswith('AEPi_Facade_07_Bay_') and o.name.endswith('_L2_BayBody')]
center=sum((o.location for o in others),Vector())/len(others);center.z=5.0
cam=bpy.data.objects['AEPi_Exterior_Camera'];cam.location=center+n*38;cam.location.z=15;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=38
s.camera=cam;s.render.filepath=str(out/(label+'_side.png'));bpy.ops.render.render(write_still=True)
visible=('AEPi_Interior_Floor_Level_1','AEPi_Ground_Partition_Lobby','AEPi_Ground_Partition_CommonRoom','AEPi_Lounge_','AEPi_Lobby_','AEPi_SecondPass_Interior_')
for o in a.objects:o.hide_render=not o.name.startswith(visible)
for o in pres.objects:o.hide_render=not o.name.startswith('AEPi_Interior_')
cam=bpy.data.objects['AEPi_Interior_Camera'];axis=math.radians(-57.2);ca,sa=math.cos(axis),math.sin(axis)
def uv(u,v,z):return Vector((u*ca-v*sa,u*sa+v*ca,z))
cam.location=uv(-4.8,3.2,1.72);cam.rotation_euler=(uv(-4.8,-1,1.45)-cam.location).to_track_quat('-Z','Y').to_euler()
s.camera=cam;s.render.filepath=str(out/(label+'_interior.png'));bpy.ops.render.render(write_still=True)
