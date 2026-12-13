origin(433.611,-390.894,177.91)
for ob in list(asset.all_objects):
 if ob.type!='EMPTY':remove(ob)
exec(detail[detail.index('def rack'):].split('\ndef ')[0])
masonry(brick)
level='State'
butter=mat('Painted biscuit brick',(.72,.632,.426))
brown=mat('Oxide brown',(.13,.062,.037))
pink=mat('Sign rose',(.61,.18,.24))
lilac=mat('Periwinkle',(.285,.256,.49))
def strip(x0,x1,y,z,h,d,m):B('Moulding',(x0+x1)/2,y,z,x1-x0,d,h,m)
# West gable and the two descending rear roof steps.
for l,r,depth,h in [(0,10.32,26.14,4.28),(10.32,23.63,18.35,12.26),(23.63,43.49,20.11,10.24)]:
 block('Back',l,r,depth-.24,depth,0,h,brick)
 for x in (l+.11,r-.11):
  if 10<x<24:
   if x<11:block('Party wall',x-.11,x+.11,0,depth,4.08,h,brick)
   else:
    block('Party wall',x-.11,x+.11,0,6,4.08,h,brick)
    block('Party wall',x-.11,x+.11,7.65,depth,4.08,h,brick)
    block('Header',x-.11,x+.11,6,7.65,6.76,h,brick)
  else:B('Party wall',x,depth/2,h/2,.22,depth,h,butter if x>43 else brick)
 if l<23:
  block('Roof',l,r,0,depth,h-.15,h,roof)
  for x in (l+.11,r-.11):B('Coping',x,depth/2,h+.13,.29,depth,.28,brick)
 if h>5:
  block('Upper front',l,r,0,.29,4.06,h,butter)
  for z,t,d,m in [(h-.12,.23,.56,dark),(h-.34,.087,.74,frame),(h-.73,.095,.39,dark),(h-2.1 if l>23 else 11.13,.16,.37,dark)]:
   strip(l,r,-.091,z,t,d,m)
  for j in range(round((r-l)/.32)):B('Dentil',l+.15+j*.32,-.21,h-.54,.113,.34,.31,dark)
for l,r,h in [(10.32,23.63,12.26),(23.63,43.49,10.24)]:
 for j in range(6 if l<23 else 10):
  x=l+(r-l)*(j+.5)/(6 if l<23 else 11)
  if l>23:x=43.49-[2.06,4.85,6.4,8.75,10.2,12.55,14,16.3,18.25,19.3][j]
  for z,t in ([(5.9,2.5),(9.35,2.4)] if l<23 else [(6.05,2.8)]):
   B('Window surround',x,-.075,z,1.034,.17,t+.13,dark)
   B('Sash',x,-.169,z,.919,.036,t-.06,vision)
   B('Meeting rail',x,-.2,z,1.04,.067,.064,brown)
   B('Sill',x,-.169,z-t/2,1.26,.29,.13,stone)
  if j< (5 if l<23 else 10):
   u=l+(r-l)*(j+.5)/(5 if l<23 else 10)
   if l>23:u=x
   B('Frieze',u,-.084,11.61 if l<23 else 8.625,.9,.15,.49,frame)
   for k in range(5):B('Vent',u,-.17,(11.46 if l<23 else 8.47)+k*.078,.86,.08,.029,brown)
 for x in ([l+.23,r-.23,(l+r)/2] if l<23 else [43.49-u for u in [.23,3.67,7.58,11.37,15.18,17.42]]):
  B('Quoin',x,-.12,(h+3.74)/2,.37,.38,h-4.1,dark)
  for j in range(16):B('Capital',x,-.22,4.39+j*.31,.46,.25,.115,brown)
for j in range(2):
 y0,y1=10.05*j,10.05*(j+1)
 z0,z1=(10.24,13.52) if not j else (13.52,10.24)
 mesh('West pitch',[(x,y,z+dz) for dz in (-.18,0) for y,z in [(y0,z0),(y1,z1)] for x in [23.59,43.6]],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],roof)
for x in (23.64,43.48):
 mesh('Gable',[(x,0,10.19),(x,20.1,10.19),(x,10.05,13.52)],[(0,1,2)],butter)
for y0,y1,h in [(18.35,21.25,7.19),(21.25,25.98,3.99)]:
 for x in [10.49,22.93]:B('Rear wing',x,(y0+y1)/2,h/2,.31,y1-y0,h,brick)
 block('Loading roof',10.34,23.08,y0,y1,h-.17,h,roof)
 B('Rear wall',16.71,y1,h/2,12.74,.22,h,brick)
