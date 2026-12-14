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
        if asset['GIS_FID']==691 and not glass:
            if a[0]==b[0] and a[0] in (-.4,-2.84):continue
            if a[1]==b[1]==8.13:continue
        if asset['GIS_FID']==689:
            if a==outline[23]:continue
            if a==outline[22]:b=(54.51,-137.32)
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
                if portal is not None and (not level or (levels==2 and abs(cx-10)<2.2)):
                    wall(u,v,z+3.27,.26,h/levels-3.27,0)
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
    if asset['GIS_FID']==691:
        sign('SMALL ANIMAL HOSPITAL',x,y+2.73,2.57,.365)
        sign('PURDUE VETERINARY HOSPITALS',x,y+2.73,2.13,.198)
        for ob in list(asset.objects)[-2:]:
            if ob.name.startswith(('SMALL','PURDUE')):ob.data.materials[0]=materials[2]
    else:
        box(x,y+2.8,2.23,6.43,.22,1.89,7)
        sign('RECEPTION',x,y+2.64,2.63,.24)
    for dx in (-3.59,-1.2,1.2,3.59):
        box(x+dx,y-.67,.68,.08,.21,1,9)
    for j in range(8):
        for k in range(12):
            box(x-4.3+k*.78,y-3.26+j*.79,3.785,.767,.776,.025,7)
        if j%2:box(x-3.1+j*.86,y,3.759,.28,.28,.037,11)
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


def facade_frame(origin,axis):
    """Panel coordinates run along the elevation. Positive depth faces indoors."""
    ux,uy=axis
    def piece(u,v,z,w,d,h,c):
        box(origin[0]+ux*u-uy*v,origin[1]+uy*u+ux*v,z,w if ux else d,d if ux else w,h,c)
    return piece

def glazing(P,u,w,lo,hi,count,rows,door=False):
    P(u,0,(hi+lo)/2,w,.082,hi-lo,3)
    for k in range(count+1):
        P(u+w*(k/count-.5),-.066,(hi+lo)/2,.067,.123,hi-lo,2)
    for z in (lo,*rows,hi):P(u,-.07,z,w,.13,.071,2)
    if door:
        for k in (-1,1):
            x=u+k*.58
            for dx in [-.55,.55]:P(x+dx,-.14,1.38,.066,.09,2.42,9)
            for z in [.29,1.13,2.52]:P(x,-.14,z,1.13,.09,.112,9)
            P(u+k*.16,-.27,1.26,.034,.06,.53,1)
            for z in (1.04,1.49):P(u+k*.16,-.204,z,.037,.15,.037,1)
def masonry(P,u,w,z,h,c=0):
    P(u,.04,z+h/2,w,.38,h,c)
    P(u,.245,z+h/2,w,.04,h,7)
    if c==0:
        # Fine bed joints and offset headers on the exposed face.
        for j in range(int(h/.091)):
            P(u,-.154,z+.048+j*.091,w,.012,.007,15)
        for j in range(1,int(w/.48)):
            P(u-w/2+j*.48,-.153,z+h/2,.008,.009,h,15)
def narrow(P,u,z):
    glazing(P,u,.96,z+1.03,z+3.29,2,[z+2.89])
    masonry(P,u,.96,z,.79)
    masonry(P,u,.96,z+.79,.24,1)
    masonry(P,u,.96,z+3.29,1.03)
    P(u,-.15,z+3.35,1.05,.18,.083,1)
