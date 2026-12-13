"""Tarkington solo revision. Blender -P build.py -- input.blend candidate.blend"""
from pathlib import Path
import sys,bpy,math,json,hashlib
from mathutils import Vector
folder=Path(__file__).resolve().parents[3]/'five'
src,dst=sys.argv[-2:]
rank=130
assert hashlib.sha256(Path(src).read_bytes()).hexdigest()=='45711cc614e98cdf61b9984d68838609938f7e9d85b7e7a2a5cc9b57f0270e04'
bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()),load_ui=False,use_scripts=False)
helper=(folder/'build.py').read_text()
exec(helper[helper.index('exec((folder.parent/'):helper.index('def residence(')])
# Rehouse the historic common-room sets. Replace earlier schematic shell and sample dorms.
world={ob:ob.matrix_world.copy() for ob in asset.all_objects}
for ob in list(asset.all_objects):
 n=ob.name
 if n.startswith(('Tark_Lobby_','Tark_North_Lounge_','Tark_PetesZa_','Tark_SharkTank_')):
  ob.parent=None;ob.matrix_world=world[ob];ob.location.z+=1.49
  if n.startswith('Tark_Lobby_'):ob.location.y+=3
  if 'Lounge_Sofa_1' in n:ob.location.y-=1.77
  if 'Lounge_Sofa_0' in n and 'Lobby' in n:ob.location.y-=.21
  if 'Reception_Chair' in n:ob.location.y+=2.3;ob.location.x+=2
  if 'PoolLight' in n:ob.location.z+=.22
  if 'Barstool_Stem' in n:ob.location.z+=.13
 else:bpy.data.objects.remove(ob,do_unlink=True)
def rod(n,p,q,r,m,col=i,N=10):
 vs,fs=batch[level,n,m];start=len(vs)
 v=Vector(q)-Vector(p);b=v.orthogonal().normalized()*r;c=v.normalized().cross(b)
 vs.extend(tuple(Vector(o)+b*cos(j*2*pi/N)+c*sin(j*2*pi/N)) for o in (p,q) for j in range(N))
 fs.extend((start+j,start+(j+1)%N,start+(j+1)%N+N,start+j+N) for j in range(N))
 fs.extend([tuple(reversed(range(start,start+N))),tuple(range(start+N,start+2*N))])
brick=mat('Tarkington ironspot',(.25,.06,.033));masonry(brick)
ash=mat('Indiana ashlar',(.64,.58,.48));masonry(ash)
br=next(n for n in ash.node_tree.nodes if n.type=='TEX_BRICK')
for key,val in [('Brick Width',1.45),('Row Height',.765),('Color1',(.61,.55,.46,1)),('Color2',(.53,.49,.415,1)),('Mortar',(.19,.16,.13,1)),('Mortar Size',.007)]:br.inputs[key].default_value=val
mem=mat('Weathered membrane',(.35,.33,.31))
texture(mem,6,1.23,(.32,.31,.29),(.38,.36,.34),(.22,.21,.2),.012)
texture(tile,.46,.46,(.55,.51,.42),(.61,.56,.47),(.32,.29,.23),.002)
texture(rug,.5,.5,(.23,.2,.16),(.26,.23,.19),(.21,.19,.16),.001)
mix.inputs[0].default_value=.68
trans.inputs['Color'].default_value=(.82,.94,.99,1)
light.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=7
def block(n,x1,x2,y1,y2,z1,z2,m):
 if min(x2-x1,y2-y1,z2-z1)>.0001:rect(n,x1,x2,y1,y2,(z1+z2)/2,z2-z1,m)
# Wall coordinates are tangent distance and depth outwards from the surveyed plane.
def face(axis,plane,sign):
 def part(n,u,w,lo,hi,m,d=.23,out=-.115):
  if w<=.0001 or hi<=lo:return
  v=plane+sign*out
  B(n,*((v,u) if axis=='y' else (u,v)),(lo+hi)/2,*((d,w) if axis=='y' else (w,d)),hi-lo,m)
 part.point=lambda u,d,z:(plane+sign*d,u,z) if axis=='y' else (u,plane+sign*d,z)
 return part
