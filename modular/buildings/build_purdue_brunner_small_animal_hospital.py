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


group='Exterior | brick wings'
wings=[(-15.23,8.13,34.52,12.8),(-.4,-41.05,27.81,41.05),(-2.84,-64.01,26.4,17.68),(-27.12,-89.52,58.93,20.43)]
for x,y,w,d in wings: perimeter([(x,y),(x+w,y),(x+w,y+d),(x,y+d)],8.64,2)
for x,y,w,d in [(2.13,0,14.72,8.13),(2.13,-46.33,18.38,5.28),(.16,-69.09,19.73,5.08),(-54.28,-74.17,27.16,6.10)]:
    height=4.28 if x<0 else 8.23
    perimeter([(x,y),(x+w,y),(x+w,y+d),(x,y+d)],height,1,True)
    if height>5:
        group='Upper | glazed crossing'
        box(x+w/2,y+d/2,4.32,w,d,.17,1)
        group='Roof | link'
        box(x+w/2,y+d/2,8.23,w,d,.17,9)
        group='Exterior | brick wings'
group='Entrance | west and emergency'
small_entrance(facade_frame((-8.62,8.13),(1,0)),13.22)
wall((-2.01,8.13),(2.13,8.13),0,.3,8.64,0)
wall((16.85,8.13),(19.29,8.13),0,.3,8.64,0)
parking_elevation()
small_entrance(facade_frame((-2.84,-55.17),(0,-1)),17.68)
group='Garden entry | waiting'
for y in (-59,-52):
    for j in range(4):
        chair(1.2+j*1.03,y,0,13)
for x in (1,4.6):
    cylinder(x,-55,.16,.23,.52,2)
    cylinder(x,-55,.68,.54,.074,1)
group='Reception | client seating and feline lounge'
lobby(-6,15.6)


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
        x=7.9+j*1.97
        box(x,y,1.34,1.88,2.1,2.32,9)
        box(x,y-1.08,1.36,1.76,.11,2.15,2)
        for k in range(13):box(x-.78+k*.13,y-1.16,1.36,.046,.06,2.1,9)
        box(x,y-1.22,.64,.98,.26,.23,3)
for x in [-23,-18,-13,-8,-3,2,7,12]:
    for y in [-73.7,-84]:
        table(x,y)
        counter(x,y+2.1,0,3.22)
        monitor(x,y+2,1.1)
group='Rehabilitation | pool and exercise storage'
box(21.2,-79.74,.185,5.41,3.82,.063,1)
box(21.2,-79.74,.219,4.98,3.4,.032,17)
for k in range(7):
    box(19.08+k*.69,-79.74,.24,.052,3.26,.012,7)
for y in (-81.21,-78.28):
    for x in (19.17,23.2):cylinder(x,y,.215,.039,.99,9)
    box(21.18,y,1.2,4.12,.071,.083,9)
for j in range(4):
    box(26,-76.92,.55+j*.75,4.6,.92,.08,5)
    for k in range(5):
        cx=24.24+.87*k
        globe(cx,-76.92,.91+j*.75,.31,[12,13,4,17,18][(j+k)%5])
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
    box(x,y,4.43,11.63 if i<10 else 7.2,6.6,.04,12)
    box(x,y-3.28,6.42,11.63 if i<10 else 7.2,.14,4,7)
    edge=x+((5.81 if i<10 else 3.6) if x==6 else -5.81)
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


group='Feline waiting | suite off reception'
section_floor(4.28,9.1,12.1,10.9)
for x in [4.1,8.3,12.5,16.7]:
    box(x,17.8,2.14,.15,5.52,3.94,14)
    box(x,17.8,.75,.2,5.52,1.16,7)
