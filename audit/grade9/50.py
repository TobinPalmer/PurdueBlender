# Local axes follow the surveyed southwest face, V1 towards V0.
origin(-176.384,226.407,-50.795)
level='JNSN'
iron=mat('Scholer ironspot',(.25,.069,.035));masonry(iron)
# Correct bond spacing on the 50.795-degree campus grid.
nodes=iron.node_tree.nodes
split=next(n for n in nodes if n.type=='SEPXYZ')
rot=nodes.new('ShaderNodeVectorRotate');rot.rotation_type='Z_AXIS'
rot.inputs['Angle'].default_value=math.radians(50.795)
iron.node_tree.links.new(next(n for n in nodes if n.type=='NEW_GEOMETRY').outputs['Position'],rot.inputs[0])
iron.node_tree.links.new(rot.outputs[0],split.inputs[0])
precast=mat('Warm exposed aggregate',(.655,.631,.553))
tree=precast.node_tree
noise=tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=138
geo=tree.nodes.new('ShaderNodeNewGeometry');tree.links.new(geo.outputs['Position'],noise.inputs[0])
bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.25;bump.inputs['Distance'].default_value=.004
tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs[0],tree.nodes['Principled BSDF'].inputs['Normal'])
for ob in list(asset.all_objects):
 if ob.type!='MESH':continue
 n=ob.name
 if 'Cast urn' in n or 'Botanical' in n:remove(ob);continue
 if n.startswith(('JNSN ground brick','JNSN L1','JNSN entry meeting')):
  l,r,b,t,z,h=boxbounds(ob);cx=(l+r)/2;cy=(b+t)/2
  if (1.19<cx<1.72 and .66<cy<7.9) or (30.61<cx<31.18 and 20.4<cy<27.67):
   remove(ob);continue
 if n in ['JNSN raised brick core.004','JNSN raised brick core.002','JNSN ground brick.087'] or 'Vestibule pilaster' in n or 'Vestibule sconce' in n or 'Vestibule cornice' in n or 'Mechanical plinth' in n or 'Air handler' in n or 'Fan rim' in n or 'Fan grate' in n or ' Vent ' in n or 'JNSN surveyed roof equipment' in n or 'soldier belt' in n:
  remove(ob);continue
 if any(k in n for k in ['raised brick core','ground brick','arcade corner pier']):ob.active_material=iron
 if 'exposed aggregate upper wall' in n or 'projecting fin' in n:
  ob.active_material=precast;soften(ob,.012)
 if 'L1 vision' in n or 'recessed upper glazing' in n or 'brick core window' in n:ob.active_material=vision
 if 'bed cover' in n:ob.active_material=linen
 if 'faculty desk' in n and 'leg' not in n:soften(ob)
# Hand-laid soldier courses at both brick cores
def belt(axis,p,l,r):
 count=round((r-l)/.079)
 for k in range(count):
  u=l+(k+.5)*(r-l)/count
  B('Soldier',*((p,u) if axis=='y' else (u,p)),3,.045 if axis=='y' else .073,.073 if axis=='y' else .045,.287,darkred if k%4 else brown)
darkred=mat('Fired clay',(.26,.059,.033));brown=mat('Kiln variation',(.198,.051,.026))
for p,l,r in [(-2.556,7.9,24.935),(35.019,3.387,20.376)]:belt('y',p,l,r)
for p,l,r in [(7.884,-2.535,0),(24.949,-2.545,3),(3.371,29.32,35.005),(20.391,32.386,35)]:belt('x',p,l,r)
def sidewall(x,l,r,z,top,holes):
 prev=l
 for u,w,sill,head,kind in holes:
  block('Masonry',x-.36,x,prev,u-w/2,z,top,iron)
  block('Sill panel',x-.36,x-.033,u-w/2,u+w/2,z,sill,iron)
  block('Lintel',x-.36,x,u-w/2,u+w/2,head,top,iron)
  B('Window',x-.13,u,(sill+head)/2,.043,w,head-sill,vision)
  for t in [-1,1]:
   B('Bronze jamb',x-.108,u+t*(w/2-.023),(sill+head)/2,.13,.046,head-sill,frame)
  for zz in [sill,head]:B('Rail',x-.107,u,zz,.13,w,.056,frame)
  if kind!='door':B('Drip',x-.042,u,sill-.031,.236,w+.064,.052,stone)
  if kind=='door':
   B('Meeting stile',x-.067,u,1.17,.131,.092,2.31,frame)
   for t in [-1,1]:B('Pull',x+.044,u+t*.152,1.23,.049,.043,.635,silver)
   B('Service lintel',x+.031,u,2.59,.21,3.22,.39,stone)
  prev=u+w/2
 block('Masonry',x-.36,x,prev,r,z,top,iron)
