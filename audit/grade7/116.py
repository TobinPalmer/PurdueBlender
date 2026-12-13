origin(-136.78,-691.19,88.66)
storey(0,.17,4.3)
slab(-8.45,8.44,.02,20.61,tile);ceiling(-8.45,8.44,.02,20.61)
teal=mat('Imaging teal',(.035,.30,.32))
wall('x',7,-8.4,8.4,[(-3,1.85),(5,1.45)],teal)
wall('y',1.7,7,20.6,[(10,1.6)])
wall('x',14,1.7,8.4,[(6,1.55)],blue)
counter(3.8,4.75,3.9,'PATIENT CHECK IN');plant(7,5);lounge(-4.3,3.4,blue)
label('M R I    /    IMAGING',3.2,6.88,3.13,.49,white)
for x in (-4,4):
 for y in (2,6,9,13,17,19):panel(x,y,3)
for x in (-6,6):
 B('Accent',x,20.5,2,4,.12,3.55,teal);gallery(x,20.4,2.35)
for x in (-5,-2,1):
 B('Inlaid stripe',x,13.8,.18,.09,12,.016,teal)
def ring(y,r,t,d,m):
 pts=[];fs=[]
 for k in range(64):
  a1=k*pi/32
  for dr,dy in [(0,0),(t,0),(t,d),(0,d)]:pts.append((-3+(r+dr)*cos(a1),y+dy,1.52+(r+dr)*sin(a1)))
  for q in range(4):
   b=k*4+q;c=k*4+(q+1)%4;fs.append((b,c,(c+4)%256,(b+4)%256))
 mesh('Scanner bore',pts,fs,m)
ring(15,.65,.71,2.16,white);ring(14.96,.66,.15,.045,teal);ring(14.91,.84,.04,.095,light)
B('Scanner base',-3,16,.42,2.25,2,.5,white)
B('Patient pedestal',-3,13.39,.59,.68,2.4,.82,white)
B('Sliding bed',-3,13.7,1,.77,3.58,.13,blue)
B('Cushion',-3,14.4,1.13,.56,.37,.13,linen)
for x in (-4.04,-1.96):B('Status',x,14.96,1.64,.32,.12,.23,navy)
table(4.6,12.3,4);screen(4.6,13.88,3)
for x in [3.5,4.6,5.7]:terminal(x,12.3);chair(x,11.54,pi,blue)
kitchen(2.5,19.94);bath(4,16)
B('Entry roof',0,-1.32,3.46,7,2.91,.24,frame)
for x in (-3.19,3.19):B('Entry column',x,-2.48,1.72,.21,.21,3.44,steel)
B('Fascia',0,-2.74,3.58,7,.18,.71,teal)
label('PURDUE    /    MRI',0,-2.85,3.58,.38,white)
for x in (-7,-4.7,4.7,7):
 B('Glazing',x,-.12,2.27,1.67,.32,2.11,glass);trim(x,-.24,1.67,2.11,1.215)
for x in [-8.54,8.54]:
 for y in range(1,21,3):B('Blade',x,y,2.47,.37,.2,4.7,stone)
 B('Coping',x,10.3,5.18,.45,21.1,.18,frame)
for y in (6,14):
 B('Air handler',-3,y,5.72,4,3,1.17,steel)
 for k in range(8):B('Louver',-3,y-1.52,5.28+k*.119,3.69,.12,.062,frame)
 for x in (-4,-2):disk('Fan',x,y,6.34,.78,.14,frame)
view((10,-14,3.2),(0,0,2.2),25)
view((-7,9,1.94),(-3,15,1.45),26)
view((2.23,8.3,1.84),(4.8,13,1.44))
view((-.7,1,1.82),(3,6,1.9))
B('Door divide',0,-.19,1.37,.09,.18,2.58,frame)
for x in [-.17,.17]:B('Pull handle',x,-.28,1.33,.045,.12,.72,steel)
B('Entrance bulkhead',0,-.48,3.95,5.86,.98,1.02,frame)
label('MAGNETIC RESONANCE',0,-.99,4.22,.24,white)
