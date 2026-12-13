import bpy,math,hashlib
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
s=bpy.context.scene
D=Path(__file__).parent
asset=next(c for c in bpy.data.collections if c.name.startswith("Asset_"))
a=i=asset
level=0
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

def orient(deg):
 global U,V
 t=math.radians(deg);U=(cos(t),sin(t));V=(-sin(t),cos(t))
def finish():
 for (l,n,m),(vs,fs) in batch.items():
  o=mesh(f'L{l} {n} {m.name}',vs,fs,m,i)
  if n in ['Chairs','Upholstery','Tabletop','Duvet','Pillow','Cocktail table','Headboard','Vanity','Throw','Shade','Armrests']:
   mod=o.modifiers.new('Edge radius','BEVEL');mod.width=.026;mod.segments=3
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'candidate.blend'),compress=True)
def label(text,x,y,z,size,m,angle=0):
 data=bpy.data.curves.new(text,'FONT');data.body=text;data.align_x='CENTER';data.align_y='CENTER';data.size=size;data.extrude=.014;data.bevel_depth=.004
 o=bpy.data.objects.new(text,data);a.objects.link(o);o.data.materials.append(m);o.location=xyz(x,y,z);o.rotation_euler=(pi/2,0,math.atan2(U[1],U[0])+angle)
def gallery(x,y,w=1.4):
 for d,z,h,width,ma in [(0,1.62,1.18,w,dark),(-.034,1.62,1.11,w-.07,linen),(-.052,1.62,.92,w-.24,blue),(-.07,1.45,.46,w-.24,moss),(-.083,1.35,.26,w-.24,gold)]:
  B('Framed landscape',x,y+d,F+z,width,.034,h,ma)
 rod('Sun',(x+w*.18,y-.09,F+1.88),(x+w*.18,y-.12,F+1.88),.12,linen,i,32)
def library(x,y,w=2.4):
 B('Bookcase',x,y,F+1.14,w,.31,2.28,dark)
 for j in range(6):
  B('Shelf',x,y-.21,F+.12+j*.405,w,.34,.04,wood)
  for k in range(int((w-.16)/.078)):
   if (k+3*j)%17>13:continue
   h=.23+((k*7+j)%8)*.016
   B('Books',x-w/2+.12+k*.078,y-.245,F+.14+j*.405+h/2,.074,.18,h,[navy,linen,moss,blue,rug][(k*3+j)%5])
def kitchen(x,y,count=6):
 for j in range(count):
  u=x+j*.78
  for z,h,d in [(.44,.88,.64),(1.96,.77,.38)]:
   B('Cabinet',u,y-d/2,F+z,.78,d,h,wood)
   for k in [-1,1]:
    B('Shaker door',u+.193*k,y-d,F+z,.376,.045,h-.04,cream)
    B('Pull',u+.053*k,y-d-.048,F+z,.024,.045,.18,gold)
  B('Counter',u,y-.345,F+.91,.78,.7,.065,stone)
  if j==1:
   B('Sink',u,y-.36,F+.95,.58,.41,.035,steel)
   B('Tap',u,y-.12,F+1.08,.04,.04,.29,steel)
   B('Spout',u,y-.2,F+1.22,.04,.21,.04,steel)
  if j==count-2:
   B('Hob',u,y-.35,F+.955,.72,.56,.035,frame)
   for dx in [-.17,.17]:
    for dy in [-.21,-.49]:disk('Burner',u+dx,y+dy,F+.98,.108,.024,steel)
def stair(x,y,rise,run=.29):
 for j in range(20):
  xx=x+(-.64 if j<10 else .64);yy=y+run*(j+.5 if j<10 else 19.5-j);z=F+(j+1)*rise/20
  B('Treads',xx,yy,z-rise/40,1.25,run,rise/20,wood)
  B('Balusters',xx+(-.55 if j<10 else .55),yy,z+.46,.04,.04,.92,frame)
  if j%10==0:
   r=xx+(-.55 if j<10 else .55)
   rod('Rail',(r,yy,z+.92),(r,yy+(9 if j==0 else -9)*run,z+.92+rise*.45),.045,dark,i)
 B('Landing',x,y+10*run+.6,F+rise*.5-.09,2.54,1.2,.18,wood)
