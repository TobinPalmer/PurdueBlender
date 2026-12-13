masonry(bpy.data.materials.get('Beering_Purdue_Red_Brick'))
for o in list(asset.all_objects):
 if not o.name.startswith(('Tark_Win_','Tark_Sill_')):continue
 _,kind,side,wing,*rest=o.name.split('_')
 l,r,b,t,z,h=bounds(o)
 x=(l+r)/2;y=(b+t)/2
 if side in ('West','East'):
  shaft='Upper_Brick_Shaft' if wing=='SW' else 'Brick_Shaft'
  wall=bpy.data.objects[f'Tark_{wing}_Wing_{shaft}']
  inv=wall.matrix_world.inverted();sgn=1 if side=='East' else -1
  hit,point,_,_=wall.ray_cast(inv@Vector((sgn*70,y,6)),inv.to_3x3()@Vector((-sgn,0,0)))
  if hit:
   X=(wall.matrix_world@point).x
   o.location.x+=X-x;x=X
 if kind=='Sill':continue
 ang={'East':pi/2,'West':-pi/2,'North':pi,'South':0}[side]
 if side=='East' and wing=='NE':x=41.1
 if side=='West' and wing=='NW':x=-46.6
 w=max(r-l,t-b)
 def bay(u,v,f,W,D,H,m):B('Awning sash',x+u*cos(ang)+v*sin(ang),y+u*sin(ang)-v*cos(ang),f,W,D,H,m,ang)
 bay(0,.105,(h+z)/2,w,.048,h-z,vision)
 bay(0,.112,z-.54,w,.078,.77,coral)
 for u in [-w/2,w/2]:bay(u,.153,z+.358,.055,.122,2.55,silver)
 for u in [-.26,.26] if w>1.3 else [0]:bay(u,.155,z+.79,.046,.075,1.59,silver)
 for f in [z-.933,z-.159,z,z+.55,z+1.104,h]:bay(0,.153,f,w+.068,.072,.044,silver)
 bay(0,.145,h+.053,w+.14,.275,.076,stone)
for j in range(4):
 for x,y,n,p in [(-40.1,17.18,7,5.95),(34.55,17.18,7,5.95),(-41.1,-54.27,7,5.95),(34.4,-43.21,5,6.11)]:
  if j or x>-41:residence(x,y,n,p,.17+3.8*j,j,12.65)
for j in range(8):
 x=-18.55+4.5*j
 B('Loggia fin',x,33.58,3.37,.28,1.09,3.88,stone)
 if j==7:break
 for u in [1.125,3.375]:
  if j==3:continue
  B('Enamel apron',x+u,33.227,1.937,2.2,.137,.96,coral)
  B('Loggia glass',x+u,33.23,3.78,2.21,.14,2.61,vision)
  for v in [-1.1,0,1.1]:B('Silver frame',x+u+v,33.332,3.262,.052,.11,3.76,silver)
  for z in [1.47,2.45,3.32,4.2,5.06]:B('Transom',x+u,33.332,z,2.26,.105,.059,silver)
for z in [1.44,5.14,5.55]:
 for x in [-11.96,6.04]:
  B('Coping',x,33.58,z,13.63,1.146,.18,stone)
for x in [-5.7,-4.56,-3.39,-2.22,-1.08]:B('Entrance stile',x,33.51,1.71,.074,.107,2.66,silver)
for x in [-5.12,-3.98,-2.81,-1.65]:B('Push bar',x,33.587,1.39,.98,.072,.061,silver)
label('T A R K I N G T O N    H A L L',-3.39,35.13,5.52,.401,frame,pi)
label('TARKINGTON HALL',34.55,64.66,11.98,.542,silver,pi)
for x,y in [(-39.7,40.75),(34.1,40.75),(-41.09,-30.75),(34.35,-25.2),(-3.388,5)]:
 B('Flashing',x,y,15.65,7.27,6.24,.55,steel)
 B('Cap',x,y,19.13,7.31,6.31,.12,steel)
 for s in [-1,1]:
  for k in range(20):B('Louver',x,y+s*3.19,16.14+.14*k,6.82,.18,.081,frame)
view((-16,63,4.3),(-3,32,3.89),30)
view((65,80,10),(34,52,8.4),31)
view((52,-53,3.68),(40,-36,4.87),31)
view((-35.69,23.6,1.81),(-36.17,28,1.28),18)
view((-36,28.25,1.92),(-36.38,24.6,1.24),19)
view((32.91,35.43,5.67),(30.47,39.1,5.27),18)
view((-9,-7.47,9.39),(-4,-1.25,9.16))
# Upper rooms in the existing tall pavilion need daylight above the historic loggia.
for z in [6.48,9.96,13.74]:
 for j in range(7):
  x=-16.3+4.5*j
  B('Lounge light',x,33.11,z,3.99,.19,1.63,vision)
  for u in range(5):B('Frame',x+u-.5*4,33.23,z,.063,.093,1.69,silver)
  for v in [-.84,.28,.84]:B('Transom',x,33.23,z+v,4.08,.093,.059,silver)
  B('Sill',x,33.25,z-.94,4.23,.59,.139,stone)
for x in [-40.1,34.55]:
 for y in [54.9]:
  xx=x+(-7.68 if x<0 else 7.6)
  sgn=-1 if x<0 else 1
  B('Stair tower',xx-sgn*.45,y,7.59,2.35,4.23,15.16,stone)
  B('Stair glass',xx+sgn*.76,y,7.82,.14,3.38,14.24,vision)
  for j in range(4):B('Mullion',xx+sgn*.88,y-1.68+j*1.12,7.82,.12,.064,14.31,silver)
  for j in range(9):B('Transom',xx+sgn*.88,y,.72+1.776*j,.12,3.46,.08,silver)
  B('Hood',xx,y,15.24,2.31,4.54,.23,stone)
for j in range(3):
 for x in [-15,-4,7]:
  for k in [-1,0,1]:
   B('Linear lens',x+2.8*k,-2.51,7.28+3.8*j,.22,9.26,.068,light)
view((34.56,24,5.84),(34.56,41,5.42),19)
