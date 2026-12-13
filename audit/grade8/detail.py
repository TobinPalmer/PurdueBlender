import re,random
random.seed(rank)
teal=mat('Peacock enamel',(.022,.16,.17));wine=mat('Claret',(.29,.04,.035));ochre=mat('Ochre',(.71,.32,.059));pine=mat('Juniper',(.042,.14,.05));jade=mat('Jade',(.16,.39,.09))
accent={54:teal,74:ochre,76:blue,126:gold,118:wine,62:moss,72:wine,210:blue}.get(rank,navy)
level='Detail'
def leafball(x,y,z,r,m):
 vs,fs=batch[(level,'Botanical',m)]
 k=len(vs)
 for j in [-1,1]:
  for t in range(7):
   a1=t*2*pi/7+.2*j
   vs.append((x+r*.84*cos(a1),y+r*.84*sin(a1),z+j*.54*r))
 vs.extend([(x,y,z-r),(x,y,z+r)])
 for t in range(7):
  u=k+t;v=k+(t+1)%7;fs.extend([(u,v,v+7,u+7),(k+14,v,u),(k+15,u+7,v+7)])
def bouquet(x,y,z,h=.37):
 disk('Glazed vase',x,y,z+.205*h,.18*h,.41*h,teal,N=14)
 for k in range(9):
  a1=2.4*k;u=x+.29*h*cos(a1);v=y+.29*h*sin(a1)
  B('Stem',(x+u)/2,(y+v)/2,z+.48*h,.018,.017,.47*h,pine)
  leafball((x+u)/2,(y+v)/2,z+.62*h,h*.21,moss)
  leafball(u,v,z+h*(.76+.06*(k%3)),h*.16,[wine,ochre,linen][k%3])
def urn(x,y,z,r=.47):
 for a1,b,h in [(.65,0,.11),(.52,.11,.62),(.71,.73,.14),(.67,.87,.34),(.78,1.21,.12)]:disk('Cast urn',x,y,z+r*(b+h/2),a1*r,h*r,stone)
 for k in range(24):
  t=k*2.4;p=(k%6)/6
  leafball(x+.64*r*cos(t)*(1-p*.67),y+.64*r*sin(t)*(1-p*.67),z+r*(1.41+1.47*p),r*.49,[pine,moss,jade][k%3])
def lamp(x,y,z,r=.18):
 for a1,b,h,m in [(1,0,.22,frame),(.77,.22,1.64,light),(1,1.86,.19,frame),(.66,2.05,.21,gold),(.21,2.26,.35,frame)]:disk('Lantern',x,y,z+r*(b+h/2),a1*r,h*r,m)
 for j in range(6):B('Cage',x+.78*r*cos(j*pi/3),y+.78*r*sin(j*pi/3),z+r,.022,.022,1.96*r,frame)
def books(x,y,z,a=0):
 for k in range(3):
  B('Binding',x,y,z+.036+k*.073,.39,.27,.07,[wine,accent,dark][k],a+k*.094)
  B('Pages',x,y,z+.036+k*.073,.395,.26,.046,linen,a+k*.094)
def art(x,y,z,w=2,h=1.2):
 for d,t,m in [(0,0,dark),(-.03,.063,gold),(-.05,.092,linen),(-.07,.17,accent)]:B('Gallery frame',x,y+d,z,w-t*2,.041,h-t*2,m)
 for k in range(17):
  u=(w-.43)/17
  ht=(h-.43)*(.4+.25*sin(k*.45)+.11*sin(k*1.52))
  B('Art glass',x+(k-8)*u,y-.1,z-h/2+.216+ht/2,u*.89,.022,ht,ochre if k%4 else gold)
def sign(x,y,z,w,title,angle=0):
 for d,h,m in [(0,.75,frame),(.08,.65,gold),(.11,.59,accent)]:B('Enamel sign',x+d*sin(angle),y-d*cos(angle),z,w,.09,h,m,angle)
 label(title,x+.172*sin(angle),y-.172*cos(angle),z,min(.41,w*1.28/len(title)),linen,angle)
def faces(ob):
 for f in ob.data.polygons:
  if len(f.vertices)!=4:continue
  p,q,r,t=[ob.matrix_world@ob.data.vertices[k].co for k in f.vertices]
  if max(p.z,q.z,r.z,t.z)-min(p.z,q.z,r.z,t.z)>.002 or (q-p).cross(t-p).z<=0:continue
  u,v=q-p,t-p
  if v.length>u.length:u,v=v,u
  yield (p+r)/2,u.length,v.length,math.atan2(u.y,u.x)
