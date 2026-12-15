"""ISGL First Street entrance and walnut shoe storage, on the reviewed base."""
import hashlib
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == (
    '0bbe3baeb67ada5c0b81cd0325a064978546fa589953295ee5cf43567099d626'
)
lib=runpy.run_path('modular/buildings/build_islamic_societyof_greater_lafayette_0130012_second_pass.py')
world=lib['uvz_to_world']
local=(Matrix.Translation(world(0,0,0)) @ Matrix.Rotation(lib['ANG_U'],4,'Z')).inverted()
col=bpy.data.collections[lib['COLL_NAME']]
mats={m.name:m for m in bpy.data.materials}
B=lib['Builder'](col,mats)

def extract(name,limits,expected):
    ob=bpy.data.objects['ISGL_'+name]
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    remove=set()
    for f in bm.faces:
        p=local @ ob.matrix_world @ f.calc_center_median()
        if all(lo < x < hi for x,(lo,hi) in zip(p,limits)):
            remove.update(f.verts)
    assert len(remove)==expected,(name,len(remove))
    bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()

# Keep jambs, lintel, sill and casing. Separate the once continuous infill.
for item,n in [('DarkBronze',96),('Glass',24),('Stainless',32)]:
    extract('ExtTrim_'+item,((1.221,2.679),(3.90,4.04),(.15,2.449)),n)
for i,(a,b) in enumerate(((1.232,1.944),(1.956,2.668))):
    door=lib['Builder'](col,mats)
    def box(mat,x0,x1,y0,y1,z0,z1):
        door.box('Loggia','ISGL_'+mat,x0,x1,y0,y1,z0,z1)
    for x in (a,b-.072):
        box('DarkBronze',x,x+.072,3.966,4.014,.173,2.44)
    for z,h in ((.173,.225),(1.12,.10),(2.32,.12)):
        box('DarkBronze',a+.072,b-.072,3.966,4.014,z,z+h)
    box('DarkBronze',a+.072,b-.072,3.98,4.,.398,1.12)
    box('Glass',a+.072,b-.072,3.986,3.994,1.22,2.32)
    box('Stainless',a+.01,b-.01,3.96,3.966,.182,.33)
    x=b-.04 if not i else a+.04
    for z in (.97,1.35):
        door.rod('Loggia','ISGL_Stainless',(x,3.883,z),(x,3.966,z),.012)
    door.rod('Loggia','ISGL_Stainless',(x,3.883,.945),(x,3.883,1.375),.016)
    for x in (a+.045,b-.045):
        box('Stainless',x-.015,x+.015,4.014,4.081,1.10,1.15)
    box('Stainless',a+.028,b-.028,4.081,4.114,1.09,1.16)
    mesh=bpy.data.meshes.new(f'ISGL • Loggia panel {i+1}')
    verts,faces,indices=[],[],[]
    pivot=Vector(world(a if not i else b,3.965,.173))
    for j,bucket in enumerate(door.buckets.values()):
        mesh.materials.append(bucket.mat)
        offset=len(verts)
        verts.extend(Vector(p)-pivot for p in bucket.verts)
        faces.extend([k+offset for k in f] for f in bucket.faces)
        indices.extend([j]*len(bucket.faces))
    mesh.from_pydata(verts,[],faces)
    for f,j in zip(mesh.polygons,indices):
        f.material_index=j
    mesh.update()
    ob=bpy.data.objects.new(f'ISGL • First Street leaf {i+1}',mesh)
    col.objects.link(ob)
    ob.location=pivot
    ob['campus_id']=f'isgl/loggia/{i+1}'
    ob['campus_axis'],ob['campus_open_deg']='Z',90. if i else -90.
    ob['campus_role'],ob['campus_action']='door','swing'

# Reuse the three original oak shelves. Remove only the solid walnut core.
extract('IntFurn_Walnut',((.445,.925),(4.495,7.655),(.153,1.385)),24)
def storage(*bounds):
    B.box('ShoeStorage','ISGL_Walnut',*bounds)
storage(.45,.48,4.50,7.65,.156,1.38)
for z in (.156,1.345):
    storage(.48,.94,4.50,7.65,z,z+.035)
