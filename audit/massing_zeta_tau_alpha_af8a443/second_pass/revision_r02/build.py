'''ZTA r02. Run on a copy of the r01 file with factory startup. Output is beside this script.'''
import bpy,math,hashlib
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
s=bpy.context.scene
D=Path(__file__).parent
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='4ad130645c8f8fe0e3478bf827836fa92a761db5ec102cdff15fc25d0dbf9134'
asset=bpy.data.collections['Asset_massing_zeta_tau_alpha_af8a443']
a=bpy.data.collections['ZTA_Exterior']
i=bpy.data.collections['ZTA_Schematic_Interior']
site=bpy.data.collections['ZTA_Entry_and_Landscape']
shell=bpy.data.objects['ZTA_Continuous_Red_Brick_Exterior_Shell']
ring=[tuple((shell.matrix_world@v.co)[:2]) for v in list(shell.data.vertices)[:14]]
assert len(set(ring))==14 and abs(ring[0][0]+12.663)<.01
for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
s.camera=None
U=(1,0);V=(0,1)
def mat(n,c,rough=.7,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
brick=mat('Waldron brick',(.42,.14,.06));stone=mat('Limestone trim',(.70,.67,.62));white=mat('Painted warm white',(.77,.76,.73));frame=mat('Bronze frames',(.035,.033,.032),.35,.35); glass=mat('Window glass',(.07,.083,.08),.25,.25);roof=mat('Charcoal shingle',(.075,.078,.08),.86); wood=mat('Oak',(.32,.20,.12));sage=mat('Private dining sage',(.32,.34,.20)); dark=mat('Walnut',(.09,.05,.03));steel=mat('Stainless',(.45,.46,.46),.35,.6);cream=mat('Interior walls',(.70,.68,.65));navy=mat('Lounge navy',(.05,.06,.09))
def xyz(u,v,z):return (u*U[0]+v*V[0],u*U[1]+v*V[1],z)
def mesh(n,verts,faces,m,col=a):
 me=bpy.data.meshes.new(n);me.from_pydata([xyz(*v) for v in verts],[],faces);me.update();ob=bpy.data.objects.new(n,me);col.objects.link(ob);ob.data.materials.append(m);return ob
def box(n,u,v,z,du,dv,dz,m,col=a):
 p=[(u+x*du/2,v+y*dv/2,z+t*dz/2) for t in (-1,1) for y in (-1,1) for x in (-1,1)]
 return mesh(n,p,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m,col)
gold=mat('Brushed brass',(.63,.37,.12),.32,.65)
linen=mat('Ivory linen',(.86,.80,.69))
moss=mat('Velvet fern',(.16,.30,.17))
rug=mat('Woven taupe',(.48,.40,.33))
blue=mat('Slate upholstery',(.18,.24,.30))
tile=mat('Porcelain',(.74,.72,.66))
light=mat('Opal glass',(.99,.90,.66))
bs=light.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(1,.78,.50,1)
bs.inputs['Emission Strength'].default_value=4
def texture(m,w,h,c1,c2,mortar,depth):
 t=m.node_tree;new=t.nodes.new;link=t.links.new
 geo=new('ShaderNodeNewGeometry')
 def vec(op,*args):
  v=new('ShaderNodeVectorMath');v.operation=op
  for j,arg in enumerate(args):
   if isinstance(arg,tuple):v.inputs[j].default_value=arg
   else:link(arg,v.inputs[j])
  return v.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
 def calc(op,*args):
  v=new('ShaderNodeMath');v.operation=op
  for j,arg in enumerate(args):
   if isinstance(arg,(int,float)):v.inputs[j].default_value=arg
   else:link(arg,v.inputs[j])
  return v.outputs[0]
 x,y,z=[vec('DOT_PRODUCT',geo.outputs['Position'],axis) for axis in [(*U,0),(*V,0),(0,0,1)]]
 if m==brick:
  x=calc('ADD',x,y);y=z
 comb=new('ShaderNodeCombineXYZ');link(x,comb.inputs[0]);link(y,comb.inputs[1])
 b=new('ShaderNodeTexBrick');link(comb.outputs[0],b.inputs[0])
 for key,val in [('Scale',1),('Brick Width',w),('Row Height',h),('Mortar Size',depth),('Mortar Smooth',.12),('Color1',(*c1,1)),('Color2',(*c2,1)),('Mortar',(*mortar,1))]:b.inputs[key].default_value=val
 b.offset=.5;b.offset_frequency=2
 p=t.nodes.get('Principled BSDF');link(b.outputs[0],p.inputs['Base Color'])
 bump=new('ShaderNodeBump');bump.invert=True;bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.006
 link(b.outputs[1],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
texture(brick,.24,.083,(.47,.185,.077),(.23,.071,.032),(.62,.49,.34),.006)
texture(roof,.36,.16,(.046,.058,.071),(.088,.10,.12),(.052,.047,.043),.004)
texture(wood,1.82,.15,(.38,.225,.14),(.24,.135,.078),(.112,.07,.047),.002)
# Daylight through thin glazing. Frames are modeled on both faces.
t=glass.node_tree;mix=t.nodes.new('ShaderNodeMixShader');trans=t.nodes.new('ShaderNodeBsdfTransparent')
mix.inputs[0].default_value=.78
t.links.new(t.nodes.get('Principled BSDF').outputs[0],mix.inputs[1]);t.links.new(trans.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],t.nodes.get('Material Output').inputs[0])
def rod(n,p,q,r,m,col=a,N=10):
 v=Vector(q)-Vector(p);b=v.orthogonal().normalized()*r;c=v.normalized().cross(b)
 pts=[Vector(o)+b*cos(j*2*pi/N)+c*sin(j*2*pi/N) for o in (p,q) for j in range(N)]
 return mesh(n,pts,[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]+[tuple(reversed(range(N))),tuple(range(N,2*N))],m,col)
def disk(n,x,y,z,r,h,m,col=i,N=24):return rod(n,(x,y,z-h/2),(x,y,z+h/2),r,m,col,N)
# Build room elements in batches by floor, function and material.
from collections import defaultdict
batch=defaultdict(lambda:[[],[]])
def B(n,x,y,z,w,d,h,m=white,ang=0):
 vs,fs=batch[(level,n,m)];k=len(vs)
 for dz in (-h/2,h/2):
  for dy in (-d/2,d/2):
   for dx in (-w/2,w/2):vs.append((x+dx*cos(ang)-dy*sin(ang),y+dx*sin(ang)+dy*cos(ang),z+dz))
 fs.extend(tuple(k+j for j in f) for f in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
def rect(n,x1,x2,y1,y2,z,h,m):B(n,(x1+x2)/2,(y1+y2)/2,z,(x2-x1),(y2-y1),h,m)
def wall(axis,p,l,r,doors=(),m=cream):
 def section(start,end,lo,hi,depth,finish,label):
  if end-start<.002:return
  u=(start+end)/2
  B(label,u if axis=='x' else p,p if axis=='x' else u,F+(lo+hi)/2,end-start if axis=='x' else depth,depth if axis=='x' else end-start,hi-lo,finish)
 cur=l
 for c,w in sorted(doors)+[(r,0)]:
  end=c-w/2
  section(cur,end,0,H,.14,m,'Partitions')
  for z,h,d in [(0,.17,.19),(1.05,.06,.18),(H-.16,.16,.25)]:section(cur,end,z,z+h,d,white,'Millwork')
  if w:
   section(end,c+w/2,2.46,H,.14,m,'Headers')
   section(end-.08,c+w/2+.08,2.36,2.48,.22,white,'Casings')
   for u in [end,c+w/2]:section(u-.046,u+.046,0,2.36,.22,white,'Casings')
  cur=c+w/2
def pendant(x,y,length=.8,r=.29):
 z=F+H-length
 disk('Stem',x,y,z+length/2,.017,length,gold)
 disk('Shade',x,y,z,r,.17,light)
 disk('Rim',x,y,z-.087,r+.008,.02,gold)
def chair(x,y,ang=0,m=linen):
 def part(dx,dy,z,w,d,h,finish):B('Chairs',x+dx*cos(ang)-dy*sin(ang),y+dx*sin(ang)+dy*cos(ang),F+z,w,d,h,finish,ang)
 for dx in (-.196,.196):
  for dy in (-.19,.19):part(dx,dy,.22,.044,.044,.44,dark)
 part(0,0,.475,.51,.5,.1,m);part(0,.22,.723,.48,.052,.52,wood);part(0,.183,.782,.394,.044,.31,m)
def table(x,y,w=2.25,d=1.09,m=wood):
 B('Tabletop',x,y,F+.775,w,d,.083,m)
 for dx in (-w*.4,w*.4):
  for dy in (-d*.37,d*.37):B('Table legs',x+dx,y+dy,F+.369,.076,.076,.738,dark)
def dining(x,y,m=linen):
 table(x,y)
 for sign in (-1,1):
  for j in (-.76,0,.76):chair(x+j,y+sign*.826,0 if sign==1 else pi,m)
 disk('Porcelain vase',x,y,F+.94,.095,.25,white)
 for dx in [-.11,0,.11]:rod('Stem',(x,y,F+1),(x+dx,y+.035,F+1.28),.025,moss,i)
def sofa(x,y,m,ang=0):
 def pad(dx,dy,z,w,d,h,finish):B('Upholstery',x+dx*cos(ang)-dy*sin(ang),y+dx*sin(ang)+dy*cos(ang),F+z,w,d,h,finish,ang)
 pad(0,0,.18,2.73,.93,.35,m)
 for j in (-1,0,1):
  pad(j*.8,-.082,.418,.785,.77,.18,m);pad(j*.8,.333,.668,.786,.235,.69,m)
 for j in (-1,1):
  pad(j*1.29,0,.458,.2,.97,.51,m);pad(j*.96,.07,.688,.4,.2,.39,moss if m!=navy else gold)
def lounge(x,y,m):
 B('Area rug',x,y,F+.018,4.8,3.75,.033,rug)
 for dx in (-2.25,2.25):B('Rug binding',x+dx,y,F+.037,.052,3.49,.008,linen)
 for dy in (-1.74,1.74):B('Rug binding',x,y+dy,F+.037,4.54,.052,.008,linen)
 if m==linen:sofa(x,y-1.65,m,pi)
 else:sofa(x,y+1.65,m)
 sofa(x-2.14,y,m,pi/2)
 B('Cocktail table',x,y,F+.47,1.62,.84,.068,stone)
 for dx in (-.72,.72):
  for dy in (-.34,.34):B('Brass legs',x+dx,y+dy,F+.23,.04,.04,.46,gold)
 for j in range(3):B('Books',x+.24,y,F+.53+j*.047,.32,.235,.043,[navy,linen,moss][j],j*.12)
 chair(x+1.93,y-.35,-pi/2,moss);pendant(x,y,1.04,.48)
def suite(x,y,direction):
 # Headboards against the side partition leave the windows open.
 for j in (-1,1):
  xx=x+j*1.29
  B('Bed frame',xx,y,F+.23,1.27,2.15,.46,dark)
  B('Duvet',xx,y,F+.55,1.32,2.18,.23,linen)
  B('Headboard',xx,y+direction*1.09,F+.65,1.39,.1,1.3,blue)
  for h in (.24,.49):
   B('Drawer',xx-j*.96,y+direction*.49,F+h,.49,.028,.202,stone)
   B('Knob',xx-j*.96,y+direction*.46,F+h,.066,.054,.042,gold)
  B('Pillow',xx,y+direction*.73,F+.748,.93,.48,.17,white)
  B('Throw',xx,y-direction*.69,F+.684,1.33,.65,.065,blue)
  B('Nightstand',xx-j*.96,y+direction*.78,F+.32,.53,.56,.64,white)
  disk('Bedside lamp',xx-j*.96,y+direction*.78,F+.816,.065,.35,gold)
  disk('Linen shade',xx-j*.96,y+direction*.78,F+1.06,.17,.21,light)
 table(x,y-direction*2.06,1.6,.62,white);chair(x,y-direction*1.48,0 if direction==1 else pi,blue)
 B('Wardrobe',x-1.51,y-direction*2.06,F+1.16,.77,.73,2.32,white)
 pendant(x,y,.36,.26)
def bath(x,y):
 B('Vanity',x,y,F+.44,1.49,.57,.88,moss);B('Marble counter',x,y,F+.91,1.57,.63,.07,tile)
 disk('Basin',x,y,F+.963,.236,.09,white)
 rod('Tap',(x,y+.226,F+.92),(x,y+.226,F+1.18),.027,gold,i)
 B('Mirror backing',x,y+.37,F+1.64,1.22,.06,1.27,gold)
 B('Mirror',x,y+.32,F+1.64,1.1,.05,1.15,steel)
 disk('WC',x+1.46,y-.12,F+.216,.245,.43,white)
 B('Cistern',x+1.46,y+.2,F+.51,.52,.21,.84,white)
 B('Shower tray',x-1.51,y-.29,F+.046,1.15,1.23,.093,white)
 for dx in (-2.075,-.945):
  B('Shower channel',x+dx,y-.88,F+1.1,.034,.038,2.2,steel)
 B('Shower rail',x-1.51,y-.88,F+2.2,1.17,.04,.04,steel)
 B('Riser',x-1.53,y+.263,F+1.47,.042,.043,1.55,steel)
 B('Rain head',x-1.53,y+.088,F+2.23,.22,.38,.045,steel)
 disk('Seat',x+1.46,y-.12,F+.455,.265,.052,stone)
 B('Screen',x-.945,y-.29,F+1.1,.024,1.23,2.2,glass)
 pendant(x,y-.8,.22,.23)
# Generate real openings at the measured perimeter, including the 44 cm jog across the porch.
C=-.7391
eave=7.38
teal=mat('Inky teal',(.032,.167,.174))
ochre=mat('Antique gold silk',(.65,.394,.105))
ink=mat('Blackened iron',(.025,.029,.027),.32,.55)
shutter=mat('Shutter ivory',(.78,.735,.61))
grass=mat('Boxwood',(.056,.143,.045))
level=0
for edge,(p,q) in enumerate(zip(ring,ring[1:]+ring[:1])):
 dx,dy=q[0]-p[0],q[1]-p[1];L=math.hypot(dx,dy);theta=math.atan2(dy,dx)
 def panel(n,u,z,w,h,depth,m,offset=0):
  x=p[0]+(dx*u-dy*offset)/L;y=p[1]+(dy*u+dx*offset)/L
  B(n,x,y,z,w,depth,h,m,theta)
 def masonry(l,r,b,t):
  if r-l<.001 or t-b<.001:return
  panel('Perimeter brick',(l+r)/2,(b+t)/2,r-l,t-b,.224,brick,-.112)
  panel('Plaster lining',(l+r)/2,(b+t)/2,r-l,t-b,.022,cream,-.234)
 def at(x):return (x-p[0])*L/dx
 holes=[]
 if edge in (4,6):
  centers=[-11.41,-9.15,-6.89,-4.63] if edge==4 else [C,C+2.98,5.29,7.82,10.43]
  for x in centers:
   holes.append((at(x),1.21,4.49,1.88,'sash'))
   if x==C:holes.append((at(x),1.97,.48,2.79,'door'))
   elif x==5.29:holes.append((at(6.56),3.74,1.01,1.99,'picture'))
   elif x!=7.82:holes.append((at(x),1.19,1.04,1.93,'sash'))
 elif L>3:
  count=max(1,round(L/3.27))
  for j in range(count):
   u=L*(j+.5)/count
   holes.append((u,1.20,4.49,1.77,'sash'))
   if edge in (1,10,12) and j==count//2:holes.append((u,1.21,.48,2.42,'service'))
   else:holes.append((u,1.19,1.05,1.8,'sash'))
 cuts=sorted({0,L}|{u+d*w/2 for u,w,b,h,k in holes for d in (-1,1)})
 assert min(cuts)>=0 and max(cuts)<=L
 for l,r in zip(cuts,cuts[1:]):
  z=0
  for u,w,b,h,k in sorted(holes,key=lambda h:h[2]):
   if abs((r+l)/2-u)<w/2:
    masonry(l,r,z,b);z=b+h
  masonry(l,r,z,eave)
 panel('Band',L/2,3.686,L,.272,.096,brick,.009)
 panel('Foundation',L/2,.21,L,.42,.13,stone,-.013)
 panel('Cornice',L/2,7.21,L,.23,.32,white,.04)
 panel('Shadow course',L/2,7.018,L,.07,.21,stone,.025)
 for u,w,b,h,k in holes:
  mid=b+h/2
  for d in (-1,1):
   panel('Reveal',u+d*(w/2-.036),mid,.072,h,.258,white,-.103)
   panel('Casing',u+d*(w/2+.032),mid,.101,h+.092,.09,white,.027)
  panel('Head',u,b+h,w+.18,.118,.23,white,-.023)
  panel('Sill',u,b,w+.24,.103,.35,stone,-.015)
  if k in ('door','service'):
   for d in [-1,1]:
    panel('Inner stile',u+d*(w/2-.055),b+1.12,.102,2.24,.124,white,-.232)
    panel('Inner glass',u+d*w*.216,b+1.51,w*.32,1.014,.038,frame,-.182)
    panel('Inner field',u+d*w*.216,b+.46,w*.34,.68,.024,shutter,-.19)
   panel('Inner rail',u,b+2.24,w,.125,.12,white,-.23)
   panel('Latch',u+.106,b+1.032,.068,.22,.115,gold,-.217)
   panel('Painted entrance',u,b+1.12,w-.135,2.24,.106,white,-.12)
   panel('Transom',u,b+2.235,w,.1,.215,white,-.08)
   panel('Glass over door',u,b+(h+2.24)/2,w-.15,h-2.24,.03,glass,-.105)
   for d in (-1,1):
    panel('Panel moulding',u+d*w*.216,b+.46,w*.34,.68,.036,shutter,-.056)
    panel('Inset panel',u+d*w*.216,b+.46,w*.29,.56,.042,white,-.048)
    panel('Tall lite',u+d*w*.216,b+1.51,w*.32,1.014,.04,frame,-.047)
    panel('Transom light divider',u+d*w*.164,b+(h+2.24)/2,.045,h-2.24,.064,white,-.077)
   panel('Brass latch',u+.102,b+1.031,.071,.25,.099,gold,.014)
   if k=='service':
    for j in range(3):panel('Service steps',u,.08*(3-j),1.7,.16*(3-j),.39,stone,.23+j*.39)
   continue
  panel('Window glass',u,mid,w-.112,h-.056,.019,glass,-.113)
  for j in range(1,9 if k=='picture' else 3):
   panel('Muntin',u+w*(j/(9 if k=='picture' else 3)-.5),mid,.026,h,.056,white,-.111)
  for j in (1,2,3):panel('Meeting rail',u,b+h*j/4,w,.065 if j==2 else .025,.075,white,-.11)
  if k=='picture':
   for d in [-1,1]:panel('Bay divider',u+d*w/6,mid,.105,h,.18,white,-.062)
  if edge in (4,6):
   for d in [-1,1]:
    v=u+d*(w/2+.306)
    panel('Shutter',v,mid,.422,h,.067,shutter,.054)
    for j in (-1,1):
     panel('Raised field',v,mid+j*h*.245,.323,h*.409,.035,white,.101)
    for j in (-.43,.43):panel('Hinge',v+d*.188,mid+j*h,.081,.046,.028,ink,.131)
   if b<2:
    for j in range(15):
     t=(j-7)/7
     panel('Jack arch',u+t*w*.072,b+h+.088+.104*(1-t*t),w*.071,.154,.11,stone,.032)
# Portico, steps and a walk that begins outside the wall.
box('Raised porch',C,17.352,.239,10.56,4.066,.478,stone)
box('Porch return',-4.723,15.127,.239,2.62,.429,.478,stone)
for j in range(3):box('Steps',C,19.55+j*.39,.077*(3-j),6.69+.37*j,.397,.154*(3-j),stone)
box('Approach',C,22.22,.026,3.72,3.4,.052,stone,site)
for x in [C-4.48,C-1.49,C+1.49,C+4.48]:
 for z,r,h in [(.61,.465,.26),(.805,.402,.13),(.918,.361,.096),(6.81,.374,.14),(6.954,.44,.163),(7.08,.497,.103)]:
  disk('Tuscan moulding',x,18.76,z,r,h,white,a,36)
 disk('Portico column',x,18.76,3.85,.313,5.87,white,a,40)
 box('Square capital',x,18.76,7.177,1.02,1.02,.14,white)
for z,w,d,h,m in [(7.255,10.32,4.34,.145,stone),(7.48,10.52,4.45,.39,white),(7.73,10.87,4.55,.13,stone),(7.857,11.05,4.61,.133,white)]:
 box('Entablature',C,17.15,z,w,d,h,m)
for j in range(40):box('Dentil',C-5.07+.26*j,19.39,7.65,.14,.17,.13,white)
def gable(x,y,z,w,h,back):
 mesh('Tympanum',[(x+u,v,z+t) for v in (back,y) for u,t in [(-w,0),(w,0),(0,h)]],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)],white)
 for d in (-1,1):
  mesh('Raking cap',[(x+u,v,z+t) for v in (back,y+.16) for u,t in [(d*(w+.16),.012),(0,h+.09)]],[(0,1,3,2)],roof)
  rod('Raking cornice',(x+d*w,y+.035,z),(x,y+.035,z+h),.085 if w>2 else .047,white,a,8)
