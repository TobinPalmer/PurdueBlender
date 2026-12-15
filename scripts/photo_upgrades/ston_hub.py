"""Blender 5.3.1 -b --factory-startup --disable-autoexec BASE -P ston_hub.py -- OUTPUT"""
import hashlib
import math
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

base = Path(bpy.data.filepath)
assert hashlib.sha256(base.read_bytes()).hexdigest() == 'd91d1dca00d010b0cfbdd4d99e4b83762a6643414d858e74219b3ddd518f15ff'
out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
assert base != out
fit = bpy.data.objects['STON_Interior_Furniture_Labs']
origin = Vector((-170.251278, -332.801721, 1.152))
yaw = math.atan2(.02173619, .99976374)
frame = Matrix.Rotation(yaw, 3, 'Z')


def pos(x, y, z):
    return origin + frame @ Vector((x, y, z))


def finish(name, rgb, metal=0):
    mat = bpy.data.materials.new('Hub ' + name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = .51
    return mat


def parts(name, boxes, radius=0):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for x, y, z, w, d, h, finish in boxes:
        mat = bpy.data.materials['Hub ' + finish]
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


# Remove the conjectural circulation desk and chair. Keep the low shelves and reading area.
bm = bmesh.new()
bm.from_mesh(fit.data)
local = frame.transposed()
remove = []
for v in bm.verts:
    x, y, z = local @ (v.co-origin)
    if 25.9 < x < 29.3 and 5 < y < 7 and -.001 < z < 1.25:
        remove.append(v)
assert len(remove) >= 72
selected = set(remove)
assert all(e.other_vert(v) in selected for v in remove for e in v.link_edges)
bmesh.ops.delete(bm, geom=remove, context='VERTS')
bm.to_mesh(fit.data)
bm.free()
fit.data.update()

finish('maple', (.74,.51,.26))
finish('graphite', (.032,.036,.042), .46)
finish('ochre', (.76,.425,.062))
finish('stone', (.58,.53,.42))
finish('rubber', (.014,.016,.018))
# The previous revision batched the desktop periodical rack with the kitchen.
rack = bpy.data.objects['Photographic revision 19'].data
for v in rack.vertices:
    x,y,z = local @ (v.co-origin)
    if 27 < x < 28.1 and 5.4 < y < 5.9 and .78 < z < 1.2:
        v.co += frame @ Vector((-3.64,.762,.022))
rack.update()
stand = parts('Hub periodicals', [
    (0,0,.792,1.08,.58,.04,'maple'),
    (0,0,.112,1.06,.54,.038,'maple'),
    *[(s*.51,0,.386,.04,.54,.772,'maple') for s in (-1,1)]
],.005)
install(stand,'STON_122_Periodicals',(24,6.4,0))
table = parts('Hub study table', [
    (0,0,.735,1.6,.85,.038,'maple'),
    (0,0,.694,1.48,.72,.044,'graphite'),
    *[(s*.65,0,.366,.06,.06,.64,'graphite') for s in (-1,1)],
    *[(s*.65,0,.032,.062,.72,.046,'graphite') for s in (-1,1)],
    *[(s*.65,t*.31,.005,.055,.056,.01,'rubber') for s in (-1,1) for t in (-1,1)]
], .004)
for i, shade in enumerate(('ochre','stone')):
    chair = parts('Hub shell '+shade, [
        (0,0,-.028,.46,.46,.056,shade),
        (0,.219,.206,.455,.043,.328,shade),
        *[(s*.193,.195,.023,.025,.025,.15,'graphite') for s in (-1,1)],
        *[(s*.193,t*.195,-.26,.026,.026,.412,'graphite') for s in (-1,1) for t in (-1,1)],
        *[(s*.193,t*.195,-.472,.032,.032,.016,'rubber') for s in (-1,1) for t in (-1,1)]
    ],.006)
    y = (2.74,5.92)[i]
    install(table, f'STON_122_Study_{i+1}', (27.4,y,0))
    for j, (s,t) in enumerate([(s,t) for s in (-1,1) for t in (-1,1)]):
        key = f'{i+1}{j+1}'
        seat = install(chair, 'STON_122_Seat_'+key, (27.4+.39*s,y+.697*t,.48))
        if t < 0:
            seat.rotation_euler.z += math.pi
        seat['campus_id'] = 'stone_hall_ston_d3f479a/122/'+key
        seat['campus_role'], seat['campus_action'] = 'seat', 'sit'

# Original simplified relief of the overlapping profiles in Purdue HHS's dedication photos.
# Layered silhouettes share one mesh. Viewed facing east, positive v is left.
palette = [finish(name, rgb) for name,rgb in [
    ('chalk',(.94,.91,.82)), ('olive',(.43,.48,.048)), ('lemon',(.89,.72,.06)),
    ('navy',(.025,.056,.13)), ('spruce',(.055,.16,.13)), ('aqua',(.045,.31,.37)),
    ('sand',(.81,.67,.41)), ('lichen',(.24,.30,.065))]]
profile = [(-.79,0),(-.7,.48),(-.56,.82),(-.23,1.17),(-.21,1.43),
           (-.47,1.71),(-.57,2.01),(-.54,2.32),(-.41,2.52),(-.14,2.66),
           (.12,2.65),(.34,2.54),(.45,2.38),(.49,2.19),(.45,2.12),
           (.62,1.91),(.60,1.87),(.49,1.84),(.51,1.77),(.46,1.73),
           (.50,1.68),(.45,1.63),(.43,1.51),(.35,1.47),(.16,1.48),
           (.15,1.24),(.53,.91),(.76,.43),(.84,0)]
mesh = bpy.data.meshes.new('Connex profiles')
for mat in palette:
    mesh.materials.append(mat)
bm = bmesh.new()
for i,(u,direction,h,ink,shirt) in enumerate([
        (-2.59,-1,1,1,3),(-1.82,1,.93,6,5),(-1.17,-1,.89,3,6),
        (-.61,1,.95,2,1),(.09,-1,.99,4,3),(.8,-1,.84,1,2),
        (1.43,1,.88,5,4),(2.1,-1,.91,2,5),(2.75,1,.77,7,3)]):
    for layer, points, color in [(0,profile,0),(1,profile,ink),(2,profile[:4]+profile[-4:],shirt)]:
        scale = 1.045 if layer == 0 else 1
        verts = [bm.verts.new((-.0015*(3*i+layer), -u-x*direction*scale,
                               (z*scale-(scale-1)*1.38)*h)) for x,z in points]
        face = bm.faces.new(verts)
        face.material_index = color
        face.normal_update()
        if face.normal.x > 0:
            face.normal_flip()
bmesh.ops.triangulate(bm, faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.update()
art = install(mesh,'STON_122_Connex_profiles',(30.345,4.42,.19))
art['campus_id'] = 'stone_hall_ston_d3f479a/122/profiles'
art['campus_role'], art['campus_action'] = 'artwork','inspect'
# HHS clinical kitchen photos show square quarry tile. Use local metre coordinates
# for a single procedural finish instead of thousands of separate tile objects.
tile = finish('quarry', (.51,.208,.083))
tree = tile.node_tree
tex = tree.nodes.new('ShaderNodeTexCoord')
grid = tree.nodes.new('ShaderNodeTexBrick')
grid.offset = 0
for key,value in {'Color1':(.54,.212,.085,1), 'Color2':(.44,.155,.064,1),
                  'Mortar':(.17,.115,.09,1), 'Scale':1., 'Mortar Size':.0028,
                  'Mortar Smooth':.25, 'Brick Width':.23, 'Row Height':.23}.items():
    grid.inputs[key].default_value = value
tree.links.new(tex.outputs['Object'],grid.inputs['Vector'])
tree.links.new(grid.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
floor = parts('PCRC tile finish',[(0,0,0,12.32,11.0,.002,'quarry')])
install(floor,'STON_PCRC_Quarry_tile',(31.838,32.39,.002))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
