from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='dc7793d70e920b0804389dcc0a0df39a3c16d5915107cd3dbc6aa6c8eb62e2b5'
orient(0)
orient(30.621)
def xyz(u,v,z):return (-565.898756+u*U[0]+v*V[0],1992.701632+u*U[1]+v*V[1],z)
texture(brick,.216,.072,(.249,.065,.025),(.119,.032,.014),(.38,.29,.23),.004)
texture(roof,.31,.17,(.125,.073,.045),(.082,.047,.032),(.043,.028,.019),.003)
for o in asset.all_objects:
 if o.type!='MESH':continue
 for j,m in enumerate(o.data.materials):
  if m.name=='Mat_Brick_Russet':o.data.materials[j]=brick
  if m.name=='Mat_Roof_ShingleBrown':o.data.materials[j]=roof
def local(o,v):
 p=o.matrix_world@v-Vector(xyz(0,0,0))
 return (p.x*U[0]+p.y*U[1],p.x*V[0]+p.y*V[1],p.z)
# Locate long drywall faces at finished floor level.
o=bpy.data.objects['FEXP_Interior_SlabsCeilingsPartitions']
for f in o.data.polygons:
 if o.data.materials[f.material_index].name!='Mat_Int_Drywall':continue
 xx,yy,zz=zip(*(local(o,o.data.vertices[k].co) for k in f.vertices))
 if min(zz)>.19 or max(zz)<.27:continue
 u=sum(xx)/len(xx);v=sum(yy)/len(yy);w=max(xx)-min(xx);d=max(yy)-min(yy)
 if min(w,d)<.005 and max(w,d)>.19:B('Cove base',u,v,.179,max(w,.024),max(d,.024),.115,frame)
# Expand patio seating and shift umbrella assemblies away from advertising panels.
o=bpy.data.objects['FEXP_Exterior_FriezeCorniceSignageSite']
F=0
for x,y,u,v in [(-1.05,.55,-1.42,.29),(-1.05,1.78,-3.56,.53),(-1.75,20.68,-4.1,22.08),(-1.75,21.92,-1.95,21.99)]:
 for vert in o.data.vertices:
  a0,b0,h=local(o,vert.co);r=math.hypot(a0-x,b0-y)
  if r<.59 and h<2.49:
   scale=1.57 if h>2 else 1
   vert.co=o.matrix_world.inverted()@Vector(xyz(u+(a0-x)*scale,v+(b0-y)*scale,h))
 for k in [-1,1]:chair(u,v+k*.74,0 if k==1 else pi,navy)
for j in range(17):B('Intake',16.526,15.5,.173+j*.048,.044,1.11,.024,steel)
disk('Condenser fan',16.13,15.5,1.063,.33,.026,frame)
for j in [-1,1]:
 rod('Meter',(15.84,18.15+.265*j,1.78),(15.94,18.15+.265*j,1.78),.163,frame)
 rod('Dial',(15.94,18.15+.265*j,1.78),(15.96,18.15+.265*j,1.78),.119,white)
 B('Conduit',15.74,18.15+j*.27,.579,.063,.064,1.158,steel)
