import bpy, json, os
from mathutils import Vector
s=bpy.context.scene; c=bpy.data.collections.get('Asset_massing_kappa_sigma_c1b36ec')
out=os.path.dirname(os.path.abspath(__file__))
info={'collection_present':bool(c),'objects':len(c.objects) if c else 0,'libraries':[x.filepath for x in bpy.data.libraries], 'images':[i.filepath for i in bpy.data.images if i.filepath and not i.packed_file]}
with open(os.path.join(out,'reopen.json'),'w') as f: json.dump(info,f,indent=2)
for o in c.objects:
 if o.type=='MESH' and min((o.matrix_world @ Vector(v)).z for v in o.bound_box)>3.2: o.hide_render=True
cam=s.camera; cam.location=(374,-144,42); cam.rotation_euler=(0,0,0); cam.data.type='ORTHO'; cam.data.ortho_scale=48
# Camera looks down local -Z by default
bpy.ops.object.light_add(type='AREA',location=(374,-144,25)); light=bpy.context.object; light.data.energy=4000; light.data.shape='DISK'; light.data.size=35
s.render.engine='CYCLES'; s.cycles.samples=12; s.render.filepath=os.path.join(out,'interior_cutaway.png'); bpy.ops.render.render(write_still=True)
