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
for name,h in zip(['Brick','Limestone','Graphite','Glass','Old gold','Oak','Turf','Porcelain','Metal roof','Concrete','Upholstery','Lighting','Onyx','Walnut'],
                  '994d38 e0d3b9 222930 4f8295 d5ad60 ac6639 39765c f5efe1 c2cbd0 999995 364051 fff5d2 28272a 634022'.split()):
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
if soft:
    # Field side, 2026 softball record book p.82. Two horizontal light bands.
    for lo,hi in [(0,9),(13.8,18.94),(20.32,26.3),(31.1,length)]:
        box((lo+hi)/2,0,2.325,hi-lo,.27,4.65,0)
    for x in (11.4,28.7):
        box(x,0,1.149,4.8,.27,2.298,0)
        box(x,0,3.894,4.8,.27,1.512,0)
        box(x,0,2.718,4.8,.131,.84,3)
        for j in range(5):box(x-2.4+j*1.2,0,2.718,.069,.24,.84,1)
        for z in (2.298,3.138):box(x,0,z,5.02,.36,.086,1)
    box(19.63,0,1.39,1.38,.228,2.78,2)
    box(19.63,0,3.715,1.38,.27,1.87,0)
    box(20.11,-.15,1.19,.06,.11,.42,9)
    for a,b in [(0,18.94),(20.32,length)]:box((a+b)/2,0,.247,b-a,.31,.49,9)
    box(length/2,0,4.51,length,.36,.26,1)
else:
    # CDFL field elevation. The clubhouse has two personnel doors,
    # two high window groups and a stone course below the eaves.
    openings=[(7.98,11.54,2.14,3.09),(14.47,15.94,.16,3.18),
              (25.68,27.19,.16,3.18),(30.19,33.91,2.14,3.09)]
    last=0
    for a,b,lo,hi in openings:
        x=(a+b)/2
        box((last+a)/2,0,2.325,a-last,.27,4.65,0)
        box(x,0,lo/2,b-a,.27,lo,0)
        box(x,0,(hi+4.65)/2,b-a,.27,4.65-hi,0)
        box(x,0,(lo+hi)/2,b-a,.135,hi-lo,3 if lo>1 else 2)
        for u in (a,b):box(u,0,(lo+hi)/2,.09,.32,hi-lo,1)
        for z in (lo,hi):box(x,0,z,b-a+.21,.37,.097,1)
        if lo>1:
            for u in (x-.61,x+.61):box(u,0,2.61,.08,.24,.96,1)
        else:
            box(b-.24,-.107,1.23,.054,.089,.51,9)
            box(x,-.21,3.59,.36,.23,.16,2)
            box(x,-.21,3.495,.29,.17,.04,11)
        last=b
    box((length+last)/2,0,2.325,length-last,.27,4.65,0)
    box(length/2,0,4.44,length,.37,.21,1)
    for x in (9,11.2,12.3,17.91,19.6):
        box(x,5.26,6.21,.21,.21,.56,9)
        box(x,5.26,6.52,.31,.31,.072,2)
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
    if s<0:
        # Grouped practice openings face the playing field.
        bay_count=4 if soft else 5
        pitch=width/bay_count
        for j in range(bay_count):
            x=start+(j+.5)*pitch
            for t in (-1,1):box(x+t*(pitch-.54)/2,y,3.2,.54,.32,6.4,0)
            box(x,y,5.37,pitch-1.08,.32,2.06,0)
            box(x,y,2.17,pitch-1.08,.093,4.34,2 if soft else 8)
            for k in range(10):box(x,y,.3+.413*k,pitch-1.08,.15,.048,2)
            for k in (-1,0,1):box(x+k*(pitch-1.08)/4,y,2.17,.051,.14,4.33,2)
            box(x,y,4.38,pitch-.84,.42,.19,1)
        continue
    box(start+width/2,y,2.25,width,.28,4.5,0)
    box(start+width/2,y,5.19,width,.12,1.38,3)
    box(start+width/2,y,6.14,width,.36,.52,1)
    for j in range(9):
        x=start+.22+(width-.44)*j/8
        box(x,y,3.18,.45,.67,6.36,0)
        box(x,y,4.51,.55,.74,.19,1)
    box(start+width/2,y,4.42,width,.5,.18,1)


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
group='Locker details | labels and gear'
for side in (-1,1):
    y=depth/2+side*4.75
    for j in range(14 if soft else 16):
        x=1.06+j*(10.95/(13 if soft else 15))
        sign(str(1+j+(0 if side<0 else (14 if soft else 16))).zfill(2),x,y-side*.41,2.27,.14,-side)
        box(x,y-side*.37,2.27,.51,.066,.185,2)
        if j%4:
            box(x,y,1.62,.39,.23,.66,7 if j%2 else 2)
            box(x,y,1.85,.57,.25,.23,7 if j%2 else 2)
            box(x,y-side*.13,1.57,.33,.04,.044,4)
        box(x,y,.91,.52,.33,.21,10)
        box(x,y-.01,.99,.39,.34,.03,4)
