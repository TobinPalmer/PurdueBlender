import bmesh
origin(-328.4901,-290.2452,1.4183)
level='Waldron'
membrane=mat('EPDM',(.025,.029,.036),.86)
shell=next(ob for ob in asset.all_objects if ob.name.startswith('The Church of Jesus Christ'))
bm=bmesh.new();bm.from_mesh(shell.data);bm.faces.ensure_lookup_table()
assert all(bm.faces[k].material_index==2 for k in range(550,556))
bmesh.ops.delete(bm,geom=[bm.faces[k] for k in range(550,556)],context='FACES')
bm.to_mesh(shell.data);bm.free()
for ob in list(asset.all_objects):
 if ob.name.startswith(('Fan','L1 Intake','L1 Condenser','L1 Drain hood','Fitout Detail Coping','Fitout Detail Bed ')):remove(ob);continue
 if ob.name.startswith('Fitout Detail Botanical'):
  bm=bmesh.new();bm.from_mesh(ob.data)
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if local(ob.matrix_world@v.co).y>16.2],context='VERTS')
  bm.to_mesh(ob.data);bm.free()
# Measured six drain fields with folded hips, two soil stacks and a west hood.
for x in [-4.325,4.325]:
 for y in [-10.43,-.26,10.27]:
  b,t=(-15.92,-5.43) if y<-5 else ((-5.43,5.08) if y<5 else (5.08,15.92))
  vs=[(x+u,v,4.11)for u,v in [(-4.325,b),(4.325,b),(4.325,t),(-4.325,t)]]+[(x,y,3.887)]
  mesh('Tapered deck',vs,[(j,(j+1)%4,4)for j in range(4)],membrane)
  for p in vs[:4]:rod('Weld',p,vs[4],.012,roof,N=6)
  disk('Roof drain',x,y,3.906,.229,.042,frame)
  for k in range(5):B('Strainer',x-.123+.061*k,y,3.938,.022,.249,.026,steel)
for x in [-8.66,8.66]:B('Coping',x,0,4.126,.119,31.86,.093,frame)
for y in [-15.925,15.925]:B('Coping',0,y,4.126,17.361,.123,.091,frame)
B('Low hood',-8.994,1.127,3.999,.513,.571,.192,frame)
for x,y in [(4.299,-6.973),(4.409,-7.407)]:
 disk('Flash',x,y,4.037,.231,.16,frame)
 disk('Stack',x,y,4.226,.091,.475,steel)
 disk('Throat',x,y,4.469,.071,.011,frame)
for x in [-9.378,9.378]:B('Eave',x,0,3.075,.111,33.261,.156,frame)
for y in [-16.638,16.638]:B('Fascia',0,y,3.075,18.782,.102,.157,frame)
B('Entrance valance',-9.877,4.543,3.079,.097,8.872,.159,frame)
B('Canopy soffit',-9.454,4.546,3.037,.859,8.789,.081,stone)
for y in [4.213,6.145,8.126]:
 disk('Downlight',-9.428,y,2.989,.149,.041,light)
for y in [5.521,5.885]:
 rod('Storefront pull',(-8.54,y,1.29),(-8.54,y,1.897),.025,steel)
 for z in [1.329,1.857]:rod('Pull bracket',(-8.54,y,z),(-8.257,y,z),.021,steel)
B('North landing',-3.59,17.046,.079,1.741,1.389,.158,stone)
for x in [-3.882,-3.455]:
 rod('Bronze handle',(x,16.444,1.167),(x,16.444,1.826),.027,steel)
 for z in [1.192,1.79]:rod('Handle bracket',(x,16.444,z),(x,16.225,z),.022,steel)
for x in [-7.028,.912,5.61]:garden(x,16.801,0,4.018)
B('Side pavement',10.471,.03,.048,1.414,32.819,.096,stone)
for j in range(22):B('Control joint',10.467,-15.972+1.478*j,.101,1.393,.022,.009,rug)
for y in [-14.426,-8.091,-1.313,5.59,9.29,13.07,15.521]:
 for k in [-1,0,1]:leafball(9.482,y+k*.247,.462,.412 if k else .451,pine if k else moss)
B('South pad',5.105,-17.082,.072,3.981,1.431,.142,stone)
for x in [4.303,5.824]:
 B('Cabinet',x,-17.079,.594,.856,.859,.899,steel)
 B('Grille',x,-17.523,.606,.763,.045,.7,frame)
 for k in range(15):B('Louver',x,-17.553,.289+k*.046,.756,.028,.014,steel)
 disk('Intake',x,-17.082,1.062,.379,.051,frame)
 for k in range(12):
  B('Guard',x,-17.082,1.093,.696,.011,.011,silver,k*pi/12)
 disk('Fan motor',x,-17.082,1.109,.088,.052,steel)
 for u in [-.235,.235]:rod('Line set',(x+u,-16.695,.51),(x+u,-16.276,.51),.027,frame)
B('Threshold',2.013,-17.007,.071,1.469,1.279,.143,stone)
B('Door jamb',2.013,-16.388,1.237,1.089,.129,2.245,frame)
B('Egress',2.013,-16.472,1.224,.936,.073,2.139,blue)
B('Door kick',2.013,-16.519,.271,.887,.029,.223,silver)
B('Grip',2.337,-16.564,1.184,.154,.072,.033,steel)
level='Assembly'
for x in [1.615,5.91]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=43;data.color=(1,.771,.47);data.shadow_soft_size=.41
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,15.385,1.991)
for x in [2.084,5.297]:
 for j in range(7):B('Oak slats',x-.205+j*.068,15.749,1.681,.039,.077,2.358,dark)
