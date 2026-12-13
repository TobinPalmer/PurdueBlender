from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='ea7f1dc63316531f9590a00a747861bb4b71baf706a0436e0ad4e7b7d263d7a5'
orient(0)
merch=[navy,moss,wood,blue,gold,linen,mat('Claret',(.37,.028,.016))]
for o in list(asset.all_objects):
 n=o.name
 if n.startswith(('service stair','upper floor east north','r03 porch step')):bpy.data.objects.remove(o,do_unlink=True);continue
 if o.type=='FONT':o.data.materials.clear();o.data.materials.append(light);continue
 if o.type!='MESH':continue
 x,y,z=(o.matrix_world@Vector(o.bound_box[0])+o.matrix_world@Vector(o.bound_box[6]))/2
 if n.startswith('annex ceiling diffuser'):o.data.materials[0]=light
 if n.startswith('annex fixture shelf'):
  for k in [-1,1]:
   for j in range(14):
    u=x-.78+j*.119;h=.205+((j+int(10*z))%4)*.018
    B('Binders',u,y+.155*k,z+.026+h/2,.108,.24,h,merch[(3*j+int(z*5)+k)%7])
    B('Spine band',u,y+.279*k,z+.085,.101,.012,.026,linen)
  for side in [-.87,.87]:B('Bookend',x+side,y,z-.16,.046,.64,.31,dark)
 if n.startswith('book volume'):o.data.materials[0]=merch[int(81*x+43*y+14*z)%7]
 if n.startswith(('r03 west opening glazing','south glass','r03 recessed entrance glass','r03 splayed glass','tower faceted panel')):o.data.materials[0]=glass
 if n.startswith('r03 upper storage shelf'):
  for k in [-1,1]:B('Steel upright',x+k*.81,y,z-.19,.045,.57,.42,frame)
 if n.startswith('r03 stored carton'):B('Inventory slip',x,y-.231,z,.21,.013,.103,linen)
for j in range(3):
 h=.14*(3-j);B('Porch tread',-3.49,-16.58-j*.36,h/2,4.09,.36,h,brick)
B('Threshold',-3.49,-15.88,.245,4.09,1.12,.35,stone)
for x in [-5.44,-1.54]:
 for j in [0,2]:B('Post',x,-16.58-j*.36,.85-.14*j,.047,.05,.91,frame)
 rod('Handrail',(x,-16.49,1.33),(x,-17.42,.98),.033,frame)
for x in [-8,-4.9,-2,1.6,8.2,11,13.7]:
 disk('Canopy lamp',x,-16.99,3.48 if x<5 else 2.93,.154,.076,light)
for y in [-9,-5,-1,3,7,11,15,19]:
 B('Awning light',-14.68,y,3.65,.24,.69,.077,light)
for y in [-8.9,-4.3,.2,4.7]:
 B('Masonry pier',14.08,y,3.33,.36,.51,6.66,brick)
 B('Pier cap',14.08,y,6.69,.51,.62,.18,stone)
B('East course',14.09,0,3.43,.26,19,.28,stone)
B('Service doors',14.06,7,1.39,.13,2.33,2.78,frame)
for j in range(18):B('Roller slat',14.15,7,.16+.14*j,.065,2.24,.113,steel)
for x,y,w,title in [(-6.3,-8,3.74,'CHECKOUT'),(0,14.55,5.6,'TEXTBOOKS'),(10.4,-11.4,2.44,'SUPPLIES'),(-5.1,.36,3.63,'APPAREL')]:
 top=2.65 if x>5 else 2.83
 B('Wayfinding',x,y,top,w,.083,.45,navy)
 label(title,x,y-.066,top,.285,linen)
 for k in [-1,1]:B('Suspender',x+k*w*.41,y,top+.32,.028,.029,.53,steel)
 B('Accent',x,y-.05,top-.19,w,.023,.031,gold)
F=.08;level=1
rect('Stockroom slab',10.75,13.85,-.73,9.3,3.35,.2,stone)
for j in range(18):
 y=-7.29+j*.365;z=F+(j+1)*3.37/18
 B('Stock stairs',12.1,y,z-.094,1.36,.365,.188,wood)
 for x in [11.47,12.73]:B('Newel',x,y,z+.46,.049,.049,.92,frame)
for x in [11.47,12.73]:
 rod('Stock handrail',(x,-7.29,1.186),(x,-1.085,4.37),.047,steel)
for x in [10.77,13.79]:
 B('Guard',x,-4.12,3.94,.06,6.76,.98,steel)
B('Landing',12.3,-.817,3.36,3.1,.19,.18,stone)
level=2;F=3.45;H=3.19
for x in [7.23,8.97]:
 for y in [3.6,4.4]:B('Workbench legs',x,y,3.65,.09,.09,.41,frame)
for x in [7.15,10.65]:
 for y in [1,5.9]:B('Warehouse light',x,y,6.42,.48,2.11,.11,light)
for j in range(4):
 B('Shipment',6.4+j*1.61,1.1,3.84,1.36,1.11,.78,rug)
 B('Packing tape',6.4+j*1.61,1.1,4.24,.09,1.11,.024,linen)
for x in [6,9.8,13.6,17.4]:
 for y in [-15,-12,-10.35]:B('Annex batten',x,y,2.87,1.51,.2,.075,light)
B('Stock west closure',5.36,0,5.04,.22,18.97,3.48,brick)
B('Stock floor seam',5.17,0,3.36,.74,18.84,.18,stone)
B('West cap',5.34,0,6.86,.35,19.1,.17,stone)
for x in [-2.8,.4,3.1]:
 for y in [3,7.5,12]:
  for j in range(4):
   z=.245+j*.374
   B('Reverse shelf',x,y+.29,z,1.59,.34,.046,wood)
   for b in range(13):
    xx=x-.71+b*.118;h=.231+.024*((j+b)%4)
    B('Textbook',xx,y+.29,z+.026+h/2,.106,.26,h,merch[(b*2+j)%7])
    B('Title',xx,y+.426,z+.158,.084,.018,.033,white)
  B('Section header',x,y+.25,1.845,1.56,.18,.205,navy)
  label({3:'ARTS',7.5:'SCIENCE',12:'HISTORY'}[y],x,y+.36,1.845,.141,linen,pi)

finish()
