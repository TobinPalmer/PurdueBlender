"""TEL upper gallery. Refit the existing coffee counter in its GIS frame."""
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'e7eedc8379912dbf2c0a4b77f9a018dce7e26a3bdb3b2495db37bdd13bc2e170'
furn = bpy.data.objects['TEL_Interior_Furniture_Fixtures']
frame = Matrix.Translation((-297.1721,-162.4209,4.27)) @ Matrix.Rotation(math.radians(-.1077),4,'Z')
local = frame.inverted() @ furn.matrix_world
bm = bmesh.new()
bm.from_mesh(furn.data)
# Remove the solid upper bank, fronts and pulls, plus the solid brewer that
# enclosed its carafe. Keep the original backsplash, coffee pot and counter.
remove = set()
for v in bm.verts:
    x,y,z = local @ v.co
    if not (25.48 < x < 26.23 and 5.26 < y < 8.43):
        continue
    mat = furn.data.materials[next(iter(v.link_faces)).material_index].name
    if 1.51 < z < 2.37 and mat in ('TEL_Wood_WarmOak','TEL_Wood_Walnut','TEL_Stainless_Rail'):
        remove.add(v)
    if 5.55 < y < 5.89 and .93 < z < 1.31 and mat == 'TEL_Rack_MatteBlack':
        remove.add(v)

# Cut an actual opening through both the counter and the previous solid base.
# The original flush black rectangle is replaced by the inside of the bowl.
for v in bm.verts:
    x,y,z = local @ v.co
    if not (25.48 < x < 26.23 and 5.26 < y < 8.43):
        continue
    mat = furn.data.materials[next(iter(v.link_faces)).material_index].name
    if (.10 < z < .89 and mat == 'TEL_Wood_WarmOak') or (.87 < z < .94 and mat=='TEL_Counter_Granite'):
        remove.add(v)
    if 6.17 < y < 6.85 and 25.61 < x < 26.09 and .934 < z < .96 and mat in ('TEL_Stainless_Rail','TEL_Rack_MatteBlack'):
        remove.add(v)
assert len(remove) == 128 and all(e.other_vert(v) in remove for v in remove for e in v.link_edges)
bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
bm.to_mesh(furn.data)
bm.clear()
oak,walnut,steel,black,china,gold,opal,green,stone = range(9)
mats = ['Wood_WarmOak','Wood_Walnut','Stainless_Rail','Rack_MatteBlack',
        'Mug_White','Mug_Gold','Emissive_LED_Linear','Emissive_StatusGreen','Counter_Granite']


def emit(name, pivot):
    data = bpy.data.meshes.new(name)
    for mat in mats:
        data.materials.append(bpy.data.materials['TEL_'+mat])
    bmesh.ops.translate(bm,verts=list(bm.verts),vec=-Vector(pivot))
    bm.to_mesh(data)
    bm.clear()
    ob = bpy.data.objects.new('TEL • '+name,data)
    furn.users_collection[0].objects.link(ob)
    ob.matrix_world = frame @ Matrix.Translation(pivot)
    return ob


def paint(part, mat):
    for v in part['verts']:
        for face in v.link_faces:
            face.material_index = mat


def box(x,y,z,w,d,h,mat):
    m = Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    paint(bmesh.ops.create_cube(bm,size=1,matrix=m),mat)


def rod(a,b,r,mat):
    delta = Vector(b)-Vector(a)
    m = Matrix.Translation((Vector(a)+Vector(b))/2) @ delta.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=r,radius2=r,depth=delta.length,matrix=m),mat)


for x,w in [(25.515,.03),(26.136,.028)]:
    box(x,6.85,.4925,w,3.10,.775,oak)
for y in (5.315,8.385):
    box(25.826,y,.4925,.592,.03,.775,oak)
for x,w in [(25.583,.166),(26.117,.166)]:
    box(x,6.85,.905,w,3.14,.05,stone)
for y,d in [(5.753,.946),(7.607,1.626)]:
    box(25.85,y,.905,.368,d,.05,stone)
for x in [25.648,26.052]:
    box(x,6.51,.937,.044,.66,.014,steel)
    box(x+(.017 if x<25.85 else -.017),6.51,.848,.01,.56,.18,steel)
for y in [6.205,6.815]:
    box(25.85,y,.937,.36,.05,.014,steel)
    box(25.85,y+(.02 if y<6.51 else -.02),.848,.35,.01,.18,steel)
box(25.85,6.51,.758,.37,.57,.012,steel)
rod((25.80,6.51,.765),(25.80,6.51,.77),.044,black)
rod((25.80,6.51,.77),(25.80,6.51,.772),.034,steel)
rod((25.726,6.51,1.187),(25.726,6.51,1.221),.018,steel)
rod((25.58,6.51,1.04),(25.58,6.602,1.04),.015,steel)
emit('Break room sink and counter',(25.85,6.51,.93))
box(25.515,6.85,1.94,.03,3.10,.84,oak)
for z in (1.534,1.935,2.346):
    box(25.705,6.85,z,.35,3.10,.028,oak)
for j in range(6):
    box(25.705,5.325+j*.61,1.94,.35,.027,.785,oak)
for j in range(5):
    y = 5.63+j*.61
    box(25.81,y,1.515,.036,.56,.009,opal)
    for k in range(5):
        rod((25.69,y,1.55+k*.017),(25.69,y,1.565+k*.017),.122,china)
    for offset in (-.12,.12):
        rod((25.70,y+offset,1.95),(25.70,y+offset,2.051),.043,gold if j%2 else china)
        rod((25.70,y+offset,2.052),(25.70,y+offset,2.054),.037,black)
emit('Gallery cupboard shelves and china',(25.51,5.30,1.52))
for j in range(5):
    y = 5.63+j*.61
    box(25.898,y,1.94,.025,.58,.794,walnut)
    for z in (1.58,2.30):
        box(25.915,y,z,.012,.568,.063,walnut)
    for side in [-1,1]:
        box(25.915,y+side*.251,1.94,.012,.066,.657,walnut)
    for z in (1.63,1.78):
        rod((25.91,y-.214,z),(25.96,y-.214,z),.008,steel)
    rod((25.96,y-.214,1.618),(25.96,y-.214,1.792),.009,steel)
    door = emit(f'Gallery cabinet door {j+1}',(25.912,y+.29,1.543))
    door['campus_id'] = f'tel/gallery/cupboard/{j+1}'
    door['campus_action'],door['campus_role'] = 'swing','door'
    door['campus_axis'],door['campus_open_deg'] = 'Z',90.0

box(25.627,5.72,1.116,.094,.30,.36,black)
box(25.793,5.72,1.183,.238,.30,.075,black)
box(25.793,5.72,1.257,.238,.30,.073,steel)
box(25.913,5.72,1.257,.006,.159,.044,black)
box(25.918,5.773,1.257,.005,.02,.013,green)
rod((25.80,5.72,1.135),(25.80,5.72,1.145),.09,black)
for z in [ .98,1.105 ]:
    rod((25.87,5.72,z),(25.93,5.72,z),.011,black)
rod((25.93,5.72,.98),(25.93,5.72,1.105),.011,black)
emit('Gallery coffee brewer and carafe handle',(25.63,5.72,.935))
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
