"""Second-pass Kappa Delta reconstruction. Dimensions are image/CAD-derived estimates.
Run Blender in background; output and audit paths are rooted at this script's build tree.
"""
import bpy, math, os
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]; OUT=ROOT/'modular/buildings/kappa_delta.blend'; AUD=ROOT/'audit/kappa_delta/second_pass'; AUD.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
 bpy.data.collections.remove(c)
s=bpy.context.scene;s.name='Building_kappa_delta';s.unit_settings.system='METRIC'
a=bpy.data.collections.new('Asset_kappa_delta');s.collection.children.link(a)
i=bpy.data.collections.new('Schematic_Interior_kappa_delta');a.children.link(i)
rig=bpy.data.collections.new('Preview_Only_Render_Rig');s.collection.children.link(rig)
def mat(n,c,rough=.7,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
brick=mat('Solis blend masonry estimate',(.49,.45,.42));stone=mat('Limestone trim',(.70,.67,.62));white=mat('Painted warm white',(.77,.76,.73));frame=mat('Bronze frames',(.035,.033,.032),.35,.35); glass=mat('Window glass',(.14,.20,.23),.25,.25);roof=mat('Charcoal shingle',(.075,.078,.08),.86); wood=mat('Oak',(.32,.20,.12));sage=mat('Private dining sage',(.32,.34,.20)); dark=mat('Walnut',(.09,.05,.03));steel=mat('Stainless',(.45,.46,.46),.35,.6);cream=mat('Interior walls',(.70,.68,.65));navy=mat('Lounge navy',(.05,.06,.09))
U=(.63379473,-.77350129);V=(.77350129,.63379473)
def xyz(u,v,z):return (u*U[0]+v*V[0],u*U[1]+v*V[1],z)
def mesh(n,verts,faces,m,col=a):
 me=bpy.data.meshes.new(n);me.from_pydata([xyz(*v) for v in verts],[],faces);me.update();ob=bpy.data.objects.new(n,me);col.objects.link(ob);ob.data.materials.append(m);return ob
def box(n,u,v,z,du,dv,dz,m,col=a):
 p=[(u+x*du/2,v+y*dv/2,z+t*dz/2) for t in (-1,1) for y in (-1,1) for x in (-1,1)]
 return mesh(n,p,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m,col)
def wallbox(n,axis,plane,start,end,z0,z1,m,depth=.18,col=a):
 if end<=start or z1<=z0:return
 if axis=='u':return box(n,(start+end)/2,plane,(z0+z1)/2,end-start,depth,z1-z0,m,col)
 return box(n,plane,(start+end)/2,(z0+z1)/2,depth,end-start,z1-z0,m,col)
def facade(label,axis,plane,start,end,z0,z1,openings,material=brick,out=-1):
 # Openings on each facade are cut into the actual masonry, not decals.
 cuts=sorted(set([start,end]+[max(start,min(end,x)) for c,w,b,h,kind,nx,ny in openings for x in (c-w/2,c+w/2)]))
 for j,(x0,x1) in enumerate(zip(cuts,cuts[1:])):
  mid=(x0+x1)/2; holes=sorted((b,b+h) for c,w,b,h,k,nx,ny in openings if c-w/2<mid<c+w/2)
  cur=z0
  for lo,hi in holes:
   wallbox(label+'_wall',axis,plane,x0,x1,cur,min(lo,z1),material);cur=max(cur,hi)
  wallbox(label+'_wall',axis,plane,x0,x1,cur,z1,material)
 for c,w,b,h,k,nx,ny in openings:
  # segmental arch uses crown infill approximated by short strips
  if k=='arch':
   rise=min(.40,w*.20); spring=b+h-rise
   for j in range(16):
    x0=c-w/2+j*w/16;x1=x0+w/16;t=(x0+x1)/2-c;top=spring+rise*math.sqrt(max(0,1-(2*t/w)**2));wallbox(label+'_arch_infill',axis,plane,x0,x1,top,b+h,material)
   for j in range(20):
    def arc(t):return (c+w*.5*math.cos(t),spring+rise*math.sin(t))
    l,r=arc(math.pi*j/20),arc(math.pi*(j+1)/20)
    def archpt(p,d):return (p[0],plane+out*.105,p[1]+d) if axis=='u' else (plane+out*.105,p[0],p[1]+d)
    mesh(label+' arch trim',[archpt(l,0),archpt(r,0),archpt(r,.12),archpt(l,.12)],[(0,1,2,3)],stone)
  wallbox(label+'_glazing',axis,plane,c-w/2,c+w/2,b,b+h,glass,.035)
  for x in [c-w/2,c+w/2]+[c-w/2+w*j/nx for j in range(1,nx)]:wallbox(label+'_mullion',axis,plane+out*.04,x-.023,x+.023,b,b+h,frame,.08)
  for z in ([b] if k=="arch" else [b,b+h])+[b+h*j/ny for j in range(1,ny)]:wallbox(label+'_rail',axis,plane+out*.04,c-w/2,c+w/2,z-.028,z+.028,frame,.08)
  wallbox(label+'_sill',axis,plane+out*.08,c-w/2-.08,c+w/2+.08,b-.08,b,stone,.16)
def windows(centers,w,b,h,nx=2,ny=2,kind='rect'):return [(c,w,b,h,kind,nx,ny) for c in centers]
def upper(centers,w=1.12,tall=False,nx=2):return windows(centers,w,5.87,2.63 if tall else 1.88,nx,3 if tall else 2)+windows(centers,w,9.4,2.6 if tall else 1.85,nx,3 if tall else 2)
facade('SW tower','u',-11.26,-17.46,-7.76,.0,13.24,windows([-14.85,-10.35],2.25,1.13,3.37,3,3,'arch')+upper([-15.35,-12.61,-9.87],1.48,True))
facade('SW entry','u',-10.25,-7.76,.42,0,12.39,windows([-3.67],4.24,.95,3.08,4,3)+windows([-3.67],4.24,5.30,3.2,6,3)+windows([-5.25,-2.10],1.08,9.55,1.85))
facade('SW gable','u',-11.27,.42,8.55,0,12.39,windows([5.05],3.9,1.7,2.35,4,2)+upper([2.65,6.32],1.95,False,4))
facade('SW east wing','u',-10.27,8.55,17.45,5.51,12.39,upper([10.2,12.95,15.75]))
facade('SW east ground','u',-10.27,8.55,14.51,0,5.51,windows([10.2,12.95],1.95,1.6,2.9,3,2,'arch'))
facade('NW tower','v',-17.46,-11.26,-3.73,0,13.24,windows([-7.5],3.9,.95,3.08,4,3)+upper([-9.63,-7.49,-5.35],1.38,True),out=-1)
facade('NW connector','v',-16.23,-3.73,2.57,0,12.39,windows([-2.2,1.05],2.15,1.13,3.37,3,3,'arch')+upper([-2.2,1.05]),out=-1)
facade('NW pergola','v',-17.45,2.57,10.08,0,12.39,windows([4.45],1.85,.95,3.08,2,3)+windows([7.85],.85,2.10,1.15,1,2)+upper([4.6,8.05],1.9,False,4),out=-1)
for x in (-7.76,.42,8.55):wallbox('SW recess return','v',x,-11.27,-10.25,0,12.39,brick)
for y in (-3.73,2.57):wallbox('NW recess return','u',y,-17.46,-16.23,0,12.39,brick)
facade('NE east brick','u',11.17,9.94,17.46,0,12.39,windows([12.2,15.2],1.12,1.7,2.1)+upper([12.2,15.2]),out=1)
facade('NE east siding','u',9.45,1.89,9.94,0,12.39,windows([4.5,6.3,8.2],1.0,2.0,1.5)+upper([4.2,7.6],1.9,False,4),white,out=1)
facade('NE kitchen','u',11.08,-8.6,1.89,0,5.51,windows([-6.3,.4],1.05,2.2,1.3),brick,out=1)
facade('NE upper gable','u',10.38,-8.6,1.89,5.51,12.39,upper([-5.8,-1.6],1.9,False,4),white,out=1)
facade('NE slot','u',9.47,-10.63,-8.6,0,12.39,upper([-9.62]),white,out=1)
facade('NE west brick','u',10.08,-17.45,-10.63,0,12.39,windows([-11.8],1.5,.95,2.3),brick,out=1)
for x,y0,y1 in [(9.94,9.45,11.17),(1.89,9.45,11.08),(-8.6,9.47,11.08),(-10.63,9.47,10.08)]:wallbox('NE recessed return','v',x,y0,y1,0,12.39,brick)
facade('SE upper','v',17.45,-10.27,11.17,5.51,12.39,upper([-8.5,-5.0,-1.5,2,5.5,9]),brick,out=1)
facade('SE mid','v',17.45,-4.34,1.6,0,5.51,windows([-1.5],2.9,.95,3,3,2),brick,out=1)
for y in [-10.27,1.6,4.87,7.61,10.81]:box('SE open bay pier',17.2,y,2.76,.5,.5,5.51,brick)
wallbox('Garage inside wall','v',10.42,1.6,10.81,.95,5.51,brick)
for label,axis,p,start,end in [('SWtower','u',-11.26,-17.46,-7.76),('SWgable','u',-11.27,.42,8.55),('SWwing','u',-10.27,8.55,17.45),('NWtower','v',-17.46,-11.26,-3.73),('NWmid','v',-16.23,-3.73,2.57),('NWleft','v',-17.45,2.57,10.08),('SE','v',17.45,-10.27,11.17)]:wallbox('Limestone belt '+label,axis,p,start,end,5.51,5.69,stone,.28)
# Classical entrance surround and hood.
for x in [-6.15,-1.19]:box('Portal white pilaster',x,-10.86,4.95,.72,.35,8.0,white)
box('Portal white frieze',-3.67,-10.86,4.67,4.25,.35,1.20,white)
box('Portal cornice',-3.67,-10.86,8.86,5.8,.75,.20,white)
box('Portal dark metal hood',-3.67,-10.81,9.18,5.9,1.2,.45,roof)
# Balcony guards only on tower floor 3.
for axis,p,cs,w in [('u',-11.43,[-15.35,-12.61,-9.87],1.72),('v',-17.63,[-9.63,-7.49,-5.35],1.62)]:
 for c in cs:
  for z in (9.45,10.27):wallbox('Juliet guard rail',axis,p,c-w/2,c+w/2,z,z+.045,frame,.07)
  for k in range(9):
   x=c-w/2+w*k/8;wallbox('Juliet baluster',axis,p,x-.018,x+.018,9.45,10.31,frame,.05)
# Pergola.
for v in (2.85,5.1,7.35,9.7):box('Pergola column',-20.2,v,2.48,.38,.38,3.05,white)
box('Pergola beam',-20.2,6.3,4.08,.35,7.3,.25,white)
for v in [2.7+j*.4 for j in range(19)]:box('Pergola rafter',-18.8,v,4.28,3.15,.12,.18,white)
# Approximate continuous hip roof and photographic gable on SW wing.
outer=[(-17.9,-11.7),(17.9,-11.7),(17.9,11.6),(-17.9,11.6)];inner=[(-11.5,-6.5),(10.5,-6.5),(10.5,5.5),(-11.5,5.5)]
# Step both eaves around the taller northwest tower, join at the well ridge.
for n,verts in enumerate([
 [(-17.93,-11.74,13.46),(-7.68,-11.74,13.46),(-7.68,-6.5,15.8),(-11.5,-6.5,15.8)],
 [(-7.68,-11.7,12.39),(17.9,-11.7,12.39),(10.5,-6.5,15.8),(-7.68,-6.5,15.8)],
 [(-17.93,-11.74,13.46),(-11.5,-6.5,15.8),(-11.5,-3.68,15.8),(-17.93,-3.68,13.46)],
 [(-17.9,-3.68,12.39),(-11.5,-3.68,15.8),(-11.5,5.5,15.8),(-17.9,11.6,12.39)],
 [(-7.68,-11.74,13.46),(-7.68,-11.7,12.39),(-7.68,-6.5,15.8)],
 [(-17.93,-3.68,13.46),(-17.9,-3.68,12.39),(-11.5,-3.68,15.8)],
 [(17.9,-11.7,12.39),(17.9,11.6,12.39),(10.5,5.5,15.8),(10.5,-6.5,15.8)],
 [(17.9,11.6,12.39),(-17.9,11.6,12.39),(-11.5,5.5,15.8),(10.5,5.5,15.8)]]):
 mesh('Stepped hip',verts,[tuple(range(len(verts)))],roof)
mesh('Roof inner slopes',[(x,y,15.8) for x,y in inner]+[(x,y,13.45) for x,y in [(-9.5,-4.5),(8.5,-4.5),(8.5,3.5),(-9.5,3.5)]],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],roof)
box('Roof mechanical well',-.5,-.5,13.45,18,8,.1,white)
for u in [-6,-3,0,3,6]:
 for v in [-1.8,1.0]:box('Roof mechanical equipment',u,v,14.0,1.1,.7,1.05,steel)
