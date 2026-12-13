origin(0,0)
import bmesh
level='Commons'
for ob in list(asset.all_objects):
 if ob.name=='LWSN_R05_ochre':
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co
   if 1.44<p.z<1.47:p.z=1.38;v.co=ob.matrix_world.inverted()@p
 if ob.name=='LWSN_R8_Floor_3_Plan_Derived_Partitions':
  bm=bmesh.new();bm.from_mesh(ob.data)
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if -36.71<(ob.matrix_world@v.co).y< -36.47 and -12.07<(ob.matrix_world@v.co).x< -1.39],context='VERTS')
  bm.to_mesh(ob.data);bm.free()
 if ob.name=='LWSN_R05_serverglass':
  for m in ob.data.materials:
   if not m or not m.use_nodes:continue
   for p in m.node_tree.nodes:
    if p.type=='BSDF_PRINCIPLED':p.inputs['Roughness'].default_value=.37;p.inputs['Specular IOR Level'].default_value=.21
storey('Port Café',.9,4.5)
B('Back bar',-5.02,-37.43,1.43,.57,5.72,1.06,wood)
B('Counter',-4.98,-37.43,1.98,.69,5.77,.086,frame)
for j in range(4):
 y=-35.4-j*1.34
 B('Menu',-5.261,y,3.12,.082,1.26,1.42,navy)
 label(['COFFEE','TEA','BAKERY','SPECIALS'][j],-5.199,y,3.58,.172,gold,pi/2)
 for k in range(7):B('Menu item',-5.204,y-.092,3.33-k*.109,.027,.79-k*.036,.022,white)
 B('Station',-3.23,y,1.44,.818,1.338,1.08,wood)
 B('Granite',-3.23,y,2,.934,1.339,.077,frame)
 for k in range(13):B('Reeding',-2.8,y-.601+.099*k,1.46,.056,.055,.971,dark)
 pendant(-3.18,y,1.61,.212)
 for u in (-.24,0,.24):
  disk('Cup',-3.06,y+u,2.138,.07,.191,linen)
  disk('Lid',-3.06,y+u,2.238,.076,.019,dark)
for y in (-35.81,-38.15):
 B('Espresso machine',-4.95,y,2.39,.512,1.05,.714,steel)
 B('Group heads',-4.675,y,2.52,.081,.84,.124,frame)
 for dy in (-.245,.245):rod('Handle',(-4.65,y+dy,2.44),(-4.45,y+dy,2.42),.033,dark)
for x in (-.68,2.65):
 for y in (-35.36,-37.71,-40.68):
  if x<0 and y<-40:continue
  disk('Maple table',x,y,1.68,.607,.082,wood)
  disk('Pedestal',x,y,1.27,.069,.74,frame)
  disk('Foot',x,y,.94,.325,.077,frame)
  for j in range(3):
   t=j*2*pi/3
   chair(x-.892*sin(t),y+.892*cos(t),t,navy)
  books(x,y,1.721)
for j in range(8):
 t=(j+.5)*pi/16
 x=2.55+2.5*sin(t);y=-36.26+2.5*cos(t)
 B('Cafe glass',x,y,2.53,.484,.047,3.04,glass,-t)
 for z in (1.022,4.02):B('Cafe mullion',x,y,z,.499,.118,.132,steel,-t)
label('PORT  CAFÉ',1.26,-32.972,3.16,.409,gold,pi)
storey('3102',10,3.98)
mahogany=mat('Cherry',(.196,.056,.026))
block('Meeting carpet',-15.16,-.344,-42.11,-31.23,10.001,10.024,blue)
block('Acoustic ceiling',-15.14,-.364,-42.19,-31.14,13.81,13.92,cream)
wall('y',-.43,-41.6,-34.8,[],cream)
B('Partition track',-5.98,-36.63,13.772,.147,10.69,.124,steel)
for j in range(11):B('Folding panel',-5.899,-41.31+.911*j,11.84,.169,.888,3.62,cream)
def swivel(x,y,t):
 disk('Gas lift',x,y,10.24,.048,.45,steel)
 for j in range(5):
  ang=2*pi*j/5
  B('Star foot',x+.136*cos(ang),y+.136*sin(ang),10.118,.292,.042,.038,frame,ang)
  disk('Caster',x+.257*cos(ang),y+.257*sin(ang),10.067,.045,.082,frame)
 B('Leather seat',x,y,10.51,.54,.521,.128,frame,t)
 B('Leather back',x-.231*sin(t),y+.231*cos(t),10.815,.527,.103,.613,frame,t)
 for j in (-1,1):
  B('Arm',x+j*.281*cos(t),y+j*.281*sin(t),10.74,.051,.402,.046,frame,t)
  B('Support',x+j*.281*cos(t),y+j*.281*sin(t),10.608,.043,.048,.253,steel,t)
