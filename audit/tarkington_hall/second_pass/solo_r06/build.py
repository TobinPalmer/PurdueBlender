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
exec(helper[helper.index('exec((folder.parent/'):helper.index('def finish_asset()')])
exec(helper[helper.index("exec((folder.parent/'grade7"):helper.index('def residence(')])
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
  if 'Digital_Directory' in n or 'POS_Terminal' in n:ob.active_material=navy
  if 'Overhead_Sign' in n:ob.active_material=wine
  if 'Piano_Case' in n or 'PoolTable_Body' in n:ob.active_material=dark
  if 'PoolTable_Felt' in n:ob.active_material=teal
  if 'Lobby_Lounge_Sofa' in n:ob.active_material=blue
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
def awning(P,u,w,z,h):
 # Three top-hinged leaves, a projecting lower rail and two pivot arms per leaf.
 for k in range(3):
  top=z+(k+1)*h/3-.021;bot=top-h/3+.059
  vs,fs=batch[level,'Tilted awning',glass];base=len(vs)
  vs.extend(P.point(u+dx,dep,zz) for dx,dep,zz in [(-w/2,-.125,top),(w/2,-.125,top),(w/2,.087,bot),(-w/2,.087,bot)])
  fs.append(tuple(range(base,base+4)))
  P('Top hinge',u,w,top-.022,top+.022,silver,.089,-.125)
  P('Lower rail',u,w,bot-.018,bot+.018,silver,.046,.087)
  for t in [-1,1]:
   v=u+t*(w/2-.023)
   rod('Sash edge',P.point(v,-.125,top),P.point(v,.087,bot),.022,silver)
   rod('Stay',P.point(v,-.125,bot+.105),P.point(v,.087,bot),.011,steel)
 for t in [-1,1]:P('Jamb',u+t*(w/2-.025),.055,z,z+h,silver,.099,-.125)
def elevation(P,l,r,centers,start=0,bathroom=False,tilt=False):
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
   if tilt and z<2:awning(P,u,w,sill,top-sill)
   else:pane(P,u,w,sill,top-sill,1,4 if z else 3,matl=white if bathroom else glass)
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
  for off in [-1.67,.47]:
   P('Landing support',y+off,.109,z,z+1.35,steel,.114,-4.818)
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
 # A six-riser main flight and four lower approach risers meet the asset grade.

 P('Entry landing',u,w,0,h,stone,1.478,.74)
 for k in range(9):
  ext=.58 if w>5 and k==5 else 0
  shift=.58 if w>5 and k>5 else 0
  P('Entry riser',u,w,0,h*(9-k)/10,stone,.339+ext,1.65+.34*k+shift+ext/2)
 for t in [-1,1]:
  v=u+t*(w/2-.17)
  rod('Approach rail',P.point(v,.08,h+.89),P.point(v,1.31,h+.89),.036,steel)
  extra=.58 if w>5 else 0
  for d1,z1,d2,z2 in [(1.31,1,3.35,.4),(3.35,.4,3.35+extra,.4),(3.35+extra,.4,4.37+extra,.1)]:
   if d2>d1:rod('Approach rail',P.point(v,d1,h*z1+.89),P.point(v,d2,h*z2+.89),.036,steel)
  for k in range(10):
   P('Cheek',u+t*(w/2+.111),.22,0,h*(10-k)/10+.24,ash,1.478 if not k else .339+(extra if k==6 else 0),.74 if not k else 1.31+.34*k+(extra if k>6 else extra/2 if k==6 else 0))
   if k%3==0:P('Post',u+t*(w/2-.17),.05,h*(10-k)/10,h*(10-k)/10+.89,steel,.05,1.31+.34*k+(extra if k>6 else 0))