def pane(P,u,w,z,h,cols=1,rows=1,door=False,matl=glass,offset=-.125):
 P('Glazing',u,w,z,z+h,matl,.018,offset)
 for k in range(cols+1):P('Stiles',u-w/2+w*k/cols,.061,z,z+h,silver,.116,offset)
 for k in range(rows+1):
  zz=z+.027+(h-.054)*k/rows
  P('Rails',u,w,zz-.026,zz+.026,silver,.116,offset)
 if door:
  P('Kick plates',u,w,z,z+.18,steel,.09,offset)
  for t in [-1,1]:
   for dep in [-.13,.13]:
    P('Pull',u+t*.13,.034,z+.77,z+1.37,silver,.046,offset+dep)
    for l in [.81,1.33]:P('Mount',u+t*.13,.04,z+l,z+l+.032,silver,.26,offset)
def elevation(P,l,r,centers,start=0,bathroom=False):
 mid=(l+r)/2
 for z,t,m in [(0,1.53,ash),(1.65,4.33,brick),(4.45,7.13,brick),(7.25,10.02,brick)]:
  if z<start:continue
  pos=l
  for u in centers:
   w=1.64
   for edge in [u-w/2]:
    P('Pier',(edge+pos)/2,edge-pos,z,t,m)
    P('Plaster',(edge+pos)/2,edge-pos,z,t,cream,.025,-.24)
   pos=u+w/2
   sill=.2 if not z else z+(1.44 if bathroom else .85-(z-1.65)/140)
   top=1.38 if not z else sill+(1.04 if bathroom else 1.68)
   P('Apron',u,w,z,sill,m,.14,-.16)
   P('Header',u,w,top,t,m)
   P('Liner',u,w,z,sill,cream,.025,-.24)
   if z and not bathroom:
    P('Enamel',u,w,z+.035,sill-.04,coral,.045,-.058)
    for v in [-.8,.8]:P('Apron rim',u+v,.04,z,sill,silver,.096,-.046)
   P('Drip',u,w+.07,sill-.044,sill,stone,.325,-.098)
   pane(P,u,w,sill,top-sill,1,4 if z else 3,matl=white if bathroom else glass)
   if not bathroom:
    drop=random.choice([.08,.15,.21,.42,.6,.84])
    P('Roller shade',u,w-.05,top-drop,top,linen,.018,-.276)
    P('Bottom rail',u,w-.05,top-drop,top-drop+.022,steel,.03,-.276)
  P('Pier',(r+pos)/2,r-pos,z,t,m);P('Plaster',(r+pos)/2,r-pos,z,t,cream,.025,-.24)
  P('String course',mid,r-l,t,t+.12,stone,.32,-.095)
  P('Shadow joint',mid,r-l,t-.024,t,frame,.05,-.01)
