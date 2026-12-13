# FID 915. Reconstruct in the dossier's local axes. All dimensions in metres.
origin(0,0)
# Refit the original named interior batches to the new bench layout.
reuse={'Bench top':'Research benches and interior tables','Compost':'Plant media and pots',
 'Nursery pot':'Pots','Stem':'Plant stems','Grow strip':'Full-spectrum LED strips',
 'Rollers':'Central plant phenotyping conveyor','Tray':'Greenhouse propagation trays'}
legacy={o.name:o for o in asset.all_objects if o.name in reuse.values() or o.name.startswith('Foliage variant')}
for ob in list(asset.all_objects):
 if ob.name in legacy:continue
 if ob.type in {'MESH','FONT','CURVE','LIGHT'}:remove(ob)
root=next((o for o in asset.all_objects if o.name.startswith('AssetRoot')),None)
if not root:
 root=bpy.data.objects.new('AssetRoot',None);asset.objects.link(root)
root.location=(0,0,0)
brick=mat('Russell Street common bond',(.28,.088,.055));masonry(brick)
alu=mat('Extruded aluminum',(.63,.69,.71),.29,.62)
zinc=mat('Weathered zinc',(.29,.36,.38),.46,.52)
pot=mat('Earthenware',(.48,.133,.05))
soil=mat('Potting mix',(.064,.035,.023))
cement=mat('Cast stem wall',(.43,.425,.389))
pane=mat('Horticultural glass',(.54,.73,.72),.15)
nt=pane.node_tree;bs=nt.nodes.get('Principled BSDF')
bs.inputs['Metallic'].default_value=.32
trans=nt.nodes.new('ShaderNodeBsdfTransparent')
mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.79
nt.links.new(bs.outputs[0],mix.inputs[1]);nt.links.new(trans.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
def poly(name,pts,m):
 vs,fs=batch[(level,name,m)];k=len(vs);vs.extend(pts);fs.append(tuple(range(k,len(vs))))
def beam(p,q,w,m=alu,name='Glazing bars'):
 d=Vector(q)-Vector(p);u=d.orthogonal().normalized()*w/2;v=d.cross(u).normalized()*w/2
 vs,fs=batch[(level,name,m)];k=len(vs)
 for pt in [p,q]:
  for h,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:vs.append(tuple(Vector(pt)+h*u+j*v))
 fs.extend(tuple(k+n for n in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def crop(x,y,z,r,seed):
 # Small tapered pots with individual folded lanceolate leaves.
 m=[pot,frame,teal][seed%3]
 vs,fs=batch[(level,'Nursery pot',m)];k=len(vs)
 for dz,rad in [(0,.73*r),(r*1.52,r)]:
  for j in range(8):
   t=pi*j/4;vs.append((x+rad*cos(t),y+rad*sin(t),z+dz))
 for j in range(8):fs.append((k+j,k+(j+1)%8,k+8+(j+1)%8,k+8+j))
 z+=r*1.52
 poly('Compost',[(x+r*cos(j*pi/4),y+r*sin(j*pi/4),z) for j in range(8)],soil)
 h=r*random.uniform(1.6,3.8)
 B('Stem',x,y,z+h/2,.014,.014,h,pine)
 for j in range(8):
  t=j*2.4+seed;u=cos(t);v=sin(t);l=r*(1.95-.125*j);b=z+h*(j+1)/8
  p=(x,y,b);q=(x+l*u,y+l*v,b+l*(j*.115-.21));c=(x+.53*l*u,y+.53*l*v,b+l*.38)
  for sgn in (-1,1):
   f=(c[0]-v*l*.29*sgn,c[1]+u*l*.29*sgn,c[2]-.16*l)
   poly('Leaves',[p,c,q,f] if sgn==1 else [p,f,q,c],[jade,moss,pine][(j+seed)%3])
 if seed%4==1:
  for j in range(5):
   t=2*pi*j/5;u,v=cos(t)*r,sin(t)*r
   poly('Buds',[(x,y,z+h),(x+.22*u+.19*v,y+.22*v-.19*u,z+h+.036),(x+.46*u,y+.46*v,z+h+.064),(x+.22*u-.19*v,y+.22*v+.19*u,z+h+.036)],ochre if seed%8==1 else coral)
def house(tag,l,r,b,t,e,ridge,ns=False,outer=(True,True),ends=(True,True),rows=4):
 global level
 level=tag
 L,W=(t-b,r-l) if ns else (r-l,t-b)
 def P(u,v,z):return (r-v,b+u,z) if ns else (l+u,b+v,z)
 def C(name,u,v,z,w,d,h,m):B(name,*P(u,v,z),d if ns else w,w if ns else d,h,m)
 def rail(u,v,z,j,k,h,w=.052,m=alu):beam(P(u,v,z),P(j,k,h),w,m)
 def top(v):return e+(ridge-e)*(1-abs(v*2/W-1))
 base=.85 if not ns else .95
 C('Slab',L/2,W/2,.053,L-.008,W-.008,.106,cement)
 n=round(L/(1.18 if ns else .94))
 for side in range(2):
  v=W*side
  poly('Lights',[P(0,v,e),P(L,v,e),P(L,W/2,ridge),P(0,W/2,ridge)][::1-2*side],pane)
  C('Gutter',L/2,v,e,L,.146,.132,zinc)
  for k in range(1,5):
   y=v+(W/2-v)*k/5
   C('Purlin',L/2,y,top(y)-.045,L,.046,.077,alu)
  y=W/2+(.55 if side else -.55)
  C('Vent stop',L/2,y,top(y)+.034,L,.055,.065,zinc)
  # Break the sill, glazing and posts at every communicating door.
  holes=[]
  if tag=='Spine':
   holes=[y-b for y in ([-18.07,-2.89,12.45] if not side else [-17.55,-2.71,12.52])]
  if tag=='Phenotyping 6' and not side:holes=[27.95-b]
  if tag=='North gallery':holes=[10.83-l]
  if tag=='Phenotyping 1' and side:holes=[(32.28-b+L)/2]
  if outer[side]:
   sections=[];start=0
   for y in holes:
    if y>L-.6:continue
    sections.append((start,y-.61));start=y+.61
    C('Portal',y,v,2.312,1.3,.134,.104,zinc)
    for j in [-1,1]:C('Jamb',y+.603*j,v,1.192,.071,.13,2.19,zinc)
    poly('Header',[P(y-.61,v,2.36),P(y+.61,v,2.36),P(y+.61,v,e),P(y-.61,v,e)],pane)
   sections.append((start,L))
   for u0,u1 in sections:
    C('Knee wall',(u0+u1)/2,v,base/2,u1-u0,.145,base,cement)
    C('Sill',(u0+u1)/2,v,base,u1-u0,.195,.087,alu)
    for k in range(1,round(e-base)):C('Rail',(u0+u1)/2,v,base+(e-base)*k/round(e-base),u1-u0,.056,.055,alu)
    poly('Sides',[P(u0,v,base),P(u1,v,base),P(u1,v,e),P(u0,v,e)][::1-2*side],pane)
  for j in range(n+1):
   u=L*j/n
   rail(u,v,e,u,W/2,ridge,.056)
   if (outer[side] or j%4==0) and all(abs(u-y)>.58 for y in holes):C('Post',u,v,e/2,.092 if j%4==0 else .05,.079,e,alu)
   if j%4==0:
    rail(u,v,e-.1,u,W/2,e-.1,.088,zinc)
    rail(u,v,e-.1,u,W*.5,ridge-.08,.085,zinc)
    for k in [1,2,3]:
     y=v+(W/2-v)*k/4
     rail(u,y,e-.1,u,y,top(y)-.05,.039,zinc)
     rail(u,y,e-.1,u,y+(W/2-v)*.25,top(y+(W/2-v)*.25)-.06,.036,zinc)
 C('Ridge vent',L/2,W/2,ridge+.036,L,.19,.105,alu)
 for side in range(2):
  u=side*L
  if not ends[side]:
   if tag.startswith('Phenotyping'):
    poly('Clerestory',[P(u,0,5.35),P(u,W,5.35),P(u,W,e),P(u,W/2,ridge),P(u,0,e)],pane)
    for k in range(9):
     y=W*k/8;rail(u,y,5.35,u,y,top(y))
   continue
  door=W/2 if ns else W-1.19
  if tag=='Range 8' and not side:door=7.07
  for p,q in [(0,door-.55),(door+.55,W)]:
   C('Stem wall',u,(p+q)/2,base/2,.15,q-p,base,cement)
   poly('End panels',[P(u,p,base),P(u,q,base),P(u,q,e),P(u,p,e)][::2*side-1],pane)
  poly('Gable',[P(u,0,e),P(u,W,e),P(u,W/2,ridge)][::2*side-1],pane)
  count=16 if not ns else (4 if W<6 else 8)
  for j in range(count+1):
   v=W*j/count;z=2.26 if abs(v-door)<.55 else base
   C('Stile',u,v,(z+top(v))/2,.09,.061,top(v)-z,alu)
  for z in [base,1.73,2.27,e]:
   if z<2.2:
    for p,q in [(0,door-.55),(door+.55,W)]:C('Transom',u,(p+q)/2,z,.093,q-p,.068,alu)
   else:C('Transom',u,W/2,z,.093,W,.068,alu)
  for v in [door-.55,door+.55]:C('Jamb',u,v,1.19,.16,.08,2.25,zinc)
  C('Door',u,door,1.18,.04,1.035,2.14,pane)
  for z in [.28,1.09,2.25]:C('Kick rail',u,door,z,.112,1.07,.112,zinc)
  C('Pull',u+.107*(2*side-1),door+.413,1.21,.04,.034,.39,frame)
  if e>2.32:C('Header glazing',u,door,(e+2.28)/2,.018,1.09,e-2.28,pane)
  if ns and b<-50 and not side and W>6:
   for v in [W*.24,W*.76]:
    C('Vent housing',-.27,v,1.482,.58,1.10,1.25,zinc)
    C('Exhaust',-.582,v,1.482,.041,.99,1.16,frame)
    C('Plinth',-.32,v,.43,.64,1.11,.86,cement)
    poly('Weather hood',[P(-.76,v-.58,1.99),P(-.76,v+.58,1.99),P(0,v+.58,2.22),P(0,v-.58,2.22)],alu)
    for h in [-.56,.56]:rail(-.76,v+h,1.99,0,v+h,2.22,.055)
    for j in range(11):C('Louvre',-.617,v,.959+j*.101,.153,1.02,.045,alu)
 if ns and tag in ('Phenotyping 2','Phenotyping 4','South 1','South 5'):
  for u in [2,L-2]:
   for v in [0.07,W-.07]:C('Divider jamb',u,v,e/2,.08,.071,e,alu)
  poly('Partition',[P(2,.02,.106),P(L-2,.02,.106),P(L-2,.02,e),P(2,.02,e)],pane)
  for z in [.15,1.25,2.3]:C('Divider',L/2,.02,z,L-4,.068,.068,alu)
 if not rows:return
 for j in range(rows):
  v=(j+.5)*W/rows
  if ns and W>6:v+=.28*(-1 if j<rows/2 else 1)
  C('Supply',L/2,v,e-.39,L-.21,.059,.059,teal)
  for k in range(2,int(L)-1,3):
   C('Hanger',k,v,e-.218,.032,.032,.37,zinc)
   C('Drop',k,v,e-.598,.039,.039,.41,frame)
   C('Spray head',k,v,e-.824,.116,.116,.066,ochre)
  segments=round((L-4)/4)
  for k in range(segments):
   d=(L-4)/segments;u=2+(k+.5)*d
   C('Bench top',u,v,1.04,d-.104,1.144,.09,zinc)
   C('Tray',u,v,1.103,d-.166,1.04,.053,frame)
   for sgn in [-1,1]:
    C('Tray lip',u,v+sgn*.543,1.134,d-.104,.045,.106,alu)
    for end in [-1,1]:C('Leg',u+end*(d/2-.236),v+sgn*.455,.553,.076,.071,.894,zinc)
   for h in range(6):
    for sign in [-1,1]:crop(*P(u+d*(h-2.5)/6,v+sign*.244,1.13),.144,(j+3*k+len(tag))%13)
   if e>3 or k%2==0:
    z=min(3.14,e-.49)
    C('Reflector',u,v+.24,z,2.17,.15,.066,alu)
    C('Grow strip',u,v+.24,z-.044,2.07,.106,.023,light)
    for sign in [-1,1]:C('Cable',u+sign*.91,v+.24,(z+e-.1)/2,.016,.016,e-.1-z,frame)
   C('Marker',u,v+.494,1.294,.021,.022,.33,white)
   C('Tag',u,v+.494,1.466,.196,.019,.114,linen)
for number,l,r,b,t,h in [(1,14.23,47.38,48.42,59.83,5.5),(3,13.88,46.66,33.28,44.51,5.35),(5,13.88,46.37,17.95,29.14,5.35),(7,13.05,46.25,2.52,13.64,5.35),(8,-25.31,8.25,2.69,13.71,5.35),(9,13.05,46.65,-12.92,-1.7,5.3),(10,-25.38,8.25,-12.48,-1.52,5.3),(11,13.05,46.38,-28.21,-16.88,5.28),(12,-25.84,8.25,-27.79,-16.36,5.28)]:
 house('Range '+str(number),l,r,b,t,2.75,h)
 x=r+.132 if l>0 else l-.132
 B('Range plaque',x,(t+b)/2,2.22,.069,1.496,.515,teal)
 label('RANGE  '+str(number),x+(.043 if l>0 else -.043),(t+b)/2,2.22,.212,white,pi/2 if l>0 else -pi/2)
south=[-30.28,-20.735,-11.19,-1.645,7.9,12.5,21.79,31.08]
for j,(l,r) in enumerate(zip(south,south[1:])):
 house('South '+str(j),l,r,-61.09,-36.93,4.2,5.2 if j==4 else 6.6,True,(j==6,j==0),(True,True),0 if j==4 else 4)
for j in range(7):
 l=-35.8+(j-1)*8.73 if j else -42.56
 r=-35.8+j*8.73 if j<6 else 13.88
 house('Phenotyping '+str(j),l,r,17.68 if j else 32.28,42.48,6.35,7.45,True,(j==6,j<=1),(True,False),0 if j==6 else (2 if j==0 else 4))
house('North gallery',-42.56,13.88,42.48,46.59,5.35,5.55,rows=0)
house('Spine',8.25,13.05,-36.93,17.68,2.75,3.83,True,ends=(False,False),rows=0)
house('Service link',-35.8,-25.31,7.17,12.23,2.75,3.61,ends=(False,False),rows=0)
level='Phenotyping conveyor'
for x in [8.76,9.51]:
 B('Track',x,30.12,.976,.082,21.06,.19,zinc)
 for j in range(12):B('Trestle',x,20.12+j*1.82,.531,.079,.083,.85,steel)
for j in range(132):
 y=19.75+.158*j
 beam((8.78,y,.99),(9.49,y,.99),.103,alu,'Rollers')
 if j%6==0:
  B('Carrier',9.135,y,1.082,.61,.613,.074,frame)
  crop(9.135,y,1.12,.224,j//6)
for y in [22.81,33.22,39.56]:
 for x in [8.52,9.75]:B('Sensor gantry',x,y,1.42,.105,.15,2.63,teal)
 B('Crossbar',9.135,y,2.753,1.36,.161,.12,teal)
 B('Camera',9.135,y,2.603,.325,.319,.207,white)
 disk('Lens',9.135,y,2.461,.087,.093,frame)
view((11.67,19.15,1.88),(9.1,24.7,1.4),22)
view((13.18,-70.55,2.61),(3.8,-60,2.88),28)
level='North link'
rect('Slab',8.29,14.23,46.59,61.09,.053,.106,cement)
rect('Deck',8.29,14.23,46.59,61.09,4.01,.21,roof)
for x in [8.34,14.18]:
 for b,t in ([(46.59,61.09)] if x<10 else [(46.59,48.42),(48.42,59.83),(59.83,61.09)]):
  B('Brick',x,(b+t)/2,2,.136,t-b,4,brick) if x<10 or t-b<3 else B('Lintel',x,(b+t)/2,3.4,.146,t-b,1.2,brick)
B('End',11.26,61,2,5.87,.17,4,brick)
level='Headhouse'
rect('Floor',-47.1,-35.8,-26.7,32.28,.054,.108,cement)
rect('Deck',-47.1,-35.8,-26.7,32.28,3.802,.176,roof)
for x in [-47.1,-35.8]:B('Fascia',x,2.79,3.99,.23,59.17,.32,frame)
for y in [-26.7,32.28]:B('Coping',-41.45,y,3.99,11.36,.223,.32,frame)
for l,r in [(-47.1,-42.4),(-40.5,-35.8)]:rect('South',l,r,-26.7,-26.46,1.92,3.84,brick)
B('Lintel',-41.45,-26.58,3.035,1.9,.24,1.61,brick)
B('Receiving',-41.45,-26.599,1.16,1.9,.105,2.21,steel)
rect('North',-47.1,-35.8,32.04,32.28,1.92,3.84,brick)
for b,t in [(-26.7,7.17),(12.23,32.28)]:rect('East',-36.04,-35.8,b,t,1.92,3.84,brick)
B('Link header',-35.91,9.7,3.24,.22,5.06,1.18,brick)
y0=-26.46
for y in [-13.5,-8.5,-3.5,1.5,6.5,16]:
 rect('West',-47.1,-46.86,y0,y-.27,1.92,3.84,brick)
 for z,h in [(.875,1.75),(3.345,.99)]:B('Reveal',-46.98,y,z,.24,.54,h,brick)
 B('Vent frame',-47.022,y,2.3,.122,.535,1.1,white)
 B('Inset',-47.093,y,2.3,.023,.445,1,frame)
 for j in range(12):B('Louvre',-47.11,y,1.86+j*.08,.053,.444,.032,alu)
 y0=y+.27
rect('West',-47.1,-46.86,y0,27.5,1.92,3.84,brick)
rect('Return',-47.1,-45.61,27.5,27.67,1.92,3.84,brick)
B('Canopy',-46.4,29.84,3.56,1.61,4.71,.22,steel)
for y in [28.25,31.42]:B('Return',-45.65,y,1.92,.185,1.39,3.84,zinc)
B('Lintel',-45.65,29.84,3.064,.185,1.804,1.55,zinc)
for y in [29.39,30.29]:
 B('Door',-45.65,y,1.2,.137,.89,2.195,steel)
 B('Vision',-45.733,y,1.7,.045,.557,.694,vision)
 B('Push',-45.78,y,1.05,.098,.732,.061,alu)
B('Sign',-45.57,32.307,2.35,1.25,.051,.7,steel)
for j,txt in enumerate(['Lilly Hall of Life Sciences','Greenhouse Service Building']):label(txt,-45.57,32.345,2.413-.131*j,.078,frame,pi)
B('Accent',-45.134,32.351,2.589,.265,.019,.079,gold)
for y in [-17,-6,5,16,26]:
 for x in [-44.61,-38.51]:
  B('Worktop',x,y,1.04,1.39,7.4,.113,linen)
  B('Base',x,y,.55,1.27,7.27,.885,sage)
  for k in range(8):
   u=y-3.15+.9*k
   B('Panel',x+(.648 if x<-40 else -.648),u,.56,.039,.865,.789,cream)
   B('Handle',x+(.708 if x<-40 else -.708),u,.839,.076,.31,.04,steel)
   for d in [-.326,.326]:crop(x+d,u,1.097,.211,k+1)
  for d in [-1.64,1.64]:
   B('Fixture',x,y+d,3.24,.423,2.77,.153,white)
   B('Lamp',x,y+d,3.151,.356,2.694,.031,light)
   for v in [-1,1]:B('Support',x,y+d+v,3.5,.035,.035,.452,steel)
   data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=112;data.shadow_soft_size=.84
   ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(x,y+d,3.02)
view((26,-84,5),(-1,-59,3.9),22)
view((61,28,3.6),(44,39,2.84),26)
view((-55,39,3.2),(-44,31.78,2.84),28)
view((44,38.89,1.86),(31,37.3,1.49),22)
view((-6.41,-58.73,1.94),(-9,-45.7,2.25),23)
view((-41.93,-23.17,1.78),(-44,-15.44,1.55),23)
view((-31.66,19.32,1.9),(-29,31,2.69),22)
view((10.52,-32,1.8),(10.65,-18,1.59),24)
view((-83,-34,47),(-25,14,1),35)

# Keep object identity for references to legacy grouped interior meshes.
for (zone,name,material),(vs,fs) in list(batch.items()):
 key=reuse.get(name)
 if name=='Leaves':key='Foliage variant '+str([jade,moss,pine].index(material)+1)
 if key not in legacy:continue
 obj=legacy.pop(key)
 me=bpy.data.meshes.new(key+' refit');me.from_pydata(vs,[],fs);me.materials.append(material);me.update()
 obj.data=me;obj.matrix_world=__import__('mathutils').Matrix.Identity(4)
 del batch[(zone,name,material)]
assert not legacy,legacy
view((11.45,4.69,1.68),(13.06,12.45,1.48),21)
