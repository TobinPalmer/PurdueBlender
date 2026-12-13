# Purdue FID 786 in the dossier's local u,v frame. Retain the original asset root.
origin(-15.5042,-19.7565,.5229)
for ob in list(asset.all_objects):
 if ob.type in ('MESH','FONT','LIGHT','CURVE'):remove(ob)
buff=mat('Indiana limestone',(.633,.443,.297))
tan=mat('Salmon blend',(.44,.202,.107))
masonry(tan)
for node in tan.node_tree.nodes:
 if node.type=='TEX_BRICK':
  node.inputs['Color1'].default_value=(.546,.294,.166,1);node.inputs['Color2'].default_value=(.332,.121,.058,1)
lemon=mat('Parlor yellow',(.855,.649,.319))
taupe=mat('West shingle',(.206,.154,.113))
slate=mat('East shingle',(.226,.245,.271))
level='Envelope'
def hip(l,r,b,t,z,L,R,S,T,h,m):
 p=[(l,b,z),(r,b,z),(r,t,z),(l,t,z),(L,S,h),(R,S,h),(R,T,h),(L,T,h)]
 mesh('Hip',p,[(0,3,2,1),(4,5,6,7)]+[(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)],m)
 if h>6:B('Box fascia',(l+r)/2,(b+t)/2,z-.122,r-l,t-b,.244,white)
 else:
  for u0,u1,v0,v1 in [(7.45,27.05,-.39,2.14),(11.35,27.05,2.14,9.56),(11.35,21.33,9.56,13.45)]:
   rect('Ranch fascia',u0,u1,v0,v1,4.128,.244,white)
 rod('Ridge',(L,S,h),(R,T,h),.064,m)
 for k in (range(4) if h>6 else []):rod('Hip cap',p[k],p[k+4],.051,m)
hip(20.92,32.09,9.13,38.01,9.85,26.946,27.051,14.5,33,11.75,slate)
hip(-.39,23.35,26.41,37.22,9.75,5.7,22.77,31.75,31.86,11.05,taupe)
hip(-.397,11.79,1.73,37.22,9.751,5.64,5.76,7.5,31.81,11.08,taupe)
hip(7.45,27.05,-.39,13.45,4.25,9.5,27.039,7.14,7.26,5.95,slate)
B('Link parapet',23.401,8.52,4.609,6.8,2.04,1.319,tan)
B('Parapet coping',23.401,8.52,5.36,6.913,2.09,.18,buff)
for x,y,w,d,z in [(10.45,8.9,1.90,2.20,12.08),(-.15,17.8,1.2,2,11.98)]:
 B('Chimney',x,y,(z-.31)/2,w,d,z-.31,tan)
 B('Chimney lip',x,y,z-.293,w+.16,d+.144,.152,buff)
 for k in [-1,0,1]:
  B('Liner',x,y+k*.536,z-.126,.432,.379,.251,brick)
  B('Throat',x,y+k*.536,z,.319,.268,.014,frame)
# Window assemblies face the exterior. Masonry stops at the openings.
def facade(axis,p,sg,b,t,z,h,windows,base,top,shutters=False,inside=cream):
 def piece(n,v,w,lo,hi,dep,d,m):
  if hi-lo<.001 or w<.001:return
  if axis=='x':B(n,p+sg*dep,v,(lo+hi)/2,d,w,hi-lo,m)
  else:B(n,v,p+sg*dep,(lo+hi)/2,w,d,hi-lo,m)
 def section(l,r,lo,hi):
  piece('Brick',(l+r)/2,r-l,lo,hi,-.133,.266,tan)
  piece('Plaster',(l+r)/2,r-l,lo,hi,-.279,.036,inside)
  for k in [z+.092,h-.229]:
   if lo<=k<=hi:piece('Moulding',(l+r)/2,r-l,k-.066,k+.066,-.313,.056,white)
 cur=b
 for v,w in windows:
  section(cur,v-w/2,z,h);section(v-w/2,v+w/2,z,base);section(v-w/2,v+w/2,top,h)
  piece('Glass',v,w,base,top,-.121,.033,vision)
  piece('Sill',v,w+.224,base-.101,base,.015,.315,buff)
  piece('Soldier head',v,w+.042,top,top+.128,-.017,.081,buff)
  count=5 if w>3 else 3
  for k in range(count+1):piece('Sash',v-w/2+w*k/count,.052 if k in (0,count) else .028,base,top,-.068,.167,white)
  for k in range(5):
   q=base+(top-base)*k/4
   piece('Rail',v,w,q-.021,q+.021,-.061,.153,white)
  if shutters:
   for s1 in [-1,1]:
    u=v+s1*(w/2+.243)
    piece('Shutter',u,.413,base,top,.048,.082,navy)
    for k in [0,1]:
     q=base+(top-base)*k*.5
     piece('Inset',u,.307,q+.079,q+(top-base)*.5-.079,.101,.029,frame)
  cur=v+w/2
 section(cur,t,z,h)
