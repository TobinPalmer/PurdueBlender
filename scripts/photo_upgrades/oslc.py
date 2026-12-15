"""Restore the linked oak seating banks and east video relay at Our Saviour."""
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==(
    '6ab88f34f96e7b1b28aeb84d24fb266724ddc75b79b38f7e69b69cac47e49b76'
)
ob=bpy.data.objects['OSLC_Interior_Sanctuary']
col=ob.users_collection[0]
frame=Matrix.Translation((447.5,48,0)) @ Matrix.Rotation(-math.atan2(.492,28.959),4,'Z')
local=frame.inverted() @ ob.matrix_world
bm=bmesh.new()
bm.from_mesh(ob.data)
# Identify only the former seating clusters. Protect trim and liturgical pieces.
groups={}
for f in bm.faces:
    x,y,z=local@f.calc_center_median()
    i=round((abs(x)-2)/.8)
    j=round((y+6.6)/1.4)
    if 0<=i<4 and 0<=j<10 and abs(abs(x)-2-.8*i)<.251 and abs(y+6.6-1.4*j)<.223 and .141<z<1.023:
        assert ob.data.materials[f.material_index].name in ('OSLC_OakWood','OSLC_HymnalRed','OSLC_ChairTeal')
        groups.setdefault((x>0,i,j),[]).append(f)
assert len(groups)==80 and len(set(map(len,groups.values())))==1
bmesh.ops.delete(bm,geom=[f for group in groups.values() for f in group],context='FACES')
bm.to_mesh(ob.data)
bm.clear()
ob.data.update()


def link(name,data,transform):
    obj=bpy.data.objects.new(name,data)
    col.objects.link(obj)
    obj.parent=ob.parent
    obj.matrix_world=frame @ transform
    return obj


def box(x,y,z,w,d,h,slot=0,tilt=0,bevel=0):
    m=Matrix.Translation((x,y,z)) @ Matrix.Rotation(tilt,4,'X') @ Matrix.Diagonal((w,d,h,1))
    verts=bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']
    for v in verts:
        for f in v.link_faces:
            f.material_index=slot
    if bevel:
        edges={e for v in verts for e in v.link_edges}
        bmesh.ops.bevel(bm,geom=list(edges),offset=bevel,segments=2,affect='EDGES',material=slot)


def mesh(name,materials):
    data=bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.clear()
    for suffix in materials:
        data.materials.append(bpy.data.materials['OSLC_'+suffix])
    return data


# Seat origin at cushion top. Uprights rake behind the seat above the side rails.
for side in (-1,1):
    x=.25*side
    box(x,.185,-.255,.036,.039,.43)
    box(x,-.197,-.255,.036,.039,.43)
    box(x,-.234,.15,.036,.042,.391,tilt=.185)
    box(x,0,-.089,.034,.365,.081)
    box(x,0,-.202,.031,.364,.028)
    box(x,-.042,-.162,.03,.055,.056)
box(0,-.231,.16,.466,.031,.271,tilt=.185,bevel=.006)
box(0,.015,-.032,.46,.433,.064,1,bevel=.015)
box(0,.009,-.077,.466,.403,.026)
box(0,0,-.201,.472,.336,.016)
# White page blocks and cloth spines remain visible from the aisle.
for z in (-.19,-.146):
    box(-.027,-.034,z,.177,.241,.006,2)
box(-.027,-.034,-.168,.169,.23,.038,3)
box(-.114,-.034,-.168,.009,.24,.044,2)
chair=mesh('OSLC shared oak chair and hymnal',['OakWood','ChairTeal','HymnalRed','AltarWhite'])
# Six adjacent chairs per bank is an estimate from the service photos.
for row in range(10):
    for side,bank in [(-1,'west'),(1,'east')]:
        for index in range(6):
            name=f'{bank}/{row+1:02}/{index+1:02}'
            location=(side*(1.11+index*.554),6-row*1.4,.612)
            seat=link('OSLC seat '+name,chair,Matrix.Translation(location))
            seat['campus_id']='oslc/nave/'+name
            seat['campus_role'],seat['campus_action']='seat','sit'