def stairfront(x,y,sg):
 P=face('y',x,sg)
 for t in [-1,1]:
  P('Stair quoins',y+t*1.876,.46,0,10.42,ash,.97,-.485)
  P('Stair return',y+t*2.05,.112,0,10.42,ash,1.12,-.56)
 P('Base',y,3.32,0,1.65,ash)
 for z,h in [(1.65,2.32),(3.97,1.88),(5.85,2.8),(8.65,1.36)]:
  for off,w in [(-1.26,.8),(0,1.72),(1.26,.8)]:pane(P,y+off,w,z,h,2 if not off and z==1.65 else 1,1,not off and z==1.65)
 P('Stair head',y,4.22,10,10.48,ash,1.28,-.64)
 P('Coping',y,4.33,10.42,10.49,stone,1.36,-.64)
 steps(P,y,3.36,1.65)
 # Two real flights with a shared half landing at the curtain wall.
 def line(t,d,z):return (x-sg*d,y+t,z)
 for z in [1.65,4.45]:
  P('Landing',y-.6,2.34,z+1.26,z+1.4,tile,1.22,-4.35)
  P('Floor landing',y-.6,2.34,z+2.64,z+2.8,tile,1.42,-.71)
  P('Side passage',y+1.197,1.27,z+2.64,z+2.8,tile,4.95,-2.475)
  for k in range(14):
   P('Guard',y+.544,.035,z+2.8,z+3.79,steel,.036,-(1.45+.19*k))
  P('Landing rail',y+.544,.068,z+3.75,z+3.82,dark,2.57,-2.705)
  for leg in [0,1]:
   for k in range(8):
    d=1.42+.29*(k if not leg else 7-k)+.145
    zz=z+1.4*leg+(k+1)*.175
    P('Stair tread',y+(-1.18 if not leg else -.02),1.13,zz-.22,zz,tile,.291,-d)
    P('Nosing',y+(-1.18 if not leg else -.02),1.12,zz-.01,zz,frame,.035,-d+(-.12 if leg else .12))
    for t in ([-1.72,-.64] if not leg else [-.56,.51]):
     rod('Balusters',line(t,d,zz),line(t,d,zz+.91),.018,steel)
     if k==0:rod('Handrail',line(t,d,zz+.91),line(t,d+(-2.03 if leg else 2.03),zz+2.135),.037,dark)
 for f in [1.65,4.45,7.25]:
  for t in [-1,1]:
   P('Stair partitions',y+t*1.94,.14,f,f+2.62,cream,4.31,-3.13)
  P('Stair light',y,1.1,f+2.46,f+2.53,light,.3,-4.91)
  if f>2:
   P('Back rail',y-.6,2.33,f+.96,f+1.03,dark,.08,-5)
   for k in range(15):P('Guard',y-1.7+k*.157,.03,f,f+.97,steel,.03,-5)
def steps(P,u,w,h):
 P('Entry landing',u,w,0,h,stone,1.48,.74)
 for k in range(9):P('Entry riser',u,w,0,h*(9-k)/10,stone,.34,1.65+.34*k)
 for t in [-1,1]:
  v=u+t*(w/2-.17)
  rod('Approach rail',P.point(v,.08,h+.89),P.point(v,1.31,h+.89),.036,steel)
  rod('Approach rail',P.point(v,1.31,h+.89),P.point(v,4.37,h*.1+.89),.036,steel)
  for k in range(10):
   P('Cheek',u+t*w/2,.22,0,h*(10-k)/10+.24,ash,1.48 if not k else .34,.74 if not k else 1.31+.34*k)
   if k%3==0:P('Post',u+t*(w/2-.17),.05,h*(10-k)/10,h*(10-k)/10+.89,steel,.05,1.31+.34*k)
