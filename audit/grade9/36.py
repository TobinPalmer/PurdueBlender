origin(-239.0447,-331.6559)
U=(.99993,.01169);V=(-.00541,.99999)
level='Compton 301'
for j in range(5):
 y=3.395+j*1.92
 for k,x in enumerate([1.655,2.925,4.195,6.235,7.505,8.775]):
  B('Display',x,y+.162,10.599,.436,.013,.293,navy)
  B('Camera',x,y+.182,10.768,.086,.059,.047,frame)
  B('Lens',x,y+.147,10.768,.022,.016,.022,steel)
  B('Keyboard',x,y-.142,10.372,.422,.163,.033,frame)
  B('Mouse',x+.323,y-.166,10.379,.064,.111,.048,dark)
  for n in range(5):B('Keys',x,y-.197+n*.027,10.393,.379,.013,.009,steel)
  for n in range(6):B('Window',x-.041,y+.152,10.684-n*.031,.291-.035*((j+k+n)%4),.006,.011,linen if n else gold)
  B('Tower',x-.452,y+.121,10.538,.144,.365,.362,frame)
  for n in range(5):B('Air slot',x-.452,y-.065,10.439+.026*n,.103,.013,.011,steel)
B('Console',2.481,13.46,10.129,1.53,.707,1.056,wood)
B('Rim',2.481,13.46,10.691,1.612,.771,.081,frame)
study(2.51,13.46,10.733,pi)
B('Output',8.573,13.528,10.061,1.023,.74,.918,cream)
B('Printer',8.573,13.528,10.724,.672,.521,.407,steel)
B('Tray',8.573,13.211,10.693,.503,.146,.061,frame)
for n in range(3):B('Paper drawer',8.573,13.146,9.793+n*.274,.938,.034,.239,white)
level='Third floor teaching rooms'
for j,y in enumerate([32.219,38.56,45.317]):
 for x in [3.1,6.9]:
  B('Cabinets',x,y,10.03,1.414,3.679,.857,cream)
  B('Worktop',x,y,10.503,1.528,3.81,.081,frame)
  for sgn in (-1,1):
   for k in range(6):
    v=y-1.505+.599*k
    B('Cabinet',x+.72*sgn,v,10.037,.038,.561,.735,white)
    B('Handle',x+.769*sgn,v,10.292,.064,.238,.032,steel)
  for k in range(3):
   v=y+1.34*(k-1)
   B('Rack',x,v,10.901,.046,.046,.722,steel)
   B('Desk pad',x-.448,v,10.549,.42,.686,.011,blue)
   books(x+.417,v,10.546)
  B('Shelf',x,y,11.251,.378,3.428,.042,white)
  for k in range(12):
   B('File',x,y-1.33+k*.078,11.409,.249,.069,.263,[navy,teal,cream][(k+j)%3])
  B('Light strip',x,y,11.218,.131,3.004,.031,light)
 for x in [1.785,4.197,6.609]:
  B('Casework',x,y+2.414,10.052,2.378,.731,.904,linen)
  B('Black counter',x,y+2.414,10.544,2.402,.776,.075,frame)
  B('Upper case',x,y+2.57,11.883,2.378,.425,.949,cream)
  for k in range(4):
   u=x-.888+.592*k
   B('Door',u,y+2.347,11.883,.568,.042,.909,white)
   B('Pull',u+.197,y+2.303,11.653,.032,.062,.207,steel)
 for x in [1.918,5.358,8.629]:
  B('Light frame',x,y,12.82,.677,2.14,.159,steel)
  B('Diffuser',x,y,12.718,.617,2.012,.057,light)
for x in [3.205,6.405,17.005,20.005]:
 for y in [5.515,9.195,14.895,31.995,38.795,44.325,51.295]:
  study(x-.116,y,5.754,0)
  books(x+.381,y,5.754)
for y in [10.455,13.955]:
 study(19.57,y,10.353,pi)
 books(18.982,y,10.353)
level='Pearson'
for k in range(5):
 y=3.83+.962*k
 for sgn in [-1,1]:
  x=5.15+sgn*.919
  B('Writing pad',x,y,1.515,.483,.359,.027,navy)
  B('Agenda',x,y,1.536,.336,.259,.012,linen)
  for h in range(6):B('Rule',x+.113-h*.044,y,1.545,.013,.171+.032*(h%2),.006,steel)
for y in [4.54,6.94]:
 disk('Conference phone',5.15,y,1.553,.195,.101,frame)
 disk('Speaker',5.15,y,1.609,.152,.019,steel)
level='210'
for sgn in [-1,1]:
 x=12.496+sgn*4.321
 for k in range(23):B('Stage battens',x+(k-11)*.114,74.372,7.439,.086,.081,4.379,wood)
 B('Speaker',x,74.202,8.421,.527,.312,1.106,frame)
 for z,r in [(8.222,.211),(8.69,.135)]:rod('Cone',(x,74.002,z),(x,74.073,z),r,steel,N=20)
 for k in range(6):
  y=60.86+1.934*k
  B('Absorber',12.49+sgn*7.414,y,8.054,.102,1.609,1.916,blue if k%2 else navy)
  for n in range(3):B('Reed',12.49+sgn*7.35,y-.46+n*.46,8.054,.044,.037,1.873,wood)
