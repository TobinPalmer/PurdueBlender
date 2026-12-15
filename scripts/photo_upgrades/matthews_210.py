"""Rebuild Matthews 210 chair assemblies from the saved cushion locations."""
import hashlib
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '67fd2b9b661d4c50b9b185e89337727e3334aefc9daf772345b4f379e12b33c2'
root = bpy.data.objects['AssetRoot']
asset = bpy.data.collections['Asset_massing_matthews_hall_mthw_9326885']
floor = bpy.data.collections['Matthews F2']
for obj in list(asset.all_objects):
    if obj != root and not obj.parent:
        world = obj.matrix_world.copy()
        obj.parent = root
        obj.matrix_world = world

basis = Matrix(((.99993,-.00541,0),(.01169,.99999,0),(0,0,1)))
original = {obj.name.split(' | ')[-1]: obj for obj in floor.all_objects
            if obj.name.startswith('MTHW 210 seating')}
fabric, frame, oak = [original[k] for k in ('seat','baseboard','oak')]


def chair(hand):
    """Dimensions relative to the original cushion surface, facing local +Y."""
    bm = bmesh.new()

    def box(x,y,z,w,d,h,material,r=.004):
        verts = bmesh.ops.create_cube(bm, size=1)['verts']
        for v in verts:
            v.co = basis @ Vector((x+w*v.co.x, y+d*v.co.y, z+h*v.co.z))
        for v in verts:
            for face in v.link_faces:
                face.material_index = material
        if r:
            bm.normal_update()
            edges = {e for v in verts for e in v.link_edges}
            bmesh.ops.bevel(bm,geom=list(edges)+list(verts),offset=r,segments=2,profile=.5,affect='EDGES',material=material)

    box(0,0,-.035,.452,.387,.070,0,.024)
    box(0,-.196,.240,.452,.073,.45,0,.027)
    box(0,-.234,.241,.414,.021,.402,2,.009)
    box(0,0,-.425,.240,.222,.040,1)
    box(0,-.002,-.228,.112,.115,.374,1)
    box(0,-.044,-.086,.495,.058,.046,1)
    for side in (-1,1):
        box(.239*side,.017,.0945,.036,.308,.043,2)
        box(.239*side,-.044,-.006,.027,.046,.166,1)
        box(.197*side,-.119,-.086,.035,.165,.046,1,0)
        box(.197*side,-.19,-.006,.035,.038,.186,1,0)
    box(hand*.161,.179,.166,.206,.287,.036,2,.012)
    box(hand*.239,.123,.132,.033,.083,.038,1)
    box(hand*.193,.124,.144,.108,.028,.014,1)
    mesh = bpy.data.meshes.new('MTHW 210 | ' + ('left' if hand < 0 else 'right') + ' tablet')
    for source in (fabric, frame, oak):
        mesh.materials.append(source.data.materials[0])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


prototypes = {hand: chair(hand) for hand in (-1,1)}
index = 0
for row, count in zip('ABCDEFGHIJK',[22]*9+[15,7]):
    for number in range(1,count+1):
        name = f'{row}{number}'
        # Red cells in the registrar plan. A16 and the shortened J row differ.
        left = (row != 'K' and number == 6 or row in 'BCDEFGHI' and number == 16
                or name == 'J13')
        pts = [fabric.matrix_world @ v.co for v in fabric.data.vertices[index*16:index*16+8]]
        center = sum(pts, Vector())/8
        center.z = max(p.z for p in pts)
        tablet = [oak.matrix_world @ v.co for v in oak.data.vertices[index*24+16:index*24+24]]
        assert (sum(v.x for v in tablet)/8 < center.x) == left
        assert abs(center.z - (5.46 + .12*(ord(row)-65))) < .001
        obj = bpy.data.objects.new('MTHW 210 | Seat ' + name, prototypes[-1 if left else 1])
        floor.objects.link(obj)
        obj.parent = root
        obj.location = center
        obj['campus_id'] = 'mthw/210/' + name
        obj['campus_role'] = 'seat'
        obj['campus_action'] = 'sit'
        obj['tablet_side'] = 'left' if left else 'right'
        index += 1