for x in (6.2,10.4,14.6):
    box(x-.77,15.12,2.1,2.65,.18,3.9,14)
    box(x-.77,15.12,.77,2.66,.21,1.22,7)
    box(x-.77,15.12,1.41,2.66,.25,.048,2)
    box(x+1.32,15.12,3.34,1.52,.2,1.47,14)
    box(x+.61,15.12,1.38,.097,.22,2.41,9)
    box(x+1.31,15.12,2.57,1.54,.24,.087,9)
    table(x,17.58)
    counter(x,19.76,0,3.34)
    monitor(x,19.62,1.1)
    chair(x-1.32,17.24,0,10)
    chair(x-1.49,14.22,0,10)
    chair(x-.67,14.22,0,10)
    cylinder(x-1.03,13.23,.17,.083,.47,2)
    cylinder(x-1.03,13.23,.63,.4,.041,1)
    box(x-1,14.99,2.11,1.12,.055,.79,5)
    box(x-1,14.954,2.11,1.01,.04,.69,14)
    for j in range(6):
        box(x-1.41+j*.163,14.924,2.02,.164,.035,.17+.09*math.cos(j*2),[12,16,17,13][j%4])
group='Rehabilitation | treadmill, storage and exercise balls'
section_floor(15.25,-83.06,16.1,6.86)
box(21.13,-82.29,.31,3.55,1.26,.28,18)
for s in (-1,1):
    box(21.13,-82.29+s*.54,.52,3.49,.083,.18,2)
    box(21.13,-82.29+s*.54,1.33,3.55,.073,.08,2)
    for a in (-1,1):box(21.13+a*1.69,-82.29+s*.54,.89,.091,.091,.94,9)
for j in range(18):box(19.58+j*.18,-82.29,.465,.16,.93,.027,2)
monitor(22.72,-82.25,1.12)
for i in range(6):
    x=18.7+i*.63
    box(x,-76.18,1.92,.18,.091,.13,9)
    for s in (-1,1):
        rail((x,-76.2,1.87),(x+s*.16,-76.27,1.52),.024,2)
        rail((x+s*.16,-76.27,1.52),(x,-76.28,1.05),.049,[4,17,12,13][i%4])
group='Treatment | mobile carts and task lights'
for x in (-23,-13,-3,7):
    for y in (-73.7,-84):
        cart(x+1.14,y)
        lights(x,y,4.13)
        for s in (-1,1):
            rail((x-.38,y+s*.57,.39),(x+.36,y-s*.57,1.01),.046,9)
group='Ward | brushed-steel doors'
for i in range(8):
    x=7.9+i*1.97
    for y in [-61,-48.1]:
        for z in [.51,1.62,2.34]:box(x,y-1.186,z,1.77,.076,.052,9)
        box(x+.67,y-1.224,1.37,.106,.099,.24,9)
        box(x-.47,y-1.21,1.02,.43,.065,.24,17 if i%2 else 13)
group='Upper | suspended panels'
tile_grid(4.23,9.24,12.2,10.8,3.86)
tile_grid(-13.6,8.74,16,11.31,4.1)
tile_grid(9.04,-29.93,8.7,29.7,4.025)
tile_grid(15.12,-83.11,16.11,6.94,4.06)
group='Roof | upper suite lighting'
tile_grid(11.79,-29.8,3.4,29.5,8.33)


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


group='Upper | support rooms'
for x in (5.5,15.7):
    for j in range(4):
        y=-50.43-j*3.19
        lift_table(x,y,4.31)
        cart(x+1.27,y+.18,4.31)
    lights(x,-54,8.25)
for side in (-1,1):
    x=1.25 if side<0 else 21.15
    for j in range(6):
        y=-48.28-2.52*j
        box(x,y,5.91,1.31,2.38,3.01,9)
        for k in range(7):box(x-side*.74,y,4.73+k*.36,.25,2.38,.041,7)
for x in (-23,-11,1,13,25):
    for y in (-86,-72):
        box(x,y,5.98,6.1,1.24,3.09,9)
        s=1 if y<-80 else -1
        for dx in (-1.5,1.5):
            box(x+dx,y+s*.66,6,2.89,.11,1.69,2)
            box(x+dx,y+s*.74,5.92,2.43,.09,1.23,16)
            box(x+dx+.75,y+s*.794,6.52,.29,.035,.14,17)
    section_floor(x-4.94,-83,9.8,8,4.422)
    lift_table(x,-79,4.31)
    cart(x+2,-81,4.31)
    cart(x-2,-76,4.31)