for x in [13.56,19.93]:
 B('Shutter',x,26.14,1.57,4.6,.12,3.14,steel)
 for j in range(19):B('Slat',x,26.23,.12+.155*j,4.61,.042,.039,frame)
for x,q,ys,levels in [(43.49,1,[3,5.5,8,10.5,13,15.5],[6.07]),(10.32,-1,[5.6,9.2,13.4,16.4],[5.91,9.32]),(0,-1,[9.3,12.9,16.5,20,23.4],[2.27])]:
 for y in ys:
  for z in levels:
   w=2.24 if x==0 else 1.09
   B('Side frame',x+q*.038,y,z,.12,w+.18,2.27,dark)
   B('Side glass',x+q*.112,y,z,.045,w,2.11,vision)
   for k in range(1,5):B('Side lights',x+q*.15,y,z-.99+k*.4,.084,w,.059,frame)
   for k in range(1,4):B('Steel lights',x+q*.159,y-w/2+k*w/4,z,.06,.049,2.15,frame)
   B('Stone sill',x+q*.137,y,z-1.13,.31,w+.32,.13,stone)
for j in range(9):
 x=24.9+2.11*j
 B('Rear sash',x,20.17,6,.99,.13,2.54,vision)
 B('Rear transom',x,20.26,6,1.08,.12,.065,dark)
for x in (4.25,):
 B('Monitor curb',x,7,4.45,2.03,4.19,.37,stone)
 for s in (-1,1):
  mesh('Monitor pane',[(x,4.95,5.19),(x,9.05,5.19),(x+s,9.05,4.64),(x+s,4.95,4.64)],[(0,1,2,3)],vision)
  for j in range(5):rod('Glazing bar',(x,4.95+j*1.025,5.19),(x+s,4.95+j*1.025,4.64),.045,linen)
  B('Curb rail',x+s,7,4.64,.08,4.13,.09,linen)
for x,y,z in [(16,6,12.26),(19,13,12.26),(6,21,4.28)]:
 B('Air handler',x,y,z+.46,2.31,1.5,.92,steel)
 for j in range(7):B('Intake',x,y-.762,z+.12+.103*j,2.15,.04,.043,frame)
 disk('Fan',x,y,z+.97,.54,.11,frame)
for j,(title,m) in enumerate([("VON'S",brown),('BOOKS',moss),('RECORDS',lilac),('GIFTS  CARDS',blue),('BEADS  JEWELRY',teal),('T-SHIRTS  COMICS',wine)]):
 z=3.97-.602*j
 B('Mural outline',-.048,3.93,z,.08,5.89,.618,linen)
 B('Painted bands',-.099,3.93,z,.045,5.77,.54,m)
 label(title,-.138,3.93,z,.47,linen,-pi/2)
label("VON'S",10.24,2.96,10.81,1.14,linen,-pi/2)
label('SHOPS',10.24,2.96,9.71,.71,linen,-pi/2)
label("HARRY'S",43.56,7.8,3.23,.55,frame,pi/2)
# Shingled canopy with a shallow wrap at both corners.
block('Parapet',0,10.32,0,.24,4.06,5.05,brick)
for j in range(17):
 strip(-.36,43.83,-1.45+.089*j,2.76+.085*j,.111,.156,brown if j%3 else dark)
 for x,s in [(0,-1),(43.49,1)]:B('Return',x+s*(1.45-.089*j),.72,2.76+.085*j,.154,4.25,.109,brown)
strip(-.33,43.8,-.7,2.735,.11,1.57,dark)
for l,r,title,m in [(0,10.32,"VON'S  BOOKS",moss),(10.32,16.53,'GIFTS  CARDS',lilac),(16.53,23.63,'BEADS  JEWELRY',teal),(23.63,28.84,'FASHIONS',pink),(28.84,33.88,'RECORDS',wine),(33.88,43.49,"HARRY'S",navy)]:
 x=(l+r)/2
 B('Blade',x,-1.17,3.34,min(4.37,r-l-.6),.14,.68,m)
 label(title,x,-1.264,3.34,.405,gold if x>34 else linen)
 B('Pier',l+.15,.04,1.42,.3,.37,2.84,brown)
 lamp(l+.15,-.27,2.24,.14)
 for j in range(3):B('Transom',l+(r-l)*(j+.5)/3,.04,2.47,(r-l)/3-.047,.11,.38,vision)
 strip(l,r,.04,2.24,.087,.26,frame)
