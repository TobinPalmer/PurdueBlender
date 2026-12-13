from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='4047405cb122eba36a2b4504d8a85e4585180911aba30a68dd03afb5d9330dce'
orient(0)
orient(-1.65)
def xyz(u,v,z):return (-286.71+u*U[0]+v*V[0],226.26+u*U[1]+v*V[1],z)
for o in list(asset.all_objects):
 n=o.name
 if n.startswith(('Second floor','Estimated','Bunk','Table leg','Communal','Kitchen','Portico square','Portico roof','Portico gable','South dormer roof','West dormer hip roof')):bpy.data.objects.remove(o,do_unlink=True)
 elif n.startswith('Main hip') or 'hip roof' in n:o.data.materials[0]=roof
 elif n.startswith('Brick chimney'):o.data.materials[0]=brick
 elif 'glass' in n:o.data.materials[0]=glass
 elif n.startswith('First floor'):o.data.materials[0]=wood
for x in [5.74,8.5]:
 disk('Column',x,-6.75,1.99,.147,2.57,white)
 for z,r,h in [(.8,.19,.1),(.91,.169,.1),(3.12,.174,.1),(3.24,.207,.15)]:disk('Order',x,-6.75,z,r,h,white)
 B('Abacus',x,-6.75,3.33,.47,.47,.12,white)
B('Architrave',7.12,-5.99,3.48,3.65,2.22,.23,white)
for j in range(42):
 x=(j-20.5)*.09;h=.18+.54*(1-(x/1.9)**2)
 B('Arched pediment',7.12+x,-6,3.55+h/2,.092,2.19,h,white)
 B('Crown',7.12+x,-6,3.55+h,.105,2.36,.09,stone)
B('Purple sign',7.12,-7.12,3.81,1.84,.08,.37,navy)
label('GLENWOOD',7.12,-7.18,3.8,.277,white)
for x in [6.28,7.78]:
 B('Sidelight',x,-5.08,1.79,.36,.06,2.18,glass)
 for j in range(8):B('Divider',x,-5.13,.77+j*.293,.42,.09,.045,white)
for x in [-10.31,-5.22,-2.07,2.52,10.6]:
 for k in [-1,1]:
  B('Grouped sash',x+k*.303,-5.07,2.21,.059,.104,1.83,white)
  B('Sash rail',x,-5.075,2.21+k*.425,1.38 if x< -10 else 1.84,.091,.036,white)
for x,y in [(12.34,0),(5.14,.6)]:B('Stack',x,y,7.37,.73,.81,2.14,brick)
B('East breast',12.97,0,4.61,.64,1.61,8.22,brick)
for x in [-2.19,3.49]:
 B('Dormer return',x,-2.63,7.89,.15,3.96,2.37,white)
B('Dormer fascia',.65,-4.57,8.97,5.89,.21,.32,white)
B('Dormer cap',.65,-2.56,9.17,6.18,4.42,.18,roof)
for y in [-2.12,1.83]:B('West cheek',-11,y,7.6,3.96,.14,2.33,white)
B('West fascia',-12.94,-.14,8.54,.21,4.11,.34,white)
B('West roof',-11,-.14,8.79,4.44,4.5,.18,roof)
for x in [-5.71,6.79]:
 for k in [-1,1]:B('Eyebrow cheek',x+k*.69,-3.34,7.45,.1,2,1.41,white)
F=.62;H=2.78;level=1
wall('y',4.57,-4.88,4.88,[(-3.43,1.85),(3.51,1.44)])
wall('y',8.36,-4.88,4.88,[(-3.24,1.86),(3.37,1.67)])
wall('x',1.2,-12.88,4.57,[(-8,1.82),(2,1.62)])
wall('y',-1,-4.92,1.2,[(-1.8,2.05)])
for x in [-10.6,-7.27,-3.95]:dining(x,-1.94);pendant(x,-1.94)
kitchen(-12,4.72,10);table(-7.91,2.72,3.32,.87,stone)
lounge(1.83,-1.86,linen);gallery(1.5,1.08,2.42)
library(-1,4.51,4.1);table(2.1,3.39);chair(2.1,4.2)
B('Hearth rug',10.43,0,.643,3.61,4.36,.037,rug)
sofa(10.69,2.02,blue);sofa(10.69,-2,blue,pi)
table(10.68,0,1.47,.78);pendant(10.7,0,.53)
for r,x,m in [(.54,12.43,wood),(.482,12.4,linen)]:rod('Clock',(x,0,2.62),(x-.035,0,2.62),r,m,i,48)
for j in range(12):B('Hour',12.35,.42*sin(j*pi/6),2.62+.42*cos(j*pi/6),.04,.033,.066,dark)
for y,z in [(.29,2.74),(-.12,2.91)]:rod('Hands',(12.31,0,2.62),(12.31,y,z),.022,frame,i)
for j in range(16):B('Riser',6.25,-2.39+j*.27,.659+j*.181,1.34,.05,.18,wood)
pendant(7,-3.66,.39);rect('Stair gallery',6.96,12.92,-4.91,4.9,3.46,.12,wood)
rect('Upper deck',-12.89,5.49,-4.91,4.9,3.46,.12,wood)
for l,r in [(-4.91,-2.49),(1.95,4.9)]:rect('Upper deck',5.49,6.96,l,r,3.46,.12,wood);table(14.45,0,1.68,.89);chair(14.5,1);chair(14.5,-1,pi)
F=3.52;H=2.82;level=2
for y in [-.91,.91]:
 wall('x',y,-12.85,4.52,[(x,1.1) for x in [-10.42,-6.51,-2.34,2]])
 for x in [-8.6,-4.25,.1]:wall('y',x,min(y,y*5.35),max(y,y*5.35))
 for x in [-10.72,-6.42,-2.05,2.26]:suite(x,3.69 if y>0 else -3.69,1 if y>0 else -1)
# Shift the study desks away from each bedroom door.
for (l,n,m),(vs,fs) in batch.items():
 if l==2 and n in ['Tabletop','Table legs','Chairs']:
  vs[:]=[(x+.93,y,z) for x,y,z in vs]
wall('y',4.58,-4.9,4.9,[(0,1.32)])
wall('y',8.38,-4.9,4.9,[(3.35,1.44)])
bath(10.69,4.36);wall('x',1.67,8.38,12.9,[(10,1.18)]);suite(10.64,-3.48,-1)
for j in range(22):B('Spindle',7.02,-2.2+j*.205,3.97,.035,.035,.9,white)
B('Guard rail',7.02,-.05,4.44,.06,4.39,.068,wood)
for x in [-11,-6,-2,2,7]:pendant(x,0 if x<5 else 3,.29,.17)
finish()
