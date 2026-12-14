origin(0,0)
level='Third Street retail'
for ob in list(bpy.context.scene.objects):
 if ob.name.startswith(('Fitout Detail Clerestory hood','Fitout Detail Fin ','Fitout_Detail_Clerestory_hood','Fitout_Detail_Fin_')):remove(ob)
assert not any('Clerestory hood' in ob.name for ob in bpy.context.scene.objects)
masonry(bpy.data.materials['PKRW_Brick'])
for l,r in [(-40.76,-29.51),(-17.36,-6.7)]:
 x=(l+r)/2
 B('Storefront sunshade',x,-30.73,3.64,r-l,1.59,.108,frame)
 B('Aluminum edge',x,-31.53,3.648,r-l,.049,.149,steel)
 for j in range(6):
  u=l+.19+j*(r-l-.38)/5
  rod('Tieback',(u,-30,4.52),(u,-31.44,3.69),.025,steel,i)
  B('Tie shoe',u,-30.018,4.52,.123,.189,.18,frame)
  B('Recessed lens',u,-30.8,3.574,.648,.14,.029,light)
  B('Shopfront astragal',u,-29.95,1.99,.057,.165,3.32,frame)
B('Entry fascia',-21,-31.871,4,6.99,.063,.31,frame)
label('WINIFRED PARKER HALL',-21,-31.91,4,.193,linen)
for x in (-37.6,-35.2):
 for j in range(3):
  u=x-.244+j*.244
  disk('Group head',u,-20.495,1.601,.063,.11,steel,i)
  rod('Portafilter',(u,-20.49,1.572),(u+.067,-20.692,1.57),.022,frame,i)
  disk('Espresso cup',u,-20.53,1.332,.046,.092,white,i)
  disk('Saucer',u,-20.53,1.28,.063,.015,cream,i)
  disk('Cup stack',u,-20.14,1.91,.062,.18,linen,i)
for x in (-39,-38.7,-38.4,-38.1):
 disk('Syrup',x,-20.14,1.421,.055,.34,dark,i)
 disk('Label',x,-20.14,1.42,.057,.157,cream,i)
 disk('Pump',x,-20.14,1.64,.019,.099,steel,i)
 B('Spout',x,-20.19,1.696,.022,.137,.019,steel)
for x,y,z in [(-22.89,-20.7,1.25),(-8.05,-26.73,1.23),(-30.56,-20.1,1.25)]:
 B('Terminal foot',x,y,z+.02,.289,.225,.04,frame)
 B('Upright',x,y,z+.166,.07,.078,.293,steel)
 B('Terminal',x,y,z+.33,.465,.055,.301,frame)
 B('Screen',x,y-.031,z+.33,.438,.011,.271,navy)
 for j in range(6):B('Display lines',x-.04,y-.04,z+.426-.036*j,.276-j*.016,.006,.012,gold if not j else cream)
for x in (-6,-3.95,-8):
 for y in (-21.8,-18.2):
  B('Aisle header',x,y,1.813,1.9,.75,.185,frame)
  label('THIRD STREET MARKET',x,y-.38,1.81,.103,linen)
for x,y in [(1.2,-25.2),(1.2,-21.2)]:study(x,y,.97,.5)
level='Parker suites'
for ob in list(bpy.context.scene.objects):
 if not ob.name.startswith('PKRW_Interior_L') or ob.type!='MESH':continue
 for f in ob.data.polygons:
  if f.normal.z<.99 or len(f.vertices)!=4 or ob.data.materials[f.material_index].name!='PKRW_Bed_Cream':continue
  x,y,z=ob.matrix_world@f.center
  if z<5 or abs(f.area-1.707)>.033:continue
  B('Folded wool throw',x,y-.621,z+.116,.967,.326,.064,navy)
  for j in (-1,1):
   B('Woven border',x,y-.621+j*.106,z+.151,.967,.028,.007,gold)
   B('Fold return',x+j*.486,y-.621,z-.025,.029,.326,.307,navy)
