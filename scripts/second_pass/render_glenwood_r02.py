from pathlib import Path as _Path
import os as _os
_repo = _Path(__file__).resolve().parents[1]
import bpy, math, json, sys
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]; path=args[0]; label=args[1]
bpy.ops.wm.open_mainfile(filepath=path)
scene=bpy.context.scene; col=bpy.data.collections['Asset_massing_house_301841249_f827941']
for o in list(scene.objects):
 if o.type in {'CAMERA','LIGHT'}: bpy.data.objects.remove(o,do_unlink=True)
scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=True
scene.world.color=(.3,.3,.3);scene.render.resolution_x=900;scene.render.resolution_y=600;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
def point(ob,target):ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='SUN',location=(-280,200,30));sun=bpy.context.object;sun.data.energy=2.3;sun.rotation_euler=(.45,-.5,-.5)
bpy.ops.object.light_add(type='AREA',location=(-285,215,28));light=bpy.context.object;light.data.energy=1800;light.data.shape='DISK';light.data.size=25;point(light,(-285,226,2))
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
out=Path(str(_repo / 'audit/massing_house_301841249_f827941/second_pass/r02'));out.mkdir(parents=True,exist_ok=True)
views=[('south',(-283,180,17),(-285,226,4.5),37),('southwest',(-320,190,20),(-285,226,4.5),40),('northeast',(-250,260,21),(-285,226,4.5),40),('aerial',(-310,200,42),(-285,226,3),40)]
for name,pos,target,scale in views:
 cam.location=pos;point(cam,target);cam.data.ortho_scale=scale;scene.render.filepath=str(out/(label+'_'+name+'.png'));bpy.ops.render.render(write_still=True)
probe={'scene':scene.name,'collection':col.name,'objects':len(col.all_objects),'root':{'location':list(col.objects['AssetRoot'].location),'scale':list(col.objects['AssetRoot'].scale)} if col.objects.get('AssetRoot') else None,'images_unpacked':[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file]}
(out/(label+'_probe.json')).write_text(json.dumps(probe,indent=2))
