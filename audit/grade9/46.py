# Same V19 origin and north-wing tangent as the original Triangle builder.
origin((-86.9172373617497+86.9137)*111412.84*cos(math.radians(40.4274)),(40.4253064718938-40.4274)*111040,math.degrees(math.atan2((40.4255554190281-40.4255623586843)*111040,(-86.9168208115417+86.9171632044321)*111412.84*cos(math.radians(40.4274)))))
level='Triangle'
for ob in asset.all_objects:
 if ob.type=='MESH' and '2026 main lounge' in ob.name:
  if ob.name.endswith('sofa'):soften(ob,.047);ob.modifiers[-1].use_clamp_overlap=False
  if ob.name.endswith('piano'):soften(ob,.008)
# Composite photographs modeled as mats, mounts and portrait silhouettes.
def composite(x,y,z,w):
 for dep,width,h,m in [(0,w,1.04,dark),(-.038,w-.07,.97,gold),(-.058,w-.094,.944,linen)]:
  B('Composite frame',x,y+dep,z,width,.036,h,m)
 for j in range(5):
  for k in range(12):
   if 1<=j<=3 and 3<=k<=8:continue
   u=x+(k-5.5)*(w-.19)/12;v=z+(j-2)*.168
   B('Mat',u,y-.085,v,.099,.012,.126,stone)
   B('Portrait',u,y-.094,v-.024,.073,.009,.059,navy)
   rod('Portrait', (u,y-.104,v+.019),(u,y-.092,v+.019),.025,dark)
 label('TRIANGLE',x,y-.105,z+.06,.136,frame)
 label('PURDUE   CHAPTER',x,y-.106,z-.085,.077,dark)
for x in [2.33,4.23]:composite(x,9.195,3.065,1.731)
for k in range(8):
 y=4.728+k*.34
 B('Mantel trim',.834,y,2.61,.053,.314,.089,dark)
for y in [5.224,6.668]:
 B('Glass pull',.693,y,2.044,.036,.028,.247,gold)
 for z in [1.954,2.134]:B('Stud',.664,y,z,.063,.028,.03,gold)
for k in range(10):
 y=5.189+k*.165
 rod('Fire grate',(.667,y,1.618),(.722,y,1.804),.014,frame)
for k in range(4):
 y=7.437+.383*k
 B('Bench cushion',.713,y,1.689,.54,.37,.151,linen)
for k in range(5):
 for j in range(4):
  y=4.245+.104*j;z=1.457+k*.448
  rod('Birch',(.568,y,z),(.71,y,z),.051,linen)
  rod('Bark ring',(.71,y,z),(.716,y,z),.037,wood)
for x,y in [(1.97,6.679),(2.06,4.447),(5.555,6.537)]:
 storey('Lounge',1.23,3.47);chair(x,y,pi/2 if x>3 else -pi/2,navy)
# Walnut chess table facing the hearth
cx,cy=4.074,5.58
disk('Foot',cx,cy,1.292,.434,.125,dark)
disk('Drum',cx,cy,1.55,.406,.53,wood)
for k in range(30):
 ang=k*pi/15
 disk('Reed',cx+.411*cos(ang),cy+.411*sin(ang),1.552,.016,.473,dark)
disk('Top',cx,cy,1.834,.573,.074,dark)
B('Board',cx,cy,1.897,.631,.631,.054,wood)
for j in range(8):
 for k in range(8):
  x=cx+(j-3.5)*.072;y=cy+(k-3.5)*.072
  B('Check',x,y,1.929,.072,.072,.009,dark if (j+k)%2 else linen)
  if k in (0,1,6,7):
   m=gold if k<2 else frame;h=.048 if k in (1,6) else [.071,.079,.085,.101,.11,.085,.079,.071][j]
   disk('Piece',x,y,1.943,.024,.019,m)
   disk('Piece stem',x,y,1.945+h/2,.011,h,m)
   disk('Crown',x,y,1.946+h,.019,.024,m)
for y,sign in [(4.02,-1),(6.56,1)]:
 for k in [-1,0,1]:
  B('Upholstery',10.52+k*.675,y-sign*.194,1.619,.668,.577,.149,linen)
  B('Pillow',10.52+k*.675,y+sign*.02,1.866,.644,.206,.461,linen,.071*k*sign)
 for k in [-1,1]:B('Pillow',10.52+k*1.04,y-sign*.019,1.847,.38,.242,.383,ochre if k==sign else blue,.28*k)
for x,y in [(7.78,4.78),(13.1,4.77),(12.3,6.4)]:
 disk('Ottoman top',x,y,1.695,.527,.064,linen,i,40)
 disk('Welt',x,y,1.662,.542,.016,rug,i,40)
# Piano keyboard projects beyond the original solid shell.
B('Keybed',12.87,1.213,2.021,1.91,.286,.071,frame)
for k in range(52):
 x=11.966+.0354*k
 B('Key',x,1.209,2.076,.034,.234,.042,linen)
 if k%7 in [0,1,3,4,5] and k<51:B('Sharp',x+.017,1.261,2.119,.021,.134,.05,frame)
B('Music stand',12.88,1.702,2.519,.831,.046,.358,frame)
for t in [-1,1]:
 x=12.88+t*.191
 B('Music',x,1.671,2.52,.369,.022,.329,linen)
 for k in range(15):B('Staff',x,1.655,2.401+.016*k,.307,.008,.003,frame)
