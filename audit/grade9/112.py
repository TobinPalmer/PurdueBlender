# Sigma Phi Epsilon. Construct barrel rolls on each sloping tile plane.
origin(0,0)
level='Waldron'
terra=[mat('Fired clay '+str(k),c) for k,c in enumerate([(.345,.078,.029),(.404,.102,.045),(.431,.115,.051),(.316,.067,.029)])]
def segment(poly,axis,pos):
 hits=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  if min(p[axis],q[axis])<=pos<max(p[axis],q[axis]):
   hits.append(p.lerp(q,(pos-p[axis])/(q[axis]-p[axis])))
 return hits
def ridge(p,q,r,m):
 d=(q-p).normalized();u=d.cross(Vector((0,0,1))).normalized();v=u.cross(d)
 vs,fs=batch[(level,'Clay tile courses',m)];k=len(vs)
 for end in [p,q]:
  for j in range(7):vs.append(tuple(end+r*(cos(j*pi/6)*u+sin(j*pi/6)*v)))
 for j in range(6):fs.append((k+j,k+j+1,k+j+8,k+j+7))
for ob in list(asset.all_objects):
 if ob.type!='MESH':continue
 n=ob.name
 if n.startswith('Ext_Roof_'):
  for face in ob.data.polygons:
   pts=[ob.matrix_world@ob.data.vertices[j].co for j in face.vertices]
   normal=ob.matrix_world.to_3x3()@face.normal
   if not .22<normal.z<.985:continue
   axis=0 if abs(normal.y)>abs(normal.x) else 1
   low=min(p[axis] for p in pts);high=max(p[axis] for p in pts)
   for k in range(int((high-low)/.183)):
    hits=segment(pts,axis,low+.094+k*.183)
    if len(hits)==2 and (hits[0]-hits[1]).length>.19:
     ridge(hits[0],hits[1],.051,random.choice(terra))
   lo=min(p.z for p in pts);hi=max(p.z for p in pts)
   for j in range(int((hi-lo)/.207)):
    hits=segment(pts,2,lo+.091+j*.207)
    if len(hits)==2 and (hits[0]-hits[1]).length>.09:ridge(*hits,.02,terra[3])
 if n.startswith(('Glazing_Ext_SouthW','Glazing_Ext_SouthE','Glazing_Ext_CWBay_W','Glazing_Ext_NWBay_W')):
  l,r,b,t,z,h=boxbounds(ob);x=(l+r)/2;y=(b+t)/2
  B('Center stile',x,y,(z+h)/2,.123,.054,h-z,frame)
  B('Transom',x,y,h-.414,.101,t-b,.044,frame)
  for side in [-1,1]:
   for k in range(4):B('Drapery',x+(.265+.042*(k%2))*(-1 if x>-320 else 1),y+side*((t-b)/2-.059*k),.5*(z+h),.085,.088,h-z+.098,linen)
 if n.startswith('L') and n.endswith('_DeskTop'):
  l,r,b,t,z,h=boxbounds(ob);x=(l+r)/2;y=(b+t)/2
  B('Desk lamp foot',x,y-.401,h+.014,.169,.114,.028,steel)
  B('Arm',x,y-.401,h+.27,.026,.026,.53,gold)
  B('Reading bar',x,y-.301,h+.534,.086,.321,.045,teal)
  B('Lens',x,y-.306,h+.507,.061,.265,.011,light)
  for j in range(3):B('Volume',x,y+.332,h+.032+.064*j,.317,.228,.063,[wine,teal,wood][j],.06*j)
 if '_Matt' in n or '_Cush' in n or '_Pil' in n:soften(ob,.024)
 if n.startswith(('L2_Suite','L3_Attic')) and '_Head' in n:
  l,r,b,t,z,h=boxbounds(ob)
  for j in range(5):B('Padded panel',l-.036,b+.115+j*.201,h-.209,.072,.179,.388,wine if b>400 else blue)
 if n.startswith('Dining_Tab'):
  l,r,b,t,z,h=boxbounds(ob)
  for j in range(4):
   for yy in [b+.299,t-.299]:
    x=l+.401+j*.766
    disk('Charge plate',x,yy,h+.019,.18,.032,linen)
    disk('Porcelain',x,yy,h+.041,.137,.023,white)
    B('Napkin',x,yy,h+.065,.145,.191,.027,wine)
    for side in [-1,1]:B('Cutlery',x+side*.219,yy,h+.019,.029,.194,.023,silver)
 if n.startswith('L2_ComTab'):
  l,r,b,t,z,h=boxbounds(ob)
  study(l+.39,b+.291,h,0);books(r-.328,t-.32,h)
 if n.startswith(('L2_ComSofa','L3_SkySofa')) and n.endswith('_Back'):
  l,r,b,t,z,h=boxbounds(ob)
  for x in [l+.197,r-.197]:B('Pillow',x,(t+b)/2+(.225 if b<386.5 else -.225),h-.206,.336,.204,.356,linen if x< -320 else gold)