group='Meeting room | lounge | treatment'
for i in range(4):
    for j in range(4):
        x,y=(14.1 if soft else 17.09)+i*1.32,1.8+j*1.26
        box(x,y,.58,.89,.83,.71,10)
        box(x,y+.39,1.05,.89,.12,.65,10)
box(16.35 if soft else 19.34,.25,2.1,3.68,.12,1.95,2)
box(16.35 if soft else 19.34,.33,2.1,3.47,.03,1.72,3)
for x in (21,25):
    box(x,10,.56,3.5,1,.75,10)
    box(x,10.5,1.08,3.5,.26,.8,10)
for x in [30.5,33.5]:
    for y in (3,9):
        box(x,y,1,.95,2.3,.2,10)
        box(x,y,.55,.65,1.8,.74,9)
for x in range(14,36,4):
    for y in [3,9]: box(x,y,4.39,2,.35,.09,11)


# Clubhouse-specific interiors. The Alexander Field locker-room photos
# establish the wood ceiling, team display and dark central seating.
group='Locker room | casework and hanging rails'
for side in (-1,1):
    y=depth/2+side*4.75
    count=14 if soft else 16
    box(6.54,y+side*.428,1.53,11.94,.13,2.8,5)
    box(6.54,y,2.64,11.94,.94,.32,5)
    for j in range(count):
        x=1.06+j*10.95/(count-1)
        box(x,y,1.982,.684,.046,.046,9)
        for k in range(3):
            box(x,y-side*.349,.321+.14*k,.615,.036,.021,2)
        if j%4:
            box(x,y,2.18,.293,.29,.21,2)
            box(x,y-side*.13,2.112,.254,.22,.035,2)
        if j%2:
            box(x,y-side*.196,1.88,.03,.034,.19,9)
            box(x,y-side*.197,1.791,.44,.034,.026,9)
if not soft:
    group='Baseball | vaulted wood lining and striped carpet'
    for s in (-1,1):
        box(6.56,depth/2+s*4.72,3.62,12.6,3.97,.131,5,-s*.42)
        box(6.56,depth/2+s*4.75,3.64,12.6,.17,1.88,5)
        for j in range(4):
            box(2.74+j*2.5,depth/2+s*4.648,3.46,2.38,.059,.81,3)
    box(6.56,depth/2,4.417,12.64,5.77,.126,5)
    for y in (4.12,8.78):
        box(6.55,y,4.329,12.54,.186,.087,2)
        for x in (2,5,8,11):box(x,y,4.28,1.15,.112,.024,11)
    for j in range(65):
        y=.58+.182*j
        for k in range(3):
            box(2.14+k*4.1+(j%4)*.17,y,.197,2.7,.011,.005,4 if j%5==0 else 9)
    group='Baseball | media partition and spectator chairs'
    box(6.42,6.4,2.32,.43,3.25,4.24,2)
    for j in range(12):box(6.657,6.4,1.46+.23*j,.056,2.9,.089,4)
    box(6.715,6.4,2.04,.11,2.38,1.38,2)
    box(6.779,6.4,2.04,.021,2.22,1.23,3)
    box(7.04,6.4,.638,.72,3.17,.773,7)
    for j in range(4):box(7.41,5.25+j*.774,.637,.038,.736,.671,2)
    for y in (5.38,6.42,7.46):
        box(9.95,y,.631,1.17,1.026,.534,2)
        box(10.449,y,1.088,.267,1.026,.814,2)
    for y in (4.82,8.02):box(9.95,y,.757,1.16,.18,.777,2)
    for y in (4.46,8.59):
        box(3.64,y,.58,.98,1.03,.48,2)
        box(3.23,y,1.022,.23,1.03,.781,2)
        for s in (-1,1):box(3.64,y+s*.47,.793,.97,.144,.52,2)
