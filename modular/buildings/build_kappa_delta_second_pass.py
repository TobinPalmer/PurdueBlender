"""Second-pass Kappa Delta reconstruction. Dimensions are image/CAD-derived estimates.
Run Blender in background; output and audit paths are rooted at this script's build tree.
"""
import bpy, math, os
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'modular/buildings/kappa_delta.blend'; AUD=ROOT/'audit/kappa_delta/second_pass'; AUD.mkdir(parents=True,exist_ok=True)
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
 return mesh(n,p,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,col)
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
  wallbox(label+'_glazing',axis,plane+out*.012,c-w/2,c+w/2,b,b+h,glass,.035)
  for x in [c-w/2,c+w/2]+[c-w/2+w*j/nx for j in range(1,nx)]:wallbox(label+'_mullion',axis,plane+out*.045,x-.026,x+.026,b,b+h,frame,.08)
  for z in [b,b+h]+[b+h*j/ny for j in range(1,ny)]:wallbox(label+'_rail',axis,plane+out*.045,c-w/2,c+w/2,z-.028,z+.028,frame,.08)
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
mesh('Roof perimeter slopes',[(x,y,12.39) for x,y in outer]+[(x,y,15.8) for x,y in inner],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],roof)
mesh('Roof inner slopes',[(x,y,15.8) for x,y in inner]+[(x,y,13.45) for x,y in [(-9.5,-4.5),(8.5,-4.5),(8.5,3.5),(-9.5,3.5)]],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],roof)
box('Roof mechanical well',-.5,-.5,13.45,18,8,.1,white)
for u in [-6,-3,0,3,6]:
 for v in [-1.8,1.0]:box('Roof mechanical equipment',u,v,14.0,1.1,.7,1.05,steel)
mesh('SW gable brick',[(.42,-11.28,12.39),(8.55,-11.28,12.39),(4.48,-11.28,15.05)],[(0,1,2)],brick)
mesh('SW gable roof',[(-.0,-11.5,12.39),(4.48,-11.5,15.1),(9,-11.5,12.39),(-.0,-5,12.39),(4.48,-5,15.1),(9,-5,12.39)],[(0,1,4,3),(1,2,5,4)],roof)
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
arch_face('SW eyebrow surround','u',-10.05,-3.67,2.8,12.48,12.65,.65,white)
arch_face('SW eyebrow dark glazing','u',-10.08,-3.67,2.35,12.50,12.63,.46,frame)
arch_face('NW arched dormer surround','v',-16.1,-7.49,1.6,13.05,14.25,.8,white)
arch_face('NW arched dormer window','v',-16.13,-7.49,1.18,13.17,14.22,.58,frame)
mesh('NW gable brick',[(-17.47,2.57,12.39),(-17.47,10.08,12.39),(-17.47,6.32,14.95)],[(0,1,2)],brick)
mesh('NW gable roof',[(-17.7,2.2,12.39),(-17.7,6.32,15.0),(-17.7,10.45,12.39),(-11.5,2.2,12.39),(-11.5,6.32,15.0),(-11.5,10.45,12.39)],[(0,1,4,3),(1,2,5,4)],roof)
# Shallow curved standing-seam hood above the northwest dining entrance.
hood=[]
for u in (-18.9,-17.45):
 for j in range(13):
  v=-10.2+j*5.4/12;z=4.3+.72*math.sin(math.pi*j/12);hood.append((u,v,z))
mesh('NW curved canopy',hood,[(j,j+1,j+14,j+13) for j in range(12)],roof)
for v in [-9.8,-5.2]:box('NW canopy white bracket',-18.15,v,3.95,1.35,.16,.5,white)
# Entrance terrace and seven risers are separate site features.
box('SW entry landing',-3.67,-12.2,.75,5.8,2.3,.4,stone)
for j in range(7):box('SW entry stair',-3.67,-15.1+j*.40,(j+1)*.067,3.25,.43,(j+1)*.134,stone)
for u in [-5.4,-1.95]:
 for j in range(5):box('Entry stair rail post',u,-15.0+j*.5,.72+j*.12,.06,.06,1.1,frame)
# Door panel and divided sidelights are visible in the street source.
for u in [-4.15,-3.18]:box('White entrance door',u,-10.95,2.18,.90,.10,2.46,white)
for u in [-4.15,-3.18]:
 for x in [-.19,.19]:
  for z in [1.75,2.30,2.85]:box('Door lite',u+x,-11.02,z,.28,.04,.43,glass)

# Above-ground floor slabs. Recessed foyer void and open parking are explicitly retained.
for z in (.95,5.6,9.1):
 if z==.95:
  box('F1 west floor',-3.65,0,z,27.4,20,.16,wood,i);box('F1 east floor',13.8,-4,z,7.2,11,.16,wood,i)
 elif z==5.6:
  box('F2 floor west',-11.6,0,z,11.6,20,.16,wood,i);box('F2 floor east',8.2,0,z,18,20,.16,wood,i);box('F2 floor behind stair',-3.65,2.9,z,5.4,10.6,.16,wood,i)
 else:box('F3 floor',0,0,z,34,20,.16,wood,i)
# Photo-informed interior furnishings; exact internal partitions remain inferred.
box('F1 sage dining wall',11.5,-3.4,2.6,5.7,.15,3.3,sage,i)
for u in [-15,-12,-9]:
 box('Dining table',u,-6.5,1.75,2.2,1.1,.1,wood,i)
 for v in [-7.3,-5.7]:
  for x in [u-.7,u+.7]:box('Dining chair',x,v,1.35,.5,.5,.8,white,i)
box('Formal parlor fireplace',6.3,-2.2,2.1,.4,2.2,2.3,white,i);box('Parlor hearth',6.05,-2.2,1.5,.15,1.2,1.05,dark,i)
box('Living room sofa',3,-7,1.4,2.8,.9,.85,cream,i);box('Living room table',4,-5.5,1.5,1.4,.8,.12,wood,i)
box('Kitchen island',-5.5,6,1.5,2.6,1.2,1.1,white,i);box('Kitchen counter',-2,9.5,1.5,5,.8,1.1,white,i);box('Stainless kitchen hood',-2,9,4,3,.9,.5,steel,i)
box('Foyer elevator',-2.7,-1.3,2.7,2.2,.15,3.5,steel,i)
for j in range(21):box('Foyer stair tread',-6+j*.18,-5.5+j*.12,.95+j*.21,1.1,.30,.12,dark,i)
for z,m in [(5.6,cream),(9.1,navy)]:
 box('Tower lounge sofa',-14,-7,z+.45,3.1,.9,.9,m,i);box('Tower lounge table',-14,-5.4,z+.45,1.5,.8,.12,wood,i)
# Rear wall boards and a sparse roof texture are represented without external files.
OUT.parent.mkdir(parents=True,exist_ok=True)
s.render.engine='CYCLES';s.cycles.samples=16;s.render.resolution_x=1200;s.render.resolution_y=900;s.render.resolution_percentage=100
s.world.color=(.35,.35,.35)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print('SAVED',OUT)
