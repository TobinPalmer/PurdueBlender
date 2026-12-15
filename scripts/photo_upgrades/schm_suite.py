"""Blender 5.3.1 -b Schleman baseline -P schm_suite.py -- OUTPUT"""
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
assert hashlib.sha256(source.read_bytes()).hexdigest() == '1e0dcc0bf6c38b2993188dd3c594c7ba8611cad3a7f8820570c15b98fa516c29'
angle = math.radians(1.2786)
frame = Matrix.Rotation(angle,3,'Z')
origin = Vector((-127.8054,-176.7655,0))
col = bpy.data.collections['Asset_'+source.stem]
palette=[]
for name,color in [('ivory','eeeae4'),('wine','9c433b'),('ink','352e32'),('satin','9ea2a5'),
                   ('ochre','da822d'),('olive','787239'),('marble','b0a697'),('leaf','325940'),
                   ('tip','6a9042'),('violet','714aa8'),('paper','fffcf0')]:
    m=bpy.data.materials.new('SCHM Reception '+name)
    m.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(color))+(1,)
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Roughness'].default_value=.58
    if name=='satin':
        shader.inputs['Metallic'].default_value=.68
    palette.append(m)


def primitive(verts,idx):
    for v in verts:
        for f in v.link_faces:
            f.material_index=idx


def box(x,y,z,w,d,h,idx):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    primitive(bmesh.ops.create_cube(bm,size=1,matrix=m)['verts'],idx)


def cone(x,y,z,r1,r2,h,idx,front=False):
    m=Matrix.Translation((x,y,z))
    if front:
        m @= Matrix.Rotation(math.pi/2,4,'X')
    primitive(bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=r1,radius2=r2,depth=h,matrix=m)['verts'],idx)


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


# Freestanding banner in Purdue Student Legal Services' anniversary photograph.
bm=bmesh.new()
box(0,0,.061,.902,.14,.092,3)
for x in (-.298,.298):
    box(x,0,.008,.059,.34,.016,2)
box(0,.032,1.112,.021,.022,2.02,3)
box(0,0,1.097,.837,.01,2.01,0)
box(0,0,2.112,.881,.034,.027,3)
box(0,-.009,1.831,.65,.007,.206,1)
box(0,-.009,1.548,.65,.007,.355,2)
for j in range(3):
    for i in range(2):
        x,z=(i-.5)*.31,1.047-j*.333
        cone(x,-.01,z,.127,.127,.006,(1,4,5,2,4,2)[j*2+i],True)
        if i==1 and j==0:
            box(x,-.016,z-.02,.115,.006,.102,10)
            for side in (-1,1):
                m=Matrix.Translation((x+side*.04,-.016,z+.049))@Matrix.Rotation(side*.63,4,'Y')@Matrix.Diagonal((.112,.006,.018,1))
                primitive(bmesh.ops.create_cube(bm,size=1,matrix=m)['verts'],10)
            box(x,-.021,z-.046,.032,.005,.053,4)
            continue
        if j==1:
            for side in (-1,1):
                cone(x+side*.045,-.017,z+.03,.03,.03,.006,10,True)
                box(x+side*.045,-.017,z-.033,.062,.006,.052,10)
            continue
        if i==1:
            box(x,-.016,z,.019,.006,.139,10)
            box(x,-.016,z+.05,.112,.006,.053,10)
            box(x,-.016,z-.081,.144,.006,.012,10)
            continue
        box(x,-.015,z-.074,.11,.003,.012,10)
        box(x,-.015,z-.018,.015,.003,.106,10)
        box(x,-.015,z+.035,.153,.003,.012,10)
        for s in (-1,1):
            box(x+s*.064,-.015,z+.006,.008,.003,.047,10)
            box(x+s*.064,-.015,z-.019,.05,.003,.01,10)
banner=install('SCHM_207_Student_Legal_Services',(3.036,1.74,4.464))
banner.rotation_euler.z+=.22
banner['campus_id']='schleman_hall_schm_ad4b05b/207/sls'
banner['campus_action'],banner['campus_role']='inspect','information'
text(banner,'STUDENT',0,1.83,.119,0)
text(banner,'LEGAL',0,1.55,.186,0)
text(banner,'S E R V I C E S',0,1.291,.076,2)
# Recessed desk signage is hard to see on approach. Identify the shared suite outside.
bm=bmesh.new()
box(0,0,0,.54,.033,.32,2)
box(0,-.018,.111,.50,.006,.047,4)
marker=install('SCHM_207_Hall_Sign',(1.646,1.78,5.96))
marker.rotation_euler.z-=math.pi/2
marker['campus_id']='schleman_hall_schm_ad4b05b/207/plaque'
marker['campus_action'],marker['campus_role']='inspect','information'
text(marker,'207',0,.029,.079,10,-.021)
text(marker,'Dean of Students',0,-.049,.038,10,-.021)
text(marker,'Student Legal Services',0,-.105,.033,10,-.021)
# Flower planter seen to the left of the Oval Drive entrance. Clear the stepped threshold.
bm=bmesh.new()
cone(0,0,.03,.186,.186,.06,6)
cone(0,0,.238,.177,.268,.366,6)
cone(0,0,.431,.277,.277,.051,6)
cone(0,0,.459,.243,.243,.008,2)
for k in range(36):
    a=k*2.39996
    r=.11+.155*((k*7)%11)/10
    z=.53+.22*(1-r/.28)
    x,y=r*math.cos(a),r*math.sin(a)
    m=Matrix.Translation((x*.62,y*.62,(.466+z)/2)) @ Matrix.Rotation(a,4,'Z') @ Matrix.Rotation(.94,4,'Y') @ Matrix.Diagonal((.042,.063,.148,1))
    primitive(bmesh.ops.create_uvsphere(bm,u_segments=8,v_segments=5,radius=1,matrix=m)['verts'],7+k%2)
    if k%3:
        m=Matrix.Translation((x,y,z))
        primitive(bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.048,matrix=m)['verts'],9 if k%4 else 10)
install('SCHM_Oval_Planter',(10.66,10.14,0))
bpy.ops.object.select_all(action='DESELECT')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