for y in (4.50,7.61):
    storage(.48,.94,y,y+.04,.191,1.345)
for row,(lo,hi) in enumerate(((.191,.48),(.505,.76),(.785,1.04),(1.065,1.345))):
    for k in range(1,9):
        y=4.54+k*3.07/9
        storage(.48,.93,y-.012,y+.012,lo,hi)
    for k in ((0,3,4,7),(2,6),(1,5,8),(3,))[row]:
        for side in (-1,1):
            y=4.54+(k+.5)*3.07/9+side*.069
            mat=['Charcoal','LeatherBrown','NavyFabric'][(row+k)%3]
            B.rbox('Footwear','ISGL_CreamTrim',.74,y,lo+.012,.284,.105,.024)
            B.rbox('Footwear','ISGL_'+mat,.74,y,lo+.044,.278,.103,.04)
            B.rbox('Footwear','ISGL_'+mat,.796,y,lo+.083,.155,.103,.038)
            B.rbox('Footwear','ISGL_Charcoal',.83,y,lo+.103,.063,.069,.003)
            for j in range(3):
                B.rbox('Footwear','ISGL_CreamTrim',.73+j*.024,y,lo+.104,.006,.074,.004)
# The corner view shows a freestanding framed notice board and loop racks.
for u in (3.48,4.65):
    B.box('Notice','ISGL_Charcoal',u-.032,u+.032,-2.12,-2.056,0,2.03)
B.box('Notice','ISGL_Charcoal',3.47,4.66,-2.15,-2.03,.72,2.05)
B.box('Notice','ISGL_Whiteboard',3.55,4.58,-2.16,-2.15,.81,1.86)
for i in range(3):
    for j in range(2):
        x,z=3.59+i*.319,.87+j*.475
        B.box('Notice','ISGL_CreamTrim',x,x+.30,-2.166,-2.16,z,z+.426)
        B.box('Notice','ISGL_TealAccent',x+.025,x+.275,-2.17,-2.166,z+.35,z+.39)
        for k in range(6):
            B.box('Notice','ISGL_NavyFabric',x+.028,x+.25-.025*(k%3),-2.17,-2.166,z+.07+.041*k,z+.076+.041*k)
for u in (5.45,6.37,7.29):
    for v in (-1.76,-.77):
        B.cyl('CycleStand','ISGL_Charcoal',u,v,.0,.76,.028)
        B.cyl('CycleStand','ISGL_Charcoal',u,v,.0,.018,.075)
    B.rod('CycleStand','ISGL_Charcoal',(u,-1.76,.76),(u,-.77,.76),.028)
# Tie the path into the recessed loggia, with a gentle grade to the street.
B.sloped_poly('Approach','ISGL_Concrete',[(.50,-3.07,.012),(3.32,-3.07,.012),
    (3.32,.012,.132),(.57,.012,.132)],thick=.012)
B.box('Approach','ISGL_Concrete',3.32,7.77,-2.35,-.08,.0,.028)
# Wall-mounted dark housings, projecting heads and light diffusers on First Street.
for u in (7.55,12.85):
    B.box('Sconce','ISGL_Charcoal',u-.115,u+.115,-.107,-.044,3.23,3.48)
    B.box('Sconce','ISGL_Charcoal',u-.145,u+.145,-.289,-.107,3.34,3.48)
    B.box('Sconce','ISGL_WarmGlow',u-.116,u+.116,-.272,-.128,3.306,3.34)
# The west and north elevations show timber boundary fencing. Limit the
# addition to the short run visible beside the west service door.
for i in range(6):
    v=12.6+1.54*i
    B.box('Fence','ISGL_Walnut',-2.87,-2.77,v-.05,v+.05,0,1.52)
    if i==5:
        continue
    for z in (.32,1.14):
        B.box('Fence','ISGL_Walnut',-2.85,-2.79,v+.05,v+1.49,z,z+.084)
    for j in range(11):
        a=v+.062+j*.13
        B.box('Fence','ISGL_Oak',-2.87,-2.85,a,a+.095,.08,1.19)
B.commit_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