gable(C,19.41,7.9,5.47,1.93,12.1)
# Raised serif forms drawn as solid strokes, with no font dependency.
def stroke(x1,z1,x2,z2,width=.103):
 dx=x2-x1;dz=z2-z1;r=width/(2*math.hypot(dx,dz))
 pts=[(C-x+dz*r*k,y,8.29+z+dx*r*k) for y in (19.416,19.493) for x,z in [(x1,z1),(x2,z2)] for k in (-1,1)]
 mesh('Cast letter',pts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],ink)
for z in (0,.78):stroke(-1.43,z,-.84,z)
stroke(-1.39,0,-.88,.78,.145)
stroke(-1.42,.78,-1.44,.62,.075);stroke(-.85,0,-.82,.16,.075)
stroke(-.34,.78,.34,.78);stroke(0,0,0,.78,.15);stroke(-.19,0,.19,0)
for d in [-1,1]:
 stroke(d*.32,.78,d*.334,.62,.073)
 stroke(1.13+d*.31,0,1.13,.81,.13 if d==1 else .083)
 stroke(1.13+d*.31-.13,0,1.13+d*.31+.13,0,.08)
stroke(.969,.30,1.29,.30,.088)
for x in (C-1.078,C+1.078):
 box('Entry casing',x,15.395,1.954,.236,.244,2.94,white)
 for z in [.64,3.26]:box('Entry block',x,15.433,z,.334,.263,.248,white)
