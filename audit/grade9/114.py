# Dauch: surveyed eaves and GIS tangents in a clockwise local frame.
from mathutils import Matrix
import bmesh
origin(0,0,-1.744)
rot=Matrix.Rotation(math.radians(-1.744),4,'Z')
for ob in list(asset.all_objects):
 n=ob.name
 if ob.type=='EMPTY':continue
 if ob.type!='MESH' or not n.startswith(('Fitout','Stem','Branch','Leaves','Shade','Rim','Planter','Porcelain','Rail')) or (n.startswith('Fitout') and n[7] not in '012'):
  remove(ob);continue
 layer=int(n[7]) if n.startswith('Fitout') else None
 stairs=any(t in n for t in ['Treads','Rail','Balusters','Landing'])
 M=ob.matrix_world.copy()
 if layer==2 and stairs or n in ('Rail.004','Rail.005') or any(t in n for t in ['Banner','Alumni inlay','Garden','Bracket','Hedge','Shrub']):
  remove(ob);continue
 bm=bmesh.new();bm.from_mesh(ob.data);bm.transform(M)
 if layer==2 or layer==None:
  if layer==None and min(v.co.z for v in bm.verts)>10.65:bm.free();remove(ob);continue
  if min(v.co.z for v in bm.verts)>7.2 and max(v.co.x for v in bm.verts)>7.54:
   bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,plane_co=(7.54,0,0),plane_no=(1,0,0),clear_outer=True)
 if not bm.verts:bm.free();remove(ob);continue
 for v in bm.verts:
  x,y,z=v.co
  j=layer if layer!=None else max(0,int((z-.48)/3.43))
  dz=z-.55-j*3.43
  if stairs:z=.55+(z-.55)*4.27/3.43
  else:z+=j*.84+(.84 if dz>2.84 else 0)
  if 'Light housing' in n or 'Diffuser' in n:z-=.17
  if y>8 and x>21:y=min(y,14.8-(x-21)*.69)
  v.co=rot@Vector((x,y,z))
 bm.transform(M.inverted());bm.to_mesh(ob.data);bm.free()
level='Shell'
masonry(brick)
pane=mat('Grant Street reflective glass',(.064,.134,.17),.18,.45)
trim=mat('Champagne aluminum',(.48,.42,.34),.32,.5)
terra=mat('Red clay',(.34,.093,.058))
# Old room finish panels sit over a continuous structural deck with stair void.
poly=[(-29.8,-18.8),(-19.9,-18.8),(-19.9,-11.5),(6.9,-11.5),(6.9,-13.3),(11.9,-13.3),(11.9,-18.8),(29.6,-18.8),(29.6,5.8),(28.6,5.8)]
arc=[(18.4+10.2*cos(j*pi/28),5.8+10.2*sin(j*pi/28)) for j in range(15)]
poly+=arc[1:]+[(16.9,16),(16.9,14.6),(12,14.6),(12,15.5),(7.6,15.5),(7.6,16),(-29.8,16)]
def deck(pts,z,h,m):
 N=len(pts);mesh('Dauch slab',[(x,y,t) for t in [z-h,z] for x,y in pts],[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)],m)
deck(poly,.401,.401,stone)
for z in [4.63,8.9]:
 for l,r,b,t in [(-29.8,-28, -11.5,16),(-28,-25,-11.5,3.9),(-28,-25,8.45,16),(-25,7.6,-11.5,16),(-29.8,-19.9,-18.8,-11.5)]:
  block('Deck',l,r,b,t,z-.14,z,cream)
 deck([(7.59,-13.3)]+poly[5:poly.index((12,14.6))+1]+[(7.6,14.6)],z,.14,cream)
