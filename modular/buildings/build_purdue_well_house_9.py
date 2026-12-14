"""Build in a fresh Blender background session. Distances in metres."""
import bpy, json, math
from pathlib import Path
from mathutils import Vector, Matrix

ID = Path(__file__).stem.removeprefix('build_')
DIR = Path(__file__).resolve().parent
AUDIT = DIR.parents[1] / 'audit' / ID
data = json.loads((AUDIT/'feature.json').read_text())
meta = json.loads((AUDIT/'placement.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='Building_'+ID
scene.unit_settings.system='METRIC'
asset=bpy.data.collections.new('Asset_'+ID)
scene.collection.children.link(asset)
asset['GIS_FID']=data['attributes']['FID']
asset['author']='Kyle'
asset['review']='Draft | inferred elevations and interior layout'
materials=[]
for name,h in zip(['Brick','Limestone','Graphite','Glass','Old gold','Oak','Turf','Porcelain','Metal roof','Concrete','Upholstery','Lighting'],
                  '994d38 e0d3b9 222930 4f8295 d5ad60 ac6639 39765c f5efe1 696b69 999995 364051 fff5d2'.split()):
    m=bpy.data.materials.new(ID+' | '+name)
    m.use_nodes=True
    c=tuple((v/255)**2.2 for v in bytes.fromhex(h))+(1,)
    m.diffuse_color=c
    nodes=m.node_tree.nodes
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=c
    bs.inputs['Roughness'].default_value=.2 if name=='Glass' else .64
    if name=='Lighting':
        bs.inputs['Emission Color'].default_value=c
        bs.inputs['Emission Strength'].default_value=3
    materials.append(m)
parts={}
def solid(points,faces,color):
    verts,polys,indices=parts.setdefault(group,([],[],[]))
    start=len(verts)
    verts.extend(points)
    polys.extend(tuple(start+i for i in face) for face in faces)
    indices.extend([color]*len(faces))
def box(x,y,z,w,d,h,c,angle=0):
    rot=Matrix.Rotation(angle,3,'X')
    solid([Vector((x,y,z))+rot@Vector((a*w/2,b*d/2,k*h/2))
           for k in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],
          [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
def slab(x,y,w,d,c=9):
    box(x+w/2,y+d/2,.08,w,d,.16,c)
def sign(label,x,y,z,size,side=-1):
    curve=bpy.data.curves.new(label,'FONT')
    curve.body=label
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.size=size
    curve.extrude=.022
    ob=bpy.data.objects.new(label,curve)
    asset.objects.link(ob)
    ob.location=(x,y,z)
    ob.rotation_euler=(math.pi/2,0,math.pi if side==1 else 0)
    ob.data.materials.append(materials[4])
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    bpy.ops.object.convert(target='MESH')
    ob.select_set(False)


def shutter(x,y,w,h,side):
    for j in range(12):
        z=.16+(j+.5)*h/12
        box(x,y,z,w,.11,h/12-.018,8 if j not in (5,6) else 3)
        for k in (-1,1): box(x+k*w*.175,y+side*.07,z,.05,.04,h/12,2)
    for k in (-1,1):
        box(x+k*w/2,y,h/2+.16,.16,.38,h,2)
        box(x+k*(w/2+.24),y+side*.36,.59,.15,.15,1.18,4)
    box(x,y+side*.1,h+.24,w+.46,.45,.26,1)
def panel(x,y,w,h,opening=0,clear=0,side=-1):
    for k in (-1,1):
        box(x+k*(w+opening)/4,y,h/2,(w-opening)/2,.24,h,0)
        box(x+k*(w/2-.12),y,h/2,.24,.4,h,1)
    if opening:
        box(x,y,(h+clear+.16)/2,opening,.24,h-clear-.16,0)
        shutter(x,y,opening,clear,side)
    box(x,y,h-.18,w,.35,.27,1)
def label(text,x,y,z,w):
    box(x,y,z,w,.11,.72,2)
    sign(text,x,y-.07,z,min(.42,w/len(text)*1.35))
def fixture(x,y,z):
    box(x,y,z,1.46,.31,.12,2)
    box(x,y,z-.07,1.4,.28,.05,11)
def bench(x,y,z=.16):
    box(x,y,z+.85,2.24,.85,.1,5)
    for a in (-.94,.94):
        for b in (-.32,.32): box(x+a,y+b,z+.4,.09,.09,.8,2)
def cylinder(x,y,z,r,h,c,n=32):
    pts=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),z+j*h) for j in (0,1) for i in range(n)]
    solid(pts,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],c)


