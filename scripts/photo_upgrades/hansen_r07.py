import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Matrix, Vector
frame=Matrix.Translation((9,2,0)) @ Matrix.Rotation(math.radians(-1.2814),4,'Z')
furn=bpy.data.objects['HANS_Int_Labs_Furnishings']
bm=bmesh.new()
bm.from_mesh(furn.data)
inv=frame.inverted() @ furn.matrix_world
coords={v:inv@v.co for v in bm.verts}

def place(name,data,pos):
    obj=bpy.data.objects.new('Hansen • '+name,data)
    furn.users_collection[0].objects.link(obj)
    obj.matrix_world=frame @ Matrix.Translation(pos)
    return obj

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

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '9f06d5724d0ac3205ba5709cd94030096972f58227d67a739a0989e09e896576'

# Keep each original chair in place with a pivot at the cushion.
removed=set()
for side,y in [('south',10.82),('north',14.38)]:
    for i in range(6):
        x=6.2+1.12*i
        group={v for v,(u,w,h) in coords.items() if abs(u-x)<.33 and abs(w-y)<.33 and .03<h<.97}
        assert len(group)==380 and all(e.other_vert(v) in group for v in group for e in v.link_edges)
        removed.update(group)
        if not i:
            verts=sorted(group,key=lambda v:v.index)
            indices={v:k for k,v in enumerate(verts)}
            faces=sorted({f for v in verts for f in v.link_faces},key=lambda f:f.index)
            seat=bpy.data.meshes.new('Hansen meeting chair '+side)
            seat.from_pydata([coords[v]-Vector((x,y,.495)) for v in verts],[],[[indices[v] for v in f.verts] for f in faces])
            for mat in furn.data.materials:
                seat.materials.append(mat)
            for poly,f in zip(seat.polygons,faces):
                poly.material_index=f.material_index
                poly.use_smooth=f.smooth
        obj=place(f'Meeting chair {side} {i+1}',seat,(x,y,.495))
        obj['campus_id']=f'hansen/meeting/{side}-{i+1}'
        obj['campus_role'],obj['campus_action']='seat','sit'

# Seat the notebooks on the top and join their displays to the hinge.
for v,(x,y,z) in coords.items():
    if 6.19<x<12.81 and 11.74<y<12.04 and .783<z<1.03:
        v.co.z-=.004 if z<.803 else .006
        if 11.99<y<11.999 and z>.81:
            v.co+=inv.to_3x3().inverted() @ Vector((0,.002,0))
bmesh.ops.delete(bm,geom=list(removed),context='VERTS')
bm.to_mesh(furn.data)
bm.clear()

# Projector throw towards the existing west screen. Keep clear of both diffusers.
box(9.4,12.6,3.12,.22,.22,.06,steel)
box(9.4,12.6,2.90,.046,.046,.38,black)
box(9.4,12.6,2.65,.31,.43,.12,stone)
box(9.4,12.6,2.588,.29,.41,.01,black)
for i in range(8):
    box(9.30+i*.028,12.384,2.65,.013,.004,.068,black)
for x,r,depth,mat in [(9.226,.051,.038,black),(9.205,.039,.005,screen)]:
    part=bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=r,radius2=r,depth=depth,
        matrix=Matrix.Translation((x,12.69,2.65)) @ Matrix.Rotation(math.pi/2,4,'Y'))
    for v in part['verts']:
        for f in v.link_faces:
            f.material_index=mat
batch('Meeting projector',(9.4,12.6,3.15))
for x in (7.35,9.55,11.75):
    box(x,12.6,.784,.46,.19,.008,steel)
    box(x,12.6,.789,.43,.16,.002,black)
    for j in (-1,1):
        box(x+j*.13,12.6,.792,.041,.036,.004,steel)
        box(x+j*.13,12.6,.7945,.022,.018,.001,black)
    box(x,12.6,.791,.13,.024,.002,gold)
batch('Meeting table connections',(9.55,12.6,.78))

# Replace the unsupported Seminar 105 legend on the existing directory.
box(7.74,4.4,1.95,.02,3.91,1.67,black)
for z in (1.16,2.37,2.74):
    box(7.751,4.4,z,.002,3.80,.014,gold)
batch('Directory face',(7.73,4.4,1.95))
for body,z,size in [('HANSEN LIFE SCIENCES',2.55,.196),('01     MAIN LOBBY     /     LAB 105     /     OFFICE 105A',2.12,.119),
                    ('03     CONFERENCE ROOM 326A',1.77,.129),('PURDUE INSTITUTE FOR CANCER RESEARCH',1.39,.105)]:
    font=bpy.data.curves.new(body,'FONT')
    font.body,font.size,font.extrude=body,size,.001
    font.align_x,font.align_y='CENTER','CENTER'
    font.materials.append(bpy.data.materials['HANS_Monument_Gold' if z>2.3 or z<1.5 else 'HANS_Limestone'])
    label=place(body,font,(7.753,4.4,z))
    label.matrix_world=label.matrix_world @ Matrix.Rotation(math.pi/2,4,'Z') @ Matrix.Rotation(math.pi/2,4,'X')
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
