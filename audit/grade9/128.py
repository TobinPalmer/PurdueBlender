# Re-register the existing loose furniture against the CAD datums.
origin(0,0)
old=[.04,3.05,6.95,10.85,14.75]
new=[.265,4.93,9.59,14.29,19.01]
def elevate(z):
 j=next((j for j in range(4) if z<old[j+1]-.13),3)
 h=z-old[j]
 return new[j]+h+max(0,min(1,(h-2.49)/(old[j+1]-old[j]-2.69)))*(new[j+1]-new[j]-old[j+1]+old[j])
for ob in list(asset.all_objects):
 n=ob.name
 if n.startswith('KRCH') or any(t in n for t in ['Finished floor','Acoustic ceiling','West stair','Stair trim','Sash','Mullion','Muntin','Course','Transom','Recess','Lintel','Sill','Landing base','Banner','Coping',' Bed ','Botanical','Cast urn','Wayfinding','Entry fascia','Vertical fin','Baffle','Linear light','Fan rim','Air handler','Mechanical plinth','Fan grate',' Vent ']):
  remove(ob);continue
 if ob.type=='FONT':
  if ob.location.y < -13:remove(ob)
  else:ob.location.z=elevate(ob.location.z)
 elif ob.type=='MESH':
  M=ob.matrix_world;inv=M.inverted()
  for v in ob.data.vertices:
   p=M@v.co;p.z=elevate(p.z);v.co=inv@p
 elif ob.type=='LIGHT':ob.location.z=elevate(ob.location.z)
# Clear the former lounge groups from both storeys of Room 260.
import bmesh
for ob in list(asset.all_objects):
 if ob.type!='MESH':continue
 l,r,b,t,z,Z=bounds(ob)
 if b>=-6.3 or Z<4.88 or z>=14.28 or l>9.7 or r<1.5:continue
 if not ob.name.startswith('Fitout'):
  if 1.4<(l+r)/2<9.75 and (b+t)/2<-6.28 and 4.88<z<14.25:remove(ob)
  continue
 bm=bmesh.new();bm.from_mesh(ob.data)
 seen=set();drop=[]
 for v in bm.verts:
  if v in seen:continue
  part={v};todo=[v]
  while todo:
   w=todo.pop()
   for e in w.link_edges:
    u=e.other_vert(w)
    if u not in part:todo.append(u);part.add(u)
  seen.update(part)
  x,y,h=sum((ob.matrix_world@w.co for w in part),Vector())/len(part)
  if 1.3<x<9.81 and y<-6.14 and 4.88<h<14.27:drop.extend(part)
 bmesh.ops.delete(bm,geom=drop,context='VERTS')
 if bm.verts:bm.to_mesh(ob.data)
 else:remove(ob)
 bm.free()
masonry(brick)
def facade(axis,p,s,l,r,windows,lo,hi,mat=brick):
 # Increasing coordinates along the face. Positive offsets point outwards.
 def piece(n,u,v,z,Z,d,m,o=0):
  if v<=u or Z<=z:return
  c=(u+v)/2;q=p+s*o
  B(n,c if axis=='x' else q,q if axis=='x' else c,(z+Z)/2,v-u if axis=='x' else d,d if axis=='x' else v-u,Z-z,m)
 def pier(u,v,z,Z):piece('Masonry',u,v,z,Z,.29,mat)
 last=l
 for u,v,z,Z,count,typ in windows:
  pier(last,u,lo,hi);pier(u,v,lo,z);pier(u,v,Z,hi);last=v
  piece('Vision',u,v,z,Z,.035,glass,-.028)
  box=typ=='box'
  for k in range(count+1):
   x=u+(v-u)*k/count
   if box and count==2 and k==1:x=u+.666*(v-u)
   edge=k in [0,count]
   w=.121 if box and edge else .033
   piece('Jamb',x-w,x+w,z,Z,.524 if w>.1 else .13,stone if w>.1 else frame,.117 if w>.1 else .012)
  for h in [z,Z,Z-.926]:
   lip=h!=Z-.926 and typ in ['box','punch']
   w=.091 if lip else .036
   piece('Sill',u,v,h-w,h+w,.439 if lip else .126,stone if lip else frame,.077 if lip else .022)
  if typ=='door':
   piece('Door head',u,v,z+2.39,z+2.48,.149,steel,.04)
   for x in [(u+v)/2-.111,(u+v)/2+.111]:piece('Pull',x-.021,x+.021,z+.83,z+1.77,.091,silver,.131)
 pier(last,r,lo,hi)
