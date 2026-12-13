origin(433.611,-390.894,177.91)
plum=mat('Mulberry',(.28,.055,.115))
for j in range(2):
 storey(j,.39+3.87*j,3.87 if not j else 3.28)
 slab(1,43,.05,19.85,wood,(2,4.8,14,18.4) if j else None)
 slab(1.7,22,19.85,24.8,tile)
 if j:ceiling(1,43,.05,19.85)
 else:stair(3.4,14,3.87)
 wall('x',13,1,43,[(3,1.6),(17,1.6),(27,1.6),(39,1.6)],moss)
 for x in [8,19,30,40]:
  for y in [3,8,15]:panel(x,y,3)
  if j:
   lounge(x,6,blue);kitchen(x-3,12.4);gallery(x+3,12.89)
   if x<30:wall('y',x+5,0,13,[(3,1.3)])
  else:
   for y in [7,10.4]:
    for dx in [-2.4,0] if x==40 else [-2.4,0,2.4]:library(x+dx,y)
   label(['FICTION','ART & DESIGN','HISTORY','USED BOOKS'][[8,19,30,40].index(x)],x,12.85,3.36,.36,linen)
  if x!=40:suite(x,17,1) if j else library(x,19)
 for x in [12,23,34]:wall('y',x,13,19.85)
 for x in [7,14,19]:table(x,22)
storey(0,.39,3.87)
counter(15,3.25,4.5,"VON’S BOOKS")
for x in [5,8,24,27,34,37]:
 table(x,3)
 for k in range(8):
  for l in range(3):B('New releases',x-.88+.25*k,2.72+.31*l,1.23+.017*((k+l)%3),.213,.28,.07+.034*((k+l)%3),[gold,blue,linen,plum,moss][(k*3+l)%5])
 pendant(x,3,1.27)
for x,t in [(5,'RECORDS'),(15,'BOOKS'),(26,'GIFTS'),(37,'COMICS')]:
 B('Painted fascia',x,-.24,3.98,9.8,.27,.8,moss)
 label("VON'S    /    "+t,x,-.395,3.98,.49,linen)
 for k in range(32):
  u=x-4.65+.30*k
  B('Canvas',u,-.8,3.53,.3,1.41,.1,plum if k%2 else linen)
  B('Valance',u,-1.47,3.39,.3,.08,.26,plum if k%2 else linen)
 for dx in [-4.72,4.72]:B('Pilaster',x+dx,-.22,1.78,.26,.34,3.48,brick)
for k in range(87):B('Dentil',.26+.5*k,-.22,8.12,.26,.29,.21,stone)
B('Cap',21.75,-.06,8.46,43.62,.53,.12,stone)
for x in (5,14,22,30,39):
 B('Roof light',x,12,8.15,3.8,2.55,.67,frame)
 for k in range(5):B('Skylight',x-1.47+.735*k,12,8.5,.68,2.4,.045,blue)
view((3,-15,4),(16,0,3.4),27)
view((11,.9,2),(15,5,1.76))
view((23.5,4.4,2),(27,7,1.75))
view((16,1,5.94),(20,9,5.5))
for u,v,l in [(1.3,26.2,9),(11,25.52,12),(23,20.13,20.5)]:
 for k in range(int(l/4)):
  x=u+2+k*4
  B('Upper sash',x,v,5.58,1.52,.33,1.56,glass);trim(x,v+.19,1.52,1.56,4.8)
  B('Service lintel',x,v,3.06,2.9,.68,.18,stone)
  B('Delivery shutter',x,v,1.53,2.5,.32,2.95,steel)
  for j in range(14):B('Slat',x,v+.18,.23+j*.19,2.49,.05,.035,frame)
  B('Drain pipe',x+1.78,v+.23,4,.14,.15,8,frame)
for x in (4,15,25,36):
 for dx in (-1.1,0,1.1):B('Window bars',x+dx,-.25,2,.055,.12,2.7,frame)
 B('Transom',x,-.25,2.69,3.45,.12,.09,frame)
