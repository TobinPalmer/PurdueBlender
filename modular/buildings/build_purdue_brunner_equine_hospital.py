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


group='Perimeter | brick and stone'
perimeter(outline,5.64,1)
wall((-27.05,-90.15),(32.41,-90.15),.16,.14,5.5,7)
wall((32.41,-90.15),(32.47,-69.17),.16,.14,5.5,7)
group='Reception | lounge and arrival'
entrance(46,-143.82,6.38)
lobby(45,-134.21)
for x in (40,42.4,44.8):
    chair(x,-140,0,5)
group='Medicine ward | stalls and high doors'
def stalls(x,y,widths,s):
    for j,w in enumerate(widths):
        box(x,y+w/2,.2,4.35,w,.08,5)
        box(x,y,1.94,4.41,.14,3.56,7)
        box(x+s*2.18,y+w/2,1.94,.16,w-.06,3.56,12)
        box(x+s*2.29,y+w/2,2.49,.09,w-.42,1.67,2)
        for k in range(1,int(w/.15)-2):
            box(x+s*2.37,y+.21+.15*k,2.49,.05,.047,1.64,9)
        box(x+s*2.39,y+w-.33,1.33,.06,.1,.32,4)
        box(x+s*2.26,y+w/2,3.78,.28,w,.12,9)
        y+=w
stalls(70.72,-135.9,[4]*6+[5,5,5],1)
stalls(91.89,-135.9,[4]*6+[6,6],-1)
for x in (75.63,86.93):
    box(x,-117.88,2.42,.22,36,4.54,7)
    for i in range(8):
        y=-133+i*4.48
        box(x,y,2.16,.32,2.57,4,12)
        box(x,y,2.48,.35,1.85,1.47,3)
        box(x,y,4.26,.4,3.18,.16,9)
group='Treatment | steel frames and work counters'
for x in [-22.4,-15]:
    for j in range(9):
        y=-155.4+6.1*j
        for a in (-.78,.78):
            for b in (-1.32,1.32):
                cylinder(x+a,y+b,.16,.082,2.45,9)
            for z in (1.08,1.64,2.5):box(x+a,y,z,.13,2.74,.14,9)
        box(x,y,.198,2.47,3.56,.076,5)
for x in [3.8,12.3,20.8,29.3,38,47]:
    counter(x,-92.25,0,5.4)
    monitor(x,-92.29,1.1)
    table(x,-96)
for x in (41,50):
    for j in range(4):
        y=-125+j*6.3
        table(x,y)
        box(x,y-2.87,2.33,7.05,.15,4.46,7)
        counter(x,y+2.06,0,4)
        monitor(x,y+2,1.11)
group='Imaging | gantry enclosure'
for x in [44,50.6]:
    box(x,-103.58,2.57,.17,10.14,4.84,7)
box(47.3,-99.51,2.57,6.77,.14,4.84,7)
box(47.3,-104,4.98,6.69,9.07,.14,7)
for y in (-101,-104,-107):
    box(47.3,y,4.85,1.36,.65,.08,11)
for j in range(40):
    a=j*math.tau/40
    box(47.3+1.38*math.cos(a),-102.32,1.87+1.38*math.sin(a),.48,1.42,.48,7)
box(47.3,-105.1,.34,2.21,4.88,.34,18)
box(47.3,-105.1,1.06,.43,3.06,1.46,9)
box(47.3,-105.1,1.79,.95,4.79,.17,7)
group='Breezeway | overhead track and fixtures'
for i in range(8):
    y=-133+i*4.48
    for x in (76.1,86.39):
        box(x,y+1.3,2.14,.12,.43,.56,2)
        box(x,y+1.3,2.14,.16,.35,.42,7)
        for j in range(3):box(x,y+1.3,2.06+j*.09,.18,.29,.018,9)
for y in range(-132,-103,4):
    for x in (76.04,86.54):
        for j in range(12):
            box(x,y-.76+j*.138,2.51,.078,.035,1.29,9)
        box(x,y,1.37,.16,1.64,.092,9)
for y in (-94,-101):
    box(15,y,4.79,61,.27,.36,2)
    for j in range(14):
        box(-13+4.32*j,y,5.17,.14,.21,.72,9)
        box(-13+4.32*j,y+1.2,4.98,1.63,.7,.14,11)
for y in range(-133,-100,4):
    box(81,y,5.2,9,.22,.29,9)
    box(81,y,4.91,1.48,.68,.11,11)
group='Breezeway | exposed trusses'
for y in range(-134,-100,5):
    for x in (76.15,86.45):
        box(x,y,3.23,.29,.29,.31,4)
        for j in range(3):box(x,y+.12*j,3.54,.34,.052,.22,5)
    for x in (78,84):
        cylinder(x,y,4.22,.29,.16,11)
        cylinder(x,y,4.38,.033,.94,9)
for x in [77.34,84.77]:
    box(x,-117,5.09,.21,36,.23,2)
group='Roof | hip ends and lower links'
prism(outline,5.62,.16,7)
ceiling(37.64,-143.5,16.45,15,4.19)
for x,y,w,d in [(-27,-160.36,16.68,55.88),(37.77,-128.43,16.35,38),(69,-136.27,25,45)]:
    for j in range(int(d/3)):
        box(x+w/2,y+1.52+j*3,5.35,w,.15,.23,9)
        for i in range(int(w/5)):
            box(x+2.5+5*i,y+1.52+j*3,5.16,1.42,.69,.11,11)
for x,y,w,d in [(-27.12,-160.48,17.06,49.7),(37.45,-143.82,17.06,37.86),(76.7,-137.42,17.82,47.27)]:
    roof(x-.39,y-.39,w+.78,d+.78,5.89,w*.45,2.78)
    box(x+w/2,y+d/2,8.99,2.26,d-w+.2,.71,0)
    box(x+w/2,y+d/2,9.39,2.64,d-w+.48,.16,8)
for x in (1.1,12.6,23):
    box(x,-98.72,6.56,7.86,4.28,1.63,9)
    for j in range(3):cylinder(x-2.6+j*2.6,-98.72,7.37,.98,.13,2)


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
