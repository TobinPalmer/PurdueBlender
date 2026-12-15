"""Blender 5.3.1 -b --factory-startup --disable-autoexec BASE -P msee_r06.py -- OUTPUT"""
import hashlib
import math
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

base = Path(bpy.data.filepath)
assert hashlib.sha256(base.read_bytes()).hexdigest() == 'd37ef6b8003d8376454c68131eb2bf3266daf988bae9e5cd0113fe1c7459b2e0'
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


def install(mesh, name, xyz):
    obj = bpy.data.objects.new(name, mesh)
    fit.users_collection[0].objects.link(obj)
    obj.parent = fit.parent
    obj.location = pos(*xyz)
    obj.rotation_euler.z = yaw
    return obj


# The continuous room-side finish covered the open leaf and both jambs.
bm = bmesh.new()
bm.from_mesh(fit.data)
faces = [f for f in bm.faces if all(abs((frame.inverted() @ (v.co-origin)).y+1.406)<.001
                                    for v in f.verts) and f.calc_area()>35]
assert len(faces) == 1
f = faces[0]
index = f.material_index
bmesh.ops.delete(bm, geom=[f], context='FACES')
for a,b,z in [(14.915,15.8,0),(15.8,17.6,2.13),(17.6,26.65,0),(26.65,28.95,2.5),(28.95,29.605,0)]:
    face = bm.faces.new([bm.verts.new(pos(x,-1.406,h)) for x,h in
                         [(a,z),(b,z),(b,2.65),(a,2.65)]])
    face.material_index = index
bm.to_mesh(fit.data)
bm.free()
fit.data.update()

# ECE history image 309. Twin flat panels, small lower status light and wall brackets.
display = parts('Rice AV panel', [
    (0,0,0,2.14,.072,1.215,'black_plastic'),(0,-.038,.004,2.1,.009,1.18,'glass_door'),
    (0,.069,0,.66,.068,.42,'steel'),(.98,-.038,-.597,.025,.006,.005,'led_rice')], .002)
for i,x in enumerate((20.2,24.2),1):
    obj = install(display, f'MSEE_190_Display_{i}', (x,-1.509,1.67))
    obj['campus_id'] = f'materials_science_and_electrical_engineering_msee/190/display-{i}'
    obj['campus_role'], obj['campus_action'] = 'screen','inspect'
trim = [(x, -1.415, .094, w, .018, .18, 'steel') for x,w in [(15.3575,.885),(22.125,9.05),(29.2775,.655)]]
trim += [(17.94,-1.426,1.11,.085,.035,.13,'paint_white'),
         (17.94,-1.449,1.11,.041,.014,.068,'chair_grey')]
for x in (19,21.4,23,25.4):
    trim.append((x,-1.425,.35,.155,.035,.085,'paint_white'))
    for dx in (-.036,.036):
        trim.append((x+dx,-1.445,.35,.033,.01,.044,'mech_grey'))
# Keep the existing plum band, continue the photograph's plum return at the end.
# Cut the corridor partition at the glazed entry shown to the right of the screens.
wall = objects['MSEE2_walls_1F']
bm = bmesh.new()
bm.from_mesh(wall.data)
inv = frame.inverted()
cut = [f for f in bm.faces if all(17.599 < (inv @ (v.co-origin)).x < 31.266 and
                                 -1.401 < (inv @ (v.co-origin)).y < -1.249
                                 for v in f.verts) and f.calc_area()>1]
assert len(cut)==4, len(cut)
finish = cut[0].material_index
bmesh.ops.delete(bm, geom=cut, context='FACES')
for a,b,z in [(17.6,26.65,0),(26.65,28.95,2.5),(28.95,31.265,0)]:
    verts = bmesh.ops.create_cube(bm,size=1)['verts']
    for v in verts:
        v.co = pos((a+b)/2+v.co.x*(b-a),-1.325+v.co.y*.15,(3.65+z)/2+v.co.z*(3.65-z))
        for f in v.link_faces:
            f.material_index = finish
bm.to_mesh(wall.data)
bm.free()
wall.data.update()
surround = [(x,-1.426,1.325,w,.032,2.65,'paint_plum') for x,w in [(26.525,.25),(29.275,.65)]]
surround += [(27.8,-1.426,2.575,2.3,.032,.15,'paint_plum'),
             (27.8,-1.325,2.465,2.3,.154,.07,'chair_grey'),
             (27.8,-1.325,2.14,2.3,.09,.055,'chair_grey'),
             (27.8,-1.325,2.3,2.20,.012,.26,'glass_interior'),
             (28.56,-1.325,1.057,.65,.012,2.11,'glass_interior'),
             (26.525,-1.47,1.18,.112,.06,.17,'black_plastic'),
             (26.525,-1.503,1.224,.068,.01,.016,'led_rice')]
