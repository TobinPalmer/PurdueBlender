origin(0,0)
level='Terrace'
# Re-seat the two rows on the TPO deck clear of the clerestory.
for ob in list(asset.all_objects):
 if ob.type!='MESH':continue
 if any(t in ob.name for t in ['Fan rim','Mechanical plinth','Air handler',' Vent ','Fan grate']):
  M=ob.matrix_world;inv=M.inverted()
  for v in ob.data.vertices:
   p=M@v.co;p.x+=1.55 if p.x<-757 else .41;p.z-=.64
   if p.y< -507:p.y+=.86
   v.co=inv@p
 if ob.name.startswith('Mann_Ext_Roof'):
  M=ob.matrix_world;inv=M.inverted()
  ids={j for f in ob.data.polygons if 'White Steel' in ob.data.materials[f.material_index].name.replace('_',' ') for j in f.vertices}
  for j in ids:
   v=ob.data.vertices[j];p=M@v.co;p.z=5.85+(p.z-5.85)*.588;v.co=inv@p
for x in [-758.45,-753.59]:
 for y in [-509.14,-503,-496]:
  for dx in [-1.36,1.36]:
   B('Service disconnect',x+dx,y+1.166,10.08,.38,.17,.56,silver)
   B('Latch',x+dx+.123,y+1.26,10.08,.04,.041,.165,frame)
   rod('Conduit',(x+dx,y+1.2,9.46),(x+dx,y+1.2,9.89),.037,steel)
  for k in range(7):B('Intake vane',x,y+1.14,9.898+.096*k,2.15,.068,.032,frame)
# North entrance faces seven degrees west of north.
level='MANN6'
t=.122
def front(x,y,z):return (-766.566+x*cos(t)-y*sin(t),-458.892+x*sin(t)+y*cos(t),z)
def N(n,x,y,z,w,d,h,m):B(n,*front(x,y,z),w,d,h,m,t)
for x in [-.047,.047]:
 N('Meeting stile',x,0,1.237,.074,.127,2.18,silver)
 u=x*3.91
 rod('Pull',front(u,.193,.82),front(u,.193,1.51),.023,steel)
 for z in [.862,1.468]:rod('Fixing',front(u,.072,z),front(u,.194,z),.019,steel)
N('Reader pedestal',-1.38,.81,.559,.148,.141,1.118,frame)
N('Reader',-1.38,.881,1.104,.199,.071,.277,steel)
N('Card target',-1.38,.932,1.104,.15,.039,.208,navy)
N('Indicator',-1.38,.958,1.178,.076,.01,.017,light)
N('Walk',-.818,1.45,.039,5.9,3.16,.078,stone)
for k in range(23):N('Drain',-1.98+.127*k,.534,.081,.076,.161,.009,steel)
for k in range(21):N('Soffit',-3.47+k*.256,1.23,4.151,.234,2.28,.034,steel)
for x in [-2.73,.578]:N('Cove light',x,1.221,4.126,.074,1.99,.027,light)
for k in range(3):
 y=[-464.87,-479.69,-494.94][k];x=-746.252-.032*k
 for dy in [-3.11,3.11]:
  B('Jamb flashing',x,y+dy,1.944,.126,.076,2.22,silver)
 B('Drip',x,y,.87,.188,6.34,.053,steel)
 for j in range(10):B('Coping joint',x,y-5.4+j*1.2,5.515,.064,.017,.63,steel)
level='Reception'
for k in range(38):B('Cherry rib',-771.121+k*.077,-463.225,.626,.037,.064,.977,wood)
B('Identity plate',-769.7,-463.177,.71,1.913,.059,.43,navy)
label('PARI   /   RECEPTION',-769.7,-463.132,.725,.162,linen,pi)
B('Brochure holder',-770.72,-463.55,1.38,.351,.16,.38,steel)
for j in range(3):
 B('Leaflet',-770.72,-463.43+j*.045,1.488-j*.076,.287,.035,.427,[navy,gold,blue][j])
