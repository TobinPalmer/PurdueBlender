origin(0,0)
level='Fowler clapboard'
# Model the lip on each unobstructed lap, following the source wall segments.
for ob in list(asset.all_objects):
 if not ob.name.startswith(('West lap siding','East lap siding','Main south upper','Main north upper','Vestibule street wall','Vestibule west return','Vestibule east return','Rear west return','Rear east return','Rear north wall')):continue
 side=ob.name.lower()
 for j in range(0,len(ob.data.vertices),8):
  pts=[ob.matrix_world@v.co for v in ob.data.vertices[j:j+8]]
  l,r,b,t,low,high=[fn(p[k] for p in pts) for k in range(3) for fn in [min,max]]
  for k in range(8,63):
   z=k*.1+.021
   if not low<z<high:continue
   if 'west' in side or 'east' in side:
    B('Lap',l-.005 if 'west' in side else r+.005,(b+t)/2,z,.017,t-b,.015,ob.active_material)
   else:B('Lap',(l+r)/2,t+.005 if 'north' in side else b-.005,z,r-l,.017,.015,ob.active_material)
for x in [-4.16,4.16]:
 for y in [-7.75,-5.85,3.65]:
  z=3.39 if y< -7 else 6.23
  B('Corner board',x,y,(.8+z)/2,.092,.143,z-.8,cream)
for y in [-6.264,4.067]:
 B('Fascia',0,y,6.31,9.1,.079,.105,white)
 B('Drip',0,y,6.361,9.11,.124,.029,steel)
for x in [-4.572,4.572]:B('Rake',x,-1.1,6.315,.073,10.41,.103,white)
for x in [-2.167,-1.735]:
 B('Liner',x,-.35,9.951,.218,.318,.091,stone)
 B('Opening',x,-.35,9.999,.173,.272,.013,frame)
level='Big room'
for j in range(25):B('V groove',3.901,-1.503+j*.2,2.295,.016,.007,2.39,stone)
B('Baseboard',3.893,.854,1.143,.039,4.999,.115,white)
for j in range(3):
 y=-.94+1.49*j
 B('Enamel',.194,y,2.553,.015,1.147,.854,white)
 B('Tray',.224,y,2.116,.105,1.157,.03,silver)
 for k in range(3):
  u=y-.39+k*.19
  rod('Marker',(.232,u,2.15),(.232,u+.144,2.15),.014,[teal,wine,navy][k])
for z,r,h,m in [(1.118,.229,.065,frame),(2.019,.019,1.783,gold),(2.924,.119,.083,gold),(2.996,.185,.069,linen),(3.05,.243,.048,light)]:
 disk('Torchiere',3.395,-1.145,z,r,h,m)
for z,r,m in [(-1.524,.187,frame),(-1.491,.163,white)]:
 rod('Wall clock',(1.731,z-.035,3.109),(1.731,z,3.109),r,m,N=36)
for j in range(12):
 t=pi*j/6
 B('Hour',1.731+.132*sin(t),-1.487,3.109+.132*cos(t),.016,.011,.016,frame)
for t,h in [(-1.05,.087),(1.43,.119)]:rod('Hand',(1.731,-1.479,3.109),(1.731+h*sin(t),-1.479,3.109+h*cos(t)),.008,frame)
for j in range(3):
 B('Console',1.72,-1.348,1.747+.091*j,.526,.262,.083,frame)
 B('Indicator',1.924,-1.211,1.747+.091*j,.039,.013,.016,light)
for j in range(10):B('Book',1.435+.062*j,-1.342,1.352,.057,.226,.324+.021*(j%3),[teal,wine,dark,ochre][j%4])
for x,y in [(3.51,.796),(3.51,2.031)]:
 B('Pillow',x,y,1.76,.234,.366,.387,sage if y>1 else navy)
level='Fellowship'
for x in [-3.087,-2.718,-2.45]:
 B('Raised panel',x,2.914,1.53,.235,.052,.705,wood)
 B('Inset',x,2.883,1.53,.191,.015,.63,cream)
 B('Pull',x,2.86,1.795,.107,.043,.022,steel)
for x in [-2.668,-2.456]:
 disk('Jar',x,3.236,2.144,.081,.22,teal if x<-2.5 else white)
 disk('Lid',x,3.236,2.273,.088,.035,wood)
for x in [-2.816,-1.442]:
 for y in [1.653,2.11]:
  B('Place mat',x,y,1.868,.379,.317,.01,sage)
  disk('Plate',x,y,1.884,.128,.018,white)
  disk('Dish',x,y,1.896,.104,.009,linen)