def residence_room(cx,sg,l,r,x,number,occupants):

 # Coordinates from the corridor jamb towards the exterior wall
 u=(r+l)/2;w=r-l;depth=abs(x-cx)-.32
 def item(n,d,v,z,b,t,h,m,ang=0):B(n,cx+sg*d,u+v,F+z,b,t,h,m,ang*sg)
 wall('y',cx,l+.071,r-.071,[(u,1.02)])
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
  cw=min(1.2192,w/2-.647)
  cv=t*(w/2-.078-cw/2)
  item('Closet',.406,cv,1.14,.6096,cw,2.28,wood)
  item('Closet soffit',.422,cv,2.449,.702,cw,.342,cream)
  item('Closet return',.422,cv-t*cw/2,1.31,.702,.074,2.62,cream)
  for b in [-1,1]:
   item('Shaker doors',.737,cv+b*cw*.25,1.141,.052,cw/2-.018,2.191,dark)
   item('Pulls',.796,cv+b*.046,1.056,.05,.022,.275,gold)
  item('Towel rod',.429,cv-t*(cw/2+.068),1.572,.526,.035,.033,steel)
  item('Hand towel',.429,cv-t*(cw/2+.095),1.327,.377,.042,.512,linen if t==1 else tone)
  d=1.948 if number%3 else 1.997
  lift=.17 if (number+t)%4==0 else 0
  if occupants==1 and t==1:
   item('Reading seat',d,v,.304,1.78,.813,.608,teal)
   item('Upholstery',d,v+.313,.849,1.81,.19,.622,teal)
   item('Side table',d,v-.721,.289,1.17,.504,.578,wood)
   for k in range(4):item('Periodicals',d+.21,v-.72,.612+.045*k,.348,.232,.046,[linen,wine,blue,navy][k],k*.12)
   continue
  if occupants==3 and t==1:
   for dx in [-1.01,1.01]:
    for dy in [-.461,.461]:item('Bunk posts',d+dx,v+dy,1.027,.075,.074,2.054,wood)
   item('Bed frame',d,v,1.566,2.081,.975,.125,wood)
   item('Duvet',d,v,1.727,2.013,.937,.195,white)
   item('Pillow',d-.692,v,1.906,.465,.661,.164,linen)
   item('Throw',d+.614,v,1.85,.647,.97,.07,wine)
   for z in [1.918,2.061]:item('Safety rail',d-.277,v-.49,z,1.484,.05,.072,wood)
   for u0 in [.535,.994]:item('Ladder side',d+u0,v-.538,.919,.055,.061,1.838,wood)
   for k in range(6):item('Ladder rung',d+.769,v-.54,.212+.257*k,.47,.059,.045,silver)
   lift=0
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
  item('Desk organizer',dx+.206,dy+t*.462,1.228,.307,.36,.042,wood)
  for b in [-1,1]:item('Bookend',dx+.206,dy+t*.462+b*.184,1.035,.309,.028,.444,wood)
  item('Data plate',depth+.054,dy,.55,.032,.114,.142,white)
  item('Ethernet',depth+.031,dy,.55,.018,.032,.028,frame)
  for k in range(5):item('Drapes',depth-.035*(k%2),t*(.79+.057*k),1.59,.076,.077,1.823,linen if number%2 else blue)
 disk('Basket',cx+sg*(depth-.79),u-w/2+.288,F+.165,.149,.33,steel,i,12)
 disk('Liner',cx+sg*(depth-.79),u-w/2+.288,F+.332,.131,.012,frame,i,12)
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
  if k==2:
   B('Shower',xx,l+.18,F+1.18,.057,.063,1.65,steel)
   disk('Shower rose',xx,l+.234,F+2,.12,.056,steel)
  else:
   B('Cistern',xx,l+.274,F+.553,.54,.29,.81,white)
   disk('Bowl',xx,l+.66,F+.225,.228,.45,tile)
   disk('Seat',xx,l+.66,F+.464,.251,.04,white)
   disk('Inset',xx,l+.66,F+.49,.173,.014,vision)
 xx=cx+sg*4.46
 wall('y',cx+sg*3.68,l,r,[(y,1.06)])
 B('Utility sink',xx,l+.518,F+.34,.96,.826,.68,steel)
 B('Sink basin',xx,l+.518,F+.695,.805,.688,.045,navy)
 B('Hose bib',xx,l+.207,F+.988,.068,.115,.642,steel)
 B('Spout',xx,l+.384,F+1.299,.068,.427,.062,steel)
 B('Mop shaft',xx,r-.383,F+.86,.046,.049,1.72,wood)
 B('Mop head',xx,r-.383,F+.064,.548,.198,.128,linen)
 panel(xx,y,.85)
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
   elevation(face('y',x,sg),l+(.018 if l==south else 0),r-(.018 if r==end else 0),[l+(r-l)*(k+.5)/num for k in range(num)],4.45 if count==-1 else 0,count==-2)
 for y,sg,ex,ix in [(end,1,outer[-1][0],n),(south,-1,outer[0][0],h)]:
  centers=[(ex+ix)/2] if sg==1 else [(ex+ix)/2+v for v in [-2.64,2.64]]
  elevation(face('x',y,sg),min(ex,ix),max(ex,ix),centers,4.45 if side==-1 and sg==-1 else 0,tilt=sg==1)
  if sg==1:
   for f in [1.65,4.45,7.25]:
    B('End window ledge',centers[0],y-.321,f+.791,1.69,.185,.051,stone)
 if side==1:label('TARKINGTON  HALL',31.77,end+.045,4.886,.347,silver,pi)
 cuts=sorted(set([l for x,l,k in outer+inner]+[end]))
 def zone(rows,y):return next(row for row in reversed(rows) if row[1]<=y)
 for l,r in zip(cuts,cuts[1:]):
  x,_,cnt=zone(outer,l);z=zone(inner,l)[0];xl,xr=sorted([x,z])
  if l==south:l+=.027
  if r==end:r-=.027
  block('Lower service floor',xl,xr,l,r,0,.09,tile)
  block('Roof deck',xl+.05,xr-.05,l,r,9.88,10.015,mem)
  for f in [1.65,4.45,7.25]:
   low,high=sorted([x-side*(5 if cnt==0 and f>2 else .065),z+side*.065])
   block('Floor deck',low,high,l,r,f-.154,f,tile)
   block('Ceiling',low,high,l,r,f-.18,f-.154,white)
 for floor,f in enumerate([1.65,4.45,7.25],1):
  storey(name+str(floor),f,2.8)
  seq=floor*100+(49 if side>0 else 0)
  north=(outer[-1][0]+n)/2
  for axis,y0,y1 in [(c,south+.36,46),(north,49,end-.36)]:
   block('Hall runner',axis-.65,axis+.65,y0,y1,F,F+.018,navy)
   for t in [-1,1]:block('Inlay',axis+t*.56-.02,axis+t*.56+.02,y0,y1,F+.018,F+.022,ochre)
  block('Hall turn',min(c,north)-.65,max(c,north)+.65,46,49,F,F+.018,navy)
  for k in range(26):
   y=south+2+k*4.1
   panel(c if y<47.5 else north,y,1.29)
  for sg,rows in [(side,outer),(-side,inner)]:
   for j,(x,l,count) in enumerate(rows):
    r=rows[j+1][1] if j+1<len(rows) else end
    if count==0:continue
    cx=c+sg*1.075
    if l>45:
     target=north+sg*1.045
     if l<50 and sg==side:wall('x',l,*sorted([cx,target]))
     cx=target
    for k in range(max(count,1)):
     start=l+k*(r-l)/max(count,1);stop=l+(k+1)*(r-l)/max(count,1)
     if k or j:wall('x',start,*sorted([cx,x-sg*.19]))
     if k==max(count,1)-1 and j+1<len(rows) and rows[j+1][2]==0:wall('x',stop,*sorted([cx,x-sg*.19]))
     seq+=1
     if stop==end:stop-=.218
     if start==south:start+=.205
     if count==-1 and floor==1:
      panel(cx+sg*2.1,(start+stop)/2)
      continue
     if count==-2:toilets(cx,sg,start,stop,x)
     else:
      ordinal=seq%100-(49 if side>0 else 0)
      occupancy=1 if ordinal in (3,13,22) else (3 if floor==2 and ordinal==11 else 2)
      residence_room(cx,sg,start,stop,x,seq,occupancy)
 # The lower level continues below the mandated local grade. Keep the exposed
 # portion only. Real-size doors, transoms and storage are sectioned at z=0.
 level=name+' lower'
 for sg,rows in [(side,outer),(-side,inner)]:
  for j,(x,l,count) in enumerate(rows):
   r=rows[j+1][1] if j+1<len(rows) else end
   if count<=0:continue
   cx=(north if l>45 else c)+sg*1.07
   for k in range(count):
    pitch=(r-l)/count;u=l+pitch*(k+.5)
    for q in [-1,1]:
     y=u+q*(pitch+.96)/4
     B('Lower partition',cx,y,.774,.14,(pitch-.96)/2,1.404,cream)
     B('Divider',(cx+x)/2,u+q*(pitch/2-.036),.776,abs(x-cx)-.384,.068,1.4,cream)
     B('Closet crown',cx+sg*.421,u+q*(pitch/2-.651),.615,.608,1.076,1.092,wood)
     B('Desk lamp',x-sg*.926,u+q*1.15,.17,.146,.148,.218,blue)
     B('Lamp post',x-sg*.926,u+q*1.15,.104,.034,.039,.196,steel)
     for idx in range(5):B('Curtain',x-sg*(.314+.035*(idx%2)),u+q*(.797+.048*idx),.803,.057,.058,1.26,linen)
    B('Lower door',cx,u,.688,.052,.955,1.212,wood)
    B('Door head',cx,u,1.378,.142,.967,.191,cream)
    B('Ceiling panel',(cx+x)/2,u,1.434,1.36,.32,.061,light)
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
 block('Deck',l+.028,r-.028,b+.028,t-.028,1.48,1.65,tile)
 block('Soffit',l+.027,r-.027,b+.027,t-.027,top-.4,top-.36,white)
 block('Flat roof',l+.033,r-.033,b+.033,t-.033,top-.36,top-.115,mem)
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
P('Parapet',mid,31.5,5.2,5.54,ash)
P('North fascia',mid,37.54,5.54,5.69,stone,.247,.126)
P('Fascia joint',mid,37.49,5.517,5.545,steel,.164,.082)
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
  if b>0:
   xx=l+1.81 if sg==-1 else r-1.81
   B('Entry directory',xx,b+.256,3.22,2.538,.079,1.586,navy)
   label('TARKINGTON',xx,b+.327,3.709,.236,linen,pi)
   for k,txt in enumerate(['FRONT DESK','MAIL   +   PARCELS','NORTH LOUNGE','PETE’S ZA']):
    label(txt,xx,b+.328,3.372-.206*k,.124,gold,pi)
   plant_x=xx+1.57*sg
   disk('Planter',plant_x,b+.663,1.961,.284,.622,stone)
   for k in range(12):rod('Leaves',(plant_x,b+.663,2.22),(plant_x+.274*cos(k*2.4),b+.663+.274*sin(k*2.4),2.659+.33*sin(k*1.3)),.087,moss)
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
lounge(-44,-46.45,teal);dining(-36.68,-51.32,blue)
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
# 2013, 2018 and 2023 Indiana orthophotos. The long side runs turn
# into the two condenser cabinets near the south links.
def duct(x1,y1,x2,y2,z=6.15,w=.65,h=.63):
 dx,dy=x2-x1,y2-y1
 distance=math.hypot(dx,dy);ang=math.atan2(dy,dx)
 B('Insulated duct',(x1+x2)/2,(y1+y2)/2,z,distance+.025,w,h,silver,ang)
 count=max(1,int(distance/1.12))
 for k in range(count):
  t=(k+.5)/count
  B('Duct bands',x1+t*dx,y1+t*dy,z,.047,w+.046,h+.043,steel,ang)
  if k%3==0:B('Sleepers',x1+t*dx,y1+t*dy,5.706,.214,w+.31,.267,frame,ang)