def punched(xs):return [(x-.58,x+.58,F+.84,F+3.69,1,'punch') for x in xs]
for j in range(4):
 storey(j,new[j],new[j+1]-new[j])
 top=new[j+1]
 lo=F if j else 0
 hi=top if j<3 else 19.58
 def face(axis,p,s,l,r,windows):facade(axis,p,s,l,r,windows,lo,hi)
 def pane(l,r,n=2,typ='store'):return (l,r,F if typ=='door' else F+.12,top-.38,n,typ)
 if j==2:
  slab(1.8,9.2,-6.5,5.97,tile);slab(9.2,31.35,-13.95,5.97,tile)
 slab(-35.14,1.8 if j==2 else 31.35,-13.95 if j<3 else -13.12,5.97,tile,(-14.8,-5.6,-13.04,-9.65) if j else None)
 slab(31.35,35.18,-3.38,5.97,tile)
 slab(-30.44,-24.65,5.97,9.74,wood);slab(-24.65,-6.07,5.97,14.12,wood)
 if not j:
  for l,r,b,t in [(-35.14,31.35,-13.95,5.97),(31.35,35.18,-3.38,5.97),(-30.44,-24.65,5.97,9.74),(-24.65,-6.07,5.97,14.12)]:rect('Plinth',l,r,b,t,.063,.126,stone)
 face('x',-13.98,-1,-35.14,-19.9 if j else -16,punched([-32.9,-31.1,-28.2,-26.4,-23.5,-21.7]) if j else [pane(-34,-19.3,7),pane(-19.3,-17.34,2,'door'),pane(-17.34,-16,1)])
 for k,(l,r) in enumerate([(-19.34,-16.32),(-15.05,-12.04),(-10.79,-7.78),(-6.54,-3.52),(-2.28,.74)]):
  if not j and not k:continue
  L=[-19.9,-16,-11.71,-7.45,-3.19][k]
  R=[-16,-11.71,-7.45,-3.19,1][k]
  y=-13.98 if not k else -13.16+.053*((l+r)/2-1)
  facade('x',y,-1,L,R,[pane(L,l,1),pane(l,r,2,'box'),pane(r,R,1)],lo,hi,stone)
 centers=[3.625,7.425,11.935,16.205,20.475,24.745,29.015]
 if j in [1,2]:
  face('x',-14.14,-1,1,31.35,[(2.1,8.95,5.75 if j==1 else F,top if j==1 else 13.26,4,'store')]+punched([x+d for x in centers[2:] for d in [-.95,.95]]))
 else:face('x',-13.16 if j else -14.14,-1,1,31.35,[pane(x-1.525,x+1.525,2,'box' if j else 'store') for x in centers])
 face('y',31.35,1,-14.14,-3.38,[pane(-12.15,-9.17,2,'box' if j else 'door')])
 face('x',-3.38,-1,31.35,35.18,[] if j else [pane(33.2,34.2,1,'door')])
 face('y',35.18,1,-3.38,6,punched([1.3]) if j else [])
 face('x',6,1,-6.07,35.18,punched([10.4,14.2,16.6,18.3,20.8,22.5,25,26.7,28.1,31.8]) if j else [pane(12.25,14.6,2,'door'),pane(14.6,27,8),pane(27,28.7,1,'door')])
 face('y',-6.07,1,6,14.12,punched([12.9]) if j else [pane(6.2,7.4,1,'door')])
 face('x',14.12,1,-24.65,-6.07,[pane(l,r,n,'box') for l,r,n in [(-24.51,-20.64,2),(-20.64,-15.36,3),(-15.36,-10.1,3),(-10.1,-6.2,2)]] if j else [pane(-20.2,-17.1),pane(-15.9,-11.6,3),pane(-10.4,-7.4)])
 face('y',-24.65,-1,9.74,14.12,punched([13.16]))
 face('x',9.74,1,-30.45,-24.65,[pane(-28.92,-25.87,2,'box' if j else 'door')])
 face('y',-30.45,-1,6,9.74,[])
 face('y',-35.14,-1,-13.98,-6.88,[pane(-12.9,-9.86,2,'box')] if j else [])
 face('y',-35.14,-1,-6.88,6,punched([y+d for y in [-3.65,.37,4.39] for d in [-.95,.95]]) if j else [pane(y-1.52,y+1.52) for y in [-3.65,.37,4.39]])
 if j:
  B('Atrium guard',-9.23,-9.67,F+.545,7.29,.027,1.09,glass)
  B('Gallery cap',-9.23,-9.67,F+1.09,7.29,.078,.075,dark)
 if j==3:continue
 for x in [-13.83,-6.57]:
  z=F if x< -10 else (F+top)/2
  B('Landing',x,-11.35,z-.102,1.94,3.39,.204,tile)
  if x< -10:continue
  B('End rail',x+.93,-11.35,z+.54,.037,3.38,1.08,glass)
  B('Cap',x+.93,-11.35,z+1.08,.078,3.38,.067,dark)
 for d in [0,1]:
  x,X=(-12.86,-7.54) if not d else (-7.54,-12.86)
  y=-12.18+1.66*d;z=F+(top-F)*d/2;rise=(top-F)/2
  for k in range(15):
   B('Terrazzo',x+(X-x)*(k+.5)/15,y,z+rise*(k+1)/15-.114,5.32/15,1.62,.228,tile)
   B('Nosing',x+(X-x)*(k+.046)/15,y,z+rise*(k+1)/15,.028,1.62,.012,steel)
  for Y in [y-.79,y+.79]:
   rod('Handrail',(x,Y,z+1.159),(X,Y,z+rise+1.159),.043,dark)
   rod('Carriage',(x,Y,z-.119),(X,Y,z+rise-.119),.109,white,N=4)
   for k in range(5):
    mesh('Guard glass',[(x+(X-x)*u,Y,z+rise*u+h) for u,h in [(k/5,0),((k+1)/5,0),((k+1)/5,1.14),(k/5,1.14)]],[(0,1,2,3)],glass)
    rod('Stanchion',(x+(X-x)*k/5,Y,z+rise*k/5),(x+(X-x)*k/5,Y,z+rise*k/5+1.16),.023,steel)
