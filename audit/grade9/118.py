# 501 Russell. Gabled T, east entrance and dormer arrays from the roof survey.
origin(0,0)
level='Russell'
for ob in list(asset.all_objects):
 if ob.name.startswith(('DCI_entry','DCI_recessed','DCI_front_step','DCI_dormer','Porch column','Slate roof','Ridge','Fitout 1 Porch','Fitout 1 Plaque','Fitout 1 Chimney','Fitout 1 Cap','Fitout 1 Dormer','DELTA CHI.002','Lantern','Fitout Detail Cage','Fitout Detail Leader')):remove(ob)
 elif ob.name.startswith('Cast urn'):ob.location+=Vector((-2.984,19.141,0))
 elif ob.name.startswith('Fitout Detail Botanical'):
  inv=ob.matrix_world.inverted()
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co
   if p.x>12:p+=Vector((-2.984,19.141,0));v.co=inv@p
masonry(brick)
def face(n,pts,m,d=.08):
 ob=mesh(n,pts,[list(range(len(pts)))],m)
 ob.modifiers.new('Back','SOLIDIFY').thickness=d
def line(n,p,q,m=white,r=.079):rod(n,p,q,r,m,N=8)
def sash(x,y,z,w,h,sg=1,parts=3):
 B('Casing',x,y,z,.117,w+.166,h+.173,white)
 B('Sash',x+.073*sg,y,z,.046,w,h,glass)
 for k in range(1,parts):B('Glazing bar',x+.109*sg,y-w/2+k*w/parts,z,.044,.029,h,white)
 for k in [-1,0,1]:B('Rail',x+.109*sg,y,z+k*h/4,.043,w,.04,white)
 B('Sill',x+.019*sg,y,z-h/2-.108,.258,w+.238,.063,stone)
for x,sg in [(-13.499,-1),(12.23,1)]:
 face('Gable',[(x,-15.862,7.266),(x,-8.795,11.1),(x,-1.733,7.266)],brick)
 for y in [-10.033,-7.559]:sash(x+.093*sg,y,8.62,.611,1.01,sg,2)
 for y in [-16,-1.58]:line('Rake',(x+.205*sg,y,7.424),(x+.205*sg,-8.79,11.129))
for y in [-16,-1.58]:
 face('South wing',[(x,u,z)for x,u,z in [(-13.731,y,7.399),(12.53,y,7.399),(12.53,-8.79,11.1),(-13.731,-8.79,11.1)]],roof)
line('Ridge',(-13.745,-8.79,11.133),(12.531,-8.79,11.133),frame,.095)
for y,sg,xs in [(-14.846,-1,[-11.31,-7.035,-2.921,1.298,5.561,9.817]),(-2.757,1,[-10.257,9.84])]:
 for x in xs:
  B('Dormer cheeks',x,y-sg*1.247,8.72,1.591,2.528,1.384,white)
  face('Front',[(x-.814,y+sg*.032,9.373),(x,y+sg*.032,10.061),(x+.814,y+sg*.032,9.373)],white)
  for d in [-1,1]:
   face('Dormer roof',[(x+d*.942,y+sg*.146,9.369),(x,y+sg*.146,10.109),(x,y-sg*4.406,10.109),(x+d*.942,y-sg*4.406,9.369)],roof)
   line('Dormer rake',(x+d*.955,y+sg*.167,9.352),(x,y+sg*.167,10.087),white,.056)
  B('Dormer sash',x,y+sg*.054,8.74,1.08,.066,1.062,glass)
  for k in [-1,0,1]:
   B('Small pane',x+k*.267,y+sg*.105,8.74,.026,.042,1.071,white)
   B('Small rail',x,y+sg*.105,8.74+k*.257,1.107,.042,.032,white)