block('Tower',-29.8,-19.9,-18.8,-11.49,.39,14.49,brick)
block('Tower coping',-30,-19.7,-19,-11.25,14.49,14.68,stone)
block('West soffit',-30.3,8.54,-12,16.49,13.17,13.48,linen)
block('West roof',-30.24,8.48,-11.95,16.44,13.48,13.68,roof)
deck([(7.59,-13.3)]+poly[5:poly.index((12,14.6))+1]+[(7.6,14.6)],9.5,.34,roof)
def face(p,q,h,N,kind='bay'):
 x,y=p;dx=q[0]-x;dy=q[1]-y;w=math.hypot(dx,dy);ang=math.atan2(dy,dx);c=cos(ang);s=sin(ang)
 def at(u,v,z):return (x+c*u+s*v,y+s*u-c*v,z)
 def bar(u,v,z,b,d,t,m):B('Elevation '+kind,*at(u,v,z),b,d,t,m,ang)
 curtain=kind in ('atrium','pavilion')
 base=9.5 if kind=='pavilion' else 0
 if kind!='pavilion':bar(w/2,-.17,(h+base)/2,w+.04,.34,h-base,pane if curtain else brick)
 bar(w/2,0,h-.12,w+.08,.48,.24,stone)
 if not curtain:bar(w/2,0,.32,w,.41,.61,stone)
 def arch(u,r,z):
  for j in range(24):
   p0=pi*j/24;p1=pi*(j+1)/24
   def pt(t,R,v):return at(u+R*cos(t),v,z+R*sin(t))
   mesh('Radiating arch',[pt(t,R,v) for v in [.04,.19] for R in [r,r+.255] for t in [p0+.001,p1-.001]],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],terra if j%3 else brick)
   rod('Arch reveal',pt(p0,r,.12),pt(p1,r,.12),.05,trim)
  mesh('Fanlight',[at(u+r*cos(pi*j/32),.076,z+r*sin(pi*j/32)) for j in range(33)],[tuple(range(33))],pane)
 for j in range(N):
  t=w/N;u=t*(j+.5);b=t*.65
  if curtain or kind=='ribbon':
   lo=base if curtain else 4.87
   bar(u,.055,(h+lo-.39)/2,t,.09,h-lo-.39,glass if kind=='pavilion' else pane)
   bar(u-t/2,.04,(h+lo-.39)/2,.082,.34,h-lo-.39,trim)
   for k in range(1,round((h-lo)/1.28)):bar(u,.04,lo+k*1.28,t,.19,.058,trim)
   if curtain:continue
   if j%3!=1:continue
   b=t*1.84
  if kind=='curve':
   bar(u,.05,4.36,t*.76,.088,7.4,pane)
   for k in [-1,0,1]:bar(u+t*.38*k,.13,4.36,.072,.16,7.41,trim)
   for z in [4.71,6.44,7.5,8.1]:bar(u,.12,z,t if z==7.5 else t*.79,.18,.093,stone)
   continue
  b=min(b,2.46)
  bar(u,.04,1.8,b,.064,2.32,pane);arch(u,b/2,2.96)
  bar(u,.09,2.96,t,.18,.137,stone)
  for k in [-1,0,1]:bar(u+b*.5*k,.11,1.8,.077,.118,2.34,trim)
  if kind in ('ribbon','plain'):continue
  for z in ([6.56,10.83] if h>12 else [6.56]):
   bar(u,.054,z,b,.085,2.52,pane)
   for k in [-1,0,1]:bar(u+b*.5*k,.12,z-.29,.084,.111,1.96,trim)
   for dz in [-1.27,.67,1.27]:bar(u,.12,z+dz,b+.14,.195,.09,stone)
   for k in range(24):
    def rim(t):return at(u+.263*cos(t),.132,z+.97+.263*sin(t))
    rod('Oculus',rim(k*pi/12),rim((k+1)*pi/12),.026,trim,N=6)
