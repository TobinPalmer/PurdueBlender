origin(0,0)
level='Parking'
for ob in list(asset.all_objects):
 if ob.name.startswith('210 east conference ceiling globe'):remove(ob);continue
 if ob.name.startswith(('210 rounded','210 gray conference','Welcome room brown leather','Map room interior labor')):soften(ob,.014)
for x in (-15.87,-11.55):
 for y in (-3.967,-.453):B('Garage corner',x,y,1.3,.13,.095,2.59,linen)
for y in (-4.32,-.105):
 B('Gutter',-13.71,y,2.568,5.34,.122,.127,steel)
 B('Fascia',-13.71,y,2.658,5.34,.108,.116,white)
 for x in (-15.76,-11.69):
  rod('Downspout',(x,y,2.51),(x,y,.21),.046,white)
  rod('Discharge',(x,y,.22),(x,y+(.27 if y>-1 else -.27),.085),.046,white)
for j in range(4):
 for k in range(4):
  B('Sectional panel',-16.063,-3.2+.655*k,.57+.511*j,.042,.584,.384,white)
  B('Recess',-16.089,-3.2+.655*k,.57+.511*j,.027,.505,.306,stone if j!=3 else vision)
for y in (-6.92,-5.61):
 rod('Lower rail',(.47,y,1.17),(8.08,y,.445),.028,white)
for j in range(40):
 x=.55+j*.19
 B('Anti-slip strip',x,-6.27,.764-(x-.47)*.095,.022,1.17,.011,rug)
level='Map room'
mint=mat('Pale sage',(.51,.62,.44))
for y in [-2.548,2.255]:
 B('Painted wainscot',6.42,y,1,2.65,.046,.44,mint)
 for x in [5.19,6.26,7.44]:B('Oak trim',x,y,2.02,.095,.073,1.72,wood)
 for z in (1.18,2.82):B('Stool',6.42,y,z,2.61,.119,.074,wood)
for k in range(6):B('Sash casing',7.746,-2.287+.94*k,2.02,.079,.061,1.72,wood)
for z in [1.19,2.84]:B('Sill',7.724,-.09,z,.114,4.83,.076,wood)
for k in range(5):
 y=-1.82+.94*k
 for j in range(9):B('Blind',7.684,y,2.765-.034*j,.063,.86,.015,linen)
for k in range(16):
 y=-1.94+k*.089
 for j in range(10):
  if (j-.3*k)%8<6:B('Map print',5.197,y,1.96+j*.069,.012,.082,.066,[moss,ochre,teal,sage,rug][(j//3+k//4)%5])
level='Welcome'
for z in [.99,1.39,1.8,2.21]:
 for k in range(4):
  x=-2.038+k*.084
  B('Bound volume',x,1.099,z+.107+.011*(k%3),.079,.197,.215+.022*(k%3),[dark,pine,wine,blue][k])
  B('Spine',x,1.2,z+.164,.064,.009,.026,linen)
 disk('Stoneware',-1.633,1.087,z+.071,.074,.142,teal if z<2 else wood)
 disk('Glaze',-1.633,1.087,z+.148,.058,.018,gold)
for x in [-.393,.69]:B('Fireplace insert',x,1.134,1.23,.067,.067,.776,frame)
for z in (.86,1.56):B('Ironwork',.15,1.141,z,1.098,.08,.051,frame)
for j in range(12):B('Grate',-.32+.085*j,1.122,1.004,.019,.071,.213,steel)
for x in (-.748,1.047):
 disk('Cachepot',x,1.06,2.23,.098,.18,stone)
 for j in range(5):leafball(x+.067*cos(j*1.25),1.06+.065*sin(j*1.25),2.34+.053*j,.078,pine if j%2 else jade)
level='Conference'
for j in range(13):
 B('Blinds',2.905,4.376,5.64-.029*j,.89,.062,.017,linen)
 B('Blinds',4.787,3.39,5.607-.029*j,.061,.82,.017,linen)
for x in [2.54,3.28]:B('Cord',x,4.332,5.35,.008,.01,.649,cream)
for x in [2.8,3.44]:
 for y in [2.53,3.51]:
  B('Folio',x,y,4.401,.351,.25,.022,teal)
  B('Agenda',x,y,4.418,.331,.229,.011,linen)
  for j in range(4):B('Minutes',x,y+.06-j*.038,4.425,.236-.027*j,.008,.002,navy)
for ob in asset.all_objects:
 if not ob.name.startswith('210 gray conference chairs'):continue
 for v in ob.data.vertices:
  p=ob.matrix_world@v.co
  cx=2.145 if p.x<3 else 4.1
  cy=min([2.36,3.05,3.73],key=lambda y:abs(p.y-y))
  p.x,p.y=cx-(p.y-cy),cy+(p.x-cx)
  v.co=ob.matrix_world.inverted()@p
views.extend([[[9.29,-19.16,8.27],[0.1,-3.31,2.48],33],[[0.44,4.01,2.36],[0.46,0.95,1.96],16],[[5.48,-1.75,2.27],[6.82,0.6,2.2],20]])
view((1.92,1.93,5.12),(3.39,3.49,4.91),18)
view((7.24,1.6,2.3),(5.25,-1.21,2.07),20)
view((-21,-9,3.32),(-12,-2.5,1.53),30)
view((14.63,10.53,3.4),(1,.22,3.4),26)
level='Foundation'
for x in (-15.917,-11.501):
 mesh('Garage gable',[(x,-4.29,2.59),(x,-2.21,3.54),(x,-.13,2.59)],[(0,1,2)],cream)
 for j in range(8):
  B('Lap siding',x,-2.21,2.645+.108*j,.041,3.92-.476*j,.093,white)
 for y in [-4.31,-.11]:rod('Verge',(x,y,2.62),(x,-2.21,3.55),.047,white)
for y in [-6.84,-5.7]:
 for j in range(6):
  x=.48+j*1.26
  z=.76-.095*(x-.47)
  B('Ramp pier',x,y,z*.48,.123,.13,z*.96,wood)
for x in [-1.4,.41]:
 B('Landing post',x,-6.78,.31,.15,.14,.62,wood)
for x in (-3.24,-1.26):
 for y,z in [(6.45,.76),(7.87,.146)]:
  B('Handrail post',x,y,z+.437,.058,.058,.89,frame)
 rod('Stair rail',(x,6.45,1.65),(x,7.87,1.036),.036,frame)
view((1.7,14.4,2.24),(-2.05,5.32,2.15),34)