for x in (-17,-5,7,19):
    for y in (-84.3,-74.5):box(x,y,6.4,.126,8.19,4.04,7)
for x in (-4,1,6,11):
    for y in (12,18):
        box(x,y,7.9,3.87,.15,.116,11)
        for s in [-1,1]:cylinder(x+s*1.74,y,7.92,.016,.46,9)
box(-10.05,15,6.39,.17,10.07,3.92,14)
box(-9.93,15,6.27,.12,2.14,1.22,2)
for x in [2.73,8.15,14.99,20.51]:
    for j in range(5):
        y=-4.35-j*6.65
        cart(17.1 if x==14.99 and j==4 else x,y,4.31)
group='Roof | support room panels'
tile_grid(-25.83,-88.88,56.4,18.84,8.32)
tile_grid(-1.96,-63.69,24.66,16.88,8.29)
tile_grid(-9.71,9.12,27.07,11.34,8.29)
group='Exam | overhead cupboards and fixtures'
for j in range(8):
    y=-2.85-j*4.44
    for x in (2.7,24.25):
        for dx in (-.8,.8):cabinet(x+dx,y+1.72,.22,1.46)
        cart(x+1.15,y-.57)
        box(x,y-2.12,1.42,1.34,.041,.71,14)
        for k in range(3):box(x-.35+k*.37,y-2.09,1.46,.28,.023,.46,7)


# Purdue tour 18, garden walk. Keep the paving within the west court.
group='Garden | basket weave paving, benches and lanterns'
for c,h in [('leaf','54713e'),('new growth','839652'),('bark','52382c'),('blue flooring','618ab1')]:
    m=materials[7].copy()
    m.name=ID+' | '+c
    rgb=tuple((v/255)**2.2 for v in bytes.fromhex(h))+(1,)
    m.diffuse_color=rgb
    next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=rgb
    materials.append(m)
box(-12.3,-55.17,.05,18.86,2.54,.1,9)
for j in range(65):
    for k in range(10):
        for m in range(2):
            q=(j+k)%2
            box(-21.53+j*.25+q*(m-.5)*.125,-56.29+k*.25+(1-q)*(m-.5)*.125,.108,
                .244-q*.125,.119+q*.125,.016,(0,15,15,5,15)[(j+3*k+m)%5])
for s in (-1,1):
    y=-55.17+2.47*s
    box(-13.2,y,.043,16.97,2.4,.084,21)
    for x in (-8,-15.5):
        box(x,y,.11,2.56,2.36,.056,9)
        for a in (-.79,.79):
            cylinder(x+a,y,.136,.064,.44,2)
            cylinder(x+a,y,.136,.136,.043,2)
            rail((x+a,y-.29*s,.56),(x+a,y+.29*s,.56),.035,2)
            rail((x+a,y+.26*s,.56),(x+a,y+.39*s,1.1),.035,2)
        for j in range(16):
            v=y+s*(-.26+j*.068 if j<8 else .27+.016*(j-8))
            z=.59 if j<8 else .63+.065*(j-8)
            box(x,v,z,2.09,.046,.046,2)
    for j in range(12):
        x=-20.88+j*1.38
        if min(abs(x+8),abs(x+15.5))<1.45:continue
        for k in range(6):
            globe(x,y,.34+k*.172,.34-.04*k,19 if k%3 else 20)
        for t in (-1,1):globe(x+.21,y+t*.71,.26,.2,20)
    for x in (-6,-13,-18.6):
        v=y-.81*s
        cylinder(x,v,.08,.16,.19,2)
        cylinder(x,v,.26,.071,2.86,2)
        cylinder(x,v,3.12,.194,.45,11,8)
        for j in range(8):
            a=j*math.pi/4
            cylinder(x+.195*math.cos(a),v+.195*math.sin(a),3.1,.012,.5,2,8)
        for k in range(4):cylinder(x,v,3.56+.048*k,.25-.058*k,.05,2)
        cylinder(x,v,3.06,.23,.067,2)
