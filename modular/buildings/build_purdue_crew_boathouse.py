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
for name,h in zip(['Brick','Limestone','Graphite','Glass','Old gold','Oak','Turf','Porcelain','Metal roof','Concrete','Upholstery','Lighting','Rubber'],
                  '994d38 e0d3b9 222930 4f8295 d5ad60 ac6639 39765c f5efe1 c2bab0 999995 364051 fff5d2 453c38'.split()):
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
# Garage face in West Lafayette parks plan p.82. North-facing doors read
# from east to west, with two service doors between the two eastern bays.
for a in [0,7.62,15.23,22.34,31.98]:
    box((last+a)/2,-.1,2.27,a-last,.3,4.54,0)
    box(a+2.435,-.1,4.26,4.87,.34,.58,1)
    box(a+2.435,-.15,2.06,4.86,.095,3.82,8)
    for j in range(41):box(a+2.435,-.093,.21+j*.092,4.84,.024,.012,9)
    for x in (a+.038,a+4.832):box(x,-.085,2.06,.076,.31,3.82,2)
    box(a+2.435,.025,4,.105+4.87,.27,.095,2)
    for j in range(4):
        box(a+2.435,.12+j*.078,5.52,.53,.09,.21,2)
    box(a+2.435,.32,5.409,.46,.29,.035,11)
    last=a+4.87
box((last+39.7)/2,-.1,2.27,39.7-last,.3,4.54,0)
for x in (28.48,30.67):
    box(x,.064,1.414,1.23,.067,2.51,2)
    box(x,.106,1.39,1.064,.037,2.41,13)
    box(x+.41,.15,1.28,.045,.073,.241,9)
    box(x,.147,2.95,.14,.19,.24,2)
box(18.985,.073,4.26,41.43,.104,.53,1)
box(18.985,-.02,6.75,41.43,.245,4.42,1)
for x in (5.86,13.91,21.13,29.56):
    for y in (.129,-.182):
        box(x,y,6.56,.94,.079,1.84,2)
        box(x,y+.051*(1 if y>0 else -1),6.56,.819,.029,1.68,3)
        box(x,y,6.18,.95,.24,.069,7)
for label,x,z,size in [('City of West Lafayette',34.41,4.72,.351),('Community Bay',34.41,4.356,.221)]:
    sign(label,x,.151,z,size,1)
    bpy.context.object.data.materials[0]=materials[2]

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
    for x in (6,13.8,21,29,37):
        if x==37 and y<-28:continue
        box(x,y,4.04,.38,2.2,.1,11)
        for dy in (-.82,.82):box(x,y+dy,4.25,.03,.03,.36,2)
group='Upper level | training rooms'
box(16.135,-18.44,4.55,35.73,36.88,.24,9)
box(36.85,-14,4.55,5.7,28,.24,9)
for y,s in [(-36.88,-1)]: facade(-1.73,y,41.43,4.42,s,12,4.55)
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
        box(x,y+1,5.11,.094,.136,.52,2)
        box(x,y+1,5.7,.068,.068,.56,2)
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
group='Training | flywheels, footrests and floor tiles'
def rod(a,b,r,c,n=12):
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    p=axis.orthogonal().normalized()*r
    q=axis.cross(p)
    pts=[v+p*math.cos(i*math.tau/n)+q*math.sin(i*math.tau/n) for v in (a,b) for i in range(n)]
    solid(pts,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],c)
def wheel(x,y,z):
    for w,r,c in [(.18,.318,2),(.193,.267,9),(.212,.245,10),(.23,.093,2),(.248,.041,4)]:
        rod((x-w/2,y,z),(x+w/2,y,z),r,c,24)
    for k in range(16):
        t=math.tau*k/16
        for s in (-1,1):
            rod((x+.108*s,y,z),(x+.108*s,y+.253*math.cos(t),z+.253*math.sin(t)),.008,2,6)
for x in [2,6,10,14,23,27,31]:
    for y in range(-30,-2,4):
        wheel(x,y+1,5.27)
        rod((x-.29,y+.62,5.41),(x+.29,y+.62,5.41),.031,2)
        rod((x,y+.65,5.40),(x,y+1,5.31),.019,9)
        box(x,y+.94,5.99,.31,.042,.217,3)
        for s in (-1,1):
            box(x+s*.144,y+.4,5.09,.174,.39,.066,2,.74)
            box(x+s*.144,y+.4,5.14,.188,.094,.053,9,.74)
