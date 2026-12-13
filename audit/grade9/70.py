origin(0,0)
level='Daggett'
masonry(brick)
bronze=mat('Olive bronze',(.067,.061,.038),.35,.48)
for ob in list(asset.all_objects):
 if ob.type=='FONT' and 'SMITH HALL' in ob.data.body:remove(ob)
 elif ob.name=='Red brown brick':masonry(ob.data.materials[0])
 elif ob.name=='Seat upholstery':
  M=ob.matrix_world;inv=M.inverted()
  for v in ob.data.vertices:
   p=M@v.co
   if -304.26<p.x< -304.11 and -429<p.y< -414 and p.z<2.11:p.x+=.73;v.co=inv@p
for l,r in [(-285.62,-269.22),(-265.64,-249.24)]:
 for z,h in [(1.4,.08),(1.68,.1)]:B('String course',(l+r)/2,-411.526,z,r-l,.154,h,stone)
 for j in range(int((r-l)/.094)):B('Soldier',l+.047+j*.094,-411.545,1.535,.087,.089,.184,coral)
for x in [-285.3,-278.5,-269.7,-265.1,-256.5,-249.5]:
 for z,h,w,d in [(8.175,.09,.543,.325),(8.547,.174,.62,.366),(8.641,.034,.689,.431),(1.685,.106,.551,.328)]:
  B('Pilaster capital',x,-411.483,z,w,d,h,stone)
 for k in range(5):B('Soldier frieze',x+.092*(k-2),-411.378,8.34,.084,.092,.238,coral)
for x in [-283.37,-280.42,-276.72,-273.77,-270.825,-264.22,-261.27,-258.325,-254.625,-251.675]:
 B('Spandrel',x,-411.641,3.811,1.525,.041,.664,bronze)
 for z in [2.59,3.475,6.8]:B('Check rail',x,-411.642,z,1.548,.083,.061,bronze)
 B('Sill',x,-411.471,1.678,1.667,.216,.113,stone)
 B('Kerf',x,-411.405,1.619,1.642,.032,.017,frame)
for x in [-268.167,-266.693]:B('Tripartite mullion',x,-411.618,6.51,.113,.179,3.241,bronze)
for y in [-411.55,-432.91]:
 B('Frieze',-267.43,y,8.871,36.45,.139,.448,bronze)
 sy=1 if y>-420 else -1
 B('Soffit',-267.43,y+sy*.427,9.079,38.49,1.14,.079,dark)
 B('Gutter',-267.43,y+sy*.99,9.089,38.47,.157,.163,bronze)
for x in [-278.52,-256.46]:
 rod('Rain leader',(x,-411.274,.36),(x,-411.274,8.49),.071,bronze)
 rod('Gooseneck',(x,-411.274,8.49),(x,-410.565,8.917),.071,bronze)
 rod('Outlet',(x,-410.565,8.917),(x,-410.565,9.1),.072,bronze)
 for z in [.67,2.72,4.81,6.88,8.41]:
  disk('Pipe strap',x,-411.274,z,.082,.052,steel)
  B('Bracket',x,-411.369,z,.059,.145,.048,bronze)
for z,h,w,y in [(4.135,.085,3.72,-410.938),(4.22,.054,3.68,-410.912),(4.588,.082,3.795,-410.871),(4.712,.06,3.974,-410.842),(4.846,.079,4.14,-410.773)]:B('Entablature',-267.43,y,z,w,.247,h,stone)
B('Frieze panel',-267.43,-410.882,4.401,3.56,.149,.332,stone)
label('S M I T H   H A L L',-267.43,-410.783,4.405,.216,bronze,pi)
for x in [-269.029,-265.83]:
 B('Pilaster',x,-411.002,2.571,.276,.159,2.943,stone)
 for z,h,w in [(.991,.299,.47),(1.189,.092,.416),(3.849,.107,.422),(3.997,.172,.52)]:B('Abacus',x,-411.016,z,w,.31,h,stone)
