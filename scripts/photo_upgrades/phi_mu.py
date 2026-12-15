"""Repair Phi Mu's upstairs study stations, retaining the original chairs."""
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == (
    '356fdb000084add05c54bf1a90e24ebd3bd21710237688ed121cf7855a451691'
)
source = bpy.data.objects['PM_F2_Furnishing_Suites_And_Baths']
origin = Vector((-390,-95,0))
angle = math.radians(.559019)
R = Matrix.Rotation(angle,3,'Z')
bm = bmesh.new()
bm.from_mesh(source.data)
original = {v:v.co.copy() for v in bm.verts}
bm.transform(R.transposed().to_4x4() @ Matrix.Translation(-origin))
# Find the separate rectangular bases and lids in the original furniture batch.
def tops(material,z):
    return [f for f in bm.faces if source.data.materials[f.material_index].name==material
            and f.normal.z>.99 and abs(f.calc_center_median().z-z)<.0005]
bases = tops('PM_Stainless',4.27)
screens = tops('PM_TV_Screen',4.50)
assert len(bases)==len(screens)==14, (len(bases),len(screens))
def connected(start):
    part=set(start)
    queue=list(part)
    while queue:
        v=queue.pop()
        for e in v.link_edges:
            w=e.other_vert(v)
            if w not in part:
                queue.append(w)
                part.add(w)
    return part

def place(name,mesh,center,yaw):
    ob=bpy.data.objects.new('Phi Mu • '+name,mesh)
    source.users_collection[0].objects.link(ob)
    ob.parent=source.parent
    ob.location=origin+R@center
    ob.rotation_euler.z=angle+yaw
    return ob

materials=['PM_Stainless','PM_TV_Screen','PM_Chrome_Polish','PM_Black_Iron',
           'PM_Book_Navy','PM_Book_Rose','PM_Book_Green','PM_Cream_Fabric','PM_Brass_Gold']
def box(center,size,index):
    verts=bmesh.ops.create_cube(parts,size=1)['verts']
    for v in verts:
        v.co=Vector(center)+Vector([x*w for x,w in zip(v.co,size)])
    for f in {f for v in verts for f in v.link_faces}:
        f.material_index=index

def finish(name):
    mesh=bpy.data.meshes.new(name)
    parts.to_mesh(mesh)
    parts.clear()
    for m in materials:
        mesh.materials.append(bpy.data.materials[m])
    return mesh

parts=bmesh.new()
box((0,0,.009),(.34,.26,.018),0)
box((0,-.077,.0186),(.113,.068,.0012),2)
for row in range(5):
    for col in range(12):
        box(((col-5.5)*.024,row*.022-.014,.0195),(.021,.018,.003),3)
for x in (-.125,.125):
    box((x,.115,.0215),(.048,.012,.007),3)
base=finish('Phi Mu • Study notebook keyboard')
box((0,0,.111),(.34,.012,.222),3)
box((0,-.0066,.11),(.318,.0012,.196),1)
box((0,-.0067,.214),(.005,.0014,.003),2)
for x in (-.125,.125):
    drum=bmesh.ops.create_cone(parts,cap_ends=True,segments=16,radius1=.007,radius2=.007,depth=.046,
                               matrix=Matrix.Translation((x,0,0)) @ Matrix.Rotation(math.pi/2,4,'Y'))
    for f in {f for v in drum['verts'] for f in v.link_faces}:
        f.material_index=2
lid=finish('Phi Mu • Study display')
stacks=[]
for i in range(3):
    for j in range(i+1):
        z=.034*j
        box((0,0,z+.017),(.164,.216,.032),4+(i+j)%3)
        box((.004,0,z+.017),(.158,.212,.025),7)
        box((-.0815,-.063,z+.017),(.003,.007,.031),8)
    stacks.append(finish(f'Phi Mu • Course texts {i+1}'))
parts.free()

discard=set()
chairs=[]
for n,baseface in enumerate(sorted(bases,key=lambda f:tuple(round(x,3) for x in f.calc_center_median())),1):
    center=baseface.calc_center_median()
    screen=min(screens,key=lambda f:(f.calc_center_median()-center).length)
    dy=screen.calc_center_median().y-center.y
    assert abs(abs(dy)-.11)<.001
    facing=1 if dy<0 else -1
    yaw=0 if facing==1 else math.pi
    discard.update(connected(baseface.verts))
    discard.update(connected(screen.verts))
    center.z=4.25
    place(f'Suite {n:02} computer',base,center,yaw)
    hinge=center+Vector((0,.115*facing,.0325))
    ob=place(f'Suite {n:02} display',lid,hinge,yaw)
    ob['campus_id']=f'phimu/study/{n:02}/display'
    ob['campus_role'],ob['campus_action']='screen','swing'
    ob['campus_axis'],ob['campus_open_deg']='X',90.
    place(f'Suite {n:02} reading',stacks[n%3],
          center+Vector((.348*(-1)**n,.042*facing,0)),yaw+.07*(n%4-2))
    seat=Vector((center.x,center.y-.58*facing,3.48))
    verts={v for v in bm.verts if abs(v.co.x-seat.x)<.22 and abs(v.co.y-seat.y)<.265
           and 3.479<v.co.z<4.39}
    verts=connected(verts)
    faces={f for v in verts for f in v.link_faces}
    assert all(source.data.materials[f.material_index].name in ('PM_Blush_Fabric','PM_Wood_Walnut')
               for f in faces), n
    assert len(verts)>100
    chairs.append((seat,yaw,len(verts)))
    if n==1:
        vv=list(verts)
        ix={v:i for i,v in enumerate(vv)}
        ff=list(faces)
        chair=bpy.data.meshes.new('Phi Mu • Original upholstered desk chair')
        chair.from_pydata([Matrix.Rotation(-yaw,3,'Z')@(v.co-seat) for v in vv],[],
                          [[ix[v] for v in f.verts] for f in ff])
        for m in source.data.materials:
            chair.materials.append(m)
        for poly,f in zip(chair.polygons,ff):
            poly.material_index=f.material_index
            poly.use_smooth=f.smooth
        chair.update()
    discard.update(verts)
    ob=place(f'Suite {n:02} seat',chair,seat,yaw)
    ob['campus_id']=f'phimu/study/{n:02}/seat'
    ob['campus_role'],ob['campus_action']='seat','sit'
assert len({c[2] for c in chairs})==1,chairs
bmesh.ops.delete(bm,geom=list(discard),context='VERTS')
for v in bm.verts:
    v.co=original[v]
bm.to_mesh(source.data)
bm.free()
source.data.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