box('Door crown',C,15.412,3.461,2.6,.31,.159,white)
box('Lantern arm',C,15.62,4.167,.05,.65,.061,ink)
disk('Porch lantern',C,15.89,3.898,.139,.398,light,a,8)
for z in [3.67,4.112]:disk('Lantern cap',C,15.89,z,.192,.064,ink,a,8)
for j in range(6):disk('Cage',C+.14*cos(j*pi/3),15.89+.14*sin(j*pi/3),3.89,.014,.42,ink,a)
for x in (C-3,C+3):
 box('Porch bench',x,16.02,.935,1.93,.56,.118,white)
 for d in (-.83,.83):box('Bench support',x+d,16.02,.697,.112,.53,.431,white)
 for j in range(11):box('Bench spindle',x-.86+.172*j,15.77,1.283,.047,.06,.59,white)
 box('Bench crest',x,15.77,1.555,1.94,.084,.112,white)
for x in (-10.81,-8.95,-7.14,5.5,7.38,9.26,11.14):
 for j in range(3):
  for k in range(3):
   u=x+(j-1)*.594
   bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(u+.135*cos(k*2.1),16.19+.174*sin(2.1*k),.438+.054*cos(x*5+j+k)))
   shrub=bpy.context.object;shrub.name='Clipped boxwood';shrub.scale=(.434,.428,.438+.054*cos(x*5+j+k));shrub.rotation_euler.z=x*j+k
   for col in list(shrub.users_collection):col.objects.unlink(shrub)
   site.objects.link(shrub);shrub.data.materials.append(grass if k!=2 else moss)