def small_entrance(P,w):
    for j in range(2):
        z=j*4.32
        for s in (-1,1):
            if j==1:
                for a in (3.85,6.24):narrow(P,s*a,z)
                for a,b in [(2.5,3.37),(4.33,5.76),(6.72,w/2)]:
                    masonry(P,s*(a+b)/2,b-a,z,4.32)
            else:
                narrow(P,s*6.24,z)
                for a,b in [(2.5,5.76),(6.72,w/2)]:
                    masonry(P,s*(a+b)/2,b-a,z,4.32)
            P(s*2.6,-.27,z+2.16,.26,.42,4.32,0)
            P(s*(w/2-.48),-.22,z+2.16,.68,.34,4.32,0)
    glazing(P,0,5,.16,3.21,6,[2.49],True)
    glazing(P,0,5,5.04,7.86,6,[6.98])
    masonry(P,0,5,3.21,1.83,1)
    masonry(P,0,5,7.86,.78,1)
    P(0,-.16,8.15,w,.17,.66,1)
    P(0,-.7,3.29,5.58,1.62,.16,2)
    P(0,-.74,3.36,5.65,1.73,.065,8)
    for a in range(-2,3):P(a,-.66,3.18,.07,1.49,.135,9)
    P(0,-.59,8.53,w+.83,1.88,.22,2)
    for j in range(9):P((j-4)*(w-.52)/8,-.53,8.34,.093,1.49,.2,9)
    for s in (-1,1):P(s*(w/2-.94),-.39,4.23,.132,.13,8.46,2)
def parking_elevation():
    # Six storefront groups below the grouped upper-level windows.
    P=facade_frame((-.4,-20.525),(0,-1))
    for j in range(6):
        a=(j-2.5)*6.3
        glazing(P,a,4.94,.45,3.08,5,[1.13,2.55])
        masonry(P,a,4.94,.0,.45,1)
        masonry(P,a,4.94,3.08,1.24,1)
        for s in (-1,1):masonry(P,a+2.81*s,.68,0,4.32,1)
    for s in (-1,1):masonry(P,19.7125*s,1.625,0,4.32)
    cursor=-20.525
    for a in [-18.9,-17.48,-16.06,-13.1,-9.8,-6.5,-3.25,0,3.25,6.5,9.8,13.1,16.06,17.48,18.9]:
        masonry(P,(cursor+a-.48)/2,a-.48-cursor,4.32,4.32)
        narrow(P,a,4.32)
        cursor=a+.48
    masonry(P,(cursor+20.525)/2,20.525-cursor,4.32,4.32)
    P(0,-.37,8.56,41.25,1.21,.19,2)
    for a in [-20,-12,-4,4,12,20]:P(a,-.21,4.22,.12,.15,8.42,2)
def equine_entry():
    P=facade_frame((54.51,-143.82),(1,0))
    Q=facade_frame((54.51,-143.82),(0,1))
    masonry(P,-11.79,10.54,0,5.64)
    glazing(P,-3.26,6.52,.15,3.52,7,[.93,1.71,2.51])
    glazing(P,-5.13,2.47,.15,2.65,2,[],True)
    masonry(P,-3.26,6.52,3.52,2.12)
    glazing(Q,3.25,6.5,.15,3.52,7,[.93,1.71,2.51])
    masonry(Q,3.25,6.5,3.52,2.12)
    P(-8.53,-.25,5.45,17.55,1.22,.21,2)
    Q(3.15,-.24,5.45,7.12,1.22,.21,2)
    P(-11.6,-.26,2.78,.12,.12,5.56,2)
    Q(6.56,-.23,2.78,.12,.12,5.56,2)
    sign('ENTRANCE  E',49.43,-144.04,3.91,.239)
    sign('DAVID AND BONNIE BRUNNER',45.59,-144.04,2.64,.228)
    sign('EQUINE HOSPITAL',46.08,-144.04,2.29,.236)
    for z in (.56,.64,.72,.8):P(-2.15,-.86,z,1.93,.056,.049,2)
    for v in (-.93,-1.06,-1.19):P(-2.15,v,.48,1.93,.088,.055,2)
    for x in (-2.94,-1.36):
        P(x,-1.04,.25,.076,.5,.44,2)
        P(x,-1.02,.72,.06,.44,.06,2)
    for x in (-6.14,-4.12):P(x,-1.68,.52,.13,.13,1.04,2)


def rail(a,b,r,c,n=10):
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    p=axis.orthogonal().normalized()*r
    q=axis.cross(p)
    pts=[v+p*math.cos(i*math.tau/n)+q*math.sin(i*math.tau/n) for v in (a,b) for i in range(n)]
    solid(pts,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],c)