def furnish():
 for ob in list(asset.all_objects):
  n=ob.name.lower()
  if ob.type!='MESH':continue
  if re.search(r'\b(duvet|upholstery|headboard|pillow|armrest|mattress|cushion|chair seat|cocktail table|tabletop|sofa base|sofa back|nightstand)\b',n) and not ob.modifiers and len(ob.data.vertices)<10000:
   mod=ob.modifiers.new('Rounded edges','BEVEL');mod.width=.034 if 'table' not in n else .014;mod.segments=3
  if not re.search('cocktail table|coffee table|tabletop|dining table|rug binding|duvet|desk top|study desk|bedspread|table top|throw |nightstand|worktop|work table',n):continue
  for (x,y,z),w,d,a1 in faces(ob):
   if w<.38 or d<.25 or w>9:continue
   def local(u,v,h,b,e,g,m):
    B('Inlay',x+u*cos(a1)-v*sin(a1),y+u*sin(a1)+v*cos(a1),z+h,b,e,g,m,a1)
   if 'rug' in n and d>1:
    for sgn in [-1,1]:
     for off,th,m in [(.1,.055,accent),(.18,.027,ochre),(.24,.018,dark)]:
      local(0,sgn*(d/2-off),.004,w-off*2,th,.007,m)
      local(sgn*(w/2-off),0,.004,th,d-off*2,.007,m)
     for k in range(15):local((k-7)*(w-.8)/15,sgn*(d/2-.36),.005,.083,.1,.008,accent)
   elif ('duvet' in n or 'bedspread' in n) and w>1.5:
    for j in range(5):local((j-2)*.075,0,.008,.058,d+.013,.014,[accent,linen,ochre,linen,accent][j])
   elif 'throw' in n or 'nightstand' in n:continue
   elif w>.86 and d>.44:
    if 'coffee' in n or 'cocktail' in n:
     bouquet(x-.31*cos(a1),y-.31*sin(a1),z,.44)
    elif w>1.9 and d>.92 and w<3:
     for u in [-.61,0,.61]:
      for v in [-.32,.32]:
       local(u,v,.012,.44,.304,.014,accent)
       for t in [-.174,.174]:local(u+t,v,.029,.018,.195,.018,steel)
       local(u,v,.024,.255,.238,.012,linen)
    elif d<.9:
     books(x+.33*w*cos(a1),y+.33*w*sin(a1),z,a1)
     local(-w*.28,0,.016,.32,.225,.028,linen)
     local(-w*.28,.061,.032,.18,.02,.006,accent)
def surfaces():
 for m in list(bpy.data.materials):
  if not m.use_nodes or not m.users:continue
  nt=m.node_tree;p=next((p for p in nt.nodes if p.type=='BSDF_PRINCIPLED'),None)
  if not p or p.inputs['Normal'].is_linked:continue
  n=m.name.lower()
  if re.search('upholstery|velvet|linen|carpet|duvet|fabric|woven|pillow|curtain|rug|throw|chair|bedspread|sofa',n):scale=148;dist=.004
  elif re.search('stone|concrete|stucco|plaster|masonry|limestone|brick|slate|shingle|oak|walnut|timber|wood',n):scale=26;dist=.011
  else:continue
  geom=nt.nodes.new('ShaderNodeNewGeometry');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=3
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=dist
  for a1,b in [(geom.outputs['Position'],noise.inputs[0]),(noise.outputs[0],bump.inputs['Height']),(bump.outputs[0],p.inputs['Normal'])]:nt.links.new(a1,b)
furnish()
surfaces()
def mouldings():
 for ob in list(asset.all_objects):
  if ob.type!='MESH' or not re.search('partition|interior wall|room divider|corridor wall|room wall',ob.name,re.I):continue
  for f in ob.data.polygons:
   if len(f.vertices)!=4:continue
   ps=[ob.matrix_world@ob.data.vertices[k].co for k in f.vertices]
   z=min(p.z for p in ps);h=max(p.z for p in ps)-z
   if not 2.4<h<5.6:continue
   p,q,*_=sorted(ps,key=lambda v:v.z);w=(p-q).length
   if not 1.7<w<30 or abs(p.z-q.z)>.01:continue
   c=(p+q)/2;t=math.atan2(q.y-p.y,q.x-p.x)
   for b,d,e,m in [(.09,.18,.125,dark),(.92,.057,.105,wood),(h-.12,.13,.112,linen),(h-.21,.047,.085,stone)]:
    B('Millwork',c.x,c.y,z+b,w,e,d,m,t)
   for k in range(int(w/.78)):
    u=(k+.5)*w/int(w/.78)-w/2
    B('Stiles',c.x+u*cos(t),c.y+u*sin(t),z+.53,.048,.078,.76,wood,t)
