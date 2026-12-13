if rank==54:
 for x in [-5.22,-2.23,.75,3.74]:
  for k in range(20):
   t=k*pi/10
   disk('Fluting',x+.303*cos(t),18.76+.303*sin(t),3.85,.022,5.65,white,N=8)
  for z in [1.12,6.61,6.73]:disk('Necking',x,18.76,z,.34,.08,stone)
 for x in [-6.63,5.14]:urn(x,18.91,0,.73)
 for x in [-2.31,.82]:lamp(x,15.61,2.47,.27)
 for x in [-9.14,-7.04]:lamp(x,13.77,2.03,.165)
 art(-8.08,13.91,2.68,1.54,1.09)
 for x in [-11.69,-4.49,3.64,10.42]:urn(x,13.21,.48,.43)
 for x in [-12,-8.2,6.7,10.5]:
  B('Window box',x,15.51,.91,2,.46,.36,white)
  for k in range(12):leafball(x-.88+k*.16,15.54,1.19,.187,[pine,moss,wine][k%3])
 view((7,48,4),(-1,14,4.8),36)
 view((-4.11,7.88,1.94),(-8.36,12.57,1.81),19)
 view((-4.11,4.31,2.01),(-8.16,-3.89,1.84),20)
 view((1.53,7.88,5.36),(.15,12.45,5.03),19)
 for x in [-1.4,1.38]:art(x,13.98,5.61,1.02,.91)
if rank==180:
 for y in [-39,-27,-15,29,41]:hvac(3,y,14.92)
 for y in [-44,-32,-20,-8,4,16,28,40]:
  B('Duct spine',5,y+4,15.29,.68,11.98,.65,steel)
  for t in range(6):B('Duct flange',5,y+2*t,15.29,.76,.075,.73,frame)
 for x in [-9,-6,-3,0,3,6,9]:
  for j in range(3):sash(x,49.22,.24+4.94*j,2.02,2.98)
 sign(-.58,-55.39,5.26,9,'PURDUE    /    FLEX LAB')
 for x in [-4.8,3.69]:urn(x,-51.47,-.59,.74)
 for j in range(3):
  f=-.82+4.94*j
  for x in [-7,6.08]:
   for k in range(7):
    y=-42+12*k
    if k==3 or (k+j)%3==1:continue
    for b in [3,7.5]:
     for u in [-1.72,0,1.72]:
      for l in range(9):
       ht=.028+.058*(1+sin(l*.91+x))
       B('Trace',x+u-.208+.052*l,y+b-.233,f+1.17+ht/2-.075,.036,.015,ht,light if l%3 else ochre)
     for u in [-2.33,2.33]:
      B('Service drop',x+u,y+b,f+3.36,.075,.074,2.87,steel)
      for z in [2.24,2.42,4.45]:B('Collar',x+u,y+b,f+z,.109,.109,.092,ochre)
    art(x-2.9,y+11.85,f+3.1,1.5,1.88)
 for y in [-39,-13,13,39]:
  for x in [-10,9]:B('Coping',x,y,14.96,2.6,9,.16,frame)
if rank==66:
 for y in [148.11,150.07,152.61,156.08]:
  B('Turned porch base',292.99,y,1.16,.33,.33,.76,stone)
  for z in [1.56,3.28]:B('Casing',292.99,y,z,.32,.32,.115,linen)
  lamp(294.69,y,2.14)
 for y in [148.15,155.94]:urn(293.53,y,.79,.49)
 for k in range(28):B('Deck boards',293.87,147.93+.31*k,.801,2.18,.299,.019,wood)
 sign(294.74,150.17,3.4,2.79,'MOOSEHEAD',-pi/2)
 for y in [149.5,154.8]:urn(295.65,y,.86,.38)
 art(297.66,156.27,2.82,1.84,1.12)
 bouquet(303.28,155.78,1.81)
if rank==74:
 for y in [135.65,140.35]:
  urn(-379.77,y,0,.77);lamp(-381.32,y,3.33,.28)
 for y in [136.23,139.76]:
  rod('Stair rail',(-379.76,y,2.75),(-377.62,y,.98),.048,frame)
  for k in range(7):B('Baluster',-379.64+.32*k,y,2.22-k*.254,.046,.046,.97,frame)
 for x in [-392.8]:urn(x,147.65,1.05,.44)
 for y in [132,144,153]:
  B('Garden border',-380.12,y,.23,.84,3,.46,brick)
  for k in range(13):leafball(-380.12,y-1.27+k*.21,.59+.11*sin(k),.346,pine if k%2 else moss)