def globe(x,y,z,r,c):
    pts=[]
    for j in range(11):
        a=math.pi*(j+.03)/10.06
        for k in range(16):
            b=math.tau*k/16
            pts.append((x+r*math.cos(b)*math.sin(a),y+r*math.sin(b)*math.sin(a),z-r*math.cos(a)))
    solid(pts,[(16*j+k,16*j+(k+1)%16,16*(j+1)+(k+1)%16,16*(j+1)+k) for j in range(10) for k in range(16)],c)
def cart(x,y,z=0):
    for dx in [-.33,.33]:
        for dy in [-.22,.22]:
            rail((x+dx,y+dy-.038,z+.248),(x+dx,y+dy+.038,z+.248),.085,2)
            cylinder(x+dx,y+dy,z+.28,.022,.88,9)
    for k in range(3):
        box(x,y,z+.38+k*.367,.73,.53,.044,9)
        box(x,y+.26,z+.455+k*.367,.74,.03,.11,9)
    box(x,y,z+1.22,.47,.37,.18,7)
    monitor(x,y,z+1.29)
def section_floor(x,y,w,d,z=.166):
    for j in range(int(d/.31)):
        box(x+w/2,y+.155+j*.31,z,w,.304,.01,16 if j%4 else 9)
def tile_grid(x,y,w,d,z):
    box(x+w/2,y+d/2,z,w,d,.07,7)
    for j in range(int(w/.62)):box(x+j*.62,y+d/2,z-.04,.015,d,.017,9)
    for j in range(int(d/.62)):box(x+w/2,y+j*.62,z-.04,w,.015,.017,9)
    for i in range(int(w/2.48)):
        for j in range(int(d/2.48)):
            x1=x+.93+i*2.48
            y1=y+1.24+j*2.48
            box(x1,y1,z-.07,.615,1.225,.053,11)
            if j%2==0:
                box(x1+.62,y1+.31,z-.063,.57,.57,.041,9)
                for k in range(4):
                    box(x1+.62,y1+.31,z-.088-k*.008,.47-k*.1,.47-k*.1,.013,7)
def lights(x,y,z):
    for s in (-1,1):
        rail((x,y,z),(x+s*.92,y,z-.55),.048,9)
        cylinder(x+s*.92,y,z-.91,.05,.41,9)
        cylinder(x+s*.92,y,z-1.04,.42,.142,7)
        cylinder(x+s*.92,y,z-1.055,.37,.02,9)
        for k in range(8):
            a=k*math.pi/4
            cylinder(x+s*.92+.24*math.cos(a),y+.24*math.sin(a),z-1.07,.071,.025,11)


group='Perimeter | brick and stone'
perimeter(outline,5.64,1)
wall((-27.05,-90.15),(32.41,-90.15),.16,.14,5.5,7)
wall((32.41,-90.15),(32.47,-69.17),.16,.14,5.5,7)
group='Reception | lounge and arrival'
equine_entry()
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
for x in (86.93,):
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
# Continuous scanner housing with a true circular bore (tour stop 31).
for r0,r1,d,c in [( .78,1.56,.66,7),(.76,.81,.686,16)]:
    pts=[]
    for i in range(72):
        a=i*math.tau/72
        for r,v in ((r0,-d),(r1,-d),(r1,d),(r0,d)):
            pts.append((47.3+r*math.cos(a),-102.32+v,2.06+r*math.sin(a)))
    solid(pts,[(4*i+j,4*((i+1)%72)+j,4*((i+1)%72)+(j+1)%4,4*i+(j+1)%4)
               for i in range(72) for j in range(4)],c)
box(47.3,-104.7,.37,2.58,5.74,.42,2)
box(47.3,-104.7,.67,2.37,5.37,.32,9)
for j in range(9):
    box(47.3,-105.3,.868+j*.093,.71+.09*(j%2),2.05+.08*(j%2),.093,7 if j%2 else 16)
for k in range(36):
    box(47.3,-107.27+k*.117,.84,2.32,.036,.023,16)
