remove_schematic()
for ob in list(asset.all_objects):
 if ob.name.startswith(('R2_DAUC_event','R2_DAUC_alumni','R2_DAUC_display','R2_DAUC_banquet','R4_DAUC_')):bpy.data.objects.remove(ob,do_unlink=True)
for j in range(4):
 storey(j,.55+3.43*j,3.43)
 slab(-29.1,28,-10.35,10.9,tile,(-27.9,-25.1,4.1,8.4) if j else None)
 slab(12,27,-18.4,-10.35,wood);slab(-25,23,10.9,14,wood)
 if j<3:stair(-26.5,4.1,3.43)
 else:ceiling(-29.1,28,-10.35,10.9);ceiling(12,27,-18.4,-10.35);rail(-26.5,8.45,3)
 wall('x',2,-29,27.9,[(x,1.86) for x in [-26,-17,-5,6,16,24]],navy)
 for x in [-20,-10,0,10,20]:
  seminar(x,5,3,3,j==2);screen(x,10.63,3.27)
  wall('x',10.8,x-5,x+5,[(x+3.6,1.4)],sage)
  if x<20:wall('y',x+5,2,10.8)
  for y in [-7,-2,12]:panel(x,y,3)
 for x in [-24,-19,-14,-9,-4]:
  for y in [-7.4,-3]:
   dining(x,y,blue);pendant(x,y,.61,.47)
 wall('y',-.5,-10.27,2,[(-5,2.5)])
 for x in [4,12,21]:
  lounge(x,-5.69,blue);plant(x+3,1);gallery(x,1.89,2.7)
 counter(19,-12,5.9,'DAUCH ALUMNI CENTER' if j==0 else 'ALUMNI RELATIONS')
 for x in [14,24]:plant(x,-12.3);pendant(x,-14)
 for x in [-22,-11,0,10,22]:label('PURDUE    /    '+str(1869+int(x+22)*3),x,1.877,F+2.64,.29,gold)
for x in [-19,-9,1,12,22]:hvac(x,5,15.29)
for x in [17,26]:
 B('Bracket',x,-19.4,11.3,1.8,1.24,.14,frame)
 B('Banner',x,-19.94,8.1,1.63,.14,6.56,navy)
 for n,c in enumerate('PURDUE'):label(c,x,-20.04,10.49-n*.94,.76,gold)
view((31,-42,5),(19,-16,6),28)
view((14,-17.6,2.32),(19,-11.4,2.03))
view((-26,-9.35,2.35),(-17,-3,1.87))
view((6,3,5.7),(10,10,5.38))
