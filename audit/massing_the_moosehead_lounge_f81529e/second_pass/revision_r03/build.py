import bpy, math, os
from mathutils import Vector
ID='massing_the_moosehead_lounge_f81529e'
root=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../../..'))
out=os.path.join(root,'modular','buildings',ID+'.blend')
audit=os.path.dirname(__file__)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='Building_'+ID
s.unit_settings.system='METRIC'; s['building_id']=ID;s['interior_evidence']='S13 assessor unit mix; partitions and furnishings estimated from adjacent S14/S15 comparables';s['exterior_evidence']='S01/S02 orthophoto and lidar; obscured elevations estimated'
c=bpy.data.collections.new('Asset_'+ID);s.collection.children.link(c)
def mat(n,color):
 m=bpy.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*color,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;return m
siding=mat('Blue gray painted clapboard',(.24,.31,.34)); trim=mat('Cream painted trim',(.84,.81,.72)); roof=mat('Weathered reddish brown shingles',(.25,.16,.12)); foundation=mat('Foundation',(.35,.34,.31)); glass=mat('Dark window glass',(.075,.12,.14)); wood=mat('Honey oak',(.42,.23,.105)); wall=mat('Interior plaster',(.78,.73,.64)); carpet=mat('Warm taupe carpet',(.43,.37,.32)); white=mat('Porcelain',(.85,.84,.8)); dark=mat('Dark upholstery',(.18,.22,.23)); fabric=mat('Bed linen',(.65,.66,.61)); metal=mat('Dark metal',(.08,.08,.075))
def obj(n,verts,faces,m):
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(n,mesh);c.objects.link(o);o.data.materials.append(m);return o
def box(n,x,y,z,dx,dy,dz,m):
 v=[(x+a*dx/2,y+b*dy/2,z+d*dz/2) for a,b,d in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 return obj(n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def gable(n,x0,x1,y0,y1,eave,peak,axis='y'):
 if axis=='y':
  mid=(x0+x1)/2; v=[(x0,y0,eave),(x1,y0,eave),(mid,y0,peak),(x0,y1,eave),(x1,y1,eave),(mid,y1,peak)]
 else:
  mid=(y0+y1)/2; v=[(x0,y0,eave),(x0,y1,eave),(x0,mid,peak),(x1,y0,eave),(x1,y1,eave),(x1,mid,peak)]
 
 if n != 'main': obj(n+' gables',v,[(0,1,2),(3,5,4)],siding)
 else: obj(n+' north gable',v,[(3,5,4)],siding)
 obj(n+' roof',v,[(0,3,5,2),(2,5,4,1)],roof)
def facade(n,axis,coord,start,end,z0,z1,opens):
 # opening tuples center,width,bottom,top; create real voids
 cuts=sorted(set([start,end]+[max(start,min(end,v)) for center,w,b,t in opens for v in (center-w/2,center+w/2)]))
 for a,b in zip(cuts,cuts[1:]):
  mid=(a+b)/2; gaps=[(lo,hi) for cen,w,lo,hi in opens if abs(mid-cen)<w/2-1e-5]
  lo=z0
  for bot,top in sorted(gaps):
   if bot>lo: segment(n,axis,coord,a,b,lo,bot,siding)
   lo=max(lo,top)
  if lo<z1: segment(n,axis,coord,a,b,lo,z1,siding)
 for i,(cen,w,bot,top) in enumerate(opens):
  dep=.13
  if axis=='x':
   box(n+' glazing',coord,cen,(bot+top)/2,dep,w,top-bot,wood if bot < 0.9 else glass)
   for y in (cen-w/2,cen+w/2):box(n+' jamb',coord,y,(bot+top)/2,.19,.09,top-bot+.15,trim)
   for z in (bot,top,(bot+top)/2):box(n+' rail',coord,cen,z,.19,w+.18,.08,trim)
  else:
   box(n+' glazing',cen,coord,(bot+top)/2,w,dep,top-bot,wood if bot < 0.9 else glass)
   for x in (cen-w/2,cen+w/2):box(n+' jamb',x,coord,(bot+top)/2,.09,.19,top-bot+.15,trim)
   for z in (bot,top,(bot+top)/2):box(n+' rail',cen,coord,z,w+.18,.19,.08,trim)
def segment(n,axis,coord,a,b,z0,z1,m):
 if axis=='x': box(n,coord,(a+b)/2,(z0+z1)/2,.16,b-a,z1-z0,m)
 else: box(n,(a+b)/2,coord,(z0+z1)/2,b-a,.16,z1-z0,m)
# Main house: footprint approximates independently mapped OSM rectangle; estimated facade openings.
x0,x1=294.95,308.95;y0,y1=147.88,156.42
box('main foundation',302,152.15,.40,14,8.54,.8,foundation)
facade('west porch facade','x',x0,y0,y1,.8,4.45,[(148.8,.9,.8,2.85),(151.5,.9,.8,2.85),(154.1,1.55,1.35,2.85)])
facade('north facade','y',y1,x0,x1,.8,4.45,[(297.8,1.1,1.35,2.85),(305.8,1.1,1.35,2.85)])
facade('south facade','y',y0,x0,x1,.8,4.45,[(297.8,1.1,1.35,2.85),(305.8,1.1,1.35,2.85)])
facade('east main facade','x',x1,y0,y1,.8,4.45,[(155.5,.9,.8,2.85)])
gable('main',294.7,309.2,147.65,156.65,4.45,8.07)
# South gable is segmented around actual upper openings; roof profile clips each strip.
# Opening positions are estimated because this elevation is obscured.
for left,right in [(294.7,299.16),(299.16,300.04),(300.04,303.86),(303.86,304.74),(304.74,309.2)]:
 def top(x): return 4.45+(8.07-4.45)*(1-abs(x-301.95)/7.25)
 mid=(left+right)/2; opening=299.16 < mid < 300.04 or 303.86 < mid < 304.74
 if opening:
  obj('south gable below opening',[(left,147.88,4.45),(right,147.88,4.45),(right,147.88,4.8),(left,147.88,4.8)],[(0,1,2,3)],siding)
  obj('south gable above opening',[(left,147.88,6.05),(right,147.88,6.05),(right,147.88,top(right)),(left,147.88,top(left))],[(0,1,2,3)],siding)
 else:
  pts=[(left,147.88,4.45),(right,147.88,4.45),(right,147.88,top(right))]
  if left<301.95<right: pts.append((301.95,147.88,8.07))
  pts.append((left,147.88,top(left)))
  obj('south gable wall',pts,[tuple(range(len(pts)))],siding)
for x in (299.6,304.3):
 box('south upper glazing',x,147.88,5.425,.88,.045,1.25,glass)
 for xx in (x-.48,x+.48):box('south upper jamb',xx,147.76,5.425,.09,.10,1.35,trim)
 for z in (4.8,5.42,6.05):box('south upper rail',x,147.76,z,1.05,.1,.08,trim)
# East wing
a,b=308.95,321.65;d,e=146.08,153.05
box('wing slab',315.3,149.565,.075,12.7,6.97,.15,foundation)
facade('wing west end','x',a,d,147.88,.15,2.6,[])
facade('wing south','y',d,a,b,.15,2.6,[(312,1.05,.95,2.15),(318,1.05,.95,2.15)])
facade('wing east','x',b,d,e,.15,2.6,[(149.4,.9,.15,2.2),(151.5,1.0,.95,2.15)])
facade('wing north','y',e,a,b,.15,2.6,[(313,1.0,.95,2.15),(318.7,1.0,.95,2.15)])
gable('east wing',308.8,321.9,145.85,153.3,2.6,3.29,'x')
# porch and stairs
box('porch deck',293.85,152.15,.7,2.2,8.8,.18,wood)
for y in (148.0,150.9,153.6,156.3): box('porch column',292.85,y,1.9,.19,.19,2.4,trim)
obj('porch shed roof',[(292.5,147.5,3.05),(295.1,147.5,4.1),(295.1,156.8,4.1),(292.5,156.8,3.05)],[(0,1,2,3)],roof)
for i in range(5):box('porch step',291.5+i*.28,151.5,.07+i*.135,.35,1.8,.14,wood)
box('east landing',309.55,155.5,.72,1.2,1.35,.16,wood)
for i in range(5):box('east landing step',310.25+i*.25,155.5,.62-i*.13,.3,1.0,.13,wood)
box('chimney',304.4,152.1,7.5,.55,.55,2,foundation)
# Cross gable/dormer volumes from roof evidence; fenestration estimated.
for side,xface,xback,peak in [('west',295.25,301.95,7.87),('east',308.65,301.95,7.23)]:
 ylo,yhi=150.35,154.15; ym=(ylo+yhi)/2; base=5.1; eave=6.42
 facade(side+' dormer face','x',xface,ylo,yhi,base,eave,[(ym,1.35,5.28,6.34)])
 obj(side+' dormer triangle',[(xface,ylo,eave),(xface,yhi,eave),(xface,ym,peak)],[(0,1,2)],siding)
 obj(side+' dormer roof',[(xface,ylo-.12,eave),(xback,ylo-.12,eave),(xback,ym,peak),(xface,ym,peak),(xface,yhi+.12,eave),(xback,yhi+.12,eave)],[(0,1,2,3),(3,2,5,4)],roof)
 for yy in (ylo,yhi):
  box(side+' dormer side', (xface+xback)/2,yy,(base+eave)/2,abs(xface-xback),.12,eave-base,siding)
 for yy in (ylo,yhi): box(side+' dormer corner',xface,yy,5.8,.14,.12,1.45,trim)
# North cellar bulkhead based on lidar, with sloped paired covers.
obj('north cellar bulkhead',[(302.23,156.4,.05),(304.05,156.4,.05),(304.05,158.79,.05),(302.23,158.79,.05),(302.23,156.4,1.55),(304.05,156.4,1.55),(304.05,158.79,.3),(302.23,158.79,.3)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],foundation)
obj('bulkhead doors',[(302.28,156.42,1.57),(304.00,156.42,1.57),(304.00,158.74,.32),(302.28,158.74,.32)],[(0,1,2,3)],metal)
# Floors; interior partitions are deliberately schematic
box('main floor',302,152.15,.83,13.8,8.35,.08,carpet)
box('upper floor west',297.65,152.15,3.85,5.1,8.35,.12,wood)
box('upper floor east',305.55,152.15,3.85,6.7,8.35,.12,wood)
box('upper floor south',300.75,149.85,3.85,1.1,3.75,.12,wood)
box('upper floor north',300.75,156.22,3.85,1.1,.16,.12,wood)
box('wing floor',315.3,149.56,.18,12.45,6.7,.06,carpet)
# partition segmented for doors
segment('main unit divider','y',151.1,295,308.9,.85,3.6,wall)
for a,b in [(295,299.0),(299.9,304.4),(305.3,308.8)]:segment('main room partition','x',302,a if False else 151.1,151.2,.8,.8,wall) if False else None
# room walls with openings
for aa,bb in [(147.95,149.2),(150.2,151.05),(151.2,153.1),(154.05,156.3)]:segment('main room divider','x',302,aa,bb,.85,3.6,wall)
for aa,bb in [(146.2,148.3),(149.3,151.0),(152.0,152.95)]:segment('wing partition','x',316,aa,bb,.2,2.5,wall)
for aa,bb in [(309.1,312.4),(313.3,315.9)]:segment('wing bedroom divider','y',149.6,aa,bb,.2,2.5,wall)
for aa,bb in [(148,149.4),(150.3,153.5),(154.4,156.3)]:segment('upper bedroom partition','x',302,aa,bb,3.92,6.1,wall)
# modest furniture with open circulation
for x,y,z in [(297.2,154,.88),(297.3,149.3,.88),(318.6,150.2,.23)]:
 box('sofa base',x,y,z+.38,2.1,.82,.48,dark);box('sofa back',x,y+.33,z+.82,2.1,.18,.65,dark)
 box('coffee table',x+1.6,y-.7,z+.4,1.1,.6,.08,wood)
 for dx in (-.43,.43):
  for dy in (-.22,.22):box('table leg',x+1.6+dx,y-.7+dy,z+.2,.05,.05,.4,wood)
for x,y,z in [(305.7,149,.85),(305.7,154.5,.85),(298.1,149.5,3.92),(305.5,149.5,3.92),(298.1,154.5,3.92),(305.5,154.5,3.92),(314.4,147.4,.2),(312,151.5,.2)]:
 box('bed frame',x,y,z+.28,1.45,2.05,.35,wood);box('mattress',x,y,z+.52,1.38,1.95,.18,fabric);box('pillow',x,y+.7,z+.66,.8,.4,.12,white)
# kitchens on three portions
for x,y,z in [(306,155.6,.85),(306,150.4,.85),(320,147.0,.2)]:
 box('kitchen cabinet',x,y,z+.45,2.4,.55,.9,wood);box('countertop',x,y,z+.92,2.5,.63,.08,white);box('upper cabinets',x,y,z+1.85,2.4,.32,.65,wood);box('sink',x,y-.04,z+.97,.65,.4,.03,metal)
# Schematic bath fittings; locations inferred from unit program
for x,y,z in []:
 box('bath tub',x,y,z+.26,1.55,.7,.52,white);box('vanity',x+1.1,y,z+.42,.6,.5,.84,wood);box('basin',x+1.1,y,z+.86,.45,.38,.05,white);box('toilet',x+1.1,y+1,z+.25,.38,.65,.5,white)
# stairs, exposed representative connection between levels
for i in range(14): box('stair tread',300.8,152.2+i*.26,.85+(i+1)*3/14,.9,.27,.1,wood)
# Enclose the lower stair along both sides; entrance at the south end.
for x in (300.12,301.48):
 segment('stair enclosure','x',x,152.0,155.9,.85,3.58,wall)
# Sloping handrails run along the enclosed flight.
for x in (300.22,301.38):
 rail=box('sloping stair handrail',x,153.89,3.15,.07,4.65,.08,wood)
 
 for v in rail.data.vertices: v.co -= Vector((x,153.89,3.15))
 rail.location=(x,153.89,3.15); rail.rotation_euler.x=math.atan2(3.0,3.38)
# Landing bridges the stair head and a continuous guarded opening.
box('upper landing',300.8,156.12,3.85,1.2,.35,.12,wood)
for x in (300.25,301.35):
 for y in (152.15,153.05,153.95,154.85,155.35): box('stair guard post',x,y,3.85,.07,.07,1.05,trim)
 box('upper stair guard rail',x,153.75,4.38,.07,3.3,.08,wood)
 for j in range(13): box('guard baluster',x,152.2+j*.25,4.1,.035,.035,.52,trim)
for i in range(14):
 y=152.2+i*.26; z=.85+(i+1)*3/14
 box('stair solid riser',300.8,y-.13,(.85+z)/2,.88,.035,z-.85,wood)
for x in (300.18,301.42):
 for i in range(7):
  y=152.2+i*.48; z=.85+(i+1)*3/7
  box('stair handrail post',x,y,z+.4,.055,.055,.8,trim)
# Door leaves with frames at the inferred partition openings.
for x,y,z in [(302,149.7,.85),(302,153.55,.85),(316,148.8,.2),(316,151.5,.2),(302,149.85,3.92),(302,153.95,3.92)]:
 box('interior door',x,y,z+1.0,.045,.78,2,trim)
 for yy in (y-.43,y+.43):box('door casing',x,yy,z+1.04,.12,.07,2.08,wood)
 box('door head',x,y,z+2.08,.12,.93,.07,wood)
 box('door knob',x-.07,y+.27,z+1.0,.08,.08,.08,metal)
# Ceiling planes and simple trim finish. Separated for cutaway inspection.
for n,x,y,z,dx,dy in [('main ceiling west',297.5,152.15,3.58,4.8,8.3),('main ceiling east',305.15,152.15,3.58,7.5,8.3),('main ceiling south',300.8,149.9,3.58,1.8,3.8),('main ceiling north',300.8,156.23,3.58,1.8,.14),('wing ceiling',315.3,149.56,2.48,12.45,6.7),('upper ceiling',302,152.15,6.25,6.5,6.8)]: box(n,x,y,z,dx,dy,.08,wall)
# Practical details: storage, dining, appliances, lights and textiles.
for x,y,z in [(299.5,148.8,.85),(299.5,155.4,.85),(318.5,147.3,.2)]:
 box('dining table',x,y,z+.75,1.35,.85,.08,wood)
 for dx in (-.55,.55):
  for dy in (-.32,.32):box('dining table leg',x+dx,y+dy,z+.37,.06,.06,.74,wood)
 for dx in (-.9,.9):
  box('dining chair seat',x+dx,y,z+.46,.42,.43,.08,wood)
  box('dining chair back',x+dx,y+.19,z+.75,.42,.06,.6,wood)
for x,y,z in [(307,155.5,.85),(307,150.3,.85),(320.8,147.1,.2)]:
 box('refrigerator',x,y,z+.95,.7,.7,1.9,white)
 box('refrigerator handle',x-.25,y-.37,z+1.25,.045,.04,.55,metal)
 box('range',x-1.2,y,z+.46,.65,.58,.92,white)
 for dx in (-.18,.18):
  for dy in (-.15,.15):box('range burner',x-1.2+dx,y+dy,z+.94,.19,.19,.025,metal)
for x,y,z in [(299,149,3.92),(305,149,3.92),(299,155,3.92),(305,155,3.92),(311,147,.2),(311,152,.2)]:
 box('bedside cabinet',x+1.1,y,z+.32,.45,.45,.64,wood)
 # Wardrobes omitted: r02 locations intersect beds and roof.
 box('bed cover',x,y-.25,z+.65,1.37,1.2,.06,dark)
for x,y,z in []:
 box('bath mirror',x+1.1,y+.27,z+1.5,.55,.035,.7,glass)
 box('bath tap',x+1.1,y+.14,z+1.0,.07,.08,.25,metal)
for z in [1.05,1.3,1.55,1.8,2.05,2.3,2.55,2.8,3.05,3.3,3.55,3.8,4.05,4.3]:
 # restrained lap lines, broken at openings through the wall segmentation
 for o in list(c.objects):
  if o.name.startswith(('west porch facade','north facade','south facade','east main facade','wing south','wing north','wing east')) and 'glazing' not in o.name and 'jamb' not in o.name and 'rail' not in o.name and o.type=='MESH':
   bb=[o.matrix_world @ Vector(v[:]) for v in o.bound_box]; lo=min(v.z for v in bb); hi=max(v.z for v in bb)
   if lo+.04<z<hi-.04:
    x0b=min(v.x for v in bb);x1b=max(v.x for v in bb);y0b=min(v.y for v in bb);y1b=max(v.y for v in bb)
    if x1b-x0b>y1b-y0b: box('lap siding shadow', (x0b+x1b)/2,(y0b+y1b)/2,z,x1b-x0b,y1b-y0b+.015,.018,siding)
    else: box('lap siding shadow',(x0b+x1b)/2,(y0b+y1b)/2,z,x1b-x0b+.015,y1b-y0b,.018,siding)

# Interior plaster lining follows the inner faces, without hiding exterior window openings.
for axis,coord,start,end,z0,z1,opens in [
 ('x',295.05,147.88,156.42,.85,3.55,[(148.8,.9,.8,2.85),(151.5,.9,.8,2.85),(154.1,1.55,1.35,2.85)]),
 ('y',147.98,294.95,308.95,.85,3.55,[(297.8,1.1,1.35,2.85),(305.8,1.1,1.35,2.85)]),
 ('y',156.32,294.95,308.95,.85,3.55,[(297.8,1.1,1.35,2.85),(305.8,1.1,1.35,2.85)]),
 ('y',146.18,308.95,321.65,.2,2.45,[(312,1.05,.95,2.15),(318,1.05,.95,2.15)]),
 ('y',152.95,308.95,321.65,.2,2.45,[(313,1,.95,2.15),(318.7,1,.95,2.15)])]:
 cuts=sorted(set([start,end]+[v for cen,w,lo,hi in opens for v in (cen-w/2,cen+w/2)]))
 for aa,bb in zip(cuts,cuts[1:]):
  gaps=[(lo,hi) for cen,w,lo,hi in opens if abs((aa+bb)/2-cen)<w/2-1e-5]
  zz=z0
  for bot,top in gaps:
   if bot>zz: segment('plaster lining',axis,coord,aa,bb,zz,bot,wall)
   zz=max(zz,top)
  if zz<z1: segment('plaster lining',axis,coord,aa,bb,zz,z1,wall)
# Inferred enclosed bathroom in the wing: door in the east partition; tile and fittings.
for aa,bb in [(309.1,309.7),(310.6,312.1)]: segment('wing bathroom north wall','y',148.5,aa,bb,.2,2.45,wall)
segment('wing bathroom east wall','x',312.1,146.2,148.5,.2,2.45,wall)
box('bath tile floor',310.6,147.34,.22,2.85,2.18,.04,white)
box('bath tub',309.65,147.3,.48,.75,1.75,.5,white)
box('bath vanity',311.4,146.6,.64,.8,.55,.84,wood)
box('bath basin',311.4,146.6,1.08,.55,.4,.05,white)
box('bath mirror',311.4,146.27,1.65,.65,.04,.8,glass)
box('bath toilet',311.45,147.65,.45,.42,.65,.5,white)
# Porch piers, railings and bench are an inferred Craftsman interpretation.
for yy in (148,150.9,153.6,156.3):
 box('porch masonry pier',292.85,yy,.82,.44,.44,1.64,foundation)
 box('porch pier cap',292.85,yy,1.65,.52,.52,.08,trim)
for ya,yb in [(148.15,150.65),(153.8,156.15)]:
 for zz in (.95,1.6): box('porch guard rail',292.85,(ya+yb)/2,zz,.1,yb-ya,.09,trim)
 for i in range(int((yb-ya)/.16)):
  box('porch baluster',292.85,ya+i*.16,1.27,.045,.045,.62,trim)
box('porch bench seat',293.5,149.25,1.15,.55,1.55,.08,wood)
box('porch bench back',293.75,149.25,1.5,.08,1.55,.65,wood)
box('chimney cap',304.4,152.1,8.52,.7,.7,.1,trim)
box('chimney flue',304.4,152.1,8.63,.25,.25,.16,metal)

# roof and upper floors are separate objects for reviewer cutaways
s['scope_note']='Floor plan, window patterns and furnishings are inferred; no direct interior photographs. Basement excluded.'
asset_root=bpy.data.objects.new('AssetRoot',None);c.objects.link(asset_root)
for o in c.objects:
 if o != asset_root: o.parent=asset_root
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out)