for s in (-1,1):
    x=47.3+s*1.06
    for j in range(15):
        a=math.pi*j/14
        box(x,-106.25+.27*math.cos(a),1.22+.27*math.sin(a),.139,.074,.073,2)
    for y in (-106.52,-105.98):
        for j in range(6):box(x,y,.864+j*.061,.14,.081,.055,2)
box(47.3,-105.1,1.74,.95,4.79,.109,7)
box(47.3,-105.1,1.824,.89,4.73,.064,16)
group='Breezeway | overhead track and fixtures'
for i in range(8):
    y=-133+i*4.48
    for x in (86.39,):
        box(x,y+1.3,2.14,.12,.43,.56,2)
        box(x,y+1.3,2.14,.16,.35,.42,7)
        for j in range(3):box(x,y+1.3,2.06+j*.09,.18,.29,.018,9)
for y in range(-132,-103,4):
    for x in (86.54,):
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
    for x in (86.45,):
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
    for k in range(6):
        for s in (-1,1):
            box(x+w/2+s*1.17,y+d/2,8.76+k*.104,.19,d-w+.18,.046,2)
            box(x+w/2,y+d/2+s*((d-w)/2+.12),8.76+k*.104,2.33,.18,.046,2)
    box(x+w/2,y+d/2,9.39,2.64,d-w+.48,.16,8)
for x in (1.1,12.6,23):
    box(x,-98.72,6.56,7.86,4.28,1.63,9)
    for j in range(3):cylinder(x-2.6+j*2.6,-98.72,7.37,.98,.13,2)


group='Breezeway | tracks, light shades and wall protection'
for x in (76.25,85.78):
    for z,r,c in [(4.44,.14,9),(4.83,.11,2),(4.99,.039,8)]:
        rail((x,-135,z),(x,-100,z),r,c)
for j in range(7):
    y=-131+j*4.4
    for x in (78,84):
        cylinder(x,y,4.15,.36,.055,11)
        for k in range(5):cylinder(x,y,4.19+.048*k,.36-.056*k,.051,9)
        cylinder(x,y,4.4,.023,.77,9)
    for s in (-1,1):
        x=81.28+5.1*s
        box(x,y,.38,.13,4.37,.41,9)
        if j%2==0:
            for k in range(4):
                rail((x-s*.24,y,3.34),(x-s*.15,y,3.34),.34-.051*k,8 if k%2==0 else 2)
            rail((x-s*.25,y+.14,3.27),(x-s*.25,y+.14,2.31),.029,2)
for y in (-127,-112):
    box(81.19,y,4.26,8.61,.16,.19,2)
    box(81.19,y,4.35,.71,.57,.45,4)
    for s in (-1,1):cylinder(81.19+s*.22,y,3.48,.024,.69,2)
    box(81.19,y,3.51,.59,.18,.12,4)
group='Imaging | casework and enclosed scanner'
for s in (-1,1):
    box(47.3+1.63*s,-102.31,1.26,.66,1.52,2.21,7)
    box(47.3+1.63*s,-102.31,.23,.72,1.69,.18,9)
    box(47.3+1.41*s,-103.12,1.7,.31,.097,.48,3)
    for k in range(4):box(47.3+1.41*s,-103.174,1.57+.076*k,.18,.017,.022,11)
cart(45.17,-104.3)
group='Treatment | rail assemblies'
for j in range(9):
    y=-155.4+6.1*j
    for x in [-22.4,-15]:
        for s in (-1,1):
            for t in (-1,1):
                cylinder(x+s*.78,y+t*1.32,.18,.161,.081,9)
                cylinder(x+s*.78,y+t*1.32,1.41,.103,.81,2)
            box(x+s*.78,y,1.42,.146,1.51,.18,18)
        rail((x-.78,y+1.32,1.12),(x+.78,y+1.32,1.12),.076,9)
        if j%3==0:cart(x+1.66,y+1.35)
