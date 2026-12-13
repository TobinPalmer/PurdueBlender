# MRI1. Replace the generic east-facing storefront with the FID 918 envelope.
origin(-147.2623,-690.9442,-1.3405)
for ob in list(asset.all_objects):
 if ob.type in ['MESH','FONT','CURVE','LIGHT']:remove(ob)
masonry(brick)
level='FID918'
taupe=mat('Anodized champagne',(.33,.265,.181),.29,.58)
rubber=mat('EPDM',(.175,.176,.168),.78)
X=10.3567;Y=8.5345
def elevation(side,openings,lamps):
 L=2*(X if side=='S' else Y)
 def place(u,o):
  if side=='S':return (u-X,-Y-o)
  if side=='E':return (X+o,u-Y)
  return (-X-o,Y-u)
 def part(name,l,r,z,Z,d,m,o):
  x,y=place((l+r)/2,o)
  if r>l and Z>z:B(name,x,y,(z+Z)/2,r-l if side=='S' else d,d if side=='S' else r-l,Z-z,m)
 def fill(l,r,z,Z):
  for low,high,m,lip in [(0,1.016,brick,0),(1.016,1.219,stone,.014),(1.219,2.371,brick,0),(2.371,2.574,stone,.012),(2.574,3.59,brick,0),(3.59,3.793,stone,.035),(3.793,4.064,brick,0),(4.064,4.267,stone,.035),(4.267,4.606,brick,0),(4.606,4.72,stone,.025)]:
   part('Facade',l,r,max(low,z),min(high,Z),.4+lip,m,-.2+lip/2)
 last=.4 if side=='S' else 0
 for l,r,t in openings:
  fill(last,l,0,4.72);last=r
  z=1.219 if t=='win' else 0
  fill(l,r,0,z);fill(l,r,2.371,4.72)
  part('Glass' if t!='service' else 'Steel door',l,r,z,2.371,.041,sage if t=='service' else glass,-.15)
  for u in [l+.028,r-.028]:part('Reveal',u-.028,u+.028,z,2.371,.091,taupe,-.13)
  for h in [z,2.316]:part('Rail',l,r,h,h+.055,.085,taupe,-.13)
  if t=='win':
   for k in range(34):part('Venetian blind',l+.041,r-.041,1.24+.032*k,1.263+.032*k,.029,linen,-.242)
   part('Headbox',l,r,2.29,2.356,.073,white,-.22)
   for u in [l+.167,r-.167]:part('Blind tape',u,u+.008,1.242,2.311,.009,cream,-.216)
  else:
   u=l+1.2 if t=='main' else r-.055
   part('Stile',u-.058,u+.053,0,2.371,.108,taupe,-.109)
   part('Kick',l,u,0,.25,.108,taupe,-.106)
   part('Crash bar',l+.093,u-.082,.998,1.062,.079,steel,-.247)
   part('Handle',u-.16,u-.121,.864,1.325,.063,steel,.031)
   for h in [.896,1.284]:part('Spacer',u-.16,u-.121,h,h+.033,.133,steel,-.04)
   part('Threshold',l,r,0,.069,.434,steel,-.17)
 fill(last,L-(.4 if side=='S' else 0),0,4.72)
 for u in lamps:
  part('Wall light',u-.148,u+.148,2.861,3.037,.147,frame,.074)
  part('Lens',u-.131,u+.131,2.831,2.872,.129,light,.087)
 for u in {'S':[2.6,10.92,17.9],'E':[5.73,11.66],'W':[5.8,11.6]}[side]:
  for z,Z in [(0,1.016),(1.219,2.371),(2.574,3.59),(3.793,4.064),(4.267,4.606)]:part('Control joint',u-.008,u+.008,z,Z,.009,dark,.003)
