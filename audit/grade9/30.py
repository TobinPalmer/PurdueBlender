origin(0,0)
level='Tower'
for ob in list(asset.all_objects):
 if ob.name.startswith(('MATH_2026_Third_Floor_Elevator','MATH_2026_Third_Floor_Stair')) or ob.name=='MATH_SP_GlazingSupport_Int_Wall_Light':
  remove(ob);continue
 if ob.name=='MATH_2026_Library_Book_Spines':
  while len(ob.data.materials)<=max(p.material_index for p in ob.data.polygons):ob.data.materials.append(wine)
for name,tint in [('MATH_SP_Glass_Hopper',(.102,.159,.198)),('MATH_SP_Glass_Tinted',(.164,.231,.284))]:
 m=bpy.data.materials[name]
 bs=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
 if bs:
  bs.inputs['Base Color'].default_value=(*tint,1)
  bs.inputs['Roughness'].default_value=.205
 m.diffuse_color=(*tint,1)
for j,y in enumerate([-2.15,-.4,1.35,3.1,-12.95,-11.2,-9.45,-7.7]):
 for k,x in enumerate([4.95,6.95]):
  z=39.05+.3*((j%4+k)%3)
  disk('Fan hub',x,y,z+.041,.081,.083,steel)
  for h in range(8):
   t=h*pi/4
   B('Blade',x+.206*cos(t),y+.206*sin(t),z+.026,.275,.072,.023,steel,t+.181)
  for h in range(13):
   u=(h-6)*.051
   B('Grate',x+u,y,z+.108,.013,.753,.019,silver)
  for h in range(5):B('Shaft vents',x,y-.664,z-.225-h*.113,1.14,.053,.051,steel)
def ceilinglight(x,y,z,p):
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=p;data.shadow_soft_size=.71;data.color=(1,.951,.9)
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(x,y,z)
level='Library'
B('Acoustic ceiling',5.1,-2.39,10.953,19.96,21.96,.053,white)
for k in range(33):B('Runner',-4.89+.61*k,-2.39,10.922,.026,21.94,.022,steel)
for k in range(37):B('Grid',5.08,-13.37+.609*k,10.924,19.943,.024,.021,steel)
for j in range(6):
 for k in range(5):
  x=-3.36+3.66*k;y=-11.54+3.657*j
  B('Frame',x,y,10.888,.614,1.228,.063,steel)
  B('Lens',x,y,10.848,.564,1.18,.025,light)
  ceilinglight(x,y,10.691,69)
# Reconcile the two overlapping generations of library furniture.
for ob in list(asset.all_objects):
 if ob.name.startswith(('MATH_Lib_Wall_East','MATH_Lib_Wall_South','MATH_Lib_Stack','MATH_Lib_Book','MATH_Lib_Aisle_Tag','MATH_Lib_Table','MATH_Lib_Chair','MATH_Lib_Bankers','MATH_Lib_Laptop','MATH_2026_Library_2022_Plan_')):
  remove(ob);continue
 if ob.name.startswith(('MATH_2026_Library_Carrel','MATH_2026_Library_Curved')):
  ob.location.x-=.759
  other=ob.copy();other.data=ob.data.copy();asset.objects.link(other);other.location.x+=20.26
for x in [-4.023,15.83]:
 B('Stone aisle',x,-.525,8.211,2.688,18.49,.02,tile)
for x in [-2.202,14.608]:
 for y in [-6.641,-.517,5.501]:
  B('Pier',x,y,9.562,.811,.814,2.713,cream)
  B('Cove base',x,y,8.295,.857,.862,.183,steel)
for j in range(4):
 y=-4.9+j*2.9
 study(-4.379,y,9,0)
 books(-3.861,y,9)
