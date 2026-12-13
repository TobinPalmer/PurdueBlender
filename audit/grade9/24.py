import bmesh
origin(0,0)
level='Concourse'
def cut(name,limits):
 ob=bpy.data.objects.get('PSYC_'+name)
 if not ob:return
 bm=bmesh.new();bm.from_mesh(ob.data)
 for j,(lo,hi) in enumerate(zip(limits[::2],limits[1::2])):
  for v in [lo,hi]:
   norm=Vector((0,0,0));norm[j]=1
   bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=norm*v,plane_no=norm,dist=.00001)
 for f in list(bm.faces):
  if all(l<a<r for a,l,r in zip(f.calc_center_median(),limits[::2],limits[1::2])):bm.faces.remove(f)
 bm.to_mesh(ob.data);bm.free()
cut('Base_F1_Walls',(-9.795,-6.205,22.94,24.58,.145,2.394))
for n in ['Base_F1_Walls','Stem_F1_Walls','Base_Upper_Walls','Stem_Upper_Walls','Base_Upper_Stone','Base_Upper_Joint']:
 cut(n,(-9.28,-6.99,-3.88,-2.88,.14,11.78))
for n in ['Base_F1_Walls','WestWing_Walls']:cut(n,(-13.54,-12.4,-1.26,1.26,.14,2.48))
cut('Stem_F1_Walls',(-14,-2.62,-21.64,-16.35,.144,2.489))
for n in ['NE_Strip_Walls','Base_Upper_Walls','Base_F1_Walls','F4_Walls']:
 cut(n,(27.68,32.1,16.892,18.766,.14,15.24))
for ob in list(asset.all_objects):
 if ob.name in ['PSYC_VestW_Walls','PSYC_VestE_Walls','PSYC_VestW_Frame','PSYC_VestE_Frame','PSYC_VestW_Glass','PSYC_VestE_Glass','PSYC_MainN_DoorLettering','PSYC_MainN_DoorSlash','PSYC_InnerEntry_S0']:remove(ob)
 elif ob.name in ['PSYC_Base_F1_Frame','PSYC_Base_F1_Glass']:cut(ob.name[5:],(-10,-6,23.15,23.74,-.1,2.47))
masonry(brick)
for ob in asset.all_objects:
 if ob.name.endswith(('_Sealant','_Joint')):ob.data.materials[0]=mat('Sealant gray',(.21,.181,.157))
pre=bpy.data.materials.get('PSYC_SP_Precast')
if pre:
 nt=pre.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=165
 ramp=nt.nodes.new('ShaderNodeValToRGB')
 ramp.color_ramp.elements[0].color=(.283,.241,.197,1);ramp.color_ramp.elements[1].color=(.71,.63,.519,1)
 coord=nt.nodes.new('ShaderNodeTexCoord')
 for u,v in [(coord.outputs['Object'],noise.inputs['Vector']),(noise.outputs[0],ramp.inputs[0]),(ramp.outputs[0],bs.inputs['Base Color'])]:nt.links.new(u,v)
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.006
 nt.links.new(noise.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
bronze=mat('Storefront bronze',(.047,.031,.021),.28,.44)
def doors(x,y,ang,w=1.96,h=2.39):
 def part(u,v,z,b,d,t,m):
  B('Door',x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang),z,b,d,t,m,ang)
 for k in [-1,1]:
  part(k*w*.25,0,(h+.15)/2,w*.5-.062,.02,h-.15,glass)
  for u in [.035,w*.5-.037]:part(k*u,0,(h+.15)/2,.069,.109,h-.15,bronze)
  for z,b in [(.233,.163),(2.138,.088),(h-.04,.077)]:part(k*w*.25,0,z,w/2,.11,b,bronze)
  part(k*.147,-.135,1.29,.037,.036,.625,steel)
  for z in [1.015,1.559]:part(k*.147,-.086,z,.041,.133,.039,steel)
  part(k*w*.25,.082,1.12,w*.47,.037,.042,steel)
