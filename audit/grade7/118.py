remove_schematic()
for ob in list(asset.all_objects):
 if ob.name.startswith('DCI_window_'):
  if 'glass' in ob.name:
   pts=[ob.matrix_world@Vector(v) for v in ob.bound_box]
   x,y,z=sum(pts,Vector())/8
   if max(p.x for p in pts)-min(p.x for p in pts)<.3:side(x,y,z-.79,1.13,1.58)
   else:sash(x,y,z-.79,1.13,1.58)
  bpy.data.objects.remove(ob,do_unlink=True)
for j in range(2):
 storey(j,.59+3.37*j,3.37)
 slab(-13,11.9,-15.31,-3.38,wood,(-12.48,-9.62,-8.3,-4) if j else None)
 slab(-6,6.95,-3.38,21.02,wood)
 if not j:stair(-11.04,-8.3,3.37)
 else:ceiling(-13,11.9,-15.31,-3.38);ceiling(-6,6.95,-3.38,21.02);rail(-11.05,-3.97,3)
 wall('x',-3.5,-6,6.95,[(.5,2.31)],navy)
 label('DELTA CHI',3.79,-3.61,F+2.31,.4,gold)
 for x in [-5,4]:
  lounge(x,-8,blue if x>0 else moss);plant(x+2,-4.2);gallery(x-1,-3.63,1.6)
 for x in [-10,-5,0,5,10]:library(x,-14.7);panel(x,-12.2)
 if j:hall(.46,-3.34,4,12.91,6.07,True)
 else:
  for x in (-3,3.8):
   for y in [0,4,8]:dining(x,y);pendant(x,y)
  wall('x',11,-6,6.95,[(0,2)],sage)
  kitchen(-5.2,20.45,13);table(0,16,6,1.46);panel(0,16,3.6)
  for x in [-3.5,4.1]:gallery(x,10.9,2.3)
for x in (-4,4):
 B('Chimney',x,12,8.45,1.1,1.51,3.42,brick);B('Cap',x,12,10.18,1.35,1.78,.24,stone)
for y in [-7.24,-10.04]:
 disk('Porch column',13.04,y,2.3,.14,3.86,white)
B('Porch',12.83,-8.64,4.3,1.61,3.44,.24,stone)
B('Plaque',13.65,-8.64,4.26,.12,3.45,.57,navy)
label('DELTA CHI',13.73,-8.64,4.26,.34,gold,pi/2)
view((30,-17,4),(11,-8,3.85),29)
view((10.3,-12.1,2.19),(3.3,-6,1.94))
view((-4.88,-2.5,2.23),(2,7,1.94))
view((4.82,-2.88,5.63),(4.2,1.56,5.04),18)
for ob in list(asset.all_objects):
 if ob.name.startswith('DCI_hipped'):bpy.data.objects.remove(ob,do_unlink=True)
def hip(l,r,b,t,p,q):
 corners=[(l,b,7.41),(r,b,7.41),(r,t,7.41),(l,t,7.41)]
 if l<-10:corners=corners[1:]+corners[:1]
 mesh('Slate roof',[*corners,(*p,10.16),(*q,10.16)],[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],roof)
 rod('Ridge',(*p,10.16),(*q,10.16),.104,frame)
hip(-13.71,12.52,-16,-1.58,(7.3,-8.79),(-8.5,-8.79))
hip(-6.8,7.63,-8.8,21.69,(.4,-5),(.4,16.1))
for ob in list(asset.all_objects):
 if ob.name.startswith('DCI_dormer_'):
  ob.location.x-=2
  if 'brick_face' in ob.name:
   y=(ob.matrix_world@Vector(ob.bound_box[0])).y+1.08
   B('Cheeks',9.16,y,8.21,2.16,2.14,1.56,brick)
   B('Dormer roof',9.16,y,9.08,2.22,2.45,.21,roof)
