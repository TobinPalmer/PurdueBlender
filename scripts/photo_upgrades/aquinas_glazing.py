"""Model the removable five-panel sanctuary screen photographed by Heather Corbin."""
import hashlib
from pathlib import Path
import sys

import bpy
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '3cf1fce6c4a63b779b9f5f35c71085caa1494e1682d0ba7ce0c5726751e68257'
# Two coincident faces in the input statue, confirmed by verbose validation.
statue = bpy.data.meshes["ST_Ext_Mary_Statue_Marble_finished"]
assert statue.validate(verbose=True)
assert (len(statue.vertices), len(statue.edges), len(statue.polygons)) == (69986, 182470, 112468)

timber = bpy.data.objects['ST_Int_Heavy_Timber_Trusses']
bronze = bpy.data.objects['ST_Int_Crucifix_Bronze']
# Keep both components together on the gold center panel.
for obj in (timber, bronze):
    count = 0
    for vertex in obj.data.vertices:
        p = obj.matrix_world @ vertex.co
        if 19.33 < p.x < 19.74 and abs(p.y-11.35) < 1.19 and 3.34 < p.z < 6.96:
            vertex.co = obj.matrix_world.inverted() @ (Vector((19.77,11.35,2.52)) + .456*(p-Vector((19.65,11.35,5.15))))
            count += 1
    assert count == 16 if obj == timber else count > 100
    obj.data.update()

mesh = bpy.data.meshes.new('Sanctuary screen and leading')
screen = bpy.data.objects.new('ST_Int_Seasonal_Altar_Screen',mesh)
timber.users_collection[0].objects.link(screen)
screen.parent = timber.parent
screen.location = (19.90,11.35,.58)
screen['reference'] = 'Heather Corbin Photography, Carrie and Paul ceremony, frames 13 and 42'
for name, color in [
    ('Leading',(.014,.017,.019)), ('Deep teal',(.017,.121,.102)),
    ('Jade',(.054,.246,.201)), ('Olive',(.36,.386,.157)),
    ('Wheat',(.718,.551,.236)), ('Amber',(.92,.402,.065)),
    ('Honey',(.98,.626,.158)), ('Sage',(.186,.291,.144))]:
    mat = bpy.data.materials.new('ST screen '+name)
    mat.diffuse_color = (*color,1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Roughness'].default_value = .54
    if name != 'Leading':
        shader.inputs['Emission Color'].default_value = mat.diffuse_color
        shader.inputs['Emission Strength'].default_value = .42
    mesh.materials.append(mat)

verts,faces,indices = [],[],[]
def slab(points, material, front=-.035, back=.035):
    n = len(points)
    start = len(verts)
    if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) < 0:
        points = points[::-1]
    verts.extend((x,y,z) for x in (front,back) for y,z in points)
    faces.extend([tuple(range(start+n-1,start-1,-1)),tuple(range(start+n,start+2*n))])
    for i in range(n):
        a,b = start+i,start+(i+1)%n
        faces.append((a,b,b+n,a+n))
    indices.extend([material]*(n+2))

def pane(points, material):
    # Shrink each colored field to expose the dark support between facets.
    y = sum(p[0] for p in points)/len(points)
    z = sum(p[1] for p in points)/len(points)
    slab([(a+.012*(1 if a<y else -1),b+.014*(1 if b<z else -1)) for a,b in points],
         material,-.046,-.034)

def rect(a,b,c,d):
    return [(a,c),(b,c),(b,d),(a,d)]

slab(rect(-.43,.43,0,3.07),0)
for i,(low,high) in enumerate(((.025,.65),(.65,1.23),(1.23,1.85),(1.85,2.95),(2.95,3.05))):
    pane(rect(-.41,.41,low,high),5+i%2)
for side in (-1,1):
    def field(points, material):
        pane([(side*y,z) for y,z in points],material)
    slab(rect(.43*side,1.30*side,0,2.92),0)
    slab(rect(1.30*side,2.16*side,0,2.76),0)
    field([(.45,.02),(.92,1.92),(.45,1.92)],3)
    field([(.45,.02),(.92,1.92),(.92,.02)],7)
    field([(.92,.02),(.92,1.92),(1.28,.74),(1.28,.02)],3)
    field([(.92,1.92),(1.28,.74),(1.28,1.92)],4)
    for j,(lo,hi) in enumerate(((1.92,2.17),(2.17,2.43),(2.43,2.68))):
        field(rect(.45,1.03,lo,hi),5+j%2)
        field(rect(1.03,1.28,lo,hi),6-j%2)
    field([(.45,2.68),(.45,2.9),(1.01,2.9)],3)
    field([(.45,2.68),(1.01,2.9),(1.28,2.9),(1.28,2.68)],4)
    field([(1.32,.02),(1.32,1.91),(2.14,.02)],1)
    field([(1.32,1.91),(1.32,2.72),(1.93,2.31),(2.14,.02)],2)
    field([(1.93,2.31),(2.14,.02),(2.14,2.16)],7)
    field([(1.32,2.72),(2.14,2.16),(2.14,2.72)],1)
    slab(rect(side*.84,side*1.12,0,.036),0,-.24,.24)
# Circular metal nimbus visible at the crossing in the frontal photograph.
import math
silver = bpy.data.objects['ST_Int_Organ_Pipes_Steel'].data.materials[0]
mesh.materials.append(silver)
for obj in (bronze,timber):
    obj.data.materials.append(silver)
    for poly in obj.data.polygons:
        p = obj.matrix_world @ poly.center
        if 19.60 < p.x < 19.82 and abs(p.y-11.35) < .55 and 1.69 < p.z < 3.35:
            poly.material_index = len(obj.data.materials)-1
for i in range(48):
    slab([(r*math.cos(a*math.tau/48),2.297+r*math.sin(a*math.tau/48))
          for a,r in ((i,.294),(i,.329),(i+1,.329),(i+1,.294))],8,-.095,-.064)
mesh.from_pydata(verts,[],faces)
for poly,slot in zip(mesh.polygons,indices):
    poly.material_index = slot
assert not mesh.validate()
mesh.update()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