for y in [23.395,21.183]:
 doors(-7.213,y,pi)
 B('Sidelight',-9.001,y,1.267,1.629,.029,2.224,glass)
 for x in [-9.779,-8.226]:B('Mullion',x,y,1.272,.069,.094,2.261,bronze)
 for z in [.192,2.354]:B('Rail',-8.994,y,z,1.673,.099,.085,bronze)
for j,title in enumerate(['Psychological','Sciences','Building']):label(title,-9.01,23.447,1.824-.148*j,.143,white,pi)
rod('Purdue slash',(-8.621,23.454,1.89),(-8.49,23.454,2.073),.015,gold)
for x in [-9.899,-6.103]:
 B('Return',x,22.276,1.307,.183,2.297,2.345,brick)
B('Soffit',-8.001,22.636,2.429,3.784,3.06,.075,cream)
for y in [21.74,22.94]:disk('Can',-7.993,y,2.381,.145,.039,light)
rect('Mat',-9.771,-6.252,21.242,23.297,.163,.022,navy)
rect('Landing',-9.85,-6.16,23.411,24.476,.068,.136,stone)
for x,s in [(-15.83,-1),(-.2,1)]:
 for y in [-21.739,-16.23]:B('Return',x-s*1.422,y,1.6,2.85,.301,3.2,brick)
 for y,d in [(-21.43,.347),(-18.99,.556),(-16.526,.378)]:
  B('Pier',x-s*.552,y,1.529,1.109,d,3.058,brick)
 B('Vestibule lintel',x-s*.586,-18.99,2.868,1.186,5.417,.416,brick)
 for y,name in [(-20.254,'Peirce Hall'),(-17.727,'Psychological Sciences')]:
  doors(x-s*.68,y,s*pi/2,2.033,2.663)
  B('Sign panel',x-s*.641,y,2.419,.073,1.985,.399,bronze)
  label(name,x-s*.592,y,2.414,.139,white,s*pi/2)
 rect('Walk off',x-2.3 if s>0 else x+.83,x-.83 if s>0 else x+2.3,-21.42,-16.531,.181,.028,navy)
storey('Entry',.15,2.92)
rect('Concourse floor',-15.81,-.211,-21.67,-16.305,.153,.018,tile)
ceiling(-15.61,-.39,-21.65,-16.335)
wall('x',-16.318,-13.11,-3.01,[(-8.12,2.51)])
wall('x',-21.592,-13.11,-3.01,[(-8.12,2.51)])
for x in [-14.28,-11,-8,-5,-1.77]:
 for y in [-20.23,-17.66]:panel(x,y,1.31)
for x in [-9.275,-6.98]:
 wall('y',x,-16.34,-3.2,[(-12.82,1.1),(-6.25,1.1)])
rect('Spine',-9.28,-6.96,-16.31,-2.94,.153,.024,tile)
for y in [-14,-10,-6,-2]:panel(-8.115,y,1.26)
ceiling(-12.8,34.96,-3.19,23.715)
wall('y',-11.636,12.35,21.31,[],cream)
wall('y',-4.472,12.35,21.31,[(15,1.28)],cream)
wall('x',21.274,-11.64,-9.89)
wall('x',21.274,-6.16,-4.47)
rect('Lobby',-11.534,-4.54,12.356,21.199,.153,.021,tile)
B('Welcome desk',-5.962,18.091,.673,.825,3.082,1.023,wood)
B('Countertop',-5.963,18.094,1.238,.986,3.23,.114,stone)
for k in range(32):B('Flute',-6.394,16.627+.094*k,.702,.054,.047,.94,dark)
B('Monitor',-5.911,17.997,1.578,.079,.709,.427,frame)
B('Stem',-5.913,17.997,1.37,.076,.055,.209,steel)
label('RECEPTION',-6.448,18.11,.787,.153,linen,-pi/2)
sofa(-10.863,18.35,blue,pi/2)
for y in [15.27,16.24]:chair(-10.817,y,pi/2,teal)
for x in [-10.15,-7.949,-5.873]:
 for y in [14.41,17.27,19.812]:panel(x,y,1.278)