def double(cx,sg,l,r,x,number):
 # Coordinates from the corridor jamb towards the exterior wall
 u=(r+l)/2;w=r-l;depth=abs(x-cx)-.32
 def item(n,d,v,z,b,t,h,m,ang=0):B(n,cx+sg*d,u+v,F+z,b,t,h,m,ang*sg)
 wall('y',cx,l,r,[(u,1.02)])
 item('Threshold',0,0,.012,.26,1,.024,steel)
 if number%5:
  item('Flush door',0,0,1.17,.061,.95,2.34,wood)
  item('Latch',-.05,.335,1.04,.05,.06,.31,steel)
  item('Lever',-.108,.285,1.06,.08,.16,.034,frame)
 else:item('Open leaf',.51,-.48,1.17,.96,.06,2.34,wood)
 item('Number plate',-.103,.782,1.55,.04,.415,.221,navy)
 label(str(number),cx-sg*.14,u+.782,F+1.55,.115,linen,-sg*pi/2)
 panel(cx+sg*2.5,u,1.22)
 item('Runner',2.6,0,.012,2.4,.93,.024,rug)
 for v in [-.41,.41]:item('Binding',2.6,v,.028,2.35,.022,.009,linen)
 for t in [-1,1]:
  tone=[teal,wine,blue,ochre,navy,moss][(number+t)%6];v=t*(w/2-.603)
  item('Wardrobe',.51,t*(w/2-.524),1.046,.77,.86,2.09,wood)
  for b in [-1,1]:
   item('Shaker doors',.926,t*(w/2-.524)+b*.212,1.052,.052,.408,1.97,dark)
   item('Pulls',.973,t*(w/2-.524)+b*.046,1.056,.05,.022,.275,gold)
  d=2.085 if number%3 else 2.16
  lift=.17 if (number+t)%4==0 else 0
  item('Bed frame',d,v,.268+lift/2,2.09,.945,.53+lift,wood)
  for k in [-.67,0,.67]:
   item('Bed storage',d+k,v-t*.48,.265+lift/2,.643,.044,.41+lift,dark)
   item('Handle',d+k,v-t*.52,.34+lift,.194,.05,.027,silver)
  item('Headboard',d-1.04,v,.57,.082,.977,1.11,wood)
  item('Duvet',d,v,.663+lift,2.035,.976,.264,linen)
  item('Pillow',d-.72,v,.866+lift,.445,.68,.162,white,.073*t)
  item('Throw',d+.592,v,.811+lift,.737,1.013,.067,tone)
  item('Throw',d+.592,v-t*.493,.655+lift,.737,.047,.334,tone)
  for dx in [.35,.41,.84]:
   item('Braid',d+dx,v,.847+lift,.027,1.01,.009,linen)
   item('Braid',d+dx,v-t*.52,.654+lift,.027,.01,.327,linen)
  # Pennants and personal noticeboards
  edge=t*(w/2-.099)
  item('Pinboard',d,edge,1.627,1.5,.045,.825,dark)
  item('Felt',d,edge-t*.026,1.627,1.41,.012,.74,tone)
  for k in range(5):
   item('Cards',d-.55+.265*k,edge-t*.047,1.65+.105*sin(k*4+number),.216,.018,.31 if k%2 else .18,linen if k%2 else blue)
   item('Pins',d-.55+.265*k,edge-t*.062,1.72+.105*sin(k*4+number),.026,.018,.026,gold)
  dy=t*(w/2-.777);dx=depth-.399
  table(cx+sg*dx,u+dy,.7,1.322)
  chair(cx+sg*(dx-.65),u+dy,sg*pi/2,tone)
  if t==1 or number%2:study(cx+sg*dx,u+dy,F+.817,-sg*pi/2)
  for k in range(5):
   h=.221+.031*((k+number)%4)
   item('Textbooks',dx+.19,dy+t*(.325+.052*k),.817+h/2,.187,.048,h,[wine,linen,teal,navy,ochre][k])
  item('Task arm',dx-.14,dy+t*.49,1.06,.035,.035,.49,steel)
  item('Task shade',dx-.14,dy+t*.414,1.31,.175,.24,.09,tone)
  item('Reading lens',dx-.14,dy+t*.414,1.259,.15,.21,.015,light)
  for k in range(5):item('Drapes',depth-.035*(k%2),t*(.79+.057*k),1.59,.076,.077,1.823,linen if number%2 else blue)
 if not number%3:
  # Portable box fan, concentric guard and crossed spokes
  xx=cx+sg*(depth-.22)
  item('Fan mount',depth-.22,0,.048,.35,.46,.096,frame)
  rod('Fan rim',(xx-.084,u,F+.35),(xx+.084,u,F+.35),.266,frame,i,24)
  for k in range(9):
   b=.25*sin(k*pi/9);c=.25*cos(k*pi/9)
   rod('Fan grille',(xx-sg*.09,u-b,F+.35-c),(xx-sg*.09,u+b,F+.35+c),.008,steel)
