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
if rank==122:
 for j in range(4):
  for y in [514.79,560.99]:dorm(-447.22,y,7,5.4,.22+j*3.59,j+1)
 for y in [551,562.58]:
  for v in [-1.82,1.82]:urn(-433.8,y+v,.01,.79)
  for z in [3,7,11,15]:
   for dy in [-2.24,2.24]:B('Dressed block',-434.32,y+dy,z,.55,.55,.34,stone)
  B('Cary banner',-434.13,y+1.54,9.83,.09,1.12,5.56,navy)
  for k,c in enumerate('CARY'):label(c,-434.056,y+1.54,11.57-1.14*k,.72,gold,pi/2)
 for y in [554.87,558.71]:lamp(-438.95,y,2.86,.29)
 for j in range(4):
  f=.22+3.59*j
  B('Foyer inlay',-445.2,555.83,f+.014,7.32,2.87,.026,teal)
  for k in range(5):B('Inlay brass',-442.12-.12*k,555.83,f+.03,.046,2.84,.014,gold)
if rank==126:
 for x in [-9,9]:garden(x,-15.58,.01,7.55)
 for x in [-3.95,3.95]:urn(x,-16.61,0,.71)
 for x in [-1.72,1.72]:lamp(x,-15.45,1.85,.245)
 for k in range(32):B('Dentil',-3.38+.218*k,-16.99,4.11,.119,.141,.22,white)
 for x in [-10.72,-5.36,0,5.36,10.72]:
  for j in range(1,3):
   B('Study rug',x,-12.91,.19+3.14*j,4.25,1.91,.035,teal if x else wine)
   for k in range(5):B('Woven edge',x,-13.76+k*.065,.211+3.14*j,4.21,.024,.01,gold)
 for x in [-8,-2.7,2.7,8]:art(x,-9.612,2.17,2.06,1.19)
 for x in [-6.7,6.7]:
  for y in [0,4,8]:urn(x,y,.15,.62)
if rank==128:
 for x in [-19,-10,16,25]:garden(x,-14.98,-.92,6.47)
 for x in [1.21,7.61]:urn(x,-17.66,0,.78)
 for x in [-23,-13,14,24]:
  B('Banner',x,-14.54,8,.97,.11,6.24,navy)
  B('Banner arm',x,-14,11.14,1.17,1.41,.088,frame)
  for k,c in enumerate('KRACH'):label(c,x,-14.63,10.14-k*1.08,.65,gold)
 for x in [-11.5,1,11.5,21]:
  for k in range(18):B('Slat',x-.93+k*.105,-2.742,1.44,.061,.117,2.72,wood)
 for j in range(4):
  z=3.05 if not j else -.85+3.9*(j+1)
  for x in [-19,-10,0,10,20]:
   for k in range(6):B('Baffle',x+k*.24,-8,z-.32,.092,7.26,.247,wood)
   B('Linear light',x+.58,-8,z-.464,.082,6.84,.052,light)
 for x in [-2.18,2.19]:B('Wayfinding',x+4.37,-8.19,.069,.11,9,.01,navy)
if rank==130:
 for j in range(4):
  for x,y,n,p in [(-40.1,17.18,7,5.95),(34.55,17.18,7,5.95),(-41.1,-54.27,7,5.95),(34.4,-43.21,5,6.11)]:
   if j or x>-41:dorm(x,y,n,p,.17+3.8*j,j+1)
 for x in [-40,34]:
  for y in [34,54,-18,-36]:hvac(x,y,15.39)
 for x in [-13,13]:garden(x,-16.91,.01,7.25)
 for x in [-8.79,8.79]:urn(x,-18.14,.01,.91)
 for x in [-5.9,5.9]:
  B('Pavilion flag',x,-15.33,9.9,1.71,.21,7,navy)
  for j,c in enumerate('TARK'):label(c,x,-15.48,12.1-1.42*j,1.13,gold)
 for y in [-37,-30,-23,-16,-9,21,29,37,45,53,61]:
  B('Tree bed',42.28,y,.21,1.18,3.32,.28,stone)
  for j in range(9):leafball(42.27,y-1.41+.35*j,.64,.42,[pine,moss][j%2])
if rank==130:
 for x,y in [(34.4,-43.4),(-41,-54.5)]:
  for dx in [-6.11,6.11]:
   B('Corner pier',x+dx,y-.07,7.65,.46,.48,15.19,brick)
   for z in [1.48,3.8,7.6,11.4,15.2]:B('Pier cap',x+dx,y-.12,z,.56,.59,.19,stone)
  garden(x,y-.6,.15,10.86)
 for y in [-40,-32,-24,-16,-9,20,30,40,50,60]:
  B('Masonry pier',41.06,y,7.66,.44,.46,15.17,brick)
  for z in [3.8,7.6,11.4,15.2]:B('Limestone band',41.09,y,z,.55,.58,.23,stone)
if rank==210:
 local_frame(0,0,32.8)
 for x in [-3.91,3.91]:urn(x,-18.62,0,.75)
 for x in [-1.51,1.51]:lamp(x,-17.84,2.14,.255)
 for x in [-9,9]:garden(x,-5.66,0,6.9)
 for x in [-7,7]:art(x,11.55,2.05,3,1.58)
 for x in [-10,10]:urn(x,10.95,.59,.48)
 for x in [-4.34,4.34]:B('Entry fin',x,-17.74,5.1,.23,.52,9.98,stone)
if rank==124:
 local_frame(433.611,-390.894,177.91)
 for x in [5,15,26,37]:
  for u in [-4.07,4.07]:lamp(x+u,-.48,2.36,.18)
  for u in [-3,0,3]:rod('Awning stay',(x+u,-.21,3.48),(x+u,-1.28,3.44),.042,frame)
  rack(x,12.51,.67,3.55)
  for v in [7,10.4]:
   sign(x,v-.08,2.96,3.83,{5:'FICTION',15:'ART',26:'HISTORY',37:'USED BOOKS'}[x])
 for x in [1.22,10.11,20.53,31.47,42.22]:urn(x,-.56,.01,.49)
 for x in [14,16]:books(x,3.04,1.495)
if rank==230:
 local_frame(-603.952,2041.221,-150.04)
 for x in [1,8,20,27]:urn(x,-.51,.01,.54)
 for x in [4,14,24]:garden(x,19.54,.01,2.4) if x==14 else None
 for x in [10,13,16,19]:
  B('Downlight',x,-1.16,3.28,.42,.28,.092,light)
 for x in [.35,27.76]:
  for y in [3,7,16]:
   for k in range(12):B('Corbel',x,y,.34+k*.27,1.042,.46,.067,stone)
 for k in range(47):B('Dentil',.27+.598*k,.2,4.16,.28,.72,.18,stone)
 for x in [3.28,6.79,22.46]:
  for j in range(5):B('Sidewalk inset',x,-.65+j*.105,.047,2.81,.062,.07,stone)
