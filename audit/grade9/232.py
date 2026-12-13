origin(0,0)
level='Memorial Gymnasium'
buff=mat('Buff Bedford',(.59,.51,.41))
oak=mat('Oiled corbel',(.085,.041,.019))
for m in bpy.data.materials:
 if not m.use_nodes or not m.name.startswith(('HAAS_New_Bedford','HAAS_New_Pressed')):continue
 for node in list(m.node_tree.nodes):
  if node.type!='BSDF_PRINCIPLED':continue
  slot=node.inputs['Base Color']
  tint=(.84,.743,.602,1) if 'Bedford' in m.name else (.726,.665,.654,1)
  if slot.is_linked:
   links=m.node_tree.links;mix=m.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.95;mix.inputs[2].default_value=tint
   links.new(slot.links[0].from_socket,mix.inputs[1]);links.new(mix.outputs[0],slot)
  else:slot.default_value=tuple(v*w for v,w in zip(slot.default_value,tint))
for ob in list(asset.all_objects):
 n=ob.name
 if n.startswith('HAAS_Rebuild_RailPost') or (ob.type=='CURVE' and 'rail' in n.lower()):remove(ob);continue
 if 'EaveBracket_' in n:
  side=int(n.split('_')[-2])
  l,r,b,t,lo,hi=boxbounds(ob)
  x=(l+r)/2;y=(b+t)/2
  ang={0:0,3:pi/2,4:0,5:-pi/2,8:0,9:-pi/2,10:pi,11:pi/2}[side]+.007
  for u in (-.138,.138):
   for v,z,w,h in [(.04,11.427,.841,.183),(-.04,11.258,.66,.148),(-.155,11.117,.407,.144)]:
    B('Timber corbel',x+v*cos(ang)-u*sin(ang),y+u*cos(ang)+v*sin(ang),z,w,.141,h,oak,ang)
  remove(ob)
 if n.startswith(('HAAS_Detail_StairSolidCheek','HAAS_Detail_StairCheekCap','HAAS_Rebuild_Stair_LowerPier','HAAS_Rebuild_Stair_UpperPier')):
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co
   if p.y>3:p.y+=.37
   elif p.y<-1.94:p.y-=.37
   v.co=ob.matrix_world.inverted()@p
for j in range(5):
 x=13.63+j*1.14
 z=2.31-.515*j
 rod('Rail post',(x,-.413,z-.14),(x,-.413,z+.91),.036,steel)
rod('Rail',(13.52,-.413,3.27),(18.43,-.413,1.055),.045,steel)
rod('Knee rail',(13.63,-.413,2.83),(18.19,-.413,.77),.026,steel)
for y in (-2.15,3.32):
 B('Pier foot',18.23,y,.17,.99,1.09,.34,buff)
 B('Pier cap',18.23,y,.881,.89,1.02,.128,stone)
 B('Inset',18.699,y,.572,.046,.72,.367,buff)
for y in (-1.28,2.41):
 for j in range(4):
  B('Console',13.16+.04*j,y,5.736+.145*j,.231+.083*j,.38+.029*j,.137,buff)
for x,y in [(13.051,4.43),(13.111,-3.3)]:
 for j in range(3):B('Fluting',x,y+.115*(j-1),9.99,.097,.064,.714,buff)
 for z in [9.54,10.46]:B('Relief',x,y,z,.14,.47,.097,buff)
B('Carved panel',13.125,.569,7.414,.07,3.65,.68,buff)
label('MEMORIAL GYMNASIUM',13.168,.569,7.42,.261,dark,pi/2)
for y in [.294,.842]:
 for z in (3.01,3.58):
  B('Door bevel',12.327,y,z,.062,.36,.466,wood)
  B('Field',12.364,y,z,.037,.292,.39,dark)
for y in (.486,.635):B('Pull',12.443,y,3.43,.065,.034,.397,gold)
for j in range(3):
 storey('Haas '+str(j),.15+3.73*j,3.73)
 for k,lo in enumerate([-22.95,-12.75,-2.55,7.85,18.35]):
  for x in [-20.55,-3.92]:
   if x>-10 and k==2 or x<-10 and k==4:continue
   for row in (0,1,2):
    if j!=1 and k!=4:study(x+2.65*(row-1),lo+1.65*row,F+.819)
   for dx in [-2.9,0,2.9]:
    B('Beam cap',x+dx,lo+1.4,F+3.438,.141,5.95,.242,wood)
 for y in (-18.72,-8.83,4.68,14.7):
  B('Directory',-15.01,y,F+1.7,.1,1.49,.816,navy)
  label('HAAS   /   0'+str(j+1),-14.944,y,F+1.85,.139,linen,pi/2)
  for k in range(4):B('Index',-14.948,y,F+1.658-.068*k,.032,.979-.099*k,.021,gold)
 for x in (4.8,7.17):
  B('Keyboard',x,4.67,F+1.123,.395,.148,.027,frame)
 books(6,4.31,F+1.116)
