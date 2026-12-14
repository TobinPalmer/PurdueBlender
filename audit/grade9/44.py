origin(0,0)
level='Bailey facade and grounds'
for name in ('BuffBrick','RedBrick'):
 m=bpy.data.materials['BALY_SP_'+name];masonry(m)
 if name=='BuffBrick':
  br=[n for n in m.node_tree.nodes if n.type=='TEX_BRICK'][-1]
  for key,c in zip(('Color1','Color2','Mortar'),[(.60,.49,.29),(.48,.355,.19),(.52,.44,.3)]):br.inputs[key].default_value=(*c,1)
for ob in list(bpy.context.scene.objects):
 if ob.name.startswith(('Stewart club','Piano black bench','Three-segment','Black grand','Grand piano hinged','BALY_Copings','BALY_Sculpture','Upright piano','Reception black stone')):soften(ob,.015)
for y in (-9.45,-10.68,-11.91,-13.14):
 disk('Fan hub',9.73,y,8.377,.084,.055,steel,i)
 for j in range(16):
  t=j*pi/8
  B('Guard spokes',9.73,y,8.412,.761,.01,.012,silver,t)
  if j%2==0:B('Fan impeller',9.73+.21*cos(2*t),y+.21*sin(2*t),8.366,.29,.102,.017,frame,2*t+.31)
 for j in range(24):
  def p(t):return (9.73+.38*cos(t),y+.38*sin(t),8.41)
  rod('Guard rim',p(j*pi/12),p((j+1)*pi/12),.016,steel,i)
for j in range(18):B('Air handler louver',12.67,-11.35,6.3+.087*j,.058,4.48,.039,steel)
shrubs=[mat('Evergreen',(.045,.119,.044)),mat('Sage hedge',(.127,.209,.069))]
for y,z in [(11.48,.55),(-10.55,.42)]:
 for j in range(10):
  for k in range(3):
   leafball(-15+k*.93,y+.63*j,z+.25,.37+.08*sin(j+k),shrubs[(j+k)%2])