mesh('SW gable brick',[(.42,-11.28,12.39),(8.55,-11.28,12.39),(4.48,-11.28,15.05)],[(0,1,2)],brick)
mesh('SW gable roof',[(-.0,-11.75,12.39),(4.48,-11.75,15.1),(9,-11.75,12.39),(-.0,-5,12.39),(4.48,-5,15.1),(9,-5,12.39)],[(0,1,4,3),(1,2,5,4)],roof)
box('Chimney',6.35,-7.2,14.6,1.05,.85,3,brick);box('Chimney cap',6.35,-7.2,16.12,1.2,1,.12,stone)
# The reference photos show individual dormers, a projecting NW canopy,
# roofline gables, and the raised entrance terrace. Curves are simplified.
def arch_face(n,axis,plane,center,width,bottom,spring,rise,material):
 pts=[(center-width/2,bottom),(center+width/2,bottom),(center+width/2,spring)]
 for j in range(1,17):
  t=math.pi*j/16;pts.append((center+width*.5*math.cos(t),spring+rise*math.sin(t)))
 verts=[(x,plane,z) if axis=='u' else (plane,x,z) for x,z in pts]
 return mesh(n,verts,[tuple(range(len(verts)))],material)
arch_face('SW tower arched dormer surround','u',-10.0,-12.61,1.6,13.05,14.25,.8,white)
arch_face('SW tower arched dormer window','u',-10.03,-12.61,1.18,13.17,14.22,.58,frame)
arch_face('SW eyebrow surround','u',-11.46,-3.67,2.8,12.48,12.65,.65,white)
arch_face('SW eyebrow dark glazing','u',-11.49,-3.67,2.35,12.50,12.63,.46,frame)
arch_face('NW arched dormer surround','v',-16.1,-7.49,1.6,13.05,14.25,.8,white)
arch_face('NW arched dormer window','v',-16.13,-7.49,1.18,13.17,14.22,.58,frame)
mesh('NW gable brick',[(-17.47,2.57,12.39),(-17.47,10.08,12.39),(-17.47,6.32,14.95)],[(0,1,2)],brick)
mesh('NW gable roof',[(-17.7,2.2,12.39),(-17.7,6.32,15.0),(-17.7,10.45,12.39),(-11.5,2.2,12.39),(-11.5,6.32,15.0),(-11.5,10.45,12.39)],[(0,1,4,3),(1,2,5,4)],roof)
# R02. All coordinates below are local to the same CAD axes as r01.
from math import sin,cos,pi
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
texture(brick,.24,.083,(.62,.51,.43),(.43,.36,.32),(.81,.75,.68),.005)
texture(roof,.36,.16,(.09,.09,.10),(.17,.16,.15),(.052,.047,.043),.004)
texture(wood,1.82,.15,(.38,.225,.14),(.24,.135,.078),(.112,.07,.047),.002)
# Daylight through thin glazing. Frames are modeled on both faces.
t=glass.node_tree;mix=t.nodes.new('ShaderNodeMixShader');trans=t.nodes.new('ShaderNodeBsdfTransparent')
mix.inputs[0].default_value=.78
t.links.new(t.nodes.get('Principled BSDF').outputs[0],mix.inputs[1]);t.links.new(trans.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],t.nodes.get('Material Output').inputs[0])
for ob in list(a.objects):
 if '_mullion' in ob.name or '_rail' in ob.name:
  dup=ob.copy();a.objects.link(dup)
  du,dv={'SW':(0,.093),'NW':(.093,0),'NE':(0,-.093),'SE':(-.093,0)}[ob.name[:2]]
  dup.location=xyz(du,dv,0)
