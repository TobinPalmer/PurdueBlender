"""Blender 5.3.1 -b reviewed PSYC library -P psyc_bays.py -- OUTPUT"""
import hashlib
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

base = Path(bpy.data.filepath)
out = Path(sys.argv[-1]).resolve()
assert base != out
assert hashlib.sha256(base.read_bytes()).hexdigest() == '66906f1bb1a2591bed32c8455559bbfca0db1a0d20f9e099a7dc3ee4dabfb24c'
furniture = bpy.data.objects['PSYC_Reception_Counter_S0']
col = furniture.users_collection[0]
materials = bpy.data.objects['PSYC_CoreCorridors_S1'].data.materials

# Separate the six oak leaves that the original builder batched into the desktops.
bm = bmesh.new()
bm.from_mesh(furniture.data)
leaves = [v for v in bm.verts if 2.6 < v.co.y < 2.7]
assert len(leaves)==48 and all(e.other_vert(v) in leaves for v in leaves for e in v.link_edges)
bmesh.ops.delete(bm,geom=leaves,context='VERTS')
bm.to_mesh(furniture.data)
bm.free()
furniture.data.update()


# r04 has two overlapping south faces at every entrance reveal. Keep the
# full 2.8 m returns and remove the earlier 2.7 m strips occupying the same plane.
returns = bpy.data.objects['PSYC_Corridor_Wall_Return_S0']
bm = bmesh.new()
bm.from_mesh(returns.data)
bm.verts.ensure_lookup_table()
strips = [bm.verts[i] for i in range(5*8,17*8)]
assert all(2.56 < v.co.y < 2.74 for v in strips)
assert all(e.other_vert(v) in strips for v in strips for e in v.link_edges)
bmesh.ops.delete(bm,geom=strips,context='VERTS')
bm.to_mesh(returns.data)
bm.free()
returns.data.update()


def box(b,x,y,z,w,d,h,index):
    verts = bmesh.ops.create_cube(b,size=1)['verts']
    for v in verts:
        v.co = (x+w*v.co.x,y+d*v.co.y,z+h*v.co.z)
        for face in v.link_faces:
            face.material_index = index


def build(b,name,where=(0,0,0)):
    mesh = bpy.data.meshes.new(name)
    for mat in materials:
        mesh.materials.append(mat)
    b.to_mesh(mesh)
    b.free()
    mesh.update()
    ob = bpy.data.objects.new(name,mesh)
    col.objects.link(ob)
    ob.location = where
    return ob


door = bmesh.new()
box(door,.46,0,1.06,.92,.06,2.12,2)
box(door,.46,0,.155,.87,.064,.25,7)
for side in (-1,1):
    box(door,.822,side*.035,.932,.065,.011,.194,7)
    box(door,.822,side*.068,.97,.029,.064,.029,7)
    box(door,.762,side*.096,.97,.148,.022,.029,7)
leaf = build(door,'PSYC_Ground_Door')
walls = bmesh.new()
for i,x in enumerate((-30,-20,0,10,20,30)):
    obj = leaf if not i else leaf.copy()
    if i:
        col.objects.link(obj)
    obj.name=f'PSYC_Ground_Door_{i+1:02}'
    obj.location=(x-.46,2.68,.17)
    obj['campus_id']=f'psychological_sciences/ground/door-{i+1:02}'
    obj['campus_action'],obj['campus_role']='swing','door'
    obj['campus_axis'],obj['campus_open_deg']='Z',90.
    # Close the unframed strips beside the door, keeping each 0.93 m opening.
    for s in (-1,1):
        box(walls,x+s*.958,2.65,1.51, .984,.154,2.72,0)
        box(walls,x+s*.497,2.65,1.224,.059,.193,2.148,1)
        box(walls,x+s*.988,2.65,.202,.922,.17,.104,1)
    box(walls,x,2.65,2.586,.932,.154,.568,0)
    box(walls,x,2.65,2.328,1.055,.193,.06,1)
    for z in (.39,1.2,2.08):
        box(walls,x-.464,2.71,z,.023,.034,.105,7)
    # Continue upper-floor ceiling finishes inside the existing first-floor rooms.
    left = x-4.16 if x else -2.97
    width = x+4.16-left
    box(walls,left+width/2,7.45,2.889,width,9.44,.038,5)
    for j in range(1,15):
        box(walls,left+width/2,2.73+j*.63,2.868,width,.014,.004,4)
    for j in range(1,7):
        box(walls,left+j*width/7,7.45,2.864,.014,9.44,.005,4)
    for dx in (-1.8,1.8):
        box(walls,x+dx,10.12,2.844,1.21,.58,.028,6)
    for s in (-1,1):
        if x or s>0:
            box(walls,x+s*4.158,7.45,.205,.023,9.44,.11,1)