level='Roof'
for l,r,b,t in [(-35.14,31.35,-13.14,6),(31.35,35.18,-3.38,6),(-30.44,-24.65,6,9.74),(-24.65,-6.07,6,14.12),(-35.14,-15.4,-13.98,-13.14)]:
 rect('Deck',l,r,b,t,18.923,.174,stone)
 rect('Membrane',l,r,b,t,19.023,.025,roof)
for l,r,b,t,z in [(-21.48,-6.07,-4.94,14.12,23.9),(-6.07,-2.08,-4.95,2.07,25.1)]:
 block('Plant',l,r,b,t,19,z-.09,silver)
 rect('Parapet',l-.07,r+.07,b-.07,t+.07,z-.05,.1,white)
 rect('Membrane',l+.16,r-.16,b+.16,t-.16,z+.003,.013,roof)
 for k in range(int((r-l)/.59)):
  for y in [b,t]:B('Fold',l+.3+k*.59,y,(19+z)/2,.038,.063,z-19,stone)
 for k in range(int((t-b)/.59)):
  for x in [l,r]:B('Fold',x,b+.3+k*.59,(19+z)/2,.063,.038,z-19,stone)
for x in [-18.5,-13.78,-9.1]:
 B('Intake',x,14.18,21.67,3.84,.11,2.32,frame)
 for k in range(17):B('Louvre',x,14.27,20.61+k*.13,3.8,.18,.039,steel)
rect('South coping',1,31.46,-14.35,-12.97,15.145,.15,stone)
block('Upstand',1,31.35,-14.27,-14,14.29,15.07,brick)
block('Return',.89,1.12,-14.13,-13.11,0,15.13,brick)
for l,r,b,t in [(-35.5,-16,-16.4,-13.85),(-29.2,-25.6,9.74,12),(31.36,35.18,-14.15,-9.17)]:
 rect('Canopy',l,r,b,t,4.54,.44,stone)
 for k in range(int((r-l)/.224)):B('Soffit joint',l+k*.224,(t+b)/2,4.314,.013,t-b,.016,steel)
 for k in range(int((r-l)/2)):disk('Downlight',l+1+k*2,(b+t)/2,4.302,.116,.029,light)
label('K R A C H   L E A D E R S H I P   C E N T E R',-26.5,-16.435,4.54,.318,frame)
for k in range(22):B('Trellis',33.26,-9.12+.267*k,4.55,3.8,.075,.276,stone)
B('Edge',35.12,-6.27,4.54,.16,5.82,.44,stone)
for x in [-4.8,.2]:
 B('Screen',x,8.82,1.3,.24,5.56,2.6,brick if x<0 else steel)
 B('Coping',x,8.82,2.61,.32,5.56,.085,stone)