group='Roof | acoustic tile and lighting'
tile_grid(37.72,-143.46,16.15,15.1,4.08)
tile_grid(44.26,-108.24,6.18,8.56,4.81)
group='Reception | inset wall panel and framed artwork'
section_floor(37.82,-143.21,15.9,13.37)
box(37.74,-137,2.07,.13,3.74,2.37,5)
box(37.83,-137,2.07,.086,3.57,2.18,1)
for j in range(8):box(37.89,-138.48+j*.44,2.11,.049,.41,1.46+.33*math.sin(j),[18,16,9,14][j%4])


def cabinet(x,y,z,w):
    box(x,y,z+1.86,w,.55,1.02,9)
    for s in (-1,1):
        box(x+s*w*.25,y-.293,z+1.87,w*.48,.047,.97,16)
        box(x+s*.12,y-.346,z+1.72,.031,.04,.208,2)
def lift_table(x,y,z):
    box(x,y,z+.27,.98,1.97,.09,9)
    box(x,y,z+1.05,1.03,2.12,.12,9)
    box(x,y,z+1.13,.99,2.06,.051,18)
    for dx in [-.39,.39]:
        for s in [-1,1]:
            rail((x+dx,y+s*.76,z+.31),(x+dx,y-s*.76,z+1.02),.05,2)
            rail((x+dx-.046,y+s*.79,z+.224),(x+dx+.046,y+s*.79,z+.224),.092,2)


group='Medicine ward | galvanized sliding fronts'
for i in range(8):
    y=-133+i*4.48
    for x in (86.48,):
        box(x,y,2.57,.17,4.48,4.82,7)
        box(x,y,.34,.23,4.48,.32,16)
        for j in range(20):box(x,y,.48+j*.214,.18,4.47,.009,1)
    for side in (-1,1):
        box(76.21,y+side*1.905,2.44,.2,.67,4.56,7)
        box(76.34,y+side*1.54,2.28,.13,.15,4.26,9)
    box(76.21,y,4.63,.2,3.14,.51,7)
    for k in range(28):box(76.39,y-1.46+k*.108,2.34,.047,.023,4.04,9)
    for k in range(38):box(76.39,y,.35+k*.108,.051,3.01,.023,9)
    for dy in (-1.5,0,1.5):box(76.43,y+dy,2.33,.09,.075,4.15,9)
    for z in (.31,1.56,4.36):box(76.45,y,z,.094,3.1,.096,9)
    box(76.51,y-.23,1.45,.14,.07,.43,2)
    box(76.38,y,4.65,.27,4.48,.13,9)
    if i%2==0:
        for r,t,c in [(.37,.39,8),(.31,.43,2),(.22,.47,8),(.08,.51,9)]:
            rail((76.24,y+1.85,3.51),(76.24+t,y+1.85,3.51),r,c)
        rail((76.59,y+1.53,3.53),(76.59,y+1.53,1.41),.035,4)
    box(86.34,y,3.61,.088,1.17,1.23,1)
    box(86.27,y,3.61,.08,.97,1.04,3)
    if i in [1,5]:
        box(86.31,y,1.65,.14,1.46,2.95,9)
        box(86.19,y+.51,1.37,.12,.076,.24,2)
    box(81.29,y,.169,1.22,.18,.013,16)
    for j in range(11):box(80.78+j*.1,y,.18,.046,.153,.01,18)
group='Breezeway | side bays'
for x in (55.9,60.4,64.9):
    box(x,-90.57,2.44,4.36,.22,4.56,7)
    for s in [-1,1]:
        box(x+s*.96,-90.81,2,1.89,.21,3.56,12)
        box(x+s*.98,-90.94,4.12,1.97,.06,.73,9)
        box(x+s*.24,-90.98,1.56,.039,.064,.57,2)
for y in (-94,-96):
    box(59.4,y,4.47,19,.18,.25,2)
    for k in range(6):
        cylinder(51.4+k*3.16,y,4.12,.29,.088,11)
        cylinder(51.4+k*3.16,y,4.20,.037,1.33,9)
for x in (41,50):
    for j in range(3):
        y=-125+j*6.3
        lights(x,y,4.82)
        for dx in (-1.2,0,1.2):cabinet(x+dx,y+2.24,.23,1.16)
        cart(x+1.61,y)