def toilets(cx,sg,l,r,x):
 y=(l+r)/2
 wall('y',cx,l,r,[(y,1.14)])
 panel(cx+sg*2,y)
 for k in range(3):
  xx=cx+sg*(.78+1.09*k)
  B('Vanity',xx,r-.44,F+.44,1.08,.7,.88,teal)
  B('Vanity',xx,r-.44,F+.91,1.09,.74,.08,stone)
  B('Basin',xx,r-.44,F+.96,.72,.49,.068,white)
  B('Tap',xx,r-.21,F+1.09,.05,.045,.27,steel)
  B('Mirror',xx,r-.12,F+1.62,.945,.04,.91,silver)
  B('Shower door',xx,l+1.5,F+1.11,.977,.05,1.86,teal)
  B('Latch',xx+.37,l+1.55,F+1.14,.064,.05,.14,silver)
  for t in [-1,1]:B('Stalls',xx+t*.53,l+.78,F+1.125,.036,1.45,1.9,cream)
  B('Shower',xx,l+.18,F+1.18,.057,.063,1.65,steel)
  disk('Shower rose',xx,l+.234,F+2,.12,.056,steel)
 label('WASH',cx-sg*.117,y+.962,F+1.47,.136,teal,-sg*pi/2)
west=[(-46.82,-42.56,2),(-47.73,-35.88,0),(-46.82,-31.67,2),(-45.82,-24.21,8),(-46.74,8.46,0),(-45.82,12.68,8),(-46.66,45.46,2),(-47.57,52.81,0),(-46.66,57.03,2)]
east=[(40.92,-43.39,2),(41.84,-36.05,0),(40.92,-31.83,2),(40.1,-24.37,8),(41.01,8.3,0),(40.1,12.52,8),(41.1,45.38,2),(42,52.65,0),(41.1,56.87,2)]
for side,outer,end,c,inside in [(-1,west,64.38,-39.73,[-34.63,-33.64,-32.62,-34.47]),(1,east,64.23,34,[28.73,27.91,26.73,28.91])]:
 south=outer[0][1];name='East' if side==1 else 'West'
 h,b,g,n=inside
 inner=[(h,south,3),(b,-28.45,5),(b,-6.6,-1),(b,-2.8,3),(g,8.31 if side<0 else 7.95,-2),(b,12.64 if side<0 else 12.29,3),(b,22.85,-1),(b,28.3,5),(n,49.55 if side<0 else 49.44,3)]
 level=name+' facade'
 for sg,rows in [(side,outer),(-side,inner)]:
  for j,(x,l,count) in enumerate(rows):
   r=rows[j+1][1] if j+1<len(rows) else end
   if j:
    px=rows[j-1][0]
    block('Stepped return',min(px,x)-.08,max(px,x)+.08,l-.087,l+.087,0,10.14,brick if count and rows[j-1][2] else ash)
   if count==0:stairfront(x,(l+r)/2,sg);continue
   num=max(count,1)
   elevation(face('y',x,sg),l,r,[l+(r-l)*(k+.5)/num for k in range(num)],4.45 if count==-1 else 0,count==-2)
 for y,sg,ex,ix in [(end,1,outer[-1][0],n),(south,-1,outer[0][0],h)]:
  centers=[(ex+ix)/2] if sg==1 else [(ex+ix)/2+v for v in [-2.64,2.64]]
  elevation(face('x',y,sg),min(ex,ix),max(ex,ix),centers,4.45 if side==-1 and sg==-1 else 0)
 if side==1:label('TARKINGTON  HALL',31.82,end+.062,9.587,.385,silver,pi)
 cuts=sorted(set([l for x,l,k in outer+inner]+[end]))
 def zone(rows,y):return next(row for row in reversed(rows) if row[1]<=y)
 for l,r in zip(cuts,cuts[1:]):
  x,_,cnt=zone(outer,l);z=zone(inner,l)[0];xl,xr=sorted([x,z])
  block('Lower service floor',xl,xr,l,r,0,.09,tile)
  block('Roof deck',xl+.05,xr-.05,l,r,9.88,10.015,mem)
  for f in [1.65,4.45,7.25]:
   low,high=sorted([x-side*(5 if cnt==0 and f>2 else .065),z+side*.065])
   block('Floor deck',low,high,l,r,f-.154,f,tile)
   block('Ceiling',low,high,l,r,f-.18,f-.154,white)
 for floor,f in enumerate([1.65,4.45,7.25],1):
  storey(name+str(floor),f,2.8)
  seq=floor*100+(49 if side>0 else 0)
  block('Hall runner',c-.65,c+.65,south+.36,end-.36,F,F+.018,navy)
  for t in [-1,1]:block('Inlay',c+t*.56-.02,c+t*.56+.02,south+.36,end-.36,F+.018,F+.022,ochre)
  for k in range(26):panel(c,south+2+k*4.1,1.29)
  for sg,rows in [(side,outer),(-side,inner)]:
   for j,(x,l,count) in enumerate(rows):
    r=rows[j+1][1] if j+1<len(rows) else end
    if count==0:continue
    cx=c+sg*1.075
    for k in range(max(count,1)):
     start=l+k*(r-l)/max(count,1);stop=l+(k+1)*(r-l)/max(count,1)
     if k or j:wall('x',start,*sorted([cx,x-sg*.19]))
     if k==max(count,1)-1 and j+1<len(rows) and rows[j+1][2]==0:wall('x',stop,*sorted([cx,x-sg*.19]))
     seq+=1
     if count==-1 and floor==1:
      panel(cx+sg*2.1,(start+stop)/2)
      continue
     if count==-2:toilets(cx,sg,start,stop,x)
     else:double(cx,sg,start,stop,x,seq)
 level=name+' roof'
 x=-37.65 if side<0 else 32.35
 B('Penthouse',x,9,11.12,5.7,5,2.23,brick);B('Penthouse coping',x,9,12.29,5.92,5.22,.12,stone)
 for t in [-1,1]:
  for u in [-1.32,1.32]:
   B('Vent',x+u,9+t*2.51,11.16,1.87,.07,1.16,frame)
   for k in range(12):B('Louver',x+u,9+t*2.58,10.63+.095*k,1.84,.16,.033,steel)
 for y in [-36,-26,-12,3,18,34,44,58]:
  for u in [-2,2]:
   disk('Collar',c+u,y,10.08,.235,.13,steel)
   disk('Vent stack',c+u,y,10.345,.119,.52,steel)
   disk('Cowl',c+u,y,10.62,.195,.05,frame)