level='Purdue Musical Organizations'
for x,y,z,up in [(7.8,2.5,.638,False),(-6.8,-2.8,.638,False),(-8.36,-13.89,.638,False),(-8.6,-6.28,.638,True)]+[(x,y,5.027,True) for x,y in [(-8.49,-10.30),(-8.6,-6.67),(-8.85,.04),(-8.85,10.63),(-.24,-4.19)]]:
 if up:
  B('Console keyboard support',x,y-.445,z+.675,1.53,.644,.09,frame)
  for u in (-.731,.731):B('Console cheeks',x+u,y-.61,z+.372,.06,.1,.69,frame)
 else:
  for u,v in [(-.59,-.42),(.6,-.42),(-.11,1.11)]:disk('Caster',x+u,y+v,z+.046,.072,.09,gold,i)
 B('Pedal lyre',x,y-.43,z+.337,.18,.072,.53,frame)
 for u in (-.072,0,.072):B('Sustain and damper',x+u,y-.522,z+.083,.04,.235,.028,gold)
 if not up:z+=.185
 else:B("Console music bracket",x,y-.385,z+1.0,.546,.373,.042,frame)
 B('Music rest',x,y-.57,z+1.12,.66,.04,.4,frame)
 for s in (-1,1):
  B('Open vocal score',x+s*.141,y-.597,z+1.126,.274,.009,.347,linen)
  for j in range(25):B('Staves',x+s*.141,y-.604,z+1.255-j*.008-(j//5)*.024,.231,.002,.002,frame)
for x0,b,n,sgn in [(10.18,13.25,4,1),(-11.54,-8.82,3,-1)]:
 for j in range(n):
  for lo,hi,add in [(-4.07,-1.63,.18),(-1.63,1.59,0),(1.59,4.13,.18)]:
   x=x0+(b-x0)*j/n+add if sgn==1 else b-(b-x0)*j/n
   B('Riser nosing',x,(lo+hi)/2,.627+.188*(j+1),.042,hi-lo-.17,.028,steel)
 x=b-.05 if sgn==1 else x0+.05
 for k in range(7):B('Riser guard',x,-3.9+1.3*k,1.14+n*.188,.038,.038,1.01,frame)
 for z in (1.15,1.64):rod('Chorus rail',(x,-3.91,z+n*.188),(x,3.91,z+n*.188),.024,frame,i)
for x,s in [(.38,1),(-2.18,-1)]:
 for j in range(9):
  y=-2.77+.66*j
  for k in range(3):
   z=.93+k*.5
   B('Exhibition shelf',x,y,z,.245,.655,.027,wood)
   if (j+k)%2:
    disk('Award foot',x,y,z+.042,.09,.055,frame,i)
    for h,r in [(.108,.024),(.174,.054),(.21,.082),(.24,.098)]:disk('Award cup',x,y,z+h,r,.08 if h<.2 else .031,gold,i)
   else:
    B('Framed program',x,y,z+.186,.048,.239,.324,frame)
    B('Performance print',x-s*.026,y,z+.2,.009,.212,.224,[wine,teal,navy][j%3])
    for h in range(7):B('Program lines',x-s*.032,y,z+.26-.018*h,.006,.138 if h else .171,.005,cream)
for x,y,z,w in [(7,0,5.45,1080),(-7,0,4,420),(-7,-12,4,480),(-2,10,5,530),(-9,15,3.56,198),(-1,0,3.24,120),(-1,-6,3.25,137),(-8,8,3.5,140)]:
 bulb=bpy.data.lights.new('Room wash','POINT');bulb.energy=w;bulb.shadow_soft_size=1.;bulb.color=(1,.91,.81)
 ob=bpy.data.objects.new('Pendant diffuser Bailey',bulb);i.objects.link(ob);ob.location=(x,y,z);ob.visible_glossy=False
view((-22,27,3),(0,14,4),24)
view((-23,-1,2),(-11,8,3.8),24)
view((19,-17,15),(10,-11,7.3),32)
view((-7.72,8.7,2.27),(-2,13,2.65),19)
view((-3.6,10.8,2.22),(-1,15,3.19),20)
view((3,-3.85,2.31),(9,2,2),21)
view((6.26,.49,2.36),(7.8,2.21,1.53),31)
view((-.98,3.4,2.14),(-1,-2,1.93),21)
view((-4,3,2.25),(-8,-2,1.72),20)
view((-5,-9.8,2.29),(-8.3,-14,1.62),21)
view((-8.5,12.1,2.23),(-8.2,16,1.97),21)
for y in (12.47,13.74,15.02,16.31):
 for j in range(7):
  for k in range(3):B('Dedication engraving',.317,y,1.64+j*.255+.038*k,.005,.28+.066*cos(j+k),.01,cream)
label('PURDUE  MUSICAL  ORGANIZATIONS',.334,14.51,3.98,.157,gold,-pi/2)
for y in (12.51,13.53,14.55,15.58):
 for s in (-1,1):B('Club chair arm',-6.25,y+s*.336,1.05,.744,.116,.46,wood)
for j in range(5):
 y=12.33+j*1.28
 B('Lounge frame',-5.648,y,2.38,.076,.91,1.18,frame)
 B('Lounge mat',-5.694,y,2.38,.021,.84,1.11,linen)
 B('Recital poster',-5.709,y,2.38,.014,.694,.921,[wine,teal,navy][j%3])
 for k in range(12):B('Poster rhythm',-5.723,y-.28+.051*k,2.4,.01,.033,.13+.41*cos(j+k*.38)**2,gold)
for x,y in [(-10.41,14.36),(-7.43,17.43)]:
 study(x,y,1.39,.53)
for x,y in [(-10.2,-14.92),(-7.24,-14.92),(-4.29,-14.92),(-4.29,-12.25),(-10.2,-12.25)]:
 for j in range(8):
  u=x-.91+.26*j
  disk('Handbell lip',u,y,1.421,.087,.019,gold,i)
  disk('Bell crown',u,y,1.5,.051,.038,gold,i)
  for s in (-1,1):B('Hand strap',u+s*.024,y,1.575,.013,.024,.137,frame)
  B('Hand strap',u,y,1.64,.059,.024,.018,frame)
view((-10.96,16.67,2.25),(-6,13.89,2.15),25)