bays=[12.3,16.3,20.3,24.3,28.6,33.1]
for j,(z,h,base,top) in enumerate([(0,4.732,1.051,3.48),(4.732,7.523,5.15,6.77),(7.523,9.75,7.75,9.37)]):
 level='Envelope '+str(j)
 if j:
  facade('x',31.69,1,9.53,37.61,z,h,[(v,1.12)for v in bays],base,top,True)
 else:
  for b,t,vs in [(9.53,14.8,[12.3]),(25.8,37.61,[28.6,33.1])]:facade('x',31.69,1,b,t,0,4.732,[(v,1.54) for v in vs],.95,3.48,True)
  for v in [14.8,25.8]:B('Anta',30.64,v,2.306,2.104,.296,4.611,tan)
  facade('x',29.59,1,14.8,19.12,0,4.732,[(16.3,1.53)],.95,3.48)
  facade('x',29.59,1,21.48,25.8,0,4.732,[(24.3,1.53)],.95,3.48)
 for axis,p,s1,b,t,vs in [
 ('x',0,-1,2.13,36.82,[4.7,9,13.4,21.1,25.7,30.1,34.5]),
 ('y',36.82,1,0,21.3,[2.88,7.92,13.42,18.68]),
 ('y',37.61,1,21.3,31.69,[23.82,29.14]),
 ('y',2.13,-1,0,7.7 if not j else 11.4,[2.4,5.81]),
 ('y',9.53,-1,26.8 if not j else 21.3,31.69,[]),
 ('x',11.4,1,13.2 if not j else 2.13,26.8,[15.65,19.96,24.31] if not j else [5.1,10.1,15.65,19.96,24.31]),
 ('x',21.3,-1,13.2 if not j else 9.53,26.8,[15.64,20.06,24.47]),
 ('y',26.8,-1,11.4,21.3,[14.52,18.74])]:
  facade(axis,p,s1,b,t,z,h,[(v,1.21)for v in vs],base,top)
B('North return',21.43,37.214,4.862,.26,.79,9.724,tan)
facade('x',26.8,1,0,9.53,0,4.25,[(5.2,4.8)],.95,3.85,False,lemon)
facade('y',0,-1,7.7,26.8,0,4.25,[(12,2.27),(16.4,2.27),(20.8,2.27),(24.72,1.22)],.976,3.52,False,lemon)
facade('x',7.7,-1,0,2.13,0,4.23,[],1,3)
facade('y',13.2,1,11.4,21.3,0,4.25,[(13.1,1.76),(19.58,1.76)],1.03,3.44)
level='Loggia'
for v in [18.47,22.13]:
 B('Base',31.35,v,.884,.748,.748,.248,buff)
 for z,r,h in [(1.047,.375,.097),(1.132,.319,.089),(2.39,.281,2.431),(3.61,.32,.061),(3.688,.374,.091)]:disk('Tuscan',31.35,v,z,r,h,buff,N=40)
 B('Abacus',31.35,v,3.79,.815,.815,.12,buff)
B('Frieze',30.71,20.3,4.40,2.231,11.14,1.10,buff)
for z in [3.88,4.84,4.938]:B('Fillet',31.823,20.3,z,.19,11.341,.08,stone)
label('K A P P A   A L P H A   T H E T A',31.852,20.30,4.39,.477,dark,pi/2)
for v in bays:
 B('Relief',31.725,v,7.2,.099,1.184,.857,buff)
 for z in [6.841,7.588]:B('Molding',31.797,v,z,.079,1.231,.091,stone)
 for k in range(5):
  q=2*pi*k/5
  rod('Pansy',(31.78,v+.219+.109*cos(q),7.058+.103*sin(q)),(31.834,v+.219+.109*cos(q),7.058+.103*sin(q)),.074,stone)
 for off in [-.167,.167]:
  line=[(31.807,v-.282,7.389),(31.807,v-.282+off,7.212),(31.807,v-.282,6.969)]
  for u,w in zip(line,line[1:]):rod('Kite',u,w,.029,stone)
 for dy in [.079,.364]:label('✦',31.817,v+dy,7.375,.153,stone,pi/2)
