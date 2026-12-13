# Replace the misplaced gatehouse motif with the freestanding west residence.
X,Y=-447.22,556.79

for o in list(asset.all_objects):
 if o.name.startswith(('CQW','Cary Quadrangle','Fan rim','Cast urn','Lantern','Fitout Detail Cage','Fitout Detail Cary','Fitout Detail Dressed','Fitout Detail Botanical Jade','Fitout Detail Botanical Juniper','Fitout Detail Botanical Velvet')) or o.location.x>-439 and o.type=='FONT' or o.type=='MESH' and bounds(o)[4]>14.7:
  bpy.data.objects.remove(o,do_unlink=True)
for j in range(4):
 for y in [514.79,560.99]:residence(X,y,7,5.4,.22+3.59*j,j,12.52)
bpy.context.view_layer.update()
# Map existing levels to the survey and pull the attic furnishings inside the roof.
def adapt(v):
 x,y,z=v
 if z>10.98:
  x=X+(x-X)*.548
  z=10.74+(z-10.99)*.69
 else:z=1.38+(z-.22)*3.12/3.59
 return Vector((x,y,z))
for o in list(asset.all_objects):
 if o.type=='MESH':
  if o.data.users>1:o.data=o.data.copy()
  m=o.matrix_world.copy();inv=m.inverted()
  for v in o.data.vertices:v.co=inv@adapt(m@v.co)
 elif o.type=='FONT':
  if o.location.z>10.98:o.scale*=.67
  o.location=adapt(o.location)
for (kind,name,m),(vs,fs) in batch.items():
 mesh('Cary '+name, [adapt(v) for v in vs],fs,m)
batch.clear()
origin(X,Y)
level='Cary West'
masonry(brick)
slate=mat('Blue slate',(.056,.069,.085),.64)
buff=mat('Honed Bedford',(.581,.482,.355),.8)
bronze=mat('Weathered copper',(.104,.071,.046),.41,.51)
def solid(name,pts,delta,material):
 n=len(pts);vs=pts+[tuple(Vector(p)+Vector(delta)) for p in pts]
 fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(j,(j+1)%n,(j+1)%n+n,j+n)for j in range(n)]
 if (Vector(pts[1])-Vector(pts[0])).cross(Vector(pts[2])-Vector(pts[0])).dot(Vector(delta))<0:fs=[tuple(reversed(f)) for f in fs]
 mesh(name,vs,fs,material)
def face(x,y,a):
 def block(n,u,v,z,w,d,h,m):
  B(n,x+u*cos(a)+v*sin(a),y+u*sin(a)-v*cos(a),z,w,d,h,m,a)
 return block
sky=mat('Diffuse sky',(.48,.64,.75),.35)
bs=sky.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(.58,.74,.95,1);bs.inputs['Emission Strength'].default_value=.81
def sash(W,u,z,w=1.12,h=1.8,q=False):
 pair=w>1.8
 W('Sill',u,.032,z-.067,w+.24,.37,.134,stone)
 W('Head',u,.013,z+h+.098,w+.235,.27,.196,buff)
 if pair:W('Mullion',u,-.01,z+h/2,.28,.264,h,stone)
 for off in ([-.66,.66] if pair else [0]):
  v=u+off;d=1.04 if pair else w
  if z<10.2:
   W('Daylight pane',v,-.171,z+h/2,d,.016,h,sky)
   for k in [-1,1]:
    W('Interior casing',v+k*(d/2-.026),-.21,z+h/2,.066,.126,h+.15,wood)
    W('Interior rail',v,-.228,z+h/2+k*h/2,d+.12,.156,.084,wood)
   W('Inner sash',v,-.21,z+h/2,d,.079,.067,white)
   for k in range(6):W('Blind slat',v,-.222,z+h-.085-k*.061,d-.056,.081,.041,linen)
  W('Casement',v,-.125,z+h/2,d,.063,h,vision)
  for signum in [-1,1]:W('Sash',v+signum*(d/2-.029),-.059,z+h/2,.058,.123,h,bronze)
  for f in [.03,h/2,h-.03]:W('Rail',v,-.057,z+f,d,.127,.057,bronze)
  if h>1.1:
   for j in [-1,1]:W('Glazing bar',v+j*d/6,-.041,z+h/2,.019,.09,h,bronze)
   for j in [.25,.75]:W('Glazing bar',v,-.036,z+j*h,d,.09,.021,bronze)
 if q:
  for k in [-1,1]:
   for j in range(6):
    b=.183+.091*(j%2)
    W('Quoin',u+k*(w/2+b/2),.029,z+(j+.5)*h/6,b,.158,h/6-.009,stone if j%2 else buff)