# The standalone observation pane had no supporting wall. Leave an open side passage.
for a,b in ((-22.98,-21.25),(-18.75,-15.83)):
    box(walls,(a+b)/2,9.25,1.51,b-a,.139,2.72,0)
box(walls,-20,9.25,.74,2.5,.139,1.18,0)
box(walls,-20,9.25,2.575,2.5,.139,.59,0)
for z in (1.33,2.28):
    box(walls,-20,9.25,z,2.57,.18,.054,1)
for x in (-21.25,-18.75):
    box(walls,x,9.25,1.805,.055,.18,.95,1)
# Counter supports and kneehole. Two table tops and six monitors in the central bay floated.
for x in (-21.25,-18.75):
    box(walls,x,6.445,.485,.095,.718,.67,2)
box(walls,-20,6.146,.536,2.407,.056,.568,2)
for y in (6.45,8.45):
    for x in (8.32,11.68):
        box(walls,x,y,.505,.074,.754,.71,7)
    for x in (8.9,10,11.1):
        box(walls,x,y,1.018,.257,.18,.036,1)
        box(walls,x,y,1.098,.048,.048,.124,7)
        box(walls,x,y,1.34,.451,.105,.329,9)
for x in (0,20,27.9,30,32.1):
    box(walls,x+.731,7.45,.50,.057,.66,.70,7)
# The paired return panels stop a metre short at the joints between rooms.
# Keep rear access from the ends. Only span the breaks between existing returns.
for x in (-25,5,15,25):
    box(walls,x,2.65,1.51,1.5,.16,2.72,0)
    box(walls,x,2.563,.203,1.5,.014,.106,1)
    box(walls,x,2.558,1.51,.215,.025,2.72,2)
for left,right in ((-34.46,-14.55),(-2.8,34.46)):
    mid=(left+right)/2
    box(walls,mid,.202,2.89,right-left,4.73,.036,5)
    for n in range(1,int((right-left)/1.22)+1):
        box(walls,left+n*1.22,.202,2.868,.014,4.73,.008,4)
    for n in range(1,8):
        box(walls,mid,-2.16+n*.59,2.86,right-left,.014,.007,4)
# The existing ceiling at the room thresholds left the approach unlit.
for x in (-32,-28,-24,-20,-16,0,4,8,12,16,20,24,28,32):
    box(walls,x,1.12,2.81,1.24,.62,.052,4)
    box(walls,x,1.12,2.777,1.19,.57,.015,6)
    light=bpy.data.lights.new('PSYC hall troffer','AREA')
    light.shape='RECTANGLE'
    light.size,light.size_y,light.energy=1.18,.56,39
    lamp=bpy.data.objects.new(f'PSYC_Ground_Troffer_{x}',light)
    col.objects.link(lamp)
    lamp.location=(x,1.12,2.759)
for y in (6.45,8.45):
    s=-1 if y<7 else 1
    for x in (8.9,10,11.1):
        box(walls,x,y+s*.243,1.017,.434,.139,.034,1)
        box(walls,x+.325,y+s*.234,1.021,.069,.10,.042,7)
build(walls,'PSYC_Ground_Casings_and_Fitout')

chair=bmesh.new()
box(chair,0,0,-.045,.49,.49,.09,9)
box(chair,0,.222,.205,.48,.054,.318,9)
for dx in (-.197,.197):
    box(chair,dx,.222,.002,.026,.026,.155,7)
    for dy in (-.197,.197):
        box(chair,dx,dy,-.275,.032,.032,.37,7)
seat=build(chair,'PSYC_Station_Chair')
for i in range(6):
    obj=seat if i==0 else seat.copy()
    if i:
        col.objects.link(obj)
    obj.location=((8.9,10,11.1)[i%3],5.73 if i<3 else 9.17,.61)
    obj.rotation_euler.z=3.14159265 if i<3 else 0
    obj.name=f'PSYC_Station_Chair_{i+1:02}'
    obj['campus_id']=f'psychological_sciences/ground/seat-{i+1:02}'
    obj['campus_action'],obj['campus_role']='sit','seat'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