for x,w,n in [(-10.56,5.96,8),(-3.19,3.12,4)]:
 for side in [-1,1]:
  u=x+side*w/2
  for j in range(4):
   y=-39.09+j*1.56
   table(u,y,.74,1.556,mahogany)
   for v in (-.39,.39):swivel(u+.743*side,y+v,-side*pi/2)
  for y in (-40,-37.6,-35.2,-32.8):panel(x+side*w*.326,y,2.05 if w>4 else 1.52)
 table(x,-40.248,w+.74,.742,mahogany)
 for j in range(n):swivel(x+(j-(n-1)/2)*.776,-41.012,pi)
 B('Whiteboard',x,-31.315,11.89,w,.087,1.32,white)
 for z in (11.21,12.57):B('Board trim',x,-31.376,z,w+.107,.082,.053,steel)
 for j in range(5):B('Markers',x-.42+j*.21,-31.43,11.257,.16,.036,.03,[wine,blue,pine,navy,dark][j])
for j in range(6):
 t=(j-2.5)*.124
 B('Bow credenza',-7.28+10.66*sin(t),-41.86+10.66*(1-cos(t)),10.438,1.31,.46,.828,wood,t)
storey('Chappell',10,3.98)
slab(-.23,4.59,-41.49,-33.43,rug)
ceiling(-.23,4.59,-41.49,-33.43)
kitchen(.21,-33.45,4)
lounge(2.16,-38.61,teal)
pendant(2.16,-38.61,1.19,.396)
plant(4.16,-40.93)
art(1.66,-41.493,11.73,2.87,1.52)
for x,y,z in [(-10.22,-36.9,13.04),(-3.26,-36.4,13.04),(2.1,-37,13.09),(-1,-36.2,4.22),(2.62,-39.74,4.19)]:
 data=bpy.data.lights.new('Room fill','POINT');data.energy=384;data.shadow_soft_size=1.23
 ob=bpy.data.objects.new('Pendant diffuser Lawson',data);i.objects.link(ob);ob.location=(x,y,z);ob.visible_glossy=False
view((59,-13,7.8),(12,-9,7.7),43)
view((33.3,-66.8,2.35),(10.4,-38.3,6.8),35)
view((-6.2,-76,7.4),(-5.3,-41.5,7.45),43)
view((9.4,-7.5,2.45),(.6,-11.75,4.4),17)
view((7.81,-30.01,2.5),(3.13,-32.97,2.98),17)
view((3.67,14.2,3.26),(10.5,.58,2.17),17)
view((-7.85,-40.72,11.56),(-11.52,-33.54,11.42),18)
view((-14.77,-32.24,11.51),(-9.65,-39.88,11.36),21)
view((2.21,-33.63,2.49),(-3.46,-37.99,2.02),20)
view((4.06,-40.37,11.71),(1.13,-33.85,11.42),23)
level='Tolopka'
for x,y in [(8.57,-33.06),(5.38,-36.23)]:
 for z in (12.06,12.395):disk('Sconce rim',x,y,z,.127,.042,steel)
 for k in range(4):
  t=k*pi/2;B('Sconce grille',x+.114*cos(t),y+.114*sin(t),12.23,.016,.016,.366,frame)