# Intersecting pitched masses follow the long west return and narrower south leg.
# A continuous ring at loft ceiling height prevents crossing valley planes.
outer=[(-13.08,-10.03),(-1.12,-10.03),(10.43,-10.03),(10.43,4.00),(13.62,4.00),(13.62,15.72),(-13.08,15.72)]
inner=[(-9.64,-6.03),(-1.12,-6.03),(7.71,-6.03),(7.71,4.82),(9.32,6.16),(9.32,12.4),(-9.64,12.4)]
def ringroof(outer,inner,z0,z1):
 n=len(outer)
 mesh('Slate pitches',[(x,y,z0) for x,y in outer]+[(x,y,z1) for x,y in inner],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],roof)
ringroof(outer,inner,7.36,9.95)
for j,(p,q) in enumerate(zip(outer,outer[1:]+outer[:1])):
 if j!=1:rod('Fascia',(*p,7.36),(*q,7.36),.106,white,a,8)
mesh('Crown hips',[(x,y,9.95) for x,y in inner]+[(-.59,-.65,11.81),(-.59,7.68,11.81)],[(0,1,7),(1,2,7),(2,3,7),(3,4,8,7),(4,5,8),(5,6,8),(6,0,7,8)],roof)
rod('Ridge',(-.59,-.65,11.81),(-.59,7.68,11.81),.08,roof)
# Wing extends into the main pitch, stopping below the attic's south wall.
mesh('Wing hip',[(-1.12,-21.71,7.36),(10.43,-21.71,7.36),(10.43,-10.03,7.36),(-1.12,-10.03,7.36),(4.655,-16.27,10.91),(4.655,-8.22,10.91),(-1.12,-6.03,9.95),(7.71,-6.03,9.95)],[(0,1,4),(1,2,5,4),(3,0,4,5),(2,7,5),(5,7,6),(6,3,5)],roof)
mesh('West shed',[(-15.09,-2.5,7.36),(-15.09,7.65,7.36),(-12.02,7.65,8.64),(-12.02,-2.5,8.64),(-12.02,-2.5,7.36),(-12.02,7.65,7.36)],[(0,3,2,1),(0,4,3),(1,2,5),(2,3,4,5)],roof)
for v,w in [((-1.12,-21.71),(10.43,-21.71)),((-1.12,-21.71),(-1.12,-10.03)),((10.43,-21.71),(10.43,-10.03)),((-15.09,-2.5),(-15.09,7.65))]:rod('Fascia',(*v,7.36),(*w,7.36),.104,white,a,8)
for x in [-9.28,-5.98,4.36,7.62,10.76]:
 y=14.37
 box('Dormer cheek',x,13.44,8.607,1.63,1.83,2.44,white)
 gable(x,y,9.77,.896,.751,12.44)
 box('Dormer inset',x,y,8.993,1.11,.1,1.404,ink)
 for dx in [-.57,0,.57]:box('Dormer sash',x+dx,y+.075,8.993,.053,.11,1.44,white)
 for j in range(5):box('Dormer rail',x,y+.077,8.295+.35*j,1.17,.073,.041,white)