def portal(W,u,w=2.59):
 for j in range(8):
  W('Approach',u,2.25-.3*j,.08625*(j+1),w+.64,.302,.1725*(j+1),stone)
 for s in [-1,1]:
  W('Stair cheek',s*(w/2+.39),1.22,.72,.18,2.44,1.44,buff)
  W('Cheek cap',s*(w/2+.39),1.22,1.48,.24,2.45,.08,stone)
  W('Panel',u+s*.374,-.061,2.51,.743,.106,2.26,dark)
  W('Glazed door',u+s*.374,.012,2.764,.56,.057,1.39,vision)
  W('Grip',u+s*.083,.075,2.31,.034,.066,.47,gold)
  W('Jamb',u+s*(w/2+.13),.036,2.42,.27,.45,2.18,stone)
  W('Splay',u+s*(w/2+.75)/2,-.142,2.48,w/2-.75,.28,2.2,buff)
  for j in range(7):W('Dressed jamb',u+s*(w/2+.14),.22,1.53+.3*j,.28+.095*(j%2),.129,.283,buff)
 W('Transom',u,-.08,3.78,w,.119,.58,vision)
 for j in range(25):
  m=(j-12)/12;W('Tudor archivolt',u+m*w/2,.124,4.107-.62*abs(m)**1.67,w/23,.303,.264,stone if j%2 else buff)
 W('Keystone',u,.23,4.126,.25,.22,.36,stone)
def wall_run(W,width,cols,quoins,door=None):
 # Break the actual wall into jambs, aprons and heads around the sash openings.
 W('Foundation',0,-.089,.685,width,.23,1.37,buff)
 for u,w in cols:
  if u!=door and abs(u)<38:
   W('Basement surround',u,.048,.77,w+.14,.079,.81,stone)
   W('Basement light',u,.104,.77,w,.047,.68,vision)
   for k in range(5):W('Bar',u+w*(k-2)*.21,.13,.77,.027,.037,.68,frame)
 for j in range(3):
  z=1.38+j*3.12;start=-width/2
  def infill(l,r,lo,hi):
   if r>l:W('Brick pier',(l+r)/2,-.085,(lo+hi)/2,r-l,.17,hi-lo,brick)
  for u,w in cols:
   entry=j==0 and u==door
   if entry:w=2.59
   l=u-w/2;r=u+w/2
   infill(start,l,z,z+3.12)
   if entry:
    portal(W,u,w);infill(l,r,z+2.68,z+3.12)
   else:
    infill(l,r,z,z+.7);infill(l,r,z+2.5,z+3.12)
    sash(W,u,z+.7,w,1.8,quoins or w>2)
   start=r
  infill(start,width/2,z,z+3.12)
 W('Crown',0,.05,10.62,width,.35,.182,buff)
def gable(x,y,a,w,h,span):
 c=cos(a);s=sin(a)
 def p(u,v,z):return (x+c*u+s*v,y+s*u-c*v,z)
 solid('Gable', [p(-w/2,0,10.74),p(w/2,0,10.74),p(0,0,h)],(-.17*s,.17*c,0),brick)
 for k in [-1,1]:
  solid('Slate', [p(0,.21,h),p(k*(w/2+.24),.21,10.57),p(k*(w/2+.24),-span,10.57),p(0,-span,h)],(0,0,-.125),slate)
  rod('Raking verge',p(0,.228,h),p(k*(w/2+.24),.228,10.57),.112,stone,N=8)
  for j in range(1,18):
   t=j/18;z=h+(10.57-h)*t+.013
   rod('Slate course',p(k*t*(w/2+.24),.18,z),p(k*t*(w/2+.24),-span,z),.013,roof,N=6)
 W=face(x+s*.17,y-c*.17,a)
 for u in ([-1,0,1] if h>15 else [0]):
  sash(W,u,11.61,.68,1.35 if h<15 or u else 2.15,True)