level='Commons'
def deck(l,r,b,t,top):
 block('Deck',l,r,b,t,1.48,1.65,tile)
 block('Soffit',l,r,b,t,top-.4,top-.36,white)
 block('Flat roof',l,r,b,t,top-.36,top-.115,mem)
 for y in [b,t]:block('Coping',l,r,y-.09,y+.09,top-.14,top,stone)
 for x in [l,r]:block('Coping',x-.09,x+.09,b,t,top-.14,top,stone)
def pair(P,u,w,bay,height,red=True):
 P('Side pier',u-(w+bay)/4,(w-bay)/2,0,height,ash)
 P('Side pier',u+(w+bay)/4,(w-bay)/2,0,height,ash)
 P('Sill',u,bay,0,.2,ash);pane(P,u,bay,.2,1.18,2 if bay>2 else 1,3)
 P('Apron',u,bay,1.38,2.75,ash)
 if red:
  P('Apron enamel',u,bay,1.69,2.71,coral,.059,.006)
  P('Trim',u,.05,1.65,2.74,silver,.09,.01)
 pane(P,u,bay,2.75,1.6,2 if bay>2 else 1,3)
 P('Head',u,bay,4.35,height,ash)
 for z in [1.57,2.71]:P('Drip',u,bay+.12,z,z+.064,stone,.34,-.066)
