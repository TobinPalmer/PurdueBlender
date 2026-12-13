# Long north-south teaching block and the smaller east vestibule.
for j in range(3):
 storey(j,.15+3.73*j,3.73)
 slab(-25.85,1.87,-25.64,26.42,tile,(-15,-12.2,20,24.32) if j else None)
 slab(1.87,12.72,-8.55,9.42,wood)
 slab(3.24,12.68,9.42,12.42,tile);slab(3.32,12.68,-11.33,-8.55,tile)
 if j==2:ceiling(-25.85,1.87,-25.64,26.42);ceiling(1.87,12.65,-8.55,9.42)
 if j<2:stair(-13.6,20,3.73)
 else:rail(-13.6,24.35,2.95)
 for y in range(-24,25,4):panel(-11.75,y)
 for x in [-15.25,-9.6]:
  wall('y',x,-25.62,26.35,[(y,1.7) for y in [-21,-11,0,10,21]],cream)
 for lo,hi in [(-25.6,-15.4),(-15.4,-5.2),(-5.2,5.2),(5.2,15.7),(15.7,26.3)]:
  for x in [-20.55,-3.92]:
   if hi<26:wall('x',hi,x-5.27,x+5.27,(),sage if x< -10 else cream)
   if x>-10 and lo<0<hi:
    continue
   if x< -10 and hi>25:
    lounge(x,lo+4,blue);library(x,hi-.42);gallery(x+3,hi-.14);continue
   seminar(x,lo+2.65,3,3,(j+int(hi))%2==0)
   screen(x,hi-.21,3.4);table(x+3,hi-1.24,1.72,.75)
   label('HAAS   /   '+str(100*(j+1)+int(hi+30)),x,hi-.22,F+2.86,.25,dark)
 for x in (-6,-2,2,6,10):panel(x,0)
 counter(6,4.4,4.4,'FELIX HAAS HALL' if not j else 'STUDENT SERVICES')
 wall('x',6.2,2.05,12.6,[(10,1.6)],navy)
 label('PURDUE   /   '+str(j+1).zfill(2),6,6.08,F+2.28,.48,gold)
 lounge(6,-4.75,blue);plant(10.6,4.8);plant(3,4.9)
 for x in [-8,-4,0]:B('Wayfinding inlay',x,0,F+.006,.12,3.1,.012,gold)
view((2.8,-1.3,1.78),(6,5.3,1.68))
view((-23.9,-24.4,1.86),(-20,-16,1.54))
view((-17.3,16.8,5.55),(-20.8,22,5.15))
view((-12,-17,1.8),(-12,1,1.5))
