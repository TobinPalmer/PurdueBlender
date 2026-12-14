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
for name,h in zip(['Brick','Limestone','Graphite','Glass','Old gold','Oak','Turf','Porcelain','Metal roof','Concrete','Upholstery','Lighting','Sea glass','Violet','Pale sage','Burnished clay','Gray tile','Pool blue','Rubber'],
                  '984f3c e0d3b9 222930 415260 d5ad60 885035 39765c f5efe1 a45341 999995 364051 fff5d2 397b7b 56365f b5c9c3 b77859 8c9193 52b2cb 364759'.split()):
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


def cylinder(x,y,z,r,h,c,n=32):
    pts=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),z+j*h) for j in (0,1) for i in range(n)]
    solid(pts,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],c)


def prism(poly,z,h,c):
    n=len(poly)
    if sum(x*b-y*a for (x,y),(a,b) in zip(poly,poly[1:]+poly[:1]))<0:
        poly=poly[::-1]
    solid([(x,y,k) for k in (z,z+h) for x,y in poly],
          [tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],c)
def wall(a,b,z,w,h,c):
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    length=math.hypot(dx,dy)
    if length<.001:return
    u,v=-dy*w/length/2,dx*w/length/2
    prism([(x-u,y-v),(x+dx-u,y+dy-v),(x+dx+u,y+dy+v),(x+u,y+v)],z,h,c)
def roof(x,y,w,d,z,inset,rise,plant=False):
    outline=[(x,y),(x+w,y),(x+w,y+d),(x,y+d)]
    top=[(x+inset,y+inset),(x+w-inset,y+inset),(x+w-inset,y+d-inset),(x+inset,y+d-inset)]
    solid([(a,b,z) for a,b in outline]+[(a,b,z+rise) for a,b in top],[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],8)
    for i in range(4):
        wall(outline[i],outline[(i+1)%4],z-.18,.24,.22,2)
        wall(top[i],top[(i+1)%4],z+rise,.12,.13,8)
        a,b=outline[i],outline[(i+1)%4]
        n=int(math.dist(a,b)/.58)
        for j in range(n):
            t=j/n
            def point(q):
                return (q[i][0]*(1-t)+q[(i+1)%4][0]*t,q[i][1]*(1-t)+q[(i+1)%4][1]*t)
            u,v=point(outline),point(top)
            solid([(u[0],u[1],z),(v[0],v[1],z+rise),(v[0],v[1],z+rise+.046),(u[0],u[1],z+.046)],[(0,1,2,3)],5)
    prism(top,z+rise-.13,.13,7 if plant else 8)
    if plant:
        for j in range(max(1,int(max(w,d)/14))):
            a=x+w/2 if d>w else x+inset+4+j*10
            b=y+d/2 if w>=d else y+inset+4+j*10
            box(a,b,z+rise+.64,4.1,3.6,1.28,9)
            for k in [-1,1]:
                cylinder(a+k,b,z+rise+1.28,.78,.11,2)
                for r in range(5): box(a+k,b-.56+r*.28,z+rise+1.4,1.1,.052,.04,9)
