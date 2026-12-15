"""Alpha Phi chapter dining room at 27 N Russell. Run on the reviewed library."""
import hashlib
import math
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix,Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==(
    '07b3a4667290b788088c53d101aef836e527f717a2de834037c031191186eeb3'
)
lib=runpy.run_path('modular/buildings/build_alpha_chi_rho_0cb591a_second_pass.py')
frame=Matrix.Translation((lib['OX'],lib['OY'],0)) @ Matrix.Rotation(lib['THETA'],4,'Z')
ob=bpy.data.objects['AXP_Int_Furnishings']
col=ob.users_collection[0]
local=frame.inverted() @ ob.matrix_world
bm=bmesh.new()
bm.from_mesh(ob.data)
tables=(-12.8,-8.8,-4.8)
places=[(u,tv,side) for tv in tables for u in (5.7,6.7,7.7) for side in (-1,1)]
discard=set()
for f in bm.faces:
    x,y,z=local@f.calc_center_median()
    if not (5.4<x<8 and -14<y<-3.5 and .68<z<1.56):
        continue
    mat=ob.data.materials[f.material_index].name
    for u,tv,side in places:
        if abs(x-u)>.22:
            continue
        if abs(y-tv-side*.92)<.25 and mat in ('AXP_Wood_Walnut','AXP_Fabric_Garnet'):
            discard.add(f)
        if abs(y-tv-side*.36)<.13 and mat=='AXP_Porcelain':
            discard.add(f)
assert all(g in discard for f in discard for v in f.verts for g in v.link_faces)
assert sum(ob.data.materials[f.material_index].name=='AXP_Porcelain' for f in discard)==18*16
bmesh.ops.delete(bm,geom=list(discard),context='FACES')
bm.to_mesh(ob.data)
bm.free()
ob.data.update()

# Make both prototypes in local coordinates so each linked chair can move.
lib['MeshBuilder']._v.__globals__['uv_to_world']=lambda u,v:(u,v)
wood='AXP_Wood_Walnut'
steel='AXP_Stainless'
china='AXP_Porcelain'
linen='AXP_Linen_White'
brass='AXP_Gold_Brass'
garnet='AXP_Fabric_Garnet'


def prototype(builder):
    obj=builder.to_object(bpy.data.materials,col,ob.parent)
    data=obj.data
    bpy.data.objects.remove(obj,do_unlink=True)
    return data


def instance(name,data,x,y,z,angle):
    obj=bpy.data.objects.new(name,data)
    col.objects.link(obj)
    obj.parent=ob.parent
    obj.matrix_world=frame @ Matrix.Translation((x,y,z)) @ Matrix.Rotation(angle,4,'Z')
    return obj


b=lib['MeshBuilder']('AXP chapter dining chair')
lib['add_dining_chair'](b,0,0,-.49,face_dir='+v')
for v in b.bm.verts:
    if v.co.z<-.457:
        v.co.z=-.468
# Aprons, seat frame and back splats between the existing uprights.
for sign in (-1,1):
    x=sign*.17
    b.add_box(x-.013,x+.013,-.16,.16,-.117,-.061,wood)
    b.add_box(-.16,.16,x-.013,x+.013,-.117,-.061,wood)
    b.add_bar((x,-.17,-.29),(x,.17,-.29),.012,wood)
for x in (-.092,0,.092):
    b.add_bar((x,-.18,-.004),(x,-.209,.201),.011,wood)
chair=prototype(b)

b=lib['MeshBuilder']('AXP dinner service')
# A radial profile forms a hollow cup and dished plate, including foot and lip.
def lathe(x,y,profile,mat,n=24):
    rings=[]
    slot=b._mi(mat)
    for r,z in profile:
        rings.append([b._v(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z) for i in range(n)])
    b._face(rings[0][::-1],slot)
    for lower,upper in zip(rings,rings[1:]):
        for i in range(n):
            b._face([lower[i-1],lower[i],upper[i],upper[i-1]],slot)
    b._face(rings[-1],slot)


lathe(0,0,[(.072,0),(.074,.006),(.104,.012),(.131,.023),(.131,.028),
           (.117,.028),(.088,.014),(.075,.012)],china)
lathe(.158,.115,[(.029,0),(.031,.006),(.04,.111),(.036,.111),(.027,.009)],steel,16)
b.add_box(-.222,-.142,-.106,.102,0,.006,linen)
b.add_box(-.22,-.165,-.106,.101,.006,.009,linen)
b.add_box(-.223,-.141,-.019,.019,.009,.011,garnet)
b.add_box(-.19,-.174,-.012,.012,.011,.013,brass)
b.add_box(-.19,-.18,-.09,.036,.013,.018,steel)
b.add_box(-.198,-.172,.036,.05,.013,.018,steel)
for i in range(4):
    x=-.198+i*.0075
    b.add_box(x,x+.0035,.05,.096,.013,.017,steel)
b.add_box(.148,.162,-.112,-.006,0,.009,steel)
b.add_box(.141,.162,-.006,.062,.003,.006,steel)
service=prototype(b)
for i,(x,y,side) in enumerate(places):
    angle=0 if side<0 else math.pi
    key=f'table-{i//6+1}/place-{i%6+1}'
    seat=instance('AXP dining '+key,chair,x,y+side*.92,1.14,angle)
    seat['campus_id']='axp/dining/'+key
    seat['campus_role'],seat['campus_action']='seat','sit'
    setting=instance('AXP service '+key,service,x,y+side*.396,1.43,angle)
    setting['campus_role']='tableware'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
