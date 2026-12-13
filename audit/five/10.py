# Panelize the existing north return without extending into Dudley's south facade.
alloy=mat('Pearl anodized aluminum',(.67,.68,.664),.36,.41)
for name in ['Exterior | northwest silver entrance surround','Exterior | NW projection brick walls','Exterior | parapet coping']:
 ob=bpy.data.objects[name]
 for slot in ob.material_slots:
  if slot.material and 'satin silver' in slot.material.name:slot.material=alloy
ob=bpy.data.objects['Roof | NW projection roof']
ob.data.materials.append(alloy)
for f in ob.data.polygons:
 if f.normal.z>.8:f.material_index=len(ob.data.materials)-1
for index in range(11):
 x=-2.311+.969*index
 B('Rainscreen joint',x,35.737,8.62,.012,.014,.542,frame)
 B('Reveal',x,35.306,8.342,.012,.78,.013,frame)
B('Drip cap',3.03,35.762,8.89,10.79,.11,.064,silver)
B('Shadow gap',3.03,35.744,8.35,10.09,.082,.036,frame)
for x in [-1.44,.03,1.5,2.97,4.44,5.91,7.38]:
 disk('Can light',x,35.454,8.299,.088,.065,light)
for k in range(15):
 B('Parapet seam',-1.97+k*.71,33.928,8.312,.029,2.23,.024,silver)
for z in [3.79,7.95,11.98,15.88,19.74]:
 for j in range(9):B('Shaft course',12.769+j*.346,32.929,z,.294,.118,.101,frame)
# Loading door ribs and canopy junctions.
for index in range(27):B('Coiling shutter',21.886,-1.45,.103+index*.118,.068,3.43,.099,steel)
for y in [-3.23,.329]:
 B('Guide',21.93,y,1.644,.19,.095,3.29,frame)
for y in [-3.62,-1.56,.51,2.56]:
 B('Bay support',23.25,y,4.048,2.79,.105,.152,frame)
 rod('Hanger',(21.92,y,5.39),(24.45,y,4.39),.026,steel)
for y in [-2.65,-.46,1.7]:B('Canopy luminaire',23.19,y,4.01,1.45,.17,.059,light)
for x in [1.85,3.93,6.01,8.09]:
 for k in range(14):B('Mechanical blade',x,-33.311,20.51+k*.114,2.03,.12,.062,steel)
# Pressure plates at exposed east and west vision lites.
o=bpy.data.objects['Exterior | curtain wall and window glass']
seen=set()
for p in o.data.polygons:
 vs=[o.matrix_world@o.data.vertices[j].co for j in p.vertices]
 if len(vs)!=4:continue
 x,y,z=sum(vs,Vector())/4
 lo,hi=[f(v.z for v in vs) for f in [min,max]]
 u,v=[f(t.y for t in vs) for f in [min,max]]
 if not (x<-2 or x>18) or hi-lo<1.1 or v-u<.51 or max(t.x for t in vs)-min(t.x for t in vs)>.02:continue
 d=1 if x>18 else -1
 for yy in [u,v]:
  key=tuple(round(t,2) for t in [x,yy,lo,hi])
  if key in seen:continue
  seen.add(key)
  B('Glass stop',x+.085*d,yy,z,.201,.061,hi-lo,frame)
  B('Pressure plate',x+.197*d,yy,z,.03,.046,hi-lo,silver)
 B('Drip sill',x+.11*d,y,lo,.32,v-u,.056,steel)
