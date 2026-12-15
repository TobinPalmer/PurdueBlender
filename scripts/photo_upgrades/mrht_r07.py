"""Marriott Hall after the Boiler Bistro review. Refit the Lavazza display."""
from pathlib import Path
from math import cos, sin, tau
import hashlib
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'd3ec6c43b9d81b0bb2b9022ae92adc5661751991ab45d33c1c970888bfec0a7f'
asset = bpy.data.collections['Asset_marriot_hall_7cd3eb5']
origin = Vector((-280.5,-311,0))
rot = Matrix.Rotation(.0040579,3,'Z')
inv = rot.inverted()
def solid(bottom,top,mat):
    i,n = len(verts),len(bottom)
    verts.extend(bottom+top)
    faces.extend([tuple(reversed(range(i,i+n))),tuple(range(i+n,i+2*n))])
    for j in range(n):
        k = (j+1)%n
        faces.append((i+j,i+k,i+k+n,i+j+n))
    materials.extend([mat]*(n+2))


def box(x,y,z,w,d,h,mat):
    def ring(t):
        return [(x+a*w/2,y+b*d/2,t) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    solid(ring(z-h/2),ring(z+h/2),mat)


def drum(x,y,z,r,h,mat,top=None):
    def ring(t,radius):
        return [(x+radius*cos(i*tau/16),y+radius*sin(i*tau/16),t) for i in range(16)]
    solid(ring(z,r),ring(z+h,top or r),mat)


def finish(label,pivot):
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata([rot @ (Vector(v)-Vector(pivot)) for v in verts],[],faces)
    palette = list(dict.fromkeys(materials))
    for mat in palette:
        mesh.materials.append(bpy.data.materials['MRRT_'+mat])
    for f,mat in zip(mesh.polygons,materials):
        f.material_index = palette.index(mat)
    mesh.update()
    ob = bpy.data.objects.new(label,mesh)
    asset.objects.link(ob)
    ob.parent = root
    ob.location = origin + rot @ Vector(pivot)
    verts.clear()
    faces.clear()
    materials.clear()
    return ob

root=bpy.data.objects['AssetRoot_marriot_hall_7cd3eb5']
verts,faces,materials=[],[],[]
obj=bpy.data.objects['MRRT_Interior_Atrium']
bm=bmesh.new()
bm.from_mesh(obj.data)
old=[]
for v in bm.verts:
    x,y,z=inv@(obj.matrix_world@v.co-origin)
    if 13.79<x<16.41 and -19.81<y<-18.69 and z<1.49:
        old.append(v)
assert len(old)==56 and all(e.other_vert(v) in old for v in old for e in v.link_edges)
bmesh.ops.delete(bm,geom=old,context='VERTS')
bm.to_mesh(obj.data)
bm.free()
obj.data.update()

# Counter profile derived from CSO photograph 09. Use a thin curved sheet,
# with narrow stainless end hoops instead of the former solid glass block.
glass=bpy.data.materials.new('MRRT_DisplayGlazing')
glass.use_nodes=True
nt=glass.node_tree
nt.nodes.clear()
mix=nt.nodes.new('ShaderNodeMixShader')
clear=nt.nodes.new('ShaderNodeBsdfTransparent')
clear.inputs[0].default_value=(.91,.96,.97,1)
spec=nt.nodes.new('ShaderNodeBsdfAnisotropic')
spec.inputs['Roughness'].default_value=.09
for i,node in enumerate((nt.nodes.new('ShaderNodeFresnel'),clear,spec)):
    nt.links.new(node.outputs[0],mix.inputs[i])
nt.links.new(mix.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
dark,metal,white='Black_Metal','Stainless','Porcelain_White'
box(15.1,-19.25,.186,2.36,.83,.24,dark)
box(15.1,-19.25,.415,2.60,1.1,.221,metal)
box(15.1,-19.807,.454,2.57,.019,.038,dark)
for j in range(18):
    box(14.01+j*.045,-19.804,.37,.018,.015,.065,dark)
profile=[(-19.76,.526)]+[(-18.99-.77*cos(j*tau/72),.793+.77*sin(j*tau/72)) for j in range(19)]+[(-18.75,1.563)]
for x in (13.858,15.1,16.342):
    for (a,b),(c,d) in zip(profile,profile[1:]):
        length=((a-c)**2+(b-d)**2)**.5
        dy,dz=(d-b)*.021/length,(a-c)*.021/length
        def edge(x):
            return [(x,a+dy,b+dz),(x,c+dy,d+dz),(x,c-dy,d-dz),(x,a-dy,b-dz)]
        solid(edge(x-.025),edge(x+.025),metal)
    box(x,-18.764,1.04,.044,.042,1.04,metal)
for a,b in zip(profile,profile[1:]):
    i=len(verts)
    verts.extend([(13.858,*a),(16.342,*a),(16.342,*b),(13.858,*b)])
    faces.append((i,i+1,i+2,i+3))
    materials.append('DisplayGlazing')
for x in (13.859,16.341):
    i=len(verts)
    verts.extend([(x,*p) for p in profile]+[(x,-18.75,.526)])
    faces.append(tuple(range(i,len(verts))))
    materials.append('DisplayGlazing')
for j,(y,z,depth) in enumerate(((-19.25,.544,.906),(-19.23,.872,.83),(-19.14,1.213,.62))):
    box(15.1,y,z,2.47,depth,.032,metal)
    box(15.1,y-depth/2,z,2.45,.022,.038,white)
    for k in range(6):
        x=14.114+k*.394
        box(x,y,z+.026,.361,depth-.07,.019,'Wood_Walnut')
        box(x,y-depth/2-.017,z+.037,.115,.01,.064,white)
        for m in range(2):
            for n in range(2):
                u,v=x-.079+.158*m,y-.104+.208*n
                if j==0:
                    drum(u,v,z+.036,.048,.153,('Drink_Green','Drink_Orange','Drink_Blue')[k%3])
                    drum(u,v,z+.189,.048,.033,white,.024)
                    drum(u,v,z+.222,.024,.022,dark)
                elif j==1:
                    drum(u,v,z+.036,.057,.094,'Wood_Maple_Block',.068)
                    drum(u,v,z+.13,.071,.034,'Wood_Espresso',.058)
                else:
                    drum(u,v,z+.036,.065,.038,'Wood_Maple_Block')
                    drum(u,v,z+.074,.061,.012,white)
                    drum(u,v,z+.086,.059,.034,'Wood_Espresso',.053)
case=finish('MRRT Lavazza curved pastry display',(15.1,-19.25,.066))
case['campus_id']='marriott/lavazza/case'
case['campus_action'],case['campus_role']='inspect','equipment'

# Plate and prep stations on the existing stainless undershelves.
for y in (-7.2,-3,1.2):
    for x in (-16.16,-15.52,-14.82):
        for j in range(7):
            drum(x,y,.28+j*.033,.122,.033,white,.154)
    for x in (-16.42,-16.05):
        drum(x,y,.93,.093,.025,metal)
        drum(x,y,.955,.095,.15,metal,.164)
        drum(x,y,1.105,.15,.006,dark)
        for j in range(4):
            drum(x-.066+.044*j,y,1.11,.012,.218,'Wood_Maple_Block')
    for j in range(5):
        box(-13.88,y,.303+j*.041,.72,.56,.046,metal)
        box(-13.88,y,.326+j*.041,.67,.51,.006,dark)
finish('MRRT Production kitchen tableware',(-15,-3,.28))

# The photograph shows a lit case and a small red cup medallion on the
# white pier. Use original geometry and plain type for the coffee sign.
lamp=bpy.data.materials.new('MRRT_CaseLamp')
lamp.use_nodes=True
bsdf=lamp.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Emission Color'].default_value=(1,.82,.54,1)
bsdf.inputs['Emission Strength'].default_value=3
for n,(y,z) in enumerate(((-19.57,.853),(-19.39,1.194),(-19.05,1.531))):
    box(15.1,y,z,2.36,.029,.012,'CaseLamp')
    light=bpy.data.lights.new(f'Pastry shelf {n+1}','AREA')
    light.shape='RECTANGLE'
    light.size,light.size_y,light.energy=2.25,.045,8
    light.color=(1,.84,.63)
    ob=bpy.data.objects.new(light.name,light)
    asset.objects.link(ob)
    ob.parent=root
    ob.location=origin+rot@Vector((15.1,y,z-.014))
finish('MRRT Shelf strips',(15.1,-19.3,.83))
for j,(x,y,z,r,mat) in enumerate(((12.935,-24.155,2.167,.184,'Lavazza_Red'),(12.935,-24.169,2.167,.146,white))):
    drum(0,0,0,r,.015,mat)
    ob=finish('MRRT Pier medallion '+str(j),(0,0,0))
    ob.location=origin+rot@Vector((x,y,z))
    ob.rotation_euler=(rot@Matrix.Rotation(tau/4,3,'X')).to_euler()
box(12.935,-24.19,2.146,.129,.017,.097,'Lavazza_Red')
box(12.935,-24.19,2.084,.195,.017,.013,'Lavazza_Red')
box(13.015,-24.19,2.155,.041,.017,.045,'Lavazza_Red')
box(12.935,-24.15,1.744,.535,.023,.017,'Lavazza_Red')
finish('MRRT Coffee cup relief',(12.935,-24.14,2.167))
for body,z,size,mat in [('Espression',1.874,.155,'Wood_Espresso'),('LAVAZZA',1.65,.086,'Lavazza_Red')]:
    data=bpy.data.curves.new(body,'FONT')
    data.body=body
    data.size=size
    data.align_x=data.align_y='CENTER'
    data.extrude=.006
    data.materials.append(bpy.data.materials['MRRT_'+mat])
    temp=bpy.data.objects.new(body,data)
    asset.objects.link(temp)
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(temp,do_unlink=True)
    bpy.data.curves.remove(data)
    ob=bpy.data.objects.new('MRRT pier '+body,mesh)
    asset.objects.link(ob)
    ob.parent=root
    ob.location=origin+rot@Vector((12.935,-24.146,z))
    ob.rotation_euler=(rot@Matrix.Rotation(tau/4,3,'X')).to_euler()

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