B('Door hood',15.83,19.75,2.41,.7,1.37,.087,steel)
B('Service lamp',15.72,19.75,2.32,.2,.59,.081,light)
for y in [19.24,20.26]:B('Casing',15.575,y,1.22,.14,.08,2.21,frame)
# One original packed atlas, UVs on the shelf-facing side of every package.
im=bpy.data.images.load(str(D/'labels.png'));im.pack();im.filepath='//labels.png'
m=mat('Grocery graphics',(.8,.7,.4));t=m.node_tree;tex=t.nodes.new('ShaderNodeTexImage');tex.image=im;t.links.new(tex.outputs[0],t.nodes.get('Principled BSDF').inputs[0])
vs=[];fs=[];uvs=[]
def pack(x,y,z,side,w,h,num,arc=0):
 n=7 if arc else 1
 for j in range(n):
  off=len(vs)
  for l,b in [(j,0),(j+1,0),(j+1,1),(j,1)]:
   a0=(l/n-.5)*2.95
   dx=side*arc*cos(a0);dy=side*(arc*sin(a0) if arc else (l/n-.5)*w)
   vs.append((x+dx,y+dy,z+b*h))
   uvs.append(((num%4+.012+.976*l/n)/4,(1-num//4+.012+.976*b)/2))
  fs.append(tuple(range(off,off+4)))
for g,u in enumerate([5.4,7.15,8.9,10.65]):
 for j,z in enumerate([.58,.92,1.26,1.60]):
  for k in [-1,1]:
   y=6.36;q=0;x=u+k*.17
   while y<14.94:
    typ=(q+g+j)%3;idx=(q//3+g+j*2)%8
    if typ==0 and y+.18<=15.05:
     for dy in [.06,.16]:pack(x,y+dy,z+.023,k,0,.125,idx,.045)
    if typ==1 and y+.18<=15.05:pack(x+k*.056,y+.08,z+.016,k,.153,.197,idx)
    if typ==2 and y+.22<=15.05:pack(x+k*.086,y+.1,z+.012,k,.191,.129,idx)
    q+=1;y+=.21 if typ==1 else .25
   for b in range(13):B('Shelf tickets',u+.325*k,6.51+b*.68,z-.016,.012,.153,.03,linen)
for j,z in enumerate([.56,1,1.44,1.88]):
 for l in range(28):
  for x,k in [(12.56,-1),(12.84,1)]:pack(x,5.25+l*.4,z+.04,k,0,.139,(j+l//4)%8,.053)
ob=mesh('Packed labels',vs,fs,m);layer=ob.data.uv_layers.new()
for loop in ob.data.loops:layer.data[loop.index].uv=uvs[loop.vertex_index]
for y in [8.55,10.05,11.55]:
 B('POS display',2.107,y,1.483,.02,.337,.188,blue)
 for j in range(4):B('Order line',2.094,y-.047,1.44+j*.032,.009,.16,.012,linen)
 for j in range(3):
  for l in range(3):B('Keypad',1.837+j*.033,y+.308+l*.036,1.249,.026,.027,.019,frame)
for j in range(4):
 B('Impulse rack',3.439,10.3,.316+j*.226,.21,3.95,.026,dark)
 for k in range(26):B('Gum pack',3.42,8.46+.146*k,.414+j*.226,.134,.136,.161,[blue,gold,linen,moss][(k//3+j)%4])
for j in range(17):B('Quarry joint',4.51+.304*j,20.17,.132,.007,3.74,.003,dark)
for j in range(13):B('Quarry joint',6.95,18.33+.304*j,.132,4.91,.007,.003,dark)
for j in range(29):B('Baffle',5.22+j*.081,21.55,2.292,.039,.86,.024,frame)
for x in [5.37,7.27]:B('Hood light',x,21.098,2.282,.34,.083,.047,light)
for x in [4.91,7.29]:
 for j in range(8):B('Belt',x+.064*j,21.59,1.252,.046,.387,.021,frame)
B('Shelf',8.56,21.91,1.91,1.42,.26,.05,steel)
for j in range(7):disk('Prep canister',7.99+j*.19,21.91,2.064,.076,.256,[steel,linen,navy][j%3])
for v in [-3.7,3.1,9.9,16.7,23.5,30.3]:
 for k in [-1,1]:
  x=-26.24+k*.38
  pts=[(x+k*.15*sin(j*pi/14),v-.55-.37*sin(j*pi/14),2.08-1.81*sin(j*pi/28)) for j in range(14)]
  pts += [(x+k*.08,v-.52,.265),(x+k*.065,v-.495,.41),(x+k*.06,v-.495,1.21)]
  for a0,b0 in zip(pts,pts[1:]):rod('Hose',a0,b0,.027,frame)
  B('Boot',x,v-.495,1.29,.153,.139,.33,frame)
  B('Grip',x+k*.086,v-.484,1.35,.072,.109,.19,moss)
  B('Display bezel',-26.24+k*.31,v,1.55,.026,.761,.728,frame)
  B('LCD',-26.24+k*.331,v,1.64,.026,.56,.32,blue)
  for j in [-1,0,1]:B('Button',-26.24+k*.335,v+j*.2,1.314,.046,.136,.109,gold)
for v in [6.5,7.6,8.7,12.8,13.9]:
 B('Tape',14.77,v+.36,.475,.079,.721,.012,linen)
 B('Case slip',14.41,v+.36,.31,.014,.31,.17,white)
 for j in range(8):B('Mark',14.396,v+.28+j*.019,.313,.014,.009,.087,frame)
finish()