for y in [-8.37,-5.69,-2.89,5.41,8.046]:
 B('Stack',10.061,y,9.336,5.575,.717,2.246,stone)
 for x in [7.257,12.876]:B('End panel',x,y,9.326,.056,1.046,2.242,steel)
 for sgn in [-1,1]:
  for j in range(7):
   z=8.244+.314*j
   B('Shelf',10.061,y+sgn*.42,z,5.586,.198,.037,wood)
   for k in range(59):
    x=7.38+.092*k;h=.18+.013*random.randrange(8)
    m=random.choice([navy,teal,dark,wine,ochre,blue,sage])
    B('Volume',x,y+sgn*.476,z+.025+h/2,.087,.079,h,m)
    B('Spine',x,y+sgn*.518,z+.116,.068,.011,.018,linen)
level='Lecture 175'
B('Roller',6.28,32.934,4.81,6.02,.239,.23,steel)
B('Screen',6.28,32.911,3.245,5.89,.082,2.94,white)
B('Rail',6.28,32.899,1.754,5.945,.124,.066,frame)
for x in [2.965,9.593]:
 B('Speaker',x,32.882,3.708,.501,.339,1.091,frame)
 for z,r in [(3.51,.177),(3.967,.106)]:rod('Cone',(x,32.696,z),(x,32.734,z),r,steel,N=22)
for x in [1.428,11.186]:
 B('Strip table',x,19.807,2.91,1.631,.362,.041,wood)
 for sgn in [-1,1]:B('Leg',x+sgn*.764,19.845,2.519,.059,.062,.758,steel)
 B('Clear floor',x+(.356 if x<6 else -.356),19.192,2.157,.877,1.18,.025,blue)
