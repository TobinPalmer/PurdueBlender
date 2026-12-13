masonry(bpy.data.materials.get('warm red masonry'))
canvas=mat('Sandstone canopy fabric',(.58,.43,.29),.84)
def awning(y0,y1,count,low,high):
 # Separate folded panels with seam battens and a hollow return at the drip.
 x=-14.48;w=(y1-y0)/count
 for j in range(count):
  y=y0+j*w
  vs=[(x-u,y+v,z-d)for d in [0,.052] for v in [0,w] for u,z in [(0,high),(1.05,low)]]
  mesh('West folded canopy',vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(1,3,7,5),(0,4,6,2)],canvas)
  rod('Standing seam',(x,y,high+.016),(x-1.05,y,low+.016),.024,stone)
  B('Hem',x-1.04,y+w/2,low-.083,.092,w-.012,.18,canvas)
  if j%3==1:
   B('Bracket',x-.48,y,low-.088,1.05,.047,.066,frame)
   rod('Brace',(x+.14,y,low-.49),(x-.86,y,low-.107),.023,frame)
 B('Soffit',x-.49,(y0+y1)/2,low-.042,1.11,y1-y0,.056,cream)
for ob in list(asset.all_objects):
 n=ob.name
 if n.startswith(('west mansard canopy','west attached standing seam','L0 Awning light')):
  bpy.data.objects.remove(ob,do_unlink=True);continue
 if ob.type=='FONT' and ob.location.x<-14 and ob.location.z>1.7:
  bpy.data.objects.remove(ob,do_unlink=True);continue
 if ob.type!='MESH':continue
 l,r,b,t,z,h=bounds(ob);x=(l+r)/2;y=(b+t)/2
 if n.startswith('book volume'):
  for j in range(3):B('Foil spine',x,b-.004,h-.044-.022*j,(r-l)*(.7-.09*j),.009,.011,gold if j==0 else linen)
  B('Library ticket',x,b-.006,z+.062,.072,.011,.044,white)
 if n.startswith('bookcase shelf'):
  B('Shelf strip',x,b-.022,h-.038,r-l,.046,.059,frame)
  for j in range(5):
   B('Price card',l+.15+.32*j,b-.05,h-.036,.171,.014,.047,linen)
   B('Barcode',l+.11+.32*j,b-.059,h-.036,.054,.007,.022,navy)
 if n.startswith('r03 shirt'):
  for s in [-1,1]:
   rod('Hanger',(x,y,1.53),(x,y+s*.251,1.362),.011,steel)
   B('Sleeve',x,y+s*.292,1.285,.129,.125,.231,ob.data.materials[0])
   B('Cuff',x,y+s*.292,1.166,.13,.126,.035,gold)
  B('Collar',x,y,1.396,.141,.146,.034,frame)
  B('Hem stripe',x,y,.896,.126,.486,.037,gold)
 if n.startswith('r03 west opening glazing'):
  for u in [b+.021,y,t-.021]:B('Reveal',-14.211,u,(z+h)/2,.194,.059,h-z,silver)
  for f in [h-.05,z+.05,h-.45]:B('Transom',-14.218,y,f,.196,t-b,.057,silver)
  if z>1:
   B('Display ledge',-14.207,y,z-.035,.56,t-b+.13,.105,stone)
   for j in range(5):
    yy=b+.252+j*(t-b-.5)/4
    B('Display cover',-14.231,yy,z+.281,.06,.262,.4,[ochre,navy,wine,teal,frame][j])
    for k in range(3):B('Foil title',-14.264,yy,z+.39-.044*k,.009,.194-k*.023,.018,white)
for y0,y1,n,lo,hi in [(-11.42,-4.57,12,3.5,5.42),(-4,3.24,11,3.6,5.48),(3.8,14.86,14,3.6,5.48),(15.42,21.24,8,3.65,5.55)]:
 awning(y0,y1,n,lo,hi)
 for j in range(3):disk('Downlight',-14.9,y0+(j+.5)*(y1-y0)/3,lo-.091,.111,.033,light)
for y in [-11.59,-4.285,3.52,15.14,21.55]:
 B('Frieze pier',-14.528,y,5.23,.36,.52,3.49,stone)
 for z in [5.53,6.88,7.035]:B('Return',-14.546,y,z,.48,.59,.103,cream)
