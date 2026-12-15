"""Restore the library's corner hearth and clear the portal into the north wing."""
import hashlib
import sys
from pathlib import Path

import bpy
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'd2e1fc0556dde867245ddbd3e0c47c04b844ef611613557bd1b1f2d4515f7a36'
for name,total in [('Int_Books',1288),('Int_FurnWood',72),('Int_Hardware',232)]:
    ob = bpy.data.objects[name]
    selected = {v.index for v in ob.data.vertices
                if 320.74 < (p:=ob.matrix_world@v.co).x < 323.66
                and 93.34 < p.y < 93.78 and .61 < p.z < 3.02}
    assert len(selected)==total
    assert all((e.vertices[0] in selected)==(e.vertices[1] in selected) for e in ob.data.edges)
    for i in selected:
        ob.data.vertices[i].co += ob.matrix_world.inverted().to_3x3()@Vector((-1.84,-.071,0))
    ob.data.update()

asset = bpy.data.collections['Asset_delta_tau_delta_e06b0b5']
mesh = bpy.data.meshes.new('Library | limestone returns and oak mantel')
hearth = bpy.data.objects.new('Gamma Lambda | library corner fireplace',mesh)
asset.objects.link(hearth)
hearth.location = (326.57,88.39,.62)
hearth.rotation_euler.z = .7853981634
hearth['source'] = 'The Rainbow, November 1929. Corner orientation and surround inferred.'
for name in ['DTD_Limestone','DTD_Iron_Black','DTD_Oak_Dark','DTD_Brick_Red','DTD_Brass','DTD_Oak_Warm']:
    mesh.materials.append(bpy.data.materials[name])
verts, faces, indices = [],[],[]


def prism(points,z0,z1,slot):
    n = len(points)
    start = len(verts)
    verts.extend((x,y,z) for z in (z0,z1) for x,y in points)
    faces.extend([tuple(range(start+n-1,start-1,-1)),tuple(range(start+n,start+2*n))])
    for i in range(n):
        a,b = start+i,start+(i+1)%n
        faces.append((a,b,b+n,a+n))
    indices.extend([slot]*(n+2))


def box(a,b,c,d,z0,z1,slot):
    prism([(a,c),(b,c),(b,d),(a,d)],z0,z1,slot)


prism([(0,0),(.85,.85),(.85,1.17),(-.85,1.17),(-.85,.85)],0,.073,0)
prism([(0,0),(.52,.52),(-.52,.52)],.073,1.15,1)
for s in (-1,1):
    a,b = sorted((s*.49,s*.73))
    prism([(s*.49,.49),(s*.73,.73),(s*.73,.85),(s*.49,.85)][::s],.073,1.09,0)
    box(a-.032,b+.032,.77,.92,.074,.19,0)
    box(a+.026,b-.026,.85,.891,.19,.93,0)
    box(a-.023,b+.023,.76,.92,.93,1.02,0)
    box(a-.042,b+.042,.73,.94,1.02,1.08,0)
box(-.49,.49,.51,.84,.83,1.08,0)
box(-.49,.49,.52,.528,.073,.83,1)
for row in range(9):
    for col in range(6):
        a = -.485+col*.19-.095*(row%2)
        b = min(a+.18,.485)
        if b>max(a,-.485):
            box(max(a,-.485),b,.528,.554,.08+.082*row,.153+.082*row,3)
for i in range(11):
    x = (i-5)*.081
    box(x-.012,x+.012,.60,.94,.163,.19,1)
    box(x-.012,x+.012,.915,.94,.19,.29,1)
for x in (-.33,.33):
    box(x-.021,x+.021,.62,.94,.073,.163,1)
    box(x-.023,x+.023,.94,.983,.073,.398,4)
    box(x-.035,x+.035,.931,.995,.398,.44,4)
for y,h in ((.664,.19),(.803,.19),(.736,.289)):
    box(-.368,.368,y-.055,y+.055,h,h+.101,2)
for radius,front,low,high,slot in [( .73,.87,1.08,1.15,2),(.78,.93,1.15,1.19,5),(.81,.96,1.19,1.25,2)]:
    prism([(0,0),(radius,radius),(radius,front),(-radius,front),(-radius,radius)],low,high,slot)
mesh.from_pydata(verts,[],faces)
for face,slot in zip(mesh.polygons,indices):
    face.material_index = slot
mesh.update()
assert not mesh.validate()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
