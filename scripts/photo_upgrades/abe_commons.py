"""ABE commons return stair and study tables. Run from repository root."""
import hashlib
import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path('audit/agricultural_and_biological_engineering_abe/second_pass/scripts').resolve()))
from abe_core import local_to_uv, uvz_to_local
from abe_mesh import MeshBuilder

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == (
    '717223b08fa5a676e04f64148987d83c7943558febfcec530b5a4d0b3edc5af0'
)
furn = bpy.data.objects['ABE_Interior_L1_Furnishings']
col = furn.users_collection[0]
root = furn.parent
bm = bmesh.new()
bm.from_mesh(furn.data)
remove = []
for v in bm.verts:
    u, w = local_to_uv(v.co.x, v.co.y)
    if -15.1 < u < -8.8 and 9.1 < w < 11.7 and .3 < v.co.z < 5.25:
        remove.append(v)
assert len(remove) == 18*8 + 2*16, len(remove)
# Old tubular legs would be entirely inside the new slab ends.
for v in bm.verts:
    u, w = local_to_uv(v.co.x, v.co.y)
    if (min(abs(abs(u-x)-1.65) for x in (-6.5,2.5)) < .03
            and abs(abs(w-6.6)-.45) < .03 and v.co.z < .91):
        remove.append(v)
assert len(remove) == 18*8 + 2*16 + 8*16, len(remove)
bmesh.ops.delete(bm, geom=remove, context='VERTS')
bm.to_mesh(furn.data)
bm.free()
furn.data.update()
mats = {m.name[4:].lower():m for m in bpy.data.materials if m.name.startswith('ABE_')}
concrete, steel, glass = 'concrete', 'brushed_stainless', 'glass_int'
stair = MeshBuilder('ABE • Commons return stair and landings', mats)
guard = MeshBuilder('ABE • Commons glass guards and stainless rails', mats)
# Keep carpet on the walking face only, including the slab above the landing.
for level in (2,3):
    mesh = bpy.data.objects[f'ABE_Interior_L{level}_Space'].data
    mesh.materials.append(mats[concrete])
    for face in mesh.polygons:
        if mesh.materials[face.material_index] == mats['hex_carpet'] and face.normal.z < .5:
            face.material_index = len(mesh.materials)-1
rise = 1.95/11
# Two ten-tread runs with the landings taking the eleventh rise.
for x, direction, y, floor in [(-10.65,-1,10.58,.20),(-13.85,1,8.42,2.15)]:
    # A single cast section per flight, with a continuous inclined soffit.
    profile = [(x,floor)]
    for i in range(10):
        a,b = sorted((x+direction*i*.32, x+direction*(i+1)*.32))
        z = floor + (i+1)*rise
        profile.extend([(x+direction*i*.32,z),(x+direction*(i+1)*.32,z)])
        nose = x+direction*i*.32
        stair.box(nose+.012*direction-.01,nose+.012*direction+.01,
                  y+.055,y+1.745,z,z+.003,'bronze_dark')
    profile.append((x+direction*3.2,floor+10*rise-.32))
    if floor > 1:
        profile.append((x,floor-.32))
    else:
        profile.append((x+direction*.32*.32/rise,floor))
    rings = [[stair.bm.verts.new(uvz_to_local(u,v,h)) for u,h in profile]
             for v in (y,y+1.80)]
    left,right = rings
    for verts in [left,right]+[[left[i-1],right[i-1],right[i],left[i]] for i in range(len(left))]:
        face = stair.bm.faces.new(verts)
        face.material_index = stair._mid(concrete)
        face.normal_update()
        stair._assign_planar_uv(face)
    for edge in (y+.04, y+1.76):
        def p(t,h):
            return (x+direction*.32*t, edge, floor+(t+1)*rise+h)
        for t in (0, 2.5, 5, 7.5, 10):
            guard.pipe(p(t,-.10),p(t,1.02),.022,steel)
        for t in (0,2.5,5,7.5):
            guard.quad_uv(p(t+.09,.055),p(t+2.41,.055),
                          p(t+2.41,.995),p(t+.09,.995),glass)
        guard.pipe(p(0,1.035),p(10,1.035),.028,steel,12)
stair.box(-15.75,-13.85,8.42,12.38,1.89,2.15,concrete)
stair.box(-10.65,-8.60,8.15,10.22,3.84,4.10,concrete)
for x in (-15.47,-14.09):
    for y in (8.69,12.1):
        stair.box(x-.105,x+.105,y-.105,y+.105,.2,1.89,concrete)
stair.box(-8.92,-8.66,9.82,10.08,.20,3.84,concrete)
walk = stair.to_object(col,root)
walk['campus_role'] = 'stairs'
walk['rise_m'] = rise
walk['riser_count'] = 22

def balustrade(x,y,a,b,z,n):
    def point(t,h):
        return (x+(a-x)*t/n,y+(b-y)*t/n,z+h)
    for i in range(n+1):
        guard.pipe(point(i,0),point(i,1.03),.022,steel)
    for i in range(n):
        guard.quad_uv(point(i+.03,.065),point(i+.97,.065),
                      point(i+.97,1.0),point(i+.03,1.0),glass)
    guard.pipe(point(0,1.035),point(n,1.035),.028,steel,12)

balustrade(-15.71,8.46,-15.71,12.34,2.15,3)
for y in (8.46,12.34):
    balustrade(-15.67,y,-13.89,y,2.15,2)
balustrade(-10.61,10.18,-8.64,10.18,4.1,2)
balustrade(-8.64,10.14,-8.64,8.12,4.1,2)
balustrade(-16.20,8.08,-10.69,8.08,4.1,4)
balustrade(-10.65,8.12,-10.65,8.42,4.1,1)
guard.to_object(col,root)

# Flad 04 and 12 show rectangular light timber table ends, dark seats
# and linear overhead light strips across the study area.
study = MeshBuilder('ABE • Commons study ends and task lighting',mats)
for x in (-6.5,2.5):
    for side in (-1,1):
        c = x+side*1.65
        study.box(c-.06,c+.06,6,7.20,.20,.92,'maple_top')
    study.box(x-1.58,x+1.58,6.52,6.68,.81,.92,'bronze_dark')
    for dx in (-.92,.92):
        study.box(x+dx-.13,x+dx+.13,6.538,6.662,.97,.977,'brushed_stainless')
        for port in (-.055,.055):
            study.box(x+dx+port-.025,x+dx+port+.025,6.57,6.63,.977,.98,'bronze_dark')
    for dx in (-1.45,0,1.45):
        study.box(x+dx-.036,x+dx+.036,4.32,7.95,3.746,3.8,'metal_silver')
        study.box(x+dx-.026,x+dx+.026,4.35,7.92,3.735,3.746,'emit_cool')
study.to_object(col,root)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
