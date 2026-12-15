import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Matrix, Vector
frame=Matrix.Translation((9,2,0)) @ Matrix.Rotation(math.radians(-1.2814),4,'Z')
furn=bpy.data.objects['HANS_Int_Labs_Furnishings']
bm=bmesh.new()
bm.from_mesh(furn.data)
inv=frame.inverted() @ furn.matrix_world
coords={v:inv@v.co for v in bm.verts}
chair={v for v,(x,y,z) in coords.items() if 10.82<x<11.47 and abs(y)<.32 and .03<z<.962}
equipment={v for v,(x,y,z) in coords.items() if 11.73<x<12.21 and abs(y)<.83 and .778<z<1.25}
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '9ecf27859a148883f99d179d4cddd645514f2bcda608a1416dd5214a790864f7'
assert len(chair)==380 and len(equipment)==56
for group in [chair,equipment]:
    assert all(e.other_vert(v) in group for v in group for e in v.link_edges)

# Keep the caster base, arms and original contoured seat intact. Pivot at seat height.
pivot=Vector((11.15,0,.495))
verts=sorted(chair,key=lambda v:v.index)
idx={v:i for i,v in enumerate(verts)}
faces=sorted({f for v in chair for f in v.link_faces},key=lambda f:f.index)
seat=bpy.data.meshes.new('Hansen reception chair')
seat.from_pydata([coords[v]-pivot for v in verts],[],[[idx[v] for v in f.verts] for f in faces])
for mat in furn.data.materials:
    seat.materials.append(mat)
for poly,face in zip(seat.polygons,faces):
    poly.material_index=face.material_index
    poly.use_smooth=face.smooth


def place(name,data,pos):
    obj=bpy.data.objects.new('Hansen • '+name,data)
    furn.users_collection[0].objects.link(obj)
    obj.matrix_world=frame @ Matrix.Translation(pos)
    return obj


obj=place('Reception chair',seat,(10.52,0,.495))
obj['campus_id']='hansen/lobby/reception-seat'
obj['campus_role'],obj['campus_action']='seat','sit'
bmesh.ops.delete(bm,geom=list(chair|equipment),context='VERTS')
bm.to_mesh(furn.data)
bm.clear()
black,steel,screen,gold,stone,wood=range(6)


def box(x,y,z,w,d,h,mat):
    matrix=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    part=bmesh.ops.create_cube(bm,size=1,matrix=matrix)
    for v in part['verts']:
        for face in v.link_faces:
            face.material_index=mat


def batch(name,pos):
    data=bpy.data.meshes.new(name)
    for suffix in ['Rubber_Black','Stainless_Steel','Monitor_Screen','Monument_Gold','Limestone','Wood_Walnut']:
        data.materials.append(bpy.data.materials['HANS_'+suffix])
    bmesh.ops.translate(bm,verts=list(bm.verts),vec=-Vector(pos))
    bm.to_mesh(data)
    bm.clear()
    return place(name,data,pos)


# Faces toward the staff side. Shared monitor geometry and individual origins.
box(0,0,.012,.202,.262,.024,black)
box(.041,0,.169,.034,.06,.29,steel)
box(-.009,0,.32,.064,.579,.355,black)
box(-.042,0,.32,.003,.549,.322,screen)
box(-.044,-.254,.151,.003,.013,.004,gold)
left=batch('Reception display A',(0,0,0))
left.matrix_world=frame @ Matrix.Translation((11.405,-.318,.775))
right=place('Reception display B',left.data,(11.405,.318,.775))
for i,display in enumerate([left,right]):
    display['fixture_group']='hansen/lobby/workstation'
    display['display_index']=i

box(11.024,0,.786,.172,.456,.022,black)
for row in range(5):
    for col in range(14):
        if row==0 and 3<=col<=9:
            continue
        box(10.965+row*.03,(col-6.5)*.031,.801,.024,.026,.009,steel)
box(10.965,-.015,.801,.024,.211,.009,steel)
box(11.032,-.338,.791,.102,.061,.032,black)
batch('Reception keyboard and mouse',(11.024,0,.775))
# The existing work surface had no support at its open end.
box(11.18,1.995,.374,.82,.067,.702,wood)
box(11.18,1.995,.012,.78,.055,.024,black)
batch('Worktop end panel',(11.18,1.995,0))

# An inset identification panel uses Purdue's name for the building.
box(12.674,0,.612,.052,2.048,.46,black)
for z in [.404,.82]:
    box(12.703,0,z,.006,2.01,.009,gold)
batch('Reception nameplate',(12.645,0,.612))
for body,z,size in [('HANSEN',.68,.204),('LIFE SCIENCES RESEARCH BUILDING',.516,.086)]:
    font=bpy.data.curves.new(body,'FONT')
    font.body,font.size,font.extrude=body,size,.004
    font.align_x,font.align_y='CENTER','CENTER'
    font.space_character=1.18
    font.materials.append(bpy.data.materials['HANS_Monument_Gold'])
    label=place(body,font,(12.706,0,z))
    label.matrix_world=label.matrix_world @ Matrix.Rotation(math.pi/2,4,'Z') @ Matrix.Rotation(math.pi/2,4,'X')
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