for y in [20.98,26.91,31.134]:ceilinglight(6.318,y,5.071,167)
# The directory describes circulation and room uses, not a dimensioned office plan.
for num,z in [(2,4.6),(4,11.71),(5,15.27),(6,18.82),(7,22.38),(8,25.94),(9,29.49)]:
 level='Floor '+str(num)
 h=2.61 if num==9 else 3.035
 B('Ceiling',5.9,-6.747,z+h+.039,22.38,36.68,.071,cream)
 B('Carpet',5.9,-6.747,z+.014,22.375,36.691,.026,blue)
 for y in [-23.88,8.015]:
  B('Cross hall',5.9,y,z+.034,15.23,1.791,.017,tile)
 for x in [-.75,12.55]:
  B('Passage',x,-7.78,z+.035,1.814,29.79,.018,tile)
  for k in range(11):
   y=-23.768+3.181*k
   B('Light bezel',x,y,z+h-.05,.615,1.227,.093,steel)
   B('Lens',x,y,z+h-.105,.565,1.18,.023,light)
   if not k%2:ceilinglight(x,y,z+h-.205,47)
 edges=[-22.75,-19.55,-16.85,-13.8,-10.74,-7.69,-4.63,-1.585,1.46,4.23,7.0]
 def partition(x,b,t,sign,k):
  cy=b+.787
  for bot,top in [(b,cy-.49),(cy+.49,t)]:
   B('Partition',x,(bot+top)/2,z+h/2,.118,top-bot,h,cream)
   B('Skirt',x,(bot+top)/2,z+.101,.153,top-bot,.157,dark)
  B('Header',x,cy,z+(2.21+h)/2,.12,.98,h-2.21,cream)
  B('Door',x,cy,z+1.118,.061,.933,2.164,wood)
  for u in [-.487,.487]:B('Jamb',x,cy+u,z+1.13,.164,.058,2.2,frame)
  B('Casing',x,cy,z+2.202,.159,1.034,.068,frame)
  B('Lever',x+.088*sign,cy+.292,z+1.04,.118,.196,.031,steel)
  B('Number plate',x+sign*.066,cy+.736,z+1.603,.035,.381,.221,navy)
  B('Band',x+sign*.089,cy+.736,z+1.654,.013,.318,.031,gold)
  if num in (2,5,8):label(str(100*num+k),x+sign*.093,cy+.736,z+1.567,.101,white,sign*pi/2)
 for sgn in [-1,1]:
  outer=5.9+sgn*7.55;inner=5.9+sgn*5.75
  for j,y in enumerate(edges):
   B('Office return',outer+sgn*1.81,y,z+h/2,3.61,.102,h,cream)
   if j==10:continue
   t=edges[j+1];cy=(y+t)/2
   partition(outer,y,t,-sgn,2*j+(0 if sgn<0 else 30))
   x=outer+sgn*2.262
   B('Desk',x,cy+.649,z+.759,1.812,.765,.069,wood)
   for u in [-.812,.812]:B('Side',x+u,cy+.649,z+.375,.069,.659,.697,dark)
   B('Seat',x,cy,z+.476,.517,.473,.084,navy)
   B('Back',x,cy-.224,z+.75,.513,.073,.532,navy)
   B('Stem',x,cy,z+.234,.091,.087,.409,frame)
   B('Foot',x,cy,z+.062,.503,.467,.062,frame)
   study(x,cy+.653,z+.794,0);books(x+.619,cy+.625,z+.794)
   B('Fixture',x,cy,z+h-.042,1.172,.562,.074,light)
  for j in range(6):
   y=edges[2*j]
   B('Cross partition',5.9+sgn*2.875,y,z+h/2,5.75,.107,h,cream)
   if j==5:continue
   t=edges[2*j+2];cy=(y+t)/2
   partition(inner,y,t,sgn,j*4+(1 if sgn<0 else 31))
   x=5.9+sgn*2.96
   B('Shared table',x,cy,z+.773,2.62,1.165,.067,cream)
   for dx in [-1.17,1.17]:
    for dy in [-.46,.46]:B('Leg',x+dx,cy+dy,z+.388,.066,.066,.729,steel)
   for dx in [-.729,.729]:
    for dy in [-.963,.963]:
     B('Study seat',x+dx,cy+dy,z+.481,.484,.44,.085,teal)
     B('Study back',x+dx,cy+1.19*dy,z+.726,.474,.066,.49,teal)
     B('Pedestal',x+dx,cy+dy,z+.235,.092,.092,.407,frame)
     B('Foot',x+dx,cy+dy,z+.055,.421,.394,.054,frame)
     study(x+dx,cy+.302*dy,z+.81,0 if dy<0 else pi)
   B('Fixture',x,cy,z+h-.046,2.282,.61,.081,light)
   ceilinglight(x,cy,z+h-.218,82)
 B('Spine',5.9,-7.875,z+h/2,.135,29.75,h,white)
 for y in [-23.97,8.087]:
  for x in [2.91,8.91]:
   B('Transverse light',x,y,z+h-.046,1.81,.51,.078,light)
   ceilinglight(x,y,z+h-.22,59)
views.extend([((43,-17,1.7),(4,-10,5.7),28),((-47,39,25),(3,-7,31),46),((-2.739,-6.129,9.64),(-2.79,3.615,9.62),21),((6.544,-6.994,9.792),(12.337,-7.154,9.51),21),((4.47,19.55,3.82),(6.24,31.45,2.27),21),((5.05,32.28,1.71),(6.06,20,3.05),20),((-.77,-21.5,16.907),(-.75,-10.86,16.62),22),((-1.99,-15.991,16.864),(-4.33,-14.47,16.396),20),((.792,-21.83,27.59),(4.082,-18.58,27.12),21),((6.20,-14.15,34.78),(7.30,-1.25,34.68),22),((6.428,-18.71,48.02),(5.65,-9.204,38.896),22),((12.43,-23.67,6.24),(3.84,-25.16,5.88),22)])
level='Study commons'
for y in [-5.7,-2.85,.14,2.71,5.41,8.046]:
 B('Steel end panel',.526,y,9.342,4.323,.549,2.238,stone)
 for j in range(7):
  z=8.256+j*.312
  B('Shelf',.526,y,z,4.361,.666,.043,cream)
  for k in range(43):
   x=-1.526+k*.098;h=random.uniform(.196,.276)
   B('Textbook',x,y,z+.022+h/2,.094,.603,h,random.choice([navy,teal,blue,sage,linen,wine]))
   for sgn in [-1,1]:B('Accession',x,y+sgn*.304,z+.083,.066,.011,.046,white)