level='Wings'
for l,r in [(-305.7,-285.62),(-249.24,-229.44)]:
 for z,h,d,m in [(5.4,.1,.143,stone),(5.65,.1,.143,stone),(5.96,.088,.228,bronze),(1.677,.106,.16,stone)]:
  for y in [-403.285,-439.16]:B('Belt',(l+r)/2,y,z,r-l+.186,d,h,m)
  for x in [l-.151,r+.151]:B('Return',x,-421.21,z,d,35.95,h,m)
for x in [-303.405,-300.345,-297.30,-294.25,-291.2,-246.94,-243.89,-240.835,-237.79,-234.74]:
 B('Infill',x,-403.325,3.613,1.622,.064,1.008,cream)
 for z in [3.108,4.11]:B('Frame',x,-403.269,z,1.678,.085,.057,bronze)
 if x in [-291.2,-243.89,-237.79,-300.345]:
  B('Shade',x,-403.535,2.484,1.606,.027,1.301,linen)
  B('Hem',x,-403.514,1.841,1.605,.038,.027,steel)
for y in [-421.82,-421.28]:
 B('Aisle trim',-298.54,y,.991,11.33,.04,.032,gold)
level='108'
for y in [-426.05,-417.12]:
 B('Case',-304.585,y,4.212,.259,3.036,.207,steel)
 B('Border',-304.557,y,3.204,.066,2.91,1.824,frame)
 B('Screen',-304.511,y,3.204,.031,2.801,1.728,linen)
 B('Pull rail',-304.536,y,2.291,.115,2.96,.067,steel)
 B('Slide bar',-304.486,y,3.731,.019,2.713,.245,navy)
 label('PURDUE     /     SMTH 108',-304.461,y,3.73,.136,linen,pi/2)
 for k in range(8):
  h=.252+.065*((5*k)%9)
  B('Slide chart',-304.484,y-.981+.283*k,2.568+h/2,.017,.176,h,teal if k%2 else gold)
for y in [-425.42,-417.55]:
 rod('Projector stem',(-298,y,4.02),(-298,y,4.61),.043,steel)
 B('Projector',-298,y,3.98,.464,.625,.172,white)
 rod('Lens',(-298.229,y,3.98),(-298.306,y,3.98),.069,vision)
 for j in range(9):B('Vent',-297.76,y-.223+.05*j,3.986,.017,.022,.097,frame)
for x,y,z in [(-302,-421.6,4.18),(-291,-469,3.54),(-266,-443,3.54)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=95;data.shadow_soft_size=.58
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,z)
views.extend([[[-256.0, -388.0, 3], [-267.0, -412.0, 5], 32], [[-293.41, -421.53, 3.46], [-305.0, -421.66, 2.29], 19], [[-294.92, -472.91, 2.49], [-288.0, -469.0, 2.01], 18], [[-266.83, -445.74, 2.54], [-260.0, -442.0, 2.2], 19]])
view((-271,-399,2.6),(-267.46,-411.43,4.112),28)
view((-297.72,-421.48,2.48),(-304.61,-421.52,2.53),17)
view((-240,-379,4.71),(-242.44,-405.61,3.65),34)
# Match the eastern limit of FID 249 without moving the main block.
def east(x):
 if x<=-249.08:return x
 if x>=-229.44:return x-4.36
 return -249.08+(x+249.08)*15.28/19.64
for ob in list(asset.all_objects):
 if 'Enamel sign' in ob.name:remove(ob);continue
 if ob.type=='FONT':ob.location.x=east(ob.location.x)
 if ob.type!='MESH':continue
 M=ob.matrix_world;inv=M.inverted()
 for v in ob.data.vertices:
  p=M@v.co
  if p.x> -249.08:p.x=east(p.x)
  if -270.05<p.x< -264.8 and p.y> -411.5 and ('Cast urn' in ob.name or 'Botanical' in ob.name):p.z+=.563
  v.co=inv@p
