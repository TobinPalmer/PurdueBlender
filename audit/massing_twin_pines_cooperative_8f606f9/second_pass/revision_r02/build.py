from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='cbb81c26494e389cbf369c1701cb5ae4397d15628c77653538e2d3158c06ac31'
orient(0)
for o in list(asset.all_objects):
 if o.name.startswith(('Main hipped','Northeast hipped','West cross','South bay gable','Bath','Bedroom','Dining','Estimated','Kitchen','Loft','Lounge','Piano','Range','Refrigerator','Table leg','Vanity','First floor','Second floor','Stair handrail')):bpy.data.objects.remove(o,do_unlink=True)
 elif o.name.startswith(('Brick pier','Chimney.')):o.data.materials[0]=brick
 elif o.name.startswith(('Glass','Attic glazing')):o.data.materials[0]=glass
def hip(x,y,w,d,h):
 p=[(x+k*w/2,y+l*d/2,5.94) for k,l in [(-1,-1),(1,-1),(1,1),(-1,1)]]+[(x+k*(w-d)/2,y,5.94+h) for k in [-1,1]]
 mesh('Hip',p,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],roof)
 B('Eaves',x,y,5.91,w,d,.16,white)
 for j,k in enumerate([4,5,5,4]):rod('Hip cap',p[j],p[k],.055,roof)
 rod('Ridge',p[4],p[5],.075,roof)
hip(-328.65,72.5,23.56,9.62,4.22);hip(-321.96,76,10.2,6.79,2.95)
def gable(x,y,t,w,h,depth):
 def pt(a,b,c):return (x+a*cos(t)-b*sin(t),y+a*sin(t)+b*cos(t),c)
 points=[pt(a,b,z) for b in [0,depth] for a,z in [(-w/2,5.96),(w/2,5.96),(0,5.96+h)]]
 mesh('Pediment',points,[(0,1,2),(3,5,4)],white)
 mesh('Gable slopes',points,[(0,2,5,3),(2,1,4,5)],roof)
 for j in [0,1]:rod('Bargeboard',points[j],points[2],.095,white)
 for j in range(1,int(h/.15)):B('Weatherboard',*pt(0,-.018,5.96+j*.15),w*(1-j*.15/h),.04,.026,stone,t)
gable(-340.32,74.95,-pi/2,4.1,3.12,4.25)
gable(-333.15,67.4,0,4.24,2.56,3.66)
for k in [-1,1]:
 for z in [2.04,4.75]:
  x=-333.15+k*1.72
  for y,w,h,m in [(67.64,.75,1.53,frame),(67.595,.64,1.4,blue),(67.55,.7,.058,white)]:B('Canted sash',x,y,z,w,.052,h,m,k*.74)
  for j in [-1,1]:B('Canted casing',x+j*.28,67.57+k*j*.25,z,.065,.1,1.54,white,k*.74)
for y in [69.05,73.1,76.15]:
 for z,r,h in [(1.55,.24,.11),(1.66,.196,.12),(3.17,.2,.12),(3.28,.25,.1)]:disk('Turned capital',-341.85,y,z,r,h,white)
 for k in [-1,1]:rod('Volute',(-342.13,y+k*.177,3.24),(-341.63,y+k*.177,3.24),.081,white)
for j in range(54):B('Dentil',-342.32,68.65+j*.148,3.34,.14,.069,.18,white)
for y in [69.85,71.93]:
 for z in [1,1.49]:B('Fretwork',-341.93,y,z,.092,1.39,.071,white)
 for k in [-1,1]:B('Fretwork',-341.93,y+k*.66,1.245,.09,.065,.49,white)
for z in [1.09,1.55,2.21]:
 B('Door inset',-340.24,74.65,z,.055,.79,.36 if z<2 else .7,white)
B('Letterbox',-340.27,73.81,1.82,.14,.47,.36,frame)
label('Twin Pines',-342.36,71.05,1.24,.24,white,-pi/2)
B('Sign',-342.32,71.05,1.24,.06,2.01,.47,navy)
F=.71;level=1;H=2.72
rect('Floor',-340.08,-317.24,68.09,76.96,.674,.072,dark)
rect('Wing',-326.82,-317.24,76.96,79,.674,.072,wood)
wall('y',-331,68.16,76.88,[(73.92,1.84)])
wall('y',-324,68.16,76.88,[(74,1.7)])
wall('x',72.97,-340,-331,[(-335.5,2.61)])
lounge(-335.82,70.58,blue);gallery(-336,72.84,2.3)
for y in [70.26,74.27]:dining(-327.47,y);pendant(-327.47,y,.55)
kitchen(-323.32,78.83,7);table(-320.53,75.98,3.4,1.21,stone)
for x in [-321.7,-320.6,-319.5]:chair(x,75,pi)
lounge(-320.28,70.83,linen)
rod('Oak rail',(-336.12,75.25,1.62),(-332.26,75.25,4.33),.05,wood)
for j in range(12):
 h=.23*j+.075
 B('Closed string',-336+j*.32,75.8,F+h/2,.32,1.06,h,wood)
pendant(-338,74.81,.65);chair(-338.33,76.22);gallery(-338.35,76.77)
F=3.55;H=2.28;level=2
for p in [(-340,-317.23,68.1,75.18),(-340,-336.2,75.18,76.98),(-332.29,-317.23,75.18,76.98),(-326.8,-317.23,76.98,79),(-336.2,-332.29,76.42,76.98)]:rect('Upper deck',*p,3.49,.12,wood)
wall('x',73.1,-340,-317.3,[(x,1.14) for x in [-336,-331.64,-327.3,-322.6,-318.4]])
for x in [-335.5,-331,-326.5,-322]:wall('y',x,68.18,73.1)
for x in [-337.75,-333.25,-328.75,-324.25,-319.65]:suite(x,69.66,-1)
wall('x',75.5,-326.6,-317.3,[(-324,1.3),(-319,1.17)])
for x in [-324.43,-319.98]:
 bath(x,78.34)
 for j in range(11):B('Shower curtain',x-2+j*.067,77.4,4.74,.063,.064+.052*(j%2),1.96,moss)
for x in [-338,-330,-325,-320]:pendant(x,74.12,.21,.18)
for o in list(asset.all_objects):
 if o.type=='MESH':
  low=min((o.matrix_world@Vector(p)).z for p in o.bound_box)
  if low<0:o.location.z-=low
B('Bath ceiling',-322.06,77.23,5.785,9.41,3.35,.07,cream)
for x in [-324.4,-320.1]:disk('Flush globe',x,77.39,5.7,.29,.092,light)
for j in range(25):B('Gallery spindle',-336.18+j*.16,75.14,4.01,.039,.047,.92,white)
B('Upper rail',-334.26,75.14,4.48,3.94,.078,.079,wood)
for x in [-330.22,-325.78]:
 B('Sideboard',x,76.24,1.13,1.69,.69,.84,wood)
 gallery(x,76.71)
for x in [-330,-328,-326]:B('Cove',x,68.32,3.34,2,.19,.18,white)
finish()
