origin(0,0)
level='Loeb house'
for ob in list(asset.all_objects):
 if ob.name.startswith('STW5_Loeb curved cove'):remove(ob)
 elif ob.type=='LIGHT':
  if ob.name=='Loeb_House_Wash':ob.data.energy=520
  if ob.name.startswith('STW2_Foyer_Coffer'):ob.data.energy=215
 elif ob.name.startswith(('STW2_LoebSeats_SeatBurgundy','STW2_FowlerSeats_SeatBurgundy')):soften(ob,.019)
def wash(x,y,z,w,r=1.3):
 bulb=bpy.data.lights.new('Warm house lighting','POINT');bulb.energy=w;bulb.shadow_soft_size=r;bulb.color=(1,.804,.649)
 ob=bpy.data.objects.new('Pendant diffuser theatre',bulb);i.objects.link(ob);ob.location=xyz(x,y,z);ob.visible_glossy=False
# Swept, stepped reflectors. Each surface follows the shallow curve across the house.
plaster=mat('Warm ivory plaster',(.641,.512,.403))
for k in range(4):
 z=10.74+k*.266
 def edge(t):return -43.97-k*4.91+2.04*t*t,22.01+14.28*t
 section=[(-2.85,.57),(-2.85,.34),(-.11,-.13),(.04,-.08),(.04,.26),(-.11,.26),(-.11,.044),(-2.67,.54)]
 vs=[];fs=[]
 for j in range(49):
  x,y=edge((j-24)/24)
  vs.extend((x+dx,y,z+dz) for dx,dz in section)
  if j:
   for p in range(8):
    u=j*8+p;v=j*8+(p+1)%8;fs.append((u-8,v-8,v,u))
 mesh('Swept acoustic reflector',vs,fs,plaster,i)
 for j in range(48):
  p,q=edge((j-24)/24),edge((j-23)/24)
  rod('Indirect strip',(p[0]-.18,p[1],z+.094),(q[0]-.18,q[1],z+.094),.071,light,i)
  if j%3==1:
   disk('Aperture',p[0]-.71,p[1],z-.044,.147,.077,frame,i,16)
   disk('Recessed lamp',p[0]-.71,p[1],z-.088,.095,.022,light,i,16)
  if j%9==5:
   B('Ceiling bracket',p[0]-.52,p[1],z-.192,.073,.089,.317,steel)
   rod('House spotlight',(p[0]-.65,p[1],z-.287),(p[0]-.26,p[1],z-.52),.127,frame,i)
for x,z,w in [(-44,7.9,620),(-50,8.8,590),(-57,8.91,435),(-62,3.96,235),(-54,3.76,170)]:
 for y in (13,22,31):wash(x,y,z,w)
for s in (-1,1):
 y=22.01+s*14.389
 for k in range(7):
  x=-46.85-2.74*k
  B('Acoustic lining',x,y,8.4,2.54,.128,4.77,plaster)
  B('Recessed joint',x-1.214,y-s*.073,8.4,.035,.026,4.71,dark)
  for j in range(9):B('Slatted lining',x-1.12+j*.275,y,3.55,.097,.175,3.11,wood)
for y in (15.64,29.51):
 for j in range(12):
  B('Velour side folds',-40.39+.092*sin(2.8*j),y+.115*(j-5.5),4.358,.184,.144,6.48,wine)
level='Fowler auditorium'
for s in (-1,1):
 y=-40.52+7.199*s
 for k in range(13):
  x=-63.43+k*1.524
  B('Lower wall panel',x,y,2.21,1.506,.119,2.61,wood)
  for u in [-.57,-.19,.19,.57]:B('Oak batten',x+u,y-s*.079,2.21,.036,.076,2.6,dark)
  B('Light ledge',x,y-s*.144,3.56,1.521,.35,.122,cream)
  B('Indirect light',x,y-s*.218,3.637,1.52,.056,.03,light)
  if k%3==0:
   B('Wall cabinet',x,y-s*.229,5.32,.44,.384,.65,frame)
   B('Speaker cloth',x,y-s*.424,5.32,.401,.032,.601,navy)
   wash(x,y-s*.884,4.43,98,.82)