if rank==210:
 for x in [-7,7]:hvac(x,4.6,10.02)
 canopy(0,-17.72,3.04,6.89)
 for x in [-11.36,-6.62,6.62,11.36]:art(x,-4.52,2.41,1.42,1.24)
 for x in [-11.9,11.9]:urn(x,-2.23,.59,.51)
 for j in [1,2]:
  for x in [-10,-4,4,10]:
   B('Bedside carpet',x,5.66,.611+j*3.12,3.24,2.32,.037,teal)
if rank==124:
 for x in [5,15,26,37]:
  for y in [7,10.4]:
   for dx in [-1.5,1.5]:rod('Sign wire',(x+dx,y-.08,3.29),(x+dx,y-.08,4.16),.018,frame)
 for x in [4.52,15.39,36.31]:
  B('Display case',x,-.35,1.8,2.58,.26,1.91,frame)
  rack(x,-.56,1.04,2.4)
  B('Threshold',x,-.34,.72,2.68,.92,.15,stone)
 for x in [8,21,35]:hvac(x,17,7.84)
if rank==230:
 B('Runner',11.82,2,.173,3.11,1.86,.041,wine)
 for k in range(6):B('Mat stripes',11.82,1.18+k*.078,.198,3.06,.034,.013,linen)
 for x in [10.84,11.27]:
  B('POS',x,4.84,1.144,.35,.21,.366,frame)
  B('Card terminal',x,4.721,1.17,.31,.039,.212,teal)
  for j in range(4):B('Line',x,4.694,1.23-j*.04,.24-.029*j,.011,.011,light)
 for x in [13.32,14.06]:
  B('Counter display',x,4.86,1.03,.69,.46,.14,dark)
  for k in range(4):
   u=x-.24+k*.16
   disk('Glass',u,4.84,1.2,.067,.33,[wine,teal,ochre,frame][k])
   disk('Neck',u,4.84,1.41,.033,.12,gold)
   disk('Paper',u,4.84,1.2,.069,.119,linen)
 for k in range(15,26):B('Reeding',10.34+k*.166,4.37,.55,.083,.11,.74,wood)
 for x in [10.8,12.57,14.34]:disk('Copper pendant',x,4.85,2.71,.24,.24,gold);disk('Lamp',x,4.85,2.58,.205,.035,light);disk('Mount',x,4.85,3.18,.021,.76,frame)
if rank==62:
 local_frame(0,0,-50.669)
 for x in [-5.66,-1.68]:urn(x,-16.36,.01,.64);lamp(x,-10.7,3.18,.26)
 for y in [-11,-4]:garden(-18.41,y,0,3.21)
 for j in range(2):
  z=[5.61,9.11][j]
  for x in [-15.6,-10.05]:urn(x,-8.22,z,.44)
  B('Ceiling trim',-12.65,-7.39,z+2.98,3.59,3.22,.081,wood)
  B('Ceiling inset',-12.65,-7.39,z+2.91,3.28,2.95,.068,linen)
 for y in [-9.42,-5.5]:sideart(-17.36,y,3.1,2.4,1.72)
if rank==116:
 local_frame(-136.78,-691.19,88.66)
 for x in [-6,6]:garden(x,-.84,0,4.29)
 for x in [-3,3]:urn(x,-2.82,.01,.47)
 for y in [4,10,16]:
  for j in range(7):B('Vent',-8.58,y,2.08+.13*j,.26,1.83,.066,steel)
 for x in [-6.8,-.16]:
  B('Blue light reveal',x,14,4.18,.21,11,.08,teal)
  B('Luminous line',x,14,4.129,.092,10.86,.036,light)
 for x in [3.5,4.6,5.7]:
  for k in range(5):
   rod('Image slice',(x,12.326,1.36),(x,12.334,1.36),.151-k*.028,[frame,stone,blue,linen,frame][k],N=24)
 for x in [-4.07,-1.93]:
  for k in range(4):B('Button',x-.093+k*.062,14.875,1.61,.041,.036,.039,teal if k else light)
 B('Scanner ceiling',-3,13,4.08,5,5,.12,teal)
 for j in range(5):B('Ceiling light',-3,11.32+.82*j,4,4.68,.67,.052,light)
 for j in range(3):B('Wall stripe',-8.33,13.7,1.44+.14*j,.11,12.8,.06,teal)
if rank==60:
 for y in [72.68,76.44]:urn(-341,y,.64,.64);lamp(-340.28,y,1.86,.213)
 for x in [-337,-323,-319]:garden(x,67.24,0,3.59)
 for x in [-333.63,-338.78]:urn(x,68.87,.71,.43)
 for x in [-333,-328,-323]:art(x,76.74,2.29,2.06,1.21)
 for x in [-339,-336,-326,-320]:B('Downspout',x,67.89,3,.12,.18,5.99,frame)
if rank==68:
 for x in [-12.7,2.66,9,17.3]:garden(x,-17.36,0,3.37)
 for x in [-5.61,-1.34]:urn(x,-18.12,0,.54)
 for x in [-7.9,-5.85,-3.8,-1.75,.3,2.35]:
  lamp(x,-17.82,3.22,.147)
 for x in [-7.71,-6.94,-4.98]:books(x,-8.27,1.17)
 for x in [-2.8,1.73]:
  for y in [2.82,7.32]:
   sign(x,y,2.23,1.74,'COURSE TEXTS' if x<0 else 'REFERENCE')
   for dx in [-.65,.65]:B('Card holder',x+dx,y,1.77,.034,.034,.62,steel)
 for x in [-9,-3,3]:B('Aisle stripe',x,-3,.091,.087,11,.018,gold)