for sg in [-1,1]:
 x=.37+sg*5.116
 face('Lower eave',[(.37+sg*7.21,y,7.386) for y in [-2.112,21.618]]+[(x,y,8.02) for y in [21.618,-2.112]],roof)
 face('Upper slope',[(x+.261*sg,y,9.672)for y in [-8.86,21.694]]+[(.37,y,11.104) for y in [21.694,-8.86]],roof)
 B('Dormer ribbon',x,8.548,8.783,.215,25.38,1.749,white)
 for j in range(11):B('Lap',x+sg*.12,9.612,8.036+j*.149,.049,23.089,.034,stone)
 for j in range(7):
  y=.056+j*3.215
  sash(x+sg*.162,y,8.79,1.167,1.183,sg,2)
  face('Brow',[(x+sg*.252,y+d,z)for d,z in [(-.97,9.58),(0,10.171),(.97,9.58)]],white)
  for d in [-1,1]:
   face('Hood',[(x+sg*.363,y+d,9.573),(x+sg*.363,y,10.21),(x-sg*2.23,y,10.21),(x-sg*2.23,y+d,9.573)],roof)
 for y in [-.231,6.632,14.035,20.65]:
  u=(7.53 if sg==1 else -6.36)-.013*y
  line('Downpipe',(u,y,.364),(u,y,7.254),stone,.065)
line('Ridge',(.37,-8.79,11.119),(.37,21.691,11.119),frame,.096)
face('North gable',[(x,21.271,z) for x,z in [(-6.625,7.242),(-4.814,7.998),(-4.814,9.654),(.37,11.096),(5.574,9.654),(5.574,7.998),(7.085,7.242)]],brick)
for k in range(9):B('Attic grille',.37,21.389,9.685+k*.079,1.429-.087*k,.134,.047,white)
for x,y,h in [(-12.491,-8.79,12.328),(11.037,-8.79,12.36),(-2.228,20.74,12.498)]:
 B('Chimney',x,y,(6.944+h)/2,.931,1.214,h-6.944,brick)
 for j in range(3):B('Corbel',x,y,h-.276+j*.093,1.01+.044*j,1.31+.048*j,.094,brick)
 B('Stone cover',x,y,h,1.21,1.508,.118,stone)
 for d in [-.261,.261]:disk('Pot',x,y+d,h+.18,.147,.314,brick)
# The piano nobile, arch and split balcony face east.
cy=10.5
B('Stoop',8.48,cy,.367,2.994,6.49,.732,stone)
for k in range(4):B('Step',10.162+.342*k,cy,.092*(4-k),.351,3.306,.184*(4-k),stone)
for d in [-1,1]:
 y=cy+2.572*d
 B('Pier',8.398,y,3.207,2.574,1.361,6.411,brick)
 B('Impost',8.48,y,4.06,2.633,1.493,.175,white)
 B('Plinth',8.477,y,.816,2.667,1.492,.397,stone)
 for x,z in [(10.039,.733),(11.211,.184)]:line('Post',(x,cy+d*1.556,z),(x,cy+d*1.556,z+.881),frame,.03)
 line('Rail',(10.039,cy+d*1.556,1.614),(11.211,cy+d*1.556,1.065),frame,.034)
for k in range(32):
 def ap(j):return (cy+1.916*cos(j*pi/32),4.126+1.916*sin(j*pi/32))
 y,z=ap(k);u,v=ap(k+1)
 face('Arch spandrel',[(9.684,y,z),(9.684,u,v),(9.684,u,6.369),(9.684,y,6.369)],brick,-.317)
 line('Rowlock',(9.735,y,z),(9.735,u,v),brick,.129)
B('Balcony',8.368,cy,3.865,2.707,3.927,.332,stone)
B('Fascia',9.785,cy,3.772,.176,4.045,.477,white)
label('501',9.902,cy,3.778,.363,frame,pi/2)
for j in range(23):B('Picket',9.508,cy-1.761+j*.16,4.443,.065,.067,.873,white)
B('Handrail',9.508,cy,4.914,.142,3.812,.097,white)
face('Pediment',[(9.69,cy+y,z) for y,z in [(-3.27,6.349),(0,8.318),(3.27,6.349)]],brick,-.311)
for d in [-1,1]:
 line('Cornice',(9.88,cy+d*3.438,6.403),(9.88,cy,8.371),white,.126)
 face('Porch roof',[(9.92,cy+d*3.425,6.447),(9.92,cy,8.347),(6.48,cy,8.347),(6.48,cy+d*3.425,6.447)],roof)