face((29.6,-18.8),(29.6,5.8),9.68,6)
for p,q in zip(arc,arc[1:]):face(p,q,9.68,1,'curve')
face((18.4,16),(16.9,16),9.68,1,'curve')
face((16.9,16),(16.9,14.6),9.68,1,'curve')
face((16.9,14.6),(10.99,14.6),14.25,5,'atrium')
block('High glazing',7.6,11.02,14.29,14.6,3.45,14.25,pane)
for x in [7.61,8.74,9.87,11]:B('High fins',x,14.7,8.85,.089,.25,10.8,trim)
for j in range(3,12):B('Rail',9.3,14.676,j*1.28,3.4,.08,.062,trim)
face((7.6,14.6),(7.6,16),13.68,1,'curve')
face((7.6,16),(-2.7,16),13.68,3,'plain')
face((-2.7,16),(-28.2,16),13.68,21,'ribbon')
face((-28.2,16),(-29.8,16),13.68,1,'curve')
face((-29.8,16),(-29.8,-11.5),13.68,21,'ribbon')
face((-29.8,-18.8),(-19.9,-18.8),14.65,3)
face((-19.9,-11.5),(6.9,-11.5),13.68,7)
face((6.9,-11.5),(6.9,-13.3),13.68,1)
face((6.9,-13.3),(11.9,-13.3),9.68,2)
face((11.9,-13.3),(11.9,-18.8),9.68,2)
face((11.9,-18.8),(29.6,-18.8),9.68,5)
for j in range(8):B('Terracotta screen',24.1,-18.98,8.19+.14*j,11,.2,.089,terra)
face((19.55,-11.52),(19.55,14.6),14.48,20,'pavilion')
face((7.6,-11.52),(19.55,-11.52),14.48,9,'pavilion')
face((19.55,14.6),(16.9,14.6),14.48,2,'pavilion')
block('Glazed return',7.32,7.61,-11.52,11.29,9.42,14.37,pane)
block('High transom',7.32,7.61,11.29,14.59,12.14,14.37,pane)
for k in range(3):block('Overlook steps',6.47+k*.35,6.82+k*.35,11.3,14.6,9.08,9.09+(k+1)*.52/3,wood)
block('Overlook',7.5,19.54,-11.52,14.59,9.47,9.61,wood)
block('Soffit',6.88,20.95,-12.81,15.87,14.18,14.52,linen)
block('Cap',6.84,20.99,-12.86,15.92,14.52,14.68,stone)
block('Membrane',7.08,20.75,-12.62,15.68,14.68,14.7,roof)
for j in range(24):B('Soffit grid',13.92,-12.65+j*1.2,14.13,13.95,.087,.1,white)
for y in (-8,-2.5,3,8.5):
 disk('Fan curb',4.82,y,14.03,1.23,.7,frame)
 disk('Air handler',4.82,y,14.94,1.12,1.38,silver)
 for j in range(8):disk('Cooling fins',4.82,y,14.37+j*.18,1.14,.062,steel)
 disk('Intake',4.82,y,15.68,1.02,.13,frame)
 for j in range(13):B('Fan guard',4.82,y,15.78,2.04,.027,.038,steel,j*pi/13)
level='Wood Street'
label('DICK AND SANDY DAUCH',2.45,16.066,10.85,.58,frame,pi)
label('ALUMNI CENTER',2.45,16.066,10.2,.55,frame,pi)
for x in (5.7,11.7):
 B('Portico pier',x,17.19,3.07,.96,1.06,6.14,brick)
 B('Portal lining',x,17.19,.41,1.06,1.17,.82,stone)
B('Cap',8.7,17.19,6.23,7.16,1.25,.24,stone)
B('Lintel',8.7,17.19,5.91,6.92,1.06,.45,brick)
for j in range(36):
 t=(j+.5)*pi/36
 pts=[]
 for y in [16.66,17.72]:
  for h in (0,1):
   for theta in (j*pi/36,(j+1)*pi/36):
    pts.append((8.7+2.51*cos(theta),y,5.76 if h else 3.18+2.51*sin(theta)))
 mesh('Portico voussoir',pts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],brick)
B('Entry hood',8.7,16.38,3.55,5.38,3.51,.42,stone)
for x in (7.4,10):
 B('Glass leaves',x,16.04,1.98,2.56,.12,2.83,pane)
 for dx in (-1.27,0,1.27):B('Jamb',x+dx,16.14,1.98,.092,.11,2.83,trim)
 for dx in (-.13,.13):B('Pull',x+dx,16.24,1.82,.042,.062,.61,steel)
for j in range(4):B('Step',8.7,17.89-j*.42,.069*(j+1),5.21,.44,.138*(j+1),stone)
block('Landing',6,11.4,14.49,16.46,.01,.55,stone)
for j in range(3):
 x=20+j*2.41
 disk('Flagstaff',x,17,6.8,.064,13.6,steel)
 disk('Finial',x,17,13.65,.12,.16,gold)
 for k in range(12):
  B('Bunting',x+.16*k+.1,17+.134*sin(k*.55),12.71-.014*k,.182,.051,1.01,[navy,wine,frame][j],.35*cos(k*.55))
for x in (-14,-9,-4,1):
 for y in (-13,-16):
  B('Parterre',x,y,.21,4.3,1.65,.42,stone)
  for j in range(8):leafball(x-1.78+.51*j,y,.6,.43,moss)
for j in range(19):B('Garden path',-17+j*1.18,-14.5,.06,1.17,6,.12,tile)
storey('Overlook',9.61,4.75)
for y in (-8,-3,2,7,12):
 table(13.5,y,3.2,1.22)
 for k in (-1,0,1):
  chair(13.5+k,y+.98,0,teal);chair(13.5+k,y-.98,pi,teal)
 study(13.45,y,10.427)
 pendant(13.5,y,1.89,.43)
 plant(18.13,y)
