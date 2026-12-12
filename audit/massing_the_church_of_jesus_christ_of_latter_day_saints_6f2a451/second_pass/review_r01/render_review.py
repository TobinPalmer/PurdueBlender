import bpy, math, json, hashlib
from mathutils import Vector
from pathlib import Path
ID='massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451'
root=Path('/tmp/purdue-five/58/build'); asset=root/'modular/buildings'/f'{ID}.blend'; out=Path('/tmp/purdue-five/58/review_r01'); out.mkdir(parents=True,exist_ok=True)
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
shot('west',(-52,0,5),(0,0,0),37)
shot('north',(0,52,5),(0,0,0),23)
shot('east',(52,0,5),(0,0,0),37)
shot('south',(0,-52,5),(0,0,0),23)
shot('northwest',(-42,45,24),(0,0,0),42)
shot('southwest',(-42,-45,24),(0,0,0),42)
shot('roof',(0,0,60),(0,0,0),37)

import bmesh
bm=bmesh.new(); bm.from_mesh(ob.data)
bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces), dist=0.0001, plane_co=(0,0,2.8), plane_no=(0,0,1), clear_outer=True, clear_inner=False)
bm.to_mesh(ob.data); bm.free(); ob.data.update()
shot('cutaway',(35,35,50),(0,0,0),40)

