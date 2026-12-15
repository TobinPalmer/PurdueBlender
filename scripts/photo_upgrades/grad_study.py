"""PGSC basement study furniture and finishes, following OGSPS 2023 photos."""
from pathlib import Path
import hashlib
import sys
from math import pi, sin, cos, tau

import bpy
import bmesh
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'add8d2bcbac5ce4a5b390341e3543334e223134e03537684c954affdc66c7490'
asset = bpy.data.collections['Asset_massing_purdue_graduate_student_center_af9c5c7']
root = bpy.data.objects['AssetRoot_massing_purdue_graduate_student_center_af9c5c7']
lower = bpy.data.collections['PGSC Below-grade study and stair']
for ob in list(asset.all_objects):
    if ob != root and not ob.parent:
        world = ob.matrix_world.copy()
        ob.parent = root
        ob.matrix_world = world


def material(key):
    return bpy.data.materials['PGSC basement '+key]


teal_mat = bpy.data.materials.new("PGSC basement teal seating")
teal_mat.use_nodes = True
teal_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.012,.192,.228,1)
steel, teal, laminate, gold = [material(k) for k in
    ('black powder coat','teal seating','grey laminate','painted gold')]
# Only remove furniture in the study room, preserving the shared stair meshes.
for mat, count in [(steel,48),(teal,12),(laminate,6)]:
    obj = bpy.data.objects[mat.name]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    old = [v for v in bm.verts if v.co.x < -2 and v.co.z < -2.42]
    assert len(old)==8*count and all(e.other_vert(v) in old for v in old for e in v.link_edges)
    bmesh.ops.delete(bm,geom=old,context='VERTS')
    if bm.verts:
        bm.to_mesh(obj.data)
        obj.data.update()
    else:
        bpy.data.objects.remove(obj,do_unlink=True)
    bm.free()

# Use room coordinates so the weave stays continuous across the slab.
# The OGSPS photo places the mural at the short end next to the exit.
# Rotate the existing graphic and lettering together without mirroring them.
mural = bpy.data.objects['Photographic revision 42']
for v in mural.data.vertices:
    x,y,z = mural.matrix_world @ v.co
    if z < 0:
        v.co = mural.matrix_world.inverted() @ Vector((-4.27-(y-2.07)*.862,
                                                       7.93+(x+2.10), -3.4+(z+3.4)*1.21))
mural.data.update()
for name in ('PGSC Purdue basement lettering','PGSC basement painted gold'):
    ob = bpy.data.objects[name]
    for v in ob.data.vertices:
        x,y,z = ob.matrix_world @ v.co
        if name.endswith("lettering"):
            p = (-2.10-(y+1.81),4.49+1.74*(x+3.835),-1.41+1.2*(z+1.3275))
        else:
            p = (-2.10-(y+1.81),4.49+(x+4.49),-1.41+1.69*(z+1.41))
        v.co = ob.matrix_world.inverted() @ Vector(p)
    ob.data.update()
carpet = material('woven blue-grey').node_tree
nodes = carpet.nodes
tex = nodes.new('ShaderNodeTexCoord')
scale = nodes.new('ShaderNodeVectorMath')
scale.operation = 'MULTIPLY'
scale.inputs[1].default_value = (160,9,1)
noise = nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 1
ramp = nodes.new('ShaderNodeValToRGB')
for stop,x,col in zip(ramp.color_ramp.elements,(.31,.69),[(.059,.084,.137,1),(.44,.475,.53,1)]):
    stop.position,stop.color = x,col
for src,dest in [(tex.outputs['Object'],scale.inputs[0]),(scale.outputs[0],noise.inputs[0]),
                 (noise.outputs['Fac'],ramp.inputs[0]),(ramp.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])]:
    carpet.links.new(src,dest)

verts,faces,indices = [],[],[]
palette = [steel,teal,laminate,gold,material('cream block'),material('slate steel')]


def prism(a,b,mat):
    i,n = len(verts),len(a)
    verts.extend(a+b)
    faces.extend([tuple(reversed(range(i,i+n))),tuple(range(i+n,i+2*n))])
    for j in range(n):
        k = (j+1)%n
        faces.append((i+j,i+k,i+k+n,i+j+n))
    indices.extend([mat]*(n+2))