for sign in [-1,1]:
 x=mid+sign*12.13
 duct(x,-11.34,x,21.12)
 for y in [-11.34,-4.28,6.27,13.58,21.12]:
  duct(x,y,x+2.05*sign,y)
  B('Roof boot',x+2.05*sign,y,5.935,.763,.754,.731,steel)
 xx=mid+sign*15.744
 hvac(xx,-3.88,6.02)
 B('Chiller base',xx,-3.88,5.798,3.72,2.88,.455,steel)
 duct(x,-3.88,xx,-3.88)
 for y in [-6.71,-1.07]:duct(xx,y,x,y,6.03,.42,.38)
for x,y,r in [(-3.52,5.84,.59),(-8.32,3.32,.38),(-2.62,-1.36,.5),(3.54,-6.8,.33),(-6.47,-9.65,.27)]:
 disk('Exhaust collar',x,y,5.737,r,.298,steel)
 disk('Exhaust grille',x,y,5.94,.84*r,.177,frame)
 disk('Weather hood',x,y,6.073,r,.104,silver)
for x1,y1,x2,y2 in [(-18.8,30.21,13.11,30.21),(-18.8,30.21,-18.8,33.04),(-18.8,33.04,-14.65,31.78),(-14.65,31.78,8.93,31.78),(8.93,31.78,13.11,33.04),(13.11,33.04,13.11,30.21)]:
 dist=math.hypot(x2-x1,y2-y1);ang=math.atan2(y2-y1,x2-x1)
 for k in range(10):B('Screen louvers',(x1+x2)/2,(y1+y2)/2,5.72+.118*k,dist,.147,.1,stone,ang)
 for k in range(1+math.ceil(dist/2.1)):
  t=k/math.ceil(dist/2.1)
  B('Screen posts',x1+(x2-x1)*t,y1+(y2-y1)*t,6.21,.087,.14,1.274,steel,ang)
