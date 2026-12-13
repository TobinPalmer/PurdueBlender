origin(0,0)
level='Mansards'
zinc=mat('Zinc coping',(.3,.321,.344),.45,.48)
seam=mat('Welded seam',(.496,.52,.531))
# Surveyed curb locations D1/A1/A2. Both membranes were light by 2018.
for l,r,b,t,z in [(-403.15,-393.5,143.2,157.5,10.65),(-392.5,-386.15,144.3,152.35,10.65),(-401.05,-393.25,158.5,169.9,9.94)]:
 for x in [l,r]:B('Edge flashing',x,(b+t)/2,z+.058,.097,t-b+.09,.134,zinc)
 for y in [b,t]:B('Coping',(l+r)/2,y,z+.058,r-l,.104,.135,zinc)
 for k in range(1,int((r-l)/1.14)+1):
  B('Heat weld',l+1.14*k,(b+t)/2,z+.005,.024,t-b,.009,seam)
 for y in [b+.42,t-.42]:
  for x in [l+.433,r-.433]:
   disk('Scupper',x,y,z+.012,.158,.021,zinc)
   for j in range(5):B('Strainer',x-.096+.048*j,y,z+.025,.023,.189,.018,frame)
B('Screen',-392.936,163.934,10.228,.351,11.86,.639,roof)
B('Screen cap',-392.936,163.934,10.554,.413,11.93,.062,zinc)
B('Hatch curb',-396.8,169.3,10.757,1.8,1.1,1.64,stone)
B('Flanged cover',-396.8,169.3,11.603,1.94,1.24,.094,zinc)
for k in range(5):B('Rib',-397.512+k*.356,169.3,11.662,.036,1.19,.038,steel)
for x in [-397.17,-396.43]:
 rod('Ladder rail',(x,168.514,9.954),(x,168.514,11.74),.028,steel)
 for z in [10.19,11.48]:rod('Anchor',(x,168.514,z),(x,168.779,z),.023,zinc)
for k in range(5):rod('Rung',(-397.17,168.514,10.211+k*.286),(-396.43,168.514,10.211+k*.286),.022,steel)
for x,y,z in [(-394.2,161.4,9.94),(-394.2,162.8,9.94),(-398.6,144.8,10.65),(-396.4,150.8,10.65),(-399.6,152.6,10.65),(-398.6,155.4,10.65)]:
 B('Boot',x,y,z+.04,.786,.786,.076,zinc)
 if z<10:B('Riser',x,y,z+.251,.55,.55,.502,steel)
 B('Return',x,y,z+.568,.507,.507,.137,frame)
 B('Hood',x,y,z+.676,.759,.759,.091,steel)
 for k in range(3):B('Grille',x,y,z+.521+.044*k,.532,.532,.015,zinc)
for ob in list(asset.all_objects):
 if ob.type!='MESH':continue
 l,r,b,t,z,h=boxbounds(ob);x=(l+r)/2;y=(b+t)/2
 if ob.name.startswith(('V2 west glazing','V3 west glazing')):
  B('Cast sill',x-.07,y,z-.048,.272,t-b+.189,.096,stone)
  B('Masonry head',x-.03,y,h+.069,.192,t-b+.211,.139,stone)
  for j in [-1,1]:
   for k in range(4):B('Pleated curtain',x+.357+.035*(k%2),y+j*((t-b)/2-.058*k),.5*(z+h),.08,.087,h-z+.127,navy)
 if ob.name.startswith('interior study desk'):
  study(x-.154,y-.076,h+.016,pi/2)
  B('Task base',x-.15,y-.317,h+.021,.192,.112,.042,frame)
  B('Arm',x-.15,y-.317,h+.273,.024,.025,.501,gold)
  B('Shade',x-.02,y-.317,h+.525,.299,.08,.052,frame)
  B('Lens',x-.02,y-.317,h+.497,.267,.075,.01,light)
  soften(ob,.009)