if rank==62:
 for x,y in [(-5.36,9.75),(-5.36,6.44),(-13.6,6.22)]:
  for k in range(5):
   u=x-1.92+.96*k
   B('Prep tray',u,y,2.07,.68,.72,.044,steel)
   for l in range(6):leafball(u-.21+.21*(l%3),y-.15+.26*(l//3),2.15,.108,[moss,ochre,wine,pine,linen][k])
   B('Vent insert',u,y-.67,3.62,.76,.06,.24,frame)
   for v in range(8):B('Baffle',u-.31+.089*v,y-.71,3.62,.031,.051,.24,steel)
  B('Under hood light',x,y-.46,3.391,5.08,.13,.042,light)
if rank==116:
 for k in range(12):
  x=2.37+.43*k
  B('Acoustic fins',x,13.91,3.21,.14,.16,1.23,wood)
 for x in [3.5,4.6,5.7]:
  for k in range(5):rod('Slice',(x,12.32-k*.007,1.36),(x,12.326-k*.007,1.36),.15-k*.027,[navy,linen,blue,stone,frame][k],N=28)
 for k in range(7):B('Direction band',-7+k*.43,6.86,1.41,.29,.061,.65,linen)
 for x in [-8.6,8.6]:
  for y in [2,8,14,20]:B('Downpipe',x,y,2.49,.15,.12,4.81,frame)
if rank==60:
 for x in [-339,-336,-333,-330,-327,-324,-321,-318]:
  for k in range(11):B('Cornice block',x-.94+k*.19,67.91,6.1,.085,.21,.117,linen)
 for x in [-338.9,-332.08,-329.18,-325.1]:urn(x,76.19,.71,.45)
 for y in [69.15,71.81]:sideart(-331.1,y,2.18,1.41,1.2)
 for k in range(6):B('Oak grille',-339.98,69.03+k*.12,2.04,.087,.072,2.72,wood)
if rank==68:
 for x in [-12.64,-10.04,-7.46]:
  B('Graphic panel',x,-16.65,1.82,2.16,.23,2.57,navy)
  label('PURDUE',x,-16.79,2.69,.34,gold)
  rack(x,-16.91,1.01,1.91)
 for x in [6.32,10.07,13.8,17.48]:lamp(x,-17.87,2.23,.165)
 for x in [-2.8,1.74]:
  for y in [2.82,7.32]:rack(x,y-1.13,.29,1.42)
 sign(-3.51,-18.24,4.76,4.11,'BOOK STORE')
if rank==60:
 for x in [-338.19,-334.94,-331.71,-328.47,-325.25,-322.02,-318.78]:
  for k in range(9):leafball(x-.84+.21*k,67.41,.41,.31,pine if k%2 else moss)
 for y in [69.56,71.21]:sideart(-339.98,y,2.22,1.32,1.13)
 for x in [-329.32,-327.47,-325.44]:art(x,76.83,2.16,1.43,1.15)
 for x in [-337.81,-333.75]:
  B('Ceiling beam',x,70.59,3.33,.153,4.61,.18,dark)
 for y in [69.46,71.45]:B('Crossbeam',-335.52,y,3.37,8.89,.166,.136,wood)
if rank==24:
 for j,z in enumerate([4.16,8.33]):
  storey(j,z,2.83)
  for x in [-3.5,3,9.5,16,22.5]:
   wall('y',x,11.36,16.67,(),cream)
   panel(x+2.1,6.67);panel(x+2.1,13.68)
  for x in [-.25,6.25,12.75,19.25,25.1]:
   table(x,13.44,3,.97,stone)
   for u in [-.82,.82]:terminal(x+u,13.44);chair(x+u,12.63,pi,blue)
   art(x+1.28,16.57,z+1.62,1.38,1.24)
  for y in [2.9,17.83]:
   for x in range(-4,27,4):
    panel(x,y,2.19)
    B('Wayfinding',x,y-.79,z+.019,4,.081,.018,teal)
  for x in [-6.61,-1.64,3.23,8.18,13.05,17.9,22.91]:
   sign(x,18.81,z+1.77,1.32,'PSYC '+str(200+100*j+round(x+7)))
  for x in [-6,1,8,15,22]:panel(x,10.48,3.19)
  for x in [-2,5,12,19,26]:
   B('Light track',x,10.48,z+2.74,.08,12.1,.11,steel)
   for y in [5.27,8.74,12,15.41]:B('Diffuser',x,y,z+2.65,.44,1.31,.064,light)
  for x in [-11.1,-1,6,12,19,26]:
   for y in [20.02,22.29]:
    table(x,y,1.6,.75);chair(x,y-.56,pi);terminal(x,y)
  for x in [-7.09,-2.32,2.7,7.69,12.63,17.56,22.45]:wall('y',x,19.09,23.5)
  for x in [-10,-4,2,8,14,20,26]:panel(x,21,2.3)
 view((-8.2,31,1.62),(-8.2,23.25,1.68),35)
 view((-4,17.67,5.79),(15,17.74,5.57))
 view((4.16,11.78,5.76),(6.48,14.27,5.46),18)
 view((13.69,11.62,10.14),(12.32,14.68,9.67),17)
if rank==24:
 for j,z in enumerate([4.16,8.33]):
  storey(j,z,2.83)
  ceiling(-11,27.6,4.17,16.59);ceiling(-10.99,27.62,19.11,23.51)
  for x in [-3.5,4.77,15.69,23.68]:wall('y',x,4.17,9.7,(),sage)
  for x in [-.25,6.25,12.75,19.25,25.1]:
   books(x,13.38,z+.82)
   B('Chair mat',x,12.71,z+.011,3.2,1.61,.022,teal)
   B('Storage',x+1.6,15.99,z+.73,.82,.61,1.46,wood)
   bouquet(x+1.6,16,z+1.46,.54)
  for x in [-1,6,12,19,26]:
   books(x+.38,22.34,z+.82);art(x,23.44,z+1.82,2,1.24)
  for x in [-9,-2,4,11,17,24]:B('Modular ceiling beam',x,21.3,z+2.6,.11,4.43,.13,wood)
 for ob in list(bpy.data.materials):
  if 'psyc' in ob.name.lower() and ob.use_nodes:
   p=ob.node_tree.nodes.get('Principled BSDF')
   if p and p.inputs['Emission Strength'].default_value>1:p.inputs['Emission Strength'].default_value=1.0
if rank==24:
 for j,z in enumerate([4.16,8.33]):
  storey(j,z,2.83)
  for x in [-.25,6.25,12.75,19.25,25.1]:
   for dx in [-.82,.82]:
    B('Terminal display',x+dx,13.396,z+1.19,.52,.01,.281,teal)
    for k in range(6):B('Chart',x+dx-.18+k*.071,13.384,z+1.11+k*.016,.05,.012,.043+.033*k,linen if k%2 else gold)
   B('Desk pad',x,13.25,z+.824,1.96,.47,.009,blue)
   for k in range(3):B('File drawer',x+1.6,15.66,z+.27+k*.45,.69,.072,.384,stone)
   library(x-.52,16.32,1.43) if x==-.25 else None
  for x in [3,9.5,16,22.5]:
   sideart(x,13.96,z+1.61,2.21,1.32)
   sideart(x,15.94,z+1.61,1.27,1.32)
  for x in [-2,4.94,11.34,17.82,24.55]:
   B('Spine',x,17.96,z+.009,.09,1.71,.016,teal)
  for x in [-2.51,5.66,12.11,18.68,25.1]:sign(x,16.84,z+1.62,1.57,'RESEARCH',pi)
if rank==120:
 for k,(l,r,b,t) in enumerate([(14,47.57,48.21,60.34),(-35.12,47.24,33.52,46.29),(-35.12,47.24,16.29,32.67),(-35.12,47.24,2.45,13.31),(-25.98,47.24,-13.08,-2.02),(-25.98,47.24,-27.56,-16.7),(-30.27,31.24,-60.76,-35.86)]):
  for y in [b,t]:
   B('Rain channel',(l+r)/2,y,3.58,r-l,.22,.21,steel)
   for x in [r-.21,l+.22]:B('Storm drain',x,y,1.85,.17,.19,3.59,steel)
  mid=(b+t)/2
  for y in [mid-1.5,mid+1.5]:B('Door frame',r+.39,y,1.57,.21,.17,3.13,steel)
  B('Porch roof',r+.81,mid,3.45,1.71,3.67,.14,teal)
  for y in [mid-.89,mid+.89]:B('Guide',r+.96,y,.063,1.97,.074,.093,ochre)
  for y in [mid-1.73,mid+1.73]:
   for z in [2.73,2.9]:B('Irrigation main',(l+r)/2,y,z,r-l,.074,.069,teal)
   for x in range(int(l)+3,int(r),3):
    B('Dropper',x,y,2.55,.044,.047,.51,steel);B('Nozzle',x,y,2.29,.139,.13,.091,ochre)
 for ob in list(asset.all_objects):
  if ob.name!='Pots':continue
  for f in ob.data.polygons:
   p=ob.matrix_world@f.center
   if p.z<1.32 or f.normal.z<.9:continue
   for k in range(9):
    t=k*2.4+p.x;h=.19+.046*k
    leafball(p.x+.155*cos(t),p.y+.161*sin(t),p.z+h,.136,[pine,moss,jade][k%3])
   if int(p.x*5)%3==0:
    for k in range(4):leafball(p.x+.094*cos(k*1.58),p.y+.094*sin(k*1.58),p.z+.711,.079,ochre if k%2 else wine)
 for j in range(6):
  for y in [-23.74+j*12.04,-19.74+j*12.04]:
   for x in [-44.35,-39.74]:B('Lamp support',x,y,4.87,.04,.04,3.16,frame)
   B('Grow hood',-42.04,y,3.29,5.03,.66,.17,steel)
   B('Grow light',-42.04,y,3.19,4.89,.58,.043,light)
   for k in range(7):
    x=-44+k*.64
    B('Tag',x,y-.19,1.44,.023,.024,.42,wood)
    B('Card',x,y-.21,1.64,.186,.042,.123,linen)
    leafball(x,y,1.79,.212,pine);leafball(x+.12,y,1.97,.121,ochre)
if rank==114:
 for x in [14,26]:garden(x,-20.39,.16,3.37)
 for x in [-15,-10,-5,0]:garden(x,-11.44,.16,4.48)
 for x in [17.11,26.16]:
  for k in range(8):B('Banner bracket',x,-19.58,5.26+.77*k,1.56,.74,.045,steel)
 for j in range(4):
  storey(j,.55+j*3.43,3.43)
  for x in [-22,-12,-1.97]:
   for y in [-7.4,-3]:
    for k in [-1,0,1]:
     u=x+.51*k
     disk('Canopy',u,y,F+2.94,.12,.08,gold)
     disk('Pendant',u,y,F+2.61,.014,.64,gold)
     disk('Prism',u,y,F+2.28,.085,.36,light)
  for x in [9,13,19,22]:
   for k in range(9):B('Walnut rib',x-.39+.097*k,1.847,F+1.49,.059,.123,2.97,wood)
  for x in [15.4,22.6]:urn(x,-12.61,F,.51)
  for x in [17.4,20.6]:B('Alumni inlay',x,-15.47,F+.012,.12,5.66,.023,gold)
  for x in [-20,-10,0,10,20]:
   for u in [-2.91,2.38]:art(x+u,10.65,F+1.82,1.08,1.4)
if rank==118:
 for x in [-10,-5,0,5,10]:garden(x,-16.32,.22,4.28)
 for y in [-6.22,-11.14]:urn(12.96,y,.25,.61)
 for y in [-7.26,-10.04]:lamp(13.27,y,2.52,.21)
 for k in range(46):B('Dentil',-12.99+k*.55,-15.93+.0074*k,7.09,.25,.29,.18,linen)
 for y in [1,5,9,13,17]:
  for x in [-6.16,7.32]:B('Leader',x-.013*y,y,3.85,.172,.133,6.65,steel)
 dorm(.46,-3.34,4,6.07,3.96,2)
 for x in [-5,4]:
  for k in range(8):B('Ceiling slat',x-1.53+.44*k,-8.43,3.664,.124,7.29,.149,wood)
 for x in [-3,3.8]:
  for y in [0,4,8]:B('Rug',x,y,.605,3.73,3.31,.028,teal)
if rank==156:
 for x in [-754,-760]:
  for y in [-510,-503,-496]:hvac(x,y,10.1)
 for y in [-491,-499,-508]:
  for u in range(9):leafball(-780.2,y+.54*u,.52,.56,moss if u%2 else pine)
 for j in range(12):
  t=math.radians(178+118*(j+.5)/12);x=-764.48+4.625*cos(t);y=-473.48+4.625*sin(t)
  for z in [.39,.62,.85,3.29,3.62,3.95]:B('Pod fillet',x,y,z,.77,.074,.029,gold,t+pi/2)
  B('Light reveal',x,y,4.021,.76,.08,.048,light,t+pi/2)
 for y in [-478,-469]:
  urn(-762.42,y,.08,.37)
 for k in range(18):
  z=2.34+.29*k
  for y in [-479.07,-468.67]:B('Glass clips',-760.13,y,z,.3,.28,.094,steel)
 for y in [-479.19,-468.48]:B('Vertical reveal',-760.17,y,5.12,.124,.128,7.83,light)
 B('Skylight trim',-765.87,-480.21,4.02,5.2,3,.092,wood)
 for x in [-766.6,-765.2]:books(x,-479.76,.87)
if rank==220:
 local_frame(-1100.333722,674.566003,-10.1215)
 for x in [22.6,26.32]:
  lamp(x,-.43,3.39,.24)
  urn(x,-2.22,1.4,.62)
 for x in [34,37.9]:urn(x,-2.51,1.4,.59)
 for x in [11,16]:garden(x,-.93,0,4.03)
 for j in range(3):
  z=[2.75,5.5,8.15][j]
  for x in [4.1,9,14]:
   for y in [6.1,16.5]:
    for k in range(9):B('Runner detail',x+2.15,y+1.56+k*.38,z+.039,1.18,.042,.012,wine)
    art(x+1.69,y+6.64,z+1.61,1.35,1.15)
if rank==50:
 local_frame(-176.384,226.407,-50.795)
 for x,y in [(-2.33,20.34),(-2.33,14.16),(5.11,22.62),(12.08,22.62),(16.28,22.62)]:
  for k in range(4):
   u=x+2.72+.14*k
   disk('Supply canister',u,y+.4,1.058,.062,.22,linen)
   disk('Cap',u,y+.4,1.184,.063,.034,teal if k%2 else ochre)
  label('SIMULATION',x+1.27,y+.174,2.424,.153,teal,pi)
  B('Ceiling recess',x+1.36,y+1.7,2.66,2.29,1.75,.088,steel)
  for k in range(3):B('Exam light',x+.63+k*.72,y+1.71,2.595,.63,1.62,.05,light)
 for x in [-2,2,8,12,18]:
  garden(x,-.87,0,3.33)
if rank==112:
 for y in [402.4,406.24]:
  urn(-328.47,y,0,.62);lamp(-327.81,y,1.91,.24)
 sign(-327.83,404.3,3.29,4.13,'SIGMA PHI EPSILON',-pi/2)
 for y in [393,397,410,414]:
  for k in range(10):leafball(-328.06,y+.32*k,.41,.42,moss if k%2 else pine)
 for x in [-324.27,-318.93]:
  B('Border',x,411.97,.383,.094,4.67,.019,gold)
 for y in [409.69,414.21]:B('Border',-321.59,y,.383,5.39,.09,.019,gold)
 for x in [-324.12,-318.58]:urn(x,413.98,.37,.46)
 view((-344,398,4),(-327,404,3),28)
 view((-324.64,408.83,1.94),(-320.6,412,1.39))
 view((-321,391.23,5.56),(-323,389,5.13))
 view((-324.95,390.21,8.94),(-320,386.6,8.38))
if rank==156:
 for v in [-478.46,-468.72]:
  rod('Mount',(-760.04,v,1.01),(-760.04,v,8.62),.039,steel)
 for j in range(8):
  t=math.radians(187+12*j)
  B('Inset',-764.48+4.91*cos(t),-473.48+4.91*sin(t),.094,.921,.075,.025,teal,t+pi/2)
if rank==50:
 for x in [7,14,21]:
  hvac(x,10,8.14)
 for x,y in [(1.5,4.38),(31.2,23.7)]:
  urn(x,y,0,.53)
 for x,y in [(-2.33,20.34),(-2.33,14.16),(5.11,22.62),(12.08,22.62),(16.28,22.62)]:
  B('Task rail',x+1.43,y+.166,2.31,2.76,.09,.064,teal)
  B('Hygiene panel',x+3.71,y+.142,1.63,.41,.18,.58,steel)
  B('Dispenser',x+3.71,y+.23,1.62,.31,.11,.46,white)
  B('Indicator',x+3.71,y+.293,1.62,.061,.035,.24,teal)
if rank==112:
 for ob in list(asset.all_objects):
  if ob.type=='MESH' and ('DeskTop' in ob.name or 'CoffeeTop' in ob.name):
   for (x,y,z),w,d,a1 in faces(ob):books(x,y,z,a1)
 for x in [-324,-318]:
  urn(x,387.48,7.47,.42)
 for x in [-323,-320,-317]:
  for z in [9.34,9.41]:B('Light trim',x,387.14,z,1.5,.26,.052,light if z<9.4 else frame)
if rank==110:
 ob=bpy.data.objects['PKRW_Exterior_Glazing']
 vision=mat('Slate vision glass',(.047,.112,.168),.19,.35)
 p=vision.node_tree.nodes.get('Principled BSDF');p.inputs['Transmission Weight'].default_value=.24
 for k,m in enumerate(ob.data.materials):
  if m and m.name=='PKRW_Glass_Ext':ob.data.materials[k]=vision
 seen=set()
 for f in ob.data.polygons:
  ps=[ob.matrix_world@ob.data.vertices[j].co for j in f.vertices]
  if len(ps)!=4:continue
  x,y,z=sum(ps,Vector())/4
  h=max(p.z for p in ps)-min(p.z for p in ps)
  if h<1.8 or z<5:continue
  p,q,*_=sorted(ps,key=lambda p:p.z);a1=math.atan2(q.y-p.y,q.x-p.x);w=(p-q).length
  key=tuple(round(v*3) for v in [x,y,z])
  if key in seen or w<1:continue
  seen.add(key)
  for b in [-1,1]:B('Window hood',x,y,z+b*(h/2+.066),w+.26,.78,.136,stone,a1)
  for j in range(1,max(2,round(w/.99))):
   u=w*(j/max(2,round(w/.99))-.5)
   B('Paired sash',x+u*cos(a1),y+u*sin(a1),z,.089,.39,h,steel if w>2.2 else frame,a1)
 for x in [-40,-32,-24,-16,-8]:
  B('Clerestory hood',x,-32.29,3.76,7.99,1.19,.16,frame)
  for k in [-3,-1,1,3]:B('Fin',x+k,-32.39,3.59,.094,1.12,.25,steel)
 view((28,-66,7.5),(-8,-14,9),28)
 view((-38.8,-28.2,1.8),(-33.5,-18.2,1.6),18)
 view((-24.8,-28,1.9),(-19.2,-19.2,1.6),18)
 view((3.6,-24.2,1.9),(-9.5,-20.5,1.5),18)
if rank==156:
 for y in [-491,-499,-508]:B('Bed curb',-780.2,y+2.16,.195,1.22,5.46,.39,stone)
if rank==50:
 for x,y in [(1.484,4.34),(30.94,24.05)]:
  for u in [-1.48,1.48]:
   B('Vestibule pilaster',x,y+u,1.4,.43,.23,2.8,stone)
   B('Vestibule sconce',x,y+u,2.08,.51,.16,.66,light)
  B('Vestibule cornice',x,y,2.78,.89,3.37,.16,frame)
if rank==58:
 local_frame(-328.4901,-290.2452,1.4183)
 for x in [1.62,5.91]:
  B('Sconce',x,15.81,1.92,.24,.22,1.16,gold)
  B('Diffuser',x,15.69,1.92,.19,.056,1,light)
 for x in [3.57,3.81]:
  B('Cover',x,14.19,1.623,.24,.32,.026,wine)
  B('Pages',x,14.19,1.65,.228,.304,.03,linen)
  for j in range(10):B('Script',x,14.08+j*.023,1.666,.18,.006,.002,frame)
 B('Aisle',4.31,7.58,.349,1.32,12.15,.017,navy)
 for x in [3.74,4.88]:B('Selvedge',x,7.58,.36,.04,12.12,.006,ochre)
 art(5,.47,1.98,3.44,1.36)
 for x in [-6.2,-1.2,3.8]:garden(x,16.74,0,4.86)
 for y in [-13,-10,-7,-4,12,14]:
  urn(-9.44,y,0,.51)
 for y in [4.4,7.62]:
  B('Pier',-8.98,y,1.58,.4,.34,3.16,stone)
  B('Lantern',-9.19,y,2.14,.23,.21,.71,light)
if rank==232:
 for j in range(3):
  f=.15+3.73*j
  for x in [-14.74,-10.13]:
   B('Floor border',x,.25,f+.01,.12,51,.02,navy)
  for k,y in enumerate([-21,-11,0,10,21]):
   for x in [-15.09,-9.76]:
    if x>-10 and not y:continue
    sideart(x,y+2.62,f+1.73,2.46,1.44)
   for x in [-20.55,-3.92]:
    if x>-10 and not y or x<-15 and y==21:continue
    hi=[-15.4,-5.2,5.2,15.7,26.3][k]
    B('Board',x-3.37,hi-.16,f+1.82,2.79,.09,1.43,teal)
    label(['STATISTICS','ALGEBRA','ANALYSIS','GEOMETRY','COMPUTING'][k],x-3.37,hi-.22,f+2.22,.19,white)
    for v in range(11):B('Histogram',x-4.44+.21*v,hi-.22,f+1.31+.028*(10-abs(5-v)),.14,.018,.056*(10-abs(5-v)),gold)
    for u in range(9):B('Acoustic blade',x,hi-1.35-u*.89,f+3.31,7.32,.071,.18,wood)
  for x in [3.7,6,8.3]:
   rod('Drop',(x,4.42,f+2.46),(x,4.42,f+3.57),.017,frame)
   disk('Shade',x,4.42,f+2.41,.25,.13,gold)
   disk('Diffuser',x,4.42,f+2.34,.22,.024,light)
if rank==112:
 for x in [-322.69,-320.51]:bouquet(x,415.84,2.14)
 for ob in list(asset.all_objects):
  if ob.type=='MESH' and '_Throw' in ob.name:
   for (x,y,z),w,d,a1 in faces(ob):
    for j in [-1,0,1]:B('Woven stripe',x+j*.081,y,z+.006,.045,d,.01,linen if j else gold)
def notebook(x,y,z,a=0):
 def part(u,v,h,w,d,t,m):B('Laptop',x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+h,w,d,t,m,a)
 part(0,0,.014,.42,.28,.028,steel)
 part(0,.13,.156,.42,.024,.269,frame)
 part(0,.115,.156,.39,.009,.238,blue)
 for j in range(5):
  part(0,.057-j*.027,.03,.36,.019,.005,frame)
  part(-.04,.108,.216-j*.025,.22-j*.019,.003,.009,white)
if rank==42:
 for x in [.1,3.65]:
  for j,y in enumerate([-11.71,-9.43,-7.09,-4.81]):
   notebook(x+.65,y,.78)
   if j%2:books(x-.7,y,.78)
   else:B('Portfolio',x-.64,y,.8,.4,.32,.04,teal,.19)
 for j in range(6):
  x=12.44+j*.29
  B('Back pad',x,-10.58,1.01,.28,.19,.91,navy if j%2 else teal)
 for y in [-6,-7.5,-9]:B("Seat runner",14.13,y,.554,.51,.43,.02,ochre)
 view((-26,-25,4),(0,0,2),28)
 view((1.78,-11.98,1.65),(3,-4,1.37),19)
 view((10.38,-4.03,1.56),(12.9,-9,1.23))
 view((-6.81,-7.53,1.61),(-8.83,-5,1.42))
if rank==42:
 for x in [.1,3.65,10.43,12.91]:
  for y in [-10.4,-8.2,-6,-4.2]:
   B('Troffer',x,y,2.688,1.32,.48,.056,frame)
   B('Lens',x,y,2.651,1.26,.42,.02,light)
 for x,y in [(7.93,-4),(9.65,-10.27),(-1.75,-4.09)]:urn(x,y,.04,.39)
if rank==102:
 for ob in list(asset.all_objects):
  if ob.name not in ['Windsor_Interior_Furniture','R05_Dining_Photo_Informed']:continue
  for (x,y,z),w,d,a1 in faces(ob):
   if abs(w-1.24)<.005 and abs(d-.76)<.005:
    for k in [-1,1]:
     B('Place mat',x,y+k*.192,z+.005,.58,.33,.01,teal)
     disk('Plate',x,y+k*.192,z+.02,.13,.02,linen)
     disk('Tumbler',x+.231*k,y+k*.14,z+.08,.044,.14,steel)
    bouquet(x-.44,y,z,.32)
   if abs(w-1.88)<.005 and abs(d-.96)<.005:
    for j in range(5):
     t=.48+.058*j
     B('Bed runner',x+t*cos(a1),y+t*sin(a1),z+.028,.058,d+.014,.016,[wine,gold,navy,gold,wine][j],a1)
   if abs(w-1.32)<.005 and abs(d-.56)<.005:
    notebook(x,y,z,a1);books(x+.39*cos(a1),y+.39*sin(a1),z,a1)
 for y in [27.3,28.73,30.2]:bouquet(15.3,y,1.36)
 view((10.47,28.5,2.05),(-4,29.8,2.2),20)
 view((-4.2,26.5,2.13),(-10.85,23.9,1.72),20)
 view((12.6,23.8,2.1),(17.5,29.5,1.7),20)
 view((-46.42,-13.15,6.04),(-48.1,-11.82,5.5),17)
if rank==42:
 for x in [1.07,3.24,5.4]:
  B('Slide',x,-3.41,1.92,2.07,.026,1.1,navy)
  for k in range(9):B('Timeline',x-.81+.2*k,-3.43,1.58+.026*k,.11,.012,.069+.052*k,ochre)
  label('GRADUATE   /   RESEARCH',x,-3.45,2.27,.121,linen)
 B('Display',-9.03,-4.78,1.64,1.63,.047,.92,navy,.689)
 label('PURDUE',-8.99,-4.83,1.64,.21,linen,.689)
if rank==102:
 for x in [-12.8,-8,-3.2]:
  for j in range(6):
   disk('Stack',x-1.22+j*.48,24.28,1.38,.165,.18,white)
  sign(x,23.88,2.73,2.83,{-12.8:'BAKERY',-8:'MARKET',-3.2:'GRILL'}[x],pi)
  for u in [-.91,.91]:rod('Drop',(x+u,23.88,3.05),(x+u,23.88,3.51),.026,frame)
 for x in range(-11,11,4):
  for y in [26,29,32.5]:
   rod('Stem',(x,y,2.73),(x,y,3.52),.02,frame)
   disk('Drum',x,y,2.67,.41,.21,gold)
   disk('Lens',x,y,2.55,.4,.046,light)
 for x in [-13,-7,1,8]:urn(x,34.75,.36,.45)
if rank==228:
 local_frame(-565.898756,1992.701632,30.621)
 for j,y in enumerate([-3.7,3.1,9.9,16.7,23.5,30.3]):
  for k in [-1,1]:
   disk('Guard',-26.24,y+1.33*k,.57,.102,1.14,ochre)
   for z in [.72,.94]:disk('Reflector',-26.24,y+1.33*k,z,.107,.083,white)
   sign(-26.24+k*.28,y,2.85,1.12,str(j*2+(3+k)//2),k*pi/2)
  B('Pump header',-26.24,y,2.56,.53,1.08,.99,frame)
 for y in [8.55,10.05,11.55]:
  rod('Drop',(2.1,y,2.55),(2.1,y,3.6),.018,steel)
  disk('Shade',2.1,y,2.52,.29,.21,wine)
  disk('Lamp',2.1,y,2.4,.264,.047,light)
 for k in range(26):B('Price ticket',3.55,8.46+.146*k,.99,.014,.109,.039,linen)
def rig(x,y,z,a):
 def part(u,v,h,w,d,t,m):B('Instrumentation',x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+h,w,d,t,m,a)
 part(0,0,.039,.74,.41,.078,frame)
 for u in [-.28,.28]:part(u,.13,.33,.04,.046,.57,steel)
 part(0,.13,.62,.68,.077,.082,ochre)
 part(0,.13,.45,.071,.085,.29,steel)
 part(0,.02,.224,.38,.23,.29,teal)
 part(0,-.1,.24,.31,.027,.19,navy)
 for j in range(6):part(-.11+j*.042,-.118,.19+j*.014,.021,.01,.038+j*.014,light)
if rank==2:
 for ob in list(asset.all_objects):
  if ob.type!='MESH' or not ob.name.endswith(('_desk','_lab_top')):continue
  for (x,y,z),w,d,a1 in faces(ob):
   if 'lab_top' in ob.name and w>2 and d>.47:
    rig(x,y,z,a1)
    notebook(x+.77*cos(a1),y+.77*sin(a1),z,a1)
   elif 1.4<w<1.7 and .6<d<.8:
    notebook(x,y,z,a1)
    if d>.6:books(x-.47*cos(a1),y-.47*sin(a1),z,a1)
 view((66,96,18),(0,8,6),32)
 view((7.69,17.84,2.95),(4.75,16.73,2.3),19)
 view((5.85,41.83,1.81),(4.26,43.06,1.12),18)
 view((-28,10.3,5.13),(-30,13.73,4.4),19)
if rank==56:
 for x in [-2.88,-2.62,-2.41]:
  disk('Mug',x,3.011,2.104,.067,.144,linen)
  disk('Coffee',x,3.011,2.177,.057,.005,dark)
 for x,y in [(-2.77,-4.3),(2.6,-.12)]:notebook(x,y,4.7,pi)
 notebook(1.87,-.35,1.86)
 art(-2.77,-1.735,5.18,1.89,1.04)
 for x,y in [(-2.13,1.88),(1.9,.47)]:
  rod('Stem',(x,y,3.03),(x,y,3.69),.016,frame)
  disk('Shade',x,y,3.03,.31,.17,gold)
  disk('Lens',x,y,2.935,.3,.032,light)
 B('Runner',-.37,.62,3.939,1.31,3.89,.016,navy)
 for j in range(19):B('Tick',-.37,-1.12+j*.19,3.952,1.21,.021,.008,ochre)
 view((-10.4,-22,2.3),(0,-1.3,4.55),36)
 view((-3.33,.1,2.63),(-1.89,2.77,2.30),17)
 view((1.02,3.10,2.61),(2.22,-.16,2.24),16)
 view((-.51,-1.93,5.48),(-2.75,-4.27,4.83),17)
if rank==10:
 for ob in list(asset.all_objects):
  if ob.type!='MESH' or not ob.name.startswith(('Interior | L','Build@Scale | workbench')):continue
  for (x,y,z),w,d,a1 in faces(ob):
   if abs(w-2.4)<.005 and abs(d-.9)<.005 and 'workbench' in ob.name:rig(x,y+.63,z,a1)
   if 'lab' in ob.name.lower() and abs(w-3.6)<.01 and abs(d-1.5)<.01:rig(x,y,z,a1)
   if 'lounge' in ob.name.lower() and abs(w-1.2)<.01 and abs(d-.6)<.01:bouquet(x,y,z)
   if 'office' in ob.name.lower() and abs(w-1.6)<.01 and abs(d-.75)<.01:notebook(x,y,z,a1)
   if 'alcove' in ob.name.lower() and abs(w-1.4)<.01 and abs(d-.62)<.01:books(x,y,z,a1)
 view((-21,100,24),(7.3,20,10),49)
 view((9.8,12,1.75),(0,1,4.6),17)
 view((17.3,11.2,1.58),(17.72,13.15,.9),16)
 view((.32,28.25,1.52),(-2.28,29.48,.86),20)
if rank==2:
 for ob in list(asset.all_objects):
  if ob.type!='MESH' or not ob.name.endswith('_lab_top'):continue
  for (x,y,z),w,d,a1 in faces(ob):
   if w<2.42 or d<.9:continue
   def detail(u,v,h,l,b,t,m):B('Test station',x+u*cos(a1)-v*sin(a1),y+u*sin(a1)+v*cos(a1),z+h,l,b,t,m,a1)
   detail(0,.39,.41,w-.13,.08,.82,teal)
   for k in range(8):detail(0,.34,.14+k*.079,w-.25,.028,.015,steel)
   detail(0,.33,.87,w-.09,.28,.12,frame)
   detail(0,.27,.799,w-.17,.11,.026,light)
   for j in range(4):
    detail(-.78,0,.052+j*.104,.61,.48,.1,steel)
    detail(-.78,-.25,.052+j*.104,.26,.036,.04,frame)
   for j in range(3):
    detail(0,-.456,-.21-j*.22,w-.22,.035,.205,blue)
    detail(0,-.488,-.21-j*.22,.53,.051,.044,steel)
if rank==56:
 for j in range(3):
  y=-.86+1.37*j
  label(['DISCUSSION','OUTREACH','STUDY'][j],.218,y,2.79,.098,teal,pi/2)
  for k in range(4):B('Board notes',.219,y,2.61-.09*k,.009,.58-.052*k,.018,teal)
 for x in [-3.34,-.37]:urn(x,.45,1.08,.27)
 for x,y in [(-2.34,-4.3),(3.05,-.12)]:lamp(x,y,4.7,.135)
 for x in [-2.52,-1.69]:
  disk('Place setting',x,1.59,1.876,.118,.026,blue)
  disk('Cup',x+.14,1.73,1.93,.053,.14,teal)
if rank==10:
 for j in range(5):
  y=[-24,-14,-2,10,20][j]
  for u in [-.62,.62]:
   B('Floor marking',7+u,y,.012,.06,3.12,.012,ochre)
  for v in [-1.56,1.56]:B('Floor marking',7,y+v,.012,1.3,.06,.012,ochre)
 for y in [-24,-14,-2,10,20]:
  B('Drawer cabinet',7,y-.6,.528,.73,.96,.66,steel)
  for k in range(4):
   B('Drawer',7.38,y-.6,.29+.153*k,.063,.88,.14,teal)
   B('Pull',7.42,y-.6,.31+.153*k,.042,.36,.03,steel)
if rank==104:
 for ob in list(asset.all_objects):
  if ob.name not in ['ATO_Floor2_Main','ATO_Floor3_Main','ATO_Revive_Units']:continue
  for (x,y,z),w,d,a1 in faces(ob):
   if 1.29<w<1.34 and .58<d<.63:notebook(x,y,z,a1)
   if abs(w-1.91)<.01 and abs(d-1.02)<.01:
    for j in [-1,0,1]:B('Bed stripe',x+j*.083*cos(a1),y+j*.083*sin(a1),z+.019,.067,d,.036,gold if not j else navy,a1)
 bouquet(-424.31,80.16,1.63);books(-425,80.13,1.63)
 local_frame(-425.2839,65.0183,1.4017)
 for x in [-.16,1.16,2.48]:
  rod('Suspension',(x,-.75,3.3),(x,-.75,4.08),.021,gold)
  disk('Glass pendant',x,-.75,3.25,.24,.25,light)
 view((-40,0,5.6),(-6,0,5.8),28)
 view((-9,2.7,2.72),(-2.6,-1.8,2.25),21)
 view((-3.8,9.6,2.75),(1,17.5,2.55),22)
 view((3.6,3,2.75),(1.1,-.74,2.01),21)
if rank==48:
 for x,y in [(.01,2.98),(3.02,-3.18),(-7.03,-.27)]:notebook(x,y,4.376 if x>-5 else 1.55)
 B('Archive mat',6.26,-.11,1.564,1.41,1.03,.025,teal)
 B('Atlas',6.22,-.07,1.582,1.17,.87,.011,linen)
 for j in range(17):
  B('Grid',5.69+j*.066,-.07,1.589,.004,.81,.002,stone)
  B('Grid',6.22,-.45+j*.047,1.59,1.12,.004,.002,stone)
  rod('River',(5.72+j*.057,-.31+.17*sin(j*.52),1.595),(5.72+(j+1)*.057,-.31+.17*sin((j+1)*.52),1.595),.012,blue)
 books(6.84,.41,1.59)
 for y in [-.72,-.62]:rod('Scroll',(5.72,y,1.599),(6.48,y,1.599),.049,linen)
 bouquet(2.83,1.5,1.543);lamp(1.92,1.52,1.543,.147)
 label('WELCOME',.15,1.054,2.69,.18,linen,pi)
 view((9.29,-19.16,8.27),(.1,-3.31,2.48),33)
 view((.44,4.01,2.36),(.46,.95,1.96),16)
 view((5.48,-1.75,2.27),(6.82,.60,2.20),20)
 view((-3.86,3.17,5.08),(-1.59,3.2,4.82),19)
if rank==52:
 for ob in list(asset.all_objects):
  if not ob.name.startswith('East Wing') or 'tablet' not in ob.name:continue
  for (x,y,z),w,d,a1 in faces(ob):
   if w>1.35 and d>.61:
    notebook(x+.24,y,z,a1);books(x-.38,y,z,a1)
 books(-.85,11.63,1.24);bouquet(-.06,11.59,1.24)
 for x in [-2.87,1.91]:urn(x,13.84,.45,.44)
 for x in [-2.76,1.82]:B('Carpet braid',x,11.68,.47,.069,3.68,.016,ochre)
 for y in [9.87,13.49]:B('Carpet braid',-.47,y,.47,4.61,.069,.016,ochre)
 for x in [-13.55,-13.25]:
  B('Cover',x,13.19,2.48,.3,.42,.04,navy)
  B('Paper',x,13.19,2.528,.28,.396,.056,linen)
 for x in [-23.62,-14.39]:
  B('Screen edge',x,14.9,5.05,.13,.105,5.25,wood)
  B('Brass inlay',x,14.84,5.05,.04,.029,5.25,gold)
 view((-34,-39,6),(-19,-18,7.9),29)
 view((-19,-10.36,4.45),(-18.99,14.6,5.8),26)
 view((-3.6,8.78,2.04),(-.51,13.74,1.72),20)
 view((13.71,-7.85,3.43),(12.95,4.59,2.84),23)
if rank==104:
 def ball(x,y,m):
  vs,fs=batch[(level,'Billiards',m)]
  k=len(vs)
  for j in range(9):
   phi=(j-4)*.39
   for n in range(12):
    a=n*pi/6
    vs.append((x+.031*cos(phi)*cos(a),y+.031*cos(phi)*sin(a),2.006+.031*sin(phi)))
    if j:
     h=k+12*j+n;l=k+12*j+(n+1)%12
     fs.append((h-12,l-12,l,h))
  fs.append(tuple(range(k+11,k-1,-1)));fs.append(tuple(range(k+96,k+108)))
 for j in range(5):
  for k in range(j+1):ball(1.49+j*.056,-.75+(k-j*.5)*.065,[ochre,blue,wine,frame,teal][(k+2*j)%5])
 ball(.59,-.69,white)
 for y in [-1.39,-.11]:
  for j in range(9):disk('Rail marker',.19+j*.24,y,1.942,.014,.015,linen)
if rank==48:
 books(.57,2.72,1.543)
 bouquet(1.22,2.63,1.543)
if rank==52:
 for y in [-5.94,-2.44,1.04]:
  sideart(15.31,y,3.31,1.69,1.16)
  for x in [11.26,13.88]:
   rod('Stem',(x,y,4.46),(x,y,5.29),.022,frame)
   disk('Pendant',x,y,4.39,.27,.16,gold)
   disk('Glass',x,y,4.29,.24,.044,light)
 B('Slide',-18.99,14.897,5.11,8.9,.016,4.92,navy)
 label('PURDUE',-19,14.863,5.64,1.06,linen)
 label('UNIVERSITY CHURCH   /   114',-19,14.861,4.47,.37,gold)
 B('Rule',-19,14.865,5,5.1,.018,.042,gold)
