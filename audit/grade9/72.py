origin(0,0)
level='North Street'
for ob in list(asset.all_objects):
 if ob.name.startswith('billiard ball'):remove(ob)
for x,y in [(371.31,-152.624),(392.21,-153.644)]:
 for j in range(5):
  dx=(j-2)*.731
  for k in range(18):B('Oak slat',x+dx,y-.029*dx,1.015+.077*k,.692,.057,.041,wood,-.029)
  for s in [-1,1]:B('Ladder tape',x+dx+s*.241,y-.029*dx-.029,1.667,.012,.013,1.399,linen)
for x,y in [(377.965,-151.31),(387.365,-151.575)]:
 for z,w,d,h,m in [(9.64,1.94,1.21,.13,stone),(13.18,1.814,1.17,.11,stone),(13.375,1.886,1.219,.077,cream)]:
  B('Stack course',x,y,z,w,d,h,m,-.029)
for x,y,s in [(379.965,-151.447,-1),(382.81,-151.527,-1),(385.66,-151.617,-1),(378.99,-136.808,1),(382.79,-136.926,1),(386.69,-137.036,1),(390.59,-137.156,1)]:
 for j in range(5):
  u=(j-2)*.248
  B('Sash',x+u,y-.029*u,9.546,.063 if abs(j-2)==2 else .027,.064,1.115,white,-.029)
  B('Rail',x,y,9.546+u,1.079,.072,.067 if not j%2 else .027,cream,-.029)
 B('Drip edge',x,y+s*.048,8.972,1.234,.244,.092,stone,-.029)
level='Common rooms'
leafball(370.83,-147.22,1.852,.035,white)
for s in [-1,1]:
 for k in range(8):
  y=-151.28+.856*k;x=371.457+s*3.493+.029*(y+148)-s*.062
  for t in [-1,1]:
   B('Panel stile',x+.029*t*.365,y+t*.365,1.32,.053,.047,.704,wood,-.029)
   B('Panel rail',x,y,1.32+t*.336,.058,.764,.054,wood,-.029)
for x,y in [(391.67,-151.52),(391.75,-148.825),(391.83,-146.03)]:
 study(x-.78,y,1.642,-.029)
 books(x+.45,y,1.642)
 for k in range(3):B('Notebook',x+1.31,y+.027*k,1.66+.043*k,.34,.237,.041,[navy,linen,wine][k],-.16+k*.153)
for x,y,z,p in [(371.49,-147.2,2.63,66),(367,-146,8.68,93),(372,-146,8.68,93),(391.77,-148.66,2.94,76)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=p;data.shadow_soft_size=.54;data.color=(1,.925,.81)
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,z)
views.extend([[[385.1770739979558, -164.63817934471197, 3.4], [382.5613154929249, -151.55544998714444, 4.1], 26], [[394.43612081618517, -152.58569196584128, 2.2], [391.2343683071569, -145.8084372951851, 1.94], 18], [[368.7791261092661, -150.0688243473274, 2.3], [372.40423257438874, -146.55408351527083, 2], 19], [[374.157793278085, -148.15643330806026, 8.39], [368.8222906508809, -145.88828170045159, 8.26], 17]])
view((374.14,-144.44,2.19),(371.23,-148.51,1.97),20)
view((360,-169,4.43),(374,-151,5.13),30)
view((403,-163,2.62),(390,-153,4.4),27)
# Close the open attic ends against the adjacent pitched roofs.
roof=next(o for o in asset.all_objects if o.name=='Connector roof')
brick=next(o for o in asset.all_objects if o.name=='West gable').active_material
for j,s in [(0,1),(3,-1)]:
 pts=[roof.matrix_world@v.co for v in roof.data.vertices[j:j+3]]
 me=bpy.data.meshes.new('Connector infill')
 # Keep the vaulted theatre continuous below the timber lining.
 l,r,peak=pts
 mid=peak-Vector((0,0,1.005))
 shape=[l,peak,r,mid]
 faces=[(0,1,3),(1,2,3),(4,7,5),(5,7,6)]+[(j,j+4,(j+1)%4+4,(j+1)%4) for j in range(4)]
 me.from_pydata([p+Vector((d*s,-.029*d*s,0)) for d in [.017,.129] for p in shape],[],faces)
 if s<0:me.flip_normals()
 me.materials.append(brick)
 asset.objects.link(bpy.data.objects.new('Connector infill',me))
for j in [0,3]:
 p,q,r=[roof.matrix_world@v.co for v in roof.data.vertices[j:j+3]]
 for end in [p,q]:rod('Rake flashing',tuple(end),tuple(r),.069,steel,N=8)
view((387,-155,21),(367,-145,10.9),46)
