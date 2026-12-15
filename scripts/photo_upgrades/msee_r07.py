"""Run on the reviewed r06 MSEE library with -- output.blend."""
import hashlib
import math
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

base = Path(bpy.data.filepath)
assert hashlib.sha256(base.read_bytes()).hexdigest() == 'efb1f09890271b8bc3dbfa64c142961210b582ae9fc751e491b368a3acf439f4'
out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
assert base != out
objects = bpy.context.scene.objects
fit = objects['MSEE2_fitout_1F']
# r05/builder_log.json, building coordinates in metres
frame = Matrix(((.632044315, .772373378, 0), (-.774810612, .635014892, 0), (0, 0, 1)))
origin = Vector((.00042009, .00081253, 0))
yaw = -.886531
def pos(x, y, z):
    return origin + frame @ Vector((x, y, z))


def parts(name, boxes, radius=0):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for x, y, z, w, d, h, finish in boxes:
        mat = bpy.data.materials['MSEE2_' + finish]
        if mat.name not in mesh.materials:
            mesh.materials.append(mat)
        verts = bmesh.ops.create_cube(bm, size=1)['verts']
        for v in verts:
            v.co = (x+w*v.co.x, y+d*v.co.y, z+h*v.co.z)
            for face in v.link_faces:
                face.material_index = mesh.materials.find(mat.name)
    if radius:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=radius, segments=2, affect='EDGES')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


# Preserve the central guard, the surrounding tile UVs and all other stories.
def open_well(name, indices):
    obj = objects[name]
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    mesh.faces.ensure_lookup_table()
    cut = [mesh.faces[i] for i in indices]
    transform = obj.matrix_world.inverted()
    for face in cut:
        points = [frame.inverted() @ (obj.matrix_world @ v.co - origin) for v in face.verts]
        xs, ys, zs = zip(*points)
        assert max(zs)-min(zs) < .0001 and -.021 < min(zs) < .01
        if len(points) == 27:
            continue
        assert len(points) == 4 and min(xs) < -1.11 and max(xs) > 1.11
        left, right = min(xs), max(xs)
        low, high = min(ys), max(ys)
        for x0, x1, y0, y1 in (
            (left, -1.11, low, high), (1.11, right, low, high),
            (-1.11, 1.11, low, -4.11), (-1.11, 1.11, 3.1, high)
        ):
            if y1 <= low or y0 >= high:
                continue
            vertices = [mesh.verts.new(transform @ pos(x, y, zs[0]))
                        for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
            if face.normal.z < 0:
                vertices.reverse()
            new = mesh.faces.new(vertices)
            new.material_index = face.material_index
            new.copy_from_face_interp(face)
    bmesh.ops.delete(mesh, geom=cut, context='FACES')
    mesh.to_mesh(obj.data)
    mesh.free()

open_well('MSEE2_slabs', [0,1])
open_well('MSEE2_atrium', [169,545])
open_well('MSEE2_fitout_1F', [463])

# Use the original affine building frame for fixed work and seat origins.
def install(mesh, name, at=(0,0,0)):
    obj = bpy.data.objects.new('MSEE B012 ' + name, mesh)
    fit.users_collection[0].objects.link(obj)
    obj.parent = fit.parent
    obj.location = pos(*at)
    if at == (0,0,0):
        # Bake the GIS skew into the continuous floors. Object rotations lose shear.
        mesh.transform(frame.to_4x4())
    else:
        obj.rotation_euler.z = yaw
    return obj

boxes = []
def block(x0,x1,y0,y1,z0,z1,finish):
    assert x1 > x0 and y1 > y0 and z1 > z0
    boxes.append(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0,finish))

def finish(name):
    install(parts('MSEE B012 '+name, boxes), name)
    boxes.clear()

# The top of 1S04 is plan-based. Below grade the corridor and classroom
# use the estimated NW wing placement from the earlier MSEE builder.
level = -4.85
for side in (-1,1):
    x = 1.11*side
    block(min(x,x+.14*side),max(x,x+.14*side),-4.11,4.85,level,-.02,'paint_cream')
block(-1.25,1.25,-4.23,-4.11,level,-.02,'paint_cream')
block(-1.11,1.11,3.10,4.85,-1.30,-1.18,'ceiling_tile')
for flight,start in enumerate((-4.11,1.00)):
    for j in range(14):
        top = level*(flight*14+j+1)/28
        y = start+j*.275
        block(-1.11,1.11,y,y+.275,top-.19,top,'stone_int')
        block(-1.08,1.08,y+.239,y+.268,top,top+.002,'paint_charcoal')