if rank==64:
 for x in [-281.88,-277.63]:
  urn(x,218.97,.01,.62);lamp(x,221.14,2.14,.225)
 for x in [-296,-292,-288,-284]:
  B('Border',x,220.11,.24,3.86,.77,.47,brick)
  B('Cap',x,220.11,.49,3.94,.86,.12,stone)
  for k in range(18):leafball(x-1.71+.2*k,220.1,.76+.04*cos(k),.294,[pine,moss,jade][k%3])
 for x in [-287.1,-282.84]:urn(x,226.79,.62,.46)
 bouquet(-294.51,229.08,1.44,.46)
if rank==66:
 for x in [297.82,305.8,312,318]:
  y=147.74 if x<309 else 145.92
  z=1.35 if x<309 else .95
  B('Flower box',x,y-.12,z-.14,1.5,.38,.26,dark)
  for k in range(10):leafball(x-.63+.14*k,y-.17,z+.022,.134,[pine,wine,moss][k%3])
 for x,y in [(309.3,146),(321.44,146),(309.3,153.14),(321.44,153.14)]:
  B('Leader',x,y,1.32,.12,.14,2.62,white)
 for x in [298.32,305.63]:
  for y in [149.7,154.6]:
   B('Woven runner',x,y,3.93,2.37,2.78,.036,rug)
   for dx in [-1.1,1.1]:B('Border',x+dx,y,3.951,.046,2.77,.012,wine)
   for k in range(4):B('Weave',x,y+(.43+.12*k)*(1 if y<151 else -1),4.607,1.52,.048,.014,linen)
 art(318.54,152.86,1.71,1.86,1.07);urn(316.69,152.16,.21,.36)
if rank==74:
 for y in [136.43,139.58]:
  B('Recessed panel',-384.055,y,3.21,.093,1.09,2.46,dark)
  for k in range(9):B('Oak flutes',-384.114,y-.48+.12*k,3.21,.047,.075,2.41,wood)
  lamp(-384.29,y,3.46,.265)
 for y in [146,148.7,151.4,154.1,156.8]:
  art(-401.67,y-.13,5.72,1.78,.98)
 for y in [136.43,139.58]:urn(-385,y,1.78,.49)
 for k in range(26):B('Dentils',-379.68,135.15+.222*k,6.72,.32,.13,.14,stone)
if rank==64:
 for x in [-297.72,-294.36,-291.01]:
  art(x,227.34-(x+286.71)*.0288,2.61,1.65,1.03)
 for x in [-299.37,-274.45]:
  B('Rainwater pipe',x,220.97-(x+274.45)*.0288,3.22,.111,.11,6.44,frame)
  for z in [1,3.4,5.31]:B('Clamps',x,220.97-(x+274.45)*.0288,z,.16,.15,.09,steel)
if rank==64:
 for y in [222.58,224.24,226.02]:sideart(-287.84+.029*(y-221),y,2.29,1.28,1.37)
if rank==70:
 sign(-267.41,-411.24,4.14,5.47,'SMITH HALL',pi)
 for x in [-280,-274,-260,-254]:garden(x,-410.91,0,4.9)
 for x in [-269.47,-265.32]:urn(x,-410.92,.05,.72)
 for y in [-475.8,-470,-464,-458,-452,-446,-441]:
  for x in [-292,-289.92]:
   B('Power drop',x,y,3.19,.084,.081,1.11,steel)
   B('Pendant head',x,y,2.67,.22,.22,.32,ochre)
   for k in [-1,1]:B('Socket',x+k*.049,y-.115,2.69,.042,.02,.12,frame)
 for j in range(7):
  label(['SMITH HALL','LECTURE  04','I     Structure','II    Classification','III   Fieldwork','IV   Discussion','PURDUE'][j],-304.75,-423.11,2.96-j*.215,.14,white,pi/2)
 for k in range(11):
  B('Bar chart',-304.74,-421+k*.18,1.66+.041*k,.034,.128,.17+.082*k,linen)
 for x in [-299,-295,-290]:
  for y in [-428.84,-414.14]:art(x,y,3,2.29,1.57)