for x in [-4.31,15.95]:
 for j in range(4):
  y=-5.67+2.9*j
  for k in range(5):B('Slat',x+(k-2)*.078,y-.235,9.01,.031,.041,.529,wood)
storey('Common room 304',8.16,3.34)
for x in [2.55]:
 B('Boundary',x,-16.55,9.717,.143,12.27,3.1,cream)
for y in [-22.74,-10.35]:
 for l,r in [(-5.21,-1.427),(.323,2.614)]:
  rect('Wall',l,r,y-.066,y+.066,9.698,3.076,cream)
 B('Lintel',-.552,y,10.835,1.75,.137,.818,cream)
B('Column',-2.45,-16.85,9.731,.861,.861,3.11,cream)
B('Ceiling',-1.35,-16.55,11.279,7.72,12.31,.129,white)
for y in [-13.45,-20.12]:
 dining(-1.177,y,blue)
 for x in [-3.415,1.179]:
  B('Troffer',x,y,11.161,1.216,.62,.105,light)
  ceilinglight(x,y,10.946,76)
B('Tea cabinet',1.936,-16.855,8.626,.827,3.866,.922,wood)
B('Counter',1.936,-16.855,9.112,.889,3.998,.076,frame)
for j in range(3):
 y=-17.383+j*.544
 disk('Tray',1.851,y,9.181,.232,.053,linen)
 for k in range(7):
  t=k*2*pi/7;disk('Biscuit',1.851+.144*cos(t),y+.144*sin(t),9.224,.055,.028,ochre)
for y in [-18.321,-18.002]:
 disk('Carafe',1.864,y,9.396,.137,.49,steel)
 disk('Top',1.864,y,9.679,.139,.072,frame)
view((1.57,-14.879,9.714),(-1.244,-20.21,9.059),21)
view((6.392,-4.732,9.817),(2.148,.982,9.36),22)
view((12.43,-24.14,6.18),(12.48,-17.34,6.167),20)
level='Wayfinding'
for num,z in [(2,4.6),(4,11.71),(5,15.27),(6,18.82),(7,22.38),(8,25.94),(9,29.49)]:
 for x in [1.616,10.147]:
  B('Directory',x,-22.837,z+1.667,1.368,.059,.797,navy)
  label('MATH   /   '+str(num),x,-22.879,z+1.871,.186,linen)
  for j in range(3):B('Stripe',x,-22.871,z+1.419+j*.093,.871+.073*j,.017,.026,gold)
 for j in range(5):
  y=-19.95+5.985*j
  for x in [.227,6.053]:
   B('Board',x,y,z+1.496,.067,2.102,1.176,steel)
   B('Enamel',x+.045,y,z+1.495,.035,2.037,1.107,white)
   B('Tray',x+.088,y,z+.942,.118,1.916,.048,steel)
   for k in range(3):B('Pen',x+.109,y-.371+.221*k,z+.989,.026,.159,.031,[wine,teal,navy][k])
 for x in [-3.49,15.364]:
  for y in [-22.663,-16.763,-10.65,-4.54,1.55]:
   B('Case',x,y+.166,z+.893,1.493,.419,1.718,wood)
   for j in range(4):
    for k in range(14):
     B('File',x-.634+.098*k,y+.407,z+.269+j*.395,.088,.131,.302,[blue,navy,teal,cream,wine][(k+3*j)%5])
view((5.052,2.899,9.746),(6.722,.921,9.142),19)
view((5.447,-24.728,13.381),(8.161,-22.69,13.187),21)