def box(x,y,z,w,d,h,mat=0,lean=0):
    def ring(s):
        return [(x+a*w/2,y+b*d/2+s*lean/2,z+s*h/2)
                for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    prism(ring(-1),ring(1),mat)


def wheel(x,y,z):
    def ring(u):
        return [(u,y+.031*cos(i*tau/12),z+.031*sin(i*tau/12)) for i in range(12)]
    prism(ring(x-.015),ring(x+.015),0)
    box(x,y,z+.031,.021,.025,.044)


def emit(name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    for mat in palette:
        mesh.materials.append(mat)
    for face,idx in zip(mesh.polygons,indices):
        face.material_index = idx
    mesh.update()
    verts.clear()
    faces.clear()
    indices.clear()
    return mesh


def place(mesh,name,x,y,z,angle=0):
    ob = bpy.data.objects.new(name,mesh)
    lower.objects.link(ob)
    ob.parent = root
    ob.location = (x,y,z)
    ob.rotation_euler.z = angle
    return ob


# Chair origin is the cushion top, facing +Y.
box(0,0,-.022,.448,.414,.044,1)
box(0,0,-.052,.45,.42,.024)
for x in (-.203,.203):
    for y in (-.177,.177):
        wheel(x,y,-.429)
        box(x,y,-.22,.023,.024,.337,lean=.035 if y<0 else -.035)
    box(x,-.228,.118,.022,.021,.356,lean=-.064)
for i in range(6):
    box(0,-.226-.005*i,.054+i*.031,.434,.024,.021)
box(0,-.263,.277,.438,.029,.136,lean=-.022)
chair = emit('PGSC | Study chair with slotted back')
box(0,0,.753,1.56,.76,.033,2)
box(0,0,.731,1.565,.764,.016)
for x in (-.68,.68):
    box(x,0,.097,.044,.66,.05)
    box(x,0,.41,.055,.074,.624)
    box(x,0,.695,.062,.65,.052)
    for y in (-.297,.297):
        wheel(x,y,.031)
box(0,0,.643,1.33,.042,.075)
table = emit('PGSC | Mobile T-base study table')
for bank,x,angle,ys in [('west',-6.01,pi/2,(.16,1.79,3.42,5.05,6.68)),
                        ('east',-2.55,-pi/2,(.34,1.97,3.60,5.23))]:
    for i,y in enumerate(ys):
        key = f'{bank}-{i+1}'
        place(table,'PGSC | Table '+key,x,y,-3.4,angle)
        seat = place(chair,'PGSC | Chair '+key,x+.612*sin(angle),y,-2.94,angle)
        seat['campus_id'] = 'pgsc/study/'+key
        seat['campus_role'],seat['campus_action'] = 'seat','sit'

# Painted block reveals, cove and surface raceways stop at the east doorway.
place(table,'PGSC | End study table',-4.34,-1.34,-3.4)
seat = place(chair,'PGSC | End study chair',-4.34,-.685,-2.94,pi)
seat['campus_id'] = 'pgsc/study/end'
seat['campus_role'],seat['campus_action'] = 'seat','sit'
for x,sign,lo,hi in [(-6.44,1,-1.81,7.93),(-2.10,-1,-1.81,6.23),(-2.10,-1,7.20,7.93)]:
    box(x+sign*.009,(lo+hi)/2,-3.344,.018,hi-lo,.112,3)
    for i in range(15):
        z = -3.20+i*.198
        box(x+sign*.001,(lo+hi)/2,z,.002,hi-lo,.004,2)
        y = lo+.196*(1+i%2)
        while y<hi-.01:
            box(x+sign*.001,y,z-.099,.002,.004,.191,2)
            y += .394
    if hi-lo>3:
        for y in (1.34,2.81):
            box(x+sign*.011,y,-1.35,.022,.021,1.99,3)
            box(x+sign*.02,y,-2.384,.04,.086,.126,4)
            for z in (-2.36,-2.41):
                box(x+sign*.042,y,z,.005,.034,.022,0)
box(-2.69,6.73,-3.395,1.13,.97,.009,5)
for i in range(7):
    for j in range(5):
        box(-6.28+.596*i,-1.33+j*1.91+.12*(i%3),-3.399,.009,.317,.001,3)
place(emit('PGSC | Block joints, cove and raceways'),'PGSC | Study finishes',0,0,0)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
