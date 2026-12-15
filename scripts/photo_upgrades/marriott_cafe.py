"""Restore Marriott's recessed double entry and Boiler Bistro serving line."""
from pathlib import Path
from math import cos, sin, tau
import hashlib
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'a05be043b0a1b4973919ae7970c5a5c3a0e15fad0d0f6bfb73abf13b1ddd8f7d'
asset = bpy.data.collections['Asset_marriot_hall_7cd3eb5']
root = bpy.data.objects.new('AssetRoot_marriot_hall_7cd3eb5',None)
asset.objects.link(root)
for ob in list(asset.all_objects):
    if ob != root and not ob.parent:
        ob.parent = root
origin = Vector((-280.5,-311,0))
rot = Matrix.Rotation(.0040579,3,'Z')
inv = rot.inverted()

# Remove the two middle fixed bays, center mullion, continuous sill and dummy bars.
for name,expected in [('MRRT_Exterior_Glazing',64),('Marriot Hall',16)]:
    obj = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    old = []
    for v in bm.verts:
        x,y,z = inv @ (v.co-origin)
        if name == 'Marriot Hall':
            remove = 12.48<x<12.54 and -28.23<y<-26.87 and 1.01<z<1.09
        else:
            remove = (12.32<x<12.48 and .08<z<3.664 and
                      (-28.965<y<-26.135 or (z<.136 and -30.48<y<-24.62)))
        if remove:
            old.append(v)
    assert len(old) == expected and all(e.other_vert(v) in old for v in old for e in v.link_edges)
    bmesh.ops.delete(bm,geom=old,context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

verts,faces,materials = [],[],[]
# The physical mosaic in the architect's detail has saturated glass tesserae.
nodes = bpy.data.materials['MRRT_Mosaic_Bistro'].node_tree.nodes
tile = next(n for n in nodes if n.type == 'TEX_BRICK')
tile.inputs['Mortar Size'].default_value = .0025
tile.inputs['Color1'].default_value = (.004,.091,.53,1)
tile.inputs['Color2'].default_value = (.25,.64,.14,1)
tile.inputs['Brick Width'].default_value = .21
tile.inputs['Row Height'].default_value = .074
nodes['Principled BSDF'].inputs['Roughness'].default_value = .24
foliage = bpy.data.materials.new('MRRT_Planter_Leaves')
foliage.use_nodes = True
foliage.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.036,.119,.016,1)
silver,black,glass = 'Mullion_Silver','Black_Metal','Glass_Clear'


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


for side in (-1,1):
    hinge = -27.55+side*1.345
    mid = -27.55+side*.677
    for y in (hinge-side*.039,-27.55+side*.048):
        box(12.4,y,1.194,.082,.078,2.23,silver)
    for z,h in [(.193,.226),(1.048,.088),(2.255,.104)]:
        box(12.4,mid,z,.074,1.182,h,silver)
    for z,h in [(.654,.694),(1.648,1.106)]:
        box(12.4,mid,z,.018,1.174,h,glass)
    for z in (.31,1.29,2.121):
        drum(12.443,hinge,z,.018,.132,'Chrome')
    for z in (.91,1.43):
        box(12.485,mid-side*.454,z,.10,.035,.037,'Chrome')
    drum(12.531,mid-side*.454,.851,.021,.639,'Chrome')
    box(12.323,mid,1.046,.075,1.19,.052,black)
    leaf = finish('Marriott | Southeast entry | '+('north' if side>0 else 'south'),(12.4,hinge,.079))
    leaf['campus_id'] = 'marriott/entry/'+('north' if side>0 else 'south')
    leaf['campus_action'],leaf['campus_role'] = 'swing','door'
    leaf['campus_axis'],leaf['campus_open_deg'] = 'Z',90.*side
    box(12.4,-27.55+side*2.215,.111,.14,1.414,.048,silver)
    box(12.4,-27.55+side*1.383,1.194,.105,.059,2.23,silver)
    box(12.4,mid,3.027,.018,1.313,1.263,glass)
box(12.4,-27.55,2.35,.133,2.828,.08,silver)
box(12.4,-27.55,3.027,.106,.046,1.27,silver)
box(12.4,-27.55,.062,.25,2.82,.012,silver)
for x in (13.39,15.16,16.87):
    for y in (-29.57,-27.57,-25.57):
        drum(x,y,3.721,.128,.019,black)
        drum(x,y,3.716,.10,.005,'Pendant_Glow')
for x,y in [(16.69,-31.91),(11.99,-31.74),(18.65,-25.53)]:
    drum(x,y,.051,.225,.43,'Limestone',.34)
    drum(x,y,.481,.355,.066,'Limestone')
    drum(x,y,.547,.318,.014,'Wood_Walnut')
    for j in range(17):
        angle = tau*j/17
        drum(x+.208*cos(angle),y+.208*sin(angle),.558,.087,.16+.052*(j%4),'Planter_Leaves',.014)
finish('Marriott | Transom, entry lights and planters',(12.4,-27.55,2.35))

# CSO 04: capped sneeze guards, service pans, beverage case and metal base trim.
for a,b in [(-9.6,-5.62),(-3.08,.5)]:
    x = (a+b)/2
    box(x,-14.122,.091,b-a,.044,.132,'Stainless')
    box(x,-14.122,.608,b-a,.034,.018,silver)
    for u in (a+.12,x,b-.12):
        box(u,-13.99,1.28,.028,.028,.56,'Chrome')
    for l,r in [(a+.14,x-.02),(x+.02,b-.14)]:
        box((l+r)/2,-13.991,1.405,r-l,.011,.26,glass)
    box(x,-13.766,1.555,b-a-.19,.49,.017,glass)
    box(x,-14.016,1.55,b-a-.19,.023,.033,silver)
    for u in (a+.52,b-.45):
        box(u,-13.58,1.038,.59,.48,.075,'Stainless')
        box(u,-13.58,1.08,.54,.428,.012,black)
        for j in range(4):
            drum(u-.18+.12*j,-13.57,1.087,.055,.055,'Wood_Maple_Block',.04)
for u in (-5.56,-3.14):
    box(u,-14.12,.955,.039,.04,.855,silver)
for z in (.634,.874,1.114,1.35):
    box(-4.35,-14.078,z,2.396,.05,.039,'Porcelain_White')
for i in range(11):
    u = -5.38+i*.205
    for z in (.64,.88):
        drum(u,-13.86,z+.19,.034,.035,'Porcelain_White',.016)
        drum(u,-13.86,z+.225,.019,.014,black)
        drum(u,-13.86,z+.065,.037,.057,'Porcelain_White')
box(-4.38,-15.04,3.615,9.94,.056,.01,'Troffer_Glow')
finish('Marriott | Boiler Bistro | Service line',(-4.35,-14,1))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