group='Masonry | pilasters and service entry'
slab(0,0,12.19,9.14)
panel(6.095,0,12.19,4.81,3.05,3.24)
panel(6.095,9.14,12.19,4.81)
label('WH-9',6.095,-.29,4.04,2.46)
for x,s in [(.1,-1),(12.09,1)]:
    box(x,4.57,2.405,.2,9.14,4.81,0)
    for y in (.2,3.12,6.04,8.96): box(x,y,2.4,.39,.35,4.8,0)
    for y in (1.68,7.48):
        box(x+s*.12,y,3.03,.13,1.62,1.54,1)
        box(x+s*.2,y,3.03,.06,1.41,1.35,2)
        for j in range(10): box(x+s*.24,y,2.44+j*.13,.08,1.39,.046,8)
    box(x,4.57,.38,.39,9.15,.73,9)
    box(x,4.57,4.51,.4,9.15,.22,1)
group='Roof | low deck'
box(6.095,4.57,4.93,12.39,9.36,.27,8)
for i in range(17):box(.11+i*.75,4.57,5.077,.038,9.35,.032,8)
box(9.48,3.16,5.17,1.47,1.51,.22,2)
box(9.48,3.16,5.31,1.36,1.4,.1,9)
group='Service room | illustrative equipment envelopes'
for x in (3.2,8.99):
    box(x,4.65,.32,2.24,2.48,.32,9)
    for r,h,z,c in [(.92,.19,.48,2),(.78,1.49,.67,8),(.84,.11,2.16,2),(.64,.34,2.27,8)]:
        cylinder(x,4.65,z,r,h,c)
    for j in range(24):
        t=math.tau*j/24
        cylinder(x+.79*math.cos(t),4.65+.79*math.sin(t),.76,.043,1.34,9,8)
    for y in (2,4.5,7): fixture(x,y,4.47)
bench(6,8.29)
for x in [1,2.1,9.9,11]:
    box(x,8.46,1.22,.98,.69,2.12,8)
    box(x,8.09,1.2,.84,.05,1.88,9)
    box(x+.29,8.04,1.24,.057,.07,.3,2)



# Aerial reference distinguishes the west paved apron, south walk and roof panel.
group='Exterior | apron, path and coping'
box(6.09,-1.37,.065,14.02,2.41,.12,9)
box(6.19,-6.63,.065,1.26,8.13,.12,9)
box(-3.79,6.96,.064,7.07,6.33,.118,9)
for j in range(6):
    box(.37+j*2.23,-1.37,.126,.017,2.39,.005,8)
for j in range(5):
    box(6.19,-3.01-j*1.61,.126,1.25,.018,.006,8)
for x in (-.11,12.3):box(x,4.57,4.995,.091,9.5,.165,2)
for y in (-.14,9.28):box(6.095,y,4.995,12.46,.09,.165,2)
box(6.64,5.66,5.115,.35,.35,.109,9)
group='Service room | wall lining and suspended lighting'
for x in (.23,11.96):
    box(x,4.57,2.49,.059,8.82,4.61,7)
    box(x,4.57,.35,.112,8.82,.38,8)
box(6.095,8.975,2.49,11.72,.034,4.61,7)
for y in (2,4.5,7):
    box(6.095,y,4.73,11.78,.105,.12,9)
    for x in (3.2,8.99):
        for a in (-.53,.53):cylinder(x+a,y,4.52,.014,.19,9)

for name,(verts,faces,indices) in parts.items():
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    for m in materials: mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',indices)
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    asset.objects.link(ob)
rotation=Matrix.Rotation(meta['angle_rad'],4,'Z')
for ob in asset.objects:
    ob.data.transform(rotation @ Matrix.Translation(-Vector(meta['center_local'])) @ ob.matrix_world)
    ob.matrix_world=Matrix.Identity(4)
bpy.context.view_layer.update()
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_distance=80
        area.spaces.active.shading.color_type='MATERIAL'
scene.render.resolution_percentage=100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(DIR/(ID+'.blend')),compress=True)
