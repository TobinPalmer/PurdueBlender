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
                  '994d38 e0d3b9 222930 4f8295 d5ad60 ac6639 39765c f5efe1 665246 999995 364051 fff5d2'.split()):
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


group='Wash bay | shell and overhead doors'
slab(0,0,7.49,19.08)
for y,s in [(0,-1),(19.08,1)]: panel(3.745,y,7.49,4.32,4.36,3.25,s)
for x in (.1,7.39):
    box(x,9.54,2.16,.2,19.08,4.32,0)
    for j in range(7):
        y=.22+j*3.1
        box(x,y,2.16,.36,.28,4.32,0)
        box(x,y,.44,.39,.32,.88,1)
    box(x,9.54,3.95,.37,19.08,.2,1)
label('TSWF',3.745,-.31,3.99,2.35)
group='Roof | longitudinal cap'
for s in [-1,1]:
    box(3.745+s*1.96,9.54,4.71,4.04,19.6,.18,8)
    for j in range(9): box(3.745+s*(.2+j*.44),9.54,4.81,.03,19.6,.045,2)
    box(3.745+s*3.82,9.54,4.45,.18,19.56,.45,2)
box(3.745,9.54,4.83,.22,19.58,.09,8)
for y in (0,19.08): box(3.745,y,4.47,7.49,.22,.3,1)
for x,y in [(1.15,5.8),(6.2,13.65)]:
    cylinder(x,y,4.79,.135,.46,9)
    cylinder(x,y,5.22,.23,.06,2)
group='Wash lane | grating and wheel guides'
box(3.745,9.54,.168,.48,17,.016,2)
for i in range(140): box(3.745,1.2+i*.12,.18,.47,.033,.019,9)
for x in [2,5.49]:
    box(x,9.54,.22,.13,15,.13,4)
    for y in [2.6,5.9,9.2,12.5,15.8]: fixture(x,y,4.04)
group='Wash lane | spray frames and hose reels'
for y in (5.2,13.9):
    box(3.745,y,3.68,5.42,.25,.34,8)
    for x in (1.18,6.31):
        box(x,y,1.91,.25,.28,3.52,8)
        for j in range(7): box(x,y,.55+j*.41,.44,.12,.12,4)
        box(x,y+.5,.62,.56,.17,.91,2)
for y in [2,9,16]:
    box(.53,y,1.24,.56,1,2.16,9)
    box(.84,y,1.55,.1,.78,.7,2)
    for j in range(3): box(.91,y-.23+j*.23,1.56,.07,.1,.14,4)



# The aerial shows a pitched brown roof, short concrete thresholds and a west apron.
group='Aprons | paving and control joints'
for y in (-.94,20.02):
    box(3.745,y,.065,5.04,1.56,.12,9)
    box(3.745,y,.126,.019,1.55,.005,8)
box(-3.32,9.54,.063,6.06,22.5,.116,9)
for j in range(7):box(-3.32,.02+j*3.18,.124,6.02,.018,.007,8)
group='Wash lane | light wall lining and ceiling rails'
for x in (.219,7.271):
    box(x,9.54,2.21,.035,18.78,4.1,7)
    box(x,9.54,.483,.054,18.78,.64,9)
    for j in range(15):box(x,.83+j*1.24,2.35,.057,.026,3.62,9)
for x in (2,5.49):
    box(x,9.54,4.34,.129,18.84,.114,9)
    for y in (2.6,5.9,9.2,12.5,15.8):
        cylinder(x,y,4.05,.032,.31,9)
        cylinder(x,y,4.38,.032,.47,9)
for j in range(6):
    y=1.84+j*3.08
    box(3.745,y,4.51,7.16,.1,.21,7)
    for x in (1.023,6.47):box(x,y,.169,1.56,.02,.012,8)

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