# The therapy room has a continuous blue floor, flush pool edge, deck drains
# and a freestanding treadmill with glazed sides (tour stop 9).
group='Rehabilitation | blue deck and inset drains'
for x,y,w,d in [(16.8,-79.74,3.4,6.9),(27.53,-79.74,7.65,6.9),
                (21.1,-77.1,5.22,1.73),(21.1,-82.36,5.22,1.45)]:
    box(x,y,.192,w,d,.025,22)
for x in (18.23,24.13):
    box(x,-79.74,.215,.34,3.73,.026,9)
    for j in range(64):box(x,-81.51+j*.056,.232,.27,.025,.009,2)
for s in (-1,1):
    box(21.13,-82.29+s*.52,.936,3.36,.036,.72,3)
    for x in (19.43,22.83):
        for z in (.65,1.18):box(x,-82.29+s*.57,z,.14,.053,.08,9)
for j in range(4):
    x=24.14+j*.92
    box(x,-83.13,1.39,.43,.17,.63,8)
    for s in (-1,1):box(x+s*.14,-83.03,1.39,.047,.038,.66,2)
    for z in (1.21,1.56):box(x,-83.02,z,.43,.04,.046,2)
group='Upper | boardroom supports and presentation wall'
for j in range(10):
    x=-5+j*2.12
    for s in (-1,1):
        box(x,15+s*.67,4.82,.088,.088,.86,2)
        box(x,15+s*.67,4.44,.86,.132,.09,2)
    box(x,15,5.387,.43,.24,.02,2)
    for s in (-1,1):
        box(x,15+.64*s,5.393,.32,.24,.025,7)
        box(x+.24,15+.64*s,5.395,.023,.219,.021,4)
box(-7.7,15,6.27,.13,8.26,3.86,3)
box(-7.59,15,6.52,.121,3.31,1.84,2)
box(-7.51,15,6.52,.046,3.19,1.72,18)
for j in range(4):
    x=-3.65+j*5.16
    for s in (-1,1):
        box(x,15+s*1.09,7.78,3.9,.071,.072,11)
        box(x+s*1.91,15,7.78,.071,2.16,.072,11)
        cylinder(x+s*1.91,15,7.811,.019,.46,9)
# Facing pairs of rolling chairs with gold cushions, as at tour stop 17.
for j in range(10):
    x=-5+j*2.12
    for side in (-1,1):
        y=15+side*1.68
        cylinder(x,y,4.51,.053,.411,2)
        box(x,y,4.93,.64,.63,.129,4)
        box(x,y+side*.29,5.29,.64,.095,.71,2)
        for k in range(5):
            a=k*math.tau/5
            u,v=x+.342*math.cos(a),y+.342*math.sin(a)
            rail((x,y,4.59),(u,v,4.51),.029,2)
            rail((u,v-.036,4.471),(u,v+.036,4.471),.061,2)
        for t in (-1,1):
            cylinder(x+t*.33,y,4.92,.022,.224,2)
            box(x+t*.33,y,5.15,.059,.38,.058,2)
group='Rehabilitation | control console'
box(22.72,-82.29,.82,.112,.12,.688,9)
box(22.72,-82.29,1.13,.48,.36,.079,2)
group='Stairs | upper landing and open edges'
for x,y,w,d in [(10.045,-33.665,.055,6.93),(15.78,-33.665,.055,6.93),
                (12.92,-37.135,5.8,.055),(11.43,-30.184,2.77,.055),
                (15.48,-30.184,.61,.055)]:
    for z in (4.53,4.96,5.49):
        box(x,y,z,w,d,.067,2 if z>5 else 9)
    n=math.ceil(max(w,d)/.142)
    for j in range(n+1):
        u=j/n-.5
        box(x+u*w if w>d else x,y+u*d if d>w else y,4.953,.026,.026,1.086,9)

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