if rank==72:
 for x in [380.43,384.15]:urn(x,-154.37,0,.65)
 for x in [381.74,383.91]:lamp(x,-151.72,2.33,.213)
 for x in [371,371.53,372.06]:
  rod('Pendant chain',(x,-147.2,3.28),(x,-147.2,2.83),.018,gold)
  disk('Billiard shade',x,-147.2,2.82,.23,.16,moss)
  disk('Milk glass',x,-147.2,2.73,.21,.043,light)
 for k in range(5):
  for l in range(k+1):leafball(371.84+.064*k,-147.2+(l-.5*k)*.071,1.826,.035,[linen,ochre,wine,blue,frame][(k+l)%5])
 leafball(370.94,-147.2,1.826,.035,white)
 for x in [377.52,388.1]:garden(x,-154.18,.01,4)
 for y in [-150.1,-147,-145.5]:sideart(389.09,y,2.31,1.35,1.16)
if rank==76:
 for x in [-400.12,-396.43,-385.79,-382.15]:garden(x,-1.24,0,3.41)
 for x in [-394.14,-388.36]:urn(x,-4.01,.02,.64)
 for k in range(52):B('Dentil',-402.15+k*.43,-.68-.0064*k,7.01,.26,.24,.17,stone)
 for x in [-397.19,-385.19]:
  for j in range(2):
   B('Ceiling medallion',x,3.61,3.43+3.39*j,3.06,2.55,.077,linen)
 for y in [17,22]:
  for x in [-398,-393,-388,-383]:bouquet(x,y-.15,1.09)
 for y in [15.6,19.43,23.8,27.12]:sideart(-402.44+.015*y,y,2.1,2.42,1.31)
if rank==70:
 for y in [-448,-444,-440,-436]:
  for x in [-264.6,-258.1]:
   B('Gauge back',x-.55,y,2.07,.23,.38,.62,teal)
   B('Gauge',x-.675,y,2.12,.045,.3,.22,light)
   for k in [-1,0,1]:B('Dial',x-.684,y+k*.095,1.92,.068,.057,.057,ochre)
   rod('Supply',(x,y,3.25),(x+1.2,y,3.25),.058,steel)
   rod('Return',(x+1.2,y,3.25),(x+1.2,y,1.06),.058,steel)
  label('DAIRY    /    '+str(449+y),-264.6,y-.59,2.3,.11,frame)
 for k in range(10):
  B('Chalk line',-292.86,-468.265,2.87-.107*k,1.36-.09*(k%5),.015,.02,white)
if rank==72:
 for k in range(3):
  sideart(389.1,-152.4+k*2.89,2.09,1.1,1.26) if k==0 else None
 for x in [370,372.8]:B('Felt runner',x,-147.2,.864,.32,2.95,.015,teal)
 for y in [-148.66,-145.74]:B('Cross runner',371.41,y,.864,3.17,.31,.015,teal)
if rank==76:
 ob=next(o for o in asset.all_objects if o.name=='House_301840872')
 used=set()
 for f in ob.data.polygons:
  if f.material_index!=2:continue
  ps=[ob.matrix_world@ob.data.vertices[k].co for k in f.vertices]
  c=sum(ps,Vector())/len(ps);w=max(p.x for p in ps)-min(p.x for p in ps);h=max(p.z for p in ps)-min(p.z for p in ps)
  if c.y>0 or w<.65 or h<1 or (round(c.x),round(c.z)) in used:continue
  used.add((round(c.x),round(c.z)))
  for dx in [-w/2-.28,w/2+.28]:
   y=-.47-(c.x+dx+391)*.015
   B('Shutter',c.x+dx,y,c.z,.35,.21,h+.09,navy)
   for j in range(12):B('Louvre',c.x+dx,y-.113,c.z+h*((j+.5)/12-.5),.31,.064,.041,blue)
 for x in [-393.61,-389.51]:lamp(x,-4.31,2.47,.22)
 for x in [-399,-394,-389,-384]:
  art(x,28.83-(x+391)*.015,2.58,2.21,1.24)
