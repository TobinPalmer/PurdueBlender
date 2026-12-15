"""Recessed storage in the six existing second-floor wardrobes."""
import hashlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='488767b05c63539d4efd411572ef26aa9e118e0782530569a2f715bff65c0f95'
frame=Matrix.Translation((-297.468980,242.126085,3.95)) @ Matrix.Rotation(math.radians(-.4124),4,'Z')
stations=[(4.58,1.03,-1),(16.02,1.03,1),(4.58,7.63,-1),(13.33,12.68,-1),(13.33,17.18,-1),(16.22,24.40,1)]
bm=bmesh.new()
for key in ['Int_FurnWood','Int_WoodTrim','Int_Hardware']:
    ob=bpy.data.objects[key]
    bm.from_mesh(ob.data)
    inv=frame.inverted() @ ob.matrix_world
    points={v:inv@v.co for v in bm.verts}
    removed=set()
    for x,y,side in stations:
        group={v for v,(u,w,h) in points.items() if abs(u-x)<.33 and abs(w-y)<.45 and 0<h<1.93}
        assert len(group)=={"Int_FurnWood":8,"Int_WoodTrim":16,"Int_Hardware":24}[key]
        assert all(e.other_vert(v) in group for v in group for e in v.link_edges)
        removed.update(group)
    bmesh.ops.delete(bm,geom=list(removed),context="VERTS")
    bm.to_mesh(ob.data)
    bm.clear()

col=ob.users_collection[0]
oak,dark,brass,cream,blue,navy,gold=range(7)


def part(name):
    data=bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.clear()
    for suffix in ['Int_OakWarm','Int_OakDark','Brass','Fab_Cream','Fab_SkyBlue','Fab_Navy','Fab_Gold']:
        data.materials.append(bpy.data.materials['AXD_'+suffix])
    return data


def box(x,y,z,w,d,h,mat):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def rod(a,b,r,mat):
    axis=Vector(b)-Vector(a)
    m=Matrix.Translation((Vector(a)+Vector(b))/2) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,segments=10,cap_ends=True,radius1=r,radius2=r,
                                   depth=axis.length,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


# Shared carcass with upper shelf, hanging rail and shoe shelf.
box(-.27,0,.969,.02,.88,1.902,oak)
for y in [-.427,.427]:
    box(.01,y,.969,.54,.026,1.902,oak)
for z in [.095,.387,1.59,1.905]:
    box(.01,0,z,.54,.828,.027,oak)
box(-.018,0,.049,.49,.82,.062,dark)
rod((.015,-.414,1.495),(.015,.414,1.495),.014,brass)
for y in [-.296,-.174,-.104,.135,.255]:
    rod((.015,y,1.496),(.015,y,1.399),.005,brass)
    for s in [-1,1]:
        rod((.015,y,1.4),(.015+s*.19,y,1.313),.012,oak)
    rod((-.175,y,1.313),(.205,y,1.313),.008,oak)
for i,mat in enumerate([blue,navy,cream,gold]):
    box(.042,-.201,1.635+.059*i,.342,.32,.058,mat)
for y in [-.202,.202]:
    box(.023,y,.203,.406,.37,.183,navy)
    box(.227,y,.203,.005,.116,.05,cream)
body=part('Alpha Xi • suite wardrobe')
leaves={}
for side in [-1,1]:
    box(-.014,-side*.212,.943,.026,.415,1.812,oak)
    for y in [.033,.39]:
        box(.005,-side*y,.943,.012,.052,1.798,dark)
    for z in [.071,.687,1.815]:
        box(.005,-side*.212,z,.012,.305,.055,dark)
    for z in [.899,1.049]:
        rod((.011,-side*.385,z),(.05,-side*.385,z),.008,brass)
    rod((.05,-side*.385,.89),(.05,-side*.385,1.058),.01,brass)
    leaves[side]=part('Alpha Xi • wardrobe leaf '+str(side))
for room,(x,y,facing) in enumerate(stations,1):
    base=frame @ Matrix.Translation((x,y,0)) @ Matrix.Rotation(0 if facing==1 else math.pi,4,'Z')
    name=f'Alpha Xi • L2 wardrobe {room:02}'
    shell=bpy.data.objects.new(name,body)
    col.objects.link(shell)
    shell.matrix_world=base
    for side,label in [(-1,'left'),(1,'right')]:
        door=bpy.data.objects.new(name+' '+label,leaves[side])
        col.objects.link(door)
        door.matrix_world=base @ Matrix.Translation((.314,.425*side,.024))
        door['campus_id']=f'axd/l2/wardrobe/{room}/{label}'
        door['campus_action'],door['campus_role']='swing','door'
        door['campus_axis'],door['campus_open_deg']='Z',90.*side
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
