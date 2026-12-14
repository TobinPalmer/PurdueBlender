origin(-.00398,-.00018,.38)
level='Hicks ground commons'
maple=mat('Maple veneer',(.59,.39,.217))
# Clear two fixed columns in the south row of computer pods.
for ob in list(asset.all_objects):
 if not ob.name.startswith(('HIKS_R07_Ground_Computer','HIKS_R07_Ground_Monitor','HIKS_R07_Ground_Pod')):continue
 M=ob.matrix_world;inv=M.inverted()
 for v in ob.data.vertices:
  x,y,z=local(M@v.co)
  if y<-15 and -5.4<x<4.4:v.co=inv@Vector(xyz(x+(.94 if x<0 else -.71),y,z))
for x in (-11.61,-3.81,3.99,11.79):
 for s in (-1,1):
  u=x+s*.392;y=-9.63
  B('Maple power fin',u,y,-3.767,.118,.545,3.068,maple,s*.23)
  B('Vertical inlay',u+s*.074,y,-3.767,.028,.41,3.064,dark,s*.23)
  for h in (-4.39,-4.09):
   B('Power plate',u+s*.099,y,h,.047,.2,.121,steel)
   for j in (-1,1):B('Socket',u+s*.125,y+.043*j,h,.016,.052,.061,frame)
 B('Mount',x,-10.05,-3.77,.12,.38,.127,steel)
 B('Search terminal',x,-10.265,-3.77,.685,.066,.427,frame)
 B('Catalog',x,-10.302,-3.77,.63,.012,.381,navy)
 label('HICKS   /   SEARCH',x,-10.313,-3.672,.044,cream)
 for j in range(4):B('Catalog line',x-.024,-10.314,-3.76-j*.04,.412-.05*j,.006,.014,linen)
 B('Keyboard shelf',x,-10.147,-4.19,.778,.554,.073,maple)
 B('Keyboard',x,-10.21,-4.139,.422,.162,.028,frame)
for x in (-49.65,-44.25,-38.73,-33.33,20.08,25.48):
 for y in ([-6.75] if x<0 else [])+[-12.15,-16.35]:
  study(x-.55,y,-4.532);books(x+.64,y+.09,-4.532)
  B('Cable tray',x,y,-4.524,.197,.47,.017,steel)
  for j in (-1,1):B('Outlet',x,y+.102*j,-4.509,.052,.076,.012,frame)
for x in (-17.3,-6,5.8,14.6):
 y=-14.72
 disk('Standing table foot',x,y,-5.26,.4,.059,frame,i)
 disk('Pedestal',x,y,-4.736,.072,1.053,steel,i)
 disk('Standing worktop',x,y,-4.202,.681,.061,white,i)
 study(x,y,-4.171)
 rod('Suspension',(x,y,-2.22),(x,y,-2.84),.015,frame,i)
 disk('Drum',x,y,-2.872,.435,.29,wood,i)
 disk('Drum lens',x,y,-3.024,.42,.016,light,i)
level='Basement repository'
for j,l in enumerate([-58.8+.84*k for k in range(12)]+[-40.92+.84*k for k in range(19)]):
 x=l+.155
 for y,s in [(2.01,1),(-26.07,-1)]:
  B('Carriage end',x,y+s*.023,-8.37,.337,.049,2.1,stone)
  B('Range index',x,y+s*.056,-7.667,.302,.021,.264,navy)
  label('%02d'%(j+1),x,y+s*.071,-7.67,.139,white,pi if s>0 else 0)
  rod('Drive hub',(x,y,-8.32),(x,y+s*.128,-8.32),.046,steel,i)
  for t in (0,2*pi/3,4*pi/3):
   u=x+.126*sin(t);z=-8.32+.126*cos(t)
   rod('Drive wheel',(x,y+s*.119,-8.32),(u,y+s*.119,z),.015,frame,i)
   rod('Drive grip',(u,y+s*.109,z),(u,y+s*.188,z),.02,frame,i)
for x,s in [(-49.25,1),(-40.92,-1),(-25.49,1),(-58.8,-1)]:
 for j in range(28):
  y=-25.57+j
  B('Bookcase upright',x+s*.122,y-.495,-8.374,.266,.023,2.118,steel)
  for k in range(6):
   z=-9.361+.333*k
   B('Book shelf',x+s*.121,y,z,.274,.989,.025,stone)
   for t in range(12):
    h=.216+.068*sin(j+2*t+k)**2
    B('Bound journals',x+s*.12,y-.439+.079*t,z+.012+h/2,.208,.072,h,[wine,navy,teal,dark,ochre][(j+k+t//4)%5])
for x,y,z,w in [(x,y,-2.72,325)for x in (-48,-39,-32,-14,-7,0,7,15,22) for y in (-7,-15)]+[(x,y,-6.71,360) for x in (-54,-45,-34,-25) for y in (-25,-17,-9,0,4)]:
 bulb=bpy.data.lights.new('Library lighting','POINT');bulb.energy=w;bulb.shadow_soft_size=1.12;bulb.color=(1,.94,.84)
 ob=bpy.data.objects.new('Pendant diffuser Hicks',bulb);i.objects.link(ob);ob.location=xyz(x,y,z);ob.visible_glossy=False
view((29,-26,6),(0,0,2),32)
view((-24,12,4),(0,0,2),27)
view((-10,-1,1.63),(-4,-1,1.38),20)
view((-8,-14,-3.66),(-3,-8,-3.95),21)
view((-.45,-11.3,-3.61),(-4,-9.56,-3.94),26)
view((13,-13,-3.66),(8,-16,-4.01),21)
view((-41,-9,-3.69),(-45,-13,-4.01),24)
view((-44,6,-7.85),(-39,1,-8.29),23)
view((-44,-3,-7.86),(-40,-8,-8.19),25)
view((-9,-.2,-3.69),(-13,-4,-4.1),20)
# The early pavilion soil skirt intersected BOTH later library floors.
soil=bpy.data.objects['HIKS_SP_Earth_Plinth']
M=soil.matrix_world
for v in soil.data.vertices:
 p=M@v.co
 if p.z<-2:p.z=-1.3;v.co=M.inverted()@p
assert min((M@v.co).z for v in soil.data.vertices)>-2
level='Repository rails and study fittings'
for x in (-14.6,-1.16):
 for dx in (-1.12,1.12):
  for y in (-1.91,-5.24):
   disk('Bistro foot',x+dx,y,-5.26,.263,.065,frame,i)
   disk('Pedestal',x+dx,y,-4.93,.055,.686,steel,i)
   disk('Bistro top',x+dx,y,-4.552,.416,.068,maple,i)
for x in (-54,-45,-34,-25):
 for j in range(7):
  y=4.5-j*4.62
  B('Stack light housing',x,y,-6.267,.325,3.1,.082,steel)
  B('Stack light',x,y,-6.317,.279,3.036,.02,light)
for y in (-25,-19,-13,-7,-1):
 for x,w in [(-54,10.35),(-33.2,15.98)]:B('Carriage rail',x,y,-9.441,w,.064,.016,steel)
for x in (-49.65,-44.25,-38.73,-33.33,20.08,25.48):
 for y in (-6.75,-12.15,-16.35):
  if x>0 and y==-6.75:continue
  B('Study light',x,y,-2.259,1.82,.33,.079,light)
view((19,-12,-3.69),(23,-16.2,-4.01),22)
view((-1,-13,-3.67),(-1,-18,-4.09),21)
