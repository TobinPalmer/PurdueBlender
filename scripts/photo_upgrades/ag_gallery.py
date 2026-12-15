"""AGAD formal gallery. Move the two rows clear of the east-west crossing."""
from pathlib import Path
from math import cos, sin, tau
import hashlib
import sys

import bpy
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '111d897596da3e8e5b5e2bd16b42b55c38adecfacd207298afe6700d4262b472'
asset = bpy.data.collections['Asset_agricultural_administration_building']
root = bpy.data.objects['AssetRoot']
for ob in list(asset.all_objects):
    if ob != root and not ob.parent:
        world = ob.matrix_world.copy()
        ob.parent = root
        ob.matrix_world = world

plaque = bpy.data.objects['Hovde Award bronze plaque']
col = plaque.users_collection[0]
oak = bpy.data.objects['Oak portrait gallery frames'].data.materials[0]
paper = bpy.data.objects['Portrait mount'].data.materials[0]
bronze = plaque.data.materials[0]
ink = bpy.data.materials.new('AGAD | Gallery charcoal')
ink.use_nodes = True
ink.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.038,.029,.022,1)
verts,faces,indices = [],[],[]


def face(points,mat):
    i = len(verts)
    verts.extend(points)
    faces.append(tuple(range(i,len(verts))))
    indices.append(mat)


def box(x,y,z,w,d,h,mat):
    pts = [(x+a*w/2,y+b*d/2,z+c*h/2) for c in (-1,1)
           for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for ids in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        face([pts[i] for i in ids],mat)


old = [5.25,6.62,7.97,9.29,10.57]
# Move the later revision's separate caption holders with their frames.
holders = bpy.data.objects['Photographic revision 38']
for v in holders.data.vertices:
    x,y,z = v.co
    if -6 < x < 1 and 3.68 < z < 3.84 and 5 < y < 11:
        centers = (5.43,7.09,8.73,10.39)
        i = min(range(4),key=lambda k:abs(y-centers[k]))
        v.co.y += (7.52,8.47,10.37,11.32)[i] - centers[i]
holders.data.update()

new = [7.52,8.47,9.42,10.37,11.32]
for ob in list(asset.all_objects):
    if ob.name.startswith(('Refinement Gallery Picture light','Refinement Gallery Wash lens',
                           'Refinement Gallery Mount','Oak portrait gallery frames','Portrait mount',
                           'Archival portrait silhouette mount','Bronze title strip')):
        for v in ob.data.vertices:
            p = ob.matrix_world @ v.co
            i = min(range(5),key=lambda i:abs(p.y-old[i]))
            p.y += new[i]-old[i]
            v.co = ob.matrix_world.inverted() @ p
        ob.data.update()

# The Hovde display takes the middle west bay, covering the original backing.
bpy.data.objects.remove(bpy.data.objects['Plaque incised typography rows'],do_unlink=True)
for v in plaque.data.vertices:
    v.co.y += .23
plaque.data.update()
center = Vector((-5.58,9.42,4.29))
for v in plaque.data.vertices:
    v.co = plaque.matrix_world @ v.co - center
plaque.location = center
plaque['campus_id'] = 'agad/gallery/hovde'
plaque['campus_role'],plaque['campus_action'] = 'artwork','inspect'

for x,s in [(-5.62,1),(.35,-1)]:
    # Wall begins at the north jamb. The cross corridor stays open.
    box(x-.116*s,9.49,4.636,.16,4.86,4.208,1)
    box(x-.023*s,9.49,2.613,.03,4.86,.162,0)
    box(x-.024*s,9.49,3.57,.028,4.86,.067,0)
    box(x-.029*s,9.49,5.18,.024,4.86,.036,0)
    for i,y in enumerate(new):
        if s==1 and i==2:
            continue
        # Anonymous cut-paper profiles. No identities inferred from the award list.
        def cameo(points,mat,layer):
            face([(x+s*(.044+layer*.0007),y+s*u,4.295+v) for u,v in points],mat)
        def oval(u,v,w,h,mat,layer):
            cameo([(u+w*cos(j*tau/26),v+h*sin(j*tau/26)) for j in range(26)],mat,layer)
        oval(0,0,.178,.267,1,0)
        direction = -1 if i%2 else 1
        width = .076+.007*((i+s)%3)
        oval(0,.089,width,.114,3,1)
        cameo([(direction*u,v) for u,v in [(.06,.122),(.101,.063),(.064,.049),
               (.06,.008),(.029,-.014),(.049,-.075),(-.069,-.078),(-.053,.04)]],3,2)
        if (i+s)%3==0:
            oval(-.079*direction,.08,.042,.057,3,3)
        cameo([(-.147,-.139),(-.116,-.083),(-.052,-.051),(.048,-.051),
               (.113,-.09),(.145,-.139),(.079,-.207),(0,-.232),(-.077,-.209)],3,4)
        cameo([(-.052,-.05),(.013,-.079),(.043,-.048),(.012,-.15)],1,5)
        if i%2:
            oval(.008,-.092,.024,.013,0,6)

for z in (3.939,4.641,4.471):
    box(-5.548,9.42,z,.004,.738,.006,1)
for y in (9.053,9.787):
    box(-5.548,y,4.29,.004,.006,.706,1)
mesh = bpy.data.meshes.new('AGAD gallery partitions and cameos')
mesh.from_pydata(verts,[],faces)
for m in (oak,paper,bronze,ink):
    mesh.materials.append(m)
for f,i in zip(mesh.polygons,indices):
    f.material_index = i
mesh.update()
obj = bpy.data.objects.new('AGAD | Formal gallery | Display walls',mesh)
col.objects.link(obj)
obj.parent = root

# Dates and names follow Purdue Agriculture's published list.
lines = ['FREDERICK L. HOVDE','AWARD OF EXCELLENCE','2015   Freddie L. Barnard',
         '2016   Robert L. Nielsen','2017   Patricia Wakenell','2018   Natalie Carroll',
         '2019   Roy Ballard and Renee McKee','2020   Mark Russell','2021   Karen Richey',
         '2022   John G. Baugh','2023   Kenneth A. Foster','2024   Jay T. Akridge']
vs,fs = [],[]
for i,line in enumerate(lines):
    curve = bpy.data.curves.new('Hovde lettering','FONT')
    curve.body = line
    curve.align_x = curve.align_y = 'CENTER'
    curve.size = [.051,.038][i] if i<2 else .031
    tmp = bpy.data.objects.new('Hovde engraving',curve)
    col.objects.link(tmp)
    data = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    level = [4.578,4.513][i] if i<2 else 4.421-(i-2)*.048
    start = len(vs)
    vs.extend((.034,v.co.x,level-4.29+v.co.y) for v in data.vertices)
    fs.extend(tuple(start+j for j in f.vertices) for f in data.polygons)
    bpy.data.objects.remove(tmp,do_unlink=True)
    bpy.data.curves.remove(curve)
    bpy.data.meshes.remove(data)
text = bpy.data.meshes.new('AGAD | Hovde recipients 2015–2024')
text.from_pydata(vs,[],fs)
text.materials.append(paper)
text.update()
title = bpy.data.objects.new(text.name,text)
col.objects.link(title)
title.parent = root
title.location = center
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