B('Pediment bed',9.79,cy,6.391,.227,6.691,.156,white)
label('ΔΧ',9.763,cy,7.145,.921,gold,pi/2)
B('Entry frame',7.466,cy,2.156,.284,3.352,2.839,steel)
for j in range(4):
 y=cy+(j-1.5)*.803
 B('Storefront',7.622,y,2.036,.075,.727,2.426,vision)
 B('Transom',7.622,y,3.411,.075,.727,.227,glass)
 B('Rail',7.663,y,1.626,.072,.767,.056,silver)
for d in [-1,1]:line('Pull',(7.736,cy+d*.146,1.403),(7.736,cy+d*.146,2.009),gold,.028)
sash(7.51,cy,5.273,2.996,2.182,1,4)
B('Stair tower',-3.35,21.634,3.651,4.309,1.088,7.302,brick)
B('Canopy',-3.35,22.646,2.854,2.543,1.388,.199,roof)
B('Service entry',-3.35,22.246,1.328,1.328,.162,2.598,frame)
for z in [3.787,6.037]:
 B('Stair sash',-3.35,22.264,z,1.39,.157,1.429,white)
 B('Stair glass',-3.35,22.37,z,1.22,.071,1.25,glass)
 B('Mullion',-3.35,22.43,z,.045,.031,1.26,white)
for k in range(23):
 y=13.87+k*.311;z=.737-k*.029
 B('Ramp',8.619,y,z/2,1.637,.316,z,stone)
 B('Parapet',9.485,y,z*.5+.21,.215,.321,z+.42,brick)
 if not k%2:B('Guard post',9.485,y,z+.659,.046,.046,.551,white)
line('Top rail',(9.485,13.872,1.67),(9.485,20.714,1.029),white,.043)
level='Formal'
B('Mantel breast',-3.571,-3.815,2.117,2.671,.478,3.059,white)
B('Firebox',-3.571,-4.082,1.201,1.38,.074,1.127,frame)
B('Hearth',-3.571,-4.309,.642,2.264,.786,.093,stone)
for k in [-1,1]:
 x=-3.571+k*.851
 B('Jamb',x,-4.153,1.311,.255,.224,1.31,cream)
 for j in range(4):B('Flute',x-.092+.061*j,-4.281,1.316,.035,.049,1.108,white)
for j in range(3):B('Mantel',-3.571,-4.11,1.926+.077*j,2.172+.138*j,.448+.065*j,.082,white)
for k in range(10):B('Grate',-4.107+k*.12,-4.171,.863,.032,.031,.376,steel)
B('Frame',-3.571,-4.092,2.819,1.722,.119,1.062,gold)
B('Mirror',-3.571,-4.163,2.819,1.616,.034,.968,steel)
for x in [-4.555,-2.587]:bouquet(x,-4.152,2.125)
# Ebonized piano with a tapered tail and curved rim.
cx=-9.193;cy=-10.642
shape=[(-.777,-.59),(.777,-.59),(.777,-.134),(.709,.106),(.534,.265),(.209,.458),(.057,.667),(-.104,.925),(-.292,1.031),(-.567,1.065),(-.731,.991),(-.777,.853)]
for z,h,m in [(1.274,.297,frame),(1.587,.043,dark)]:
 vs=[(cx+x,cy+y,v) for v in [z,z+h] for x,y in shape]
 mesh('Piano',vs,[tuple(reversed(range(12))),tuple(range(12,24))]+[(j,(j+1)%12,12+(j+1)%12,12+j) for j in range(12)],m)
for x,y in [(-.679,-.49),(.679,-.49),(-.498,.905)]:
 disk('Leg',cx+x,cy+y,.941,.058,.702,frame)
 disk('Ferrule',cx+x,cy+y,.641,.075,.095,gold)
B('Key slip',cx,cy-.711,1.286,1.561,.255,.122,frame)
for k in range(52):
 x=cx-.71+k*.0278
 B('Ivory',x,cy-.704,1.363,.026,.212,.036,linen)
 if k%7 not in [1,4] and k<51:B('Ebony',x+.014,cy-.66,1.397,.016,.127,.032,frame)
