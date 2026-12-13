# Keep the established perimeter and set exterior glass separately from the lab partitions.
level='Envelope'
coating=mat('Blue-green insulated glass',(.039,.106,.126),.14,.31)
bs=coating.node_tree.nodes.get('Principled BSDF')
bs.inputs['Transmission Weight'].default_value=.32
bs.inputs['Coat Weight'].default_value=.42
bs.inputs['Coat Roughness'].default_value=.088
bronze=mat('Dark anodized cap',(.103,.083,.058),.27,.67)
for ob in list(asset.all_objects):
 if not ob.name.startswith(('ARMS_SP_MainBar_glass','ARMS_SP_Atrium_glass','ARMS_SP_SW_Wing_glass','ARMS_SP_SE_Wing_glass')):continue
 for slot in ob.material_slots:
  if slot.material and 'Glass' in slot.material.name:slot.material=coating
 seen=set()
 for p in ob.data.polygons:
  if len(p.vertices)!=4:continue
  vs=[ob.matrix_world@ob.data.vertices[j].co for j in p.vertices]
  lo,hi=[f(v.z for v in vs)for f in (min,max)]
  if hi-lo<1.15:continue
  v1,v2=sorted(vs,key=lambda v:v.z)[:2]
  span=v2-v1;w=span.length
  if w<.55 or abs(span.z)>.025:continue
  angle=math.atan2(span.y,span.x)
  x,y,z=sum(vs,Vector())/4
  for end in (v1,v2):
   key=tuple(round(v,2)for v in (end.x,end.y,lo,hi))
   if key in seen:continue
   seen.add(key)
   B('Jamb',end.x,end.y,z,.089,.331,hi-lo,bronze,angle)
   for side in [-1,1]:
    B('Extrusion',end.x+side*.17*sin(angle),end.y-side*.17*cos(angle),z,.055,.032,hi-lo,steel,angle)
  for f in [lo,hi]:B('Drip edge',x,y,f,w,.322,.076,bronze,angle)
  if w>2.45 and hi-lo>4:
   for k in range(1,math.ceil(w/1.91)):
    u=v1+span*k/math.ceil(w/1.91)
    B('Cap bar',u.x,u.y,z,.056,.153,hi-lo,bronze,angle)
# The existing long upper service deck is at +21.38.
for x in [-31,-14,4,24,35]:
 for y in [1.45,6.2]:
  B('Plinth',x,y,21.513,4.35,2.48,.27,frame)
  B('Plant casing',x,y,21.973,4.18,2.28,.65,steel)
  for j in range(10):B('Louver',x,y-1.154,21.687+j*.06,4.07,.063,.03,frame)
  for dx in [-1,1]:
   disk('Fan well',x+dx,y,22.307,.8,.049,frame)
   for j in range(8):B('Guard',x+dx,y,22.349,1.59,.034,.023,silver,j*pi/8)
   disk('Cap',x+dx,y,22.39,.115,.085,steel)
level='Lecture room'
for ob in list(asset.all_objects):
 if not ob.name.startswith(('ARMS_Aud1010_Chair_','ARMS_SP_Int_F_AudChair_')):continue
 tops=[(v,w,d,theta)for v,w,d,theta in faces(ob) if .36<w<.52 and d<.104]
 if not tops:continue
 (x,y,z),w,d,theta=max(tops,key=lambda v:v[0].z)
 # Orient the moulded back away from the stage.
 if sin(theta)*(-63.62-x)-cos(theta)*(-17.12-y)>0:theta+=pi
 def back(u,v,h,width,depth,height,m,turn=0):
  B('Backrest',x+u*cos(theta)+v*sin(theta),y+u*sin(theta)-v*cos(theta),z+h,width,depth,height,m,theta+turn)
 for k in range(-4,5):
  u=k*w/9
  back(u,.038-.54*u*u,-.149-.35*u*u,w/9+.004,.045,.379,navy,-u)
 back(0,.064,-.076,.123,.009,.062,gold)
 for k in [-1,1]:
  back(k*.224,-.158,-.237,.039,.282,.045,frame)
  back(k*.224,-.06,-.321,.033,.039,.17,steel)
for k in range(5):
 ob=bpy.data.objects['ARMS_Aud1010_Desk_'+str(k)]
 (x,y,z),w,d,theta=max(faces(ob),key=lambda v:v[0].z)
 for j in range(6):
  t=w*((j+.5)/6-.5)
  B('Power inset',x+t*cos(theta),y+t*sin(theta),z+.005,.139,.063,.01,frame,theta)
  for u in [-.039,.039]:B('Socket',x+(t+u)*cos(theta),y+(t+u)*sin(theta),z+.013,.035,.033,.01,steel,theta)
# Conform seams and hatch surrounds to the profile of the suspended exhibition model.
level='Atrium'
profile=[(7.8,1.92),(8.5,1.77),(9.85,1.28),(10.56,.62),(10.78,.53)]
def point(t,z,delta=.009):
 for (z0,r0),(z1,r1) in zip(profile,profile[1:]):
  if z0<=z<=z1:
   radius=r0+(r1-r0)*(z-z0)/(z1-z0)+delta
   return (-35.5+radius*cos(t),-5.8+radius*sin(t),z)