B('Portal',29.478,20.3,2.35,.247,2.36,4.70,white)
for s1 in [-1,1]:
 v=20.3+s1*.387
 B('Door',29.631,v,1.797,.096,.748,2.074,frame)
 for z in [1.338,2.299]:B('Panel',29.69,v,z,.051,.611,.816,navy)
 B('Pull',29.759,20.3+.091*s1,1.775,.059,.028,.293,gold)
 B('Sidelight',29.617,20.3+s1*.957,2.054,.054,.31,1.446,vision)
for k in range(4):B('Transom',29.616,19.467+k*.555,3.154,.046,.518,.545,vision)
B('Landing',30.94,20.3,.37,2.795,11.025,.74,buff)
for k in range(5):B('Approach',32.497+k*.327,20.3,.074*(5-k),.33,5.416,.148*(5-k),stone)
for v in [11.83,28.4,32.76,36.115]:urn(32.313,v,0,.895)
# Dining, formal parlor and residential floors. Room divisions are inferred.
def illuminate(x,y,z,power):
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=power;data.color=(1,.872,.709);data.shadow_soft_size=.343
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,z)
def sitting(x,y,m):
 lounge(x,y,m);bouquet(x-.294,y,F+.508);illuminate(x,y,F+H-1.216,113)
def bedroom(x,y,m):
 B('Rug',x,y-.238,F+.012,4.338,3.774,.024,m)
 suite(x,y,1);study(x-.234,y-2.06,F+.823,pi);books(x+.455,y-2.06,F+.823)
 for dx in [-1.29,1.29]:
  for k in range(4):B('Trim',x+dx,y-.815+.09*k,F+.723,1.305,.028,.014,white if k%2 else m)
 illuminate(x,y,F+H-.56,55)
for j,(z,h) in enumerate([(.76,4.702),(4.702,7.316),(7.316,9.70)]):
 storey(j,z,h-z)
 for l,r,b,t in [(0,11.4,2.13,36.82),(11.4,21.3,26.8,36.82),(21.3,31.69,9.53,37.61)]:
  slab(l,r,b,t,hole=(22.21,24.83,30.051,34.272) if j and l==21.3 else None)
  if l==21.3 and j<2:
   for x1,x2,y1,y2 in [(21.3,22.21,b,t),(24.83,r,b,t),(22.21,24.83,b,30.051),(22.21,24.83,34.272,t)]:ceiling(x1,x2,y1,y2)
  else:ceiling(l,r,b,t)
 if j<2:stair(23.52,30.05,h-z)
 for x in [22.178,24.866]:wall('y',x,30.05,34.337,[],cream)
 wall('x',34.337,22.18,24.87,[],cream)
 if not j:
  sitting(25.247,16.033,linen);sitting(25.51,25.23,teal)
  wall('x',22.152,23.41,29.324,[],sage)
  art(25.347,22.031,2.85,2.8,1.344)
  label('ALPHA CHI',25.521,22.017,3.972,.319,gold)
  for y in [17,23.704]:plant(28.853,y)
  wall('y',21.35,9.53,13.2,[(11.606,1.957)],lemon)
  for x in [13.92,18.657]:
   for y in [29.343,33.925]:
    dining(x,y)
    illuminate(x,y,3.067,86)
    for k in [-1,1]:
     for d in [-1,1]:
      disk('Plate',x+d*.561,y+k*.273,1.598,.171,.026,white)
      disk('Bowl',x+d*.561,y+k*.273,1.636,.098,.054,teal)
  for y in [17.42,22.596]:
   for x in [3.355,8.191]:dining(x,y);illuminate(x,y,3.07,88)
  wall('x',25.731,.26,11.31,[(5.847,1.86)],sage)
  kitchen(5.84,36.17,10)
  table(5.303,32.421,5.634,1.436,stone)
  panel(5.381,32.42,4.78);panel(5.381,28.15,4.78)
  wall('x',13.24,.28,11.31,[(5.23,1.86)],cream)
  sitting(4.129,8.316,linen);library(2.146,12.794,3.12)
  plant(1.038,4.696)
  seminar(28.427,32.29,2,3,True)
 else:
  for x in [5.73,26.49]:
   y0=2.13 if x<10 else 9.53
   end=36.82 if x<10 else 29.501
   n=5 if x<10 else 3
   pitch=(end-y0)/n
   for k in range(n):
    y=y0+(k+.5)*pitch
    for d in [-1,1]:
     xx=x+d*(3.25 if x<10 else 2.957)
     bedroom(xx,y+.598,teal if (j+k)%2 else wine)
     wall('y',x+d*.734,y-pitch/2,y+pitch/2,[(y-.212,1.14)],cream)
     if k:
      wall('x',y-pitch/2,min(x+d*.734,x+d*(5.598 if x<10 else 5.084)),max(x+d*.734,x+d*(5.598 if x<10 else 5.084)),[],sage if k%2 else cream)
    panel(x,y,1.144)
  for x in [14.05,18.779]:
   table(x,32.563,3.231,1.06,stone);panel(x,32.56,2.921)
   for dx in [-1,0,1]:
    chair(x+dx,31.702,pi,teal);study(x+dx,32.581,F+.818)
  sitting(28.254,33.646,blue)
  wall('y',11.37,26.8,36.82,[(29.4,1.83),(34.3,1.6)],cream)
  wall('x',29.53,24.955,31.463,[(26.537,1.59)],cream)