B('Screen',-2.3,11.6,1.3,5.2,.24,2.6,brick)
B('Coping',-2.3,11.6,2.61,5.32,.33,.085,stone)
for y in [7,9,11]:disk('Bollard',.8,y,.56,.083,1.12,ochre)
for (lev,n,m),(vs,fs) in batch.items():
 if lev!="Roof" or n in ['Deck','Membrane']:
  vs[:]=[(x+max(0,min(1,(y+6.88)/12.88))*max(0,-30.45-x),y,z) for x,y,z in vs]
storey('260',4.93,9.36)
for x in [1.8,9.2]:
 B('Seminar wall',x,-10.26,9.53,.16,7.48,9.2,cream)
 for k in range(38):B('Acoustic fins',x+(.118 if x<5 else -.118),-13.61+k*.183,9.7,.105,.077,8.44,wood)
for l,r in [(1.8,7.46),(8.83,9.2)]:block('Back wall',l,r,-6.56,-6.43,F,14.15,cream)
block('Transom',7.46,8.83,-6.56,-6.43,7.45,14.15,cream)
B('Media surround',4.69,-6.71,7.39,4.62,.17,2.68,frame)
B('Projection',4.69,-6.81,7.39,4.46,.045,2.493,navy)
label('PURDUE',4.69,-6.86,7.66,.526,linen)
label('LEADERSHIP   /   260',4.69,-6.86,7.04,.193,gold)
for y in [-9.08,-10.69,-12.3]:
 for x in [3.71,7.21]:
  table(x,y,2.62,.67)
  for dx in [-.83,0,.83]:chair(x+dx,y-.595,pi,blue)
  study(x,y,F+.817,pi)
for x in [3.29,5.46,7.63]:
 for y in [-8.3,-11.57]:
  pendant(x,y,4.64,.454)
  data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=116;data.shadow_soft_size=.64
  ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,9.03)
for z in [5.75,13.26]:B('Picture window trim',5.525,-14.21,z,7.028,.33,.167,stone)
B('Top landing',-13.83,-11.35,14.188,1.94,3.39,.204,tile)
for j in range(4):
 for x in [-20.28,-16.08,-3.9,10,19.08,28.41]:
  B('Pier',x,-12.66,new[j]+2.284,.386,.386,4.57,stone)
for j in range(3):
 for x in [-13.8,-9.8,-5.8]:
  B('Stair light',x,-13.009,new[j]+3.886,2.65,.064,.067,light)
for l,r in [(-35.2,-15.5),(-15.5,1),(1,31.35)]:
 B('Roof coping',(l+r)/2,-14 if r<0 else -13.18,19.514,r-l,.483,.145,stone)
view((8.58,-13.53,6.69),(4.16,-7.3,7.46),17)
view((-15.98,-7.34,6.56),(-10.47,-11.8,7.1),19)
for x in [-18,-10,-2,6,14,22]:
 for z in new[:-1]:
  data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=136;data.color=(1,.81,.59);data.shadow_soft_size=1.08
  ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,-10.3,z+3.38)
view((-36,-43,5),(-13,-13,8),23)
view((13,-59,8),(0,-12,9),23)
view((-19.82,-12.31,1.89),(-9.2,-10.55,4.09),18)
view((-.73,-12.45,6.51),(-9,-9.92,6.32),18)
view((1,-11.65,1.96),(-5,-5.61,1.7),20)
view((-18.8,-1.65,11.35),(-15,8,10.85),21)
for x,y,w,d in [(-18.29,-14.66,3.78,1.65),(32.05,-10.67,1.65,3.68),(-27.41,10.49,3.3,1.62),(13.4,6.71,3,1.66),(27.74,6.71,2.08,1.66)]:
 B('Threshold',x,y,.066,w+.67,d+.67,.132,stone)
 B('Entry',x,y,.191,w,d,.13,tile)
for z in new[1:4]:
 B('Well end',-5.61,-11.32,z+.552,.032,3.34,1.104,glass)
 B('Well return',-5.61,-11.32,z+1.11,.075,3.34,.07,dark)
for y in [-12.98,-9.68]:
 for z in new[:3]:
  B('Half landing guard',-6.57,y,z+2.89,1.94,.037,1.12,glass)
  B('Half landing rail',-6.57,y,z+3.45,1.94,.073,.064,dark)