block(-1.11,1.11,-.26,1,level/2-.2,level/2,'stone_int')
finish('1S04 flights')
for x in (-.99,.99):
    for start,stop,z1,z2 in ((-4.11,-.26,.92,level/2+.92),(-.26,1,level/2+.92,level/2+.92),
                             (1,4.85,level/2+.92,level+.92)):
        v = Vector((0,stop-start,z2-z1))
        rail = parts('MSEE 1S04 handrail',[(0,0,0,.048,v.length,.05,'steel')],.012)
        obj = install(rail,'Handrail',(x,(start+stop)/2,(z1+z2)/2))
        obj.rotation_euler.x = math.atan2(v.z,v.y)
        for t in (.12,.55,.91):
            y = start+t*(stop-start)
            z = z1+t*(z2-z1)
            block(min(x,1.11*(1 if x>0 else -1)),max(x,1.11*(1 if x>0 else -1)),y-.014,y+.014,z-.068,z-.04,'steel')
            block(x-.014,x+.014,y-.014,y+.014,z-.04,z,'steel')
finish('Rail brackets')

for x0,x1,y0,y1 in ((-29.68,1.25,4.85,7.25),(-29.68,-27.23,-1.35,4.85)):
    block(x0,x1,y0,y1,level-.15,level,'vct')
    block(x0,x1,y0,y1,-1.62,-1.51,'ceiling_2x2')
for x0,x1,y0,y1 in ((-29.82,-29.68,-1.35,7.39),(-29.68,1.25,7.25,7.39),
                    (-27.23,-27.09,-1.35,4.85),(-27.09,-1.11,4.71,4.85),(1.11,1.25,4.85,7.25)):
    block(x0,x1,y0,y1,level,-1.51,'paint_cream')
    block(x0-.009,x1+.009,y0-.009,y1+.009,level,level+.12,'paint_charcoal')
for x in range(-28,1,4):
    block(x-.6,x+.6,5.77,6.33,-1.65,-1.62,'troffer')
for y in (0,3):
    block(-28.7,-28.14,y-.6,y+.6,-1.65,-1.62,'troffer')
finish('Basement approach')

# Aisle at grade with row J. Drop 150 mm per row down to the teaching wall.
front = level-1.35
for row in range(10):
    x = -18.14-.95*row
    z = front+.15*row
    block(x-.475,x+.475,-11.90,-1.5,z-.19,z,'carpet_grey')
    block(x+.416,x+.47,-7.36,-6.12,z,z+.002,'steel')
block(-29.68,-27.165,-11.90,-1.5,level-.19,level,'carpet_grey')
block(-17.665,-14.84,-11.90,-1.5,front-.19,front,'carpet_grey')
block(-29.82,-29.68,-11.90,-1.35,level-.19,-1.54,'paint_bluegrey')
block(-14.84,-14.69,-11.90,-1.35,front-.19,-1.54,'paint_cream')
block(-29.82,-14.69,-12.05,-11.90,front-.19,-1.54,'paint_cream')
for left,right in ((-29.68,-29.1),(-27.76,-14.84)):
    block(left,right,-1.5,-1.35,front-.19,-1.54,'paint_cream')
block(-29.10,-27.76,-1.5,-1.35,level+2.28,-1.54,'paint_cream')
block(-29.10,-27.76,-1.5,-1.35,level-.19,level,'carpet_grey')
for x in (-29.1,-27.76):
    block(x-.035,x+.035,-1.53,-1.32,level,level+2.28,'wood')
block(-29.13,-27.73,-1.53,-1.32,level+2.28,level+2.35,'wood')
block(-29.68,-14.84,-11.9,-1.5,-1.55,-1.45,'ceiling_2x2')
for x in (-16.8,-19.6,-22.4,-25.2,-28):
    for y in (-3.35,-6.7,-10.05):
        block(x-.6,x+.6,y-.29,y+.29,-1.585,-1.55,'troffer')
finish('Tiered lecture room')

# Registrar chart viewed from the teaching wall looking toward the rear.
# Facing the screen, the six-seat block lies to the left (+Y).
def seat_mesh(hand):
    side = 1 if hand=='L' else -1
    pieces = [(0,0,.024,.32,.36,.048,'black_plastic'),(0,0,.225,.09,.105,.39,'steel'),
              (0,0,.448,.43,.46,.088,'seat_blue'),(-.204,0,.704,.075,.458,.452,'seat_blue'),
              (-.254,0,.709,.035,.42,.373,'black_plastic'),(.014,.242*side,.526,.04,.034,.36,'steel'),
              (.015,.242*side,.686,.31,.048,.043,'black_plastic'),(.213,.136*side,.735,.313,.245,.029,'wood_honey')]
    return parts('B012 fixed tablet '+hand,pieces,.009)

models = {hand: seat_mesh(hand) for hand in 'LR'}
for row,letter in enumerate('ABCDEFGHIJ'):
    left = 5 if letter in 'HI' else 6
    right = 0 if letter in 'AJ' else 3 if letter=='B' else 5
    for index in range(left+right):
        hand = 'L' if index==left-1 and letter!='J' else 'R'
        y = -6.7+(.96+(left-1-index)*.615 if index<left else -.96-(index-left)*.615)
        key = f'{letter}{index+1}'
        seat = install(models[hand],key,(-18.14-.95*row,y,front+.15*row))
        seat['campus_id'] = 'materials_science_and_electrical_engineering_msee/b012/'+key
        seat['campus_role'],seat['campus_action'] = 'seat','sit'
        seat['tablet_hand'] = hand
        seat['seat_number'] = key

