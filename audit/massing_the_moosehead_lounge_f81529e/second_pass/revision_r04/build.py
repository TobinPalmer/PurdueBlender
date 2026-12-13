from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='1f6578d52277b328c658a404b624ef3b597e947cc6fc616767b2bcba189238b5'
orient(0)
texture(roof,.33,.17,(.27,.127,.073),(.155,.075,.045),(.06,.033,.016),.004)
for o in list(asset.all_objects):
 n=o.name
 if n.startswith(('main ceiling','main unit','stair solid','stair handrail','range burner','refrigerator','east dormer side','west dormer side','sofa','coffee','table leg','bed','pillow','mattress','kitchen','countertop','sink','upper cabinets','dining','upper floor','upper landing','upper bedroom','interior door','door knob','stair tread','sloping stair','stair guard','upper stair','guard baluster','upper ceiling')):bpy.data.objects.remove(o,do_unlink=True)
 elif 'roof' in n:o.data.materials[0]=roof
 elif 'glazing' in n:o.data.materials[0]=glass
 elif 'foundation' in n:o.data.materials[0]=brick
 elif 'lap siding' in n:o.data.materials[0]=mat('Shadow',(.14,.205,.24)) if 'Shadow' not in bpy.data.materials else bpy.data.materials['Shadow']
for y in [147.61,156.69]:
 for x in [294.7,309.2]:rod('Verge',(x,y,4.47),(301.95,y,8.08),.094,white)
for x,z in [(295.13,7.87),(308.77,7.23)]:
 for y in [150.21,154.29]:rod('Dormer rake',(x,y,6.42),(x,152.25,z),.081,white)
for x in [294.82,309.07]:
 for y in [147.81,156.49]:B('Casing',x,y,2.63,.19,.19,3.65,white)
for x in [309,321.66]:
 for y in [146.02,153.11]:B('Casing',x,y,1.37,.19,.19,2.5,white)
for y in [145.84,153.31]:B('Gutter',315.35,y,2.62,13.23,.16,.18,white)
for y in [148,150.9,153.6,156.3]:
 for z in [1.36,2.97]:B('Capital',292.85,y,z,.36,.38,.15,white)
 for k in [-1,1]:
  if 147.8<y+k*.54<156.5:rod('Brace',(292.85,y,2.41),(292.85,y+k*.54,3),.065,white)
for y in [148.8,151.5]:
 B('Panel',294.8,y,1.81,.07,.84,2.06,dark)
 for z in [1.25,1.81,2.35]:B('Recess',294.751,y,z,.032,.63,.4,wood if z<2 else glass)
 B('Knob',294.72,y+.28,1.73,.092,.064,.074,gold)
for k in [-1,1]:
 for y in [150.35,154.15]:
  mesh('Dormer cheek',[(301.95+k*6.7,y,4.61),(301.95+k*6.7,y,6.42),(301.95+k*3.26,y,6.42)],[(0,1,2)],cream)
for p in [(295.1,300.19,148,156.33),(301.41,308.88,148,156.33),(300.19,301.41,148,151.82),(300.19,301.41,155.2,156.33)]:rect('Ceiling',*p,3.58,.08,cream)
F=.87;level=1;H=2.68
lounge(297.49,153.86,navy)
dining(298.5,149.59);pendant(298.5,149.59,.46)
wall('x',152.12,302,308.85,[(303.12,1.24)])
kitchen(303.06,156.23,7);table(306.23,153.83,2.2,.91,stone)
for x in [305.52,306.24,306.96]:chair(x,153.08,pi)
library(306,151.82,3.55);sofa(305.92,148.72,blue,pi);pendant(305.9,150,.66)
for j in range(15):
 z=F+(j+1)*3.04/15;y=151.94+j*.224
 B('Steps',300.8,y,z-.101,.98,.226,.202,wood)
 for x in [300.28,301.32]:B('Stair post',x,y,z+.47,.043,.046,.94,white)
for x in [300.28,301.32]:rod('Oak rail',(x,151.94,2),(x,155.08,4.85),.045,wood)
F=3.91;H=2.33;level=2
B('Attic knee wall',307.24,152.15,4.63,.09,8.2,1.44,cream)
B('Attic knee wall',296.48,152.15,4.63,.09,8.2,1.44,cream)
for p in [(295.1,300.21,148,156.33),(301.39,308.86,148,156.33),(300.21,301.39,148,151.82),(300.21,301.39,155.2,156.33)]:rect('Attic floor',*p,3.85,.12,wood)
B('Upper ceiling',302,152.15,6.29,7.1,8.28,.1,cream)
wall('y',302,148,156.31,[(149.82,1.13),(154.11,1.21)])
wall('x',152.08,302,308.84,[(303.21,1.11)])
for x,y,k in [(298.32,149.71,-1),(298.32,154.62,1),(305.63,149.7,-1),(305.63,154.6,1)]:
 B('Bed base',x,y,F+.21,1.45,2.06,.42,wood);B('Linen',x,y,F+.525,1.51,2.13,.21,linen)
 B('Pillow',x,y+k*.78,F+.699,1,.42,.15,white);B('Throw',x,y-k*.65,F+.66,1.54,.68,.062,blue)
 B('Headboard',x,y+k*1.1,F+.53,1.56,.1,1.06,dark)
 disk('Lamp',x-.95,y+k*.78,F+.74,.17,.21,light);B('Bedside',x-.95,y+k*.78,F+.32,.42,.51,.64,wood)
 pendant(299.64 if x<302 else 304.4,y,.35,.21)
F=.21;H=2.23;level=3
for x in [316.91,317.69,318.47,319.25,320.03,320.81]:
 B('Base',x,146.57,.66,.76,.64,.89,wood);B('Quartz',x,146.59,1.14,.78,.71,.08,stone)
 B('Pull',x,146.92,.89,.28,.045,.043,steel)
 B('Upper',x,146.43,2.02,.762,.36,.76,cream)
B('Basin',319.25,146.6,1.19,.64,.43,.03,steel)
B('Faucet',319.25,146.38,1.31,.05,.05,.29,steel)
sofa(318.78,152.15,blue);B('Runner',318.66,150.79,F+.02,3.09,1.6,.034,rug);table(318.58,150.71,1.43,.65)
pendant(318.66,150.71,.48)
for x,y in [(314,147.67),(311,151.26)]:
 B('Bed',x,y,F+.24,1.4,2,.48,wood);B('Duvet',x,y,F+.55,1.47,2.02,.19,linen);B('Pillow',x,y+.71,F+.71,1.11,.42,.16,white);B('Throw',x,y-.61,F+.68,1.49,.64,.078,moss)
 pendant(x,y,.23,.21)
table(314.2,152,1.51,.59);chair(314.2,151.38,pi)
finish()