duct(-17.88,31.03,12.02,31.03,6.21,.921,.77)
duct(-11.7,29.07,-.39,29.07)
duct(-.39,29.07,1.11,27.51)
duct(1.11,27.51,1.11,25.91)
duct(-11.71,29.07,-11.71,22.26)
duct(-11.71,22.26,-14.97,22.26)
duct(-.79,25.26,4.162,25.26)
duct(4.16,25.26,4.16,20.43)
hvac(1.86,22.94,5.806)
hvac(-9.57,27.127,5.806)
storey('Student commons',1.65,3.82)
# Define the central spine and separate the kitchen, games and reception areas.
for x in [-18.91,-4.86,-1.91,12.16]:
 wall('y',x,0,16,[(2.03,2.53),(13.46,2.12)] if x in [-4.86,-1.91] else [])
for l,r in [(-18.91,-4.86),(-1.91,12.16)]:
 wall('x',16,l,r,[(r-2.43,1.64)],cream)
 for x in [l,r]:
  B('Column',x,0,3.45,.39,.46,3.6,ash)
  B('Column',x,16,3.45,.39,.46,3.6,ash)
 B('Fascia',(l+r)/2,0,4.85,r-l,.36,.87,navy)
 for z in [4.46,5.21]:B('Edge trim',(l+r)/2,-.192,z,r-l,.045,.033,gold)