# 24 ft writing surface and 22 ft screen with a partially lowered roller.
block(-14.92,-14.84,-10.3576,-3.0424,front+.89,front+2.25,'whiteboard')
block(-15,-14.92,-10.36,-3.04,front+.86,front+.90,'steel')
block(-15.08,-14.88,-10.1,-3.30,front+4.23,front+4.42,'paint_charcoal')
block(-15.04,-15.02,-10.0528,-3.3472,front+2.35,front+4.23,'paint_white')
block(-15.06,-15,-10.06,-3.34,front+2.30,front+2.35,'black_plastic')
block(-16.69,-16.08,-10.08,-8.14,front,front+1.01,'wood_warm')
block(-16.74,-16.03,-10.14,-8.08,front+1.01,front+1.062,'paint_charcoal')
for y in (-9.85,-8.36):
    block(-16.45,-16.15,y-.14,y+.14,front+1.062,front+1.09,'steel')
    block(-16.19,-16.15,y-.02,y+.02,front+1.09,front+1.54,'steel')
    block(-16.39,-16.15,y-.02,y+.02,front+1.54,front+1.58,'steel')
    block(-16.44,-16.35,y-.05,y+.05,front+1.5,front+1.55,'black_plastic')
block(-16.48,-16.31,-9.2,-9,front+1.062,front+1.27,'steel')
block(-16.35,-16.30,-9.41,-8.79,front+1.20,front+1.57,'black_plastic')
block(-16.30,-16.296,-9.39,-8.81,front+1.22,front+1.55,'screen_lit')
finish('Instruction wall and lectern')

# Directional plaques are reconstructed. Their lettering is converted to mesh.
def plaque(label, x, y, z, heading, width):
    shape = bpy.data.curves.new(label, 'FONT')
    shape.body = label
    shape.size = .157
    shape.align_x = 'CENTER'
    shape.align_y = 'CENTER'
    shape.extrude = .0015
    shape.resolution_u = 3
    shape.materials.append(bpy.data.materials['MSEE2_paint_white'])
    source = bpy.data.objects.new(label,shape)
    fit.users_collection[0].objects.link(source)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(source.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(source,do_unlink=True)
    bpy.data.curves.remove(shape)
    panel = parts('B012 room plaque', [(0,.019,0,width,.032,.33,'paint_charcoal')])
    for data in (panel,mesh):
        obj = install(data,label,(x,y,z))
        obj.rotation_euler.z += heading
    obj.rotation_euler.x = math.pi/2

plaque('B012', -28.43,-1.309,level+2.58,math.pi,1.16)
plaque('B012', -28.43,7.21,level+1.68,0,1.4)
plaque('<   B012', 0,7.21,level+1.68,0,1.4)
plaque('<   B012', -29.638,6.02,level+1.68,math.pi/2,1.45)

# Vending at the foot of 1S04. Cabinet count and product mix are inferred.
for i,x in enumerate((-2.02,-3.18)):
    cabinet = [
        (0,0,.94,1.09,.64,1.88,'paint_charcoal'),
        (-.1,-.333,1.1,.81,.03,1.29,'paint_bluegrey'),
        (.416,-.343,1.42,.146,.047,.18,'screen_lit'),
        (-.1,-.346,.26,.73,.05,.178,'steel'),
        (-.1,-.376,.283,.68,.016,.113,'paint_charcoal'),
        (-.1,-.365,1.74,.78,.034,.024,'troffer')]
    for row in range(5):
        h = .506+.241*row
        cabinet.append((-.1,-.368,h,.79,.065,.023,'steel'))
        for col in range(6):
            color = ('seat_blue','wood_honey','paint_white')[(row+col//2+i)%3]
            cabinet.append((-.42+col*.128,-.363,h+.105,.09,.06,.177,color))
    for key in range(12):
        cabinet.append((.368+.048*(key%3),-.352,1.2-.052*(key//3),.031,.021,.03,'steel'))
    machine = install(parts('Vending cabinet',cabinet,.004),
                      f'1S04 vending {i+1}',(x,6.92,level))
    machine['fixture_type'] = 'vending_machine'
for n,(x,y,z,power,width) in enumerate([(-17,-6.7,-1.68,330,5),(-22,-6.7,-1.68,370,5),
                                        (-27,-6.7,-1.68,310,5),(0,2,-1.5,120,1.7),
                                        (-28.4,2,-1.7,110,1.6)]+[(x,6,-1.72,130,2) for x in range(-26,1,5)]):
    lamp = bpy.data.lights.new(f'B012 ceiling {n}','AREA')
    lamp.energy, lamp.size = power,width
    obj = bpy.data.objects.new(lamp.name,lamp)
    fit.users_collection[0].objects.link(obj)
    obj.parent = fit.parent
    obj.location = pos(x,y,z)
    obj.visible_camera = obj.visible_glossy = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
