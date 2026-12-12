import bpy,json,os,math
from mathutils import Vector
p='/tmp/zta-independent-review-r01'; s=bpy.context.scene
asset=bpy.data.collections.get('Asset_massing_zeta_tau_alpha_af8a443')
out={'version':bpy.app.version_string,'scene':s.name,'collection':asset.name if asset else None,'collections':{},'images':[], 'libraries':[x.filepath for x in bpy.data.libraries], 'objects':[]}
for c in bpy.data.collections: out['collections'][c.name]=len(c.objects)
for i in bpy.data.images: out['images'].append({'name':i.name,'filepath':i.filepath,'packed':bool(i.packed_file),'source':i.source})
for o in bpy.data.objects:
 if any(x in o.name.lower() for x in ('shell','wall','secondpass','interior','floor','room')): out['objects'].append({'name':o.name,'type':o.type,'location':list(o.location),'dimensions':list(o.dimensions),'collections':[c.name for c in o.users_collection]})
with open(p+'/inspection.json','w') as f: json.dump(out,f,indent=2)
s.render.engine='CYCLES'; s.cycles.samples=8; s.render.resolution_x=800;s.render.resolution_y=580;s.render.resolution_percentage=100
s.world.color=(.32,.32,.32)
ld=bpy.data.lights.new('review sun','SUN');ld.energy=2.2;l=bpy.data.objects.new('review sun',ld);s.collection.objects.link(l);l.rotation_euler=(math.radians(28),math.radians(-25),math.radians(-28))
cd=bpy.data.cameras.new('review cam');cam=bpy.data.objects.new('review cam',cd);s.collection.objects.link(cam);s.camera=cam;cd.type='ORTHO'
views={'front':((-.74,65,8),(-.74,0,5),40),'detail':((-.74,55,7),(-.74,16,6),14),'front_left':((-40,48,22),(-.7,0,4),49),'front_right':((40,48,22),(-.7,0,4),49),'rear':((-.74,-65,12),(-.74,0,5),43),'left':((-62,0,14),(0,0,5),46),'right':((62,0,14),(0,0,5),46),'roof':((0,0,65),(0,0,0),48)}
for n,(pos,target,scale) in views.items():
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cd.ortho_scale=scale;s.render.filepath=p+'/'+n+'.png';bpy.ops.render.render(write_still=True)
