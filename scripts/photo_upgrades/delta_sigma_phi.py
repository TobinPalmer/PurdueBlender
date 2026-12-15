"""Delta Sigma Phi, Northwestern Avenue entrance and March 2026 timber fence."""
import hashlib
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='5943e35a65db71882c3176d9f4a04936fe1d9c308800bf5cd42407187558e332'
asset=bpy.data.collections['Asset_house_860826641_2c90f97']
root=bpy.data.objects['AssetRoot_house_860826641_2c90f97']
angle=math.radians(129.44405524991802)
rotation=Matrix.Rotation(angle,3,'Z')
hinge=Vector((-3.24,-8.94,.69))
parts=bmesh.new()
materials=[]


def slot(name):
    if name not in materials:
        materials.append(name)
    return materials.index(name)


def box(x0,x1,y0,y1,z0,z1,mat):
    vs=bmesh.ops.create_cube(parts,size=1)['verts']
    for v in vs:
        v.co=Vector((.5*(a+b)+d*(b-a) for a,b,d in zip((x0,y0,z0),(x1,y1,z1),v.co)))
        for face in v.link_faces:
            face.material_index=slot(mat)


def finish(name,pivot):
    mesh=bpy.data.meshes.new(name)
    for mat in materials:
        mesh.materials.append(bpy.data.materials[mat])
    for v in parts.verts:
        v.co=rotation@(v.co-pivot)
    parts.to_mesh(mesh)
    parts.clear()
    materials.clear()
    mesh.update()
    assert not mesh.validate()
    ob=bpy.data.objects.new(name,mesh)
    asset.objects.link(ob)
    ob.parent=root
    ob.location=rotation@pivot
    return ob


# Face ranges refer to the pinned source above. Move the complete door, including
# glazing, kick plate, wood panels and bronze grille. Remove only the two
# continuous foundation courses crossing the threshold.
for key,leaf,course in [('Masonry',range(0),range(370,376)),
                        ('Trim_Iron',range(518,596),range(494,500)),
                        ('Glazing',range(1278,1284),range(0))]:
    obj=bpy.data.objects['DSP_Exterior_'+key]
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    lookup={}
    for i in leaf:
        face=bm.faces[i]
        for v in face.verts:
            if v not in lookup:
                p=rotation.transposed()@(obj.matrix_world@v.co)
                assert -3.241<p.x<-1.759 and -9.13<p.y<-8.939 and .689<p.z<3.117
                lookup[v]=parts.verts.new(p)
        copy=parts.faces.new([lookup[v] for v in face.verts])
        copy.material_index=slot(obj.data.materials[face.material_index].name)
    remove={v for i in (*leaf,*course) for v in bm.faces[i].verts}
    assert all(f.index in leaf or f.index in course for v in remove for f in v.link_faces)
    bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

box(-2.02,-1.92,-8.94,-8.919,1.48,1.92,'DSP_Brass')
box(-2.0,-1.94,-8.858,-8.827,1.56,1.84,'DSP_Brass')
for z in (1.56,1.81):
    box(-1.99,-1.95,-8.92,-8.85,z,z+.03,'DSP_Brass')
door=finish('Delta Sig | Northwestern oak entry',hinge)
door['campus_id']='dsp/entry/northwestern'
door['campus_role'],door['campus_action']='door','swing'
door['campus_axis'],door['campus_open_deg']='Z',90.
for a,b in [(-12.38,-3.25),(-1.75,-1.25)]:
    box(a,b,-9.15,-8.80,0,.78,'DSP_Buff_Brick')
    box(max(a,-12.36),min(b,-1.27),-9.2,-9.154,.784,.96,'DSP_Limestone')
box(-3.25,-1.75,-9.16,-8.78,0,.68,'DSP_Limestone')
finish('Delta Sig | limestone threshold and courses',Vector((-2.5,-9,.68)))

for i,color in enumerate([(.40,.222,.10),(.36,.18,.075),(.44,.255,.127)]):
    mat=bpy.data.materials.new('DSP cedar '+str(i))
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=mat.diffuse_color
for n in range(36):
    x=7.5+n*.15
    box(x,x+.145,-13.64,-13.59,.04,1.75+.018*math.sin(2*n),'DSP cedar '+str(n%3))
for n in range(22):
    y=-13.58+n*.15
    box(7.50,7.55,y,y+.145,.04,1.75,'DSP cedar '+str(n%3))
for x in (7.58,9.28,11.08,12.82):
    box(x-.05,x+.05,-13.49,-13.39,0,1.74,'DSP cedar 1')
for z in (.25,1.36):
    box(7.56,12.87,-13.59,-13.49,z,z+.095,'DSP cedar 0')
    box(7.55,7.64,-13.48,-10.31,z,z+.095,'DSP cedar 0')
box(7.64,7.74,-10.44,-10.31,0,1.74,'DSP cedar 1')
finish('Delta Sig | cedar courtyard fence',Vector((7.5,-13.64,0)))
parts.free()
font=bpy.data.curves.new('Delta Sig lettering','FONT')
font.body='Delta Sig'
font.shear=.24
font.align_x='CENTER'
font.align_y='CENTER'
font.size=.815
font.extrude=.006
font.materials.append(bpy.data.materials['DSP_Nile_Green'])
sign=bpy.data.objects.new('Delta Sig | courtyard lettering',font)
asset.objects.link(sign)
sign.location=rotation@Vector((10.18,-13.652,1.02))
sign.rotation_euler=(math.pi/2,0,angle)
sign.parent=root
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
