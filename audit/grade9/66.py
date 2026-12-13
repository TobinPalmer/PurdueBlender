origin(0,0)
level='Grant'
slate=mat('Slate paint',(.154,.209,.238))
# Model the sash layers from each existing opening, including the two gables.
for ob in list(asset.all_objects):
 if 'glazing' not in ob.name:continue
 l,r,b,t,z,h=boxbounds(ob);x=(l+r)/2;y=(t+b)/2
 side=r-l<t-b
 dx=(-1 if x<300 else 1) if side else 0
 dy=0 if side else (-1 if y<150 else 1)
 w=max(t-b,r-l)
 def strip(n,u,v,q,width,depth,height,m):
  B(n,x+dx*q+abs(dy)*u,y+dy*q+abs(dx)*u,v,depth if side else width,width if side else depth,height,m)
 strip('Crown',0,h+.094,.119,w+.32,.154,.058,white)
 strip('Sill',0,z-.063,.118,w+.273,.212,.067,white)
 if z in [0] or z<.875:
  strip('Door panel',0,z+.435,.099,w-.101,.069,.868,slate)
  for u in [-.185,.185]:strip('Raised field',u,z+.43,.14,.293,.028,.703,cream)
  strip('Lockset',.341,z+.958,.144,.073,.096,.19,gold)
  continue
 strip('Sash meeting rail',0,(z+h)/2,.101,w,.045,.049,white)
 for k in [-1,1]:
  strip('Muntin',k*w/6,(z+3*h)/4,.093,.024,.039,(h-z)/2,white)
 # fabric gathers on the inside
 for sidek in [-1,1]:
  for j in range(4):strip('Drape',sidek*(w/2+.077-.042*j),(z+h)/2,-.165+.033*(j%2),.065,.059,h-z+.125,linen)
for y in [151.174,152.321]:
 for x,z in [(291.426,.14),(292.494,.681)]:
  B('Rail post',x,y,z+.411,.055,.055,.85,frame)
  B('Foot',x,y,z+.015,.128,.128,.03,steel)
 for h in [.475,.973]:rod('Handrail',(291.426,y,h),(292.494,y,h+.541),.029,frame)
for k in range(1,5):
 B('Step foundation',291.50+.282*k,151.50,.068*k,.28,1.788,.136*k,stone)
B('Back landing',309.249,155.49,.392,.622,1.406,.784,stone)
for k in range(4):
 x=309.699+k*.324;z=.61-k*.15
 B('Back step',x,155.49,z/2,.33,1.401,z,stone)
B('East threshold',321.897,149.4,.074,.569,1.25,.148,stone)
for y in [148,150.9,153.6,156.3]:
 for k in range(17):
  B('Pier joint',292.85,y,.071+.092*k,.456,.455,.013,stone)
  B('Pier header',292.62,y-.073+.146*(k%2),.117+.092*k,.013,.012,.082,stone)
 for j in range(5):
  w=.309-j*.022
  B('Tapered post',292.85,y,1.827+j*.277,w,w,.278,white)
B('Shed cornice',292.518,152.15,3.089,.138,9.372,.151,white)
for k in range(37):B('Rafter tail',292.637,147.597+k*.253,2.987,.244,.093,.083,cream)
# North bulkhead, porch and dormer.
for x in [302.51,303.15,303.79]:
 rod('Bulkhead seam',(x,156.51,1.535),(x,158.67,.383),.025,steel)
for x in [302.97,303.32]:
 rod('Lift handle',(x,158.079,.778),(x,158.335,.639),.023,frame)
for x in [295.13,308.765]:
 for k in range(6):B('Attic vent',x,152.25,6.538+k*.058,.083,.716-k*.069,.034,slate)
for x in [312.91,318.71]:
 for k in [-1,1]:
  B('Window bracket',x+k*.389,153.24,.732,.062,.27,.303,white)
 B('Planter',x,153.296,.803,1.32,.338,.247,wood)
 for k in range(9):leafball(x-.558+k*.14,153.337,.973,.141,[pine,moss,wine][k%3])
