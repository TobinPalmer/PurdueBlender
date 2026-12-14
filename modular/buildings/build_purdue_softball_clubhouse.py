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
                  '994d38 e0d3b9 222930 4f8295 d5ad60 ac6639 39765c f5efe1 c2cbd0 999995 364051 fff5d2'.split()):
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
    prev=group
    group='Roof | metal hips'
    x-=.29
    y-=.29
    w+=.58
    d+=.58
    a=d/2
    solid([(x,y,h),(x+w,y,h),(x+w,y+d,h),(x,y+d,h),(x+a,y+a,h+rise),(x+w-a,y+a,h+rise)],
          [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],8)
    box(x+w/2,y+a,h+rise,w-d+.1,.15,.13,7)
    for s in [-1,1]:
        box(x+w/2,y+a+s*a,h-.08,w,.13,.23,1)
        box(x+w/2+s*w/2,y+a,h-.08,.13,d,.23,1)
        for j in range(1,int(w/.55)):
            u=.55*j
            length=min(u,w-u,a)
            box(x+u,y+a+s*(a-length/2),h+rise*.5*length/a+.02,.028,length*math.hypot(a,rise)/a,.036,7,-s*math.atan2(rise,a))
    group=prev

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


soft=asset['GIS_FID']==863
length,depth,start,width,base,link,span=(35.95,12.8,40.83,24.37,0,4.67,6.4) if soft else (36.07,12.9,38.4,28.15,0,5.23,5.89)
# Baseball uses the southern edge of its main block as the local datum.
group='Clubhouse | brick piers and glazing'
slab(0,0,length,depth,1)
facade(0,0,length,4.65,-1,10,doors=(4,) if soft else (4,7))
facade(0,depth,length,4.65,1,10,doors=(6,))
end(.1,0,depth,4.65)
end(length-.1,0,depth,4.65,2.5,link+span/2)
roof(0,0,length,depth,4.65,1.7)
group='Link | glazed corridor'
slab(length,link,start-length,span)
for y in [link,link+span]:
    box((length+start)/2,y,1.82,start-length,.15,3.64,3)
    for i in range(5): box(length+i*(start-length)/4,y,1.82,.12,.26,3.64,2)
group='Roof | connector'
for side in (-1,1):
    box((length+start)/2,link+span/2+side*span/4,4.25,start-length+.25,span*.56,.18,8,-side*.36)
    box((length+start)/2,link+span/2+side*span/2,3.64,start-length,.21,.18,1)
group='Practice hall | shell'
d=16.26 if soft else 16.35
slab(start,base,width,d,6)
end(start+.1,base,d,6.4,2.5,link+span/2)
end(start+width-.1,base,d,6.4)
for s,y in [(-1,base),(1,base+d)]:
    box(start+width/2,y,2.25,width,.28,4.5,0)
    box(start+width/2,y,5.19,width,.12,1.38,3)
    box(start+width/2,y,6.14,width,.36,.52,1)
    for j in range(9):
        x=start+.22+(width-.44)*j/8
        box(x,y,3.18,.45,.67,6.36,0)
        box(x,y,4.51,.55,.74,.19,1)
    box(start+width/2,y,4.42,width,.5,.18,1)
    box(start+width/2,y+s*.24,3.39,13,.22,1.38,2)
    sign('P U R D U E   /   '+('SOFTBALL' if soft else 'BASEBALL'),start+width/2,y+s*.38,3.4,.73,s)
roof(start,base,width,d,6.4,2.25)
group='Hitting lanes | netting and plates'
for y in [1,5.75,10.5,15.25]:
    for i in range(25):
        box(start+width/2,y,.25+i*.18,width-2,.018,.018,2)
    for j in range(int((width-2)/.2)+1):
        box(start+1+j*.2,y,2.42,.018,.018,4.5,2)
for y in [3.375,8.125,12.875]:
    for x in [start+3,start+width-3]:
        box(x,y,.18,.49,.46,.035,7)
        for side in [-1,1]: box(x,y+side*.7,.18,1.8,.05,.036,7)
    for i in range(5):
        box(start+2+i*(width-4)/4,y,6,2.5,.32,.12,11)