for l,r in [(0.27,8.45),(10.56,15.46),(17.5,23.59),(23.87,27.41),(28.96,32.23),(34.11,41.81)]:
 strip(l,r,.03,.28,.56,.31,dark)
 strip(l,r,.06,1.4,1.66,.059,glass)
 n=round((r-l)/1.33)
 for j in range(n+1):B('Shop mullion',l+(r-l)*j/n,-.013,1.4,.073,.17,1.75,frame)
 strip(l,r,-.06,.59,.086,.43,stone)
for l,r in [(8.45,10.32),(15.46,17.5),(27.41,28.84),(32.23,33.88),(41.81,43.49)]:
 for x in [l,r]:B('Jamb',x,.13,1.32,.123,.35,2.25,brown)
 for j in range(3):strip(l,r,-.61+.29*j,.065*(j+1),.13*(j+1),.32,stone)
 B('Open door',l+.17,.66,1.32,.108,1.16,1.83,frame)
 B('Door glass',l+.24,.66,1.53,.043,.93,1.12,vision)
storey('Shops',.39,3.87)
slab(.08,43.4,.014,20.09)
slab(.1,10.32,20.09,26.1)
slab(10.32,23.56,20.09,25.89,tile)
for x,d in [(10.32,26),(23.63,20),(33.86,20)]:
 wall('y',x,.19,d,[(5,1.72),(11,1.72)] if x<30 else [],sage)
ceiling(.15,10.32,.06,25.97)
ceiling(23.64,43.25,18.33,20.05)
stair(13,13,3.87)
for x in (4.24,13,20.3,25.6,30.44):
 rack(x,.69,.66,3.21)
for x,title in [(4.91,'BOOKS'),(13.4,'GIFTS'),(30.13,'RECORDS')]:
 counter(x,3.4,3.65,title)
 for dx in (-1,1):panel(x+dx,3.4,1.48)
for j,(y,title) in enumerate([(7,'FICTION'),(10.3,'HISTORY'),(13.6,'ART'),(16.9,'USED BOOKS'),(20.2,'SCIENCE'),(23.5,'REFERENCE')]):
 for x in (2.7,5.11,7.52):library(x,y)
 sign(5.11,y-.09,3.07,3.62,title)
 for x in (3.71,6.51):rod('Sign wire',(x,y,3.38),(x,y,4.09),.015,frame)
 panel(5.11,y-1.22,2.91)
for y in (6.6,10.1,14.3,17.3):
 for x in (18.05,21.11):rack(x,y,.54,2.93)
 panel(19.4,y-1,2.91)
for y in (7.4,10.9,14.4,17.9):
 for x in (25.5,28.72,31.94):
  B('Record bin',x,y,.87,2.49,.94,.96,wood)
  for k in range(6):
   u=x-.997+.4*k
   for j in range(7):
    B('Sleeve',u,y-.38+.106*j,1.48,.337,.037,.34,[wine,pine,ochre,navy,teal,linen][(k+j)%6])
   rod('Record', (u,y-.41,1.51),(u,y-.4,1.51),.117,frame)
   rod('Record label',(u,y-.417,1.51),(u,y-.411,1.51),.039,gold)
  panel(x,y-1)
sign(28.72,19.8,2.55,5.3,'VINYL   /   NEW & USED')
wall('x',12.1,34,43.4,[(41.45,1.42)],dark)
B('Bar',37.56,9.73,.92,6.39,.86,1.06,dark)
B('Polished bar',37.56,9.73,1.48,6.53,1.14,.109,wood)
rod('Footrest',(34.44,9.14,.61),(40.73,9.14,.61),.04,gold)
for j in range(7):
 x=34.93+.88*j
 disk('Stool base',x,8.69,.44,.26,.09,frame)
 disk('Stool post',x,8.69,.84,.058,.79,steel)
 disk('Seat',x,8.69,1.23,.29,.123,wine)
for j in range(3):
 B('Back bar',37.65,11.77,1.26+.57*j,6.88,.45,.065,wood)
 for k in range(24):
  x=34.47+.272*k;z=1.3+.57*j
  disk('Bottle',x,11.72,z+.144,.081,.29,[pine,teal,brown][(k+j)%3])
  disk('Label',x,11.72,z+.137,.084,.12,linen)
  disk('Neck',x,11.72,z+.34,.034,.108,pine)
sign(37.65,11.88,3.46,5.25,"HARRY'S   CHOCOLATE   SHOP")
for x in (35.88,39.66):
 for y in (2.52,5.68):dining(x,y,wine)
 pendant(x,9.32,1.2)