ridge(Vector((-322.25,396.21,13.703)),Vector((-322.25,412.34,13.703)),.144,terra[1])
for j in range(11):
 y=381.42+j*.973
 for x in [-321.52,-318.48]:rod('Skylight seam',(x,y,10.416),(-320,y,11.19),.037,frame)
for x in [-321.524,-318.476]:B('Drip edge',x,386.3,10.414,.128,9.956,.111,frame)
for y in [402.99,405.612]:
 B('Entry casing',-327.654,y,1.688,.15,.122,2.671,stone)
for y in [403.683,404.922]:
 for z in [.934,2.128]:
  B('Door frame',-327.539,y,z,.057,.907,1.032,dark)
  B('Door panel',-327.579,y,z,.051,.812,.928,wine)
for y in [404.148,404.455]:
 B('Entry pull',-327.704,y,1.522,.054,.039,.658,gold)
 for z in [1.231,1.809]:B('Latch',-327.632,y,z,.142,.047,.043,gold)
for k in range(6):
 B('Periodical',-321.961,412.28,.847+k*.036,.399,.299,.036,[wine,cream,teal][k%3],k*.069)
for x in [-324.26,-318.97]:
 for k in range(18):B('Rug detail',x,409.83+k*.248,.395,.089,.089,.012,ochre,pi/4)
for x,y,z in [(-322.2,385.166,7.47),(-317.8,388.408,7.47),(-323.1,387.251,4.077)]:
 disk('Low table',x,y,z+.437,.574,.068,wood)
 disk('Pedestal',x,y,z+.218,.153,.428,dark)
 disk('Foot',x,y,z+.029,.326,.052,frame)
 books(x,y,z+.471)
views.extend([[[-344, 398, 4], [-327, 404, 3], 28], [[-324.64, 408.83, 1.94], [-320.6, 412.0, 1.39], 21], [[-321.0, 391.23, 5.56], [-323, 389, 5.13], 21], [[-324.95, 390.21, 8.94], [-320.0, 386.6, 8.38], 21]])
view((-345.76,430.76,6.29),(-325,413,5.36),27)
view((-337.1,391,17.55),(-322.12,402.34,11.326),35)
view((-331.9,404.123,1.797),(-327.55,404.315,1.883),24)
view((-324.092,399.337,2.007),(-328.02,395.909,1.347),20)
view((-328.365,410.272,5.528),(-324.412,412.262,4.925),19)
view((-327.654,413.512,5.393),(-329.707,412.44,5.113),24)
view((-327.155,395.123,8.881),(-324.01,396.597,8.201),19)
# Grade-eight hedges had been placed inside the projecting west bays.
for ob in list(asset.all_objects):
 if ob.name.startswith('Fitout Detail Botanical'):
  inv=ob.matrix_world.inverted()
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co
   if p.z<.85 and -328.5<p.x<-327.62 and 392.48<p.y<417.42:
    p.x-=3.204;p.z+=.036;v.co=inv@p
 if ob.name.startswith(('Fitout Detail Pages','Fitout Detail Binding')):remove(ob);continue
 if ob.type!='MESH':continue
 if ob.name.startswith(('L2_Suite','L3_Attic')) and ob.name.endswith('_Head0'):
  l,r,b,t,z,h=boxbounds(ob)
  twin=bpy.data.objects[ob.name[:-1]+'1']
  t2=boxbounds(twin)[3]
  B('Headboard backing',r+.029,(t2+b)/2,z+.85,.062,t2-b+.11,1.702,wood)
  for k in range(1,int((t2-b)/.125)):
   B('Reed',r-.014,b+k*.125,z+1.382,.041,.037,.609,dark)
  for u in [(b+t)/2,t2-.52]:
   for wid,ht,dep,ma in [(1.057,.67,.031,gold),(.989,.603,.052,linen),(.909,.532,.074,blue)]:
    B('Framed print',r-dep,u,z+1.343,.024,wid,ht,ma)
   for k in range(12):
    h1=.178+.121*sin(k*.65)
    B('Print',r-.093,u-.394+k*.071,z+1.115+h1*.5,.019,.056,h1,teal if k%3 else ochre)
 if ob.name.startswith(('L2_Suite','L3_Attic')) and ob.name.endswith('_Rug'):
  l,r,b,t,z,h=boxbounds(ob)
  for q,m in [(.086,linen),(.167,wine),(.228,gold)]:
   for x in [l+q,r-q]:B('Rug seam',x,(b+t)/2,h+.003,.043,t-b-2*q,.006,m)
   for y in [b+q,t-q]:B('Rug seam',(l+r)/2,y,h+.003,r-l-2*q,.043,.006,m)
for y in [411.14,399.58]:
 B('Low storage',-319.11,y,7.932,2.52,.413,.94,wood)
 for j in range(7):
  B('Cabinet door',-320.169+j*.353,y+(.221 if y>400 else -.221),7.934,.332,.045,.847,cream)
  B('Pull',-320.169+j*.353,y+(.255 if y>400 else -.255),8.248,.097,.044,.022,gold)
for y in [385.36,389.083]:
 B('Lounge ceiling batten',-320,y,7.209,10.79,.117,.122,wood)