for y in (-9,-4,1,6,9.3):
 B('Gallery panel',7.86,y,11.52,.18,3.62,3.82,wood)
 B('Alumni display',7.99,y,11.59,.09,3.06,1.75,navy)
 label(str(1869+30*(y+9)//5),8.06,y,11.89,.48,gold,pi/2)
 for j in range(4):B('Caption',8.045,y,11.45-.12*j,.03,2.14-.19*j,.037,linen)
view((52,44,17),(6,4,7.3),31)
view((16,42,4),(8,15,6.7),29)
view((49,2,4),(27,-5,5),24)
view((14,-17.6,2.32),(19,-11.4,2.03),21)
view((-26,-9.35,2.35),(-17,-3,1.87),21)
view((6,3,6.53),(10,10,6.21),21)
view((17.55,13.49,11.32),(12.88,4,11.14),23)
view((-26,3.22,6.34),(-26.4,6,5.2),19)
level='Recognition'
for j in (0,1):
 z=.55+4.27*j
 label('PURDUE   /   ALUMNI',19,-12.55,z+.65,.23,gold)
 for x in (17.4,20.6):
  B('Inlay',x,-15.42,z+.013,.12,5.64,.026,gold)
 for x in (-24.63,-14.63,-4.63):
  for y in (-7.4,-3):study(x,y,z+.818)
 for x in (10,20):
  for y in (5,8.3):study(x,y,z+.818)
 for x,y in [(-22,-5),(-12,-5),(-2,-5),(-26,6),(9,6),(20,6),(18,-13),(20,-6),(6,-5),(-14,6)]:
  data=bpy.data.lights.new('Soffit pool','POINT');data.energy=390;data.shadow_soft_size=1.4;data.color=(1,.89,.76)
  ob=bpy.data.objects.new('Pendant diffuser Dauch',data);i.objects.link(ob);ob.location=xyz(x,y,z+3.42);ob.visible_glossy=False
for y in (-8,-3,2,7,12):
 data=bpy.data.lights.new('Overlook lamps','POINT');data.energy=375;data.shadow_soft_size=1.1
 ob=bpy.data.objects.new('Pendant diffuser overlook',data);i.objects.link(ob);ob.location=xyz(13.5,y,12.02);ob.visible_glossy=False
for x in (-28,-25):
 B('Upper stair guard',x,6.31,10.15,.09,4.42,.085,wood)
 for j in range(22):B('Baluster',x,4.12+j*.2,9.62,.039,.039,1.08,frame)
for x in (5.64,11.79):
 for y in (16.9,18.36):B('Handrail posts',x,y,1.19-(y-16.9)*.27,.056,.056,1.58,frame)
 rod('Handrail',(x,16.9,1.98),(x,18.36,1.58),.046,frame)
B('Monument',20.9,18.1,.59,9.62,.64,1.18,brick)
B('Stone inset',20.9,18.44,.66,8.48,.09,.68,stone)
B('Coping',20.9,18.1,1.22,9.8,.76,.105,linen)
label('DICK AND SANDY DAUCH ALUMNI CENTER',20.9,18.5,.66,.299,frame,pi)
for j in range(18):leafball(17+j*.46,18.86,.26,.26,moss)
for j in range(2):
 for x in (17.41,20.59):
  B('Monitor stand',x,-12,1.725+j*4.27,.077,.077,.17,frame)
 for x in (-23,-18,-13,-8,-3):
  for k in range(3):
   B('Honors frame',x,1.892,2.42+4.27*j,2.09-.12*k,.069+.056*k,1.68-.12*k,[gold,linen,navy][k])
  label(str(1874+5*(x+23)+j*10),x,1.77,2.72+j*4.27,.36,gold)
  for k in range(4):B('Honor roll',x,1.778,2.31+j*4.27-.106*k,1.24-k*.095,.033,.036,linen)
B('Top rail',-26.5,8.45,10.15,3.04,.09,.085,wood)
for j in range(15):B('Guard',-27.9+.2*j,8.45,9.62,.039,.039,1.08,frame)
view((4.5,12.27,10.63),(10.1,13,10.85),22)
# Consolidate repeated small metalwork and masonry into per-material meshes.
merged=[]
for ob in list(asset.all_objects):
 if ob.type=='MESH' and ob.name.startswith(('Arch reveal','Oculus','Radiating arch','Fanlight','Portico voussoir')):
  pts,faces=batch[('Street',ob.name.split('.')[0],ob.data.materials[0])]
  start=len(pts)
  pts.extend(tuple(local(ob.matrix_world@v.co)) for v in ob.data.vertices)
  faces.extend(tuple(start+k for k in f.vertices) for f in ob.data.polygons)
  merged.append(ob)
bpy.data.batch_remove(ids=merged)