def rod(n,p,q,r,m,col=a,N=10):
 v=Vector(q)-Vector(p);b=v.orthogonal().normalized()*r;c=v.normalized().cross(b)
 pts=[Vector(o)+b*cos(j*2*pi/N)+c*sin(j*2*pi/N) for o in (p,q) for j in range(N)]
 return mesh(n,pts,[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]+[tuple(reversed(range(N))),tuple(range(N,2*N))],m,col)
def disk(n,x,y,z,r,h,m,col=i,N=24):return rod(n,(x,y,z-h/2),(x,y,z+h/2),r,m,col,N)
def sign(body,x,y,z,size):
 f=bpy.data.curves.new('Lettering','FONT');f.body=body;f.align_x='CENTER';f.align_y='CENTER';f.size=size;f.extrude=.018;f.space_character=1.13
 o=bpy.data.objects.new('Entry inscription',f);a.objects.link(o);o.location=xyz(x,y,z);o.rotation_euler=(pi/2,0,math.atan2(U[1],U[0]));f.materials.append(frame)
sign('KAPPA DELTA',-3.67,-11.055,4.64,.45)
for x in [-6.15,-1.19]:
 for z in (1.18,3.98,5.28,6.86,8.61):box('Quoin course',x,-11.05,z,.74,.06,.055,stone)
 for z in (1.1,8.71):box('Capital',x,-10.85,z,.94,.57,.21,stone)
 # close the deep portal returns
 box('Portal return',x,-10.55,4.92,.68,.61,7.94,white)
