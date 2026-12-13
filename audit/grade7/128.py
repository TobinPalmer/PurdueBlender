for ob in list(asset.all_objects):
 if 'schematic' in ob.name.lower() and 'penthouse' not in ob.name:bpy.data.objects.remove(ob,do_unlink=True)
for j in range(4):
 storey(j,-.85+j*3.9 if j else .04,3.9 if j else 3.01)
 slab(-30.35,31.29,-13.04,5.9,tile,(-30.35,-26.45,-11.94,-6.56) if j else None)
 slab(-24.56,-6.18,5.9,14,wood);slab(31.29,35.09,-3.26,5.9)
 if j==3:ceiling(-30.35,31.29,-13.04,5.9);ceiling(-24.56,-6.18,5.9,14)
 wall('x',-2.6,-30.25,31.26,[(x,2) for x in [-26,-16,-5,7,17,28]],navy)
 for x in [-25,-15,-5,5,15,25]:
  if x<25:wall('y',x+5,-2.6,5.87)
  if x==-15:
   seminar(x,1,3,5,True);screen(x,13.69,3)
  else:
   dining(x,1,blue);screen(x,5.64,3);panel(x,1,3);library(x-3,5.55)
  label('KRACH   /   '+str(100*(j+1)+x+30),x,-2.722,F+2.74,.33,gold)
  if x==-25:continue
  if x==-5 and not j:counter(-5,-6,5.6,'STUDENT SUCCESS')
  elif j or x!=5:lounge(x,-7.6,blue if x>0 else moss)
  plant(x+3.25,-4.2);panel(x,-11.56,3)
 for x in range(-3,35,3):sash(x,6.02,F+.79,1.98,2.28)
 for x in [-23,-20,-17,-14,-11,-8]:sash(x,14.14,F+.79,1.98,2.28)
 for y in (-1,2,4.5):side(35.2,y,F+.79,1.77,2.24)
for x in [-4,5,14,23]:hvac(x,1,15.71)
for x in range(-5,35,6):B('Vertical fin',x,6.27,7.36,.25,.72,16,stone)
view((-21,-33,3),(1,-13,4),27)
view((-10,-12.2,1.72),(-5,-4,1.62))
view((1,-11.65,4.77),(5,-7,4.4))
view((-18.8,-1.65,8.72),(-15,8,8.21))
B('Entry fascia',4.4,-16.33,3.18,8.16,.18,.72,navy)
label('KRACH LEADERSHIP CENTER',4.4,-16.45,3.18,.42,white)
for j in range(4):
 for y in [-12,-8.8,-5.65]:side(31.39,y,.81+j*3.9,1.91,1.92)
 for x in [-29,-26]:sash(x,9.76,.78+j*3.9,1.94,1.92)
 for y in [7.8,10.9]:side(-24.65,y,.91+j*3.9,1.53,1.94) if y>10 else None
storey(0,.04,3.01)
for x in (-8.6,-1.4):plant(x,-5.67)
for x in [-6,-4]:pendant(x,-6,.57,.36)
label('PURDUE',-8.5,-2.73,1.86,.69,white)
for x in [1.9,6.9]:B('Lobby inlay',x,-8,.048,.17,10,.011,gold)
B('Landing base',4.4,-16.4,-.52,7.65,4.52,1.02,stone)
for j in range(4):
 for y in [-4,-1,2,5]:
  x=-35.19+(y+6.88)*.365
  B('West stair glazing',x,y,.94+j*3.9,.48,2.22,2.64,glass,-.35)
  for dz in [-1.35,0,1.35]:B('Stair trim',x,y,.94+j*3.9+dz,.62,2.44,.11,stone,-.35)