group='Roof | lower acoustic panels'
tile_grid(38.05,-127.49,15.72,17.83,4.98)
tile_grid(-25.91,-158,15.26,47,5.09)


# Purdue tour stops 29, 33 and 34. The connections are inferred.
group='Operating suite | open transfer bay and scrub walls'
for x in (7.5,18.5):
    box(x,-112,2.33,.14,12,4.34,7)
    box(x,-112,.31,.17,12,.29,16)
for y in (-118,-106):
    for x in (9.53,16.47):
        box(x,y,2.33,4.08,.14,4.34,7)
        box(x,y,.31,4.08,.17,.29,16)
        s=1 if x<13 else -1
        box(x+s*1.19,y+(.14 if y==-106 else -.14),1.77,1.57,.11,3.22,14)
        box(x+s*1.19,y+(.14 if y==-106 else -.14),2.13,.89,.14,.82,3)
        box(x+s*1.79,y+(.14 if y==-106 else -.14),1.49,.056,.21,.46,2)
    box(13,y,3.94,2.94,.15,1.12,7)
    box(13,y+(.14 if y==-106 else -.14),3.42,6.35,.21,.13,9)
box(13,-112,4.49,11,12,.12,7)
for j in range(9):
    for k in range(7):
        x,y=8.4+j*1.15,-116.8+k*1.6
        box(x,y,4.409,1.075,1.51,.05,11 if j in (1,7) or k in (0,6) else 16)
for x in (9.4,16.6):
    box(x,-112,4.31,.28,1.54,.17,2)
    for j,c in enumerate((12,2,4,8,3)):
        y=-112.59+.28*j
        rail((x,y,4.27),(x,y,2.8+j*.068),.017,c)
        cylinder(x,y,2.72+j*.068,.036,.09,9)
    cart(x,-115)
    counter(x,-117.49,0,1.54)
    box(x,-117.8,2.31,1.38,.28,.94,16)
    monitor(x,-117.19,1.1)
group='Surgery | padded articulated table and suspended lamps'
box(13,-112,.42,3.54,1.39,.17,12)
for s in (-1,1):
    for t in (-1,1):
        x,y=13+s*1.58,-112+t*.57
        rail((x,y-.059,.27),(x,y+.059,.27),.107,2)
        rail((x,y-.068,.27),(x,y+.068,.27),.055,9)
    x=13+s*1.35
    cylinder(x,-112,4.12,.12,.29,7)
    rail((x,-112,4.12),(13+s*.38,-112.38,3.95),.061,7)
    rail((13+s*.38,-112.38,3.95),(x,-112.6,3.46),.053,7)
    cylinder(x,-112.6,3.18,.043,.29,7)
    cylinder(x,-112.6,3.04,.43,.16,7)
    cylinder(x,-112.6,3.012,.39,.034,9)
    for k in range(8):
        a=k*math.pi/4
        cylinder(x+.24*math.cos(a),-112.6+.24*math.sin(a),2.99,.082,.027,11)
for j in range(6):
    box(13,-112,.56+j*.103,2.51-.11*(j%2),1.2-.09*(j%2),.092,2)
for j in range(4):
    for k in (-1,0,1):
        x,y=11.62+j*.92,-112+k*.65
        box(x,y,1.18,.909,.64,.1,12)
        box(x,y,1.31,.875,.619,.158,18)
        box(x,y,1.235,.9,.624,.032,9)
group='Transfer aisle | ceiling services and travelling carriage'
for x in (55.6,56,56.4):
    rail((x,-98.74,4.91),(x,-91,4.91),.057,9)
for y in (-94.65,-94.39):
    box(60.8,y,4.24,15.92,.11,.2,2)
    box(59.29,y,4.13,.77,.18,.23,4)
    rail((59.29,y,4.08),(59.29,y,3.22),.02,2)
box(59.29,-94.52,3.19,.16,.45,.095,4)
for x in (53.5,58,62.5,67):
    box(x,-94.52,4.95,.094,.12,1.29,9)