for x in (-48,-54,-60,-66):wash(x,-40.5,6.8,580)
level='West Foyer'
for x,y in [(-63,-21),(-64,-9),(-64,1),(-68,21),(-68,29)]:wash(x,y,4.56,286)
for x,y,z in [(-24,-40,4),(-15,-38,4),(44,-39,4),(54,-40,4),(-1,-39,11.6),(7,-42,11.6),(-10,-40,11.6)]:wash(x,y,z,354)
# Original low-relief landscape and figures across the existing painted panel.
for y in (-26.05,-8.25):B('Mural edging',-57.568,y,6.1,.093,.101,3.96,dark)
for z in (4.17,8.03):B('Mural edging',-57.569,-17.15,z,.091,17.91,.094,gold)
def frieze(y,z,dy,dz,m,depth,angle=0):
 vs=[(-57.55-depth,y+dy*cos(t)*cos(angle)-dz*sin(t)*sin(angle),z+dy*cos(t)*sin(angle)+dz*sin(t)*cos(angle)) for t in [j*pi/16 for j in range(32)]]
 mesh('Painted forms',vs,[tuple(reversed(range(32)))],m,i)
for j in range(11):
 y=-25.05+j*1.59;size=.85+.13*sin(j*2)
 frieze(y,4.64,.905,.354,[pine,teal,ochre][j%3],.007+j*.001)
 frieze(y,5.52,.321,size*.69,[wine,navy,linen,teal][j%4],.026,.17*sin(j))
 frieze(y,5.59+.79*size,.192,.242,wood,.031)
 frieze(y,5.74+.8*size,.209,.129,dark,.036)
 for s in (-1,1):
  frieze(y+s*.148,4.86,.124,.475,frame,.032,s*.209)
  frieze(y+s*.39,5.72+.157*s,.103,.431,wood,.034,s*.84)
 for s in (-1,1):
  frieze(y+s*.143,7+.59*cos(j*3),.228,.052,cream,.041,s*.45)
for x,y,z,q in [(-63.5,22,3,-38),(-35.5,22,2.9,-64),(-46.5,22,1.9,-61)]:
 view((x,y,z),(q,22,5.35 if q==-38 else 6.27),16)
view((-61,20,10.8),(-40,22,5.74),19)
view((-45.4,-40.1,2.8),(-65.5,-40.5,3.7),16)
view((-63.8,-40.5,2.36),(-44,-40.5,4.4),18)
view((-62.5,-1.5,2.6),(-62.5,6.8,4.4),18)
view((-69,-25.6,2.7),(-57.5,-17,5.42),19)
view((-27.5,-45,2.7),(8,-36,2.6),16)
view((40.8,-38,2.7),(59,-41,2.3),16)
view((10.3,-45.5,10.7),(-9,-36,10),16)
view((-99,-15,3.4),(-72,-2.4,4.4),26)
view((50,-75,3),(50,-46,3.5),30)
# Convert the solid seat blocks in 314 and 320 to open-legged conference chairs.
storey('South classrooms',9,3.45)
seats=bpy.data.objects['STW2_Rooms3_Upholstery']
M=seats.matrix_world;inv=M.inverted()
centres=[(p.x,p.y) for p,w,d,t in faces(seats) if -29<p.x<11 and p.y<-33 and abs(p.z-9.46)<.01]
assert len(centres)==90,len(centres)
for v in seats.data.vertices:
 p=M@v.co
 if -29<p.x<11 and p.y<-33 and abs(p.z-9)<.01:
  p.z=9.382;v.co=inv@p
for j,(x,y) in enumerate(centres):
 for s in (-1,1):
  for t in (-1,1):B('Chair tube',x+s*.186,y+t*.18,9.197,.032,.032,.394,frame)
  B('Chair tube',x+.19,y+s*.178,9.58,.032,.032,.344,frame)
 B('Chairs',x+.204,y,9.757,.077,.443,.311,navy)
 if j%6==0:study(x-.675,y,9.74,pi/2)
 elif j%4==0:
  B('Notebook',x-.675,y,9.754,.276,.21,.028,teal)
  B('Pages',x-.675,y,9.771,.241,.182,.009,white)
for x in (-27.1,-7.9):
 B('Screen housing',x,-39.5,11.924,.226,4.551,.184,frame)
 B('Screen fabric',x,-39.5,10.831,.063,4.358,2.066,white)
 B('Pull bar',x,-39.5,9.793,.087,4.412,.052,frame)
 for y in (-43.4,-35.6):wash(x+5,y,11.78,162)
for x in (-4.85,1.8,8.45):
 B('Window stool',x,-46.23,9.792,3.61,.45,.084,stone)
 for s in (-1,1):B('Casing',x+s*1.694,-46.255,10.983,.12,.367,2.383,cream)
view((45.62,-40.36,2.59),(50.6,-38.21,2.24),20)
view((3.86,-41.42,10.66),(-6,-39.41,10.21),22)