mouldings()
if str(rank) in json.loads((folder/'views.json').read_text()):
 views.extend(json.loads((folder/'views.json').read_text())[str(rank)])
def sideart(x,y,z,w,h):
 for b,d,m in [(.05,0,dark),(.073,.08,gold),(.092,.12,linen),(.11,.22,accent)]:B('Side panel',x,y,z,b,w-d,h-d,m)
 for k in range(12):
  hh=(h-.32)*(.42+.28*sin(.63*k))
  B('Silhouette',x,y+(k-5.5)*(w-.34)/12,z-h*.5+.17+hh/2,.134,(w-.34)/14,hh,gold if k%3 else ochre)
def garden(x,y,z,w):
 B('Coping',x,y,z+.22,w,.66,.44,stone)
 B('Bed',x,y,z+.46,w-.13,.55,.045,dark)
 for k in range(int(w/.16)):
  leafball(x-w/2+.12+k*.16,y+.09*sin(k),z+.55+.08*cos(k),.23,[pine,moss,pine,jade][k%4])
  if k%3==1:leafball(x-w/2+.12+k*.16,y-.14,z+.72,.11,ochre if k%2 else linen)
def dorm(x,y,n,pitch,f,idx):
 for k in range(n):
  cy=y+(k+.5)*pitch
  for side in [-1,1]:
   cx=x+side*3.84
   label(str(idx*100+2*k+int(side>0)+1),x+side*1.053,cy-.423,f+1.55,.108,linen,-side*pi/2)
   if k==n//2:continue
   B('Flatweave',cx,cy-1.13,f+.019,3.89,1.91,.032,[wine,blue,teal][(idx+k)%3])
   for j in range(6):B('Stripe',cx,cy-1.92+.06*j,f+.038,3.86,.023,.008,linen)
   for dx in [-1.31,1.31]:
    B('Back cushion',cx+dx,cy+1.38,f+.97,1.09,.124,.42,[blue,wine,teal][(idx+k)%3])
    for j in [-1,0,1]:B('Stitch',cx+dx+j*.24,cy+1.31,f+.97,.026,.014,.35,linen)
   for dx in [-.94,.94]:B('Study board',cx+dx,cy+pitch*.5-.115,f+1.95,.45,.071,.63,wood)
  for k1 in [-1,1]:B('Walkway edge',x+k1*.97,cy,f+.011,.057,pitch,.022,gold)
def canopy(x,y,z,width):
 for j in range(5):
  B('Rafter',x+width*(j-2)*.24,y-.96,z,.086,2.08,.13,frame)
 B('Glass canopy',x,y-1,z+.086,width,2,.059,glass)
 B('Fascia',x,y-2,z,width,.099,.18,frame)
 for sgn in [-1,1]:
  u=x+sgn*width*.45
  rod('Stay',(u,y,z+1.44),(u,y-1.84,z+.14),.024,steel)
def local_frame(x,y,degrees):
 origin(x,y,degrees)
 for vs,fs in batch.values():
  vs[:]=[((u-x)*U[0]+(v-y)*U[1],(u-x)*V[0]+(v-y)*V[1],z)for u,v,z in vs]
def rack(x,y,z,w=2.4):
 for j in range(4):
  B('Display shelf',x,y,z+.42*j,w,.49,.054,wood)
  for k in range(int(w/.29)):
   u=x-w/2+.17+.29*k
   B('Cover',u,y-.13,z+.192+.42*j,.246,.081,.31,[wine,navy,teal,linen,ochre][(k+2*j)%5])
   for m in range(3):B('Title',u,y-.175,z+.287+.42*j-.037*m,.164-.025*m,.01,.018,linen if (k+2*j)%5!=3 else frame)
 for u in [x-w/2,x+w/2]:B('Bookend',u,y,z+.69,.075,.54,1.82,frame)