else:
    group='Softball | separate team benches and equipment wall'
    for j in range(6):
        y=3.73+j*1.04
        box(.47,y,1.13,.5,.97,1.94,5)
        for k in range(4):
            box(.739,y,.48+k*.422,.062,.903,.39,2)
            box(.78,y,.35+k*.422,.064,.64,.021,4)
group='Team | meeting room, treatment storage and lounge'
for x in (13,23,29):
    box(x,6.2,3.59,.19,2.41,1.86,1)
    for y in (4.96,7.44):box(x,y,1.42,.193,.113,2.55,5)
for x in (30.5,33.5):
    for y in (1.16,11.52):
        box(x,y,.614,2.35,.63,.91,9)
        box(x,y,1.1,2.44,.71,.082,7)
        for j in range(3):
            yy=y+(.331 if y<4 else -.331)
            box(x-.77+j*.77,yy,.639,.736,.049,.79,5)
            box(x-.77+j*.77,yy+(.04 if y<4 else -.04),.92,.231,.05,.038,2)
for x in (21,25):
    box(x,8.52,.371,2.51,.75,.11,5)
    for t in (-1,1):box(x+t,8.52,.252,.092,.61,.18,2)
for x in ((14.1,15.42,16.74,18.06) if soft else (17.09,18.41,19.73,21.05)):
    for j in range(4):
        y=1.8+j*1.26
        box(x,y,.193,.59,.66,.066,2)
group='Practice | ceiling mesh, lane framing and batter mats'
for y in (1,5.75,10.5,15.25):
    box(start+width/2,y,4.72,width-1.87,.089,.1,2)
    for j in range(7):
        box(start+1+j*(width-2)/6,y,5.56,.049,.049,1.69,9)
for j in range(74):box(start+width/2,1+j*.194,4.731,width-2,.014,.014,2)
for j in range(int((width-2)/.19)):box(start+1+j*.19,8.125,4.734,.014,14.25,.014,2)
for y in (3.375,8.125,12.875):
    for x in (start+3,start+width-3):
        box(x,y,.168,3.04,3.64,.016,6)
        for s in (-1,1):
            box(x,y+s*1.54,.188,1.84,.067,.02,7)
            for t in (-1,1):box(x+t*.91,y+s*1.12,.188,.06,.889,.024,7)
for j in range(5):
    x=start+2+j*(width-4)/4
    box(x,8.15,6.24,.15,15.92,.24,9)
    for y in (3.375,8.125,12.875):box(x,y,6.104,.085,.074,.153,9)
group='Practice | white liner and overhead cage rails'
for j in range(7):
    x=start+1+j*(width-2)/6
    box(x,8.15,6.31,.12,16.03,.174,7)
    for y in (1,5.75,10.5,15.25):
        box(x,y,4.73,.137,.141,.14,9)
for y in (.27,d-.27):
    box(start+width/2,y,6.05,width-.4,.105,.54,7)
for j in range(4 if soft else 5):
    x=start+(j+.5)*width/(4 if soft else 5)
    for t in (-1,1):
        box(x+t*(width/(4 if soft else 5)-.54)/2,.19,2.81,.49,.045,5.43,7)
box(start+width/2,.19,5.068,width-.44,.05,1.424,7)
box(start+width-.229,8.15,3.21,.045,15.96,6.14,7)
group='Clubhouse | interior ceiling and trim'
box(24.49,depth/2,4.568,22.85,depth-.36,.12,7)
for j in range(36):box(13.53+j*.62,depth/2,4.495,.019,depth-.43,.03,9)
for j in range(19):box(24.49,.58+j*.64,4.495,22.81,.023,.03,9)
for x in range(14,36,4):
    for y in (3,9):box(x,y,4.466,.64,.17,.135,9)
if not soft:
    group='Baseball | two-sided team display and cabinet trim'
    for side in (-1,1):
        for j in range(3):
            box(6.42+side*.386,5.52+j*.879,2.09,.043,.78,.386,10)
        for j in range(9):
            box(6.42+side*.424,5.74+j*.166,1.978,.016,.132,.054,4)
    box(6.169,6.4,2.061,.11,2.54,1.56,5)
    box(6.102,6.4,2.061,.033,2.36,1.39,10)
    for j in range(4):
        box(6.063,5.57+j*.549,2.139,.053,.404,.889,4)
        box(6.031,5.57+j*.549,2.15,.021,.312,.78,7)
    box(6.29,6.4,4.232,.72,3.241,.21,5)
    for j in range(3):
        x=7.13
        y=5.6+j*.81
        box(x,y,1.052,.228,.31,.06,2)
        box(x,y,1.19,.059,.064,.241,4)
        box(x,y,1.37,.104,.213,.139,4)
