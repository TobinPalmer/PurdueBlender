"""Adapt the central State Street bays to the chapter's 2020 suite description.
Pass build_phi_delta_theta_258cddd_second_pass.py and the output file after --.
"""
import hashlib

from pathlib import Path
import runpy
import sys

import bmesh
import bpy
from mathutils import Vector

source, output = map(Path,sys.argv[-2:])
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='585abe6f4b1e1f94fb5de302445c658d26bbf24528b8b34e42212c2c9feb63d3'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='fb95d2dcfaa5a5a6b867fee62c53026b9bd57ae5c62293aaa3c225643a097475'
lib = runpy.run_path(str(source))
world = lib['to_world']
asset = bpy.data.collections[lib['COLL_NAME']]
interior = bpy.data.objects['PDT_Interior']
bm = bmesh.new()
bm.from_mesh(interior.data)
base = world(0,0,0)
u,v = (world(1,0,0)-base),(world(0,1,0)-base)
coords = {}
for vert in bm.verts:
    p = interior.matrix_world@vert.co-base
    if p.z>3.94 and 8.4<p.x<12.1 and .68<p.y<7.4:
        coords[vert] = (p.dot(u),p.dot(v),p.z)

for floor,z in [(2,3.954),(3,7.254)]:
    # Match complete components only. Retain the original desk, art and ceiling.
    remove = set()
    for vert,(x,y,h) in coords.items():
        if not z-.001<h<z+3.141:
            continue
        if (any(abs(x-wall)<.109 for wall in (8.75,11.85)) and
            any(abs(y-end)<.0004 for end in (.702,7.17,.78,7.094))):
            remove.add(vert)
        if 10.6<x<11.72 and 2.27<y<6.01 and h<z+1.07:
            remove.add(vert)
        if 10.1<x<10.58 and 2.97<y<4.81 and h<z+.02:
            remove.add(vert)
    assert all(e.other_vert(p) in remove for p in remove for e in p.link_edges)
    assert len(remove)>480
    for p in remove:
        del coords[p]
    bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
    b = lib['UVBuilder'](f'PDT | F{floor} suite common room',bpy.data.materials)
    for x in (8.75,11.85):
        b.add_wall_v_punched(x-.07,x+.07,.702,7.17,z,z+3.14,[(1.26,2.23,z,z+2.15)],'PDT_Plaster_Cream')
        for side in (-1,1):
            a,c=sorted((x+side*.07,x+side*.105))
            for low,high in ((.78,1.19),(2.30,7.094)):
                b.add_box(a,c,low,high,z+.004,z+.135,'PDT_Enamel_White')
            for y in (1.225,2.265):
                b.add_box(a,c,y-.035,y+.035,z,z+2.15,'PDT_Enamel_White')
            b.add_box(a,c,1.19,2.3,z+2.15,z+2.22,'PDT_Enamel_White')
    lib['add_bookcase'](b,8.91,9.24,5.31,6.83,z,z+1.94,open_face='E')
    lib['add_rug'](b,9.49,11.23,5.12,6.79,z)
    b.add_box(11.04,11.66,5.21,6.21,z+.71,z+.77,'PDT_Oak_Medium')
    for x in (11.11,11.59):
        for y in (5.28,6.14):
            b.add_box(x-.035,x+.035,y-.035,y+.035,z+.013,z+.71,'PDT_Oak_Dark')
    for j in range(3):
        b.add_box(11.16+.017*j,11.47+.017*j,5.87,6.10,z+.77+.046*j,z+.816+.046*j,'PDT_Book_'+str(j))
    b.to_object(asset,interior.parent)
    for key,x,y,yaw in [("north",11.37,6.59,180),('sofa',11.23,3.91,0)]:
        builder = lib['UVBuilder'](f'PDT | F{floor} common {key}',bpy.data.materials)
        if key=='sofa':
            lib['add_mission_sofa'](builder,x,y,z,2.04,'W')
        else:
            lib['add_mission_chair'](builder,x,y,z+.014,yaw,seat_mat='PDT_Fabric_Azure')
        ob = builder.to_object(asset,interior.parent)
        pivot = world(x,y,z+(.47 if key=='sofa' else .48))
        for vertex in ob.data.vertices:
            vertex.co -= pivot
        ob.location = pivot
        ob.data.update()
        ob['campus_id'] = f'pdt/suite/{floor}/{key}'
        ob['campus_role'],ob['campus_action'] = 'seat','sit'

bm.to_mesh(interior.data)
bm.free()
interior.data.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True)