for x in [-4.16,-3.18]:
 box('Enamel door surround',x,-10.41,2.17,.96,.11,2.42,white)
 for dx in (-.205,.205):
  for j in range(4):box('Entrance lite',x+dx,-10.48,1.49+.51*j,.355,.04,.455,frame)
 box('Pull',x+(.35 if x<-3.67 else -.35),-10.55,2.05,.035,.08,.42,gold)
for x in [-5.15,-2.19]:
 for z in [1.32,3.42]:box('Transom bar',x,-10.38,z,.94,.12,.08,white)
for x,y in [(-6.16,-11.32),(-1.2,-11.32),(-12.6,-11.58),(1.42,-11.57),(-17.76,-10.3),(-17.76,-4.62)]:
 box('Sconce bracket',x,y,2.87,.11,.59 if x>-17 else .13,.08,frame)
 if x<-17:box('Side mounting arm',x,y,2.87,.59,.09,.08,frame)
 box('Lantern',x,y,2.62,.24,.24,.43,light)
 for z in (2.38,2.86):box('Lantern cap',x,y,z,.33,.33,.07,frame)
 for dx in [-.119,.119]:
  for dy in [-.119,.119]:box('Cage',x+dx,y+dy,2.62,.023,.023,.46,frame)
# Stone steps, ramp returning to grade along the sidewalk and flanking walls.
box('Terrace',-3.67,-11.97,.49,5.78,3.43,.98,brick)
box('Terrace coping',-3.67,-11.97,.96,5.86,3.45,.1,stone)
for j in range(7):
 h=(j+1)*.144
 box('Entry step',-3.67,-15.96+.35*j,h/2,3.3,.35,h,stone)
for x in (-5.43,-1.91):
 for j in range(8):
  y=-16.13+j*.35;h=.45+.142*j
  box('Cheek wall',x,y,h/2,.28,.35,h,brick);box('Cap',x,y,h,.34,.36,.065,stone)
  if j%2==0:box('Rail post',x,y,h+.26,.052,.052,.54,frame)
 rod('Descending rail',(x,-16.22,.95),(x,-13.65,1.99),.04,frame)
def slope(n,x1,x2,y1,y2,z1,z2,m):
 mesh(n,[(x,y,z) for x,z in [(x1,z1),(x2,z2)] for y in (y1,y2)]+[(x,y,0) for x in (x1,x2) for y in (y1,y2)],[(0,2,3,1),(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3)],m)
slope('Access ramp',-.78,12.35,-13.52,-11.77,1.01,.03,stone)
for y in [-13.55,-11.73]:
 slope('Ramp retaining wall',-.78,12.35,y-.10,y+.1,1.23,.25,brick)
 rod('Ramp guard',(-.78,y,1.98),(12.35,y,1),.038,frame)
 for j in range(12):box('Ramp post',-.78+j*1.19,y,1.57-j*.089,.05,.05,.82,frame)
