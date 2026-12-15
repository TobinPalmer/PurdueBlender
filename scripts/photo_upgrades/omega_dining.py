"""Add Omega's basement dining room to the existing library.

Pass the existing build_pi_kappa_phi_50e4645_second_pass.py and output path after --.
The chapter confirms the level and use. Dimensions and stair position are inferred.
"""
import hashlib
from pathlib import Path
import runpy
import sys

import bmesh
import bpy
from mathutils import Vector

source, output = map(Path, sys.argv[-2:])
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'f265c16953c90ca8d519aac89cb31f5f776375a09480422d11e299ec09360247'
assert hashlib.sha256(source.read_bytes()).hexdigest() == '6cc8542b46375c1759af90ab208d41fcf340569ef792b4f28d2e253e9d8b149c'
lib = runpy.run_path(str(source))
world = lib['uvz_to_world']
asset = bpy.data.collections[lib['COLL_NAME']]
room = bpy.data.collections.new('Omega | basement dining')
asset.children.link(room)
builder = lib['Builder'](room, bpy.data.materials)
z = -2.66


def box(mat, a, b, c, d, bottom, top):
    builder.box('Dining', 'PKP_'+mat, a, b, c, d, bottom, top)


# Replace only the two input cuboids that span the stair opening.
def open_floor(name, index, mat, a, b, c, d, low, high):
    mesh = bpy.data.objects[name].data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    old = list(bm.verts)[24*index:24*(index+1)]
    corners = [Vector(world(u,v,h)) for u in (a,b) for v in (c,d) for h in (low,high)]
    assert len(old) == 24 and all(sum((p-v.co).length < .0002 for v in old)==3 for p in corners)
    bmesh.ops.delete(bm, geom=old, context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    for rect in [(a,b,c,8.8),(a,b,10.04,d),(a,4.8,8.8,10.04),(8.72,b,8.8,10.04)]:
        box(mat,*rect,low,high)


open_floor('PKP_IntSlab_Concrete',2,'Concrete',1.46,10.325,8.34,14.76,0,.126)
open_floor('PKP_IntFloor_FoyerTile',0,'FoyerTile',1.80,8.85,8.52,14.58,.134,.14)
box('Hardwood',2,15.5,4,19,z-.13,z)
for r in [(2,2.16,4,19),(15.34,15.5,4,19),(2.16,15.34,4,4.16),(2.16,15.34,18.84,19)]:
    box('Plaster',*r,z,0)
for r in [(2.16,2.2,4.16,18.84),(15.30,15.34,4.16,18.84),(2.2,15.3,4.16,4.2),(2.2,15.3,18.8,18.84)]:
    box('Oak',*r,z,z+.86)
    box('Walnut',*r,z+.86,z+.92)
for r in [(2.16,15.34,4.16,8.8),(2.16,15.34,10.04,18.84),(2.16,4.8,8.8,10.04),(8.72,15.34,8.8,10.04)]:
    box('CeilingWhite',*r,-.06,0)

# A continuous closed flight, handrails and a guard around the opening.
for i in range(16):
    a = 4.8+i*.245
    top = .14-(i+1)*.175
    if i < 15:
        box('Oak',a,a+.245,8.8,10.04,z,top-.034)
        box('Walnut',a,a+.245,8.8,10.04,top-.034,top)
for v in (8.84,10):
    box('Plaster',4.8,8.72,v-.04,v+.04,z,.14)
    box('Walnut',4.78,8.76,v-.035,v+.035,1.10,1.17)
    for i in range(26):
        builder.cyl('Guard','PKP_DarkBronze',4.83+i*.154,v,.14,1.10,.016,8)
    offset = .09 if v<9 else -.09
    builder.rod('Rail','PKP_Walnut',(4.8,v+offset,1.02),(8.72,v+offset,z+.88),.032,.032,10)
    for i in range(5):
        u = 4.8+.98*i
        h = 1.02-.70*i
        builder.rod('Rail','PKP_DarkBronze',(u,v,h),(u,v+offset,h),.018,.018,8)
box('Walnut',8.68,8.76,8.8,10.04,1.1,1.17)
for i in range(9):
    builder.cyl('Guard','PKP_DarkBronze',8.72,8.84+i*.145,.14,1.1,.016,8)

# One shared mesh with a local floor pivot for all movable dining chairs.
template = lib['Builder'](room,bpy.data.materials)
lib['add_wooden_chair'](template,0,0,-.018,pad_mat='PKP_PiKappBlue')
verts, faces, slots = [], [], []
seat = bpy.data.meshes.new('Omega oak dining chair')
for slot, bucket in enumerate(template.buckets.values()):
    seat.materials.append(bucket.mat)
    start = len(verts)
    verts.extend(Vector(p)-Vector(world(0,0,0)) for p in bucket.verts)
    faces.extend(tuple(i+start for i in face) for face in bucket.faces)
    slots.extend([slot]*len(bucket.faces))
seat.from_pydata(verts,[],faces)
for p,i in zip(seat.polygons,slots):
    p.material_index = i
seat.update()
for row,v in enumerate((6.42,12.54,16.39)):
    for col,u in enumerate((4.83,8.8,12.77)):
        box('Oak',u-1.4,u+1.4,v-.5,v+.5,z+.71,z+.77)
        box('PiKappBlue',u-1.38,u+1.38,v-.125,v+.125,z+.77,z+.776)
        for dx in (-1.29,1.29):
            for dy in (-.39,.39):
                box('Walnut',u+dx-.04,u+dx+.04,v+dy-.04,v+dy+.04,z,z+.71)
        for j in range(8):
            side = -1 if j<4 else 1
            x = u+(j%4-1.5)*.69
            key = f'{row+1}{col+1}-{j+1}'
            chair = bpy.data.objects.new('Omega dining chair '+key,seat)
            chair.location = world(x,v+side*.78,z)
            chair.rotation_euler.z = 0 if side<0 else 3.14159265
            chair['campus_id'] = 'omega/dining/chair-'+key
            chair['campus_role'],chair['campus_action'] = 'seat','sit'
            room.objects.link(chair)
            builder.cyl('Service','PKP_WhitePorcelain',x,v+side*.319,z+.77,z+.788,.116,20)
        box('SilverMetal',u-.72,u+.72,v-.22,v+.22,-.124,-.06)
        box('WarmGlow',u-.69,u+.69,v-.2,v+.2,-.135,-.124)
        lamp = bpy.data.lights.new(f'Omega dining panel {row}{col}','AREA')
        lamp.energy, lamp.shape, lamp.size, lamp.size_y = 58,'RECTANGLE',1.38,.4
        obj = bpy.data.objects.new(lamp.name,lamp)
        obj.location = world(u,v,-.143)
        room.objects.link(obj)

# The Omega archive's 1999–2000 composite has eight rows and a central crest.
# Interpret the portrait silhouettes in relief without reproducing faces.
x = 15.34
box('Walnut',15.26,x,8.34,10.5,z+1.02,z+2.56)
box('PiKappGold',15.248,15.26,8.39,10.45,z+1.07,z+2.51)
box('Charcoal',15.239,15.248,8.405,10.435,z+1.085,z+2.495)
for row in range(8):
    for col in range(15):
        if row in (4,5) and 5 <= col <= 9:
            continue
        if row == 6 and col in (0,14):
            continue
        v = 9.42 + (col-7)*.134
        h = z+1.19+row*.172
        box('WhiteLinen',15.23,15.239,v-.057,v+.057,h-.074,h+.074)
        box('SilverMetal',15.226,15.23,v-.05,v+.05,h-.054,h+.065)
        box('Charcoal',15.218,15.226,v-.044,v+.044,h-.055,h-.012)
        builder.sphere('Portrait','PKP_Oak',15.21,v,h+.012,.028,5,8)
        builder.sphere('Portrait','PKP_DarkWood',15.21,v,h+.031,.025,5,8)
        box('WhiteLinen',15.209,15.218,v-.009,v+.009,h-.05,h-.018)
for caption,h,size in [('PI KAPPA PHI',2.14,.078),('OMEGA   /   1999 – 2000',2.04,.044),('PURDUE UNIVERSITY',1.88,.046)]:
    font = bpy.data.curves.new(caption,'FONT')
    font.align_x, font.align_y, font.body, font.size = 'CENTER','CENTER',caption,size
    font.materials.append(bpy.data.materials['PKP_WhiteLinen'])
    label = bpy.data.objects.new('Omega archive | '+caption,font)
    room.objects.link(label)
    label.location = world(15.228,9.42,z+h)
    label.rotation_euler = (1.57079633,0,lib['ANG_U']-1.57079633)
box('PiKappGold',15.21,15.239,9.382,9.458,z+1.926,z+2.002)
box('PiKappBlue',15.20,15.21,9.396,9.444,z+1.94,z+1.988)

for bucket in builder.buckets.values():
    bucket.build(room)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True)