for s in [-1,1]:
 a=s*pi/2
 W=face(s*6.817,0,a)
 wall_run(W,14.274,[(-4.115,2.36),(0,2.36),(4.115,2.36)],True,0 if s<0 else None)
 W('Frieze',0,.116,7.37,12.8,.183,.48,buff)
 for k in range(13):
  W('Carved reserve',k-6,.214,7.37,.91,.052,.38,stone)
  W('Reveal',k-6,.248,7.37,.79,.025,.26,buff)
 gable(s*6.817,0,a,14.274,15.95,6.83)
 for t in [-1,1]:
  for lo,hi,x,vs in [(7.137,14.808,6.398,[8.179,10.973,13.767]),(14.808,20.854,6.715,[17.831]),(20.854,28.524,6.398,[21.895,24.689,27.483]),(28.524,37.313,6.817,[30.48,32.919,35.358]),(37.313,42.215,6.398,[38.75,40.78])]:
   m=(lo+hi)/2;U0=s*t
   W=face(s*x,t*m,a)
   wall_run(W,hi-lo,sorted([(U0*(v-m),2.36 if len(vs)==1 else 1.12) for v in vs]),x>6.8,U0*(8.179-m) if s>0 and lo==7.137 else None)
   if x>6.4:
    for v in (lo,hi):B('Return',s*6.54,t*v,5.37,.57,.156,10.74,brick)
   if x>6.8:gable(s*x,t*m,a,hi-lo,14.6,6.85)
  for v in [7.137,14.808,20.854,28.524,37.313]:
   disk('Downpipe',6.92*s,t*v,5.37,.071,10.74,bronze,N=10)
  for v in [10.973,17.831,24.689]:
   y=t*v;x=s*5.68
   B('Dormer cheek',s*4.83,y,12.12,1.76,1.65,1.36,slate)
   sash(face(x+s*.177,y,a),0,11.65,1.05,1,False)
   for k in range(4):
    c=[(s*5.94,y-.96,12.76),(s*5.94,y+.96,12.76),(s*3.6,y+.96,12.76),(s*3.6,y-.96,12.76)]
    solid('Hipped cap',[c[k],c[(k+1)%4],(s*4.86,y,13.35)],(0,0,-.09),slate)
 W=face(0,s*42.215,pi if s>0 else 0)
 wall_run(W,12.796,[(-3.65,1.12),(0,2.36),(3.65,1.12)],True,0 if s>0 else None)
 gable(0,s*42.215,pi if s>0 else 0,12.796,15.95,42.23)
 for y in [s*6.05,s*41.65]:
  B('Stack',0,y,16.04,2.31,1.16,3.54,brick)
  for z in [17.33,17.57,17.83]:B('Cap',0,y,z,2.51,1.36,.117,stone)
  for x in [-.72,0,.72]:
   disk('Flue',x,y,18.22,.276,.71,coral,N=10)
   disk('Rim',x,y,18.54,.314,.124,brick,N=10)
   disk('Throat',x,y,18.61,.209,.026,frame,N=10)
# Reading alcoves and entry desk.
for j in range(3):
 f=1.38+j*3.12
 for y in [-3.41,.23,3.45]:
  B('Coffer',0,y,f+2.81,12.38,.19,.24,dark)
  B('Recess',0,y,f+2.68,12.31,.089,.032,gold)
 for x in [2.85,4.31]:
  rod('Drop',(x,2.24,f+2.19),(x,2.24,f+3.01),.017,gold)
  disk('Reading pendant',x,2.24,f+2.15,.23,.22,light)
for x in [-4,4]:
 for y in [-3.63,3.63]:
  if x>0:urn(x,y,1.38,.39)
view((-22,-13,4.15),(-6.4,0,5.72),30)
view((18,-13,5.2),(6,0,7.1),22)
view((16,58,7),(0,36,7.24),31)
view((3.27,-35.99,2.98),(4,-32.4,2.32),18)
view((.2,-3.45,2.99),(3.9,3,2.9))
view((-1.47,20.7,5.94),(-4.45,24,5.53),17)
view((0,9.87,9.14),(0,25,9.1),20)
view((3.32,-35.94,6.11),(4.1,-32.29,5.51),17)