box('Fowler terrace',-18.58,4.86,.43,3.68,10.7,.86,brick)
box('Fowler terrace cap',-18.58,4.86,.92,3.8,10.8,.12,stone)
box('Fowler entry apron',-18.87,-7.5,.47,2.85,5.55,.94,stone)
for j in range(6):box('Fowler steps',-20.45-.32*j,-7.5,(6-j)*.078,.32,4.7,(6-j)*.156,stone)
for y in (2.85,5.1,7.35,9.7):
 for z in (1.14,3.88):box('Column trim',-20.2,y,z,.54,.54,.24,white)
for j in range(15):box('Pergola fascia dentil',-20.44,2.83+j*.49,3.97,.19,.16,.16,white)
for y in (-9.44,-8.47,-7.5,-6.53,-5.56):
 box('Fowler door jamb',-17.55,y,2.49,.13,.096,3.08,frame)
for z in (1.08,3.39,4.01):box('Fowler transom',-17.56,-7.5,z,.12,3.94,.109,frame)
for y in (-7.61,-7.39):box('Fowler pull',-17.66,y,2.07,.075,.04,.45,gold)
for y in (-9.83,-5.17):
 rod('Canopy brace',(-17.6,y,3.07),(-18.78,y,4.08),.09,white)
 box('Corbel',-17.61,y,3.6,.25,.24,1.08,white)
box('Canopy soffit',-18.2,-7.5,4.12,1.7,5.55,.17,white)
for j in range(16):
 y=-10.23+j*.364
 for k in range(6):
  def pt(l):return (-19.09+.24*l,y,4.21+.86*(l/6)**1.8)
  if j<15:mesh('Standing seam pan',[pt(k),pt(k+1),tuple(Vector(pt(k+1))+Vector((0,.364,0))),tuple(Vector(pt(k))+Vector((0,.364,0)))],[(0,1,2,3)],roof)
  rod('Seam',pt(k),pt(k+1),.018,frame)
for x in [-17.59,-17.64]:rod('Gable medallion',(x,6.32,12.95),(x-.05,6.32,12.95),.43 if x>-17.61 else .32,stone if x>-17.61 else white,a,32)
box('Rosette base',-17.52,6.32,12.95,.13,.99,.99,brick)
# Roof returns, ridge trim, lapped service elevation, and arched dormer barrels.
for x,y,w in [(-3.35,10.4,10.5),(13.7,11.2,7.6)]:
 peak=14.97
 mesh('Rear gable',[(x-w/2,y,12.38),(x+w/2,y,12.38),(x,y,peak)],[(0,2,1)],white if x<0 else brick)
 for side in (-1,1):
  mesh('Gable return',[(x,y+.32,peak),(x+side*(w/2+.25),y+.32,12.35),(x+side*(w/2+.25),5,12.35),(x,5,peak)],[(0,1,2,3)],roof)
  rod('Bargeboard',(x,y+.33,peak),(x+side*(w/2+.25),y+.33,12.35),.1,white)
for x,y,w,z in [(-3.35,10.38,10.5,5.56),(5.91,9.45,8.04,0)]:
 for j in range(int((12.35-z)/.22)):
  h=z+j*.22
  if j==0:panels=[o for o in a.objects if o.name.startswith(('NE east siding_wall' if x>0 else 'NE upper gable_wall'))]
  for ob in panels:
   pts=[v.co for v in ob.data.vertices]
   if min(p.z for p in pts)<h<max(p.z for p in pts):
    us=[p.x*U[0]+p.y*U[1] for p in pts]
    box('Clapboard lip',(min(us)+max(us))/2,y+.101,h,max(us)-min(us),.035,.023,white)
for x in (-7,-4,-1,2,5,8):
 box('HVAC curb',x,0,13.61,1.3,.54,.23,steel)
for axis,x,y,w,z,h in [('u',-12.61,-10,1.6,14.25,.8),('v',-16.1,-7.49,1.6,14.25,.8),('u',-3.67,-11.46,2.8,12.65,.65)]:
 def dome(t,d):
  u=w*.5*cos(t);return (x+u if axis=='u' else x+d,y+d if axis=='u' else y+u,z+h*sin(t))
 for j in range(20):
  t=j*pi/20;r=t+pi/20
  mesh('Barrel cap',[dome(t,0),dome(r,0),dome(r,3.4),dome(t,3.4)],[(0,1,2,3)],roof)
  rod('Dormer rim',dome(t,-.06),dome(r,-.06),.063,stone)
 for t in (0,pi):
  p,q=dome(t,0),dome(t,3.4)
  mesh('Dormer cheek',[p,q,(*q[:2],12.39),(*p[:2],12.39)],[(0,1,2,3)],white)
for p,q in [((-.0,-11.75,12.39),(4.48,-11.75,15.1)),((9,-11.75,12.39),(4.48,-11.75,15.1)),((-17.7,2.2,12.39),(-17.7,6.32,15)),((-17.7,10.45,12.39),(-17.7,6.32,15))]:rod('Rake trim',p,q,.112,white)
for axis,p,l,r in [('u',-11.26,-17.5,-7.76),('v',-17.46,-11.26,-3.73)]:
 wallbox('Tower cornice',axis,p,l,r,13.16,13.38,stone,.83)
 wallbox('Tower soffit',axis,p,l,r,13.38,13.46,roof,.94)
for x in [-16.5,-13,-9.4,9.9]:
 box('Leader',x,10.22 if x<-10 else 9.61,6.15,.11,.11,12.3,frame)