elevation('S',[(3.45,4.6,'win'),(5.68,6.83,'win'),(8.45,10.27,'main'),(11.05,12.17,'win'),(13.12,14.24,'win'),(15.36,16.48,'win')],[9.33])
elevation('E',[(.85,2,'win'),(3.55,4.55,'door'),(10.05,11.2,'win')],[4.05,10.75])
elevation('W',[(3.72,4.72,'service'),(12.82,13.97,'win')],[4.05])
label('MRI',-9.737,-8.58,3.329,.513,silver)
label('MRI',-10.407,-7.77,3.329,.513,silver,-pi/2)
B('Reader',.123,-8.582,1.05,.141,.093,.245,frame)
B('Status',.123,-8.632,1.102,.08,.014,.021,light)
B('Outlet',.442,-8.568,.48,.131,.075,.152,silver)
B('Service wall',0,Y-.2,1.56,2*X-.8,.4,3.12,brick)
B('Box gutter',0,Y-.085,3.22,2*X-.8,.293,.2,taupe)
for x in [-8.93,0,8.93]:
 rod('Downpipe',(x,Y+.065,.13),(x,Y+.065,3.21),.056,taupe)
 for z in [.45,1.49,2.78]:disk('Collar',x,Y+.065,z,.068,.041,steel)
for y in [4.17,4.51,4.85]:
 rod('Riser',(X+.076,y,.15),(X+.076,y,4.878),.044,silver)
 rod('Turn',(X+.076,y,4.878),(X-.67,y,4.878),.044,silver)
 rod('Return',(X-.67,y,4.878),(X-.67,y,3.38),.044,silver)
level='Roof'
for k in range(4):
 b=-8.14+k*4.17;t=b+4.17
 mesh('Membrane',[ (x,y,3.453-.0206*y) for x,y in [(-9.97,b),(9.97,b),(9.97,t),(-9.97,t)]],[(0,1,2,3)],rubber)
 if k:B('Weld seam',0,b,3.458-.0206*b,19.92,.058,.014,roof)
for x,y,w,d,h in [(-5.01,5.72,2.1,1.95,4.56),(-4.57,2.87,2.15,1.8,4.78),(-5.1,-3.67,2.25,1.55,4.68),(8.09,3.35,2.55,1.55,4.85)]:
 z=3.453-.0206*y
 B('Isolation curb',x,y,z+.068,w-.16,d-.16,.22,frame)
 B('RTU',x,y,(z+.167+h)/2,w,d,h-z-.167,white)
 B('Top flange',x,y,h-.031,w+.054,d+.054,.062,silver)
 u=x+(.442 if x<0 else -.518);v=y-.19
 disk('Fan',u,v,h+.009,.432,.019,frame)
 for k in range(-8,9):
  r=math.sqrt(.431**2-(k*.05)**2)
  B('Grille',u,v+.05*k,h+.032,2*r,.014,.018,steel)
  B('Grille',u+.05*k,v,h+.048,.014,2*r,.018,steel)
 for k in range(11):B('Intake',x,y-d/2,z+.282+.069*k,w*.827,.033,.033,frame)
for x,y,h in [(.23,6.72,4.15),(4.8,-.55,4.94),(-7.94,-2.25,4.15)]:
 z=3.453-.0206*y
 B('Flashing',x,y,z+.06,.372,.372,.151,steel)
 disk('Stack',x,y,(z+h)/2,.108,h-z,silver)
 disk('Cowl',x,y,h,.157,.047,white)
B('Exhaust',4.5,3.37,3.648,.82,.82,.58,steel)
B('Hood',4.5,3.37,3.934,.94,.94,.07,white)
storey('Imaging',.069,3.05)
rect('Floor',-9.967,9.967,-8.14,8.14,.0345,.069,tile)
ceiling(-9.968,9.968,-8.14,8.14)
wall('x',-3.08,-9.96,9.96,[(-7.79,1.25),(-2.69,1.18),(2.69,1.18),(7.79,1.25)],teal)
wall('y',0,-3.08,8.14,[],cream)
counter(-.25,-5.064,3.348,'PURDUE IMAGING')
label('MRI   /   RESEARCH',0,-3.211,1.978,.303,white)
for x in [-1.62,1.62]:
 for k in range(6):B('Fins',x+k*.063*(1 if x>0 else -1),-3.227,1.469,.037,.073,2.59,wood)
