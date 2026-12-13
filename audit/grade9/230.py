origin(-603.952,2041.221,-150.04)
level='Northwestern'
# The earlier decorative marquee, extra garage doors and corner piers covered
# the surveyed shopfront and delivery door. Retain the underlying signage.
for ob in list(asset.all_objects):
 if ob.type=='FONT' or ob.name.startswith(('Fitout 0 ','Fitout Detail Downlight','Fitout Detail Corbel','Fitout Detail Dentil','Fitout Detail Counter display','Glass','Neck','Paper')):remove(ob)
for x in [.69,27.43]:
 for z in [.49,1.89,3.71]:B('Strap',x,.508,z,.137,.124,.045,steel)
for j in range(16):
 x=9.38+j*.324
 B('Pediment vent',x,-.061,4.429,.023,.032,.084,cream)
for k in range(6):
 B('Louvre',11.81,-.073,4.758+.048*k,.691-.074*k,.038,.021,steel)
for x in [5.03,11.81,24.82]:
 z=4.29 if x==11.81 else 3.954
 B('Housing',x,-.037,z,.413,.225,.147,frame)
 B('Diffuser',x,-.066,z-.092,.344,.172,.051,light)
for j in range(57):
 B('Toothed sill',15.747+j*.0736,.599,1.295,.012,.044,.167,stone)
for x in [16.41,17.81,19.19]:
 B('Display shelf',x,1.129,1.483,1.312,.47,.041,dark)
 for j in range(6):
  u=x-.507+.202*j
  for z,r,h,m in [(1.643,.063,.266,[wine,teal,navy][j%3]),(1.651,.064,.123,linen),(1.782,.049,.037,dark),(1.856,.023,.118,teal),(1.92,.027,.033,gold)]:disk('Display',u,1.024,z,r,h,m,N=14)
level='Bottle labels'
import bmesh
def wrap(x,y,z,r,h,m):
 vs,fs=batch[(level,'Paper band',m)]
 idx=len(vs)
 for dz in [-h/2,h/2]:
  for k in range(12):
   t=k*pi/6;vs.append((x+r*cos(t),y+r*sin(t),z+dz))
 for k in range(12):fs.append((idx+k,idx+(k+1)%12,idx+12+(k+1)%12,idx+12+k))
for ob in asset.all_objects:
 if not ob.name.startswith('VBS_Retail_'):continue
 bm=bmesh.new();bm.from_mesh(ob.data);seen=set()
 for vert in bm.verts:
  if vert in seen or not vert.link_faces:continue
  name=ob.data.materials[vert.link_faces[0].material_index].name
  if not name.startswith('VBS_Bottle_'):continue
  todo=[vert];pts=[];seen.add(vert)
  while todo:
   v=todo.pop();pts.append(local(ob.matrix_world@v.co))
   for edge in v.link_edges:
    u=edge.other_vert(v)
    if u not in seen:todo.append(u);seen.add(u)
  l,r,b,t,lo,hi=[f(p[k] for p in pts) for k in range(3) for f in [min,max]]
  if hi-lo<.19:continue
  x,y=(l+r)/2,(b+t)/2;rad=max(r-l,t-b)*.527
  n=int((x+y)*13)%5
  wrap(x,y,lo+.115,rad,.117,[linen,navy,cream,teal,white][n])
  wrap(x,y,lo+.146,rad+.001,.017,[wine,gold,frame,ochre,coral][n])
  wrap(x,y,hi-.026,.017,.048,gold if n%2 else wine)
  if 9.31<y<15.11 and 12.71<x<25.08 and ob.name.startswith('VBS_Retail_Fixtures'):
   for offset in [-.108,.108]:
    if random.random()<.11:continue
    m=ob.data.materials[vert.link_faces[0].material_index]
    rings=[(0,.035),(.174,.035),(.208,.014),(hi-lo,.014)]
    vs,fs=batch[(level,'Stock',m)];start=len(vs)
    for dz,radius in rings:
     for k in range(12):
      t=k*pi/6;vs.append((x+radius*cos(t),y+offset+radius*sin(t),lo+dz))
    for j in range(3):
     idx=start+j*12
     for k in range(12):fs.append((idx+k,idx+(k+1)%12,idx+12+(k+1)%12,idx+12+k))
    fs.append(tuple(start+36+k for k in range(12)))
    fs.append(tuple(start+k for k in reversed(range(12))))
    wrap(x,y+offset,lo+.115,.036,.117,[linen,navy,cream,teal,white][n])
    wrap(x,y+offset,lo+.146,.037,.017,[wine,gold,frame,ochre,coral][n])
    wrap(x,y+offset,hi-.026,.016,.048,gold if n%2 else wine)
 bm.free()
level='Counter'
for x in [11.31,13.41]:
 B('Screen bezel',x,4.932,1.33,.466,.041,.324,frame)
 B('Customer screen',x,4.907,1.33,.401,.017,.274,navy)
 for k in range(4):
  B('Receipt',x-.064,4.896,1.411-.052*k,.214-.021*k,.008,.018,white)
  B('Subtotal',x+.123,4.896,1.411-.052*k,.072,.008,.018,gold)
for x in [12.22,14.58]:
 B('Counter tray',x,4.82,.998,.575,.536,.067,dark)
 for k in range(4):
  for j in range(3):
   u=x+(k-1.5)*.123;v=4.672+j*.141
   disk('Tin',u,v,1.124,.049,.188,[coral,teal,navy,wine][k],N=16)
   disk('Band',u,v,1.122,.05,.061,cream,N=16)
   disk('Lid',u,v,1.223,.051,.014,steel,N=16)
views.extend([[[-616.773591025846, 2053.452386003473, 3.1], [-615.2148653612976, 2034.728861380617, 2.24], 25], [[-613.2498214902253, 2033.3222332901962, 1.72], [-613.818825909669, 2026.299681476884, 1.32], 21], [[-619.1977267911973, 2030.1245900126135, 1.74], [-610.9851404521046, 2031.3957806446385, 1.5], 21], [[-623.1143800719634, 2024.4042467468416, 1.61], [-611.0872868357183, 2025.5657235165895, 1.41], 21]])
view((22.43,-11.65,2.434),(20.65,.41,2.326),26)
view((11.28,2.86,1.62),(12.4,5.23,1.18),24)
view((20.32,13.92,1.69),(22.71,16.75,1.42),23)
view((-5,18.25,1.86),(.86,12.67,1.74),24)
for y in [7.21,10.61,14.01]:
 for x in [11.11,15.11,19.71,24.31]:
  data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=70;data.shadow_soft_size=.66;data.color=(1,.945,.875)
  ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,3.34)
for x in [23.21,20.31,17.41,14.51]:
 for j in range(4):
  for sgn in [-1,1]:
   u=x+sgn*.996
   B('Price rail',u,12.21,[.448,.867,1.286,1.686][j],.032,5.803,.057,steel)
   for k in range(9):B('Shelf ticket',u-sgn*.024,9.65+.63*k,[.448,.867,1.286,1.686][j],.017,.184,.054,linen if k%3 else ochre)
view((23.12,9.05,1.68),(23.27,14.85,1.35),21)
view((29.4,-6.9,3.41),(23.4,.4,3.27),32)
