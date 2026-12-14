origin(235.802,-284.826)
level='Union Club stonework'
masonry(bpy.data.materials['UCH_Brick'])
carve=bpy.data.materials['UCH_CarvedStone']
for x,y,t in [(27.6,40.793,0),(30.729,44.31,pi/2),(27.585,47.358,pi),(24.441,44.075,-pi/2)]:
 def crest(u,z):return (x+u*cos(t)+.033*sin(t),y+u*sin(t)-.033*cos(t),z)
 pts=[(-.364,14.56),(.364,14.56),(.317,14.01),(.21,13.837),(0,13.664),(-.21,13.837),(-.317,14.01)]
 for j in range(len(pts)):rod('Relief shield rim',crest(*pts[j-1]),crest(*pts[j]),.041,carve,i)
 for j in range(7):B('Fluting',*crest((j-3)*.079,14.19),.044,.081,.57-.057*abs(j),carve,t)
for z,h in [(2.33,.7),(6.55,1.6)]:
 for y in (1.45,2.14,2.83):B('Mullion return',3.533,y,z,.057,.048,h,carve)
 for s in (-1,1):B('Recessed fillet',3.528,2.14,z+s*(h/2-.052),.064,1.45,.05,carve)
 for y in (1.79,2.49):
  for j in range(4):
   def pt(k):return (3.518,y+.245*cos(pi*k/2),z+(h/2-.12)*sin(pi*k/2))
   rod('Raised lozenge',pt(j),pt(j+1),.026,carve,i)
level='Guest furnishings'
leather=mat('Cognac hide',(.332,.102,.039),.42)
for ob in list(asset.all_objects):
 name=ob.name
 if not name.startswith(('Guest writing','Guest bedside table','Guest casework bench','Old Gold upholstered','Guest bed pillow','Dark upholstery bed base','Guest bed navy throw')):continue
 soften(ob,.017)
 for p,w,d,ang in faces(ob):
  x,y,z=local(p)
  if 'headboard' in name:
   for j in range(10):
    B('Upholstery',x-(j-4.5)*.1*w*cos(ang),y-(j-4.5)*.1*w*sin(ang),z-.423,.15,w*.093,.806,ochre,ang-pi/2)
   continue
  if 'pillow' in name or 'throw' in name:continue
  dz=.72 if 'desk' in name else .46 if 'chair' in name else .52 if 'bedside' in name else .47 if 'bench' in name else .38
  def part(u,v,h,l,b,t,m):B('Furniture frame',x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang),z+h,l,b,t,m,ang)
  for s in [-1,1]:
   for q in [-1,1]:part(s*(w/2-.049),q*(d/2-.049),-dz/2,.037,.037,dz,dark)
  if 'bedside' in name:
   B('Lamp stem',x,y,z+.143,.035,.035,.286,gold)
   B('Lamp foot',x,y,z+.017,.152,.152,.034,gold)
  if 'desk' in name:
   part(.236,0,.009,.28,.21,.018,navy)
   part(.236,0,.02,.254,.19,.005,linen)
   part(.236,.063,.029,.191,.014,.014,gold)
level='Lobby and bar'
for x in (6.94,7.91,8.88,9.85):
 y=20.41
 for z,r,h,m in [(.082,.24,.058,frame),(.43,.052,.686,gold),(.312,.158,.025,gold),(.786,.232,.087,leather),(.745,.238,.023,gold)]:disk('Bar stool',x,y,z,r,h,m,i,24)
 for s in (-1,1):B('Stool back support',x+s*.171,y-.171,.902,.023,.023,.334,gold)
 B('Upholstery',x,y-.185,1.054,.409,.092,.172,leather)
 for z,r,h in [(1.14,.069,.018),(1.214,.01,.142),(1.313,.057,.089)]:disk('Stemware',x,21.27,z,r,h,glass,i)
 for j in range(6):B('Brass reveal',x-.39+.15*j,21.031,.606,.014,.022,.92,gold)
 rod('Pendant flex',(x,21.4,3.14),(x,21.4,2.336),.011,frame,i)
 disk('Spun brass',x,21.4,2.29,.175,.139,gold,i)
 disk('Opaline lens',x,21.4,2.21,.15,.029,light,i)
books(7.6,13.16,.47)
for x,y,z,w in [(8.4,21.8,2.72,172),(8,14,4.25,338),(18.8,15.8,4.63,424),(17.8,29,2.84,126),(30,44,2.81,162),(27,20,3.15,185),(13,16,2.9,132),(13,26,2.91,94),(13,31,2.91,102),(13,36,2.91,108),(13,41,2.91,110),(19,32,2.6,90)]:
 bulb=bpy.data.lights.new('Hotel warm fill','POINT');bulb.energy=w;bulb.shadow_soft_size=.98;bulb.color=(1,.82,.63)
 ob=bpy.data.objects.new('Pendant diffuser hotel',bulb);i.objects.link(ob);ob.location=xyz(x,y,z);ob.visible_glossy=False
view((57,-5,6),(31,19,5),24)
view((-7,-2,3),(4,2.2,5),23)
view((42,35,12),(28,44,11),29)
view((9.3,16.5,1.64),(8.3,21.8,1.46),22)
view((8.3,19.46,1.55),(9.36,21.97,1.49),19)
view((6.5,11,1.58),(8.2,14,1.53),20)
view((16.4,12,1.7),(18.3,18.21,2.12),21)
view((16.2,30.43,1.61),(20.1,28.71,1.06),21)
view((13.17,22,1.64),(13,30,1.44),22)
view((28.52,41.76,1.61),(30.67,44.72,1.38),22)
# The first bath was exposed at the south end of the room run.
B('South guestroom closure',17.47,26.434,1.65,7.28,.108,3.2,cream)
B('Skirting',17.47,26.5,.122,7.28,.034,.144,wood)
art(18.57,26.369,1.74,2.15,1.32)
for y in (29.84,35.17,39.06):
 B('Door plaque',13.816,y,1.61,.025,.247,.32,frame)
 for j in (-1,0,1):B('Brass marker',13.795,y+j*.049,1.61,.022,.016,.116,gold)
view((26.84,15.19,1.65),(26.94,22,1.93),21)
for z in (.05,3.65,6.85):
 for u in (27.34,28.06):B('Pillow',u,46.699,z+.693,.627,.426,.174,linen)
 B('Throw',27.7,45.625,z+.626,1.745,.462,.07,navy)
 for v in (45.47,45.545):B('Gold stripe',27.7,v,z+.665,1.75,.033,.011,gold)
 for s in (-1,1):
  disk('Place setting',26.18+s*.36,43.04,z+.768,.143,.023,linen,i)
  disk('Rim',26.18+s*.36,43.04,z+.782,.115,.009,cream,i)