for x,text in [(-11.885,"PETE’S ZA"),(5.125,'SHARK  TANK')]:
 label(text,x,-.218,4.856,.505,linen)
for y in [-12,-6,0,6,12,18,24,30]:
 for x in [-18,-12,-6,0,6,12]:
  panel(x,y,2.18)
for y in range(-13,35,2):B('Ceiling grid',mid,y,5.272,36.71,.024,.033,stone)
for x in range(-21,16,2):B('Ceiling grid',x,10.12,5.271,.024,47.69,.03,stone)
# Reception and mail
B('Desk plinth',-7.89,-6.5,1.72,7.1,1.11,.19,dark)
B('Desk face',-7.89,-7.132,2.22,6.91,.08,.847,navy)
for k in range(59):B('Fluting',-11.27+.116*k,-7.186,2.21,.062,.04,.81,wood)
B('Nameplate',-7.89,-7.24,2.28,3.85,.062,.47,navy)
label('TARKINGTON   |   FRONT DESK',-7.89,-7.304,2.275,.191,linen)
B('Mail base',4.11,-6,1.91,6.5,.61,.53,wood)
label('MAIL   &   PARCELS',4.11,-6.41,4.25,.203,linen)
for xx in [-7.94,-5.96]:
 for yy in [-9.68,-10.52]:B('Feet',xx,yy,1.861,.1,.09,.39,dark)
for yy,sg in [(-8.21,1),(-11.27,-1)]:
 B('Upholstery',-7.388,yy+sg*.47,2.346,2.63,.189,.831,navy)
 for u in [-1.21,1.21]:B('Armrests',-7.388+u,yy,2.227,.216,1.09,.631,navy)
 for u in [-.73,0,.73]:B('Upholstery',-7.388+u,yy,2.438,.699,.785,.108,blue)
for xx in [-9.72,-5.98]:
 B('Desk light',xx,-6.54,3.585,1.046,.247,.143,light)
 for t in [-1,1]:disk('Wire',xx+t*.43,-6.54,4.46,.012,1.67,steel)
for xx in [-13.32,-2.07,8.31]:plant(xx,-6)
# Central support rooms described in Purdue's October 2026 building summary.
wall('x',-7.59,-21.22,-13.41,[(-15.31,1.51)])
wall('y',-13.41,-13.69,-7.59)
wall('x',-7.58,8.75,15.52,[(10.16,1.56)])
wall('y',8.75,-13.67,-7.58)
level='Kitchenette'
kitchen(9.38,-10.676,6)
for (lev,part,material),(pts,polys) in batch.items():
 if lev=='Kitchenette':pts[:]=[(22.66-x,-21.352-y,z) for x,y,z in pts]
level='Student commons'
wall('x',-10.77,8.75,15.5,[(14.51,1.15)])
table(12.56,-8.96,2.06,.811,stone)
chair(12.14,-8.34,0,teal);chair(12.94,-8.34,0,teal)
for x in [9.36,10.6,11.84,13.08]:
 B('Linen lockers',x,-13.01,2.804,1.16,.632,2.308,wood)
 for k in range(6):
  B('Linen shelf',x,-12.65,1.825+.363*k,1.164,.425,.046,stone)
  for j in range(3):B('Linen',x,-12.59,1.896+.363*k+.092*j,1.027,.351,.085,linen)
for x,txt in [(-15.31,'LAUNDRY'),(10.16,'KITCHEN')]:
 B('Wayfinding',x,-7.458,4.544,1.846,.1,.389,navy)
 label(txt,x,-7.381,4.544,.169,linen,pi)

for xx in [-17.12,-14.12,-11.12,-7.21,-4.22,0,3.28,6.56,9.84,13.12]:
 pendant(xx,-3.52,.73,.293)
# Pizzeria
label('HAND TOSSED    /    SLICES   +   PIES',-11.89,2.805,4.683,.277,linen)
B('Oven support',-11.89,12.5,1.86,3.66,1.54,.5,steel)
for z in [2.55,3.56]:
 B('Oven opening',-11.89,11.654,z,3.53,.106,.79,frame)
 B('Fire box',-12.1,11.59,z,2.89,.06,.51,wine)
 B('Handle',-12.1,11.49,z+.28,2.81,.116,.062,steel)
 for k in [-1,0,1]:rod('Controls',(-10.405,11.55,z+.19*k),(-10.405,11.65,z+.19*k),.073,ochre)