for x in [-8.1,5.79]:
 sofa(x,-3.86,blue)
 table(x,-5.136,1.49,.63,wood)
 books(x,-5.15,.895)
 for dx in [-.69,.69]:chair(x+dx,-6.195,pi,teal)
 panel(x,-5.176)
for x in [-2,2]:panel(x,-6.08)
def ring(x,y,z,profile,m):
 n=72
 verts=[(x+r*cos(2*pi*k/n),y+dy,z+r*sin(2*pi*k/n)) for r,dy in profile for k in range(n)]
 faces=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(len(profile)-1) for k in range(n)]
 ob=mesh('Magnet housing',verts,faces,m)
 for f in ob.data.polygons:f.use_smooth=True
for s in [-1,1]:
 x=4.91*s;y=5.21
 accent=teal if s<0 else blue
 wall('y',s*6.84,-3.08,.865,[( -.99,1.05)],cream)
 for l,r in [(.01,3.47),(6.33,6.94)]:
  block('Shielding',min(s*l,s*r),max(s*l,s*r),.78,.94,.069,2.94,cream)
 for z,Z in [(.069,1.09),(2.187,2.95)]:B('Observation wall',x,.86,(z+Z)/2,2.91,.16,Z-z,accent)
 B('Observation pane',x,.86,1.636,2.86,.047,1.116,glass)
 for z in [1.088,2.177]:B('Frame',x,.86,z,2.967,.252,.074,steel)
 for dx in [-1.428,1.428]:B('Frame',x+dx,.86,1.633,.066,.253,1.09,steel)
 wall('x',.86,min(6.94*s,9.97*s),max(6.94*s,9.97*s),[(8.24*s,1.52)],white)
 label('118A' if s<0 else '122A',s*4.71,-3.209,1.887,.243,white)
 table(x,.246,3.12,.87,wood)
 for dx in [-.74,.74]:
  terminal(x+dx,.31);chair(x+dx,-.647,pi,accent)
  for j in range(3):
   for r,m in [(.077,frame),(.059,stone),(.042,blue)]:
    rod('Console graphic',(x+dx+(j-1)*.179,.251+r*.1,1.263),(x+dx+(j-1)*.179,.248+r*.1,1.263),r,m,N=24)
 panel(x,-1.244)
 z=1.405
 ring(x,y,z,[(.43,-.883),(.503,-.929),(.698,-.937),(1.058,-.872),(1.2,-.752),(1.24,-.62),(1.24,.646),(1.149,.786),(.55,.786),(.43,.692),(.43,-.883)],white)
 ring(x,y,z,[(.469,-.931),(.495,-.95),(.548,-.954),(.588,-.941)],light)
 ring(x,y,z,[(.606,-.945),(.631,-.959),(.67,-.95),(.69,-.94)],accent)
 B('Base',x,y,.355,2.35,1.6,.571,white)
 for dx in [-.894,.894]:
  B('Control',x+dx,y-.903,z,.248,.048,.219,frame)
  B('Readout',x+dx,y-.936,z+.034,.206,.021,.092,accent)
  for k in range(3):B('Switch',x+dx+(k-1)*.061,y-.937,z-.062,.035,.021,.032,light)
 B('Table foot',x,3.139,.167,.78,2.1,.183,stone)
 B('Lift',x,3.199,.569,.45,1.667,.711,white)
 B('Rail',x,3.244,.91,.619,2.373,.077,accent)
 B('Upholstery',x,3.31,1.007,.594,2.508,.119,linen)
 B('Pillow',x,4.115,1.118,.473,.45,.119,white)
 for dx in [-1.76,1.76]:
  B('Light tray',x+dx,4.512,2.901,.28,5.54,.049,accent)
  B('Diffuser',x+dx,4.51,2.867,.173,5.487,.029,light)
 for k in range(7):
  B('Ceiling inset',x,2.542+.568*k,2.891,2.522,.553,.058,light)
 for dx in [-3.574,3.574]:
  B('Storage',x+dx,7.684,1.291,1.827,.742,2.44,white)
  for k in range(4):
   u=x+dx+(k-1.5)*.441
   B('Locker',u,7.286,1.301,.428,.041,2.322,wood)
   B('Pull',u+.144,7.244,1.218,.034,.046,.257,steel)
 for u,v in [(x,3.21),(x,6.04),(x,-1.25),(x,-5.78)]:
  data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=71;data.shadow_soft_size=.52;data.color=(1,.9,.78)
  ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(u,v,2.62)
