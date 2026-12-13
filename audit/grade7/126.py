remove_schematic()
for j in range(3):
 storey(j,.17+3.14*j,3.14)
 slab(-13.48,13.48,-14.8,-3.71,wood,(9.72,12.52,-9,-4.68) if j else None)
 if j<2:
  stair(11.12,-9,3.14)
  for x in [-10.8,10.8]:
   slab(x-2.73,x+2.73,-3.66,16.2)
   for y in [0,5.7,11.4]:
    if j:suite(x-.44,y+.34,1)
    else:dining(x,y);gallery(x,y+2.62)
    wall('x',y+2.74,x-2.68,x+2.68,[(x+2,1.19)],sage)
    panel(x,y)
    side(x-2.78*(1 if x>0 else -1),y,F+.78)
   if j:ceiling(x-2.72,x+2.72,-3.6,16.2)
  slab(-8,8,10.8,16.22);lounge(-4,13.48,blue);kitchen(1,15.68,7);dining(4,12.7)
  for x in [-12,-9,-6,-3,0,3,6,9,12]:sash(x,16.3,F+.74)
 else:ceiling(-13.48,13.48,-14.8,-3.71);rail(11.12,-4.64,3)
 wall('x',-9.48,-13.44,13.44,[(x+(1.93 if j else 0),1.1) for x in [-10.72,-5.36,0,5.36,10.72]],sage)
 for x in [-10.72,-5.36,0,5.36,10.72]:
  if j:
   suite(x-.46,-11.64,1)
   if x<10:wall('y',x+2.68,-14.8,-9.45)
  else:dining(x,-12.36)
  panel(x,-12.4)
 for x in [-9,-2,5]:
  lounge(x,-6.63,moss if x==-2 else blue);gallery(x,-3.8)
 for x in [-6,1]:plant(x,-4.44)
 for x in [-11,-7,-3,3,7,11]:
  if j==2 or abs(x)<8:sash(x,-3.65,F+.69)
for x in (-10.8,10.8):
 B('Wing cap',x,6.34,6.72,5.92,20.45,.18,stone)
 for y in [1,9]:hvac(x,y,6.8)
B('Cornice',0,13.54,6.72,16,5.91,.18,stone)
view((12,-34,4),(0,-14,4),24)
view((-12.6,-14.1,1.81),(-6,-11,1.32))
view((1.84,-8.85,1.65),(5,-6,1.31),17)
view((-.65,-14.4,4.95),(0,-10,4.64),17)