B('Raised north parapet',-14.232,18.33,7.28,.62,6.26,.72,canvas)
B('Fascia',-14.61,18.33,6.55,.155,5.69,1.45,dark)
for y,z,x in [(-8,2.35,-14.371),(18.33,6.55,-14.71)]:
 for k,title in enumerate(['UNIVERSITY','BOOK STORE']):label(title,x,y,z+.291-.592*k,.541,white,-pi/2)
for j in range(8):
 a1=pi*j/4
 for z in [8.04,8.21,10.29,10.45]:
  rod('Lantern trim',(-11.95+1.81*cos(a1),-14.3+1.81*sin(a1),z),(-11.95+1.81*cos(a1+pi/4),-14.3+1.81*sin(a1+pi/4),z),.082,frame)
 for k in [1,2,3]:
  u=a1+k*pi/16
  rod('Lantern seam',(-11.95+2.05*cos(u),-14.3+2.05*sin(u),10.45),(-11.95,-14.3,12.7),.028,steel)
disk('Finial',-11.95,-14.3,12.82,.072,.47,frame)
for x in [-7.2,-6,-4.8]:
 B('POS riser',x,-8.02,1.31,.076,.076,.28,frame)
 B('Till',x,-8.02,1.535,.449,.066,.294,frame)
 B('LCD',x,-8.057,1.536,.396,.014,.242,teal)
 for k in range(5):B('Receipt',x-.03,-8.066,1.605-.034*k,.236-k*.014,.006,.012,linen)
view((-35,-23,5),(-13,1,4),28)
view((-24,14,3.22),(-14,17.55,3.75),24)
view((-10,-33,3.6),(-2,-16,3.14),31)
view((-10,-12,1.77),(-3,7,1.82),19)
view((-3.86,5.35,1.67),(-2.78,7.28,1.19),24)
view((-9.41,-6.46,1.54),(-11,-5,1.25),23)
view((0,10,1.75),(-4,-5,1.77),19)
view((17,-13.02,1.72),(7,-12.38,1.52),19)
for z,r,h,m in [(7.382,2.54,.12,frame),(7.69,2.27,.61,canvas),(7.987,2.31,.087,stone),(8.041,2.03,.084,frame)]:
 disk('Turret drum',-11.95,-14.3,z,r,h,m,N=8)
for k in range(8):
 a1=pi*k/4
 disk('Drum pin',-11.95+2.249*cos(a1),-14.3+2.249*sin(a1),7.69,.071,.6,stone,N=8)
for o in list(asset.all_objects):
 if not o.name.startswith('display island shelf'):continue
 l,r,b,t,z,h=bounds(o)
 for j in range(5):
  x=l+.162+j*.29
  B('Merchandise box',x,b+.071,h+.119,.258,.128,.229,[navy,ochre,linen,wine,teal][(j+round(h*10))%5])
  B('Lid',x,b+.071,h+.242,.271,.139,.032,frame)
  B('Foil band',x,b+.005,h+.114,.169,.009,.046,gold)
for x in [-10.7,-6.49,-2.31,1.94]:
 B('Wall buttress',x,22.19,2.47,.32,.32,4.94,brick)
 B('Cap',x,22.2,4.95,.41,.43,.13,stone)
for x in [-8.61,-4.4]:
 B('Rear service frame',x,22.122,1.7,3.21,.156,3.4,frame)
 for k in range(20):B('Roller shutter',x,22.216,.116+.157*k,2.96,.06,.145,steel)
 B('Hood',x,22.49,3.6,3.56,1.14,.16,frame)
 for u in [-1.74,1.74]:disk('Bollard',x+u,22.8,.57,.101,1.14,ochre)
for y in [-7.76,-3.54,.68,4.9]:
 B('Service chase',14.06,y,3.29,.19,.29,6.58,brick)
 for z in [1.94,4.97]:
  B('Vent frame',14.055,y+1.2,z,.123,1.22,.91,frame)
  for k in range(9):B('Louver',14.131,y+1.2,z-.36+.09*k,.094,1.08,.05,steel)
