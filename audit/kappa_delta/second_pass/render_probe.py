from pathlib import Path as _Path
import os as _os
_repo = _Path(__file__).resolve().parents[2]
import bpy, math, json, sys
from mathutils import Vector
from pathlib import Path
D=Path(str(_repo / 'audit/kappa_delta/second_pass')); tag=sys.argv[-1]
s=bpy.context.scene;a=bpy.data.collections.get('Asset_kappa_delta'); inter=bpy.data.collections.get('Schematic_Interior_kappa_delta')
assert a and inter
for ob in bpy.data.objects:
 if ob.type in {'CAMERA','LIGHT'}:ob.hide_render=True
for c in bpy.data.collections:
 if 'Preview' in c.name:
  c.hide_render=True
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.background_type='WORLD';s.world.color=(.8,.8,.8)
s.render.resolution_x=1000;s.render.resolution_y=800;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.film_transparent=False
camd=bpy.data.cameras.new('review_cam');cam=bpy.data.objects.new('review_cam',camd);s.collection.objects.link(cam);s.camera=cam;camd.type='ORTHO';camd.ortho_scale=50
U=Vector((.63379473,-.77350129,0));V=Vector((.77350129,.63379473,0));target=Vector((0,0,6))
views={'sw':-V*65,'nw':-U*65,'ne':V*65,'se':U*65,'sw_nw':-V*50-U*42,'sw_se':-V*50+U*42,'roof':Vector((.01,.01,80))}
for name,pos in views.items():
 cam.location=pos+Vector((0,0,20 if name not in ('roof',) else 0));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(D/(tag+'_'+name+'.png'));bpy.ops.render.render(write_still=True)
for ob in a.objects:ob.hide_render=True
cam.location=Vector((0,0,75));cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=46;s.render.filepath=str(D/(tag+'_interior.png'));bpy.ops.render.render(write_still=True)
obs=list(a.all_objects);pts=[o.matrix_world@Vector(c) for o in obs if o.type=='MESH' for c in o.bound_box]
res={'collection':a.name,'interior':inter.name,'objects':len(obs),'mesh_objects':sum(o.type=='MESH' for o in obs),'bounds_min':[min(v[k] for v in pts) for k in range(3)],'bounds_max':[max(v[k] for v in pts) for k in range(3)],'external_images':[im.filepath for im in bpy.data.images if im.source=='FILE' and not im.packed_file], 'render_engine':'Workbench studio material colors','orthographic_scale':50,'note':'Review renders created after reopening; no render rig saved into asset.'}
(D/(tag+'_probe.json')).write_text(json.dumps(res,indent=2));print('PROBE',json.dumps(res))