for y in [3.2,6.25,9.25]:
 box('Parking stop',11.33,y,.1,.21,1.74,.2,stone)
 box('Parking strip',13.99,y-1.47,.015,6.95,.076,.015,white)
box('Garage pavement',13.95,6.35,.005,7.1,9.5,.01,steel)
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
 pad(0,0,.18,2.78,.94,.35,m)
 for j in (-1,0,1):
  pad(j*.8,-.082,.418,.785,.77,.18,m);pad(j*.8,.333,.668,.786,.235,.69,m)
 for j in (-1,1):
  pad(j*1.29,0,.458,.2,.97,.51,m);pad(j*.96,.07,.688,.4,.2,.39,moss if m!=navy else gold)
def lounge(x,y,m):
 B('Area rug',x,y,F+.018,4.8,3.75,.033,rug)
 for dx in (-2.25,2.25):B('Rug binding',x+dx,y,F+.037,.052,3.49,.008,linen)
 for dy in (-1.74,1.74):B('Rug binding',x,y+dy,F+.037,4.54,.052,.008,linen)
 sofa(x,y+1.53,m);sofa(x-2,y,m,pi/2)
 B('Cocktail table',x,y,F+.47,1.62,.84,.068,stone)
 for dx in (-.72,.72):
  for dy in (-.34,.34):B('Brass legs',x+dx,y+dy,F+.23,.04,.04,.46,gold)
 for j in range(3):B('Books',x+.24,y,F+.53+j*.047,.32,.235,.043,[navy,linen,moss][j],j*.12)
 chair(x+1.78,y-.63,-pi/2,moss);pendant(x,y,1.04,.48)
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
for level,F,H in [(1,1.01,4.36),(2,5.61,3.27),(3,9.11,3.12)]:
 # Clip each slab to the articulated perimeter and reserve stair openings.
 xs=[-17.46,-16.23,-15.94,-12.8,-10.63,-8.6,-7.76,-7.2,-.65,.42,1.89,8.55,9.94,10.42,14.51,17.45]
 ys=[-1.43,2.71,-11.27,-10.25,-9.6,-4.34,-3.73,-3.25,1.6,2.57,9.45,9.47,10.08,10.38,11.08,11.17]
 ys.sort()
 for l,r in zip(xs,xs[1:]):
  for b,t in zip(ys,ys[1:]):
   x=(l+r)/2;y=(b+t)/2
   if y< -10.25 and (-7.76<x<.42 or x>8.55) or x<-16.23 and -3.73<y<2.57:continue
   if y>(10.08 if x<-10.63 else 9.47 if x<-8.6 else (11.08 if level==1 else 10.38) if x<1.89 else 9.45 if x<9.94 else 11.17):continue
   void=-7.2<x<-.65 and -9.6<y<-3.25
   garage=x>10.42 and y>1.6 or x>14.51 and y<-4.34
   if level==1 and garage:continue
   secondary=-15.94<x<-12.8 and -1.43<y<2.71
   if not(level==2 and void or level==3 and secondary):rect('Floor',l,r,b,t,F-.086,.172,tile if level==1 and (-7.76<x<.42 or y>2.57) else wood)
   if not(level==1 and void or level==2 and secondary):rect('Ceiling',l,r,b,t,F+H+.025,.05,white)
 if level==1:
  wall('y',-7.76,-10.25,2.57,[(-7.81,2.37),(.24,1.86)])
  wall('y',.42,-10.25,-1.9,[(-7.64,2.39)])
  wall('y',8.55,-10.25,-1.9,[(-6.14,1.78)],sage)
  wall('x',-1.9,-7.76,8.55,[(-5.55,1.51),(2.14,1.45)])
  wall('x',-4.34,8.55,17.45,[(10.19,1.22)],sage)
  wall('y',14.51,-10.27,-4.34,[],sage)
  wall('y',8.55,-4.34,1.6,[(.08,1.3)])
  wall('x',1.6,8.55,17.45)
  wall('x',2.57,-16.23,10.42,[(-12,1.85),(-5.64,1.7),(3.2,1.24),(7.75,1.23)])
  wall('y',-10.63,2.57,10.08,[(5,1.23)])
  wall('y',1.89,2.57,9.45,[(4,1.28)])
  wall('y',6.12,2.57,9.45)
  for x in (-14.3,-10.09):
   for y in (-8.62,-5.18,-1.68):
    dining(x,y);pendant(x,y,1.27)
  for x in (-14.21,-10.17):
   B('Tray ceiling',x,-4.33,F+H-.112,.24,13.66,.22,white)
  for y in (-10.43,-6.92,-3.46,.22):
   B('Tray ceiling',-12.53,y,F+H-.112,9.39,.25,.22)
  for x in (-15.95,-12.37,-8.83):
   for y in (-9.79,-6.29,-2.76,.51):disk('Downlight',x,y,F+H-.025,.096,.045,light)
  lounge(4.3,-6.64,linen)
  B('Chimney breast',4.9,-2.24,F+2.17,2.36,.51,4.34,white)
  B('Firebox',4.9,-2.51,F+.67,1.66,.065,1.33,frame)
  B('Mantel',4.9,-2.63,F+1.46,2.52,.49,.16,stone)
  for w,h,y,m in [(1.31,1.59,-2.527,gold),(1.19,1.47,-2.55,moss),(.85,.91,-2.58,linen)]:B('Framed botanical',4.9,y,F+2.68,w,.038,h,m)
  for x in (1.07,7.89):B('Crown',x,-6.57,F+H-.105,.27,8.9,.21)
  for y in (-10.61,-2.57):B('Crown',4.48,y,F+H-.105,6.81,.27,.21)
  B('Sage room carpet',11.64,-7.49,F+.017,4.43,3.93,.03,rug)
  dining(11.58,-7.56);pendant(11.58,-7.56,1.24)
  for x in (8.66,14.4):
   for j in range(6):B('Wainscot',x,-9.69+j*.89,F+.58,.062,.84,1.15)
   B('Chair rail',x,-7.32,F+1.19,.12,5.83,.083)
  B('Sage accent',11.52,-4.44,F+2.88,5.69,.041,2.91,sage)
  B('Monitor',12.41,-4.48,F+2.09,1.64,.05,.96,frame)
  for x,y in [(-5.36,9.75),(-5.36,6.44),(-13.6,6.22)]:
   for j in range(6):
    u=x-2.25+j*.9
    B('Casework',u,y,F+.46,.889,1.08,.92)
    B('Hardware',u,y-.551,F+.77,.32,.046,.048,steel)
    B('Inlay',u,y-.55,F+.455,.78,.018,.48,tile)
   B('Counter',x,y,F+.96,5.53,1.17,.08,steel)
   for j in range(5):B('Food pans',x-1.92+.96*j,y,F+1.015,.77,.79,.06,frame)
   B('Extraction hood',x,y,F+2.65,5.36,1.31,.49,steel)
   B('Exhaust riser',x,y,F+3.61,1.02,.96,1.54,steel)
  bath(3.99,8.89);bath(8.24,8.89)
  sofa(13.02,.77,blue);table(13,-1.19);chair(12.92,-1.96,pi)
  wall('y',14.88,-4.34,1.6,[(-2.85,1.12)])
  B('Director bed',16.18,-.18,F+.28,1.68,2.28,.56,linen)
  B('Pillows',16.18,.62,F+.66,1.31,.51,.21,blue)
  for x in (-3.43,-2.5):B('Elevator doors',x,-1.993,F+1.24,.911,.056,2.48,steel)
  for x in (-3.96,-1.97):B('Elevator jambs',x,-2.02,F+1.27,.11,.13,2.54,frame)
  B('Lift surround',-2.96,-2.02,F+2.57,2.12,.14,.14,frame)
  disk('Foyer pedestal',-3.21,-7.75,F+.44,.22,.88,stone)
  for z,r in [(.086,.49),(.91,.83)]:disk('Foyer marble',-3.21,-7.75,F+z,r,.11,stone)
  disk('Foyer urn',-3.21,-7.75,F+1.17,.21,.43,white)
  # Lower run curves around a quarter landing into the straight upper flight.
  def stairpath(j):
   if j<=8:return (-6.38,-8.72+.279*j,0)
   if j<=14:
    t=(j-8)*pi/12
    return (-5.15-1.23*cos(t),-6.488+1.23*sin(t),-t)
   return (-5.15+.30*(j-14),-5.258,-pi/2)
  for j in range(29):
   x,y,ang=stairpath(j);x2,y2,ang2=stairpath(j+1)
   z=F+(j+1)*4.6/29
   def edge(u,v,t,side):return (u+.76*side*cos(t),v+.76*side*sin(t))
   corners=[edge(x,y,ang,-1),edge(x,y,ang,1),edge(x2,y2,ang2,1),edge(x2,y2,ang2,-1)]
   for h,top,m in [(.31,z-.043,white),(.044,z,dark)]:
    mesh('Stair joinery',[(u,v,d) for d in (top-h,top) for u,v in corners],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,i)
   for side in (-1,1):
    p=edge(x,y,ang,side);q=edge(x2,y2,ang2,side)
    rod('Oak rail',(*p,z+.914),(*q,z+1.073),.049,dark,i)
    for f in (0,.5):
     xx,yy=[a1*(1-f)+b1*f for a1,b1 in zip(p,q)]
     B('Balusters',xx,yy,z+.455+.079*f,.032,.032,.92+.159*f,frame)
  for j in range(9):
   t=j*2*pi/9
   tip=(-3.21+.26*cos(t),-7.75+.26*sin(t),F+1.62+.11*cos(3*t))
   rod('Floral stems',(-3.21,-7.75,F+1.27),tip,.017,moss,i)
   disk('Hydrangea',*tip,.099,.14,linen if j%2 else moss)
  for j in range(10):
   t=j*pi/5;x=-3.6+.84*cos(t);y=-7.3+.84*sin(t)
   rod('Chandelier arms',(-3.6,-7.3,5.75),(x,y,5.75),.026,gold,i)
   disk('Candle',x,y,5.96,.063,.4,light)
  disk('Suspension',-3.6,-7.3,7.32,.037,3.14,gold)
 else:
  wall('x',4.64,-17.45,17.45,[(x,1.04) for x in (-14.8,-9.75,-5,.0,5,10,15)])
  for x in [-12.5,-7.5,-2.5,2.5,7.5,12.5]:
   wall('y',x,4.64,10.38 if -8.6<x<1.89 else 11.17 if x>9.94 else 10.08 if x<-10.63 else 9.45)
  for x in [-14.81,-10,-5,0,5,10,14.91]:suite(x,8.03,1)
  wall('x',-3.25,-16.23,-7.2,[(-10.23,1.96)])
  wall('y',-7.28,-10.25,-3.25)
  if level==2:B('Gallery skirt',-7.258,-6.425,F-.21,.126,6.35,.42,white)
  wall('x',-3.25,.42,17.45,[(2.34,1.14),(6.32,1.14),(10.55,1.14),(15.28,1.14)])
  for x in [.42,4.5,8.55,13]:wall('y',x,-11.26 if x==4.5 else -10.25,-3.25)
  for x in [2.46,6.52,10.76,15.24]:
   suite(x,-8.15,-1)
  for x in (-3.43,-2.5):B('Lift doors',x,-1.513,F+1.19,.907,.042,2.38,steel)
  for x in (-3.94,-1.99):B('Lift jamb',x,-1.56,F+1.22,.087,.098,2.44,frame)
  B('Lift header',-2.965,-1.56,F+2.45,2.02,.098,.093,frame)
  lounge(-12.63,-7.39,linen if level==2 else navy)
  for j in range(3):
   B('Gallery art',-15.59+j*1.49,-3.344,F+1.78,1.15,.043,1.37,gold)
   B('Gallery print',-15.59+j*1.49,-3.38,F+1.78,1.04,.04,1.26,[moss,blue,navy][j])
  wall('x',-1.43,-12.34,11.94,[(-8.34,1.13),(-5.63,1.14),(3.19,1.13),(11.08,1.1)])
  wall('x',2.71,-12.34,11.94,[(3.77,1.16)])
  for x in (-12.34,-7.51,-2.39,6.37,11.94):wall('y',x,-1.43,2.71)
  for x in (-9.92,-4.93,9.21):bath(x,2.25)
  for artx in (-.35,1.22,5.13):
   B('Study frame',artx,2.606,F+1.78,1.09,.047,1.19,dark)
   B('Study print',artx,2.57,F+1.78,.96,.03,1.06,blue)
   B('Study mat',artx,2.548,F+1.78,.76,.017,.72,linen)
  for x in (.14,4.07):
   table(x,.61,2,1.12,white)
   for sign in (-1,1):
    for dx in (-.56,.56):chair(x+dx,.61+sign*.84,0 if sign==1 else pi,moss)
   pendant(x,.61,.19,.37)
  # Upper switchback links both residential corridors.
  for x in (-15.94,-12.8):wall('y',x,-1.43,2.71)
  wall('x',2.71,-15.94,-12.8)
  if level==2:
   B('Landing',-14.37,2.064,F+1.658,3.12,1.29,.184,wood)
   for run in range(2):
    xx=-15.09+1.44*run
    for j in range(10):
     y=-1.287+.285*j if not run else 1.277-.285*j
     z=F+.175*(j+1+10*run)
     B('West stair',xx,y,z-.115,1.43,.285,.23,white)
     B('Nosings',xx,y,z-.018,1.435,.29,.038,dark)
     B('Guard',xx+(.665 if not run else -.665),y,z+.45,.04,.042,.91,frame)
    for dx in (-.665,.665):
     rod('Stair rail',(xx+dx,-1.43,F+(4.4 if run else 1)),(xx+dx,1.42,F+2.7),.04,dark,i)
  else:
   B('Return guard',-15.12,-1.43,F+.54,1.59,.09,1.08,white)
  for x in (14.62,):
   table(x,.47,2.28,1.14,white)
   for j in (-.79,0,.79):chair(x+j,1.31,0,moss)
  if level==2:
   for x1,y1,x2,y2 in [(-7.2,-3.25,-.65,-3.25),(-7.2,-9.6,-.65,-9.6),(-.65,-9.6,-.65,-6.02),(-.65,-4.49,-.65,-3.25)]:
    rod('Gallery rail',(x1,y1,F+1.06),(x2,y2,F+1.06),.051,dark,i)
    n=math.ceil(math.hypot(x2-x1,y2-y1)/.14)
    for j in range(n+1):B('Gallery spindles',x1+(x2-x1)*j/n,y1+(y2-y1)*j/n,F+.53,.033,.033,1.06,frame)
  else:
   wall('x',-3.25,-7.28,.42,[(-3.71,1.22)])
   suite(-3.58,-8,-1)
for (storey,name,finish),(vs,fs) in batch.items():
 ob=mesh('F%d %s'%(storey,name),vs,fs,finish,i)
 if name in ('Upholstery','Pillow','Duvet','Throw','Tabletop','Chairs','Bed frame','Linen shade','Headboard','Wardrobe','Nightstand','Casework','Vanity'):
  mod=ob.modifiers.new('Soft edges','BEVEL');mod.width=.038 if name in ('Upholstery','Pillow','Duvet') else .011;mod.segments=3
# Keep window returns intact while giving internal wall faces a plaster finish.
for ob in a.objects:
 if ob.type!='MESH' or not ob.data.materials or ob.data.materials[0]!=brick:continue
 inward={'SW':V,'NW':U,'NE':tuple(-v for v in V),'SE':tuple(-v for v in U)}.get(ob.name[:2])
 if inward and ('_wall' in ob.name or '_arch_infill' in ob.name):
  ob.data.materials.append(cream)
  for face in ob.data.polygons:
   if face.normal.dot(Vector((*inward,0)))>.98:face.material_index=1
s.render.engine='CYCLES';s.cycles.samples=16
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