storey(1,.87,2.92)
for x in [295.47,297.8,300.13,302.46,304.79,307.12]:
 B('Ceiling joist',x,150.001,3.694,.107,3.878,.141,wood)
for x in [297.96,299.036]:
 for y in [149.314,149.851]:
  disk('Plate',x,y,1.703,.176,.024,white)
  disk('Bowl',x,y,1.753,.106,.079,teal)
  disk('Cup',x+.277,y,1.774,.056,.147,linen)
for x in [296.263,298.726]:
 B('Crown',x,156.207,3.604,2.461,.16,.152,white)
 B('Shadow',x,156.144,3.523,2.461,.079,.039,dark)
for k in range(6):
 B('Oak strip',299.014+k*.108,156.235,2.385,.074,.085,2.889,wood)
for x in [298.32,305.63]:
 for y in [149.7,154.6]:
  for k in range(5):
   B('Runner stripe',x,y-.425+.083*k,3.956,2.347,.042,.014,teal)
for x in [303.13,304.27]:
 for k in range(4):disk('Dish',x,155.922,1.824+.026*k,.155,.022,linen)
for x in [317.006,318.02,319.61,320.723]:
 B('Under cabinet bar',x,146.526,1.619,.73,.083,.033,light)
for x in [317.111,320.693]:
 B('Cutting board',x,146.596,1.208,.62,.437,.047,wood)
 disk('Stoneware',x,146.652,1.33,.127,.201,teal)
for k in range(10):
 B('Slatted lining',316.139,149.473+.143*k,1.341,.057,.079,2.188,wood)
views.extend([[[280.0, 142.0, 3], [294.0, 152.0, 3.58], 32], [[299.65, 151.54, 2.37], [296.65, 154.0, 1.89], 18], [[320.98, 148.7, 1.6], [318.0, 151.0, 1.33], 18], [[303.0, 151.51, 5.21], [305.5, 149.9, 4.82], 17]])
view((287.552,153.82,2.179),(294.94,151.386,2.01),25)
view((328,162,3.09),(313.16,151.52,1.95),30)
view((309,164,3.24),(304.002,156.83,1.66),29)
view((300.98,150.932,2.34),(298.495,149.52,1.809),19)
view((317.33,149.03,1.597),(319.32,146.378,1.268),21)
view((303.392,152.726,2.36),(306.355,155.962,2.01),20)
for ob in list(asset.all_objects):
 if ob.name.startswith(('Fitout Detail Turned porch base','Fitout Detail Casing','Fitout Detail Gallery frame','Fitout Detail Art glass')) or ob.name in ('range.002','range'):remove(ob)
art(299.23,156.227,2.585,1.43,1.1)
art(317.242,152.861,1.609,1.45,1.043)
for x in [295.246,308.651]:
 B('Dormer apron',x,152.25,4.805,.153,3.788,.618,slate)
 B('Apron flashing',x,152.25,5.082,.238,3.817,.057,white)
for x in [317.3,318.08,318.86,319.64,320.42,321.2]:
 B('Cabinet knob',x-.099,146.647,1.756,.037,.086,.097,gold)
for x,y,z in [(318.462,146.592,1.186),(305.031,155.87,1.819)]:
 B('Ceramic range',x,y,z,.697,.521,.022,frame)
 for dx in [-.176,.176]:
  for dy in [-.121,.121]:
   disk('Hob',x+dx,y+dy,z+.017,.103,.015,steel)
   disk('Element',x+dx,y+dy,z+.027,.089,.007,frame)
B('Porch apron',293.807,152.15,.294,1.951,8.615,.586,dark)
for k in range(66):
 B('Skirting',292.807,147.928+.13*k,.305,.073,.08,.604,white)
