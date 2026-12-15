"""Open reviewed Grissom Hall and run with -- OUTPUT. No source photos are embedded."""
import hashlib
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

src=Path(bpy.data.filepath)
out=Path(sys.argv[-1]).resolve()
assert src!=out and hashlib.sha256(src.read_bytes()).hexdigest()=='c5bcf2172ec6bb6bf35a141b2d6eefade941f7a903bd94c72ebb8e91c40f9cf4'
col=bpy.data.collections['Asset_grissom_hall_01fd0e0']
yaw=math.radians(.612)
origin=Vector((218.3422,-138.2622,0))
palette=[]
for name,hexcode in [('ink','202835'),('cloud','ebf5f4'),('aqua','81cfd5'),('lake','4896b1'),
                     ('jade','247375'),('indigo','203b66'),('mist','bddde4'),('blue','305883'),
                     ('sepia','ae714c'),('sand','dda77b'),('copper','89553a'),('cream','ffe2be')]:
    m=bpy.data.materials.new('GRIS Print '+name)
    m.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(hexcode))+(1,)
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
    palette.append(m)


def graphic(name,key,location,angle):
    mesh=bpy.data.meshes.new(name)
    for m in palette:
        mesh.materials.append(m)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    for f,c in zip(mesh.polygons,inks):
        f.material_index=c
    ob=bpy.data.objects.new(name,mesh)
    col.objects.link(ob)
    ob.location=origin+Matrix.Rotation(yaw,3,'Z') @ Vector(location)
    ob.rotation_euler.z=yaw+angle
    ob['campus_id']='grissom_hall_01fd0e0/'+key
    ob['campus_role'],ob['campus_action']='artwork','inspect'
    return ob


def polygon(points,c,depth):
    start=len(vertices)
    vertices.extend((x,-depth,z) for x,z in points)
    faces.append(list(range(start,len(vertices))))
    inks.append(c)


def oval(x,z,w,h,c,depth):
    polygon([(x+w*math.cos(i*math.tau/32),z+h*math.sin(i*math.tau/32)) for i in range(32)],c,depth)


def lettering(parent,body,x,z,height,color=0):
    curve=bpy.data.curves.new(body,'FONT')
    curve.body=body
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.size=height
    curve.extrude=.003
    curve.materials.append(palette[color])
    ob=bpy.data.objects.new('GRIS '+body,curve)
    col.objects.link(ob)
    ob.parent=parent
    ob.location=(x,-.037,z)
    ob.rotation_euler.x=math.pi/2
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.convert(target='MESH')


def band(width,height,colors):
    polygon([(-width,0),(width,0),(width,height),(-width,height)],colors[0],0)
    for i,c in enumerate(colors[1:]):
        points=[(-width,0),(width,0)]
        for j in range(49):
            u=1-j/24
            z=height*(.64-.115*i+.16*math.sin(u*2.34+.42*i))
            points.append((u*width,z))
        polygon(points,c,.001*(i+1))


vertices,faces,inks=[],[],[]
band(3.01,2.81,[1,6,2,6,1])
sign=graphic('GRIS Tompkins entrance','tompkins',(25.68,14.842,.19),0)
lettering(sign,'Tompkins Learning Center',.13,1.53,.365)
# An original illustrated group in the blue wave palette. Portraits are fictional.
vertices,faces,inks=[],[],[]
band(6.14,2.89,[6,2,3,4,7,5])
for i,(x,z,r) in enumerate([(-5.4,2.08,.54),(-4.27,1.87,.52),(-3.14,1.65,.49),
                              (3.03,1.62,.47),(4.19,1.98,.54),(5.38,2.07,.52),
                              (-4.87,.84,.46),(-3.74,.70,.45),(3.61,.78,.49),(4.86,.75,.47)]):
    layer=.008+i*.0024
    skin=(8,9,10,9,8,10,9,10,8,9)[i]
    oval(x,z+.05,r*1.04,r*1.31,0,layer)
    if i in (2,4,7):
        oval(x,z-.22*r,r*1.05,r*1.52,0,layer+.0001)
    if i in (0,5,8):
        for k in range(7):
            a=k*math.pi/6
            oval(x+.78*r*math.cos(a),z+.93*r*math.sin(a),r*.31,r*.35,0,layer+.0002)
    polygon([(x-r*1.25,max(.005,z-2.29*r)),(x+r*1.25,max(.005,z-2.29*r)),
             (x+r*.81,z-r*1.22),(x+.25*r,z-.94*r),(x-.25*r,z-.94*r),(x-r*.81,z-r*1.22)],(1,5,3)[i%3],layer+.0003)
    oval(x,z-.04,r*.87,r*1.08,skin,layer+.0006)
    oval(x-.12*r,z+.76*r,.8*r,.39*r,0,layer+.0009)
    for side in (-1,1):
        ex=x+side*.36*r
        if i%3==1:
            oval(ex,z,.309*r,.227*r,0,layer+.001)
            oval(ex,z,.268*r,.187*r,skin,layer+.0012)
        oval(ex,z,.105*r,.058*r,0,layer+.0014)
        oval(ex,z+.26*r,.19*r,.037*r,0,layer+.0014)
    polygon([(x-.23*r,z-.48*r),(x+.23*r,z-.48*r),(x+.108*r,z-.58*r),(x-.108*r,z-.58*r)],11,layer+.0015)
# Smaller student groups and an award plaque occupy the lower center.
for i,x in enumerate((-1.73,-1.27,-.81,.81,1.27,1.73)):
    z=.91 if i%2 else 1.04
    oval(x,z,.209,.262,0,.011)
    oval(x,z-.039,.163,.207,8+i%3,.012)
    polygon([(x-.225,.28),(x+.225,.28),(x+.186,z-.23),(x,z-.16),(x-.186,z-.23)],(5,6,3)[i%3],.013)
polygon([(-.385,.28),(.385,.28),(.385,1.1),(-.385,1.1)],0,.014)
oval(0,.826,.194,.194,9,.016)
for j in range(3):
    polygon([(-.24,.42+j*.061),(.24,.42+j*.061),(.24,.44+j*.061),(-.24,.44+j*.061)],11,.016)
wall=graphic('GRIS IE student wall','student-wall',(6.64,11.589,.19),math.pi)
lettering(wall,'School of',0,2.23,.31)
lettering(wall,'INDUSTRIAL ENGINEERING',0,1.82,.337)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