storey('1957',.76,3.433)
slab(7.7,26.8,0,2.13);slab(11.4,26.8,2.13,9.53);slab(11.4,21.3,9.53,13.2)
ceiling(11.4,26.8,0,9.53);ceiling(11.4,21.3,9.53,13.2);ceiling(7.7,11.4,0,2.13)
wall('y',11.41,2.13,13.2,[(5.482,2.25)],lemon)
wall('x',9.53,21.3,26.8,[],lemon)
sitting(22.36,5.23,linen);sitting(15.511,5.131,blue)
B('Breast',11.628,8.903,2.398,.306,4.053,3.271,tan)
B('Hearth',12.016,8.903,.826,1.073,3.385,.124,buff)
B('Firebox',11.834,8.903,1.456,.171,1.597,1.193,frame)
for d in [-1,1]:
 B('Casing',11.962,8.903+d*.949,1.528,.316,.239,1.351,white)
 for k in range(5):B('Flute',12.134,8.903+d*.949-.088+.044*k,1.544,.031,.022,1.238,cream)
for z,w in [(2.123,2.22),(2.201,2.36),(2.285,2.53)]:B('Mantel',11.978,8.903,z,.527,w,.091,white)
B('Overmantel',11.877,8.903,3.099,.257,2.301,1.556,white)
for k,txt in enumerate(['ALPHA CHI CHAPTER','KAPPA ALPHA THETA','MAY 22, 1915']):label(txt,12.018,8.903,3.134-.198*k,.146,dark,pi/2)
label('ΚΑΘ',12.027,8.903,3.559,.282,gold,pi/2)
for x in [12.639,19.969,25.308]:plant(x,1.043)
for x in [14.627,18.9,23.462]:B('Rafter',x,4.891,3.938,.129,9.127,.14,white)
B('Court lawn',16.358,20,.078,9.903,13.6,.127,moss)
for x in [12.35,20.35]:
 B('Paving',x,20,.166,1.711,13.56,.133,stone)
 for y in [15.9,19.948,24.236]:urn(x,y,.231,.591)