for x,y,z,w in [(-37.5,-25.5,7.19,112),(-24,-26,7.13,96),(-1,-24,7.14,126),(-35,-20,3.8,155),(-6,-22,3.81,162)]:
 bulb=bpy.data.lights.new('Downlight','POINT');bulb.energy=w;bulb.shadow_soft_size=.85;bulb.color=(1,.92,.77)
 ob=bpy.data.objects.new('Pendant diffuser Parker',bulb);i.objects.link(ob);ob.location=(x,y,z);ob.visible_glossy=False
views.extend([[[28, -66, 7.5], [-8, -14, 9], 28], [[-38.8, -28.2, 1.8], [-33.5, -18.2, 1.6], 18], [[-24.8, -28.0, 1.9], [-19.2, -19.2, 1.6], 18], [[3.6, -24.2, 1.9], [-9.5, -20.5, 1.5], 18]])
view((-36,-40,1.8),(-27,-29,3.6),21)
view((-37.57,-28.65,6.13),(-38.5,-24.3,5.83),20)
view((-1,-26.17,6.2),(-1,-21,5.98),21)
view((-36,-22.9,1.68),(-36.8,-20,1.56),25)
view((-24.8,-28,6.22),(-23.5,-24,5.89),20)
# Move wardrobes off the corridor door axes, keeping them clear of twin beds.
moved=set()
for ob in list(bpy.context.scene.objects):
 if not (ob.type=='MESH' and ob.name.startswith('PKRW_Interior_L') and 'Space' in ob.name):continue
 me=ob.data;M=ob.matrix_world;inv=M.inverted();moves={}
 for f in me.polygons:
  if ob.data.materials[f.material_index].name!='PKRW_Walnut' or f.normal.z<.98 or abs(f.area-.468)>.006:continue
  x,y,z=M@f.center
  if z<6 or not any(abs(y-v)<.03 for v in (-24.02,-20.58,6.93,10.17,37.58,40.82)):continue
  dx=1.15 if abs(x+16.72)<.05 else -1.18
  moves[round(x,2),round(y,2),round(z,2)]=dx
 for f in me.polygons:
  x,y,z=M@f.center
  if ob.data.materials[f.material_index].name=='PKRW_Walnut':
   for (u,v,h),dx in moves.items():
    if abs(x-u)<.47 and abs(y-v)<.27 and h-2.04<z<h+.02:
     for k in f.vertices:
      p=M@me.vertices[k].co
      if abs(p.x-u)<.48:me.vertices[k].co=inv@(p+Vector((dx,0,0)))
     break
  elif ob.name=='PKRW_Interior_L2_Space' and -25.36<x<-22.64 and -24.86<y<-23.94 and 4.665<z<5.6:
   for k in f.vertices:moved.add(k)
 for k in moved:me.vertices[k].co=inv@(M@me.vertices[k].co+Vector((-1.945,.19,0)))
 moved.clear()
 for (x,y,z),dx in moves.items():
  sy=1 if any(abs(y-v)<.03 for v in (-20.58,10.17,40.82)) else -1
  for j in [-1,1]:
   B('Wardrobe panel',x+dx+j*.218,y+sy*.271,z-1,.422,.024,1.947,wood)
   B('Wardrobe pull',x+dx+j*.044,y+sy*.307,z-1,.022,.054,.224,steel)
art(-26,-23.527,6.21,1.97,1.06)
books(-24.43,-26.29,5.13)
for x,y,z,w in [(-35,-25,3.29,370),(-25,-24,3.3,260),(-3,-24,3.3,325),(-8,-19,3.33,205),(-22,-21,3.41,130)]:
 bulb=bpy.data.lights.new('Ambient wash','POINT');bulb.energy=w;bulb.shadow_soft_size=1.1;bulb.color=(1,.9,.76)
 ob=bpy.data.objects.new('Pendant diffuser entrance',bulb);i.objects.link(ob);ob.location=(x,y,z);ob.visible_glossy=False
view((-37.2,-22.32,6.17),(-37.2,-27,5.7),20)
view((-17.2,8.39,6.21),(-17.2,4,5.8),21)
