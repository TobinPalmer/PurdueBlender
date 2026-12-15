"""Rework the Student Commons feature wall on Heine Pharmacy revision 05."""
import hashlib
from math import cos, sin, pi, hypot
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '463070cb24efdfb6413862273356e4ae5cbe758129b8508151dea910c20bc0f6'
root = bpy.data.objects['AssetRoot_heine_pharmacy']
asset = bpy.data.collections['Asset_heine_pharmacy']
wall = bpy.data.objects['RHPH_Floors2_3_CommonsAndClassrooms']
# Remove only the old sign stripes, metal edges, circles and charcoal panels.
bm = bmesh.new()
bm.from_mesh(wall.data)
old = [v for v in bm.verts if -8.31 < v.co.x < -2.69 and 1.35 < v.co.y < 1.481
       and 3.836 < v.co.z < 6.93]
assert old and all(e.other_vert(v) in old for v in old for e in v.link_edges)
bmesh.ops.delete(bm,geom=old,context='VERTS')
bm.to_mesh(wall.data)
bm.free()
wall.data.update()
for prefix in ('RHPH_Commons_PurdueLogo','RHPH_Commons_Welcome'):
    obj = next(o for o in asset.all_objects if o.name.startswith(prefix))
    bpy.data.objects.remove(obj,do_unlink=True)

mats = []
for name, rgb in [('Porcelain',(.96,.96,.98)),('Warm grey',(.49,.455,.45)),
                  ('Espresso',(.025,.017,.012)),('Bronze',(.135,.077,.029)),
                  ('Umber',(.066,.044,.023)),('Reveal',(.22,.19,.20))]:
    mat = bpy.data.materials.new('Heine graphic | '+name)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb,1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*rgb,1)
    mats.append(mat)
vertices,faces,inks = [],[],[]


def poly(points,ink,layer):
    start = len(vertices)
    vertices.extend((u, -.002*layer, z) for u,z in points)
    faces.append(tuple(range(start,len(vertices))))
    inks.append(ink)


def stroke(p,q,w,ink=0,layer=7):
    x,y = p
    u,v = q
    s = .5*w/hypot(v-y,u-x)
    a,b = (v-y)*s,(x-u)*s
    poly([(x+a,y+b),(u+a,v+b),(u-a,v-b),(x-a,y-b)],ink,layer)


poly([(-3,0),(3,0),(3,3.17),(-3,3.17)],1,0)
for side,outer,inner in [(-1,2.98,2.38),(1,2.27,1.05)]:
    def point(t,z):
        shift = (.55 if side==1 else .37)*(1-abs(z-1.58)/1.59)
        if side == 1:
            shift *= (1-t)
        return (side*(inner+t*(outer-inner))+shift,z)

    for i in range(6):
        lo,hi = i*3.17/6,(i+1)*3.17/6
        poly([point(0,lo),point(1,lo),point(1,hi),point(0,hi)], [2,2,4,4,3,3][i],1)
    for t in ([0,1] if side==1 else [0]):
        for offset,ink,width,layer in [(.0,5,.19,2),(.0,0,.096,3)]:
            for lo,hi in [(0,1.585),(1.585,3.17)]:
                stroke(point(t+offset,lo),point(t+offset,hi),width,ink,layer)
    nodes = []
    for j in range(8):
        for k in range(3):
            x,z = point(.17+.32*k+.06*sin(j*4+k),.18+.395*j+.076*cos(j+3*k))
            n = len(nodes)
            if k:
                stroke(nodes[-1],(x,z),.013)
            if j and (j+k)%3:
                stroke(nodes[n-3],(x,z),.013,layer=8)
            nodes.append((x,z))
            r = (.034,.061,.092,.042)[(j+3*k)%4]*(1 if side>0 else .62)
            count = 6 if n%5==0 else 20
            poly([(x+r*cos(i*2*pi/count),z+r*sin(i*2*pi/count)) for i in range(count)],0,9)

# Oversized white pharmacy mark beside the lettering.
for layer,(p,q,w) in enumerate([((-1.94,2.28),(-.97,2.28),.19),((-.98,2.36),(-1.18,1.42),.16),
              ((-1.16,1.44),(-1.84,1.44),.146),((-1.88,2.26),(-1.77,.53),.092),
              ((-1.16,1.32),(-.83,.42),.173),((-1.29,2.51),(-1.19,2.79),.29),
              ((-1.16,2.88),(-1.10,3.09),.32)],1):
    stroke(p,q,w,layer=layer)
stroke((-.74,1.99),(.82,1.99),.022,2)
mesh = bpy.data.meshes.new('Heine | Commons wall graphic')
mesh.from_pydata(vertices,[],faces)
for mat in mats:
    mesh.materials.append(mat)
for face, ink in zip(mesh.polygons,inks):
    face.material_index = ink
mesh.update()
obj = bpy.data.objects.new('Heine | Student Commons | Pharmacy wall',mesh)
asset.objects.link(obj)
obj.parent = root
obj.location = (-5.5,1.477,3.84)
obj['campus_id'] = 'heine_pharmacy/commons/graphic'
obj['campus_role'],obj['campus_action'] = 'artwork','inspect'


def letters(body,x,z,width,font,vertical=False):
    curve = bpy.data.curves.new(body,'FONT')
    curve.font = bpy.data.fonts.load('C:/Windows/Fonts/'+font+'.ttf',check_existing=True)
    curve.body = body
    curve.align_x = curve.align_y = 'CENTER'
    curve.extrude = .014
    tmp = bpy.data.objects.new(body,curve)
    asset.objects.link(tmp)
    graph = bpy.context.evaluated_depsgraph_get()
    data = bpy.data.meshes.new_from_object(tmp.evaluated_get(graph))
    bpy.data.objects.remove(tmp,do_unlink=True)
    bpy.data.curves.remove(curve)
    scale = width/(max(v.co.x for v in data.vertices)-min(v.co.x for v in data.vertices))
    for v in data.vertices:
        a,b,c = v.co
        v.co = Vector((-b if vertical else a,-c,a if vertical else b))*scale
    data.update()
    data.materials.append(mats[0 if vertical else 2])
    label = bpy.data.objects.new('Heine | '+body,data)
    asset.objects.link(label)
    label.parent = root
    label.location = (x,1.45,z)


letters('PURDUE',-5.46,6.005,1.56,'timesbd')
letters('U N I V E R S I T Y',-5.46,5.736,1.50,'arialbd')
letters('College of Pharmacy',-5.46,5.34,1.59,'arialbd')
letters('WELCOME',-2.87,5.45,2.30,'arialbd',True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
