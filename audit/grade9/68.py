origin(0,0)
level='Apparel'
for ob in list(asset.all_objects):
 n=ob.name
 if n.startswith(('Refinement Craft Sleeve','Refinement Craft Cuff','Refinement Craft Collar','Refinement Craft Hem stripe')):remove(ob);continue
 if n.startswith(('folded apparel','r03 folded apparel','r03 checkout counter','r03 register screen')):soften(ob,.018)
 if not n.startswith(('hanging sweatshirt','r03 shirt')):continue
 l,r,b,t,z,h=boxbounds(ob);x=(l+r)/2;y=(b+t)/2
 m=ob.data.materials[0];high=n.startswith('hanging')
 remove(ob)
 # Rounded cross sections through the waistband, body, shoulders and neck.
 vs=[];fs=[]
 for j,(w,d,u) in enumerate([(.222,.039,0),(.232,.042,.084),(.245,.048,.19),(.248,.057,.72),(.26,.049,.83),(.234,.043,.9),(.091,.032,1)]):
  for k in range(16):
   a1=k*pi/8
   vs.append((x+d*cos(a1)+.005*cos(a1*5),y+w*sin(a1),z+u*(h-z)))
   if j:
    q=16*j+k;p=16*j+(k+1)%16;fs.append((q-16,p-16,p,q))
 fs.extend([tuple(range(15,-1,-1)),tuple(range(96,112))])
 shirt=mesh('Hanging knitwear',vs,fs,m,i)
 for f in shirt.data.polygons:f.use_smooth=True
 for s in (-1,1):
  p=(x,y+s*.209,h-.094);q=(x,y+s*.326,h-(.439 if high else .24))
  rod('Sleeve',p,q,.071,m,i,12)
  rod('Rib knit cuff',q,(x,q[1]+s*.012,q[2]-.036),.073,gold,i,12)
  rod('Hanger wire',(x,y,h+.095),(x,y+s*.216,h-.068),.009,steel,i)
  for dz in (.032,.067):B('Varsity stripe',x+s*.044,y,z+dz,.013,.346,.016,cream)
  label('P',x+s*.069,y,h-.224,.142,linen if m!=linen else frame,s*pi/2)
 disk('Knit collar',x,y,h,.063,.034,frame,i)
 if high:rod('Rail hook',(x,y,h+.091),(x,y,1.66),.011,steel,i)
level='Checkout'
for x in (-7.5,-6.3,-5.1):
 B('Till display',x,-7.944,1.462,.388,.022,.265,navy)
 label('UNIVERSITY BOOK STORE',x,-7.96,1.545,.022,linen)
 for k in range(5):B('Basket',x-.041,-7.961,1.48-k*.023,.216-.014*k,.008,.009,cream)
 B('Receipt printer',x-.33,-8.12,1.245,.217,.222,.154,frame)
 B('Paper',x-.33,-8.13,1.335,.164,.053,.04,white)
 B('Scanner',x,-8.231,1.184,.25,.204,.028,steel)
 B('Red lens',x,-8.231,1.202,.188,.121,.012,wine)
for j in range(33):B('Oak slat',-8.08+.111*j,-8.459,.588,.057,.041,.884,dark)
B('Cash wrap fascia',-6.29,-8.501,.648,2.48,.062,.49,frame)
label('UNIVERSITY BOOK STORE',-6.29,-8.536,.648,.144,gold)
level='Stockroom'
study(8.62,4.12,3.96)
books(7.82,4.21,3.96)
for j in range(3):
 x=7+j*1.22
 for k in range(5):
  z=3.61+.418*k
  B('Stock shelf',x,-5.4,z,1.212,.676,.052,steel)
  for s in (-1,1):
   B('Carton',x+s*.278,-5.4,z+.184,.499,.587,.312,wood)
   B('Tape',x+s*.278,-5.4,z+.344,.052,.597,.012,linen)
   B('Stock slip',x+s*.278,-5.101,z+.177,.197,.014,.114,white)
 for s in (-1,1):
  for t in (-1,1):B('Angle stock',x+s*.581,-5.4+t*.32,4.518,.045,.048,2.135,frame)
for x,y,z,w in [(8,4,6,237),(8,-4.1,6,275),(12,1,6,185),(-6.36,-8,3.23,136),(-10,-4,3.27,132)]:
 bulb=bpy.data.lights.new('Retail fill','POINT');bulb.energy=w;bulb.shadow_soft_size=1.;bulb.color=(1,.95,.86)
 ob=bpy.data.objects.new('Pendant diffuser retail',bulb);i.objects.link(ob);ob.location=(x,y,z);ob.visible_glossy=False
views.extend(json.load(open(folder.parent/'five/68.json'))['views'][2:])
view((-6,-11.16,1.57),(-6.47,-8,1.12),25)
view((-9.3,-10.19,1.33),(-11.22,-8.98,1.19),33)
view((10.11,1.94,5.02),(7.64,4.49,4.32),22)
view((9.83,-1.27,5.12),(7.78,-5.27,4.42),23)
views[0]=[[-41,-29,5.6],[-13,1,4],26]
for x in (-3,1.5):
 for y in (4,9.5,14):
  bulb=bpy.data.lights.new('Books aisle wash','POINT');bulb.energy=218;bulb.shadow_soft_size=1.15;bulb.color=(1,.941,.85)
  ob=bpy.data.objects.new('Pendant diffuser stacks',bulb);i.objects.link(ob);ob.location=(x,y,3.27);ob.visible_glossy=False