group='Exterior | turnout fence and corral'
# Keep the rails inside the open court between the two wings.
for x in (56.3,66):
    for j in range(9):box(x,-135+j*2.65,.81,.15,.15,1.62,5)
    for z in (.35,.7,1.05,1.4):box(x,-124.4,z,.081,21.3,.145,2)
for j in range(19):
    a,b=j*math.pi/10,(j+1)*math.pi/10
    x,y=61.15+4.15*math.cos(a),-128+4.15*math.sin(a)
    cylinder(x,y,0,.071,1.58,2)
    for z in (.41,.76,1.11,1.46):
        rail((x,y,z),(61.15+4.15*math.cos(b),-128+4.15*math.sin(b),z),.043,2)
cylinder(61.15+4.15*math.cos(b),-128+4.15*math.sin(b),0,.071,1.58,2)
group='Operating suite | instrument storage and display'
for j in range(3):
    y=-113+j*1.22
    box(7.81,y,1.6,.49,1.2,2.87,9)
    box(8.07,y,1.75,.051,1.1,2.36,3)
    for k in range(5):
        box(8.096,y,.61+.561*k,.04,1.12,.043,9)
    box(8.14,y-.42,1.61,.068,.048,.57,2)
box(18.38,-112,2.12,.12,2.04,1.36,2)
box(18.306,-112,2.12,.041,1.94,1.25,3)
for j in range(4):
    box(18.28,-112.69,2.44-j*.18,.02,.37,.053,14)
    box(18.28,-111.78,2.44-j*.18,.02,1.13,.024,12)
for y in (-115,-109):
    for j in range(2):
        box(18.37,y+.96*j,1.73,.11,.95,3.14,14)
        box(18.307,y+.96*j,2.14,.038,.61,.91,3)
        box(18.24,y+.39+.18*j,1.42,.082,.045,.4,2)
# Open fenced approach to the paddock with post bases.
for j in range(4):
    for x in (56.3,66):
        box(x,-135+5.3*j,.12,.26,.26,.24,9)
group='Turnout | sand and turf'
box(61.15,-124.4,.012,10.17,21.8,.024,6)
cylinder(61.15,-128,.024,4.12,.031,1,64)

# Object-space running bond for material preview and final rendering.
m=materials[0]
tree=m.node_tree
nodes=tree.nodes
bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
tex=nodes.new('ShaderNodeTexCoord')
sep=nodes.new('ShaderNodeSeparateXYZ')
tree.links.new(tex.outputs['Object'],sep.inputs[0])
horizontal=nodes.new('ShaderNodeMath')
horizontal.operation='ADD'
for i in range(2):tree.links.new(sep.outputs[i],horizontal.inputs[i])
combine=nodes.new('ShaderNodeCombineXYZ')
tree.links.new(horizontal.outputs[0],combine.inputs[0])
tree.links.new(sep.outputs[2],combine.inputs[1])
brick=nodes.new('ShaderNodeTexBrick')
tree.links.new(combine.outputs[0],brick.inputs['Vector'])
for i,v in [('Scale',1.0),('Mortar Size',.004),('Brick Width',.23),('Row Height',.089),('Color1',(.34,.106,.059,1)),('Color2',(.23,.058,.03,1)),('Mortar',(.48,.37,.29,1))]:
    brick.inputs[i].default_value=v
tree.links.new(brick.outputs['Color'],bs.inputs['Base Color'])
bump=nodes.new('ShaderNodeBump')
bump.invert=True
bump.inputs['Strength'].default_value=.33
bump.inputs['Distance'].default_value=.004
tree.links.new(brick.outputs['Fac'],bump.inputs['Height'])
tree.links.new(bump.outputs[0],bs.inputs['Normal'])
for node,x,y in [(tex,-1150,0),(sep,-960,0),(horizontal,-780,130),(combine,-580,0),(brick,-370,0),(bump,-130,-330),(bs,100,0)]:node.location=(x,y)
next(n for n in nodes if n.type=='OUTPUT_MATERIAL').location=(460,0)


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