for xx in [-16.39,-14.39]:
 B('Cooler kick',xx,14,1.77,1.61,.91,.25,steel)
 for k in range(5):
  B('Shelf',xx,13.407,1.96+.361*k,1.4,.13,.039,silver)
  for j in range(7):disk('Beverages',xx-.543+.18*j,13.38,2.112+.361*k,.064,.259,[wine,ochre,teal][(j+k)%3])
for k in range(8):
 B('Pizza box',-11.28,4.07,2.683+k*.079,.51,.49,.076,linen if k%2 else rug,.043*k)
for xx in [-15.02,-12.86,-8.92]:
 disk('Tray',xx,3.91,2.663,.339,.043,steel)
 disk('Crust',xx,3.91,2.698,.306,.053,ochre)
 disk('Cheese',xx,3.91,2.73,.26,.026,linen)
 for k in range(9):disk('Pepperoni',xx+.19*cos(k*.699),3.91+.19*sin(k*.699),2.752,.039,.017,wine)
for x in [-15.2,-12,-8.75]:pendant(x,4,1.36,.296)
for k in range(56):B('Reeded counter',-15.54+k*.132,3.526,2.117,.083,.06,.88,wood)
for k in range(6):
 B('Ingredient pan',-14.01+.765*k,9.5,2.568,.673,.67,.155,steel)
 B('Produce',-14.01+.765*k,9.5,2.652,.6,.59,.035,[wine,moss,linen][k%3])
# Games
def ball(x,y,z,r,m):
 vs,fs=batch[level,'Balls',m];base=len(vs)
 for j in range(9):
  a0=pi*j/8
  for k in range(14):
   a1=k*pi/7
   vs.append((x+r*sin(a0)*cos(a1),y+r*sin(a0)*sin(a1),z+r*cos(a0)))
   if j:
    b=base+j*14;c=(k+1)%14
    fs.append((b-14+k,b+k,b+c,b-14+c))
for y in [5.5,12.5]:
 for dx in [-1.23,1.23]:
  for dy in [-.69,.69]:B('Pedestal',2.912+dx,y+dy,1.805,.24,.24,.31,dark)
  rod('Pool chain',(2.912+dx*.74,y,4.45),(2.912+dx*.74,y,5.28),.017,steel)
 for dx in [-1.414,0,1.414]:
  for dy in [-.761,.761]:disk('Pockets',2.912+dx,y+dy,2.408,.074,.026,frame)
 for k in range(5):
  for j in range(k+1):ball(3.26+.066*k,y+.076*(j-k*.5),2.437,.037,[wine,ochre,white,navy,teal][(j+k)%5])
 ball(2.1,y+.143,2.437,.037,white)
 rod('Cue',(1.57,y-.67,2.427),(3.19,y-.32,2.427),.017,wood)
 B('Pool diffuser',2.912,y,4.119,2.27,.52,.042,light)
for dx in [-.79,.79]:
 for dy in [-1.27,1.27]:B('Table legs',9.312+dx,6+dy,1.94,.067,.061,.6,steel)
 B('Boundary',9.312+dx,6,2.293,.026,2.95,.012,linen)
B('Center',9.312,6,2.294,.015,2.95,.012,linen)
for t in [-1,1]:
 disk('Paddle',9.31+t*.37,6+.91*t,2.319,.133,.04,coral)
 B('Paddle grip',9.31+t*.37,6+1.096*t,2.321,.074,.22,.045,dark)
B('TV console',11.876,13,2.18,.41,2.63,1.07,wood)
B('Display',11.884,13,3.571,.028,2.15,1.24,teal)
label('HOME    21     /     17    AWAY',11.85,13,3.54,.12,linen,-pi/2)
B('Sofa back',8,13,2.46,.29,1.26,.75,navy)
gallery(2.8,15.87,2.85)
# Music and reading lounge
for xx in [-19.87,-18.46]:
 for yy in [29.14,30.47]:B('Piano legs',xx,yy,1.86,.13,.14,.48,dark)
for xx in [-19.88,-19.12]:
 for yy in [27.61,27.89]:B('Bench feet',xx,yy,1.806,.098,.093,.32,dark)
B('Fallboard',-19.15,28.982,2.828,1.656,.097,.234,frame)
B('Piano lid',-19.15,29.785,2.97,1.762,1.703,.073,dark)
B('Hinge',-19.15,28.916,2.953,1.662,.031,.032,gold)
B('Music rest',-19.15,29.21,3.155,.716,.05,.422,dark)
for t in [-1,1]:
 B('Score',-19.15+.161*t,29.177,3.152,.311,.02,.377,linen)
 for k in range(17):B('Score lines',-19.15+.161*t,29.159,3.028+.0155*k,.257,.008,.004,frame)
