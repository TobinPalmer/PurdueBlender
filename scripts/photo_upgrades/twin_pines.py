"""Twin Pines west porch and stair hall, using S06, S15 and S17."""
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '719b61d3b7a0555cca387f9b379277a7c4804eea404c120487b29668701e082f'
col = next(c for c in bpy.context.scene.collection.children if c.name.startswith('Asset_'))
oak, iron, enamel, glass, brass = range(5)
materials = ['Oak.003', 'Bronze frames', 'Painted warm white', 'Opal glass', 'Brushed brass']
bm = bmesh.new()


def put(name, data, pos):
    ob = bpy.data.objects.new('Twin Pines • '+name, data)
    col.objects.link(ob)
    ob.location = pos
    return ob


def batch(name, pivot):
    mesh = bpy.data.meshes.new(name)
    for mat in materials:
        mesh.materials.append(bpy.data.materials[mat])
    bmesh.ops.translate(bm, verts=list(bm.verts), vec=-Vector(pivot))
    bm.to_mesh(mesh)
    bm.clear()
    return put(name, mesh, pivot)


def paint(verts, mat):
    for v in verts:
        for face in v.link_faces:
            face.material_index = mat


def box(pos, size, mat, pitch=0):
    transform = Matrix.Translation(pos) @ Matrix.Rotation(-pitch, 4, 'Y') @ Matrix.Diagonal((*size, 1))
    paint(bmesh.ops.create_cube(bm, size=1, matrix=transform)['verts'], mat)


def rod(a, b, r, mat, top=None):
    delta = Vector(b)-Vector(a)
    transform = Matrix.Translation((Vector(a)+Vector(b))/2) @ delta.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r,
                                radius2=top or r, depth=delta.length, matrix=transform)['verts'], mat)


# Replace sparse square pickets with a turned run between the existing newels.
old = [o for o in col.all_objects if o.name.startswith('Stair baluster')]
assert len(old) == 12
for o in old:
    bpy.data.objects.remove(o, do_unlink=True)
pitch = math.atan2(2.71, 3.86)
box((-334.19,75.203,2.238), (4.64,.102,.217), oak, pitch)
box((-334.19,75.147,2.274), (4.64,.025,.042), oak, pitch)
for j in range(25):
    x = -335.94+j*.145
    z = 1.62+(x+336.12)*2.71/3.86
    for a,b,r,t in [(-.657,-.52,.023,.023),(-.52,-.47,.028,.017),
                    (-.47,-.23,.017,.012),(-.23,-.19,.012,.027),
                    (-.19,-.15,.027,.019),(-.15,-.03,.019,.019)]:
        rod((x,75.217,z+a),(x,75.217,z+b),r,oak,t)
batch('Foyer oak balustrade',(-336.087,75.196,.71))
# Bridge the sawtooth gaps behind the stringer with a continuous plaster return.
box((-334.19,75.234,2.093),(4.54,.054,.213),enamel,pitch)
batch('Stair soffit return',(-334.19,75.234,2.093))
old_label = bpy.data.objects['Tp']
assert old_label.data.body == 'Tp'
bpy.data.objects.remove(old_label, do_unlink=True)
script = bpy.data.curves.new('Script TP', 'CURVE')
script.dimensions = '3D'
script.bevel_depth = .016
script.bevel_resolution = 2
script.use_fill_caps = True
script.materials.append(bpy.data.materials['Painted warm white'])
for path in [
    [(-.298,.154),(-.323,.18),(-.28,.246),(-.085,.254),(.017,.277)],
    [(-.099,.252),(-.134,.05),(-.207,-.069),(-.27,-.04),(-.243,.01)],
    [(-.025,.015),(.023,.082),(.192,.125),(.249,.067),(.202,-.024),(.076,-.061)],
    [(.106,.116),(.048,-.159),(-.022,-.219),(-.046,-.18)]]:
    s = script.splines.new('BEZIER')
    s.bezier_points.add(len(path)-1)
    for point,(u,v) in zip(s.bezier_points,path):
        point.co = (u,0,v)
        point.handle_left_type = point.handle_right_type = 'AUTO'