group='Team suite | lockers'
box(6.5,depth/2,.177,12.45,depth-.48,.034,10)
box(6.5,depth/2,.202,4.28,2.4,.025,4)
box(6.5,depth/2,.22,4.06,2.18,.02,2)
for x in [4.5,8.5]:
    box(x,depth/2,.236,.08,2.18,.015,4)
for x in [13,23,29]:
    for a,b in [(0,5),(7.4,depth)]: box(x,(a+b)/2,2,.14,b-a,4,1)
for side in [-1,1]:
    y=depth/2+side*4.75
    for j in range(14 if soft else 16):
        x=1.06+j*(10.95/(13 if soft else 15))
        box(x,y,.46,.7,.68,.6,5)
        box(x,y+side*.33,1.52,.7,.06,1.85,10)
        for k in [-1,1]: box(x+k*.35,y,1.5,.055,.7,1.86,5)
        for z in [.78,2.05,2.45]: box(x,y,z,.74,.72,.07,5)
        box(x,y-side*.37,2.27,.59,.05,.21,4)
    box(6.5,y-side*1.82,.64,9.6,.55,.12,5)
    for x in (2.2,6.5,10.8): box(x,y-side*1.82,.37,.17,.49,.46,2)
group='Locker details | labels and gear'
for side in (-1,1):
    y=depth/2+side*4.75
    for j in range(14 if soft else 16):
        x=1.06+j*(10.95/(13 if soft else 15))
        sign(str(1+j+(0 if side<0 else (14 if soft else 16))).zfill(2),x,y-side*.41,2.27,.14,-side)
        box(x,y-side*.37,2.27,.51,.066,.185,2)
        if j%3:
            box(x,y,1.62,.39,.23,.66,7 if j%2 else 2)
            box(x,y,1.85,.57,.25,.23,7 if j%2 else 2)
            box(x,y-side*.13,1.57,.33,.04,.044,4)
        box(x,y,.91,.52,.33,.21,10)
        box(x,y-.01,.99,.39,.34,.03,4)
if not soft:
    sign('BASEBALL',6.5,6.45,.24,.58)
    bpy.context.view_layer.objects.active.rotation_euler=(0,0,0)
group='Meeting room | lounge | treatment'
for i in range(4):
    for j in range(4):
        x,y=14.1+i*1.32,1.8+j*1.26
        box(x,y,.58,.89,.83,.71,10)
        box(x,y+.39,1.05,.89,.12,.65,10)
box(16.3,.25,2.1,4,.12,1.95,2)
box(16.3,.33,2.1,3.77,.03,1.72,3)
for x in (21,25):
    box(x,10,.56,3.5,1,.75,10)
    box(x,10.5,1.08,3.5,.26,.8,10)
for x in [30.5,33.5]:
    for y in (3,9):
        box(x,y,1,.95,2.3,.2,10)
        box(x,y,.55,.65,1.8,.74,9)
for x in range(2,36,4):
    for y in [3,9]: box(x,y,4.39,2,.35,.09,11)


def gable_detail(x,y,d,h,s,n,levels):
    pitch=d/n
    for j in range(n+1):
        cy=y+j*pitch
        box(x,cy,h/2,.37,.34,h,0)
        box(x,cy,.49,.47,.47,.98,1)
        box(x,cy,h-.4,.46,.46,.22,1)
        if j==n: break
        cy+=pitch/2
        for z in levels:
            w=pitch*.66
            box(x+s*.14,cy,z,.13,w,1.62,2)
            box(x+s*.22,cy,z,.065,w-.16,1.44,3)
            box(x+s*.27,cy,z,.07,.075,1.52,2)
            box(x+s*.27,cy,z+.32,.07,w,.08,2)
            for k in [-1,1]: box(x+s*.2,cy,z+k*.85,.28,w+.19,.14,1)
    box(x+s*.15,y+d/2,h-.15,.3,d,.24,1)
    for j in range(5): box(x+s*.16,y+d/2,h+.32+j*.13,.15,1.6,.07,8)

group="End elevations | pilasters and trim"
gable_detail(.1,0,depth,4.65,-1,4,[2.2])
gable_detail(start+width-.1,base,d,6.4,1,5,[5.1])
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