for y in [14.4,25.579]:B('Paving',16.35,y,.166,6.341,1.657,.126,stone)
view((57,8,5.881),(31.8,21.22,5.216),32)
view((41.88,20.36,2.07),(30,20.3,2.98),26)
view((36.4,-15.2,5.19),(17.3,5.45,3.636),28)
view((38.545,17.31,7.87),(31.69,20.32,7.002),38)
view((18.073,9.437,2.46),(11.642,8.9,2.33),27)
view((24.42,1.035,2.378),(16.294,6.8,2.057),20)
view((22.188,18.877,2.365),(27.5,15.236,2.069),22)
view((12.099,27.694,2.514),(18.055,34.722,1.933),20)
view((30.849,10.248,6.18),(29.407,13.988,5.526),21)
view((12.31,28.12,8.93),(16.321,32.437,8.469),22)
view((13.479,14.338,2.328),(20.21,25.986,3.514),20)
# Complete ground-floor returns and hall separations.
storey('Ground',.76,3.942)
wall('x',2.13,7.7,11.4,[(9.511,1.621)],lemon)
wall('y',11.405,26.8,36.82,[(28.222,1.693),(34.862,1.704)],cream)
wall('y',21.31,26.8,36.82,[(28.229,1.761),(34.725,1.912)],cream)
wall('x',29.643,24.931,31.44,[(27.171,1.82)],sage)
for j,z in enumerate([4.702,7.316]):
 storey(j+1,z,[2.614,2.384][j])
 wall('x',29.529,21.59,24.955,[(23.531,1.622)],cream)
 for y in [28.04,35.34]:plant(12.171,y)
 for k in range(3):
  B('Acoustic artwork',14.259+k*2.11,36.481,F+1.312,1.526,.063,1.062,navy)
  for p in range(12):
   v=.318+.291*sin(p*.432+k)
   B('Graphic',13.687+k*2.11+p*.105,36.437,F+.921+v/2,.079,.033,v,ochre)
# Stone wing walls and continuous loggia platform.
B('Loggia soffit',30.613,20.299,3.856,2.22,10.989,.077,buff)
for d in [-1,1]:
 y=20.3+d*2.625
 for x,z in [(32.434,.735),(33.916,.146)]:
  rod('Newel',(x,y,z),(x,y,z+.86),.028,frame)
  disk('Shoe',x,y,z+.014,.081,.041,frame)
 for z in [.478,.999]:rod('Handrail',(32.434,y,z+.591),(33.916,y,z),.031,frame)
 for k in range(14):
  y=20.3+d*(3.412+.409*k)
  leafball(32.091,y,.415,.403,pine if k%3 else moss)
  leafball(32.372,y,.332,.326,jade if k%2 else pine)
for x,y,z in [(31.774,9.943,9.61),(31.781,37.272,9.61),(-.074,2.453,9.474),(-.074,36.494,9.474),(26.892,.394,4.072),(26.896,9.096,4.072)]:
 rod('Leader',(x,y,.152),(x,y,z),.059,buff)
 for j in range(1,1+int(z/2)):B('Bracket',x,y,j*1.925,.171,.144,.05,stone)
# Crown and pilasters around the verified fireplace.
for x in [11.81,26.407]:B('Crown',x,5.793,3.946,.234,7.487,.137,white)
for y in [7.779,10.029]:
 B('Overmantel stile',12.034,y,3.1,.089,.119,1.566,white)
for k in range(9):B('Grate',11.967,8.366+k*.134,1.114,.038,.028,.436,steel)
for x in [15.511,22.36]:
 for k in range(14):B('Woven motif',x-2.056+k*.319,3.697,.809,.106,.106,.01,linen,pi/4)
storey('Dining',.76,3.942)
for k in range(7):B('Dining beam',12.123+k*1.356,31.81,4.431,.122,9.689,.173,wood)
for x in [13.92,18.657]:
 for y in [29.343,33.925]:pendant(x,y,.981,.392)
view((28.446,17.863,8.845),(29.921,20.394,8.145),20)
view((17.32,23.19,10.415),(21.91,11.48,5.182),24)
# The ranch intersects the taller bars. Do not leave roof undersides
# through the common room at the junction.
for ob in list(asset.all_objects):
 if ob.type!='MESH':continue
 if ob.name.startswith('Hip') and len(ob.data.vertices)==8 and boxbounds(ob)[5]<6.1:
  bpy.context.view_layer.objects.active=ob
  for cx,cy,w,d in [(7.2,11.2,8.28,18.02),(26.0,14.4,9.26,9.571)]:
   cutter=box('Cut',cx,cy,5,w,d,4,white)
   mod=ob.modifiers.new('Roof return','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter
   bpy.ops.object.modifier_apply(modifier=mod.name)
   remove(cutter)
  assert len(ob.data.polygons)>6
# Raised trim around the study panels.
for z in [4.702,7.316]:
 for x in [13.87,16.71,19.578]:illuminate(x,32.55,z+1.928,49)