view((-16,-24,2.88),(-3,-8,2.15),23)
view((22,-12,3.2),(9,0,2.12),22)
view((1,21,5.64),(0,8,2.34),19)
view((-1.53,-7.929,1.72),(.29,-3.62,1.42),18)
view((-8.313,1.43,1.655),(-4.919,4.71,1.232),22)
view((3.32,-2.68,1.54),(5,.8,1.373),20)
view((8.99,2.43,1.655),(4.746,4.81,1.441),21)
level='Finishes'
B('North lining',0,8.096,1.517,19.91,.094,2.94,cream)
for x in [-4.91,4.91]:
 m=teal if x<0 else blue
 B('Feature wall',x,8.03,1.494,5.286,.08,2.858,m)
 for k in range(19):B('Vertical joint',x-2.56+.284*k,7.978,1.491,.014,.028,2.85,frame)
 for z in [.174,2.786]:
  B('Rail',x,7.943,z,5.217,.074,.087,white)
 B('Wall wash',x,7.88,2.742,5.19,.045,.045,light)
 for y in [2.156,6.54]:
  u=-.113 if x<0 else .113
  B('Panel trim',u,y,1.619,.077,1.605,1.116,wood)
  B('Art mat',u*1.41,y,1.619,.035,1.528,1.03,linen)
  for k in range(13):
   h=.39+.25*sin(.39*k)
   B('Relief',u*1.64,y-.631+k*.106,1.224+h/2,.022,.093,h,[teal,sage,blue][k%3])
 for dx in [-.319,.319]:
  B('Table trim',x+dx,3.157,.909,.031,2.148,.033,steel)
 for dx in [-.204,.204]:
  B('Pillow',x+dx,4.121,1.197,.088,.428,.143,cream)
 for dx in [-.74,.74]:
  for k in range(5):B('Key row',x+dx,.043+.024*k,.925,.396,.016,.012,steel)
  B('Foot',x+dx,.314,.898,.304,.148,.023,frame)
 for u in [-1.341,1.341]:B('Console end',x+u,.221,.454,.052,.797,.774,wood)
for j in range(33):B('Ceiling grid',-9.754+j*.6096,0,2.937,.012,16.28,.011,stone)
for j in range(27):B('Ceiling grid',0,-7.925+j*.6096,2.936,19.92,.012,.011,stone)
for x in [-7.79,-2.69,2.69,7.79]:
 w=1.11 if abs(x)<4 else 1.19
 B('Door',x,-3.018,1.246,w,.055,2.356,wood)
 B('Door trim',x,-3.061,1.61,.316,.057,.747,steel)
 B('Vision panel',x,-3.104,1.61,.265,.034,.693,navy)
 B('Push plate',x+w*.372,-3.071,1.095,.118,.06,.419,steel)
 B('Handle',x+w*.31,-3.127,1.103,.198,.071,.036,frame)
for x in [2.93,-4.29]:
 disk('Planter',x,-4.13,.362,.285,.586,stone)
 for k in range(14):
  t=k*2.4;u=x+.26*cos(t);v=-4.13+.26*sin(t);z=.872+.039*k
  rod('Stem',(x,-4.13,.598),(u,v,z),.013,pine)
  leafball(u,v,z,.129,moss if k%2 else jade)
view((1.46,-7.32,1.57),(5.66,-4.143,1.45),20)
view((-2.87,-1.857,1.66),(-5.36,.46,1.39),19)