for x in [-753.2,-749.6]:
 for y in [-465,-479.8,-495]:
  for dy in [-.65,.65]:
   B('Monitor face',x-.056,y+dy,1.3,.009,.543,.305,navy)
   for k in range(14):
    h=.062+.076*(1+sin(k*.55+dy))
    B('Graph',x-.063,y+dy-.218+k*.033,1.17+h/2,.006,.021,h,teal if k<10 else gold)
   B('Keyboard',x-.32,y+dy,1.007,.174,.483,.036,frame)
   for k in range(5):B('Keys',x-.38+.032*k,y+dy,1.029,.023,.452,.012,steel)
  for dy in [-1.28,1.28]:B('Task upright',x+.34,y+dy,1.53,.049,.048,1.12,steel)
  B('Shelf',x+.208,y,2.09,.444,2.69,.07,stone)
  B('Under shelf light',x+.017,y,2.04,.058,2.43,.03,light)
  for k in range(4):
   B('Tray',x+.21,y-.88+k*.583,2.25,.363,.537,.247,blue if k%2 else navy)
   B('Tab',x+.018,y-.88+k*.583,2.25,.015,.224,.072,linen)
for x in [-763.5,-758.5,-753.5]:
 study(x-.44,-513.5,.842)
 books(x+.51,-513.37,.842)
for x,y,z in [(-769.8,-462.63,3.71),(-751.4,-465,3.63),(-751.4,-479.8,3.63),(-751.4,-495,3.63),(-758.5,-513.5,3.8),(-766,-473,8.9),(-765,-471,3.76),(-771,-475,7.52),(-763.5,-513.5,3.8),(-753.5,-510.6,3.82)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.specular_factor=0;data.energy=105;data.shadow_soft_size=.14;data.color=(1,.88,.706)
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(x,y,z)
views.extend([[[-814.0, -468.0, 6.5], [-769.0, -486.0, 7.2], 28], [[-770.2, -480.8, 6.2], [-767.6, -468.5, 6.6], 20], [[-762.2, -469.2, 1.72], [-765.8, -476.8, 1.9], 22], [[-766.5, -473.45, 1.73], [-759.91, -473.42, 4.18], 17]])
view((-772,-446,2.4),(-766,-459,3.73),26)
view((-730,-456,5.22),(-749,-474,3.55),24)
view((-767.29,-460.35,1.72),(-770,-463.78,1.43),19)
view((-755.92,-461.55,1.74),(-751.67,-465.42,1.49),19)
view((-764.8,-516.43,1.72),(-757.81,-512.74,1.42),21)
for ob in asset.all_objects:
 if 'Botanical' in ob.name:
  for v in ob.data.vertices:
   if v.co.x< -779:v.co.z+=.26
 if ob.type=='LIGHT' and ob.name.startswith('Pendant diffuser'):
  if hasattr(ob,'visible_glossy'):ob.visible_glossy=False
  if ob.location.x<-760 and ob.location.y>-480:ob.data.energy=265
for x in [-763.5,-758.5,-753.5]:
 for y in [-513.5,-509.2]:
  B('Ceiling batten',x,y,4.241,1.83,.481,.083,steel)
  B('Troffer',x,y,4.189,1.762,.41,.032,light)
for y in [-513.64,-512.62,-511.6]:
 B('Cupboard',-750.21,y,.521,.67,1,.88,wood)
 B('Countertop',-750.21,y,.99,.73,1.02,.078,stone)
 for dy in [-.23,.23]:
  B('Cupboard doors',-750.556,y+dy,.54,.04,.443,.8,dark)
  B('Handles',-750.591,y+dy,.817,.041,.197,.024,steel)
# Clip the square ends of the roof and acoustic ceiling to the inside of V35–36.
for ob in asset.all_objects:
 if ob.name.startswith(('Mann_Ext_Roof','Mann_Int_Architecture')):
  M=ob.matrix_world;inv=M.inverted()
  for v in ob.data.vertices:
   p=M@v.co
   if -765.53<p.x< -758.16 and p.z>7.8:
    p.y=min(p.y,-458.66+.121*(p.x+765.52));v.co=inv@p
 if ob.type=='LIGHT' and ob.name.startswith('Pendant diffuser'):
  ob.visible_transmission=False
  if hasattr(ob.data,'transmission_factor'):ob.data.transmission_factor=0
