origin(0,0)
level='Agriculture'
for ob in list(bpy.context.scene.objects):
 if ob.name=='AGAD_Inscription':
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co;p.y=14.706+(p.y-14.68)*.38;v.co=ob.matrix_world.inverted()@p
 if ob.name.startswith(('Ceremonial chair','Advising lounge seats','Long oval walnut','Advising group study','Hageman advising')):soften(ob,.018)
for x,y,r,z in [(18,-10.5,.38,21.8),(-7,3.5,.26,20.54),(-29.8,4.2,.13,18.13)]:
 for j in range(4):disk('Ribbed vent collar',x,y,z-j*.088,r+.038,.027,steel,i)
 disk('Weather hood',x,y,z+.035,r+.086,.07,frame,i)
storey('Hageman',2.51,4.41)
for x,y in [(-30.41,13.73),(-26.75,12.84),(-23.37,12.96),(-20.11,13.74)]:
 study(x-.42,y,3.29)
 B('Writing pad',x+.41,y-.08,3.302,.31,.39,.026,linen,.14)
 for j in range(5):B('Notes',x+.4,y+.02-j*.044,3.316,.19,.009,.003,navy,.14)
for x in (-31.88,-28.47):study(x,8.69,3.661,pi)
label('HAGEMAN   |   STUDENT ACHIEVEMENT',-30.14,9.262,3.13,.184,navy,pi)
for j in range(41):B('Oak reeding',-32.34+j*.11,9.214,2.674,.052,.06,.31,wood)
for x,y in [(-32.89,10.6),(-24.45,9.1)]:plant(x,y)
storey('Arch room',7.57,4.64)
for j in range(7):
 x=-4.04+.688*j
 for s in (-1,1):
  y=10.72+s*1.35
  for dx in (-.255,.255):
   B('Arm support',x+dx,y,8.11,.036,.04,.24,steel)
   B('Walnut arms',x+dx,y,8.24,.058,.37,.045,wood)
  B('Back edging',x,y+s*.19,8.46,.54,.068,.038,wood)
for x in (-3.21,-1.42):study(x,10.14,8.327)
study(-2.34,11.36,8.327,pi)
for x in (-6.72,2.72):plant(x,13.35)
for x in (-7.24,3.24):
 for z,w in [(11.91,.18),(11.99,.29),(11.81,.095)]:B('Stepped cornice',x,10.6,z,w,6.95,.088,cream)
storey('Gallery',2.53,4.39)
for x,s in [(-5.57,1),(.30,-1)]:
 for y in (5.25,6.62,7.97,9.29,10.57):
  B('Picture light',x+s*.135,y,4.895,.1,.49,.077,gold)
  B('Wash lens',x+s*.135,y,4.85,.076,.42,.016,light)
  B('Mount',x+s*.04,y,4.9,.25,.06,.042,frame)
view((-20,46,9),(-2,12,7),32)
view((-1.98,25,4.1),(-1.98,14,6.8),25)
view((47,-4,3),(27,5,4),27)
view((-1,5,4.13),(-2.8,12,4.29),21)
view((-5.95,7.88,9.17),(-1.29,11.6,9.43),21)
view((-31.94,10.15,4.13),(-24.1,13,3.99),23)
view((-27.65,11.55,4.14),(-30.21,8.6,3.47),23)
for ob in list(bpy.context.scene.objects):
 if ob.name.startswith(('Hageman advising','Hageman pale','Hageman Old Gold')):ob.location.x-=2.7
for x,y,z,power in [(-2,10.72,10.12,245),(-2.6,8,6.38,270),(-30,10,6.15,270),(-23,12,6.15,290)]:
 bulb=bpy.data.lights.new('Indirect warm fill','POINT');bulb.energy=power;bulb.shadow_soft_size=1.1;bulb.color=(1,.91,.78)
 fixture=bpy.data.objects.new('Pendant diffuser AGAD',bulb);i.objects.link(fixture);fixture.location=(x,y,z)
 fixture.visible_glossy=False;fixture.visible_transmission=False
for k,y in enumerate([9.25,10.58,11.91]):
 B('Botanical frame',3.18,y,9.74,.074,1.07,1.67,dark)
 B('Mat',3.132,y,9.74,.024,.985,1.58,linen)
 B('Plate',3.11,y,9.74,.023,.78,1.36,[pine,navy,teal][k])
 B('Stalk',3.087,y,9.74,.014,.014,1.06,cream)
 for j in range(6):
  for s in (-1,1):
   rod('Specimen',(3.08,y,9.26+j*.16),(3.08,y+s*(.26-.018*j),9.41+j*.16),.029,gold,i)
