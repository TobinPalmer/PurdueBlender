origin(0,0)
level='Warren and Vawter'
for x,y,s in [(22.15,-13.41,-1),(21.83,70.92,1)]:
 z=1.21 if s<0 else 1.23
 for k in (-1,1):
  u=x+k*.353
  for v in (0,.57):
   B('Raised panel',u,y+s*.044,z+.35+v,.509,.059,.47,wood)
   B('Oak field',u,y+s*.084,z+.35+v,.42,.031,.38,dark)
  B('Door lite',u,y+s*.063,z+1.598,.477,.051,.745,vision)
  for j in [-1,0,1]:
   B('Lead came',u+.138*j,y+s*.103,z+1.598,.014,.032,.75,frame)
   B('Bar',u,y+s*.103,z+1.598+j*.183,.47,.033,.015,frame)
  B('Escutcheon',x+k*.105,y+s*.131,z+.971,.087,.062,.34,gold)
  B('Bronze pull',x+k*.105,y+s*.18,z+.971,.025,.039,.253,frame)
  B('Kick plate',u,y+s*.091,z+.069,.617,.027,.113,gold)
  for j in range(5):B('Jamb return',x+k*.978,y+s*.295,z+.26+j*.451,.392,.049,.012,rug)
  for j in range(2):
   B('Pier coping',x+k*2.336,y+s*(.86+j*1.264),1.67-.79*j,.514,1.227,.064,stone)
 for j in range(6):B('Tread edge',x,y+s*(.635+.421*j),z-.201*j,4.16,.078,.037,stone)
 for k in (-1,1):
  B('Plaque edge',x-2.398+.572*k,y+s*.325,z+1.84,.039,.056,.664,gold)
for x,y,z in [(23.9,-13.88,3.44),(23.58,71.41,3.46),(-41.77,-21.93,3.32),(-41.74,-26.73,3.32),(19.52,26.96,2.69),(19.52,30.66,2.69)]:
 for dx in [-.111,.111]:
  for dy in [-.111,.111]:B('Lantern cage',x+dx,y+dy,z,.023,.023,.419,frame)
 for h in (-.174,0,.174):
  for k in (-1,1):
   B('Lantern rib',x,y+k*.12,z+h,.254,.018,.017,frame)
   B('Lantern rib',x+k*.12,y,z+h,.018,.254,.017,frame)
level='Dining'
for j,x in enumerate((-12.8,-8,-3.2)):
 for k in range(4):
  u=x-.99+.66*k
  B('Serving pan',u,23.748,1.354,.583,.59,.124,steel)
  B('Pan insert',u,23.748,1.416,.511,.523,.025,frame)
  for m in range(3):
   for n in range(3):
    leafball(u+.151*(m-1),23.749+.151*(n-1),1.501,.091,[[ochre,wood,linen],[jade,coral,moss],[dark,coral,ochre]][j][(m+n+k)%3])
  B('Menu card',u,24.057,1.529,.312,.033,.185,navy)
  for m in range(3):B('Menu line',u,24.081,1.568-.04*m,.218-m*.039,.018,.012,linen)
 for u in [x-1.47,x+1.47]:
  B('Glazing standard',u,24.06,1.76,.053,.053,.94,frame)
  B('Top bracket',u,23.76,2.213,.064,.66,.05,frame)
 B('Glass canopy',x,23.78,2.243,3.06,.88,.037,glass)
 B('Strip light',x,23.72,2.199,2.81,.17,.049,light)
 for k in range(24):B('Fluted oak',x-1.54+.134*k,24.512,.819,.079,.036,.787,wood)
 B('Tray slide',x,24.689,1.169,3.41,.371,.046,steel)
 for k in (-1,1):B('Bracket',x+k*1.22,24.66,1.09,.069,.33,.128,frame)
for k in (-1,1):
 for j in range(6):
  y=27.06+j*.668
  B('Desk detail',15.3+k*.553,y,.902,.042,.051,.847,gold)