B('Wayfinding',-11.521,18.764,1.962,.077,2.67,.544,navy)
label('PSYC    /    1120',-11.465,18.774,1.975,.158,linen,pi/2)
for j in range(3):
 B('Pocket',-11.398,16.572,1.179+.246*j,.21,.917,.125,wood)
 for k in range(3):B('Brochure',-11.429,16.276+.302*k,1.281+.246*j,.061,.247,.235,[teal,gold,navy][k])
views.extend([[[-8.2, 31.0, 1.62], [-8.2, 23.25, 1.68], 35], [[-4.0, 17.67, 5.79], [15.0, 17.74, 5.57], 21], [[4.16, 11.78, 5.76], [6.48, 14.27, 5.46], 18], [[13.69, 11.62, 10.14], [12.32, 14.68, 9.67], 17]])
view((-22.23,-19.68,1.846),(-14.2,-18.93,1.622),28)
view((-14.265,-17.661,1.724),(-3.69,-18.851,1.55),20)
view((-8.026,20.883,1.774),(-7.715,17.321,1.346),17)
view((-9.054,26.38,1.655),(-8.311,23.182,1.356),20)
# Open the internal shell caps where the brick plinth meets the upper facade.
for n,l,r,b,t in [('Base',-12.799,35.12,-3.09,23.214),('Stem',-12.78,-3.371,-23.97,-3.54)]:
 for part in ['_F1_Walls','_Upper_Walls']:
  cut(n+part,(l,r,b,t,2.482,2.501))
for x in [-14.36,-1.65]:
 for y in [-17.782,-20.139]:B('Light diffuser',x,y,2.472,1.102,.348,.04,light)
for x in [-15.474,-.567]:B('Step',x,-19,.068,.967,5.277,.136,stone)
B('Mat',-7.971,19.831,.18,2.53,2.45,.029,navy)
for y in [13.41,16.3,19.43]:
 for x in [-11.42,-4.653]:B('Wall guard',x,y,1.12,.032,2.776,.085,wood)