views.extend([[[2.8, -1.3, 1.78], [6.0, 5.3, 1.68], 21], [[-23.9, -24.4, 1.86], [-20, -16, 1.54], 21], [[-17.3, 16.8, 5.55], [-20.8, 22.0, 5.15], 21], [[-12, -17, 1.8], [-12, 1, 1.5], 21]])
view((35,-8,5.24),(13,.34,5.89),31)
view((21,1.45,3.59),(12.79,.59,5.05),29)
view((-37,17,3),(-26,12,2.36),25)
view((-16.96,-20.47,5.69),(-21.75,-17.54,5.47),22)
import bmesh
for ob in list(asset.all_objects):
 if ob.name.startswith('Fitout 1 Finished floor Oak'):remove(ob);continue
 if ob.name.startswith(('Fitout Detail Binding','Fitout Detail Pages','Fitout Detail Inlay')):
  bm=bmesh.new();bm.from_mesh(ob.data)
  cut=[v for v in bm.verts if 4.5<(ob.matrix_world@v.co).z<5.41 or (ob.matrix_world@v.co).y>17 and (ob.matrix_world@v.co).x>-9]
  bmesh.ops.delete(bm,geom=cut,context='VERTS')
  bm.to_mesh(ob.data);bm.free()
 if ob.name.startswith(('Fitout 0 Light housing','Fitout 0 Diffuser')):
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co
   if p.x>8 and abs(p.y)<.5:
    p.y-=3.52;v.co=ob.matrix_world.inverted()@p
storey('Split entry',3.88,3.73)
block('Landing',10.43,12.45,-.91,1.97,2.14,2.38,stone)
for j in range(14):
 x=6.23+j*.3
 block('Lower flight',x,x+.301,-.91,1.97,.15,.15+(j+1)*2.23/14,stone)
 B('Nosing',x,.53,.15+(j+1)*2.23/14,.046,2.88,.021,frame)
for j in range(10):
 y=1.97+j*.29
 block('Upper flight',10.43,12.26,y,y+.29,2.19,2.38+(j+1)*.15,stone)
 B('Nosing',11.345,y,2.38+(j+1)*.15,1.84,.045,.017,frame)
# Open the return flight in the second deck and join the top landing.
for l,r,b,t in [(1.87,12.72,-8.55,-.91),(1.87,7.26,-.91,1.97),(1.87,10.43,1.97,4.87),(1.87,12.72,4.87,9.42),(12.26,12.72,1.97,4.87)]:slab(l,r,b,t)
for y in [-.91,1.97]:
 for k in range(14):
  x=6.36+.3*k;z=.15+(k+1)*2.23/14
  B('Balusters',x,y,z+.444,.041,.041,.909,frame)
 rod('Lower rail',(6.36,y,1.205),(10.43,y,3.34),.043,wood)
for x in [10.45,12.24]:
 for k in range(10):
  B('Balusters',x,2.08+.29*k,2.98+.15*k,.042,.042,.917,frame)
 rod('Return rail',(x,2,3.38),(x,4.82,4.84),.041,wood)
rail(9.99,-.91,5.44);rail(8.85,1.97,3.16)
for x,y in [(7.26,-.91),(10.36,1.97),(12.32,1.97)]:
 for k in range(16):B('Guard',x,y+k*.19,4.4,.04,.04,1.05,frame)
 B('Guard cap',x,y+1.44,4.93,.083,2.88,.09,wood)
for y in [.18,.97]:
 B('Inner oak panels',12.022,y,3.22,.09,.72,1.53,wood)
 B('Inner vision',12.022,y,4.54,.095,.62,.874,vision)
 B('Inner rail',11.95,y,3.55,.093,.674,.052,steel)
B('Inner stile',11.995,.575,3.83,.11,.087,2.91,dark)
for y in (10.22,13.71):
 for x in (-30.99,-29.48,-28,-26.55):
  B('West railing',x,y,1.3+(x+31.21)*.241,.052,.052,.94,frame)
 for z in (1.47,1.77):rod('West railing',(-31.0,y,z+.05),(-26.55,y,z+1.12),.034,frame)
for j in range(3):
 for x,y in [(6,2.46),(-20.55,-20),(-20.55,21),(-12,-7),(-12,8),(-4,-21),(-4,19)]:
  bulb=bpy.data.lights.new('Haas light','POINT');bulb.energy=248;bulb.shadow_soft_size=1.36
  ob=bpy.data.objects.new('Pendant diffuser Haas',bulb);i.objects.link(ob);ob.location=(x,y,3.17+j*3.73);ob.visible_glossy=False
view((3.52,-.58,1.78),(11,.87,2.83),22)