for ob in list(asset.all_objects):
 n=ob.name
 if ob.type!='MESH' or not n.startswith('Interior | L'):continue
 if 'class table group' in n:
  for (x,y,z),w,d,a1 in faces(ob):
   if abs(w-1.8)<.01 and abs(d-.9)<.01:
    if int(n[-3:])%3:study(x-.46,y-.135,z,0)
    if int(n[-3:])%2:books(x+.48,y+.086,z)
    B('Grommet',x,y,z+.008,.18,.094,.016,frame)
 if 'display screen' in n:
  l,r,b,t,z,h=bounds(ob);x=(l+r)/2;y=(b+t)/2
  for a1 in ([pi/2,-pi/2] if t-b>r-l else [0,pi]):
   c=cos(a1);s=sin(a1)
   B('Slide',x+.042*s,y-.042*c,(z+h)/2,1.94,.017,1.09,navy,a1)
   label('PURDUE   /   ENGINEERING',x+.067*s,y-.067*c,h-.232,.121,linen,a1)
   for k in range(13):
    u=(k-6)*.124;v=.245+.165*sin(k*.73)
    B('Chart',x+c*u+s*.061,y+s*u-c*.061,z+.158+v/2,.095,.019,v,ochre if k%3 else teal,a1)
 if 'tlab teaching lab bench' in n:
  l,r,b,t,z,h=bounds(ob);x=l+.45;y=(b+t)/2
  for k in [-1,1]:
   u=x+.18;v=y+k*1.44
   B('Instrument case',u,v,13.511,.384,.42,.36,frame)
   B('Faceplate',u+.198,v,13.511,.017,.395,.335,steel)
   B('Meter',u+.212,v,13.575,.021,.34,.14,teal)
   for q in range(6):
    B('Readout',u+.225,v+.047*q-.118,13.56,.014,.02,.025+.012*q,light)
    B('Switch',u+.219,v+.05*q-.123,13.421,.046,.027,.037,ochre if q==0 else frame)
 if 'L3 lounge strip table' in n:
  l,r,b,t,z,h=bounds(ob);bouquet((l+r)/2,(b+t)/2,h)
for x in [8.65,9.74,10.83]:
 for k in range(8):B('Wall inlay',x,26.666,1.14+k*.186,.84,.044,.037,ochre if k%3 else gold)
label('LAMBERTUS   HALL',9.82,26.708,2.76,.282,linen,pi)
for y in [-24,-14,-2,10,20]:
 for index in range(6):
  B('Drawer label',7.46,y-.83+index*.09,.767,.016,.072,.028,linen)
view((-21,100,24),(7.3,20,10),49)
view((11.1,49,2.21),(3.38,35.04,4.52),28)
view((34,-12,2.6),(21,-1,3.49),26)
view((9.8,12,1.75),(0,1,4.6),17)
view((17.3,11.2,1.58),(17.72,13.15,.9),16)
view((1.24,-30.4,10.04),(9.77,-24.49,9.72),19)
view((.005,1.18,14.23),(-2.28,-1.16,13.67),19)
view((6.24,32.22,1.63),(9.16,26.61,1.81),20)
# White overhead service spines, work-surface pads, controls and side drawer fronts.
for ob in list(asset.all_objects):
 if 'L4 tlab teaching lab bench' not in ob.name:continue
 l,r,b,t,z,h=bounds(ob);y=(b+t)/2
 for off in [-.94,0,.94]:
  B('Bench mat',l+.546,y+off,13.337,.514,.742,.013,teal)
  B('Experiment board',l+.578,y+off,13.36,.314,.464,.042,navy)
  for j in range(7):
   B('Terminal',l+.586,y+off+(j-3)*.06,13.391,.203,.026,.028,ochre if j%2 else steel)
 B('Service strip',l+.277,y,13.788,.057,2.85,.055,light)
 for off in [-1.33,1.33]:
  B('Pedestal',l+.39,y+off,12.85,.61,.52,.865,steel)
  for j in range(4):
   B('Drawer',l+.715,y+off,12.56+.196*j,.059,.494,.177,teal)
   B('Pull',l+.76,y+off,12.59+.196*j,.04,.23,.027,silver)
# Screen at the outside edge of the north roof, with expressed folded joints.
for j in range(13):
 B('Standing seam',-1.86+j*.807,34,8.373,.772,2.237,.082,alloy)
for y in [-24,-14,-2,10,20]:
 for z in [.19,.86]:B('Tool chest trim',7.423,y-.6,z,.034,.95,.032,gold)
 for u in [-1,1]:
  B('Bay marker',7+u*.72,y,.026,.096,3.32,.02,ochre)
