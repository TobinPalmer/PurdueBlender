origin(0,0)
level='Portico'
for ob in asset.all_objects:
 if ob.name=='F1 Dining beam':ob.data.materials[0]=cream
 if ob.name=='F1 Upholstery.002':ob.data.materials[0]=navy
 if ob.name=='F1 Chairs.001':ob.data.materials[0]=linen
 if ob.name=='ZTA Shutter':
  M=ob.matrix_world
  for j in range(0,len(ob.data.vertices),8):
   vs=[M@v.co for v in ob.data.vertices[j:j+8]]
   x,y,z=sum(vs,Vector())/8
   if y<14.7:continue
   h=max(v.z for v in vs)-min(v.z for v in vs)
   for u in [-.183,.183]:B('Frame',x+u,y+.042,z,.047,.043,h,white)
   for k in range(3):B('Stile',x,y+.046,z+(k-1)*(h/2-.044),.367,.047,.087,white)
   for k in range(23):B('Louvre',x,y+.037,z+(k-11)*(h-.233)/22,.326,.038,.046,cream)
for x in [-5.22,-2.23,.75,3.74]:
 for z,r,h in [(1.041,.393,.056),(1.099,.374,.042),(6.623,.365,.052),(6.758,.379,.06),(6.822,.414,.057),(6.926,.445,.068),(7.008,.472,.071)]:
  disk('Torus course',x,18.76,z,r,h,white,N=40)
 for s in [-1,1]:
  rod('Scroll boss',(x+s*.324,19.101,6.946),(x+s*.324,19.186,6.946),.105,cream,N=24)
  rod('Eye',(x+s*.324,19.181,6.946),(x+s*.324,19.209,6.946),.049,white,N=20)
for k in range(49):B('Dentil',-5.943+.217*k,19.422,7.668,.111,.103,.118,white)
for x in [-11.41,-9.15,-6.89,-4.63,2.24,10.43]:
 y=(14.974 if x<0 else 15.385)-.005*x
 for j in range(11):
  u=(j-5)*.107
  B('Segmental arch',x+u,y,3.003+.118*(1-(u/.594)**2),.108,.113,.118,stone)
for s in [-1,1]:
 x=-.74+s*1.122
 for z,w,h in [(.818,.336,.066),(3.22,.318,.064),(3.314,.397,.101)]:
  B('Entrance trim',x,15.535,z,w,.132,h,white)
for k in range(5):
 B('Transom',-1.549+.405*k,15.489,3.009,.032,.059,.467,white)
storey('Gold Room',.48,3.285)
for r,z,h,m in [(.301,2.68,.071,gold),(.254,2.743,.049,light),(.105,3.517,.119,gold)]:
 disk('Pendant trim',7.02,11.468,z,r,h,m)
for k in range(12):
 t=k*pi/6
 rod('Light cage',(7.02+.321*cos(t),11.468+.321*sin(t),2.682),(7.02+.211*cos(t),11.468+.211*sin(t),3.016),.012,gold)
for k in range(5):
 for j in range(5):B('Pattern',8.776+.083*j,10.945+.079*k,1.003,.043,.042,.009,ochre,pi/4)
for j in range(5):
 for k in range(5):B('Pattern',9.101,10.949+.08*k,1.143+.061*j,.014,.036,.029,gold)
for x in [6.26,7.86]:B('Pillow',x,13.01,1.201,.436,.15,.453,ochre)
for x in [-8.837,-7.339]:
 for z,w,h in [(1.014,.212,.933),(1.735,.273,.098),(1.849,.335,.125)]:
  B('Fire surround',x,13.766,z,w,.357,h,white)
for k in range(15):B('Mantel trim',-8.993+.131*k,13.602,1.904,.07,.096,.085,stone)
for y in [-8.56,-5.59,-2.62,.35,3.32,6.29]:
 for d in [-.105,.105]:B('Beam moulding',-8.145,y+d,3.317,9.17,.035,.065,white)
storey('Residence',3.76,3.29)
for x in [-10.038,-4.95,.19,5.334,10.58]:
 B('Textile',x,10.182,3.787,3.732,2.66,.033,teal)
 for d in [-1,1]:
  B('Binding',x,10.182+1.196*d,3.807,3.541,.119,.012,linen)
  B('Binding',x+1.711*d,10.182,3.807,.119,2.394,.012,linen)
 for j in range(9):
  for k in range(5):
   u=x+.368*(j-4);v=10.186+.428*(k-2)
   B('Lozenge',u,v,3.809,.246,.246,.012,[linen,coral,ochre,navy][(k+j)%4],pi/4)
   B('Center',u,v,3.818,.113,.113,.009,teal,pi/4)
 for d in [-1,1]:
  for k in range(6):B('Woven stripe',x+d*1.291,11.152+k*.088,4.487,1.274,.023,.015,linen if k%2 else gold)
  B('Pillow',x+1.292*d,12.46,4.619,.489,.276,.361,teal if d<0 else wine)
for x,y,z in [(-8.4,11.82,2.847),(7.055,11.3,2.49),(.2,10.891,6.22),(-8.56,2,2.876)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=41;data.shadow_soft_size=.492
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,z)
views.extend([[[7, 48, 4], [-1, 14, 4.8], 36], [[-4.11, 7.88, 1.94], [-8.36, 12.57, 1.81], 19], [[-4.11, 4.31, 2.01], [-8.16, -3.89, 1.84], 20], [[1.53, 7.88, 5.36], [0.15, 12.45, 5.03], 19]])
view((-.74,32.92,2.1),(-.74,16.61,4.965),28)
view((2.355,8.518,2.114),(7.321,11.964,1.629),20)
view((2.391,8.93,5.427),(-.599,11.614,4.615),20)