for j in (0,1):
 storey('Apartment '+str(j),4.26+3.47*j,3.47)
 slab(10.32,23.64,.16,18.34,wood,(11.6,14.4,13,17.27))
 wall('x',10.41,11,23.52,[(13,1.6),(20,1.51)],sage)
 wall('y',15.7,10.5,18.22,[(11.98,1.38)])
 lounge(16.4,5.5,blue);kitchen(18.85,10.34,5);plant(11.45,4.8)
 suite(19.55,16.73,1)
 panel(18.99,13.67);pendant(16.4,5.5)
 if not j:
  stair(13,13,3.47)
  slab(23.64,43.37,.16,20.02)
  for x in [28.66,38.63]:
   lounge(x,5.21,teal);kitchen(x-1.95,12.69,6);suite(x,17.76,1);pendant(x,5.21);panel(x,15)
  wall('x',12.81,23.64,43.32,[(25,1.36),(35,1.36)],cream)
  wall('y',33.62,.25,19.85,[(6.9,1.54)],sage)
  ceiling(23.64,43.35,.24,20)
 else:
  ceiling(10.4,23.58,.22,18.27);rail(13,17.29,2.84)
for x,y,z in [(13,15,7.04),(13,15,10.33),(5,5,3.55),(5,12,3.54),(5,19,3.6),(17,5,3.54),(18,12,3.54),(28,6,3.54),(28,14,3.54),(38,5,3.48),(38,10,3.62),(16.3,5,6.7),(16.3,5,10.2),(28,6,6.71)]:
 bulb=bpy.data.lights.new('Shop lighting','POINT');bulb.energy=265;bulb.shadow_soft_size=1.17
 ob=bpy.data.objects.new('Pendant diffuser retail',bulb);i.objects.link(ob);ob.location=xyz(x,y,z);ob.visible_glossy=False
view((51,-29,4),(23,0,5),29)
view((-14,-13,5),(2,6,4),27)
view((13,-10,1.9),(12,0,2.03),26)
view((9,1.48,1.99),(4.5,5.75,1.88),21)
view((1.2,7.92,1.94),(6.1,10.5,1.88),22)
view((32.52,4.9,1.99),(27,9,1.74),22)
view((42.12,5.26,2.01),(37,10.8,2.08),23)
view((12.25,1.64,5.87),(17,7,5.48),22)
level='Displays'
for y in (4.53,8.49,11.84,15.17,18.61,21.78):
 sideart(10.15,y,2.07,1.59,1.67)
for y in (3.8,8.52,12.26,16.1):
 sideart(23.94,y,2.24,2.11,2.18)
for x in (25.5,28.72,31.94):
 for y in (7.4,10.9,14.4,17.9):
  B('Header strip',x,y-.478,1.121,2.43,.056,.246,navy)
  label({25.5:'JAZZ',28.72:'ROCK',31.94:'SOUL'}[x],x,y-.519,1.131,.139,linen)
for x in (4.39,5.48):
 books(x,3.23,1.496)
for x in (13,16,19,22):
 for z in (5.9,9.26):
  B('Rear casing',x,18.43,z,1.15,.16,2.15,frame)
  B('Rear glass',x,18.54,z,1.01,.08,2.01,vision)
  B('Rear rail',x,18.61,z,1.04,.07,.062,stone)
for x in (26,30,34,38,41):
 B('Back lights',x,20.16,2.18,1.28,.22,1.52,vision)
 for j in (-1,0,1):B('Grille',x+j*.36,20.32,2.18,.049,.09,1.58,steel)
for z in (4.26,7.73):
 storey('Upper rooms',z,3.47)
 for x in (12.58,15.25,17.91,20.57):
  B('Interior sash',x,.344,F+1.55,1.18,.14,2.49,dark)
  B('Blind',x,.426,F+1.55,1.04,.03,2.36,linen)
  for k in range(23):B('Louver',x,.47,F+.47+k*.099,1.063,.07,.02,stone)
 dining(13.49,8.55,teal)
 sideart(23.31,3.66,F+1.67,2.21,1.47)
 art(15.94,10.36,F+1.63,2.46,1.54)
for x in (11.61,14.39):
 B('Gallery rail',x,15.13,8.8,.09,4.26,.08,dark)
 for j in range(22):B('Guard',x,13.08+.19*j,8.26,.04,.04,1.06,frame)
label('UNIVERSITY CLEANERS',-.2,21.75,3.66,.384,stone,-pi/2)
for k in range(6):
 x=35.18+1.44*k
 B('Tap',x,10.11,1.77,.068,.084,.48,steel)
 B('Handle',x,10.11,2.06,.089,.097,.2,navy if k%2 else gold)
view((11.79,7.35,2.02),(19.1,10.45,1.67),24)
view((15.22,11.66,5.83),(12.7,15.1,5.84),20)
