from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='1ee4b5ee8527973f7f672ba4a439e86b8543cfc3bd419bf477ff5f1799e338ba'
orient(0)
orient(-50.795)
def xyz(u,v,z):return (-176.384+u*U[0]+v*V[0],226.407+u*U[1]+v*V[1],z)
F=.02;H=2.71;level=1
teal=mat('Debriefing blue',(.035,.21,.32))
for o in list(asset.all_objects):
 if 'soldier belt' in o.name:o.data.materials[0]=brick
 if 'bed cover' in o.name or 'pillow' in o.name:
  mod=o.modifiers.new('Soft linen','BEVEL');mod.width=.014;mod.segments=3
 if 'faculty desk' in o.name and 'leg' not in o.name:
  c=(o.matrix_world@Vector(o.bound_box[0])+o.matrix_world@Vector(o.bound_box[6]))/2-Vector(xyz(0,0,0))
  x=c.x*U[0]+c.y*U[1];y=c.x*V[0]+c.y*V[1];k=1 if y<10 else -1
  F=3.45
  chair(x,y+k*.74,0 if k==1 else pi,blue)
  B('Keyboard',x,y+.17*k,4.266,.51,.18,.035,frame)
  B('Task panel',x,y+1.77*k,6.08,.55,1.22,.075,light)
  B('Cabinet',x-.71,y+2.98*k,4.46,.48,1.29,2.02,wood)
  for j in range(6):B('Shelf',x-.46,y+2.98*k,3.71+j*.319,.055,1.17,.282,cream)
  F=.02
def ceiling(x,y,w,d):
 B('ACT',x,y,2.781,w,d,.088,white)
 for j in range(int(w/.61)):B('Grid',x-w/2+j*.61,y,2.71,.022,d,.018,stone)
 for j in range(int(d/1.22)):B('Grid',x,y-d/2+j*1.22,2.71,w,.019,.018,stone)
 B('Fixture',x,y,2.665,1.14,.56,.067,light)
for x,y,w,d in [(-2.33,20.34,7.12,4.34),(-2.33,14.16,6.61,3.92),(5.11,22.62,4.94,3.69),(12.08,22.62,4.08,3.69),(16.28,22.62,4.08,3.69)]:
 ceiling(x+w/2,y+d/2,w,d)
 B('Resilient wood',x+w/2,y+d/2,.038,w-.14,d-.14,.033,wood)
 for dx in [.11,w-.11]:B('Vinyl base',x+dx,y+d/2,.14,.06,d-.16,.181,rug)
 B('Maple panel',x+1.41,y+.071,1.29,2.53,.077,1.44,wood)
 for z in [.95,1.57]:B('Service rail',x+1.35,y+.156,z,2.48,.071,.082,steel)
 for j in range(7):
  u=x+.44+j*.31
  B('Outlet',u,y+.204,1.34,.202,.095,.161,[white,gold,teal,white,white,navy,white][j])
  rod('Socket',(u,y+.24,1.34),(u,y+.271,1.34),.039,frame,i)
 B('Screen',x+1.06,y+.24,2,.77,.085,.471,frame)
 for j in range(22):
  h=.082 if j%7==2 else -.034 if j%7==3 else .008*sin(j)
  B('Trace',x+.763+j*.027,y+.289,2+h,.027,.012,.016,moss)
 for j in range(4):
  B('Supply drawer',x+2.93,y+.39,.173+j*.205,.73,.57,.196,cream)
  B('Pull',x+2.93,y+.704,.178+j*.205,.26,.04,.028,steel)
 B('Counter',x+2.93,y+.39,.91,.81,.64,.068,stone)
 B('Track',x+2.36,y+2.4,2.625,.055,2.36,.066,steel)
 for j in range(12):B('Curtain',x+2.36+j%2*.055,y+3.01+.045*j,1.52,.052,.044,2.16,blue)