for z in [7.84,8.49,9.85,10.56]:
 for k in range(48):
  rod('Panel seam',point(k*pi/24,z),point((k+1)*pi/24,z),.012,steel,N=6)
for k in range(16):
 t=k*pi/8
 for (z0,_),(z1,_) in zip(profile,profile[1:]):
  rod('Panel seam',point(t,z0),point(t,z1),.009,frame,N=6)
for t in [.12,1.46,3.94,5.64]:
 for k in range(24):
  def oval(j,r):return point(t+r*.159*cos(j*pi/12),9.47+r*.213*sin(j*pi/12),.026)
  rod('Exhibit trim',oval(k,1),oval(k+1,1),.023,silver,N=8)
  rod('Glazing',oval(k,.9),point(t,9.47,.03),.028,vision,N=6)
level='Lab corridor'
for j,(x,w) in enumerate([(-45.38,1.83),(-40.69,3.68),(-36.06,1.62),(-31.46,3.83),(-27.02,1.66),(-23.51,1.75)]):
 B('Recessed display',x,11.648,7.48,w,.152,1.43,frame)
 B('Display felt',x,11.558,7.48,w-.09,.05,1.34,navy)
 label(['DESIGN','STRUCTURES','FLIGHT','MATERIALS','SYSTEMS','RESEARCH'][j],x,11.51,7.948,.149,linen)
 for k in range(3):
  u=x+(k-1)*w*.295
  B('Study panel',u,11.505,7.341,w*.256,.027,.794,linen)
  for m in range(5):B('Caption',u,11.485,7.096+.048*m,w*(.181-.022*(m%3)),.019,.015,frame)
  for m in range(7):B('Plot',u+(m-3)*w*.028,11.483,7.489+.066*sin(j+m),w*.021,.017,.147+.099*sin(j+m),teal if m%3 else ochre)
 B('Picture light',x,11.52,8.23,w,.19,.034,light)
for k in range(13):
 x=-46.97+1.928*k
 y=9.31 if k%2 else 11.42
 B('Ceiling reveal',x,y,9.96,1.73,.211,.08,frame)
 B('Slot light',x,y,9.907,1.57,.104,.029,light)
for ob in list(asset.all_objects):
 if not ob.name.startswith('ARMS_SP_Int_F_lab_'):continue
 for (x,y,z),w,d,theta in faces(ob):
  if abs(w-3.6)>.01 or abs(d-1.5)>.01:continue
  for signum in [-1,1]:
   u=x+signum*(cos(theta)+.48*sin(theta));v=y+signum*(sin(theta)-.48*cos(theta))
   study(u,v,z,theta if signum>0 else theta+pi)
view((-96,43,2.7),(-70,8,8),25)
view((-30,-32,2),(-34,-12.5,6.5),28)
view((-46.6,-3.2,7.55),(-30,-7,7.9),19)
view((-41,-2.1,9.7),(-35.5,-5.8,9.14),31)
view((-53.554,-28.825,5.43),(-61.21,-19.75,1.45),18)
view((-26.2,10.38,7.58),(-45,10.05,7.56),21)
view((-38.95,7.87,7.69),(-37.12,5.65,7.14),20)
view((-55.5,2.5,1.65),(-67,11,4.2),16)
level='Auditorium projection'
theta=math.radians(40.7)
def slide(u,h,offset=.152):
 return (-63.622+u*cos(theta)+offset*sin(theta),-17.119+u*sin(theta)-offset*cos(theta),h)
B('Projection field',*slide(0,4.05),8.83,.032,3.26,navy,theta)
label('PURDUE',*slide(-1.87,4.51,.182),.772,linen,theta)
label('ENGINEERING',*slide(-1.87,3.89,.182),.287,gold,theta)
B('Rule',*slide(-1.87,3.58,.181),3.22,.023,.032,gold,theta)
for k in range(29):
 t=k*pi/14.5
 for off in [-.48,.48]:
  def orbit(a):return slide(2.09+1.65*cos(a),4.05+.56*sin(a)+off*cos(a),.187)
  rod('Orbit',orbit(t),orbit(t+pi/14.5),.018,gold if off>0 else linen,N=6)
for x in [-45.45,-37.45,-29.45,-24.65]:
 for sgn in [-1,1]:
  u=x-.79*sgn;y=5.55-.51*sgn
  B('Bench instrument',u,y,7.092,.59,.37,.332,frame)
  B('Meter face',u,y-.191*sgn,7.089,.56,.028,.285,silver)
  B('Trace panel',u,y-.209*sgn,7.112,.41,.018,.181,teal)
  for k in range(16):B('Trace',u-.173+k*.023,y-.221*sgn,7.112+.05*sin(.64*k),.017,.01,.028,light)
  for j in [-1,1]:B('Selector',u+j*.244,y-.221*sgn,7.101,.043,.046,.043,frame)
 for j in [-1,0,1]:
  B('Pedestal drawer',x+1.237,4.808,6.444+j*.246,.893,.089,.233,steel)
  B('Pull',x+1.237,4.74,6.46+j*.246,.485,.064,.048,bronze)
