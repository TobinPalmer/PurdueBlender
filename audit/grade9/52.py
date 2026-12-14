origin(0,0)
level='UC114'
for ob in list(asset.all_objects):
 if ob.name.startswith(('Connector |','East Wing F2 |')) and ob.name.endswith('fabric'):soften(ob,.022)
for x in (-25.82,-12.27):
 B('Capture mount',x,-11.31,7.83,.31,.31,.084,frame)
 disk('PTZ swivel',x,-11.31,7.711,.114,.169,steel)
 B('Housing',x,-11.31,7.58,.24,.21,.191,frame)
 rod('Lens',(x,-11.22,7.58),(x,-11.129,7.58),.071,vision)
for x in (-23.58,-14.4):
 B('AV tower',x,14.64,4.97,.195,.26,4.86,dark)
 for j in range(6):B('Speaker array',x,14.445,5.22+.332*j,.374,.296,.318,frame)
 B('Bracket',x,14.665,7.564,.326,.48,.141,steel)
B('Screen case',-18.99,14.878,7.727,9.53,.31,.215,linen)
for x in (-21.84,-16.12):B('Screen drop',x,14.879,8.39,.033,.044,1.22,steel)
for k in range(13):B('Lectern slat',-13.82+.07*k,12.827,1.89,.045,.046,.852,wood)
B('Inset',-13.4,12.795,1.99,.642,.045,.256,navy)
label('UC 114',-13.4,12.756,1.99,.132,gold)
rod('Camera mast',(-13.02,13.47,2.46),(-13.02,13.47,2.87),.023,frame)
rod('Document arm',(-13.02,13.47,2.87),(-13.22,13.26,2.91),.024,steel)
B('Imager',-13.22,13.26,2.883,.117,.107,.066,frame)
storey('Fireside',.45,3.31)
B('Mantel painting',-.5,14.306,2.167,1.293,.074,.798,frame)
for j,m in enumerate([navy,blue,moss,ochre]):
 B('Landscape',-.5,14.248-.008*j,2.165-j*.086,1.195,.023,.707-.172*j,m)
for x in (-1.312,.316):
 disk('Sconce base',x,14.29,1.631,.068,.121,gold)
 disk('Sconce',x,14.29,1.798,.081,.21,light)
for x in [-1.12,.12]:B('Fire surround',x,14.382,.978,.067,.098,.848,frame)
for j in range(13):B('Grate',-1.036+j*.089,14.28,.726,.028,.165,.268,frame)
for x,w in [(-2.77,1.99),(1.62,1.79)]:
 y=12.57 if x<0 else 10.33
 for j in (-1,0,1):
  B('Upholstery',x+j*w/3,y,.974,w/3-.023,.653,.095,rug)
  B('Upholstery',x+j*w/3,y+.283,1.223,w/3-.027,.135,.423,linen)
 for j in (-1,1):B('Pillow',x+j*w*.364,y+.13,1.193,.361,.179,.365,teal if j<0 else wine,j*.193)
for x in (-4.29,3.34):
 B('End table',x,12.64,1.074,.62,.618,.061,wood)
 for dx in (-.244,.244):
  for dy in (-.242,.242):B('Leg',x+dx,12.64+dy,.759,.045,.045,.617,dark)
 disk('Lamp',x,12.64,1.324,.037,.452,steel)
 disk('Lamp base',x,12.64,1.129,.143,.05,frame)
 disk('Shade',x,12.64,1.641,.195,.274,linen)
 disk('Diffuser',x,12.64,1.5,.18,.016,light)
storey('Chapel',1.68,3.75)
B('Projection case',12.59,5.132,4.57,3.88,.181,.15,linen)
B('Projection',12.59,5.117,3.54,3.59,.062,1.99,frame)
B('Image',12.59,5.076,3.54,3.45,.027,1.86,navy)
label('184    /    STUDIO',12.59,5.037,3.81,.281,linen)
for j in range(14):B('Waveform',11.43+j*.177,5.034,3.293,.113,.021,.38+.25*sin(j*.827),gold)
for y in [-7.69,-5.3,-2.935,-.535,1.82,4.14]:
 for x in [10.19,15.06]:
  B('Corbel',x,y,4.77,.614,.206,.196,wood)
  rod('Brace',(x+(.192 if x>12 else -.192),y,4.24),(x+(-.442 if x>12 else .442),y,4.9),.073,dark)
storey('Upper offices',5.65,3.68)
for x in [11.91,19.68]:
 for y in [-5.91,-3.19,1.55,4.36]:
  panel(x,y,1.62)
  B('Task light',x-.532,y+.18,6.669,.031,.032,.454,gold)
  B('Lamp foot',x-.532,y+.18,6.461,.18,.165,.042,frame)
  B('Lamp head',x-.453,y+.18,6.902,.234,.119,.053,navy)
  B('Light',x-.453,y+.18,6.869,.218,.106,.012,light)
for x in (11.41,20.61):
 pendant(x,-10.64,1.19)
for y in (-7.53,-3.88,2.61):sideart(15.565,y,7.193,1.468,1.229)
for x,y,z,power in [(-1,12,2.68,71),(12.91,1,4.36,195),(13.61,-6,4.26,115),(11.85,-4.1,8.52,81),(16.48,-2.33,8.41,58),(16,-11,8.62,240)]:
 bulb=bpy.data.lights.new('Room light','POINT');bulb.energy=power;bulb.shadow_soft_size=.945;bulb.color=(1,.9,.76)
 ob=bpy.data.objects.new('Pendant diffuser UC',bulb);i.objects.link(ob);ob.location=(x,y,z);ob.visible_glossy=False
views.extend([[[-34, -39, 6], [-19, -18, 7.9], 29], [[-19.0, -10.36, 4.45], [-18.99, 14.6, 5.8], 26], [[-3.6, 8.78, 2.04], [-0.51, 13.74, 1.72], 20], [[13.71, -7.85, 3.43], [12.95, 4.59, 2.84], 23]])
view((10.46,-7.84,7.13),(12.36,-3.23,6.86),21)
view((16.32,-7.86,7.22),(16.38,1.63,7.21),21)
view((-16.42,10.65,2.97),(-13.37,13.07,2.39),29)
view((-19.18,-15.73,9.04),(-19.15,8.1,4.97),21)
level='Sanctuary lighting'
for x in (-23.82,-14.39):
 for y in (-8.15,-2.95,2.5,7.93,12.34):
  bulb=bpy.data.lights.new('Chandelier pool','POINT');bulb.energy=148;bulb.shadow_soft_size=.81;bulb.color=(1,.884,.708)
  ob=bpy.data.objects.new('Pendant diffuser nave',bulb);i.objects.link(ob);ob.location=(x,y,6.73 if y<10 else 5.56);ob.visible_glossy=False
for y in (-5.53,-1.37,3.18):
 B('Linear case',16.46,y,9.021,.318,1.73,.107,white)
 B('Lens',16.46,y,8.954,.237,1.67,.039,light)
for x in [11.96,19.73]:
 for y in [-1.126 if x>15 else -1.72]:
  art(x,y,7.25,2.28,1.22)
for z in (5.779,6.693):
 for y,l in [(-7.56,1.92),(-2.976,4.95),(3,4.7)]:B('Oak trim',15.543,y,z,.052,l,.097,dark)
view((-19.03,10.64,3.32),(-18.8,-10.97,6),23)
