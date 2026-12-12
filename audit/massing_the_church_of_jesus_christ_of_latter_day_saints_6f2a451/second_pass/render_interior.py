from pathlib import Path as _Path
import os as _os
_repo = _Path(__file__).resolve().parents[2]
import bpy, math, json, hashlib
from mathutils import Vector
from pathlib import Path
ID='massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451'
root=Path(str(_repo / '')); asset=root/'modular/buildings'/f'{ID}.blend'; out=root/'audit'/ID/'second_pass'; out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(asset))
sc=bpy.context.scene; ob=bpy.data.objects['The Church of Jesus Christ of Latter-day Saints']
print('PROBE',len(ob.data.vertices),len(ob.data.polygons),list(bpy.data.collections.keys()))
pts=[ob.matrix_world@v.co for v in ob.data.vertices]
probe={'sha256':hashlib.sha256(asset.read_bytes()).hexdigest(),'vertex_count':len(pts),'polygon_count':len(ob.data.polygons),'bounds_min':[min(p[i] for p in pts) for i in range(3)],'bounds_max':[max(p[i] for p in pts) for i in range(3)],'collections':list(bpy.data.collections.keys()),'external_images':[im.filepath for im in bpy.data.images if im.source=='FILE' and not im.packed_file]}
(out/'probe.json').write_text(json.dumps(probe,indent=2))
sc.render.engine='CYCLES';sc.cycles.samples=8;sc.render.resolution_x=900;sc.render.resolution_y=650;sc.render.resolution_percentage=100
sc.world.color=(.22,.22,.22)
sun=bpy.data.lights.new('Review sunlight','SUN');sun.energy=2.2; obj=bpy.data.objects.new('Review sunlight',sun);sc.collection.objects.link(obj);obj.rotation_euler=(math.radians(28),math.radians(-25),math.radians(-35))
cam=bpy.data.cameras.new('Review camera');camob=bpy.data.objects.new('Review camera',cam);sc.collection.objects.link(camob);sc.camera=camob
C=Vector((-328.4901,-290.2452,1.5)); angle=math.atan2(.4448,17.9645)
def p(x,y,z):return C+Vector((math.cos(angle)*x-math.sin(angle)*y,math.sin(angle)*x+math.cos(angle)*y,z))
def shot(name,pos,target,ortho=42,lens=35):
 camob.location=p(*pos);t=p(*target);camob.rotation_euler=(t-camob.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO' if ortho else 'PERSP';cam.ortho_scale=ortho or 35;cam.lens=lens;sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
# Review-only point lights provide visibility inside the opaque shell.
for yy in (-11,-3,5,12):
 light=bpy.data.lights.new('Interior review fill','POINT');light.energy=180;light.shadow_soft_size=.8;lamp=bpy.data.objects.new('Interior review fill',light);sc.collection.objects.link(lamp);lamp.location=p(0,yy,1.1)
shot('interior_corridor',(0,13,0), (0,0,0),0,18)