for x,y,z in [(-8,19,2.429),(-7.381,22.22,2.24),(-5.46,16.6,2.315),(-12,-19,2.318),(-5,-19,2.318),(-8,-11,2.422),(28.81,17.79,6.03),(28.81,17.79,10.258)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=54;data.shadow_soft_size=.493;data.color=(1,.862,.729)
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(x,y,z);ob.visible_glossy=False;ob.visible_transmission=False
level='Rooftop'
for n in ['F4Unit','F4SmallUnit','StemAHU','NorthDuct','ExhaustFan_0','ExhaustFan_1']:
 ob=bpy.data.objects.get('PSYC_Roof_'+n)
 if ob:remove(ob)
for l,r,b,t,Z in [(6.6,7.9,7,9,18.57),(12.8,15,16.2,18.2,17.8),(24.4,25.5,6.4,8.8,17.82),(1.1,2.2,7.4,9.4,17.6),(.4,2,14.7,15.7,17.37),(10.7,11.7,14.8,15.7,17.37),(20.8,21.8,14.8,15.7,17.37),(-9.7,-8.6,1.5,4,18.46),(-11.9,-10.9,-3.4,2.1,18.08),(-11.6,-9.2,-5.6,-4,17.95),(-5.5,-4.3,-5,-2.8,17.8),(-7,-6.4,-23,-22.4,13.07)]:
 z=17.028 if Z>17 else 12.625
 block('Curb',l-.059,r+.059,b-.059,t+.059,z,z+.126,frame)
 block('Casing',l,r,b,t,z+.12,Z-.046,silver)
 rect('Flange',l-.034,r+.034,b-.034,t+.034,Z-.023,.046,white)
 for k in range(int((Z-z-.229)/.082)):
  B('Vane',(l+r)/2,b-.013,z+.212+.082*k,r-l-.137,.04,.032,steel)
for x,y,z in [(24.95,7.61,17.82),(-9.15,2.67,18.46)]:
 disk('Stack',x,y,z+.305,.16,.61,steel)
 disk('Hood',x,y,z+.632,.216,.094,silver)
B('Duct',10.65,17.75,17.242,4.3,.5,.416,silver)
for k in range(7):B('Seam',8.59+.637*k,17.75,17.242,.052,.541,.459,steel)
for x in [-30.01,-20.01]:
 for y in [-3.354,3.31,9.972,16.58]:
  mesh('Roof falls',[(x+u,y+v,4.467) for u,v in [(-4.91,-3.235),(4.91,-3.235),(4.91,3.235),(-4.91,3.235)]]+[(x,y,4.443)],[(k,(k+1)%4,4) for k in range(4)],stone)
  disk('Drain',x,y,4.458,.137,.032,steel)
for j,z in enumerate([.15,4.16,8.33,12.66]):
 storey('Core'+str(j),z,2.903)
 for y in [1.018,3.143]:
  B('Lift door',-7.727,y,z+1.129,.079,1.524,2.258,steel)
  B('Seal',-7.773,y,z+1.115,.017,.02,2.23,frame)
  for d in [-.803,.803]:B('Jamb',-7.737,y+d,z+1.153,.187,.091,2.306,frame)
  B('Header',-7.737,y,z+2.314,.179,1.679,.089,frame)
  B('Indicator',-7.751,y,z+2.489,.122,.401,.155,navy)
  label(str(j+1),-7.832,y,z+2.491,.117,linen,-pi/2)
 B('Core',-5.338,3.3,z+1.359,4.696,8.58,2.718,cream)
 B('Call station',-7.738,2.083,z+1.217,.186,.222,.426,silver)
 for h in [1.146,1.293]:rod('Button',(-7.842,2.083,z+h),(-7.818,2.083,z+h),.039,frame)
 panel(-9.371,2)
storey('Staff',12.66,3.16)
ceiling(-12.68,28.22,.611,20.6)
wall('x',14.21,-12.6,28.1,[(x,1.19) for x in [-10,1.5,8.5,15.5,22.5]],cream)
for k,x in enumerate([1.5,8.5,15.5,22.5]):
 wall('y',x-3.5,.833,14.2,[],cream)
 wall('x',7.61,x-3.5,x+3.5,[(x+1.65,1.27)],cream)
 for y in [4.4,10.85]:
  table(x,y,3.26,1.04,stone)
  panel(x,y,2.244)
  for dx in [-.88,.88]:
   terminal(x+dx,y);chair(x+dx,y-.916,pi,blue)
  library(x-1.163,y+2.815,2.327)
 B('Room plate',x-.974,14.356,14.263,.57,.037,.287,navy)
 label('4121' if k==0 else 'STAFF',x-.974,14.389,14.267,.117,white,pi)
 panel(x,16.9)
for x in [-12.57,-2.25,5.55,13.65,21.45]:
 wall('y',x,18.86,20.6,[],cream)
for x in [-7.213,1.641,9.62,17.34,25.371]:
 B('Storage',x,19.871,13.737,4.71,.72,2.157,steel)
 for k in range(9):
  u=x-2.08+k*.52
  B('Locker',u,19.48,13.731,.507,.046,2.026,blue)
  B('Latch',u+.169,19.421,13.751,.031,.094,.264,silver)
  for h in [14.47,14.517,14.564]:B('Vent',u,19.451,h,.323,.023,.018,navy)
view((-10.978,2.762,1.796),(-7.673,1.829,1.259),20)
view((3.859,13.216,14.284),(1.625,10.951,13.984),21)
view((24.79,16.292,14.364),(7.032,16.29,14.125),22)
view((40,-35,32),(-1.44,8.506,14.456),41)
for ob in list(asset.all_objects):
 if ob.name.endswith('_S3') and 'Interior_Floor' not in ob.name:remove(ob);continue
 if ob.name.endswith('_S0') and ob.type=='MESH' and 'Interior_Floor' not in ob.name:
  bm=bmesh.new();bm.from_mesh(ob.data)
  # Clear only the old generic furniture and partitions overlapping the new core.
  drop=[];seen=set()
  for v in bm.verts:
   if v in seen:continue
   part={v};todo=[v]
   while todo:
    w=todo.pop()
    for e in w.link_edges:
     q=e.other_vert(w)
     if q not in part:part.add(q);todo.append(q)
   seen.update(part)
   x,y,z=sum((u.co for u in part),Vector())/len(part)
   if -13.11<x< -3.07 and -15.51<y<12.82:drop.extend(part)
  bmesh.ops.delete(bm,geom=drop,context='VERTS')
  bm.to_mesh(ob.data);bm.free()
level='Core'
for x in [-12.036,-4.36]:
 B('Lobby return',x,10.484,1.485,.156,4.061,2.667,cream)
for j,z in enumerate([.15,4.16,8.33,12.66]):
 for y in [1.018,3.143]:
  B('Reveal',-7.802,y,z+1.16,.022,1.478,2.187,silver)
  B('Joint',-7.816,y,z+1.16,.019,.024,2.187,frame)
for x in [-8.2,-3.39,1.09,6.96,13.62,20.87,25.925]:
 for y in [16.96,10.93]:
  data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=63;data.shadow_soft_size=.55;data.color=(1,.906,.766)
  ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(x,y,15.154)
for y in [-12,-9,-6,-2,5,9,12.85]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=57;data.shadow_soft_size=.5
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(-9.81,y,2.261)
for x in [1.5,8.5,15.5,22.5]:
 B('Oak door',x,14.217,13.826,1.14,.088,2.33,wood)
 B('View lite',x+.21,14.27,14.131,.274,.043,.721,vision)
 B('Handle',x-.321,14.322,13.766,.229,.049,.036,silver)
for x in [1.2,7.92,14.64,21.36]:
 for y in [1.38,8.1,14.82]:B('Tile',x,y,12.65,6.71,6.71,.019,linen)
for y in [11.41,14.63]:B('Rail',-11.51,y,1.073,.079,2.143,.087,wood)
view((-6.95,17.116,1.756),(-11.532,18.506,1.596),19)
view((12.03,-52.08,9.189),(12.14,-2.67,6.305),32)
for ob in list(asset.all_objects):
 if ob.type=='MESH' and len(ob.data.vertices)==0:remove(ob)
level='Concourse'
for y in [-19.036,-16.593,-21.303]:
 B('Wall base',-15.279,y,.129,1.128,.222,.221,brick)
for k in range(12):
 y=-15.27+1.04*k
 B('Ceiling tile',-8.128,y,2.446,2.15,1.031,.054,cream)
 if k%3==0:B('Flush light',-8.128,y,2.405,.952,.348,.043,light)
for x in [1.5,8.5,15.5,22.5]:
 for y in [4.4,10.85]:
  B('Pedestal',x+1.311,y,13.034,.471,.86,.733,stone)
  for j in range(3):
   B('Front',x+1.311,y+.438,12.81+.224*j,.451,.031,.201,blue)
   B('Pull',x+1.311,y+.467,12.853+.224*j,.185,.048,.023,silver)
  books(x,y+.161,13.477)
for z in [4.16,8.33]:
 for x in [-.25,6.25,12.75,19.25,25.1]:
  x-=1.193
  B('Pinboard',x,16.554,z+1.742,2.257,.082,1.07,wood)
  B('Felt',x,16.501,z+1.742,2.139,.027,.966,teal)
  for k in range(5):
   u=x-.806+.398*k
   B('Notice',u,16.477,z+1.721+.08*(k%2),.31,.012,.427,linen)
   for j in range(5):B('Print',u,16.469,z+1.862+.08*(k%2)-.041*j,.226-.012*j,.006,.013,navy)