box('Brick chimney',-10.62,7.03,9.71,1.06,1.03,4.89,brick)
for z in [11.98,12.22]:box('Corbel',-10.62,7.03,z,1.24,1.22,.125,stone)
for x in [-10.9,-10.34]:disk('Pot',x,7.03,12.431,.185,.319,brick,a)
# Use clipped triangles to retain the original outline around the open stair.
def clip(poly,axis,bound,sign):
 out=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  d=(p[axis]-bound)*sign;e=(q[axis]-bound)*sign
  if d>=0:out.append(p)
  if (d<0)!=(e<0):out.append(tuple(x+(y-x)*d/(d-e) for x,y in zip(p,q)))
 return out
def slab(z,m,void,label):
 vs=[];fs=[]
 for tri in tessellate_polygon([[Vector((*p,0)) for p in ring]]):
  pts=[ring[j] for j in tri]
  for tests in [[(0,-2.42,-1)],[(0,1.02,1)],[(0,-2.42,1),(0,1.02,-1),(1,.1,-1)],[(0,-2.42,1),(0,1.02,-1),(1,4.63,1)]] if void else [[]]:
   poly=pts
   for test in tests:poly=clip(poly,*test)
   if len(poly)<3:continue
   k=len(vs);vs.extend((x,y,z) for x,y in poly)
   ids=tuple(range(k,len(vs)))
   fs.append(ids if (Vector(vs[k+1])-Vector(vs[k])).cross(Vector(vs[k+2])-Vector(vs[k])).z>0 else ids[::-1])
 ob=mesh(label,vs,fs,m,i)
 ob.modifiers.new('Thickness','SOLIDIFY').thickness=.085
