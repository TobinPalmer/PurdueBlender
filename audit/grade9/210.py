origin(0,0,32.8)
level='David Ross'
wallbrick=next(o.data.materials[0] for o in asset.all_objects if o.name.startswith('L3 Letter wing'))
bronze=mat('Brown anodized',(.098,.054,.031),.46,.43)
# AEPi 2009 view: low flanking screened bays and projecting brick fins.
B('Letter coping',-9,-10.15,3.262,.446,3.61,.073,stone)
for y in [-12.945,-7.355]:
 B('Screen',-9,y,1.526,.127,2.091,3.032,bronze)
 B('Recessed screen',-9.086,y,1.731,.041,1.939,2.053,glass)
 for k in range(22):
  B('Mesh',-9.119,y-.902+k*.086,1.73,.018,.012,2.008,frame)
  B('Kickboard',-9.118,y-.902+k*.086,.362,.033,.064,.636,wood)
 for z in [.682,1.319,2.781]:B('Transom',-9.154,y,z,.126,2.064,.071,bronze)
 for k in range(4):B('Shingle',-9.142+k*.024,y,2.88+.081*k,.146,2.1,.095,roof)
 B('Cap',-9,y,3.212,.382,2.11,.065,bronze)
for y in [-14.01,-11.93,-8.37,-6.29]:
 B('Brick return',-9.132,y,1.635,.486,.23,3.27,wallbrick)
 B('Coping',-9.132,y,3.304,.534,.268,.068,stone)
B('Number plate',-9.217,-11.377,1.204,.067,.79,.326,bronze)
label('1051',-9.268,-11.377,1.206,.241,linen,-pi/2)
for signx in [-1,1]:
 x=signx*1.418
 for y,z in [(-18.943,.148),(-17.809,.59)]:
  B('Base',x,y,z+.019,.155,.137,.038,steel)
  rod('Stanchion',(x,y,z),(x,y,z+.917),.031,frame)
 for z in [.596,1.068]:rod('Rail',(x,-18.943,z),(x,-17.809,z+.442),.033,frame)
 for y in [-1,3,7]:
  B('Leader',signx*13.016,y,3.429,.154,.161,6.851,bronze)
  for z in [.51,3.07,5.83]:B('Pipe strap',signx*12.955,y,z,.262,.192,.059,steel)
  rod('Offset',(signx*13.016,y,6.81),(signx*13.179,y,6.988),.081,bronze)
 for y in [-2.48,1.52,5.52,9.52]:
  B('Window apron',signx*12.94,y,1.42,.276,2.193,.093,stone)
  for z in [4.37,7.49]:
   for off in [-.505,.505]:
    for dy in [-.313,.297]:B('AC divider',signx*13.476,y+off+dy,z,.033,.032,.32,steel)
    B('Drip cap',signx*13.263,y+off,z+.184,.528,.962,.044,steel)
 for y in [-7.07,-11.07,-15.07]:
  B('Wing apron',signx*5.4,y,1.421,.255,2.211,.095,stone)
for x in [-3,0,3]:
 for z in [4.37,7.49]:
  for off in [-.505,.505]:
   B('Drip cap',x+off,-18.003,z+.184,.959,.532,.044,steel)
   for dx in [-.313,.297]:B('AC divider',x+off+dx,-18.214,z,.032,.033,.32,steel)
# Dining, lounge and bed bay finishes are inferred.
storey(1,.59,3.12)
for x in [-8,-4,4,8]:
 for j in [-1,1]:
  for k in [-1,1]:
   u=x+j*.556;v=-1.92+k*.306
   disk('Dinner plate',u,v,1.424,.172,.022,linen)
   disk('Salad plate',u,v,1.445,.116,.019,white)
   for side in [-1,1]:B('Flatware',u+.211*side,v,1.423,.024,.203,.019,silver)
 for j in range(9):B('Acoustic baffle',x-.987+j*.247,-1.92,3.411,.076,2.83,.211,wood)
for x in [-12.524,12.524]:
 for y in [-.45,3.55,7.55]:
  B('Sound panel',x,y,2.092,.147,1.402,2.37,navy)
  for k in range(9):B('Slatted oak',x+(.082 if x<0 else -.082),y-.612+.153*k,2.094,.047,.059,2.371,wood)
