"""Blender 5.3.1, Schleman suite review to Room 112 seminar setup."""
import hashlib
import math
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

source = Path(bpy.data.filepath)
out = Path(sys.argv[-1]).resolve()
assert source != out
assert hashlib.sha256(source.read_bytes()).hexdigest() == '4ff6a9af17243393a45a69c4da0e01df3dde2191706cef3f916f5e66fcc2c248'
angle = math.radians(1.2786)
frame = Matrix.Rotation(angle,3,'Z')
origin = Vector((-127.8054,-176.7655,0))
col = bpy.data.objects["SCHM_Interior_Floor1_Level"].users_collection[0]

# Pull the contoured seats out of the architectural batch. Use the original
# builder coordinates and keep the aisle, desk and seat locations unchanged.
floor = bpy.data.objects['SCHM_Interior_Floor1_Level']
bm = bmesh.new()
bm.from_mesh(floor.data)
bm.verts.index_update()
local = [frame.transposed()@(floor.matrix_world@v.co-origin) for v in bm.verts]
remove = []
seat = None
for row in range(4):
    for column in range(4):
        u = -.4+column*11.3/3
        v = -26.404+1.25+row*8.728/3-.58
        center = Vector((u,v,.939))
        group = {pt for pt in bm.verts if abs(local[pt.index].x-u)<.265
                 and abs(local[pt.index].y-v)<.33 and .456<local[pt.index].z<1.48}
        assert len(group)>150 and all(e.other_vert(pt) in group for pt in group for e in pt.link_edges), (row,column,len(group))
        remove.extend(group)
        if seat is None:
            seat = bpy.data.meshes.new('SCHM 112 contoured chair')
            verts = sorted(group,key=lambda pt:pt.index)
            ids = {pt:i for i,pt in enumerate(verts)}
            faces = [f for f in bm.faces if f.verts[0] in group]
            seat.from_pydata([local[pt.index]-center for pt in verts],[],[[ids[pt] for pt in f.verts] for f in faces])
            for material in floor.data.materials:
                seat.materials.append(material)
            for poly,face in zip(seat.polygons,faces):
                poly.material_index = face.material_index
                poly.use_smooth = face.smooth
            seat.update()
            n = len(group)
        assert len(group)==n
        code = 'DCBA'[row]+str(column+1)
        chair = bpy.data.objects.new('SCHM 112 Chair '+code,seat)
        col.objects.link(chair)
        chair.location = origin+frame@center
        chair.rotation_euler.z = angle+math.pi
        if row==0 and column==0:
            seat.transform(Matrix.Rotation(math.pi,4,'Z'))
        chair['campus_id'] = 'schleman_hall_schm_ad4b05b/112/seat-'+code
        chair['campus_action'],chair['campus_role'] = 'sit','seat'
bmesh.ops.delete(bm,geom=remove,context='VERTS')
bm.to_mesh(floor.data)
bm.free()
floor.data.update()
palette = [bpy.data.materials['SCHM_'+m] for m in
           ('Black_Iron','Whiteboard','Purdue_Brass_Gold','Brushed_Aluminum','Seat_Charcoal','Wood_Walnut')]
def primitive(verts,idx):
    for v in verts:
        for f in v.link_faces:
            f.material_index=idx


def box(x,y,z,w,d,h,idx):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    primitive(bmesh.ops.create_cube(bm,size=1,matrix=m)['verts'],idx)


def install(name,where):
    mesh=bpy.data.meshes.new(name)
    for m in palette:
        mesh.materials.append(m)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    col.objects.link(ob)
    ob.location=origin+frame@Vector(where)
    ob.rotation_euler.z=angle
    return ob


def text(parent,body,x,z,size,idx,y=-.018):
    data=bpy.data.curves.new(body,'FONT')
    data.body=body
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.size=size
    data.materials.append(palette[idx])
    ob=bpy.data.objects.new('SCHM '+body,data)
    col.objects.link(ob)
    ob.parent=parent
    ob.location=(x,y,z)
    ob.rotation_euler.x=math.pi/2
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.convert(target='MESH')


# Reversible seminar dressing for the existing 2.70 m roller and projector.
# Based on the MCAP event listing. No speaker or date implied.
for name,rgb in [('ground',(.022,.021,.019)),('gold',(.62,.49,.28)),('white',(.92,.91,.88))]:
    m=bpy.data.materials.new('SCHM 112 slide '+name)
    m.diffuse_color=(*rgb,1)
    bsdf=m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=(*rgb,1)
    bsdf.inputs['Emission Color'].default_value=(*rgb,1)
    bsdf.inputs['Emission Strength'].default_value=.65
    palette.append(m)
bm=bmesh.new()
box(0,0,0,2.62,.012,1.49,0)
box(0,-.009,0,2.54,.008,1.43,6)
box(0,-.016,.47,2.03,.003,.014,7)
box(0,-.016,-.43,2.03,.003,.014,7)
box(0,0,-.749,2.664,.033,.033,3)
screen=install('SCHM 112 Seminar screen',(5.25,-14.51,2.148))
screen['campus_id']='schleman_hall_schm_ad4b05b/112/screen'
screen['campus_action'],screen['campus_role']='inspect','information'
text(screen,'M C A P',0,.294,.144,7)
text(screen,'WORK IN PROGRESS',0,.016,.174,8)
text(screen,'S E R I E S',0,-.244,.10,7)
text(screen,'SCHLEMAN HALL    /    112',0,-.553,.063,8)

# Session materials on selected desktops. Leave clear places for laptops.
bm=bmesh.new()
for row,column in ((0,1),(1,0),(1,2),(2,2),(3,1),(3,3)):
    u=-.4+column*11.3/3
    v=-26.404+1.25+row*8.728/3
    box(u,v,1.231,.284,.225,.018,4)
    box(u,v,1.243,.269,.213,.006,1)
    box(u-.113,v,1.25,.015,.22,.009,0)
    box(u+.175,v,1.228,.012,.149,.012,0)
    box(u+.175,v+.064,1.231,.014,.037,.014,2)
    for line in range(6):
        box(u,v+.067-line*.021,1.2466,.186,.0016,.001,3)
install('SCHM 112 Seminar notebooks',(0,0,0))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