def console(x,y):
 B('Worktop',x,y,.808,1.41,.55,.071,wood)
 for k in [-1,1]:
  B('Leg',x+k*.62,y,.413,.055,.52,.79,steel)
  B('Screen',x+k*.32,y+.06,1.19,.585,.069,.399,frame)
  B('Display',x+k*.32,y+.012,1.19,.535,.035,.345,teal)
  B('Stand',x+k*.32,y+.07,.949,.053,.06,.22,steel)
 B('Keyboard',x,y-.167,.87,.52,.15,.037,frame);chair(x,y-.64,pi,blue)
ceiling(.98,19.22,6.61,2)
wall('y',4.29,18.11,20.22,[(19.15,1.06)])
wall('y',-2.33,18.12,20.25)
for x in [-1,1.34]:console(x,19.75)
for x in [11.08,21.39]:
 ceiling(x,24.46,1.82,3.69)
 wall('x',22.62,x-.91,x+.91,[(x,1.04)])
 wall('x',25.25,x-.91,x+.91);console(x,24.84)
 for dx in [-.83,.83]:B('Observation panel',x+dx,24.01,1.56,.049,1.71,1.17,navy)
wall('y',22.4,22.62,26.31);wall('y',27.35,22.62,26.31);wall('x',22.62,22.4,27.35,[(26.34,1.21)])
ceiling(24.88,24.46,4.94,3.69);sofa(24.14,25.66,blue);chair(25.74,24.38,-pi/2);table(24.12,24.49,1.33,.59);B('Home rug',24.22,24.5,.041,2.86,1.64,.035,rug)
for x in [19.86,22.94,26]:wall('y',x,13.69,18.08)
for x in [21.4,24.47]:
 wall('x',13.69,x-1.53,x+1.53,[(x,1.04)])
 wall('x',18.08,x-1.53,x+1.53,(),teal);ceiling(x,15.88,3.04,4.38)
 B('AV',x,17.88,1.69,1.64,.11,.99,frame)
 B('Display',x,17.81,1.69,1.56,.03,.88,blue)
 table(x,15.94,1.04,2.11,dark)
 for k in [-1,1]:
  for y in [15.4,16.43]:chair(x+k*.845,y,-k*pi/2,navy)
 B('Tablet',x,15.78,.863,.28,.39,.052,navy,.18)
for x in [-1,1.36]:
 B('Observation glass',x,20.242,1.69,2.06,.053,1.11,navy)
 for k in [-1,1]:
  B('Window trim',x+k*1.05,20.2,1.69,.065,.064,1.2,steel)
  B('Window trim',x,20.2,1.69+k*.57,2.15,.06,.06,steel)
for x in [21.4,24.47]:
 B('Carpet',x,15.86,.038,2.94,4.18,.034,blue)
 for j in range(6):B('Screen text',x-.14,17.781,1.47+j*.075,.84-.19*(j%3),.012,.027,linen)
for j in range(10):
 x=6.2+j*2.14
 B('Notice board',x-.976,3.65,5.02,.058,1.39,.94,dark)
 B('Pinboard',x-.924,3.65,5.02,.054,1.29,.84,blue)
 for k in range(3):B('Prints',x-.887,3.27+k*.38,5.04-.093*(k%2),.01,.31,.43,linen)
for x in [6.2,8.34,10.48]:
 B('Rug',x,3.02,3.467,1.83,2.57,.022,rug)
for x,y,w in [(-2.33,20.34,7.12),(-2.33,14.16,6.61),(5.11,22.62,4.94),(12.08,22.62,4.08),(16.28,22.62,4.08)]:
 for j in range(4):B('Drawer pull',x+2.93,y+.72,.176+j*.205,.36,.05,.042,frame)
 for j in [-1,1]:B('Headwall trim',x+1.41+j*1.25,y+.147,1.31,.039,.041,1.46,stone)
B('Home sideboard',26.77,25.62,.45,.58,1.2,.83,wood)
disk('Home lamp',26.77,25.62,1.13,.04,.58,gold);disk('Lamp shade',26.77,25.62,1.46,.225,.29,light)
finish()