def vestibule(P,l,r,u,w,door=True,top=4.78):
 for p,q in [(l,u-w/2),(u+w/2,r)]:P('Vestibule wall',(p+q)/2,q-p,0,top,ash)
 P('Base',u,w,0,1.65,ash)
 for k in [-1,0,1]:
  pane(P,u+w*k/3,w/3,1.65,2.23,2 if not k and door else 1,1,not k and door)
 pane(P,u,w,3.88,.74,3)
 P('Lintel',u,w,4.62,top,ash)
 if door:steps(P,u,w+.26,1.65)
deck(-21.45,15.72,-13.9,34.22,5.69)
P=face('x',34.22,1);mid=-2.865
for t in [-1,1]:P('Loggia bookend',mid+t*17.1675,2.835,0,5.69,ash)
for k in range(8):
 u=mid+(k-3.5)*4.5
 P('Shadow box fin',u,.28,1.48,5.15,ash,1.16,.32)
 if k==7:continue
 u+=2.25
 for v in [-1,1]:P('Base pier',u+v*1.915,.67,0,1.5,ash)
 P('Base sill',u,3.16,0,.2,ash);pane(P,u,3.16,.2,1.18,2,3)
 P('Apron',u,4.5,1.38,1.72,ash)
 P('Porcelain panel',u,4.22,1.72,2.47,coral,.082,-.22)
 for off in [-2.08,0,2.08]:P('Panel frame',u+off,.058,1.69,2.5,silver,.11,-.215)
 pane(P,u,4.24,2.47,.43,2,1,offset=-.22);pane(P,u,4.24,2.9,2.05,2,1,offset=-.22)
 P('Cove light',u,4.06,4.88,4.948,light,.17,-.43)
P('Shadow box sill',mid,31.78,1.48,1.68,stone,1.21,.33)
P('Shadow box crown',mid,31.78,4.95,5.22,ash,1.21,.33)
P('Parapet',mid,31.5,5.2,5.69,ash)
for x,sg,end,u in [(-21.45,-1,-33.64,-26.8),(15.72,1,27.91,21.1)]:
 P=face('y',x,sg)
 for l,r,count in [(-13.9,-6.6,1),(-2.8,22.85,5),(28.3,34.22,1)]:
  for k in range(count):pair(P,l+(k+.5)*(r-l)/count,(r-l)/count,2.56 if count>1 else 1.72,5.69,count>1)
 l,r=sorted([x,end])
 for b,t in [(-6.6,-2.8),(22.85,28.3)]:
  deck(l,r,b,t,4.78);P('Link head',(b+t)/2,t-b,4.37,5.69,ash)
  face('y',end,-sg)('Wing portal head',(b+t)/2,t-b,4.27,4.45,ash)
  for y,d in [(b,-1),(t,1)]:
   Q=face('x',y,d)
   if b>0:vestibule(Q,l,r,u,5.6,d==1)
   else:
    for k in [.25,.75]:pair(Q,l+k*(r-l),(r-l)/2,3.2,4.78)
  for k in range(4):B('Link light',l+1.5+k*3,(b+t)/2,4.32,1.91,.31,.065,light)
  if b>0:
   label('TARKINGTON',u,28.43,4.663,.14,frame,pi)
   for t in [-1,1]:
    xx=u+t*3.41
    B('Planter',xx,29.71,.74,.82,2.83,1.48,ash)
    B('Soil',xx,29.71,1.48,.73,2.72,.045,dark)
    for k in range(9):
     for v in [-1,1]:rod('Grasses',(xx,28.55+k*.241,1.47),(xx+.21*v,28.59+k*.241,1.74+.13*sin(k)),.073,moss)
    disk('Bollard',xx,30.83,1.9,.041,.95,steel)
    disk('Light',xx,30.83,2.26,.174,.126,light)
    for k in range(6):disk('Shade',xx,30.83,2.335+.025*k,.323-.048*k,.028,steel)
