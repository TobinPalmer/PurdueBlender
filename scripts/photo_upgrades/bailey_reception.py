"""Bailey Hall: Stewart lounge cafe seating and Deufel reception."""
from math import pi
import hashlib
from pathlib import Path
import sys

import bpy
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '894ed30d0865f67b5cfd0bccef9348f8c1c54be8f9484f47d12ddbeb8b1bd2af'
asset = bpy.data.collections['Asset_massing_ralph_bettye_bailey_hall_406c4db']
root = bpy.data.objects['AssetRoot']
for obj in list(asset.all_objects):
    if obj != root and not obj.parent:
        obj.parent = root
mats = [bpy.data.materials[k] for k in ('BALY Interior Dark mahogany veneer',
        'BALY Interior Charcoal painted steel','BALY Interior Purdue Gold paint',
        'Ivory linen','BALY Interior Black piano lacquer')]
for key,color in [('Cyan',(.017,.25,.32,1)),('Blue',(.02,.049,.113,1))]:
    mat = bpy.data.materials.new('Bailey reception '+key)
    mat.use_nodes = True
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = color
    shader.inputs['Emission Color'].default_value = color
    shader.inputs['Emission Strength'].default_value = .8
    mats.append(mat)
verts,faces,ids = [],[],[]


def box(x,y,z,w,d,h,ink,offset=0):
    i = len(verts)
    verts.extend((x+a*w/2,y+b*d/2+c*offset/2,z+c*h/2) for c in (-1,1)
                 for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)])
    for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        faces.append(tuple(i+j for j in f))
        ids.append(ink)


def mesh(name):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    for m in mats:
        data.materials.append(m)
    for f,i in zip(data.polygons,ids):
        f.material_index = i
    data.update()
    verts.clear()
    faces.clear()
    ids.clear()
    return data


def place(data,name,location):
    obj = bpy.data.objects.new(name,data)
    asset.objects.link(obj)
    obj.parent = root
    obj.location = location
    return obj


# Preserve station positions and the existing laptops. The north wall tour
# shows an upholstered pad, open wood back and low stretchers.
box(0,0,-.038,.427,.445,.076,2)
box(0,0,-.098,.44,.447,.051,0)
for side in (-1,1):
    x = side*.197
    box(x,.184,-.285,.041,.041,.378,0)
    box(x,-.202,-.283,.042,.042,.382,0)
    box(x,-.225,.156,.042,.043,.479,0,-.046)
    box(x,0,-.30,.029,.375,.031,0)
box(0,.18,-.292,.38,.031,.032,0)
box(0,-.202,-.302,.38,.034,.037,0)
box(0,-.244,.32,.42,.041,.167,0,-.016)
box(0,-.229,.163,.374,.026,.04,0)
chair = mesh('Stewart | Cafe chair')
stools = bpy.data.objects['Cafe seats']
assert len(stools.data.vertices)==64
for i in range(8):
    points = [stools.matrix_world @ v.co for v in stools.data.vertices[8*i:8*i+8]]
    pivot = sum(points,Vector())/8
    pivot.z = max(v.z for v in points)
    obj = place(chair,f'Stewart | Cafe seat {i+1:02d}',pivot)
    obj.rotation_euler.z = -pi/2 if i%2==0 else pi/2
    obj['campus_id'] = f'bailey/stewart/seat-{i+1:02d}'
    obj['campus_action'],obj['campus_role'] = 'sit','seat'
for name in ('Cafe seats','Cafe stool pedestal'):
    bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
# The lounge coffee table extended through the front cafe table.
for name in ('Coffee table','Low coffee table base'):
    bpy.data.objects[name].location.y -= .82

# Follow the existing curved desk facets. A dark upper fascia contrasts with
# Individual shades stop above the table line. Leave a view strip below.
for x,w,h in [(-10.29,1.88,1.30),(-6.58,1.79,1.05)]:
    box(x,18.449,3.49,w,.066,.076,1)
    box(x,18.445,3.45-h/2,w-.034,.014,h,3)
    box(x,18.445,3.44-h,w-.022,.027,.022,1)
for y,w,h in [(12.14,1.47,1.02),(14.62,.97,1.16),(17.24,1.90,1.34)]:
    box(-11.846,y,3.49,.066,w,.076,1)
    box(-11.842,y,3.45-h/2,.014,w-.034,h,3)
    box(-11.842,y,3.44-h,.027,w-.022,.022,1)
place(mesh('Stewart | Roller shades and bottom rails'),'Stewart | Roller shades and bottom rails',(0,0,0))
# the ivory lower panels in the 2018 tour.
for panel in list(asset.all_objects):
    if not panel.name.startswith('Reception faceted ivory panel'):
        continue
    points = [panel.matrix_world @ v.co for v in panel.data.vertices]
    c = sum(points,Vector())/len(points)
    start = len(verts)
    verts.extend((c.x+(p.x-c.x)*1.024,c.y+(p.y-c.y)*1.024,
                  1.646 if p.z>c.z else 1.405) for p in points)
    for face in panel.data.polygons:
        faces.append(tuple(start+i for i in face.vertices))
        ids.append(4)
place(mesh('Deufel | Dark reception fascia'),'Deufel | Dark reception fascia',(0,0,0))

# The source shows a two-pane monitor. The PMO slide is illustrative.
box(0,0,0,.973,.009,.549,6)
box(.224,.006,.021,.468,.004,.442,5)
box(-.245,.006,.173,.386,.004,.103,5)
for j in range(5):
    box(-.24,.006,.061-.053*j,.34-.031*(j%3),.004,.012,3)
box(0,.007,-.234,.969,.005,.034,2)
for j in range(8):
    box(.029+j*.055,.009,-.131,.016,.002,.035+.06*(j%3),2)
curve = bpy.data.curves.new('PMO lettering','FONT')
curve.body = 'PMO'
curve.size = .152
curve.align_x = curve.align_y = 'CENTER'
tmp = bpy.data.objects.new('Reception lettering',curve)
asset.objects.link(tmp)
letters = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
start = len(verts)
verts.extend((.225-v.co.x,.011,.069+v.co.y) for v in letters.vertices)
for f in letters.polygons:
    faces.append(tuple(start+i for i in f.vertices))
    ids.append(3)
bpy.data.objects.remove(tmp,do_unlink=True)
bpy.data.curves.remove(curve)
bpy.data.meshes.remove(letters)
display = place(mesh('Deufel | PMO program display'),'Deufel | PMO program display',(-4.47,6.15,2.61))
display['campus_id'] = 'bailey/reception/display'
display['campus_role'],display['campus_action'] = 'screen','inspect'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
