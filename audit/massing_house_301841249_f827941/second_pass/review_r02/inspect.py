import bpy,json,hashlib
from mathutils import Vector
from pathlib import Path
p='/tmp/purdue-five/64/build/modular/buildings/massing_house_301841249_f827941.blend'; out=Path('/tmp/purdue-five/64/review_r02')
bpy.ops.wm.open_mainfile(filepath=p)
s=bpy.context.scene;c=bpy.data.collections.get('Asset_massing_house_301841249_f827941')
obs=list(c.all_objects); dg=bpy.context.evaluated_depsgraph_get()
bounds=[]
for o in obs:
 if o.type=='MESH':
  e=o.evaluated_get(dg); bounds.extend([list(e.matrix_world @ Vector(v)) for v in e.bound_box])
probe={'scene':s.name,'collection':c.name,'count':len(obs),'types':{},'bounds':[[min(p[i] for p in bounds),max(p[i] for p in bounds)] for i in range(3)],'unpacked_images':[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file], 'libraries':[(x.filepath) for x in bpy.data.libraries], 'objects':[{'name':o.name,'type':o.type,'loc':list(o.location),'dimensions':list(o.dimensions)} for o in obs]}
for o in obs: probe['types'][o.type]=probe['types'].get(o.type,0)+1
(out/'probe.json').write_text(json.dumps(probe,indent=2))
for o in list(s.objects):
 if o.type in {'LIGHT','CAMERA'}: bpy.data.objects.remove(o,do_unlink=True)
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=700;s.render.resolution_percentage=100;s.world.color=(.4,.4,.4)
bpy.ops.object.light_add(type='SUN');bpy.context.object.data.energy=2.5;bpy.context.object.rotation_euler=(.45,-.5,-.5)
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO'
def render(name,pos,target,scale):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
for name,pos,scale in [('south',(-285,170,10),35),('north',(-285,280,10),35),('east',(-230,226,10),22),('west',(-340,226,10),22),('roof',(-285,226,70),36),('southwest',(-325,185,25),40),('northeast',(-245,265,25),40)]:render(name,pos,(-285,226,4),scale)
for o in obs:
 if any(k in o.name for k in ('roof','Roof','dormer','Dormer','Second floor','Attic floor','South siding','West siding')):o.hide_render=True
render('cutaway',(-300,209,40),(-285,226,0),37)