for k in range(15):
 x=.06+k*.275
 if k<5:B('Pedal board',x,14.751,.564,.034,.257,.029,gold)
for k in range(51):B('Key gap',-.486+k*.032,14.692,1.304,.004,.223,.009,frame)
B('Music desk',.32,14.847,1.529,1.116,.061,.411,dark)
for x in [.179,.462]:
 B('Sheet',x,14.798,1.549,.279,.019,.329,linen)
 for k in range(12):B('Staff',x,14.785,1.438+.019*k,.225,.007,.005,frame)
for x in [6.97,7.81]:
 B('Choir chair',x,15.293,.962,.531,.477,.088,blue)
 B('Back panel',x,15.519,1.228,.541,.071,.483,blue)
 for d in [-1,1]:
  for q in [-1,1]:B('Leg',x+d*.199,15.293+q*.181,.709,.049,.041,.461,dark)
rod('Lectern mic',(3.339,14.442,1.614),(3.339,14.442,1.908),.013,frame)
rod('Gooseneck',(3.339,14.442,1.908),(3.58,14.567,1.984),.014,frame)
rod('Capsule',(3.58,14.567,1.984),(3.69,14.625,2.016),.034,frame)
for y in [-12.255]:
 for x in [2,6]:
  for k in range(4):
   for j in range(4):
    B('Game tile',x-.694+k*.102,y-.154+j*.102,1.151,.098,.098,.025,ochre if (j+k)%2 else teal)
    if (k+j)%3==0:disk('Pawn',x-.694+k*.102,y-.154+j*.102,1.194,.026,.065,wine)
  for j in range(3):B('Game boxes',x+.626,y,1.182+.081*j,.46,.362,.079,[teal,wine,blue][j])
for x in [1.042,2.668,4.235,6.21]:
 B('Task lighting',x,-8.433,1.753,.57,.108,.027,light)
for j in range(5):disk('Plates',2.522,-8.53,1.277+j*.026,.173,.024,white)
for y in [-3,-9,-14.5]:study(-6.843,y,1.144)
views.extend([[[-347.5090305469063, -289.71578442414824, 2], [-336.63615794301353, -284.4450500028822, 1.75], 27], [[-324.43989559274206, -284.1430819857833, 1.97], [-324.9977971159297, -276.1544434352901, 1.63], 20], [[-327.92328309137184, -276.7770442765131, 1.9], [-323.72429570568625, -280.72432244442246, 1.64], 19], [[-327.8994285638637, -291.8810811859462, 1.93], [-324.3923195516818, -294.1449686338271, 1.5], 18]])
view((14.26,-26.93,3.894),(3.578,-16.347,1.344),31)
view((-9.425,26.667,2.42),(-3.611,16.312,1.531),25)
view((14.318,13.39,12.781),(1.023,4.33,4.01),27)
view((1.635,11.051,1.964),(3.732,14.73,1.567),25)
view((4.641,12.719,2.218),(3.665,14.24,1.405),34)
view((7.956,-14.061,1.785),(5.474,-12.207,1.164),23)
view((-4.991,-1.626,1.878),(-6.617,-3.097,1.33),21)
# Finish the perimeter reveals without covering any glazing.
sisal=mat('Ivory sisal',(.577,.497,.352))
for sg,holes in [(-1,[(-14.25,-13.29),(-10.43,-9.48),(-3.94,-2.99),(.47,1.44),(3.56,8.943),(10,10.95),(13.71,14.67)]),(1,[(-11.619,-10.675),(-5.511,-4.568),(2.382,3.334),(7.272,8.226),(10.229,12.082),(13.979,14.928)])]:
 cur=-16.042
 for b,t in holes+[(16.036,16.036)]:
  if b>cur:
   B('Lining',8.763*sg,(cur+b)/2,2.098,.072,b-cur,1.689,cream)
  if t-b<2:
   B('Header',8.763*sg,(t+b)/2,2.809,.072,t-b,.264,cream)
  cur=t
 for b,t in ([(-16.052,3.547),(8.951,16.042)] if sg<0 else [(-16.052,16.042)]):
  B('Wainscot',8.763*sg,(b+t)/2,.796,.073,t-b,.945,sisal)
  for z,h,m in [(.402,.166,dark),(1.24,.079,wood),(2.847,.071,wood)]:
   B('Oak cap',8.691*sg,(b+t)/2,z,.105,t-b,h,m)
for b,t in [(-8.798,-4.443),(-2.771,8.798)]:
 B('Chapel plaster',(b+t)*.5,15.993,1.632,t-b,.071,2.617,cream)
 B('Sisal field',(b+t)*.5,15.943,.781,t-b,.046,.91,sisal)
 B('Chair rail',(b+t)*.5,15.902,1.245,t-b,.075,.069,wood)
for x in [1.46,6.41]:
 disk('Table',x,-2.414,.914,.353,.057,wood)
 disk('Pedestal',x,-2.414,.609,.081,.578,dark)
 disk('Foot',x,-2.414,.362,.285,.077,dark)
 disk('Lamp base',x,-2.414,.965,.122,.044,gold)
 disk('Lamp stem',x,-2.414,1.156,.028,.389,gold)
 disk('Shade',x,-2.414,1.466,.193,.338,linen)
for k in range(12):
 B('Foyer grille',-8.572,2.006+k*.111,1.631,.078,.052,2.596,wood)
storey('Foyer',.32,2.81)
plant(-7.223,4.053)
B('Walk off mat',-7.177,6.069,.335,1.953,2.61,.029,frame)
view((-4.124,8.521,1.933),(-8.419,5.665,1.633),20)
view((-2.17,12.31,1.931),(.402,14.9,1.314),24)