for x in (26.685,28.195,28.915):
    surround.append((x,-1.325,1.215,.07,.15,2.43,'chair_grey'))
install(parts('Rice glazed entry',surround),'MSEE_190_Entry',(0,0,0))
for i in range(6):
    o = objects['MSEE2_tchair'+(f'.{i:03}' if i else '')]
    o.location = pos(28.92,-3.25-i*.94,.004)
    o.rotation_euler.z = yaw-math.pi/2

# A linear weave on this floor only, following the angled carpet runs in 309.
rug = bpy.data.materials['MSEE2_carpet_grey'].copy()
rug.name = 'MSEE_190_Stripe'
tree = rug.node_tree
shader = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
wave = tree.nodes.new('ShaderNodeTexWave')
wave.inputs['Scale'].default_value = 3
wave.inputs['Distortion'].default_value = .38
tex = tree.nodes.new('ShaderNodeTexCoord')
tree.links.new(tex.outputs['Object'],wave.inputs[0])
ramp = tree.nodes.new('ShaderNodeValToRGB')
lo,hi = ramp.color_ramp.elements
lo.position,hi.position=.82,.99
lo.color,hi.color=(.105,.093,.081,1),(.177,.164,.147,1)
tree.links.new(wave.outputs[0],ramp.inputs[0])
tree.links.new(ramp.outputs[0],shader.inputs['Base Color'])
floor = [f for f in fit.data.polygons if f.area>150 and f.center.z<.01 and
         (inv @ f.center).x>20 and (inv @ f.center).y<-5]
assert len(floor)==1
fit.data.materials.append(rug)
floor[0].material_index = len(fit.data.materials)-1
install(parts('Rice wall fittings',trim),'MSEE_190_Wall_fittings',(0,0,0))

# Local -X faces the table. Linked mesh with the cushion surface at the origin.
chair = parts('Rice stacking chair',[
    (0,0,-.027,.44,.45,.054,'seat_blue'),(.212,0,.257,.032,.46,.29,'chair_grey'),
    (.213,0,.092,.031,.45,.035,'chair_grey'),
    *[(.211,s*.212,.1,.035,.035,.23,'chair_grey') for s in (-1,1)],
    *[(a*.18,b*.191,-.262,.026,.026,.416,'steel') for a in (-1,1) for b in (-1,1)],
    *[(a*.18,b*.191,-.473,.032,.032,.014,'black_plastic') for a in (-1,1) for b in (-1,1)]
],.005)
table = parts('Rice mobile table',[(0,0,.728,1.79,.89,.034,'white_table'),
    *[(s*.685,0,.395,.067,.067,.632,'steel') for s in (-1,1)],
    *[(s*.685,0,.074,.055,.756,.046,'steel') for s in (-1,1)],
    *[(s*.685,t*.33,.028,.064,.055,.056,'black_plastic') for s in (-1,1) for t in (-1,1)]
],.006)
# Six double islands and perimeter project tables. Keep access to the column and boards.
layout = [(x,y+s*.45,s) for x in (18.55,22.4,26.3) for y in (-5.2,-10.0)
          if (x,y)!=(18.55,-10.0) for s in (-1,1)]
layout += [(16.25,-9.75+s*.45,s) for s in (-1,1)]
layout += [(20.2,-1.98,-1),(24.2,-1.98,-1)]
for i in range(23):
    obj = objects[f'MSEE2_table.{i+2:03}']
    chairs = [objects[f'MSEE2_chair.{24+2*i+j:03}'] for j in range(2)]
    if i>=len(layout):
        for unused in [obj,*chairs]:
            bpy.data.objects.remove(unused,do_unlink=True)
        continue
    x,y,s = layout[i]
    obj.data = table
    obj.location = pos(x,y,.004)
    obj.name = f'MSEE_190_Table_{i+1:02}'
    for j,c in enumerate(chairs):
        c.data = chair
        c.location = pos(x+.45*(2*j-1),y+s*.76,.484)
        c.rotation_euler.z = yaw + s*math.pi/2
        key = f'{i+1:02}{"AB"[j]}'
        c.name = 'MSEE_190_Chair_'+key
        c['campus_id'] = 'materials_science_and_electrical_engineering_msee/190/'+key
        c['campus_role'], c['campus_action'] = 'seat','sit'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