# The east relay hangs out from the wall and turns toward the rear rows.
box(0,0,0,1.54,.068,.89)
box(0,.075,0,.4,.082,.24)
uv=bm.loops.layers.uv.new()
face=bm.faces.new([bm.verts.new((x,-.035,z)) for x,z in
                   [(-.743,-.418),(.743,-.418),(.743,.418),(-.743,.418)]])
face.material_index=1
for loop,coord in zip(face.loops,[(0,0),(1,0),(1,1),(0,1)]):
    loop[uv].uv=coord
screen=mesh('OSLC relay and mount',['Charcoal','Tex_Livestream'])
obj=link('OSLC east service display',screen,Matrix.Translation((5.13,1.73,3.14)) @ Matrix.Rotation(-.85,4,'Z'))
obj['campus_role']='screen'
box(5.526,1.813,3.14,.62,.073,.081)
box(5.814,1.813,3.14,.046,.24,.32)
link('OSLC east display arm',mesh('OSLC arm',['Charcoal']),Matrix.Identity(4))
# The diagonal slab crossed both bridge faces and the east vestibule slab.
# Replace its rear edge and the two patches with one continuous floor.
west=bpy.data.objects['OSLC_Interior_West']
bm.from_mesh(west.data)
local=frame.inverted() @ west.matrix_world
patch=[]
for f in bm.faces:
    if west.data.materials[f.material_index].name!='OSLC_Terrazzo':
        continue
    x,y,z=local@f.calc_center_median()
    if x < -12.061 and y < -.46:
        patch.append(f)
assert len(patch)==8,len(patch)
slot=patch[0].material_index
bmesh.ops.delete(bm,geom=patch,context='FACES')
uv=bm.loops.layers.uv.verify()
world_to_mesh=local.inverted()


def slab(points):
    bottom,top=[[bm.verts.new(world_to_mesh@Vector((x,y,z))) for x,y in points]
                for z in (.02,.14)]
    for vertices in [top,bottom[::-1]]+[[bottom[i-1],bottom[i],top[i],top[i-1]] for i in range(len(top))]:
        f=bm.faces.new(vertices)
        f.normal_update()
        f.material_index=slot
        for loop in f.loops:
            p=local@loop.vert.co
            loop[uv].uv=(p.x*.35,p.y*.35 if abs(f.normal.z)>.7 else p.z*.35)


slab([(-20.30381,-3.70333),(-15.46702,-9.82260),(-12.06,-7.24),
      (-12.06,-.45),(-16.65,-.45)])
for start,end in [(-5.80,-3.40),(4.20,6.20)]:
    slab([(-6.18,start),(-5.82,start),(-5.82,end),(-6.18,end)])
bm.to_mesh(west.data)
west.data.update()
bm.clear()
# Photo from the center aisle shows the branching cedar relief in front of
# the vertical members, with a white V at its base.
def branch(x0,z0,x1,z1,y,width,depth,slot):
    run,rise=x1-x0,z1-z0
    m=(Matrix.Translation(((x0+x1)/2,y,(z0+z1)/2)) @
       Matrix.Rotation(math.atan2(run,rise),4,'Y') @
       Matrix.Diagonal((width,depth,math.hypot(run,rise),1)))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=slot


for side in (-1,1):
    branch(side*.36,2.96,side*1.44,4.01,13.59,.25,.12,1)
    for z,x0,x1,rise in [(3.32,.13,2.99,2.3),(5.1,.13,2.52,2.08),
                          (7.25,.13,2.02,1.72),(9.1,.13,1.52,1.38),
                          (11.24,.13,1.02,.91)]:
        branch(side*x0,z,side*x1,z+rise,13.7,.21,.16,0)
        # Return cleat between the face of the upper bar and the applied rib.
        box(side*x1,13.893,z+rise,.16,.24,.16)
link('OSLC cedar relief branches',mesh('OSLC cedar and white inset',['CedarSculpt','AltarWhite']),Matrix.Identity(4))
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