for k in [-1,0,1]:B('Pedal',12.88+.102*k,1.479,1.337,.057,.286,.038,gold)
B('Pedal lyre',12.88,1.628,1.694,.334,.084,.673,frame)
for j in range(16):B('Foyer slats',15.28+j*.084,16.318,1.445,.047,.062,.373,dark)
for j in range(25):B('Frieze',14.63+j*.102,15.939,3.901,.097,1.662,.043,wood if j%3 else dark)
for t in [-1,1]:
 rod('Halo',(15.91+t*.472,16.751,2.354),(15.91,16.751,3.319),.027,light)
B('Halo',15.91,16.754,2.351,.945,.037,.041,light)
for x in [5.8,9.85,13.7,17.06]:
 for y in [2.286,5.558]:B('Pendant ferrule',x,y,4.155,.098,.114,.075,gold)
for x in [2,4,6,8,10,12,14,16,18]:
 for y in [1.166,8.57]:
  z=4.618 if x>3 else 4.727
  disk('Spot rim',x,y,z,.079,.035,frame)
  disk('Lens',x,y,z-.022,.061,.021,light)
for z in [4.25,7.15]:
 storey(str(z),z,2.87)
 for x in [12.45,16.35,21.1,25.2,29.4,32.1]:
  for y in [18.1,25.4]:
   B('Throw',x,y+.546,z+.587,.973,.671,.071,teal if y<20 else wine)
   for j in range(3):B('Stitch',x,y+.671+j*.052,z+.628,.969,.017,.012,linen)
   B('Headboard',x,y-.941,z+.467,.977,.079,.92,wood)
   B('Pillow',x,y-.611,z+.704,.754,.349,.145,linen)
   for j in range(3):
    B('Drawer',x+.484,y-.61+j*.615,z+.211,.031,.595,.279,wood)
    B('Handle',x+.515,y-.61+j*.615,z+.216,.036,.135,.026,gold)
   panel(x,y+.54,1.11)
for z in [1.20]:
 storey('Dining',z,3.71)
 for x in [2.2,5.2,8.4]:
  for y in [10.83,13.15]:
   pendant(x,y,1.016,.318)
   for t in [-1,1]:
    disk('Setting',x,y+t*.251,1.991,.165,.026,white)
    disk('Plate rim',x,y+t*.251,2.009,.12,.013,stone)
    disk('Cup',x+.249,y+t*.221,2.052,.057,.147,teal)
view((48,-24,3.2),(18,12,3.9),29)
view((28,3,3),(17,14,2.87),22)
view((14.51,6,2.81),(2,6.57,2.62),23)
view((6.12,3.73,2.68),(.694,6.38,2.49),25)
view((5.41,6.437,2.663),(4.06,5.56,1.892),31)
view((7.43,7.184,2.69),(16.746,6.89,2.568),24)
view((15.853,13.87,2.72),(15.9,15.26,2.735),18)
view((10.15,1.012,2.87),(12.899,1.733,2.157),24)
view((10.61,12.39,2.787),(3,11.714,2.385),22)
view((14.64,20.49,5.77),(12.989,17.97,5.04),20)
# Additional natural wood casework in the sleeping rooms and workshop.
for z in [4.25,7.15]:
 for x in [12.45,16.35,21.1,25.2,29.4]:
  for y in [18.1,25.4]:
   study(x+1.01,y-.376,z+.779)
   for k in [-1,1]:
    B('Wardrobe stile',x+1.08+k*.282,y-1.218,z+1.091,.538,.491,2.181,wood)
    B('Wardrobe pull',x+1.08+k*.051,y-.942,z+1.151,.025,.055,.218,gold)
   books(x+1.39,y-.345,z+.779)
   B('Task lamp',x+.716,y-.403,z+1.014,.03,.032,.478,steel)
   B('Lamp hood',x+.716,y-.403,z+1.293,.156,.178,.085,teal)
for x in [2.19,3.35,4.51]:
 B('Drawer stack',x,18.205,.493,.753,.393,.701,steel)
 for j in range(4):
  B('Workshop drawers',x,17.991,.24+j*.155,.671,.044,.142,wine)
  B('Tool pull',x,17.958,.291+j*.155,.413,.042,.019,silver)
for x in [2.56,3.38,4.2]:
 B('Parts bins',x,18.302,1.014,.687,.329,.188,blue)
 for t in range(5):B('Dividers',x-.302+t*.151,18.296,1.117,.022,.314,.041,silver)
B('Strip fixture',3.33,17.45,3.115,2.64,.35,.082,light)
view((1.95,15.717,1.67),(3.5,18.231,.983),21)
# The original foyer badge sat behind the north bar masonry. Recess its
# backing into the lobby side of that partition and bring the badge forward.
moved=0
for ob in asset.all_objects:
 if '2026 main lounge' not in ob.name or ob.type!='MESH':continue
 inv=ob.matrix_world.inverted()
 for vert in ob.data.vertices:
  x,y,z=local(ob.matrix_world@vert.co)
  if 15.17<x<16.69 and ((ob.name.endswith('gold') and 16.69<y<16.79 and 2.29<z<3.37) or (ob.name.endswith('black') and 16.31<y<16.80 and 1.21<z<1.63)):
   vert.co=inv@Vector(xyz(x,y-1.49,z));moved+=1
assert moved>=40,moved
B('Foyer backing',15.91,15.338,2.536,1.47,.097,2.60,frame)
for j in range(22):
 B('Walnut slats',15.217+j*.066,15.276,2.65,.053,.022,1.985,wood)