for (lev,n,m),(vs,fs) in batch.items():vs[:]=[(east(x),y,z) for x,y,z in vs]
level='Forecourt'
B('Terrace',-267.43,-410.633,.308,4.91,2.168,.616,stone)
for k in range(4):
 B('Step',-267.43,-411.423+.307*k,.875-.098*k,2.16,.323,.19,stone)
 B('Nosing',-267.43,-411.258+.307*k,.945-.098*k,2.18,.037,.043,cream)
for k in range(4):B('Forecourt steps',-267.43,-409.407+.353*k,(4-k)*.0616,3.83,.36,(4-k)*.1232,stone)
for x in [-268.284,-266.575]:
 rod('Pull',(x,-412.371,1.86),(x,-412.371,2.629),.031,bronze)
 for z in [1.889,2.603]:rod('Backplate',(x,-412.39,z),(x,-412.52,z),.029,bronze)
for y in [-476,-470,-464,-458,-452,-446,-441]:
 for x in [-291.817,-291.282,-290.75,-290.201]:
  B('Drawer trim',x,y-.358,1.38,.482,.041,.742,teal)
  for j in range(3):
   B('Drawer front',x,y-.388,1.154+j*.232,.461,.036,.219,blue)
   B('Handle',x,y-.43,1.217+j*.232,.21,.041,.022,steel)
 for k in range(5):
  B('Binder',-291.54+.086*k,y+.174,2.056,.079,.265,.347,[navy,wood,cream][k%3])
  B('Index',-291.54+.086*k,y+.036,2.14,.059,.016,.072,linen)
view((-245,-384,3.41),(-242,-404,3.23),29)
# S17b describes converted rooms, not operating dairy equipment.
for ob in list(asset.all_objects):
 if ob.name.split('.')[0] in ['Steel vat','Band','Lid','Line','Header','Supply','Return'] or ob.name.startswith(('Fitout Detail Dial','Fitout Detail Gauge','DAIRY')):remove(ob)
storey('Former creamery',.95,3.05)
for y in [-448,-444,-440,-436]:
 for x in [-264.35,-258.36]:
  table(x,y,1.14,2.34,stone)
  for dy in [-.594,.594]:
   study(x-.11,y+dy,1.767,-pi/2)
   chair(x-.936,y+dy,pi/2,teal)
   B('Cable port',x+.436,y+dy,1.776,.133,.185,.016,frame)
  B('Spine',x+.388,y,1.953,.059,2.31,.393,blue)
  for j in range(3):
   B('Outlet',x+.347,y+(j-1)*.68,1.939,.04,.24,.116,white)
   for d in [-.057,.057]:B('Insert',x+.323,y+(j-1)*.68+d,1.94,.013,.064,.071,frame)
for y in [-447,-443,-439]:
 B('Cabinet',-261,y,1.373,2.19,.71,.842,blue)
 for j in range(4):
  x=-261.815+j*.543
  B('Panel',x,y-.374,1.394,.523,.035,.733,teal)
  B('Pull',x,y-.407,1.635,.231,.04,.028,steel)
  B('Box',x,y,2.016,.462,.61,.267,[linen,blue][j%2])
  B('Tab',x,y-.311,2.02,.182,.022,.083,white)
for y in [-446.14,-442.14,-438.14]:
 for l,r in [(-265.36,-262.76),(-261.61,-256.77)]:
  block('Dado',l,r,y-.058,y+.058,.951,1.95,cream)
  block('Clerestory',l,r,y-.027,y+.027,1.95,3.365,glass)
  for k in range(4):B('Stile',l+(r-l)*k/3,y,2.647,.064,.135,1.466,steel)
 for z in [1.943,3.331]:
  for x,w in [(-264.06,2.61),(-259.19,4.848)]:B('Trim',x,y,z,w,.154,.061,wood)
 B('Header',-261.06,y,3.591,8.6,.14,.458,cream)
view((-265.476,-442.49,2.64),(-259.62,-444.28,2.13),18)