# Two-storey entrance lantern and wall panels
level='Kappa'
for x in [-386.68,-390.58,-394.48]:
 for z,r in [(5.289,.493),(5.649,.377)]:
  disk('Suspension',x,138,z,r,.032,gold)
  for k in range(8):
   u=x+.864*r*cos(pi*k/4);v=138+.864*r*sin(pi*k/4)
   disk('Candle cup',u,v,z+.038,.064,.081,frame)
   disk('Opal cylinder',u,v,z+.147,.05,.153,light)
 disk('Drop',x,138,6.144,.021,1.742,gold)
 disk('Pendant glass',x,138,5.22,.139,.153,light)
for x in [-387.27,-390.82,-394.37]:
 for y in [136.53,139.432]:
  B('Cornice',x,y,4.374,3.55,.244,.07,wood)
  for j in range(15):B('Corbel',x-1.652+j*.236,y,4.283,.091,.184,.117,dark)
for x in [-391.17,-389.36,-387.55]:
 B('Coffer',x,148.32,3.524,.132,8.252,.128,wood)
for y in [145.029,147.19,149.351,151.512]:
 B('Cross coffer',-389.067,y,3.545,7.106,.138,.116,dark)
for y in [162.52,163.82,165.12,166.42,167.72,169.02]:
 for j in range(5):B('Locker louver',-394.122,y,2.877+j*.038,.026,.385,.02,frame)
 B('Enamel badge',-394.124,y,2.556,.026,.207,.092,gold)
for k in range(20):
 B('Woven motif',-397.02,[162.65,164.45,166.45,168.45][k//5]+.259*(k%5-2),1.087,.175,.175,.013,linen,pi/4)
views.extend([[[-366.0, 132.0, 4], [-382.0, 138.0, 4.58], 34], [[-391.44, 138.0, 3.31], [-383.8, 138.0, 3.76], 19], [[-386.7, 148.47, 2.51], [-390.41, 145.5, 2.24], 18], [[-399.43, 150.2, 5.81], [-402.46, 150.28, 5.49], 18]])
view((-404.12,156.156,16),(-396.8,168.73,10.1),32)
view((-414.02,138.522,4.316),(-403.62,150.32,4.694),26)
view((-396.151,161.722,2.427),(-398.35,167.251,1.976),23)
view((-401.688,149.733,5.642),(-402.64,150.291,5.238),20)
view((-387,137.989,3.341),(-394.441,138.047,4.032),21)
for ob in list(asset.all_objects):
 if ob.name in ('Foyer pendant','Foyer stem') or ob.name.startswith(('L0 Lamp ','L0 Notebook ')):
  remove(ob);continue
 if ob.type!='MESH':continue
 l,r,b,t,z,h=boxbounds(ob)
 if ob.name.split('.')[0] in ('Stem','Shade','Rim') and b>161 and z>9.6:ob.location.z-=.31
 if ob.name.startswith(('Fitout Detail Binding','Fitout Detail Pages')):
  for v in ob.data.vertices:
   if (ob.matrix_world@v.co).x<-402:v.co.y+=.214;v.co.x-=.076
for x in [-386.68,-390.58,-394.48]:
 data=bpy.data.lights.new('Pendant diffuser','POINT')
 data.energy=112;data.color=(1,.859,.724);data.shadow_soft_size=.32
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(x,138,5.036)
for y in [162.65,164.45,166.45,168.45]:
 for side in [-1,1]:
  B('Runner edge',-397.02+side*.97,y,1.084,.047,1.445,.008,linen)
  B('Runner end',-397.02,y+side*.694,1.084,1.986,.047,.008,linen)
B('Dorm cornice',-397.132,170.169,3.771,8.384,.118,.158,cream)
for x in [-399.54,-397.132,-394.724]:art(x,170.164,2.497,1.755,1.131)
view((-397.285,164.345,2.388),(-400.382,164.512,1.964),20)
import bmesh
for ob in list(asset.all_objects):
 if ob.name.startswith('Fitout Detail Inlay'):
  bm=bmesh.new();bm.from_mesh(ob.data)
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if (ob.matrix_world@v.co).x<-402],context='VERTS')
  bm.to_mesh(ob.data);bm.free()