for p,q in [((4.81,-42.177),(8.82,-42.177)),((8.82,-42.177),(14.508,-36.49)),((14.508,-36.49),(14.508,-33.89))]:
 dx,dy=q[0]-p[0],q[1]-p[1];length=math.hypot(dx,dy);n=math.ceil(length/1.19)
 B('Parapet coping',p[0]+dx/2,p[1]+dy/2,10.771,length,.328,.083,stone,math.atan2(dy,dx))
 for k in range(n):
  x=p[0]+k*dx/n;y=p[1]+k*dy/n
  rod('Rail return',(x,y,10.796),(x+.065*dy/length,y-.065*dx/length,11.131),.024,steel)
  disk('Base plate',x,y,10.814,.065,.013,steel)
for x,y in [(6.86,-40.48),(9.65,-37.87),(12.37,-35.51)]:
 disk('Terrace pedestal',x,y,10.37,.058,.73,steel)
 disk('Foot',x,y,10.04,.284,.079,frame)
 disk('Outdoor top',x,y,10.758,.5,.074,stone)
 for t in (.785,3.927):
  u=x-.815*sin(t);v=y+.815*cos(t)
  B('Outdoor seat',u,v,10.47,.481,.441,.051,blue,t)
  B('Outdoor back',u-.21*sin(t),v+.21*cos(t),10.693,.48,.039,.444,blue,t)
  for dx in (-.195,.195):
   for dy in (-.183,.183):B('Outdoor legs',u+dx*cos(t)-dy*sin(t),v+dx*sin(t)+dy*cos(t),10.232,.028,.028,.466,steel,t)
for x,y in [(8.67,-43.07),(15.435,-36.33)]:
 for k in range(6):leafball(x+.356*cos(k*pi/3),y+.356*sin(k*pi/3),1.193,.217,pine if k%2 else jade)
for j in range(3):
 for k in range(4):
  B('Acoustic panel',-13.98+2.3*k,-31.264,10.31+j*.3,2.24,.074,.286,wood)
for x,y,z,power in [(3,-32,3.71,210),(7,-28,3.5,295),(6,-10,6.6,1030),(10,-16,6,586),(7,-3,4,415),(8,6,4.03,850),(-8,-40,12.96,242),(2,-39,12.72,244)]:
 data=bpy.data.lights.new('Cove wash','POINT');data.energy=power;data.shadow_soft_size=1.39
 ob=bpy.data.objects.new('Pendant diffuser commons',data);i.objects.link(ob);ob.location=(x,y,z);ob.visible_glossy=False
view((5.51,-41.26,11.69),(11.56,-35.37,10.91),21)
view((21.91,-50.7,2.16),(10.45,-40.71,3.87),28)
for ob in list(asset.all_objects):
 if ob.name=='LWSN_SP_curtain':
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co
   if p.y<-42.52 and 11.3<p.z<11.35:
    p.z=12.81+.24*sin(p.x*.71);v.co=ob.matrix_world.inverted()@p
 if ob.name=='LWSN_SP_glass':
  ob.data.materials.append(glass)
  for f in ob.data.polygons:
   p=ob.matrix_world@f.center
   if p.y< -42.61 and -11.33<p.x<.93 and p.z>11.25:f.material_index=len(ob.data.materials)-1
level='Conference'
for k in range(25):B('Ceiling runner',-15.08+.609*k,-36.65,13.798,.023,10.9,.029,stone)
for k in range(18):B('Ceiling cross tee',-7.74,-41.94+k*.609,13.797,14.79,.023,.029,stone)
for x in (-10.56,-3.19):
 for j in range(3):
  B('Vent',x+j*.067,-36.2,13.774,.038,7.38,.026,frame)
for x in (-13.55,-7.56,-4.76,-1.62):
 for y in (-38.82,-36.74,-34.29):B('Cable port',x,y,10.821,.109,.186,.017,frame)
for x in (3.9,9.3,14.23):
 data=bpy.data.lights.new('Lecture lamp','POINT');data.energy=260;data.shadow_soft_size=.98
 ob=bpy.data.objects.new('Pendant diffuser lecture',data);i.objects.link(ob);ob.location=(x,8,4.03);ob.visible_glossy=False
view((-8.3,-37.1,11.48),(-6.2,-41.75,11.5),19)
