"""Apply the Stewart r05 details to the exact r04 library.
blender -b stewart_center_r04.blend -P build_stewart_center_second_pass_r05.py -- /absolute/output.blend
"""
import bpy
from pathlib import Path
import hashlib
import math
import sys

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '0db1d493b2854cc1f95926df5857c4764e420df77cea4580180cdd37fd30f492'
coll = bpy.data.collections['Asset_stewart_center']
root = bpy.data.objects['AssetRoot_stewart_center']
assert root.matrix_world.is_identity
parts = {}


def add(name, data):
    ob = bpy.data.objects.new('STW5_' + name, data)
    coll.objects.link(ob)
    ob.parent = root
    return ob


def box(group, mat, x0, x1, y0, y1, z0, z1):
    v, f = parts.setdefault((group, mat), ([], []))
    i = len(v)
    v.extend((x,y,z) for z in (z0,z1) for y in (y0,y1) for x in (x0,x1))
    for q in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)):
        f.append(tuple(i+k for k in q))


# pt_welcome_5114: lettering is on the maple front, not a blank black slab.
# Match the obverse and back of the reception island without moving the desk.
m = bpy.data.objects['STW2_Welcome_BlackMatte'].data
panel = [v for v in m.vertices if -39.14 < v.co.y < -39.09 and 48.59 < v.co.x < 52.41]
assert len(panel) == 8
for v in panel:
    v.co.y += .14
box('Reception', 'Maple', 48.58,52.42,-39.015,-39.0,1.16,2.13)
for body,z in [('BOILERMAKER',1.87),('STATION',1.59)]:
    font = bpy.data.curves.new(body, 'FONT')
    font.body, font.size, font.align_x, font.align_y = body,.285,'CENTER','CENTER'
    font.extrude = .006
    font.materials.append(bpy.data.materials['Stewart2_BlackMatte'])
    ob = add(body, font)
    ob.location = (50.5,-39.017,z)
    ob.rotation_euler.x = math.pi/2
for x in (48.2,52.8):
    box('Desk terminal','SteelBlack',x-.14,x+.14,-38.54,-38.32,2.2,2.22)
    box('Desk terminal','SteelBlack',x-.025,x+.025,-38.45,-38.40,2.22,2.40)
    box('Desk terminal','BlackMatte',x-.29,x+.29,-38.455,-38.41,2.4,2.73)
    box('Desk terminal','Screen',x-.27,x+.27,-38.41,-38.407,2.42,2.71)

# The 12 r04 seats were isolated rectangular cushions. Retain their plan coordinates.
for x,y,half,side in ([(x,y,.25,1) for x in (48.6,51.0) for y in (-44.15,-42.2)] +
                      [(55.8+i*.9,y,.24,s) for i in range(4) for y,s in ((-44.,-1),(-41.4,1))]):
    for dx in (-.18,.18):
        for dy in (-.17,.17):
            box('Seat frames','SteelBlack',x+dx-.014,x+dx+.014,y+dy-.014,y+dy+.014,1.1,1.52)
    back = y+side*(half-.036)
    box('Seat backs','SteelBlack',x-.22,x+.22,back-.02,back+.02,1.60,1.97)

# Loeb, conv_loeb_house: a continuous luminous arc under each ceiling cloud.
# Narrow chord segments keep the illuminated edge just below the wood.
for xc in (-47.5,-55.,-62.5):
    for i in range(48):
        y0 = 9 + i*26/48
        y1 = 9 + (i+1)*26/48
        x = xc + 1.65 + .9*((y0+y1-44)/26)**2
        box('Loeb curved cove','WoodPanel',x-.095,x+.095,y0,y1,11.105,11.20)
        box('Loeb curved cove','CoveLine',x+.025,x+.085,y0,y1,11.08,11.105)

# ea_1336 and pced_stew_clean: repeated sill lines, finish caps, and door pulls.
for y0,y1 in ((17.2,20.47),(20.67,23.93),(24.13,27.4)):
    box('West sill','FrameSilver',-74.24,-74.03,y0,y1,1.10,1.145)
for y in (16.,28.6):
    for sign in (-1,1):
        cy = y + sign*.115
        box('West pull','Rail',-74.125,-74.1,cy-.014,cy+.014,.72,1.03)
        for z in (.72,1.01):
            box('West pull','Rail',-74.1,-74.03,cy-.014,cy+.014,z,z+.02)
for (group,mat),(verts,faces) in parts.items():
    mesh = bpy.data.meshes.new(group+' '+mat)
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(bpy.data.materials['Stewart2_'+mat])
    mesh.update()
    add(mesh.name,mesh)

# Warm overhead task lighting at reception and on the previously unlit office side.
for x,y in ((43,-38),(48,-36),(53,-36),(57,-36),(50,-40),(57,-43)):
    lamp = bpy.data.lights.new('Welcome overhead','AREA')
    lamp.energy, lamp.size, lamp.color = 170, 2.3, (1,.86,.67)
    ob = add('Welcome overhead',lamp)
    ob.location = (x,y,4.35)
root['second_pass_revision'] = 'r05'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()), compress=True)