def perimeter(poly,h,levels,glass=False):
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if asset['GIS_FID']==689 and a in [outline[11],outline[12]]:
            # South hospital owns the interior partition at this shared seam.
            continue
        if asset['GIS_FID']==689:
            if b==outline[11]: b=(b[0],b[1]-.23)
            if a==outline[13]: a=(a[0]+.25,a[1])
        length=math.dist(a,b)
        def pt(f):return (a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
        equine=asset['GIS_FID']==689
        broad=equine and (abs(a[1]+137.42)<.2 and abs(b[1]+137.42)<.2)
        n=max(1,round(length/(1.58 if glass or broad else 3.14)))
        for j in range(n):
            u,v=pt(j/n),pt((j+1)/n)
            # Keep public entrances and corridors clear at ground level.
            portal=None
            cx,cy=pt((j+.5)/n)
            if abs(b[1]-a[1])<.12:
                for yy,xx in [(8.13,-8.62),(-143.82,46),(8.13,9),(0,9),(-41.05,10),(-46.33,10),(-64.01,10),(-69.09,10)]:
                    if abs(cy-yy)<.16 and abs(cx-xx)<1.68:portal=xx
            if abs(a[0]+2.84)<.05 and abs(b[0]+2.84)<.05 and abs(cy+55)<1.76:portal=-55
            if abs(a[0]+27.12)<.05 and abs(b[0]+27.12)<.05 and abs(cy+71)<1.6:portal=-71
            if glass and ((abs(b[1]-a[1])<.1 and length>=10 and cx>0 and abs(cx-10)<2.1) or (abs(b[0]-a[0])<.1 and length<7 and cx<-20 and abs(cy+71)<1.6)):
                continue
            if length<2:
                wall(u,v,.15,.24,h-.15,0)
                continue
            for level in range(levels):
                z=level*h/levels
                if portal is not None and not level:
                    wall(u,v,3.27,.26,h/levels-3.27,0)
                    continue
                curtain=glass or (broad and j<5)
                l,r=(.045,.955) if curtain else ((.31,.69) if equine else ((.13,.87) if j%4!=3 else (.325,.675)))
                p,q=pt((j+l)/n),pt((j+r)/n)
                s=.25 if curtain else (1.02 if levels==2 else 1.95)
                t=h/levels-.61 if glass else (3.48 if levels==2 else 3.19)
                wall(u,p,z,.28,h/levels,0 if not glass else 2)
                wall(q,v,z,.28,h/levels,0 if not glass else 2)
                wall(p,q,z,.25,s,0)
                wall(p,q,z+s,.11,t-s,3)
                wall(p,q,z+t,.25,h/levels-t,0)
                for at in (s,t-.56,t):wall(p,q,z+at,.22,.065,2)
                for at in ((l,r) if equine and not curtain else (l,.5,r)):
                    wall(pt((j+at-.011)/n),pt((j+at+.011)/n),z+s,.21,t-s,2)
                # Gypsum lining on the room side of the masonry.
                side=-1 if asset['GIS_FID']==689 else 1
                vx=side*(a[1]-b[1])*.151/length
                vy=side*(b[0]-a[0])*.151/length
                def shift(pt):return pt[0]+vx,pt[1]+vy
                for e,f in ((u,p),(q,v)):
                    wall(shift(e),shift(f),z,.032,h/levels,7)
                wall(shift(p),shift(q),z,.035,s,7)
                wall(shift(p),shift(q),z+t,.035,h/levels-t,7)
                wall(p,q,z+s-.12,.45,.12,1)
        wall(a,b,.12,.36,.26,1)
        wall(a,b,h-.33,.43,.18,1)
        wall(a,b,h-.13,.62,.17,2)
        if not glass and length>4:
            for band in ([.79,3.84,4.24,5.06,8.13] if levels==2 else [.73,3.42,5]):
                wall(a,b,band,.313,.06,15)
            for j in range(n):
                u=pt((j+.005)/n)
                v=pt((j+.041)/n)
                wall(u,v,.36,.33,h-.76,15)
def chair(x,y,z=0,c=10):
    box(x,y,z+.49,.71,.66,.24,c)
    box(x,y+.31,z+.87,.72,.16,.77,c)
    for k in [-1,1]:
        box(x+k*.36,y,z+.61,.09,.63,.6,c)
        for j in [-1,1]:box(x+k*.29,y+j*.25,z+.26,.06,.06,.28,2)
def monitor(x,y,z):
    box(x,y,z+.21,.058,.09,.39,2)
    box(x,y,z+.46,.57,.11,.39,2)
    box(x,y-.065,z+.46,.51,.03,.33,3)
def counter(x,y,z,w):
    box(x,y,z+.6,w,.83,.91,7)
    box(x,y,z+1.07,w+.08,.99,.084,9)
    for j in range(int(w)):
        box(x-w/2+.52+j,y-.43,z+.64,.94,.05,.73,1)
        box(x-w/2+.52+j,y-.47,z+.88,.31,.04,.035,2)
def lobby(x,y):
    box(x,y+3,2.19,9,.24,4.3,5)
    for s in (-1,1):
        box(x+s*4.72,y+1.2,2.13,.4,3.8,4.03,14)
    box(x,y+1.17,3.92,9.45,3.8,.31,14)
    for j in range(18):box(x,y+2.87,.28+j*.218,8.95,.02,.018,1)
    counter(x,y,0,7.4)
    for a in (-2.4,0,2.4):
        monitor(x+a,y,1.1)
        chair(x+a,y+1)
    for j in range(5):
        box(x-3.2+j*1.6,y,3.68,.034,.034,.71,9)
        cylinder(x-3.2+j*1.6,y,3.18,.151,.21,11)
    for j in range(4):
        chair(x+5.8,y-3+j*1.23,0,5)
    for k in range(10):
        box(x,y-3.35+k*.62,.168,9.25,.613,.015,16 if k%2 else 9)
    for k in range(3):
        box(x-2.5+k*2.5,y-.55,.59,2.44,.18,.78,7)
        box(x-2.5+k*2.5,y-.55,1.05,2.47,.33,.072,1)
    box(x,y+2.83,2.55,5,.13,1.05,2)
    sign('PURDUE   /   VETERINARY HOSPITAL',x,y+2.73,2.56,.238)
def table(x,y,z=0):
    box(x,y,z+.32,.77,1.58,.18,9)
    box(x,y,z+.66,.31,.49,.69,2)
    box(x,y,z+1.06,.87,1.96,.12,9)
    box(x,y,z+1.15,.81,1.91,.06,12)
    for i in (-1,1):
        for j in (-1,1):box(x+i*.33,y+j*.64,z+.22,.13,.16,.12,2)
def ceiling(x,y,w,d,z):
    box(x+w/2,y+d/2,z,w,d,.16,7)
    for i in range(int(w/3)):
        for j in range(int(d/3)):
            box(x+1.5+i*3,y+1.5+j*3,z-.1,1.26,.69,.07,11)
def entrance(x,y,w):
    box(x,y,3.68,w+1,4.2,.28,2)
    box(x,y-2.08,3.92,w+1,.14,.47,2)
    sign('SMALL ANIMAL HOSPITAL' if asset['GIS_FID']==691 else 'EQUINE HOSPITAL',x,y-2.17,3.92,.267)
    box(x,y-2.09,3.71,w+1,.1,.15,4)
    for s in [-1,1]:
        box(x+s*(w/2-.21),y-1.83,1.82,.29,.31,3.64,9)
        box(x+s*w*.25,y-.49,1.83,w/2,.1,3.36,3)
        box(x+s*.14,y-.61,1.36,.055,.07,.68,1)
    for a in [-.5,-.25,0,.25,.5]:box(x+a*w,y-.59,1.84,.067,.11,3.42,2)
    box(x,y-.61,2.81,w,.12,.087,2)
    box(x,y-1.2,.1,w+1,2.48,.2,9)
group='Foundation | GIS perimeter'
outline=meta['local_ring']
prism(outline,0,.16,9)


group='Exterior | brick wings'
wings=[(-15.23,8.13,34.52,12.8),(-.4,-41.05,27.81,41.05),(-2.84,-64.01,26.4,17.68),(-27.12,-89.52,58.93,20.43)]
for x,y,w,d in wings: perimeter([(x,y),(x+w,y),(x+w,y+d),(x,y+d)],8.64,2)
for x,y,w,d in [(2.13,0,14.72,8.13),(2.13,-46.33,18.38,5.28),(.16,-69.09,19.73,5.08),(-54.28,-74.17,27.16,6.10)]:
    perimeter([(x,y),(x+w,y),(x+w,y+d),(x,y+d)],4.28,1,True)
group='Entrance | west and emergency'
entrance(-8.62,8,5.8)
box(-4.44,-55,3.62,3.65,6.14,.23,2)
for sy in (-1,1):
    box(-5.92,-55+sy*2.76,1.82,.25,.26,3.64,9)
    box(-3.02,-55+sy*1.22,1.65,.1,2.42,3.04,3)
    box(-3.1,-55+sy*.13,1.38,.07,.048,.76,1)
box(-3.09,-55,2.68,.11,4.95,.09,2)
box(-3.51,-55,.118,1.33,5.3,.23,9)
group='Reception | client seating and feline lounge'
lobby(-6,15.6)
for j in range(5):
    chair(7+j*1.26,13.4,0,13)
    chair(7+j*1.26,18.42,0,10)
for x in [4.1,8.3,12.5,16.7]:box(x,11.95,1.75,.16,6.4,3.2,7)
group='Exams | 16 suites'
for k in range(56):
    box(13.22,-.42-k*.687,.171,8.36,.681,.021,16 if k%3 else 9)
for i in range(8):
    y=-2.85-i*4.44
    for x in (4.3,22.65):
        s=1 if x<10 else -1
        box(x,y-2.22,2.1,8.86,.13,3.94,7)
        box(x+s*4.42,y-.65,2.1,.15,3.14,3.94,14)
        box(x+s*4.42,y-.65,.76,.19,3.14,1.23,7)
        box(x+s*4.42,y-.65,1.39,.21,3.14,.047,9)
        box(x+s*4.42,y-.65,.26,.22,3.14,.18,2)
        box(x+s*4.42,y+1.54,3.3,.15,1.31,1.51,1)
        box(x+s*4.42,y+.97,1.35,.23,.1,2.4,5)
        counter(x-1.6*s,y+1.61,0,3.1)
        monitor(x-1.6*s,y+1.55,1.1)
        table(x,y-.34)
        chair(x+2.51*s,y+.22,0,13)
        box(x+s*4.53,y-.43,1.74,.09,1.07,.68,2)
        box(x+s*4.59,y-.43,1.74,.04,.95,.58,3)
        if i%2==0:
            for j in range(3):chair(x+s*5.25,y-1.36+j*.82,0,13)
group='Ward | imaging and emergency'
for j in range(8):
    for y in [-61,-48.1]:
        x=.3+j*2.88
        box(x,y,1.34,2.65,2.1,2.32,9)
        box(x,y-1.08,1.36,2.39,.11,2.15,2)
        for k in range(13):box(x-1.1+k*.18,y-1.16,1.36,.046,.06,2.1,9)
        box(x,y-1.22,.64,.98,.26,.23,3)
for x in [-23,-18,-13,-8,-3,2,7,12]:
    for y in [-73.7,-84]:
        table(x,y)
        counter(x,y+2.1,0,3.22)
        monitor(x,y+2,1.1)
group='Rehabilitation | pool and exercise storage'
box(21.2,-79.74,.29,5.41,3.82,.25,1)
box(21.2,-79.74,.422,4.98,3.4,.032,17)
for k in range(7):
    box(19.08+k*.69,-79.74,.441,.052,3.26,.012,7)
for y in (-81.21,-78.28):
    for x in (19.17,23.2):cylinder(x,y,.44,.039,.77,9)
    box(21.18,y,1.2,4.12,.071,.083,9)
for j in range(4):
    box(26,-76.92,.55+j*.75,4.6,.92,.08,5)
    for k in range(5):
        cx=24.24+.87*k
        cylinder(cx,-76.92,.61+j*.75,.31,.51,[12,13,4,17,18][(j+k)%5])
for x in (23.8,28.2):box(x,-76.92,1.72,.11,.93,3.08,9)
for y in (-83.25,-76.02):
    box(24.81,y,2.21,13.43,.17,4.11,14)
    box(15.68,y,2.21,1.98,.17,4.11,14)
    box(17.39,y,3.38,1.43,.17,1.69,7)
for y in (-86,-72):
    box(14.9,y,2.11,.16,4.56,3.9,14)
box(14.9,-77.8,2.11,.16,4.7,3.9,14)
for y in (-86,-72.2):
    table(23,y-1.38)
    for k in range(36):
        a=math.tau*k/36
        box(23+1.19*math.cos(a),y,1.67+1.19*math.sin(a),.5,1.27,.5,7)
group='Upper | surgery suites'
for x,y,w,d in wings:
    if y==-41.05:
        box(x+w/2,y+1.98,4.31,w,3.96,.2,7)
        box(x+w/2,-15.12,4.31,w,30.24,.2,7)
        box(x+5.05,-33.665,4.31,10.1,6.85,.2,7)
        box(21.56,-33.665,4.31,11.7,6.85,.2,7)
    else:box(x+w/2,y+d/2,4.31,w,d,.2,7)
group='Stairs | two flights and landing'
for s in [0,1]:
    for j in range(12):
        y=-30.46-.414*(j if s==0 else 11-j)
        z=.16+(j+12*s+.5)*4.25/24
        box(11.28+2.76*s,y,z,2.29,.424,.18,1)
        for k in [-1,1]:
            box(11.28+2.76*s+k*1.08,y,z+.54,.043,.046,1.06,9)
            box(11.28+2.76*s+k*1.08,y,z+1.08,.075,.475,.068,2,-.403 if s==0 else .403)
box(12.66,-36.13,2.22,5.1,1.82,.15,1)
group='Upper | meeting room and suites'
for i in range(11):
    x=6 if i%2==0 else 21
    y=-3.47-6.65*(i//2)
    box(x,y,4.43,11.63,6.6,.04,12)
    box(x,y-3.28,6.42,11.63,.14,4,7)
    edge=x+(5.81 if x==6 else -5.81)
    for k in range(4):box(edge,y-2.96+1.46*k,6.42,.11,.09,4,9)
    for height in (4.56,5.36,7.45,8.22):box(edge,y-1, height,.11,4.61,.075,9)
    box(edge,y-1,4.85,.11,4.61,.8,12)
    table(x,y,4.31)
    counter(x,y+2.45,4.31,5.2)
    monitor(x,y+2.36,5.41)
    for dx in (-1,1):
        cylinder(x+dx,y,7.2,.41,.18,11)
        cylinder(x+dx,y,7.38,.041,1.12,9)
for i in range(10):
    box(-5+i*2.12,15,5.3,2.12,2.1,.16,1)
    for s in [-1,1]:chair(-5+i*2.12,15+1.68*s,4.28)
group='Upper | ground floor lighting and soffits'
for x,y,w,d in wings:
    for i in range(int(w/3)):
        for j in range(int(d/2.4)):
            xx=x+1.6+i*3
            yy=y+1.2+2.4*j
            if 9<xx<16 and -38<yy<-29:continue
            box(xx,yy,4.135,1.24,.65,.07,11)
            box(xx,yy,4.175,2.96,.027,.025,9)
            box(xx-1.48,yy,4.175,.027,2.4,.025,9)
group='Roof | copper hips and screened plant'
for x,y,w,d in wings:
    ceiling(x,y,w,d,8.49)
    roof(x-.54,y-.54,w+1.08,d+1.08,8.69,min(w,d)*.22,1.48,True)
for x,y,w,d in [(2.13,0,14.72,8.13),(2.13,-46.33,18.38,5.28),(.16,-69.09,19.73,5.08),(-54.28,-74.17,27.16,6.1)]:
    ceiling(x,y,w,d,4.24)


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
