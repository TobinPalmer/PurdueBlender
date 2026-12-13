origin(0,0)
import bmesh
level='Room 105'
# Split the original exterior and interior skins in place to preserve the bond and UVs.
def apertures(o,axis,limit,intervals,z0,z1):
 bm=bmesh.new();bm.from_mesh(o.data)
 bm.transform(o.matrix_world)
 for k,c in [(0,f) for pair in intervals for f in pair]+[(2,z0),(2,z1)]:
  norm=Vector((0,0,0));norm[k]=1
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=norm*c,plane_no=norm)
 def inside(f):
  x,y,z=f.calc_center_median()
  return abs(y-axis)<limit and z0<z<z1 and any(l<x<r for l,r in intervals)
 faces=[f for f in bm.faces if inside(f)]
 assert len(faces)>=2,len(faces)
 bmesh.ops.delete(bm,geom=faces,context='FACES')
 bm.transform(o.matrix_world.inverted());bm.to_mesh(o.data);bm.free()
wallobj=next(o for o in asset.all_objects if o.name.startswith('PGSC S wall'))
apertures(wallobj,-13.4,.23,[(1.14,1.75),(4.8,5.41)],.82,2.04)
apertures(bpy.data.objects['PGSC partition'],-3.32,.075,[(-1.215,3.47)],1.05,2.05)
bronze=mat('Dark bronze anodized',(.063,.046,.03),.28,.51)
for x in [1.445,5.105]:
 for sgn in [-1,1]:
  B('Jamb',x+sgn*.283,-13.413,1.43,.047,.342,1.22,bronze)
  B('Rail',x,-13.413,1.43+sgn*.584,.61,.342,.055,bronze)
 B('Stone sill',x,-13.437,.791,.757,.45,.066,stone)
 B('Drip',x,-13.659,.759,.759,.037,.038,steel)
 B('Glass',x,-13.471,1.43,.524,.018,1.116,vision)
 for j in range(16):B('Blind',x,-13.284,1.927-.046*j,.514,.042,.029,cream)
 for sgn in [-1,1]:B('Cord',x+sgn*.194,-13.258,1.598,.007,.009,.744,white)
for ob in list(asset.all_objects):
 if ob.name.startswith(('PGSC 105 retractable','Fitout Detail Slide','Fitout Detail Timeline')):remove(ob)
for y in [-10.66,-5.98]:
 B('Roller',-1.389,y,2.439,.162,2.63,.146,steel)
 B('Projection',-1.386,y,1.774,.047,2.49,1.25,white)
 B('Screen',-1.355,y,1.774,.028,2.389,1.163,navy)
 for k in range(6):
  B('Plot',-1.337,y-.85+.171*k,1.484+.056*k,.016,.103,.154+.112*k,gold)
  B('Line',-1.337,y+.622,2.095-k*.118,.016,.731-k*.053,.032,cream)
 B('Drop',2.447,y,2.623,.075,.075,.193,steel)
 B('Projector',2.447,y,2.479,.353,.471,.149,white)
 rod('Optics',(2.211,y,2.489),(2.28,y,2.489),.062,frame)
 for k in range(8):B('Louver',2.364+k*.026,y-.239,2.475,.013,.014,.069,steel)
for x in [-.946,.183,2.616,3.71,6.171]:
 B('Poster frame',x,-13.209,1.614,.751,.075,1.021,frame)
 B('Print',x,-13.164,1.614,.692,.019,.973,linen)
 for k in range(7):B('Tower',x-.245+.081*k,-13.147,1.374+.031*((k*(2+int(x)) +int(x*7))%5),.066,.014,.334+.062*((k*(2+int(x)) +int(x*7))%5),gold if k%3 else dark)
 label('PURDUE',x,-13.126,1.94,.135,frame,pi)
B('Ceiling track',2.65,-8.09,2.683,8.38,.142,.063,steel)
for j in range(6):B('Folded partition',6.327+j*.078,-8.09,1.368,.067,.921,2.625,linen if j%2 else cream)
level='Kitchen'
for x in [-1.218,3.47]:B('Channel',x,-3.176,1.548,.101,.425,1.011,steel)
B('Serving shelf',1.13,-3.292,1.028,4.858,.511,.063,silver)
for k in range(7):B('Rolling shutter',1.128,-3.327,2.038-.046*k,4.616,.046,.043,steel)
B('Handle',1.128,-3.316,1.728,4.611,.088,.049,frame)
for x,y,z in [(-.81,-2.68,.923),(9.073,-5.72,.972)]:
 B('Coffee machine',x,y+.097,z+.282,.392,.265,.563,frame)
 B('Hot plate',x,y-.084,z+.034,.38,.198,.065,steel)
 B('Dispenser',x,y-.115,z+.433,.382,.189,.235,steel)
 disk('Carafe',x,y-.141,z+.178,.107,.213,dark)
 disk('Carafe lid',x,y-.141,z+.294,.122,.031,frame)
 for j in [-1,0,1]:disk('Cup stack',x+.325,y+j*.119,z+.102,.052,.204,white)
for x in [1.461,1.729,2.001]:
 for j in range(6):disk('Plate',x,-2.719,.934+.021*j,.115,.018,cream)
for k in range(10):B('Microwave grille',-.754+.038*k,.996,1.076,.021,.014,.109,frame)
for x,y in [(-10.685,-8.525),(-7.515,-12.265)]:
 disk('Planter rim',x,y,.546,.449,.041,stone,N=48)
 disk('Soil',x,y,.569,.398,.018,dark,N=48)
for k in range(3):
 x=-7.46+.566*(k-1);y=-6.365-.685*(k-1)
 disk('Conference mic',x,y,.816,.102,.067,frame)
 for j in range(4):B('Vent',x,y+.022*j-.033,.854,.121,.01,.008,steel)
views.extend([[[-26, -25, 4], [0, 0, 2], 28], [[1.78, -11.98, 1.65], [3, -4, 1.37], 19], [[10.38, -4.03, 1.56], [12.9, -9.0, 1.23], 21], [[-6.81, -7.53, 1.61], [-8.83, -5.0, 1.42], 21]])
view((3.14,-4.56,1.59),(1.47,-12.49,1.316),21)
view((2.51,-19.9,1.95),(2.9,-13.45,1.46),24)
view((-18.12,-9.44,1.58),(-13.11,-3.12,1.65),22)
view((3.31,.38,1.55),(.22,-2.97,1.28),21)
view((5.875,-7.245,1.61),(-1.22,-8.42,1.38),21)
level='Kitchen accessories'
for k in range(3):
 x=-.12+.34*k
 disk('Canister',x,1.321,1.083,.128,.296,teal if k==0 else cream)
 disk('Seal',x,1.321,1.246,.139,.046,wood)
for x,y,z in [(.83,-.74,2.51),(2.61,-9.39,2.48),(12.68,-7.18,2.51),(-4.22,1.96,-.971),(-4.22,5.33,-.971)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=69;data.shadow_soft_size=.61;data.color=(1,.945,.868)
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,z)
view((-3.206,6.86,-1.84),(-4.39,-1.71,-2.05),22)
view((2.65,-2.19,1.49),(.86,1.19,1.23),22)
