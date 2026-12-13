from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='1a975f85a27231fe4d6071f5f15cb552c3e4def0d15a69f0b3354df2120feea5'
orient(32.8)
for o in list(asset.all_objects):
 if o.type!='EMPTY':bpy.data.objects.remove(o,do_unlink=True)
panel=mat('Oxidized aluminum',(.22,.29,.27),.42,.32)
bronze=mat('Umber fascia',(.091,.065,.046))
# Outer faces use a tangent and outward normal, in local GIS axes.
def face(x,y,t,N,centers,entry=False):
 def part(n,u,d,z,w,b,h,m):
  B(n,x+u*cos(t)+d*sin(t),y+u*sin(t)-d*cos(t),z,w,b,h,m,t)
 cur=-N/2
 for u in centers+[N/2+1]:
  end=u-1
  if end>cur:part('Piers',(cur+end)/2,0,F+1.56,end-cur,.32,3.12,brick)
  if u>N/2:break
  door=entry and level==1
  sill=0 if door else .89
  if sill:part('Spandrel',u,0,F+sill/2,2,.32,sill,brick)
  part('Lintel',u,0,F+2.85,2,.32,.54,brick)
  part('Window',u,.19,F+(sill+2.58)/2,2,.047,2.58-sill,glass)
  for off in [-1,0,1]:part('Sash',u+off,.22,F+(sill+2.58)/2,.083,.14,2.58-sill,white)
  for z in [sill,1.75,2.58]:part('Sash',u,.23,F+z,2.1,.12,.075,white)
  if door:
   for k in [-1,1]:part('Brass pull',u+.16*k,.36,F+1.13,.04,.06,.5,gold)
  if level>1:
   for z,h in [(.43,.86),(2.86,.56)]:
    part('Apron',u,.33,F+z,2.24,.13,h,panel)
    for j in range(-10,11):part('Flute',u+j*.102,.41,F+z,.022,.023,h,panel)
   for k in [-1,1]:
    part('Jamb',u+k*1.107,.25,F+1.56,.13,.56,3.12,bronze)
    part('AC case',u+k*.504,.54,F+.655,.91,.41,.375,white)
    for j in range(6):part('Louver',u+k*.504,.755,F+.54+.045*j,.79,.026,.022,frame)
   if level==3:part('Cap',u,.18,F+3.12,2.43,.98,.13,bronze)
  cur=u+1
 if level==3:
  for j in range(18):
   z=F+.17+j*.16
   for l,r in zip([-N/2-.45+.015*j]+[c+1.15 for c in centers],[c-1.15 for c in centers]+[N/2+.45-.015*j]):part('Mansard',(l+r)/2,.45-.015*j,z,r-l,.20,.18,roof)
  part('Coping',0,.16,F+3.1,N+.43,.38,.21,bronze)
for level in range(1,4):
 F=.59+(level-1)*3.12;H=2.94
 for x1,x2,y1,y2 in [(-12.7,-1.3,-4.7,11.74),(1.3,12.7,-4.7,11.74),(-1.3,1.3,-4.7,1),(-1.3,1.3,5.1,11.74),(-5.16,5.16,-17.44,-4.7)]+([(-1.3,1.3,1,5.1)] if level==1 else []):
  rect('Deck',x1,x2,y1,y2,F-.09,.18,wood)
 if level==1:
  B('Plinth',0,3.52,.205,25.6,16.65,.41,stone);B('Plinth',0,-11.07,.205,10.55,12.74,.41,stone)
 face(-12.7,3.52,-pi/2,16.44,[-6,-2,2,6])
 face(12.7,3.52,pi/2,16.44,[-6,-2,2,6])
 face(0,11.74,pi,25.4,[-9.2,-3,3.3,9.55])
 for k in [-1,1]:
  face(k*8.93,-4.7,0,7.54,[0])
  face(k*5.16,-11.07,k*pi/2,12.74,[-4,0,4])
 face(0,-17.44,0,10.32,[-3,0,3],True)
 if level<3:stair(0,1,3.12)
 for k in [-1,1]:wall('y',k*1.36,1,5.18)
 wall('x',5.18,-1.36,1.36)
 if level==1:
  lounge(-7,6,navy);lounge(7,6,linen)
  for x in [-8,-4,4,8]:dining(x,-1.92);pendant(x,-1.92)
  wall('x',-4.7,-5.16,5.16,[(0,2.5)])
  wall('y',2,-14,-4.7,[(-10,1.5)])
  kitchen(2.55,-4.82,3);kitchen(-4.5,11.52)
  lounge(-1,-10,blue);wall('x',-7.9,-5.16,2,[(.7,1.45)])
  gallery(-1,-8.02,2.8);library(-3.6,-4.96)
  for x in [-8,7]:library(x,11.37,4)
  B('Foyer runner',0,-15.3,F+.017,2.1,3.4,.025,navy)
  for k in [-1,1]:
   B('Border',k*.94,-15.3,F+.035,.04,3.2,.012,gold)
  for x in [-2,2]:pendant(x,-15)
 else:
  for k in [-1,1]:
   wall('x',1,1.36 if k==1 else -12.6,12.6 if k==1 else -1.36,[(k*4,1.22),(k*10,1.22)])
   wall('x',-1.1,1.36 if k==1 else -12.6,12.6 if k==1 else -1.36,[(k*4,1.22),(k*10,1.22)])
   wall('y',k*7,1,11.6);wall('y',k*7,-4.7,-1.1)
   for x in [4.2,9.8]:
    suite(k*x,8.7,1);table(k*x,3.5);chair(k*x,4.35);pendant(k*x,3.5)
    bath(k*x,-1.62)
  wall('y',0,-17.4,-5, [(-10,1.4)])
  for k in [-1,1]:
   suite(k*2.58,-14.8,-1);table(k*2.6,-8);chair(k*2.6,-7.2);pendant(k*2.6,-8)
  for x in [-10,-6,0,6,10]:pendant(x,0,.27,.18)
for x,y,w,d in [(0,3.52,25.65,16.7),(0,-11.2,10.5,12.85)]:B('Roof deck',x,y,9.87,w,d,.17,roof)
# Lettered garden wall and flanking bronze screens.
for y in [-12.9,-7.4]:
 B('Screen',-9,y,1.57,.22,1.92,3.14,frame)
 for j in range(9):B('Louver',-9.14,y-.8+j*.2,1.68,.1,.046,2.66,bronze)
 for k in [-1,1]:B('Pier',-9,y+k,1.72,.62,.38,3.44,brick)
B('Letter wing',-9,-10.15,1.62,.35,3.5,3.24,brick)
for j,c in enumerate('ΑΕΠ'):label(c,-9.21,-9.45-j*.65,2.68-j*.4,.72,white,-pi/2)
for j in range(4):B('Step',0,-17.83-j*.35,(4-j)*.074,3,.36,(4-j)*.148,stone)
B('Path',0,-21,.051,2.8,4.05,.102,stone)
finish()