def art(x,y,z,w,h,m):
 for j,(f,finish) in enumerate([(1,dark),(.935,linen),(.774,m)]):
  B('Frame',x,y-.026*j,F+z,w*f,.04,h*f,finish)
 for j in range(5):B('Art relief',x+(j-2)*w*.119,y-.086,F+z-h*.075,w*.086,.017,h*(.27+.12*cos(j*1.8)),gold)
def panels(l,r,y):
 n=round((r-l)/1.16);w=(r-l)/n
 for j in range(n):
  x=l+(j+.5)*w
  B('Dado',x,y,F+.538,w-.018,.052,1.075,white)
  B('Recessed panel',x,y-.038,F+.532,w-.189,.041,.753,cream)
 B('Dado cap',(l+r)/2,y-.037,F+1.097,r-l,.094,.085,white)
def chandelier(x,y):
 disk('Chain',x,y,F+H-.394,.019,.788,gold)
 disk('Hub',x,y,F+H-.784,.109,.24,gold)
 for j in range(8):
  t=j*pi/4;xx=x+.552*cos(t);yy=y+.552*sin(t)
  rod('Arm',(x,y,F+H-.823),(xx,yy,F+H-.823),.021,gold,i)
  disk('Lamp',xx,yy,F+H-.70,.061,.24,light)
def study(x,y):
 table(x,y,2.72,1.06,wood)
 for d in (-1,1):
  for dx in [-.91,0,.91]:chair(x+dx,y+d*.858,0 if d>0 else pi,teal)
 for dx in [-.62,.62]:
  disk('Task lamp',x+dx,y,F+1.02,.022,.422,gold)
  B('Reading shade',x+dx,y,F+1.237,.47,.214,.131,teal)
  B('Notebook',x+dx,y-.31,F+.837,.362,.272,.033,linen,.12)