for k in [-1,0,1]:B('Pedals',-19.15+k*.101,29.061,1.768,.042,.292,.045,gold)
B('Keyboard',-19.15,28.835,2.626,1.64,.31,.103,linen)
for k in range(51):
 xx=-19.934+.031*k
 B('Key seams',xx,28.835,2.681,.003,.303,.006,frame)
 if k%7 in (0,1,3,4,5):B('Accidentals',xx,28.9,2.71,.021,.174,.055,frame)
for xx in [-13.6,-10.94]:
 for yy in [24.34,25.34]:B('Coffee table feet',xx,yy,1.886,.078,.076,.51,steel)
for yy in [22.5,27.5]:
 B('Plinth',-15.75,yy,1.78,2.35,.85,.24,dark)
for x,y,m in [(-10,29,teal),(-2.5,28.9,blue),(5.1,28.69,wine),(11.64,28.69,linen),(-7.55,22,navy),(8.99,22,teal)]:
 lounge(x,y,m)
for x in [-16,-10,1,8]:library(x,19.422,3.37)
for k in range(3):
 x=-2.81+k*1.73
 B('Display oak',x,20.38,2.765,1.69,.57,2.21,dark)
 B('Display felt',x,20.674,2.81,1.572,.044,1.876,navy)
 for zz in [1.93,2.65,3.42]:
  B('Shelves',x,20.881,zz,1.628,.479,.045,wood)
  for dx in [-.485,0,.485]:
   disk('Plaque',x+dx,20.854,zz+.069,.131,.095,frame)
   disk('Stem',x+dx,20.854,zz+.186,.033,.164,gold)
   for j in range(7):disk('Cup',x+dx,20.854,zz+.251+j*.024,.061+.012*j,.026,gold)
 for z in [2.604,3.37,3.829]:B('Case lighting',x,21.027,z,1.51,.057,.021,light)
 for t in [-1,1]:B('Case return',x+t*.82,20.867,2.862,.048,.588,2.042,wood)
 B('Showcase glass',x,21.141,2.881,1.645,.025,1.963,glass)
 B('Showcase cap',x,20.775,3.877,1.676,.837,.095,wood)
B('Club banner',-1.08,20.982,4.168,5.146,.088,.526,navy)
label('HALBERDIER   CLUB',-1.08,21.049,4.184,.279,gold,pi)
for x in [-14,-8,-2,4,10]:dining(x,17.654,blue)
for x in [-15.9,-6.63,2.96,12]:
 plant(x,32.75)
for x in [-12.4,-3.26,5.67]:
 B('Rib',x,26.8,5.133,.22,13.97,.218,wood)
for x in [-14,-9.5,-5,-.5,4,8.5]:
 pendant(x,31.9,.92,.369)
# Shared laundry, technology and kitchen in the Wiley link
storey('Laundry',1.65,3.82)
origin(18.13,35.4)

for k in range(5):
 x=-38.17+.89*k
 B('Washer',x,-43.12,2.18,.86,.88,1.06,white)
 B('Controls',x,-43.579,2.548,.792,.05,.193,steel)
 B('Status',x,-43.619,2.546,.39,.026,.106,teal)
 for dep,rad,m in [(.586,.313,steel),(.628,.246,vision)]:
  rod('Drum',(x,-43-dep,2.087),(x,-43-dep-.039,2.087),rad,m,i,28)
 B('Dryer',x,-43.12,3.269,.86,.88,1.072,cream)
 rod('Dryer door',(x,-43.58,3.25),(x,-43.63,3.25),.282,frame,i,24)

block('Laundry sign',-38.59,-34.22,-43.616,-43.48,3.8,4.31,navy)
label('LAUNDRY',-36.45,-43.67,4.08,.26,linen)
for x in [-38.17+.89*k for k in range(5)]:
 B('Dryer controls',x,-43.59,3.643,.739,.048,.123,steel)
 for dx in [-.27,.27]:rod('Dryer dial',(x+dx,-43.62,3.64),(x+dx,-43.679,3.64),.045,frame)
 B('Pull',x+.301,-43.675,3.236,.043,.067,.254,steel)

for (lev,part,material),(pts,polys) in batch.items():
 if lev=='Laundry':pts[:]=[(x+18.13,y+35.4,z) for x,y,z in pts]