for x,y,z,p in [(8.727,5.93,3.227,71),(5.123,5.72,3.578,123),(12.43,71.65,9.06,241),(12.5,64.04,9.067,250),(5.12,6.6,12.672,207),(5.24,12.65,12.64,159)]+[(5.12,y,12.358,224) for y in [32.22,38.56,45.32]]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=p;data.shadow_soft_size=.713
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,z)
for p,t,l in [((13,-17,3.55),(11.85,-.1,3.9),42),((39,24.25,4.46),(23,25.1,6.4),28),((9.4,61.1,8.16),(13.76,71.5,6.8),19),((10.15,72.2,7.68),(12.2,62.2,6.7),23),((15.98,25.46,7.27),(21.85,25.32,8.18),21),((11.78,.74,1.62),(11.80,5.62,1.87),24),((9.951,5.58,2.34),(7.85,5.80,2.25),23),((14.54,2.91,11.77),(18.53,8.05,11.64),28),((7.55,1.35,11.87),(5.10,9.06,10.50),22),((9.315,36.352,11.279),(3.113,39.17,10.896),20),((7.18,1.58,2.38),(4.31,6.01,1.78),22),((8.706,6.916,6.61),(3.082,5.051,5.83),21)]:view(p,t,l)
level='Second floor offices'
for x in [3.205,6.405,17.005,20.005]:
 for y in [5.515,9.195,14.895,31.995,38.795,44.325,51.295]:
  B('Drawer',x+.427,y,5.354,.328,.52,.673,steel)
  for k in range(3):
   B('Inset',x+.427,y-.276,5.157+k*.204,.297,.042,.185,white)
   B('Pull',x+.427,y-.313,5.198+k*.204,.128,.031,.02,frame)
  B('Desk light',x-.47,y+.17,5.985,.028,.028,.481,steel)
  B('Shade',x-.382,y+.17,6.222,.226,.114,.069,steel)
  B('LED',x-.382,y+.17,6.179,.188,.087,.022,light)
for x in [4.58,18.41]:
 for y in [3.661,7.392,12.881,31.86,38.21,45.61,50.09]:
  B('Pendant',x,y,8.169,2.369,.388,.106,white)
  B('Lamp',x,y,8.093,2.283,.346,.051,light)
  for end in [-1,1]:B('Suspension',x+end,y,8.429,.037,.037,.532,steel)
  data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=118;data.shadow_soft_size=.80
  ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,7.918)
level='Professional Selling'
for x in [16.74,19.92]:
 B('Side table',x,7.714,10.19,.641,.577,.105,wood)
 for p in [-1,1]:
  for q in [-1,1]:B('Leg',x+p*.232,7.714+q*.203,9.879,.062,.064,.562,frame)
 disk('Pot',x,7.714,10.397,.159,.315,cream)
 for k in range(13):
  t=k*2.399
  leafball(x+.145*cos(t),7.714+.145*sin(t),10.608+.03*k,.121,[jade,pine,moss][k%3])
B('Upholstery',18.303,7.651,9.884,2.143,.798,.386,navy)
B('Upholstery',18.303,7.96,10.248,2.143,.173,.684,navy)
for x in [17.35,19.245]:B('Armrests',x,7.691,10.122,.209,.782,.461,navy)
for x in [17.918,18.688]:B('Pillow',x,7.737,10.271,.398,.177,.383,ochre)
for x,y,z,p in [(18.49,6.01,12.564,198),(11.75,4.72,3.57,87),(5.34,2.911,3.74,101),(18.4,63,9.17,118),(6.2,67,9.07,117)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=p;data.shadow_soft_size=.71
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,z)
view((21.17,2.21,11.26),(18.38,7.85,10.92),24)
level='Pearson presentation'
B('Credenza',5.15,11.206,1.205,4.162,.694,.896,wood)
B('Stone',5.15,11.206,1.688,4.21,.722,.076,frame)
for k in range(8):
 x=3.337+k*.518
 B('Panel',x,10.836,1.23,.493,.036,.766,dark)
 B('Pull',x,10.799,1.463,.146,.056,.034,gold)
B('Display',5.15,11.547,2.782,3.311,.137,1.832,frame)
B('Field',5.15,11.467,2.782,3.199,.026,1.735,navy)
label('PURDUE',5.15,11.438,2.973,.434,linen)
label('PEARSON CONFERENCE ROOM',5.15,11.438,2.458,.152,gold)
for x in [2.47,7.83]:
 B('Frame',x,11.574,2.674,.876,.115,1.25,wood)
 B('Archival print',x,11.508,2.674,.779,.019,1.122,cream)
 for k in range(7):
  B('Archive',x+(k-3)*.084,11.488,2.533+.033*((k*3)%5),.077,.018,.451+.066*((k*3)%5),gold if k==3 else dark)
B('Suspension',5.15,5.76,4.017,.601,4.175,.093,steel)
B('Light',5.15,5.76,3.963,.522,4.111,.026,light)
for y in [4.1,7.42]:B('Stem',5.15,y,4.207,.041,.041,.294,steel)
for x,y in [(16.28,5.68),(19.12,5.68),(18.255,10.595),(18.255,14.345),(18.255,17.145)]:
 study(x-.125,y,1.503,0)
 books(x+.36,y,1.503)
view((4.925,1.761,2.365),(5.032,10.427,2.197),23)
