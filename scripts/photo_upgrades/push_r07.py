"""PUSH lobby seating and lab reception. Use the CAPS review as input."""
from math import radians
from pathlib import Path
import hashlib
import sys

import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'f433d5e22c1ec3d674f6fee9834762d89bfdfc07f58ee23b63276f0e988e2ff5'
asset = bpy.data.collections['Asset_student_health_center_push_1200c3b']
root = bpy.data.objects['AssetRoot_student_health_center_push_1200c3b']
origin = Vector((-205.407503363,330.613891019,0))
rot = Matrix.Rotation(radians(-50.6569950969),3,'Z')
for obj in list(asset.all_objects):
    if obj != root and not obj.parent:
        obj.parent = root
mats = [bpy.data.materials['PUSH_'+key] for key in
        ['Reception_Navy','Quartz_White','Dark_Oak','CAPS_Sage_Wall','Medical_Blue','Rubber_Baseboard']]
verts,faces,inks = [],[],[]


def box(x,y,z,w,d,h,ink):
    i = len(verts)
    verts.extend((x+a*w/2,y+b*d/2,z+c*h/2) for c in (-1,1)
                 for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)])
    for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        faces.append(tuple(i+n for n in face))
        inks.append(ink)


def letters(body,x,y,z,size,ink):
    curve = bpy.data.curves.new('PUSH type','FONT')
    curve.body = body
    curve.size = size
    curve.align_x = curve.align_y = 'CENTER'
    curve.extrude = .001
    ob = bpy.data.objects.new('Sign',curve)
    asset.objects.link(ob)
    mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    i = len(verts)
    verts.extend((x+v.co.x,y-v.co.z,z+v.co.y) for v in mesh.vertices)
    for face in mesh.polygons:
        faces.append(tuple(i+n for n in face.vertices))
        inks.append(ink)
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(curve)
    bpy.data.meshes.remove(mesh)


def finish(name,pivot,key):
    data = bpy.data.meshes.new(name)
    data.from_pydata([rot @ (Vector(v)-Vector(pivot)) for v in verts],[],faces)
    for mat in mats:
        data.materials.append(mat)
    for face,ink in zip(data.polygons,inks):
        face.material_index = ink
    data.update()
    obj = bpy.data.objects.new(name,data)
    asset.objects.link(obj)
    obj.parent = root
    obj.location = origin+rot @ Vector(pivot)
    obj['campus_id'] = 'push/'+key
    obj['campus_role'],obj['campus_action'] = 'sign','inspect'
    verts.clear()
    faces.clear()
    inks.clear()
    return obj

import bmesh
from math import pi
rooms=bpy.data.objects['PUSH_Interior_Rooms']
bm=bmesh.new()
bm.from_mesh(rooms.data)
bm.verts.index_update()
pts=[rot.transposed()@(rooms.matrix_world@v.co-origin) for v in bm.verts]
removed=set()


def separate(test,n):
    group={v for v in bm.verts if test(*pts[v.index])}
    assert len(group)==n and group.isdisjoint(removed),len(group)
    assert all(e.other_vert(v) in group for v in group for e in v.link_edges)
    removed.update(group)
    return group


# Keep the two original fabrics and the armchair profiles. Use a single
# shared mesh per fabric. Forward is -Y in the chair frame.
shared={}
for row,y in enumerate((11.95,9.35)):
    for i,x in enumerate((19.3,20.8,22.3,24.6,26.1)):
        group=separate(lambda u,v,z: abs(u-x)<.37 and abs(v-y)<.45 and .567<z<1.50,168)
        fabric=(i+row)%2
        center=Vector((x,y,1.07))
        if fabric not in shared:
            points=sorted(group,key=lambda v:v.index)
            idx={v:j for j,v in enumerate(points)}
            polygons=[f for f in bm.faces if f.verts[0] in group]
            mesh=bpy.data.meshes.new('PUSH Lobby upholstery '+str(fabric))
            mesh.from_pydata([pts[v.index]-center for v in points],[],[[idx[v] for v in f.verts] for f in polygons])
            for mat in rooms.data.materials:
                mesh.materials.append(mat)
            for f,old in zip(mesh.polygons,polygons):
                f.material_index=old.material_index
                f.use_smooth=old.smooth
            mesh.update()
            shared[fabric]=mesh
        name=f'chair-{row*5+i+1:02}'
        chair=bpy.data.objects.new('PUSH Lobby '+name,shared[fabric])
        asset.objects.link(chair)
        chair.parent=root
        chair.location=origin+rot@center
        chair.rotation_euler.z=radians(-50.6569950969)+row*pi
        chair['campus_id']='push/lobby/'+name
        chair['campus_action'],chair['campus_role']='sit','seat'

# Purdue places the pharmacy next door in Heine 118. Reuse the existing
# counter next to the modeled lab. Its exact location is an estimate.
separate(lambda x,y,z: 33.1<x<33.9 and -2.65<y<3.45 and 1.42<z<3.88,1208)
separate(lambda x,y,z: 29.83<x<29.85 and 3.79<z<4.27 and -2.7<y<3.5,4)
bmesh.ops.delete(bm,geom=list(removed),context='VERTS')
bm.to_mesh(rooms.data)
bm.free()
rooms.data.update()
for mesh in (rooms.data,*shared.values()):
    slot=mesh.materials.find('PUSH_Sign_Pharmacy_Mat')
    assert slot>=0 and all(f.material_index!=slot for f in mesh.polygons)
    mesh.materials.pop(index=slot)
bpy.data.objects['PUSH_Light_Pharmacy'].name='PUSH_Light_LabReception'

# Lettering faces the approach on the negative U side.
box(0,0,0,5.97,.032,.437,0)
box(0,-.02,-.168,5.71,.01,.012,1)
letters('CLINICAL LABORATORY     |     Labcorp',0,-.021,.01,.229,1)
sign=finish('PUSH | Clinical laboratory reception',(0,0,0),'lab/directory')
sign.rotation_euler.z-=pi/2
sign.location=origin+rot@Vector((29.832,.4,4.02))

# Closed storage and staff work surfaces behind the retained glass screen.
for i in range(5):
    v=-1.96+i*1.18
    box(33.589,v,1.89,.768,1.17,.932,2)
    box(33.556,v,2.385,.83,1.178,.06,1)
    for side in (-1,1):
        box(33.185,v+side*.291,1.92,.045,.572,.81,3)
        box(33.148,v+side*.07,2.17,.032,.027,.156,5)
        if i < 2:
            continue
        box(33.704,v+side*.291,3.40,.556,.575,.785,1)
        box(33.416,v+side*.291,3.40,.026,.561,.758,3)
        box(33.389,v+side*.067,3.22,.032,.025,.138,5)
for y in (-1.53,2.54):
    box(30.42,y,2.537,.24,.31,.034,5)
    box(30.42,y,2.675,.037,.073,.25,5)
    box(30.42,y,2.879,.048,.506,.309,5)
    box(30.448,y,2.879,.009,.467,.276,4)
    box(30.493,y,2.535,.124,.398,.03,5)
desk=finish('PUSH | Laboratory workstations',(30.42,.4,2.52),'lab/workstations')
desk['campus_role']='equipment'

# Front counter identification, facing the waiting area.
box(0,0,0,1.59,.03,.491,0)
letters('WELCOME DESK',0,-.02,.071,.16,1)
letters('Appointment check-in',0,-.02,-.111,.104,1)
welcome=finish('PUSH | Main floor welcome desk',(0,0,0),'lobby/welcome')
welcome.rotation_euler.z-=pi/2
welcome.location=origin+rot@Vector((28.484,10.26,1.177))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