sidewall(35.005,3.387,20.375,0,3.15,[(u,.35,.75,2.85,'slit') for u in [5.196,5.869,6.542]]+[(10.995,2.36,.03,2.37,'door')])
sidewall(35.005,3.387,20.375,3.15,8.95,[(5.791,1,4.95,5.83,'small')])
for y in [8.89,14.39]:B('Expansion joint',35.008,y,4.49,.019,.028,8.89,frame)
for y in [9.12,12.78]:
 B('Wall pack',35.122,y,2.53,.226,.342,.31,frame)
 B('Diffuser',35.13,y,2.37,.21,.313,.048,light)
for x,y,w,h in [(38.098,10.99,.225,5.206),(36.534,8.49,3.084,.223),(35.68,13.49,1.35,.225)]:
 B('Court enclosure',x,y,.919,w,h,1.838,iron)
 B('Coping',x,y,1.886,w+.081,h+.079,.103,precast)
block('Apron',35,38,8.55,13.46,0,.044,stone)
B('Wall plaque',35.055,18.74,1.77,.111,.778,.413,stone)
label('JNSN',35.125,18.74,1.772,.17,frame,pi/2)
for l,r in [(-2.544,-1.17),(.48,2.997)]:block('North cheek',l,r,24.575,24.936,3.15,8.95,iron)
for lo,hi in [(3.15,4.95),(5.83,8.95)]:block('North cheek',-1.17,.48,24.575,24.936,lo,hi,iron)
B('North stair glass',-.345,24.816,5.39,1.65,.05,.88,vision)
for t in [-1,1]:
 B('Bronze jamb',-.345+t*.802,24.836,5.39,.045,.1,.88,frame)
 B('Bronze head',-.345,24.836,5.39+t*.427,1.65,.1,.053,frame)
# Punched entry soffits and door hardware
for x,y,sig in [(3.16,4.34,-1),(29.219,24.05,1)]:
 lo,hi=(.635,7.9) if sig<0 else (20.376,27.68)
 for ya,yb in [(lo,y-1.725),(y+1.725,hi)]:
  B('Recessed entry wall',x-sig*.148,(ya+yb)/2,1.575,.297,yb-ya,3.15,iron)
 B('Entry head',x-sig*.151,y,2.806,.302,3.45,.688,iron)
 B('Vestibule glass',x,y,1.247,.026,3.45,2.453,glass)
 for dy in [-1.69,0,1.69]:B('Portal edge',x,y+dy,1.242,.129,.064,2.46,frame)
 for z in [.064,2.105,2.43]:B('Portal transom',x,y,z,.147,3.43,.067,frame)
 B('Kickplate',x+sig*.05,y,.145,.059,1.81,.227,steel)
 for t in [-1,1]:
  B('Portal stile',x+sig*.055,y+t*.92,1.195,.17,.072,2.39,frame)
  B('Bronze pull',x+sig*.194,y+t*.138,1.16,.038,.038,.784,gold)
  for z in [.82,1.47]:B('Return',x+sig*.108,y+t*.138,z,.173,.036,.036,gold)
  disk('Downlight',x+sig*1.33,y+t*.87,3.104,.162,.065,light)
 B('Entry sign',x+sig*.092,y,2.625,.11,3.284,.414,frame)
 label('JOHNSON  HALL',x+sig*.167,y,2.62,.221,linen,sig*pi/2)
 B('Mat',x+sig*.904,y,.033,1.61,2.41,.035,navy)
