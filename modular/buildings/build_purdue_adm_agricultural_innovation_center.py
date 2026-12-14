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
                  '994d38 e0d3b9 222930 4f8295 d5ad60 ac6639 39765c f5efe1 aa5e47 999995 364051 fff5d2'.split()):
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
def end(x,y,d,h,gap=0,mid=None):
    mid=mid if mid!=None else y+d/2
    for a,b in [(y,mid-gap/2),(mid+gap/2,y+d)]:
        if b>a: box(x,(a+b)/2,h/2,.21,b-a,h,0)
    if gap: box(x,mid,(h+2.65)/2,.21,gap,h-2.65,1)
def roof(x,y,w,d,h,rise):
    global group
    old=group
    group='Roof | standing seams'
    slope=math.atan2(rise,d/2)
    for s in (-1,1):
        length=(d/2+.36)/math.cos(slope)
        cy=y+d/2+s*(d/4+.18)
        cz=h+rise/2-.18*math.tan(slope)
        box(x+w/2,cy,cz,w+.64,length,.17,8,-s*slope)
        for j in range(int(w/.68)+1):
            box(x+j*.68,cy,cz+.1,.032,length,.045,2,-s*slope)
        box(x+w/2,y+d/2+s*(d/2+.34),h-.13,w+.7,.17,.27,2)
    box(x+w/2,y+d/2,h+rise+.09,w+.68,.24,.16,2)
    for xx in [x,x+w]:
        solid([(xx+k,yy,zz) for k in (-.1,.1) for yy,zz in [(y,h),(y+d,h),(y+d/2,h+rise)]],
              [(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],1)
    group=old
def facade(x,y,w,h,s,n,z=0,doors=()):
    pitch=w/n
    for i in range(n):
        cx=x+pitch*(i+.5)
        door=i in doors
        sill=.16 if door else 1.35
        lintel=3.05 if door else min(h-.45,3.1)
        span=min(2.25,pitch-.65)
        for side in (-1,1):
            box(cx+side*(pitch+span)/4,y,z+h/2,(pitch-span)/2,.26,h,0)
            box(cx+side*span/2,y,z+(lintel+sill)/2,.09,.28,lintel-sill,2)
        box(cx,y,z+sill/2,span,.24,sill,0)
        box(cx,y,z+(lintel+h)/2,span,.25,h-lintel,0)
        box(cx,y,z+(lintel+sill)/2,span,.06,lintel-sill,3)
        box(cx,y,z+(lintel+sill)/2,.08,.18,lintel-sill,2)
        box(cx,y,z+lintel-.45,span,.17,.08,2)
        box(cx,y,z+lintel,span+.34,.38,.19,1)
        box(cx,y,z+sill,span+.22,.35,.12,1)
        if door:
            box(cx,y+s*.88,z+3.31,span+1,1.9,.17,2)
            box(cx,y+s*1.8,z+3.3,span+1,.09,.13,4)
            for j in (-1,1): box(cx+.16*j,y+s*.12,z+1.28,.045,.06,.68,4)
        else: box(cx,y+s*.14,z+.43,pitch,.08,.35,1)
        box(cx-pitch/2+.16,y+s*.14,z+h/2,.32,.26,h,0)
        box(cx-pitch/2+.16,y+s*.15,z+h-.48,.41,.33,.2,1)
    box(x+w/2,y,z+h-.21,w,.37,.24,1)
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


group='High bay | perimeter'
slab(0,0,91.44,23.84)
for j in range(12):
    panel(3.81+j*7.62,23.84,7.62,5.65,4.5 if j in (0,3,6,10) else 0,4.55,1)
for j in range(4): panel(4.5175+j*9.035,0,9.035,5.65,4.6 if j in (0,2) else 0,4.48)
for j in range(2): panel(80.7825+j*7.105,0,7.105,5.65,4.3,4.46)
for x in [.11,91.33]:end(x,0,23.84,5.65)
for a,b in [(36.14,41),(44,54),(57,71),(74,77.23)]: box((a+b)/2,0,2.825,b-a,.22,5.65,1)
box(56.685,0,4.52,41.09,.24,2.26,1)
group='Front range | classroom and conference suite'
slab(36.14,-7.31,24.51,7.31,1)
slab(63.7,-7.31,13.53,7.31,1)
slab(60.65,-6.4,3.05,6.4,1)
facade(36.14,-7.31,24.51,4.02,-1,7)
facade(63.7,-7.31,13.53,4.02,-1,4)
facade(60.65,-6.4,3.05,4.02,-1,1,doors=(0,))
for x in [36.24,77.13]:end(x,-7.31,7.31,4.02)
for x in [60.65,63.7]:box(x,-6.855,2,.15,.91,4,0)
for x in [59,65]:
    box(x,-5.25,1.98,.17,4.1,3.96,1)

group='Roof | main span'
roof(0,0,91.44,23.84,5.65,2.75)
box(56.685,-3.69,4.69,41.5,7.95,.18,8,.14)
for x in (36.24,77.13):
    solid([(x+t,y,z) for t in (-.1,.1) for y,z in [(-7.31,4.02),(0,4.02),(0,5.23),(-7.31,4.19)]],
          [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],0)
box(56.685,-7.43,4.12,41.35,.23,.26,8)
for j in range(61): box(36.22+j*.68,-3.69,4.79,.035,7.95,.04,8,.14)
for x in [10.4,12.6,16.1,18.4,20.8,25.5,37,39,43.5,68,72,75.3,78.8,82.4,86.5]:
    for s in (-1,1): box(x,11.92+s*5.8,7.23,.54,3.3,.07,1,-s*.227)
for x in [23,30,41,54.6,66,72,81]:
    box(x,18,7.23,1.21,1.56,.9,9)
    box(x,18,7.73,1.42,1.68,.11,2)
# Teaching suite, Reynolds room and high bay from the January 2012 dedication.
for name,h in [('Chair inserts','39863e'),('Carpet','484039'),('Machine enamel','455949'),('Straw','e8c47c')]:
    m=materials[7].copy()
    m.name=ID+' | '+name
    rgb=tuple((v/255)**2.2 for v in bytes.fromhex(h))+(1,)
    m.diffuse_color=rgb
    next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=rgb
    materials.append(m)
group='Approach | freestanding identification and concrete walk'
box(62.17,-10.1,.069,3.49,7.42,.135,9)
for x in (56.02,58.18):
    box(x,-11.56,1.15,.15,.17,2.3,2)
box(57.1,-11.56,1.44,2.42,.18,1.95,2)
for z in (.55,2.26):box(57.1,-11.56,z,2.43,.2,.17,4)
box(57.1,-11.56,2.42,2.59,.25,.071,2)
box(57.1,-11.67,1.011,2.2,.024,.019,7)
for text,z,size,c in [('PURDUE UNIVERSITY',2.26,.124,2),('ADM',2.02,.232,7),
                      ('AGRICULTURAL',1.75,.18,7),('INNOVATION',1.48,.18,7),
                      ('CENTER',1.21,.19,7),('Research Machining Services',.82,.133,7)]:
    sign(text,57.1,-11.672,z,size)
    bpy.context.object.data.materials[0]=materials[c]
group='Front range | suspended ceiling and lighting'
box(56.68,-3.67,3.827,40.68,6.96,.071,7)
for j in range(66):box(36.57+j*.615,-3.78,3.784,.016,6.94,.019,9)
for j in range(9):box(56.68,-6.26+j*.62,3.784,40.6,.016,.019,9)
for x in range(38,77,3):
    for y in (-5.64,-2.53):fixture(x,y,3.732)
group='Reynolds | framed whiteboard and display'
box(71,-3.62,.17,11.67,6.8,.02,13)
box(68.19,-.16,2.1,5.78,.091,1.89,5)
box(68.19,-.217,2.1,5.57,.034,1.69,7)
for x in (65.14,76.98):
    box(x,-4,2.12,.12,2.13,1.25,2)
    box(x,-4,2.12,.14,1.98,1.11,3)
    for k in range(4):box(x,-4.42,2.41-k*.18,.149,.8,.032,7)
box(71,-4,.976,7.54,1.91,.126,5)
for x in (68.49,71,73.51):
    box(x,-4,.56,.19,1.12,.78,2)
    box(x,-4,1.046,.43,.26,.018,2)
for j in range(6):
    x=67.9+1.24*j
    for s in (-1,1):
        y=-4+s*1.47
        cylinder(x,y,.27,.053,.381,2)
        for a in (-1,1):
            box(x,y,.276,.73 if a<0 else .083,.73 if a>0 else .083,.075,2)
            for b in (-1,1):
                cylinder(x+.31*a,y+.31*b,.18,.058,.08,2)
            box(x+a*.345,y,.814,.052,.42,.064,2)
            box(x+a*.345,y,.705,.046,.058,.22,2)
        box(x,y,.646,.69,.62,.126,2)
        box(x,y+s*.31,1.073,.714,.145,.94,2)
        for a in (-1,1):box(x+a*.267,y+s*.231,1.032,.143,.087,.53,12)
        box(x,y+s*.229,1.41,.35,.086,.24,12)
        box(x,y+s*.18,1.42,.095,.014,.086,4)
group='Lab | wall displays, writing surfaces and stackable chairs'
for x in (46.51,51.51):
    box(x,-.188,2.03,4.94,.094,1.72,7)
    box(x,-.238,1.12,4.94,.119,.13,5)
    box(x,-.313,2.08,1.84,.143,1.067,2)
    box(x,-.391,2.08,1.72,.024,.946,10)
    for side in (-1,1):
        for j in range(4):
            box(x+side*1.97,-.242,2.53-j*.19,.65+.15*j,.016,.018,10)
for j in range(4):
    for k in range(18):
        x=38.24+.99*k+(1.04 if k>8 else 0)
        y=-2.44-j*1.22
        box(x,y,.622,.496,.49,.064,10)
        box(x,y-.226,.861,.477,.049,.409,2,-.12)
        for a in (-1,1):
            for b in (-1,1):cylinder(x+a*.205,y+b*.19,.161,.019,.442,2,8)
group='Shop | frames, drop cords and task lighting'
for j in range(12):
    x=3.81+7.62*j
    box(x,11.92,5.61,.18,23.38,.168,7)
    for s in (-1,1):
        box(x,11.92+s*5.84,6.914,.163,12,.18,7,-s*.226)
        for k in range(1,6):
            h=2.55-k*.435
            box(x,11.92+s*k*1.95,5.61+h/2,.112,.112,h,7)
    for y in (4,10,16,21):
        fixture(x,y,5)
        cylinder(x,y,5.04,.02,.58,9)
group='Research machining | enclosed stations, carts and shop benches'
for x in (32,61):
    for y in (5,18.84):box(x,y,2.79,.2,10,5.58,7)
for j in range(16):
    x=3.3+5.51*j
    if min(abs(x-32),abs(x-61))<2:continue
    for y in (5,17):
        if j%3==0:
            bench(x,y)
            for k in range(5):box(x,y,.29+k*.129,1.63,.66,.113,14)
            box(x,y-.14,1.24,.7,.32,.34,9)
        else:
            box(x,y,.53,2.82,1.24,.74,14)
            box(x,y+.46,1.55,2.78,.33,1.56,14)
            box(x,y-.19,1.01,2.68,.93,.192,9)
            for s in (-1,1):
                box(x+s*1.22,y,1.62,.3,.95,1.04,14)
                box(x+s*1.22,y-.505,1.73,.182,.088,.19,4)
            box(x,y,2.22,2.88,.86,.16,14)
            cylinder(x,y-.11,1.57,.123,.64,9)
            box(x+.88,y-.566,1.62,.33,.174,.53,2)
            box(x+.88,y-.66,1.72,.25,.028,.19,3)
        cylinder(x,y,2.46,.021,3.15,2)
        box(x,y,2.48,.087,.083,.23,4)
group='High bay | white steel liner panels, ducting and freestanding tools'
for side in (-1,1):
    box(45.71,11.92+side*5.89,6.87,91.12,12.04,.046,7,-side*.226)
for x in (.235,91.2):
    box(x,11.92,2.87,.049,23.48,5.42,7)
for j in range(12):
    for s in (-1,1):
        w=1.48 if j in (0,3,6,10) else 3.74
        box(3.81+j*7.62+s*(3.81-w/2),23.688,2.87,w,.074,5.43,7)
for y in (3.1,20.7):
    box(45.6,y,5.1,90.58,.53,.49,9)
    for j in range(18):
        box(2.6+j*5.06,y,5.33,.132,.57,.61,7)
        for k in range(6):
            box(3.2+j*5.06,y+(1 if y<10 else -1)*.27,4.989+k*.036,.71,.04,.018,2)
for x in (9,25,42,64,81):
    y=14.6
    box(x,y,.28,1.29,1.05,.24,2)
    box(x,y+.24,1.23,.72,.52,1.72,14)
    box(x,y-.166,1.18,1.87,.68,.18,9)
    cylinder(x,y+.24,2.02,.24,.56,14)
    box(x,y-.19,2.39,.72,1.37,.41,14)
    cylinder(x,y-.58,1.69,.11,.52,9)
    for k in range(4):box(x,y-.38+k*.125,1.28,1.79,.022,.024,2)
    for xx in (x-.68,x+.68):
        cylinder(xx,y-.48,1.06,.121,.23,2)
    box(x+.4,y-.43,2.33,.17,.21,.27,4)
    box(x+.4,y-.43,2.61,.026,.026,.33,2)
for x in (12,45,69):
    for j in range(7):box(x-.65+j*.214,14,.31,.172,1.35,.067,5)
    for s in (-1,1):
        box(x+s*.58,14,.222,.124,1.33,.121,5)
        for t in (-1,1):box(x+s*.58,14+t*.54,.782,.064,.064,.921,14)
        box(x+s*.58,14,1.25,.073,1.16,.073,14)
        box(x,14+s*.54,1.25,1.22,.073,.073,14)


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