origin(0,0)
table(-18.36,-11.116,2.81,1.21,stone)
for k in range(4):B('Folded linen',-18.77,-11.09,2.512+k*.084,.756,.582,.081,[linen,teal][k%2])
storey('Study',1.65,3.68)
block('Wiley infill',-47.76,-33.74,-42.72,-42.54,4.428,5.47,ash)
wall('x',-46.64,-39.2,-33.94,[],cream)
library(-36.91,-46.898,3.68)
for x in [-37.93,-35.35]:table(x,-44.2,1.72,.821);chair(x,-44.886,pi,blue);study(x,-44.2,2.467)
wall('x',-49.512,-47.52,-41.51,[],cream)
seminar(-44.495,-52.04,2,2,True)
view((19,86,4.8),(16,55,5.36),30)
view((6,62,3.1),(-3,34,3.2),24)
view((17,39,2),(21.1,28.3,2.7),27)
view((66,24,6),(40,12,5),30)
view((-66,-64,12),(-38,-39,4.25),30)
view((9,-44,8),(-1,-13,3.23),26)
view((-28,17,6),(-25,-5,4.3),18)
view((-6,57,99),(-4,7,0),26)
view((35.35,2.15,3.16),(39.5,2.15,2.85),18)
view((34,1,3.2),(34,16,2.65),22)
view((35.76,11.67,3.19),(40.7,10.77,3.33),18)
view((39.44,1.61,3.32),(35.38,2.47,2.72),18)
view((39.89,11.74,6.04),(36.9,9.11,5.9),17)
view((32.59,9.62,3.24),(28.92,10.71,2.82),18)
view((-20.79,-11.61,3.26),(-18.02,-7.83,2.97),21)
view((-13.3,.21,3.03),(-11.84,5.56,3.69),18)
view((-.64,1.55,3.21),(5.86,8.16,2.75),20)
view((-14.1,22.24,3.15),(-1.95,31.21,2.95),23)
view((-16.26,26.52,3.05),(-19.1,29.59,2.56),28)
view((-2.58,-9.68,3.22),(-8.5,-6.49,2.81),22)
view((11.6,31.85,3.05),(-3.9,27.6,2.85),24)
view((-40.88,-52.6,3.18),(-45.45,-50.05,2.86),21)
view((22,23.47,3.14),(20.7,28.26,3.05),19)
view((27.55,73.5,2.14),(32.33,64.2,4.44),32)
view((-53.5,59,2.03),(-47.56,54.85,4.69),18)
view((-29.24,24.14,3.22),(-19,27.11,3.37),19)
view((9.12,-7.96,3.36),(11.24,-10.57,2.97),19)
view((38.72,2.99,3.07),(39.72,3.44,2.8),23)
view((-8.2,6.81,3.31),(-13.36,11.61,2.96),21)
view((17.8,9.3,5.22),(26.97,13,4.62),17)
view((-.41,25.22,3.13),(-1.08,20.85,3.07),25)
view((-29,82,4.6),(-39,60,5.6),29)
view((26.07,27.54,3.19),(25.01,23.13,2.97),23)
view((39.79,9.19,3.34),(36.87,9.57,4.13),20)
view((-7.43,42.6,2.38),(-3,34.14,3.55),23)
view((38.61,2.03,3.03),(36.05,2.09,2.75),21)
view((24.44,41.82,26.4),(-1.8,23,5.8),31)
view((46.65,-67.56,4.7),(33.9,-43.4,5.29),38)
view((-74.8,-13.01,7.5),(-45.86,4.12,4.67),24)
view((-23.49,38.67,3.04),(-27.15,27.5,3.08),25)
view((34,43.13,3.12),(35.01,51.57,3.09),22)
view((-40.55,60.74,6.13),(-40.55,64.22,5.8),21)
view((35.33,2.18,5.96),(38.4,2.08,5.78),18)
view((35.37,14.53,3.18),(38.1,15.03,2.84),18)
view((14.86,-11.28,3.14),(10.2,-12.82,2.94),19)
view((-34.62,-45.55,3.13),(-38,-44.25,2.78),20)
# Parent modular geometry with identity transforms and keep the working origin at grade.
root=bpy.data.objects.new('AssetRoot',None);asset.objects.link(root)
root['building_id']='tarkington_hall'
root['source_revision']='704f74b'
root['reference']='research/second_pass/buildings/tarkington_hall/README.md'
for ob in list(asset.all_objects):
 if ob!=root:ob.parent=root
for (lev,name,m),(vs,fs) in batch.items():
 ob=mesh(f'Tarkington {lev} {name} {m.name}',vs,fs,m,i)
 ob.parent=root
 if name in ('Tabletop','Desk','Chairs','Upholstery','Duvet','Pillow','Cocktail table','Headboard','Vanity','Throw','Armrests','Return counter','Closet','Sofa back','Shade','Planter','Plinth','Bench feet','Coping'):
  mod=ob.modifiers.new('Soft edges','BEVEL')
  mod.width=.062 if name in ('Pillow','Duvet') else .018
  mod.segments=3
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(Path(dst).resolve()),compress=True,relative_remap=False)
Path(dst).with_suffix('.views.json').write_text(json.dumps(views))