group='Team | partition heads and passage lighting'
for x in (13,23,29):
    for a,b in ((0,5),(7.4,depth)):
        box(x,(a+b)/2,4.268,.14,b-a,.536,1)
for x in (15.3,25.4,31.68):
    box(x,6.21,4.446,1.81,.36,.133,9)
    box(x,6.21,4.373,1.67,.291,.024,11)
box((start+length)/2,link+span/2,3.662,start-length,span,.061,7)
for x in (length+.55,start-.55):
    box(x,link+span/2,3.596,.19,1.42,.083,11)


if soft:
    # CDFL Bittinger team room. Light perimeter soffit around a dark
    # slatted center, separate media wall and three inward-facing seats.
    group='Softball | acoustic ceiling and downlights'
    box(6.53,6.4,4.44,12.56,12.44,.14,2)
    for j in range(115):
        box(6.51,1.28+j*.089,4.34,10.6,.058,.093,13)
    for side in (-1,1):
        box(6.52,6.4+side*5.62,4.246,12.58,1.24,.23,7)
        box(6.52+side*5.76,6.4,4.246,1.03,10.02,.23,7)
        for k in range(6):
            x=1.74+k*1.87
            for y in (6.4+side*5.51,6.4+side*3.4):
                z=4.09 if abs(y-6.4)>4 else 4.24
                for j in range(12):
                    a=j*math.tau/12
                    box(x+.091*math.cos(a),y+.091*math.sin(a),z,.061,.061,.041,11)
                box(x,y,z,.148,.148,.047,11)
    box(6.5,6.4,4.11,3.52,3.05,.32,7)
    box(6.5,6.4,3.933,2.15,1.83,.048,2)
    for x,y,w,h in [(6.06,6.4,.32,1.49),(6.52,6.97,1.14,.33),(6.52,6.33,1.14,.27),(6.96,6.64,.26,.65)]:
        box(x,y,3.881,w,h,.079,4)
    group='Softball | timber media partition and seating'
    box(8,6.4,1.86,.29,3.16,3.34,5)
    for j in range(19):
        box(8.15,6.4,.29+j*.171,.021,3.16,.008,13)
    box(7.808,6.4,2.071,.114,2.43,1.44,2)
    box(7.74,6.4,2.071,.042,2.28,1.31,10)
    box(7.49,6.4,.659,.73,3.13,.94,5)
    box(7.49,6.4,1.14,.77,3.17,.063,7)
    for label,z,size in [('PURDUE',2.73,.446),('SOFTBALL',2.28,.218)]:
        sign(label,8.183,6.4,z,size)
        ob=bpy.context.object
        ob.data.transform(Matrix.Rotation(math.pi/2,4,'Z') @ Matrix.Rotation(math.pi/2,4,'X'))
        ob.rotation_euler=(0,0,0)
        bpy.context.view_layer.update()
    for j in range(40):
        for x in (3.29,9.57):
            box(x,2.33+j*.208,.197,4.51-.57*(j%3),.011,.005,4 if j%4==0 else 9)
    for x,y,t in [(3.16,6.4,0),(5.48,3.97,1),(5.48,8.83,-1)]:
        def seat(u,v,z,w,d,h):
            if t:box(x-t*v,y+t*u,z,d,w,h,2)
            else:box(x+u,y+v,z,w,d,h,2)
        seat(0,0,.453,.96,2.19,.505)
        seat(-.414,0,.894,.19,2.16,.705)
        for s in (-1,1):
            seat(.019,s*.536,.748,.815,1.033,.151)
            seat(-.28,s*.536,1.025,.208,1.028,.482)
            seat(.009,s*1.077,.709,1.04,.149,.626)
    for y in (3.95,8.83):
        box(10.78,y,.525,1.02,1.11,.684,2)
        box(11.19,y,1.05,.216,1.13,.599,2)
        for s in (-1,1):box(10.78,y+s*.509,.805,1.02,.14,.536,2)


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
