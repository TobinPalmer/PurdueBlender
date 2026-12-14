origin(14,-570,-1.968)
level='Hansen and Mallett theatre systems'
for ob in list(bpy.context.scene.objects):
 if ob.type=='MESH' and ('Hansen theatre' in ob.name or 'Mallett blue' in ob.name) and ob.name.endswith('seat'):
  soften(ob,.024)
velvet=mat('Pleated stage velour',(.009,.007,.011))
for y in (25.2,28.65,32.1):
 rod('Leg batten',(65,y,8.54),(83,y,8.54),.045,steel,i)
 for x in (65,79.94):
  for j in range(19):
   B('Masking returns',x+.084*j,y,4.4,.145,.037,8.36,velvet,(-1)**j*.96)
 for x in (66,74,82):rod('Lift line',(x,y,8.54),(x,y,20.12),.014,frame,i)
 B('Valance',74.2,y,8.03,14,.075,.98,velvet)
for y,z,xs,sg in [(y,7.76,range(65,84,2),1) for y in (13,17.22,21.44)]+[(y,6.09,range(54,65,2),sg) for y,sg in [(44.22,1),(55.1,-1)]]:
 for x in xs:
  B('C clamp',x,y,z-.095,.064,.09,.23,steel)
  for s in (-1,1):B('Yoke',x+s*.176,y,z-.31,.025,.069,.34,frame)
  def p(t):return x,y+sg*t,z-.46-.72*t
  for l,r,h,m in [(-.22,.07,.17,frame),(.07,.32,.118,dark),(.32,.36,.139,steel),(.36,.365,.101,light)]:
   rod('Profile lantern',p(l),p(r),h,m,i,16)
for y in (13,17.22,21.44):
 for s in (-.38,.38):
  for z in (8.42,8.96):rod('Catwalk guard',(60.7,y+s,z),(85.2,y+s,z),.025,frame,i)
  for j in range(18):B('Guard upright',60.7+1.44*j,y+s,8.45,.04,.04,1.05,frame)
for x,y,z,w in [(x,y,6.6,660) for x in (68,74,80) for y in (15,21,28)]+[(x,y,5.1,420) for x in (55,62) for y in (45,51,56)]:
 bulb=bpy.data.lights.new('House wash','POINT');bulb.energy=w;bulb.shadow_soft_size=1.3;bulb.color=(1,.85,.7)
 ob=bpy.data.objects.new('Pendant diffuser theatre wash',bulb);i.objects.link(ob);ob.location=xyz(x,y,z);ob.visible_glossy=False
view((23,-18,2.1),(57,6.3,4.3),23)
view((48.8,7.13,1.67),(44.37,11.5,2.6),17)
view((46,12.7,4.32),(44.7,5.9,4.6),18)
view((36.0,11.35,1.78),(39.65,17.71,2.0),25)
view((63.0,7.2,1.67),(74.2,10.05,1.95),25)
view((74.15,24.19,1.89),(74.2,15.4,2.99),18)
view((74.2,12.8,4.38),(74.2,28.3,4.08),19)
view((58.58,35.41,1.72),(58.58,40.55,1.86),24)
view((52.72,57.38,5.54),(60.4,49.92,1.38),20)
view((34.0,49.32,1.76),(37.1,42.23,2.40),22)
level='Rueff and movement studios'
mirror=mat('Silvered dance glass',(.83,.86,.88))
bs=mirror.node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=1.;bs.inputs['Roughness'].default_value=.039
for l,r in [(33.12,40.01),(42.01,49.39)]:
 x=(l+r)/2
 for j in range(6):B('Studio mirror',l+(j+.5)*(r-l)/6,39.402,1.359,(r-l)/6-.009,.013,2.165,mirror)
 for z in (.23,2.5):B('Cherry fascia',x,39.426,z,r-l,.119,.09,wood)
 for j in range(12):B('Stepped acoustic cove',x,39.42+j*.06,2.589+j*.034,r-l,.062,.09,cream)
 for j in range(3):
  for y in (41.5,45,48.5):
   u=x+(j-1)*2.42
   B('Studio troffer',u,y,7.98,.62,1.24,.13,frame)
   B('Opal lens',u,y,7.906,.57,1.19,.023,light)
   for s in (-.44,.44):rod('Fixture stem',(u,y+s,8),(u,y+s,9.3),.013,steel,i)
for j,x in enumerate([35.98,37.55,39.25,49.45,51.05,53.18]):
 for k in range(9):
  h=.21+.26*sin(k*.65+j)**2
  B('Print series',x+(k-4)*.07,18.442,1.63+h/2+.12*cos(k*.4+j),.064,.009,h,[teal,cream,navy,gold,coral][(j+k//3)%5])
 B('Wall card',x+.49,18.46,1.4,.123,.019,.071,white)
for x,y,z,w in [(x,7,3.19,165) for x in (62,67,72,77,82)]+[(x,45,6.8,930) for x in (36,45)]+[(45,10,7.5,475),(38,15,3.6,210),(51,15,3.6,210),(58.5,38.8,2.77,82)]:
 bulb=bpy.data.lights.new('Public rooms','POINT');bulb.energy=w;bulb.shadow_soft_size=.94;bulb.color=(1,.91,.8)
 ob=bpy.data.objects.new('Pendant diffuser public rooms',bulb);i.objects.link(ob);ob.location=xyz(x,y,z);ob.visible_glossy=False
view((40,6.58,1.7),(45.8,10,2.55),19)
view((66,6.38,1.6),(62,7.63,1.65),23)
for j,(x,y) in enumerate([(36.7,14.58),(39.1,16.34),(49.9,13.75),(53.2,15.65)]):
 disk('Exhibit base',x,y,1.084,.204,.048,frame,i)
 for k in range(25):
  B('Helical study',x,y,1.122+.028*k,.277+.12*cos(.31*k+j),.093,.029,[gold,teal,coral,wood][j],.145*k)