for y in (27.18,30.18):
 B('Terminal',15.51,y,1.451,.336,.314,.064,frame)
 B('Card reader',15.51,y,1.507,.245,.268,.048,teal)
 for j in range(3):B('Indicator',15.55,y+.06-.053*j,1.54,.077,.022,.023,light)
level='Study'
for ob in list(asset.all_objects):
 if ob.name!='Windsor_Interior_Furniture':continue
 for (x,y,z),w,d,ang in faces(ob):
  if abs(w-1.32)<.005 and abs(d-.56)<.005:
   u=x-.534*cos(ang)-.108*sin(ang);v=y-.534*sin(ang)+.108*cos(ang)
   B('Task base',u,v,z+.018,.193,.163,.035,frame,ang)
   B('Task neck',u,v,z+.245,.025,.025,.461,gold)
   B('Task shade',u+.024*cos(ang),v+.024*sin(ang),z+.485,.171,.149,.074,navy,ang)
   B('Task diffuser',u+.024*cos(ang),v+.024*sin(ang),z+.443,.264,.128,.017,light,ang)
  if abs(w-1.5)<.006 and abs(d-.9)<.006 and z<1.18:
   for k in (-1,1):
    B('Napkin',x+k*.42,y+k*.18,z+.009,.286,.26,.015,linen,ang)
    B('Flatware',x+k*.42,y+k*.18,z+.024,.026,.21,.017,steel,ang)
for x,y in [(-12.8,25.5),(-7,25.5),(-3,25.5),(6,31),(-5,31),(15.25,28.73)]:
 bulb=bpy.data.lights.new('Service pools','POINT');bulb.energy=122;bulb.shadow_soft_size=.91;bulb.color=(1,.91,.78)
 ob=bpy.data.objects.new('Pendant diffuser Windsor',bulb);i.objects.link(ob);ob.location=xyz(x,y,2.76);ob.visible_glossy=False
views.extend([[[10.47, 28.5, 2.05], [-4.0, 29.8, 2.2], 20], [[-4.2, 26.5, 2.13], [-10.85, 23.9, 1.72], 20], [[12.6, 23.8, 2.1], [17.5, 29.5, 1.7], 20], [[-46.42, -13.15, 6.04], [-48.1, -11.82, 5.5], 17]])
view((28,-36,6.1),(22,-13,7.7),29)
view((16,83,2.47),(21.82,71.15,3.82),31)
view((37,28.61,2.08),(16,28.63,3.7),25)
view((-10.58,26.16,1.96),(-8.57,23.83,1.63),24)
view((3.79,29.9,1.91),(-2.84,32.5,1.19),23)
level='Gallery'
for x in [-11.31,-7.11,-2.83,1.33,5.55]:
 accent=[navy,teal,wine][round(abs(x))%3]
 art(x,35.376,2.04,1.57,1.28)
 B('Picture light',x,35.205,2.791,1.11,.217,.077,gold)
 B('Lens',x,35.205,2.743,1.05,.193,.028,light)
for x in (-12.8,-8,-3.2):
 B('Menu frame',x,22.116,2.193,2.83,.084,1.27,dark)
 B('Menu',x,22.169,2.193,2.72,.047,1.17,navy)
 for k in (-1,1):
  for j in range(6):
   B('Item',x+.64*k,22.205,2.514-.12*j,.807-.073*(j%3),.013,.029,linen if j else gold)
   B('Price',x+.64*k-.514,22.205,2.514-.12*j,.107,.013,.029,gold)
for y in (27.56,29.88):
 for j in range(4):B('Welcome slats',15.849,y, .676+.13*j,.022,.83,.063,dark)
B('Desk plate',15.865,28.75,.889,.062,1.98,.533,navy)
label('WINDSOR',15.911,28.75,.896,.235,gold,pi/2)
for y in [27.61,29.88]:B('Guide',15.37,y,1.43,.326,.273,.018,navy)
view((18.34,27.24,1.91),(15.16,28.77,1.26),26)
view((6.12,30.02,2.04),(.51,35.4,1.82),25)