def books(x,y):
 B('Library back',x,y,F+1.23,2.42,.068,2.46,dark)
 for dx in [-1.19,0,1.19]:B('Library stile',x+dx,y-.187,F+1.23,.057,.37,2.46,wood)
 for j in range(7):
  B('Shelf',x,y-.18,F+.117+j*.382,2.44,.368,.052,wood)
  if j==6:break
  for k in range(22):
   h=.244+.074*sin(3*k+j)**2
   B('Book',x-1.076+.1015*k,y-.18,F+.144+j*.382+h/2,.087,.242,h,[teal,linen,blue,ochre,dark][(k*7+j)%5])
def stairs(top):
 # Start and end at the north corridor. A common landing turns the run.
 B('Landing',-.70,.931,F+1.56,3.43,1.662,.16,wood)
 for j in range(10):
  for run in (0,1):
   x=-1.55+1.7*run;y=4.486-j*.287 if not run else 1.904+j*.287
   z=F+(j+1+10*run)*.164
   B('Stair riser',x,y,z-.136,1.65,.287,.255,white)
   B('Oak tread',x,y,z-.022,1.656,.294,.044,wood)
   for dx in (-.768,.768):
    B('Turned baluster',x+dx,y,z+.45,.042,.044,.90,white)
    if j<9:rod('Handrail',(x+dx,y,z+.90),(x+dx,y+(.287 if run else -.287),z+1.064),.045,dark,i)
 for x in [-2.408,1.008]:B('String wall',x,2.36,F+H/2,.099,4.52,H,cream)
 B('Stair rear',-.70,.10,F+H/2,3.46,.14,H,cream)