# Dossier roof equipment in campus coordinates
def at(x,y):return tuple(local((x,y,0))[:2])
x,y=at(-149.2,212.3)
B('Curb',x,y,8.268,1.88,3.28,.264,frame)
B('Ventilation unit',x,y,8.702,1.8,3.2,.604,steel)
for k in range(19):B('Ribbed lid',x,y-1.49+.165*k,9.023,1.818,.062,.055,silver)
for k in range(7):B('Louvers',x+.91,y,8.46+k*.074,.06,2.94,.035,frame)
for xx,yy,r,h in [(-151.2,212.4,.45,9.1),(-147.5,211.6,.12,8.75),(-153.6,238.5,.107,8.75)]:
 x,y=at(xx,yy);disk('Collar',x,y,8.2,r*1.1,.138,frame)
 disk('Vent',x,y,(8.2+h)/2,r*.68,h-8.2,steel)
 for k in range(4):disk('Cap',x,y,h-.105+k*.029,r*(1-k*.12),.032,silver)
for x in [5.91,15.99,26.17]:
 for y in [6.18,22.13]:
  B('Flashing',x,y,8.143,.85,.85,.014,steel)
  disk('Drain',x,y,8.174,.221,.052,frame)
  for k in range(7):B('Strainer',x,y,8.211,.424,.018,.016,silver,k*pi/7)
for x in [-2,2,8,12,18]:
 for k in range(19):
  for t in [-1,1]:leafball(x-1.45+k*.161,-.87+t*.119,.676+.08*sin(k*1.3),.238,[moss,pine,jade][(k+t)%3])
# Clinical spaces, rolling equipment and headwall displays
for x,y in [(-2.33,20.34),(-2.33,14.16),(5.11,22.62),(12.08,22.62),(16.28,22.62)]:
 for k in range(3):
  label(['70','98','19'][k],x+1.318,y+.312,2.139-.123*k,.076,[jade,ochre,linen][k],pi)
  for j in range(23):
   z=2.126-k*.12+.043*sin(j*.76+k)
   B('Waveform',x+.804+j*.018,y+.307,z,.019,.008,.011,[jade,ochre,linen][k])
 for dx in [.48,1.36,2.09]:
  rod('Lead',(x+dx,y+.267,1.34),(x+dx+.065,y+.35,.842),.009,frame)
  rod('Lead',(x+dx+.065,y+.35,.842),(x+dx+.21,y+.302,.771),.009,frame)
 for j in range(5):
  B('Casework reveal',x+.36+j*.497,y+.127,1.276,.01,.012,1.42,dark)
 for j in range(7):
  B('Privacy hem',x+2.376,y+3.265,.546+.027*j,.104,.549,.012,linen)
 xx=x+1.931;yy=y+1.11
 disk('IV pole',xx,yy,1.094,.018,2.04,steel)
 for j in range(5):
  ang=j*2*pi/5
  u=xx+.224*cos(ang);v=yy+.224*sin(ang)
  rod('Caster base',(xx,yy,.203),(u,v,.137),.022,steel)
  disk('Caster',u,v,.091,.043,.076,frame)
 B('Hook',xx,yy,2.079,.398,.037,.032,silver)
 B('Pouch',xx+.151,yy,1.912,.126,.068,.277,linen)
 B('Tape',xx+.151,yy+.036,1.941,.107,.009,.049,teal)
 rod('Line',(xx+.151,yy,1.785),(xx+.04,yy,1.14),.005,steel)
 for k in range(4):B('Folded blanket',x+.96,y+3.746,.807+.031*k,.91,.328,.032,blue if k!=2 else linen)