for x in [-3.47,-3,-2.53,-2.06]:
 B('Kitchen door',x,5.205,1.503,.444,.051,.768,cream)
 B('Handle',x,5.162,1.824,.155,.057,.027,steel)
for x in [-3.14]:
 rod('Tap',(x,5.725,2),(x,5.725,2.325),.023,steel)
 rod('Spout',(x,5.725,2.325),(x,5.532,2.325),.023,steel)
views.extend([[[-10.4, -22.0, 2.3], [0.0, -1.3, 4.55], 36], [[-3.33, 0.1, 2.63], [-1.89, 2.77, 2.3], 17], [[1.02, 3.1, 2.61], [2.22, -0.16, 2.24], 16], [[-0.51, -1.93, 5.48], [-2.75, -4.27, 4.83], 17]])
view((10.42,-14,3.7),(.28,-4.32,3.62),31)
view((-10,9.88,4.2),(-1,3.7,3.69),27)
view((3.32,2.894,2.68),(1.669,-1.052,2.19),20)
view((-.446,4.06,2.613),(-2.738,5.589,2.016),17)
for x,y,z in [(-1.225,5.217,1.08),(-1.625,2.737,3.92)]:
 B('Freezer seal',x,y,z+1.211,.582,.017,.034,steel)
 for h,d in [(.864,.546),(1.444,.281)]:
  B('Fridge handle',x-.217,y-.047,z+h,.038,.084,d,steel)
for j in range(3):
 x=-2.718+j*.371
 B('Cupboard',x,5.634,2.917,.361,.329,.758,wood)
 B('Shaker',x,5.457,2.917,.327,.042,.727,cream)
 B('Pull',x-.109,5.413,2.703,.023,.059,.147,steel)
 disk('Canister',x,5.465,2.121,.109,.232,[sage,teal,linen][j])
 disk('Sealed lid',x,5.465,2.249,.119,.029,dark)
B('Work light',-2.336,5.578,2.525,1.066,.168,.039,light)
for x,y,z in [(-2.31,4.956,3.188),(2.262,1.176,3.286),(-1.8,-3.33,5.932)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=38;data.shadow_soft_size=.44
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(x,y,z)
# Line the interior face of the exterior clapboard walls without covering openings.
for ob in list(asset.all_objects):
 if not ob.name.startswith(('West lap siding','East lap siding','Main south upper','Main north upper','Rear west return','Rear east return','Rear north wall')):continue
 side=ob.name.lower()
 for j in range(0,len(ob.data.vertices),8):
  pts=[ob.matrix_world@v.co for v in ob.data.vertices[j:j+8]]
  l,r,b,t,low,high=[fn(p[k] for p in pts) for k in range(3) for fn in [min,max]]
  for h0,h1 in [(1.08,3.5),(3.92,6.21)]:
   h0=max(low,h0);h1=min(high,h1)
   if h1<=h0:continue
   if 'west' in side or 'east' in side:
    x=r+.003 if 'west' in side else l-.003
    B('Lining',x,(b+t)/2,(h0+h1)/2,.006,t-b,h1-h0,cream)
    if h0==3.92:B('Base',x,(b+t)/2,3.975,.034,t-b,.109,white)
   else:
    y=b-.003 if 'north' in side else t+.003
    B('Lining',(l+r)/2,y,(h0+h1)/2,r-l,.006,h1-h0,cream)
    if h0==3.92:B('Base',(l+r)/2,y,3.975,r-l,.04,.109,white)
B('Carpet',-2.13,-3.172,3.937,2.574,1.933,.024,blue)
for y in [-3.99,-2.35]:B('Border',-2.13,y,3.953,2.456,.051,.009,linen)
for k in range(3):
 B('Shelf',-0.655,-5.404,4.153+k*.462,1.204,.308,.057,wood)
 for j in range(12):
  h=.24+.06*((j+k)%3)
  B('Volume',-1.156+j*.092,-5.369,4.183+k*.462+h/2,.084,.195,h,[sage,navy,wine,ochre,linen][(j+k)%5])
for x in [-1.257,-.053]:B('End',x,-5.404,4.734,.062,.308,1.629,wood)
B('Shelf',-0.655,-5.404,5.531,1.204,.308,.057,wood)
view((-3.19,-2.18,5.36),(-1.29,-5.16,4.913),22)