# Common rooms are interpretations of the r01 tour notes. Locations are illustrative.
for level,F,H in [(1,.48,3.11),(2,3.76,3.11),(3,7.04,2.54)]:
 if level<3:
  slab(F,wood,level>1,'Floor '+str(level));slab(F+H+.086,white,True,'Ceiling '+str(level))
  stairs(F+3.28)
  wall('x',7.38,-12.7,13.19,[(-7.7,1.63),(-.69,2.42),(6.27,1.68)] if level==1 else [(x,1.12) for x in [-10,-4.89,.28,5.56,10.66]])
  wall('y',-3.52,-9.68,4.63,[(2.54,1.64),(-5.08,1.45)])
  wall('y',2.24,-9.68,4.63,[(2.45,1.55),(-5,1.4)])
  wall('x',-9.69,-.73,10,[(.78,1.23)])
  wall('y',2.23,-21.26,-9.69,[(-12.86,1.36),(-18.35,1.23)])
  wall('x',-15.58,2.23,9.97)
  if level==1:
   wall('y',-3.52,7.38,14.91,[(10.68,2.22)])
   wall('y',2.24,7.38,15.26,[(10.68,2.22)])
   for x in [-2.69,1.31]:
    B('Foyer console',x,14.04,F+.801,1.08,.47,.082,wood)
    for dx in [-.44,.44]:
     for dy in [-.166,.166]:B('Foyer legs',x+dx,14.04+dy,F+.38,.053,.053,.76,dark)
    disk('Entry urn',x,14.04,F+1.025,.125,.383,teal)
    for j in range(9):
     tip=(x+.188*cos(j*2.4),14.04+.161*sin(j*2.4),F+1.49+.161*cos(j))
     rod('Foliage',(x,14.04,F+1.16),tip,.021,moss,i)
     disk('Florals',*tip,.088,.11,linen if j%2 else ochre)
   B('Entry runner',-.69,10.85,F+.016,2.31,7.09,.032,teal)
   for x in [-1.735,.355]:B('Border',x,10.85,F+.034,.052,7.01,.009,ochre)
   for y in (9.12,13.11):chandelier(-.69,y)
   for x in [-3.31,2.05]:
    for y in [8.7,12.73,14.1]:B('Foyer pilaster',x,y,F+1.55,.198,.268,3.10,white)
   # Fireplace lounge, built-in bookshelves and layered hearth.
   lounge(-8.08,11.5,linen)
   for x in [-11.16,-5.18]:
    for z in (.19,.56,.93):B('Low library',x,14.48,F+z,2.36,.41,.051,wood)
    for dx in [-1.15,0,1.15]:B('Stile',x+dx,14.48,F+.481,.056,.405,.961,wood)
    for j in range(22):
     for z in (.365,.745):B('Book',x-1.049+.1*j,14.48,F+z,.083,.218,.291,[dark,teal,linen,ochre][j%4])
   B('Chimney breast',-8.08,14.36,F+1.552,2.71,.83,3.104,white)
   B('Fireplace stone',-8.08,13.901,F+.767,2.1,.174,1.534,stone)
   B('Iron firebox',-8.08,13.797,F+.63,1.51,.077,1.071,ink)
   B('Hearth',-8.08,13.608,F+.074,2.49,.71,.148,stone)
   B('Mantel',-8.08,13.831,F+1.48,2.67,.436,.137,white)
   for j in range(4):rod('Logs',(-8.67,13.692,F+.204+j*.101),(-7.57,13.692,F+.204+j*.101),.058,wood,i)
   art(-8.08,13.887,2.24,1.39,1.16,teal)
   # Gold Room
   wall('y',12.49,7.42,15.23,[(8.57,1.1)],ochre)
   for j in range(6):
    y=9.68+.96*j
    B('Dado',12.38,y,F+.546,.069,.944,1.09,white)
    B('Field',12.335,y,F+.554,.04,.762,.85,shutter)
   B('Dado cap',12.347,12.08,F+1.115,.156,5.78,.084,white)
   for y in (10.25,12.16,14.07):
    for j,(f,m) in enumerate([(1,gold),(.91,white),(.81,teal)]):B('Art',12.38-.03*j,y,F+2.03,.04,1.34*f,1.5*f,m)
    for j in range(5):B('Relief',12.283,y+(j-2)*.174,F+1.98,.023,.098,.50+.25*cos(j*2),ochre)
   lounge(7.02,11.46,ochre)
   for x in (3.39,10.94):
    disk('Gilt pedestal',x,12.41,F+.409,.119,.819,gold)
    disk('Marble top',x,12.41,F+.84,.497,.071,stone)
    disk('Lamp foot',x,12.41,F+1.15,.109,.55,gold)
    disk('Silk shade',x,12.41,F+1.494,.246,.293,light)
   chandelier(9.83,9.32)
   # Long refectory, exposed timber beams, and kitchen pass.
   for y in [-8.56,-5.59,-2.62,.35,3.32,6.29]:
    B('Dining beam',-8.14,y,F+H-.151,9.17,.226,.30,dark)
    for x in [-12.41,-3.85]:B('Beam bracket',x,y,F+H-.395,.48,.24,.389,wood)
   for x in [-10.32,-5.89]:
    for y in [-7.07,-3.98,-.91,2.18]:
     dining(x,y,linen);pendant(x,y,.858,.343)
   wall('x',-2.74,2.24,10.03,[(3.67,1.25),(8.2,1.31)])
   for y in (-8.89,-5.62):
    for j in range(6):
     x=3.77+j*.94
     B('Kitchen cupboards',x,y,F+.456,.93,.96,.91,white)
     B('Handle',x,y+.51,F+.781,.28,.04,.043,steel)
     B('Counter',x,y,F+.951,.94,1.02,.086,steel)
     B('Pan',x,y,F+1.005,.741,.74,.032,ink)
    B('Hood',6.12,y,F+2.32,4.54,1.137,.442,steel)
    B('Flue',6.12,y,F+2.809,1.22,.816,.60,steel)
   for x in [4.43,7.98]:
    study(x,1.07);pendant(x,1.07,.59)
   for x in [4.02,6.63,9.25]:books(x,4.147)
   bath(5.95,-10.31)
   for x in (4.24,6.39,8.54):
    B('Laundry',x,-20.57,F+.571,1.21,1.13,1.142,white)
    rod('Washer door',(x,-20.01,F+.566),(x,-19.95,F+.566),.387,ink,i,32)
  else:
   for x in [-7.56,-2.37,2.75,7.94]:wall('y',x,7.38,14.91 if x<-3.43 else 15.24)
   for x in [-10.03,-4.96,.19,5.34,10.57]:suite(x,12.08,1)
   for x in [-8.16,6.08]:
    wall('x',-.96,-12.65 if x<0 else 2.24,-3.52 if x<0 else 10.04)
    suite(x,2.18,1)
    lounge(x,-5.71,teal if x<0 else linen)
   for y in [-10.33,-16.21]:bath(5.96,y)
   for y in [-13.94,-19.96]:
    B('Changing bench',6.1,y,F+.44,2.4,.52,.12,wood)
    for x in [5.11,7.09]:B('Bench leg',x,y,F+.2,.12,.42,.4,steel)
  for y in [-3.66,-7.84]:pendant(-.65,y,.219,.24)
 else:
  # Inset attic rooms under the ridge, with a guarded landing.
  for x1,x2,y1,y2 in [(-9.3,-2.42,-5.65,12.08),(1.02,7.36,-5.65,12.08),(-2.42,1.02,-5.65,.10),(-2.42,1.02,4.63,12.08)]:
   rect('Loft floor',x1,x2,y1,y2,F-.076,.152,wood)
  for y in [-5.65,12.08]:wall('x',y,-9.3,7.36)
  for x in [-9.3,7.36]:wall('y',x,-5.65,12.08)
  rect('Attic ceiling',-9.3,7.36,-5.65,12.08,F+H+.044,.088,white)
  for x in [-2.42,1.02]:wall('y',x,-5.65,4.63,[(-2.64,1.33)])
  B('Guard',-.7,.1,F+.553,3.44,.13,1.107,white)
  B('Guard',-1.537,4.63,F+.553,1.77,.13,1.107,white)
  for x in [-5.93,4.19]:
   study(x,1.65);suite(x,-3.03,-1)
  for x in [-6.34,-.82,4.54]:study(x,9.01);pendant(x,9.01,.42)

for (storey,name,finish),(vs,fs) in batch.items():
 ob=mesh(('F%d '%storey if storey else 'ZTA ')+name,vs,fs,finish,i if storey else a)
 if name in ('Upholstery','Pillow','Duvet','Throw','Tabletop','Chairs','Bed frame','Headboard','Nightstand','Vanity','Casework','Steps','Casing','Shutter'):
  mod=ob.modifiers.new('Edge highlights','BEVEL');mod.width=.038 if name in ('Upholstery','Pillow','Duvet') else .009;mod.segments=3
for ob in asset.all_objects:ob['building_id']=asset['stable_building_id']
i['representation']='Photo and prior tour-note informed illustration. All room placements and private spaces inferred.'
s.render.engine='CYCLES'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'candidate.blend'),compress=True)