# Wiley connection
deck(-47.76,-33.74,-54.35,-42.56,5.55)
P=face('y',-47.76,-1)
vestibule(P,-54.35,-50.47,-52.41,3.73,True,5.55)
for k in range(2):pair(P,-48.4925+k*3.955,3.955,1.64,5.55,False)
for k in range(3):pair(face('y',-33.74,1),-52.385+k*3.93,3.93,1.64,5.55,False)
vestibule(face('x',-54.35,-1),-47.76,-33.74,-40.75,5.52,False,5.55)
for l,r in [(-47.76,-40.77),(-38.69,-33.74)]:block('Link wall',l,r,-42.66,-42.46,0,4.45,ash)
storey('Wiley',1.65,3.68)
lounge(-44,-46.45,teal);lounge(-37.5,-50.34,blue)
for y in [-52,-48,-44]:panel(-40.8,y)
# South receiving
level='Receiving'
P=face('x',-13.9,-1)
for u in [-17.95,-10.84]:pair(P,u,7.11,1.88,5.69,False)
P('South wall',11.405,8.63,0,5.69,brick)
P('Dock lintel',-.07,14.32,3.99,5.69,brick)
for l,r,b in [(-7.23,1.91,-16.04),(1.91,7.09,-17.89)]:
 deck(l,r,b,-13.9,4.2)
 for xx in [l,r]:block('Returns',xx-.092,xx+.092,b,-13.9,0,4.19,brick)
 P=face('x',b,-1);u=(l+r)/2
 P('Dock foundation',u,r-l,0,1.65,ash)
 if l<0:
  for t in [-1,1]:P('Piers',u+t*3.38,2.38,1.65,4.2,brick)
  for k in range(23):P('Shutter',u,4.39,1.65+k*.11,1.756+k*.11,steel,.06,-.12)
  P('Bumper',u,r-l,1.42,1.66,frame,.19,.08)
  for t in [-1,1]:P('Dock guards',u+t*1.94,.33,.69,1.53,frame,.32,.13)
 else:
  for t in [-1,1]:P('Dock jamb',u+t*1.765,1.65,1.65,4.2,brick)
  pane(P,u,1.88,1.65,2.2,2,1,True,steel);P('Sign board',u,2.22,3.85,4.2,navy);steps(P,u,2.34,1.65)
  label('RECEIVING',u,b-.21,4.03,.18,linen)
block('Plant pad',7.16,15.65,-18.23,-13.89,0,.19,stone)
for x in [9.23,13.4]:hvac(x,-16,.19)
for k in range(55):B('Plant screen',7.24+.154*k,-18.18,1.24,.067,.15,2.14,steel,.35)
level='Roof'
for x in [-11.9,-7.1,-2.3,2.5,7.3]:
 hvac(x,28.34,5.6)
 B('Duct',x,25.4,6.05,.88,4.67,.72,steel)
 for k in range(5):B('Cleat',x,23.25+k,.93+5.14,.95,.064,.75,silver)
for y in [25,31.8]:
 for k in range(13):B('Screen post',-14.5+25*k/12,y,6.21,.1,.105,1.35,frame)
 for k in range(12):B('Louver',-2,y,5.65+k*.106,25,.157,.075,steel)
for x in [-14.5,10.5]:
 for k in range(12):B('End grille',x,28.4,5.65+k*.106,.157,6.8,.075,steel)
for x in [-18.37,12.65]:
 for y in [-7.5,1.5,10.5,19.5]:
  B('Flashing',x,y,5.61,1.78,1.9,.12,frame)
  B('Skylight cap',x,y,5.78,1.62,1.76,.27,silver)
