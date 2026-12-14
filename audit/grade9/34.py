origin(0,0)
storey('171 waiting area',.08,2.95)
# The room is darker than the cream corridor at the north threshold.
tiles=[]
for j in range(5):
 vct=mat('Mottled vinyl '+str(j),(.19+j*.018,.16+j*.016,.124+j*.014),.29)
 n=vct.node_tree.nodes;link=vct.node_tree.links.new
 tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=21
 link(n.new('ShaderNodeNewGeometry').outputs['Position'],tex.inputs['Vector'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.002
 link(tex.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],n.get('Principled BSDF').inputs['Normal'])
 tiles.append(vct)
for j in range(9):
 for k in range(12):
  l=8.56+.305*j;b=-.569+.305*k
  rect('VCT',l,min(l+.303,11.14),b,min(b+.303,3.03),.084,.007,tiles[(j*j+3*k+j*k)%5])
B('Room notice',9.878,-.723,1.561,.345,.035,.221,white)
label('171',9.878,-.745,1.607,.062,navy)
for j in range(4):B('Notice text',9.878,-.746,1.55-j*.018,.218-j*.016,.008,.005,frame)
# Furnish the enclosed west and north rooms with illustrative casework.
for x,y in [(-17.44,-.165),(-17.44,5.68),(6.6,12.05),(11.93,12.05)]:
 B('Base cupboard',x,y-.41,.519,1.68,.783,.868,cream)
 B('Worktop',x,y-.426,.977,1.76,.863,.071,frame)
 for s in (-1,1):
  B('Door',x+s*.397,y-.819,.548,.762,.038,.746,teal)
  B('Pull',x+s*.172,y-.858,.815,.19,.046,.031,steel)
  B('Enclosure stile',x+s*.775,y-.41,1.613,.118,.792,1.21,white)
 B('Recess',x,y-.037,1.612,1.49,.066,1.2,stone)
 B('Upper housing',x,y-.406,2.38,1.68,.807,.416,cream)
 B('Vision panel',x,y-.779,1.937,1.44,.032,.464,glass)
 B('Sash rail',x,y-.807,1.703,1.487,.048,.043,steel)
 B('Task lens',x,y-.412,2.153,1.32,.37,.035,light)
 B('Upper trim',x,y-.41,2.718,.48,.44,.27,steel)
for x,y in [(-17.42,-3.67),(6.58,9.85),(11.8,9.88),(14.37,9.88)]:
 table(x,y,1.86,.805,stone);study(x+.27,y,.897);chair(x+.18,y-.711,pi,teal)
 books(x-.528,y,.897)
for x in (1.6,4.3,7.1,9.83,12.64):
 for y in [2.58,6.31]:
  if x==9.83:continue
  table(x,y,1.813,.709,wood);chair(x,y-.8,pi,navy)
  study(x-.33,y,.897);books(x+.536,y,.897)
storey('Seminar and research rooms',3.3,3.83)
for x,y in [(17,3.59),(17,-2.85),(-16.71,3.2),(-16.71,9.1)]:
 for dy in (-1.1,1.1):
  table(x,y+dy,2.153,.883,wood)
  for u in (-.58,.58):
   chair(x+u,y+dy-.757,pi,navy)
   study(x+u,y+dy,4.117)
for ob in list(asset.all_objects):
 if ob.name.startswith('F3 copy centre'):
  for (x,y,z),w,d,ang in faces(ob):
   if abs(z-8.55)<.022 and 1.18<w<1.28:study(x-.195,y,z);books(x+.343,y+.05,z)
storey('Third floor break room',7.8,2.66)
table(6.14,3.56,1.59,.835,wood)
for x in (5.73,6.55):
 for s in (-1,1):chair(x,3.56+.714*s,0 if s>0 else pi,coral)
disk('Ceramic bowl',6.14,3.56,8.674,.153,.115,cream,i)
# Original stylized interpretation of the eye and floral themes on the opposing walls.
for ob in list(asset.all_objects):
 if 'wall abstract mural' in ob.name:remove(ob)
plum=mat('Aubergine',(.119,.022,.127));blush=mat('Rose',(.64,.124,.316));umber=mat('Umber paint',(.27,.113,.066))
for s,x,y,w in [(1,5.149,5.713,5.142),(-1,4.629,1.285,6.18)]:
 B('Mural ground',x,y,9.07,w,.006,2.335,plum if s<0 else dark)
 def paint(coords,depth,m):
  vs=[(x+u*s,y-s*depth,z) for u,z in coords]
  mesh('Lounge painted detail',vs,[tuple(range(len(vs)))],m,i)
 def oval(u,z,r,h,depth,m,t=0):
  paint([(u+r*cos(a1)*cos(t)-h*sin(a1)*sin(t),z+h*sin(a1)*cos(t)+r*cos(a1)*sin(t)) for a1 in [j*pi/20 for j in range(40)]],depth,m)
 oval(0,9.095,1.91,1.137,.006,umber)
 for side in (-1,1):
  u=side*.846
  for scale,depth,m in [(1,.008,frame),(.84,.009,linen)]:
   paint([(u+scale*.648*cos(t),9.27+scale*.268*sin(t)**3+side*.105*cos(t)) for t in [j*pi/24 for j in range(48)]],depth,m)
  for r,depth,m in [(.21,.011,dark),(.129,.012,frame),(.042,.013,white)]:oval(u-.057*(m==white),9.27+.071*(m==white),r,r,depth,m)
  for j in range(8):
   oval(u+side*.072*j,9.786-.005*j*j,.253,.083-.006*j,.014,frame,-side*j*.049)
  for j in range(5):oval(side*(w/2-.436),8.28+j*.307,.408,.124,.015+j*.001,jade if j%2 else pine,side*(.65 if j%2 else -.61))
 for u,z in [(-1.35,8.45),(1.15,8.44),(-.04,8.43)]:
  for k in range(8):
   t=k*pi/4
   oval(u+.265*cos(t),z+.192*sin(t),.311,.139,.021+.001*k,[wine,coral,ochre] [k%3] if s>0 else [plum,blush,wine][k%3],t)
  oval(u,z,.16,.136,.034,gold)
for x,y,z,w in [(9.8,1,2.53,69),(4.25,3.48,9.96,115),(10,9.76,6.38,437),(16.82,4,6.26,275),(17,-3,6.25,238),(-17.4,-3,2.57,93),(6.52,10,2.57,109),(12.83,10.3,2.57,188),(-17.4,3.53,2.51,94),(-17,3,6.32,211),(-16.7,9,6.31,246)]+[(x,y,2.46,64)for x in (1.6,4.3,7.1,12.64) for y in (1.1,4.8)]:
 bulb=bpy.data.lights.new('Ceiling wash','POINT');bulb.energy=w;bulb.shadow_soft_size=.925;bulb.color=(1,.95,.885)
 ob=bpy.data.objects.new('Pendant diffuser Peirce',bulb);i.objects.link(ob);ob.location=(x,y,z);ob.visible_glossy=False
view((34,-31,4),(2,-1,5),30)
view((8.97,-1.31,1.55),(9.60,3.18,1.55),19)
view((5.18,11.45,5.1),(15,8.82,4.39),22)
view((5.25,1.84,9.32),(4.48,5.72,9.03),22)
view((6.85,5.36,9.30),(4.02,1.27,9.10),23)
view((-.77,9.53,1.44),(-.46,11.81,2.17),20)
view((-18.59,-5.42,1.61),(-17.35,-.72,1.43),21)
view((9.41,9.1,1.62),(12.83,11,1.41),19)
view((15.36,1.14,4.96),(17.84,5,4.21),20)
view((3.47,.17,1.61),(4.61,2.64,1.12),21)
level='277 lecture equipment'
B('Projector drop',10.68,9.24,6.618,.07,.07,.673,steel)
B('Projector housing',10.68,9.24,6.237,.518,.462,.189,cream)
rod('Projector lens',(10.78,9.07,6.232),(10.78,8.955,6.232),.068,frame,i)
for j in range(8):B('Exhaust slots',10.479+.02*j,9.005,6.236,.012,.02,.074,frame)
B('Projection case',10.67,6.979,5.996,3.567,.161,.144,frame)
B('Screen',10.67,6.973,5.127,3.385,.026,1.594,white)
B('Weighted bar',10.67,6.966,4.326,3.423,.062,.037,frame)
for j in range(3):B('Dry erase markers',8.424+j*.165,6.914,4.241,.127,.048,.018,[teal,frame,wine][j])
for x,y,z in [(-17.42,-.165,.08),(-17.42,5.68,.08),(6.6,12.05,.08),(11.93,12.05,.08)]:
 B('Control panel',x+.759,y-.819,z+1.65,.101,.021,.372,frame)
 for k in range(4):B('Indicator',x+.76,y-.835,z+1.76-k*.058,.057,.015,.03,[jade,gold,linen,coral][k])
for x in (1.6,4.3,7.1,12.64):art(x,2.991,1.875,1.575,1.033)
view((9.43,-1.58,1.62),(9.65,2.95,1.42),22)
