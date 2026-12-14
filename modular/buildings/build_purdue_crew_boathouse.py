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
                  '994d38 e0d3b9 222930 4f8295 d5ad60 ac6639 39765c f5efe1 c2bab0 999995 364051 fff5d2'.split()):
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


group='Boathouse | lower bays'
slab(-1.73,-36.88,41.43,36.88)
end(-1.63,-36.88,36.88,4.55)
end(39.6,-36.88,36.88,4.55)
facade(-1.73,-36.88,41.43,4.55,-1,12,doors=(5,6,9))
last=-1.73
for a in [0,7.62,15.23,22.34,31.98]:
    box((last+a)/2,-.1,2.27,a-last,.3,4.54,0)
    box(a+2.435,-.1,4.26,4.87,.34,.58,1)
    for j in range(9):
        box(a+2.435,-.31,.37+j*.42,4.87,.12,.396,3 if j in (5,6) else 8)
    for j in range(5): box(a+j*1.2175,-.22,2,.055,.1,3.84,2)
    last=a+4.87
box((last+39.7)/2,-.1,2.27,39.7-last,.3,4.54,0)
group='Boat storage | racks and shells'
for x in [2.435,10.055,17.665,24.775]:
    for s in [-1,1]:
        for y in [-6,-13,-20,-27]:
            box(x+s*3,y,2.16,.14,.14,4,2)
            for i in range(4): box(x+s*2.46,y,.64+i*.89,1.26,.12,.13,4)
        for k in range(4):
            z=.95+k*.89
            for y0 in [-9.3,-25.5]:
                verts=[]
                for j in range(21):
                    f=math.sin(math.pi*j/20)**.64+.012
                    for u,v in [(-.27,.15),(0,-.19),(.27,.15)]:
                        verts.append((x+s*2.4+f*u,y0+(j-10)*.775,z+f*v))
                solid(verts,[(3*j+i,3*j+(i+1)%3,3*j+3+(i+1)%3,3*j+3+i)
                             for j in range(20) for i in range(3)],(7,4,2,7)[k])
for y in range(-31,-3,4):
    box(38,y,.65,1,3,1,8)
    box(38,y,1.2,1.1,3.2,.11,5)
    for x in (6,13.8,21,29,37): box(x,y,4.24,.38,2.2,.1,11)
group='Upper level | training rooms'
box(16.135,-18.44,4.55,35.73,36.88,.24,9)
box(36.85,-14,4.55,5.7,28,.24,9)
for y,s in [(-36.88,-1),(0,1)]: facade(-1.73,y,41.43,4.42,s,12,4.55)
for x in [-1.63,39.6]: box(x,-18.44,6.76,.23,36.88,4.42,1)
for y in (-30,-10):
    box(19,y,6.67,.17,12,4,1)
    box(18.88,y,6.23,.08,11,2.65,3)
for i in range(26):
    box(36,-36.21+i*.31,.16+(i+.5)*4.51/26,2.8,.32,4.51/26,1)
for x in [2,6,10,14,23,27,31]:
    for y in range(-30,-2,4):
        box(x,y,4.92,.14,2.52,.13,8)
        box(x,y-.3,5.07,.44,.45,.17,2)
        box(x,y+1,5.12,.36,.54,.86,2)
        box(x,y+1,5.7,.08,.08,.56,8)
        box(x,y+1,5.99,.36,.09,.27,2)
        for yy in (y-1.1,y+1): box(x,yy,4.8,.65,.22,.24,2)
        box(x,y,8.65,.4,2,.12,11)
group='Entrance | canopy and lettering'
for x in (13.5,24.45):
    box(x,-38,2,.44,.44,4,0)
    box(x,-38,.66,.67,.67,1.32,1)
box(18.975,-37.6,4.12,11.65,2.22,.27,2)
box(18.975,-38.65,4.23,11.65,.18,.99,2)
sign('P U R D U E    C R E W',18.975,-38.77,4.24,.71)
group='Roof | longitudinal span and south portal'
for side in (-1,1):
    x=18.985+side*10.5
    def along(y,d,z,w,h,c):
        # Centre ridge runs north to south.
        angle=math.atan2(3.1,21)
        start=len(parts.get(group,([],))[0]) if group in parts else 0
        box(0,side*10.5,z,d,w,h,c,-side*angle)
        verts=parts[group][0]
        for k in range(start,len(verts)):
            v=verts[k]
            verts[k]=Vector((18.985+v.y,y-v.x,v.z))
    along(-18.44,37.57,10.52,21.24,.17,8)
    for n in range(62):along(-36.85+n*.6,.038,10.625,21.24,.042,1)
for y in (-36.88,0):
    solid([(xx,y+t,z) for t in (-.1,.1) for xx,z in [(-1.73,8.97),(39.7,8.97),(18.985,12.07)]],
          [(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],1)
box(18.985,-18.44,12.1,.21,37.6,.15,8)
box(18.98,-32.5,11.64,11.65,10,1.04,8)
box(18.98,-32.5,12.18,11.89,10.19,.1,8)
group='Stair | rails and floor edging'
for x in (34.58,37.42):
    for i in range(0,26,3):
        box(x,-36.21+i*.31,.16+(i+1)*4.51/26+.48,.06,.06,.96,2)
    box(x,-32.34,3.42,.08,9.25,.08,2,math.atan2(4.51,8.06))
for x in [34.05]:
    box(x,-32.4,5.16,.08,8.72,1.03,2)
group='Upper level | monitor bank and mirrors'
for x in (18.69,19.31):
    for y in (-31,-27,-23,-14,-10,-6):
        box(x,y,7.52,.14,1.48,.89,2)
        box(x+(.09 if x>19 else -.09),y,7.52,.05,1.32,.73,3)
group='Community bay'
box(34.4,.19,4.38,6.1,.24,.67,2)
sign('COMMUNITY BAY',34.4,.35,4.38,.5,1)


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
for x,s in [(-1.63,-1),(39.6,1)]: gable_detail(x,-36.88,36.88,8.97,s,10,[2.1,6.7])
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