for x in [21.4,24.47]:
 for k in [-1,1]:
  B('Screen bar',x+k*.702,17.764,1.71,.036,.015,.735,teal)
  study(x+k*.236,15.94+.59*k,.819,pi/2*k)
 for k in range(5):B('Handouts',x+.261,16.05,.826+.009*k,.306,.241,.009,linen,.09*k)
 B('Camera',x,17.757,2.216,.214,.155,.077,frame)
 rod('Lens',(x,17.69,2.21),(x,17.64,2.21),.029,vision)
for k in range(10):
 x=6.2+2.14*k
 for y,t in [(1.95,1),(21.16,-1)]:
  for j in range(5):B('Faculty binders',x+.54,y+.27*t,4.381+j*.028,.282,.19,.026,[teal,navy,wine,white,blue][j])
  B('Reading lamp',x-.581,y,4.51,.03,.03,.54,gold)
  B('Lamp shade',x-.581,y,4.799,.301,.165,.112,teal)
  B('Lamp lens',x-.581,y,4.74,.254,.142,.016,light)
for x in [-1,1.34]:
 for t in [-1,1]:
  u=x+.32*t
  for k in range(5):
   B('Console menu',u-.07,19.738,1.29-k*.048,.29-.022*k,.009,.013,white)
   B('Channel',u+.154,19.735,1.29-k*.048,.073,.009,.016,ochre if not k else jade)
for x in [21.4,24.47]:
 B('AV bezel',x,17.74,1.72,1.422,.035,.824,navy)
 label('SIMULATION REVIEW',x,17.71,1.982,.103,linen)
 for k in range(6):
  B('Session plot',x-.49+k*.087,17.702,1.49+.034*k,.059,.018,.13+.068*k,teal if k%2 else ochre)
  B('Display line',x+.254,17.702,1.837-.07*k,.575-.053*(k%3),.018,.016,linen)
for x in [6.2+j*2.14 for j in range(10)]:
 B('Screen content',x,2.032,4.512,.46,.012,.267,navy)
 for j in range(5):B('Notes',x,2.045,4.59-.038*j,.349-.026*j,.015,.011,white)
view((34,-27,5),(18,3,4.28),32)
view((50,-4,4),(31,8,4.08),26)
view((-9,-6,2.2),(2.41,4,1.96),29)
view((43,17,3.7),(34,10.12,2.83),23)
view((19,4,51),(16,14,0),33)
view((1.48,24.21,1.62),(-1.34,20.74,1.338),20)
view((13.96,25.81,1.51),(13.21,22.81,1.51),18)
view((21.38,13.89,1.61),(21.4,17.7,1.43),20)
view((26.53,23.03,1.65),(24.12,25.51,1.08),21)
view((6.15,5.16,5.1),(6.25,1.92,4.59),20)
view((-1.41,18.52,1.67),(-.33,20.1,1.37),18)
# Close the exposed core sides behind the recessed portals.
for x,y,sg in [(3.16,7.892,-1),(29.219,20.386,1)]:
 B('Portal return',x+sg*1.61,y,1.571,3.26,.273,3.142,iron)
 B('Return lamp',x+sg*1.47,y+sg*.19,2.15,.36,.121,.47,frame)
 B('Lens',x+sg*1.47,y+sg*.259,2.15,.284,.029,.381,light)
 B('Soffit liner',x+sg*1.569,y+sg*3.73,3.125,3.14,7.28,.043,precast)
for x,y,sg in [(3.17,4.34,-1),(29.21,24.05,1)]:
 for j in [-1,1]:
  B('Sidelight bar',x+sg*.074,y+j*1.31,.91,.129,.761,.057,frame)
  B('Sidelight rail',x+sg*.074,y+j*1.31,1.94,.129,.761,.047,frame)
view((-4.82,3.42,1.62),(3.14,4.39,1.68),29)
view((40.14,26.21,2.36),(29.16,24.04,1.74),31)