assert index == 220 and len(fabric.data.vertices) == 16*index
for obj in (fabric, frame, oak):
    bpy.data.objects.remove(obj, do_unlink=True)
# Memorial insert
# Layered, graphic likeness based on the HHS entry photograph.
from math import cos, sin, tau

colors = []
for name, rgb in [('Ebon',(.013,.009,.007)), ('Gilt',(.55,.32,.092)),
                  ('Sepia',(.52,.30,.17)), ('Shadow',(.24,.11,.072)),
                  ('Silver',(.44,.37,.31)), ('Silk',(.72,.58,.37))]:
    mat = bpy.data.materials.new('Matthews memorial ' + name)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb,1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*rgb,1)
    colors.append(mat)
vs, faces, indices = [], [], []


def paint(layer, ink, points):
    start = len(vs)
    vs.extend(basis @ Vector((layer*.0007,u,v)) for u,v in points)
    faces.append(tuple(range(start,len(vs))))
    indices.append(ink)


def ellipse(layer, ink, x,z,w,h):
    paint(layer,ink,[(x+w*cos(i*tau/32),z+h*sin(i*tau/32)) for i in range(32)])


def rect(layer, ink, x,z,w,h):
    paint(layer,ink,[(x+a*w/2,z+b*h/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])


for layer,ink,w,h in [(0,0,1.296,1.195),(1,1,.862,1.092),(2,0,.85,1.08),
                       (3,1,.80,1.03),(4,0,.783,1.013),(5,5,.743,.973)]:
    rect(layer,ink,0,0,w,h)
paint(6,0,[(-.215,-.439),(-.30,-.32),(-.33,-.114),(-.101,-.018),(.1,-.018),
           (.33,-.114),(.30,-.32),(.215,-.439)])
paint(7,3,[(-.091,.094),(.091,.094),(.111,-.031),(0,-.134),(-.107,-.03)])
ellipse(8,0,0,.232,.202,.218)
ellipse(9,2,0,.173,.168,.21)
for sign in (-1,1):
    for j in range(5):
        ellipse(10,4,sign*(.183-.007*j),.215+j*.041,.028,.073)
    ellipse(11,3,sign*.077,.236,.063,.012)
    ellipse(12,0,sign*.076,.182,.073,.046)
    ellipse(13,2,sign*.076,.182,.065,.039)
    ellipse(14,0,sign*.069,.185,.03,.009)
    ellipse(15,0,sign*.069,.181,.011,.012)
    paint(11,5,[(0,-.127),(sign*.114,-.03),(sign*.098,-.18)])
rect(14,0,0,.194,.031,.009)
paint(14,3,[(0,.176),(-.025,.113),(.014,.109)])
ellipse(15,3,0,.065,.052,.009)
for j in range(7):
    ellipse(16,1 if j%2 else 4,.042*sin(j*2.5),-.164-j*.035,.021,.019)
mesh = bpy.data.meshes.new('Mary Matthews | framed study')
mesh.from_pydata(vs,[],faces)
for mat in colors:
    mesh.materials.append(mat)
for face, ink in zip(mesh.polygons,indices):
    face.material_index = ink
mesh.update()
memorial = bpy.data.objects.new('Matthews entry | Mary L. Matthews',mesh)
bpy.data.collections['Matthews F1'].objects.link(memorial)
memorial.parent = root
memorial.location = Vector((-239.0447,-331.6559,0))+basis @ Vector((7.884,5.81,2.48))
memorial['campus_id'] = 'mthw/entry/memorial'
memorial['campus_role'] = 'artwork'
memorial['campus_action'] = 'inspect'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()), compress=True)
