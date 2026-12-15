"""Identify Student Health Center suite 224 from the main second-floor spine."""
from math import radians
from pathlib import Path
import hashlib
import sys

import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '839d87f374a15cf6b271075c5962168f4f4752cc173abb0dffefeb3c983080ff'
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
    obj['campus_id'] = 'push/caps/'+key
    obj['campus_role'],obj['campus_action'] = 'sign','inspect'
    verts.clear()
    faces.clear()
    inks.clear()


# Keep the full width of the existing open portal clear.
box(7.80,6.124,7.719,3.46,.052,.297,0)
box(6.344,6.095,7.719,.54,.009,.284,3)
letters('224',6.344,6.088,7.719,.171,0)
letters('Counseling and Psychological Services',8.08,6.094,7.719,.132,1)
finish('PUSH | CAPS 224 | Corridor directory',(7.8,6.15,7.719),'directory')
box(7.1,9.388,5.097,3.39,.024,.145,5)
box(7.1,9.379,5.627,1.95,.042,.477,0)
box(7.1,9.352,5.60,1.58,.009,.008,3)
letters('C A P S',7.1,9.353,5.726,.191,1)
letters('RECEPTION    /    224',7.1,9.353,5.494,.087,1)
# Freestanding check-in sign and three leaflet pockets on the quartz ledge.
box(6.04,9.56,6.113,.39,.15,.026,2)
box(6.04,9.575,6.23,.34,.018,.21,0)
letters('CHECK IN',6.04,9.562,6.23,.053,1)
box(8.308,9.54,6.115,.495,.162,.03,2)
box(8.308,9.61,6.21,.495,.017,.183,2)
for i in range(4):
    box(8.074+i*.156,9.54,6.181,.012,.142,.109,2)
for i in range(3):
    x = 8.152+i*.156
    box(x,9.554,6.246,.127,.049,.232,1)
    box(x,9.528,6.318,.125,.002,.075,[3,0,4][i])
    for j in range(3):
        box(x,9.528,6.265-j*.013,.093,.002,.004,5)
box(8.308,9.465,6.177,.494,.013,.098,2)
finish('PUSH | CAPS 224 | Reception and print rack',(7.1,9.4,5.63),'reception')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