B('Bench',cx,cy-1.228,1.061,1.011,.452,.104,dark)
for d in [-1,1]:
 for e in [-1,1]:B('Bench leg',cx+d*.421,cy-1.228+e*.16,.809,.063,.062,.438,frame)
for x in [-3.39,4.31]:
 for y in [-1.78,4.29,16.43]:
  study(x-.162,y,4.808,pi)
  B('Stand',x-.598,y,5.044,.026,.028,.535,steel)
  B('Reading lamp',x-.512,y,5.303,.24,.117,.069,wine if x<0 else teal)
for x in [-3,3.8]:
 for y in [0,4,8]:
  for j in range(8):B('Dining coffer',x-.896+.256*j,y,3.691,.083,2.384,.147,wood)
for ob in list(asset.all_objects):
 if ob.name.split('.')[0]=='Shade':
  l,r,b,t,z,h=boxbounds(ob)
  data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=58;data.color=(1,.851,.69);data.shadow_soft_size=.212
  ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=((l+r)/2,(b+t)/2,z-.106)
views.extend([[[30, -17, 4], [11, -8, 3.85], 29], [[10.3, -12.1, 2.19], [3.3, -6.0, 1.94], 21], [[-4.88, -2.5, 2.23], [2, 7, 1.94], 21], [[4.82, -2.88, 5.63], [4.2, 1.56, 5.04], 18]])
view((26,16.53,3.49),(8,10.45,4.454),30)
view((16.97,9.35,2.293),(8.92,10.49,3.73),23)
view((-11.03,34.21,5.91),(-1.205,20.654,5.614),24)
view((-4.561,-8.971,2.228),(-3.488,-3.922,1.948),26)
view((-6.22,-13.011,2.166),(-9.325,-10.259,1.427),24)
view((-2.15,1.039,5.579),(-3.411,-1.671,5.029),21)
# Continuous plinth down to grade under the inherited raised footprint.
for l,r,b,t in [(-13.29,12.027,-15.601,-1.934),(-6.084,7.035,-2.073,21.119)]:
 B('Plinth',(l+r)/2,(b+t)/2,.148,r-l,t-b,.302,stone,.01353)
for ob in list(asset.all_objects):
 if ob.type!='MESH':continue
 if ob.name.startswith(('Planter','Branch','Leaves')):
  l,r,b,t,z,h=boxbounds(ob)
  if -4.1<l<-2 and -5<b<-3 and z<3:ob.location.x+=1.601
 if ob.name.startswith('DCI_') and any(s in ob.name for s in ('mulch','grass','shrub','spruce')):
  ob.location.x-=1.922
for y in [8.857,12.143]:
 B('Lantern',9.851,y,2.585,.175,.207,.431,light)
 for z in [2.348,2.829]:B('Hood',9.84,y,z,.249,.293,.059,frame)
 for k in [-1,1]:B('Bar',9.941,y+k*.092,2.584,.024,.021,.441,frame)
for z in [3.787,6.037]:
 B('Glazing',-3.35,22.478,z,1.248,.043,1.281,vision)
 for k in [-1,0,1]:
  B('Sash',-3.35+k*.426,22.515,z,.044,.035,1.293,white)
  B('Sash',-3.35,22.515,z+k*.418,1.247,.035,.044,white)
for x in [-3.39,4.31]:
 for y in [-1.78,4.29,16.43]:
  for q in [-1,1]:B('Hutch',x+q*.764,y-.272,5.36,.041,.092,1.163,wood)
  B('Hutch top',x,y-.189,5.945,1.585,.241,.057,wood)
  for k in range(10):
   h=.198+.077*sin(k*.818)
   B('Course text',x-.643+k*.069,y-.19,5.975+h*.5,.058,.171,h,[wine,teal,linen,ochre][k%4])
for x,y,z in [(-8.862,-11.417,3.389),(-3.376,-5.012,3.431),(9.163,10.511,3.374)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=89;data.color=(1,.841,.682);data.shadow_soft_size=.376
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(x,y,z)
 disk('Light trim',x,y,3.695,.192,.066,white)