for x in [-7,6]:
 for k in range(3):
  B('Journal',x+.425,5.951,1.12+k*.045,.34,.258,.044,[navy,wine,wood][k],k*.144)
for x in [-7,7]:
 for y in [2.03,9.89]:
  B('Perimeter beam',x,y,3.441,10.992,.128,.168,dark)
for j in [1,2]:
 z=.59+j*3.12
 storey(j+1,z,3.12)
 for x in [-9.8,-4.2,4.2,9.8,-2.58,2.58]:
  y=6.64 if abs(x)>3 else -12.74
  study(x-.28,y,z+.818,pi if y>0 else 0)
  B('Desk lamp',x-.612,y,z+1.102,.024,.031,.559,steel)
  B('Lamp arm',x-.494,y,z+1.373,.256,.085,.042,gold)
  B('LED',x-.46,y,z+1.348,.174,.055,.009,light)
  if y<0:continue
  for side in [-1,1]:
   u=x+side*1.29
   for k in range(5):B('Quilting',u,7.829+k*.09,z+.732,1.30,.023,.011,linen)
   B('Bed runner',u,8.014,z+.723,1.302,.511,.009,teal)
  for t in [-1,1]:B("Pinboard post",x+t*.726,6.274,z+.954,.056,.158,1.907,wood)
  for k in range(6):B('Felt pinboard',x-.67+.268*k,6.205,z+1.501,.253,.085,.784,blue if k%2 else navy)
  for k in range(4):B('Notes',x-.512+.268*k,6.251,z+1.438+.177*(k%2),.148,.012,.192,linen)
views.extend([[[-23.330208144455316, -37.63909387772759, 4], [-3.9599832004086264, -4.931382468687807, 5], 28], [[-3.6051162310525324, 0.05600857614314947, 2.14], [-9.675923696448969, 2.092008752490612, 1.8], 21], [[-7.079399797321568, -9.321056727092875, 2.1], [-2.495533277530354, -3.511739406724054, 1.7], 18], [[2.18579692397691, 7.499779450566068, 5.24], [-1.4047658365053723, 9.563818951892982, 4.8], 18]])
view((-20.72,-16.921,2.22),(-9,-10.21,1.836),32)
view((-21,-7.76,4.334),(-12.96,1.52,5.62),27)
view((-3.855,-23.425,1.982),(0,-17.713,2.132),24)
view((-10.97,-.281,2.214),(-7.45,-1.968,1.629),23)
view((-5.169,9.108,5.206),(-4.208,6.597,4.964),22)
# Flanking wing pictures faced into the exterior brick. Turn only these frames.
for ob in list(asset.all_objects):
 if ob.name.startswith(('Fitout Detail Gallery frame','Fitout Detail Art glass')):
  inv=ob.matrix_world.inverted()
  for v in ob.data.vertices:
   x,y,z=local(ob.matrix_world@v.co)
   if y<0:v.co=inv@Vector(xyz(x,-8.979-y,z))
 if ob.name.split('.')[0]=='Shade':
  l,r,b,t,low,high=boxbounds(ob)
  data=bpy.data.lights.new('Pendant diffuser','POINT')
  data.energy=62 if low<3 else 41
  data.color=(1,.837,.657);data.shadow_soft_size=.214
  lampob=bpy.data.objects.new('Pendant diffuser',data)
  asset.objects.link(lampob);lampob.location=xyz((l+r)/2,(b+t)/2,low-.09)
# Distinctive chapter display on back of stair enclosure.
B('Chapter panel',0,5.345,2.144,2.54,.122,1.58,navy)
label('ALPHA EPSILON PI',0,5.429,2.665,.176,gold,pi)
for k in range(10):
 for j in range(4):
  u=-1.035+k*.23;z=1.586+j*.251
  B('Mount',u,5.424,z,.162,.031,.194,linen)
  B('Portrait',u,5.447,z,.123,.02,.157,blue if (j+k)%3 else dark)
views[3]=[xyz(-6.453,7.26,5.192),xyz(-4.139,9.564,4.73),20]
view((3.7,9.754,2.113),(0,5.37,2.111),29)