for x,w,y,d in [(16.135,35.73,-18.44,36.88),(36.85,5.7,-14,28)]:
    box(x,y,4.676,w,d,.012,13)
    for j in range(int(w/1.2)):box(x-w/2+.6+j*1.2,y,4.683,.015,d,.004,10)
    for j in range(int(d/1.2)):box(x,y-d/2+.6+j*1.2,4.683,w,.015,.004,10)
group='Roof | exposed steel and pendant supports'
for y in (-34,-26,-18,-10,-2):
    box(19,y,8.91,41.14,.16,.19,2)
    for s in (-1,1):
        rod((19,y,11.82),(19+s*20.32,y,8.96),.107,2)
        for j in range(1,8):
            x=19+s*2.5*j
            box(x,y,8.94+(2.91-.353*j)/2,.083,.107,2.91-.353*j,2)
for x in (2,6,10,14,23,27,31):
    box(x,-18.44,8.94,.086,36.42,.09,2)
    for y in range(-30,-2,4):
        for s in (-1,1):box(x,y+s*.79,8.792,.027,.027,.199,9)
group='Lower training bay | cycle row and lifting frames'
for j in range(7):
    y=-6.7-j*2.74
    for k in range(3):
        for l in range(3):
            box(30.32+k*.84,y-.86+l*.86,.174,.832,.851,.027,13 if (k+l+j)%2 else 10)
    x=31.16
    wheel(x,y+.44,.536)
    for s in (-1,1):box(x,y+s*.55,.236,.76,.117,.103,2)
    for a,b in [((x,y-.55,.24),(x,y+.55,.24)),((x,y-.55,.24),(x,y+.52,.97)),
                ((x,y-.37,1.12),(x,y,.42)),((x,y+.55,.24),(x,y+.38,1.32))]:
        rod(a,b,.052,2)
    box(x,y-.37,1.14,.29,.39,.09,2)
    rod((x-.31,y+.38,1.32),(x+.31,y+.38,1.32),.031,2)
    for s in (-1,1):box(x+s*.17,y+s*.12,.494,.162,.22,.053,9)
for y in (-24.4,-27.7,-31):
    for s in (-1,1):
        box(31,y+s*.8,1.5,.09,.09,2.68,2)
        box(31,y+s*.8,.223,1.54,.14,.127,2)
    box(31,y,2.8,.12,1.75,.091,2)
    rod((31.13,y-1.21,1.46),(31.13,y+1.21,1.46),.031,9)
    for s in (-1,1):
        rod((31.13,y+s*.93,1.46),(31.13,y+s*1.07,1.46),.226,2)
        box(31.1,y+s*.8,1.41,.29,.11,.07,9)
group='Team history | framed regatta gallery and oars'
box(-1.46,-18.7,6.69,.1,31.34,4.03,7)
box(-1.39,-18.7,5.78,.064,31.33,.092,2)
for j in range(14):
    y=-32.4+j*2.07
    for k in range(2):
        z=6.44+k*.91
        box(-1.38,y,z,.073,1.24,.786,2)
        box(-1.337,y,z,.022,1.115,.665,7)
        box(-1.319,y,z,.014,.985,.524,10 if j%2 else 9)
        box(-1.305,y,z-.203,.021,.519,.058,4)
group='Bay | joists, block lining and equipment racks'
box(39.43,-13.93,2.28,.09,27.41,4.23,1)
for k in range(18):box(39.372,-13.93,.41+k*.22,.026,27.41,.012,9)
for y in range(-26,-2,4):
    box(32.97,y,4.31,12.75,.18,.185,2)
    box(32.97,y,4.196,12.75,.29,.05,2)
for y in (-4,-15,-23):
    for z in (1.4,2.12,2.84):
        box(39.12,y,z,.48,2.27,.073,2)
        box(38.92,y,z+.167,.12,1.94,.25,4)
for x in (34.05,):
    box(x,-32.44,5.68,.087,8.75,.093,2)
    for j in range(8):box(x,-36.63+j*1.16,4.99,.074,.084,1.38,2)
group='Garage face | brick coursing and sills'
for a,b in ((-1.73,0),(4.87,7.62),(12.49,15.23),(20.1,22.34),(27.21,27.84),(29.13,30.03),(31.32,31.98),(36.85,39.7)):
    box((a+b)/2,.067,.38,b-a,.044,.44,13)
    for j in range(36):
        z=.62+j*.093
        box((a+b)/2,.056,z,b-a,.017,.009,9)
        for k in range(int((b-a-.14)/.28)):
            box(a+.105+k*.28+.14*(j%2),.056,z+.046,.009,.017,.089,9)
for x in (5.86,13.91,21.13,29.56):
    box(x,.14,5.61,1.16,.29,.096,9)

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
