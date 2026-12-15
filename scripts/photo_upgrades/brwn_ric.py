"""Blender 5.3.1 -b BASE -P brwn_ric.py -- OUTPUT"""
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

source = Path(bpy.data.filepath)
out = Path(sys.argv[-1]).resolve()
assert source != out
assert hashlib.sha256(source.read_bytes()).hexdigest() == '526c755a9f2ebb13148d19468bf3a465d6d2cfc626826a1d57e4e8018f1d6b6a'
yaw = math.radians(.49207)
rot = Matrix.Rotation(yaw,3,'Z')
old = bpy.data.objects['Photographic revision 23']
col = old.users_collection[0]
bm = bmesh.new()
bm.from_mesh(old.data)
remove = set()
for v in bm.verts:
    x,y,z = rot.transposed() @ (old.matrix_world @ v.co)
    if 11.17 < x < 11.9 and 10.85 < y < 11.55 and z > 8.6117:
        remove.add(v)
assert len(remove)>80 and all(e.other_vert(v) in remove for v in remove for e in v.link_edges)
bmesh.ops.delete(bm, geom=list(remove), context='VERTS')
bm.to_mesh(old.data)
bm.free()
old.data.update()

def start(name):
    global mesh, bm
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for key in ('white_case','coal','steel','navy','sky','gold','paper','anodized'):
        mesh.materials.append(bpy.data.materials['Campus finish '+key])

def box(x,y,z,w,d,h,idx):
    vs = bmesh.ops.create_cube(bm,size=1)['verts']
    for v in vs:
        v.co = (x+w*v.co.x,y+d*v.co.y,z+h*v.co.z)
        for f in v.link_faces:
            f.material_index = idx

def tube(a,b,r,idx):
    v = Vector(b)-Vector(a)
    m = Matrix.Translation((Vector(a)+Vector(b))/2) @ v.to_track_quat('Z','Y').to_matrix().to_4x4()
    vs = bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=r,radius2=r,depth=v.length,matrix=m)['verts']
    for vert in vs:
        for f in vert.link_faces:
            f.material_index = idx

def place(name,location,key,role):
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    ob = bpy.data.objects.new(name,mesh)
    col.objects.link(ob)
    ob.location = rot @ Vector(location)
    ob.rotation_euler.z = yaw
    ob['campus_id'] = 'brown_laboratory_of_chemistry/3154/'+key
    ob['campus_role'],ob['campus_action'] = role,'inspect'
    return ob

# Interpret the Olympus station photographed by the Purdue RIC.
start('RIC microscope')
box(0,0,.037,.296,.448,.074,0)
box(0,.145,.249,.141,.13,.36,0)
box(0,.138,.301,.147,.14,.079,3)
box(0,-.053,.22,.292,.245,.028,1)
tube((0,-.052,.074),(0,-.052,.208),.049,1)
box(0,.008,.417,.174,.35,.095,0)
tube((0,-.085,.328),(0,-.085,.373),.064,1)
for i in range(5):
    a=math.tau*i/5
    x,y=.035*math.cos(a),-.085+.035*math.sin(a)
    tube((x,y,.332),(x,y,.266),.012,2)
    tube((x,y,.27),(x,y,.261),.013,5)
for sign in (-1,1):
    tube((.06*sign,.104,.139),(.134*sign,.104,.139),.052,1)
    tube((.134*sign,.104,.139),(.148*sign,.104,.139),.027,2)
    tube((sign*.036,-.069,.48),(sign*.036,-.163,.567),.029,1)
    tube((sign*.036,-.163,.567),(sign*.036,-.185,.587),.033,1)
tube((0,-.063,.461),(0,-.063,.529),.068,0)
tube((0,.046,.46),(0,.046,.629),.042,1)
tube((0,.046,.625),(0,.046,.688),.079,1)
tube((0,.046,.64),(0,.046,.653),.08,5)
box(.165,.095,.432,.18,.116,.12,1)
for i in range(5):
    box(.213+i*.012,.095,.432,.005,.13,.129,2)
tube((.307,.113,.49),(.307,.113,.437),.005,1)
for sign in (-1,1):
    tube((sign*.036,-.185,.587),(sign*.036,-.196,.598),.034,1)
    tube((sign*.036,-.196,.598),(sign*.036,-.197,.599),.023,3)
for i in range(12):
    a,b=math.pi*i/12,math.pi*(i+1)/12
    tube((.17+.137*math.cos(a),.113,.49+.179*math.sin(a)),
         (.17+.137*math.cos(b),.113,.49+.179*math.sin(b)),.005,1)
place('BRWN_3154_Olympus',(11.42,11.16,8.6115),'microscope','equipment')

# Room identity and listings follow Purdue's directory. Graphic design and mounting are inferred.
start('RIC directory')
box(0,0,0,2.05,.06,1.13,2)
box(0,-.034,0,1.99,.014,1.07,3)
box(0,-.043,.285,1.94,.005,.013,5)
for i in range(3):
    x=(i-1)*.62
    box(x,-.045,-.111,.56,.009,.64,6)
    box(x,-.051,.142,.52,.005,.092,(7,3,4)[i])
    box(x,-.053,-.369,.48,.005,.041,5)
board=place('BRWN_3154_Directory',(11.59,1.518,9.257),'directory','information')
labels = [('3154   /   RESEARCH INSTRUMENTATION CENTER',0,.403,.072),
                                  ('MICROSCOPY',-.62,.141,.049),('SPECTROSCOPY',0,.141,.049),
                                  ('IMAGING',.62,.141,.049)]
for i,lines in enumerate([('Olympus','Fluorescence','Cypher ES','Dimension Icon'),
                          ('Cary','UV-Vis-NIR','Edinburgh','Fluorometer'),
                          ('Syngene','GeneGnome','XRQ-NPC','Imager')]):
    labels.extend((line,(i-1)*.62,.028-.09*j,.043) for j,line in enumerate(lines))
for i,(label,x,z,size) in enumerate(labels):
    data=bpy.data.curves.new('RIC lettering','FONT')
    data.body=label
    data.size=size
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.materials.append(mesh.materials[6 if i<4 else 3])
    ob=bpy.data.objects.new(f'BRWN_3154_Label_{i}',data)
    col.objects.link(ob)
    ob.parent=board
    ob.location=(x,-.057,z)
    ob.rotation_euler.x=math.pi/2
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
for ob in board.children:
    ob.select_set(True)
bpy.context.view_layer.objects.active=board.children[0]
bpy.ops.object.join()
bpy.context.view_layer.objects.active.name='BRWN_3154_Lettering'
bpy.ops.object.select_all(action='DESELECT')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