put('Foyer script TP',script,(-334.39,75.238,1.312))

# Cage lantern in place of a generic disk. Keep the circulation path clear.
for name in ['Stem.010','Shade.004','Rim.004']:
    ob = bpy.data.objects[name]
    assert abs((ob.matrix_world @ Vector(ob.bound_box[0])).x + 338) < .4
    bpy.data.objects.remove(ob, do_unlink=True)
x,y = -336.69,74.41
rod((x,y,3.38),(x,y,3.429),.099,iron)
rod((x,y,3.22),(x,y,3.4),.014,iron)
for dx in [-.19,.19]:
    for dy in [-.19,.19]:
        a,b = x+dx,y+dy
        rod((a,b,2.82),(a,b,3.13),.012,iron)
        rod((a,b,3.13),(x,y,3.25),.012,iron)
        rod((a,b,2.82),(x,y,2.715),.012,iron)
        for z in [2.82,3.13]:
            if dx>0: rod((a,b,z),(a-.38,b,z),.011,iron)
            if dy>0: rod((a,b,z),(a,b-.38,z),.011,iron)
        rod((x+dx*.47,y+dy*.47,2.865),(x+dx*.47,y+dy*.47,3.065),.023,glass)
rod((x,y,2.85),(x,y,3.23),.02,iron)
for d in [-1,1]:
    rod((x-.09,y-.09*d,2.87),(x+.09,y+.09*d,2.87),.014,iron)
batch('Foyer lantern',(x,y,3.425))['fixture_group']='twin-pines/foyer'
light = bpy.data.lights.new('Foyer warm lamp','POINT')
light.energy, light.shadow_soft_size, light.color = 72,.19,(1,.83,.65)
put('Lantern light',light,(x,y,2.968))['fixture_group']='twin-pines/foyer'

# Wall telephone adjacent to the upholstered chair.
x = -337.38
box((x,76.809,1.97),(.231,.115,.264),iron)
box((x+.038,76.746,1.975),(.122,.015,.173),enamel)
for i in range(3):
    for j in range(4):
        box((x+.004+i*.034,76.735,2.025-j*.035),(.024,.012,.021),iron)
rod((x-.077,76.7,1.884),(x-.077,76.7,2.061),.026,iron)
for z in [1.871,2.071]:
    rod((x-.077,76.673,z),(x-.077,76.755,z),.046,iron)
for i in range(24):
    def cord(t):
        return (x-.08+.125*t,76.73,1.84-1.64*t*(1-t))
    rod(cord(i/24),cord((i+1)/24),.007,iron)
batch('Wall telephone',(x,76.866,1.97))

# S06 shows a pale lintel with dark numerals and scrolls on the porch capitals.
box((-340.248,74.65,2.887),(.144,1.183,.25),enamel)
for y in [69.05,73.10,76.15]:
    for side in [-1,1]:
        cy = y + side*.145
        rod((-342.068,cy,3.208),(-341.66,cy,3.208),.081,enamel)
        for i in range(30):
            def scroll(t):
                r = .076-.065*t
                return (-342.075,cy+side*r*math.cos(9*t),3.208+r*math.sin(9*t))
            rod(scroll(i/30),scroll((i+1)/30),.009,enamel)
batch('Ionic capitals and lintel',(-341.85,73.1,3.208))
font = bpy.data.curves.new('House numerals','FONT')
font.body, font.size, font.space_character = '322',.201,1.4
font.align_x, font.align_y, font.extrude = 'CENTER','CENTER',.009
font.materials.append(bpy.data.materials['Bronze frames'])
put('Waldron address',font,(-340.324,74.65,2.887)).rotation_euler=(math.pi/2,0,-math.pi/2)
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
